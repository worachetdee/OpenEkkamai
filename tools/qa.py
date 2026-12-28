"""Check the fonts, their sources and the template for faults, each check on its own evidence.

    python3 tools/qa.py [--json qa-report.json] [--zip RELEASE.zip] [--update-snapshots]
                        [--expect-version 1.001] [--only CHECK ...] [--fonts-dir DIR] [--all]

Nothing here compares a font with the font it was read from: a fault that was already in the original must not
pass because it was there before. Each check looks at what a correct font has to show:

  coverage    the characters and the glyph order are those of structure/glyphs.csv, and nothing else is mapped
  empty       no glyph is empty except the spaces
  components  every composite's parts exist, are not scaled or flipped, are the parts Unicode names, and the
              composite is as wide as its base letter
  outlines    no doubled points, no segments without length, no open contours, no contour that crosses itself
  marks       Thai marks: no mark's ink touches another mark or a letter; lower vowels clear of descending
              strokes; the highest and lowest ink against the line measures; two lines do not collide
  shaping     the regression strings shape to the glyphs and positions in tests/shaping-expected.json
  typing      the two typing corrections: sara e typed twice is set as sara ae; the phrases of
              tests/na-kha-correct.txt lose the mai ek, and after every word of tests/na-kha-keep.txt it stays
              as typed; with the calt feature off no correction is made and the other strings are unchanged
  metrics     every advance and kerning pair is as in tests/metrics-expected.json; the font's kerning and
              mark positions are its source's kerning and anchors
  licence     embedding allowed, copyright with the Reserved Font Name, the OFL and its address, version and
              names; the sources state the same
  features    every source carries the feature code of features/thai.fea, byte for byte
  build       each font in fonts/ is what its source builds today (tools/build.py, tools/compare.py), also
              byte for byte when built at the time the font states; a WOFF2 beside it holds the same font
  template    the template builds, is empty, has the fonts' glyphs in their order, and shapes Thai
  zip         (with --zip) the release archive holds exactly the release files, the fonts byte for byte

The regression strings are in tests/thai-regression.txt, one per line.
--update-snapshots writes the two snapshot files from the fonts as they are now: look at the change before
you keep it.

A finding is a fail, a warn or an info. The exit status is 1 when any check found a fail, else 0.

tests/known-issues.json lists the fails that are known and put off to a later version, each with the reason
and the version that is to mend it. Such a finding is reported as "known" and does not fail the run. An entry
that matches nothing any more is reported as a warn, so the list cannot outlive the faults it names.
"""
import argparse
import csv
import datetime
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import zipfile

import uharfbuzz as hb
import ufoLib2
from fontTools import agl
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import compare as compare_tool                                    # noqa: E402  (tools/compare.py)

FAIL, WARN, INFO = 'fail', 'warn', 'info'
KNOWN = 'known'                                             # a fail that tests/known-issues.json names
FLATNESS = 0.25             # a curve is cut into lines that stay this close to it, in font units
EPS = 1e-7
RESERVED_NAME = 'OpenEkkamai'
OFL_URLS = ('https://openfontlicense.org', 'https://scripts.sil.org/OFL')
# Two wordings that must not appear in a name record or a README: the maker is Worachet Deeyai / Signary.
# They are put together from pieces here, so that a search of the repository for them finds nothing.
FORBIDDEN_WORDS = (' '.join(('Ekkamai', 'Type')), 'found' + 'ry')
# the accents Unicode names in a decomposition, and the glyph that draws each
ACCENTS = {0x0300: 'grave', 0x0301: 'acute', 0x0302: 'circumflex', 0x0303: 'tilde', 0x0304: 'macron',
           0x0306: 'breve', 0x0307: 'dotaccent', 0x0308: 'dieresis', 0x030A: 'ring', 0x030B: 'hungarumlaut',
           0x030C: 'caron', 0x0327: 'cedilla', 0x0328: 'ogonek'}
DOTLESS = {'i': ('dotlessi', 'uni0131', 'i'), 'j': ('dotlessj', 'uni0237', 'j')}
TEMPLATE_EXPECTS = {'น้ำ': ['uni0E19', 'uni0E4D.am', 'uni0E49', 'uni0E32'],
                    'ปั้น': ['uni0E1B', 'uni0E31.narrow', 'uni0E49.narrow', 'uni0E19']}
LINE_TEST = ('กุ้ง', 'ซึ่ง')                                        # the first set above the second


def read(path, binary=False):
    """A file's content, the file closed again."""
    with open(path, 'rb') if binary else open(path, encoding='utf-8') as fh:
        return fh.read()


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def read_json(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


# ------------------------------------------------------------------------------------------------ geometry

class Flatten(BasePen):
    """Draws a glyph into closed lists of points, its curves cut into short lines."""

    def __init__(self, glyph_set, flatness=FLATNESS):
        super().__init__(glyph_set)
        self.flatness = flatness
        self.contours = []          # [[(x, y), ...]], each closed: the last point joins the first
        self.segments = []          # as drawn: ('line', p0, p1) or ('curve', p0, control ..., p1)
        self.open = 0
        self._cur = None

    def _moveTo(self, pt):
        self._cur = [pt]

    def _lineTo(self, pt):
        self.segments.append(('line', self._cur[-1], pt))
        self._cur.append(pt)

    def _qCurveToOne(self, c, pt):
        p0 = self._cur[-1]
        self.segments.append(('curve', p0, c, pt))
        n = max(1, math.ceil(math.sqrt(math.hypot(p0[0] - 2 * c[0] + pt[0], p0[1] - 2 * c[1] + pt[1]) / 4 / self.flatness)))
        for i in range(1, n + 1):
            t = i / n
            a, b, d = (1 - t) ** 2, 2 * t * (1 - t), t * t
            self._cur.append((a * p0[0] + b * c[0] + d * pt[0], a * p0[1] + b * c[1] + d * pt[1]))

    def _curveToOne(self, c1, c2, pt):
        p0 = self._cur[-1]
        self.segments.append(('curve', p0, c1, c2, pt))
        dev = max(math.hypot(p0[0] - 2 * c1[0] + c2[0], p0[1] - 2 * c1[1] + c2[1]),
                  math.hypot(c1[0] - 2 * c2[0] + pt[0], c1[1] - 2 * c2[1] + pt[1]))
        n = max(1, math.ceil(math.sqrt(0.75 * dev / self.flatness)))
        for i in range(1, n + 1):
            t = i / n
            a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
            self._cur.append((a * p0[0] + b * c1[0] + c * c2[0] + d * pt[0], a * p0[1] + b * c1[1] + c * c2[1] + d * pt[1]))

    def _done(self, closed):
        cur, self._cur = self._cur, None
        if not cur:
            return
        if not closed:
            self.open += 1
        if len(cur) > 1 and cur[-1] == cur[0]:
            cur.pop()
        elif closed and len(cur) > 1:
            self.segments.append(('line', cur[-1], cur[0]))       # the closing line a closed contour implies
        self.contours.append(cur)

    def _closePath(self):
        self._done(True)

    def _endPath(self):
        self._done(False)


def area(contour):
    """Signed area: above zero when the contour runs counter-clockwise."""
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(contour, contour[1:] + contour[:1])) / 2


def side(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def crosses(p, q, r, s):
    """True when the lines p-q and r-s cross each other between their ends (touching ends do not count)."""
    d1, d2 = side(r, s, p), side(r, s, q)
    if not ((d1 > EPS and d2 < -EPS) or (d1 < -EPS and d2 > EPS)):
        return False
    d3, d4 = side(p, q, r), side(p, q, s)
    return (d3 > EPS and d4 < -EPS) or (d3 < -EPS and d4 > EPS)


def lines_of(contours):
    """Every line of the contours as (x0, x1, y0, y1, p, q, contour number, line number, lines in that contour)."""
    out = []
    for ci, c in enumerate(contours):
        n = len(c)
        if n < 2:
            continue
        for i in range(n):
            p, q = c[i], c[(i + 1) % n]
            out.append((min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), p, q, ci, i, n))
    return out


def crossings(lines_a, lines_b=None):
    """The crossings as a list of (contour, contour).

    With one list: every crossing inside it, neighbouring lines of one contour left out (they share a point).
    With two lists: only crossings between a line of the first and a line of the second.
    """
    found = []
    if lines_b is None:
        both = sorted(lines_a)
        for i, a in enumerate(both):
            for b in both[i + 1:]:
                if b[0] > a[1]:
                    break
                if b[2] > a[3] or b[3] < a[2]:
                    continue
                if a[6] == b[6] and (abs(a[7] - b[7]) <= 1 or abs(a[7] - b[7]) == a[8] - 1):
                    continue
                if crosses(a[4], a[5], b[4], b[5]):
                    found.append((a[6], b[6]))
    else:
        lb = sorted(lines_b)
        for a in lines_a:
            for b in lb:
                if b[0] > a[1]:
                    break
                if b[1] < a[0] or b[2] > a[3] or b[3] < a[2]:
                    continue
                if crosses(a[4], a[5], b[4], b[5]):
                    found.append((a[6], b[6]))
    return found


def winding(pt, contours):
    """How many times the contours wind around the point. Not zero: the point is in the ink."""
    x, y = pt
    w = 0
    for c in contours:
        for p, q in zip(c, c[1:] + c[:1]):
            if p[1] <= y:
                if q[1] > y and side(p, q, pt) > 0:
                    w += 1
            elif q[1] <= y and side(p, q, pt) < 0:
                w -= 1
    return w


