"""
Confidence profiling analysis for provider translation events.

Detects language pairs where the model's self-reported confidence score
is consistently below an acceptable threshold. Low confidence on a pair
means the model is uncertain about its own output — the consumer pays
full rate for output the model itself does not trust.

This module does NOT compute cost or savings — it does not have token
telemetry. It surfaces a quality signal that is actionable regardless
of tier: a low-confidence pair is a candidate for human review, model
swap, or data augmentation.

Statistics are computed with the stdlib statistics module (no extra deps).
"""
from __future__ import annotations

import statistics
from typing import Dict, List

from src.analysis.capability_aware import requires_fields
from src.schema.canonical_event import CanonicalEvent
from src.schema.observability_finding import ObservabilityFinding

CONFIDENCE_THRESHOLD = 0.80   # flag pairs with mean confidence below this
MIN_SAMPLE = 5                # minimum events per pair to compute reliable stats
_HIGH_SEVERITY_THRESHOLD = 0.70  # mean < 0.70 → high; 0.70–0.80 → medium


@requires_fields("confidence", "language_pair")
def confidence_profiling(events: List[CanonicalEvent]) -> List[ObservabilityFinding]:
    """
    Return ObservabilityFindings for language pairs with below-threshold confidence.

    Pairs with fewer than MIN_SAMPLE events with non-None confidence are skipped
    — the sample is too small to be statistically meaningful.

    Args:
        events: Normalized CanonicalEvent objects from a provider connector.

    Returns:
        One finding per language pair whose mean confidence < CONFIDENCE_THRESHOLD.
        Empty list if no pair falls below threshold or if telemetry is absent.
    """
    # Group confidence scores by language_pair, filtering out None values
    by_pair: Dict[str, List[float]] = {}
    for e in events:
        if e.language_pair is None or e.confidence is None:
            continue
        by_pair.setdefault(e.language_pair, []).append(e.confidence)

    provider = events[0].provider if events else "unknown"
    findings: List[ObservabilityFinding] = []

    # Build per-pair stats for all pairs (used in metrics regardless of flagging)
    per_pair_stats: Dict[str, dict] = {}
    for pair, scores in by_pair.items():
        if len(scores) < MIN_SAMPLE:
            continue
        per_pair_stats[pair] = {
            "mean": round(statistics.mean(scores), 4),
            "median": round(statistics.median(scores), 4),
            "p5": round(_percentile(scores, 5), 4),
            "n": len(scores),
        }

    for pair, stats in per_pair_stats.items():
        mean_conf = stats["mean"]
        if mean_conf >= CONFIDENCE_THRESHOLD:
            continue

        severity = "high" if mean_conf < _HIGH_SEVERITY_THRESHOLD else "medium"

        reasons = [
            f"{pair} mean confidence {mean_conf:.2f} (below {CONFIDENCE_THRESHOLD} threshold)",
            "you pay full rate for uncertain output",
        ]
        if stats["p5"] < 0.60:
            reasons.append(
                f"p5 confidence is {stats['p5']:.2f} — tail of very low-quality responses present"
            )

        findings.append(ObservabilityFinding(
            finding_type="confidence_anomaly",
            provider=provider,
            language_pair=pair,
            severity=severity,
            summary=(
                f"{pair} mean confidence {mean_conf:.2f} "
                f"across {stats['n']} events (threshold: {CONFIDENCE_THRESHOLD})"
            ),
            reasons=reasons,
            metrics={
                "per_pair": per_pair_stats,
                "flagged_pair": pair,
            },
        ))

    return findings


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _percentile(data: List[float], pct: float) -> float:
    """
    Return the pct-th percentile (0–100) of data using linear interpolation.

    Requires at least one data point. Caller is responsible for ensuring
    len(data) >= MIN_SAMPLE before calling.
    """
    s = sorted(data)
    n = len(s)
    k = pct / 100.0 * (n - 1)
    lo = int(k)
    hi = min(lo + 1, n - 1)
    return s[lo] + (k - lo) * (s[hi] - s[lo])
