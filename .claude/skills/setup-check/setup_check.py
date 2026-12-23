#!/usr/bin/env python3
"""Checks this machine for the tools the repository runs: setup_check.py [ubuntu | arch] [--lint | --alias].

TOOLS declares each tool once: what needs it (required, or the optional feature), its executables, its floor, and its
Ubuntu 26.04 and Arch packages. Probes compile, link and run where a version proves nothing (sanitizers, static libc,
the systemd memory cap, the arm64 emulator, clang's coverage build, headless Chromium), and match versions that must agree (each g++ and its
gcov, clang++ and llvm-cov and llvm-profdata); ccache warns once its cache holds at least 90% of its limit (user decision
2026-11-12). A required failure exits 1; an optional one warns. Both print the install command for this distribution (the
argument, else /etc/os-release), except for a probe that found configuration (CONFIGURED). --lint lists every executable a tracked Python script
runs by a literal name (the first item of a subprocess command, or a shutil.which argument) that TOOLS does not declare,
and exits 1 when there is one; 03-consistency.py runs it. A WARN row says whether the login shell's startup file
($SHELL: ~/.bashrc for bash, $ZDOTDIR or ~ /.zshrc for zsh) defines a grab alias running this clone's
09-Contest Testing/10-grab.py (its last definition counts, as in the shell); --alias writes that alias there, replacing the
last grab alias in place, and leaves the file untouched when the alias already runs this clone (user decision 2026-11-06).
A WARN row when off says whether git runs the commit hook: core.hooksPath must be the main checkout's absolute
.claude/githooks (user decision 2026-11-16). The last two rows (SUP34), SKIP outside the terminal of VS Code or an editor
built from it: a live KWin probe counting the windows notify.py's click activation would match (focus_check), and whether
the editor has the terminal-focus extension, else the command installing it, which this script never runs.
"""
import argparse
import ast
import collections
import contextlib
import functools
import hashlib
import importlib.util
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
Tool = collections.namedtuple('Tool', 'name need exes floor ubuntu arch')
GRAB = ROOT / '09-Contest Testing/10-grab.py'
ALIAS = re.compile(r'\s*alias\s+grab=')
MUTATION = '96-Local Testing/04-mutation.py'  # pins and installs mewt (AGPL-3.0, outside the repository)
TOOLS = [  # need: None when required, else the optional feature; exes: alternatives, the first found is used
    Tool('GCC 16', None, ('g++',), (16,), 'g++-16 && mkdir -p ~/.local/bin && ln -sf /usr/bin/g++-16 ~/.local/bin/g++', 'gcc'),
    Tool('GCC 14', None, ('g++-14',), (14,), 'g++-14', 'AUR: gcc14 gcc14-libs'),
    Tool('GCC 15', 'speed comparison', ('g++-15',), (15,), 'g++-15', 'gcc15'),  # the deciding compiler of 06-compare.py (05-testing.md, Benchmarks)
    Tool('taskset', 'speed comparison', ('taskset',), None, 'util-linux', 'util-linux'),
    Tool('c++filt', 'speed comparison', ('c++filt',), None, 'binutils', 'binutils'),  # readable names in 06-compare.py changed
    Tool('nm', 'speed comparison', ('nm',), None, 'binutils', 'binutils'),  # the function a rig row runs in, for 06-compare.py run --since
    Tool('objcopy', 'result cache', ('objcopy',), None, 'binutils', 'binutils'),  # a test binary's code and data without symbols, for its digest (_00_cpp_test_runner.py)
    Tool('ldd', 'result cache', ('ldd',), None, 'libc-bin', 'glibc'),  # the shared libraries a test binary runs with, part of its digest
    Tool('objdump', 'mutation testing', ('objdump',), None, 'binutils', 'binutils'),  # the header lines a test build compiles, for a mutant's build order
    Tool('llvm-mca', 'speed comparison', ('llvm-mca',), None, 'llvm', 'llvm'),  # cycle-only wins on the judges' CPUs (05-testing.md, Other CPUs)
    Tool('ld.lld', 'shuffled link', ('ld.lld',), None, 'lld', 'lld'),  # 06-compare.py run --shuffle: layouts of other links
    Tool('gcov', None, ('gcov',), None, 'gcc-16 && mkdir -p ~/.local/bin && ln -sf /usr/bin/gcov-16 ~/.local/bin/gcov', 'gcc'),  # coverage lines: the gcov of each g++'s version (gcov_of; 05-testing.md, Coverage)
    Tool('Clang', None, ('clang++',), None, 'clang', 'clang'),  # coverage branches: clang++ -O1 -fprofile-instr-generate -fcoverage-mapping
    Tool('llvm-profdata', None, ('llvm-profdata',), None, 'llvm', 'llvm'),  # merges clang's raw profiles: clang's own version
    Tool('llvm-cov', None, ('llvm-cov',), None, 'llvm', 'llvm'),  # reads the branches: clang's own version
    Tool('mingw-w64 g++', 'Windows check', ('x86_64-w64-mingw32-g++',), None, 'g++-mingw-w64-x86-64', 'mingw-w64-gcc'),  # 02-integration.py: the Codeforces ABI
    Tool('wine', 'Windows check', ('wine',), None, 'wine', 'wine'),  # runs the mingw builds (Arch: the multilib repository)
    Tool('curl', None, ('curl',), None, 'curl', 'curl'),  # 09-sources.md, Judge Access: fetches and the fallback order
    Tool('pdftotext', None, ('pdftotext',), None, 'poppler-utils', 'poppler'),  # exact text of PDF statements
    Tool('iconv', None, ('iconv',), None, 'libc-bin', 'glibc'),  # pages in the charset they declare
    Tool('qpdf', 'catalog index', ('qpdf',), None, 'qpdf', 'qpdf'),  # PDF outlines of books (96-Local Testing/00-Tools/22-catalogs.py)
    Tool('PyYAML', 'catalog index', ('python3',), None, 'python3-yaml', 'python-yaml'),  # import yaml: the OI Wiki and USACO Guide builders
    Tool('Chromium', 'headless pages', ('chromium', 'chromium-browser'), None, 'chromium-browser', 'chromium'),  # pages only a browser renders
    Tool('Python', None, ('python3',), (3, 11), 'python3', 'python'),  # the scripts' floor: tomllib (07-judge.py)
    Tool('git', None, ('git',), (2, 31), 'git', 'git'),  # rev-parse --path-format (merge_pr.py); merge --no-autostash (worktree.py) 2.27
    Tool('OpenSSH client', 'site links', ('ssh',), None, 'openssh-client', 'openssh'),  # 06-site.py: the host behind an SSH alias in origin
    Tool('ripgrep', None, ('rg',), None, 'ripgrep', 'ripgrep'),
    Tool('ccache', 'test build cache', ('ccache',), None, 'ccache', 'ccache'),
    Tool('bubblewrap', None, ('bwrap',), None, 'bubblewrap', 'bubblewrap'),
    Tool('systemd user manager', None, ('systemd-run',), None, 'systemd', 'systemd'),
    Tool('lscpu', None, ('lscpu',), None, 'util-linux', 'util-linux'),
    Tool('GitHub CLI', None, ('gh',), None, 'gh', 'github-cli'),
    Tool('mewt', 'mutation runs on request', ('mewt',), None, f'python3 && python3 {MUTATION!r} install', f'python && python3 {MUTATION!r} install'),  # for 04-mutation.py, run only when the user asks (05-testing.md, Mutation Testing)
    Tool('LuaLaTeX', 'notebook PDF', ('lualatex',), None, 'texlive-luatex texlive-latex-recommended',
         'texlive-luatex texlive-latexrecommended texlive-fontsrecommended'),
    Tool('kpathsea', 'notebook PDF', ('kpsewhich',), None, 'texlive-binaries', 'texlive-bin'),
    Tool('fontconfig', 'notebook PDF', ('fc-list',), None, 'fontconfig fonts-inter fonts-jetbrains-mono',
         'fontconfig inter-font ttf-jetbrains-mono'),
    Tool('Node.js', 'notebook page test', ('node', 'nodejs'), None, 'nodejs', 'nodejs'),
    Tool('site engine', 'site', ('zensical', 'mkdocs'), None, 'pipx && pipx install zensical',
         'python-pipx && pipx install zensical'),
    Tool('cmarkgfm', 'site tests against GitHub', ('python3',), None, 'pipx && pipx install zensical && pipx inject zensical cmarkgfm',
         'python-cmarkgfm'),  # GitHub's Markdown parser: oracle of 06-site_tester.py
    Tool('oj-bundle', 'online expansion', ('oj-bundle',), None, 'pipx && pipx install online-judge-verify-helper',
         'python-pipx && pipx install online-judge-verify-helper'),
    Tool('libclang', 'grab pruning, extraction checks, and header Overviews', ('python3',), None, 'python3-clang', 'clang'),  # import clang.cindex (09-Contest Testing/10-grab.py, 96-Local Testing/09-overview.py)
    Tool('clipboard', 'grab copying', ('wl-copy', 'xclip', 'xsel', 'pbcopy'), None, 'wl-clipboard xclip', 'wl-clipboard xclip'),
    Tool('xdot', 'Debug::dot viewer', ('xdot',), None, 'graphviz xdot', 'graphviz xdot'),  # opens the graph files of 01-Core/02-debug.hpp; run by hand, by no script
    Tool('bash', 'grab alias tests', ('bash',), None, 'bash', 'bash'),  # oracle of 09-setup_tester.py's alias tests
    Tool('desktop notifier', 'session notifications', ('notify-send', 'terminal-notifier', 'osascript', 'powershell.exe', 'powershell'),
         None, 'libnotify-bin', 'libnotify'),  # .claude/hooks/notify.py: Linux, macOS, Windows and WSL
    Tool('VS Code CLI', 'notification click to focus', ('code',), None, 'sudo snap install code --classic', 'AUR: visual-studio-code-bin'),
    Tool('D-Bus caller', 'notification click to focus on KDE', ('gdbus', 'qdbus6', 'qdbus'), None, 'libglib2.0-bin', 'glib2'),  # notify.py's KWin script
    Tool('journalctl', 'click to focus probe on KDE', ('journalctl',), None, 'systemd', 'systemd'),  # reads the probe's KWin script report
    Tool('PyPy', 'PyPy runs', ('pypy3',), (3, 10), 'pypy3', 'pypy3'),
    Tool('arm64 cross g++', 'arm64 check', ('aarch64-linux-gnu-g++',), None, 'g++-aarch64-linux-gnu',
         'aarch64-linux-gnu-gcc'),
    Tool('qemu-user', 'arm64 check', ('qemu-aarch64',), None, 'qemu-user qemu-user-binfmt', 'qemu-user qemu-user-binfmt'),
    Tool('Rust', 'mewt build on arm64', ('cargo',), None, 'cargo', 'rust'),  # mewt publishes no arm64 Linux binary
]
LD_PREFIX = '/usr/aarch64-linux-gnu'  # arm64 sysroot of the cross packages on both distributions, for QEMU_LD_PREFIX
PY_VERSION = 'import sys; print(*sys.version_info[:3], sep=".")'
CONFIGURED = ('systemd-run', 'gh', 'ccache', 'chromium')  # their probes check configuration (delegation, login, cache limit, root or snapd), and their rows say what to do
SUBPROCESS = {'run', 'Popen', 'call', 'check_call', 'check_output'}


