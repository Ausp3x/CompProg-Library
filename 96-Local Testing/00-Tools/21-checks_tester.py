#!/usr/bin/env python3
"""Checks for 96-Local Testing/07-checks.py, the final checks of a package derived from its files.

Every mode runs every test. Oracles: the stage list of a small fake tree written out by hand from the rule text
(05-testing.md, Package Checks); for a run, the times the fake stages record themselves and the TIMING lines they print.

Feature map:
the targets of a package (all its batches), of one batch, of a support batch (support_targets), an unknown id -> test_targets;
core_full (mini, template, debug, *_lite, aggregates and other folders are not) -> test_core_full;
changed files against the merge base with master and HEAD, untracked included, and the changed library headers (aggregates
and deleted headers apart) in a temporary repository -> test_changed;
the stages and their order: full on both compilers (quick on g++-14 for a Core full target) and a stress round waiting for
the g++ run, a coverage stage per target and no mutation stage (user decision 2026-12-21), extraction per C++ target
and extraction ops once per 08-Python module with or without its Lite form,
integration with --sanitizers for a Core target only, quick mode of the other testers whose C++ files reach a target
through includes (none for a header nothing includes) or whose Python text names a header that does (a path, a bare
name of the tester's own folder, a name in a `_NN_*.py` module it names; another folder's header of that name does not
count), full mode of a changed tester and of a tool tester whose
docstring names a changed script (a name in its code alone does not count), the three closing stages (braces on the C++
targets only), a Python target's full and stress stages and its coverage without extraction, no coverage for a tool script
target, a Lite form's coverage in its header's stage, once beside the header, --also stages,
a malformed --also and two stages of one name, the migration stage of a package id and of changed files -> test_stages;
the testers a changed file belongs to (entry, same-number C++ file, module of its folder; benchmarks, rigs and shared modules apart), run in full
mode, and no moved stage beside one -> test_edited;
a run: one line and one log per stage, compile and run seconds summed over its TIMING lines, each distinct OVERHALF line
and the largest MEMORY peak after a stage's line (none without them), a stage after the one it
waits for, at most --jobs at once, a failing stage named with exit status 1 while the others still run, the stage's
environment -> test_run;
the hash check: the watched files (targets and their include closure, the testers' same-number files and imports, every
library header beside integration, no absolute path, no file git ignores) and a stage that edits one, one that deletes one, and a run that leaves them -> test_hash;
the coverage stage on fixtures with the real g++, gcov, clang++ and llvm-cov (SKIP without them): a line never executed and a
branch never true listed in the log and the listing, the commands printed; a tester clang cannot build: SKIP with clang's
message and gcov arcs instead; a tester building with -O1 -D_GLIBCXX_DEBUG -Werror, where g++ --coverage warns falsely inside
libstdc++, still covered; a failing run: exit 1; a Python module under trace: its unreached line, and with two testers
the lines either reaches; an inline function no test calls listed by its lines, an uninstantiated template and member by
their bodies, a Lite form's lines and branches in its header's run -> test_coverage_*; the function bodies found
(requires expressions apart, braced initializers, trailing requires-clauses, literals and comments) -> test_bodies;
the command line on this tree: --list with --only and --also, an --only that matches no stage, a bad --jobs, --headers, a key
beside --headers or neither, a missing --headers path, and `C17 --list` (a support batch) -> test_cli.
"""
import argparse
import importlib.util
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

TOOL = Path(__file__).resolve().parents[1] / '07-checks.py'
spec = importlib.util.spec_from_file_location('checks_under_test', TOOL)
CHECKS = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CHECKS)
T = '96-Local Testing/'
TREE = {
    '01-Core/05-x.hpp': '#pragma once\n',
    '01-Core/06-y.hpp': '#pragma once\n#include "05-x.hpp"\n',
    '02-Data Structures/001-z.hpp': '#pragma once\n  #  include "../01-Core/06-y.hpp"\n',
    '02-Data Structures/002-w.hpp': '#pragma once\n// #include "../01-Core/05-x.hpp"\n#include <vector>\n',
    T + '01-Core/05-x_tester.py': '', T + '01-Core/05-x_cases.cpp': '#include "../../01-Core/05-x.hpp"\n',
    T + '01-Core/_05_x_runner.py': '',
    T + '01-Core/06-y_tester.py': '', T + '01-Core/06-y_tester.cpp': '#include "../../01-Core/06-y.hpp"\n',
    T + '02-Data Structures/001-z_tester.py': '', T + '02-Data Structures/001-z_tester.cpp': '#include "../../02-Data Structures/001-z.hpp"\n',
    T + '02-Data Structures/002-w_tester.py': '', T + '02-Data Structures/002-w_tester.cpp': '#include "../../02-Data Structures/002-w.hpp"\n',
    '01-Core/999-all.hpp': '#pragma once\n#include "06-y.hpp"\n', '02-Data Structures/999-all.hpp': '#pragma once\n#include <vector>\n',
    T + '01-Core/07-g_tester.py': 'source.write_text(f\'#include "{ROOT / "01-Core/999-all.hpp"}"\\n\')\n',
    T + '01-Core/08-h_tester.py': 'for name in ("998-basic.hpp", "999-all.hpp"): pass\n',
    T + '02-Data Structures/003-v_tester.py': 'NAME = "999-all.hpp"\n',
    T + '02-Data Structures/004-u_tester.py': 'from _00_r import main\n', T + '_00_r.py': 'SOURCE = \'#include "../01-Core/06-y.hpp"\\n\'\n',
    T + '00-Tools/01-a_tester.py': '"""Checks for 10-grab.py."""\n',
    T + '00-Tools/02-b_tester.py': '"""Checks for 10-grabber.py and my-10-grab.py."""\nTOOL = "10-grab.py"\n',
    T + '00-Tools/03-c_tester.py': '"""Checks for something else."""\n',
}


