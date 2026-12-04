import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient

from atlas.research.evidence_consistency import AuditRequest, audit
from apps.api.db import init_db
from apps.api.main import app


CUTOFF = "2026-12-04T01:00:00Z"
BASE = dict(
    claim_id="a", document_id="example", version="1", source_group="origin",
    excerpt="synthetic", subject="Terra", metric="Kp", statistic="maximo_diario",
    unit="indice", modality="forecast", valid_from="2026-12-04T00:00:00Z",
    valid_until="2026-12-05T00:00:00Z", available_at="2026-12-03T12:00:00Z",
    operator="eq", value=5,
)


def request(**second):
    return {"as_of": CUTOFF, "mode": "synthetic", "claims": [
        BASE, {**BASE, "claim_id": "b", "operator": "lt", **second},
    ]}


def run(**second):
    return audit(AuditRequest.model_validate(request(**second)))


def test_internal_contradiction():
    result = run()
    assert result["counts"] == {"internal_conflict": 1}
    assert result["review_required"]
    assert not result["physical_verification"]
    assert not result["operational_promotion"]
    assert result["claims"][0]["excerpt"] == "synthetic"


@pytest.mark.parametrize("operator,value,upper,expected", [
    ("le", 5, None, "compatible"),
    ("gt", 5, None, "internal_conflict"),
    ("ge", 5, None, "compatible"),
    ("eq", 4, None, "internal_conflict"),
    ("range", 4, 5, "compatible"),
    ("range", 3, 4, "internal_conflict"),
])
def test_bounds(operator, value, upper, expected):
    assert run(operator=operator, value=value, upper=upper)["counts"] == {expected: 1}


@pytest.mark.parametrize("change", [
    {"modality": "observation"}, {"unit": "different"}, {"subject": "Marte"},
    {"statistic": "intervalo_3h"}, {"metric": "different"},
    {"valid_until": "2026-12-06T00:00:00Z"},
])
def test_noncomparable_scope(change):
    result = run(**change)
    assert result["pairs"] == []
    assert result["review_required"]
    assert result["skipped"] == {"different_scope": 1}


def test_timezone_normalization():
    assert run(valid_from="2026-12-03T21:00:00-03:00")["counts"] == {"internal_conflict": 1}


def test_revision_not_internal_conflict():
    assert run(version="2")["counts"] == {"revision_difference": 1}


def test_source_dependency():
    result = run(document_id="copy")
    assert result["pairs"][0]["relation"] == "shared_origin"
    assert result["counts"] == {"cross_document_conflict": 1}
    result = run(document_id="other", source_group="other")
    assert result["pairs"][0]["relation"] == "independence_unverified"


@pytest.mark.parametrize("when,reason", [
    (None, "availability_unknown"),
    ("2026-12-04T02:00:00Z", "after_cutoff"),
])
def test_temporal_gate(when, reason):
    result = run(available_at=when)
    assert result["pairs"] == []
    assert result["unavailable"] == {"b": reason}
    assert result["review_required"]


@pytest.mark.parametrize("change", [
    {"value": float("nan")}, {"value": float("inf")}, {"claim_id": "a"},
    {"operator": "range"}, {"operator": "range", "upper": 4},
    {"valid_from": "2026-12-04T00:00:00"}, {"excerpt": " "},
    {"valid_until": "2026-12-04T00:00:00Z"},
])
def test_invalid_claims(change):
    with pytest.raises(ValidationError):
        AuditRequest.model_validate(request(**change))


def test_compatible_is_not_physical_validation():
    result = run(operator="le")
    assert result["status"] == "no_conflict_in_compared_claims"
    assert not result["physical_verification"]
    assert not result["operational_promotion"]


def test_api_authenticated_persistence():
    init_db()
    client = TestClient(app)
    url = "/research/evidence-consistency"
    headers = {"Authorization": "Bearer dev-atlas-token"}
    assert client.post(url, json=request()).status_code == 401
    assert client.get(url + "/history").status_code == 401
    preview = client.post(url, json=request(), headers=headers)
    assert preview.status_code == 200
    assert "audit_id" not in preview.json()
    saved = client.post(url, json={**request(), "save": True}, headers=headers)
    assert saved.status_code == 200
    audit_id = saved.json()["audit_id"]
    history = client.get(url + "/history", headers=headers)
    assert history.status_code == 200
    assert any(item["audit_id"] == audit_id for item in history.json())
    assert client.post(url, json=request(claim_id="a"), headers=headers).status_code == 422
