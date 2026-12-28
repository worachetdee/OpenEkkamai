"""Tests of the tools themselves: each plants a fault on purpose and expects the tool to find it.

    python3 -m unittest discover -s tests -v

Nothing here asks the fonts in fonts/ to be free of faults (tools/qa.py does that). The tests build
sources/OpenEkkamai-Regular.ufo into a temporary folder and work on copies of that build.
"""
import json
import io
import os
import shutil
import sys
import tempfile
import unittest
import zipfile

import ufoLib2
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build as build_tool                                        # noqa: E402
import clean_source                                               # noqa: E402
import compare                                                    # noqa: E402
import qa                                                         # noqa: E402

SOURCE = os.path.join(ROOT, 'sources', 'OpenEkkamai-Regular.ufo')
NAME = 'OpenEkkamai-Regular.ttf'


def write(path, text):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


class WithBuild(unittest.TestCase):
    """Builds the Regular source once; each test changes a copy."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='openekkamai-tests-')
        cls.built = os.path.join(cls.tmp, NAME)
        build_tool.build(SOURCE, cls.built)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def changed(self, change, name='changed.ttf'):
        """A copy of the build with `change(font)` applied; returns its path."""
        font = TTFont(self.built)
        change(font)
        out = os.path.join(self.tmp, name)
        font.save(out)
        return out

    def differences(self, a, b, **kw):
        return compare.compare(a, b, out=io.StringIO(), **kw)


class Compare(WithBuild):

    def test_a_copy_does_not_differ(self):
        self.assertEqual(self.differences(self.built, self.changed(lambda f: None)), [])

    def test_thai_strings_come_once(self):
        strings = compare.thai_strings(['ก', 'ป'])
        self.assertEqual(len(strings), len(set(strings)))
        self.assertLess(len(strings), len(list(compare.thai_sequences(['ก', 'ป']))))

    def test_a_lost_character_is_a_difference(self):
        def lose(f):
            for t in f['cmap'].tables:
                t.cmap.pop(0x0E01, None)
        bad = self.differences(self.built, self.changed(lose))
        self.assertTrue(any('U+0E01' in b and 'lost' in b for b in bad), bad)

    def test_only_a_listed_code_point_may_go(self):
        # the first font maps U+012A to the copyright sign, as the original did
        def wrong(f):
            for t in f['cmap'].tables:
                t.cmap[0x012A] = 'copyright'
        first = self.changed(wrong, 'wrong-point.ttf')
        second = self.changed(lambda f: [t.cmap.pop(0x012A, None) for t in f['cmap'].tables], 'no-point.ttf')
        self.assertEqual(self.differences(first, second), [])                       # listed in structure/cleaned-out.csv
        empty = os.path.join(self.tmp, 'nothing-cleaned-out.csv')
        write(empty, 'source_name,unicode,why\n')
        bad = self.differences(first, second, cleaned_out=empty)
        self.assertTrue(any('U+012A' in b for b in bad), bad)

    def test_a_moved_point_is_a_difference(self):
        def move(f):
            c = f['glyf']['uni0E01'].coordinates
            c[0] = (c[0][0] + 1, c[0][1])
        bad = self.differences(self.built, self.changed(move))
        self.assertTrue(any('uni0E01: drawing differs' in b for b in bad), bad)

    def test_a_scaled_part_is_a_difference(self):
        def scale(f):
            f['glyf']['Agrave'].components[1].transform = [[0.9, 0], [0, 0.9]]
        bad = self.differences(self.built, self.changed(scale))
        self.assertTrue(any('Agrave' in b and 'scale' in b for b in bad), bad)

    def test_a_changed_width_is_a_difference(self):
        def widen(f):
            f['hmtx']['A'] = (f['hmtx']['A'][0] + 2, f['hmtx']['A'][1])
        bad = self.differences(self.built, self.changed(widen))
        self.assertTrue(any(b.startswith('width of A') for b in bad), bad)

    def test_a_moved_anchor_is_a_difference(self):
        def move(f):
            st = next(compare.subtables(f, 'MarkBasePos'))
            st.MarkArray.MarkRecord[0].MarkAnchor.XCoordinate += 5
        bad = self.differences(self.built, self.changed(move))
        self.assertTrue(any('stands at' in b for b in bad), bad)
        self.assertTrue(any('shaped strings differ' in b for b in bad), bad)

    def test_a_changed_kerning_pair_is_a_difference(self):
        def kern(f):
            st = next(compare.subtables(f, 'PairPos'))
            st.PairSet[0].PairValueRecord[0].Value1.XAdvance += 3
        bad = self.differences(self.built, self.changed(kern))
        self.assertTrue(any('shaped strings differ' in b for b in bad), bad)

    def test_a_removed_shaping_rule_is_a_difference(self):
        def drop(f):
            for r in f['GSUB'].table.FeatureList.FeatureRecord:
                if r.FeatureTag == 'ccmp':
                    r.Feature.LookupListIndex.pop()
        bad = self.differences(self.built, self.changed(drop))
        self.assertTrue(any('shaped strings differ' in b for b in bad), bad)

    def test_every_rule_of_ccmp_and_calt_removed_is_a_difference(self):
        """Each rule in turn: the six shaping rules (ccmp) and the two typing corrections (calt). Na kha needs
        five characters in a row, which no made-up sequence and no pair holds. Only its words in
        tests/thai-regression.txt show it."""
        records = TTFont(self.built)['GSUB'].table.FeatureList.FeatureRecord
        self.assertEqual(sorted({r.FeatureTag for r in records}), ['calt', 'ccmp'])
        for tag in ('ccmp', 'calt'):
            mine = [r for r in records if r.FeatureTag == tag]
            self.assertEqual(len({tuple(r.Feature.LookupListIndex) for r in mine}), 1)
            count = len(mine[0].Feature.LookupListIndex)
            self.assertGreater(count, 0)
            for at in range(count):
                def drop(f, at=at, tag=tag):
                    for r in f['GSUB'].table.FeatureList.FeatureRecord:
                        if r.FeatureTag == tag:
                            del r.Feature.LookupListIndex[at]
                bad = self.differences(self.built, self.changed(drop))
                self.assertTrue(any('shaped strings differ' in b for b in bad), 'rule %d of %s removed, and nothing differs' % (at + 1, tag))


class CleanSource(WithBuild):

    def test_an_existing_output_is_left_alone(self):
        out = os.path.join(self.tmp, 'kept.ufo')
        clean_source.make(self.built, out)
        marker = os.path.join(out, 'marker.txt')
        write(marker, 'still here')
        with self.assertRaises(SystemExit):
            clean_source.make(self.built, out)
        self.assertTrue(os.path.exists(marker))

    def test_overwrite_swaps_the_new_source_in(self):
        out = os.path.join(self.tmp, 'swapped.ufo')
        clean_source.make(self.built, out)
        marker = os.path.join(out, 'marker.txt')
        write(marker, 'old')
        clean_source.make(self.built, out, overwrite=True)
        self.assertFalse(os.path.exists(marker))
        self.assertTrue(clean_source.is_ufo(out))
        self.assertEqual([n for n in os.listdir(self.tmp) if 'staging' in n], [])

    def test_only_a_ufo_is_ever_replaced(self):
        folder = os.path.join(self.tmp, 'not-a-source.ufo')
        os.mkdir(folder)
        precious = os.path.join(folder, 'precious.txt')
        write(precious, 'keep')
        with self.assertRaises(SystemExit):
            clean_source.make(self.built, folder, overwrite=True)
        self.assertTrue(os.path.exists(precious))
        with self.assertRaises(SystemExit):
            clean_source.make(self.built, os.path.join(self.tmp, 'plain-folder'), overwrite=True)
        with self.assertRaises(SystemExit):
            clean_source.remove_ufo(self.tmp)

    def test_a_built_font_gives_its_source_back(self):
        # the build carries production names (uni0E01); the source that comes out must be the source it was built from
        import ufoLib2
        out = os.path.join(self.tmp, 'round-trip.ufo')
        clean_source.make(self.built, out)
        a, b = ufoLib2.Font.open(SOURCE), ufoLib2.Font.open(out)
        self.assertEqual(list(a.lib['public.glyphOrder']), list(b.lib['public.glyphOrder']))
        self.assertEqual(dict(a.kerning), dict(b.kerning))
        for g in a:
            self.assertEqual((g.width, list(g.unicodes), len(g.contours), [c.baseGlyph for c in g.components]),
                             (b[g.name].width, list(b[g.name].unicodes), len(b[g.name].contours), [c.baseGlyph for c in b[g.name].components]), g.name)
            self.assertEqual(sorted((x.name, x.x, x.y) for x in g.anchors), sorted((x.name, x.x, x.y) for x in b[g.name].anchors), g.name)
        rebuilt = os.path.join(self.tmp, 'round-trip.ttf')
        build_tool.build(out, rebuilt)
        self.assertEqual(self.differences(self.built, rebuilt), [])


class Geometry(unittest.TestCase):

    def test_a_figure_of_eight_crosses_itself(self):
        eight = [[(0, 0), (100, 100), (100, 0), (0, 100)]]
        self.assertEqual(qa.crossings(qa.lines_of(eight)), [(0, 0)])

    def test_a_square_does_not(self):
        square = [[(0, 0), (100, 0), (100, 100), (0, 100)]]
        self.assertEqual(qa.crossings(qa.lines_of(square)), [])
        self.assertGreater(qa.area(square[0]), 0)                                   # counter-clockwise

    def test_two_drawings_touch_or_stand_apart(self):
        a = [[(0, 0), (100, 0), (100, 100), (0, 100)]]
        self.assertEqual(qa.ink_gap(a, qa.shifted(a, 50, 50)), 0)                   # overlapping
        self.assertEqual(qa.ink_gap(a, [[(40, 40), (60, 40), (60, 60), (40, 60)]]), 0)   # one inside the other
        self.assertEqual(qa.ink_gap(a, qa.shifted(a, 130, 0)), 30)                  # 30 apart
        ring = a + [[(20, 20), (20, 80), (80, 80), (80, 20)]]                       # a square with a counter
        self.assertGreater(qa.ink_gap(ring, [[(40, 40), (60, 40), (60, 60), (40, 60)]]), 0)   # in the counter: no ink there


class Qa(WithBuild):
    """tools/qa.py on a folder of fonts with one fault each."""

    def findings(self, change, only):
        folder = tempfile.mkdtemp(dir=self.tmp)
        shutil.copy(self.changed(change), os.path.join(folder, NAME))
        ctx = qa.Context(ROOT, fonts_dir=folder)
        found, _ = qa.run(ctx, only)
        return [m['message'] for m in found if m['severity'] == qa.FAIL]

    def test_every_source_carries_the_one_feature_code(self):
        found, _ = qa.run(qa.Context(ROOT), ['features'])
        self.assertEqual([m for m in found if m['severity'] == qa.FAIL], [])

    def test_restricted_embedding_fails(self):
        def restrict(f):
            f['OS/2'].fsType = 4
        self.assertTrue(any('fsType is 4' in m for m in self.findings(restrict, ['licence'])))

    def test_a_template_that_restricts_embedding_fails(self):
        copy = os.path.join(tempfile.mkdtemp(dir=self.tmp), 'OpenEkkamai-Template.ufo')
        shutil.copytree(os.path.join(ROOT, 'template', 'OpenEkkamai-Template.ufo'), copy)
        f = ufoLib2.Font.open(copy)
        f.info.openTypeOS2Type = None      # not set: a build then says "preview and print" (fsType 4)
        f.save()
        ctx = qa.Context(ROOT)
        ctx.template = copy
        found, _ = qa.run(ctx, ['template'])
        self.assertTrue(any('fsType 4' in m['message'] for m in found if m['severity'] == qa.FAIL))

    def test_an_emptied_glyph_fails(self):
        def empty(f):
            from fontTools.ttLib.tables._g_l_y_f import Glyph
            f['glyf']['uni0E01'] = Glyph()
        self.assertTrue(any('koKai-thai' in m and 'no drawing' in m for m in self.findings(empty, ['empty'])))

    def test_a_wrong_mapping_fails(self):
        def wrong(f):
            for t in f['cmap'].tables:
                t.cmap[0x012A] = 'copyright'
                t.cmap[0x0E01] = 'uni0E02'
        found = self.findings(wrong, ['coverage'])
        self.assertTrue(any('U+012A' in m and 'not in the arrangement' in m for m in found) or any('U+012A' in m for m in found), found)
        self.assertTrue(any('U+0E01' in m and 'should be uni0E01' in m for m in found), found)

    def test_a_contour_that_crosses_itself_fails(self):
        def cross(f):
            from fontTools.pens.ttGlyphPen import TTGlyphPen
            pen = TTGlyphPen(None)
            pen.moveTo((0, 0)); pen.lineTo((500, 500)); pen.lineTo((500, 0)); pen.lineTo((0, 500)); pen.closePath()
            f['glyf']['uni0E01'] = pen.glyph()
        self.assertTrue(any('koKai-thai' in m and 'crosses itself' in m for m in self.findings(cross, ['outlines'])))

    def test_a_composite_wider_than_its_letter_fails(self):
        def widen(f):
            f['hmtx']['Agrave'] = (f['hmtx']['Agrave'][0] + 40, f['hmtx']['Agrave'][1])
        self.assertTrue(any('Agrave' in m and 'its base letter A' in m for m in self.findings(widen, ['components'])))

    def test_a_mark_moved_into_its_letter_fails(self):
        def sink(f):
            lower = {'uni0E38', 'uni0E39', 'uni0E3A'}                                # the lower vowels stay where they are
            for st in compare.subtables(f, 'MarkBasePos'):
                for glyph, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                    if glyph.split('.')[0] not in lower:
                        rec.MarkAnchor.YCoordinate += 400                            # every upper mark 400 lower
        found = self.findings(sink, ['marks'])
        self.assertTrue(any('touches' in m for m in found), found)

    def test_the_release_archive(self):
        try:
            import brotli                                                           # noqa: F401
        except ImportError:
            self.skipTest('skipped: brotli is not installed')
        folder = tempfile.mkdtemp(dir=self.tmp)
        shutil.copy(self.built, os.path.join(folder, NAME))
        woff2 = io.BytesIO()
        font = TTFont(self.built)
        font.flavor = 'woff2'
        font.save(woff2)
        version = '%.3f' % TTFont(self.built)['head'].fontRevision

        ttf_bytes = qa.read(self.built, binary=True)

        def archive(name, extra=(), ttf=None):
            path = os.path.join(folder, name)
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('OpenEkkamai/' + NAME, ttf or ttf_bytes)
                z.writestr('OpenEkkamai/' + NAME[:-4] + '.woff2', woff2.getvalue())
                z.write(os.path.join(ROOT, 'OFL.txt'), 'OpenEkkamai/OFL.txt')
                z.writestr('OpenEkkamai/README.txt', 'OpenEkkamai %s, under the SIL Open Font License.\n' % version)
                for n in extra:
                    z.writestr(n, b'x')
            return path

        def fails(path):
            found, _ = qa.run(qa.Context(ROOT, fonts_dir=folder, zip_path=path), ['zip'])
            return [m['message'] for m in found if m['severity'] == qa.FAIL]

        self.assertEqual(fails(archive('good.zip')), [])
        self.assertTrue(any('.DS_Store' in m for m in fails(archive('mac.zip', extra=['OpenEkkamai/.DS_Store']))))
        self.assertTrue(any('__MACOSX' in m for m in fails(archive('mac2.zip', extra=['__MACOSX/OpenEkkamai/._x']))))
        self.assertTrue(any('not a release file' in m for m in fails(archive('more.zip', extra=['OpenEkkamai/notes.md']))))
        self.assertTrue(any('byte for byte' in m for m in fails(archive('other.zip', ttf=ttf_bytes + b'\0'))))


class KnownIssues(unittest.TestCase):
    """tests/known-issues.json: a fail it names is reported as known; nothing else is let through."""

    def run_with(self, entries, findings, ran=('marks',)):
        root = tempfile.mkdtemp(prefix='openekkamai-known-')
        self.addCleanup(shutil.rmtree, root)
        os.mkdir(os.path.join(root, 'tests'))
        with open(os.path.join(root, 'tests', 'known-issues.json'), 'w', encoding='utf-8') as fh:
            json.dump(dict(known=entries), fh)
        ctx = type('Ctx', (), dict(root=root))()
        return qa.known_issues(ctx, [dict(m) for m in findings], list(ran))

    def test_a_named_fail_is_known_and_the_others_stay(self):
        entry = dict(check='marks', font='A.ttf', contains='two lines can collide', why='line measures', planned='1.010')
        found = self.run_with([entry], [
            dict(font='A.ttf', check='marks', severity=qa.FAIL, message='two lines can collide: 1821 of 1587'),
            dict(font='B.ttf', check='marks', severity=qa.FAIL, message='two lines can collide: 1821 of 1587'),      # another font
            dict(font='A.ttf', check='marks', severity=qa.FAIL, message='in ผู้ใหญ่ the ink of a mark touches a letter'),  # another fault
            dict(font='A.ttf', check='outlines', severity=qa.FAIL, message='two lines can collide'),                # another check
        ])
        self.assertEqual([m['severity'] for m in found], [qa.KNOWN, qa.FAIL, qa.FAIL, qa.FAIL])
        self.assertEqual(found[0]['known'], dict(why='line measures', planned='1.010'))

    def test_an_entry_whose_fault_is_gone_is_reported(self):
        entry = dict(check='marks', contains='two lines can collide', why='line measures', planned='1.010')
        found = self.run_with([entry], [])
        self.assertEqual([m['severity'] for m in found], [qa.WARN])
        self.assertIn('no longer found', found[0]['message'])
        self.assertEqual(self.run_with([entry], [], ran=('outlines',)), [])          # its check did not run: nothing to say

    def test_an_entry_without_a_reason_fails(self):
        found = self.run_with([dict(check='marks', contains='two lines can collide')], [])
        self.assertEqual([m['severity'] for m in found], [qa.FAIL])

    def test_the_list_of_this_repository_is_complete(self):
        with open(os.path.join(ROOT, 'tests', 'known-issues.json'), encoding='utf-8') as fh:
            for entry in json.load(fh)['known']:
                for key in ('check', 'contains', 'why', 'planned'):
                    self.assertTrue(str(entry.get(key, '')).strip(), '%s missing in %r' % (key, entry))


if __name__ == '__main__':
    unittest.main()
