# Roadmap

OpenEkkamai today is Thai + Latin: 307 glyphs, five shaping rules, an empty template and two open fonts.
This is where it is meant to grow, nearest first. Nothing here has a date, and each step says what it needs.
Help with any of them is welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## 1. Pinyin: near

Chinese written in Latin letters needs the vowels with the four tone marks: ā á ǎ à, ē é ě è, ī í ǐ ì,
ō ó ǒ ò, ū ú ǔ ù, ǖ ǘ ǚ ǜ, in capitals too.

- **What it adds:** 28 glyphs. The other 22 are already in the arrangement.
- **How:** each is a letter the template has, with an accent the template has (macron, caron, acute, grave,
  dieresis). No new shaping rule.
- **It also closes a known gap:** Ī and ī.
- **State:** not started.

## 2. Japanese kana: next

Hiragana and katakana, with their small forms, voiced forms and Japanese punctuation: about 190 glyphs.

- **What the template has to learn first:** glyphs that all stand on one square, text set from top to bottom
  (vertical forms and vertical measures), and how kana sit beside Latin and Thai on one line.
- **What comes first:** the arrangement, the empty slots and a document on those three points. Drawings for
  the two open fonts are a later question.
- **State:** not started.

## 3. Kanji: far, and small first

Kanji are a different kind of work. There are no shaping rules to write; there are thousands of drawings,
built from parts that repeat. A complete kanji font is not planned here.

- **What is planned:** an arrangement to start from (the 80 kanji of the first school year, then the 1,026
  taught in primary school), and a written way to build kanji from shared parts, so a maker can begin with
  a small set and grow it.
- **What is not promised:** coverage of the 2,136 kanji in general use, or any set a Japanese text font
  needs.
- **State:** not started.

## Also open

- A guide for each font editor: FontForge, Glyphs, RoboFont, FontLab.
- Thai translations of the documents.
- A second weight in the template, to show how a family is made.
