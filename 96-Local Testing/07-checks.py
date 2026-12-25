#!/usr/bin/env python3
"""The final checks of a package, derived from its files and run side by side (05-testing.md, Package Checks).

usage: 07-checks.py <id> | --headers PATH... [--jobs N] [--only REGEX] [--list] [--also NAME=COMMAND]... [--logs DIR]
       07-checks.py --coverage HEADER [--logs DIR]    (the coverage stage of one header, as a stage runs it)

Targets: the plan's targets and support targets of the package, or the --headers given, plus every
library header (0[1-7]-*/*.hpp, aggregates apart) changed against the merge base with master, committed, uncommitted or
untracked. Changed files: those that differ from that merge base or from HEAD, untracked ones included. Stages:
- each target's Python testers in full mode on g++ and on g++-14 (CXX; quick mode on g++-14 for a Core full header, a
  non-mini 01-Core header other than 01-template, 02-debug and a *_lite header), then one stress round once the g++
  run has ended, whose builds it shares;
- `<stem> coverage` per library header or module target (--coverage below); a Lite form target runs in its header's
  stage, which takes the form too. No mutation stage: the sample left the final checks (05-testing.md, Mutation
  Testing; user decision 2026-12-21). A header whose comment-stripped tokens differ only in printing code and access
  labels from the newest commit whose blob its evidence covers (printing_base), with its Lite form unchanged, first runs
  `<stem> printing`, 06-compare.py same --printing against that commit: when it passes (identical or printing only) the
  coverage stage prints SKIP and its `Machine code` line goes into the evidence, and when it does not (a NOTE) the
  coverage stage prints HELD with the functions that differ, the other stages run, and the run ends incomplete (exit 1)
  with the command that starts the held stage (05-testing.md, Coverage; user decisions 2026-12-20, 2026-12-24). A header that with its Lite form holds the blocks
  of the newest commit whose blobs its evidence covers, in another order, spacing, labels or comments (moved_base), and
  whose tester is unchanged, first runs `<stem> moved`, 06-compare.py same --moved against that commit, in the same way:
  when it passes, its tester's stages and the coverage stage print SKIP (user decision 2026-12-23), and when it does not,
  the tests run and the coverage stage is held;
- `<stem> overview` per library header whose document has an Overview, per such document that changed, and per header whose
  pieces another document's copy list takes; one stage `every overview` over all documents when the template or debug header
  changed: 09-overview.py check, the rules of the document, its examples and copy lists compiled and run (05-testing.md, Overview Checks);
- 05-extraction.py ops and testers, filtered to each C++ target's stem, and ops alone for each 08-Python module target
  (its Lite form's 88-line cap); 05-extraction.py lite --check on each 02-08 target's row: every Basic, Advanced or
  notebook-selected operation grab prints in more than 88 lines, printing and blank lines not counted, has a Lite form or a note;
- for a package id or a changed library file, 08-migration.py --check: no file the package owns or the change touches has
  conversion or spelling work left (user decision 2026-12-20; its Lite forms are the extraction lite stages);
- 02-integration.py, with --sanitizers when a target lies in 01-Core, apart from the fixtures of the 01-Core testers this
  run takes in full mode, which sanitize them themselves (--sanitized-by; user decision 2026-12-24);
- quick mode of every other unchanged tester one of whose C++ files includes a target, directly or through other headers,
  or whose Python text (its own, or a `_NN_*.py` module's it names) names a header that does, for a source it generates;
- full mode of every other changed tester (its entry, a C++ file or a module of its own: edited() of _00_inputs.py) and of every 00-Tools tester whose docstring names a changed script;
- 03-workspace.py --check, 03-consistency.py and its --braces on the C++ targets;
- each --also stage, a shell command run from the tree root (a compile inside it goes through _00_memory_cap.py).

At most --jobs stages run at once (default 3); every tester still waits for its memory in the gate itself, so the
bound only limits the load on the CPUs. A stage writes one log (default ~/.cache/cp-checks/<id>/<stage>.log, on disk)
and ends with a line `PASS|FAIL <stage> exit=<code> wall=<s>s compile=<s>s run=<s>s log=<path>`, the last two summed
over its TIMING lines, followed by each distinct `  OVERHALF ...` line of its log and `  MEMORY peak=<MB>MB`, the
largest MEMORY peak it printed; the totals follow. Every file the stages build or read (the targets, the testers'
C++ files and the include closure of both, every library header when integration runs, the testers and the scripts
the stages run with the test modules they import), as far as git tracks or would track it, is hashed before and after the run: a changed file prints
`FAIL changed during the run: <file>` and exit 1, so no result mixes two versions. --only reruns the stages whose
name matches; --list prints the commands and runs nothing. Exit 1 when a stage fails or --only matches none.

--coverage HEADER (05-testing.md, Coverage): each of the header's testers in full mode (seed 1) without its sanitized
builds and, where its checks do not depend on the build, without its optimized scalar one (CP_TEST_COVERAGE=1,
sanitized_builds() and covering() of _00_cpp_test_runner.py), built twice through
compiler wrappers this command writes: `g++ -O1 --coverage` read by the gcov of the same version for
lines never executed and for function bodies with no counter in any build (an inline function no test calls, a template or member none instantiates),
and `clang++ -O1 -fprofile-instr-generate -fcoverage-mapping` (no -g, sanitizers or -Werror) merged by llvm-profdata
and read by llvm-cov of clang's version for branches with an outcome never taken (summed over a function's instantiations;
regions of one function that share a source range, such as a macro's uses, stay apart), both restricted to the header's own
lines and its Lite form's, each listed apart. A tester clang cannot build (a compile g++ passed) prints `SKIP ... clang++ could not build` with clang's errors,
and gcov's branch arcs stand in. A Python module (08-Python) runs its testers under `python3 -m trace --count --missing --file`
(CPython; --file sums the testers' counts) for its lines never reached. The listing and every command go to the log and to <logs>/coverage-<stem>.txt;
exit 1 when a tool is missing or a build or run fails. Tester: 00-Tools/21-checks_tester.py; evidence: Docs/00-parallel.md.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import hashlib
import html
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import sysconfig
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
TESTS = '96-Local Testing/'
TIMING = re.compile(r'^TIMING .* compile=([\d.]+)s run=([\d.]+)s', re.M)
OVERHALF = re.compile(r'^(?:OVERHALF|NOTE [^:]+: compile the copy lists) .+$', re.M)  # the second: 09-overview.py check
PEAK = re.compile(r'^MEMORY peak=(\d+)MB', re.M)
LIBRARY = re.compile(r'0[1-7]-[^/]+/(?!99[89]-)[^/]+\.hpp')  # library headers, aggregates apart
MODULE_PATH = re.compile(r'08-Python/(?!99[89]-)\d{3}-[^/]+\.py')  # library modules, aggregates apart
LITE = re.compile(r'_lite(?=\.(?:hpp|py)$)')
VERSION = re.compile(r'\b(\d+\.\d+(?:\.\d+)?)\b')
sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
sys.path.insert(0, str(ROOT / TESTS))
import _00_layout  # noqa: E402
from _00_cpp_test_runner import cpp_tokens, printing_tokens  # noqa: E402
from _00_inputs import closure, edited, includers, users, watched  # noqa: E402, F401


def core_full(target):
    """Whether a target is a Core full header: a non-mini 01-Core header other than the template, debug and Debug Lite."""
    folder, _, name = target.partition('/')
    return (folder == '01-Core' and bool(re.fullmatch(r'\d{2}-[^/]+\.hpp', name)) and 'mini' not in name
            and not name.endswith('_lite.hpp') and name not in ('01-template.hpp', '02-debug.hpp'))


def header_of(target):
    """The header or module a Lite form belongs to (03-cpp.md, Lite Forms); any other target itself."""
    return LITE.sub('', target)


def form_of(target):
    """The path a header's or module's Lite form takes."""
    return re.sub(r'(?=\.(?:hpp|py)$)', '_lite', header_of(target), count=1)


def targets_of(root, key):
    """The header targets and support targets of a package."""
    import plan
    found = next((p['targets'] + p['support_targets'] for p in plan.load(root)['packages'] if p['id'] == key), [])
    if not found:
        raise SystemExit(f'{key}: no package of that id with targets')
    return found


def git_paths(root, *args):
    r = subprocess.run(['git', *args, '-z'], cwd=root, capture_output=True, text=True)
    return [p for p in r.stdout.split('\0') if p] if r.returncode == 0 else []


def changed_files(root):
    """Paths that differ from the merge base with master (committed on the branch) or from HEAD, untracked ones included."""
    base = subprocess.run(['git', 'merge-base', 'master', 'HEAD'], cwd=root, capture_output=True, text=True).stdout.strip()
    return sorted({*(git_paths(root, 'diff', '--name-only', '--no-renames', base) if base else ()),
                   *git_paths(root, 'diff', '--name-only', '--no-renames', 'HEAD'), *git_paths(root, 'ls-files', '--others', '--exclude-standard')})


def changed_headers(root, changed):
    """The library headers among the changed files that still exist."""
    return [p for p in changed if LIBRARY.fullmatch(p) and (root / p).is_file()]


def overviews(root, headers, changed):
    """[(stage name without ` overview`, arguments of `09-overview.py check`)]: the documents with an Overview that belong to a header or
    changed themselves, and each header without one whose pieces another document's copy list takes; every document when the
    template or the debug header changed, since each example is compiled after them."""
    docs = {f'{p.parent.parent.name}/{p.stem}.hpp': text for p in sorted(root.glob('0[1-7]-*/Docs/[0-9]*.md'))
            if '\n## Overview\n' in (text := p.read_text(encoding='utf-8', errors='replace'))}
    if docs and {'01-Core/01-template.hpp', '01-Core/02-debug.hpp'} & {*headers, *changed}:
        return [('every', [])]
    whole = [h for h in docs if h in headers or f'{h.split("/")[0]}/Docs/{Path(h).stem}.md' in changed]
    cited = [h for h in dict.fromkeys(headers) if h not in docs and any(f'<code>{html.escape(h)}</code></a>' in t for t in docs.values())]
    return [(Path(h).stem, [f'{h.split("/")[0]}/Docs/{Path(h).stem}.md']) for h in whole] + [(Path(h).stem, [h]) for h in cited]


def recorded(root, header, forms=False):
    """The newest commit of HEAD's history whose blob of a header (forms: and of its Lite form, where it has one) the evidence
    covers: named by a `Coverage run` line, or tied to such a blob by `Machine code` lines (plan.alike); None without one."""
    import plan
    if not header.endswith('.hpp'):
        return None
    doc = root / header.split('/')[0] / 'Docs' / f'{Path(header).stem}.md'
    text = doc.read_text(errors='replace') if doc.is_file() else ''
    covered = {k: plan.alike(text, re.findall(rf'Coverage run \(\d{{4}}-\d\d-\d\d, {k} blob `([0-9a-f]{{12}})`', text), kind=k) for k in ('header', 'lite')}
    git = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True).stdout.strip()
    blob = lambda c, f: git('rev-parse', '--verify', '--quiet', f'{c}:{f}')[:12]
    files = [header, form_of(header)] if forms else [header]
    commits = ['HEAD', *(f'{c}^' for c in git('rev-list', '-n', '50', 'HEAD', '--', *files).split())]  # each blob the header had
    found = next((c for c in commits if blob(c, header) in covered['header'] and (not forms or blob(c, form_of(header)) in {'', *covered['lite']})), None)
    return found and git('rev-parse', found)


def moved_base(root, header):
    """The commit of recorded() whose blocks the working tree's header and Lite form still hold with the same code, when their
    order, spacing, labels or comments changed since (_00_layout.moved), else None: then `06-compare.py same --moved` decides
    whether the header's tests and coverage run (05-testing.md, Coverage; user decision 2026-12-23)."""
    if (base := recorded(root, header, True)) is None:
        return None
    changed = False
    for f in (header, form_of(header)):
        then = subprocess.run(['git', 'show', f'{base}:{f}'], cwd=root, capture_output=True, text=True)
        if (then.returncode == 0) != (root / f).is_file():
            return None
        if then.returncode == 0 and (now := (root / f).read_text(errors='replace')) != then.stdout:
            if _00_layout.moved(then.stdout, now):
                return None
            changed = True
    return base if changed else None


