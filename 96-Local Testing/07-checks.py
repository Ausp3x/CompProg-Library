#!/usr/bin/env python3
"""The final checks of a package, derived from its files and run side by side (05-testing.md, Package Checks).

usage: 07-checks.py <id> | --headers PATH... [--jobs N] [--only REGEX] [--list] [--also NAME=COMMAND]... [--logs DIR] [--all] [--again]
       07-checks.py --landing [--changed PATH...] [--jobs N] [--only REGEX] [--list] [--logs DIR] [--again]
       07-checks.py --landed [--changed PATH...]
       07-checks.py --coverage HEADER [--logs DIR]    (the coverage stage of one header, as a stage runs it)

Targets: the plan's targets and support targets of the package, or the --headers given, plus every
library header (0[1-7]-*/*.hpp, aggregates apart) changed against the merge base with master, committed, uncommitted or
untracked. Changed files: those that differ from that merge base or from HEAD, untracked ones included. Stages:
- each target's Python testers: for a contest header (02 to 07) quick mode on g++-14 (CXX) and one stress round on g++, its
  full modes standing in the landing run below; for any other target full mode on g++ and on g++-14 (quick mode there for a
  Core full header, a non-mini 01-Core header other than 01-template, 02-debug and a *_lite header), then one stress round
  once the g++ run has ended, whose builds it shares;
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
  the tests run and the coverage stage is held. A header that with its Lite form differs from the merge base only in `class`
  written as `typename` and in white space runs `<stem> typename`, 06-compare.py same against it, which decides the coverage
  stage alone, as `printing` does (user decision 2026-12-24);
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
- quick mode of every other unchanged tester one of whose C++ files includes a target outside 02 to 07 (those: the landing run), directly or through other headers,
  or whose Python text (its own, or a `_NN_*.py` module's it names) names a header that does, for a source it generates;
- full mode of every other changed tester (its entry, a C++ file or a module of its own: edited() of _00_inputs.py) and of every 00-Tools tester whose docstring names a changed script
  (_00_records.testers_of()); a changed tool script none names is printed as UNNAMED and fails the run;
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
name matches; --list prints the commands and runs nothing. Exit 1 when a stage fails or --only matches none. A passed run records itself, and
the shell hook refuses the same command on the same tree without --again (05-testing.md, Recorded Passes).

The landing run (05-testing.md, Landing Run; user decisions 2026-12-24) holds what need not run with every final check:
for each contest header changed against master (or among --changed, for files already committed there) its tester in full
mode on g++ and g++-14, or its `moved` stage, and the quick mode of each other tester that includes it, and in full mode
each changed contest or tool tester and each tool tester that names a changed tool. Every tester records its own pass with the
blobs of the files it read (_00_records.py), so --landing prints CARRY for a stage that already passed on the present files, in any
worktree but a pull request's, and runs the others; --landed runs nothing and compares with the files of HEAD, for
worktree.py --finish and land.py. --all puts these stages beside the final checks, for /merge-pr.

--coverage HEADER (05-testing.md, Coverage): each of the header's testers, a contest header's first in quick mode and in
full mode too only when quick mode leaves something that is neither an assertion's failure nor listed with a reason in the
header's document (_00_leftovers.py; the QUICK and MODES lines), any other's in full mode (seed 1), without its sanitized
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
import _00_leftovers  # noqa: E402
import _00_records  # noqa: E402
from _00_cpp_test_runner import cpp_tokens, printing_tokens  # noqa: E402
from _00_inputs import closure, edited, includers, users, watched  # noqa: E402, F401


def core_full(target):
    """Whether a target is a Core full header: a non-mini 01-Core header other than the template, debug and Debug Lite."""
    folder, _, name = target.partition('/')
    return (folder == '01-Core' and bool(re.fullmatch(r'\d{2}-[^/]+\.hpp', name)) and 'mini' not in name
            and not name.endswith('_lite.hpp') and name not in ('01-template.hpp', '02-debug.hpp'))


def contest(target):
    """Whether a target is a C++ header of 02 to 07 or its Lite form: its full modes, and the quick modes of the other testers that
    include it, run once on what lands (landing(); user decisions 2026-12-24), not with every final check."""
    return bool(LIBRARY.fullmatch(target)) and not target.startswith('01-')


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


def git_text(root, *args):
    return subprocess.run(['git', *args], cwd=root, capture_output=True, text=True).stdout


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
    template or the debug header changed, since each example is compiled after them. A tool document (`00-`) has an Overview of its own shape."""
    docs = {f'{p.parent.parent.name}/{p.stem}.hpp': text for p in sorted(root.glob('0[1-7]-*/Docs/[0-9]*.md'))
            if not p.name.startswith('00-') and '\n## Overview\n' in (text := p.read_text(encoding='utf-8', errors='replace'))}
    if docs and {'01-Core/01-template.hpp', '01-Core/02-debug.hpp'} & {*headers, *changed}:
        return [('every', [])]
    whole = [h for h in docs if h in headers or f'{h.split("/")[0]}/Docs/{Path(h).stem}.md' in changed]
    cited = [h for h in dict.fromkeys(headers) if h not in docs and any(f'<code>{html.escape(h)}</code></a>' in t for t in docs.values())]
    return [(Path(h).stem, [f'{h.split("/")[0]}/Docs/{Path(h).stem}.md']) for h in whole] + [(Path(h).stem, [h]) for h in cited]


