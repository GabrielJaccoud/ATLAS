"""Preregistered equal-label, equal-candidate evaluation of META and HABITAT."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from atlas.worlds.habitat import Habitat, REGIMES, SCENARIOS
from atlas.worlds.metanexus import MetaHabitat, MODES, VERSION, legacy_evaluate
from atlas.worlds.mnemos_benchmark import paired_ci

ARMS=("legacy",)+MODES
METRICS=("mse","gap_precision","gap_recall","triage_precision","triage_recall","gap_brier",
         "gap_base_rate","alerts","false_alerts","verification","stable","false_reassurance",
         "reassurance_error","unseen_pairs","true_alerts","actual_gaps","triage_true","triage_false")

class LegacyControl(Habitat):
    def evaluate(self,seed,scenario):
        return legacy_evaluate(self,seed,scenario)

def run(seed=172501,repeats=3,cycles=12):
    if not 2<=repeats<=24 or not 1<=cycles<=24:
        raise ValueError("Invalid benchmark budget")
    rows=defaultdict(list)
    audit=defaultdict(Counter)
    meta=defaultdict(Counter)
    curves=defaultdict(lambda:defaultdict(list))
    for i in range(repeats):
        s=seed+i*10_000_019
        for regime in REGIMES:
            for scenario in SCENARIOS:
                budgets=set()
                for mode in ARMS:
                    h=LegacyControl("cooperative") if mode=="legacy" else MetaHabitat(mode)
                    started=perf_counter()
                    for c in range(cycles):
                        result=h.step(s,regime,scenario)
                        curves[mode][c].append(result["mse"])
                    rows[mode].append({"cluster":i,"regime":regime,"scenario":scenario,**result,
                       "seconds":perf_counter()-started,"method_candidates":len(getattr(h,"method_registry",{}))})
                    audit[mode].update(h.audit)
                    meta[mode].update(getattr(h,"meta_audit",{}))
                    budgets.add((h.audit["energy_spent"],h.audit["attempted_labels"],h.audit["candidate_tools"],result["n"]))
                if len(budgets)!=1:
                    raise RuntimeError("Unmatched budgets")
        print("completed cluster",i+1,flush=True)
    groups={m:{"metrics":{k:mean(r[k] for r in rs) for k in METRICS+("seconds","method_candidates")},
               "final_predictions":sum(r["n"] for r in rs),"audit":dict(audit[m]),"meta":dict(meta[m]),
               "learning_curve":[mean(curves[m][c]) for c in range(cycles)]} for m,rs in rows.items()}
    for m,rs in rows.items():
        def t(k,rs=rs):
            return sum(r[k] for r in rs)
        groups[m]["micro"]={"gap_precision":t("true_alerts")/max(1,t("alerts")),
            "gap_recall":t("true_alerts")/max(1,t("actual_gaps")),
            "triage_recall":t("triage_true")/max(1,t("actual_gaps")),
            "triage_precision":t("triage_true")/max(1,t("triage_true")+t("triage_false")),
            "false_alerts":t("false_alerts"),"actual_gaps":t("actual_gaps"),"missed_by_triage":t("actual_gaps")-t("triage_true")}
    comparisons={}
    for a,b in (("legacy","diagnostic"),("diagnostic","local"),("local","collective"),("legacy","collective")):
        data={}
        for metric in ("mse","gap_brier","false_alerts","triage_recall","verification"):
            diff=[mean(r[metric] for r in rows[b] if r["cluster"]==i)-
                  mean(r[metric] for r in rows[a] if r["cluster"]==i) for i in range(repeats)]
            data[metric]={"delta":mean(diff),"cluster_ci95":paired_ci(diff),"differences":diff}
        comparisons[a+"->"+b]=data
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":repeats,"cycles":cycles,
            "sessions_per_arm":repeats*len(REGIMES)*len(SCENARIOS),"groups":groups,
            "comparisons":comparisons,"conditions":{f"{regime}/{scenario}":{
                m:{k:mean(r[k] for r in rs if r["regime"]==regime and r["scenario"]==scenario)
                   for k in ("mse","gap_brier","triage_recall")} for m,rs in rows.items()}
                for regime in REGIMES for scenario in SCENARIOS},"sessions":dict(rows)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=172501)
    p.add_argument("--repeats",type=int,default=3)
    p.add_argument("--cycles",type=int,default=12)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    out=run(a.seed,a.repeats,a.cycles)
    Path(a.output).write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for m,g in out["groups"].items():
        print(m,g["metrics"],g["meta"],flush=True)

if __name__=="__main__":
    main()
