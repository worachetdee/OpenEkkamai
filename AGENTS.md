# Brief for AI agents

This file is for an AI agent (Claude Code, Codex, Cursor or another) asked to work in this repository, or on a
font someone started from its template. It says what is here, which rules always hold, how to check a change,
and what was learned while the two fonts were made. If you are a person, start at
[Working with an AI agent](docs/working-with-an-agent.md).

For the craft itself (how Thai and Latin letters, marks, weights and checks behave, and what went wrong while
learning it) there is a skill: `.claude/skills/thai-latin-type-design/`. Claude Code loads it by itself. Any
other agent can read its `SKILL.md` and the reference pages it names.

## What is here

A template for a Thai + Latin typeface, and two open fonts made with it.

| Path | What it is |
|---|---|
| `template/OpenEkkamai-Template.ufo` | The empty source: 317 slots, named, ordered, with anchors, and the shaping rules |
| `sources/*.ufo` | The sources of the two fonts. The drawings follow Ekkamai Vibe |
| `fonts/` | The two fonts as built from the sources, TTF and WOFF2. Never edited by hand |
| `structure/glyphs.csv` | The arrangement: every glyph, its group, its name in the source and in the built font |
| `features/thai.fea` | The one feature code: six shaping rules and two typing corrections. Every UFO carries a copy |
| `tools/` | `build.py`, `show.py`, `compare.py`, `qa.py`, `clean_source.py`, `arrange.py`, `demo_data.py` |
| `tests/` | The Thai regression strings, two snapshots, the tests of the tools, the list of known faults |
| `docs/` | The design process, the first letters, Thai shaping, building and checking, the font editors |
| `.claude/skills/thai-latin-type-design/` | A skill for agents: what was learned about Thai + Latin type design, by topic |

You will be asked for one of two kinds of work. Know which before you start.

- **Someone's own font**, drawn in a copy of the template (`MyFont-Regular.ufo`). It is theirs: draw, space
  and name it as they ask. [Your first five letters](docs/first-letters.md) is the walk to follow.
- **This repository itself**: the tools, the checks, the documents, the template's structure, the two fonts.
  The outlines of the two fonts are not redrawn here; a fault in one is reported, not silently corrected.

## Set up, build, look, check

    python3 -m pip install -r requirements.txt
    python3 tools/build.py SOURCE.ufo OUT.ttf              # a font from a source
    python3 tools/show.py OUT.ttf "กาน้ำ" out.svg           # a word as the font sets it: the glyph names, and a picture
    python3 tools/compare.py BEFORE.ttf AFTER.ttf          # do the two fonts hold and set the same?
    python3 tools/qa.py                                    # the two fonts, their sources and the template
    python3 -m unittest discover -s tests                  # the tools themselves

[Building and checking](docs/building.md) explains each, the pinned versions and the byte-for-byte build.

## Rules that always hold

1. **The UFO is the source.** A font in `fonts/` is only ever the output of `tools/build.py`. `tools/qa.py`
   fails when a font is not what its source builds.
2. **One feature code.** Change `features/thai.fea`, then copy it into every UFO as `features.fea`. Never
   write `mark`, `mkmk` or `kern` into it: the build writes them from the anchors and from `kerning.plist`,
   and a `kern` feature in the file makes the build drop the kerning pairs.
3. **A drawing is the designer's.** Do not move a point of a drawn glyph unless you were asked to. When a
   drawing looks wrong, show it and say why. When you are asked to change one, show the glyph before and
   after, large and at text size, and wait for a yes before you carry the change to related glyphs.
4. **Do what was named.** Take the request literally, fix the glyph or the word that was named, and show
   that. Look at the rest, mention only the real faults you find there, and change none of it unasked.
5. **A check is never weakened to pass.** A new fail is a fault to mend. `tests/known-issues.json` is only for
   a fault that is understood and put off, with its reason and the version that is to mend it.
