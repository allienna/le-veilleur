"""Style measurements of a generated article: logged, never blocking.

A retry costs minutes and a mechanical rule does not give taste, but these numbers show whether the
writing drifts back to what `/generate` calls bland. Pure, no I/O.
"""

from __future__ import annotations

import re

from minion.generate.models import GeneratedArticle
from minion.publish.serialize import count_sources

_QUOTED = re.compile(r"«.*?»|“.*?”|\"[^\"]*\"|^>.*$", re.DOTALL | re.MULTILINE)
_FIRST_PERSON = re.compile(r"\b(?:je|j['\u2019]|me|m['\u2019]|moi|mon|ma|mes)(?!\w)", re.IGNORECASE)
# From the spec's « What makes an article bland » list.
_BANNED = re.compile(
    r"c['\u2019]est précieux|font réfléchir|détail marquant|le vrai sujet n['\u2019]est pas"
    r"|même logique côté|et chez vous|on ne le pilote pas",
    re.IGNORECASE,
)


def measure_style(article: GeneratedArticle) -> dict[str, object]:
    """What to log about an article's form."""
    text = re.split(r"\n(?:---|## )", article.body)[0]
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    prose = "\n\n".join(b for b in blocks if not b.startswith("#"))
    return {
        "words": len(prose.split()),
        "sources": count_sources(article.body),
        "headings": len(re.findall(r"^### ", text, re.MULTILINE)),
        "questionTitle": article.frontmatter.title.rstrip().endswith("?"),
        "questionEnding": prose.rstrip().endswith("?"),
        "bannedPhrases": [m.lower() for m in _BANNED.findall(prose)],
        "positions": article.frontmatter.positions,
        # A « je » no declared position backs: the one number that must stay at zero.
        "unbackedFirstPerson": 0
        if article.frontmatter.positions
        else len(_FIRST_PERSON.findall(_QUOTED.sub(" ", f"{prose}\n\n{article.linkedin}"))),
    }
