"""`ClaudeScriptWriter` parsing: turns, and the best-effort per-turn source citations."""

from __future__ import annotations

import json
import os

import pytest

from minion.ingest.models import ScrapedSource, SourceOutcome
from minion.podcast.ports import PodcastGenerationError, PodcastScriptParseError, ScriptTurn
from minion.podcast.script import (  # pyright: ignore[reportPrivateUsage]
    _parse_turns,
    _write_sources,
)


def test_legacy_turns_without_sources_still_parse() -> None:
    turns = _parse_turns('[{"speaker": "A", "text": "Bonjour."}]')
    assert turns == [ScriptTurn(speaker="A", text="Bonjour.", sources=())]


def test_turn_sources_are_parsed() -> None:
    turns = _parse_turns('[{"speaker": "B", "text": "Polars 2.0 sort.", "sources": [2, 0]}]')
    assert turns[0].sources == (2, 0)


@pytest.mark.parametrize(
    "raw",
    ['"0"', "null", '{"id": 1}', '["1", -1, true, 1.5]'],
)
def test_garbled_sources_degrade_to_no_citation(raw: str) -> None:
    turns = _parse_turns(f'[{{"speaker": "A", "text": "x", "sources": {raw}}}]')
    assert turns[0].sources == ()


@pytest.mark.parametrize(
    "text",
    ['[{"speaker": "A", "text", "x"}]', "[]", '["x"]', '[{"speaker": "C", "text": "x"}]'],
)
def test_unparseable_replies_are_retryable(text: str) -> None:
    with pytest.raises(PodcastScriptParseError):
        _parse_turns(text)


def test_malformed_turn_still_raises() -> None:
    with pytest.raises(PodcastGenerationError):
        _parse_turns('[{"speaker": "C", "text": "x", "sources": [0]}]')


def test_context_file_numbers_sources_from_zero() -> None:
    path = _write_sources(
        [
            ScrapedSource(url="https://a.io", outcome=SourceOutcome.ok, title="A", markdown="m"),
            ScrapedSource(url="https://b.io", outcome=SourceOutcome.ok, markdown="m"),
        ]
    )
    try:
        with open(path, encoding="utf-8") as handle:
            payload = json.load(handle)
    finally:
        os.unlink(path)
    assert [(e["id"], e["url"]) for e in payload] == [(0, "https://a.io"), (1, "https://b.io")]
