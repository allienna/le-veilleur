"""Events port — where the régie's events are left.

One object per event, written when the event happens and never rewritten: a job killed halfway
keeps its start and the calls it made.
"""

from __future__ import annotations

from typing import Protocol


class EventSinkError(RuntimeError):
    """An event could not be stored. Never fatal, never shown: the recorder logs its kind only."""


class EventSink(Protocol):
    """Stores events, one object each."""

    def put(self, name: str, line: str) -> None:
        """Create the object `name` holding `line`: one JSON document and its newline. An existing
        object is not replaced. May raise anything; `Recorder` is what keeps a failure here from
        reaching the run."""
        ...
