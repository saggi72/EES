"""T2 tests — object snap: candidates (pin/endpoint/midpoint/intersection/centre),
nearest-point search, canvas marker, snapped point picking, SNAP toggle.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.scene.snap import (  # noqa: E402
    SnapCandidate,
    find_snap,
    polyline_intersections,
    polyline_midpoint,
    segment_intersection,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _move_to(canvas, x: float, y: float) -> None:
    pos = canvas.mapFromScene(QPointF(x, y))
    event = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(pos),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(event)


def _click_at(canvas, x: float, y: float) -> None:
    pos = canvas.mapFromScene(QPointF(x, y))
    event = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(event)


# ------------------------------------------------------------- pure functions
def test_find_snap_nearest_within_radius() -> None:
    candidates = [
        SnapCandidate("PIN", 0.0, 0.0),
        SnapCandidate("MIDPOINT", 10.0, 0.0),
        SnapCandidate("CENTER", 100.0, 100.0),
    ]
    result = find_snap(candidates, 9.0, 1.0)
    assert result is not None
    assert result.kind == "MIDPOINT"
    assert (result.x, result.y) == (10.0, 0.0)


def test_find_snap_outside_radius() -> None:
    candidates = [SnapCandidate("PIN", 0.0, 0.0)]
    assert find_snap(candidates, 50.0, 50.0, radius=12.0) is None
    assert find_snap([], 0.0, 0.0) is None


def test_segment_intersection() -> None:
    assert segment_intersection((0.0, 0.0), (10.0, 0.0), (5.0, -5.0), (5.0, 5.0)) == (5.0, 0.0)
    # parallel
    assert segment_intersection((0.0, 0.0), (10.0, 0.0), (0.0, 5.0), (10.0, 5.0)) is None
    # outside the segment
    assert segment_intersection((0.0, 0.0), (10.0, 0.0), (20.0, -5.0), (20.0, 5.0)) is None


def test_polyline_intersections() -> None:
    first = [(0.0, 0.0), (10.0, 0.0)]
    second = [(5.0, -5.0), (5.0, 5.0)]
    assert polyline_intersections(first, second) == [(5.0, 0.0)]


def test_polyline_midpoint_by_length() -> None:
    # L-shape: 10 right then 10 down -> midpoint at (10, 0)
    points = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    assert polyline_midpoint(points) == (10.0, 0.0)
    assert polyline_midpoint([(3.0, 4.0)]) is None


# ------------------------------------------------------------ window candidates
def test_snap_candidates_include_pins_and_centres(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    candidates = window.snap_candidates()
    kinds = {candidate.kind for candidate in candidates}
    assert "PIN" in kinds
    assert "CENTER" in kinds
    pin_count = sum(1 for candidate in candidates if candidate.kind == "PIN")
    assert pin_count == 4  # ECU default pins


def test_snap_candidates_include_wire_midpoint_and_intersection(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.on_drop("ECU", 150.0, 200.0)
    window.on_drop("CONNECTOR", 150.0, -200.0)
    ecu_a, connector_a, ecu_b, connector_b = list(window.project.nodes)
    item_a = window.node_item(ecu_a)
    item_b = window.node_item(connector_a)
    item_c = window.node_item(ecu_b)
    item_d = window.node_item(connector_b)
    assert item_a and item_b and item_c and item_d
    window.create_wire(item_a.pins[0], item_b.pins[0])
    window.create_wire(item_c.pins[0], item_d.pins[0])
    kinds = {candidate.kind for candidate in window.snap_candidates()}
    assert "MIDPOINT" in kinds
    assert "ENDPOINT" in kinds
    assert "INTERSECTION" in kinds


def test_snap_at_respects_toggle(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    pin = window.node_item(next(iter(window.project.nodes)))
    assert pin is not None
    pin_pos = pin.pins[0].scenePos()
    snapped = window.snap_at(pin_pos.x() + 3.0, pin_pos.y() + 2.0)
    assert snapped is not None
    assert snapped == pytest.approx((pin_pos.x(), pin_pos.y()), abs=0.01)
    window.set_object_snap(False)
    assert window.snap_at(pin_pos.x() + 3.0, pin_pos.y() + 2.0) is None


# --------------------------------------------------------------- canvas marker
def test_canvas_shows_snap_marker_near_pin(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    pin = window.node_item(next(iter(window.project.nodes)))
    assert pin is not None
    pin_pos = pin.pins[0].scenePos()
    _move_to(window.canvas, pin_pos.x() + 2.0, pin_pos.y() + 2.0)
    marker = window.canvas.snap_result()
    assert marker is not None
    assert marker[0] == "PIN"


def test_canvas_marker_clears_far_away(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    _move_to(window.canvas, 500.0, 500.0)
    assert window.canvas.snap_result() is None


def test_canvas_marker_off_when_snap_disabled(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    pin = window.node_item(next(iter(window.project.nodes)))
    assert pin is not None
    pin_pos = pin.pins[0].scenePos()
    window.set_object_snap(False)
    _move_to(window.canvas, pin_pos.x() + 2.0, pin_pos.y() + 2.0)
    assert window.canvas.snap_result() is None


def test_command_point_pick_uses_snap(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    # select the connector so MOVE has a target
    connector_item.setSelected(True)
    window.run_command("M")
    # first point: near the ECU pin 0 (should snap exactly onto it)
    pin_pos = ecu_item.pins[0].scenePos()
    _click_at(window.canvas, pin_pos.x() + 3.0, pin_pos.y() + 3.0)
    assert window._command_points[0] == pytest.approx((pin_pos.x(), pin_pos.y()), abs=0.01)
    # second point: far away, no snap
    _click_at(window.canvas, pin_pos.x() + 103.0, pin_pos.y() + 53.0)
    assert window.active_command() is None
    x, y = window.layout_model.get(connector_id)
    # delta is (103, 53); the node snaps to the 5 mm grid, so allow 5.5 mm
    assert (x, y) == pytest.approx((300.0 + 103.0, 0.0 + 53.0), abs=5.5)
