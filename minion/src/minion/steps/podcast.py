"""Real step: `podcast` (step 11, final).

Data bag contract:
- reads `sources` (a `SourceSet`, written by `scrape`/`validate_input`) and `covered` (written by
  `assemble`: the sources an earlier article already covered, left out here too)
- writes `podcast` (a `PodcastArtifact`) only when an episode was actually produced and committed

Never raises: disabled via `PODCAST_ENABLED`, no OK sources, a script-writing failure, a
Text-to-Speech failure, a GCS upload failure, or an exhausted commit retry are all soft
failures — the step returns a `warning` and the run still finishes as `success_with_warnings`,
exactly like `imagen`'s give-up path and `fiches`' partial-failure path (`steps/publish.py`,
`steps/fiches.py`). Placed last in `STEP_ORDER` so it can never block the article, image, or
fiches from shipping.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import cast

from minion import config
from minion.ingest.dedupe import dedupe_by_title
from minion.ingest.models import ScrapedSource, SourceSet
from minion.logging import BoundLogger
from minion.models import StepName
from minion.podcast.models import PodcastArtifact
from minion.podcast.ports import (
    DAILY_BRIEF,
    AudioStorage,
    AudioSynthesisError,
    AudioSynthesizer,
    AudioUploadError,
    PodcastGenerationError,
    PodcastScriptParseError,
    ScriptTurn,
    ScriptWriter,
)
from minion.publish.commit import commit_with_retry
from minion.publish.ports import ContentRepoError, ContentRepository
from minion.publish.serialize import render_podcast_episode
from minion.steps.base import StepContext, StepResult


def podcast_enabled() -> bool:
    return os.environ.get(config.PODCAST_ENABLED_ENV_VAR, "true").lower() in ("1", "true", "yes")


def _target_words() -> int:
    minutes = config.PODCAST_TARGET_DURATION.total_seconds() / 60
    return round(minutes * config.PODCAST_WORDS_PER_MINUTE)


def _cited_urls(turns: list[ScriptTurn], script_sources: list[ScrapedSource]) -> list[str]:
    """The URLs the script's turns cite, deduplicated in first-mention order. Out-of-range ids
    (a model hallucination) are dropped silently: citations are best-effort email metadata."""
    cited: dict[str, None] = {}
    for turn in turns:
        for index in turn.sources:
            if index < len(script_sources):
                cited.setdefault(script_sources[index].url, None)
    return list(cited)


@dataclass
class PodcastStep:
    """Step 11: write a two-speaker script and synthesize it into the day's episode."""

    script_writer: ScriptWriter
    audio_synthesizer: AudioSynthesizer
    audio_storage: AudioStorage
    content_repo: ContentRepository
    sleep: Callable[[float], None] = time.sleep
    name: StepName = StepName.podcast

    def _write_script(
        self, log: BoundLogger, script_sources: list[ScrapedSource], brief: str
    ) -> list[ScriptTurn]:
        """Ask for the script, asking again (up to `PODCAST_SCRIPT_PARSE_RETRIES` times) only when
        the reply could not be parsed; any other `PodcastGenerationError` propagates at once."""
        for attempt in range(config.PODCAST_SCRIPT_PARSE_RETRIES + 1):
            try:
                return self.script_writer.write_script(
                    script_sources, target_words=_target_words(), brief=brief
                )
            except PodcastScriptParseError as exc:
                if attempt >= config.PODCAST_SCRIPT_PARSE_RETRIES:
                    raise
                log.warning(
                    "podcast script unparseable; retrying",
                    extra={"attempt": attempt + 1, "error": str(exc)[:300]},
                )
        raise AssertionError("unreachable")  # pragma: no cover

    def run(self, ctx: StepContext) -> StepResult:
        sources = ctx.data.get("sources")
        if not isinstance(sources, SourceSet):
            if not podcast_enabled():
                return StepResult()
            raise RuntimeError("podcast step missing a SourceSet in the data bag")
        covered = cast("dict[str, str]", ctx.data.get("covered") or {})
        return self.publish_episode(
            ctx.log,
            key=ctx.date,
            date=ctx.date,
            title=f"Le Veilleur — {ctx.date}",
            sources=[s for s in sources.ok_sources if s.url not in covered],
            brief=DAILY_BRIEF,
        )

    def publish_episode(
        self,
        log: BoundLogger,
        *,
        key: str,
        date: str,
        title: str,
        sources: list[ScrapedSource],
        brief: str,
    ) -> StepResult:
        """Produce one episode end to end. `key` names it (the run date, or the digest's week),
        `date` is its publication date, `title` is what podcast apps show, `brief` tells
        the writer what the episode is."""
        if not podcast_enabled():
            log.info("podcast disabled via env var")
            return StepResult()
        if not sources:
            log.info("no OK sources; skipping podcast episode")
            return StepResult()
        # Deduped before the cap, so a syndicated article takes one of the slots, not several.
        script_sources = dedupe_by_title(sources)[: config.PODCAST_MAX_SOURCES]

        try:
            turns = self._write_script(log, script_sources, brief)
        except PodcastGenerationError as exc:
            log.warning("podcast script generation failed", extra={"error": str(exc)[:300]})
            return StepResult(warning=config.PODCAST_UNAVAILABLE_WARNING)

        try:
            result = self.audio_synthesizer.synthesize(turns, config.PODCAST_LANGUAGE_CODE)
        except AudioSynthesisError as exc:
            log.warning("audio synthesis failed", extra={"error": str(exc)[:300]})
            return StepResult(warning=config.PODCAST_UNAVAILABLE_WARNING)

        object_name = config.PODCAST_AUDIO_OBJECT_TEMPLATE.format(date=key)
        try:
            audio_url = self.audio_storage.upload(
                object_name, result.audio_bytes, result.content_type
            )
        except AudioUploadError as exc:
            log.warning("audio upload failed", extra={"error": str(exc)[:300]})
            return StepResult(warning=config.PODCAST_UNAVAILABLE_WARNING)

        episode = PodcastArtifact(
            date=date,
            title=title,
            audio_url=audio_url,
            duration_seconds=result.duration_seconds,
            cited_urls=_cited_urls(turns, script_sources),
        )

        try:
            commit_with_retry(
                self.content_repo,
                [
                    (
                        config.PODCAST_MD_PATH_TEMPLATE.format(date=key),
                        render_podcast_episode(episode).encode("utf-8"),
                    )
                ],
                f"feat: add {key} podcast episode",
                self.sleep,
            )
        except ContentRepoError as exc:
            log.warning("podcast episode commit failed", extra={"error": str(exc)[:300]})
            return StepResult(warning=config.PODCAST_UNAVAILABLE_WARNING)

        log.info("podcast episode published", extra={"audio_url": audio_url})
        return StepResult(payload={"podcast": episode})
