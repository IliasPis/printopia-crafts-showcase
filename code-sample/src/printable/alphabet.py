"""A small alphabet, drawn for this sample. The letters without an ascender are 1 mm high."""

from __future__ import annotations

from .curves import Outline, Vec, closed, ellipse
from .lettering import Area, Letter

STROKE = 0.24


def _bar(left: float, bottom: float, top: float) -> Outline:
    """An upright stroke with round ends."""
    r, k = STROKE / 2, STROKE / 2 * 0.4477152502
    right = left + STROKE
    return closed(
        Vec(left, bottom + r),
        (Vec(left, bottom + k), Vec(left + k, bottom), Vec(left + r, bottom)),
        (Vec(right - k, bottom), Vec(right, bottom + k), Vec(right, bottom + r)),
        Vec(right, top - r),
        (Vec(right, top - k), Vec(right - k, top), Vec(left + r, top)),
        (Vec(left + k, top), Vec(left, top - k), Vec(left, top - r)),
    )


_ARCH = closed(
    Vec(0, 0),
    Vec(0.24, 0),
    Vec(0.24, 0.54),
    (Vec(0.24, 0.68), Vec(0.32, 0.77), Vec(0.44, 0.77)),
    (Vec(0.56, 0.77), Vec(0.63, 0.68), Vec(0.63, 0.54)),
    Vec(0.63, 0),
    Vec(0.87, 0),
    Vec(0.87, 0.58),
    (Vec(0.87, 0.84), Vec(0.72, 1), Vec(0.5, 1)),
    (Vec(0.39, 1), Vec(0.3, 0.96), Vec(0.24, 0.88)),
    Vec(0.24, 0.98),
    Vec(0, 0.98),
)

_BOWL_WITH_STEM = closed(
    Vec(0.68, 0),
    Vec(0.92, 0),
    Vec(0.92, 0.98),
    Vec(0.68, 0.98),
    Vec(0.68, 0.89),
    (Vec(0.61, 0.96), Vec(0.53, 1), Vec(0.43, 1)),
    (Vec(0.18, 1), Vec(0, 0.79), Vec(0, 0.5)),
    (Vec(0, 0.21), Vec(0.18, 0), Vec(0.43, 0)),
    (Vec(0.53, 0), Vec(0.61, 0.04), Vec(0.68, 0.11)),
)

ALPHABET: dict[str, Letter] = {
    "a": (Area(_BOWL_WITH_STEM, (ellipse(Vec(0.46, 0.5), 0.44, 0.54),)),),
    "i": (Area(_bar(0, 0, 0.98)), Area(ellipse(Vec(0.12, 1.36), 0.3, 0.3))),
    "l": (Area(_bar(0, 0, 1.44)),),
    "n": (Area(_ARCH),),
    "o": (Area(ellipse(Vec(0.5, 0.5), 1, 1), (ellipse(Vec(0.5, 0.5), 0.52, 0.54),)),),
    "-": (Area(closed(Vec(0, 0.38), Vec(0.5, 0.38), Vec(0.5, 0.62), Vec(0, 0.62))),),
    # Higher than an "n", so nothing holds it there. An "l" is tall enough.
    "'": (Area(_bar(0, 1.12, 1.44)),),
}
