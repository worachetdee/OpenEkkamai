"""Draw a line of text with a font, shaped as an app would shape it, and write it as a picture (SVG).

    python3 tools/show.py FONT.ttf "กาน้ำ" OUT.svg

A way to see what your font does with a word without installing it. Glyphs that are still empty take their
width and show nothing. It prints the names of the glyphs the font used, in order.

The picture is at least the font's own line (its win ascent and descent) and as wide as the text. Where a
placed glyph reaches beyond that, as a tone mark on an upper vowel or a vowel under ฎ may, the picture grows
to hold it, so nothing is cut off.
"""
import sys

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def shape(path, text):
    """The glyphs of a shaped line, each with the place it is drawn at, and the line's width (font units)."""
    tt = TTFont(path)
    order = tt.getGlyphOrder()
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    x, placed = 0, []
    for info, pos in zip(buf.glyph_infos or [], buf.glyph_positions or []):      # no glyphs at all for an empty text
        placed.append((order[info.codepoint], x + pos.x_offset, pos.y_offset))
        x += pos.x_advance
    return tt, placed, x


def ink_box(glyphs, placed, box):
    """Grow box (left, bottom, right, top; font units, y up) to hold the ink of every glyph where it is drawn."""
    left, bottom, right, top = box
    for name, x, y in placed:
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        if pen.bounds:                                   # an empty glyph has no ink
            left, bottom = min(left, x + pen.bounds[0]), min(bottom, y + pen.bounds[1])
            right, top = max(right, x + pen.bounds[2]), max(top, y + pen.bounds[3])
    return left, bottom, right, top


def show(path, text, out, size=160, pad=24):
    tt, placed, advance = shape(path, text)
    glyphs = tt.getGlyphSet()
    k = size / tt['head'].unitsPerEm
    # the font's own line first, then whatever the ink needs beyond it
    line = (0, -tt['OS/2'].usWinDescent, advance, tt['OS/2'].usWinAscent)
    left, bottom, right, top = ink_box(glyphs, placed, line)
    paths = []
    for name, x, y in placed:
        pen = SVGPathPen(glyphs)
        # font units go up, a picture's go down: flip, and put the baseline below the highest point of the box
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, pad + (x - left) * k, pad + (top - y) * k)))
        if pen.getCommands():
            paths.append(pen.getCommands())
    w, h = (right - left) * k + 2 * pad, (top - bottom) * k + 2 * pad
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f">'
           '<rect width="100%%" height="100%%" fill="#faf9f6"/><path d="%s" fill="#2a2925"/></svg>\n' % (w, h, w, h, ' '.join(paths)))
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(svg)
    return [name for name, _, _ in placed]


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('usage: python3 tools/show.py FONT.ttf "TEXT" OUT.svg')
    print(' '.join(show(sys.argv[1], sys.argv[2], sys.argv[3])))
