"""The weekly digest: the week, its context, the sequence, the spec and the CLI."""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import pytest
from click.testing import CliRunner

from minion import cli, config
from minion.clock import FrozenClock
from minion.digest.assemble import build_context, select_uncovered
from minion.digest.fakes import FakeDigestRunner
from minion.digest.message import build_digest_message
from minion.digest.pipeline import DigestError, DigestPipeline, DigestResult
from minion.digest.week import Week
from minion.generate.models import GeneratedArticle
from minion.intake.fakes import FakeIntakeArchive
from minion.intake.models import IntakeRecord, IntakeSource
from minion.knowledge.fakes import FakeKnowledgeBase
from minion.knowledge.models import KnowledgeIndex, KnownArticle, KnownFiche
from minion.knowledge.ports import KnowledgeError
from minion.logging import bind
from minion.notify.fakes import FakeNotifier
from minion.podcast.fakes import FakeAudioStorage, FakeAudioSynthesizer, FakeScriptWriter
from minion.podcast.ports import AudioOverviewResult, PodcastGenerationError, ScriptTurn
from minion.publish.fakes import FakeContentRepository, FakeImageGenerator, FakePromptRewriter
from minion.publish.local import LocalContentRepository
from minion.steps.podcast import PodcastStep
from minion.steps.publish import ImagenStep

W51 = Week.parse("2026-W51")
MONDAY_URL = config.ARTICLE_URL_TEMPLATE.format(date="2026-12-14")
LOG = bind("test", step="digest")


def _source(url: str, title: str, *, weight: float = 1.0, hint: str = "Data") -> IntakeSource:
    return IntakeSource(url=url, title=title, theme_hint=hint, weight=weight, excerpt="excerpt")


INDEX = KnowledgeIndex(
    articles=[
        KnownArticle(date=d, title=f"Article {d}", themes=["Data"], body="corps")
        for d in ("2026-12-13", "2026-12-14", "2026-12-16", "2026-12-20")
    ],
    fiches=[
        KnownFiche(
            slug="cited",
            date="2026-12-14",
            title="A cited story about lakes",
            url="https://ex.com/cited",
            used_in=["2026-12-14"],
            digest="résumé",
        )
    ],
)
RECORDS = [
    IntakeRecord(
        date="2026-12-14",
        sources=[
            _source("https://ex.com/cited", "A cited story about lakes"),
            _source("https://ex.com/once", "Something seen only once", weight=9.0),
            _source("https://ex.com/twice", "The story everyone sent around"),
        ],
    ),
    IntakeRecord(
        date="2026-12-16",
        sources=[_source("https://other.com/x", "The story everyone sent around")],
    ),
]


def _output(body_extra: str = "", **overrides: object) -> str:
    body = (
        "# L'idée de la semaine\n\nCette semaine, "
        f"[ce que je racontais lundi]({MONDAY_URL}) se confirme "
        f"[[1](https://ex.com/cited)].{body_extra}\n\n"
        "---\n\n## Sources\n\n1. [A cited story about lakes](https://ex.com/cited)\n"
    )
    return json.dumps(
        {
            "theme": "Data",
            "frontmatter": {
                "title": "L'idée de la semaine",
                "date": "2026-12-18",
                "themes": ["Data"],
            },
            "body": body,
            "linkedin": "Post.",
            "image_prompt": "the owl mascot",
            **overrides,
        }
    )


def _pipeline(
    clock: FrozenClock,
    repo: FakeContentRepository,
    *outputs: str,
    writer: FakeScriptWriter | None = None,
    archive: FakeIntakeArchive | None = None,
    index: KnowledgeIndex = INDEX,
) -> DigestPipeline:
    return DigestPipeline(
        knowledge=FakeKnowledgeBase(index),
        archive=archive or FakeIntakeArchive({r.date: r for r in RECORDS}),
        runner=FakeDigestRunner(list(outputs)),
        content_repo=repo,
        imagen=ImagenStep(
            image_generator=FakeImageGenerator([b"png"]), prompt_rewriter=FakePromptRewriter()
        ),
        podcast=PodcastStep(
            script_writer=writer or FakeScriptWriter([[ScriptTurn(speaker="A", text="Bonjour")]]),
            audio_synthesizer=FakeAudioSynthesizer(
                [
                    AudioOverviewResult(
                        audio_bytes=b"mp3", content_type="audio/mpeg", duration_seconds=60
                    )
                ]
            ),
            audio_storage=FakeAudioStorage(["https://audio.example/2026-w51.mp3"]),
            content_repo=repo,
            sleep=lambda _: None,
        ),
        clock=clock,
        sleep=lambda _: None,
    )


