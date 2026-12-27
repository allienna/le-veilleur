"""Unit tests for the budget kill-switch logic (F-007 T-2.6).

Hermetic: targets killswitch.py with dict payloads + a fake Scheduler client, so it needs only
pytest (no functions-framework, no google-cloud-scheduler).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pytest

from killswitch import budget_ratio, pause_schedulers, should_pause


def test_ratio_at_and_over_budget_pauses() -> None:
    assert should_pause(budget_ratio({"costAmount": 30.0, "budgetAmount": 30.0})) is True
    assert should_pause(budget_ratio({"costAmount": 31.5, "budgetAmount": 30.0})) is True


def test_ratio_under_budget_does_not_pause() -> None:
    assert should_pause(budget_ratio({"costAmount": 24.0, "budgetAmount": 30.0})) is False


def test_zero_or_missing_budget_is_safe() -> None:
    assert budget_ratio({}) == 0.0
    assert budget_ratio({"costAmount": 10.0, "budgetAmount": 0}) == 0.0
    assert should_pause(0.0) is False


@dataclass
class _FakeSchedulerClient:
    paused: list[str] = field(default_factory=list)
    broken: str = ""

    def pause_job(self, name: str) -> None:
        if self.broken and name.endswith(self.broken):
            raise RuntimeError(name)
        self.paused.append(name)


_PREFIX = "projects/veilleur-app/locations/europe-west1/jobs/"


def test_pause_schedulers_targets_every_job() -> None:
    client = _FakeSchedulerClient()
    pause_schedulers("veilleur-app", "europe-west1", ["minion-daily", "minion-digest"], client)
    assert client.paused == [f"{_PREFIX}minion-daily", f"{_PREFIX}minion-digest"]


def test_one_failing_job_does_not_spare_the_others() -> None:
    client = _FakeSchedulerClient(broken="minion-daily")
    with pytest.raises(RuntimeError):
        pause_schedulers("veilleur-app", "europe-west1", ["minion-daily", "minion-digest"], client)
    assert client.paused == [f"{_PREFIX}minion-digest"]
