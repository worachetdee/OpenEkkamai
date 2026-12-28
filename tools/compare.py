"""Check that a font built from a clean source sets text exactly as the font it was read from,
or that two builds of one font set text the same.

    python3 tools/compare.py ORIGINAL.ttf REBUILT.ttf [GLYPHS.csv] [--cleaned-out CLEANED-OUT.csv]
    python3 tools/compare.py BUILD-BEFORE.ttf BUILD-AFTER.ttf

Compared, glyph for glyph by the arrangement in structure/glyphs.csv:
  - every drawing point for point; every composite part for part, with its offset and its scale; every width
    and left side bearing;
  - the characters each font covers. A code point of the first font that the second no longer has, or maps to
    another glyph, is a difference, unless structure/cleaned-out.csv lists that code point with the glyph it
    wrongly pointed at. The same holds for a glyph of the first font that the arrangement does not have: it
    must be listed there as cleaned out;
  - the vertical measures, the underline, and which line measures Windows is told to use;
  - where every mark stands on every glyph it can follow, read from the mark tables of both fonts, and which
    glyphs are marks;
  - shaping: every Thai consonant with every order of lower vowel, upper vowel, tone mark and following vowel,
    every pair of two characters of the font, and the words of tests/thai-regression.txt, shaped by HarfBuzz in
    both fonts; glyphs, advances and mark positions must be the same. Each string is shaped once: the count
    printed is the count of different strings. A rule that needs more than two characters in a row (na kha) is
    seen only through its words in tests/thai-regression.txt.
Exit status 0 only when nothing differs.
"""
import argparse
import csv
import itertools
import os
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BELOW = [chr(c) for c in (0x0E38, 0x0E39, 0x0E3A)]
ABOVE = [chr(c) for c in (0x0E31, 0x0E34, 0x0E35, 0x0E36, 0x0E37, 0x0E47, 0x0E4D, 0x0E4E)]
TONES = [chr(c) for c in range(0x0E48, 0x0E4D)]
AFTER = [chr(0x0E32), chr(0x0E33)]
SHOWN = 40                  # how many differences are printed in full


