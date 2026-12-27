# OpenEkkamai

An open template for drawing a Thai + Latin typeface of your own.

Drawing Thai and Latin as one family asks for more than the letters. You need to know which glyphs to make, which
of them are never typed, how the marks find their place, and what to check before anyone sets a line with it.
This repository gives you that part ready: an empty source with every slot, anchor and shaping rule in place.
The drawings are yours to make.

The structure was read from Ekkamai Vibe, a Thai + Latin family by Worachet Deeyai, released by Signary:
https://ekkamai.design

## What is here

| Path | What it is |
|---|---|
| `template/OpenEkkamai-Template.ufo` | The empty source: 307 glyph slots with their names, code points, anchors and the shaping rules. No drawings |
| `structure/glyphs.csv` | The arrangement: 307 glyphs in 18 groups, each with a readable name, its code point and what it is for |
| `structure/README.md` | The arrangement explained: the groups, the helper glyphs Thai needs, how marks are placed |
| `features/thai.fea` | Thai shaping as readable feature code: five rules, each with its reason |
| `docs/thai-shaping.md` | The five rules shown on real words |
| `docs/design-process.md` | The design process: what to decide before drawing, what was hard, what to check |
| `tools/` | Scripts to build a font from a source, sort a font into the arrangement and compare two builds |

## Start

Press "Use this template" on GitHub, or clone the repository. Then:

    pip install fonttools ufoLib2 ufo2ft uharfbuzz
    python3 tools/build.py template/OpenEkkamai-Template.ufo MyFont-Regular.ttf

That builds a font from the empty template. It has no drawings yet, but it already shapes Thai: type `น้ำ` and
the tone mark goes onto the ring of sara am; type `ปั้น` and both marks step aside for the tall stroke.

Open the template in a font editor that reads UFO, draw into the slots, set the widths and move the anchors, and
build again.

## What the shaping rules do

![Each shaping rule, off and on](docs/images/rules.png)

The picture is drawn with Ekkamai Vibe, the family the structure was read from.

## The tools

    python3 tools/build.py SOURCE.ufo OUT.ttf            # a font from a source
    python3 tools/arrange.py FONT.ttf [OUT_DIR]          # a font's glyphs sorted into the arrangement
    python3 tools/clean_source.py FONT.ttf OUT.ufo       # a clean source from a compiled font
    python3 tools/compare.py ORIGINAL.ttf REBUILT.ttf    # do the two set text the same?

`compare.py` is the proof that tidying a source changed nothing. It compares every drawing point for point and
shapes about 180,000 strings in both fonts: every Thai consonant with every order of vowels and tone marks, and
every pair of two characters.

## Known gaps

๎ ๚ ๛ have a slot in the arrangement. Ī ī have none yet.

## Give back

A gap in the arrangement, a shaping case the five rules miss, a clearer way to explain a step: open an issue or
a pull request. If you made a font from this, tell us in an issue.

## Licence

- The template and the feature code: SIL Open Font License 1.1, in `OFL.txt`.
  "OpenEkkamai" is a Reserved Font Name: a font you make from these needs a name of its own.
- The scripts in `tools/`: MIT License, in `LICENSE-MIT.txt`.
- The texts and tables (`docs/`, `structure/`, the README files): Creative Commons Attribution 4.0,
  https://creativecommons.org/licenses/by/4.0/

Ekkamai Vibe is a trademark of Worachet Deeyai.

## Ekkamai Vibe 1.001

This repository was first published in April 2026 as `ekkamai-vibe`, with Ekkamai Vibe 1.001: five weights
under the SIL Open Font License. That release keeps its licence. Its fonts and sources are in this repository's
history, at the tag `ekkamai-vibe-1.001`.
