"""The author's notebook of positions: the only source of a « je » in an article.

`positions.md` is package data, so it ships with the code and cannot be missing from the image.
"""

from __future__ import annotations

import datetime as dt
import re
from importlib.resources import files
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from minion import config
from minion.knowledge.models import KnowledgeIndex

__all__ = ["OfferedPosition", "Position", "load_positions", "offer_positions", "parse_positions"]

_ENTRY = re.compile(r"^## +", re.MULTILINE)


class Position(BaseModel):
    """One entry of the notebook."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    type: Literal["conviction", "agacement", "vécu"]
    topics: list[str] = Field(min_length=1)
    text: str = Field(min_length=1)


class OfferedPosition(Position):
    """A position as shown to `/generate`, with the last article that used it."""

    last_used: str | None = None


def parse_positions(markdown: str) -> list[Position]:
    """Parse the notebook; a malformed or duplicate entry raises, which the tests catch."""
    positions: list[Position] = []
    for entry in _ENTRY.split(markdown)[1:]:
        head, _, text = entry.partition("\n\n")
        name, *lines = head.splitlines()
        pairs = (line.partition(":") for line in lines)
        fields = {key.strip(): value.strip() for key, _, value in pairs}
        positions.append(
            Position.model_validate(
                {
                    "id": name.strip(),
                    "type": fields.get("type"),
                    "topics": [t.strip() for t in fields.get("sujets", "").split(",") if t.strip()],
                    "text": text.strip(),
                }
            )
        )
    if len({p.id for p in positions}) != len(positions):
        raise ValueError("duplicate position id")
    return positions


def load_positions() -> list[Position]:
    """The notebook shipped with this package."""
    return parse_positions(files(__name__).joinpath("positions.md").read_text(encoding="utf-8"))


def offer_positions(
    positions: list[Position], index: KnowledgeIndex, *, before: str
) -> list[OfferedPosition]:
    """The positions an article dated `before` may use.

    A lived scene told again too soon sounds like a tic, so it is withheld for ANECDOTE_REST. With
    an empty index nobody knows what was told: every scene is withheld.
    """
    rested = (dt.date.fromisoformat(before) - config.ANECDOTE_REST).isoformat()
    offered: list[OfferedPosition] = []
    for position in positions:
        used = [a.date for a in index.articles if a.date < before and position.id in a.positions]
        last_used = max(used, default=None)
        if position.type == "vécu" and (
            not index.articles or (last_used is not None and last_used >= rested)
        ):
            continue
        offered.append(OfferedPosition(**position.model_dump(), last_used=last_used))
    return offered
