# Weight, width and slant

What has to stay constant when another weight, width or slant is made from a drawing, and what breaks first.
These are principles and the faults that taught them. They are not a recipe for deriving a family: how far a
stroke grows, in what order the steps run and what each threshold is depends on the design and is the
designer's to set.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## Start here

- **Heights stay.** A heavier or lighter weight keeps every drawn top and bottom. The stroke grows inward.
- **Even strokes, parallel sides.** A stroke keeps one thickness through straight and curve, and a curve runs
  parallel with its other side. Most faults of a derived Bold are a place where this stopped being true.
- **White is drawn too.** Gaps between parts, apertures inside a letter and small counters close as the stroke
  grows. Keep them a fraction of the stem, not their size in the Light.
- **Move the designer's points; do not grow and cut.** A derived weight that moves the drawing's own points by
  rule keeps its joins smooth. Growing an outline and cutting it back leaves joins that have to be found
  afterwards. Count the joins that are not smooth across the whole set at every weight before showing one.
- **A new width or weight is built by the family's rules, not by pushing an axis past its masters.**
  Extrapolation keeps none of the stroke and gap rules.
- **Spacing follows weight.** In one family the space beside a letter is 1.11 of the Light's at Thin and 0.83
  at Bold.

## Lessons

- **Keep every letter's and figure's drawn top and bottom in a derived master.** Only floating parts may move: the dots of i j, the tails of ญ ฐ, ะ, the ring of ำ. After any master change, every letter keeps its Light minimum and maximum y (0 differences).
- **Never treat a letter as a free symbol.** A rule that grows glyphs about their centre when they sit on no height line will catch letters that overshoot.
  Case: ส is drawn from -6 to 655. The rule made it span -41 to 690 at Bold and 10 to 639 at Thin, so ว beside it looked short and floating. Only non-letters may be free.
- **Let floating parts grow like a pen on every side.** Pinning every glyph's top and bottom leaves small parts light and distorted.
  Case: the Bold period became a bar of 184 × 72, dashes did not thicken and the bars of = merged. Parts on the baseline stay on the baseline.
- **Keep a minimum gap between separate inks at every master heavier than the base.** Gaps kept their Light size in units while the stroke grew 2.5 times, so they read as too tight.
  Case: at Bold, one widely used Thai sans keeps dots, pairs and ! at about 0.55 × stem. One font's Bold gaps ranged from 43 to 110 units before the rule. The rule became a floor of 0.58 × stem (81 units at its Bold), written for the named cases: á, a Thai mark on ด, the pair r-g. Masters at or below the base are untouched.
- **Protect apertures inside one letter as well as gaps between parts.** They close the same way and no separate-parts rule sees them.
  Case: g's tail against its bowl went from 91 to 17 at Bold, and the tail of ล and ส against the stem from 72 to 2; ด's tick, e and a had the same fault.
- **Measure an aperture from the stroke end to the nearest ink ahead of it.** Ink behind or beside the end is not the aperture: the arms of † and the stubs of ¤ were false hits.
- **When trimming a stroke end, keep straight sides straight and curves on their tangents.** Moving the end straight back left nicks.
- **Make a trim earn its change.** Measure the gap after every step and undo a step that does not open it. Never leave a corner sharper than the weight step drew it.
  Case: an aperture trim slid each end corner of g toward its own handle. The inner corner moved 70 and the outer 3, so the square cut became a 158-unit bevel with a point, and the gap to the bowl got smaller (17 to 10). Sliding a corner toward its handle is not sliding along the curve.
- **Never let a clearance move change a height.** Three versions got this wrong: corners slid down their edges (ส: -22 to -28), the gap floor pushed the tails of ญ ฐ deeper, and freezing everything on a line lifted ฐ off the baseline. Stroke-end corners on a height line slide sideways only. Check: every Bold glyph's ymin, ymax and baseline points equal the backup.
- **Do not spread dot patterns such as ◌, and separate symbol parts sideways only.**
- **Protect small counters at Bold.** Without protection the counters of ึ ๕ % closed.
- **Do not widen numerals to keep a counter open, and ease only the counter.** The V-notches of ๒ ๗ look like closing counters, and a small loop can ease the whole glyph.
  Case: ๒ ๗ were widened 40% and read 120 against 138; ๕ was eased whole and read 96 and 86 against 138. After the fix stems were 132 to 140 and bars 110 to 120 at Bold.
