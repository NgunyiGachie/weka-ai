"""
Public exports for the schema package.

Exposes CanonicalEvent for import as `from src.schema import CanonicalEvent`.
Does NOT re-export the legacy EventStream / Finding stubs used by
src/routines/base.py — those are unrelated scaffolding.
"""
from src.schema.canonical_event import CanonicalEvent
from src.schema.observability_finding import ObservabilityFinding

__all__ = ["CanonicalEvent", "ObservabilityFinding"]
