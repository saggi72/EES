"""SC-16 File Registry models (CR-001 · REQ-FILE-001..002; M24.FILE).

FileRecord tracks files by role, format, revision and verification status;
ImportExportLog records every import/export with timestamp, source and
validation result (ADR-019: DB table + export manifest).
"""

from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from msees.persistence.base import Base


class FileRecord(Base):
    """A project file record (REQ-FILE-001)."""

    __tablename__ = "file_record"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    role: Mapped[str] = mapped_column(String(20))
    file_format: Mapped[str] = mapped_column(String(20))
    path: Mapped[str] = mapped_column(String(500))
    revision_id: Mapped[int | None] = mapped_column(
        ForeignKey("revision.id", ondelete="SET NULL"), default=None
    )
    verification_status: Mapped[str] = mapped_column(String(20), default="NOT_VERIFIED")


class ImportExportLog(Base):
    """A log entry for one import or export (REQ-FILE-002)."""

    __tablename__ = "import_export_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    operation: Mapped[str] = mapped_column(String(10))
    source: Mapped[str] = mapped_column(String(500))
    result: Mapped[str] = mapped_column(String(20))
    timestamp: Mapped[str] = mapped_column(String(40))
