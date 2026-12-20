"""UI-1 label convention config (F-C) — ``label_format.json`` load/save.

The file holds the wire-label template so the convention is configurable
without touching code. Missing or broken files fall back to the default.
"""

from __future__ import annotations

import json
from pathlib import Path

from msees.ui1.domain.label import DEFAULT_TEMPLATE

FORMAT_VERSION = 1
DEFAULT_CONFIG_PATH = Path("label_format.json")


def load_label_template(path: Path = DEFAULT_CONFIG_PATH) -> str:
    """Return the template stored in *path*, or the default when unavailable."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return DEFAULT_TEMPLATE
    template = data.get("template")
    if not isinstance(template, str) or not template.strip():
        return DEFAULT_TEMPLATE
    return template


def save_label_template(template: str, path: Path = DEFAULT_CONFIG_PATH) -> Path:
    """Write *template* to *path* as JSON and return the path."""
    data = {"format_version": FORMAT_VERSION, "template": template}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
