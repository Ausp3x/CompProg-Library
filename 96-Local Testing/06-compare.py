#!/usr/bin/env python3
"""A/B speed comparison of a Core full header against its previous version (05-testing.md, Benchmarks).

run <rig.cpp> builds the rig once per side and build and times the binaries interleaved on one pinned core with hardware
counters. A side is a set of 01-Core headers first on the include path: `base` is 01-Core at --base (a git ref, default
HEAD), `work` the working tree, and each --side NAME=DIR[,MACRO...] a directory of headers (a prototype) with macros.
The builds are the scalar, ISA and layout flag sets on the deciding compiler, the first of --compilers; with --gate the
scalar and ISA sets and an -O2 -march=native -mno-avx512f build on it, without the layout build (user decision 2026-12-02), and
the scalar set on each further compiler --compilers names (by default none, user decision 2026-11-30). A rig includes the header under test and `00-perf.hpp`, prints one line
`type|row|cycles|instructions|misses|checksum` per row and takes a comma-separated row filter. Each pass runs every
binary once; a row's value is its minimum cycles over the passes: three, or with --gate two and a third that runs whole
every binary of a build in which a row is more than --recheck slower than --against (user decision 2026-11-30: a disturbed
measurement of a side shows as a loss and is timed again; 2026-12-11: whole binaries, since a row whose cost depends on what
ran before it in the process read another history under a filter of the losing rows). The log keeps a row's minimum and
every cycle count it read, one a pass. --shuffle K adds, per judged build, K builds linked by ld.lld with their function
sections shuffled under the seeds 1..K: placement, read like the layout build. The passes hold the memory gate's exclusive
reservation (_00_memory_gate.py; user decision 2026-11-26): they wait until no other gated run runs, and other runs wait for
them, while the builds before them share the machine. A checksum that differs between passes or sides fails the run. The log goes to <rig stem>.json beside the rig (git-ignored).
Each row is written to <log>.part as it is timed: the same command continues a stopped run, and a row timed while the
machine was suspended is timed again at the end (Progress, gap; user decision 2026-12-02).
run --gate --since <directory or git ref> times only the rows whose code differs from that header: the symbols changed
lists, followed through the references between symbols to the function each row runs in, which the rig prints under the
filter `--where` (differing, roots, affected). When a differing symbol is tied to no row, every row counts: the run is then
the full gate, in one process per binary like it, and its `Comparison:` line a full gate's.
same <header> compares the machine code of every build of the header's tester (sanitized builds included) and of the
rig's judged builds between --base (a git ref, default HEAD, or a directory of 01-Core headers) and the working tree, function
by function, on the deciding compiler (05-testing.md, Benchmarks: a change that only moves declarations). The tester runs in
a copy of the tree with the compiler replaced by this script (`cxx`): each compile writes assembly digested per symbol as
`changed` digests it, plus the sanitizers' location records and frame descriptions without their line numbers, debug
options dropped, and leaves an object or a program that exits 0 printing nothing, so no test runs; a job of the tester that
fails on that output ends alone (`HARNESS`). It prints IDENTICAL or DIFFER per build with the differing functions, and exits
1 on a difference, a build made on one side only, or a tester that did not run to its end. With --moved it first holds the
header and its Lite form to the block check (_00_layout.moved: the same declarations with the same code, whatever their
order, spacing, labels and comments) and builds nothing when a block differs. The `Machine code` lines, one for the header
and one for a Lite form both sides have, belong in the evidence document.
show <log.json> prints the summary of a recorded run again; triage <log.json> groups its losing rows into families of
operation and class of type and, with --previous, names the rows new, gone and grown since the gate before.
changed <rig.cpp> --since <directory or git ref> names what a gate after a round must time again (05-testing.md, Benchmarks,
Gate Loop): it compiles the rig to assembly with the 01-Core headers of --since and of the working tree in the scalar, ISA
and native builds (layout holds the scalar build's instructions) and lists every symbol, function or object, whose code or
data differs. Two symbols are equal when their instructions and data are, with local labels numbered in order of
appearance, a constant GCC numbers (a pool label `.LC1`, the array `C.1.2` of an initializer list) standing for its content, and without alignment and section directives, the line marker
GCC writes around an inline assembly statement and the line number an assertion passes to `__assert_fail` (x86-64); `__FILE__` names both header directories alike. A row no listed symbol
can run keeps the instructions the last gate timed.

The summary gives, per side against --against and per build, the geometric mean of the ratios and the rows more than
--loss slower: `losing` in at least one judged build (every build but layout), each with its ratio in every build, and
`layout` where a compiler's scalar and layout builds disagree, a hint at code placement. The `Comparison:` line belongs in
the header's evidence document; /finish compares its compiler versions and header blobs with the current ones.
"""
import argparse
import bisect
import datetime
import functools
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_memory_cap
import _00_memory_gate
from _00_cpp_test_runner import HEAVY_MB, Builder, cpp_tokens, fail_fast, ready

ROOT = Path(__file__).resolve().parents[1]
CORE = '01-Core'
FLAGS = {'scalar': ['-O2'], 'isa': ['-O2', '-mavx2', '-mbmi2', '-mfma'], 'layout': ['-O2', '-falign-functions=64', '-falign-loops=32']}
GATE = {'native': ['-O2', '-march=native', '-mno-avx512f']}  # with --gate on the deciding compiler: the judges' -march=native without AVX-512 (user decision 2026-11-30)
COMPILERS = 'g++-15'  # the deciding compiler (03-cpp.md, Toolchain and Judges): speed is measured on it alone (05-testing.md, Benchmarks)
BUILD_MB = 6800  # what a rig's build without a recorded peak reserves (build_mb()): one -O2 build of the modint rig, the largest, peaks at 6.4 GB (scalar) and 6.6 GB (ISA) on g++-15 (2026-11-26)
OWN_MB = 4096  # what an unrecorded run reserves beside its builds, which reserve their own: the modint rig records 3,558 MB on g++-15
LAYOUT = ' layout'  # the build that only tells code placement from a real difference: no judged build
SHUFFLE = ' shuffle'  # a judged build linked by ld.lld with its sections shuffled under a seed (--shuffle): placement, no judged build
RECHECK = 100000  # bytes of one row filter: an argument stays below the kernel's limit of 131072


class Failure(RuntimeError):
    pass


def git(*args, root=ROOT):
    r = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True)
    if r.returncode:
        raise Failure(f'git {shlex.join(args)}: {r.stderr.strip()}')
    return r.stdout


def export(ref, directory, root=ROOT):
    """Write the 01-Core headers of `ref` into `directory`; returns the commit."""
    directory.mkdir(parents=True)
    for name in git('ls-tree', '--name-only', ref, CORE + '/', root=root).split('\n'):
        if name.endswith('.hpp'):
            (directory / Path(name).name).write_text(git('show', f'{ref}:{name}', root=root))
    return git('rev-parse', ref, root=root).strip()


def closure(rig, core):
    """The 01-Core headers the rig includes, transitively, by quoted name."""
    seen, todo = set(), [rig]
    while todo:
        for name in re.findall(r'^\s*#\s*include\s*"([^"]+)"', todo.pop().read_text(errors='replace'), re.M):
            path = core / Path(name).name
            if path.is_file() and path.name not in seen:
                seen.add(path.name)
                todo.append(path)
    return sorted(seen)


def parse_sides(specs, base_dir, root=ROOT):
    sides = [('base', base_dir, []), ('work', root / CORE, [])]
    for spec in specs:
        name, _, rest = spec.partition('=')
        directory, *macros = rest.split(',')
        if not re.fullmatch(r'\w+', name) or name in {s[0] for s in sides} or not directory or not Path(directory).is_dir():
            raise Failure(f'--side {spec}: expected NAME=DIR[,MACRO...] with a new name and an existing directory')
        sides.append((name, Path(directory).resolve(), ['-D' + m for m in macros]))
    return sides


def parse_rows(text, where):
    rows = {}
    for line in text.splitlines():
        parts = line.split('|')
        if len(parts) != 6:
            raise Failure(f'{where}: not a row: {line[:120]!r}')
        rows[parts[0] + '|' + parts[1]] = (float(parts[2]), float(parts[3]), float(parts[4]), parts[5])
    return rows


def gap():
    """The seconds this machine has spent suspended: CLOCK_BOOTTIME counts them and CLOCK_MONOTONIC does not."""
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.clock_gettime(time.CLOCK_MONOTONIC)


