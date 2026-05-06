"""
Stage 2 of Model Overkill detection: output quality equivalence evaluation.

Pipeline position:
  Stage 1   (heuristic.py)      — identifies groups where savings MAY exist
  Stage 1.5 (model_overkill.py) — estimates the financial impact of downgrading
  Stage 2   (this module)       — evaluates whether the downgrade is SAFE

This module does not confirm that savings exist or calculate their size.
It only answers: did the cheaper model produce output that is acceptable?

Takes a pair of actual outputs — one from the current flagship model, one
from the recommended cheaper model — and returns an equivalence score from
0.0 to 1.0. A finding is safe to act on only when this score meets the
task-appropriate threshold.

MVP implementation: deterministic, offline, no API calls.
Scoring uses text normalization, stopword filtering, and Jaccard token overlap.

Future upgrade path: replace or supplement _score_outputs() with an
LLM-as-judge call (e.g. Claude scoring both outputs against a rubric).
The public interface — evaluate_output_pair() and QualityEvaluationResult —
stays the same regardless of what scoring strategy is used underneath.
The evaluation_method field on QualityEvaluationResult makes every result
auditable: callers can tell which strategy produced a given score.

Public interface:
    evaluate_output_pair(...) -> QualityEvaluationResult
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple


# ---------------------------------------------------------------------------
# Evaluation method identifier
# Stored on every result so that a future LLM-as-judge scorer produces results
# distinguishable from this deterministic MVP scorer at audit time.
# ---------------------------------------------------------------------------

_EVALUATION_METHOD = "deterministic_text_similarity_v1"


# ---------------------------------------------------------------------------
# Label task types
# These tasks produce short, discrete labels where exact string comparison is
# a reliable equivalence signal. "positive" vs "negative" is an unambiguous
# mismatch; partial credit is not meaningful here.
# ---------------------------------------------------------------------------

LABEL_TASK_TYPES = {
    "classification",
    "sentiment_analysis",
    "intent_detection",
    "routing",
    "boolean_check",
    "tagging",
}

# Tasks where near-match is acceptable — outputs are longer and paraphrase is fine.
_SOFT_THRESHOLD_TASK_TYPES = {
    "summarization",
    "rewrite",
    "extraction",
    "entity_extraction",
    "keyword_extraction",
}

# Common English function words excluded from token overlap scoring.
# Removing these makes similarity reflect shared content words rather than
# shared sentence structure, which is more meaningful for output comparison.
STOPWORDS = {
    "a", "an", "the",
    "is", "are", "was", "were", "be", "been",
    "to", "of", "and", "in", "on", "for", "with",
    "it", "its", "this", "that", "i", "you", "we",
}


# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------

@dataclass
class QualityEvaluationResult:
    """
    The result of a single Stage 2 output equivalence check.

    Produced by evaluate_output_pair(). One result per sampled request.
    Aggregate these across a candidate group to decide whether the
    recommended downgrade is safe to promote to a routing change.

    Attributes:
        request_id:         Identifier of the sampled request.
        task_type:          Task being performed (e.g. "classification").
        current_model:      Flagship model that produced current_output.
        recommended_model:  Cheaper model whose output is being validated.
        equivalence_score:  0.0–1.0 similarity between the two outputs.
        passed:             True if equivalence_score >= threshold used.
        rationale:          Human-readable explanation of the score.
        evaluation_method:  Identifier of the scoring strategy used.
    """
    request_id: str
    task_type: str
    current_model: str
    recommended_model: str
    equivalence_score: float
    passed: bool
    rationale: str
    evaluation_method: str


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def evaluate_output_pair(
    request_id: str,
    task_type: str,
    current_model: str,
    recommended_model: str,
    current_output: str,
    recommended_output: str,
    original_input: Optional[str] = None,
    threshold: Optional[float] = 0.95,
) -> QualityEvaluationResult:
    """
    Evaluate whether recommended_output is functionally equivalent to current_output.

    Stage 2 quality check — confirms a downgrade is safe, not that savings exist.

    Scoring strategy (deterministic MVP — no API calls):
      1. Normalize both outputs (lowercase, strip, collapse whitespace).
      2. If normalized outputs are identical → score = 1.0.
      3. If task_type is a label task → exact match = 1.0, mismatch = 0.0.
      4. Otherwise → Jaccard token overlap after stopword filtering.
      5. Score is clamped to [0.0, 1.0].

    Threshold behavior:
      - If threshold is provided, it is used directly.
      - If threshold is None, _default_threshold_for_task(task_type) is used,
        which applies 1.0 for label tasks and 0.85 for soft tasks.

    The original_input parameter is reserved for the future LLM-as-judge scorer,
    which will use it to evaluate output quality relative to the original prompt.
    It is not used in this MVP implementation.

    Args:
        request_id:         Identifier for the sampled request being evaluated.
        task_type:          Task being performed (drives scoring and threshold).
        current_model:      Flagship model that produced current_output.
        recommended_model:  Cheaper model whose output is under evaluation.
        current_output:     Actual output from the current (expensive) model.
        recommended_output: Actual output from the recommended (cheaper) model.
        original_input:     Original prompt sent to both models (optional).
        threshold:          Pass/fail cutoff. None = use task-type default.

    Returns:
        QualityEvaluationResult with score, pass/fail, rationale, and method.
    """
    _ = original_input  # reserved for future LLM-as-judge scorer

    effective_threshold = threshold if threshold is not None else _default_threshold_for_task(task_type)

    score, rationale = _score_outputs(task_type, current_output, recommended_output)
    score = _clamp_score(score)

    return QualityEvaluationResult(
        request_id=request_id,
        task_type=task_type,
        current_model=current_model,
        recommended_model=recommended_model,
        equivalence_score=score,
        passed=score >= effective_threshold,
        rationale=rationale,
        evaluation_method=_EVALUATION_METHOD,
    )


# ---------------------------------------------------------------------------
# Scoring logic
# ---------------------------------------------------------------------------

def _score_outputs(
    task_type: str,
    current_output: str,
    recommended_output: str,
) -> Tuple[float, str]:
    """Return (score, rationale) for a pair of outputs."""
    norm_current = _normalize_text(current_output)
    norm_recommended = _normalize_text(recommended_output)

    if norm_current == norm_recommended:
        return 1.0, "Outputs are identical after normalization."

    if _is_label_task(task_type):
        return 0.0, "Label task output differed; exact match is required for this task type."

    score = _token_overlap_score(norm_current, norm_recommended)
    return score, f"Token overlap similarity was {score:.2f} after stopword filtering."


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _normalize_text(text: object) -> str:
    """Lowercase, strip, and collapse internal whitespace. Coerces input to str."""
    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def _token_overlap_score(a: str, b: str) -> float:
    """
    Jaccard similarity over content word sets: |A ∩ B| / |A ∪ B|.

    Stopwords are excluded so similarity reflects shared content words rather
    than shared sentence structure. Returns 1.0 when both sets are empty.
    """
    tokens_a = set(a.split()) - STOPWORDS
    tokens_b = set(b.split()) - STOPWORDS

    if not tokens_a and not tokens_b:
        return 1.0
    if not tokens_a or not tokens_b:
        return 0.0

    intersection = len(tokens_a & tokens_b)
    union = len(tokens_a | tokens_b)
    return intersection / union


def _is_label_task(task_type: object) -> bool:
    """Return True if task_type produces short discrete labels."""
    return str(task_type).lower().strip() in LABEL_TASK_TYPES


def _clamp_score(score: float) -> float:
    """Clamp score to [0.0, 1.0]."""
    return max(0.0, min(1.0, score))


def _default_threshold_for_task(task_type: object) -> float:
    """
    Return the default pass/fail threshold for a given task type.

    Label tasks require exact match (1.0) — any label mismatch is a failure.
    Soft tasks (summarization, rewrite, extraction) allow near-match (0.85).
    All other tasks default to 0.95.

    This is only used when evaluate_output_pair() is called with threshold=None.
    An explicit threshold argument always takes precedence.
    """
    normalized = str(task_type).lower().strip()
    if normalized in LABEL_TASK_TYPES:
        return 1.0
    if normalized in _SOFT_THRESHOLD_TASK_TYPES:
        return 0.85
    return 0.95
