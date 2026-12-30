"""Exact answers about polygons with whole numbers as coordinates."""

from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction

from .curves import Point, Polygon


def turn(a: Point, b: Point, c: Point) -> int:
    """Positive if the way from a over b to c turns left, negative if it turns right, zero if it is straight.

    The value is twice the area of the triangle.
    """
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def edges(polygon: Polygon) -> Iterator[tuple[Point, Point]]:
    return zip(polygon, polygon[1:] + polygon[:1], strict=True)


def double_area(polygon: Polygon) -> int:
    """Twice the area. Positive if the points run anticlockwise."""
    return sum(a.x * b.y - b.x * a.y for a, b in edges(polygon))


def anticlockwise(polygon: Polygon) -> Polygon:
    return polygon if double_area(polygon) > 0 else polygon[::-1]


def in_box(point: Point, a: Point, b: Point) -> bool:
    """Whether a point lies in the rectangle that has a and b as opposite corners."""
    return min(a.x, b.x) <= point.x <= max(a.x, b.x) and min(a.y, b.y) <= point.y <= max(a.y, b.y)


def place(polygon: Polygon, point: Point) -> int:
    """1 if the point is inside, 0 if it is on the outline, -1 if it is outside."""
    inside = False
    for a, b in edges(polygon):
        side = turn(a, b, point)
        if side == 0 and in_box(point, a, b):
            return 0
        # Counts the edges to the right of the point. An edge includes its lower end, not its upper one.
        if (a.y <= point.y) != (b.y <= point.y) and (side > 0) == (b.y > a.y):
            inside = not inside
    return 1 if inside else -1


def cross(a: Point, b: Point, c: Point, d: Point) -> bool:
    """Whether the lines ab and cd cross at a point that is an end of neither."""
    return turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0


def span_at(polygon: Polygon, y: int) -> tuple[Fraction, Fraction] | None:
    """The leftmost and the rightmost position of a polygon at one height."""
    found: list[Fraction] = []
    for a, b in edges(polygon):
        if min(a.y, b.y) <= y <= max(a.y, b.y):
            if a.y == b.y:
                found += [Fraction(a.x), Fraction(b.x)]
            else:
                found.append(a.x + Fraction((y - a.y) * (b.x - a.x), b.y - a.y))
    return (min(found), max(found)) if found else None
