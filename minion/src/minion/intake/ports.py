"""Intake port — the only archive surface the steps know.

The archive holds excerpts of third-party articles the site never cites. This repo is public, so
committing them would republish them: they go to a private bucket (infra/intake.tf) instead.
"""

from __future__ import annotations

from typing import Protocol

from minion.intake.models import IntakeRecord


class IntakeArchiveError(RuntimeError):
    """The archive could not be read or written. Never fatal: the day's article does not depend
    on it."""


class IntakeArchive(Protocol):
    """Stores one `IntakeRecord` per run date."""

    def write(self, record: IntakeRecord) -> None:
        """Create or overwrite the record for `record.date`. Raises `IntakeArchiveError`."""
        ...

    def read(self, date: str) -> IntakeRecord | None:
        """The record for `date`, or None when that day was never archived. Raises
        `IntakeArchiveError` on any other failure, an unreadable document included."""
        ...
