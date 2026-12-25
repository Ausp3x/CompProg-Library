#!/usr/bin/env python3
"""Memory-safe execution of library tests, benchmarks and ad-hoc commands.

Every test entry point calls ``ensure()`` (the shared runners do so on import). The first,
uncapped invocation becomes a small supervisor:

1. For ``full`` or ``stress`` mode (``--mode`` or ``CP_TEST_MODE``) it first reruns the same
   command in quick mode under the pre-flight cap and skips the long run when quick fails or
   is killed.
2. It reruns the command inside a transient systemd user scope with ``MemoryMax`` set to the
   cap, swap disabled and ``OOMPolicy=continue``. A runaway process is killed alone (exit -9),
   the rest of the desktop is untouched, and the runner reports the failure.
3. The scope's first process is a reporter (run_lead()) running the command: once the command exits it prints
   ``MEMORY peak=... cap=... oom_kills=...``, with a FAIL line when the cap killed anything (the command itself
   included), and kills whatever the command left in the scope, a process that changed its session included.
4. The reporter gets SIGUSR2 when the supervisor dies, however it dies (a SIGKILL from a caller's timeout
   included), and lead() turns that into the end of the whole scope, so nothing in it outlives its supervisor.

5. Before any of it, the supervisor waits until ``_00_memory_gate.py`` admits the run's expected peak (the peak
   recorded for the entry and mode, else the cap; ``--need`` or ``ensure(need=...)`` override), so concurrent
   runs of several sessions queue instead of being killed. A benchmark driver (``*_benchmark.py``) and a command
   given ``--alone`` also wait until they can run alone, and hold every other gated run back while they run
   (an exclusive reservation, user decision 2026-11-26), since a timing taken beside other runs is not evidence.
6. After a passing run of a tester or benchmark that reserved its recorded peak, the supervisor records its peak (the largest of
   the pre-flight's and the main scope's, which the scope's first process writes to CP_MEMORY_PEAK) and seconds in
   ``.run-stats.json``, unless 01-run.py started it (CP_RUN_STATS_OWNER), which records its own runs, or the main scope
   wrote no peak (a run that took results from _00_cpp_test_runner.py's result cache).
7. A tester whose heavy compiles run in scopes of their own (``Builder.build_all``) reserves only the memory its own scope
   needs until they are done, recorded under its key and ``builds``, and the rest of its need when its runs start (runs();
   user decision 2026-12-24), so that it holds none for runs whose compiles still queue. Without that record it reserves BUILDS_MB.
8. A tester, 02-integration.py and ``06-compare.py same`` of this checkout record how the run ended and on which files
   (_00_records.py; user decisions 2026-12-24); ``--again``, which the shell hook reads, is dropped from their arguments.

Ad-hoc probes and benchmarks: ``python3 _00_memory_cap.py [--mb N] [--need N] [--key NAME] [--alone] [--build] [--quiet] [--time S] -- <command> [args...]``.
``--quiet`` prints nothing of its own unless the cap killed something, so a compiler run through it keeps its output
(``_00_cpp_test_runner.Builder`` runs a heavy compile this way, outside its tester's cap, with ``--time 0``, its caller timing it).
``--build`` marks a heavy compile, of which a session keeps two running or queued while another session waits (_00_memory_gate.py).
``--key`` names the `.run-stats.json` record a passing run adds its peak and seconds to (06-compare.py: a rig's builds).
A command none of whose words names a tester, a benchmark driver or another entry point (ENTRY_SUFFIXES, ENTRY_NAMES), such as
a scratch binary, runs under a time limit of ``--time`` seconds (default TIME_LIMIT; 0 none, 05-testing.md, Memory Safety):
past it the command and every process it started are killed, a FAIL line names the limit and the exit status is 124, as
``timeout`` gives, so a looping probe cannot hold its reservation (an exclusive one under --alone) for ever.

Environment: CP_TEST_MEMORY_MB (main cap, default 4096), CP_TEST_PREFLIGHT_MB (default 2048),
CP_TEST_PREFLIGHT=0 skips the pre-flight, CP_TEST_COVERAGE=1 (07-checks.py --coverage, instrumented builds) doubles the
main cap and records its peak under a key of its own, reserving half the cap before it has one, CP_MEMORY_CAPPED marks a process already inside a cap,
CP_MEMORY_SUPERVISOR (the supervisor's pid) marks the scope's first process until lead() takes it, CP_MEMORY_OOM_ADJ the
oom_score_adj the outermost reporter had, CP_MEMORY_NEED the MB the run was to reserve (_00_memory_gate.loose() reads
it when no reservation covers the scope), CP_MEMORY_REPORTED a reporter around the entry point (without it, as in a scope
capped() makes alone, ensure() reports at exit), CP_MEMORY_BUILDS and CP_MEMORY_RUNS the record of a tester's need while it
compiles and the MB its runs add with the time they are expected to end (ensure() takes both from the environment), CP_MEMORY_PEAK the file the reporter writes the peak to unless the entry
point marked it unrecorded() (ensure() takes it from the environment).
Without a systemd user manager the run continues uncapped and says so.
"""
import atexit
import contextlib
import ctypes
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _00_memory_gate  # noqa: E402

