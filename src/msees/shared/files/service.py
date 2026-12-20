"""SC-16 File Registry service (CR-001 · REQ-FILE-001..002; M24.FILE).

Registers files by role/format/revision and logs every import/export with
timestamp, source and validation result.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.files.models import FileRecord, ImportExportLog

FILE_ROLES = ("SCHEMATIC", "IMPORT", "CAD_IMPORT", "EXPORT")


class FileRegistryError(Exception):
    """Raised when a file registry operation violates a rule."""


class FileRegistryService:
    """File record and import/export log operations."""

    def register_file(
        self,
        session: Session,
        project_id: int,
        role: str,
        file_format: str,
        path: str,
        revision_id: int | None = None,
    ) -> FileRecord:
        """Register a project file (REQ-FILE-001)."""
        if role not in FILE_ROLES:
            raise FileRegistryError(f"Unknown file role: {role}")
        record = FileRecord(
            project_id=project_id,
            role=role,
            file_format=file_format,
            path=path,
            revision_id=revision_id,
        )
        session.add(record)
        session.flush()
        return record

    def log_operation(
        self,
        session: Session,
        project_id: int,
        operation: str,
        source: str,
        result: str,
    ) -> ImportExportLog:
        """Log an import or export operation (REQ-FILE-002)."""
        if operation not in ("IMPORT", "EXPORT"):
            raise FileRegistryError(f"Unknown operation: {operation}")
        entry = ImportExportLog(
            project_id=project_id,
            operation=operation,
            source=source,
            result=result,
            timestamp=datetime.now(UTC).isoformat(),
        )
        session.add(entry)
        session.flush()
        return entry

    def list_files(
        self, session: Session, project_id: int, role: str | None = None
    ) -> list[FileRecord]:
        """List files of *project_id*, optionally filtered by role."""
        stmt = select(FileRecord).where(FileRecord.project_id == project_id)
        if role is not None:
            stmt = stmt.where(FileRecord.role == role)
        return list(session.scalars(stmt.order_by(FileRecord.id)))

    def list_logs(self, session: Session, project_id: int) -> list[ImportExportLog]:
        """List import/export logs of *project_id*."""
        stmt = (
            select(ImportExportLog)
            .where(ImportExportLog.project_id == project_id)
            .order_by(ImportExportLog.id)
        )
        return list(session.scalars(stmt))