def printing_base(root, header):
    """The newest commit of HEAD's history whose header blob the evidence covers (named by a `Coverage run` line, or tied
    to such a blob by `Machine code` lines: plan.alike) when the working tree's header differs from it only in printing
    code and access labels (comment-stripped tokens, printing_tokens) and its Lite form is unchanged, else None: then
    `06-compare.py same --printing` decides whether its coverage stage runs (05-testing.md, Coverage; user decision
    2026-12-20)."""
    if (base := recorded(root, header)) is None:
        return None
    git, form = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True).stdout, form_of(header)
    then = subprocess.run(['git', 'show', f'{base}:{form}'], cwd=root, capture_output=True)
    if (then.stdout if then.returncode == 0 else None) != ((root / form).read_bytes() if (root / form).is_file() else None):
        return None

    def rest(text):
        t = [x for x, *_ in cpp_tokens(text)]
        drop = printing_tokens(t) | {k + d for k in range(len(t) - 1) if t[k] in ('public', 'protected', 'private') and t[k + 1] == ':' for d in (0, 1)}
        return [x for k, x in enumerate(t) if k not in drop]
    old, now = git('show', f'{base}:{header}').decode(errors='replace'), (root / header).read_text(errors='replace')
    return base if now != old and rest(now) == rest(old) else None


