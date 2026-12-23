"""Hermetic `IntakeArchive` double."""

from __future__ import annotations

from dataclasses import dataclass, field

from minion.intake.models import IntakeRecord
from minion.intake.ports import IntakeArchiveError


def _no_records() -> dict[str, IntakeRecord]:
    return {}


@dataclass
class FakeIntakeArchive:
    """Dict-backed archive. `fail=True` makes every call raise."""

    records: dict[str, IntakeRecord] = field(default_factory=_no_records)
    fail: bool = False

    def write(self, record: IntakeRecord) -> None:
        if self.fail:
            raise IntakeArchiveError("fake archive failure")
        self.records[record.date] = record

    def read(self, date: str) -> IntakeRecord | None:
        if self.fail:
            raise IntakeArchiveError("fake archive failure")
        return self.records.get(date)