def covers(root, header, commit, forms=False):
    """Whether the evidence covers a header's blob at a commit (forms: and its Lite form's, where it has one): named by a
    `Coverage run` line, or tied to such a blob by `Machine code` lines (plan.alike)."""
    import plan
    doc = root / header.split('/')[0] / 'Docs' / f'{Path(header).stem}.md'
    text = doc.read_text(errors='replace') if doc.is_file() else ''
    covered = {k: plan.alike(text, re.findall(rf'Coverage run \(\d{{4}}-\d\d-\d\d, {k} blob `([0-9a-f]{{12}})`', text), kind=k) for k in ('header', 'lite')}
    blob = lambda f: git_text(root, 'rev-parse', '--verify', '--quiet', f'{commit}:{f}').strip()[:12]
    return blob(header) in covered['header'] and (not forms or blob(form_of(header)) in {'', *covered['lite']})


def recorded(root, header, forms=False):
    """The newest commit of HEAD's history whose blob of a header the evidence covers (covers()), or None."""
    if not header.endswith('.hpp'):
        return None
    files = [header, form_of(header)] if forms else [header]
    commits = ['HEAD', *(f'{c}^' for c in git_text(root, 'rev-list', '-n', '50', 'HEAD', '--', *files).split())]  # each blob the header had
    found = next((c for c in commits if covers(root, header, c, forms)), None)
    return found and git_text(root, 'rev-parse', found).strip()


def changed_only(root, header, base, alike):
    """Whether a header or its Lite form differs from the commit base, and each only as alike(then, now) allows."""
    changed = False
    for f in (header, form_of(header)):
        then = subprocess.run(['git', 'show', f'{base}:{f}'], cwd=root, capture_output=True, text=True, errors='replace')
        if (then.returncode == 0) != (root / f).is_file():
            return False
        if then.returncode == 0 and (now := (root / f).read_text(errors='replace')) != then.stdout:
            if not alike(then.stdout, now):
                return False
            changed = True
    return changed


def moved_base(root, header):
    """The commit of recorded() whose blocks the working tree's header and Lite form still hold with the same code, when their
    order, spacing, labels or comments changed since (_00_layout.moved), else None: then `06-compare.py same --moved` decides
    whether the header's tests and coverage run (05-testing.md, Coverage; user decision 2026-12-23)."""
    base = recorded(root, header, True)
    return base if base and changed_only(root, header, base, lambda then, now: not _00_layout.moved(then, now)) else None


