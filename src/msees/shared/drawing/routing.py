"""SC-06 Drawing routing (M08 · WP8.3).

Orthogonal wire routing between two points on a sheet. Routing produces a
POLYLINE geometry (millimetres); it does not create or change connections —
connection creation goes through ConnectivityService (REQ-FR-015).
"""

from __future__ import annotations


def route_orthogonal(
    x1: float, y1: float, x2: float, y2: float, mid_x: float | None = None
) -> list[list[float]]:
    """Return an orthogonal polyline from (x1, y1) to (x2, y2).

    The route goes horizontally to *mid_x* (default: midpoint), vertically to
    y2, then horizontally to x2. All values in millimetres.
    """
    if mid_x is None:
        mid_x = (x1 + x2) / 2
    points: list[list[float]] = [[x1, y1], [mid_x, y1], [mid_x, y2], [x2, y2]]
    deduped: list[list[float]] = []
    for point in points:
        if not deduped or deduped[-1] != point:
            deduped.append(point)
    return deduped
