"""Commit with a bounded exponential backoff, shared by every step that publishes."""

from __future__ import annotations

from collections.abc import Callable

from minion import config
from minion.publish.ports import ContentRepoError, ContentRepository


def commit_with_retry(
    repo: ContentRepository,
    files: list[tuple[str, bytes]],
    message: str,
    sleep: Callable[[float], None],
) -> str:
    """Commit the batch and return its SHA; raise `ContentRepoError` after GITHUB_RETRIES. Whether
    that is fatal is the caller's call: it is for the article, not for a fiche or an episode."""
    for attempt in range(config.GITHUB_RETRIES + 1):
        try:
            return repo.put_files(files, message)
        except ContentRepoError:
            if attempt >= config.GITHUB_RETRIES:
                raise
            sleep(config.GITHUB_BACKOFF_BASE.total_seconds() * (2**attempt))
    raise AssertionError("unreachable")  # pragma: no cover
