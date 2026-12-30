"""The guarantee behind the tolerance, checked with random curves."""

from math import dist

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from printable.curves import MICROMETRES, Curve, Line, Outline, Vec, closed, distance_to_line, ellipse
from printable.polygons import edges

coordinates = st.floats(min_value=-100, max_value=100, allow_nan=False)
positions = st.builds(Vec, coordinates, coordinates)
curves = st.builds(Curve, positions, positions, positions, positions)


@given(curve=curves, tolerance=st.sampled_from([0.02, 0.1, 1.0]))
def test_no_point_of_a_curve_is_farther_from_the_lines_than_the_tolerance(
    curve: Curve, tolerance: float
) -> None:
    assume(dist(curve.start, curve.end) > 0.01)
    far_away = Vec(300, 200)
    polygon = Outline((curve, Line(curve.end, far_away), Line(far_away, curve.start))).polygon(tolerance)
    lines = [
        (Vec(a.x / MICROMETRES, a.y / MICROMETRES), Vec(b.x / MICROMETRES, b.y / MICROMETRES))
        for a, b in edges(polygon)
    ]

    for i in range(101):
        point = curve.at(i / 100)
        assert min(distance_to_line(point, a, b) for a, b in lines) <= tolerance


@given(curve=curves)
def test_both_halves_together_are_the_same_curve(curve: Curve) -> None:
    first, second = curve.halves()

    for t in (0.0, 0.3, 1.0):
        assert first.at(t) == pytest.approx(curve.at(t / 2), abs=1e-9)
        assert second.at(t) == pytest.approx(curve.at(0.5 + t / 2), abs=1e-9)


def test_a_smaller_tolerance_needs_more_points() -> None:
    circle = ellipse(Vec(0, 0), 40, 40)

    counts = [len(circle.polygon(tolerance)) for tolerance in (1.0, 0.1, 0.02)]

    assert counts == sorted(counts)
    assert len(set(counts)) == 3


def test_corners_stay_where_they_were_drawn() -> None:
    square = closed(Vec(0, 0), Vec(1.5, 0), Vec(1.5, 1.5), Vec(0, 1.5))

    assert set(square.polygon(1.0)) == {(0, 0), (1500, 0), (1500, 1500), (0, 1500)}


def test_a_line_that_is_too_short_for_the_grid_disappears() -> None:
    triangle = closed(Vec(0, 0), Vec(0.0001, 0), Vec(1, 0), Vec(0, 1))

    assert len(triangle.polygon(0.02)) == 3


def test_an_outline_has_to_be_closed() -> None:
    with pytest.raises(ValueError, match="open"):
        Outline((Line(Vec(0, 0), Vec(1, 0)), Line(Vec(1, 0), Vec(1, 1))))


def test_an_outline_needs_an_area() -> None:
    with pytest.raises(ValueError, match="no area"):
        closed(Vec(0, 0), Vec(1, 0)).polygon(0.02)


def test_a_tolerance_below_the_grid_is_refused() -> None:
    with pytest.raises(ValueError, match="tolerance"):
        ellipse(Vec(0, 0), 1, 1).polygon(0.0005)
