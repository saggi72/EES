"""UI-1 node geometry (F1/F7) — sizes from labels/pins and free-spot search.

F1: node width grows with the longest text (header or pin row) so labels are
never cut; height grows with the pin count. F7: dropping at an occupied spot
searches outward for the nearest free position.
"""

from __future__ import annotations

import math

from msees.ui1.constants import (
    CHAR_W,
    DROP_MARGIN,
    NODE_HEADER_H,
    NODE_MIN_W,
    NODE_PADDING,
    PIN_RADIUS,
    PIN_ROW_H,
    SNAP_MM,
)
from msees.ui1.domain.model import Node, Project
from msees.ui1.scene.layout import LayoutModel


def node_texts(node: Node) -> list[str]:
    """Return every text drawn on the node (header + pin rows)."""
    header = f"{node.kind} {node.name}"
    rows = [f"{pin.code}  {pin.signal_name}".rstrip() for pin in node.pins]
    return [header, *rows]


def node_size(node: Node) -> tuple[float, float]:
    """Return (width, height) in millimetres, sized to fit all texts and pins."""
    longest = max(len(text) for text in node_texts(node))
    width = max(NODE_MIN_W, longest * CHAR_W + 2 * NODE_PADDING + 2 * PIN_RADIUS + 4)
    height = NODE_HEADER_H + len(node.pins) * PIN_ROW_H + NODE_PADDING
    return width, height


def node_rect(node: Node, x: float, y: float) -> tuple[float, float, float, float]:
    """Return the node rectangle (x, y, width, height) in millimetres."""
    width, height = node_size(node)
    return x, y, width, height


def pin_offset(node: Node, pin_index: int) -> tuple[float, float]:
    """Return the pin centre offset from the node origin (right edge, row centre)."""
    width, _ = node_size(node)
    row_y = NODE_HEADER_H + pin_index * PIN_ROW_H + PIN_ROW_H / 2
    return width, row_y


def _overlaps(
    project: Project,
    layout: LayoutModel,
    node: Node,
    x: float,
    y: float,
    margin: float,
) -> bool:
    width, height = node_size(node)
    for other_id, other in project.nodes.items():
        if other_id == node.id:
            continue
        ox, oy = layout.get(other_id)
        ow, oh = node_size(other)
        if (
            x < ox + ow + margin
            and ox < x + width + margin
            and y < oy + oh + margin
            and oy < y + height + margin
        ):
            return True
    return False


def rotate_point(
    x: float, y: float, cx: float, cy: float, angle_deg: float
) -> tuple[float, float]:
    """Rotate (x, y) around (cx, cy) by *angle_deg* degrees (CCW positive)."""
    angle = math.radians(angle_deg)
    dx = x - cx
    dy = y - cy
    return (
        cx + dx * math.cos(angle) - dy * math.sin(angle),
        cy + dx * math.sin(angle) + dy * math.cos(angle),
    )


def mirror_point(
    x: float, y: float, x1: float, y1: float, x2: float, y2: float
) -> tuple[float, float]:
    """Reflect (x, y) across the line through (x1, y1)-(x2, y2)."""
    dx = x2 - x1
    dy = y2 - y1
    length_sq = dx * dx + dy * dy
    if length_sq == 0.0:
        return x, y
    t = ((x - x1) * dx + (y - y1) * dy) / length_sq
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return 2 * proj_x - x, 2 * proj_y - y


def find_free_position(
    project: Project,
    layout: LayoutModel,
    node: Node,
    desired_x: float,
    desired_y: float,
    margin: float = DROP_MARGIN,
) -> tuple[float, float]:
    """Return the nearest free position (snapped) for *node* around the desired spot."""
    x = round(desired_x / SNAP_MM) * SNAP_MM
    y = round(desired_y / SNAP_MM) * SNAP_MM
    if not _overlaps(project, layout, node, x, y, margin):
        return x, y
    for ring in range(1, 120):
        for dx in range(-ring, ring + 1):
            for dy in range(-ring, ring + 1):
                if max(abs(dx), abs(dy)) != ring:
                    continue
                nx = x + dx * SNAP_MM
                ny = y + dy * SNAP_MM
                if not _overlaps(project, layout, node, nx, ny, margin):
                    return nx, ny
    return x, y + 1000.0
