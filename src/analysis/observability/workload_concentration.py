"""
Workload concentration analysis for provider translation events.

Detects when a single language pair dominates translation volume beyond a
configurable threshold. High concentration on one pair creates fragility:
a model incident or quality regression for that pair disrupts the majority
of traffic with no fallback distribution.

This module does NOT compute cost or savings. It surfaces a workload risk
pattern. Dollar-denominated analysis is not possible without token telemetry,
which Daraja's free tier does not expose.
"""
from __future__ import annotations

from collections import Counter
from typing import List

from src.analysis.capability_aware import requires_fields
from src.schema.canonical_event import CanonicalEvent
from src.schema.observability_finding import ObservabilityFinding

CONCENTRATION_THRESHOLD = 0.50  # flag any pair exceeding 50% of total volume
_HIGH_SEVERITY_THRESHOLD = 0.70  # >70% → high; 50-70% → medium


@requires_fields("language_pair")
def workload_concentration(events: List[CanonicalEvent]) -> List[ObservabilityFinding]:
    """
    Return ObservabilityFindings for language pairs with dominant volume share.

    Args:
        events: Normalized CanonicalEvent objects from a provider connector.

    Returns:
        One finding per language pair that exceeds CONCENTRATION_THRESHOLD.
        Empty list if no pair exceeds the threshold or if telemetry is absent.
    """
    counts: Counter = Counter(
        e.language_pair for e in events if e.language_pair is not None
    )
    total = sum(counts.values())
    if total == 0:
        return []

    pair_shares = {pair: count / total for pair, count in counts.items()}
    provider = events[0].provider if events else "unknown"

    findings: List[ObservabilityFinding] = []

    for pair, share in sorted(pair_shares.items(), key=lambda x: x[1], reverse=True):
        if share <= CONCENTRATION_THRESHOLD:
            continue

        severity = "high" if share > _HIGH_SEVERITY_THRESHOLD else "medium"
        pct = round(share * 100, 1)

        reasons = [
            f"{pair} accounts for {pct}% of translation volume",
            "single-pair dependency creates model-incident fragility",
        ]
        if severity == "high":
            reasons.append(
                f"share exceeds {int(_HIGH_SEVERITY_THRESHOLD * 100)}% — "
                "consider diversifying workload or adding redundancy"
            )

        findings.append(ObservabilityFinding(
            finding_type="workload_concentration",
            provider=provider,
            language_pair=pair,
            severity=severity,
            summary=f"{pair} dominates at {pct}% of volume ({counts[pair]:,} of {total:,} events)",
            reasons=reasons,
            metrics={
                "pair_share": {p: round(s * 100, 1) for p, s in pair_shares.items()},
                "dominant_pair": pair,
                "dominant_share": round(share, 4),
                "total_events": total,
            },
        ))

    return findings
