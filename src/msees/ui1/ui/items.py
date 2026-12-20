"""UI-1 graphics items (F1/F2/F3) — node blocks with pins, wires with labels.

NodeItem draws a header band and one row per pin; PinItem is a clickable
connection point on the right edge. WireItem is a selectable orthogonal path
with a label built by ``format_wire_label``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsPathItem,
    QGraphicsSimpleTextItem,
)

from msees.ui1.constants import (
    COLOR_NODE_BORDER,
    COLOR_NODE_FILL,
    COLOR_NODE_HEADER,
    COLOR_PAIR,
    COLOR_PIN,
    COLOR_PIN_ACTIVE,
    COLOR_SELECTED,
    COLOR_TEXT,
    COLOR_WIRE,
    LABEL_FONT_MM,
    NODE_FONT_MM,
    NODE_HEADER_H,
    NODE_PADDING,
    PIN_HOVER_RADIUS,
    PIN_RADIUS,
    PIN_ROW_H,
    SNAP_MM,
    WIRE_PEN_MM,
)
from msees.ui1.domain.model import Node
from msees.ui1.scene.colors import wire_pen_color
from msees.ui1.scene.geometry import node_size, pin_offset
from msees.ui1.scene.routes import route_midpoint


class PinItem(QGraphicsEllipseItem):
    """A clickable pin/port dot on a node (connection point)."""

    def __init__(self, node_id: str, pin_id: str, parent: QGraphicsItem) -> None:
        super().__init__(-PIN_RADIUS, -PIN_RADIUS, 2 * PIN_RADIUS, 2 * PIN_RADIUS, parent)
        self.node_id = node_id
        self.pin_id = pin_id
        self.setBrush(QBrush(QColor(COLOR_PIN)))
        self.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.3))
        self.setZValue(2)
        self.setAcceptHoverEvents(True)

    def set_highlight(self, active: bool) -> None:
        """Colour the pin red while it is the wire start."""
        self.setBrush(QBrush(QColor(COLOR_PIN_ACTIVE if active else COLOR_PIN)))

    def hoverEnterEvent(self, event: Any) -> None:
        """Enlarge the pin under the cursor (wire-mode feedback)."""
        self.setRect(
            -PIN_HOVER_RADIUS,
            -PIN_HOVER_RADIUS,
            2 * PIN_HOVER_RADIUS,
            2 * PIN_HOVER_RADIUS,
        )
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event: Any) -> None:
        """Restore the pin size when the cursor leaves."""
        self.setRect(-PIN_RADIUS, -PIN_RADIUS, 2 * PIN_RADIUS, 2 * PIN_RADIUS)
        super().hoverLeaveEvent(event)


class NodeItem(QGraphicsItem):
    """A schematic node block: header + pin rows, movable with grid snap."""

    def __init__(
        self,
        node: Node,
        on_moved: Callable[[NodeItem], None] | None = None,
        on_move_finished: Callable[[str, tuple[float, float], tuple[float, float]], None]
        | None = None,
        on_double_clicked: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__()
        self.node_id = node.id
        self._node = node
        self._width, self._height = node_size(node)
        self._on_moved = on_moved
        self._on_move_finished = on_move_finished
        self._on_double_clicked = on_double_clicked
        self._press_pos = QPointF(0.0, 0.0)
        self.pins: list[PinItem] = []
        for index, pin in enumerate(node.pins):
            pin_item = PinItem(node.id, pin.id, self)
            dx, dy = pin_offset(node, index)
            pin_item.setPos(dx, dy)
            self.pins.append(pin_item)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setZValue(1)

    def boundingRect(self) -> QRectF:
        """Return the item bounds including pin dots."""
        return QRectF(-PIN_RADIUS, 0.0, self._width + 2 * PIN_RADIUS, self._height)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the node block, header band and pin rows."""
        if painter is None:
            return
        selected = self.isSelected()
        border = QColor(COLOR_SELECTED if selected else COLOR_NODE_BORDER)
        painter.setPen(QPen(border, 0.5 if selected else 0.3))
        painter.setBrush(QBrush(QColor(COLOR_NODE_FILL)))
        painter.drawRect(QRectF(0.0, 0.0, self._width, self._height))
        painter.setBrush(QBrush(QColor(COLOR_NODE_HEADER)))
        painter.drawRect(QRectF(0.0, 0.0, self._width, NODE_HEADER_H))
        font = QFont("Segoe UI")
        font.setPixelSize(int(NODE_FONT_MM))
        painter.setFont(font)
        painter.setPen(QPen(QColor(COLOR_TEXT)))
        painter.drawText(
            QRectF(NODE_PADDING, 0.0, self._width - 2 * NODE_PADDING, NODE_HEADER_H),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            self._node.name
            if self._node.name == self._node.kind
            else f"{self._node.kind} {self._node.name}",
        )
        for index, pin in enumerate(self._node.pins):
            row_y = NODE_HEADER_H + index * PIN_ROW_H
            painter.drawText(
                QRectF(NODE_PADDING, row_y, self._width - 2 * NODE_PADDING, PIN_ROW_H),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                f"{pin.code}  {pin.signal_name}".rstrip(),
            )
        if self._node.kind == "FUSE" and self._node.rating:
            badge = QRectF(self._width - 14.0, 1.0, 12.0, NODE_HEADER_H - 2.0)
            painter.setBrush(QBrush(QColor("#c62828")))
            painter.setPen(QPen(QColor("#c62828")))
            painter.drawRect(badge)
            painter.setPen(QPen(QColor("#ffffff")))
            painter.drawText(
                badge,
                Qt.AlignmentFlag.AlignCenter,
                self._node.rating,
            )
        if self._node.kind == "BATTERY":
            painter.setPen(QPen(QColor("#c62828"), 1.2))
            cx = self._width / 2
            painter.drawLine(QPointF(cx - 6, 4.0), QPointF(cx + 6, 4.0))
            painter.drawLine(QPointF(cx, 0.0), QPointF(cx, 8.0))
        if self._node.kind == "GROUND":
            painter.setPen(QPen(QColor("#212121"), 1.0))
            cx = self._width / 2
            painter.drawLine(QPointF(cx - 7, 3.0), QPointF(cx + 7, 3.0))
            painter.drawLine(QPointF(cx - 4, 5.5), QPointF(cx + 4, 5.5))
            painter.drawLine(QPointF(cx - 1.5, 8.0), QPointF(cx + 1.5, 8.0))

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """Snap while moving; notify the window after the position changed."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            point: QPointF = value
            return QPointF(
                round(point.x() / SNAP_MM) * SNAP_MM,
                round(point.y() / SNAP_MM) * SNAP_MM,
            )
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            if self._on_moved is not None:
                self._on_moved(self)
        return super().itemChange(change, value)

    def mousePressEvent(self, event: Any) -> None:
        """Remember the position at press time (for the move command)."""
        self._press_pos = self.pos()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: Any) -> None:
        """Emit a move-finished callback when the node actually moved."""
        super().mouseReleaseEvent(event)
        if self._on_move_finished is not None and self.pos() != self._press_pos:
            self._on_move_finished(
                self.node_id,
                (self._press_pos.x(), self._press_pos.y()),
                (self.pos().x(), self.pos().y()),
            )

    def mouseDoubleClickEvent(self, event: Any) -> None:
        """Notify the window (CROSS_REF jump to another sheet)."""
        super().mouseDoubleClickEvent(event)
        if self._on_double_clicked is not None:
            self._on_double_clicked(self.node_id)


class TitleBlockItem(QGraphicsItem):
    """The sheet title block drawn at the bottom of the drawing (F-F)."""

    WIDTH = 560.0
    HEIGHT = 110.0

    def __init__(self) -> None:
        super().__init__()
        self._lines: list[tuple[str, str]] = []
        self.setZValue(3)

    def set_fields(self, fields: list[tuple[str, str]]) -> None:
        """Set the (label, value) rows and repaint."""
        self._lines = fields
        self.update()

    def boundingRect(self) -> QRectF:
        """Return the title block rectangle."""
        return QRectF(0.0, 0.0, self.WIDTH, self.HEIGHT)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the frame, the label/value rows and the zone note."""
        if painter is None:
            return
        painter.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.6))
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawRect(QRectF(0.0, 0.0, self.WIDTH, self.HEIGHT))
        font = QFont("Segoe UI")
        font.setPixelSize(9)
        painter.setFont(font)
        painter.setPen(QPen(QColor(COLOR_TEXT)))
        row_h = self.HEIGHT / max(len(self._lines), 1)
        for index, (label, value) in enumerate(self._lines):
            y = index * row_h
            painter.drawLine(QPointF(0.0, y), QPointF(self.WIDTH, y))
            painter.drawText(
                QRectF(6.0, y, 120.0, row_h),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                label,
            )
            painter.drawText(
                QRectF(130.0, y, self.WIDTH - 136.0, row_h),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                value,
            )


