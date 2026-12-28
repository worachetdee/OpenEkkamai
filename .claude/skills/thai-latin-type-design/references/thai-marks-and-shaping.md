# Thai marks, stacking and shaping

How Thai marks are drawn, swapped and placed, how lines are measured, and what goes wrong.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## The structure that works

Thai text reaches the font as letters and marks in typing order. The font then does two things, in this order.

**1. It swaps glyphs (`ccmp`).** Six rules cover a Thai text font:

| Rule | What happens | Example |
|---|---|---|
| Sara am is taken apart | ำ becomes the ring and า, and a tone mark typed before it moves onto the ring | น้ำ |
| ญ and ฐ give up their lower part | A lower vowel takes that place | ญู ฐู |
| A lower vowel goes lower | Under a letter whose own stroke goes below the line: ฎ ฏ ฤ ฦ | ฎุ |
| ฬ shortens its tail | So an upper mark has room | ฬี |
| Upper marks step aside | A narrow form stands left of the tall stroke of ป ฝ ฟ | ปั้น ปี่ |
| A wide upper mark steps back | When the next letter is a tall leading vowel ใ ไ โ | ผู้ใหญ่ ได้ใจ |

**2. It places marks (`mark`, `mkmk`), from anchors.** Marks have no width and are drawn left of their own
origin, where they should stand over the letter before them. `top` and `bottom` on every glyph a mark may
follow, `_top` and `_bottom` on the marks, `tone` on upper vowels and on the ring of ำ (one step higher), and
`_tone` on the tone marks. A form that a rule swaps in has anchors of its own.

Write only the substitution rules by hand. Let the build make `mark`, `mkmk` and `kern` from the anchors and the
kerning: placement written by hand drifts from the drawings.

**A font can also correct typing.** OpenEkkamai shows เ typed twice as แ, and นะค่ะ as นะคะ. Such a rule
changes what is shown and never the text, so say that wherever you describe it. Put it in `calt`, not in
`ccmp`: `calt` is on unless it is switched off, `ccmp` has no switch, and a font that changes what was typed
owes the writer one. Define its lookups before the `ccmp` rules and let it read both forms of any glyph they
swap, so the result is the same whichever feature a program runs first. It reads words, not shapes,
which asks three things of it. Its exceptions: ชนะค่ะ, สถานะค่ะ and ยานพาหนะค่ะ are right as typed, so the rule
names what may stand before นะ and leaves those alone. Take them from word lists and real text, never from
memory: a list written from memory held 12 words where the dictionaries held 308. A way out for the writer at one place: a zero-width non-joiner
(U+200C) in the middle switches it off there. And its words in the regression strings, the exceptions too: no
generated sequence of consonant and marks holds a five-character word, so a check built on those cannot see
the rule at all.

## When a word sets wrongly

1. Shape the word and read the glyph names the font chose, before looking at any outline. A built font calls
   its glyphs by code point (`uni0E1B` is ป, `uni0E35.narrow` the narrow ี); the feature code calls them by
   their source names (`poPla-thai`, `saraIi-thai.narrow`). In the OpenEkkamai repository
   `structure/glyphs.csv` lists both names for every glyph.
2. Hold the names against the six rules. A swapped form that should be there and is not (ปี่ with a plain ี)
   means a rule did not fire. Then the fault is in the feature code, not in a drawing: compare the font's
   feature code with the reference (`features/thai.fea` in the repository) and read the classes the rule uses.
   A letter missing from a class switches the rule off for that letter only.
3. If every expected form is there and the word still looks wrong, the fault is in placement: read the anchors
   of the letter and of the mark, and compare them with a letter of the same build that sets well.
4. If names and anchors are right, measure the ink of the shaped word: the drawing of the mark or of the form
   is too wide for that letter.

Shape the same word with a letter that works (ฝี่ beside ปี่): the difference between the two lists of names is
usually the answer.

## Start here

- **Measure ink, not boxes.** A mark has no width and stands left of its origin, so advance widths and bounding
  boxes say little. Two glyphs collide when their outlines do, after shaping.