MAIN_MB = int(os.environ.get('CP_TEST_MEMORY_MB', '4096'))
PREFLIGHT_MB = int(os.environ.get('CP_TEST_PREFLIGHT_MB', '2048'))
ENTRY_SUFFIXES = ('_tester.py', '_benchmark.py')
ENTRY_NAMES = ('02-integration.py', '06-compare.py')  # entry points without a tester or benchmark suffix
BUILDS_MB = 2048  # what a tester without a record of its need while it compiles reserves for it: 112 to 1,293 MB measured on 2026-12-24
TIME_LIMIT = 600  # seconds of a command line run that names no entry point (--time; user decision 2026-11-29)
_available = None
BUILDS = None  # (the .run-stats.json key of the need while compiling, '' in the pre-flight, the MB runs() still has to reserve, when they should end), until runs()
PEAK_FILE = None  # where report() writes the scope's peak for its supervisor (CP_MEMORY_PEAK), or unrecorded() 'none'


def available():
    """True when transient memory-capped user scopes work on this machine: a probe scope's own cgroup v2 memory.max holds
    its cap (systemd starts a scope but drops MemoryMax silently where the memory controller is not delegated)."""
    global _available
    if _available is None:
        probe = 'read -r l < /proc/self/cgroup && cat "/sys/fs/cgroup${l#0::}/memory.max"'
        _available = bool(shutil.which('systemd-run')) and subprocess.run(
            ['systemd-run', '--user', '--scope', '--quiet', '-p', 'MemoryMax=64M', 'sh', '-c', probe],
            capture_output=True, text=True).stdout.strip() == str(64 << 20)
    return _available


def capped(command, mb):
    """The command prefixed with a memory-capped scope (unchanged when scopes are unavailable)."""
    if not available():
        return list(command)
    return ['systemd-run', '--user', '--scope', '--quiet', '--expand-environment=no',
            '-p', f'MemoryMax={mb}M', '-p', 'MemorySwapMax=0', '-p', 'OOMPolicy=continue', '--', *command]


def cgroup_dir():
    """This process's cgroup v2 directory, or None."""
    try:
        return Path('/sys/fs/cgroup') / Path(open('/proc/self/cgroup').read().split('::', 1)[1].strip()).relative_to('/')
    except (OSError, ValueError, IndexError):
        return None


def cgroup_stats():
    """(peak bytes, oom kills) of the current cgroup, or None outside cgroup v2."""
    try:
        path = cgroup_dir()
        peak = int((path / 'memory.peak').read_text())
        events = dict(line.split() for line in (path / 'memory.events').read_text().splitlines())
        return peak, int(events.get('oom_kill', 0))
    except (OSError, ValueError, TypeError):
        return None


