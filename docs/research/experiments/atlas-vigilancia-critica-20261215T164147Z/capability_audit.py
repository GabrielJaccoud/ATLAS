"""Offline ATLAS retrospective audit. No API, no external actions.
Usage: python capability_audit.py <code_checkout> <archive_checkout>
Requires Pydantic and NumPy for the respective existing modules/archived replay.
"""
import collections
import importlib.util
import inspect
import json
import math
import random
import subprocess
import sys
import unittest
from pathlib import Path
from dataclasses import asdict
from statistics import mean
from io import StringIO

CODE_SHA = "084c06a6c0dc3f51c728b12abf29cc2d60a000a7"
ARCHIVE_SHA = "1c46b65acd796bc345b4676fe5b19b1568b5bc82"
EXCLUDE = None
CODE = Path(sys.argv[1]).resolve()
ARCH = Path(sys.argv[2]).resolve()
sys.path.insert(0,str(CODE))

from scripts.research_identity_replay import replay
from atlas.research.science_library import abba, bias_power, identifiability, instrument_calibration
from atlas.research.evidence_consistency import audit, AuditRequest
from atlas.worlds.lab import PossibleWorld, ObservationPrediction, ExperimentCandidate, PossibleWorldsLab
from atlas.knowledge.assimilation import GlobalKnowledgeGate, KnowledgeCandidate
from atlas.innovation.ria_reverse import default_reverse_engineering_candidates, RIAReverseEngineering

def archive_inventory():
    root=ARCH/"docs/research"
    packages=sorted(p for p in (root/"intake").glob("*.json") if not EXCLUDE or EXCLUDE not in p.name)
    reports=sorted(p for p in (root/"reports").rglob("*.md") if not EXCLUDE or EXCLUDE not in p.name)
    by_stem=collections.defaultdict(list)
    for p in reports:by_stem[p.stem].append(p)
    rows=[]; missing=[]; explicit_missing=[]; referenced=set(); batch_ids=collections.Counter(); producers=collections.Counter(); finding_types=collections.Counter(); invalid=[]; empty=0; fields=collections.Counter()
    for p in packages:
        try:
            d=json.loads(p.read_text())
            if not isinstance(d,dict) or not isinstance(d.get("findings"), list):raise ValueError("invalid packet")
        except (ValueError,TypeError) as e:
            invalid.append(p.name);continue
        batch_ids[d.get("batch_id") or ""]+=1; producers[d.get("producer") or ""]+=1
        fs=d["findings"];empty+=not fs
        for f in fs:
            finding_types[f.get("source_type") or ""]+=1
            fields.update(f.keys())
        rows.append({"path":str(p.relative_to(ARCH)),"producer":d.get("producer"),"findings":fs})
        explicit=d.get("report_path")
        if explicit and (ARCH/explicit).is_file(): referenced.add(str((ARCH/explicit).relative_to(ARCH)))
        else:
            if explicit: explicit_missing.append(p.name)
            matches=by_stem.get(p.stem,[])
            if len(matches)==1:referenced.add(str(matches[0].relative_to(ARCH)))
            else:missing.append(p.name)
    identity=replay(rows)
    identity.pop("paths",None)
    return dict(evidence_stage="historical_archive_identity_replay",packages=len(packages),reports=len(reports),empty_packages=empty,invalid_packets=invalid,source_types=dict(finding_types),finding_fields=dict(fields),producer_labels=dict(producers),batch_id_duplicates={k:v for k,v in batch_ids.items() if v>1},missing_report_reference=missing,explicit_path_missing=explicit_missing,unreferenced_reports=[str(p.relative_to(ARCH)) for p in reports if str(p.relative_to(ARCH)) not in referenced],identity=identity)

