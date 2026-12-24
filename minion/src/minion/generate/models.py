"""Minion-internal generation artefact models.

Intermediate pipeline values, carried in the orchestrator data bag between the `assemble`,
`generate` and `validate_output` steps. Every value crossing a step boundary is one of these
Pydantic models, never a raw dict.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from minion.knowledge.models import BackgroundFiche, MemoryEntry
from minion.voice import OfferedPosition


class ContextSource(BaseModel):
    """One scraped source as handed to `/generate` (the OK-source subset of a ScrapedSource)."""

    model_config = ConfigDict(extra="forbid")

    url: str
    title: str
    markdown: str
    # The keyword classifier's guess (generate/classify.py), shown to /generate so it sees the
    # day's mix. Empty outside `assemble` — fiches and tests build sources without one.
    theme_hint: str = ""
    # Where `url` lands after redirects, for the fiche. Never serialized: the model must cite `url`
    # byte for byte, and showing it a second link would invite it to cite the wrong one.
    final_url: str | None = Field(default=None, exclude=True)


class AssembledContext(BaseModel):
    """The deterministic context bundle the `generate` step passes to `/generate`."""

    model_config = ConfigDict(extra="forbid")

    sources: list[ContextSource]
    # Past articles today's one may point back to; empty when the knowledge index is unavailable.
    memory: list[MemoryEntry] = []
    # Every past fiche, for /generate to search; written to a file of its own (generate/runner.py).
    background: list[BackgroundFiche] = []
    # What the author thinks and lived: the only source of a « je ».
    positions: list[OfferedPosition] = []

    @property
    def past_urls(self) -> set[str]:
        """The past articles today's one may link to."""
        return {m.url for m in self.memory} | {u for f in self.background for u in f.articles}

    @property
    def position_ids(self) -> set[str]:
        """The notebook entries today's article may declare."""
        return {p.id for p in self.positions}


class ArticleFrontmatter(BaseModel):
    """Astro frontmatter for the generated article — the site's `articles` collection.

    Source of truth: site/src/content/config.ts. `image` is the hero filename the `imagen`
    step fills in and is empty at generation time. `sources` is absent by design: it is
    derived from the body's Sources list at serialization time rather than trusted to the
    model, so it cannot drift from what the article actually cites.
    """

    model_config = ConfigDict(extra="forbid")

    title: str
    date: str
    themes: list[str]
    # Ids of the notebook entries (minion/voice) the article draws on.
    positions: list[str] = []
    image: str = ""


class GenerateInvocation(BaseModel):
    """One `/generate` CLI call's result: the artefact text plus usage telemetry.

    `text` is the raw artefact the step parses into a `GeneratedArticle`. `cost_usd`/`tokens`
    come from `claude --output-format json` (`total_cost_usd` + `usage`); both are None when the
    CLI did not report them — an older or plain output shape, which is a supported fallback.
    """

    model_config = ConfigDict(extra="forbid")

    text: str
    cost_usd: float | None = None
    tokens: int | None = None


class GeneratedArticle(BaseModel):
    """The artefact produced by one `/generate` call (theme + article + linkedin + image prompt)."""

    model_config = ConfigDict(extra="forbid")

    theme: str
    frontmatter: ArticleFrontmatter
    body: str
    linkedin: str
    image_prompt: str


class ValidationError(BaseModel):
    """A single deterministic validation failure (fed back into the retry loop, FR-6)."""

    model_config = ConfigDict(extra="forbid")

    code: str
    message: str


class ValidationReport(BaseModel):
    """The outcome of validating an article — the gate-of-record artefact."""

    model_config = ConfigDict(extra="forbid")

    errors: list[ValidationError]

    @property
    def ok(self) -> bool:
        return not self.errors
