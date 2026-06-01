"""
GetWeka AI — Model Overkill detection pipeline (MVP).

Orchestrates the full end-to-end run:
  load usage logs  (or fetch from a provider connector)
  → find heuristic candidates
  → estimate model overkill savings
  → normalize findings
  → write findings.json
  → write report.md

Usage:
    python src/main.py --input data/sample_usage_logs.csv
    python src/main.py --input data/sample_usage_logs.csv --day-span 7
    python src/main.py --connector daraja --api-key dk_free_xxx
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow `python src/main.py` to resolve `src.*` imports from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detection.heuristic import find_candidates
from src.detection.model_overkill import analyze_candidates
from src.ingestion.loader import load_usage_logs
from src.reporting.findings import build_finding_records, findings_to_json
from src.reporting.report_writer import write_markdown_report


def main() -> None:
    args = _parse_args()

    # ------------------------------------------------------------------
    # Load — two completely independent paths, never merged prematurely
    # ------------------------------------------------------------------
    if args.connector:
        events, canonical_events = _load_from_connector(args.connector, args.api_key)
        source_label = f"connector:{args.connector}"
    else:
        canonical_events = None
        try:
            events = load_usage_logs(args.input)
        except FileNotFoundError:
            print(f"Error: input file not found — {args.input}", file=sys.stderr)
            sys.exit(1)
        source_label = args.input

    if not events:
        print(f"Warning: no events loaded from {source_label}. Producing empty outputs.")

    # ------------------------------------------------------------------
    # Detect
    # ------------------------------------------------------------------
    candidates = find_candidates(events, day_span=args.day_span)
    model_findings = analyze_candidates(candidates)

    # ------------------------------------------------------------------
    # Normalize + export
    # ------------------------------------------------------------------
    finding_records = build_finding_records(model_findings)

    _write_json_output(findings_to_json(finding_records), args.findings_output)
    write_markdown_report(finding_records, output_path=args.report_output)

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    _print_summary(
        event_count=len(events),
        candidate_count=len(candidates),
        finding_count=len(finding_records),
        finding_records=finding_records,
        findings_output=args.findings_output,
        report_output=args.report_output,
    )

    # ------------------------------------------------------------------
    # Observability pipeline (connector path only — independent of cost pipeline)
    # ------------------------------------------------------------------
    if canonical_events is not None:
        _run_observability(canonical_events, args)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="GetWeka AI — detect model overkill waste in LLM usage logs.",
    )

    # Mutually exclusive load sources: file-based (existing) vs connector (new)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--input",
        default=None,
        help="Path to usage log file (CSV or JSON).",
    )
    source.add_argument(
        "--connector",
        default=None,
        choices=["daraja"],
        help="Provider connector to use instead of a local file (e.g. daraja).",
    )

    parser.add_argument(
        "--api-key",
        default=None,
        dest="api_key",
        help="API key for the selected connector (required when --connector is used).",
    )
    parser.add_argument(
        "--day-span",
        type=float,
        default=30.0,
        dest="day_span",
        help="Number of days the log window covers (default: 30).",
    )
    parser.add_argument(
        "--findings-output",
        default="outputs/findings.json",
        dest="findings_output",
        help="Output path for findings JSON (default: outputs/findings.json).",
    )
    parser.add_argument(
        "--report-output",
        default="outputs/report.md",
        dest="report_output",
        help="Output path for Markdown report (default: outputs/report.md).",
    )

    args = parser.parse_args()

    if args.connector and not args.api_key:
        parser.error(f"--api-key is required when --connector {args.connector} is used.")

    return args


def _load_from_connector(connector_name: str, api_key: str):
    """
    Instantiate the named connector and fetch events.

    Returns a tuple of:
      - list[dict]          pipeline dicts for the existing cost detection engine
      - list[CanonicalEvent] for the observability pipeline

    The two are kept separate so the cost pipeline never sees CanonicalEvent
    internals, and the observability pipeline gets the typed objects it needs.
    """
    from src.connectors.daraja_connector import DarajaConnector  # local import — zero startup cost when not used

    _CONNECTORS = {
        "daraja": lambda: DarajaConnector(api_key=api_key),
    }

    connector = _CONNECTORS[connector_name]()
    canonical_events = connector.fetch_events()
    pipeline_dicts = [_canonical_to_pipeline_dict(e) for e in canonical_events]
    return pipeline_dicts, canonical_events


def _run_observability(canonical_events: list, args) -> None:
    """
    Run all observability routines on CanonicalEvent objects and write outputs.

    Completely independent of the cost pipeline. Writes to separate files:
      outputs/observability_findings.json
      outputs/observability_report.md

    Does not modify findings.json or report.md.
    """
    from src.analysis.observability import workload_concentration, confidence_profiling, routing_analysis
    from src.reports.observability_report import write_observability_report, observability_findings_to_json

    obs_findings = (
        workload_concentration(canonical_events)
        + confidence_profiling(canonical_events)
        + routing_analysis(canonical_events)
    )

    obs_json_path = "outputs/observability_findings.json"
    obs_report_path = "outputs/observability_report.md"

    _write_json_output(observability_findings_to_json(obs_findings), obs_json_path)
    write_observability_report(obs_findings, output_path=obs_report_path)

    print(
        f"\n  Observability findings:    {len(obs_findings)}\n"
        f"  Observability JSON:        {obs_json_path}\n"
        f"  Observability report:      {obs_report_path}"
    )


def _canonical_to_pipeline_dict(event) -> dict:
    """
    Convert a CanonicalEvent into the dict shape load_usage_logs() produces.

    Fields the provider does not expose are None. The downstream heuristic
    engine already handles None/missing required fields by silently skipping
    the event — no special-casing needed here.
    """
    return {
        "model": event.model,
        "task_type": event.task_type,
        "feature_tag": None,          # not exposed by Daraja
        "input_tokens": event.input_tokens,
        "output_tokens": event.output_tokens,
        "cost_usd": event.cost_usd,
        # extra connector fields preserved for future analysis routines
        "provider": event.provider,
        "model_version": event.model_version,
        "source_language": event.source_language,
        "target_language": event.target_language,
        "language_pair": event.language_pair,
        "confidence": event.confidence,
        "request_id": event.request_id,
    }


def _write_json_output(json_str: str, output_path: str) -> None:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json_str, encoding="utf-8")


def _print_summary(
    event_count: int,
    candidate_count: int,
    finding_count: int,
    finding_records: list,
    findings_output: str,
    report_output: str,
) -> None:
    total_savings = sum(f.estimated_monthly_savings_usd for f in finding_records)
    print(
        f"\nGetWeka analysis complete.\n"
        f"  Events loaded:          {event_count:,}\n"
        f"  Candidates detected:    {candidate_count:,}\n"
        f"  Findings generated:     {finding_count:,}\n"
        f"  Estimated monthly savings: {_format_money(total_savings)}\n"
        f"  Findings JSON:          {findings_output}\n"
        f"  Report:                 {report_output}"
    )


def _format_money(value: float) -> str:
    return f"${value:,.2f}"


if __name__ == "__main__":
    main()