def scope_dir():
    """This process's cgroup directory when it is a capped scope (run-*.scope), else None."""
    path = cgroup_dir()
    return path if path is not None and re.fullmatch(r'run-.+\.scope', path.name) else None


def kill_others(path):
    """SIGKILL every process of the scope at path but this one, again for what forked meanwhile."""
    for _ in range(10):
        with contextlib.suppress(OSError, ValueError):
            others = [int(x) for x in (path / 'cgroup.procs').read_text().split() if int(x) != os.getpid()]
            if not others:
                return
            for pid in others:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGKILL)


def end_scope(*_):
    """SIGKILL every process of this capped scope, this one included: its supervisor is gone, so nothing else would."""
    path = scope_dir()
    if path is not None:
        with contextlib.suppress(OSError):
            (path / 'cgroup.kill').write_text('1')  # Linux 5.14+
        kill_others(path)  # older kernels
    os._exit(128 + signal.SIGKILL)


def lead():
    """In a capped scope's reporter: its supervisor's death (SIGUSR2, the parent-death signal supervise() sets)
    ends the whole scope. Children do not inherit the role."""
    supervisor = os.environ.pop('CP_MEMORY_SUPERVISOR', None)
    if supervisor is None:
        return
    signal.signal(signal.SIGUSR2, end_scope)
    if os.getppid() != int(supervisor):  # it died before the handler existed
        end_scope()


def parent_death(sig):
    """A Popen preexec_fn giving the child sig when this process dies (prctl PR_SET_PDEATHSIG), at once if it died since the
    fork; None without prctl."""
    try:
        prctl = ctypes.CDLL(None, use_errno=True).prctl  # resolved before the fork
    except (OSError, AttributeError):
        return None
    parent = os.getpid()
    def bind():
        if signal.getsignal(sig) != signal.SIG_IGN:
            signal.signal(sig, signal.SIG_DFL)  # a handler inherited from the parent would swallow sig until the exec
        prctl(1, int(sig))
        if os.getppid() != parent:
            os.kill(os.getpid(), sig)
    return bind


def unrecorded():
    """Called by an entry point whose run's peak is not its suite's (it took results from a cache): the supervisor records none."""
    global PEAK_FILE
    if PEAK_FILE:
        with contextlib.suppress(OSError):
            Path(PEAK_FILE).write_text('none')
    PEAK_FILE = None


def runs(light=0):
    """Called by a tester whose heavy compiles are done and whose runs start (Builder.concurrently): record what its scope needed until
    now, at least the ``light`` MB its compiles inside the cap declared, and reserve the rest of its need until it ends."""
    global BUILDS
    if BUILDS is None:
        return
    (key, more, end), BUILDS = BUILDS, None
    if key and (stats := cgroup_stats()):
        with contextlib.suppress(OSError):
            _00_memory_gate.remember({key: [max(stats[0] >> 20, light, 1), 0]})
    if more:
        reservation = _00_memory_gate.held(more, f'{Path(sys.argv[0]).name} runs', secs=max(1, end - time.monotonic()) if end else 0, part=True)
        reservation.__enter__()
        atexit.register(reservation.__exit__, None, None, None)


def report():
    """The scope's MEMORY line and, unless the entry point marked it unrecorded(), its peak in PEAK_FILE."""
    stats = cgroup_stats()
    cap = os.environ.get('CP_MEMORY_CAPPED', 'none')
    if stats is None or cap == 'none':
        return
    peak, kills = stats
    if PEAK_FILE:
        with contextlib.suppress(OSError):
            if not Path(PEAK_FILE).read_text():
                Path(PEAK_FILE).write_text(str(peak >> 20))
    if os.environ.get('CP_MEMORY_QUIET') != '1':
        try:
            print(f'MEMORY peak={peak >> 20}MB cap={cap}MB oom_kills={kills}', flush=True)
        except OSError:
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    if kills:
        print(f'FAIL memory cap: {kills} process(es) killed at the {cap} MB cap; '
              'look for unbounded allocation or reduce the mode size', file=sys.stderr, flush=True)


