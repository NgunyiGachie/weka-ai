"""
Synthetic LLM usage log generator for GetWeka pipeline testing and demos.

Produces a CSV file that matches the GetWeka ingestion schema:
    request_id, timestamp, provider, model, input_tokens, output_tokens, cost_usd,
    feature_tag, task_type

Generates three categories of traffic:
  - Wasteful:    flagship models on low-complexity tasks  → triggers overkill findings
  - Efficient:   right-sized models for the task          → no findings
  - Legitimate:  flagship models on genuinely hard tasks  → no findings, high spend

Legitimate routes include high-context enterprise workloads (legal analysis, financial
synthesis, multi-document reasoning) with token distributions that match real enterprise
usage. This creates a realistic FinOps picture: large total spend, a subset of which
is wasteful routing that the GetWeka pipeline can flag and remediate.

Events are spread across the last 7 days. Run the pipeline with --day-span 7 to project
costs correctly to a 30-day month.

Usage:
    python src/testing/generate_synthetic_logs.py
    python src/testing/generate_synthetic_logs.py --events 10000
    python src/testing/generate_synthetic_logs.py --output data/generated/custom.csv --seed 7

Then run the GetWeka pipeline:
    python src/main.py --input data/generated/synthetic_usage_logs.csv --day-span 7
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
# Pricing (USD per 1M tokens: input, output) — mirrors model_overkill.py
# ---------------------------------------------------------------------------

MODEL_PRICING = {
    "gpt-4o-mini":   (0.15,   0.60),
    "gpt-4o":        (5.00,  15.00),
    "gpt-4-turbo":   (10.00, 30.00),
    "claude-haiku":  (0.80,   4.00),
    "claude-sonnet": (3.00,  15.00),
    "claude-opus":   (15.00, 75.00),
    "gemini-flash":  (0.075,  0.30),
    "gemini-pro":    (1.25,   5.00),
    "gemini-ultra":  (7.00,  21.00),
}

# Timestamps spread across this window. Match --day-span when running the pipeline.
_WINDOW_DAYS = 7


# ---------------------------------------------------------------------------
# Route profiles
# Each profile describes one logical API usage pattern.
# Triangular token distributions: (low, high, mode) — mode is the most likely value.
# weight controls how often this route appears relative to others.
# ---------------------------------------------------------------------------

class RouteProfile(NamedTuple):
    feature_tag:  str
    task_type:    str
    model:        str
    provider:     str
    input_low:    int
    input_high:   int
    input_mode:   int   # triangular distribution peak
    output_low:   int
    output_high:  int
    output_mode:  int
    weight:       float


# --- Wasteful routes --------------------------------------------------------
# Flagship models on low-complexity tasks. Should trigger overkill findings.
# Token ranges are kept realistic for classification/tagging/routing workloads.

WASTEFUL_ROUTES: List[RouteProfile] = [
    RouteProfile("email-classifier",  "classification",    "claude-opus-4-7",        "anthropic", 100, 600,  400, 10, 60,  30,  4.0),
    RouteProfile("review-sentiment",  "sentiment_analysis","claude-opus-4-7",        "anthropic", 100, 600,  400,  5, 40,  15,  3.0),
    RouteProfile("entity-tagger",     "entity_extraction", "claude-opus-4-7",        "anthropic", 150, 700,  500, 20, 80,  40,  2.5),
    RouteProfile("fraud-review",      "classification",    "gpt-4o-2024-05-13",      "openai",    200, 800,  600, 15, 60,  30,  2.0),
    RouteProfile("content-tagger",    "tagging",           "claude-opus-4-7",        "anthropic",  50, 400,  200,  5, 40,  15,  1.5),
    RouteProfile("customer-routing",  "routing",           "gpt-4o-2024-05-13",      "openai",     50, 300,  150,  5, 25,  10,  1.5),
    RouteProfile("keyword-flagging",  "keyword_extraction","claude-opus-4-7",        "anthropic", 100, 500,  300, 15, 70,  35,  1.0),
    RouteProfile("intent-labeler",    "intent_detection",  "gemini-ultra-1.0",        "google",     50, 350,  180,  5, 30,  12,  1.0),
]

# --- Efficient routes -------------------------------------------------------
# Right-sized models for each task. No overkill — should NOT trigger findings.

EFFICIENT_ROUTES: List[RouteProfile] = [
    RouteProfile("spam-detector",     "classification",    "gpt-4o-mini-2024-07-18", "openai",    100, 500,  200,  5, 30,  10,  3.0),
    RouteProfile("sentiment-lite",    "sentiment_analysis","claude-haiku-4-5",       "anthropic", 150, 500,  250,  5, 25,  10,  2.5),
    RouteProfile("tag-suggester",     "tagging",           "claude-haiku-4-5",       "anthropic", 100, 400,  200,  5, 30,  12,  2.0),
    RouteProfile("quick-router",      "routing",           "gpt-4o-mini-2024-07-18", "openai",     50, 200,  100,  3, 15,   6,  2.0),
    RouteProfile("entity-lite",       "entity_extraction", "claude-haiku-4-5",       "anthropic", 150, 600,  300, 10, 50,  20,  1.5),
    RouteProfile("fast-classifier",   "classification",    "gemini-flash-1.5",        "google",    100, 400,  200,  5, 20,   8,  1.5),
]

# --- Legitimate flagship routes ---------------------------------------------
# Complex, high-context enterprise workloads where flagship models are justified.
# Large token distributions reflect real enterprise usage: legal review, financial
# synthesis, multi-document reasoning, long-form content generation.
# These should NOT trigger overkill findings — task types are not low-complexity.

LEGITIMATE_ROUTES: List[RouteProfile] = [
    # Summarization — high-context document ingestion
    RouteProfile("legal-summarizer",   "summarization",      "claude-opus-4-7",       "anthropic",  3000, 20000,  8000,  500, 5000, 2000, 2.0),
    RouteProfile("financial-digest",   "summarization",      "gpt-4o-2024-05-13",     "openai",     3000, 20000,  8000,  500, 5000, 2000, 1.5),

    # Analysis — multi-document reasoning, large context windows
    RouteProfile("document-analysis",  "analysis",           "gpt-4o-2024-05-13",     "openai",     5000, 25000, 10000, 1000, 8000, 3000, 1.5),
    RouteProfile("legal-analysis",     "analysis",           "claude-opus-4-7",       "anthropic",  5000, 25000, 10000, 1000, 8000, 3000, 2.0),
    RouteProfile("risk-assessor",      "analysis",           "gemini-ultra-1.0",       "google",     5000, 25000, 10000, 1000, 8000, 3000, 1.0),

    # Reasoning — complex multi-step, long context
    RouteProfile("sales-assistant",    "reasoning",          "claude-opus-4-7",       "anthropic",   800,  4000,  2000,  400, 2000,  800, 1.5),
    RouteProfile("contract-review",    "reasoning",          "claude-opus-4-7",       "anthropic",  8000, 30000, 15000,  500, 3000, 1500, 1.5),
    RouteProfile("onboarding-agent",   "reasoning",          "claude-opus-4-7",       "anthropic",   600,  3000,  1500,  300, 1500,  700, 1.0),

    # Longform generation — high output volume enterprise content
    RouteProfile("report-writer",      "longform_generation","gpt-4o-2024-05-13",     "openai",     8000, 30000, 12000, 2000,10000, 4000, 1.5),
    RouteProfile("enterprise-content", "longform_generation","claude-opus-4-7",       "anthropic",  8000, 30000, 12000, 2000,10000, 4000, 1.0),
]


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _get_pricing(model: str) -> Tuple[float, float]:
    m = model.lower()
    for key in sorted(MODEL_PRICING, key=len, reverse=True):
        if key in m:
            return MODEL_PRICING[key]
    return (1.00, 3.00)


def _calculate_cost(input_tokens: int, output_tokens: int, model: str) -> float:
    in_p, out_p = _get_pricing(model)
    return (input_tokens * in_p + output_tokens * out_p) / 1_000_000


def _sample_tokens(low: int, high: int, mode: int, rng: random.Random) -> int:
    return max(low, int(rng.triangular(low, high, mode)))


def _generate_timestamp(window_start: datetime, window_seconds: float, rng: random.Random) -> str:
    offset = rng.uniform(0, window_seconds)
    ts = window_start + timedelta(seconds=offset)
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


def _generate_event(
    profile: RouteProfile,
    rng: random.Random,
    window_start: datetime,
    window_seconds: float,
) -> dict:
    in_tok  = _sample_tokens(profile.input_low,  profile.input_high,  profile.input_mode,  rng)
    out_tok = _sample_tokens(profile.output_low, profile.output_high, profile.output_mode, rng)
    return {
        "request_id":    str(uuid.UUID(int=rng.getrandbits(128))),
        "timestamp":     _generate_timestamp(window_start, window_seconds, rng),
        "provider":      profile.provider,
        "model":         profile.model,
        "input_tokens":  in_tok,
        "output_tokens": out_tok,
        "cost_usd":      round(_calculate_cost(in_tok, out_tok, profile.model), 8),
        "feature_tag":   profile.feature_tag,
        "task_type":     profile.task_type,
    }


def _write_csv(events: List[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "request_id", "timestamp", "provider", "model",
        "input_tokens", "output_tokens", "cost_usd", "feature_tag", "task_type",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(events)


def _print_summary(
    events: List[dict],
    output: str,
    n_wasteful: int,
    n_efficient: int,
    n_legitimate: int,
) -> None:
    total_cost = sum(e["cost_usd"] for e in events)
    wasteful_cost = sum(
        e["cost_usd"] for e in events
        if e["feature_tag"] in {r.feature_tag for r in WASTEFUL_ROUTES}
    )
    print(f"\nGenerated {len(events):,} events → {output}")
    print(f"  Wasteful routes:    {len(WASTEFUL_ROUTES)} patterns  (~{n_wasteful:,} events)  ${wasteful_cost:,.2f} observed")
    print(f"  Efficient routes:   {len(EFFICIENT_ROUTES)} patterns  (~{n_efficient:,} events)")
    print(f"  Legitimate routes:  {len(LEGITIMATE_ROUTES)} patterns  (~{n_legitimate:,} events)")
    print(f"  Total observed spend: ${total_cost:,.2f}  (over {_WINDOW_DAYS} days)")
    print(f"\nRun the pipeline:")
    print(f"  python src/main.py --input {output} --day-span {_WINDOW_DAYS}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate synthetic LLM usage logs for GetWeka pipeline demos.",
    )
    parser.add_argument(
        "--events",
        type=int,
        default=5000,
        help="Number of events to generate (default: 5000).",
    )
    parser.add_argument(
        "--output",
        default="data/generated/synthetic_usage_logs.csv",
        help="Output CSV path (default: data/generated/synthetic_usage_logs.csv).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42).",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    rng = random.Random(args.seed)

    all_routes = WASTEFUL_ROUTES + EFFICIENT_ROUTES + LEGITIMATE_ROUTES
    weights = [r.weight for r in all_routes]

    now = datetime.now(timezone.utc)
    window_start = now - timedelta(days=_WINDOW_DAYS)
    window_seconds = _WINDOW_DAYS * 86400.0

    events: List[dict] = []
    wasteful_tags  = {r.feature_tag for r in WASTEFUL_ROUTES}
    efficient_tags = {r.feature_tag for r in EFFICIENT_ROUTES}

    n_wasteful = n_efficient = n_legitimate = 0
    for _ in range(args.events):
        route = rng.choices(all_routes, weights=weights, k=1)[0]
        events.append(_generate_event(route, rng, window_start, window_seconds))
        if route.feature_tag in wasteful_tags:
            n_wasteful += 1
        elif route.feature_tag in efficient_tags:
            n_efficient += 1
        else:
            n_legitimate += 1

    rng.shuffle(events)
    _write_csv(events, Path(args.output))
    _print_summary(events, args.output, n_wasteful, n_efficient, n_legitimate)


if __name__ == "__main__":
    main()
