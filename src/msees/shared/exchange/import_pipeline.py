"""SC-10 Data Exchange — import pipeline (M09.1 · WP9.1.1-WP9.1.3).

Ten-step pipeline (Plan §15.2): format detection, field mapping, preview,
schema validation, reference validation, engineering validation, duplicate
handling, transactional import, import report, rollback/recovery.

Missing technical data is recorded as UNKNOWN, never guessed (REQ-ENG-005).
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy.orm import Session

from msees.shared.exchange.formats import detect_format
from msees.shared.wires.models import Wire, WireType


@dataclass
class ImportReport:
    """Import result: total = success + skipped + errors (REQ-IMP-007)."""

    total: int = 0
    success: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        """Record an error row."""
        self.errors.append(message)

    def summary(self) -> str:
        """Return a one-line summary."""
        return (
            f"total={self.total} success={self.success} "
            f"skipped={self.skipped} errors={len(self.errors)} unknown={len(self.unknown)}"
        )


REQUIRED_WIRE_FIELDS = ("wire_number", "display_name")


def load_rows(path: Path) -> list[dict[str, Any]]:
    """Load rows from XLSX/CSV/JSON/YAML (first sheet for XLSX)."""
    file_format = detect_format(path)
    if file_format == "json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return list(payload.get("wires", payload if isinstance(payload, list) else []))
    if file_format == "yaml":
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        return list(payload.get("wires", payload if isinstance(payload, list) else []))
    if file_format == "csv":
        with path.open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True)
    sheet = workbook["Wires"] if "Wires" in workbook.sheetnames else workbook.active
    if sheet is None:
        return []
    rows: list[dict[str, Any]] = []
    header: list[str] = []
    for index, row in enumerate(sheet.iter_rows(values_only=True)):
        if index == 0:
            header = [str(cell) if cell is not None else "" for cell in row]
            continue
        rows.append(dict(zip(header, row, strict=False)))
    return rows


def preview_wires(path: Path) -> list[dict[str, Any]]:
    """Preview wire rows without writing to the database (REQ-IMP-002)."""
    return load_rows(path)


def import_wires(
    session: Session, project_id: int, path: Path, skip_duplicates: bool = True
) -> ImportReport:
    """Import wire rows transactionally; rollback on unexpected failure."""
    report = ImportReport()
    rows = load_rows(path)
    report.total = len(rows)
    existing_numbers = {wire.wire_number for wire in session.query(Wire).all()}
    try:
        for row in rows:
            missing = [key for key in REQUIRED_WIRE_FIELDS if not row.get(key)]
            if missing:
                report.add_error(f"row missing {', '.join(missing)}: {row}")
                continue
            wire_number = str(row["wire_number"])
            if wire_number in existing_numbers:
                if skip_duplicates:
                    report.skipped += 1
                    continue
                report.add_error(f"duplicate wire_number: {wire_number}")
                continue
            unknown_fields: list[str] = []
            cross_section = row.get("cross_section_mm2")
            if cross_section in (None, ""):
                unknown_fields.append("cross_section_mm2")
            color = row.get("color")
            if color in (None, ""):
                unknown_fields.append("color")
            wire_type_name = row.get("wire_type")
            wire_type: WireType | None = None
            if wire_type_name:
                wire_type = session.query(WireType).filter_by(name=str(wire_type_name)).first()
                if wire_type is None:
                    wire_type = WireType(name=str(wire_type_name))
                    session.add(wire_type)
                    session.flush()
            else:
                unknown_fields.append("wire_type")
            session.add(
                Wire(
                    connection_id=None,  # imported wire; linked to a connection later
                    wire_number=wire_number,
                    display_name=str(row["display_name"]),
                    segment_ref=row.get("segment_ref"),
                    cross_section_mm2=float(cross_section)
                    if cross_section not in (None, "")
                    else None,
                    color=str(color) if color not in (None, "") else None,
                    wire_type=wire_type,
                    from_connector=row.get("from_connector"),
                    to_connector=row.get("to_connector"),
                    unknown_fields=json.dumps(unknown_fields) if unknown_fields else None,
                )
            )
            if unknown_fields:
                report.unknown.append(wire_number)
            existing_numbers.add(wire_number)
            report.success += 1
        session.flush()
    except Exception:
        session.rollback()
        raise
    return report
