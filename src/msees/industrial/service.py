"""Industrial services and rules (M20-M23 · IN-01..IN-08).

Schematic sheets, PLC/IO with channel conflict detection, terminal plan,
cabinet 2D placement with clearance check, 3D placement (pure Python;
OCC integration NOT_VERIFIED — OD-015 open) and cabinet manufacturing lists.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.industrial.models import (
    Cabinet,
    ClearanceResult,
    CrossReference,
    CutItem,
    DrillingItem,
    Duct,
    FieldDevice,
    IoChannel,
    Jumper,
    LabelItem,
    PlacedDevice,
    PlcModule,
    Rail,
    SchematicSheet,
    TerminalPlanItem,
    TerminalStrip,
)
from msees.shared.validation.engine import Finding, Severity


class IndustrialError(Exception):
    """Raised when an industrial operation violates a rule."""


class SchematicService:
    """Schematic sheet and cross-reference operations (M20)."""

    def create_sheet(
        self, session: Session, project_id: int, sheet_id: int, name: str
    ) -> SchematicSheet:
        """Create a schematic sheet."""
        sheet = SchematicSheet(project_id=project_id, sheet_id=sheet_id, name=name)
        session.add(sheet)
        session.flush()
        return sheet

    def add_cross_reference(
        self, session: Session, project_id: int, from_ref: str, to_ref: str
    ) -> CrossReference:
        """Add a cross-reference between sheets."""
        reference = CrossReference(project_id=project_id, from_ref=from_ref, to_ref=to_ref)
        session.add(reference)
        session.flush()
        return reference


class PlcService:
    """PLC/IO and terminal engineering operations (M21)."""

    def create_module(self, session: Session, project_id: int, name: str) -> PlcModule:
        """Create a PLC module."""
        module = PlcModule(project_id=project_id, name=name)
        session.add(module)
        session.flush()
        return module

    def add_channel(
        self,
        session: Session,
        module: PlcModule,
        name: str,
        field_device_ref: str | None = None,
        terminal_ref: str | None = None,
    ) -> IoChannel:
        """Add an IO channel; a channel can only be assigned once (REQ-FR-011)."""
        existing = session.scalar(
            select(IoChannel).where(IoChannel.module_id == module.id, IoChannel.name == name)
        )
        if existing is not None:
            raise IndustrialError(f"Channel {name} already exists on module {module.name}")
        channel = IoChannel(
            module=module,
            name=name,
            field_device_ref=field_device_ref,
            terminal_ref=terminal_ref,
        )
        session.add(channel)
        session.flush()
        return channel

    def create_field_device(self, session: Session, project_id: int, name: str) -> FieldDevice:
        """Create a field device."""
        device = FieldDevice(project_id=project_id, name=name)
        session.add(device)
        session.flush()
        return device

    def create_terminal_strip(self, session: Session, project_id: int, name: str) -> TerminalStrip:
        """Create a terminal strip."""
        strip = TerminalStrip(project_id=project_id, name=name)
        session.add(strip)
        session.flush()
        return strip

    def add_jumper(
        self, session: Session, project_id: int, from_terminal_ref: str, to_terminal_ref: str
    ) -> Jumper:
        """Add a jumper between two terminals."""
        jumper = Jumper(
            project_id=project_id,
            from_terminal_ref=from_terminal_ref,
            to_terminal_ref=to_terminal_ref,
        )
        session.add(jumper)
        session.flush()
        return jumper

    def add_terminal_plan_item(
        self,
        session: Session,
        project_id: int,
        strip_name: str,
        terminal_name: str,
        wire_ref: str | None = None,
    ) -> TerminalPlanItem:
        """Add a terminal plan line (each terminal appears once, REQ-MFG-004)."""
        existing = session.scalar(
            select(TerminalPlanItem).where(
                TerminalPlanItem.project_id == project_id,
                TerminalPlanItem.strip_name == strip_name,
                TerminalPlanItem.terminal_name == terminal_name,
            )
        )
        if existing is not None:
            raise IndustrialError(f"Terminal {strip_name}.{terminal_name} already in plan")
        item = TerminalPlanItem(
            project_id=project_id,
            strip_name=strip_name,
            terminal_name=terminal_name,
            wire_ref=wire_ref,
        )
        session.add(item)
        session.flush()
        return item


class CabinetService:
    """Cabinet, placement, clearance and manufacturing operations (M22-M23)."""

    def create_cabinet(
        self,
        session: Session,
        project_id: int,
        name: str,
        width_mm: float = 600.0,
        height_mm: float = 800.0,
        depth_mm: float = 250.0,
    ) -> Cabinet:
        """Create a cabinet."""
        cabinet = Cabinet(
            project_id=project_id,
            name=name,
            width_mm=width_mm,
            height_mm=height_mm,
            depth_mm=depth_mm,
        )
        session.add(cabinet)
        session.flush()
        return cabinet

    def add_rail(
        self, session: Session, cabinet: Cabinet, name: str, length_mm: float, y_mm: float
    ) -> Rail:
        """Add a DIN rail."""
        rail = Rail(cabinet_id=cabinet.id, name=name, length_mm=length_mm, y_mm=y_mm)
        session.add(rail)
        session.flush()
        return rail

    def add_duct(self, session: Session, cabinet: Cabinet, name: str, length_mm: float) -> Duct:
        """Add a cable duct."""
        duct = Duct(cabinet_id=cabinet.id, name=name, length_mm=length_mm)
        session.add(duct)
        session.flush()
        return duct

    def place_device(
        self,
        session: Session,
        cabinet: Cabinet,
        device_ref: str,
        x_mm: float,
        y_mm: float,
        width_mm: float,
        height_mm: float,
        z_mm: float = 0.0,
        depth_mm: float = 0.0,
    ) -> PlacedDevice:
        """Place a device in the cabinet (2D/3D)."""
        placed = PlacedDevice(
            cabinet_id=cabinet.id,
            device_ref=device_ref,
            x_mm=x_mm,
            y_mm=y_mm,
            z_mm=z_mm,
            width_mm=width_mm,
            height_mm=height_mm,
            depth_mm=depth_mm,
        )
        session.add(placed)
        session.flush()
        return placed

    def check_clearance(
        self, session: Session, cabinet: Cabinet, min_clearance_mm: float = 0.0
    ) -> list[ClearanceResult]:
        """Check pairwise clearance between placed devices (REQ-FR-012)."""
        devices = session.scalars(
            select(PlacedDevice).where(PlacedDevice.cabinet_id == cabinet.id)
        ).all()
        results: list[ClearanceResult] = []
        for index, device_a in enumerate(devices):
            for device_b in devices[index + 1 :]:
                gap_x = max(
                    device_b.x_mm - (device_a.x_mm + device_a.width_mm),
                    device_a.x_mm - (device_b.x_mm + device_b.width_mm),
                )
                gap_y = max(
                    device_b.y_mm - (device_a.y_mm + device_a.height_mm),
                    device_a.y_mm - (device_b.y_mm + device_b.height_mm),
                )
                clearance = max(gap_x, gap_y)
                status = "OK" if clearance >= min_clearance_mm else "COLLISION"
                result = ClearanceResult(
                    cabinet_id=cabinet.id,
                    device_a_ref=device_a.device_ref,
                    device_b_ref=device_b.device_ref,
                    clearance_mm=clearance,
                    status=status,
                )
                session.add(result)
                results.append(result)
        session.flush()
        return results

    def add_drilling_item(
        self,
        session: Session,
        project_id: int,
        device_ref: str,
        x_mm: float,
        y_mm: float,
        diameter_mm: float,
    ) -> DrillingItem:
        """Add a drilling plan item."""
        item = DrillingItem(
            project_id=project_id,
            device_ref=device_ref,
            x_mm=x_mm,
            y_mm=y_mm,
            diameter_mm=diameter_mm,
        )
        session.add(item)
        session.flush()
        return item

    def add_cut_item(
        self, session: Session, project_id: int, item_kind: str, name: str, length_mm: float
    ) -> CutItem:
        """Add a rail/duct cutting list item."""
        item = CutItem(project_id=project_id, item_kind=item_kind, name=name, length_mm=length_mm)
        session.add(item)
        session.flush()
        return item

    def add_label_item(
        self, session: Session, project_id: int, target_ref: str, text: str
    ) -> LabelItem:
        """Add a label list item."""
        item = LabelItem(project_id=project_id, target_ref=target_ref, text=text)
        session.add(item)
        session.flush()
        return item


@dataclass
class IndustrialModel:
    """Model wrapper passed to industrial rules."""

    session: Session
    project_id: int


class IoChannelConflictRule:
    """IO-001: IO channel without field device or terminal (WARNING, REQ-FR-011)."""

    rule_id = "IO-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to IndustrialModel only."""
        return model_type is IndustrialModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one WARNING per incomplete IO channel."""
        industrial_model: IndustrialModel = model
        findings: list[Finding] = []
        for channel in industrial_model.session.scalars(select(IoChannel)).all():
            if channel.field_device_ref is None or channel.terminal_ref is None:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        self.rule_id,
                        f"IO channel {channel.name} missing field device or terminal",
                        self.rule_id,
                        object_ref=f"io_channel:{channel.id}",
                    )
                )
        return findings
