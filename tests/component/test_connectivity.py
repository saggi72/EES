"""M04 · WP4.1-WP4.5: connectivity engine tests.

Covers REQ-FR-003 (two concrete endpoints, reject empty/self/duplicate),
REQ-FR-005 (splice as separate node), REQ-FR-016 (rule results), REQ-ENG-003
(trace net, dangling endpoints) and the FX-CONN-01 golden fixture.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy.orm import Session
from tests.fixtures.fx_conn import build_fx_conn_01

from msees.shared.connectivity.models import Connection, Net, Splice
from msees.shared.connectivity.panel import build_panel_rows
from msees.shared.connectivity.rules import (
    ConnectivityModel,
    DanglingEndpointRule,
    DuplicateEndpointUsageRule,
)
from msees.shared.connectivity.service import ConnectivityError, ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.models import Endpoint
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry, Severity


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m04.msees", "M04")
    yield handle
    service.close()


def _two_pins(session: Session, project_id: int) -> tuple[Endpoint, Endpoint]:
    devices = DeviceService()
    endpoints = EndpointService()
    device = devices.create_device(session, project_id, "DEV-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    return pin1.endpoint, pin2.endpoint


def test_create_net_and_connect(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1", signal_name="SIG")
    connection = service.connect(session, net, endpoint_a, endpoint_b)
    session.commit()
    assert connection.id is not None
    assert connection.endpoint_a_id == endpoint_a.id
    assert connection.endpoint_b_id == endpoint_b.id


def test_connect_rejects_missing_endpoint(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, _ = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    with pytest.raises(ConnectivityError):
        service.connect(session, net, endpoint_a, None)
    with pytest.raises(ConnectivityError):
        service.connect(session, net, None, endpoint_a)


def test_connect_rejects_self(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, _ = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    with pytest.raises(ConnectivityError):
        service.connect(session, net, endpoint_a, endpoint_a)


def test_connect_rejects_duplicate_usage(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    service.connect(session, net, endpoint_a, endpoint_b)
    with pytest.raises(ConnectivityError):
        service.connect(session, net, endpoint_a, endpoint_b)


def test_disconnect_frees_endpoint(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    connection = service.connect(session, net, endpoint_a, endpoint_b)
    service.disconnect(session, connection)
    session.commit()
    assert session.query(Connection).count() == 0
    service.connect(session, net, endpoint_a, endpoint_b)


def test_trace_net(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    service.connect(session, net, endpoint_a, endpoint_b)
    session.commit()
    traced = service.trace_net(session, net)
    assert [endpoint.id for endpoint in traced] == [endpoint_a.id, endpoint_b.id]


def test_list_dangling(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    service.connect(session, net, endpoint_a, endpoint_b)
    session.commit()
    dangling = service.list_dangling(session, project.project_id)
    assert dangling == []


def test_query_path_through_splice(project: ProjectHandle) -> None:
    session = project.session
    golden = build_fx_conn_01(session, project.project_id)
    session.commit()
    service = ConnectivityService()
    endpoints = {endpoint.display_name: endpoint for endpoint in session.query(Endpoint).all()}
    path = service.query_path(
        session,
        project.project_id,
        endpoints["ECU-A.X1.2"],
        endpoints["Sensor-B.X2.2"],
    )
    assert path is not None
    labels = [item.display_name if isinstance(item, Endpoint) else item.name for item in path]
    assert labels == golden.path


def test_rules_dangling_warning(project: ProjectHandle) -> None:
    session = project.session
    build_fx_conn_01(session, project.project_id)
    session.commit()
    registry = RuleRegistry()
    registry.register(DanglingEndpointRule())
    report = registry.run(
        ConnectivityModel(session=session, project_id=project.project_id), "default"
    )
    assert report.warning_count == 1
    assert not report.has_errors
    rows = build_panel_rows(report)
    assert rows[0].severity == Severity.WARNING.value
    assert "ECU-A.X1.3" in rows[0].message


def test_rules_duplicate_error(project: ProjectHandle) -> None:
    session = project.session
    endpoint_a, endpoint_b = _two_pins(session, project.project_id)
    service = ConnectivityService()
    net = service.create_net(session, project.project_id, "N-1")
    service.connect(session, net, endpoint_a, endpoint_b)
    # Bypass the service to simulate corrupted/imported data.
    session.add(Connection(net=net, endpoint_a_id=endpoint_a.id, endpoint_b_id=endpoint_b.id))
    session.flush()
    registry = RuleRegistry()
    registry.register(DuplicateEndpointUsageRule())
    report = registry.run(
        ConnectivityModel(session=session, project_id=project.project_id), "default"
    )
    assert report.error_count == 2
    assert report.has_errors


def test_fx_conn_01_golden(project: ProjectHandle) -> None:
    session = project.session
    golden = build_fx_conn_01(session, project.project_id)
    session.commit()
    service = ConnectivityService()
    nets = {net.name: net for net in session.query(Net).all()}
    for net_name, expected in golden.net_endpoints.items():
        traced = service.trace_net(session, nets[net_name])
        assert [endpoint.display_name for endpoint in traced] == expected
    dangling = service.list_dangling(session, project.project_id)
    assert [endpoint.display_name for endpoint in dangling] == golden.dangling
    splices = session.query(Splice).all()
    assert [splice.name for splice in splices] == ["SPL-1"]
