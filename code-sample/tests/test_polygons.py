from fractions import Fraction

import pytest

from printable.curves import Point
from printable.polygons import anticlockwise, cross, double_area, place, span_at

#: The letter U
U = (
    Point(0, 0),
    Point(30, 0),
    Point(30, 30),
    Point(20, 30),
    Point(20, 10),
    Point(10, 10),
    Point(10, 30),
    Point(0, 30),
)


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        pytest.param(5, 20, 1, id="in the left arm"),
        pytest.param(15, 20, -1, id="between the arms"),
        pytest.param(15, 5, 1, id="below, at a height without corners"),
        pytest.param(5, 10, 1, id="at the height of two corners"),
        pytest.param(15, 10, 0, id="on an edge"),
        pytest.param(20, 30, 0, id="on a corner"),
        pytest.param(15, 30, -1, id="between two corners, at the same height"),
        pytest.param(-5, 0, -1, id="on the extension of an edge"),
    ],
)
def test_the_place_of_a_point(x: int, y: int, expected: int) -> None:
    assert place(U, Point(x, y)) == expected
    assert place(U[::-1], Point(x, y)) == expected


def test_the_direction_of_an_outline() -> None:
    assert double_area(U) == 2 * 700
    assert double_area(U[::-1]) == -2 * 700
    assert anticlockwise(U[::-1]) == U


def test_lines_that_only_touch_do_not_cross() -> None:
    a, b = Point(0, 0), Point(10, 10)

    assert cross(a, b, Point(0, 10), Point(10, 0))
    assert not cross(a, b, Point(5, 5), Point(10, 0))
    assert not cross(a, b, Point(20, 0), Point(20, 40))


def test_the_span_at_a_height() -> None:
    assert span_at(U, 20) == (Fraction(0), Fraction(30))
    assert span_at((Point(0, 0), Point(9, 0), Point(0, 7)), 3) == (Fraction(0), Fraction(36, 7))
    assert span_at(U, 31) is None
