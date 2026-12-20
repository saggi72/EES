"""UI-1 Files window — "Quản lý dự án và tệp" (mockup Files.dc.html).

Left: project list + role filters. Right: file table (Tệp | Vai trò |
Định dạng | Bản | Trạng thái) and the evidence note.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.files import FileRegistry

NOTE = (
    "Mỗi lần nhập hoặc xuất tạo một bản ghi có thời điểm, nguồn và kết quả "
    "kiểm tra. Chưa có bản nào được ghi PASSED khi chưa có bằng chứng."
)


class FilesWindow(QMainWindow):
    """Project and file management view."""

    def __init__(self, registry: FileRegistry, project_names: list[str] | None = None) -> None:
        super().__init__()
        self._registry = registry
        self.setWindowTitle("Quản lý dự án và tệp")
        self.resize(980, 560)
        central = QWidget()
        root = QVBoxLayout(central)
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Quản lý dự án và tệp")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        title_box.addWidget(title)
        subtitle = QLabel(f"{registry.project_name} - dữ liệu minh hoạ")
        subtitle.setStyleSheet("color: #666;")
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch(1)
        import_button = QPushButton("Nhập tệp")
        import_button.clicked.connect(self._import_file)
        header.addWidget(import_button)
        export_button = QPushButton("Xuất tất cả")
        export_button.setStyleSheet("background: #263238; color: white;")
        header.addWidget(export_button)
        root.addLayout(header)
        body = QHBoxLayout()
        left = QVBoxLayout()
        projects_group = QGroupBox("DỰ ÁN ĐÂY")
        projects_layout = QVBoxLayout(projects_group)
        self._project_list = QListWidget()
        names = project_names or [registry.project_name, "Jig_SGC_MHU", "Harness_Demo"]
        for index, name in enumerate(names):
            item = QListWidgetItem(name)
            if index == 0:
                item.setSelected(True)
            self._project_list.addItem(item)
        projects_layout.addWidget(self._project_list)
        left.addWidget(projects_group)
        filter_group = QGroupBox("LỌC")
        filter_layout = QVBoxLayout(filter_group)
        self._filter_import = QCheckBox("Dữ liệu nhập")
        self._filter_import.setChecked(True)
        self._filter_export = QCheckBox("Dữ liệu xuất")
        self._filter_export.setChecked(True)
        self._filter_schematic = QCheckBox("Sơ đồ")
        self._filter_schematic.setChecked(True)
        for box in (self._filter_import, self._filter_export, self._filter_schematic):
            box.toggled.connect(self._refresh_table)
            filter_layout.addWidget(box)
        left.addWidget(filter_group)
        left.addStretch(1)
        body.addLayout(left, 1)
        right = QVBoxLayout()
        self._table = QTableWidget(0, 5)
        self._table.setHorizontalHeaderLabels(["Tệp", "Vai trò", "Định dạng", "Bản", "Trạng thái"])
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        right.addWidget(self._table)
        note = QLabel(NOTE)
        note.setWordWrap(True)
        note.setStyleSheet("background: #f5f5f5; border: 1px solid #ddd; padding: 6px;")
        right.addWidget(note)
        body.addLayout(right, 3)
        root.addLayout(body)
        self.setCentralWidget(central)
        self._refresh_table()

    @property
    def table(self) -> QTableWidget:
        """Return the file table (tests)."""
        return self._table

    def _refresh_table(self) -> None:
        records = self._registry.filtered(
            include_import=self._filter_import.isChecked(),
            include_export=self._filter_export.isChecked(),
            include_schematic=self._filter_schematic.isChecked(),
        )
        self._table.setRowCount(len(records))
        for row, record in enumerate(records):
            self._table.setItem(row, 0, QTableWidgetItem(record.name))
            self._table.setItem(row, 1, QTableWidgetItem(record.role))
            self._table.setItem(row, 2, QTableWidgetItem(record.file_format))
            self._table.setItem(row, 3, QTableWidgetItem(record.revision))
            self._table.setItem(row, 4, QTableWidgetItem(record.status))

    def _import_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Nhập tệp")
        if path:
            from pathlib import Path

            name = Path(path).name
            suffix = Path(path).suffix.lstrip(".").upper() or "FILE"
            self._registry.add(name, "Nhập", suffix, source=path)
            self._refresh_table()