class Progress:
    """`<log>.part`: the conditions of a run, then one JSON line per row as it is timed and one per finished binary run, so
    that a run stopped midway (a closed lid, a kill) goes on from there under the same command. A file written under other
    conditions is kept as `<log>.part.old` and the run starts anew."""

    def __init__(self, path, key):
        self.path, self.done, self.rows = path, set(), {}
        try:
            lines = path.read_text().split('\n')
            if json.loads(lines[0]) != key:
                path.replace(path.with_name(path.name + '.old'))
                print(f'NOTE {path.name} holds a run under other conditions: kept as {path.name}.old', flush=True)
                lines = []
            for line in lines[1:-1]:  # after the last newline: nothing, or a line the stop cut off
                item = json.loads(line)
                self.done.add(tuple(item[1:])) if item[0] == 'done' else self.rows.setdefault(tuple(item[:4]), []).append(item[4:])
        except (OSError, ValueError, IndexError):
            self.done, self.rows = set(), {}
        self.file = open(path, 'w')
        self.file.write(''.join(json.dumps(x) + '\n' for x in [key, *([*tag, *row] for tag, rows in self.rows.items() for row in rows), *(['done', *tag] for tag in sorted(self.done))]))
        self.file.flush()
        if self.done:
            print(f'resumed: {len(self.done)} binary runs and {sum(map(len, self.rows.values()))} rows from {path.name}', flush=True)

    def add(self, *item):
        self.file.write(json.dumps(item) + '\n')
        self.file.flush()

    def close(self, remove):
        self.file.close()
        if remove:
            self.path.unlink()


def measure(binaries, passes, core, row_filter, timeout, best=None, sums=None, progress=None, label='pass', again=None, trace=None):
    """{(side, build): {row: [cycles, instructions, misses]}} at the minimum-cycle pass; binaries run interleaved.
    `best` and `sums` (checksum per build and row) continue an earlier call over all or part of its rows. With `progress`
    each row is recorded as its line arrives under `label`, and a binary run it holds as finished is not run again.
    A row during which the machine was suspended is left out and its name added to `again`. `trace`, a dictionary, receives
    every cycle count a row reads, in the order of the passes: {(side, build): {row: [cycles, ...]}}."""
    best, sums, seen = {k: {} for k in binaries} if best is None else best, {} if sums is None else sums, {k: set() for k in binaries}

    def fold(key, where, row, c, i, m, s):
        seen[key].add(row)
        if sums.setdefault((key[1], row), s) != s:
            raise Failure(f'checksum of {row} differs: {where} printed {s}, another run {sums[(key[1], row)]}')
        if trace is not None:
            trace.setdefault(key, {}).setdefault(row, []).append(c)
        if row not in best[key] or c < best[key][row][0]:
            best[key][row] = [c, i, m]
    for p in range(passes):
        for key, binary in binaries.items():
            tag, where = (label, p, *key), f'{key[0]} {key[1]} pass {p + 1}'
            for row in progress.rows.get(tag, []) if progress else []:
                fold(key, where, *row)
            if progress and tag in progress.done:
                continue
            with tempfile.TemporaryFile('w+') as errors, subprocess.Popen(['taskset', '-c', str(core), str(binary), row_filter], stdout=subprocess.PIPE, stderr=errors, text=True) as process:
                late, slept = [], gap()
                timer = threading.Timer(timeout, lambda: late.append(process.kill()))
                timer.start()
                try:
                    for line in process.stdout:
                        (row, value), = parse_rows(line, where).items()
                        if abs(gap() - slept) > 0.5:  # timed across a suspend: again at the end
                            slept = gap()
                            seen[key].add(row)
                            if again is not None:
                                again.add(row)
                            continue
                        fold(key, where, row, *value)
                        if progress:
                            progress.add(*tag, row, *value)
                    code = process.wait()
                finally:
                    if process.poll() is None:
                        process.kill()
                    timer.cancel()
                if code:
                    errors.seek(0)
                    raise Failure(f'{where}: ' + (f'no end within {timeout} s' if late else f'exit {code}') + f'\n{errors.read()[-600:]}')
            if progress:
                progress.add('done', *tag)
    rows = {frozenset(v) for v in seen.values()}
    if len(rows) != 1 or not next(iter(rows)):
        raise Failure('the binaries printed different row sets, or none (check --filter)')
    return best


def filters_of(rows):
    """Row filters, each within RECHECK bytes, that name `rows` (`type|row` keys)."""
    filters = []
    for item in (row.replace('|', ' ', 1) for row in sorted(rows)):
        if filters and len(filters[-1]) + len(item) < RECHECK:
            filters[-1] += ',' + item
        else:
            filters.append(item)
    return filters


def slower(best, against, bound):
    """(builds, rows): the builds in which a row runs more than `bound` slower than side `against`, and the number of such rows."""
    hit = {(build, row) for (side, build), found in best.items() if side != against
           for row, value in found.items() if value[0] > (1 + bound) * best[(against, build)][row][0]}
    return sorted({b for b, _ in hit}), len({r for _, r in hit})


def judged(build):
    """Whether a build judges rows: every build but the layout build and the shuffled links, which show placement."""
    return not build.endswith(LAYOUT) and SHUFFLE not in build


def gm(values):
    return math.exp(sum(map(math.log, values)) / len(values))


def build_mb(a, builder, label, rig, compiler, build, kind='build'):
    """MB the gate admits a build of the rig by: --build-mb, else its peak in .run-stats.json with need_of()'s margin, else BUILD_MB;
    at least HEAVY_MB, so that it keeps a scope of its own, which records the peak under the build's key."""
    name = rig.relative_to(ROOT).as_posix() if rig.is_relative_to(ROOT) else str(rig)
    builder.keys[label] = key = f'{kind} {name} {compiler} {build.split(SHUFFLE)[0]}'
    peak = _00_memory_gate.stats(key)[0]
    return a.build_mb or (max(HEAVY_MB, _00_memory_gate.need_of(peak, 1 << 40)) if peak else BUILD_MB)


def comparison_line(c, rows, over, loss):
    """The line a gate leaves for the evidence document, from its log's conditions."""
    only = f'only the rows changed since {c["since"]}, ' if c.get('since') else f'only the rows matching {c["filter"]}, ' if c.get('filter') else ''
    return (f'Comparison: {c["date"]}, rig {c["rig"]} {c["rig_blob"][:12]}, base {c["base"][:12]}, headers '
            + ' '.join(f'{n} {b[:12]}' for n, b in c['headers'].items()) + ', '
            + ', '.join(f'{k} {v}' for k, v in c['compilers'].items()) + f', CPU {c["cpu"]}, {c["passes"]} passes' + (f' and one more over {c["recheck"]} rows' if c.get('recheck') else '') + ', '
            f'{only}{rows} rows, {over} losing over {loss:.0%}.')


def summary(log, against, loss, top):
    """Lines: per side and build the geometric mean and counts, then the rows losing in a judged build and the rows a
    compiler's scalar and layout builds disagree on."""
    data = {(s, b): rows for s, builds in log['rows'].items() for b, rows in builds.items()}
    builds = list(log['rows'][against])
    judging = [b for b in builds if judged(b)]
    pairs = [(b, b[:-len(' scalar')] + LAYOUT) for b in builds if b.endswith(' scalar') and b[:-len(' scalar')] + LAYOUT in builds]
    pairs += [(b, o) for b in judging for o in builds if o.startswith(b + SHUFFLE)]
    lines, over = [], 0
    for side in log['rows']:
        if side == against:
            continue
        lines.append(f'{side} against {against}')
        ratios = {b: {r: data[(side, b)][r][0] / v[0] for r, v in data[(against, b)].items()} for b in builds}
        for b in builds:
            x = ratios[b].values()
            lines.append(f'  {b}: {len(x)} rows, geometric mean {gm(x):.3f}, {sum(v > 1 + loss for v in x)} over {loss:.0%} slower, '
                         f'{sum(v < 1 - loss for v in x)} over {loss:.0%} faster')
        rows = ratios[builds[0]]
        losing = sorted(((w, r, builds) for r in rows if (w := max(ratios[b][r] for b in judging)) > 1 + loss), reverse=True)
        layout = sorted(((max(ratios[s][r], ratios[l][r]), r, (s, l)) for s, l in pairs for r in rows
                         if (ratios[s][r] > 1 + loss) != (ratios[l][r] > 1 + loss)), reverse=True)
        over += len(losing)
        for label, found in (('losing', losing), ('layout', layout)):
            if found:
                lines.append(f'  {label} ({len(found)}): ' + ', '.join(
                    f'{r} {"/".join(f"{ratios[b][r]:.2f}" for b in shown)}' for _, r, shown in found[:top]) + (' ...' if len(found) > top else ''))
    return [*lines, comparison_line(log['conditions'], len(data[(against, builds[0])]), over, loss)]


