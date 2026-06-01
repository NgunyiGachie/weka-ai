"""
Observability report generator for provider connector findings.

Produces observability_report.md from a list of ObservabilityFinding objects.
The report is structured around RISK and PATTERN — never dollars.

This module is completely parallel to src/reporting/report_writer.py and does
NOT import from it. The two report types serve different audiences:
  - report.md (cost report)     — engineering + finance, denominated in USD
  - observability_report.md     — ML/data teams, denominated in event counts,
                                   confidence scores, and traffic ratios

Intentionally absent from this module: cost_usd, savings, token counts,
FindingRecord, write_markdown_report. Do not add them.

Public interface:
    write_observability_report(findings, output_path) -> str
    observability_findings_to_json(findings)          -> str
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from src.schema.observability_finding import ObservabilityFinding


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def write_observability_report(
    findings: List[ObservabilityFinding],
    output_path: str = "outputs/observability_report.md",
) -> str:
    """
    Generate a Markdown observability report from ObservabilityFinding objects.

    Writes to output_path (creating parent directories as needed) and returns
    the Markdown string. Contains no dollar figures — use report.md for cost
    intelligence.

    Args:
        findings:    Findings from the observability analysis routines.
        output_path: Destination path for the written report.

    Returns:
        The full Markdown string written to disk.
    """
    md = _build_report(findings)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    return md


def observability_findings_to_json(findings: List[ObservabilityFinding]) -> str:
    """Return a JSON string for a list of ObservabilityFinding objects."""
    return json.dumps([f.model_dump() for f in findings], indent=2)


# ---------------------------------------------------------------------------
# Report assembly
# ---------------------------------------------------------------------------

def _build_report(findings: List[ObservabilityFinding]) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sections = [
        _section_title(timestamp),
        _section_executive_summary(findings),
    ]
    if findings:
        sections.append(_section_summary_table(findings))
        sections.append(_section_detailed_findings(findings))
    sections.append(_section_footer())
    return "\n\n".join(sections) + "\n"


def _section_title(timestamp: str) -> str:
    return f"# GetWeka AI Observability Report\n\n_Generated: {timestamp}_"


def _section_executive_summary(findings: List[ObservabilityFinding]) -> str:
    lines = ["## Executive Summary", ""]

    if not findings:
        lines += [
            "No observability findings were detected in this analysis window.",
            "",
            "> Observability findings require language_pair, confidence, or directional",
            "> traffic data from the provider. Ensure the connector is returning events.",
        ]
        return "\n".join(lines)

    by_type: Dict[str, int] = {}
    for f in findings:
        by_type[f.finding_type] = by_type.get(f.finding_type, 0) + 1

    pairs_analyzed = len({f.language_pair for f in findings if f.language_pair})
    high_findings = [f for f in findings if f.severity == "high"]
    top = high_findings[0] if high_findings else findings[0]

    type_lines = [f"- **{_format_finding_type(t)}:** {n}" for t, n in by_type.items()]

    lines += [
        f"- **Observability findings detected:** {len(findings)}",
        f"- **Language pairs analyzed:** {pairs_analyzed}",
        f"- **Highest-severity finding:** {top.summary}",
        "",
        "**Findings by type:**",
        "",
    ] + type_lines + [
        "",
        "> **Note:** Observability findings surface workload, quality, and routing",
        "> intelligence. They are not cost estimates. No dollar figures appear in",
        "> this report by design.",
    ]
    return "\n".join(lines)


def _section_summary_table(findings: List[ObservabilityFinding]) -> str:
    lines = [
        "## Findings Summary",
        "",
        "| Finding Type | Language Pair | Severity | Summary |",
        "|---|---|---|---|",
    ]
    for f in findings:
        pair = f.language_pair or "—"
        lines.append(
            f"| {_format_finding_type(f.finding_type)} "
            f"| `{pair}` "
            f"| {_format_severity(f.severity)} "
            f"| {f.summary} |"
        )
    return "\n".join(lines)


def _section_detailed_findings(findings: List[ObservabilityFinding]) -> str:
    blocks = ["## Detailed Findings"]
    for i, f in enumerate(findings, 1):
        blocks.append(_finding_block(i, f))
    return "\n\n".join(blocks)


def _finding_block(index: int, f: ObservabilityFinding) -> str:
    reason_lines = "\n".join(f"- {r}" for r in f.reasons)
    metrics_lines = _format_metrics(f.finding_type, f.metrics)

    return "\n".join([
        f"### Finding {index}: {_format_finding_type(f.finding_type)}",
        "",
        f"- **Provider:** {f.provider}",
        f"- **Language pair / direction:** `{f.language_pair or '—'}`",
        f"- **Severity:** {_format_severity(f.severity)}",
        "",
        "**Signals:**",
        "",
        reason_lines,
        "",
        "**Metrics:**",
        "",
        metrics_lines,
        "",
        "**Next step:**",
        "",
        _next_step(f.finding_type),
    ])


def _section_footer() -> str:
    return "\n".join([
        "---",
        "",
        "> **About observability findings:** These findings surface workload,",
        "> quality, and routing intelligence. They are not cost estimates.",
        "> Cost analysis activates when per-request token telemetry becomes",
        "> available (enterprise tier).",
    ])


# ---------------------------------------------------------------------------
# Metrics rendering — one renderer per finding_type
# ---------------------------------------------------------------------------

def _format_metrics(finding_type: str, metrics: dict) -> str:
    if finding_type == "workload_concentration":
        return _metrics_concentration(metrics)
    if finding_type == "confidence_anomaly":
        return _metrics_confidence(metrics)
    if finding_type == "routing_asymmetry":
        return _metrics_routing(metrics)
    # Fallback: generic key-value table
    return "\n".join(f"- **{k}:** {v}" for k, v in metrics.items())


def _metrics_concentration(m: dict) -> str:
    lines = [
        f"- **Dominant pair:** `{m.get('dominant_pair', '—')}`",
        f"- **Dominant share:** {m.get('dominant_share', 0) * 100:.1f}%",
        f"- **Total events:** {m.get('total_events', 0):,}",
        "",
        "**Volume distribution:**",
        "",
    ]
    for pair, pct in sorted(
        m.get("pair_share", {}).items(), key=lambda x: x[1], reverse=True
    ):
        lines.append(f"  - `{pair}`: {pct:.1f}%")
    return "\n".join(lines)


def _metrics_confidence(m: dict) -> str:
    lines = [f"- **Flagged pair:** `{m.get('flagged_pair', '—')}`", ""]
    per_pair = m.get("per_pair", {})
    if per_pair:
        lines += ["**Per-pair confidence stats:**", ""]
        for pair, stats in sorted(per_pair.items()):
            lines.append(
                f"  - `{pair}`: mean {stats['mean']:.3f} | "
                f"median {stats['median']:.3f} | "
                f"p5 {stats['p5']:.3f} | "
                f"n={stats['n']}"
            )
    return "\n".join(lines)


def _metrics_routing(m: dict) -> str:
    return "\n".join([
        f"- **Direction:** `{m.get('direction', '—')}`",
        f"- **Forward calls:** {m.get('forward', 0):,}",
        f"- **Reverse calls:** {m.get('reverse', 0):,}",
        f"- **Ratio:** {m.get('ratio', 0):.1f}x",
        f"- **Classification:** {m.get('classification', '—')}",
    ])


# ---------------------------------------------------------------------------
# Next-step guidance per finding type
# ---------------------------------------------------------------------------

_NEXT_STEPS = {
    "workload_concentration": (
        "Audit whether the dominant language pair is genuinely representative "
        "of the intended workload, or an artefact of a single high-volume integration. "
        "Consider rate limits, request batching, or model fallbacks scoped to this pair."
    ),
    "confidence_anomaly": (
        "Sample low-confidence translations for human review. "
        "Investigate whether the model lacks training coverage for this language pair "
        "or whether the source content is out-of-domain. "
        "Consider a model swap or post-processing filter for this pair."
    ),
    "routing_asymmetry": (
        "Confirm the asymmetry is intentional (broadcast use-case) and not a "
        "misconfigured bidirectional workflow. "
        "If broadcast is intentional, evaluate pre-translation caching for high-frequency "
        "source phrases to reduce redundant API calls."
    ),
}


def _next_step(finding_type: str) -> str:
    return _NEXT_STEPS.get(
        finding_type,
        "Review the finding metrics and consult the provider documentation.",
    )


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _format_finding_type(finding_type: str) -> str:
    return finding_type.replace("_", " ").title()


def _format_severity(severity: str) -> str:
    icons = {"high": "High", "medium": "Medium", "low": "Low"}
    return icons.get(severity, severity.title())
