"""The author's own mail about a daily run."""

from __future__ import annotations

from datetime import datetime

import pytest

from minion.config import (
    IMAGEN_FALLBACK_WARNING,
    INTAKE_UNAVAILABLE_WARNING,
    NOTEBOOK_MAX_SOURCES,
    PARIS_TZ,
    PODCAST_UNAVAILABLE_WARNING,
)
from minion.generate.models import (
    ArticleFrontmatter,
    AssembledContext,
    ContextSource,
    GeneratedArticle,
)
from minion.ingest.models import ScrapedSource, SourceOutcome, SourceSet
from minion.models import Run, RunStatus, RunStep, StepName
from minion.notify import message
from minion.notify.ports import Email
from minion.podcast.models import PodcastArtifact
from minion.steps.fiches import FICHE_PARTIAL_FAILURE_WARNING

DATE = "2026-06-01"
T0 = datetime(2026, 6, 1, 6, 0, tzinfo=PARIS_TZ)
T1 = datetime(2026, 6, 1, 6, 4, 12, tzinfo=PARIS_TZ)

_ARTICLE = GeneratedArticle(
    theme="ai",
    frontmatter=ArticleFrontmatter(title="T", date=DATE, themes=["IA"]),
    body="body",
    linkedin="Share-worthy LinkedIn post text.",
    image_prompt="prompt",
)


def _run(
    status: RunStatus,
    *,
    steps: list[RunStep] | None = None,
    error: str | None = None,
    cost_usd: float | None = None,
    tokens: int | None = None,
    started_at: datetime | None = T0,
    ended_at: datetime | None = T1,
) -> Run:
    return Run(
        run_id="01ARZ3NDEKTSV4RRFFQ69G5FAV",
        date=DATE,
        status=status,
        started_at=started_at,
        ended_at=ended_at,
        error=error,
        cost_usd=cost_usd,
        tokens=tokens,
        steps=steps or [],
    )


def build_message(run: Run, data: dict[str, object]) -> tuple[str, str]:
    email: Email = message.build_message(run, data)
    return email.subject, email.body.replace("\u00a0", " ")


def _github_success() -> RunStep:
    return RunStep(name=StepName.github, status=RunStatus.success, started_at=T0, ended_at=T1)


def test_a_published_edition_comes_with_the_authors_tools() -> None:
    run = _run(RunStatus.success, steps=[_github_success()], cost_usd=0.42, tokens=1200)
    subject, body = build_message(run, {"article": _ARTICLE})
    assert subject == "Coulisses du 1er juin : édition en ligne"
    assert "Lundi 1er juin" in body
    assert f"articles/{DATE}/" in body
    assert "Share-worthy LinkedIn post text." in body
    assert "0.42 $" in body and "1200 tokens" in body
    assert "4m12s" in body
    assert "runId%3D%2201ARZ3NDEKTSV4RRFFQ69G5FAV%22" in body  # logs link, URL-encoded
    assert "Pour relancer" not in body


def test_failure_before_the_article_says_so_first_and_how_to_replay() -> None:
    steps = [
        RunStep(name=StepName.gmail, status=RunStatus.success, started_at=T0, ended_at=T0),
        RunStep(
            name=StepName.generate,
            status=RunStatus.failure,
            started_at=T0,
            ended_at=T1,
            error="boom",
        ),
    ]
    subject, body = build_message(
        _run(RunStatus.failure, steps=steps, error="generate: boom <x>"), {}
    )
    assert subject == "Échec : pas d'édition ce matin"
    assert "L&#x27;écriture de l&#x27;article a échoué." in body
    assert "generate: boom &lt;x&gt;" in body
    assert f"just run-cloud {DATE}" in body
    assert "Post LinkedIn" not in body and f"articles/{DATE}/" not in body


def test_an_article_that_could_not_be_published_keeps_its_post_but_has_no_link() -> None:
    steps = [
        RunStep(name=StepName.generate, status=RunStatus.success, started_at=T0, ended_at=T0),
        RunStep(
            name=StepName.github,
            status=RunStatus.failure,
            started_at=T0,
            ended_at=T1,
            error="commit failed",
        ),
    ]
    run = _run(RunStatus.failure, steps=steps, error="github: commit failed")
    subject, body = build_message(run, {"article": _ARTICLE})
    assert subject == "Échec : édition écrite, mais pas publiée"
    assert "Share-worthy LinkedIn post text." in body
    assert f"articles/{DATE}/" not in body