- **A mark can run into the letter after it.** ใ ไ โ are written before their consonant and stand taller than
  it, so a wide mark on the letter before reaches them. Test a mark against both neighbours.
- **Test between lines.** The deepest lower vowel on one line and the highest stack on the next decide the
  line measures. Set กุ้ง above ซึ่ง.
- **Never match ำ itself in a rule,** and never cut ํ (U+0E4D) out of a font that keeps ำ: the shaper takes ำ
  apart before the font's own rules run.

## Lessons

- **Build Thai shaping as script `thai`: `ccmp` plus `mark` and `mkmk` from anchors.** Legacy fonts did the same work with about 40 `liga` substitutions instead of GPOS.
- **Put the Thai contextual forms in `ccmp`.** In one font: the ำ decomposition, a reduced form of ญ ฐ before the lower marks ุ ู ฺ, low vowel forms under ฎ ฏ ฤ ฦ, and narrow marks beside ป ฝ ฟ.
- **Never write a rule that matches ำ itself.** The shaper decomposes ำ before the font's rules run, so the rule never fires. Match ํ + า and ํ + tone + า.
- **Re-encode a legacy Thai font to Unicode before anything else.** Legacy fonts put Thai on Latin-1 slots (WIN-874) plus the Mac private-use range F700 to F71A, so Thai shows as Latin-1 garbage elsewhere. Use production names (`uni0E01`) and unmap the Latin slots.
- **Prove a re-encoded font pixel-identical on a stress list.** "It shapes" is not the test.
  Case: 55 strings were rendered before and after and compared pixel for pixel.
- **Compare a re-encoded font with the original word by word, by glyph boxes.** A legacy font's variants are not always moved copies of one drawing.
  Case: a re-encoder assumed the legacy high and left tone forms were moved copies, dropped the ฤๅ and ฦๅ ligatures, and rebuilt ำ from ํ + า. Stacked tones changed shape, ฤๅ came out 94 units wider and ำ 15 wider. The fix kept the ligatures through `liga` and kept ำ's own ring and า as separate glyphs. Of 45 words checked against the original, 21 were identical and 5 differed only by the tone decision.
- **Name differing legacy variants in the changelog and let the designer choose.** Reducing several tone drawings to one is a design decision, not an engineering step.
- **Set the advance of legacy marks to 0 when it is stored as 65535.** It is -1 wrapped around; a variable-font merge reads it as missing.
  Case: 21 legacy marks carried 65535 and the variable build failed with "Base master not found" in HVAR. With 0 the rendering and shaping were unchanged and the build passed.
- **Declare every language system when a font with Thai has kerning.** Write `languagesystem` for DFLT, thai and latn. Otherwise the compiler puts kerning in a `thai` script that has no mark or mkmk lookups, and Thai marks stop positioning.
  Case: marks piled up after kerning was added. The collision test showed the same count as with GPOS deleted (13 in one font); after the declaration it was 0.
- **Make upper marks clear the tall stroke of ป ฝ ฟ.** ฬ has a tall stroke too; it can take narrow marks as well, or shorten its tail as in the six rules above. That is what the narrow mark forms are for. In one font the check scans bands from 640 up.
- **Check a narrow mark against every tall base; the tightest one decides.** A narrow mark may slide left only as far as the letter's left edge.
  Case: in one font ป had -49 units of room where ฟ had 81.
- **Past the slide limit, shorten the mark's plain tail instead of squeezing it.** A squeeze closes the channel between the ticks; a shorter tail keeps their shape and gap. A mark with no tail (็) keeps the squeeze: dropping it made ็ 81 units wider.
- **Give the narrow form of ื the same tick gap as ื in every master.** The narrow form has less room, so growth closes it first.
  Case: a Bold step grew each tick from 54 to 106, which ate the narrow form's 53-unit channel; the ticks fused only over ฟ, as in ฟื้น. After the fix the gap went 0 to 20 at Bold, 0 to 27 at Condensed Bold and 16 to 25 at Condensed Light, with the clearance to ฟ's stem unchanged (75 and 82).
