"""UI-1 engineering model (F1/F2) — pure Python, no Qt, UUID ids.

Nodes (ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF) own pins; wires
connect two concrete endpoints (node_id, pin_id). Splice is a separate node;
fuse has IN/OUT ports. Ids are UUIDs so a future SQLite layer can reuse them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

NODE_KINDS = (
    "ECU",
    "CONNECTOR",
    "SPLICE",
    "FUSE",
    "MASS",
    "CROSS_REF",
    "BREAKOUT",
    "LOAD",
    "BATTERY",
    "GROUND",
)

DEFAULT_PINS: dict[str, list[tuple[str, str]]] = {
    "ECU": [("1", "IGN"), ("2", "GND"), ("3", "CANH"), ("4", "CANL")],
    "CONNECTOR": [("1", "SIG-A"), ("2", "SIG-B"), ("3", "GND")],
    "SPLICE": [("P1", ""), ("P2", "")],
    "FUSE": [("IN", ""), ("OUT", "")],
    "MASS": [("GND", "")],
    "CROSS_REF": [("REF", "")],
    "BREAKOUT": [("P1", "")],
    "LOAD": [("P1", ""), ("P2", "")],
    "BATTERY": [("+", "12V"), ("-", "GND")],
    "GROUND": [("GND", "KL31")],
}


def new_id() -> str:
    """Return a new stable UUID string."""
    return str(uuid4())


@dataclass
class Pin:
    """A pin/port of a node; each pin is a connection point."""

    id: str
    code: str
    signal_name: str = ""


@dataclass
class Node:
    """A schematic node with its pins (rating is used by fuses, e.g. "3A")."""

    id: str
    kind: str
    name: str
    pins: list[Pin] = field(default_factory=list)
    rating: str = ""


@dataclass(frozen=True)
class Endpoint:
    """A concrete connection endpoint: one pin of one node."""

    node_id: str
    pin_id: str


@dataclass
class Wire:
    """A wire between two endpoints with engineering attributes (F3)."""

    id: str
    endpoint_a: Endpoint
    endpoint_b: Endpoint
    wire_number: str = ""
    segment_ref: str = ""
    cross_section: str = ""
    color: str = ""
    wire_type: str = ""


class Project:
    """Engineering model container: nodes and wires keyed by UUID."""

    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.wires: dict[str, Wire] = {}

    def add_node(
        self,
        kind: str,
        name: str | None = None,
        pins: list[tuple[str, str]] | None = None,
    ) -> Node:
        """Create a node of *kind* with default or given pins."""
        if kind not in NODE_KINDS:
            raise ValueError(f"Unknown node kind: {kind}")
        pin_specs = pins if pins is not None else DEFAULT_PINS[kind]
        node = Node(
            id=new_id(),
            kind=kind,
            name=name or kind,
            pins=[Pin(id=new_id(), code=code, signal_name=signal) for code, signal in pin_specs],
        )
        self.nodes[node.id] = node
        return node

    def add_wire(
        self,
        endpoint_a: Endpoint,
        endpoint_b: Endpoint,
        wire_number: str = "",
        segment_ref: str = "",
        cross_section: str = "",
        color: str = "",
        wire_type: str = "",
    ) -> Wire:
        """Create a wire between two distinct endpoints."""
        if endpoint_a == endpoint_b:
            raise ValueError("Cannot connect an endpoint to itself")
        wire = Wire(
            id=new_id(),
            endpoint_a=endpoint_a,
            endpoint_b=endpoint_b,
            wire_number=wire_number,
            segment_ref=segment_ref,
            cross_section=cross_section,
            color=color,
            wire_type=wire_type,
        )
        self.wires[wire.id] = wire
        return wire

    def node(self, node_id: str) -> Node:
        """Return the node with *node_id*."""
        return self.nodes[node_id]

    def pin(self, node_id: str, pin_id: str) -> Pin:
        """Return the pin *pin_id* of *node_id*."""
        for pin in self.nodes[node_id].pins:
            if pin.id == pin_id:
                return pin
        raise KeyError(f"Pin {pin_id} not found on node {node_id}")

    def wires_for_node(self, node_id: str) -> list[Wire]:
        """Return wires attached to any pin of *node_id*."""
        return [
            wire
            for wire in self.wires.values()
            if wire.endpoint_a.node_id == node_id or wire.endpoint_b.node_id == node_id
        ]

    def remove_node(self, node_id: str) -> None:
        """Remove a node and every wire attached to it."""
        for wire in self.wires_for_node(node_id):
            self.wires.pop(wire.id, None)
        self.nodes.pop(node_id, None)

    def remove_wire(self, wire_id: str) -> None:
        """Remove a wire."""
        self.wires.pop(wire_id, None)

    def connections(self) -> set[frozenset[Endpoint]]:
        """Return the connection set (for layout-invariance checks, A3)."""
        return {frozenset((wire.endpoint_a, wire.endpoint_b)) for wire in self.wires.values()}

    def endpoint_label(self, endpoint: Endpoint) -> str:
        """Return a human label like ``ECU-A.X1.1`` for an endpoint."""
        node = self.nodes.get(endpoint.node_id)
        if node is None:
            return "?"
        pin = self.pin(endpoint.node_id, endpoint.pin_id)
        return f"{node.name}.{pin.code}"