def stages(root, targets, changed, also=(), logs=Path('logs'), package=None, only=''):
    """[(name, command, environment, after)] in the order of the docstring: after is None, the name of the stage it waits
    for, or (that name, True) for a stage skipped when that one passed (one waiting for a skipped stage is skipped too); `package` joins the changed library files in its migration stage,
    and `only` (--only) the choice of the fixtures integration leaves to testers: main() keeps the stages it matches."""
    import plan
    py, out = sys.executable, []
    add = lambda name, command, env=None, after=None: out.append((name, command, env or {}, after))
    owner = {t: x for x in reversed(targets) for t in plan.tests_for(root, x) if t.endswith('_tester.py')}
    own = sorted(owner)
    short = lambda t: Path(t).name.removesuffix('_tester.py')
    cpp = [x for x in targets if x.endswith('.hpp')]
    proof = {}  # header -> the stage that proves its change moves or prints only
    rewritten = edited(root, changed)
    for x in dict.fromkeys(map(header_of, cpp)):
        stem = Path(x).stem
        tester = f'{TESTS}{Path(x).parent.name}/{stem}_tester.py'
        if not LIBRARY.fullmatch(x) or not (root / tester).is_file():
            continue
        same = lambda kind, base: [py, TESTS + '06-compare.py', 'same', x, f'--{kind}', '--base', base, '--tester', tester]
        if tester not in rewritten and (base := moved_base(root, x)):  # moved only: proved, tests and coverage skip
            proof[x] = f'{stem} moved'
            add(proof[x], same('moved', base))
        elif base := printing_base(root, x):  # printing only: proved, coverage skips
            proof[x] = f'{stem} printing'
            add(proof[x], same('printing', base))
    for t in own:
        unless = (proof[x], True) if proof.get(x := header_of(owner[t]), '').endswith(' moved') else None
        if owner[t].endswith('.py'):
            add(f'{short(t)} full', [py, t, '--mode', 'full', '--seed', '1'])
            add(f'{short(t)} stress', [py, t, '--mode', 'stress', '--seed', '1'], None, f'{short(t)} full')
            continue
        floor = 'quick' if core_full(owner[t]) else 'full'
        add(f'{short(t)} full g++', [py, t, '--mode', 'full', '--seed', '1'], {'CXX': 'g++'}, unless)
        add(f'{short(t)} {floor} g++-14', [py, t, '--mode', floor, '--seed', '1'], {'CXX': 'g++-14'}, unless)
        add(f'{short(t)} stress', [py, t, '--mode', 'stress', '--seed', '1'], {'CXX': 'g++'}, f'{short(t)} full g++')
    for x in dict.fromkeys(map(header_of, targets)):  # a Lite form is covered in its header's stage
        stem = Path(x).stem
        if LIBRARY.fullmatch(x) or MODULE_PATH.fullmatch(x):
            add(f'{stem} coverage', [py, TESTS + '07-checks.py', '--coverage', x, '--logs', str(logs)], None, (proof[x], True, True) if x in proof else None)
    for name, arg in overviews(root, list(map(header_of, targets)), changed):
        add(f'{name} overview', [py, TESTS + '09-overview.py', 'check', *arg])
    for x in dict.fromkeys(map(header_of, cpp)):  # a Lite form's cap is checked with its header's row
        for part in ('ops', 'testers'):
            add(f'extraction {part} {Path(x).stem}', [py, TESTS + '05-extraction.py', part, '--mode', 'full', '--filter', Path(x).stem])
    for x in dict.fromkeys(x for x in map(header_of, targets) if MODULE_PATH.fullmatch(x)):  # the 88-line cap of its Lite form
        add(f'extraction ops {Path(x).stem}', [py, TESTS + '05-extraction.py', 'ops', '--mode', 'full', '--filter', x.removesuffix('.py')])
    for x in dict.fromkeys(x for x in map(header_of, targets) if re.match(r'0[2-8]-', x) and (LIBRARY.fullmatch(x) or MODULE_PATH.fullmatch(x))):
        add(f'extraction lite {Path(x).stem}', [py, TESTS + '05-extraction.py', 'lite', '--check', '--filter', x])  # its operations over 88 lines have forms
    lib = [p for p in changed if re.match(r'0[1-8]-[^/]+/', p)]  # library files, not root files such as 01-prompts.md
    if package or lib:  # the conversion and spelling work the package owns or the change touches is done (user decision 2026-12-20)
        add('migration', [py, TESTS + '08-migration.py', '--check', *filter(None, [package]), *(['--changed', *lib] if lib else [])])
    scripts = [re.compile(rf'(?<![\w-]){re.escape(Path(p).stem)}(?![\w-])') for p in changed if p.endswith('.py') and not p.endswith('_tester.py')]
    names = lambda t: any(s.search(ast.get_docstring(ast.parse((root / t).read_text(errors='replace'))) or '') for s in scripts)
    whole = sorted({t for t in map(lambda q: str(q.relative_to(root)), (root / TESTS / '00-Tools').glob('*_tester.py')) if names(t)}
                   | rewritten - set(own))
    # the Core testers of this run in full mode sanitize their own fixtures (user decision 2026-12-24), but one that a `moved` stage may skip
    core = sorted({Path(t).name[:2] for t in {*own, *whole} if t.startswith(TESTS + '01-Core/') and (root / '01-Core' / f'{short(t)}.hpp').is_file()
                   and not proof.get(header_of(owner.get(t, '')), '').endswith(' moved')
                   and re.search(only, f'{short(t)} {"whole" if t in whole else "full g++"}')})
    add('integration', [py, TESTS + '02-integration.py', *(['--sanitizers', *(['--sanitized-by', ','.join(core)] if core else [])]
                                                          if any(x.startswith('01-Core/') for x in targets) else [])])
    for t in sorted(users(root, cpp) - set(own) - set(whole)):
        add(f'{short(t)} quick', [py, t, '--mode', 'quick', '--seed', '1'])
    for t in whole:
        add(f'{short(t)} whole', [py, t, '--mode', 'full'])
    add('workspace', [py, '97-Online Testing/03-workspace.py', '--check'])
    add('consistency', [py, TESTS + '03-consistency.py'])
    if cpp:
        add('braces', [py, TESTS + '03-consistency.py', '--braces', *cpp])
    for item in also:
        name, _, command = item.partition('=')
        if not name or not command:
            raise SystemExit(f'--also {item!r}: write NAME=COMMAND')
        add(name, ['bash', '-c', command])
    names = [s[0] for s in out]
    if len(set(names)) != len(names):
        raise SystemExit(f'two stages share a name: {sorted(n for n in set(names) if names.count(n) > 1)}')
    return out


