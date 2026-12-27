# RoboFont 4

RoboFont runs on macOS and is paid, with a trial. UFO is its own format: it opens the UFO and saves into it,
with no import and no export between.

**How far this page is checked.** It is written from RoboFont's documentation and has not yet been tried in
the app. If you try the steps, please correct what is wrong.

Read [Working in a font editor](README.md) first: it says which files of the UFO are yours and which are not.

## Open

`File > Open…`, and choose the `.ufo`.

RoboFont's documentation describes no renaming on opening, and the glyphs stand in the order the UFO gives.
The grey cells it may show in the Font Overview are not glyphs of the font.

If git or another program changes the UFO while it is open, RoboFont shows an "Update found" window and asks
whether to take the change.

## Draw and set the width

Open the Inspector (`Window > Inspector`). Under `Glyph`, the field `Width` holds the advance width. The Space
Center sets widths too.

## Anchors

- Show them: in the Glyph Editor, the display menu at the bottom left has the entry `Anchors`.
- Move one by numbers: double-click the anchor with the Editing Tool and change its position, or use the
  `Anchors` section of the Inspector, where a double-click on a value edits it.
- Add one: right-click with the Editing Tool, `Add Anchor`, and give the name.

In the template every slot already has the anchors it needs. You only move them.

## Feature code

The `Features` button in the Font Overview's toolbar opens the feature code. Leave the six rules as they are,
and do not write a `kern` feature there: one written in the file takes the place of your kerning pairs.

## Save

`File > Save`.

Two things change the order of the glyphs in the source, and with it the order in the built font: `Font > Sort`
confirmed with OK, and dragging glyph cells to another place in the Font Overview. Sorting the list view only
does not.

## Build with the tools here

RoboFont can make a font itself (`File > Generate Font`). Use `tools/build.py` instead: it is the build that
writes the positioning of the Thai marks from the anchors, and the one the checks compare against.

## What to look at after the first save

RoboFont's documentation names the glyph order and the names for the built font (`Font Info > RoboFont >
Production names`) among the lists it keeps. It does not mention the third list this source has, letter or
mark (`public.openTypeCategories`). So after the first save:

    git status --short MyFont-Regular.ufo
    git diff MyFont-Regular.ufo/lib.plist

Keys that begin with `com.typemytype.robofont.` are RoboFont's own notes and do no harm. If a list is gone,
put `lib.plist` back as [Working in a font editor](README.md) shows.
