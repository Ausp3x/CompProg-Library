"""The command line the tool testers (00-Tools/*_tester.py) share: --mode, --seed and -k, the choice of tests, the verdict line."""
import argparse
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_memory_cap  # noqa: E402
from _00_records import NO_TEST  # noqa: E402


def parser(doc, rounds=None, about='seeded random rounds in stress mode', random=True):
    """An argument parser with --mode and --seed, whose defaults are CP_TEST_MODE and CP_TEST_SEED, -k, and --rounds when given its default."""
    p = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--mode', choices=('quick', 'full', 'stress'), default=os.environ.get('CP_TEST_MODE', 'full'), help='(default %(default)s)')
    p.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '42')), help=None if random else 'unused: no randomness')
    if rounds is not None:
        p.add_argument('--rounds', type=int, default=rounds, help=about)
    p.add_argument('-k', metavar='TEXT', action='append', default=[], help='only the tests whose Class.name holds TEXT, for example Sync. for a class; repeat it for more')
    return p


def tests(cases, k=(), keep=lambda name: True):
    """The suite of the cases' tests whose `Class.name` holds a text of k (none: all) and whose name keep() takes in this mode, in the
    cases' order; a text that no test holds in any mode ends the run with status 2."""
    named = [(c, n) for c in cases for n in unittest.defaultTestLoader.getTestCaseNames(c)]
    for text in k:
        if any(text in f'{c.__name__}.{n}' for c, n in named):
            continue
        print(f'FAIL -k {text!r}: no test holds it', file=sys.stderr)
        raise SystemExit(2)
    return unittest.TestSuite(c(n) for c, n in named if (not k or any(text in f'{c.__name__}.{n}' for text in k)) and keep(n))


def run(suite, k=(), summary=lambda result: ''):
    """Run the suite and print the verdict, green or red on a terminal; the exit status."""
    if k:
        _00_memory_cap.unrecorded()  # a part's peak is not the suite's
        if not suite.countTestCases():
            print(NO_TEST, flush=True)  # so that it is no pass of the changed part (_00_records.refusal())
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f'\033[{32 if ok else 31}m' if tty else '') + ('PASS' if ok else 'FAIL') + summary(result) + ('\033[0m' if tty else ''), flush=True)
    return int(not ok)
