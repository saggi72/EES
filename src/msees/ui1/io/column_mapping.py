"""UI-1 column mapping for Excel/CSV import (F-C) — pure Python, no Qt.

Headers are auto-detected from the Vietnamese or English field names, the
user can adjust the mapping, the first rows can be previewed and every row
is validated (missing pin, duplicate pin, duplicate wire) before import.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

from msees.ui1.domain.model import NODE_KINDS, Endpoint, Pin, Project, new_id
from msees.ui1.scene.layout import LayoutModel

PIN_FIELDS: dict[str, str] = {
    "node": "Nút",
    "kind": "Loại",
    "pin": "Mã pin",
    "signal": "Tín hiệu",
}
WIRE_FIELDS: dict[str, str] = {
    "from": "Từ",
    "to": "Tới",
    "segment": "Số đoạn",
    "cross_section": "Tiết diện",
    "color": "Màu",
    "wire_type": "Loại dây",
}
REQUIRED_PIN_FIELDS = ("node", "pin")
REQUIRED_WIRE_FIELDS = ("from", "to")

Table = tuple[list[str], list[list[str]]]


@dataclass
class ImportIssue:
    """One problem found while validating an import row."""

    sheet: str
    row: int
    message: str


@dataclass
class ImportResult:
    """The rebuilt project plus the validation report."""

    project: Project
    layout: LayoutModel
    issues: list[ImportIssue] = field(default_factory=list)
    imported_pins: int = 0
    imported_wires: int = 0


def _normalise(text: object) -> str:
    """Lower-case, strip and collapse spaces for header matching."""
    return " ".join(str(text or "").split()).lower()


def detect_mapping(headers: list[str], fields: dict[str, str]) -> dict[str, int | None]:
    """Return ``field -> column index`` guessed from *headers* (None when absent)."""
    normalised = [_normalise(header) for header in headers]
    mapping: dict[str, int | None] = {}
    for key, label in fields.items():
        candidates = (_normalise(label), _normalise(key))
        index: int | None = None
        for candidate in candidates:
            if candidate in normalised:
                index = normalised.index(candidate)
                break
        mapping[key] = index
    return mapping


def read_xlsx_sheets(path: Path) -> dict[str, Table]:
    """Read every sheet of an XLSX file into ``(headers, rows)`` tables."""
    workbook = load_workbook(path, read_only=True)
    tables: dict[str, Table] = {}
    for name in workbook.sheetnames:
        sheet = workbook[name]
        rows = [list(row) for row in sheet.iter_rows(values_only=True)]
        if not rows:
            tables[name] = ([], [])
            continue
        headers = [str(cell) if cell is not None else "" for cell in rows[0]]
        body = [
            [str(cell) if cell is not None else "" for cell in row]
            for row in rows[1:]
            if any(cell is not None and str(cell).strip() for cell in row)
        ]
        tables[name] = (headers, body)
    return tables


def read_csv_table(path: Path) -> Table:
    """Read a CSV file (UTF-8 with or without BOM) into a table."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return ([], [])
    return (rows[0], rows[1:])


def preview_rows(rows: list[list[str]], limit: int = 10) -> list[list[str]]:
    """Return the first *limit* rows for the preview table."""
    return rows[:limit]


def _cell(row: list[str], mapping: dict[str, int | None], key: str) -> str:
    index = mapping.get(key)
    if index is None or index >= len(row):
        return ""
    return row[index].strip()


def _missing_columns(mapping: dict[str, int | None], required: tuple[str, ...]) -> list[str]:
    return [key for key in required if mapping.get(key) is None]


