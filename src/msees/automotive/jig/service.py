"""SC-15 JIG Manager service (CR-001 · REQ-JIG-001..005; M15.JIG).

Derives a JIG view from selected ECUs: keeps connectors/pins of selected
ECUs plus required power sources (KL30, KL15, ACC, KL31, fuse); nets leaving
the JIG scope get breakout/load/simulator handling. Trace follows nets
through splices and inline connectors (REQ-JIG-005).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.automotive.jig.models import JigEntry, JigExternalNet, JigView
from msees.automotive.models import Ecu, Fuse, PowerSource
from msees.shared.connectivity.models import Net, Splice
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.models import Device
from msees.shared.endpoints.models import Connector, Endpoint, Pin
from msees.shared.validation.engine import Finding, Severity

POWER_SOURCE_NAMES = ("KL30", "KL15", "ACC", "KL31")


class JigError(Exception):
    """Raised when a JIG operation violates a rule."""


@dataclass
class JigModel:
    """Model wrapper passed to JIG rules."""

    session: Session
    project_id: int


class JigService:
    """JIG view derivation, external net handling and trace."""

    def derive_jig_view(
        self,
        session: Session,
        project_id: int,
        name: str,
        ecu_ids: list[int],
        revision_id: int | None = None,
    ) -> JigView:
        """Derive a JIG view from selected ECUs (REQ-JIG-001)."""
        if not ecu_ids:
            raise JigError("JIG view requires at least one ECU")
        jig_view = JigView(project_id=project_id, name=name, revision_id=revision_id)
        session.add(jig_view)
        session.flush()
        for ecu_id in ecu_ids:
            ecu = session.get(Ecu, ecu_id)
            if ecu is None:
                raise JigError(f"ECU {ecu_id} not found")
            if ecu.device_id is None:
                continue
            device = session.get(Device, ecu.device_id)
            if device is None:
                continue
            for connector in device.connectors:
                for pin in connector.pins:
                    entry = JigEntry(
                        jig_view=jig_view,
                        ecu_ref=ecu.name,
                        connector_ref=f"{device.name}.{connector.name}",
                        pin_ref=pin.name,
                    )
                    session.add(entry)
        session.flush()
        return jig_view

    def add_power_entries(
        self, session: Session, jig_view: JigView, project_id: int
    ) -> list[JigEntry]:
        """Add required power sources (KL30/KL15/ACC/KL31) and fuses to the JIG view."""
        entries: list[JigEntry] = []
        sources = session.scalars(
            select(PowerSource).where(PowerSource.project_id == project_id)
        ).all()
        for source in sources:
            if source.name in POWER_SOURCE_NAMES:
                entry = JigEntry(
                    jig_view=jig_view,
                    ecu_ref="POWER",
                    connector_ref=source.name,
                    pin_ref=source.name,
                )
                session.add(entry)
                entries.append(entry)
        for fuse in session.scalars(select(Fuse).where(Fuse.project_id == project_id)).all():
            entry = JigEntry(
                jig_view=jig_view,
                ecu_ref="POWER",
                connector_ref=fuse.name,
                pin_ref="FUSE",
            )
            session.add(entry)
            entries.append(entry)
        session.flush()
        return entries

    def handle_external_nets(
        self,
        session: Session,
        jig_view: JigView,
        project_id: int,
        selected_ecu_ids: list[int],
        default_handling: str = "BREAKOUT",
    ) -> list[JigExternalNet]:
        """Mark nets leaving the JIG scope with breakout/load/simulator handling (REQ-JIG-002)."""
        selected_devices = {
            ecu.device_id
            for ecu in session.scalars(select(Ecu).where(Ecu.id.in_(selected_ecu_ids))).all()
            if ecu.device_id is not None
        }
        external: list[JigExternalNet] = []
        nets = session.scalars(select(Net).where(Net.project_id == project_id)).all()
        for net in nets:
            endpoint_ids: set[int] = set()
            for connection in net.connections:
                endpoint_ids.add(connection.endpoint_a_id)
                endpoint_ids.add(connection.endpoint_b_id)
            if not endpoint_ids:
                continue
            endpoints = session.scalars(select(Endpoint).where(Endpoint.id.in_(endpoint_ids))).all()
            device_ids: set[int] = set()
            for endpoint in endpoints:
                if endpoint.pin_id is not None:
                    pin = session.get(Pin, endpoint.pin_id)
                    if pin is not None:
                        connector = session.get(Connector, pin.connector_id)
                        if connector is not None:
                            device_ids.add(connector.device_id)
            if device_ids and not device_ids.issubset(selected_devices):
                record = JigExternalNet(
                    jig_view_id=jig_view.id, net_ref=net.name, handling=default_handling
                )
                session.add(record)
                external.append(record)
        session.flush()
        return external

    def trace_net(
        self, session: Session, project_id: int, endpoint_a: Endpoint, endpoint_b: Endpoint
    ) -> list[Endpoint | Splice] | None:
        """Trace a net through splices and inline connectors (REQ-JIG-005)."""
        return ConnectivityService().query_path(session, project_id, endpoint_a, endpoint_b)


class JigPinConflictRule:
    """JIG-001: pin assigned twice in a JIG view (ERROR, REQ-JIG-004)."""

    rule_id = "JIG-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to JigModel only."""
        return model_type is JigModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one ERROR per duplicated connector/pin entry."""
        jig_model: JigModel = model
        counts: dict[tuple[str, str], int] = {}
        for entry in jig_model.session.scalars(select(JigEntry)).all():
            key = (entry.connector_ref, entry.pin_ref)
            counts[key] = counts.get(key, 0) + 1
        return [
            Finding(
                Severity.ERROR,
                self.rule_id,
                f"JIG pin {connector_ref}.{pin_ref} assigned {count} times",
                self.rule_id,
                object_ref=f"jig_entry:{connector_ref}.{pin_ref}",
            )
            for (connector_ref, pin_ref), count in sorted(counts.items())
            if count > 1
        ]