def typename_base(root, header):
    """The merge base with master when the header and its Lite form differ from it only in `class` written as `typename` and in
    white space, else None: then `06-compare.py same` decides whether its coverage stage runs (05-testing.md, Coverage; user
    decision 2026-12-24)."""
    import plan
    base = git_text(root, 'merge-base', 'master', 'HEAD').strip()
    return base if base and changed_only(root, header, base, lambda then, now: plan.spelling(then) == plan.spelling(now)) else None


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


def short(tester):
    return Path(tester).name.removesuffix('_tester.py')


def proofs(root, headers, rewritten):
    """{header: (kind, command)} of the headers whose change `06-compare.py same` may prove to need fewer checks: kind `moved`
    (neither tests nor coverage; not beside a changed tester), `printing` or `typename` (no coverage)."""
    out = {}
    for x in dict.fromkeys(map(header_of, headers)):
        tester = f'{TESTS}{Path(x).parent.name}/{Path(x).stem}_tester.py'
        if not LIBRARY.fullmatch(x) or not (root / tester).is_file():
            continue
        for kind, base_of in (('moved', moved_base), ('printing', printing_base), ('typename', typename_base)):
            if (kind != 'moved' or tester not in rewritten) and (base := base_of(root, x)):
                option = [] if kind == 'typename' else [f'--{kind}']
                out[x] = kind, [sys.executable, TESTS + '06-compare.py', 'same', x, *option, '--base', base, '--tester', tester]
                break
    return out


def stages(root, targets, changed, also=(), logs=Path('logs'), package=None, only=''):
    """[(name, command, environment, after)] in the order of the docstring: after is None, the name of the stage it waits
    for, or (that name, True) for a stage skipped when that one passed (one waiting for a skipped stage is skipped too); `package` joins the changed library files in its migration stage,
    and `only` (--only) the choice of the fixtures integration leaves to testers: main() keeps the stages it matches."""
    import plan
    py, out = sys.executable, []
    add = lambda name, command, env=None, after=None: out.append((name, command, env or {}, after))
    owner = {t: x for x in reversed(targets) for t in plan.tests_for(root, x) if t.endswith('_tester.py')}
    own = sorted(owner)
    cpp = [x for x in targets if x.endswith('.hpp')]
    rewritten = edited(root, changed)
    proof = {}  # header -> the stage that proves its change needs fewer checks
    for x, (kind, command) in proofs(root, cpp, rewritten).items():
        proof[x] = f'{Path(x).stem} {kind}'
        add(proof[x], command)
    for t in own:
        unless = (proof[x], True) if proof.get(x := header_of(owner[t]), '').endswith(' moved') else None
        if owner[t].endswith('.py'):
            add(f'{short(t)} full', [py, t, '--mode', 'full', '--seed', '1'])
            add(f'{short(t)} stress', [py, t, '--mode', 'stress', '--seed', '1'], None, f'{short(t)} full')
            continue
        if contest(owner[t]):  # full mode on both compilers: landing()
            add(f'{short(t)} quick g++-14', [py, t, '--mode', 'quick', '--seed', '1'], {'CXX': 'g++-14'}, unless)
            add(f'{short(t)} stress', [py, t, '--mode', 'stress', '--seed', '1'], {'CXX': 'g++'}, unless)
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
    whole = sorted({*_00_records.testers_of(root, changed)[0]} | rewritten - set(own))
    # the Core testers of this run in full mode sanitize their own fixtures (user decision 2026-12-24), but one that a `moved` stage may skip
    core = sorted({Path(t).name[:2] for t in {*own, *whole} if t.startswith(TESTS + '01-Core/') and (root / '01-Core' / f'{short(t)}.hpp').is_file()
                   and not proof.get(header_of(owner.get(t, '')), '').endswith(' moved')
                   and re.search(only, f'{short(t)} {"whole" if t in whole else "full g++"}')})
    add('integration', [py, TESTS + '02-integration.py', *(['--sanitizers', *(['--sanitized-by', ','.join(core)] if core else [])]
                                                          if any(x.startswith('01-Core/') for x in targets) else [])])
    for t in sorted(users(root, [x for x in cpp if not contest(x)]) - set(own) - set(whole)):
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


