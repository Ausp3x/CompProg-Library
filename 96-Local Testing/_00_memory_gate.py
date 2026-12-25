#!/usr/bin/env python3
"""Memory admission gate (SUP33, SUP34): a capped run waits until the machine's free memory covers its expected peak.

`_00_memory_cap.supervise()` holds `held(need, label)` around every capped run (testers, benchmarks, `02-integration.py`,
`06-compare.py`, the mutation campaign's baselines and mutants and ad-hoc `_00_memory_cap.py -- <command>` runs), so
runs of several sessions queue instead of meeting the OOM killer (2026-11-17, 2026-11-18). The need is the run's recorded
peak (`.run-stats.json`, 11/10 of it plus 64 MB, as `01-run.py` schedules), else its cap (`ensure(own=...)`: less).

One JSON file of reservations, rewritten under an exclusive lock, is shared by the user's processes: each entry names a
supervisor (pid and start time, so a dead or reused pid drops out), its need, whether it runs or waits, since when, its
last poll and its recorded seconds. Times are CLOCK_MONOTONIC (time.monotonic()), which is shared by every process and
stops while the machine sleeps, so after a resume the waiters' polls are as far apart as before and none finds another
stale. A waiter is admitted when it is the oldest live waiter (one that polled within STALE seconds) and MemAvailable,
less what running reservations may still grow into (need minus the current memory of the capped scopes below them, reclaimable
page cache excluded, each once, and the PSS of their other descendants; a descendant holding its own running reservation counts
under that one, since a recorded peak covers only its own scope), less its own need, leaves margin(): RESERVE_MB, and in the
shared file also what the capped scopes without a reservation may still grow into and the swap missing from SWAP_MB. A younger waiter
starts past the head (backfill) when it fits now and its recorded seconds end before the head is expected to fit, by the
running reservations' recorded seconds. A run inside a running reservation of its ancestor does not queue, since the
waiters before it may wait for that very reservation, but needs its whole need beside it. It is admitted with a WARNING when only its own ancestors run, since
they wait for it, when nothing else runs, since waiting would not free the memory, and, the oldest such run, when every
running reservation waits for a queued run below it (two sessions' nested runs). Polls every second, reading /proc before it
takes the lock (look()); a lock whose holder did nothing for LOCK_WAIT seconds (a stopped one) makes the run warn and go on
without the gate, while one whose holder still works, however slowly, is waited for.

An exclusive run (`held(..., exclusive=True)`: a timing measurement, user decision 2026-11-26) needs the machine alone. It
starts once no other gated run is running except its own ancestors and runs that wait for an exclusive run below them
(idle until it ends), and no older exclusive run waits; it passes older ordinary waiters, never older exclusive ones, unless it
runs inside a running exclusive run, whose part it is.
While it waits, no younger run starts past it except inside a running reservation (which must end first anyway); while
it runs, every run but its own descendants waits. A nested run that breaks a wait cycle (above) never defers to an
exclusive waiter, which waits for busy runs itself. Code from before this rule in another checkout sees its entry (an
extra key `excl`) as an ordinary reservation.

A heavy compile (`held(..., build=True)`: Builder's, `--build`) carries the session that started it (session()). While a run of
another session waits for memory, two of a session's compiles (BUILDS) keep their places, running or queued; the others stand
back: they start behind every waiter that came meanwhile, and only a session that runs more compiles
waits for them (user decision 2026-12-24). While a timed run waits, which starts only once every running tester has ended,
the compiles of those testers know no limit; nor do those of a timed run itself, for whose end everyone waits. A tester that compiles in such
scopes first reserves what its own scope needs until then and names its `whole` need, by which alone it passes an older waiter; it
reserves the rest once its builds are done (`_00_memory_cap.runs()`).
The user's hold on timed runs (user decision 2026-12-24): `python3 _00_memory_gate.py hold` lets no exclusive run of any session
start until `release`, or until a logout or restart clears $XDG_RUNTIME_DIR; without an argument the command prints whether
they are held, and all three print the timed runs running and waiting. A timed run already running ends as usual, runs inside
it included. The others wait and say that the user holds them; ordinary runs go on as if those waiters, and the runs idle until
they end (except a run's own ancestors), were not there. A held entry's beat is saved as 0, so code from before the hold in another
checkout takes it for stale and lets its ordinary runs pass; its timed runs do not see the hold. The hold is a file beside the reservations file, `<name>.hold`, so a gate of its own has its own hold.

`remember()` merges peaks into `.run-stats.json` under its own lock, each record the maxima of its last RECENT runs:
`supervise()` records the runs it starts and `01-run.py` its own.

Environment: CP_MEMORY_GATE (the reservations file, default $XDG_RUNTIME_DIR/cp-memory-gate.json; `0` turns the gate
off), CP_MEMORY_GATE_RESERVE_MB (default 2048), CP_MEMORY_GATE_STATE (a file the first held() of a process writes `wait`
to while queued and `run` after, so a caller's timeout can leave out the queue: a compile of Builder), CP_RUN_STATS
(the recorded peaks, default `.run-stats.json` in this folder of the main checkout, which every linked worktree shares
(user decision 2026-11-26); tests point it at a temporary file).
"""
import contextlib
import errno
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