@functools.cache
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def out(cmd, **kw):
    """(return code, stdout + stderr) of cmd, or (None, reason) when it cannot run or exceeds 120 s."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)
    return r.returncode, (r.stdout + r.stderr).strip()


def version(tool, exe):
    """Version tuple of exe, or None when it prints none."""
    cmd = [exe, '-c', PY_VERSION] if tool.name in ('Python', 'PyPy') else [exe, '--version'] if tool.name == 'git' else [exe, '-dumpfullversion']
    match = re.match(r'(?:git version )?(\d+)(?:\.(\d+))?' if tool.name == 'git' else r'(\d+)(?:\.(\d+))?', out(cmd)[1] or '')
    return tuple(int(g) for g in match.groups() if g) if match else None


def capped(cmd):
    """cmd under a 256 MB memory cap when systemd user scopes work (probes are compiled programs), else cmd."""
    cap = module('setup_memory_cap', '96-Local Testing/_00_memory_cap.py')
    return cap.capped(cmd, 256) if cap.available() else cmd


def compiles(cxx, flags, run=True, env=None):
    """None when a small C++ program builds with flags (and runs, if run), else why not."""
    with tempfile.TemporaryDirectory(prefix='cp-setup-') as d:
        src, exe = Path(d, 'p.cpp'), str(Path(d, 'p'))
        src.write_text('#include <bits/stdc++.h>\nint main(int c, char**) { std::vector<int> v(c, 7); '
                       'return std::accumulate(v.begin(), v.end(), 0) == 7 ? 0 : 1; }\n')
        code, text = out([cxx, '-std=gnu++20', *flags, str(src), '-o', exe])
        if code != 0:
            return 'build: ' + (text.splitlines() or ['failed'])[-1]
        if run:
            code, text = out(capped([exe]), env=env)
            return None if code == 0 else f'run exit {code}: ' + (text.splitlines() or [''])[-1]
    return None


def major(text):
    """The first number of a version in text (`gcov (GCC) 16.2.1`, `LLVM version 23.1.5`, `14`), or None."""
    m = re.search(r'(?<![\w.])(\d+)\.\d+(?:\.\d+)?\b', text or '') or re.fullmatch(r'\s*(\d+)\s*', text or '')
    return int(m[1]) if m else None


def gcov_of(cxx):
    """The gcov of cxx's own version, or None: the one cxx names (-print-prog-name), gcov-<major> (Ubuntu), then gcov.
    A coverage record reads its .gcda files with it (05-testing.md, Coverage)."""
    want = major(out([cxx, '-dumpversion'])[1])
    named = out([cxx, '-print-prog-name=gcov'])[1] or ''
    for exe in dict.fromkeys(e for e in (named if os.path.isabs(named) else shutil.which(named or 'gcov'), shutil.which(f'gcov-{want}'), shutil.which('gcov')) if e):
        if want is not None and major(out([exe, '--version'])[1]) == want:
            return exe
    return None


def probe(tool, exe):
    """Problems found beyond presence and floor (functional probes), as short strings."""
    if exe == 'gcov':  # each installed GCC reads its coverage with its own version
        return [f'{cxx}: no gcov of its version {major(out([cxx, "-dumpversion"])[1])}' for cxx in ('g++', 'g++-14', 'g++-15')
                if shutil.which(cxx) and not gcov_of(cxx)]
    if exe == 'clang++':  # an instrumented build runs and writes its profile
        with tempfile.TemporaryDirectory(prefix='cp-setup-') as d:
            why = compiles(exe, ['-O1', '-fprofile-instr-generate', '-fcoverage-mapping'], env=dict(os.environ, LLVM_PROFILE_FILE=f'{d}/p.profraw'))
            return [f'coverage build {why}'] if why else [] if os.path.exists(f'{d}/p.profraw') else ['coverage build wrote no profile']
    if exe in ('llvm-cov', 'llvm-profdata'):  # a profile is read only by the LLVM version that wrote it
        if not shutil.which('clang++'):
            return ['needs clang++ to compare versions']
        have, want = major(out([exe, '--version'])[1]), major(out(['clang++', '-dumpversion'])[1])
        return [] if have is not None and have == want else [f'{exe} {have or "of unknown version"}, clang++ {want or "of unknown version"}: install the same LLVM version']
    if tool.exes[0] in ('g++', 'g++-14'):
        return [f'{label} {why}' for label, flags in (('ASan/UBSan', ['-fsanitize=address,undefined']), ('static', ['-static']))
                if (why := compiles(exe, flags))]
    if tool.name == 'libclang':  # the bindings must import and find libclang.so
        code, text = out([exe, '-c', 'import clang.cindex as c; c.Index.create()'])
        return [] if code == 0 else ['python3 cannot load clang.cindex: ' + ((text or '').splitlines() or ['failed'])[-1]]
    if tool.name == 'PyYAML':
        code, text = out([exe, '-c', 'import yaml'])
        return [] if code == 0 else ['python3 cannot import yaml: ' + ((text or '').splitlines() or ['failed'])[-1]]
    if exe == 'systemd-run':  # the scope must apply MemoryMax: cgroup v2 with the memory controller delegated
        code, text = out(['systemd-run', '--user', '--scope', '--quiet', '--expand-environment=no', '-p', 'MemoryMax=64M', 'sh', '-c',
                          'cat "/sys/fs/cgroup$(sed -n "s/^0:://p" /proc/self/cgroup)/memory.max"'])
        return [] if text == str(64 << 20) else [f'no memory-capped user scope ({text or code}): enable a systemd user '
                                                 'session with cgroup v2 and the memory controller delegated']
    if exe == 'mewt':  # pinned exactly: the version the evidence records were made with
        mutation = module('setup_mutation', MUTATION)
        have = mutation.mewt_version()
        return [] if have == mutation.MEWT_VERSION else [f"mewt {have or 'of unknown version'}, needs exactly {mutation.MEWT_VERSION}"]
    if tool.name == 'Chromium':  # started as 03-notebook_tester.py starts it: it refuses to run as root, and Ubuntu's package needs a working snapd
        with tempfile.TemporaryDirectory(prefix='cp-setup-', ignore_cleanup_errors=True) as d:
            code, text = out([exe, '--headless', '--disable-gpu', f'--user-data-dir={d}/profile', '--dump-dom',
                              'data:text/html,<script>document.title="cp-"+"setup"</script>'], env={**os.environ, 'TMPDIR': d})
        return [] if code == 0 and '<title>cp-setup</title>' in text else [
            f'{exe} does not start headless ({(text.splitlines() or [f"exit {code}"])[-1]}); 03-notebook_tester.py fails until it does']
    if exe == 'cargo':  # 04-mutation.py install builds mewt from source on arm64
        floor = module('setup_mutation', MUTATION).RUST_FLOOR
        m = re.search(r'(\d+)\.(\d+)', out(['cargo', '--version'])[1])
        return [] if m and (int(m[1]), int(m[2])) >= floor else [f"cargo {m[0] if m else 'of unknown version'}, needs {'.'.join(map(str, floor))}"]
    if exe == 'gh':
        return [] if out(['gh', 'auth', 'status'])[0] == 0 else ['not logged in: gh auth login']
    if exe == 'ccache':  # a full cache evicts what parallel sessions and reruns would hit; limit 0 is unlimited
        stats = dict(line.partition('\t')[::2] for line in (out(['ccache', '--print-stats'])[1] or '').splitlines())
        try:
            size, limit = int(stats['cache_size_kibibyte']), int(stats['max_cache_size_kibibyte'])
        except (KeyError, ValueError):
            return []
        return [f'{size / 2**20:.1f} of {limit / 2**20:.1f} GiB used: raise the limit to the measured need, ccache -M <GiB>Gi '
                '(96-Local Testing/Docs/00-parallel.md, Cache Footprint)'] if limit > 0 and 10 * size >= 9 * limit else []
    if exe == 'bwrap':  # /merge-pr runs every gate on an overlay of the worktree, its layers under /var/tmp
        with tempfile.TemporaryDirectory(prefix='cp-setup-', dir='/var/tmp') as d:
            for x in ('lower', 'upper', 'work'):
                os.mkdir(os.path.join(d, x))
            code, text = out(['bwrap', '--ro-bind', '/', '/', '--overlay-src', f'{d}/lower', '--overlay', f'{d}/upper', f'{d}/work', f'{d}/lower',
                              '--unshare-net', 'touch', f'{d}/lower/probe'])
            ok = code == 0 and os.path.exists(f'{d}/upper/probe') and not os.path.exists(f'{d}/lower/probe')
        return [] if ok else [f'no overlay sandbox ({(text.splitlines() or [code])[-1]}): needs bubblewrap 0.10 or later '
                              'and unprivileged overlayfs (Linux 5.11 or later)']
    if exe == 'lualatex':
        text = (ROOT / '98-Team Notebook/01-notebook.py').read_text()
        names = {n.strip() for group in re.findall(r'usepackage(?:\[[^]]*\])?\{([^}]*)\}', text) for n in group.split(',')}
        return [f'TeX package {n} missing' for n in sorted(names) if shutil.which('kpsewhich') and out(['kpsewhich', n + '.sty'])[0]]
    if exe == 'fc-list':
        book = module('setup_notebook', '98-Team Notebook/01-notebook.py')
        cfg = book.load(book.sources())
        return [f'font {cfg[k]!r} missing' for k in ('body_font', 'code_font') if book.font_status(cfg[k]) is False]
    if tool.name == 'site engine':
        found = module('setup_site', '98-Team Notebook/06-site.py').engine()
        return [found] if isinstance(found, str) else []
    if tool.name == 'cmarkgfm':  # 06-site_tester.py takes it from a site engine's Python or its own
        site = module('setup_site', '98-Team Notebook/06-site.py')
        pythons = [[exe], *(py for e in site.ENGINES if (found := shutil.which(e)) and (py := site.interpreter(found)))]
        return [] if any(out([*py, '-c', 'import cmarkgfm'])[0] == 0 for py in pythons) else ['neither python3 nor a site engine imports cmarkgfm']
    if exe == 'qemu-aarch64':
        cross = shutil.which('aarch64-linux-gnu-g++')
        if not cross:
            return ['needs aarch64-linux-gnu-g++ to build its arm64 probe']
        why = compiles(cross, [], env=dict(os.environ, QEMU_LD_PREFIX=LD_PREFIX))
        return [f'arm64 binary does not run directly ({why}): register binfmt (qemu-user-binfmt)'] if why else []
    return []


def check(tool):
    """(ok, detail) of one tool."""
    exe = next((e for e in tool.exes if shutil.which(e)), None)
    if exe is None:
        return False, 'not found'
    have = version(tool, exe) if tool.floor else None
    if tool.floor and (have is None or have[:len(tool.floor)] < tool.floor or (tool.name == 'GCC 14' and have[0] != 14)):
        return False, f"{exe} {'.'.join(map(str, have or ())) or 'unknown version'}, needs {'.'.join(map(str, tool.floor))}"
    problems = probe(tool, exe)
    return not problems, '; '.join(problems) or (exe + (' ' + '.'.join(map(str, have)) if have else ''))


def platform_check():
    """(ok, detail): Core full packages measure and test their AVX2/FMA/BMI2 kernels on x86-64."""
    if platform.machine() not in ('x86_64', 'AMD64'):
        return False, f'{platform.machine()}: ISA paths skip; Core full packages need x86-64 with AVX2, FMA and BMI2'
    cpu = Path('/proc/cpuinfo')
    lacks = sorted({'avx2', 'fma', 'bmi2'} - set(cpu.read_text().split() if cpu.exists() else ()))
    return not lacks, 'x86-64 lacking ' + ', '.join(lacks) if lacks else 'x86-64 with AVX2, FMA and BMI2'


def clone_check(root=ROOT, mounts=Path('/proc/self/mounts')):
    """(ok, detail), ok None without a mount table: the clone sits on a Linux filesystem, not on a Windows drive that WSL
    mounts through 9p or drvfs (slow and without Linux permissions; CONTRIBUTING). The deepest mount point holding root
    decides, the last mounted on a tie."""
    if not mounts.exists():
        return None, f'no {mounts}'
    unescape = lambda text: re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), text)
    table = [(Path(unescape(f[1])), f[2]) for f in map(str.split, mounts.read_text().splitlines()) if len(f) > 2]
    here = root.resolve()
    *_, point, kind = max(((len(p.parts), i, p, k) for i, (p, k) in enumerate(table) if here.is_relative_to(p)),
                          default=(0, 0, Path('/'), 'unknown'))
    if kind in ('9p', 'drvfs', 'v9fs'):
        return False, f'{kind} at {point}: a Windows drive; clone onto the Linux filesystem, for example ~/src (CONTRIBUTING)'
    return True, f'{kind} at {point}'


def user_check():
    """(ok, detail), ok None without user ids: the scripts run as a normal user. As root Chromium refuses to start, and
    testers whose cases need a file or folder root may not read or write skip or fail (CONTRIBUTING, Platforms)."""
    if not hasattr(os, 'geteuid'):
        return None, 'no user ids'
    uid = os.geteuid()
    return uid != 0, f'uid {uid}' if uid else 'running as root: use a normal user that owns the clone (CONTRIBUTING)'


def role_check():
    if not shutil.which('git'):
        return False, 'needs git'
    plan = module('setup_plan', '00-Guidelines/13-Plan/plan.py')
    try:
        return True, plan.role(ROOT)
    except SystemExit as e:
        return False, str(e)


def hook_check(root=ROOT):
    """(ok, detail) for the checkout at root: core.hooksPath names the main checkout's .claude/githooks, so git runs its
    trusted commit hook in every worktree (.claude/hooks/shell.py, commit); a relative path would run a pull request
    worktree's own copy. plan.py show prints the detail while it is off."""
    if not shutil.which('git'):
        return False, 'needs git'
    code, common = out(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=root)
    if code != 0:
        return False, 'not a git checkout'
    want = Path(common).parent / '.claude/githooks'
    code, have = out(['git', 'config', '--get', 'core.hooksPath'], cwd=root)
    if code == 0 and Path(have).is_absolute() and Path(have).resolve() == want.resolve():
        return True, have
    return False, ('not enabled' if code else f'core.hooksPath is {have!r}') + f'; run: git config core.hooksPath {shlex.quote(str(want))}'


