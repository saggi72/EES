"""UI-1 object snap (CAD-style) — pure Python, no Qt.

Candidates are computed from the project (pin positions, wire midpoints,
wire-wire intersections, node centres); ``find_snap`` returns the nearest
candidate inside the snap radius. The canvas draws a different symbol per
kind: pin = square, endpoint = circle, midpoint = triangle, intersection = X,
centre = diamond.
"""

from __future__ import annotations

from dataclasses import dataclass

SNAP_KINDS = ("PIN", "ENDPOINT", "MIDPOINT", "INTERSECTION", "CENTER")

#: Snap radius in millimetres (scene units).
SNAP_RADIUS_MM = 12.0


@dataclass(frozen=True)
class SnapCandidate:
    """One snappable point with its kind and scene position."""

    kind: str
    x: float
    y: float


@dataclass(frozen=True)
class SnapResult:
    """The chosen snap point."""

    kind: str
    x: float
    y: float


def find_snap(
    candidates: list[SnapCandidate],
    x: float,
    y: float,
    radius: float = SNAP_RADIUS_MM,
) -> SnapResult | None:
    """Return the nearest candidate within *radius* of (x, y), or None."""
    best: SnapCandidate | None = None
    best_dist = radius * radius
    for candidate in candidates:
        dx = candidate.x - x
        dy = candidate.y - y
        dist = dx * dx + dy * dy
        if dist <= best_dist:
            best = candidate
            best_dist = dist
    if best is None:
        return None
    return SnapResult(best.kind, best.x, best.y)


def segment_intersection(
    a1: tuple[float, float],
    a2: tuple[float, float],
    b1: tuple[float, float],
    b2: tuple[float, float],
) -> tuple[float, float] | None:
    """Return the intersection point of two segments (None when parallel/outside)."""
    ax, ay = a1
    bx, by = a2
    cx, cy = b1
    dx, dy = b2
    denom = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx)
    if abs(denom) < 1e-9:
        return None
    t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / denom
    u = ((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / denom
    if t < 0.0 or t > 1.0 or u < 0.0 or u > 1.0:
        return None
    return ax + t * (bx - ax), ay + t * (by - ay)


def polyline_intersections(
    first: list[tuple[float, float]], second: list[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Return every intersection point between two polylines."""
    points: list[tuple[float, float]] = []
    for a1, a2 in zip(first, first[1:], strict=False):
        for b1, b2 in zip(second, second[1:], strict=False):
            point = segment_intersection(a1, a2, b1, b2)
            if point is not None:
                points.append(point)
    return points


def polyline_midpoint(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    """Return the point at half the polyline length (None for < 2 points)."""
    if len(points) < 2:
        return None
    total = 0.0
    lengths: list[float] = []
    for start, end in zip(points, points[1:], strict=False):
        length = abs(end[0] - start[0]) + abs(end[1] - start[1])
        lengths.append(length)
        total += length
    if total == 0.0:
        return points[0]
    target = total / 2.0
    walked = 0.0
    for (start, end), length in zip(zip(points, points[1:], strict=False), lengths, strict=False):
        if walked + length >= target:
            ratio = (target - walked) / length if length else 0.0
            return (
                start[0] + (end[0] - start[0]) * ratio,
                start[1] + (end[1] - start[1]) * ratio,
            )
        walked += length
    return points[-1]
