---
name: thai-latin-type-design
description: Design, refine, check and build typefaces that hold Thai and Latin together. Covers letter proportions and heights, loopless and looped Thai letters, Thai marks, anchors and shaping rules, Latin accents, spacing and kerning, weights and widths, and how to verify a font by measuring and rendering it. Use this whenever the work touches a Thai font or Thai text in a font, a Thai + Latin family, or the review of one, such as glyph outlines, UFO or other font sources, OpenType feature code, a tone mark or vowel that collides or sits wrong, sara am, clipped lines, a word that "sets wrongly", a weight that looks uneven, or a release check. Use it even when the request only names a glyph ("fix this ก", "the ้ is off", "ทำฟอนต์ไทย") and does not say "typography".
---

# Thai + Latin type design

What was learned making a Thai + Latin family with an AI agent beside the designer, packaged so the next
agent does not have to learn it again. It was learned on Ekkamai Vibe, a monoline loopless Thai with a sans
Latin, and on its looped companion. The numbers given are that family's, as examples. The method carries over.

## Your part and the designer's

A typeface is judged by eye, and the eye that counts is the designer's. You are good at what the eye is slow
at: measuring every glyph the same way, finding all the relatives of a fault, keeping structure consistent,
running the same check after every change. You are poor at knowing whether a letter looks right. So measure,
render, propose and check, and leave the verdict on a shape to the person.

Three habits follow, and most of the mistakes recorded in the references came from breaking one of them:

- **Take the request literally and fix what was named.** "The ๒ at Bold touches" is about ๒, at Bold. Render
  exactly that first. Look at the rest of the set too, but keep it out of the way: mention only real faults
  you find there, briefly and apart from the answer, and change none of it unasked. An unasked change is one
  more thing the designer has to find and judge.
- **Never change a drawing silently.** A drawn outline is a decision someone made. Keep the original, mark
  what is a draft, and say what you touched.
- **Show a sample before a rule.** A repair that looks right as a number can look wrong as a shape. Show it on
  the named glyph, before and after, large and at text size, and wait for a yes before you apply it to the
  glyph's relatives or rebuild a family on it.

## The order of work

1. **Find what the font already does.** Before you propose a height, a stroke or a gap, measure it across the
   set: the zones, the stroke width of stems and bars, where the marks stand. A font has its own lines, and a
   value taken from the font fits it; a value you bring from outside rarely does. Before you act on a stroke
   width, a gap or a collision you measured, read `references/measuring.md`: several ways of measuring
   misled.
2. **Read the reference for the task.**

   | The task is about | Read |
   |---|---|
   | The shape or proportion of Thai letters, loopless or looped | `references/thai-letters.md` |
   | Marks, tone marks, sara am, anchors, shaping rules, a word that sets wrongly, clipped lines | `references/thai-marks-and-shaping.md` |
   | Latin letters, figures, accents, spacing and kerning beside Thai | `references/latin-beside-thai.md` |
   | Another weight, width or slant | `references/weight-and-width.md` |
   | How to measure a stroke, a gap, a collision | `references/measuring.md` |
   | Checking a change, a build or a release | `references/checking.md` |
   | How to work beside the designer: what to show, what to ask, what never to do unasked | `references/working-with-the-designer.md` |

3. **Asked only to find the cause, change nothing.** Try things in a copy outside the designer's files, and
   remove the copy when you are done. Say in the report that nothing of theirs was touched.
4. **Trace before you fix.** Find where the fault enters: the drawing, a derived step, a shaping rule, an
   anchor, the line measures, or the program that shows the font. A repair made at the wrong step holds for
   one glyph and comes back in the next.
5. **Fix the kind of fault, on the named glyph first.** A fault named on one letter usually has relatives
   (eleven Thai letters share the arch of ก). Find them, show the repair on the named one, then carry it over.
6. **Check with every step of the ladder** in `references/checking.md`: the named case, the numbers, large
   renders, shaping, a comparison with the build before, and the font in real use.
7. **Report plainly.** What changed, what you checked and how, what you could not check, and what is the
   designer's to decide. Say "measured" only for what you measured and "looked at" only for what you rendered
   and saw.

## The measures a Thai + Latin font hangs on

Decide these before drawing, and measure them before judging. Ekkamai Vibe's, on 1000 units to the em:

| Measure | Value | Read from |
|---|---|---|
| x-height | 520 | x |
| Capital height and Latin ascender | 710 | H d |
| Latin descender | −190 | p |
| Thai body | 600 | ก า |
| Thai heads above the body | 655 | ช ส |
| Thai tall strokes | 783 | ป ฝ ฟ |
| Thai descenders | −180 | ญ ฎ ๆ |
| Where upper marks begin | 710 | ิ ่ |
| Line: ascent and descent | 1120 and −467 | The tallest stack and the deepest lower vowel |

The Thai body sits between the x-height and the capitals: here 1.15 of the x-height and 0.85 of the capital
height. Nine other Thai + Latin families measured the same way put it at 1.02 to 1.17 of the x-height and
0.77 to 0.84 of the capitals. Measure several families before choosing: one reference is one designer's habit.

A Latin font's line measures cut Thai marks off. The line has to hold a tone mark over an upper vowel over a
tall letter, and the deepest lower vowel of the line above.

Each reference opens with the few points to hold on to, then lists the lessons one by one, each with the case
that taught it. Read the whole file for the task at hand: the cases are what make a rule recognisable when
you meet it again.

## Words to test with

Thai faults show in stacks and between lines, not on a character sheet. Set these at every weight and width,
large and at text size:

    ปั้น ปั๊ม ป์ ฟื้น ญี่ปุ่น ฐู ฎุ ฤๅษี น้ำ ขั้น ทำ ปี่ ฝั่ง ผู้ใหญ่ ฬี นาฬิกา กีฬา ได้ใจ

and two lines one above the other, the deep one on top: กุ้ง above ซึ่ง. Then prove the test can fail: put a
wide mark over ป on purpose and see that your check notices.

## In the OpenEkkamai repository

The skill works on any Thai + Latin font. In the repository it comes with, the tools are already there:
`tools/show.py` renders a word and lists the glyphs the font chose, `tools/compare.py` lists every difference
between two builds (it prints the first few of each kind), and `AGENTS.md` holds the rules of that
repository. `tools/qa.py` checks the repository's own two fonts, their sources and the template; for a font
of your own, use the first two. Use them before writing new ones.

`show.py` writes an SVG. If you cannot look at an SVG, turn it into a PNG or render the shaped word yourself,
and look at the picture before you describe it: a claim about a shape is sent as a picture with the place
marked.
