"""UI-1 project file (F9) — JSON with format_version, engineering and layout
stored in separate sections. Pure Python, no Qt.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from msees.ui1.domain.model import ConnectorPair, Endpoint, Node, Pin, PinLink, Project, Wire
from msees.ui1.scene.layout import LayoutModel

FORMAT_VERSION = 2
SUPPORTED_VERSIONS = (1, 2)


def project_to_dict(
    project: Project, layout: LayoutModel, wire_bends: dict[str, float]
) -> dict[str, Any]:
    """Serialise the project into a JSON-ready dict."""
    return {
        "format_version": FORMAT_VERSION,
        "engineering": {
            "nodes": [
                {
                    "id": node.id,
                    "kind": node.kind,
                    "name": node.name,
                    "pins": [
                        {"id": pin.id, "code": pin.code, "signal_name": pin.signal_name}
                        for pin in node.pins
                    ],
                }
                for node in project.nodes.values()
            ],
            "wires": [
                {
                    "id": wire.id,
                    "endpoint_a": {
                        "node_id": wire.endpoint_a.node_id,
                        "pin_id": wire.endpoint_a.pin_id,
                    },
                    "endpoint_b": {
                        "node_id": wire.endpoint_b.node_id,
                        "pin_id": wire.endpoint_b.pin_id,
                    },
                    "wire_number": wire.wire_number,
                    "segment_ref": wire.segment_ref,
                    "cross_section": wire.cross_section,
                    "color": wire.color,
                    "wire_type": wire.wire_type,
                }
                for wire in project.wires.values()
            ],
            "connector_pairs": [
                {
                    "id": pair.id,
                    "name": pair.name,
                    "node_a_id": pair.node_a_id,
                    "node_b_id": pair.node_b_id,
                    "links": [
                        {"pin_a_id": link.pin_a_id, "pin_b_id": link.pin_b_id}
                        for link in pair.links
                    ],
                }
                for pair in project.connector_pairs.values()
            ],
        },
        "layout": {
            "positions": {node_id: [x, y] for node_id, (x, y) in layout.positions.items()},
            "wire_bends": dict(wire_bends),
        },
    }


def dict_to_project(
    data: dict[str, Any],
) -> tuple[Project, LayoutModel, dict[str, float]]:
    """Rebuild (project, layout, wire_bends) from a JSON-ready dict."""
    version = data.get("format_version")
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"Unsupported format_version: {version!r}")
    project = Project()
    for node_data in data["engineering"]["nodes"]:
        node = Node(
            id=node_data["id"],
            kind=node_data["kind"],
            name=node_data["name"],
            pins=[
                Pin(id=pin["id"], code=pin["code"], signal_name=pin["signal_name"])
                for pin in node_data["pins"]
            ],
        )
        project.nodes[node.id] = node
    for wire_data in data["engineering"]["wires"]:
        wire = Wire(
            id=wire_data["id"],
            endpoint_a=Endpoint(
                node_id=wire_data["endpoint_a"]["node_id"],
                pin_id=wire_data["endpoint_a"]["pin_id"],
            ),
            endpoint_b=Endpoint(
                node_id=wire_data["endpoint_b"]["node_id"],
                pin_id=wire_data["endpoint_b"]["pin_id"],
            ),
            wire_number=wire_data.get("wire_number", ""),
            segment_ref=wire_data.get("segment_ref", ""),
            cross_section=wire_data.get("cross_section", ""),
            color=wire_data.get("color", ""),
            wire_type=wire_data.get("wire_type", ""),
        )
        project.wires[wire.id] = wire
    for pair_data in data["engineering"].get("connector_pairs", []):
        pair = ConnectorPair(
            id=pair_data["id"],
            name=pair_data["name"],
            node_a_id=pair_data["node_a_id"],
            node_b_id=pair_data["node_b_id"],
            links=[
                PinLink(pin_a_id=link["pin_a_id"], pin_b_id=link["pin_b_id"])
                for link in pair_data.get("links", [])
            ],
        )
        project.connector_pairs[pair.id] = pair
    layout = LayoutModel()
    for node_id, position in data["layout"]["positions"].items():
        layout.set(node_id, float(position[0]), float(position[1]))
    wire_bends = {wire_id: float(mid_x) for wire_id, mid_x in data["layout"]["wire_bends"].items()}
    return project, layout, wire_bends


def save_project(
    project: Project,
    layout: LayoutModel,
    wire_bends: dict[str, float],
    path: Path,
) -> Path:
    """Write the project to *path* as JSON."""
    data = project_to_dict(project, layout, wire_bends)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_project(path: Path) -> tuple[Project, LayoutModel, dict[str, float]]:
    """Read a project from *path*."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return dict_to_project(data)
