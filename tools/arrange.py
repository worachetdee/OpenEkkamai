"""Arrange the glyphs of a Thai + Latin font: ordered groups, readable names, and a list of what to clean out.

    python3 tools/arrange.py FONT.ttf [OUT_DIR]        # writes OUT_DIR/glyphs.csv and OUT_DIR/cleaned-out.csv

Reads a compiled font and writes the arrangement this repository uses:

  - every glyph in one of the groups below, in a fixed order;
  - a readable name for it (Thai names come from the Unicode character names: THAI CHARACTER KO KAI is
    koKai-thai) and the production name a built font should carry (uni0E01);
  - the helper glyphs Thai needs (a mark's second form, a letter without its lower part) kept next to their
    parents, each with the reason it exists;
  - what does not belong in a clean source: glyphs with no code point that nothing refers to, and code points
    that point at the wrong glyph.

Nothing is drawn or changed here: this only reads.
"""
import csv
import os
import sys
import unicodedata

from fontTools import agl
from fontTools.ttLib import TTFont

GROUPS = [
    ('technical', 'Glyphs every font needs: the missing-glyph box, the spaces, the dotted circle marks sit on'),
    ('latin-uppercase', 'A to Z'),
    ('latin-lowercase', 'a to z and the dotless i that accents sit on'),
    ('latin-accents', 'The accents, drawn once and reused in every accented letter'),
    ('latin-uppercase-accented', 'Built from a capital and an accent'),
    ('latin-lowercase-accented', 'Built from a small letter and an accent'),
    ('figures', '0 to 9, superior figures and fractions'),
    ('punctuation', 'Points, quotes, dashes and brackets'),
    ('symbols', 'Currency, mathematics and other signs'),
    ('thai-consonants', 'The 44 consonants and the two vowel letters that stand like consonants'),
    ('thai-vowels-leading', 'Vowels written before their consonant'),
    ('thai-vowels-following', 'Vowels written after their consonant'),
    ('thai-marks-above', 'Vowels and signs written above a consonant: no width of their own'),
    ('thai-marks-below', 'Vowels written below a consonant: no width of their own'),
    ('thai-tone-marks', 'Tone marks and the cancellation mark: above the consonant, or above an upper vowel'),
    ('thai-signs', 'Thai punctuation and the baht sign'),
    ('thai-figures', 'Thai figures 0 to 9'),
    ('thai-helpers', 'Second forms that shaping swaps in. Never typed, never given a code point'),
]
LEADING = {0x0E40, 0x0E41, 0x0E42, 0x0E43, 0x0E44}
FOLLOWING = {0x0E30, 0x0E32, 0x0E33, 0x0E45}
ABOVE = {0x0E31, 0x0E34, 0x0E35, 0x0E36, 0x0E37, 0x0E47, 0x0E4D, 0x0E4E}
BELOW = {0x0E38, 0x0E39, 0x0E3A}
TONES = {0x0E48, 0x0E49, 0x0E4A, 0x0E4B, 0x0E4C}
TECHNICAL = {0x20, 0xA0, 0x200B, 0x25CC}
SIGNS_NOT_LETTERS = {0xB5, 0x3C0}                      # micro and pi are letters to Unicode, signs in a text font
ACCENTS = {0x60, 0xA8, 0xAF, 0xB4, 0xB8, 0x2C6, 0x2C7, 0x2DA, 0x2DC}
# what each helper suffix is for (the role is the same in any Thai font; the suffix is this family's own)
HELPERS = [
    ('.less', 'The letter without its lower part. Swapped in when a lower vowel follows, so the vowel takes that place'),
    ('.short', 'The letter with its tail cut short. Swapped in when an upper mark follows, so the mark has room'),
    ('.am', 'The ring of sara am, set where it sits beside the following aa. Sara am is taken apart into this ring and aa, so a tone mark can stand on the ring'),
    ('.narrow', 'The mark set further left. Swapped in after a letter with a tall stroke, so the mark clears the stroke'),
    ('.back', 'The mark set back from the letter that follows. Swapped in before a tall leading vowel, so the mark clears it'),
    ('.low', 'The lower vowel set lower. Swapped in under a letter whose own stroke goes below the line'),
]


def thai_name(cp):
    n = unicodedata.name(chr(cp))
    for pre in ('THAI CHARACTER ', 'THAI DIGIT ', 'THAI CURRENCY SYMBOL '):
        if n.startswith(pre):
            n = n[len(pre):]
            break
    w = n.replace('-', '').lower().split()
    return w[0] + ''.join(x.capitalize() for x in w[1:]) + '-thai'


def readable(cp):
    if 0x0E00 <= cp <= 0x0E7F:
        return thai_name(cp)
    return agl.UV2AGL.get(cp) or 'uni%04X' % cp


def production(cp):
    if 0x0E00 <= cp <= 0x0E7F:
        return 'uni%04X' % cp
    return agl.UV2AGL.get(cp) or 'uni%04X' % cp


