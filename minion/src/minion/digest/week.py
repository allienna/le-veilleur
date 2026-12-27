"""ISO weeks, Monday to Sunday — the period a digest covers and the key it is filed under."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass

_MONTHS = (
    "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
)

_WEEK = re.compile(r"^(\d{4})-[Ww](\d{2})$")


def _day(day: dt.date) -> str:
    return "1er" if day.day == 1 else str(day.day)


def _month(day: dt.date) -> str:
    return _MONTHS[day.month - 1]


@dataclass(frozen=True)
class Week:
    """One ISO week. `key` is lowercase because it becomes a site URL."""

    key: str
    start: str
    end: str

    @classmethod
    def containing(cls, day: dt.date) -> Week:
        year, number, _ = day.isocalendar()
        return cls._of(year, number)

    @classmethod
    def parse(cls, value: str) -> Week:
        """Parse `2026-W51`. Raises `ValueError` on anything else, a week 54 included."""
        match = _WEEK.match(value)
        if match is None:
            raise ValueError(f"week must look like 2026-W51: {value}")
        return cls._of(int(match[1]), int(match[2]))

    @classmethod
    def _of(cls, year: int, number: int) -> Week:
        monday = dt.date.fromisocalendar(year, number, 1)
        sunday = monday + dt.timedelta(days=6)
        return cls(f"{year}-w{number:02d}", monday.isoformat(), sunday.isoformat())

    @property
    def label(self) -> str:
        """« semaine du 21 au 27 décembre », « semaine du 28 décembre au 3 janvier »."""
        first, last = dt.date.fromisoformat(self.start), dt.date.fromisoformat(self.end)
        start = _day(first) if first.month == last.month else f"{_day(first)} {_month(first)}"
        return f"semaine du {start} au {_day(last)} {_month(last)}"

    @property
    def days(self) -> list[str]:
        monday = dt.date.fromisoformat(self.start)
        return [(monday + dt.timedelta(days=i)).isoformat() for i in range(7)]
