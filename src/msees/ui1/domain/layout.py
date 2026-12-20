"""UI-1 layout model (F6/F7) — node positions in millimetres, no Qt.

Lives in the domain package so engineering derivation (JIG) can use it
without creating a domain -> scene import cycle.
"""

from __future__ import annotations


class LayoutModel:
    """Node positions keyed by node UUID (millimetres)."""

    def __init__(self) -> None:
        self.positions: dict[str, tuple[float, float]] = {}

    def set(self, node_id: str, x: float, y: float) -> None:
        """Store the position of *node_id*."""
        self.positions[node_id] = (x, y)

    def get(self, node_id: str) -> tuple[float, float]:
        """Return the position of *node_id* (origin when unknown)."""
        return self.positions.get(node_id, (0.0, 0.0))

    def remove(self, node_id: str) -> None:
        """Forget the position of *node_id*."""
        self.positions.pop(node_id, None)
