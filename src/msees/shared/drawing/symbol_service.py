"""SC-06/SC-13 Symbol service (M07 · WP7.1-WP7.5).

Symbol definitions, instances, text styles, dimensions and the Layer
Manager. A SymbolDef change propagates to every instance because instances
reference the definition (REQ-FR-014). Unverified symbols are flagged
(REQ-FR-018).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.drawing.models import Layer, Sheet
from msees.shared.drawing.symbols import Dimension, SymbolDef, SymbolInstance, TextStyle


class SymbolError(Exception):
    """Raised when a symbol operation violates a rule."""


class SymbolService:
    """Symbol definition, instance and annotation operations."""

    def create_symbol_def(
        self,
        session: Session,
        name: str,
        category: str = "generic",
        geometry: str = "{}",
        verification_status: str = "UNVERIFIED",
    ) -> SymbolDef:
        """Create a symbol definition (UNVERIFIED by default)."""
        symbol_def = SymbolDef(
            name=name,
            category=category,
            geometry=geometry,
            verification_status=verification_status,
        )
        session.add(symbol_def)
        session.flush()
        return symbol_def

    def place_instance(
        self,
        session: Session,
        sheet: Sheet,
        symbol_def: SymbolDef,
        x: float,
        y: float,
        rotation: float = 0.0,
        device_ref: str | None = None,
    ) -> SymbolInstance:
        """Place a symbol instance on *sheet*."""
        instance = SymbolInstance(
            sheet_id=sheet.id,
            symbol_def=symbol_def,
            x=x,
            y=y,
            rotation=rotation,
            device_ref=device_ref,
        )
        session.add(instance)
        session.flush()
        return instance

    def update_symbol_def(
        self, session: Session, symbol_def: SymbolDef, geometry: str
    ) -> SymbolDef:
        """Update a definition; every instance sees the new geometry."""
        symbol_def.geometry = geometry
        session.flush()
        return symbol_def

    def list_instances(self, session: Session, sheet: Sheet) -> list[SymbolInstance]:
        """Return instances of *sheet* ordered by id."""
        stmt = (
            select(SymbolInstance)
            .where(SymbolInstance.sheet_id == sheet.id)
            .order_by(SymbolInstance.id)
        )
        return list(session.scalars(stmt))

    def create_text_style(
        self,
        session: Session,
        project_id: int,
        name: str,
        font: str = "Arial",
        height_mm: float = 2.5,
    ) -> TextStyle:
        """Create a text style."""
        style = TextStyle(project_id=project_id, name=name, font=font, height_mm=height_mm)
        session.add(style)
        session.flush()
        return style

    def add_dimension(
        self,
        session: Session,
        sheet: Sheet,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        text: str | None = None,
    ) -> Dimension:
        """Add a dimension annotation."""
        dimension = Dimension(sheet_id=sheet.id, x1=x1, y1=y1, x2=x2, y2=y2, text=text)
        session.add(dimension)
        session.flush()
        return dimension

    def set_layer_state(
        self,
        session: Session,
        layer: Layer,
        visible: bool | None = None,
        locked: bool | None = None,
    ) -> Layer:
        """Hide/show or lock/unlock a layer (Layer Manager)."""
        if visible is not None:
            layer.visible = visible
        if locked is not None:
            layer.locked = locked
        session.flush()
        return layer

    def unverified_symbols(self, session: Session) -> list[SymbolDef]:
        """Return symbol definitions that are not verified (REQ-FR-018)."""
        stmt = select(SymbolDef).where(SymbolDef.verification_status != "VERIFIED")
        return list(session.scalars(stmt))
