"""
Simple rule-based scoring engine.

Each factor contributes a weighted sub-score. Three reason codes are always
returned — one per factor group — describing the most relevant trait.
"""

from app.models import IncomeBand, ScoreRequest

# ── weight allocation (must sum to 100) ──────────────────────────────
W_REPAYMENT = 40
W_INCOME = 35
W_LAND = 25

# ── income band mapping ──────────────────────────────────────────────
_INCOME_SCORE = {
    IncomeBand.BELOW_2L: 20,
    IncomeBand.TWO_TO_5L: 50,
    IncomeBand.FIVE_TO_10L: 75,
    IncomeBand.ABOVE_10L: 95,
}

_INCOME_REASON = {
    IncomeBand.BELOW_2L: "low_income_band",
    IncomeBand.TWO_TO_5L: "mid_income_band",
    IncomeBand.FIVE_TO_10L: "high_income_band",
    IncomeBand.ABOVE_10L: "very_high_income_band",
}


def _land_sub(acres: float) -> tuple[float, str]:
    """Return (normalised 0-100 sub-score, reason_code) for land area."""
    if acres < 1:
        return 20.0, "very_small_landholding"
    if acres < 3:
        return 45.0, "small_landholding"
    if acres < 10:
        return 70.0, "medium_landholding"
    return 95.0, "large_landholding"


def _repayment_reason(score: float) -> str:
    """Map repayment_history_score to a human-readable reason code."""
    if score >= 80:
        return "excellent_repayment"
    if score >= 50:
        return "good_repayment"
    if score >= 30:
        return "fair_repayment"
    return "poor_repayment"


async def compute_score(req: ScoreRequest) -> tuple[float, list[str]]:
    """
    Compute a credit-like score (0-100) and exactly 3 reason codes.

    Returns:
        (score, [repayment_reason, income_reason, land_reason])
    """
    # Sub-scores (each 0-100)
    repayment_sub = req.repayment_history_score
    income_sub = _INCOME_SCORE[req.annual_income_band]
    land_sub, land_reason = _land_sub(req.land_area_acres)

    # Weighted composite
    raw = (
        repayment_sub * W_REPAYMENT
        + income_sub * W_INCOME
        + land_sub * W_LAND
    ) / 100.0

    score = round(min(max(raw, 0), 100), 2)

    reason_codes = [
        _repayment_reason(req.repayment_history_score),
        _INCOME_REASON[req.annual_income_band],
        land_reason,
    ]

    return score, reason_codes
