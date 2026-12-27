# FontLab 8

FontLab 8 runs on macOS and Windows and is paid, with a trial. It reads the UFO and writes it back, but the UFO
is not its own format: opening is an import, and writing back is an export.

**How far this page is checked.** It is written from FontLab's own pages and has not yet been tried in the
app. FontLab 8 has no finished manual: its site points to "New in FontLab 8", to the release notes and to the
FontLab 7 manual, and the menu names below come from those. A name may differ a little in your version. If
you try the steps, please correct what is wrong.

Read [Working in a font editor](README.md) first: it says which files of the UFO are yours and which are not.

## Open

`File > Open Fonts`, and choose the `.ufo`. On Windows the UFO is a plain folder: choose any `.plist` file
inside it, or use `File > Open > Font Folder`.

FontLab keeps the source names of a UFO (`koKai-thai`, `maiTho-thai.narrow`) whatever its setting for glyph
names says, and it shows the glyphs in the order the UFO gives.

## Draw and set the width

Set a glyph's width in the Glyph panel (`Window > Panels > Glyph`, under "Width & Metrics"), or in the glyph
widget of the Glyph window, where the bottom row holds the advance width.

## Anchors

- Show them: `View > Anchors & Elements > Anchors & Pins`.
- Move one by numbers: `Window > Panels > Anchors & Pins`, select the anchor in the list, and edit its X and Y.
- Add one: `Glyph > Add Anchor`. FontLab names new anchors itself (`top`, `bottom`, `left`, `right`, in that
  order), so check the name each time. A mark's anchors begin with an underscore (`_top`, `_tone`), as in the
  UFO.

In the template every slot already has the anchors it needs. You only move them.

## Feature code

The rules are in the Features panel (`Window > Panels > Features`). Leave them as they are, and do not run
these three commands from the panel's menu:

- `Create [kern] Feature`
- `Create [mark] and [mkmk] Feature`
- `Add Auto Features`

Each writes generated code into the panel, and a UFO export writes the panel into `features.fea`. Here the
build makes `kern`, `mark` and `mkmk` itself.

## Save back to the UFO

`File > Save Font` does not write the UFO: it saves FontLab's own `.vfc` file. To write the UFO:

1. `File > Export Font As…`
2. Choose the profile `UFO Package`, with the content `Current layer`.
3. Choose where it goes. FontLab makes the file name itself, so the exported UFO can land beside yours under
   another name. Look at the name, and put the export in the place of your UFO.

The built-in profile cannot be changed, only copied (`File > Export Profiles`, the `+` button). FontLab's pages
do not say how the built-in `UFO Package` profile sets every option, so look at it once. For this source the
export should use the current glyph names, and should not sort the glyphs, add glyphs, remove overlaps,
correct the contour direction or convert the curves.

## What to look at after the export

FontLab says of itself that a UFO does not hold everything a `.vfc` does, and that it turns some of the UFO's
`lib.plist` into its own data. Its pages do not say whether the three lists this source keeps there (glyph
order, names for the built font, letter or mark) come back unchanged, nor whether `features.fea` comes back
letter for letter. So after the first export:

    git status --short MyFont-Regular.ufo
    git diff MyFont-Regular.ufo/lib.plist MyFont-Regular.ufo/features.fea

Keys that begin with `com.fontlab.` are FontLab's own notes and do no harm. If one of the three lists is gone
or the feature code changed, put the two files back as [Working in a font editor](README.md) shows, and do so
after every export.

## The `.vfc` and the `.vfj`

You can keep a `.vfc` (or a `.vfj`, the same as readable text) as your working file and export the UFO before
every build. The tools here read only the UFO.
