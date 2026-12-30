# pyright: basic
# ^ subprocess boundary to the external `claude` CLI and the vendored `/generate` command; like
# the gmail/scrape clients it is dropped to basic checking. Behaviour is covered by
# test_generate_runner.py (subprocess mocked) and the gated integration test.
"""Production runner for the agentic `/generate` call.

Sends the vendored spec and the assembled context to `claude -p` (see `claude_cli.py` for what the
model may do there) and returns the raw artefact text on stdout. Transport failures (binary missing,
timeout, non-zero exit) raise `GenerateTransportError`.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path
from typing import Any

from minion import config
from minion.claude_cli import SEARCH_TOOLS, load_command, run_claude, workspace, write_fiches
from minion.generate.models import AssembledContext, GenerateInvocation
from minion.generate.ports import GenerateTransportError
from minion.models import RecentArticle


def _parse_output(stdout: str) -> GenerateInvocation:
    """Unwrap the `claude --output-format json` envelope into artefact text + usage telemetry.

    The envelope is `{"result": "<artefact text>", "total_cost_usd": <float>, "usage": {...}}`.
    Fallback: if stdout is not that envelope (plain text, or the artefact JSON
    itself — neither has a `result` key), treat the whole stdout as the artefact text with no cost.
    """
    try:
        envelope = json.loads(stdout)
    except json.JSONDecodeError:
        return GenerateInvocation(text=stdout)
    if not (isinstance(envelope, dict) and "result" in envelope):
        return GenerateInvocation(text=stdout)

    # Coerce defensively: a CLI that reports cost/usage in an unexpected JSON type must degrade to
    # null (the AD-5 fallback), never crash the runner with a ValueError outside the transport path.
    def _num(value: object) -> float | None:
        try:
            return float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None

    cost = _num(envelope.get("total_cost_usd"))
    usage = envelope.get("usage")
    tokens: int | None = None
    if isinstance(usage, dict):
        used = [_num(usage.get("input_tokens")), _num(usage.get("output_tokens"))]
        if any(t is not None for t in used):
            tokens = int(sum(t for t in used if t is not None))
    return GenerateInvocation(text=str(envelope["result"]), cost_usd=cost, tokens=tokens)


def run_command(
    command: str,
    payload: dict[str, Any],
    timeout: timedelta,
    *,
    cwd: Path,
    tools: Sequence[str] = (),
) -> GenerateInvocation:
    """Run one vendored command (`/generate`, `/digest`) over `payload`."""
    name = command.strip("/")
    instruction = load_command(name)
    try:
        result = run_claude(instruction, payload, cwd=cwd, timeout=timeout, label=name, tools=tools)
    except FileNotFoundError as exc:
        raise GenerateTransportError("claude binary not found on PATH") from exc
    except subprocess.TimeoutExpired as exc:
        raise GenerateTransportError(f"claude {command} timed out") from exc

    if result.returncode != 0:
        # claude `--output-format json` reports auth / usage / API errors in the stdout
        # envelope (`is_error`, `api_error_status`, `result`), not stderr — surface both so a
        # silent exit 1 is diagnosable.
        raise GenerateTransportError(
            f"claude {command} exited {result.returncode}: "
            f"stderr={result.stderr[:300]!r} stdout={result.stdout[:500]!r}"
        )
    return _parse_output(result.stdout)


class ClaudeGenerateRunner:
    """`GenerateRunner` over the `claude` CLI subprocess."""

    def invoke(
        self,
        context: AssembledContext,
        feedback: list[str],
        recent_history: list[RecentArticle] | None = None,
    ) -> GenerateInvocation:
        with workspace() as directory:
            background_path = write_fiches(directory, context.background)
            payload = {
                "sources": [s.model_dump() for s in context.sources],
                "feedback": list(feedback),
                "recent_history": [a.model_dump() for a in recent_history or []],
                "memory": [m.model_dump() for m in context.memory],
                "positions": [p.model_dump() for p in context.positions],
                "background_file": background_path,
            }
            return run_command(
                "/generate",
                payload,
                config.CLAUDE_TIMEOUT,
                cwd=directory,
                tools=SEARCH_TOOLS if background_path else (),
            )
