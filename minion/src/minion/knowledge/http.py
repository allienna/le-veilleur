"""Production `KnowledgeBase`: the index the public site serves.

Not the GitHub Contents API: it lists at most 1,000 entries per directory, and the fiches are past
that. The index is as fresh as the last Pages deploy, which follows the previous day's commit.
"""

from __future__ import annotations

import httpx
from pydantic import ValidationError

from minion import config
from minion.knowledge.models import KnowledgeIndex
from minion.knowledge.ports import KnowledgeError


class HttpKnowledgeBase:
    """`KnowledgeBase` over one unauthenticated GET."""

    def __init__(self, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(
            timeout=config.KNOWLEDGE_TIMEOUT.total_seconds(), follow_redirects=True
        )

    def load(self) -> KnowledgeIndex:
        try:
            response = self._client.get(config.KNOWLEDGE_INDEX_URL)
            response.raise_for_status()
            return KnowledgeIndex.model_validate_json(response.content)
        except (httpx.HTTPError, ValidationError) as exc:
            raise KnowledgeError(f"knowledge index unavailable: {exc}") from exc
