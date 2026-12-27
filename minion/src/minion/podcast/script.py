# pyright: basic
# ^ subprocess boundary to the external `claude` CLI, like generate/runner.py; dropped to basic
# checking. Behaviour is covered by FakeScriptWriter + the gated integration test.
"""Production `ScriptWriter` over a one-shot `claude -p` call.

Mirrors `generate/runner.py`'s context-file pattern (a temp JSON file, referenced by path in the
instruction, keeps argv short) and `publish/imagen.py`'s `ClaudePromptRewriter` (a single inline
instruction, no vendored slash-command spec — this is a secondary, best-effort artefact, not the
`/generate` contract). Same OAuth-only env as every other `claude` subprocess call in this
codebase: `CLAUDE_CODE_OAUTH_TOKEN` injected, `ANTHROPIC_API_KEY` stripped.

Each source's markdown is truncated to `config.PODCAST_SOURCE_EXCERPT_CHARS` before being written
to the context file — a first real run timed out feeding every OK source's full extracted
content, unbounded by anything like `/generate`'s `assemble_context` token budget. The script
only needs to synthesize across sources, not quote any one of them faithfully, so a short excerpt
per source is enough. The *caller* (`steps/podcast.py`) additionally caps how many sources reach
this module at all (`config.PODCAST_MAX_SOURCES`) — excerpt length bounds per-source size, but
runtime tracks source count, and high-volume days still timed out with excerpts alone capped.
"""

from __future__ import annotations

import contextlib
import json
import os
import subprocess
import tempfile

from minion import config, secrets
from minion.ingest.models import ScrapedSource
from minion.podcast.ports import (
    DAILY_BRIEF,
    PodcastGenerationError,
    PodcastScriptParseError,
    ScriptTurn,
)

_INSTRUCTION = """\
Read the file at {context_path} using your Read tool. It is a JSON array of objects, each \
with "id", "url", "title" and "excerpt" (a short excerpt of the source's extracted content — \
not the full article).

You are writing a French two-host "deep dive" podcast script. {brief}

Base it on those excerpts. Write a natural, conversational French dialogue between two \
hosts, named only "A" and "B", discussing the most interesting and important stories across \
these sources — synthesizing across sources, not reading them one by one. Aim for roughly \
{target_words} words total, split naturally between both speakers.

Reply with ONLY a JSON array, no preamble or code fences, of objects shaped exactly like:
[{{"speaker": "A", "text": "...", "sources": [0]}}, {{"speaker": "B", "text": "...", \
"sources": []}}, ...]
Each element is one line of dialogue. Keep individual lines conversational (one or two \
sentences), not monologues. "sources" lists the "id" of every source that line discusses \
(an empty list when it discusses none, e.g. a greeting or a transition); never mention ids \
or URLs in "text" itself.
"""


def _parse_result_text(stdout: str) -> str:
    """Unwrap the `claude --output-format json` envelope into the raw artefact text.

    Mirrors `generate/runner.py::_parse_output`'s fallback: if stdout isn't that envelope,
    treat the whole stdout as the artefact text.
    """
    try:
        envelope = json.loads(stdout)
    except json.JSONDecodeError:
        return stdout
    if isinstance(envelope, dict) and "result" in envelope:
        return str(envelope["result"])
    return stdout


def _parse_source_ids(raw: object) -> tuple[int, ...]:
    """A turn's cited source ids, or `()` when absent or malformed.

    Citations only feed the notify email, so a garbled list degrades to "no citation" rather
    than raising: it must never cost the episode. Range-checking against the actual source list
    is the caller's job (`steps/podcast.py`), which knows its length.
    """
    if not isinstance(raw, list):
        return ()
    return tuple(i for i in raw if isinstance(i, int) and not isinstance(i, bool) and i >= 0)


def _parse_turns(text: str) -> list[ScriptTurn]:
    stripped = text.strip()
    # Tolerate a fenced code block even though the instruction asks for none.
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        if stripped.startswith("json"):
            stripped = stripped[4:]
        stripped = stripped.strip()
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError as exc:
        raise PodcastScriptParseError(f"script response was not valid JSON: {exc}") from exc
    if not isinstance(parsed, list) or not parsed:
        raise PodcastScriptParseError("script response was not a non-empty JSON array")
    turns: list[ScriptTurn] = []
    for entry in parsed:
        if not isinstance(entry, dict):
            raise PodcastScriptParseError(f"script turn was not an object: {entry!r}")
        speaker = entry.get("speaker")
        line = entry.get("text")
        if speaker not in ("A", "B") or not isinstance(line, str) or not line.strip():
            raise PodcastScriptParseError(f"malformed script turn: {entry!r}")
        turns.append(
            ScriptTurn(
                speaker=speaker,
                text=line.strip(),
                sources=_parse_source_ids(entry.get("sources")),
            )
        )
    return turns


def _build_env() -> dict[str, str]:
    """Inherit env minus `ANTHROPIC_API_KEY`, then inject `CLAUDE_CODE_OAUTH_TOKEN`."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    env["CLAUDE_CODE_OAUTH_TOKEN"] = secrets.require(config.ANTHROPIC_OAUTH_TOKEN_SECRET)
    return env


def _write_sources(sources: list[ScrapedSource]) -> str:
    payload = [
        {
            "id": i,
            "url": s.url,
            "title": s.title or s.url,
            "excerpt": (s.markdown or "")[: config.PODCAST_SOURCE_EXCERPT_CHARS],
        }
        for i, s in enumerate(sources)
    ]
    with tempfile.NamedTemporaryFile(
        "w", suffix=".json", prefix="podcast-sources-", delete=False, encoding="utf-8"
    ) as handle:
        json.dump(payload, handle)
        return handle.name


class ClaudeScriptWriter:
    """`ScriptWriter` over a one-shot `claude -p` subprocess (OAuth-only env)."""

    def write_script(
        self, sources: list[ScrapedSource], target_words: int, brief: str = DAILY_BRIEF
    ) -> list[ScriptTurn]:
        context_path = _write_sources(sources)
        instruction = _INSTRUCTION.format(
            context_path=context_path, target_words=target_words, brief=brief
        )
        try:
            result = subprocess.run(
                [
                    "claude",
                    "-p",
                    instruction,
                    "--permission-mode",
                    "bypassPermissions",
                    "--output-format",
                    "json",
                ],
                capture_output=True,
                text=True,
                timeout=config.PODCAST_SCRIPT_TIMEOUT.total_seconds(),
                env=_build_env(),
                check=False,
            )
        except FileNotFoundError as exc:
            raise PodcastGenerationError("claude binary not found on PATH") from exc
        except subprocess.TimeoutExpired as exc:
            raise PodcastGenerationError("podcast script generation timed out") from exc
        finally:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(context_path)

        if result.returncode != 0:
            raise PodcastGenerationError(
                f"claude exited {result.returncode}: {result.stdout[:300] or result.stderr[:300]}"
            )
        return _parse_turns(_parse_result_text(result.stdout))
