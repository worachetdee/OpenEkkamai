# Roadmap

OpenEkkamai today is Thai + Latin: 317 glyphs, six shaping rules, two typing corrections, an empty template
and two open fonts.
This is where it is meant to grow, nearest first. Nothing here has a date, and each step says what it needs.
Help with any of them is welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## The versions

Correctness comes before new scripts. The order:

| Version | What it is for |
|---|---|
| 1.001 | Critical corrections and a safe build. [CHANGELOG.md](CHANGELOG.md) |
| 1.002 | Two typing corrections: เ typed twice shown as แ, นะค่ะ shown as นะคะ |
| 1.010 | Thai design refinement and the line measures |
| 1.020 | The Latin Core set and complete kerning |
| 1.030 | A better start for contributors, and releases made by the build |
| 1.100 | Pinyin and extended Latin |
| 1.200 | Japanese kana and punctuation |
| 2.000 | A first set of kanji and Chinese characters |

The fonts cover Google Fonts' Latin Kernel set in full (116 of 116) and 185 of the 319 characters of its Latin
Core set; 1.020 is to close that.

## 1. Pinyin (version 1.100)

Chinese written in Latin letters needs the vowels with the four tone marks: ā á ǎ à, ē é ě è, ī í ǐ ì,
ō ó ǒ ò, ū ú ǔ ù, ǖ ǘ ǚ ǜ, in capitals too.

- **What it adds:** 26 glyphs. The other 24 are already in the arrangement.
- **How:** each is a letter the template has, with an accent the template has (macron, caron, acute, grave,
  dieresis). No new shaping rule.
- **State:** not started.

## 2. Japanese kana (version 1.200)

Hiragana and katakana, with their small forms, voiced forms and Japanese punctuation: about 190 glyphs.

- **What the template has to learn first:** glyphs that all stand on one square, text set from top to bottom
  (vertical forms and vertical measures), and how kana sit beside Latin and Thai on one line.
- **What comes first:** the arrangement, the empty slots and a document on those three points. Drawings for
  the two open fonts are a later question.
- **State:** not started.

## 3. Han characters, for Japanese kanji and for Chinese (version 2.000): far, and small first

Kanji and Chinese characters are a different kind of work. There are no shaping rules to write; there are
thousands of drawings, built from parts that repeat. A complete font for Japanese or for Chinese is not
planned here.

- **What the two share:** most of the characters, on the same code points. Many are drawn a little
  differently in Japan, mainland China, Taiwan and Hong Kong, so the template has to say which region's form
  a slot holds, and how a font offers more than one.
- **What is planned:** a written way to build characters from shared parts, and an arrangement to start
  small and grow:
  - Japanese: the 80 kanji of the first school year, then the 1,026 taught in primary school.
  - Chinese: a first few hundred of the most used characters, then towards the 3,500 of level one of
    China's Table of General Standard Chinese Characters. Simplified first; Traditional after it.
- **What is not promised:** the 2,136 kanji in general use in Japan, the 8,105 characters of China's
  general standard table, or any set a Japanese or Chinese text font needs.
- **State:** not started.

## Also open

- A guide for each font editor: FontForge, Glyphs, RoboFont, FontLab.
- Thai translations of the documents.
- A second weight in the template, to show how a family is made.
