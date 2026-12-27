"""Make a clean font source (UFO) from a compiled font and its arrangement.

    python3 tools/clean_source.py FONT.ttf OUT.ufo [--mode full|template|teaching] [--keep LIST.txt] [--family NAME]
                                  [--arrangement GLYPHS.csv] [--style NAME] [--identity FILE.json]

The arrangement is structure/glyphs.csv (tools/arrange.py writes it). The source that comes out has:

  - the glyphs in the arrangement's order, under their readable names; the names a built font carries
    (uni0E01) are kept beside them, so a build gives standard names;
  - anchors with plain names instead of table numbers: top and bottom on every glyph a Thai mark may follow,
    _top or _bottom on the marks, and tone / _tone where a tone mark stands on an upper vowel;
  - kerning as a list of pairs; the feature code of features/thai.fea;
  - the vertical measures of the font it was read from.

Modes:
  full       every drawing, width, anchor and kerning pair of the font read. For checking (tools/compare.py).
  template   the slots only: no drawings, one placeholder width, placeholder anchors, no kerning. A font to fill in.
  teaching   the template, with the glyphs named in LIST.txt as they are in the font read.
"""
import argparse
import csv
import json
import os
import shutil

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.pointPen import AbstractPointPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SLOT_WIDTH = 600            # template: the width of a slot that is still to be drawn
SLOT_TONE = 230             # template: how far above an upper vowel a tone mark stands (a placeholder to set)


class Renaming(AbstractPointPen):
    """Passes a drawing on, with the components' glyph names changed to the clean ones."""

    def __init__(self, pen, names, placed=True):
        self.pen, self.names, self.placed = pen, names, placed

    def beginPath(self, identifier=None, **kw):
        self.pen.beginPath()

    def endPath(self):
        self.pen.endPath()

    def addPoint(self, pt, segmentType=None, smooth=False, name=None, identifier=None, **kw):
        self.pen.addPoint(pt, segmentType=segmentType, smooth=smooth, name=name)

    def addComponent(self, baseGlyphName, transformation, identifier=None, **kw):
        self.pen.addComponent(self.names[baseGlyphName], transformation if self.placed else (1, 0, 0, 1, 0, 0))


def subtables(font, lookup_type):
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if type(st).__name__ == lookup_type:
                yield st


def read_anchors(font, kind):
    """{source glyph: [(anchor name, x, y)]} from the font's mark tables. kind: {source glyph: its kind}."""
    out = {}
    add = lambda g, n, a: out.setdefault(g, []).append((n, a.XCoordinate, a.YCoordinate))
    for st in subtables(font, 'MarkBasePos'):
        classes = {}
        for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
            classes.setdefault(r.Class, []).append((g, r.MarkAnchor))
        for c, marks in classes.items():
            # a class of lower vowels hangs from bottom, every other class from top
            name = 'bottom' if all(kind.get(g) == 'mark below' for g, _ in marks) else 'top'
            for g, a in marks:
                add(g, '_' + name, a)
            for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                if r.BaseAnchor[c] is not None:
                    add(g, name, r.BaseAnchor[c])
    for st in subtables(font, 'MarkMarkPos'):
        for g, r in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord):
            add(g, '_tone', r.MarkAnchor)
        for g, r in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
            if r.Mark2Anchor[0] is not None:
                add(g, 'tone', r.Mark2Anchor[0])
    return out


def read_kerning(font):
    """{(first, second): value}. A pair found in two lookups gets both, as the font applies both."""
    out = {}
    for st in subtables(font, 'PairPos'):
        if st.Format != 1:
            raise SystemExit('class kerning is not read by this script yet')
        for first, ps in zip(st.Coverage.glyphs, st.PairSet):
            for rec in ps.PairValueRecord:
                v = rec.Value1.XAdvance if rec.Value1 else 0
                if v:
                    out[(first, rec.SecondGlyph)] = out.get((first, rec.SecondGlyph), 0) + v
    return out


def top_of(gs, name, low=False):
    bp = BoundsPen(gs)
    gs[name].draw(bp)
    return round(bp.bounds[1] if low else bp.bounds[3]) if bp.bounds else 0


