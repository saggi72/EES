"""M13-M15: harness topology, geometry and drawing tests.

Covers REQ-FR-005/009 (splice, branch assignment), REQ-FR-010 (route length),
REQ-UI-002 basis (drawing tables) and the HAR-001 rule.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.automotive.harness_service import (
    HarnessError,
    HarnessModel,
    HarnessService,
    WireWithoutBranchRule,
    polyline_length_mm,
)
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.drawing.service import DrawingService
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry
from msees.shared.wires.service import WireService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m13.msees", "M13")
    yield handle
    service.close()


def _wire(project: ProjectHandle):
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    wires = WireService()
    device = devices.create_device(session, project.project_id, "DEV-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-1")
    connection = connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    return wires.create_wire(session, connection=connection, wire_number="1", display_name="W1")


def test_harness_topology(project: ProjectHandle) -> None:
    session = project.session
    service = HarnessService()
    harness = service.create_harness(session, project.project_id, "H-1")
    branch = service.add_branch(session, harness, "B-1")
    service.add_clip(session, branch, "CL-1")
    service.add_fixing_point(session, branch, "FP-1")
    session.commit()
    assert [clip.name for clip in branch.clips] == ["CL-1"]
    assert [point.name for point in branch.fixing_points] == ["FP-1"]


def test_wire_branch_assignment(project: ProjectHandle) -> None:
    session = project.session
    wire = _wire(project)
    service = HarnessService()
    harness = service.create_harness(session, project.project_id, "H-1")
    branch = service.add_branch(session, harness, "B-1")
    service.assign_wire_to_branch(session, wire, branch)
    session.commit()
    with pytest.raises(HarnessError):
        service.assign_wire_to_branch(session, wire, branch)


def test_route_length(project: ProjectHandle) -> None:
    session = project.session
    service = HarnessService()
    harness = service.create_harness(session, project.project_id, "H-1")
    branch = service.add_branch(session, harness, "B-1")
    route = service.set_route(session, branch, [[0, 0, 0], [100, 0, 0], [100, 100, 0]])
    session.commit()
    assert route.length_mm == pytest.approx(200.0)
    assert polyline_length_mm([[0, 0, 0], [3, 4, 0]]) == pytest.approx(5.0)


def test_wire_without_branch_rule(project: ProjectHandle) -> None:
    session = project.session
    _wire(project)
    session.commit()
    registry = RuleRegistry()
    registry.register(WireWithoutBranchRule())
    report = registry.run(HarnessModel(session=session, project_id=project.project_id), "default")
    assert report.warning_count == 1


def test_harness_drawing_tables(project: ProjectHandle) -> None:
    session = project.session
    drawing_service = DrawingService()
    service = HarnessService()
    sheet = drawing_service.create_sheet(session, project.project_id, "S1")
    harness = service.create_harness(session, project.project_id, "H-1")
    drawing = service.create_harness_drawing(session, harness, sheet.id, "HD-1")
    table = service.add_table(session, drawing, "CONNECTOR", [{"connector": "X1", "pins": 2}])
    session.commit()
    assert table.table_type == "CONNECTOR"
    assert '"connector": "X1"' in table.content