@pytest.mark.parametrize(
    ("warning", "short"),
    [
        (IMAGEN_FALLBACK_WARNING, "sans image"),
        (PODCAST_UNAVAILABLE_WARNING, "sans audio"),
        (FICHE_PARTIAL_FAILURE_WARNING, "fiches incomplètes"),
        (INTAKE_UNAVAILABLE_WARNING, "archive indisponible"),
        ("something_new", "avec un avertissement"),
    ],
)
def test_a_warning_shows_in_the_subject_and_the_body(warning: str, short: str) -> None:
    run = _run(RunStatus.success_with_warnings, steps=[_github_success()], error=warning)
    subject, body = build_message(run, {"article": _ARTICLE})
    assert subject == f"Coulisses du 1er juin : édition en ligne, {short}"
    if warning == "something_new":
        assert warning in body


def test_a_letter_that_did_not_leave_is_reported() -> None:
    run = _run(RunStatus.success, steps=[_github_success()])
    email = message.build_message(run, {"article": _ARTICLE}, letter_failed=True)
    assert email.subject.endswith("lettre non envoyée")
    assert "La lettre aux lecteurs n&#x27;est pas partie." in email.body


def test_a_skipped_run_asks_for_nothing() -> None:
    subject, body = build_message(_run(RunStatus.skipped, error="no_sources"), {})
    assert subject == "Nuit calme, pas d'édition ce matin"
    assert "Coût" not in body and "Pour relancer" not in body


def test_body_is_a_complete_html_document() -> None:
    run = _run(RunStatus.success, steps=[_github_success()])
    _subject, body = build_message(run, {"article": _ARTICLE})
    assert body.startswith("<!doctype html>")
    assert "<html" in body and "</html>" in body


def test_linkedin_text_is_html_escaped() -> None:
    dangerous = ArticleFrontmatter(title="T", date=DATE, themes=["IA"])
    article = GeneratedArticle(
        theme="ai",
        frontmatter=dangerous,
        body="body",
        linkedin="<script>alert(1)</script> & <b>bold</b>",
        image_prompt="prompt",
    )
    run = _run(RunStatus.success, steps=[_github_success()])
    _subject, body = build_message(run, {"article": article})
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_shows_source_count_when_sources_present() -> None:
    sources = SourceSet(
        sources=[
            *(ScrapedSource(url=f"https://a.io/{i}", outcome=SourceOutcome.ok) for i in range(40)),
            *(
                ScrapedSource(url=f"https://b.io/{i}", outcome=SourceOutcome.paywalled)
                for i in range(17)
            ),
            *(
                ScrapedSource(url=f"https://c.io/{i}", outcome=SourceOutcome.failed)
                for i in range(43)
            ),
        ]
    )
    run = _run(RunStatus.success, steps=[_github_success()])
    _subject, body = build_message(run, {"article": _ARTICLE, "sources": sources})
    assert "Sources : 40 OK / 100 (17 payantes, 43 échouées)" in body


def test_no_source_count_when_sources_absent() -> None:
    run = _run(RunStatus.failure, error="gmail: boom")
    _subject, body = build_message(run, {})
    assert "Sources :" not in body


def test_share_linkedin_button_only_when_published() -> None:
    published = _run(RunStatus.success, steps=[_github_success()])
    _subject, body = build_message(published, {"article": _ARTICLE})
    assert "linkedin.com/sharing/share-offsite" in body

    steps = [
        RunStep(
            name=StepName.github,
            status=RunStatus.failure,
            started_at=T0,
            ended_at=T1,
            error="commit failed",
        )
    ]
    not_published = _run(RunStatus.failure, steps=steps, error="github: commit failed")
    _subject, body = build_message(not_published, {"article": _ARTICLE})
    assert "linkedin.com/sharing/share-offsite" not in body


