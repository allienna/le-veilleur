"""Has this source already been covered? Pure, no I/O.

The same article comes back days later through another newsletter, behind another tracking URL:
45 of the 47 repeats found on 2026-12-22 had a different URL each time. So a source is recognised
by where its link finally lands, or by its title.
"""

from __future__ import annotations

from urllib.parse import urlsplit

from minion import config
from minion.ingest.dedupe import title_key
from minion.ingest.models import ScrapedSource, SourceSet
from minion.knowledge.models import KnowledgeIndex, KnownFiche


def url_key(url: str) -> str:
    """Comparison key for a URL: no scheme, `www.`, trailing slash or fragment."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return url
    host = parts.netloc.lower().removeprefix("www.")
    query = f"?{parts.query}" if parts.query else ""
    return f"{host}{parts.path.rstrip('/')}{query}"


def _same_title(source: ScrapedSource, fiche: KnownFiche) -> bool:
    key = title_key(source.title)
    if not key or key != title_key(fiche.title):
        return False
    # A short title ("Changelog", "Data Contracts") can name two different pages: when both final
    # URLs are known and differ, believe them. A long one is the same post, cross-published.
    both_known = bool(source.final_url and fiche.canonical_url)
    return not both_known or len(key.split()) >= config.COVERED_TITLE_MIN_WORDS


def find_covered(sources: SourceSet, index: KnowledgeIndex, *, before: str) -> dict[str, str]:
    """Map each OK source URL already covered strictly before `before` to that earlier date.

    Strictly before, so replaying a date never discards the sources that date published.
    """
    earlier = [f for f in index.fiches if f.date < before]
    by_url: dict[str, KnownFiche] = {}
    by_title: dict[str, list[KnownFiche]] = {}
    for fiche in earlier:
        for url in (fiche.url, fiche.canonical_url):
            if url:
                by_url[url_key(url)] = fiche
        by_title.setdefault(title_key(fiche.title), []).append(fiche)

    covered: dict[str, str] = {}
    for source in sources.ok_sources:
        matches = [
            by_url[key]
            for url in (source.url, source.final_url)
            if url and (key := url_key(url)) in by_url
        ]
        matches += [f for f in by_title.get(title_key(source.title), []) if _same_title(source, f)]
        if matches:
            covered[source.url] = max(f.date for f in matches)
    return covered
