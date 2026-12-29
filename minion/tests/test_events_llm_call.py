"""The `llm_call` events `run_claude` leaves: one per attempt, whatever its end, and nothing of
what was asked or answered. `subprocess.run` is scripted; no `claude` is ever started."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from conftest import REGIE

from minion import claude_cli, config, events, secrets
from minion.clock import FrozenClock
from minion.events.fakes import InMemoryEventSink
from minion.fiches.runner import ClaudeFicheGenerateRunner
from minion.generate.models import AssembledContext, ContextSource
from minion.generate.ports import GenerateTransportError
from minion.generate.runner import ClaudeGenerateRunner, run_command
from minion.ingest.models import ScrapedSource, SourceOutcome
from minion.logging import bind
from minion.podcast.script import ClaudeScriptWriter
from minion.publish.fakes import FakeContentRepository
from minion.publish.imagen import ClaudePromptRewriter
from minion.steps.base import StepContext
from minion.steps.generation import GenerateStep, GenerationFailedError

Contract = Callable[[dict[str, Any]], None]
Outcome = subprocess.CompletedProcess[str] | BaseException

ASKED = "WHAT-WAS-ASKED"
ANSWERED = "WHAT-WAS-ANSWERED"
CONTEXT = AssembledContext(
    sources=[ContextSource(url="https://s.example/1", title="One", markdown=ASKED)]
)
TIMEOUT = subprocess.TimeoutExpired(cmd="claude", timeout=1)


def _envelope(case: str, **changes: object) -> str:
    path = REGIE / "envelope" / f"{case}.envelope.json"
    return json.dumps({**json.loads(path.read_text(encoding="utf-8")), **changes})


def _done(stdout: str, returncode: int = 0, stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(["claude"], returncode, stdout=stdout, stderr=stderr)


SUCCESS = _done(_envelope("synthetic-success", result=ANSWERED))
AUTH_ERROR = _done(_envelope("real-auth-error"), returncode=1)


@pytest.fixture
def script(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Make `claude` end as scripted, one outcome per call (the last one repeats)."""
    monkeypatch.setattr(secrets, "require", lambda name: "token")

    def play(*outcomes: Outcome) -> None:
        left = list(outcomes)

        def fake_run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
            outcome = left.pop(0) if len(left) > 1 else left[0]
            if isinstance(outcome, BaseException):
                raise outcome
            return outcome

        monkeypatch.setattr(claude_cli.subprocess, "run", fake_run)

    return play


@pytest.fixture
def run_id(sink: InMemoryEventSink, clock: FrozenClock) -> str:
    """A run in progress, as the orchestrator opens one."""
    events.current().start_run("edition", fallback_id="01JTESTRUN", started_at=clock.now())
    return "01JTESTRUN"


def _calls(sink: InMemoryEventSink) -> list[dict[str, Any]]:
    return [event for event in sink.events() if event["type"] == "llm_call"]


def test_a_call_is_told_with_what_its_envelope_measured(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], contract: Contract
) -> None:
    script(SUCCESS)
    invocation = ClaudeGenerateRunner().invoke(CONTEXT, [])
    # The runner still reads its own cost from the same envelope.
    assert invocation.text == ANSWERED and invocation.cost_usd == 0.0123

    (call,) = _calls(sink)
    contract(call)
    expected = json.loads(
        (REGIE / "envelope" / "synthetic-success.expected.json").read_text(encoding="utf-8")
    )
    assert {name: call[name] for name in expected} == expected
    assert (call["agent"], call["attempt"], call["run_id"]) == ("generate", 1, run_id)
    assert (call["module"], call["zone"]) == ("veille", "perso")
    assert call["model"] is None  # no caller pins one: the CLI chooses
    assert call["ts"] == "2026-06-01T06:00:00+02:00"


def test_neither_the_prompt_nor_the_answer_is_in_the_event(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], tmp_path: Path
) -> None:
    script(SUCCESS, _done(ANSWERED, returncode=1, stderr=ANSWERED), TIMEOUT)
    for _ in range(3):
        try:
            claude_cli.run_claude(
                ASKED, {"text": ASKED}, cwd=tmp_path, timeout=timedelta(seconds=1), label="generate"
            )
        except subprocess.TimeoutExpired:
            pass
    written = "".join(sink.objects.values())
    assert len(_calls(sink)) == 3
    assert ASKED not in written and ANSWERED not in written
    assert set().union(*map(set, _calls(sink))) <= {
        "v",
        "type",
        "id",
        "run_id",
        "module",
        "zone",
        "agent",
        "model",
        "ts",
        "duration_ms",
        "attempt",
        "is_error",
        "error_kind",
        "num_turns",
        "tokens",
        "cost_usd",
        "by_model",
    }


