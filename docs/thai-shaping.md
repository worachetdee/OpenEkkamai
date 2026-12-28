# Thai shaping in six rules

A Thai font does not show exactly what is typed. Between the keys and the line the font does two different
things, in this order:

1. **Substitution.** It swaps one form of a glyph for another, by what stands next to it. This family needs
   six such rules. They are the `ccmp` feature, written by hand in `features/thai.fea`. Two more rules in the
   same file correct what is often typed wrongly. They are a feature of their own, `calt`, so that they can
   be switched off; they follow the six below.
2. **Positioning.** It puts the marks in place: each mark goes onto an anchor of the glyph it follows. These are
   the `mark` and `mkmk` features. Nobody writes them by hand: the build writes them from the anchors in the
   source (`structure/README.md`).

A rule changes which glyph is drawn. An anchor changes where a mark is drawn. The six rules come first, each
shown here on a word; the placing follows after them. Every example below is what HarfBuzz gives with the two
fonts in this repository, and with a font built from the template.

`tools/show.py` prints the glyphs a word was set with, so you can tell the two apart yourself. A swap shows as
another name. Positioning never changes a name: it shows only in the picture. The script prints the names a
built font carries (`uni0E2C.short`); this page uses the readable names of the source (`loChula-thai.short`),
and `structure/glyphs.csv` lists the two side by side.

## 1. Sara am is taken apart

ำ is one key, but it is a ring above and an า beside. A tone mark belongs on the ring, although it is typed
before the ำ.

| Typed | Drawn |
|---|---|
| น ้ ำ | `noNu-thai` `nikhahit-thai.am` `maiTho-thai` `saraAa-thai` |

The font puts the ring first, the tone mark on it, then า. Many shaping engines take ำ apart themselves before
they ask the font, so the rule also accepts a ring and า that arrive already separate.

## 2. ญ and ฐ give up their lower part

| Typed | Drawn |
|---|---|
| ญ ู | `yoYing-thai.less` `saraUu-thai` |
| ฐ ู | `thoThan-thai.less` `saraUu-thai` |

The lower vowel stands where the letter's lower part was.

## 3. A lower vowel under a letter that goes below the line

| Typed | Drawn |
|---|---|
| ฎ ุ | `doChada-thai` `saraU-thai.low` |

ฎ ฏ ฤ ฦ keep their shape, and the vowel is set lower.

## 4. ฬ makes room for an upper mark

| Typed | Drawn |
|---|---|
| ฬ ี | `loChula-thai.short` `saraIi-thai` |
| น า ฬ ิ ก า | `noNu-thai` `saraAa-thai` `loChula-thai.short` `saraI-thai` `koKai-thai` `saraAa-thai` |
| ก ี ฬ า | `koKai-thai` `saraIi-thai` `loChula-thai` `saraAa-thai` |

The tail of ฬ rises above the letter at its right, where an upper mark has to sit. When an upper mark follows,
ฬ takes its `.short` form, with the tail ending at the height of the letter. In นาฬิกา the ิ follows ฬ, so the
tail is cut short. In กีฬา the ี belongs to ก and nothing sits over ฬ: it keeps its whole tail.

The rule looks only at what follows ฬ. Any upper vowel or sign counts, a tone mark too (ฬ ่), and the ring of
ำ (ฬ ำ). A lower vowel may stand between (ฬ ุ ่). A lower vowel alone (ฬ ุ) or an า (ฬ า) changes nothing.

## 5. Upper marks step aside for a tall stroke

| Typed | Drawn |
|---|---|
| ป ั ้ น | `poPla-thai` `maiHanakat-thai.narrow` `maiTho-thai.narrow` `noNu-thai` |
| ป ุ ่ | `poPla-thai` `saraU-thai` `maiEk-thai.narrow` |

After ป ฝ ฟ every upper mark takes its `.narrow` form: the first mark, the mark on top of it, and a mark that
comes after a lower vowel.

## 6. A wide upper mark steps back from ใ ไ โ

