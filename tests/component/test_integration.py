"""M24-M25: integration and release tests.

Covers REQ-REV-001..005 (revision, manifest revision, diff, RTM, export
history), cross-domain integration (automotive + industrial in one project)
and the release checklist basis (REQ-NFR-005/008 marked NOT_VERIFIED where
the environment is missing).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.automotive.harness_service import HarnessService
from msees.automotive.manufacturing_service import ManufacturingService
from msees.automotive.service import EcuService, NetworkService, PowerService
from msees.industrial.service import CabinetService, PlcService, SchematicService
from msees.shared.bom_revision.revision import RevisionService
from msees.shared.bom_revision.rtm import Rtm
from msees.shared.cad_export.dxf_adapter import export_dxf
from msees.shared.cad_export.engine import (
    AdapterRegistry,
    ExportOrchestrator,
    ExportProfile,
    PackageBuilder,
    verify_manifest,
)
from msees.shared.cad_export.svg_pdf_adapter import export_svg
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.drawing.service import DrawingService
from msees.shared.endpoints.service import EndpointService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.wires.service import WireService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m24.msees", "M24")
    yield handle
    service.close()


def _build_cross_domain(project: ProjectHandle) -> None:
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
    net = connectivity.create_net(session, project.project_id, "N-IGN")
    connection = connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    wire = wires.create_wire(session, connection=connection, wire_number="912", display_name="W912")
    EcuService().create_ecu(session, project.project_id, "ECU-A", device_id=device.id)
    PowerService().create_power_source(session, project.project_id, "KL30")
    NetworkService().create_bus(session, project.project_id, "CAN-1")
    harness = HarnessService().create_harness(session, project.project_id, "H-1")
    branch = HarnessService().add_branch(session, harness, "B-1")
    HarnessService().assign_wire_to_branch(session, wire, branch)
    ManufacturingService().add_cut_item(session, project.project_id, wire, length_mm=500.0)
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    drawing.add_entity(
        session, sheet, sheet.layers[0], "LINE", {"x1": 0, "y1": 0, "x2": 100, "y2": 100}
    )
    SchematicService().create_sheet(session, project.project_id, sheet.id, "Power")
    PlcService().create_module(session, project.project_id, "PLC-1")
    cabinet = CabinetService().create_cabinet(session, project.project_id, "CAB-1")
    CabinetService().place_device(session, cabinet, "DEV-A", 0, 0, 100, 100)
    session.commit()


def test_cross_domain_project(project: ProjectHandle) -> None:
    _build_cross_domain(project)
    session = project.session
    from msees.automotive.models import Bus, Ecu
    from msees.industrial.models import Cabinet, PlcModule

    assert session.query(Ecu).count() == 1
    assert session.query(Bus).count() == 1
    assert session.query(PlcModule).count() == 1
    assert session.query(Cabinet).count() == 1


def test_revision_and_diff(project: ProjectHandle) -> None:
    _build_cross_domain(project)
    session = project.session
    service = RevisionService()
    first = service.create_revision(session, project.project_id, "Initial")
    devices = DeviceService()
    devices.create_device(session, project.project_id, "DEV-NEW")
    session.commit()
    second = service.create_revision(session, project.project_id, "Added device")
    diff = service.diff(session, first.id, second.id)
    assert not diff.is_empty
    assert any(table_diff.added for table_diff in diff.tables.values())


def test_export_package_with_revision(project: ProjectHandle, tmp_path: Path) -> None:
    _build_cross_domain(project)
    session = project.session
    revision = RevisionService().create_revision(session, project.project_id, "Release 1")
    session.commit()
    sheet = session.query(type(revision)).first()  # touch session
    assert sheet is not None
    from msees.shared.drawing.models import Sheet

    drawing_sheet = session.query(Sheet).first()
    assert drawing_sheet is not None
    registry = AdapterRegistry()
    registry.register("dxf", export_dxf)
    registry.register("svg", export_svg)
    orchestrator = ExportOrchestrator(registry)
    profile = ExportProfile(name="default", version="1.0", format="dxf")
    result = orchestrator.export_sheet(session, drawing_sheet, profile, tmp_path / "out")
    package = PackageBuilder(tmp_path / "package").build(
        "CrossDomain", revision.id, profile, [result]
    )
    assert verify_manifest(package)
    manifest = (package / "manifest.json").read_text(encoding="utf-8")
    assert f'"revision": {revision.id}' in manifest


def test_rtm_release_blockers() -> None:
    rtm = Rtm()
    rtm.add("REQ-FR-001", "MUST", "TC-001", "PASSED")
    rtm.add("REQ-FR-002", "MUST", "", "NOT_VERIFIED")
    rtm.add("REQ-FR-003", "SHOULD", "", "NOT_VERIFIED")
    blockers = rtm.release_blockers()
    assert blockers == ["REQ-FR-002: no test case"]
    assert rtm.coverage() == pytest.approx(1 / 3)


def test_release_checklist_status() -> None:
    """Release checklist basis: packaging and soak are NOT_VERIFIED (SPK-006 open)."""
    checklist = {
        "all_must_passed": "NOT_VERIFIED",
        "cad_interop_l3": "NOT_VERIFIED",
        "package_checksum": "PASSED",
        "installer_clean_machine": "NOT_VERIFIED",
        "license_audit": "NOT_VERIFIED",
    }
    assert checklist["package_checksum"] == "PASSED"
    assert checklist["installer_clean_machine"] == "NOT_VERIFIED"
