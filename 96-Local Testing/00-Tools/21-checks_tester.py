#!/usr/bin/env python3
"""Checks for 96-Local Testing/07-checks.py, the final checks of a package derived from its files.

Every mode runs every test. Oracles: the stage list of a small fake tree written out by hand from the rule text
(05-testing.md, Package Checks); for a run, the times the fake stages record themselves and the TIMING lines they print.

Feature map:
the targets of a package (all its batches), of one batch, an unknown id -> test_targets;
the stages and their order: full on both compilers and a stress round waiting for the g++ run, extraction per target,
integration with --sanitizers for a Core target only, quick mode of the other testers whose C++ files reach a target
through includes (none for a header nothing includes) or whose Python text names a header that does (a path, a bare
name of the tester's own folder, a name in a `_NN_*.py` module it names; another folder's header of that name does not
count), full mode of a changed tester and of a tool tester whose
docstring names a changed script (a name in its code alone does not count), the three closing stages, --also stages,
a malformed --also and two stages of one name -> test_stages;
a run: one line and one log per stage, compile and run seconds summed over its TIMING lines, a stage after the one it
waits for, at most --jobs at once, a failing stage named with exit status 1 while the others still run, the stage's
environment -> test_run;
the command line on this tree: --list with --only and --also, an --only that matches no stage, and a bad --jobs -> test_cli.
"""
import argparse
import importlib.util
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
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
        self.assertEqual(CHECKS.targets_of(CHECKS.ROOT, 'C03'), ['01-Core/05-modint.hpp'])
        self.assertEqual(CHECKS.targets_of(CHECKS.ROOT, 'P005'), ['01-Core/05-modint.hpp', '01-Core/06-modintmini.hpp'])
        with self.assertRaisesRegex(SystemExit, 'P99999: no package or batch'):
            CHECKS.targets_of(CHECKS.ROOT, 'P99999')

    def test_stages(self):
        py = sys.executable
        changed = ['09-Contest Testing/10-grab.py', T + '00-Tools/03-c_tester.py', T + '02-Data Structures/001-z_tester.py', T + '01-Core/05-x_tester.py', 'gone_tester.py']
        got = CHECKS.stages(self.root, ['01-Core/05-x.hpp'], changed, ['cross=echo "a = b"'])
        x, full = T + '01-Core/05-x_tester.py', ['--mode', 'full', '--seed', '1']
        self.assertEqual(got, [
            ('05-x full g++', [py, x, *full], {'CXX': 'g++'}, None),
            ('05-x full g++-14', [py, x, *full], {'CXX': 'g++-14'}, None),
            ('05-x stress', [py, x, '--mode', 'stress', '--seed', '1'], {'CXX': 'g++'}, '05-x full g++'),
            ('extraction ops 05-x', [py, T + '05-extraction.py', 'ops', '--mode', 'full', '--filter', '05-x'], {}, None),
            ('extraction testers 05-x', [py, T + '05-extraction.py', 'testers', '--mode', 'full', '--filter', '05-x'], {}, None),
            ('integration', [py, T + '02-integration.py', '--sanitizers'], {}, None),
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
        self.assertEqual(names(['01-Core/05-x.hpp'])[6:12], ['06-y quick', '07-g quick', '08-h quick', '001-z quick', '004-u quick', 'workspace'],
                         "unchanged: every tester that reaches the header, in quick mode; 003-v names its own folder's aggregate, which does not")
        two = CHECKS.stages(self.root, ['02-Data Structures/002-w.hpp', '02-Data Structures/001-z.hpp'], [])
        self.assertEqual([s[0] for s in two], ['001-z full g++', '001-z full g++-14', '001-z stress', '002-w full g++', '002-w full g++-14', '002-w stress', 'extraction ops 002-w',
                                               'extraction testers 002-w', 'extraction ops 001-z', 'extraction testers 001-z', 'integration', 'workspace', 'consistency', 'braces'])
        self.assertEqual(two[10][1][2:], [], 'no --sanitizers without a Core target')
        self.assertEqual(two[-1][1][3:], ['02-Data Structures/002-w.hpp', '02-Data Structures/001-z.hpp'])
        for also, message in ((['=x'], 'NAME=COMMAND'), (['x'], 'NAME=COMMAND'), (['x='], 'NAME=COMMAND'), (['braces=true'], "share a name: \\['braces'\\]")):
            with self.assertRaisesRegex(SystemExit, message):
                CHECKS.stages(self.root, ['01-Core/05-x.hpp'], [], also)

    def test_run(self):
        marks, logs = self.root / 'marks', self.root / 'logs'
        marks.mkdir()
        fake = ('import os, sys, time; from pathlib import Path; n, s, code = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); '
                f'm = Path({str(marks)!r}); (m / (n + ".start")).write_text(str(time.monotonic())); time.sleep(s); '
                'print("TIMING a mode=full compile=1.25s run=0.50s"); print("  TIMING indented compile=9s run=9s"); print("TIMING b mode=full compile=2.00s run=0.25s extra"); '
                'print("env", os.environ.get("CXX"), os.getcwd()); (m / (n + ".end")).write_text(str(time.monotonic())); sys.exit(code)')
        stage = lambda n, s, code=0, after=None, env=None: (n, [sys.executable, '-c', fake, n, str(s), str(code)], env or {}, after)
        plan = [stage('a 1', 0.6, env={'CXX': 'g++-14'}), stage('b', 0.3, 3), stage('c', 0.3, after='a 1'), stage('d', 0.3), stage('e', 0.3)]
        out = io.StringIO()
        with redirect_stdout(out):
            ok = CHECKS.run(self.root, plan, logs, 2)
        lines = out.getvalue().splitlines()
        self.assertFalse(ok)
        self.assertEqual(sorted(re.sub(r'wall=\d+s', 'wall=Ns', l) for l in lines[:-1]),
                         sorted(f'{"FAIL" if n == "b" else "PASS"} {n} exit={3 if n == "b" else 0} wall=Ns compile=3s run=1s log={logs / (n.replace(" ", "_") + ".log")}' for n in ('a 1', 'b', 'c', 'd', 'e')))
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

    def test_cli(self):
        cli = lambda *args: subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, timeout=120)
        r = cli('C03', '--list', '--only', 'full|cross', '--also', 'cross=echo hi')
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        tester = f"{sys.executable} '96-Local Testing/01-Core/05-modint_tester.py' --mode full --seed 1"
        self.assertEqual(r.stdout.splitlines(), [f'05-modint full g++: CXX=g++ {tester}', f'05-modint full g++-14: CXX=g++-14 {tester}', "cross: bash -c 'echo hi'"])
        r = cli('C03', '--list', '--only', '^05-modint stress$')
        self.assertTrue(r.stdout.endswith('--mode stress --seed 1  (after 05-modint full g++)\n'), r.stdout)
        r = cli('C03', '--only', 'no such stage')
        self.assertEqual((r.returncode, r.stdout, r.stderr), (1, '', "--only 'no such stage': no stage matches\n"))
        r = cli('C03', '--jobs', '0')
        self.assertEqual(r.returncode, 2)
        self.assertIn('--jobs must be at least 1', r.stderr)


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
