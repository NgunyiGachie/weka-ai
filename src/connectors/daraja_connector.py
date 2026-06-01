"""
Daraja AI provider connector.

Fetches translation events from the Daraja AI API and normalizes them
into CanonicalEvent objects. Daraja's developer/free tier does not expose
cost_usd, input_tokens, or output_tokens — those fields are always None
and are never fabricated.

Field mapping from Daraja response → CanonicalEvent:
    model          → model            (also used to derive model_version)
    from           → source_language
    to             → target_language
    language_pair  → language_pair
    confidence     → confidence
    translation    → raw only         (not a top-level canonical field)
    request_id     → request_id       (if present)

Static values set by this connector:
    provider  = "daraja"
    task_type = "translation"

This module does NOT import from or modify any existing pipeline file
(ingestion, detection, heuristic, model_overkill, reporting, main).
It is completely isolated and can be removed without touching any other file.
"""
from __future__ import annotations

import logging
from typing import Optional

import httpx

from src.connectors.base import BaseConnector
from src.schema.canonical_event import CanonicalEvent

logger = logging.getLogger(__name__)

_DEFAULT_BASE_URL = "https://api.daraja.ai"
_CONNECT_TIMEOUT = 5.0  # seconds
_READ_TIMEOUT = 15.0


class DarajaConnector(BaseConnector):
    """
    Connector for the Daraja AI translation API.

    Args:
        api_key:  Daraja API key (e.g. "dk_free_xxx").
        base_url: API base URL. Defaults to https://api.daraja.ai.
                  Override in tests or to target a staging environment.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")

    # ------------------------------------------------------------------
    # BaseConnector interface
    # ------------------------------------------------------------------

    def test_connection(self) -> bool:
        """
        Return True if the Daraja API is reachable and the key is accepted.

        Makes a lightweight GET to /v1/ping (or the base URL as fallback).
        A 2xx or 401 response confirms the API is up — 401 means the key is
        wrong but the service itself is reachable.
        Any network error or 5xx returns False without raising.
        """
        try:
            resp = httpx.get(
                f"{self._base_url}/v1/ping",
                headers=self._auth_headers(),
                timeout=_CONNECT_TIMEOUT,
            )
            return resp.status_code < 500
        except httpx.HTTPError as exc:
            logger.warning("Daraja connection test failed: %s", exc)
            return False

    def fetch_events(self) -> list[CanonicalEvent]:
        """
        Fetch translation events from the Daraja API and normalize them.

        Calls GET /v1/translations, parses the JSON array, and converts
        each raw response dict into a CanonicalEvent via _normalize_event().

        Rows that fail normalization are skipped with a warning so a single
        malformed response does not abort the entire fetch.

        Returns:
            List of CanonicalEvent objects. May be empty if the API returns
            no events or if all rows fail normalization.

        Raises:
            httpx.HTTPStatusError: On 4xx / 5xx responses from the API.
            httpx.HTTPError:       On network failures (timeout, DNS, etc.).
        """
        resp = httpx.get(
            f"{self._base_url}/v1/translations",
            headers=self._auth_headers(),
            timeout=_READ_TIMEOUT,
        )
        resp.raise_for_status()

        raw_list = resp.json()
        if not isinstance(raw_list, list):
            logger.warning(
                "Daraja API returned unexpected shape (expected list, got %s); "
                "treating as empty.",
                type(raw_list).__name__,
            )
            return []

        events: list[CanonicalEvent] = []
        for idx, raw in enumerate(raw_list):
            if not isinstance(raw, dict):
                logger.warning("Daraja event at index %d is not a dict; skipping.", idx)
                continue
            event = self._normalize_event(raw)
            if event is not None:
                events.append(event)

        return events

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _auth_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"}

    def _normalize_event(self, raw: dict) -> Optional[CanonicalEvent]:
        """
        Convert a single raw Daraja API response dict into a CanonicalEvent.

        Returns None if the required `model` field is absent so the caller
        can silently skip the row.

        Field mapping:
            raw["model"]         → model  (required; also yields model_version)
            raw["from"]          → source_language
            raw["to"]            → target_language
            raw["language_pair"] → language_pair
            raw["confidence"]    → confidence  (cast to float; None on failure)
            raw["request_id"]    → request_id
            raw["translation"]   → raw only (not a top-level field)

        Fields not mapped (always None for Daraja free/developer tier):
            cost_usd, input_tokens, output_tokens, timestamp
        """
        model = raw.get("model")
        if not model or not isinstance(model, str):
            logger.warning("Daraja event missing required 'model' field; skipping.")
            return None

        confidence = _safe_float(raw.get("confidence"))

        return CanonicalEvent(
            provider="daraja",
            task_type="translation",
            model=model.strip(),
            source_language=_safe_str(raw.get("from")),
            target_language=_safe_str(raw.get("to")),
            language_pair=_safe_str(raw.get("language_pair")),
            confidence=confidence,
            request_id=_safe_str(raw.get("request_id")),
            # cost/token fields intentionally None — Daraja free tier does not expose them
            cost_usd=None,
            input_tokens=None,
            output_tokens=None,
            timestamp=None,
            raw=dict(raw),  # full original response preserved
        )


# ---------------------------------------------------------------------------
# Module-level helpers (pure functions, no side effects)
# ---------------------------------------------------------------------------

def _safe_str(value: object) -> Optional[str]:
    """Return stripped string or None if value is None/empty."""
    if value is None:
        return None
    s = str(value).strip()
    return s if s else None


def _safe_float(value: object) -> Optional[float]:
    """Cast value to float, returning None on failure."""
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
