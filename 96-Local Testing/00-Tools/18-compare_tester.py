#!/usr/bin/env python3
"""Checks for 06-compare.py (A/B speed comparison of a header against its previous version) and 00-perf.hpp.

quick: the tool's functions on fixtures: row parsing, the include closure, side parsing, the export of a git ref, the
interleaved measurement on fake binaries (shell scripts whose output changes per pass), its progress file and suspend
check, the summary and triage of synthetic logs, the symbol digests and references of hand-written assembly and the choice of rows from them,
the normalized assembly of a sanitized unit, the lines of same with and without the printing allowance, printing() and the
tokens command. full: quick plus end-to-end runs of 06-compare.py on a small rig built with the real compiler (CXX or g++) against
the real tree: base, work and a slowed side, shuffled links, the cxx wrapper and same on 03-barrett. stress: as full. Modes also come from CP_TEST_MODE.
Oracle: the expected rows, minima, geometric means and row lists, computed by hand from the fixtures; in the
end-to-end run the slowed side repeats its kernel eight times, so its row must be listed as losing in every build.
The end-to-end tests are skipped where the kernel refuses perf_event_open (kernel.perf_event_paranoid above 2).

Feature map:
a row line has six `|` fields, anything else fails -> test_parse_rows;
the 01-Core headers a rig includes, transitively, other includes ignored -> test_closure;
--side NAME=DIR[,MACRO...]: macros become -D options; a repeated or reserved name, a bad name and a missing directory
fail -> test_parse_sides;
the base side holds the headers of the git ref, not the working tree's -> test_export;
a row's value is its minimum-cycle pass with that pass's counters; a checksum that differs between sides or between
passes, a non-zero exit and differing row sets fail; a later call continues the minima and checksums over part of the
rows -> test_measure;
the gate's third pass: the rows more than the bound slower than the other side in some build, as row filters within the
argument limit, timed once more -> test_recheck;
per side and build the geometric mean and counts; a row over the loss line in a judged build (every build but layout) is
`losing`, with its ratio in every build; a row a compiler's scalar and layout builds disagree on is `layout`; the
Comparison line (date, rig and header blobs, base, compiler versions, CPU, passes with the rechecked rows, what a run with
--since or --filter timed, rows, losing count); --against another side -> test_summary;
Rows::net subtracts the counters of a shared prefix and never prints a value below the least one -> test_net;
the gate's native build is a judged build, so a row slower only there is `losing` -> test_summary_native;
run builds every side in the three flag sets, writes the log, prints the summary; show prints it again; a slowed side
loses; --only, --filter; --gate adds the native build, takes two passes by default and records its rechecked rows; a
missing compiler fails with the tool's name -> test_e2e, test_e2e_missing_tool;
a build reserves --build-mb, else its recorded peak with a margin (at least HEAVY_MB), else BUILD_MB, and names the key it records under -> test_build_mb;
the passes alone hold the memory gate's exclusive reservation (need 0, `<rig> counters`), the builds none -> test_exclusive_passes;
a symbol's digest ignores label numbers, alignment, section and unwind directives, the line marker of an inline assembly statement and the line an assertion passes, and
changes with an instruction, a jump target, a referenced constant's content, an object's data or a common block's size;
a symbol present on one side only differs -> test_symbols;
changed lists the symbols whose code differs from the headers of --since (a directory or a git ref) in the scalar, ISA
and native builds, with readable names, and none against the same headers -> test_e2e_changed;
<log>.part: each row and each finished binary run as it happens; under the same conditions a finished binary run is taken
from the file, an unfinished one made again with its recorded rows kept, a line cut off ignored; other conditions keep
the file as .old; an unreadable file starts anew; a finished run removes it -> test_progress, test_e2e;
a row whose line arrives after a suspend is left out and named for another turn; a binary past its limit fails -> test_suspend;
the symbols a symbol names (call, jump, address, data, a locked instruction; no register, no local label, not itself); the
rows a difference reaches: below a row's function, above it, a .cold part as its function, through an object both reach
(typed @object or @tls_object, or a .comm block; a function both call is no relation), and every row for a symbol
related to none; the function at each row's --where offset from the symbol table -> test_affected;
triage: families of operation and class of type with their spans, the layout build left out, --top, the rows new, gone
and grown against --previous, the Mixed Rows means under --headline, the command line -> test_triage;
run --gate --since times the rows that run differing code and no other, says so in its Comparison line, writes no log
and only a Comparison line of 0 rows when nothing differs, and is refused with --filter, with --only without work and without --gate -> test_e2e_since;
a gate builds scalar, ISA and native, no layout build -> test_e2e.
the gate's third pass runs whole every binary of a build with a row over the bound, and the log keeps every cycle count a row
read, one a pass -> test_measure, test_recheck, test_e2e;
--shuffle K: each judged build linked again per seed by ld.lld with -ffunction-sections and --shuffle-sections, never judged,
read as placement like the layout build; SKIP without ld.lld -> test_builds_of, test_summary_shuffle, test_e2e_shuffle;
same: the sanitizers' records, frame descriptions, line markers and numbered labels normalized, a closure number's length too, an instruction or a name not
-> test_normalized; per-build lines IDENTICAL (a compile failing alike on both sides named) or DIFFER (functions, a build on one
side only, a compile failing on one) ->
test_same_lines; the cxx wrapper (assembly digests per compile, build directory masked, -g and link options dropped, stub
object and program, a failing compile recorded with its code, queries passed through) -> test_cxx; end to end on 03-barrett:
moved lines identical in every build of the tester (sanitized included) and of a rig, a changed constant differs, a script
that stops early makes it incomplete, an unknown header fails -> test_e2e_same; printing(): a stream operator<< or debugView
and what only printing calls, never a shift operator, a helper another caller reaches or an uncalled function, and
same_lines with the allowance printing PRINTING for a build whose differences are all printing -> test_same_printing;
tokens: identical across comments, layout and split literals, DIFFER at the first changed token with its lines, and
cpp_tokens on raw strings, prefixes, digit separators, three-character operators and line numbers -> test_tokens.
"""
import argparse
import contextlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()
import _00_tool_tests  # noqa: E402
TOOL = Path(__file__).resolve().parents[1] / '06-compare.py'
ROOT = TOOL.parents[1]
spec = importlib.util.spec_from_file_location('compare', TOOL)
CMP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CMP)
sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
import plan as PLAN  # noqa: E402  the Machine code line the records accept
MODE = 'full'

RIG = r'''#include "01-template.hpp"
#include "00-perf.hpp"
#ifdef SLOW
const int REPEAT = 8;
#else
const int REPEAT = 1;
#endif
int main(int argc, char **argv) {
    Rows rows(argc, argv); std::vector<ulng> a(4096); ulng s = 0;
    auto gen = [&] { for (ulng &x : a) { x = rows.rng(); } };
    rows.run("T", "xor", 4096, gen, [&] { for (int r = 0; r < REPEAT; ++r) { s = 0; for (ulng x : a) { s ^= x * 0x9e3779b97f4a7c15ULL >> 7; } __asm__("" : "+r"(s)); } }, [&] { return s; });
    rows.run("T", "sum", 4096, gen, [&] { s = 0; for (ulng x : a) { s += x >> 3; } }, [&] { return s; });
    rows.run("U", "sum", 4096, gen, [&] { s = 0; for (ulng x : a) { s += x >> 5; } }, [&] { return s; });
}
'''

NET_RIG = r'''#include "01-template.hpp"
#include "00-perf.hpp"
int main(int argc, char **argv) {
    Rows rows(argc, argv); std::vector<ulng> a(4096); ulng s = 0, t = 0;
    auto gen = [&] { for (ulng &x : a) { x = rows.rng(); } };
    auto first = [&] { t = 0; for (ulng x : a) { t ^= x * 0x9e3779b97f4a7c15ULL >> 7; } __asm__("" : "+r"(t)); };
    auto sum = [&] { s = 0; for (ulng x : a) { s += x * 0x100000001b3ULL >> 3; } __asm__("" : "+r"(s)); };
    rows.run("T", "sum", 4096, gen, sum, [&] { return s; });
    rows.run("T", "both", 4096, gen, [&] { first(); sum(); }, [&] { return s; });
    rows.net("T", "sum-net", 4096, gen, [&] { first(); sum(); }, first, [&] { return s; });
    rows.net("T", "nothing", 4096, gen, first, [&] { first(); sum(); }, [&] { return t; });
}
'''


