# Building and checking

How to build the two fonts and the template from a fresh checkout, and how to check that the fonts in `fonts/`
are what the sources build.

## The environment

The fonts of releases 1.001 and 1.002 were built and checked with:

| | Version |
|---|---|
| Python | 3.14 (3.14.7, on macOS, Apple silicon) |
| fonttools | 4.62.1 |
| ufoLib2 | 0.18.1 |
| ufo2ft | 3.7.1 |
| uharfbuzz | 0.53.6 |
| brotli | 1.2.0 |

`requirements.txt` pins these, and the packages they bring with them (attrs, booleanOperations, cffsubr,
fontMath, pyclipper, lxml, unicodedata2), to exact versions. With other versions the tools still work, but a
build may differ in its bytes, and `tools/qa.py` says so.

What each is for:

- **fonttools, ufoLib2, ufo2ft** read the sources and build the fonts.
- **uharfbuzz** shapes text for `tools/compare.py`, `tools/qa.py` and `tools/show.py`.
- **brotli** opens WOFF2 files: `tools/qa.py` checks the web fonts with it. A build does not need it.

`requirements-qa.txt` adds FontBakery 1.1.0 with its Google Fonts profile. Only the continuous checks use it.

## From a fresh checkout

    git clone https://github.com/worachetdee/OpenEkkamai.git
    cd OpenEkkamai
    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt

## Build

    mkdir -p build
    python tools/build.py sources/OpenEkkamai-Regular.ufo build/OpenEkkamai-Regular.ttf
    python tools/build.py sources/OpenEkkamaiLooped-Regular.ufo build/OpenEkkamaiLooped-Regular.ttf
    python tools/build.py template/OpenEkkamai-Template.ufo build/OpenEkkamai-Template.ttf

`tools/build.py` builds a source as it is: no overlap removal, no change of contour direction, no hinting.
The glyphs get the names a built font carries (`uni0E01`). The `mark` and `mkmk` features are written from the
anchors; `ccmp` and `calt` are the feature code in the source, which is `features/thai.fea`.

## Are the fonts in `fonts/` what the sources build?

Two checks. The first asks whether the two fonts hold the same; the second, whether they are the same bytes.

**The same content.** `tools/compare.py` compares a font in `fonts/` with the fresh build: every drawing point
for point, every composite, width and side bearing, the characters, the line measures, where each mark stands
on each glyph, and the shaping of about 160,000 strings and of the words in `tests/thai-regression.txt`.

    python tools/compare.py fonts/OpenEkkamai-Regular.ttf build/OpenEkkamai-Regular.ttf
    python tools/compare.py fonts/OpenEkkamaiLooped-Regular.ttf build/OpenEkkamaiLooped-Regular.ttf

Each run ends with `differences          0` and exit status 0 when nothing differs. Any difference is listed
and the exit status is 1.

**The same bytes.** A font file states when it was built, so two builds made at different moments differ in
those few bytes and in the checksum over them. Build at the moment the font in `fonts/` states and the file
comes out byte for byte the same. `SOURCE_DATE_EPOCH` sets that moment (in seconds since 1970; a font counts
from 1904, which is 2082844800 seconds earlier):

    for name in OpenEkkamai-Regular OpenEkkamaiLooped-Regular; do
      when=$(python -c "from fontTools.ttLib import TTFont; print(TTFont('fonts/$name.ttf')['head'].modified - 2082844800)")
      SOURCE_DATE_EPOCH=$when python tools/build.py sources/$name.ufo build/$name.ttf
      cmp fonts/$name.ttf build/$name.ttf && echo "$name: the same bytes"
    done

This holds with the pinned packages. `tools/qa.py` runs both checks by itself (its check `build`).

## Check

    python -m unittest discover -s tests -v      # the tools themselves: each test plants a fault and expects it found
    python tools/qa.py --json qa-report.json     # the fonts, the sources and the template

`tools/qa.py` runs checks that do not lean on the original fonts: the characters against
`structure/glyphs.csv`, empty glyphs, composites, outlines, Thai marks that touch, the line measures, the
two typing corrections, the licence and the names, the one feature code, the build, the template. `python tools/qa.py --help` lists them.
Every finding is a `fail`, a `warn` or an `info`; the exit status is 1 when there is a `fail`. Useful options:

    python tools/qa.py --only marks licence        # these checks only
    python tools/qa.py --all                       # print every finding, not the first 25 of each kind
    python tools/qa.py --expect-version 1.001      # the fonts have to state this version
    python tools/qa.py --zip OpenEkkamai-1.001.zip # also check a release archive