def landing(root, changed):
    """(stages, {stage name: header}, tool scripts no tester names): what must have passed on exactly the files that land
    (05-testing.md, Landing Run; user decisions 2026-12-24). The tester of each changed contest header in full mode on g++ and
    g++-14 (the dictionary names these; none where its `moved` stage passes), the quick mode of every other tester that
    includes one, and in full mode every changed contest or tool tester and every tool tester that names a changed tool."""
    import plan
    py, out, own, headers = sys.executable, [], set(), {}
    cpp, rewritten = [x for x in changed_headers(root, changed) if contest(x)], edited(root, changed)
    proof = {x: command for x, (kind, command) in proofs(root, cpp, rewritten).items() if kind == 'moved'}
    out += [(f'{Path(x).stem} moved', command, {}, None) for x, command in proof.items()]
    for x in dict.fromkeys(map(header_of, cpp)):
        for t in [t for t in plan.tests_for(root, x) if t.endswith('_tester.py') and t not in own]:
            own.add(t)
            for cxx in ('g++', 'g++-14'):
                headers[name := f'{short(t)} full {cxx}'] = x
                out.append((name, [py, t, '--mode', 'full', '--seed', '1'], {'CXX': cxx}, (f'{Path(x).stem} moved', True) if x in proof else None))
    tools, unnamed = _00_records.testers_of(root, changed)
    whole = {*tools, *(t for t in rewritten if re.match(TESTS + '0[02-7]-', t))} - own
    out += [(f'{short(t)} quick', [py, t, '--mode', 'quick', '--seed', '1'], {}, None) for t in sorted(users(root, cpp) - own - whole)]
    out += [(f'{short(t)} whole', [py, t, '--mode', 'full'], {}, None) for t in sorted(whole)]
    return out, headers, unnamed


def passed(root, stage, header, places, rev=None):
    """The record that stands for a landing stage: its own run on the present files (at the commit rev), or for a full mode of a
    header's tester the `06-compare.py same --moved` run against a version the evidence covers; else None."""
    _, command, env, _ = stage
    if r := _00_records.current(root, command[1], command[2:], dict(os.environ, **env), rev, places):
        return r
    script = TESTS + '06-compare.py'
    for place in places if header else ():
        for r in _00_records.records(place, script):
            base = (r['args'] + [''] * 5)[4]
            if r['args'] == ['same', header, '--moved', '--base', base, '--tester', command[1]]:
                if covers(root, header, base, True) and (r := _00_records.current(root, script, r['args'], r['env'], rev, places)):
                    return r
    return None


def land(root, changed, logs, jobs, only='', again=False, dry=False):
    """The landing run (--landing): the stages of landing() without a current record, or with ``again`` all; ``dry`` only lists them. True when nothing is missing after it."""
    plan_, headers, _ = landing(root, changed)
    changed_testers, places, todo = edited(root, changed), _00_records.stores(root), []
    for s in plan_:
        r = None if again else passed(root, s, None if s[1][1] in changed_testers else headers.get(s[0]), places)
        if not r:
            todo.append(s)
        elif not dry:
            print(f'CARRY {s[0]}: passed on these files {time.strftime("%Y-%m-%d %H:%M", time.localtime(r["time"]))}' + ''.join(f'\n  {x}' for x in r['skips']), flush=True)
    waited = {s[3][0] for s in todo if s[3]}
    todo = [s for s in todo if (not s[0].endswith(' moved') or s[0] in waited) and re.search(only, s[0])]
    if dry:
        show(todo)
        return True
    ok = not todo or checked(root, todo, [], logs, jobs)
    return ok and (bool(only) or landed(root, changed))


def unknown(root, paths):
    """The paths that are no file and never were one in git's history (a deleted file lands too)."""
    return [p for p in paths if not (root / p).is_file() and not subprocess.run(['git', 'log', '-1', '--format=%H', '--', p], cwd=root, capture_output=True, text=True).stdout]


