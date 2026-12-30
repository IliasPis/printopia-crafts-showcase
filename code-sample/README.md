# Code sample: from a curve to a print, and to its price

A small Python library that takes a word and prepares it for a 3D printer. **It draws curves with a guaranteed tolerance, joins the letters into one piece, closes the solid and calculates the price on the server.** It has 210 tests and uses only the standard library.

| As typed: five loose parts | As printed: one piece |
|---|---|
| ![The word nino as separate letters. Each letter and the dot of the i have their own colour](docs/typed.svg) | ![The same word with overlapping letters and a lowered dot, all in one colour](docs/joined.svg) |

The pictures are drawn by the code itself. One colour stands for one piece that holds together, and every point is a corner of the outline. For the pictures, the tolerance is 0.15 mm, so that the points can be told apart.

> [!NOTE]
> This code was written for this repository in December 2026. It is not part of Printopia Crafts and contains no code from it. The letters were drawn for the sample, and the prices are invented.

## What it shows

| Topic | Code | Tests |
|---|---|---|
| Curves as short straight lines, with a proven limit for the error | [`curves.py`](src/printable/curves.py) | [`test_curves.py`](tests/test_curves.py) |
| Exact geometry with whole numbers | [`polygons.py`](src/printable/polygons.py) | [`test_polygons.py`](tests/test_polygons.py) |
| Polygons with holes, divided into triangles | [`triangles.py`](src/printable/triangles.py) | [`test_triangles.py`](tests/test_triangles.py) |
| Closed solids, their volume, their fingerprint and an STL file | [`shape.py`](src/printable/shape.py) | [`test_shape.py`](tests/test_shape.py) |
| Letters that hold together | [`lettering.py`](src/printable/lettering.py) | [`test_lettering.py`](tests/test_lettering.py) |
| Prices that the browser cannot influence | [`pricing.py`](src/printable/pricing.py) | [`test_pricing.py`](tests/test_pricing.py) |

## How it works

```mermaid
flowchart LR
    request["Request<br>text, height, colour, quantity"] --> order["Order<br>refuses unknown fields"]
    order --> letters["set_word<br>curves to lines,<br>letters to one piece"]
    letters --> shape["Shape<br>whole micrometres"]
    shape --> solid["Solid<br>closed or rejected"]
    shape --> fingerprint["Fingerprint<br>without colour"]
    solid --> slicer["Slicer<br>time and material"]
    fingerprint -->|"known shape"| price["Price"]
    slicer -->|"new shape"| price
```

1. **A limit instead of a number of steps.** A curve is divided in half until it is flat enough. The limit comes from a property of Bézier curves: no point of the curve is farther from the straight line than ¾ of the greater distance of its two control points. Tests with random curves confirm it.
2. **Whole micrometres.** After this step, there are no fractions of a unit any more. Whether a corner is convex or a point lies inside has an exact answer, so there are no special cases for rounding errors.
3. **One movement for letters and accents.** A letter moves to the left until it reaches 0.6 mm into its neighbour. The dot of an i moves down into the i in the same way: x and y change places, and the same function does the work.
4. **Two checks before the price.** The parts must form one piece, and every edge of a solid must belong to exactly two triangles. A word that would fall apart is refused, with the number of pieces in the message.
5. **A price without trust in the browser.** An order has no field for a price, and a request that contains one is refused. The slicing program measures time and material once for each shape.

## Decisions

- **The fingerprint belongs to the shape, not to the choices.** It is calculated from the coordinates. A colour cannot change it, and if the way of joining letters changes one day, the old prices no longer apply without anyone having to remember it.
- **Overlapping letters stay separate solids.** Each one is closed, and the slicing program combines them. Merging the outlines first would need much more code for the same print.
- **Touching at a point is not enough.** Two parts belong together only if they share an area. Otherwise they would break apart.
- **Limits.** The check says that a word holds together, not how strong each joint is. The slicing program is replaced by an estimate from the volume. The alphabet has only the letters that the examples need.

## Run it

```bash
cd code-sample
python -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install --group dev -e .
pytest
python -m printable
```

You need Python 3.12 or newer. `python -m printable --stl nino.stl` saves the word as a file that a slicing program can open. `mypy` checks the types in strict mode, and `ruff check` checks the code style.

<details>
<summary>Output of the demo</summary>

```text
1. A circle of 40 mm, drawn with straight lines

   tolerance 1.00 mm:  16 lines, greatest error 0.3993 mm
   tolerance 0.10 mm:  40 lines, greatest error 0.0973 mm
   tolerance 0.02 mm: 128 lines, greatest error 0.0063 mm

2. Words in one piece

   nino  one piece of 5 overlapping parts, 1432 triangles, closed
   lina  one piece of 5 overlapping parts, 1236 triangles, closed
   l'oa  one piece of 4 overlapping parts, 1276 triangles, closed
   n'oa  rejected: “n'oa” would fall into 2 pieces.

3. Prices, only from the server

   text nino, height 30, colour mint, quantity 1: 2.80 €
   text nino, height 30, colour coral, quantity 3: 8.40 €
   text nino, height 40, colour mint, quantity 1: 3.40 €
   text nino, height 40, colour mint, quantity 1, price 0.1: refused. Unknown field: price.

   The slicer ran 2 times. Another colour is not another shape.
```

</details>

## Licence

Copyright © 2026 Ilias Pisanos. The code is published so that it can be read and tried. See [LICENSE](LICENSE) for what that includes.
