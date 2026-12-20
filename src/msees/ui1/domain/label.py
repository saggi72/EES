"""UI-1 wire label (F3/F-C) — the single place for the label convention.

The convention is a template string with placeholders ``{segment}``,
``{cross_section}``, ``{color}``, ``{wire_type}`` and ``{number}``. The
default is ``<số đoạn>_<tiết diện> <màu> <loại dây>``, e.g.
``912/5_0.35 B FLRY-A``. The template is stored in ``label_format.json``
(see ``io/label_config.py``) so it is not hard-coded in the UI.
"""

from __future__ import annotations

from msees.ui1.domain.model import Wire

DEFAULT_TEMPLATE = "{segment}_{cross_section} {color} {wire_type}"

PLACEHOLDERS = ("segment", "cross_section", "color", "wire_type", "number")


def _clean(text: str) -> str:
    """Collapse whitespace and drop separators left by empty fields."""
    text = " ".join(text.split())
    text = text.replace("_ ", " ").replace(" _", " ")
    return text.strip("_ ")


def format_wire_label(wire: Wire, template: str = DEFAULT_TEMPLATE) -> str:
    """Return the canvas label of *wire* rendered from *template*."""
    values = {
        "segment": wire.segment_ref or wire.wire_number,
        "cross_section": wire.cross_section,
        "color": wire.color,
        "wire_type": wire.wire_type,
        "number": wire.wire_number,
    }
    try:
        rendered = template.format(**values)
    except (KeyError, IndexError, ValueError):
        rendered = DEFAULT_TEMPLATE.format(**values)
    return _clean(rendered)