- **Never offset a counter on its own.** A lone contour reads as ink and grows.
  Case: at a trial Black, 8 4 & ๕ stayed as thin as Regular. The numeral branch had offset the counters alone, so 8's counters came out bigger than the Light's; the same bug had quietly grown ๕'s loop at Bold (8286 to 11586). A size test passed an inside-out counter because its box grows back. Also reject a counter larger than the Light's.
- **Compare a new extreme's ink with the old extreme's, glyph by glyph, before looking at anything else.** A heavier master must have more ink in every glyph.
  Case: ink(900) / ink(700) below 1.0 found every broken glyph (8 4 & ๕ ํ) in one pass. After the fix the lowest ratio was 1.08 (the 8).
- **Remember that a broken extreme also breaks the weights between.** Interpolated weights inherit the extreme's fault: a broken 900 also thinned 700 and 800.
- **Say so when a weight cannot be derived.** On one narrow design a Black at stem 195 clogged, so it needs drawing and the family stopped at Bold.
- **Compute contour orientation from signed area.** Stored contour direction can be reversed.
  Case: with reversed contours a convex or concave test read everything as concave and clogged the Bold.
- **Treat concave and convex corners differently when a stroke grows.** Capping a concave corner like a convex one tilts the edge.
  Case: stems flared or leaned at Bold in p b d q h k and ก. An edge audit found 49 leaning edges and 252 flipped handles.
- **Keep handles on their tangents, and straight edges straight.** Handles that move independently turn back and leave nibs and kinks at joins.
- **Fill a notch that is shallower than the growth.** Otherwise it folds over.
  Case: a little "x" appeared between the bowls of œ and æ at Bold.
- **Expect a beak at curled stroke ends at Bold.** Cut ends stay put while the stroke grows, so the curve runs flat and turns late.
  Case: ว ส C G S a c s r ค จ ร ล ศ อ. Redrawing only the end of the curve from the Light worked. Redrawing the whole curve thinned ( and ): keep repairs local.
- **Check small details at Bold against the stroke, not only against the Light.** A heavy master grown by an even offset keeps the drawing's small details at their size on a stroke twice as wide.
  Case: the curl at a stroke's end became a hook on the inside line (a at Bold), the wedge where a bowl meets a stem's end was mirrored, and a tail's inside turn went flat while its stroke swelled (g). Audits that compare Bold with Light saw nothing, because the two agree. A rule that only compares a heavy master with the Light cannot see what the Light already has at a size that only works when light.
- **Hold any redrawn stroke to two standards: smooth, and one thickness.** Samples of a redrawn end, wedge or turn were accepted only when both held.
- **Expect the inside of an arch to lose its room at Bold.** A constant offset takes the room off the inside.
  Case: in ก the half of the arch that turns into the stem had 11 units to turn in where the Light has 47. It rose past the top and met the other half at an angle.
- **Expect the same loss where a curve runs into a straight.** The straight keeps its length while the curve's inside loses its radius.
  Case: the spine of s kept its length while the bowl's inside radius fell to 11 units against 43, with a knot at Condensed Bold. No audit had looked at it.
- **Look for folds where two edges meet at an angle.** An even offset moves the edges toward each other; where they pass the corner, the small curve that joined them doubles back and leaves a hooked spike or a slit in the white.
  Case: the sign is a curve whose chord points the other way than in the Light (turned over 100 degrees). It wears three faces: a rounded corner (ไ), a plain corner where one edge runs into another (€), and a round drawn as two curves (ฉ). Bold and Light agree point for point, so the usual audits see nothing.
- **Treat one named fault as a kind.** ก's arch and the Bold s were each one instance of a fault the whole set had. Find the measure, scan every glyph with it, sort true cases from look-alikes by number, and look at every glyph the rule would change.
- **Expect hairlines at Thin where the Light drawing already narrows.** A constant offset thins everywhere by the same amount.
  Case: u's bowl, where its notch cuts in, went to a hairline; h ค ม ท had the same fault. An audit flagged pinches under 0.6 × stroke and swells over 1.6 × stroke. A repair on the Thin master cut pinched glyphs from 16 to 5.