def box(contours):
    xs = [p[0] for c in contours for p in c]
    ys = [p[1] for c in contours for p in c]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def boxes_overlap(a, b):
    return a and b and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def distance(p, a, b):
    """From the point p to the line a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = dx * dx + dy * dy
    t = 0 if d == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def ink_gap(a, b):
    """0 when the ink of the two drawings touches or overlaps, else the smallest distance between them."""
    la, lb = lines_of(a), lines_of(b)
    if crossings(la, lb):
        return 0
    if any(winding(c[0], b) for c in a if c) or any(winding(c[0], a) for c in b if c):
        return 0                                                  # one lies inside the other
    return min(min(distance(l[4], m[4], m[5]) for l in la for m in lb),
               min(distance(m[4], l[4], l[5]) for l in la for m in lb))


def shifted(contours, dx, dy):
    return [[(x + dx, y + dy) for x, y in c] for c in contours]


def below(contours, level):
    """The box of the part of a drawing that lies under the height `level`, or None."""
    pts = []
    for c in contours:
        for p, q in zip(c, c[1:] + c[:1]):
            if p[1] < level:
                pts.append(p)
            if (p[1] < level) != (q[1] < level):
                t = (level - p[1]) / (q[1] - p[1])
                pts.append((p[0] + t * (q[0] - p[0]), level))
    return box([pts]) if pts else None


# ------------------------------------------------------------------------------------------------ what is checked

class Built:
    """A built font, opened once, with what the checks ask of it."""

    def __init__(self, path):
        self.path, self.label = path, os.path.basename(path)
        self.tt = TTFont(path)
        self.order = self.tt.getGlyphOrder()
        self.glyf, self.hmtx = self.tt['glyf'], self.tt['hmtx']
        self.cmap = self.tt.getBestCmap()
        self.glyph_set = self.tt.getGlyphSet()
        self.classes = compare_tool.glyph_classes(self.tt, lambda g: g)
        self._flat, self._hb = {}, None

    def flat(self, g):
        if g not in self._flat:
            pen = Flatten(self.glyph_set)
            self.glyph_set[g].draw(pen)
            self._flat[g] = pen
        return self._flat[g]

    def bounds(self, g):
        pen = BoundsPen(self.glyph_set)
        self.glyph_set[g].draw(pen)
        return pen.bounds

    def is_empty(self, g):
        return not self.flat(g).contours

    def shape(self, text, features=None):
        """[(glyph, cluster, advance, x of its origin, y of its origin, x offset, y offset)] as HarfBuzz sets it.
        features switches features on or off, as {'calt': False}."""
        if self._hb is None:
            self._hb = hb.Font(hb.Face(hb.Blob.from_file_path(self.path)))
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self._hb, buf, features or {})
        out, x = [], 0
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self._hb.glyph_to_string(i.codepoint), i.cluster, p.x_advance, x + p.x_offset, p.y_offset, p.x_offset, p.y_offset))
            x += p.x_advance
        return out

    def name(self, nid):
        return self.tt['name'].getDebugName(nid)


class Context:
    def __init__(self, root=ROOT, fonts_dir=None, zip_path=None, update=False, expect_version=None):
        self.root = root
        self.rows = read_csv(os.path.join(root, 'structure', 'glyphs.csv'))
        self.row_of = {r['production_name']: r for r in self.rows}
        fonts_dir = fonts_dir or os.path.join(root, 'fonts')
        self.fonts = [Built(os.path.join(fonts_dir, f)) for f in sorted(os.listdir(fonts_dir)) if f.endswith('.ttf')]
        self.sources = {os.path.basename(p)[:-4]: os.path.join(root, 'sources', p)
                        for p in sorted(os.listdir(os.path.join(root, 'sources'))) if p.endswith('.ufo')}
        self.template = os.path.join(root, 'template', 'OpenEkkamai-Template.ufo')
        self.tests = os.path.join(root, 'tests')
        self.zip_path, self.update, self.expect_version = zip_path, update, expect_version
        self._ufos = {}

    def ufo(self, path):
        if path not in self._ufos:
            self._ufos[path] = ufoLib2.Font.open(path)
        return self._ufos[path]

    def source_of(self, font):
        return self.sources.get(font.label[:-4])

    def readable(self, g):
        """A glyph as its readable name, with the character where it has one: maiTho-thai (U+0E49)."""
        r = self.row_of.get(g)
        if not r:
            return g
        return '%s (%s)' % (r['name'], r['unicode']) if r['unicode'] else r['name']

    def strings(self):
        path = os.path.join(self.tests, 'thai-regression.txt')
        return [l.strip() for l in read(path).splitlines() if l.strip() and not l.startswith('#')]

    def spaces(self):
        """The glyphs that are right to be empty: the rows of kind space, and any space or format character."""
        out = {r['production_name'] for r in self.rows if r['kind'] == 'space'}
        for r in self.rows:
            if r['unicode'] and unicodedata.category(chr(int(r['unicode'][2:], 16))) in ('Zs', 'Zl', 'Zp', 'Cc', 'Cf'):
                out.add(r['production_name'])
        return out


def cp_of(row):
    return int(row['unicode'][2:], 16) if row['unicode'] else None


# ------------------------------------------------------------------------------------------------ the checks
# Each check yields (font or file, severity, message).

def check_coverage(ctx):
    rows = ctx.rows
    table = 'structure/glyphs.csv'
    # the table itself
    for column in ('name', 'production_name'):
        seen = set()
        for r in rows:
            if r[column] in seen:
                yield table, FAIL, '%s %s is there twice' % (column, r[column])
            seen.add(r[column])
    seen = {}
    for i, r in enumerate(rows):
        cp = cp_of(r)
        if str(i) != r['order']:
            yield table, WARN, 'row %d (%s) has order %s' % (i, r['name'], r['order'])
        if cp is None:
            continue
        if cp in seen:
            yield table, FAIL, '%s is given to both %s and %s' % (r['unicode'], seen[cp], r['name'])
        seen[cp] = r['name']
        if r['character'] and r['character'] != chr(cp):
            yield table, FAIL, '%s: the character column holds %r, the code point is %r' % (r['name'], r['character'], chr(cp))
        for column in ('name', 'production_name'):
            # a name that says a code point (uni0E01, eacute) has to say the row's code point
            said = agl.toUnicode(r[column])
            if '.' not in r[column] and len(said) == 1 and said != chr(cp):
                yield table, FAIL, '%s: the %s %s means U+%04X, the row says %s' % (r['name'], column, r[column], ord(said), r['unicode'])
    expected_order = [r['production_name'] for r in rows]
    expected_cmap = {cp_of(r): r['production_name'] for r in rows if r['unicode']}
    for f in ctx.fonts:
        if f.order != expected_order:
            missing, extra = [g for g in expected_order if g not in f.order], [g for g in f.order if g not in expected_order]
            if missing:
                yield f.label, FAIL, '%d glyph(s) of the arrangement are not in the font: %s' % (len(missing), ' '.join(missing))
            if extra:
                yield f.label, FAIL, '%d glyph(s) of the font are not in the arrangement: %s' % (len(extra), ' '.join(extra))
            if not missing and not extra:
                yield f.label, FAIL, 'the glyphs are not in the order of the arrangement'
        for cp, g in sorted(expected_cmap.items()):
            if cp not in f.cmap:
                yield f.label, FAIL, 'U+%04X %s is not mapped (should be %s)' % (cp, unicodedata.name(chr(cp), ''), g)
            elif f.cmap[cp] != g:
                yield f.label, FAIL, 'U+%04X %s is mapped to %s, should be %s' % (cp, unicodedata.name(chr(cp), ''), f.cmap[cp], g)
        for cp in sorted(set(f.cmap) - set(expected_cmap)):
            yield f.label, FAIL, 'U+%04X %s is mapped (to %s) and is not in the arrangement' % (cp, unicodedata.name(chr(cp), ''), f.cmap[cp])
        for t in f.tt['cmap'].tables:
            if t.isUnicode() and t.cmap != f.cmap:
                yield f.label, WARN, 'the character table for platform %d, encoding %d does not hold the same as the best one' % (t.platformID, t.platEncID)
        yield f.label, INFO, '%d glyphs, %d characters mapped' % (len(f.order), len(f.cmap))
    for path in list(ctx.sources.values()) + [ctx.template]:
        ufo, label = ctx.ufo(path), os.path.relpath(path, ctx.root)
        names = [r['name'] for r in rows]
        if list(ufo.lib.get('public.glyphOrder', [])) != names or sorted(ufo.keys()) != sorted(names):
            missing, extra = sorted(set(names) - set(ufo.keys())), sorted(set(ufo.keys()) - set(names))
            yield label, FAIL, ('the glyphs or their order are not those of the arrangement'
                                + (': missing %s' % ' '.join(missing) if missing else '') + (': extra %s' % ' '.join(extra) if extra else ''))
        for r in rows:
            if r['name'] in ufo and list(ufo[r['name']].unicodes) != ([cp_of(r)] if r['unicode'] else []):
                yield label, FAIL, '%s has the code points %s, the arrangement says %s' % (
                    r['name'], ['U+%04X' % u for u in ufo[r['name']].unicodes], r['unicode'] or 'none')
        expected = {r['name']: r['production_name'] for r in rows if r['name'] != r['production_name']}
        if dict(ufo.lib.get('public.postscriptNames', {})) != expected:
            yield label, FAIL, 'the names for a built font (public.postscriptNames) are not those of the arrangement'


def check_empty(ctx):
    spaces = ctx.spaces()
    for f in ctx.fonts:
        for g in f.order:
            r = ctx.row_of.get(g, {})
            if g in spaces:
                if not f.is_empty(g):
                    yield f.label, FAIL, '%s is a space and has a drawing' % ctx.readable(g)
            elif f.is_empty(g):
                marked = r.get('kind') == 'empty' or 'still to be drawn' in r.get('note', '')
                yield f.label, FAIL, '%s has no drawing%s' % (ctx.readable(g), ': the arrangement marks it as still to be drawn' if marked else '')
            elif r.get('kind') == 'empty':
                yield f.label, WARN, '%s has a drawing, and the arrangement still marks it empty' % ctx.readable(g)
        for cp, g in sorted(f.cmap.items()):
            if g in f.glyf and g not in spaces and not f.is_empty(g) and f.hmtx[g][0] == 0 and f.classes.get(g) != 3:
                yield f.label, WARN, '%s has a drawing and no width, and is not a mark' % ctx.readable(g)


def check_components(ctx):
    for f in ctx.fonts:
        n, centring = 0, {}
        for g in f.order:
            glyph = f.glyf[g]
            row = ctx.row_of.get(g, {})
            if not glyph.isComposite():
                if row.get('kind') == 'composite':
                    yield f.label, WARN, '%s is a composite in the arrangement and is drawn as contours in the font' % ctx.readable(g)
                # an accented letter drawn as contours: it still has to be as wide as the letter Unicode builds it on
                cp = cp_of(row) if row else None
                parts = unicodedata.decomposition(chr(cp)).split() if cp else []
                if len(parts) == 2 and not parts[0].startswith('<') and int(parts[1], 16) in ACCENTS:
                    letter = f.cmap.get(int(parts[0], 16))
                    if letter and f.hmtx[g][0] != f.hmtx[letter][0]:
                        yield f.label, FAIL, '%s (%s) is drawn as contours and is %d wide, its base letter %s is %d' % (
                            ctx.readable(g), chr(cp), f.hmtx[g][0], letter, f.hmtx[letter][0])
                continue
            n += 1
            if row and row.get('kind') != 'composite':
                yield f.label, WARN, '%s is built from parts in the font, the arrangement says %s' % (ctx.readable(g), row.get('kind'))
            letters, accents = [], []
            for c in glyph.components:
                if c.glyphName not in f.glyf:
                    yield f.label, FAIL, '%s: its part %s is not in the font' % (ctx.readable(g), c.glyphName)
                    continue
                t = getattr(c, 'transform', ((1, 0), (0, 1)))
                (xx, xy), (yx, yy) = t
                if xx * yy - xy * yx < 0:
                    yield f.label, WARN, '%s: its part %s is flipped' % (ctx.readable(g), c.glyphName)
                elif (round(xx, 4), round(xy, 4), round(yx, 4), round(yy, 4)) != (1, 0, 0, 1):
                    yield f.label, WARN, '%s: its part %s is scaled or turned (%.3f %.3f %.3f %.3f)' % (ctx.readable(g), c.glyphName, xx, xy, yx, yy)
                if not hasattr(c, 'x'):
                    yield f.label, WARN, '%s: its part %s is hung by points, not by an offset' % (ctx.readable(g), c.glyphName)
                if f.glyf[c.glyphName].isComposite():
                    yield f.label, WARN, '%s: its part %s is itself built from parts' % (ctx.readable(g), c.glyphName)
                if f.is_empty(c.glyphName):
                    yield f.label, FAIL, '%s: its part %s has no drawing' % (ctx.readable(g), c.glyphName)
                group = ctx.row_of.get(c.glyphName, {}).get('group', '')
                (accents if group == 'latin-accents' else letters).append(c)
            if len(letters) == 1 and accents:
                base = letters[0]
                if f.hmtx[g][0] != f.hmtx[base.glyphName][0]:
                    yield f.label, FAIL, '%s is %d wide, its base letter %s is %d' % (ctx.readable(g), f.hmtx[g][0], base.glyphName, f.hmtx[base.glyphName][0])
                if (getattr(base, 'x', 0), getattr(base, 'y', 0)) != (0, 0):
                    yield f.label, FAIL, '%s: its base letter %s is moved by (%d, %d)' % (ctx.readable(g), base.glyphName, base.x, base.y)
                # what Unicode says the character is made of
                cp = cp_of(row) if row else None
                parts = unicodedata.decomposition(chr(cp)).split() if cp else []
                if len(parts) == 2 and not parts[0].startswith('<'):
                    letter, accent = chr(int(parts[0], 16)), int(parts[1], 16)
                    good = [f.cmap.get(ord(letter))] + [n_ for n_ in DOTLESS.get(letter, ())]
                    if base.glyphName not in good:
                        yield f.label, FAIL, '%s (%s) should be built on %s, and is built on %s' % (ctx.readable(g), chr(cp), letter, base.glyphName)
                    want = ACCENTS.get(accent)
                    if want and [a.glyphName for a in accents] != [want]:
                        yield f.label, FAIL, '%s (%s) should carry %s, and carries %s' % (ctx.readable(g), chr(cp), want, ' '.join(a.glyphName for a in accents))
                # the accent stands clear of the letter (a cedilla or ogonek is joined to it on purpose)
                for a in accents:
                    if a.glyphName in ('cedilla', 'ogonek') or not hasattr(a, 'x') or f.is_empty(a.glyphName) or f.is_empty(base.glyphName):
                        continue
                    if ink_gap(shifted(f.flat(a.glyphName).contours, a.x, a.y), f.flat(base.glyphName).contours) == 0:
                        yield f.label, WARN, '%s: the accent %s touches the letter %s' % (ctx.readable(g), a.glyphName, base.glyphName)
                    ab, bb = f.bounds(a.glyphName), f.bounds(base.glyphName)
                    centring[g] = (round((ab[0] + ab[2]) / 2 + a.x - (bb[0] + bb[2]) / 2), a.glyphName, base.glyphName)
            elif len(letters) != 1 and row.get('kind') == 'composite':
                yield f.label, WARN, '%s: no single base letter among its parts (%s)' % (ctx.readable(g), ' '.join(c.glyphName for c in glyph.components))
        # where the accents stand over their letters: the font's own habit, and the composites that leave it
        if centring:
            offsets = [v[0] for v in centring.values()]
            usual = max(set(offsets), key=offsets.count)
            for g, (dx, accent, letter) in centring.items():
                if abs(dx - usual) > 1:
                    yield f.label, WARN, '%s: the accent %s stands %+d from the middle of %s; in %d of the %d accented letters of this font it stands %+d' % (
                        ctx.readable(g), accent, dx, letter, offsets.count(usual), len(offsets), usual)
        yield f.label, INFO, '%d composites' % n


def check_outlines(ctx):
    for f in ctx.fonts:
        overlapping, clockwise, counter = [], 0, 0
        for g in f.order:
            glyph = f.glyf[g]
            if glyph.isComposite() or glyph.numberOfContours <= 0:
                continue
            coords, ends, flags = glyph.getCoordinates(f.glyf)
            doubled = touching = short = 0
            start = 0
            for end in ends:
                pts = [tuple(coords[i]) for i in range(start, end + 1)]
                on = [bool(flags[i] & 1) for i in range(start, end + 1)]
                start = end + 1
                if len(pts) < 3:
                    short += 1
                    continue
                doubled += sum(1 for i in range(len(pts)) if pts[i] == pts[(i + 1) % len(pts)])
                seen = {}
                for i, p in enumerate(pts):
                    if on[i]:
                        if p in seen and i - seen[p] > 1 and not (seen[p] == 0 and i == len(pts) - 1):
                            touching += 1
                        seen.setdefault(p, i)
            name = ctx.readable(g)
            if short:
                yield f.label, WARN, '%s: %d contour(s) of fewer than 3 points' % (name, short)
            if doubled:
                yield f.label, WARN, '%s: %d point(s) lie on the point before them' % (name, doubled)
            if touching:
                yield f.label, WARN, '%s: a contour passes %d time(s) through a point it has already been at' % (name, touching)
            flat = f.flat(g)
            zero = sum(1 for s in flat.segments if all(p == s[1] for p in s[2:]))
            if zero:
                yield f.label, WARN, '%s: %d segment(s) without length' % (name, zero)
            if flat.open:
                yield f.label, WARN, '%s: %d open contour(s)' % (name, flat.open)
            found = crossings(lines_of(flat.contours))
            own = sum(1 for a, b in found if a == b)
            if own:
                yield f.label, FAIL, '%s: a contour crosses itself (%d crossing(s))' % (name, own)
            areas = [area(c) for c in flat.contours]
            against = sorted({(a, b) for a, b in found if a != b and (areas[a] > 0) != (areas[b] > 0)})
            if against:
                yield f.label, WARN, '%s: %d pair(s) of contours that run in opposite directions cross each other (a counter that cuts into a stroke)' % (name, len(against))
            if any(a != b and (areas[a] > 0) == (areas[b] > 0) for a, b in found):
                overlapping.append(g)
            if areas:
                if max(areas, key=abs) > 0:
                    counter += 1
                else:
                    clockwise += 1
        if clockwise and counter:
            minority = 'counter-clockwise' if counter < clockwise else 'clockwise'
            names = [g for g in f.order if not f.glyf[g].isComposite() and f.glyf[g].numberOfContours > 0
                     and (max((area(c) for c in f.flat(g).contours), key=abs) > 0) == (minority == 'counter-clockwise')]
            yield f.label, WARN, 'the outer contours do not run one way: %d glyph(s) clockwise, %d counter-clockwise (TrueType outlines are expected clockwise). The %d %s: %s' % (
                clockwise, counter, len(names), minority, ' '.join(names))
        elif counter:
            yield f.label, WARN, 'the outer contours run counter-clockwise in every glyph; TrueType outlines are expected clockwise'
        if overlapping:
            yield f.label, INFO, '%d glyph(s) are drawn as strokes that overlap (plain overlaps, kept as drawn): %s' % (len(overlapping), ' '.join(overlapping))
    for path in ctx.sources.values():
        ufo, label = ctx.ufo(path), os.path.relpath(path, ctx.root)
        for g in ufo:
            n = sum(1 for c in g.contours if c.open)
            if n:
                yield label, WARN, '%s: %d open contour(s)' % (g.name, n)


def sweep_strings(font):
    """Plausible Thai syllables on every consonant: a wider net than the regression strings."""
    has = lambda c: ord(c) in font.cmap
    bases = [chr(c) for c in range(0x0E01, 0x0E2F) if c in font.cmap]
    lower, upper, tones = [c for c in 'ุู' if has(c)], [c for c in 'ัิีึื' if has(c)], [c for c in '่้๊๋' if has(c)]
    out = []
    for b in bases:
        out += [b + t for t in tones + ['์', '็', 'ํ', 'ฺ', 'ำ']]
        out += [b + t + 'ำ' for t in tones]
        out += [b + lo + t for lo in lower for t in [''] + tones + ['์']]
        out += [b + up + t for up in upper for t in [''] + tones]
        out += [b + 'ิ' + '์']
    return [s for s in dict.fromkeys(out) if all(has(c) for c in s)]


def check_marks(ctx):
    strings = ctx.strings()
    for f in ctx.fonts:
        os2, hhea = f.tt['OS/2'], f.tt['hhea']
        is_mark = lambda g: f.classes.get(g) == 3
        kind = lambda g: ctx.row_of.get(g, {}).get('kind', '')
        for g in f.order:
            if is_mark(g) != kind(g).startswith('mark'):
                yield f.label, FAIL, '%s: a mark in one of the font and the arrangement, and not in the other' % ctx.readable(g)
            if is_mark(g) and f.hmtx[g][0] != 0:
                yield f.label, FAIL, '%s is a mark and is %d wide' % (ctx.readable(g), f.hmtx[g][0])
        # what counts as going below the line: lower than the round letters' own overshoot
        overshoot = min([0] + [f.bounds(f.cmap[c])[1] for c in (ord('o'), 0x0E2D) if c in f.cmap and f.bounds(f.cmap[c])])
        gaps, reported, clear = {}, set(), []

        def gap(a, ax, ay, b, bx, by):
            key = (a, b, bx - ax, by - ay)
            if key not in gaps:
                gaps[key] = ink_gap(shifted(f.flat(a).contours, ax, ay), shifted(f.flat(b).contours, bx, by))
            return gaps[key]

        def placed_box(g, x, y):
            b = f.bounds(g)
            return (b[0] + x, b[1] + y, b[2] + x, b[3] + y) if b else None

        def look(text, severity):
            """One string: yields findings; returns nothing. Extremes are gathered by the caller."""
            run = f.shape(text)
            for i, (g, cluster, adv, x, y, _, _) in enumerate(run):
                if not is_mark(g) or f.is_empty(g):
                    continue
                mine = placed_box(g, x, y)
                for j, (h, cluster_h, _, hx, hy, _, _) in enumerate(run):
                    if j == i or f.is_empty(h) or (is_mark(h) and j < i):
                        continue                                  # two marks are looked at once
                    if not boxes_overlap(mine, placed_box(h, hx, hy)):
                        continue
                    where = 'in the same cluster' if cluster == cluster_h else 'of the cluster beside it'
                    d = gap(g, x, y, h, hx, hy)
                    key = (g, h, hx - x, hy - y)
                    if d == 0 and key not in reported:
                        reported.add(key)
                        yield f.label, severity, 'in %s the ink of %s touches %s %s' % (text, ctx.readable(g), ctx.readable(h), where)
                    elif d and key not in reported:
                        reported.add(key)
                        clear.append((d, text, g, h))
                if kind(g) == 'mark below':
                    for h, cluster_h, _, hx, hy, _, _ in run:
                        if cluster_h != cluster or is_mark(h) or f.is_empty(h):
                            continue
                        part = below(shifted(f.flat(h).contours, hx, hy), overshoot - 1)
                        key = ('below', g, h, hx - x, hy - y)
                        if part and boxes_overlap(mine, part) and key not in reported:
                            reported.add(key)
                            d = gap(g, x, y, h, hx, hy)
                            if d:                                 # touching ink is already reported above
                                yield f.label, WARN, 'in %s the lower vowel %s stands beside the descending part of %s, in the same height; their ink is %.0f apart' % (
                                    text, ctx.readable(g), ctx.readable(h), d)

        def extremes(text):
            top = bottom = None
            for g, _, _, x, y, _, _ in f.shape(text):
                b = f.bounds(g)
                if b:
                    top = (b[3] + y, g) if top is None or b[3] + y > top[0] else top
                    bottom = (b[1] + y, g) if bottom is None or b[1] + y < bottom[0] else bottom
            return top, bottom

        for text in strings:
            missing = [c for c in text if ord(c) not in f.cmap]
            if missing:
                yield f.label, FAIL, 'the regression string %s needs %s, which the font does not have' % (text, ' '.join('U+%04X' % ord(c) for c in missing))
            yield from look(text, FAIL)
        sweep = sweep_strings(f)
        for text in sweep:
            yield from look(text, WARN)
        yield f.label, INFO, '%d regression strings and %d further syllables looked at for touching marks' % (len(strings), len(sweep))
        if clear:
            d, text, g, h = min(clear)
            yield f.label, INFO, '%d pairs of a mark and another glyph have boxes that overlap and ink that does not touch; the closest are %.0f apart (%s and %s in %s)' % (
                len(clear), d, ctx.readable(g), ctx.readable(h), text)

        # ---- the highest and lowest ink against the line measures
        typo_on = bool(os2.fsSelection & 0x80)
        for label, texts, severity in (('the regression strings', strings, FAIL), ('the further syllables', sweep, WARN)):
            found = [(extremes(t), t) for t in texts]
            found = [(e, t) for e, t in found if e[0]]
            if not found:
                continue
            (top, top_g), top_text = max(((e[0], t) for e, t in found), key=lambda v: v[0][0])
            (bottom, bottom_g), bottom_text = min(((e[1], t) for e, t in found), key=lambda v: v[0][0])
            yield f.label, INFO, 'over %s the ink reaches %d above the line (%s in %s) and %d below (%s in %s)' % (
                label, top, ctx.readable(top_g), top_text, -bottom, ctx.readable(bottom_g), bottom_text)
            for what, up, down, sev in (('OS/2 win ascent and descent', os2.usWinAscent, -os2.usWinDescent, severity),
                                        ('hhea ascent and descent', hhea.ascent, hhea.descent, WARN),
                                        ('OS/2 typo ascender and descender', os2.sTypoAscender, os2.sTypoDescender, WARN)):
                if top > up:
                    yield f.label, sev, 'over %s the ink reaches %d above the line, %s allow %d (%s in %s)%s' % (
                        label, top, what, up, ctx.readable(top_g), top_text, ': Windows cuts it off' if 'win' in what else '')
                if bottom < down:
                    yield f.label, sev, 'over %s the ink reaches %d below the line, %s allow %d (%s in %s)%s' % (
                        label, -bottom, what, -down, ctx.readable(bottom_g), bottom_text, ': Windows cuts it off' if 'win' in what else '')
            heights = (('hhea (Apple systems, browsers)', hhea.ascent - hhea.descent + hhea.lineGap, True),
                       ('OS/2 win (Windows)', os2.usWinAscent + os2.usWinDescent, not typo_on),
                       ('OS/2 typo (Windows, when the font asks for it)', os2.sTypoAscender - os2.sTypoDescender + os2.sTypoLineGap, typo_on))
            for name, height, in_use in heights:
                if top - bottom > height:
                    yield f.label, (severity if in_use else INFO), 'two lines can collide: over %s the deepest ink (%d, %s) and the highest (%d, %s) need %d, the line height by %s is %d%s' % (
                        label, -bottom, bottom_text, top, top_text, top - bottom, name, height, '' if in_use else ' (not the measure in use)')
        if all(ord(c) in f.cmap for c in ''.join(LINE_TEST)):
            (_, lo), (hi, _) = extremes(LINE_TEST[0]), extremes(LINE_TEST[1])
            need = hi[0] - lo[0]
            for name, height, in_use in heights:
                if need > height:
                    yield f.label, (FAIL if in_use else INFO), '%s above %s: the two lines collide by %d (line height by %s: %d)' % (LINE_TEST[0], LINE_TEST[1], need - height, name, height)
            yield f.label, INFO, '%s above %s: the first reaches %d below its line, the second %d above; together %d of a line height of %d (hhea), %d (win), %d (typo)' % (
                LINE_TEST[0], LINE_TEST[1], -lo[0], hi[0], need, heights[0][1], heights[1][1], heights[2][1])
        yield f.label, INFO, 'line measures: win %d/%d, hhea %d/%d/%d, typo %d/%d/%d, typo measures %s' % (
            os2.usWinAscent, os2.usWinDescent, hhea.ascent, hhea.descent, hhea.lineGap,
            os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap, 'asked for' if typo_on else 'not asked for')
        if (hhea.ascent, hhea.descent, hhea.lineGap) != (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap):
            yield f.label, WARN, 'hhea and typo line measures differ: lines are spaced differently on Apple systems and on Windows'
        if not typo_on and (os2.usWinAscent, -os2.usWinDescent) != (hhea.ascent, hhea.descent):
            yield f.label, WARN, 'the font does not ask for the typo measures and its win measures (%d/%d) differ from hhea (%d/%d): the line height on Windows is %d, elsewhere %d' % (
                os2.usWinAscent, os2.usWinDescent, hhea.ascent, -hhea.descent, os2.usWinAscent + os2.usWinDescent, hhea.ascent - hhea.descent + hhea.lineGap)
        # every glyph on its own, unshaped
        head = f.tt['head']
        if head.yMax > os2.usWinAscent or head.yMin < -os2.usWinDescent:
            yield f.label, FAIL, 'a glyph reaches from %d to %d, the win measures allow %d to %d' % (head.yMin, head.yMax, -os2.usWinDescent, os2.usWinAscent)


def load_snapshot(ctx, name):
    path = os.path.join(ctx.tests, name)
    return read_json(path) if os.path.exists(path) else None


def lines_json(data, depth, indent=0):
    """JSON with the dictionaries opened `depth` levels deep and each entry below that on one line: easy to read in a diff."""
    if depth == 0 or not isinstance(data, dict):
        return json.dumps(data, ensure_ascii=False, sort_keys=True)
    pad = ' ' * (indent + 1)
    inner = ',\n'.join('%s%s: %s' % (pad, json.dumps(k, ensure_ascii=False), lines_json(data[k], depth - 1, indent + 1)) for k in sorted(data))
    return '{\n%s\n%s}' % (inner, ' ' * indent)


def save_snapshot(ctx, name, data, depth):
    os.makedirs(ctx.tests, exist_ok=True)
    with open(os.path.join(ctx.tests, name), 'w', encoding='utf-8') as fh:
        fh.write(lines_json(data, depth) + '\n')


def check_shaping(ctx):
    name = 'shaping-expected.json'
    now = {f.label: {t: [[g, adv, xo, yo] for g, _, adv, _, _, xo, yo in f.shape(t)] for t in ctx.strings()} for f in ctx.fonts}
    if ctx.update:
        save_snapshot(ctx, name, now, 2)
        yield 'tests/' + name, INFO, 'written from the fonts as they are: %d strings in %d fonts' % (len(ctx.strings()), len(now))
        return
    was = load_snapshot(ctx, name)
    if was is None:
        yield 'tests/' + name, FAIL, 'there is no snapshot; write one with --update-snapshots'
        return
    show = lambda run: ' '.join('%s@%d,%d+%d' % (g, xo, yo, adv) for g, adv, xo, yo in run)
    for f in ctx.fonts:
        if f.label not in was:
            yield f.label, FAIL, 'the snapshot has nothing for this font; write one with --update-snapshots'
            continue
        for t in ctx.strings():
            if t not in was[f.label]:
                yield f.label, FAIL, '%s is not in the snapshot; write one with --update-snapshots' % t
            elif was[f.label][t] != now[f.label][t]:
                yield f.label, FAIL, '%s shapes to  %s  and the snapshot says  %s' % (t, show(now[f.label][t]), show(was[f.label][t]))
        yield f.label, INFO, '%d strings compared with the snapshot (glyph@x offset,y offset+advance)' % len(ctx.strings())


def check_typing(ctx):
    """Rules 7 and 8 of features/thai.fea on their own evidence: what must change, and what must not. And the
    switch: both are the feature calt, and with calt off the text is set as typed and the six rules still work."""
    def lines(name):
        return [l.strip() for l in read(os.path.join(ctx.tests, name)).splitlines() if l.strip() and not l.startswith('#')]
    keep, correct = lines('na-kha-keep.txt'), lines('na-kha-correct.txt')
    typed, meant, mai_ek = '\u0e19\u0e30\u0e04\u0e48\u0e30', '\u0e19\u0e30\u0e04\u0e30', '\u0e48'
    twice = ['\u0e40\u0e40\u0e21\u0e48', '\u0e40\u0e40\u0e01\u0e49\u0e27', '\u0e40\u0e40\u0e25\u0e49\u0e27', '\u0e44\u0e21\u0e48\u0e40\u0e40\u0e1e\u0e07']
    as_typed = ['\u0e04\u0e48\u0e30', '\u0e19\u0e48\u0e30\u0e04\u0e48\u0e30', '\u0e19\u0e30 \u0e04\u0e48\u0e30', '\u0e19\u0e30\u200c\u0e04\u0e48\u0e30',
                '\u0e19\u0e30\u0e04\u0e48\u0e32', '\u0e19\u0e30\u0e04\u0e48\u0e30'.replace('\u0e04\u0e48', '\u0e04\u200c\u0e48')]
    for f in ctx.fonts:
        glyphs = lambda t: [g for g, *_ in f.shape(t)]
        for t in twice:
            if glyphs(t) != glyphs(t.replace('\u0e40\u0e40', '\u0e41')):
                yield f.label, FAIL, '%s: sara e typed twice is not set as sara ae' % t
        for t in correct:
            if typed not in t:
                yield 'tests/na-kha-correct.txt', FAIL, '%s does not hold the particle and the polite word with a mai ek' % t
            elif glyphs(t) != glyphs(t.replace(typed, meant)):
                yield f.label, FAIL, '%s keeps its mai ek, and here it follows the particle' % t
        for w in keep:
            if glyphs(w + typed[2:]) == glyphs(w + meant[2:]):
                yield f.label, FAIL, '%s: the mai ek after it is taken off, and this is a word, not the particle' % w
        for t in as_typed:
            if glyphs(t) == glyphs(t.replace(mai_ek, '')):
                yield f.label, FAIL, '%s loses its mai ek, and it must stay as typed' % ' '.join('U+%04X' % ord(c) for c in t)
        # the switch: with calt off nothing is corrected, and a string that holds neither mistake is set the same
        off = {'calt': False}
        glyphs_off = lambda t: [g for g, *_ in f.shape(t, off)]
        for t in twice:
            if glyphs_off(t) == glyphs(t):
                yield f.label, FAIL, '%s: with calt off, sara e typed twice is still set as sara ae' % t
        for t in correct:
            if typed in t and glyphs_off(t) == glyphs(t):
                yield f.label, FAIL, '%s: with calt off, the mai ek is still taken off' % t
        plain = [t for t in ctx.strings() if '\u0e40\u0e40' not in t and typed not in t]
        for t in plain:
            if f.shape(t, off) != f.shape(t):
                yield f.label, FAIL, '%s is set differently with calt off, and it holds neither mistake: a shaping rule leans on calt' % t
        yield f.label, INFO, '%d phrases corrected, %d words kept as typed, %d doubled sara e, %d strings left alone' % (len(correct), len(keep), len(twice), len(as_typed))
        yield f.label, INFO, 'with calt off: %d phrases and %d doubled sara e set as typed, %d other strings set the same' % (len(correct), len(twice), len(plain))


def read_kerning(tt):
    """{'first second': value} from the font's pair lookups. A pair in several lookups keeps every value."""
    out = {}
    for st in compare_tool.subtables(tt, 'PairPos'):
        if st.Format == 1:
            for first, ps in zip(st.Coverage.glyphs, st.PairSet):
                for rec in ps.PairValueRecord:
                    out.setdefault('%s %s' % (first, rec.SecondGlyph), []).append(rec.Value1.XAdvance if rec.Value1 else 0)
        else:
            firsts, seconds = {}, {}
            for g in st.Coverage.glyphs:
                firsts.setdefault(st.ClassDef1.classDefs.get(g, 0), []).append(g)
            for g, c in st.ClassDef2.classDefs.items():
                seconds.setdefault(c, []).append(g)
            for c1, rec1 in enumerate(st.Class1Record):
                for c2, rec2 in enumerate(rec1.Class2Record):
                    v = rec2.Value1.XAdvance if rec2.Value1 else 0
                    if v:
                        for a in firsts.get(c1, []):
                            for b in seconds.get(c2, []):
                                out.setdefault('%s %s' % (a, b), []).append(v)
    return {k: (v[0] if len(set(v)) == 1 else sorted(v)) for k, v in out.items() if any(v)}


