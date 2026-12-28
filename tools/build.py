"""Build a font from a source in this arrangement.

    python3 tools/build.py SOURCE.ufo OUT.ttf

The drawings go in as they are (no overlap removal, no change of direction): what you draw is what is built.
The mark and mkmk features are written from the anchors; ccmp and calt come from the source's feature code.
"""
import sys

import ufoLib2
from ufo2ft import compileTTF


def build(src, out):
    ufo = ufoLib2.Font.open(src)
    ttf = compileTTF(ufo, removeOverlaps=False, reverseDirection=False, useProductionNames=True, flattenComponents=False)
    ttf.save(out)
    return ttf


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
    print(sys.argv[2])
