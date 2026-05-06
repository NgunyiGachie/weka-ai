"""
Stage 1 of Model Overkill detection: fast rule-based filtering.

This module identifies *candidates* — groups of API calls where a flagship
model is doing work that low-complexity suggest a cheaper model could
handle. No LLM calls are made here; this is purely statistical.

Stage 2 (quality_evaluator.py) validates each candidate by sampling real
outputs and scoring whether the cheaper model produces equivalent results.

Public interface:
    find_candidates(events, day_span) -> List[OverkillCandidate]
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# Type alias
# ---------------------------------------------------------------------------

GroupKey = Tuple[str, str, str]  # (feature_tag, task_type, model) — all normalised


# ---------------------------------------------------------------------------
# Model classification
# ---------------------------------------------------------------------------

MODEL_TIERS: Dict[str, str] = {
    # OpenAI
    "gpt-4o": "flagship",
    "gpt-4-turbo": "flagship",
    "gpt-4o-mini": "mid",
    # Anthropic
    "claude-opus": "flagship",
    "claude-sonnet": "mid",
    "claude-haiku": "economy",
    # Google
    "gemini-ultra": "flagship",
    "gemini-pro": "mid",
    "gemini-flash": "economy",
}

# Partial-match lookup so version suffixes (e.g. "claude-opus-4-7") resolve correctly
def get_model_tier(model: str) -> str:
    model = model.lower().strip()
    for key in sorted(MODEL_TIERS.keys(), key=len, reverse=True):
        if key in model:
            return MODEL_TIERS[key]
    return "unknown"


# Recommended downgrade target per flagship family
RECOMMENDED_DOWNGRADES: Dict[str, str] = {
    "gpt-4o": "gpt-4o-mini",
    "gpt-4-turbo": "gpt-4o-mini",
    "claude-opus": "claude-sonnet",
    "gemini-ultra": "gemini-pro",
}


# ---------------------------------------------------------------------------
# Task complexity
# ---------------------------------------------------------------------------

# Tasks where output quality is unlikely to degrade when switching to economy models.
# These are deterministic or near-deterministic: a correct label is a correct label.
LOW_COMPLEXITY_TASK_TYPES = {
    "classification",
    "sentiment_analysis",
    "entity_extraction",
    "keyword_extraction",
    "intent_detection",
    "routing",
    "boolean_check",
    "tagging",
}


# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------

# Flagship models are unnecessary when outputs are brief — the task is mechanical.
SIMPLE_OUTPUT_TOKEN_CEILING = 150

# Short inputs mean no complex multi-step reasoning is required.
SIMPLE_INPUT_TOKEN_CEILING = 500

# Require a minimum group size before flagging to avoid noise from rare calls.
MIN_EVENTS = 5

# Fields every event must have for valid analysis
REQUIRED_FIELDS = {"model", "task_type", "feature_tag", "input_tokens", "output_tokens", "cost_usd"}


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class OverkillCandidate:
    """
    A flagged group of API calls suspected of using an overpowered model.

    Produced by Stage 1 (heuristic.py). Pass to Stage 2 (quality_evaluator.py)
    to confirm whether the recommended cheaper model produces equivalent output.

    Attributes:
        feature_tag:               Application feature or route (normalised).
        task_type:                 Task being performed (normalised).
        model:                     Flagship model currently in use (normalised).
        recommended_model:         Cheaper alternative to evaluate in Stage 2.
        event_count:               Number of observed events in the log window.
        observed_cost_usd:         Actual spend recorded in the log window.
        projected_monthly_cost_usd: observed_cost scaled to a 30-day month.
        avg_input_tokens:          Mean input token count across the group.
        avg_output_tokens:         Mean output token count across the group.
        heuristic_confidence:      0–1 score based on how many signals fired.
        reasons:                   Human-readable explanation of each signal.
        events:                    Raw event dicts forwarded to Stage 2.
    """
    feature_tag: str
    task_type: str
    model: str
    recommended_model: str
    event_count: int
    observed_cost_usd: float
    projected_monthly_cost_usd: float
    avg_input_tokens: float
    avg_output_tokens: float
    total_input_tokens: int
    total_output_tokens: int
    heuristic_confidence: float
    reasons: List[str]
    events: List[dict] = field(default_factory=list, repr=False)


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def find_candidates(
    events: List[dict],
    day_span: float = 30.0,
) -> List[OverkillCandidate]:
    """
    Scan usage events and return model overkill candidates (Stage 1 only).

    Groups events by (feature_tag, task_type, model) and flags groups where a
    flagship model is being used on work that low-complexity signals suggest a
    cheaper model could handle. Results are sorted by projected monthly cost so
    the highest-value candidates surface first.

    Args:
        events:   List of usage event dicts. Invalid events (missing required
                  fields) are silently skipped. Required fields: model,
                  task_type, feature_tag, input_tokens, output_tokens, cost_usd.
        day_span: Number of days the log window covers. Used to project
                  observed spend to a 30-day month.

    Returns:
        List[OverkillCandidate] sorted by projected_monthly_cost_usd desc.
        Pass to Stage 2 (quality_evaluator.py) to validate actual savings.
    """
    valid_events = [e for e in events if _is_valid_event(e)]

    groups: Dict[GroupKey, List[dict]] = defaultdict(list)
    for event in valid_events:
        key: GroupKey = (
            event["feature_tag"].lower().strip(),
            event["task_type"].lower().strip(),
            event["model"].lower().strip(),
        )
        groups[key].append(event)

    scale = 30.0 / max(day_span, 1.0)
    candidates: List[OverkillCandidate] = []

    for (feature_tag, task_type, model), group_events in groups.items():
        if get_model_tier(model) != "flagship":
            continue
        if len(group_events) < MIN_EVENTS:
            continue

        reasons, confidence = _evaluate_heuristics(task_type, group_events)
        if not reasons:
            continue

        observed_cost = sum(e["cost_usd"] for e in group_events)
        total_in = sum(e["input_tokens"] for e in group_events)
        total_out = sum(e["output_tokens"] for e in group_events)
        avg_in = total_in / len(group_events)
        avg_out = total_out / len(group_events)

        candidates.append(
            OverkillCandidate(
                feature_tag=feature_tag,
                task_type=task_type,
                model=model,
                recommended_model=next(
                    (v for k, v in RECOMMENDED_DOWNGRADES.items() if k in model), "unknown"
                ),
                event_count=len(group_events),
                observed_cost_usd=round(observed_cost, 4),
                projected_monthly_cost_usd=round(observed_cost * scale, 4),
                avg_input_tokens=round(avg_in, 1),
                avg_output_tokens=round(avg_out, 1),
                total_input_tokens=total_in,
                total_output_tokens=total_out,
                heuristic_confidence=confidence,
                reasons=reasons,
                events=group_events,
            )
        )

    return sorted(candidates, key=lambda c: c.projected_monthly_cost_usd, reverse=True)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _is_valid_event(event: dict) -> bool:
    """Return True only if all required fields are present and non-None."""
    return all(event.get(f) is not None for f in REQUIRED_FIELDS)


def _evaluate_heuristics(
    task_type: str,
    events: List[dict],
) -> Tuple[List[str], float]:
    """
    Apply heuristic rules to a group and return (reasons, confidence).

    Rules (in order of gate strength):
      1. task_type MUST be low-complexity — hard gate, no exceptions.
         Avoids false positives on tasks that genuinely need flagship reasoning.
      2. avg output tokens <= SIMPLE_OUTPUT_TOKEN_CEILING
         OR avg input tokens <= SIMPLE_INPUT_TOKEN_CEILING
         At least one token signal must confirm the work is mechanically simple.

    Confidence scoring:
      - Low-complexity task type  →  +0.5 (base)
      - Short average output      →  +0.3
      - Short average input       →  +0.2
      Maximum Stage 1 score: 0.85

    The cap at 0.85 is intentional. Stage 1 is statistical only — true confidence
    requires Stage 2 quality evaluation to confirm the cheaper model produces
    equivalent output. A score of 1.0 at this stage would be misleading.
    """
    if task_type not in LOW_COMPLEXITY_TASK_TYPES:
        return [], 0.0

    avg_out = sum(e["output_tokens"] for e in events) / len(events)
    avg_in = sum(e["input_tokens"] for e in events) / len(events)

    short_output = avg_out <= SIMPLE_OUTPUT_TOKEN_CEILING
    short_input = avg_in <= SIMPLE_INPUT_TOKEN_CEILING

    # Require at least one token signal — task_type alone is not enough
    if not short_output and not short_input:
        return [], 0.0

    reasons: List[str] = [f"task_type '{task_type}' is low-complexity"]
    confidence = 0.5

    if short_output:
        reasons.append(
            f"avg output is {avg_out:.0f} tokens (≤{SIMPLE_OUTPUT_TOKEN_CEILING} threshold)"
        )
        confidence += 0.3

    if short_input:
        reasons.append(
            f"avg input is {avg_in:.0f} tokens (≤{SIMPLE_INPUT_TOKEN_CEILING} threshold)"
        )
        confidence += 0.2

    return reasons, round(min(confidence, 0.85), 2)
