"""
Observability analysis routines for provider connector events.

Each routine takes list[CanonicalEvent] and returns list[ObservabilityFinding].
All routines use @requires_fields from capability_aware.py so they degrade
gracefully when a provider does not expose the required telemetry.

Routines in this package do NOT compute cost, savings, or token waste.
Those belong in src/detection/. Observability findings are a separate
concern rendered in a separate report (src/reports/observability_report.py).
"""
from src.analysis.observability.workload_concentration import workload_concentration
from src.analysis.observability.confidence_profiling import confidence_profiling
from src.analysis.observability.routing_analysis import routing_analysis

__all__ = ["workload_concentration", "confidence_profiling", "routing_analysis"]
