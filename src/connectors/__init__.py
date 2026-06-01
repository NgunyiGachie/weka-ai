"""
Provider connector package.

Each connector implements BaseConnector and normalizes provider-specific
API responses into CanonicalEvent objects. Connectors are intentionally
isolated from the detection/reporting pipeline — they only produce events.

Available connectors:
    DarajaConnector — Daraja AI translation API (src/connectors/daraja_connector.py)
"""
from src.connectors.base import BaseConnector
from src.connectors.daraja_connector import DarajaConnector

__all__ = ["BaseConnector", "DarajaConnector"]
