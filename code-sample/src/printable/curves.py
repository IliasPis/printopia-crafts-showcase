"""Curves that become short straight lines, with a guaranteed limit for the error.

Curves are measured in millimetres. Polygons are measured in whole micrometres, so every later
question ("is this corner convex?", "is this point inside?") has an exact answer without rounding.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from math import hypot
from typing import NamedTuple

MICROMETRES = 1000

#: Rounding to whole micrometres moves a point by at most half a diagonal of the grid.
ROUNDING = 0.0008


class Vec(NamedTuple):
    """A position on the drawing, in millimetres."""

    x: float
    y: float


class Point(NamedTuple):
    """A corner of a polygon, in whole micrometres."""

    x: int
    y: int


type Polygon = tuple[Point, ...]


def distance_to_line(point: Vec, start: Vec, end: Vec) -> float:
    """Distance from a point to the straight line between two ends, not to its extension."""
    dx, dy = end.x - start.x, end.y - start.y
    length = dx * dx + dy * dy
    t = 0.0 if length == 0 else ((point.x - start.x) * dx + (point.y - start.y) * dy) / length
    t = min(1.0, max(0.0, t))
    return hypot(point.x - start.x - t * dx, point.y - start.y - t * dy)


def middle(a: Vec, b: Vec) -> Vec:
    return Vec((a.x + b.x) / 2, (a.y + b.y) / 2)


@dataclass(frozen=True, slots=True)
class Line:
    start: Vec
    end: Vec

    def flatten(self, tolerance: float) -> Iterator[Vec]:
        """The points after the start. A straight line needs only its end."""
        yield self.end


@dataclass(frozen=True, slots=True)
class Curve:
    """A cubic Bézier curve, the kind of curve that fonts and vector drawings use."""

    start: Vec
    control1: Vec
    control2: Vec
    end: Vec

    def at(self, t: float) -> Vec:
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3
        return Vec(
            a * self.start.x + b * self.control1.x + c * self.control2.x + d * self.end.x,
            a * self.start.y + b * self.control1.y + c * self.control2.y + d * self.end.y,
        )

    def greatest_deviation(self) -> float:
        """No point of the curve is farther than this from the straight line between its ends.

        The distance to a line is a convex function, and every point of the curve is a weighted average
        of the four control points. The two ends lie on the line. The weights of the other two add up to
        3t(1 - t), which is never more than 3/4.
        """
        return 0.75 * max(
            distance_to_line(self.control1, self.start, self.end),
            distance_to_line(self.control2, self.start, self.end),
        )

    def halves(self) -> tuple[Curve, Curve]:
        ab = middle(self.start, self.control1)
        bc = middle(self.control1, self.control2)
        cd = middle(self.control2, self.end)
        abc, bcd = middle(ab, bc), middle(bc, cd)
        centre = middle(abc, bcd)
        return Curve(self.start, ab, abc, centre), Curve(centre, bcd, cd, self.end)

    def flatten(self, tolerance: float) -> Iterator[Vec]:
        """The points after the start. All of them lie on the curve, closer together where it bends more."""
        if self.greatest_deviation() <= tolerance:
            yield self.end
            return
        for half in self.halves():
            yield from half.flatten(tolerance)


@dataclass(frozen=True, slots=True)
class Outline:
    """A closed path of lines and curves."""

    segments: tuple[Line | Curve, ...]

    def __post_init__(self) -> None:
        for segment, following in zip(self.segments, self.segments[1:] + self.segments[:1], strict=True):
            if segment.end != following.start:
                raise ValueError(f"The outline is open between {segment.end} and {following.start}.")

    def scaled(self, factor: float) -> Outline:
        def scale(p: Vec) -> Vec:
            return Vec(p.x * factor, p.y * factor)

        return Outline(
            tuple(
                Line(scale(s.start), scale(s.end))
                if isinstance(s, Line)
                else Curve(scale(s.start), scale(s.control1), scale(s.control2), scale(s.end))
                for s in self.segments
            )
        )

    def polygon(self, tolerance: float) -> Polygon:
        """Replaces the curves by lines that are nowhere farther from them than the tolerance."""
        if tolerance <= ROUNDING:
            raise ValueError(f"The tolerance has to be greater than {ROUNDING} mm.")

        points: list[Point] = []
        for segment in self.segments:
            for x, y in segment.flatten(tolerance - ROUNDING):
                point = Point(round(x * MICROMETRES), round(y * MICROMETRES))
                if not points or points[-1] != point:
                    points.append(point)
        if points[0] == points[-1]:
            points.pop()
        if len(points) < 3:
            raise ValueError("The outline has no area.")
        return tuple(points)


def closed(start: Vec, *path: Vec | tuple[Vec, Vec, Vec]) -> Outline:
    """Draws an outline: one point continues with a line, three points continue with a curve."""
    segments: list[Line | Curve] = []
    position = start
    for step in path:
        if isinstance(step, Vec):
            segments.append(Line(position, step))
            position = step
        else:
            segments.append(Curve(position, *step))
            position = step[2]
    if position != start:
        segments.append(Line(position, start))
    return Outline(tuple(segments))


def ellipse(centre: Vec, width: float, height: float) -> Outline:
    """Four curves. The factor is the usual one for a quarter of a circle."""
    x, y, a, b = centre.x, centre.y, width / 2, height / 2
    k = 0.5522847498
    return closed(
        Vec(x + a, y),
        (Vec(x + a, y + k * b), Vec(x + k * a, y + b), Vec(x, y + b)),
        (Vec(x - k * a, y + b), Vec(x - a, y + k * b), Vec(x - a, y)),
        (Vec(x - a, y - k * b), Vec(x - k * a, y - b), Vec(x, y - b)),
        (Vec(x + k * a, y - b), Vec(x + a, y - k * b), Vec(x + a, y)),
    )
