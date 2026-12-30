# pyright: basic
# ^ subprocess boundary to the external `claude` CLI, dropped to basic checking like the SDK
# adapters. Behaviour is covered by test_claude_cli.py and, on the real CLI, by
# scripts/tool_limit_smoke.py.
"""The only place that starts `claude`, and therefore where its limits are set.

The model reads pages written by strangers, so whatever it is able to do, a trapped page can try to
make it do. « Do not fetch the network » in a prompt is a request; the flags below are the limit:

- `--tools` names the only tools that exist for the call: none, or `Read` and `Grep`. No shell, no
  web, no writing: nothing that reaches the metadata server, the secrets or the repo.
- `--restricted` confines those two to the working directory, a fresh one per call. Without it
  `Read` opens any file the user can, and an `@/path` in the *text* attaches that file even with no
  tool at all.
- `dontAsk` refuses anything that would otherwise ask for permission.

`--restricted` hides the user's slash commands, so a command's spec is read here and sent as plain
text. The payload goes through stdin: `Read` cuts a long line, and the context is one.

Being the only door, it is also where each call is counted: one `llm_call` event per attempt, failed
ones included (`minion/events/`). The event says who called, how long it took and what the CLI says
it cost; neither the instruction, the payload nor the answer goes anywhere near it.
"""

from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import tempfile
import textwrap
import time
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from minion import config, events, secrets
from minion.events.envelope import read_usage
from minion.events.models import Usage
from minion.logging import LOGGER_NAME

# What a call may be given to search a file of past fiches. Never add a tool that runs or fetches.
SEARCH_TOOLS: tuple[str, ...] = ("Read", "Grep")

# The repo's copy first (local runs), then where the Dockerfile puts it.
_COMMAND_DIRS: tuple[Path, ...] = (
    Path(__file__).resolve().parents[2] / ".claude" / "commands",
    Path.home() / ".claude" / "commands",
)

_SENTENCE_END = re.compile(r"(?<=[.!?;]) ")


@contextmanager
def workspace() -> Iterator[Path]:
    """A fresh directory for one call: all its tools can see, gone afterwards."""
    with tempfile.TemporaryDirectory(prefix="minion-claude-") as directory:
        # Resolved, because the CLI compares real paths and macOS's temp dir is a symlink.
        yield Path(directory).resolve()


def load_command(name: str) -> str:
    """The text of a vendored command (`generate`, `digest`), without its frontmatter."""
    for directory in _COMMAND_DIRS:
        path = directory / f"{name}.md"
        if path.is_file():
            return path.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()
    raise LookupError(f"command spec {name}.md not found")


def write_fiches(directory: Path, fiches: Sequence[BaseModel]) -> str | None:
    """Write past fiches for `Grep`, which hides long lines: one field per line, one sentence per
    line in the digest, a blank line between fiches. Returns the path, or None without fiches."""
    if not fiches:
        return None
    path = directory / "fiches.txt"
    with path.open("w", encoding="utf-8") as handle:
        for fiche in fiches:
            for name, value in fiche.model_dump().items():
                text = ", ".join(value) if isinstance(value, list) else str(value)
                lines = [
                    line
                    for paragraph in text.splitlines()
                    for sentence in _SENTENCE_END.split(paragraph)
                    for line in textwrap.wrap(
                        sentence, config.FICHES_LINE_CHARS, break_on_hyphens=False
                    )
                ]
                handle.write(f"{name}: " + "\n".join(lines) + "\n")
            handle.write("\n")
    return str(path)


def _build_env() -> dict[str, str]:
    """Inherit env minus `ANTHROPIC_API_KEY`, then inject `CLAUDE_CODE_OAUTH_TOKEN`."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    env["CLAUDE_CODE_OAUTH_TOKEN"] = secrets.require(config.ANTHROPIC_OAUTH_TOKEN_SECRET)
    return env


def _usage(result: subprocess.CompletedProcess[str], output_format: str) -> Usage:
    """What a finished call says of itself. Without an envelope (text output, or a crash before
    one) nothing was measured, and the exit code alone tells whether it failed."""
    failed = result.returncode != 0
    read = read_usage(result.stdout) if output_format == "json" else None
    if read is None:
        return Usage(is_error=failed, error_kind="other" if failed else None)
    if failed and not read.is_error:
        return read.model_copy(update={"is_error": True, "error_kind": "other"})
    return read


def _report(
    label: str,
    attempt_key: str,
    started_at: datetime,
    began: float,
    outcome: subprocess.CompletedProcess[str] | BaseException,
    output_format: str,
) -> None:
    """Tell the régie about one attempt. Never raises: watching a call must not break it."""
    try:
        if isinstance(outcome, subprocess.TimeoutExpired):
            usage = Usage(is_error=True, error_kind="timeout")
        elif isinstance(outcome, BaseException):
            usage = Usage(is_error=True, error_kind="other")  # no binary, an interrupt
        else:
            usage = _usage(outcome, output_format)
        events.current().llm_call(
            label,
            started_at=started_at,
            elapsed_ms=round((time.monotonic() - began) * 1000),
            usage=usage,
            # No caller pins a model: the CLI chooses, and the event says so with a null. The day
            # one does, it passes `--model` here and the same name goes in the event.
            model=None,
            attempt_key=attempt_key,
        )
    except Exception as exc:
        logging.getLogger(LOGGER_NAME).warning(
            "llm_call not reported", extra={"error": type(exc).__name__}
        )


def run_claude(
    instruction: str,
    payload: Any,
    *,
    cwd: Path,
    timeout: timedelta,
    label: str,
    tools: Sequence[str] = (),
    output_format: str = "json",
    attempt_key: str = "",
) -> subprocess.CompletedProcess[str]:
    """Run one `claude -p` call: `instruction`, then `payload` as JSON, with `tools` and no other.

    `@` is escaped in the JSON, where it means the same thing, so that no source can attach a file.
    `FileNotFoundError` and `TimeoutExpired` are the caller's to translate.

    `label` names the caller in the `llm_call` event this attempt leaves (`generate`, `fiches`…).
    `attempt_key` is for a label that makes several distinct calls in one run (a fiche per source):
    attempts are numbered per key. It stays in memory and is never written anywhere.
    """
    argv = [
        "claude",
        "-p",
        instruction,
        "--restricted",
        "--strict-mcp-config",
        "--permission-mode",
        "dontAsk",
        "--tools",
        ",".join(tools),
        "--output-format",
        output_format,
    ]
    stdin = json.dumps(payload, ensure_ascii=False).replace("@", "\\u0040")
    env = _build_env()
    started_at = events.current().now()
    began = time.monotonic()
    try:
        result = subprocess.run(
            argv,
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout.total_seconds(),
            env=env,
            cwd=cwd,
            check=False,
        )
    except BaseException as exc:
        _report(label, attempt_key, started_at, began, exc, output_format)
        raise
    _report(label, attempt_key, started_at, began, result, output_format)
    return result
