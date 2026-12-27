"""ISO weeks, Monday to Sunday — the period a digest covers and the key it is filed under."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass

from minion.dates import day_label, day_number

_WEEK = re.compile(r"^(\d{4})-[Ww](\d{2})$")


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
        start = day_number(first) if first.month == last.month else day_label(first)
        return f"semaine du {start} au {day_label(last)}"

    @property
    def days(self) -> list[str]:
        monday = dt.date.fromisoformat(self.start)
        return [(monday + dt.timedelta(days=i)).isoformat() for i in range(7)]
