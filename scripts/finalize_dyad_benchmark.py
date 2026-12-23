"""Preserve the initial run, repeat the cut with route-isolated RNGs, and summarize.

The non-cut experiments had zero loss; the RNG change cannot affect delivered
messages there. Additional joint action metrics are collected in the repeated
cut and an independently seeded cooperation study.
"""
import json
from pathlib import Path
from statistics import mean

from atlas.worlds.dyad import Dyad, DyadConfig, SCENARIOS, VARIANTS, summarize_samples

root=Path(__file__).resolve().parents[1]
path=root/"docs/research/dyad-benchmark-v0.7.json"
pilot=root/"docs/research/dyad-pilot-v0.7.json"
if not pilot.exists():
    pilot.write_bytes(path.read_bytes())
archive=json.loads(pilot.read_text())
samples=[r for r in archive["samples"] if r["scenario"]!="cut"]
for i in range(archive["repeats"]):
    seed=8_130_019+1_027*i
    for variant in ("isolated","source","dual"):
        run=Dyad(DyadConfig(seed=seed,**SCENARIOS["cut"],**VARIANTS[variant])).run()
        samples.append(dict(seed=seed,scenario="cut",variant=variant,metrics=run["metrics"],
                            transport=run["transport"],social=run["social"],coordination=run["coordination"],
                            organism_states=run["organism_states"]))
archive["samples"]=samples
archive["summary"]=summarize_samples(samples)
archive["repeated_cut_runs"]=archive["repeats"]*3
archive["pilot_preserved"]=pilot.name
archive["seed_bootstrap_note"]="Resample paired seed-level improvements, 1000 deterministic replicates; small descriptive intervals, not confirmation on biological data."
path.write_text(json.dumps(archive,ensure_ascii=False,separators=(",",":"))+"\n")
# New seed family, prespecified comparison of joint action outcomes.
cooperation=[]
for i in range(8):
    seed=10_170_019+1_033*i
    for variant in ("isolated","direct","source"):
        run=Dyad(DyadConfig(seed=seed,**SCENARIOS["asymmetric"],**VARIANTS[variant])).run()
        cooperation.append(dict(seed=seed,variant=variant,metrics=run["metrics"],coordination=run["coordination"]))
joint={}
for variant in ("isolated","direct","source"):
    g=[r for r in cooperation if r["variant"]==variant]
    joint[variant]={k:mean(r["coordination"][k] for r in g) for k in ("both_correct","both_act","action_agreement","mean_belief_gap")}
    joint[variant]["brier"]={who:mean(r["metrics"][who]["brier"] for r in g) for who in ("A","B")}
(root/"docs/research/dyad-cooperation-v0.7.json").write_text(json.dumps(dict(repeats=8,summary=joint,samples=cooperation,
                                                    external_validation=False),separators=(",",":"))+"\n")
