"""M16-M18: manufacturing data, wire processing, BOM tests.

Covers REQ-MFG-001/002/003/006 (cut list, lists, BOM, NOT_VERIFIED default),
REQ-FR-017 (BOM grouped by part number) and traceability (item -> ref).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.automotive.manufacturing_service import ManufacturingService
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.wires.service import WireService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m16.msees", "M16")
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


def test_manufacturing_item_traceability(project: ProjectHandle) -> None:
    session = project.session
    service = ManufacturingService()
    item = service.create_item(session, project.project_id, "CUT", "wire:1")
    session.commit()
    assert item.engineering_ref == "wire:1"
    assert item.verification_status == "NOT_VERIFIED"


def test_cut_and_processing_lists(project: ProjectHandle) -> None:
    session = project.session
    wire = _wire(project)
    service = ManufacturingService()
    cut = service.add_cut_item(session, project.project_id, wire, length_mm=500.0)
    strip = service.add_processing_item(
        session, project.project_id, wire, "STRIP", end="A", value_mm=8.0
    )
    session.commit()
    assert cut.length_mm == 500.0
    assert strip.process_type == "STRIP"


def test_bom_grouped_by_part_number(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    devices.create_device(session, project.project_id, "DEV-A")
    devices.create_device(session, project.project_id, "DEV-B")
    service = ManufacturingService()
    items = service.build_bom(session, project.project_id)
    session.commit()
    assert len(items) == 2  # UNKNOWN-<id> per device without part
    assert all(item.quantity == 1 for item in items)


def test_instructions_and_inspection(project: ProjectHandle) -> None:
    session = project.session
    service = ManufacturingService()
    service.add_instruction(session, project.project_id, 1, "Route harness on board")
    inspection = service.add_inspection_item(session, project.project_id, "Check crimp height")
    session.commit()
    assert inspection.result == "NOT_VERIFIED"


def test_verification_record(project: ProjectHandle) -> None:
    session = project.session
    service = ManufacturingService()
    record = service.create_verification_record(
        session, project.project_id, profile="default", machine="TBD"
    )
    session.commit()
    assert record.status == "NOT_VERIFIED"
    assert record.machine == "TBD"
