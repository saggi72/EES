"""M09.2-M09.4: DXF/SVG/PDF export and export engine tests.

Covers REQ-CAD-001..005 (DXF L2, layers, units), REQ-EXP-001..010 (profile,
orchestrator, package, manifest, checksum, export does not change data) and
CR-001 (JIG/export integration points).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.shared.cad_export.dxf_adapter import export_dxf, validate_dxf_l2
from msees.shared.cad_export.engine import (
    AdapterRegistry,
    ExportOrchestrator,
    ExportProfile,
    PackageBuilder,
    sha256_file,
    verify_manifest,
)
from msees.shared.cad_export.svg_pdf_adapter import (
    export_pdf,
    export_svg,
    validate_pdf_l2,
    validate_svg_l2,
)
from msees.shared.drawing.service import DrawingService
from msees.shared.project.service import ProjectHandle, ProjectService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m09.msees", "M09")
    yield handle
    service.close()


def _sheet_with_entities(project: ProjectHandle):
    session = project.session
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    layer = drawing.add_layer(session, sheet, "WIRES")
    drawing.add_entity(session, sheet, layer, "LINE", {"x1": 0, "y1": 0, "x2": 100, "y2": 100})
    drawing.add_entity(session, sheet, layer, "CIRCLE", {"cx": 50, "cy": 50, "radius": 10})
    drawing.add_entity(
        session, sheet, layer, "TEXT", {"x": 5, "y": 5, "text": "ECU-A", "height": 2.5}
    )
    session.commit()
    return sheet


def test_dxf_export_l2(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    path = export_dxf(project.session, sheet, tmp_path / "S1.dxf")
    result = validate_dxf_l2(path)
    assert result["valid"] is True
    assert result["units"] == 4  # millimetres
    assert result["entity_counts"]["LINE"] == 1
    assert result["entity_counts"]["CIRCLE"] == 1
    assert result["entity_counts"]["TEXT"] == 1
    assert "WIRES" in result["layers"]


def test_dxf_layer_mapping(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    path = export_dxf(project.session, sheet, tmp_path / "S1.dxf", layer_map={"WIRES": "E-WIRE"})
    result = validate_dxf_l2(path)
    assert "E-WIRE" in result["layers"]
    assert "WIRES" not in result["layers"]


def test_svg_export_l2(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    path = export_svg(project.session, sheet, tmp_path / "S1.svg")
    assert validate_svg_l2(path)
    content = path.read_text(encoding="utf-8")
    assert "ECU-A" in content
    assert "layer-WIRES" in content


def test_pdf_export_l2(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    path = export_pdf(project.session, sheet, tmp_path / "S1.pdf")
    assert validate_pdf_l2(path)


def test_export_engine_package_and_manifest(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    registry = AdapterRegistry()
    registry.register("dxf", export_dxf)
    registry.register("svg", export_svg)
    orchestrator = ExportOrchestrator(registry)
    profile = ExportProfile(name="default", version="1.0", format="dxf")
    result = orchestrator.export_sheet(project.session, sheet, profile, tmp_path / "out")
    assert result.path.exists()
    assert result.checksum == sha256_file(result.path)
    package = PackageBuilder(tmp_path / "package").build("Demo", 1, profile, [result])
    assert verify_manifest(package)
    manifest = (package / "manifest.json").read_text(encoding="utf-8")
    assert '"revision": 1' in manifest
    assert '"profile": "default"' in manifest


def test_manifest_detects_tampering(project: ProjectHandle, tmp_path: Path) -> None:
    sheet = _sheet_with_entities(project)
    registry = AdapterRegistry()
    registry.register("dxf", export_dxf)
    orchestrator = ExportOrchestrator(registry)
    profile = ExportProfile(name="default", version="1.0", format="dxf")
    result = orchestrator.export_sheet(project.session, sheet, profile, tmp_path / "out")
    package = PackageBuilder(tmp_path / "package").build("Demo", 1, profile, [result])
    assert verify_manifest(package)
    target = package / result.path.name
    target.write_bytes(target.read_bytes() + b"tampered")
    assert not verify_manifest(package)


def test_export_does_not_change_engineering(project: ProjectHandle, tmp_path: Path) -> None:
    from msees.persistence.dump import canonical_dump

    sheet = _sheet_with_entities(project)
    before = canonical_dump(project.session.connection())
    registry = AdapterRegistry()
    registry.register("dxf", export_dxf)
    orchestrator = ExportOrchestrator(registry)
    profile = ExportProfile(name="default", version="1.0", format="dxf")
    orchestrator.export_sheet(project.session, sheet, profile, tmp_path / "out")
    after = canonical_dump(project.session.connection())
    assert before == after
