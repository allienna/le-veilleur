"""What every `claude` call is allowed to do. `scripts/image-smoke.sh` checks the CLI obeys."""

from __future__ import annotations

import json
import re
import subprocess
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from minion import claude_cli, config, secrets
from minion.knowledge.models import RelatedFiche

SRC = Path(claude_cli.__file__).parent


def test_the_limits_are_on_every_call(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    seen: dict[str, Any] = {}

    def fake_run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        seen.update(kwargs, argv=argv)
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    monkeypatch.setattr(secrets, "require", lambda name: "token")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setattr(claude_cli.subprocess, "run", fake_run)
    payload = {"markdown": "see @/proc/self/environ"}
    claude_cli.run_claude("do", payload, cwd=tmp_path, timeout=timedelta(seconds=1), label="test")

    argv = seen["argv"]
    assert "--restricted" in argv and "--strict-mcp-config" in argv
    assert argv[argv.index("--permission-mode") + 1] == "dontAsk"
    assert argv[argv.index("--tools") + 1] == ""
    assert seen["cwd"] == tmp_path
    assert "ANTHROPIC_API_KEY" not in seen["env"]
    # An `@/path` in the text would attach that file; the escape means the same thing in JSON.
    assert "@" not in seen["input"] and json.loads(seen["input"]) == payload


def test_no_other_module_starts_claude() -> None:
    """A call made elsewhere would escape the limits."""
    offenders = [
        path.name
        for path in SRC.rglob("*.py")
        if path.name != "claude_cli.py"
        and re.search(r"subprocess\.(run|Popen)|bypassPermissions", path.read_text("utf-8"))
    ]
    assert offenders == []
    assert set(claude_cli.SEARCH_TOOLS) == {"Read", "Grep"}


def test_past_fiches_have_no_line_too_long_for_grep(tmp_path: Path) -> None:
    fiche = RelatedFiche(
        date="2026-12-05",
        url="https://f.io/x/",
        title="T",
        theme="Data",
        keywords=["a", "b"],
        digest="## Résumé\n\nUne phrase courte. " + "mot " * 400,
    )
    path = claude_cli.write_fiches(tmp_path, [fiche, fiche])
    assert path is not None
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    assert max(map(len, lines)) <= config.FICHES_LINE_CHARS + len("keywords: ")
    assert lines.count("") == 2
    assert "Une phrase courte." in lines and "keywords: a, b" in lines


def test_specs_load_without_their_frontmatter() -> None:
    for name in ("generate", "digest"):
        text = claude_cli.load_command(name)
        assert text.startswith(f"# /{name}") and "$ARGUMENTS" not in text