def original_tests():
    """Execute existing plain tests and unittest modules without pytest or API imports."""
    results=[]; skipped=[]
    for f in sorted((CODE/"tests").rglob("test_*.py")):
        s=f.read_text()
        if "import pytest" in s or "from apps.api" in s or "from fastapi" in s:
            skipped.append(str(f.relative_to(CODE)));continue
        spec=importlib.util.spec_from_file_location(f.stem,f);module=importlib.util.module_from_spec(spec)
        try:spec.loader.exec_module(module)
        except Exception as e:results.append(dict(module=f.name,test="import",passed=False,error=type(e).__name__));continue
        for n,fn in inspect.getmembers(module,inspect.isfunction):
            if n.startswith("test_") and not inspect.signature(fn).parameters:
                try:fn();results.append(dict(module=f.name,test=n,passed=True))
                except Exception as e:results.append(dict(module=f.name,test=n,passed=False,error=type(e).__name__))
        suite=unittest.defaultTestLoader.loadTestsFromModule(module)
        if suite.countTestCases():
            runner=unittest.TextTestRunner(stream=StringIO()).run(suite)
            results.append(dict(module=f.name,test="unittest_suite",passed=runner.wasSuccessful(),cases=runner.testsRun,failures=len(runner.failures)+len(runner.errors)))
    return dict(results=results,skipped=skipped,passed=sum(r.get("cases",1)-r.get("failures",0) if r["passed"] else max(0,r.get("cases",1)-r.get("failures",1)) for r in results),total=sum(r.get("cases",1) for r in results))

def maths():
    rng=random.Random(20261215)
    n=3000; abba_errors=[]; abba4_errors=[]
    for _ in range(n):
        c,linear,quadratic,effect=[rng.uniform(-5,5) for i in range(4)]
        noise=[rng.gauss(0,.1) for i in range(8)]
        x=[c+linear*i+quadratic*i*i+effect*(s=="A")+noise[i] for i,s in enumerate("ABBABAAB")]
        abba_errors.append(abba(x)["estimate"]-effect)
        # Same signal/noise model, separate four-point ABBA
        vals=[c+linear*i+quadratic*i*i+effect*(s=="A")+noise[i] for i,s in enumerate("ABBA")]
        abba4_errors.append(abba(vals)["estimate"]-effect)
    # fair blocked A...B scheme with same parameters and noise, reset seed
    rng=random.Random(20261215);blocked=[]
    for _ in range(n):
        c,linear,quadratic,effect=[rng.uniform(-5,5) for i in range(4)]
        noise=[rng.gauss(0,.1) for i in range(8)]
        x=[c+linear*i+quadratic*i*i+effect*(s=="A")+noise[i] for i,s in enumerate("AAAABBBB")]
        blocked.append(mean(x[:4])-mean(x[4:])-effect)
    rmse=lambda a:math.sqrt(mean(x*x for x in a))
    # Normal-power calculation and Monte Carlo with known fixed worst-case bias
    power=bias_power(3,1,.5,.05)
    rng=random.Random(42); nn=60000
    reject0=sum(rng.gauss(.5,1)>power["threshold"] for _ in range(nn))/nn
    reject1=sum(rng.gauss(2.5,1)>power["threshold"] for _ in range(nn))/nn
    return dict(kind="synthetic",abba_trials=n,rmse_abba8=rmse(abba_errors),rmse_abba4=rmse(abba4_errors),rmse_blocked8=rmse(blocked),power_trials_per_hypothesis=nn,analytic_power=power["worst_case_power"],simulated_power=reject1,nominal_alpha=.05,simulated_alpha=reject0,interval_touch_discriminating=identifiability([0,1],[1,2])["discriminating"],interval_disjoint_gap=identifiability([0,1],[2,3])["gap"])

def physical_replay():
    p=next((ARCH/"docs/research/reports").rglob("atlas-instrumental-benchmark-*.py"))
    import os
    out=subprocess.run([sys.executable,str(p)],env={**os.environ,"PYTHONPATH":str(CODE)},capture_output=True,text=True,check=True)
    current=json.loads(out.stdout)
    archived=json.loads(p.with_name(p.stem+"-results.json").read_text())
    keys=["rmse_load_units","max_abs_load_units","bias_load_units","within_tolerance"]
    matches=all(math.isclose(current[m][k],archived[m][k],rel_tol=1e-9,abs_tol=1e-8) for m in ["two_point_atlas","linear_ols","quadratic_ols"] for k in keys)
    return dict(kind="archived_physical_measurements_replay",matches_archive=matches,results=current,rmse_reduction_vs_two_point=1-current["quadratic_ols"]["rmse_load_units"]/current["two_point_atlas"]["rmse_load_units"])

