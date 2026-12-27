# Thai shaping in six rules

A Thai font does not show exactly what is typed. Between the keys and the line the font does two different
things, in this order:

1. **Substitution.** It swaps one form of a glyph for another, by what stands next to it. This family needs
   six such rules. They are the `ccmp` feature, written by hand in `features/thai.fea`.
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

Set them at every weight and width you make. Then prove the test can fail: put a wide mark over ป on purpose
and see that you notice.
