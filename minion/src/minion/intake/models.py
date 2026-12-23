"""Boundary models for the intake archive: one JSON document per run date."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["IntakeRecord", "IntakeSource"]


class IntakeSource(BaseModel):
    """One successfully scraped source, reduced to what a later digest needs.

    Whether it was cited is deliberately absent: the published article already says so.
    """

    model_config = ConfigDict(extra="forbid")

    url: str
    final_url: str | None = None
    title: str
    theme_hint: str
    weight: float = 1.0
    excerpt: str


class IntakeRecord(BaseModel):
    """Everything one run read."""

    model_config = ConfigDict(extra="forbid")

    date: str
    sources: list[IntakeSource]
