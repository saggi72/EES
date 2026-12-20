"""Template tests — the shipped Excel/DXF templates must load through the importers."""

from pathlib import Path

from tools.make_templates import _build_sample_project

from msees.ui1.io.dxf_io import import_dxf
from msees.ui1.io.excel_io import import_xlsx

TEMPLATE_DIR = Path(__file__).resolve().parents[2] / "tools" / "templates"


def test_excel_template_loads() -> None:
    project, layout = import_xlsx(TEMPLATE_DIR / "pins_wires_template.xlsx")
    assert len(project.nodes) == 5
    assert len(project.wires) == 3
    assert len(layout.positions) == 5
    kinds = {node.kind for node in project.nodes.values()}
    assert kinds == {"ECU", "CONNECTOR", "SPLICE", "FUSE", "MASS"}


def test_dxf_template_loads() -> None:
    project, layout, _ = _build_sample_project()
    wires, report = import_dxf(TEMPLATE_DIR / "schematic_template.dxf", project, layout)
    assert report.wires_created == 2
    assert report.skipped == 0
    assert len(wires) == 2
    assert len(report.unsupported) > 0  # nodes/texts are not wire entities


def test_templates_exist() -> None:
    assert (TEMPLATE_DIR / "pins_wires_template.xlsx").exists()
    assert (TEMPLATE_DIR / "schematic_template.dxf").exists()
    assert (TEMPLATE_DIR / "README.md").exists()
