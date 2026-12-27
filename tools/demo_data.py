"""Write the data the demo page draws from: every glyph of both fonts as an outline, and the shaping examples.

    python3 tools/demo_data.py            # fonts/*.ttf + structure/glyphs.csv  ->  demo/data.js

The demo (index.html) shows text in the fonts themselves, but two things a browser cannot show from a font:
the glyphs that are never typed (the helpers), and what a word looks like with a shaping rule switched off.
So the outlines are written out here, and each example is shaped by HarfBuzz twice: with the rule and without.
"""
import csv
import json
import os

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLES = [('loopless', 'OpenEkkamai Regular', 'OpenEkkamai-Regular.ttf'), ('looped', 'OpenEkkamai Looped Regular', 'OpenEkkamaiLooped-Regular.ttf')]
# (id, title, what it does, the word, the feature that is switched off for the left-hand picture)
RULES = [
    ('am', 'Sara am is taken apart', 'ำ is one key, but a ring and an า. The ring gets its own form, set to sit beside the า, and a tone mark typed before the ำ goes onto it.', 'น้ำ', 'ccmp'),
    ('less', 'ญ and ฐ give up their lower part', 'A lower vowel stands where the letter\'s lower part was.', 'ญู', 'ccmp'),
    ('low', 'A lower vowel goes lower', 'Under ฎ ฏ ฤ ฦ, whose own stroke goes below the line, the vowel takes a second, lower form.', 'ฎุ', 'ccmp'),
    ('short', 'ฬ makes room', 'Its tail is cut short when an upper mark follows.', 'ฬี', 'ccmp'),
    ('narrow', 'Marks step aside for a tall stroke', 'After ป ฝ ฟ every upper mark takes a form set further left.', 'ปั้น', 'ccmp'),
    ('stack', 'Then the marks are placed', 'A tone mark over a bare consonant sits low. Over an upper vowel it is lifted onto the vowel\'s tone anchor.', 'กี่', 'mkmk'),
]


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
                styles={}, rules=[dict(id=i, title=t, text=x, word=w, off=f, runs={}) for i, t, x, w, f in RULES])
    for key, label, file in STYLES:
        path = os.path.join(ROOT, 'fonts', file)
        font = TTFont(path)
        gs = font.getGlyphSet()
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


if __name__ == '__main__':
    main()