def landed(root, changed, rev=None):
    """--landed: name each landing stage without a record on the files that land (at the commit rev) and each changed tool no tester names; True when there is none."""
    import plan
    plan_, headers, unnamed = landing(root, changed)
    changed_testers, places = edited(root, changed), _00_records.stores(root)
    needed = [s for s in plan_ if not s[0].endswith(' moved')]
    found = {s[0]: passed(root, s, None if s[1][1] in changed_testers else headers.get(s[0]), places, rev) for s in needed}
    missing = [name for name, r in found.items() if not r]
    print(''.join(f'NOTE {name} passed, but for: {x}\n' for name, r in found.items() if r for x in r['skips'])
          + ''.join(f'NOTE {x} has no tester: nothing ran for it\n' for x in dict.fromkeys(header_of(x) for x in changed_headers(root, changed) if contest(x)) if not any(t.endswith('_tester.py') for t in plan.tests_for(root, x))), end='')
    print(''.join(f'MISSING {name}: no recorded pass on the files that land\n' for name in missing) + ''.join(f'{UNNAMED} {x}\n' for x in unnamed), end='')
    given = '' if {*changed} == {*changed_files(root)} else ' --changed ' + shlex.join(changed)  # files master already has
    if missing or unnamed:
        print(f'FAIL landing run: {len(missing)} of {len(needed)} stages missing' + (f"; run python3 '{TESTS}07-checks.py' --landing{given} (05-testing.md, Landing Run)" if missing else ''), flush=True)
    else:
        print(f'PASS landing run: {len(needed)} stages passed on the files that land', flush=True)
    return not missing and not unnamed


UNNAMED = 'UNNAMED no tool tester names this changed script; name it in the docstring of the tester that covers it:'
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


def show(plan_):
    for name, command, env, after in plan_:
        print(f'{name}: {" ".join(f"{k}={v}" for k, v in env.items())}{" " if env else ""}{shlex.join(command)}'
              + (f'  (skipped if {after[0]} passes{", held if it fails" if len(after) > 2 else ""})' if isinstance(after, tuple) else f'  (after {after})' if after else ''))


def run(root, plan_, logs, jobs, again='', skips=None):
    """Run the stages, at most ``jobs`` at once and each after the stage it waits for; print a line per stage and the totals. True when all
    passed. A stage after (stage, True) is skipped when that one passed; after (stage, True, True) it is also held when that one
    failed (user decision 2026-12-24: the cause first, before hours of coverage): the run is then incomplete, and ends with the
    command, ``again`` with the stage's name, that starts it. The SKIP lines of the stages' logs join ``skips``."""
    logs.mkdir(parents=True, exist_ok=True)
    ended, results, skipped, held, running, lock, begun = {name: threading.Event() for name, *_ in plan_}, {}, {}, [], set(), threading.Lock(), time.monotonic()

    def one(name, command, env, after):
        after, skip, hold = (*after, False)[:3] if isinstance(after, tuple) else (after, False, False)
        if after in ended:
            ended[after].wait()
        log, start = logs / (re.sub(LOG_NAME, '_', name) + '.log'), time.monotonic()
        if after in skipped or skip and results.get(after, (1,))[0] == 0:
            skipped[name] = why = skipped.get(after, after)  # the stage that proved the change moves or prints only
            only = {'moved': 'moves only', 'typename': 'only writes class as typename'}.get(why.rsplit(' ', 1)[-1], 'prints only')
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
        if skips is not None:
            _00_records.noted(text + '\n', skips.append)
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


