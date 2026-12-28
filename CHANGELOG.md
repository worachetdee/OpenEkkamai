# Changelog

Every change to the two fonts, the template and the tools, newest first.

## 1.002

Two typing corrections, in both fonts and in the template. No drawing, width, kerning pair or mark position
changed, and the six shaping rules are as they were: between 1.001 and 1.002, `tools/compare.py` finds 6 of
162,907 shaped strings set differently in each font, the six that hold a doubled เ or the particle with ค่ะ.

Both change only what is shown. The text stays as typed, so copying, searching and spell-checking still meet
what was typed. [Thai shaping](docs/thai-shaping.md) shows both, with their limits.

- **เ typed twice is shown as แ.** `เเม่` is drawn as แม่, with the font's own แ: the same glyph, width and
  kerning as a typed แ. No Thai word holds two เ in a row, so there is no exception.
- **นะค่ะ is shown as นะคะ.** After the particle นะ the polite word is คะ; the ่ is taken off. A word that only
  ends in นะ keeps the ค่ะ after it: ชนะค่ะ, ยานพาหนะค่ะ, แจ้งวัฒนะค่ะ. The font reads the letters before the
  นะ to tell the two apart, by a list of 115 endings found from four Thai word lists and 19,006 uses of the
  particle in real text. On those, 99.95 % of the uses are corrected and 279 of the 308 dictionary words
  that end in นะ keep their ค่ะ. น่ะค่ะ, นะค่า, นะ ค่ะ with a space, and ค่ะ on its own are not touched.
  Known limits: มานะ on its own (also as a name) loses its ่, since มานะค่ะ cannot be told from มา and a
  mistyped นะคะ; so do names that end in a vowel and นะ, as Japanese names do (ฮานะ, ยูนะ); and the particle
  after a word that ends like a protected one stays as typed (หายนะค่ะ).
