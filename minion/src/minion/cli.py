"""Command-line entrypoint: `python -m minion run --date YYYY-MM-DD`, and `digest --week`.

The composition root — it configures logging, picks the real clock, builds the in-memory run
stores and the production clients, and drives `run_pipeline`. Clients are constructed lazily
(inside `build_clients`) so importing this module, and unit-testing the CLI, needs no
credentials at all.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from datetime import datetime
from pathlib import Path

import click

from minion import config
from minion.clock import Clock, SystemClock, new_run_id
from minion.digest.message import build_digest_message
from minion.digest.pipeline import DigestPipeline, DigestResult
from minion.digest.week import Week
from minion.fiches.ports import FicheGenerateRunner
from minion.generate.models import GeneratedArticle
from minion.generate.ports import GenerateRunner
from minion.ingest.ports import GmailClient, ScraperClient
from minion.intake.ports import IntakeArchive
from minion.knowledge.ports import KnowledgeBase
from minion.logging import BoundLogger, bind, configure_logging
from minion.models import RunStatus
from minion.notify.letter import build_daily_letter, build_weekly_letter
from minion.notify.message import build_message, is_published
from minion.notify.ports import Email, Notifier, NotifyError
from minion.orchestrator import run_pipeline
from minion.podcast.models import PodcastArtifact
from minion.podcast.ports import AudioStorage, AudioSynthesizer, ScriptWriter
from minion.publish.models import ImageArtifact
from minion.publish.ports import ContentRepository, ImageGenerator, PromptRewriter
from minion.steps import build_pipeline
from minion.store.memory import InMemoryLockStore, InMemoryRunStore
from minion.store.ports import LockStore, RunStore

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _validate_date(ctx: click.Context, param: click.Parameter, value: str | None) -> str | None:
    """Click callback: require a zero-padded, real YYYY-MM-DD."""
    if value is None:
        return None
    if not _DATE_RE.match(value):
        raise click.BadParameter("date must be YYYY-MM-DD (zero-padded)")
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise click.BadParameter(f"not a real date: {value}") from exc
    return value


def build_stores(clock: Clock) -> tuple[RunStore, LockStore]:
    """Construct the run stores. In-process only: the durable trace is Cloud Logging, and the
    published artefacts are committed to the repo."""
    return InMemoryRunStore(), InMemoryLockStore(clock)


def build_clients() -> tuple[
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
    """Construct the production ingestion / generation / publishing / podcast / notify clients
    (lazy — needs creds)."""
    from minion.fiches.runner import ClaudeFicheGenerateRunner
    from minion.generate.runner import ClaudeGenerateRunner
    from minion.ingest.gmail import GmailReaderClient
    from minion.ingest.scraper import LocalExtractorClient
    from minion.intake.gcs import GcsIntakeArchive
    from minion.knowledge.http import HttpKnowledgeBase
    from minion.notify.gmail import GmailNotifier
    from minion.podcast.gcs import GcsAudioStorage
    from minion.podcast.script import ClaudeScriptWriter
    from minion.podcast.tts import GoogleCloudTtsSynthesizer
    from minion.publish.github import GitHubContentRepository
    from minion.publish.imagen import ClaudePromptRewriter, GeminiImageGenerator

    return (
        GmailReaderClient(),
        LocalExtractorClient(),
        ClaudeGenerateRunner(),
        GeminiImageGenerator(),
        ClaudePromptRewriter(),
        GitHubContentRepository(),
        ClaudeFicheGenerateRunner(),
        ClaudeScriptWriter(),
        GoogleCloudTtsSynthesizer(),
        GcsAudioStorage(),
        GcsIntakeArchive(),
        HttpKnowledgeBase(),
        GmailNotifier(),
    )


@click.group()
def cli() -> None:
    """Veilleur Minion — the daily tech-watch pipeline."""


@cli.command()
@click.option(
    "--date",
    default=None,
    callback=_validate_date,
    help="Run date YYYY-MM-DD (Europe/Paris). Defaults to today.",
)
def run(date: str | None) -> None:
    """Execute the pipeline for DATE (idempotent; replays overwrite)."""
    configure_logging()
    clock = SystemClock()
    target = date or clock.now().strftime("%Y-%m-%d")
    run_store, lock_store = build_stores(clock)
    (
        gmail_client,
        scraper_client,
        generate_runner,
        image_generator,
        prompt_rewriter,
        content_repo,
        fiche_runner,
        script_writer,
        audio_synthesizer,
        audio_storage,
        intake_archive,
        knowledge_base,
        notifier,
    ) = build_clients()
    steps = build_pipeline(
        gmail_client,
        scraper_client,
        generate_runner,
        image_generator,
        prompt_rewriter,
        content_repo,
        fiche_runner,
        script_writer,
        audio_synthesizer,
        audio_storage,
        intake_archive,
        knowledge_base,
    )
    data: dict[str, object] = {}
    result = run_pipeline(
        target,
        run_store=run_store,
        lock_store=lock_store,
        clock=clock,
        steps=steps,
        data_out=data,
    )
    if result.status is not RunStatus.aborted:
        # aborted means the concurrency guard refused to start a run at all — nothing happened,
        # nothing to report. Every other terminal status is notified, success or not: a notify
        # failure is logged and swallowed, never allowed to change the pipeline's own outcome.
        log = bind(result.run_id)
        letter_failed = is_published(result) and not send_letter(
            notifier, log, lambda: _daily_letter(result.date, data)
        )
        try:
            message = build_message(result, data, letter_failed=letter_failed)
            notifier.send(message, to=config.NOTIFY_TO_ADDRESS)
        except NotifyError:
            log.exception("notify failed")
    if result.status is RunStatus.failure:
        raise SystemExit(1)


def send_letter(notifier: Notifier, log: BoundLogger, build: Callable[[], Email]) -> bool:
    """Send the readers' letter. Whatever goes wrong is logged and returned, never raised: the
    edition is already online, and the author's own mail must still leave to say so."""
    try:
        notifier.send(build(), to=config.LETTER_TO_ADDRESS)
    except Exception:
        log.exception("letter failed")
        return False
    log.info("letter sent")
    return True


