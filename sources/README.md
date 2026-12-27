# The sources

| Source | Read from |
|---|---|
| `OpenEkkamai-Regular.ufo` | Ekkamai Vibe 2.101, Regular |
| `OpenEkkamaiLooped-Regular.ufo` | Ekkamai Vibe Looped of 10 December 2026, at the same stroke |

Both have strokes of 54. In Ekkamai Vibe's static fonts that weight is called Regular; on its variable font's
scale it is 300.

Each was made with `tools/clean_source.py` and follows `structure/glyphs.csv`. Drawings, widths, mark positions
and kerning are the original's, untouched; `tools/compare.py` finds no difference between a font built from the
source and the original.

What the cleaning changed is the structure only: readable glyph names, the fixed order, anchors named `top`,
`bottom` and `tone`, the feature code of `features/thai.fea`, and nine leftover glyphs and two wrong code points
removed (`structure/cleaned-out.csv`).

`identity.json` holds the name records both sources carry: copyright, licence, version and weight class.

To build:

    python3 tools/build.py sources/OpenEkkamai-Regular.ufo fonts/OpenEkkamai-Regular.ttf
    python3 tools/build.py sources/OpenEkkamaiLooped-Regular.ufo fonts/OpenEkkamaiLooped-Regular.ttf

The curves are quadratic, as in the fonts they were read from.
