"""M06 · WP6.1-WP6.6: 2D drawing engine tests.

Covers coordinate system and units (REQ-CAD-002 basis), entity roundtrip,
Drawing Model isolation from the Engineering Model (REQ-ENG-001/002),
locked layers, and the offscreen canvas render.
"""

import json
import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.shared.devices.service import DeviceService
from msees.shared.drawing.service import DrawingError, DrawingService
from msees.shared.project.service import ProjectHandle, ProjectService

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m06.msees", "M06")
    yield handle
    service.close()


def test_create_sheet_and_default_layer(project: ProjectHandle) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    session.commit()
    assert sheet.width_mm == 420.0
    assert [layer.name for layer in sheet.layers] == ["0"]


def test_entity_roundtrip(project: ProjectHandle) -> None:
    session = project.session
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    layer = sheet.layers[0]
    service.add_entity(session, sheet, layer, "LINE", {"x1": 0, "y1": 0, "x2": 100, "y2": 100})
    service.add_entity(session, sheet, layer, "POLYLINE", {"points": [[0, 0], [50, 0], [50, 50]]})
    service.add_entity(session, sheet, layer, "CIRCLE", {"cx": 10, "cy": 10, "radius": 5})
    service.add_entity(
        session,
        sheet,
        layer,
        "ARC",
        {"cx": 20, "cy": 20, "radius": 5, "start_angle": 0, "end_angle": 90},
    )
    service.add_entity(
        session, sheet, layer, "TEXT", {"x": 5, "y": 5, "text": "ECU-A", "height": 2.5}
    )
    session.commit()
    entities = service.list_entities(session, sheet)
    assert [entity.entity_type for entity in entities] == [
        "LINE",
        "POLYLINE",
        "CIRCLE",
        "ARC",
        "TEXT",
    ]
    line_geometry = json.loads(entities[0].geometry)
    assert line_geometry == {"x1": 0, "y1": 0, "x2": 100, "y2": 100}


def test_coordinate_precision_100mm(project: ProjectHandle) -> None:
    session = project.session
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    entity = service.add_entity(
        session, sheet, sheet.layers[0], "LINE", {"x1": 0, "y1": 0, "x2": 100, "y2": 100}
    )
    session.commit()
    geometry = json.loads(entity.geometry)
    assert geometry["x2"] - geometry["x1"] == 100.0
    assert geometry["y2"] - geometry["y1"] == 100.0


def test_move_entity_does_not_touch_engineering(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    device = devices.create_device(session, project.project_id, "DEV-A")
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    entity = service.add_entity(
        session,
        sheet,
        sheet.layers[0],
        "LINE",
        {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
        engineering_ref=f"device:{device.id}",
    )
    session.commit()
    service.move_entity(session, entity, 5.0, 5.0)
    session.commit()
    geometry = json.loads(entity.geometry)
    assert geometry["x1"] == 5.0
    assert session.get(type(device), device.id) is not None


def test_locked_layer_rejects_entity(project: ProjectHandle) -> None:
    session = project.session
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    locked = service.add_layer(session, sheet, "LOCKED", locked=True)
    with pytest.raises(DrawingError):
        service.add_entity(session, sheet, locked, "LINE", {"x1": 0, "y1": 0, "x2": 1, "y2": 1})


def test_invalid_geometry_rejected(project: ProjectHandle) -> None:
    session = project.session
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    with pytest.raises(DrawingError):
        service.add_entity(session, sheet, sheet.layers[0], "LINE", {"x1": 0})
    with pytest.raises(DrawingError):
        service.add_entity(session, sheet, sheet.layers[0], "POLYLINE", {"points": [[0, 0]]})


def test_canvas_renders_offscreen(project: ProjectHandle) -> None:
    from PyQt6.QtWidgets import QApplication

    from msees.presentation.canvas import DrawingCanvas

    app = QApplication.instance() or QApplication([])
    session = project.session
    service = DrawingService()
    sheet = service.create_sheet(session, project.project_id, "S1")
    service.add_entity(
        session, sheet, sheet.layers[0], "LINE", {"x1": 0, "y1": 0, "x2": 100, "y2": 100}
    )
    service.add_entity(
        session, sheet, sheet.layers[0], "CIRCLE", {"cx": 50, "cy": 50, "radius": 10}
    )
    session.commit()
    canvas = DrawingCanvas()
    canvas.load_entities(
        [
            {"entity_type": entity.entity_type, "geometry": entity.geometry, "color": "white"}
            for entity in service.list_entities(session, sheet)
        ]
    )
    assert canvas.entity_count() == 2
    assert canvas.snap(10.4, 10.6) == (10.0, 11.0)
    canvas.close()
    app.processEvents()