def check_metrics(ctx):
    name = 'metrics-expected.json'
    now = {f.label: {'advances': {g: f.hmtx[g][0] for g in f.order}, 'kerning': read_kerning(f.tt)} for f in ctx.fonts}
    # the font's kerning is its source's kerning (this does not wait for a snapshot)
    prod = {r['name']: r['production_name'] for r in ctx.rows}
    for f in ctx.fonts:
        src = ctx.source_of(f)
        if not src:
            yield f.label, WARN, 'no source of this name in sources/'
            continue
        ufo = ctx.ufo(src)
        want = {'%s %s' % (prod.get(a, a), prod.get(b, b)): v for (a, b), v in ufo.kerning.items() if v}
        have = now[f.label]['kerning']
        for pair in sorted(set(want) | set(have)):
            if want.get(pair) != have.get(pair):
                yield f.label, FAIL, 'kerning %s: the font has %s, its source %s' % (pair, have.get(pair), want.get(pair))
        for g in ufo:
            p = prod.get(g.name, g.name)
            if p in f.glyf and f.hmtx[p][0] != g.width:
                yield f.label, FAIL, '%s is %d wide in the font and %d in its source' % (ctx.readable(p), f.hmtx[p][0], g.width)
        if ufo.groups:
            yield f.label, WARN, 'the source has kerning groups; the comparison here reads pairs only'
        # the font's mark positions are its source's anchors: top with _top, bottom with _bottom, tone with _tone
        have = compare_tool.mark_positions(f.tt, lambda n: n)
        anchors = {prod.get(g.name, g.name): {a.name: (a.x, a.y) for a in g.anchors} for g in ufo}
        is_mark = lambda p: ctx.row_of.get(p, {}).get('kind', '').startswith('mark')
        lost = {}
        for on, hook in (('top', '_top'), ('bottom', '_bottom'), ('tone', '_tone')):
            for b, ab in anchors.items():
                if on not in ab or (on == 'tone') != is_mark(b):
                    continue
                for m, am in anchors.items():
                    if hook not in am or not is_mark(m):
                        continue
                    want_at = (ab[on][0] - am[hook][0], ab[on][1] - am[hook][1])
                    got = have.get(('mark' if on == 'tone' else 'base', b, m))
                    if got is None:
                        lost.setdefault(b, set()).add(on)
                    elif got != want_at:
                        yield f.label, FAIL, '%s on %s: the font sets it at %s, the anchors of the source say %s' % (ctx.readable(m), ctx.readable(b), got, want_at)
        for b, names in sorted(lost.items()):
            yield f.label, WARN, '%s has the anchor(s) %s in the source, and no mark is attached to it in the font: the build left it out (its class in public.openTypeCategories is %s)' % (
                ctx.readable(b), ' and '.join(sorted(names)), ufo.lib.get('public.openTypeCategories', {}).get(next((n for n, p in prod.items() if p == b), b), 'not set'))
    if ctx.update:
        save_snapshot(ctx, name, now, 3)
        yield 'tests/' + name, INFO, 'written from the fonts as they are'
        return
    was = load_snapshot(ctx, name)
    if was is None:
        yield 'tests/' + name, FAIL, 'there is no snapshot; write one with --update-snapshots'
        return
    for f in ctx.fonts:
        if f.label not in was:
            yield f.label, FAIL, 'the snapshot has nothing for this font; write one with --update-snapshots'
            continue
        for what, unit in (('advances', 'advance of'), ('kerning', 'kerning')):
            a, b = was[f.label][what], now[f.label][what]
            for k in sorted(set(a) | set(b)):
                if a.get(k) != b.get(k):
                    yield f.label, FAIL, '%s %s: %s, the snapshot says %s' % (unit, k, b.get(k, 'none'), a.get(k, 'none'))
        yield f.label, INFO, '%d advances and %d kerning pairs compared with the snapshot' % (len(now[f.label]['advances']), len(now[f.label]['kerning']))


