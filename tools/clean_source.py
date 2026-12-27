"""Make a clean font source (UFO) from a compiled font and its arrangement.

    python3 tools/clean_source.py FONT.ttf OUT.ufo [--mode full|template|teaching] [--keep LIST.txt] [--family NAME]
                                  [--arrangement GLYPHS.csv] [--style NAME] [--identity FILE.json] [--overwrite]

The font read may be the original (its glyphs under the names of the arrangement's source_name column) or a
font built from a clean source (its glyphs under production names such as uni0E01). Each row of the arrangement
finds its glyph by name first, and by code point when no name fits.

An output that already exists is left alone, and the script stops, unless --overwrite is given. With
--overwrite the new source is first written in full beside the old one, and only then put in its place.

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
import sys
import tempfile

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
    # one order in every source, however the font read arranged its tables
    order = ('top', 'bottom', '_top', '_bottom', '_tone', 'tone')
    return {g: sorted(a, key=lambda n: order.index(n[0])) for g, a in out.items()}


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


def find_glyphs(font, rows):
    """{row's readable name: the glyph of the font that fills that row}.

    A row finds its glyph by name: the name the original font used (source_name), then the name a built font
    carries (production_name), then the readable name itself. A row still without a glyph takes the glyph its
    code point is mapped to, unless that glyph already belongs to another row: the original mapped two code
    points to the wrong glyph (structure/cleaned-out.csv), and such a mapping must not be followed.
    """
    order, cmap = set(font.getGlyphOrder()), font.getBestCmap()
    found, taken = {}, set()
    for column in ('source_name', 'production_name', 'name'):
        for r in rows:
            g = r.get(column)
            if r['name'] not in found and g and g in order and g not in taken:
                found[r['name']] = g
                taken.add(g)
    for r in rows:
        if r['name'] not in found and r['unicode']:
            g = cmap.get(int(r['unicode'][2:], 16))
            if g and g not in taken:
                found[r['name']] = g
                taken.add(g)
    # a code point that leads to another glyph than the one found by name is worth a line: one of the two is wrong
    for r in rows:
        if r['name'] in found and r['unicode']:
            g = cmap.get(int(r['unicode'][2:], 16))
            if g and g != found[r['name']]:
                print('note: %s is mapped to %s in the font read; the row %s takes the glyph %s'
                      % (r['unicode'], g, r['name'], found[r['name']]), file=sys.stderr)
    missing = [r['name'] for r in rows if r['name'] not in found]
    if missing:
        raise SystemExit('the font has no glyph for %d row(s) of the arrangement: %s' % (len(missing), ' '.join(missing)))
    return found


def is_ufo(path):
    """True for a directory that is a UFO: named .ufo, a real directory, with a metainfo.plist inside."""
    return (path.rstrip(os.sep).endswith('.ufo') and os.path.isdir(path) and not os.path.islink(path)
            and os.path.isfile(os.path.join(path, 'metainfo.plist')))


def check_output(out, overwrite):
    """Stop before any work when the output may not be written."""
    if not out.rstrip(os.sep).endswith('.ufo'):
        raise SystemExit('the output must be named .ufo: %s' % out)
    if os.path.lexists(out):
        if not overwrite:
            raise SystemExit('%s is already there. Nothing was written. Give --overwrite to replace it.' % out)
        if not is_ufo(out):
            raise SystemExit('%s is not a UFO directory: it will not be replaced.' % out)


def remove_ufo(path):
    """Remove a UFO directory, and nothing that is not one."""
    if not is_ufo(path):
        raise SystemExit('refusing to remove %s: not a UFO directory' % path)
    shutil.rmtree(path)


def save_safely(ufo, out, overwrite=False):
    """Write the source beside its place, check that it is complete, then swap it in.

    The old source is moved aside first and removed last, so at no moment is there neither an old nor a new
    one; when anything goes wrong before the swap, the old one is still where it was.
    """
    out = os.path.abspath(out.rstrip(os.sep))
    check_output(out, overwrite)
    parent, base = os.path.dirname(out), os.path.basename(out)
    os.makedirs(parent, exist_ok=True)
    stage = tempfile.mkdtemp(prefix='.' + base + '.staging-', dir=parent)
    new_dir, old_dir = os.path.join(stage, 'new'), os.path.join(stage, 'old')
    os.mkdir(new_dir); os.mkdir(old_dir)
    new, old = os.path.join(new_dir, base), os.path.join(old_dir, base)
    try:
        ufo.save(new)
        back = ufoLib2.Font.open(new)                 # complete: it opens again and holds every glyph
        if sorted(back.keys()) != sorted(ufo.keys()):
            raise SystemExit('the source written to %s is not complete; %s was left as it was' % (new, out))
        check_output(out, overwrite)                  # again: something may have appeared there meanwhile
        had_old = os.path.lexists(out)
        if had_old:
            os.rename(out, old)
        try:
            os.rename(new, out)
        except BaseException:
            if had_old:
                os.rename(old, out)                   # put the old one back
            raise
        if had_old:
            remove_ufo(old)
    finally:
        if os.path.lexists(new):
            remove_ufo(new)                           # a staged source that never went in
        for d in (new_dir, old_dir, stage):
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)                           # only ever an empty directory of our own
    return out


def make(src, out, mode='full', keep=(), family=None, arrangement=None, style=None, identity=None, overwrite=False):
    check_output(out, overwrite)
    font = TTFont(src)
    with open(arrangement or os.path.join(ROOT, 'structure', 'glyphs.csv'), encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh))
    glyph_of = find_glyphs(font, rows)                         # {readable name: the font's glyph}
    names = {glyph_of[r['name']]: r['name'] for r in rows}     # {the font's glyph: readable name}
    kind = {glyph_of[r['name']]: r['kind'] for r in rows}
    gs, hmtx, cmap = font.getGlyphSet(), font['hmtx'], font.getBestCmap()
    anchors, kerning = read_anchors(font, kind), read_kerning(font)
    real = lambda r: mode == 'full' or (mode == 'teaching' and r['name'] in keep)
    ufo = ufoLib2.Font()
    for r in rows:
        s = glyph_of[r['name']]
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
    with open(os.path.join(ROOT, 'features', 'thai.fea'), encoding='utf-8') as fh:
        ufo.features.text = fh.read()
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
    # the settings a build would otherwise fill with defaults of its own: embedding (an empty list means no
    # restriction; left out, a build writes "preview and print only"), which line measures Windows uses, the underline
    i.openTypeOS2Type = [bit for bit in range(16) if os2.fsType >> bit & 1]
    if os2.fsSelection & 0x80:
        i.openTypeOS2Selection = [7]
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = font['post'].underlinePosition, font['post'].underlineThickness
    # whose it is and under which licence: carried over as the font read states them
    for field, nid in (('copyright', 0), ('trademark', 7), ('openTypeNameDesigner', 9), ('openTypeNameDesignerURL', 12),
                       ('openTypeNameLicense', 13), ('openTypeNameLicenseURL', 14)):
        if name.getDebugName(nid):
            setattr(i, field, name.getDebugName(nid))
    rev = '%.3f' % font['head'].fontRevision
    i.versionMajor, i.versionMinor = int(rev.split('.')[0]), int(rev.split('.')[1])
    # ... unless the source is to state its own: an identity file gives the name records to use instead
    if identity:
        with open(identity, encoding='utf-8') as fh:
            for field, value in json.load(fh).items():
                setattr(i, field, value)
    save_safely(ufo, out, overwrite)
    return ufo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('font'); ap.add_argument('out')
    ap.add_argument('--mode', default='full', choices=('full', 'template', 'teaching'))
    ap.add_argument('--keep'); ap.add_argument('--family')
    ap.add_argument('--arrangement', help='the glyphs.csv to follow (default: structure/glyphs.csv)')
    ap.add_argument('--style', help='the style name, for example Light')
    ap.add_argument('--identity', help='a JSON file of name records for the source: copyright, licence, version')
    ap.add_argument('--overwrite', action='store_true', help='replace OUT.ufo when it is already there (default: stop)')
    a = ap.parse_args()
    keep = set()
    if a.keep:
        with open(a.keep, encoding='utf-8') as fh:
            keep = set(fh.read().split())
    ufo = make(a.font, a.out, a.mode, keep, a.family, a.arrangement, a.style, a.identity, a.overwrite)
    drawn = sum(1 for g in ufo if len(g.contours))
    print('%s  glyphs %d  with a drawing %d  composites %d  kerning pairs %d' % (a.out, len(ufo), drawn, sum(1 for g in ufo if g.components), len(ufo.kerning)))


if __name__ == '__main__':
    main()
