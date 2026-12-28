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
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import textwrap
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from minion import config, secrets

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


def run_claude(
    instruction: str,
    payload: Any,
    *,
    cwd: Path,
    timeout: timedelta,
    tools: Sequence[str] = (),
    output_format: str = "json",
) -> subprocess.CompletedProcess[str]:
    """Run one `claude -p` call: `instruction`, then `payload` as JSON, with `tools` and no other.

    `@` is escaped in the JSON, where it means the same thing, so that no source can attach a file.
    `FileNotFoundError` and `TimeoutExpired` are the caller's to translate.
    """
    return subprocess.run(
        [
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
        ],
        input=json.dumps(payload, ensure_ascii=False).replace("@", "\\u0040"),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout.total_seconds(),
        env=_build_env(),
        cwd=cwd,
        check=False,
    )