RESERVE_MB = int(os.environ.get('CP_MEMORY_GATE_RESERVE_MB', '2048'))
MEMINFO = Path('/proc/meminfo')
PROC = Path('/proc')
CGROUP = Path('/sys/fs/cgroup')
SCOPES = 'user.slice/user-{0}.slice/user@{0}.service/app.slice'.format(os.getuid())  # below CGROUP: where `systemd-run --user --scope` puts a run
POLL = 1.0
STALE = 30  # seconds after which a waiter that stopped polling (stopped, hung) no longer holds its place
SMALL_MB = 1024  # a run needing at most this starts past older waiters while measured memory covers it (decide)
SMALL_ROOM_MB = 2048  # the MB such runs of other lineages may hold at once, so that the waiters they pass lose a bounded amount
BUILDS = 2  # heavy compiles a session keeps running or queued while a run of another session waits (decide)
SWAP_MB = 4096  # free swap (at most the swap's size) below which the margin grows by what is missing (swap_short)
LOCK_WAIT = 10.0  # seconds a lock's holder may do nothing before the run goes on without it: far above a locked section's time
LOCK_POLL = 0.005
HERE = Path(__file__).resolve().parent  # 96-Local Testing: keys name entries relative to it


def main_checkout(root):
    """The main checkout of the repository whose top level is root: a linked worktree's `.git` file names its git
    directory, whose `commondir` leads to the shared one (git-worktree(1)); root itself otherwise."""
    try:
        gitdir = root / (root / '.git').read_text().removeprefix('gitdir:').strip()
        common = (gitdir / (gitdir / 'commondir').read_text().strip()).resolve()
    except (OSError, ValueError):
        return root
    return common.parent if common.name == '.git' else root


STATS = Path(os.environ.get('CP_RUN_STATS') or main_checkout(HERE.parent) / HERE.name / '.run-stats.json')
RECENT = 3  # runs a record keeps
HOLD = 'the user holds all timed runs until they release them'


def store():
    """The reservations file, or None when the gate is off."""
    where = os.environ.get('CP_MEMORY_GATE', '')
    if where == '0':
        return None
    return Path(where) if where else Path(os.environ.get('XDG_RUNTIME_DIR') or tempfile.gettempdir()) / 'cp-memory-gate.json'


def session():
    """Who runs this process, for BUILDS: its Claude Code session, else its checkout (a person's terminals, CI)."""
    return os.environ.get('CLAUDE_CODE_SESSION_ID') or str(HERE.parent)


def hold_file(path):
    """The file whose existence holds the timed runs of the reservations file path."""
    return path.with_name(path.name + '.hold')