def checked(root, plan_, targets, logs, jobs, again='', skips=None):
    """run() between two hashings of the files watched() names; True when every stage passed and no file changed."""
    files = watched(root, plan_, targets)
    before = fingerprint(root, files)
    print(f'HASH {len(files)} files the stages build or read', flush=True)
    ok = run(root, plan_, logs, jobs, again, skips)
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
        self.quick = contest(self.target)  # quick mode first, full mode only for what it leaves unexplained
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

    def tester(self, tester, env, label, mode):
        """Run one tester in a mode with env; True when it passed."""
        command = [sys.executable, tester, '--mode', mode, '--seed', '1']
        self.say(f'COMMAND {label}: ' + ' '.join(f'{k}={shlex.quote(str(v))}' for k, v in env.items()) + ' ' + shlex.join(command))
        code = subprocess.run(command, cwd=self.root, env=dict(os.environ, **env), stdin=subprocess.DEVNULL).returncode
        self.say(f'{"PASS" if code == 0 else "FAIL"} {label} {tester} {mode} exit={code}')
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
        for mode in ('quick', 'full') if self.quick else ('full',):  # the counts of both modes add up
            ok = all([self.tester(t, dict(common, CXX=str(bin_ / 'covg++'), GCOV_PREFIX=str(data)), 'lines g++', mode) for t in testers])
            clang_ok = all([self.tester(t, dict(common, CXX=str(bin_ / 'covclang++'), LLVM_PROFILE_FILE=str(prof / '%4m.profraw'),
                                                CP_COV_BIN=str(bins), CP_COV_FAILS=str(fails)), 'branches clang++', mode) for t in testers])
            skipped = not clang_ok and fails.is_file() and fails.stat().st_size > 0
            ok = ok and (clang_ok or skipped)
            found = self.lines_of(data, gcov)
            taken = None if skipped else self.branches_of(prof, bins, profdata, llvmcov, work)
            if mode == 'full' or not ok or not found['ok'] or taken and not taken['ok']:
                break
            left = self.unexplained(found, taken)
            self.say(f'QUICK {len(left)} leftovers of quick mode are neither an assertion\'s failure nor listed in the document' + (', so full mode runs too:' if left else ': no full mode'))
            self.rows([f'  {x}' for x in left])
            if not left:
                break
        self.say('MODES ' + ('full' if not self.quick else 'quick' if mode == 'quick' else 'quick and full'))
        return self.report(found, taken, fails, full, gcov, cv, llvmcov, data, bins, prof) and ok

    def lines_of(self, data, gcov):
        """What gcov reads from every build's counts: ok, builds, {(file, line): count}, {(file, line, shape): arc counts} and the messages of failed reads."""
        counts, shapes, builds, bad = {}, {}, 0, []
        for gcda in sorted(data.rglob('*.gcda')):
            r = subprocess.run([gcov, '-b', '-c', '--json-format', '--stdout', gcda.name], cwd=gcda.parent, capture_output=True, text=True)
            if r.returncode or not r.stdout.strip():
                bad.append(f'FAIL gcov {gcda}: {r.stderr[-300:]}')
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
        return dict(ok=not bad, bad=bad, builds=builds, counts=counts, shapes=shapes)

    def branches_of(self, prof, bins, profdata, llvmcov, work):
        """What llvm-cov reads from every binary's profile: ok, binaries, regions() and the messages of failed reads."""
        merged, bad, branches, binaries = work / 'merged.profdata', [], {}, sorted(p for p in bins.glob('*/*') if p.is_file())
        (work / 'profiles.txt').write_text(''.join(f'{p}\n' for p in sorted(prof.glob('*.profraw'))))
        r = self.tool([profdata, 'merge', '-sparse', '-f', work / 'profiles.txt', '-o', merged], 'branches')
        if r.returncode:
            return dict(ok=False, bad=[f'FAIL llvm-profdata: {r.stderr[-300:]}'], binaries=0, branches=None)
        for b in binaries:
            r = subprocess.run([llvmcov, 'export', str(b), f'-instr-profile={merged}'], capture_output=True, text=True)
            if r.returncode:
                bad.append(f'FAIL llvm-cov export {b}: {r.stderr[-300:]}')
                continue
            mine = regions(json.loads(r.stdout)['data'][0]['functions'], lambda name: self.ours(name, str(self.root)))
            for k, (t, fl) in mine.items():  # the merged profile already sums the binaries' runs, so binaries take the maximum
                v = branches.setdefault(k, [0, 0])
                v[0], v[1] = max(v[0], t), max(v[1], fl)
        return dict(ok=not bad, bad=bad, binaries=len(binaries), branches=branches)

    def never(self, found, f):
        return sorted(n for g, n in found['counts'] if g == f and found['counts'][g, n] == 0)

    def dark(self, found, f):
        return [(a, b) for a, b in bodies('\n'.join(self.source[f])) if not any((f, n) in found['counts'] for n in range(a, b + 1))]

    def one_sided(self, taken, f):
        return [(k, v) for k, v in sorted(taken['branches'].items()) if k[0] == f and (not v[0] or not v[1])]

    def unexplained(self, found, taken):
        """What quick mode leaves unreached for a reason nobody has given yet (_00_leftovers.py)."""
        if taken is None:
            return ['clang++ could not build a tester, and gcov names no outcome']
        cited, out = _00_leftovers.cited(self.root, self.target, self.files, self.source), []
        for f in self.files:
            out += [f'{f}:{n} never executed: {self.text(f, n)}' for n in self.never(found, f) if n not in cited[f]]
            out += [f'{f}:{a}-{b} no counter: {self.text(f, a)}' for a, b in self.dark(found, f)]
            out += [f'{f}:{ls}:{cs}{f" ({j} of {n} here)" if n > 1 else ""} true={t} false={fl}: {self.text(f, ls, cs, ce if ls == le else None)}'
                    for (_, ls, cs, le, ce, j, n), (t, fl) in self.one_sided(taken, f)
                    if not (ls in cited[f] and (t or fl)) and not _00_leftovers.fails(self.source[f], ls, cs, j, n, t, fl)]
        return out

    def report(self, found, taken, fails, full, gcov, cv, llvmcov, data, bins, prof):
        """The listing of the counts read last; True when every read worked."""
        self.rows(found['bad'])
        self.say(f'COMMAND lines: cd <each counts directory under {data}> && {gcov} -b -c --json-format --stdout <counts file>  (per line of {" and ".join(self.files)}, summed over the builds)')
        for f in self.files:
            never, dark = self.never(found, f), self.dark(found, f)
            self.say(f'LINES g++ {full} --coverage, gcov {full}: {sum(g == f for g, _ in found["counts"])} lines of {f} with a counter in {found["builds"]} object files, {len(never)} never executed')
            self.rows([f'  {n}: {self.text(f, n)}' for n in never])
            self.say(f'UNEMITTED g++ {full}: {len(dark)} function bodies of {f} with no counter in any build (no test calls or instantiates them, '
                     f'they run only in constant evaluation, or inlining leaves nothing of them)')
            self.rows([f'  {a}-{b}: {self.text(f, a)}' for a, b in dark])
        if taken is None:
            reason = fails.read_text(errors='replace').strip().splitlines()
            self.say(f'SKIP branches clang++ {cv}: clang++ could not build a tester g++ builds (a clang-only reason, 03-cpp.md, Language); '
                     f'gcov branch arcs stand in. clang said:')
            self.rows([f'  | {line}' for line in reason[:40]])
            for f in self.files:
                one_sided = sorted((n, shape, c) for (g, n, shape), c in found['shapes'].items() if g == f and 0 in c)
                self.say(f'BRANCHES gcov {full} arcs (stand-in): {sum(k[0] == f for k in found["shapes"])} branch shapes of {f}, {len(one_sided)} with an arc never taken')
                self.rows([f'  {n}: arcs {" ".join(map(str, c))} ({shape})  {self.text(f, n)}' for n, shape, c in one_sided])
            return found['ok']
        self.rows(taken['bad'])
        if taken['branches'] is None:
            return False
        self.say(f'COMMAND branches: {llvmcov} export <each of the {taken["binaries"]} binaries under {bins}> -instr-profile={prof.parent / "merged.profdata"}  (per branch of {" and ".join(self.files)}, summed)')
        for f in self.files:
            one_sided = self.one_sided(taken, f)
            self.say(f'BRANCHES clang++ {cv} -O1 source-based coverage, llvm-cov {cv}: {sum(k[0] == f for k in taken["branches"])} branches of {f} in {taken["binaries"]} binaries, '
                     f'{len(one_sided)} with an outcome never taken')
            self.rows([f'  {ls}:{cs}{f" ({j} of {n} here)" if n > 1 else ""} true={t} false={fl}  {self.text(f, ls, cs, ce if ls == le else None)}'
                       for (_, ls, cs, le, ce, j, n), (t, fl) in one_sided])
        return found['ok'] and taken['ok']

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


