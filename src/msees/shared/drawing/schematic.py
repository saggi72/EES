"""SC-14 Schematic Editor service (CR-001 · REQ-SCH-001..005; M08.S).

Drop-and-place schematic editing: ECU, connector, splice, fuse, mass and
cross-reference symbols; wire drawing between pins creates endpoint-based
connections; layout changes never change connectivity (REQ-SCH-004).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from msees.shared.connectivity.service import ConnectivityService
from msees.shared.drawing.models import Sheet
from msees.shared.drawing.symbol_service import SymbolService
from msees.shared.drawing.symbols import SymbolDef, SymbolInstance
from msees.shared.endpoints.models import Endpoint

SCHEMATIC_SYMBOLS = ("ECU", "CONNECTOR", "SPLICE", "FUSE", "MASS", "CROSS_REF")


class SchematicError(Exception):
    """Raised when a schematic operation violates a rule."""


@dataclass
class SchematicModel:
    """Model wrapper passed to schematic rules."""

    session: Session
    project_id: int


class SchematicEditorService:
    """Schematic editor operations (drop-and-place, wire, cross-reference)."""

    def ensure_symbol_defs(self, session: Session) -> dict[str, SymbolDef]:
        """Create the six schematic symbol definitions if missing."""
        symbols = SymbolService()
        existing = {symbol.name: symbol for symbol in symbols.unverified_symbols(session)}
        result: dict[str, SymbolDef] = {}
        for name in SCHEMATIC_SYMBOLS:
            if name in existing:
                result[name] = existing[name]
            else:
                result[name] = symbols.create_symbol_def(session, name, category="schematic")
        return result

    def drop_symbol(
        self,
        session: Session,
        sheet: Sheet,
        symbol_name: str,
        x: float,
        y: float,
        device_ref: str | None = None,
    ) -> SymbolInstance:
        """Drop a schematic symbol on the sheet (REQ-SCH-001)."""
        if symbol_name not in SCHEMATIC_SYMBOLS:
            raise SchematicError(f"Unknown schematic symbol: {symbol_name}")
        defs = self.ensure_symbol_defs(session)
        return SymbolService().place_instance(
            session, sheet, defs[symbol_name], x, y, device_ref=device_ref
        )

    def draw_wire(
        self,
        session: Session,
        project_id: int,
        net_name: str,
        endpoint_a: Endpoint,
        endpoint_b: Endpoint,
    ) -> int:
        """Draw a wire between two pins, creating an endpoint-based connection (REQ-SCH-002)."""
        connectivity = ConnectivityService()
        net = connectivity.create_net(session, project_id, net_name)
        connection = connectivity.connect(session, net, endpoint_a, endpoint_b)
        return connection.id

    def add_cross_reference(
        self,
        session: Session,
        sheet: Sheet,
        x: float,
        y: float,
        target_ref: str,
    ) -> SymbolInstance:
        """Place a cross-reference to another ECU (REQ-SCH-003)."""
        defs = self.ensure_symbol_defs(session)
        return SymbolService().place_instance(
            session, sheet, defs["CROSS_REF"], x, y, device_ref=target_ref
        )

    def move_instance(
        self, session: Session, instance: SymbolInstance, x: float, y: float
    ) -> SymbolInstance:
        """Move a symbol instance; connectivity is untouched (REQ-SCH-004)."""
        instance.x = x
        instance.y = y
        session.flush()
        return instance


def schematic_symbol_types() -> tuple[str, ...]:
    """Return the supported schematic symbol types."""
    return SCHEMATIC_SYMBOLS


def instance_layout(instances: list[SymbolInstance]) -> list[dict[str, Any]]:
    """Return a serialisable layout snapshot (for comparison tests)."""
    return [
        {"id": instance.id, "symbol": instance.symbol_def.name, "x": instance.x, "y": instance.y}
        for instance in instances
    ]
