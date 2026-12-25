"""Shared driver of the independently checked C++ feature suites of 02-07: each suite's tester, in its folder, calls main()."""
import argparse
import functools
import hashlib
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_memory_cap
from _00_cpp_test_runner import Builder, _clock, compiler_command, covering, cpu_runs, sanitized_builds, scaled, timed_run, timing

_00_memory_cap.ensure()

WARNINGS = ['-Wall', '-Wextra', '-Wconversion', '-Werror']
INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]*"([^"]+)"', re.M)
CLOCK = re.compile(r'\b(?:steady_clock|system_clock|high_resolution_clock|random_device|rdtsc|clock\(\)|time\((?:nullptr|NULL|0)?\))')
FILES = re.compile(r'\b(?:ifstream|fopen\()')
GETENV = re.compile(r'\bgetenv\("(\w+)"\)')


def state(source):
    """(whether the self-test run may be cached, the environment variables it reads) from the text of the tester's C++ source and
    of every file it includes: none that reads a clock or random_device (customhash's and Random's seeds, timing guards), and file
    reads only of paths named by environment variables, whose values and contents then join the key (Docs/00-parallel.md, Result Cache)."""
    seen, todo = set(), [Path(source)]
    while todo:
        p = Path(os.path.normpath(todo.pop()))
        if p not in seen and p.is_file():
            seen.add(p)
            todo += [p.parent / name for name in INCLUDE.findall(p.read_text(errors='replace'))]
    texts = [p.read_text(errors='replace') for p in seen]
    names = sorted({n for t in texts for n in GETENV.findall(t)})
    return not any(CLOCK.search(t) or FILES.search(t) and not names for t in texts), names


def reads(names, env):
    """{name: SHA-256 of the file it names, else its value} of the environment variables a self-test reads: a fixture's path
    changes with every run's temporary directory, its content with the fixture."""
    out = {}
    for name in names:
        value = env.get(name)
        try:
            out[name] = 'sha256:' + hashlib.sha256(Path(value).read_bytes()).hexdigest()
        except (OSError, TypeError):
            out[name] = value
    return out


