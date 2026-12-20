"""Interactive drag-and-drop topology editor (M08.S · CR-001 R1 UI).

Presentation layer: symbol palette (drag source), topology canvas (drop
target with movable symbol items, grid snap and wire mode) and the editor
window that wires everything to the services (SchematicEditorService,
CommandStack). The canvas holds no data; every change goes through services.
"""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import QMimeData, QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QDrag, QPainter, QPen
from PyQt6.QtWidgets import (
    QGraphicsItem,
    QGraphicsScene,
    QGraphicsView,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QSplitter,
    QToolBar,
)
from sqlalchemy.orm import Session

from msees.shared.devices.models import Device
from msees.shared.drawing.commands import CommandStack, MoveSymbolCommand
from msees.shared.drawing.models import Sheet
from msees.shared.drawing.schematic import SchematicEditorService, schematic_symbol_types
from msees.shared.drawing.symbol_service import SymbolService
from msees.shared.drawing.symbols import SymbolInstance
from msees.shared.endpoints.models import Endpoint
from msees.shared.project.service import ProjectHandle

SYMBOL_MIME = "application/x-msees-symbol"
GRID_MM = 10.0
SYMBOL_SIZE_MM = 40.0


class SymbolItem(QGraphicsItem):
    """A movable symbol box on the topology canvas (snaps to the grid)."""

    def __init__(
        self, symbol_name: str, instance_id: int | None = None, size: float = SYMBOL_SIZE_MM
    ) -> None:
        super().__init__()
        self.symbol_name = symbol_name
        self.instance_id = instance_id
        self._size = size
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

    def boundingRect(self) -> QRectF:
        """Return the item bounds in millimetres."""
        return QRectF(0.0, 0.0, self._size, self._size)

    def paint(self, painter: QPainter | None, option: Any, widget: Any = None) -> None:
        """Draw the symbol box with its name."""
        if painter is None:
            return
        painter.setPen(QPen(QColor("#e0e0e0")))
        painter.setBrush(QBrush(QColor("#2d4a6b")))
        painter.drawRect(QRectF(0.0, 0.0, self._size, self._size))
        painter.drawText(
            QRectF(0.0, 0.0, self._size, self._size),
            Qt.AlignmentFlag.AlignCenter,
            self.symbol_name,
        )

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:
        """Snap the position to the GRID_MM grid while moving."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            point: QPointF = value
            return QPointF(
                round(point.x() / GRID_MM) * GRID_MM,
                round(point.y() / GRID_MM) * GRID_MM,
            )
        return super().itemChange(change, value)


class SymbolPalette(QListWidget):
    """Drag source listing the schematic symbol types."""

    def __init__(self, symbols: tuple[str, ...] | None = None, parent: Any = None) -> None:
        super().__init__(parent)
        self.setDragEnabled(True)
        for name in symbols if symbols is not None else schematic_symbol_types():
            self.addItem(QListWidgetItem(name))

    def startDrag(self, supported_actions: Qt.DropAction) -> None:
        """Start a drag carrying the symbol name."""
        item = self.currentItem()
        if item is None:
            return
        mime = QMimeData()
        mime.setData(SYMBOL_MIME, item.text().encode("utf-8"))
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec(Qt.DropAction.CopyAction)


class TopologyCanvas(QGraphicsView):
    """Drop target: accepts symbol drops, moves items, draws wires in wire mode."""

    symbol_dropped = pyqtSignal(str, float, float, arguments=["symbol_name", "x", "y"])
    wire_requested = pyqtSignal(object, object, arguments=["item_a", "item_b"])
    symbol_moved = pyqtSignal(
        object,
        float,
        float,
        float,
        float,
        arguments=["item", "old_x", "old_y", "new_x", "new_y"],
    )

    def __init__(self, parent: Any = None) -> None:
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setAcceptDrops(True)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self._wire_mode = False
        self._wire_start: SymbolItem | None = None
        self._press_positions: dict[SymbolItem, QPointF] = {}

    def set_wire_mode(self, enabled: bool) -> None:
        """Enable or disable wire drawing mode."""
        self._wire_mode = enabled
        self._wire_start = None

    def add_symbol_item(
        self, symbol_name: str, x: float, y: float, instance_id: int | None = None
    ) -> SymbolItem:
        """Add a symbol item to the canvas."""
        item = SymbolItem(symbol_name, instance_id)
        item.setPos(x, y)
        self._scene.addItem(item)
        return item

    def symbol_items(self) -> list[SymbolItem]:
        """Return all symbol items on the canvas."""
        return [item for item in self._scene.items() if isinstance(item, SymbolItem)]

    def dragEnterEvent(self, event: Any) -> None:
        """Accept drags carrying a symbol name."""
        if event.mimeData().hasFormat(SYMBOL_MIME):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event: Any) -> None:
        """Accept moves of symbol drags."""
        if event.mimeData().hasFormat(SYMBOL_MIME):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event: Any) -> None:
        """Emit symbol_dropped with the scene position of the drop."""
        if event.mimeData().hasFormat(SYMBOL_MIME):
            name = bytes(event.mimeData().data(SYMBOL_MIME)).decode("utf-8")
            point = self.mapToScene(event.position().toPoint())
            self.symbol_dropped.emit(name, point.x(), point.y())
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def mousePressEvent(self, event: Any) -> None:
        """Handle wire-mode clicks and record positions for move detection."""
        if self._wire_mode and event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if isinstance(item, SymbolItem):
                if self._wire_start is None:
                    self._wire_start = item
                elif item is not self._wire_start:
                    self.wire_requested.emit(self._wire_start, item)
                    self._wire_start = None
                event.accept()
                return
        self._press_positions = {
            item: item.pos() for item in self.symbol_items() if item.isSelected()
        }
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: Any) -> None:
        """Emit symbol_moved for items whose position changed during the drag."""
        super().mouseReleaseEvent(event)
        if not self._wire_mode:
            for item, old_pos in self._press_positions.items():
                if item.pos() != old_pos:
                    self.symbol_moved.emit(
                        item, old_pos.x(), old_pos.y(), item.pos().x(), item.pos().y()
                    )
            self._press_positions = {}


class TopologyEditorWindow(QMainWindow):
    """Editor window: palette + canvas + undo/redo/wire toolbar, backed by services."""

    def __init__(self, handle: ProjectHandle, sheet: Sheet) -> None:
        super().__init__()
        self._handle = handle
        self._sheet = sheet
        self._editor = SchematicEditorService()
        self._stack = CommandStack()
        self.setWindowTitle("MS EES — Topology Editor (drag & drop)")
        self.resize(1100, 720)
        self._palette = SymbolPalette()
        self._canvas = TopologyCanvas()
        self._canvas.symbol_dropped.connect(self._on_symbol_dropped)
        self._canvas.wire_requested.connect(self._on_wire_requested)
        self._canvas.symbol_moved.connect(self._on_symbol_moved)
        toolbar = QToolBar("Edit")
        undo_action = toolbar.addAction("Undo")
        if undo_action is not None:
            undo_action.triggered.connect(self._undo)
        redo_action = toolbar.addAction("Redo")
        if redo_action is not None:
            redo_action.triggered.connect(self._redo)
        wire_action = toolbar.addAction("Wire mode")
        if wire_action is not None:
            wire_action.setCheckable(True)
            wire_action.toggled.connect(self._canvas.set_wire_mode)
        self.addToolBar(toolbar)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._palette)
        splitter.addWidget(self._canvas)
        self.setCentralWidget(splitter)
        self._load_existing()

    @property
    def canvas(self) -> TopologyCanvas:
        """Return the topology canvas."""
        return self._canvas

    def _session(self) -> Session:
        return self._handle.session

    def _status(self, message: str) -> None:
        """Show a message in the status bar when it exists."""
        bar = self.statusBar()
        if bar is not None:
            bar.showMessage(message)

    def _load_existing(self) -> None:
        """Render symbol instances already stored for the sheet."""
        for instance in SymbolService().list_instances(self._session(), self._sheet):
            self._canvas.add_symbol_item(
                instance.symbol_def.name, instance.x, instance.y, instance.id
            )

    def _on_symbol_dropped(self, symbol_name: str, x: float, y: float) -> None:
        """Create a symbol instance in the database and render it."""
        instance = self._editor.drop_symbol(self._session(), self._sheet, symbol_name, x, y)
        self._session().commit()
        self._canvas.add_symbol_item(symbol_name, instance.x, instance.y, instance.id)
        self._status(f"Dropped {symbol_name} at ({x:.0f}, {y:.0f}) mm")

    def _resolve_endpoint(self, item: SymbolItem) -> Endpoint | None:
        """Resolve the first pin endpoint of the device linked to *item*."""
        if item.instance_id is None:
            return None
        instance = self._session().get(SymbolInstance, item.instance_id)
        if instance is None or instance.device_ref is None:
            return None
        if not instance.device_ref.startswith("device:"):
            return None
        device_id = int(instance.device_ref.split(":", 1)[1])
        device = self._session().get(Device, device_id)
        if device is None:
            return None
        for connector in device.connectors:
            for pin in connector.pins:
                if pin.endpoint is not None:
                    return pin.endpoint
        return None

    def _on_wire_requested(self, item_a: SymbolItem, item_b: SymbolItem) -> None:
        """Create an endpoint-based connection between two symbol items."""
        endpoint_a = self._resolve_endpoint(item_a)
        endpoint_b = self._resolve_endpoint(item_b)
        if endpoint_a is None or endpoint_b is None:
            self._status("Cannot draw wire: symbol has no linked device pin")
            return
        net_name = f"N-{item_a.symbol_name}-{item_b.symbol_name}-{item_a.instance_id}"
        connection_id = self._editor.draw_wire(
            self._session(), self._handle.project_id, net_name, endpoint_a, endpoint_b
        )
        self._session().commit()
        self._status(f"Wire created (connection {connection_id})")

    def _on_symbol_moved(
        self, item: SymbolItem, old_x: float, old_y: float, new_x: float, new_y: float
    ) -> None:
        """Persist a symbol move through the undo/redo stack."""
        if item.instance_id is None:
            return
        instance = self._session().get(SymbolInstance, item.instance_id)
        if instance is None:
            return
        self._stack.execute(
            MoveSymbolCommand(self._session(), instance, old_x, old_y, new_x, new_y)
        )
        self._session().commit()
        self._status(f"Moved {item.symbol_name} to ({new_x:.0f}, {new_y:.0f}) mm")

    def _sync_canvas_from_db(self) -> None:
        """Update canvas item positions from the database after undo/redo."""
        for item in self._canvas.symbol_items():
            if item.instance_id is None:
                continue
            instance = self._session().get(SymbolInstance, item.instance_id)
            if instance is not None:
                item.setPos(instance.x, instance.y)

    def _undo(self) -> None:
        """Undo the last command and sync the canvas."""
        if self._stack.undo():
            self._session().commit()
            self._sync_canvas_from_db()
            self._status("Undo")
        else:
            self._status("Nothing to undo")

    def _redo(self) -> None:
        """Redo the last undone command and sync the canvas."""
        if self._stack.redo():
            self._session().commit()
            self._sync_canvas_from_db()
            self._status("Redo")
        else:
            self._status("Nothing to redo")
