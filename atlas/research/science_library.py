"""Versioned, deterministic research methods; synthetic results are not physical evidence."""
from __future__ import annotations

import math
from statistics import NormalDist

VERSION = "1.0.0"
CATALOG = [
    {"id": "abba", "version": VERSION, "formula": "mean(A)-mean(B); centered time moments",
     "assumptions": "Independent observations, equal spacing; ABBA4 cancels linear; ABBA8 cancels linear and quadratic.",
     "maturity": "synthetic_test", "units": "input signal units"},
    {"id": "bias_power", "version": VERSION, "formula": "Phi((effect-2*bias)/SE-z)",
     "assumptions": "Normal estimator, fixed known standard error, additive bounded bias, one-sided test.",
     "maturity": "synthetic_test", "units": "effect and standard error in same units"},
    {"id": "identifiability", "version": VERSION, "formula": "distance between closed prediction intervals",
     "assumptions": "Intervals are prespecified; disjoint means discriminatory under stated bounds.",
     "maturity": "synthetic_test", "units": "common observable units"},
    {"id": "instrument_calibration", "version": VERSION, "formula": "slope=(y2-y1)/(x2-x1); x=(y-offset)/slope",
     "assumptions": "Two certified references; linear response, no extrapolation without qualification.",
     "maturity": "synthetic_test", "units": "reference and sensor units"},
]


def _finite(*values: float) -> None:
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Valores devem ser finitos.")


def abba(values: list[float]) -> dict:
    if len(values) not in (4, 8):
        raise ValueError("Use 4 (ABBA) ou 8 (ABBA BAAB) observações equidistantes.")
    _finite(*values)
    signs = [1, -1, -1, 1] if len(values) == 4 else [1, -1, -1, 1, -1, 1, 1, -1]
    weights = [2 * s / len(values) for s in signs]
    times = [i - (len(values) - 1) / 2 for i in range(len(values))]
    moments = [math.fsum(w * t ** k for w, t in zip(weights, times, strict=True)) for k in range(3)]
    estimate = math.fsum(w * v for w, v in zip(weights, values, strict=True))
    _finite(estimate)
    return {"estimate": estimate, "weights": weights, "drift_moments": moments,
            "sequence": "".join("A" if s > 0 else "B" for s in signs),
            "limitations": "Sem estimativa de incerteza sem replicações; não elimina toda deriva."}


def bias_power(effect: float, se: float, bias: float, alpha: float) -> dict:
    _finite(effect, se, bias, alpha)
    if se <= 0 or bias < 0 or not 0 < alpha < 0.5:
        raise ValueError("SE > 0, viés >= 0, 0 < alfa < 0,5.")
    normal = NormalDist()
    z = normal.inv_cdf(1-alpha)
    # Adjust threshold under H0 for worst positive bias; under H1 worst negative bias.
    threshold = bias + z * se
    power = normal.cdf((effect - bias - threshold) / se)
    return {"threshold": threshold, "worst_case_power": power, "alpha": alpha,
            "effect": effect, "standard_error": se, "bias_bound": bias,
            "formula": "Phi((effect-2*bias)/SE-z)", "limitations": "Modelo normal; viés limitado nos dois cenários."}


def identifiability(h0: list[float], h1: list[float]) -> dict:
    if len(h0) != 2 or len(h1) != 2:
        raise ValueError("Cada intervalo precisa de dois limites.")
    _finite(*h0, *h1)
    if h0[0] > h0[1] or h1[0] > h1[1]:
        raise ValueError("Intervalos invertidos.")
    gap = max(h0[0] - h1[1], h1[0] - h0[1], 0.0)
    return {"gap": gap, "discriminating": gap > 0,
            "limitations": "Separação condicional às premissas, não demonstra causalidade."}


def instrument_calibration(x1: float, x2: float, y1: float, y2: float, y: float) -> dict:
    _finite(x1, x2, y1, y2, y)
    if x1 == x2 or y1 == y2:
        raise ValueError("Referências e leituras devem ser diferentes.")
    slope = (y2-y1)/(x2-x1)
    offset = y1-slope*x1
    estimate = (y-offset)/slope
    _finite(slope, offset, estimate)
    return {"estimate": estimate, "slope": slope, "offset": offset,
            "extrapolation": not min(y1, y2) <= y <= max(y1, y2),
            "limitations": "Sem certificado, repetição e incerteza não constitui validação instrumental."}


def synthetic_benchmark() -> dict:
    vals = [10 + 2*(s == "A") + 0.3*i + 0.1*i*i for i, s in enumerate("ABBABAAB")]
    result = abba(vals)
    return {"version": VERSION, "evidence_stage": "synthetic_test",
            "cases": [{"id": "abba8_quadratic_drift", "expected": 2.0, "actual": result["estimate"],
                       "passed": abs(result["estimate"]-2) < 1e-9}],
            "instrumental": "not_run", "historical_empirical": "not_run"}
