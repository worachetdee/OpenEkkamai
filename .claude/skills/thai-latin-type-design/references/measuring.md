# Measuring

How to measure a stroke, a gap, ink and a collision so that the number can be acted on, and which methods
misled.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## Start here

- **A number you will act on has to be exact.** Approximate maps are fine for finding where to look and wrong
  for deciding how far to move a point.
- **Measure what the reader sees.** Ink as a renderer fills it, after shaping, at the style that was named.
- **Count once, and count again after a change.** A total that includes repeats, or one remembered from an
  earlier run, is not a measurement.

## Lessons

- **Use one measuring method for everything.** The font, the reference fonts and every instance go through the same code, so numbers compare directly.
  Case: 22 styles from 10 Thai and Latin families were measured with one script.
- **Measure the pen, not runs.** Take stroke width perpendicular to the outline. Run-length measures misread diagonals (N M W K v) and narrow glyphs.
  Case: a contrasted font's 1 read as 7 units instead of 109.
- **Measure stems and bars separately.** A whole-glyph median mixes curves, diagonals and joins.
  Case: ๓ read 138 and was fine; the Latin 2, 3 and 6 read heavy bars (122 to 128) that looked right by eye.
- **Measure ink the way renderers fill it: nonzero, not even-odd.** Where two strokes of a heavy glyph have grown into each other and their outlines cross, even-odd shows a hole that every renderer fills solid.
  Case: the ticks of ื at Bold looked separated to an even-odd raster and rendered fused. Merge overlaps first, or measure nonzero.
- **Take the walls of a channel from the Light drawing.** At Bold crossed walls sit on the wrong side of the centre, so decide each point's side from its Light position and measure wall to wall from those same points.
- **Measure stroke width exactly when you will act on it; never on a pixel distance map.** A 3-4 chamfer distance map was up to 8% off, and the error depended on direction.
  Case: a refit that chased those numbers put waves into every bowl (Condensed Bold 8: audit severity 0 to 36).
- **For an exact width, cast a ray from each outline sample along its inward normal.** Intersect it analytically with every curve piece, to where the ink ends. Count the reading only where the far side crosses square and its own ray comes back; at a junction it does not. Do not measure across a dot: a dot's "width" is its size.
- **Sample by length, at the same places in every master.** One sample per 10 units of the Light's outline, so long straight stems weigh as much as they show.
- **Read a stroke's width at both ends.** One reading hides a taper.
- **Use the master's own stroke as a yardstick, and draw the result.** In one Thin master: 24 upright, 23 level. Show the letter large, red where thick and blue where thin.
- **Do not call a heavier part uneven when it is heavier all round.** The ring of ® heavier than its R is weight, not unevenness.
- **Audit across the whole axis, not only at the masters.** In one family: 13 weights, every 50 from 100 to 700.
- **Measure counters at the corners of the design space.** Do not stop at the drawn masters: in a looped family the openings of ฌ ฒ ณ were 24 units at Bold Condensed.
- **Audit the style that was named.** A clean audit of the Light drawing says nothing about the derived Bold.
- **Judge a method by the fraction of glyphs affected, before and after, per font.** The too-wide fraction at Thin went 7.9% to 1.8% on a heavy novelty font, 2.1% to 1.9% on a monoline family and 9.6% to 7.3% on a contrasted one.
- **Do not trust a distance map where contours overlap.** Overlapping outer contours look like one mass; a refit cut the tail of Q.
- **Compare points in order, not as sorted coordinates.** A sorted-coordinate check raised a false 520-unit mismatch.
- **Allow for whole-unit rounding in a kink audit.** TrueType rounds points to whole units, so short arcs turn 3 to 5 degrees at their joins.
  Case: an audit counted 59 kinks in smooth glyphs; on the unrounded outline it counted 0. Count a kink only when the point sits 0.75 units or more off its neighbours' line.
- **Look at what a new check flags before trusting its count.** An ink-outside check reported 4,000 faults on clean glyphs: a path-operation area counted counters as ink, and rounding left stray pixels on diagonals. Counting only blobs 3 pixels thick fixed it.
- **Take the final measure from a rendered image.** Outline data is not what the reader sees.
