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
    """A schematic node with its pins (rating is used by fuses, e.g. "3A").

    CROSS_REF nodes may point at a node on another sheet through
    ``target_sheet_id`` + ``target_node_id`` (F-F). ``locked`` nodes cannot be
    moved or deleted until unlocked (layer lock, T5).
    """

    id: str
    kind: str
    name: str
    pins: list[Pin] = field(default_factory=list)
    rating: str = ""
    target_sheet_id: str = ""
    target_node_id: str = ""
    locked: bool = False
    layer: str = "Schematic"


@dataclass
class Layer:
    """A drawing layer: nodes on a hidden layer are not drawn, locked ones cannot move."""

    name: str
    visible: bool = True
    locked: bool = False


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


@dataclass
class PinLink:
    """One mating link between a pin of each half of a connector pair."""

    pin_a_id: str
    pin_b_id: str


@dataclass
class ConnectorPair:
    """Two connector halves mated pin-to-pin (inline connector, F-B).

    Example: B01 pin 17 <-> A02 pin 18. Electrically the two linked pins are
    the same net; JIG derivation must trace through the pair to the far ECU.
    """

    id: str
    name: str
    node_a_id: str
    node_b_id: str
    links: list[PinLink] = field(default_factory=list)


class Project:
    """Engineering model container: nodes, wires and connector pairs keyed by UUID."""

    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.wires: dict[str, Wire] = {}
        self.connector_pairs: dict[str, ConnectorPair] = {}
        self.layers: dict[str, Layer] = {"Schematic": Layer("Schematic")}

    def layer(self, name: str) -> Layer:
        """Return the layer *name*, creating it on first use."""
        layer = self.layers.get(name)
        if layer is None:
            layer = Layer(name)
            self.layers[name] = layer
        return layer

    def nodes_on_layer(self, name: str) -> list[Node]:
        """Return every node assigned to layer *name*."""
        return [node for node in self.nodes.values() if node.layer == name]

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

    def add_connector_pair(
        self,
        node_a_id: str,
        node_b_id: str,
        links: list[tuple[str, str]],
        name: str = "",
    ) -> ConnectorPair:
        """Create a connector pair between two nodes with pin-to-pin *links*.

        Each link is ``(pin_id_on_node_a, pin_id_on_node_b)``. A pin may appear
        at most once per pair; unknown pins raise ``ValueError``.
        """
        if node_a_id == node_b_id:
            raise ValueError("A connector pair needs two different nodes")
        node_a = self.nodes[node_a_id]
        node_b = self.nodes[node_b_id]
        pins_a = {pin.id for pin in node_a.pins}
        pins_b = {pin.id for pin in node_b.pins}
        seen_a: set[str] = set()
        seen_b: set[str] = set()
        pin_links: list[PinLink] = []
        for pin_a_id, pin_b_id in links:
            if pin_a_id not in pins_a:
                raise ValueError(f"Pin {pin_a_id} not found on node {node_a.name}")
            if pin_b_id not in pins_b:
                raise ValueError(f"Pin {pin_b_id} not found on node {node_b.name}")
            if pin_a_id in seen_a or pin_b_id in seen_b:
                raise ValueError("A pin can appear only once in a connector pair")
            seen_a.add(pin_a_id)
            seen_b.add(pin_b_id)
            pin_links.append(PinLink(pin_a_id=pin_a_id, pin_b_id=pin_b_id))
        pair = ConnectorPair(
            id=new_id(),
            name=name or f"{node_a.name}<->{node_b.name}",
            node_a_id=node_a_id,
            node_b_id=node_b_id,
            links=pin_links,
        )
        self.connector_pairs[pair.id] = pair
        return pair

    def remove_connector_pair(self, pair_id: str) -> None:
        """Remove a connector pair."""
        self.connector_pairs.pop(pair_id, None)

    def mating_endpoint(self, node_id: str, pin_id: str) -> Endpoint | None:
        """Return the linked endpoint on the other half of a connector pair."""
        for pair in self.connector_pairs.values():
            for link in pair.links:
                if pair.node_a_id == node_id and link.pin_a_id == pin_id:
                    return Endpoint(pair.node_b_id, link.pin_b_id)
                if pair.node_b_id == node_id and link.pin_b_id == pin_id:
                    return Endpoint(pair.node_a_id, link.pin_a_id)
        return None

    def pair_for_pin(self, node_id: str, pin_id: str) -> ConnectorPair | None:
        """Return the connector pair that contains *pin_id* of *node_id*."""
        for pair in self.connector_pairs.values():
            for link in pair.links:
                if pair.node_a_id == node_id and link.pin_a_id == pin_id:
                    return pair
                if pair.node_b_id == node_id and link.pin_b_id == pin_id:
                    return pair
        return None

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
        """Remove a node, every wire attached to it and pairs that use it."""
        for wire in self.wires_for_node(node_id):
            self.wires.pop(wire.id, None)
        for pair in list(self.connector_pairs.values()):
            if pair.node_a_id == node_id or pair.node_b_id == node_id:
                self.connector_pairs.pop(pair.id, None)
        self.nodes.pop(node_id, None)

    def remove_wire(self, wire_id: str) -> None:
        """Remove a wire."""
        self.wires.pop(wire_id, None)

    def connections(self) -> set[frozenset[Endpoint]]:
        """Return the connection set (for layout-invariance checks, A3)."""
        return {frozenset((wire.endpoint_a, wire.endpoint_b)) for wire in self.wires.values()}

    def endpoint_label(self, endpoint: Endpoint) -> str:
        """Return a human label like ``ECU-A.X1.1`` for an endpoint.

        Corrupt data (missing pin) yields ``NodeName.?`` instead of raising so
        validation and rendering never crash on a broken project file.
        """
        node = self.nodes.get(endpoint.node_id)
        if node is None:
            return "?"
        pin = next((pin for pin in node.pins if pin.id == endpoint.pin_id), None)
        if pin is None:
            return f"{node.name}.?"
        return f"{node.name}.{pin.code}"
