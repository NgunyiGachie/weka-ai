"""
Markdown report writer for waste detection findings.

This module only formats and writes reports. It receives FindingRecord objects
from findings.py and has no knowledge of how those findings were produced.
No savings are calculated here, no findings are mutated, no external calls
are made.

Public interface:
    write_markdown_report(findings, output_path) -> str
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from src.reporting.findings import FindingRecord


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def write_markdown_report(
    findings: List[FindingRecord],
    output_path: str = "outputs/report.md",
) -> str:
    """
    Generate a Markdown report from a list of FindingRecord objects.

    Writes the report to output_path (creating parent directories as needed)
    and returns the Markdown string for further use or testing.

    FindingRecord is expected to include event_count: int. The report uses
    this field in each detailed finding block to show how many API calls were
    affected. Ensure findings.py populates it before calling this function.

    Args:
        findings:    Normalized findings from findings.build_finding_records().
        output_path: File path for the written report.

    Returns:
        The full Markdown string that was written to disk.
    """
    md = _build_report(findings)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")

    return md


# ---------------------------------------------------------------------------
# Report assembly
# ---------------------------------------------------------------------------

def _build_report(findings: List[FindingRecord]) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sections = [
        _section_title(timestamp),
        _section_executive_summary(findings),
    ]

    if findings:
        sections.append(_section_summary_table(findings))
        sections.append(_section_detailed_findings(findings))

    return "\n\n".join(sections) + "\n"


def _section_title(timestamp: str) -> str:
    return f"# GetWeka AI Spend Intelligence Report\n\n_Generated: {timestamp}_"


def _section_executive_summary(findings: List[FindingRecord]) -> str:
    lines = ["## Executive Summary", ""]

    if not findings:
        lines += [
            "No model overkill findings were detected in this analysis window.",
            "",
            "> All findings are estimates based on token usage and published model pricing.",
            "> Stage 2 quality evaluation is required before making production changes.",
        ]
        return "\n".join(lines)

    total_spend = sum(f.projected_monthly_cost_usd for f in findings)
    total_savings = sum(f.estimated_monthly_savings_usd for f in findings)
    total_annual = sum(f.estimated_annual_savings_usd for f in findings)
    top = max(findings, key=lambda f: f.estimated_monthly_savings_usd)

    concentration = _calculate_provider_concentration(findings)
    concentration_lines = [
        f"- {provider}: {pct}%"
        for provider, pct in concentration.items()
    ]

    lines += [
        f"- **Findings detected:** {len(findings)}",
        f"- **Total projected monthly spend analyzed:** {_format_money(total_spend)}",
        f"- **Total estimated monthly savings:** {_format_money(total_savings)}",
        f"- **Total estimated annual savings:** {_format_money(total_annual)}",
        f"- **Highest-value finding:** `{top.feature_tag}` — {_format_money(top.estimated_monthly_savings_usd)}/month",
        "",
        "**Provider spend distribution (analyzed findings):**",
        "",
    ] + concentration_lines + [
        "",
        "> **Note:** Findings are statistical estimates derived from token usage patterns",
        "> and published model pricing. Stage 2 quality evaluation (quality_evaluator.py)",
        "> must confirm model equivalence before any routing changes are made.",
    ]
    return "\n".join(lines)


def _section_summary_table(findings: List[FindingRecord]) -> str:
    lines = [
        "## Findings Summary",
        "",
        "| Waste Category | Feature | Task | Current Model | Recommended Model | Monthly Savings | Savings % | Confidence |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for f in findings:
        lines.append(
            f"| {f.waste_category} "
            f"| `{f.feature_tag}` "
            f"| {f.task_type} "
            f"| `{f.current_model}` "
            f"| `{f.recommended_model}` "
            f"| {_format_money(f.estimated_monthly_savings_usd)} "
            f"| {_format_percentage(f.savings_percentage)} "
            f"| {_format_confidence(f.confidence_score)} |"
        )
    return "\n".join(lines)


def _section_detailed_findings(findings: List[FindingRecord]) -> str:
    blocks = ["## Detailed Findings"]
    for i, f in enumerate(findings, 1):
        blocks.append(_finding_block(i, f))
    return "\n\n".join(blocks)


def _finding_block(index: int, f: FindingRecord) -> str:
    driver_lines = "\n".join(f"- {r}" for r in f.reasons)
    return "\n".join([
        f"### Finding {index}: {f.waste_category.replace('_', ' ').title()}",
        "",
        f"- **Feature:** `{f.feature_tag}`",
        f"- **Task:** {f.task_type}",
        f"- **Current model:** `{f.current_model}`",
        f"- **Recommended model:** `{f.recommended_model}`",
        f"- **Events analyzed:** {f.event_count:,}",
        f"- **Input tokens analyzed:** {f.total_input_tokens:,}",
        f"- **Output tokens analyzed:** {f.total_output_tokens:,}",
        f"- **Projected monthly cost:** {_format_money(f.projected_monthly_cost_usd)}",
        f"- **Projected cost if downgraded:** {_format_money(f.projected_monthly_cost_if_downgraded)}",
        f"- **Estimated monthly savings:** {_format_money(f.estimated_monthly_savings_usd)}",
        f"- **Estimated annual savings:** {_format_money(f.estimated_annual_savings_usd)}",
        f"- **Savings percentage:** {_format_percentage(f.savings_percentage)}",
        f"- **Stage 1 confidence:** {_format_confidence(f.confidence_score)}",
        "",
        "**Confidence drivers (Stage 1 signals):**",
        "",
        driver_lines,
        "",
        "**Next step:**",
        "",
        "Run Stage 2 quality evaluation to verify the recommended model produces "
        "equivalent output on a representative sample before changing routing.",
    ])


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _format_money(value: float) -> str:
    return f"${value:,.2f}"


def _format_percentage(value: float) -> str:
    return f"{value:.1f}%"


def _format_confidence(value: float) -> str:
    if value >= 0.80:
        label = "High"
    elif value >= 0.50:
        label = "Medium"
    else:
        label = "Low"
    return f"{label} ({value:.2f})"


def _infer_provider(model: str) -> str:
    m = model.lower()
    if any(k in m for k in ("gpt-", "o1-", "o3-", "o4-")):
        return "OpenAI"
    if "claude-" in m:
        return "Anthropic"
    if "gemini-" in m:
        return "Google"
    return "Other"


def _calculate_provider_concentration(findings: List[FindingRecord]) -> Dict[str, float]:
    """Return provider → % of analyzed monthly spend, sorted by spend descending."""
    spend: Dict[str, float] = {}
    for f in findings:
        provider = _infer_provider(f.current_model)
        spend[provider] = spend.get(provider, 0.0) + f.projected_monthly_cost_usd

    total = sum(spend.values())
    if total == 0:
        return {}

    return {
        provider: round(value / total * 100, 1)
        for provider, value in sorted(spend.items(), key=lambda x: x[1], reverse=True)
    }
