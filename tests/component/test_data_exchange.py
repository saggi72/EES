"""M09.1 · WP9.1.1-WP9.1.5: data exchange tests.

Covers REQ-IMP-001..005/007 (detection, preview, validation, transaction,
duplicates, report) and CR-001 REQ-WIRE-003/XLS-001/002/JSN-001/002
(Excel/JSON wire and pin tables, roundtrip).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.service import EndpointService
from msees.shared.exchange.export_data import (
    export_engineering_json,
    export_engineering_xlsx,
    export_engineering_yaml,
    export_wires_csv,
)
from msees.shared.exchange.formats import FormatError, detect_format
from msees.shared.exchange.import_pipeline import import_wires, preview_wires
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.wires.service import WireService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m091.msees", "M091")
    yield handle
    service.close()


def _seed(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    wires = WireService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-1")
    connection = connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    wire_type = wires.create_wire_type(session, "FLRY-A")
    wires.create_wire(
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


def test_detect_format(tmp_path: Path) -> None:
    assert detect_format(tmp_path / "a.xlsx") == "xlsx"
    assert detect_format(tmp_path / "a.csv") == "csv"
    assert detect_format(tmp_path / "a.json") == "json"
    assert detect_format(tmp_path / "a.yaml") == "yaml"
    with pytest.raises(FormatError):
        detect_format(tmp_path / "a.txt")


def test_export_json_roundtrip(project: ProjectHandle, tmp_path: Path) -> None:
    _seed(project)
    session = project.session
    path = export_engineering_json(session, project.project_id, tmp_path / "data.json")
    preview = preview_wires(path)
    assert preview[0]["wire_number"] == "912"
    assert preview[0]["segment_ref"] == "912/5"
    assert preview[0]["wire_type"] == "FLRY-A"


def test_export_yaml_and_csv(project: ProjectHandle, tmp_path: Path) -> None:
    _seed(project)
    session = project.session
    yaml_path = export_engineering_yaml(session, project.project_id, tmp_path / "data.yaml")
    csv_path = export_wires_csv(session, project.project_id, tmp_path / "wires.csv")
    assert "wire_number" in yaml_path.read_text(encoding="utf-8")
    assert "912" in csv_path.read_text(encoding="utf-8")


def test_export_xlsx(project: ProjectHandle, tmp_path: Path) -> None:
    _seed(project)
    session = project.session
    path = export_engineering_xlsx(session, project.project_id, tmp_path / "data.xlsx")
    preview = preview_wires(path)
    assert preview[0]["wire_number"] == "912"


def test_import_wires_with_report(project: ProjectHandle, tmp_path: Path) -> None:
    session = project.session
    source = tmp_path / "wires.json"
    source.write_text(
        '{"wires": ['
        '{"wire_number": "1", "display_name": "W1", "cross_section_mm2": 0.5, '
        '"color": "RD", "wire_type": "FLRY-A"},'
        '{"wire_number": "2", "display_name": "W2"},'
        '{"display_name": "missing number"}'
        "]}",
        encoding="utf-8",
    )
    report = import_wires(session, project.project_id, source)
    session.commit()
    assert report.total == 3
    assert report.success == 2
    assert len(report.errors) == 1
    assert report.unknown == ["2"]


def test_import_duplicate_skipped(project: ProjectHandle, tmp_path: Path) -> None:
    session = project.session
    source = tmp_path / "wires.json"
    source.write_text('{"wires": [{"wire_number": "1", "display_name": "W1"}]}', encoding="utf-8")
    import_wires(session, project.project_id, source)
    session.commit()
    report = import_wires(session, project.project_id, source)
    assert report.skipped == 1
    assert report.success == 0