NOTIFY = '.claude/hooks/notify.py'
FOCUS = '.claude/vscode/terminal-focus'
OUTSIDE = 'not in the terminal of VS Code or an editor built from it'


def focus_check(wait=3):
    """(ok, detail), ok None when skipped: a one-shot KWin script, loaded, run and unloaded over D-Bus exactly as
    notify.py's click activation is, with its matching (notify.script) for this checkout's window, counts the windows that
    activation would match and prints them to KWin's journal, read back by the script's unique marker within wait
    seconds. Fails (WARN) on zero matches or no report; skipped outside an editor's terminal, outside KDE, or without
    gdbus/qdbus or journalctl."""
    if os.environ.get('TERM_PROGRAM') != 'vscode':
        return None, OUTSIDE
    if 'KDE' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        return None, 'not KDE'
    if not any(shutil.which(e) for e in ('gdbus', 'qdbus6', 'qdbus')) or not shutil.which('journalctl'):
        return None, 'needs gdbus, qdbus6 or qdbus, and journalctl'
    n = module('setup_notify', NOTIFY)
    product, _, found = n.editor()
    folder, app, pid = n.window(str(ROOT), product.get('nameShort'), found.get('data')), product.get('nameLong', ''), found.get('pid')
    mark, since = f'claude-probe-{os.getpid()}-{time.time_ns()}', int(time.time()) - 1
    if not n.kwin(n.script(folder, app, pid, mark), mark):
        return False, 'KWin did not load the probe script'
    end, report = time.monotonic() + wait, None
    while report is None and time.monotonic() < end:
        for scope in (['--user'], []):  # kwin_wayland runs as a user service; the system journal for other setups
            text = out(['journalctl', *scope, f'--since=@{since}', '-o', 'cat', '-q', '--no-pager'])[1] or ''
            report = next((l for l in text.splitlines() if l.startswith(mark + ' ')), report)
        time.sleep(0.1 if report is None else 0)
    want = f'folder {folder}, pid {pid or "unknown"}, title ending {app!r}'
    if report is None:
        return False, f'no report from the probe script in the journal ({want})'
    matches, by_pid, by_path, by_name, caption = (report[len(mark) + 1:].split(' ', 4) + [''])[:5]
    if matches == '0':
        return False, f'no window matches ({want})'
    return True, f'{matches} matching window(s) ({by_pid} by pid {pid}, {by_path} by full path, {by_name} by name); KWin picks {caption!r}'


