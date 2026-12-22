"""Which sources does the published article actually cite?

Deterministic, no I/O — same spirit as `minion.generate.assemble`. Ficheing every ingested
source would multiply LLM calls by however many `assemble` retained (up to `MAX_GENERATE_
INPUT_TOKENS` worth), most of which a given article never ends up citing. Ficheing only the
cited ones bounds the cost and matches the legacy Astro schema's `used_in` semantics (a fiche
belongs to the article dates that actually referenced it).

"Cited" means `source.url` is the exact target of a markdown link in the article body. A plain
substring test is not enough: a newsletter's home page (`https://programmingdigest.net/`) is a
prefix of every link it sends, so citing any of them used to fiche the home page too.
"""

from __future__ import annotations

import re

from minion.generate.models import ContextSource

# A link target: up to the first space, allowing one level of balanced parentheses in the URL.
_LINK_TARGET = re.compile(r"\]\(((?:[^\s()]|\([^\s()]*\))+)")


def extract_cited_sources(article_body: str, sources: list[ContextSource]) -> list[ContextSource]:
    """Return the `sources` whose URL is linked from `article_body`, in `sources` order."""
    targets = set(_LINK_TARGET.findall(article_body))
    return [source for source in sources if source.url in targets]
