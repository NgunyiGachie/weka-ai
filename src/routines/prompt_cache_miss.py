"""Prompt Cache Miss — identifies prompt hashes that appear multiple times
in the log without the cached flag set.

Anthropic's prompt caching charges ~10% of the base input price on cache
reads.  Every repeated uncached call pays full price.  The saving is:
  (repeat_calls - 1) x input_tokens x input_price x (1 - CACHE_READ_DISCOUNT)
"""
from __future__ import annotations

from typing import List

from src.routines.base import WasteRoutine
from src.schema import CACHE_READ_DISCOUNT, MODEL_PRICING, EventStream, Finding

MIN_REPEATS = 2
MIN_SAVING = 0.01


class PromptCacheMissRoutine(WasteRoutine):
    name = "Prompt Cache Miss"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()
        scale = 30.0 / day_span

        for prompt_hash, events in stream.by_prompt_hash().items():
            uncached = [e for e in events if not e.cached]
            if len(uncached) < MIN_REPEATS:
                continue

            missed_cache_calls = uncached[1:]
            monthly_wasted = sum(
                self._wasted_cost(e) for e in missed_cache_calls
            ) * scale

            if monthly_wasted < MIN_SAVING:
                continue

            sample = uncached[0]
            confidence = min(0.95, 0.6 + 0.05 * len(uncached))

            findings.append(
                Finding(
                    waste_category="Prompt Cache Miss",
                    affected=f"{sample.route} [hash:{prompt_hash}]",
                    monthly_cost_impact=round(monthly_wasted, 2),
                    confidence=round(confidence, 2),
                    evidence=[
                        {
                            "request_id": e.request_id,
                            "timestamp": str(e.timestamp),
                            "model": e.model,
                            "input_tokens": e.input_tokens,
                            "cost_usd": e.cost_usd,
                            "cached": e.cached,
                        }
                        for e in uncached[:5]
                    ],
                    recommendation=(
                        f"Enable prompt caching on '{sample.route}'. "
                        f"Prompt hash '{prompt_hash}' was called {len(uncached)} times "
                        f"without a cache hit, paying full input price each time. "
                        f"Cache reads cost ~{CACHE_READ_DISCOUNT:.0%} of base input price."
                    ),
                )
            )

        return findings

    def _wasted_cost(self, event) -> float:
        in_price, _ = MODEL_PRICING.get(event.model, (3.00, 15.00))
        return event.input_tokens * in_price / 1_000_000 * (1 - CACHE_READ_DISCOUNT)
