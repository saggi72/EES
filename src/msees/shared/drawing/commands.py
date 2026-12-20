"""SC-06 Drawing commands (M08 · WP8.1-WP8.4).

Command stack with undo/redo (REQ-FR-013: >= 100 steps). Commands operate on
the Drawing Model only; connectivity is never touched (REQ-ENG-002).
"""

from __future__ import annotations

import json
from typing import Any, Protocol

from sqlalchemy.orm import Session

from msees.shared.drawing.models import DrawingEntity
from msees.shared.drawing.symbols import SymbolInstance


class Command(Protocol):
    """A reversible drawing command."""

    def execute(self) -> None:
        """Apply the command."""

    def undo(self) -> None:
        """Revert the command."""


class MoveSymbolCommand:
    """Move a symbol instance to a new position (undo restores the old one)."""

    def __init__(
        self,
        session: Session,
        instance: SymbolInstance,
        old_x: float,
        old_y: float,
        new_x: float,
        new_y: float,
    ) -> None:
        self._session = session
        self._instance = instance
        self._old_x = old_x
        self._old_y = old_y
        self._new_x = new_x
        self._new_y = new_y

    def execute(self) -> None:
        """Set the instance position to the new coordinates."""
        self._instance.x = self._new_x
        self._instance.y = self._new_y
        self._session.flush()

    def undo(self) -> None:
        """Restore the previous position."""
        self._instance.x = self._old_x
        self._instance.y = self._old_y
        self._session.flush()


class MoveEntityCommand:
    """Move an entity by (dx, dy) millimetres."""

    def __init__(self, session: Session, entity: DrawingEntity, dx: float, dy: float) -> None:
        self._session = session
        self._entity = entity
        self._dx = dx
        self._dy = dy
        self._before: str | None = None

    def execute(self) -> None:
        """Translate the entity geometry."""
        self._before = self._entity.geometry
        geometry = json.loads(self._entity.geometry)
        entity_type = self._entity.entity_type
        if entity_type == "LINE":
            geometry["x1"] += self._dx
            geometry["y1"] += self._dy
            geometry["x2"] += self._dx
            geometry["y2"] += self._dy
        elif entity_type == "POLYLINE":
            geometry["points"] = [[x + self._dx, y + self._dy] for x, y in geometry["points"]]
        elif entity_type in ("ARC", "CIRCLE"):
            geometry["cx"] += self._dx
            geometry["cy"] += self._dy
        elif entity_type == "TEXT":
            geometry["x"] += self._dx
            geometry["y"] += self._dy
        self._entity.geometry = json.dumps(geometry)
        self._session.flush()

    def undo(self) -> None:
        """Restore the previous geometry."""
        if self._before is not None:
            self._entity.geometry = self._before
            self._session.flush()


class DeleteEntityCommand:
    """Delete an entity (undo re-inserts it with the same id)."""

    def __init__(self, session: Session, entity: DrawingEntity) -> None:
        self._session = session
        self._entity = entity
        self._snapshot: dict[str, Any] | None = None

    def execute(self) -> None:
        """Delete the entity, keeping a snapshot for undo."""
        self._snapshot = {
            "id": self._entity.id,
            "sheet_id": self._entity.sheet_id,
            "layer_id": self._entity.layer_id,
            "entity_type": self._entity.entity_type,
            "geometry": self._entity.geometry,
            "engineering_ref": self._entity.engineering_ref,
        }
        self._session.delete(self._entity)
        self._session.flush()

    def undo(self) -> None:
        """Re-insert the entity from the snapshot."""
        if self._snapshot is None:
            return
        restored = DrawingEntity(**self._snapshot)
        self._session.add(restored)
        self._session.flush()


class CommandStack:
    """Undo/redo stack (REQ-FR-013: >= 100 steps)."""

    def __init__(self, limit: int = 500) -> None:
        self._undo: list[Command] = []
        self._redo: list[Command] = []
        self._limit = limit

    def execute(self, command: Command) -> None:
        """Execute a command and push it on the undo stack."""
        command.execute()
        self._undo.append(command)
        if len(self._undo) > self._limit:
            self._undo.pop(0)
        self._redo.clear()

    def undo(self) -> bool:
        """Undo the last command; return False when nothing to undo."""
        if not self._undo:
            return False
        command = self._undo.pop()
        command.undo()
        self._redo.append(command)
        return True

    def redo(self) -> bool:
        """Redo the last undone command; return False when nothing to redo."""
        if not self._redo:
            return False
        command = self._redo.pop()
        command.execute()
        self._undo.append(command)
        return True

    def undo_depth(self) -> int:
        """Return the number of undoable commands."""
        return len(self._undo)
