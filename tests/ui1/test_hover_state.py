"""T16 tests — node hover state is distinct from normal/selected/locked/error.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QPointF

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.items import NodeItem  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _node_item(window: MainWindow) -> NodeItem:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    return item


def _hover(item: NodeItem, enter: bool) -> None:
    if enter:
        item.hoverEnterEvent(None)
    else:
        item.hoverLeaveEvent(None)


def test_hover_sets_and_clears_flag(window: MainWindow) -> None:
    item = _node_item(window)
    assert not item._hovered
    _hover(item, True)
    assert item._hovered
    _hover(item, False)
    assert not item._hovered


def test_hover_does_not_change_selection(window: MainWindow) -> None:
    item = _node_item(window)
    _hover(item, True)
    assert not item.isSelected()


def test_hover_does_not_change_lock(window: MainWindow) -> None:
    item = _node_item(window)
    window.set_node_locked(item.node_id, True)
    _hover(item, True)
    assert item.is_locked()
    assert item._hovered


def test_hover_paint_does_not_crash(window: MainWindow) -> None:
    item = _node_item(window)
    _hover(item, True)
    # painting through the scene must not raise with the hover border
    window._scene().update()
    assert item.boundingRect().width() > 0


def test_hover_position_unchanged(window: MainWindow) -> None:
    item = _node_item(window)
    pos = QPointF(item.pos())
    _hover(item, True)
    _hover(item, False)
    assert item.pos() == pos
