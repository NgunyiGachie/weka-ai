"""
Ingestion layer — load usage logs from disk.

This module reads CSV or JSON usage log files and returns a list of
normalized event dicts. It is responsible only for reading and normalizing;
no waste detection, savings calculation, or report writing happens here.

Public interface:
    load_usage_logs(path) -> List[dict]
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import List, Optional


# ---------------------------------------------------------------------------
# Required fields for a valid event
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = {
    "model",
    "input_tokens",
    "output_tokens",
    "cost_usd",
    "feature_tag",
    "task_type",
}

# Numeric fields that must be coerced from raw strings
_INT_FIELDS = {"input_tokens", "output_tokens"}
_FLOAT_FIELDS = {"cost_usd"}


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def load_usage_logs(path: str) -> List[dict]:
    """
    Load usage events from a CSV or JSON file.

    Skips malformed or incomplete rows silently — a single bad row does not
    abort the entire load. FileNotFoundError is allowed to propagate so the
    caller (main.py) can handle it with a clean error message.

    Args:
        path: Path to a .csv or .json usage log file.

    Returns:
        List of normalized event dicts. May be empty if the file is valid
        but contains no usable rows.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError:        If the file extension is not .csv or .json,
                           or if a .json file is not valid JSON.
    """
    suffix = Path(path).suffix.lower()

    if suffix == ".csv":
        return _load_csv(path)
    if suffix == ".json":
        return _load_json(path)

    raise ValueError(
        f"Unsupported file format '{suffix}'. Expected .csv or .json."
    )


# ---------------------------------------------------------------------------
# Private loaders
# ---------------------------------------------------------------------------

def _load_csv(path: str) -> List[dict]:
    events: List[dict] = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for raw_row in reader:
            # Normalize keys before passing to _normalize_event
            row = {k.strip().lower(): v for k, v in raw_row.items()}
            event = _normalize_event(row)
            if event is not None:
                events.append(event)
    return events


def _load_json(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in '{path}': {exc}") from exc

    if not isinstance(data, list):
        raise ValueError(
            f"Expected a JSON array at the top level of '{path}', got {type(data).__name__}."
        )

    events: List[dict] = []
    for raw in data:
        if not isinstance(raw, dict):
            continue
        row = {k.strip().lower(): v for k, v in raw.items()}
        event = _normalize_event(row)
        if event is not None:
            events.append(event)
    return events


# ---------------------------------------------------------------------------
# Normalization and validation
# ---------------------------------------------------------------------------

def _normalize_event(event: dict) -> Optional[dict]:
    """
    Normalize and validate a single raw event dict.

    - Strips whitespace from string values.
    - Coerces input_tokens, output_tokens to int and cost_usd to float.
    - Returns None if any required field is missing or cannot be coerced,
      so the caller can silently skip the row.
    """
    normalized: dict = {}

    for key, value in event.items():
        if isinstance(value, str):
            value = value.strip()

        if key in _INT_FIELDS:
            try:
                value = int(value)
            except (ValueError, TypeError):
                return None

        if key in _FLOAT_FIELDS:
            try:
                value = float(value)
            except (ValueError, TypeError):
                return None

        normalized[key] = value

    # Reject rows missing any required field
    if not REQUIRED_FIELDS.issubset(normalized.keys()):
        return None

    # Reject rows with empty required values
    for field in REQUIRED_FIELDS:
        if normalized.get(field) in ("", None):
            return None

    return normalized
