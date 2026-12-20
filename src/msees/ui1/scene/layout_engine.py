"""UI-1 automatic layout (F-E) — deterministic, keeps pinned nodes.

Zones: power sources and mass/ground go to the left column, ECUs and traces
(SPLICE, LOAD, CROSS_REF, BREAKOUT) to the middle column, peripheral
connectors to the bottom row. Ordering inside a column follows the
barycenter of the connected nodes in the previous zone (crossing reduction)
with a stable name/id tie-break, so the same input always gives the same
output. Pinned nodes keep their position and unpinned nodes are placed
around them without overlap. Pure Python, no Qt.
"""

from __future__ import annotations

from msees.ui1.domain.model import Node, Project
from msees.ui1.scene.geometry import node_size
from msees.ui1.scene.layout import LayoutModel

LEFT_KINDS = ("BATTERY", "FUSE", "MASS", "GROUND")
BOTTOM_KINDS = ("CONNECTOR",)

ORIGIN_X = 40.0
ORIGIN_Y = 40.0
COLUMN_GAP = 80.0
ROW_GAP = 30.0
PLACE_MARGIN = 10.0


def zone_of(kind: str) -> int:
    """Return the layout zone: 0 = left, 1 = middle, 2 = bottom."""
    if kind in LEFT_KINDS:
        return 0
    if kind in BOTTOM_KINDS:
        return 2
    return 1


def _connected_ids(project: Project, node_id: str) -> list[str]:
    """Return ids of nodes connected to *node_id* by wires or connector pairs."""
    result: list[str] = []
    for wire in project.wires.values():
        if wire.endpoint_a.node_id == node_id:
            result.append(wire.endpoint_b.node_id)
        elif wire.endpoint_b.node_id == node_id:
            result.append(wire.endpoint_a.node_id)
    for pair in project.connector_pairs.values():
        if pair.node_a_id == node_id:
            result.append(pair.node_b_id)
        elif pair.node_b_id == node_id:
            result.append(pair.node_a_id)
    return result


def _overlaps_placed(
    node: Node,
    x: float,
    y: float,
    placed: dict[str, tuple[float, float, float, float]],
    margin: float,
) -> bool:
    """Return True when *node* at (x, y) overlaps any placed rectangle."""
    width, height = node_size(node)
    for ox, oy, ow, oh in placed.values():
        if (
            x < ox + ow + margin
            and ox < x + width + margin
            and y < oy + oh + margin
            and oy < y + height + margin
        ):
            return True
    return False


def _free_spot(
    node: Node,
    x: float,
    y: float,
    placed: dict[str, tuple[float, float, float, float]],
    margin: float = PLACE_MARGIN,
) -> tuple[float, float]:
    """Return the nearest free spot around (x, y) avoiding placed rectangles."""
    if not _overlaps_placed(node, x, y, placed, margin):
        return x, y
    step = 10.0
    for ring in range(1, 200):
        for dx in range(-ring, ring + 1):
            for dy in range(-ring, ring + 1):
                if max(abs(dx), abs(dy)) != ring:
                    continue
                nx = x + dx * step
                ny = y + dy * step
                if not _overlaps_placed(node, nx, ny, placed, margin):
                    return nx, ny
    return x, y + 2000.0


def compute_auto_layout(
    project: Project,
    layout: LayoutModel,
    pinned: set[str] | None = None,
) -> dict[str, tuple[float, float]]:
    """Return new positions for every unpinned node (deterministic)."""
    pinned = pinned or set()
    nodes = project.nodes
    left = sorted(
        (node for node in nodes.values() if zone_of(node.kind) == 0),
        key=lambda node: (node.name, node.id),
    )
    middle = [node for node in nodes.values() if zone_of(node.kind) == 1]
    bottom = [node for node in nodes.values() if zone_of(node.kind) == 2]

    left_order = {node.id: index for index, node in enumerate(left)}

    def middle_key(node: Node) -> tuple[float, str, str]:
        anchors = [
            left_order[other]
            for other in _connected_ids(project, node.id)
            if other in left_order
        ]
        barycenter = sum(anchors) / len(anchors) if anchors else float(len(left))
        return (barycenter, node.name, node.id)

    middle.sort(key=middle_key)
    middle_order = {node.id: index for index, node in enumerate(middle)}

    def bottom_key(node: Node) -> tuple[float, str, str]:
        anchors = [
            middle_order[other]
            for other in _connected_ids(project, node.id)
            if other in middle_order
        ]
        barycenter = sum(anchors) / len(anchors) if anchors else float(len(middle))
        return (barycenter, node.name, node.id)

    bottom.sort(key=bottom_key)

    proposed: dict[str, tuple[float, float]] = {}
    y = ORIGIN_Y
    max_left_w = 0.0
    for node in left:
        width, height = node_size(node)
        proposed[node.id] = (ORIGIN_X, y)
        y += height + ROW_GAP
        max_left_w = max(max_left_w, width)
    left_bottom = y

    middle_x = ORIGIN_X + max_left_w + COLUMN_GAP
    y = ORIGIN_Y
    for node in middle:
        _width, height = node_size(node)
        proposed[node.id] = (middle_x, y)
        y += height + ROW_GAP
    middle_bottom = y

    bottom_y = max(left_bottom, middle_bottom) + COLUMN_GAP
    x = ORIGIN_X
    for node in bottom:
        width, _height = node_size(node)
        proposed[node.id] = (x, bottom_y)
        x += width + COLUMN_GAP

    placed: dict[str, tuple[float, float, float, float]] = {}
    for node_id in pinned:
        if node_id in nodes and node_id in layout.positions:
            px, py = layout.get(node_id)
            width, height = node_size(nodes[node_id])
            placed[node_id] = (px, py, width, height)

    result: dict[str, tuple[float, float]] = {}
    for node_id, (x, y) in proposed.items():
        if node_id in pinned:
            continue
        node = nodes[node_id]
        fx, fy = _free_spot(node, x, y, placed)
        result[node_id] = (fx, fy)
        width, height = node_size(node)
        placed[node_id] = (fx, fy, width, height)
    return result
