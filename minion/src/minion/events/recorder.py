"""The recorder: turns what happens in a pass into events, and never lets one cost the pass.

There is one per process, reached with `current()`. It is not passed around like the other
adapters because the two places that speak to it are far apart: the orchestrator opens and closes
the run, and `claude_cli.run_claude`, several layers below and sometimes in a worker thread (the
fiches run in a pool), reports each call into that same run. Hence a plain module global under a
lock, not a `ContextVar`, which a pool's threads would not see. Until `cli.py` installs one that
writes somewhere, the recorder in place writes nowhere.

Every public method swallows whatever goes wrong and logs its kind only, never the event and never
the exception's message: a bucket's error can quote what was sent to it.
"""

from __future__ import annotations

import logging
import os
import re
import threading
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import cast, get_args

from ulid import ULID

from minion import config
from minion.clock import Clock, SystemClock
from minion.events.models import (
    ID_PATTERN,
    Failure,
    FinalState,
    LlmCallEvent,
    RunEvent,
    Trigger,
    Usage,
    Where,
)
from minion.events.ports import EventSink
from minion.events.sinks import NullEventSink
from minion.logging import LOGGER_NAME

_log = logging.getLogger(LOGGER_NAME)
_ID = re.compile(ID_PATTERN)
_TRIGGERS: frozenset[str] = frozenset(get_args(Trigger))
# What the final state of a run repeats from its opening one.
_IDENTITY: set[str] = {
    "run_id",
    "module",
    "zone",
    "job",
    "trigger",
    "where",
    "started_at",
    "version",
}


def _no_attempts() -> dict[tuple[str, str], int]:
    return {}


@dataclass
class _Stream:
    """The events of one pass: where they go, and how many there are so far."""

    directory: str
    run: RunEvent | None  # the opening state; None for calls made outside any run
    written: int = 0
    calls: int = 0
    attempts: dict[tuple[str, str], int] = field(default_factory=_no_attempts)


def _directory(started_at: datetime, stream_id: str) -> str:
    """Fixed when the pass starts: a run that crosses midnight stays in one place."""
    day = started_at.astimezone(config.PARIS_TZ).date().isoformat()
    return f"{config.REGIE_EVENTS_PREFIX}/{day}/{stream_id}"


