"""SC-13 Library Manager service (M03 · WP3.4, data level).

Manages library parts and their verification status (REQ-FR-018) and reports
devices that use unverified parts. Depends on SC-02 (Plan §12).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.devices.models import Device, Part, VerificationStatus


class LibraryService:
    """Library part management and verification-status queries."""

    def add_part(
        self,
        session: Session,
        part_number: str,
        name: str,
        category: str,
        verification_status: VerificationStatus = VerificationStatus.UNVERIFIED,
        source: str | None = None,
    ) -> Part:
        """Add a library part; defaults to UNVERIFIED (REQ-FR-018)."""
        part = Part(
            part_number=part_number,
            name=name,
            category=category,
            verification_status=verification_status.value,
            source=source,
        )
        session.add(part)
        session.flush()
        return part

    def find_part(self, session: Session, part_number: str) -> Part | None:
        """Return the part with *part_number* or None."""
        return session.scalar(select(Part).where(Part.part_number == part_number))

    def list_parts(self, session: Session, category: str | None = None) -> list[Part]:
        """Return library parts ordered by part number, optionally by category."""
        stmt = select(Part).order_by(Part.part_number)
        if category is not None:
            stmt = stmt.where(Part.category == category)
        return list(session.scalars(stmt))

    def devices_using_unverified_parts(self, session: Session, project_id: int) -> list[Device]:
        """Return devices of *project_id* linked to UNVERIFIED parts (REQ-FR-018)."""
        stmt = (
            select(Device)
            .join(Part, Device.part_id == Part.id)
            .where(
                Device.project_id == project_id,
                Part.verification_status == VerificationStatus.UNVERIFIED.value,
            )
            .order_by(Device.id)
        )
        return list(session.scalars(stmt))
