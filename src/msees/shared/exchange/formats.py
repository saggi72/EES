"""SC-10 Data Exchange — format detection (M09.1 · WP9.1.1).

Detects XLSX/CSV/JSON/YAML by extension and content sniffing. Unknown files
are rejected with a clear message (REQ-IMP-001).
"""

from __future__ import annotations

import json
from pathlib import Path

SUPPORTED_FORMATS = ("xlsx", "csv", "json", "yaml")


class FormatError(Exception):
    """Raised when a file format is not supported."""


def detect_format(path: Path) -> str:
    """Return 'xlsx', 'csv', 'json' or 'yaml'; raise FormatError otherwise."""
    suffix = path.suffix.lower()
    if suffix == ".xlsx":
        return "xlsx"
    if suffix == ".csv":
        return "csv"
    if suffix == ".json":
        return "json"
    if suffix in (".yaml", ".yml"):
        return "yaml"
    raise FormatError(f"Unsupported file format: {path.name}")


def sniff_json(path: Path) -> bool:
    """Return True when the file parses as JSON."""
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False
    return True
