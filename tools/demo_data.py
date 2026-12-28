"""Write the data the demo page draws from: every glyph of both fonts as an outline, and the shaping examples.

    python3 tools/demo_data.py            # fonts/*.ttf + structure/glyphs.csv  ->  demo/data.js

The demo (index.html) shows text in the fonts themselves, but two things a browser cannot show from a font:
the glyphs that are never typed (the helpers), and what a word looks like with one step of shaping switched off.
So the outlines are written out here, and each example is shaped by HarfBuzz twice: with that step and without.

Shaping has two steps, and the examples keep them apart. Substitution: the six rules of features/thai.fea
(the ccmp feature) swap one form of a glyph for another. Positioning: the mark and mkmk features, written by
the build from the anchors, say where each mark then sits. The two typing corrections of the same feature code
(the calt feature) follow as examples of their own.

Nothing here counts on a number of glyphs or on which of them are drawn: both come from structure/glyphs.csv
and from the fonts as they are when this runs. Run it again after any change to a font.
"""
import csv
import json
import os
import sys

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLES = [('loopless', 'OpenEkkamai Regular', 'OpenEkkamai-Regular.ttf'), ('looped', 'OpenEkkamai Looped Regular', 'OpenEkkamaiLooped-Regular.ttf')]
# (id, title, what it does, the word, the feature that is switched off for the left-hand picture, the kind of step,
#  the words under the left-hand picture, and for a correction the places in the set word that are drawn in gold)
# 'swap' is substitution: one of the six ccmp rules of features/thai.fea puts another form of a glyph in.
# 'place' is positioning: no glyph changes, an anchor says where a mark sits (mark and mkmk, written by the build).
# 'type' is a typing correction: a rule of the calt feature shows what was meant, and the text stays as typed. The word has fewer
# glyphs afterwards, so the page cannot find the changed place by itself: it is given here.
# The page is set in the fonts themselves, so a title that names the mistyped word holds a zero-width non-joiner
# (\u200c) in it: without one the font would correct its own title.
RULES = [
    ('am', 'Sara am is taken apart', 'ำ is one key, but a ring and an า. The ring gets its own form, set to sit beside the า, and a tone mark typed before the ำ goes onto it.', 'น้ำ', 'ccmp', 'swap', 'Rule off'),
    ('less', 'ญ and ฐ give up their lower part', 'A lower vowel stands where the letter\'s lower part was.', 'ญู', 'ccmp', 'swap', 'Rule off'),
    ('low', 'A lower vowel goes lower', 'Under ฎ ฏ ฤ ฦ, whose own stroke goes below the line, the vowel takes a second, lower form.', 'ฎุ', 'ccmp', 'swap', 'Rule off'),
    ('short', 'ฬ makes room', 'Its tail is cut short when an upper mark follows.', 'ฬี', 'ccmp', 'swap', 'Rule off'),
    ('narrow', 'Marks step aside for a tall stroke', 'After ป ฝ ฟ every upper mark takes a form set further left.', 'ปั้น', 'ccmp', 'swap', 'Rule off'),
    ('back', 'A wide mark steps back', 'ใ ไ โ are written before the next letter and are taller than it. A wide mark that would run into one takes a form set back from it.', 'ได้ใจ', 'ccmp', 'swap', 'Rule off'),
    ('stack', 'Then the marks are placed', 'Positioning, not a swap: no glyph changes. A tone mark sits low over a bare consonant. Over an upper vowel, the vowel\'s tone anchor lifts it.', 'กี่', 'mkmk', 'place', 'Tone anchor off'),
    ('ee', 'เ typed twice is shown as แ', 'A typing correction. แ is one key, and it is often typed as two เ. The font shows the แ; the text stays as typed.', 'เเม่', 'calt', 'type', 'As typed', [0]),
    ('nakha', 'นะ\u200cค่ะ is shown as นะคะ', 'A typing correction. After the particle นะ the polite word is คะ, without a tone mark. The font takes the mark off; the text stays as typed. A word that only ends in นะ keeps its ค่ะ: ชนะค่ะ.', 'นะค่ะ', 'calt', 'type', 'As typed', [2]),
]
# The groups of structure/glyphs.csv whose characters build a Thai syllable, for measuring how far text can reach
BASES, BELOW, ABOVE, TONES = 'thai-consonants', 'thai-marks-below', 'thai-marks-above', 'thai-tone-marks'
SARA_AM = 'saraAm-thai'


