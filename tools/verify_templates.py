"""Verify the generated Excel/DXF templates load through the UI-1 importers.

Excel: import the template and check nodes/wires.
DXF: import against the same sample project/layout used to generate the
template (snap targets must match the template geometry).

Run: .venv\\Scripts\\python.exe tools\\verify_templates.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from msees.ui1.io.dxf_io import import_dxf  # noqa: E402
from msees.ui1.io.excel_io import import_xlsx  # noqa: E402
from tools.make_templates import _build_sample_project  # noqa: E402

TEMPLATE_DIR = REPO_ROOT / "tools" / "templates"


def main() -> int:
    """Load both templates and print the results."""
    excel_path = TEMPLATE_DIR / "pins_wires_template.xlsx"
    dxf_path = TEMPLATE_DIR / "schematic_template.dxf"
    project, layout = import_xlsx(excel_path)
    print(f"excel_nodes={len(project.nodes)}")
    print(f"excel_wires={len(project.wires)}")
    print(f"excel_layout_positions={len(layout.positions)}")
    kinds = sorted({node.kind for node in project.nodes.values()})
    print(f"excel_kinds={','.join(kinds)}")
    dxf_project, dxf_layout, _ = _build_sample_project()
    wires, report = import_dxf(dxf_path, dxf_project, dxf_layout)
    print(f"dxf_total_entities={report.total}")
    print(f"dxf_wires_created={report.wires_created}")
    print(f"dxf_skipped={report.skipped}")
    print(f"dxf_unsupported={len(report.unsupported)}")
    ok = (
        len(project.nodes) == 5
        and len(project.wires) == 3
        and report.wires_created == 2
        and report.skipped == 0
    )
    print(f"templates_ok={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
