# The design process

*First draft. Sections 1 and 3 to 8 come from the written record of the work on Ekkamai Vibe between
September and December 2026, and from measuring the fonts. Section 2 is not written: the record does not hold
it, and only the designer can tell it.*

This is how one Thai + Latin typeface was made and refined, set down for someone starting their own. It is one
designer's way, not a rule book. Where a number is given, it is Ekkamai Vibe's.

## 1. Before drawing: the measures

Thai and Latin share a line but not their heights. Decide these first, because every letter hangs on them.

| Measure | Ekkamai Vibe | Read from |
|---|---|---|
| Units per em | 1000 | |
| x-height | 520 | x |
| Capital height | 710 | H |
| Latin ascender | 710, the capital height | d |
| Latin descender | −190 | p |
| Overshoot of round letters | 10 | O: −10 to 720 |
| **Thai body** | **600** | ก า |
| Thai heads that rise above the body | 655 | ช ส |
| Thai tall strokes | 783 | ป ฝ |
| Thai descenders | −180 | ญ ฎ ๆ |
| Where upper marks begin | 710 | ิ ่ |
| Line: ascent and descent | 1120 and −467 | Must hold a tone mark over an upper vowel over a tall letter |

**Thai against Latin.** The Thai body is taller than the x-height and shorter than the capitals. In Ekkamai
Vibe it is 1.15 of the x-height and 0.85 of the capital height. Nine other Thai + Latin families, measured the
same way, put it at 1.02 to 1.17 of the x-height (middle value 1.12) and 0.77 to 0.84 of the capitals (middle
value 0.80). Measure several families before you choose: one reference is one designer's habit.

**The capital height changed.** The capitals began as tall as the Thai tall strokes, 783. They were lowered to
710 after the designer saw both in a proof.

**The line.** A Latin font's line measures cut Thai marks off. The line here is far taller than the letters
(1120 above, 467 below) because Thai stacks: tall letter, upper vowel, tone mark.

## 2. Drawing the letters

*To be told by the designer. The record begins when the five original weights already existed. What a newcomer
would want to know:*

1. What came first: the idea, a few Thai letters, or the Latin?
2. Which letters did you draw first, and in what order did the rest follow from them?
3. How did you arrive at the loopless Thai forms? Which letters resisted losing their loop?
4. Which weight did you draw first, and how were the other four made?
5. How did you set the widths and the space between letters, in Thai and in Latin?
6. How did you place the marks at the beginning?
7. What did you draw on, and what do you draw with now?
8. What would you do differently if you began again?

## 3. One weight, drawn well

Ekkamai Vibe 2 grew from one weight. The designer's Regular, measured, was a Light: stems of 54. The other
weights of the new family were derived from it by software and then corrected fault by fault as the designer
named them. Three things held through all of it:

- **Heights stay.** A heavier or lighter weight keeps every drawn top and bottom. The stroke grows inward.
- **Each script has its own lines.** Latin letters follow the Latin lines only. When one set of lines served
  both, the top bar of E was pulled to a Thai line.
- **Even strokes.** In the designer's words: "the line stroke should be consistent through both straight and
  curve", and "the curve should smooth and clear, parallel with other side".

Spacing follows weight: the space beside a letter is wider at Thin (1.11 of the Light's) and tighter at Bold
(0.83). At Bold, two parts that do not touch in the Light stay at least 0.58 of a stem apart.

## 4. The Thai marks

How marks are arranged, swapped and placed is in `structure/README.md` and `docs/thai-shaping.md`. One thing
belongs here because it is a design decision: a tone mark over an upper vowel sits one step above the vowel, not
two. The stack stays low.

## 5. The looped companion

Ekkamai Vibe is loopless. Its looped companion keeps the same measures, the same glyphs and the same marks,
and changes the letters: the designer drew the looped consonants himself, at the same stroke of 54. A loop's
wall is drawn a little thinner than the stroke, 48, so the loop stays open. The Latin beside it is the same
Latin with slabs.

Because the structure is shared, the two Thai styles can be compared glyph for glyph in `sources/`.

## 6. What was hard

Each of these began with the designer looking at a letter very large and naming what was wrong.

| Letter | What was wrong | What was done |
|---|---|---|
| แ | Its two halves came out different at Bold. "2 entity inside แ should look the same!" | แ is two เ. It is now built from เ in every weight |
| ก at Bold | The inside of the arch was not smooth | The curve's end was set by the Light's proportion; eleven letters share that arch |
| s at Bold | The inner curve had lost its room to turn | Room given back along the spine |
| a g at Bold | A beak at the end of the stroke | The end drawn as one arc, at even thickness |
| ๒ at Bold | Head and tail touched | The white between them kept; the figure made wider |
| ไ at Bold | Inside corners folded | Edges made to meet where they cross |
| A at Bold | The counter too small | The bar lowered until the counter had the Light's proportion |
| ช ซ at Bold | The head joins the tail | Left as it is: the designer accepted it |

The lesson under all of them: a fault named on one letter is a kind of fault. Find its relatives, but show the
repair on the named letter first.

## 7. How the work was done

Rules the designer set, in the words of the record:

- "Never change the designer's drawings silently."
- "Fix only what the user names."
- "give me the sample for fix first before apply to all relatives"
- "Check geometry against the extreme weights, by eye, at large size."
- "Fix the rule, not the glyph, and trace before you fix."
- "Same element, same drawing: check the whole set."
- "Prove a test can fail."

## 8. Before a release

- **Look large.** Thin and Bold of ก ค b p M N œ % ึ ๕, as large as the screen, plus whatever was changed.
- **Set the mark words** at every weight and width: ปั้น ปั๊ม ป์ ฟื้น ญี่ปุ่น ฐู ฎุ ฤๅษี น้ำ ขั้น ทำ ปี่ ฝั่ง ผู้ใหญ่
- **Compare with the last build,** glyph by glyph. Only the letters you meant to change may differ.
- **Measure** the heights, the stroke widths and the whites at the heaviest weight.
- **Use it.** Pages set in the font find what a character sheet does not.
