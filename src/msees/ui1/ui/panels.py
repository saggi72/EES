"""UI-1 panels (F4/F5) — palette, properties inspector, pin and wire tables."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from PyQt6.QtCore import QMimeData, QSize, Qt
from PyQt6.QtGui import QDrag
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDoubleSpinBox,
    QFormLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from msees.ui1.constants import NODE_MIME
from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import NODE_KINDS, Wire
from msees.ui1.ui.icons import node_icon

if TYPE_CHECKING:
    from msees.ui1.ui.window import MainWindow


class PaletteWidget(QListWidget):
    """Drag source listing the ten node kinds with icons (F1)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setDragEnabled(True)
        self.setIconSize(QSize(18, 18))
        self._theme = "light"
        for kind in NODE_KINDS:
            item = QListWidgetItem(node_icon(kind), kind)
            item.setToolTip(f"Kéo {kind} vào canvas")
            item.setSizeHint(QSize(0, 26))
            self.addItem(item)

    def set_theme(self, theme: str) -> None:
        """Recolour the palette icons for the active theme."""
        self._theme = theme
        for row in range(self.count()):
            item = self.item(row)
            if item is not None:
                item.setIcon(node_icon(item.text(), theme))

    def startDrag(self, supported_actions: Qt.DropAction) -> None:
        """Start a drag carrying the node kind."""
        item = self.currentItem()
        if item is None:
            return
        mime = QMimeData()
        mime.setData(NODE_MIME, item.text().encode("utf-8"))
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec(Qt.DropAction.CopyAction)


class PropertiesPanel(QWidget):
    """Edit the selected object's attributes (F4)."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__()
        self._window = window
        self._wire_id: str | None = None
        self._node_id: str | None = None
        self._loading = False
        self.title = QLabel("Thuộc tính")
        self.title.setStyleSheet("font-weight: bold;")
        self.from_label = QLabel("—")
        self.to_label = QLabel("—")
        self.segment_ref = QLineEdit()
        self.cross_section = QLineEdit()
        self.color = QLineEdit()
        self.wire_type = QLineEdit()
        self.node_name = QLineEdit()
        self.bend = QDoubleSpinBox()
        self.bend.setRange(-5000.0, 5000.0)
        self.bend.setDecimals(1)
        self.bend.setSuffix(" mm")
        form = QFormLayout(self)
        form.addRow(self.title)
        form.addRow("Từ:", self.from_label)
        form.addRow("Tới:", self.to_label)
        form.addRow("Số đoạn:", self.segment_ref)
        form.addRow("Tiết diện:", self.cross_section)
        form.addRow("Màu:", self.color)
        form.addRow("Loại dây:", self.wire_type)
        form.addRow("Điểm uốn X:", self.bend)
        form.addRow("Tên nút:", self.node_name)
        self.segment_ref.editingFinished.connect(
            lambda: self._commit_wire("segment_ref", self.segment_ref.text())
        )
        self.cross_section.editingFinished.connect(
            lambda: self._commit_wire("cross_section", self.cross_section.text())
        )
        self.color.editingFinished.connect(lambda: self._commit_wire("color", self.color.text()))
        self.wire_type.editingFinished.connect(
            lambda: self._commit_wire("wire_type", self.wire_type.text())
        )
        self.node_name.editingFinished.connect(self._commit_node_name)
        self.bend.editingFinished.connect(self._commit_bend)
        self._set_wire_enabled(False)
        self._set_node_enabled(False)

    def _set_wire_enabled(self, enabled: bool) -> None:
        for widget in (self.segment_ref, self.cross_section, self.color, self.wire_type, self.bend):
            widget.setEnabled(enabled)

    def _set_node_enabled(self, enabled: bool) -> None:
        self.node_name.setEnabled(enabled)

    def show_wire(self, wire: Wire, from_text: str, to_text: str, bend: float | None) -> None:
        """Load a wire into the panel."""
        self._loading = True
        self._wire_id = wire.id
        self._node_id = None
        self.title.setText(f"Dây {format_wire_label(wire)}")
        self.from_label.setText(from_text)
        self.to_label.setText(to_text)
        self.segment_ref.setText(wire.segment_ref)
        self.cross_section.setText(wire.cross_section)
        self.color.setText(wire.color)
        self.wire_type.setText(wire.wire_type)
        if bend is not None:
            self.bend.setValue(bend)
        else:
            self.bend.setValue(0.0)
        self._set_wire_enabled(True)
        self._set_node_enabled(False)
        self._loading = False

    def show_node(self, node_id: str, name: str) -> None:
        """Load a node into the panel."""
        self._loading = True
        self._wire_id = None
        self._node_id = node_id
        self.title.setText(f"Nút {name}")
        self.from_label.setText("—")
        self.to_label.setText("—")
        self.node_name.setText(name)
        self._set_wire_enabled(False)
        self._set_node_enabled(True)
        self._loading = False

    def clear(self) -> None:
        """Show an empty panel."""
        self._loading = True
        self._wire_id = None
        self._node_id = None
        self.title.setText("Thuộc tính")
        self.from_label.setText("—")
        self.to_label.setText("—")
        self._set_wire_enabled(False)
        self._set_node_enabled(False)
        self._loading = False

    def _commit_wire(self, field: str, value: str) -> None:
        if self._loading or self._wire_id is None:
            return
        self._window.edit_wire_field(self._wire_id, field, value)

    def _commit_node_name(self) -> None:
        if self._loading or self._node_id is None:
            return
        self._window.edit_node_name(self._node_id, self.node_name.text())

    def _commit_bend(self) -> None:
        if self._loading or self._wire_id is None:
            return
        self._window.edit_wire_bend(self._wire_id, self.bend.value())


class PinTable(QTableWidget):
    """Pin table (F5): one row per pin, selection synced with the canvas."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(0, 7, window)
        self._window = window
        self.setHorizontalHeaderLabels(
            ["Connector", "Pin", "Tín hiệu", "Dây", "Màu", "Loại dây", "Dài (mm)"]
        )
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cellClicked.connect(self._on_cell_clicked)

    def _on_cell_clicked(self, row: int, column: int) -> None:
        item = self.item(row, 0)
        if item is None:
            return
        node_id = item.data(Qt.ItemDataRole.UserRole)
        if node_id:
            self._window.select_node_on_canvas(str(node_id))