LOG_NAME = r'[^\w.+-]+'  # what a stage's name loses in its log's


def fingerprint(root, paths):
    """{path: SHA-256 of its bytes, or None when it is missing}."""
    out = {}
    for p in paths:
        try:
            out[p] = hashlib.sha256((root / p).read_bytes()).hexdigest()
        except OSError:
            out[p] = None
    return out


def differing(log):
    """What a failed printing or moved stage found, from its log: the functions or blocks that differ, at most eight named, else its last line."""
    lines = log.read_text(errors='replace').splitlines()
    names = list(dict.fromkeys(l.strip() for l in lines if re.match(r'    (?!\.\.\. )\S', l)))
    if not names:
        return next((l for l in reversed(lines) if l.strip() and not l.startswith('MEMORY ')), 'no output')
    return f'{len(names)} found to differ: ' + '; '.join(n[:160] for n in names[:8]) + (' ...' if len(names) > 8 else '')


def run(root, plan_, logs, jobs, again=''):
    """Run the stages, at most ``jobs`` at once and each after the stage it waits for; print a line per stage and the totals. True when all
    passed. A stage after (stage, True) is skipped when that one passed; after (stage, True, True) it is also held when that one
    failed (user decision 2026-12-24: the cause first, before hours of coverage): the run is then incomplete, and ends with the
    command, ``again`` with the stage's name, that starts it."""
    logs.mkdir(parents=True, exist_ok=True)
    ended, results, skipped, held, running, lock, begun = {name: threading.Event() for name, *_ in plan_}, {}, {}, [], set(), threading.Lock(), time.monotonic()

    def one(name, command, env, after):
        after, skip, hold = (*after, False)[:3] if isinstance(after, tuple) else (after, False, False)
        if after in ended:
            ended[after].wait()
        log, start = logs / (re.sub(LOG_NAME, '_', name) + '.log'), time.monotonic()
        if after in skipped or skip and results.get(after, (1,))[0] == 0:
            skipped[name] = why = skipped.get(after, after)  # the stage that proved the change moves or prints only
            only = 'moves only' if why.endswith(' moved') else 'prints only'
            log.write_text(f'SKIP {name}: {why} passed, the change {only}; its Machine code lines go into the evidence\n')
            results[name] = (0, 0.0, 0.0, 0.0)
            print(f'SKIP {name}: {why} passed ({only}) log={log}', flush=True)
            ended[name].set()
            return
        if hold and results.get(after, (0,))[0]:
            held.append(name)
            log.write_text(f'HELD {name}: {after} failed\n')
            results[name] = (0, 0.0, 0.0, 0.0)
            print(f'HELD {name}: {after} failed, {differing(logs / (re.sub(LOG_NAME, "_", after) + ".log"))}', flush=True)
            ended[name].set()
            return
        with slots, open(log, 'wb') as sink:
            start = time.monotonic()
            process = subprocess.Popen(command, cwd=root, env=dict(os.environ, **env), stdout=sink, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            with lock:
                running.add(process.pid)
            code = process.wait()
            with lock:
                running.discard(process.pid)
        text = log.read_text(errors='replace')
        wall, times, peaks = time.monotonic() - start, TIMING.findall(text), [int(p) for p in PEAK.findall(text)]
        results[name] = (code, wall, sum(float(c) for c, _ in times), sum(float(r) for _, r in times))
        print(f'{"PASS" if code == 0 else "NOTE" if name in deciding else "FAIL"} {name} exit={code} wall={wall:.0f}s compile={results[name][2]:.0f}s run={results[name][3]:.0f}s log={log}'
              + ''.join(f'\n  {line}' for line in dict.fromkeys(OVERHALF.findall(text))) + (f'\n  MEMORY peak={max(peaks)}MB' if peaks else ''), flush=True)
        ended[name].set()

    deciding = {after[0] for *_, after in plan_ if isinstance(after, tuple)}  # a printing stage: its exit only chooses the stages that run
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
    failed = [name for name, *_ in plan_ if results[name][0] and name not in deciding]
    print(f'{"FAIL" if failed else "HELD" if held else "PASS"} {len(plan_) - len(failed) - len(held)} of {len(plan_)} stages passed in {time.monotonic() - begun:.0f}s wall; '
          f'stages together wall={sum(r[1] for r in results.values()):.0f}s compile={sum(r[2] for r in results.values()):.0f}s run={sum(r[3] for r in results.values()):.0f}s'
          + (f'; failed: {", ".join(failed)}' if failed else '') + (f'; held: {", ".join(held)}' if held else ''), flush=True)
    for name in held:
        print(f'  find why the code differs; if the difference is real, start the stage: {again} --only {shlex.quote(f"^{name}$")}', flush=True)
    return not failed and not held


def checked(root, plan_, targets, logs, jobs, again=''):
    """run() between two hashings of the files watched() names; True when every stage passed and no file changed."""
    files = watched(root, plan_, targets)
    before = fingerprint(root, files)
    print(f'HASH {len(files)} files the stages build or read', flush=True)
    ok = run(root, plan_, logs, jobs, again)
    moved = [f for f, h in fingerprint(root, files).items() if h != before[f]]
    for f in moved:
        print(f'FAIL changed during the run: {f}', flush=True)
    if not moved:
        print(f'PASS {len(files)} files unchanged during the run', flush=True)
    return ok and not moved


def version(command):
    """The first dotted version number a command prints, or None when it does not run."""
    try:
        r = subprocess.run(command, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = VERSION.search(r.stdout if r.returncode == 0 else '')
    return m and m[1]


def matching(names, want, flag='--version'):
    """The first of the tools ``names`` on PATH whose version is ``want``, or None."""
    return next((path for name in names if (path := shutil.which(name)) and version([path, flag]) == want), None)


GCC_WRAPPER = '''#!/bin/bash
# covg++ (07-checks.py --coverage): g++ --coverage at -O1 in place of -O2 and -O3 (the counters go in before the optimizer)
# and -Wno-error last (the instrumentation makes GCC warn falsely inside libstdc++; the testers' own builds keep -Werror);
# after a build its notes files (.gcno) are copied under $GCOV_PREFIX beside the counts (.gcda) its binaries write, since
# the tester deletes its build directory. Without -fkeep-inline-functions, an inline function no test calls has no counter
# and stands under UNEMITTED; with it the builds of 07-modint took ten times as long and more (user decision 2026-12-25).
out=; prev=; args=()
for a in "$@"; do [ "$prev" = -o ] && out=$a; prev=$a; case "$a" in -O2|-O3|-Ofast) args+=(-O1);; *) args+=("$a");; esac; done
{gxx} --coverage "${{args[@]}}" -Wno-error
code=$?
if [ $code = 0 ] && [ -n "$out" ] && [ -n "$GCOV_PREFIX" ]; then
    src=$(dirname "$(realpath -m "$out")")
    if compgen -G "$src/*.gcno" > /dev/null; then mkdir -p "$GCOV_PREFIX$src" && cp -u "$src"/*.gcno "$GCOV_PREFIX$src/"; fi
fi
exit $code
'''
CLANG_WRAPPER = '''#!/bin/bash
# covclang++ (07-checks.py --coverage): clang++ with source-based coverage at -O1 in place of -O2 and -O3, without -g,
# sanitizers, -Werror or warnings (none changes a source-based count); answers -dumpversion as g++ does (testers ask for
# GCC 14 or later), copies each linked binary under $CP_COV_BIN (the tester deletes its build directory) and appends a
# failed compile or link to $CP_COV_FAILS (a -fsyntax-only probe may fail by design; one killed at the memory cap, 137
# or a part of it reported killed, says
# nothing about what clang can build and fails the stage).
case "$1" in -dumpversion|-dumpfullversion) exec {gxx} "$1";; esac
unit=; syntax=; out=; prev=; args=()
for a in "$@"; do
    [ "$a" = -c ] && unit=1; [ "$a" = -fsyntax-only ] && syntax=1; [ "$prev" = -o ] && out=$a; prev=$a
    case "$a" in -Werror|-Werror=*|-g|-g[0-9]|-fsanitize=*|-fno-sanitize-recover=*|-fsanitize-recover=*) ;; -O2|-O3|-Ofast) args+=(-O1);; *) args+=("$a");; esac
done
err=$(mktemp)
{clang} -fprofile-instr-generate -fcoverage-mapping -fconstexpr-steps=2000000000 -w -Qunused-arguments "${{args[@]}}" 2> "$err"
code=$?
cat "$err" >&2
if [ $code != 0 ] && [ $code != 137 ] && ! grep -q 'unable to execute command: Killed' "$err" && [ -z "$syntax" ] && [ -n "$CP_COV_FAILS" ]; then {{ printf 'COMMAND %s\\n' "$*"; head -n 20 "$err"; }} >> "$CP_COV_FAILS"; fi
rm -f "$err"
if [ $code = 0 ] && [ -z "$unit" ] && [ -z "$syntax" ] && [ -n "$out" ] && [ -x "$out" ] && [ -n "$CP_COV_BIN" ]; then
    d=$(mktemp -d "$CP_COV_BIN/XXXXXX") && cp "$out" "$d/"
fi
exit $code
'''


QUALS = r'(?:\s*(?:const|volatile|noexcept|override|final|mutable|&&?|->[^;{}]*))*'


def bodies(text):
    """(first, last) lines of each function body outside another one: a `{` at namespace or class scope that follows a
    parameter list's `)` (with qualifiers, a trailing return type, a trailing requires-clause or a member initializer
    list between, its initializers in parentheses or braces), a requires expression's apart; comments, literals and
    preprocessor lines are skipped."""
    blank = lambda m: re.sub(r'[^\n]', ' ', m[0])
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', blank, text, flags=re.S)
    code = re.sub(r'(?m)^[ \t]*#(?:.*\\\n)*.*', blank, code)
    out, stack = [], []  # the offset of an open function body, else None
    for m in re.finditer(r'[{}]', code):
        if m[0] == '{':
            before = code[:m.start()].rstrip()
            outer = not any(x is not None for x in stack)
            head = (re.search(r'\)' + QUALS + '$', before) and not re.search(r'\brequires\s*\([^()]*\)$', before)  # a requires expression
                    or re.search(r'\)' + QUALS + r'\s*requires\s+(?!requires\b)[^;{}]*$', before)  # a trailing requires-clause
                    or re.search(r'\)' + QUALS + r'\s*:\s*(?:[\w:<>]+\s*(?:\([^;{}]*\)|\{[^;{}]*\})\s*,?\s*)+$', before))  # initializers
            stack.append(m.start() if outer and head else None)
        elif stack and (start := stack.pop()) is not None:
            out.append((code.count('\n', 0, start) + 1, code.count('\n', 0, m.start()) + 1))
    return out


def regions(functions, ours):
    """{(file, line, column, end line, end column, j, n): [times true, times false]} of the branch regions in llvm-cov's function
    records, each summed over a function's instantiations: the j-th of the n regions a function has at one source range (the
    operands of an assertion, a macro's uses) stays apart from the others, so none hides an outcome another never takes."""
    out = {}
    for f in functions:
        spots = {}
        for ls, cs, le, ce, t, fl, file, *_ in f['branches']:
            if g := ours(f['filenames'][file]):
                spots.setdefault((g, ls, cs, le, ce), []).append((t, fl))
        for spot, counts in spots.items():
            for j, (t, fl) in enumerate(counts, 1):
                v = out.setdefault((*spot, j, len(counts)), [0, 0])
                v[0], v[1] = v[0] + t, v[1] + fl
    return out


class Coverage:
    """The coverage run of one header or module with its Lite form (module docstring, --coverage); ``say`` prints to the
    log and keeps the line for the listing."""

    def __init__(self, root, target, logs):
        self.root, self.target, self.logs, self.lines = root, header_of(target), logs, []
        self.path, self.stem = (root / self.target).resolve(), Path(self.target).stem
        self.files = [self.target] + [f for f in (form_of(self.target),) if (root / f).is_file()]
        self.paths = {str((root / f).resolve()): f for f in self.files}
        self.source = {f: (root / f).read_text(errors='replace').split('\n') if (root / f).is_file() else [] for f in self.files}

    def say(self, line=''):
        print(line, flush=True)
        self.lines.append(line)

    def rows(self, rows):
        for row in rows:
            self.say(row)

    def ours(self, name, cwd):
        """The file of this run (the header or its Lite form) that a file name a tool reports is (relative to cwd, the
        compile's directory, when not absolute), or None."""
        return self.paths.get(os.path.realpath(os.path.join(cwd, name)))

    def text(self, f, line, start=1, end=None):
        source = self.source[f]
        row = source[line - 1] if 0 < line <= len(source) else ''
        return ((row[start - 1:end - 1] if end else row[start - 1:]).strip() or row.strip())[:110]  # a macro's branch spans no text of its own

    def tester(self, tester, env, label):
        """Run one tester in full mode with env; True when it passed."""
        command = [sys.executable, tester, '--mode', 'full', '--seed', '1']
        self.say(f'COMMAND {label}: ' + ' '.join(f'{k}={shlex.quote(str(v))}' for k, v in env.items()) + ' ' + shlex.join(command))
        code = subprocess.run(command, cwd=self.root, env=dict(os.environ, **env), stdin=subprocess.DEVNULL).returncode
        self.say(f'{"PASS" if code == 0 else "FAIL"} {label} {tester} exit={code}')
        return code == 0

    def tool(self, command, label, **kw):
        self.say(f'COMMAND {label}: {shlex.join(map(str, command))}')
        return subprocess.run(command, capture_output=True, text=True, **kw)

    def cpp(self, testers, work):
        common = dict(CCACHE_DISABLE='1', CP_TEST_CACHE='0', CP_TEST_COVERAGE='1', CP_TEST_PREFLIGHT='0')
        gxx = shutil.which('g++')
        full = gxx and version([gxx, '-dumpfullversion'])
        gcov = full and matching([f'gcov-{full.split(".")[0]}', 'gcov'], full)
        clang = shutil.which('clang++')
        cv = clang and version([clang, '--version'])
        major = cv and cv.split('.')[0]
        profdata, llvmcov = (cv and matching([f'{name}-{major}', name], cv) for name in ('llvm-profdata', 'llvm-cov'))
        missing = [what for what, have in ((f'g++', gxx), (f'gcov {full}', gcov), ('clang++', clang), (f'llvm-profdata {cv}', profdata), (f'llvm-cov {cv}', llvmcov)) if not have]
        if missing:
            self.say(f'FAIL coverage {self.target}: missing {", ".join(missing)} (setup-check lists the install commands)')
            return False
        bin_ = work / 'bin'
        bin_.mkdir()
        for name, text in (('covg++', GCC_WRAPPER.format(gxx=shlex.quote(gxx))), ('covclang++', CLANG_WRAPPER.format(gxx=shlex.quote(gxx), clang=shlex.quote(clang)))):
            (bin_ / name).write_text(text)
            (bin_ / name).chmod(0o755)
        self.say(f'NOTE covg++ runs `{gxx} --coverage` at -O1 (g++ {full}); covclang++ runs `{clang} -fprofile-instr-generate -fcoverage-mapping '
                 f'-fconstexpr-steps=2000000000 -w -Qunused-arguments` at -O1 without -g, sanitizers or -Werror (clang {cv}); both are in {bin_}')
        data, prof, bins, fails = work / 'gcda', work / 'prof', work / 'clbin', work / 'clang-failures.txt'
        for d in (data, prof, bins):
            d.mkdir()
        ok = all([self.tester(t, dict(common, CXX=str(bin_ / 'covg++'), GCOV_PREFIX=str(data)), 'lines g++') for t in testers])
        clang_ok = [self.tester(t, dict(common, CXX=str(bin_ / 'covclang++'), LLVM_PROFILE_FILE=str(prof / '%4m.profraw'),
                                        CP_COV_BIN=str(bins), CP_COV_FAILS=str(fails)), 'branches clang++') for t in testers]
        skipped = not all(clang_ok) and fails.is_file() and fails.stat().st_size > 0
        if not all(clang_ok) and not skipped:
            ok = False
        counts, shapes, builds = {}, {}, 0
        for gcda in sorted(data.rglob('*.gcda')):
            r = subprocess.run([gcov, '-b', '-c', '--json-format', '--stdout', gcda.name], cwd=gcda.parent, capture_output=True, text=True)
            if r.returncode or not r.stdout.strip():
                self.say(f'FAIL gcov {gcda}: {r.stderr[-300:]}')
                ok = False
                continue
            builds += 1
            for doc in r.stdout.splitlines():
                record = json.loads(doc)
                for f in record['files']:
                    if not (mine := self.ours(f['file'], record.get('current_working_directory', ''))):
                        continue
                    for line in f['lines']:
                        n = line['line_number']
                        counts[mine, n] = counts.get((mine, n), 0) + line['count']
                        arcs = [b for b in line['branches'] if not b.get('throw')]
                        if arcs:
                            key = (mine, n, ' '.join(f"{b.get('source_block_id')}>{b.get('destination_block_id')}" for b in arcs))
                            shapes[key] = [x + b['count'] for x, b in zip(shapes.get(key, [0] * len(arcs)), arcs)]
        self.say(f'COMMAND lines: cd <each counts directory under {data}> && {gcov} -b -c --json-format --stdout <counts file>  (per line of {" and ".join(self.files)}, summed over the builds)')
        for f in self.files:
            never = sorted(n for g, n in counts if g == f and counts[g, n] == 0)
            self.say(f'LINES g++ {full} --coverage, gcov {full}: {sum(g == f for g, _ in counts)} lines of {f} with a counter in {builds} object files, {len(never)} never executed')
            self.rows([f'  {n}: {self.text(f, n)}' for n in never])
            dark = [(a, b) for a, b in bodies('\n'.join(self.source[f])) if not any((f, n) in counts for n in range(a, b + 1))]
            self.say(f'UNEMITTED g++ {full}: {len(dark)} function bodies of {f} with no counter in any build (no test calls or instantiates them, '
                     f'they run only in constant evaluation, or inlining leaves nothing of them)')
            self.rows([f'  {a}-{b}: {self.text(f, a)}' for a, b in dark])
        if skipped:
            reason = fails.read_text(errors='replace').strip().splitlines()
            self.say(f'SKIP branches clang++ {cv}: clang++ could not build a tester g++ builds (a clang-only reason, 03-cpp.md, Language); '
                     f'gcov branch arcs stand in. clang said:')
            self.rows([f'  | {line}' for line in reason[:40]])
            for f in self.files:
                one_sided = sorted((n, shape, c) for (g, n, shape), c in shapes.items() if g == f and 0 in c)
                self.say(f'BRANCHES gcov {full} arcs (stand-in): {sum(k[0] == f for k in shapes)} branch shapes of {f}, {len(one_sided)} with an arc never taken')
                self.rows([f'  {n}: arcs {" ".join(map(str, c))} ({shape})  {self.text(f, n)}' for n, shape, c in one_sided])
            return ok
        raws = sorted(prof.glob('*.profraw'))
        merged = work / 'merged.profdata'
        (work / 'profiles.txt').write_text(''.join(f'{p}\n' for p in raws))
        r = self.tool([profdata, 'merge', '-sparse', '-f', work / 'profiles.txt', '-o', merged], 'branches')
        if r.returncode:
            self.say(f'FAIL llvm-profdata: {r.stderr[-300:]}')
            return False
        branches, binaries = {}, sorted(p for p in bins.glob('*/*') if p.is_file())
        self.say(f'COMMAND branches: {llvmcov} export <each of the {len(binaries)} binaries under {bins}> -instr-profile={merged}  (per branch of {" and ".join(self.files)}, summed)')
        for b in binaries:
            r = subprocess.run([llvmcov, 'export', str(b), f'-instr-profile={merged}'], capture_output=True, text=True)
            if r.returncode:
                self.say(f'FAIL llvm-cov export {b}: {r.stderr[-300:]}')
                ok = False
                continue
            mine = regions(json.loads(r.stdout)['data'][0]['functions'], lambda name: self.ours(name, str(self.root)))
            for k, (t, fl) in mine.items():  # the merged profile already sums the binaries' runs, so binaries take the maximum
                v = branches.setdefault(k, [0, 0])
                v[0], v[1] = max(v[0], t), max(v[1], fl)
        for f in self.files:
            one_sided = [(k, v) for k, v in sorted(branches.items()) if k[0] == f and (not v[0] or not v[1])]
            self.say(f'BRANCHES clang++ {cv} -O1 source-based coverage, llvm-cov {cv}: {sum(k[0] == f for k in branches)} branches of {f} in {len(binaries)} binaries, '
                     f'{len(one_sided)} with an outcome never taken')
            self.rows([f'  {ls}:{cs}{f" ({j} of {n} here)" if n > 1 else ""} true={t} false={fl}  {self.text(f, ls, cs, ce if ls == le else None)}'
                       for (_, ls, cs, le, ce, j, n), (t, fl) in one_sided])
        return ok

    def python(self, testers, work):
        python = sys.executable if platform.python_implementation() == 'CPython' else shutil.which('python3')
        stdlib = sorted({sysconfig.get_paths()[k] for k in ('stdlib', 'platstdlib', 'purelib', 'platlib')})
        ok, trace = True, work / 'trace'
        for t in testers:
            command = [python, TESTS + '_00_memory_cap.py', '--', python, '-m', 'trace', '--count', '--missing', '--coverdir', str(trace), '--file', str(work / 'trace.counts'),
                       *(f'--ignore-dir={d}' for d in stdlib), t, '--mode', 'full', '--seed', '1']
            self.say(f'COMMAND lines CPython {platform.python_version()} trace: {shlex.join(command)}')
            code = subprocess.run(command, cwd=self.root, stdin=subprocess.DEVNULL).returncode
            self.say(f'{"PASS" if code == 0 else "FAIL"} lines {t} exit={code}')
            ok = ok and code == 0
        for f in self.files:  # --file sums the runs' counts, so the last report holds every tester's
            covers = sorted(trace.glob(f'*{Path(f).stem}.cover'))
            if ok and not covers:
                self.say(f'FAIL trace wrote no counts of {f}: does no tester import it in-process?')
                return False
            never = [k + 1 for k, row in enumerate(covers[0].read_text(errors='replace').split('\n')) if row.startswith('>>>>>> ')] if covers else []
            self.say(f'LINES CPython {platform.python_version()} trace: {len(never)} lines of {f} never reached')
            self.rows([f'  {n}: {self.text(f, n)}' for n in never])
        return ok

    def run(self):
        import plan
        testers = [t for t in plan.tests_for(self.root, self.target) if t.endswith('_tester.py')]
        blob = lambda f: subprocess.run(['git', 'hash-object', '--', f], cwd=self.root, capture_output=True, text=True).stdout.strip()[:12]
        self.say(f'COVERAGE {", ".join(f"{f} blob {blob(f)}" for f in self.files)} {date.today().isoformat()} testers {", ".join(testers) or "none"}')
        if not self.path.is_file() or not testers:
            self.say(f'FAIL coverage {self.target}: {"no such file" if not self.path.is_file() else "no tester"}')
            return 1
        self.logs.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=f'coverage-{self.stem}-', dir=self.logs) as work:  # on disk: counts of every build
            ok = (self.python if self.target.endswith('.py') else self.cpp)(testers, Path(work))
        listing = self.logs / f'coverage-{self.stem}.txt'
        self.say(f'{"PASS" if ok else "FAIL"} coverage {self.target}; listing {listing}')
        listing.write_text('\n'.join(self.lines) + '\n')
        return 0 if ok else 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('key', nargs='?', help='a package id of the plan (C03)')
    p.add_argument('--headers', nargs='+', metavar='PATH', help='these headers (paths from the root) instead of a plan id')
    p.add_argument('--coverage', metavar='HEADER', help='run the coverage stage of one header or module')
    p.add_argument('--jobs', type=int, default=3)
    p.add_argument('--only', help='run the stages whose name matches this regular expression')
    p.add_argument('--also', action='append', default=[], metavar='NAME=COMMAND')
    p.add_argument('--list', action='store_true')
    p.add_argument('--logs', type=Path)
    a = p.parse_args(argv)
    if a.jobs < 1:
        p.error('--jobs must be at least 1')
    if a.coverage:
        return Coverage(ROOT, a.coverage, (a.logs or Path.home() / '.cache/cp-checks/coverage').resolve()).run()
    if bool(a.key) == bool(a.headers):
        p.error('give a plan id or --headers, not both')
    if a.headers:
        bad = [h for h in a.headers if not (ROOT / h).is_file()]
        if bad:
            p.error(f'--headers: no such file under the root: {", ".join(bad)}')
    changed = changed_files(ROOT)
    found = a.headers or targets_of(ROOT, a.key)
    targets = list(dict.fromkeys([*found, *changed_headers(ROOT, changed)]))
    key = a.key or 'headers-' + hashlib.sha256('\0'.join(sorted(a.headers)).encode()).hexdigest()[:8]
    logs = (a.logs or Path.home() / '.cache/cp-checks' / key).resolve()
    plan_ = [s for s in stages(ROOT, targets, changed, a.also, logs, None if a.headers else a.key, a.only or '') if not a.only or re.search(a.only, s[0])]
    if not plan_:
        raise SystemExit(f'--only {a.only!r}: no stage matches')
    if a.list:
        for name, command, env, after in plan_:
            print(f'{name}: {" ".join(f"{k}={v}" for k, v in env.items())}{" " if env else ""}{shlex.join(command)}'
                  + (f'  (skipped if {after[0]} passes{", held if it fails" if len(after) > 2 else ""})' if isinstance(after, tuple) else f'  (after {after})' if after else ''))
        return 0
    again = shlex.join(['python3', '96-Local Testing/07-checks.py', *([a.key] if a.key else ['--headers', *a.headers])])
    return 0 if checked(ROOT, plan_, targets, logs, a.jobs, again) else 1


if __name__ == '__main__':
    raise SystemExit(main())
