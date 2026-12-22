"""T19 tests — real keyboard shortcuts on the window: Ctrl+Z/Y undo/redo,
Ctrl+C/V copy/paste, Ctrl+D duplicate, Delete, F3/F7/F8 toggles.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    win.resize(1100, 750)
    win.show()
    qtbot.wait(10)
    return win


def _drop_one(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.canvas.setFocus()
    return node_id


def test_ctrl_z_undoes_drop(qtbot, window: MainWindow) -> None:
    node_id = _drop_one(window)
    QTest.keyClick(window.canvas, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert node_id not in window.project.nodes
    QTest.keyClick(window.canvas, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier)
    assert node_id in window.project.nodes


def test_ctrl_c_ctrl_v_copies(qtbot, window: MainWindow) -> None:
    _drop_one(window)
    QTest.keyClick(window.canvas, Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier)
    QTest.keyClick(window.canvas, Qt.Key.Key_V, Qt.KeyboardModifier.ControlModifier)
    assert len(window.project.nodes) == 2


def test_ctrl_d_duplicates(qtbot, window: MainWindow) -> None:
    _drop_one(window)
    QTest.keyClick(window.canvas, Qt.Key.Key_D, Qt.KeyboardModifier.ControlModifier)
    assert len(window.project.nodes) == 2


def test_delete_key_removes_selection(qtbot, window: MainWindow) -> None:
    node_id = _drop_one(window)
    QTest.keyClick(window.canvas, Qt.Key.Key_Delete)
    assert node_id not in window.project.nodes


def test_f3_toggles_snap(qtbot, window: MainWindow) -> None:
    before = window.object_snap()
    QTest.keyClick(window, Qt.Key.Key_F3)
    assert window.object_snap() != before
    QTest.keyClick(window, Qt.Key.Key_F3)
    assert window.object_snap() == before


def test_f7_toggles_grid(qtbot, window: MainWindow) -> None:
    before = window.canvas.grid_visible()
    QTest.keyClick(window, Qt.Key.Key_F7)
    assert window.canvas.grid_visible() != before


def test_f8_toggles_ortho(qtbot, window: MainWindow) -> None:
    before = window.ortho()
    QTest.keyClick(window, Qt.Key.Key_F8)
    assert window.ortho() != before
