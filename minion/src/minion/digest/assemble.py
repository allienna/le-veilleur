"""Build the week's `DigestContext` from the knowledge index and the intake archive. Pure."""

from __future__ import annotations

import datetime as dt

from minion import config
from minion.digest.models import (
    DigestContext,
    PublishedArticle,
    PublishedSource,
    UncoveredSource,
)
from minion.digest.week import Week
from minion.generate.assemble import ai_cap
from minion.ingest.dedupe import title_key
from minion.ingest.models import ScrapedSource, SourceOutcome, SourceSet
from minion.ingest.urls import clean_url
from minion.intake.models import IntakeRecord, IntakeSource
from minion.knowledge.coverage import find_covered, url_key
from minion.knowledge.models import KnowledgeIndex
from minion.voice import load_positions, offer_positions


def _covered_urls(sources: list[IntakeSource], index: KnowledgeIndex, week: Week) -> set[str]:
    """URLs an article cited, this week or before: neither is something the week missed."""
    scraped = [
        ScrapedSource(url=s.url, final_url=s.final_url, title=s.title, outcome=SourceOutcome.ok)
        for s in sources
    ]
    after = (dt.date.fromisoformat(week.end) + dt.timedelta(days=1)).isoformat()
    return set(find_covered(SourceSet(sources=scraped), index, before=after))


def select_uncovered(
    records: list[IntakeRecord], index: KnowledgeIndex, week: Week
) -> list[UncoveredSource]:
    """The uncited sources worth showing: merged across days, most recurrent first.

    Coming back on several days is the signal: several newsletters judged the story worth sending.
    GenAI sources are capped to the same share as in the daily context.
    """
    everything = [s for record in records for s in record.sources]
    covered = _covered_urls(everything, index, week)

    groups: list[tuple[IntakeSource, set[str]]] = []
    by_key: dict[str, int] = {}
    for record in records:
        for source in record.sources:
            if source.url in covered:
                continue
            keys = [url_key(source.final_url or source.url)]
            if title := title_key(source.title):
                keys.append(f"title:{title}")
            position = next((by_key[k] for k in keys if k in by_key), None)
            if position is None:
                position = len(groups)
                groups.append((source, set()))
            groups[position][1].add(record.date)
            for key in keys:
                by_key.setdefault(key, position)

    ranked = sorted(groups, key=lambda g: (-len(g[1]), -g[0].weight))
    ai_allowed = ai_cap(sum(s.theme_hint != "IA" for s, _ in ranked))
    selected: list[UncoveredSource] = []
    for source, days in ranked:
        if len(selected) >= config.DIGEST_MAX_UNCOVERED:
            break
        if source.theme_hint == "IA":
            if ai_allowed == 0:
                continue
            ai_allowed -= 1
        selected.append(
            UncoveredSource(
                # The page itself: a newsletter's redirect carries the subscriber's id.
                url=clean_url(source.final_url or source.url),
                title=source.title,
                theme_hint=source.theme_hint,
                days=len(days),
                excerpt=source.excerpt,
            )
        )
    return selected


def build_context(week: Week, index: KnowledgeIndex, records: list[IntakeRecord]) -> DigestContext:
    """Everything `/digest` may draw on for `week`."""
    days = set(week.days)
    return DigestContext(
        week=week.key,
        start=week.start,
        end=week.end,
        articles=[
            PublishedArticle(
                date=a.date,
                url=config.ARTICLE_URL_TEMPLATE.format(date=a.date),
                title=a.title,
                themes=a.themes,
                body=a.body,
            )
            for a in sorted(index.articles, key=lambda a: a.date)
            if a.date in days
        ],
        published_sources=[
            PublishedSource(
                url=f.canonical_url or f.url,
                title=f.title,
                theme=f.theme,
                digest=f.digest,
                used_in=f.used_in,
            )
            for f in sorted(index.fiches, key=lambda f: f.date)
            if f.date in days
        ],
        uncovered_sources=select_uncovered(records, index, week),
        # No lived scene: the index does not read digests, so nothing would let it rest afterwards.
        positions=offer_positions(
            [p for p in load_positions() if p.type != "vécu"], index, before=week.end
        ),
    )
