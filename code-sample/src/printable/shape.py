"""Flat parts and the solid that they become."""

from __future__ import annotations

import hashlib
import struct
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from .curves import MICROMETRES, Point, Polygon
from .polygons import anticlockwise, cross, edges, place
from .triangles import Triangle, triangulate


@dataclass(frozen=True, slots=True)
class Part:
    """One connected area: an outline and the holes inside it."""

    outer: Polygon
    holes: tuple[Polygon, ...] = ()

    def edges(self) -> Iterator[tuple[Point, Point]]:
        for polygon in (self.outer, *self.holes):
            yield from edges(polygon)

    def covers(self, point: Point) -> bool:
        """Whether there is material on all sides of a point."""
        return place(self.outer, point) > 0 and all(place(hole, point) < 0 for hole in self.holes)

    def overlaps(self, other: Part) -> bool:
        """Whether two parts share an area. If they only touched at a point, they would break apart."""
        return (
            any(cross(a, b, c, d) for a, b in self.edges() for c, d in other.edges())
            or any(other.covers(point) for point in self.outer)
            or any(self.covers(point) for point in other.outer)
        )

    def moved(self, dx: int) -> Part:
        def move(polygon: Polygon) -> Polygon:
            return tuple(Point(x + dx, y) for x, y in polygon)

        return Part(move(self.outer), tuple(move(hole) for hole in self.holes))

    def turned(self) -> Part:
        """The same part with x and y exchanged."""

        def turn(polygon: Polygon) -> Polygon:
            return tuple(Point(y, x) for x, y in polygon)

        return Part(turn(self.outer), tuple(turn(hole) for hole in self.holes))


def pieces(parts: Sequence[Part]) -> list[list[int]]:
    """Groups the parts that hold together. A print that has to come off in one piece has one group."""
    groups: list[list[int]] = []
    for i, part in enumerate(parts):
        joined = [group for group in groups if any(part.overlaps(parts[j]) for j in group)]
        groups = [group for group in groups if group not in joined]
        groups.append(sorted([i, *(j for group in joined for j in group)]))
    return sorted(groups)


@dataclass(frozen=True, slots=True)
class Solid:
    """A closed surface of triangles. Seen from outside, the corners of each triangle run anticlockwise."""

    points: tuple[tuple[int, int, int], ...]
    triangles: tuple[Triangle, ...]

    @classmethod
    def extruded(cls, part: Part, thickness: int) -> Solid:
        """Gives a flat part a thickness in micrometres."""
        flat: list[Point] = []
        rings: list[list[int]] = []
        for polygon in (anticlockwise(part.outer), *(anticlockwise(hole)[::-1] for hole in part.holes)):
            rings.append(list(range(len(flat), len(flat) + len(polygon))))
            flat += polygon

        above = len(flat)
        triangles: list[Triangle] = []
        for a, b, c in triangulate(flat, rings[0], rings[1:]):
            triangles += [(a + above, b + above, c + above), (c, b, a)]
        for ring in rings:
            for a, b in zip(ring, [*ring[1:], ring[0]], strict=True):
                triangles += [(a, b, b + above), (a, b + above, a + above)]

        return cls(tuple((x, y, z) for z in (0, thickness) for x, y in flat), tuple(triangles))

    def is_watertight(self) -> bool:
        """Every edge belongs to exactly two triangles, which use it in opposite directions."""
        used = Counter(edge for a, b, c in self.triangles for edge in ((a, b), (b, c), (c, a)))
        return all(times == 1 and used[b, a] == 1 for (a, b), times in used.items())

    def volume(self) -> float:
        """The volume in cubic millimetres: the sum of the pyramids between the triangles and the origin."""
        six_times = 0
        for a, b, c in self.triangles:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = self.points[a], self.points[b], self.points[c]
            six_times += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
        return six_times / 6 / MICROMETRES**3


@dataclass(frozen=True, slots=True)
class Shape:
    """What the printer receives: parts with the same thickness."""

    parts: tuple[Part, ...]
    thickness: int

    def solids(self) -> tuple[Solid, ...]:
        return tuple(Solid.extruded(part, self.thickness) for part in self.parts)

    def fingerprint(self) -> str:
        """Identifies the shape itself, not the choices that led to it.

        It is calculated from whole numbers, so the same shape always has the same fingerprint. A colour
        cannot change it, and a change in the way letters are joined cannot be overlooked.
        """
        return hashlib.sha256(repr((self.thickness, self.parts)).encode()).hexdigest()

    def stl(self) -> bytes:
        """The solids as a binary STL file, in millimetres."""
        solids = self.solids()
        file = bytearray(80)
        file += struct.pack("<I", sum(len(solid.triangles) for solid in solids))
        for solid in solids:
            for triangle in solid.triangles:
                # Programs calculate the direction of a triangle from the order of its corners.
                numbers = [0.0, 0.0, 0.0]
                for corner in triangle:
                    numbers += [value / MICROMETRES for value in solid.points[corner]]
                file += struct.pack("<12fH", *numbers, 0)
        return bytes(file)
