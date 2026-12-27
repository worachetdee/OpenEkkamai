# Glyphs

Glyphs runs on macOS and is paid. It opens the UFO and saves into it directly, but it brings habits of its own
(its glyph names, automatic alignment of parts, generated features) that have to be switched off for a source
it did not make.

**How far this page is checked.** It is written from the Glyphs 3 handbook and Glyphs' own tutorials and has
not yet been tried in the app. The handbook online now describes Glyphs 4, where "Preferences" is called
"Settings"; the passages used here read the same in both. If you try the steps, please correct what is wrong.

Read [Working in a font editor](README.md) first: it says which files of the UFO are yours and which are not.

## Before you open: two settings

In `Glyphs > Preferences… > User Settings`, switch on both:

- **Keep Glyph Names from Imported Files.** Without it Glyphs may rename glyphs to its own naming scheme, and
  the feature code, which calls the glyphs by name, would no longer fit.
- **Disable Automatic Alignment for Imported Files.** Without it Glyphs may move the parts of accented letters
  to where its own rules put them.

Both apply to every file that is not a Glyphs file, a UFO among them. They can also be set for one file in
`File > Font Info… > Other`.

## Open

Open the `.ufo` as you open any file. Glyphs stays "in UFO mode": the file you work on is the UFO.

## Draw and set the width

The Info box of the Edit View (`View > Show Info`) shows the glyph's width below its picture. Type the number
there.

## Anchors

- Show them: `View > Show Anchors`. The name is shown only for an anchor you select.
- Move one by numbers: select it and use the coordinates in the Info box.
- Add one: right-click in the Edit View, `Add Anchor`. It is called "new anchor": rename it at once.

In the template every slot already has the anchors it needs. You only move them. Two commands are to be left
alone here, because they work from Glyphs' own list of anchors and this source has two of its own (`tone` and
`_tone`):

- `Glyph > Set Anchors` adds Glyphs' default anchors.
- `Glyph > Reset Anchors` deletes every anchor of the glyph and starts over.

## Feature code

The code is in `File > Font Info… > Features`. Leave the six rules as they are, and:

- Do not press `Update` there. It makes and renews generated classes and features, and Glyphs can generate a
  `ccmp` of its own.
- Keep `Generate Feature Automatically` off for the rules. Code marked as manual is not touched by `Update`.
- Do not run `Glyph > Update Glyph Info`. It renames glyphs, and the handbook itself says this can break
  feature code written by hand.

You will not see `kern`, `mark` or `mkmk` in that list. Glyphs keeps them out of sight and makes them when it
exports a font. Here the build makes them.

## Save

`File > Save` (Cmd-S) saves directly into the UFO. Glyphs warns when the file holds something a UFO cannot
store, a second master for example.

## Build with the tools here

Glyphs can export a font itself (`File > Export…`). Use `tools/build.py` instead: it is the build the checks
compare against.

## What to look at after the first save

The handbook does not say what a save does to the three lists this source keeps in `lib.plist` (glyph order,
names for the built font, letter or mark), nor whether `features.fea` comes back letter for letter. So after
the first save:

    git status --short MyFont-Regular.ufo
    git diff MyFont-Regular.ufo/lib.plist MyFont-Regular.ufo/features.fea MyFont-Regular.ufo/fontinfo.plist

If a list is gone or the feature code changed, put the files back as [Working in a font editor](README.md)
shows, and do so after every save.

## Not through a `.glyphs` file

Open the UFO itself. Turning it into a `.glyphs` file and back with the converter `ufo2glyphs` / `glyphs2ufo`
was tried here (glyphsLib 6.13.0), and it does not give the source back: the drawings, widths and kerning
came through, but 55 accented letters gained anchors they did not have, the letter-or-mark list was gone, and
the feature code and six font-info values were changed.
