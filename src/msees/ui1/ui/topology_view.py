"""UI-1 topology view (P3) — a second view of the same project data.

The topology tab shows the same nodes and wires as the schematic tab but as
a simplified graph: nodes are plain boxes with their branch count (degree),
wires are straight lines with their routed length in mm. No model change is
needed — the view reads ``Project`` + ``LayoutModel`` only.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView

from msees.ui1.scene.geometry import node_size
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.routes import route_points, wire_length

if TYPE_CHECKING:
    from msees.ui1.domain.model import Project

TOPOLOGY_BG = "#f3f6f8"
TOPOLOGY_NODE_FILL = "#ffffff"
TOPOLOGY_NODE_BORDER = "#546e7a"
TOPOLOGY_WIRE = "#455a64"
TOPOLOGY_TEXT = "#212121"
TOPOLOGY_LENGTH = "#1565c0"


class TopologyView(QGraphicsView):
    """Simplified graph view: boxes + straight wires + lengths + branch counts."""

    def __init__(self) -> None:
        super().__init__()
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor(TOPOLOGY_BG)))
        self._theme = "light"

    def set_theme(self, theme: str) -> None:
        """Switch the topology palette (light/dark)."""
        self._theme = theme
        if theme == "dark":
            self.setBackgroundBrush(QBrush(QColor("#263238")))
        else:
            self.setBackgroundBrush(QBrush(QColor(TOPOLOGY_BG)))
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()

    def refresh(self, project: Project, layout: LayoutModel) -> None:
        """Rebuild the graph from the project and its layout."""
        scene = self._scene
        scene.clear()
        dark = self._theme == "dark"
        text_colour = "#eceff1" if dark else TOPOLOGY_TEXT
        node_fill = "#37474f" if dark else TOPOLOGY_NODE_FILL
        border = "#90a4ae" if dark else TOPOLOGY_NODE_BORDER
        wire_colour = "#b0bec5" if dark else TOPOLOGY_WIRE
        length_colour = "#64b5f6" if dark else TOPOLOGY_LENGTH
        degree: dict[str, int] = {node_id: 0 for node_id in project.nodes}
        for wire in project.wires.values():
            degree[wire.endpoint_a.node_id] = degree.get(wire.endpoint_a.node_id, 0) + 1
            degree[wire.endpoint_b.node_id] = degree.get(wire.endpoint_b.node_id, 0) + 1
        centres: dict[str, tuple[float, float]] = {}
        for node in project.nodes.values():
            x, y = layout.get(node.id)
            width, height = node_size(node)
            centres[node.id] = (x + width / 2, y + height / 2)
            box = scene.addRect(
                QRectF(x, y, width, height),
                QPen(QColor(border), 0.6),
                QBrush(QColor(node_fill)),
            )
            if box is not None:
                box.setZValue(1)
            label = scene.addSimpleText(f"{node.name}\n{degree.get(node.id, 0)} nhánh")
            if label is not None:
                font = QFont("Segoe UI")
                font.setPixelSize(9)
                label.setFont(font)
                label.setBrush(QBrush(QColor(text_colour)))
                label.setPos(x + 4.0, y + 2.0)
                label.setZValue(2)
        for wire in project.wires.values():
            start = centres.get(wire.endpoint_a.node_id)
            end = centres.get(wire.endpoint_b.node_id)
            if start is None or end is None:
                continue
            line = scene.addLine(
                QLineF(QPointF(start[0], start[1]), QPointF(end[0], end[1])),
                QPen(QColor(wire_colour), 0.8),
            )
            if line is not None:
                line.setZValue(0)
            length = wire_length(route_points(start, end, None))
            length_label = scene.addSimpleText(f"{length:.0f} mm")
            if length_label is not None:
                font = QFont("Segoe UI")
                font.setPixelSize(8)
                length_label.setFont(font)
                length_label.setBrush(QBrush(QColor(length_colour)))
                mid_x = (start[0] + end[0]) / 2
                mid_y = (start[1] + end[1]) / 2
                length_label.setPos(mid_x + 2.0, mid_y - 10.0)
                length_label.setZValue(2)
        scene.setSceneRect(scene.itemsBoundingRect().adjusted(-40, -40, 40, 40))
        if self.isVisible():
            self.fit()

    def fit(self) -> None:
        """Fit the whole graph into the view."""
        rect = self._scene.itemsBoundingRect()
        if rect.isEmpty():
            return
        self.fitInView(rect.adjusted(-20, -20, 20, 20), Qt.AspectRatioMode.KeepAspectRatio)

    def item_count(self) -> int:
        """Return the number of graphics items (tests)."""
        return len(self._scene.items())