def check_licence(ctx):
    ofl_path = os.path.join(ctx.root, 'OFL.txt')
    ofl = read(ofl_path) if os.path.exists(ofl_path) else ''
    if not ofl:
        yield 'OFL.txt', FAIL, 'the licence file is missing'
    elif 'SIL OPEN FONT LICENSE Version 1.1' not in ofl:
        yield 'OFL.txt', FAIL, 'the file does not hold the SIL Open Font License, Version 1.1'
    ofl_copyright = ofl.splitlines()[0].strip() if ofl else None
    ident_path = os.path.join(ctx.root, 'sources', 'identity.json')
    identity = read_json(ident_path) if os.path.exists(ident_path) else {}
    versions = set()
    for f in ctx.fonts:
        os2, head = f.tt['OS/2'], f.tt['head']
        if os2.fsType != 0:
            yield f.label, FAIL, 'OS/2.fsType is %d: embedding is restricted. An open font needs 0' % os2.fsType
        c = f.name(0) or ''
        if not re.search(r'Reserved Font Name "?%s"?' % RESERVED_NAME, c) or not c.startswith('Copyright'):
            yield f.label, FAIL, 'name 0 does not hold the copyright with Reserved Font Name "%s": %r' % (RESERVED_NAME, c)
        if ofl_copyright and c != ofl_copyright:
            yield f.label, FAIL, 'name 0 is not the copyright line of OFL.txt: %r, OFL.txt %r' % (c, ofl_copyright)
        lic = f.name(13) or ''
        if 'SIL Open Font License' not in lic or '1.1' not in lic:
            yield f.label, FAIL, 'name 13 does not name the SIL Open Font License, Version 1.1: %r' % lic
        if (f.name(14) or '').rstrip('/') not in OFL_URLS:
            yield f.label, FAIL, 'name 14 is not the address of the OFL: %r' % f.name(14)
        # version
        v = '%.3f' % head.fontRevision
        versions.add(v)
        m = re.match(r'Version (\d+\.\d{3})', f.name(5) or '')
        if not m or m.group(1) != v:
            yield f.label, FAIL, 'name 5 is %r, head.fontRevision is %s' % (f.name(5), v)
        if v not in (f.name(3) or ''):
            yield f.label, WARN, 'name 3 (the unique name) %r does not hold the version %s' % (f.name(3), v)
        if ctx.expect_version and v != ctx.expect_version:
            yield f.label, FAIL, 'the font says version %s, expected %s' % (v, ctx.expect_version)
        if identity and '%d.%03d' % (identity.get('versionMajor', -1), identity.get('versionMinor', -1)) != v:
            yield f.label, FAIL, 'the font says version %s, sources/identity.json says %d.%03d' % (v, identity.get('versionMajor', -1), identity.get('versionMinor', -1))
        # names
        family, style = f.name(16) or f.name(1) or '', f.name(17) or f.name(2) or ''
        stem = f.label[:-4]
        if f.name(6) != stem:
            yield f.label, FAIL, 'name 6 (the PostScript name) is %r, the file is %s' % (f.name(6), stem)
        if family.replace(' ', '') + '-' + style.replace(' ', '') != stem:
            yield f.label, FAIL, 'family %r and style %r do not make the file name %s' % (family, style, stem)
        if f.name(4) != (family + ' ' + style).strip():
            yield f.label, FAIL, 'name 4 (the full name) is %r, family and style make %r' % (f.name(4), family + ' ' + style)
        if not family.startswith(RESERVED_NAME):
            yield f.label, FAIL, 'the family name %r does not begin with %s' % (family, RESERVED_NAME)
        if f.name(2) not in ('Regular', 'Italic', 'Bold', 'Bold Italic'):
            yield f.label, WARN, 'name 2 is %r: only Regular, Italic, Bold and Bold Italic work in every program' % f.name(2)
        if style == 'Regular' and (not os2.fsSelection & 0x40 or head.macStyle != 0 or os2.fsSelection & 0x21):
            yield f.label, FAIL, 'the style is Regular, the style bits say otherwise (fsSelection %d, macStyle %d)' % (os2.fsSelection, head.macStyle)
        if identity.get('openTypeOS2WeightClass') not in (None, os2.usWeightClass):
            yield f.label, FAIL, 'the weight class is %d, sources/identity.json says %d' % (os2.usWeightClass, identity['openTypeOS2WeightClass'])
        for rec in f.tt['name'].names:
            for word in FORBIDDEN_WORDS:
                if word.lower() in rec.toUnicode().lower():
                    yield f.label, FAIL, 'name %d holds %r: the maker is Worachet Deeyai / Signary' % (rec.nameID, word)
        yield f.label, INFO, '%s, %s, version %s, fsType %d' % (family, style, v, os2.fsType)
        # the source says the same
        src = ctx.source_of(f)
        if not src:
            yield f.label, FAIL, 'no source of this name in sources/'
            continue
        info, label = ctx.ufo(src).info, os.path.relpath(src, ctx.root)
        if info.openTypeOS2Type != []:
            yield label, FAIL, 'openTypeOS2Type is %s: it has to be an empty list, or a build restricts embedding (fsType 4)' % (
                'not set' if info.openTypeOS2Type is None else info.openTypeOS2Type)
        for field, nid in (('copyright', 0), ('trademark', 7), ('openTypeNameDesigner', 9), ('openTypeNameDesignerURL', 12),
                           ('openTypeNameLicense', 13), ('openTypeNameLicenseURL', 14)):
            if getattr(info, field) != f.name(nid):
                yield label, FAIL, '%s is %r, the font\'s name %d is %r' % (field, getattr(info, field), nid, f.name(nid))
            if field in identity and identity[field] != getattr(info, field):
                yield label, FAIL, '%s is %r, sources/identity.json says %r' % (field, getattr(info, field), identity[field])
        if '%d.%03d' % (info.versionMajor or 0, info.versionMinor or 0) != v:
            yield label, FAIL, 'the source says version %d.%03d, the font %s' % (info.versionMajor or 0, info.versionMinor or 0, v)
        if (info.familyName, info.styleName) != (family, style):
            yield label, FAIL, 'the source is named %r %r, the font %r %r' % (info.familyName, info.styleName, family, style)
    if len(versions) > 1:
        yield 'fonts', FAIL, 'the fonts do not say one version: %s' % ' '.join(sorted(versions))