FRAME = re.compile(r'\s*\.(cfi_|file\b|loc\b|ident\b|section\b|text\b|data\b|bss\b|globl\b|weak\b|type\b|size\b|p2align\b|align\b|hidden\b|local\b)|# \d+ "|\s*$')  # directives and the line marker before and after an inline assembly statement
ENDS = re.compile(r'\S|\s*\.(section|text|data|bss)\b|\s*\.(?:type|size|globl|weak|hidden|local)\s+(?!\.L)')  # what ends a constant's content: a label, another section, or the header of a named symbol
NAMED = re.compile(r'(?<![%\w.])[A-Za-z_][\w$.]*')  # a symbol an operand may name: no register, no local label
CONST = re.compile(r'\.LC\d+|(?<![\w$.])C\.\d+\.\d+(?!\w)')  # a constant GCC numbers: a pool label, the array of an initializer list
COLD = re.compile(r'\.cold(\.\d+)?$')
DATA = re.compile(r'\s*\.(?:comm\s+|type\s+(?=[^,\s]+,\s*[@%](?:tls_)?object))([^,\s]+)')  # the directive that makes a symbol an object
OBJECTS = ''  # the key of symbols()'s references that holds the object symbols: no symbol has the empty name


def symbols(path, refs=None):
    """{symbol: digest} of GCC's assembly for one translation unit: the instructions and data after each global label,
    normalized as the module docstring says. `refs`, a dictionary, receives per symbol the symbols its lines name, and
    under OBJECTS the symbols that are data."""
    consts, digest = {}, None
    with open(path) as lines:
        for line in lines:
            if (m := re.match(r'(\S+):', line)) and CONST.fullmatch(m[1]):
                digest = consts[m[1]] = hashlib.sha1()
            elif digest and not ENDS.match(line):
                digest.update(line.encode())
            else:
                digest = None
    found, current, ids, tail, constant = {}, '', {}, [], False
    named = lambda s: 'C' + consts[s].hexdigest()[:16] if s in consts else s  # a numbered constant by its content

    def flush(keep):
        while len(tail) > keep:
            found.setdefault(current, hashlib.sha1()).update((tail.pop(0) + '\n').encode())
    with open(path) as lines:
        for line in lines:
            if m := re.match(r'([A-Za-z_$][\w$.]*):', line):
                flush(0)
                current, ids, constant = named(m[1]), {}, False
                found.setdefault(current, hashlib.sha1())
                continue
            if line.startswith('.LC'):
                constant = True  # its content travels with each reference
                continue
            if constant and not ENDS.match(line):
                continue
            constant = False
            if m := DATA.match(line):
                if refs is not None:
                    refs.setdefault(OBJECTS, set()).add(named(m[1]))
                if m[0].lstrip().startswith('.comm'):
                    found.setdefault(m[1], hashlib.sha1()).update(line.split(',', 1)[-1].encode())
                continue
            if FRAME.match(line):
                continue
            text = CONST.sub(lambda m: named(m[0]), line.strip())
            text = re.sub(r'\.L[A-Za-z]*\d+', lambda m: f'.L{ids.setdefault(m[0], len(ids))}', text)
            if re.match(r'call\s+__assert_fail\b', text):
                for k in range(len(tail) - 1, -1, -1):
                    if re.fullmatch(r'movl\s+\$\d+, %edx', tail[k]):
                        tail[k] = 'movl $LINE, %edx'
                        break
            if refs is not None:
                refs.setdefault(current, set()).update(NAMED.findall(text.partition('\t')[2] or text.partition(' ')[2]))
            tail.append(text)
            flush(6)
    flush(0)
    if refs is not None:
        for name in list(refs):
            refs[name] = {t for t in refs[name] if t in found and t != name}
        refs.setdefault(OBJECTS, set())
    return {name: h.hexdigest() for name, h in found.items()}


def differing(a, rig, compiler, tmp, refs=None):
    """{symbol: [builds]} for the symbols whose code differs between the 01-Core headers of --since and the working tree in
    the judged builds, and the symbols per build; `refs[build]` receives the working tree's references (symbols)."""
    cxx = shlex.split(compiler)
    builds = {b: f for b, f in (FLAGS | GATE).items() if b != 'layout'}
    since = Path(a.since).resolve() if Path(a.since).is_dir() else tmp / 'since'
    if since == tmp / 'since':
        export(a.since, since)
    builder, found = Builder(cxx, tmp, failure=Failure), {}

    label = lambda name, build: f'assembly {name} {compiler} {build}'
    mb = {build: build_mb(a, builder, label('work', build), rig, compiler, build, 'assembly') for build in builds}
    builder.keys.update({label('since', build): builder.keys[label('work', build)] for build in builds})

    def one(name, inc, build):
        out = tmp / f'{name}-{build}.s'
        builder.compile_unit(label(name, build), ['-std=gnu++20', *builds[build], '-S', f'-fmacro-prefix-map={inc}={CORE}', '-I', str(inc), '-I', str(ROOT / CORE),
                                                                       '-I', str(Path(__file__).resolve().parent)], rig, out, a.timeout, mb[build])
        found[(name, build)] = symbols(out, refs.setdefault(build, {}) if refs is not None and name == 'work' else None)
        out.unlink()
    builder.concurrently([(0 if builder.outside(mb[build]) else mb[build], functools.partial(one, name, inc, build)) for build in builds for name, inc in (('since', since), ('work', ROOT / CORE))])
    differ, count = {}, {}
    for build in builds:
        old, new = found[('since', build)], found[('work', build)]
        count[build] = len(new)
        for s in old.keys() | new.keys():
            if old.get(s) != new.get(s):
                differ.setdefault(s, []).append(build)
    return differ, count


def roots(binary, timeout):
    """{row: symbol}: the function that holds each row's timed code, from the rig's `--where` listing and the symbol table."""
    table = sorted((int(address, 16), name, kind) for address, kind, name in (l.split(None, 2) for l in subprocess.run(
        ['nm', '--defined-only', str(binary)], capture_output=True, text=True, check=True).stdout.splitlines() if len(l.split(None, 2)) == 3))
    start = next((address for address, name, _ in table if name == '__executable_start'), None)
    r = subprocess.run([str(binary), '--where'], capture_output=True, text=True, timeout=timeout)
    if r.returncode or start is None:
        raise Failure(f'{binary.name} --where: exit {r.returncode}; the rig must use the Rows of 00-perf.hpp\n{r.stderr[-300:]}')
    code, found = [(address, name) for address, name, kind in table if kind in 'tTwW'], {}
    for line in r.stdout.splitlines():
        kind, row, offset = line.split('|')
        found[f'{kind}|{row}'] = code[max(bisect.bisect_right(code, (start + int(offset), '\x7f')) - 1, 0)][1]
    return found


def affected(root, refs, differ):
    """(rows whose code differs, the symbols that make every row count): a row counts when a differing symbol can be reached
    from its root or can reach it (its caller prepares its state), and when its code reaches an object a differing symbol
    reaches (state the one may write and the other read: setMod and a product). A differing symbol with neither relation
    to any row, such as a static initializer, may change what every row reads, so then all rows count. A `.cold` part
    belongs to its function."""
    node = lambda name: COLD.sub('', name)
    down, up = {}, {}
    for name, named in refs.items():
        if name == OBJECTS:
            continue
        for other in named:
            if node(name) != node(other):
                down.setdefault(node(name), set()).add(node(other))
                up.setdefault(node(other), set()).add(node(name))

    def reach(start, edges):
        seen, todo = set(start), list(start)
        while todo:
            for other in edges.get(todo.pop(), ()):
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        return seen
    changed, starts = {node(s) for s in differ}, {node(s) for s in root.values()}
    stray = sorted(changed - reach(starts, down) - reach(starts, up))
    hit = reach(changed, up) | reach(changed, down)
    hit |= reach(hit & refs.get(OBJECTS, set()), up)
    return {row for row, s in root.items() if stray or node(s) in hit}, stray


