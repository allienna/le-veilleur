"""The moon of the night an edition covers, as one character: Gmail drops inline SVG.

Same computation as site/src/lib/moon.ts, so the mail and the site show the same phase.
"""

from __future__ import annotations

import datetime as dt
import math

_JULIAN_OF_ORDINAL_ZERO = 1721424.5
_J2000 = 2451545.0


def _sin(degrees: float) -> float:
    return math.sin(math.radians(degrees))


def moon(date: str) -> str:
    """The phase at midnight UTC of `date`, an ISO date."""
    julian = dt.date.fromisoformat(date).toordinal() + _JULIAN_OF_ORDINAL_ZERO
    t = (julian - _J2000) / 36525
    elongation = (297.8502 + 445267.1115 * t) % 360
    sun = 357.5291 + 35999.0503 * t
    anomaly = 134.9634 + 477198.8676 * t
    angle = (
        180
        - elongation
        - 6.289 * _sin(anomaly)
        + 2.1 * _sin(sun)
        - 1.274 * _sin(2 * elongation - anomaly)
        - 0.658 * _sin(2 * elongation)
        - 0.214 * _sin(2 * anomaly)
        - 0.11 * _sin(elongation)
    )
    lit = (1 + math.cos(math.radians(angle))) / 2
    waxing = angle > 0
    if lit < 0.03:
        return "🌑"
    if lit > 0.97:
        return "🌕"
    if abs(lit - 0.5) < 0.06:
        return "🌓" if waxing else "🌗"
    if lit < 0.5:
        return "🌒" if waxing else "🌘"
    return "🌔" if waxing else "🌖"
