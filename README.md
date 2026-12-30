# Printopia Crafts

**An online shop where customers design the product they want to order: 3D prints, stickers and cards.** The 3D view shows the exact shape that will be printed, and the price is based on the actual print time and material. I designed and developed the platform, from the concept to the print files.

<p align="center">
  <img src="docs/images/sign.webp" width="100%" alt="The 3D studio of Printopia Crafts: a blue sign with the name Maria in Greek and two pink hearts, with the design tools on the left and the print check on the right">
</p>

**[Open the case study on iliaspisanos.com](https://iliaspisanos.com/projects/printopia-crafts/)**, with a recording and an interactive preview

[Studios](#studios) · [My contribution](#my-contribution) · [Architecture](#architecture) · [Code sample in Python](#code-sample)

<table>
  <tr><th align="left" scope="row">Role</th><td>Full Stack Developer &amp; Technical Lead</td></tr>
  <tr><th align="left" scope="row">Year</th><td>2026</td></tr>
  <tr><th align="left" scope="row">Built with</th><td>PHP, WordPress, WooCommerce, JavaScript, Three.js, Fabric.js, Python, Bambu Studio CLI, GitHub Actions, Playwright</td></tr>
  <tr><th align="left" scope="row">Status</th><td><b>In development</b>, not open to the public yet</td></tr>
</table>

> [!NOTE]
> This repository is a case study with a separate [code sample in Python](code-sample). The source code of the platform is not public. The code in `code-sample` was written for this repository, is not part of the platform and contains no code from it.

## The problem

Customers want a name for a child's door, a cake topper or a QR stand for a café, but most of them have an idea rather than a design file. And a design that looks right on screen cannot always be printed: the letters must touch each other, thin strokes may disappear, an accent needs support and a tall word may not stand.

For this reason I set one principle for the whole platform: **the shape that customers see is the shape that will be printed.**

## Studios

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/studios.webp" width="100%" alt="Six groups of products: 3D prints and figures, gifts, celebrations, pets, clothes and prints, stickers and cards">
      <p><b>One question at the start.</b> The products are grouped by what the customer wants to create.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/cake-topper.webp" width="100%" alt="A golden cake topper with joined Greek letters on two sticks, and its width and height in millimetres">
      <p><b>Cake toppers in one piece.</b> The letters move closer until they touch, and every accent is joined to its letter.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/sticker.webp" width="100%" alt="The sticker editor with a red star and a text on a round sticker. A dashed line marks the safe area">
      <p><b>Stickers in real size.</b> All dimensions are in millimetres, so the cutting line is ready together with the design.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/business.webp" width="100%" alt="QR stands, business cards, a sign and stickers in one style, for small businesses">
      <p><b>Business Studio.</b> Seven steps lead to QR stands, table numbers, cards and stickers in a consistent style.</p>
    </td>
  </tr>
</table>

| Studio | What the customer designs |
|---|---|
| Names and signs | A name with decorations and a base, flat, in 3D and on a shelf |
| Couples | Two names or two initials, one heart and a date |
| Birth plaques | Name, date, weight and height, with a moon as decoration |
| Pets | A name joined to a paw print |
| Cake toppers | A phrase with joined letters and two sticks |
| Stickers | An image, a text or a drawing, cut to the chosen shape |
| Cards and paper crafts | Cards, invitations and labels. The same machine cuts, scores and writes with a pen |
| 3D printing | An STL or 3MF file of the customer, checked and sliced for its price |

Twelve studios use the same geometry engine, and six of them are ready for customers. Keychains, magnets and tags will follow after physical tests. Figures from a photograph and the search for a 3D model by photograph are in progress. Payments, email and the production server are the next steps before the launch.

<p align="center">
  <img src="docs/images/phone-home.webp" width="24%" alt="Homepage on a phone">
  <img src="docs/images/phone-birth.webp" width="24%" alt="A birth plaque with an invented name, a date and a moon, on a phone">
  <img src="docs/images/phone-pet.webp" width="24%" alt="The name of a pet, joined to a paw print, on a phone">
  <img src="docs/images/phone-couple.webp" width="24%" alt="Two names with a heart between them, joined into one piece, on a phone">
</p>

## My contribution

I led the project technically, set the quality standards for curves, walls and colours, and decided which products are ready.

| Part of the platform | What I developed | Technical implementation |
|---|---|---|
| Geometry engine | The engine that builds the actual object on the server | It joins the parts that belong together, rejects what cannot be printed and provides one shape to the 3D view and to the print file |
| Design tools | Interactive 2D and 3D studios, each with its own steps | Three.js displays the object from the server with its actual thickness. The 2D tools use Fabric.js |
| Pricing | A single calculation, performed only on the server | A background worker slices each piece with fixed settings and returns the print time and the material |
| Production | The preparation of every order for the workshop | A verified set of files. No file is sent to a machine automatically |
| Business Studio | Seven steps from the type of business to a request for a quote | The choice of the business fills in a suggested package, and the QR codes are generated on the visitor's own device |
| Quality | Tests of the studios and of the order process | Browser tests with Playwright, and a comparison of the automatic print time with the slicer's own result |

The shop runs on WooCommerce with the commercial Rey theme. The 3D slicing is performed by Bambu Studio, which is used without changes.

## Architecture

```mermaid
flowchart TD
    studio["Studio<br>text, shape, colours, size"] --> geometry["Geometry engine<br>builds and checks<br>the object"]
    geometry --> view["3D view<br>Three.js in the browser"]
    geometry --> slicer["Slicing worker<br>actual print time<br>and material"]
    slicer --> price["Price<br>calculated only<br>on the server"]
    price --> workshop["Workshop files<br>print file, manifest, checks"]
```

The customer's choices are sent to one geometry engine on the server. The engine builds the object once: the browser displays it, the slicer calculates the time and the material, and the workshop prints it. All three use the same shape, so the preview corresponds to the print.

## From a choice to a price

```mermaid
sequenceDiagram
    participant C as Browser
    participant S as Server
    participant W as Slicing worker
    C->>S: Text, shape, colours, size
    S->>S: Build the object and check it
    S-->>C: Shape for the 3D view
    alt New shape
        S->>W: The same shape
        W-->>S: Print time and material
    else Known fingerprint
        S->>S: Use the stored result
    end
    S-->>C: Price
```

1. **Every change is checked for printing.** The server looks for thin parts, loose pieces and problems with stability. A model that is not watertight is rejected before its price is calculated.
2. **The price comes from the print, not from a table of sizes.** Each piece is sliced with fixed settings.
3. **An order never uses a number sent by the browser.** The server calculates the price from its own data.
4. **The same piece is sliced only once.** Each shape has a fingerprint. The colour is not part of it, because it changes neither the shape nor the price.

## Curves with a tolerance of 0.02 mm

A print file describes a curve with short straight lines. The tolerance defines how far they may be from the curve. In Printopia Crafts it is **0.02 mm**.

The difficult part is the joining of letters, because the outline must stay smooth while its corners stay sharp. Each point returns to the exact curve it came from, corners are rebuilt where two lines meet, and the number of points depends on the curvature. In the final test, 95% of the points of each letter were within about 0.02 mm of the original outline, with the largest deviations at sharp corners.

## A decision and its cost

Every product has a status, and the shop will offer only the ones I have approved. Names, plaques and cake toppers are approved. The design tools for keychains, magnets and tags are complete as well, but these products stay closed until they have been tested in everyday use. The shop will therefore open with fewer products than the tools could already design.

## Code sample

[![Code sample](https://github.com/IliasPis/printopia-crafts-showcase/actions/workflows/code-sample.yml/badge.svg)](https://github.com/IliasPis/printopia-crafts-showcase/actions/workflows/code-sample.yml)

The folder [`code-sample`](code-sample) contains a small Python library that prepares a word for a 3D printer: **it draws curves with a guaranteed tolerance, joins the letters into one piece, closes the solid and calculates the price on the server.** It has 210 tests and uses only the standard library.

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="code-sample/docs/typed.svg" width="100%" alt="The word nino as separate letters. Each letter and the dot of the i have their own colour">
      <p><b>As typed:</b> five loose parts</p>
    </td>
    <td width="50%" valign="top">
      <img src="code-sample/docs/joined.svg" width="100%" alt="The same word with overlapping letters and a lowered dot, all in one colour">
      <p><b>As printed:</b> one piece. The code of the sample has drawn both pictures</p>
    </td>
  </tr>
</table>

| Topic | Code | Tests |
|---|---|---|
| Curves with a proven limit for the error | [`curves.py`](code-sample/src/printable/curves.py) | [`test_curves.py`](code-sample/tests/test_curves.py) |
| Letters that hold together | [`lettering.py`](code-sample/src/printable/lettering.py) | [`test_lettering.py`](code-sample/tests/test_lettering.py) |
| Closed solids, their fingerprint and an STL file | [`shape.py`](code-sample/src/printable/shape.py) | [`test_shape.py`](code-sample/tests/test_shape.py) |
| Prices that the browser cannot influence | [`pricing.py`](code-sample/src/printable/pricing.py) | [`test_pricing.py`](code-sample/tests/test_pricing.py) |

```bash
cd code-sample
python -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install --group dev -e .
pytest
python -m printable
```

The [documentation of the sample](code-sample/README.md) explains the structure, the decisions and the limits.

## Credits

- **Platform:** WordPress and WooCommerce, with the commercial Rey theme
- **Slicing:** Bambu Studio
- **3D and 2D in the browser:** Three.js and Fabric.js

Text © 2026 Ilias Pisanos. The name, the logo and the pictures of the shop belong to their respective owners. The code sample has [its own licence](code-sample/LICENSE).
