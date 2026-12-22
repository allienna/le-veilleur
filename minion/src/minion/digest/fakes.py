"""Hermetic `DigestRunner` double."""

from __future__ import annotations

from dataclasses import dataclass, field

from minion.digest.models import DigestContext
from minion.generate.models import GenerateInvocation


def _no_calls() -> list[tuple[DigestContext, list[str]]]:
    return []


@dataclass
class FakeDigestRunner:
    """Returns `outputs[call]`, repeating the last; raises `error` when set."""

    outputs: list[str]
    error: Exception | None = None
    calls: list[tuple[DigestContext, list[str]]] = field(default_factory=_no_calls)

    def invoke(self, context: DigestContext, feedback: list[str]) -> GenerateInvocation:
        self.calls.append((context, list(feedback)))
        if self.error is not None:
            raise self.error
        return GenerateInvocation(text=self.outputs[min(len(self.calls), len(self.outputs)) - 1])
