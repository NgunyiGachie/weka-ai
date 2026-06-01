"""
Abstract base class for all provider connectors.

A connector is responsible for two things only:
  1. Confirming it can reach its provider (test_connection).
  2. Fetching and normalizing provider events into CanonicalEvent objects
     (fetch_events).

This module does NOT import from the detection, reporting, or ingestion
pipeline. It is a pure interface definition. All business logic — grouping,
heuristics, savings estimation — lives downstream in the existing pipeline.
"""
from __future__ import annotations

from src.schema.canonical_event import CanonicalEvent


class BaseConnector:
    """Minimal interface every provider connector must satisfy."""

    def fetch_events(self) -> list[CanonicalEvent]:
        raise NotImplementedError

    def test_connection(self) -> bool:
        raise NotImplementedError
