"""AI Waste Detection Agent — entry point.

Usage:
    python main.py                                  # uses default sample data
    python main.py --input data/my_logs.csv
    python main.py --input data/my_logs.json --out-dir results/
"""
from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from src import normaliser, report, runner

load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="AI waste detection agent")
    parser.add_argument(
        "--input",
        default="data/sample_usage_logs.csv",
        help="Usage log file (.csv or .json)",
    )
    parser.add_argument(
        "--out-dir",
        default="outputs",
        help="Directory for findings.json and report.md",
    )
    args = parser.parse_args()

    print(f"Loading events from {args.input} …")
    stream = normaliser.load(args.input)
    print(f"  {len(stream.events)} events loaded  |  {stream.day_span():.0f}-day window\n")

    print("Running waste detection routines …")
    findings = runner.run_all(stream)

    out = Path(args.out_dir)
    report.write_json(findings, out / "findings.json")
    report.write_markdown(findings, out / "report.md")

    total = sum(f.monthly_cost_impact for f in findings)
    print(f"\n{'─'*55}")
    print(f"  {len(findings)} finding(s)  |  ${total:,.2f} / month at risk")
    print(f"{'─'*55}")
    for f in findings:
        bar = "█" * int(f.confidence * 10)
        print(f"  [{bar:<10}] {f.confidence:.0%}  ${f.monthly_cost_impact:>8,.2f}/mo  {f.waste_category}")
        print(f"           └─ {f.affected}")
    print(f"\nOutputs written to {out}/")


if __name__ == "__main__":
    main()
