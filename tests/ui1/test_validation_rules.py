"""F-D tests — validation rules VAL-004..VAL-010, each with positive and negative.

Positive = the rule fires on bad data; negative = the rule stays silent on
good data. Thresholds are configurable; the default is TBD (rule off).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.domain.validation import (  # noqa: E402
    ValidationConfig,
    load_validation_config,
    validate_project,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


def _codes(project: Project, config: ValidationConfig | None = None) -> list[str]:
    return [issue.code for issue in validate_project(project, config)]


def _two_ecus_one_wire() -> tuple[Project, str, str]:
    project = Project()
    ecu_a = project.add_node("ECU", name="ECU-A")
    ecu_b = project.add_node("ECU", name="ECU-B")
    project.add_wire(
        Endpoint(ecu_a.id, ecu_a.pins[0].id),
        Endpoint(ecu_b.id, ecu_b.pins[0].id),
        segment_ref="912/5",
    )
    return project, ecu_a.id, ecu_b.id


# ---------------------------------------------------------------- VAL-004
def test_val004_duplicate_number_different_nets_fires() -> None:
    project = Project()
    ecu_a = project.add_node("ECU", name="ECU-A")
    ecu_b = project.add_node("ECU", name="ECU-B")
    ecu_c = project.add_node("ECU", name="ECU-C")
    ecu_d = project.add_node("ECU", name="ECU-D")
    project.add_wire(
        Endpoint(ecu_a.id, ecu_a.pins[0].id),
        Endpoint(ecu_b.id, ecu_b.pins[0].id),
        segment_ref="912/5",
    )
    project.add_wire(
        Endpoint(ecu_c.id, ecu_c.pins[0].id),
        Endpoint(ecu_d.id, ecu_d.pins[0].id),
        segment_ref="912/5",
    )
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-004"]
    assert len(issues) == 1
    assert issues[0].severity == "ERROR"
    assert "912/5" in issues[0].message
    assert issues[0].wire_id is not None


def test_val004_same_number_same_net_silent() -> None:
    project = Project()
    ecu_a = project.add_node("ECU", name="ECU-A")
    splice = project.add_node("SPLICE", name="SP1")
    ecu_b = project.add_node("ECU", name="ECU-B")
    project.add_wire(
        Endpoint(ecu_a.id, ecu_a.pins[0].id),
        Endpoint(splice.id, splice.pins[0].id),
        segment_ref="912/5",
    )
    project.add_wire(
        Endpoint(splice.id, splice.pins[0].id),
        Endpoint(ecu_b.id, ecu_b.pins[0].id),
        segment_ref="912/5",
    )
    assert "VAL-004" not in _codes(project)


# ---------------------------------------------------------------- VAL-005
def test_val005_open_end_fires() -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint("missing-node", "missing-pin"),
        segment_ref="912/5",
    )
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-005"]
    assert len(issues) == 1
    assert issues[0].severity == "ERROR"
    assert issues[0].wire_id == wire.id


def test_val005_closed_wire_silent() -> None:
    project, _a, _b = _two_ecus_one_wire()
    assert "VAL-005" not in _codes(project)


# ---------------------------------------------------------------- VAL-006
def test_val006_cross_section_above_limit_fires() -> None:
    project, _a, _b = _two_ecus_one_wire()
    wire = next(iter(project.wires.values()))
    wire.cross_section = "2.5"
    config = ValidationConfig(max_cross_section_by_kind={"ECU": 1.0})
    issues = [issue for issue in validate_project(project, config) if issue.code == "VAL-006"]
    assert len(issues) == 1
    assert issues[0].severity == "WARNING"
    assert "2.5" in issues[0].message


def test_val006_default_tbd_is_silent() -> None:
    project, _a, _b = _two_ecus_one_wire()
    wire = next(iter(project.wires.values()))
    wire.cross_section = "99.0"
    assert "VAL-006" not in _codes(project)  # default TBD: no invented limit


def test_val006_within_limit_silent() -> None:
    project, _a, _b = _two_ecus_one_wire()
    wire = next(iter(project.wires.values()))
    wire.cross_section = "0.5"
    config = ValidationConfig(max_cross_section_by_kind={"ECU": 1.0})
    assert "VAL-006" not in _codes(project, config)


def test_validation_config_load(tmp_path: Path) -> None:
    path = tmp_path / "validation_config.json"
    path.write_text(
        json.dumps({"max_cross_section_by_kind": {"ECU": 1.0, "FUSE": "2"}}),
        encoding="utf-8",
    )
    config = load_validation_config(path)
    assert config.max_cross_section("ECU") == 1.0
    assert config.max_cross_section("FUSE") == 2.0
    assert config.max_cross_section("MASS") is None
    assert load_validation_config(tmp_path / "missing.json").max_cross_section("ECU") is None


# ---------------------------------------------------------------- VAL-007
def test_val007_splice_below_two_wires_fires() -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    splice = project.add_node("SPLICE", name="SP1")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(splice.id, splice.pins[0].id),
        segment_ref="912/5",
    )
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-007"]
    assert len(issues) == 1
    assert issues[0].node_id == splice.id
    assert "SP1" in issues[0].message


def test_val007_splice_with_two_wires_silent() -> None:
    project = Project()
    ecu_a = project.add_node("ECU", name="ECU-A")
    ecu_b = project.add_node("ECU", name="ECU-B")
    splice = project.add_node("SPLICE", name="SP1")
    project.add_wire(
        Endpoint(ecu_a.id, ecu_a.pins[0].id),
        Endpoint(splice.id, splice.pins[0].id),
        segment_ref="912/5",
    )
    project.add_wire(
        Endpoint(splice.id, splice.pins[1].id),
        Endpoint(ecu_b.id, ecu_b.pins[0].id),
        segment_ref="912/6",
    )
    assert "VAL-007" not in _codes(project)


# ---------------------------------------------------------------- VAL-008
def test_val008_fuse_without_output_fires() -> None:
    project = Project()
    fuse = project.add_node("FUSE", name="F1")
    ecu = project.add_node("ECU", name="ECU-A")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(fuse.id, fuse.pins[0].id),  # IN only
        segment_ref="912/5",
    )
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-008"]
    assert len(issues) == 1
    assert issues[0].node_id == fuse.id
    assert "F1" in issues[0].message


def test_val008_fuse_with_output_silent() -> None:
    project = Project()
    fuse = project.add_node("FUSE", name="F1")
    ecu = project.add_node("ECU", name="ECU-A")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(fuse.id, fuse.pins[0].id),
        segment_ref="912/5",
    )
    project.add_wire(
        Endpoint(fuse.id, fuse.pins[1].id),
        Endpoint(ecu.id, ecu.pins[1].id),
        segment_ref="912/6",
    )
    assert "VAL-008" not in _codes(project)


# ---------------------------------------------------------------- VAL-009
def test_val009_duplicate_pin_usage_fires() -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
    )
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[1].id),
        segment_ref="912/6",
    )
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-009"]
    assert len(issues) == 1
    assert issues[0].node_id == ecu.id
    assert "ECU-A.1" in issues[0].message


def test_val009_single_usage_silent() -> None:
    project, _a, _b = _two_ecus_one_wire()
    assert "VAL-009" not in _codes(project)


# ---------------------------------------------------------------- VAL-010
def test_val010_mass_not_connected_fires() -> None:
    project = Project()
    project.add_node("MASS", name="M1")
    issues = [issue for issue in validate_project(project) if issue.code == "VAL-010"]
    assert len(issues) == 1
    assert issues[0].severity == "WARNING"
    assert "M1" in issues[0].message


def test_val010_connected_mass_silent() -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    mass = project.add_node("MASS", name="M1")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[1].id),
        Endpoint(mass.id, mass.pins[0].id),
        segment_ref="912/5",
    )
    assert "VAL-010" not in _codes(project)


# ------------------------------------------------------- panel + jump to object
def test_validation_panel_lists_new_rules_and_jumps(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("SPLICE", 0.0, 0.0)
    window.on_drop("MASS", 300.0, 0.0)
    window.run_validation()
    panel = window._validation_panel
    codes = {panel.item(row, 1).text() for row in range(panel.rowCount())}
    assert "VAL-007" in codes
    assert "VAL-010" in codes
    # clicking a VAL-007 row selects the splice node on the canvas
    row = next(row for row in range(panel.rowCount()) if panel.item(row, 1).text() == "VAL-007")
    panel.cellClicked.emit(row, 0)
    selected = [item for item in window._scene().selectedItems()]
    assert any(getattr(item, "node_id", None) is not None for item in selected)


def test_validate_project_sorted_errors_first() -> None:
    project = Project()
    project.add_node("MASS", name="M1")  # WARNING
    ecu = project.add_node("ECU", name="ECU-A")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint("missing", "missing"),
        segment_ref="912/5",
    )  # ERROR
    issues = validate_project(project)
    severities = [issue.severity for issue in issues]
    assert severities == sorted(severities, key=lambda value: 0 if value == "ERROR" else 1)
    assert issues[0].severity == "ERROR"
