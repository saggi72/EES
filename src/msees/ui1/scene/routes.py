"""UI-1 wire routing (F2) — orthogonal routes with an adjustable bend point."""

from __future__ import annotations

Point = tuple[float, float]


def route_points(start: Point, end: Point, mid_x: float | None = None) -> list[Point]:
    """Return an orthogonal polyline from *start* to *end*.

    The route goes horizontally to *mid_x* (default: midpoint), vertically to
    the end row, then horizontally to *end*. Consecutive duplicate points are
    removed.
    """
    if mid_x is None:
        mid_x = (start[0] + end[0]) / 2
    points: list[Point] = [start, (mid_x, start[1]), (mid_x, end[1]), end]
    deduped: list[Point] = []
    for point in points:
        if not deduped or deduped[-1] != point:
            deduped.append(point)
    return deduped


def route_midpoint(points: list[Point]) -> Point:
    """Return the midpoint of the middle segment (label anchor)."""
    if len(points) < 2:
        return points[0] if points else (0.0, 0.0)
    middle = len(points) // 2
    start = points[middle - 1]
    end = points[middle]
    return ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)


def wire_length(points: list[Point]) -> float:
    """Return the total length of an orthogonal polyline in millimetres."""
    total = 0.0
    for start, end in zip(points, points[1:], strict=False):
        total += abs(end[0] - start[0]) + abs(end[1] - start[1])
    return total
