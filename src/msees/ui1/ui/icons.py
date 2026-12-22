"""UI-1 icon loader — QIcon from the self-drawn SVG set in ``ui/icons/``.

Icons are cached per name; a missing file returns an empty QIcon instead of
crashing so a broken install still starts.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QIcon

ICON_DIR = Path(__file__).resolve().parent / "icons"

#: Node kind -> icon name (10 kinds).
NODE_ICONS: dict[str, str] = {
    "ECU": "node-ecu",
    "CONNECTOR": "node-connector",
    "SPLICE": "node-splice",
    "FUSE": "node-fuse",
    "MASS": "node-mass",
    "CROSS_REF": "node-cross-ref",
    "BREAKOUT": "node-breakout",
    "LOAD": "node-load",
    "BATTERY": "node-battery",
    "GROUND": "node-ground",
}

_cache: dict[str, QIcon] = {}


def icon_path(name: str) -> Path:
    """Return the SVG path of *name*."""
    return ICON_DIR / f"{name}.svg"


def icon(name: str) -> QIcon:
    """Return the cached QIcon for *name* (empty when the file is missing)."""
    cached = _cache.get(name)
    if cached is not None:
        return cached
    path = icon_path(name)
    loaded = QIcon(str(path)) if path.exists() else QIcon()
    _cache[name] = loaded
    return loaded


def node_icon(kind: str) -> QIcon:
    """Return the icon of a node kind (empty for unknown kinds)."""
    name = NODE_ICONS.get(kind)
    return icon(name) if name is not None else QIcon()


def available_icons() -> list[str]:
    """Return every icon name present on disk (sorted)."""
    return sorted(path.stem for path in ICON_DIR.glob("*.svg"))
