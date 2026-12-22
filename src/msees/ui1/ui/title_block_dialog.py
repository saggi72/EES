"""Title-block editor dialog (P3): edit the sheet name and title-block fields."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.book import Sheet


class TitleBlockDialog(QDialog):
    """Edit the sheet name and the title-block fields of one sheet."""

    def __init__(self, sheet: Sheet, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Thông tin khung tên")
        self._sheet = sheet
        self.sheet_name = QLineEdit(sheet.name)
        self.title = QLineEdit(sheet.title_block.title)
        self.drawing_no = QLineEdit(sheet.title_block.drawing_no)
        self.revision = QLineEdit(sheet.title_block.revision)
        self.author = QLineEdit(sheet.title_block.author)
        self.date = QLineEdit(sheet.title_block.date)
        form = QFormLayout()
        form.addRow("Tên sheet:", self.sheet_name)
        form.addRow("Tên bản vẽ:", self.title)
        form.addRow("Số bản vẽ:", self.drawing_no)
        form.addRow("Phiên bản:", self.revision)
        form.addRow("Người vẽ:", self.author)
        form.addRow("Ngày:", self.date)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def apply(self) -> None:
        """Write the edited values back into the sheet."""
        name = self.sheet_name.text().strip()
        if name:
            self._sheet.name = name
        self._sheet.title_block.title = self.title.text().strip()
        self._sheet.title_block.drawing_no = self.drawing_no.text().strip()
        self._sheet.title_block.revision = self.revision.text().strip()
        self._sheet.title_block.author = self.author.text().strip()
        self._sheet.title_block.date = self.date.text().strip()
