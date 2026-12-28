# Working in a font editor

The template and the two sources are UFO: a folder that font editors open as one font. You draw in the
editor, save back to the same UFO, and build the font with `tools/build.py`. This page says what every editor
has to leave alone; the four guides say how each one is driven.

| Editor | Runs on | Guide | How it was checked |
|---|---|---|---|
| FontLab 8 | macOS, Windows | [fontlab.md](fontlab.md) | Written from FontLab's manual. Not yet tried in the app |
| Glyphs | macOS | [glyphs.md](glyphs.md) | Written from the Glyphs 3 handbook. Not yet tried in the app |
| FontForge | macOS, Windows, Linux, free | [fontforge.md](fontforge.md) | Tried: all three sources were opened and written back with FontForge 20251009, run by script |
| RoboFont 4 | macOS | [robofont.md](robofont.md) | Written from RoboFont's documentation. Not yet tried in the app |

If you use one of them and a step is wrong or missing, an issue or a pull request is welcome.

## What is in the UFO, and who changes it

| In the UFO | What it holds | Who changes it |
|---|---|---|
| `glyphs/` | One file a glyph: the drawing, the width, the anchors | The editor |
| `kerning.plist` | The kerning pairs | The editor |
| `fontinfo.plist` | Names, copyright, licence, the line measures, the embedding setting | You, once, by hand or in the editor's font info |
| `lib.plist` | The order of the glyphs, their names in the built font, and which glyph is a letter and which a mark | Nobody, unless you add or remove a glyph |
| `features.fea` | The six shaping rules and the two typing corrections. A copy of `features/thai.fea` | Nobody. Change `features/thai.fea` and copy it |

Two of those files are easy for an editor to spoil without telling you:

- **`lib.plist`.** It holds the order of the glyphs, their names in the built font
  (`public.postscriptNames`: the source's `koKai-thai` is `uni0E01` in the font) and which glyph is a letter and
  which a mark (`public.openTypeCategories`). When an editor drops these lists the build still runs, because it
  can work most of it out from the code points. But it is no longer the same font: the glyphs stand in another
  order and many carry other names (`space` becomes `uni0020`, `c` becomes `uni0063`), so `tools/compare.py`
  reports thousands of differences against the font you had.
- **`features.fea`.** It holds only substitution rules: the six for shaping and the two typing corrections. The positioning of marks (`mark`, `mkmk`) and
  the kerning (`kern`) are not in it: the build writes them from the anchors and from `kerning.plist`. An editor
  that writes its own `kern` code into `features.fea` switches that off: the build then takes the code in the
  file and drops the pairs in `kerning.plist`, with one line of warning.

## After every save

Keep your font's UFO in git, and look at what the editor changed before you build:

    git status --short MyFont-Regular.ufo

Files under `glyphs/` and `kerning.plist` are your work. If `lib.plist` or `features.fea` is in the list and
you did not add or remove a glyph, put them back:

    git checkout -- MyFont-Regular.ufo/lib.plist MyFont-Regular.ufo/features.fea

If `fontinfo.plist` is in the list, read the difference (`git diff MyFont-Regular.ufo/fontinfo.plist`) and keep
only what you meant to change. Then build and look:

    python3 tools/build.py MyFont-Regular.ufo MyFont-Regular.ttf
    python3 tools/show.py MyFont-Regular.ttf "กาน้ำ ปี่ ฎุ ได้ใจ" check.svg

The first line that `show.py` prints is the list of glyphs the font chose. `uni0E4D.am` after the น, and
`uni0E35.narrow`, `uni0E38.low` and `uni0E49.back` further on, mean the six rules are in place. A `space`
between the words means the names are in place; `uni0020` there means `lib.plist` was lost.

## A native file beside the UFO

Each editor has a file format of its own (`.vfc` and `.vfj`, `.glyphs`, `.sfd`). Working in one is fine, but
the UFO stays the source here: the tools, the checks and the comparison read nothing else. If you keep a native
file, write the UFO from it before every build and run the check above.
