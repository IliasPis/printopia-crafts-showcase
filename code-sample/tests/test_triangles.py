"""Triangles are easy to count and to add up, so a wrong division cannot hide."""

import random

import pytest

from printable.curves import Point
from printable.polygons import anticlockwise, double_area, turn
from printable.triangles import triangulate


def star(random_numbers: random.Random, centre: Point, radius: int, corners: int) -> tuple[Point, ...]:
    """A polygon with deep notches: its corners have random distances from the centre."""
    directions = [(8, 0), (6, 6), (0, 8), (-6, 6), (-8, 0), (-6, -6), (0, -8), (6, -6)]
    chosen = sorted(random_numbers.sample(range(8), corners))
    return tuple(
        Point(centre.x + directions[i][0] * length, centre.y + directions[i][1] * length)
        for i in chosen
        if (length := random_numbers.randint(radius // 20, radius // 8))
    )


@pytest.mark.parametrize("seed", range(150))
def test_the_triangles_have_exactly_the_area_of_the_shape(seed: int) -> None:
    random_numbers = random.Random(seed)
    outer = (Point(0, 0), Point(5000, 0), Point(5000, 2500), Point(5000, 5000), Point(0, 5000))
    centres = [Point(500 + 1000 * column, 500 + 1000 * row) for column in range(5) for row in range(5)]
    holes = [
        anticlockwise(star(random_numbers, centre, 450, random_numbers.randint(5, 8)))[::-1]
        for centre in random_numbers.sample(centres, random_numbers.randint(0, 9))
    ]
    points = [point for polygon in (outer, *holes) for point in polygon]
    rings, start = [], 0
    for polygon in (outer, *holes):
        rings.append(range(start, start + len(polygon)))
        start += len(polygon)

    triangles = triangulate(points, rings[0], rings[1:])

    areas = [turn(points[a], points[b], points[c]) for a, b, c in triangles]
    assert min(areas) > 0
    assert sum(areas) == sum(double_area(polygon) for polygon in (outer, *holes))
    assert len(triangles) == len(points) + 2 * len(holes) - 2
    assert {corner for triangle in triangles for corner in triangle} == set(range(len(points)))


def test_an_outline_that_crosses_itself_is_refused() -> None:
    bow_tie = [Point(0, 0), Point(10, 10), Point(10, 0), Point(0, 10)]

    with pytest.raises(ValueError, match="crosses itself"):
        triangulate(bow_tie, range(4))


@pytest.mark.parametrize(
    "outline",
    [
        pytest.param(
            [(0, 0), (10, 0), (10, 10), (5, 10), (7, 3), (3, 3), (5, 10), (0, 10)],
            id="a ring whose ends meet at a point",
        ),
        pytest.param(
            [(0, 0), (10, 0), (10, 10), (6, 10), (5, 0), (4, 10), (0, 10)],
            id="a notch that reaches the opposite side",
        ),
    ],
)
def test_an_outline_that_touches_itself_is_refused(outline: list[tuple[int, int]]) -> None:
    points = [Point(x, y) for x, y in outline]

    with pytest.raises(ValueError, match="touches itself"):
        triangulate(points, range(len(points)))


@pytest.mark.parametrize(
    ("hole", "message"),
    [
        pytest.param([(20, 0), (20, 5), (25, 0)], "outside", id="outside"),
        pytest.param([(5, 5), (5, 15), (8, 5)], "crosses", id="across the outline"),
        pytest.param([(5, 0), (4, 5), (6, 5)], "touches", id="on an edge"),
        pytest.param([(0, 0), (4, 5), (5, 4)], "touches", id="on a corner"),
    ],
)
def test_a_hole_has_to_lie_inside_the_outline(hole: list[tuple[int, int]], message: str) -> None:
    square = [Point(0, 0), Point(10, 0), Point(10, 10), Point(0, 10)]
    points = [*square, *(Point(x, y) for x, y in hole)]

    with pytest.raises(ValueError, match=message):
        triangulate(points, range(4), [range(4, 7)])
