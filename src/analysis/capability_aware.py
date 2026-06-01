"""
Capability-aware decorator for analysis routines.

Providers expose different telemetry fields. An analysis routine that needs
cost_usd should not crash or produce nonsense when run against Daraja events
that have no cost data. This decorator guards each routine by checking
whether the required fields are present in at least one event before running.

Usage:

    from src.analysis.capability_aware import requires_fields

    @requires_fields("cost_usd", "model")
    def model_overkill_analysis(events: list[dict]) -> list:
        ...

    @requires_fields("language_pair", "confidence")
    def language_pair_profiling(events: list[dict]) -> list:
        ...

Behaviour:
    - If at least ONE event in the batch satisfies ALL required fields
      (non-None, non-empty string), the wrapped function runs normally.
    - If NO event satisfies all required fields, the routine is skipped,
      a warning is logged, and an empty list is returned.
    - Exceptions raised by the wrapped function are NOT caught — only the
      missing-field skip is handled here.

This module does NOT import from ingestion, detection, reporting, or connector
modules. It is a pure decorator utility with no pipeline dependencies.
"""
from __future__ import annotations

import functools
import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)


def requires_fields(*fields: str) -> Callable:
    """
    Decorator factory: guard an analysis routine against missing telemetry.

    Args:
        *fields: Field names that must be present (non-None, non-empty) in
                 at least one event for the routine to run.

    Returns:
        A decorator that wraps a function whose first positional argument is
        a list of event dicts (or objects with a .get() method or attributes).
    """
    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(events: list, *args: Any, **kwargs: Any) -> list:
            if not _any_event_has_fields(events, fields):
                logger.warning(
                    "Skipping %s: required field(s) %s absent from all %d event(s).",
                    fn.__name__,
                    fields,
                    len(events),
                )
                return []
            return fn(events, *args, **kwargs)
        return wrapper
    return decorator


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _any_event_has_fields(events: list, fields: tuple[str, ...]) -> bool:
    """Return True if at least one event satisfies all required fields."""
    for event in events:
        if _event_has_all_fields(event, fields):
            return True
    return False


def _event_has_all_fields(event: Any, fields: tuple[str, ...]) -> bool:
    """
    Return True if the event has all required fields with non-None, non-empty values.

    Supports both dict events (existing pipeline format) and Pydantic/dataclass
    objects (CanonicalEvent) via getattr fallback.
    """
    for field in fields:
        value = _get_field(event, field)
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False
    return True


def _get_field(event: Any, field: str) -> Any:
    """Extract a field value from a dict or an object with attributes."""
    if isinstance(event, dict):
        return event.get(field)
    return getattr(event, field, None)