class WireTable(QTableWidget):
    """Wire table (F5): one row per wire, selection synced with the canvas."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(0, 4, window)
        self._window = window
        self.setHorizontalHeaderLabels(["Nhãn", "Từ", "Tới", "Dài (mm)"])
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cellClicked.connect(self._on_cell_clicked)

    def _on_cell_clicked(self, row: int, column: int) -> None:
        item = self.item(row, 0)
        if item is None:
            return
        wire_id = item.data(Qt.ItemDataRole.UserRole)
        if wire_id:
            self._window.select_wire_on_canvas(str(wire_id))


def fill_pin_table(
    table: PinTable, rows: list[tuple[str, str, str, str, str, str, str, str]]
) -> None:
    """Fill the pin table with (node_id, name, code, signal, wire, colour, type, length)."""
    table.setUpdatesEnabled(False)
    table.blockSignals(True)
    try:
        table.setRowCount(len(rows))
        for index, row in enumerate(rows):
            node_id, node_name, pin_code, signal, wire_label, colour, wire_type, length = row
            first = QTableWidgetItem(node_name)
            first.setData(Qt.ItemDataRole.UserRole, node_id)
            table.setItem(index, 0, first)
            table.setItem(index, 1, QTableWidgetItem(pin_code))
            table.setItem(index, 2, QTableWidgetItem(signal))
            table.setItem(index, 3, QTableWidgetItem(wire_label))
            table.setItem(index, 4, QTableWidgetItem(colour))
            table.setItem(index, 5, QTableWidgetItem(wire_type))
            table.setItem(index, 6, QTableWidgetItem(length))
    finally:
        table.blockSignals(False)
        table.setUpdatesEnabled(True)


def fill_wire_table(table: WireTable, rows: list[tuple[str, str, str, str, str]]) -> None:
    """Fill the wire table with (wire_id, label, from, to, length) rows."""
    table.setUpdatesEnabled(False)
    table.blockSignals(True)
    try:
        table.setRowCount(len(rows))
        for index, (wire_id, label, from_text, to_text, length) in enumerate(rows):
            first = QTableWidgetItem(label)
            first.setData(Qt.ItemDataRole.UserRole, wire_id)
            table.setItem(index, 0, first)
            table.setItem(index, 1, QTableWidgetItem(from_text))
            table.setItem(index, 2, QTableWidgetItem(to_text))
            table.setItem(index, 3, QTableWidgetItem(length))
    finally:
        table.blockSignals(False)
        table.setUpdatesEnabled(True)


def row_for_id(table: QTableWidget, object_id: str) -> int:
    """Return the row whose first cell carries *object_id* (-1 when absent)."""
    for row in range(table.rowCount()):
        item = table.item(row, 0)
        if item is not None and item.data(Qt.ItemDataRole.UserRole) == object_id:
            return row
    return -1


class LayersPanel(QTableWidget):
    """Layer manager: show/hide and lock each drawing layer (P3)."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(0, 3, window)
        self._window = window
        self.setHorizontalHeaderLabels(["Layer", "Hiện", "Khoá"])
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.horizontalHeader()
        if header is not None:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.itemChanged.connect(self._on_item_changed)
        self._loading = False

    def refresh(self, layers: list[Any]) -> None:
        """Fill the table from Layer objects (name, visible, locked)."""
        self._loading = True
        self.setRowCount(len(layers))
        for row, layer in enumerate(layers):
            name_item = QTableWidgetItem(layer.name)
            name_item.setData(Qt.ItemDataRole.UserRole, layer.name)
            self.setItem(row, 0, name_item)
            visible_item = QTableWidgetItem()
            visible_item.setFlags(
                Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled
            )
            visible_item.setCheckState(
                Qt.CheckState.Checked if layer.visible else Qt.CheckState.Unchecked
            )
            self.setItem(row, 1, visible_item)
            locked_item = QTableWidgetItem()
            locked_item.setFlags(
                Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled
            )
            locked_item.setCheckState(
                Qt.CheckState.Checked if layer.locked else Qt.CheckState.Unchecked
            )
            self.setItem(row, 2, locked_item)
        self._loading = False

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if self._loading:
            return
        name_item = self.item(item.row(), 0)
        if name_item is None:
            return
        layer_name = str(name_item.data(Qt.ItemDataRole.UserRole))
        if item.column() == 1:
            self._window.set_layer_visible(
                layer_name,
                item.checkState() == Qt.CheckState.Checked,
                refresh_panel=False,
            )
        elif item.column() == 2:
            self._window.set_layer_locked(
                layer_name,
                item.checkState() == Qt.CheckState.Checked,
                refresh_panel=False,
            )


