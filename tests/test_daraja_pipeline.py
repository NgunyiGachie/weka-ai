"""
End-to-end pipeline test for the Daraja connector + observability analysis routines.

Flow tested:  mock responses → DarajaConnector._normalize_event
              → workload_concentration / confidence_profiling / routing_analysis
              → ObservabilityFinding results

The batch is seeded to trigger all three finding types:
  - Workload concentration:  English-Swahili is ~73% of volume (> 50% threshold)
  - Confidence anomaly:      English-Somali averages ~0.72 (< 0.80 threshold, n=8)
  - Routing asymmetry:       English->Swahili 52 calls vs Swahili->English 1 (52:1 ratio)

Run from project root:  python tests/test_daraja_pipeline.py
"""
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.connectors.daraja_connector import DarajaConnector
from src.analysis.observability import workload_concentration, confidence_profiling, routing_analysis


def build_mock_batch():
    """Seeded batch designed to trigger all three observability findings."""
    batch = []

    # English-Swahili: 52 calls — ~73% of total volume, healthy confidence
    for i in range(52):
        batch.append({
            "translation": "Upatanisho wa bajeti...",
            "confidence": 0.95 if i % 4 else 0.88,
            "model": "babel-swahili-v1",
            "from": "English", "to": "Swahili", "language_pair": "English-Swahili",
        })

    # Swahili-English: 1 call — creates 52:1 routing asymmetry
    batch.append({
        "translation": "The budget reconciliation...",
        "confidence": 0.91, "model": "babel-swahili-v1",
        "from": "Swahili", "to": "English", "language_pair": "Swahili-English",
    })

    # English-Somali: 8 calls, mean confidence ~0.72 — triggers confidence anomaly
    for conf in [0.71, 0.68, 0.74, 0.69, 0.77, 0.72, 0.70, 0.73]:
        batch.append({
            "translation": "...", "confidence": conf, "model": "babel-somali-v1",
            "from": "English", "to": "Somali", "language_pair": "English-Somali",
        })

    # English-Yoruba: 6 calls, healthy confidence — should NOT trigger anything
    for conf in [0.89, 0.92, 0.87, 0.90, 0.91, 0.88]:
        batch.append({
            "translation": "...", "confidence": conf, "model": "babel-yoruba-v1",
            "from": "English", "to": "Yoruba", "language_pair": "English-Yoruba",
        })

    # English-Creole: 4 calls — below MIN_SAMPLE, should NOT trigger confidence routine
    for _ in range(4):
        batch.append({
            "translation": "Ayo, kouma to été?", "confidence": 1.0,
            "model": "babel-creole-v1",
            "from": "English", "to": "Creole", "language_pair": "English-Creole",
        })

    return batch


def run():
    print("=" * 60)
    print("DARAJA CONNECTOR + ANALYSIS PIPELINE TEST")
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

    # ── Step 1: normalize raw batch via connector ──────────────────────
    connector = DarajaConnector(api_key="dk_free_test")
    raw = build_mock_batch()
    events = [e for r in raw if (e := connector._normalize_event(r)) is not None]

    print(f"\nStep 1 — {len(raw)} raw responses → {len(events)} CanonicalEvents\n")
    dist = Counter(e.language_pair for e in events)
    for pair, n in dist.most_common():
        print(f"    {pair:<22}  {n:>3} calls  ({100 * n / len(events):.0f}%)")

    check("all 71 events normalized", len(events) == 71)
    check("provider is 'daraja' on all events", all(e.provider == "daraja" for e in events))
    check("task_type is 'translation' on all events", all(e.task_type == "translation" for e in events))

    # ── Step 2: workload concentration ────────────────────────────────
    print("\n" + "-" * 60)
    r1 = workload_concentration(events)
    print(f"\nworkload_concentration → {len(r1)} finding(s)")
    for f in r1:
        print(f"  [{f.severity.upper()}]  {f.summary}")
        for reason in f.reasons:
            print(f"    • {reason}")

    check("returns at least one finding", len(r1) >= 1)
    check("finding_type = 'workload_concentration'", r1[0].finding_type == "workload_concentration")
    check("English-Swahili identified as dominant pair", r1[0].metrics["dominant_pair"] == "English-Swahili")
    check("dominant share > 70%", r1[0].metrics["dominant_share"] > 0.70)
    check("severity is 'high'", r1[0].severity == "high")
    check("total_events = 71", r1[0].metrics["total_events"] == 71)

    # ── Step 3: confidence profiling ──────────────────────────────────
    print("\n" + "-" * 60)
    r2 = confidence_profiling(events)
    print(f"\nconfidence_profiling → {len(r2)} finding(s)")
    for f in r2:
        stats = f.metrics.get("per_pair", {}).get(f.language_pair, {})
        print(f"  [{f.severity.upper()}]  {f.summary}")
        print(f"    mean={stats.get('mean')}  median={stats.get('median')}  p5={stats.get('p5')}  n={stats.get('n')}")
        for reason in f.reasons:
            print(f"    • {reason}")

    check("returns at least one finding", len(r2) >= 1)
    check("finding_type = 'confidence_anomaly'", r2[0].finding_type == "confidence_anomaly")
    check("English-Somali flagged", r2[0].language_pair == "English-Somali")
    check("severity is 'medium' (mean 0.70–0.80)", r2[0].severity == "medium")
    somali = r2[0].metrics.get("per_pair", {}).get("English-Somali", {})
    check("mean confidence < 0.80", somali.get("mean", 1.0) < 0.80)
    check("sample size n=8", somali.get("n") == 8)
    check("English-Yoruba NOT flagged", not any(f.language_pair == "English-Yoruba" for f in r2))
    check("English-Creole NOT flagged (n<5)", not any(f.language_pair == "English-Creole" for f in r2))

    # ── Step 4: routing asymmetry ──────────────────────────────────────
    print("\n" + "-" * 60)
    r3 = routing_analysis(events)
    print(f"\nrouting_analysis → {len(r3)} finding(s)")
    for f in r3:
        m = f.metrics
        print(f"  [{f.severity.upper()}]  {f.summary}")
        print(f"    direction={m['direction']}  forward={m['forward']}  reverse={m['reverse']}  ratio={m['ratio']}  class={m['classification']}")
        for reason in f.reasons:
            print(f"    • {reason}")

    check("returns at least one finding", len(r3) >= 1)
    check("finding_type = 'routing_asymmetry'", r3[0].finding_type == "routing_asymmetry")
    check("direction is English->Swahili", r3[0].metrics["direction"] == "English->Swahili")
    check("forward=52, reverse=1", r3[0].metrics["forward"] == 52 and r3[0].metrics["reverse"] == 1)
    check("ratio = 52.0", r3[0].metrics["ratio"] == 52.0)
    check("classification = 'partial_bidirectional'", r3[0].metrics["classification"] == "partial_bidirectional")
    check("severity is 'medium'", r3[0].severity == "medium")

    print("\n" + "=" * 60)
    print(f"{passed} passed, {failed} failed")
    print("=" * 60)
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
