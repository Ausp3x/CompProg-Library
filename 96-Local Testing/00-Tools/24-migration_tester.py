#!/usr/bin/env python3
"""Checks for 96-Local Testing/08-migration.py, the migration tracker.

Every mode runs every test. Oracles: hand-written Operations cells and packages with the owner each rule of the tracker's
docstring names, a fixture inventory and validator, and the real tree's CONVERTED, inventories and packages.json.

Feature map:
entries split at top-level `,`/`;` only; spelling flags `operator<<` anywhere in an entry (heads with parentheses,
`::` or template arguments), `<< (inherited)` and `(stream)` without a shift, keeps `(stream)` beside a shift `<<`, and
leaves `<<=` alone -> test_entries, test_spelling;
rows read existing files of a fixture inventory with tier, operations, status and the missing names of a partial row;
converted reads CONVERTED without running the validator and gives None without it -> test_rows_converted;
owner, each rule: DIRECT (Debug Lite SUP42 while planned), aggregate, Core full, verified row, mini or 08-Python module
of verified packages, unverified package (targets or support targets), verified package with a follow-up naming the
file or a missing operation of its partial row, none; a verified fixed owner falls through to the package rules ->
test_owner;
survey on a fixture tree: aggregates under SUP35, a Lite form under its header's owner, Debug Lite only when present,
shape_counts through --files, no convert item once CONVERTED is gone, an orphan reported by orphans() and by --orphans
(exit 1), --owner output -> test_survey_fixture;
lite_needs: the libclang SKIP path, and on the real tree with libclang a Basic row over 88 lines without a Lite form
-> test_lite_skip, test_lite_real;
the real tree: no file of CONVERTED has convert work, SUP35 owns the template and every verified row of 02-07, the
validator's orphans() is empty and --orphans exits 0 -> test_real_tree.
"""
import argparse
import contextlib
import io
import json
import os
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOL = HERE.parent / '08-migration.py'
spec = importlib.util.spec_from_file_location('migration_under_test', TOOL)
MIG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MIG)
core_full = lambda t: t == '01-Core/07-modint.hpp'


def pkg(i, status, targets=(), support=(), followups=None):
    return {'id': i, 'status': status, 'targets': list(targets), 'support_targets': list(support), 'followups': followups}