def main(stem, invalid, oracle=None, extra=(), timeout=720, checked='-D_GLIBCXX_DEBUG', memory=1200, native=False):
    """Build <stem>_tester.cpp beside the calling tester in each configuration and run it.

    oracle(binary, args, env) runs after each build's self-test; invalid names the checked build's --invalid death probes;
    extra holds further compiler flags; timeout is the limit of each compile and run in seconds; checked is the checked
    build's standard-library mode, -D_GLIBCXX_ASSERTIONS where debug iterators' own checks would change a suite's cost;
    memory is the MB one build needs in full mode, compile or run (quick: 800 unless the suite needs more), by which the
    builds run at once within the cap; stress runs them one at a time, its peak being unmeasured. native adds, outside quick
    mode, an optimized -march=native build for a suite whose results depend on floating-point contraction (AtCoder's
    flags), with a SKIP line where the CPU lacks FMA.
    """
    here = Path(sys.modules['__main__'].__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('quick', 'full', 'stress'),
                        default=os.environ.get('CP_TEST_MODE', 'full'))
    parser.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '20260927')))
    parser.add_argument('--configuration', default='all', type=lambda text: text.split(','),
                        help='all, or a comma-separated subset of optimized, checked, ASan-UBSan' + (' and native' if native else ''))
    args = parser.parse_args()
    names = ('optimized', 'checked', 'ASan-UBSan') + (('native',) if native else ())
    if args.configuration != ['all'] and not set(args.configuration) <= set(names):
        parser.error(f'--configuration takes all or a comma-separated subset of {", ".join(names)}')
    compiler = compiler_command()
    limit = scaled(timeout)
    variants = [('optimized', ['-O2', '-DNDEBUG']), ('checked', ['-O0' if args.mode == 'quick' else '-O1', '-g', checked])]
    if 'ASan-UBSan' in args.configuration or sanitized_builds(args.mode, compiler):
        variants.append(('ASan-UBSan', ['-O1', '-g', '-D_GLIBCXX_ASSERTIONS',
                         '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                         '-fno-omit-frame-pointer', '-fno-pie', '-no-pie']))
    if native and (args.mode != 'quick' or 'native' in args.configuration):
        if cpu_runs({'fma'}, compiler):
            variants.append(('native', ['-O2', '-DNDEBUG', '-march=native']))
        else:
            print(f'SKIP {stem} native: the CPU or target lacks FMA', flush=True)
    variants = covering(variants, sys.modules['__main__'].__file__)
    if args.configuration != ['all']:
        variants = [(label, flags) for label, flags in variants if label in args.configuration]
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=1:halt_on_error=1',
               UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    color = sys.stdout.isatty() and 'NO_COLOR' not in os.environ
    need = 1 << 40 if args.mode == 'stress' else 800 if args.mode == 'quick' and memory == 1200 else memory
    cacheable, names = state(here / (stem + '_tester.cpp'))

    def run(longest, command, *, death=False):
        start = _clock()  # a run answered from the result cache counts the seconds it took
        try:
            if death:
                result = timed_run(f'{stem} {Path(command[0]).name}', command, capture_output=True, text=True, env=env, timeout=limit)
            else:  # stdin empty, so a self-test reads its arguments, its input and what reads() keys
                result = timed_run(f'{stem} {Path(command[0]).name}', command, capture_output=True, text=True, env=env, timeout=limit,
                                   input='', cache=cacheable, reads=reads(names, env))
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f'timeout={limit}s command={shlex.join(command)}\n{error.stdout}\n{error.stderr}') from error
        longest[0] = max(longest[0], _clock() - start)
        if death:
            # glibc's assert prints "Assertion `"; libstdc++'s bounds checks print "Assertion '" and do not count.
            ok = result.returncode == -signal.SIGABRT and 'Assertion `' in result.stderr
        else:
            ok = result.returncode == 0
        if not ok:
            raise RuntimeError(f'returncode={result.returncode} expected={"assertion SIGABRT" if death else "0"}'
                               f' command={shlex.join(command)}\n{result.stdout}\n{result.stderr}')
        if result.stdout:
            print(result.stdout.rstrip(), flush=True)

    try:
        with tempfile.TemporaryDirectory(prefix='cp-contest-') as name:
            builder = Builder(compiler, name, env=env, failure=RuntimeError)

            def one(label, flags):
                binary = Path(name) / label
                print(f'RUN {stem} configuration={label} mode={args.mode} seed={args.seed}', flush=True)
                seconds = builder.build(f'compile {stem} {label}', ['-std=gnu++20', *WARNINGS, *extra, *flags],
                                        [here / (stem + '_tester.cpp')], binary, limit)
                start, longest = _clock(), [0.0]
                run(longest, [str(binary), '--mode', args.mode, '--seed', str(args.seed)])
                checked_at = _clock()
                if oracle is not None:
                    oracle(binary, args, env)
                seconds_oracle = _clock() - checked_at
                if label == 'checked':
                    for probe in invalid:
                        run(longest, [str(binary), '--invalid', probe], death=True)
                    print(f'PASS {stem} {len(invalid)} assertion probes', flush=True)
                timing(f'{stem} {label}', args.mode, seconds, _clock() - start,
                       f' longest={longest[0]:.2f}s limit={limit}s oracle={seconds_oracle:.2f}s')
            builder.concurrently([(need, functools.partial(one, label, flags)) for label, flags in variants])
        peak, cap = (_00_memory_cap.cgroup_stats() or (0, 0))[0] >> 20, os.environ.get('CP_MEMORY_CAPPED', '')
        if len(variants) > 1 and cap.isdigit() and peak >= int(cap) * 9 // 10:
            print(f'NOTE {stem}: builds at once peaked at {peak} of {cap} MB; declare one build\'s peak with memory= (05-testing.md, Memory Safety)', flush=True)
        print(('\033[32m' if color else '') + f'PASS {stem}: {len(variants)} configurations'
              + ('\033[0m' if color else ''), flush=True)
        return 0
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        if re.search(r'(returncode|exit)=-9\b', str(error)) and len(variants) > 1:
            error = f'{error}\nkilled by SIGKILL: if the MEMORY line shows oom_kills > 0, declare one build\'s peak with memory= so the builds stop sharing the cap'
        print(('\033[31m' if color else '') + f'FAIL {stem} mode={args.mode} seed={args.seed}: {error}'
              + ('\033[0m' if color else ''), file=sys.stderr, flush=True)
        return 1