def make(src, out, mode='full', keep=(), family=None, arrangement=None, style=None, identity=None):
    font = TTFont(src)
    rows = list(csv.DictReader(open(arrangement or os.path.join(ROOT, 'structure', 'glyphs.csv'), encoding='utf-8')))
    names = {r['source_name']: r['name'] for r in rows}
    kind = {r['source_name']: r['kind'] for r in rows}
    gs, hmtx, cmap = font.getGlyphSet(), font['hmtx'], font.getBestCmap()
    anchors, kerning = read_anchors(font, kind), read_kerning(font)
    real = lambda r: mode == 'full' or (mode == 'teaching' and r['name'] in keep)
    ufo = ufoLib2.Font()
    for r in rows:
        s = r['source_name']
        g = ufo.newGlyph(r['name'])
        if r['unicode']:
            g.unicodes = [int(r['unicode'][2:], 16)]
        mark = r['kind'].startswith('mark')
        composite = r['kind'] == 'composite'
        if real(r) or composite:
            # a composite is structure: its parts are named in every mode, and placed only where the glyph is real
            gs[s].drawPoints(Renaming(g.getPointPen(), names, placed=real(r)))
        if real(r):
            g.width = hmtx[s][0]
            for n, x, y in anchors.get(s, []):
                g.appendAnchor(dict(name=n, x=x, y=y))
        else:
            g.width = 0 if mark else (hmtx[s][0] if r['kind'] == 'space' else SLOT_WIDTH)
            for n, x, y in anchors.get(s, []):
                slot = dict(top=(g.width, 0), bottom=(g.width, 0), _top=(0, 0), _bottom=(0, 0), _tone=(0, 0), tone=(0, SLOT_TONE))[n]
                g.appendAnchor(dict(name=n, x=slot[0], y=slot[1]))
    for (a, b), v in kerning.items():
        if a in names and b in names and (mode == 'full' or (mode == 'teaching' and names[a] in keep and names[b] in keep)):
            ufo.kerning[(names[a], names[b])] = v
    ufo.lib['public.glyphOrder'] = [r['name'] for r in rows]
    ufo.lib['public.postscriptNames'] = {r['name']: r['production_name'] for r in rows if r['name'] != r['production_name']}
    gdef = font['GDEF'].table.GlyphClassDef.classDefs if 'GDEF' in font and font['GDEF'].table.GlyphClassDef else {}
    cats = {1: 'base', 2: 'ligature', 3: 'mark', 4: 'component'}
    ufo.lib['public.openTypeCategories'] = {names[g]: cats[c] for g, c in gdef.items() if g in names and c in cats}
    ufo.features.text = open(os.path.join(ROOT, 'features', 'thai.fea'), encoding='utf-8').read()
    i, os2, hhea, name = ufo.info, font['OS/2'], font['hhea'], font['name']
    i.familyName = family or name.getDebugName(16) or name.getDebugName(1)
    i.styleName = style or name.getDebugName(17) or name.getDebugName(2)
    i.unitsPerEm = font['head'].unitsPerEm
    i.xHeight, i.capHeight = os2.sxHeight, os2.sCapHeight
    i.ascender, i.descender = top_of(gs, cmap[ord('d')]), top_of(gs, cmap[ord('p')], low=True)
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = os2.usWinAscent, os2.usWinDescent
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = hhea.ascent, hhea.descent, hhea.lineGap
    i.openTypeOS2WeightClass = os2.usWeightClass
    # whose it is and under which licence: carried over as the font read states them
    for field, nid in (('copyright', 0), ('trademark', 7), ('openTypeNameDesigner', 9), ('openTypeNameDesignerURL', 12),
                       ('openTypeNameLicense', 13), ('openTypeNameLicenseURL', 14)):
        if name.getDebugName(nid):
            setattr(i, field, name.getDebugName(nid))
    rev = '%.3f' % font['head'].fontRevision
    i.versionMajor, i.versionMinor = int(rev.split('.')[0]), int(rev.split('.')[1])
    # ... unless the source is to state its own: an identity file gives the name records to use instead
    for field, value in (json.load(open(identity, encoding='utf-8')) if identity else {}).items():
        setattr(i, field, value)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    ufo.save(out)
    return ufo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('font'); ap.add_argument('out')
    ap.add_argument('--mode', default='full', choices=('full', 'template', 'teaching'))
    ap.add_argument('--keep'); ap.add_argument('--family')
    ap.add_argument('--arrangement', help='the glyphs.csv to follow (default: structure/glyphs.csv)')
    ap.add_argument('--style', help='the style name, for example Light')
    ap.add_argument('--identity', help='a JSON file of name records for the source: copyright, licence, version')
    a = ap.parse_args()
    keep = set(open(a.keep, encoding='utf-8').read().split()) if a.keep else set()
    ufo = make(a.font, a.out, a.mode, keep, a.family, a.arrangement, a.style, a.identity)
    drawn = sum(1 for g in ufo if len(g.contours))
    print('%s  glyphs %d  with a drawing %d  composites %d  kerning pairs %d' % (a.out, len(ufo), drawn, sum(1 for g in ufo if g.components), len(ufo.kerning)))


if __name__ == '__main__':
    main()
