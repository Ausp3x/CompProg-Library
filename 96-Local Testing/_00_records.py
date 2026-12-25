"""Recorded passes: each test and check writes down that it passed, on which files, and three readers trust it for that.

A run records itself (recorded(): every tester, 02-integration.py and `06-compare.py same` through _00_memory_cap.ensure(),
07-checks.py and the bare 03-consistency.py by themselves), never a hook from an exit code, since `cmd | tail` exits 0 after a
failure. The record of a command (its script, arguments, CXX and the CP_* that choose what is tested) is one file of STORE, replaced
by its next run: whether it passed, its SKIP lines, the git blob of each file it reads (files_of()), the tree id of
the whole checkout, and the versions of the compilers and interpreters. A run during which one of the files changed leaves none.
Readers:
- `07-checks.py --landing` and `--landed` (05-testing.md, Landing Run), which ask current(): a pass on the content that lands;
- refusal(), for .claude/hooks/shell.py: a command a session types again although nothing changed since it passed, and
  a whole tool tester typed after an edit no chosen test (-k) has passed on (05-testing.md, Recorded Passes).
Nothing here runs code of the checkout it judges. Tester: 00-Tools/21-checks_tester.py.
"""
import ast
import functools
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_inputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TESTS = _00_inputs.TESTS
TOOLS = TESTS + '00-Tools/'
STORE = '.claude/hooks/.state/passes'  # git-ignored, one per checkout
FORMAT = 1  # raise it when a record comes to mean something else (a SKIP line it missed): older ones then count for nothing
AGAIN = '--again'  # runs a command refusal() would refuse
NO_TEST = 'SKIP no test of this mode is chosen'  # what a tool tester prints when -k chose none (_00_tool_tests.py)
SKIPS = 'CP_PASS_SKIPS'  # the file a run under the memory cap writes its SKIP lines to
SAME = ('CP_TEST_PREFLIGHT', 'CP_TEST_PREFLIGHT_MB', 'CP_TEST_MEMORY_MB', 'CP_TEST_CACHE', 'CP_TEST_JOBS')  # change how a run goes, not what it tests
LIVE = tuple(TOOLS + f'{n}_tester.py' for n in ('09-setup', '15-harness', '17-reap'))  # read the machine, the client or live processes too
PLUMBING = {TESTS + f'_00_{n}.py' for n in ('inputs', 'memory_cap', 'memory_gate', 'records')}  # start, admit and record a run: each tested by the testers that name it
VERSIONED = ('g++', 'g++-14', 'g++-15', 'clang++', 'pypy3')
LINKED = ('gcov', 'llvm-cov', 'ld', 'ld.lld', 'x86_64-w64-mingw32-g++', 'wine')  # what the scripts of TESTS itself run besides (02, 06, 07)
DATA = re.compile(r'(?:\.claude|\.github|00-Guidelines|09-Contest Testing|97-Online Testing|98-Team Notebook|96-Local Testing/00-Tools)/(?:[^/]+/)*[^/]+|(?:95-Resources|96-Local Testing)/[^/]+')
SCRIPT = re.compile(r'\.claude/githooks/[^/]+|(?:\.claude|00-Guidelines|09-Contest Testing|95-Resources|97-Online Testing|98-Team Notebook|96-Local Testing/00-Tools)/(?:.+/)?[^/]+(?<!_tester)\.py|96-Local Testing/[^/]+\.py')
LOGS = {'packages.json', 'finish-log.tsv', '99-sources.json'}  # data every landing and session adds to; a test on the real ones reads live state
LOADERS = {'spec_from_file_location', 'run_path', 'SourceFileLoader'}  # what loads a script by its path
SKIP = re.compile(r'^(?:\033\[\d+m)?SKIP\b(?! ccache: ).*|^.*\bskipped (?=[\'"]).*|^.*\bskipped=\d.*', re.M)  # plain builds without ccache leave out no check


