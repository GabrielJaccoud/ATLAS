"""One-command NEXUS v0.23 lab integration: experiments, ledger and audit.

Archive verification mode replays the transfer gates, not the entire benchmark.
Full reproduction generates all six reports without overwriting existing files.
No network access unless local health probe is opted into.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from atlas.worlds.alexandria import initialize
from atlas.worlds.invention import run_persistent
from atlas.worlds.invention_benchmark import run as run_invention
from atlas.worlds.invention_portfolio import run as run_portfolio
from atlas.worlds.invention_registry import ingest_report
from atlas.worlds.mnemos import Memory, hash_obj
from atlas.worlds.nexus_local import LocalSemanticBridge
from atlas.worlds.optical_instrument import run as run_instrument

VERSION="0.23.0"
PLAN=(
 ("invention-pilot-v0.20.json","0.20.0",201219,run_invention),
 ("invention-confirmation-v0.20.json","0.20.0",20472833,run_invention),
 ("invention-portfolio-pilot-v0.21.json","0.21.0",21019237,run_portfolio),
 ("invention-portfolio-confirmation-v0.21.json","0.21.0",216628393,run_portfolio),
 ("invention-instrument-pilot-v0.22.json","0.22.0",220603,run_instrument),
 ("invention-instrument-confirmation-v0.22.json","0.22.0",22967383,run_instrument),
)


def save_new(path,body):
    # Exclusive creation prevents accidental overwrite of previous evidence.
    with path.open("x",encoding="utf-8") as f:
        json.dump(body,f,indent=2,ensure_ascii=False,allow_nan=False)
        f.write("\n")


def execute(directory,db,*,reproduce=False,probe_local=False):
    directory=Path(directory)
    if reproduce:
        directory.mkdir(parents=True,exist_ok=True)
        collisions=[name for name,*_ in PLAN if (directory/name).exists()]
        if collisions:
            raise FileExistsError("Use a new experiment directory; archives cannot be overwritten")
    reports=[]
    for name,version,seed,fn in PLAN:
        path=directory/name
        if reproduce:
            result=fn(seed,3) if version in ("0.20.0","0.21.0") else fn(seed)
            save_new(path,result)
        else:
            if not path.is_file() or path.stat().st_size>2_000_000:
                raise ValueError("Missing or oversized archive "+name)
            result=json.loads(path.read_text(encoding="utf-8"))
        if result.get("version")!=version or result.get("seed")!=seed or result.get("synthetic") is not True:
            raise ValueError("Archive configuration mismatch "+name)
        reports.append((name,result))
    # Monotone fresh checkpoint, or fully resumed existing archive. Distinct
    # lab seed is independent of benchmark cases; no holdout feeds learning.
    checkpoint=run_persistent(db,23019107,"shift","adaptive")
    repeat=run_persistent(db,23019107,"shift","adaptive")
    if checkpoint!=repeat:
        raise RuntimeError("Persistent checkpoint replay mismatch")
    with Memory(db) as memory:
        lib=initialize(memory)
        handoff=[]
        for _,report in reports[:2]:
            handoff.extend(ingest_report(memory,report))
        health=LocalSemanticBridge(lib).health() if probe_local else {"status":"not_probed"}
    return {"version":VERSION,"mode":"full_reproduction" if reproduce else "archive_review_and_gate_replay",
            "archives":[{"file":name,"digest":hash_obj(r),"version":r["version"]} for name,r in reports],
            "checkpoint":{"id":checkpoint["campaign"],"cycles":checkpoint["cycles"],"actors":checkpoint["actors"],
                          "studies":checkpoint["studies"],"idempotent":True},
            "handoff":{"review_candidates":sum(r["status"]=="candidate_for_human_review" for r in handoff),
                       "rejected":sum(r["status"]=="rejected" for r in handoff),
                       "receipts":[r["id"] for r in handoff],"deployment":"not_authorized"},
            "local_services":health,
            "scope":"computational experiments; no deployment, no physical validation"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--receipt",type=Path,required=True)
    p.add_argument("--reproduce",action="store_true")
    p.add_argument("--probe-local",action="store_true")
    a=p.parse_args()
    if a.receipt.exists():
        raise FileExistsError("Receipt already exists")
    out=execute(a.directory,a.db,reproduce=a.reproduce,probe_local=a.probe_local)
    save_new(a.receipt,out)
    print(json.dumps(out,indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
