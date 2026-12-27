# Latin beside Thai

Latin letters, figures, accents, spacing and kerning in a font that also holds Thai.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## Start here

- **Each script keeps its own lines.** Latin follows the baseline, x-height, capital height, ascender and
  descender. When one set of lines serves both scripts, a Latin bar gets pulled to a Thai line.
- **An accented letter is as wide as its letter, and its accent stands over the letter's body.** In a slab
  letter the serifs make the bounding box lopsided, so the middle of the box is the wrong place for the accent.
  Place it by the same offset the sans letter uses, corrected for where the stem stands.
- **An accented letter kerns as its letter does.** Give Á the pairs of A. Then check with ink that no pair
  pushes two letters into each other: a pair made for A can be too tight under a wide accent.
- **Check every character against its code point.** A font can map a character to a wrong drawing for years
  when every check only compares it with the version before.

## Lessons

- **Pin each glyph only to the height lines of its own script.** A Latin letter, figure or symbol takes the Latin lines (baseline, x-height, cap, ascender, descender). A Thai glyph takes every line.
  Case: with capitals at 710, E's top bar was pinned to the Thai head line at 655 and came out 56 units thick at Thin. The Latin 2's shoulder (679 in the drawing) was pinned against the Thai body line at 600, which flattened its arch at Bold and made it look cut off beside other figures; 3, 6 and C had the same fault.
- **Set the Thai body height against the Latin x-height and cap height, from measured references.** Too tall a body makes the Thai look large beside the Latin.
  Case: a legacy font's Thai body of 630 was 1.20 × the x-height and 0.86 × the cap height. Nine reference families ran 1.02 to 1.17 × the x-height (median 1.12) and 0.77 to 0.84 × the cap height (median 0.80). The designer chose 600 (1.14 x) from a proof of 630, 610, 600 and 590 on shared guides.
- **When the Thai body changes, keep what sits above it at its distance.** Tall strokes, loops and marks keep their distance above the body, descenders stay, and bars keep their weight (48 before and 48 after in that font). The Latin is not touched.
- **Let the designer choose the cap height from a preview.** It is a design decision, not an engineering fix.
  Case: in one font the cap height went from 783 to 710 after an in-app preview.
- **When the cap height changes, move what hangs from the cap line with it.** Numerators, superscripts, ª º ° ™ move down by the same amount (73 in that case). The foot of ! and ? stays so the gap to the dot is unchanged. Denominators and dots stay. A part that did not scale slides sideways back to its drawn gap: the rings of % stand beside a slash whose slope changed.
- **Give Latin figures one flat-top line and one round-top line.** In one font: 710 for flat tops and 720 for round tops.
- **Put the crossbars of f and t at one height.** In one font both span 466 to 520, with an audit check to keep them there.
- **Make every composed letter follow its base.** An accented letter is its base plus its mark, and as wide as its base.
  Case: a test font took its undrawn accented Latin from a sibling family at the same weights. À was 679 wide beside an A of 795, and the dotless i had no slab while i had one. In another font ÿ carried an advance of 948; corrected, it was 490.
- **Raise accents in composites at heavy weights so they keep the minimum gap.** The gap that works at Light closes as the stroke grows (á at Bold was one of the named cases).
- **Check that every encoded character is the character its code point says.** Audits that answer reported faults never ask this.
  Case: a released family mapped Ī and ī (U+012A, U+012B) to the copyright and registered glyphs.
- **Check the order of related advances: hyphen, en dash, em dash.** In one released font they were 467, 461 and 441, so the em dash was the shortest. Corrected: en dash 600, em dash 905.
- **Keep the gaps of ? and % at Bold.** A body that overshoots and sits on no zone can be mistaken for a free symbol, and then its dot has nothing to keep clear of.
  Case: the top of ? overshoots to 787. Its dot gap at Bold was 9; fixed, at least 81. The rings of % were too tall to count as floating parts and its boxes overlap the slash; its gap went from 5 to 80.
- **Measure symbol parts by ink distance, and never push apart a part drawn inside another.** The R of ® belongs inside its ring.
- **Keep kerned pairs clear at heavy weights too.** A kern set for the Light can leave two letters too close at Bold.
  Case: r-g was a named case; k-y had 25 units at Bold in one build. Pair exceptions carry the same keys in every master.
- **Expect very compact Light drawings to need a hand pass at Bold.** ß ð % could not be made good by offsetting.
- **Do not read diagonals with a horizontal or vertical run-length measure.** N M W K v came out 25% too heavy at Thin; M N v had been read as horizontals (159 against 55). See `measuring.md`.
- **Map the no-break space to the space glyph.** fontbakery fails a font whose NBSP width differs from the space.
- **Give every uppercase letter its lowercase.** fontbakery failed one family whose Ï Ð Ñ Ò Ó Ô Õ Ö Ù had no lowercase; drawing them is the designer's decision.
- **Check coverage against a named standard, not against the texts in use.** One sans lacked 135 characters of the Google Fonts Latin Core set and no check had asked.
- **Check every string a page sets against the font's cmap.** A missing character draws in a fallback font and may pass unnoticed.
  Case: ° drew in a fallback because the font lacked · − °. A canvas width test (the character against two fallbacks) passed it anyway; a cmap check with fontTools found it.