def coherence():
    base=dict(claim_id="a",document_id="d",version="1",excerpt="synthetic",subject="x",metric="signal",statistic="max",unit="u",modality="forecast",valid_from="2026-12-04T00:00:00Z",valid_until="2026-12-05T00:00:00Z",available_at="2026-12-03T12:00:00Z",operator="eq",value=5)
    cases=[("conflict",dict(operator="lt"),"internal_conflict"),("compatible",dict(operator="le"),"compatible"),("revision",dict(operator="lt",version="2"),"revision_difference"),("independent_unverified",dict(operator="lt",document_id="x"),"cross_document_conflict")]
    results=[]
    for name,delta,expected in cases:
        r=audit(AuditRequest.model_validate({"as_of":"2026-12-04T01:00:00Z","mode":"synthetic","claims":[base,{**base,"claim_id":"b",**delta}]}))
        results.append(dict(case=name,passed=r["counts"]=={expected:1}))
    for name,delta,reason in [("future",{"available_at":"2026-12-04T03:00:00Z"},"temporal_integrity"),("missing_time",{"available_at":None},"temporal_integrity"),("scope_units",{"unit":"v"},"different_scope"),("scope_modality",{"modality":"observation"},"different_scope")]:
        r=audit(AuditRequest.model_validate({"as_of":"2026-12-04T01:00:00Z","mode":"synthetic","claims":[base,{**base,"claim_id":"b",**delta}]}))
        results.append(dict(case=name,passed=r["skipped"]=={reason:1} and r["review_required"]))
    return results

def valid_worlds(worlds,experiment_id):
    """Experimental fail-closed check, not an update to baseline."""
    if not worlds or len({w.world_id for w in worlds})!=len(worlds):return False
    if any(not math.isfinite(w.prior) or w.prior<0 for w in worlds) or sum(w.prior for w in worlds)<=0:return False
    for w in worlds:
        ps=[p.outcome_probabilities for p in w.predictions if p.experiment_id==experiment_id]
        if len(ps)!=1 or not ps[0] or any(not math.isfinite(v) or v<0 for v in ps[0].values()) or sum(ps[0].values())<=0:return False
    return True

def worlds_test():
    lab=PossibleWorldsLab();eid="e"; exp=ExperimentCandidate(eid,"synthetic")
    def w(i,p):return PossibleWorld(i,i,.5,(),(ObservationPrediction(eid,p),) if p is not None else ())
    complete=(w("a",{"yes":.8,"no":.2}),w("b",{"yes":.2,"no":.8}))
    missing=(w("a",{"yes":.8,"no":.2}),w("b",None))
    baseline_missing=lab.posterior(missing,eid,"yes").probabilities
    return dict(complete_posterior=lab.posterior(complete,eid,"yes").probabilities,complete_gain=lab.score_experiment(complete,exp).expected_information_gain,baseline_with_missing=baseline_missing,baseline_gain_with_missing=lab.score_experiment(missing,exp).expected_information_gain,guard_checks={"complete_pass":valid_worlds(complete,eid),"missing_abstain":not valid_worlds(missing,eid),"duplicate_id_abstain":not valid_worlds((complete[0],complete[0]),eid),"negative_probability_abstain":not valid_worlds((w("a",{"yes":-1,"no":2}),complete[1]),eid),"nan_abstain":not valid_worlds((w("a",{"yes":math.nan,"no":1}),complete[1]),eid)})

def gated(c):
    """Prototype input/evidence guard, not a production change."""
    if not math.isfinite(c.confidence) or not 0<=c.confidence<=1 or not math.isfinite(c.global_impact) or not 0<=c.global_impact<=1 or c.replication_count<0:return "reject"
    if c.epistemic_type in {"observation","inference","model","theorem"} and (not any(str(x).strip() for x in c.evidence_refs) or c.contrary_refs):return "review"
    return GlobalKnowledgeGate().evaluate(c).status

