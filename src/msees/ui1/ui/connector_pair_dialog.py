"""UI-1 connector pair dialog (F-B) — mate two connector halves pin-to-pin.

The user picks the two connector halves; rows are generated for every pin of
half A with a combo of half B pins. Rows whose pin codes match are checked by
default. Accepting returns the checked pin links.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.model import Node, Project


class ConnectorPairDialog(QDialog):
    """Pick two connectors and the pin links between them."""

    def __init__(self, project: Project, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._project = project
        self.setWindowTitle("Nối cặp connector")
        self.resize(560, 480)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("Chọn hai nửa connector và cặp pin nối với nhau."))
        grid = QGridLayout()
        grid.addWidget(QLabel("Nửa A"), 0, 0)
        self._combo_a = QComboBox()
        grid.addWidget(self._combo_a, 0, 1)
        grid.addWidget(QLabel("Nửa B"), 1, 0)
        self._combo_b = QComboBox()
        grid.addWidget(self._combo_b, 1, 1)
        root.addLayout(grid)
        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["Pin A", "Pin B", "Nối"])
        root.addWidget(self._table)
        self._warning = QLabel("")
        self._warning.setStyleSheet("color: #c62828;")
        root.addWidget(self._warning)
        buttons = QDialogButtonBox()
        cancel_button = buttons.addButton("Hủy", QDialogButtonBox.ButtonRole.RejectRole)
        create_button = buttons.addButton("Tạo cặp", QDialogButtonBox.ButtonRole.AcceptRole)
        if cancel_button is not None:
            cancel_button.clicked.connect(self.reject)
        if create_button is not None:
            create_button.clicked.connect(self._on_accept)
        root.addWidget(buttons)
        for node in project.nodes.values():
            if node.kind == "CONNECTOR":
                self._combo_a.addItem(node.name, node.id)
                self._combo_b.addItem(node.name, node.id)
        if self._combo_b.count() > 1:
            self._combo_b.setCurrentIndex(1)
        self._combo_a.currentIndexChanged.connect(self._rebuild_rows)
        self._combo_b.currentIndexChanged.connect(self._rebuild_rows)
        self._rebuild_rows()

    def node_a_id(self) -> str:
        """Return the id of the selected half A."""
        return str(self._combo_a.currentData())

    def node_b_id(self) -> str:
        """Return the id of the selected half B."""
        return str(self._combo_b.currentData())

    def pair_name(self) -> str:
        """Return a default pair name like ``B01<->A02``."""
        return f"{self._combo_a.currentText()}<->{self._combo_b.currentText()}"

    def selected_links(self) -> list[tuple[str, str]]:
        """Return the checked ``(pin_a_id, pin_b_id)`` links."""
        links: list[tuple[str, str]] = []
        for row in range(self._table.rowCount()):
            checkbox = self._table.cellWidget(row, 2)
            combo = self._table.cellWidget(row, 1)
            if not isinstance(checkbox, QCheckBox) or not isinstance(combo, QComboBox):
                continue
            if checkbox.checkState() != Qt.CheckState.Checked:
                continue
            pin_b = combo.currentData()
            pin_a_item = self._table.item(row, 0)
            if pin_b is None or pin_a_item is None:
                continue
            links.append((str(pin_a_item.data(Qt.ItemDataRole.UserRole)), str(pin_b)))
        return links

    def _node(self, combo: QComboBox) -> Node | None:
        node_id = combo.currentData()
        if node_id is None:
            return None
        return self._project.nodes.get(str(node_id))

    def _rebuild_rows(self) -> None:
        """Rebuild the pin-link table for the selected halves."""
        node_a = self._node(self._combo_a)
        node_b = self._node(self._combo_b)
        self._table.setRowCount(0)
        self._warning.setText("")
        if node_a is None or node_b is None or node_a.id == node_b.id:
            if node_a is not None and node_b is not None:
                self._warning.setText("Hai nửa phải là hai connector khác nhau.")
            return
        self._table.setRowCount(len(node_a.pins))
        for row, pin_a in enumerate(node_a.pins):
            item = QTableWidgetItem(f"{pin_a.code} {pin_a.signal_name}".rstrip())
            item.setData(Qt.ItemDataRole.UserRole, pin_a.id)
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._table.setItem(row, 0, item)
            combo = QComboBox()
            for pin_b in node_b.pins:
                combo.addItem(f"{pin_b.code} {pin_b.signal_name}".rstrip(), pin_b.id)
            match_index = next(
                (index for index, pin_b in enumerate(node_b.pins) if pin_b.code == pin_a.code),
                -1,
            )
            combo.setCurrentIndex(match_index)
            self._table.setCellWidget(row, 1, combo)
            checkbox = QCheckBox()
            checkbox.setCheckState(
                Qt.CheckState.Checked if match_index >= 0 else Qt.CheckState.Unchecked
            )
            self._table.setCellWidget(row, 2, checkbox)

    def _on_accept(self) -> None:
        """Validate duplicate B pins before accepting."""
        links = self.selected_links()
        if not links:
            self._warning.setText("Chọn ít nhất một cặp pin.")
            return
        used_b: set[str] = set()
        for _pin_a, pin_b in links:
            if pin_b in used_b:
                self._warning.setText("Một pin của nửa B không thể nối hai lần.")
                return
            used_b.add(pin_b)
        self.accept()
