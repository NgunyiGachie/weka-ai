"""
Stage 1.5 of Model Overkill detection: cost savings estimation.

Converts OverkillCandidate objects (from heuristic.py) into structured
ModelOverkillFinding objects with concrete cost savings estimates.

No LLM calls are made here. This stage only calculates what savings are
possible if the recommended cheaper model were used instead. Quality
validation happens in Stage 2 (quality_evaluator.py), which either
confirms or rejects each finding based on actual output comparison.

Public interface:
    analyze_candidates(candidates) -> List[ModelOverkillFinding]
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from src.detection.heuristic import OverkillCandidate


# ---------------------------------------------------------------------------
# Model pricing  (USD per 1M tokens: input, output)
# Uses partial-key matching so version suffixes resolve correctly.
# ---------------------------------------------------------------------------

MODEL_PRICING: Dict[str, Tuple[float, float]] = {
    # OpenAI
    "gpt-4o-mini": (0.15, 0.60),   # more specific key first
    "gpt-4o": (5.00, 15.00),
    "gpt-4-turbo": (10.00, 30.00),
    # Anthropic
    "claude-haiku": (0.80, 4.00),  # more specific key first
    "claude-sonnet": (3.00, 15.00),
    "claude-opus": (15.00, 75.00),
    # Google
    "gemini-flash": (0.075, 0.30),
    "gemini-pro": (1.25, 5.00),
    "gemini-ultra": (7.00, 21.00),
}

_FALLBACK_PRICING: Tuple[float, float] = (3.00, 15.00)  # mid-tier estimate if unknown


# ---------------------------------------------------------------------------
# Data structure
# ---------------------------------------------------------------------------

@dataclass
class ModelOverkillFinding:
    """
    A model overkill finding with projected cost savings.

    Produced by Stage 1.5. Pass to Stage 2 (quality_evaluator.py) for
    LLM-based quality validation before surfacing to the user as a confirmed
    finding. Savings estimates here are based on pricing ratios only —
    quality has not yet been verified.

    Attributes:
        feature_tag:                      Application feature or route.
        task_type:                        Task being performed.
        current_model:                    Flagship model currently in use.
        recommended_model:                Cheaper alternative to evaluate.
        event_count:                      Observed events in the log window.
        projected_monthly_cost_usd:       Monthly cost at current model.
        projected_monthly_cost_if_downgraded: Monthly cost at cheaper model.
        estimated_monthly_savings_usd:    Difference between the two.
        savings_percentage:               Saving as a % of current cost.
        heuristic_confidence:             0–1 score from Stage 1.
        reasons:                          Heuristic signals that fired.
    """
    feature_tag: str
    task_type: str
    current_model: str
    recommended_model: str
    event_count: int
    projected_monthly_cost_usd: float
    projected_monthly_cost_if_downgraded: float
    estimated_monthly_savings_usd: float
    savings_percentage: float
    heuristic_confidence: float
    reasons: List[str]


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def analyze_candidates(candidates: List[OverkillCandidate]) -> List[ModelOverkillFinding]:
    """
    Convert heuristic candidates into structured findings with savings estimates.

    Skips candidates where a positive saving cannot be calculated (e.g. unknown
    model pricing, or recommended model turns out to be more expensive).

    Args:
        candidates: Output of heuristic.find_candidates().

    Returns:
        List[ModelOverkillFinding] sorted by estimated_monthly_savings_usd desc.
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
    downgraded_cost = _estimate_downgraded_cost(candidate)
    savings = round(candidate.projected_monthly_cost_usd - downgraded_cost, 4)

    if savings <= 0:
        return None

    savings_pct = round(
        savings / candidate.projected_monthly_cost_usd * 100
        if candidate.projected_monthly_cost_usd > 0
        else 0.0,
        1,
    )

    return ModelOverkillFinding(
        feature_tag=candidate.feature_tag,
        task_type=candidate.task_type,
        current_model=candidate.model,
        recommended_model=candidate.recommended_model,
        event_count=candidate.event_count,
        projected_monthly_cost_usd=candidate.projected_monthly_cost_usd,
        projected_monthly_cost_if_downgraded=downgraded_cost,
        estimated_monthly_savings_usd=savings,
        savings_percentage=savings_pct,
        heuristic_confidence=candidate.heuristic_confidence,
        reasons=candidate.reasons,
    )


def _estimate_downgraded_cost(candidate: OverkillCandidate) -> float:
    """
    Estimate monthly cost if the recommended cheaper model were used instead.

    Uses a pricing ratio applied to the candidate's already-projected monthly
    cost, so day_span does not need to be passed through.
    """
    current_in, current_out = _get_pricing(candidate.model)
    rec_in, rec_out = _get_pricing(candidate.recommended_model)

    current_per_event = (
        candidate.avg_input_tokens * current_in
        + candidate.avg_output_tokens * current_out
    ) / 1_000_000

    if current_per_event <= 0:
        return candidate.projected_monthly_cost_usd

    rec_per_event = (
        candidate.avg_input_tokens * rec_in
        + candidate.avg_output_tokens * rec_out
    ) / 1_000_000

    ratio = rec_per_event / current_per_event
    return round(candidate.projected_monthly_cost_usd * ratio, 4)


def _get_pricing(model: str) -> Tuple[float, float]:
    """
    Return (input_price, output_price) per 1M tokens via partial model name match.

    Keys in MODEL_PRICING are sorted longest-first so the most specific match
    wins (e.g. "gpt-4o-mini" matches before "gpt-4o").
    """
    model = model.lower().strip()
    for key in sorted(MODEL_PRICING, key=len, reverse=True):
        if key in model:
            return MODEL_PRICING[key]
    return _FALLBACK_PRICING