def test_every_attempt_is_told_failed_ones_included(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], contract: Contract
) -> None:
    script(TIMEOUT, FileNotFoundError("no claude"), AUTH_ERROR, _done("", returncode=137), SUCCESS)
    runner = ClaudeGenerateRunner()
    for _ in range(4):
        with pytest.raises(GenerateTransportError):  # each failure still reaches its caller
            runner.invoke(CONTEXT, [])
    runner.invoke(CONTEXT, [])

    calls = _calls(sink)
    for call in calls:
        contract(call)
    assert [c["attempt"] for c in calls] == [1, 2, 3, 4, 5]
    assert [c["is_error"] for c in calls] == [True, True, True, True, False]
    assert [c["error_kind"] for c in calls] == ["timeout", "other", "auth", "other", None]
    # Died before any envelope: nothing was measured, and nothing is made up.
    for dead in (calls[0], calls[1], calls[3]):
        assert dead["tokens"] is None and dead["cost_usd"] is None and dead["num_turns"] is None
        assert isinstance(dead["duration_ms"], int)
    # An error envelope measured a call that cost nothing.
    assert calls[2]["cost_usd"] == 0 and calls[2]["tokens"]["output"] == 0
    assert calls[2]["duration_ms"] == 29


def test_the_steps_own_retries_are_attempts(
    sink: InMemoryEventSink, clock: FrozenClock, script: Callable[..., None], contract: Contract
) -> None:
    """Through the real loops of `generate`: a transport retry, then a validation retry."""
    script(TIMEOUT, _done(_envelope("synthetic-success", result="not an article")))
    events.current().start_run("edition", fallback_id="01JTESTRUN", started_at=clock.now())
    step = GenerateStep(
        runner=ClaudeGenerateRunner(), content_repo=FakeContentRepository(), sleep=lambda _: None
    )
    ctx = StepContext("01JTESTRUN", "2026-06-01", clock, bind("01JTESTRUN"), {"context": CONTEXT})
    with pytest.raises(GenerationFailedError):
        step.run(ctx)
    events.current().end_run("failed", ended_at=clock.now(), failure_code="generate_failed")

    stored = sink.events()
    for event in stored:
        contract(event)
    assert [(e["type"], e.get("attempt"), e.get("is_error")) for e in stored] == [
        ("run", None, None),
        ("llm_call", 1, True),  # timed out
        ("llm_call", 2, False),  # answered, but not an article
        ("llm_call", 3, False),  # asked again with the errors fed back
        ("run", None, None),
    ]
    assert stored[-1]["counts"]["llm_calls"] == 3


def test_text_output_is_told_with_what_can_be_measured(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], contract: Contract
) -> None:
    script(_done(f"{ANSWERED}\n"), _done("", returncode=1))
    rewriter = ClaudePromptRewriter()
    assert rewriter.soften("a prompt", "blocked") == ANSWERED
    assert rewriter.soften("a prompt", "blocked") == "a prompt"  # the existing fallback

    first, second = _calls(sink)
    contract(first)
    contract(second)
    assert first["agent"] == second["agent"] == "imagen"
    # Plain text that came back is not an error for want of an envelope.
    assert (first["is_error"], first["error_kind"]) == (False, None)
    assert (second["is_error"], second["error_kind"]) == (True, "other")
    for call in (first, second):
        assert call["tokens"] is None and call["cost_usd"] is None
        assert isinstance(call["duration_ms"], int)
    assert ANSWERED not in "".join(sink.objects.values())


def test_a_json_envelope_is_not_read_when_text_was_asked(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], tmp_path: Path
) -> None:
    # A rewritten prompt that happens to look like an envelope is the model's text, not a measure.
    script(SUCCESS)
    claude_cli.run_claude(
        "do", {}, cwd=tmp_path, timeout=timedelta(seconds=1), label="imagen", output_format="text"
    )
    (call,) = _calls(sink)
    assert call["cost_usd"] is None and call["tokens"] is None


