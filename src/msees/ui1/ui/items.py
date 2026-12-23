"""UI-1 graphics items (F1/F2/F3) — node blocks with pins, wires with labels.

NodeItem draws a header band and one row per pin; PinItem is a clickable
connection point on the right edge. WireItem is a selectable orthogonal path
with a label built by ``format_wire_label``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPainterPathStroker,
    QPen,
)
from PyQt6.QtWidgets import (
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsPathItem,
    QGraphicsRectItem,
    QGraphicsSimpleTextItem,
)

from msees.ui1.constants import (
    BEND_HANDLE_MM,
    COLOR_BEND_HANDLE,
    COLOR_ERROR,
    COLOR_HOVER,
    COLOR_LOCKED,
    COLOR_NODE_BORDER,
    COLOR_PAIR,
    COLOR_PIN,
    COLOR_PIN_ACTIVE,
    COLOR_SELECTED,
    COLOR_TEXT,
    COLOR_WIRE,
    COLOR_ZONE_TEXT,
    LABEL_FONT_MM,
    NODE_FONT_MM,
    NODE_HEADER_H,
    NODE_PADDING,
    PIN_HOVER_RADIUS,
    PIN_RADIUS,
    PIN_ROW_H,
    SNAP_MM,
    WIRE_HIT_MM,
    WIRE_PEN_MM,
)
from msees.ui1.domain.model import Node
from msees.ui1.scene.colors import wire_pen_color
from msees.ui1.scene.geometry import node_size, pin_offset
from msees.ui1.scene.routes import route_midpoint
from msees.ui1.ui.theme import LIGHT_CANVAS, CanvasPalette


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
    """A schematic node block: header + pin rows, movable with grid snap.

    Visual states: selected (orange border), locked (grey border + padlock,
    not movable), error (red border after validation).
    """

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
        self._error = False
        self._locked = node.locked
        self._hovered = False
        self._palette: CanvasPalette = LIGHT_CANVAS
        self.pins: list[PinItem] = []
        for index, pin in enumerate(node.pins):
            pin_item = PinItem(node.id, pin.id, self)
            dx, dy = pin_offset(node, index)
            pin_item.setPos(dx, dy)
            self.pins.append(pin_item)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, not node.locked)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setZValue(1)

    def set_locked(self, locked: bool) -> None:
        """Lock/unlock the item visually: locked nodes cannot be moved.

        This only affects the item (movable flag + padlock); the model flag is
        set by the window so a layer lock never overwrites ``node.locked``.
        """
        self._locked = locked
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, not locked)
        self.update()

    def hoverEnterEvent(self, event: Any) -> None:
        """Highlight the node border while the cursor is over it."""
        self._hovered = True
        self.update()
        if event is not None:
            super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event: Any) -> None:
        """Drop the hover highlight."""
        self._hovered = False
        self.update()
        if event is not None:
            super().hoverLeaveEvent(event)

    def set_palette(self, palette: CanvasPalette) -> None:
        """Apply a canvas palette (light/dark theme) and repaint."""
        self._palette = palette
        self.update()

    def set_error(self, error: bool) -> None:
        """Mark the node as having a validation error (red border)."""
        self._error = error
        self.update()

    def has_error(self) -> bool:
        """Return True when the node is marked with a validation error."""
        return self._error

    def is_locked(self) -> bool:
        """Return True when the item is locked (node lock or layer lock)."""
        return self._locked

    def boundingRect(self) -> QRectF:
        """Return the item bounds including pin dots."""
        return QRectF(-PIN_RADIUS, 0.0, self._width + 2 * PIN_RADIUS, self._height)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the node block, header band and pin rows (error/locked states)."""
        if painter is None:
            return
        selected = self.isSelected()
        if self._error:
            border = QColor(COLOR_ERROR)
            width = 0.8
        elif selected:
            border = QColor(COLOR_SELECTED)
            width = 0.5
        elif self._locked:
            border = QColor(COLOR_LOCKED)
            width = 0.5
        elif self._hovered:
            border = QColor(COLOR_HOVER)
            width = 0.45
        else:
            border = QColor(COLOR_NODE_BORDER)
            width = 0.3
        painter.setPen(QPen(border, width))
        painter.setBrush(QBrush(QColor(self._palette.node_fill)))
        painter.drawRect(QRectF(0.0, 0.0, self._width, self._height))
        painter.setBrush(QBrush(QColor(self._palette.node_header)))
        painter.drawRect(QRectF(0.0, 0.0, self._width, NODE_HEADER_H))
        font = QFont("Segoe UI")
        font.setPixelSize(int(NODE_FONT_MM))
        painter.setFont(font)
        painter.setPen(QPen(QColor(self._palette.text)))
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
        if self._locked:
            self._draw_lock_badge(painter)

    def _draw_lock_badge(self, painter: QPainter) -> None:
        """Draw a small padlock at the bottom-right corner of a locked node."""
        x = self._width - 9.0
        y = self._height - 9.0
        painter.setPen(QPen(QColor(COLOR_LOCKED), 0.8))
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawRect(QRectF(x, y + 3.0, 7.0, 5.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(QRectF(x + 1.5, y, 4.0, 5.0), 0, 180 * 16)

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


class SheetFrameItem(QGraphicsItem):
    """The drawing frame (A3/A4) with zone letters/numbers and a margin border."""

    MARGIN = 10.0
    ZONE_MM = 50.0

    def __init__(self, width: float = 420.0, height: float = 297.0) -> None:
        super().__init__()
        self._width = width
        self._height = height
        self.setZValue(-1)
        # the frame is decoration: it must never swallow clicks meant for nodes
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)

    def set_page(self, width: float, height: float) -> None:
        """Resize the frame to a new page size and repaint."""
        self.prepareGeometryChange()
        self._width = width
        self._height = height
        self.update()

    def page_size(self) -> tuple[float, float]:
        """Return the current (width, height) in millimetres."""
        return self._width, self._height

    def boundingRect(self) -> QRectF:
        """Return the frame rectangle."""
        return QRectF(0.0, 0.0, self._width, self._height)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the outer frame, the inner margin border and the zone markers."""
        if painter is None:
            return
        painter.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(0.0, 0.0, self._width, self._height))
        painter.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.4))
        margin = self.MARGIN
        painter.drawRect(
            QRectF(margin, margin, self._width - 2 * margin, self._height - 2 * margin)
        )
        font = QFont("Segoe UI")
        font.setPixelSize(8)
        painter.setFont(font)
        painter.setPen(QPen(QColor(COLOR_ZONE_TEXT)))
        columns = max(int((self._width - 2 * margin) // self.ZONE_MM), 1)
        for index in range(columns):
            x = margin + index * self.ZONE_MM + self.ZONE_MM / 2
            label = chr(ord("A") + index % 26)
            painter.drawText(
                QRectF(x - 10.0, 0.0, 20.0, margin),
                Qt.AlignmentFlag.AlignCenter,
                label,
            )
            painter.drawText(
                QRectF(x - 10.0, self._height - margin, 20.0, margin),
                Qt.AlignmentFlag.AlignCenter,
                label,
            )
        rows = max(int((self._height - 2 * margin) // self.ZONE_MM), 1)
        for index in range(rows):
            y = margin + index * self.ZONE_MM + self.ZONE_MM / 2
            painter.drawText(
                QRectF(0.0, y - 6.0, margin, 12.0),
                Qt.AlignmentFlag.AlignCenter,
                str(index + 1),
            )
            painter.drawText(
                QRectF(self._width - margin, y - 6.0, margin, 12.0),
                Qt.AlignmentFlag.AlignCenter,
                str(index + 1),
            )


class TitleBlockItem(QGraphicsItem):
    """The sheet title block drawn at the bottom of the drawing (F-F)."""

    WIDTH = 560.0
    HEIGHT = 110.0

    def __init__(self) -> None:
        super().__init__()
        self._lines: list[tuple[str, str]] = []
        self._width = self.WIDTH
        self._height = self.HEIGHT
        self.setZValue(3)
        # the title block is decoration: it must never swallow clicks on nodes
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)

    def set_size(self, width: float, height: float) -> None:
        """Resize the block (it shrinks to fit smaller sheets like A4)."""
        self.prepareGeometryChange()
        self._width = width
        self._height = height
        self.update()

    def set_fields(self, fields: list[tuple[str, str]]) -> None:
        """Set the (label, value) rows and repaint."""
        self._lines = fields
        self.update()

    def fields(self) -> list[tuple[str, str]]:
        """Return the current (label, value) rows (tests)."""
        return list(self._lines)

    def boundingRect(self) -> QRectF:
        """Return the title block rectangle."""
        return QRectF(0.0, 0.0, self._width, self._height)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the frame, the label/value rows and the zone note."""
        if painter is None:
            return
        painter.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.6))
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawRect(QRectF(0.0, 0.0, self._width, self._height))
        font = QFont("Segoe UI")
        font.setPixelSize(9)
        painter.setFont(font)
        painter.setPen(QPen(QColor(COLOR_TEXT)))
        row_h = self._height / max(len(self._lines), 1)
        for index, (label, value) in enumerate(self._lines):
            y = index * row_h
            painter.drawLine(QPointF(0.0, y), QPointF(self._width, y))
            painter.drawText(
                QRectF(6.0, y, 120.0, row_h),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                label,
            )
            painter.drawText(
                QRectF(130.0, y, self._width - 136.0, row_h),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                value,
            )


