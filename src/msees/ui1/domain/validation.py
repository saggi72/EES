"""UI-1 validation (professional data checks) — pure Python, no Qt.

Rules:
- VAL-001 ERROR   duplicate connection between two endpoints
- VAL-002 WARNING pin not connected
- VAL-003 WARNING wire missing its wire number
- VAL-004 ERROR   same wire number on two wires of different nets
- VAL-005 ERROR   wire with an open end (endpoint does not resolve)
- VAL-006 WARNING cross-section above the configured limit (default TBD = off)
- VAL-007 WARNING splice with fewer than two wires
- VAL-008 WARNING fuse without an output wire
- VAL-009 WARNING pin used by more than one wire (duplicate assignment)
- VAL-010 WARNING mass/ground node not connected
- VAL-011 ERROR   two nodes share the same device name
- VAL-012 ERROR   power source (BATTERY) wired directly to mass/ground

Thresholds are configurable (``ValidationConfig``); the default is TBD, so
VAL-006 stays silent until a limit is configured — nothing is invented.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from msees.ui1.domain.model import Endpoint, Project
from msees.ui1.domain.nets import net_union_find

SEVERITIES = ("ERROR", "WARNING", "INFO")


@dataclass(frozen=True)
class ValidationIssue:
    """One validation finding."""

    severity: str
    code: str
    message: str
    node_id: str | None = None
    wire_id: str | None = None


@dataclass
class ValidationConfig:
    """Configurable thresholds; empty means TBD (rule inactive)."""

    max_cross_section_by_kind: dict[str, float] = field(default_factory=dict)

    def max_cross_section(self, kind: str) -> float | None:
        """Return the allowed cross-section for *kind* (None = TBD)."""
        return self.max_cross_section_by_kind.get(kind)


def load_validation_config(path: Path) -> ValidationConfig:
    """Load thresholds from JSON; missing/broken files give the TBD default."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ValidationConfig()
    limits = data.get("max_cross_section_by_kind")
    if not isinstance(limits, dict):
        return ValidationConfig()
    parsed: dict[str, float] = {}
    for kind, value in limits.items():
        try:
            parsed[str(kind)] = float(value)
        except (TypeError, ValueError):
            continue
    return ValidationConfig(max_cross_section_by_kind=parsed)


def _resolve(project: Project, endpoint: Endpoint) -> bool:
    """Return True when *endpoint* points at an existing node and pin."""
    node = project.nodes.get(endpoint.node_id)
    if node is None:
        return False
    return any(pin.id == endpoint.pin_id for pin in node.pins)


def _cross_section_value(text: str) -> float | None:
    """Parse a cross-section string like ``0.35`` (None when not numeric)."""
    try:
        return float(text.replace(",", "."))
    except (AttributeError, ValueError):
        return None


def validate_project(
    project: Project, config: ValidationConfig | None = None
) -> list[ValidationIssue]:
    """Return every validation issue of *project* (ERROR first, then WARNING)."""
    config = config or ValidationConfig()
    issues: list[ValidationIssue] = []
    issues.extend(_check_duplicate_connections(project))
    issues.extend(_check_wire_numbers(project))
    issues.extend(_check_wire_number_conflicts(project))
    issues.extend(_check_open_ends(project))
    issues.extend(_check_cross_section(project, config))
    issues.extend(_check_splices(project))
    issues.extend(_check_fuses(project))
    issues.extend(_check_duplicate_pin_usage(project))
    issues.extend(_check_masses(project))
    issues.extend(_check_unconnected_pins(project))
    issues.extend(_check_duplicate_names(project))
    issues.extend(_check_power_short(project))
    order = {severity: index for index, severity in enumerate(SEVERITIES)}
    issues.sort(key=lambda issue: order.get(issue.severity, len(SEVERITIES)))
    return issues