# ── The week ─────────────────────────────────────────────────────────────────────────────


def test_week_runs_monday_to_sunday() -> None:
    assert (W51.key, W51.start, W51.end) == ("2026-w51", "2026-12-14", "2026-12-20")
    assert len(W51.days) == 7
    assert Week.containing(dt.date(2026, 12, 20)) == W51


def test_iso_year_differs_from_the_calendar_year() -> None:
    assert Week.containing(dt.date(2027, 1, 1)).key == "2026-w53"


@pytest.mark.parametrize("value", ["2026-51", "2026-W54", "W51", "2026-W00"])
def test_bad_weeks_are_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        Week.parse(value)


@pytest.mark.parametrize(
    ("week", "label"),
    [
        ("2026-W52", "semaine du 21 au 27 décembre"),
        ("2026-W53", "semaine du 28 décembre au 3 janvier"),
        ("2027-W09", "semaine du 1er au 7 mars"),
    ],
)
def test_week_label(week: str, label: str) -> None:
    assert Week.parse(week).label == label


# ── The context ──────────────────────────────────────────────────────────────────────────


def test_uncovered_sources_are_merged_across_days_and_ranked_by_recurrence() -> None:
    uncovered = select_uncovered(RECORDS, INDEX, W51)
    assert [(s.url, s.days) for s in uncovered] == [
        ("https://ex.com/twice", 2),  # same title from another domain, two days
        ("https://ex.com/once", 1),  # heavier, but seen once
    ]


def test_uncovered_sources_are_capped_and_ai_stays_a_minority() -> None:
    sources = [
        _source(f"https://ex.com/{i}", f"Unique headline number {i}", hint=hint)
        for i, hint in enumerate(["IA"] * 100 + ["Data"] * 100)
    ]
    uncovered = select_uncovered([IntakeRecord(date=W51.start, sources=sources)], INDEX, W51)
    assert len(uncovered) == config.DIGEST_MAX_UNCOVERED
    assert any(s.theme_hint == "Data" for s in uncovered)


def test_context_holds_only_the_week() -> None:
    context = build_context(W51, INDEX, RECORDS)
    assert [a.date for a in context.articles] == ["2026-12-14", "2026-12-16", "2026-12-20"]
    assert [s.url for s in context.published_sources] == ["https://ex.com/cited"]


# ── The sequence ─────────────────────────────────────────────────────────────────────────


def _committed(repo: FakeContentRepository) -> dict[str, bytes]:
    return {path: content for call in repo.calls for path, content in call.files}


