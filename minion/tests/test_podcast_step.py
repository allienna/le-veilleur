"""PodcastStep: happy path, disabled flag, no sources, and every best-effort failure mode."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pytest

from minion import config
from minion.clock import FrozenClock
from minion.config import PARIS_TZ
from minion.ingest.models import ScrapedSource, SourceOutcome, SourceSet
from minion.logging import bind
from minion.podcast.fakes import FakeAudioStorage, FakeAudioSynthesizer, FakeScriptWriter
from minion.podcast.models import PodcastArtifact
from minion.podcast.ports import (
    AudioOverviewResult,
    AudioSynthesisError,
    AudioUploadError,
    PodcastGenerationError,
    PodcastScriptParseError,
    ScriptTurn,
)
from minion.publish.fakes import FakeContentRepository
from minion.steps.base import StepContext
from minion.steps.podcast import PodcastStep

T0 = datetime(2026, 6, 1, 6, 0, tzinfo=PARIS_TZ)
DATE = "2026-06-01"


def _sources(n: int = 2) -> SourceSet:
    return SourceSet(
        sources=[
            ScrapedSource(url=f"https://a.example/{i}", outcome=SourceOutcome.ok, title=f"T{i}")
            for i in range(n)
        ]
    )


def _ctx(**data: Any) -> StepContext:
    return StepContext(run_id="R", date=DATE, clock=FrozenClock(T0), log=bind("R"), data=data)


def _step(
    writer: FakeScriptWriter,
    synth: FakeAudioSynthesizer,
    storage: FakeAudioStorage,
    repo: FakeContentRepository,
) -> PodcastStep:
    return PodcastStep(
        script_writer=writer, audio_synthesizer=synth, audio_storage=storage, content_repo=repo
    )


def _turns() -> list[ScriptTurn]:
    return [ScriptTurn(speaker="A", text="Bonjour."), ScriptTurn(speaker="B", text="Salut.")]


def _result() -> AudioOverviewResult:
    return AudioOverviewResult(
        audio_bytes=b"MP3DATA", content_type="audio/mpeg", duration_seconds=1200
    )


def test_happy_path_publishes_episode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    episode = result.payload["podcast"]
    assert isinstance(episode, PodcastArtifact)
    assert episode.available is True
    assert episode.audio_url == f"https://storage.googleapis.com/bucket/{DATE}.mp3"
    assert episode.duration_seconds == 1200
    assert result.warning is None
    assert len(writer.calls) == 1
    sources, target_words = writer.calls[0]
    assert len(sources) == 2
    assert target_words == round(
        config.PODCAST_TARGET_DURATION.total_seconds() / 60 * config.PODCAST_WORDS_PER_MINUTE
    )
    assert len(synth.calls) == 1
    turns, language_code = synth.calls[0]
    assert turns == _turns()
    assert language_code == config.PODCAST_LANGUAGE_CODE
    assert len(storage.calls) == 1
    assert storage.calls[0][0] == f"{DATE}.mp3"
    assert len(repo.calls) == 1
    assert repo.calls[0].path_content().keys() == {f"site/src/content/podcasts/{DATE}.md"}


def test_source_count_capped_before_script_writer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    repo = FakeContentRepository()
    n = config.PODCAST_MAX_SOURCES + 20
    _step(writer, synth, storage, repo).run(_ctx(sources=_sources(n)))

    sources, _ = writer.calls[0]
    assert len(sources) == config.PODCAST_MAX_SOURCES


def test_cited_urls_follow_first_mention_and_drop_bad_ids(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    turns = [
        ScriptTurn(speaker="A", text="Bonjour."),
        ScriptTurn(speaker="B", text="Un.", sources=(2, 0)),
        ScriptTurn(speaker="A", text="Deux.", sources=(0, 99)),
    ]
    writer = FakeScriptWriter(outcomes=[turns])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources(3)))

    episode = result.payload["podcast"]
    assert isinstance(episode, PodcastArtifact)
    assert episode.cited_urls == ["https://a.example/2", "https://a.example/0"]
    committed = next(iter(repo.calls[0].path_content().values()))
    assert b"a.example" not in committed  # citations never reach the site content


def test_syndicated_article_reaches_the_script_once(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    sources = SourceSet(
        sources=[
            ScrapedSource(url="https://t.io/dev/1", outcome=SourceOutcome.ok, title="Same Post"),
            ScrapedSource(url="https://t.io/ai/2", outcome=SourceOutcome.ok, title=" same post "),
            ScrapedSource(url="https://t.io/3", outcome=SourceOutcome.ok),
            ScrapedSource(url="https://t.io/4", outcome=SourceOutcome.ok),
        ]
    )
    _step(writer, synth, storage, FakeContentRepository()).run(_ctx(sources=sources))

    given, _ = writer.calls[0]
    # One copy of the syndicated post; untitled sources can't be compared, so both stay.
    assert [s.url for s in given] == ["https://t.io/dev/1", "https://t.io/3", "https://t.io/4"]


def test_unparseable_script_is_asked_again(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[PodcastScriptParseError("bad JSON"), _turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    result = _step(writer, synth, storage, FakeContentRepository()).run(_ctx(sources=_sources()))

    assert len(writer.calls) == 2
    assert result.warning is None
    assert isinstance(result.payload["podcast"], PodcastArtifact)


def test_retries_stop_after_the_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[PodcastScriptParseError("bad JSON")])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    result = _step(writer, synth, storage, FakeContentRepository()).run(_ctx(sources=_sources()))

    assert len(writer.calls) == config.PODCAST_SCRIPT_PARSE_RETRIES + 1
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING
    assert synth.calls == []


def test_timeout_is_not_retried(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[PodcastGenerationError("timed out"), _turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    result = _step(writer, synth, storage, FakeContentRepository()).run(_ctx(sources=_sources()))

    assert len(writer.calls) == 1
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING


def test_disabled_via_env_var_skips_entirely(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(config.PODCAST_ENABLED_ENV_VAR, "false")
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    assert result.payload == {}
    assert result.warning is None
    assert writer.calls == []
    assert synth.calls == []
    assert storage.calls == []
    assert repo.calls == []


def test_no_ok_sources_skips_cleanly(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    failed_source = ScrapedSource(url="https://a.example/0", outcome=SourceOutcome.failed)
    empty = SourceSet(sources=[failed_source])
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=empty))

    assert result.payload == {}
    assert result.warning is None
    assert writer.calls == []


def test_script_generation_failure_warns_without_synthesis(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[PodcastGenerationError("boom")])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    assert result.payload == {}
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING
    assert synth.calls == []
    assert repo.calls == []


def test_audio_synthesis_failure_warns_without_upload(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[AudioSynthesisError("boom")])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    assert result.payload == {}
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING
    assert storage.calls == []
    assert repo.calls == []


def test_audio_upload_failure_warns_without_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[AudioUploadError("boom")])
    repo = FakeContentRepository()
    result = _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    assert result.payload == {}
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING
    assert repo.calls == []


def test_commit_exhausts_retries_warns(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository(fail_times=config.GITHUB_RETRIES + 1)
    step = PodcastStep(
        script_writer=writer,
        audio_synthesizer=synth,
        audio_storage=storage,
        content_repo=repo,
        sleep=lambda _: None,
    )
    result = step.run(_ctx(sources=_sources()))

    assert result.payload == {}
    assert result.warning == config.PODCAST_UNAVAILABLE_WARNING


def test_commit_uses_a_feat_commit_message(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=[f"https://storage.googleapis.com/bucket/{DATE}.mp3"])
    repo = FakeContentRepository()
    _step(writer, synth, storage, repo).run(_ctx(sources=_sources()))

    assert repo.calls[0].message == f"feat: add {DATE} podcast episode"


def test_missing_source_set_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(config.PODCAST_ENABLED_ENV_VAR, raising=False)
    writer = FakeScriptWriter(outcomes=[_turns()])
    synth = FakeAudioSynthesizer(outcomes=[_result()])
    storage = FakeAudioStorage(outcomes=["https://x"])
    repo = FakeContentRepository()
    with pytest.raises(RuntimeError, match="missing a SourceSet"):
        _step(writer, synth, storage, repo).run(_ctx())
