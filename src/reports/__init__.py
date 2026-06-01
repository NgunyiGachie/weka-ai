"""
Report generators for non-cost intelligence outputs.

This package is separate from src/reporting/ (which generates the cost
intelligence report). Reports here are observability-focused and contain
no dollar figures, savings estimates, or token counts.
"""
from src.reports.observability_report import write_observability_report

__all__ = ["write_observability_report"]
