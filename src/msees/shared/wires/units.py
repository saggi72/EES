"""Unit conversion (REQ-ENG-004): mm <-> inch with error < 1e-9.

All engineering values carry an explicit unit; conversions are exact
multiplications by the defined constant (no rounding at conversion time).
"""

from __future__ import annotations

MM_PER_INCH = 25.4


def mm_to_inch(value_mm: float) -> float:
    """Convert millimetres to inches."""
    return value_mm / MM_PER_INCH


def inch_to_mm(value_inch: float) -> float:
    """Convert inches to millimetres."""
    return value_inch * MM_PER_INCH
