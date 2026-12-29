"""The recorder: what it writes, where, and that nothing it does can cost a run."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

import pytest
from conftest import T0

from minion import config
from minion.clock import FrozenClock
from minion.events import Recorder
from minion.events.fakes import InMemoryEventSink
from minion.events.models import Tokens, Usage

Contract = Callable[[dict[str, Any]], None]

OK = Usage(
    is_error=False,
    duration_ms=4210,
    num_turns=1,
    tokens=Tokens(input=12, output=480),
    cost_usd=0.0123,
)
DEAD = Usage(is_error=True, error_kind="timeout")
OFFSET = re.compile(r"T\d\d:\d\d:\d\d(\.\d+)?[+-]\d\d:\d\d$")


def _recorder(sink: InMemoryEventSink, **environ: str) -> Recorder:
    return Recorder(sink, FrozenClock(T0), environ)


def _call(recorder: Recorder, agent: str = "generate", usage: Usage = OK, key: str = "") -> None:
    recorder.llm_call(agent, started_at=T0, elapsed_ms=7, usage=usage, attempt_key=key)


def test_a_run_leaves_its_two_states_one_object_each(
    memory: InMemoryEventSink, contract: Contract
) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    # Written at once: this is all a killed job leaves.
    assert list(memory.objects) == ["events/veille/2026-06-01/01JTESTRUN/000-run.json"]
    recorder.end_run("succeeded", ended_at=T0 + timedelta(seconds=98), counts={"sources": 7})

    assert sorted(memory.objects) == [
        "events/veille/2026-06-01/01JTESTRUN/000-run.json",
        "events/veille/2026-06-01/01JTESTRUN/001-run.json",
    ]
    for line in memory.objects.values():
        # One JSON line and its newline: the reader concatenates the objects it fetches.
        assert line.endswith("\n") and line.count("\n") == 1
    running, final = memory.events()
    contract(running)
    contract(final)
    assert running["status"] == "running" and running["ended_at"] is None
    assert final == {
        "v": 1,
        "type": "run",
        "run_id": "01JTESTRUN",
        "module": "veille",
        "zone": "perso",
        "job": "edition",
        "trigger": "manual",
        "where": "local",
        "started_at": "2026-06-01T06:00:00+02:00",
        "status": "succeeded",
        "ended_at": "2026-06-01T06:01:38+02:00",
        "duration_s": 98,
        "noop": False,
        "failure": None,
        "counts": {"sources": 7, "llm_calls": 0},
        "version": None,
    }


def test_in_the_cloud_the_run_is_cloud_runs_own_execution(
    memory: InMemoryEventSink, contract: Contract
) -> None:
    recorder = _recorder(
        memory, CLOUD_RUN_JOB="minion", CLOUD_RUN_EXECUTION="minion-x7k2p", MINION_VERSION="1a2b3c4"
    )
    recorder.start_run("digest", fallback_id="01JTESTRUN", started_at=T0)
    (running,) = memory.events()
    contract(running)
    assert (running["where"], running["trigger"], running["job"]) == ("cloud", "schedule", "digest")
    assert running["run_id"] == "minion-x7k2p" and running["version"] == "1a2b3c4"
    assert next(iter(memory.objects)).startswith("events/veille/2026-06-01/minion-x7k2p/")


@pytest.mark.parametrize(
    ("environ", "trigger", "run_id"),
    [
        ({"REGIE_TRIGGER": "catchup"}, "catchup", "01JTESTRUN"),
        ({"CLOUD_RUN_JOB": "minion", "REGIE_TRIGGER": "manual"}, "manual", "01JTESTRUN"),
        ({"REGIE_TRIGGER": "whenever"}, "manual", "01JTESTRUN"),  # not a trigger: the default
        ({"CLOUD_RUN_EXECUTION": "../elsewhere"}, "manual", "01JTESTRUN"),  # not an id
    ],
)
def test_trigger_override_and_identifiers_that_do_not_fit(
    memory: InMemoryEventSink,
    environ: dict[str, str],
    trigger: str,
    run_id: str,
    contract: Contract,
) -> None:
    _recorder(memory, **environ).start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    (running,) = memory.events()
    contract(running)
    assert (running["trigger"], running["run_id"]) == (trigger, run_id)


def test_the_day_is_the_one_the_run_started_on_in_paris(memory: InMemoryEventSink) -> None:
    recorder = _recorder(memory)
    late = datetime.fromisoformat("2026-06-01T22:30:00+00:00")  # already the 2nd in Paris
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=late)
    _call(recorder)
    recorder.end_run("succeeded", ended_at=late + timedelta(hours=3))
    assert {name.split("/")[2] for name in memory.objects} == {"2026-06-02"}


def test_a_failed_run_says_one_word(memory: InMemoryEventSink, contract: Contract) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    recorder.end_run("failed", ended_at=T0, failure_code="generate_failed")
    final = memory.events()[-1]
    contract(final)
    assert final["status"] == "failed" and final["failure"] == {"code": "generate_failed"}


@pytest.mark.parametrize("code", [None, "validation failed: the source said « … »"])
def test_an_event_that_would_break_the_contract_is_dropped(
    memory: InMemoryEventSink, code: str | None
) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    # No failure code, or a sentence for one: refused here rather than by the reader.
    recorder.end_run("failed", ended_at=T0, failure_code=code)
    assert len(memory.objects) == 1


def test_a_naive_time_is_dropped_not_written_without_its_offset(memory: InMemoryEventSink) -> None:
    _recorder(memory).start_run(
        "edition", fallback_id="01JTESTRUN", started_at=datetime(2026, 6, 1)
    )
    assert memory.objects == {}


def test_a_run_ends_once(memory: InMemoryEventSink) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    recorder.end_run("succeeded", ended_at=T0)
    recorder.end_run("failed", ended_at=T0, failure_code="crashed")
    assert [event["status"] for event in memory.events()] == ["running", "succeeded"]


def test_calls_are_numbered_in_their_run_and_counted(
    memory: InMemoryEventSink, contract: Contract
) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    _call(recorder, usage=DEAD)
    _call(recorder)
    _call(recorder, "fiches", key="first")
    _call(recorder, "fiches", key="second")
    _call(recorder, "fiches", key="first")
    recorder.end_run("succeeded", ended_at=T0)

    assert [name.rsplit("/", 1)[1] for name in sorted(memory.objects)] == [
        "000-run.json",
        "001-llm_call.json",
        "002-llm_call.json",
        "003-llm_call.json",
        "004-llm_call.json",
        "005-llm_call.json",
        "006-run.json",
    ]
    stored = memory.events()
    for event in stored:
        contract(event)
    calls = stored[1:-1]
    assert [(c["agent"], c["attempt"]) for c in calls] == [
        ("generate", 1),
        ("generate", 2),
        ("fiches", 1),
        ("fiches", 1),
        ("fiches", 2),
    ]
    assert {c["run_id"] for c in calls} == {"01JTESTRUN"}
    assert len({c["id"] for c in calls}) == 5
    assert all(OFFSET.search(c["ts"]) for c in calls)
    assert stored[-1]["counts"] == {"llm_calls": 5}
    # The key that tells one fiche from another never leaves the process.
    assert "first" not in "".join(memory.objects.values())


def test_a_call_that_died_before_any_envelope(
    memory: InMemoryEventSink, contract: Contract
) -> None:
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    _call(recorder, usage=DEAD)
    call = memory.events()[1]
    contract(call)
    assert call["is_error"] is True and call["error_kind"] == "timeout"
    assert call["tokens"] is None and call["cost_usd"] is None and call["num_turns"] is None
    assert call["duration_ms"] == 7  # measured here, since the call printed none
    assert call["model"] is None


def test_a_call_keeps_the_duration_it_printed(memory: InMemoryEventSink) -> None:
    recorder = _recorder(memory)
    _call(recorder)
    assert memory.events()[0]["duration_ms"] == 4210


def test_a_call_outside_any_run_has_no_run_id(
    memory: InMemoryEventSink, contract: Contract
) -> None:
    recorder = _recorder(memory)
    _call(recorder)
    _call(recorder)
    first, second = memory.events()
    contract(first)
    assert first["run_id"] is None and (first["attempt"], second["attempt"]) == (1, 2)
    names = sorted(memory.objects)
    assert re.fullmatch(r"events/veille/2026-06-01/x-[0-9A-Z]{26}/000-llm_call\.json", names[0])
    assert names[1].endswith("/001-llm_call.json")


def test_a_failing_sink_is_silent_and_soon_left_alone(
    memory: InMemoryEventSink, capsys: pytest.CaptureFixture[str]
) -> None:
    from minion.logging import configure_logging

    configure_logging()
    memory.fail = True
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    for _ in range(10):
        _call(recorder)
    # The run's own state and a few calls were tried, then the sink was left alone…
    assert memory.attempts == config.REGIE_EVENTS_MAX_FAILURES
    # …but the end of the run is still worth one try.
    recorder.end_run("succeeded", ended_at=T0)
    assert memory.attempts == config.REGIE_EVENTS_MAX_FAILURES + 1

    logs = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert {log["message"] for log in logs} == {"event not recorded", "event sink given up"}
    # What is logged is the kind of failure: not the event, not the error's own words.
    assert all("fake sink failure" not in json.dumps(log) for log in logs)
    assert {log.get("error") for log in logs} == {"RuntimeError", None}


def test_a_sink_that_recovers_is_used_again(memory: InMemoryEventSink) -> None:
    memory.fail = True
    recorder = _recorder(memory)
    recorder.start_run("edition", fallback_id="01JTESTRUN", started_at=T0)
    _call(recorder)
    memory.fail = False
    _call(recorder)
    _call(recorder)
    recorder.end_run("succeeded", ended_at=T0)
    assert [name.rsplit("/", 1)[1] for name in sorted(memory.objects)] == [
        "002-llm_call.json",
        "003-llm_call.json",
        "004-run.json",
    ]
