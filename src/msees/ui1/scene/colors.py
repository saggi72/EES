"""UI-1 wire colour mapping (F3) — wire colour attribute to pen colour.

Convention (TBD): short letter codes used in harness drawings. Replace only
this mapping when the convention is confirmed.
"""

from __future__ import annotations

from msees.ui1.constants import DEFAULT_WIRE_COLOR, WIRE_COLOR_MAP


def wire_pen_color(color: str) -> str:
    """Return the pen colour for a wire colour code (fallback: default)."""
    return WIRE_COLOR_MAP.get(color.strip().upper(), DEFAULT_WIRE_COLOR)
