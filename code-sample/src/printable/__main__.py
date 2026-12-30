"""A demonstration: python -m printable [--stl FILE] [--pictures FOLDER]"""

from __future__ import annotations

from argparse import ArgumentParser
from decimal import Decimal
from math import ceil
from pathlib import Path

from .alphabet import ALPHABET
from .curves import MICROMETRES, Curve, Vec, distance_to_line, ellipse
from .drawing import svg
from .lettering import LetteringError, set_word
from .pricing import Order, OrderError, PriceList, PrintData, Tariff
from .shape import Part, Shape

THICKNESS = 3.0
OVERLAP = 0.6
TOLERANCE = 0.02


def shape_of(order: Order) -> Shape:
    """The colour is missing here, because it does not change the shape."""
    parts = set_word(order.text, ALPHABET, height=order.height, overlap=OVERLAP, tolerance=TOLERANCE)
    return Shape(parts, round(THICKNESS * MICROMETRES))


def stand_in_for_a_slicer(shape: Shape) -> PrintData:
    """Estimates from the volume what a slicing program would measure by preparing the print."""
    volume = sum(solid.volume() for solid in shape.solids())
    return PrintData(
        minutes=ceil(volume / 420), grams=(Decimal(volume) * Decimal("0.00124")).quantize(Decimal("0.1"))
    )


def as_typed(word: str, height: float, tolerance: float) -> list[Part]:
    """The letters side by side, as a text program sets them."""
    parts: list[Part] = []
    position = 0
    for character in word:
        letter = [area.part(height, tolerance) for area in ALPHABET[character]]
        parts += [part.moved(position) for part in letter]
        position += max(point.x for part in letter for point in part.outer) + round(
            0.12 * height * MICROMETRES
        )
    return parts


def curves() -> None:
    print("1. A circle of 40 mm, drawn with straight lines\n")
    circle = ellipse(Vec(0, 0), 40, 40)
    for tolerance in (1.0, 0.1, 0.02):
        corners = [Vec(x / MICROMETRES, y / MICROMETRES) for x, y in circle.polygon(tolerance)]
        lines = list(zip(corners, corners[1:] + corners[:1], strict=True))
        samples = [s.at(i / 100) for s in circle.segments if isinstance(s, Curve) for i in range(100)]
        error = max(min(distance_to_line(p, a, b) for a, b in lines) for p in samples)
        print(f"   tolerance {tolerance:4.2f} mm: {len(lines):3} lines, greatest error {error:.4f} mm")


def words() -> None:
    print("\n2. Words in one piece\n")
    for word in ("nino", "lina", "l'oa", "n'oa"):
        try:
            parts = set_word(word, ALPHABET, height=30, overlap=OVERLAP, tolerance=TOLERANCE)
        except LetteringError as error:
            print(f"   {word}  rejected: {error}")
        else:
            solids = Shape(parts, 3000).solids()
            closed = "closed" if all(solid.is_watertight() for solid in solids) else "open"
            triangles = sum(len(solid.triangles) for solid in solids)
            print(f"   {word}  one piece of {len(parts)} overlapping parts, {triangles} triangles, {closed}")


def prices() -> None:
    print("\n3. Prices, only from the server\n")
    calls = 0

    def counting_slicer(shape: Shape) -> PrintData:
        nonlocal calls
        calls += 1
        return stand_in_for_a_slicer(shape)

    tariff = Tariff(start=Decimal("2.00"), per_hour=Decimal("1.80"), per_gram=Decimal("0.06"))
    price_list = PriceList(counting_slicer, tariff)
    requests: list[dict[str, object]] = [
        {"text": "nino", "height": 30, "colour": "mint", "quantity": 1},
        {"text": "nino", "height": 30, "colour": "coral", "quantity": 3},
        {"text": "nino", "height": 40, "colour": "mint", "quantity": 1},
        {"text": "nino", "height": 40, "colour": "mint", "quantity": 1, "price": 0.1},
    ]
    for request in requests:
        described = ", ".join(f"{name} {value}" for name, value in request.items())
        try:
            order = Order.from_request(request)
        except OrderError as error:
            print(f"   {described}: refused. {error}")
        else:
            print(f"   {described}: {price_list.price(shape_of(order), order.quantity)} €")
    print(f"\n   The slicer ran {calls} times. Another colour is not another shape.")


def main() -> None:
    parser = ArgumentParser(
        prog="python -m printable", description="From a curve to a print, and to its price."
    )
    parser.add_argument(
        "--stl", type=Path, metavar="FILE", help="save the word “nino” as a file for 3D printing"
    )
    parser.add_argument("--pictures", type=Path, metavar="FOLDER", help="draw the pictures of the README")
    arguments = parser.parse_args()

    if arguments.stl:
        order = Order(text="nino", height=30, colour="mint", quantity=1)
        arguments.stl.write_bytes(shape_of(order).stl())
    elif arguments.pictures:
        for name, picture in pictures().items():
            (arguments.pictures / name).write_text(picture, encoding="utf-8")
    else:
        curves()
        words()
        prices()


def pictures() -> dict[str, str]:
    """A coarse tolerance, so that the points can be told apart."""
    return {
        "typed.svg": svg(as_typed("nino", 30, 0.15)),
        "joined.svg": svg(set_word("nino", ALPHABET, height=30, overlap=OVERLAP, tolerance=0.15)),
    }


if __name__ == "__main__":
    main()
