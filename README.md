# OpenEkkamai

An open template for drawing a Thai + Latin typeface of your own, with two finished fonts to learn from and
build on: one weight of Ekkamai Vibe, once with loopless Thai, once with looped.

**[Try the demo](https://worachetdee.github.io/OpenEkkamai/)** · **[Download the two fonts](https://github.com/worachetdee/OpenEkkamai/releases/latest)** · **[ภาษาไทย](README.th.md)**

![OpenEkkamai in loopless and in looped Thai](docs/images/hero.png)

Drawing Thai and Latin as one family asks for more than the letters. You need to know which glyphs to make, which
of them are never typed, how the marks find their place, and what to check before anyone sets a line with it.
This repository gives you that part ready, and two finished fonts that show it working.

## The two fonts

| Font | Thai | Latin |
|---|---|---|
| **OpenEkkamai Regular** | Loopless | Sans |
| **OpenEkkamai Looped Regular** | Looped | Slab |

Both are one weight of Ekkamai Vibe by Worachet Deeyai, as it stood in December 2026 (version 2.101): the
Regular of its static fonts, with strokes of 54. They hold the same 317 glyphs in the same order, under the same names, with the same shaping
rules. Only the drawing differs, so the two can be read side by side: open ก in one and in the other.

Both fonts are open: use them, change them, and make a font of your own from them under a name of your own.

Version 1.000 was Ekkamai Vibe 2.101 point for point. Version 1.001 corrects what an audit found in it.
Version 1.002 adds two typing corrections: เ typed twice is shown as แ, and นะค่ะ is shown as นะคะ.
Both can be switched off: they are the `calt` feature (contextual alternates).
[CHANGELOG.md](CHANGELOG.md) lists every change.

OpenEkkamai is one weight. The whole family, with every weight from Thin to Bold in three widths, upright and
italic, is Ekkamai Vibe, released by Signary: https://ekkamai.design

[![Ekkamai Vibe, the whole family: 42 styles and a variable font. Buy the full version at Gumroad](docs/images/full-family.png)](https://stratophic.gumroad.com/l/ekkamai)

## See it

The demo is live at https://worachetdee.github.io/OpenEkkamai/ and is the file `index.html` here, which also
opens from a folder with no server and no network: a tester for both fonts, the shaping rules drawn with each
rule switched off and on, and all 317 glyphs with their names, anchors and the other style drawn over them.

![Each shaping rule, off and on](docs/images/rules.png)

![The glyphs in their groups, one of them large with the other style over it](docs/images/glyphs.png)

![The helper glyphs, which no key types](docs/images/helpers.png)

## What is here

| Path | What it is |
|---|---|
| `index.html`, `demo/` | The demo page and its data |
| `fonts/` | The two fonts, built: TTF to install, WOFF2 for the web |
| `sources/` | Their sources (UFO): every drawing, width, anchor and kerning pair |
| `template/OpenEkkamai-Template.ufo` | The same structure as an empty source. Every slot, anchor and shaping rule is there; the drawings are yours to make |
| `structure/glyphs.csv` | The arrangement: 317 glyphs in 18 groups, each with a readable name, its code point and what it is for |
| `structure/README.md` | The arrangement explained: the groups, the helper glyphs Thai needs, how marks are placed |
| `features/thai.fea` | Thai shaping as readable feature code: six rules, each with its reason, and two typing corrections |
| `docs/thai-shaping.md` | The six rules shown on real words, and the two corrections |
| `docs/first-letters.md` | A first walk: five drawings in the template, built into a font that sets one Thai word |
| `docs/editors/` | Working in a font editor: FontLab, Glyphs, FontForge and RoboFont, and what each has to leave alone in the source |
| `AGENTS.md`, `docs/working-with-an-agent.md` | For work with an AI agent: the brief an agent reads (rules, checks, what was learned), and prompts to start from |
| `.claude/skills/thai-latin-type-design/` | A skill for AI agents: what was learned about designing Thai and Latin together, by topic |
| `docs/design-process.md` | The design process: what to decide before drawing, what was hard, what to check |
| `docs/building.md` | Building and checking: the pinned environment, the commands, the release archive |
| `docs/fontbakery.md` | Every FontBakery finding, and what it is |
| `tools/` | The scripts that made and checked all of the above |
| `tests/` | The Thai strings every build must set the same way, the expected results, tests of the tools, and the list of known faults |
| `CHANGELOG.md` | Every change, version by version |

## Start

Press "Use this template" on GitHub, or clone the repository. Then:

    pip install -r requirements.txt
    python3 tools/build.py template/OpenEkkamai-Template.ufo MyFont-Regular.ttf

That builds a font from the empty template. It has no drawings yet, but it already shapes Thai: type `น้ำ` and
the tone mark goes onto the ring of sara am; type `ปั้น` and both marks step aside for the tall stroke.

Open the template in a font editor that reads UFO, draw into the slots, set the widths and move the anchors, and
build again. When you are unsure how a letter or a mark is made, open the same glyph in `sources/`.

[Your first five letters](docs/first-letters.md) walks through it with one word.

## The tools

    python3 tools/arrange.py FONT.ttf [OUT_DIR]          # a font's glyphs sorted into the arrangement
    python3 tools/clean_source.py FONT.ttf OUT.ufo       # a clean source from a compiled font
    python3 tools/build.py SOURCE.ufo OUT.ttf            # a font from a source
    python3 tools/compare.py ORIGINAL.ttf REBUILT.ttf    # do the two set text the same?
    python3 tools/show.py FONT.ttf "กาน้ำ" OUT.svg        # a word as the font sets it, as a picture
    python3 tools/demo_data.py                           # the demo's data, after a font changed
    python3 tools/qa.py                                  # is everything correct? (fonts, sources, template)

`compare.py` is the proof that tidying a source changed nothing. It compares every drawing point for point and
shapes about 163,000 strings in both fonts: every Thai consonant with every order of vowels and tone marks, and
every pair of two characters.

## What was checked

Two kinds of check, because they catch different faults.

**Is it the same?** For 1.000, each font was built from its clean source and compared with the Ekkamai Vibe
font it was read from: 307 glyphs point for point, 80,250 Thai sequences and 81,796 pairs. No difference in
either. Four small faults were then planted on purpose (one shaping rule removed, one anchor moved by 5 units,
one kerning pair changed by 3, one point moved by 1) and the check caught each one. Today the same tool checks
that the fonts in `fonts/` are what the sources build.

**Is it correct?** A copy that matches its original also matches the original's faults: ÿ showed an epsilon,
and the comparison passed. So `tools/qa.py` checks each font on its own evidence, without looking at the
original: every character is mapped and drawn, every accented letter is as wide as its letter, no mark touches
a letter or another mark in the test strings, the licence and embedding records are right, the template builds,
and the release archive holds what it should. It runs on every push, with FontBakery beside it.

For 1.002, `tools/qa.py` finds no fail in either font. Five findings are known and put off to version 1.010,
all of them about the line measures; `tests/known-issues.json` names each with its reason. 45 warnings remain,
every one in the report: accents that follow the body of a slab letter, details of outlines as they were
drawn, the line measures. The 31 tests of the tools pass, and both fonts are byte for byte what their sources
build. FontBakery finds 1 fail in each font with its universal profile (the fonts are not hinted, so they
carry no smart dropout control) and 7 with its Google Fonts profile; [docs/fontbakery.md](docs/fontbakery.md)
says what each one is.

What is known and not yet corrected is listed at the end of [CHANGELOG.md](CHANGELOG.md). The fonts are not
hinted.

## Give back

A gap in the arrangement, a shaping case the six rules miss, a clearer way to explain a step: open an issue or
a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) says what is wanted and how to check a change. If you made a
font from this, tell us in an issue.

[ROADMAP.md](ROADMAP.md) says where the project is meant to grow: pinyin first, then Japanese kana, and a small
start on kanji and Chinese characters.

## Licence

- **The two fonts and their sources** (`fonts/`, `sources/`): SIL Open Font License 1.1, in `OFL.txt`.
  "OpenEkkamai" is a Reserved Font Name: a font you make from these needs a name of its own, and stays under
  the same licence.
- **The empty template, the feature code, the tools and the checks** (`template/`, `features/`, `tools/`,
  `tests/test_tools.py`, `.github/workflows/`): MIT License. Its text is `LICENSE.txt` in the first three
  folders. A font you draw in the template is yours to name, license and sell.
- **The texts, tables and pictures** (`docs/`, `structure/`, `tests/`, the README and other `.md` files):
  Creative Commons Attribution 4.0, https://creativecommons.org/licenses/by/4.0/
- **The demo** (`index.html`, `demo/`): the page and its code are under the MIT License; `demo/data.js` holds
  outlines of the two fonts and is under the OFL with them. `demo/LICENSE.txt` says so in full.

Ekkamai Vibe is a trademark of Worachet Deeyai.

## Credit

What the licences already ask of you:

- A font made from the two fonts keeps their copyright line and the OFL with it, so every copy says where it
  came from.
- A copy of the template, the feature code or the tools keeps its `LICENSE.txt`, with its copyright line.
- A text or table you reuse names its source, as CC BY 4.0 asks.

Beyond that it is a request, not a condition: if you make a font with OpenEkkamai, say so where you describe
your font. A line like this is enough:

    Built on OpenEkkamai by Worachet Deeyai: https://github.com/worachetdee/OpenEkkamai

## Ekkamai Vibe 1.001

This repository was first published in April 2026 as `ekkamai-vibe`, with Ekkamai Vibe 1.001: five weights
under the SIL Open Font License. That release keeps its licence. Its fonts and sources are in this repository's
history, at the tag `ekkamai-vibe-1.001`.
