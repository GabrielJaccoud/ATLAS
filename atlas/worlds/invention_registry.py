"""ATLAS handoff: verify and replay qualification; no automatic promotion."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from atlas.worlds.alexandria import initialize
from atlas.worlds.invention import VERSION, catalog_refs, install_schema
from atlas.worlds.invention_gate import CLUSTERS, N_PER, qualify
from atlas.worlds.mnemos import Memory, canonical, hash_obj

MAX_REPORT_BYTES=2_000_000


def ingest_report(memory,report):
    if not isinstance(report,dict) or report.get("version")!=VERSION or report.get("synthetic") is not True:
        raise ValueError("Unknown report")
    gates=report.get("qualification")
    if not isinstance(gates,list) or len(gates)>5:
        raise ValueError("Invalid gate report")
    refs=catalog_refs(initialize(memory))
    verified=[]
    for gate in gates:
        if not isinstance(gate,dict) or gate.get("clusters")!=CLUSTERS or gate.get("cases")!=CLUSTERS*N_PER*4:
            raise ValueError("Qualification budget mismatch")
        if type(gate.get("seed")) is not int or gate["seed"]<0 or gate["seed"]!=report["seed"]+991_000_013:
            raise ValueError("Invalid independent gate seed")
        nom=gate["nomination"]
        replay=qualify(nom["task"],nom,gate["seed"])
        if canonical(replay)!=canonical(gate):
            raise ValueError("Qualification replay mismatch")
        body={"status":gate["status"],"kind":"atlas_handoff_candidate","gate":gate,
              "catalog_references":refs[nom["task"]],"report_digest":hash_obj(report),
              "deployment":"not_authorized"}
        verified.append((hash_obj(body),body))
    install_schema(memory)
    with memory.db:
        for rid,body in verified:
            memory.db.execute("INSERT OR IGNORE INTO invention_receipt VALUES(?,?)",(rid,canonical(body)))
    return [{"id":rid,**body} for rid,body in verified]


def receipts(memory):
    install_schema(memory)
    out=[]
    for row in memory.db.execute("SELECT * FROM invention_receipt ORDER BY id"):
        body=json.loads(row["body"])
        if hash_obj(body)!=row["id"]:
            raise ValueError("Receipt integrity failure")
        if body.get("kind")=="atlas_handoff_candidate":
            out.append({"id":row["id"],**body})
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="nexus-meta.sqlite3")
    p.add_argument("--import-report",type=Path)
    a=p.parse_args()
    with Memory(a.db) as m:
        if a.import_report:
            if a.import_report.stat().st_size>MAX_REPORT_BYTES:
                raise ValueError("Report too large")
            result=ingest_report(m,json.loads(a.import_report.read_text(encoding="utf-8")))
        else:
            result=receipts(m)
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
