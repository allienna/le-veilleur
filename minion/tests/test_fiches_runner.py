"""The fiche runner with subprocess mocked: what the model is handed, and what is left behind."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest

from minion import secrets
from minion.fiches import runner as runner_mod
from minion.fiches.runner import ClaudeFicheGenerateRunner
from minion.generate.models import ContextSource
from minion.knowledge.models import RelatedFiche

SOURCE = ContextSource(url="https://s.io/1", title="One", markdown="body")
RELATED = RelatedFiche(
    date="2026-12-05", url="https://f.io/x/", title="Été", theme="Data", keywords=[], digest="d"
)


def _capture(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    def fake_run(argv: list[str], **_: Any) -> subprocess.CompletedProcess[str]:
        found = re.search(r"chemin : (\S+\.json)", argv[2])
        assert found is not None
        captured["paths"] = [found[1]]
        captured["payload"] = json.loads(Path(found[1]).read_text(encoding="utf-8"))
        if related := captured["payload"]["related_file"]:
            captured["paths"].append(related)
            captured["related"] = Path(related).read_text(encoding="utf-8").splitlines()
        return subprocess.CompletedProcess(argv, 0, stdout="{}", stderr="")

    monkeypatch.setattr(secrets, "require", lambda name: "token")
    monkeypatch.setattr(runner_mod.subprocess, "run", fake_run)
    return captured


def test_hands_over_the_source_the_feedback_and_one_past_fiche_per_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured = _capture(monkeypatch)
    ClaudeFicheGenerateRunner().invoke(SOURCE, [RELATED], ["too long"])
    assert captured["payload"]["source"] == {"url": SOURCE.url, "title": "One", "markdown": "body"}
    assert captured["payload"]["feedback"] == ["too long"]
    assert [json.loads(line) for line in captured["related"]] == [RELATED.model_dump()]
    assert not any(Path(path).exists() for path in captured["paths"])


def test_no_past_fiche_means_no_file(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = _capture(monkeypatch)
    ClaudeFicheGenerateRunner().invoke(SOURCE)
    assert captured["payload"]["related_file"] is None