### Faults that are known

`tests/known-issues.json` lists the fails that are known and put off to a later version: for each, the check,
the font, a part of the message, why the fault stays for now and the version that is to mend it. `tools/qa.py`
reports such a finding as `known` and does not fail on it. An entry that matches nothing any more is reported
as a `warn`: take it off the list when its fault is mended. Nothing else may go on the list to make a run
pass; a new fail is a fault to mend.

### The regression strings and the snapshots

`tests/thai-regression.txt` holds the Thai strings the checks shape, one per line. Add a word there when a
shaping fault is found, so it is looked at from then on.

Two files record how the fonts set text today:

- `tests/shaping-expected.json`: for each regression string, the glyphs, advances and mark offsets.
- `tests/metrics-expected.json`: the advance of every glyph and every kerning pair.

`tools/qa.py` fails when a font no longer matches them. When the change is meant (a letter was respaced, a
mark was moved), write them again and read the difference before you keep it:

    python tools/qa.py --update-snapshots
    git diff tests/

### The release archive

The archive holds the two TTF files, the two WOFF2 files, `OFL.txt` and `README.txt`, and nothing else. A WOFF2
file is made from its TTF with fontTools (this needs brotli):

    python -m fontTools.ttLib.woff2 compress -o fonts/OpenEkkamai-Regular.woff2 fonts/OpenEkkamai-Regular.ttf
    python -m fontTools.ttLib.woff2 compress -o fonts/OpenEkkamaiLooped-Regular.woff2 fonts/OpenEkkamaiLooped-Regular.ttf

`python tools/qa.py --zip ARCHIVE.zip` checks that the archive holds exactly those files, that each font in it
is the file in `fonts/` byte for byte, that each WOFF2 holds the same font as its TTF, and that no `.DS_Store`
or `__MACOSX` came along. On a Mac, `zip -r -X` and deleting `.DS_Store` files first keep those out.

### FontBakery

    python -m pip install -r requirements-qa.txt
    fontbakery check-universal --ghmarkdown fontbakery-report.universal.OpenEkkamai-Regular.md fonts/OpenEkkamai-Regular.ttf
    fontbakery check-googlefonts --ghmarkdown fontbakery-report.googlefonts.OpenEkkamai-Regular.md fonts/OpenEkkamai-Regular.ttf

Check each font alone: the two are two families, and FontBakery takes files given together as one family.
`--skip-network` leaves out the checks that ask the internet. The reports are not kept in the repository
(`.gitignore` names `fontbakery-report.*`).

[FontBakery: what it finds](fontbakery.md) lists every finding of version 1.001 and says which is a fault of
the fonts, which is a rule for fonts on Google Fonts, and which is meant.

## The continuous checks

`.github/workflows/qa.yml` runs all of the above on every push and pull request: the tests, the builds,
`tools/compare.py` on both fonts, `tools/qa.py`, and FontBakery. The reports and the fresh builds are kept
with the run as `qa-reports`. FontBakery's findings do not fail the run yet: `docs/fontbakery.md` lists them,
and two faults among them are to be mended first (version 1.030).

## After a change to a source

    python tools/build.py sources/OpenEkkamai-Regular.ufo fonts/OpenEkkamai-Regular.ttf
    python -m fontTools.ttLib.woff2 compress -o fonts/OpenEkkamai-Regular.woff2 fonts/OpenEkkamai-Regular.ttf
    python tools/qa.py
    python tools/demo_data.py

`features/thai.fea` is the one feature code. Each source carries a copy as its `features.fea`, and
`tools/qa.py` fails when a copy is not the same byte for byte. After a change to `features/thai.fea`, copy it
into every source and the template:

    for ufo in sources/*.ufo template/*.ufo; do cp features/thai.fea "$ufo/features.fea"; done

## A source from a font

`tools/clean_source.py` makes a source from a built font. It reads the original (glyphs under the names of
the `source_name` column) and also a released font (glyphs under production names such as `uni0E01`):

    python tools/clean_source.py fonts/OpenEkkamai-Regular.ttf build/OpenEkkamai-Regular.ufo

It never writes over a source that is already there. To replace one, say so:

    python tools/clean_source.py fonts/OpenEkkamai-Regular.ttf build/OpenEkkamai-Regular.ufo --overwrite

The new source is then written in full beside the old one and only put in its place when it is complete.