def exit_code(code):
    """Shell-style exit status: a signal -k becomes 128 + k."""
    return code if code >= 0 else 128 - code


def is_mode_flag(arg):
    """'--mode' or an argparse abbreviation of it ('--mo', '--mod'), optionally with '=value'."""
    flag = arg.split('=', 1)[0]
    return len(flag) >= 4 and '--mode'.startswith(flag)


def mode_of(argv, honours_env):
    """(mode, source): an explicit --mode, else, when the entry reads it, CP_TEST_MODE or the runners' default 'full'; an
    entry that ignores CP_TEST_MODE has no mode from it, so an exported one starts no pre-flight (06-compare.py)."""
    for i, a in enumerate(argv):
        if is_mode_flag(a):
            if '=' in a:
                return a.split('=', 1)[1], 'argv'
            if i + 1 < len(argv):
                return argv[i + 1], 'argv'
    if honours_env and 'CP_TEST_MODE' in os.environ:
        return os.environ['CP_TEST_MODE'], 'env'
    return ('full', 'env') if honours_env else (None, 'env')


def texts(main):
    """[(file name, text)] of the entry point and of the shared runners it imports (_00_tool_tests.py is the tool testers')."""
    text = main.read_text()
    runners = re.findall(r'^(?:from (?=_\w*runner)|import (?=_00_tool_tests\b))(\w+)', text, re.M)
    return [(main.name, text), *((p.name, p.read_text()) for r in runners for d in (main.parent, main.parent.parent) if (p := d / (r + '.py')).is_file())]


def honours_mode_env(main):
    """True when the entry point or a shared runner it imports reads CP_TEST_MODE."""
    return any('CP_TEST_MODE' in text for _, text in texts(main))


def builds_first(main):
    """True for a tester of a library folder that makes its builds at once (Builder.build_all) and then runs them (concurrently)."""
    return main.name.endswith('_tester.py') and bool(re.match(r'0[1-7]-', main.parent.name)) and any(
        'build_all(' in text and 'concurrently(' in text for name, text in texts(main) if name != '_00_cpp_test_runner.py')


def sigkill_note(code, peak='MEMORY unknown'):
    if re.search(r'oom_kills=[1-9]', peak):
        return 'killed at the memory cap'
    return 'killed by SIGKILL (the memory cap if a MEMORY line above shows oom_kills > 0, otherwise an external kill)' if code in (-9, 137) else 'failed'


def descendants(pid):
    """The pids of every living descendant of pid, from /proc (empty without it)."""
    children = {}
    for stat in Path('/proc').glob('[0-9]*/stat'):
        with contextlib.suppress(OSError, ValueError, IndexError):
            fields = stat.read_text().rsplit(')', 1)[1].split()
            children.setdefault(int(fields[1]), []).append(int(stat.parent.name))
    out, todo = [], list(children.get(pid, ()))
    while todo:
        out.append(todo.pop())
        todo += children.get(out[-1], ())
    return out


def timed_out(p, command, limit):
    """Kill p and every process it started, after a FAIL line naming the limit; the exit status of `timeout`."""
    print(f'FAIL {Path(command[0]).name}: over its time limit of {limit:g} s, killed with every process it started '
          '(_00_memory_cap.py --time SECONDS; 0 for none)', file=sys.stderr, flush=True)
    for pid in [*descendants(p.pid), p.pid]:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
    return 124


def forwarding(command, limit=0, **kw):
    """subprocess.run that passes SIGTERM and SIGHUP on to the child: sent to this supervisor alone, they would orphan it.
    A child still running after limit seconds (0: none) is killed with its descendants and the status is 124."""
    with subprocess.Popen(command, **kw) as p:
        old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGHUP)}
        for s, h in old.items():
            if h is not signal.SIG_IGN:  # nohup keeps SIGHUP ignored
                signal.signal(s, lambda sig, _: p.send_signal(sig))
        code = None
        try:
            try:
                out, err = p.communicate(timeout=limit or None)
            except subprocess.TimeoutExpired:
                code = timed_out(p, command, limit)
                out, err = p.communicate()
        finally:
            for s, h in old.items():
                signal.signal(s, h)
        return subprocess.CompletedProcess(command, p.returncode if code is None else code, out, err)