def extension_check():
    """(ok, detail), ok None when skipped: whether the editor whose terminal runs this check has the terminal-focus
    extension notify.py opens after a click (a folder named after it in the editor's extensions folder); when it lacks
    it, the command that installs it, a symbolic link of the main checkout's copy (a PowerShell junction on Windows, which
    needs no administrator), which this check never runs."""
    if os.environ.get('TERM_PROGRAM') != 'vscode':
        return None, OUTSIDE
    n = module('setup_notify', NOTIFY)
    product, _, found = n.editor()
    if not (d := n.extensions(product, found)):
        return None, "the editor's product.json names no dataFolderName"
    try:
        have = sorted(e.name for e in d.iterdir() if (e.name == n.EXTENSION or e.name.startswith(n.EXTENSION + '-'))
                      and (e / 'package.json').is_file())
    except OSError:
        have = []
    if have:
        return True, f'{d / have[0]}'
    common = out(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=ROOT)[1] if shutil.which('git') else ''
    src = (Path(common).parent if common and Path(common).name == '.git' else ROOT) / FOCUS
    version = json.loads((ROOT / FOCUS / 'package.json').read_text())['version']
    dst, ps = d / f'{n.EXTENSION}-{version}', lambda p: "'" + str(p).replace("'", "''") + "'"
    install = (f'(PowerShell) New-Item -ItemType Directory -Force {ps(d)} | Out-Null; New-Item -ItemType Junction -Force -Path {ps(dst)} '
               f'-Target {ps(src)} | Out-Null' if n.SYSTEM == 'win32' else
               f'mkdir -p {shlex.quote(str(d))} && ln -sfn {shlex.quote(str(src))} {shlex.quote(str(dst))}')
    return False, (f'not in {d}; install: {install}, then run Developer: Restart Extension Host, and on the first click allow VS Code '
                   'to let the extension open the URI, with Do not ask me again')