def check_features(ctx):
    one = os.path.join(ctx.root, 'features', 'thai.fea')
    want = read(one, binary=True)
    for path in list(ctx.sources.values()) + [ctx.template]:
        label = os.path.relpath(path, ctx.root)
        fea = os.path.join(path, 'features.fea')
        if not os.path.exists(fea):
            yield label, FAIL, 'there is no features.fea'
        elif read(fea, binary=True) != want:
            yield label, FAIL, 'features.fea is not features/thai.fea byte for byte'
        else:
            yield label, INFO, 'features.fea is features/thai.fea byte for byte (%d bytes)' % len(want)


def run_build(ctx, source, out, at=None):
    """Build with tools/build.py as a user would. Returns '' or what went wrong.

    at: the time to write into the font, in seconds since 1970 (SOURCE_DATE_EPOCH); else the time of the build.
    """
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(at)) if at is not None else None
    r = subprocess.run([sys.executable, os.path.join(ctx.root, 'tools', 'build.py'), source, out], capture_output=True, text=True, env=env)
    return '' if r.returncode == 0 and os.path.exists(out) else (r.stderr.strip().splitlines() or ['no output'])[-1]


def can_read_woff2():
    try:
        import brotli                                             # noqa: F401  (WOFF2 is read with it)
        return True
    except ImportError:
        return False