def run_lead():
    """The reporter, a capped scope's first process: `python -c ... DIR LIMIT command...` (reporter()). It skips core dumps, ends
    the scope when its supervisor dies (lead()), runs the command under the time limit, reports and ends what the command
    left in the scope; its status is the command's."""
    global PEAK_FILE
    signal.signal(signal.SIGINT, lambda *_: None)  # the command's group gets the signal too: wait for its own cleanup
    skip_core_dumps()
    lead()
    PEAK_FILE = os.environ.get('CP_MEMORY_PEAK')  # left for the entry point's ensure(), which may mark it unrecorded()
    os.environ['CP_MEMORY_REPORTED'] = '1'
    with contextlib.suppress(OSError, ValueError):  # an outer reporter's command raised it: back to the first reporter's value
        adj = Path('/proc/self/oom_score_adj')
        os.environ['CP_MEMORY_OOM_ADJ'] = base = os.environ.get('CP_MEMORY_OOM_ADJ') or str(int(adj.read_text()))
        adj.write_text(base)
    group = os.getpgid(0)
    with contextlib.suppress(OSError):  # out of the supervisor's group: a SIGKILL to the group (01-run.py's stop) spares the reporter
        os.setpgid(0, 0)
    signal.signal(signal.SIGTTOU, signal.SIG_IGN)  # its MEMORY line under `stty tostop`, outside the foreground group
    def command():
        signal.signal(signal.SIGTTOU, signal.SIG_DFL)
        with contextlib.suppress(OSError):
            os.setpgid(0, group)  # back in the supervisor's group, for the terminal's SIGINT
        with contextlib.suppress(OSError), open('/proc/self/oom_score_adj', 'w') as f:
            f.write('1000')  # the cap's OOM kill picks the command and its children, never the reporter
    code = forwarding(sys.argv[3:], int(sys.argv[2]), preexec_fn=command).returncode
    report()
    if os.environ.get('CP_MEMORY_CAPPED', 'none') != 'none' and (path := scope_dir()) is not None:  # its own scope, not an outer one
        kill_others(path)
    sys.exit(exit_code(code))


def skip_core_dumps():
    hard = resource.getrlimit(resource.RLIMIT_CORE)[1]
    if hard == resource.RLIM_INFINITY or hard >= 1:  # at 1 the kernel skips a piped core_pattern: 190 ms per death probe under systemd-coredump
        resource.setrlimit(resource.RLIMIT_CORE, (1, hard))


def reporter(command, limit=0):
    """command run by run_lead() with a time limit of limit seconds (0: none); -I keeps the working directory off sys.path."""
    return [sys.executable, '-I', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import _00_memory_cap; _00_memory_cap.run_lead()',
            str(Path(__file__).resolve().parent), str(limit), *command]


def entry(command):
    """Whether a word of the command names a tester, a benchmark driver or another entry point, which needs no time limit."""
    return any(Path(a).name.endswith(ENTRY_SUFFIXES) or Path(a).name in ENTRY_NAMES for a in command)


