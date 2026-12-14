#!/usr/bin/env python3
"""A/B speed comparison of a Core full header against its previous version (05-testing.md, Benchmarks).

run <rig.cpp> builds the rig once per side and build and times the binaries interleaved on one pinned core with hardware
counters. A side is a set of 01-Core headers first on the include path: `base` is 01-Core at --base (a git ref, default
HEAD), `work` the working tree, and each --side NAME=DIR[,MACRO...] a directory of headers (a prototype) with macros.
The builds are the scalar, ISA and layout flag sets on the deciding compiler, the first of --compilers; with --gate the
scalar and ISA sets and an -O2 -march=native -mno-avx512f build on it, without the layout build (user decision 2026-12-02), and
the scalar set on each further compiler --compilers names (by default none, user decision 2026-11-30). A rig includes the header under test and `00-perf.hpp`, prints one line
`type|row|cycles|instructions|misses|checksum` per row and takes a comma-separated row filter. Each pass runs every
binary once; a row's value is its minimum cycles over the passes: three, or with --gate two over every row and a third
over the rows more than --recheck slower than --against in a build (user decision 2026-11-30: a disturbed measurement of
a side shows as a loss and is timed again). The passes hold the memory gate's exclusive
reservation (_00_memory_gate.py; user decision 2026-11-26): they wait until no other gated run runs, and other runs wait for
them, while the builds before them share the machine. A checksum that differs between passes or sides fails the run. The log goes to <rig stem>.json beside the rig (git-ignored).
Each row is written to <log>.part as it is timed: the same command continues a stopped run, and a row timed while the
machine was suspended is timed again at the end (Progress, gap; user decision 2026-12-02).
run --gate --since <directory or git ref> times only the rows whose code differs from that header: the symbols changed
lists, followed through the references between symbols to the function each row runs in, which the rig prints under the
filter `--where` (differing, roots, affected). When a differing symbol is tied to no row, every row counts: the run is then
the full gate, in one process per binary like it, and its `Comparison:` line a full gate's.
show <log.json> prints the summary of a recorded run again; triage <log.json> groups its losing rows into families of
operation and class of type and, with --previous, names the rows new, gone and grown since the gate before.
changed <rig.cpp> --since <directory or git ref> names what a gate after a round must time again (05-testing.md, Benchmarks,
Gate loop): it compiles the rig to assembly with the 01-Core headers of --since and of the working tree in the scalar, ISA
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
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_memory_cap
import _00_memory_gate
from _00_cpp_test_runner import Builder, ready

ROOT = Path(__file__).resolve().parents[1]
CORE = '01-Core'
FLAGS = {'scalar': ['-O2'], 'isa': ['-O2', '-mavx2', '-mbmi2', '-mfma'], 'layout': ['-O2', '-falign-functions=64', '-falign-loops=32']}
GATE = {'native': ['-O2', '-march=native', '-mno-avx512f']}  # with --gate on the deciding compiler: the judges' -march=native without AVX-512 (user decision 2026-11-30)
COMPILERS = 'g++-15'  # the deciding compiler (03-cpp.md, Toolchain and Judges): speed is measured on it alone (05-testing.md, Benchmarks)
BUILD_MB = 6800  # measured 2026-11-26: one -O2 build of the modint rig peaks at 6.4 GB (scalar) and 6.6 GB (ISA) on g++-15
LAYOUT = ' layout'  # the build that only tells code placement from a real difference: no judged build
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


def measure(binaries, passes, core, row_filter, timeout, best=None, sums=None, progress=None, label='pass', again=None):
    """{(side, build): {row: [cycles, instructions, misses]}} at the minimum-cycle pass; binaries run interleaved.
    `best` and `sums` (checksum per build and row) continue an earlier call over all or part of its rows. With `progress`
    each row is recorded as its line arrives under `label`, and a binary run it holds as finished is not run again.
    A row during which the machine was suspended is left out and its name added to `again`."""
    best, sums, seen = {k: {} for k in binaries} if best is None else best, {} if sums is None else sums, {k: set() for k in binaries}

    def fold(key, where, row, c, i, m, s):
        seen[key].add(row)
        if sums.setdefault((key[1], row), s) != s:
            raise Failure(f'checksum of {row} differs: {where} printed {s}, another run {sums[(key[1], row)]}')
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
    """Row filters, each within RECHECK bytes, naming the rows more than `bound` slower than side `against` in some build."""
    rows = {row for (side, build), found in best.items() if side != against
            for row, value in found.items() if value[0] > (1 + bound) * best[(against, build)][row][0]}
    return filters_of(rows), len(rows)


def gm(values):
    return math.exp(sum(map(math.log, values)) / len(values))


def summary(log, against, loss, top):
    """Lines: per side and build the geometric mean and counts, then the rows losing in a judged build and the rows a
    compiler's scalar and layout builds disagree on."""
    data = {(s, b): rows for s, builds in log['rows'].items() for b, rows in builds.items()}
    builds = list(log['rows'][against])
    judged = [b for b in builds if not b.endswith(LAYOUT)]
    pairs = [(b, b[:-len(' scalar')] + LAYOUT) for b in builds if b.endswith(' scalar') and b[:-len(' scalar')] + LAYOUT in builds]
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
        losing = sorted(((w, r, builds) for r in rows if (w := max(ratios[b][r] for b in judged)) > 1 + loss), reverse=True)
        layout = sorted(((max(ratios[s][r], ratios[l][r]), r, (s, l)) for s, l in pairs for r in rows
                         if (ratios[s][r] > 1 + loss) != (ratios[l][r] > 1 + loss)), reverse=True)
        over += len(losing)
        for label, found in (('losing', losing), ('layout', layout)):
            if found:
                lines.append(f'  {label} ({len(found)}): ' + ', '.join(
                    f'{r} {"/".join(f"{ratios[b][r]:.2f}" for b in shown)}' for _, r, shown in found[:top]) + (' ...' if len(found) > top else ''))
    c = log['conditions']
    only = f'only the rows changed since {c["since"]}, ' if c.get('since') else f'only the rows matching {c["filter"]}, ' if c.get('filter') else ''
    lines.append(f'Comparison: {c["date"]}, rig {c["rig"]} {c["rig_blob"][:12]}, base {c["base"][:12]}, headers '
                 + ' '.join(f'{n} {b[:12]}' for n, b in c['headers'].items()) + ', '
                 + ', '.join(f'{k} {v}' for k, v in c['compilers'].items()) + f', CPU {c["cpu"]}, {c["passes"]} passes' + (f' and one more over {c["recheck"]} rows' if c.get('recheck') else '') + ', '
                 f'{only}{len(data[(against, builds[0])])} rows, {over} losing over {loss:.0%}.')
    return lines


