"""UI-1 mockup screens tests — New Project, JIG dialog, JIG window, Files window.

Covers the five mockup screens: Tạo dự án mới, Chọn ECU cho JIG, JIG layout,
Quản lý dự án và tệp, plus the file registry and the editor menu bar.
"""

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.files import (  # noqa: E402
    ROLE_EXPORT,
    ROLE_IMPORT,
    ROLE_SCHEMATIC,
    FileRegistry,
)
from msees.ui1.domain.jig import derive_jig  # noqa: E402
from msees.ui1.ui.files_window import FilesWindow  # noqa: E402
from msees.ui1.ui.jig_dialog import (  # noqa: E402
    HANDLING_OPTIONS,
    JigDialog,
    duplicate_pin_warnings,
    external_nets,
)
from msees.ui1.ui.jig_window import JigWindow  # noqa: E402
from msees.ui1.ui.new_project_dialog import NewProjectDialog  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _build_jig_scene(window: MainWindow) -> None:
    """Two ECUs, a fuse, a mass and wires leaving the ECU set."""
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("ECU", 300.0, 0.0)
    window.on_drop("FUSE", 0.0, 200.0)
    window.on_drop("MASS", 300.0, 200.0)
    window.on_drop("CONNECTOR", 600.0, 0.0)
    ids = list(window.project.nodes)
    ecu_a, ecu_b, fuse, mass, connector = ids
    ecu_a_item = window.node_item(ecu_a)
    ecu_b_item = window.node_item(ecu_b)
    fuse_item = window.node_item(fuse)
    mass_item = window.node_item(mass)
    connector_item = window.node_item(connector)
    assert ecu_a_item and ecu_b_item and fuse_item and mass_item and connector_item
    window.create_wire(ecu_a_item.pins[0], ecu_b_item.pins[0])
    window.create_wire(fuse_item.pins[1], ecu_a_item.pins[1])
    window.create_wire(ecu_b_item.pins[1], mass_item.pins[0])
    window.create_wire(ecu_a_item.pins[2], connector_item.pins[0])


def test_new_project_dialog_settings(qtbot) -> None:
    dialog = NewProjectDialog()
    qtbot.addWidget(dialog)
    settings = dialog.settings()
    assert settings.project_type == "JIG test harness"  # mockup default
    assert settings.project_name == "JIG_SGC_MHU"
    assert settings.data_source == "Mở project hiện có"
    assert settings.layout_mode == "Tự động"


def test_jig_dialog_lists_ecus_and_nets(qtbot, window: MainWindow) -> None:
    _build_jig_scene(window)
    dialog = JigDialog(window)
    qtbot.addWidget(dialog)
    assert dialog._ecu_list.count() == 2  # two ECUs only
    assert dialog.selected_ecu_ids() == list(
        nid for nid, node in window.project.nodes.items() if node.kind == "ECU"
    )
    # wires leaving the ECU set: ECU-A.3 -> CONNECTOR.1
    rows = external_nets(window.project, dialog.selected_ecu_ids())
    assert len(rows) == 1
    assert dialog._net_table.rowCount() == 1
    assert dialog.net_handling() == [HANDLING_OPTIONS[0]]


