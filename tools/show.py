"""Draw a line of text with a font, shaped as an app would shape it, and write it as a picture (SVG).

    python3 tools/show.py FONT.ttf "กาน้ำ" OUT.svg

A way to see what your font does with a word without installing it. Glyphs that are still empty take their
width and show nothing.
"""
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def show(path, text, out, size=160, pad=24):
    tt = TTFont(path)
    glyphs, order = tt.getGlyphSet(), tt.getGlyphOrder()
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    upm = tt['head'].unitsPerEm
    up, down = tt['OS/2'].usWinAscent, tt['OS/2'].usWinDescent
    k = size / upm
    x, paths, names = 0, [], []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        pen = SVGPathPen(glyphs)
        # font units go up, a picture's go down: flip, and put the baseline at the font's own ascent
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, pad + (x + pos.x_offset) * k, pad + (up - pos.y_offset) * k)))
        if pen.getCommands():
            paths.append(pen.getCommands())
        names.append(name)
        x += pos.x_advance
    w, h = x * k + 2 * pad, (up + down) * k + 2 * pad
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f">'
           '<rect width="100%%" height="100%%" fill="#faf9f6"/><path d="%s" fill="#2a2925"/></svg>\n' % (w, h, w, h, ' '.join(paths)))
    open(out, 'w', encoding='utf-8').write(svg)
    return names


if __name__ == '__main__':
    print(' '.join(show(sys.argv[1], sys.argv[2], sys.argv[3])))
