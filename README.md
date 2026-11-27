# Olde Worlde Brand Book, Edition 01

A full brand identity for [oldeworlde.eu](https://www.oldeworlde.eu/): a 45-spread brand book with strategy, identity, voice, applications and rollout. It is a proposal for management review.

## Contents

| Path | What it is |
|---|---|
| `brandbook/index.html` | The brand book as an interactive web page (built file, do not edit) |
| `brandbook/Olde-Worlde-Brand-Book-Edition-01.pdf` | The same book as a 45-page 16:10 PDF |
| `brandbook/src/book.html` | Source of the book |
| `brandbook/assets/logo/` | Outlined vector logos: wordmark, horizontal and stacked lockups, Dial symbol, seal, each in Kiln, Porcelain and Brass |
| `brandbook/assets/tokens/` | Colour, type and motion tokens as CSS and JSON |
| `brandbook/img/` | Real product packshots, and AI-generated concept photography made from real product references |
| `brandbook/audio/the-click.mp3` | Draft sonic logo (AI-generated, to be replaced by a real recording) |
| `brandbook/tools/` | `make_logo.py` (outlines the wordmark from Jost Medium) and `build.py` (assembles the book) |

## Rebuild

```bash
python3 brandbook/tools/make_logo.py path/to/Jost-Medium.ttf brandbook/assets/logo
python3 brandbook/tools/build.py
```

## Before external use

- Run a trademark search on the wordmark and Dial, and have a type designer finalise the master artwork.
- The lifestyle images and the click sound are AI-generated concept material. Use them as the brief for a commissioned shoot and recording, not as published product imagery.
- Compliance must approve product claims and certification wording. Example copy marked "confirm per SKU" must be checked.
- Pantone and CMYK values are nearest matches. Confirm them against a swatch book and a press proof.
- Per company policy, a person must review all AI-assisted output before it is distributed externally.
