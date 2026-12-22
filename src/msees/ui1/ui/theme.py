"""UI-1 themes (light/dark) — QSS for the window chrome and canvas colours.

The canvas keeps its own palette (background, grid, crosshair, wire, text)
so switching theme repaints the scene without touching the domain model.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CanvasPalette:
    """Colours used by the canvas and the scene items."""

    background: str
    grid: str
    crosshair: str
    wire: str
    text: str
    node_fill: str
    node_header: str
    node_border: str
    zone_text: str


LIGHT_CANVAS = CanvasPalette(
    background="#fafafa",
    grid="#e0e0e0",
    crosshair="#b0bec5",
    wire="#2e7d32",
    text="#212121",
    node_fill="#ffffff",
    node_header="#e3f2fd",
    node_border="#546e7a",
    zone_text="#90a4ae",
)

DARK_CANVAS = CanvasPalette(
    background="#263238",
    grid="#37474f",
    crosshair="#78909c",
    wire="#66bb6a",
    text="#eceff1",
    node_fill="#37474f",
    node_header="#455a64",
    node_border="#90a4ae",
    zone_text="#607d8b",
)

LIGHT_QSS = """
QMainWindow, QWidget { background: #f5f5f5; color: #212121; }
QToolBar { background: #eceff1; border-bottom: 1px solid #cfd8dc; spacing: 2px; }
QToolButton { padding: 2px 4px; border-radius: 3px; }
QToolButton:hover { background: #cfd8dc; }
QToolButton:checked { background: #bbdefb; }
QMenuBar { background: #eceff1; }
QMenuBar::item:selected { background: #cfd8dc; }
QStatusBar { background: #eceff1; }
QTabBar::tab { background: #e0e0e0; padding: 4px 10px; }
QTabBar::tab:selected { background: #ffffff; border-bottom: 2px solid #1565c0; }
QLineEdit, QComboBox, QDoubleSpinBox { background: #ffffff; border: 1px solid #b0bec5;
    border-radius: 3px; padding: 2px 4px; }
QTableWidget { background: #ffffff; gridline-color: #e0e0e0; }
QHeaderView::section { background: #eceff1; border: 1px solid #cfd8dc; padding: 3px; }
QDockWidget::title { background: #eceff1; padding: 3px; }
"""

DARK_QSS = """
QMainWindow, QWidget { background: #263238; color: #eceff1; }
QToolBar { background: #37474f; border-bottom: 1px solid #455a64; spacing: 2px; }
QToolButton { padding: 2px 4px; border-radius: 3px; }
QToolButton:hover { background: #455a64; }
QToolButton:checked { background: #1565c0; }
QMenuBar { background: #37474f; }
QMenuBar::item:selected { background: #455a64; }
QMenu { background: #37474f; color: #eceff1; }
QMenu::item:selected { background: #1565c0; }
QStatusBar { background: #37474f; }
QTabBar::tab { background: #37474f; padding: 4px 10px; }
QTabBar::tab:selected { background: #455a64; border-bottom: 2px solid #42a5f5; }
QLineEdit, QComboBox, QDoubleSpinBox { background: #455a64; color: #eceff1;
    border: 1px solid #607d8b; border-radius: 3px; padding: 2px 4px; }
QTableWidget { background: #37474f; color: #eceff1; gridline-color: #455a64; }
QHeaderView::section { background: #455a64; color: #eceff1; border: 1px solid #607d8b;
    padding: 3px; }
QDockWidget::title { background: #37474f; padding: 3px; }
QListWidget { background: #37474f; color: #eceff1; }
QScrollBar:vertical { background: #37474f; width: 12px; }
QScrollBar::handle:vertical { background: #607d8b; border-radius: 4px; min-height: 20px; }
QScrollBar:horizontal { background: #37474f; height: 12px; }
QScrollBar::handle:horizontal { background: #607d8b; border-radius: 4px; min-width: 20px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
"""

THEMES = ("light", "dark")


def qss_for(theme: str) -> str:
    """Return the stylesheet of *theme* (light when unknown)."""
    return DARK_QSS if theme == "dark" else LIGHT_QSS


def canvas_palette(theme: str) -> CanvasPalette:
    """Return the canvas palette of *theme* (light when unknown)."""
    return DARK_CANVAS if theme == "dark" else LIGHT_CANVAS
