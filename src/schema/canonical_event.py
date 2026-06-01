"""
Canonical event schema for normalized provider responses.

A CanonicalEvent is the common currency that all provider connectors
produce. Every field beyond `provider` and `model` is Optional because
different providers expose different levels of telemetry. Fields that a
provider does not expose are left as None — values are never fabricated.

This module intentionally does NOT import from any pipeline module
(ingestion, detection, reporting, etc.). It is a pure data definition.

model_version is parsed programmatically from the model string
(e.g. "babel-swahili-v1" → "v1", "babel-en-sw-v2.1" → "v2.1").
It is never hardcoded so that new provider model versions surface
automatically without connector changes.
"""
from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, model_validator


def _extract_model_version(model: str) -> Optional[str]:
    """
    Return the version token from a model name string, or None.

    Matches patterns like v1, v2, v1.0, v10, v2.1.3 — case-insensitive.
    Only the first match is returned. Returns None when no version token
    is found so callers can distinguish "no version" from version "v0".
    """
    match = re.search(r"(v\d+(?:\.\d+)*)", model, re.IGNORECASE)
    return match.group(1) if match else None


class CanonicalEvent(BaseModel):
    """
    A normalized provider event.

    Produced by connector fetch_events() calls. Consumed by analysis
    routines that are aware of which fields a given provider populates.

    Fields not exposed by the originating provider are None — never
    filled with defaults or fabricated values.
    """

    model_config = ConfigDict(protected_namespaces=())

    provider: str
    model: str
    model_version: Optional[str] = None

    task_type: Optional[str] = None
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    language_pair: Optional[str] = None
    confidence: Optional[float] = None

    cost_usd: Optional[float] = None
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None

    timestamp: Optional[datetime] = None
    request_id: Optional[str] = None

    raw: Optional[dict] = None

    @model_validator(mode="after")
    def _populate_model_version(self) -> "CanonicalEvent":
        """Derive model_version from model string if not explicitly set."""
        if self.model_version is None:
            self.model_version = _extract_model_version(self.model)
        return self
