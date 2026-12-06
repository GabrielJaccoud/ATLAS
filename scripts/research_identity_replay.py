"""Repeat an identity replay from archived JSON files or directory of replay input."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from atlas.research.source_identity import SourceIndex, aliases


def replay(rows: list[dict]) -> dict:
    index = SourceIndex()
    prior = set()
    count = duplicates = conflicts = unique = 0
    producers = set()
    # Preserve a reproducible chronological ordering using archive filenames.
    def order(row):
        match = re.search(r"\d{8}T\d{6}Z", row["path"])
        return (match.group(0) if match else "", row["path"])
    for row in sorted(rows, key=order):
        producers.add(str(row.get("producer", "")))
        for finding in row["findings"]:
            count += 1
            old_identity = (str(finding.get("source_id") or "").strip() or
                            str(finding.get("source_url") or "").strip() or
                            f"{finding.get('title')}|{str(finding.get('summary'))[:300]}")
            prior.add(old_identity)
            keys = aliases(finding)
            matches = index.match(keys)
            if matches:
                duplicates += 1
                conflicts += len(matches) > 1
            else:
                unique += 1
            index.add(matches[0] if matches else str(count), keys)
    return {"evidence_stage": "historical_archive_identity_replay", "packages": len(rows),
            "source_records": count, "baseline_distinct_identities": len(prior),
            "new_distinct_identities": unique, "duplicate_sightings": duplicates,
            "conflicting_matches": conflicts, "producer_count": len(producers),
            "limitations": "Archive identities only; not a labeled ground truth for precision or scientific independence.",
            "paths": sorted(r["path"] for r in rows)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--archive-commit", required=True)
    args = parser.parse_args()
    rows = []
    for p in args.directory.rglob("*.json"):
        d = json.loads(p.read_text())
        if isinstance(d, list):
            rows.extend(d)
        else:
            rows.append({"path": str(p), "producer": d.get("producer"), "findings": d.get("findings", [])})
    result = replay(rows)
    result["archive_commit"] = args.archive_commit
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
