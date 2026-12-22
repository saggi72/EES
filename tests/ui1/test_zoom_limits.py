"""T24 tests — zoom is clamped to the CAD range [ZOOM_MIN, ZOOM_MAX].
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.constants import ZOOM_MAX, ZOOM_MIN  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def test_zoom_in_clamped_at_max(window: MainWindow) -> None:
    for _ in range(60):
        window.canvas.zoom_in()
    assert window.canvas.zoom_level() <= ZOOM_MAX + 1e-6


def test_zoom_out_clamped_at_min(window: MainWindow) -> None:
    for _ in range(120):
        window.canvas.zoom_out()
    assert window.canvas.zoom_level() >= ZOOM_MIN - 1e-6


def test_zoom_still_works_inside_range(window: MainWindow) -> None:
    window.canvas.fit()
    before = window.canvas.zoom_level()
    window.canvas.zoom_in()
    assert window.canvas.zoom_level() > before
    window.canvas.zoom_out()
    assert window.canvas.zoom_level() < before * 1.01


def test_fit_recovers_after_extreme_zoom(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    for _ in range(60):
        window.canvas.zoom_in()
    window.canvas.fit()
    level = window.canvas.zoom_level()
    assert ZOOM_MIN <= level <= ZOOM_MAX
