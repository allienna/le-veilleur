"""Step 10: per-source analysis, one fiche per cited source.

Data bag contract:
- reads `article: GeneratedArticle` + `context: AssembledContext`, and `knowledge: KnowledgeIndex`
  when `assemble` could load it: the past fiches each new one may be compared to
- writes nothing new steps downstream depend on (this is the last step).

Every generated fiche is committed to `site/src/content/fiches/{date}-{slug}.md` in ONE
commit, through the same `ContentRepository` the article uses — batched for the same reason
the article's own files are: one commit per fiche flooded the history and the Pages deploy
workflow.

Never raises: a failed fiche (transport error, unparseable output, structural validation failed
twice) is skipped and logged, not fatal. If at least one fiche fails, the step returns a `warning` —
the run still finishes as `success_with_warnings`, same mechanism as the Imagen placeholder
fallback. Placed last in `STEP_ORDER` so it can never block the article itself from shipping.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import partial

from pydantic import ValidationError as PydanticValidationError

from minion import config
from minion.fiches.extract import extract_cited_sources
from minion.fiches.models import FicheDoc, GeneratedFiche
from minion.fiches.parse import extract_json_object
from minion.fiches.ports import FicheGenerateRunner, FicheGenerateTransportError
from minion.fiches.validate import validate_fiche
from minion.generate.models import AssembledContext, ContextSource, GeneratedArticle
from minion.generate.validate import strip_invalid_backlinks
from minion.ingest.dedupe import title_key
from minion.knowledge.catalogue import build_related
from minion.knowledge.coverage import url_key
from minion.knowledge.models import KnowledgeIndex, RelatedFiche
from minion.models import StepName
from minion.publish.ports import ContentRepoError, ContentRepository
from minion.publish.serialize import render_fiche, slugify
from minion.steps.base import StepContext, StepResult

# Run-level warning latched when at least one cited source fails to fiche.
FICHE_PARTIAL_FAILURE_WARNING = "fiche_partial_failure"


def _require_article(ctx: StepContext) -> GeneratedArticle:
    article = ctx.data.get("article")
    if not isinstance(article, GeneratedArticle):
        raise RuntimeError("fiches step missing a GeneratedArticle in the data bag")
    return article


def _require_context(ctx: StepContext) -> AssembledContext:
    context = ctx.data.get("context")
    if not isinstance(context, AssembledContext):
        raise RuntimeError("fiches step missing an AssembledContext in the data bag")
    return context


def _related_fiches(ctx: StepContext, cited: list[ContextSource]) -> list[RelatedFiche]:
    """The past fiches today's may be compared to; none when the knowledge index is unavailable.

    A source published before is left out, so that no fiche is compared to itself.
    """
    knowledge = ctx.data.get("knowledge")
    if not isinstance(knowledge, KnowledgeIndex):
        return []
    urls = {url_key(url) for s in cited for url in (s.url, s.final_url) if url}
    titles = {title_key(s.title) for s in cited}
    others = [
        fiche
        for fiche in knowledge.fiches
        if title_key(fiche.title) not in titles
        and urls.isdisjoint(url_key(url) for url in (fiche.url, fiche.canonical_url) if url)
    ]
    return build_related(KnowledgeIndex(fiches=others), before=ctx.date)


@dataclass
class FichesStep:
    """Generates and persists one fiche per source cited in the published article."""

    runner: FicheGenerateRunner
    content_repo: ContentRepository
    sleep: Callable[[float], None] = time.sleep
    name: StepName = StepName.fiches

    def _invoke(
        self, source: ContextSource, related: list[RelatedFiche], feedback: list[str]
    ) -> str:
        """One logical invocation with transport-retry + exponential backoff, mirroring
        `GenerateStep._invoke` — but the caller catches everything, never re-raises past here."""
        for attempt in range(config.FICHE_TRANSPORT_RETRIES + 1):
            try:
                return self.runner.invoke(source, related, feedback).text
            except FicheGenerateTransportError:
                if attempt >= config.FICHE_TRANSPORT_RETRIES:
                    raise
                self.sleep(config.FICHE_BACKOFF_BASE.total_seconds() * (2**attempt))
        raise AssertionError("unreachable")  # pragma: no cover

    def _make_fiche(
        self, ctx: StepContext, related: list[RelatedFiche], source: ContextSource
    ) -> FicheDoc | None:
        """Invoke, parse, validate, and build the persisted doc for one source. Returns None
        (after logging) on any failure — never raises."""
        feedback: list[str] = []
        for attempt in range(config.FICHE_VALIDATION_RETRIES + 1):
            try:
                raw = self._invoke(source, related, feedback)
                generated = GeneratedFiche.model_validate(extract_json_object(raw))
            except (
                FicheGenerateTransportError,
                json.JSONDecodeError,
                PydanticValidationError,
            ) as exc:
                ctx.log.warning(
                    "fiche generation failed", extra={"url": source.url, "error": str(exc)[:300]}
                )
                return None

            report = validate_fiche(generated)
            if report.ok:
                return self._build_doc(ctx, source, generated, related)
            feedback = [e.message for e in report.errors]
            ctx.log.warning(
                "fiche failed validation",
                extra={
                    "url": source.url,
                    "attempt": attempt + 1,
                    "errors": [e.code for e in report.errors],
                },
            )
        return None

    def _build_doc(
        self,
        ctx: StepContext,
        source: ContextSource,
        generated: GeneratedFiche,
        related: list[RelatedFiche],
    ) -> FicheDoc:
        """The published fiche. A link to a fiche that was not offered is reduced to its text."""
        body = strip_invalid_backlinks(generated.body, {fiche.url for fiche in related})
        return FicheDoc(
            slug=slugify(source.title),
            title=source.title,
            date=ctx.date,
            url=source.url,
            canonical_url=source.final_url,
            authors=generated.authors,
            keywords=generated.keywords,
            theme=generated.theme,
            tone=generated.tone,
            used_in=[ctx.date],
            body=body,
        )

    def _commit_with_retry(self, files: list[tuple[str, bytes]], message: str) -> str:
        """Commit the batch with exponential-backoff retry; raise after exhausting."""
        for attempt in range(config.GITHUB_RETRIES + 1):
            try:
                return self.content_repo.put_files(files, message)
            except ContentRepoError:
                if attempt >= config.GITHUB_RETRIES:
                    raise
                self.sleep(config.GITHUB_BACKOFF_BASE.total_seconds() * (2**attempt))
        raise AssertionError("unreachable")  # pragma: no cover

    def run(self, ctx: StepContext) -> StepResult:
        article = _require_article(ctx)
        context = _require_context(ctx)
        cited = extract_cited_sources(article.body, context.sources)
        if not cited:
            ctx.log.info("no cited sources to fiche")
            return StepResult()

        related = _related_fiches(ctx, cited)
        with ThreadPoolExecutor(max_workers=config.FICHE_MAX_CONCURRENCY) as pool:
            docs = list(pool.map(partial(self._make_fiche, ctx, related), cited))

        generated_docs = [doc for doc in docs if doc is not None]
        succeeded: list[FicheDoc] = []
        if generated_docs:
            files = [
                (
                    config.FICHE_MD_PATH_TEMPLATE.format(date=ctx.date, slug=doc.slug),
                    render_fiche(doc).encode("utf-8"),
                )
                for doc in generated_docs
            ]
            try:
                self._commit_with_retry(files, f"feat: add {ctx.date} fiches")
                succeeded = generated_docs
            except ContentRepoError as exc:
                # The article is already published by now, and no fiche is worth failing a
                # run — but the commit is one atomic batch, so a failure here (after retries)
                # costs every fiche generated today, not just one.
                ctx.log.warning("fiches commit failed", extra={"error": str(exc)[:300]})

        failed_count = len(cited) - len(succeeded)
        ctx.log.info(
            "fiches step done",
            extra={"cited": len(cited), "succeeded": len(succeeded), "failed": failed_count},
        )
        return StepResult(
            warning=FICHE_PARTIAL_FAILURE_WARNING if failed_count else None,
        )
