"""Sets letters so that a word can be printed in one piece."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from math import ceil

from .curves import MICROMETRES, Outline
from .polygons import span_at
from .shape import Part, pieces


@dataclass(frozen=True, slots=True)
class Area:
    """A connected area of a letter, as it was drawn."""

    outer: Outline
    holes: tuple[Outline, ...] = ()

    def part(self, scale: float, tolerance: float) -> Part:
        """The area in its final size. The curves are divided afterwards, so the tolerance is a real one."""
        outer, *holes = (outline.scaled(scale).polygon(tolerance) for outline in (self.outer, *self.holes))
        return Part(outer, tuple(holes))


#: The body of the letter, then its dots and accents from the lowest to the highest
type Letter = tuple[Area, ...]


class LetteringError(ValueError):
    """The word cannot be printed."""


def set_word(
    word: str, alphabet: Mapping[str, Letter], *, height: float, overlap: float, tolerance: float
) -> tuple[Part, ...]:
    """Joins letters into a word. All measurements are in millimetres.

    Alphabets are drawn with small letters 1 mm high, so the height is also the scale.
    """
    if not word:
        raise LetteringError("The word is empty.")
    if missing := sorted(set(word) - alphabet.keys()):
        raise LetteringError(f"There is no drawing for: {' '.join(missing)}")

    reach = round(overlap * MICROMETRES)
    placed: list[Part] = []
    for character in word:
        letter = [area.part(height, tolerance) for area in alphabet[character]]
        placed += _pushed_against(placed, _with_accents(letter, reach), reach)

    separate = len(pieces(placed))
    if separate > 1:
        raise LetteringError(f"“{word}” would fall into {separate} pieces.")
    return tuple(placed)


def gap(left: Iterable[Part], right: Iterable[Part]) -> Fraction | None:
    """The smallest horizontal distance, over all heights at which both sides have material.

    Between two corners, every side of a polygon is a straight line. The distance therefore has its
    smallest value at the height of a corner, and no other height has to be looked at.
    """
    left_outlines, right_outlines = [part.outer for part in left], [part.outer for part in right]
    heights = {point.y for outline in (*left_outlines, *right_outlines) for point in outline}

    smallest: Fraction | None = None
    for y in heights:
        left_spans = [span for outline in left_outlines if (span := span_at(outline, y))]
        right_spans = [span for outline in right_outlines if (span := span_at(outline, y))]
        if left_spans and right_spans:
            distance = min(start for start, _ in right_spans) - max(end for _, end in left_spans)
            smallest = distance if smallest is None else min(smallest, distance)
    return smallest


def _pushed_against(placed: list[Part], letter: list[Part], reach: int) -> list[Part]:
    """Moves a letter sideways until it reaches into the letters before it."""
    distance = gap(placed, letter)
    return letter if distance is None else [part.moved(-ceil(distance) - reach) for part in letter]


def _with_accents(letter: list[Part], reach: int) -> list[Part]:
    """Lowers the dot of an i into the i. With x and y exchanged, this is the same as joining two letters."""
    joined: list[Part] = []
    for part in letter:
        joined += _pushed_against(joined, [part.turned()], reach)
    return [part.turned() for part in joined]