FRAME = re.compile(r'\s*\.(cfi_|file\b|loc\b|ident\b|section\b|text\b|data\b|bss\b|globl\b|weak\b|type\b|size\b|p2align\b|align\b|hidden\b|local\b)|# \d+ "|\s*$')  # directives and the line marker before and after an inline assembly statement
ENDS = re.compile(r'\S|\s*\.(section|text|data|bss)\b')  # what ends a constant's content: a label or another section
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

    def one(name, inc, build):
        out = tmp / f'{name}-{build}.s'
        builder.compile_unit(f'assembly {name} {compiler} {build}', ['-std=gnu++20', *builds[build], '-S', f'-fmacro-prefix-map={inc}={CORE}', '-I', str(inc), '-I', str(ROOT / CORE),
                                                                       '-I', str(Path(__file__).resolve().parent)], rig, out, a.timeout, a.build_mb)
        found[(name, build)] = symbols(out, refs.setdefault(build, {}) if refs is not None and name == 'work' else None)
        out.unlink()
    builder.concurrently([(0 if builder.outside(a.build_mb) else a.build_mb, functools.partial(one, name, inc, build)) for build in builds for name, inc in (('since', since), ('work', ROOT / CORE))])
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


def plain(names):
    """The readable forms of mangled names, by c++filt where installed."""
    return subprocess.run(['c++filt'], input='\n'.join(names), capture_output=True, text=True).stdout.split('\n') if shutil.which('c++filt') and names else names


