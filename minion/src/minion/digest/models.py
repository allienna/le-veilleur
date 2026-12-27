"""What `/digest` reads. Its output is a `GeneratedArticle`, like the daily one."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from minion.voice import OfferedPosition

__all__ = ["DigestContext", "PublishedArticle", "PublishedSource", "UncoveredSource"]


class PublishedArticle(BaseModel):
    """One of the week's articles, in full."""

    model_config = ConfigDict(extra="forbid")

    date: str
    url: str
    title: str
    themes: list[str]
    body: str


class PublishedSource(BaseModel):
    """A source the week's articles cited, with its fiche's short sections."""

    model_config = ConfigDict(extra="forbid")

    url: str
    title: str
    theme: str
    digest: str
    used_in: list[str]


class UncoveredSource(BaseModel):
    """A source the week's runs read but no article cited. `days` counts the days it came in."""

    model_config = ConfigDict(extra="forbid")

    url: str
    title: str
    theme_hint: str
    days: int
    excerpt: str


class DigestContext(BaseModel):
    """The whole week, as handed to `/digest`."""

    model_config = ConfigDict(extra="forbid")

    week: str
    start: str
    end: str
    articles: list[PublishedArticle]
    published_sources: list[PublishedSource]
    uncovered_sources: list[UncoveredSource]
    positions: list[OfferedPosition] = []
