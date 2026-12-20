"""UI-1 JIG mode (CR-001 R4) — derive a JIG view from selected ECUs.

Keeps the selected ECUs plus power/ground/trace nodes (FUSE, MASS, SPLICE).
Wires between kept nodes are copied; wires leaving the kept set become
BREAKOUT nodes (simulated load / breakout port). Pins used more than once
produce warnings. Pure Python, no Qt.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from msees.ui1.domain.layout import LayoutModel
from msees.ui1.domain.model import Endpoint, Node, Pin, Project, new_id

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


def derive_jig(project: Project, layout: LayoutModel, ecu_ids: list[str]) -> JigResult:
    """Derive a JIG view keeping *ecu_ids* plus power and trace nodes."""
    if not ecu_ids:
        raise ValueError("Chọn ít nhất một ECU")
    kept_ids: set[str] = set(ecu_ids)
    for node in project.nodes.values():
        if node.kind in POWER_KINDS or node.kind in TRACE_KINDS:
            kept_ids.add(node.id)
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
    for (node_id, pin_id), count in pin_usage.items():
        if count > 1:
            node = project.nodes[node_id]
            pin = project.pin(node_id, pin_id)
            result.warnings.append(f"Pin bị dùng {count} lần: {node.name}.{pin.code}")
    return result
