"""Reproduce matched local-cell/source ablations, not an independent trial."""
import json
from pathlib import Path
from statistics import mean

from atlas.worlds.guardian import replay
from atlas.worlds.integration import IntegrationConfig, score_records, simulate

ROOT=Path(__file__).resolve().parents[1]
archive=json.loads((ROOT/"docs/research/guardian-benchmark-v0.6.json").read_text())
results=[]
for sample in archive["samples"]:
    if sample["regime"] not in ("low","ramp","blind_shift","high"):
        continue
    c=IntegrationConfig(seed=sample["seed"],regime=sample["regime"])
    baseline=simulate(c)
    local,_=replay(c,baseline,common_fault=True,local_cells=True)
    m=score_records(local,"guardian")
    results.append(dict(split=sample["split"],seed=sample["seed"],regime=sample["regime"],
                        local_only=m["brier"],source_only=sample["metrics"]["guardian_fractal7"]["brier"],
                        local_and_source=sample["metrics"]["guardian_cellular"]["brier"]))
summary={}
for split in ("historical","unseen"):
    summary[split]={}
    for regime in ("low","ramp","blind_shift","high"):
        group=[r for r in results if r["split"]==split and r["regime"]==regime]
        summary[split][regime]={k:mean(r[k] for r in group) for k in ("local_only","source_only","local_and_source")}
(ROOT/"docs/research/guardian-ablation-v0.6.json").write_text(json.dumps(dict(summary=summary,results=results),separators=(",",":"))+"\n")
