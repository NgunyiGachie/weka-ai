"""
Output schema and serialization for waste detection findings.

This module is the boundary between detection logic and presentation.
It normalizes provider-specific finding objects (e.g. ModelOverkillFinding)
into a single, flat FindingRecord that the report writer can consume without
knowing anything about how findings were produced.

This layer is intentionally provider-agnostic: report_writer.py works only
with FindingRecord and never imports from the detection modules directly.

Public interface:
    build_finding_records(findings) -> List[FindingRecord]
    finding_to_dict(finding)        -> dict
    findings_to_json(findings)      -> str
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import List

from src.detection.model_overkill import ModelOverkillFinding


# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------

@dataclass
class FindingRecord:
    """
    A normalized, serialization-ready waste finding.

    All detection findings are converted into this shape before being passed
    to the report writer or written to disk. Fields map 1-to-1 to what a
    human reviewer or downstream system needs — no internal detection state
    leaks through.
    """
    waste_category: str
    feature_tag: str
    task_type: str
    current_model: str
    event_count: int
    recommended_model: str
    total_input_tokens: int
    total_output_tokens: int
    projected_monthly_cost_usd: float
    projected_monthly_cost_if_downgraded: float
    estimated_monthly_savings_usd: float
    estimated_annual_savings_usd: float
    savings_percentage: float
    confidence_score: float
    reasons: List[str]


# ---------------------------------------------------------------------------
# Conversion
# ---------------------------------------------------------------------------

def build_finding_records(findings: List[ModelOverkillFinding]) -> List[FindingRecord]:
    """
    Convert a list of ModelOverkillFinding objects into FindingRecord objects.

    waste_category is set to "model_overkill" for all records produced here.
    As new waste categories are added, extend this module with additional
    converter functions and route them through build_finding_records.
    """
    return [_from_model_overkill(f) for f in findings]


def _from_model_overkill(finding: ModelOverkillFinding) -> FindingRecord:
    return FindingRecord(
        waste_category="model_overkill",
        feature_tag=finding.feature_tag,
        task_type=finding.task_type,
        current_model=finding.current_model,
        event_count=finding.event_count,
        recommended_model=finding.recommended_model,
        total_input_tokens=finding.total_input_tokens,
        total_output_tokens=finding.total_output_tokens,
        projected_monthly_cost_usd=finding.projected_monthly_cost_usd,
        projected_monthly_cost_if_downgraded=finding.projected_monthly_cost_if_downgraded,
        estimated_monthly_savings_usd=finding.estimated_monthly_savings_usd,
        estimated_annual_savings_usd=finding.estimated_annual_savings_usd,
        savings_percentage=finding.savings_percentage,
        confidence_score=finding.heuristic_confidence,
        reasons=finding.reasons,
    )


# ---------------------------------------------------------------------------
# Serialization
# ---------------------------------------------------------------------------

def finding_to_dict(finding: FindingRecord) -> dict:
    """Return a plain dict representation of a FindingRecord."""
    return asdict(finding)


def findings_to_json(findings: List[FindingRecord]) -> str:
    """Return a JSON string for a list of FindingRecord objects."""
    return json.dumps([asdict(f) for f in findings], indent=2)
