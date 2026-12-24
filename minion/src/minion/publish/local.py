"""A `ContentRepository` that writes to a directory: what `--dry-run` publishes to."""

from __future__ import annotations

from pathlib import Path

from minion.models import RecentArticle


class LocalContentRepository:
    """Writes each file under `root`, at the path it would have in the repo."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def put_files(self, files: list[tuple[str, bytes]], message: str) -> str:
        for path, content in files:
            target = self._root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        return "dry-run"

    def get_recent_articles(self, n: int) -> list[RecentArticle]:
        return []
