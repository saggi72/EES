"""UI-1 JIG dialog — "Chọn ECU cho JIG" (mockup SelectEcu).

Left: ECU checkboxes. Right: external-net handling table (Net | Từ | Tới |
Xử lý nối ngoài) with per-row combo boxes, power notes and a duplicate-pin
warning. OK derives the JIG layout.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from msees.ui1.domain.jig import jig_scope
from msees.ui1.domain.model import Project

if TYPE_CHECKING:
    from msees.ui1.ui.window import MainWindow

HANDLING_OPTIONS = ("Cổng breakout", "Thêm tải giả", "Thiết bị mô phỏng")


def external_nets(project: Project, ecu_ids: list[str]) -> list[tuple[str, str, str]]:
    """Return (net_label, from_label, to_label) for wires leaving the kept set.

    Power and trace nodes (FUSE, MASS, SPLICE) are always kept by the JIG
    derivation, and connector pairs are traced through to the far ECU, so
    wires inside that scope are not "external".
    """
    kept, _pair_ids = jig_scope(project, ecu_ids)
    rows: list[tuple[str, str, str]] = []
    for wire in project.wires.values():
        a_kept = wire.endpoint_a.node_id in kept
        b_kept = wire.endpoint_b.node_id in kept
        if a_kept == b_kept:
            continue
        kept_endpoint = wire.endpoint_a if a_kept else wire.endpoint_b
        outside_endpoint = wire.endpoint_b if a_kept else wire.endpoint_a
        net_label = wire.segment_ref or wire.wire_number or "NET"
        rows.append(
            (
                net_label,
                project.endpoint_label(kept_endpoint),
                project.endpoint_label(outside_endpoint),
            )
        )
    return rows


def duplicate_pin_warnings(project: Project, ecu_ids: list[str]) -> list[str]:
    """Return warnings for pins used by more than one wire."""
    usage: dict[tuple[str, str], int] = {}
    for wire in project.wires.values():
        for endpoint in (wire.endpoint_a, wire.endpoint_b):
            key = (endpoint.node_id, endpoint.pin_id)
            usage[key] = usage.get(key, 0) + 1
    warnings: list[str] = []
    for (node_id, pin_id), count in usage.items():
        if count > 1 and node_id in ecu_ids:
            node = project.nodes[node_id]
            pin = project.pin(node_id, pin_id)
            warnings.append(f"{node.name} cần pin {pin.code} dây, gán {count} lần.")
    return warnings


class JigDialog(QDialog):
    """ECU selection + external-net handling for the JIG derivation."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(window)
        self._window = window
        self._project = window.project
        self.setWindowTitle("Chọn ECU cho JIG")
        self.resize(860, 520)
        root = QVBoxLayout(self)
        title = QLabel("Chọn ECU cho JIG")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        root.addWidget(title)
        root.addWidget(QLabel("Chọn ECU đưa vào JIG, xử lý net nối ngoài"))
        body = QHBoxLayout()
        left = QGroupBox("ECU TRONG HỆ THỐNG")
        left_layout = QVBoxLayout(left)
        self._ecu_list = QListWidget()
        for node in self._project.nodes.values():
            if node.kind == "ECU":
                item = QListWidgetItem(node.name)
                item.setData(Qt.ItemDataRole.UserRole, node.id)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked)
                self._ecu_list.addItem(item)
        left_layout.addWidget(self._ecu_list)
        body.addWidget(left, 1)
        right = QGroupBox("NẾU CÓ NỐI NGOÀI PHẠM VI ĐÃ CHỌN, CHỌN CÁCH XỬ LÝ")
        right_layout = QVBoxLayout(right)
        self._net_table = QTableWidget(0, 4)
        self._net_table.setHorizontalHeaderLabels(["Net", "Từ", "Tới", "Xử lý nối ngoài"])
        right_layout.addWidget(self._net_table)
        power = QLabel(
            "Nguồn cần cấp: KL30 (qua fuse), KL15, ACC, KL31/GND.\nGhi rõ tải giả/điện áp."
        )
        power.setWordWrap(True)
        right_layout.addWidget(power)
        self._warning = QLabel("")
        self._warning.setWordWrap(True)
        self._warning.setStyleSheet("background: #fff8e1; border: 1px solid #f9a825; padding: 6px;")
        right_layout.addWidget(self._warning)
        body.addWidget(right, 2)
        root.addLayout(body)
        self._count_label = QLabel("Đã chọn 0 ECU")
        root.addWidget(self._count_label)
        buttons = QDialogButtonBox()
        back_button = buttons.addButton("Quay lại", QDialogButtonBox.ButtonRole.RejectRole)
        create_button = buttons.addButton("Tạo layout JIG", QDialogButtonBox.ButtonRole.AcceptRole)
        if back_button is not None:
            back_button.clicked.connect(self.reject)
        if create_button is not None:
            create_button.clicked.connect(self.accept)
        root.addWidget(buttons)
        self._ecu_list.itemChanged.connect(self._on_selection_changed)
        self._on_selection_changed()

    def selected_ecu_ids(self) -> list[str]:
        """Return the ids of the checked ECUs."""
        ids: list[str] = []
        for index in range(self._ecu_list.count()):
            item = self._ecu_list.item(index)
            if item is not None and item.checkState() == Qt.CheckState.Checked:
                ids.append(str(item.data(Qt.ItemDataRole.UserRole)))
        return ids

    def net_handling(self) -> list[str]:
        """Return the chosen handling for each external-net row."""
        choices: list[str] = []
        for row in range(self._net_table.rowCount()):
            widget = self._net_table.cellWidget(row, 3)
            if isinstance(widget, QComboBox):
                choices.append(widget.currentText())
            else:
                choices.append(HANDLING_OPTIONS[0])
        return choices

    def _on_selection_changed(self) -> None:
        """Refresh the external-net table, warning and counter."""
        ecu_ids = self.selected_ecu_ids()
        self._count_label.setText(f"Đã chọn {len(ecu_ids)} ECU")
        rows = external_nets(self._project, ecu_ids)
        self._net_table.setRowCount(len(rows))
        for index, (net_label, from_label, to_label) in enumerate(rows):
            self._net_table.setItem(index, 0, QTableWidgetItem(net_label))
            self._net_table.setItem(index, 1, QTableWidgetItem(from_label))
            self._net_table.setItem(index, 2, QTableWidgetItem(to_label))
            combo = QComboBox()
            combo.addItems(HANDLING_OPTIONS)
            self._net_table.setCellWidget(index, 3, combo)
        warnings = duplicate_pin_warnings(self._project, ecu_ids)
        if warnings:
            self._warning.setText(
                "Lưu ý: " + " ".join(warnings) + " Tool vẫn tạo layout nhưng đánh dấu để bạn rà."
            )
        else:
            self._warning.setText("Không có pin gán trùng trong phạm vi đã chọn.")