class WireItem(QGraphicsPathItem):
    """A selectable orthogonal wire with a label (F2/F3)."""

    def __init__(self, wire_id: str) -> None:
        super().__init__()
        self.wire_id = wire_id
        pen = QPen(QColor(COLOR_WIRE), WIRE_PEN_MM)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self.setPen(pen)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(0)
        self._label = QGraphicsSimpleTextItem(self)
        label_font = QFont("Segoe UI")
        label_font.setPixelSize(int(LABEL_FONT_MM))
        self._label.setFont(label_font)
        self._label.setBrush(QBrush(QColor(COLOR_TEXT)))

    def set_route(self, points: list[tuple[float, float]], label_text: str) -> None:
        """Set the polyline path and the label text/position."""
        if not points:
            return
        path = QPainterPath(QPointF(points[0][0], points[0][1]))
        for x, y in points[1:]:
            path.lineTo(x, y)
        self.setPath(path)
        self._label.setText(label_text)
        mid_x, mid_y = route_midpoint(points)
        self._label.setPos(mid_x + 1.0, mid_y - LABEL_FONT_MM - 1.0)

    def hoverEnterEvent(self, event: Any) -> None:
        """Thicken the wire under the cursor."""
        pen = self.pen()
        pen.setWidthF(WIRE_PEN_MM * 2)
        self.setPen(pen)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event: Any) -> None:
        """Restore the wire thickness."""
        pen = self.pen()
        pen.setWidthF(WIRE_PEN_MM)
        self.setPen(pen)
        super().hoverLeaveEvent(event)

    def set_color(self, color_code: str) -> None:
        """Colour the wire pen from its colour attribute (F3)."""
        pen = self.pen()
        pen.setColor(QColor(wire_pen_color(color_code)))
        self.setPen(pen)

    def label_text(self) -> str:
        """Return the current label text (for tests)."""
        return self._label.text()


