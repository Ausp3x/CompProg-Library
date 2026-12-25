#!/usr/bin/env python3
"""Standalone headers, aggregates, multiple-TU linkage, and optional sanitizer self-tests, built as parallel jobs.

The AVX2 pragma form of 03-cpp.md (Headers), `#pragma GCC target("avx2,bmi2,fma")` after <bits/stdc++.h> and before the
library, compiles every aggregate with each installed compiler of PRAGMA_COMPILERS (a missing one is a SKIP line). Where
x86_64-w64-mingw32-g++ and wine both exist, the fixtures of the Core full headers are cross-built in that form for the
Codeforces ABI (Windows x86-64, its static link and stack) and run in quick mode under wine (decision 2026-12-11, Before
the Freeze); otherwise a SKIP line, never a pass.
"""
import argparse
import contextlib
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import os
import re
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
import _00_memory_cap
from _00_cpp_test_runner import _kill_children, cached, cache_env, compiler_command, cpu_runs, timed_run, x86, x86_only


def options():
    """The command line: --sanitizers and --jobs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sanitizers', action='store_true')
    parser.add_argument('--sanitized-by', default=[], type=lambda text: text.split(','), metavar='NN,...',
                        help='with --sanitizers: numbers of the 01-Core testers run in full mode beside this run, whose fixtures they sanitize')
    parser.add_argument('-j', '--jobs', type=int, default=os.cpu_count() or 1, help='parallel builds (default: logical CPUs; 1 is sequential)')
    args = parser.parse_args()
    if args.jobs < 1: parser.error('--jobs must be positive')
    return args


def variant():
    """What the run's peak depends on, for its .run-stats.json key: --jobs, --sanitizers and the compiler."""
    a = options()
    return f"--jobs {a.jobs}{' --sanitizers' if a.sanitizers else ''}{' --sanitized-by ' + ','.join(a.sanitized_by) if a.sanitized_by else ''} {' '.join(compiler_command())}"


_00_memory_cap.ensure(mb=8192, variant=variant)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIGHT, HEAVY = 512, 1664  # MB reserved by a syntax check and by a linked build (measured peaks: Docs/00-parallel.md)
PRAGMA = '#include <bits/stdc++.h>\n#pragma GCC target("avx2,bmi2,fma")\n'  # the user's form on a judge without -march=native (03-cpp.md, Headers)
PRAGMA_COMPILERS = ('g++', 'g++-14', 'g++-15')  # local, floor, deciding compiler; clang ignores the pragma
MINGW = 'x86_64-w64-mingw32-g++'
WINDOWS_FLAGS = ['-static', '-Wl,--stack=268435456', '-Wa,-mbig-obj']  # Codeforces links statically with a 256 MB stack; big objects need the COFF extension
# MB a sanitized or Windows build reserves where HEAVY is too little: its compile's scope peak alone, the assembly file in /tmp
# included (2026-12-19, GCC 16.2.1, mingw-w64 GCC 16.2.0; Docs/00-parallel.md, Contracts), plus about 10%. 02-debug_tester.cpp, which
# HEAVY would hold (1,380 MB with that file on disk, 2026-12-23), is here for the longer limit below.
SANITIZED = {'07-modint64_cases.cpp': 6912, '07-montmodint64_cases.cpp': 4736, '07-modint32_cases.cpp': 3968, '19-poly_tester.cpp': 3072,
             '20-polymini_tester.cpp': 2816, '08-modintmini_tester.cpp': 2624, '07-dynmodint64_cases.cpp': 1792,
             '02-debug_tester.cpp': 1792}
# Fixtures --sanitized-by never leaves out: 09-infint_tester.py sanitizes with INFINT_SCRATCH_HEAP, so only the build here sanitizes the arena.
SANITIZED_HERE = {'09-infint_tester.cpp'}
WINDOWS = {'07-modint64_cases.cpp': 3456, '07-montmodint64_cases.cpp': 2304, '07-modint32_cases.cpp': 2048, '19-poly_tester.cpp': 1920}
SCRATCH = Path.home() / '.cache/cp-integration'  # on disk: in a RAM-backed /tmp the objects and GCC's temporary assembly count against the cap
# The static 07-modint fixtures, which build inverse tables at compile time: their compiles have 1800 s, sanitized and Windows (uncached
# beside the other builds on 2026-12-19 the sanitized 64-bit one passed 900 s, 352 s alone, and the Windows one took 610 of 900 s);
# the other SANITIZED builds 720 s in place of 360 (08-modintmini_tester passed 360 s there and took 261 s alone; 19-poly_tester,
# 20-polymini_tester, 07-dynmodint64_cases and 02-debug_tester took 257, 248, 192 and 183 s beside the others).
STATIC_MODINT = ('07-modint32_cases.cpp', '07-modint64_cases.cpp', '07-montmodint64_cases.cpp')


