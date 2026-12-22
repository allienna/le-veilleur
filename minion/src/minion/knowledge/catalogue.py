"""The compact memory handed to `/generate`: recent articles, reduced to a few lines each.

The model picks which of them, if any, today's article should point back to, and
`generate/validate.py` checks the links it writes. There is no retrieval step: ninety days fit in
the prompt, and the sources (mostly English) match the fiches (French) poorly on keywords.

Pure, no I/O.
"""

from __future__ import annotations

import datetime as dt
import re

from minion import config
from minion.knowledge.models import KnowledgeIndex, KnownArticle, MemoryEntry

_HEADING = re.compile(r"^### +(.+?)\s*$", re.MULTILINE)
# An inline source reference, `[[3](url)]`: noise once the article is reduced to its lead.
_INLINE_REF = re.compile(r"\s*\[\[\d+\]\([^)]*\)\]?")


def _lead(article: KnownArticle) -> str:
    """The first prose paragraph, without references, cut to MEMORY_LEAD_CHARS."""
    for block in re.split(r"\n\s*\n", article.body):
        text = " ".join(block.split())
        if text and not text.startswith(("#", ">", "-", "*", "|", "!", "`")):
            return _INLINE_REF.sub("", text)[: config.MEMORY_LEAD_CHARS]
    return ""


def build_memory(index: KnowledgeIndex, *, before: str) -> list[MemoryEntry]:
    """Articles of the MEMORY_WINDOW days strictly before `before`, most recent first."""
    since = (dt.date.fromisoformat(before) - config.MEMORY_WINDOW).isoformat()
    recent = [a for a in index.articles if since <= a.date < before]
    return [
        MemoryEntry(
            date=article.date,
            url=config.ARTICLE_URL_TEMPLATE.format(date=article.date),
            title=article.title,
            themes=article.themes,
            lead=_lead(article),
            sections=_HEADING.findall(article.body),
            sources=[f.title for f in index.fiches if article.date in f.used_in],
        )
        for article in sorted(recent, key=lambda a: a.date, reverse=True)
    ]
