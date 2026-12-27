"""CLI tests — date validation exit codes and an end-to-end wired stub run."""

from __future__ import annotations

import pytest
from click.testing import CliRunner

from minion import cli as cli_mod
from minion.cli import cli
from minion.clock import Clock, SystemClock
from minion.fiches.fakes import FakeFicheGenerateRunner
from minion.fiches.ports import FicheGenerateRunner
from minion.generate.fakes import FakeGenerateRunner
from minion.generate.models import ArticleFrontmatter, GeneratedArticle
from minion.generate.ports import GenerateRunner
from minion.ingest.fakes import FakeGmailClient, FakeScraperClient
from minion.ingest.ports import GmailClient, ScraperClient
from minion.intake.fakes import FakeIntakeArchive
from minion.intake.ports import IntakeArchive
from minion.knowledge.fakes import FakeKnowledgeBase
from minion.knowledge.ports import KnowledgeBase
from minion.models import Run, RunStatus, RunStep, StepName
from minion.notify.fakes import FakeNotifier
from minion.notify.ports import Notifier
from minion.podcast.fakes import FakeAudioStorage, FakeAudioSynthesizer, FakeScriptWriter
from minion.podcast.ports import AudioStorage, AudioSynthesizer, ScriptWriter
from minion.publish.fakes import (
    FakeContentRepository,
    FakeImageGenerator,
    FakePromptRewriter,
)
from minion.publish.ports import ContentRepository, ImageGenerator, PromptRewriter
from minion.store.memory import InMemoryLockStore, InMemoryRunStore


def test_calendar_invalid_date_exits_nonzero() -> None:
    result = CliRunner().invoke(cli, ["run", "--date", "2026-13-40"])
    assert result.exit_code != 0
    assert "not a real date" in result.output


def test_malformed_date_exits_nonzero() -> None:
    result = CliRunner().invoke(cli, ["run", "--date", "nope"])
    assert result.exit_code != 0
    assert "YYYY-MM-DD" in result.output


def test_non_padded_date_rejected() -> None:
    result = CliRunner().invoke(cli, ["run", "--date", "2026-6-1"])
    assert result.exit_code != 0


def test_build_stores_needs_no_credentials() -> None:
    """The composition root must be importable and buildable with no secrets at all — the
    clients are the only credential-bearing part, and they are constructed lazily."""
    run_store, lock_store = cli_mod.build_stores(SystemClock())
    assert isinstance(run_store, InMemoryRunStore)
    assert isinstance(lock_store, InMemoryLockStore)


def _fake_build(clock: Clock) -> tuple[InMemoryRunStore, InMemoryLockStore]:
    return InMemoryRunStore(), InMemoryLockStore(clock)


def _fake_clients(
    *, gmail: FakeGmailClient | None = None, notifier: FakeNotifier | None = None
) -> tuple[
    GmailClient,
    ScraperClient,
    GenerateRunner,
    ImageGenerator,
    PromptRewriter,
    ContentRepository,
    FicheGenerateRunner,
    ScriptWriter,
    AudioSynthesizer,
    AudioStorage,
    IntakeArchive,
    KnowledgeBase,
    Notifier,
]:
    return (
        gmail if gmail is not None else FakeGmailClient(),
        FakeScraperClient(),
        FakeGenerateRunner(),
        FakeImageGenerator(),
        FakePromptRewriter(),
        FakeContentRepository(),
        FakeFicheGenerateRunner(),
        FakeScriptWriter(),
        FakeAudioSynthesizer(),
        FakeAudioStorage(),
        FakeIntakeArchive(),
        FakeKnowledgeBase(),
        notifier if notifier is not None else FakeNotifier(),
    )


def test_wired_run_exits_zero(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setattr(cli_mod, "build_stores", _fake_build)
    # Empty mailbox → the run skips at validate_input, before generate/imagen/github/fiches.
    monkeypatch.setattr(cli_mod, "build_clients", _fake_clients)
    result = CliRunner().invoke(cli, ["run", "--date", "2026-06-01"])
    assert result.exit_code == 0, result.output  # skipped (no sources) is not a failure


def test_wired_run_notifies_on_success(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    notifier = FakeNotifier()
    monkeypatch.setattr(cli_mod, "build_stores", _fake_build)
    monkeypatch.setattr(cli_mod, "build_clients", lambda: _fake_clients(notifier=notifier))
    result = CliRunner().invoke(cli, ["run", "--date", "2026-06-01"])
    assert result.exit_code == 0, result.output
    assert len(notifier.sent) == 1
    assert notifier.sent[0].subject.startswith("Nuit calme")  # and no letter to the readers


def test_wired_run_notifies_on_failure_and_still_exits_nonzero(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    notifier = FakeNotifier()
    gmail = FakeGmailClient(error=RuntimeError("gmail boom"))
    monkeypatch.setattr(cli_mod, "build_stores", _fake_build)
    monkeypatch.setattr(
        cli_mod, "build_clients", lambda: _fake_clients(gmail=gmail, notifier=notifier)
    )
    result = CliRunner().invoke(cli, ["run", "--date", "2026-06-01"])
    assert result.exit_code == 1
    assert len(notifier.sent) == 1
    assert notifier.sent[0].subject.startswith("Échec")
    assert "gmail boom" in notifier.sent[0].body


def test_notify_failure_is_swallowed_and_does_not_change_exit_code(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    notifier = FakeNotifier(fail_times=1)
    monkeypatch.setattr(cli_mod, "build_stores", _fake_build)
    monkeypatch.setattr(cli_mod, "build_clients", lambda: _fake_clients(notifier=notifier))
    result = CliRunner().invoke(cli, ["run", "--date", "2026-06-01"])
    assert result.exit_code == 0, result.output  # the skipped run, not the failed send
    assert len(notifier.sent) == 1  # send was attempted


@pytest.mark.parametrize("fail_times", [0, 1])
def test_a_published_edition_sends_the_letter_then_the_authors_mail(
    monkeypatch: pytest.MonkeyPatch, fail_times: int
) -> None:
    notifier = FakeNotifier(fail_times=fail_times)

    def published(date: str, *, data_out: dict[str, object], **_: object) -> Run:
        data_out["article"] = GeneratedArticle(
            theme="Data",
            frontmatter=ArticleFrontmatter(title="Un titre", date=date, themes=["Data"]),
            body="# Un titre\n\nLe début.",
            linkedin="Post.",
            image_prompt="p",
        )
        step = RunStep(name=StepName.github, status=RunStatus.success)
        return Run(run_id="r", date=date, status=RunStatus.success, steps=[step])

    monkeypatch.setattr(cli_mod, "build_stores", _fake_build)
    monkeypatch.setattr(cli_mod, "build_clients", lambda: _fake_clients(notifier=notifier))
    monkeypatch.setattr(cli_mod, "run_pipeline", published)
    result = CliRunner().invoke(cli, ["run", "--date", "2026-06-01"])
    assert result.exit_code == 0, result.output
    letter, backstage = notifier.sent
    assert letter.subject == "Un titre"
    assert backstage.subject.startswith("Coulisses du 1er juin : édition en ligne")
    assert backstage.subject.endswith("lettre non envoyée") is bool(fail_times)
