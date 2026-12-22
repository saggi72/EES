"""T9 tests — new validation rules: duplicate device names (VAL-011) and
power-to-ground short (VAL-012), plus the validation panel jump-to-object.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.model import Endpoint  # noqa: E402
from msees.ui1.domain.validation import validate_project  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _codes(issues) -> list[str]:
    return [issue.code for issue in issues]


# ------------------------------------------------------- duplicate names
def test_duplicate_device_names_reported(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    first, second = list(window.project.nodes)
    window.project.nodes[second].name = window.project.nodes[first].name
    issues = validate_project(window.project)
    duplicates = [issue for issue in issues if issue.code == "VAL-011"]
    assert len(duplicates) == 1
    assert duplicates[0].severity == "ERROR"
    assert duplicates[0].node_id == second


def test_unique_names_not_reported(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    issues = validate_project(window.project)
    assert "VAL-011" not in _codes(issues)


def test_duplicate_names_case_insensitive(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    first, second = list(window.project.nodes)
    window.project.nodes[first].name = "ECU-A"
    window.project.nodes[second].name = "ecu-a"
    issues = validate_project(window.project)
    assert "VAL-011" in _codes(issues)


# ------------------------------------------------------- power short
def test_battery_to_mass_is_short(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("MASS", 300.0, 0.0)
    battery_id, mass_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    mass = window.project.nodes[mass_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(mass.id, mass.pins[0].id)
    )
    window.insert_wire(wire)
    issues = validate_project(window.project)
    shorts = [issue for issue in issues if issue.code == "VAL-012"]
    assert len(shorts) == 1
    assert shorts[0].severity == "ERROR"
    assert shorts[0].wire_id == wire.id


def test_battery_to_ground_is_short(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("GROUND", 300.0, 0.0)
    battery_id, ground_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    ground = window.project.nodes[ground_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(ground.id, ground.pins[0].id)
    )
    window.insert_wire(wire)
    issues = validate_project(window.project)
    assert "VAL-012" in _codes(issues)


def test_battery_to_ecu_not_short(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    battery_id, ecu_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    ecu = window.project.nodes[ecu_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(ecu.id, ecu.pins[0].id)
    )
    window.insert_wire(wire)
    issues = validate_project(window.project)
    assert "VAL-012" not in _codes(issues)


# ------------------------------------------------------- panel integration
def test_validation_panel_lists_new_rules(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("MASS", 300.0, 0.0)
    battery_id, mass_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    mass = window.project.nodes[mass_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(mass.id, mass.pins[0].id)
    )
    window.insert_wire(wire)
    window.run_validation()
    panel = window.validation_panel
    codes = {
        panel.item(row, 1).text() for row in range(panel.rowCount()) if panel.item(row, 1)
    }
    assert "VAL-012" in codes


def test_validation_panel_click_jumps_to_wire(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("MASS", 300.0, 0.0)
    battery_id, mass_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    mass = window.project.nodes[mass_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(mass.id, mass.pins[0].id)
    )
    window.insert_wire(wire)
    window.run_validation()
    panel = window.validation_panel
    row = next(
        row
        for row in range(panel.rowCount())
        if panel.item(row, 1) is not None and panel.item(row, 1).text() == "VAL-012"
    )
    panel.cellClicked.emit(row, 0)
    selected = window._scene().selectedItems()
    from msees.ui1.ui.items import WireItem

    assert any(isinstance(item, WireItem) and item.wire_id == wire.id for item in selected)


def test_short_wire_marked_error_on_canvas(window: MainWindow) -> None:
    window.on_drop("BATTERY", 0.0, 0.0)
    window.on_drop("MASS", 300.0, 0.0)
    battery_id, mass_id = list(window.project.nodes)
    battery = window.project.nodes[battery_id]
    mass = window.project.nodes[mass_id]
    wire = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(mass.id, mass.pins[0].id)
    )
    window.insert_wire(wire)
    window.run_validation()
    item = window.wire_item(wire.id)
    assert item is not None
    assert item.has_error()
