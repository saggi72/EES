"""M03 · WP3.1-WP3.5: device engineering model tests.

Covers REQ-FR-002 (device tree, cascade delete, no orphan pins), REQ-FR-018
(library verification status, data level), REQ-ENG-006 (both domain fixtures
on one schema) and WP3.3 endpoint identity.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from tests.fixtures.fx_dev import FixtureCounts, build_fx_dev_01, build_fx_dev_02

from msees.shared.devices.models import Device, VerificationStatus
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.models import Connector, Endpoint, Pin, Terminal
from msees.shared.endpoints.service import EndpointService
from msees.shared.library.service import LibraryService
from msees.shared.project.service import ProjectHandle, ProjectService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m03.msees", "M03")
    yield handle
    service.close()


def _count(session: Session, model: type[object]) -> int:
    return session.scalar(select(func.count()).select_from(model)) or 0


def _build_device_tree(session: Session, project_id: int) -> Device:
    devices = DeviceService()
    endpoints = EndpointService()
    device = devices.create_device(session, project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    endpoints.add_pin(session, connector, "1", position=1)
    endpoints.add_pin(session, connector, "2", position=2)
    endpoints.add_terminal(session, connector, "T1", position=3)
    return device


def test_create_device_with_connector_and_pins(project: ProjectHandle) -> None:
    session = project.session
    _build_device_tree(session, project.project_id)
    session.commit()
    assert _count(session, Device) == 1
    assert _count(session, Connector) == 1
    assert _count(session, Pin) == 2
    assert _count(session, Terminal) == 1
    assert _count(session, Endpoint) == 3


def test_delete_device_cascades_children(project: ProjectHandle) -> None:
    session = project.session
    device = _build_device_tree(session, project.project_id)
    session.commit()
    DeviceService().delete_device(session, device)
    session.commit()
    assert _count(session, Device) == 0
    assert _count(session, Connector) == 0
    assert _count(session, Pin) == 0
    assert _count(session, Terminal) == 0
    assert _count(session, Endpoint) == 0


def test_no_orphan_pins(project: ProjectHandle) -> None:
    session = project.session
    device = _build_device_tree(session, project.project_id)
    session.commit()
    DeviceService().delete_device(session, device)
    session.commit()
    orphan_pins = session.scalars(
        select(Pin).where(Pin.connector_id.not_in(select(Connector.id)))
    ).all()
    assert orphan_pins == []


def test_endpoint_stable_ids_and_display_name(project: ProjectHandle) -> None:
    session = project.session
    device = _build_device_tree(session, project.project_id)
    session.commit()
    endpoints = EndpointService().list_endpoints_for_device(session, device)
    assert len(endpoints) == 3
    assert all(endpoint.id > 0 for endpoint in endpoints)
    names = [endpoint.display_name for endpoint in endpoints]
    assert "ECU-A.X1.1" in names
    assert "ECU-A.X1.T1" in names


def test_endpoint_kind_check_constraint(project: ProjectHandle) -> None:
    session = project.session
    session.add(Endpoint(kind="PIN", display_name="bad"))
    with pytest.raises(IntegrityError):
        session.flush()
    session.rollback()


def test_connector_endpoint_created_once(project: ProjectHandle) -> None:
    session = project.session
    endpoints = EndpointService()
    device = DeviceService().create_device(session, project.project_id, "DEV")
    connector = endpoints.add_connector(session, device, "X9")
    first = endpoints.ensure_connector_endpoint(session, connector)
    second = endpoints.ensure_connector_endpoint(session, connector)
    assert first.id == second.id
    assert first.kind == "CONNECTOR"


def test_library_verification_status(project: ProjectHandle) -> None:
    session = project.session
    library = LibraryService()
    part = library.add_part(session, "P-1", "Part one", "DEVICE")
    assert part.verification_status == VerificationStatus.UNVERIFIED.value
    verified = library.add_part(
        session, "P-2", "Part two", "DEVICE", verification_status=VerificationStatus.VERIFIED
    )
    assert verified.verification_status == VerificationStatus.VERIFIED.value
    assert library.find_part(session, "P-1") is part
    assert [p.part_number for p in library.list_parts(session)] == ["P-1", "P-2"]


def test_devices_using_unverified_parts(project: ProjectHandle) -> None:
    session = project.session
    library = LibraryService()
    devices = DeviceService()
    unverified = library.add_part(session, "U-1", "Unverified", "DEVICE")
    verified = library.add_part(
        session, "V-1", "Verified", "DEVICE", verification_status=VerificationStatus.VERIFIED
    )
    device_unverified = devices.create_device(session, project.project_id, "D-U", part=unverified)
    devices.create_device(session, project.project_id, "D-V", part=verified)
    devices.create_device(session, project.project_id, "D-N")
    session.commit()
    flagged = library.devices_using_unverified_parts(session, project.project_id)
    assert [device.id for device in flagged] == [device_unverified.id]


def _assert_counts(session: Session, expected: FixtureCounts) -> None:
    assert _count(session, Device) == expected.devices
    assert _count(session, Connector) == expected.connectors
    assert _count(session, Pin) == expected.pins
    assert _count(session, Terminal) == expected.terminals
    assert _count(session, Endpoint) == expected.endpoints


def test_fx_dev_01_loads(project: ProjectHandle) -> None:
    session = project.session
    expected = build_fx_dev_01(session, project.project_id)
    session.commit()
    _assert_counts(session, expected)


def test_fx_dev_02_loads(project: ProjectHandle) -> None:
    session = project.session
    expected = build_fx_dev_02(session, project.project_id)
    session.commit()
    _assert_counts(session, expected)


def test_both_fixtures_same_schema(project: ProjectHandle) -> None:
    session = project.session
    car = build_fx_dev_01(session, project.project_id)
    cabinet = build_fx_dev_02(session, project.project_id)
    session.commit()
    combined = FixtureCounts(
        devices=car.devices + cabinet.devices,
        connectors=car.connectors + cabinet.connectors,
        pins=car.pins + cabinet.pins,
        terminals=car.terminals + cabinet.terminals,
        endpoints=car.endpoints + cabinet.endpoints,
    )
    _assert_counts(session, combined)
    parts = LibraryService().list_parts(session)
    assert len(parts) == 4
    assert all(part.verification_status == VerificationStatus.UNVERIFIED.value for part in parts)