def test_digest_publishes_article_then_episode(
    clock: FrozenClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(config.PODCAST_ENABLED_ENV_VAR, "true")
    repo = FakeContentRepository()
    writer = FakeScriptWriter([[ScriptTurn(speaker="A", text="Bonjour")]])
    result = _pipeline(clock, repo, _output(), writer=writer).run(W51, "r", LOG)

    files = _committed(repo)
    assert list(files) == [
        "site/public/images/2026-w51.png",
        "site/src/content/digests/2026-w51.md",
        "linkedin/2026-w51.md",
        "site/src/content/podcasts/2026-w51.md",
    ]
    markdown = files["site/src/content/digests/2026-w51.md"].decode()
    # The date is the week's end whatever the model answered.
    assert "date: 2026-12-20\nstart: 2026-12-14\nend: 2026-12-20\n" in markdown
    assert "sources: 1\nimage: 2026-w51.png\n" in markdown
    assert MONDAY_URL in markdown
    assert result.episode is not None and result.episode.audio_url.endswith("2026-w51.mp3")
    assert result.article is not None
    assert result.episode.title == (
        f"{result.article.frontmatter.title} (semaine du 14 au 20 décembre)"
    )
    assert result.warnings == []
    # The episode follows the digest: its text is in the brief, its cited sources come first.
    assert "Cette semaine" in writer.briefs[0]
    assert writer.calls[0][0][0].url == "https://ex.com/cited"
    assert writer.calls[0][0][0].markdown == "résumé"


def test_a_failed_episode_leaves_the_article_published(
    clock: FrozenClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(config.PODCAST_ENABLED_ENV_VAR, "true")
    repo = FakeContentRepository()
    writer = FakeScriptWriter([PodcastGenerationError("down")])
    result = _pipeline(clock, repo, _output(), writer=writer).run(W51, "r", LOG)
    assert "site/src/content/digests/2026-w51.md" in _committed(repo)
    assert result.warnings == [config.PODCAST_UNAVAILABLE_WARNING]


def test_validation_errors_are_fed_back(clock: FrozenClock) -> None:
    pipeline = _pipeline(clock, FakeContentRepository(), "not json", _output())
    result = pipeline.run(W51, "r", LOG)
    assert result.article is not None
    assert isinstance(pipeline.runner, FakeDigestRunner)
    assert pipeline.runner.calls[0][1] == []
    assert pipeline.runner.calls[1][1] != []


def test_the_first_person_comes_from_the_notebook_without_its_lived_scenes(
    clock: FrozenClock,
) -> None:
    offered = build_context(W51, INDEX, []).positions
    assert offered and all(p.type != "vécu" for p in offered)
    data = json.loads(_output())
    data["frontmatter"]["positions"] = [offered[0].id, "inventée"]
    repo = FakeContentRepository()
    _pipeline(clock, repo, json.dumps(data)).run(W51, "r", LOG)
    markdown = _committed(repo)["site/src/content/digests/2026-w51.md"].decode()
    assert f'positions: ["{offered[0].id}"]' in markdown


def test_an_unusable_digest_publishes_nothing(clock: FrozenClock) -> None:
    repo = FakeContentRepository()
    with pytest.raises(DigestError):
        _pipeline(clock, repo, "not json").run(W51, "r", LOG)
    assert repo.calls == []


def test_a_link_outside_the_week_is_unlinked_not_fatal(clock: FrozenClock) -> None:
    stray = config.ARTICLE_URL_TEMPLATE.format(date="2026-12-13")
    repo = FakeContentRepository()
    _pipeline(clock, repo, _output(f" Et [dimanche dernier]({stray}).")).run(W51, "r", LOG)
    markdown = _committed(repo)["site/src/content/digests/2026-w51.md"].decode()
    assert stray not in markdown
    assert "dimanche dernier" in markdown


def test_a_thin_week_is_skipped(clock: FrozenClock) -> None:
    repo = FakeContentRepository()
    thin = KnowledgeIndex(articles=INDEX.articles[:2])
    assert _pipeline(clock, repo, _output(), index=thin).run(W51, "r", LOG).article is None
    assert repo.calls == []


def test_an_unreadable_archive_is_a_warning(clock: FrozenClock) -> None:
    archive = FakeIntakeArchive(fail=True)
    result = _pipeline(clock, FakeContentRepository(), _output(), archive=archive).run(
        W51, "r", LOG
    )
    assert result.article is not None
    assert result.warnings == [config.INTAKE_UNAVAILABLE_WARNING]


def test_an_unavailable_index_is_fatal(clock: FrozenClock) -> None:
    pipeline = _pipeline(clock, FakeContentRepository(), _output())
    pipeline.knowledge = FakeKnowledgeBase(fail=True)
    with pytest.raises(KnowledgeError):
        pipeline.run(W51, "r", LOG)


# ── The email ────────────────────────────────────────────────────────────────────────────


def test_message_covers_every_outcome() -> None:
    article = GeneratedArticle.model_validate_json(_output())
    email = build_digest_message(
        W51, DigestResult(W51, article=article, warnings=[config.PODCAST_UNAVAILABLE_WARNING])
    )
    assert email.subject == (
        "Coulisses de la semaine du 14 au 20 décembre : condensé en ligne, sans audio"
    )
    assert "/digests/2026-w51/" in email.body and "Post." in email.body
    email = build_digest_message(W51, DigestResult(W51))
    assert email.subject == "Semaine courte, pas de condensé"
    email = build_digest_message(W51, None, "boom <x>")
    assert email.subject == "Échec : pas de condensé cette semaine"
    assert "boom &lt;x&gt;" in email.body and "just digest-cloud 2026-W51" in email.body


@pytest.mark.parametrize("fail_times", [0, 1])
def test_a_published_digest_sends_the_letter_then_the_authors_mail(
    clock: FrozenClock, monkeypatch: pytest.MonkeyPatch, fail_times: int
) -> None:
    notifier = FakeNotifier(fail_times=fail_times)
    monkeypatch.setattr(
        cli,
        "build_digest_pipeline",
        lambda *_: _pipeline(clock, FakeContentRepository(), _output()),
    )
    monkeypatch.setattr(cli, "build_notifier", lambda: notifier)
    result = CliRunner().invoke(cli.cli, ["digest", "--week", "2026-W51"])
    assert result.exit_code == 0
    letter, backstage = notifier.sent
    assert letter.subject == "La semaine : L'idée de la semaine"
    assert [i.cid for i in letter.images] == ["hibou", "illustration"]
    assert "Article 2026-12-14" in letter.body
    assert backstage.subject.startswith("Coulisses de la semaine du 14 au 20 décembre")
    assert backstage.subject.endswith("lettre non envoyée") is bool(fail_times)


# ── The spec ─────────────────────────────────────────────────────────────────────────────

SPEC = Path(__file__).resolve().parents[1] / ".claude" / "commands" / "digest.md"


def test_spec_agrees_with_the_code() -> None:
    spec = SPEC.read_text(encoding="utf-8")
    blocks = re.findall(r"```json\n(.*?)```", spec, re.DOTALL)
    assert set(json.loads(blocks[0])) == {
        *build_context(W51, INDEX, []).model_dump(),
        "feedback",
    }
    assert GeneratedArticle.model_validate(json.loads(blocks[1]))
    for theme in config.THEME_ALLOWLIST:
        assert f"`{theme}`" in spec
    for cap in (
        config.MAX_LINKEDIN_CHARS,
        config.MAX_IMAGE_PROMPT_CHARS,
        config.WHOLESALE_NGRAM,
        config.MAX_QUOTE_WORDS,
        config.DIGEST_MAX_BACKLINKS,
    ):
        assert re.search(rf"\b{cap}\b", spec), cap


# ── The CLI ──────────────────────────────────────────────────────────────────────────────


def test_dry_run_writes_locally_and_sends_nothing(
    tmp_path: Path, clock: FrozenClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    notifier = FakeNotifier()

    def build(_clock: object, dry_run: Path | None) -> DigestPipeline:
        assert dry_run is not None
        pipeline = _pipeline(clock, FakeContentRepository(), _output())
        pipeline.content_repo = LocalContentRepository(dry_run)
        pipeline.imagen = pipeline.podcast = None
        return pipeline

    monkeypatch.setattr(cli, "build_digest_pipeline", build)
    monkeypatch.setattr(cli, "build_notifier", lambda: notifier)
    args = ["digest", "--week", "2026-W51", "--dry-run", str(tmp_path)]
    result = CliRunner().invoke(cli.cli, args)
    assert result.exit_code == 0
    assert (tmp_path / "site/src/content/digests/2026-w51.md").is_file()
    assert (tmp_path / "linkedin/2026-w51.md").is_file()
    assert notifier.sent == []


def test_a_failed_digest_is_notified_and_exits_nonzero(
    clock: FrozenClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    notifier = FakeNotifier()
    monkeypatch.setattr(
        cli,
        "build_digest_pipeline",
        lambda *_: _pipeline(clock, FakeContentRepository(), "not json"),
    )
    monkeypatch.setattr(cli, "build_notifier", lambda: notifier)
    result = CliRunner().invoke(cli.cli, ["digest", "--week", "2026-W51"])
    assert result.exit_code == 1
    assert [e.subject for e in notifier.sent] == ["Échec : pas de condensé cette semaine"]


def test_a_bad_week_is_refused() -> None:
    assert CliRunner().invoke(cli.cli, ["digest", "--week", "2026-51"]).exit_code != 0


# ── The régie's events ───────────────────────────────────────────────────────────────────


def _digest_events(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pipeline: DigestPipeline, contract, *args: str
) -> tuple[int, list[dict[str, object]], str]:
    """Run `minion digest` with its events sent to a directory, as a dry run is checked. Every
    event found there is held to the contract."""
    spool = tmp_path / "events"
    monkeypatch.setenv("REGIE_EVENTS_DIR", str(spool))
    monkeypatch.setattr(cli, "build_digest_pipeline", lambda *_: pipeline)
    monkeypatch.setattr(cli, "build_notifier", FakeNotifier)
    result = CliRunner().invoke(cli.cli, ["digest", "--week", "2026-W51", *args])
    files = sorted(spool.rglob("*.json"))
    # events/veille/<day>/<run id>/<nnn>-run.json, one line each.
    assert [f.relative_to(spool).parts[:2] for f in files] == [("events", "veille")] * len(files)
    assert [f.name for f in files] == ["000-run.json", "001-run.json"][: len(files)]
    text = "".join(f.read_text(encoding="utf-8") for f in files)
    assert text.count("\n") == len(files)
    found = [json.loads(line) for line in text.splitlines()]
    for event in found:
        contract(event)
    return result.exit_code, found, text


def test_a_dry_run_tells_the_regie_in_a_directory(
    tmp_path: Path, clock: FrozenClock, monkeypatch: pytest.MonkeyPatch, contract
) -> None:
    pipeline = _pipeline(clock, FakeContentRepository(), _output())
    pipeline.content_repo = LocalContentRepository(tmp_path / "out")
    pipeline.imagen = pipeline.podcast = None
    code, (running, ended), _ = _digest_events(
        tmp_path, monkeypatch, pipeline, contract, "--dry-run", str(tmp_path / "out")
    )
    assert code == 0
    assert running["status"] == "running" and running["run_id"] == ended["run_id"]
    assert (ended["job"], ended["where"], ended["trigger"]) == ("digest", "local", "manual")
    assert ended["status"] == "succeeded" and ended["noop"] is False
    assert ended["counts"] == {
        "articles": 3,
        "digests": 1,
        "episodes": 0,
        "warnings": 0,
        "llm_calls": 0,  # the runner is a double here: no call to count
    }


def test_a_failed_digest_tells_one_word(
    tmp_path: Path, clock: FrozenClock, monkeypatch: pytest.MonkeyPatch, contract
) -> None:
    pipeline = _pipeline(clock, FakeContentRepository(), "NOT-AN-ARTICLE")
    code, (_, ended), text = _digest_events(tmp_path, monkeypatch, pipeline, contract)
    assert code == 1
    assert ended["status"] == "failed" and ended["failure"] == {"code": "digest_failed"}
    # The validation errors quote what the model wrote: logs and mail only.
    assert "NOT-AN-ARTICLE" not in text and "validation" not in text


def test_a_thin_week_tells_a_skip(
    tmp_path: Path, clock: FrozenClock, monkeypatch: pytest.MonkeyPatch, contract
) -> None:
    thin = KnowledgeIndex(articles=INDEX.articles[:2])
    pipeline = _pipeline(clock, FakeContentRepository(), _output(), index=thin)
    code, (_, ended), _ = _digest_events(tmp_path, monkeypatch, pipeline, contract)
    assert code == 0
    assert (ended["status"], ended["noop"], ended["failure"]) == ("skipped", True, None)
    assert ended["counts"]["digests"] == 0
