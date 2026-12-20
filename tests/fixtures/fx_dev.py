"""FX-DEV fixtures — synthetic device data for M03 (WP3.5).

Source: synthetic (AS-04 real fixtures pending). Version: 1.
Not real OEM/vehicle/cabinet data; every library part is UNVERIFIED (RSK-018).
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.service import EndpointService
from msees.shared.library.service import LibraryService


@dataclass(frozen=True)
class FixtureCounts:
    """Expected object counts of a fixture."""

    devices: int
    connectors: int
    pins: int
    terminals: int
    endpoints: int


def build_fx_dev_01(session: Session, project_id: int) -> FixtureCounts:
    """FX-DEV-01: small car — ECU, fuse box, sensor (synthetic)."""
    devices = DeviceService()
    endpoints = EndpointService()
    library = LibraryService()

    ecu_part = library.add_part(
        session, "ECU-001", "Engine ECU (synthetic)", "DEVICE", source="FX-DEV-01"
    )
    ecu = devices.create_device(session, project_id, "ECU-Engine", part=ecu_part)
    x1 = endpoints.add_connector(session, ecu, "X1")
    for position, name in enumerate(("VBAT", "GND", "CAN_H", "CAN_L"), start=1):
        endpoints.add_pin(session, x1, name, position=position)

    fuse_part = library.add_part(
        session, "FB-001", "Front fuse box (synthetic)", "DEVICE", source="FX-DEV-01"
    )
    fuse_box = devices.create_device(session, project_id, "FuseBox-Front", part=fuse_part)
    x2 = endpoints.add_connector(session, fuse_box, "X2")
    for position, name in enumerate(("F1", "F2", "F3"), start=1):
        endpoints.add_terminal(session, x2, name, position=position)

    sensor = devices.create_device(session, project_id, "Sensor-MAP")
    x3 = endpoints.add_connector(session, sensor, "X3")
    for position, name in enumerate(("SIG", "GND", "VREF"), start=1):
        endpoints.add_pin(session, x3, name, position=position)

    session.flush()
    return FixtureCounts(devices=3, connectors=3, pins=7, terminals=3, endpoints=10)


def build_fx_dev_02(session: Session, project_id: int) -> FixtureCounts:
    """FX-DEV-02: small cabinet — contactor, PLC, terminal strip (synthetic)."""
    devices = DeviceService()
    endpoints = EndpointService()
    library = LibraryService()

    contactor_part = library.add_part(
        session, "CTR-001", "Contactor 3P (synthetic)", "DEVICE", source="FX-DEV-02"
    )
    contactor = devices.create_device(session, project_id, "Contactor-K1", part=contactor_part)
    x1 = endpoints.add_connector(session, contactor, "X1")
    for position, name in enumerate(("A1", "A2", "1", "2", "3", "4"), start=1):
        endpoints.add_terminal(session, x1, name, position=position)

    plc_part = library.add_part(
        session, "PLC-001", "PLC CPU (synthetic)", "DEVICE", source="FX-DEV-02"
    )
    plc = devices.create_device(session, project_id, "PLC-S7", part=plc_part)
    x1p = endpoints.add_connector(session, plc, "X1")
    for position, name in enumerate(("I0.0", "I0.1", "I0.2", "I0.3"), start=1):
        endpoints.add_pin(session, x1p, name, position=position)

    strip = devices.create_device(session, project_id, "TerminalStrip-XT1")
    xt1 = endpoints.add_connector(session, strip, "XT1")
    for position in range(1, 9):
        endpoints.add_terminal(session, xt1, str(position), position=position)

    session.flush()
    return FixtureCounts(devices=3, connectors=3, pins=4, terminals=14, endpoints=18)
