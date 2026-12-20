"""UI-1 JIG layout window — "JIG layout" (mockup jig.dc.html).

Renders the derived JIG project on a canvas with a header (project name,
date, validation status), toolbar (Tạo layout | Chọn ECU | Kiểm tra lại |
Xuất JIG), legend (Nguồn | Tín hiệu | CAN | LIN | Tải giả) and the two
explanatory notes from the mockup.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.jig import JigResult
from msees.ui1.domain.model import Project
from msees.ui1.domain.validation import validate_project
from msees.ui1.io.dxf_io import export_dxf
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.ui.canvas import CanvasView
from msees.ui1.ui.items import NodeItem, WireItem

LEGEND_ITEMS = (
    ("Nguồn", "#c62828"),
    ("Tín hiệu", "#1565c0"),
    ("CAN", "#2e7d32"),
    ("LIN", "#6a1b9a"),
    ("Tải giả", "#ef6c00"),
)

NOTE_1 = (
    "Các net nối ngoài được thay bằng breakout hoặc tải giả. "
    "Không có kết nối thật ra ECU không chọn."
)
NOTE_2 = (
    "Nguồn: KL30, KL15, ACC, KL31/GND. Tải giả: PT_CAN, LIN, FAN, ECU_CAN_H. "
    "Không có kết nối thật ra ECU không chọn."
)


class JigWindow(QMainWindow):
    """JIG layout view for a derived JIG project."""

    def __init__(
        self,
        project_name: str,
        result: JigResult,
        on_reselect: object = None,
    ) -> None:
        super().__init__()
        self._project_name = project_name
        self._result = result
        self._on_reselect = on_reselect
        self._project: Project = result.project
        self._layout: LayoutModel = result.layout
        self.setWindowTitle(f"MS EES — JIG layout ({project_name})")
        self.resize(1100, 750)
        self._canvas = CanvasView(self)  # type: ignore[arg-type]
        self._node_items: dict[str, NodeItem] = {}
        self._wire_items: dict[str, WireItem] = {}
        self._build_toolbar()
        central = QWidget()
        layout = QVBoxLayout(central)
        header = QHBoxLayout()
        self._header_label = QLabel(self._header_text())
        self._header_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        header.addWidget(self._header_label)
        header.addStretch(1)
        layout.addLayout(header)
        layout.addWidget(self._canvas, 1)
        layout.addLayout(self._legend_row())
        note_1 = QLabel(NOTE_1)
        note_1.setWordWrap(True)
        note_1.setStyleSheet("background: #fff8e1; border: 1px solid #f9a825; padding: 4px;")
        layout.addWidget(note_1)
        note_2 = QLabel(NOTE_2)
        note_2.setWordWrap(True)
        note_2.setStyleSheet("color: #555;")
        layout.addWidget(note_2)
        self.setCentralWidget(central)
        self._render()

    @property
    def canvas(self) -> CanvasView:
        """Return the JIG canvas (tests)."""
        return self._canvas

    def _header_text(self) -> str:
        issues = validate_project(self._project)
        errors = sum(1 for issue in issues if issue.severity == "ERROR")
        warnings = sum(1 for issue in issues if issue.severity == "WARNING")
        today = date.today().isoformat()
        return (
            f"{self._project_name}  |  {today}  |  Đã kiểm tra: {errors} lỗi, {warnings} cảnh báo"
        )

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("JIG")
        self.addToolBar(toolbar)
        rebuild_action = QAction("Tạo layout", self)
        rebuild_action.triggered.connect(self._render)
        toolbar.addAction(rebuild_action)
        reselect_action = QAction("Chọn ECU", self)
        reselect_action.triggered.connect(self._reselect)
        toolbar.addAction(reselect_action)
        recheck_action = QAction("Kiểm tra lại", self)
        recheck_action.triggered.connect(self._recheck)
        toolbar.addAction(recheck_action)
        export_action = QAction("Xuất JIG", self)
        export_action.triggered.connect(self._export_dialog)
        toolbar.addAction(export_action)

    def _legend_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addWidget(QLabel("Chú thích:"))
        for label, color in LEGEND_ITEMS:
            chip = QLabel(f"  {label}  ")
            chip.setStyleSheet(f"background: {color}; color: white; border-radius: 3px;")
            row.addWidget(chip)
        row.addStretch(1)
        return row

    def _render(self) -> None:
        """Render the JIG project on the canvas."""
        scene = self._canvas.scene()
        if scene is None:
            return
        scene.clear()
        self._node_items.clear()
        self._wire_items.clear()
        for node in self._project.nodes.values():
            item = NodeItem(node)
            x, y = self._layout.get(node.id)
            item.setPos(x, y)
            scene.addItem(item)
            self._node_items[node.id] = item
        for wire in self._project.wires.values():
            wire_item = WireItem(wire.id)
            scene.addItem(wire_item)
            self._wire_items[wire.id] = wire_item
        self._refresh_wires()
        self._canvas.fit()
        self._header_label.setText(self._header_text())

    def _pin_pos(self, node_id: str, pin_id: str) -> tuple[float, float] | None:
        item = self._node_items.get(node_id)
        if item is None:
            return None
        for pin_item in item.pins:
            if pin_item.pin_id == pin_id:
                pos = pin_item.scenePos()
                return pos.x(), pos.y()
        return None

    def _refresh_wires(self) -> None:
        from msees.ui1.domain.label import format_wire_label
        from msees.ui1.scene.routes import route_points

        for wire in self._project.wires.values():
            item = self._wire_items.get(wire.id)
            if item is None:
                continue
            start = self._pin_pos(wire.endpoint_a.node_id, wire.endpoint_a.pin_id)
            end = self._pin_pos(wire.endpoint_b.node_id, wire.endpoint_b.pin_id)
            if start is None or end is None:
                continue
            item.set_route(route_points(start, end), format_wire_label(wire))
            item.set_color(wire.color)

    def _reselect(self) -> None:
        if callable(self._on_reselect):
            self._on_reselect()

    def _recheck(self) -> None:
        self._header_label.setText(self._header_text())

    def _export_dialog(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Xuất JIG", "", "DXF (*.dxf)")
        if path:
            export_dxf(self._project, self._layout, {}, Path(path))