class Compare(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='cp-compare-test-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_parse_rows(self):
        rows = CMP.parse_rows('A|x|10.5|20|0.25|77\nA|y|1|2|0|9\n', 'here')
        self.assertEqual(rows, {'A|x': (10.5, 20.0, 0.25, '77'), 'A|y': (1.0, 2.0, 0.0, '9')})
        self.assertEqual(CMP.parse_rows('', 'here'), {})
        with self.assertRaisesRegex(CMP.Failure, 'here: not a row'):
            CMP.parse_rows('A|x|10.5|20|0.25|77\nwarning: something\n', 'here')

    def test_closure(self):
        core = self.tmp / '01-Core'
        core.mkdir()
        (core / '01-t.hpp').write_text('#pragma once\n')
        (core / '03-b.hpp').write_text('#include "01-t.hpp"\n#include <vector>\n')
        (core / '05-a.hpp').write_text('  #  include "03-b.hpp"\n#include "../elsewhere/09-z.hpp"\n// #include "07-no.hpp" in a comment line is not at the line start\n')
        (core / '07-no.hpp').write_text('')
        (core / '09-unused.hpp').write_text('')
        rig = self.tmp / 'rig.cpp'
        rig.write_text('#include "05-a.hpp"\n#include "00-perf.hpp"\n#include "../01-Core/03-b.hpp"\n')
        self.assertEqual(CMP.closure(rig, core), ['01-t.hpp', '03-b.hpp', '05-a.hpp'])

    def test_parse_sides(self):
        d = self.tmp / 'proto'
        d.mkdir()
        sides = CMP.parse_sides([f'p={d},A,B=2', f'q={d}'], self.tmp / 'base', self.tmp)
        self.assertEqual(sides, [('base', self.tmp / 'base', []), ('work', self.tmp / '01-Core', []), ('p', d.resolve(), ['-DA', '-DB=2']), ('q', d.resolve(), [])])
        for bad in (f'work={d}', f'p={d}', f'a b={d}', f'x={self.tmp}/missing', 'x'):
            with self.assertRaises(CMP.Failure, msg=bad):
                CMP.parse_sides([f'p={d}', bad] if bad.startswith('p=') else [bad], self.tmp / 'base', self.tmp)

    def test_export(self):
        git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', *a], cwd=self.tmp, check=True, capture_output=True)
        git('init', '-q')
        (self.tmp / '01-Core/Docs').mkdir(parents=True)
        (self.tmp / '01-Core/05-a.hpp').write_text('old\n')
        (self.tmp / '01-Core/00-index.md').write_text('index\n')
        (self.tmp / '01-Core/Docs/05-a.hpp').write_text('nested\n')
        git('add', '-A')
        git('commit', '-q', '-m', 'one')
        (self.tmp / '01-Core/05-a.hpp').write_text('new\n')
        (self.tmp / '01-Core/06-b.hpp').write_text('untracked\n')
        commit = CMP.export('HEAD', self.tmp / 'out', self.tmp)
        self.assertEqual(commit, CMP.git('rev-parse', 'HEAD', root=self.tmp).strip())
        self.assertEqual({p.name: p.read_text() for p in (self.tmp / 'out').iterdir()}, {'05-a.hpp': 'old\n'})
        with self.assertRaisesRegex(CMP.Failure, 'git '):
            CMP.export('no-such-ref', self.tmp / 'out2', self.tmp)

    def fake(self, name, passes, code=0):
        """A binary whose k-th run prints passes[k] (one row list per run) and exits with `code`."""
        path = self.tmp / name
        for k, text in enumerate(passes):
            (self.tmp / f'{name}.{k}').write_text(text)
        path.write_text(f'#!/bin/sh\nn=$(cat {shlex.quote(str(path))}.n 2>/dev/null || echo 0)\necho $((n + 1)) > {shlex.quote(str(path))}.n\n'
                        f'printf "%s\\n" "$1" >> {shlex.quote(str(path))}.args\n'
                        f'cat {shlex.quote(str(path))}.$n\nexit {code}\n')
        path.chmod(0o755)
        return path

    def test_measure(self):
        a = self.fake('a', ['T|x|10|100|1|5\nT|y|7|70|0|6\n', 'T|x|9|90|2|5\nT|y|8|80|0.5|6\n'])
        b = self.fake('b', ['T|x|20|100|1|5\nT|y|3|70|0|6\n', 'T|x|21|90|2|5\nT|y|2|80|0.5|6\n'])
        trace = {}
        best = CMP.measure({('base', 'g scalar'): a, ('work', 'g scalar'): b}, 2, 0, '', 10, trace=trace)
        self.assertEqual(trace, {('base', 'g scalar'): {'T|x': [10.0, 9.0], 'T|y': [7.0, 8.0]}, ('work', 'g scalar'): {'T|x': [20.0, 21.0], 'T|y': [3.0, 2.0]}},
                         'every cycle count a row read, one a pass')
        self.assertEqual(best, {('base', 'g scalar'): {'T|x': [9.0, 90.0, 2.0], 'T|y': [7.0, 70.0, 0.0]},
                                ('work', 'g scalar'): {'T|x': [20.0, 100.0, 1.0], 'T|y': [2.0, 80.0, 0.5]}})
        cases = {'between sides': (['T|x|10|100|1|5\n'], ['T|x|10|100|1|4\n'], 'checksum of T\\|x differs'),
                 'between passes': (['T|x|10|100|1|5\n', 'T|x|10|100|1|8\n'], ['T|x|10|100|1|5\n', 'T|x|10|100|1|5\n'], 'checksum of T\\|x differs'),
                 'row sets': (['T|x|10|100|1|5\n'], ['T|y|10|100|1|5\n'], 'different row sets'),
                 'no rows': ([''], [''], 'different row sets, or none')}
        for k, (name, (x, y, message)) in enumerate(cases.items()):
            with self.assertRaisesRegex(CMP.Failure, message, msg=name):
                CMP.measure({('base', 'g scalar'): self.fake(f'x{k}', x), ('work', 'g scalar'): self.fake(f'y{k}', y)}, len(x), 0, '', 10)
        with self.assertRaisesRegex(CMP.Failure, 'work g scalar pass 1: exit 3'):
            CMP.measure({('base', 'g scalar'): self.fake('ok', ['T|x|1|1|0|5\n']), ('work', 'g scalar'): self.fake('bad', ['T|x|1|1|0|5\n'], 3)}, 1, 0, '', 10)
        # the two builds of one side keep separate checksums: a build may legitimately differ only if the rig says so, never silently
        with self.assertRaisesRegex(CMP.Failure, 'checksum'):
            CMP.measure({('base', 'g scalar'): self.fake('p', ['T|x|1|1|0|5\n']), ('work', 'g scalar'): self.fake('q', ['T|x|1|1|0|6\n']),
                         ('base', 'g isa'): self.fake('r', ['T|x|1|1|0|5\n']), ('work', 'g isa'): self.fake('s', ['T|x|1|1|0|5\n'])}, 1, 0, '', 10)

    def test_recheck(self):
        a = self.fake('a', ['T|x|10|100|1|5\nT|y|10|70|0|6\nU|x y|10|70|0|7\n', 'T|x|10|100|1|5\nU|x y|9|60|0|7\n'])
        b = self.fake('b', ['T|x|12|100|1|5\nT|y|10.1|70|0|6\nU|x y|10.3|70|0|7\n', 'T|x|10.1|90|2|5\nU|x y|10.4|70|0|7\n'])
        binaries, sums = {('base', 'g scalar'): a, ('work', 'g scalar'): b}, {}
        best = CMP.measure(binaries, 1, 0, '', 10, None, sums)
        self.assertEqual(CMP.slower(best, 'base', 0.02), (['g scalar'], 2), 'T|y is 1% slower: below the bound; the build is named')
        self.assertEqual(CMP.slower(best, 'work', 0.02), ([], 0), 'the other way no row is slower')
        filters = CMP.filters_of({'T|x', 'U|x y'})
        self.assertEqual(filters, ['T x,U x y'])
        with unittest.mock.patch.object(CMP, 'RECHECK', 4):
            self.assertEqual(CMP.filters_of({'T|x', 'U|x y'}), ['T x', 'U x y'], 'a filter past the limit starts another')
        two = {('base', 'g scalar'): {'T|x': [10, 0, 0]}, ('work', 'g scalar'): {'T|x': [10, 0, 0]}, ('base', 'g isa'): {'T|x': [10, 0, 0]},
               ('work', 'g isa'): {'T|x': [11, 0, 0]}, ('slow', 'g isa'): {'T|x': [12, 0, 0]}, ('slow', 'g scalar'): {'T|x': [10, 0, 0]}}
        self.assertEqual(CMP.slower(two, 'base', 0.02), (['g isa'], 1), 'only the build with a slower row: its binaries run again whole')
        self.assertIs(CMP.measure(binaries, 1, 0, filters[0], 10, best, sums), best)
        self.assertEqual(best, {('base', 'g scalar'): {'T|x': [10.0, 100.0, 1.0], 'T|y': [10.0, 70.0, 0.0], 'U|x y': [9.0, 60.0, 0.0]},
                                ('work', 'g scalar'): {'T|x': [10.1, 90.0, 2.0], 'T|y': [10.1, 70.0, 0.0], 'U|x y': [10.3, 70.0, 0.0]}})
        self.assertEqual((self.tmp / 'a.args').read_text(), '\nT x,U x y\n', 'the filter reaches the binary as its argument')
        c = self.fake('c', ['T|x|10|100|1|5\n', 'T|x|10|100|1|8\n'])
        sums = {}
        best = CMP.measure({('base', 'g scalar'): c}, 1, 0, '', 10, None, sums)
        with self.assertRaisesRegex(CMP.Failure, 'checksum of T\\|x differs'):
            CMP.measure({('base', 'g scalar'): c}, 1, 0, 'T x', 10, best, sums)
        d, e = self.fake('d', ['T|x|10|100|1|5\nT|y|1|1|0|6\n', 'T|x|10|100|1|5\n']), self.fake('e', ['T|x|10|100|1|5\nT|y|1|1|0|6\n', 'T|y|1|1|0|6\n'])
        binaries, sums = {('base', 'g scalar'): d, ('work', 'g scalar'): e}, {}
        best = CMP.measure(binaries, 1, 0, '', 10, None, sums)
        with self.assertRaisesRegex(CMP.Failure, 'different row sets'):
            CMP.measure(binaries, 1, 0, 'T x', 10, best, sums)

    def log(self):
        row = lambda *c: [[x, 100.0, 0.0] for x in c]
        builds = ['g++-15 scalar', 'g++-15 isa', 'g++-15 layout', 'g++-14 scalar']
        names = ['T|a', 'T|b', 'T|c', 'T|d', 'T|e', 'T|f']
        base = {n: row(10, 10, 10, 10) for n in names}
        # a: slower everywhere; b: slower in the ISA build only; c: faster; d: slower only on g++-14; e: slower in the scalar build but not
        # in the layout build (placement?); f: slower only in the layout build, which is no judged build
        work = {'T|a': row(11, 12, 10.4, 10.5), 'T|b': row(10, 10.5, 10.2, 10), 'T|c': row(5, 5, 5, 10), 'T|d': row(10, 10, 10.2, 12),
                'T|e': row(11, 10, 10, 10), 'T|f': row(10, 10, 11, 10)}
        other = {n: row(10, 10, 10, 10) for n in names}
        split = lambda side: {b: {n: side[n][k] for n in names} for k, b in enumerate(builds)}
        return {'conditions': {'date': '2026-11-17', 'rig': '96-Local Testing/01-Core/05-x_compare.cpp', 'rig_blob': 'a' * 40, 'base': 'b' * 40,
                               'headers': {'01-template.hpp': 'c' * 40, '05-x.hpp': 'd' * 40}, 'compilers': {'g++-15': '15.3.0', 'g++-14': '14.4.1'},
                               'cpu': 'Test CPU', 'passes': 3, 'filter': '', 'core': 5, 'sides': {}},
                'rows': {'base': split(base), 'work': split(work), 'other': split(other)}}

    def test_summary(self):
        lines = CMP.summary(self.log(), 'base', 0.03, 40)
        gm = lambda *x: f'{math.exp(sum(map(math.log, x)) / len(x)):.3f}'
        self.assertEqual(lines[0], 'work against base')
        self.assertEqual(lines[1], f'  g++-15 scalar: 6 rows, geometric mean {gm(1.1, 1.0, 0.5, 1.0, 1.1, 1.0)}, 2 over 3% slower, 1 over 3% faster')
        self.assertEqual(lines[2], f'  g++-15 isa: 6 rows, geometric mean {gm(1.2, 1.05, 0.5, 1.0, 1.0, 1.0)}, 2 over 3% slower, 1 over 3% faster')
        self.assertEqual(lines[4], f'  g++-14 scalar: 6 rows, geometric mean {gm(1.05, 1.0, 1.0, 1.2, 1.0, 1.0)}, 2 over 3% slower, 0 over 3% faster')
        losing = '  losing (4): T|d 1.00/1.00/1.02/1.20, T|a 1.10/1.20/1.04/1.05, T|e 1.10/1.00/1.00/1.00, T|b 1.00/1.05/1.02/1.00'
        self.assertEqual(lines[5], losing, 'over the line in one judged build; T|f, slower in the layout build alone, is not losing')
        self.assertEqual(lines[6], '  layout (2): T|f 1.00/1.10, T|e 1.10/1.00', 'the scalar and layout builds of g++-15 disagree')
        self.assertEqual(lines[7], 'other against base')
        self.assertTrue(all('geometric mean 1.000, 0 over 3% slower, 0 over 3% faster' in x for x in lines[8:12]), lines[8:12])
        self.assertEqual(lines[12], 'Comparison: 2026-11-17, rig 96-Local Testing/01-Core/05-x_compare.cpp aaaaaaaaaaaa, base bbbbbbbbbbbb, headers '
                                    '01-template.hpp cccccccccccc 05-x.hpp dddddddddddd, g++-15 15.3.0, g++-14 14.4.1, CPU Test CPU, 3 passes, 6 rows, 4 losing over 3%.')
        self.assertEqual(len(lines), 13)
        for more, only in (({'filter': 'T|a'}, 'only the rows matching T|a, '), ({'since': 'b26/X'}, 'only the rows changed since b26/X, '), ({'since': 'b26/X', 'recheck': 2}, 'only the rows changed since b26/X, ')):
            log = self.log()
            log['conditions'] |= more
            self.assertEqual(CMP.summary(log, 'base', 0.03, 40)[12], lines[12].replace(' passes, ', ' passes' + (' and one more over 2 rows' if 'recheck' in more else '') + ', ' + only),
                             'a run that did not time every row says so: its line is not the gate of the verified header')
        top = CMP.summary(self.log(), 'base', 0.03, 1)
        self.assertEqual(top[5:7], ['  losing (4): T|d 1.00/1.00/1.02/1.20 ...', '  layout (2): T|f 1.00/1.10 ...'])
        flipped = CMP.summary(self.log(), 'work', 0.03, 40)
        self.assertEqual(flipped[0], 'base against work')
        self.assertEqual(flipped[5], '  losing (1): T|c 2.00/2.00/2.00/1.00')
        self.assertEqual(CMP.summary(self.log(), 'base', 0.25, 40)[5], 'other against base', 'no row is 25% slower in a build')
        log = self.log()
        log['conditions'].update(passes=2, recheck=7)
        self.assertIn(', CPU Test CPU, 2 passes and one more over 7 rows, 6 rows, 4 losing over 3%.', CMP.summary(log, 'base', 0.03, 40)[12])

    def test_summary_shuffle(self):
        """A shuffled link shows placement like the layout build: never judged, listed under layout when it disagrees with its build."""
        log = self.log()
        for name, side in log['rows'].items():
            log['rows'][name] = {'g++-15 scalar shuffle1' if b == 'g++-15 layout' else b: rows for b, rows in side.items()}
        lines = CMP.summary(log, 'base', 0.03, 40)
        self.assertEqual(lines[3].split(':')[0], '  g++-15 scalar shuffle1')
        self.assertEqual(lines[5], '  losing (4): T|d 1.00/1.00/1.02/1.20, T|a 1.10/1.20/1.04/1.05, T|e 1.10/1.00/1.00/1.00, T|b 1.00/1.05/1.02/1.00',
                         'T|f, slower in the shuffled link alone, is not losing')
        self.assertEqual(lines[6], '  layout (2): T|f 1.00/1.10, T|e 1.10/1.00', 'the scalar build and its shuffled link disagree')
        self.assertEqual([CMP.judged(b) for b in ('g scalar', 'g isa shuffle3', 'g layout', 'g native')], [True, False, False, True])

    def test_build_mb(self):
        """A rig's build reserves its own recorded peak, not the modint rig's (follow-up on SUP48, 2026-12-24)."""
        rig, stats = ROOT / '96-Local Testing/01-Core/08-modintmini_compare.cpp', self.tmp / 'stats.json'
        builder, a = argparse.Namespace(keys={}), argparse.Namespace(build_mb=None)
        key = 'build 96-Local Testing/01-Core/08-modintmini_compare.cpp g++-15 isa'
        stats.write_text(json.dumps({key: [2000, 9.0], key.replace('isa', 'scalar'): [400, 3.0], 'assembly /x/r.cpp g++ isa': [9000, 1.0]}))
        size = lambda build, rig=rig, cxx='g++-15', kind='build': CMP.build_mb(a, builder, f'label {build}', rig, cxx, build, kind)
        with unittest.mock.patch.object(CMP._00_memory_gate, 'STATS', stats):
            self.assertEqual((size('isa'), size('isa shuffle2'), size('scalar'), size('native')), (2264, 2264, CMP.HEAVY_MB, CMP.BUILD_MB),
                             'recorded, a shuffled link of it, too small to leave the cap, not recorded')
            self.assertEqual(size('isa', Path('/x/r.cpp'), 'g++', 'assembly'), 9964, 'a peak above BUILD_MB counts whole')
            self.assertEqual((builder.keys['label isa shuffle2'], builder.keys['label isa']), (key, 'assembly /x/r.cpp g++ isa'))
            a.build_mb = 1500
            self.assertEqual(size('isa'), 1500, 'given')

    def test_builds_of(self):
        self.assertEqual(CMP.builds_of(False), CMP.FLAGS)
        self.assertEqual(list(CMP.builds_of(True)), ['scalar', 'isa', 'native'])
        shuffled = CMP.builds_of(True, [1, 2])
        self.assertEqual(list(shuffled), ['scalar', 'isa', 'native', 'scalar shuffle1', 'scalar shuffle2', 'isa shuffle1', 'isa shuffle2', 'native shuffle1', 'native shuffle2'])
        self.assertEqual(shuffled['isa shuffle2'], [*CMP.FLAGS['isa'], '-ffunction-sections', '-fuse-ld=lld', '-Wl,--shuffle-sections=*=2'])
        self.assertEqual([b for b in CMP.builds_of(False, [7]) if 'shuffle' in b], ['scalar shuffle7', 'isa shuffle7'], 'the layout build is not shuffled')

    SANITIZED = ('''\t.text\nf:\n\tleaq\t.Lubsan_data3(%rip), %rdi\n\tleaq\t.LASAN0(%rip), %rsi\n\tleaq\t.LC2(%rip), %rdx\n\tret
#APP
# 41 "x.hpp" 1
\tnop
# 0 "" 2
#NO_APP
\t.section\t.rodata
.LC2:
\t.ascii\t"3 32 4 5 v:41 "
\t.string\t"64 4 6 w:43"
\t.data
.Lubsan_data3:
\t.quad\t.LC5
\t.long\t41
\t.long\t9
.LC5:
\t.string\t"x.hpp"
.LASAN0:
\t.quad\tg1
\t.quad\t.LASANLOC1
\t.quad\tg2
\t.quad\t.LASANLOC2
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
\t.quad\t0
.LASANLOC1:
\t.quad\t.LC5
\t.long\t12
\t.long\t3
.LASANLOC2:
\t.quad\t.LC5
\t.long\t14
\t.long\t3
''')

    def test_normalized(self):
        """Moving declarations changes no digest of a sanitized unit; an instruction or a name in a record does."""
        def digests(text, sanitized=True):
            path = self.tmp / 'n.s'
            path.write_text(CMP.normalized(text, sanitized))
            return CMP.symbols(path)
        a = digests(self.SANITIZED)
        moved = (self.SANITIZED.replace('v:41 ', 'v:52 ').replace('w:43', 'w:105').replace('"3 32 4 5', '"3 32 4 5').replace('\t.long\t41', '\t.long\t52')
                 .replace('\t.long\t12', '\t.long\t23').replace('# 41 "x.hpp"', '# 52 "x.hpp"').replace('.LC5', '.LC9').replace('.LC2', '.LC7')
                 .replace('.Lubsan_data3', '.Lubsan_data8'))
        self.assertEqual(digests(moved), a, 'line words of the records, frame descriptions, line markers and label numbers')
        swapped = self.SANITIZED.replace('g1\n\t.quad\t.LASANLOC1\n\t.quad\tg2\n\t.quad\t.LASANLOC2', 'g2\n\t.quad\t.LASANLOC2\n\t.quad\tg1\n\t.quad\t.LASANLOC1')
        self.assertEqual(len(a), len(digests(swapped)))
        self.assertEqual(digests(self.SANITIZED.replace('\tnop', '\tpause'))['f'] != a['f'], True, 'an instruction')
        self.assertNotEqual(digests(self.SANITIZED.replace('v:41', 'u:41'))['f'], a['f'], 'a variable\'s name in a frame description')
        self.assertNotEqual(digests(self.SANITIZED.replace('"x.hpp"', '"y.hpp"'))['f'], a['f'], 'a file name in a record')
        plain = self.SANITIZED.replace('v:41 ', 'v:52 ')
        self.assertNotEqual(digests(plain, False)['f'], a['f'], 'frame descriptions are read so only in a sanitized build')
        named = ('\t.text\nf:\n\tleaq\t.LASAN0(%rip), %rsi\n\tret\n\t.data\n.Lubsan_type4:\n\t.value\t-1\n\t.value\t0\n\t.string\t"\'struct ._anon_999\'"\n\t.zero\t38\n'
                 '.LC6:\n\t.string\t"x"\n\t.zero\t62\n.LASAN0:\n\t.quad\t.Lubsan_type4\n\t.quad\t26\n\t.quad\t64\n\t.quad\t.LC6\n' + '\t.quad\t0\n' * 4
                 + '\t.quad\t.LC6\n\t.quad\t2\n\t.quad\t64\n\t.quad\t.LC6\n' + '\t.quad\t0\n' * 4 + '\t.text\n')
        b = digests(named)
        longer = named.replace('._anon_999', '._anon_1000').replace('\t.zero\t38', '\t.zero\t37').replace('\t.quad\t26', '\t.quad\t27')
        self.assertEqual(digests(longer), b, 'a closure number one digit longer: the padding of its type\'s name and the sizes of its record in ASan\'s table')
        self.assertNotEqual(digests(named.replace('\t.quad\t2\n', '\t.quad\t3\n')), b, 'the size of a record that names no closure type')
        self.assertNotEqual(digests(named.replace('struct ._anon_999', 'union ._anon_999')), b, 'a type\'s name beside the number')
        half, three = '\t.align 4\n.LC{}:\n\t.long\t1056964608\n', '\t.align 4\n.LC{}:\n\t.long\t1077936128\n'
        pool = '\t.text\nf:\n\tflds\t.LC{}(%rip)\n\tret\n\t.section\t.rodata.cst4\n'
        c = digests(pool.format(1) + half.format(1) + three.format(2) + '\t.text\n')
        self.assertEqual(digests(pool.format(2) + three.format(1) + half.format(2) + '\t.text\n'), c, 'two constants of one section in the other order')
        self.assertNotEqual(digests(pool.format(2) + half.format(1) + three.format(2) + '\t.text\n'), c, 'the other constant')
        table = '\t.align {}\n\t.type\ttab, @object\n\t.size\ttab, 4\ntab:\n\t.long\t7\n'
        d = digests(pool.format(1) + half.format(1) + three.format(2) + table.format(32))
        self.assertEqual(digests(pool.format(2) + three.format(1) + half.format(2) + table.format(32)), d, 'the last constant before a named table')
        self.assertNotEqual(digests(pool.format(1) + half.format(1) + three.format(2) + table.format(8)), d, 'the alignment of a named table')
        self.assertNotEqual(digests(pool.format(1) + half.format(1).replace('align 4', 'align 16') + three.format(2) + table.format(32)), d,
                            'the alignment of a numbered constant')
        frame = '\t.text\nf:\n\tmovq\t$.LC1, 8(%rax)\n\tret\n\t.section\t.rodata\n{}.LC1:\n\t.string\t"2 48 4 4 i:{} 64 8 8 near:{}"\n\t.text\n'
        self.assertEqual(digests(frame.format('\t.align 8\n', 146, 149)), digests(frame.format('', 46, 49)), 'a frame description of 32 bytes, which GCC aligns')

    def test_same_lines(self):
        f = {'f': '1', 'g': '2'}
        base = {'k1': [(0, f, 'x.cpp -O2')], 'k2': [(0, f, 'y.cpp -O1')], 'k3': [(0, f, 'z.cpp')], 'k4': [(1, {}, 'bad.cpp')], 'k5': [(0, f, 'twice.cpp')] * 2,
                'k6': [(0, f, 'one.cpp')]}
        work = {'k1': [(0, f, 'x.cpp -O2')], 'k2': [(0, {'f': '1', 'g': '3', '_Z1hv': '4'}, 'y.cpp -O1')], 'k3': [(1, {}, 'z.cpp')], 'k4': [(1, {}, 'bad.cpp')],
                'k5': [(0, f, 'twice.cpp')] * 2, 'k7': [(0, f, 'new.cpp')]}
        lines, builds, bad, functions, shown = CMP.same_lines(base, work, 40)
        self.assertEqual((builds, bad, functions, shown), (7, 4, 4, 0))
        self.assertEqual(lines, ['IDENTICAL bad.cpp: the compile fails on both sides (exit 1)', 'DIFFER new.cpp: built 0 times on base (exit -), 1 on work (exit 0)',
                                 'DIFFER one.cpp: built 1 times on base (exit 0), 0 on work (exit -)', 'IDENTICAL twice.cpp: 2 functions, 2 builds',
                                 'IDENTICAL x.cpp -O2: 2 functions', 'DIFFER y.cpp -O1: 2 of 3 functions', '    h() [work only]', '    g',
                                 'DIFFER z.cpp: built 1 times on base (exit 0), 1 on work (exit 1)'])
        self.assertEqual(CMP.same_lines(base, work, 1)[0][6:8], ['    h() [work only]', '    ... 1 more'])

    def test_blocks_moved(self):
        """blocks_moved, the first step of same --moved: nothing for moved blocks or a file neither side has, a finding for
        changed code or a file one side lacks."""
        git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=self.tmp, capture_output=True, check=True)
        h = self.tmp / '02-Data Structures/001-a.hpp'
        h.parent.mkdir()
        h.write_text('#pragma once\n\nint f() { return 1; }\nint g() { return 2; }\n')
        git('init', '-q')
        git('add', '-A')
        git('commit', '-q', '-m', 'base')
        with unittest.mock.patch.object(CMP, 'ROOT', self.tmp):
            for text, found in (('#pragma once\n\n// --- G ---\n\nint g() { return 2; }\n\nint f() { return 1; }\n', 0),
                                ('#pragma once\n\nint g() { return 3; }\n\nint f() { return 1; }\n', 1)):
                h.write_text(text)
                self.assertEqual(bool(CMP.blocks_moved('HEAD', h)), bool(found), text)
            self.assertEqual(CMP.blocks_moved('HEAD', h.with_name('001-a_lite.hpp')), [], 'on neither side')
            h.rename(h.with_name('002-b.hpp'))
            self.assertEqual(CMP.blocks_moved('HEAD', h), ['on one side only'])
            self.assertEqual(CMP.blocks_moved('HEAD', h.with_name('002-b.hpp')), ['on one side only'])

    def test_same_printing(self):
        """printing(): a stream operator<< or debugView and what only printing calls, never a shift operator, a function
        another caller reaches, or one nothing calls; same_lines(allow) passes a build whose differing functions are all
        printing code as PRINTING."""
        out = '_ZlsRSoRK1W'  # operator<<(std::ostream&, W const&)
        view = '_Z9debugViewI1OEvRK1WRT_'  # void debugView<O>(W const&, O&)
        shift = '_ZNK1WlsEi'  # W::operator<<(int) const
        helper, shared, lone = '_ZNK1W5shownEv', '_ZNK1W3getEv', '_ZNK1W4loneEv'
        refs = {out: [helper], view: [helper, shared], 'main': [shared, shift]}
        self.assertEqual(CMP.printing([out, view, shift, helper, shared, lone], [refs, {}]), {out, view, helper})
        self.assertEqual(CMP.printing([helper], [{out: [helper], 'main': [helper]}, {}]), set(), 'a helper main calls too')
        f = {'main': '1', out: '2', helper: '3', shared: '4'}
        base = {'k': [(0, f, 'x.cpp -O2', refs)], 'j': [(0, f, 'y.cpp', refs)]}
        work = {'k': [(0, dict(f, **{out: '5', helper: '6'}), 'x.cpp -O2', refs)], 'j': [(0, dict(f, **{shared: '7'}), 'y.cpp', refs)]}
        lines, builds, bad, functions, shown = CMP.same_lines(base, work, 40, True)
        self.assertEqual((lines[0], builds, bad, functions, shown), ('PRINTING x.cpp -O2: 2 of 4 functions differ, all printing code', 2, 1, 2, 2))
        self.assertEqual(lines[1:], ['DIFFER y.cpp: 1 of 4 functions', '    W::get() const'])
        self.assertEqual(CMP.same_lines(base, work, 40)[2], 2, 'without allow a printing difference differs')
        twice = {'k': [(0, f, 'x.cpp -O2', refs)] * 2}
        again = {'k': [(0, dict(f, **{out: '5'}), 'x.cpp -O2', refs), (0, dict(f, **{out: '5', shared: '7'}), 'x.cpp -O2', refs)]}
        self.assertEqual(CMP.same_lines(twice, again, 40, True)[2], 1, 'a key built twice whose second build differs elsewhere differs')
        again['k'][1] = again['k'][0]
        self.assertEqual(CMP.same_lines(twice, again, 40, True)[2:], (0, 3, 1), 'a key built twice alike on each side is judged by its first')

    def test_tokens(self):
        """tokens: IDENTICAL across comments, layout and split string literals, DIFFER at the first changed token with its
        lines, against a file or a git ref."""
        a, b, c = self.tmp / 'a.hpp', self.tmp / 'b.hpp', self.tmp / 'c.hpp'
        a.write_text('int f(int x) { return x + 1; } // one\nconst char *s = "ab";\n')
        b.write_text('/* two */\nint f(int x) {\n    return x\n           + 1;}\nconst char *s = "a"\n                "b";\n')
        c.write_text('int f(int x) { return x + 2; }\nconst char *s = "ab";\n')
        r = subprocess.run([sys.executable, str(TOOL), 'tokens', str(b), str(a)], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, f'tokens: IDENTICAL {b} against {a}, 20 tokens\n'))
        r = subprocess.run([sys.executable, str(TOOL), 'tokens', str(c), str(a)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stdout.startswith(f'tokens: DIFFER {c} against {a} at token 10, base line 1 / new line 1: '), r.stdout)
        toks = CMP.cpp_tokens('R"x(a // b)x" u8"c" \'d\' 1\'000 a->*b <=> c ... x <<= 1; // e\n#define Y 1\n')
        self.assertEqual([t for t, *_ in toks], ['R"x(a // b)x"', 'u8"c"', "'d'", "1'000", 'a', '->*', 'b', '<=>', 'c', '...', 'x', '<<=', '1', ';', '#', 'define', 'Y', '1', '\n'])
        self.assertEqual([l for _, l, _ in toks][-4:], [2, 2, 2, 2])
        words = lambda text: [t for t, *_ in CMP.cpp_tokens(text)]
        self.assertNotEqual(words('#define F(x) x\n'), words('#define F (x) x\n'), 'a function-like macro is no object-like one')
        self.assertNotEqual(words('#define X 1\nint y;'), words('#define X 1 int\ny;'), 'a directive ends with its line')
        self.assertEqual(words('#define X 1 \\\n 2\nint y;'), words('#define X 1 2\nint y;'), 'a line splice continues it')
        self.assertNotEqual(words('"\\x1" "2"'), words('"\\x12"'), 'a hex escape the next literal would extend')
        self.assertEqual(words('"\\\\1" "2"'), words('"\\\\12"'), 'an escaped backslash ends no escape')

    def test_summary_native(self):
        log = self.log()
        for side in log['rows'].values():
            side['g++-15 native'] = side.pop('g++-14 scalar')
        lines = CMP.summary(log, 'base', 0.03, 40)
        self.assertEqual(lines[4].split(':')[0], '  g++-15 native')
        self.assertEqual(lines[5], '  losing (4): T|d 1.00/1.00/1.02/1.20, T|a 1.10/1.20/1.04/1.05, T|e 1.10/1.00/1.00/1.00, T|b 1.00/1.05/1.02/1.00',
                         'T|d is slower in the native build alone')

    def run_tool(self, *args):
        """The tool on a gate file of its own: its exclusive passes would otherwise wait for every other gated run of the
        machine, and this tester's reservation already covers its builds."""
        return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, timeout=900,
                              env=dict(os.environ, CP_MEMORY_GATE=str(self.tmp / 'gate.json'), CP_RUN_STATS=str(self.tmp / 'stats.json')))

    def test_exclusive_passes(self):
        """The passes, and only they, hold the gate's exclusive reservation (user decision 2026-11-26)."""
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx, rig = self.rig()
        gate, seen = self.tmp / 'gate.json', []
        measure, build_all = CMP.measure, CMP.Builder.build_all
        load = lambda: [(e['pid'], e['need'], e['label'], e['state'], e.get('excl')) for e in CMP._00_memory_gate.load(gate)]
        a = argparse.Namespace(rig=rig, compilers=cxx, gate=False, base='HEAD', side=[], only='base', filter='', passes=1, recheck=0.02, core=0, timeout=600,
                               build_mb=300, out=self.tmp / 'log.json', against='base', loss=0.03, top=40, since=None, shuffle=0)
        with unittest.mock.patch.dict(os.environ, CP_MEMORY_GATE=str(gate)), \
                unittest.mock.patch.object(CMP, 'measure', lambda *x: seen.append(('measure', load())) or measure(*x)), \
                unittest.mock.patch.object(CMP.Builder, 'build_all', lambda *x: seen.append(('build', load())) or build_all(*x)), \
                contextlib.redirect_stdout(io.StringIO()):
            CMP.run(a)
        self.assertEqual(seen, [('build', []), ('measure', [(os.getpid(), 0, 'small_compare.cpp counters', 'run', True)])], 'one filter, one pass: one call')
        self.assertEqual(load(), [], 'released')

    def rig(self):
        cxx = os.environ.get('CXX', 'g++')
        rig = self.tmp / 'small_compare.cpp'
        rig.write_text(RIG)
        probe = self.tmp / 'probe'
        subprocess.run([*shlex.split(cxx), '-std=gnu++20', '-O2', '-I', str(ROOT / '01-Core'), '-I', str(TOOL.parent), '-o', str(probe), str(rig)], check=True)
        r = subprocess.run([str(probe), 'no-such-row'], capture_output=True, text=True)
        if r.returncode == 2 and 'perf_event_open' in r.stderr:
            self.skipTest('the kernel refuses perf_event_open here')
        self.assertEqual((r.returncode, r.stdout), (0, ''), r.stderr)
        return cxx, rig

    def test_e2e(self):
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx, rig = self.rig()
        out = self.tmp / 'log.json'
        part = out.with_name('log.json.part')
        part.write_text('{"another": "run"}\n["pass 0", 0, "base", "g scalar", "T|xor", 1.0, 1.0, 0.0, "5"]\n')
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--side', f'slow={ROOT / "01-Core"},SLOW', '--passes', '2', '--core', '0', '--build-mb', '300', '--out', str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('NOTE log.json.part holds a run under other conditions: kept as log.json.part.old', r.stdout)
        self.assertEqual((part.exists(), part.with_name('log.json.part.old').read_text()[:19]), (False, '{"another": "run"}\n'), 'a finished run leaves no part file')
        log = json.loads(out.read_text())
        builds = [f'{cxx} {b}' for b in ('scalar', 'isa', 'layout')]
        self.assertEqual({s: list(b) for s, b in log['rows'].items()}, {s: builds for s in ('base', 'work', 'slow')})
        self.assertTrue(all(set(rows) == {'T|xor', 'T|sum', 'U|sum'} and all(c[0] > 0 and c[1] > 0 for c in rows.values())
                            for side in log['rows'].values() for rows in side.values()))
        c = log['conditions']
        self.assertEqual((c['base'], list(c['headers']), c['passes'], c['sides']['slow'][1]),
                         (CMP.git('rev-parse', 'HEAD').strip(), ['01-template.hpp'], 2, ['-DSLOW']))
        self.assertEqual(c['headers']['01-template.hpp'], CMP.git('hash-object', str(ROOT / '01-Core/01-template.hpp')).strip())
        report = lambda text: [x for x in text.splitlines() if not x.startswith('MEMORY ')]  # the tool's own cap report
        lines = report(r.stdout)
        slow = lines[lines.index('slow against base'):]
        self.assertTrue(any(x.startswith('  losing (') and 'T|xor' in x for x in slow), r.stdout)
        ratios = [log['rows']['slow'][b]['T|xor'][1] / log['rows']['base'][b]['T|xor'][1] for b in builds]
        self.assertTrue(all(6 < x < 10 for x in ratios), f'eight repetitions, instructions per unit: {ratios}')
        self.assertTrue(any(x.startswith('Comparison: ') and x.endswith('.') and '3 rows' in x for x in lines), r.stdout)
        self.assertEqual(lines[-1], f'log: {out}')
        shown = self.run_tool('show', str(out))
        self.assertEqual((shown.returncode, report(shown.stdout)), (0, lines[lines.index('work against base'):-1]))
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--only', 'base,slow', '--side', f'slow={ROOT / "01-Core"},SLOW', '--filter', 'U sum,T xor', '--gate',
                          '--build-mb', '1500', '--core', '0', '--out', str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = json.loads(out.read_text())
        self.assertEqual((list(log['rows']), set(log['rows']['slow'][builds[0]])), (['base', 'slow'], {'T|xor', 'U|sum'}))
        self.assertNotIn(' layout', r.stdout, 'a gate judges: no layout build')
        self.assertEqual(list(log['rows']['slow']), [f'{cxx} {b}' for b in ('scalar', 'isa', 'native')], '--gate adds the native build on the deciding compiler and drops the layout build')
        self.assertEqual(log['conditions']['passes'], 2, 'the gate takes two passes over every row')
        self.assertEqual((log['conditions']['recheck'], log['conditions']['recheck_builds']), (2, [f'{cxx} {b}' for b in ('isa', 'native', 'scalar')]),
                         'the slowed row loses in every build: the third pass runs each of their binaries whole, both rows of the filter')
        self.assertEqual({len(v) for side in log['cycles'].values() for rows in side.values() for v in rows.values()}, {3}, 'one logged value a pass')
        self.assertEqual({r: min(v) for r, v in log['cycles']['slow'][builds[0]].items()}, {r: v[0] for r, v in log['rows']['slow'][builds[0]].items()})
        self.assertTrue(any(x.startswith('Comparison: ') and f', 2 passes and one more over {log["conditions"]["recheck"]} rows, only the rows matching U sum,T xor, 2 rows, ' in x
                            for x in report(r.stdout)), r.stdout)

    def test_net(self):
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx, _ = self.rig()
        rig, probe = self.tmp / 'net_compare.cpp', self.tmp / 'net'
        rig.write_text(NET_RIG)
        subprocess.run([*shlex.split(cxx), '-std=gnu++20', '-O2', '-I', str(ROOT / '01-Core'), '-I', str(TOOL.parent), '-o', str(probe), str(rig)], check=True)
        r = subprocess.run([str(probe)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = CMP.parse_rows(r.stdout, 'net rig')
        self.assertEqual(set(rows), {'T|sum', 'T|both', 'T|sum-net', 'T|nothing'})
        self.assertGreater(rows['T|both'][1], 1.8 * rows['T|sum'][1], 'the unsubtracted row holds both kernels')
        self.assertLess(abs(rows['T|sum-net'][1] / rows['T|sum'][1] - 1), 0.1, 'instructions per unit of the kernel alone')
        self.assertEqual(rows['T|nothing'][:3], (0.001, 0.001, 0.0), 'a difference below zero is printed as the least value')

    def test_symbols(self):
        base = ('\t.file\t"a.cpp"\n\t.section\t.rodata.str1.1,"aMS",@progbits,1\n.LC0:\n\t.string\t"x != 7"\n.LC1:\n\t.string\t"a.hpp"\n'
                '\t.text\n\t.p2align 4\n\t.globl\tf\n\t.type\tf, @function\nf:\n.LFB3:\n\t.cfi_startproc\n\tcmpl\t$7, %edi\n\tje\t.L5\n'
                '\tleal\t1(%rdi,%rdi,2), %eax\n\tret\n.L5:\n\tleaq\t.LC0(%rip), %rcx\n\tmovl\t$12, %edx\n\tleaq\t.LC1(%rip), %rsi\n'
                '\tcall\t__assert_fail@PLT\n\t.cfi_endproc\n.LFE3:\n\t.size\tf, .-f\n'
                '\t.globl\ttab\n\t.section\t.rodata\n\t.align 16\ntab:\n\t.long\t1\n\t.long\t2\n\t.comm\tbuf,64,32\n')
        def digests(text):
            path = self.tmp / 'x.s'
            path.write_text(text)
            return CMP.symbols(path)
        a = digests(base)
        self.assertEqual(set(a), {'f', 'tab', 'buf'})
        same = (base.replace('.L5', '.L9').replace('.LFB3', '.LFB8').replace('.LFE3', '.LFE8').replace('.LC0', '.LC7').replace('$12, %edx', '$99, %edx')
                .replace('.p2align 4', '.p2align 5').replace('"a.cpp"', '"b.cpp"'))
        self.assertEqual(digests(same), a, 'label numbers, the assertion line, alignment and the file directive')
        def differ(text):
            b = digests(text)
            return {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
        self.assertEqual(differ(base.replace('1(%rdi,%rdi,2)', '2(%rdi,%rdi,2)')), {'f'}, 'an instruction')
        self.assertEqual(differ(base.replace('"x != 7"', '"x != 8"')), {'f'}, 'the content of a constant the function names')
        self.assertEqual(differ(base.replace('\tmovl\t$12, %edx', '\tmovl\t$13, %esi')), {'f'}, 'another move near the call')
        self.assertEqual(differ(base.replace('\tje\t.L5', '\tje\t.L6').replace('\tret\n', '\tret\n.L6:\n\tud2\n')), {'f'}, 'a jump to another block')
        self.assertEqual(differ(base.replace('.long\t2', '.long\t3')), {'tab'}, 'data')
        self.assertEqual(differ(base.replace('buf,64,32', 'buf,128,32')), {'buf'}, 'a common block')
        self.assertEqual(differ(base + 'g:\n\tret\n'), {'g'}, 'a symbol on one side only')
        barrier = 'k:\n#APP\n# 990 "a.hpp" 1\n\tlfence\n# 0 "" 2\n#NO_APP\n\tret\n'
        a = digests(base + barrier)
        self.assertEqual(digests(base + barrier.replace('# 990 "a.hpp"', '# 1043 "b.hpp"')), a, 'the line marker of an inline assembly statement')
        self.assertEqual(differ(base + barrier.replace('lfence', 'pause')), {'k'}, 'the statement itself')
        a = digests(base)
        array = '\t.section\t.rodata\n\t.align 16\n\t.type\tC.12.3, @object\n\t.size\tC.12.3, 8\nC.12.3:\n\t.long\t5\n\t.long\t6\n\t.text\nh:\n\tmovq\tC.12.3(%rip), %rax\n\tret\n'
        a, refs = digests(base + array), {}
        self.assertEqual(digests(base + array.replace('C.12.3', 'C.40.9')), a, 'the number of an initializer list\'s array')
        self.assertEqual({k for k in differ(base + array.replace('.long\t6', '.long\t7')) if not k.startswith('C')}, {'h'}, 'its content, which the function names')
        CMP.symbols(self.tmp / 'x.s', refs)
        self.assertEqual(refs['h'], refs[CMP.OBJECTS] - {'tab', 'buf'}, 'the array is an object the function reaches, under the name of its content')

    def test_e2e_changed(self):
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx = os.environ.get('CXX', 'g++')
        rig, since = self.tmp / 'changed_compare.cpp', self.tmp / 'since'
        rig.write_text('#include "01-template.hpp"\n#ifndef SHIFT\n#define SHIFT 3\n#endif\n'
                       '[[gnu::noinline]] ulng kernel(ulng x) { assert(x != 7); return x >> SHIFT; }\n[[gnu::noinline]] ulng same(ulng x) { return x * 5; }\n'
                       'int main(int c, char **) { return int(kernel(ulng(c)) + same(ulng(c))); }\n')
        since.mkdir()
        (since / '01-template.hpp').write_text('// a line above: every line of the header moves\n' + (ROOT / '01-Core/01-template.hpp').read_text() + '#define SHIFT 4\n')
        r = self.run_tool('changed', str(rig), '--since', str(since), '--compilers', cxx, '--build-mb', '1500')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = [x for x in r.stdout.splitlines() if not x.startswith(('MEMORY ', 'TIMING '))]
        self.assertEqual([x.split(':')[0] for x in lines[:3]], [f'{cxx} {b}' for b in ('scalar', 'isa', 'native')], r.stdout)
        self.assertTrue(all(x.endswith(' symbols, 1 differ') for x in lines[:3]), r.stdout)
        self.assertEqual(lines[3], '  kernel(unsigned long) [scalar isa native]')
        self.assertTrue(lines[4].startswith(f'changed: 1 symbols since {since}, header blobs 01-template.hpp '), r.stdout)
        r = self.run_tool('changed', str(rig), '--since', 'HEAD', '--compilers', cxx, '--build-mb', '1500')
        clean = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', '01-Core/01-template.hpp'], cwd=ROOT).returncode == 0
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('changed: 0 symbols since HEAD' if clean else 'changed: ', r.stdout)

    def test_progress(self):
        """Rows are recorded as they arrive; the same conditions continue, a finished binary run is not repeated."""
        x, y = 'T|x|10|100|1|5\nT|y|7|70|0|6\n', 'T|x|9|90|2|5\nT|y|8|80|0.5|6\n'
        want = {('base', 'g scalar'): {'T|x': [9.0, 90.0, 2.0], 'T|y': [7.0, 70.0, 0.0]}, ('work', 'g scalar'): {'T|x': [9.0, 90.0, 2.0], 'T|y': [7.0, 70.0, 0.0]}}
        part, key, quiet = self.tmp / 'log.json.part', [{'rig': 'r'}, 2], contextlib.redirect_stdout(io.StringIO())
        binaries = {('base', 'g scalar'): self.fake('a', [x, y]), ('work', 'g scalar'): self.fake('b', [x, y])}
        progress = CMP.Progress(part, key)
        self.assertEqual(CMP.measure(binaries, 2, 0, '', 10, None, None, progress, 'pass 0'), want)
        lines = [json.loads(l) for l in part.read_text().splitlines()]
        self.assertEqual((lines[0], lines[1], lines[3], len(lines)), (key, ['pass 0', 0, 'base', 'g scalar', 'T|x', 10.0, 100.0, 1.0, '5'], ['done', 'pass 0', 0, 'base', 'g scalar'], 13))
        progress.close(False)
        # stopped in the second pass: the base binary had finished it, the work binary had printed one row, then half a line
        part.write_text(''.join(json.dumps(l) + '\n' for l in lines[:11]) + '["pass 0", 1, "work", "g sc')
        binaries = {('base', 'g scalar'): self.fake('c', ['never run']), ('work', 'g scalar'): self.fake('d', [y])}
        with contextlib.redirect_stdout(io.StringIO()) as said:
            progress = CMP.Progress(part, key)
        self.assertEqual(said.getvalue(), 'resumed: 3 binary runs and 7 rows from log.json.part\n')
        self.assertEqual(CMP.measure(binaries, 2, 0, '', 10, None, None, progress, 'pass 0'), want)
        self.assertEqual(((self.tmp / 'd.n').read_text(), (self.tmp / 'c.n').exists()), ('1\n', False), 'only the unfinished binary run is made')
        self.assertEqual(len(part.read_text().splitlines()), 1 + 7 + 3 + 2 + 1, 'the kept lines, the two rows and the run now finished')
        progress.close(False)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            other = CMP.Progress(part, [{'rig': 'r'}, 3])
        self.assertEqual((said.getvalue(), other.done, other.rows, part.read_text()), ('NOTE log.json.part holds a run under other conditions: kept as log.json.part.old\n', set(), {}, '[{"rig": "r"}, 3]\n'))
        self.assertEqual(len(part.with_name('log.json.part.old').read_text().splitlines()), 14)
        other.close(True)
        self.assertFalse(part.exists())
        part.write_text('not json\n')
        with quiet:
            self.assertEqual(CMP.Progress(part, key).done, set(), 'an unreadable file starts anew')

    def test_suspend(self):
        """A row whose line arrives after the machine was suspended is left out and named; a binary past its limit fails."""
        x = 'T|x|10|100|1|5\nT|y|7|70|0|6\n'
        binaries = {('base', 'g scalar'): self.fake('a', [x]), ('work', 'g scalar'): self.fake('b', [x])}
        clock, again = iter([0.0, 0.0, 5.0, 5.0] + [5.0] * 20), set()  # the start of a, its first row, its second row after five seconds asleep
        with unittest.mock.patch.object(CMP, 'gap', lambda: next(clock)):
            best = CMP.measure(binaries, 1, 0, '', 10, None, None, None, 'pass 0', again)
        self.assertEqual((again, best), ({'T|y'}, {('base', 'g scalar'): {'T|x': [10.0, 100.0, 1.0]}, ('work', 'g scalar'): {'T|x': [10.0, 100.0, 1.0], 'T|y': [7.0, 70.0, 0.0]}}))
        self.assertAlmostEqual(CMP.gap(), CMP.gap(), delta=0.4)
        slow = self.tmp / 'slow'
        slow.write_text('#!/bin/sh\necho "T|x|10|100|1|5"\nexec sleep 30\n')
        slow.chmod(0o755)
        with self.assertRaisesRegex(CMP.Failure, 'base g scalar pass 1: no end within 0.5 s'):
            CMP.measure({('base', 'g scalar'): slow}, 1, 0, '', 0.5)

    def test_affected(self):
        """The references of a symbol and the rows a difference reaches: below a row's function (f calls g, g reads tab, tab points to h),
        above it (caller calls k), through an object both reach (set writes the state that a reads; a function both call is
        no relation), or neither (init, which only writes what k reads): then every row counts."""
        path, refs = self.tmp / 'r.s', {}
        path.write_text('\t.text\nf:\n\tcall\tg@PLT\n\tjmp\t.L3\n\tmovq\t%rax, %rbx\nf.cold:\n\tcall\tabort@PLT\ng:\n\tleaq\ttab(%rip), %rax\n\tmovl\t$g, %ecx\n\tret\nh:\n\tret\n'
                        'k:\n\tlock addq\t$1, cnt(%rip)\n\tret\ncaller:\n\tcall\tk\n\tret\ninit:\n\tmovl\t$1, cnt(%rip)\n\tret\n\t.section\t.rodata\ntab:\n\t.quad\th\n\t.comm\tcnt,8,8\n')
        self.assertEqual(set(CMP.symbols(path, refs)), {'f', 'f.cold', 'g', 'h', 'k', 'caller', 'init', 'tab', 'cnt'})
        self.assertEqual({k: v for k, v in refs.items() if v}, {'f': {'g'}, 'g': {'tab'}, 'k': {'cnt'}, 'caller': {'k'}, 'init': {'cnt'}, 'tab': {'h'}, CMP.OBJECTS: {'cnt'}})
        root = {'T|a': 'f', 'T|b': 'h', 'T|c': 'k', 'T|d': 'f.cold'}
        for differ, rows, stray in ((['tab'], {'T|a', 'T|b', 'T|d'}, []), (['h'], {'T|a', 'T|b', 'T|d'}, []), (['f.cold'], {'T|a', 'T|b', 'T|d'}, []), (['g'], {'T|a', 'T|b', 'T|d'}, []), (['k'], {'T|c'}, []), (['caller'], {'T|c'}, []),
                                    (['cnt'], {'T|c'}, []), (['init'], set(root), ['init']), (['g', 'init'], set(root), ['init']), ([], set(), [])):
            self.assertEqual(CMP.affected(root, refs, differ), (rows, stray), differ)
        path.write_text('\t.text\n\t.type\ta, @function\na:\n\tmovl\tstate(%rip), %eax\n\tjmp\thelp\nb:\n\tcall\tset\n\tret\nc:\n\tcall\thelp\n\tret\nd:\n\tmovl\ttls@tpoff, %eax\n\tret\n'
                        'set:\n\tmovl\t%edi, state(%rip)\n\tmovl\t%edi, %fs:tls@tpoff\n\tjmp\thelp\nhelp:\n\tret\n\t.data\n\t.type\tstate, @object\n\t.size\tstate, 4\nstate:\n\t.long\t0\n'
                        '\t.section\t.tbss\n\t.type\ttls, @tls_object\ntls:\n\t.zero\t4\n')
        refs = {}
        CMP.symbols(path, refs)
        self.assertEqual(refs[CMP.OBJECTS], {'state', 'tls'})
        root = {'T|a': 'a', 'T|b': 'b', 'T|c': 'c', 'T|d': 'd'}
        for differ, rows in ((['set'], {'T|a', 'T|b', 'T|d'}), (['a'], {'T|a', 'T|b'}), (['c'], {'T|c'}), (['help'], {'T|a', 'T|b', 'T|c'}), (['state'], {'T|a', 'T|b'})):
            self.assertEqual(CMP.affected(root, refs, differ), (rows, []), differ)
        fake = self.script('where', '[ "$1" = --where ] || exit 9\nprintf "T|a|4660\\nT|b c|8209\\nU|z|4096\\n"')
        table = '0000000000001000 T first\n0000000000001234 t Rows::net\n0000000000002000 W last\n0000000000001800 D data\n0000000000000000 R __executable_start\n                 U printf\n'
        real = subprocess.run
        with unittest.mock.patch.object(CMP.subprocess, 'run', lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, table, '') if cmd[0] == 'nm' else real(cmd, **kw)):
            self.assertEqual(CMP.roots(fake, 10), {'T|a': 'Rows::net', 'T|b c': 'last', 'U|z': 'first'}, 'the code symbol at or below each offset; data is none')
            with self.assertRaisesRegex(CMP.Failure, 'exit9 --where: exit 9'):
                CMP.roots(self.script('exit9', 'exit 9'), 10)

    def script(self, name, body):
        path = self.tmp / name
        path.write_text('#!/bin/sh\n' + body + '\n')
        path.chmod(0o755)
        return path

    def test_triage(self):
        builds = ['g scalar', 'g isa', 'g layout']
        side = lambda rows, k=None: {b: {r: [v[n], 100.0 if k is None or r != k else 110.0, 0.0] for r, v in rows.items()} for n, b in enumerate(builds)}
        base = {r: (10, 10, 10) for r in ('S32|add', 'S32b|add', 'S64s|add', 'S32|mul', 'D32|mul')}
        work = {'S32|add': (12, 10, 10), 'S32b|add': (11, 11, 10), 'S64s|add': (10, 10, 10), 'S32|mul': (10, 10.2, 30), 'D32|mul': (10.5, 10, 10)}
        before = dict(work, **{'S32|add': (11, 10, 10), 'S32b|add': (10, 10, 10), 'S64s|add': (12, 10, 10)})
        now, old = self.tmp / 'now.json', self.tmp / 'prev.json'
        now.write_text(json.dumps({'rows': {'base': side(base), 'work': side(work, 'S32|add')}}))
        old.write_text(json.dumps({'rows': {'base': side(base), 'work': side(before)}}))
        a = argparse.Namespace(log=now, previous=old, side='work', against='base', loss=0.03, top=40, headline='^add$')
        self.assertEqual(CMP.triage(a), [
            'work against base: 3 rows lose over 3% in a judged build, in 2 families of operation and class of type',
            '  add S32: 2 of 2 rows, cycles scalar 1.10-1.20 isa 1.00-1.10, instructions scalar 1.00-1.10 isa 1.00-1.10, types S32 S32b',
            '  mul D32: 1 of 1 rows, cycles scalar 1.05-1.05 isa 1.00-1.00, instructions scalar 1.00-1.00 isa 1.00-1.00, types D32',
            '  new against prev.json (1): S32b|add 1.10', '  gone against prev.json (1): S64s|add 1.20', '  grown against prev.json (1): S32|add 1.20',
            '  changed rows (2: instructions differ by over 0.3% or cycles move over 3% the same way in every judged build), each operation once: '
            'headline 1.098 over 1 operations, remaining 1.000 over 0'])
        a = argparse.Namespace(log=now, previous=None, side='work', against='base', loss=0.03, top=1, headline=None)
        self.assertEqual(CMP.triage(a)[1:], ['  add S32: 2 of 2 rows, cycles scalar 1.10-1.20 isa 1.00-1.10, instructions scalar 1.00-1.10 isa 1.00-1.10, types S32 S32b', '  ... 1 more families'])
        r = self.run_tool('triage', str(now), '--previous', str(old))
        self.assertEqual((r.returncode, r.stdout.splitlines()[3]), (0, '  new against prev.json (1): S32b|add 1.10'), r.stdout + r.stderr)

    def test_e2e_since(self):
        """run --gate --since times the rows whose code differs from the headers of --since and no other."""
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx, _ = self.rig()
        rig, since, out = self.tmp / 'since_compare.cpp', self.tmp / 'since', self.tmp / 'since.json'
        rig.write_text('#include "01-template.hpp"\n#include "00-perf.hpp"\n#ifndef SHIFT\n#define SHIFT 3\n#endif\n'
                       '[[gnu::noinline]] ulng shifted(ulng x) { return x >> SHIFT; }\n[[gnu::noinline]] ulng plain(ulng x) { return x * 5; }\n'
                       'std::vector<ulng> a(4096); ulng s;\nvoid gen(Rows &rows) { for (ulng &x : a) { x = rows.rng(); } }\n'
                       '[[gnu::noinline]] void one(Rows &rows) { rows.run("T", "shift", 4096, [&] { gen(rows); }, [&] { s = 0; for (ulng x : a) { s += shifted(x); } }, [&] { return s; }); }\n'
                       '[[gnu::noinline]] void two(Rows &rows) { rows.run("T", "plain", 4096, [&] { gen(rows); }, [&] { s = 0; for (ulng x : a) { s += plain(x); } }, [&] { return s; }); }\n'
                       '[[gnu::noinline]] void three(Rows &rows) { rows.run("U", "both", 4096, [&] { gen(rows); }, [&] { s = 0; for (ulng x : a) { s += plain(x) ^ shifted(x); } }, [&] { return s; }); }\n'
                       '[[gnu::noinline]] void four(Rows &rows) { if (rows.wanted("V gated")) { rows.run("V", "gated", 4096, [&] { gen(rows); }, [&] { s = 1; for (ulng x : a) { s += shifted(x); } }, [&] { return s; }); } }\n'
                       '#ifndef BIAS\n#define BIAS 1\n#endif\nulng lone(ulng x) { return x + BIAS; }\n'
                       'int main(int argc, char **argv) { Rows rows(argc, argv); one(rows); two(rows); three(rows); four(rows); }\n')
        since.mkdir()
        (since / '01-template.hpp').write_text('// a line above: every line of the header moves\n' + (ROOT / '01-Core/01-template.hpp').read_text() + '#define SHIFT 4\n')
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--gate', '--since', str(since), '--only', 'base,work', '--build-mb', '1500', '--core', '0', '--out', str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f'since {since}: 1 symbols differ, 3 rows run their code\n', r.stdout)
        log = json.loads(out.read_text())
        self.assertEqual({frozenset(rows) for side in log['rows'].values() for rows in side.values()}, {frozenset({'T|shift', 'U|both', 'V|gated'})}, 'T|plain runs no code that differs; V|gated, which the rig asks wanted() for, is listed')
        self.assertEqual((log['conditions']['since'], log['conditions']['filter']), (str(since), ''))
        self.assertEqual(sum(x.startswith('Comparison: ') and f', only the rows changed since {since}, 3 rows, ' in x for x in r.stdout.splitlines()), 1, 'its Comparison line is not a full gate\'s')
        out.unlink()
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--gate', '--since', str(ROOT / '01-Core'), '--build-mb', '1500', '--core', '0', '--out', str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('0 symbols differ, 0 rows run their code\n', r.stdout)
        self.assertFalse(out.exists(), 'nothing to time: no log')
        self.assertEqual(sum(x.startswith('Comparison: ') and f', 0 passes, only the rows changed since {ROOT / "01-Core"}, 0 rows, 0 losing over 3%.' in x for x in r.stdout.splitlines()), 1)
        kept = json.loads((self.tmp / 'stats.json').read_text()) if (self.tmp / 'stats.json').is_file() else {}
        if CMP._00_memory_cap.available():
            self.assertTrue(any(k.startswith(f'build {rig} ') for k in kept), f'the builds record their peaks: {sorted(kept)}')
        (since / '01-template.hpp').write_text((ROOT / '01-Core/01-template.hpp').read_text() + '#define BIAS 2\n')
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--gate', '--since', str(since), '--build-mb', '1500', '--core', '0', '--out', str(out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f'since {since}: 1 symbols differ, 4 rows run their code; every row counts, since no row reaches or follows lone(unsigned long): the full gate runs\n', r.stdout)
        log = json.loads(out.read_text())
        self.assertEqual(({len(rows) for side in log['rows'].values() for rows in side.values()}, 'since' in log['conditions']), ({4}, False), 'a symbol tied to no row: the full gate')
        self.assertEqual(sum(x.startswith('Comparison: ') and 'only the rows' not in x and ', 4 rows, ' in x for x in r.stdout.splitlines()), 1)
        out.unlink()
        for more in (['--gate', '--filter', 'T'], ['--gate', '--only', 'base'], []):  # the last: a decision run builds no native build to compare
            r = self.run_tool('run', str(rig), '--compilers', cxx, '--since', str(since), *more, '--out', str(out))
            self.assertEqual((r.returncode, out.exists()), (1, False), more)
            self.assertIn('FAIL --since chooses the rows itself for a gate', r.stdout)

    def test_cxx(self):
        """The compiler of a tester under same: assembly digests recorded per compile, stubs written, queries passed through."""
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx = os.environ.get('CXX', 'g++')
        record, tmp = self.tmp / 'record', self.tmp / 'tmpdir'
        record.mkdir()
        env = dict(os.environ, CP_SAME_CXX=cxx, CP_SAME_OUT=str(record), CP_SAME_TMP=str(tmp), CP_SAME_TREE=str(self.tmp / 'tree'))
        run = lambda cwd, *args: subprocess.run([sys.executable, str(TOOL), 'cxx', *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
        for k, name in enumerate(('cp-x-abc123', 'cp-x-def456')):
            work = tmp / name
            work.mkdir(parents=True)
            (work / 'u.cpp').write_text('#include <cassert>\nint f(int x) { assert(x); return x * 3; }\nint main(int c, char **) { return f(c) - 3; }\n')
            r = run(work, '-std=gnu++20', '-O2', '-g', f'-fmacro-prefix-map={work}=.', '-c', 'u.cpp', '-o', 'u.o')
            self.assertEqual((r.returncode, (work / 'u.o').read_text()), (0, ''), r.stderr)
            r = run(work, '-O2', 'u.o', '-o', 'u', '-lm', '-Wl,--as-needed')
            self.assertEqual(r.returncode, 0, r.stderr)
            ran = subprocess.run([str(work / 'u')], capture_output=True, text=True)
            self.assertEqual((ran.returncode, ran.stdout), (0, ''), 'the program a tester runs exits 0 and prints nothing')
            items = [json.loads(f.read_text()) for f in sorted(record.glob('*.json'))]
            self.assertEqual(len(items), k + 1, 'one record a compiled source; a link compiles none')
        first, second = items
        self.assertEqual((first['key'], first['symbols'], first['status'], first['label']), (second['key'], second['symbols'], 0, 'u.cpp -O2'),
                         'the build directory\'s name is masked; -g, -c and -o are not compile options')
        self.assertTrue({'main', '_Z1fi'} <= set(first['symbols']), first['symbols'])
        self.assertNotIn('-g', first['key'])
        (tmp / 'bad.cpp').write_text('int f() { return x; }\n')
        r = run(tmp, '-std=gnu++20', '-c', 'bad.cpp', '-o', 'bad.o')
        bad = [json.loads(f.read_text()) for f in record.glob('*.json') if 'bad.cpp' in f.read_text()]
        self.assertTrue(r.returncode != 0 and 'error' in r.stderr and not (tmp / 'bad.o').exists() and bad[0]['status'] == r.returncode, r.stderr)
        r = run(tmp, '-std=gnu++20', '-fsyntax-only', 'bad.cpp')
        self.assertNotEqual(r.returncode, 0, 'a syntax check reaches the compiler as it is')
        r = run(tmp, '-dumpversion')
        self.assertEqual(r.stdout, subprocess.run([*shlex.split(cxx), '-dumpversion'], capture_output=True, text=True).stdout)
        self.assertEqual(len(list(record.glob('*.json'))), 3, 'queries record nothing')

    def test_e2e_same(self):
        """same: a header whose lines moved compiles to the same code in every build of its tester (sanitized ones too) and of a rig;
        a changed constant differs; a script that does not run to its end makes the result incomplete."""
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx = os.environ.get('CXX', 'g++')
        moved, changed, rig = self.tmp / 'moved', self.tmp / 'changed', self.tmp / 'barrett_compare.cpp'
        text = (ROOT / '01-Core/03-barrett.hpp').read_text()
        moved.mkdir()
        (moved / '03-barrett.hpp').write_text('// three lines above\n//\n\n' + text)
        changed.mkdir()
        self.assertIn('>> 64), r = x - q * mod;', text, 'the line the changed copy alters')
        (changed / '03-barrett.hpp').write_text(text.replace('>> 64), r = x - q * mod;', '>> 63), r = x - q * mod;', 1))
        rig.write_text('#include "03-barrett.hpp"\n#include "00-perf.hpp"\nint main(int argc, char **argv) { Rows rows(argc, argv); Barrett32 b(998244353); '
                       'std::vector<uint> a(64); uint s = 0;\n rows.run("B", "mul", 64, [&] { for (uint &x : a) { x = uint(rows.rng()); } }, '
                       '[&] { for (uint x : a) { s += b.mul(x, x); } }, [&] { return ulng(s); }); }\n')
        r = self.run_tool('same', '01-Core/03-barrett.hpp', '--base', str(moved), '--rig', str(rig), '--compilers', cxx, '--build-mb', '1500')
        lines = [x for x in r.stdout.splitlines() if not x.startswith('MEMORY ')]
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sum(x.startswith('IDENTICAL ') and '-fsanitize=address,undefined' in x for x in lines), 2, 'the two sanitized builds')
        self.assertEqual([x.split(':')[0] for x in lines if x.startswith('IDENTICAL rig')], [f'IDENTICAL rig {b}' for b in ('scalar', 'isa', 'native')])
        self.assertTrue(lines[-1].startswith('same: IDENTICAL, 0 of 11 builds differ, ') and lines[-1].endswith('03-barrett.hpp ' + CMP.git('hash-object', str(ROOT / '01-Core/03-barrett.hpp')).strip()[:12]), lines[-1])
        r = self.run_tool('same', '01-Core/03-barrett.hpp', '--base', str(changed), '--rig', str(rig), '--mode', 'quick', '--compilers', cxx, '--build-mb', '1500',
                          '--also', '96-Local Testing/06-compare.py', '--top', '2')
        lines = [x for x in r.stdout.splitlines() if not x.startswith('MEMORY ')]
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(any(x.startswith('DIFFER 96-Local Testing/01-Core/03-barrett_tester.cpp -O3 -DNDEBUG') for x in lines), r.stdout)
        self.assertIn('DIFFER rig scalar', r.stdout)
        self.assertIn('NOTE 06-compare.py ended with exit 2 on work', r.stdout, 'a script that stops early is named')
        self.assertTrue(lines[-1].startswith('same: DIFFERENT, '), lines[-1])
        r = self.run_tool('same', '01-Core/03-barrett.hpp', '--base', str(moved), '--rig', 'none', '--mode', 'quick', '--compilers', cxx, '--also', '96-Local Testing/06-compare.py')
        self.assertEqual(r.returncode, 1)
        self.assertTrue([x for x in r.stdout.splitlines() if not x.startswith('MEMORY ')][-1].startswith('same: INCOMPLETE, 0 of 4 builds differ'), r.stdout)
        h = '02-Data Structures/004-sparsetable.hpp'
        if CMP.git('status', '--porcelain', '--', h).strip():
            self.skipTest(f'{h} has uncommitted changes')
        r = self.run_tool('same', h, '--printing', '--base', 'HEAD', '--mode', 'quick', '--compilers', cxx)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        line = next((x for x in r.stdout.splitlines() if x.startswith('Machine code (')), '')
        blob = CMP.git('rev-parse', f'HEAD:{h}').strip()[:12]
        self.assertEqual(PLAN.MACHINE.findall(line), [('header', blob, blob, 'identical')], 'a git ref base, the tester of the base: the line the records accept')
        h = '02-Data Structures/005-prefix_sum.hpp'
        r = self.run_tool('same', h, '--moved', '--base', 'HEAD', '--mode', 'quick', '--compilers', cxx)
        self.assertIn('moved: the same blocks as HEAD', r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([m[0] for m in PLAN.MACHINE.findall(r.stdout)], ['header', 'lite'], 'a record for the Lite form too')
        r = self.run_tool('same', '01-Core/no-such.hpp', '--compilers', cxx)
        self.assertEqual(r.returncode, 1)
        self.assertIn('FAIL same 01-Core/no-such.hpp: needs a library header and its tester', r.stdout)

    def test_e2e_shuffle(self):
        """--shuffle K links each judged build again per seed with ld.lld, shuffled; without ld.lld it says SKIP and builds none."""
        if MODE == 'quick':
            self.skipTest('full mode')
        cxx, rig = self.rig()
        a = argparse.Namespace(rig=rig, compilers=cxx, gate=False, base='HEAD', side=[], only='base', filter='T xor', passes=1, recheck=0.02, core=0, timeout=600,
                               build_mb=300, out=self.tmp / 'log.json', against='base', loss=0.03, top=40, since=None, shuffle=2)
        which, out = shutil.which, io.StringIO()
        with unittest.mock.patch.dict(os.environ, CP_MEMORY_GATE=str(self.tmp / 'gate.json')), contextlib.redirect_stdout(out), \
                unittest.mock.patch.object(CMP.shutil, 'which', lambda name: None if name == 'ld.lld' else which(name)):
            CMP.run(a)
        self.assertIn('SKIP shuffled links: ld.lld not found', out.getvalue())
        self.assertEqual(list(json.loads(a.out.read_text())['rows']['base']), [f'{cxx} {b}' for b in ('scalar', 'isa', 'layout')])
        if shutil.which('ld.lld') is None:
            self.skipTest('ld.lld is not installed: the shuffled links themselves are untested')
        r = self.run_tool('run', str(rig), '--compilers', cxx, '--shuffle', '2', '--passes', '1', '--only', 'base,work', '--core', '0', '--build-mb', '300', '--out', str(a.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = json.loads(a.out.read_text())
        self.assertEqual(list(log['rows']['work']), [f'{cxx} {b}' for b in ('scalar', 'isa', 'layout', 'scalar shuffle1', 'scalar shuffle2', 'isa shuffle1', 'isa shuffle2')])
        self.assertEqual(log['conditions']['shuffle'], [1, 2])
        self.assertTrue(all(set(rows) == {'T|xor', 'T|sum', 'U|sum'} for rows in log['rows']['work'].values()))

    def test_e2e_missing_tool(self):
        if MODE == 'quick':
            self.skipTest('full mode')
        rig = self.tmp / 'small_compare.cpp'
        rig.write_text(RIG)
        r = self.run_tool('run', str(rig), '--compilers', 'g++-no-such-version', '--out', str(self.tmp / 'log.json'))
        self.assertEqual(r.returncode, 1)
        self.assertIn('FAIL missing tool: g++-no-such-version', r.stdout)
        self.assertFalse((self.tmp / 'log.json').exists())


if __name__ == '__main__':
    args = _00_tool_tests.parser(__doc__, random=False).parse_args()
    MODE = args.mode
    suite = _00_tool_tests.tests([Compare], args.k)
    print(f'compare checks: mode={MODE} tests={suite.countTestCases()}', flush=True)
    raise SystemExit(_00_tool_tests.run(suite, args.k))