def _check_duplicate_connections(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    seen: dict[frozenset[tuple[str, str]], str] = {}
    for wire in project.wires.values():
        key = frozenset(
            (
                (wire.endpoint_a.node_id, wire.endpoint_a.pin_id),
                (wire.endpoint_b.node_id, wire.endpoint_b.pin_id),
            )
        )
        if key in seen:
            issues.append(
                ValidationIssue(
                    "ERROR",
                    "VAL-001",
                    "Trùng kết nối giữa "
                    f"{project.endpoint_label(wire.endpoint_a)} và "
                    f"{project.endpoint_label(wire.endpoint_b)}",
                    wire_id=wire.id,
                )
            )
        else:
            seen[key] = wire.id
    return issues


def _check_wire_numbers(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for wire in project.wires.values():
        if not wire.segment_ref and not wire.wire_number:
            issues.append(
                ValidationIssue(
                    "WARNING",
                    "VAL-003",
                    "Dây thiếu số dây: "
                    f"{project.endpoint_label(wire.endpoint_a)} — "
                    f"{project.endpoint_label(wire.endpoint_b)}",
                    wire_id=wire.id,
                )
            )
    return issues


def _check_open_ends(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for wire in project.wires.values():
        open_ends = [
            endpoint
            for endpoint in (wire.endpoint_a, wire.endpoint_b)
            if not _resolve(project, endpoint)
        ]
        if open_ends:
            labels = ", ".join(project.endpoint_label(endpoint) for endpoint in open_ends)
            issues.append(
                ValidationIssue(
                    "ERROR",
                    "VAL-005",
                    f"Dây một đầu hở: {labels}",
                    wire_id=wire.id,
                )
            )
    return issues


def _check_cross_section(project: Project, config: ValidationConfig) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for wire in project.wires.values():
        value = _cross_section_value(wire.cross_section)
        if value is None:
            continue
        for endpoint in (wire.endpoint_a, wire.endpoint_b):
            node = project.nodes.get(endpoint.node_id)
            if node is None:
                continue
            limit = config.max_cross_section(node.kind)
            if limit is not None and value > limit:
                issues.append(
                    ValidationIssue(
                        "WARNING",
                        "VAL-006",
                        f"Tiết diện {wire.cross_section} vượt mức {limit:g} của "
                        f"{node.kind} {node.name}",
                        node_id=node.id,
                        wire_id=wire.id,
                    )
                )
                break
    return issues


def _check_splices(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for node in project.nodes.values():
        if node.kind != "SPLICE":
            continue
        count = len(project.wires_for_node(node.id))
        if count < 2:
            issues.append(
                ValidationIssue(
                    "WARNING",
                    "VAL-007",
                    f"Splice dưới 2 dây: {node.name} ({count} dây)",
                    node_id=node.id,
                )
            )
    return issues


def _check_fuses(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for node in project.nodes.values():
        if node.kind != "FUSE":
            continue
        out_pins = [pin for pin in node.pins if pin.code.upper() == "OUT"]
        if not out_pins:
            issues.append(
                ValidationIssue(
                    "WARNING",
                    "VAL-008",
                    f"Fuse không có cổng ra: {node.name}",
                    node_id=node.id,
                )
            )
            continue
        out_ids = {pin.id for pin in out_pins}
        connected = any(
            (wire.endpoint_a.node_id == node.id and wire.endpoint_a.pin_id in out_ids)
            or (wire.endpoint_b.node_id == node.id and wire.endpoint_b.pin_id in out_ids)
            for wire in project.wires.values()
        )
        if not connected:
            issues.append(
                ValidationIssue(
                    "WARNING",
                    "VAL-008",
                    f"Fuse không có cổng ra: {node.name} (OUT chưa nối)",
                    node_id=node.id,
                )
            )
    return issues


def _check_duplicate_pin_usage(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    usage: dict[tuple[str, str], int] = {}
    for wire in project.wires.values():
        for endpoint in (wire.endpoint_a, wire.endpoint_b):
            key = (endpoint.node_id, endpoint.pin_id)
            usage[key] = usage.get(key, 0) + 1
    for (node_id, pin_id), count in usage.items():
        if count <= 1:
            continue
        node = project.nodes.get(node_id)
        if node is None:
            continue
        pin = next((pin for pin in node.pins if pin.id == pin_id), None)
        if pin is None:
            continue
        issues.append(
            ValidationIssue(
                "WARNING",
                "VAL-009",
                f"Pin gán trùng: {node.name}.{pin.code} dùng {count} lần",
                node_id=node_id,
            )
        )
    return issues


def _check_masses(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for node in project.nodes.values():
        if node.kind not in ("MASS", "GROUND"):
            continue
        if not project.wires_for_node(node.id):
            issues.append(
                ValidationIssue(
                    "WARNING",
                    "VAL-010",
                    f"Mass không nối: {node.name}",
                    node_id=node.id,
                )
            )
    return issues


def _check_duplicate_names(project: Project) -> list[ValidationIssue]:
    """VAL-011: two nodes share the same device name (ambiguous references)."""
    issues: list[ValidationIssue] = []
    by_name: dict[str, list[str]] = {}
    for node in project.nodes.values():
        by_name.setdefault(node.name.strip().lower(), []).append(node.id)
    for _name, node_ids in by_name.items():
        if len(node_ids) < 2:
            continue
        for node_id in node_ids[1:]:
            node = project.nodes[node_id]
            issues.append(
                ValidationIssue(
                    "ERROR",
                    "VAL-011",
                    f"Trùng tên thiết bị: {node.name} ({len(node_ids)} nút)",
                    node_id=node_id,
                )
            )
    return issues


def _check_power_short(project: Project) -> list[ValidationIssue]:
    """VAL-012: a BATTERY wired directly to a MASS/GROUND node (short circuit)."""
    issues: list[ValidationIssue] = []
    ground_kinds = ("MASS", "GROUND")
    for wire in project.wires.values():
        node_a = project.nodes.get(wire.endpoint_a.node_id)
        node_b = project.nodes.get(wire.endpoint_b.node_id)
        if node_a is None or node_b is None:
            continue
        pair = {node_a.kind, node_b.kind}
        if "BATTERY" in pair and pair & set(ground_kinds):
            issues.append(
                ValidationIssue(
                    "ERROR",
                    "VAL-012",
                    f"Ngắn mạch nguồn–mass: {node_a.name} — {node_b.name}",
                    wire_id=wire.id,
                )
            )
    return issues


def _check_unconnected_pins(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    connected: set[tuple[str, str]] = set()
    for wire in project.wires.values():
        connected.add((wire.endpoint_a.node_id, wire.endpoint_a.pin_id))
        connected.add((wire.endpoint_b.node_id, wire.endpoint_b.pin_id))
    for node in project.nodes.values():
        for pin in node.pins:
            if (node.id, pin.id) not in connected:
                issues.append(
                    ValidationIssue(
                        "WARNING",
                        "VAL-002",
                        f"Pin chưa nối: {node.name}.{pin.code}",
                        node_id=node.id,
                    )
                )
    return issues


def _check_wire_number_conflicts(project: Project) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for number, _wire_a_id, wire_b_id in wire_number_conflicts(project):
        issues.append(
            ValidationIssue(
                "ERROR",
                "VAL-004",
                f"Số dây trùng giữa hai net khác nhau: {number}",
                wire_id=wire_b_id,
            )
        )
    return issues


def wire_number_conflicts(project: Project) -> list[tuple[str, str, str]]:
    """Return (number, wire_a, wire_b) for numbers shared by different nets."""
    uf = net_union_find(project)
    by_number: dict[str, list[str]] = {}
    for wire in project.wires.values():
        number = wire.segment_ref or wire.wire_number
        if number:
            by_number.setdefault(number, []).append(wire.id)
    conflicts: list[tuple[str, str, str]] = []
    for number, wire_ids in by_number.items():
        for index, first in enumerate(wire_ids):
            for second in wire_ids[index + 1 :]:
                wire_a = project.wires[first]
                wire_b = project.wires[second]
                root_a = uf.find((wire_a.endpoint_a.node_id, wire_a.endpoint_a.pin_id))
                root_b = uf.find((wire_b.endpoint_a.node_id, wire_b.endpoint_a.pin_id))
                if root_a != root_b:
                    conflicts.append((number, first, second))
    return conflicts
