"""SC-04 Connectivity service (M04 · WP4.1-WP4.3).

Creates nets, splices and connections; enforces REQ-FR-003 (a connection
always references two concrete endpoints) and one-connection-per-endpoint.
"""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from msees.shared.connectivity.graph import find_path, load_graph
from msees.shared.connectivity.models import Connection, Net, Splice, SplicePort
from msees.shared.devices.models import Device
from msees.shared.endpoints.models import Connector, Endpoint, EndpointKind, Pin, Terminal


class ConnectivityError(Exception):
    """Raised when a connectivity operation violates a rule."""


class ConnectivityService:
    """Net, splice and connection operations with endpoint validation."""

    def create_net(
        self, session: Session, project_id: int, name: str, signal_name: str | None = None
    ) -> Net:
        """Create a net in *project_id*."""
        net = Net(project_id=project_id, name=name, signal_name=signal_name)
        session.add(net)
        session.flush()
        return net

    def add_splice(
        self, session: Session, project_id: int, name: str, port_names: Sequence[str]
    ) -> Splice:
        """Create a splice with one endpoint identity per port (REQ-FR-005)."""
        splice = Splice(project_id=project_id, name=name)
        session.add(splice)
        session.flush()
        for port_name in port_names:
            port = SplicePort(splice=splice, name=port_name)
            session.add(port)
            session.flush()
            endpoint = Endpoint(
                kind=EndpointKind.SPLICE_PORT.value,
                splice_port=port,
                display_name=f"{name}.{port_name}",
            )
            session.add(endpoint)
            session.flush()
        return splice

    def connect(
        self, session: Session, net: Net, endpoint_a: Endpoint | None, endpoint_b: Endpoint | None
    ) -> Connection:
        """Connect two concrete endpoints in *net* (REQ-FR-003)."""
        if endpoint_a is None or endpoint_b is None:
            raise ConnectivityError("Connection requires two concrete endpoints")
        if endpoint_a.id is None or endpoint_b.id is None:
            raise ConnectivityError("Connection requires persisted endpoints")
        if endpoint_a.id == endpoint_b.id:
            raise ConnectivityError("Cannot connect an endpoint to itself")
        used = session.scalar(
            select(Connection).where(
                or_(
                    Connection.endpoint_a_id.in_([endpoint_a.id, endpoint_b.id]),
                    Connection.endpoint_b_id.in_([endpoint_a.id, endpoint_b.id]),
                )
            )
        )
        if used is not None:
            raise ConnectivityError(f"Endpoint already connected (connection {used.id})")
        connection = Connection(net=net, endpoint_a_id=endpoint_a.id, endpoint_b_id=endpoint_b.id)
        session.add(connection)
        session.flush()
        return connection

    def disconnect(self, session: Session, connection: Connection) -> None:
        """Delete a connection, freeing its endpoints."""
        session.delete(connection)
        session.flush()

    def trace_net(self, session: Session, net: Net) -> list[Endpoint]:
        """Return all endpoints of the net's connections ordered by id."""
        endpoint_ids: set[int] = set()
        for connection in net.connections:
            endpoint_ids.add(connection.endpoint_a_id)
            endpoint_ids.add(connection.endpoint_b_id)
        if not endpoint_ids:
            return []
        stmt = select(Endpoint).where(Endpoint.id.in_(endpoint_ids)).order_by(Endpoint.id)
        return list(session.scalars(stmt))

    def query_path(
        self, session: Session, project_id: int, endpoint_a: Endpoint, endpoint_b: Endpoint
    ) -> list[Endpoint | Splice] | None:
        """Return the path between two endpoints (through splices) or None."""
        if endpoint_a.id is None or endpoint_b.id is None:
            return None
        graph = load_graph(session, project_id)
        node_path = find_path(graph, endpoint_a.id, endpoint_b.id)
        if node_path is None:
            return None
        result: list[Endpoint | Splice] = []
        for node in node_path:
            kind, _, raw_id = node.partition(":")
            if kind == "ep":
                endpoint = session.get(Endpoint, int(raw_id))
                if endpoint is not None:
                    result.append(endpoint)
            else:
                splice = session.get(Splice, int(raw_id))
                if splice is not None:
                    result.append(splice)
        return result

    def list_dangling(self, session: Session, project_id: int) -> list[Endpoint]:
        """Return endpoints of *project_id* that have no connection (Plan §13.3)."""
        device_ids = select(Device.id).where(Device.project_id == project_id)
        connector_ids = select(Connector.id).where(Connector.device_id.in_(device_ids))
        pin_ids = select(Pin.id).where(Pin.connector_id.in_(connector_ids))
        terminal_ids = select(Terminal.id).where(Terminal.connector_id.in_(connector_ids))
        splice_ids = select(Splice.id).where(Splice.project_id == project_id)
        splice_port_ids = select(SplicePort.id).where(SplicePort.splice_id.in_(splice_ids))
        stmt = (
            select(Endpoint)
            .where(
                or_(
                    Endpoint.pin_id.in_(pin_ids),
                    Endpoint.terminal_id.in_(terminal_ids),
                    Endpoint.connector_id.in_(connector_ids),
                    Endpoint.splice_port_id.in_(splice_port_ids),
                )
            )
            .order_by(Endpoint.id)
        )
        endpoints = list(session.scalars(stmt))
        used: set[int] = set()
        for endpoint_a_id, endpoint_b_id in session.execute(
            select(Connection.endpoint_a_id, Connection.endpoint_b_id)
        ).all():
            used.add(endpoint_a_id)
            used.add(endpoint_b_id)
        return [endpoint for endpoint in endpoints if endpoint.id not in used]
