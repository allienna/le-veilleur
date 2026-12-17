"""Title-based deduplication of scraped sources, shared by `assemble` and `podcast`.

The same article is often syndicated across newsletter editions behind distinct tracking URLs
(e.g. TLDR Dev and TLDR AI both linking the same post), so comparing URLs misses it: the title
scraped from the page is what the copies have in common.
"""

from __future__ import annotations

from minion.ingest.models import ScrapedSource


def title_key(title: str | None) -> str:
    """The comparison key for a title; empty when there is no title to compare."""
    return (title or "").strip().lower()


def dedupe_by_title(sources: list[ScrapedSource]) -> list[ScrapedSource]:
    """Keep the first source of each title, in order. Untitled sources are all kept."""
    seen: set[str] = set()
    unique: list[ScrapedSource] = []
    for source in sources:
        key = title_key(source.title)
        if key and key in seen:
            continue
        seen.add(key)
        unique.append(source)
    return unique