def gate_test():
    base=dict(candidate_id="x",statement="synthetic",source_ministry="r",epistemic_type="observation",confidence=.9,evidence_refs=("ref1",))
    cases=[("valid",{},"assimilate"),("nan",{"confidence":math.nan},"reject"),("over_one",{"confidence":1.5},"reject"),("empty_evidence",{"evidence_refs":()},"review"),("counterevidence",{"contrary_refs":("contrary",)},"review"),("hypothesis",{"epistemic_type":"hypothesis","evidence_refs":()},"assimilate_labeled"),("high_impact",{"global_impact":.95},"review"),("bad_type",{"epistemic_type":"unknown"},"reject")]
    return [dict(case=n,baseline=GlobalKnowledgeGate().evaluate(KnowledgeCandidate(**{**base,**d})).status,candidate=gated(KnowledgeCandidate(**{**base,**d})),expected=e,passed=gated(KnowledgeCandidate(**{**base,**d}))==e) for n,d,e in cases]

def event_test():
    """Synthetic civil document-feed updates: compare polling vs notifications plus reconciliation."""
    scenarios=[]
    for rate,loss in [(.01,0),(.01,.1),(.25,.1)]:
        rng=random.Random(101);n=10000;period=25
        changes=[i for i in range(1,n+1) if rng.random()<rate]
        notices={i for i in changes if rng.random()>=loss}
        checks=notices|set(range(period,n+1,period))|{n}
        delays=[min(x for x in checks if x>=i)-i for i in changes]
        scenarios.append(dict(ticks=n,changes=len(changes),notice_loss_probability=loss,change_probability=rate,period=period,poll_checks=n,event_reconciliation_checks=len(checks),check_reduction=1-len(checks)/n,mean_detection_delay=mean(delays),max_detection_delay=max(delays),all_changes_reconciled=len(delays)==len(changes),assumptions="immutable version log available at each check; lost notice not lost version; unit check cost only"))
    return scenarios

def report_topic_index():
    root=ARCH/"docs/research/reports"
    terms={
      "forecast_calibration":r"calibra.{0,20}(previs|probabil|adaptativ)|brier|log.loss",
      "temporal_integrity":r"integridade temporal|vazamento temporal|look.ahead",
      "event_processing":r"por eventos|event.driven|orientad[oa] a eventos|reconcilia",
      "fusion":r"fus[aã]o multimodal|fus[aã]o de sensores|fus[aã]o.{0,30}baseline",
      "invariants":r"invari[aâ]n|invariante","causal":r"mediador latente|causalidade|controle negativo|confund",
      "experimental_design":r"ganho informacional|poder estat.stico|ab.ba|abba",
      "physical_calibration":r"calibra.{0,30}instrument|nist|pontius",
      "psi":r"stargate|star gate|an.mico|parapsicol",
      "reverse":r"reconstru.{0,15}inversa|engenharia reversa",
      "compression":r"compress[aã]o sem[aâ]ntica|codec","multiscale":r"multiescala|multi.escala"}
    import re
    rows=[(str(p.relative_to(ARCH)),p.read_text()) for p in sorted(root.rglob("*.md"))]
    return {key:{"count":sum(bool(re.search(pattern,t,re.I)) for _,t in rows),
                 "report_paths":[p for p,t in rows if re.search(pattern,t,re.I)]}
            for key,pattern in terms.items()}

def fusion_test():
    """Civil numeric estimator, synthetic known truth; train/test separated, equal or correlated noise."""
    rng=random.Random(605)
    def records(n, regime):
        rows=[]
        for _ in range(n):
            truth=rng.gauss(0,1)
            common=rng.gauss(0,1)
            a=truth+rng.gauss(0,1)
            b=truth+(2.5*rng.gauss(0,1) if regime=="unequal" else rng.gauss(0,1))
            if regime=="common_bias":
                a=truth+common+.2*rng.gauss(0,1)
                b=truth+common+.2*rng.gauss(0,1)
            rows.append((truth,a,b))
        return rows
    # inverse variance weights learned with labeled train data, then freeze
    train=records(2000,"unequal")
    v1=mean((a-t)**2 for t,a,b in train);v2=mean((b-t)**2 for t,a,b in train)
    weight=(1/v1)/(1/v1+1/v2)
    results=[]
    for regime in ("unequal","equal","common_bias"):
        test=records(4000,regime)
        rmse=lambda fn:math.sqrt(mean((fn(a,b)-t)**2 for t,a,b in test))
        results.append(dict(regime=regime,n=len(test),channel_a_rmse=rmse(lambda a,b:a),
                            channel_b_rmse=rmse(lambda a,b:b),unweighted_rmse=rmse(lambda a,b:(a+b)/2),
                            trained_weighted_rmse=rmse(lambda a,b:weight*a+(1-weight)*b)))
    return dict(train_n=len(train),frozen_weight_a=weight,train_regime="unequal",results=results,limits="No empirical data; independence/scale assumptions change. No automatic promotion.")

