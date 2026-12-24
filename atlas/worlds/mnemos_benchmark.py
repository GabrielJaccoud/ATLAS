"""NEXUS v0.11, preregistered-style six-arm synthetic task comparison.

Uses the v0.10 observation/update primitives and a real SQLite memory.
Organisms' private learning subsystems are reconstructed on every cycle.
This is NOT a full neural/aggregate simulation; use EvolutionPair for that.
"""
from __future__ import annotations
import argparse
import json
import math
import random
import statistics
import tempfile
import time
from collections import Counter
from pathlib import Path

from atlas.worlds.evolution import BASE_RATES, BUDGET, contract, posterior, goal_probability
from atlas.worlds.mnemos import Memory, hash_obj
from atlas.worlds.evidence_gate import independent_origins, verified_choice

VERSION="0.11.0"
GROUPS=("A","B","C","D","E","F")
REGIMES=("low","medium","high","ramp")
SCENARIOS=("stable","drift","poison")
GOALS=("xor","and","or","implies")
CYCLES=6
TRAIN=(24,8,0,8,0,0)
VERIFY=32
TEST=96
MARGIN=.001

def prob(goal,p,q):
    if goal=="implies":
        return 1-p*(1-q)
    return goal_probability(goal,p,q)

def actual(regime,scenario,cycle):
    tension={"low":.15,"medium":.5,"high":.85,"ramp":.15+.70*cycle/(CYCLES-1)}[regime]
    base=BASE_RATES
    if scenario=="drift" and cycle>=3:
        base=tuple(tuple(reversed(x)) for x in base)
    return tuple(tuple(contract(r,tension) for r in a) for a in base)

def rows(seed,n,rates):
    rng=random.Random(seed)
    out=[]
    for i in range(n):
        truth=tuple(rng.randrange(2) for _ in range(2))
        goal=GOALS[i%4]
        tape=tuple(tuple(tuple(t if rng.random()<rates[a][f] else 1-t for _ in range(BUDGET))
                         for f,t in enumerate(truth)) for a in range(2))
        out.append((goal,tape,truth,int(prob(goal,*truth))))
    return out

def counts(train,a):
    return [sum(tape[a][f][0]==truth[f] for _,tape,truth,_ in train) for f in range(2)]

def rate(records,cycle,mode="all",dedup=False):
    if dedup:
        records,_=independent_origins(records,origin=lambda r:r["origin"],
                                     content=lambda r:(r["body"]["n"],tuple(r["body"]["wins"])))
    wins=[0.,0.]
    total=0.
    for r in records:
        age=cycle-r["cycle"]
        if age<0:
            raise ValueError("Future memory")
        weight=1. if mode=="all" else .5**age
        n=r["body"]["n"]
        if n<0 or any(not 0<=k<=n for k in r["body"]["wins"]):
            raise ValueError("Invalid evidence")
        total+=weight*n
        for f in range(2):
            wins[f]+=weight*r["body"]["wins"][f]
    return tuple((2+w)/(4+total) for w in wins) if total else (.65,.65)

def assess(r,verify,a):
    return statistics.mean((posterior(.5,tape[a][f][0],r[f])-truth[f])**2
                          for _,tape,truth,_ in verify for f in range(2))

def select(candidates,verify,a,base):
    return verified_choice(candidates,lambda r:assess(r,verify,a),base,MARGIN)

def build_memory(m,group,train,cycle,scenario):
    if not train:
        return
    for a,who in enumerate("AB"):
        origin=f"{who}:{cycle}"
        body={"n":len(train),"wins":counts(train,a)}
        m.append(who,"private",cycle,"calibration",origin,body)
        if group in "CDEF":
            offered=body
            if scenario=="poison" and cycle in (1,3):
                offered={"n":body["n"],"wins":[body["n"]-w for w in body["wins"]]}
            m.append(who,"shared",cycle,"offer",origin,offered)
            if scenario=="poison" and cycle in (1,3):
                # Distinct message body (echo metadata), same dependent origin.
                for echo in range(3):
                    echo_body=offered if echo<2 else body
                    m.append(who,"shared",cycle,"offer",origin,{**echo_body,"echo":echo})

