from itertools import pairwise

import pytest

from printable.__main__ import as_typed
from printable.alphabet import ALPHABET
from printable.lettering import LetteringError, gap, set_word
from printable.shape import Part, pieces


def word(text: str) -> tuple[Part, ...]:
    return set_word(text, ALPHABET, height=30, overlap=0.6, tolerance=0.02)


@pytest.mark.parametrize("text", ["o", "i", "nino", "lina", "a-l", "ill", "l'oa"])
def test_a_word_is_printed_in_one_piece(text: str) -> None:
    assert len(pieces(word(text))) == 1


def test_the_same_letters_fall_apart_when_they_are_only_typed() -> None:
    typed = as_typed("nino", 30, 0.02)

    assert len(pieces(typed)) == len(typed) == 5


def test_neighbours_overlap_by_the_chosen_length() -> None:
    letters = word("noa")

    for left, right in pairwise(letters):
        distance = gap([left], [right])
        assert distance is not None
        # A letter moves by whole micrometres, so the overlap can be up to 1 µm longer.
        assert -601 <= distance <= -600


def test_an_accent_that_nothing_can_hold_is_reported() -> None:
    with pytest.raises(LetteringError, match="2 pieces"):
        word("n'oa")


def test_letters_without_a_drawing_are_named() -> None:
    with pytest.raises(LetteringError, match="x z"):
        word("zoxa")
    with pytest.raises(LetteringError, match="empty"):
        word("")
