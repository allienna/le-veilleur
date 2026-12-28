"""The fiche runner with subprocess mocked: what the model is handed, and what is left behind."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from minion import claude_cli, secrets
from minion.fiches.runner import ClaudeFicheGenerateRunner
from minion.generate.models import ContextSource
from minion.knowledge.models import RelatedFiche

SOURCE = ContextSource(url="https://s.io/1", title="One", markdown="body")
RELATED = RelatedFiche(
    date="2026-12-05", url="https://f.io/x/", title="Été", theme="Data", keywords=[], digest="d"
)


def _capture(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    def fake_run(argv: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        captured["tools"] = argv[argv.index("--tools") + 1]
        captured["cwd"] = kwargs["cwd"]
        captured["payload"] = json.loads(kwargs["input"])
        if related := captured["payload"]["related_file"]:
            captured["related"] = Path(related).read_text(encoding="utf-8")
        return subprocess.CompletedProcess(argv, 0, stdout="{}", stderr="")

    monkeypatch.setattr(secrets, "require", lambda name: "token")
    monkeypatch.setattr(claude_cli.subprocess, "run", fake_run)
    return captured


def test_hands_over_the_source_the_feedback_and_the_past_fiches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured = _capture(monkeypatch)
    ClaudeFicheGenerateRunner().invoke(SOURCE, [RELATED], ["too long"])
    assert captured["payload"]["source"] == {"url": SOURCE.url, "title": "One", "markdown": "body"}
    assert captured["payload"]["feedback"] == ["too long"]
    assert f"url: {RELATED.url}\ntitle: Été\n" in captured["related"]
    assert captured["tools"] == "Read,Grep"
    assert not captured["cwd"].exists()


def test_no_past_fiche_means_no_file(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = _capture(monkeypatch)
    ClaudeFicheGenerateRunner().invoke(SOURCE)
    assert captured["payload"]["related_file"] is None
    assert captured["tools"] == ""
