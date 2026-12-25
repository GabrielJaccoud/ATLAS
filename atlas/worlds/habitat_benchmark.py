"""Equal-budget comparative evaluation with independent final test samples."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from atlas.worlds.habitat import ACTORS, MODES, REGIMES, SCENARIOS, VERSION, Habitat
from atlas.worlds.mnemos_benchmark import paired_ci


def run(seed=162501,repeats=3,cycles=12):
    if not 2<=repeats<=24 or not 1<=cycles<=24:
        raise ValueError("Invalid benchmark budget")
    rows=defaultdict(list)
    audit=defaultdict(Counter)
    extern=defaultdict(Counter)
    curves=defaultdict(lambda:defaultdict(list))
    for i in range(repeats):
        s=seed+i*10_000_019
        for regime in REGIMES:
            for scenario in SCENARIOS:
                budgets=set()
                for mode in MODES:
                    h=Habitat(mode)
                    for c in range(cycles):
                        result=h.step(s,regime,scenario)
                        curves[mode][c].append(result["mse"])
                    r=h.report()
                    rows[mode].append({"cluster":i,"regime":regime,"scenario":scenario,**result,
                        "coverage":sum(h.grants[a]>0 for a in ACTORS)/len(ACTORS),
                        "domains_per_actor":mean(len(h.skills[a]) for a in ACTORS),
                        "atlas_candidates":r["atlas_candidates"],"mean_drive":mean(h.drive.values()),
                        "mean_load":mean(h.load.values())})
                    audit[mode].update(h.audit)
                    extern[mode].update(h.external.audit)
                    budgets.add((h.audit["energy_spent"],h.audit["attempted_labels"],h.audit["candidate_tools"],result["n"]))
                if len(budgets)!=1:
                    raise RuntimeError("Unmatched budgets")
        print("completed cluster",i+1,flush=True)
    keys=("mse","gap_precision","gap_recall","gap_accuracy","coverage","domains_per_actor",
          "unseen_pairs","atlas_candidates","mean_drive","mean_load")
    groups={m:{"metrics":{k:mean(r[k] for r in rs) for k in keys},
               "final_predictions":sum(r["n"] for r in rs),"audit":dict(audit[m]),"external":dict(extern[m]),
               "learning_curve":[mean(curves[m][c]) for c in range(cycles)]} for m,rs in rows.items()}
    comparisons={}
    for a,b in (("baseline","fixed"),("fixed","adaptive"),("adaptive","cooperative"),
                ("cooperative","ecosystem"),("baseline","ecosystem")):
        diff=[mean(r["mse"] for r in rows[a] if r["cluster"]==i)-
              mean(r["mse"] for r in rows[b] if r["cluster"]==i) for i in range(repeats)]
        comparisons[f"{a}->{b}"]={"gain":mean(diff),"cluster_ci95":paired_ci(diff),"differences":diff}
    conditions={f"{regime}/{scenario}":{m:mean(r["mse"] for r in rs if r["regime"]==regime and r["scenario"]==scenario)
                for m,rs in rows.items()} for regime in REGIMES for scenario in SCENARIOS}
    return {"version":VERSION,"synthetic":True,"seed":seed,"clusters":repeats,"cycles":cycles,
            "sessions_per_mode":repeats*len(REGIMES)*len(SCENARIOS),"groups":groups,
            "comparisons":comparisons,"conditions":conditions}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=162501)
    p.add_argument("--repeats",type=int,default=3)
    p.add_argument("--cycles",type=int,default=12)
    p.add_argument("--output",default="habitat-benchmark.json")
    a=p.parse_args()
    out=run(a.seed,a.repeats,a.cycles)
    Path(a.output).write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    for m,g in out["groups"].items():
        print(m,g["metrics"],flush=True)


if __name__=="__main__":
    main()