def _daily_letter(date: str, data: Mapping[str, object]) -> Email:
    article, image, episode = data.get("article"), data.get("image"), data.get("podcast")
    assert isinstance(article, GeneratedArticle)
    return build_daily_letter(
        date,
        article,
        image if isinstance(image, ImageArtifact) else None,
        episode if isinstance(episode, PodcastArtifact) else None,
    )


def _weekly_letter(result: DigestResult) -> Email:
    assert result.article is not None
    return build_weekly_letter(
        result.week, result.article, result.image, result.episode, result.days
    )


def _validate_week(ctx: click.Context, param: click.Parameter, value: str | None) -> Week | None:
    """Click callback: require a real ISO week."""
    if value is None:
        return None
    try:
        return Week.parse(value)
    except ValueError as exc:
        raise click.BadParameter(str(exc)) from exc


def build_digest_pipeline(clock: Clock, dry_run: Path | None) -> DigestPipeline:
    """Wire the digest with production adapters. A dry run writes to a directory and skips the
    image and the episode, so it needs neither the Gemini key nor the GitHub token."""
    from minion.digest.runner import ClaudeDigestRunner
    from minion.intake.gcs import GcsIntakeArchive
    from minion.knowledge.http import HttpKnowledgeBase
    from minion.publish.local import LocalContentRepository

    if dry_run is not None:
        return DigestPipeline(
            knowledge=HttpKnowledgeBase(),
            archive=GcsIntakeArchive(),
            runner=ClaudeDigestRunner(),
            content_repo=LocalContentRepository(dry_run),
            imagen=None,
            podcast=None,
            clock=clock,
        )

    from minion.podcast.gcs import GcsAudioStorage
    from minion.podcast.script import ClaudeScriptWriter
    from minion.podcast.tts import GoogleCloudTtsSynthesizer
    from minion.publish.github import GitHubContentRepository
    from minion.publish.imagen import ClaudePromptRewriter, GeminiImageGenerator
    from minion.steps.podcast import PodcastStep
    from minion.steps.publish import ImagenStep

    repo = GitHubContentRepository()
    return DigestPipeline(
        knowledge=HttpKnowledgeBase(),
        archive=GcsIntakeArchive(),
        runner=ClaudeDigestRunner(),
        content_repo=repo,
        imagen=ImagenStep(
            image_generator=GeminiImageGenerator(), prompt_rewriter=ClaudePromptRewriter()
        ),
        podcast=PodcastStep(
            script_writer=ClaudeScriptWriter(),
            audio_synthesizer=GoogleCloudTtsSynthesizer(),
            audio_storage=GcsAudioStorage(),
            content_repo=repo,
        ),
        clock=clock,
    )


def build_notifier() -> Notifier:
    """The production notifier (lazy — needs creds)."""
    from minion.notify.gmail import GmailNotifier

    return GmailNotifier()


@cli.command()
@click.option(
    "--week",
    default=None,
    callback=_validate_week,
    help="ISO week, e.g. 2026-W51. Defaults to the current one (the Job runs on Sunday).",
)
@click.option(
    "--dry-run",
    default=None,
    type=click.Path(file_okay=False, path_type=Path),
    help="Write the digest under this directory instead of publishing; no image, audio or email.",
)
def digest(week: Week | None, dry_run: Path | None) -> None:
    """Publish the digest of WEEK (idempotent; replays overwrite)."""
    configure_logging()
    clock = SystemClock()
    target = week or Week.containing(clock.now().date())
    run_id = new_run_id()
    log = bind(run_id, step="digest")

    result: DigestResult | None = None
    error: str | None = None
    try:
        result = build_digest_pipeline(clock, dry_run).run(target, run_id, log)
    except Exception as exc:
        log.exception("digest failed")
        error = str(exc) or type(exc).__name__
    if dry_run is None:
        notifier = build_notifier()
        published = result if result is not None and result.article is not None else None
        letter_failed = published is not None and not send_letter(
            notifier, log, lambda: _weekly_letter(published)
        )
        try:
            message = build_digest_message(
                target, result, error, run_id=run_id, letter_failed=letter_failed
            )
            notifier.send(message, to=config.NOTIFY_TO_ADDRESS)
        except NotifyError:
            log.exception("notify failed")
    if error is not None:
        raise SystemExit(1)
