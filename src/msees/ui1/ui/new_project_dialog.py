"""UI-1 New Project dialog — "Tạo dự án mới" (mockup NewProject).

Left: project type (Harness / Tủ điện / JIG test harness) + project name.
Right: data source (open existing / Excel-CSV / DXF), ECU preview table,
sample-data note and layout mode. OK returns the chosen settings.
"""

from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QRadioButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

PROJECT_TYPES = (
    ("Harness (Automotive)", "Thiết kế hệ dây, sơ đồ, JIG"),
    ("Tủ điện (Industrial)", "Thiết kế tủ, sơ đồ, DIN, GND"),
    ("JIG test harness", "Chọn ECU, cấp nguồn, layout JIG"),
)

DATA_SOURCES = (
    ("Mở project hiện có", "Mở file .msees"),
    ("Nhập từ Excel / CSV", "pin define"),
    ("Nhập từ file DXF", "topology"),
)

SAMPLE_ECU_ROWS = (
    ("SOC", "Connector 1", "7", "Battery B+", "Nguồn", "TBD", "1A"),
    ("BMS", "COM", "25", "KL15 Input", "Nguồn", "TBD", "5A"),
    ("MHU", "MAIN", "19", "ECU_CANH", "CAN", "TBD", "—"),
)


@dataclass
class NewProjectSettings:
    """Settings collected by the New Project dialog."""

    project_type: str
    project_name: str
    data_source: str
    layout_mode: str


class NewProjectDialog(QDialog):
    """Create a new project: type, name, data source, layout mode."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Tạo dự án mới")
        self.resize(900, 560)
        root = QVBoxLayout(self)
        title = QLabel("Tạo dự án mới")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        root.addWidget(title)
        root.addWidget(QLabel("Đặt tên, chọn loại và nguồn dữ liệu"))
        body = QHBoxLayout()
        left = QGroupBox("LOẠI DỰ ÁN")
        left_layout = QVBoxLayout(left)
        self._type_group = QButtonGroup(self)
        for index, (label, description) in enumerate(PROJECT_TYPES):
            radio = QRadioButton(label)
            radio.setChecked(index == 2)  # JIG test harness default (mockup)
            self._type_group.addButton(radio, index)
            left_layout.addWidget(radio)
            hint = QLabel(description)
            hint.setStyleSheet("color: #666; margin-left: 20px;")
            left_layout.addWidget(hint)
        left_layout.addSpacing(12)
        left_layout.addWidget(QLabel("Tên dự án"))
        self._name_edit = QLineEdit("JIG_SGC_MHU")
        left_layout.addWidget(self._name_edit)
        left_layout.addStretch(1)
        body.addWidget(left, 1)
        right = QGroupBox("NGUỒN DỮ LIỆU")
        right_layout = QVBoxLayout(right)
        self._source_group = QButtonGroup(self)
        for index, (label, description) in enumerate(DATA_SOURCES):
            radio = QRadioButton(label)
            radio.setChecked(index == 0)  # open existing default (mockup)
            self._source_group.addButton(radio, index)
            right_layout.addWidget(radio)
            hint = QLabel(description)
            hint.setStyleSheet("color: #666; margin-left: 20px;")
            right_layout.addWidget(hint)
        right_layout.addWidget(QLabel("TBD — chọn tại thời điểm chạy"))
        table = QTableWidget(len(SAMPLE_ECU_ROWS), 7)
        table.setHorizontalHeaderLabels(
            ["ECU", "Connector", "Pin", "Tín hiệu", "Loại", "Dây", "Fuse"]
        )
        for row_index, row in enumerate(SAMPLE_ECU_ROWS):
            for column_index, value in enumerate(row):
                table.setItem(row_index, column_index, QTableWidgetItem(value))
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        right_layout.addWidget(table)
        note = QLabel("Nếu chọn dữ liệu mẫu, dữ liệu chỉ dùng thử (TBD). Không lưu dữ liệu thật.")
        note.setWordWrap(True)
        note.setStyleSheet("background: #e8f5e9; border: 1px solid #2e7d32; padding: 6px;")
        right_layout.addWidget(note)
        right_layout.addWidget(QLabel("LAYOUT"))
        layout_row = QHBoxLayout()
        self._auto_layout = QRadioButton("Tự động")
        self._auto_layout.setChecked(True)
        self._manual_layout = QRadioButton("Thủ công")
        layout_row.addWidget(self._auto_layout)
        layout_row.addWidget(self._manual_layout)
        layout_row.addStretch(1)
        right_layout.addLayout(layout_row)
        body.addWidget(right, 2)
        root.addLayout(body)
        buttons = QDialogButtonBox()
        cancel_button = buttons.addButton("Hủy", QDialogButtonBox.ButtonRole.RejectRole)
        next_button = buttons.addButton(
            "Tiếp theo: Chọn ECU", QDialogButtonBox.ButtonRole.AcceptRole
        )
        if cancel_button is not None:
            cancel_button.clicked.connect(self.reject)
        if next_button is not None:
            next_button.clicked.connect(self.accept)
        root.addWidget(buttons)

    def settings(self) -> NewProjectSettings:
        """Return the collected settings."""
        type_index = self._type_group.checkedId()
        source_index = self._source_group.checkedId()
        return NewProjectSettings(
            project_type=PROJECT_TYPES[type_index][0],
            project_name=self._name_edit.text().strip() or "Project_Moi",
            data_source=DATA_SOURCES[source_index][0],
            layout_mode="Tự động" if self._auto_layout.isChecked() else "Thủ công",
        )
