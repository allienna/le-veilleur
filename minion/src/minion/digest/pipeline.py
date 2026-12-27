"""The weekly sequence: load the week, write the digest, publish it, then voice it.

Not a set of `Step`s in STEP_ORDER: it shares the daily run's adapters, not its shape. It must run
when no daily run does — both push to `main`, and the lock is in-process (infra/digest.tf).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from pydantic import ValidationError as PydanticValidationError

from minion import config
from minion.clock import Clock
from minion.digest.assemble import build_context
from minion.digest.models import DigestContext, PublishedArticle
from minion.digest.ports import DigestRunner
from minion.digest.week import Week
from minion.fiches.extract import extract_cited_sources
from minion.generate.models import ContextSource, GeneratedArticle, ValidationError
from minion.generate.validate import (
    strip_invalid_backlinks,
    validate_backlinks,
    validate_copyright,
    validate_positions,
    validate_structure,
)
from minion.ingest.models import ScrapedSource, SourceOutcome
from minion.intake.models import IntakeRecord
from minion.intake.ports import IntakeArchive, IntakeArchiveError
from minion.knowledge.ports import KnowledgeBase
from minion.logging import BoundLogger
from minion.podcast.models import PodcastArtifact
from minion.publish.commit import commit_with_retry
from minion.publish.models import ImageArtifact
from minion.publish.ports import ContentRepository
from minion.publish.serialize import render_digest
from minion.steps.base import StepContext
from minion.steps.generation import parse_article
from minion.steps.podcast import PodcastStep
from minion.steps.publish import ImagenStep


class DigestError(RuntimeError):
    """The digest could not be produced."""


def _no_warnings() -> list[str]:
    return []


def _no_days() -> list[PublishedArticle]:
    return []


@dataclass
class DigestResult:
    """What a digest run did. `article` is None when the week had nothing to digest."""

    week: Week
    article: GeneratedArticle | None = None
    image: ImageArtifact | None = None
    episode: PodcastArtifact | None = None
    days: list[PublishedArticle] = field(default_factory=_no_days)  # the week's articles
    warnings: list[str] = field(default_factory=_no_warnings)


def _sources(context: DigestContext) -> list[ContextSource]:
    """Every source the digest may cite, for the validators. A fiche's text is ours, not the
    source's, so only the uncovered excerpts take part in the copy check."""
    published = [
        ContextSource(url=s.url, title=s.title, markdown="") for s in context.published_sources
    ]
    uncovered = [
        ContextSource(url=s.url, title=s.title, markdown=s.excerpt)
        for s in context.uncovered_sources
    ]
    return [*published, *uncovered]


