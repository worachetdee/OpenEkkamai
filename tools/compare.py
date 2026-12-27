"""Check that a font built from a clean source sets text exactly as the font it was read from,
or that two builds of one font set text the same.

    python3 tools/compare.py ORIGINAL.ttf REBUILT.ttf [GLYPHS.csv]
    python3 tools/compare.py BUILD-BEFORE.ttf BUILD-AFTER.ttf

Compared, glyph for glyph by the arrangement in structure/glyphs.csv:
  - every drawing point for point, every composite part for part, every width;
  - the characters each font covers (the code points cleaned out are expected to differ and are listed);
  - the vertical measures;
  - shaping: every Thai consonant with every order of lower vowel, upper vowel, tone mark and following vowel,
    and every pair of two characters of the font, shaped by HarfBuzz in both fonts; glyphs, advances and mark
    positions must be the same.
Exit status 0 only when nothing differs.
"""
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


def thai_strings(bases):
    for b in bases:
        for lo, up, tn, af in itertools.product([''] + BELOW, [''] + ABOVE, [''] + TONES, [''] + AFTER):
            yield b + lo + up + tn + af
            if lo and tn:
                yield b + tn + lo + up + af          # the tone typed before the lower vowel
            if lo and up:
                yield b + up + lo + tn + af          # the upper vowel typed before the lower one
            if up and tn:
                yield b + up + tn + tn + af          # two tone marks


def main():
    a_path, b_path = sys.argv[1], sys.argv[2]
    rows = list(csv.DictReader(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, 'structure', 'glyphs.csv'), encoding='utf-8')))
    prod = {r['source_name']: r['production_name'] for r in rows}
    A, B = TTFont(a_path), TTFont(b_path)
    if all(r['production_name'] in A['glyf'] for r in rows):
        # the first font is a build too (it already has the built names): compare name for name
        prod = {r['production_name']: r['production_name'] for r in rows}
        rows = [dict(r, source_name=r['production_name']) for r in rows]
    bad = []
    # ---- drawings and widths
    ga, gb = A['glyf'], B['glyf']
    for r in rows:
        s, p = r['source_name'], r['production_name']
        if p not in gb:
            bad.append('glyph missing from the rebuilt font: %s' % p)
            continue
        x, y = ga[s], gb[p]
        if A['hmtx'][s][0] != B['hmtx'][p][0]:
            bad.append('width of %s: %d, rebuilt %d' % (p, A['hmtx'][s][0], B['hmtx'][p][0]))
        if x.isComposite() != y.isComposite():
            bad.append('%s: composite in one font only' % p)
        elif x.isComposite():
            if [(prod[c.glyphName], c.x, c.y) for c in x.components] != [(c.glyphName, c.x, c.y) for c in y.components]:
                bad.append('%s: parts differ' % p)
        else:
            ca, ea, fa = x.getCoordinates(ga)
            cb, eb, fb = y.getCoordinates(gb)
            if list(ca) != list(cb) or list(ea) != list(eb) or [f & 1 for f in fa] != [f & 1 for f in fb]:
                bad.append('%s: drawing differs' % p)
    extra = sorted(set(B.getGlyphOrder()) - set(prod.values()))
    if extra:
        bad.append('glyphs in the rebuilt font that the arrangement does not have: %s' % extra)
    # ---- characters
    ca = {c: prod.get(g) for c, g in A.getBestCmap().items()}
    cb = B.getBestCmap()
    gone = sorted(c for c in ca if c not in cb)
    for c in sorted(set(ca) & set(cb)):
        if ca[c] != cb[c]:
            bad.append('U+%04X: %s, rebuilt %s' % (c, ca[c], cb[c]))
    for c in sorted(set(cb) - set(ca)):
        bad.append('U+%04X only in the rebuilt font' % c)
    # ---- vertical measures
    for table, fields in (('OS/2', ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'usWinAscent', 'usWinDescent', 'sxHeight', 'sCapHeight')),
                          ('hhea', ('ascent', 'descent', 'lineGap')), ('head', ('unitsPerEm',))):
        for f in fields:
            if getattr(A[table], f) != getattr(B[table], f):
                bad.append('%s.%s: %s, rebuilt %s' % (table, f, getattr(A[table], f), getattr(B[table], f)))
    # ---- shaping
    sa, sb = shaper(a_path, lambda g: prod.get(g, g)), shaper(b_path, lambda g: g)
    chars = sorted(c for c in cb if c > 0x20)
    thai_bases = [chr(c) for c in chars if 0x0E01 <= c <= 0x0E2E] + ['◌', 'o', 'เ', 'า']
    n = diff = 0
    first = []
    def both(text):
        nonlocal n, diff
        n += 1
        if sa(text) != sb(text):
            diff += 1
            if len(first) < 8:
                first.append((text, sa(text), sb(text)))
    for t in thai_strings(thai_bases):
        both(t)
    n_thai = n
    for x in chars:
        for y in chars:
            both(chr(x) + chr(y))
    if diff:
        bad.append('%d of %d shaped strings differ' % (diff, n))
    print('glyphs compared      %d' % len(rows))
    print('characters           %d in both; %d only in the original (cleaned out): %s' % (len(set(ca) & set(cb)), len(gone), ' '.join('U+%04X' % c for c in gone)))
    print('strings shaped       %d Thai sequences, %d pairs' % (n_thai, n - n_thai))
    for t, x, y in first:
        print('  differs: %r\n     original %s\n     rebuilt  %s' % (t, x, y))
    print('differences          %d' % len(bad))
    for b in bad[:40]:
        print('  ' + b)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
