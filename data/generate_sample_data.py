"""
Generate a large synthetic LLM usage dataset for GetWeka pipeline demos.

Produces realistic event distributions across both model-overkill candidates
(flagship models on low-complexity tasks) and baseline traffic that should not
flag. Costs are computed from actual token counts and published pricing so
savings projections in the pipeline are grounded in real numbers.

Usage:
    python data/generate_sample_data.py
    python data/generate_sample_data.py --seed 7 --output data/custom.csv
    python data/generate_sample_data.py --window-days 14

Then run the pipeline with the matching --day-span flag:
    python src/main.py --input data/sample_usage_logs.csv --day-span 7
"""
from __future__ import annotations

import argparse
import csv
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, NamedTuple, Tuple


# ---------------------------------------------------------------------------
# Pricing — mirrors model_overkill.py exactly (USD per 1M tokens: in, out)
# ---------------------------------------------------------------------------

_MODEL_PRICING = {
    "gpt-4o-mini":  (0.15,  0.60),
    "gpt-4o":       (5.00,  15.00),
    "gpt-4-turbo":  (10.00, 30.00),
    "claude-haiku": (0.80,  4.00),
    "claude-sonnet":(3.00,  15.00),
    "claude-opus":  (15.00, 75.00),
    "gemini-flash": (0.075, 0.30),
    "gemini-pro":   (1.25,  5.00),
    "gemini-ultra": (7.00,  21.00),
}


def _get_pricing(model: str) -> Tuple[float, float]:
    m = model.lower()
    for key in sorted(_MODEL_PRICING, key=len, reverse=True):
        if key in m:
            return _MODEL_PRICING[key]
    return (1.00, 3.00)


def _cost(input_tokens: int, output_tokens: int, model: str) -> float:
    in_p, out_p = _get_pricing(model)
    return (input_tokens * in_p + output_tokens * out_p) / 1_000_000


# ---------------------------------------------------------------------------
# Group definitions
# ---------------------------------------------------------------------------

class Group(NamedTuple):
    feature_tag: str
    task_type: str
    model: str
    provider: str
    count: int
    avg_in: float
    std_in: float
    avg_out: float
    std_out: float


# Should flag — flagship model on low-complexity task
FLAGGING: List[Group] = [
    Group("email-classifier",   "classification",    "claude-opus-4-7",        "anthropic", 1000, 600,  150, 40, 10),
    Group("sentiment-analyzer", "sentiment_analysis","gpt-4o-2024-05-13",      "openai",     800, 300,   80, 15,  5),
    Group("entity-tagger",      "entity_extraction", "claude-opus-4-7",        "anthropic",  600, 800,  200, 60, 15),
    Group("intent-router",      "intent_detection",  "gpt-4o-2024-05-13",      "openai",    1500, 200,   50, 10,  3),
    Group("content-tagger",     "tagging",           "claude-opus-4-7",        "anthropic",  400, 400,  100, 30,  8),
    Group("boolean-checker",    "boolean_check",     "gpt-4-turbo-2024-04-09", "openai",     350, 150,   40, 10,  3),
    Group("keyword-extractor",  "keyword_extraction","gemini-ultra-1.0",        "google",     300, 500,  120, 45, 12),
    Group("routing-classifier", "routing",           "gpt-4o-2024-05-13",      "openai",     500, 250,   60, 12,  4),
]

# Should NOT flag — complex tasks, mid-tier models, economy tier, or too few events
NON_FLAGGING: List[Group] = [
    # Complex task types — flagship model is justified
    Group("qa-assistant",       "question_answering","claude-opus-4-7",        "anthropic",  200, 1200, 300, 400, 100),
    Group("code-reviewer",      "code_review",       "gpt-4o-2024-05-13",      "openai",     180, 2000, 500, 500, 150),
    Group("doc-summarizer",     "summarization",     "claude-opus-4-7",        "anthropic",  150, 3000, 800, 600, 200),
    Group("report-generator",   "generation",        "gpt-4o-2024-05-13",      "openai",     100, 1500, 400, 800, 200),
    # Mid-tier models already — not overkill
    Group("search-ranker",      "classification",    "claude-sonnet-4-6",      "anthropic",  300, 400,  100, 30,   8),
    Group("review-sentiment",   "sentiment_analysis","gpt-4o-mini-2024-07-18", "openai",     450, 200,   50, 15,   4),
    Group("tag-suggester",      "tagging",           "claude-haiku-4-5",       "anthropic",  350, 300,   75, 25,   6),
    # Economy tier — already optimal
    Group("quick-classifier",   "classification",    "claude-haiku-4-5",       "anthropic",  600, 150,   40, 10,   3),
    Group("fast-sentiment",     "sentiment_analysis","gemini-flash-1.5",        "google",     500, 200,   50, 12,   4),
    # Flagship + low-complexity but below MIN_EVENTS threshold
    Group("rare-tagger",        "tagging",           "claude-opus-4-7",        "anthropic",    3, 300,   80, 25,   6),
]


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

def _generate(groups: List[Group], rng: random.Random, window_days: int) -> List[dict]:
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=window_days)
    events = []

    for g in groups:
        for _ in range(g.count):
            offset = rng.uniform(0, window_days * 86400)
            ts = start + timedelta(seconds=offset)

            in_tok = max(10, int(rng.gauss(g.avg_in, g.std_in)))
            out_tok = max(1, int(rng.gauss(g.avg_out, g.std_out)))

            events.append({
                "request_id":   str(uuid.UUID(int=rng.getrandbits(128))),
                "timestamp":    ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "provider":     g.provider,
                "model":        g.model,
                "input_tokens": in_tok,
                "output_tokens":out_tok,
                "cost_usd":     round(_cost(in_tok, out_tok, g.model), 8),
                "feature_tag":  g.feature_tag,
                "task_type":    g.task_type,
            })

    rng.shuffle(events)
    return events


def _write(events: List[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["request_id", "timestamp", "provider", "model",
              "input_tokens", "output_tokens", "cost_usd", "feature_tag", "task_type"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(events)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic LLM usage logs.")
    parser.add_argument("--seed",        type=int,   default=42)
    parser.add_argument("--window-days", type=int,   default=7, dest="window_days")
    parser.add_argument("--output",      default="data/sample_usage_logs.csv")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    events = _generate(FLAGGING + NON_FLAGGING, rng, args.window_days)

    out = Path(args.output)
    _write(events, out)

    flagging_count = sum(g.count for g in FLAGGING)
    non_flagging_count = sum(g.count for g in NON_FLAGGING)

    print(f"Generated {len(events):,} events → {out}")
    print(f"  Flagging groups:    {len(FLAGGING):,}  ({flagging_count:,} events)")
    print(f"  Non-flagging groups:{len(NON_FLAGGING):,}  ({non_flagging_count:,} events)")
    print(f"  Window: {args.window_days} days")
    print(f"\nRun the pipeline:")
    print(f"  python src/main.py --input {out} --day-span {args.window_days}")


if __name__ == "__main__":
    main()
