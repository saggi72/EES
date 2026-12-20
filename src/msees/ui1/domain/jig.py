"""UI-1 JIG mode (CR-001 R4) — derive a JIG view from selected ECUs.

Keeps the selected ECUs plus power/ground/trace nodes (FUSE, MASS, SPLICE).
Wires between kept nodes are copied; wires leaving the kept set become
BREAKOUT nodes (simulated load / breakout port). Connector pairs (F-B) are
traced through: a net that passes an inline connector pair reaches the ECU
on the other half, and both halves plus the pair link are kept. Pins used
more than once produce warnings. Pure Python, no Qt.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from msees.ui1.domain.layout import LayoutModel
from msees.ui1.domain.model import (
    ConnectorPair,
    Endpoint,
    Node,
    Pin,
    PinLink,
    Project,
    new_id,
)
from msees.ui1.domain.nets import UnionFind, wire_union_find

POWER_KINDS = ("FUSE", "MASS")
TRACE_KINDS = ("SPLICE",)


@dataclass
class JigEntry:
    """One row of the JIG derivation report."""

    kind: str
    ref: str
    detail: str = ""


@dataclass
class JigResult:
    """The derived JIG view plus its report."""

    project: Project
    layout: LayoutModel
    entries: list[JigEntry] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    external_count: int = 0


def _reached_subcomponents(
    project: Project, base_kept: set[str]
) -> tuple[set[tuple[str, str]], UnionFind]:
    """Return wire-subcomponent roots reached from *base_kept* through pairs.

    A connector-pair link bridges two wire subcomponents; starting from the
    subcomponents that contain a kept node, the traversal cascades through
    every pair link until stable.
    """
    uf = wire_union_find(project)
    reached: set[tuple[str, str]] = set()
    for node_id in base_kept:
        for pin in project.nodes[node_id].pins:
            key = (node_id, pin.id)
            uf.add(key)
            reached.add(uf.find(key))
    changed = True
    while changed:
        changed = False
        for pair in project.connector_pairs.values():
            for link in pair.links:
                key_a = (pair.node_a_id, link.pin_a_id)
                key_b = (pair.node_b_id, link.pin_b_id)
                uf.add(key_a)
                uf.add(key_b)
                root_a, root_b = uf.find(key_a), uf.find(key_b)
                if root_a in reached and root_b not in reached:
                    reached.add(root_b)
                    changed = True
                elif root_b in reached and root_a not in reached:
                    reached.add(root_a)
                    changed = True
    return reached, uf


def jig_scope(project: Project, ecu_ids: list[str]) -> tuple[set[str], set[str]]:
    """Return (kept node ids, kept connector-pair ids) for a JIG derivation.

    Keeps the selected ECUs plus power/trace nodes, then traces through
    connector pairs: both halves and the far ECU join the kept set.
    """
    if not ecu_ids:
        raise ValueError("Chọn ít nhất một ECU")
    base_kept: set[str] = set(ecu_ids)
    for node in project.nodes.values():
        if node.kind in POWER_KINDS or node.kind in TRACE_KINDS:
            base_kept.add(node.id)

    reached, uf = _reached_subcomponents(project, base_kept)

    kept_ids: set[str] = set(base_kept)
    # ECUs reached through a connector pair (or directly in a reached subcomponent).
    for node in project.nodes.values():
        if node.kind != "ECU" or node.id in kept_ids:
            continue
        if any(
            (node.id, pin.id) in uf.parent and uf.find((node.id, pin.id)) in reached
            for pin in node.pins
        ):
            kept_ids.add(node.id)
    # Connector halves of pairs that sit on a reached net.
    kept_pair_ids: set[str] = set()
    for pair in project.connector_pairs.values():
        pair_reached = False
        for link in pair.links:
            key_a = (pair.node_a_id, link.pin_a_id)
            key_b = (pair.node_b_id, link.pin_b_id)
            if uf.find(key_a) in reached or uf.find(key_b) in reached:
                pair_reached = True
                break
        if pair_reached:
            kept_pair_ids.add(pair.id)
            kept_ids.add(pair.node_a_id)
            kept_ids.add(pair.node_b_id)
    return kept_ids, kept_pair_ids


def derive_jig(project: Project, layout: LayoutModel, ecu_ids: list[str]) -> JigResult:
    """Derive a JIG view keeping *ecu_ids* plus power, trace and pair nodes."""
    kept_ids, kept_pair_ids = jig_scope(project, ecu_ids)

    result = JigResult(project=Project(), layout=LayoutModel())
    node_map: dict[str, str] = {}
    pin_map: dict[str, str] = {}
    for node_id in kept_ids:
        node = project.nodes[node_id]
        clone = Node(id=new_id(), kind=node.kind, name=node.name, pins=[])
        node_map[node_id] = clone.id
        for pin in node.pins:
            new_pin = Pin(id=new_id(), code=pin.code, signal_name=pin.signal_name)
            pin_map[pin.id] = new_pin.id
            clone.pins.append(new_pin)
        result.project.nodes[clone.id] = clone
        x, y = layout.get(node_id)
        result.layout.set(clone.id, x, y)
        kind_label = "POWER" if node.kind in POWER_KINDS else "KEPT"
        result.entries.append(JigEntry(kind_label, node.name, node.kind))
    breakout_count = 0
    pin_usage: dict[tuple[str, str], int] = {}
    for wire in project.wires.values():
        a_kept = wire.endpoint_a.node_id in kept_ids
        b_kept = wire.endpoint_b.node_id in kept_ids
        if not a_kept and not b_kept:
            continue
        if a_kept and b_kept:
            result.project.add_wire(
                Endpoint(
                    node_map[wire.endpoint_a.node_id],
                    pin_map[wire.endpoint_a.pin_id],
                ),
                Endpoint(
                    node_map[wire.endpoint_b.node_id],
                    pin_map[wire.endpoint_b.pin_id],
                ),
                wire_number=wire.wire_number,
                segment_ref=wire.segment_ref,
                cross_section=wire.cross_section,
                color=wire.color,
                wire_type=wire.wire_type,
            )
            for endpoint in (wire.endpoint_a, wire.endpoint_b):
                key = (endpoint.node_id, endpoint.pin_id)
                pin_usage[key] = pin_usage.get(key, 0) + 1
            continue
        kept_endpoint = wire.endpoint_a if a_kept else wire.endpoint_b
        outside_endpoint = wire.endpoint_b if a_kept else wire.endpoint_a
        breakout_count += 1
        outside_node = project.nodes[outside_endpoint.node_id]
        breakout = Node(
            id=new_id(),
            kind="CROSS_REF",
            name=f"BREAKOUT-{breakout_count}",
            pins=[Pin(id=new_id(), code="P1", signal_name=outside_node.name)],
        )
        result.project.nodes[breakout.id] = breakout
        ox, oy = layout.get(outside_endpoint.node_id)
        result.layout.set(breakout.id, ox, oy)
        result.project.add_wire(
            Endpoint(
                node_map[kept_endpoint.node_id],
                pin_map[kept_endpoint.pin_id],
            ),
            Endpoint(breakout.id, breakout.pins[0].id),
            segment_ref=wire.segment_ref,
            cross_section=wire.cross_section,
            color=wire.color,
            wire_type=wire.wire_type,
        )
        result.entries.append(JigEntry("BREAKOUT", breakout.name, outside_node.name))
    result.external_count = breakout_count
    for pair in project.connector_pairs.values():
        if pair.id not in kept_pair_ids:
            continue
        pair_clone = ConnectorPair(
            id=new_id(),
            name=pair.name,
            node_a_id=node_map[pair.node_a_id],
            node_b_id=node_map[pair.node_b_id],
            links=[
                PinLink(pin_a_id=pin_map[link.pin_a_id], pin_b_id=pin_map[link.pin_b_id])
                for link in pair.links
            ],
        )
        result.project.connector_pairs[pair_clone.id] = pair_clone
        result.entries.append(JigEntry("PAIR", pair.name, "connector pair"))
    for (node_id, pin_id), count in pin_usage.items():
        if count > 1:
            node = project.nodes[node_id]
            pin = project.pin(node_id, pin_id)
            result.warnings.append(f"Pin bị dùng {count} lần: {node.name}.{pin.code}")
    return result
