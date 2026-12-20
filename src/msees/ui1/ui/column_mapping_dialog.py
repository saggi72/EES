"""UI-1 column mapping dialog (F-C) — map Excel/CSV columns before import.

Shows one group per sheet (Pins/Wires for XLSX, Wires for CSV), auto-detects
the column names, lets the user change every mapping, previews the first 10
rows and lists error rows (missing pin, duplicate) before importing.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.model import Project
from msees.ui1.io.column_mapping import (
    PIN_FIELDS,
    WIRE_FIELDS,
    ImportResult,
    Table,
    detect_mapping,
    import_mapped,
    preview_rows,
    read_csv_table,
    read_xlsx_sheets,
)

NO_COLUMN = "(không dùng)"


class _SheetMapping(QWidget):
    """Mapping combos + preview table for one sheet."""

    def __init__(self, title: str, table: Table, fields: dict[str, str]) -> None:
        super().__init__()
        self._table = table
        self._fields = fields
        layout = QVBoxLayout(self)
        group = QGroupBox(title)
        group_layout = QVBoxLayout(group)
        self._combos: dict[str, QComboBox] = {}
        detected = detect_mapping(table[0], fields)
        for key, label in fields.items():
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            combo = QComboBox()
            combo.addItem(NO_COLUMN, None)
            for index, header in enumerate(table[0]):
                combo.addItem(header or f"Cột {index + 1}", index)
            detected_index = detected.get(key)
            combo.setCurrentIndex(0 if detected_index is None else detected_index + 1)
            combo.currentIndexChanged.connect(self._refresh_preview)
            row.addWidget(combo)
            group_layout.addLayout(row)
            self._combos[key] = combo
        self._preview = QTableWidget(0, 0)
        group_layout.addWidget(self._preview)
        layout.addWidget(group)
        self._refresh_preview()

    def mapping(self) -> dict[str, int | None]:
        """Return the current ``field -> column index`` mapping."""
        return {key: combo.currentData() for key, combo in self._combos.items()}

    def table(self) -> Table:
        """Return the sheet table."""
        return self._table

    def _refresh_preview(self) -> None:
        """Show the first 10 rows using the mapped columns."""
        mapping = self.mapping()
        used = [
            (key, label, index)
            for key, label in self._fields.items()
            if (index := mapping[key]) is not None
        ]
        self._preview.setColumnCount(len(used))
        self._preview.setHorizontalHeaderLabels([label for _key, label, _index in used])
        rows = preview_rows(self._table[1])
        self._preview.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column, (_key, _label, index) in enumerate(used):
                value = row[index] if index < len(row) else ""
                self._preview.setItem(row_index, column, QTableWidgetItem(value))


class ColumnMappingDialog(QDialog):
    """Map columns of an Excel/CSV file and validate rows before import."""

    def __init__(
        self, path: Path, parent: QWidget | None = None, base_project: Project | None = None
    ) -> None:
        super().__init__(parent)
        self._path = path
        self._base_project = base_project
        self.setWindowTitle(f"Ánh xạ cột — {path.name}")
        self.resize(720, 640)
        root = QVBoxLayout(self)
        root.addWidget(QLabel("Nhận diện tên cột tự động; chỉnh lại nếu cần rồi bấm Kiểm tra."))
        self._pin_sheet: _SheetMapping | None = None
        self._wire_sheet: _SheetMapping | None = None
        if path.suffix.lower() == ".csv":
            self._wire_sheet = _SheetMapping("Wires (CSV)", read_csv_table(path), WIRE_FIELDS)
            root.addWidget(self._wire_sheet)
        else:
            sheets = read_xlsx_sheets(path)
            pin_table = sheets.get("Pins")
            wire_table = sheets.get("Wires")
            if pin_table is None and wire_table is None:
                first = next(iter(sheets.values()), ([], []))
                pin_table = first
            if pin_table is not None:
                self._pin_sheet = _SheetMapping("Pins", pin_table, PIN_FIELDS)
                root.addWidget(self._pin_sheet)
            if wire_table is not None:
                self._wire_sheet = _SheetMapping("Wires", wire_table, WIRE_FIELDS)
                root.addWidget(self._wire_sheet)
        self._issues = QLabel("")
        self._issues.setWordWrap(True)
        self._issues.setStyleSheet("background: #fff8e1; border: 1px solid #f9a825; padding: 6px;")
        root.addWidget(self._issues)
        buttons = QDialogButtonBox()
        cancel_button = buttons.addButton("Hủy", QDialogButtonBox.ButtonRole.RejectRole)
        check_button = buttons.addButton("Kiểm tra", QDialogButtonBox.ButtonRole.ActionRole)
        import_button = buttons.addButton("Nhập", QDialogButtonBox.ButtonRole.AcceptRole)
        if cancel_button is not None:
            cancel_button.clicked.connect(self.reject)
        if check_button is not None:
            check_button.clicked.connect(self.check)
        if import_button is not None:
            import_button.clicked.connect(self._on_import)
        root.addWidget(buttons)
        self._result: ImportResult | None = None

    def check(self) -> ImportResult:
        """Validate the mapped rows and show the issue list."""
        self._result = import_mapped(
            self._pin_sheet.table() if self._pin_sheet is not None else None,
            self._wire_sheet.table() if self._wire_sheet is not None else None,
            self._pin_sheet.mapping() if self._pin_sheet is not None else {},
            self._wire_sheet.mapping() if self._wire_sheet is not None else {},
            base_project=self._base_project,
        )
        issues = self._result.issues
        if issues:
            lines = [f"{issue.sheet} dòng {issue.row}: {issue.message}" for issue in issues[:8]]
            more = "" if len(issues) <= 8 else f" … (+{len(issues) - 8} lỗi)"
            self._issues.setText("Dòng lỗi:\n" + "\n".join(lines) + more)
        else:
            self._issues.setText(
                f"Không có lỗi: {self._result.imported_pins} pin, "
                f"{self._result.imported_wires} dây sẽ được nhập."
            )
        return self._result

    def import_result(self) -> ImportResult | None:
        """Return the validated import result (None before check/import)."""
        return self._result

    def _on_import(self) -> None:
        """Validate and accept only when no error rows remain."""
        result = self.check()
        if result.issues:
            return
        self.accept()
