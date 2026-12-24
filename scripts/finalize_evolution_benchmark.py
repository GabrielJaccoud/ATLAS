"""Archive compact paired observations and metrics for v0.10, preserving provenance."""
import argparse
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    data=json.loads(a.input.read_text(encoding="utf-8"))
    for sample in data["samples"]:
        for i,r in enumerate(sample["tasks"]):
            sample["tasks"][i]=dict(
                cycle=r["cycle"],tension=r["tension"],metrics={p:v["brier"] for p,v in r["metrics"].items()},
                accuracy={p:v["accuracy"] for p,v in r["metrics"].items()},
                states=r["states"],calibrations={w:dict(chosen=v["chosen"],rates=v["rates"],hash=v["hash"],
                                                       private_memory=v["private_memory"])
                                                 for w,v in r["calibrations"].items()},
                plans={g:dict(selected=v["selected"],fixed=v["fixed"],previous=v["previous"])
                       for g,v in r["plans"].items()},
                probes=r["probes"],independent_check=r["independent_check"],
                rescued_both_wrong=r["rescued_both_wrong"],harmed_both_correct=r["harmed_both_correct"])
        for i,r in enumerate(sample["relational"]):
            sample["relational"][i]=dict(cycle=r["cycle"],agents={w:dict(
                local=v["metrics"]["local"]["brier"],relational=v["metrics"]["relational"]["brier"],
                accepted=v["accepted"],private_unchanged=v["private_unchanged"])
                for w,v in r["agents"].items()})
    a.output.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
