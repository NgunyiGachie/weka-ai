"""
Stage 1.5 of Model Overkill detection: cost savings estimation.

Converts OverkillCandidate objects (from heuristic.py) into structured
ModelOverkillFinding objects with projected cost savings estimates.

These findings are ESTIMATED, not confirmed. Savings are calculated purely
from token counts and model pricing. Quality validation happens in Stage 2
(quality_evaluator.py), which verifies whether the cheaper model actually
produces equivalent output before a finding is surfaced to the user.

Public interface:
    analyze_candidates(candidates) -> List[ModelOverkillFinding]
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from src.detection.heuristic import OverkillCandidate


# ---------------------------------------------------------------------------
# Model pricing  (USD per 1M tokens: input, output)
# Pricing snapshot date: 2026-05
# Keys use partial matching — longer keys must come first in the sort so that
# "gpt-4o-mini" matches before "gpt-4o". See _get_pricing().
# ---------------------------------------------------------------------------

MODEL_PRICING: Dict[str, Tuple[float, float]] = {
    # OpenAI
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (5.00, 15.00),
    "gpt-4-turbo": (10.00, 30.00),
    # Anthropic
    "claude-haiku": (0.80, 4.00),
    "claude-sonnet": (3.00, 15.00),
    "claude-opus": (15.00, 75.00),
    # Google
    "gemini-flash": (0.075, 0.30),
    "gemini-pro": (1.25, 5.00),
    "gemini-ultra": (7.00, 21.00),
}


# ---------------------------------------------------------------------------
# Data structure
# ---------------------------------------------------------------------------

@dataclass
class ModelOverkillFinding:
    """
    An estimated model overkill finding. Not yet quality-validated.

    Produced by Stage 1.5 (model_overkill.py). All cost figures are projections
    based on token counts and published pricing — they represent potential savings
    only. Pass to Stage 2 (quality_evaluator.py) to confirm the cheaper model
    produces equivalent output before treating this as an actionable finding.

    Attributes:
        feature_tag:                          Application feature or route.
        task_type:                            Task being performed.
        current_model:                        Flagship model currently in use.
        recommended_model:                    Cheaper alternative to evaluate.
        event_count:                          Observed events in the log window.
        total_input_tokens:                   Sum of input tokens across observed events.
        total_output_tokens:                  Sum of output tokens across observed events.
        projected_monthly_cost_usd:           Monthly cost at current model.
        projected_monthly_cost_if_downgraded: Monthly cost at cheaper model.
        estimated_monthly_savings_usd:        Difference between the two.
        estimated_annual_savings_usd:         Monthly savings × 12.
        savings_percentage:                   Saving as % of current cost.
        heuristic_confidence:                 0–0.85 score from Stage 1 (capped).
        reasons:                              Heuristic signals that fired.
    """
    feature_tag: str
    task_type: str
    current_model: str
    recommended_model: str
    event_count: int
    total_input_tokens: int
    total_output_tokens: int
    projected_monthly_cost_usd: float
    projected_monthly_cost_if_downgraded: float
    estimated_monthly_savings_usd: float
    estimated_annual_savings_usd: float
    savings_percentage: float
    heuristic_confidence: float
    reasons: List[str]


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def analyze_candidates(candidates: List[OverkillCandidate]) -> List[ModelOverkillFinding]:
    """
    Convert heuristic candidates into estimated findings with savings projections.

    Skips candidates when:
      - projected_monthly_cost_usd is zero or negative
      - pricing is unknown for the current or recommended model
      - calculated savings are zero or negative

    Args:
        candidates: Output of heuristic.find_candidates().

    Returns:
        List[ModelOverkillFinding] sorted by estimated_monthly_savings_usd desc.
        All findings are estimated only — confirm with quality_evaluator.py.
    """
    findings: List[ModelOverkillFinding] = []

    for candidate in candidates:
        finding = _build_finding(candidate)
        if finding is not None:
            findings.append(finding)

    return sorted(findings, key=lambda f: f.estimated_monthly_savings_usd, reverse=True)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _build_finding(candidate: OverkillCandidate) -> Optional[ModelOverkillFinding]:
    if candidate.projected_monthly_cost_usd <= 0:
        return None

    downgraded_cost = _estimate_downgraded_cost(candidate)
    if downgraded_cost is None:
        return None

    savings = round(candidate.projected_monthly_cost_usd - downgraded_cost, 4)
    if savings <= 0:
        return None

    # projected_monthly_cost_usd > 0 is guaranteed above, so no divide-by-zero
    savings_pct = round(savings / candidate.projected_monthly_cost_usd * 100, 1)

    return ModelOverkillFinding(
        feature_tag=candidate.feature_tag,
        task_type=candidate.task_type,
        current_model=candidate.model,
        recommended_model=candidate.recommended_model,
        event_count=candidate.event_count,
        total_input_tokens=candidate.total_input_tokens,
        total_output_tokens=candidate.total_output_tokens,
        projected_monthly_cost_usd=candidate.projected_monthly_cost_usd,
        projected_monthly_cost_if_downgraded=downgraded_cost,
        estimated_monthly_savings_usd=savings,
        estimated_annual_savings_usd=round(savings * 12, 4),
        savings_percentage=savings_pct,
        heuristic_confidence=candidate.heuristic_confidence,
        reasons=candidate.reasons,
    )


def _estimate_downgraded_cost(candidate: OverkillCandidate) -> Optional[float]:
    """
    Estimate the monthly cost if the recommended cheaper model were used instead.

    Returns None if pricing is unknown for either model — the finding is then
    skipped rather than surfaced with a fabricated number.

    Uses a pricing ratio against the candidate's already-projected monthly cost
    so day_span does not need to be passed through.
    """
    current_pricing = _get_pricing(candidate.model)
    rec_pricing = _get_pricing(candidate.recommended_model)

    if current_pricing is None or rec_pricing is None:
        return None

    current_in, current_out = current_pricing
    rec_in, rec_out = rec_pricing

    current_per_event = (
        candidate.avg_input_tokens * current_in
        + candidate.avg_output_tokens * current_out
    ) / 1_000_000

    if current_per_event <= 0:
        return None

    rec_per_event = (
        candidate.avg_input_tokens * rec_in
        + candidate.avg_output_tokens * rec_out
    ) / 1_000_000

    ratio = rec_per_event / current_per_event
    return round(candidate.projected_monthly_cost_usd * ratio, 4)


def _get_pricing(model: str) -> Optional[Tuple[float, float]]:
    """
    Return (input_price, output_price) per 1M tokens via partial model name match.

    Sorts keys by length descending so specific names match before generic ones
    (e.g. "gpt-4o-mini" matches before "gpt-4o"). Returns None if no match found
    — callers must handle the missing-pricing case explicitly.
    """
    model = model.lower().strip()
    for key in sorted(MODEL_PRICING, key=len, reverse=True):
        if key in model:
            return MODEL_PRICING[key]
    return None
