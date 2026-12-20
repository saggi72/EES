"""UI-1 netlist export (KiCad-style) — nets from wire connectivity.

Wires sharing an endpoint are merged into one net (union-find). Output is
JSON with format_version, net names and endpoint labels.
"""

from __future__ import annotations

import json
from pathlib import Path

from msees.ui1.domain.model import Endpoint, Project

FORMAT_VERSION = 1


def build_nets(project: Project) -> list[dict[str, object]]:
    """Group wires into nets by shared endpoints (union-find)."""
    parent: dict[tuple[str, str], tuple[str, str]] = {}

    def find(key: tuple[str, str]) -> tuple[str, str]:
        root = key
        while parent[root] != root:
            root = parent[root]
        while parent[key] != root:
            parent[key], key = root, parent[key]
        return root

    def union(a: tuple[str, str], b: tuple[str, str]) -> None:
        root_a, root_b = find(a), find(b)
        if root_a != root_b:
            parent[root_b] = root_a

    for wire in project.wires.values():
        a = (wire.endpoint_a.node_id, wire.endpoint_a.pin_id)
        b = (wire.endpoint_b.node_id, wire.endpoint_b.pin_id)
        parent.setdefault(a, a)
        parent.setdefault(b, b)
        union(a, b)

    groups: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for key in parent:
        groups.setdefault(find(key), []).append(key)

    nets: list[dict[str, object]] = []
    for index, members in enumerate(groups.values(), start=1):
        labels = sorted(
            project.endpoint_label(Endpoint(node_id, pin_id)) for node_id, pin_id in members
        )
        nets.append({"name": f"N{index}", "endpoints": labels})
    return nets


def export_netlist(project: Project, path: Path) -> Path:
    """Write the netlist to *path* as JSON."""
    data = {"format_version": FORMAT_VERSION, "nets": build_nets(project)}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
