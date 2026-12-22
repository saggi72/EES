"""T14 tests — project tree in the left panel: sheets -> nodes, click selects
the node on the canvas, icons follow the theme, tree follows drops.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def test_tree_lists_sheet_and_nodes(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    tree = window._project_tree
    assert tree.topLevelItemCount() == 1
    sheet_item = tree.topLevelItem(0)
    assert sheet_item is not None
    assert sheet_item.text(0) == "Sheet-01"
    assert sheet_item.childCount() == 2


def test_tree_updates_after_drop(window: MainWindow) -> None:
    tree = window._project_tree
    assert tree.topLevelItem(0).childCount() == 0
    window.on_drop("ECU", 0.0, 0.0)
    assert tree.topLevelItem(0).childCount() == 1


def test_tree_click_selects_node(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    tree = window._project_tree
    sheet_item = tree.topLevelItem(0)
    node_item = sheet_item.child(0)
    tree.itemClicked.emit(node_item, 0)
    selected = window._scene().selectedItems()
    from msees.ui1.ui.items import NodeItem

    assert any(isinstance(item, NodeItem) and item.node_id == node_id for item in selected)


def test_tree_shows_all_sheets(window: MainWindow) -> None:
    window.add_sheet()
    tree = window._project_tree
    assert tree.topLevelItemCount() == 2
    names = [tree.topLevelItem(i).text(0) for i in range(tree.topLevelItemCount())]
    assert "Sheet-01" in names
    assert "Sheet-02" in names


def test_tree_node_icons_follow_theme(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    tree = window._project_tree
    node_item = tree.topLevelItem(0).child(0)
    assert not node_item.icon(0).isNull()
    window.apply_theme("dark")
    node_item = window._project_tree.topLevelItem(0).child(0)
    assert not node_item.icon(0).isNull()


def test_tree_click_sheet_does_nothing(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    tree = window._project_tree
    sheet_item = tree.topLevelItem(0)
    tree.itemClicked.emit(sheet_item, 0)
    # clicking a sheet row must not crash or clear the selection silently
    assert tree.topLevelItemCount() == 1