def blob(path):
    """The git blob id of a file's content, or None without one."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def blobs(root, paths, rev=None):
    """{path: blob id or None} in the working tree, or at a commit."""
    if rev is None:
        return {p: blob(root / p) for p in paths}
    out = subprocess.run(['git', 'ls-tree', '-r', '-z', rev], cwd=root, capture_output=True, text=True, check=True).stdout
    at = {path: meta.split()[2] for meta, _, path in (e.partition('\t') for e in out.split('\0') if e)}
    return {p: at.get(p) for p in paths}


def tree(root):
    """The tree id of the working tree, untracked files that git does not ignore included, with a digest of their names (the
    validator checks some rules on tracked files alone); None outside git."""
    git = lambda *a, **env: subprocess.run(['git', *a], cwd=root, env=os.environ | env, capture_output=True, text=True, check=True).stdout.strip()
    try:
        with tempfile.TemporaryDirectory() as d:
            index = root / git('rev-parse', '--git-path', 'index')
            if index.is_file():
                shutil.copyfile(index, f'{d}/index')
            git('add', '-A', GIT_INDEX_FILE=f'{d}/index')
            new = git('ls-files', '-o', '--exclude-standard')
            return git('write-tree', GIT_INDEX_FILE=f'{d}/index') + (new and ':' + hashlib.sha256(new.encode()).hexdigest()[:12])
    except (OSError, subprocess.CalledProcessError):
        return None


def scripts_named(root, tester, gone=()):
    """The tool scripts (and those of gone, deleted ones) a tool tester's docstring names, by which 07-checks.py finds the testers of a changed tool: by stem
    (`07-checks`, `_00_layout`), or as `report.py` where the stem is an ordinary word."""
    try:
        doc = ast.get_docstring(ast.parse((root / tester).read_text(errors='replace'))) or ''
    except (OSError, SyntaxError):
        return set()
    words = set(re.findall(r'[\w-]+(?:\.py\b)?', doc))
    return {p for p in {*scripts(root), *gone} if Path(p).name in words or re.search(r'[\d_]', Path(p).stem) and Path(p).stem in words}


def scripts(root):
    """Every tool script (SCRIPT) git tracks or would track in a checkout."""
    out = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard', '--', '*.py', '.claude/githooks'], cwd=root, capture_output=True, text=True).stdout
    found = out.split('\0') if out else [str(p.relative_to(root)) for p in root.rglob('*.py')]  # outside git: a fixture tree
    return sorted(p for p in set(found) if SCRIPT.fullmatch(p) and (root / p).is_file())


def testers_of(root, changed):
    """{tool tester: the changed or deleted tool scripts its docstring names}, and the changed ones no tester names."""
    tools, out = {p for p in changed if SCRIPT.fullmatch(p)}, {}
    gone = {p for p in tools if not (root / p).is_file()}
    for t in sorted(str(p.relative_to(root)) for p in (root / TOOLS).glob('*_tester.py')) if tools else ():
        if hit := scripts_named(root, t, gone) & tools:
            out[t] = hit
    return out, sorted(tools - gone - {p for hit in out.values() for p in hit})


@functools.lru_cache(maxsize=None)
def loads(text):
    """(modules imported, script names loaded by path, other words of its strings) of a script's text; a loader is a LOADERS call
    or a function of the script that makes one."""
    try:
        nodes = list(ast.walk(ast.parse(text)))
    except SyntaxError:
        return set(), set(), set()
    name = lambda call: getattr(call.func, 'attr', getattr(call.func, 'id', ''))
    strings = lambda node: {w for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str) for w in re.findall(r'[\w.-]+', n.value)}
    calls = [n for n in nodes if isinstance(n, ast.Call)]
    own = {f.name for f in nodes if isinstance(f, ast.FunctionDef) and any(isinstance(n, ast.Call) and name(n) in LOADERS for n in ast.walk(f))}
    modules = {a.name.split('.')[0] for n in nodes if isinstance(n, ast.Import) for a in n.names} | {n.module.split('.')[0] for n in nodes if isinstance(n, ast.ImportFrom) and n.module}
    return modules, {w for n in calls if name(n) in LOADERS | own for w in strings(n) if w.endswith('.py')}, strings(ast.Module([n for n in nodes if isinstance(n, ast.stmt)], []))


def loaded(root, start):
    """The tool scripts and test modules that start loads, directly or through each other, and the data files (DATA) a script of start names."""
    out = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard'], cwd=root, capture_output=True, text=True).stdout.split('\0')
    names, stems = {}, {}
    for p in out if len(out) > 1 else [p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()]:
        if DATA.fullmatch(p) and not p.endswith('.md') and Path(p).name not in LOGS and (root / p).is_file():
            names.setdefault(Path(p).name, set()).add(p)
            stems.setdefault(Path(p).stem if p.endswith('.py') else '', set()).add(p)
    found, todo = set(start), list(start)
    while todo:
        p = todo.pop()
        if (root / p).is_file():
            modules, scripts_, words = loads((root / p).read_text(errors='replace'))
            new = {q for m in modules for q in stems.get(m, ())} | {q for w in scripts_ for q in names.get(w, ())}
            new |= {q for w in words for q in names.get(w, ()) if not q.endswith('.py')} if p in start else set()
            todo += sorted(q for q in new - found if q.endswith('.py'))
            found |= new
    return found


def files_of(root, script, args=()):
    """The files a run of a script reads, as paths from the root: a tool tester's own, the tool scripts it names, what these load
    and the data files they name (loaded()); any other script's as 07-checks.py watches them (_00_inputs.watched), with every
    module of 08-Python for its testers. PLUMBING counts for a tester that names it alone."""
    if script.startswith(TOOLS):
        named = scripts_named(root, script)
        return sorted(loaded(root, {script, *named}) - PLUMBING | named)
    name = 'integration' if script == TESTS + '02-integration.py' else ''
    found = set(_00_inputs.watched(root, [(name, [script, *args], {}, None)], []))
    if script.startswith(TESTS + '08-'):
        found |= {str(p.relative_to(root)) for p in root.glob('08-Python/*.py')}
    return sorted(found - PLUMBING)


def versions(env, script=''):
    """{tool: the first line of its --version} of what a run of a script may compile or run with."""
    def one(tool):
        try:
            out = subprocess.run([*shlex.split(tool), '--version'], capture_output=True, text=True, timeout=20).stdout
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return 'missing'
        return next(iter(out.splitlines()), 'unknown')
    more = LINKED if re.fullmatch(TESTS + '[^/]+', script) else ()
    return {t: one(t) for t in dict.fromkeys((env.get('CXX') or 'g++', *VERSIONED, *more))} | {'python': platform.python_version()}


def command_of(script, argv, env):
    """(script, arguments, environment) that name a run: without --again, CXX as the runners read it, and the CP_TEST_* and
    CP_COMPARE_* that choose what is tested."""
    kept = {k: v for k, v in env.items() if k.startswith(('CP_TEST_', 'CP_COMPARE_')) and k not in SAME}
    return script, [a for a in argv if a != AGAIN], dict(sorted(kept.items()), CXX=env.get('CXX') or 'g++')


def path_of(root, command):
    return root / STORE / (hashlib.sha256(json.dumps(command).encode()).hexdigest()[:20] + '.json')


def read(path):
    """A record, or None when it is missing or of another shape or FORMAT."""
    try:
        r = json.loads(path.read_text())
        ok = r.get('format', 1) == FORMAT and isinstance(r['files'], dict) and isinstance(r['tools'], dict) and isinstance(r['args'], list) and isinstance(r['time'], (int, float))
        return r if ok and {'script', 'env', 'ok', 'skips', 'tree'} <= r.keys() else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def records(root, script):
    """Every record of a script in a checkout."""
    return [r for f in sorted((root / STORE).glob('*.json')) if (r := read(f)) and r['script'] == script]


def stores(root):
    """The checkouts whose records count for a landing: root and the other worktrees of its repository (a record names contents,
    not a place), those of pull requests apart, whose code is not trusted."""
    out = subprocess.run(['git', 'worktree', 'list', '--porcelain'], cwd=root, capture_output=True, text=True).stdout
    found = [Path(l[9:]) for l in out.splitlines() if l.startswith('worktree ')]
    return [root, *(p for p in found if p != root and not re.fullmatch(r'PR\d+', p.name))]


def keep(root, target):
    """Copy the records of a checkout about to be removed to another one, the newer of two of one command: a landing there may rest on them."""
    for f in (root / STORE).glob('*.json'):
        r, old = read(f), read(target / STORE / f.name)
        if r and (not old or old['time'] < r['time']):
            write(target / STORE / f.name, r)


def current(root, script, argv, env, rev=None, places=None):
    """The newest record of a run with the present tools on the files it reads as they are now (at the commit rev), from root or
    another checkout of places, when that run passed; else None."""
    command = command_of(script, argv, env)
    if not (found := [r for place in places or [root] if (r := read(path_of(place, command)))]):
        return None
    now, tools = blobs(root, files_of(root, script, command[1]), rev), versions(command[2], script)
    last = max((r for r in found if r['files'] == now and r['tools'] == tools), key=lambda r: r['time'], default=None)
    return last if last and last['ok'] else None


def noted(text, note):
    """Pass each finished line of text that is a SKIP line to note; the unfinished rest comes back."""
    lines = text.split('\n')
    for m in SKIP.finditer('\n'.join(lines[:-1])):
        note(m[0].strip())
    return lines[-1]


def watch_skips():
    """Inside the memory cap: from now on, each SKIP line this process prints is added to the file the supervisor named (SKIPS)."""
    if not (path := os.environ.pop(SKIPS, None)):
        return

    def note(line):
        with open(path, 'a') as f:
            f.write(line[:300] + '\n')
    for stream in (sys.stdout, sys.stderr):
        def write(text, real=stream.write, rest=['']):  # rest: the line so far
            rest[0] = noted(rest[0] + text, note)
            return real(text)
        stream.write = write


def begin(script, argv, root=ROOT, env=None):
    """What end() needs to record a run of a script that starts now, or None for a run that is not recorded: a coverage or
    comparison build of another tool, or a checkout whose files cannot be read (a warning, never a failed run)."""
    env = os.environ if env is None else env
    if env.get('CP_TEST_COVERAGE') == '1' or 'CP_SAME_OUT' in env or not (root / script).is_file():
        return None
    command = command_of(script, argv, env)
    try:
        return dict(root=root, command=command, files=blobs(root, files_of(root, script, command[1])), tree=tree(root), skips=[])
    except (OSError, subprocess.SubprocessError) as e:
        print(f'WARNING {script}: its result will not be recorded ({e})', file=sys.stderr, flush=True)
        return None


def end(started, code):
    """Record the run begin() started, which ended with exit code code: nothing when a file it read changed meanwhile or SIGINT ended it."""
    if started is None or code == 128 + 2:
        return
    root, command = started['root'], started['command']
    try:
        if blobs(root, files_of(root, command[0], command[1])) != started['files']:
            return
        write(path_of(root, command), dict(script=command[0], args=command[1], env=command[2], ok=not code, skips=list(dict.fromkeys(started['skips']))[:20],
                                           files=started['files'], tree=started['tree'] if tree(root) == started['tree'] else None,
                                           tools=versions(command[2], command[0]), time=time.time(), format=FORMAT))
    except (OSError, subprocess.SubprocessError) as e:
        print(f'WARNING {command[0]}: its result was not recorded ({e})', file=sys.stderr, flush=True)


def recorded(script, argv, run, root=ROOT):
    """run()'s exit code, recorded by begin() and end(); SKIPS names a file to the processes run() starts (watch_skips())."""
    if (started := begin(script, argv, root)) is None:
        return run()
    fd, path = tempfile.mkstemp(prefix='cp-skips-')
    os.close(fd)
    os.environ[SKIPS] = path
    try:
        code = run()
        started['skips'] += Path(path).read_text(errors='replace').splitlines()
        end(started, code)
        return code
    finally:
        os.environ.pop(SKIPS, None)
        os.unlink(path)


