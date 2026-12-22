"""Digest port — the only `claude -p "/digest"` surface the pipeline knows."""

from __future__ import annotations

from typing import Protocol

from minion.digest.models import DigestContext
from minion.generate.models import GenerateInvocation


class DigestRunner(Protocol):
    """Runs one `/digest` invocation."""

    def invoke(self, context: DigestContext, feedback: list[str]) -> GenerateInvocation:
        """Return the raw artefact text. Raises `GenerateTransportError` on a transport failure;
        the caller parses and validates the text."""
        ...