def syllables(rows):
    """Every consonant with every lower vowel, upper mark and tone mark it can carry, and with sara am."""
    def chars(group):
        return [r['character'] for r in rows if r['group'] == group and r['character']]
    am = [r['character'] for r in rows if r['name'] == SARA_AM and r['character']]
    for base in chars(BASES):
        for below in [''] + chars(BELOW):
            for tone in [''] + chars(TONES):
                for above in [''] + chars(ABOVE):
                    yield base + below + above + tone
                for a in am:
                    yield base + below + tone + a


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'structure', 'glyphs.csv'), encoding='utf-8')))
    nice = {r['production_name']: r['name'] for r in rows}
    groups = []
    import importlib.util
    spec = importlib.util.spec_from_file_location('arrange', os.path.join(ROOT, 'tools', 'arrange.py'))
    arrange = importlib.util.module_from_spec(spec); spec.loader.exec_module(arrange)
    count = {}
    for r in rows:
        count[r['group']] = count.get(r['group'], 0) + 1
    groups = [[g, text, count.get(g, 0)] for g, text in arrange.GROUPS]
    data = dict(groups=groups,
                glyphs=[dict(n=r['name'], p=r['production_name'], u=r['unicode'], c=r['character'], g=r['group'], k=r['kind'], t=r['note']) for r in rows],
                styles={}, rules=[dict(id=r[0], title=r[1], text=r[2], word=r[3], off=r[4], kind=r[5], label=r[6], runs={}, **(dict(gold=r[7]) if len(r) > 7 else {})) for r in RULES])
    reach = {}
    for key, label, file in STYLES:
        path = os.path.join(ROOT, 'fonts', file)
        font = TTFont(path)
        gs = font.getGlyphSet()
        # the font and the arrangement must name the same glyphs: say which differ, rather than fail further down
        in_font, in_csv = set(font.getGlyphOrder()), set(nice)
        if in_font != in_csv:
            sys.exit('%s and structure/glyphs.csv do not hold the same glyphs.\n  only in the font: %s\n  only in glyphs.csv: %s\n'
                     'Bring the two together, then run this again.'
                     % (file, ' '.join(sorted(in_font - in_csv)) or 'none', ' '.join(sorted(in_csv - in_font)) or 'none'))
        anchors = {}
        gp = font['GPOS'].table
        for lk in gp.LookupList.Lookup:
            for st in lk.SubTable:
                st = getattr(st, 'ExtSubTable', st)
                kind = type(st).__name__
                if kind == 'MarkBasePos':
                    marks = st.MarkCoverage.glyphs
                    name = 'bottom' if all(nice[m].split('.')[0] in ('saraU-thai', 'saraUu-thai', 'phinthu-thai') for m in marks) else 'top'
                    for g, r in zip(marks, st.MarkArray.MarkRecord):
                        anchors.setdefault(g, {})['_' + name] = [r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate]
                    for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                        anchors.setdefault(g, {})[name] = [r.BaseAnchor[0].XCoordinate, r.BaseAnchor[0].YCoordinate]
                elif kind == 'MarkMarkPos':
                    for g, r in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord):
                        anchors.setdefault(g, {})['_tone'] = [r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate]
                    for g, r in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                        anchors.setdefault(g, {})['tone'] = [r.Mark2Anchor[0].XCoordinate, r.Mark2Anchor[0].YCoordinate]
        glyphs = {}
        for r in rows:
            p = r['production_name']
            pen = SVGPathPen(gs, ntos=lambda v: str(int(round(v))))
            gs[p].draw(pen)
            bp = BoundsPen(gs)
            gs[p].draw(bp)
            g = dict(d=pen.getCommands(), w=font['hmtx'][p][0])
            if bp.bounds:
                g['b'] = [int(round(v)) for v in bp.bounds]
            if p in anchors:
                g['a'] = anchors[p]
            glyphs[r['name']] = g
        os2 = font['OS/2']
        data['styles'][key] = dict(name=label, file='fonts/' + file, glyphs=glyphs)
        data['metrics'] = dict(upm=font['head'].unitsPerEm, x=os2.sxHeight, cap=os2.sCapHeight, thai=600, ascent=os2.sTypoAscender, descent=os2.sTypoDescender)
        hbfont = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

        def run(text, off=None):
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(hbfont, buf, {off: False} if off else {})
            x, out = 0, []
            for i, pos in zip(buf.glyph_infos, buf.glyph_positions):
                out.append([nice[hbfont.glyph_to_string(i.codepoint)], x + pos.x_offset, pos.y_offset])
                x += pos.x_advance
            return dict(g=out, w=x)
        for rule in data['rules']:
            rule['runs'][key] = dict(off=run(rule['word'], rule['off']), on=run(rule['word']))

        # How far below and above the baseline the ink of this font can reach: every glyph as drawn, and every
        # Thai syllable as shaped (a mark is moved by its anchor, so the drawings alone do not tell).
        # The demo's tester takes its line height from this, so two lines of text never touch.
        low = min([g['b'][1] for g in glyphs.values() if 'b' in g] + [0])
        high = max([g['b'][3] for g in glyphs.values() if 'b' in g] + [0])
        lowest = highest = ''
        for text in syllables(rows):
            for name, _, y in run(text)['g']:
                b = glyphs[name].get('b')
                if b and y + b[1] < low:
                    low, lowest = y + b[1], text
                if b and y + b[3] > high:
                    high, highest = y + b[3], text
        data['styles'][key]['reach'] = [low, high]
        reach[key] = (low, lowest, high, highest)
    out = os.path.join(ROOT, 'demo', 'data.js')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write('// Written by tools/demo_data.py from fonts/ and structure/glyphs.csv. Do not edit by hand.\n')
        fh.write('window.OPEN_EKKAMAI = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('%s  %.0f KB  glyphs %d x %d styles  examples %d' % (os.path.relpath(out, ROOT), os.path.getsize(out) / 1024, len(rows), len(STYLES), len(RULES)))
    for rule in data['rules']:
        for key, _, _ in STYLES:
            a, b = rule['runs'][key]['off'], rule['runs'][key]['on']
            print('  %-7s %-8s %s  off: %s | on: %s%s' % (rule['id'], key, rule['word'], ' '.join(g[0] for g in a['g']), ' '.join(g[0] for g in b['g']), '   (SAME: the picture would show nothing)' if a == b else ''))
    for key, _, _ in STYLES:
        low, lowest, high, highest = reach[key]
        print('  reach   %-8s lowest %d %s  highest %d %s' % (key, low, lowest or '(a glyph as drawn)', high, highest or '(a glyph as drawn)'))


if __name__ == '__main__':
    main()