def invariant_test():
    """Prototype evaluation of a geometry invariant, not physical new knowledge."""
    rng=random.Random(428);n=2000
    rotation_good=0;scale_detected=0; naive_coordinate_change=0
    for _ in range(n):
        a=(rng.uniform(-10,10),rng.uniform(-10,10)); b=(rng.uniform(-10,10),rng.uniform(-10,10))
        theta=rng.uniform(-math.pi,math.pi);shift=(rng.uniform(-50,50),rng.uniform(-50,50))
        def tr(p):
            x,y=p;return (math.cos(theta)*x-math.sin(theta)*y+shift[0],math.sin(theta)*x+math.cos(theta)*y+shift[1])
        d=math.dist(a,b); td=math.dist(tr(a),tr(b))
        rotation_good+=math.isclose(d,td,rel_tol=1e-10,abs_tol=1e-10)
        scale_detected+=not math.isclose(d,math.dist(tuple(2*x for x in a),tuple(2*x for x in b)),rel_tol=1e-10,abs_tol=1e-10)
        naive_coordinate_change+=a!=tr(a)
    return dict(n=n,rigid_transform_invariants_recovered=rotation_good,negative_scale_controls_detected=scale_detected,naive_coordinate_differences=naive_coordinate_change)

def forecast_calibration_test():
    """Synthetic chronological train/test for probability calibration; drift stress test."""
    rng=random.Random(61215)
    bins=[.1,.2,.3,.4,.5,.6,.7,.8,.9]
    def gen(n,q):
        return [(p,int(rng.random()<q(p))) for p in (rng.choice(bins) for _ in range(n))]
    train=gen(6000,lambda p:.2+.6*p)
    calib={p:mean(y for v,y in train if v==p) for p in bins}
    base_rate=mean(y for _,y in train)
    out=[]
    for regime,q in [("same_regime",lambda p:.2+.6*p),("shift_to_calibrated",lambda p:p),("inverted_drift",lambda p:1-p)]:
        test=gen(6000,q)
        score=lambda f:mean((f(p)-y)**2 for p,y in test)
        out.append(dict(regime=regime,n=len(test),raw_brier=score(lambda p:p),fixed_base_rate_brier=score(lambda p:base_rate),frozen_calibration_brier=score(lambda p:calib[p])))
    return dict(train_n=len(train),calibration=calib,base_rate=base_rate,test=out,limits="Synthetic probabilities with deliberately changed regime; no real forecast validation.")

def main():
    results=dict(code_sha=CODE_SHA,archive_sha=ARCHIVE_SHA,archive_exclusion=EXCLUDE,archive=archive_inventory(),topic_index=report_topic_index(),existing_tests=original_tests(),maths=maths(),physical=physical_replay(),coherence=coherence(),worlds=worlds_test(),knowledge_gate=gate_test(),event_simulation=event_test(),fusion=fusion_test(),invariant=invariant_test(),forecast_calibration=forecast_calibration_test(),ria_registered=[dict(id=c.candidate_id,capability=c.capability,protocols=c.test_protocols,acceptance_tests=c.technology_seed.acceptance_tests,routing_status=RIAReverseEngineering().evaluate(c).status) for c in default_reverse_engineering_candidates()],promotion=False)
    return results

if __name__=="__main__":
    print(json.dumps(main(),ensure_ascii=False,indent=2,allow_nan=False))
