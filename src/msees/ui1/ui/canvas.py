"""UI-1 canvas (F6) — grid, snap, zoom, pan, fit, wire mode, drag-drop.

The view renders the scene; it holds no engineering data. Drops emit a
signal with the node kind and the scene position; wire-mode clicks on pins
are forwarded to the window.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from PyQt6.QtCore import QMimeData, QPoint, QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QFont,
    QMouseEvent,
    QPainter,
    QPen,
)
from PyQt6.QtWidgets import QGraphicsLineItem, QGraphicsScene, QGraphicsView

from msees.ui1.constants import (
    COLOR_SELECT_CROSSING,
    COLOR_SELECT_WINDOW,
    GRID_MM,
    INITIAL_SCALE,
    NODE_MIME,
    WIRE_PEN_MM,
    ZONE_COL_MM,
    ZONE_ROW_MM,
    ZOOM_MAX,
    ZOOM_MIN,
    ZOOM_STEP,
)
from msees.ui1.scene.snap import find_snap
from msees.ui1.ui.items import NodeItem, PinItem, WireItem
from msees.ui1.ui.theme import CanvasPalette, canvas_palette

if TYPE_CHECKING:
    from msees.ui1.ui.window import MainWindow

SNAP_MARKER_MM = 3.0
SNAP_MARKER_COLOR = "#ff6f00"
JUNCTION_DOT_MM = 1.6
CROSSING_GAP_MM = 2.2


class CanvasView(QGraphicsView):
    """Topology canvas: light grid, zoom/pan/fit, wire mode and node drops."""

    node_dropped = pyqtSignal(str, float, float, arguments=["kind", "x", "y"])
    coords_changed = pyqtSignal(float, float, arguments=["x", "y"])
    zoom_changed = pyqtSignal(float, arguments=["scale"])
    point_picked = pyqtSignal(float, float, arguments=["x", "y"])

    def __init__(self, window: MainWindow) -> None:
        super().__init__()
        self._window = window
        scene = QGraphicsScene(self)
        scene.setSceneRect(-600.0, -600.0, 2400.0, 1800.0)
        self.setScene(scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setAcceptDrops(True)
        self._palette = canvas_palette("light")
        self.setBackgroundBrush(QBrush(QColor(self._palette.background)))
        self.scale(INITIAL_SCALE, INITIAL_SCALE)
        self._wire_mode = False
        self._wire_start: PinItem | None = None
        self._panning = False
        self._pan_start = QPoint()
        self._grid_visible = True
        self._space_held = False
        self._wire_dragging = False
        self._wire_preview: QGraphicsLineItem | None = None
        self._cursor_scene_pos: QPointF | None = None
        self._snap_result: tuple[str, float, float] | None = None
        self._selecting = False
        self._select_start: QPointF | None = None
        self._select_current: QPointF | None = None
        self._junction_points: list[tuple[float, float]] = []
        self._crossing_points: list[tuple[float, float]] = []
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)

    def set_wire_mode(self, enabled: bool) -> None:
        """Enable or disable wire drawing mode."""
        self._wire_mode = enabled
        self._wire_dragging = False
        self._remove_preview()
        if self._wire_start is not None:
            self._wire_start.set_highlight(False)
            self._wire_start = None
        if enabled:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
            self.setCursor(Qt.CursorShape.CrossCursor)
        else:
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def wire_mode(self) -> bool:
        """Return True when wire mode is active."""
        return self._wire_mode

    def set_theme(self, theme: str) -> None:
        """Switch the canvas palette (light/dark) and repaint."""
        self._palette = canvas_palette(theme)
        self.setBackgroundBrush(QBrush(QColor(self._palette.background)))
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()

    def palette_colors(self) -> CanvasPalette:
        """Return the active canvas palette (tests)."""
        return self._palette

    def drawBackground(self, painter: QPainter | None, rect: Any) -> None:
        """Fill the background, draw the millimetre grid and the zone rulers."""
        super().drawBackground(painter, rect)
        if painter is None:
            return
        painter.fillRect(rect, QBrush(QColor(self._palette.background)))
        if not self._grid_visible:
            return
        pen = QPen(QColor(self._palette.grid))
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
        self._draw_zone_rulers(painter, rect)

    def _draw_zone_rulers(self, painter: QPainter, rect: Any) -> None:
        """Draw CAD-style column letters (A, B, ...) and row numbers (1, 2, ...)."""
        font = QFont("Segoe UI")
        font.setPixelSize(11)
        painter.setFont(font)
        painter.setPen(QPen(QColor(self._palette.zone_text)))
        scene_rect = self.sceneRect()
        first_col = int((rect.left() - scene_rect.left()) // ZONE_COL_MM)
        last_col = int((rect.right() - scene_rect.left()) // ZONE_COL_MM)
        for col in range(max(first_col, 0), last_col + 1):
            label = chr(ord("A") + col % 26)
            x = scene_rect.left() + col * ZONE_COL_MM + ZONE_COL_MM / 2
            painter.drawText(
                QRectF(x - 20.0, rect.top() + 2.0, 40.0, 16.0),
                Qt.AlignmentFlag.AlignCenter,
                label,
            )
        first_row = int((rect.top() - scene_rect.top()) // ZONE_ROW_MM)
        last_row = int((rect.bottom() - scene_rect.top()) // ZONE_ROW_MM)
        for row in range(max(first_row, 0), last_row + 1):
            y = scene_rect.top() + row * ZONE_ROW_MM + ZONE_ROW_MM / 2
            painter.drawText(
                QRectF(rect.left() + 2.0, y - 8.0, 30.0, 16.0),
                Qt.AlignmentFlag.AlignCenter,
                str(row + 1),
            )

    def set_overlay_points(
        self,
        junctions: list[tuple[float, float]],
        crossings: list[tuple[float, float]],
    ) -> None:
        """Store junction dots and crossing gaps drawn in the foreground (P3)."""
        self._junction_points = junctions
        self._crossing_points = crossings
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()

    def overlay_points(self) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
        """Return (junctions, crossings) currently drawn (tests)."""
        return self._junction_points, self._crossing_points

    def _draw_junction_overlay(self, painter: QPainter) -> None:
        """Draw filled dots at junctions and background-coloured gaps at crossings."""
        if self._junction_points:
            pen = QPen(QColor(self._palette.text), 0.4)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(QColor(self._palette.text)))
            for x, y in self._junction_points:
                painter.drawEllipse(QPointF(x, y), JUNCTION_DOT_MM, JUNCTION_DOT_MM)
        if self._crossing_points:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(self._palette.background)))
            for x, y in self._crossing_points:
                painter.drawEllipse(QPointF(x, y), CROSSING_GAP_MM, CROSSING_GAP_MM)

    def drawForeground(self, painter: QPainter | None, rect: Any) -> None:
        """Draw the CAD crosshair, the object-snap marker and the wire overlay."""
        super().drawForeground(painter, rect)
        if painter is None:
            return
        self._draw_junction_overlay(painter)
        if self._cursor_scene_pos is not None:
            pen = QPen(QColor(self._palette.crosshair))
            pen.setCosmetic(True)
            painter.setPen(pen)
            x = self._cursor_scene_pos.x()
            y = self._cursor_scene_pos.y()
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        if self._snap_result is not None:
            self._draw_snap_marker(painter, *self._snap_result)
        if self._selecting and self._select_start is not None and self._select_current is not None:
            self._draw_selection_rect(painter)

    def _draw_selection_rect(self, painter: QPainter) -> None:
        """Draw the window (blue, solid) or crossing (green, dashed) selection box."""
        assert self._select_start is not None and self._select_current is not None
        rect = QRectF(self._select_start, self._select_current).normalized()
        window_mode = self._select_current.x() >= self._select_start.x()
        pen = QPen(QColor(COLOR_SELECT_WINDOW if window_mode else COLOR_SELECT_CROSSING), 1.2)
        pen.setCosmetic(True)
        if not window_mode:
            pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

    def selection_mode(self) -> str | None:
        """Return 'window' / 'crossing' while selecting, else None (tests)."""
        if not self._selecting or self._select_start is None or self._select_current is None:
            return None
        return "window" if self._select_current.x() >= self._select_start.x() else "crossing"

    def _draw_snap_marker(self, painter: QPainter, kind: str, x: float, y: float) -> None:
        """Draw the snap symbol for *kind* at (x, y): square/circle/triangle/X/diamond."""
        pen = QPen(QColor(SNAP_MARKER_COLOR), 1.6)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        half = SNAP_MARKER_MM
        if kind == "PIN":
            painter.drawRect(QRectF(x - half, y - half, 2 * half, 2 * half))
        elif kind == "ENDPOINT":
            painter.drawEllipse(QPointF(x, y), half, half)
        elif kind == "MIDPOINT":
            painter.drawPolygon(
                QPointF(x, y - half),
                QPointF(x - half, y + half),
                QPointF(x + half, y + half),
            )
        elif kind == "INTERSECTION":
            painter.drawLine(QPointF(x - half, y - half), QPointF(x + half, y + half))
            painter.drawLine(QPointF(x - half, y + half), QPointF(x + half, y - half))
        else:  # CENTER
            painter.drawPolygon(
                QPointF(x, y - half),
                QPointF(x + half, y),
                QPointF(x, y + half),
                QPointF(x - half, y),
            )

    def snap_result(self) -> tuple[str, float, float] | None:
        """Return the current snap marker (kind, x, y) or None (tests)."""
        return self._snap_result

    def _update_snap(self, x: float, y: float) -> None:
        """Recompute the snap marker near (x, y) from the window's candidates."""
        if not self._window.object_snap():
            self._snap_result = None
            return
        result = find_snap(self._window.snap_candidates(), x, y)
        self._snap_result = None if result is None else (result.kind, result.x, result.y)

    def wheelEvent(self, event: Any) -> None:
        """Zoom with the mouse wheel (clamped to the CAD zoom range)."""
        factor = ZOOM_STEP if event.angleDelta().y() > 0 else 1 / ZOOM_STEP
        self._apply_zoom(factor)

    def zoom_in(self) -> None:
        """Zoom in one step (toolbar/keyboard)."""
        self._apply_zoom(ZOOM_STEP)

    def zoom_out(self) -> None:
        """Zoom out one step (toolbar/keyboard)."""
        self._apply_zoom(1 / ZOOM_STEP)

    def _apply_zoom(self, factor: float) -> None:
        """Scale by *factor* but keep the zoom inside [ZOOM_MIN, ZOOM_MAX]."""
        target = self.zoom_level() * factor
        if target < ZOOM_MIN:
            factor = ZOOM_MIN / self.zoom_level()
        elif target > ZOOM_MAX:
            factor = ZOOM_MAX / self.zoom_level()
        if abs(factor - 1.0) < 1e-9:
            return
        self.scale(factor, factor)
        self.zoom_changed.emit(self.zoom_level())

    def _pin_at(self, pos: QPoint) -> PinItem | None:
        """Return the PinItem under *pos*, ignoring decorative items on top."""
        scene = self.scene()
        if scene is None:
            return None
        for item in scene.items(self.mapToScene(pos)):
            if isinstance(item, PinItem):
                return item
            if isinstance(item, (NodeItem, WireItem)):
                return None
        return None

    def mousePressEvent(self, event: QMouseEvent | None) -> None:
        """Middle-button pan; left-drag on empty space pans; wire-mode pin clicks."""
        if event is None:
            return
        if event.button() == Qt.MouseButton.MiddleButton:
            self._start_pan(event)
            return
        if self._space_held and event.button() == Qt.MouseButton.LeftButton:
            self._start_pan(event)
            return
        if (
            event.button() == Qt.MouseButton.LeftButton
            and not self._wire_mode
            and self._window.command_active()
        ):
            point = self.mapToScene(event.position().toPoint())
            snapped = self._window.snap_at(point.x(), point.y())
            if snapped is not None:
                point = QPointF(*snapped)
            self.point_picked.emit(point.x(), point.y())
            event.accept()
            return
        if self._wire_mode and event.button() == Qt.MouseButton.LeftButton:
            pin = self._pin_at(event.position().toPoint())
            if pin is not None:
                self._handle_pin_click(pin)
                self._wire_dragging = self._wire_start is not None
            else:
                if self._wire_start is not None:
                    self._wire_start.set_highlight(False)
                    self._wire_start = None
                self._wire_dragging = False
            event.accept()
            return
        if (
            event.button() == Qt.MouseButton.LeftButton
            and event.modifiers() & Qt.KeyboardModifier.ControlModifier
            and self.itemAt(event.position().toPoint()) is None
        ):
            self._selecting = True
            self._select_start = self.mapToScene(event.position().toPoint())
            self._select_current = self._select_start
            event.accept()
            return
        if (
            event.button() == Qt.MouseButton.LeftButton
            and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier)
            and self.itemAt(event.position().toPoint()) is None
        ):
            self._start_pan(event)
            return
        super().mousePressEvent(event)

    def _remove_preview(self) -> None:
        """Remove the dashed wire preview item."""
        if self._wire_preview is not None:
            scene = self.scene()
            if scene is not None:
                scene.removeItem(self._wire_preview)
            self._wire_preview = None

    def contextMenuEvent(self, event: Any) -> None:
        """Show the editor context menu at the cursor."""
        self._window.show_context_menu(event.globalPos())

    def _start_pan(self, event: QMouseEvent) -> None:
        """Begin panning the view from the current mouse position."""
        self._panning = True
        self._pan_start = event.position().toPoint()
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        event.accept()

    def keyPressEvent(self, event: Any) -> None:
        """Hold Space to pan with the left button (CAD convention); Esc cancels."""
        if event.key() == Qt.Key.Key_Escape:
            self._window.cancel_command()
            event.accept()
            return
        if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
            self._space_held = True
            if not self._panning:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            event.accept()
            return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event: Any) -> None:
        """Release Space to return to normal mode."""
        if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
            self._space_held = False
            if not self._panning:
                self.setCursor(
                    Qt.CursorShape.CrossCursor if self._wire_mode else Qt.CursorShape.ArrowCursor
                )
            event.accept()
            return
        super().keyReleaseEvent(event)

    def leaveEvent(self, event: Any) -> None:
        """Hide the crosshair when the cursor leaves the canvas."""
        self._cursor_scene_pos = None
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()
        super().leaveEvent(event)

    def cursor_scene_pos(self) -> QPointF | None:
        """Return the last cursor position in scene coordinates (tests)."""
        return self._cursor_scene_pos

    def set_grid_visible(self, visible: bool) -> None:
        """Show or hide the millimetre grid."""
        self._grid_visible = visible
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()

    def grid_visible(self) -> bool:
        """Return True when the grid is shown."""
        return self._grid_visible

    def zoom_to_selection(self) -> None:
        """Fit the selected items into the viewport."""
        scene = self.scene()
        if scene is None:
            return
        selected = scene.selectedItems()
        if not selected:
            return
        rect = selected[0].sceneBoundingRect()
        for item in selected[1:]:
            rect = rect.united(item.sceneBoundingRect())
        self.fitInView(
            rect.adjusted(-20.0, -20.0, 20.0, 20.0),
            Qt.AspectRatioMode.KeepAspectRatio,
        )
        self.zoom_changed.emit(self.zoom_level())

    def mouseMoveEvent(self, event: QMouseEvent | None) -> None:
        """Pan while dragging; always report the millimetre position."""
        if event is None:
            return
        if self._panning:
            delta = event.position().toPoint() - self._pan_start
            self._pan_start = event.position().toPoint()
            hbar = self.horizontalScrollBar()
            vbar = self.verticalScrollBar()
            if hbar is not None:
                hbar.setValue(hbar.value() - delta.x())
            if vbar is not None:
                vbar.setValue(vbar.value() - delta.y())
            event.accept()
            return
        scene_pos = self.mapToScene(event.position().toPoint())
        self._cursor_scene_pos = scene_pos
        self._update_snap(scene_pos.x(), scene_pos.y())
        viewport = self.viewport()
        if viewport is not None:
            viewport.update()
        if self._selecting:
            self._select_current = scene_pos
            event.accept()
            return
        if self._wire_dragging and self._wire_start is not None:
            start = self._wire_start.scenePos()
            if self._wire_preview is None:
                self._wire_preview = QGraphicsLineItem()
                preview_pen = QPen(QColor(self._palette.wire), WIRE_PEN_MM)
                preview_pen.setStyle(Qt.PenStyle.DashLine)
                self._wire_preview.setPen(preview_pen)
                scene = self.scene()
                if scene is not None:
                    scene.addItem(self._wire_preview)
            self._wire_preview.setLine(start.x(), start.y(), scene_pos.x(), scene_pos.y())
            event.accept()
            return
        self.coords_changed.emit(scene_pos.x(), scene_pos.y())
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent | None) -> None:
        """End panning, finish a pin-to-pin wire drag or a window/crossing selection."""
        if event is None:
            return
        if self._selecting:
            self._finish_selection(event)
            return
        if self._wire_dragging:
            self._wire_dragging = False
            self._remove_preview()
            item = self.itemAt(event.position().toPoint())
            if (
                isinstance(item, PinItem)
                and self._wire_start is not None
                and item is not self._wire_start
            ):
                start = self._wire_start
                start.set_highlight(False)
                self._wire_start = None
                self._window.create_wire(start, item)
            event.accept()
            return
        if self._panning and event.button() in (
            Qt.MouseButton.MiddleButton,
            Qt.MouseButton.LeftButton,
        ):
            self._panning = False
            self.setCursor(
                Qt.CursorShape.CrossCursor if self._wire_mode else Qt.CursorShape.ArrowCursor
            )
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _finish_selection(self, event: QMouseEvent) -> None:
        """Select items: window (left->right, fully inside) or crossing (right->left)."""
        start = self._select_start
        current = self.mapToScene(event.position().toPoint())
        self._selecting = False
        self._select_start = None
        self._select_current = None
        event.accept()
        scene = self.scene()
        if scene is None or start is None:
            return
        rect = QRectF(start, current).normalized()
        window_mode = current.x() >= start.x()
        scene.clearSelection()
        for item in scene.items():
            if not isinstance(item, (NodeItem, WireItem)):
                continue
            bounds = item.sceneBoundingRect()
            hit = rect.contains(bounds) if window_mode else rect.intersects(bounds)
            if hit:
                item.setSelected(True)
        mode_text = "window" if window_mode else "crossing"
        self._window.status_message(f"Chọn {mode_text}: {len(scene.selectedItems())} đối tượng")

    def _handle_pin_click(self, pin: PinItem) -> None:
        """Start or finish a wire between two pins."""
        if self._wire_start is None:
            self._wire_start = pin
            pin.set_highlight(True)
            return
        if pin is self._wire_start:
            pin.set_highlight(False)
            self._wire_start = None
            return
        start = self._wire_start
        start.set_highlight(False)
        self._wire_start = None
        self._window.create_wire(start, pin)

    def dragEnterEvent(self, event: QDragEnterEvent | None) -> None:
        """Accept drags carrying a node kind."""
        if event is None:
            return
        mime = event.mimeData()
        if mime is not None and mime.hasFormat(NODE_MIME):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event: Any) -> None:
        """Accept moves of node drags."""
        mime = event.mimeData()
        if mime is not None and mime.hasFormat(NODE_MIME):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event: QDropEvent | None) -> None:
        """Emit node_dropped with the kind and the scene position."""
        if event is None:
            return
        mime = event.mimeData()
        if mime is not None and mime.hasFormat(NODE_MIME):
            kind = bytes(mime.data(NODE_MIME)).decode("utf-8")
            point = self.mapToScene(event.position().toPoint())
            self.node_dropped.emit(kind, point.x(), point.y())
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def fit(self) -> None:
        """Fit all engineering items into the viewport (title block excluded)."""
        scene = self.scene()
        if scene is None:
            return
        title_block = getattr(self._window, "_title_block_item", None)
        rect = QRectF()
        for item in scene.items():
            if item is title_block:
                continue
            item_rect = item.sceneBoundingRect()
            rect = item_rect if rect.isEmpty() else rect.united(item_rect)
        if rect.isEmpty():
            return
        self.fitInView(rect.adjusted(-20.0, -20.0, 20.0, 20.0), Qt.AspectRatioMode.KeepAspectRatio)
        self.zoom_changed.emit(self.zoom_level())

    def zoom_level(self) -> float:
        """Return the current horizontal scale factor."""
        return self.transform().m11()

    @staticmethod
    def make_node_mime(kind: str) -> QMimeData:
        """Build the mime payload used by the palette drag."""
        mime = QMimeData()
        mime.setData(NODE_MIME, kind.encode("utf-8"))
        return mime
