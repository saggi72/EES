"""FX-CONN fixtures — synthetic connectivity data for M04 (WP4.5).

Source: synthetic (AS-04 real fixtures pending). Version: 1.
Not real OEM/vehicle data; every library part is UNVERIFIED (RSK-018).
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.endpoints.service import EndpointService


@dataclass(frozen=True)
class FxConnGolden:
    """Expected answers for FX-CONN-01 (golden fixture)."""

    net_endpoints: dict[str, list[str]]
    dangling: list[str]
    path: list[str] | None


def build_fx_conn_01(session: Session, project_id: int) -> FxConnGolden:
    """FX-CONN-01: small harness with one splice (synthetic).

    ECU-A.X1: pins 1, 2, 3 (pin 3 dangling).
    Sensor-B.X2: pins 1, 2.
    SPL-1: ports P1, P2.
    N-IGN: ECU-A.X1.1 — Sensor-B.X2.1.
    N-GND: ECU-A.X1.2 — SPL-1.P1 and SPL-1.P2 — Sensor-B.X2.2.
    """
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()

    ecu = devices.create_device(session, project_id, "ECU-A")
    x1 = endpoints.add_connector(session, ecu, "X1")
    pin1 = endpoints.add_pin(session, x1, "1", position=1)
    pin2 = endpoints.add_pin(session, x1, "2", position=2)
    endpoints.add_pin(session, x1, "3", position=3)

    sensor = devices.create_device(session, project_id, "Sensor-B")
    x2 = endpoints.add_connector(session, sensor, "X2")
    sp1 = endpoints.add_pin(session, x2, "1", position=1)
    sp2 = endpoints.add_pin(session, x2, "2", position=2)

    splice = connectivity.add_splice(session, project_id, "SPL-1", ["P1", "P2"])
    port1_endpoint = splice.ports[0].endpoint
    port2_endpoint = splice.ports[1].endpoint

    net_ign = connectivity.create_net(session, project_id, "N-IGN", signal_name="IGN")
    connectivity.connect(session, net_ign, pin1.endpoint, sp1.endpoint)

    net_gnd = connectivity.create_net(session, project_id, "N-GND", signal_name="GND")
    connectivity.connect(session, net_gnd, pin2.endpoint, port1_endpoint)
    connectivity.connect(session, net_gnd, port2_endpoint, sp2.endpoint)

    session.flush()
    return FxConnGolden(
        net_endpoints={
            "N-IGN": ["ECU-A.X1.1", "Sensor-B.X2.1"],
            "N-GND": ["ECU-A.X1.2", "Sensor-B.X2.2", "SPL-1.P1", "SPL-1.P2"],
        },
        dangling=["ECU-A.X1.3"],
        path=["ECU-A.X1.2", "SPL-1.P1", "SPL-1", "SPL-1.P2", "Sensor-B.X2.2"],
    )