| Typed | Drawn |
|---|---|
| ไ ด ้ ใ จ | `saraAiMaimalai-thai` `doDek-thai` `maiTho-thai.back` `saraAiMaimuan-thai` `choChan-thai` |
| ก ั ้ โ | `koKai-thai` `maiHanakat-thai.back` `maiTho-thai.back` `saraO-thai` |
| ป ้ ใ | `poPla-thai` `maiTho-thai.narrow` `saraAiMaimuan-thai` |
| ไ ด ้ เ | `saraAiMaimalai-thai` `doDek-thai` `maiTho-thai` `saraE-thai` |

ใ ไ โ belong to the next syllable, but they are written before its consonant, and they are taller than a
letter: their top stands just where a wide mark over the letter before them ends. Seven marks reach that far:
ั ็ ้ ๊ ๋ ์ ํ. Before ใ ไ โ each takes its `.back` form, the same drawing set a little to the left. How far is
the font's own measure: each `.back` glyph is drawn where it clears the vowel.

A tone mark on such a mark moves with it (ก ั ้ โ). After ป ฝ ฟ the mark is already further left by rule 5 and
stays as it is. Before เ and แ, which are no taller than a letter, nothing changes. ่ and the upper vowels
ิ ี ึ ื end within the letter and have no `.back` form.

## Two typing corrections

A second feature, `calt`, holds two rules of another kind. They shape nothing: where a word is often typed wrongly,
they show what was meant. Only what is shown changes. The text stays as typed, so copying it, searching it and
checking its spelling still meet what was typed.

### 7. เ typed twice is shown as แ

| Typed | Drawn |
|---|---|
| เ เ ม ่ | `saraAe-thai` `moMa-thai` `maiEk-thai` |
| แ ม ่ | `saraAe-thai` `moMa-thai` `maiEk-thai` |

แ is one key, and two เ look almost like it on a screen, so the two are often typed in its place. No Thai word
holds two เ in a row, so this rule has no exception. What is drawn is the font's own แ: the same glyph, width
and kerning as a typed แ. Of three เ in a row the first two become the แ. The rule stands first in the
feature, so every rule after it meets the แ.

### 8. นะ‌ค่ะ is shown as นะคะ

| Typed | Drawn |
|---|---|
| น ะ ค ่ ะ | `noNu-thai` `saraA-thai` `khoKhwai-thai` `saraA-thai` |
| ช น ะ ค ่ ะ | `choChang-thai` `noNu-thai` `saraA-thai` `khoKhwai-thai` `maiEk-thai` `saraA-thai` |

After the particle นะ the polite word is คะ, without a tone mark; ค่ะ ends a plain statement. The rule takes
the ่ off the ค when น ะ stand before it and ะ after it.

But many words only end in the letters นะ, and after those the ่ is right: ทีมเราชนะค่ะ, บ้านอยู่แจ้งวัฒนะค่ะ,
เป็นยานพาหนะค่ะ. A font cannot know words. It can read the letters before the นะ, and they tell the two apart
almost always.

**The pattern.** The particle starts after a finished word. In 19,006 uses of the particle in real text
(นะคะ, นะครับ and their kin, in reviews and social posts), what stands before it is a vowel, a tone mark, ๆ or
์ in a third of them, a space in 1 of 20, and otherwise a letter a Thai word usually ends on: ย น ง ว ก ด ม
บ ร alone make up more than half of all uses. The words that end in นะ are another kind. Nearly all are Pali and Sanskrit, and
before their นะ stands what the particle almost never follows:

| Before นะ | Why it is a word | Words |
|---|---|---|
| เ แ โ | The vowel is written before the น: one syllable, not a particle | แนะ ชี้แนะ เสนอแนะ |
| ช ห ฒ ธ ฑ ฆ | Thai words do not end on these letters, or hardly ever | ชนะ พยัญชนะ ภาชนะ พาหนะ ยานพาหนะ วัฒนะ ธนะ |
| Two letters of a Pali or Sanskrit stem | รรถ รรศ ญจ ัศ ัต ีว ายต and others | สมรรถนะ ทรรศนะ ทัศนะ รัตนะ ปฏิชีวนะ อายตนะ |
| The end of a known word | The rest, each by its last letters | สถานะ ฐานะ หายนะ อาสนะ เสนาสนะ วจนะ ความมานะ มุมานะ |

