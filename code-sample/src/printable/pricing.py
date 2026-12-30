"""The price of a print. It is calculated on the server, from what the slicing program measured."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, fields
from decimal import ROUND_UP, Decimal

from .shape import Shape


class OrderError(ValueError):
    """The request cannot become an order."""


@dataclass(frozen=True, slots=True)
class PrintData:
    """What the slicing program reports about one piece."""

    minutes: int
    grams: Decimal


type Slicer = Callable[[Shape], PrintData]


@dataclass(frozen=True, slots=True)
class Tariff:
    """What the shop charges, in euros. Every price is a multiple of the step."""

    start: Decimal
    per_hour: Decimal
    per_gram: Decimal
    step: Decimal = Decimal("0.10")

    def price(self, data: PrintData) -> Decimal:
        exact = self.start + self.per_hour * data.minutes / 60 + self.per_gram * data.grams
        return (exact / self.step).to_integral_value(ROUND_UP) * self.step


@dataclass(frozen=True, slots=True)
class Order:
    """The choices of a customer. There is no field for a price."""

    text: str
    height: int
    colour: str
    quantity: int

    @classmethod
    def from_request(cls, request: Mapping[str, object]) -> Order:
        """Reads what the browser has sent, and accepts nothing that is not a choice of the customer."""
        unknown = request.keys() - {known.name for known in fields(cls)}
        if unknown:
            raise OrderError(f"Unknown field: {', '.join(sorted(unknown))}.")
        return cls(
            text=_text(request, "text", longest=20),
            height=_number(request, "height", 15, 60),
            colour=_text(request, "colour", longest=20),
            quantity=_number(request, "quantity", 1, 50),
        )


@dataclass(slots=True)
class PriceList:
    """Calculates prices, and asks the slicing program only once about each shape."""

    slicer: Slicer
    tariff: Tariff
    _known: dict[str, PrintData] = field(default_factory=dict)

    def price(self, shape: Shape, quantity: int = 1) -> Decimal:
        fingerprint = shape.fingerprint()
        if fingerprint not in self._known:
            if not all(solid.is_watertight() for solid in shape.solids()):
                raise OrderError("The object is not closed, so it cannot be printed.")
            self._known[fingerprint] = self.slicer(shape)
        return self.tariff.price(self._known[fingerprint]) * quantity


def _text(request: Mapping[str, object], name: str, longest: int) -> str:
    value = request.get(name)
    if not isinstance(value, str) or not 1 <= len(value) <= longest:
        raise OrderError(f"The field “{name}” needs 1 to {longest} characters.")
    return value


def _number(request: Mapping[str, object], name: str, lowest: int, highest: int) -> int:
    value = request.get(name)
    # In Python, True is also a whole number.
    if not isinstance(value, int) or isinstance(value, bool) or not lowest <= value <= highest:
        raise OrderError(f"The field “{name}” needs a whole number from {lowest} to {highest}.")
    return value
