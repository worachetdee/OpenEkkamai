# Thai shaping in five rules

A Thai font does not show exactly what is typed. Before the marks are placed, the font swaps some glyphs for a
second form. This family needs five such rules. They are written in `features/thai.fea`; here each is shown on
a word. Every example below is what HarfBuzz gives with the template in this repository.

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

## 5. Upper marks step aside for a tall stroke

| Typed | Drawn |
|---|---|
| ป ั ้ น | `poPla-thai` `maiHanakat-thai.narrow` `maiTho-thai.narrow` `noNu-thai` |
| ป ุ ่ | `poPla-thai` `saraU-thai` `maiEk-thai.narrow` |

After ป ฝ ฟ every upper mark takes its `.narrow` form: the first mark, the mark on top of it, and a mark that
comes after a lower vowel.

## Then the marks are placed

Only after these swaps do the anchors place each mark (`structure/README.md`). A tone mark over a bare consonant
sits low; the same tone mark over an upper vowel is lifted onto the vowel's `tone` anchor.

## Words to test with

These fourteen words were the standing collision test for Ekkamai Vibe. Between them they use every rule above.

    ปั้น ปั๊ม ป์ ฟื้น ญี่ปุ่น ฐู ฎุ ฤๅษี น้ำ ขั้น ทำ ปี่ ฝั่ง ผู้ใหญ่

Set them at every weight and width you make. Then prove the test can fail: put a wide mark over ป on purpose
and see that you notice.
