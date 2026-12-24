"""The generation steps: `assemble`, `generate`, `validate_output`.

Pipeline slots 5 to 7. The agentic retry loop is
encapsulated in `GenerateStep` (it owns the runner + feedback); `ValidateOutputStep` is the
deterministic gate of record over the report `GenerateStep` stored.

Data bag contract:
- `assemble`        -> reads `sources` + `source_weights`, writes `context: AssembledContext`,
                       `knowledge: KnowledgeIndex` and `covered` (source URL -> earlier date)
- `generate`        -> reads `context`, writes `article` + `report` (GeneratedArticle/Report)
- `validate_output` -> reads `report`, gates the run
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import cast

from pydantic import ValidationError as PydanticValidationError

from minion import config
from minion.generate.assemble import assemble_context
from minion.generate.models import (
    AssembledContext,
    GeneratedArticle,
    GenerateInvocation,
    ValidationError,
    ValidationReport,
)
from minion.generate.ports import GenerateRunner, GenerateTransportError
from minion.generate.style import measure_style
from minion.generate.validate import strip_invalid_backlinks, validate_article
from minion.ingest.models import SourceSet
from minion.knowledge.catalogue import build_background, build_memory
from minion.knowledge.coverage import find_covered
from minion.knowledge.models import KnowledgeIndex
from minion.knowledge.ports import KnowledgeBase, KnowledgeError
from minion.logging import BoundLogger
from minion.models import RecentArticle, StepName
from minion.publish.ports import ContentRepoError, ContentRepository
from minion.steps.base import StepContext, StepResult
from minion.voice import load_positions, offer_positions


class GenerationFailedError(RuntimeError):
    """Raised by `generate` when validation retries are exhausted (run failure, FR-6)."""


class OutputValidationError(RuntimeError):
    """Raised by `validate_output` if the stored report is not OK (fail closed, AD-3)."""


def _extract_json_object(raw: str) -> object:
    """Return the first complete JSON object embedded in `raw`.

    The agentic model often wraps the artefact JSON in a conversational preamble ("Good. I have
    6 usable sources… {…}") and sometimes trailing commentary, so requiring the whole string to
    be JSON spuriously fails (`generate output unparseable`). Try a strict parse first, then scan
    from each `{` and return the first span that decodes — `raw_decode` ignores trailing text.
    Raises `json.JSONDecodeError` when no object parses.
    """
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    decoder = json.JSONDecoder()
    idx = raw.find("{")
    while idx != -1:
        try:
            obj, _ = decoder.raw_decode(raw[idx:])
            return obj
        except json.JSONDecodeError:
            idx = raw.find("{", idx + 1)
    raise json.JSONDecodeError("no JSON object found in artefact output", raw, 0)


def _parse_article(raw: str) -> GeneratedArticle:
    """Parse the runner's artefact text into a `GeneratedArticle` (raises on malformed output)."""
    return GeneratedArticle.model_validate(_extract_json_object(raw))


@dataclass
class AssembleStep:
    """Step 5: package the validated sources into the `/generate` context bundle, leaving out
    those an earlier article already covered."""

    knowledge: KnowledgeBase
    name: StepName = StepName.assemble

    def _load_knowledge(self, log: BoundLogger) -> KnowledgeIndex:
        """What was already published; empty on failure, which only costs the run its memory."""
        try:
            return self.knowledge.load()
        except KnowledgeError as exc:
            log.warning("knowledge index unavailable", extra={"error": str(exc)[:300]})
            return KnowledgeIndex()

    def run(self, ctx: StepContext) -> StepResult:
        source_set = cast("SourceSet", ctx.data.get("sources") or SourceSet(sources=[]))
        source_weights = cast("dict[str, float]", ctx.data.get("source_weights") or {})
        knowledge = self._load_knowledge(ctx.log)
        covered = find_covered(source_set, knowledge, before=ctx.date)
        if covered:
            fresh = [s for s in source_set.sources if s.url not in covered]
            remaining = SourceSet(sources=fresh)
            if remaining.ok_count < config.MIN_SOURCES_OK:
                # Repeating a source beats having nothing to write from.
                ctx.log.warning("too few fresh sources; keeping covered ones")
                covered = {}
            else:
                ctx.log.info("already covered sources dropped", extra={"covered": covered})
                source_set = remaining
        context = assemble_context(source_set, weights=source_weights, log=ctx.log)
        context = context.model_copy(
            update={
                "memory": build_memory(knowledge, before=ctx.date),
                "background": build_background(knowledge, before=ctx.date),
                "positions": offer_positions(load_positions(), knowledge, before=ctx.date),
            }
        )
        ctx.log.info(
            "context assembled",
            extra={
                "sources": len(context.sources),
                "memory": len(context.memory),
                "background": len(context.background),
                "positions": len(context.positions),
            },
        )
        return StepResult(payload={"context": context, "knowledge": knowledge, "covered": covered})


@dataclass
class GenerateStep:
    """Step 6: the agentic call + validation-retry loop.

    Owns the `GenerateRunner`. Each attempt invokes `/generate` (with its own transport-retry),
    parses + validates the artefact, and on validation failure re-invokes with the errors fed
    back, up to `MAX_GENERATE_RETRIES`. Stores the validated article + report, or raises.
    """

    runner: GenerateRunner
    content_repo: ContentRepository
    sleep: Callable[[float], None] = time.sleep
    name: StepName = StepName.generate

    def _invoke(
        self,
        context: AssembledContext,
        feedback: list[str],
        recent_history: list[RecentArticle],
        log: BoundLogger,
    ) -> GenerateInvocation:
        """One logical invocation with transport-retry + exponential backoff."""
        for attempt in range(config.CLAUDE_TRANSPORT_RETRIES + 1):
            try:
                return self.runner.invoke(context, feedback, recent_history)
            except GenerateTransportError as exc:
                if attempt >= config.CLAUDE_TRANSPORT_RETRIES:
                    raise
                # Otherwise invisible: a timeout/transport hiccup here eats most of its retry
                # budget silently (2026-09-05 burn-in: a single retried call ran ~16 minutes
                # against a normal ~3-5, starving the steps after it of the run's 20-minute
                # ceiling — nothing in the logs explained why until this line existed).
                log.warning(
                    "generate transport retry", extra={"attempt": attempt, "error": str(exc)}
                )
                self.sleep(config.CLAUDE_BACKOFF_BASE.total_seconds() * (2**attempt))
        raise AssertionError("unreachable")  # pragma: no cover

    def run(self, ctx: StepContext) -> StepResult:
        context = cast("AssembledContext", ctx.data.get("context") or AssembledContext(sources=[]))
        try:
            recent_history = self.content_repo.get_recent_articles(config.RECENT_HISTORY_DAYS)
        except ContentRepoError as exc:
            # A theme-rotation hint, not a publish dependency: missing history degrades the
            # prompt, never the run.
            ctx.log.warning("recent article history unavailable", extra={"error": str(exc)})
            recent_history = []
        feedback: list[str] = []
        last_errors: list[ValidationError] = []
        # Run-level cost/tokens: sum every billed `/generate` call (each retry costs money),
        # surfaced to the orchestrator for the run document. None until a call
        # reports usage, so a CLI that doesn't emit it leaves the run's cost null.
        cost_usd: float | None = None
        tokens: int | None = None

        for attempt in range(config.MAX_GENERATE_RETRIES + 1):
            invocation = self._invoke(context, feedback, recent_history, ctx.log)
            if invocation.cost_usd is not None:
                cost_usd = (cost_usd or 0.0) + invocation.cost_usd
            if invocation.tokens is not None:
                tokens = (tokens or 0) + invocation.tokens
            try:
                article = _parse_article(invocation.text)
            except (json.JSONDecodeError, PydanticValidationError) as exc:
                last_errors = [ValidationError(code="unparseable_output", message=str(exc)[:200])]
                feedback = [e.message for e in last_errors]
                ctx.log.warning(
                    "generate output unparseable",
                    extra={
                        "attempt": attempt,
                        # Log the head of claude's raw artefact text so the malformed shape
                        # (markdown fences, prose preamble, truncation at the output-token cap) is
                        # diagnosable from logs rather than reproduced by hand.
                        "rawHead": invocation.text[:1500],
                        "rawLen": len(invocation.text),
                    },
                )
                continue

            if article.theme not in config.THEME_ALLOWLIST:
                article = article.model_copy(update={"theme": config.DEFAULT_THEME})

            report = validate_article(
                article, context.sources, context.past_urls, context.position_ids
            )
            last_attempt = attempt == config.MAX_GENERATE_RETRIES
            soft_only = all(e.code in config.SOFT_VALIDATION_CODES for e in report.errors)
            if not report.ok and last_attempt and soft_only:
                # An editorial preference is worth a retry, not the day's article.
                ctx.log.warning(
                    "article accepted despite soft validation errors",
                    extra={"attempt": attempt, "errors": [e.code for e in report.errors]},
                )
                kept = [p for p in article.frontmatter.positions if p in context.position_ids]
                article = article.model_copy(
                    update={
                        "body": strip_invalid_backlinks(article.body, context.past_urls),
                        "frontmatter": article.frontmatter.model_copy(update={"positions": kept}),
                    }
                )
                report = ValidationReport(errors=[])
            if report.ok:
                ctx.log.info(
                    "article generated", extra={"attempt": attempt, "theme": article.theme}
                )
                ctx.log.info("article style", extra=measure_style(article))
                return StepResult(
                    payload={
                        "article": article,
                        "report": report,
                        "cost_usd": cost_usd,
                        "tokens": tokens,
                    }
                )

            last_errors = report.errors
            feedback = [e.message for e in report.errors]
            ctx.log.warning(
                "article failed validation",
                extra={
                    "attempt": attempt,
                    "errors": [e.code for e in report.errors],
                    # Full messages carry the offending quotes / shared n-gram; bodyHead lets
                    # burn-in judge real-vs-false without re-running.
                    "errorMessages": [e.message for e in report.errors],
                    "bodyHead": article.body[:1000],
                },
            )

        codes = ", ".join(e.code for e in last_errors)
        raise GenerationFailedError(
            f"validation failed after {config.MAX_GENERATE_RETRIES} retries: {codes}"
        )


@dataclass
class ValidateOutputStep:
    """Step 7: the deterministic gate of record over the stored report."""

    name: StepName = StepName.validate_output

    def run(self, ctx: StepContext) -> StepResult:
        report = ctx.data.get("report")
        if not isinstance(report, ValidationReport):
            # Fail closed: a missing report means `generate` never produced one.
            raise OutputValidationError("output validation failed: no validation report")
        if not report.ok:
            codes = ", ".join(e.code for e in report.errors)
            raise OutputValidationError(f"output validation failed: {codes}")
        ctx.log.info("output validated")
        return StepResult()