def import_mapped(
    pin_table: Table | None,
    wire_table: Table | None,
    pin_mapping: dict[str, int | None],
    wire_mapping: dict[str, int | None],
    base_project: Project | None = None,
) -> ImportResult:
    """Rebuild a project from mapped pin and wire tables, reporting bad rows.

    When *base_project* is given (CSV wire list), its pins are used to
    resolve endpoints and only the new wires are returned.
    """
    result = ImportResult(project=Project(), layout=LayoutModel())
    node_by_name: dict[str, str] = {}
    pin_by_key: dict[tuple[str, str], Endpoint] = {}
    if base_project is not None:
        for node in base_project.nodes.values():
            node_by_name[node.name] = node.id
            for pin in node.pins:
                pin_by_key[(node.name, pin.code)] = Endpoint(node.id, pin.id)
    if pin_table is not None:
        missing = _missing_columns(pin_mapping, REQUIRED_PIN_FIELDS)
        if missing:
            result.issues.append(
                ImportIssue("Pins", 0, f"Thiếu cột bắt buộc: {', '.join(missing)}")
            )
        else:
            _import_pins(pin_table[1], pin_mapping, result, node_by_name, pin_by_key)
    if wire_table is not None:
        missing = _missing_columns(wire_mapping, REQUIRED_WIRE_FIELDS)
        if missing:
            result.issues.append(
                ImportIssue("Wires", 0, f"Thiếu cột bắt buộc: {', '.join(missing)}")
            )
        else:
            _import_wires(wire_table[1], wire_mapping, result, pin_by_key)
    return result


def _import_pins(
    rows: list[list[str]],
    mapping: dict[str, int | None],
    result: ImportResult,
    node_by_name: dict[str, str],
    pin_by_key: dict[tuple[str, str], Endpoint],
) -> None:
    for offset, row in enumerate(rows, start=2):
        name = _cell(row, mapping, "node")
        code = _cell(row, mapping, "pin")
        if not name or not code:
            result.issues.append(ImportIssue("Pins", offset, "Thiếu tên nút hoặc mã pin"))
            continue
        key = (name, code)
        if key in pin_by_key:
            result.issues.append(ImportIssue("Pins", offset, f"Pin trùng: {name}.{code}"))
            continue
        kind = _cell(row, mapping, "kind") or "CONNECTOR"
        if kind not in NODE_KINDS:
            kind = "CONNECTOR"
        signal = _cell(row, mapping, "signal")
        if name not in node_by_name:
            node = result.project.add_node(kind, name=name, pins=[])
            node_by_name[name] = node.id
            index = len(node_by_name) - 1
            result.layout.set(
                node.id,
                40.0 + (index % 4) * 260.0,
                40.0 + (index // 4) * 200.0,
            )
        node = result.project.nodes[node_by_name[name]]
        pin = Pin(id=new_id(), code=code, signal_name=signal)
        node.pins.append(pin)
        pin_by_key[key] = Endpoint(node.id, pin.id)
        result.imported_pins += 1


def _import_wires(
    rows: list[list[str]],
    mapping: dict[str, int | None],
    result: ImportResult,
    pin_by_key: dict[tuple[str, str], Endpoint],
) -> None:
    seen: set[frozenset[Endpoint]] = set()
    for offset, row in enumerate(rows, start=2):
        from_label = _cell(row, mapping, "from")
        to_label = _cell(row, mapping, "to")
        endpoint_a = _resolve(pin_by_key, from_label)
        endpoint_b = _resolve(pin_by_key, to_label)
        if endpoint_a is None or endpoint_b is None:
            result.issues.append(
                ImportIssue("Wires", offset, f"Thiếu pin: {from_label} -> {to_label}")
            )
            continue
        pair = frozenset((endpoint_a, endpoint_b))
        if pair in seen:
            result.issues.append(
                ImportIssue("Wires", offset, f"Dây trùng: {from_label} -> {to_label}")
            )
            continue
        seen.add(pair)
        result.project.add_wire(
            endpoint_a,
            endpoint_b,
            segment_ref=_cell(row, mapping, "segment"),
            cross_section=_cell(row, mapping, "cross_section"),
            color=_cell(row, mapping, "color"),
            wire_type=_cell(row, mapping, "wire_type"),
        )
        result.imported_wires += 1


def _resolve(pin_by_key: dict[tuple[str, str], Endpoint], label: str) -> Endpoint | None:
    """Resolve a ``Node.Pin`` label against the imported pins."""
    if not label or "." not in label:
        return None
    node_name, pin_code = label.rsplit(".", 1)
    return pin_by_key.get((node_name, pin_code))
