"""Paired synthetic interdisciplinary synthesis comparison."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from atlas.worlds.mnemos_benchmark import paired_ci
from atlas.worlds.creative_synthesis import CONDITIONS, MODES, VERSION, TASKS, campaign, summarize


def run(seed=192501,clusters=4):
    if not 2<=clusters<=20:
        raise ValueError("Invalid benchmark clusters")
    rows=defaultdict(list)
    sessions=defaultdict(list)
    grouped=defaultdict(list)
    for i in range(clusters):
        s=seed+i*10_000_019
        for condition in CONDITIONS:
            budgets=set()
            for mode in MODES:
                start=perf_counter()
                data=campaign(s,condition,mode)
                report=summarize(data)
                budgets.add(tuple(report["audit"][k] for k in ("studies","observations","candidates","tests")))
                sessions[mode].append({"cluster":i,"condition":condition,"seconds":perf_counter()-start,**report})
                rows[mode].extend(data)
                grouped[mode,condition].extend(data)
            if len(budgets)!=1:
                raise RuntimeError("Unmatched study budget")
        print("completed cluster",i+1,flush=True)
    comparisons={}
    for a,b in zip(MODES,MODES[1:],strict=False):
        diffs=[mean(r["score"] for r in sessions[b] if r["cluster"]==i)-
               mean(r["score"] for r in sessions[a] if r["cluster"]==i) for i in range(clusters)]
        comparisons[a+"->"+b]={"delta":mean(diffs),"cluster_ci95":paired_ci(diffs),"differences":diffs}
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":clusters,
            "groups":{m:summarize(rs) for m,rs in rows.items()},"comparisons":comparisons,
            "conditions":{c:{m:summarize(grouped[m,c]) for m in MODES} for c in CONDITIONS},
            "sessions":dict(sessions),"tasks":TASKS}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=192501)
    p.add_argument("--clusters",type=int,default=4)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    result=run(a.seed,a.clusters)
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for m,data in result["groups"].items():
        print(m,data["score"],data["baseline"],data["audit"],flush=True)


if __name__=="__main__":
    main()
