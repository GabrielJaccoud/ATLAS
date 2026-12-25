"""Paired ablations of NEXUS 0.13, with fixed labelled and test budgets."""
from __future__ import annotations

import argparse
import json
import time
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.ecosystem import (
    Policy, Ecosystem, REGIMES, SCENARIOS, STEPS, TRAIN, VERIFY, PROBES, NODES, VERSION, step,
)
from atlas.worlds.mnemos_benchmark import paired_ci, summarize
from atlas.worlds.mnemos import canonical, hash_obj

BASE = Policy()
GROUPS = {
    "uniform": replace(BASE,diverse=False),
    "adaptive": replace(BASE,adaptive_curriculum=True),
    "diverse": BASE,
    "no_coalition": replace(BASE,coalition=False),
    "no_homeostasis": replace(BASE,homeostasis=False),
    "no_ascent": replace(BASE,ascent=False),
    "flat_scale": replace(BASE,multiscale=False),
    "solo": replace(BASE,cocreate=False),
    "optical": replace(BASE,channel="optical"),
    "electromagnetic": replace(BASE,channel="electromagnetic"),
    "hybrid": replace(BASE,channel="hybrid"),
    "null": replace(BASE,channel="null"),
}
TEST = 26


def run(seed=132501, repeats=3, selected=None):
    if repeats<2:
        raise ValueError("Need at least two seed clusters")
    groups_to_run = {g:p for g,p in GROUPS.items() if selected is None or g in selected}
    if "diverse" not in groups_to_run:
        raise ValueError("Diverse reference required")
    records=defaultdict(list)
    totals=defaultdict(Counter)
    partnerships=defaultdict(Counter)
    wall=Counter()
    snapshots={}
    for rep in range(repeats):
        for regime in REGIMES:
            for scenario in SCENARIOS:
                base=seed+rep*10_000_019
                for name,policy in groups_to_run.items():
                    start=time.perf_counter()
                    net=Ecosystem(policy)
                    for c in range(STEPS):
                        rows=step(net,base,c,regime,scenario,TEST)
                        records[name].append({"seed":rep,"regime":regime,"scenario":scenario,"cycle":c,
                                              "metrics":summarize([(p,y) for p,y,_,_ in rows]),
                                              "transfer":summarize([(p,y) for p,y,d,_ in rows if d==12])})
                        raw=json.loads(canonical(net.snapshot()))
                        net=Ecosystem.restore(raw)
                        if hash_obj(net.snapshot())!=hash_obj(raw):
                            raise RuntimeError("Restore mismatch")
                    a=net.audit
                    assert a["train"]==sum(TRAIN)*len(NODES)
                    assert a["verify"]==STEPS*len(NODES)*12*3*VERIFY
                    assert a["probe"]==STEPS*TEST*PROBES
                    totals[name].update(a)
                    partnerships[name].update(net.coalition_memory)
                    wall[name]+=time.perf_counter()-start
                    if rep==0 and regime=="ramp" and scenario=="shift":
                        snapshots[name]=net.report()
    def metric(rs,key="brier",field="metrics"):
        return mean(r[field][key] for r in rs)
    groups={}
    for name,rs in records.items():
        a=totals[name]
        groups[name]={"policy":asdict(GROUPS[name]),
                      "metrics":{k:metric(rs,k) for k in ("brier","accuracy","ece","log_loss")},
                      "transfer_brier":metric(rs,field="transfer"),
                      "retention_brier":metric([r for r in rs if TRAIN[r["cycle"]]==0]),
                      "post_shift_brier":metric([r for r in rs if r["scenario"]=="shift" and r["cycle"]>=3]),
                      "predictions":sum(r["metrics"]["n"] for r in rs),"audit":dict(a),
                      "delivery":a["packet_delivered"]/a["packet_attempt"],
                      "mean_latency_ticks":a["packet_delay_ticks"]/a["packet_attempt"],
                      "mean_stress_after":a["stress_after_milli"]/1000/a["stress_samples"],
                      "top_coalitions":partnerships[name].most_common(12),
                      "seconds":wall[name],"restore_checks":len(rs)}
    compare={}
    for control in groups_to_run:
        if control=="diverse":
            continue
        diffs=[metric([r for r in records[control] if r["seed"]==i])-
               metric([r for r in records["diverse"] if r["seed"]==i]) for i in range(repeats)]
        gain=mean(diffs)
        compare[control+"->diverse"]={"gain":gain,"relative_reduction":gain/groups[control]["metrics"]["brier"],
                                     "cluster_ci95":paired_ci(diffs),"seed_differences":diffs}
    if "uniform" in groups_to_run and "adaptive" in groups_to_run:
        diffs=[metric([r for r in records["uniform"] if r["seed"]==i])-
               metric([r for r in records["adaptive"] if r["seed"]==i]) for i in range(repeats)]
        gain=mean(diffs)
        compare["uniform->adaptive"]={"gain":gain,"relative_reduction":gain/groups["uniform"]["metrics"]["brier"],
                                      "cluster_ci95":paired_ci(diffs),"seed_differences":diffs}
    regimes={f"{rg}/{sc}":{g:metric([r for r in rs if r["regime"]==rg and r["scenario"]==sc])
                           for g,rs in records.items()} for rg in REGIMES for sc in SCENARIOS}
    return {"version":VERSION,"seed":seed,"clusters":repeats,"sessions":repeats*len(REGIMES)*len(SCENARIOS),
            "steps":STEPS,"cases_per_step":TEST,"groups":groups,"comparisons":compare,"regimes":regimes,
            "sample_trajectories":{g:v for g,v in snapshots.items() if g in ("uniform","diverse","adaptive")},"synthetic":True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=132501)
    p.add_argument("--repeats",type=int,default=3)
    p.add_argument("--output",default="ecosystem-benchmark.json")
    p.add_argument("--groups",nargs="+",choices=tuple(GROUPS))
    a=p.parse_args()
    data=run(a.seed,a.repeats,a.groups)
    Path(a.output).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({g:{**v["metrics"],"transfer":v["transfer_brier"],"stress":v["mean_stress_after"]}
                      for g,v in data["groups"].items()},indent=2))
if __name__=="__main__":
    main()
