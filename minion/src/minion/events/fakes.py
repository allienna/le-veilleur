"""Hermetic `EventSink` double."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


def _no_objects() -> dict[str, str]:
    return {}


@dataclass
class InMemoryEventSink:
    """Dict-backed sink. `fail=True` makes every write raise; `attempts` counts them all."""

    objects: dict[str, str] = field(default_factory=_no_objects)
    fail: bool = False
    attempts: int = 0

    def put(self, name: str, line: str) -> None:
        self.attempts += 1
        if self.fail:
            raise RuntimeError("fake sink failure")
        if name in self.objects:
            raise FileExistsError(name)
        self.objects[name] = line

    def events(self) -> list[dict[str, Any]]:
        """Every event stored, in the order of their names: the order a reader lists them in."""
        return [json.loads(self.objects[name]) for name in sorted(self.objects)]
