"""The `run` events of a daily run: the start is told at the start, the end at the end, and
neither can change what the run does."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

import pytest

from minion import events
from minion.clock import FrozenClock
from minion.events.fakes import InMemoryEventSink
from minion.fiches.fakes import FakeFicheGenerateRunner
from minion.generate.fakes import FakeGenerateRunner
from minion.ingest.fakes import FakeGmailClient, FakeScraperClient
from minion.ingest.models import Newsletter, ScrapedSource, SourceOutcome, SourceSet
from minion.intake.fakes import FakeIntakeArchive
from minion.knowledge.fakes import FakeKnowledgeBase
from minion.models import Lock, Run, RunStatus, StepName
from minion.orchestrator import run_pipeline
from minion.podcast.fakes import FakeAudioStorage, FakeAudioSynthesizer, FakeScriptWriter
from minion.publish.fakes import FakeContentRepository, FakeImageGenerator, FakePromptRewriter
from minion.steps import StepContext, StepResult, build_pipeline
from minion.store.memory import InMemoryLockStore, InMemoryRunStore

Contract = Callable[[dict[str, Any]], None]

DATE = "2026-06-01"
SECRET = "the source said something nobody else may read"


@dataclass
class Tick:
    """A step that takes a minute and may return a result of its own."""

    clock: FrozenClock
    name: StepName = StepName.gmail
    result: StepResult | None = None

    def run(self, ctx: StepContext) -> StepResult:
        self.clock.advance(timedelta(minutes=1))
        return self.result or StepResult()


@dataclass
class Raises:
    """A step that looks at what the régie already knows, then dies."""

    sink: InMemoryEventSink
    error: BaseException
    name: StepName = StepName.generate
    seen: list[dict[str, Any]] | None = None

    def run(self, ctx: StepContext) -> StepResult:
        self.seen = self.sink.events()
        raise self.error


def _run(steps: tuple[Any, ...], clock: FrozenClock) -> Run:
    return run_pipeline(
        DATE,
        run_store=InMemoryRunStore(),
        lock_store=InMemoryLockStore(clock),
        clock=clock,
        steps=steps,
    )


def test_a_run_tells_its_start_and_its_end(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    sources = SourceSet(
        sources=[
            ScrapedSource(url="https://a.example", outcome=SourceOutcome.ok, markdown="m"),
            ScrapedSource(url="https://b.example", outcome=SourceOutcome.failed),
        ]
    )
    final = _run(
        (
            Tick(clock, result=StepResult(payload={"sources": sources})),
            Tick(clock, name=StepName.github),
        ),
        clock,
    )

    running, ended = sink.events()
    contract(running)
    contract(ended)
    assert running["status"] == "running" and ended["status"] == "succeeded"
    # Locally the run is named by the orchestrator's own id: logs and events agree.
    assert running["run_id"] == ended["run_id"] == final.run_id
    assert (ended["module"], ended["zone"], ended["job"]) == ("veille", "perso", "edition")
    assert (ended["where"], ended["trigger"]) == ("local", "manual")
    assert ended["started_at"] == running["started_at"] == "2026-06-01T06:00:00+02:00"
    assert ended["ended_at"] == "2026-06-01T06:02:00+02:00" and ended["duration_s"] == 120
    assert ended["noop"] is False and ended["failure"] is None
    assert ended["counts"] == {
        "steps": 2,
        "articles": 1,
        "episodes": 0,
        "warnings": 0,
        "sources": 2,
        "sources_ok": 1,
        "llm_calls": 0,
    }
    assert "summary" not in ended


def test_the_start_is_already_told_when_a_step_fails(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    step = Raises(sink, RuntimeError(SECRET))
    final = _run((Tick(clock), step), clock)

    assert final.status is RunStatus.failure and SECRET in (final.error or "")
    # What the step saw before dying: the run's `running` state, already stored.
    assert step.seen is not None and [e["status"] for e in step.seen] == ["running"]
    _, ended = sink.events()
    contract(ended)
    assert ended["status"] == "failed" and ended["failure"] == {"code": "generate_failed"}
    assert ended["counts"]["steps"] == 1 and ended["counts"]["articles"] == 0
    # The exception's words are for the logs and the author's mail, never for an event.
    assert SECRET not in "".join(sink.objects.values())


def test_a_killed_run_leaves_its_start(sink: InMemoryEventSink, clock: FrozenClock) -> None:
    # Nothing runs after a SIGKILL: what the sink holds while a step runs is all there would be.
    step = Raises(sink, KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        _run((step,), clock)
    assert step.seen is not None and [e["status"] for e in step.seen] == ["running"]
    # An interrupt that Python does see is told as a crash, in one word.
    assert sink.events()[-1]["failure"] == {"code": "crashed"}


def test_a_crash_outside_any_step_is_a_failed_run(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    class BrokenStore(InMemoryRunStore):
        def finalize_run(self, *args: Any, **kwargs: Any) -> None:
            raise RuntimeError(SECRET)

    with pytest.raises(RuntimeError):
        run_pipeline(
            DATE,
            run_store=BrokenStore(),
            lock_store=InMemoryLockStore(clock),
            clock=clock,
            steps=(Tick(clock),),
        )
    running, ended = sink.events()
    contract(ended)
    assert running["status"] == "running"
    assert ended["status"] == "failed" and ended["failure"] == {"code": "crashed"}
    assert SECRET not in "".join(sink.objects.values())


def test_a_skipped_run_is_a_noop(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    skip = StepResult(terminal_status=RunStatus.skipped, reason="no_sources")
    final = _run((Tick(clock, name=StepName.validate_input, result=skip),), clock)
    assert final.status is RunStatus.skipped
    ended = sink.events()[-1]
    contract(ended)
    assert (ended["status"], ended["noop"], ended["failure"]) == ("skipped", True, None)


def test_a_run_with_warnings_succeeded(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    final = _run((Tick(clock, result=StepResult(warning="imagen_unavailable")),), clock)
    assert final.status is RunStatus.success_with_warnings
    ended = sink.events()[-1]
    contract(ended)
    assert ended["status"] == "succeeded" and ended["counts"]["warnings"] == 1


def test_a_run_refused_by_the_lock_tells_nothing(
    sink: InMemoryEventSink, clock: FrozenClock
) -> None:
    lock_store = InMemoryLockStore(clock)
    assert lock_store.acquire(Lock(run_id="live", date=DATE, started_at=clock.now()))
    final = run_pipeline(DATE, run_store=InMemoryRunStore(), lock_store=lock_store, clock=clock)
    assert final.status is RunStatus.aborted
    assert sink.objects == {}  # it never started; the live run's events are not its to write


@pytest.mark.parametrize("error", [None, RuntimeError("boom")])
def test_a_failing_sink_changes_nothing_to_the_run(
    sink: InMemoryEventSink, clock: FrozenClock, error: Exception | None
) -> None:
    def outcome() -> Run:
        steps = (Tick(clock),) if error is None else (Tick(clock), Raises(sink, error))
        return _run(steps, clock)

    told = outcome()
    sink.fail = True
    untold = outcome()

    assert sink.attempts == 4  # two that were stored, two that were refused
    assert len(sink.objects) == 2
    # Same outcome, same steps, same error: only the run id and the clock moved.
    assert untold.status is told.status and untold.error == told.error
    assert [(s.name, s.status) for s in untold.steps] == [(s.name, s.status) for s in told.steps]


def test_the_stub_pipeline_goes_through_every_step(
    sink: InMemoryEventSink, clock: FrozenClock, contract: Contract
) -> None:
    run_pipeline(
        DATE, run_store=InMemoryRunStore(), lock_store=InMemoryLockStore(clock), clock=clock
    )
    ended = sink.events()[-1]
    contract(ended)
    assert ended["counts"]["steps"] == 11 and ended["duration_s"] == 0


def _edition(clock: FrozenClock) -> tuple[Run, list[tuple[list[tuple[str, bytes]], str]]]:
    """A whole edition, every boundary a double. Returns the run and what it committed."""
    repo = FakeContentRepository()
    article = {
        "theme": "Data",
        "frontmatter": {"title": "Daily AI Watch", "date": DATE, "themes": ["Data", "IA"]},
        "body": "a clean synthesis body",
        "linkedin": "a post",
        "image_prompt": "a watchful owl",
    }
    urls = [f"https://x.example/{i}" for i in range(6)]
    mail = Newsletter(
        sender="a@x.example", subject="s", received_at=clock.now(), candidate_urls=urls
    )
    steps = build_pipeline(
        FakeGmailClient([mail, mail.model_copy(update={"sender": "b@x.example"})]),
        FakeScraperClient(),
        FakeGenerateRunner(outputs=[json.dumps(article)]),
        FakeImageGenerator(outcomes=[b"HEROIMG"]),
        FakePromptRewriter(),
        repo,
        FakeFicheGenerateRunner(),
        FakeScriptWriter(),
        FakeAudioSynthesizer(),
        FakeAudioStorage(),
        FakeIntakeArchive(),
        FakeKnowledgeBase(),
    )
    return _run(steps, clock), [(call.files, call.message) for call in repo.calls]


def test_a_whole_edition_publishes_the_same_whatever_the_sink_does(
    clock: FrozenClock, contract: Contract
) -> None:
    """The point of it all: watching the run never changes what it publishes."""
    unwatched, published = _edition(clock)  # no sink configured: the default
    assert unwatched.status is RunStatus.success and len(published) == 1

    memory = InMemoryEventSink()
    events.install(events.Recorder(memory, clock))
    watched, same = _edition(clock)
    memory.fail = True
    blind, same_again = _edition(clock)

    assert same == published and same_again == published
    assert watched.status is blind.status is RunStatus.success

    running, ended = memory.events()
    contract(running)
    contract(ended)
    assert ended["status"] == "succeeded" and ended["job"] == "edition"
    assert ended["counts"] == {
        "steps": 11,
        "articles": 1,
        "episodes": 0,
        "warnings": 0,
        "sources": 6,
        "sources_ok": 6,
        "llm_calls": 0,  # every model call is a double here
    }
    # Nothing of the edition itself is in what the régie is told.
    told = "".join(memory.objects.values())
    assert "Daily AI Watch" not in told and "x.example" not in told
