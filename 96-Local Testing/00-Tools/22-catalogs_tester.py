#!/usr/bin/env python3
"""Checks for 96-Local Testing/00-Tools/22-catalogs.py and its builders in _22_catalogs/ (the local catalog index), offline:
nothing here fetches a page.

Every mode runs every test. Oracles: fixture index directories written by hand with the faults the check names, the
manifest rules of _18_manifest.py's docstring, SHA-1 and the codecs module for the fetcher's cache path and charsets, and
the Source Keys table of 00-Guidelines/09-sources.md for the key coverage.

Feature map:
check on a good fixture (ok, partial and unavailable rows, '# ' header lines and a '#include' data line) and on one
fault each (header, malformed row, unknown status, no file yet entries, missing file, wrong count, U+FFFD, no
MANIFEST.tsv), through the command line too (exit 0, exit 1 listing the rows) -> test_check_good, test_check_faults;
MANIFEST.tsv written from manifest rows: contest keys first in table order, an unbuilt contest key unavailable, side files
under their judge's key with their counted entries, then the check passes -> test_write;
contest keys read from the Kind column (contest kept, reference left out) -> test_contest_keys;
every contest key of 09-sources.md has a builder or is unavailable in the real MANIFEST.tsv, builders in name order ->
test_key_coverage;
the fetcher: cache path per host (misc without one) and per request body, charset from Content-Type before <meta>,
the aliases, utf-8 by default, decode through the saved .ct and its fallback for an unknown charset, an offline get
answering from the cache and None for an uncached or failed URL, FX_RETRY fetching again a recorded HTTP 5xx or curl
6, 28 or 56 failure and never a 404, 403 or empty record, use() moving every path -> test_fetch_*;
a derived key (UCUP) built from fixture QOJ files by category and source badge, unavailable without them; a HAND key
(LRJ) unavailable without its file and counted from it, never rewritten -> test_derived_and_hand;
no module names an absolute path or this checkout's path -> test_no_absolute_path;
the command line: list (every key with its module and function), keys refused beside list and check, an unknown key
refused before any fetch, an offline build of AOJ from a cached GitHub reply written into a fixture index (rows,
manifest row, MANIFEST.tsv, check), a builder that raises (no cache offline) exiting 1 with its old row kept, one
that raises after writing its file, its row and a new file leaving the first two as they were and the third removed while
the next builder still runs -> test_cli_*;
check on the real index in 96-Local Testing/.catalog-index (SKIP when absent, as on a fresh clone) -> test_real_index.
"""
import argparse
import ast
import base64
import contextlib
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DRIVER = HERE / '22-catalogs.py'
spec = importlib.util.spec_from_file_location('catalogs_under_test', DRIVER)
CAT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CAT)
fx, manifest = CAT.fx, CAT.manifest
MODE = 'full'
HEADER = 'key\tfile\tentries\tstatus\tnote\n'


def write(base, files):
    for rel, text in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')


GOOD = {
    'MANIFEST.tsv': HEADER + 'AA\tjudges/AA.tsv\t2\tok\ttwo rows\nBB\tlibs/BB.txt\t3\tpartial\theaders apart\n'
                    'CC\t\t0\tunavailable\trefused\n',
    'judges/AA.tsv': '1\tOne\ttag\thttps://a/1\n2\tTwo\t\thttps://a/2\n',
    'libs/BB.txt': '# repo https://github.com/x/y\nsrc/a.hpp\turl\n\n#include <a>\turl\n# pages https://y\nTitle\turl\n',
}


