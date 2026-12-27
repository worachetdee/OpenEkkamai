# Checking and verification

How to know a change did what was meant and nothing else, before a person has to find out.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## The ladder

Use every step that applies, in this order.

1. **The named case.** Render exactly what was named, in its style and context, before and after.
2. **The numbers.** The same measurements before and after.
3. **Large renders at the extremes.** The lightest and heaviest weight, the narrowest heavy style, with every
   changed place enlarged and the old outline drawn over the new.
4. **Shaping.** The test words, compared with the build before: identical where nothing should change.
5. **A comparison of every master with the build before.** Only the glyphs you meant to change may differ.
   Then the list of earlier repairs, checked again.
6. **A font checker** (fontbakery) on every file.
7. **Other fonts,** when a tool or a rule changed that they also use.
8. **Where the designer looks:** their program, their browser, their page.
9. **An honest report.**

## Start here

- **A copy that matches its original also matches its faults.** Comparing a font with the font it came from
  proves it is the same, not that it is right. Check each font on its own evidence too: every character mapped
  to its own drawing, every composed letter as wide as its base, no mark touching, the records correct.
- **A fault lives in more than one place.** When you mend one, look for it in every source, every built file,
  the template if there is one, and the documents.
- **Prove a check can fail.** Plant the fault it is for and see it fire. A check that has never failed has not
  been shown to work.
- **A check is never weakened to pass.** A fault that is understood and put off is written down with its reason
  and the version that is to mend it.

## Lessons

- **Pair every numeric audit with large renders at Thin and Bold.** Summary numbers passed while the Bold p visibly flared.
  Case: the fixed proof set was ก ค b p M N œ % ึ ๕ plus the glyph in question.
- **Zoom on every changed region with the old outline drawn over the new.** Whole-glyph sheets hide nubs, bubbles and tongues of a few units, and a curve audit does not measure them.
  Case: a redraw scored ญ 33.8 to 0.3 on the curve audit and still left a bubble at the counter's corner. A sizing choice that squared S $ 6 9 ธ ร at Wide Bold was caught only by such overlays.
- **Prove a test can fail.** When a check reports zero problems, inject a known defect and confirm it fires.
- **Trace the named glyph through every build step before fixing.** A fix in the wrong step does nothing.
  Case: three rounds on the narrow ื treated the condensing step, while the ticks were already fused by the weight step.
- **Back up the built family before every rebuild.** A build that deletes its output first leaves nothing if it fails.
- **Smoke-test edited build code on a copy of one master before a long build.** An edit that replaced a code block also deleted two helpers after it, and the build crashed half way.
- **Never interrupt a build that deletes its output first.** An interrupted build left the app with no font. Better: build to a staging folder and swap it in only after the checks pass.
- **Run every audit that will judge the build on the masters in memory first.** A fold rule passed its own check, the build took seven and a half minutes, and the curve audit then showed an S-bend the rule had made. The audit takes seconds in memory.
- **Save the expensive stage first, and guard every glyph.** A 37-minute run over about 3,000 glyphs was lost when a rule crashed on one glyph before anything was saved. One failure should be listed, not fatal.
- **After every rebuild, diff every master against the backup.** Only the intended glyphs may change.
- **Read which masters changed before reporting.** A report said "Regular and Bold" when the diff said the Thin and Bold masters.
- **Rerun the checklist of earlier fixes after every rebuild.** In one family: cap and figure heights, f and t bars, the language systems, channels of ส ล ู ื against normal width, the narrow ื's tick gap, 0 height problems, 0 collisions in all 21 styles, no aperture below the floor.
- **Judge a repair by its net effect, with the audit as the judge.** Finding-by-finding guards undid good repairs and let bad ones through.
  Case: ใ's 130-degree S-bend stayed because a neighbouring mild kink moved 0.2. ฯ's knob became a fishtail the audit could not see, so the end repair now also checks that the sides into a cut do not start to curl.
- **Compare against the family from before the round of work, not against intermediate builds.**
- **Do not take an audit score for the designer's judgement.** A redraw of inner curves cut audit severity from 296 to 102 at Condensed Bold and passed the zoom checks. The heads of 1 จ ฐ came out heavier, the designer rejected it, and the family was reverted.
- **Keep a list of what the checks do not cover.** A check only finds what it was written to look for.
  Case: a later independent audit found, in a released family, two letters mapped to the wrong glyphs, a wrong ÿ, an em dash shorter than the en dash and a tone touching the next cluster's vowel. Every audit until then had answered a fault that had been shown.
- **Run the cheap identity checks before any release.** Glyph against code point. Composed letter against its base. Order of related advances. Ink in every encoded glyph.
- **Test tangent direction and stroke width at every stroke end, at every corner of the design space.** That is the check that would have found inner joints pushing out at heavy weights and a flared foot at Thin Condensed.
- **Test phrases in two shapers at many axis locations.** In one pass: HarfBuzz and Core Text at 42 to 54 locations, a collision being ink shared by two positioned outlines.
- **Use a generated stress set to find combinations, then test real words.** The count of generated collisions is not a measure of how often they occur.
- **Judge small counters on a raster at several sub-pixel offsets,** not only by their width in units.
- **Run OpenType Sanitizer on every binary, and compare every static with the variable font at its coordinates.**
- **State the limits in the notes.** Say what was sampled and what was not tested.
- **Read the words on a specimen page.** Pages that use a font find its faults: a glyph with half of it missing showed on a page before any audit listed it.
- **Prove "unchanged" with pictures or glyphs, never with bytes.** A font file's bytes change at every save because `head.modified` is rewritten.
- **Look at a proof image before sending it.** One proof sheet rendered with no glyphs and misplaced guides because a tool reported extents in unexpected units.
- **fontbakery: run `check-universal` on the variable font and every static; run family checks separately from the variable font.**
- **fontbakery: name the default instance explicitly.** An elidable STAT label left the fvar name for Regular empty.
- **fontbakery: give statics a STAT table with only their own values.** A missing STAT, or the variable font's STAT on a static, fails.
- **fontbakery: drop legacy Mac name records** (platform 1).
- **fontbakery: set fsSelection and macStyle bits, and the italic angle, for each static.**
- **fontbakery: add gasp and prep to an unhinted variable font** (the gftools unhinted fix) for the dropout-control check.
- **fontbakery: set head flags bit 3 on hinted statics** for the integer-ppem check.
- **fontbakery: drop near-zero-area contours after a union.** A boolean operation left a degenerate 3-point contour.
- **fontbakery: keep family plus style name within 31 characters.** A long family name with "ExtraLight", a width and a slant does not fit even with the width shortened. The choice (a shorter family name or a separate italic variable font) is the designer's.
- **fontbakery: do not ship an unregistered feature tag.** In one family an unregistered tag had to move under `kern`; a decision.
