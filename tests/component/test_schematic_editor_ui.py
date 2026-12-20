"""M08.S UI tests: drag-and-drop topology editor (pytest-qt, offscreen).

Covers the interactive layer: palette contents, canvas drop signal, grid
snap, wire mode, symbol move command (undo/redo) and the window's DB-backed
drop/wire/move flows.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.presentation.schematic_editor import (  # noqa: E402
    SymbolItem,
    SymbolPalette,
    TopologyCanvas,
    TopologyEditorWindow,
)
from msees.shared.connectivity.models import Connection  # noqa: E402
from msees.shared.devices.service import DeviceService  # noqa: E402
from msees.shared.drawing.commands import CommandStack, MoveSymbolCommand  # noqa: E402
from msees.shared.drawing.service import DrawingService  # noqa: E402
from msees.shared.drawing.symbol_service import SymbolService  # noqa: E402
from msees.shared.endpoints.service import EndpointService  # noqa: E402
from msees.shared.project.service import ProjectHandle, ProjectService  # noqa: E402


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "editor.msees", "Editor")
    yield handle
    service.close()


def _click(canvas: TopologyCanvas, item: SymbolItem) -> None:
    point = canvas.mapFromScene(item.scenePos() + QPointF(20.0, 20.0))
    event = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(point),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(event)


def test_palette_lists_six_symbols(qtbot) -> None:
    palette = SymbolPalette()
    qtbot.addWidget(palette)
    names = [palette.item(index).text() for index in range(palette.count())]
    assert names == ["ECU", "CONNECTOR", "SPLICE", "FUSE", "MASS", "CROSS_REF"]


def test_canvas_add_and_snap(qtbot) -> None:
    canvas = TopologyCanvas()
    qtbot.addWidget(canvas)
    item = canvas.add_symbol_item("ECU", 13.0, 17.0)
    assert canvas.symbol_items() == [item]
    assert item.pos() == QPointF(10.0, 20.0)  # snapped to the 10 mm grid


def test_canvas_wire_mode_emits_request(qtbot) -> None:
    canvas = TopologyCanvas()
    qtbot.addWidget(canvas)
    item_a = canvas.add_symbol_item("ECU", 0.0, 0.0)
    item_b = canvas.add_symbol_item("ECU", 100.0, 0.0)
    canvas.set_wire_mode(True)
    with qtbot.waitSignal(canvas.wire_requested, timeout=1000) as blocker:
        _click(canvas, item_a)
        _click(canvas, item_b)
    assert blocker.args[0] is item_a
    assert blocker.args[1] is item_b


def test_move_symbol_command_undo_redo(project: ProjectHandle) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    instance = SymbolService().place_instance(
        session, sheet, SymbolService().create_symbol_def(session, "ECU"), 0.0, 0.0
    )
    session.commit()
    stack = CommandStack()
    stack.execute(MoveSymbolCommand(session, instance, 0.0, 0.0, 50.0, 60.0))
    assert (instance.x, instance.y) == (50.0, 60.0)
    assert stack.undo()
    assert (instance.x, instance.y) == (0.0, 0.0)
    assert stack.redo()
    assert (instance.x, instance.y) == (50.0, 60.0)


def test_window_drop_creates_instance(project: ProjectHandle, qtbot) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    session.commit()
    window = TopologyEditorWindow(project, sheet)
    qtbot.addWidget(window)
    window._on_symbol_dropped("ECU", 20.0, 30.0)
    instances = SymbolService().list_instances(session, sheet)
    assert len(instances) == 1
    assert instances[0].symbol_def.name == "ECU"
    assert len(window.canvas.symbol_items()) == 1


def test_window_wire_creates_connection(project: ProjectHandle, qtbot) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    device_a = devices.create_device(session, project.project_id, "ECU-A")
    device_b = devices.create_device(session, project.project_id, "ECU-B")
    connector_a = endpoints.add_connector(session, device_a, "X1")
    connector_b = endpoints.add_connector(session, device_b, "X1")
    endpoints.add_pin(session, connector_a, "1", position=1)
    endpoints.add_pin(session, connector_b, "1", position=1)
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    symbols = SymbolService()
    symbol_def = symbols.create_symbol_def(session, "ECU")
    instance_a = symbols.place_instance(
        session, sheet, symbol_def, 0.0, 0.0, device_ref=f"device:{device_a.id}"
    )
    instance_b = symbols.place_instance(
        session, sheet, symbol_def, 100.0, 0.0, device_ref=f"device:{device_b.id}"
    )
    session.commit()
    window = TopologyEditorWindow(project, sheet)
    qtbot.addWidget(window)
    items = {item.instance_id: item for item in window.canvas.symbol_items()}
    window._on_wire_requested(items[instance_a.id], items[instance_b.id])
    assert session.query(Connection).count() == 1


def test_window_move_persists_and_undo(project: ProjectHandle, qtbot) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    session.commit()
    window = TopologyEditorWindow(project, sheet)
    qtbot.addWidget(window)
    window._on_symbol_dropped("ECU", 0.0, 0.0)
    item = window.canvas.symbol_items()[0]
    window._on_symbol_moved(item, 0.0, 0.0, 40.0, 40.0)
    instance = session.get(
        type(SymbolService().list_instances(session, sheet)[0]), item.instance_id
    )
    assert instance is not None
    assert (instance.x, instance.y) == (40.0, 40.0)
    window._undo()
    session.refresh(instance)
    assert (instance.x, instance.y) == (0.0, 0.0)
