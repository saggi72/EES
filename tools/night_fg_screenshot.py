"""Night session F-G evidence — screenshots of every main window/dialog."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.domain.model import Endpoint  # noqa: E402
from msees.ui1.ui.connector_pair_dialog import ConnectorPairDialog  # noqa: E402
from msees.ui1.ui.cross_ref_dialog import CrossRefDialog  # noqa: E402
from msees.ui1.ui.label_format_dialog import LabelFormatDialog  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402

OUT = REPO_ROOT / "docs" / "reports"


def _save(widget, name: str) -> bool:
    path = OUT / name
    ok = widget.grab().save(str(path))
    print(f"screenshot saved: {path} (ok={ok})")
    return ok


def main(argv: list[str]) -> int:
    """Build the demo scene and capture every main window and dialog."""
    app = QApplication(argv)
    window = MainWindow()
    window.resize(1100, 750)
    # demo scene: ECU -> connector pair -> splice -> two ECUs + mass
    window.on_drop("ECU", 60.0, 60.0)
    window.on_drop("CONNECTOR", 380.0, 60.0)
    window.on_drop("CONNECTOR", 380.0, 260.0)
    window.on_drop("SPLICE", 620.0, 260.0)
    window.on_drop("ECU", 860.0, 160.0)
    window.on_drop("MASS", 860.0, 360.0)
    ids = list(window.project.nodes)
    ecu_a, b01, a02, splice, ecu_b, mass = ids
    items = {}
    for node_id in ids:
        item = window.node_item(node_id)
        assert item is not None
        items[node_id] = item
    window.create_wire(items[ecu_a].pins[0], items[b01].pins[0])
    window.create_wire(items[a02].pins[0], items[splice].pins[0])
    window.create_wire(items[splice].pins[1], items[ecu_b].pins[0])
    window.create_wire(items[ecu_b].pins[1], items[mass].pins[0])
    window.project.add_connector_pair(
        b01, a02, [(items[b01].pins[0].pin_id, items[a02].pins[0].pin_id)]
    )
    window.refresh_all_pairs()
    window.run_validation()
    window.show()
    window.canvas.fit()
    app.processEvents()
    ok = _save(window, "night-fg-main-window.png")
    # F1 help text (rendered as a label so it can be captured)
    from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

    help_widget = QWidget()
    help_widget.setWindowTitle("Phím tắt — MS EES UI-1")
    help_widget.resize(460, 420)
    layout = QVBoxLayout(help_widget)
    label = QLabel(window.shortcut_help_text())
    label.setStyleSheet("font-family: Consolas; font-size: 12px;")
    layout.addWidget(label)
    help_widget.show()
    app.processEvents()
    ok = _save(help_widget, "night-fg-f1-help.png") and ok
    # connector pair dialog
    pair_dialog = ConnectorPairDialog(window.project, window)
    pair_dialog.show()
    app.processEvents()
    ok = _save(pair_dialog, "night-fg-pair-dialog.png") and ok
    # label format dialog
    label_dialog = LabelFormatDialog(window.label_template, window)
    label_dialog.show()
    app.processEvents()
    ok = _save(label_dialog, "night-fg-label-dialog.png") and ok
    # CROSS_REF dialog (needs a second sheet)
    window.add_sheet()
    window.on_drop("CONNECTOR", 100.0, 100.0)
    cross_dialog = CrossRefDialog(window.book, window.book.active().id, window)
    cross_dialog.show()
    app.processEvents()
    ok = _save(cross_dialog, "night-fg-crossref-dialog.png") and ok
    # JIG window
    window.switch_sheet(0)
    jig_window = window.create_jig_view([ecu_a])
    if jig_window is not None:
        jig_window.resize(1100, 750)
        app.processEvents()
        ok = _save(jig_window, "night-fg-jig-window.png") and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
