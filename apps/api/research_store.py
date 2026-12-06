"""One transactional ingestion path for all research producers."""
from datetime import datetime, timezone
import hashlib

from sqlalchemy import select, text

from atlas.research.assimilation import research_capsule
from atlas.research.source_identity import SourceIndex, aliases

from .db import Record, SessionLocal


def _index(db):
    idx = SourceIndex()
    findings = db.scalars(select(Record).where(Record.kind == "research_finding")).all()
    for row in findings:
        idx.add(row.external_id, aliases(row.data))
    packages = db.scalars(select(Record).where(Record.kind == "research_intake_batch")).all()
    for row in packages:
        for sighting in row.data.get("source_sightings", []):
            idx.add(sighting["finding_id"], aliases(sighting["finding"]))
    return idx, findings, packages


def ingest(request, package_id: str, channel: str) -> dict:
    with SessionLocal() as db:
        # Serialize only research ingestion across workers, without changing roles or permissions.
        dialect = db.get_bind().dialect.name
        if dialect == "postgresql":
            db.execute(text("SELECT pg_advisory_xact_lock(712986311)"))
        elif dialect == "sqlite":
            db.execute(text("BEGIN IMMEDIATE"))
        else:
            raise RuntimeError("Research ingestion locking unsupported for database dialect.")
        idx, _, packages = _index(db)
        previous = max((r for r in packages if r.external_id == package_id), key=lambda r: r.id, default=None)
        now = datetime.now(timezone.utc).isoformat()
        inserted = []
        sightings = []
        ids = []
        for finding in request.findings:
            raw = finding.model_dump()
            keys = aliases(raw)
            matches = idx.match(keys)
            external_id = matches[0] if matches else "research_finding:" + hashlib.sha256(min(keys).encode()).hexdigest()[:32]
            if not matches:
                data = {**raw, "finding_id": external_id, "producer": request.producer,
                        "batch_id": request.batch_id, "generated_at": request.generated_at,
                        "ingested_at": now, "triage_status": "unverified", "source_verification": "pending"}
                row = Record(kind="research_finding", external_id=external_id, title=finding.title,
                             body=finding.summary, data=data)
                db.add(row)
                inserted.append(data)
            # Conflicting aliases are retained and flagged, not merged destructively.
            idx.add(external_id, keys)
            sightings.append({"finding_id": external_id, "finding": raw, "matched_ids": matches,
                              "identity_conflict": len(matches) > 1})
            ids.append(external_id)
        package = {"package_id": package_id, "batch_id": request.batch_id, "producer": request.producer,
                   "generated_at": request.generated_at, "ingested_at": now,
                   "status": "imported" if request.findings else "completed_no_findings",
                   "ingestion_channel": channel, "archive_path": request.archive_path,
                   "report_path": request.report_path, "archive_commit": request.archive_commit,
                   "workflow_run_id": request.workflow_run_id, "workflow_run_url": request.workflow_run_url,
                   "received_count": len(ids), "inserted_count": len(inserted),
                   "duplicate_count": len(ids)-len(inserted), "finding_ids": ids,
                   "source_sightings": sightings, "dedup_version": "1.0.0",
                   "asas_handoff": research_capsule(package_id, ids, [f.ministry_id for f in request.findings]),
                   "report_summary": request.report, "revision": int(previous.data.get("revision", 0))+1 if previous else 1}
        db.add(Record(kind="research_intake_batch", external_id=package_id,
                      title=request.batch_id or request.producer,
                      body=f"{len(ids)} achados; {len(inserted)} novos.", data=package))
        db.commit()
        return {"received": len(ids), "inserted": len(inserted), "duplicates": len(ids)-len(inserted),
                "package": package, "findings": inserted}


def historical_identity_audit() -> dict:
    with SessionLocal() as db:
        idx, findings, packages = _index(db)
        latest = {}
        for row in packages:
            if row.external_id not in latest or latest[row.external_id].id < row.id:
                latest[row.external_id] = row
        conflicts = idx.conflicts()
        return {"evidence_stage": "historical_database_audit", "finding_records": len(findings),
                "distinct_record_ids": len({r.external_id for r in findings}),
                "packages": len(latest), "producers": sorted({str(r.data.get("producer", "")) for r in latest.values()}),
                "duplicate_sightings": sum(int(r.data.get("duplicate_count", 0)) for r in latest.values()),
                "alias_conflicts": conflicts, "conflict_count": len(conflicts),
                "legacy_packages_without_sightings": sum("source_sightings" not in r.data for r in latest.values()),
                "limitations": "Identidade de fonte não prova independência científica; histórico antigo pode não conter os identificadores alternativos."}
