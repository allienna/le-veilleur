"""`archive`: every OK source is kept, and a failing archive never costs the run."""

from __future__ import annotations

from minion import config
from minion.ingest.models import ScrapedSource, SourceOutcome, SourceSet
from minion.intake.fakes import FakeIntakeArchive
from minion.logging import bind
from minion.steps.archive import ArchiveStep
from minion.steps.base import StepContext

OK = ScrapedSource(
    url="https://track.example/1",
    final_url="https://blog.example/p",
    outcome=SourceOutcome.ok,
    title="Iceberg and DuckDB",
    markdown="data " * 1000,
)
FAILED = ScrapedSource(url="https://dead.example", outcome=SourceOutcome.failed)


def _ctx(clock) -> StepContext:  # type: ignore[no-untyped-def]
    return StepContext(
        run_id="R",
        date="2026-06-01",
        clock=clock,
        log=bind("R"),
        data={"sources": SourceSet(sources=[OK, FAILED]), "source_weights": {OK.url: 1.3}},
    )


def test_archives_ok_sources_only_with_a_bounded_excerpt(clock) -> None:  # type: ignore[no-untyped-def]
    archive = FakeIntakeArchive()
    result = ArchiveStep(archive).run(_ctx(clock))

    assert result.warning is None
    [source] = archive.records["2026-06-01"].sources
    assert (source.url, source.final_url) == (OK.url, OK.final_url)
    assert (source.theme_hint, source.weight) == ("Data", 1.3)
    assert len(source.excerpt) == config.INTAKE_EXCERPT_CHARS


def test_archive_failure_is_a_warning(clock) -> None:  # type: ignore[no-untyped-def]
    result = ArchiveStep(FakeIntakeArchive(fail=True)).run(_ctx(clock))
    assert result.warning == config.INTAKE_UNAVAILABLE_WARNING
    assert result.terminal_status is None
