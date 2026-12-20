"""2D drawing canvas (M06 · WP6.2-WP6.4) — QGraphicsScene/QGraphicsView.

Presentation layer: renders Drawing Model entities, pan/zoom, grid and snap.
No database access here; the caller supplies entities as plain dicts.
"""

from __future__ import annotations

import json
from typing import Any

from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsView

GRID_MM = 10.0
SNAP_MM = 1.0


class DrawingCanvas(QGraphicsView):
    """Read-only 2D canvas with grid, pan (middle drag) and zoom (wheel)."""

    def __init__(self, parent: Any = None) -> None:
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self._zoom = 1.0

    def load_entities(self, entities: list[dict[str, Any]]) -> None:
        """Render entities (dicts with entity_type, geometry, color)."""
        self._scene.clear()
        for entity in entities:
            geometry = (
                json.loads(entity["geometry"])
                if isinstance(entity["geometry"], str)
                else entity["geometry"]
            )
            pen = QPen(QColor(entity.get("color", "white")))
            pen.setCosmetic(True)
            entity_type = entity["entity_type"]
            if entity_type == "LINE":
                self._scene.addLine(
                    geometry["x1"], geometry["y1"], geometry["x2"], geometry["y2"], pen
                )
            elif entity_type == "POLYLINE":
                points = [QPointF(x, y) for x, y in geometry["points"]]
                for start, end in zip(points, points[1:], strict=False):
                    self._scene.addLine(start.x(), start.y(), end.x(), end.y(), pen)
            elif entity_type == "CIRCLE":
                radius = geometry["radius"]
                self._scene.addEllipse(
                    geometry["cx"] - radius,
                    geometry["cy"] - radius,
                    radius * 2,
                    radius * 2,
                    pen,
                )
            elif entity_type == "ARC":
                self._scene.addEllipse(
                    geometry["cx"] - geometry["radius"],
                    geometry["cy"] - geometry["radius"],
                    geometry["radius"] * 2,
                    geometry["radius"] * 2,
                    pen,
                )
            elif entity_type == "TEXT":
                text_item = self._scene.addText(str(geometry["text"]))
                if text_item is not None:
                    text_item.setDefaultTextColor(QColor(entity.get("color", "white")))
                    text_item.setPos(float(geometry["x"]), float(geometry["y"]))
        self._scene.setSceneRect(self._scene.itemsBoundingRect())

    def drawBackground(self, painter: QPainter | None, rect: Any) -> None:
        """Draw the millimetre grid."""
        super().drawBackground(painter, rect)
        if painter is None:
            return
        pen = QPen(QColor("#333333"))
        pen.setCosmetic(True)
        painter.setPen(pen)
        left = float(int(rect.left()) - (int(rect.left()) % int(GRID_MM)))
        top = float(int(rect.top()) - (int(rect.top()) % int(GRID_MM)))
        x = left
        while x < rect.right():
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            x += GRID_MM
        y = top
        while y < rect.bottom():
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            y += GRID_MM

    def wheelEvent(self, event: Any) -> None:
        """Zoom with the mouse wheel."""
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self._zoom *= factor
        self.scale(factor, factor)

    def snap(self, x: float, y: float) -> tuple[float, float]:
        """Snap a point to the SNAP_MM grid."""
        return round(x / SNAP_MM) * SNAP_MM, round(y / SNAP_MM) * SNAP_MM

    def zoom_level(self) -> float:
        """Return the current zoom factor."""
        return self._zoom

    def entity_count(self) -> int:
        """Return the number of rendered items."""
        return len(self._scene.items())
