"""Run paired invention, cooperation, adaptation and independent qualification."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from atlas.worlds.creative_synthesis import CONDITIONS
from atlas.worlds.invention import MODES, VERSION, campaign, summary
from atlas.worlds.invention_gate import nominate, qualify
from atlas.worlds.mnemos_benchmark import paired_ci


def run(seed,clusters=3):
    if type(seed) is not int or seed<0 or not 2<=clusters<=12:
        raise ValueError("Invalid benchmark configuration")
    grouped=defaultdict(list)
    sessions=defaultdict(list)
    bycond=defaultdict(list)
    for i in range(clusters):
        s=seed+i*100_003
        for cond in CONDITIONS:
            budgets=set()
            for mode in MODES:
                start=perf_counter()
                rows=[{**r,"cluster":i} for r in campaign(s,cond,mode)]
                part=summary(rows)
                budgets.add((part["studies"],part["cases"],part["proposals"]))
                grouped[mode].extend(rows)
                bycond[mode,cond].extend(rows)
                sessions[mode].append({"cluster":i,"condition":cond,"seconds":perf_counter()-start,
                                       **{k:v for k,v in part.items() if k!="tasks"}})
            if len(budgets)!=1:
                raise RuntimeError("Unmatched proposal budget")
        print("cluster",i+1,"complete",flush=True)
    comparisons={}
    for mode in MODES[1:]:
        comparisons[mode]={}
        for metric in ("test","ood"):
            diffs=[mean(r[metric] for r in sessions[mode] if r["cluster"]==i)-
                   mean(r[metric] for r in sessions["weighted"] if r["cluster"]==i) for i in range(clusters)]
            comparisons[mode][metric]={"delta":mean(diffs),"ci95_clusters":paired_ci(diffs),"cluster_deltas":diffs}
    nominations=nominate([e for mode in MODES[1:] for e in grouped[mode]])
    gate=[qualify(t,c,seed+991_000_013) for t,c in sorted(nominations.items())]
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":clusters,
            "groups":{m:summary(rs) for m,rs in grouped.items()},
            "regimes":{c:{m:summary(bycond[m,c]) for m in MODES} for c in CONDITIONS},
            "sessions":dict(sessions),"comparisons":comparisons,"qualification":gate}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--clusters",type=int,default=3)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    result=run(args.seed,args.clusters)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for mode,row in result["groups"].items():
        print(mode,row["test"],row["ood"],row["nonlinear"],row["peer_used"])
    print("qualification",[(r["nomination"]["task"],r["status"],r["mean_gain"]) for r in result["qualification"]])


if __name__=="__main__":
    main()
