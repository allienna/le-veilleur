"""Knowledge port — how a run reads back what was already published."""

from __future__ import annotations

from typing import Protocol

from minion.knowledge.models import KnowledgeIndex


class KnowledgeError(RuntimeError):
    """The index could not be fetched or parsed. Callers carry on with an empty one."""


class KnowledgeBase(Protocol):
    """Read-only access to the published corpus."""

    def load(self) -> KnowledgeIndex:
        """Return the whole index. Raises `KnowledgeError` on any failure."""
        ...