class ProjectTree(QTreeWidget):
    """Project tree: sheets -> nodes, click selects the node on the canvas (P2)."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(window)
        self._window = window
        self.setHeaderHidden(True)
        self.setIconSize(QSize(16, 16))
        self.itemClicked.connect(self._on_item_clicked)

    def refresh(self, book: Any) -> None:
        """Rebuild the tree from the project book (sheets and their nodes)."""
        self.clear()
        for sheet in book.sheets:
            sheet_item = QTreeWidgetItem([sheet.name])
            sheet_item.setData(0, Qt.ItemDataRole.UserRole, ("sheet", sheet.id))
            self.addTopLevelItem(sheet_item)
            for node in sheet.project.nodes.values():
                node_item = QTreeWidgetItem([f"{node.kind} {node.name}"])
                node_item.setIcon(0, node_icon(node.kind, self._window.theme()))
                node_item.setData(0, Qt.ItemDataRole.UserRole, ("node", node.id))
                sheet_item.addChild(node_item)
            sheet_item.setExpanded(True)

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        kind, object_id = data
        if kind == "node":
            self._window.select_node_on_canvas(str(object_id))


def unused(_: Any) -> None:
    """Keep linters quiet about the Any import in older toolchains."""


class ValidationPanel(QTableWidget):
    """Validation results (professional data checks), click jumps to the object."""

    def __init__(self, window: MainWindow) -> None:
        super().__init__(0, 3, window)
        self._window = window
        self.setHorizontalHeaderLabels(["Mức", "Mã", "Mô tả"])
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cellClicked.connect(self._on_cell_clicked)

    def _on_cell_clicked(self, row: int, column: int) -> None:
        item = self.item(row, 0)
        if item is None:
            return
        node_id = item.data(Qt.ItemDataRole.UserRole)
        wire_id = item.data(Qt.ItemDataRole.UserRole + 1)
        if node_id:
            self._window.select_node_on_canvas(str(node_id))
        elif wire_id:
            self._window.select_wire_on_canvas(str(wire_id))


def fill_validation_panel(table: ValidationPanel, issues: list[Any]) -> None:
    """Fill the validation table from ValidationIssue objects."""
    table.setRowCount(len(issues))
    for index, issue in enumerate(issues):
        first = QTableWidgetItem(issue.severity)
        first.setData(Qt.ItemDataRole.UserRole, issue.node_id)
        first.setData(Qt.ItemDataRole.UserRole + 1, issue.wire_id)
        table.setItem(index, 0, first)
        table.setItem(index, 1, QTableWidgetItem(issue.code))
        table.setItem(index, 2, QTableWidgetItem(issue.message))
