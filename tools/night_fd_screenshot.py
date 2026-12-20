"""Night session F-D evidence — validation panel with VAL-004..VAL-010 firing."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication, QTabWidget  # noqa: E402

from msees.ui1.domain.model import Endpoint  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    """Build a scene with violations, run validation and save a screenshot."""
    app = QApplication(argv)
    window = MainWindow()
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("ECU", 320.0, 60.0)
    window.on_drop("SPLICE", 200.0, 220.0)
    window.on_drop("FUSE", 40.0, 240.0)
    window.on_drop("MASS", 320.0, 240.0)
    ecu_a, ecu_b, splice, fuse, mass = list(window.project.nodes)
    ecu_a_item = window.node_item(ecu_a)
    ecu_b_item = window.node_item(ecu_b)
    splice_item = window.node_item(splice)
    fuse_item = window.node_item(fuse)
    assert ecu_a_item and ecu_b_item and splice_item and fuse_item
    # VAL-004: same number on two different nets
    window.create_wire(ecu_a_item.pins[0], ecu_b_item.pins[0])
    window.create_wire(ecu_a_item.pins[1], splice_item.pins[0])
    wire_ids = list(window.project.wires)
    window.edit_wire_field(wire_ids[0], "segment_ref", "912/5")
    window.edit_wire_field(wire_ids[1], "segment_ref", "912/5")
    # VAL-009: pin used twice
    window.create_wire(ecu_a_item.pins[1], fuse_item.pins[0])
    # VAL-005: open end (dangling endpoint)
    window.project.add_wire(
        Endpoint(ecu_b, window.project.nodes[ecu_b].pins[2].id),
        Endpoint("missing-node", "missing-pin"),
        segment_ref="912/9",
    )
    window.run_validation()
    window.canvas.fit()
    window.show()
    app.processEvents()
    # switch to the validation tab so the rules are visible
    for tab in window.findChildren(QTabWidget):
        tab.setCurrentWidget(window._validation_panel)
    app.processEvents()
    out = REPO_ROOT / "docs" / "reports" / "night-fd-validation.png"
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
