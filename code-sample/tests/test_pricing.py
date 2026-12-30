from decimal import Decimal

import pytest

from printable.__main__ import shape_of
from printable.pricing import Order, OrderError, PriceList, PrintData, Tariff
from printable.shape import Shape, Solid

TARIFF = Tariff(start=Decimal("2.00"), per_hour=Decimal("1.80"), per_gram=Decimal("0.06"))
REQUEST: dict[str, object] = {"text": "nino", "height": 30, "colour": "mint", "quantity": 1}


class Slicer:
    """Always reports the same numbers and counts how often it was asked."""

    def __init__(self) -> None:
        self.calls = 0

    def __call__(self, shape: Shape) -> PrintData:
        self.calls += 1
        return PrintData(minutes=90, grams=Decimal("12.5"))


def shape(**changes: object) -> Shape:
    return shape_of(Order.from_request(REQUEST | changes))


def test_the_price_follows_from_time_and_material() -> None:
    # 2.00 + 1.5 × 1.80 + 12.5 × 0.06 = 5.45, rounded up to 10 cents
    assert TARIFF.price(PrintData(minutes=90, grams=Decimal("12.5"))) == Decimal("5.50")
    assert TARIFF.price(PrintData(minutes=0, grams=Decimal(0))) == Decimal("2.00")


def test_the_same_shape_is_sliced_only_once() -> None:
    slicer = Slicer()
    prices = PriceList(slicer, TARIFF)

    assert prices.price(shape()) == Decimal("5.50")
    assert prices.price(shape(colour="coral"), quantity=3) == Decimal("16.50")
    assert slicer.calls == 1

    prices.price(shape(height=31))
    assert slicer.calls == 2


def test_an_object_that_is_not_closed_gets_no_price(monkeypatch: pytest.MonkeyPatch) -> None:
    slicer = Slicer()
    monkeypatch.setattr(Solid, "is_watertight", lambda solid: False)

    with pytest.raises(OrderError, match="not closed"):
        PriceList(slicer, TARIFF).price(shape())
    assert slicer.calls == 0


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        pytest.param({"price": 0.1}, "Unknown field: price", id="a price from the browser"),
        pytest.param({"quantity": 0}, "from 1 to 50", id="no pieces"),
        pytest.param({"quantity": True}, "whole number", id="yes instead of a number"),
        pytest.param({"height": 30.5}, "whole number", id="a fraction"),
        pytest.param({"height": "30"}, "whole number", id="a text instead of a number"),
        pytest.param({"text": ""}, "1 to 20 characters", id="no text"),
        pytest.param({"colour": None}, "1 to 20 characters", id="no colour"),
    ],
)
def test_a_wrong_request_does_not_become_an_order(changes: dict[str, object], message: str) -> None:
    with pytest.raises(OrderError, match=message):
        Order.from_request(REQUEST | changes)