def woff2_differs(font, data):
    """'' when the WOFF2 file holds the same font, else what is wrong with it."""
    try:
        w = TTFont(io.BytesIO(data))
        return 'it is not a WOFF2 file' if w.flavor != 'woff2' else same_font(font.tt, w)
    except Exception as e:                                        # a file that does not open is a finding, not a crash
        return 'it does not open (%s)' % e


def check_build(ctx):
    for f in ctx.fonts:
        web = f.path[:-4] + '.woff2'
        if os.path.exists(web):
            if not can_read_woff2():
                yield os.path.basename(web), WARN, 'skipped: brotli is not installed, so the WOFF2 file was not opened'
                continue
            wrong = woff2_differs(f, read(web, binary=True))
            if wrong:
                yield os.path.basename(web), FAIL, 'is not the font %s: %s' % (f.label, wrong)
            else:
                yield os.path.basename(web), INFO, 'holds the same font as %s' % f.label
    with tempfile.TemporaryDirectory() as tmp:
        for f in ctx.fonts:
            src = ctx.source_of(f)
            if not src:
                yield f.label, FAIL, 'no source of this name in sources/'
                continue
            out = os.path.join(tmp, f.label)
            wrong = run_build(ctx, src, out)
            if wrong:
                yield f.label, FAIL, 'its source does not build: %s' % wrong
                continue
            said = io.StringIO()
            bad = compare_tool.compare(f.path, out, os.path.join(ctx.root, 'structure', 'glyphs.csv'), out=said)
            for b in bad[:20]:
                yield f.label, FAIL, 'the font in fonts/ is not what its source builds: %s' % b
            if len(bad) > 20:
                yield f.label, FAIL, '... and %d more differences between the font in fonts/ and a build of its source' % (len(bad) - 20)
            fresh = TTFont(out)
            for table, fields in (('OS/2', ('fsType', 'fsSelection', 'usWeightClass', 'achVendID')), ('head', ('fontRevision', 'macStyle'))):
                for field in fields:
                    if getattr(f.tt[table], field) != getattr(fresh[table], field):
                        yield f.label, FAIL, 'the font in fonts/ is not what its source builds: %s.%s is %s, a build gives %s' % (
                            table, field, getattr(f.tt[table], field), getattr(fresh[table], field))
            names = lambda tt: {(n.nameID, n.platformID, n.langID): n.toUnicode() for n in tt['name'].names}
            if names(f.tt) != names(fresh):
                yield f.label, FAIL, 'the font in fonts/ is not what its source builds: the name records differ'
            if not bad:
                yield f.label, INFO, 'is what %s builds: %s' % (os.path.relpath(src, ctx.root), said.getvalue().splitlines()[3].strip())
            # and byte for byte, when built at the time the font in fonts/ states (1904 is where a font's clock starts)
            again = os.path.join(tmp, 'again-' + f.label)
            if not run_build(ctx, src, again, at=f.tt['head'].modified - 2082844800):
                if read(again, binary=True) == read(f.path, binary=True):
                    yield f.label, INFO, 'is byte for byte what its source builds at the time the font states (sha256 %s)' % hashlib.sha256(read(f.path, binary=True)).hexdigest()[:16]
                elif not bad:
                    yield f.label, WARN, 'holds what its source builds, but not byte for byte: it was built with other versions of the packages than those installed here (requirements.txt)'