6. **Nothing is deleted or written over unasked.** Work in a branch or a copy. `tools/clean_source.py` refuses
   to replace a source that is there; leave it so.
7. **Publishing is the maintainer's decision.** Do not push to `main`, tag, release or change the hosted demo
   without their explicit word. Open a pull request and let the checks run.
8. **Every part keeps its licence.** Fonts and sources are under the SIL Open Font License with the Reserved
   Font Name "OpenEkkamai": a font made from them needs another name and stays under the OFL. The template,
   the feature code and the tools are MIT. Never bring another typeface's outlines, a commercial font file or
   someone's private source into this repository, and leave the copyright, designer and licence records
   (`sources/identity.json`) as they are.

## How to check a change

Use every step that applies, in this order.

1. **The named case first.** Render the word or glyph that was named, before and after:
   `python3 tools/show.py FONT.ttf "ผู้ใหญ่" out.svg`. Read the list of glyphs it prints, then look at the
   picture. A number that passes is not a picture that looks right.
2. **Only what you meant changed.** `tools/compare.py` between the font before and after lists every glyph,
   width, mark position and shaped string that differs. Read the list: nothing unexpected may be in it. A
   change that should not alter the font ends with `differences          0`.
3. **Everything is still correct.** `python3 tools/qa.py`, then the tests.
4. **A meant change is recorded.** When shaping, a width or a kerning pair changed on purpose, run
   `python3 tools/qa.py --update-snapshots` and read `git diff tests/` before you keep it.
5. **Look at it.** At text size and at display size, in both fonts, and with two lines one above the other
   (กุ้ง above ซึ่ง): Thai faults are often between lines.
6. **The demo follows the fonts.** After a font changed: `python3 tools/demo_data.py`.
7. **Say what you did and did not do.** Report what changed, what you checked and how, what you could not
   check, and what is left for the designer to decide. Do not call something tested that you only read about.

## What was learned

Each line is a fault that was found in these fonts or tools, and what it taught.

**About checking**

- **A copy that matches its original also matches its faults.** The first check compared each font with the
  font it was read from and passed, while ÿ showed an epsilon. Check a font on its own evidence as well
  (`tools/qa.py`), not only against a reference (`tools/compare.py`).
- **A fault lives in more than one place.** The fonts were corrected to allow embedding and the template was
  not. When you mend a fault, look for it in both sources, the template, the built fonts and the documents.
- **A source that does not state its embedding restricts it.** Without `openTypeOS2Type` in `fontinfo.plist`
  the build writes "preview and print only". It has to be an empty list.
- **Prove that a check can fail.** Each test in `tests/test_tools.py` plants a fault and expects it found. A
  new check gets such a test.
- **Count once.** 98,250 Thai test strings were 80,250 different ones. State numbers you measured, and measure
  them again after a change.

**About Thai**

- **Measure ink, not boxes.** A Thai mark has no width and is drawn left of its origin, so advance widths and
  bounding boxes say little. Two glyphs collide when their outlines do, after shaping.
- **A mark can run into the letter after it.** ใ ไ โ are written before their consonant and stand taller than
  it, so a wide mark on the letter before reaches them (ผู้ใหญ่). Test a mark against both neighbours. This is
  the sixth rule.
- **Test with stacks, and with lines.** The regression strings are in `tests/thai-regression.txt`; add a word
  there when a shaping fault is found. The deepest lower vowel on one line and the highest stack on the next
  decide the line measures.
- **The names are part of the rules.** A glyph is `koKai-thai` in the source and `uni0E01` in the built font,
  and the feature code calls glyphs by their source names. A rename has to reach `structure/glyphs.csv`, the
  three lists in each UFO's `lib.plist`, the feature code and all three UFOs.
