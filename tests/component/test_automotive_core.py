"""M10-M12: automotive core tests (ECU, power/protection, network).

Covers REQ-FR-007 (pin assignment conflict), REQ-FR-006 (fuse terminals),
REQ-ENG-008 (LV/HV class) and REQ-FR-008 (CAN bus node rule).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.automotive.service import (
    AutomotiveError,
    AutomotiveModel,
    BusNodeCountRule,
    EcuPinConflictRule,
    EcuService,
    NetworkService,
    PowerService,
)
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m10.msees", "M10")
    yield handle
    service.close()


def test_ecu_pin_assignment_conflict(project: ProjectHandle) -> None:
    session = project.session
    service = EcuService()
    ecu = service.create_ecu(session, project.project_id, "ECU-A")
    service.assign_pin(session, ecu, "X1.1", "IGN")
    with pytest.raises(AutomotiveError):
        service.assign_pin(session, ecu, "X1.1", "GND")


def test_ecu_pin_conflict_rule(project: ProjectHandle) -> None:
    session = project.session
    service = EcuService()
    ecu = service.create_ecu(session, project.project_id, "ECU-A")
    service.assign_pin(session, ecu, "X1.1", "IGN")
    from msees.automotive.models import EcuPinAssignment

    session.add(EcuPinAssignment(ecu_id=ecu.id, pin_ref="X1.1", signal_name="GND"))
    session.flush()
    registry = RuleRegistry()
    registry.register(EcuPinConflictRule())
    report = registry.run(
        AutomotiveModel(session=session, project_id=project.project_id), "default"
    )
    assert report.error_count == 1


def test_power_and_protection(project: ProjectHandle) -> None:
    session = project.session
    connectivity = ConnectivityService()
    service = PowerService()
    source = service.create_power_source(session, project.project_id, "KL30")
    net = connectivity.create_net(session, project.project_id, "N-KL30")
    power_net = service.set_power_net(session, net.id, "LV", voltage_v=12.0)
    fuse = service.create_fuse(
        session,
        project.project_id,
        "F1",
        rating_a=10.0,
        terminal_in_ref="F1.IN",
        terminal_out_ref="F1.OUT",
    )
    relay = service.create_relay(session, project.project_id, "R1", coil_terminal_ref="R1.85")
    session.commit()
    assert source.name == "KL30"
    assert power_net.voltage_class == "LV"
    assert fuse.terminal_in_ref == "F1.IN"
    assert relay.coil_terminal_ref == "R1.85"


def test_network_topology_and_rule(project: ProjectHandle) -> None:
    session = project.session
    service = NetworkService()
    bus = service.create_bus(session, project.project_id, "CAN-1", bus_type="CAN")
    service.add_node(session, bus, "ECU-A")
    service.add_node(session, bus, "ECU-B")
    service.create_gateway(session, project.project_id, "GW-1", bus_a_id=bus.id)
    session.commit()
    registry = RuleRegistry()
    registry.register(BusNodeCountRule())
    report = registry.run(
        AutomotiveModel(session=session, project_id=project.project_id), "default"
    )
    assert report.warning_count == 1
    service.add_node(session, bus, "ECU-C")
    session.commit()
    report = registry.run(
        AutomotiveModel(session=session, project_id=project.project_id), "default"
    )
    assert report.warning_count == 0
