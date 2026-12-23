"""Hermetic `KnowledgeBase` double."""

from __future__ import annotations

from dataclasses import dataclass, field

from minion.knowledge.models import KnowledgeIndex
from minion.knowledge.ports import KnowledgeError


@dataclass
class FakeKnowledgeBase:
    """Returns `index`, or raises when `fail` is set."""

    index: KnowledgeIndex = field(default_factory=KnowledgeIndex)
    fail: bool = False

    def load(self) -> KnowledgeIndex:
        if self.fail:
            raise KnowledgeError("fake knowledge failure")
        return self.index
