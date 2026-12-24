"""Preserve benchmark summary and paired per-cycle evidence compactly."""
import argparse
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    data=json.loads(args.benchmark.read_text())
    for sample in data["samples"]:
        for cycle in sample["results"]:
            for who,agent in cycle["agents"].items():
                decision=agent["choices"]["relational"]
                cycle["agents"][who]=dict(
                    metrics={p:{k:v[k] for k in ("brier","log_loss","accuracy")} for p,v in agent["metrics"].items()},
                    own_brier={p:v["brier"] for p,v in agent["own_metrics"].items()},
                    accepted=decision["accepted"],origin=decision["origin"],teaching_weight=agent["teaching_weight"],
                    private_unchanged=agent["private_unchanged"],private_fingerprint=agent["private_fingerprint"],
                    live_matches_replay=agent["live_metrics"]==agent["metrics"]["relational"])
    args.output.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