def test_podcast_link_shown_when_episode_available() -> None:
    run = _run(RunStatus.success, steps=[_github_success()])
    episode = PodcastArtifact(
        date=DATE, title="T", audio_url="https://storage.googleapis.com/bucket/2026-06-01.mp3"
    )
    _subject, body = build_message(run, {"article": _ARTICLE, "podcast": episode})
    assert "Écouter l&#x27;épisode" in body
    assert "https://storage.googleapis.com/bucket/2026-06-01.mp3" in body


def test_no_podcast_section_when_absent() -> None:
    run = _run(RunStatus.success, steps=[_github_success()])
    _subject, body = build_message(run, {"article": _ARTICLE})
    assert "Écouter l&#x27;épisode" not in body


def test_no_podcast_section_when_unavailable() -> None:
    run = _run(RunStatus.success, steps=[_github_success()])
    episode = PodcastArtifact(date=DATE, title="T", audio_url="")
    _subject, body = build_message(run, {"article": _ARTICLE, "podcast": episode})
    assert "Écouter l&#x27;épisode" not in body


def test_sources_section_lists_cited_read_and_excluded_sources() -> None:
    tracked = "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fpola.rs%2Fposts%2Fpolars-2/1/abc"
    sources = SourceSet(
        sources=[
            ScrapedSource(url=tracked, outcome=SourceOutcome.ok, title="Polars 2.0", markdown="m"),
            ScrapedSource(
                url="https://b.io/x", outcome=SourceOutcome.ok, title="Read", markdown="m"
            ),
            ScrapedSource(
                url="https://c.io/dup", outcome=SourceOutcome.ok, title="Dup", markdown="m"
            ),
            ScrapedSource(url="https://pay.io/p", outcome=SourceOutcome.paywalled),
            ScrapedSource(url="https://down.io/d", outcome=SourceOutcome.failed),
        ]
    )
    context = AssembledContext(
        sources=[
            ContextSource(url=tracked, title="Polars 2.0", markdown="m", theme_hint="Data"),
            ContextSource(url="https://b.io/x", title="Read", markdown="m", theme_hint="IA"),
        ]
    )
    article = _ARTICLE.model_copy(update={"body": f"Texte [[1]({tracked})]"})
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {"article": article, "sources": sources, "context": context},
    )
    cited = body.index("Citées dans l&#x27;article (1)")
    read = body.index("Lues par Claude, non citées (1)")
    excluded = body.index("Écartées avant Claude (2)")
    assert cited < body.index("Polars 2.0") < read < body.index(">Read<") < excluded
    assert "pola.rs · Data" in body  # tracked link shows the real target host
    assert "Dup</a>" in body and "doublon ou plafond IA" in body
    assert "pay.io</a>" in body and "payante" in body
    assert "down.io" not in body  # failed scrapes are not worth picking from


def test_covered_source_says_when_it_was_covered() -> None:
    url = "https://c.io/again"
    source = ScrapedSource(url=url, outcome=SourceOutcome.ok, title="Again", markdown="m")
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {
            "article": _ARTICLE,
            "sources": SourceSet(sources=[source]),
            "context": AssembledContext(sources=[]),
            "covered": {url: "2026-05-12"},
        },
    )
    assert "déjà traitée le 2026-05-12" in body


def _podcast(cited_urls: list[str]) -> PodcastArtifact:
    return PodcastArtifact(
        date=DATE, title="Ep", audio_url="https://x.io/ep.mp3", cited_urls=cited_urls
    )


def test_podcast_citations_follow_the_article_ones() -> None:
    sources = SourceSet(
        sources=[
            ScrapedSource(
                url="https://a.io/1", outcome=SourceOutcome.ok, title="Art", markdown="m"
            ),
            ScrapedSource(
                url="https://p.io/2", outcome=SourceOutcome.ok, title="Pod", markdown="m"
            ),
        ]
    )
    context = AssembledContext(
        sources=[ContextSource(url="https://a.io/1", title="Art", markdown="m", theme_hint="IA")]
    )
    article = _ARTICLE.model_copy(update={"body": "Texte [[1](https://a.io/1)]"})
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {
            "article": article,
            "sources": sources,
            "context": context,
            "podcast": _podcast(["https://p.io/2", "https://a.io/1"]),
        },
    )
    article_group = body.index("Citées dans l&#x27;article (1)")
    podcast_group = body.index("Citées dans le podcast (2)")
    assert article_group < podcast_group < body.index(">Pod<")
    assert "aussi dans l&#x27;article" in body


