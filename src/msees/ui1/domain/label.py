"""UI-1 wire label (F3) — the single place for the label convention.

Convention (TBD): ``<số dây>_<tiết diện> <màu> <loại dây>``,
e.g. ``912/5_0.35 B FLRY-A``. Replace only this function when the
convention is confirmed.
"""

from __future__ import annotations

from msees.ui1.domain.model import Wire


def format_wire_label(wire: Wire) -> str:
    """Return the canvas label of *wire* from its attributes."""
    number = wire.segment_ref or wire.wire_number
    head = f"{number}_{wire.cross_section}" if wire.cross_section else number
    parts = [head, wire.color, wire.wire_type]
    return " ".join(part for part in parts if part)
