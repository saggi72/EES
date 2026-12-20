"""SC-04 connectivity graph queries (M04 · WP4.3). NetworkX-based.

Pure graph functions (``build_graph``, ``trace_component``, ``find_path``) plus
a loader that reads connections and splice ports from the database.
"""

from __future__ import annotations

from collections.abc import Iterable

import networkx as nx
from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.connectivity.models import Connection, Net, Splice, SplicePort
from msees.shared.endpoints.models import Endpoint


def build_graph(
    connections: Iterable[tuple[int, int]],
    splice_ports: Iterable[tuple[int, int]],
) -> nx.Graph[str]:
    """Build an undirected graph: endpoint nodes ``ep:<id>``, splice nodes ``splice:<id>``."""
    graph: nx.Graph[str] = nx.Graph()
    for endpoint_a, endpoint_b in connections:
        graph.add_edge(f"ep:{endpoint_a}", f"ep:{endpoint_b}")
    for endpoint_id, splice_id in splice_ports:
        graph.add_edge(f"ep:{endpoint_id}", f"splice:{splice_id}")
    return graph


def load_graph(session: Session, project_id: int) -> nx.Graph[str]:
    """Load the connectivity graph of *project_id* from the database."""
    net_ids = select(Net.id).where(Net.project_id == project_id)
    connections = session.execute(
        select(Connection.endpoint_a_id, Connection.endpoint_b_id).where(
            Connection.net_id.in_(net_ids)
        )
    ).all()
    splice_ids = select(Splice.id).where(Splice.project_id == project_id)
    splice_port_rows = session.execute(
        select(Endpoint.id, SplicePort.splice_id)
        .join(SplicePort, Endpoint.splice_port_id == SplicePort.id)
        .where(SplicePort.splice_id.in_(splice_ids))
    ).all()
    splice_port_edges = [
        (endpoint_id, splice_id)
        for endpoint_id, splice_id in splice_port_rows
        if endpoint_id is not None
    ]
    return build_graph(
        ((a, b) for a, b in connections),
        splice_port_edges,
    )


def trace_component(graph: nx.Graph[str], endpoint_id: int) -> set[int]:
    """Return all endpoint ids in the same connected component as *endpoint_id*."""
    node = f"ep:{endpoint_id}"
    if node not in graph:
        return {endpoint_id}
    component = nx.node_connected_component(graph, node)
    return {int(name.split(":")[1]) for name in component if name.startswith("ep:")}


def find_path(graph: nx.Graph[str], endpoint_a: int, endpoint_b: int) -> list[str] | None:
    """Return the node path between two endpoints (through splices) or None."""
    node_a, node_b = f"ep:{endpoint_a}", f"ep:{endpoint_b}"
    if node_a not in graph or node_b not in graph:
        return None
    try:
        return list(nx.shortest_path(graph, node_a, node_b))
    except nx.NetworkXNoPath:
        return None
