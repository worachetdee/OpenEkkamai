# Working with an AI agent

You can make a font from this template with an AI coding agent beside you: Claude Code, Codex, Cursor or
another that reads files and runs commands. The repository carries a brief for it,
[AGENTS.md](../AGENTS.md): what is here, the rules that always hold, how to check a change, and what was
learned while the two fonts were made. Agents that look for a file of that name read it by themselves; for
any other, say "read AGENTS.md first".

Beside the brief there is a skill, `.claude/skills/thai-latin-type-design/`: what was learned about designing
Thai and Latin together, sorted by topic (Thai letters, marks and shaping, Latin beside Thai, weight and width,
measuring, checking, working with the designer). Claude Code picks it up when the work is about a Thai font.
For another agent, say "read .claude/skills/thai-latin-type-design/SKILL.md first". It is not tied to this
repository: copy the folder into your own project if you work elsewhere.

## What an agent is good for here, and what not

| Good for | Not for |
|---|---|
| Setting up, building, running the checks and explaining what they found | Deciding whether a shape is right. That is your eye |
| Measuring: widths, stroke thickness, gaps, where marks stand, what collides | Drawing your letters for you. It can draft, and a draft has to be looked at, glyph by glyph |
| Structure: anchors, the lists in the source, the feature code, kerning tables | Publishing. Review what it did before anything goes out |
| Finding the glyph or the rule behind a word that sets wrongly | Thai wording, unless a Thai reader reads it afterwards |

The drawing stays in your font editor. [Working in a font editor](editors/README.md) says how each editor and
the source get along.

## Prompts to start from

Change the names and the words to yours. Each asks the agent to show its evidence, because a font is checked
by looking.

**Start a font**

    Read AGENTS.md and docs/first-letters.md. Copy the template to MyFont-Regular.ufo, set the family name to
    "My Font" and the copyright to my name and this year, build it, and show me the glyph names it gives for
    กาน้ำ. Change nothing else.

**Check what I drew**

    I drew ก น า and the tone mark ้ in MyFont-Regular.ufo. Build it and render กาน้ำ and น้า with tools/show.py.
    Measure the stroke width of each of the three letters and tell me where they differ. Do not change any
    drawing.

**Place the marks**

    In MyFont-Regular.ufo the tone marks sit too far right over ก and น. Show me where the top anchors of the
    two letters are and where the sources in sources/ put theirs, propose new positions, and render before and
    after for ก่ ก้ น่ น้ at text size and large. Wait for my yes before you save.

**Find why a word sets wrongly**

    ปี่ looks wrong in MyFont-Regular.ttf: the tone mark touches the ป. Shape the word, tell me which glyphs
    the font chose and which rule of features/thai.fea should have acted, and show me the picture. Find the
    cause before you propose a fix.

**Look for collisions**

    Build MyFont-Regular.ufo and shape every string in tests/thai-regression.txt. List the ones where the ink
    of a mark touches a letter or another mark, worst first, with a picture of the three worst. Measure the
    outlines, not the boxes.

**Before I share it**

    Check MyFont-Regular.ufo as AGENTS.md says a change is checked. Tell me what you ran, what passed, what
    failed, and what you could not check. Do not mend anything yet.

## What to expect

An agent reads numbers well and shapes badly: it can tell you that a hook is 12 units longer than its
neighbours, and it cannot tell you that the letter looks heavy. Ask it to render what it changed and look
yourself, at the size the font will be read. When its report and the picture disagree, the picture is right.
