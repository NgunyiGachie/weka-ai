"""Batch vs Real-Time Mismatch — identifies routes using the real-time API
for task types that are latency-insensitive and would qualify for Anthropic's
Message Batches API (50% cheaper).

Eligibility heuristics:
  - task_type is in BATCH_SAFE_TASK_TYPES
  - is_batch == False
  - No real-time SLA requirement inferred from the route name
"""
from __future__ import annotations

from typing import List

from src.routines.base import WasteRoutine
from src.schema import BATCH_DISCOUNT, BATCH_SAFE_TASK_TYPES, EventStream, Finding

MIN_EVENTS = 5
MIN_SAVING = 0.05

REALTIME_ROUTE_SIGNALS = {"stream", "chat", "live", "instant", "sync"}


class BatchMismatchRoutine(WasteRoutine):
    name = "Batch vs Real-Time Mismatch"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()
        scale = 30.0 / day_span

        for (route, task_type), events in stream.by_route_and_task().items():
            if task_type.lower() not in BATCH_SAFE_TASK_TYPES:
                continue
            if any(sig in route.lower() for sig in REALTIME_ROUTE_SIGNALS):
                continue

            realtime = [e for e in events if not e.is_batch]
            if len(realtime) < MIN_EVENTS:
                continue

            current_monthly = sum(e.cost_usd for e in realtime) * scale
            saving = round(current_monthly * BATCH_DISCOUNT, 2)

            if saving < MIN_SAVING:
                continue

            confidence = min(0.90, 0.65 + 0.05 * min(5, len(realtime) // 5))

            findings.append(
                Finding(
                    waste_category="Batch vs Real-Time Mismatch",
                    affected=f"{route} [{task_type}]",
                    monthly_cost_impact=saving,
                    confidence=round(confidence, 2),
                    evidence=[
                        {
                            "request_id": e.request_id,
                            "model": e.model,
                            "cost_usd": e.cost_usd,
                            "is_batch": e.is_batch,
                            "task_type": task_type,
                        }
                        for e in realtime[:5]
                    ],
                    recommendation=(
                        f"Migrate '{route}' ({task_type}) to the Anthropic Message Batches API. "
                        f"{len(realtime)} real-time calls over the observation window could be "
                        f"batched for a {BATCH_DISCOUNT:.0%} cost reduction "
                        f"(saving ~${saving:,.2f}/month). Batch results are typically "
                        "available within 24 hours."
                    ),
                )
            )

        return findings