def shaper(path, rename):
    face = hb.Face(hb.Blob.from_file_path(path))
    font = hb.Font(face)

    def shape(text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        return [(rename(font.glyph_to_string(i.codepoint)), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    return shape


def thai_sequences(bases):
    """Every sequence, also those that come up twice: the same string is reached by more than one order."""
    for b in bases:
        for lo, up, tn, af in itertools.product([''] + BELOW, [''] + ABOVE, [''] + TONES, [''] + AFTER):
            yield b + lo + up + tn + af
            if lo and tn:
                yield b + tn + lo + up + af          # the tone typed before the lower vowel
            if lo and up:
                yield b + up + lo + tn + af          # the upper vowel typed before the lower one
            if up and tn:
                yield b + up + tn + tn + af          # two tone marks


def thai_strings(bases):
    """The sequences, each string once, in the order they first come up."""
    return list(dict.fromkeys(thai_sequences(bases)))


def regression_words(path=None):
    """The words of tests/thai-regression.txt, one per line; none when the file is not there."""
    path = path or os.path.join(ROOT, 'tests', 'thai-regression.txt')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as fh:
        return list(dict.fromkeys(line.strip() for line in fh if line.strip()))


def read_cleaned_out(path):
    """structure/cleaned-out.csv as ({code point: the glyph it wrongly pointed at}, {glyphs removed}).

    A row with a code point says: this code point pointed at this glyph, wrongly; the mapping was removed and the
    glyph stayed. A row without a code point says: this glyph was removed.
    """
    wrong, removed = {}, set()
    if path and os.path.exists(path):
        with open(path, encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                if r['unicode']:
                    wrong[int(r['unicode'][2:], 16)] = r['source_name']
                else:
                    removed.add(r['source_name'])
    return wrong, removed


def parts(glyph, rename):
    """A composite's parts: name, offset (or the two points it is hung by) and scale."""
    out = []
    for c in glyph.components:
        t = getattr(c, 'transform', ((1, 0), (0, 1)))
        out.append((rename(c.glyphName), getattr(c, 'x', None), getattr(c, 'y', None),
                    getattr(c, 'firstPt', None), getattr(c, 'secondPt', None),
                    tuple(round(v, 4) for row in t for v in row)))
    return out


def subtables(font, lookup_type):
    if 'GPOS' not in font or not font['GPOS'].table.LookupList:
        return
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if type(st).__name__ == lookup_type:
                yield st


def mark_positions(font, rename):
    """{(glyph, mark): where the mark's origin lands, measured from the glyph's origin}, from the mark tables.

    This is what the anchors come to, whatever classes and lookups a font arranges them in. A pair found in two
    lookups keeps the later one, as a shaping engine does.
    """
    out = {}
    xy = lambda a: (a.XCoordinate, a.YCoordinate)
    for st in subtables(font, 'MarkBasePos'):
        marks = [(g, r.Class, xy(r.MarkAnchor)) for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord)]
        for b, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
            for m, c, (mx, my) in marks:
                if rec.BaseAnchor[c] is not None:
                    bx, by = xy(rec.BaseAnchor[c])
                    out[('base', rename(b), rename(m))] = (bx - mx, by - my)
    for st in subtables(font, 'MarkMarkPos'):
        marks = [(g, r.Class, xy(r.MarkAnchor)) for g, r in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord)]
        for b, rec in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
            for m, c, (mx, my) in marks:
                if rec.Mark2Anchor[c] is not None:
                    bx, by = xy(rec.Mark2Anchor[c])
                    out[('mark', rename(b), rename(m))] = (bx - mx, by - my)
    return out


def glyph_classes(font, rename):
    """{glyph: its class in GDEF} for the glyphs that have one (1 base, 2 ligature, 3 mark, 4 component)."""
    if 'GDEF' not in font or not font['GDEF'].table.GlyphClassDef:
        return {}
    return {rename(g): c for g, c in font['GDEF'].table.GlyphClassDef.classDefs.items()}


def compare(a_path, b_path, arrangement=None, cleaned_out=None, out=sys.stdout):
    """Print what was compared and every difference; return the list of differences."""
    arrangement = arrangement or os.path.join(ROOT, 'structure', 'glyphs.csv')
    if cleaned_out is None:
        cleaned_out = os.path.join(os.path.dirname(os.path.abspath(arrangement)), 'cleaned-out.csv')
    with open(arrangement, encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh))
    wrong_points, removed = read_cleaned_out(cleaned_out)
    A, B = TTFont(a_path), TTFont(b_path)
    ga, gb = A['glyf'], B['glyf']
    by_source = sum(1 for r in rows if r['source_name'] in ga)
    by_production = sum(1 for r in rows if r['production_name'] in ga)
    if by_production >= by_source:
        # the first font is a build too (it already has the built names): compare name for name
        rows = [dict(r, source_name=r['production_name']) for r in rows]
    prod = {r['source_name']: r['production_name'] for r in rows}
    rename = lambda g: prod.get(g, g)
    bad = []
    # ---- drawings and widths
    for r in rows:
        s, p = r['source_name'], r['production_name']
        if s not in ga:
            bad.append('glyph missing from the first font: %s' % s)
        if p not in gb:
            bad.append('glyph missing from the second font: %s' % p)
        if s not in ga or p not in gb:
            continue
        x, y = ga[s], gb[p]
        if A['hmtx'][s][0] != B['hmtx'][p][0]:
            bad.append('width of %s: %d, rebuilt %d' % (p, A['hmtx'][s][0], B['hmtx'][p][0]))
        if A['hmtx'][s][1] != B['hmtx'][p][1]:
            bad.append('left side bearing of %s: %d, rebuilt %d' % (p, A['hmtx'][s][1], B['hmtx'][p][1]))
        if x.isComposite() != y.isComposite():
            bad.append('%s: composite in one font only' % p)
        elif x.isComposite():
            pa, pb = parts(x, rename), parts(y, lambda g: g)
            if pa != pb:
                what = 'parts' if [q[:3] for q in pa] != [q[:3] for q in pb] else 'scale or attachment of the parts'
                bad.append('%s: %s differ' % (p, what))
        else:
            ca, ea, fa = x.getCoordinates(ga)
            cb, eb, fb = y.getCoordinates(gb)
            if list(ca) != list(cb) or list(ea) != list(eb) or [f & 1 for f in fa] != [f & 1 for f in fb]:
                bad.append('%s: drawing differs' % p)
    extra = sorted(set(B.getGlyphOrder()) - set(prod.values()))
    if extra:
        bad.append('glyphs in the rebuilt font that the arrangement does not have: %s' % extra)
    lost = sorted(set(A.getGlyphOrder()) - set(prod) - removed)
    if lost:
        bad.append('glyphs of the first font that are neither in the arrangement nor listed as cleaned out: %s' % lost)
    # ---- characters
    ca, cb = A.getBestCmap(), B.getBestCmap()
    gone, same = [], 0
    for c in sorted(ca):
        if wrong_points.get(c) == ca[c]:
            # listed in cleaned-out.csv as pointing at the wrong glyph: expected to be gone, or to point elsewhere now
            gone.append(c)
        elif c not in cb:
            bad.append('U+%04X (%s) is in the first font and lost in the second' % (c, rename(ca[c])))
        elif rename(ca[c]) != cb[c]:
            bad.append('U+%04X: %s, rebuilt %s' % (c, rename(ca[c]), cb[c]))
        else:
            same += 1
    for c in sorted(set(cb) - set(ca)):
        bad.append('U+%04X only in the rebuilt font' % c)
    # ---- vertical measures, underline
    for table, fields in (('OS/2', ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'usWinAscent', 'usWinDescent', 'sxHeight', 'sCapHeight')),
                          ('hhea', ('ascent', 'descent', 'lineGap')), ('head', ('unitsPerEm',)),
                          ('post', ('underlinePosition', 'underlineThickness'))):
        for f in fields:
            if getattr(A[table], f) != getattr(B[table], f):
                bad.append('%s.%s: %s, rebuilt %s' % (table, f, getattr(A[table], f), getattr(B[table], f)))
    typo_a, typo_b = bool(A['OS/2'].fsSelection & 0x80), bool(B['OS/2'].fsSelection & 0x80)
    if typo_a != typo_b:
        on = lambda v: 'on' if v else 'off'
        bad.append('OS/2.fsSelection, use the typographic line measures: %s, rebuilt %s' % (on(typo_a), on(typo_b)))
    # ---- marks: which glyphs are marks, and where each mark stands on each glyph
    ka, kb = glyph_classes(A, rename), glyph_classes(B, lambda g: g)
    for g in sorted(set(ka) | set(kb)):
        if g in prod.values() and ka.get(g) != kb.get(g):
            bad.append('glyph class of %s: %s, rebuilt %s' % (g, ka.get(g), kb.get(g)))
    ma, mb = mark_positions(A, rename), mark_positions(B, lambda g: g)
    known = set(prod.values())
    n_marks = 0
    for key in sorted(set(ma) | set(mb)):
        if key[1] not in known or key[2] not in known:
            continue                                  # a cleaned-out glyph of the first font
        n_marks += 1
        if ma.get(key) != mb.get(key):
            bad.append('%s on %s: stands at %s, rebuilt %s' % (key[2], key[1], ma.get(key), mb.get(key)))
    # ---- shaping
    sa, sb = shaper(a_path, rename), shaper(b_path, lambda g: g)
    chars = sorted(c for c in (set(ca) | set(cb)) - set(gone) if c > 0x20)
    thai_bases = [chr(c) for c in chars if 0x0E01 <= c <= 0x0E2E] + ['◌', 'o', 'เ', 'า']
    thai = thai_strings(thai_bases)
    seen = set(thai)
    pairs = [t for t in (chr(x) + chr(y) for x in chars for y in chars) if t not in seen]
    seen.update(pairs)
    words = [t for t in regression_words() if t not in seen]
    diff, first = 0, []
    for text in thai + pairs + words:
        x, y = sa(text), sb(text)
        if x != y:
            diff += 1
            if len(first) < 8:
                first.append((text, x, y))
    if diff:
        bad.append('%d of %d shaped strings differ' % (diff, len(thai) + len(pairs) + len(words)))
    p = lambda *a: print(*a, file=out)
    p('glyphs compared      %d' % len(rows))
    p('characters           %d the same in both; %d cleaned out (listed in %s): %s'
      % (same, len(gone), os.path.basename(cleaned_out), ' '.join('U+%04X' % c for c in gone)))
    p('mark positions       %d compared' % n_marks)
    p('strings shaped       %d Thai sequences, %d pairs, %d regression words (each string once; %d pairs are among the Thai sequences)'
      % (len(thai), len(pairs), len(words), len(chars) ** 2 - len(pairs)))
    for t, x, y in first:
        p('  differs: %r\n     original %s\n     rebuilt  %s' % (t, x, y))
    p('differences          %d' % len(bad))
    for b in bad[:SHOWN]:
        p('  ' + b)
    if len(bad) > SHOWN:
        p('  ... and %d more' % (len(bad) - SHOWN))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('first', help='the original font, or the build before')
    ap.add_argument('second', help='the rebuilt font, or the build after')
    ap.add_argument('arrangement', nargs='?', help='the glyphs.csv to follow (default: structure/glyphs.csv)')
    ap.add_argument('--cleaned-out', help='the list of what was cleaned out (default: cleaned-out.csv beside the arrangement)')
    a = ap.parse_args()
    sys.exit(1 if compare(a.first, a.second, a.arrangement, a.cleaned_out) else 0)


if __name__ == '__main__':
    main()
