"""Pointing back to past articles: the memory catalogue and the checks on the links it yields."""

from __future__ import annotations

import json

from minion import config
from minion.generate.fakes import FakeGenerateRunner
from minion.generate.models import AssembledContext
from minion.generate.validate import strip_invalid_backlinks
from minion.knowledge.catalogue import build_background, build_memory
from minion.knowledge.models import KnowledgeIndex, KnownArticle, KnownFiche, MemoryEntry
from minion.logging import bind
from minion.publish.fakes import FakeContentRepository
from minion.steps.base import StepContext
from minion.steps.generation import GenerateStep

BODY = """# Titre

DuckDB tenait sur un laptop [[1](https://s.example/1)]. Plus maintenant.

### Le moteur

Texte.

## Aussi dans la veille

### [Une autre source](https://s.example/2)

Son analyse.
"""


def _url(date: str) -> str:
    return config.ARTICLE_URL_TEMPLATE.format(date=date)


def _entry(date: str) -> MemoryEntry:
    return MemoryEntry(
        date=date,
        url=_url(date),
        title="T",
        themes=[],
        lead="",
        sections=[],
        closing="",
        sources=[],
    )


def test_memory_keeps_the_window_most_recent_first() -> None:
    dates = ["2026-09-01", "2026-12-04", "2026-12-20", "2026-12-21", "2026-12-22"]
    index = KnowledgeIndex(
        articles=[KnownArticle(date=d, title=d, themes=["Data"], body=BODY) for d in dates],
        fiches=[
            KnownFiche(slug="s", date="2026-12-04", title="Src", url="u", used_in=["2026-12-04"])
        ],
    )
    memory = build_memory(index, before="2026-12-21")
    assert [m.date for m in memory] == ["2026-12-20", "2026-12-04"]  # neither today nor later
    entry = memory[1]
    assert entry.url == "https://allienne.fr/le-veilleur/articles/2026-12-04/"
    assert entry.lead == "DuckDB tenait sur un laptop. Plus maintenant."
    assert entry.closing == "Texte."
    assert (entry.sections, entry.sources) == (["Le moteur"], ["Src"])


def test_strip_keeps_valid_links_and_unlinks_the_rest() -> None:
    known = {_url(f"2026-12-0{day}") for day in range(1, 5)}
    body = (
        f"[un]({_url('2026-12-01')}) [faux]({_url('2020-01-01')}) [deux]({_url('2026-12-02')}) "
        f"[trois]({_url('2026-12-03')}) [quatre]({_url('2026-12-04')}) [ext](https://x.io)"
        f"\n\n## Sources\n\n1. [Passé]({_url('2026-12-01')})\n"
    )
    assert strip_invalid_backlinks(body, known) == (
        f"[un]({_url('2026-12-01')}) faux [deux]({_url('2026-12-02')}) "
        f"[trois]({_url('2026-12-03')}) quatre [ext](https://x.io)"
        "\n\n## Sources\n\n1. Passé\n"
    )


def _artifact(body: str) -> str:
    return json.dumps(
        {
            "theme": "Data",
            "frontmatter": {"title": "T", "date": "2026-12-21", "themes": ["Data"]},
            "body": body,
            "linkedin": "post",
            "image_prompt": "owl",
        }
    )


def _generate(outputs: list[str], clock):  # type: ignore[no-untyped-def]
    runner = FakeGenerateRunner(outputs=outputs)
    context = AssembledContext(sources=[], memory=[_entry("2026-12-04")])
    ctx = StepContext("R", "2026-12-21", clock, bind("R"), {"context": context})
    result = GenerateStep(runner=runner, content_repo=FakeContentRepository()).run(ctx)
    return runner, result.payload["article"]


def test_valid_backlink_passes_first_time(clock) -> None:  # type: ignore[no-untyped-def]
    body = f"J'en parlais [le 4 décembre]({_url('2026-12-04')})."
    runner, article = _generate([_artifact(body)], clock)
    assert len(runner.calls) == 1 and article.body == body


def test_unknown_backlink_is_retried_then_unlinked(clock) -> None:  # type: ignore[no-untyped-def]
    body = f"J'en parlais [le 5 mai]({_url('2026-05-05')})."
    runner, article = _generate([_artifact(body)], clock)
    assert len(runner.calls) == 2 and "2026-05-05" in runner.calls[1][0]
    assert article.body == "J'en parlais le 5 mai."


def test_background_holds_every_fiche_an_earlier_article_used() -> None:
    def fiche(date: str, used_in: list[str], digest: str = "Résumé") -> KnownFiche:
        return KnownFiche(slug=date, date=date, title=date, url="u", used_in=used_in, digest=digest)

    index = KnowledgeIndex(
        articles=[
            KnownArticle(date=d, title=d) for d in ("2026-02-25", "2026-12-04", "2026-12-21")
        ],
        fiches=[
            fiche("2026-02-25", ["2026-02-25", "2026-12-04", "2026-12-21"]),
            fiche("2026-12-04", ["2026-12-04"]),
            fiche("2026-12-05", ["2026-12-05"]),  # no such article to link to
            fiche("2026-12-06", ["2026-12-04"], digest=""),
            fiche("2026-12-21", ["2026-12-21"]),  # the replayed day itself
        ],
    )
    background = build_background(index, before="2026-12-21")
    assert [b.date for b in background] == ["2026-12-04", "2026-02-25"]
    assert background[1].articles == [_url("2026-12-04"), _url("2026-02-25")]


def test_an_article_older_than_the_memory_may_be_linked() -> None:
    index = KnowledgeIndex(
        articles=[KnownArticle(date="2026-02-25", title="T")],
        fiches=[
            KnownFiche(
                slug="s", date="2026-02-25", title="S", url="u", used_in=["2026-02-25"], digest="D"
            )
        ],
    )
    context = AssembledContext(sources=[], background=build_background(index, before="2026-12-21"))
    assert context.past_urls == {_url("2026-02-25")}
