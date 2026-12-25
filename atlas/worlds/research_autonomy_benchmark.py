"""Matched synthetic evaluation; same research and final observation budgets."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from statistics import mean

from atlas.worlds.ecosystem import NODES, REGIMES, SCENARIOS, STEPS, PROBES
from atlas.worlds.mnemos_benchmark import paired_ci, summarize
from atlas.worlds.research_autonomy import Charter, ResearchLab, TRIAL_LABELS, VERSION

GROUPS={
    "scheduled":("scheduled",Charter()),
    "progress":("progress",Charter()),
    "no_help":("charter",Charter(cross_family_help=False)),
    "charter":("charter",Charter()),
    "shadow":("shadow",Charter()),
}
TEST=26


def gini(values):
    return sum(abs(a-b) for a in values for b in values)/(2*len(values)*sum(values)) if sum(values) else 0.


def run(seed=142512,repeats=4):
    if repeats<2:
        raise ValueError("Need independent seed clusters")
    records=defaultdict(list)
    totals=defaultdict(Counter)
    samples={}
    for i in range(repeats):
        base=seed+i*10_000_019
        for regime in REGIMES:
            for scenario in SCENARIOS:
                for group,(mode,charter) in GROUPS.items():
                    lab=ResearchLab(mode,charter)
                    predictions=[]
                    transfer=[]
                    for c in range(STEPS):
                        rows=lab.step(base,c,regime,scenario,TEST)
                        predictions.extend((p,y) for p,y,_ in rows)
                        transfer.extend((p,y) for p,y,d in rows if d==12)
                    total=lab.audit
                    expected=STEPS*charter.slots*TRIAL_LABELS
                    if total["labels"]!=expected or lab.world.audit["probe"]!=STEPS*TEST*PROBES:
                        raise RuntimeError("Budget not matched")
                    report=lab.report()
                    records[group].append({"seed":i,"regime":regime,"scenario":scenario,
                                           "metrics":summarize(predictions),"transfer":summarize(transfer),
                                           "mean_load":report["mean_load"],"coverage":report["coverage"],
                                           "gini":gini(list(report["grants_by_node"].values())),
                                           "max_load":total["max_load_milli"]/1000})
                    totals[group].update({k:v for k,v in total.items() if k!="max_load_milli"})
                    totals[group]["max_load_milli"]=max(totals[group]["max_load_milli"],total["max_load_milli"])
                    if i==0 and regime=="ramp" and scenario=="shift":
                        samples[group]={"report":report,"example_proposals":lab.proposal_log[-1]}
    def metric(rows,k="brier",field="metrics"):
        return mean(r[field][k] for r in rows)
    out={}
    for group,rs in records.items():
        out[group]={"mode":GROUPS[group][0],"charter":asdict(GROUPS[group][1]),
                    "metrics":{k:metric(rs,k) for k in ("brier","accuracy","ece","log_loss")},
                    "transfer_brier":metric(rs,field="transfer"),
                    "mean_load":mean(r["mean_load"] for r in rs),
                    "max_load":max(r["max_load"] for r in rs),
                    "mean_research_coverage":mean(r["coverage"] for r in rs),
                    "grant_gini":mean(r["gini"] for r in rs),
                    "predictions":sum(r["metrics"]["n"] for r in rs),"audit":dict(totals[group])}
    comparisons={}
    for other in GROUPS:
        if other=="charter":
            continue
        differences=[metric([r for r in records[other] if r["seed"]==i])-
                     metric([r for r in records["charter"] if r["seed"]==i]) for i in range(repeats)]
        gain=mean(differences)
        comparisons[f"{other}->charter"]={"gain":gain,"relative_loss_reduction":gain/out[other]["metrics"]["brier"],
                                          "cluster_ci95":paired_ci(differences),"cluster_differences":differences}
    conditions={f"{regime}/{scenario}":{g:metric([r for r in rs if r["regime"]==regime and r["scenario"]==scenario])
                for g,rs in records.items()} for regime in REGIMES for scenario in SCENARIOS}
    return {"version":VERSION,"seed":seed,"clusters":repeats,"sessions":repeats*len(REGIMES)*len(SCENARIOS),
            "steps":STEPS,"cases_per_step":TEST,"groups":out,"comparisons":comparisons,
            "conditions":conditions,"sample":samples["charter"],"synthetic":True,
            "label_budget_per_session":STEPS*Charter().slots*TRIAL_LABELS,"nodes":len(NODES)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=142512)
    p.add_argument("--repeats",type=int,default=4)
    p.add_argument("--output",default="research-autonomy-benchmark.json")
    a=p.parse_args()
    result=run(a.seed,a.repeats)
    Path(a.output).write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    for group,record in result["groups"].items():
        print(group,record["metrics"],"applied",record["audit"].get("applied",0),
              "help",record["audit"].get("help_applied",0),"gini",record["grant_gini"],flush=True)


if __name__=="__main__":
    main()
