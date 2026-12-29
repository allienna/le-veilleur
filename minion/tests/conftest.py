"""Shared fixtures: a frozen clock, in-memory stores wired for the orchestrator, and what the
events tests need (a sink to look into, the régie's contract to check against)."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from minion import config, events
from minion.clock import FrozenClock
from minion.config import PARIS_TZ
from minion.events import recorder as recorder_module
from minion.events.fakes import InMemoryEventSink
from minion.events.sinks import NullEventSink
from minion.store.memory import InMemoryLockStore, InMemoryRunStore

T0 = datetime(2026, 6, 1, 6, 0, tzinfo=PARIS_TZ)

# Copies of the régie's contract: the two event schemas, and envelopes with what each must give.
# The contract lives outside this repo and cannot be imported; these are replaced, not edited.
REGIE = Path(__file__).parent / "fixtures" / "regie"

_EVENT_ENV_VARS = (
    config.REGIE_EVENTS_BUCKET_ENV_VAR,
    config.REGIE_EVENTS_DIR_ENV_VAR,
    config.REGIE_TRIGGER_ENV_VAR,
    config.CLOUD_RUN_JOB_ENV_VAR,
    config.CLOUD_RUN_EXECUTION_ENV_VAR,
    config.VERSION_ENV_VAR,
)


@pytest.fixture(autouse=True)
def _no_events_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test writes an event anywhere real, whatever the developer's shell exports: the
    variables that name a bucket or a directory are unset, and the process's recorder writes
    nowhere. It is put back after each test, since the CLI installs its own."""
    for name in _EVENT_ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(recorder_module, "_current", events.Recorder(NullEventSink()))


@pytest.fixture
def memory(contract: Callable[[dict[str, Any]], None]) -> Iterator[InMemoryEventSink]:
    """An in-memory sink. Whatever a test leaves in it is checked when the test ends: every event
    follows the contract and is one JSON line with its newline, whether or not the test looked."""
    stored = InMemoryEventSink()
    yield stored
    for name, line in stored.objects.items():
        assert line.endswith("\n") and line.count("\n") == 1, name
        contract(json.loads(line))


@pytest.fixture
def sink(memory: InMemoryEventSink, clock: FrozenClock) -> InMemoryEventSink:
    """`memory`, behind the process's recorder for the length of the test."""
    events.install(events.Recorder(memory, clock))
    return memory


@pytest.fixture(scope="session")
def contract() -> Callable[[dict[str, Any]], None]:
    """Checks one event against the contract's schema for its type; raises when it breaks it."""
    validators: dict[str, Draft202012Validator] = {}
    for kind in ("run", "llm_call"):
        schema = json.loads((REGIE / f"{kind}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validators[kind] = Draft202012Validator(schema)

    def check(event: dict[str, Any]) -> None:
        validators[event["type"]].validate(event)

    return check


@pytest.fixture(autouse=True)
def _podcast_disabled_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every e2e/pipeline test built before the `podcast` step existed asserts exact commit
    counts and clean `success` statuses; opting every test out by default keeps those
    assertions accurate without threading a podcast fake through each one. Tests that actually
    exercise the podcast step (test_podcast_step.py) override this explicitly."""
    monkeypatch.setenv(config.PODCAST_ENABLED_ENV_VAR, "false")


@pytest.fixture
def clock() -> FrozenClock:
    return FrozenClock(T0)


@pytest.fixture
def run_store() -> InMemoryRunStore:
    return InMemoryRunStore()


@pytest.fixture
def lock_store(clock: FrozenClock) -> InMemoryLockStore:
    return InMemoryLockStore(clock)
