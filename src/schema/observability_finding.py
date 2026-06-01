"""
Schema for observability findings produced by Daraja connector analysis routines.

ObservabilityFinding carries workload, quality, and routing intelligence.
It intentionally has NO cost fields, NO token fields, and NO savings fields.
These findings are a different kind of insight from cost findings (FindingRecord)
and must never appear in the cost report or be summed into any savings total.

Three finding_type values are defined, each produced by a matching routine:
    "workload_concentration"  — volume dominated by a single language pair
    "confidence_anomaly"      — mean model confidence below acceptable threshold
    "routing_asymmetry"       — heavily one-directional translation traffic

This module does NOT import from the detection, ingestion, or reporting pipeline.
It is a pure data definition that both analysis routines and the observability
report generator depend on.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel


class ObservabilityFinding(BaseModel):
    """
    A normalized observability finding from a provider connector analysis.

    Produced by routines in src/analysis/observability/.
    Consumed by src/reports/observability_report.py.

    Fields intentionally absent: cost_usd, savings, token counts.
    Use FindingRecord (src/reporting/findings.py) for cost intelligence.
    """

    category: str = "observability"
    finding_type: str          # "workload_concentration" | "confidence_anomaly" | "routing_asymmetry"
    provider: str
    language_pair: Optional[str]
    severity: str              # "low" | "medium" | "high"
    summary: str
    reasons: List[str]
    metrics: Dict              # finding-type-specific structured data
