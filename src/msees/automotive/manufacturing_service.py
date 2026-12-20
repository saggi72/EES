"""Manufacturing services (M16-M18 · AU-09).

Creates manufacturing items with traceability (item -> engineering ref ->
revision), cut/processing lists, BOM (grouped by part number), instructions
and inspection items. Manufacturing output defaults to NOT_VERIFIED
(REQ-MFG-006).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.automotive.manufacturing_models import (
    BomItem,
    CutListItem,
    InspectionItem,
    Instruction,
    ManufacturingItem,
    ProcessingItem,
    VerificationRecord,
)
from msees.shared.devices.models import Device
from msees.shared.wires.models import Wire


class ManufacturingService:
    """Manufacturing data operations."""

    def create_item(
        self,
        session: Session,
        project_id: int,
        item_type: str,
        engineering_ref: str,
        revision_id: int | None = None,
    ) -> ManufacturingItem:
        """Create a manufacturing item (NOT_VERIFIED by default)."""
        item = ManufacturingItem(
            project_id=project_id,
            item_type=item_type,
            engineering_ref=engineering_ref,
            revision_id=revision_id,
        )
        session.add(item)
        session.flush()
        return item

    def create_verification_record(
        self,
        session: Session,
        project_id: int,
        revision_id: int | None = None,
        profile: str = "default",
        machine: str | None = None,
    ) -> VerificationRecord:
        """Create a verification record (NOT_VERIFIED by default)."""
        record = VerificationRecord(
            project_id=project_id,
            revision_id=revision_id,
            profile=profile,
            machine=machine,
        )
        session.add(record)
        session.flush()
        return record

    def add_cut_item(
        self, session: Session, project_id: int, wire: Wire, length_mm: float | None = None
    ) -> CutListItem:
        """Add a wire to the cut list."""
        item = CutListItem(project_id=project_id, wire_id=wire.id, length_mm=length_mm, quantity=1)
        session.add(item)
        session.flush()
        return item

    def add_processing_item(
        self,
        session: Session,
        project_id: int,
        wire: Wire,
        process_type: str,
        end: str = "A",
        value_mm: float | None = None,
    ) -> ProcessingItem:
        """Add a strip/seal/crimp processing item."""
        item = ProcessingItem(
            project_id=project_id,
            wire_id=wire.id,
            process_type=process_type,
            end=end,
            value_mm=value_mm,
        )
        session.add(item)
        session.flush()
        return item

    def build_bom(self, session: Session, project_id: int) -> list[BomItem]:
        """Build a BOM grouped by part number from devices (REQ-FR-017)."""
        counts: dict[str, int] = {}
        devices = session.scalars(select(Device).where(Device.project_id == project_id)).all()
        for device in devices:
            part_number = device.part.part_number if device.part else f"UNKNOWN-{device.id}"
            counts[part_number] = counts.get(part_number, 0) + 1
        items: list[BomItem] = []
        for part_number, quantity in sorted(counts.items()):
            item = BomItem(project_id=project_id, part_number=part_number, quantity=quantity)
            session.add(item)
            items.append(item)
        session.flush()
        return items

    def add_instruction(
        self, session: Session, project_id: int, step_number: int, text: str
    ) -> Instruction:
        """Add an assembly instruction step."""
        instruction = Instruction(project_id=project_id, step_number=step_number, text=text)
        session.add(instruction)
        session.flush()
        return instruction

    def add_inspection_item(
        self, session: Session, project_id: int, check_text: str
    ) -> InspectionItem:
        """Add an inspection checklist item."""
        item = InspectionItem(project_id=project_id, check_text=check_text)
        session.add(item)
        session.flush()
        return item