The rule is this table as a list of 115 endings in `features/thai.fea`, and the first that fits decides.
Four common words that end like one of them are named first, so that the particle after them is still
corrected: ตรวจ, สำรวจ and ตำรวจ (they end like วจนะ), พุธ and โกรธ (they end on ธ).

**The four checks, in order.** The rule only starts at the five characters น ะ ค ่ ะ in a row. With anything
between them (a space, a ่ on the น, a zero-width non-joiner), or with า in place of the last ะ, nothing
happens. Then it reads the letters before the น, and the first check that fits decides:

| | The letters before นะ | The ่ | Examples |
|---|---|---|---|
| 1 | The end of a common word that checks 2 and 3 would take for a word on นะ: ตรวจ, ำรวจ (สำรวจ, ตำรวจ), ุธ (พุธ), กรธ (โกรธ) | Taken off | ตรวจนะค่ะ, วันพุธนะค่ะ |
| 2 | One of nine single letters: ฆ ช ฑ ฒ ธ ห เ แ โ | Stays | ชนะค่ะ, พาหนะค่ะ, แนะค่ะ |
| 3 | One of 106 longer endings: 44 of two characters, 41 of three, 17 of four, 4 of five | Stays | สถานะค่ะ, ทัศนะค่ะ, สมรรถนะค่ะ, ความมานะค่ะ |
| 4 | Anything else | Taken off | ขอบคุณนะค่ะ, เข้าใจนะค่ะ |

Checks 2 and 3 are the 115 endings. A longer ending is only there because a shorter one would have caught
the particle too often: ถา is enough for สถานะ, and ความมานะ needs all of วามมา, since มา alone is a common
word before the particle.

**How the list was found.** Every word that ends in นะ was taken from four word lists (the Royal Institute
list, the Thai word list and the Volubilis list as PyThaiNLP holds them, and the LibreOffice Thai
dictionary): 308 words, without the entries that are a word and the particle. For each, the shortest ending
was taken that the particle does not follow in real text. An ending was only taken when what it protects
weighs more than what it costs: a wrong correction was counted three times as heavy as a missed one, and no
single ending may cost more than 0.15 % of the corrections. The list was then read through by hand.

**What it comes to.** Counted on the same lists and texts:

| | |
|---|---|
| Uses of the particle that would be corrected | 18,997 of 19,006 (99.95 %) |
| Dictionary words that keep their ค่ะ | 279 of 308 |
| Family and given names ending in นะ that keep it (not used to make the list) | 48 of 66 |

**The limits.** They are of two kinds, and both come from Thai itself, where a letter row can be read two ways.

- A word that is also a common word followed by the particle is corrected: มานะค่ะ is taken for มา and นะคะ,
  so มานะ on its own, the name included, loses its ่. Its compounds keep it (ความมานะ, มุมานะ). The same
  holds for 28 more dictionary words, nearly all of them rare (หานะ, อานะ, สานะ, เลนะ, แกนะ and others).
- A name that ends in a vowel and นะ cannot be told from a word and the particle. Japanese names are the
  usual case: ฮานะค่ะ, ยูนะค่ะ, รินะค่ะ lose the ่. ฮิรางานะ and คาตาคานะ are in the list.
- The other way round, the particle after a word that ends like a protected one stays as typed: หายนะค่ะ
  typed for หาย and นะคะ, or a word on ช followed by a mistyped นะค่ะ.

Nothing else is touched: น่ะค่ะ, นะค่า, นะ ค่ะ with a space, and ค่ะ on its own stay as typed.

**The check.** `tests/na-kha-keep.txt` holds 210 of the words, and `tests/na-kha-correct.txt` 59 phrases with
the particle. `tools/qa.py` (check `typing`) fails when a word loses its ่ or a phrase keeps it. To add a
word, add it to the first file, run the check, and if it fails add the word's last letters to the rule.

### The `calt` feature: how to switch them off

A font file holds its rules in groups called features, and a program decides which features it applies.
This family uses two for swapping glyphs:

| Feature | What is in it | Who decides |
|---|---|---|
| `ccmp` (glyph composition and decomposition) | The six shaping rules | Nobody: a program applies it always, and offers no switch. Thai is not readable without it |
| `calt` (contextual alternates) | The two typing corrections | The writer: it is on unless it is switched off |

