"""
End-to-end pipeline test for Daraja observability analysis routines.

Flow tested:
    mock raw responses
    → DarajaConnector._normalize_event (produces CanonicalEvents)
    → workload_concentration / confidence_profiling / routing_analysis
    → write_observability_report (produces observability_report.md)

The mock batch is deliberately seeded to trigger all three finding types:
    Workload concentration:  English-Swahili ~73% of volume (>50% threshold)
    Confidence anomaly:      English-Somali avg ~0.72 (< 0.80 threshold, n=8 ≥ MIN_SAMPLE)
    Routing asymmetry:       English→Swahili 52 calls vs Swahili→English 1 (52:1 ratio > 20)

Run from project root:  python tests/test_observability_pipeline.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.connectors.daraja_connector import DarajaConnector
from src.analysis.observability import workload_concentration, confidence_profiling, routing_analysis
from src.reports.observability_report import write_observability_report, observability_findings_to_json


# ---------------------------------------------------------------------------
# Seeded mock batch
# ---------------------------------------------------------------------------

def build_mock_batch():
    """
    Build a batch of raw Daraja response dicts seeded to trigger all three routines.
    Returns a list of raw dicts (not yet normalized).
    """
    batch = []

    # English-Swahili: 52 calls — 73% of total, triggers concentration + routing asymmetry
    for i in range(52):
        batch.append({
            "translation": "Upatanisho wa bajeti...",
            "confidence": 0.95 if i % 4 else 0.88,
            "model": "babel-swahili-v1",
            "from": "English", "to": "Swahili",
            "language_pair": "English-Swahili",
        })

    # Swahili-English: 1 call — creates 52:1 routing asymmetry
    batch.append({
        "translation": "The budget reconciliation...",
        "confidence": 0.91,
        "model": "babel-swahili-v1",
        "from": "Swahili", "to": "English",
        "language_pair": "Swahili-English",
    })

    # English-Somali: 8 calls, mean confidence ~0.72 — triggers confidence anomaly
    for conf in [0.71, 0.68, 0.74, 0.69, 0.77, 0.72, 0.70, 0.73]:
        batch.append({
            "translation": "...", "confidence": conf,
            "model": "babel-somali-v1",
            "from": "English", "to": "Somali",
            "language_pair": "English-Somali",
        })

    # English-Yoruba: 6 calls, healthy confidence — should NOT trigger anything
    for conf in [0.89, 0.92, 0.87, 0.90, 0.91, 0.88]:
        batch.append({
            "translation": "...", "confidence": conf,
            "model": "babel-yoruba-v1",
            "from": "English", "to": "Yoruba",
            "language_pair": "English-Yoruba",
        })

    # English-Creole: 4 calls, perfect confidence, below MIN_SAMPLE — skipped by confidence routine
    for _ in range(4):
        batch.append({
            "translation": "Ayo, kouma to été?", "confidence": 1.0,
            "model": "babel-creole-v1",
            "from": "English", "to": "Creole",
            "language_pair": "English-Creole",
        })

    return batch


# ---------------------------------------------------------------------------
# Test runner
# ---------------------------------------------------------------------------

def run():
    print("=" * 60)
    print("OBSERVABILITY PIPELINE END-TO-END TEST")
    print("=" * 60)

    passed, failed = 0, 0

    def check(label, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  PASS  {label}")
        else:
            failed += 1
            print(f"  FAIL  {label}")

    # ------------------------------------------------------------------
    # Step 1: Normalize raw batch via connector
    # ------------------------------------------------------------------
    connector = DarajaConnector(api_key="dk_free_test")
    raw = build_mock_batch()
    events = [e for r in raw if (e := connector._normalize_event(r)) is not None]

    print(f"\nStep 1 — Normalized {len(raw)} raw responses → {len(events)} CanonicalEvents")
    check("all raw responses normalized (71 events)", len(events) == 71)

    from collections import Counter
    dist = Counter(e.language_pair for e in events)
    print("  Language pair distribution:")
    for pair, n in dist.most_common():
        print(f"    {pair:<22} {n:>3}  ({100 * n / len(events):.0f}%)")

    # ------------------------------------------------------------------
    # Step 2: Workload concentration
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Step 2 — workload_concentration")
    r_conc = workload_concentration(events)
    print(f"  Returned {len(r_conc)} finding(s)")
    for f in r_conc:
        print(f"  [{f.severity.upper()}] {f.summary}")
        print(f"  Metrics: dominant_pair={f.metrics['dominant_pair']}  share={f.metrics['dominant_share']:.1%}")
        for reason in f.reasons:
            print(f"    - {reason}")

    check("workload_concentration returns >=1 finding", len(r_conc) >= 1)
    check("finding_type is workload_concentration", r_conc[0].finding_type == "workload_concentration")
    check("English-Swahili flagged as dominant", "Swahili" in (r_conc[0].language_pair or ""))
    check("severity is high (>70% share)", r_conc[0].severity == "high")
    check("dominant_share > 0.70", r_conc[0].metrics["dominant_share"] > 0.70)
    check("no cost fields on finding", not hasattr(r_conc[0], "cost_usd"))

    # ------------------------------------------------------------------
    # Step 3: Confidence profiling
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Step 3 — confidence_profiling")
    r_conf = confidence_profiling(events)
    print(f"  Returned {len(r_conf)} finding(s)")
    for f in r_conf:
        print(f"  [{f.severity.upper()}] {f.summary}")
        stats = f.metrics.get("per_pair", {}).get(f.language_pair, {})
        print(f"  Metrics: mean={stats.get('mean')}  median={stats.get('median')}  p5={stats.get('p5')}  n={stats.get('n')}")
        for reason in f.reasons:
            print(f"    - {reason}")

    check("confidence_profiling returns >=1 finding", len(r_conf) >= 1)
    check("finding_type is confidence_anomaly", r_conf[0].finding_type == "confidence_anomaly")
    check("English-Somali flagged", "Somali" in (r_conf[0].language_pair or ""))
    check("severity medium (mean 0.70–0.80)", r_conf[0].severity == "medium")
    somali_stats = r_conf[0].metrics.get("per_pair", {}).get("English-Somali", {})
    check("mean confidence < 0.80", somali_stats.get("mean", 1.0) < 0.80)
    check("sample size n=8", somali_stats.get("n") == 8)
    check("English-Yoruba NOT flagged (mean ~0.90)", not any("Yoruba" in (f.language_pair or "") for f in r_conf))
    check("English-Creole NOT flagged (n=4 < MIN_SAMPLE=5)", not any("Creole" in (f.language_pair or "") for f in r_conf))

    # ------------------------------------------------------------------
    # Step 4: Routing asymmetry
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Step 4 — routing_analysis")
    r_route = routing_analysis(events)
    print(f"  Returned {len(r_route)} finding(s)")
    for f in r_route:
        print(f"  [{f.severity.upper()}] {f.summary}")
        m = f.metrics
        print(f"  Metrics: direction={m['direction']}  forward={m['forward']}  reverse={m['reverse']}  ratio={m['ratio']}  class={m['classification']}")
        for reason in f.reasons:
            print(f"    - {reason}")

    check("routing_analysis returns >=1 finding", len(r_route) >= 1)
    check("finding_type is routing_asymmetry", r_route[0].finding_type == "routing_asymmetry")
    check("English->Swahili flagged", "English" in r_route[0].metrics["direction"] and "Swahili" in r_route[0].metrics["direction"])
    check("forward=52, reverse=1", r_route[0].metrics["forward"] == 52 and r_route[0].metrics["reverse"] == 1)
    check("ratio >= 52", r_route[0].metrics["ratio"] >= 52)
    check("classification is partial_bidirectional", r_route[0].metrics["classification"] == "partial_bidirectional")
    check("severity is medium", r_route[0].severity == "medium")

    # ------------------------------------------------------------------
    # Step 5: Report generation — no dollar signs
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Step 5 — observability report generation")

    all_findings = r_conc + r_conf + r_route
    report_path = "outputs/test_observability_report.md"
    md = write_observability_report(all_findings, output_path=report_path)

    import pathlib
    check("observability_report.md written to disk", pathlib.Path(report_path).exists())
    check("report contains no '$' (no cost leakage)", "$" not in md)
    check("report mentions all three finding types",
          all(ft in md for ft in ["Workload Concentration", "Confidence Anomaly", "Routing Asymmetry"]))
    check("footer present (tier upgrade note)", "enterprise tier" in md.lower())

    # JSON serialization
    json_str = observability_findings_to_json(all_findings)
    import json
    data = json.loads(json_str)
    check("JSON: correct count", len(data) == len(all_findings))
    check("JSON: category = 'observability' on all records",
          all(r["category"] == "observability" for r in data))
    check("JSON: no 'cost_usd' key on any record",
          all("cost_usd" not in r for r in data))

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print(f"{passed} passed, {failed} failed")
    print("=" * 60)
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
