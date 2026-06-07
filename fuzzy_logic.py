"""
Fuzzy logic utilities for maturity scoring.

Trapezoidal Fuzzy Numbers (TFNs) on [0, 1] for the 5-point Likert scale,
defuzzified with the Centre-of-Area (CoA) method.
The crisp value is then re-scaled to [1, 5] and fed into the weighted sum.

HK Model transition-cost estimate
  C = ½ · c · δ²
where δ is the gap to the next maturity threshold and c is an
organisation-size calibration coefficient derived from employee count.
"""

from dataclasses import dataclass
from typing import Dict

# ---------------------------------------------------------------------------
# TFN definitions – (a, b, c, d) on [0, 1]
# ---------------------------------------------------------------------------
# Each score maps to a trapezoid that reflects the uncertainty around
# a linguistic label (Very Low … Very High).

TFN_MAP: Dict[int, tuple] = {
    1: (0.00, 0.00, 0.10, 0.25),   # Very Low
    2: (0.15, 0.25, 0.35, 0.50),   # Low
    3: (0.35, 0.50, 0.50, 0.65),   # Moderate
    4: (0.50, 0.65, 0.75, 0.90),   # High
    5: (0.75, 0.90, 1.00, 1.00),   # Very High
}

# Maturity classification thresholds (weighted score out of 5.0)
THRESHOLDS = {
    "Digital Beginner":    (0.0,  2.0),
    "Digital Transformer": (2.0,  3.5),
    "Digital Leader":      (3.5,  5.0),
}

THRESHOLD_LABELS = ["Digital Beginner", "Digital Transformer", "Digital Leader"]


# ---------------------------------------------------------------------------
# CoA defuzzification
# ---------------------------------------------------------------------------

def _coa_trapezoid(a: float, b: float, c: float, d: float) -> float:
    """
    Centre-of-Area for a normalised (height = 1) trapezoidal fuzzy number.

    For a trapezoid with vertices (a,0)–(b,1)–(c,1)–(d,0) the centroid is:

        x* = (d² + dc + c² − a² − ab − b²) / (3·(d + c − a − b))

    Degenerate triangle case (b == c) is handled gracefully.
    """
    numerator   = d**2 + d*c + c**2 - a**2 - a*b - b**2
    denominator = 3.0 * (d + c - a - b)
    if denominator == 0:
        return (a + b + c + d) / 4.0     # fallback: simple mean
    return numerator / denominator


def defuzzify(score: int) -> float:
    """Return a crisp [0, 1] value for a 1–5 integer score."""
    tfn = TFN_MAP[score]
    return _coa_trapezoid(*tfn)


def crisp_to_scale(coa_value: float) -> float:
    """Re-scale a CoA value from [0, 1] to [1, 5]."""
    return 1.0 + coa_value * 4.0


# ---------------------------------------------------------------------------
# Domain scoring
# ---------------------------------------------------------------------------

@dataclass
class DomainResult:
    domain_id: str
    label: str
    raw_avg: float          # mean of integer answers (1–5)
    fuzzy_avg: float        # mean CoA, still on [0, 1]
    scaled_score: float     # fuzzy_avg re-scaled to [1, 5]
    weight: float
    weighted_contribution: float   # scaled_score × weight


def compute_domain_score(domain_id: str, domain_cfg: dict, answers: Dict[str, int]) -> DomainResult:
    """Aggregate per-question answers for one domain into a DomainResult."""
    question_ids = [q["id"] for q in domain_cfg["questions"]]
    scores       = [answers[qid] for qid in question_ids if qid in answers]

    raw_avg   = sum(scores) / len(scores)
    fuzzy_avg = sum(defuzzify(s) for s in scores) / len(scores)
    scaled    = crisp_to_scale(fuzzy_avg)
    weight    = domain_cfg["weight"]

    return DomainResult(
        domain_id             = domain_id,
        label                 = domain_cfg["label"],
        raw_avg               = raw_avg,
        fuzzy_avg             = fuzzy_avg,
        scaled_score          = scaled,
        weight                = weight,
        weighted_contribution = scaled * weight,
    )


def compute_maturity_score(domain_results: list[DomainResult]) -> float:
    """Weighted sum of domain scores → overall maturity index [1, 5]."""
    return sum(dr.weighted_contribution for dr in domain_results)


def classify(score: float) -> str:
    """Map a maturity score to one of three classes."""
    for label, (lo, hi) in THRESHOLDS.items():
        if lo <= score <= hi:
            return label
    return "Digital Leader"   # score == 5.0 edge case


# ---------------------------------------------------------------------------
# HK Model transition-cost estimate
# ---------------------------------------------------------------------------

# Cost coefficient c scales with company size (rough calibration).
_SIZE_COEFFICIENTS = {
    "1–10":    0.8,
    "11–50":   1.0,
    "51–250":  1.4,
    "250+":    1.8,
}

_NEXT_THRESHOLD = {
    "Digital Beginner":    2.0,
    "Digital Transformer": 3.5,
    "Digital Leader":      None,   # already at top tier
}


def transition_cost(score: float, classification: str, employee_band: str) -> dict:
    """
    Estimate transition cost to reach the next maturity tier.

    Returns a dict with:
        delta          – gap to next threshold (None if already Digital Leader)
        cost           – C = ½ · c · δ²  (None if already top tier)
        next_tier      – name of next tier (None if top)
        employee_band  – the size band used
    """
    target = _NEXT_THRESHOLD.get(classification)
    c      = _SIZE_COEFFICIENTS.get(employee_band, 1.0)

    if target is None:
        return {"delta": None, "cost": None, "next_tier": None, "employee_band": employee_band}

    delta = max(target - score, 0.0)
    cost  = 0.5 * c * delta ** 2

    tier_idx  = THRESHOLD_LABELS.index(classification)
    next_tier = THRESHOLD_LABELS[tier_idx + 1] if tier_idx + 1 < len(THRESHOLD_LABELS) else None

    return {
        "delta":         round(delta, 3),
        "cost":          round(cost,  4),
        "next_tier":     next_tier,
        "employee_band": employee_band,
        "coefficient_c": c,
    }
