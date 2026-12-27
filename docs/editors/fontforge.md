# FontForge

FontForge is free and runs on macOS, Windows and Linux. It opens the UFO and writes it back, but it writes
three of the UFO's files in its own way, so they have to be put back after every save.

**How far this page is checked.** FontForge's documentation says almost nothing about UFO, so this page rests
on a trial with FontForge 20251009: the template and both sources were opened and written back, a slot was
drawn in, its width set and its anchors moved, and the result was compared with the original. The trial ran
FontForge by script, without its windows, so the menu names are from the documentation and the results are
from the trial.

Read [Working in a font editor](README.md) first: it says which files of the UFO are yours and which are not.

## Open

`File > Open`, and choose the `.ufo` folder itself: select it and press OK, do not go into it. If the file
list does not show it, type its name.

The 317 slots appear under their source names (`koKai-thai`, `maiTho-thai.narrow`). The anchors come with them.

## Draw and set the width

Double-click a slot to open it. Draw in the outline window. Set the width with `Metrics > Set Width…`, which
takes a number.

The two sources are drawn in quadratic curves (TrueType), and FontForge keeps them so. In a new font you may
draw in cubic curves; the build converts them.

## Anchors

- Show them: `View > Show > Anchors`, in the outline window.
- Move one by numbers: select it and use `Element > Get Info`.
- Add one: `Point > Add Anchor Point…`.

In the template every slot already has the anchors it needs. You only move them.

FontForge shows a mark's `_top` as the anchor `top` of the kind "mark", and a letter's `top` as `top` of the
kind "base". It writes them back to the UFO under the names they had.

## Feature code

Do not edit the rules in FontForge. It reads `features.fea` into lookups (`Element > Font Info > Lookups`) and
writes them back in its own form: the comments are gone, a `kern` feature and a `GDEF` table are added. The
build would then take the kerning from the file and not from your pairs. Put the file back after every save
(below).

## Save back to the UFO

`File > Generate Fonts…`, and in the list of formats choose the entry for UFO 3 ("Unified Font Object 3";
there is a separate one for UFO 2). Give it the name of your UFO.

`File > Save` and `File > Save As…` write FontForge's own `.sfd` file, even when you give a name that ends in
`.ufo`. An `.sfd` beside the UFO is fine as a working file, but the build does not read it.

## Put three files back

What FontForge wrote, as found in the trial:

| File | What FontForge did |
|---|---|
| `glyphs/` | Kept: every drawing, width, anchor and part, point for point. One exception below |
| `kerning.plist` | Kept: every pair |
| `lib.plist` | Emptied: the glyph order, the names for the built font and the letter-or-mark list are gone |
| `features.fea` | Written again in its own form, with `kern` and `GDEF` added |
| `fontinfo.plist` | Thirteen keys added, among them an underline of 0 and today's date as the font's creation date |

So after every `Generate Fonts`:

    git checkout -- MyFont-Regular.ufo/lib.plist MyFont-Regular.ufo/features.fea MyFont-Regular.ufo/fontinfo.plist

With the three files put back, the loopless source came through unchanged: the font built from it is byte for
byte the released one.

**The exception.** Where a curve's control point lies on the point it ends at, FontForge writes the curve
again as a straight piece, and the new point may land on a half unit. The looped source has such doubled
points in 15 glyphs, so those 15 drawings come back with a point or two changed. Their shapes are the same:
the area of each is equal to the hundredth of a unit. In your own font this is harmless.

## Then

    python3 tools/build.py MyFont-Regular.ufo MyFont-Regular.ttf
    python3 tools/show.py MyFont-Regular.ttf "กาน้ำ" kanam.svg
