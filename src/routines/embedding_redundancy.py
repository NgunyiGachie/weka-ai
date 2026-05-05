"""Embedding Redundancy — detects identical content being processed by an
embedding or semantic-processing route more than once.

Unlike prompt cache miss (which flags any uncached repeat), this routine is
scoped to task_type == 'embedding' and treats every duplicate call after the
first as 100% wasted spend, because the resulting vector should have been
stored and reused rather than recomputed.
"""
from __future__ import annotations

from typing import Dict, List

from src.routines.base import WasteRoutine
from src.schema import EventStream, Finding

EMBEDDING_TASK_TYPES = {"embedding", "embed", "vectorise", "vectorize"}
MIN_DUPLICATES = 1
MIN_SAVING = 0.001


class EmbeddingRedundancyRoutine(WasteRoutine):
    name = "Embedding Redundancy"

    def run(self, stream: EventStream) -> List[Finding]:
        findings: List[Finding] = []
        day_span = stream.day_span()
        scale = 30.0 / day_span

        embedding_events = [
            e for e in stream.events
            if e.task_type.lower() in EMBEDDING_TASK_TYPES
        ]
        if not embedding_events:
            return []

        by_hash: Dict[str, List] = {}
        for e in embedding_events:
            by_hash.setdefault(e.prompt_hash, []).append(e)

        for prompt_hash, events in by_hash.items():
            duplicates = events[1:]
            if len(duplicates) < MIN_DUPLICATES:
                continue

            monthly_wasted = sum(e.cost_usd for e in duplicates) * scale
            if monthly_wasted < MIN_SAVING:
                continue

            sample = events[0]
            confidence = min(0.95, 0.70 + 0.05 * len(duplicates))

            findings.append(
                Finding(
                    waste_category="Embedding Redundancy",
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
                        }
                        for e in events[:5]
                    ],
                    recommendation=(
                        f"Cache embedding vectors for '{sample.route}'. "
                        f"Content hash '{prompt_hash}' was embedded {len(events)} times "
                        f"({len(duplicates)} redundant calls). "
                        "Store vectors in a vector DB or object cache keyed by content hash."
                    ),
                )
            )

        return findings