def check_template(ctx):
    label = os.path.relpath(ctx.template, ctx.root)
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'template.ttf')
        wrong = run_build(ctx, ctx.template, out)
        if wrong:
            yield label, FAIL, 'does not build with tools/build.py: %s' % wrong
            return
        t = Built(out)
        if t.tt['OS/2'].fsType != 0:
            yield label, FAIL, 'a font built from the template has OS/2.fsType %d: embedding is restricted. openTypeOS2Type has to be an empty list in the template' % t.tt['OS/2'].fsType
        drawn = [g for g in t.order if t.glyf[g].numberOfContours > 0]
        if drawn:
            yield label, FAIL, '%d glyph(s) have contours: %s' % (len(drawn), ' '.join(drawn[:20]))
        expected = [r['production_name'] for r in ctx.rows]
        if t.order != expected:
            yield label, FAIL, 'the glyphs or their order are not those of the arrangement'
        for f in ctx.fonts:
            if t.order != f.order:
                yield label, FAIL, 'the glyphs or their order are not those of %s' % f.label
            if set(t.cmap.items()) != set(f.cmap.items()):
                yield label, FAIL, 'the characters mapped are not those of %s' % f.label
            for g in f.order:
                if g in t.glyf and t.glyf[g].isComposite() != f.glyf[g].isComposite():
                    yield label, FAIL, '%s is built from parts in one of the template and %s, and not in the other' % (g, f.label)
        for text, want in TEMPLATE_EXPECTS.items():
            got = [g for g, *_ in t.shape(text)]
            if got != want:
                yield label, FAIL, '%s shapes to %s, expected %s' % (text, ' '.join(got), ' '.join(want))
        info = ctx.ufo(ctx.template).info
        if RESERVED_NAME in (info.copyright or '') or RESERVED_NAME in (info.familyName or ''):
            yield label, WARN, 'the template carries the name %s (%r, %r): a font drawn in it is to have a name of its own' % (RESERVED_NAME, info.familyName, info.copyright)
        yield label, INFO, 'builds: %d glyphs, %d contours, %s' % (len(t.order), len(drawn), '; '.join('%s is %s' % (k, ' '.join(g for g, *_ in t.shape(k))) for k in TEMPLATE_EXPECTS))


def same_font(a, b):
    """'' when the two fonts hold the same tables, else what differs. For a WOFF2 beside its TTF."""
    if sorted(a.keys()) != sorted(b.keys()):
        return 'the tables are %s and %s' % (' '.join(sorted(a.keys())), ' '.join(sorted(b.keys())))
    for tag in a.keys():
        if tag == 'GlyphOrder':
            if a.getGlyphOrder() != b.getGlyphOrder():
                return 'the glyph order differs'
        elif tag in ('glyf', 'loca'):
            continue
        elif tag == 'head':
            # a WOFF2 file sets one flag of its own (bit 11) and the time it was written
            fields = [k for k in vars(a['head']) if k not in ('checkSumAdjustment', 'tableTag', 'modified', 'flags')]
            if any(getattr(a['head'], k) != getattr(b['head'], k, None) for k in fields) or (a['head'].flags ^ b['head'].flags) & ~0x0800:
                return 'the head table differs'
        elif a.getTableData(tag) != b.getTableData(tag):
            return 'the table %s differs' % tag
    ga, gb = a['glyf'], b['glyf']
    for g in a.getGlyphOrder():
        x, y = ga[g], gb[g]
        if x.isComposite() != y.isComposite():
            return 'the glyph %s differs' % g
        if x.isComposite():
            if compare_tool.parts(x, lambda n: n) != compare_tool.parts(y, lambda n: n):
                return 'the glyph %s differs' % g
        elif x.numberOfContours != y.numberOfContours or (x.numberOfContours > 0 and (
                list(x.coordinates) != list(y.coordinates) or list(x.endPtsOfContours) != list(y.endPtsOfContours)
                or [v & 1 for v in x.flags] != [v & 1 for v in y.flags])):
            return 'the glyph %s differs' % g
    return ''


