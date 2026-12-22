"""The knowledge index, as emitted by site/src/pages/knowledge.json.ts.

Unknown keys are ignored, unlike the models of values this package produces itself: the site and
the image deploy separately, so a new key on the site must not blind a running Minion.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["KnowledgeIndex", "KnownArticle", "KnownFiche"]


class KnownArticle(BaseModel):
    """One published article. `body` is its full markdown."""

    model_config = ConfigDict(extra="ignore")

    date: str
    title: str
    themes: list[str] = []
    body: str = ""


class KnownFiche(BaseModel):
    """One published fiche. `digest` is its body without « Analyse approfondie »."""

    model_config = ConfigDict(extra="ignore")

    slug: str
    date: str
    title: str
    url: str
    canonical_url: str | None = None
    theme: str = "Autre"
    keywords: list[str] = []
    used_in: list[str] = []
    digest: str = ""


class KnowledgeIndex(BaseModel):
    """Everything published so far. Empty when the index could not be loaded."""

    model_config = ConfigDict(extra="ignore")

    articles: list[KnownArticle] = []
    fiches: list[KnownFiche] = []
