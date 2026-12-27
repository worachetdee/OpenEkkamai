# The arrangement

`glyphs.csv` lists every glyph a Thai + Latin text font of this size needs, in the order the font holds them.
It was read from Ekkamai Vibe 2.101 with `tools/arrange.py`.

## The groups

| # | Group | Glyphs | What it holds |
|---|---|---|---|
| 1 | technical | 4 | The missing-glyph box, the space, the no-break space, the dotted circle |
| 2 | latin-uppercase | 26 | A to Z |
| 3 | latin-lowercase | 27 | a to z and the dotless i that accents sit on |
| 4 | latin-accents | 9 | The accents, drawn once and reused |
| 5 | latin-uppercase-accented | 29 | Each built from a capital and an accent |
| 6 | latin-lowercase-accented | 29 | Each built from a small letter and an accent |
| 7 | figures | 17 | 0 to 9, superior figures, fractions |
| 8 | punctuation | 33 | Points, quotes, dashes, brackets |
| 9 | symbols | 27 | Currency, mathematics, other signs |
| 10 | thai-consonants | 46 | The 44 consonants, and ฤ ฦ which stand like consonants |
| 11 | thai-vowels-leading | 5 | เ แ โ ใ ไ, written before their consonant |
| 12 | thai-vowels-following | 4 | ะ า ำ ๅ, written after it |
| 13 | thai-marks-above | 8 | Vowels and signs above the consonant |
| 14 | thai-marks-below | 3 | Vowels below the consonant |
| 15 | thai-tone-marks | 5 | The four tone marks and the cancellation mark |
| 16 | thai-signs | 6 | ฯ ๆ ฿ ๏ ๚ ๛ |
| 17 | thai-figures | 10 | ๐ to ๙ |
| 18 | thai-helpers | 26 | Second forms that shaping swaps in |

Inside a group the order is the order of Unicode.

## The columns

| Column | Meaning |
|---|---|
| `order` | Position in the font |
| `group` | One of the 18 groups |
| `name` | The readable name, used in the source and in the feature code |
| `production_name` | The name a built font carries (`uni0E01`) |
| `unicode`, `character` | The code point and the character. Empty for a helper: helpers are never typed |
| `kind` | `drawn`, `composite` (built from parts), `mark above`, `mark below`, `space`, or `empty` (a slot with nothing drawn yet) |
| `note` | The parts of a composite, or what a helper is for |
| `source_name` | The glyph's name in the font the arrangement was read from |

## Names

Thai names come straight from the Unicode character names: THAI CHARACTER KO KAI is `koKai-thai`,
THAI CHARACTER SARA AM is `saraAm-thai`, THAI DIGIT ONE is `one-thai`. Latin glyphs keep the standard names
(`A`, `eacute`, `quotedblleft`). A helper has its parent's name and a suffix: `poPla-thai` has none, but
`maiEk-thai.narrow` is the form of ่ that follows it.

## The helpers

Thai needs glyphs that no key types. Each one is a second form of a glyph, swapped in by the shaping rules in
`features/thai.fea`.

| Suffix | Glyphs | Why it exists |
|---|---|---|
| `.less` | ญ ฐ | The letter without its lower part. A lower vowel takes that place: ญ + ู |
| `.short` | ฬ | The letter with its tail cut short, so an upper mark has room: ฬ + ี |
| `.am` | ํ | The ring of ำ. Sara am is taken apart into this ring and า, so a tone mark can stand on the ring: น้ำ |
| `.narrow` | ั ิ ี ึ ื ็ ํ ่ ้ ๊ ๋ ์ | The mark set further left, clear of the tall stroke of ป ฝ ฟ: ปั้น |
| `.back` | ั ็ ้ ๊ ๋ ์ ํ | The mark set back from a tall leading vowel that follows (ใ ไ โ): ได้ใจ |
| `.low` | ุ ู ฺ | The lower vowel set lower, under ฎ ฏ ฤ ฦ whose own stroke goes below the line: ฎุ |

## How the marks are placed

The marks have no width. Each is drawn to the left of its own origin, where it should stand over the letter
before it. Anchors then fine-tune that:

| Anchor | On | Meaning |
|---|---|---|
| `top`, `bottom` | Every glyph a mark may follow | Where a mark above or below hangs. In Ekkamai Vibe this is the glyph's right edge on the baseline, moved in for a few letters (ก ย) |
| `_top`, `_bottom` | The marks | The point of the mark that goes onto `top` or `bottom` |
| `tone` | The upper vowels and the ring | Where a tone mark stands when it sits on top of them: one step higher |
| `_tone` | The tone marks | The point of the tone mark that goes onto `tone` |

The build writes the `mark` and `mkmk` features from these anchors. Nothing about placement is written by hand.

## What was cleaned out

`cleaned-out.csv` lists what the font held and a clean source should not: 9 glyphs with no code point that
nothing referred to (build leftovers and empty doubles), and 2 code points that pointed at the wrong glyph
(Ī and ī showed © and ®).

Three Thai slots were in the arrangement and empty in the font it was read from: ๎ ๚ ๛. They are drawn since
version 1.001, which also added the slots for Ī, ī and ™.
