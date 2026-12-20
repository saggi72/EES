"""M04 · WP4.3: connectivity graph unit tests (pure functions + property test)."""

import random

from msees.shared.connectivity.graph import build_graph, find_path, trace_component


def test_build_graph_edges() -> None:
    graph = build_graph([(1, 2), (2, 3)], [(3, 10)])
    assert graph.has_edge("ep:1", "ep:2")
    assert graph.has_edge("ep:2", "ep:3")
    assert graph.has_edge("ep:3", "splice:10")
    assert graph.number_of_nodes() == 4


def test_trace_component() -> None:
    graph = build_graph([(1, 2), (2, 3), (5, 6)], [])
    assert trace_component(graph, 1) == {1, 2, 3}
    assert trace_component(graph, 5) == {5, 6}
    assert trace_component(graph, 99) == {99}


def test_find_path_through_splice() -> None:
    graph = build_graph([(1, 2), (3, 4)], [(2, 10), (3, 10)])
    path = find_path(graph, 1, 4)
    assert path == ["ep:1", "ep:2", "splice:10", "ep:3", "ep:4"]


def test_find_path_none_when_disconnected() -> None:
    graph = build_graph([(1, 2), (3, 4)], [])
    assert find_path(graph, 1, 4) is None
    assert find_path(graph, 1, 99) is None


def test_trace_component_property() -> None:
    rng = random.Random(42)
    for _ in range(50):
        node_count = rng.randint(2, 12)
        edges = [
            tuple(rng.sample(range(1, node_count + 1), 2))
            for _ in range(rng.randint(0, node_count))
        ]
        graph = build_graph(edges, [])
        for endpoint_id in range(1, node_count + 1):
            component = trace_component(graph, endpoint_id)
            assert endpoint_id in component
            for other in component:
                assert trace_component(graph, other) == component
