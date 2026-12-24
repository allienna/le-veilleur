"""The notebook of positions, from the file to the published frontmatter."""

from __future__ import annotations

import json

import pytest

from minion.generate.fakes import FakeGenerateRunner
from minion.generate.models import AssembledContext, GeneratedArticle
from minion.generate.style import measure_style
from minion.knowledge.models import KnowledgeIndex, KnownArticle
from minion.logging import bind
from minion.publish.fakes import FakeContentRepository
from minion.publish.serialize import render_post
from minion.steps.base import StepContext
from minion.steps.generation import GenerateStep
from minion.voice import OfferedPosition, load_positions, offer_positions, parse_positions

NOTEBOOK = """# Carnet

Introduction.

## schema-en-etoile
type: conviction
sujets: modélisation, data warehouse

Je crois au schéma en étoile.

Deuxième paragraphe.

## la-scene
type: vécu
sujets: qualité

J'ai vu des surfaces impossibles.
"""


def test_the_shipped_notebook_is_valid() -> None:
    load_positions()


def test_parse() -> None:
    first, second = parse_positions(NOTEBOOK)
    assert (first.id, first.type) == ("schema-en-etoile", "conviction")
    assert first.topics == ["modélisation", "data warehouse"]
    assert first.text == "Je crois au schéma en étoile.\n\nDeuxième paragraphe."
    assert second.type == "vécu"


@pytest.mark.parametrize(
    "broken",
    [
        NOTEBOOK.replace("la-scene", "schema-en-etoile"),
        NOTEBOOK.replace("type: vécu", "type: humeur"),
        NOTEBOOK.replace("sujets: qualité\n", ""),
    ],
)
def test_a_malformed_notebook_raises(broken: str) -> None:
    with pytest.raises(ValueError):
        parse_positions(broken)


@pytest.mark.parametrize(
    ("told", "offered"),
    [
        ("2026-10-22", {"schema-en-etoile": "2026-10-22"}),  # 60 days: still resting
        ("2026-10-21", {"schema-en-etoile": "2026-10-21", "la-scene": "2026-10-21"}),
        ("2026-12-21", {"schema-en-etoile": None, "la-scene": None}),  # the replayed day itself
    ],
)
def test_a_scene_rests_but_a_conviction_does_not(told: str, offered: dict[str, str | None]) -> None:
    used = ["schema-en-etoile", "la-scene"]
    index = KnowledgeIndex(articles=[KnownArticle(date=told, title="T", positions=used)])
    result = offer_positions(parse_positions(NOTEBOOK), index, before="2026-12-21")
    assert {p.id: p.last_used for p in result} == offered


def test_no_scene_without_an_index() -> None:
    result = offer_positions(parse_positions(NOTEBOOK), KnowledgeIndex(), before="2026-12-21")
    assert [p.id for p in result] == ["schema-en-etoile"]


def _artifact(positions: list[str], body: str = "Corps.") -> str:
    fm = {"title": "T", "date": "2026-12-21", "themes": ["Data"], "positions": positions}
    article = {"theme": "Data", "frontmatter": fm, "body": body, "linkedin": "p"}
    return json.dumps({**article, "image_prompt": "owl"})


def test_an_unknown_position_is_retried_then_dropped(clock) -> None:  # type: ignore[no-untyped-def]
    known = OfferedPosition(id="connue", type="conviction", topics=["x"], text="Je crois.")
    runner = FakeGenerateRunner(outputs=[_artifact(["connue", "inventee"])])
    context = AssembledContext(sources=[], positions=[known])
    ctx = StepContext("R", "2026-12-21", clock, bind("R"), {"context": context})
    result = GenerateStep(runner=runner, content_repo=FakeContentRepository()).run(ctx)
    assert len(runner.calls) == 2 and "inventee" in runner.calls[1][0]
    assert 'positions: ["connue"]' in render_post(result.payload["article"])


def test_an_article_without_position_has_no_such_key() -> None:
    article = GeneratedArticle.model_validate_json(_artifact([]))
    assert "positions" not in render_post(article)


def test_style_is_measured() -> None:
    body = (
        "# T\n\nMon équipe l'a vu. « Je cite. »\n\n### Un\n\nC'est précieux. Et chez vous ?\n\n"
        "---\n\n## Sources\n\n1. [A](https://a.io)\n"
    )
    style = measure_style(GeneratedArticle.model_validate_json(_artifact([], body)))
    assert style["bannedPhrases"] == ["c'est précieux", "et chez vous"]
    assert (style["sources"], style["headings"], style["questionEnding"]) == (1, 1, True)
    assert style["unbackedFirstPerson"] == 1  # the quoted « Je » is someone else's
    backed = GeneratedArticle.model_validate_json(_artifact(["x"], body))
    assert measure_style(backed)["unbackedFirstPerson"] == 0