def group_of(cp, components):
    if cp in TECHNICAL:
        return 'technical'
    if 0x0E00 <= cp <= 0x0E7F:
        if 0x0E01 <= cp <= 0x0E2E:
            return 'thai-consonants'
        for members, g in ((LEADING, 'thai-vowels-leading'), (FOLLOWING, 'thai-vowels-following'), (ABOVE, 'thai-marks-above'),
                           (BELOW, 'thai-marks-below'), (TONES, 'thai-tone-marks')):
            if cp in members:
                return g
        return 'thai-figures' if 0x0E50 <= cp <= 0x0E59 else 'thai-signs'
    cat = unicodedata.category(chr(cp))
    if cp in ACCENTS:
        return 'latin-accents'
    if cp in SIGNS_NOT_LETTERS:
        return 'symbols'
    if cat in ('Lu', 'Ll'):
        case = 'uppercase' if cat == 'Lu' else 'lowercase'
        return 'latin-%s-accented' % case if (components or unicodedata.decomposition(chr(cp))) else 'latin-' + case
    if cat[0] == 'N':
        return 'figures'
    return 'punctuation' if cat[0] == 'P' else 'symbols'


def kind_of(group, empty, components):
    if group in ('thai-marks-above', 'thai-tone-marks'):
        return 'mark above'
    if group == 'thai-marks-below':
        return 'mark below'
    if components:
        return 'composite'
    if empty:
        return 'space' if group == 'technical' else 'empty'
    return 'drawn'


def referenced(font):
    """Glyph names some other part of the font points at: substitutions and composites."""
    used = set()
    if 'GSUB' in font:
        for lk in font['GSUB'].table.LookupList.Lookup:
            for st in lk.SubTable:
                st = getattr(st, 'ExtSubTable', st)
                for k, v in getattr(st, 'mapping', {}).items():
                    used.add(k)
                    used.update(v if isinstance(v, list) else [v])
    glyf = font['glyf']
    for g in font.getGlyphOrder():
        if glyf[g].isComposite():
            used.update(c.glyphName for c in glyf[g].components)
    return used


def arrange(path):
    font = TTFont(path)
    order, cmap, glyf = font.getGlyphOrder(), font.getBestCmap(), font['glyf']
    by_glyph = {}
    for cp, g in sorted(cmap.items()):
        by_glyph.setdefault(g, []).append(cp)
    used = referenced(font)
    rows, out = [], []
    for g in order:
        cps = by_glyph.get(g, [])
        comps = [c.glyphName for c in glyf[g].components] if glyf[g].isComposite() else []
        empty = glyf[g].numberOfContours == 0
        if g == '.notdef':
            rows.append(dict(group='technical', key=(-1,), name='.notdef', production_name='.notdef', unicode='', source_name=g, kind='drawn',
                             note='Shown for a character the font does not have', comps=comps))
            continue
        if not cps:
            suffix = next((s for s, _ in HELPERS if g.endswith(s)), None)
            if g in used and suffix:
                parent = g[:-len(suffix)]
                pcp = by_glyph[parent][0]
                rows.append(dict(group='thai-helpers', key=([s for s, _ in HELPERS].index(suffix), pcp), name=readable(pcp) + suffix,
                                 production_name=production(pcp) + suffix, unicode='', source_name=g,
                                 kind={'thai-marks-above': 'mark above', 'thai-tone-marks': 'mark above', 'thai-marks-below': 'mark below'}.get(group_of(pcp, []), 'drawn'),
                                 note=dict(HELPERS)[suffix], comps=comps, parent=readable(pcp)))
            else:
                out.append(dict(source_name=g, unicode='', why='no code point and nothing refers to it' + (' (empty)' if empty else ' (has a drawing)')))
            continue
        # a glyph under several code points: its own is the one its name stands for; the others are wrong
        own = [cp for cp in cps if agl.AGL2UV.get(g) == cp or g == 'uni%04X' % cp] or cps[:1]
        for cp in cps:
            if cp not in own:
                out.append(dict(source_name=g, unicode='U+%04X' % cp, why='U+%04X (%s) pointed at the glyph of %s' % (cp, unicodedata.name(chr(cp), '?'), unicodedata.name(chr(own[0]), '?'))))
        cp = own[0]
        group = group_of(cp, comps)
        note = ''
        if comps:
            note = ' + '.join(readable(by_glyph[c][0]) for c in comps)
        elif empty and group != 'technical':
            note = 'Empty in the source: still to be drawn'
        rows.append(dict(group=group, key=(cp,), name=readable(cp), production_name=production(cp), unicode='U+%04X' % cp, source_name=g,
                         kind=kind_of(group, empty, comps), note=note, comps=comps))
    gi = {g: i for i, (g, _) in enumerate(GROUPS)}
    rows.sort(key=lambda r: (gi[r['group']], r['key']))
    for i, r in enumerate(rows):
        r['order'] = i
        r['character'] = chr(int(r['unicode'][2:], 16)) if r['unicode'] and r['kind'] != 'space' else ''
        if r['kind'] == 'empty' and not r['note']:
            r['note'] = 'Empty in the source: still to be drawn'
    return rows, out


def main():
    path = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else 'structure'
    rows, out = arrange(path)
    os.makedirs(out_dir, exist_ok=True)
    cols = ['order', 'group', 'name', 'production_name', 'unicode', 'character', 'kind', 'note', 'source_name']
    with open(os.path.join(out_dir, 'glyphs.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out_dir, 'cleaned-out.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, ['source_name', 'unicode', 'why'], lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    count = {}
    for r in rows:
        count[r['group']] = count.get(r['group'], 0) + 1
    for g, _ in GROUPS:
        print('%-26s %3d' % (g, count.get(g, 0)))
    print('%-26s %3d   cleaned out: %d' % ('all', len(rows), len(out)))


if __name__ == '__main__':
    main()
