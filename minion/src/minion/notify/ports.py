"""The notify port — the only surface `cli.py`'s post-run hook knows."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


class NotifyError(RuntimeError):
    """Sending the notification email failed. Never fatal to the run: the caller logs and
    swallows it, since a notify failure must not mask or change the pipeline's own outcome."""


@dataclass(frozen=True)
class InlineImage:
    """A picture carried by the mail itself; the body shows it as `cid:<cid>`."""

    cid: str
    png: bytes


@dataclass(frozen=True)
class Email:
    """One mail, ready to send. `body` is a complete HTML document."""

    subject: str
    body: str
    images: Sequence[InlineImage] = ()


class Notifier(Protocol):
    """Sends the mails that follow a run."""

    def send(self, email: Email, *, to: str) -> None:
        """Send one email. Raises `NotifyError` on failure."""
        ...
