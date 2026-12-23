"""Reading back what was published: coverage rules, the HTTP adapter, and `assemble`'s use of it."""

from __future__ import annotations

import httpx
import pytest

from minion.ingest.models import ScrapedSource, SourceOutcome, SourceSet
from minion.knowledge.coverage import find_covered
from minion.knowledge.fakes import FakeKnowledgeBase
from minion.knowledge.http import HttpKnowledgeBase
from minion.knowledge.models import KnowledgeIndex, KnownFiche
from minion.knowledge.ports import KnowledgeError
from minion.logging import bind
from minion.steps.base import StepContext
from minion.steps.generation import AssembleStep

# The real case: same post, two newsletters, nine days apart.
TLDR = "https://tracking.tldrnewsletter.com/CL0/tests-as-data"
DIGEST = "https://programmingdigest.net/links/23964/email"
FICHE = KnownFiche(
    slug="2026-12-12-tests-as-data", date="2026-12-12", title="Tests as data", url=TLDR
)


def _ok(url: str, title: str, final_url: str | None = None) -> ScrapedSource:
    return ScrapedSource(
        url=url, final_url=final_url, title=title, outcome=SourceOutcome.ok, markdown="x"
    )


def _covered(source: ScrapedSource, fiche: KnownFiche, before: str = "2026-12-21") -> bool:
    index = KnowledgeIndex(fiches=[fiche])
    return bool(find_covered(SourceSet(sources=[source]), index, before=before))


def test_same_title_behind_another_tracking_url_is_covered() -> None:
    found = find_covered(
        SourceSet(sources=[_ok(DIGEST, "Tests as data")]),
        KnowledgeIndex(fiches=[FICHE]),
        before="2026-12-21",
    )
    assert found == {DIGEST: "2026-12-12"}


def test_replaying_the_original_date_keeps_the_source() -> None:
    assert not _covered(_ok(TLDR, "Tests as data"), FICHE, before="2026-12-12")


def test_same_final_url_is_covered_whatever_the_title() -> None:
    fiche = FICHE.model_copy(update={"canonical_url": "https://www.blog.example/p/"})
    assert _covered(_ok(DIGEST, "Retitled", "https://blog.example/p#top"), fiche)


def test_short_title_at_a_different_final_url_is_another_page() -> None:
    fiche = FICHE.model_copy(update={"title": "Changelog", "canonical_url": "https://a.example/c"})
    assert not _covered(_ok(DIGEST, "Changelog", "https://b.example/c"), fiche)


def test_long_title_at_a_different_final_url_is_a_cross_post() -> None:
    title = "Hunger beats tenure: advice for junior engineers"
    fiche = FICHE.model_copy(update={"title": title, "canonical_url": "https://a.example/c"})
    assert _covered(_ok(DIGEST, title, "https://b.example/c"), fiche)


def test_untitled_sources_never_match_by_title() -> None:
    assert not _covered(_ok(DIGEST, ""), FICHE.model_copy(update={"title": ""}))


def _assemble(kb: FakeKnowledgeBase, sources: list[ScrapedSource], clock):  # type: ignore[no-untyped-def]
    data: dict[str, object] = {"sources": SourceSet(sources=sources)}
    ctx = StepContext(run_id="R", date="2026-12-21", clock=clock, log=bind("R"), data=data)
    return AssembleStep(kb).run(ctx).payload


FRESH = [_ok(f"https://s.example/{i}", f"Fresh story number {i}") for i in range(5)]
REPEAT = _ok(DIGEST, "Tests as data")


def test_assemble_drops_covered_sources(clock) -> None:  # type: ignore[no-untyped-def]
    kb = FakeKnowledgeBase(KnowledgeIndex(fiches=[FICHE]))
    payload = _assemble(kb, [*FRESH, REPEAT], clock)
    assert [s.url for s in payload["context"].sources] == [s.url for s in FRESH]
    assert payload["covered"] == {DIGEST: "2026-12-12"}


def test_assemble_keeps_covered_sources_on_a_thin_day(clock) -> None:  # type: ignore[no-untyped-def]
    kb = FakeKnowledgeBase(KnowledgeIndex(fiches=[FICHE]))
    payload = _assemble(kb, [*FRESH[:3], REPEAT], clock)
    assert len(payload["context"].sources) == 4
    assert payload["covered"] == {}


def test_assemble_survives_an_unavailable_index(clock) -> None:  # type: ignore[no-untyped-def]
    payload = _assemble(FakeKnowledgeBase(fail=True), [*FRESH, REPEAT], clock)
    assert len(payload["context"].sources) == 6


def _http(response: httpx.Response) -> HttpKnowledgeBase:
    return HttpKnowledgeBase(httpx.Client(transport=httpx.MockTransport(lambda _r: response)))


def test_http_parses_the_index_and_ignores_unknown_keys() -> None:
    document = {"articles": [], "fiches": [{**FICHE.model_dump(), "new_key": 1}], "version": 2}
    assert _http(httpx.Response(200, json=document)).load().fiches == [FICHE]


@pytest.mark.parametrize("response", [httpx.Response(404), httpx.Response(200, text="<html>")])
def test_http_failures_are_mapped(response: httpx.Response) -> None:
    with pytest.raises(KnowledgeError):
        _http(response).load()
