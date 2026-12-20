"""M05 · WP5.1-WP5.5: wire engine tests.

Covers REQ-FR-004 (wire attributes, no guessing), REQ-ENG-004 (unit
conversion < 1e-9), REQ-ENG-005 (UNKNOWN instead of guessing) and CR-001
REQ-WIRE-001/002/004 (wire fields, pin fields, segment reference).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry
from msees.shared.wires.rules import WireModel, WireRequiredAttributesRule, WireUnknownFieldsRule
from msees.shared.wires.service import WireError, WireService, parse_segment_ref
from msees.shared.wires.units import inch_to_mm, mm_to_inch


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m05.msees", "M05")
    yield handle
    service.close()


def _connection(session: Session, project_id: int):
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    device = devices.create_device(session, project_id, "DEV-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project_id, "N-1")
    return connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)


def test_create_wire_with_all_fields(project: ProjectHandle) -> None:
    session = project.session
    connection = _connection(session, project.project_id)
    service = WireService()
    wire_type = service.create_wire_type(session, "FLRY-A")
    wire = service.create_wire(
        session,
        connection=connection,
        wire_number="912",
        display_name="W912",
        segment_ref="912/5",
        cross_section_mm2=0.5,
        color="RD",
        wire_type=wire_type,
        from_connector="ECU-A.X1",
        to_connector="Sensor-B.X2",
    )
    session.commit()
    assert wire.id is not None
    assert wire.segment_ref == "912/5"
    assert wire.wire_type is not None
    assert wire.wire_type.name == "FLRY-A"


def test_one_wire_per_connection(project: ProjectHandle) -> None:
    session = project.session
    connection = _connection(session, project.project_id)
    service = WireService()
    service.create_wire(session, connection=connection, wire_number="1", display_name="W1")
    with pytest.raises(WireError):
        service.create_wire(session, connection=connection, wire_number="2", display_name="W2")


def test_parse_segment_ref() -> None:
    assert parse_segment_ref("912/5") == (912, 5)
    with pytest.raises(ValueError):
        parse_segment_ref("912")
    with pytest.raises(ValueError):
        parse_segment_ref("abc/5")


def test_unit_conversion_precision() -> None:
    for value in (0.0, 1.0, 25.4, 100.0, 1234.5678):
        assert abs(inch_to_mm(mm_to_inch(value)) - value) < 1e-9
    assert mm_to_inch(25.4) == 1.0


def test_wire_required_attributes_rule(project: ProjectHandle) -> None:
    session = project.session
    connection = _connection(session, project.project_id)
    service = WireService()
    service.create_wire(session, connection=connection, wire_number="1", display_name="W1")
    registry = RuleRegistry()
    registry.register(WireRequiredAttributesRule())
    report = registry.run(WireModel(session=session, project_id=project.project_id), "default")
    assert report.error_count == 1
    assert report.has_errors


def test_wire_unknown_fields_rule(project: ProjectHandle) -> None:
    session = project.session
    connection = _connection(session, project.project_id)
    service = WireService()
    wire_type = service.create_wire_type(session, "FLRY-A")
    service.create_wire(
        session,
        connection=connection,
        wire_number="1",
        display_name="W1",
        cross_section_mm2=0.5,
        color="RD",
        wire_type=wire_type,
        unknown_fields=["length_mm"],
    )
    registry = RuleRegistry()
    registry.register(WireUnknownFieldsRule())
    report = registry.run(WireModel(session=session, project_id=project.project_id), "default")
    assert report.warning_count == 1
    assert not report.has_errors


def test_cable_and_cores(project: ProjectHandle) -> None:
    session = project.session
    service = WireService()
    cable = service.create_cable(session, project.project_id, "C-1", cable_type="FLRY")
    service.add_core(session, cable, "core-1", cross_section_mm2=0.5, color="RD")
    service.add_core(session, cable, "core-2", cross_section_mm2=0.5, color="BK")
    session.commit()
    assert [core.name for core in cable.cores] == ["core-1", "core-2"]


def test_list_wires(project: ProjectHandle) -> None:
    session = project.session
    connection = _connection(session, project.project_id)
    service = WireService()
    service.create_wire(session, connection=connection, wire_number="1", display_name="W1")
    session.commit()
    wires = service.list_wires(session, project.project_id)
    assert [wire.wire_number for wire in wires] == ["1"]
