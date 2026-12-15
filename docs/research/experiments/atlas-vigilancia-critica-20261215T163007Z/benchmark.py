"""ATLAS offline RIA candidate audit, not a production module.
Run: python benchmark.py /path/to/checkout
Uses Python standard library; no external actions.
"""
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

VERSION = "0.1.0"
REPO_SHA = "084c06a6c0dc3f51c728b12abf29cc2d60a000a7"

def load_function(root, path, fn):
    spec = importlib.util.spec_from_file_location(fn, root / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, fn)

def candidate(prior, evidence, fa=4, miss=1, delay=0, verified=None):
    """Prototype: confirmed independent origins only; neutral groups don't count.
    A declared verified set is an input assumption, never inferred.
    Conflicts and unverified origins are retained for human review.
    Delay is informational, not a change to immediate-loss threshold.
    Score is a discounted log-LR heuristic, not calibrated probability.
    """
    if not math.isfinite(prior) or not 0 < prior < 1:
        raise ValueError("invalid prior")
    if not all(math.isfinite(c) for c in (fa, miss, delay)) or min(fa, miss) <= 0 or delay < 0:
        raise ValueError("invalid costs")
    verified = set() if verified is None else set(verified)
    groups = {}
    for group, lr, reliability in evidence:
        if not isinstance(group, str) or not group.strip() or not math.isfinite(lr) or lr <= 0 or not math.isfinite(reliability) or not 0 <= reliability <= 1:
            raise ValueError("invalid evidence")
        groups.setdefault(group, []).append(reliability * math.log(lr))
    conflicts = sorted(g for g, v in groups.items() if min(v) < 0 < max(v))
    unknown = sorted(g for g, v in groups.items() if g not in verified and any(x != 0 for x in v))
    contrib = {g: max(v, key=abs) for g, v in groups.items() if g in verified and g not in conflicts}
    supporting = sum(v > 0 for v in contrib.values())
    logodds = math.log(prior) - math.log1p(-prior) + math.fsum(contrib.values())
    p = 1/(1+math.exp(-logodds)) if logodds >= 0 else math.exp(logodds)/(1+math.exp(logodds))
    scale = max(fa, miss)
    threshold = (fa/scale)/(fa/scale+miss/scale)
    action = "review" if conflicts or unknown else ("review_alert" if supporting >= 2 and p >= threshold else "monitor")
    return dict(score=p, threshold=threshold, action=action, supporting_groups=supporting, conflicts=conflicts, unverified=unknown, review_information_value_upper_bound=min((1-p)*fa,p*miss), delay_cost=delay, calibrated=False)

def candidate_triage(prior, evidence, fa=4, miss=1, delay=0, verified=None):
    """Second candidate: distinguish a single-source review from corroboration."""
    result=candidate(prior,evidence,fa,miss,delay,verified)
    if result["action"]=="monitor" and result["supporting_groups"]==1 and result["score"]>=result["threshold"]:
        result["action"]="review_single_origin"
    return result

