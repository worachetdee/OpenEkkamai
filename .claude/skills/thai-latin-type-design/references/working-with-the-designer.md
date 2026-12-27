# Working with the designer

How to work beside the person whose typeface it is. Most of the lost time in the record came from here, not
from geometry.

Each lesson is a rule, the reason for it, and where there is one, the case that taught it. Numbers are font
units on 1000 to the em. A value marked "in one font" is an example from one design, not a target.

## Lessons

- **Never change the designer's drawings silently.** Mark drafts as drafts, keep converted originals, and put proposed changes to drawn glyphs in a notes file, not in the outline.
  Case: an automatic tidy step moved the designer's น from 547 to 557. It was restored exactly and turned into notes. Default to read-only for anything the designer drew.
- **When asked for a drawing fix, make it logged and reversible.** Snapshot first, move exact points, keep what the designer meant, and confirm by diff that only the edited glyphs (plus their kerning) changed.
- **Take the designer's words literally.** Restate the named glyph, style and symptom; render exactly that, in that context; look at what they describe.
  Case: the report was a Latin 2, at Bold, cut off at the top in a line of figures. The agent fixed the Thai ๒, then audited stroke weight, then declared the Latin 2 fine from the Light drawing. The report had to be repeated three times.
- **Fix and show only what was named.** Audit everything else silently and mention only real regressions.
  Case: asked about ฟื้น, the agent added ส ล อื อู as unasked test cases.
- **Zoom until you are sure which two parts are meant.** A rule for separate parts was built when the examples were apertures inside one letter.
- **Fix the build the designer is looking at.** When two builds or code bases exist, find out which one is on their screen, and when a fix lands in one, list what the other needs.
  Case: a Bold fix went into one build while the designer viewed the other. Later a fix that had long existed in one code base had never been ported, which caused the cut-off Latin 2.
- **Remember an older installed copy of the font.** Apps show the installed one until it is replaced. Offer to swap it, and move the old files to a backup.
- **Verify where the designer looks before saying done.** Render the change in their app and in their browser engine.
  Case: a fix that worked in one browser engine vanished in the other.
- **Fix the rule, not the glyph.** Explain the cause, then change the derivation so every master rebuilds the same way.
- **Show a design fix as a sample on the named glyph before any set-wide rule or rebuild.** A request to fix one letter and its relatives is not leave to rebuild at once.
  Case: the agent wrote a rule, found 44 glyphs and rebuilt before the designer had seen one, then had to put the family back. The sample sheet that worked: Light, Bold now, Bold sample, the whole letter and the place enlarged, with the relatives counted beside it.
- **Propose a new shape rule on a handful of glyphs before building a family on it.** Show before and after beside the Light at the weights it touches, and wait for a yes.
  Case: one rule went into a full rebuild and was rejected and reverted. Another (แ rebuilt from เ) went out as a proof image first and was built only after approval.
- **Make the built glyph equal the approved sample point for point.** Widen the rule for other cases without touching the approved one, and check that in memory.
- **Do not call a defect hand work before trying to build the right shape exactly.** When a least-squares fit toward pointwise targets fails, the shape often has a closed form: a rule that a curve runs parallel with its other side fixes the inner radius as the outer radius minus the width. Trying harder and proposing first are both needed.
- **Say only what the picture shows, and send the picture.** A knee was reported on three glyphs from an audit number; drawn large, one had it. Send each claim about a shape as a picture with the place ringed.
- **Use the designer's background colour when they sent a screenshot.** The render should match what they see.
- **Give the designer a way to review every changed glyph.** A review page showed each changed glyph per style, before, after and both, zoomed to the change, with what was fixed and a mark for accepted or needs work.
- **Mark mild findings as mild.** Mild findings flagged as "new" caused alarm; show them apart from real ones.
- **Keep the designer's working state intact; experiment in a copy.** A new axis range goes in a copy with its own font name.
  Case: a trial of a wider weight and width range was built as a copy, but both projects named their font the same. Give every review build its own family name so versions sit side by side.
- **Never point the designer at a build while it rebuilds.** The output is empty until the build ends, so the feature looks broken. Say it is rebuilding and when it will be ready.
- **Save what the designer likes before changing anything.**
- **When asked to go back to the last good version, restore, archive and switch off.** Restore the backup, archive the rejected build, and switch the rule off in the settings so no rebuild brings it back.
- **Never delete projects or the designer's files.** Archive them. Check that a file name is free before writing a new tool: one was written over an existing file of the same name.
- **When the designer says the work is not right, widen the evidence or start over.** For geometry, use more references and their consensus, and check structure (skeletons, joins) as well as parameters.
- **Ask before a proportion change, and show options on shared guides.**
- **Treat a release as the designer's decision.** Build a candidate beside the current one, show both, and wait.
- **Ask for a UFO export when the source is in a closed format.** A UFO keeps anchors, kerning and features.
- **Report honestly.** Say what is fixed, what remains, which items are the designer's decisions, and the exact step to see the change. Give decisions as an explicit list with a recommendation.
- **Report from tool output, not from memory.** A status line said "59 of 59 checks" from counting lines of code; the run printed 58.