def write(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f'.{path.name}.{os.getpid()}')
    part.write_text(json.dumps(record))
    os.replace(part, path)


def whole(args):
    """Whether a tool tester's arguments run all its tests (-k chooses some)."""
    return not any(a == '-k' or a.startswith('-k') and not a.startswith('--') for a in args)


def refusal(root, script, argv, env):
    """Why a session need not run the command it typed, or '': it passed without a SKIP line, and nothing changed since (what
    a library tester reads, for any other script the whole tree); or it is a whole tool tester whose tool changed since its
    last whole run, and no chosen test has passed on this version."""
    library = re.match(r'96-Local Testing/0[1-8]-[^/]+/[^/]+_tester\.py$', script)
    tool = script.startswith(TOOLS) and script.endswith('_tester.py')
    if AGAIN in argv or not (library or tool or script in (TESTS + '02-integration.py', TESTS + '03-consistency.py', TESTS + '07-checks.py')):
        return ''
    command = command_of(script, argv, env)
    again = f'add {AGAIN} to run it all the same (a flakiness check, a review, work under an experiment; 05-testing.md, Recorded Passes)'
    r = read(path_of(root, command))
    if r and r['ok'] and not r['skips'] and script not in LIVE and r['tools'] == versions(command[2], script) and (
            r['files'] == blobs(root, files_of(root, script, command[1])) if library else r['tree'] and r['tree'] == tree(root)):
        when = time.strftime('%H:%M', time.localtime(r['time']))
        return f'This command passed at {when} and nothing it reads changed since: use that result, or {again}.'
    if tool and whole(command[1]):
        runs = records(root, script)
        last = max((x for x in runs if whole(x['args'])), key=lambda x: x['time'], default=None)
        now = blobs(root, files_of(root, script))
        if last and last['files'] != now and not any(x['ok'] and not whole(x['args']) and x['files'] == now and NO_TEST not in x['skips'] for x in runs):
            moved = sorted(p for p in now.keys() | last['files'].keys() if now.get(p) != last['files'].get(p))
            return (f'{", ".join(moved)} changed since the last whole run of this tester: run the tests of the changed part first (-k TEXT), and the whole tester '
                    f'once at the end; or {again}.')
    return ''