- **A rule that reads words needs a dictionary, and a test that can see it.** นะค่ะ is a typing fault after
  the particle นะ and right after ชนะ, ยานพาหนะ and แจ้งวัฒนะ. The first list of words to leave alone was
  written from memory and held 12; the word lists held 308, and 210 of them would have lost their ่. So the
  endings in the rule were found from word lists and from real text, and `tools/qa.py` (check `typing`)
  holds the words and the phrases. Add a word to `tests/na-kha-keep.txt` before you add its ending to the
  rule. And no made-up sequence holds those five characters: `tools/compare.py` did not notice the rule
  removed until it shaped the words of `tests/thai-regression.txt` too.
- **A rule that changes what was typed goes in `calt`, never in `ccmp`.** `ccmp` has no switch, and such a
  rule has known misses. The two typing corrections are the feature `calt`; the six shaping rules stay in
  `ccmp` and must not lean on it. `tools/qa.py` (check `typing`) switches `calt` off and expects every
  correction gone and every other test word unchanged.
- **A font cut down to some characters must keep U+0E4D.** Shapers take ำ apart into ํ and า before the font's
  own rules run. A subset that holds ำ and not ํ shows a box.

**About Latin and spacing**

- **An accented letter is as wide as its letter**, and its accent stands over the letter's body. In a slab
  letter the serifs make the bounding box lopsided, so the middle of the box is the wrong place.
- **An accented letter kerns as its letter does.** And a kerning pair may never push the ink of two letters
  into each other: check the pairs with ink, as with marks.

**About the tools**

- **`ufoLib2` saves the feature code it holds in memory.** Copying `features.fea` into a UFO that a script
  then saves is undone by the save. Set `font.features.text`, then save.
- **Font editors write some files their own way.** `lib.plist` and `features.fea` can come back changed. See
  [Working in a font editor](docs/editors/README.md).
- **Builds repeat.** With the pinned packages and `SOURCE_DATE_EPOCH`, a source builds to the same bytes. If
  a build differs, find out why before you replace a font.

**About drawing**

- **Recognition before resemblance.** First check that each letter keeps what tells it apart from its
  neighbours (the loop, the notch, the tail, the opening). Likeness to a reference comes second.
- **Same element, same drawing.** Before you show glyph work, measure every repeated part across the set
  (stroke width, hooks, feet, stroke ends). One uneven value you can measure is yours to mend first.
- **Take the numbers from the font.** A height, a gap or an offset is read from what the sources already do
  across the set, not invented. [The design process](docs/design-process.md) gives the measures and why.
- **The build draws what the source says.** No overlap is removed and no contour direction is corrected. The
  two sources are in quadratic curves.

## Tasks

**Start a font from the template.** Follow [Your first five letters](docs/first-letters.md): copy the
template, set the names in `fontinfo.plist`, draw, set widths and anchors, build, show.

**Add a glyph.** There is no tool for this yet. Add its row to `structure/glyphs.csv`; add the slot, under the
same name and at the same place, to the template and both sources; add it to the three lists in each
`lib.plist` (glyph order, built name, letter or mark); give it the anchors of its kind
([the arrangement](structure/README.md)). Then run `tools/qa.py`: its `coverage`, `template` and `metrics`
checks say what is still missing. Update the snapshots, and every count of glyphs in the documents.

**Change or add a shaping rule.** Edit `features/thai.fea` and copy it into the three UFOs. Add words that need
the rule to `tests/thai-regression.txt`. Build all three, update the snapshots and read the difference: only
the strings the rule is for may change. Then bring [Thai shaping](docs/thai-shaping.md) and the demo's cards
(`RULES` in `tools/demo_data.py`) in line.

**Prepare a release.** Only when asked. Version in both sources and `sources/identity.json`, the entry in
`CHANGELOG.md`, `python3 tools/qa.py --expect-version X.XXX --zip ARCHIVE.zip`, then a pull request. The tag
and the release wait for the maintainer.

## What needs a person

Whether a shape is right. The name, the licence and the price of a font. What is published and when. Thai
wording, which a Thai reader has to read. When one of these comes up, say what you found, give your
recommendation, and ask.
