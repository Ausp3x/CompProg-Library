"""The files a tester or check builds or reads, found from the text of a checkout and never by running its code.

07-checks.py hashes them around a run and picks the testers that use a header; .claude/skills/merge-pr/merge_pr.py decides
with them which gates a changed file concerns. Paths are strings from the checkout's root. Testers:
00-Tools/21-checks_tester.py and 00-Tools/10-merge_tester.py.
"""
import os
from pathlib import Path
import re
import subprocess

TESTS = '96-Local Testing/'
INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]*"([^"]+)"', re.M)
HEADER = re.compile(r'(?<![\w-])[\w-]+\.hpp')  # a header's file name; it starts at the beginning of a run, so a long run costs linear time
MODULE = re.compile(r'\b_\d\w*')
IMPORT = re.compile(r'^[ \t]*(?:from[ \t]+(\w+)[ \t]+import|import[ \t]+(\w+))', re.M)


def closure(root, paths):
    """The paths from the root of the C++ files in paths and of every file they include, transitively."""
    seen, todo = set(), [root / p for p in paths]
    while todo:
        p = Path(os.path.normpath(todo.pop()))
        if p in seen or not p.is_file():
            continue
        seen.add(p)
        if p.suffix in ('.hpp', '.cpp', '.h'):
            todo += [p.parent / name for name in INCLUDE.findall(p.read_text(errors='replace'))]
    return {str(p.relative_to(root)) for p in seen if p.is_relative_to(root)}


def includers(root, targets):
    """The C++ files of the library and test folders whose include closure holds a target, as paths from the root."""
    files = [p for folder in sorted(root.glob('0[1-7]-*')) + sorted((root / TESTS).glob('0[1-7]-*')) for p in folder.rglob('*.[ch]pp')]
    edges = {p: {q for name in INCLUDE.findall(p.read_text(errors='replace')) if (q := Path(os.path.normpath(p.parent / name))).is_file()} for p in files}
    reach, grew = {root / t for t in targets}, True
    while grew:
        more = {p for p, deps in edges.items() if p not in reach and deps & reach}
        reach, grew = reach | more, bool(more)
    return {str(p.relative_to(root)) for p in reach}


def headers_of(root):
    """{file name: the headers of the library and test folders with it, as paths from the root}."""
    out = {}
    for p in [*root.glob('0[1-7]-*/*.hpp'), *(root / TESTS).glob('0[1-7]-*/*.hpp')]:
        out.setdefault(p.name, set()).add(str(p.relative_to(root)))
    return out


def named(text, folder, headers):
    """The headers (headers_of) a Python text of a test folder names: those whose file name it holds and whose folder is its
    own or in the text as well, however the path is put together; every header of that name when none is."""
    out = set()
    for name in set(HEADER.findall(text)) & headers.keys():
        out |= {h for h in headers[name] if (f := Path(h).parent.name) == folder or f in text} or headers[name]
    return out


def generating(root, reach):
    """The testers of the library folders whose Python text names a header of ``reach`` (includers), as paths from the root."""
    found, headers, text = set(), headers_of(root), lambda p: p.read_text(errors='replace')
    for t in (root / TESTS).glob('0[1-7]-*/*_tester.py'):
        texts = [text(t)] + [text(q) for m in sorted(set(MODULE.findall(text(t)))) for q in (t.with_name(m + '.py'), root / TESTS / (m + '.py')) if q.is_file()]
        if any(named(body, t.parent.name, headers) & reach for body in texts):
            found.add(str(t.relative_to(root)))
    return found


def users(root, headers):
    """The testers that run code of a header: those beside a C++ file that includes one (includers) and generating()."""
    tester = lambda p: next((str(q.relative_to(root)) for q in sorted((root / p).parent.glob(re.match(r'_?\d+', Path(p).name)[0].lstrip('_') + '-*_tester.py'))), None)
    reach = includers(root, headers)
    return {t for p in reach if p.startswith(TESTS) and re.match(r'_?\d+[-_]', Path(p).name) and (t := tester(p))} | generating(root, reach)


def edited(root, changed):
    """The testers a changed file belongs to: a tester itself, one with the number of a changed C++ file beside it (benchmarks
    and comparison rigs apart), and one that names a changed module of its own folder (`_07_modint_test_runner.py`)."""
    out = set()
    for p in map(Path, changed):
        if not str(p).startswith(TESTS):
            continue
        beside = [t for t in (root / p).parent.glob('*_tester.py')]
        if p.name.endswith('_tester.py'):
            out |= {p for t in beside if t.name == p.name}
        elif p.suffix in ('.hpp', '.cpp', '.h') and not re.search(r'_(benchmark|compare)$', p.stem) and (number := re.match(r'\d+-', p.name)):
            out |= {t.relative_to(root) for t in beside if t.name.startswith(number[0])}
        elif p.suffix == '.py' and MODULE.fullmatch(p.stem):
            out |= {t.relative_to(root) for t in beside if p.stem in MODULE.findall(t.read_text(errors='replace'))}
    return set(map(str, out))


def watched(root, plan_, targets):
    """The paths from the root of every file the stages build or read (docstring), for the hash check: files git tracks or
    would track, so the interpreter and the logs a benchmark writes beside its tester are not watched."""
    commands = [a for _, command, _, _ in plan_ for a in command]
    files = {a for a in commands if not Path(a).is_absolute() and (root / a).is_file()} | {x for x in targets if (root / x).is_file()}
    if any(name == 'integration' for name, *_ in plan_):
        files |= {str(p.relative_to(root)) for p in root.glob('0[1-7]-*/*.hpp')}
    python, todo, headers = set(), [root / p for p in files if p.endswith('.py')], headers_of(root)
    while todo:  # testers and scripts, the test modules they import and the C++ files and headers beside or named in a tester
        p = todo.pop()
        if p in python or not p.is_file():
            continue
        python.add(p)
        text = p.read_text(errors='replace')
        todo += [q for m in IMPORT.finditer(text) for q in (p.with_name((m[1] or m[2]) + '.py'), root / TESTS / ((m[1] or m[2]) + '.py')) if q.is_file()]
        if p.name.endswith('_tester.py') and (number := re.match(r'_?(\d+)[-_]', p.name)):
            files |= {str(q.relative_to(root)) for q in p.parent.iterdir() if q.is_file() and re.match(rf'_?{number[1]}[-_]', q.name)}
        if p.is_relative_to(root / TESTS):  # the headers a tester or a module it imports names
            files |= named(text, p.parent.name, headers)
    files |= {str(p.relative_to(root)) for p in python if p.is_relative_to(root)}
    files |= closure(root, files)
    r = subprocess.run(['git', 'check-ignore', '--stdin', '-z'], cwd=root, input='\0'.join(sorted(files)), capture_output=True, text=True)
    return sorted(files - set(r.stdout.split('\0')))
