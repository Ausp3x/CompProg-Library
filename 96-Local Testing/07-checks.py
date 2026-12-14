#!/usr/bin/env python3
"""The final checks of a package or batch, derived from its files and run side by side (05-testing.md, Package Checks).

usage: 07-checks.py <Pxxx | batch id> [--jobs N] [--only REGEX] [--list] [--also NAME=COMMAND]... [--logs DIR]

Stages, from the targets the plan gives the id (its headers) and the files that differ from HEAD:
- each target's Python testers in full mode on g++ and on g++-14 (CXX), then one stress round once the g++ run has
  ended, whose builds it shares;
- 05-extraction.py ops and testers, filtered to each target's stem;
- 02-integration.py, with --sanitizers when a target lies in 01-Core;
- quick mode of every other unchanged tester one of whose C++ files includes a target, directly or through other headers,
  or whose Python text (its own, or a `_NN_*.py` module's it names) names a header that does, for a source it generates;
- full mode of every other changed tester and of every 00-Tools tester whose docstring names a changed script;
- 03-workspace.py --check, 03-consistency.py and its --braces on the targets;
- each --also stage, a shell command run from the tree root (a compile inside it goes through _00_memory_cap.py).
The mutation campaign is no stage: it follows these checks and one campaign runs per machine (04-mutation.py).

At most --jobs stages run at once (default 3); every tester still waits for its memory in the gate itself, so the
bound only limits the load on the CPUs. A stage writes one log (default ~/.cache/cp-checks/<id>/<stage>.log, on disk)
and ends with a line `PASS|FAIL <stage> exit=<code> wall=<s>s compile=<s>s run=<s>s log=<path>`, the last two summed
over its TIMING lines; the totals follow. --only reruns the stages whose name matches; --list prints the commands
and runs nothing. Exit 1 when a stage fails or --only matches none. Tester: 00-Tools/21-checks_tester.py; evidence: Docs/00-parallel.md.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
TESTS = '96-Local Testing/'
INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]*"([^"]+)"', re.M)
HEADER = re.compile(r'(?:\.\./)*([\w./-]*\.hpp)')  # a header a Python text names: bare (its folder's) or the end of a path from the root
MODULE = re.compile(r'\b_\d\w*')
TIMING = re.compile(r'^TIMING .* compile=([\d.]+)s run=([\d.]+)s', re.M)
sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))


def targets_of(root, key):
    """The header targets of a package (all its batches) or of one batch."""
    import plan
    batches, packages = plan.load(root)
    ids = next((p['batches'] for p in packages['packages'] if p['id'] == key), [key])
    found = [t for b in batches['batches'] if b['id'] in ids for t in b['targets']]
    if not found:
        raise SystemExit(f'{key}: no package or batch of that id with targets')
    return found


def changed_files(root):
    """Paths that differ from HEAD, untracked ones included."""
    git = lambda *a: subprocess.run(['git', *a, '-z'], cwd=root, capture_output=True, text=True, check=True).stdout.split('\0')
    return sorted({p for p in git('diff', '--name-only', '--no-renames', 'HEAD') + git('ls-files', '--others', '--exclude-standard') if p})


def includers(root, targets):
    """The C++ files of the library and test folders whose include closure holds a target, as paths from the root."""
    files = [p for folder in sorted(root.glob('0[1-7]-*')) + sorted((root / TESTS).glob('0[1-7]-*')) for p in folder.rglob('*.[ch]pp')]
    edges = {p: {q for name in INCLUDE.findall(p.read_text(errors='replace')) if (q := Path(os.path.normpath(p.parent / name))).is_file()} for p in files}
    reach, grew = {root / t for t in targets}, True
    while grew:
        more = {p for p, deps in edges.items() if p not in reach and deps & reach}
        reach, grew = reach | more, bool(more)
    return {str(p.relative_to(root)) for p in reach}


def generating(root, reach):
    """The testers of the library folders whose Python text names a header of ``reach`` (includers), as paths from the root."""
    found, text = set(), lambda p: p.read_text(errors='replace')
    for t in (root / TESTS).glob('0[1-7]-*/*_tester.py'):
        texts = [text(t)] + [text(q) for m in sorted(set(MODULE.findall(text(t)))) for q in (t.with_name(m + '.py'), root / TESTS / (m + '.py')) if q.is_file()]
        named = {name if '/' in name else f'{t.parent.name}/{name}' for body in texts for name in HEADER.findall(body)}
        if any(p == name or p.endswith('/' + name) for name in named for p in reach):
            found.add(str(t.relative_to(root)))
    return found


def stages(root, targets, changed, also=()):
    """[(name, command, environment, name of the stage it waits for or None)] in the order of the docstring."""
    import plan
    py, out = sys.executable, []
    add = lambda name, command, env=None, after=None: out.append((name, command, env or {}, after))
    own = sorted({t for x in targets for t in plan.tests_for(root, x) if t.endswith('_tester.py')})
    short = lambda t: Path(t).name.removesuffix('_tester.py')
    for t in own:
        add(f'{short(t)} full g++', [py, t, '--mode', 'full', '--seed', '1'], {'CXX': 'g++'})
        add(f'{short(t)} full g++-14', [py, t, '--mode', 'full', '--seed', '1'], {'CXX': 'g++-14'})
        add(f'{short(t)} stress', [py, t, '--mode', 'stress', '--seed', '1'], {'CXX': 'g++'}, f'{short(t)} full g++')
    for x in targets:
        for part in ('ops', 'testers'):
            add(f'extraction {part} {Path(x).stem}', [py, TESTS + '05-extraction.py', part, '--mode', 'full', '--filter', Path(x).stem])
    add('integration', [py, TESTS + '02-integration.py', *(['--sanitizers'] if any(x.startswith('01-Core/') for x in targets) else [])])
    tester = lambda p: next((str(q.relative_to(root)) for q in sorted((root / p).parent.glob(re.match(r'_?\d+', Path(p).name)[0].lstrip('_') + '-*_tester.py'))), None)
    scripts = [re.compile(rf'(?<![\w-]){re.escape(Path(p).stem)}(?![\w-])') for p in changed if p.endswith('.py') and not p.endswith('_tester.py')]
    names = lambda t: any(s.search(ast.get_docstring(ast.parse((root / t).read_text(errors='replace'))) or '') for s in scripts)
    whole = sorted({t for t in map(lambda q: str(q.relative_to(root)), (root / TESTS / '00-Tools').glob('*_tester.py')) if names(t)}
                   | {p for p in changed if p.startswith(TESTS) and p.endswith('_tester.py') and (root / p).is_file()} - set(own))
    reach = includers(root, targets)
    users = {t for p in reach if p.startswith(TESTS) and re.match(r'_?\d+[-_]', Path(p).name) and (t := tester(p))} | generating(root, reach)
    for t in sorted(users - set(own) - set(whole)):
        add(f'{short(t)} quick', [py, t, '--mode', 'quick', '--seed', '1'])
    for t in whole:
        add(f'{short(t)} whole', [py, t, '--mode', 'full'])
    add('workspace', [py, '97-Online Testing/03-workspace.py', '--check'])
    add('consistency', [py, TESTS + '03-consistency.py'])
    add('braces', [py, TESTS + '03-consistency.py', '--braces', *targets])
    for item in also:
        name, _, command = item.partition('=')
        if not name or not command:
            raise SystemExit(f'--also {item!r}: write NAME=COMMAND')
        add(name, ['bash', '-c', command])
    names = [s[0] for s in out]
    if len(set(names)) != len(names):
        raise SystemExit(f'two stages share a name: {sorted(n for n in set(names) if names.count(n) > 1)}')
    return out


def run(root, plan_, logs, jobs):
    """Run the stages, at most ``jobs`` at once and each after the stage it waits for; print a line per stage and the totals. True when all passed."""
    logs.mkdir(parents=True, exist_ok=True)
    ended, results, running, lock, begun = {name: threading.Event() for name, *_ in plan_}, {}, set(), threading.Lock(), time.monotonic()

    def one(name, command, env, after):
        if after in ended:
            ended[after].wait()
        log, start = logs / (re.sub(r'[^\w.+-]+', '_', name) + '.log'), time.monotonic()
        with slots, open(log, 'wb') as sink:
            start = time.monotonic()
            process = subprocess.Popen(command, cwd=root, env=dict(os.environ, **env), stdout=sink, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            with lock:
                running.add(process.pid)
            code = process.wait()
            with lock:
                running.discard(process.pid)
        wall, times = time.monotonic() - start, TIMING.findall(log.read_text(errors='replace'))
        results[name] = (code, wall, sum(float(c) for c, _ in times), sum(float(r) for _, r in times))
        print(f'{"PASS" if code == 0 else "FAIL"} {name} exit={code} wall={wall:.0f}s compile={results[name][2]:.0f}s run={results[name][3]:.0f}s log={log}', flush=True)
        ended[name].set()

    slots = threading.BoundedSemaphore(jobs)
    try:
        with ThreadPoolExecutor(len(plan_) or 1) as pool:
            for future in [pool.submit(one, *stage) for stage in plan_]:
                while not future.done():  # wakes for Ctrl-C
                    time.sleep(0.2)
                future.result()
    except KeyboardInterrupt:
        with lock:
            for pid in running:
                os.killpg(pid, signal.SIGTERM)
        for event in ended.values():
            event.set()
        raise
    failed = [name for name, *_ in plan_ if results[name][0]]
    print(f'{"FAIL" if failed else "PASS"} {len(plan_) - len(failed)} of {len(plan_)} stages passed in {time.monotonic() - begun:.0f}s wall; '
          f'stages together wall={sum(r[1] for r in results.values()):.0f}s compile={sum(r[2] for r in results.values()):.0f}s run={sum(r[3] for r in results.values()):.0f}s'
          + (f'; failed: {", ".join(failed)}' if failed else ''), flush=True)
    return not failed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('key', help='a package (P005) or batch (C03) id of the plan')
    p.add_argument('--jobs', type=int, default=3)
    p.add_argument('--only', help='run the stages whose name matches this regular expression')
    p.add_argument('--also', action='append', default=[], metavar='NAME=COMMAND')
    p.add_argument('--list', action='store_true')
    p.add_argument('--logs', type=Path)
    a = p.parse_args(argv)
    if a.jobs < 1:
        p.error('--jobs must be at least 1')
    plan_ = [s for s in stages(ROOT, targets_of(ROOT, a.key), changed_files(ROOT), a.also) if not a.only or re.search(a.only, s[0])]
    if not plan_:
        raise SystemExit(f'--only {a.only!r}: no stage matches')
    if a.list:
        for name, command, env, after in plan_:
            print(f'{name}: {" ".join(f"{k}={v}" for k, v in env.items())}{" " if env else ""}{shlex.join(command)}' + (f'  (after {after})' if after else ''))
        return 0
    return 0 if run(ROOT, plan_, a.logs or Path.home() / '.cache/cp-checks' / a.key, a.jobs) else 1


if __name__ == '__main__':
    raise SystemExit(main())