def cpu_model():
    try:
        return next(l.split(':', 1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    except (OSError, StopIteration):
        return platform.processor() or 'unknown'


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
            for build, flags in ({b: f for b, f in FLAGS.items() if b != 'layout'} | GATE if a.gate else FLAGS).items():  # a gate judges: no layout build (user decision 2026-12-02)
                if k and build != 'scalar':
                    continue
                for name, inc, macros in sides:
                    binary = tmp / f'{name}-{k}-{build}'
                    binaries[(name, f'{compiler} {build}')] = binary
                    jobs.append((binary.name, f'build {name} {compiler} {build}', ['-std=gnu++20', *flags, *macros, '-I', str(inc), '-I', str(ROOT / CORE),
                                                                                   '-I', str(Path(__file__).resolve().parent)], [rig], binary, a.timeout, a.build_mb))
            builder.build_all(jobs)
            for job in jobs:
                ready(job[4])
            print(f'built {len(jobs)} binaries with {compiler} {versions[compiler]}', flush=True)
        filters, since = [a.filter], a.since
        if a.since:
            refs, rows, stray = {}, set(), []
            (tmp / 'assembly').mkdir()
            differ, count = differing(a, rig, compilers[0], tmp / 'assembly', refs)
            for build in count:
                found, loose = affected(roots(binaries[('work', f'{compilers[0]} {build}')], a.timeout), refs[build], [s for s, where in differ.items() if build in where])
                rows, stray = rows | found, stray + [s for s in loose if s not in stray]
            print(f'since {a.since}: {len(differ)} symbols differ, {len(rows)} rows run their code' + (f'; every row counts, since no row reaches or follows {", ".join(plain(stray)[:5])}: the full gate runs' if stray else ''), flush=True)
            if not rows:
                return
            if stray:
                since = None  # every row in one process per binary, as the full gate times them
            else:
                filters = filters_of(rows)
        rel = lambda p: str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
        conditions = {'rig': rel(rig), 'rig_blob': git('hash-object', str(rig)).strip(), 'base': commit,
                      'headers': {n: git('hash-object', str(ROOT / CORE / n)).strip() for n in closure(rig, ROOT / CORE)},
                      'compilers': versions, 'cpu': cpu_model(), 'passes': passes, 'filter': a.filter, 'core': a.core,
                      'sides': {n: [rel(d) if n != 'base' else a.base, m] for n, d, m in sides}}
        blobs = {n: {h: git('hash-object', str(d / h)).strip() for h in closure(rig, d)} for n, d, m in sides}
        progress = Progress(out.with_name(out.name + '.part'), json.loads(json.dumps([conditions, blobs, a.gate, a.recheck, a.against, filters])))
        try:
            with _00_memory_gate.held(0, f'{rig.name} counters', sys.stdout, exclusive=True):  # timed alone (05-testing.md, Benchmarks)
                best, sums, again = {k: {} for k in binaries}, {}, set()
                for k, row_filter in enumerate(filters):
                    measure(binaries, passes, a.core, row_filter, a.timeout, best, sums, progress, f'pass {k}', again)
                if a.gate and a.recheck > 0:
                    slow, recheck = slower(best, a.against, a.recheck)
                    for k, row_filter in enumerate(slow):
                        measure(binaries, 1, a.core, row_filter, a.timeout, best, sums, progress, f'recheck {k}', again)
                for turn in range(8):  # rows a suspend disturbed, until a turn passes without one
                    rows, again = again, set()
                    if not rows:
                        break
                    for k, row_filter in enumerate(filters_of(rows)):
                        measure(binaries, 1, a.core, row_filter, a.timeout, best, sums, progress, f'suspend {turn} {k} {len(rows)}', again)
                if again:
                    raise Failure(f'{len(again)} rows were timed across a suspend in each of 8 turns: keep the machine awake and run the command again')
        except BaseException:
            progress.close(False)
            raise
        progress.close(True)
    rows = {}
    for (side, build), found in best.items():
        rows.setdefault(side, {})[build] = found
    log = {'conditions': {'date': datetime.date.today().isoformat(), **conditions, 'recheck': recheck, **({'since': since} if since else {})}, 'rows': rows}
    out.write_text(json.dumps(log) + '\n')
    print('\n'.join(summary(log, a.against, a.loss, a.top)))
    print(f'log: {rel(out)}')


def triage(a):
    """Lines: the losing rows of a side as families, one per operation and class of type, largest loss first, and against
    --previous the rows that are new, gone and grown; with --headline the means the Mixed rows rule compares."""
    data = json.loads(a.log.read_text())['rows']
    builds = [b for b in data[a.against] if not b.endswith(LAYOUT)]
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
    r.add_argument('--recheck', type=float, default=0.02, help='with --gate: one more pass over the rows this much slower than --against in a build (default 0.02; 0: none)')
    r.add_argument('--core', type=int, default=min(5, (os.cpu_count() or 1) - 1), help='the CPU the binaries are pinned to')
    r.add_argument('--out', type=Path, help='log file (default: <rig stem>.json beside the rig); <log>.part holds an unfinished run, which the same command continues')
    r.add_argument('--since', help='time only the rows whose code differs from this header (a directory of 01-Core headers or a git ref), as changed lists it')
    s = sub.add_parser('show')
    s.add_argument('log', type=Path)
    t = sub.add_parser('triage')
    t.add_argument('log', type=Path)
    t.add_argument('--previous', type=Path, help='the log of the gate before: its losing rows are compared')
    t.add_argument('--side', default='work', help='the side examined (default work)')
    t.add_argument('--headline', help='regular expression of the headline operations (the evidence document lists them): prints the Mixed rows means')
    c = sub.add_parser('changed')
    c.add_argument('rig', type=Path, help='the rig source')
    c.add_argument('--since', required=True, help='the header the last gate timed: a directory of 01-Core headers or a git ref')
    for p in (r, c):
        p.add_argument('--compilers', default=os.environ.get('CP_COMPARE_COMPILERS', COMPILERS), help=f'deciding compiler first (default {COMPILERS})')
        p.add_argument('--build-mb', type=int, default=BUILD_MB, help=f'expected peak of one build in MB (default {BUILD_MB}, the modint rig): the memory gate admits each build by it')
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
    rig = a.rig.resolve()
    return f"{rig.relative_to(ROOT) if rig.is_relative_to(ROOT) else rig} --compilers {a.compilers}{' --gate' if getattr(a, 'gate', False) else ''}{' changed' if a.command == 'changed' else ''}"


def main():
    a = options()
    try:
        if a.command == 'run':
            run(a)
        elif a.command == 'changed':
            changed(a)
        elif a.command == 'triage':
            print('\n'.join(triage(a)))
        else:
            print('\n'.join(summary(json.loads(a.log.read_text()), a.against, a.loss, a.top)))
    except Failure as error:
        print(f'FAIL {error}')
        return 1
    return 0


if __name__ == '__main__':
    _00_memory_cap.ensure(mb=2 * BUILD_MB + 1024, need=None if sys.argv[1:2] in (['run'], ['changed']) else 0, variant=variant)  # the cap of a run whose builds stay inside (the gate or the scopes off: two at once, Builder admits by BUILD_MB); show and triage build nothing
    raise SystemExit(main())
