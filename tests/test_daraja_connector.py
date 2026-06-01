"""
Smoke test for the Daraja connector.
Tests normalization logic against mock responses — no live API needed.
Run from project root:  python tests/test_daraja_connector.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.connectors.daraja_connector import DarajaConnector
from src.schema.canonical_event import CanonicalEvent

# ── Mock responses mirroring real Daraja API output ──────────────────────────
MOCK_RESPONSES = [
    {"translation": "Upatanisho wa bajeti umepungua kwa asilimia 3%",
     "confidence": 0.861, "model": "babel-swahili-v1",
     "from": "English", "to": "Swahili", "language_pair": "English-Swahili"},
    {"translation": "Ayo, kouma to été ek kouma to fine été?",
     "confidence": 1.0, "model": "babel-creole-v1",
     "from": "English", "to": "Creole", "language_pair": "English-Creole"},
    {"translation": "...", "confidence": 0.77, "model": "babel-somali-v1",
     "from": "English", "to": "Somali", "language_pair": "English-Somali"},
    # Edge case: missing confidence (defensive test)
    {"translation": "...", "model": "babel-yoruba-v1",
     "from": "English", "to": "Yoruba", "language_pair": "English-Yoruba"},
]

def run():
    connector = DarajaConnector(api_key="dk_free_test")
    events = [e for raw in MOCK_RESPONSES
              if (e := connector._normalize_event(raw)) is not None]

    passed, failed = 0, 0
    def check(label, cond):
        nonlocal passed, failed
        if cond: passed += 1; print(f"  PASS  {label}")
        else:    failed += 1; print(f"  FAIL  {label}")

    print(f"\nNormalized {len(events)} events\n" + "-"*50)

    # 1. Returns CanonicalEvent instances
    check("returns CanonicalEvent objects",
          all(isinstance(e, CanonicalEvent) for e in events))

    # 2. Field mapping correct
    e0 = events[0]
    check("provider = 'daraja'",        e0.provider == "daraja")
    check("model mapped",               e0.model == "babel-swahili-v1")
    check("source_language from 'from'", e0.source_language == "English")
    check("target_language from 'to'",   e0.target_language == "Swahili")
    check("language_pair mapped",        e0.language_pair == "English-Swahili")
    check("confidence mapped",           e0.confidence == 0.861)
    check("task_type = 'translation'",   e0.task_type == "translation")

    # 3. Telemetry NOT fabricated
    check("cost_usd is None",      e0.cost_usd is None)
    check("input_tokens is None",  e0.input_tokens is None)
    check("output_tokens is None", e0.output_tokens is None)

    # 4. Raw response preserved
    check("raw response preserved", e0.raw is not None and
          e0.raw.get("translation", "").startswith("Upatanisho"))

    # 5. Missing field handled gracefully (no crash, confidence None)
    check("missing confidence → None", events[3].confidence is None)

    print("-"*50)
    print(f"\n{passed} passed, {failed} failed\n")
    return failed == 0

if __name__ == "__main__":
    sys.exit(0 if run() else 1)