class Migration(unittest.TestCase):
    def test_entries(self):
        self.assertEqual(MIG.entries('A: f (x, y), g; h'), ['A: f (x, y)', 'g', 'h'])
        self.assertEqual(MIG.entries(''), [])

    def test_spelling(self):
        self.assertEqual(MIG.spelling('S: ctor, operator<<, get'), ['operator<<'])
        self.assertEqual(MIG.spelling('S: >>, <<'), [])
        self.assertEqual(MIG.spelling('S: << (inherited)'), ['<< (inherited)'])
        self.assertEqual(MIG.spelling('S: >> (stream), << (stream)'), ['>> (stream)', '<< (stream)'])
        self.assertEqual(MIG.spelling('I: <<, >>, >> (stream), << (stream)'), [])
        self.assertEqual(MIG.spelling('S (alias T): operator<<, get'), ['operator<<'])
        self.assertEqual(MIG.spelling('Mo::Query: operator>>'), ['operator>>'])
        self.assertEqual(MIG.spelling('S<T> (T: int): operator <<'), ['operator <<'])
        self.assertEqual(MIG.spelling('A: <<=, >>=, <<'), [])

    def test_rows_converted(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / '02-Data Structures').mkdir()
            (root / '02-Data Structures/001-a.hpp').write_text('')
            (root / '02-Data Structures/00-index.md').write_text(
                '| `001-a.hpp` | Basic | A: f | verified; [evidence](Docs/001-a.md) |\n'
                '| `002-b.hpp` | Basic | g | planned; CF |\n'
                '| `003-c.hpp` | Basic | C: f, g | partial; [evidence](Docs/003-c.md); missing: C::merge, Q::ctor |\n')
            (root / '02-Data Structures/003-c.hpp').write_text('')
            (root / '96-Local Testing').mkdir()
            (root / '96-Local Testing/03-consistency.py').write_text("import sys\nCONVERTED = ('x.hpp',)  # note\nsys.exit(1)\n")
            self.assertEqual(MIG.rows(root), {'02-Data Structures/001-a.hpp': ('Basic', 'A: f', 'verified', []),
                                              '02-Data Structures/003-c.hpp': ('Basic', 'C: f, g', 'partial', ['C::merge', 'Q::ctor'])})
            self.assertEqual(MIG.converted(root), {'x.hpp'})
            (root / '96-Local Testing/03-consistency.py').write_text('import sys\n')
            self.assertIsNone(MIG.converted(root))

    def test_owner(self):
        ver, part = ('Basic', 'f', 'verified', []), ('Basic', 'f', 'partial', ['A::merge'])
        sup = [pkg('SUP35', 'planned'), pkg('SUP36', 'planned'), pkg('SUP41', 'planned'), pkg('SUP42', 'verified')]
        o = lambda path, row, ps: MIG.owner(path, row, sup + ps, core_full)[0]
        self.assertEqual(o('01-Core/01-template.hpp', None, []), 'SUP35')
        self.assertEqual(o('01-Core/02-debug.hpp', None, []), 'SUP41')
        self.assertIsNone(o('01-Core/02-debug_lite.hpp', None, []))  # SUP42 verified
        self.assertEqual(MIG.owner('01-Core/02-debug_lite.hpp', None, sup[:3] + [pkg('SUP42', 'planned')], core_full)[0], 'SUP42')
        self.assertEqual(o('04-X/999-all.hpp', None, []), 'SUP35')
        self.assertEqual(o('08-Python/001-m.py', None, [pkg('PY01', 'verified', ['08-Python/001-m.py'])]), 'SUP35')
        self.assertEqual(o('08-Python/001-m.py', None, [pkg('PY01', 'in-progress', ['08-Python/001-m.py'])]), 'PY01')
        self.assertEqual(o('01-Core/07-modint.hpp', None, []), 'SUP36')
        self.assertEqual(o('02-X/001-a.hpp', ver, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['x'])]), 'SUP35')
        self.assertEqual(o('01-Core/08-modintmini.hpp', None, [pkg('C01', 'verified', ['01-Core/08-modintmini.hpp'])]), 'SUP35')
        self.assertEqual(o('01-Core/08-modintmini.hpp', None, [pkg('C01', 'verified', ['01-Core/08-modintmini.hpp'], followups=['x']),
                                                              pkg('C02', 'planned', support=['01-Core/08-modintmini.hpp'])]), 'C02')
        self.assertEqual(o('02-X/001-a.hpp', None, [pkg('DS01', 'in-progress', ['02-X/001-a.hpp'])]), 'DS01')
        self.assertEqual(o('02-X/001-a.hpp', None, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['fix 001-a.hpp'])]), 'DS01')
        self.assertEqual(o('02-X/001-a.hpp', part, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['add A::merge'])]), 'DS01')
        self.assertIsNone(o('02-X/001-a.hpp', part, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['coverage run'])]))
        self.assertIsNone(o('02-X/001-a.hpp', part, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['add A::merges'])]))
        self.assertIsNone(o('02-X/001-a.hpp', part, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['add B::A::merge'])]))
        done = [p | {'status': 'verified'} for p in sup]  # a verified fixed owner: the package rules decide
        self.assertEqual(MIG.owner('02-X/001-a.hpp', ver, done + [pkg('DS01', 'in-progress', ['02-X/001-a.hpp'])], core_full)[0], 'DS01')
        self.assertEqual(MIG.owner('01-Core/07-modint.hpp', None, done + [pkg('C03', 'verified', ['01-Core/07-modint.hpp'],
                                                                              followups=['convert 07-modint.hpp'])], core_full)[0], 'C03')
        self.assertEqual(MIG.owner('02-X/001-a.hpp', ver, done, core_full), (None, 'SUP35 is verified; no package works on it'))
        self.assertIsNone(o('02-X/001-a.hpp', None, [pkg('DS01', 'verified', ['02-X/001-a.hpp'], followups=['other'])]))
        self.assertIsNone(o('02-X/001-a.hpp', None, []))

    def fixture(self, d, sup35='planned'):
        root = Path(d).resolve()
        for f, text in {'02-Data Structures/001-a.hpp': '', '02-Data Structures/001-a_lite.hpp': '',
                        '02-Data Structures/002-b.hpp': '', '02-Data Structures/998-basic.hpp': '// Existing implementations.\n',
                        '96-Local Testing/03-consistency.py':  # CONVERTED, and --comments reporting one finding per file
                            "import sys\nfrom pathlib import Path\nCONVERTED = ('02-Data Structures/002-b.hpp',)\n"
                            "root = Path(__file__).resolve().parents[1]\nfor f in sys.argv[2:]:\n"
                            "    print(f'Comment shape: {Path(f).resolve().relative_to(root)}:1: x')\n"}.items():
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            (root / f).write_text(text)
        (root / '02-Data Structures/00-index.md').write_text(
            '| `001-a.hpp` | Basic | A: f | verified; [evidence](Docs/001-a.md) |\n'
            '| `002-b.hpp` | Basic | B: operator<< | existing-unverified; legacy: x |\n'
            '| `998-basic.hpp` | Basic | aggregate | verified; [evidence](x.md) |\n')
        (root / '00-Guidelines/13-Plan').mkdir(parents=True)
        (root / '00-Guidelines/13-Plan/plan.py').write_text(
            "import json, re\ndef load(root):\n    return json.loads((root / '00-Guidelines/13-Plan/packages.json').read_text())\n"
            "def core_full(t):\n    return False\n")
        (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps({'packages': [
            pkg('SUP35', sup35), pkg('DS01', 'verified', ['02-Data Structures/002-b.hpp'])]}))
        return root

    def test_survey_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.fixture(d)
            got = {f: (w, who) for f, w, who, _ in MIG.survey(root)[0]}
            self.assertEqual(got, {'02-Data Structures/001-a.hpp': (['convert'], 'SUP35'),
                                   '02-Data Structures/001-a_lite.hpp': (['convert'], 'SUP35'),
                                   '02-Data Structures/002-b.hpp': (['spelling operator<<'], None),
                                   '02-Data Structures/998-basic.hpp': (['convert'], 'SUP35')})
            self.assertEqual(len(MIG.orphans(root)), 1)
            self.assertIn('02-Data Structures/002-b.hpp has spelling operator<< left and no owner', MIG.orphans(root)[0])
            (root / '01-Core').mkdir()
            (root / '01-Core/02-debug_lite.hpp').write_text('')
            self.assertIn('01-Core/02-debug_lite.hpp', {f for f, *_ in MIG.survey(root)[0]})
            got = {f: w for f, w, *_ in MIG.survey(root, shapes=True)[0]}
            self.assertEqual(got['02-Data Structures/001-a.hpp'], ['convert (1 findings)'])
            self.assertEqual(got['02-Data Structures/998-basic.hpp'], ['convert (1 findings)'])
            (root / '96-Local Testing/03-consistency.py').write_text('')
            self.assertEqual({f: w for f, w, *_ in MIG.survey(root)[0] if w}, {'02-Data Structures/002-b.hpp': ['spelling operator<<']})
            for args, code, text in ((['--orphans'], 1, '002-b.hpp has spelling'), (['--owner', 'SUP35'], 0, 'migration: 0 files'),
                                     (['--files'], 1, '  02-Data Structures/002-b.hpp: spelling operator<< [DS01 verified')):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(MIG.main(args, root), code, args)
                self.assertIn(text, out.getvalue(), args)

    def test_lite_skip(self):
        class Index:
            ci = None
            def __init__(self, root): pass
        ext = type('Ext', (), {'grab': type('Grab', (), {'Index': Index})})
        real, MIG.module = MIG.module, lambda name, path: ext
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                self.assertIsNone(MIG.lite_needs(ROOT, set()))
        finally:
            MIG.module = real
        self.assertIn('SKIP lite', err.getvalue())

    def test_lite_real(self):
        ext = MIG.module('library_extraction_migration_test', ROOT / '96-Local Testing/05-extraction.py')
        if ext.grab.Index(ROOT).ci is None:
            self.skipTest('libclang missing')
        rows = MIG.rows(ROOT)
        needs = MIG.lite_needs(ROOT, set(rows))
        self.assertTrue(needs)
        for header, names in needs.items():
            self.assertFalse(header.startswith('01-Core/'), header)
            self.assertFalse((ROOT / ext.lite(header)).is_file(), header)
            self.assertTrue(names, header)

    def test_real_tree(self):
        rows = MIG.rows(ROOT)
        found = {f: (w, who) for f, w, who, _ in MIG.survey(ROOT)[0]}
        for f in MIG.converted(ROOT) or ():
            if f in found:
                self.assertFalse([w for w in found[f][0] if w.startswith('convert')], f)
        for f, (tier, ops, status, missing) in rows.items():
            if status == 'verified' and f[:3] in ('02-', '03-', '04-', '05-', '06-', '07-') and f in found and found[f][0]:
                self.assertEqual(found[f][1], 'SUP35', f)
        self.assertEqual(MIG.orphans(ROOT), [])
        r = subprocess.run([sys.executable, str(TOOL), '--orphans'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--mode', choices=['quick', 'full', 'stress'], default=os.environ.get('CP_TEST_MODE', 'full'),
                   help='every mode runs every test')
    p.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '1')), help='unused: no test is random')
    p.parse_args()
    sys.exit(not unittest.main(argv=[sys.argv[0]], exit=False).result.wasSuccessful())
