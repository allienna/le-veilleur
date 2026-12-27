"""Dates in French words, without depending on the container's locale."""

from __future__ import annotations

import datetime as dt

_DAYS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
_MONTHS = (
    "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
)


def day_number(day: dt.date) -> str:
    return "1er" if day.day == 1 else str(day.day)


def month_name(day: dt.date) -> str:
    return _MONTHS[day.month - 1]


def weekday_name(day: dt.date) -> str:
    return _DAYS[day.weekday()]


def day_label(day: dt.date) -> str:
    """« 26 décembre »."""
    return f"{day_number(day)} {month_name(day)}"