def test_jig_dialog_duplicate_pin_warning(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    # two wires on the same ECU pin -> duplicate usage
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(ecu_item.pins[0], connector_item.pins[1])
    warnings = duplicate_pin_warnings(window.project, [ecu_id])
    assert len(warnings) == 1
    assert "gán 2 lần" in warnings[0]


def test_jig_window_renders(qtbot, window: MainWindow) -> None:
    _build_jig_scene(window)
    ecu_ids = [nid for nid, node in window.project.nodes.items() if node.kind == "ECU"]
    result = derive_jig(window.project, window.layout_model, ecu_ids)
    jig = JigWindow("JIG_SGC_MHU", result)
    qtbot.addWidget(jig)
    assert len(jig._node_items) == len(result.project.nodes)
    assert len(jig._wire_items) == len(result.project.wires)
    assert "JIG_SGC_MHU" in jig._header_label.text()
    assert "Đã kiểm tra" in jig._header_label.text()


def test_jig_window_breakouts(qtbot, window: MainWindow) -> None:
    _build_jig_scene(window)
    ecu_ids = [nid for nid, node in window.project.nodes.items() if node.kind == "ECU"]
    result = derive_jig(window.project, window.layout_model, ecu_ids)
    assert result.external_count == 1  # ECU-A.3 -> CONNECTOR.1 becomes breakout
    breakout_nodes = [node for node in result.project.nodes.values() if node.kind == "CROSS_REF"]
    assert len(breakout_nodes) == 1
    assert breakout_nodes[0].name.startswith("BREAKOUT")


def test_file_registry_filters() -> None:
    registry = FileRegistry("Project_Moi")
    registry.add("Sheet-01", ROLE_SCHEMATIC, ".msees")
    registry.add("pin_define.xlsx", ROLE_IMPORT, "Excel")
    registry.add("wire_list.xlsx", ROLE_EXPORT, "Excel")
    assert len(registry.filtered()) == 3
    assert len(registry.filtered(include_import=False)) == 2
    assert len(registry.filtered(include_export=False)) == 2
    assert len(registry.filtered(include_schematic=False)) == 2
    assert all(record.status == "NOT_VERIFIED" for record in registry.records)


def test_files_window_table(qtbot) -> None:
    registry = FileRegistry("Project_Moi")
    registry.add("Sheet-01", ROLE_SCHEMATIC, ".msees")
    registry.add("pin_define.xlsx", ROLE_IMPORT, "Excel")
    registry.add("wire_list.xlsx", ROLE_EXPORT, "Excel")
    window = FilesWindow(registry)
    qtbot.addWidget(window)
    assert window.table.rowCount() == 3
    assert window.table.item(0, 0).text() == "Sheet-01"
    assert window.table.item(0, 4).text() == "NOT_VERIFIED"
    # filter: hide imports
    window._filter_import.setChecked(False)
    assert window.table.rowCount() == 2


def test_editor_menu_bar(window: MainWindow) -> None:
    bar = window.menuBar()
    assert bar is not None
    titles = [action.text() for action in bar.actions()]
    assert "MS EES" in titles
    assert "Sơ đồ" in titles
    assert "Dữ liệu" in titles
    assert "Kiểm tra" in titles
    assert "Cài đặt" in titles


def test_editor_pin_table_columns(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.edit_wire_field(wire_id, "cross_section", "0.35")
    window.edit_wire_field(wire_id, "color", "B")
    window.edit_wire_field(wire_id, "wire_type", "FLRY-A")
    table = window.pin_table
    assert table.columnCount() == 7
    headers = [table.horizontalHeaderItem(i).text() for i in range(7)]
    assert headers == [
        "Connector",
        "Pin",
        "Tín hiệu",
        "Dây",
        "Màu",
        "Loại dây",
        "Dài (mm)",
    ]
    # the first ECU pin row carries the wire label
    assert table.item(0, 3) is not None
    assert table.item(0, 3).text() != ""


def test_editor_library_has_ten_kinds(window: MainWindow) -> None:
    palette = window._palette
    names = [palette.item(i).text() for i in range(palette.count())]
    assert names == [
        "ECU",
        "CONNECTOR",
        "SPLICE",
        "FUSE",
        "MASS",
        "CROSS_REF",
        "BREAKOUT",
        "LOAD",
        "BATTERY",
        "GROUND",
    ]


def test_export_records_file(window: MainWindow, tmp_path: Path) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    path = tmp_path / "out.dxf"
    assert window.export_dxf(path) is True
    roles = [record.role for record in window._registry.records]
    assert ROLE_EXPORT in roles
    names = [record.name for record in window._registry.records]
    assert "out.dxf" in names
