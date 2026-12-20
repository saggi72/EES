"""JIG reference layout demo — reproduces the professional reference diagram.

Builds a JIG layout like the reference image: BATTERY (+) 12V, GROUND (-)
KL31, fuses with ratings (3A/1A/15A/5A), SGC MODULE (CON1/CON2/CON3),
MHU MODULE (MAIN), USB, ETH 1000BASE-T1/TX, SVM, FM ANT, LTE/GNSS ANT,
with power wires (red), ground wires (black) and signal wires (green).

Run: .venv\\Scripts\\python.exe tools\\jig_reference_demo.py
Screenshot: .venv\\Scripts\\python.exe tools\\jig_reference_demo.py --screenshot out.png
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.domain.jig import JigResult  # noqa: E402
from msees.ui1.domain.model import Endpoint, Node, Pin, Project, new_id  # noqa: E402
from msees.ui1.scene.layout import LayoutModel  # noqa: E402
from msees.ui1.ui.jig_window import JigWindow  # noqa: E402

OUT_DIR = REPO_ROOT / "docs" / "reports"

# (name, kind, rating, pins[(code, signal)], x, y)
NODE_SPECS: tuple[tuple[str, str, str, tuple[tuple[str, str], ...], float, float], ...] = (
    (
        "BATTERY (+) 12V",
        "BATTERY",
        "",
        (("+", "12V"), ("-", "GND")),
        40.0,
        120.0,
    ),
    ("GROUND (-) / KL31", "GROUND", "", (("GND", "KL31"),), 40.0, 420.0),
    ("F1", "FUSE", "3A", (("IN", ""), ("OUT", "")), 300.0, 100.0),
    ("F2", "FUSE", "3A", (("IN", ""), ("OUT", "")), 300.0, 150.0),
    ("F3", "FUSE", "3A", (("IN", ""), ("OUT", "")), 300.0, 200.0),
    ("F4", "FUSE", "1A", (("IN", ""), ("OUT", "")), 300.0, 250.0),
    (
        "SGC CON1 (40-PIN)",
        "CONNECTOR",
        "",
        (
            ("1", "KL30 Battery+"),
            ("2", "KL30 Battery-"),
            ("21,22", "KL30 Battery+"),
            ("3,4", "KL31 Battery-"),
            ("20,24", "KL31 Battery-"),
            ("5", "ACC Input"),
            ("25", "KL15 Input"),
        ),
        560.0,
        60.0,
    ),
    (
        "SGC CON2 (40-PIN)",
        "CONNECTOR",
        "",
        (
            ("3", "AGND"),
            ("5", "VDDS"),
            ("10", "+15V"),
            ("1", "Power AGND"),
            ("6", "Brake Sw"),
            ("9", "Brake Sw"),
            ("11", "Vacuum"),
            ("18,19", "EVCC CP/DP"),
            ("26", "EEPROM"),
            ("28", "Lock Gun"),
            ("24,36", "LEDs Reset"),
        ),
        560.0,
        260.0,
    ),
    (
        "SGC CON3 (28-PIN HVAC)",
        "CONNECTOR",
        "",
        (
            ("6,7", "PTC"),
            ("2", "Front Blower PWM"),
            ("3", "Front Blower PWM"),
            ("17", "Rear Blower Relay"),
            ("13", "Air Door Mtr"),
            ("20", "Temp Sensor"),
        ),
        560.0,
        520.0,
    ),
    (
        "MHU MAIN (40-PIN)",
        "CONNECTOR",
        "",
        (
            ("1", "KL30 VBAT"),
            ("2,3", "KL30 VBAT"),
            ("3,4", "KL30 VBAT"),
            ("14", "SGC-KL30"),
            ("16", "SGC-KL30"),
            ("21,22", "KL31 GND"),
            ("23", "KL31 GND"),
            ("34,35", "SGC-KL31 / GND"),
        ),
        900.0,
        300.0,
    ),
    (
        "USB",
        "CONNECTOR",
        "",
        (("A1", "GND"), ("A12", "GND"), ("A4", "Vct"), ("A6", "Vbus"), ("A7", "Shield")),
        40.0,
        620.0,
    ),
    (
        "ETH 1000BASE-T1",
        "CONNECTOR",
        "",
        (("1", "GND"), ("2", "GND"), ("3", "GND"), ("4", "Shield")),
        300.0,
        620.0,
    ),
    (
        "ETH 1000BASE-TX",
        "CONNECTOR",
        "",
        (("1", "Shield"), ("2", "GND"), ("3", "GND"), ("4", "Shield")),
        300.0,
        740.0,
    ),
    (
        "SVM",
        "CONNECTOR",
        "",
        (
            ("CAM1 2", "GND"),
            ("CAM1 3", "GND"),
            ("CAM2 2", "GND"),
            ("CAM2 3", "GND"),
            ("CAM3 2", "GND"),
            ("CAM3 3", "GND"),
        ),
        560.0,
        620.0,
    ),
    ("FM ANT", "CONNECTOR", "", (("1", ""), ("2", "")), 820.0, 620.0),
    ("LTE/GNSS ANT", "CONNECTOR", "", (("1", ""), ("2", "")), 820.0, 740.0),
)

# (from_node, from_pin_index, to_node, to_pin_index, colour)
WIRE_SPECS: tuple[tuple[str, int, str, int, str], ...] = (
    ("BATTERY (+) 12V", 0, "F1", 0, "R"),
    ("BATTERY (+) 12V", 0, "F2", 0, "R"),
    ("BATTERY (+) 12V", 0, "F3", 0, "R"),
    ("BATTERY (+) 12V", 0, "F4", 0, "R"),
    ("F1", 1, "SGC CON1 (40-PIN)", 0, "R"),
    ("F2", 1, "SGC CON1 (40-PIN)", 2, "R"),
    ("F3", 1, "SGC CON1 (40-PIN)", 5, "R"),
    ("F4", 1, "SGC CON1 (40-PIN)", 6, "R"),
    ("GROUND (-) / KL31", 0, "SGC CON1 (40-PIN)", 3, "BK"),
    ("GROUND (-) / KL31", 0, "MHU MAIN (40-PIN)", 5, "BK"),
    ("SGC CON1 (40-PIN)", 1, "MHU MAIN (40-PIN)", 0, "G"),
    ("SGC CON2 (40-PIN)", 0, "MHU MAIN (40-PIN)", 3, "G"),
    ("SGC CON3 (28-PIN HVAC)", 0, "MHU MAIN (40-PIN)", 4, "G"),
    ("USB", 0, "SVM", 0, "BK"),
    ("ETH 1000BASE-T1", 0, "SVM", 2, "G"),
    ("ETH 1000BASE-TX", 0, "SVM", 4, "G"),
    ("FM ANT", 0, "LTE/GNSS ANT", 0, "G"),
)


def build_reference_project() -> tuple[Project, LayoutModel]:
    """Build the reference JIG layout project."""
    project = Project()
    layout = LayoutModel()
    nodes: dict[str, Node] = {}
    for name, kind, rating, pins, x, y in NODE_SPECS:
        node = Node(
            id=new_id(),
            kind=kind,
            name=name,
            pins=[Pin(id=new_id(), code=code, signal_name=signal) for code, signal in pins],
            rating=rating,
        )
        project.nodes[node.id] = node
        layout.set(node.id, x, y)
        nodes[name] = node
    for from_name, from_index, to_name, to_index, colour in WIRE_SPECS:
        from_node = nodes[from_name]
        to_node = nodes[to_name]
        project.add_wire(
            Endpoint(from_node.id, from_node.pins[from_index].id),
            Endpoint(to_node.id, to_node.pins[to_index].id),
            segment_ref=f"912/{len(project.wires) + 1}",
            cross_section="0.5",
            color=colour,
            wire_type="FLRY-A",
        )
    return project, layout


def main(argv: list[str]) -> int:
    """Open the reference JIG layout; with --screenshot, render and exit."""
    app = QApplication(argv)
    project, layout = build_reference_project()
    result = JigResult(project=project, layout=layout)
    window = JigWindow("JIG_SGC_MHU (reference)", result)
    window.resize(1500, 950)
    window.show()
    app.processEvents()
    # readable zoom for the reference layout (fit() zooms out too far)
    window.canvas.resetTransform()
    window.canvas.scale(1.25, 1.25)
    window.canvas.centerOn(570.0, 430.0)
    app.processEvents()
    if "--screenshot" in argv:
        index = argv.index("--screenshot")
        out = Path(argv[index + 1])
        saved = window.grab().save(str(out))
        print(f"screenshot saved: {out} (ok={saved})")
        return 0 if saved else 1
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