def changed(a):
    """Print the symbols whose compiled code differs between the headers of --since and the working tree."""
    rig, compiler = a.rig.resolve(), a.compilers.split(',')[0]
    if shutil.which(shlex.split(compiler)[0]) is None:
        raise Failure(f'missing tool: {compiler} (/setup-check prints the install commands)')
    with tempfile.TemporaryDirectory(prefix='cp-compare-') as directory:
        differ, count = differing(a, rig, compiler, Path(directory))
    for build, n in count.items():
        print(f'{compiler} {build}: {n} symbols, {sum(build in b for b in differ.values())} differ')
    for name, s in sorted(zip(plain(sorted(differ)), sorted(differ))):
        print(f'  {name} [{" ".join(differ[s])}]')
    print(f'changed: {len(differ)} symbols since {a.since}, header blobs ' + ' '.join(f'{n} {git("hash-object", str(ROOT / CORE / n)).strip()[:12]}' for n in closure(rig, ROOT / CORE)))


NUMBERED = re.compile(r'\.(?:LC|Lubsan_data|Lubsan_type|LASANLOC|LASAN)\d+(?!\w)')  # data labels GCC numbers in order of emission
NUMBERED_DEF = re.compile(r'(\.(?:LC|Lubsan_data|Lubsan_type|LASANLOC|LASAN)\d+):')
ANON = re.compile(r'(\._anon_|\.LASANPC)\d+')  # the number of a closure type in a sanitizer's type name, and of a function in ASan's frame records
NEXT = re.compile(r'\s*\.(?:type|size)\s+\.L')  # the header of the next numbered record, which GCC writes before its label: none of this one's content
ALIGN, HEADER = re.compile(r'\s*\.align\s+(\d+)'), re.compile(r'\s*\.(?:type|size|globl|weak|hidden|local)\s')  # the alignment of data, and what may stand between it and its label
DATUM = re.compile(r'(?:\.(?:LC|Lubsan_data|Lubsan_type|LASANLOC)\d+|[A-Za-z_$][\w$.]*):')  # a data label whose alignment counts: all but ASan's table
FRAMES = re.compile(r'\b\d+ ([^\s:"]+):\d+')  # a variable in an ASan frame description: the length of `name:line`, the name and its line
JOIN = re.compile(r'\.ascii(\s+)"((?:[^"\\\x00]|\\.)*)"\x00\s*\.(ascii|string)\s+"')  # a description GCC splits over several literals


def aligned(lines):
    """The lines with each `.align` below the data label it belongs to, as `.balign`, which symbols() counts: above the label
    it would end the content of the constant before."""
    out, held = [], None
    for l in lines:
        if m := ALIGN.match(l):
            held = m[1]
            continue
        out.append(l)
        if held and DATUM.match(l):
            out.append(f'\t.balign\t{held}')
        held = held if HEADER.match(l) else None
    return out


def normalized(text, sanitized):
    """GCC's assembly of one unit without what moving declarations changes beyond symbols()'s normalization (C03, access
    move of 2026-12-12): every numbered data label (.LC, .Lubsan_data, .Lubsan_type, .LASANLOC, .LASAN) stands for its
    content, the line and column words of UBSan's and ASan's location records count as 0, ASan's frame descriptions lose
    each variable's line (and the length written before it) after their literals are joined, the number of a closure type
    and of ASan's function records goes, with the padding after such a type's name and the two sizes of its record in
    ASan's table of globals (C03, 2026-12-23: `._anon_999` became `._anon_1000`), a record's content ends before the next
    record's header, the alignment of data counts with its own label (`aligned`; SUP51, 2026-12-26: two float constants of one
    section in the other order), and ASan's table of globals counts as a set of records."""
    lines = aligned([ANON.sub(r'\1', l) for l in text.split('\n') if not re.match(r'# \d+ "[^"]*"( \d+)*$', l)])
    body, span, i = {}, {}, 0
    while i < len(lines):
        if m := NUMBERED_DEF.match(lines[i]):
            j = i + 1
            while j < len(lines) and not ENDS.match(lines[j]):
                j += 1
            content = [l for l in lines[i + 1:j] if not NEXT.match(l)]
            if any('._anon_' in l for l in content):  # ASan pads a type's name by its length, which the number set
                content = [re.sub(r'(\.zero\s+)\d+', r'\g<1>0', l) for l in content]
            if m[1].startswith(('.Lubsan_data', '.LASANLOC')):
                content = [re.sub(r'(\.long\s+)\d+', r'\g<1>0', l) for l in content]
            elif sanitized:
                joined = '\x00'.join(content)
                while (k := JOIN.subn(r'.\3\1"\2', joined))[1]:
                    joined = k[0]
                joined, frames = FRAMES.subn(r'L \1:N', joined)
                content = [l for l in joined.split('\x00') if not (frames and l.startswith('\t.balign'))]  # GCC aligns a string from 32 bytes on, which the line's digits decide
            body[m[1]], span[i], i = content, j, j
        else:
            i += 1
    names, done = {}, {}

    def resolved(label, depth):
        if label not in done:
            c = [NUMBERED.sub(lambda m: name(m[0], depth + 1), l) for l in body[label]]
            if re.match(r'\.LASAN\d', label) and len(c) % 8 == 0:  # ASan's table of globals: records of eight words in emission order
                for k in range(0, len(c), 8):  # a type's name with a closure number: the record's two sizes follow the number's length
                    if (m := NUMBERED.search(body[label][k])) and any('._anon_' in l for l in body.get(m[0], ())):
                        c[k + 1:k + 3] = [re.sub(r'\d+$', '0', l) for l in c[k + 1:k + 3]]
                c = [l for r in sorted(c[k:k + 8] for k in range(0, len(c), 8)) for l in r]
            done[label] = c
        return done[label]

    def name(label, depth=0):
        if label not in names:
            if label not in body or depth > 50:
                return label
            names[label] = '.LC' + str(int(hashlib.sha1('\n'.join(resolved(label, depth)).encode()).hexdigest()[:15], 16))
        return names[label]
    out, i = [], 0
    while i < len(lines):
        if m := NUMBERED_DEF.match(lines[i]):
            out += [name(m[1]) + ':', *resolved(m[1], 0)]
            i = span[i]
        else:
            out.append(NUMBERED.sub(lambda m: name(m[0]), lines[i]))
            i += 1
    return '\n'.join(out) + '\n'


VALUED = {'-o', '-I', '-isystem', '-iquote', '-idirafter', '-include', '-imacros', '-x', '-MF', '-MT', '-MQ', '-L', '-Xlinker',
          '-Xassembler', '-Xpreprocessor', '-D', '-U', '-e', '-T', '-u', '-z', '--param', '-aux-info'}  # options whose value is the next word
QUERY = {'-E', '-M', '-MM', '-fsyntax-only', '-v', '--version', '-###', '-'}  # no code: passed to the compiler as they are
LINK = ('-l', '-L', '-Wl,', '-fuse-ld=')  # link options, left out of the assembly compile with -rdynamic and -s
STUB = '#!/bin/sh\n# 06-compare.py same: a build that is compared, not run\nexit 0\n'
UNIT = re.compile(r'[^-].*\.(?:cpp|cc|cxx|c\+\+|C|c|ii|i)')


def cxx(args):
    """`06-compare.py cxx ARGS`, the compiler of a tester under `same`: a query (no source, or -E, -fsyntax-only, a
    version or -print-* option) runs CP_SAME_CXX as it is; a compile writes each source's assembly without debug and link
    options, records its per-symbol digests under CP_SAME_OUT, and writes the object (-c, empty) or the program (STUB) the
    tester expects; a failing compile records its status and exits with the compiler's code."""
    real, record, tmp, tree = shlex.split(os.environ['CP_SAME_CXX']), Path(os.environ['CP_SAME_OUT']), os.environ['CP_SAME_TMP'], os.environ.get('CP_SAME_TREE', '')
    alone = ['-fno-inline'] if os.environ.get('CP_SAME_NOINLINE') == '1' else []  # --printing: each function its own symbol
    if any(a in QUERY or a.startswith(('-print-', '-dump')) for a in args):
        os.execvp(real[0], real + args)
    mask = lambda text: re.sub(re.escape(tmp) + r'/[^/\s"]+', '<tmp>', text)
    sources, options, output, compile_only, k = [], [], None, '-c' in args, 0
    while k < len(args):
        a = args[k]
        if a in VALUED and k + 1 < len(args):
            output = args[k + 1] if a == '-o' else output
            options += [a, args[k + 1]] if a not in ('-o', '-L', '-Xlinker') else []
            k += 2
            continue
        if UNIT.fullmatch(a):
            sources.append(a)
        elif not (a in ('-c', '-s', '-rdynamic') or a.startswith(('-g', *LINK)) or a.endswith(('.o', '.a', '.so'))):
            options.append(a)
        k += 1
    if not sources and not output:
        os.execvp(real[0], real + args)
    for source in sources:
        out = record / f'{os.getpid()}-{time.monotonic_ns()}'
        r = subprocess.run([*real, *options, *alone, '-S', source, '-o', str(out.with_suffix('.s'))], capture_output=True, text=True)
        key = json.dumps([mask(os.getcwd()), mask(source), [mask(o) for o in options]])
        shown = [o for o in options if o.startswith('-') and not o.startswith(('-I', '-W', '-std', '-i', '-fmacro-prefix-map', '-ffile-prefix-map'))]
        found, refs = {}, {}
        if r.returncode == 0:
            text = mask(out.with_suffix('.s').read_text(errors='replace'))
            out.with_suffix('.n').write_text(normalized(text, any(o.startswith('-fsanitize') for o in options)))
            out.with_suffix('.s').unlink()
            refs = {}
            found = symbols(out.with_suffix('.n'), refs)
            out.with_suffix('.n').unlink()
        named = os.path.relpath(os.path.abspath(source), tree) if tree and os.path.abspath(source).startswith(tree + os.sep) else mask(source)
        out.with_suffix('.json').write_text(json.dumps({'key': key, 'label': f'{named} {" ".join(shown)}', 'status': r.returncode, 'symbols': found,
                                                      'refs': {k: sorted(v) for k, v in refs.items() if k != OBJECTS and v}}))
        if r.returncode:
            sys.stderr.write(r.stdout + r.stderr)
            return r.returncode
    target = Path(output or (Path(sources[0]).stem + '.o' if compile_only and sources else 'a.out'))
    target.write_text('' if compile_only else STUB)
    target.chmod(0o755)
    return 0


