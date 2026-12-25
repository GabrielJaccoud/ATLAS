"""Paired synthetic comparison. Same total probes and labelled calibration
budget, fixed test tapes, fresh seed clusters. No external data or truth
available to the decision engine. Compact 13-state architecture.
"""
from __future__ import annotations
import argparse
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from atlas.worlds.fractal import (
    Config, Network, VERSION, CYCLES, TRAIN, VERIFY, REGIMES, SCENARIOS, PROBES,
    calibration_data, test_cases, tension,
)
from atlas.worlds.mnemos import canonical, hash_obj
from atlas.worlds.mnemos_benchmark import summarize, paired_ci

GROUPS = {
    "dyad": Config(1,"flat"),
    "flat12": Config(12,"flat"),
    "hier12": Config(12,"hierarchy"),
    "ring12": Config(12,"ring"),
    "isolated12": Config(12,"adaptive",cross=False),
    "ungated12": Config(12,"adaptive",gate=False),
    "full7": Config(7),
    "full12": Config(12),
    "full13": Config(13),
    "full14": Config(14),
    "focus12": Config(12,focus=True),
}
TEST = 32


def run(seed=12250701,repeats=4):
    if repeats<2:
        raise ValueError("At least two seed clusters")
    records=defaultdict(list)
    audits=defaultdict(Counter)
    wall=Counter()
    links=defaultdict(Counter)
    coalitions=defaultdict(Counter)
    for rep in range(repeats):
        for regime in REGIMES:
            for scenario in SCENARIOS:
                networks={g:Network(c) for g,c in GROUPS.items()}
                for cycle in range(CYCLES):
                    t=tension(regime,cycle)
                    base=seed+rep*1_000_003+cycle*1009
                    cases=test_cases(base+601,TEST,t,scenario,cycle)
                    for g,cfg in GROUPS.items():
                        start=time.perf_counter()
                        n=networks[g]
                        priority=n.focus_routes()
                        train=calibration_data(base+11,cfg,TRAIN[cycle],t,scenario,cycle,priority)
                        verify=calibration_data(base+301,cfg,VERIFY,t,scenario,cycle,priority)
                        n.teach(train,verify,cycle,t,scenario)
                        before=hash_obj({k:v.history for k,v in n.nodes.items()})
                        predictions=[(n.decide(c.goal,c.tape,"AB"[j%2]),c.target)
                                     for j,c in enumerate(cases)]
                        if before!=hash_obj({k:v.history for k,v in n.nodes.items()}):
                            raise RuntimeError("Test mutated calibration data")
                        records[g].append({"seed":rep,"regime":regime,"scenario":scenario,
                                           "cycle":cycle,"metrics":summarize(predictions),
                                           "transfer":summarize([x for x,c in zip(predictions,cases,strict=True) if c.goal=="implies"])})
                        # Serialize/restore each cycle, without adding new evidence.
                        raw=json.loads(canonical(n.snapshot()))
                        restored=Network.restore(raw)
                        if hash_obj(restored.snapshot())!=hash_obj(raw):
                            raise RuntimeError("Restore mismatch")
                        networks[g]=restored
                        wall[g]+=time.perf_counter()-start
                for g,n in networks.items():
                    audits[g].update(n.audit)
                    links[g].update(n.links)
                    coalitions[g].update(n.coalitions)
    def metric(rs,key="brier",field="metrics"):
        return mean(r[field][key] for r in rs)
    groups={}
    for g,rs in records.items():
        groups[g]={"config":vars(GROUPS[g]),
                   "metrics":{k:metric(rs,k) for k in ("brier","accuracy","ece","log_loss")},
                   "no_training_brier":metric([r for r in rs if not TRAIN[r["cycle"]]]),
                   "transfer_brier":metric(rs,field="transfer"),
                   "post_drift_brier":metric([r for r in rs if r["scenario"]=="drift" and r["cycle"]>=3]),
                   "predictions":sum(r["metrics"]["n"] for r in rs),
                   "audit":dict(audits[g]),"top_links":links[g].most_common(20),
                   "top_coalitions":coalitions[g].most_common(12),
                   "wall_seconds":wall[g],"restore_checks":len(rs)}
        if groups[g]["predictions"]*PROBES!=audits[g]["test_probes"]:
            raise RuntimeError("Unequal decision budget")
    conditions={f"{r}/{s}":{g:metric([x for x in rs if x["regime"]==r and x["scenario"]==s])
                            for g,rs in records.items()} for r in REGIMES for s in SCENARIOS}
    timeline={g:[{"cycle":c, "brier":metric([x for x in rs if x["cycle"]==c]),
                  "drift_brier":metric([x for x in rs if x["cycle"]==c and x["scenario"]=="drift"])}
                 for c in range(CYCLES)] for g,rs in records.items()}
    comparisons={}
    for a,b in (("dyad","full12"),("flat12","full12"),("hier12","full12"),
                ("ring12","full12"),("isolated12","full12"),("ungated12","full12"),
                ("full7","full12"),("full13","full12"),("full14","full12"),
                ("full12","focus12"),("dyad","focus12")):
        d=[metric([x for x in records[a] if x["seed"]==i])-metric([x for x in records[b] if x["seed"]==i])
           for i in range(repeats)]
        diff=mean(d)
        comparisons[f"{a}->{b}"]={"brier_gain":diff,"relative_reduction":diff/groups[a]["metrics"]["brier"],
                                   "seed_cluster_ci95":paired_ci(d),"cluster_differences":d}
    return {"version":VERSION,"seed":seed,"repeats":repeats,
            "sessions":repeats*len(REGIMES)*len(SCENARIOS),"cycles":CYCLES,
            "test_per_cycle":TEST,"groups":groups,"conditions":conditions,
            "comparisons":comparisons,"timeline":timeline,"external_validation":False,
            "details":dict(records)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=12250701)
    p.add_argument("--repeats",type=int,default=4)
    p.add_argument("--output",default="fractal-benchmark.json")
    p.add_argument("--compact",action="store_true")
    a=p.parse_args()
    d=run(a.seed,a.repeats)
    if a.compact:
        d.pop("details")
    Path(a.output).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({g:row["metrics"] for g,row in d["groups"].items()},indent=2))
if __name__=="__main__":
    main()
