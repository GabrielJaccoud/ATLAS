"""Conservative audit of explicitly normalized claims; no automatic truth inference."""

from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints, model_validator

VERSION = "0.1.0"
Key = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claim_id: Key
    document_id: Key
    version: Key
    source_group: Key | None = None
    source_url: str = Field(default="", max_length=2000)
    excerpt: str = Field(min_length=1, max_length=4000)
    subject: Key
    metric: Key
    statistic: Key
    unit: Key
    modality: Literal["observation", "forecast", "hypothesis", "simulation", "testimony"]
    valid_from: AwareDatetime
    valid_until: AwareDatetime
    available_at: AwareDatetime | None = None
    operator: Literal["eq", "lt", "le", "gt", "ge", "range"]
    value: float = Field(allow_inf_nan=False)
    upper: float | None = Field(default=None, allow_inf_nan=False)

    @model_validator(mode="after")
    def check_scope(self):
        if self.valid_from >= self.valid_until:
            raise ValueError("valid_from must precede valid_until")
        if self.operator == "range":
            if self.upper is None or self.upper < self.value:
                raise ValueError("range requires upper >= value")
        elif self.upper is not None:
            raise ValueError("upper is only valid for range")
        if not self.excerpt.strip():
            raise ValueError("excerpt cannot be blank")
        return self


class AuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claims: list[Claim] = Field(min_length=2, max_length=50)
    as_of: AwareDatetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    mode: Literal["documentary", "synthetic"] = "documentary"
    save: bool = False

    @model_validator(mode="after")
    def unique_ids(self):
        if len({c.claim_id for c in self.claims}) != len(self.claims):
            raise ValueError("claim IDs must be unique")
        return self


def bounds(claim: Claim):
    """Return lower, lower inclusive, upper, upper inclusive."""
    v = claim.value
    return {
        "eq": (v, True, v, True),
        "lt": (None, False, v, False),
        "le": (None, False, v, True),
        "gt": (v, False, None, False),
        "ge": (v, True, None, False),
        "range": (v, True, claim.upper, True),
    }[claim.operator]


def disjoint(a: Claim, b: Claim) -> bool:
    al, ai, au, aj = bounds(a)
    bl, bi, bu, bj = bounds(b)

    def before(upper, ui, lower, li):
        return upper is not None and lower is not None and (
            upper < lower or (upper == lower and not (ui and li))
        )

    return before(au, aj, bl, bi) or before(bu, bj, al, ai)


def scope(c: Claim):
    return (c.subject, c.metric, c.statistic, c.unit, c.modality, c.valid_from, c.valid_until)


def audit(request: AuditRequest) -> dict:
    """Compare only identical explicit scopes, preserving all source claims.

    Equality of scope is a conservative prerequisite, not proof of comparability.
    No unit conversion, textual extraction, sensor verification or independence inference.
    """
    unavailable = {
        c.claim_id: ("availability_unknown" if c.available_at is None else "after_cutoff")
        for c in request.claims
        if c.available_at is None or c.available_at > request.as_of
    }
    pairs = []
    skipped = Counter()
    for a, b in combinations(request.claims, 2):
        if a.claim_id in unavailable or b.claim_id in unavailable:
            skipped["temporal_integrity"] += 1
            continue
        if scope(a) != scope(b):
            skipped["different_scope"] += 1
            continue
        internal = a.document_id == b.document_id and a.version == b.version
        same_document = a.document_id == b.document_id
        relation = (
            "internal" if internal else "revision" if same_document else
            "shared_origin" if a.source_group and a.source_group == b.source_group else
            "independence_unverified"
        )
        incompatible = disjoint(a, b)
        status = (
            "internal_conflict" if incompatible and internal else
            "revision_difference" if incompatible and same_document else
            "cross_document_conflict" if incompatible else "compatible"
        )
        pairs.append({"claims": [a.claim_id, b.claim_id], "status": status, "relation": relation})
    counts = dict(Counter(p["status"] for p in pairs))
    # A compatible pair does not establish truth, and uncovered claims must not be cleared.
    covered = {claim_id for p in pairs for claim_id in p["claims"]}
    uncovered = [c.claim_id for c in request.claims if c.claim_id not in covered]
    review = bool(unavailable or uncovered or any(p["status"] != "compatible" for p in pairs))
    return {
        "version": VERSION,
        "mode": request.mode,
        "as_of": request.as_of.isoformat(),
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "claims": [c.model_dump(mode="json") for c in request.claims],
        "pairs": pairs,
        "counts": counts,
        "skipped": dict(skipped),
        "unavailable": unavailable,
        "uncovered": uncovered,
        "status": "review_required" if review else "no_conflict_in_compared_claims",
        "review_required": review,
        "physical_verification": False,
        "operational_promotion": False,
        "limits": "Structured manual normalization; compatible does not imply true or independent.",
    }
