"""SC-03 Connector/Terminal/Pin service (M03 · WP3.2, WP3.3)."""

from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from msees.shared.devices.models import Device, Part
from msees.shared.endpoints.models import (
    Connector,
    Endpoint,
    EndpointKind,
    Pin,
    Terminal,
)


class EndpointService:
    """Create connectors, pins, terminals and their endpoint identities."""

    def add_connector(
        self, session: Session, device: Device, name: str, part: Part | None = None
    ) -> Connector:
        """Add a connector to *device*."""
        connector = Connector(device=device, name=name, part=part)
        session.add(connector)
        session.flush()
        return connector

    def add_pin(
        self, session: Session, connector: Connector, name: str, position: int | None = None
    ) -> Pin:
        """Add a pin to *connector* and create its endpoint identity."""
        pin = Pin(connector=connector, name=name, position=position)
        session.add(pin)
        session.flush()
        endpoint = Endpoint(
            kind=EndpointKind.PIN.value,
            pin=pin,
            display_name=f"{connector.device.name}.{connector.name}.{name}",
        )
        session.add(endpoint)
        session.flush()
        return pin

    def add_terminal(
        self, session: Session, connector: Connector, name: str, position: int | None = None
    ) -> Terminal:
        """Add a terminal to *connector* and create its endpoint identity."""
        terminal = Terminal(connector=connector, name=name, position=position)
        session.add(terminal)
        session.flush()
        endpoint = Endpoint(
            kind=EndpointKind.TERMINAL.value,
            terminal=terminal,
            display_name=f"{connector.device.name}.{connector.name}.{name}",
        )
        session.add(endpoint)
        session.flush()
        return terminal

    def ensure_connector_endpoint(self, session: Session, connector: Connector) -> Endpoint:
        """Return the connector-level endpoint, creating it if missing."""
        existing = session.scalar(select(Endpoint).where(Endpoint.connector_id == connector.id))
        if existing is not None:
            return existing
        endpoint = Endpoint(
            kind=EndpointKind.CONNECTOR.value,
            connector_id=connector.id,
            display_name=f"{connector.device.name}.{connector.name}",
        )
        session.add(endpoint)
        session.flush()
        return endpoint

    def list_endpoints_for_device(self, session: Session, device: Device) -> list[Endpoint]:
        """Return all endpoints (pin/terminal/connector) of *device* ordered by id."""
        connector_ids = select(Connector.id).where(Connector.device_id == device.id)
        pin_ids = select(Pin.id).where(Pin.connector_id.in_(connector_ids))
        terminal_ids = select(Terminal.id).where(Terminal.connector_id.in_(connector_ids))
        stmt = (
            select(Endpoint)
            .where(
                or_(
                    Endpoint.pin_id.in_(pin_ids),
                    Endpoint.terminal_id.in_(terminal_ids),
                    Endpoint.connector_id.in_(connector_ids),
                )
            )
            .order_by(Endpoint.id)
        )
        return list(session.scalars(stmt))
