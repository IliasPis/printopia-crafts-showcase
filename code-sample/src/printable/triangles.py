"""Divides a polygon with holes into triangles, without adding or losing a point."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from itertools import combinations

from .curves import Point
from .polygons import cross, in_box, turn

type Ring = Sequence[int]
type Triangle = tuple[int, int, int]


def triangulate(points: Sequence[Point], outer: Ring, holes: Sequence[Ring] = ()) -> list[Triangle]:
    """Ear clipping. A ring is a list of positions in the list of points.

    The outer ring runs anticlockwise and the holes run clockwise. Every point stays a corner of a
    triangle, even in the middle of a straight side. The walls of the solid use the same points, so a
    point that is left out here would leave a gap there.
    """
    corners = [points[i] for ring in (outer, *holes) for i in ring]
    if len(set(corners)) < len(corners):
        raise ValueError("The outline touches itself or a hole.")
    sides = [(points[i], points[j]) for ring in (outer, *holes) for i, j in _sides(ring)]
    if any(cross(*one, *other) for one, other in combinations(sides, 2)):
        raise ValueError("The outline crosses itself or a hole.")

    ring = list(outer)
    waiting = sorted(holes, key=lambda hole: max(points[i].x for i in hole), reverse=True)
    while waiting:
        hole = waiting.pop(0)
        ring = _with_hole(points, ring, hole, waiting)

    triangles: list[Triangle] = []
    while len(ring) > 2:
        for i in range(len(ring)):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
            if _is_ear(points, ring, a, b, c):
                triangles.append((a, b, c))
                del ring[i]
                break
        else:
            raise ValueError("The outline touches itself or a hole.")
    return triangles


def _sides(ring: Ring) -> Iterator[tuple[int, int]]:
    return zip(ring, [*ring[1:], ring[0]], strict=True)


def _is_ear(points: Sequence[Point], ring: Ring, a: int, b: int, c: int) -> bool:
    """Whether the corner b can be cut off: it is convex, and no other point lies in the triangle."""
    pa, pb, pc = points[a], points[b], points[c]
    if turn(pa, pb, pc) <= 0:
        return False
    return not any(
        turn(pa, pb, p) >= 0 and turn(pb, pc, p) >= 0 and turn(pc, pa, p) >= 0
        for p in (points[i] for i in ring)
        if p not in (pa, pb, pc)
    )


def _with_hole(points: Sequence[Point], ring: list[int], hole: Ring, others: Sequence[Ring]) -> list[int]:
    """Cuts a slit from the outer ring to the hole, so that both become one ring."""
    obstacles = [ring, hole, *others]
    slits = sorted(
        ((r, h) for r in range(len(ring)) for h in range(len(hole))),
        key=lambda slit: _distance(points[ring[slit[0]]], points[hole[slit[1]]]),
    )
    for r, h in slits:
        if _opens_inwards(points, ring, r, hole[h]) and _is_free(points, obstacles, ring[r], hole[h]):
            return [*ring[: r + 1], *hole[h:], *hole[: h + 1], *ring[r:]]
    raise ValueError("A hole lies outside the outline.")


def _distance(a: Point, b: Point) -> int:
    return (a.x - b.x) ** 2 + (a.y - b.y) ** 2


def _is_free(points: Sequence[Point], obstacles: Sequence[Ring], start: int, end: int) -> bool:
    """Whether a slit crosses no edge and touches no other point."""
    a, b = points[start], points[end]
    for ring in obstacles:
        for i, j in _sides(ring):
            p, q = points[i], points[j]
            if cross(a, b, p, q) or (p not in (a, b) and turn(a, b, p) == 0 and in_box(p, a, b)):
                return False
    return True


def _opens_inwards(points: Sequence[Point], ring: Ring, position: int, target: int) -> bool:
    """Whether the way to the target starts on the inner side of this corner."""
    before, corner = points[ring[position - 1]], points[ring[position]]
    after = points[ring[(position + 1) % len(ring)]]
    left_of_arrival = turn(before, corner, points[target]) > 0
    left_of_departure = turn(corner, after, points[target]) > 0
    if turn(before, corner, after) >= 0:
        return left_of_arrival and left_of_departure
    return left_of_arrival or left_of_departure
