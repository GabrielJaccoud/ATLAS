"""Adapter from the local NEXUS protocol to ATLAS PossibleWorldsLab.

Read only; does not trust exported posteriors, ingest data, or assess consciousness.
The existing lab independently recomputes the *design-only* information gain.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from .lab import ExperimentCandidate, ObservationPrediction, PossibleWorld, PossibleWorldsLab

VERSION = "0.1.0"


def _number(value, minimum: float, maximum: float) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError("Invalid numerical parameter")
    return float(value)


def _identifier(value) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 250:
        raise ValueError("Invalid identifier")
    return value


def _label(value) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 1000:
        raise ValueError("Invalid label")
    return value


def measured_positive(p: float, sensitivity: float, specificity: float) -> float:
    """Binary observation model; both error rates must be independently calibrated."""
    p = _number(p, 0, 1)
    sensitivity = _number(sensitivity, 0, 1)
    specificity = _number(specificity, 0, 1)
    return p * sensitivity + (1 - p) * (1 - specificity)


def design_review(payload: dict) -> dict:
    """Reconstruct predictions in the existing ATLAS world engine; ignore all observations.

    This is an independent, prior-only crosscheck, not verification of evidence or
    a posterior. Imported weights remain illustrative unless externally calibrated.
    """
    p = payload.get("protocol", payload)
    if not isinstance(p, dict) or p.get("version") != VERSION:
        raise ValueError("Unknown NEXUS protocol version")
    if p.get("mode") not in {"synthetic", "documentary"}:
        raise ValueError("Invalid data class")
    models, tests = p.get("models"), p.get("tests")
    if not isinstance(models, list) or not 2 <= len(models) <= 12:
        raise ValueError("Use 2–12 models")
    if not isinstance(tests, list) or not 1 <= len(tests) <= 24:
        raise ValueError("Use 1–24 tests")
    model_ids = [_identifier(m["id"]) for m in models]
    test_ids = [_identifier(t["id"]) for t in tests]
    if len(set(model_ids)) != len(models) or len(set(test_ids)) != len(tests):
        raise ValueError("Duplicate ID")
    for t in tests:
        if not isinstance(t["predictions"], dict) or set(t["predictions"]) != set(model_ids):
            raise ValueError("Incomplete prediction matrix")
    worlds = tuple(
        PossibleWorld(
            world_id=m["id"],
            title=_label(m["label"]),
            prior=_number(m["prior"], 0.000001, 1e6),
            assumptions=("Mechanistic predictions only; no bridge inference.",),
            predictions=tuple(
                ObservationPrediction(
                    t["id"], {"positive": q, "negative": 1 - q}
                )
                for t in tests
                for q in [measured_positive(
                    t["predictions"][m["id"]], t["sensitivity"], t["specificity"]
                )]
            ),
            epistemic_label="unvalidated_model",
        )
        for m in models
    )
    lab = PossibleWorldsLab()
    ranking = []
    for t in tests:
        cost = _number(t["cost"], 0.01, 1e6)
        experiment = ExperimentCandidate(t["id"], _label(t["label"]), cost=cost)
        score = lab.score_experiment(worlds, experiment)
        ranking.append({
            "id": t["id"],
            "expected_information_gain_bits": score.expected_information_gain,
            "bits_per_cost": score.expected_information_gain / cost,
            "practically_distinguishable_pairs_at_0_2": score.identifiable_world_pairs,
        })
    ranking.sort(key=lambda row: (-row["bits_per_cost"], -row["expected_information_gain_bits"], row["id"]))
    return {
        "version": VERSION,
        "stage": "design_review_prior_only",
        "observations_used": 0,
        "ranking": ranking,
        "consciousness_assessment": "not_identifiable_from_this_tool",
        "operational_promotion": False,
        "limits": "Conditional model weights; no evidence validation or execution.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="NEXUS JSON protocol exported by the local lab")
    args = parser.parse_args()
    try:
        if args.file.stat().st_size > 2_000_000:
            raise ValueError("Input exceeds 2 MB")
        payload = json.loads(args.file.read_text(encoding="utf-8"))
        print(json.dumps(design_review(payload), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.exit(2, f"Invalid NEXUS protocol: {exc}\n")


if __name__ == "__main__":
    main()
