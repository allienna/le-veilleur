"""What the model calls know of the past: a compact memory, and the background they can search.

The memory is the recent articles, reduced to a few lines each and read whole. The model picks which
of them, if any, today's article should point back to, and `generate/validate.py` checks the links
it writes. There is no retrieval step: ninety days fit in
the prompt, and the sources (mostly English) match the fiches (French) poorly on keywords.

The background is every past fiche, digest included: far too much for a prompt, so it is a file the
model greps once it has chosen its subject. The fiche call searches the same fiches, but links to
their own pages.

Pure, no I/O.
"""

from __future__ import annotations

import datetime as dt
import re

from minion import config
from minion.knowledge.models import (
    BackgroundFiche,
    KnowledgeIndex,
    KnownArticle,
    MemoryEntry,
    RelatedFiche,
)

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


def _main_text(article: KnownArticle) -> str:
    """The article itself, without « Aussi dans la veille » and the lists of links."""
    return re.split(r"\n(?:---|## )", article.body)[0]


def _closing(article: KnownArticle) -> str:
    """The last prose paragraph before the Sources list, cut to MEMORY_LEAD_CHARS."""
    prose = _main_text(article)
    blocks = [" ".join(block.split()) for block in re.split(r"\n\s*\n", prose)]
    texts = [block for block in blocks if block and not block.startswith("#")]
    return _INLINE_REF.sub("", texts[-1])[: config.MEMORY_LEAD_CHARS] if texts else ""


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
            sections=_HEADING.findall(_main_text(article)),
            closing=_closing(article),
            sources=[f.title for f in index.fiches if article.date in f.used_in],
        )
        for article in sorted(recent, key=lambda a: a.date, reverse=True)
    ]


def build_background(index: KnowledgeIndex, *, before: str) -> list[BackgroundFiche]:
    """Every fiche an article strictly before `before` used, most recent first."""
    published = {article.date for article in index.articles if article.date < before}
    entries: list[BackgroundFiche] = []
    for fiche in sorted(index.fiches, key=lambda f: f.date, reverse=True):
        dates = sorted(published.intersection(fiche.used_in), reverse=True)
        if fiche.date < before and dates and fiche.digest:
            entries.append(
                BackgroundFiche(
                    date=fiche.date,
                    title=fiche.title,
                    theme=fiche.theme,
                    keywords=fiche.keywords,
                    digest=fiche.digest,
                    articles=[config.ARTICLE_URL_TEMPLATE.format(date=date) for date in dates],
                )
            )
    return entries


def build_related(index: KnowledgeIndex, *, before: str) -> list[RelatedFiche]:
    """Every fiche dated strictly before `before`, most recent first."""
    return [
        RelatedFiche(
            date=fiche.date,
            url=config.FICHE_URL_TEMPLATE.format(slug=fiche.slug),
            title=fiche.title,
            theme=fiche.theme,
            keywords=fiche.keywords,
            digest=fiche.digest,
        )
        for fiche in sorted(index.fiches, key=lambda f: f.date, reverse=True)
        if fiche.date < before and fiche.digest
    ]