- **Compare Thin findings with the Light before acting.** Tip flags on X Y K k appear in the Light too and are artefacts of the audit.
- **Know what failed on Thin pinches.** Limiting the corner reach at curve joins turned pinches into blobs, with no single setting that works. Placing the corner where the offset curve meets the offset stem failed at notches, where they do not cross. Per-point repair failed because the pinch lies between points. Sliding join corners along their stem made new pinches at stroke ends.
- **List what is still open at Thin.** Swells at the joins of b d p q g (about 1.9 to 2.1) and the stem spikes of n and ท stayed open. A small taper stayed at ค's join; a designer would draw that counter in the light master.
- **Expect a fused join with no counter to stay heavy at Thin.** A constant offset has nothing to open.
  Case: in a heavy novelty font the thin branch of ค and ห came out as a bold wedge.
- **Judge Thin evenness against the master's stroke, not only against the glyph itself.** "Even against itself" is not "even against the font".
  Case: an evenness pass called the Thin even because it measured each glyph against its own gain: b d p q ran 19 on the level beside a 24 stem and counted as even.
- **Expect slanting edges to turn at Thin.** When points on heights and stems are held, the two ends of a slanting edge travel differently and the edge turns a degree or two. That is nothing on a 54 stroke and half of a 24 one.
  Case: the strokes of M ran 34 to 22 and 23 to 11. Straight strokes must be parallel at their width at both ends.
- **Do not assume one slanted master fits every weight.** A shear holds across widths, not across weights.
  Case: one slanted master from the Light was added onto every weight. Its sideways shifts are only right at the Light's stroke, so 40% of the Thin Italic was off. A slanted master per weight, each from its own upright, brought it to 12%. The assumption had been written in the code and never measured.
- **Measure the style that is named before assuming it inherits the upright's state.** Italic and condensed styles have faults of their own.
- **Keep the weight unchanged when the width changes.** Vertical stems keep their width and horizontals are untouched.
- **Condense a letter less where a real white channel would close.** The curl of ส and ล against the stem is such a channel.
  Case: ส ล and the marks of อู อื closed at Condensed Bold. A plain "narrowest gap" test wrongly held back A M N V K h b d: wedge slivers are not channels.
- **Check every width a rule changed, not only the one in the screenshot.** A fix made at Condensed Bold and Bold left g wrong at Wide Bold.
- **Know that a curve can be wrong without turning back.** Turning that bunches into a hidden corner beside squeezed white reads as a kink.
  Case: at Wide Bold g's crescent ran straight and then hooked (bunching 3.0 against the Light's 1.7) with no turn-back, so an S-bend test could not see it.
- **Restore the Light's curve only where it opens white, and for the whole glyph at once.** Closed counters rightly go squarer. One smoothed waist made 8 lopsided, and filling 8's waist changed the letter.
- **Leave knocked-out emblems and solid shapes as drawn.** Offsetting a knocked-out design tore an emblem apart, and solids such as ▶ ■ ¶ were read as strokes that are too wide and reshaped.
- **Pair the contours of drawn masters by shape, not by index.** Index pairing can match the wrong contours.
  Case: a variable font from three drawn masters filled its o at middle weights.
- **Verify compatibility even for glyphs that already look compatible.** Confirm order, direction and start point. After equalising nodes the area change must be exactly 0.0, renders at the masters pixel-identical, and shaping identical to the originals.
  Case: 135 of 213 glyphs were made compatible with 0.0 area change.
- **Keep each drawn master's own GSUB, GPOS and GDEF and let the merge combine them.** Rebuilding features from imported anchors lost GSUB and put marks at the origin.
- **Transform GPOS for derived width and slant masters.** Anchors need the same per-glyph transform as the outlines, and kerning must scale.
- **Check formulas in both directions of an axis.** A formula written for heavier masters can go negative for lighter ones.
  Case: one sign error on a lighter master gave coordinates of 5 × 10^8 and a 24 GB out-of-memory failure.
