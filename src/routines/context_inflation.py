"""Context Window Inflation — flags routes where input_tokens significantly
exceed the expected ceiling for that task type.

Bloated contexts can result from: unsimplified system prompts, full document
dumps when only an excerpt is needed, accumulated conversation history, or
redundant few-shot examples.

Cost impact = excess_tokens x input_price x monthly_call_volume.
"""
from __future__ import annotations

import statistics
from typing import List, Optional

from src.routines.base import WasteRoutine
from src.schema import CONTEXT_CEILING, MODEL_PRICING, EventStream, Finding

INFLATION_RATIO = 1.5
MIN_EVENTS = 3
MIN_SAVING = 0.05


class ContextWindowInflationRoutine(WasteRoutine):
    name = "Context Window Inflation"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()
        scale = 30.0 / day_span

        for (route, task_type), events in stream.by_route_and_task().items():
            if len(events) < MIN_EVENTS:
                continue
            ceiling = CONTEXT_CEILING.get(task_type.lower())
            if ceiling is None:
                continue

            avg_input = statistics.mean(e.input_tokens for e in events)
            if avg_input < ceiling * INFLATION_RATIO:
                continue

            excess_per_call = avg_input - ceiling
            in_price, _ = MODEL_PRICING.get(events[0].model, (3.00, 15.00))
            monthly_calls = len(events) * scale
            monthly_wasted = excess_per_call * in_price / 1_000_000 * monthly_calls

            if monthly_wasted < MIN_SAVING:
                continue

            stddev = statistics.pstdev(e.input_tokens for e in events)
            confidence = min(0.92, 0.70 + 0.22 * (1 - min(1.0, stddev / max(excess_per_call, 1))))

            findings.append(
                Finding(
                    waste_category="Context Window Inflation",
                    affected=f"{route} [{task_type}]",
                    monthly_cost_impact=round(monthly_wasted, 2),
                    confidence=round(confidence, 2),
                    evidence=[
                        {
                            "request_id": e.request_id,
                            "model": e.model,
                            "input_tokens": e.input_tokens,
                            "output_tokens": e.output_tokens,
                            "cost_usd": e.cost_usd,
                            "ceiling": ceiling,
                        }
                        for e in sorted(events, key=lambda e: e.input_tokens, reverse=True)[:5]
                    ],
                    recommendation=(
                        f"Audit context assembly for '{route}' ({task_type}). "
                        f"Average input is {avg_input:,.0f} tokens vs expected ceiling of "
                        f"{ceiling:,} tokens ({avg_input/ceiling:.1f}x). "
                        "Trim system prompts, use retrieval-augmented excerpts, and prune "
                        "conversation history to reduce context bloat."
                    ),
                )
            )

        return findings
