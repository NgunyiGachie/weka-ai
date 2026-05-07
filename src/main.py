"""
GetWeka AI — Model Overkill detection pipeline (MVP).

Orchestrates the full end-to-end run:
  load usage logs
  → find heuristic candidates
  → estimate model overkill savings
  → normalize findings
  → write findings.json
  → write report.md

Usage:
    python src/main.py --input data/sample_usage_logs.csv
    python src/main.py --input data/sample_usage_logs.csv --day-span 7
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
    # Load
    # ------------------------------------------------------------------
    try:
        events = load_usage_logs(args.input)
    except FileNotFoundError:
        print(f"Error: input file not found — {args.input}", file=sys.stderr)
        sys.exit(1)

    if not events:
        print(f"Warning: no events loaded from {args.input}. Producing empty outputs.")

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


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="GetWeka AI — detect model overkill waste in LLM usage logs.",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to usage log file (CSV or JSON).",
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
    return parser.parse_args()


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
