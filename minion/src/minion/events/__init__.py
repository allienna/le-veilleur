"""Events for the régie: one state per run, one event per call to a model.

A reader outside this repo watches several jobs and needs the same few facts from each: it
started, it ended this way, each call cost that much. The shapes are a contract kept elsewhere
(`models.py`); the events are written as they happen (`recorder.py`), one object each, so that a
killed job still leaves its start and the calls it made.

They hold metadata only: never a prompt, an answer, a mail or an error message. And they are never
worth a run: whatever fails here is logged and forgotten.
"""

from minion.events.recorder import Recorder, current, install

__all__ = ["Recorder", "current", "install"]