def supervise(command, mode=None, source='env', label=None, need=None, key=None, alone=False, quiet=False, limit=0, build=False, builds=None):
    """Run command under the pre-flight (when mode is full/stress) and main caps and a time limit of limit seconds (0: none), once the memory gate admits need MB
    (default: the main cap; _00_memory_gate.py), alone when `alone` (an exclusive reservation); return its exit status. With key (its .run-stats.json key) a passing run
    adds its peak and seconds to its record (_00_memory_gate.remember()), unless 01-run.py started it (CP_RUN_STATS_OWNER), which
    records its own runs. quiet keeps the gate's WAIT and ADMIT lines and the scope's MEMORY line unprinted. build marks a heavy compile; builds, the
    key of a tester's need while it compiles, makes it reserve that first (BUILDS_MB unrecorded) and the rest when its runs start (runs())."""
    label = label or Path(command[1] if len(command) > 1 else command[0]).name
    secs = _00_memory_gate.stats(key)[1]  # read before 01-run.py's mark drops the key, so its suites backfill too
    key = None if os.environ.pop('CP_RUN_STATS_OWNER', None) else key  # popped: entries this run starts record themselves
    peaks = [] if key else None
    need = MAIN_MB if need is None else need
    builds = builds if available() else None  # without scopes its runs could not reserve the rest
    peak = _00_memory_gate.stats(builds)[0]
    first = need if not builds else _00_memory_gate.need_of(peak, need) if peak else min(BUILDS_MB, need)
    with contextlib.ExitStack() as stack:
        out = stack.enter_context(open(os.devnull, 'w')) if quiet else sys.stderr
        stack.enter_context(_00_memory_gate.held(first, label, out=out, secs=secs, exclusive=alone, build=build, whole=need))
        start = time.monotonic()
        os.environ['CP_MEMORY_NEED'] = str(need)  # read from the scope when no reservation covers it (_00_memory_gate.loose())
        try:
            code = capped_run(command, mode, source, label, peaks, limit, (builds, need - first, secs and start + secs) if builds else None)
        finally:
            del os.environ['CP_MEMORY_NEED']
        seconds = round(time.monotonic() - start, 1)
    if peaks and not code:
        try:
            _00_memory_gate.remember({key: [max(peaks), seconds]})
        except OSError as e:
            print(f'WARNING {label}: its peak was not recorded ({e.strerror})', file=sys.stderr, flush=True)
    return code


