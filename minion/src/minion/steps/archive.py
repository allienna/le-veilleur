"""Step 4: archive everything the run read, before anything is generated from it.

Data bag contract:
- reads `sources` (a `SourceSet`) + `source_weights`
- writes nothing

Sits right after `validate_input` rather than at the end, so a day whose generation fails is
still remembered: what is not archived the day it is read cannot be recovered later.

Never raises: a failed write latches a `warning` and the run carries on.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from minion import config
from minion.generate.classify import classify
from minion.ingest.models import SourceSet
from minion.intake.models import IntakeRecord, IntakeSource
from minion.intake.ports import IntakeArchive, IntakeArchiveError
from minion.models import StepName
from minion.steps.base import StepContext, StepResult


def build_record(date: str, sources: SourceSet, weights: dict[str, float]) -> IntakeRecord:
    """Reduce the run's OK sources to their archived form."""
    return IntakeRecord(
        date=date,
        sources=[
            IntakeSource(
                url=s.url,
                final_url=s.final_url,
                title=s.title or "",
                theme_hint=classify(s.title or "", s.markdown or ""),
                weight=weights.get(s.url, 1.0),
                excerpt=(s.markdown or "")[: config.INTAKE_EXCERPT_CHARS],
            )
            for s in sources.ok_sources
        ],
    )


@dataclass
class ArchiveStep:
    """Writes the day's `IntakeRecord` to the private archive."""

    archive: IntakeArchive
    name: StepName = StepName.archive

    def run(self, ctx: StepContext) -> StepResult:
        sources = cast("SourceSet", ctx.data.get("sources") or SourceSet(sources=[]))
        weights = cast("dict[str, float]", ctx.data.get("source_weights") or {})
        record = build_record(ctx.date, sources, weights)
        try:
            self.archive.write(record)
        except IntakeArchiveError as exc:
            ctx.log.warning("intake archive failed", extra={"error": str(exc)[:300]})
            return StepResult(warning=config.INTAKE_UNAVAILABLE_WARNING)
        ctx.log.info("intake archived", extra={"sources": len(record.sources)})
        return StepResult()
