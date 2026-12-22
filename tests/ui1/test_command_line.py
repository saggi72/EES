"""T1 tests — command line (aliases, repeat, Esc), crosshair, numeric points,
ortho, status-bar SNAP/GRID/ORTHO buttons, move/copy/rotate/mirror/distribute.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.command_line import (  # noqa: E402
    parse_command,
    parse_number,
    parse_point,
    resolve_alias,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


class _KeyEvent:
    """Minimal key event accepted by CanvasView.keyPressEvent."""

    def __init__(self, key: int) -> None:
        self._key = key

    def key(self) -> int:
        return self._key

    def isAutoRepeat(self) -> bool:
        return False

    def accept(self) -> None:
        pass


def _click_scene(canvas, x: float, y: float) -> None:
    """Send a left-button press at scene position (x, y)."""
    pos = canvas.mapFromScene(QPointF(x, y))
    event = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(event)


def _select_all_nodes(window: MainWindow) -> None:
    for item in window.node_items():
        item.setSelected(True)


# ---------------------------------------------------------------- pure parsing
def test_alias_resolution() -> None:
    assert resolve_alias("m") == "MOVE"
    assert resolve_alias("CO") == "COPY"
    assert resolve_alias("ro") == "ROTATE"
    assert resolve_alias("MI") == "MIRROR"
    assert resolve_alias("w") == "WIRE"
    assert resolve_alias("xyz") is None


def test_parse_command() -> None:
    assert parse_command("m") == ("MOVE", [])
    assert parse_command("  co  ") == ("COPY", [])
    assert parse_command("") is None
    assert parse_command("nope") is None


def test_parse_point_variants() -> None:
    assert parse_point("100,50") == (100.0, 50.0, False)
    assert parse_point("100 50") == (100.0, 50.0, False)
    assert parse_point("@50,0") == (50.0, 0.0, True)
    assert parse_point("abc") is None
    assert parse_point("") is None


def test_parse_number() -> None:
    assert parse_number("90") == 90.0
    assert parse_number("-45.5") == -45.5
    assert parse_number("abc") is None


# ------------------------------------------------------------- command line UI
def test_command_line_enter_starts_move(qtbot, window: MainWindow) -> None:
    qtbot.keyClicks(window.command_line, "M")
    qtbot.keyClick(window.command_line, Qt.Key.Key_Return)
    assert window.active_command() == "MOVE"
    assert "điểm gốc" in window.command_prompt.text()


def test_enter_repeats_last_command(qtbot, window: MainWindow) -> None:
    assert window.canvas.grid_visible()
    qtbot.keyClicks(window.command_line, "GR")
    qtbot.keyClick(window.command_line, Qt.Key.Key_Return)
    assert not window.canvas.grid_visible()
    qtbot.keyClick(window.command_line, Qt.Key.Key_Return)  # empty Enter repeats GR
    assert window.canvas.grid_visible()


def test_esc_cancels_command(window: MainWindow) -> None:
    window.run_command("M")
    assert window.active_command() == "MOVE"
    window.canvas.keyPressEvent(_KeyEvent(Qt.Key.Key_Escape))  # type: ignore[arg-type]
    assert window.active_command() is None
    assert window.command_prompt.text() == "Lệnh:"


def test_unknown_command_reports(window: MainWindow) -> None:
    window.run_command("ZZZ")
    assert window.active_command() is None
    bar = window.statusBar()
    assert bar is not None
    assert "không hợp lệ" in bar.currentMessage()


def test_command_history_up_down(qtbot, window: MainWindow) -> None:
    qtbot.keyClicks(window.command_line, "F")
    qtbot.keyClick(window.command_line, Qt.Key.Key_Return)
    qtbot.keyClicks(window.command_line, "GR")
    qtbot.keyClick(window.command_line, Qt.Key.Key_Return)
    assert window.command_line.history() == ["F", "GR"]
    qtbot.keyClick(window.command_line, Qt.Key.Key_Up)
    assert window.command_line.text() == "GR"
    qtbot.keyClick(window.command_line, Qt.Key.Key_Up)
    assert window.command_line.text() == "F"
    qtbot.keyClick(window.command_line, Qt.Key.Key_Down)
    assert window.command_line.text() == "GR"


# ------------------------------------------------------------ move by points
def test_move_by_base_point_with_mouse(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.run_command("M")
    _click_scene(window.canvas, 10.0, 10.0)
    _click_scene(window.canvas, 60.0, 40.0)
    x, y = window.layout_model.get(node_id)
    assert (x, y) == pytest.approx((50.0, 30.0), abs=0.6)
    assert window.active_command() is None


def test_move_with_numeric_points(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.run_command("M")
    window.run_command("100,50")
    window.run_command("150,50")
    x, y = window.layout_model.get(node_id)
    assert (x, y) == pytest.approx((50.0, 0.0), abs=0.01)


def test_move_with_relative_point(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("@30,20")
    x, y = window.layout_model.get(node_id)
    assert (x, y) == pytest.approx((30.0, 20.0), abs=0.01)


def test_move_is_undoable(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    old = window.layout_model.get(node_id)
    _select_all_nodes(window)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    window.run_command("U")
    assert window.layout_model.get(node_id) == old


def test_ortho_constrains_second_point(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.set_ortho(True)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,30")  # dx > dy -> y forced to 0
    x, y = window.layout_model.get(node_id)
    assert y == pytest.approx(0.0, abs=0.01)
    assert x == pytest.approx(100.0, abs=0.01)


def test_copy_by_base_point(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    _select_all_nodes(window)
    window.run_command("CO")
    window.run_command("0,0")
    window.run_command("200,0")
    assert len(window.project.nodes) == 2
    positions = sorted(window.layout_model.get(nid) for nid in window.project.nodes)
    assert positions[0] == pytest.approx((0.0, 0.0), abs=0.01)
    assert positions[1] == pytest.approx((200.0, 0.0), abs=0.01)


def test_rotate_command(window: MainWindow) -> None:
    window.on_drop("ECU", 100.0, 0.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.run_command("RO")
    window.run_command("0,0")  # base point
    window.run_command("90")  # angle
    x, y = window.layout_model.get(node_id)
    assert (x, y) == pytest.approx((0.0, 100.0), abs=0.6)


def test_mirror_command(window: MainWindow) -> None:
    window.on_drop("ECU", 100.0, 20.0)
    node_id = next(iter(window.project.nodes))
    _select_all_nodes(window)
    window.run_command("MI")
    window.run_command("0,0")
    window.run_command("0,100")  # vertical axis -> x flips
    x, y = window.layout_model.get(node_id)
    assert (x, y) == pytest.approx((-100.0, 20.0), abs=0.6)


def test_distribute_selected(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("ECU", 100.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    _select_all_nodes(window)
    window.run_command("DI")
    xs = sorted(window.layout_model.get(nid)[0] for nid in window.project.nodes)
    assert xs == pytest.approx([0.0, 150.0, 300.0], abs=0.6)


# ------------------------------------------------------- status bar toggles
def test_status_buttons_toggle(window: MainWindow) -> None:
    assert window.object_snap()
    window.snap_button.click()
    assert not window.object_snap()
    window.snap_button.click()
    assert window.object_snap()
    assert window.canvas.grid_visible()
    window.grid_button.click()
    assert not window.canvas.grid_visible()
    window.grid_button.click()
    assert window.canvas.grid_visible()
    assert not window.ortho()
    window.ortho_button.click()
    assert window.ortho()
    window.ortho_button.click()
    assert not window.ortho()


def test_grid_action_and_button_stay_in_sync(window: MainWindow) -> None:
    window.set_grid_visible(False)
    assert not window.grid_button.isChecked()
    assert not window._grid_action.isChecked()
    window._grid_action.setChecked(True)
    assert window.grid_button.isChecked()
    assert window.canvas.grid_visible()


# ----------------------------------------------------------------- crosshair
def test_crosshair_tracks_cursor(window: MainWindow) -> None:
    canvas = window.canvas
    assert canvas.cursor_scene_pos() is None
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(300.0, 200.0),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    pos = canvas.cursor_scene_pos()
    assert pos is not None
    assert pos.x() != 0.0 or pos.y() != 0.0


def test_wire_command_toggles_wire_mode(window: MainWindow) -> None:
    assert not window.canvas.wire_mode()
    window.run_command("W")
    assert window.canvas.wire_mode()
    window.run_command("W")
    assert not window.canvas.wire_mode()
