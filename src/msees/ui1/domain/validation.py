"""UI-1 validation (professional data checks) — pure Python, no Qt.

Checks: duplicate connections (ERROR) and unconnected pins (WARNING).
"""

from __future__ import annotations

from dataclasses import dataclass

from msees.ui1.domain.model import Project


@dataclass(frozen=True)
class ValidationIssue:
    """One validation finding."""

    severity: str
    code: str
    message: str
    node_id: str | None = None
    wire_id: str | None = None


def validate_project(project: Project) -> list[ValidationIssue]:
    """Return every validation issue of *project* (ERROR first, then WARNING)."""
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