HARNESS = r'''import runpy, sys
from pathlib import Path
script = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(script.parent), str(next(p for p in script.parents if (p / "_00_cpp_test_runner.py").is_file()))]
import _00_cpp_test_runner as runner
runner._ccache_prefix = lambda compiler: ()  # every compile reaches the compiler: a cached object would hide its assembly
plain = runner.Builder.concurrently
def alone(job):
    def run():
        try:
            job()
        except Exception as error:  # a check of a program that prints nothing: the job's later builds are lost, the other jobs go on
            print(f"SAME job ended: {type(error).__name__}: {str(error).strip().splitlines()[0][:200] if str(error).strip() else ''}", flush=True)
    return run
runner.Builder.concurrently = lambda self, jobs: plain(self, [(need, alone(job), *rest) for need, job, *rest in jobs])
sys.argv = [str(script), *sys.argv[2:]]
runpy.run_path(str(script), run_name="__main__")
'''


def same_builds(tree, script, args, compiler, record, label, alone=False):
    """Run `script` (a path under the tree copy) with `args` under HARNESS, every compile through `cxx` into `record`;
    returns (exit code, its last lines)."""
    tmp = tree.parent / 'tmp'
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    record.mkdir()
    wrapper = tree.parent / 'cxx'
    wrapper.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(Path(__file__).resolve()))} cxx "$@"\n')
    wrapper.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k not in ('CP_TEST_FAIL_FAST', 'CP_TEST_TRACE', 'CP_TEST_FIRST')}
    env.update(CXX=str(wrapper), CP_SAME_CXX=compiler, CP_SAME_OUT=str(record), CP_SAME_TMP=str(tmp), CP_SAME_TREE=str(tree), TMPDIR=str(tmp), CP_TEST_CACHE='0',
               CCACHE_DISABLE='1', CP_MEMORY_CAPPED=os.environ.get('CP_MEMORY_CAPPED') or 'none', CP_SAME_NOINLINE='1' if alone else '0')
    print(f'{label}: {script.relative_to(tree)} {shlex.join(args)}', flush=True)
    r = subprocess.run([sys.executable, '-c', HARNESS, str(script), *args], cwd=tree, env=env, capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    return r.returncode, lines[-3:]


def same_records(record):
    """{key: [(status, symbols, label), ...]} of a `cxx` record directory."""
    found = {}
    for f in sorted(record.glob('*.json')):
        item = json.loads(f.read_text())
        found.setdefault(item['key'], []).append((item['status'], item['symbols'], item['label'], item.get('refs', {})))
    return found


PRINTING = re.compile(r'\boperator<<.*ostream|\bdebugView\b')  # a demangled printing function (03-cpp.md, Printing)


def printing(names, refs):
    """The symbols of names that are printing code: a stream operator<< or a debugView hook (their parts and lambdas
    included), or a function every caller of which (refs: symbol -> the symbols it names, of both sides) is printing code."""
    callers = {}
    for side in refs:
        for f, called in side.items():
            for c in called:
                callers.setdefault(c, set()).add(f)
    shown, todo = {}, set(names)
    while todo - shown.keys():  # demangle the names and every caller of theirs, transitively
        batch = sorted(todo - shown.keys())
        shown.update(zip(batch, plain(batch)))
        todo |= {c for n in batch for c in callers.get(n, ())}
    found, grew = {n for n, d in shown.items() if PRINTING.search(d)}, True
    while grew:
        more = {n for n in shown if n not in found and callers.get(n) and callers[n] <= found}
        found, grew = found | more, bool(more)
    return found & set(names)


def same_lines(base, work, top, allow=False):
    """(lines, builds, differing builds, functions, printing functions): one line per build, IDENTICAL with its function
    count, PRINTING when (allow) every differing function is printing code (printing()) and a key's repeated builds agree on
    each side, or DIFFER with the functions whose
    code differs (or a build made on one side only, or failing on one), from two `same_records`."""
    lines, functions, bad, shown = [], 0, 0, 0
    for key in sorted(base.keys() | work.keys(), key=lambda k: (work.get(k) or base.get(k))[0][2]):
        b, w = base.get(key, []), work.get(key, [])
        label = (w or b)[0][2]
        state = lambda items: sorted((s, json.dumps(d, sort_keys=True)) for s, d, *_ in items)
        if state(b) == state(w):  # a compile failing alike on both sides is a rejection a tester checks: no code to compare
            functions += len(w[0][1])
            failed = sorted({s for s, *_ in w if s})
            lines.append(f'IDENTICAL {label}: ' + (f'the compile fails on both sides (exit {",".join(map(str, failed))})' if failed else f'{len(w[0][1])} functions')
                         + (f', {len(w)} builds' if len(w) > 1 else ''))
            continue
        if len(b) != len(w) or {s for s, *_ in b} != {s for s, *_ in w} or any(s for s, *_ in w):  # counts or exits differ
            bad += 1
            lines.append(f'DIFFER {label}: built {len(b)} times on base (exit {",".join(str(s) for s, *_ in b) or "-"}), {len(w)} on work (exit {",".join(str(s) for s, *_ in w) or "-"})')
            continue
        old, new = b[0][1], w[0][1]
        names = sorted(n for n in old.keys() | new.keys() if old.get(n) != new.get(n))
        uniform = all(x[1] == side[0][1] for side in (b, w) for x in side)  # repeated builds of one key alike: the first stands for all
        if allow and uniform and len(printing(names, [b[0][3], w[0][3]])) == len(names):
            functions, shown = functions + len(new) - len(names), shown + len(names)
            lines.append(f'PRINTING {label}: {len(names)} of {len(new)} functions differ, all printing code')
            continue
        bad += 1
        lines.append(f'DIFFER {label}: {len(names)} of {len(new)} functions')
        lines += [f'    {p[:300]}' + (' [base only]' if n not in new else ' [work only]' if n not in old else '') for p, n in zip(plain(names[:top]), names[:top])]
        lines += [f'    ... {len(names) - top} more'] if len(names) > top else []
    return lines, len(base.keys() | work.keys()), bad, functions, shown


def export_tree(ref, tree, folders):
    """Overlay the files git tracks under folders at ref onto tree (git archive); returns nothing."""
    archive = subprocess.run(['git', 'archive', '--format=tar', ref, '--', *folders], cwd=ROOT, capture_output=True)
    if archive.returncode:
        raise Failure(f'git archive {ref}: {archive.stderr.decode(errors="replace").strip()}')
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as files:
        for m in files.getmembers():  # a copy keeps a read-only file's mode
            if m.isfile():
                (tree / m.name).unlink(missing_ok=True)
        files.extractall(tree, filter='data')


def blocks_moved(base, path):
    """_00_layout.moved between a header at a git ref and in the working tree; a file on one side only is a finding."""
    import _00_layout  # here: it reads folder 98, which the tree of `same` leaves out
    old = subprocess.run(['git', 'show', f'{base}:{path.relative_to(ROOT).as_posix()}'], cwd=ROOT, capture_output=True, text=True)
    if old.returncode or not path.is_file():
        return [] if old.returncode and not path.is_file() else ['on one side only']
    return _00_layout.moved(old.stdout, path.read_text())


def same(a):
    """Compare every build of the header's tester and the rig's judged builds between --base and the working tree; with
    --printing, the tester of --base on both sides, printing code allowed to differ."""
    header = Path(a.header) if Path(a.header).is_absolute() else ROOT / a.header
    stem, folder = header.stem, header.parent.name
    tester = ROOT / (a.tester or f'96-Local Testing/{folder}/{stem}_tester.py')
    rig = None if a.rig == 'none' else Path(a.rig).resolve() if a.rig else ROOT / f'96-Local Testing/{CORE}/{stem}_compare.cpp'
    compiler = a.compilers.split(',')[0]
    if shutil.which(shlex.split(compiler)[0]) is None:
        raise Failure(f'missing tool: {compiler} (/setup-check prints the install commands)')
    scripts = [tester, *(ROOT / s for s in a.also)]
    given = Path(a.base).is_dir()
    form = header.with_name(f'{stem}_lite.hpp')
    if not header.is_file() or header.parent.parent != ROOT or not re.match(r'0[1-7]-', folder) or any(not s.is_file() or not s.is_relative_to(ROOT) for s in scripts):
        raise Failure(f'same {a.header}: needs a library header and its tester ({", ".join(str(s.relative_to(ROOT)) if s.is_relative_to(ROOT) else str(s) for s in scripts)})')
    if given and (folder != CORE or a.printing):
        raise Failure('same: a directory --base holds 01-Core headers, for an 01-Core header without --printing; give a git ref')
    if a.moved and (given or a.printing):
        raise Failure('same --moved: give a git ref as --base, without --printing')
    if a.rig not in (None, 'none') and not rig.is_file():
        raise Failure(f'same: no rig {a.rig}')
    if a.moved:
        found = [f'{f.name}: {x}' for f in (header, form) for x in blocks_moved(a.base, f)]
        print('\n'.join([f'moved: DIFFERENT, {len(found)} findings against {a.base}', *(f'    {x}' for x in found)] if found else
                        [f'moved: the same blocks as {a.base}']), flush=True)
        if found:
            return 1
    rig = rig if rig and rig.is_file() and folder == CORE else None
    version = subprocess.run([*shlex.split(compiler), '-dumpfullversion'], capture_output=True, text=True).stdout.strip()
    folders = [d.name for d in ROOT.iterdir() if d.is_dir() and re.match(r'0[1-7]-', d.name)]
    with tempfile.TemporaryDirectory(prefix='cp-compare-same-') as directory:
        tmp = Path(directory)
        tree = tmp / 'tree'
        base_dir = Path(a.base).resolve() if given else tmp / 'base'
        for name in git('ls-files', '-z', '-co', '--exclude-standard', '--', *folders, '96-Local Testing').split('\0'):
            if name and (ROOT / name).is_file():
                (tree / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, tree / name)
        if a.printing:  # the base's tester on both sides: it compiles against both headers, the work tester's new printing test against one
            export_tree(a.base, tree, ['96-Local Testing'])
        commit = str(base_dir) if given else git('rev-parse', a.base).strip()[:12]
        print(f'same {header.relative_to(ROOT)}: base {commit}, {compiler} {version}, {len(scripts)} scripts' + (', tester of the base, -fno-inline, printing allowed' if a.printing else '')
              + (f', rig {rig.relative_to(ROOT) if rig.is_relative_to(ROOT) else rig}' if rig else ', no rig'), flush=True)
        ended, records = [], {}
        for side in ('work', 'base'):  # the same tree path on both sides: paths in the code are equal
            if side == 'base':
                if given:
                    for h in base_dir.glob('*.hpp'):
                        shutil.copy2(h, tree / CORE / h.name)
                else:
                    export_tree(a.base, tree, folders)
            for k, script in enumerate(scripts):
                code, last = same_builds(tree, tree / script.relative_to(ROOT), ['--mode', a.mode] if k == 0 else [], compiler, tmp / f'{side}-{k}', f'{side} side', a.printing)
                if code:
                    ended.append(f'NOTE {script.name} ended with exit {code} on {side}: builds after its last line are not compared\n' + ''.join(f'| {l[:300]}\n' for l in last))
            records[side] = {f'{k} {key}': v for k in range(len(scripts)) for key, v in same_records(tmp / f'{side}-{k}').items()}
        lines, builds, bad, functions, shown = same_lines(records['base'], records['work'], a.top, a.printing)
        if rig:
            a.since = str(base_dir) if given else a.base
            (tmp / 'rig').mkdir()
            differ, count = differing(a, rig, compiler, tmp / 'rig')
            for build, n in count.items():
                names = sorted(s for s, where in differ.items() if build in where)
                builds, bad, functions = builds + 1, bad + bool(names), functions + n * (not names)
                lines.append(f'{"DIFFER" if names else "IDENTICAL"} rig {build}: ' + (f'{len(names)} of {n} functions' if names else f'{n} functions'))
                lines += [f'    {p[:300]}' for p in plain(names[:a.top])] + ([f'    ... {len(names) - a.top} more'] if len(names) > a.top else [])
    print('\n'.join(lines + ended), flush=True)
    blobs = ' '.join(f'{n} {git("hash-object", str(ROOT / CORE / n)).strip()[:12]}' for n in sorted({*closure(header, ROOT / CORE), header.name})) if folder == CORE else ''
    own = git('hash-object', str(header)).strip()[:12]
    verdict = 'DIFFERENT' if bad else 'INCOMPLETE' if ended or not builds else 'PRINTING ONLY' if shown else 'IDENTICAL'
    print(f'same: {verdict}, {bad} of {builds} builds differ, {functions} functions identical, {shown} printing functions differ, {compiler} {version}, base {commit}, '
          f'header blob {own}' + (f', header blobs {blobs}' if blobs else ''))
    if verdict in ('IDENTICAL', 'PRINTING ONLY') and not given:
        for kind, f in (('header', header), ('lite', form)):
            was = subprocess.run(['git', 'rev-parse', '--verify', '--quiet', f'{a.base}:{f.relative_to(ROOT).as_posix()}'], cwd=ROOT, capture_output=True, text=True).stdout[:12]
            if was and f.is_file() and (kind == 'header' or not a.printing):
                print(f'Machine code ({datetime.date.today().isoformat()}, {kind} blob `{git("hash-object", str(f)).strip()[:12]}`, base blob `{was}`): {verdict.lower()} against {commit}, {builds} builds, '
                      f'{functions} functions identical, {shown} printing functions differ, {compiler} {version}{" -fno-inline" if a.printing else ""}')
    return 1 if verdict not in ('IDENTICAL', 'PRINTING ONLY') else 0


def tokens(a):
    """Compare the comment-stripped tokens of a file with those of a base (a git ref, default HEAD, or a file)."""
    path = Path(a.file) if Path(a.file).is_absolute() else Path.cwd() / a.file
    if not path.is_file():
        raise Failure(f'tokens: no file {a.file}')
    old = Path(a.base).read_text(errors='replace') if Path(a.base).is_file() else git('show', f'{a.base}:{path.resolve().relative_to(ROOT).as_posix()}')
    x, y = cpp_tokens(old), cpp_tokens(path.read_text(errors='replace'))
    if [t for t, *_ in x] == [t for t, *_ in y]:
        print(f'tokens: IDENTICAL {a.file} against {a.base}, {len(y)} tokens')
        return 0
    i = next((k for k, (p, q) in enumerate(zip(x, y)) if p[0] != q[0]), min(len(x), len(y)))
    at = lambda s: f'line {s[i][1]}' if i < len(s) else 'the end'
    print(f'tokens: DIFFER {a.file} against {a.base} at token {i}, base {at(x)} / new {at(y)}: base {[t for t, *_ in x[max(0, i - 5):i + 5]]} / new {[t for t, *_ in y[max(0, i - 5):i + 5]]}')
    return 1


def plain(names):
    """The readable forms of mangled names, by c++filt where installed."""
    return subprocess.run(['c++filt'], input='\n'.join(names), capture_output=True, text=True).stdout.split('\n') if shutil.which('c++filt') and names else names


def cpu_model():
    try:
        return next(l.split(':', 1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    except (OSError, StopIteration):
        return platform.processor() or 'unknown'


def builds_of(gate, seeds=()):
    """{build: flags}: the scalar, ISA and layout builds, or for a gate the scalar, ISA and native builds (no layout build,
    user decision 2026-12-02), and with seeds each judged build again per seed, linked by ld.lld with its function
    sections shuffled (05-testing.md, Benchmarks: rule out layout effects)."""
    builds = {b: f for b, f in FLAGS.items() if b != 'layout'} | GATE if gate else dict(FLAGS)
    return builds | {f'{b}{SHUFFLE}{seed}': [*f, '-ffunction-sections', '-fuse-ld=lld', f'-Wl,--shuffle-sections=*={seed}']
                     for b, f in builds.items() if b != 'layout' for seed in seeds}


def run(a):
    rig = a.rig.resolve()
    compilers = [c for c in a.compilers.split(',') if c]
    missing = [c for c in compilers if shutil.which(shlex.split(c)[0]) is None]
    if missing or shutil.which('taskset') is None:
        raise Failure('missing tool: ' + ', '.join(missing + ([] if shutil.which('taskset') else ['taskset'])) + ' (/setup-check prints the install commands)')
    if a.since and (not a.gate or a.filter or a.only and 'work' not in a.only.split(',')):
        raise Failure('--since chooses the rows itself for a gate and needs the side work: with --gate, no --filter, no --only without work')
    if not a.gate:
        compilers = compilers[:1]
    passes, recheck = a.passes or (2 if a.gate else 3), 0
    seeds = list(range(1, a.shuffle + 1))
    if seeds and shutil.which('ld.lld') is None:
        print('SKIP shuffled links: ld.lld not found (/setup-check prints the install command)', flush=True)
        seeds = []
    out = a.out or rig.with_suffix('.json')
    with tempfile.TemporaryDirectory(prefix='cp-compare-') as directory:
        tmp = Path(directory)
        commit = export(a.base, tmp / 'base')
        sides = parse_sides(a.side, tmp / 'base')
        if a.only:
            sides = [s for s in sides if s[0] in a.only.split(',')]
        binaries, versions = {}, {}
        for k, compiler in enumerate(compilers):
            cxx = shlex.split(compiler)
            versions[compiler] = subprocess.run([*cxx, '-dumpfullversion'], capture_output=True, text=True).stdout.strip()
            builder, jobs = Builder(cxx, tmp, failure=Failure), []
            for build, flags in builds_of(a.gate, seeds if k == 0 else []).items():
                if k and build != 'scalar':
                    continue
                for name, inc, macros in sides:
                    binary = tmp / f'{name}-{k}-{build}'
                    binaries[(name, f'{compiler} {build}')] = binary
                    label = f'build {name} {compiler} {build}'
                    jobs.append((binary.name, label, ['-std=gnu++20', *flags, *macros, '-I', str(inc), '-I', str(ROOT / CORE),
                                                                                   '-I', str(Path(__file__).resolve().parent)], [rig], binary, a.timeout, build_mb(a, builder, label, rig, compiler, build)))
            builder.build_all(jobs)
            for job in jobs:
                ready(job[4])
            print(f'built {len(jobs)} binaries with {compiler} {versions[compiler]}', flush=True)
        rel = lambda p: str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
        conditions = {'rig': rel(rig), 'rig_blob': git('hash-object', str(rig)).strip(), 'base': commit,
                      'headers': {n: git('hash-object', str(ROOT / CORE / n)).strip() for n in closure(rig, ROOT / CORE)},
                      'compilers': versions, 'cpu': cpu_model(), 'passes': passes, 'filter': a.filter, 'core': a.core,
                      'sides': {n: [rel(d) if n != 'base' else a.base, m] for n, d, m in sides}, 'shuffle': seeds}
        filters, since = [a.filter], a.since
        if a.since:
            refs, rows, stray = {}, set(), []
            (tmp / 'assembly').mkdir()
            differ, count = differing(a, rig, compilers[0], tmp / 'assembly', refs)
            for build in count:
                found, loose = affected(roots(binaries[('work', f'{compilers[0]} {build}')], a.timeout), refs[build], [s for s, where in differ.items() if build in where])
                rows, stray = rows | found, stray + [s for s in loose if s not in stray]
            print(f'since {a.since}: {len(differ)} symbols differ, {len(rows)} rows run their code' + (f'; every row counts, since no row reaches or follows {", ".join(plain(stray)[:5])}: the full gate runs' if stray else ''), flush=True)
            if not rows:  # nothing to time: the line alone, which keeps the record of the gate before it current (gaps.py)
                print(comparison_line({'date': datetime.date.today().isoformat(), **conditions, 'passes': 0, 'since': a.since}, 0, 0, a.loss))
                return
            if stray:
                since = None  # every row in one process per binary, as the full gate times them
            else:
                filters = filters_of(rows)
        blobs = {n: {h: git('hash-object', str(d / h)).strip() for h in closure(rig, d)} for n, d, m in sides}
        progress = Progress(out.with_name(out.name + '.part'), json.loads(json.dumps([conditions, blobs, a.gate, a.recheck, a.against, filters, 'third pass: whole binaries'])))
        try:
            with _00_memory_gate.held(0, f'{rig.name} counters', sys.stdout, exclusive=True):  # timed alone (05-testing.md, Benchmarks)
                best, sums, again, trace, rerun = {k: {} for k in binaries}, {}, set(), {}, []
                for k, row_filter in enumerate(filters):
                    measure(binaries, passes, a.core, row_filter, a.timeout, best, sums, progress, f'pass {k}', again, trace)
                if a.gate and a.recheck > 0:  # the third pass: each binary of a build with a slower row runs again whole, every row under the history of the first two
                    rerun, _ = slower(best, a.against, a.recheck)
                    for k, row_filter in enumerate(filters if rerun else []):
                        measure({key: b for key, b in binaries.items() if key[1] in rerun}, 1, a.core, row_filter, a.timeout, best, sums, progress, f'recheck {k}', again, trace)
                    recheck = len(best[next(key for key in binaries if key[1] in rerun)]) if rerun else 0
                for turn in range(8):  # rows a suspend disturbed, until a turn passes without one
                    rows, again = again, set()
                    if not rows:
                        break
                    for k, row_filter in enumerate(filters_of(rows)):
                        measure(binaries, 1, a.core, row_filter, a.timeout, best, sums, progress, f'suspend {turn} {k} {len(rows)}', again, trace)
                if again:
                    raise Failure(f'{len(again)} rows were timed across a suspend in each of 8 turns: keep the machine awake and run the command again')
        except BaseException:
            progress.close(False)
            raise
        progress.close(True)
    rows, cycles = {}, {}
    for (side, build), found in best.items():
        rows.setdefault(side, {})[build] = found
        cycles.setdefault(side, {})[build] = trace.get((side, build), {})
    log = {'conditions': {'date': datetime.date.today().isoformat(), **conditions, 'recheck': recheck, 'recheck_builds': rerun, **({'since': since} if since else {})},
           'rows': rows, 'cycles': cycles}
    out.write_text(json.dumps(log) + '\n')
    print('\n'.join(summary(log, a.against, a.loss, a.top)))
    print(f'log: {rel(out)}')


def triage(a):
    """Lines: the losing rows of a side as families, one per operation and class of type, largest loss first, and against
    --previous the rows that are new, gone and grown; with --headline the means the Mixed Rows rule compares."""
    data = json.loads(a.log.read_text())['rows']
    builds = [b for b in data[a.against] if judged(b)]
    ratio = lambda rows, r, k=0: [rows[a.side][b][r][k] / max(rows[a.against][b][r][k], 1e-9) for b in builds]
    cls = lambda r: (r.split('|')[1], re.match(r'[A-Z]*\d*', r.split('|')[0])[0] or r.split('|')[0])
    losing = lambda rows: {r: max(ratio(rows, r)) for r in rows[a.against][builds[0]] if r in rows[a.side][builds[0]] and max(ratio(rows, r)) > 1 + a.loss}
    now, total, families = losing(data), {}, {}
    for r in data[a.against][builds[0]]:
        total[cls(r)] = total.get(cls(r), 0) + 1
    for r in now:
        families.setdefault(cls(r), []).append(r)
    span = lambda values: ' '.join(f'{b.split()[-1]} {min(v[n] for v in values):.2f}-{max(v[n] for v in values):.2f}' for n, b in enumerate(builds))
    lines = [f'{a.side} against {a.against}: {len(now)} rows lose over {a.loss:.0%} in a judged build, in {len(families)} families of operation and class of type']
    for (op, kind), rows in sorted(families.items(), key=lambda f: (-max(now[r] for r in f[1]), f[0]))[:a.top]:
        cycles, counts = [ratio(data, r) for r in rows], [ratio(data, r, 1) for r in rows]
        lines.append(f'  {op} {kind}: {len(rows)} of {total[(op, kind)]} rows, cycles {span(cycles)}, instructions {span(counts)}, types {" ".join(sorted({r.split("|")[0] for r in rows}))}')
    if len(families) > a.top:
        lines.append(f'  ... {len(families) - a.top} more families')
    if a.previous:
        old = losing(json.loads(a.previous.read_text())['rows'])
        show = lambda rows: ', '.join(f'{r} {now.get(r, old.get(r)):.2f}' for r in sorted(rows, key=lambda r: -now.get(r, old.get(r)))[:a.top]) + (' ...' if len(rows) > a.top else '')
        for label, rows in (('new', now.keys() - old.keys()), ('gone', old.keys() - now.keys()), ('grown', {r for r in now.keys() & old.keys() if now[r] > old[r] + a.loss})):
            lines.append(f'  {label} against {a.previous.name} ({len(rows)})' + (': ' + show(rows) if rows else ''))
    if a.headline:
        moved = [r for r in data[a.against][builds[0]] if r in data[a.side][builds[0]]
                 and (any(abs(i - 1) > 0.003 for i in ratio(data, r, 1)) or all(c > 1 + a.loss for c in ratio(data, r)) or all(c < 1 - a.loss for c in ratio(data, r)))]
        groups = {}
        for r in moved:
            groups.setdefault((bool(re.search(a.headline, r.split('|')[1])), r.split('|')[1]), []).extend(ratio(data, r))
        mean = lambda head: gm([gm(v) for (h, _), v in groups.items() if h == head] or [1.0])
        lines.append(f'  changed rows ({len(moved)}: instructions differ by over 0.3% or cycles move over {a.loss:.0%} the same way in every judged build), each operation once: '
                     f'headline {mean(True):.3f} over {sum(h for h, _ in groups)} operations, remaining {mean(False):.3f} over {sum(not h for h, _ in groups)}')
    return lines


def options():
    """The command line: run or show."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    r = sub.add_parser('run')
    r.add_argument('rig', type=Path, help='the rig source, <NN-name>_compare.cpp beside the header\'s tester')
    r.add_argument('--base', default='HEAD', help='git ref of the previous header (default HEAD)')
    r.add_argument('--side', action='append', default=[], metavar='NAME=DIR[,MACRO...]', help='a further side: headers in DIR first, with -DMACRO')
    r.add_argument('--only', help='comma-separated sides to build and run (default: all)')
    r.add_argument('--gate', action='store_true', help='also a -march=native build and the scalar build on each further compiler (the finished header)')
    r.add_argument('--filter', default='', help='comma-separated substrings of "type row"')
    r.add_argument('--passes', type=int, help='passes over every row (default 3, with --gate 2)')
    r.add_argument('--recheck', type=float, default=0.02, help='with --gate: a third pass, running whole each binary of a build in which a row is this much slower than --against (default 0.02; 0: none)')
    r.add_argument('--core', type=int, default=min(5, (os.cpu_count() or 1) - 1), help='the CPU the binaries are pinned to')
    r.add_argument('--out', type=Path, help='log file (default: <rig stem>.json beside the rig); <log>.part holds an unfinished run, which the same command continues')
    r.add_argument('--since', help='time only the rows whose code differs from this header (a directory of 01-Core headers or a git ref), as changed lists it')
    r.add_argument('--shuffle', type=int, default=0, metavar='K', help='each judged build also linked by ld.lld with its function sections shuffled under seeds 1..K: layouts a row\'s loss must survive (SKIP without ld.lld)')
    s = sub.add_parser('show')
    s.add_argument('log', type=Path)
    t = sub.add_parser('triage')
    t.add_argument('log', type=Path)
    t.add_argument('--previous', type=Path, help='the log of the gate before: its losing rows are compared')
    t.add_argument('--side', default='work', help='the side examined (default work)')
    t.add_argument('--headline', help='regular expression of the headline operations (the evidence document lists them): prints the Mixed Rows means')
    c = sub.add_parser('changed')
    c.add_argument('rig', type=Path, help='the rig source')
    c.add_argument('--since', required=True, help='the header the last gate timed: a directory of 01-Core headers or a git ref')
    k = sub.add_parser('tokens')
    k.add_argument('file', help='the C++ file, such as 02-Data Structures/005-prefix_sum.hpp')
    k.add_argument('base', nargs='?', default='HEAD', help='a git ref (default HEAD) or a file')
    m = sub.add_parser('same')
    m.add_argument('header', help='the library header, such as 01-Core/07-modint.hpp')
    m.add_argument('--printing', action='store_true', help='the tester of --base (a git ref) on both sides, every compile with -fno-inline, printing code (stream <<, debugView and what only they call) allowed to differ')
    m.add_argument('--moved', action='store_true', help='first hold the header and its Lite form to the block check: only order, spacing, labels and comments may differ')
    m.add_argument('--base', default='HEAD', help='the previous header: a git ref (default HEAD) or a directory of 01-Core headers, laid over the working tree\'s')
    m.add_argument('--mode', default='full', help='the tester\'s mode (default full: its sanitized builds too)')
    m.add_argument('--tester', help='the tester, from the tree root (default 96-Local Testing/<folder>/<header stem>_tester.py)')
    m.add_argument('--rig', help=f'the rig (default 96-Local Testing/{CORE}/<header stem>_compare.cpp when it exists; none: no rig)')
    m.add_argument('--also', action='append', default=[], metavar='SCRIPT', help='a further script whose builds count, from the tree root, run without arguments (a benchmark driver)')
    m.add_argument('--top', type=int, default=40, help='differing functions listed per build')
    for p in (r, c, m):
        p.add_argument('--compilers', default=os.environ.get('CP_COMPARE_COMPILERS', COMPILERS), help=f'deciding compiler first (default {COMPILERS})')
        p.add_argument('--build-mb', type=int, help=f'expected peak of one build of the rig in MB, by which the memory gate admits it (default: its recorded peak and a margin, else {BUILD_MB}, the modint rig\'s)')
        p.add_argument('--timeout', type=int, default=1800, help='seconds per build and per binary run')
    for p in (r, s, t):
        p.add_argument('--against', default='base', help='the side the others are divided by (default base)')
        p.add_argument('--loss', type=float, default=0.03, help='a row this much slower is listed (default 0.03)')
        p.add_argument('--top', type=int, default=40, help='rows listed per group')
    return parser.parse_args()


def variant():
    """What a run's peak depends on, for its .run-stats.json key: the rig, the compilers and --gate (the builds run in
    scopes of their own, whatever the sides)."""
    a = options()
    if a.command == 'same':
        return f'same {a.header} --compilers {a.compilers} --mode {a.mode}{" --printing" if a.printing else ""}{" --moved" if a.moved else ""}'
    rig = a.rig.resolve()
    return f"{rig.relative_to(ROOT) if rig.is_relative_to(ROOT) else rig} --compilers {a.compilers}{' --gate' if getattr(a, 'gate', False) else ''}{' changed' if a.command == 'changed' else ''}"


def own():
    """What an unrecorded run reserves: OWN_MB, or None (its cap) when its builds stay inside the cap (Builder.outside())."""
    a = options()
    apart = (a.build_mb or BUILD_MB) >= HEAVY_MB and not fail_fast() and ' ' not in tempfile.gettempdir()
    return OWN_MB if apart else None


def main():
    a = options()
    try:
        if a.command == 'run':
            run(a)
        elif a.command == 'changed':
            changed(a)
        elif a.command == 'same':
            return same(a)
        elif a.command == 'tokens':
            return tokens(a)
        elif a.command == 'triage':
            print('\n'.join(triage(a)))
        else:
            print('\n'.join(summary(json.loads(a.log.read_text()), a.against, a.loss, a.top)))
    except Failure as error:
        print(f'FAIL {error}' + ('\nthe rig may have outgrown its recorded peak: give its size with --build-mb' if 'FAIL memory cap' in str(error) else ''))
        return 1
    return 0


if __name__ == '__main__':
    if sys.argv[1:2] == ['cxx']:  # the compiler of a tester under `same`: inside the tester's cap
        raise SystemExit(cxx(sys.argv[2:]))
    if sys.argv[1:2] == ['tokens']:  # reads two texts and builds nothing: no cap
        raise SystemExit(main())
    builds = sys.argv[1:2] in (['run'], ['changed'], ['same'])
    _00_memory_cap.ensure(mb=2 * BUILD_MB + 1024, own=own() if builds else None, need=None if builds else 0, variant=variant)  # the cap of a run whose builds stay inside (the gate or the scopes off: two at once, Builder admits by BUILD_MB); show and triage build nothing
    raise SystemExit(main())
