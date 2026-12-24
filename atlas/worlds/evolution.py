"""NEXUS v0.10: complementary specialists, metacognition and joint planning.

Synthetic tasks, fixed measurement budgets, independent evaluation and
replay-verified checkpoints. No inference of subjective consciousness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from collections import Counter, deque
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
from statistics import mean

from atlas.worlds.dyad import IDS
from atlas.worlds.learning import digest
from atlas.worlds.neural_dynamics import Config, endocrine_profile
from atlas.worlds.relational import ROUND_TICKS, RelationalPair

VERSION = "0.10.0"
TENSIONS = ("low", "medium", "high", "ramp", "ramp_body_only")
GOALS = ("xor", "and", "or")
STATIC = ("static_1", "static_2", "static_3")
DYNAMIC = ("uncertainty", "greedy", "lookahead", "embodied")
PLANS = STATIC + DYNAMIC
POLICIES = ("solo_A", "solo_B", "average", "parallel", "best_static", "lookahead", "embodied", "cooperative")
TRAIN, SELF_VERIFY, PLAN_VERIFY, TEST = 40, 32, 60, 120
BUDGET = 4
MARGIN = .001
BASE_RATES = ((.92, .59), (.60, .88))
FEATURES = (0, 1)


def tension_at(regime, cycle, rounds):
    if regime in ("ramp", "ramp_body_only"):
        return .15 + .70*cycle/(rounds-1)
    return {"low":.15, "medium":.5, "high":.85}[regime]


def sensor_tension(regime, t):
    return .5 if regime == "ramp_body_only" else t


def contract(r, t):
    return .5+(r-.5)*(1-.60*t)


def goal_probability(goal, p, q):
    if goal == "xor":
        return p+q-2*p*q
    if goal == "and":
        return p*q
    if goal == "or":
        return p+q-p*q
    raise ValueError("Unknown goal")


def posterior(p, bit, reliability):
    a = p*(reliability if bit else 1-reliability)
    b = (1-p)*(1-reliability if bit else reliability)
    return a/(a+b)


def probability_bit(p, r):
    return p*r+(1-p)*(1-r)


def brier(predictions, outcomes):
    return mean((p-y)**2 for p,y in zip(predictions,outcomes,strict=True))


def local_reliability(counts):
    return tuple((correct+2)/(n+4) for correct,n in counts)


@dataclass(frozen=True)
class Case:
    """Scorer-only labels; plan execution receives only the tape and goal."""
    goal: str
    truth: tuple[int,int]
    tape: tuple
    target: int


def cases(seed, count, actual):
    rng=random.Random(seed)
    out=[]
    for i in range(count):
        goal=GOALS[i%len(GOALS)]
        truth=(rng.randrange(2),rng.randrange(2))
        tape=tuple(tuple(tuple(truth[f] if rng.random()<actual[a][f] else 1-truth[f]
                               for _ in range(BUDGET)) for f in FEATURES) for a in FEATURES)
        y=int(goal_probability(goal,*truth))
        out.append(Case(goal,truth,tape,y))
    return out


class ProbeMind:
    """Local calibration memory; each identity sees only its own labelled samples."""
    def __init__(self, who):
        self.who=who
        self.index=IDS.index(who)
        self.records=[]
        self.recent=deque(maxlen=TRAIN)
        self.rates=(.65,.65)
        self.versions=[]

    def fingerprint(self):
        return digest([self.who,self.records])

    @staticmethod
    def estimates(records):
        return local_reliability([(sum(r[2][f]==r[3][f] for r in records),len(records)) for f in FEATURES])

    def learn(self, cycle, train, verify):
        # Labelled calibration arrives after observation; only local tape used.
        for i,c in enumerate(train):
            self.records.append((cycle,i,tuple(c.tape[self.index][f][0] for f in FEATURES),c.truth))
            self.recent.append(self.records[-1])
        before=self.fingerprint()
        def assess(weights):
            return mean((posterior(.5,c.tape[self.index][f][0],weights[f])-c.truth[f])**2
                        for c in verify for f in FEATURES)
        choices={"retained":self.rates,"history":self.estimates(self.records),"recent":self.estimates(self.recent)}
        scores={k:assess(r) for k,r in choices.items()}
        best=min(choices,key=lambda k:scores[k])
        if scores[best]>=scores["retained"]-MARGIN:
            best="retained"
        self.rates=choices[best]
        version=dict(owner=self.who,cycle=cycle,parent=self.versions[-1]["hash"] if self.versions else None,
                     chosen=best,rates=self.rates,verification=scores,private_memory=before)
        version["hash"]=digest(version)
        self.versions.append(version)
        if before!=self.fingerprint():
            raise RuntimeError("Metacognition cannot rewrite private evidence")
        return version


class ProbeSession:
    """A budgeted task protocol. No hidden label or target is present here."""
    def __init__(self,tape,rates):
        self.tape=tape
        self.rates=rates
        self.used=[[0,0],[0,0]]
        self.p=[.5,.5]
        self.log=[]

    def measure(self,agent,feature):
        if len(self.log)>=BUDGET:
            raise RuntimeError("Measurement budget exhausted")
        j=self.used[agent][feature]
        value=self.tape[agent][feature][j]
        self.used[agent][feature]+=1
        self.p[feature]=posterior(self.p[feature],value,self.rates[agent][feature])
        # A report is addressed to the shared task planner; its receipt
        # precedes all subsequent probe decisions (one virtual message step).
        self.log.append((IDS[agent],feature,j,value,2*len(self.log),2*len(self.log)+1))
        return value


def risk(goal, p):
    z=goal_probability(goal,*p)
    return z*(1-z)


def transition(p, feature, bit, r):
    out=list(p)
    out[feature]=posterior(p[feature],bit,r)
    return tuple(out)


def expected_risk(goal, p, specialist, feature, depth):
    """Enumerate possible readings (not actual future tape); equal probe budgets."""
    r=specialist[feature]
    w=probability_bit(p[feature],r)
    @lru_cache(maxsize=None)
    def remaining(state, n):
        if n==0:
            return risk(goal,state)
        values=[]
        for f in FEATURES:
            rate=specialist[f]
            q=probability_bit(state[f],rate)
            values.append(q*remaining(transition(state,f,1,rate),n-1)
                          +(1-q)*remaining(transition(state,f,0,rate),n-1))
        return min(values)
    return w*remaining(transition(p,feature,1,r),depth-1)+(1-w)*remaining(transition(p,feature,0,r),depth-1)


def planned(tape, goal, rates, strategy, audit=False, readiness=(1.,1.)):
    """Construct a joint plan out of role assignment and observation decisions.

    Two initial independent reports, then two allocations; each report
    precedes the next decision. No label or future random tape is consulted.
    """
    s=ProbeSession(tape,rates)
    if strategy in STATIC:
        n=int(strategy[-1])
        order=[0,1]+[0]*(n-1)+[1]*(3-n)
        for f in order:
            s.measure(f,f)
    elif strategy in DYNAMIC:
        for f in FEATURES:
            s.measure(f,f)
        specialists=(rates[0][0],rates[1][1])
        if strategy=="embodied":
            specialists=tuple(.5+(r-.5)*w for r,w in zip(specialists,readiness,strict=True))
        for step in range(2):
            if strategy=="uncertainty":
                f=max(FEATURES,key=lambda j:s.p[j]*(1-s.p[j]))
            else:
                depth=2-step if strategy in ("lookahead","embodied") else 1
                f=min(FEATURES,key=lambda j:expected_risk(goal,tuple(s.p),specialists,j,depth))
            s.measure(f,f)
    else:
        raise ValueError("Unknown plan")
    p=goal_probability(goal,*s.p)
    if len(s.log)!=BUDGET:
        raise RuntimeError("Invalid resource accounting")
    return (p,tuple(s.log)) if audit else p


def solitary(tape,goal,rates,agent):
    s=ProbeSession(tape,rates)
    for feature in (0,1,0,1):
        s.measure(agent,feature)
    return goal_probability(goal,*s.p)


def average(tape,goal,rates):
    """Two independently reasoning agents, two probes each, arithmetic mean."""
    probs=[]
    for a in FEATURES:
        p=[.5,.5]
        for f in FEATURES:
            p[f]=posterior(.5,tape[a][f][0],rates[a][f])
        probs.append(goal_probability(goal,*p))
    return mean(probs)


def evaluate(rows, rates, policy, readiness=(1.,1.)):
    predictions=[]
    for c in rows:
        if policy=="solo_A":
            p=solitary(c.tape,c.goal,rates,0)
        elif policy=="solo_B":
            p=solitary(c.tape,c.goal,rates,1)
        elif policy=="average":
            p=average(c.tape,c.goal,rates)
        else:
            method=policy[c.goal] if isinstance(policy,dict) else policy
            p=planned(c.tape,c.goal,rates,method,readiness=readiness)
        predictions.append(p)
    return predictions


def metrics(rows, predictions):
    labels=[c.target for c in rows]
    return dict(brier=brier(predictions,labels),
                accuracy=mean(int((p>=.5)==y) for p,y in zip(predictions,labels,strict=True)),
                log_loss=-mean(math.log(max(1e-12,p if y else 1-p)) for p,y in zip(predictions,labels,strict=True)))


def plan_selection(rows,rates,readiness=(1.,1.),previous=None):
    static,cooperative,decisions={},{},{}
    for goal in GOALS:
        subset=[c for c in rows if c.goal==goal]
        values={p:metrics(subset,evaluate(subset,rates,p,readiness))["brier"] for p in PLANS}
        fixed=min(STATIC,key=lambda p:values[p])
        best=min(PLANS,key=lambda p:values[p])
        prior=previous.get(goal) if previous else None
        if prior is not None and values[prior]<=values[best]+MARGIN:
            best=prior
        if values[best]>=values[fixed]-MARGIN:
            best=fixed
        static[goal],cooperative[goal]=fixed,best
        decisions[goal]=dict(fixed=fixed,selected=best,previous=prior,validation=values)
    return static,cooperative,decisions


class CooperativeLab:
    """Evolving expertise and verified re-use of composed task plans."""
    def __init__(self,seed):
        self.seed=seed
        self.minds={who:ProbeMind(who) for who in IDS}
        self.history=[]
        self.plan_memory={}

    def execute(self,cycle,tension,observations):
        # The sensor-noise intervention is explicit; internal physiological
        # state is separately recorded, not misrepresented as physical proof.
        actual=tuple(tuple(contract(r,tension) for r in x) for x in BASE_RATES)
        base=self.seed+cycle*31_009
        train=cases(base+101,TRAIN,actual)
        self_verify=cases(base+307,SELF_VERIFY,actual)
        verify=cases(base+601,PLAN_VERIFY,actual)
        test=cases(base+907,TEST,actual)
        self_revisions={who:m.learn(cycle,train,self_verify) for who,m in self.minds.items()}
        rates=tuple(self.minds[who].rates for who in IDS)
        own_before={who:m.fingerprint() for who,m in self.minds.items()}
        # State-dependent allocation proposal; readiness only changes the
        # plan search, never target labels or posterior likelihood weights.
        readiness=tuple(.60+.20*min(1.,5*observations[w]["attention"])+.20*min(1.,observations[w]["energy"])
                        for w in IDS)
        fixed,chosen,decisions=plan_selection(verify,rates,readiness,self.plan_memory)
        self.plan_memory=chosen.copy()
        policies=dict(solo_A="solo_A",solo_B="solo_B",average="average",parallel="static_2",
                      best_static=fixed,lookahead="lookahead",embodied="embodied",cooperative=chosen)
        forecasts={p:evaluate(test,rates,method,readiness) for p,method in policies.items()}
        values={p:metrics(test,predictions) for p,predictions in forecasts.items()}
        by_goal={goal:{p:brier([v for v,c in zip(predictions,test,strict=True) if c.goal==goal],
                              [c.target for c in test if c.goal==goal])
                       for p,predictions in forecasts.items()} for goal in GOALS}
        rescue=harm=0
        for i,c in enumerate(test):
            a,b,joint=(int(forecasts[p][i]>=.5)==c.target for p in ("solo_A","solo_B","cooperative"))
            rescue+=joint and not a and not b
            harm+=not joint and a and b
        usage=Counter()
        example=None
        for c in test:
            prob,log=planned(c.tape,c.goal,rates,chosen[c.goal],audit=True,readiness=readiness)
            usage.update(item[0] for item in log)
            if example is None:
                example=dict(goal=c.goal,plan=chosen[c.goal],reports=log,prediction=prob,
                             outcome=c.target)
        result=dict(cycle=cycle+1,tension=tension,states=observations,calibrations=self_revisions,
                    plans=decisions,readiness=dict(zip(IDS,readiness,strict=True)),metrics=values,by_goal=by_goal,
                    rescued_both_wrong=rescue,harmed_both_correct=harm,budget=BUDGET,probes=dict(usage),
                    independent_check=own_before=={who:m.fingerprint() for who,m in self.minds.items()},
                    example=example,split_fingerprints={key:digest([asdict(c) for c in split])
                                 for key,split in (("train",train),("self_verify",self_verify),
                                                   ("plan_verify",verify),("test",test))})
        self.history.append(result)
        return result


class EvolutionPair(RelationalPair):
    """Retains both complete v0.9 organisms and adds an evolving task laboratory."""
    def __init__(self,seed=31_100_127,regime="ramp",rounds=3,full=False):
        if regime not in TENSIONS:
            raise ValueError("Invalid tension scenario")
        super().__init__(seed,"stable",rounds,full)
        self.regime=regime
        self.lab=CooperativeLab(seed+7_000_019)
        self.task_results=[]
        self.current_tension=tension_at(regime,0,rounds)

    def _actual(self,who,task):
        t=sensor_tension(self.regime,self.current_tension)
        return tuple(contract(r,t) for r in super()._actual(who,task))

    def step_round(self):
        if self.cycle>=self.rounds:
            raise RuntimeError("Experiment complete")
        self.current_tension=tension_at(self.regime,self.cycle,self.rounds)
        for o in self.organisms.values():
            t=self.current_tension
            o.tension=t
            body=o.aggregate.organism
            body.c=replace(body.c,stress=t,resource_input=1-.45*t,night_light=.55*t)
            # Accelerated context intervention, not a hormone kinetics claim.
            body.hormones=endocrine_profile(Config(hour=body.c.hour,night_light=body.c.night_light,stress=t))[40]
        round_result=super().step_round()
        states={who:dict(attention=o.trace[-1]["attention"],affect=o.trace[-1]["affect"],
                         energy=o.trace[-1]["energy"],uncertainty=1-2*abs(o.trace[-1]["forecasts"]["guardian"]-.5),
                         tension=o.trace[-1]["tension"],redox=o.trace[-1]["redox"])
                for who,o in self.organisms.items()}
        task=self.lab.execute(self.cycle-1,sensor_tension(self.regime,self.current_tension),states)
        self.task_results.append(task)
        return dict(relational=round_result,task=task)

    def summary(self):
        return dict(version=VERSION,seed=self.seed,regime=self.regime,rounds=self.rounds,full=self.full,
                    completed=self.cycle,relational=super().summary(),tasks=self.task_results,
                    metacognition={who:m.versions for who,m in self.lab.minds.items()},
                    external_validation=False,subjective_experience_measure=None)


def canonical(value):
    """Hash-only encoding of live state, including RNG, queues and key types.

    Never imports or instantiates anything from a checkpoint. The checkpoint
    restores by deterministic replay and checks a digest of this state.
    """
    if value is None or type(value) in (str,int,bool,float):
        return value
    if isinstance(value,random.Random):
        return ["random",canonical(value.getstate())]
    if isinstance(value,Counter):
        return ["counter",canonical(dict(value))]
    if isinstance(value,deque):
        return ["deque",value.maxlen,[canonical(x) for x in value]]
    if isinstance(value,dict):
        items=[[canonical(k),canonical(v)] for k,v in value.items()]
        return ["dict",sorted(items,key=lambda x:json.dumps(x[0],sort_keys=True))]
    if isinstance(value,(list,tuple)):
        return [type(value).__name__,[canonical(x) for x in value]]
    if isinstance(value,(set,frozenset)):
        return [type(value).__name__,sorted((canonical(x) for x in value),key=lambda x:json.dumps(x,sort_keys=True))]
    module=type(value).__module__
    if module=="__main__" and type(value).__name__ in ("EvolutionPair","CooperativeLab","ProbeMind","Case"):
        module="atlas.worlds.evolution"
    if module.startswith("atlas.worlds.") and hasattr(value,"__dict__"):
        return [module,type(value).__qualname__,canonical(vars(value))]
    raise TypeError(f"Unsupported state type: {type(value)!r}")


def state_digest(pair):
    state=canonical(pair)
    raw=json.dumps(state,sort_keys=True,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def checkpoint(pair,path):
    """Atomic event-sourced continuation record for completed cycle boundaries."""
    body=dict(version=VERSION,seed=pair.seed,regime=pair.regime,rounds=pair.rounds,
              full=pair.full,completed=pair.cycle,state_hash=state_digest(pair),
              trajectory=[digest(x) for x in pair.task_results],
              identities={who:dict(evidence=o.knowledge.fingerprint(),
                                   metacognition=pair.lab.minds[who].fingerprint()) for who,o in pair.organisms.items()})
    payload=dict(body=body,checksum=digest(body))
    p=Path(path)
    tmp=p.with_suffix(p.suffix+".tmp")
    tmp.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n",encoding="utf-8")
    tmp.replace(p)
    return payload


def restore(path):
    payload=json.loads(Path(path).read_text(encoding="utf-8"))
    b=payload["body"]
    if payload["checksum"]!=digest(b) or b["version"]!=VERSION:
        raise ValueError("Invalid checkpoint checksum or version")
    if type(b["completed"]) is not int or not 0<=b["completed"]<=b["rounds"]:
        raise ValueError("Invalid completed cycle")
    pair=EvolutionPair(b["seed"],b["regime"],b["rounds"],b["full"])
    for _ in range(b["completed"]):
        pair.step_round()
    if state_digest(pair)!=b["state_hash"] or [digest(r) for r in pair.task_results]!=b["trajectory"]:
        raise ValueError("State replay mismatch; incompatible checkpoint")
    identities={who:dict(evidence=o.knowledge.fingerprint(),metacognition=pair.lab.minds[who].fingerprint())
                for who,o in pair.organisms.items()}
    if identities!=b["identities"]:
        raise ValueError("Identity replay mismatch")
    return pair


def intervals(gains,seed=117,n=2000):
    """Exploratory seed-cluster bootstrap; not independent cycle-level inference."""
    rng=random.Random(seed)
    values=sorted(mean(rng.choice(gains) for _ in gains) for _ in range(n))
    return [values[int(.025*n)],values[int(.975*n)-1]]


def benchmark(repeats=6,seed=31_100_127,rounds=3):
    if type(repeats) is not int or not 2<=repeats<=32:
        raise ValueError("Invalid repeats")
    samples=[]
    for i in range(repeats):
        for regime in TENSIONS:
            pair=EvolutionPair(seed+i*1021,regime,rounds)
            run=pair.run()
            samples.append(dict(seed=pair.seed,regime=regime,tasks=run["tasks"],
                                relational=[dict(cycle=r["cycle"],agents={who:dict(metrics=a["metrics"],
                                           own_metrics=a["own_metrics"],private_unchanged=a["private_unchanged"],
                                           accepted=a["choices"]["relational"]["accepted"])
                                           for who,a in r["agents"].items()}) for r in run["relational"]["results"]],
                                source_counts=run["relational"]["source_counts"]))
    summary={}
    for regime in TENSIONS:
        group=[s for s in samples if s["regime"]==regime]
        rows=[r for s in group for r in s["tasks"]]
        by_cycle=[]
        for c in range(rounds):
            subset=[s["tasks"][c] for s in group]
            by_cycle.append(dict(cycle=c+1,tension=subset[0]["states"]["A"]["tension"],
                                 brier={p:mean(r["metrics"][p]["brier"] for r in subset) for p in POLICIES},
                                 attention=mean(r["states"][who]["attention"] for r in subset for who in IDS),
                                 energy=mean(r["states"][who]["energy"] for r in subset for who in IDS),
                                 uncertainty=mean(r["states"][who]["uncertainty"] for r in subset for who in IDS)))
        gains={p:[mean(r["metrics"][p]["brier"]-r["metrics"]["cooperative"]["brier"] for r in s["tasks"])
                  for s in group] for p in ("average","parallel","best_static")}
        summary[regime]=dict(
            brier={p:mean(r["metrics"][p]["brier"] for r in rows) for p in POLICIES},
            accuracy={p:mean(r["metrics"][p]["accuracy"] for r in rows) for p in POLICIES},
            by_cycle=by_cycle,mean_gains={p:mean(g) for p,g in gains.items()},
            gain_intervals={p:intervals(g) for p,g in gains.items()},
            wins_vs_static=sum(r["metrics"]["cooperative"]["brier"]<r["metrics"]["best_static"]["brier"]-1e-12 for r in rows),
            losses_vs_static=sum(r["metrics"]["cooperative"]["brier"]>r["metrics"]["best_static"]["brier"]+1e-12 for r in rows),
            dynamic_selections=sum(d["selected"] in DYNAMIC for r in rows for d in r["plans"].values()),
            plan_decisions=len(rows)*len(GOALS),identity_preserved=all(r["independent_check"] for r in rows),
            rescued_both_wrong=sum(r["rescued_both_wrong"] for r in rows),
            harmed_both_correct=sum(r["harmed_both_correct"] for r in rows),
            by_goal={goal:{p:mean(r["by_goal"][goal][p] for r in rows) for p in POLICIES} for goal in GOALS},
            relational_brier={who:mean(r["agents"][who]["metrics"]["relational"]["brier"]
                                       for s in group for r in s["relational"]) for who in IDS},
            relational_local_brier={who:mean(r["agents"][who]["metrics"]["local"]["brier"]
                                             for s in group for r in s["relational"]) for who in IDS},
            relational_accepts=sum(r["agents"][who]["accepted"] for s in group for r in s["relational"] for who in IDS),
            communication={k:sum(s["source_counts"].get(k,0) for s in group)
                           for k in ("request","offer","feedback","observation","delivered")})
    return dict(version=VERSION,seed=seed,repeats=repeats,rounds=rounds,pairs=len(samples),
                organism_ticks=sum(len(s["relational"]) for s in samples)*2*ROUND_TICKS,
                heldout_tasks=len(samples)*rounds*TEST,summary=summary,samples=samples,
                external_validation=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--benchmark",action="store_true")
    p.add_argument("--repeats",type=int,default=6)
    p.add_argument("--seed",type=int,default=31_100_127)
    p.add_argument("--regime",choices=TENSIONS,default="ramp")
    p.add_argument("--rounds",type=int,default=3)
    p.add_argument("--full",action="store_true")
    p.add_argument("--stop-after",type=int)
    p.add_argument("--checkpoint",type=Path)
    p.add_argument("--resume",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.benchmark:
        result=benchmark(a.repeats,a.seed,a.rounds)
    else:
        pair=restore(a.resume) if a.resume else EvolutionPair(a.seed,a.regime,a.rounds,a.full)
        stop=pair.rounds if a.stop_after is None else a.stop_after
        if not pair.cycle<=stop<=pair.rounds:
            p.error("Invalid stopping cycle")
        while pair.cycle<stop:
            pair.step_round()
        if a.checkpoint:
            checkpoint(pair,a.checkpoint)
        result=pair.summary()
    raw=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    if a.output:
        a.output.write_text(raw+"\n",encoding="utf-8")
    else:
        print(raw)


if __name__=="__main__":
    main()
