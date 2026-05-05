from __future__ import annotations

from abc import ABC, abstractmethod

from src.schema import EventStream, Finding


class WasteRoutine(ABC):
    name: str = ""

    @abstractmethod
    def run(self, stream: EventStream) -> list[Finding]:
        """Analyse the event stream and return zero or more findings."""