- **Never widen a mark to open a channel inside it.** A wider mark no longer sits on its letter.
  Case: widening made ื 140 units wider than ี, and it hung 72 past ฟ. Moving only the channel's two walls apart worked. Easing the mark's growth made it visibly lighter than ่ ้, and easing only its sideways growth made the ticks hairlines.
- **Do not treat a ring or loop in a mark as a channel to spread.** Spreading squeezed ำ's ring into a sliver.
- **Make "still open" mean visibly open.** A threshold in stroke fractions can accept what the eye reads as closed.
  Case: ู's loop went from 62 to 17 at Condensed Bold. A bar of 0.1 × stroke accepted it; the designer read it as closed. The rule became: a channel keeps at least half its source width.
- **Put a tone on an upper vowel one gap above the vowel, not two.** Let the anchors follow each mark's growth across weights.
- **Clear narrow marks at every width, not only at normal width.** Condensing moves the tall stroke of ป ฝ ฟ under the narrow marks.
  Case: ฟื้น touched at Condensed Bold (gap 0) and ฝั่ง had 2 units at Condensed Light. The collision test had only run at normal width, which is how it slipped through. In one font the floor is 0.55 × stroke at every width master.
- **Test collisions between clusters, not only inside one.** A mark placed and checked inside its own cluster can still hit the next cluster's mark.
  Case: in ผู้ฝึกสอน the tone of ผู้ touched the upper vowel of ฝึ at every weight. The fix was contextual positioning that looks at the next cluster: the tone moves left when the next letter is ป or ฝ with a narrow upper vowel (ผู้ฝึกสอน, ผู้ปั่น), by an amount that grows with weight (in one font -31 at Regular and -64 at Bold; -94 in a looped family). Advances and the word's width stayed the same.
- **Run a collision test on stress strings at every named weight and width.** Check mark over mark and mark over tall stroke. The standing strings: ปั้น ปั๊ม ป์ ฟื้น ญี่ปุ่น ฐู ฎุ ฤๅษี น้ำ ขั้น ทำ ปี่ ฝั่ง ผู้ใหญ่.
- **Prove the collision test fires.** Force a wide tone onto ป and confirm the test reports it.
- **Keep ํ (U+0E4D) in the cmap of any subset that keeps ำ.** The shaper (HarfBuzz, and CoreText in WebKit) splits ำ into ํ + า before the font's rules run, even with no tone, as in แนะนำ. Layout closure does not help, because the shaper asks the cmap. A cmap check against the page text misses it, because ํ is never typed.
  Case: a subset made from a page's characters drew every ำ as a box (แนะนำ, น้ำใจ, น้ำหนัก, สำหรับ), and the wider broken words changed the layout around them.
- **Keep all the Thai in a font that sets Thai.** A second subset held ำ but not the ring; after a tone the shaper sets ำ as ring + า, and น้ำ showed a box. Keep U+0E4D and U+0E32 with ำ at the least.
- **Check a subset by setting every text in it, not by its character list.** The cut had every character of the text and still could not set it. Shape each text with HarfBuzz and stop on any missing glyph; try the check on the old, broken cut to see that it stops.
- **Read one frame of running text at full size.** Thumbnails hide a single box in a line.
- **Set vertical metrics from the shaped stacks, not from single glyphs.** Use typo = hhea = the extremes, line gap 0, and USE_TYPO_METRICS on.
  Case: in one font 1120 / -400. A later measurement found the tallest stacks of that family at -563 to +1380, outside its metrics (then 1120 / -467); measure the extreme stacks and set the metrics from them.
- **Give Thai stacks the font's own line height on a page.** A fixed tight line height clips them.
  Case: specimen tiles at line height 1.25 clipped the stacks; `normal` did not.
- **Measure a font swap before making it.** Count characters lost, compare advance widths of real lines, vertical metrics and names.
  Case: after one swap the advances of running text were identical, but the ascender went 1120 to 1250 and the descender -467 to -480. With a fixed line height the type sat 0.055 to 0.06 em lower in its box.
