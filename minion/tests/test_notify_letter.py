"""The readers' letter, and the layout helpers it relies on."""

from __future__ import annotations

import re

import pytest

from minion.digest.models import PublishedArticle
from minion.digest.week import Week
from minion.generate.models import ArticleFrontmatter, GeneratedArticle
from minion.notify.layout import inline, plain
from minion.notify.letter import build_daily_letter, build_weekly_letter
from minion.notify.moon import moon
from minion.podcast.models import PodcastArtifact
from minion.publish.models import ImageArtifact

DATE = "2026-12-26"
TRACKED = "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fpola.rs%2Fposts%3Futm_source=x/1/ab"
BODY = f"""# Le titre

Un `docker run` [rassure]({TRACKED}) [[1]({TRACKED})]. Vraiment ?

### Première partie

Texte de la première partie.

### Passé entre les mailles

Un reste.

## Aussi dans la veille

### [Une brève]({TRACKED})

Le texte de la brève.

---

## Sources

1. [Source]({TRACKED})
"""
EPISODE = PodcastArtifact(
    date=DATE, title="Ep", audio_url="https://x.io/ep.mp3", duration_seconds=875
)


def _article(positions: list[str] | None = None) -> GeneratedArticle:
    return GeneratedArticle(
        theme="Data",
        frontmatter=ArticleFrontmatter(
            title="Un titre <fort>", date=DATE, themes=["Data"], positions=positions or []
        ),
        body=BODY,
        linkedin="Brouillon LinkedIn.",
        image_prompt="prompt",
    )


def test_daily_letter_invites_to_read_the_edition() -> None:
    image = ImageArtifact(filename="x.png", png=b"png")
    email = build_daily_letter(DATE, _article(), image, EPISODE)
    assert email.subject == "Un titre <fort>"
    assert "Un titre &lt;fort&gt;" in email.body
    assert "Samedi 26 décembre" in email.body
    assert "Première partie" in email.body and "Passé entre les mailles" not in email.body
    assert "Texte de la première partie." not in email.body  # read on the site
    assert "Une brève" in email.body and "pola.rs" in email.body
    assert "/articles/2026-12-26/" in email.body and "https://x.io/ep.mp3" in email.body
    assert "15 min d&#x27;écoute" in email.body


def test_the_letter_holds_nothing_meant_for_the_author() -> None:
    email = build_daily_letter(DATE, _article(), None, EPISODE)
    for private in ("LinkedIn", "console.cloud", "Coulisses", "coulisses", "Gemini", "Coût"):
        assert private not in email.body
    assert "tracking.tldrnewsletter.com" not in email.body and "utm_" not in email.body
    assert "[[" not in email.body


def test_every_picture_shown_is_attached_and_none_is_a_data_uri() -> None:
    for image in (
        None,
        ImageArtifact(filename="x.png", png=b""),
        ImageArtifact(filename="x.png", png=b"p"),
    ):
        email = build_daily_letter(DATE, _article(), image)
        shown = set(re.findall(r'src="cid:([^"]+)"', email.body))
        assert shown == {i.cid for i in email.images}
        assert ("illustration" in shown) is bool(image and image.png)
        assert "data:" not in email.body


def test_no_listen_button_without_an_episode() -> None:
    assert "écoute" not in build_daily_letter(DATE, _article()).body


def test_the_ai_statement_mentions_the_positions_only_when_there_are_some() -> None:
    assert "prises de position" not in build_daily_letter(DATE, _article()).body
    assert "prises de position" in build_daily_letter(DATE, _article(["x"])).body


def test_weekly_letter_lists_the_editions_of_the_week() -> None:
    day = PublishedArticle(
        date="2026-12-21", url="https://s.io/a", title="Lundi, donc", themes=["Data"], body="b"
    )
    email = build_weekly_letter(Week.parse("2026-W52"), _article(), None, EPISODE, [day])
    assert email.subject == "La semaine : Un titre <fort>"
    assert "Semaine du 21 au 27 décembre" in email.body
    assert "Lundi, donc" in email.body and "/digests/2026-w52/" in email.body


def test_inline_refuses_anything_but_web_links() -> None:
    assert inline("[a](javascript:alert) <b>") == "a &lt;b&gt;"
    assert plain("**gras** et `code` [lien](https://a.io) [[2](https://a.io)]") == (
        "gras et code lien"
    )


@pytest.mark.parametrize(
    ("date", "phase"),
    [("2026-12-09", "🌑"), ("2026-12-17", "🌓"), ("2026-12-24", "🌕"), ("2026-12-26", "🌖")],
)
def test_moon(date: str, phase: str) -> None:
    assert moon(date) == phase
