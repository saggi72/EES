"""SC-10 Data Exchange — export adapters (M09.1 · WP9.1.4; CR-001 REQ-XLS/JSN).

Exports engineering data (devices, connectors, pins, wires) to XLSX, CSV,
JSON and YAML. All exports are derived from the Engineering Database
(ADR-003); no data is invented.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import yaml
from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.connectivity.models import Connection, Net
from msees.shared.devices.models import Device
from msees.shared.endpoints.models import Connector, Pin
from msees.shared.wires.models import Wire


def _device_rows(session: Session, project_id: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    devices = session.scalars(
        select(Device).where(Device.project_id == project_id).order_by(Device.id)
    ).all()
    for device in devices:
        for connector in device.connectors:
            for pin in connector.pins:
                rows.append(
                    {
                        "device": device.name,
                        "connector": connector.name,
                        "pin": pin.name,
                        "position": pin.position,
                    }
                )
    return rows


def _wire_rows(session: Session, project_id: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    stmt = (
        select(Wire)
        .outerjoin(Connection, Wire.connection_id == Connection.id)
        .outerjoin(Net, Connection.net_id == Net.id)
        .where((Net.project_id == project_id) | (Wire.connection_id.is_(None)))
        .order_by(Wire.id)
    )
    for wire in session.scalars(stmt):
        rows.append(
            {
                "wire_number": wire.wire_number,
                "segment_ref": wire.segment_ref,
                "cross_section_mm2": wire.cross_section_mm2,
                "color": wire.color,
                "wire_type": wire.wire_type.name if wire.wire_type else None,
                "display_name": wire.display_name,
                "from_connector": wire.from_connector,
                "to_connector": wire.to_connector,
                "unknown_fields": wire.unknown_fields,
            }
        )
    return rows


def export_engineering_json(session: Session, project_id: int, path: Path) -> Path:
    """Export devices/pins and wires to JSON with schema_version."""
    payload = {
        "schema_version": "1.0",
        "devices": _device_rows(session, project_id),
        "wires": _wire_rows(session, project_id),
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return path


def export_engineering_yaml(session: Session, project_id: int, path: Path) -> Path:
    """Export devices/pins and wires to YAML with schema_version."""
    payload = {
        "schema_version": "1.0",
        "devices": _device_rows(session, project_id),
        "wires": _wire_rows(session, project_id),
    }
    path.write_text(yaml.safe_dump(payload, sort_keys=True, allow_unicode=True), encoding="utf-8")
    return path


def export_wires_csv(session: Session, project_id: int, path: Path) -> Path:
    """Export the wire table to CSV (UTF-8)."""
    rows = _wire_rows(session, project_id)
    fieldnames = [
        "wire_number",
        "segment_ref",
        "cross_section_mm2",
        "color",
        "wire_type",
        "display_name",
        "from_connector",
        "to_connector",
        "unknown_fields",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def export_engineering_xlsx(session: Session, project_id: int, path: Path) -> Path:
    """Export devices/pins and wires to XLSX (one sheet per table)."""
    workbook = Workbook()
    devices_sheet = workbook.active
    assert devices_sheet is not None
    devices_sheet.title = "Devices"
    devices_sheet.append(["device", "connector", "pin", "position"])
    for row in _device_rows(session, project_id):
        devices_sheet.append([row["device"], row["connector"], row["pin"], row["position"]])
    wires_sheet = workbook.create_sheet("Wires")
    wires_sheet.append(
        [
            "wire_number",
            "segment_ref",
            "cross_section_mm2",
            "color",
            "wire_type",
            "display_name",
            "from_connector",
            "to_connector",
            "unknown_fields",
        ]
    )
    for row in _wire_rows(session, project_id):
        wires_sheet.append(
            [
                row["wire_number"],
                row["segment_ref"],
                row["cross_section_mm2"],
                row["color"],
                row["wire_type"],
                row["display_name"],
                row["from_connector"],
                row["to_connector"],
                row["unknown_fields"],
            ]
        )
    workbook.save(path)
    return path


def export_pins(session: Session, project_id: int) -> list[dict[str, Any]]:
    """Return pin rows (connector ID, pin code, signal name) for adapters."""
    rows: list[dict[str, Any]] = []
    devices = session.scalars(
        select(Device).where(Device.project_id == project_id).order_by(Device.id)
    ).all()
    for device in devices:
        for connector in device.connectors:
            for pin in connector.pins:
                rows.append(
                    {
                        "connector_id": f"{device.name}.{connector.name}",
                        "pin_code": pin.name,
                        "signal_name": pin.name,
                    }
                )
    return rows


def count_connectors(session: Session, project_id: int) -> int:
    """Return the number of connectors in *project_id*."""
    devices = select(Device.id).where(Device.project_id == project_id)
    return len(session.scalars(select(Connector.id).where(Connector.device_id.in_(devices))).all())


def count_pins(session: Session, project_id: int) -> int:
    """Return the number of pins in *project_id*."""
    devices = select(Device.id).where(Device.project_id == project_id)
    connectors = select(Connector.id).where(Connector.device_id.in_(devices))
    return len(session.scalars(select(Pin.id).where(Pin.connector_id.in_(connectors))).all())
