import struct
from dataclasses import replace

import pytest

from printable.curves import Point
from printable.shape import Part, Shape, Solid, pieces


def square(left: int, bottom: int, size: int) -> tuple[Point, ...]:
    right, top = left + size, bottom + size
    return (Point(left, bottom), Point(right, bottom), Point(right, top), Point(left, top))


FRAME = Part(square(0, 0, 10_000), (square(3_000, 3_000, 4_000),))


def test_a_part_with_a_hole_becomes_a_closed_solid() -> None:
    solid = Solid.extruded(FRAME, 2_000)

    assert solid.is_watertight()
    assert solid.volume() == pytest.approx((100 - 16) * 2)


def test_the_direction_in_which_a_part_was_drawn_makes_no_difference() -> None:
    drawn_backwards = Part(FRAME.outer[::-1], (FRAME.holes[0][::-1],))

    assert Solid.extruded(drawn_backwards, 2_000).volume() == pytest.approx(168)


@pytest.mark.parametrize("damage", ["one missing", "one turned", "one double", "all double"])
def test_a_damaged_surface_is_noticed(damage: str) -> None:
    solid = Solid.extruded(FRAME, 2_000)
    first, *others = solid.triangles
    triangles = {
        "one missing": others,
        "one turned": [first[::-1], *others],
        "one double": [first, first, *others],
        "all double": [*solid.triangles, *solid.triangles],
    }

    assert not replace(solid, triangles=tuple(triangles[damage])).is_watertight()


def test_parts_belong_together_only_if_they_share_an_area() -> None:
    left = Part(square(0, 0, 100))
    overlapping = Part(square(90, 50, 100))
    touching_at_a_corner = Part(square(190, 150, 100))
    in_the_hole = Part(square(4_000, 4_000, 1_000))

    assert pieces([left, overlapping]) == [[0, 1]]
    assert pieces([left, overlapping, touching_at_a_corner]) == [[0, 1], [2]]
    assert pieces([FRAME, in_the_hole]) == [[0], [1]]


def test_a_part_inside_another_one_belongs_to_it() -> None:
    small = Part(square(1_000, 1_000, 500))

    assert pieces([FRAME, small]) == pieces([small, FRAME]) == [[0, 1]]


def test_two_bars_that_cross_belong_together() -> None:
    # No corner of either bar lies inside the other one.
    lying = Part((Point(0, 40), Point(100, 40), Point(100, 60), Point(0, 60)))

    assert pieces([lying, lying.turned()]) == [[0, 1]]


def test_a_later_part_can_join_two_earlier_ones() -> None:
    parts = [Part(square(0, 0, 100)), Part(square(200, 0, 100)), Part(square(50, 20, 200))]

    assert pieces(parts) == [[0, 1, 2]]


def test_the_fingerprint_follows_the_shape() -> None:
    shape = Shape((FRAME,), 2_000)

    assert shape.fingerprint() == Shape((FRAME,), 2_000).fingerprint()
    assert shape.fingerprint() != replace(shape, thickness=2_001).fingerprint()
    assert shape.fingerprint() != replace(shape, parts=(FRAME.moved(1),)).fingerprint()


def test_the_file_for_the_printer_has_every_triangle_in_millimetres() -> None:
    shape = Shape((FRAME,), 2_000)
    file = shape.stl()

    (count,) = struct.unpack_from("<I", file, 80)
    corners = [struct.unpack_from("<9f", file, 84 + 50 * i + 12) for i in range(count)]
    assert count == len(shape.solids()[0].triangles)
    assert len(file) == 84 + 50 * count
    assert {value for corner in corners for value in corner} == {0.0, 2.0, 3.0, 7.0, 10.0}