def main(root):
    a = load_function(root, "atlas/research/adaptive_decision.py", "assess")
    b = load_function(root, "atlas/adaptive_decision_experimental.py", "evaluate")
    cases = [
        ("neutral_origin", .5, [("a", 10, 1), ("b", 1, 1)], {"a","b"}, "monitor"),
        ("zero_reliability", .5, [("a", 10, 1), ("b", 20, 0)], {"a","b"}, "monitor"),
        ("duplicate", .5, [("a", 10, 1)]*10, {"a"}, "monitor"),
        ("two_supporting", .5, [("a", 4, 1), ("b", 4, 1)], {"a","b"}, "review_alert"),
        ("contradiction", .5, [("a", 10, 1), ("b", 10, 1), ("b", .1, 1)], {"a","b"}, "review"),
        ("unverified", .5, [("a", 10, 1), ("b", 10, 1)], {"a"}, "review"),
        ("opposing_origin", .9, [("a", 10, 1), ("b", .5, 1)], {"a","b"}, "monitor"),
        ("no_evidence", .99, [], set(), "monitor")
    ]
    rows = []
    for name,p,e,v,expected in cases:
        A=a(p,e); B=b(p,e,4,1); C=candidate(p,e,verified=v)
        rows.append(dict(case=name, expected_candidate=expected, baseline_a=A["decision"], baseline_b=B["recommendation"], candidate=C["action"], a_score=A["probability"], b_score=B["posterior"], candidate_score=C["score"], passed=C["action"]==expected))
    checks={}
    v2_cases=[]
    for name,p,e,v,expected in cases:
        expected_v2 = "review_single_origin" if name in {"neutral_origin","zero_reliability","duplicate","opposing_origin"} else expected
        actual=candidate_triage(p,e,verified=v)["action"]
        v2_cases.append(dict(case=name,expected=expected_v2,actual=actual,passed=actual==expected_v2))
    checks["triage_cases"] = all(x["passed"] for x in v2_cases)
    e=[("a",4,.8),("b",4,.8)]
    checks["duplicate_invariance"] = candidate(.3,e,verified={"a","b"}) == candidate(.3,e+e,verified={"a","b"})
    checks["order_invariance"] = candidate(.3,e,verified={"a","b"}) == candidate(.3,list(reversed(e)),verified={"a","b"})
    checks["neutral_invariance"] = candidate(.5,[("a",10,1)],verified={"a"}) == candidate(.5,[("a",10,1),("b",1,1)],verified={"a","b"})
    checks["delay_not_threshold"] = candidate(.5,e,delay=0,verified={"a","b"})["threshold"] == candidate(.5,e,delay=10,verified={"a","b"})["threshold"]
    checks["fa_monotonicity"] = candidate(.5,e,fa=10,verified={"a","b"})["threshold"]>candidate(.5,e,fa=4,verified={"a","b"})["threshold"]
    checks["finite_large_costs"] = candidate(.5,e,fa=1e308,miss=1e308,verified={"a","b"})["threshold"] == .5
    invalid={}
    for case, args in [("nan_fa",(.5,[],math.nan,1,0)),("inf_delay",(.5,[],4,1,math.inf)),("negative_cost",(.5,[],-1,1,0)),("nan_reliability",(.5,[("a",10,math.nan)],4,1,0)),("invalid_prior",(0,[],4,1,0))]:
        invalid[case]={}
        for label,fn in [("baseline_a",a),("baseline_b",b),("candidate",candidate)]:
            try:
                fn(*args)
                invalid[case][label]="accepted"
            except ValueError:
                invalid[case][label]="rejected"
        checks[case]=invalid[case]["candidate"]=="rejected"
    # Declared scenarios, not empirical fitted data. Same trial and evidence for all policies.
    # One strong independent origin vs three moderate independent origins, or three strong independent origins.
    # Neutral placeholder origins carry zero evidence. Positive probability 0.25 independent conditional on event.
    sim=[]
    for idx,(name,quality) in enumerate([("one_strong_two_neutral",[(.9,.05),(.5,.5),(.5,.5)]),("three_moderate",[(.75,.15)]*3),("three_strong",[(.9,.05)]*3)]):
        rng=random.Random(20261215+idx)
        n=20000; p=.25; fa=4; miss=1
        tallies={label:dict(tp=0,fp=0,tn=0,fn=0,score_sq=0.0) for label in ("baseline_a","baseline_b","candidate","candidate_triage_review_any","candidate_triage_corroborated")}
        for _ in range(n):
            y=rng.random()<p
            evidence=[]
            for i,(s,f) in enumerate(quality):
                positive=rng.random()<(s if y else f)
                lr=s/f if positive else (1-s)/(1-f)
                evidence.append((str(i),lr,1))
            verified={g for g,_,_ in evidence}
            A=a(p,evidence,fa,miss); B=b(p,evidence,fa,miss); C=candidate(p,evidence,fa,miss,verified=verified); V=candidate_triage(p,evidence,fa,miss,verified=verified)
            for label,alert,score in [("baseline_a",A["decision"]=="review_alert",A["probability"]),("baseline_b",B["recommendation"]=="alert_review",B["posterior"]),("candidate",C["action"]=="review_alert",C["score"]),("candidate_triage_review_any",V["action"] in {"review_alert","review_single_origin","review"},V["score"]),("candidate_triage_corroborated",V["action"]=="review_alert",V["score"])]:
                t=tallies[label]; t["tp" if y and alert else "fn" if y else "fp" if alert else "tn"]+=1
                t["score_sq"]+=(score-int(y))**2
        for t in tallies.values():
            t["weighted_loss_per_case"]=(fa*t["fp"]+miss*t["fn"])/n
            t["recall"]=t["tp"]/(t["tp"]+t["fn"])
            t["false_positive_rate"]=t["fp"]/(t["fp"]+t["tn"])
            t["brier"]=t.pop("score_sq")/n
        sim.append(dict(scenario=name,n=n,seed=20261215+idx,prior=p,fa_cost=fa,miss_cost=miss,quality=quality,policies=tallies))
    return dict(version=VERSION,baseline_sha=REPO_SHA,kind="synthetic_only",cases=rows,triage_cases=v2_cases,checks=checks,invalid_inputs=invalid,simulations=sim,assertions_passed=sum(x["passed"] for x in rows)+sum(checks.values()),assertions_total=len(rows)+len(checks),promotion=False)

if __name__=="__main__":
    result=main(Path(sys.argv[1] if len(sys.argv)>1 else "."))
    print(json.dumps(result,indent=2,allow_nan=False))
    if result["assertions_passed"]!=result["assertions_total"]:
        sys.exit(1)
