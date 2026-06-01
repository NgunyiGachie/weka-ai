"""
Routing asymmetry analysis for provider translation events.

Detects heavily one-directional translation traffic. When A→B traffic
runs at a high multiple of B→A, it signals a broadcast pattern — one
source language feeding many target-language consumers with little or no
reverse translation. This is an optimization signal: broadcast patterns
are candidates for request batching and pre-computed caching.

Severity is "medium" for all routing asymmetry findings. This is an
optimization opportunity, not a risk or quality failure.

This module does NOT compute cost or savings. Token telemetry is required
for cost analysis; Daraja's free tier does not expose it.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

from src.analysis.capability_aware import requires_fields
from src.schema.canonical_event import CanonicalEvent
from src.schema.observability_finding import ObservabilityFinding

ASYMMETRY_THRESHOLD = 20    # flag A→B when forward:reverse ratio exceeds this
_BROADCAST_THRESHOLD = 100  # ratio >100 → "pure_broadcast", else "partial_bidirectional"


@requires_fields("source_language", "target_language")
def routing_analysis(events: List[CanonicalEvent]) -> List[ObservabilityFinding]:
    """
    Return ObservabilityFindings for heavily asymmetric directional traffic.

    For each direction A→B, computes ratio against B→A using max(reverse, 1)
    to avoid division by zero. Only the dominant direction of each pair is
    evaluated to prevent duplicate findings.

    Args:
        events: Normalized CanonicalEvent objects from a provider connector.

    Returns:
        One finding per direction pair exceeding ASYMMETRY_THRESHOLD.
        Empty list if no asymmetry is detected or if telemetry is absent.
    """
    direction_counts: Dict[Tuple[str, str], int] = defaultdict(int)
    for e in events:
        if e.source_language is None or e.target_language is None:
            continue
        direction_counts[(e.source_language, e.target_language)] += 1

    provider = events[0].provider if events else "unknown"
    findings: List[ObservabilityFinding] = []

    for (src, tgt), forward_count in sorted(
        direction_counts.items(), key=lambda x: x[1], reverse=True
    ):
        reverse_count = direction_counts.get((tgt, src), 0)

        # Only process the dominant direction to avoid duplicate findings
        if forward_count <= reverse_count:
            continue

        ratio = forward_count / max(reverse_count, 1)
        if ratio <= ASYMMETRY_THRESHOLD:
            continue

        classification = (
            "pure_broadcast" if ratio > _BROADCAST_THRESHOLD
            else "partial_bidirectional"
        )
        direction_label = f"{src}->{tgt}"

        reasons = [
            f"{direction_label} runs {forward_count}:{max(reverse_count, 1)} "
            f"against reverse direction (ratio {ratio:.1f}x)",
            "broadcast pattern — candidate for batching and caching",
        ]
        if classification == "pure_broadcast":
            reasons.append(
                "ratio exceeds 100:1 — reverse translation is negligible or absent"
            )

        findings.append(ObservabilityFinding(
            finding_type="routing_asymmetry",
            provider=provider,
            language_pair=direction_label,
            severity="medium",
            summary=(
                f"{direction_label} traffic is {ratio:.0f}x the reverse "
                f"({forward_count} vs {reverse_count}) — {classification}"
            ),
            reasons=reasons,
            metrics={
                "direction": direction_label,
                "forward": forward_count,
                "reverse": reverse_count,
                "ratio": round(ratio, 2),
                "classification": classification,
            },
        ))

    return findings