def rc_file():
    """The login shell's startup file: ~/.bashrc for bash, $ZDOTDIR/.zshrc (else ~/.zshrc) for zsh, else None."""
    shell, home = Path(os.environ.get('SHELL', '')).name, Path.home()
    return home / '.bashrc' if shell == 'bash' else Path(os.environ.get('ZDOTDIR') or home) / '.zshrc' if shell == 'zsh' else None


def alias_line():
    path = str(GRAB)
    if re.fullmatch(r'[^\'"$`\\!]*', path):
        return "alias grab='python3 \"" + path + "\"'"
    return 'alias grab=' + shlex.quote('python3 ' + shlex.quote(path))


def alias_target(line):
    """The script an `alias grab=...` line hands python3, else None: $NAME and ${NAME} expanded unless the value holds a
    single quote, a leading ~ unless quoted. Forms it does not model ($(...), backquotes, a variable beside a single quote)
    keep their text, so the check warns where it cannot tell."""
    try:
        value = shlex.split(line, comments=True)[1].partition('=')[2]
        words = shlex.split(value)
    except (ValueError, IndexError):
        return None
    if len(words) != 2 or words[0] != 'python3':
        return None
    path = words[1] if "'" in value else os.path.expandvars(words[1])
    return Path(os.path.expanduser(path) if not re.search('[\'"]~', value) else path).resolve()


