"""UI-1 scene tests: node sizing (F1) and free-spot search (F7)."""

from msees.ui1.constants import CHAR_W, NODE_PADDING, PIN_RADIUS
from msees.ui1.domain.model import Project
from msees.ui1.scene.geometry import find_free_position, node_size, node_texts, pin_offset
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.routes import route_midpoint, route_points


def test_node_size_fits_longest_text() -> None:
    project = Project()
    node = project.add_node("CONNECTOR", name="X1-LONG-NAME")
    width, height = node_size(node)
    longest = max(len(text) for text in node_texts(node))
    assert width >= longest * CHAR_W + 2 * NODE_PADDING + 2 * PIN_RADIUS


def test_node_height_grows_with_pins() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    mass = project.add_node("MASS")
    assert node_size(ecu)[1] > node_size(mass)[1]


def test_pin_offset_on_right_edge() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    width, _ = node_size(ecu)
    dx, dy = pin_offset(ecu, 0)
    assert dx == width
    assert dy > 0


def test_find_free_position_avoids_overlap() -> None:
    project = Project()
    layout = LayoutModel()
    first = project.add_node("ECU", name="A")
    layout.set(first.id, 0.0, 0.0)
    second = project.add_node("ECU", name="B")
    x, y = find_free_position(project, layout, second, 0.0, 0.0)
    assert (x, y) != (0.0, 0.0)
    width, height = node_size(second)
    assert not (x < width and 0 < x + width and y < height and 0 < y + height)


def test_find_free_position_six_nodes_same_point() -> None:
    project = Project()
    layout = LayoutModel()
    positions: list[tuple[float, float]] = []
    for index in range(6):
        node = project.add_node("ECU", name=f"N{index}")
        x, y = find_free_position(project, layout, node, 100.0, 100.0)
        layout.set(node.id, x, y)
        positions.append((x, y))
    assert len(set(positions)) == 6
    for i, (x1, y1) in enumerate(positions):
        w1, h1 = node_size(project.nodes[list(project.nodes)[i]])
        for j, (x2, y2) in enumerate(positions):
            if i == j:
                continue
            w2, h2 = node_size(project.nodes[list(project.nodes)[j]])
            overlap = x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1
            assert not overlap, f"nodes {i} and {j} overlap"


def test_route_points_orthogonal() -> None:
    points = route_points((0.0, 0.0), (100.0, 50.0))
    assert points[0] == (0.0, 0.0)
    assert points[-1] == (100.0, 50.0)
    for start, end in zip(points, points[1:], strict=False):
        assert start[0] == end[0] or start[1] == end[1]


def test_route_points_custom_bend() -> None:
    points = route_points((0.0, 0.0), (100.0, 50.0), mid_x=30.0)
    assert (30.0, 0.0) in points
    assert (30.0, 50.0) in points


def test_route_midpoint() -> None:
    points = route_points((0.0, 0.0), (100.0, 50.0))
    mid = route_midpoint(points)
    assert mid == (50.0, 25.0)