def capped_run(command, mode, source, label, peaks=None, limit=0, builds=None):
    """The capped run of supervise(), each scope's command run by a reporter(); peaks, when a list, gets the pre-flight's and
    the main scope's peaks in MB; builds is the key and the MB each scope's runs() records and
    reserves, and when the run is expected to end (0: unknown)."""
    signal.signal(signal.SIGINT, lambda *_: None)  # the child's group gets the signal too: wait for its own cleanup
    base, scope = {k: v for k, v in os.environ.items() if k not in ('CP_MEMORY_BUILDS', 'CP_MEMORY_RUNS')}, available()
    later = lambda cap, key: dict(CP_MEMORY_BUILDS=key, CP_MEMORY_RUNS=f'{min(builds[1], cap)} {builds[2]}') if builds and scope else {}
    if not scope:
        print(f'WARNING {label}: no systemd user scope; running WITHOUT a memory cap', file=sys.stderr, flush=True)
    mark = lambda mb: str(mb) if scope else 'none'
    if scope:  # the reporter ends the scope when this supervisor dies (lead())
        base['CP_MEMORY_SUPERVISOR'] = str(os.getpid())
    bound = dict(preexec_fn=parent_death(signal.SIGUSR2)) if scope else {}
    if mode in ('full', 'stress') and os.environ.get('CP_TEST_PREFLIGHT', '1') != '0':
        quick, env = list(command), dict(base, CP_MEMORY_CAPPED=mark(PREFLIGHT_MB), CP_TEST_MODE='quick', **later(PREFLIGHT_MB, ''))  # its smaller need is not recorded
        env.pop('CP_PASS_SKIPS', None)  # nor what quick mode leaves out: the run after it does that (_00_records.py)
        if source == 'argv':
            quick = ['quick' if i and is_mode_flag(command[i - 1]) and '=' not in command[i - 1]
                     else command[i].split('=', 1)[0] + '=quick' if is_mode_flag(a) and '=' in a else a
                     for i, a in enumerate(command)]
        result = forwarding(capped(reporter(quick, limit), PREFLIGHT_MB), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **bound)
        peak = next((l for l in result.stdout.splitlines() if l.startswith('MEMORY ')), 'MEMORY unknown')
        if exit_code(result.returncode) == 128 + signal.SIGINT:  # the quick run itself died of the interrupt
            print(f'INTERRUPTED {label}: pre-flight quick run stopped by SIGINT; {mode} run skipped', file=sys.stderr, flush=True)
            return 128 + signal.SIGINT
        if result.returncode:
            tail = '\n'.join((result.stdout + result.stderr).splitlines()[-40:])
            print(f'{tail}\nFAIL {label}: pre-flight quick run {sigkill_note(result.returncode, peak)} ({peak}); {mode} run skipped',
                  file=sys.stderr, flush=True)
            return exit_code(result.returncode) or 1
        if peaks is not None:
            peaks += [int(x) for x in re.findall(r'^MEMORY peak=(\d+)MB', result.stdout, re.M)]
        timings = [l if l.startswith('TIMING ') else 'OVERHALF pre-flight quick ' + l.removeprefix('OVERHALF ')  # for 01-run.py's NOTEs
                   for l in result.stdout.splitlines() if l.startswith(('TIMING ', 'OVERHALF '))]
        print('\n'.join([f'PREFLIGHT {label}: quick passed, {peak}', *timings]), flush=True)
    env = dict(base, CP_MEMORY_CAPPED=mark(MAIN_MB), **later(MAIN_MB, builds and builds[0]))
    if scope and peaks is not None:
        fd, env['CP_MEMORY_PEAK'] = tempfile.mkstemp(prefix='cp-peak-')
        os.close(fd)
    try:
        code = forwarding(capped(reporter(command, limit), MAIN_MB), env=env, **bound).returncode
        if 'CP_MEMORY_PEAK' in env:
            try:
                peaks.append(int(Path(env['CP_MEMORY_PEAK']).read_text()))
            except (OSError, ValueError):  # the main scope wrote none (a run answered from the result cache): no record
                peaks.clear()
    finally:
        if 'CP_MEMORY_PEAK' in env:
            os.unlink(env['CP_MEMORY_PEAK'])
    if code in (-9, 137):
        print(f'FAIL {label}: {sigkill_note(code)} (cap {MAIN_MB} MB, exit {exit_code(code)})', file=sys.stderr, flush=True)
    return exit_code(code)


def passes():
    """The module that records a run's result (_00_records.py), or None in a copy of this folder without it."""
    try:
        import _00_records
        return _00_records
    except ImportError:
        return None


