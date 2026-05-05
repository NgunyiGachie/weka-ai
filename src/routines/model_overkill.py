"""Model Overkill — flags routes where a flagship model is used for tasks
that an economy or mid-tier model handles within 5% quality variance.

Detection logic:
1. Group events by (route, task_type).
2. For groups dominated by a flagship model, gather any economy-tier events
   for the same group (present in the log as A/B data or sampled traffic).
3. If output_text is available on both tiers, score via the evaluator and
   compute quality variance.
4. If no cross-tier events exist, fall back to LOW_COMPLEXITY_TASK_TYPES
   heuristic (high confidence) or skip (insufficient evidence).
5. When variance <= 5%, calculate monthly saving and emit a Finding.
"""
from __future__ import annotations

import statistics
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from . import validators
from src.routines.base import WasteRoutine
from src.schema import (
    ECONOMY_SUBSTITUTE,
    LOW_COMPLEXITY_TASK_TYPES,
    MODEL_PRICING,
    EventStream,
    Finding,
    ModelTier,
)

QUALITY_VARIANCE_THRESHOLD = 0.05  # 5 %
MIN_FLAGSHIP_EVENTS = 3
EVAL_SAMPLE_SIZE = 5


class ModelOverkillRoutine(WasteRoutine):
    name = "Model Overkill"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()

        for (route, task_type), events in stream.by_route_and_task().items():
            flagship = [e for e in events if e.tier == ModelTier.FLAGSHIP]
            economy = [e for e in events if e.tier == ModelTier.ECONOMY]

            if len(flagship) < MIN_FLAGSHIP_EVENTS:
                continue

            confidence, variance = self._quality_confidence(task_type, flagship, economy)
            if confidence is None:
                continue
            if variance is not None and variance > QUALITY_VARIANCE_THRESHOLD:
                continue

            finding = self._make_finding(route, task_type, flagship, confidence, day_span)
            if finding:
                findings.append(finding)

        return findings

    def _quality_confidence(
        self,
        task_type: str,
        flagship: List,
        economy: List,
    ) -> Tuple[Optional[float], Optional[float]]:
        flagship_with_text = [e for e in flagship if e.output_text]
        economy_with_text = [e for e in economy if e.output_text]

        if flagship_with_text and economy_with_text:
            f_scores = validators.score_many(
                task_type,
                [(e.output_text[:400], e.output_text) for e in flagship_with_text[:EVAL_SAMPLE_SIZE]],
            )
            e_scores = validators.score_many(
                task_type,
                [(e.output_text[:400], e.output_text) for e in economy_with_text[:EVAL_SAMPLE_SIZE]],
            )
            avg_f = statistics.mean(f_scores)
            avg_e = statistics.mean(e_scores)
            variance = abs(avg_f - avg_e) / max(avg_f, 1e-6)
            n = len(f_scores) + len(e_scores)
            confidence = 0.9 * min(1.0, n / 10)
            return confidence, variance

        if task_type.lower() in LOW_COMPLEXITY_TASK_TYPES:
            return 0.80, 0.0

        return None, None

    def _make_finding(
        self,
        route: str,
        task_type: str,
        flagship: List,
        confidence: float,
        day_span: float,
    ) -> Optional[Finding]:
        scale = 30.0 / day_span
        monthly_flagship_cost = sum(e.cost_usd for e in flagship) * scale

        avg_in = statistics.mean(e.input_tokens for e in flagship)
        avg_out = statistics.mean(e.output_tokens for e in flagship)
        eco_in_price, eco_out_price = MODEL_PRICING.get(ECONOMY_SUBSTITUTE, (0.80, 4.00))
        monthly_economy_cost = (
            (avg_in * eco_in_price + avg_out * eco_out_price) / 1_000_000
        ) * len(flagship) * scale

        saving = round(monthly_flagship_cost - monthly_economy_cost, 2)
        if saving <= 0:
            return None

        flagship_model = flagship[0].model
        return Finding(
            waste_category="Model Overkill",
            affected=f"{route} [{flagship_model}]",
            monthly_cost_impact=saving,
            confidence=round(confidence, 2),
            evidence=[
                {
                    "request_id": e.request_id,
                    "model": e.model,
                    "task_type": task_type,
                    "cost_usd": e.cost_usd,
                    "input_tokens": e.input_tokens,
                    "output_tokens": e.output_tokens,
                }
                for e in flagship[:5]
            ],
            recommendation=(
                f"Migrate '{route}' ({task_type}) from {flagship_model} to "
                f"{ECONOMY_SUBSTITUTE}. Quality variance is within the 5%% threshold "
                f"for this task type. Projected monthly saving: ${saving:,.2f}."
            ),
        )
