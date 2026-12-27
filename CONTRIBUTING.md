# Contributing to OpenEkkamai

OpenEkkamai is a template for people who want to draw a Thai + Latin typeface. Anything that makes the first
steps clearer or the structure more complete is welcome.

## What is wanted

- **Gaps in the arrangement.** A glyph a Thai + Latin text font needs and `structure/glyphs.csv` does not
  have. [ROADMAP.md](ROADMAP.md) names the sets that are planned.
- **Shaping cases the six rules miss.** A word that a font built from the template sets wrongly. Give the
  word, what you expected and what you got; `tools/show.py` makes the picture.
- **The guides for font editors.** [docs/editors/](docs/editors/README.md) has a page each for FontLab, Glyphs,
  FontForge and RoboFont. Only the FontForge page rests on a trial: if you use one of the others, try its
  steps and correct what is wrong. A page for another editor is welcome too.
- **Thai translations** of the documents in `docs/` and of `structure/README.md`.
- **Clearer words.** A step in the documents that lost you.
- **Faults in the tools.**

## What is not taken here

The drawings of the two fonts follow Ekkamai Vibe, so changes to their outlines are not merged. A fault you
find in them is welcome as an issue.

## How

For a small fix, open a pull request. For anything larger, open an issue first so the work is not wasted.

Before a pull request, run what your change touches:

    pip install -r requirements.txt
    python3 tools/build.py template/OpenEkkamai-Template.ufo /tmp/template.ttf      # the template still builds
    python3 tools/build.py sources/OpenEkkamai-Regular.ufo /tmp/regular.ttf         # after a change to a source
    python3 tools/compare.py fonts/OpenEkkamai-Regular.ttf /tmp/regular.ttf         # and it still sets text the same
    python3 tools/demo_data.py                                                      # after a change to a font
    python3 -m unittest discover -s tests                                           # after a change to a tool
    python3 tools/qa.py                                                             # the checks every push runs

[Building and checking](docs/building.md) explains each of them.

Say in the pull request what you ran and what it printed.

## Licence of what you give

Your contribution goes under the licence of the part it changes: the MIT License for the template, the feature
code and the tools, the SIL Open Font License for the fonts and their sources, Creative Commons Attribution 4.0
for the texts and tables.

## Made a font with it?

Open an issue and show it. That is the best news this project can get.
