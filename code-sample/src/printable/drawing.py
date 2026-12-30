"""Draws parts as an SVG picture, so that a person can check them as well."""

from __future__ import annotations

from collections.abc import Sequence

from .curves import MICROMETRES, Polygon
from .shape import Part, pieces

COLOURS = ("#2f8f83", "#e0663c", "#8b6fd1", "#c79a2e", "#4a86c8")


def svg(parts: Sequence[Part], *, scale: float = 6, margin: float = 3) -> str:
    """One colour for each piece that holds together, and one point for each corner."""
    points = [point for part in parts for point in part.outer]
    left, right = min(p.x for p in points) / MICROMETRES, max(p.x for p in points) / MICROMETRES
    bottom, top = min(p.y for p in points) / MICROMETRES, max(p.y for p in points) / MICROMETRES
    width, height = (right - left + 2 * margin) * scale, (top - bottom + 2 * margin) * scale

    def position(x: int, y: int) -> tuple[str, str]:
        # In a picture, y grows downwards.
        return (
            f"{(x / MICROMETRES - left + margin) * scale:.2f}",
            f"{(top - y / MICROMETRES + margin) * scale:.2f}",
        )

    def path(polygon: Polygon) -> str:
        return "M" + "L".join(" ".join(position(x, y)) for x, y in polygon) + "Z"

    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}">']
    for index, group in enumerate(pieces(parts)):
        colour = COLOURS[index % len(COLOURS)]
        for part in (parts[i] for i in group):
            outlines = "".join(path(polygon) for polygon in (part.outer, *part.holes))
            lines.append(
                f'<path d="{outlines}" fill="{colour}" fill-opacity=".35" fill-rule="evenodd" '
                f'stroke="{colour}" stroke-width="1.5"/>'
            )
            for polygon in (part.outer, *part.holes):
                for x, y in polygon:
                    cx, cy = position(x, y)
                    lines.append(f'<circle cx="{cx}" cy="{cy}" r="1.9" fill="{colour}"/>')
    return "\n".join([*lines, "</svg>", ""])
