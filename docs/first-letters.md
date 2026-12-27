# Your first five letters

A walk from the empty template to a font that sets one Thai word: กาน้ำ, a kettle. Five drawings are enough,
and the word needs the first shaping rule, so you see the structure work before you have drawn much.

## 1. Make the template yours

Press "Use this template" on GitHub, or clone the repository. Then copy the empty source and install what the
tools need:

    cp -R template/OpenEkkamai-Template.ufo MyFont-Regular.ufo
    pip install -r requirements.txt

In the copy's font info, put your font's name in place of "My Font", and your name and the year in the
copyright line.

## 2. Open it in a font editor

A UFO is a folder that font editors open as one font: FontForge, Glyphs, RoboFont and FontLab all read it.
You will find 317 glyphs, each empty, each already named and in its place.

[Working in a font editor](editors/README.md) has a page for each of the four: how to open the UFO, where the
anchors are, how to save back, and which files the editor has to leave alone.

## 3. Draw five glyphs

| Glyph | Character | What it is |
|---|---|---|
| `koKai-thai` | ก | A consonant |
| `noNu-thai` | น | A consonant |
| `saraAa-thai` | า | A vowel that follows its consonant |
| `maiTho-thai` | ้ | A tone mark. It has no width |
| `nikhahit-thai.am` | the ring of ำ | A helper: no key types it |

You do not draw ำ itself. The first shaping rule takes it apart into the ring and า, so a tone mark typed
before it can stand on the ring.

Before the first stroke, decide your measures: how tall the Thai body is against the Latin x-height, and how
thick a stroke is. [The design process](design-process.md), section 1, shows how Ekkamai Vibe chose its own.

## 4. Set the widths and the anchors

- **The three letters.** Give each its width; an empty slot starts at 600. Then move its `top` and `bottom`
  anchors to the letter's right edge on the baseline: x is the width, y is 0.
- **The tone mark.** Leave its width at 0 and draw it to the left of its origin, where it should stand over
  the letter before it. Its `_top` and `_tone` anchors stay at the origin.
- **The ring.** The same: no width, drawn to the left of its origin. Its `tone` anchor says how high a tone
  mark stands when it sits on the ring: put it one step above the place a tone mark has over a bare letter.

[The arrangement](../structure/README.md) explains every anchor.

## 5. Build it and look

    python3 tools/build.py MyFont-Regular.ufo MyFont-Regular.ttf
    python3 tools/show.py MyFont-Regular.ttf "กาน้ำ" kanam.svg

The second line prints the glyphs the font chose and writes the word as a picture:

    uni0E01 uni0E32 uni0E19 uni0E4D.am uni0E49 uni0E32

Five characters were typed and six glyphs came out. ำ became the ring and า, and the tone mark, typed before
the ำ, moved onto the ring. You did not write that rule: it came with the template.

![กาน้ำ set by a font with five glyphs drawn](images/first-letters.svg)

This picture was made by these steps, with the five drawings taken from `sources/OpenEkkamai-Regular.ufo`.

## 6. Go on

- Unsure how a letter or a mark is made? Open the same glyph in `sources/`, loopless or looped.
- [Thai shaping](thai-shaping.md) shows all six rules on real words.
- When two builds of your font should set text the same, `tools/compare.py` checks it.