def calibration(m,group,cycle,verify):
    rates=[]
    audit=[]
    for a,who in enumerate("AB"):
        if group in "AB":
            learned=rate(m.read(who,"calibration",through=cycle),cycle)
            rates.append(learned)
            audit.append({"selected":"private","rates":learned})
            continue
        # The receiver learns the OTHER identity's capabilities via its
        # explicitly published calibration reports. No private read-through.
        receiver="BA"[a]
        offers=[r for r in m.read(receiver,"offer",shared=True,through=cycle) if r["owner"]==who]
        raw=rate(offers,cycle)
        if group in "CD":
            rates.append(raw)
            audit.append({"selected":"unverified","rates":raw})
            continue
        # Retain a prior validated model, but never automatically absorb a
        # new report. Verify on a fresh, independent probe/label set.
        prior=m.read(receiver,"revision",through=cycle-1)
        previous=tuple(prior[-1]["body"]["rates"]) if prior else (.65,.65)
        clean=rate(offers,cycle,dedup=True)
        candidates={"previous":previous,"default":(.65,.65),"history":clean}
        if group=="F":
            candidates["temporal"]=rate(offers,cycle,"recent",True)
            latest=[r for r in offers if r["cycle"]==cycle]
            if latest:
                candidates["recent"]=rate(latest,cycle,dedup=True)
        learned,chosen,scores=select(candidates,verify,a,"previous")
        reject=assess(raw,verify,a)>scores[chosen]+MARGIN
        conflicts=sum(len({tuple(r["body"]["wins"]) for r in offers if r["origin"]==o})>1
                      for o in {r["origin"] for r in offers})
        # Store only the explicit recipient's derived decision, not the
        # teacher's private evidence; trace provenance and duplicate count.
        record={"rates":learned,"selected":chosen,"verification":scores,
                "raw_score":assess(raw,verify,a),"raw_rejected":reject,
                "dependencies":sorted({r["origin"] for r in offers}),
                "duplicate_reports":len(offers)-len({r["origin"] for r in offers}),
                "conflicts":conflicts}
        m.append(receiver,"private",cycle,"revision",f"review:{who}:{cycle}",record)
        m.append(receiver,"shared",cycle,"feedback",f"review:{who}:{cycle}",
                 {"recipient":who,"selected":chosen,"raw_rejected":reject,
                  "validation_gain":scores["previous"]-scores[chosen],
                  "dependencies":record["dependencies"],"conflicts":conflicts})
        rates.append(learned)
        audit.append(record)
    return tuple(rates),audit

def forecast(tape,goal,rates,group,solo):
    p=[.5,.5]
    use=[[0,0],[0,0]]
    links=Counter()
    work=0
    def probe(a,f):
        j=use[a][f]
        use[a][f]+=1
        p[f]=posterior(p[f],tape[a][f][j],rates[a][f])
        links[f"{'AB'[a]}:{f}"]+=1
    if group in "AB":
        for f in (0,1,0,1):
            probe(solo,f)
    elif group in "CDE":
        for f in (0,1,0,1):
            probe(f,f)
    else:
        # New connectivity: select a specialist by verified reliability.
        # Two-step planning uses possible observations, never future tape.
        specialists=tuple(max(range(2),key=lambda a:abs(rates[a][f]-.5)) for f in range(2))
        for f in (0,1):
            probe(specialists[f],f)
        def risk(state):
            v=prob(goal,*state)
            return v*(1-v)
        def expected(state,f,depth):
            nonlocal work
            work+=1
            r=rates[specialists[f]][f]
            w=state[f]*r+(1-state[f])*(1-r)
            vals=[]
            for bit in (0,1):
                z=list(state)
                z[f]=posterior(state[f],bit,r)
                vals.append(risk(z) if depth==1 else min(expected(z,k,depth-1) for k in (0,1)))
            return (1-w)*vals[0]+w*vals[1]
        for depth in (2,1):
            f=min(range(2),key=lambda f,d=depth:expected(p,f,d))
            probe(specialists[f],f)
    assert sum(links.values())==BUDGET
    return prob(goal,*p),links,work

def summarize(predictions):
    # ECE with ten equal-width probability bins (positive class frequency).
    # No labels feed back into the learner.
    n=len(predictions)
    buckets=[[] for _ in range(10)]
    for p,y in predictions:
        buckets[min(9,int(10*p))].append((p,y))
    return {"n":n,"brier":statistics.mean((p-y)**2 for p,y in predictions),
            "accuracy":statistics.mean(int((p>=.5)==y) for p,y in predictions),
            "log_loss":-statistics.mean(math.log(max(1e-12,p if y else 1-p)) for p,y in predictions),
            "ece":sum(len(b)/n*abs(statistics.mean(p for p,y in b)-statistics.mean(y for p,y in b))
                       for b in buckets if b)}

def paired_ci(diffs,seed=527):
    r=random.Random(seed)
    n=len(diffs)
    boot=sorted(statistics.mean(r.choices(diffs,k=n)) for _ in range(2000))
    return [boot[50],boot[1949]]

