"""Automotive core services and rules (M10-M12 · AU-02..AU-05).

ECU pin assignment with conflict detection (REQ-FR-007), power/protection
(M11) and network topology (M12). Rules follow the SC-08 Rule protocol.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.automotive.models import (
    Bus,
    Ecu,
    EcuPinAssignment,
    Fuse,
    Gateway,
    NetworkNode,
    PowerNet,
    PowerSource,
    Relay,
)
from msees.shared.validation.engine import Finding, Severity


class AutomotiveError(Exception):
    """Raised when an automotive operation violates a rule."""


class EcuService:
    """ECU and pin assignment operations (M10)."""

    def create_ecu(
        self, session: Session, project_id: int, name: str, device_id: int | None = None
    ) -> Ecu:
        """Create an ECU."""
        ecu = Ecu(project_id=project_id, name=name, device_id=device_id)
        session.add(ecu)
        session.flush()
        return ecu

    def assign_pin(
        self, session: Session, ecu: Ecu, pin_ref: str, signal_name: str
    ) -> EcuPinAssignment:
        """Assign a signal to an ECU pin; a pin can only be assigned once."""
        existing = session.scalar(
            select(EcuPinAssignment).where(
                EcuPinAssignment.ecu_id == ecu.id, EcuPinAssignment.pin_ref == pin_ref
            )
        )
        if existing is not None:
            raise AutomotiveError(
                f"Pin {pin_ref} of ECU {ecu.name} already assigned to {existing.signal_name}"
            )
        assignment = EcuPinAssignment(ecu=ecu, pin_ref=pin_ref, signal_name=signal_name)
        session.add(assignment)
        session.flush()
        return assignment


class PowerService:
    """Power source, power net, fuse and relay operations (M11)."""

    def create_power_source(
        self, session: Session, project_id: int, name: str, voltage_class: str = "LV"
    ) -> PowerSource:
        """Create a power source (KL30/KL15/ACC/KL31)."""
        source = PowerSource(project_id=project_id, name=name, voltage_class=voltage_class)
        session.add(source)
        session.flush()
        return source

    def set_power_net(
        self, session: Session, net_id: int, voltage_class: str, voltage_v: float | None = None
    ) -> PowerNet:
        """Attach an LV/HV voltage class to a net."""
        power_net = PowerNet(net_id=net_id, voltage_class=voltage_class, voltage_v=voltage_v)
        session.add(power_net)
        session.flush()
        return power_net

    def create_fuse(
        self,
        session: Session,
        project_id: int,
        name: str,
        rating_a: float | None = None,
        terminal_in_ref: str | None = None,
        terminal_out_ref: str | None = None,
    ) -> Fuse:
        """Create a fuse with in/out terminals."""
        fuse = Fuse(
            project_id=project_id,
            name=name,
            rating_a=rating_a,
            terminal_in_ref=terminal_in_ref,
            terminal_out_ref=terminal_out_ref,
        )
        session.add(fuse)
        session.flush()
        return fuse

    def create_relay(
        self, session: Session, project_id: int, name: str, coil_terminal_ref: str | None = None
    ) -> Relay:
        """Create a relay."""
        relay = Relay(project_id=project_id, name=name, coil_terminal_ref=coil_terminal_ref)
        session.add(relay)
        session.flush()
        return relay


class NetworkService:
    """Bus, node and gateway operations (M12)."""

    def create_bus(
        self, session: Session, project_id: int, name: str, bus_type: str = "CAN"
    ) -> Bus:
        """Create a bus (CAN/LIN/ETH)."""
        bus = Bus(project_id=project_id, name=name, bus_type=bus_type)
        session.add(bus)
        session.flush()
        return bus

    def add_node(
        self, session: Session, bus: Bus, name: str, ecu_id: int | None = None
    ) -> NetworkNode:
        """Add a node to a bus."""
        node = NetworkNode(bus=bus, name=name, ecu_id=ecu_id)
        session.add(node)
        session.flush()
        return node

    def create_gateway(
        self,
        session: Session,
        project_id: int,
        name: str,
        bus_a_id: int | None = None,
        bus_b_id: int | None = None,
    ) -> Gateway:
        """Create a gateway between two buses."""
        gateway = Gateway(project_id=project_id, name=name, bus_a_id=bus_a_id, bus_b_id=bus_b_id)
        session.add(gateway)
        session.flush()
        return gateway


@dataclass
class AutomotiveModel:
    """Model wrapper passed to automotive rules."""

    session: Session
    project_id: int


class EcuPinConflictRule:
    """ECU-001: a pin assigned to more than one signal (ERROR)."""

    rule_id = "ECU-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to AutomotiveModel only."""
        return model_type is AutomotiveModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one ERROR per duplicated pin assignment."""
        automotive_model: AutomotiveModel = model
        counts: dict[tuple[int, str], int] = {}
        for assignment in automotive_model.session.scalars(select(EcuPinAssignment)).all():
            key = (assignment.ecu_id, assignment.pin_ref)
            counts[key] = counts.get(key, 0) + 1
        return [
            Finding(
                Severity.ERROR,
                self.rule_id,
                f"ECU pin {pin_ref} assigned {count} times",
                self.rule_id,
                object_ref=f"ecu:{ecu_id}",
            )
            for (ecu_id, pin_ref), count in sorted(counts.items())
            if count > 1
        ]


class BusNodeCountRule:
    """NET-001: CAN bus with fewer than 3 nodes (WARNING, REQ-FR-008)."""

    rule_id = "NET-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to AutomotiveModel only."""
        return model_type is AutomotiveModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one WARNING per CAN bus with fewer than 3 nodes."""
        automotive_model: AutomotiveModel = model
        findings: list[Finding] = []
        for bus in automotive_model.session.scalars(select(Bus)).all():
            if bus.bus_type == "CAN" and len(bus.nodes) < 3:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        self.rule_id,
                        f"CAN bus {bus.name} has {len(bus.nodes)} node(s), expected >= 3",
                        self.rule_id,
                        object_ref=f"bus:{bus.id}",
                    )
                )
        return findings
