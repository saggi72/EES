"""Generate sample Excel/DXF templates for the UI-1 editor (run once).

Outputs (tools/templates/):
    pins_wires_template.xlsx   — Excel template: Pins + Wires sheets, sample rows
    schematic_template.dxf     — DXF template: 3 nodes + 2 wires, mm units
    README.md                  — how to use the templates

Run: .venv\\Scripts\\python.exe tools\\make_templates.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font, PatternFill  # noqa: E402

from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.io.dxf_io import export_dxf  # noqa: E402
from msees.ui1.scene.layout import LayoutModel  # noqa: E402

TEMPLATE_DIR = REPO_ROOT / "tools" / "templates"

PIN_HEADERS = ["Nút", "Loại", "Mã pin", "Tín hiệu"]
WIRE_HEADERS = [
    "Nhãn",
    "Từ",
    "Tới",
    "Số đoạn",
    "Tiết diện",
    "Màu",
    "Loại dây",
    "Dài (mm)",
]

PIN_SAMPLE = [
    ["ECU-A", "ECU", "1", "IGN"],
    ["ECU-A", "ECU", "2", "GND"],
    ["ECU-A", "ECU", "3", "CANH"],
    ["ECU-A", "ECU", "4", "CANL"],
    ["X1", "CONNECTOR", "1", "SIG-A"],
    ["X1", "CONNECTOR", "2", "SIG-B"],
    ["X1", "CONNECTOR", "3", "GND"],
    ["SPL-1", "SPLICE", "P1", ""],
    ["SPL-1", "SPLICE", "P2", ""],
    ["F1", "FUSE", "IN", ""],
    ["F1", "FUSE", "OUT", ""],
    ["M1", "MASS", "GND", ""],
]

WIRE_SAMPLE = [
    ["912/5_0.35 B FLRY-A", "ECU-A.1", "X1.1", "912/5", "0.35", "B", "FLRY-A", ""],
    ["912/6_0.5 R FLRY-B", "ECU-A.2", "X1.3", "912/6", "0.5", "R", "FLRY-B", ""],
    ["912/7_1.0 BK FLRY-A", "F1.OUT", "M1.GND", "912/7", "1.0", "BK", "FLRY-A", ""],
]

HEADER_FILL = PatternFill("solid", fgColor="DDEBF7")
HEADER_FONT = Font(bold=True)


def _style_header(sheet: object, headers: list[str]) -> None:
    """Write a styled header row."""
    sheet.append(headers)  # type: ignore[attr-defined]
    for cell in sheet[1]:  # type: ignore[index]
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT


def make_excel_template(path: Path) -> Path:
    """Write the Excel template with Pins and Wires sheets."""
    workbook = Workbook()
    pins_sheet = workbook.active
    assert pins_sheet is not None
    pins_sheet.title = "Pins"
    _style_header(pins_sheet, PIN_HEADERS)
    for row in PIN_SAMPLE:
        pins_sheet.append(row)
    wires_sheet = workbook.create_sheet("Wires")
    _style_header(wires_sheet, WIRE_HEADERS)
    for row in WIRE_SAMPLE:
        wires_sheet.append(row)
    pins_sheet.column_dimensions["A"].width = 14
    pins_sheet.column_dimensions["B"].width = 12
    pins_sheet.column_dimensions["C"].width = 10
    pins_sheet.column_dimensions["D"].width = 14
    wires_sheet.column_dimensions["A"].width = 26
    for column in ("B", "C"):
        wires_sheet.column_dimensions[column].width = 12
    workbook.save(path)
    return path


def _build_sample_project() -> tuple[Project, LayoutModel, dict[str, float]]:
    """Build the sample schematic used for the DXF template."""
    project = Project()
    layout = LayoutModel()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    splice = project.add_node("SPLICE", name="SPL-1")
    layout.set(ecu.id, 40.0, 60.0)
    layout.set(connector.id, 340.0, 60.0)
    layout.set(splice.id, 200.0, 240.0)
    wire_1 = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
        cross_section="0.35",
        color="B",
        wire_type="FLRY-A",
    )
    wire_2 = project.add_wire(
        Endpoint(connector.id, connector.pins[1].id),
        Endpoint(splice.id, splice.pins[0].id),
        segment_ref="912/6",
        cross_section="0.5",
        color="R",
        wire_type="FLRY-B",
    )
    return project, layout, {wire_1.id: 190.0, wire_2.id: 170.0}


def make_dxf_template(path: Path) -> Path:
    """Write the DXF template (3 nodes, 2 wires, mm units)."""
    project, layout, bends = _build_sample_project()
    return export_dxf(project, layout, bends, path)


def make_readme(path: Path) -> Path:
    """Write the template usage README."""
    path.write_text(
        "# Template mẫu — Excel & DXF (UI-1)\n"
        "\n"
        "Sinh tự động bằng `tools/make_templates.py`. Sửa template rồi nhập lại\n"
        "qua nút **DXF/Excel** trên toolbar của editor (`main.py`).\n"
        "\n"
        "## pins_wires_template.xlsx\n"
        "\n"
        "- Sheet **Pins**: Nút | Loại | Mã pin | Tín hiệu\n"
        "  - Loại hợp lệ: ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF\n"
        "- Sheet **Wires**: Nhãn | Từ | Tới | Số đoạn | Tiết diện | Màu | Loại dây | Dài (mm)\n"
        "  - Từ/Tới dùng nhãn `Nút.MãPin` (ví dụ `ECU-A.1`)\n"
        "  - Cột Nhãn và Dài (mm) chỉ để đọc — khi nhập sẽ được tính lại\n"
        "\n"
        "## schematic_template.dxf\n"
        "\n"
        "- Layer **NODES**: khung nút + chấm pin\n"
        "- Layer **WIRES**: polyline dây — chỉ entity trên layer này được nhập\n"
        "- Layer **TEXT**: tên nút, mã pin, nhãn dây\n"
        "- Đơn vị: mm (INSUNITS=4)\n"
        "- Khi nhập, đầu/cuối dây được snap vào pin gần nhất (dung sai 15 mm)\n"
        "\n"
        "## Quy trình gợi ý\n"
        "\n"
        "1. Mở editor: `.venv\\Scripts\\python.exe main.py`\n"
        "2. Nhập Excel để tạo nút + dây từ bảng\n"
        "3. Xuất DXF để kiểm tra bằng CAD viewer (FreeCAD/BricsCAD)\n"
        "4. Sửa trong editor, xuất lại Excel/DXF khi cần\n",
        encoding="utf-8",
    )
    return path


def main() -> int:
    """Generate all templates and verify they load."""
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
    excel_path = make_excel_template(TEMPLATE_DIR / "pins_wires_template.xlsx")
    dxf_path = make_dxf_template(TEMPLATE_DIR / "schematic_template.dxf")
    readme_path = make_readme(TEMPLATE_DIR / "README.md")
    print(f"excel: {excel_path} ({excel_path.stat().st_size} bytes)")
    print(f"dxf:   {dxf_path} ({dxf_path.stat().st_size} bytes)")
    print(f"readme: {readme_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