def test_each_caller_has_its_label(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], tmp_path: Path
) -> None:
    turns = json.dumps([{"speaker": "A", "text": "Bonjour.", "sources": [0]}])
    script(_done(_envelope("synthetic-success", result=turns)))
    source = ScrapedSource(url="https://s.example/1", outcome=SourceOutcome.ok, markdown="m")

    ClaudeGenerateRunner().invoke(CONTEXT, [])
    run_command("/digest", {}, config.DIGEST_TIMEOUT, cwd=tmp_path)
    ClaudeFicheGenerateRunner().invoke(CONTEXT.sources[0])
    ClaudeScriptWriter().write_script([source], target_words=10)
    ClaudePromptRewriter().soften("a prompt", "blocked")

    assert [call["agent"] for call in _calls(sink)] == [
        "generate",
        "digest",
        "fiches",
        "podcast_script",
        "imagen",
    ]


def test_fiches_in_parallel_are_each_a_first_attempt(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], contract: Contract
) -> None:
    """The fiches run in a pool: every worker's call must land in the run, under its own number,
    and a source's retry is that source's second attempt."""
    script(_done(_envelope("synthetic-success", result="{}")))
    sources = [
        ContextSource(url=f"https://s.example/{i}", title=f"Source {i}", markdown="m")
        for i in range(6)
    ]
    runner = ClaudeFicheGenerateRunner()
    with ThreadPoolExecutor(max_workers=config.FICHE_MAX_CONCURRENCY) as pool:
        list(pool.map(runner.invoke, sources))
    runner.invoke(sources[0], feedback=["too long"])

    calls = _calls(sink)
    for call in calls:
        contract(call)
    assert [c["attempt"] for c in calls] == [1, 1, 1, 1, 1, 1, 2]
    assert {c["run_id"] for c in calls} == {run_id}
    assert sorted(name.rsplit("/", 1)[1] for name in sink.objects) == [
        "000-run.json",
        *(f"{n:03d}-llm_call.json" for n in range(1, 8)),
    ]
    assert "s.example" not in "".join(sink.objects.values())


def test_a_call_outside_any_run_is_still_told(
    sink: InMemoryEventSink, script: Callable[..., None], tmp_path: Path, contract: Contract
) -> None:
    script(SUCCESS)
    claude_cli.run_claude("do", {}, cwd=tmp_path, timeout=timedelta(seconds=1), label="smoke")
    (call,) = _calls(sink)
    contract(call)
    assert call["run_id"] is None and call["agent"] == "smoke"


@pytest.mark.parametrize("outcome", [SUCCESS, AUTH_ERROR, TIMEOUT])
def test_a_failing_sink_changes_nothing_to_the_call(
    sink: InMemoryEventSink, run_id: str, script: Callable[..., None], tmp_path: Path, outcome: Any
) -> None:
    sink.fail = True
    script(outcome)

    def call() -> subprocess.CompletedProcess[str]:
        return claude_cli.run_claude(
            "do", {}, cwd=tmp_path, timeout=timedelta(seconds=1), label="generate"
        )

    if isinstance(outcome, BaseException):
        with pytest.raises(subprocess.TimeoutExpired):
            call()
    else:
        assert call() is outcome
    # The call was offered to the sink, refused, and the caller saw nothing of it.
    assert sink.attempts == 2
    assert sink.objects.keys() == {"events/veille/2026-06-01/01JTESTRUN/000-run.json"}


def test_a_recorder_that_breaks_changes_nothing_either(
    monkeypatch: pytest.MonkeyPatch, script: Callable[..., None], tmp_path: Path
) -> None:
    def broken(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("a bug in the recorder")

    monkeypatch.setattr(events.Recorder, "llm_call", broken)
    script(SUCCESS)
    done = claude_cli.run_claude(
        "do", {}, cwd=tmp_path, timeout=timedelta(seconds=1), label="generate"
    )
    assert done is SUCCESS


def test_without_a_sink_configured_nothing_is_written(
    script: Callable[..., None], tmp_path: Path
) -> None:
    # The default: no variable set, the recorder in place writes nowhere.
    script(SUCCESS)
    done = claude_cli.run_claude(
        "do", {}, cwd=tmp_path, timeout=timedelta(seconds=1), label="generate"
    )
    assert done is SUCCESS and list(tmp_path.iterdir()) == []
