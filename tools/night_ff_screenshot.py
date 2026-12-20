"""Night session F-F evidence — two sheets, title block, zone rulers, CROSS_REF."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    """Build two sheets, set a CROSS_REF, save screenshots of both sheets."""
    app = QApplication(argv)
    window = MainWindow()
    window.resize(1100, 750)
    window.book.active().title_block.title = "Nguồn & ECU"
    window.book.active().title_block.drawing_no = "EES-001"
    window.book.active().title_block.revision = "A"
    window.on_drop("ECU", 60.0, 60.0)
    window.on_drop("CROSS_REF", 380.0, 60.0)
    ecu_id, cross_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    cross_item = window.node_item(cross_id)
    assert ecu_item is not None and cross_item is not None
    window.create_wire(ecu_item.pins[0], cross_item.pins[0])
    window.add_sheet()
    window.book.active().title_block.title = "Ngoại vi"
    window.book.active().title_block.drawing_no = "EES-002"
    window.on_drop("CONNECTOR", 80.0, 80.0)
    window.on_drop("CONNECTOR", 420.0, 80.0)
    target_id = next(iter(window.project.nodes))
    target_sheet_id = window.book.active().id
    window.switch_sheet(0)
    window.set_cross_ref(cross_id, target_sheet_id, target_id)
    window.show()
    window.canvas.fit()
    app.processEvents()
    out1 = REPO_ROOT / "docs" / "reports" / "night-ff-sheet1.png"
    saved1 = window.grab().save(str(out1))
    # jump via the CROSS_REF double-click handler
    window._on_node_double_clicked(cross_id)
    app.processEvents()
    out2 = REPO_ROOT / "docs" / "reports" / "night-ff-sheet2.png"
    saved2 = window.grab().save(str(out2))
    pdf_path = REPO_ROOT / "docs" / "reports" / "night-ff-schematic.pdf"
    ok_pdf = window.export_pdf(pdf_path)
    print(f"screenshot saved: {out1} (ok={saved1})")
    print(f"screenshot saved: {out2} (ok={saved2})")
    print(f"pdf saved: {pdf_path} (ok={ok_pdf})")
    return 0 if saved1 and saved2 and ok_pdf else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