def main(argv=None, started=None):
    """started: what _00_records.begin() gave, for the SKIP lines of the stages."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('key', nargs='?', help='a package id of the plan (C03)')
    p.add_argument('--headers', nargs='+', metavar='PATH', help='these headers (paths from the root) instead of a plan id')
    p.add_argument('--coverage', metavar='HEADER', help='run the coverage stage of one header or module')
    p.add_argument('--jobs', type=int, default=3)
    p.add_argument('--only', help='run the stages whose name matches this regular expression')
    p.add_argument('--also', action='append', default=[], metavar='NAME=COMMAND')
    p.add_argument('--list', action='store_true')
    p.add_argument('--logs', type=Path)
    p.add_argument('--all', action='store_true', help='the stages of the landing run beside the final checks')
    p.add_argument('--landing', action='store_true', help='the landing run: what must pass on the files that land, but for what already did')
    p.add_argument('--landed', action='store_true', help='run nothing: exit 1 when a landing stage has no recorded pass on the files of HEAD')
    p.add_argument('--changed', nargs='+', metavar='PATH', help='with --landing or --landed: the files that land, instead of the changes against master')
    p.add_argument('--again', action='store_true', help='run every landing stage, passed or not; the shell hook lets a repeated check with it through')
    a = p.parse_args(argv)
    if a.jobs < 1:
        p.error('--jobs must be at least 1')
    if a.coverage:
        coverage = Coverage(ROOT, a.coverage, (a.logs or Path.home() / '.cache/cp-checks/coverage').resolve())
        code = coverage.run()
        if started:
            _00_records.noted('\n'.join(coverage.lines) + '\n', started['skips'].append)
        return code
    if a.landing or a.landed:
        if a.landing and a.landed or a.key or a.headers or a.all or a.also or a.landed and (a.only or a.list or a.again):
            p.error('--landing takes --changed, --only, --list, --again, --jobs and --logs, --landed only --changed')
        if bad := unknown(ROOT, a.changed or ()):
            p.error(f'--changed: neither a file nor one git ever tracked: {", ".join(bad)}')
        files = a.changed or changed_files(ROOT)
        if a.landed:
            return int(not landed(ROOT, files, 'HEAD'))
        return int(not land(ROOT, files, (a.logs or Path.home() / '.cache/cp-checks/landing').resolve(), a.jobs, a.only or '', a.again, a.list))
    if a.changed:
        p.error('--changed goes with --landing or --landed')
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
    plan_ = stages(ROOT, targets, changed, a.also, logs, None if a.headers else a.key, a.only or '')
    if a.all:
        plan_ += [s for s in landing(ROOT, changed)[0] if s[0] not in {x[0] for x in plan_}]
    plan_ = [s for s in plan_ if not a.only or re.search(a.only, s[0])]
    if not plan_:
        raise SystemExit(f'--only {a.only!r}: no stage matches')
    unnamed = [] if a.only else _00_records.testers_of(ROOT, changed)[1]
    if unnamed:
        print('\n'.join(f'{UNNAMED} {x}' for x in unnamed), flush=True)
    if a.list:
        show(plan_)
        return 0
    again = shlex.join(['python3', '96-Local Testing/07-checks.py', *([a.key] if a.key else ['--headers', *a.headers])])
    skips = []
    ok = checked(ROOT, plan_, targets, logs, a.jobs, again, skips) and not unnamed
    if started:
        started['skips'] += skips
    return 0 if ok else 1


if __name__ == '__main__':
    started = None if {'--landing', '--landed', '--list', '-h', '--help'} & {*sys.argv} else _00_records.begin(TESTS + '07-checks.py', sys.argv[1:])
    code = main(started=started)
    _00_records.end(started, code)
    raise SystemExit(code)