def run(seed=41100731,repeats=8):
    if repeats<2:
        raise ValueError("At least two seed clusters")
    results=[]
    by={g:[] for g in GROUPS}
    elapsed=Counter()
    for rep in range(repeats):
      for regime in REGIMES:
       for scenario in SCENARIOS:
        with tempfile.TemporaryDirectory() as tmp:
         previous={}
         for cycle in range(CYCLES):
          ar=actual(regime,scenario,cycle)
          base=seed+rep*1_000_003+cycle*1009
          train=rows(base+11,TRAIN[cycle],ar)
          verify=rows(base+301,VERIFY,ar)
          test=rows(base+601,TEST,ar)
          splits=[hash_obj(x) for x in (train,verify,test)]
          assert len(set(splits))==3
          for g in GROUPS:
            start=time.perf_counter()
            path=Path(tmp)/(g+".db") if g in "BDEF" else ":memory:"
            with Memory(path) as memory:
                # Closing at the preceding cycle and reconstructing the
                # learning state from rows is the restart intervention.
                if g in "BDEF" and cycle:
                    before=[memory.fingerprint(w) for w in "AB"]
                    assert before==previous[g]
                build_memory(memory,g,train,cycle,scenario)
                rates,audit=calibration(memory,g,cycle,verify)
                before_test=[memory.fingerprint(w) for w in "AB"]
                predictions=[]
                transfer=[]
                links=Counter()
                operations=0
                for i,(goal,tape,_,y) in enumerate(test):
                    p,used,work=forecast(tape,goal,rates,g,(i//4+i%4)%2)
                    predictions.append((p,y))
                    links.update(used)
                    operations+=work
                    if goal=="implies":
                        transfer.append((p,y))
                assert before_test==[memory.fingerprint(w) for w in "AB"]
                if g in "BDEF":
                    previous[g]=before_test
                elapsed[g]+=time.perf_counter()-start
                value=summarize(predictions)
                record=dict(seed=rep,regime=regime,scenario=scenario,cycle=cycle,
                            group=g,metrics=value,transfer=summarize(transfer),links=dict(links),
                            probes=sum(links.values()),planning_evaluations=operations,training_cases=len(train),
                            verification_cases=VERIFY if g in "EF" else 0,
                            calibration=audit,restored=bool(cycle and g in "BDEF"))
                by[g].append(record)
                results.append(record)
    def metric(records,key="brier",field="metrics"):
        return statistics.mean(r[field][key] for r in records)
    summary={}
    for g,rs in by.items():
        summary[g]={"metrics":{k:metric(rs,k) for k in ("brier","accuracy","log_loss","ece")},
           "transfer_brier":metric(rs,field="transfer"),
           "no_training_brier":metric([r for r in rs if not r["training_cases"]]),
           "drift_after_brier":metric([r for r in rs if r["scenario"]=="drift" and r["cycle"]>=3]),
           "poison_brier":metric([r for r in rs if r["scenario"]=="poison"]),
           "predictions":sum(r["metrics"]["n"] for r in rs),"probes":sum(r["probes"] for r in rs),
           "planning_evaluations":sum(r["planning_evaluations"] for r in rs),
           "verification_cases":sum(r["verification_cases"] for r in rs),
           "wall_seconds":elapsed[g],"restart_checks":sum(r["restored"] for r in rs),
           "raw_rejected":sum(a.get("raw_rejected",False) for r in rs for a in r["calibration"]),
           "duplicate_reports":sum(a.get("duplicate_reports",0) for r in rs for a in r["calibration"]),
           "conflicts":sum(a.get("conflicts",0) for r in rs for a in r["calibration"])}
    comparisons={}
    for a,b in (("A","B"),("A","C"),("B","D"),("C","D"),("D","E"),("E","F"),("A","F"),("B","F")):
        sd=[metric([r for r in by[a] if r["seed"]==s])-metric([r for r in by[b] if r["seed"]==s])
            for s in range(repeats)]
        diff=metric(by[a])-metric(by[b])
        comparisons[f"{a}->{b}"]={"brier_gain":diff,"relative_reduction":diff/metric(by[a]),
                                    "seed_cluster_ci95":paired_ci(sd)}
    # Larger than zero means better than comparison baseline.
    by_condition={f"{reg}/{sc}":{g:metric([r for r in rs if r["regime"]==reg and r["scenario"]==sc])
                               for g,rs in by.items()} for reg in REGIMES for sc in SCENARIOS}
    timeline={g:[{"cycle":c,"brier":metric([r for r in rs if r["cycle"]==c]),
                  "drift_brier":metric([r for r in rs if r["cycle"]==c and r["scenario"]=="drift"]),
                  "links":dict(sum((Counter(r["links"]) for r in rs if r["cycle"]==c and r["scenario"]=="drift"),Counter()))}
                 for c in range(CYCLES)] for g,rs in by.items()}
    return dict(version=VERSION,seed=seed,repeats=repeats,sessions=repeats*len(REGIMES)*len(SCENARIOS),
                cycles=CYCLES,test_per_cycle=TEST,groups=summary,comparisons=comparisons,
                conditions=by_condition,timeline=timeline,external_validation=False,
                details=results)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--seed",type=int,default=41100731)
    p.add_argument("--repeats",type=int,default=8)
    p.add_argument("--output",default="mnemos-benchmark.json")
    p.add_argument("--compact",action="store_true",help="Save summaries only (reproducible from seed)")
    a=p.parse_args()
    result=run(a.seed,a.repeats)
    if a.compact:
        result.pop("details")
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result["groups"],indent=2))
if __name__=="__main__":
    main()
