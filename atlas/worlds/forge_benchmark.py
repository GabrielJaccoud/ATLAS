"""Matched synthetic experiment: fixed vs principles, tool creation and support."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from atlas.worlds.ecosystem import PROBES, REGIMES, SCENARIOS, STEPS
from atlas.worlds.forge import ACTORS, MODES, VERSION, ForgeLab
from atlas.worlds.mnemos_benchmark import paired_ci, summarize
from atlas.worlds.research_autonomy import Charter, TRIAL_LABELS
from atlas.worlds.research_autonomy_benchmark import gini

TEST=26


def run(seed=152501,repeats=4):
    if repeats<2:
        raise ValueError("Need independent seed clusters")
    records=defaultdict(list)
    totals=defaultdict(Counter)
    samples={}
    for i in range(repeats):
        base=seed+i*10_000_019
        for regime in REGIMES:
            for scenario in SCENARIOS:
                for mode in MODES:
                    lab=ForgeLab(mode)
                    predictions=[]
                    transfer=[]
                    for c in range(STEPS):
                        rows=lab.step(base,c,regime,scenario,TEST)
                        predictions.extend((p,y) for p,y,_ in rows)
                        transfer.extend((p,y) for p,y,d in rows if d==12)
                    audit=lab.audit
                    if audit["labels"]!=STEPS*Charter().slots*TRIAL_LABELS or lab.world.audit["probe"]!=STEPS*TEST*PROBES:
                        raise RuntimeError("Budget not matched")
                    records[mode].append({
                        "seed":i,"regime":regime,"scenario":scenario,
                        "metrics":summarize(predictions),"transfer":summarize(transfer),
                        "coverage":sum(lab.grants[n]>0 for n in ACTORS)/len(ACTORS),
                        "grant_gini":gini([lab.grants[n] for n in ACTORS]),
                        "mean_load":audit["load_sum_milli"]/(1000*audit["load_samples"]),
                        "max_load":audit["max_load_milli"]/1000})
                    totals[mode].update({k:v for k,v in audit.items() if k!="max_load_milli"})
                    totals[mode]["max_load_milli"]=max(totals[mode]["max_load_milli"],audit["max_load_milli"])
                    if i==0 and regime=="ramp" and scenario=="shift":
                        samples[mode]={"registered_tools":{k:v for k,v in lab.recipes.items() if v},
                                       "offers":{k:v for k,v in lab.offers.items() if v},
                                       "cells":lab.report()["cell_count"],
                                       "grants":{n:lab.grants[n] for n in ACTORS}}
        print("completed cluster",i+1,flush=True)
    def metric(rows,k="brier",field="metrics"):
        return mean(r[field][k] for r in rows)
    out={}
    for mode,rs in records.items():
        out[mode]={"metrics":{k:metric(rs,k) for k in ("brier","accuracy","ece","log_loss")},
                   "transfer_brier":metric(rs,field="transfer"),
                   "predictions":sum(r["metrics"]["n"] for r in rs),
                   "coverage":mean(r["coverage"] for r in rs),
                   "grant_gini":mean(r["grant_gini"] for r in rs),
                   "mean_load":mean(r["mean_load"] for r in rs),
                   "max_load":max(r["max_load"] for r in rs),"audit":dict(totals[mode])}
    comparisons={}
    for a,b in (("fixed","principles"),("principles","forge_internal"),("forge_internal","forge_external"),
                ("shadow","forge_external"),("fixed","forge_external")):
        diffs=[metric([r for r in records[a] if r["seed"]==i])-
               metric([r for r in records[b] if r["seed"]==i]) for i in range(repeats)]
        comparisons[f"{a}->{b}"]={"gain":mean(diffs),"cluster_ci95":paired_ci(diffs),"cluster_differences":diffs}
    conditions={f"{regime}/{scenario}":{g:metric([r for r in rs if r["regime"]==regime and r["scenario"]==scenario])
        for g,rs in records.items()} for regime in REGIMES for scenario in SCENARIOS}
    return {"version":VERSION,"seed":seed,"clusters":repeats,"sessions_per_mode":repeats*len(REGIMES)*len(SCENARIOS),
            "steps":STEPS,"cases_per_step":TEST,"groups":out,"comparisons":comparisons,"conditions":conditions,
            "examples":samples,"synthetic":True,"attempted_labels_per_session":STEPS*Charter().slots*TRIAL_LABELS,
            "final_probes_per_session":STEPS*TEST*PROBES}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=152501)
    p.add_argument("--repeats",type=int,default=4)
    p.add_argument("--output",default="forge-benchmark.json")
    a=p.parse_args()
    result=run(a.seed,a.repeats)
    Path(a.output).write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    for m,r in result["groups"].items():
        print(m,r["metrics"],"tools",r["audit"].get("tools_registered",0),"help",r["audit"].get("grant_help",0),flush=True)


if __name__=="__main__":
    main()