class WireItem(QGraphicsPathItem):
    """A selectable orthogonal wire with a label and a draggable bend handle (F2/F3)."""

    def __init__(self, wire_id: str) -> None:
        super().__init__()
        self.wire_id = wire_id
        self._points: list[tuple[float, float]] = []
        self._bend_value: float | None = None
        self._error = False
        self._on_bend_dragged: Callable[[str, float], None] | None = None
        self._on_bend_finished: Callable[[str, float, float | None], None] | None = None
        self._bend_before: float | None = None
        self._dragging_bend = False
        self._bend_moved = False
        self._palette: CanvasPalette = LIGHT_CANVAS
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
        self._handle = QGraphicsRectItem(-BEND_HANDLE_MM, -BEND_HANDLE_MM,
                                         2 * BEND_HANDLE_MM, 2 * BEND_HANDLE_MM, self)
        self._handle.setBrush(QBrush(QColor(COLOR_BEND_HANDLE)))
        self._handle.setPen(QPen(QColor(COLOR_NODE_BORDER), 0.3))
        self._handle.setZValue(3)
        self._handle.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
        self._handle.setVisible(False)

    def set_palette(self, palette: CanvasPalette) -> None:
        """Apply a canvas palette (light/dark theme) and repaint."""
        self._palette = palette
        self._label.setBrush(QBrush(QColor(palette.text)))
        pen = QPen(QColor(COLOR_ERROR if self._error else palette.wire), WIRE_PEN_MM)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self.setPen(pen)
        self.update()

    def set_bend_callbacks(
        self,
        on_dragged: Callable[[str, float], None] | None,
        on_finished: Callable[[str, float, float | None], None] | None,
    ) -> None:
        """Wire the live-drag and drag-finished callbacks (window model updates)."""
        self._on_bend_dragged = on_dragged
        self._on_bend_finished = on_finished

    def set_bend_value(self, bend: float | None) -> None:
        """Remember the stored bend (None = default midpoint) for undo."""
        self._bend_value = bend

    def set_error(self, error: bool) -> None:
        """Mark the wire as having a validation error (red pen)."""
        self._error = error
        pen = QPen(QColor(COLOR_ERROR if error else self._palette.wire), WIRE_PEN_MM)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self.setPen(pen)

    def has_error(self) -> bool:
        """Return True when the wire is marked with a validation error."""
        return self._error

    def _hit_width(self) -> float:
        """Stroke width used for hit-testing (never thinner than WIRE_HIT_MM)."""
        return max(self.pen().widthF(), WIRE_HIT_MM)

    def shape(self) -> QPainterPath:
        """Hit shape with a minimum width so thin wires stay clickable at low zoom."""
        stroker = QPainterPathStroker()
        stroker.setWidth(self._hit_width())
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        return stroker.createStroke(self.path())

    def boundingRect(self) -> QRectF:
        """Path bounds widened to the hit stroke (shape must fit inside)."""
        margin = self._hit_width() / 2 + 0.5
        return self.path().boundingRect().adjusted(-margin, -margin, margin, margin)

    def set_route(self, points: list[tuple[float, float]], label_text: str) -> None:
        """Set the polyline path, the label text/position and the bend handle."""
        if not points:
            return
        self._points = points
        path = QPainterPath(QPointF(points[0][0], points[0][1]))
        for x, y in points[1:]:
            path.lineTo(x, y)
        self.setPath(path)
        self._label.setText(label_text)
        mid_x, mid_y = route_midpoint(points)
        self._label.setPos(mid_x + 1.0, mid_y - LABEL_FONT_MM - 1.0)
        if len(points) >= 3:
            self._handle.setPos(points[1][0], (points[1][1] + points[2][1]) / 2)
        self._handle.setVisible(self.isSelected() and len(points) >= 3)

    def label_rect(self) -> QRectF:
        """Return an estimated label rect in scene coordinates (overlap check).

        The estimate (4.5 mm per character, 10 mm tall) is used instead of the
        real text metrics so the anti-overlap pass is deterministic even when
        no font is available (offscreen tests).
        """
        text = self._label.text()
        pos = self._label.scenePos()
        return QRectF(pos.x(), pos.y(), max(len(text) * 4.5, 10.0), 10.0)

    def nudge_label(self, dy: float) -> None:
        """Shift the label vertically by *dy* mm (anti-overlap pass)."""
        pos = self._label.pos()
        self._label.setPos(pos.x(), pos.y() + dy)

    def bend_handle(self) -> QGraphicsRectItem:
        """Return the bend handle item (tests)."""
        return self._handle

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """Show the bend handle only while the wire is selected."""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedHasChanged:
            self._handle.setVisible(bool(value) and len(self._points) >= 3)
        return super().itemChange(change, value)

    def mousePressEvent(self, event: Any) -> None:
        """Start dragging the bend when the press lands on the handle or, for an
        already-selected wire, anywhere on the wire body (segment drag)."""
        handle_pos = self._handle.pos()
        local = self.mapFromScene(event.scenePos())
        on_handle = (
            self._handle.isVisible()
            and abs(local.x() - handle_pos.x()) <= BEND_HANDLE_MM * 2
            and abs(local.y() - handle_pos.y()) <= BEND_HANDLE_MM * 2
        )
        if on_handle or (self.isSelected() and len(self._points) >= 3):
            self._dragging_bend = True
            self._bend_moved = False
            self._bend_before = self._bend_value
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: Any) -> None:
        """Drag the bend horizontally and report the new mid_x live."""
        if self._dragging_bend:
            local = self.mapFromScene(event.scenePos())
            mid_x = round(local.x() / SNAP_MM) * SNAP_MM
            if abs(mid_x - self._handle.pos().x()) > 1e-9:
                self._bend_moved = True
            if self._on_bend_dragged is not None:
                self._on_bend_dragged(self.wire_id, mid_x)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: Any) -> None:
        """Finish the bend drag and push one undoable command."""
        if self._dragging_bend:
            self._dragging_bend = False
            if self._bend_moved and self._on_bend_finished is not None:
                self._on_bend_finished(self.wire_id, self._handle.pos().x(), self._bend_before)
            self._bend_before = None
            self._bend_moved = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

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
