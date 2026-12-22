"""UI-1 icon loader — QIcon from the self-drawn SVG set in ``ui/icons/``.

Icons are cached per (name, theme); the dark theme recolours the same SVG to
a light stroke so the toolbar stays readable. A missing file returns an empty
QIcon instead of crashing so a broken install still starts.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QColor, QIcon, QPainter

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

DARK_STROKE = "#eceff1"

_cache: dict[tuple[str, str], QIcon] = {}


def icon_path(name: str) -> Path:
    """Return the SVG path of *name*."""
    return ICON_DIR / f"{name}.svg"


def _recolour(loaded: QIcon, colour: str) -> QIcon:
    """Return a copy of *loaded* whose strokes are painted in *colour*."""
    result = QIcon()
    for size in (16, 18, 24, 32, 48):
        pixmap = loaded.pixmap(size, size)
        if pixmap.isNull():
            continue
        painter = QPainter(pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(pixmap.rect(), QColor(colour))
        painter.end()
        result.addPixmap(pixmap)
    return result


def icon(name: str, theme: str = "light") -> QIcon:
    """Return the cached QIcon for *name* (empty when the file is missing)."""
    key = (name, theme)
    cached = _cache.get(key)
    if cached is not None:
        return cached
    path = icon_path(name)
    if not path.exists():
        empty = QIcon()
        _cache[key] = empty
        return empty
    loaded = QIcon(str(path))
    if theme == "dark":
        loaded = _recolour(loaded, DARK_STROKE)
    _cache[key] = loaded
    return loaded


def node_icon(kind: str, theme: str = "light") -> QIcon:
    """Return the icon of a node kind (empty for unknown kinds)."""
    name = NODE_ICONS.get(kind)
    return icon(name, theme) if name is not None else QIcon()


def available_icons() -> list[str]:
    """Return every icon name present on disk (sorted)."""
    return sorted(path.stem for path in ICON_DIR.glob("*.svg"))
