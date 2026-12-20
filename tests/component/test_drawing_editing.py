"""M08 · WP8.1-WP8.6: drawing editing & routing tests.

Covers REQ-FR-013 (undo/redo >= 100 steps), REQ-FR-015 (controlled update
from connectivity), REQ-ENG-002 (layout changes never change connectivity)
and routing.
"""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.drawing.commands import CommandStack, DeleteEntityCommand, MoveEntityCommand
from msees.shared.drawing.routing import route_orthogonal
from msees.shared.drawing.service import DrawingService
from msees.shared.drawing.sync import ControlledUpdateService
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m08.msees", "M08")
    yield handle
    service.close()


def test_undo_redo_100_steps(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    entity = drawing.add_entity(
        session, sheet, sheet.layers[0], "LINE", {"x1": 0, "y1": 0, "x2": 10, "y2": 10}
    )
    stack = CommandStack()
    for _ in range(100):
        stack.execute(MoveEntityCommand(session, entity, 1.0, 0.0))
    assert stack.undo_depth() == 100
    geometry = json.loads(entity.geometry)
    assert geometry["x1"] == 100.0
    for _ in range(100):
        assert stack.undo()
    geometry = json.loads(entity.geometry)
    assert geometry["x1"] == 0.0
    for _ in range(100):
        assert stack.redo()
    geometry = json.loads(entity.geometry)
    assert geometry["x1"] == 100.0


def test_delete_undo_restores_entity(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    entity = drawing.add_entity(
        session, sheet, sheet.layers[0], "CIRCLE", {"cx": 5, "cy": 5, "radius": 2}
    )
    session.commit()
    entity_id = entity.id
    stack = CommandStack()
    stack.execute(DeleteEntityCommand(session, entity))
    assert drawing.list_entities(session, sheet) == []
    assert stack.undo()
    restored = drawing.list_entities(session, sheet)
    assert [item.id for item in restored] == [entity_id]


def test_layout_change_does_not_change_connectivity(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    device = devices.create_device(session, project.project_id, "DEV-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-1")
    connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    session.commit()
    before = connectivity.trace_net(session, net)
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    entity = drawing.add_entity(
        session, sheet, sheet.layers[0], "LINE", {"x1": 0, "y1": 0, "x2": 10, "y2": 10}
    )
    CommandStack().execute(MoveEntityCommand(session, entity, 50.0, 50.0))
    session.commit()
    after = connectivity.trace_net(session, net)
    assert [endpoint.id for endpoint in before] == [endpoint.id for endpoint in after]


def test_controlled_update_pending_changes(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    device = devices.create_device(session, project.project_id, "DEV-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-1")
    connection = connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    session.commit()
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    update = ControlledUpdateService()
    changes = update.pending_changes(session, sheet)
    assert [change.connection_id for change in changes] == [connection.id]
    drawing.add_entity(
        session,
        sheet,
        sheet.layers[0],
        "LINE",
        {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
        engineering_ref=f"connection:{connection.id}",
    )
    session.commit()
    assert update.pending_changes(session, sheet) == []


def test_route_orthogonal() -> None:
    points = route_orthogonal(0, 0, 100, 50)
    assert points == [[0, 0], [50, 0], [50, 50], [100, 50]]
    assert route_orthogonal(0, 0, 0, 50) == [[0, 0], [0, 50]]