class PairItem(QGraphicsPathItem):
    """A dashed link between the two halves of a connector pair (F-B)."""

    def __init__(self, pair_id: str) -> None:
        super().__init__()
        self.pair_id = pair_id
        pen = QPen(QColor(COLOR_PAIR), WIRE_PEN_MM)
        pen.setStyle(Qt.PenStyle.DashLine)
        self.setPen(pen)
        self.setZValue(-1)
        self._label = QGraphicsSimpleTextItem(self)
        label_font = QFont("Segoe UI")
        label_font.setPixelSize(int(LABEL_FONT_MM))
        self._label.setFont(label_font)
        self._label.setBrush(QBrush(QColor(COLOR_PAIR)))

    def set_link(
        self, start: tuple[float, float], end: tuple[float, float], label_text: str
    ) -> None:
        """Set the dashed line and its label."""
        path = QPainterPath(QPointF(start[0], start[1]))
        path.lineTo(end[0], end[1])
        self.setPath(path)
        self._label.setText(label_text)
        self._label.setPos(
            (start[0] + end[0]) / 2 + 1.0,
            (start[1] + end[1]) / 2 - LABEL_FONT_MM - 1.0,
        )

    def label_text(self) -> str:
        """Return the current label text (for tests)."""
        return self._label.text()
