"""NEXUS v0.21: protected innovation portfolio and matched-budget comparison.

A strong weighted incumbent is calibrated on separate observations. An invention
can replace it only after winning on private selection, normal validation and
stress validation. New final cases (including stress) are never fed back.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from atlas.worlds.creative_synthesis import CONDITIONS, GRAMMAR, SINGLE, TASKS, cases, rng
from atlas.worlds.forge import ACTORS
from atlas.worlds.invention import measure, ood_case
from atlas.worlds.inventive_dsl import blend, compile_tree, mutate
from atlas.worlds.mnemos_benchmark import paired_ci

VERSION="0.21.0"
MODES=("weighted_guarded","inventive_guarded")
CAL=24
TRAIN=16
VALID=24
STRESS=24
TEST=24
FINAL_OOD=24
BUDGET=8
# Domain-motivated proposals, defined after the v0.20 negative results, to be
# tested on distinct seeds. No claim of global originality or biological proof.
X=tuple(("x",i) for i in range(4))
D={
 "network":[("diff",("mul",X[1],X[2]),("mul",("c",.25),("diff",("c",1),X[0]))),
            ("avg",("mul",X[1],X[2]),X[3]),("mul",X[1],X[2]),("min",X[1],X[2])],
 "memory":[("avg",("min",X[1],X[3]),X[0]),("avg",("mul",X[1],X[3]),X[0]),
           ("max",("min",X[0],X[1]),("min",X[1],X[3])),("avg",X[1],("min",X[0],X[3]))],
 "homeostasis":[("gate",("diff",X[2],X[3]),X[2],("avg",X[1],X[3])),
                ("avg",X[2],("max",X[0],X[1])),("min",X[2],("max",X[1],X[3])),
                ("avg",X[2],("min",X[0],X[1]))],
 "photon":[("gate",("mul",X[1],X[2]),("avg",X[1],X[2]),X[3]),
           ("avg",X[2],("min",X[1],X[3])),("max",("min",X[1],X[2]),("min",X[2],X[3])),
           ("avg",X[2],("max",X[1],X[3]))],
 "pipeline":[("avg",("min",X[1],X[2]),X[3]),("avg",("max",X[1],X[2]),X[3]),
             ("max",("min",X[0],X[1]),("min",X[2],X[3])),("avg",X[1],("min",X[2],X[3]))],
}


def stress_data(seed,actor,task,split,n):
    r=rng(seed,actor,task,split)
    return [ood_case(r,task) for _ in range(n)]


def calibrate(seed,task):
    # Selection on independent data across known regimes and stress only.
    rows=[x for c in CONDITIONS for x in cases(seed,"cal",0,task,c,"portfolio_cal",CAL)]
    rows+=stress_data(seed,"cal",task,"portfolio_cal_stress",CAL)
    return sorted([blend(w) for w in SINGLE+GRAMMAR],key=lambda p:(measure(task,p,rows)["score"],-p.nodes),reverse=True)


def decide(task,incumbent,alternatives,train,valid,stress):
    checked=[(measure(task,p,train)["score"]-.0005*p.nodes,p) for p in alternatives]
    best=max(checked,key=lambda x:x[0])[1]
    v0=measure(task,incumbent,valid)
    v1=measure(task,best,valid)
    s0=measure(task,incumbent,stress)
    s1=measure(task,best,stress)
    v=v1["score"]-v0["score"]
    s=s1["score"]-s0["score"]
    ok=best.tree!=incumbent.tree and v>.005 and s>.005
    if task=="photon":
        # Retain incumbent if false positives or missed signals increase
        # materially on either validation batch; zero positives is inconclusive.
        for a,b in ((v0,v1),(s0,s1)):
            if not b["neg"] or not b["pos"] or b["fp"]/b["neg"]-a["fp"]/a["neg"]>.05 or a["tp"]/a["pos"]-b["tp"]/b["pos"]>.05:
                ok=False
    return best if ok else incumbent,{"accepted":ok,"selected":best.tree,"validation_gain":v,"stress_gain":s,
                                      "incumbent":incumbent.tree,"chosen_nodes":(best if ok else incumbent).nodes}


def campaign(seed,condition,mode):
    if mode not in MODES or condition not in CONDITIONS:
        raise ValueError("Unknown portfolio mode/regime")
    calibration={t:calibrate(seed,t) for t in TASKS}
    result=[]
    for cycle in range(5):
        for i,actor in enumerate(ACTORS):
            task=TASKS[(i+cycle)%len(TASKS)]
            incumbent=calibration[task][0]
            common=calibration[task][:4]
            r=rng(seed,actor,cycle,task,"portfolio_proposal")
            weights=r.sample(calibration[task][4:],4)
            if mode==MODES[0]:
                alternatives=common+weights
            else:
                trees=list(D[task])
                # One independent mutation, never from final test results.
                trees[-1]=mutate(r,r.choice(trees[:3]))
                alternatives=common+[compile_tree(t) for t in trees]
            if len(alternatives)!=BUDGET:
                raise RuntimeError("Unmatched budget")
            fit=cases(seed,actor,cycle,task,condition,"portfolio_train",TRAIN)
            valid=cases(seed,actor,cycle,task,condition,"portfolio_valid",VALID)
            stress=stress_data(seed,actor,task,"portfolio_valid_stress"+str(cycle),STRESS)
            chosen,decision=decide(task,incumbent,alternatives,fit,valid,stress)
            test=cases(seed,actor,cycle,task,condition,"portfolio_test",TEST)
            ood=stress_data(seed,actor,task,"portfolio_test_stress"+str(cycle),FINAL_OOD)
            result.append({"actor":actor,"task":task,"cycle":cycle,"condition":condition,"mode":mode,
                           **decision,"nonlinear":chosen.nonlinear,"test":measure(task,chosen,test),
                           "test_base":measure(task,incumbent,test),"ood":measure(task,chosen,ood),
                           "ood_base":measure(task,incumbent,ood),"proposals":BUDGET,
                           "nodes_evaluated":sum(p.nodes for p in alternatives)})
    return result


def summary(rs):
    return {**{k:mean(e[k]["score"] for e in rs) for k in ("test","test_base","ood","ood_base")},
            "studies":len(rs),"accepted":sum(e["accepted"] for e in rs),"nonlinear":sum(e["nonlinear"] for e in rs),
            "proposals":len(rs)*BUDGET,"nodes_evaluated":sum(e["nodes_evaluated"] for e in rs),
            "cases":len(rs)*(TRAIN+VALID+STRESS+TEST+FINAL_OOD),
            "ood_regressions":sum(e["ood"]["score"]+1e-9<e["ood_base"]["score"] for e in rs),
            "test_regressions":sum(e["test"]["score"]+1e-9<e["test_base"]["score"] for e in rs)}


def run(seed,clusters):
    if type(seed) is not int or seed<0 or not 2<=clusters<=8:
        raise ValueError("Invalid portfolio benchmark")
    allrows=defaultdict(list)
    sessions=defaultdict(list)
    regimes=defaultdict(list)
    for i in range(clusters):
        for cond in CONDITIONS:
            s=seed+i*1_000_003
            for mode in MODES:
                start=perf_counter()
                rows=campaign(s,cond,mode)
                sessions[mode].append({"cluster":i,"condition":cond,"seconds":perf_counter()-start,**summary(rows)})
                allrows[mode].extend(rows)
                regimes[mode,cond].extend(rows)
        print("portfolio cluster",i+1,"complete",flush=True)
    comparisons={}
    for metric in ("test","ood"):
        diffs=[mean(r[metric] for r in sessions[MODES[1]] if r["cluster"]==i)-
               mean(r[metric] for r in sessions[MODES[0]] if r["cluster"]==i) for i in range(clusters)]
        comparisons[metric]={"delta":mean(diffs),"cluster_ci95":paired_ci(diffs),"diffs":diffs}
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":clusters,
            "groups":{m:{**summary(allrows[m]),"tasks":{t:summary([e for e in allrows[m] if e["task"]==t])
                                                         for t in TASKS}} for m in MODES},
            "regimes":{c:{m:summary(regimes[m,c]) for m in MODES} for c in CONDITIONS},
            "sessions":dict(sessions),"comparisons":comparisons,
            "calibration_cases_per_session":len(TASKS)*CAL*4,
            "status":"research_only_not_deployed"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--clusters",type=int,default=3)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=run(a.seed,a.clusters)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for m,r in result["groups"].items():
        print(m,r["test"],r["ood"],r["nonlinear"],r["ood_regressions"],r["test_base"],r["ood_base"])
    print(result["comparisons"])


if __name__=="__main__":
    main()