def alias_check():
    rc, fix = rc_file(), f'python3 {shlex.quote(str(Path(__file__).resolve()))} --alias'
    if rc is None:
        return False, f'{os.environ.get("SHELL") or "no $SHELL"}: add to its startup file: {alias_line()}'
    where = '~/' + str(rc.relative_to(Path.home())) if rc.is_relative_to(Path.home()) else str(rc)
    try:
        defs = [l for l in rc.read_text(errors='replace').splitlines() if ALIAS.match(l)] if rc.exists() else []
    except OSError as e:
        return False, f'{where} unreadable: {e.strerror}'
    if not defs:
        return False, f'not in {where}; add it: {fix}'
    if alias_target(defs[-1]) != GRAB.resolve():
        return False, f'{where} defines grab differently; replace it: {fix}'
    return True, f'in {where}'


def write_alias():
    """Writes alias_line() into rc_file(): replaces the last grab alias, keeping its indentation, or appends it."""
    rc, line = rc_file(), alias_line()
    if rc is None:
        print(f'{os.environ.get("SHELL") or "no $SHELL"}: unknown startup file; add this line to it:\n{line}', file=sys.stderr)
        return 1
    try:
        text = rc.read_text() if rc.exists() else ''
        lines = text.splitlines(keepends=True)
        hits = [i for i, l in enumerate(lines) if ALIAS.match(l)]
        if hits and alias_target(lines[hits[-1]]) == GRAB.resolve():
            print(f'{rc} already runs {GRAB} as grab')
            return 0
        if hits:
            old = lines[hits[-1]]
            lines[hits[-1]] = old[:len(old) - len(old.lstrip())] + line + '\n'
            rc.write_text(''.join(lines))
        else:
            rc.write_text(text + ('\n' if text and not text.endswith('\n') else '') + line + '\n')
    except OSError as e:
        print(f'{rc}: {e.strerror}; add this line to it:\n{line}', file=sys.stderr)
        return 1
    print(f'{"replaced the grab alias in" if hits else "added to"} {rc}: {line}\nOpen a new terminal, or run: source {shlex.quote(str(rc))}')
    return 0


