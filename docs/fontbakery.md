# FontBakery: what it finds and what each finding is

FontBakery 1.1.0, run on the fonts of version 1.001, each font alone, with the `universal` profile and with the
`googlefonts` profile (`--skip-network`). `docs/building.md` has the commands. Counts for each font:

| Profile | Font | Fail | Warn | Pass |
|---|---|---|---|---|
| universal | OpenEkkamai Regular | 1 | 2 | 79 |
| universal | OpenEkkamai Looped Regular | 1 | 3 | 78 |
| googlefonts | OpenEkkamai Regular | 7 | 12 | 99 |
| googlefonts | OpenEkkamai Looped Regular | 7 | 10 | 101 |

Every finding is in one of three classes:

- **Fault**: the font is wrong or incomplete, and a version is named that mends it.
- **Google Fonts rule**: a condition for a font on Google Fonts. It matters when the fonts are handed in there,
  and some of these are decisions for the designer, not corrections.
- **Not a fault**: the check questions something that is meant.

## Fails

| Check | Profile | Class | What it says, and what follows |
|---|---|---|---|
| `smart_dropout` | both | Fault, 1.030 | The fonts have no hinting, and no `prep` table that asks Windows for smart dropout control. To be added in the build with the release automation |
| `googlefonts/gasp` | googlefonts | Fault, 1.030 | No `gasp` table. Added together with the one above |
| `googlefonts/use_typo_metrics` | googlefonts | Fault, 1.010 | The fonts do not ask Windows to use the typo line measures. Set with the line measures in 1.010 (`tests/known-issues.json` holds the same subject) |
| `googlefonts/glyph_coverage` | googlefonts | Fault, 1.020 | Google's Latin Core set is not complete: 185 of its 319 characters are there. Its Latin Kernel set is complete (116 of 116). `ROADMAP.md`, version 1.020 |
| `googlefonts/family_name_compliance` | googlefonts | Google Fonts rule | "OpenEkkamai" is written in CamelCase. The name is the designer's choice and a Reserved Font Name. A decision for a submission, not a correction |
| `googlefonts/font_copyright` | googlefonts | Google Fonts rule | Google asks for "Copyright 2026 The OpenEkkamai Project Authors (URL)". The notice names the designer and the Reserved Font Name, and stays as it is |
| `googlefonts/license/OFL_copyright` | googlefonts | Google Fonts rule | The same, for the first line of `OFL.txt` |

## Warnings

| Check | Font | Class | What it says, and what follows |
|---|---|---|---|
| `googlefonts/vertical_metrics` | both | Not a fault | The line is 1.587 of the em; Google suggests 1.2 to 1.5 for Latin. Thai marks need the room. Looked at again with the line measures in 1.010 |
| `googlefonts/vendor_id` | both | Google Fonts rule | The vendor code is `NONE`. A registered code is the designer's to choose |
| `googlefonts/name/rfn` | both | Google Fonts rule | The copyright holds a Reserved Font Name. Google Fonts does not take fonts with one. Kept: `OFL.txt` reserves "OpenEkkamai" |
| `googlefonts/meta/script_lang_tags` | both | Google Fonts rule | No `meta` table that names Thai and Latin. Added with a submission |
| `googlefonts/article/images`, `googlefonts/metadata/unreachable_subsetting` | both | Google Fonts rule | About the files of Google's own repository (an article, the subsets). Nothing in the fonts |
| `outline_direction` | both | Fault, 1.010 | Outer contours run counter-clockwise: in every glyph of the loopless font, in 44 glyphs of the looped font. They draw correctly. `tools/qa.py` reports the same |
| `overlapping_path_segments` | Looped | Fault, 1.010 | ½ has a curve without length. One of the 31 doubled points `tools/qa.py` lists |
| `outline_short_segments`, `outline_semi_vertical`, `outline_colinear_vectors` | Loopless | Fault, 1.010 | Very short curves in Q and 2, one line in ึ that is 1 unit off level, two straight lines in µ and π that could be one. None shows in print or on screen |
| `contour_count` | both | Not a fault | ญ ฐ ๏ ๕ and the cedilla have another number of contours than most fonts: the design draws them so (the cedilla as two pieces) |
| `math_signs_width` | both | Not a fault | < > ≤ ≥ are 375 wide, + − = ± ÷ 433, × 435. As designed. A question for 1.020 when the Latin set is completed |

## What changes when

- **1.010** (line measures, Thai refinement): `use_typo_metrics`, `vertical_metrics`, the outline warnings.
- **1.020** (Latin Core): `glyph_coverage`, `math_signs_width`.
- **1.030** (release automation): `smart_dropout`, `gasp`. From then on the continuous checks can fail on a
  FontBakery finding that is not in this list.
- **A submission to Google Fonts** needs the designer's word on the name, the copyright notice, the Reserved
  Font Name and a vendor code. Nothing of that is changed without it.
