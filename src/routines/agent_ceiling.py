"""Agent Spend Ceiling Absence — detects agentic loops that have no
configured spend ceiling (has_spend_ceiling == False).

Without a ceiling an unbounded loop can exhaust budget in a single runaway
call chain.  This is a binary configuration finding: either the safeguard is
there or it isn't.  Confidence is therefore always high.

Cost impact is modelled as the P95 single-loop spend x monthly loop count,
representing the tail risk that a missing ceiling would otherwise cap.
"""
from __future__ import annotations

from typing import Dict, List

from src.routines.base import WasteRoutine
from src.schema import EventStream, Finding

CONFIDENCE = 0.95


class AgentSpendCeilingRoutine(WasteRoutine):
    name = "Agent Spend Ceiling Absence"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()
        scale = 30.0 / day_span

        uncapped: Dict[str, List] = {}
        for loop_id, events in stream.by_agent_loop().items():
            if any(e.has_spend_ceiling is False for e in events):
                uncapped[loop_id] = events

        if not uncapped:
            return []

        by_route: Dict[str, List[str]] = {}
        for loop_id, events in uncapped.items():
            route = events[0].route
            by_route.setdefault(route, []).append(loop_id)

        for route, loop_ids in by_route.items():
            loop_costs = [
                sum(e.cost_usd for e in uncapped[lid]) for lid in loop_ids
            ]
            sorted_costs = sorted(loop_costs)
            p95_idx = int(len(sorted_costs) * 0.95)
            p95_loop_cost = sorted_costs[min(p95_idx, len(sorted_costs) - 1)]

            monthly_loops = len(loop_ids) * scale
            monthly_risk = round(p95_loop_cost * monthly_loops, 2)

            findings.append(
                Finding(
                    waste_category="Agent Spend Ceiling Absence",
                    affected=f"{route} [{len(loop_ids)} loops]",
                    monthly_cost_impact=monthly_risk,
                    confidence=CONFIDENCE,
                    evidence=[
                        {
                            "loop_id": lid,
                            "turns": len(uncapped[lid]),
                            "loop_cost_usd": round(sum(e.cost_usd for e in uncapped[lid]), 4),
                            "has_spend_ceiling": False,
                        }
                        for lid in loop_ids[:5]
                    ],
                    recommendation=(
                        f"Add a spend ceiling to all agent loops on '{route}'. "
                        f"{len(loop_ids)} active loops have no ceiling configured. "
                        "Set max_tokens per step and a loop-level budget guard. "
                        f"At current volume, a single runaway loop would cost "
                        f"~${p95_loop_cost:.2f} before it would be caught manually."
                    ),
                )
            )

        return findings
