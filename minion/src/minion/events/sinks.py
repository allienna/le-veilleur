"""The `EventSink`s that need no cloud: nowhere, a directory, several at once."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from minion.events.ports import EventSink


class NullEventSink:
    """Nothing is configured: nothing is written."""

    def put(self, name: str, line: str) -> None:
        return None


class DirectoryEventSink:
    """The bucket's tree under a local directory: what a dry run is checked with."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def put(self, name: str, line: str) -> None:
        path = self._root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        # "x": like the bucket, an event is created once and never rewritten.
        with path.open("x", encoding="utf-8") as handle:
            handle.write(line)


class FanOutEventSink:
    """Every sink gets every event; one failing does not deprive the others."""

    def __init__(self, sinks: Sequence[EventSink]) -> None:
        self._sinks = tuple(sinks)

    def put(self, name: str, line: str) -> None:
        failure: Exception | None = None
        for sink in self._sinks:
            try:
                sink.put(name, line)
            except Exception as exc:
                failure = failure or exc
        if failure is not None:
            raise failure