@dataclass
class DigestPipeline:
    """Produces and publishes one week's digest."""

    knowledge: KnowledgeBase
    archive: IntakeArchive
    runner: DigestRunner
    content_repo: ContentRepository
    imagen: ImagenStep | None
    podcast: PodcastStep | None
    clock: Clock
    sleep: Callable[[float], None] = time.sleep

    def _load_intake(self, week: Week, log: BoundLogger, warnings: list[str]) -> list[IntakeRecord]:
        """The archived days of the week. A missing day is normal (no run, or before the archive
        existed); an unreadable archive costs the digest its « uncovered » part, not its life."""
        records: list[IntakeRecord] = []
        try:
            for day in week.days:
                record = self.archive.read(day)
                if record is not None:
                    records.append(record)
        except IntakeArchiveError as exc:
            log.warning("intake archive unavailable", extra={"error": str(exc)[:300]})
            warnings.append(config.INTAKE_UNAVAILABLE_WARNING)
        return records

    def _generate(self, context: DigestContext, log: BoundLogger) -> GeneratedArticle:
        """Invoke `/digest`, feeding validation errors back once."""
        sources = _sources(context)
        known = {a.url for a in context.articles}
        position_ids = {p.id for p in context.positions}
        feedback: list[str] = []
        for attempt in range(config.MAX_GENERATE_RETRIES + 1):
            invocation = self.runner.invoke(context, feedback)
            errors: list[ValidationError]
            try:
                article = parse_article(invocation.text)
            except (ValueError, PydanticValidationError) as exc:
                article = None
                errors = [ValidationError(code="unparseable_output", message=str(exc)[:200])]
            else:
                errors = [
                    *validate_structure(article, allow_weekly=True),
                    *validate_copyright(article, sources),
                    *validate_backlinks(article.body, known, limit=config.DIGEST_MAX_BACKLINKS),
                    *validate_positions(article, position_ids),
                ]
            last = attempt == config.MAX_GENERATE_RETRIES
            tolerable = last and all(e.code in config.SOFT_VALIDATION_CODES for e in errors)
            if article is not None and (not errors or tolerable):
                body = strip_invalid_backlinks(
                    article.body, known, limit=config.DIGEST_MAX_BACKLINKS
                )
                # The date is the week's, not the model's to choose.
                kept = [p for p in article.frontmatter.positions if p in position_ids]
                frontmatter = article.frontmatter.model_copy(
                    update={"date": context.end, "positions": kept}
                )
                return article.model_copy(update={"body": body, "frontmatter": frontmatter})
            feedback = [e.message for e in errors]
            log.warning(
                "digest failed validation",
                extra={"attempt": attempt, "errors": [e.code for e in errors], "detail": feedback},
            )
        raise DigestError(f"digest failed validation: {'; '.join(feedback)[:500]}")

    def _publish(self, week: Week, article: GeneratedArticle, image: ImageArtifact | None) -> None:
        files: list[tuple[str, bytes]] = []
        if image is not None and image.available:
            files.append((config.POST_IMAGE_PATH_TEMPLATE.format(date=week.key), image.png))
        files += [
            (
                config.DIGEST_MD_PATH_TEMPLATE.format(week=week.key),
                render_digest(article, start=week.start, end=week.end).encode("utf-8"),
            ),
            (
                config.LINKEDIN_PATH_TEMPLATE.format(date=week.key),
                f"{article.linkedin.strip()}\n".encode(),
            ),
        ]
        commit_with_retry(self.content_repo, files, f"feat: add {week.key} digest", self.sleep)

    def _voice(
        self, week: Week, context: DigestContext, article: GeneratedArticle, log: BoundLogger
    ) -> tuple[PodcastArtifact | None, str | None]:
        """The episode follows the digest just published: the sources it cites come first."""
        if self.podcast is None:
            return None, None
        texts = {s.url: s.digest for s in context.published_sources}
        texts |= {s.url: s.excerpt for s in context.uncovered_sources}
        sources = _sources(context)
        cited = extract_cited_sources(article.body, sources)
        cited_urls = {s.url for s in cited}
        ordered = [*cited, *(s for s in sources if s.url not in cited_urls)]
        result = self.podcast.publish_episode(
            log,
            key=week.key,
            date=week.end,
            title=f"{article.frontmatter.title} ({week.label})",
            sources=[
                ScrapedSource(
                    url=s.url, title=s.title, markdown=texts[s.url], outcome=SourceOutcome.ok
                )
                for s in ordered
            ],
            brief=(
                "It looks back at the whole week in tech (a weekly digest, not a daily episode), "
                "following the threads of the digest article reproduced here between <digest> "
                f"tags:\n<digest>\n{article.body}\n</digest>"
            ),
        )
        episode = result.payload.get("podcast")
        return (episode if isinstance(episode, PodcastArtifact) else None), result.warning

    def run(self, week: Week, run_id: str, log: BoundLogger) -> DigestResult:
        """Produce `week`'s digest. Raises when the article cannot be published; the image and the
        episode only ever cost a warning."""
        result = DigestResult(week=week)
        index = self.knowledge.load()  # nothing to digest without it: let it raise
        context = build_context(week, index, self._load_intake(week, log, result.warnings))
        log.info(
            "digest context assembled",
            extra={
                "week": week.key,
                "articles": len(context.articles),
                "published": len(context.published_sources),
                "uncovered": len(context.uncovered_sources),
            },
        )
        if len(context.articles) < config.DIGEST_MIN_ARTICLES:
            log.info("too few articles this week; no digest")
            return result

        article = self._generate(context, log)
        image: ImageArtifact | None = None
        if self.imagen is not None:
            step = self.imagen.run(
                StepContext(run_id, week.key, self.clock, log, {"article": article})
            )
            image = step.payload["image"]  # type: ignore[assignment]
            article = step.payload["article"]  # type: ignore[assignment]
            if step.warning:
                result.warnings.append(step.warning)
        assert isinstance(article, GeneratedArticle)
        self._publish(week, article, image)
        result.article, result.image, result.days = article, image, context.articles
        log.info("digest published", extra={"week": week.key})

        result.episode, warning = self._voice(week, context, article, log)
        if warning:
            result.warnings.append(warning)
        return result
