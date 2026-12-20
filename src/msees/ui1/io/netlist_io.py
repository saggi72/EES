"""UI-1 netlist export (KiCad-style) — nets from wire + connector-pair connectivity.

Wires sharing an endpoint and pins mated by a connector pair are merged into
one net (union-find). Output is JSON with format_version, net names and
endpoint labels.
"""

from __future__ import annotations

import json
from pathlib import Path

from msees.ui1.domain.model import Endpoint, Project
from msees.ui1.domain.nets import net_union_find

FORMAT_VERSION = 1


def build_nets(project: Project) -> list[dict[str, object]]:
    """Group wires and connector-pair links into nets (union-find)."""
    uf = net_union_find(project)
    nets: list[dict[str, object]] = []
    for index, members in enumerate(uf.groups().values(), start=1):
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