def test_podcast_citation_of_a_syndicated_copy_is_the_article_source() -> None:
    copies = ["https://t.io/dev/1", "https://t.io/ai/2", "https://t.io/data/3"]
    sources = SourceSet(
        sources=[
            ScrapedSource(url=u, outcome=SourceOutcome.ok, title="Same Post", markdown="m")
            for u in copies
        ]
    )
    context = AssembledContext(
        sources=[ContextSource(url=copies[1], title="Same Post", markdown="m", theme_hint="Data")]
    )
    article = _ARTICLE.model_copy(update={"body": f"Texte [[1]({copies[1]})]"})
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {
            "article": article,
            "sources": sources,
            "context": context,
            "podcast": _podcast([copies[0], copies[2]]),
        },
    )
    assert "Citées dans le podcast (1)" in body
    assert "aussi dans l&#x27;article" in body
    assert "Pour un notebook Gemini (1 lien" in body


def test_no_podcast_group_without_citations() -> None:
    sources = SourceSet(
        sources=[ScrapedSource(url="https://a.io/1", outcome=SourceOutcome.ok, title="A")]
    )
    _, body = build_message(_run(RunStatus.success), {"sources": sources, "podcast": _podcast([])})
    assert "Citées dans le podcast" not in body


def test_copy_block_lists_unwrapped_unique_links_without_excluded_ones() -> None:
    tracked = "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fpola.rs%2Fposts%2Fpolars-2/1/abc"
    sources = SourceSet(
        sources=[
            ScrapedSource(url=tracked, outcome=SourceOutcome.ok, title="Polars", markdown="m"),
            ScrapedSource(
                url="https://p.io/2", outcome=SourceOutcome.ok, title="Pod", markdown="m"
            ),
            ScrapedSource(url="https://pay.io/p", outcome=SourceOutcome.paywalled),
        ]
    )
    context = AssembledContext(
        sources=[ContextSource(url=tracked, title="Polars", markdown="m", theme_hint="Data")]
    )
    article = _ARTICLE.model_copy(update={"body": f"Texte [[1]({tracked})]"})
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {
            "article": article,
            "sources": sources,
            "context": context,
            "podcast": _podcast(["https://p.io/2", tracked]),
        },
    )
    block = body[body.index("Pour un notebook Gemini (2 liens)") :]
    assert "https://pola.rs/posts/polars-2<br>https://p.io/2</div>" in block
    assert "tracking.tldrnewsletter.com" not in block
    assert "pay.io" not in block


def test_copy_block_is_capped_and_keeps_cited_links_first() -> None:
    total = NOTEBOOK_MAX_SOURCES + 5
    urls = [f"https://s{i}.io/a" for i in range(total)]
    sources = SourceSet(
        sources=[
            ScrapedSource(url=u, outcome=SourceOutcome.ok, title=u, markdown="m") for u in urls
        ]
    )
    context = AssembledContext(
        sources=[ContextSource(url=u, title=u, markdown="m", theme_hint="Data") for u in urls]
    )
    article = _ARTICLE.model_copy(update={"body": f"Texte [[1]({urls[-1]})]"})
    _, body = build_message(
        _run(RunStatus.success, steps=[_github_success()]),
        {
            "article": article,
            "sources": sources,
            "context": context,
            "podcast": _podcast([urls[-2]]),
        },
    )
    start = body.index(f"Pour un notebook Gemini ({NOTEBOOK_MAX_SOURCES} liens sur {total},")
    block = body[start : body.index("https://console.cloud")]
    assert block.count("https://") == NOTEBOOK_MAX_SOURCES
    assert f"{urls[-1]}<br>{urls[-2]}<br>{urls[0]}<br>" in block
    assert urls[-3] not in block


def test_no_sources_section_without_a_source_set() -> None:
    _, body = build_message(_run(RunStatus.failure), {})
    assert "Sources du jour" not in body
