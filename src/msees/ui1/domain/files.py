"""UI-1 file registry (CR-001 R5) — records of project files and operations.

Every import/export creates a record with role, format, revision, status and
timestamp. Status starts at NOT_VERIFIED; PASSED is only set with evidence.
Pure Python, no Qt.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

ROLE_SCHEMATIC = "Sơ đồ"
ROLE_IMPORT = "Nhập"
ROLE_IMPORT_CAD = "Nhập từ CAD"
ROLE_EXPORT = "Xuất"

STATUS_NOT_VERIFIED = "NOT_VERIFIED"


@dataclass
class FileRecord:
    """One file record in the project registry."""

    name: str
    role: str
    file_format: str
    revision: str = "A"
    status: str = STATUS_NOT_VERIFIED
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    source: str = ""


class FileRegistry:
    """In-memory registry of project files (one per project)."""

    def __init__(self, project_name: str = "Project_Moi") -> None:
        self.project_name = project_name
        self.records: list[FileRecord] = []

    def add(
        self,
        name: str,
        role: str,
        file_format: str,
        revision: str = "A",
        source: str = "",
    ) -> FileRecord:
        """Add a file record and return it."""
        record = FileRecord(
            name=name,
            role=role,
            file_format=file_format,
            revision=revision,
            source=source,
        )
        self.records.append(record)
        return record

    def filtered(
        self,
        include_import: bool = True,
        include_export: bool = True,
        include_schematic: bool = True,
    ) -> list[FileRecord]:
        """Return records filtered by role group."""
        result: list[FileRecord] = []
        for record in self.records:
            if record.role in (ROLE_IMPORT, ROLE_IMPORT_CAD) and not include_import:
                continue
            if record.role == ROLE_EXPORT and not include_export:
                continue
            if record.role == ROLE_SCHEMATIC and not include_schematic:
                continue
            result.append(record)
        return result