def need_of(peak, cap):
    """The memory a run reserves: 11/10 of its recorded peak plus 64 MB, at most its cap, else its cap (01-run.py schedules by it too)."""
    return min(peak * 11 // 10 + 64, cap) if peak else cap


def key(mode, main, variant=None):
    """The .run-stats.json key of main (an entry under 96-Local Testing) in mode, `run` without one (a benchmark), then
    variant (the options its peak depends on) when given; None outside the folder."""
    try:
        return f'{mode or "run"} {Path(main).resolve().relative_to(HERE).as_posix()}' + (f' {variant}' if variant else '')
    except ValueError:
        return None


def stats(k):
    """(peak MB, seconds) recorded under key k, each 0 when missing or malformed."""
    try:
        v = json.loads(STATS.read_text()).get(k) if k else None
        number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < x < float('inf')
        return (v[0] if isinstance(v[0], int) and v[0] > 0 else 0), (v[1] if len(v) > 1 and number(v[1]) else 0)
    except (OSError, ValueError, TypeError, AttributeError, IndexError, KeyError):
        return 0, 0


def recorded(mode, main, cap, variant=None, own=None):
    """need_of the peak recorded for main (an entry under 96-Local Testing) in mode and variant, else own (at most cap), else cap."""
    peak = stats(key(mode, main, variant))[0]
    return need_of(peak, cap) if peak or not own else min(own, cap)


def remember(updates):
    """Merge {key: [peak MB, seconds]} into .run-stats.json under its lock, so no concurrent writer's update is lost; the
    file is replaced atomically, and written even without updates, as 01-run.py always leaves one. A record keeps the
    last RECENT runs' pairs after its peak and seconds, which are their maxima (user decision 2026-11-24): a lighter
    suite lowers its record after RECENT runs, while one light, partial or warm-cache run cannot. A two-element record,
    written before this rule or by code from before it, counts as one run. A lock whose holder is stuck (LOCK_WAIT) merges without it."""
    def pair(x):
        return isinstance(x, list) and len(x) >= 2 and all(isinstance(y, (int, float)) and not isinstance(y, bool) and abs(y) < float('inf') for y in x[:2])

    def merge():
        try:
            data = json.loads(STATS.read_text())
        except (OSError, ValueError):
            data = {}
        data = data if isinstance(data, dict) else {}
        for k, v in updates.items():
            old = data.get(k)
            runs = [r for r in old[2] if pair(r)] if pair(old) and len(old) > 2 and isinstance(old[2], list) else [old[:2]] if pair(old) else []
            runs = [r[:2] for r in runs][-(RECENT - 1):] + [list(v)]
            data[k] = [max(r[0] for r in runs), max(r[1] for r in runs), runs]
        save(STATS, json.dumps(data, indent=0, sort_keys=True) + '\n')
    try:
        with locked(STATS):
            merge()
    except TimeoutError:
        merge()


def available():
    """MemAvailable in MB, or None without /proc/meminfo."""
    try:
        return int(re.search(r'^MemAvailable:\s+(\d+)', MEMINFO.read_text(), re.M)[1]) >> 10
    except (OSError, TypeError):
        return None


def swap_short():
    """MB of free swap missing from SWAP_MB (from its size when smaller): once swap is full, whatever other programs grow by
    comes out of the memory the gate counts as free (the machine-wide kills of 2026-12-22 all had no swap left)."""
    try:
        text = MEMINFO.read_text()
        total, free = (int(re.search(rf'^{k}:\s+(\d+)', text, re.M)[1]) >> 10 for k in ('SwapTotal', 'SwapFree'))
    except (OSError, TypeError):
        return 0
    return max(0, min(SWAP_MB, total) - free)


def stat(pid):
    """(parent pid, start time) of pid, or None when it is gone."""
    try:
        fields = (PROC / str(pid) / 'stat').read_text().rsplit(')', 1)[1].split()
        return int(fields[1]), int(fields[19])
    except (OSError, IndexError, ValueError):
        return None


def lineage(pid, parent):
    """The ancestors of pid by parent ({child pid: parent pid})."""
    out = set()
    while (pid := parent.get(pid, 0)) > 0 and pid not in out:
        out.add(pid)
    return out


def children():
    """{parent pid: [child pids]} of every process."""
    out = {}
    for d in PROC.iterdir():
        if d.name.isdigit() and (s := stat(int(d.name))):
            out.setdefault(s[0], []).append(int(d.name))
    return out


def scope(pid):
    """(path, MB) of the run-*.scope cgroup pid runs in: memory.current less memory.stat's `file` without its `shmem`
    (tmpfs files such as /tmp's, which stay), the page cache the kernel can reclaim, at least 0; MB None without
    memory.current; None outside such a scope."""
    try:
        path = CGROUP / (PROC / str(pid) / 'cgroup').read_text().split('::', 1)[1].strip().lstrip('/')
    except (OSError, IndexError):
        return None
    if not re.fullmatch(r'run-.+\.scope', path.name):
        return None
    try:
        current = int((path / 'memory.current').read_text())
    except (OSError, ValueError):
        return path, None
    try:
        text = (path / 'memory.stat').read_text()
        field = lambda name: int(m[1]) if (m := re.search(rf'^{name} (\d+)$', text, re.M)) else 0
        cache = max(0, field('file') - field('shmem'))
    except (OSError, ValueError):
        cache = 0
    return path, max(0, current - cache) >> 20


def rss_mb(pid):
    try:
        return int((PROC / str(pid) / 'statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE') >> 20
    except (OSError, IndexError, ValueError):
        return 0


def pss_mb(pid):
    """pid's proportional set size (each shared page split among the processes mapping it), else its RSS."""
    try:
        return int(re.search(r'^Pss:\s+(\d+) kB', (PROC / str(pid) / 'smaps_rollup').read_text(), re.M)[1]) >> 10
    except (OSError, TypeError, ValueError):
        return rss_mb(pid)


def usage(pid, tree, runs=()):
    """MB a reservation's run holds now: each run-*.scope its descendants run in, once, except the one pid runs in itself
    (a campaign reserving in its own capped process), plus the PSS of the descendants outside such scopes; a descendant
    in runs (the pids of the other running reservations) and its own descendants count under that reservation instead."""
    own = (scope(pid) or (None,))[0]
    seen, total, todo = set(), 0, [c for c in tree.get(pid, []) if c not in runs]
    while todo:
        p = todo.pop()
        todo += [c for c in tree.get(p, []) if c not in runs]
        s = scope(p)
        if s and s[0] != own and s[1] is not None:
            total += s[1] * (s[0] not in seen)
            seen.add(s[0])
        else:
            total += pss_mb(p)
    return total


def loose(parent, runs):
    """MB the user's capped scopes outside every running reservation (runs, their pids) may still grow into: a run that went on
    without the gate, or a scope made without it (merge_pr.py's sandbox, 05-extraction.py's compiles). Such a scope is expected to reach the need its
    supervisor declared (CP_MEMORY_NEED: 0 for a wrapper whose children reserve for themselves), else its cap."""
    total = 0
    for path in (CGROUP / SCOPES).glob('run-*.scope'):
        try:
            pids = [int(x) for x in (path / 'cgroup.procs').read_text().split()]
            cap = int((path / 'memory.max').read_text()) >> 20
            top = [p for p in pids if parent.get(p) not in pids]  # not a build's supervisor inside the scope, whose reservation is the build's
            if not pids or any(lineage(p, parent) & runs for p in top):
                continue
            declared = re.search(rb'(?:^|\0)CP_MEMORY_NEED=(\d+)', (PROC / str(pids[0]) / 'environ').read_bytes())
        except (OSError, ValueError):  # gone meanwhile, or without a cap (`max`): no run of ours
            continue
        now = scope(pids[0])
        total += max(0, (min(int(declared[1]), cap) if declared else cap) - (now[1] or 0 if now else 0))
    return total


def margin(parent, runs):
    """MB an admission leaves free: RESERVE_MB and, in the user's shared file, swap_short() and loose(); a file CP_MEMORY_GATE
    names is a gate of its own, which cannot tell the shared one's runs from runs without a reservation."""
    return RESERVE_MB + (0 if os.environ.get('CP_MEMORY_GATE') else swap_short() + loose(parent, runs))


def shadow(spare, head, running, grows, used, now):
    """When the head waiter is expected to fit: each running reservation ends at its admission plus its recorded seconds
    (now when unrecorded, as it may), freeing what it holds and may still grow into; the last end when even all of them
    leave it short (it then starts with nothing else running). running leaves out the head's ancestors, which end after it."""
    short, end = head['need'] - spare, now
    if short <= 0:
        return now
    for end, gain in sorted((e['admit'] + e['secs'] if e.get('secs', 0) > 0 and 'admit' in e else now, grows(e) + used(e)) for e in running):
        short -= gain
        if short <= 0:
            break
    return end


def decide(free, me, entries, grows, mine, above=lambda e: (), used=lambda e: 0, now=None, keep=None, hold=False):
    """(admit, text) for entry me among the live entries: free is MemAvailable in MB, grows(entry) the MB a running
    entry may still use and used(entry) the MB its run holds now, mine the pids of me's ancestors, above(entry) those of
    another entry, now the poll's clock (default me's beat), keep the MB to leave free (margin(), default
    RESERVE_MB), hold whether the user holds the timed runs. text is the WARNING of an admission, or why an exclusive run or
    the user holds me back.

    A waiter whose last poll is STALE seconds older than me's holds no place. A run inside a running reservation (its
    ancestor's) does not queue, since the waiters before it may wait for that very reservation, but must fit beside it,
    as a recorded peak covers only its own scope. Behind an older waiter, me starts only by backfill: it fits
    now and its recorded seconds end before the oldest waiter is expected to fit (shadow()); or as a small run: it fits
    now, needs at most SMALL_MB, the small runs of other lineages already running leave it room within SMALL_ROOM_MB,
    and the oldest waiter does not fit now (one that does goes next), so that a short job never queues behind a chain of
    heavy ones for memory that is free (user decision 2026-12-02). As small runs may follow each other without end, the oldest
    waiter that fits with RESERVE_MB alone starts, with a WARNING, once only small runs run beside it. A tester that reserves the
    memory of its runs later (`whole`) passes an older waiter only if its whole need fits now, and is small only by that need.

    admit is None for a heavy compile that stands back: while a run of another session waits (one that stands back itself counts
    only for a session that runs more compiles than that one's), BUILDS older or running compiles of its own session are enough, and it goes behind every waiter (wait()). While an exclusive run waits, a compile inside a
    running reservation never stands back: that run starts only when the reservation ends. Nor does one inside a running
    exclusive run, for whose end everyone waits."""
    now = me.get('beat', me['since']) if now is None else now
    keep = RESERVE_MB if keep is None else keep
    beat = lambda e: e.get('beat', e['since'])
    order = lambda e: (e['since'], e['pid'])
    lineage_of = lambda e: mine if e is me else above(e)
    timed = {e['pid'] for e in entries if e.get('excl') and e['state'] == 'run'}
    apart = lambda e: e.get('excl') and timed.isdisjoint(lineage_of(e))  # an exclusive run inside a running one is part of it
    if hold:
        if apart(me):
            return False, HOLD
        back = [e for e in entries if e['state'] == 'wait' and apart(e)]
        idle = set().union(*map(above, back)) - set(mine)  # their ancestors grow no further until they ran
        entries = [e for e in entries if e not in back and e['pid'] not in idle]
    running = [e for e in entries if e is not me and e['state'] == 'run']
    waiting = [e for e in entries if e is not me and e['state'] == 'wait' and beat(e) >= beat(me) - STALE]
    inside = [e for e in running if e['pid'] in mine]
    others = [e for e in running if e['pid'] not in mine]
    spare = None if free is None else free - sum(map(grows, running)) - keep
    fits = spare is None or spare >= me['need']
    ahead = [e for e in waiting if order(e) < order(me)]
    alone = [e for e in waiting if e.get('excl')]
    whole = lambda e: max(e['need'], e.get('whole', 0))
    builds = lambda by: sum(bool(e.get('build')) and e.get('by') == by for e in running)
    if me.get('build') and not (inside and (alone or timed & set(mine))) and any(
            e.get('by') != me.get('by') and not (e.get('back') and builds(me.get('by')) <= builds(e.get('by'))) for e in waiting):
        ours = [e for e in [*running, *ahead] if e.get('build') and e.get('by') == me.get('by') and not e.get('back')]
        if len(ours) >= BUILDS:
            return None, f'{BUILDS} compiles of this session run or queue while another session waits'
    if any(e.get('excl') for e in others):
        return False, 'an exclusive (timed) run holds the machine'
    if me.get('excl'):  # runs whose exclusive descendant waits are idle until it ends; older exclusive runs go first
        busy = [e for e in others if not any(e['pid'] in above(w) for w in alone)]
        if busy or apart(me) and any(order(w) < order(me) for w in alone):
            return False, ''
        if fits:
            return True, ''
        return True, f'{free} MB available, {me["need"]} MB needed and {keep} MB kept free; it runs alone now'
    if not inside and any(order(w) < order(me) for w in alone):
        return False, 'an exclusive (timed) run waits ahead of it'
    first = min(ahead, key=order, default=None)
    small = (whole(me) <= SMALL_MB and whole(me) + sum(whole(e) for e in others if whole(e) <= SMALL_MB and not e.get('part')) <= SMALL_ROOM_MB
             and first and spare is not None and spare < first['need'])
    if not inside and first and not (fits and spare is not None and spare >= whole(me) and (small or me.get('secs', 0) > 0 and now + me['secs'] <=
                                     shadow(spare, first, [e for e in running if e['pid'] not in above(first)], grows, used, now))):
        return False, ''
    if fits:
        return True, ''
    short = f'{free} MB available, {me["need"]} MB needed and {keep} MB kept free'
    if others and not ahead and spare + keep - RESERVE_MB >= me['need'] and all(whole(e) <= SMALL_MB for e in others):
        return True, f'{short}; only small runs hold it back, so it runs now with {RESERVE_MB} MB kept free'
    if not others:
        held = f'{len(running)} ancestor run(s) hold reservations' if running else 'no other gated run is running'
        return True, f'{short}; {held}, so it runs now'
    queued = [*waiting, me]
    nested = [e for e in queued if not e.get('excl') and any(r['pid'] in lineage_of(e) for r in running)  # an exclusive one waits for runs,
              and timed <= set(lineage_of(e))]  # and one outside a running exclusive run for that run
    if inside and all(any(r['pid'] in lineage_of(w) for w in queued) for r in running) and min(nested, key=order) is me:
        return True, f'{short}; every running gated run waits for a queued run below it, so the oldest of those runs now'
    return False, ''


class Late(Exception):
    """locked(): the caller's deadline passed at the lock."""


def holder(lock):
    """What changes while the processes holding the open file lock work: their pids (/proc/locks, by inode number, then those with
    this very file open, since numbers repeat across devices, whose names there differ from st_dev on btrfs) with their page
    faults and CPU ticks; () when none shows."""
    def opened(p):
        with contextlib.suppress(OSError):  # it ended, or another user's
            for fd in (PROC / p / 'fd').iterdir():
                with contextlib.suppress(OSError):
                    if os.path.samestat(fd.stat(), mine):
                        return True
        return False
    try:
        mine = os.fstat(lock.fileno())
        pids = [p for p in re.findall(rf'^\d+: FLOCK +ADVISORY +WRITE (\d+) \S+:{mine.st_ino} ', (PROC / 'locks').read_text(), re.M) if opened(p)]
        return tuple((p, *(PROC / p / 'stat').read_text().rsplit(')', 1)[1].split()[7:13]) for p in pids)
    except (OSError, IndexError):  # it ended meanwhile
        return ()


@contextlib.contextmanager
def locked(path, wait=None, until=None):
    """Hold path's lock file exclusively; TimeoutError once its holder did nothing for wait seconds (LOCK_WAIT; holder()), Late
    once the time.monotonic() deadline until passed while another process held it."""
    wait = LOCK_WAIT if wait is None else wait
    with open(path.with_name(path.name + '.lock'), 'a') as lock:
        deadline = seen = None
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if deadline is None:
                    deadline, seen = time.monotonic() + wait, holder(lock)
                if until is not None and time.monotonic() >= until:
                    raise Late from None
                if time.monotonic() >= deadline:
                    if not wait or (now := holder(lock)) == seen:
                        raise TimeoutError(errno.ETIMEDOUT, f'its holder did nothing for {wait:g} s') from None
                    deadline, seen = time.monotonic() + wait, now  # slow, or another holder: the queue moves
                time.sleep(LOCK_POLL)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def load(path):
    """The live entries of the reservations file."""
    try:
        entries = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    ok = lambda e: (isinstance(e, dict) and all(isinstance(e.get(k), int) for k in ('pid', 'start', 'need'))
                    and all(isinstance(e.get(k, 0.0), (int, float)) for k in ('since', 'beat', 'secs', 'admit')) and 'since' in e
                    and e.get('state') in ('wait', 'run'))
    return [e for e in entries if ok(e) and (stat(e['pid']) or (0, None))[1] == e['start']] if isinstance(entries, list) else []


def save(path, text):
    tmp = path.with_name(f'{path.name}.{os.getpid()}')
    try:
        tmp.write_text(text)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def mark(state, word):
    """Write word to the CP_MEMORY_GATE_STATE file, if any."""
    if state:
        with contextlib.suppress(OSError):
            Path(state).write_text(word)


def queued(pid):
    """Whether pid or a process below it waits in the gate (05-extraction.py testers leaves that time out of a tester's limit)."""
    path = store()
    waiting = {e['pid'] for e in load(path) if e['state'] == 'wait'} if path else ()
    if not waiting:
        return False
    parent = {c: p for p, cs in children().items() for c in cs}
    return any(p == pid or pid in lineage(p, parent) for p in waiting)


def look(path, me):
    """What a poll reads before it takes the lock, since the walk of /proc is most of its time: (MemAvailable, {pid: parent pid},
    {pid: MB its run holds} of the running reservations, margin()). A run admitted after it is missing from the third and
    counts with its whole need. A `part` (held()) runs in the scope its supervisor's reservation measures: it holds only what
    that scope holds beyond the supervisor's need, so that the two together count each MB once."""
    running = {e['pid']: e for e in load(path) if e['state'] == 'run' and e['pid'] != me['pid']}
    runs = set(running)
    tree = children()
    parent = {c: p for p, cs in tree.items() for c in cs}
    used = {pid: usage(pid, tree, runs - {pid}) for pid in runs}
    for pid in runs:
        if running[pid].get('part') and (above := lineage(pid, parent) & runs):
            whole = max(above, key=lambda p: len(lineage(p, parent)))  # the nearest
            used[pid] = max(0, used[whole] - running[whole]['need'])
            used[whole] -= used[pid]
    return available(), parent, used, margin(parent, runs)


def wait(path, me, label, out, until=None, state=None):
    """Block until me is admitted (its entry then runs) and return True; print WAIT once, and again when the user's hold
    begins or ends meanwhile, then ADMIT, and any WARNING.
    Return False, still queued, once the time.monotonic() deadline until has passed."""
    waited = said = None
    while True:
        free, parent, used, keep = look(path, me)
        mine = lineage(me['pid'], parent)
        with locked(path, until=until):
            me['beat'] = time.monotonic()
            entries = [e for e in load(path) if e['pid'] != me['pid']] + [me]
            lines = {e['pid']: lineage(e['pid'], parent) for e in entries if e['state'] == 'wait'}
            # read again: the wait for the lock may have been long, and what grew during look() counts there as used
            free = min((mb for mb in (free, available()) if mb is not None), default=None)
            admit, text = decide(free, me, entries, lambda e: max(0, e['need'] - used.get(e['pid'], 0)), mine,
                                 lambda e: lines[e['pid']], lambda e: used.get(e['pid'], 0), keep=keep, hold=hold_file(path).exists())
            me['state'] = 'run' if admit else 'wait'
            me.pop('back', None)
            if admit is None:  # behind every waiter, those of code from before this rule included
                me['since'], me['back'] = me['beat'], True
            if admit:
                me['admit'] = me['beat']
            if text == HOLD:
                me['beat'] = 0.0  # stale to code from before the hold, whose ordinary runs would wait behind it
            save(path, json.dumps(entries))
        if admit:
            break
        if until is not None and time.monotonic() >= until:
            print(f'STOP {label}: its deadline passed in the memory queue', file=out, flush=True)
            return False
        if waited is None:
            waited = time.monotonic()
            mark(state, 'wait')
        if said is None or (text == HOLD) != (said == HOLD):
            why = ('waits until no other gated run runs, to be timed alone' if me.get('excl') and text != HOLD else text
                   or f'needs {me["need"]} MB beside the running gated runs')
            print(f'WAIT {label}: {why} (_00_memory_gate.py); queued', file=out, flush=True)
        said = text
        time.sleep(POLL)
    if admit and text:
        print(f'WARNING {label}: memory gate: {text}', file=out, flush=True)
    if waited is not None:
        print(f'ADMIT {label}: after {time.monotonic() - waited:.0f} s in the memory queue', file=out, flush=True)
    return True


@contextlib.contextmanager
def held(need, label, out=sys.stderr, until=None, secs=0, exclusive=False, build=False, whole=0, part=False):
    """Wait for admission of a run needing need MB and expected to take secs seconds (0: unknown), hold its reservation
    while the block runs, then release it; an ordinary need of 0 or less, or the gate turned off, passes at once. With
    exclusive (a timed run) it also waits until it can run alone (decide()), whatever its need. build marks a heavy compile, which
    may stand back for other sessions, whole the MB a run will need once its builds are done, when more than need, and part a
    reservation inside the scope of the one above it, which it extends (_00_memory_cap.runs(), look()). Yields whether it was
    admitted: False only when the time.monotonic() deadline until passed in the queue, and the caller then skips its run."""
    path, state = store(), os.environ.pop('CP_MEMORY_GATE_STATE', None)
    if path is None or (need <= 0 and not exclusive):
        yield True
        return
    me = {'pid': os.getpid(), 'start': (stat(os.getpid()) or (0, 0))[1], 'need': max(0, int(need)), 'label': label, 'state': 'wait',
          'since': time.monotonic(), 'secs': secs, 'by': session(), **({'excl': True} if exclusive else {}), **({'build': True} if build else {}),
          **({'whole': int(whole)} if whole > need else {}), **({'part': True} if part else {})}
    patience = limit = None
    try:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            admitted = wait(path, me, label, out, until, state)
        except Late:
            print(f'STOP {label}: its deadline passed at the lock of the memory queue', file=out, flush=True)
            admitted = False
        except OSError as e:  # an unusable reservations file or a lock whose holder is stuck never stops a run
            print(f'WARNING {label}: memory gate unavailable ({e.strerror}); running without it', file=out, flush=True)
            admitted, patience = None, 0 if isinstance(e, TimeoutError) else None
        mark(state, 'run')
        if not admitted:  # past the deadline, or without the gate: no entry of it stays while the block runs
            limit = None if until is None else time.monotonic() + 1
            release(path, me, patience, limit)
        yield admitted is not False
    finally:  # also after an interrupt while queued
        release(path, me, patience, limit)


def release(path, me, wait=None, until=None):
    """Remove me's entry, if saved: one left from a failed or interrupted wait would block every later waiter. After a
    lock timeout it tries the lock once, and past a deadline until until: a dead or stale entry holds no place anyway."""
    with contextlib.suppress(OSError, Late), locked(path, wait, until):
        entries = load(path)
        if any(e['pid'] == me['pid'] for e in entries):
            save(path, json.dumps([e for e in entries if e['pid'] != me['pid']]))


def main(args):
    """The command line: hold or release the user's timed runs (module docstring), then print the state."""
    if args not in ([], ['hold'], ['release']):
        raise SystemExit('usage: _00_memory_gate.py [hold | release]')
    path = store()
    if path is None:
        raise SystemExit('the gate is off (CP_MEMORY_GATE=0), so there is nothing to hold')
    hold = hold_file(path)
    if args:
        act = hold.touch if args == ['hold'] else lambda: hold.unlink(missing_ok=True)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                with locked(path):  # so that no poll that saw no hold admits a timed run after this
                    act()
            except TimeoutError as e:
                act()
                print(f'WARNING done without the lock of the gate ({e.strerror}): a timed run may just have started')
        except OSError as e:
            raise SystemExit(f'the gate is unusable ({e.strerror}: {path.parent})') from None
    print('HELD: no timed run of any session starts until _00_memory_gate.py release' if hold.exists() else 'NOT HELD: timed runs start as usual')
    for e in load(path):
        if e.get('excl'):
            print(f'  {"running" if e["state"] == "run" else "waiting"}: {e.get("label")} (pid {e["pid"]})')


if __name__ == '__main__':
    main(sys.argv[1:])
