"""Net connectivity helpers — union-find over wires and connector pairs.

Pure Python, no Qt. Used by netlist export and JIG derivation (F-B).
"""

from __future__ import annotations

from msees.ui1.domain.model import Project

Key = tuple[str, str]


class UnionFind:
    """Small path-compressing union-find over endpoint keys ``(node_id, pin_id)``."""

    def __init__(self) -> None:
        self.parent: dict[Key, Key] = {}

    def add(self, key: Key) -> None:
        """Register *key* as its own set."""
        self.parent.setdefault(key, key)

    def find(self, key: Key) -> Key:
        """Return the root of *key*."""
        root = key
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[key] != root:
            self.parent[key], key = root, self.parent[key]
        return root

    def union(self, a: Key, b: Key) -> None:
        """Merge the sets of *a* and *b*."""
        root_a, root_b = self.find(a), self.find(b)
        if root_a != root_b:
            self.parent[root_b] = root_a

    def groups(self) -> dict[Key, list[Key]]:
        """Group every registered key by its root."""
        result: dict[Key, list[Key]] = {}
        for key in self.parent:
            result.setdefault(self.find(key), []).append(key)
        return result


def wire_union_find(project: Project) -> UnionFind:
    """Union-find over wire endpoints only (wire-connected subcomponents)."""
    uf = UnionFind()
    for wire in project.wires.values():
        a = (wire.endpoint_a.node_id, wire.endpoint_a.pin_id)
        b = (wire.endpoint_b.node_id, wire.endpoint_b.pin_id)
        uf.add(a)
        uf.add(b)
        uf.union(a, b)
    return uf


def net_union_find(project: Project) -> UnionFind:
    """Union-find over wires plus connector-pair pin links (full nets)."""
    uf = wire_union_find(project)
    for pair in project.connector_pairs.values():
        for link in pair.links:
            a = (pair.node_a_id, link.pin_a_id)
            b = (pair.node_b_id, link.pin_b_id)
            uf.add(a)
            uf.add(b)
            uf.union(a, b)
    return uf
