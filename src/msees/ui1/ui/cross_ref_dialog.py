"""UI-1 CROSS_REF dialog (F-F) — point a reference at a node on another sheet."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.book import ProjectBook


class CrossRefDialog(QDialog):
    """Choose the target sheet and node of a CROSS_REF."""

    def __init__(
        self, book: ProjectBook, current_sheet_id: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Tham chiếu CROSS_REF")
        self.resize(420, 160)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("Sheet đích"))
        self._sheet_combo = QComboBox()
        for sheet in book.sheets:
            if sheet.id != current_sheet_id:
                self._sheet_combo.addItem(sheet.name, sheet.id)
        root.addWidget(self._sheet_combo)
        root.addWidget(QLabel("Nút đích"))
        self._node_combo = QComboBox()
        root.addWidget(self._node_combo)
        buttons = QDialogButtonBox()
        cancel_button = buttons.addButton("Hủy", QDialogButtonBox.ButtonRole.RejectRole)
        ok_button = buttons.addButton("Đặt", QDialogButtonBox.ButtonRole.AcceptRole)
        if cancel_button is not None:
            cancel_button.clicked.connect(self.reject)
        if ok_button is not None:
            ok_button.clicked.connect(self.accept)
        root.addWidget(buttons)
        self._book = book
        self._sheet_combo.currentIndexChanged.connect(self._refresh_nodes)
        self._refresh_nodes()

    def _refresh_nodes(self) -> None:
        """Fill the node combo from the selected sheet."""
        self._node_combo.clear()
        sheet_id = self._sheet_combo.currentData()
        if sheet_id is None:
            return
        try:
            sheet = self._book.sheet(str(sheet_id))
        except KeyError:
            return
        for node in sheet.project.nodes.values():
            self._node_combo.addItem(f"{node.kind} {node.name}", node.id)

    def selection(self) -> tuple[str, str]:
        """Return (sheet_id, node_id) of the chosen target."""
        sheet_id = self._sheet_combo.currentData()
        node_id = self._node_combo.currentData()
        return (
            str(sheet_id) if sheet_id is not None else "",
            str(node_id) if node_id is not None else "",
        )