class Checks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='cp-checks-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name, text in TREE.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text)

    def test_targets(self):
        self.assertEqual(CHECKS.targets_of(CHECKS.ROOT, 'C03'), ['01-Core/07-modint.hpp'])
        self.assertEqual(CHECKS.targets_of(CHECKS.ROOT, 'C16'), ['01-Core/08-modintmini.hpp'])
        self.assertEqual(CHECKS.targets_of(CHECKS.ROOT, 'C17'), ['01-Core/08-modintmini.hpp'], 'a package of support targets only')
        with self.assertRaisesRegex(SystemExit, 'P99999: no package of that id'):
            CHECKS.targets_of(CHECKS.ROOT, 'P99999')

    def test_core_full(self):
        for name, want in (('01-Core/07-modint.hpp', True), ('01-Core/23-fastio.hpp', True), ('01-Core/08-modintmini.hpp', False),
                           ('01-Core/01-template.hpp', False), ('01-Core/02-debug.hpp', False), ('01-Core/02-debug_lite.hpp', False),
                           ('01-Core/999-all.hpp', False), ('02-Data Structures/01-dsu.hpp', False), ('01-Core/07-modint.py', False)):
            self.assertEqual(CHECKS.core_full(name), want, name)

    def test_changed(self):
        git = lambda *a: subprocess.run(['git', *a], cwd=self.root, capture_output=True, text=True, check=True,
                                        env=dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null'))
        git('init', '-q', '-b', 'master')
        git('add', '-A')
        git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'base')
        git('checkout', '-q', '-b', 'work')
        (self.root / '01-Core/06-y.hpp').write_text('#pragma once\n// committed on the branch\n')
        (self.root / '01-Core/999-all.hpp').write_text('#pragma once\n// an aggregate\n')
        (self.root / '02-Data Structures/002-w.hpp').unlink()
        git('add', '-A')
        git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'branch')
        (self.root / '01-Core/05-x.hpp').write_text('#pragma once\n// uncommitted\n')
        (self.root / '03-Geometry').mkdir()
        (self.root / '03-Geometry/001-p.hpp').write_text('#pragma once\n')
        (self.root / (T + '00-Tools/04-d_tester.py')).write_text('')
        changed = CHECKS.changed_files(self.root)
        self.assertEqual(changed, sorted(['01-Core/05-x.hpp', '01-Core/06-y.hpp', '01-Core/999-all.hpp', '02-Data Structures/002-w.hpp',
                                          '03-Geometry/001-p.hpp', T + '00-Tools/04-d_tester.py']))
        self.assertEqual(CHECKS.changed_headers(self.root, changed), ['01-Core/05-x.hpp', '01-Core/06-y.hpp', '03-Geometry/001-p.hpp'],
                         'aggregates and deleted headers apart')

    def test_edited(self):
        for name, text in {'07-g_cases.cpp': '', '_07_g_runner.py': '', '07-g_tester.py': 'import _07_g_runner\n', '08-h_tester.py': 'import _07_g_runner_two\n',
                           '07-g_lite_tester.py': ''}.items():
            (self.root / T / '01-Core' / name).write_text(text)
        for changed, want in (('07-g_tester.py', ['07-g']), ('07-g_cases.cpp', ['07-g', '07-g_lite']), ('07-gone.hpp', ['07-g', '07-g_lite']), ('_07_g_runner.py', ['07-g']),
                              ('07-g_benchmark.cpp', []), ('07-g_compare.cpp', []), ('07-g_benchmark.py', []), ('7-g_cases.cpp', []), ('09-gone_tester.py', [])):
            self.assertEqual(sorted(CHECKS.edited(self.root, [T + '01-Core/' + changed])), sorted(f'{T}01-Core/{n}_tester.py' for n in want), changed)
        self.assertEqual(CHECKS.edited(self.root, [T + '_00_contest_runner.py', '01-Core/07-g.hpp', '02-Data Structures/001-z_tester.py']), set(), 'a shared module or a library file is no tester\'s own')
        whole = lambda *changed: [s[0] for s in CHECKS.stages(self.root, ['01-Core/05-x.hpp'], [T + '01-Core/' + p for p in changed]) if s[0].endswith(' whole')]
        self.assertEqual(whole('_07_g_runner.py'), ['07-g whole'], 'a tester whose runner changed runs in full mode')
        with patch.object(CHECKS, 'moved_base', return_value='base'):
            stages = lambda *changed: [s[0] for s in CHECKS.stages(self.root, ['01-Core/05-x.hpp'], [T + '01-Core/' + p for p in changed])]
            self.assertIn('05-x moved', stages())
            self.assertNotIn('05-x moved', stages('05-second_part.cpp'), 'not beside a changed file of the tester')

    def test_stages(self):
        py = sys.executable
        changed = ['09-Contest Testing/10-grab.py', T + '00-Tools/03-c_tester.py', T + '02-Data Structures/001-z_tester.py', T + '01-Core/05-x_tester.py', 'gone_tester.py']
        logs = self.root / 'logs'
        got = CHECKS.stages(self.root, ['01-Core/05-x.hpp'], changed, ['cross=echo "a = b"'], logs)
        x, full = T + '01-Core/05-x_tester.py', ['--mode', 'full', '--seed', '1']
        self.assertEqual(got, [
            ('05-x full g++', [py, x, *full], {'CXX': 'g++'}, None),
            ('05-x quick g++-14', [py, x, '--mode', 'quick', '--seed', '1'], {'CXX': 'g++-14'}, None),
            ('05-x stress', [py, x, '--mode', 'stress', '--seed', '1'], {'CXX': 'g++'}, '05-x full g++'),
            ('05-x coverage', [py, T + '07-checks.py', '--coverage', '01-Core/05-x.hpp', '--logs', str(logs)], {}, None),
            ('extraction ops 05-x', [py, T + '05-extraction.py', 'ops', '--mode', 'full', '--filter', '05-x'], {}, None),
            ('extraction testers 05-x', [py, T + '05-extraction.py', 'testers', '--mode', 'full', '--filter', '05-x'], {}, None),
            ('integration', [py, T + '02-integration.py', '--sanitizers', '--sanitized-by', '05'], {}, None),
            ('06-y quick', [py, T + '01-Core/06-y_tester.py', '--mode', 'quick', '--seed', '1'], {}, None),
            *[(f'{n} quick', [py, f'{T}{folder}/{n}_tester.py', '--mode', 'quick', '--seed', '1'], {}, None)  # their Python text names a header that includes the target
              for folder, n in (('01-Core', '07-g'), ('01-Core', '08-h'), ('02-Data Structures', '004-u'))],
            ('01-a whole', [py, T + '00-Tools/01-a_tester.py', '--mode', 'full'], {}, None),
            ('03-c whole', [py, T + '00-Tools/03-c_tester.py', '--mode', 'full'], {}, None),
            ('001-z whole', [py, T + '02-Data Structures/001-z_tester.py', '--mode', 'full'], {}, None),
            ('workspace', [py, '97-Online Testing/03-workspace.py', '--check'], {}, None),
            ('consistency', [py, T + '03-consistency.py'], {}, None),
            ('braces', [py, T + '03-consistency.py', '--braces', '01-Core/05-x.hpp'], {}, None),
            ('cross', ['bash', '-c', 'echo "a = b"'], {}, None)])
        names = lambda targets, changed=(): [s[0] for s in CHECKS.stages(self.root, targets, list(changed))]
        full = {**dict.fromkeys(('01-Core/05-x.hpp', '01-Core/02-d.hpp'), '#pragma once\n'), T + '01-Core/02-d_tester.py': '', T + '01-Core/02-d_compile_tester.py': ''}
        for name, text in full.items():
            if not (self.root / name).is_file():
                (self.root / name).write_text(text)
        integration = lambda targets, changed=(): next(s[1][2:] for s in CHECKS.stages(self.root, targets, list(changed)) if s[0] == 'integration')
        self.assertEqual(integration(['01-Core/05-x.hpp']), ['--sanitizers', '--sanitized-by', '05'])
        for only, by in (('^integration$', []), ('05-x stress|integration', []), ('05-x full|integration', ['--sanitized-by', '05'])):  # a tester --only leaves out sanitizes nothing
            got = next(s[1][2:] for s in CHECKS.stages(self.root, ['01-Core/05-x.hpp'], [], only=only) if s[0] == 'integration')
            self.assertEqual(got, ['--sanitizers', *by], only)
        self.assertEqual(integration(['01-Core/05-x.hpp'], [T + '01-Core/02-d_tester.py', T + '02-Data Structures/001-z_tester.py']),
                         ['--sanitizers', '--sanitized-by', '02,05'], 'a changed Core tester runs in full mode too; a contest tester has no Core fixture')
        with patch.object(CHECKS, 'moved_base', return_value='base'):
            self.assertEqual(integration(['01-Core/05-x.hpp']), ['--sanitizers'], 'a `moved` stage may skip the tester that would sanitize')
        self.assertEqual(integration(['01-Core/05-x.hpp'], [T + '01-Core/02-d_compile_tester.py']), ['--sanitizers', '--sanitized-by', '05'],
                         'a second tester of a header sanitizes no fixture')
        for name in (T + '01-Core/02-d_tester.py', T + '01-Core/02-d_compile_tester.py', '01-Core/02-d.hpp'):
            (self.root / name).unlink()
        self.assertEqual(names(['01-Core/05-x.hpp'])[7:13], ['06-y quick', '07-g quick', '08-h quick', '001-z quick', '004-u quick', 'workspace'],
                         "unchanged: every tester that reaches the header, in quick mode; 003-v names its own folder's aggregate, which does not")
        two = CHECKS.stages(self.root, ['02-Data Structures/002-w.hpp', '02-Data Structures/001-z.hpp'], [], (), logs)
        self.assertEqual([s[0] for s in two], ['001-z full g++', '001-z full g++-14', '001-z stress', '002-w full g++', '002-w full g++-14', '002-w stress',
                                               '002-w coverage', '001-z coverage', 'extraction ops 002-w',
                                               'extraction testers 002-w', 'extraction ops 001-z', 'extraction testers 001-z', 'extraction lite 002-w',
                                               'extraction lite 001-z', 'integration', 'workspace', 'consistency', 'braces'])
        self.assertEqual(two[12][1], [py, T + '05-extraction.py', 'lite', '--check', '--filter', '02-Data Structures/002-w.hpp'], 'its row\'s Lite forms')
        self.assertEqual(two[14][1][2:], [], 'no --sanitizers without a Core target')
        named = CHECKS.stages(self.root, ['02-Data Structures/002-w.hpp', '02-Data Structures/001-z.hpp'], [], (), logs, 'DS09')
        self.assertEqual([s[:2] for s in named if s[0] in ('migration', 'integration')],
                         [('migration', [py, T + '08-migration.py', '--check', 'DS09']), ('integration', [py, T + '02-integration.py'])],
                         'a package id adds its migration stage before integration (user decision 2026-12-20)')
        self.assertEqual([s for s in named if s[0] != 'migration'], two, 'and changes nothing else')
        touched = CHECKS.stages(self.root, ['02-Data Structures/002-w.hpp'], ['02-Data Structures/002-w.hpp', 'README.md', '01-prompts.md'], (), logs)
        self.assertEqual([s[1] for s in touched if s[0] == 'migration'],
                         [[py, T + '08-migration.py', '--check', '--changed', '02-Data Structures/002-w.hpp']],
                         'without a package id the changed library files alone (no root file such as 01-prompts.md), so --headers (/merge-pr) checks them too')
        self.assertEqual(two[-1][1][3:], ['02-Data Structures/002-w.hpp', '02-Data Structures/001-z.hpp'])
        mini = CHECKS.stages(self.root, ['01-Core/06-ymini.hpp'], [], (), logs)
        self.assertFalse([s[0] for s in mini if s[0].endswith('mutation')], 'no mutation sample, a mini\'s included (user decision 2026-12-21)')
        (self.root / (T + '08-Python')).mkdir()
        (self.root / (T + '08-Python/001-m_tester.py')).write_text('')
        (self.root / '08-Python').mkdir()
        (self.root / '08-Python/001-m.py').write_text('')
        self.assertEqual([s[0] for s in CHECKS.stages(self.root, ['08-Python/001-m.py'], [], (), logs)],
                         ['001-m full', '001-m stress', '001-m coverage', 'extraction ops 001-m', 'extraction lite 001-m', 'integration', 'workspace', 'consistency'],
                         'a Python module: no compiler, mutation, extraction testers or braces stage; extraction ops for its Lite form\'s cap')
        self.assertEqual([s[0] for s in CHECKS.stages(self.root, ['08-Python/001-m_lite.py', '08-Python/001-m.py'], [], (), logs)].count(
            'extraction ops 001-m'), 1, 'a module and its Lite form: one cap stage')
        self.assertEqual([s[0] for s in CHECKS.stages(self.root, ['97-Online Testing/03-workspace.py'], [], (), logs)],
                         ['integration', 'workspace', 'consistency'], 'a support target that is a tool script: no coverage stage')
        (self.root / '02-Data Structures/002-w_lite.hpp').write_text('#pragma once\n')
        lite = [s[0] for s in CHECKS.stages(self.root, ['02-Data Structures/002-w_lite.hpp'], [], (), logs)]
        self.assertEqual(lite[3:4], ['002-w coverage'], 'a Lite form in its header\'s stage')
        both = [s[0] for s in CHECKS.stages(self.root, ['02-Data Structures/002-w.hpp', '02-Data Structures/002-w_lite.hpp'], [], (), logs)]
        self.assertEqual([n for n in both if n.endswith('coverage')], ['002-w coverage'], 'once for both')
        for targets in (['02-Data Structures/002-w_lite.hpp'], ['02-Data Structures/002-w.hpp', '02-Data Structures/002-w_lite.hpp']):
            ext = [(s[0], s[1][-1]) for s in CHECKS.stages(self.root, targets, [], (), logs) if s[0].startswith('extraction')]
            self.assertEqual(ext, [('extraction ops 002-w', '002-w'), ('extraction testers 002-w', '002-w'), ('extraction lite 002-w', '02-Data Structures/002-w.hpp')],
                             f'{targets}: its header\'s row, where ops checks the form\'s cap')
        py_ops = [s[1] for s in CHECKS.stages(self.root, ['08-Python/001-m.py'], [], (), logs) if s[0] == 'extraction ops 001-m']
        self.assertEqual([c[-1] for c in py_ops], ['08-Python/001-m'], 'filtered to the module path, never a C++ row of the same stem')
        for also, message in ((['=x'], 'NAME=COMMAND'), (['x'], 'NAME=COMMAND'), (['x='], 'NAME=COMMAND'), (['braces=true'], "share a name: \\['braces'\\]")):
            with self.assertRaisesRegex(SystemExit, message):
                CHECKS.stages(self.root, ['01-Core/05-x.hpp'], [], also)

    def fake(self, marks):
        return ('import os, sys, time; from pathlib import Path; n, s, code = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); '
                f'm = Path({str(marks)!r}); (m / (n + ".start")).write_text(str(time.monotonic())); time.sleep(s); '
                'print("TIMING a mode=full compile=1.25s run=0.50s"); print("  TIMING indented compile=9s run=9s"); print("TIMING b mode=full compile=2.00s run=0.25s extra"); '
                'print("env", os.environ.get("CXX"), os.getcwd()); (m / (n + ".end")).write_text(str(time.monotonic())); '
                'n == "d" and print("OVERHALF x: 9 s of its 10 s limit\\nMEMORY peak=12MB cap=64MB oom_kills=0\\nOVERHALF x: 9 s of its 10 s limit\\n'
                'PREFLIGHT d: quick passed, MEMORY peak=99MB cap=1MB\\nOVERHALF pre-flight quick y: 3 s of its 4 s limit\\nMEMORY peak=30MB cap=64MB oom_kills=0"); '
                'exec(sys.argv[4]) if len(sys.argv) > 4 else None; sys.exit(code)')

    def test_run(self):
        marks, logs = self.root / 'marks', self.root / 'logs'
        marks.mkdir()
        stage = lambda n, s, code=0, after=None, env=None: (n, [sys.executable, '-c', self.fake(marks), n, str(s), str(code)], env or {}, after)
        plan = [stage('a 1', 0.6, env={'CXX': 'g++-14'}), stage('b', 0.3, 3), stage('c', 0.3, after='a 1'), stage('d', 0.3), stage('e', 0.3)]
        out = io.StringIO()
        with redirect_stdout(out):
            ok = CHECKS.run(self.root, plan, logs, 2)
        lines = out.getvalue().splitlines()
        self.assertFalse(ok)
        line = lambda n: f'{"FAIL" if n == "b" else "PASS"} {n} exit={3 if n == "b" else 0} wall=Ns compile=3s run=1s log={logs / (n.replace(" ", "_") + ".log")}'
        self.assertEqual(sorted(re.sub(r'wall=\d+s', 'wall=Ns', l) for l in lines[:-1] if not l.startswith('  ')), sorted(line(n) for n in ('a 1', 'b', 'c', 'd', 'e')))
        wall = re.search(r'wall=(\d+)s', next(l for l in lines if l.startswith('PASS d ')))[1]  # no backslash in an f-string (Python 3.11)
        at = lines.index(re.sub('wall=Ns', f'wall={wall}s', line('d')))
        self.assertEqual(lines[at + 1:at + 4], ['  OVERHALF x: 9 s of its 10 s limit', '  OVERHALF pre-flight quick y: 3 s of its 4 s limit', '  MEMORY peak=30MB'],
                         'distinct OVERHALF lines, then the largest MEMORY peak at a line start (the PREFLIGHT line does not count)')
        self.assertEqual(sum(l.startswith('  ') for l in lines), 3, 'no extra lines for a stage without them')
        self.assertRegex(lines[-1], r'^FAIL 4 of 5 stages passed in \d+s wall; stages together wall=\d+s compile=16s run=4s; failed: b$')
        at = lambda n, part: float((marks / f'{n}.{part}').read_text())
        self.assertGreater(at('c', 'start'), at('a 1', 'end'), 'c waits for a')
        events = sorted([(at(n, 'start'), 1) for n in 'bcde'] + [(at('a 1', 'start'), 1)] + [(at(n, 'end'), -1) for n in ('a 1', 'b', 'c', 'd', 'e')])
        most = now = 0
        for _, step in events:
            now += step
            most = max(most, now)
        self.assertEqual(most, 2, 'two stages at once under --jobs 2')
        self.assertIn(f'env g++-14 {self.root}', (logs / 'a_1.log').read_text())
        self.assertIn('env None', (logs / 'b.log').read_text().replace(os.environ.get('CXX', 'None'), 'None'))
        with redirect_stdout(io.StringIO()) as out:
            self.assertTrue(CHECKS.run(self.root, [stage('only', 0)], logs, 1))
        self.assertRegex(out.getvalue().splitlines()[-1], r'^PASS 1 of 1 stages passed in \d+s wall; stages together wall=\d+s compile=3s run=1s$')

    def test_printing_base(self):
        """printing_base: the newest commit whose header blob the evidence records (a Coverage run line, or Machine code
        lines tying it to such a blob) when the tokens outside printing code and access labels are unchanged and the Lite
        form too, on master as on a branch; the stages then hold `<stem> printing` and skip coverage when it passes."""
        git = lambda *a: subprocess.run(['git', *a], cwd=self.root, capture_output=True, text=True, check=True,
                                        env=dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null')).stdout.strip()
        h, form = '02-Data Structures/002-w.hpp', '02-Data Structures/002-w_lite.hpp'
        old = '#pragma once\nstruct W {\n    int a = 1;\n    int get() const { return a; }\n};\n'
        (self.root / h).write_text(old)
        git('init', '-q', '-b', 'master')
        git('add', '-A')
        commit = lambda m: git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-am', m)
        commit('base')
        base = git('rev-parse', 'HEAD')
        doc, blob = self.root / '02-Data Structures/Docs/002-w.md', git('rev-parse', f'HEAD:{h}')[:12]
        doc.parent.mkdir(exist_ok=True)
        record = lambda b: f'Coverage run (2026-12-20, header blob `{b}`)\n'
        printing = ('#pragma once\nstruct W {\n    int a = 1;  // a comment\n    int get() const { return a; }\n'
                    '    friend std::ostream &operator<<(std::ostream &os, const W &w) { return os << w.shown(); }\n\n'
                    'protected:\n    int shown() const { return a; }\n    template<typename O>\n    friend void debugView(const W &w, O &out) { out("a", w.a); }\n};\n')
        cases = ((old, None, 'unchanged'), (printing, base, 'printing, a helper only it calls, an access label and a comment'),
                 (printing.replace('return a; }\n    friend', 'return a + 1; }\n    friend'), None, 'another function changed'),
                 (printing.replace('w.shown()', 'w.a') + 'inline int other(W w) { return w.shown(); }\n', None, 'a helper other code calls'),
                 (printing.replace('std::ostream &os', 'int s').replace('return os << w.shown()', 'return w.a << s'), None, 'a shift operator is no printing'))
        for text, want, what in cases:
            (self.root / h).write_text(text)
            self.assertIsNone(CHECKS.printing_base(self.root, h), f'{what}: no record names a blob')
            doc.write_text(f'Mutation sample (2026-12-20, header blob `{blob}`): 3 of 3 killed\n')
            self.assertIsNone(CHECKS.printing_base(self.root, h), f'{what}: a mutation sample alone is no record')
            doc.write_text(record(blob))
            self.assertEqual(CHECKS.printing_base(self.root, h), want, what)
            doc.unlink()
        doc.write_text(record(blob))
        (self.root / h).write_text(old.replace('return a;', 'return a + 1;'))
        commit('a change on master')
        (self.root / h).write_text(printing.replace('return a; }\n    friend', 'return a + 1; }\n    friend'))
        self.assertIsNone(CHECKS.printing_base(self.root, h), 'on master: a committed change since the recorded blob is no printing')
        now = git('rev-parse', f'HEAD:{h}')[:12]
        doc.write_text(record(blob) + f'Machine code (2026-12-20, header blob `{now}`, base blob `{blob}`): identical against {base[:12]}, 2 builds\n')
        self.assertEqual(CHECKS.printing_base(self.root, h), git('rev-parse', 'HEAD'), 'a Machine code line ties the committed blob to the record')
        git('reset', '-q', '--hard', base)
        doc.write_text(record(blob))
        (self.root / h).write_text(printing)
        got = {s[0]: s for s in CHECKS.stages(self.root, [h], [])}
        self.assertEqual(got['002-w printing'][1][1:], [T + '06-compare.py', 'same', h, '--printing', '--base', base, '--tester', T + '02-Data Structures/002-w_tester.py'])
        self.assertEqual(got['002-w coverage'][3], ('002-w printing', True, True))
        self.assertNotIn('002-w mutation', got)
        (self.root / form).write_text('#pragma once\n')
        self.assertIsNone(CHECKS.printing_base(self.root, h), 'a new Lite form is new code: coverage runs')
        self.assertNotIn('002-w printing', [s[0] for s in CHECKS.stages(self.root, [h], [])])
        (self.root / form).unlink()
        self.assertIsNone(CHECKS.printing_base(self.root, '02-Data Structures/001-z.hpp'), 'a header the base lacks')
        self.assertIsNone(CHECKS.printing_base(self.root, '08-Python/001-m.py'), 'a module')

    def test_moved_base(self):
        """moved_base: the newest commit whose blobs of the header and its Lite form the evidence records, when both hold its
        blocks in another order, spacing, labels or comments; the stages then hold `<stem> moved`, which the tester's stages and
        coverage wait for, unless the tester changed too, and `<stem> overview` once the document has an Overview. overviews():
        a changed document, a header another document's copy list cites, every document after a change of the template or debug."""
        git = lambda *a: subprocess.run(['git', *a], cwd=self.root, capture_output=True, text=True, check=True,
                                        env=dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null')).stdout.strip()
        h, form, tester = '02-Data Structures/002-w.hpp', '02-Data Structures/002-w_lite.hpp', T + '02-Data Structures/002-w_tester.py'
        one, two = 'inline int one() { return 1; }\n', 'inline int two() { return 2; }\n'
        for f in (h, form):
            (self.root / f).write_text(f'#pragma once\n\n{one}{two}')
        git('init', '-q', '-b', 'master')
        git('add', '-A')
        git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'base')
        base, doc = git('rev-parse', 'HEAD'), self.root / '02-Data Structures/Docs/002-w.md'
        doc.parent.mkdir(exist_ok=True)
        blob = lambda f: git('rev-parse', f'HEAD:{f}')[:12]
        both = f'Coverage run (2026-12-20, header blob `{blob(h)}`)\nCoverage run (2026-12-20, lite blob `{blob(form)}`)\n'
        doc.write_text(both)
        self.assertIsNone(CHECKS.moved_base(self.root, h), 'unchanged')
        moved = f'#pragma once\n\n// --- TWO ---\n\n// R: 2\n{two}\n{one}'
        for f in (h, form):
            (self.root / f).write_text(moved)
            self.assertEqual(CHECKS.moved_base(self.root, h), base, f'{f} moved')
        doc.write_text(both.split('\n')[0] + '\n')
        self.assertIsNone(CHECKS.moved_base(self.root, h), 'no record of the Lite form')
        doc.write_text(both)
        stages = lambda changed=(): {s[0]: s for s in CHECKS.stages(self.root, [h], list(changed))}
        got = stages()
        self.assertEqual(got['002-w moved'][1][1:], [T + '06-compare.py', 'same', h, '--moved', '--base', base, '--tester', tester])
        for name in ('002-w coverage', '002-w full g++', '002-w full g++-14'):
            self.assertEqual(got[name][3], ('002-w moved', True, True) if name.endswith('coverage') else ('002-w moved', True), name)
        self.assertEqual(got['002-w stress'][3], '002-w full g++')
        self.assertNotIn('002-w overview', got)
        self.assertNotIn('002-w moved', stages([tester]), 'its tester changed: its tests run')
        doc.write_text(f'# W\n\n## Overview\n\nText.\n\n{both}')
        self.assertEqual(stages()['002-w overview'][1][1:], [T + '09-overview.py', 'check', '02-Data Structures/Docs/002-w.md'])
        extra = lambda headers=(), changed=(): [(n, a) for n, a in CHECKS.overviews(self.root, list(headers), list(changed))]
        path, other = '02-Data Structures/Docs/002-w.md', '03-Geometry/001-p.hpp'
        self.assertEqual([extra(), extra([h]), extra([], [path])], [[], [('002-w', [path])], [('002-w', [path])]], 'a document that changed alone')
        self.assertEqual(extra([other]), [], 'no copy list takes its pieces')
        doc.write_text(doc.read_text() + f'<a href="x"><code>{other}</code></a>\n')
        self.assertEqual(extra([other]), [('001-p', [other])], 'a header without an Overview that a copy list cites')
        self.assertEqual(extra([h], ['01-Core/01-template.hpp']), [('every', [])])
        self.assertEqual({s[0]: s for s in CHECKS.stages(self.root, ['01-Core/02-debug.hpp'], [])}['every overview'][1][1:], [T + '09-overview.py', 'check'])
        (self.root / form).write_text(moved.replace('return 2', 'return 3'))
        self.assertIsNone(CHECKS.moved_base(self.root, h), 'the Lite form\'s code changed')
        (self.root / form).unlink()
        self.assertIsNone(CHECKS.moved_base(self.root, h), 'the Lite form is gone')

    def test_run_printing(self):
        """A stage after (printing stage, True) prints SKIP when that stage passed and runs when it failed, which prints NOTE
        and fails nothing; one after (stage, True, True) is then held, with the functions that differ and the command that starts it."""
        marks, logs = self.root / 'marks', self.root / 'logs'
        marks.mkdir()
        stage = lambda n, code=0, after=None: (n, [sys.executable, '-c', self.fake(marks), n, '0', str(code)], {}, after)
        for code in (0, 1):
            plan = [stage('x printing', code), stage('x coverage', 0, ('x printing', True)), stage('x mutation', 0, ('x printing', True))]
            with redirect_stdout(io.StringIO()) as out:
                self.assertTrue(CHECKS.run(self.root, plan, logs, 2), code)
            lines = out.getvalue().splitlines()
            self.assertEqual([l.split()[0] for l in lines[:3] if not l.startswith(' ')].count('SKIP'), 2 if code == 0 else 0, lines)
            self.assertEqual(lines[0].split()[0], 'PASS' if code == 0 else 'NOTE', lines)
            self.assertEqual((marks / 'x coverage.start').is_file(), code == 1, 'the coverage stage ran')
            (marks / 'x coverage.start').unlink(missing_ok=True)
        for f in marks.iterdir():
            f.unlink()
        listing = ''.join(f'    f{k}(int)\n' for k in range(10)) + '    f1(int)\n    ... 3 more'
        proof = ('x printing', [sys.executable, '-c', f'print("DIFFER b: 13 of 90 functions\\n" + {listing!r} + "\\nsame: DIFFERENT"); raise SystemExit(1)'], {}, None)
        with redirect_stdout(io.StringIO()) as out:
            self.assertFalse(CHECKS.run(self.root, [proof, stage('x coverage', 0, ('x printing', True, True)), stage('x full g++')], logs, 2, "python3 '96-Local Testing/07-checks.py' C01"), 'incomplete')
        text, lines = out.getvalue(), out.getvalue().splitlines()
        self.assertIn('HELD x coverage: x printing failed, 10 found to differ: ' + '; '.join(f'f{k}(int)' for k in range(8)) + ' ...\n', text)
        self.assertRegex(lines[-2], r'^HELD 2 of 3 stages passed in .*; held: x coverage$')
        self.assertEqual(lines[-1], "  find why the code differs; if the difference is real, start the stage: python3 '96-Local Testing/07-checks.py' C01 --only '^x coverage$'")
        self.assertEqual(((marks / 'x coverage.start').exists(), (marks / 'x full g++.start').exists()), (False, True), 'coverage held, the other stage ran')
        with redirect_stdout(io.StringIO()) as out:
            self.assertTrue(CHECKS.run(self.root, [stage('x printing'), stage('x coverage', 0, ('x printing', True, True))], logs, 2))
            self.assertTrue(CHECKS.run(self.root, [stage('x coverage', 0, ('x printing', True, True))], logs, 2), 'started alone, as the command does')
        self.assertIn('SKIP x coverage: x printing passed (prints only)', out.getvalue())
        self.assertTrue((marks / 'x coverage.start').exists())
        plan = [stage('x moved'), stage('x full', 0, ('x moved', True)), stage('x stress', 0, 'x full')]
        with redirect_stdout(io.StringIO()) as out:
            self.assertTrue(CHECKS.run(self.root, plan, logs, 2))
        lines = [l for l in out.getvalue().splitlines() if l.startswith('SKIP')]
        self.assertEqual([l.split(' log=')[0] for l in lines], ['SKIP x full: x moved passed (moves only)', 'SKIP x stress: x moved passed (moves only)'])
        self.assertFalse((marks / 'x stress.start').exists(), 'a stage after a skipped one is skipped too')

    def test_hash(self):
        marks, logs = self.root / 'marks', self.root / 'logs'
        marks.mkdir()
        target = '01-Core/05-x.hpp'
        plan = CHECKS.stages(self.root, [target], [])
        files = CHECKS.watched(self.root, plan, [target])
        for f in (target, '01-Core/06-y.hpp', '02-Data Structures/001-z.hpp', '02-Data Structures/002-w.hpp', '01-Core/999-all.hpp',
                  T + '01-Core/05-x_tester.py', T + '01-Core/05-x_cases.cpp', T + '01-Core/_05_x_runner.py', T + '01-Core/06-y_tester.cpp',
                  T + '02-Data Structures/004-u_tester.py', T + '_00_r.py'):
            self.assertIn(f, files, 'targets, includers, every library header beside integration, testers, their files and imports')
        self.assertNotIn(T + '00-Tools/03-c_tester.py', files, 'a tool tester no stage runs')
        self.assertFalse([f for f in files if Path(f).is_absolute()], 'no interpreter path')
        (self.root / (T + '01-Core/05-x_benchmark.jsonl')).write_text('{}\n')
        (self.root / '.gitignore').write_text('*.jsonl\n')
        self.assertIn(T + '01-Core/05-x_benchmark.jsonl', CHECKS.watched(self.root, plan, [target]), 'outside git nothing is ignored')
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        self.assertNotIn(T + '01-Core/05-x_benchmark.jsonl', CHECKS.watched(self.root, plan, [target]), 'a log git ignores')
        watched = CHECKS.watched(self.root, [p for p in plan if p[0] != 'integration'], [target])
        self.assertNotIn('02-Data Structures/002-w.hpp', watched, 'without integration, a header no stage reaches')
        self.assertIn('02-Data Structures/001-z.hpp', watched, 'its tester includes it')
        named = CHECKS.watched(self.root, [('', [T + '02-Data Structures/004-u_tester.py'], {}, None)], [])
        self.assertEqual({'01-Core/05-x.hpp', '01-Core/06-y.hpp'} - set(named), set(), 'a header an imported module names, and what it includes')
        far, name = '02-Data Structures/002-w.hpp', T + '01-Core/09-named_tester.py'
        for text, hit in (("ROOT / '02-Data Structures/002-w.hpp'", True), ("ROOT / '02-Data Structures' / '002-w.hpp'", True), ("'002-w.hpp'", True),
                          ("'02-Data Structures/w.hpp'", False), ("'x002-w.hpp'", False)):
            (self.root / name).write_text(text)
            self.assertEqual(far in CHECKS.watched(self.root, [('', [name], {}, None)], []), hit, f'{text}: a path with a space, one joined from parts, a bare name')
            self.assertEqual(name in CHECKS.users(self.root, [far]), hit, text)
        (self.root / name).unlink()
        stage = lambda n, code='': (n, [sys.executable, '-c', self.fake(marks), n, '0', '0', code, T + '02-Data Structures/004-u_tester.py'], {}, None)  # a tester among its words
        for code, gone in ((f'open({str(self.root / target)!r}, "a").write("// edited\\n")', [target]),
                           (f'import os; os.unlink({str(self.root / T / "_00_r.py")!r})', [T + '_00_r.py']), ('', [])):
            with redirect_stdout(io.StringIO()) as out:
                ok = CHECKS.checked(self.root, [stage('quiet'), stage('editor', code)], [target], logs, 2)
            text = out.getvalue().splitlines()
            self.assertEqual(ok, not gone, code)
            self.assertRegex(text[0], r'^HASH \d+ files the stages build or read$')
            self.assertEqual([l for l in text if 'during the run' in l],
                             [f'FAIL changed during the run: {f}' for f in gone] or [f'PASS {text[0].split()[1]} files unchanged during the run'], code)

    def coverage(self, files, target):
        for name, text in files.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text)
        for name in ('_00_memory_cap.py', '_00_memory_gate.py'):
            shutil.copy(TOOL.parent / name, self.root / T / name)
        out = self.root / 'cov.log'
        env = dict(os.environ, CP_MEMORY_GATE=str(self.root / 'gate.json'), CP_MEMORY_GATE_RESERVE_MB='0')
        env.pop('CP_MEMORY_CAPPED', None)
        with open(out, 'w') as sink:
            code = subprocess.run([sys.executable, '-c', 'import importlib.util, sys; s = importlib.util.spec_from_file_location("c", sys.argv[1]); '
                                   'm = importlib.util.module_from_spec(s); s.loader.exec_module(m); from pathlib import Path; '
                                   'sys.exit(m.Coverage(Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])).run())',
                                   str(TOOL), str(self.root), target, str(self.root / 'logs')], stdout=sink, stderr=subprocess.STDOUT, env=env, timeout=600).returncode
        return code, out.read_text(), (self.root / 'logs' / f'coverage-{Path(CHECKS.header_of(target)).stem}.txt')

    TOY = '#pragma once\ninline int f(int x) {\n    if (x > 100) {\n        return -x;\n    }\n    return x + 1;\n}\n'
    TOY_TESTER = ('import os, shlex, subprocess, sys, tempfile\nfrom pathlib import Path\nhere = Path(__file__).resolve().parent\n'
                  'with tempfile.TemporaryDirectory() as d:\n    cxx = shlex.split(os.environ.get("CXX", "g++"))\n'
                  '    for name, flags in (("a", ["-O2", "-Werror"]), ("b", ["-O0", "-g", "-fsanitize=address"])):\n'
                  '        subprocess.run([*cxx, "-std=gnu++20", *flags, "-c", str(here / "005-t_cases.cpp"), "-o", f"{d}/{name}.o"], check=True)\n'
                  '        subprocess.run([*cxx, *flags, f"{d}/{name}.o", "-o", f"{d}/{name}"], check=True)\n'
                  '        r = subprocess.run([f"{d}/{name}"]); print("ran", name, r.returncode); sys.exit(r.returncode) if r.returncode else None\n')

    def tools(self):
        missing = [t for t in ('g++', 'gcov', 'clang++', 'llvm-cov', 'llvm-profdata') if not shutil.which(t)]
        if missing:
            self.skipTest(f'SKIP coverage fixtures: {", ".join(missing)} not installed')

    def test_coverage_cpp(self):
        self.tools()
        cases = '#include "../../02-Data Structures/005-t.hpp"\nint main() { return f(1) + f(2) == 5 ? 0 : 1; }\n'
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': self.TOY, T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER,
                                            T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 0, log)
        text = listing.read_text()
        self.assertRegex(text, r'(?m)^LINES g\+\+ [\d.]+ --coverage, gcov [\d.]+: \d+ lines of 02-Data Structures/005-t.hpp with a counter in 2 object files, 1 never executed\n  4: return -x;$')
        self.assertRegex(text, r'(?m)^BRANCHES clang\+\+ [\d.]+ -O1 source-based coverage, llvm-cov [\d.]+: 1 branches of 02-Data Structures/005-t.hpp in 2 binaries, '
                               r'1 with an outcome never taken\n  3:9 true=0 false=4  x > 100$')  # f(1) and f(2) in each of 2 binaries, once
        for want in ('COMMAND lines g++: ', 'COMMAND branches clang++: ', 'COMMAND branches: ', 'COMMAND lines: ', 'PASS coverage 02-Data Structures/005-t.hpp'):
            self.assertIn(want, text)
            self.assertIn(want, log, 'the log holds the listing too')
        self.assertIn('ran b 0', log)
        self.assertRegex(text, r'(?m)^UNEMITTED g\+\+ [\d.]+: 0 function bodies of 02-Data Structures/005-t.hpp ')

    def test_regions(self):
        """Two regions of one function at one range stay apart, the instantiations of one region add up."""
        row = lambda t, f, file=0: [3, 5, 3, 9, t, f, file, 0, 4]
        functions = [dict(filenames=['h', 'h', 'x'], branches=[row(2, 0), row(0, 2, 1), row(9, 9, 2)]), dict(filenames=['h', 'h'], branches=[row(1, 0), row(0, 1, 1)]),
                     dict(filenames=['h'], branches=[row(5, 6)])]
        self.assertEqual(CHECKS.regions(functions, lambda name: name if name == 'h' else None),
                         {('h', 3, 5, 3, 9, 1, 2): [3, 0], ('h', 3, 5, 3, 9, 2, 2): [0, 3], ('h', 3, 5, 3, 9, 1, 1): [5, 6]})

    def test_coverage_shared_range(self):
        self.tools()
        header = ('#pragma once\n#define PICK(c) ((c) ? 1 : 2)\ninline int g(int a, int b) { return PICK(a > 0) + PICK(b > 0); }\n'
                  'template<typename T> int h(T x) { return x > 0 ? 1 : 2; }\n')
        cases = '#include "../../02-Data Structures/005-t.hpp"\nint main() { return g(1, -1) + h(1) + h(-1L) == 6 ? 0 : 1; }\n'
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': header, T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER,
                                            T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 0, log)
        self.assertRegex(listing.read_text(), r'(?m)^BRANCHES clang\+\+ .*: 3 branches of 02-Data Structures/005-t.hpp in 2 binaries, 2 with an outcome never taken\n'
                         r'  2:18 \(1 of 2 here\) true=2 false=0  \(c\)$\n  2:18 \(2 of 2 here\) true=0 false=2  \(c\)$',
                         "a macro's two uses hide no outcome from each other; two instantiations of one template do add up")

    def test_bodies(self):
        src = ('template<typename T> concept C = requires (T a) {\n    a + a;\n};\n'
               'template<typename T> requires requires (T a) { a * a; }\nT sq(T a) {\n    return a * a;\n}\n'
               'struct M {\n    int v, w;\n    M(int n) : v{n}, w(n) {\n        v += 1;\n    }\n'
               '    int inv() const requires (sizeof(int) == 4) {\n        return v;\n    }\n'
               '    template<typename U> U adj(U u) const requires C<U> {\n        return u;\n    }\n'
               '    auto f() -> int requires true {\n        return 1;\n    }\n'
               '    int g() { return "{"[0] + /* } */ 0; } // {\n};\n')
        self.assertEqual(CHECKS.bodies(src), [(5, 7), (10, 12), (13, 15), (16, 18), (19, 21), (22, 22)],
                         'requires expressions apart; initializers in braces, trailing requires-clauses with and without parentheses, '
                         'literals and comments skipped')

    def test_coverage_level(self):
        """Both wrappers build at -O1 what a tester asks for at -O2 and above, in place, and pass a lower level and every other argument on."""
        for name, text in (('g++', CHECKS.GCC_WRAPPER.format(gxx='echo')), ('clang++', CHECKS.CLANG_WRAPPER.format(gxx='false', clang='echo'))):
            for level, want in (('-O2', '-O1'), ('-O3', '-O1'), ('-Ofast', '-O1'), ('-O1', '-O1'), ('-O0', '-O0')):
                out = subprocess.run(['bash', '-c', text, 'wrapper', '-std=gnu++20', level, '-DNDEBUG', '-fsyntax-only', 'a b.cpp'], capture_output=True, text=True).stdout
                self.assertIn(f' -std=gnu++20 {want} -DNDEBUG -fsyntax-only a b.cpp', out, (name, level))

    def test_coverage_killed(self):
        """A clang++ that refuses a file leaves the branches to gcov's arcs, one killed at the memory cap does not: the stage fails."""
        for code, say, noted in ((1, 'error: no', True), (137, '', False), (134, 'clang++: error: unable to execute command: Killed', False)):
            with tempfile.TemporaryDirectory() as d:
                (clang := Path(d) / 'clang').write_text(f'#!/bin/sh\necho "{say}" >&2\nexit {code}\n')
                clang.chmod(0o755)
                text, fails = CHECKS.CLANG_WRAPPER.format(gxx='false', clang=clang), Path(d) / 'fails'
                got = subprocess.run(['bash', '-c', text, 'wrapper', '-c', 'a.cpp', '-o', 'a.o'], env=dict(os.environ, CP_COV_FAILS=str(fails))).returncode
                self.assertEqual((got, fails.is_file()), (code, noted))
        self.tools()
        (fake := self.root / 'bin' / 'clang++').parent.mkdir()
        fake.write_text(f'#!/bin/sh\ncase "$*" in *version*) exec {shutil.which("clang++")} "$@";; esac\nkill -9 $$\n')
        fake.chmod(0o755)
        cases = '#include "../../02-Data Structures/005-t.hpp"\nint main() { return f(1) == 2 ? 0 : 1; }\n'
        with patch.dict(os.environ, PATH=f'{fake.parent}:{os.environ["PATH"]}'):
            code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': self.TOY, T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER,
                                                T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 1, log)
        self.assertIn('FAIL branches clang++', listing.read_text())
        self.assertNotIn('SKIP branches', listing.read_text())

    def test_coverage_werror(self):
        self.tools()
        header = ('#pragma once\n#include <numeric>\n#include <vector>\nstruct D {\n    std::vector<int> p;\n'
                  '    explicit D(int n) : p(n) { std::iota(p.begin(), p.end(), 0); }\n'
                  '    int find(int x) { while (p[x] != x) { x = p[x] = p[p[x]]; } return x; }\n};\n')
        cases = ('#include "../../02-Data Structures/005-t.hpp"\n'
                 'int main() { D d(5); std::vector<D> all; all.push_back(d); all.emplace_back(3); return d.find(4) + int(all.size()) - 6; }\n')
        tester = self.TOY_TESTER.replace('("a", ["-O2", "-Werror"])', '("a", ["-O1", "-g", "-D_GLIBCXX_DEBUG", "-Wall", "-Wextra", "-Wconversion", "-Werror"])')
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': header, T + '02-Data Structures/005-t_tester.py': tester,
                                            T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 0, log)  # g++ warns falsely inside libstdc++ under --coverage at -O1 with _GLIBCXX_DEBUG: no error there
        self.assertIn('ran a 0', log)

    def test_coverage_unused(self):
        self.tools()
        header = self.TOY + ('inline int g(int x) {\n    return x * 3;\n}\ntemplate<typename T> T h(T a) {\n    return a * 2;\n}\n'
                             'template<typename T> struct S {\n    T v;\n    T used() const { return v; }\n    T unused() const {\n        return v + 1;\n    }\n};\n')
        lite = '#pragma once\ninline int fLite(int x) {\n    if (x > 100) return -x;\n    return x + 1;\n}\ninline int gLite(int x) {\n    return x;\n}\n'
        cases = ('#include "../../02-Data Structures/005-t.hpp"\n#include "../../02-Data Structures/005-t_lite.hpp"\n'
                 'int main() { S<int> s{1}; return f(1) + fLite(2) + s.used() == 6 ? 0 : 1; }\n')
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': header, '02-Data Structures/005-t_lite.hpp': lite,
                                            T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER, T + '02-Data Structures/005-t_cases.cpp': cases},
                                           '02-Data Structures/005-t_lite.hpp')
        self.assertEqual(code, 0, log)
        text = listing.read_text()
        self.assertRegex(text, r'(?m)^COVERAGE 02-Data Structures/005-t.hpp blob \w+, 02-Data Structures/005-t_lite.hpp blob \w+ ')
        self.assertRegex(text, r'(?m)^LINES .* lines of 02-Data Structures/005-t.hpp with a counter in 2 object files, 1 never executed\n  4: return -x;$')
        self.assertRegex(text, r'(?m)^UNEMITTED .*: 3 function bodies of 02-Data Structures/005-t.hpp .*\n  8-10: inline int g\(int x\) \{\n  11-13: template<typename T> T h\(T a\) \{\n  17-19: T unused\(\) const \{$')
        self.assertRegex(text, r'(?m)^LINES .* lines of 02-Data Structures/005-t_lite.hpp with a counter in 2 object files, 0 never executed$')
        self.assertRegex(text, r'(?m)^UNEMITTED .*: 1 function bodies of 02-Data Structures/005-t_lite.hpp .*\n  6-8: inline int gLite')
        self.assertRegex(text, r'(?m)^BRANCHES clang\+\+ .* of 02-Data Structures/005-t_lite.hpp in 2 binaries, 1 with an outcome never taken$')

    def test_coverage_clang_only(self):
        self.tools()
        cases = '#include "../../02-Data Structures/005-t.hpp"\n#ifdef __clang__\n#error clang-only failure\n#endif\nint main() { return f(1) == 2 ? 0 : 1; }\n'
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': self.TOY, T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER,
                                            T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 0, log)
        text = listing.read_text()
        self.assertIn('SKIP branches clang++', text)
        self.assertIn('clang-only failure', text)
        self.assertRegex(text, r'(?m)^BRANCHES gcov [\d.]+ arcs \(stand-in\): \d+ branch shapes of .*, [1-9]\d* with an arc never taken$')
        self.assertNotIn('BRANCHES clang++', text)

    def test_coverage_failure(self):
        self.tools()
        cases = '#include "../../02-Data Structures/005-t.hpp"\nint main() { return f(1) == 3 ? 0 : 1; }\n'
        code, log, listing = self.coverage({'02-Data Structures/005-t.hpp': self.TOY, T + '02-Data Structures/005-t_tester.py': self.TOY_TESTER,
                                            T + '02-Data Structures/005-t_cases.cpp': cases}, '02-Data Structures/005-t.hpp')
        self.assertEqual(code, 1, log)
        self.assertIn('FAIL lines g++', listing.read_text())
        self.assertIn('FAIL coverage 02-Data Structures/005-t.hpp', log)
        code, log, _ = self.coverage({}, '02-Data Structures/009-none.hpp')
        self.assertEqual(code, 1)
        self.assertIn('FAIL coverage 02-Data Structures/009-none.hpp: no such file', log)

    def test_coverage_python(self):
        module = 'def f(x):\n    if x > 100:\n        return -x\n    return x + 1\n'
        tester = ('import importlib.util, sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[2] / "96-Local Testing"))\n'
                  'import _00_memory_cap\n_00_memory_cap.ensure()\n'
                  'p = Path(__file__).resolve().parents[2] / "08-Python/001-m.py"\ns = importlib.util.spec_from_file_location("001-m", p)\n'
                  'm = importlib.util.module_from_spec(s); s.loader.exec_module(m)\nassert m.f(1) == 2\nprint("PASS m")\n')
        code, log, listing = self.coverage({'08-Python/001-m.py': module, T + '08-Python/001-m_tester.py': tester}, '08-Python/001-m.py')
        self.assertEqual(code, 0, log)
        text = listing.read_text()
        self.assertRegex(text, r'(?m)^LINES CPython [\d.]+ trace: 1 lines of 08-Python/001-m.py never reached\n  3: return -x$')
        self.assertIn("-m trace --count --missing", text)
        second = tester.replace('assert m.f(1) == 2', 'assert m.f(101) == -101')
        code, log, listing = self.coverage({T + '08-Python/001-m_b_tester.py': second}, '08-Python/001-m.py')
        self.assertEqual(code, 0, log)
        self.assertRegex(listing.read_text(), r'(?m)^LINES CPython [\d.]+ trace: 0 lines of 08-Python/001-m.py never reached$', 'the counts of both testers add up')

    def test_cli(self):
        cli = lambda *args: subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, timeout=120)
        r = cli('C03', '--list', '--only', '^(07-modint (full g\\+\\+|coverage)|cross)$', '--also', 'cross=echo hi', '--logs', str(self.root))  # anchored: a changed header of the tree adds its own stages
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        tester = f"{sys.executable} '96-Local Testing/01-Core/07-modint_tester.py' --mode full --seed 1"
        self.assertEqual(r.stdout.splitlines(), [f'07-modint full g++: CXX=g++ {tester}',
                                                 f"07-modint coverage: {sys.executable} '96-Local Testing/07-checks.py' --coverage 01-Core/07-modint.hpp --logs {self.root}",
                                                 "cross: bash -c 'echo hi'"])
        r = cli('C03', '--list', '--only', '^07-modint (stress|quick g\\+\\+-14)$')
        self.assertTrue(r.stdout.startswith(f"07-modint quick g++-14: CXX=g++-14 {sys.executable} '96-Local Testing/01-Core/07-modint_tester.py' --mode quick"), r.stdout)
        self.assertTrue(r.stdout.endswith('--mode stress --seed 1  (after 07-modint full g++)\n'), r.stdout)
        r = cli('C17', '--list', '--only', ' mutation$')  # anchored: 007-permutation's stages hold the letters
        self.assertEqual((r.returncode, 'no stage matches' in r.stderr), (1, True), 'no mutation stage (user decision 2026-12-21)')
        r = cli('--headers', '02-Data Structures/001-dsu.hpp', '--list', '--only', '^001-dsu full g')
        self.assertEqual((r.returncode, len(r.stdout.splitlines())), (0, 2), r.stderr)
        r = cli('C03', '--only', 'no such stage')
        self.assertEqual((r.returncode, r.stdout, r.stderr), (1, '', "--only 'no such stage': no stage matches\n"))
        for args, message in ((('C03', '--jobs', '0'), '--jobs must be at least 1'), (('C03', '--headers', 'x.hpp'), 'give a plan id or --headers'),
                              ((), 'give a plan id or --headers'), (('--headers', 'no/such.hpp'), 'no such file under the root: no/such.hpp')):
            r = cli(*args)
            self.assertEqual(r.returncode, 2, args)
            self.assertIn(message, r.stderr, args)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--mode', choices=('quick', 'full', 'stress'), default=os.environ.get('CP_TEST_MODE', 'full'))
    parser.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '42')), help='unused: no randomness')
    MODE = parser.parse_args().mode
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    print(f'final-check command checks: mode={MODE} tests={suite.countTestCases()}', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f'\033[{32 if ok else 31}m' if tty else '') + ('PASS' if ok else 'FAIL') + ('\033[0m' if tty else ''), flush=True)
    raise SystemExit(not ok)