def label(command):
    """What an OVERHALF line names: a compile's or syntax check's source, a link's output, a run's binary."""
    sources = [Path(a).name for a in command if str(a).endswith('.cpp')]
    if sources:
        return sources[-1] + (' -DLOCAL' if '-DLOCAL' in command else '')
    return f'link {Path(command[command.index("-o") + 1]).name}' if '-o' in command else f'run {Path(command[command[0] == "wine"]).name}'


def run(command, timeout=360):
    result = timed_run(label(command), command, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError('Command failed: '+repr(command)+'\n'+result.stdout+'\n'+result.stderr)


def parallel(tasks, jobs, budget):
    """Run (MB, [(command, timeout), ...][, cost]) tasks, at most `jobs` at once within `budget` MB, heaviest and costliest first.

    A task that failed beside others reruns alone afterwards, in task order; a failure alone is final, stops later
    tasks from starting, and the first one in task order is raised. With one job every task runs in order.
    """
    stopping = threading.Event()
    def task(commands):
        try:
            for command in commands:
                if stopping.is_set(): return None  # interrupted: start no further command
                run(*command)
        except (OSError, subprocess.TimeoutExpired, RuntimeError) as error:
            return error
    pending = sorted(range(len(tasks)), key=lambda i: (-tasks[i][0], -sum(tasks[i][2:]))) if jobs > 1 else list(range(len(tasks)))
    running, errors, crowded = {}, {}, set()
    with ThreadPoolExecutor(jobs) as pool:
        try:
            while pending or running:
                for i in list(pending):
                    if not running or len(running) < jobs and sum(tasks[k][0] for k in running.values()) + tasks[i][0] <= budget:
                        pending.remove(i)
                        running[pool.submit(task, tasks[i][1])] = i
                if len(running) > 1:
                    crowded |= set(running.values())
                for future in wait(running, return_when=FIRST_COMPLETED).done:
                    i = running.pop(future)
                    errors[i] = future.result()
                    if errors[i] and i not in crowded:
                        pending = [k for k in pending if k < i]
        except BaseException:
            stopping.set()  # their tasks start nothing more, and the running commands end: a signal may have reached this process alone
            _kill_children()
            raise
    for i, error in sorted(errors.items()):
        if error and i not in crowded: raise error
        if error:
            tail = ''.join(f'| {line}\n' for line in str(error).strip().splitlines()[-20:])
            print(f'NOTE {type(error).__name__} beside other builds; the last lines, then its rerun alone:\n{tail}', end='', flush=True)
            for command in tasks[i][1]: run(*command)


POSIX_ONLY = re.compile(r'#include <(unistd\.h|sys/[a-z]+\.h)>')


def core_full_fixtures():
    """{fixture: [its units]}: the fixtures of the Core full headers (01-Core without the minis, the template and debug), a
    second translation unit `<stem>_tu.cpp` beside one when it exists."""
    full = {h.name[:2] for h in (ROOT / '01-Core').glob('[0-9][0-9]-*.hpp') if not h.stem.endswith(('mini', '_lite')) and h.stem[3:] not in ('template', 'debug')}
    return {s: [s, *([t] if (t := s.with_name(s.stem + '_tu.cpp')).is_file() else [])] for s in core_sources() if s.name[:2] in full}


def core_sources():
    """The Core testers and case fixtures, sorted; exits when a STATIC_MODINT fixture is missing, so that a renamed fixture
    fails the run instead of leaving it."""
    sources = sorted([*(HERE / '01-Core').glob('*_tester.cpp'), *(HERE / '01-Core').glob('*_cases.cpp')])
    if missing := sorted(set(STATIC_MODINT) - {s.name for s in sources}):
        raise SystemExit(f'FAIL 02-integration.py: no fixture {", ".join(missing)} in 01-Core (STATIC_MODINT)')
    return sources


@contextlib.contextmanager
def build_directory():
    """A build directory under SCRATCH named after this run's pid and removed afterwards, also on SIGTERM or SIGHUP (07-checks.py
    stops a stage with SIGTERM to its group), after removing those of runs that died before their own cleanup (SIGKILL)."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for old in SCRATCH.glob('cp-integration-*-*'):
        try:
            alive = '02-integration' in Path(f'/proc/{old.name.split("-")[2]}/cmdline').read_text(errors='replace')
        except OSError:
            alive = False
        if not alive:
            shutil.rmtree(old, ignore_errors=True)
    def stop(signum, frame):
        raise SystemExit(128 + signum)
    handlers = {}
    if threading.current_thread() is threading.main_thread():
        for s in (signal.SIGTERM, signal.SIGHUP):
            if signal.getsignal(s) is signal.SIG_DFL:  # an ignored signal stays ignored (nohup)
                handlers[s] = signal.signal(s, stop)
    try:
        with tempfile.TemporaryDirectory(prefix=f'cp-integration-{os.getpid()}-', dir=SCRATCH) as name:
            yield name
    finally:
        for s, handler in handlers.items():
            signal.signal(s, handler)


def main():
    args = options()
    workspace = [ROOT/'99-Workspace/template.cpp', ROOT/'99-Workspace/template_lite.cpp']
    if missing := [str(p) for p in workspace if not p.is_file()]:
        raise RuntimeError('Required workspace snapshot missing: '+', '.join(missing)+'; run 97-Online Testing/03-workspace.py explicitly')
    os.environ.update(cache_env())  # the build directory differs per run; -g would hash it
    cxx, compiler = compiler_command(), cached(compiler_command())
    headers = sorted(p for d in ROOT.iterdir() if d.is_dir() and d.name[:2] in ('01','02','03','04','05','06','07') for p in d.rglob('*.hpp'))
    flags = ['-std=gnu++20']
    with build_directory() as name, contextlib.chdir(name):
        build = Path(name)  # generated sources keep relative names, so their preprocessed text is the same every run
        os.environ['TMPDIR'] = name  # GCC's temporary files too, a killed compile's included, which the directory's removal ends
        def linked(output, units, options, *runs, limit=360, tools=None):
            """Compile each unit to an object (ccache caches -c and -fsyntax-only, never a compile-and-link), link, then run;
            `tools`, (cached compiler, plain compiler), for another compiler.

            Source bytes stand in for the build time when ordering the heavy tasks.
            """
            cc, ld = tools or (compiler, cxx)
            objects = [f'{output}-{k}.o' for k in range(len(units))]
            return (HEAVY, [([*cc, *options, '-c', str(unit), '-o', o], limit) for unit, o in zip(units, objects)]
                    + [([*ld, *options, *objects, '-o', str(output)],), *runs], sum(u.stat().st_size for u in units))
        tasks = []
        for header in headers:
            unit = Path(header.relative_to(ROOT).with_suffix('.cpp').as_posix().replace('/', '__').replace(' ', '_'))
            unit.write_text(f'#include "{header}"\nint main() {{}}\n')
            tasks.append((LIGHT, [([*compiler, *flags, '-fsyntax-only', str(unit)],)]))
        includes = ''.join(f'#include "{p}"\n' for p in headers if p.name == '999-all.hpp')
        a,b = Path('a.cpp'),Path('b.cpp')
        a.write_text(includes+'int other(); int main() { return other(); }\n')
        b.write_text(includes+'int other() { return 0; }\n')
        variants = [('scalar', x86_only(['-mno-avx2'], cxx))]
        if cpu_runs({'avx2'}, cxx): variants.append(('avx2', ['-mavx2']))
        else: print('SKIP AVX2 integration: ' + ('hardware support not detected' if x86(cxx) else 'target is not x86-64'))
        for label,target in variants:
            output = build/f'all-{label}'
            tasks.append(linked(output, [a, b], [*flags, *target], ([str(output)],)))
        for template in workspace:
            for local in ([],['-DLOCAL']): tasks.append((LIGHT, [([*compiler,*flags,*local,'-fsyntax-only',str(template)],)]))
        pragma = Path('pragma.cpp')
        pragma.write_text(PRAGMA + includes + 'int main() {}\n')
        for name in PRAGMA_COMPILERS:
            if shutil.which(name) is None:
                print(f'SKIP AVX2 pragma form on {name}: not installed (/setup-check prints the install command)')
                continue
            tasks.append((HEAVY, [([*cached([name]), *flags, '-O2', '-c', str(pragma), '-o', f'pragma-{name}.o'], 600)]))
        if not (shutil.which(MINGW) and shutil.which('wine')):
            print('SKIP Windows ABI: ' + ' and '.join(t for t in (MINGW, 'wine') if not shutil.which(t)) + ' not installed (/setup-check prints the install commands)')
        else:
            os.environ.setdefault('WINEDEBUG', '-all')  # wine's own notes would bury a fixture's output
            runs = cpu_runs({'avx2', 'bmi2', 'fma'}, cxx)
            if not runs:
                print('SKIP Windows ABI runs: AVX2, BMI2 or FMA missing on this CPU; the fixtures are only built')
            mingw = [MINGW]
            for source, units in core_full_fixtures().items():
                if posix := POSIX_ONLY.search(source.read_text()):  # a fixture built on POSIX calls tests its header alone here
                    header = next((ROOT / '01-Core').glob(source.name[:3] + '*.hpp'))
                    print(f'NOTE Windows ABI: {source.name} includes <{posix[1]}>; {header.name} is built and run alone instead')
                    units = [Path(f'alone-{header.stem}.cpp')]
                    units[0].write_text(f'#include "{header}"\nint main() {{}}\n')
                wrapped = []
                for unit in units:  # the pragma form: the fixture's own includes of the library come after the pragma
                    wrapped.append(Path(f'windows-{unit.name}'))
                    wrapped[-1].write_text(PRAGMA + f'#include "{unit}"\n')
                output = build / f'windows-{source.stem}.exe'
                built = linked(output, wrapped, [*flags, '-O2', *WINDOWS_FLAGS], *([(['wine', str(output), '--mode', 'quick'], 600)] if runs else []),
                               limit=1800 if source.name in STATIC_MODINT else 600, tools=(cached(mingw), mingw))
                tasks.append((WINDOWS.get(source.name, HEAVY), *built[1:]))
        if args.sanitizers:
            elsewhere = [s.name for s in core_sources() if s.name[:2] in args.sanitized_by and s.name not in SANITIZED_HERE]
            if elsewhere:
                print(f'NOTE sanitized by their own testers, not here: {", ".join(elsewhere)}')
            for source in core_sources():
                if source.name in elsewhere:
                    continue
                output=build/source.stem
                second=source.with_name(source.stem+'_tu.cpp')
                units=[source]+([second] if second.is_file() else [])
                built = linked(output, units, [*flags,'-O1','-g','-fno-omit-frame-pointer','-fno-pie','-no-pie',
                                               '-fsanitize=address,undefined','-fno-sanitize-recover=all'],
                               ([str(output),'--mode','quick'],300), limit=1800 if source.name in STATIC_MODINT else 720 if source.name in SANITIZED else 360)
                tasks.append((SANITIZED.get(source.name, HEAVY), *built[1:]))
        cap = os.environ.get('CP_MEMORY_CAPPED', '')  # the cap in force, also under an outer cap or the pre-flight
        parallel(tasks, args.jobs, (int(cap) if cap.isdigit() else _00_memory_cap.MAIN_MB) - 512)
        print(f'PASS: {len(headers)} standalone/aggregate headers, scalar/available AVX2 multi-TU, workspace, the AVX2 pragma form on installed compilers'
              + (', Core full fixtures under the Windows ABI' if shutil.which(MINGW) and shutil.which('wine') else '') + (', sanitizer self-tests' if args.sanitizers else ''))
    return 0

if __name__=='__main__':
    try: raise SystemExit(main())
    except (OSError,subprocess.TimeoutExpired,RuntimeError) as error:
        print('FAIL:',error,file=sys.stderr);raise SystemExit(1)