def check_zip(ctx):
    label = os.path.basename(ctx.zip_path)
    if not os.path.exists(ctx.zip_path):
        yield label, FAIL, 'the archive is not there: %s' % ctx.zip_path
        return
    try:
        with zipfile.ZipFile(ctx.zip_path) as z:
            broken = z.testzip()
            names = z.namelist()
            data = {n: z.read(n) for n in names if not n.endswith('/')} if not broken else {}
    except zipfile.BadZipFile as e:
        yield label, FAIL, 'is not a zip archive (%s)' % e
        return
    if broken:
        yield label, FAIL, 'the archive is damaged at %s' % broken
        return
    stems = [f.label[:-4] for f in ctx.fonts]
    expected = {s + ext for s in stems for ext in ('.ttf', '.woff2')} | {'OFL.txt', 'README.txt'}
    files = {}
    for n in names:
        base = os.path.basename(n.rstrip('/'))
        if '__MACOSX' in n.split('/') or base == '.DS_Store' or base.startswith('._'):
            yield label, FAIL, 'holds %s, which a Mac left behind' % n
        elif n.endswith('/'):
            continue
        elif base not in expected:
            yield label, FAIL, 'holds %s, which is not a release file' % n
        elif base in files:
            yield label, FAIL, 'holds %s twice: %s and %s' % (base, files[base], n)
        else:
            files[base] = n
    for base in sorted(expected - set(files)):
        yield label, FAIL, 'does not hold %s' % base
    can_woff2 = can_read_woff2()
    if not can_woff2:
        yield label, WARN, 'skipped: brotli is not installed, so the WOFF2 files were not opened'
    for f in ctx.fonts:
        stem = f.label[:-4]
        if stem + '.ttf' in files:
            if data[files[stem + '.ttf']] != read(f.path, binary=True):
                yield label, FAIL, '%s is not the file in fonts/ byte for byte' % files[stem + '.ttf']
            else:
                yield label, INFO, '%s is the file in fonts/ byte for byte (sha256 %s)' % (
                    files[stem + '.ttf'], hashlib.sha256(read(f.path, binary=True)).hexdigest()[:16])
        web = f.path[:-4] + '.woff2'
        if stem + '.woff2' in files and os.path.exists(web):
            if data[files[stem + '.woff2']] != read(web, binary=True):
                yield label, FAIL, '%s is not the file in fonts/ byte for byte' % files[stem + '.woff2']
            else:
                yield label, INFO, '%s is the file in fonts/ byte for byte' % files[stem + '.woff2']
        if stem + '.woff2' in files and can_woff2:
            wrong = woff2_differs(f, data[files[stem + '.woff2']])
            if wrong:
                yield label, FAIL, '%s is not the font in fonts/: %s' % (files[stem + '.woff2'], wrong)
            else:
                yield label, INFO, '%s holds the same font as fonts/%s' % (files[stem + '.woff2'], f.label)
    if 'OFL.txt' in files:
        ofl = read(os.path.join(ctx.root, 'OFL.txt'), binary=True)
        if data[files['OFL.txt']].replace(b'\r\n', b'\n') != ofl.replace(b'\r\n', b'\n'):
            yield label, FAIL, '%s is not the OFL.txt of the repository' % files['OFL.txt']
    if 'README.txt' in files:
        text = data[files['README.txt']].decode('utf-8', 'replace')
        if not text.strip():
            yield label, FAIL, '%s is empty' % files['README.txt']
        if 'Open Font License' not in text and 'OFL' not in text:
            yield label, WARN, '%s does not name the licence' % files['README.txt']
        for word in FORBIDDEN_WORDS:
            if word.lower() in text.lower():
                yield label, FAIL, '%s holds %r: the maker is Worachet Deeyai / Signary' % (files['README.txt'], word)
        for v in sorted({'%.3f' % f.tt['head'].fontRevision for f in ctx.fonts}):
            if v not in text:
                yield label, WARN, '%s does not name the version %s' % (files['README.txt'], v)


CHECKS = [
    ('coverage', 'Characters and glyph order against structure/glyphs.csv', check_coverage),
    ('empty', 'Glyphs without a drawing', check_empty),
    ('components', 'Composites: parts, scale, base letter and width', check_components),
    ('outlines', 'Outlines: doubled points, empty segments, crossings', check_outlines),
    ('marks', 'Thai marks: touching ink, descending strokes, line measures', check_marks),
    ('shaping', 'Shaping of the regression strings against the snapshot', check_shaping),
    ('typing', 'The two typing corrections: what changes and what stays', check_typing),
    ('metrics', 'Advances and kerning against the snapshot and the sources', check_metrics),
    ('licence', 'Licence, names and version', check_licence),
    ('features', 'One feature code in every source', check_features),
    ('build', 'The fonts in fonts/ are what the sources build', check_build),
    ('template', 'The template builds, is empty and shapes Thai', check_template),
    ('zip', 'The release archive', check_zip),
]


def run(ctx, only=None):
    """Run the checks. Returns (findings, per-check summary)."""
    findings, summary = [], []
    for cid, title, fn in CHECKS:
        if only and cid not in only:
            continue
        if cid == 'zip' and not ctx.zip_path:
            summary.append(dict(id=cid, title=title, skipped='no --zip given'))
            continue
        try:
            mine = [dict(font=font, check=cid, severity=sev, message=msg) for font, sev, msg in fn(ctx)]
        except Exception as e:                                    # a check that breaks is itself a fail, and the rest still run
            mine = [dict(font='', check=cid, severity=FAIL, message='the check could not run: %s: %s' % (type(e).__name__, e))]
        findings += mine
        summary.append(dict(id=cid, title=title))
    findings = known_issues(ctx, findings, [s['id'] for s in summary if 'skipped' not in s])
    for s in summary:
        if 'skipped' not in s:
            s.update({sev: sum(1 for m in findings if m['check'] == s['id'] and m['severity'] == sev) for sev in (FAIL, KNOWN, WARN, INFO)})
    return findings, summary


def known_issues(ctx, findings, ran):
    """Mark the fails that tests/known-issues.json names. An entry names its check, optionally the font, and a
    part of the message; it has to say why the fault stays and which version is to mend it."""
    path = os.path.join(ctx.root, 'tests', 'known-issues.json')
    if not os.path.exists(path):
        return findings
    for n, entry in enumerate(read_json(path).get('known', [])):
        where = 'tests/known-issues.json, entry %d' % (n + 1)
        if not all(str(entry.get(k, '')).strip() for k in ('check', 'contains', 'why', 'planned')):
            findings.append(dict(font='', check=entry.get('check') or 'coverage', severity=FAIL, message='%s needs check, contains, why and planned' % where))
            continue
        if entry['check'] not in ran:
            continue
        hit = False
        for m in findings:
            if (m['severity'] in (FAIL, KNOWN) and m['check'] == entry['check'] and entry['contains'] in m['message']
                    and (not entry.get('font') or entry['font'] == m['font'])):
                hit = True
                if m['severity'] == FAIL:
                    m['severity'], m['known'] = KNOWN, dict(why=entry['why'], planned=entry['planned'])
        if not hit:
            findings.append(dict(font=entry.get('font', ''), check=entry['check'], severity=WARN,
                                 message='%s is no longer found (%r): take it off the list' % (where, entry['contains'])))
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--json', help='also write every finding to this file')
    ap.add_argument('--zip', help='a release archive to check as well')
    ap.add_argument('--update-snapshots', action='store_true', help='write tests/shaping-expected.json and tests/metrics-expected.json from the fonts as they are')
    ap.add_argument('--expect-version', help='the version the fonts have to state, for example 1.001')
    ap.add_argument('--only', nargs='+', choices=[c[0] for c in CHECKS], help='run these checks only')
    ap.add_argument('--fonts-dir', help='check the fonts of this folder (default: fonts/)')
    ap.add_argument('--all', action='store_true', help='print every finding (default: at most 25 a check and severity; the JSON always has all)')
    a = ap.parse_args()
    ctx = Context(ROOT, a.fonts_dir, a.zip, a.update_snapshots, a.expect_version)
    findings, summary = run(ctx, a.only)
    for s in summary:
        if 'skipped' in s:
            print('\n%-11s %s\n  skipped: %s' % (s['id'], s['title'], s['skipped']))
            continue
        print('\n%-11s %s\n  %s' % (s['id'], s['title'], 'fail %d, known %d, warn %d, info %d' % (s[FAIL], s[KNOWN], s[WARN], s[INFO])))
        for sev in (FAIL, KNOWN, WARN, INFO):
            mine = [m for m in findings if m['check'] == s['id'] and m['severity'] == sev]
            for m in mine if a.all else mine[:25]:
                print('  %-5s %s%s%s' % (sev, m['font'] + ': ' if m['font'] else '', m['message'],
                                         ' [put off to %s: %s]' % (m['known']['planned'], m['known']['why']) if 'known' in m else ''))
            if not a.all and len(mine) > 25:
                print('  %-4s ... and %d more (--all or --json shows them)' % (sev, len(mine) - 25))
    total = {s: sum(1 for m in findings if m['severity'] == s) for s in (FAIL, KNOWN, WARN, INFO)}
    print('\n%s: fail %d, known %d, warn %d, info %d' % ('FAILED' if total[FAIL] else 'passed', total[FAIL], total[KNOWN], total[WARN], total[INFO]))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as fh:
            json.dump(dict(tool='tools/qa.py', date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                           fonts=[f.label for f in ctx.fonts], summary=total, checks=summary, findings=findings),
                      fh, ensure_ascii=False, indent=1)
            fh.write('\n')
    sys.exit(1 if total[FAIL] else 0)


if __name__ == '__main__':
    main()