def distro(choice):
    if choice:
        return choice
    try:
        ids = re.findall(r"""^ID(?:_LIKE)?=["']?([^"'\n]*)""", Path('/etc/os-release').read_text(), re.M)
    except OSError:
        return None
    words = ' '.join(ids).split()
    return 'arch' if 'arch' in words else 'ubuntu' if {'ubuntu', 'debian'} & set(words) else None


def install(tools, where):
    """Install commands for tools on distribution where (both when unknown): one for the plain packages, each once, then
    one per tool that needs more steps; an `AUR:` hint or a whole `sudo` command stands as written."""
    lines = []
    for d, cmd in (('ubuntu', 'sudo apt install '), ('arch', 'sudo pacman -S ')):
        if where in (None, d):
            pkgs = [t.ubuntu if d == 'ubuntu' else t.arch for t in tools]
            plain = [p for p in pkgs if '&&' not in p and not p.startswith(('AUR', 'sudo '))]
            lines += [f'  {d}: {cmd}' + ' '.join(dict.fromkeys(' '.join(plain).split()))] if plain else []
            lines += [f'  {d}: ' + (p if p.startswith(('AUR', 'sudo ')) else cmd + p) for p in pkgs if p not in plain]
    return lines


def commands(path, data=None):
    """Executables a Python file runs by a literal name: subprocess command heads (first argument or args=; an
    os.environ.get or os.getenv default counts) and shutil.which arguments, through any import alias. data: the file's
    bytes when the caller has read them."""
    tree = ast.parse(path.read_bytes() if data is None else data)
    names, alias = set(), {}  # alias: local name -> 'subprocess' or 'shutil' (modules), or 'subprocess.run' (functions)
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            alias.update({a.asname or a.name: a.name for a in n.names if a.name in ('subprocess', 'shutil')})
        elif isinstance(n, ast.ImportFrom) and n.module in ('subprocess', 'shutil'):
            alias.update({a.asname or a.name: f'{n.module}.{a.name}' for a in n.names})
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        name = (f'{alias.get(f.value.id)}.{f.attr}' if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                else alias.get(f.id) if isinstance(f, ast.Name) else None)
        a = n.args[0] if n.args else next((k.value for k in n.keywords if k.arg in ('args', 'cmd')), None)
        if name == 'shutil.which' and a is not None:
            names.add(a)
        elif name and name.startswith('subprocess.') and name[11:] in SUBPROCESS and isinstance(a, (ast.List, ast.Tuple)) and a.elts:
            head = a.elts[0]
            if isinstance(head, ast.Call) and ast.unparse(head.func) in ('os.environ.get', 'os.getenv') and len(head.args) == 2:
                head = head.args[1]
            names.add(head)
    return {n.value for n in names if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def cached_commands(root, files, cache):
    """{file: commands()} for files under root, read through the JSON file cache: each script's result is kept under the
    SHA-256 of its bytes, valid while this module's source and the Python version are unchanged, so a repeated lint (the
    consistency validator after each batch of edits) parses only changed scripts (user decision 2026-11-12). The cache is
    rewritten atomically with the current scripts only; an unreadable or foreign one is ignored and replaced, and an
    unwritable one costs only the speed-up."""
    analysis = hashlib.sha256(Path(__file__).read_bytes() + sys.version.encode()).hexdigest()
    try:
        old = json.loads(Path(cache).read_text())
        old = old['entries'] if old.get('analysis') == analysis and isinstance(old.get('entries'), dict) else {}
    except (OSError, ValueError, AttributeError, RecursionError):  # RecursionError: deeply nested JSON
        old = {}
    out, keep = {}, {}
    for f in files:
        data = (root / f).read_bytes()
        key = hashlib.sha256(data).hexdigest()
        hit = old.get(key)
        names = set(hit) if isinstance(hit, list) and all(isinstance(x, str) for x in hit) else commands(root / f, data)
        out[f], keep[key] = names, sorted(names)
    if keep != old:
        tmp = Path(cache).with_name(f'.{Path(cache).name}.{os.getpid()}')
        try:
            tmp.write_text(json.dumps({'analysis': analysis, 'entries': keep}))
            os.replace(tmp, cache)
        except OSError:
            with contextlib.suppress(OSError):
                tmp.unlink(missing_ok=True)
    return out


def undeclared(root=ROOT, cache=None):
    """(file, executable) pairs for tracked scripts outside OLD and 95-Resources running a tool TOOLS lacks; cache: a
    JSON file for cached_commands(), None to parse every script."""
    files = subprocess.run(['git', 'ls-files', '-z', '--', '*.py'], cwd=root, capture_output=True, text=True,
                           check=True).stdout.split('\0')
    files = [f for f in sorted(files) if f and not f.startswith(('OLD/', '95-Resources/')) and (root / f).is_file()]
    found = cached_commands(root, files, cache) if cache else {f: commands(root / f) for f in files}
    declared = {e for t in TOOLS for e in t.exes}
    return [(f, name) for f in files for name in sorted(found[f]) if Path(name).name not in declared]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('distro', nargs='?', default='', help='ubuntu or arch: install hints for it (default: detected)')
    parser.add_argument('--lint', action='store_true', help='list tools scripts run that TOOLS does not declare')
    parser.add_argument('--alias', action='store_true', help="write the grab alias into the login shell's startup file")
    args = parser.parse_args()
    if args.distro not in ('', 'ubuntu', 'arch'):
        parser.error(f'distribution must be ubuntu or arch, not {args.distro!r}')
    if args.lint:
        found = undeclared()
        for f, name in found:
            print(f'UNDECLARED {name} in {f}')
        return int(bool(found))
    if args.alias:
        return write_alias()
    missing, failed = [], False
    rows = [(None, 'platform', None, platform_check()), *((t, t.name, t.need, check(t)) for t in TOOLS),
            (None, 'clone filesystem', 'Linux filesystem clone', clone_check()),
            (None, 'user', 'Chromium and file permission tests', user_check()), (None, 'role', None, role_check()), (None, 'grab alias', 'grab from any folder', alias_check()),
            (None, 'commit hook', 'rule checks on every commit', hook_check()),
            (None, 'click to focus', 'KWin finds the window', focus_check()), (None, 'terminal focus', 'a click shows the terminal', extension_check())]
    out = []
    for tool, name, need, (ok, detail) in rows:
        label = 'SKIP' if ok is None else 'OK' if ok else 'WARN' if need or name == 'platform' else 'FAIL'
        failed |= label == 'FAIL'
        out.append(f'{label:4}  {name}{f" ({need})" if need else ""}: {detail}')
        if tool and not ok and (detail == 'not found' or tool.exes[0] not in CONFIGURED):
            missing.append(tool)
    if missing:
        out += ['Install:', *'\n'.join(install(missing, distro(args.distro))).split('\n')]
    out.append('FAIL: a required tool is missing or below its floor' if failed else 'PASS: every required tool works')
    print('\n'.join(fitted(out)))
    return int(failed)


def fitted(lines):
    """The result within the room /setup-check's SKILL.md leaves its `!` line after a compaction (SUP34): OK and SKIP
    rows go first when lines must be cut, and the whole result to setup-check.txt in the session's scratchpad."""
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    import plan  # here, not at the top: 03-consistency.py and plan.py load this module
    size, rest = plan.room_of(Path(__file__).with_name('SKILL.md')), ''
    if sum(map(plan.cost, lines)) > size:  # fit()'s own measure, so a cut result is always spilled
        where = plan.spill('setup-check', '\n'.join(lines) + '\n')
        rest = f'{where} holds the whole result' if where else 'the whole result could not be written'
    return plan.fit(lines, size, rest, lambda line: not line.startswith(('OK ', 'SKIP ')))


if __name__ == '__main__':
    raise SystemExit(main())