class Catalogs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='cp-catalogs-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        data, cache = fx.DATA, fx.CACHE
        self.addCleanup(lambda: setattr(fx, 'DATA', data) or setattr(fx, 'CACHE', cache))
        env = {k: os.environ.pop(k) for k in ('FX_OFFLINE', 'FX_RETRY') if k in os.environ}
        self.addCleanup(os.environ.update, env)

    def run_cli(self, *args, env=None):
        return subprocess.run([sys.executable, str(DRIVER), *args], capture_output=True, text=True, timeout=300,
                              env=dict(os.environ, **(env or {})))

    # ---- check
    def test_check_good(self):
        write(self.tmp, GOOD)
        self.assertEqual(manifest.check(str(self.tmp)), [])
        r = self.run_cli('check', '--data', str(self.tmp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('PASS catalogs', r.stdout)

    def test_check_faults(self):
        rows = GOOD['MANIFEST.tsv'].split('\n', 1)[1]
        cases = {
            'header': ('key\tfile\n' + rows, {}, 'line 1: header'),
            'malformed': (HEADER + rows + 'DD\tjudges/AA.tsv\ttwo\tok\tx\n', {}, 'line 5: malformed row'),
            'status': (HEADER + rows + 'DD\tjudges/AA.tsv\t2\tdone\tx\n', {}, "DD: status 'done'"),
            'no file': (HEADER + rows + 'DD\t\t4\tok\tx\n', {}, 'DD: no file, yet ok with 4 entries'),
            'missing': (HEADER + rows + 'DD\tjudges/DD.tsv\t1\tok\tx\n', {}, 'DD: judges/DD.tsv missing'),
            'count': (HEADER + rows + 'DD\tjudges/AA.tsv\t3\tok\tx\n', {}, 'DD: judges/AA.tsv holds 2 entries, the row says 3'),
            'fffd': (HEADER + rows + 'DD\twikis/DD.txt\t1\tok\tx\n', {'wikis/DD.txt': 'caf�\turl\n'}, 'DD: wikis/DD.txt holds 1 U+FFFD'),
        }
        for name, (text, extra, want) in cases.items():
            with self.subTest(name):
                d = self.tmp / name.replace(' ', '_')
                write(d, {**GOOD, 'MANIFEST.tsv': text, **extra})
                bad = manifest.check(str(d))
                self.assertEqual(len(bad), 1, bad)
                self.assertIn(want, bad[0])
        r = self.run_cli('check', '--data', str(self.tmp / 'count'))
        self.assertEqual(r.returncode, 1)
        self.assertIn('the row says 3', r.stdout)
        (self.tmp / 'none').mkdir()
        self.assertIn('MANIFEST.tsv: missing', manifest.check(str(self.tmp / 'none'))[0])

    def test_write(self):
        write(self.tmp, {'manifest/ZZ.tsv': 'ZZ\tjudges/ZZ.tsv\t1\tok\tlast\n', 'judges/ZZ.tsv': 'z\tZ\t\tu\n',
                         'manifest/QOJ.tsv': 'QOJ\tjudges/QOJ.tsv\t1\tok\tproblems\n', 'judges/QOJ.tsv': 'q\tQ\t\tu\n',
                         'judges/QOJ-contests.tsv': 'c1\tC\tpath\tu\nc2\tD\tpath\tu\n', 'manifest/_note.txt': 'not a row\n'})
        rows = manifest.write(str(self.tmp), ['QOJ', 'MISSING'])
        self.assertEqual([r.split('\t')[:4] for r in rows], [
            ['QOJ', 'judges/QOJ.tsv', '1', 'ok'], ['QOJ', 'judges/QOJ-contests.tsv', '2', 'ok'],
            ['MISSING', '', '0', 'unavailable'], ['ZZ', 'judges/ZZ.tsv', '1', 'ok']])
        self.assertTrue((self.tmp / 'MANIFEST.tsv').read_text(encoding='utf-8').startswith(HEADER))
        self.assertEqual(manifest.check(str(self.tmp)), [])

    def test_contest_keys(self):
        write(self.tmp, {'00-Guidelines/09-sources.md': '| Key | Kind | Source |\n|---|---|---|\n| ACL | contest | x |\n'
                         '| CGAL | reference | y |\n| A2OJ | contest | z |\n| lower | contest | w |\n'})
        self.assertEqual(manifest.contest_keys(self.tmp), ['ACL', 'A2OJ'])
        self.assertGreater(len(manifest.contest_keys()), 100)

    def test_key_coverage(self):
        table = CAT.builders()
        mods = [m for _, m, _ in table]
        self.assertEqual(mods, sorted(mods), 'builders in the order of their module names')
        built = {k for k, _, _ in table}
        unavailable = set()
        if (fx.DEFAULT / 'MANIFEST.tsv').exists():
            unavailable = {l.split('\t')[0] for l in (fx.DEFAULT / 'MANIFEST.tsv').read_text(encoding='utf-8').split('\n')[1:]
                           if l.count('\t') >= 4 and l.split('\t')[3] == 'unavailable'}
        left = [k for k in manifest.contest_keys() if k not in built and k not in unavailable]
        self.assertEqual(left, [], 'contest keys with no builder and not unavailable in the real MANIFEST.tsv')

    # ---- fetcher
    def test_fetch_path(self):
        fx.use(self.tmp)
        h = lambda k: hashlib.sha1(k.encode()).hexdigest()[:20]
        self.assertEqual(fx.path_for('https://judge.example/p?x=1'), f'{self.tmp}/cache/judge.example/{h("https://judge.example/p?x=1")}')
        self.assertEqual(fx.path_for('no host'), f'{self.tmp}/cache/misc/{h("no host")}')
        self.assertNotEqual(fx.path_for('https://a/x'), fx.path_for('https://a/x\n{"page": 2}'))
        self.assertTrue(all((self.tmp / d).is_dir() for d in fx.SUBDIRS))

    def test_fetch_charset(self):
        meta = b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1251"></head>'
        self.assertEqual(fx.charset(meta, 'text/html; charset=UTF-8'), 'utf-8', 'Content-Type before <meta>')
        self.assertEqual(fx.charset(meta), 'cp1251')
        self.assertEqual(fx.charset(b'<meta charset="GBK">'), 'gb18030')
        self.assertEqual(fx.charset(b'<meta charset=Shift_JIS>'), 'cp932')
        self.assertEqual(fx.charset(b'<p>plain</p>'), 'utf-8')
        word = 'Задача'
        page = meta + word.encode('cp1251')
        self.assertIn(word, fx.decode(page))
        p = self.tmp / 'page'
        p.write_bytes('页面'.encode('gb18030'))
        Path(str(p) + '.ct').write_text('text/html; charset=gb2312')
        self.assertEqual(fx.decode(p.read_bytes(), str(p)), '页面', 'the saved Content-Type')
        Path(str(p) + '.ct').write_text('text/html; charset=no-such-codec')
        self.assertEqual(fx.decode('é'.encode(), str(p)), 'é', 'unknown charset: utf-8')

    def test_fetch_offline(self):
        fx.use(self.tmp)
        os.environ['FX_OFFLINE'] = '1'
        url = 'https://judge.example/list'
        p = Path(fx.path_for(url))
        p.parent.mkdir(parents=True)
        p.write_bytes(b'<meta charset="utf-8">cached')
        self.assertEqual(fx.get(url), '<meta charset="utf-8">cached')
        self.assertEqual(fx.get(url, text=False), b'<meta charset="utf-8">cached')
        self.assertIsNone(fx.get('https://judge.example/other'))
        bad = 'https://judge.example/gone'
        Path(fx.path_for(bad) + '.err').write_text('404 22 curl: (22) The requested URL returned error: 404\n')
        self.assertIsNone(fx.get(bad))
        self.assertTrue(fx.err(bad).startswith('404 22'))
        self.assertIsNone(fx.gh('repos/x/y/readme'))
        self.assertFalse((self.tmp / 'cache/log.tsv').exists(), 'nothing fetched')

    def test_fetch_retry(self):
        fx.use(self.tmp)
        bin_ = self.tmp / 'bin'
        bin_.mkdir()
        curl = bin_ / 'curl'  # writes the body to the -o path and prints the -w line, as curl does on a 200
        curl.write_text('#!/bin/sh\nwhile [ "$1" != -o ]; do shift; done\nprintf fresh > "$2"\nprintf \'200\\ttext/plain\'\n')
        curl.chmod(0o755)
        self.addCleanup(os.environ.__setitem__, 'PATH', os.environ['PATH'])
        os.environ['PATH'] = f'{bin_}{os.pathsep}{os.environ["PATH"]}'
        errs = {'503 22 curl: (22) error: 503': True, '000 28 curl: (28) Operation timed out': True,
                '000 6 curl: (6) Could not resolve host': True, '000 56 curl: (56) Recv failure': True,
                '404 22 curl: (22) error: 404': False, '403 22 curl: (22) error: 403': False, '': False}
        urls = {}
        for i, (text, transient) in enumerate(errs.items()):
            url = f'https://h{i}.example/x'  # one host each: no pacing wait between them
            Path(fx.path_for(url)).parent.mkdir(parents=True)
            Path(fx.path_for(url) + '.err').write_text(text + '\n' if text else '')
            urls[url] = transient
        for url in urls:
            self.assertIsNone(fx.get(url, gap=0), f'{url}: a recorded failure is final without FX_RETRY')
        os.environ['FX_RETRY'] = '1'
        for url, transient in urls.items():
            self.assertEqual(fx.get(url, gap=0), 'fresh' if transient else None, f'{url} {fx.err(url)!r}')

    def test_no_absolute_path(self):
        files = sorted((HERE / '_22_catalogs').glob('*.py')) + [DRIVER, Path(__file__)]
        self.assertGreater(len(files), 15)
        for f in files:
            text = f.read_text(encoding='utf-8')
            self.assertNotIn(str(ROOT), text, f.name)
            for n in ast.walk(ast.parse(text)):
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    self.assertNotRegex(n.value, r'^(/(home|root|tmp|usr|opt|mnt|media|var|Users)/|[A-Za-z]:\\)', f.name)

    # ---- command line
    def test_cli_list(self):
        r = self.run_cli('list')
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = [l.split('\t') for l in r.stdout.strip().split('\n')]
        self.assertEqual(len(rows), len(CAT.builders()))
        self.assertIn(['AOJ', '_02_archives.AOJ'], rows)
        self.assertIn(['KACTL', '_10_libs.lib'], rows)
        for args in (('list', 'AOJ'), ('check', 'AOJ')):
            self.assertEqual(self.run_cli(*args).returncode, 2, args)
        r = self.run_cli('build', 'NOSUCHKEY', '--offline', '--data', str(self.tmp))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('unknown keys: NOSUCHKEY', r.stdout + r.stderr)
        self.assertFalse((self.tmp / 'MANIFEST.tsv').exists())

    def test_cli_build_offline(self):
        readme = ('# MyAOJ\r\n| ID | Course Title||\r\n|:---|:---|:---|\r\n|ITP1 |[Introduction to Programming I](#itp1) |入門|\r\n'
                  '|DSL  |[Data Sets and Queries](#dsl) |クエリ|\r\n\r\n| ID | Title||\r\n|ITP1_1_A|Hello World |Hello Worldの出力|\r\n'
                  '|DSL_2_A|Range Minimum Query (RMQ)|RMQ|\r\n')
        fx.use(self.tmp)
        p = Path(fx.path_for('https://api.github.com/repos/yu8ikmnbgt6y/MyAOJ/readme#.content'))
        p.parent.mkdir(parents=True)
        p.write_text(base64.b64encode(readme.encode()).decode() + '\n', encoding='utf-8')
        r = self.run_cli('build', 'AOJ', '--offline', '--data', str(self.tmp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.tmp / 'judges/AOJ.tsv').read_text(encoding='utf-8'),
                         'ITP1_1_A\tHello World\tcourse ITP1 Introduction to Programming I; Hello Worldの出力\t'
                         'https://onlinejudge.u-aizu.ac.jp/problems/ITP1_1_A\n'
                         'DSL_2_A\tRange Minimum Query (RMQ)\tcourse DSL Data Sets and Queries; RMQ\t'
                         'https://onlinejudge.u-aizu.ac.jp/problems/DSL_2_A\n')
        row = (self.tmp / 'manifest/AOJ.tsv').read_text(encoding='utf-8').split('\t')
        self.assertEqual(row[:4], ['AOJ', 'judges/AOJ.tsv', '2', 'partial'])
        man = (self.tmp / 'MANIFEST.tsv').read_text(encoding='utf-8')
        self.assertIn('AOJ\tjudges/AOJ.tsv\t2\tpartial', man)
        self.assertIn('\tunavailable\tnot built', man, 'the contest keys not built')
        self.assertEqual(manifest.check(str(self.tmp)), [])
        r = self.run_cli('build', 'LC', '--offline', '--data', str(self.tmp))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAILED builders: LC', r.stdout)
        self.assertFalse((self.tmp / 'manifest/LC.tsv').exists())
        self.assertEqual((self.tmp / 'manifest/AOJ.tsv').read_text(encoding='utf-8').split('\t')[2], '2', 'kept')

    def test_cli_build_restores(self):
        fx.use(self.tmp)
        fx.write_tsv('AOJ', [('A', 'old', '', 'u')])
        fx.manifest('AOJ', 'judges/AOJ.tsv', 1, 'partial', 'old')
        before = {f: (self.tmp / f).read_text(encoding='utf-8') for f in ('judges/AOJ.tsv', 'manifest/AOJ.tsv')}

        def broken():
            fx.write_tsv('AOJ', [('B', 'new', '', 'u'), ('C', 'new', '', 'u')])
            fx.manifest('AOJ', 'judges/AOJ.tsv', 2, 'ok', 'new')
            fx.save(f'{fx.DATA}/judges/AOJ-side.tsv', 'x\n')
            raise RuntimeError('fetch failed midway')

        def good():
            fx.write_tsv('IOI', [('I', 'ioi', '', 'u')])
        builders = CAT.builders
        CAT.builders = lambda: [('AOJ', '_02_archives', broken), ('IOI', '_02_archives', good)]
        self.addCleanup(setattr, CAT, 'builders', builders)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(CAT.build([]), 1)
        for f, text in before.items():
            self.assertEqual((self.tmp / f).read_text(encoding='utf-8'), text, f'{f} restored')
        self.assertFalse((self.tmp / 'judges/AOJ-side.tsv').exists(), 'a file the failed builder created is removed')
        self.assertEqual((self.tmp / 'judges/IOI.tsv').read_text(encoding='utf-8'), 'I\tioi\t\tu\n', 'the next builder runs')

    def test_derived_and_hand(self):
        fx.use(self.tmp)
        os.environ['FX_OFFLINE'] = '1'
        rows = {'QOJ': [('1', 'A', 'The 3rd Universal Cup, Stage 1', 'u1'), ('2', 'B', 'Petrozavodsk Camp', 'u2'),
                        ('3', 'Universal Cup in the title only', 'ICPC', 'u3')],
                'QOJ-contests': [('10', 'Stage 1: Kyiv', 'Universal Cup Season 3', 'c10'), ('11', 'Camp day', 'Training Camps', 'c11')]}
        for key, rs in rows.items():
            fx.write_tsv(key, rs)
        derived = importlib.import_module('_22_catalogs._17_derived')
        manual = importlib.import_module('_22_catalogs._16_manual')
        derived.UCUP()
        self.assertEqual((self.tmp / 'judges/UCUP.tsv').read_text(encoding='utf-8'),
                         '10\tStage 1: Kyiv\t[QOJ contest] Universal Cup Season 3\tc10\n'
                         '1\tA\t[QOJ problem] The 3rd Universal Cup, Stage 1\tu1\n', 'category and source badge, never the title')
        row = (self.tmp / 'manifest/UCUP.tsv').read_text(encoding='utf-8').rstrip('\n').split('\t')
        self.assertEqual(row[:4], ['UCUP', 'judges/UCUP.tsv', '2', 'partial'])
        self.assertTrue(row[4].endswith('| QOJ contest: 1, QOJ problem: 1'), row[4])
        (self.tmp / 'judges/QOJ.tsv').unlink()
        (self.tmp / 'judges/QOJ-contests.tsv').unlink()
        derived.UCUP()
        self.assertEqual((self.tmp / 'manifest/UCUP.tsv').read_text(encoding='utf-8').split('\t')[2:4], ['0', 'unavailable'],
                         'no source files: unavailable')
        manual.hand('LRJ')
        self.assertEqual((self.tmp / 'manifest/LRJ.tsv').read_text(encoding='utf-8').split('\t')[1:4], ['', '0', 'unavailable'])
        (self.tmp / 'wikis/LRJ.txt').write_text('# Book\nChapter 1\tu\nChapter 2\tu\n', encoding='utf-8')
        manual.hand('LRJ')
        self.assertEqual((self.tmp / 'manifest/LRJ.tsv').read_text(encoding='utf-8').split('\t')[1:4], ['wikis/LRJ.txt', '2', 'ok'])
        self.assertEqual((self.tmp / 'wikis/LRJ.txt').read_text(encoding='utf-8'), '# Book\nChapter 1\tu\nChapter 2\tu\n', 'never rebuilt')

    def test_real_index(self):
        if not (fx.DEFAULT / 'MANIFEST.tsv').exists():
            self.skipTest(f'SKIP: no index at {fx.DEFAULT} (22-catalogs.py build)')
        self.assertEqual(manifest.check(str(fx.DEFAULT)), [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--mode', choices=('quick', 'full', 'stress'), default=os.environ.get('CP_TEST_MODE', 'full'))
    parser.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '42')), help='unused: no randomness')
    MODE = parser.parse_args().mode
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Catalogs)
    print(f'catalog index checks: mode={MODE} tests={suite.countTestCases()}', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f'\033[{32 if ok else 31}m' if tty else '') + ('PASS' if ok else 'FAIL') + ('\033[0m' if tty else ''), flush=True)
    raise SystemExit(not ok)