class Recorder:
    """Writes the `run` and `llm_call` events of this process to an `EventSink`."""

    def __init__(
        self,
        sink: EventSink,
        clock: Clock | None = None,
        environ: Mapping[str, str] | None = None,
    ) -> None:
        self._sink = sink
        self._clock = clock or SystemClock()
        self._environ = os.environ if environ is None else environ
        self._lock = threading.Lock()
        self._run: _Stream | None = None
        self._outside: _Stream | None = None
        self._failures = 0  # in a row

    def now(self) -> datetime:
        """The instant a call starts, for whoever has no clock of its own."""
        return self._clock.now()

    def start_run(self, job: str, *, fallback_id: str, started_at: datetime) -> None:
        """Open a run and write its `running` state at once. `fallback_id` names the run where
        Cloud Run does not (a laptop): the orchestrator's own id, so logs and events agree."""
        try:
            env = self._environ
            execution = env.get(config.CLOUD_RUN_EXECUTION_ENV_VAR, "")
            where: Where = "cloud" if config.CLOUD_RUN_JOB_ENV_VAR in env else "local"
            asked = env.get(config.REGIE_TRIGGER_ENV_VAR, "")
            default: Trigger = "schedule" if where == "cloud" else "manual"
            opening = RunEvent(
                run_id=execution if _ID.fullmatch(execution) else fallback_id,
                module=config.REGIE_MODULE,
                zone=config.REGIE_ZONE,
                job=job,
                trigger=cast("Trigger", asked) if asked in _TRIGGERS else default,
                where=where,
                started_at=started_at,
                status="running",
                version=env.get(config.VERSION_ENV_VAR, "")[:64] or None,
            )
            stream = _Stream(directory=_directory(started_at, opening.run_id), run=opening)
            with self._lock:
                self._run = stream
            self._write(stream, opening, always=True)
        except Exception as exc:
            self._lost("run", exc)

    def end_run(
        self,
        status: FinalState,
        *,
        ended_at: datetime,
        failure_code: str | None = None,
        noop: bool = False,
        counts: Mapping[str, int] | None = None,
    ) -> None:
        """Write the final state of the open run and close it. Without an open run this does
        nothing, so a run is never given a second ending."""
        try:
            with self._lock:
                stream, self._run = self._run, None
            if stream is None or stream.run is None:
                return
            opening = stream.run
            final = RunEvent(
                **opening.model_dump(include=_IDENTITY),
                status=status,
                ended_at=ended_at,
                duration_s=max(0, int((ended_at - opening.started_at).total_seconds())),
                noop=noop,
                failure=None if failure_code is None else Failure(code=failure_code),
                counts={**(counts or {}), "llm_calls": stream.calls},
            )
            self._write(stream, final, always=True)
        except Exception as exc:
            self._lost("run", exc)

    def llm_call(
        self,
        agent: str,
        *,
        started_at: datetime,
        elapsed_ms: int,
        usage: Usage,
        model: str | None = None,
        attempt_key: str = "",
    ) -> None:
        """Write one attempt of a call to a model. `attempt` counts the attempts of the same
        `(agent, attempt_key)` in this run: the key tells apart calls that share a label (one
        fiche per source) and is only ever a key in memory. `elapsed_ms` is used when the call
        printed no duration of its own."""
        try:
            with self._lock:
                stream = self._run or self._outside_any_run(started_at)
                key = (agent, attempt_key)
                attempt = stream.attempts[key] = stream.attempts.get(key, 0) + 1
                stream.calls += 1
            event = LlmCallEvent(
                id=f"c-{ULID()}",
                run_id=None if stream.run is None else stream.run.run_id,
                module=config.REGIE_MODULE,
                zone=config.REGIE_ZONE,
                agent=agent,
                model=model,
                ts=started_at,
                attempt=attempt,
                **usage.model_dump(exclude={"duration_ms"}),
                duration_ms=elapsed_ms if usage.duration_ms is None else usage.duration_ms,
            )
            self._write(stream, event)
        except Exception as exc:
            self._lost("llm_call", exc)

    def _outside_any_run(self, started_at: datetime) -> _Stream:
        """Where calls made outside a run go (a smoke test, a script): a directory of their own."""
        if self._outside is None:
            self._outside = _Stream(directory=_directory(started_at, f"x-{ULID()}"), run=None)
        return self._outside

    def _write(
        self, stream: _Stream, event: RunEvent | LlmCallEvent, *, always: bool = False
    ) -> None:
        with self._lock:
            if self._failures >= config.REGIE_EVENTS_MAX_FAILURES and not always:
                return  # the sink is taken for dead; only a run's own states are still tried
            number = stream.written
            stream.written += 1
        try:
            self._sink.put(
                f"{stream.directory}/{number:03d}-{event.type}.json", event.model_dump_json() + "\n"
            )
        except Exception as exc:
            with self._lock:
                self._failures += 1
                given_up = self._failures == config.REGIE_EVENTS_MAX_FAILURES
            self._lost(event.type, exc)
            if given_up:
                self._warn("event sink given up", failures=config.REGIE_EVENTS_MAX_FAILURES)
        else:
            with self._lock:
                self._failures = 0

    def _lost(self, kind: str, exc: Exception) -> None:
        self._warn("event not recorded", event=kind, error=type(exc).__name__)

    def _warn(self, message: str, **extra: object) -> None:
        try:
            _log.warning(message, extra=extra)
        except Exception:  # pragma: no cover - a logging failure must not surface either
            pass


_current = Recorder(NullEventSink())


def current() -> Recorder:
    """The process's recorder."""
    return _current


def install(recorder: Recorder) -> None:
    """Make `recorder` the process's own. `cli.py` does it once, before the run starts."""
    global _current
    _current = recorder
