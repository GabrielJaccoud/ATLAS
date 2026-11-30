import pytest
from atlas.adaptive_decision_experimental import evaluate

def test_duplicate_provenance():
    e = ("origin", 4, 0.8)
    assert evaluate(.2,[e],30,70) == evaluate(.2,[e,e],30,70)

def test_independent_evidence():
    a = evaluate(.2,[("a",4,1)],30,70)
    b = evaluate(.2,[("a",4,1),("b",4,1)],30,70)
    assert b["posterior"] > a["posterior"]

def test_conflict_requires_review():
    assert evaluate(.2,[("a",4,1),("a",.25,1)],30,70)["recommendation"] == "review"

def test_threshold():
    assert evaluate(.2,[],30,70)["threshold"] == .3

def test_invalid_prior():
    with pytest.raises(ValueError):
        evaluate(0,[],30,70)
