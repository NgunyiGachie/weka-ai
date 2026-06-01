"""
Analysis utilities package.

Contains cross-cutting helpers for analysis routines, such as the
@requires_fields capability guard decorator (capability_aware.py).

This package does NOT contain detection logic — that lives in src/detection/.
It does NOT import from reporting or ingestion modules.
"""
from src.analysis.capability_aware import requires_fields

__all__ = ["requires_fields"]