def ensure(force=False, mb=None, need=None, variant=None, own=None):
    """Make the running entry point memory-capped; returns only inside the cap (or the warned uncapped fallback).

    ``mb`` raises or lowers the main cap for one suite; CP_TEST_MEMORY_MB still wins when set. ``need`` is the memory the
    gate waits for (0: none, for a wrapper whose heavy children gate themselves); by default the peak recorded for the
    entry in its mode, else the cap, and only then does a tester or benchmark record its own peak. ``variant``, a callable
    returning the options an entry's peak depends on (02-integration.py, 06-compare.py run), makes it record and reserve
    under its key followed by them too. ``own`` is what an unrecorded run reserves instead of its cap when its heavy builds
    run in scopes and reservations of their own (Builder.outside()), so that they do not count twice.
    """
    global MAIN_MB, PEAK_FILE, BUILDS
    if mb and 'CP_TEST_MEMORY_MB' not in os.environ:
        MAIN_MB = mb
    sys.argv[1:] = [a for a in sys.argv[1:] if a != '--again']  # read by the shell hook alone (_00_records.refusal())
    if os.environ.get('CP_MEMORY_CAPPED'):  # inside the cap
        if 'CP_PASS_SKIPS' in os.environ and (records := passes()):
            records.watch_skips()
        PEAK_FILE = os.environ.pop('CP_MEMORY_PEAK', None) or PEAK_FILE  # for unrecorded(); processes this one starts do not see it
        later, rest = os.environ.pop('CP_MEMORY_BUILDS', None), os.environ.pop('CP_MEMORY_RUNS', '')
        BUILDS = BUILDS if later is None else (later, *map(float, rest.split()))
        if not os.environ.pop('CP_MEMORY_REPORTED', None) and os.environ['CP_MEMORY_CAPPED'] != 'none':
            skip_core_dumps()  # a scope capped() made without a reporter (merge_pr.py's sandbox): this process reports
            atexit.unregister(report)
            atexit.register(report)
        return
    main = getattr(sys.modules.get('__main__'), '__file__', None)
    if not main:
        return
    main = Path(main).resolve()
    if not force and not (main.name.endswith(ENTRY_SUFFIXES) or main.name in ENTRY_NAMES):
        return
    mode, source = mode_of(sys.argv[1:], honours_mode_env(main))
    sys.stdout.flush()
    coverage = os.environ.get('CP_TEST_COVERAGE') == '1'  # instrumented builds (07-checks.py --coverage): twice the cap, a record of their own, half reserved before it
    if coverage and 'CP_TEST_MEMORY_MB' not in os.environ:
        own = own or MAIN_MB
        MAIN_MB *= 2
    v = variant() if variant and need is None else None  # parsed before the cap: a bad option exits uncapped
    recorded = need is None and (main.name.endswith(ENTRY_SUFFIXES) or v)
    v = ' '.join(filter(None, [v, 'coverage' * coverage])) or None
    key = _00_memory_gate.key(mode, main, v) if recorded else None
    need = need if need is not None else _00_memory_gate.recorded(mode, main, MAIN_MB, v, own if own and available() else None) if key else MAIN_MB  # a record only under a key it writes
    run = lambda: supervise([sys.executable, str(main), *sys.argv[1:]], mode, source, main.name, need, key,
                            main.name.endswith('_benchmark.py'), builds=f'{key} builds' if key and builds_first(main) else None)
    here = Path(__file__).resolve().parents[1]
    records = passes() if main.is_relative_to(here) and (main.name.endswith('_tester.py') or main.name == '02-integration.py'
                                                         or main.name == '06-compare.py' and sys.argv[1:2] == ['same']) else None
    raise SystemExit(records.recorded(main.relative_to(here).as_posix(), sys.argv[1:], run) if records else run())


if __name__ == '__main__':
    args = sys.argv[1:]
    usage = 'usage: _00_memory_cap.py [--mb N] [--need N] [--key NAME] [--alone] [--build] [--quiet] [--time S] -- <command> [args...]'
    need, limit, key, on = None, None, None, set()
    while args and (args[0] in ('--alone', '--build', '--quiet') or args[0].split('=', 1)[0] in ('--mb', '--need', '--time', '--key')):
        if args[0] in ('--alone', '--build', '--quiet'):
            on.add(args.pop(0))
            continue
        flag, (value, args) = args[0].split('=', 1)[0], (args[0].split('=', 1)[1], args[1:]) if '=' in args[0] else ((args[1:2] or [''])[0], args[2:])
        if flag == '--key' and value:  # the .run-stats.json key a passing run records its peak under
            key = value
            continue
        if not value.isdigit() or (flag == '--mb' and int(value) < 16):
            raise SystemExit(usage + '\n--mb needs an integer of at least 16, --need and --time a nonnegative integer, --key a name')
        if flag == '--mb':
            MAIN_MB = int(value)
        elif flag == '--time':
            limit = int(value)
        else:
            need = int(value)
    if args[:1] == ['--']:
        args = args[1:]
    if not args:
        raise SystemExit(usage)
    os.environ.pop('CP_MEMORY_CAPPED', None)
    os.environ.pop('CP_MEMORY_QUIET', None)
    if '--quiet' in on:
        os.environ['CP_MEMORY_QUIET'] = '1'
    limit = (0 if entry(args) else TIME_LIMIT) if limit is None else limit
    raise SystemExit(supervise(args, None, 'env', Path(args[0]).name, need, key, alone='--alone' in on, quiet='--quiet' in on, limit=limit, build='--build' in on))