- **They can be switched off.** Both rules are the feature `calt` (contextual alternates), which is on unless
  it is switched off; the six shaping rules stay in `ccmp` and do not lean on it. On a web page,
  `font-feature-settings: "calt" 0` shows the text as typed; in a layout program it is the setting for
  contextual alternates. For one place only, put a zero-width non-joiner (U+200C) between the two เ, or
  between นะ and ค่ะ. [Thai shaping](docs/thai-shaping.md#the-calt-feature-how-to-switch-them-off) explains
  the feature.
- **Where it was tried.** HarfBuzz and macOS (CoreText) set every test word the same, with `calt` on and
  with it off, and so does a browser page (WebKit and Chromium). Windows programs were not tried. Microsoft's own
  description of Thai shaping names `ccmp` and not `calt`, and Word has contextual alternates as a setting
  of its own: a program that does not apply `calt` shows the text as typed, and the shaping is not affected.
- **In your own font.** A font built from the template gets both. To leave them out, take the lookups
  `e_twice`, `na_kha` and `without_mai_ek` and the feature `calt` out of `features/thai.fea`.
- **The checks.** `tools/qa.py` has a new check, `typing`: the 210 words of `tests/na-kha-keep.txt` must keep
  their ่, the 59 phrases of `tests/na-kha-correct.txt` must lose it, and a doubled เ must be set as แ.
  `tests/thai-regression.txt` has 19 more words. `tools/compare.py` now shapes the regression words as well:
  its made-up sequences and pairs hold no five-character word, so it could not see the นะค่ะ rule removed. A
  new test removes each rule of `ccmp` and of `calt` in turn and expects a difference. The check `typing`
  also switches `calt` off: every correction must then be gone, and every other test word set the same.
- **The demo** has two more cards, for the two corrections.
- **Version** 1.002 in the name records.

## After 1.001

Not a release of the fonts: they are as in 1.001.

- **The template restricted embedding.** `template/OpenEkkamai-Template.ufo` did not state its embedding
  setting, so a font built from it said "preview and print only" (`OS/2.fsType` 4), the fault 1.001 corrected
  in the two fonts and left in the template. The template now says "installable" (`openTypeOS2Type` is an empty
  list). If you started a font from the template before this, add the same to your `fontinfo.plist`.
  `tools/qa.py` now checks the font the template builds, and a test plants the fault.
- **A brief for AI agents**, new: `AGENTS.md` (what is here, the rules that always hold, how to check a change,
  what was learned making 1.000 and 1.001) and `docs/working-with-an-agent.md` (what an agent is good for here
  and prompts to start from). `CLAUDE.md` points Claude Code to the brief.
- **A skill for AI agents**, new in `.claude/skills/thai-latin-type-design/`: what was learned about designing
  Thai and Latin together, in seven reference pages (Thai letters, marks and shaping, Latin beside Thai, weight
  and width, measuring, checking, working with the designer).
- **Guides for font editors**, new in `docs/editors/`: FontLab, Glyphs, FontForge and RoboFont, and which files
  of the source an editor has to leave alone. The FontForge page rests on a trial with FontForge itself, run by script; the three
  others are written from the editors' own manuals and are not yet tried.

## 1.001

A corrective release. The design, the proportions and the strokes are as they were. What changed is listed
here in full, and `tools/qa.py` checks each point.

Both fonts now hold 317 glyphs (were 307) and 290 characters (were 287). No character was lost.

### Both fonts

- **ÿ (U+00FF) showed a wrong drawing**, an epsilon 948 wide. It is now y + dieresis, placed as ý is.
- **New: Ī and ī** (U+012A, U+012B), as I + macron and dotless i + macron.
- **New: ™** (U+2122). T and M from 391 to 710, with the stroke of the superior figures (48).
- **Drawn: ๎ ๚ ๛** (U+0E4E, U+0E5A, U+0E5B), which had a slot and no drawing.
  - ๎ is two bowls open to the right, with the stroke of the other upper marks (47).
  - ๚ is the head and stem of ฯ, cut at the line, twice: the second head springs from the first stem.
  - ๛ is an open ring whose end rises into a zigzag and a tail, with the letters' stroke (54).
- **A wide upper mark ran into ใ ไ โ.** These vowels are written before the next letter and are taller than
  it, and a wide mark on the letter before them reached into their top: the ้ of ผู้ใหญ่ and ได้ใจ, the ั of
  กั้โ. A sixth shaping rule now swaps the mark for a form set back from the vowel. Seven marks have such a
  form (`.back`): ั ็ ้ ๊ ๋ ์ ํ. How far each is set back is measured, so that the white his later versions
  leave there is kept (loopless 40 units, Looped 95): loopless ั 100, ้ 95, ๊ 85, ํ 55, ๋ 30, ์ 5, ็ 0;
  Looped ั 180, ้ 170, ๊ 165, ํ 135, ๋ 105, ์ 80, ็ 75. Checked on every consonant with every upper mark
  and stack before every leading vowel (8,280 clusters in each font): no ink touches.
- **Embedding.** The fonts said "preview and print only" (`OS/2.fsType` 4). They now say "installable" (0),
  as an open font should. The sources and `sources/identity.json` say the same.
- **Kerning of accented letters.** An accented letter had no kerning at all, so `AV` was kerned and `ÁV` was
  not. Each now kerns as its letter does: 2,209 pairs added in each font. No added pair brings two letters
  closer than their plain letters stand.
- **Version** 1.001 in the name records.

### OpenEkkamai Regular (loopless)

- **Lower vowels under ฎ ฏ ฤ ฦ.** The low forms of ุ and ู touched the stroke above them, with no white
  between. They now hang 50 units below it, about the white this font keeps between an upper vowel and the
  tone mark above it. The lowest ink of the font moves from -400 to -450; the line's descent is 467.
- **Three kerning pairs pushed two glyphs into each other** and were loosened until 20 units of white are left
  (1,047 of the font's 1,052 pairs already kept that much): `F"` -85 to -55, `T"` -80 to -55, `f]` -60 to -25.

### OpenEkkamai Looped Regular

- **33 accented letters had the width of the sans letter**, not of the slab letter they stand on, so `ÁÁ`
  overlapped by 88 units. Each now has its letter's width, and its accent has moved with the letter (over
  the slab a, which grows a foot to the right only, by half the foot):
  À Á Â Ã Ä Å (679 to 795), È É Ê Ë (622 to 660), Ì Í Î Ï (238 to 314), Ñ (688 to 764), Ù Ú Û Ü (715 to 791),
  Ý Ÿ (633 to 749), à á â ã ä å (503 to 541), ì í î ï (204 to 280), ñ (509 to 585), ù ú û ü (509 to 585),
  ý (490 to 606).
- **The dotless i was the sans stem**, so ì í î ï stood on a different letter than i. It is now the slab i
  without its dot.
- **Lower vowels under ฤ ฦ** overlapped the tail. They now hang 50 units below it.
- **The short form of ฬ** (used when an upper mark follows) was made of five overlapping pieces, and its loop
  met the middle diagonal. It is redrawn as one outline from ฬ itself: the loop and tail of ฬ, moved down as
  they are, and the middle peak lowered from 532 to 451 so the loop stands clear.
- **41 kerning pairs pushed two slab letters into each other** (their serifs overlapped) and were loosened
  until 20 units of white are left: `Ax` `Rx` `Xx` -35 to -5; `Kx` -40 to -10; `KV` `KW` `KX` `KY` `VX` `VY`
  `WX` `WY` `XV` `XW` `XY` `YV` `YW` `YX` `YY` -30 to -5; `kv` `kw` -35 to -5; `kx` `ky` `vv` `xx` `yv`
  -30 to -5; `vx` `wx` `yx` -35 to -5; `xv` `xw` -35 to -10; `rx` -40 to -10; `F"` -85 to -55; `T"` -80 to
  -55; `K"` -75 to -20; `K'` `K’` -75 to -50; `V"` -60 to -20; `W"` -50 to -20; `X"` `Y"` -65 to -20.

### Template and arrangement

- Ten new slots: `Imacron`, `imacron`, `trademark`, and the seven `.back` forms of the upper marks.
  `ydieresis` is now a composite of y and dieresis.
- `features/thai.fea` has a sixth rule (a wide upper mark before ใ ไ โ). The template carries it, so a font
  drawn in the template has the slots and the rule ready.
- `structure/glyphs.csv` has 317 rows; ๚ and ๛ are marked `drawn`.

### Tools

- **`tools/clean_source.py` could delete a folder.** It removed whatever stood at the output path before
  writing. It now stops when the output exists, unless `--overwrite` is given; it replaces only a UFO; and it
  writes the new source in full beside the old one before it swaps them. It also reads a font built from a
  clean source (glyphs under production names such as `uni0E01`), not only the original.
- **`tools/compare.py` let a lost character pass.** A code point that the second font no longer has, or maps
  to another glyph, is now a difference, unless `structure/cleaned-out.csv` lists it. It also compares the
  line measures and where every mark stands, and shapes each string once: 80,250 Thai sequences, where it
  used to count 98,250 with repeats.
- **New: `tools/qa.py`**, twelve checks that do not lean on the original fonts (a fault that was already there
  must not pass because it was there before): characters, empty glyphs, composites, outlines, Thai marks
  that touch, line measures, shaping and metrics against snapshots, licence and names, the one feature code,
  the build, the template, the release archive. It writes a report as JSON.
- **New: `tests/`**. 29 tests of the tools themselves, each planting a fault and expecting it found; 28 Thai
  regression strings; the two snapshots; and `tests/known-issues.json`, the list of known faults that are put
  off to a later version, each with its reason.
- **New: continuous checks** (`.github/workflows/qa.yml`): the tests, both builds and the template, the fonts
  against fresh builds, `tools/qa.py`, and FontBakery with both profiles.
- **Pinned packages** (`requirements.txt`, `requirements-qa.txt`), and builds that repeat: built at the moment
  a font states, a source gives the same file byte for byte.
- **One feature code.** `features/thai.fea` is the only place the rules are written; every source carries a
  copy, and `tools/qa.py` fails when a copy differs.
- **New documents:** `docs/building.md` (the environment, building, checking, the release archive) and
  `docs/fontbakery.md` (every FontBakery finding, and what it is).

### Demo

- **Pictures were cut off.** A tone mark over an upper vowel and a vowel under ฎ reached outside the picture.
  Each picture now takes its room from the ink of the glyphs where shaping put them, and all examples share
  one scale and one baseline. `tools/show.py` grows its picture the same way.
- **The tester's lines met.** Its line height now comes from the highest and lowest ink the style can set,
  measured over every Thai syllable, so a lower vowel does not meet the marks of the next line.
- **On a phone the size slider and the text disagreed.** The slider and the number now show the size the
  text really has.
- **A malformed address** (`?glyph=%E0%`) stopped the page. Values that are missing, unknown or unreadable
  are passed over.
- **Substitution and positioning are told apart**: the cards say which rule swaps a glyph and where an anchor
  places a mark. A seventh card shows the new rule on ได้ใจ.
- `docs/thai-shaping.md` shows rule 4 on นาฬิกา and กีฬา, and the new rule 6.
- `demo/data.js` is made again from the 1.001 fonts. `demo/LICENSE.txt` says what licence each part of the
  demo is under.

### Found and left for a later version

These were in 1.000 and are still in 1.001. Each is listed in the QA report, so it cannot pass unnoticed.

- **Looped, ฎ ฏ with a lower vowel:** the vowel hangs 10 to 22 units under the letter. More room needs a
  deeper descent than the font's line allows today (1.010, with the line measures).
- **Line measures.** The highest mark stack stands at 1,120 in the loopless font and up to 1,320 in the Looped
  font (ศ with an upper vowel and a tone mark), above the 1,115 that Windows keeps free. In the Looped font
  two lines can meet: กุ้ง above ซึ่ง collide by 42 units at the font's own line height (1,587). Until the line
  measures are set in 1.010, set looped Thai with a line height of 1.7 or more. `tests/known-issues.json`
  holds these four findings.
- **Two records differ from the font the sources were read from**, since 1.000: the fonts do not ask Windows
  for the typo line measures (Ekkamai Vibe 2.101 does), and the underline is at -75, 50 thick (2.101: -76, 48).
  Both belong to the line measures (1.010). `tools/clean_source.py` now carries them over when it reads a font.
- **Looped kerning.** About 190 more pairs bring slab letters closer than 20 units without touching. The
  Looped font needs kerning of its own (1.020).
- **Looped outlines.** 31 control points lie on a neighbouring point, in 16 glyphs. They draw correctly;
  removing them means re-fitting curves (1.010).
- **Contour direction.** The loopless font winds every outline counter-clockwise; the Looped font winds 43
  glyphs that way and the rest clockwise. Both render correctly. TrueType asks for clockwise (1.010).
- **Loopless:** ึ and ื overlap ์ when typed together, which Thai does not do. The cedilla is two pieces
  that overlap by 5 units.
- **Looped:** ๎ ๚ ๛ and ™ are the loopless drawings, as ® and ๏ are.
- **FontBakery:** the fonts have no `gasp` table and no smart dropout control (1.030), and Google's Latin Core
  set is not complete (1.020). `docs/fontbakery.md` lists every finding.

## 1.000

27 December 2026. The first release: OpenEkkamai Regular and OpenEkkamai Looped Regular, read from Ekkamai
Vibe 2.101 and identical to it point for point, with their sources, the empty template, the shaping rules and
the tools.
