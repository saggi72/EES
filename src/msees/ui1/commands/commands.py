"""UI-1 undo/redo commands (F8) — every user action is reversible.

Commands call the window's model-level methods (insert_node, remove_node,
insert_wire, remove_wire, set_node_position, set_wire_field, set_wire_bend)
so undo/redo never touches Qt items directly.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtGui import QUndoCommand

from msees.ui1.domain.model import ConnectorPair, Node, Wire

if TYPE_CHECKING:
    from msees.ui1.ui.window import MainWindow


class AddNodeCommand(QUndoCommand):
    """Drop a node onto the canvas."""

    def __init__(self, window: MainWindow, node: Node, x: float, y: float) -> None:
        super().__init__("Thả nút")
        self._window = window
        self._node = node
        self._x = x
        self._y = y

    def redo(self) -> None:
        """Insert the node at its position."""
        self._window.insert_node(self._node, self._x, self._y)

    def undo(self) -> None:
        """Remove the node (and its wires)."""
        self._window.remove_node(self._node.id)


class MoveNodeCommand(QUndoCommand):
    """Move a node to a new position."""

    def __init__(
        self,
        window: MainWindow,
        node_id: str,
        old: tuple[float, float],
        new: tuple[float, float],
    ) -> None:
        super().__init__("Di chuyển nút")
        self._window = window
        self._node_id = node_id
        self._old = old
        self._new = new

    def redo(self) -> None:
        """Set the new position."""
        self._window.set_node_position(self._node_id, *self._new)

    def undo(self) -> None:
        """Restore the old position."""
        self._window.set_node_position(self._node_id, *self._old)


class AddWireCommand(QUndoCommand):
    """Connect two pins with a wire."""

    def __init__(self, window: MainWindow, wire: Wire) -> None:
        super().__init__("Nối dây")
        self._window = window
        self._wire = wire

    def redo(self) -> None:
        """Insert the wire."""
        self._window.insert_wire(self._wire)

    def undo(self) -> None:
        """Remove the wire."""
        self._window.remove_wire(self._wire.id)


class AddConnectorPairCommand(QUndoCommand):
    """Mate two connector halves pin-to-pin (F-B)."""

    def __init__(self, window: MainWindow, pair: ConnectorPair) -> None:
        super().__init__("Nối cặp connector")
        self._window = window
        self._pair = pair

    def redo(self) -> None:
        """Insert the connector pair."""
        self._window.insert_connector_pair(self._pair)

    def undo(self) -> None:
        """Remove the connector pair."""
        self._window.remove_connector_pair(self._pair.id)


class DeleteSelectionCommand(QUndoCommand):
    """Delete selected nodes and wires, restorable on undo."""

    def __init__(
        self,
        window: MainWindow,
        nodes: list[tuple[Node, float, float]],
        wires: list[Wire],
        pairs: list[ConnectorPair] | None = None,
        bends: dict[str, float] | None = None,
    ) -> None:
        super().__init__("Xoá đối tượng")
        self._window = window
        self._nodes = nodes
        self._wires = wires
        self._pairs = pairs or []
        self._bends = bends or {}

    def redo(self) -> None:
        """Remove wires first, then nodes (their pairs go with them)."""
        for wire in self._wires:
            self._window.remove_wire(wire.id)
        for node, _, _ in self._nodes:
            self._window.remove_node(node.id)

    def undo(self) -> None:
        """Re-insert nodes first, then their pairs, then wires with their bends."""
        for node, x, y in self._nodes:
            self._window.insert_node(node, x, y)
        for pair in self._pairs:
            self._window.insert_connector_pair(pair)
        for wire in self._wires:
            self._window.insert_wire(wire)
            bend = self._bends.get(wire.id)
            if bend is not None:
                self._window.set_wire_bend(wire.id, bend)


class DuplicateNodeCommand(QUndoCommand):
    """Duplicate a node at the nearest free position."""

    def __init__(self, window: MainWindow, node: Node, x: float, y: float) -> None:
        super().__init__("Nhân đôi nút")
        self._window = window
        self._node = node
        self._x = x
        self._y = y

    def redo(self) -> None:
        """Insert the clone."""
        self._window.insert_node(self._node, self._x, self._y)

    def undo(self) -> None:
        """Remove the clone."""
        self._window.remove_node(self._node.id)


class EditWireFieldCommand(QUndoCommand):
    """Edit one wire attribute (label follows automatically)."""

    def __init__(self, window: MainWindow, wire_id: str, field: str, old: str, new: str) -> None:
        super().__init__("Sửa thuộc tính dây")
        self._window = window
        self._wire_id = wire_id
        self._field = field
        self._old = old
        self._new = new

    def redo(self) -> None:
        """Apply the new value."""
        self._window.set_wire_field(self._wire_id, self._field, self._new)

    def undo(self) -> None:
        """Restore the old value."""
        self._window.set_wire_field(self._wire_id, self._field, self._old)


class EditNodeNameCommand(QUndoCommand):
    """Rename a node."""

    def __init__(self, window: MainWindow, node_id: str, old: str, new: str) -> None:
        super().__init__("Đổi tên nút")
        self._window = window
        self._node_id = node_id
        self._old = old
        self._new = new

    def redo(self) -> None:
        """Apply the new name."""
        self._window.set_node_name(self._node_id, self._new)

    def undo(self) -> None:
        """Restore the old name."""
        self._window.set_node_name(self._node_id, self._old)


class SetWireBendCommand(QUndoCommand):
    """Adjust the bend point (mid_x) of a wire."""

    def __init__(
        self, window: MainWindow, wire_id: str, old: float | None, new: float | None
    ) -> None:
        super().__init__("Chỉnh điểm uốn")
        self._window = window
        self._wire_id = wire_id
        self._old = old
        self._new = new

    def redo(self) -> None:
        """Apply the new bend point."""
        self._window.set_wire_bend(self._wire_id, self._new)

    def undo(self) -> None:
        """Restore the old bend point."""
        self._window.set_wire_bend(self._wire_id, self._old)


class PasteCommand(QUndoCommand):
    """Paste copied nodes and the wires between them."""

    def __init__(
        self,
        window: MainWindow,
        nodes: list[tuple[Node, float, float]],
        wires: list[Wire],
    ) -> None:
        super().__init__("Dán")
        self._window = window
        self._nodes = nodes
        self._wires = wires

    def redo(self) -> None:
        """Insert nodes first, then wires."""
        for node, x, y in self._nodes:
            self._window.insert_node(node, x, y)
        for wire in self._wires:
            self._window.insert_wire(wire)

    def undo(self) -> None:
        """Remove wires first, then nodes."""
        for wire in self._wires:
            self._window.remove_wire(wire.id)
        for node, _, _ in self._nodes:
            self._window.remove_node(node.id)


class SetNodeLockedCommand(QUndoCommand):
    """Lock or unlock a node (locked nodes cannot be moved or deleted)."""

    def __init__(self, window: MainWindow, node_id: str, locked: bool) -> None:
        super().__init__("Khoá nút" if locked else "Mở khoá nút")
        self._window = window
        self._node_id = node_id
        self._locked = locked

    def redo(self) -> None:
        """Apply the lock state."""
        self._window.set_node_locked(self._node_id, self._locked)

    def undo(self) -> None:
        """Restore the previous lock state."""
        self._window.set_node_locked(self._node_id, not self._locked)


class SetNodeLayerCommand(QUndoCommand):
    """Move a node to another drawing layer."""

    def __init__(self, window: MainWindow, node_id: str, old: str, new: str) -> None:
        super().__init__("Đổi layer nút")
        self._window = window
        self._node_id = node_id
        self._old = old
        self._new = new

    def redo(self) -> None:
        """Apply the new layer."""
        self._window.set_node_layer(self._node_id, self._new)

    def undo(self) -> None:
        """Restore the old layer."""
        self._window.set_node_layer(self._node_id, self._old)


class AlignNodesCommand(QUndoCommand):
    """Move several nodes at once (alignment, auto-layout)."""

    def __init__(
        self,
        window: MainWindow,
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]],
        text: str = "Căn chỉnh",
    ) -> None:
        super().__init__(text)
        self._window = window
        self._moves = moves

    def redo(self) -> None:
        """Apply every new position."""
        for node_id, _, new in self._moves:
            self._window.set_node_position(node_id, *new)

    def undo(self) -> None:
        """Restore every old position."""
        for node_id, old, _ in self._moves:
            self._window.set_node_position(node_id, *old)