The corrections are in `calt` for one reason. A shaping rule is never wrong: ำ after a tone mark is always
drawn the same way. A typing correction is a guess about what the writer meant, and the rule for นะค่ะ has
known misses (see the limits above). A rule that can be wrong needs a switch, and `ccmp` has none.

**With `calt` on**, which is how a font is used when nothing is set: เเม่ is shown as แม่, and ขอบคุณนะค่ะ as
ขอบคุณนะคะ.

**With `calt` off**, the text is shown as typed: two เ, and the ่ on the ค. The six shaping rules are in `ccmp`
and do not lean on `calt`: น้ำ, ปี่ and ผู้ใหญ่ are set the same either way.

| Where | How to switch the corrections off |
|---|---|
| A web page | `font-feature-settings: "calt" 0;` or `font-variant-ligatures: no-contextual;` on the text |
| A layout or design program | The setting named contextual alternates, among the OpenType settings of the text |
| One place in a text | A zero-width non-joiner (U+200C) between the two เ, or between นะ and ค่ะ |

On a web page, for the whole page or for one element:

    body      { font-feature-settings: "calt" 0; }
    .as-typed { font-variant-ligatures: no-contextual; }

**Where it was tried.** With HarfBuzz (the engine of Chrome, Firefox, Android and LibreOffice), with macOS
(CoreText) and on a browser page in WebKit and in Chromium: the corrections are made when nothing is set, they are gone with
`calt` off, and the two engines set every test word the same in both states.

**Where it was not tried.** Windows programs. Two things are known about them without a trial. Microsoft's
description of Thai shaping names `ccmp` and not `calt`. And Word has contextual alternates as a setting of
its own (the font dialog, under the advanced settings), which is off until it is ticked. A program that does
not apply `calt` shows the text as typed, as every other font does. Nothing else changes there: the shaping
does not need `calt`.

**The order does not matter.** The two rules give the same result whichever of the two features a program
runs first. Where a line of the rule reads a glyph that a shaping rule may already have swapped (the ring of
a ำ taken apart, a ั set further left after ป), it names both forms.

**The check.** `tools/qa.py` (check `typing`) shapes with `calt` off as well: every correction must then be
gone, and every test word that holds neither mistake must be set exactly as with `calt` on.

### To leave them out of your own font

Take the lookups `e_twice`, `na_kha` and `without_mai_ek` and the feature `calt` out of `features/thai.fea`,
and copy the file into your source. The six shaping rules do not lean on them.

## Then the marks are placed

This is the second thing the font does, and it is positioning, not substitution: no glyph is swapped. Only
after the six rules do the anchors place each mark (`structure/README.md`).

| Typed | Drawn | Where the tone mark sits |
|---|---|---|
| ก ่ | `koKai-thai` `maiEk-thai` | On the `top` anchor of ก: low, just over the letter |
| ก ี ่ | `koKai-thai` `saraIi-thai` `maiEk-thai` | On the `tone` anchor of ี: lifted above the vowel |

The tone mark is the same glyph in both lines. Only its place differs. Compare rule 5, where the glyph itself
changes (`maiEk-thai` becomes `maiEk-thai.narrow`).

The two work together. A form that a rule swaps in has anchors of its own, so the marks that follow are placed
by the new form: the ี of ฬี hangs on the `top` anchor of `loChula-thai.short`, not on that of `loChula-thai`.

## Words to test with

These fourteen words were the standing collision test for Ekkamai Vibe. Between them they use rules 1, 2, 3,
5 and 6 (the ้ of ผู้ใหญ่ stands before ใ), and the placing of a tone mark over an upper vowel.

    ปั้น ปั๊ม ป์ ฟื้น ญี่ปุ่น ฐู ฎุ ฤๅษี น้ำ ขั้น ทำ ปี่ ฝั่ง ผู้ใหญ่

None of them holds a ฬ. For rule 4, add these three: the first two take the short tail, the third keeps the
whole one.

    ฬี นาฬิกา กีฬา

For the two typing corrections: the first three are shown corrected, the last two keep the ่ that was typed.

    เเม่ นะค่ะ ขอบคุณนะค่ะ ชนะค่ะ ยานพาหนะค่ะ

Set them at every weight and width you make. Then prove the test can fail: put a wide mark over ป on purpose
and see that you notice.
