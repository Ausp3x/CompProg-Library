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
brief: the lines of /package's brief for one package, an unknown id, a target another package owns while the package
is not verified (and --package); check: 07-checks.py's migration stage, owned, targeted and changed files -> test_brief;
survey on a fixture tree: aggregates under SUP35, a Lite form under its header's owner, Debug Lite only when present,
a support target without a row under its package, shape_counts through --files, no convert item once CONVERTED is gone, an orphan reported by orphans() and by --orphans
(exit 1), --owner output -> test_survey_fixture;
lite_needs: the libclang SKIP path; on a stub index names of 88 and 89 lines in Basic, Advanced, Esoteric, selected,
01-Core and Lite-form rows, through survey and main --lite -> test_lite_skip, test_lite_stub;
layout: LAYOUT_PENDING read, its owner SUP51 or SUP36, then the package rules; listed for the owner, never for a package that only
targets or changes the file -> test_layout;
the real tree: no file of CONVERTED has convert work, LAYOUT_PENDING is part of it, SUP35 owns every verified row of 02-07 with work left, the
validator's orphans() is empty and wired into 03-consistency.py, --orphans exits 0 -> test_real_tree.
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

os.environ.setdefault('CP_TEST_PREFLIGHT', '0')  # every mode runs the same tests (05-testing.md, Memory Safety)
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
        self.assertIsNone(o('08-Python/001-m.py', ver, [pkg('PY01', 'verified', ['08-Python/001-m.py'], followups=['other'])]))
        self.assertIsNone(o('01-Core/08-modintmini.hpp', ver, [pkg('C01', 'verified', ['01-Core/08-modintmini.hpp'], followups=['other'])]))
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
            "def core_full(t):\n    return False\ndef room_of(p):\n    return 1500\n"
            "def resolve(root, ident):\n    return 'DS02' if ident == 'next' else ident\n"
            f"import importlib.util as u\nspec = u.spec_from_file_location('real_plan', {str(ROOT / '00-Guidelines/13-Plan/plan.py')!r})\n"
            "real = u.module_from_spec(spec)\nspec.loader.exec_module(real)\nfit = real.fit\n")
        (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps({'packages': [
            pkg('SUP35', sup35), pkg('DS01', 'verified', ['02-Data Structures/002-b.hpp']),
            pkg('DS02', 'planned', support=['02-Data Structures/050-helper.hpp'])]}))
        (root / '02-Data Structures/050-helper.hpp').write_text('')
        return root

    def test_survey_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.fixture(d)
            got = {f: (w, who) for f, w, who, _ in MIG.survey(root)[0]}
            self.assertEqual(got, {'02-Data Structures/001-a.hpp': (['convert'], 'SUP35'),
                                   '02-Data Structures/001-a_lite.hpp': (['convert'], 'SUP35'),
                                   '02-Data Structures/002-b.hpp': (['spelling operator<<'], None),
                                   '02-Data Structures/998-basic.hpp': (['convert'], 'SUP35'),
                                   '02-Data Structures/050-helper.hpp': (['convert'], 'DS02')})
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

    def test_brief(self):
        """--brief (user decision 2026-12-20): the files one package owns or, not yet verified, targets with work left
        (--package lists the same), conversions with their findings,
        the Lite command only for a package targeting 02-08, `none` or `no conversion` when nothing is left; brief() returns
        every line, which --brief fits to /package's room; the real brief of a 02-07 package names its Lite command."""
        with tempfile.TemporaryDirectory() as d:
            root = self.fixture(d)
            head = lambda pid: f'Migration work of {pid} (08-migration.py; 03-cpp.md, Comments, Conversion and Lite Forms), done in /package step 4:'
            lite = lambda pid: f"- Lite forms: python3 '96-Local Testing/08-migration.py' --package {pid} --files --lite lists each operation that still needs one (libclang; 10 s to two minutes)"
            lines = lambda pid: MIG.brief(pid, root)[0]
            # SUP35 targets nothing but owns files of 02: its Lite line comes from what it owns
            self.assertEqual(lines('SUP35'), [head('SUP35'), '- 02-Data Structures/001-a.hpp: convert (1 findings)',
                                              '- 02-Data Structures/001-a_lite.hpp: convert (1 findings)',
                                              '- 02-Data Structures/998-basic.hpp: convert (1 findings)', lite('SUP35')])
            got = lines('DS02')
            self.assertEqual(got, [head('DS02'), '- 02-Data Structures/050-helper.hpp: convert (1 findings)', lite('DS02')])
            self.assertEqual(lines('next'), got, 'next resolves as plan.py next prints it')
            self.assertEqual(lines('DS01'), [head('DS01'), '- none'], 'verified, owning nothing: no Lite line')
            self.assertEqual(lines('ZZ99'), ['Migration work: no package ZZ99'], 'an unknown id says so')
            for pid, code, first in (('SUP35', 1, 'FAIL migration: 02-Data Structures/001-a.hpp has convert left'),
                                     ('next', 1, 'FAIL migration: 02-Data Structures/050-helper.hpp has convert left'),
                                     ('DS01', 0, 'PASS migration: no file DS01 owns')):  # --check, 07-checks.py's migration stage
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(MIG.main(['--check', pid], root), code, pid)
                self.assertTrue(out.getvalue().startswith(first), (pid, out.getvalue()))
            self.assertEqual(len(MIG.check('SUP35', root)), 3, 'one line per file left')
            self.assertEqual(MIG.check('DS01', root, ['02-Data Structures/001-a.hpp', 'README.md'])[0][:61],
                             'FAIL migration: 02-Data Structures/001-a.hpp has convert left', 'a changed file it does not own')
            self.assertEqual(MIG.check(None, root, ['02-Data Structures/050-helper.hpp']), MIG.check('DS02', root)[:1], 'no package: changed files')
            self.assertEqual(MIG.check(None, root, ['README.md']), ['PASS migration: no file the change touches has conversion or spelling work left'])
            self.assertEqual(MIG.check('DS01', root, ['README.md']),
                             ['PASS migration: no file DS01 owns or targets or the change touches has conversion or spelling work left'])
            self.assertEqual(MIG.check('ZZ99', root), ['FAIL migration: no package ZZ99'])
            for args, code in ((['--check', '--changed', '02-Data Structures/001-a.hpp'], 1), (['--check', 'DS01', '--changed', 'README.md'], 0)):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(MIG.main(args, root), code, args)
            # a package not yet verified also converts the targets others own, with their Lite forms (03-cpp.md, Conversion)
            data = json.loads((root / '00-Guidelines/13-Plan/packages.json').read_text())
            data['packages'].append(pkg('DS03', 'in-progress', ['02-Data Structures/001-a.hpp']))
            (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps(data))
            self.assertEqual(lines('DS03'), [head('DS03'), '- 02-Data Structures/001-a.hpp: convert (1 findings)',
                                             '- 02-Data Structures/001-a_lite.hpp: convert (1 findings)', lite('DS03')])
            self.assertEqual(len(MIG.check('DS03', root)), 2, 'a target SUP35 owns and its Lite form')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(MIG.main(['--package', 'DS03', '--files'], root), 0)
            self.assertIn('migration: 2 files with work left,', out.getvalue())
            self.assertNotIn('998-basic.hpp', out.getvalue())
            data['packages'][-1]['status'] = 'verified'
            (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps(data))
            self.assertEqual(lines('DS03'), [head('DS03'), '- none'], 'verified: only what it owns')
            for i in range(60):  # past the room: the real fit keeps the heading and the Lite line and names the full listing
                (root / f'02-Data Structures/{100 + i}-h.hpp').write_text('')
            data = json.loads((root / '00-Guidelines/13-Plan/packages.json').read_text())
            data['packages'][2]['support_targets'] += [f'02-Data Structures/{100 + i}-h.hpp' for i in range(60)]
            (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps(data))
            self.assertEqual(len(lines('DS02')), 63, 'the lines themselves are not cut')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(MIG.main(['--brief', 'DS02'], root), 0)
            got = out.getvalue().rstrip('\n').split('\n')
            self.assertTrue(got[0] == head('DS02') and lite('DS02') in got and len(out.getvalue()) <= 1500, got)
            self.assertIn("--package DS02 --files", got[-1])
            self.assertLess(len(got), 62)
        real = MIG.module('library_plan_brief', ROOT / '00-Guidelines/13-Plan/plan.py')
        pid = next(p['id'] for p in real.load(ROOT)['packages'] if p['status'] != 'verified' and any(
            t.startswith('03-') for t in p.get('targets', [])))
        text = '\n'.join(MIG.brief(pid, ROOT)[0])
        self.assertTrue(text.startswith(f'Migration work of {pid} '), text)
        self.assertIn('--lite', text)

    def test_layout(self):
        """Layout work (user decision 2026-12-23): SUP51 does it, and no other package waits for it."""
        one = '02-Data Structures/001-a.hpp'
        o = lambda path, ps: MIG.owner(path, None, ps, core_full, True)[0]
        self.assertEqual([o(one, [pkg('SUP51', 'in-progress')]), o('01-Core/07-modint.hpp', [pkg('SUP36', 'planned')])], ['SUP51', 'SUP36'])
        self.assertIsNone(o(one, [pkg('SUP51', 'verified')]))
        self.assertEqual(o(one, [pkg('SUP51', 'verified'), pkg('DS07', 'planned', [one])]), 'DS07')
        with tempfile.TemporaryDirectory() as d:
            root = self.fixture(d)
            validator = root / '96-Local Testing/03-consistency.py'
            validator.write_text(validator.read_text().replace("CONVERTED = (", f"LAYOUT_PENDING = ('{one}',)\nCONVERTED = ('{one}', '02-Data Structures/001-a_lite.hpp', "))
            data = json.loads((root / '00-Guidelines/13-Plan/packages.json').read_text())
            data['packages'] += [pkg('SUP51', 'in-progress'), pkg('DS03', 'in-progress', [one])]
            (root / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps(data))
            self.assertEqual(MIG.converted(root, 'LAYOUT_PENDING'), {one})
            self.assertEqual([x[1:3] for x in MIG.survey(root)[0] if x[0] == one], [(['layout'], 'SUP51')])
            self.assertEqual(MIG.brief('SUP51', root)[0][1], f'- {one}: layout')
            self.assertEqual(MIG.check('SUP51', root), [f'FAIL migration: {one} has layout left; convert it (03-cpp.md, Comments, Conversion); it then leaves LAYOUT_PENDING'])
            self.assertEqual(MIG.brief('DS03', root)[0][1], '- no conversion')
            self.assertTrue(MIG.check('DS03', root, [one])[0].startswith('PASS'), 'a package that targets or changes the header')
            self.assertTrue(MIG.check(None, root, [one])[0].startswith('PASS'))
            for args, text in ((['--package', 'DS03', '--files'], 'migration: 0 files'), (['--owner', 'SUP51', '--files'], f'  {one}: layout [layout and document]')):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    MIG.main(args, root)
                self.assertIn(text, out.getvalue())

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

    def test_lite_stub(self):
        names = {'A::big': 89, 'A::fit': 88, 'B::big': 89, 'C::big': 89, 'D::big': 89, 'E::big': 89, 'F::big': 89}
        rows = [('02-X/001-a.hpp', 'Basic', ['A::big', 'A::fit']), ('02-X/002-b.hpp', 'Advanced', ['B::big']),
                ('02-X/003-c.hpp', 'Esoteric', ['C::big']), ('02-X/004-d.hpp', 'Esoteric', ['D::big']),
                ('01-Core/05-e.hpp', 'Basic', ['E::big']), ('02-X/006-f.hpp', 'Basic', ['F::big'])]
        units = [{'header': h} for h, _, ns in rows for _ in ns]
        where = {n: i for i, n in enumerate(n for _, _, ns in rows for n in ns)}
        Index = type('Index', (), {'ci': True, 'units': units, '__init__': lambda self, root: None,
                                   'resolve': lambda self, n: [where[n]]})
        Row = lambda h, t, ns: type('Row', (), {'header': h, 'tier': t, 'names': ns, 'status': 'verified'})
        grab = type('Grab', (), {'Index': Index, 'LITE_CAP': 88, 'EXCLUDED': (),
                                 'SEARCH': type('S', (), {'rows': staticmethod(lambda root: [Row(*r) for r in rows])}),
                                 'counted': staticmethod(lambda ix, own: names[next(n for n, i in where.items() if i == own[0])])})
        ext = type('Ext', (), {'grab': grab, 'SELECTION': 'sel.json', 'lite': staticmethod(lambda h: h.replace('.hpp', '_lite.hpp'))})
        with tempfile.TemporaryDirectory() as d:
            root = self.fixture(d)
            (root / 'sel.json').write_text(json.dumps({'selected': ['02-X/004-d.hpp']}))
            (root / '02-X').mkdir()
            (root / '02-X/006-f_lite.hpp').write_text('')
            real, MIG.module = MIG.module, lambda name, path: ext if 'extraction' in name else real(name, path)
            try:
                self.assertEqual(MIG.lite_needs(root, {h for h, _, _ in rows}),
                                 {'02-X/001-a.hpp': ['A::big'], '02-X/002-b.hpp': ['B::big'], '02-X/004-d.hpp': ['D::big']})
                self.assertEqual(MIG.survey(root, lite=True)[1], {})  # the fixture's rows are none of these
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    MIG.main(['--lite'], root)
                self.assertNotIn('Lite forms not measured', out.getvalue())
            finally:
                MIG.module = real

    def test_real_tree(self):
        rows = MIG.rows(ROOT)
        found = {f: (w, who) for f, w, who, _ in MIG.survey(ROOT)[0]}
        for f in MIG.converted(ROOT) or ():
            if f in found:
                self.assertFalse([w for w in found[f][0] if w.startswith('convert')], f)
        for f, (tier, ops, status, missing) in rows.items():
            if status == 'verified' and f[:3] in ('02-', '03-', '04-', '05-', '06-', '07-') and f in found and found[f][0]:
                self.assertEqual(found[f][1], 'SUP51' if 'layout' in found[f][0] else 'SUP35', f)
        self.assertLessEqual(MIG.converted(ROOT, 'LAYOUT_PENDING') or set(), MIG.converted(ROOT) or set())
        self.assertEqual(MIG.orphans(ROOT), [])
        self.assertIn('errors.extend(migration.orphans(ROOT))', (ROOT / '96-Local Testing/03-consistency.py').read_text())
        r = subprocess.run([sys.executable, str(TOOL), '--orphans'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--mode', choices=['quick', 'full', 'stress'], default=os.environ.get('CP_TEST_MODE', 'full'),
                   help='every mode runs every test')
    p.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '1')), help='unused: no test is random')
    p.parse_args()
    sys.exit(not unittest.main(argv=[sys.argv[0]], exit=False).result.wasSuccessful())
