import pytest
from atlas.research.adaptive_decision import assess

def test_duplicate_invariance():
    e=("origin",4,0.8)
    assert assess(.3,[e]) == assess(.3,[e,e])

def test_conflicting_origin():
    assert assess(.3,[("a",4,1),("a",.25,1)])["probability"] == pytest.approx(.3)

def test_independent_evidence():
    assert assess(.5,[("a",4,1),("b",4,1)])["decision"] == "review_alert"

def test_single_origin_no_alert():
    assert assess(.9,[("a",10,1)])["decision"] == "monitor"

def test_cost_threshold():
    assert assess(.5,[],4,1)["threshold"] == pytest.approx(.8)

def test_invalid():
    with pytest.raises(ValueError):
        assess(.5,[("a",0,1)])
