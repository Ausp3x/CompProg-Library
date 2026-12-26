#!/usr/bin/env python3
"""Work-plan manifest CLI: show, status, next, set, follow-up, add, move, render, check, ready, doctor, waiting and impact.
show, next, status, ready and waiting also read the clone's role and the open pull requests."""
import argparse
import collections
import datetime
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAN = '00-Guidelines/13-Plan'
BEGIN, END = '<!-- plan:begin -->', '<!-- plan:end -->'
TOPICS = ('<!-- topics:begin -->', '<!-- topics:end -->')  # the root 00-index.md's topic index
PREFIX = {'01-Core': 'C', '02-Data Structures': 'DS', '03-Geometry': 'GE', '04-Graphs': 'GR', '05-Mathematics': 'MA',
          '06-Miscellaneous': 'MI', '07-Strings': 'ST', '08-Python': 'PY', 'support': 'SUP', 'research': 'RE'}  # folder: id prefix
ID = re.compile(r'\b(?:' + '|'.join(sorted(PREFIX.values(), key=len, reverse=True)) + r')\d{2,}\b')  # a package id
TRACKS = ('core', 'contest', 'support', 'research')
QUEUE = 8  # entries with work left each track shows in 01-prompts.md; `plan.py status <track>` lists them all
LEGEND = ('`[ ]` planned, `[-]` in progress, `[x]` verified, `[!]` verified with open follow-ups. Each line: **id** (model, size): '
          'label, the command of a step, open follow-ups and the open prerequisites it waits for. `plan.py show <id>` gives the brief.')
TIER_RANK = {'Basic': 0, 'Core': 0, 'Advanced': 1, 'Esoteric': 2}
REPO = 'Ausp3x/CompProg-Library'  # canonical repository; `git config compprog.repo` overrides it
CLAIM_PAGE = 1000  # open pull requests `claims` reads; reaching it is a SKIP
CLAIM = re.compile(r'([A-Za-z]+\d+)-(?:((?i:FU)\d{6})-)?(?!(?i:FU)\d+(?:-|$))(.+)')  # claim branch <id>-<user>, or <id>-FU<yymmdd>-<user> for follow-ups; a user part starting FU<digits>, a malformed follow-up part, is no claim
LIMITS = re.compile(r'(#{2,3}) .*\b(Limits|Handoffs?)\b')  # an evidence document's limits sections (02-structure.md, Names)
DECIDED = re.compile(r'\buser decisions? \d{4}-\d\d-\d\d')  # a limit the user decided (02-structure.md, Names)
HANDED = re.compile(r'\bfollow-up on ([A-Z]+\d+)\b')  # work a rule handed to another package: decided while its follow-up is open
UNCONFIRMED = 'judge-unverified'  # an adopted allocation, alignment or page-size gain until a submission confirms it (05-testing.md)
NO_MINI = re.compile(r'\bno mini\b.*\buser decision \d{4}-\d\d-\d\d', re.I)  # a Core full type left without a mini (03-cpp.md, Headers)
SIZES = ('S', 'M', 'L', 'XL')
PR_PAGE = 30  # open pull requests `waiting` lists: their commits must stay under GitHub's GraphQL node limit
TARGET = re.compile(r'`(\d{2,3}-[^`]+\.(?:hpp|py))`')
OWNED = re.compile(r'\d\d-[^/]+/(?:\d{2,3}-[^/]+|_\d{2,3}_[^/]+\.py)')  # a target or support target: '<folder>/<NN-name>', or an importable helper's _NN_name.py (02-structure.md, Names)
SHAPE = "a target or support target is '<folder>/<NN-name>'; name any other file in the focus"
# The fields of `gh pr list --json` that pull_requests reads, each with the test of its value's shape.
TEXT = lambda v: isinstance(v, str)
PR_FIELDS = {'number': lambda v: type(v) is int, 'title': TEXT, 'headRefName': TEXT, 'isDraft': lambda v: type(v) is bool,
             'author': lambda v: isinstance(v, dict) and TEXT(v.get('login')), 'reviewDecision': TEXT,
             'commits': lambda v: isinstance(v, list) and all(isinstance(c, dict) and TEXT(c.get('messageHeadline')) for c in v)}
# Re-attachment room (SUP33, SUP34; 00-harness-review.md): after a compaction Claude Code re-attaches each invoked skill's
# first 5,000 tokens, its `!` output included (docs, Skills). The scripts a skill's `!` lines run fit their output to what
# its text leaves, one script per line, since scripts of one line would each take the whole room (a script printing several
# parts shares it among them, share()); 03-consistency.py warns (skill_reattach) of several and of a room below MIN_FACTS.
# Every one of them reads these.
REATTACH_TOKENS = 5000
SKILL_CHARS_PER_TOKEN = 2.5  # skill text: 2.5 or more measured from transcript usage (user decision 2026-11-24)
OUTPUT_CHARS_PER_TOKEN = 2.0  # printed facts, any `!` output: gaps.py's median about 2.0 (user decision 2026-11-24)
MIN_FACTS = 2500  # the least room a `!` line's output may get
FLOOR = 1500  # the least room a script fits its output to
CUT = 160  # the room fit() holds for a first or kept line too long to print whole
LEAST = 60  # what it still holds for each when there are too many for that
WHOLE = 2  # what fit()'s `keep` returns for a line of commands the reader runs, which a cut would spoil
SHORT = 8  # the characters a printed line counts at least: a very short line still takes its tokens and its newline
BANG = re.compile(r'^!`.*', re.M)
# Areas of the impact table (01-principles.md, Scope Discipline, Impact): a tracked path belongs to the first that matches.
AREAS = [('folders 01–07', r'0[1-7]-[^/]+/'), ('08-Python', r'08-Python/'), ('96-Local Testing', r'96-Local Testing/'),
         ('09-Contest Testing', r'09-Contest Testing/'), ('97-Online Testing', r'97-Online Testing/'),
         ('98-Team Notebook and the site', r'98-Team Notebook/'), ('99-Workspace', r'99-Workspace/'),
         ('the plan', r'00-Guidelines/13-Plan/'), ('guides and sweep ledgers', r'00-Guidelines/'), ('.claude', r'\.claude/'),
         ('.github', r'\.github/'), ('95-Resources', r'95-Resources/'),
         ('root documents', r'(CLAUDE|README|AGENTS|CONTRIBUTING)\.md$|01-prompts\.md$'), ('every other tracked file', r'')]
FLIGHT = ('.claude/finish', '.claude/pause')  # git-ignored work in flight: /finish ledgers and /pause handoffs


class Plan(dict):
    """The manifest as load() returns it, with the bytes it was read from."""


def load(root=ROOT):
    raw = (root / PLAN / 'packages.json').read_bytes()
    data = json.loads(raw.decode())
    if isinstance(data, dict):  # shape() reports anything else
        data = Plan(data)
        data.raw = raw
    return data


def bytes_at(path):
    return path.read_bytes() if path.exists() else None


def replace(path, data, read=...):
    """Write bytes to path atomically (a temporary file beside it, then a rename), keeping its mode: writing in place would
    show readers half a file and kill a git command that is hashing it, which leaves its index.lock behind. With `read`,
    the bytes the caller read there (None: no file), write nothing and return False when they have changed since. A kill
    before the rename leaves the temporary file, which .gitignore lists."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f'.{path.name}.')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        os.chmod(tmp, path.stat().st_mode & 0o7777 if path.exists() else 0o644)
        if read is not ... and bytes_at(path) != read:
            os.unlink(tmp)
            return False
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return True


PENDING = 'worktree-finish-pending'  # folder in the git directory while worktree.py --finish lands beside uncommitted plan copies
SAVING = '.claude/hooks/.state/plan-save'  # its lock is held by one saving command at a time (git-ignored, beside JOURNAL)
LOCKS = []  # the open lock files, kept until the process ends
LOCK_WAIT, SAVE_WAIT = 5, 30  # seconds to wait for the landing lock (a fast-forward takes about one) and for other saves


def take_lock(path, exclusive, wait=LOCK_WAIT):
    """Hold the lock file path.lock until this process ends or closes it in LOCKS; False when another process still holds
    it in a mode that excludes this one after `wait` seconds. The landing lock lies beside the PENDING folder: exclusive
    for a fast-forward by worktree.py --finish, shared for what reads the shared plan files and then saves or lands them,
    so that no --finish changes them in between."""
    import fcntl
    f, deadline = open(f'{path}.lock', 'a'), time.time() + wait
    while True:
        try:
            fcntl.flock(f, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError:
            if time.time() > deadline:
                f.close()
                return False
            time.sleep(0.05)
            continue
        LOCKS.append(f)
        return True


def guard_save(root):
    """Before a command that saves reads the plan: wait for the other saving commands of this checkout, whose changes a save
    of a plan read before them would undo; then take the landing lock, and stop while a landing by worktree.py --finish
    runs or, stopped, has left other sessions' edits of the main checkout's plan files in the PENDING folder, since the
    plan on disk may lack them. A linked worktree has plan files of its own and no such folder (its .git is a file)."""
    def lock(path, *args):  # True too where no lock can be taken: no fcntl (Windows), a file system without flock
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            return take_lock(path, *args)
        except (ImportError, OSError):
            return True
    if not lock(root / SAVING, True, SAVE_WAIT):
        raise SystemExit(f'The plan is not changed: another plan.py command has been saving it for {SAVE_WAIT} s. Rerun once it has ended.')
    if not (root / '.git').is_dir():
        return
    folder = root / '.git' / PENDING
    free = lock(folder, False)
    if not free or folder.exists():
        raise SystemExit(f'The plan is not changed: {folder} may hold uncommitted edits of the shared plan files for a landing by worktree.py '
                         '--finish. Rerun once that landing has ended; if it has stopped, run the commands printed by '
                         "python3 '00-Guidelines/13-Plan/worktree.py' '<its worktree>' --finish first.")


def writable(root, *names):
    """Refuse, before anything is saved, a file that is write-protected or a symlink: replace() would put a new one in its place."""
    for name in (*names, '01-prompts.md', '00-index.md'):
        if (root / name).is_symlink() or (root / name).exists() and not os.access(root / name, os.W_OK):
            raise SystemExit(f'Nothing is saved: {name} is write-protected or a symlink.')


def save(root, data):
    """Write the plan, unless the file no longer holds what load() read: an edit made meanwhile would be lost."""
    writable(root, f'{PLAN}/packages.json')
    renderable(root, data)
    path = root / PLAN / 'packages.json'
    read, raw = getattr(data, 'raw', None) or bytes_at(path), (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()
    if not replace(path, raw, read):
        raise SystemExit('The plan is not changed: another session edited packages.json while this command ran. Rerun it.')
    if isinstance(data, Plan):
        data.raw = raw
    try:
        before = json.loads(read or b'{}')
    except ValueError:
        before = {}
    journal(root, before, data, os.environ.get('CLAUDE_CODE_SESSION_ID', ''))


JOURNAL = '.claude/hooks/.state/plan-journal.jsonl'  # git-ignored, outside .claude/finish (whose files /reap reads); read by land.py
PRUNE = 1 << 20  # bytes past which an append drops the lines of ended processes


def proc_start(pid):
    """The start time /proc gives for pid (field 22 of its stat), or None when it has ended."""
    try:
        stat = Path(f'/proc/{pid}/stat').read_text()
    except OSError:
        return None
    return stat[stat.rindex(')') + 2:].split()[19]


def claude_process(folder=None):
    """[pid, start time] of the Claude Code process this one runs under: the nearest ancestor (this process included)
    with a session record in folder (~/.claude/sessions); None outside Claude Code. It stays the same across /clear,
    which gives the session a new id."""
    folder, pid = Path(folder or Path.home() / '.claude/sessions'), os.getpid()
    while pid > 1:
        try:
            stat = Path(f'/proc/{pid}/stat').read_text()
        except OSError:
            return None
        fields = stat[stat.rindex(')') + 2:].split()
        if (folder / f'{pid}.json').is_file():
            return [pid, fields[19]]
        pid = int(fields[1])
    return None


def digest(entry):
    """A hash of a package entry, the same for every key order; None for no entry."""
    import hashlib
    return entry and hashlib.sha1(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def journal(root, before, after, session, skip=(), unsure=False, landed=False):
    """Append to the journal which package entries a session changed (plan.py's own saves, Edit or Write calls through
    .claude/hooks/guard.py and Bash commands through .claude/hooks/shell.py), so that land.py holds an ended package's
    changes while the Claude Code process that edited them runs (user decision 2026-12-19). A line holds the session id,
    the process ([pid, start time]), the ids and the time; ids in skip are left out, and `unsure` marks a line that may
    name another session's change (a Bash command's), which counts against other sessions only; `landed` marks what a
    worktree.py --finish wrote here, no session's own change, with each entry's digest() after it, so that no Bash command
    running meanwhile is charged with an entry it left so. Past PRUNE bytes the
    lines of processes that have ended, and of lines without one older than a week, are dropped, under the same lock
    as appends. Without a session id or process (but for a `landed` line), or when the journal is unwritable, nothing is recorded."""
    B, A = ({p.get('id'): p for p in d.get('packages', []) if isinstance(p, dict)} for d in (before, after))
    ids = sorted(i for i in B.keys() | A.keys() if isinstance(i, str) and B.get(i) != A.get(i) and i not in skip)
    proc = claude_process()
    if not ids or not (session or proc or landed):
        return
    try:
        import fcntl
        (root / JOURNAL).parent.mkdir(parents=True, exist_ok=True)
        with (root / JOURNAL).open('a+') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(json.dumps({'session': session, 'proc': proc, 'ids': ids, 't': time.time(), **({'unsure': True} if unsure else {}),
                                **({'landed': {i: digest(A.get(i)) for i in ids}} if landed else {})})
                    + '\n')
            if f.tell() > PRUNE:
                f.seek(0)
                keep = [l for l in f.read().splitlines() if journal_alive(l)]
                f.seek(0)
                f.truncate()
                f.write(''.join(l + '\n' for l in keep))
    except (OSError, ImportError):
        pass


def journaled_since(root, since, session, now={}):
    """The ids that other Claude Code processes (or, for a line without one, other sessions) journaled at or after the
    time since, and those a landing changed then whose digest() in `now` is still the landing's: shell.py leaves them out of what a Bash command changed meanwhile."""
    proc, out = claude_process(), set()
    try:
        import fcntl
        with (root / JOURNAL).open() as f:
            fcntl.flock(f, fcntl.LOCK_SH)  # never mid-prune
            lines = f.read().splitlines()
    except (OSError, ImportError):
        return out
    for l in lines:
        try:
            d = json.loads(l)
            other = d['proc'] != proc if d.get('proc') and proc else d.get('session') != session
            if d.get('t', 0) >= since:
                left = d.get('landed')
                out |= {i for i in d['ids'] if now.get(i) == left[i]} if left else set(d['ids']) if other else set()
        except (ValueError, KeyError, TypeError):
            continue
    return out


def journal_alive(line):
    """True when a journal line's process still runs, or, without one, when it is under a week old."""
    try:
        d = json.loads(line)
        return proc_start(d['proc'][0]) == str(d['proc'][1]) if d.get('proc') else time.time() - d.get('t', 0) < 7 * 86400
    except (ValueError, KeyError, TypeError, IndexError):
        return False


def cells(line):
    return [x.strip() for x in re.split(r'(?<!\\)\|', line.strip())[1:-1]]


def inventories(root=ROOT, topics=False):
    """Map each numbered inventory target to (row cells after the name, tier): the row's Tier cell, `Core` in 01-Core,
    whose second cell is the aggregate's `Basic` (02-structure.md, Inventory Contract); with `topics`, to its topic, the
    `## ` section holding it, in file order."""
    rows = {}
    for folder in sorted(p for p in root.iterdir() if re.match(r'0[1-8]-', p.name) and (p / '00-index.md').is_file()):
        topic = None
        for line in (folder / '00-index.md').read_text(encoding='utf-8').splitlines():
            topic = line[3:] if line.startswith('## ') else topic
            c = cells(line) if line.startswith('|') else []
            if c and TARGET.fullmatch(c[0]) and len(c) == 4:
                rows.setdefault(folder.name + '/' + TARGET.fullmatch(c[0])[1],
                                topic if topics else (c[1:], 'Core' if folder.name == '01-Core' else c[1]))
    return rows


def dependencies(root):
    spec = importlib.util.spec_from_file_location('library_dependencies', root / '98-Team Notebook/05-dependencies.py')
    deps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(deps)
    return deps


def include_edges(root, data, found=None):
    """(package, prerequisite package, header, include) for every include between headers that different packages own;
    `found` is a `05-dependencies.py` scan to reuse."""
    owner = {t: p['id'] for p in data['packages'] for t in p['targets']}
    return [(owner[h], owner[d], h, d) for h, ds in dependencies(root).headers(root, found).items() if h in owner
            for d in ds if owner.get(d, owner[h]) != owner[h]]


def track(p):
    """The track of an entry, from its folder: core (01-Core), support, research, else contest."""
    return {'01-Core': 'core', 'support': 'support', 'research': 'research'}.get(p['folder'], 'contest')


def command(p):
    """What runs an entry: a step's `command`, else `/package <id>`."""
    return p.get('command') or f'/package {p["id"]}'


def hand(p):
    """Whether an entry is a step the user runs by hand (a command that is no slash command, such as a judge submission;
    Claude never submits, 01-principles.md, Scope Discipline): it takes no Next slot and no launch preset, and `waiting`
    lists it once its prerequisites are verified."""
    return not p.get('command', '/').startswith('/')


def link(path):
    return f'[evidence](<{path}>)' if ' ' in path else f'[evidence]({path})'


def followups(p):
    """A package's open follow-ups (`followups` in packages.json, absent when none): work filed on it that leaves its status as it is."""
    return p.get('followups', [])


def marker(p):
    """The checklist box of a package: planned, in progress, verified, or verified with open follow-ups."""
    return {'planned': '[ ]', 'in-progress': '[-]'}.get(p['status'], '[!]' if followups(p) else '[x]')


def pending(p):
    """Whether a package has work left: open, or verified with open follow-ups."""
    return p['status'] != 'verified' or bool(followups(p))


def waits(p, status):
    """The prerequisites of p that keep it from starting: those not verified."""
    return [d for d in p['prerequisites'] if status.get(d) != 'verified']


def entry_line(p, status):
    """One queue line of an entry (LEGEND)."""
    fu, left = followups(p), waits(p, status)
    return (f'- {marker(p)} **{p["id"]}** ({p["model"]}, {p["size"]}): {p["label"]}' + (f': `{p["command"]}`' if p.get('command') else '')
            + (f'; {len(fu)} follow-up(s)' if fu else '') + (f'; waits for {", ".join(left)}' if left else '') + '.')


def ready(data, skip=()):
    """The first entry with work left (open, or verified with open follow-ups) whose prerequisites are verified, in plan
    order, leaving out `skip` (ids `gate` blocks; user decision 2026-12-14: follow-ups run where their package sits)."""
    status = {p['id']: p['status'] for p in data['packages']}
    fit = [p for p in data['packages'] if pending(p) and p['id'] not in skip and not waits(p, status) and not hand(p)]
    return fit[0] if fit else None


def render_text(root, data):
    """The plan block of 01-prompts.md: the one next command, then a short queue per track."""
    pl, status = data['packages'], {p['id']: p['status'] for p in data['packages']}
    p = ready(data)
    out = [BEGIN, '', f'**Next:** `{command(p)}` in `{launch(root, data["models"][p["model"]])[0]}`: {p["label"]}.' if p
           else '**Next:** nothing ready.', '', LEGEND]
    for t in TRACKS:
        mine = [p for p in pl if track(p) == t]
        left = [p for p in mine if pending(p)]
        out += ['', f'### {t.title()}', '', f'{sum(p["status"] == "verified" for p in mine)} of {len(mine)} verified, '
                f'{len(left)} with work left' + (f'; the first {QUEUE} in order (`plan.py status {t}` lists all):' if len(left) > QUEUE else ':'), '']
        out += [entry_line(p, status) for p in left[:QUEUE]] or ['- none']
    return '\n'.join(out + ['', END])


def between(name, text, marks, block):
    """The text of file `name` with `block` in place of what its two markers enclose, or None when it has neither marker;
    refused unless it has each once, in order."""
    if not any(m in text for m in marks):
        return None
    if [text.count(m) for m in marks] != [1, 1] or text.index(marks[0]) > text.index(marks[1]):
        raise SystemExit(f'{name}: {marks[0]} and {marks[1]} must each stand once, in this order; fix them, then run plan.py render')
    return text[:text.index(marks[0])] + block + text[text.index(marks[1]) + len(marks[1]):]


def rendered_file(root, data):
    text, block = (root / '01-prompts.md').read_text(encoding='utf-8') if (root / '01-prompts.md').exists() else '', render_text(root, data)
    done = between('01-prompts.md', text, (BEGIN, END), block)
    return block + '\n' + ('\n' + text if text.strip() else '') if done is None else done


def topic_index(root):
    """The root 00-index.md with its topic block rendered: every inventory topic, the folders holding its rows linked to
    its section, with their row counts (02-structure.md, Topics)."""
    found = {}
    for t, topic in inventories(root, topics=True).items():
        if topic:  # a row above the first topic is the validator's error (inventory_shape), never a crash here
            found.setdefault(topic, collections.Counter())[t.split('/')[0]] += 1
    anchor = lambda t: re.sub(r'[^\w\- ]', '', t.lower()).replace(' ', '-')
    block = [TOPICS[0], '', '| Topic | Rows |', '|---|---|'] + [
        f'| {t} | ' + ', '.join(f'[{f.replace("-", " ", 1)}](<{f}/00-index.md#{anchor(t)}>) {n}' for f, n in sorted(c.items())) + ' |'
        for t, c in sorted(found.items())] + ['', TOPICS[1]]
    text = (root / '00-index.md').read_text(encoding='utf-8') if (root / '00-index.md').exists() else ''
    done = between('00-index.md', text, TOPICS, '\n'.join(block))
    return text.rstrip('\n') + '\n\n## Topics\n\n' + '\n'.join(block) + '\n' if done is None else done


def render(root, data):
    """Write the plan block of 01-prompts.md and the topic block of the root 00-index.md, both or neither. A file
    edited meanwhile is rendered again from its new text; when that edit broke its markers, the command stops there with the
    other file already rendered."""
    writable(root)
    renderable(root, data)
    left = {'01-prompts.md': lambda: rendered_file(root, data), '00-index.md': lambda: topic_index(root)}
    while left:
        made = {name: (bytes_at(root / name), text()) for name, text in left.items()}
        left = {name: text for name, text in left.items() if not replace(root / name, made[name][1].encode(), made[name][0])}


def renderable(root, data):
    """Refuse, before anything is saved, what render would refuse: an entry of an unknown model, broken markers (between)."""
    if 'models' in data and (bad := [p['id'] for p in data['packages'] if p['model'] not in data['models']]):
        raise SystemExit(f'Bad model: {", ".join(bad)} (packages.json models: {", ".join(data["models"])})')
    for name, marks in (('01-prompts.md', (BEGIN, END)), ('00-index.md', TOPICS)):
        between(name, (root / name).read_text(encoding='utf-8') if (root / name).exists() else '', marks, '')


def gh(root, *args):
    """(stdout, '') of a gh command, bytes that are no UTF-8 replaced, or (None, reason) when gh is missing, fails or times out."""
    if not shutil.which('gh'):
        return None, 'gh not installed'
    try:
        r = subprocess.run(['gh', *args], cwd=root, capture_output=True, text=True, errors='replace', timeout=10)
    except subprocess.TimeoutExpired:
        return None, f'gh {args[0]} timed out'
    except OSError as e:
        return None, f'gh {args[0]} failed: {e.strerror}'
    return (r.stdout, '') if r.returncode == 0 else (None, (r.stderr.strip().splitlines() or [f'gh {args[0]} failed'])[0])


def config(root, key):
    return subprocess.run(['git', 'config', '--get', key], cwd=root, capture_output=True, text=True).stdout.strip()


def role(root):
    """This clone's role, `git config compprog.role`: contributor (the default) or maintainer."""
    r = config(root, 'compprog.role')
    if r not in ('', 'contributor', 'maintainer'):
        raise SystemExit(f'git config compprog.role is {r!r}; set contributor or maintainer')
    return r or 'contributor'


def login(root, ask=True, why=False):
    """The GitHub login through gh (only if `ask`), else `git config user.name`, as a branch-name slug; with `why`, also
    the reason the gh lookup that was asked for gave no login ('' when it gave one or was not asked)."""
    out, err = gh(root, 'api', 'user', '--jq', '.login') if ask else ('', '')
    if ask and not err and not (out or '').strip():
        err = 'gh api user printed no login'
    me = slug((out or '').strip() or config(root, 'user.name')) or 'user'
    return (me, err) if why else me


def slug(s):
    """s as a branch-name part: runs outside [A-Za-z0-9-] become `-`, outer ones dropped."""
    return re.sub(r'[^A-Za-z0-9-]+', '-', s).strip('-')


def claim_of(branch, ids):
    """(package id, follow-up part or None) of a claim branch naming a package in `ids`, else None."""
    m = CLAIM.fullmatch(branch or '')
    return (m[1].upper(), m[2] and m[2].upper()) if m and m[1].upper() in ids else None


def pull_requests(root, limit, fields):
    """(the newest `limit` open pull requests of the canonical repository (`REPO`) with the comma-separated `fields`, by
    number, '') or (None, SKIP reason) when gh could not list them or printed something other than a list of them."""
    out, why = gh(root, 'pr', 'list', '--repo', config(root, 'compprog.repo') or REPO, '--state', 'open', '--limit', str(limit), '--json', fields)
    if out is None:
        return None, why
    try:
        prs = json.loads(out)
    except (ValueError, RecursionError):  # RecursionError: nesting deeper than json.loads recurses
        return None, 'gh pr list printed no JSON'
    if not (isinstance(prs, list) and all(isinstance(pr, dict) and all(f in pr and PR_FIELDS[f](pr[f]) for f in fields.split(',')) for pr in prs)):
        return None, 'gh pr list printed JSON of another shape'
    return sorted(prs, key=lambda pr: pr['number']), ''


def claims(root, data):
    """({package id: (author, branch, number, draft)}, SKIP reason): the open pull requests whose head branch is a claim
    branch of a package (CLAIM); the reason is empty unless pull_requests gave one or its page was full."""
    prs, why = pull_requests(root, CLAIM_PAGE, 'number,headRefName,isDraft,author')
    if prs is None:
        return {}, why
    if len(prs) >= CLAIM_PAGE:  # gh lists the newest first, so the oldest claims, which win, would be cut
        return {}, f'gh pr list reached its limit of {CLAIM_PAGE} open pull requests'
    ids, res = {p['id'] for p in data['packages']}, {}
    for pr in prs:
        if c := claim_of(pr['headRefName'], ids):
            res.setdefault(c[0], (pr['author']['login'], pr['headRefName'], pr['number'], pr['isDraft']))
    return res, ''


def gate(root, data):
    """(role, login or '', claims, claims line, {package id: why this clone may not start it}): a package claimed by
    someone else's open pull request, and for a contributor a package on Fable, which is maintainer-only.
    After a failed claim lookup the login skips gh, so the lookups take at most two gh timeouts; when gh gives no login
    while claims are open, the line names the user.name (or default) fallback, since the user's own claim may then read as blocked."""
    r, (cl, why) = role(root), claims(root, data)
    me, lost = login(root, not why, why=True) if cl or r == 'contributor' else ('', '')
    block = {pid: f'claimed by @{a} in {"draft " if d else ""}pull request #{n} ({b})'
             for pid, (a, b, n, d) in cl.items() if a.lower() != me.lower()}
    if r == 'contributor':
        block.update({p['id']: 'maintainer-only (Fable)' for p in data['packages'] if p['model'] == 'fable' and p['id'] not in block})
    line = (f'Role: {r}; claims: ' + (f'SKIP ({why})' if why else f'{len(cl)} open' if cl else 'none open')
            + (f'; login {me} ' + ('from git user.name' if slug(config(root, 'user.name')) else 'by default, git user.name giving no slug')
               + f' ({lost})' if cl and lost else ''))
    return r, me, cl, line, block


def current(root):
    return subprocess.run(['git', 'branch', '--show-current'], cwd=root, capture_output=True, text=True).stdout.strip()


def claim_branch(p, fu, branch, cl, me):
    """A contributor's claim branch for package p: their own open claim's branch, else the current `branch` when it is a
    claim branch of p, else `<id>-<login>`, or `<id>-<fu>-<login>` for a follow-up run (`fu`, FU<yymmdd>)."""
    if p['id'] in cl and cl[p['id']][0].lower() == me.lower():
        return cl[p['id']][1]
    return branch if claim_of(branch, {p['id']}) else '-'.join(filter(None, [p['id'], fu, me]))


def late(packages):
    """A line for each open entry placed before one of its open prerequisites."""
    order, status = {p['id']: i for i, p in enumerate(packages)}, {p['id']: p['status'] for p in packages}
    return [f'Prerequisite after its package: {p["id"]} -> {d} (plan.py move)' for p in packages for d in p['prerequisites']
            if d in order and order[d] >= order[p['id']] and 'verified' not in (status[d], p['status'])]


def evidence_path(root, e):
    """Whether e is the repo-relative path of an existing file or folder in the checkout, not the checkout itself."""
    return bool(Path(e).parts) and not Path(e).is_absolute() and '..' not in Path(e).parts and (root / e).exists()


def shape(data):
    """Errors in the manifest's own shape: top-level and entry fields, ids and target paths. With one of them no other
    reader of the manifest is safe, so check, doctor and 03-consistency.py stop there."""
    kinds = {'statuses': list, 'models': dict, 'retired': list, 'packages': list}
    if (not isinstance(data, dict) or set(data) != set(kinds) or not all(isinstance(data[k], t) for k, t in kinds.items())
            or not all(map(TEXT, [*data['statuses'], *data['models'].values()])) or not all(isinstance(p, dict) for p in data['packages'])):
        return ['Bad manifest: an object of exactly statuses (texts), models (name: model id), retired (ids) and packages (objects)']
    errors, pl = [], data['packages']
    require = lambda cond, msg: cond or errors.append(msg)
    ids = [p['id'] for p in pl if TEXT(p.get('id'))]  # an entry without a string id gets a Bad fields line
    require(len(set(ids)) == len(ids), 'Duplicate package ids')
    retired = data['retired']
    require(all(TEXT(r) and ID.fullmatch(r) for r in retired) and len(set(retired)) == len(retired)
            and not set(retired) & set(ids), 'Bad retired: distinct ids of deleted entries, none in use')
    lists = {'targets', 'support_targets', 'tiers', 'prerequisites', 'evidence'}
    keys = lists | {'id', 'label', 'folder', 'size', 'model', 'status', 'focus', 'note'}

    def typed(k, v):
        if k in ('targets', 'support_targets'):  # an element that is no path gets its own Bad target line
            return isinstance(v, list)
        if k in lists:
            return isinstance(v, list) and all(map(TEXT, v)) and len(set(v)) == len(v)
        return TEXT(v) and (k not in ('label', 'command') or bool(v.strip()) and '\n' not in v)
    for p in pl:
        if wrong := sorted(k for k, v in p.items() if k in keys | {'command'} and not typed(k, v)):
            errors.append(f'Bad fields: {p.get("id")}: {", ".join(wrong)} (texts, label and command one non-empty line; {", ".join(sorted(lists))} lists of distinct texts)')
            continue
        require(keys <= set(p) <= keys | {'followups', 'command'}, f'Bad fields: {p.get("id")} (need {sorted(keys)}; optional followups, command)')
        require(p.get('folder') in PREFIX and re.fullmatch(PREFIX.get(p.get('folder'), '') + r'\d{2,}', p.get('id', '')),
                f'Bad id or folder: {p.get("id")} {p.get("folder")} (the folder\'s prefix and a number; plan.py add)')
        require(not p.get('command') or not p.get('targets'), f'A step owns no targets: {p.get("id")}')
        fu = p.get('followups', ['absent when none'])
        require(isinstance(fu, list) and fu and all(TEXT(x) and x.strip() and '\n' not in x for x in fu) and len(set(fu)) == len(fu),
                f'Bad followups: {p.get("id")} (a non-empty list of distinct one-line texts, absent when none)')
        for t in [t for k in ('targets', 'support_targets') for t in p.get(k, [])]:
            require(TEXT(t) and OWNED.fullmatch(t), f'Bad target: {p.get("id")} -> {t} ({SHAPE})')
    return errors


def check(root=ROOT):
    data = load(root)
    if errors := shape(data):
        return errors
    require = lambda cond, msg: cond or errors.append(msg)
    pl, pmap = data['packages'], {p['id']: p for p in data['packages']}
    for p in pl:
        for d in p['prerequisites']:
            require(d in pmap and d != p['id'], f'Unknown/self prerequisite: {p["id"]} -> {d}')
    state = {}

    def cycle(x, path):
        state[x] = 1
        for d in pmap[x]['prerequisites']:
            if state.get(d) == 1:
                require(False, 'Prerequisite cycle: ' + ' -> '.join(path[path.index(d):] + [d]))
            elif d in pmap and d not in state:
                cycle(d, path + [d])
        state[x] = 2
    for x in pmap:
        if x not in state:
            cycle(x, [x])
    errors += late(pl)
    for p in pl:
        require(p['status'] in data['statuses'], f'Bad status: {p["id"]} {p["status"]}')
        require(p['size'] in SIZES, f'Bad size: {p["id"]} {p["size"]}')
        for t in p['targets']:
            require(t.split('/')[0] == p['folder'], f'Target outside its package\'s folder: {p["id"]} -> {t}')
        require(p['model'] in data['models'], f'Bad model: {p["id"]} {p["model"]}')
        for e in p['evidence']:
            require(evidence_path(root, e), f'Missing evidence: {p["id"]} -> {e}')
        if p['status'] == 'verified' and not followups(p):
            left = open_limits(root, p, open_ids(pl))
            first = re.match(r'(.*?:\d+): (\[[^]]*\])?', left[0]) if left else None
            require(not left, f'Undecided limits in verified {p["id"]}: {len(left)}, the first at {" ".join(filter(None, first.groups())) if first else ""}; '
                              f'file a follow-up (plan.py follow-up {p["id"]} ...) or decide them (02-structure.md, Names)')
    found = dependencies(root).scan(root)
    for x, d, h, inc in include_edges(root, data, found):
        require(d in pmap[x]['prerequisites'], f'Undeclared include edge: {h} -> {inc}; add {d} to the prerequisites of {x} (plan.py doctor --fix)')
    for h, incs in found.items():
        for inc, cond in incs:
            require(not cond, f'Conditional include (the dependency graph treats every include as active): {h} -> {inc}')
    inv = inventories(root)
    owned = collections.Counter(t for p in pl for t in p['targets'])
    for t in inv:
        require(owned[t] == 1, f'Inventory target owned {owned[t]} times: {t}')
    for t in owned:
        require(t in inv, f'Package target not in any inventory: {t}')
    for t, n in collections.Counter(t for p in pl for t in p['support_targets']).items():
        require(n == 1, f'Support target held {n} times: {t}')
        require((root / t).is_file(), f'Missing support target: {t}')
    for p in pl:
        require(set(p['tiers']) == {inv[t][1] for t in p['targets'] if t in inv}, f'Tier mismatch: {p["id"]}')
        for row in unverified_rows(root, p, inv) if p['status'] == 'verified' else []:
            require(False, f'Verified {p["id"]} with an unfinished row: {row} (01-principles.md, Evidence)')
    known = all(p['model'] in data['models'] for p in pl)  # with a Bad model (above) the plan block cannot be rendered
    for name, block, text in [('01-prompts.md', 'plan', lambda: rendered_file(root, data))] * known + [('00-index.md', 'topic', lambda: topic_index(root))]:
        try:
            require((root / name).exists() and text() == (root / name).read_text(encoding='utf-8'), f'{name} {block} block out of sync; run plan.py render')
        except SystemExit as e:  # its markers (between)
            errors.append(str(e))
    return errors


ROW_REF = re.compile(r'\brows?\s+(\d+(?:\s*(?:,|and|/|–|-)\s*\d+)*)')
PREFIX_REF = re.compile(r'\b(\d{2,3})-[a-z]')  # `021-lichao`, `003-number_theory` stems


def row_refs(line):
    """The row numbers a ledger line names: `row 12`, `rows 3, 5 and 7` or a `021-lichao` stem."""
    return {int(n) for g in ROW_REF.findall(line) for n in re.findall(r'\d+', g)} | {int(n) for n in PREFIX_REF.findall(line)}


def stem(name):
    return re.sub(r'^(\d{2,3}-|_\d{2,3}_)|\.(hpp|py)$', '', name)


def row_stem(name):
    """Prefix 00 is shared with folder-level files, so a 00 row's files must also match its stem."""
    return stem(name) if name.startswith(('00-', '_00_')) else ''


def tests_for(root, target):
    folder, name = target.split('/')
    prefix, base = re.search(r'\d+', name)[0], root / '96-Local Testing' / folder
    return sorted(str(p.relative_to(root)) for p in base.iterdir() if p.is_file()
                  and re.match(r'_?(\d+)[-_]', p.name) and re.match(r'_?(\d+)', p.name)[1] == prefix
                  and re.sub(r'^_?\d+[-_]', '', p.name).startswith(row_stem(name))) if base.is_dir() else []


def legacy_rows(root, target):
    """Cells of the 97-Legacy index rows that inform target's row: naming its whole stem, or its number (`Informs row 12`)."""
    folder, name = target.split('/')
    index = root / folder / '97-Legacy/00-index.md'
    base, n = stem(name).lower(), int(re.search(r'\d+', name)[0])
    named = re.compile(rf"(?<![a-z0-9_])(?:{'|'.join(re.escape(base.replace('_', x)) for x in ('_', '', ' '))})(?![a-z0-9_])")
    informs = lambda l: n in {int(x) for m in re.findall(r'\brows? (\d+(?:(?:,? and |, )\d+)*)', l) for x in re.findall(r'\d+', m)}
    return [cells(l) for l in index.read_text().splitlines()
            if l.startswith('| [') and (named.search(l.lower()) or informs(l))] if index.exists() else []


def legacy_for(root, target):
    folder = target.split('/')[0]
    return [' — '.join([re.sub(r'\[[^]]*\]\(<?([^)>]+)>?\)', rf'`{folder}/97-Legacy/\1`', r[0]), *r[1:]]) for r in legacy_rows(root, target)]


def docs_for(root, target):
    folder, name = target.split('/')
    prefix = re.search(r'\d+', name)[0]
    base = root / folder / 'Docs'
    return sorted(str(p.relative_to(root)) for p in base.glob(f'{prefix}-{row_stem(name)}*.md')) if base.is_dir() else []


def row_status(parts):
    """The status word of an inventory row's cells (`verified; [evidence](...)` -> `verified`)."""
    return parts[-1].split(';')[0].split(' ')[0].strip('*').lower()


def open_ids(packages):
    """The ids of the packages with open follow-ups: the ones a limit may hand work to (`follow-up on <id>`)."""
    return {p['id'] for p in packages if followups(p)}


def stale(text, handed):
    """The packages a limit item hands work to (HANDED) that are not in `handed`, the ids with open follow-ups."""
    return sorted(set(HANDED.findall(text)) - handed)


def undecided(doc, handed):
    """(line number, text) of each item under a limits heading (LIMITS) of an evidence document that names neither a
    `user decision <date>` nor only hand-offs (`follow-up on <id>`) to packages in `handed`, the ids with open follow-ups
    (02-structure.md, Names; user decision 2026-11-27): a list item with its indented continuation lines, a table body
    row or a paragraph; `none` items are skipped."""
    return [(i, t) for i, t in limit_items(doc) if not DECIDED.search(t) and (not HANDED.search(t) or stale(t, handed))]


def limit_items(doc):
    """(line number, text) of each item under a limits heading (LIMITS) of an evidence document, `none` items skipped."""
    out, level, item = [], 0, None
    lines = doc.read_text(errors='replace').splitlines() if doc.is_file() else []
    for i, line in enumerate(lines, 1):
        heading, text = re.match(r'(#+) ', line), line.strip()
        if heading and level and len(heading[1]) <= level:
            level = 0
        if heading and not level and LIMITS.match(line):
            level, item = len(heading[1]), None
        elif not level or heading or not text:
            item = None
        elif re.fullmatch(r'\|[\s|:-]+\|?', text):
            out = out[:-1] if item and item[1].startswith('|') else out  # the row above a rule is the table's header
            item = None
        elif item and not item[1].startswith('|') and (line[:1] in ' \t' or not re.match(r'([-*+]|\d+[.)]) |\|', text)):  # continued, nested items too
            item[1] += ' ' + text
        else:
            item = [i, text]
            out.append(item)
    return [(i, t) for i, t in out if not re.fullmatch(r'(([-*+]|\d+[.)]) )?none\.?', t, re.I)]


def package_docs(root, p):
    """The evidence documents of package p: its targets' and support targets' documents and its evidence paths."""
    return sorted({d for t in p['targets'] + p['support_targets'] for d in docs_for(root, t)}
                  | set(p['evidence']))


def limit_line(d, i, t, handed):
    """`path:line: text` of a limit item, a hand-off without an open follow-up marked `[no open follow-up on <id>]`."""
    return f'{d}:{i}: ' + ''.join(f'[no open follow-up on {q}] ' for q in stale(t, handed)) + t[:140]


def open_limits(root, p, handed):
    """limit_line() of each undecided limit (undecided()) in the evidence documents of package p."""
    return [limit_line(d, i, t, handed) for d in package_docs(root, p) for i, t in undecided(root / d, handed)]


def citing(root, pid, packages):
    """limit_line() of each limit item in any package's evidence documents that hands work to pid (`follow-up on pid`),
    with whether it also names a `user decision <date>`, which keeps it decided once pid's follow-ups close."""
    docs = sorted({d for p in packages for d in package_docs(root, p)})
    return [(f'{d}:{i}: {t[:140]}', bool(DECIDED.search(t))) for d in docs for i, t in limit_items(root / d) if pid in HANDED.findall(t)]


CANDIDATES, VERDICTS = '### Optimization Candidates', ('adopted', 'rejected', 'other owner', 'none found', 'follow-up')
NO_SWEEP = ('01-Core/01-template.hpp', '01-Core/02-debug.hpp')  # boilerplate, not algorithms (01-principles.md, Profiles)


def core_full(target):
    """Whether target is a Core full header: a 01-Core header other than a mini, the template, debug and Debug Lite
    (`*_lite.hpp`; 01-principles.md, Profiles)."""
    return bool(re.fullmatch(r'01-Core/\d{2,3}-[^/]+\.hpp', target)) and not re.search(r'(mini|_lite)\.hpp$', target) and target not in NO_SWEEP


MACHINE = re.compile(r'Machine code \(\d{4}-\d\d-\d\d, (header|lite) blob `([0-9a-f]{12})`, base blob `([0-9a-f]{12})`\): (identical|printing only) against ')


def spelling(text):
    """A C++ text's words with `class` read as `typename`: equal for two texts that differ only in that and in white space, a
    change that needs no coverage run once the machine code is proved the same (05-testing.md, Coverage; user decision 2026-12-24)."""
    return re.findall(r'\w+|\S', re.sub(r'\bclass\b', 'typename', text))


def alike(text, blobs, verdicts=('identical', 'printing only'), kind='header'):
    """blobs and each blob of the header (kind `lite`: of its Lite form) an evidence text's `Machine code` line of one of the verdicts (06-compare.py same) proves
    alike to one of them, transitively: the blobs a record of the blobs given stands for (05-testing.md, Coverage)."""
    found, pairs = set(blobs), [(x, y) for k, x, y, v in MACHINE.findall(text) if k == kind and v in verdicts]
    while more := {x for x, y in pairs if y in found} - found:
        found |= more
    return found


def unverified_rows(root, p, inv=None):
    """`target: why` for each target row of package p that keeps it from `verified` (01-principles.md, Evidence): a row
    not verified, unless it is partial and p, already verified, has an open follow-up naming each operation its `missing:`
    item lists: one that joined the row after p was verified."""
    inv, fu, out = inv or inventories(root), '\n'.join(followups(p) if p['status'] == 'verified' else []), []
    for t in p['targets']:
        if t not in inv:
            out.append(f'{t}: no inventory row')
            continue
        status, items = row_status(inv[t][0]), [x.strip() for x in inv[t][0][-1].split(';')]
        missing = [m.strip() for x in items if x.startswith('missing:') for m in x[8:].split(',') if m.strip()]
        loose = [m for m in missing if not re.search(rf'(?<![\w:]){re.escape(m)}(?!\w)', fu)]
        if status == 'verified' or status == 'partial' and missing and not loose:
            continue
        out.append(f'{t}: row {status}' + (f', missing {", ".join(loose)}: no open follow-up of a verified {p["id"]} names it' if loose
                                            else ' without a `missing:` item' if status == 'partial' else ''))
    return out


def sweeps(root=ROOT):
    """(pending, faults, named) for the verified Core full headers (05-testing.md, Benchmarks): those whose evidence
    lacks the candidates table, the faults of the tables that exist (shape, verdict words, undecided wording), and per
    header with a table the names its Operation column holds, a pipe a cell writes `\\|` read as `|` (`operator|`; user
    decision 2026-12-24)."""
    pending, faults, named = [], [], {}
    for target, (parts, _) in sorted(inventories(root).items()):
        if not core_full(target) or row_status(parts) != 'verified':
            continue
        text = '\n'.join((root / d).read_text(encoding='utf-8') for d in docs_for(root, target))
        if CANDIDATES not in text:
            pending.append(target)
            continue
        rows = []
        for line in text.split(CANDIDATES, 1)[1].splitlines()[1:]:
            if line.startswith('#'):
                break
            if line.startswith('|'):
                rows.append(cells(line))
        where = f'Optimization Candidates (05-testing.md, Benchmarks): {target}: '
        if len(rows) < 3 or rows[0] != ['Operation', 'Candidate', 'Verdict', 'Evidence']:
            faults.append(where + 'no table `Operation | Candidate | Verdict | Evidence` with a row')
            continue
        named[target] = set()
        for r in rows[2:]:
            if len(r) != 4 or not r[2].lower().startswith(VERDICTS) or not r[3]:
                faults.append(where + 'row without a verdict (' + ', '.join(VERDICTS) + ') or its evidence: ' + ' | '.join(r)[:80])
            elif re.search(r'not tried|unmeasured|deferred|not measured|to be measured', ' '.join(r), re.I):
                faults.append(where + 'undecided wording: ' + ' | '.join(r)[:80])
            elif r[2].lower().startswith(VERDICTS[:2]) and not re.search(r'GCC \d+|argument:', r[3]):
                faults.append(where + 'verdict without its compiler (`GCC <n>`) or `argument:`: ' + ' | '.join(r)[:80])
            named[target] |= {x.strip() for x in re.sub(r'`', '', r[0]).replace('\\|', '|').split(',')}
    return pending, faults, named



def launch(root, model):
    """(launch command, session check) for a package model id: the `*-session` agent preset in `.claude/agents` with
    that model and its effort (one per preset, whatever the package size; CLAUDE.md, Models and Delegation), compared
    with the running session's preset and effort when Claude Code exports them."""
    preset = None
    for f in sorted((root / '.claude/agents').glob('*-session.md')):
        meta = dict(re.findall(r'^(\w+):[ \t]*(.+)$', f.read_text().split('---')[1], re.M))
        if meta.get('model') == model:
            preset = (meta.get('name', f.stem), meta.get('effort', '?'))
    if not preset:
        return f'no session preset uses {model}', ''
    agent, effort = os.environ.get('CLAUDE_CODE_AGENT'), os.environ.get('CLAUDE_EFFORT')
    differs = (agent and agent != preset[0]) or (effort and effort != preset[1])
    check = '' if not (agent or effort) else (f'this session: {agent or "no preset"}, effort {effort or "?"}'
                                              + (' — MISMATCH' if differs else ''))
    return f'claude --agent {preset[0]} --effort {preset[1]}', check



def hook_warning(root):
    """The brief's last line while git does not run the commit hook here (CLAUDE.md, Start Here), else None; /setup-check's
    hook_check decides, and a checkout without it gets none."""
    path = root / '.claude/skills/setup-check/setup_check.py'
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location('plan_setup_check', path)
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    ok, detail = check.hook_check(root)
    return None if ok else f'WARNING: commit hook off ({detail})'


def room(skill_text):
    """Characters each `!` line of a skill may print: what its text leaves of the re-attached tokens, shared equally."""
    left = (REATTACH_TOKENS - len(skill_text) / SKILL_CHARS_PER_TOKEN) * OUTPUT_CHARS_PER_TOKEN
    return int(left // max(1, len(BANG.findall(skill_text))))


def room_of(skill_md):
    """The room a script fits its output to: room() of that SKILL.md (an empty one when missing), at least FLOOR."""
    return max(room(skill_md.read_text() if skill_md.is_file() else ''), FLOOR)


def spans(numbers):
    """'3, 7-40, 52' of ascending numbers, the first six runs only."""
    runs = []
    for n in numbers:
        if runs and runs[-1][1] == n - 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    text = ', '.join(f'{a}-{b}' if b > a else str(a) for a, b in runs[:6])
    return text + (' ...' if len(runs) > 6 else '')


def cost(line):
    """The room a printed line takes: its characters and newline, at least SHORT."""
    return max(len(line) + 1, SHORT)


def share(needs, size):
    """`size` split among the parts of one output by need: each part gets its need while that is at most an equal part of
    what the smaller ones leave, else that equal part, so a long part never crowds out a short one."""
    out, left = [0] * len(needs), size
    for k, i in enumerate(sorted(range(len(needs)), key=needs.__getitem__)):
        out[i] = min(needs[i], left // (len(needs) - k))
        left -= out[i]
    return out


def fit(lines, size, rest, keep=lambda line: False):
    """`lines` printed one per line within `size` characters (at least len(rest) + 140 when they do not all fit), each
    counted by cost() (SUP34): all when they fit, else whole lines in their order, then one line numbering the lines cut or
    left out and naming `rest`, the file or command that holds them all. The first line and those `keep` marks each hold
    min(their cost, CUT), which no other line may take, or an equal share() when there are too many for that; one goes
    unheld (the longest first, the first line last) only where a share would fall below LEAST. One too long to print whole
    beside what the others hold is cut to its share() of what is left at the end (a brief's Focus). A line for which `keep`
    returns WHOLE, the first line included, comes before all of them, whole, when it fits beside what the first line holds."""
    if sum(map(cost, lines)) <= size:
        return list(lines)
    left = size - len(rest) - 140  # the closing line: at most 133 characters besides `rest`
    marked, chosen, long = [], {}, []
    for i, line in enumerate(lines):
        if keep(line) == WHOLE and cost(line) <= left - (0 if i == 0 or 0 in chosen else min(cost(lines[0]), CUT)):
            chosen[i] = line
            left -= cost(line)
    for i in sorted((i for i, line in enumerate(lines) if i not in chosen and (i == 0 or keep(line))), key=lambda i: (i > 0, cost(lines[i]))):
        if sum(min(cost(lines[k]), LEAST) for k in [*marked, i]) <= left:
            marked.append(i)
    held = dict(zip(marked, share([min(cost(lines[i]), CUT) for i in marked], left)))
    for i in sorted(set(range(len(lines))) - chosen.keys(), key=lambda i: (i not in held, i)):
        if cost(lines[i]) <= left - sum(held.values()) + held.get(i, 0):
            chosen[i] = lines[i]
            left -= cost(lines[i])
            held.pop(i, None)
        elif i in held:
            long.append(i)
    for i, part in zip(long, share([cost(lines[i]) for i in long], left)):
        chosen[i] = lines[i][:part - 3] + ' …'
    cut = [i + 1 for i in range(len(lines)) if chosen.get(i) != lines[i]]
    return [chosen[i] for i in sorted(chosen)] + [f'... {len(cut)} of {len(lines)} lines cut or not printed (lines {spans(cut)}): {rest}']


def spill(name, text):
    """Write a cut output whole to <name>.txt in this session's scratchpad (CLAUDE.md, Output economy) when
    CLAUDE_CODE_SESSION_ID names one, else in the temp directory's claude-<uid> folder; its path, or None if unwritable."""
    base, sid = Path(tempfile.gettempdir()) / f'claude-{os.getuid()}', os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    pads = sorted(p for p in base.glob(f'*/{sid}') if p.is_dir()) if re.fullmatch(r'[\w-]+', sid) else []
    path = (pads[0] if pads else base) / f'{name}.txt'
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    except OSError:
        return None
    return path


def reattach(root):
    """03-consistency.py's skill_reattach warnings (SUP33, SUP34): a skill whose `!` lines get under MIN_FACTS characters
    each, any other above nine tenths of the characters re-attached, a `!` line running more than one script, and one
    printing `plan.py show`, which is not fitted, unpiped."""
    out, whole = [], REATTACH_TOKENS * SKILL_CHARS_PER_TOKEN
    for skill in sorted((root / '.claude/skills').glob('*/SKILL.md')):
        text, rel = skill.read_text(), skill.relative_to(root)
        bangs = BANG.findall(text)
        if bangs and (r := room(text)) < MIN_FACTS:
            out.append(f'{rel}: leaves {r} characters for the output of each of its {len(bangs)} `!` line(s) (at least {MIN_FACTS})')
        elif not bangs and len(text) > 0.9 * whole:
            out.append(f'{rel}: {len(text)} characters, near the {whole:g} re-attached after a compaction')
        out += [f'{rel}: a `!` line runs several scripts, each of which fits its output to the whole room: run one that shares it (share())'
                for line in bangs if len(re.findall(r'\bpython3? ', line)) > 1]
        out += [f'{rel}: `plan.py show` prints the whole brief: run a script that fits it (fit())' for line in bangs
                if re.search(r'plan\.py"? show\b', line) and '|' not in line]
    return out



def resolve(root, ident, data=None, block=None):
    """ident, or for `next` the id `plan.py next` prints (the first ready package this clone may start), else ''; a caller
    that already ran the gate passes its plan and blocks, so the claims are looked up once."""
    if ident != 'next':
        return ident
    if data is None:
        data = load(root)
        block = gate(root, data)[4]
    p = ready(data, block)
    return p['id'] if p else ''


def show(root, ident):
    data = load(root)
    pmap, inv = {p['id']: p for p in data['packages']}, inventories(root)
    r, me, cl, line, block = gate(root, data)
    if ident == 'next' and not (ident := resolve(root, ident, data, block)):
        raise SystemExit('No package is ready')
    if ident not in pmap:
        raise SystemExit(f'Unknown package: {ident}')
    p, fu = pmap[ident], followups(pmap[ident])
    launch_line, check = launch(root, data['models'][p['model']])
    out = [f'{p["id"]} — {p["label"]} | {track(p)} | {p["size"]} | {p["status"]}' + (f' with {len(fu)} open follow-up(s)' if fu else '')
           + f' | model: {p["model"]} ({data["models"][p["model"]]}) | launch: '
           + ('none (the user runs this step by hand)' if hand(p) else launch_line + (f' | {check}' if check else '')), line]
    run = f'FU{datetime.date.today():%y%m%d}' if p['status'] == 'verified' and fu else None  # a follow-up claim (user decision 2026-11-26)
    if p['id'] in block:
        out.append(f'STOP: {p["id"]} is {block[p["id"]]}; pick another package (`plan.py ready`).')
    elif p['id'] in cl:
        b = cl[p['id']][1]
        out.append(f'Claimed by you: pull request #{cl[p["id"]][2]} on {b}'
                   + ('.' if current(root) == b else f'; work on it after `git fetch origin {b} && git switch {b}`.'))
    elif r == 'contributor':
        b, here = claim_branch(p, run, current(root), cl, me), current(root)
        out.append(('Claims unknown: check the open pull requests, then claim' if line.startswith(f'Role: {r}; claims: SKIP (') else 'Unclaimed: claim')
                   + (' it on this branch: `' if here == b else f" it in the checkout the session will work in, from an up-to-date master: `git switch -c {b} && ")
                   + f"git commit --allow-empty -m '{p['id']}: claim{' ' + run if run else ''}' && CP_USER=1 git push -u origin {b} && gh pr create --draft --fill "
                   f"--repo {config(root, 'compprog.repo') or REPO}`.")
    out.append('')
    if fu:
        out += [('Follow-ups: the package stays verified; /package runs only these, with step 3 for each row they add to or '
                 f'change, and closes each one done with `plan.py follow-up {p["id"]} --done <n>`:' if p['status'] == 'verified' else 'Follow-ups (part of this package\'s work):'),
                *(f'{i}. {x}' for i, x in enumerate(fu, 1)), '']
    out.append('Prerequisites:' if p['prerequisites'] else 'Prerequisites: none')
    out += [f'- {d} ({pmap[d]["status"]}) — {pmap[d]["label"]}' for d in p['prerequisites']]
    out += [f'WARNING: prerequisite {d} is {pmap[d]["status"]}; its APIs may be missing or unstable.' for d in waits(p, {d: pmap[d]['status'] for d in p['prerequisites']})]
    out += ['', 'Focus: ' + p['focus']]
    if hand(p):
        out.append(f'Step: the user runs `{p["command"]}` by hand, never Claude, then `plan.py set {p["id"]} verified`.')
    elif p.get('command'):
        out.append(f'Step: run `{p["command"]}` in a fresh session of the launch preset, then `plan.py set {p["id"]} verified`.')
    every = p['targets'] + p['support_targets']
    for t in every:
        out += [f'- `{t}` [{"exists" if (root / t).exists() else "missing"}{", support" if t not in p["targets"] else ""}]',
                '  ' + ' — '.join(inv.get(t, (['(no inventory row)'],))[0][-2:])]
    tests = [x for t in every for x in tests_for(root, t)]
    docs = [x for t in every for x in docs_for(root, t)]
    legacy = [x for t in every for x in legacy_for(root, t)]
    out += ['Tests:' if tests else 'Tests: none'] + ['- `' + x + '`' for x in tests]
    out += ['Docs:' if docs else 'Docs: none' + ('' if p.get('command') else ' (create Docs/<NN-name>.md)')] + ['- `' + x + '`' for x in docs]
    if any('\n## Overview\n' in (root / d).read_text(encoding='utf-8') for d in docs):  # 02-structure.md, Header Documents
        out.append("  read each from its Contracts on: sed -n '/^## Contracts/,$p' '<doc>'")
    if legacy:
        out += ['Legacy:'] + ['- ' + x for x in dict.fromkeys(legacy)]
    out += ['', 'Evidence: ' + (' '.join(link(e) for e in p['evidence']) or 'none')]
    if p['note']:
        out.append('Note: ' + p['note'])
    if warning := hook_warning(root):
        out.append(warning)
    return '\n'.join(out)


def status_text(root, which=None):
    """Counts per track and status, the claims line and the next ready package; with a track, its whole queue in order."""
    data = load(root)
    pl, sts = data['packages'], data['statuses']
    if which:
        status = {p['id']: p['status'] for p in pl}
        return '\n'.join(entry_line(p, status) for p in pl if track(p) == which and pending(p)) or f'{which}: nothing left'
    count = collections.Counter((track(p), p['status']) for p in pl)
    out = ['| Track | ' + ' | '.join(sts) + ' | total |', '|---' * (len(sts) + 2) + '|']
    for t in [*TRACKS, 'total']:
        row = [sum(n for (k, s), n in count.items() if s == st and t in (k, 'total')) for st in sts]
        out.append(f'| {t} | ' + ' | '.join(map(str, row)) + f' | {sum(row)} |')
    _, _, _, line, block = gate(root, data)
    p = ready(data, block)
    return '\n'.join(out + ['', line, f'Next: {p["id"]} — {p["label"]}' if p else 'Next: none ready (all verified, blocked or claimed).'])


def git(tree, *args):
    """The output of a git command in checkout `tree`, None when it fails; it takes no lock another session there could
    meet, and a name that is no UTF-8 stays usable as a path (surrogateescape). git passes over a folder it cannot open
    with a warning alone, which counts as failing."""
    r = subprocess.run(['git', '--no-optional-locks', *args], cwd=tree, capture_output=True, text=True, errors='surrogateescape',
                       env=os.environ | {'LC_ALL': 'C'})
    return r.stdout if r.returncode == 0 and 'could not open directory' not in r.stderr else None


def checkouts(root):
    """The clone's checkouts, the main one first; a linked worktree whose folder was deleted stays until `git worktree prune`."""
    return [Path(l[9:]) for l in (git(root, 'worktree', 'list', '--porcelain') or '').splitlines() if l.startswith('worktree ')] or [root]


def uncommitted(tree):
    """The files of checkout `tree` with uncommitted changes, untracked ones included, both names of a rename; None when git
    cannot tell."""
    out = git(tree, 'status', '--porcelain', '-z', '--no-renames', '--untracked-files=all')
    return None if out is None else {e[3:] for e in out.split('\0') if e}


def live(root, data):
    """Package ids being worked on in this clone: named by a linked worktree's branch or directory name (`DS27`), or owning
    a file with uncommitted changes in the main checkout (a target, its tests and docs, or package evidence), whichever
    checkout asks."""
    names = [Path(v).name if k == 'worktree' else v.removeprefix('refs/heads/')
             for block in (git(root, 'worktree', 'list', '--porcelain') or '').split('\n\n')[1:]
             for k, _, v in (l.partition(' ') for l in block.splitlines()) if k in ('worktree', 'branch')]
    ids = {p['id'] for p in data['packages']}
    names = ' '.join(c[0] if (c := claim_of(n, ids)) else n for n in names)  # a claim's user part names nothing
    out = {t for t in map(str.upper, re.findall(r'(?<![A-Za-z0-9])[A-Za-z]+\d+(?![A-Za-z0-9])', names)) if t in ids}
    main = checkouts(root)[0]
    changed = uncommitted(main) or set()  # ready_text says when git could not tell
    for p in data['packages']:
        if pending(p) and p['id'] not in out:
            files = set(p['evidence']) | {f for t in p['targets'] + p['support_targets'] for f in [t, *docs_for(main, t), *tests_for(main, t)]}
            if files & changed:
                out.add(p['id'])
    return out


def folders(p):
    return sorted({p['folder']} | {t.split('/')[0] for t in p['targets']})


def ready_list(root=ROOT):
    """Entries with work left whose prerequisites are all verified, in plan order: (package, folders, live here, claim or
    block text); the `gate` claims line; the live packages in plan order and the folders that they and the claimed
    packages reserve, ready or not."""
    data = load(root)
    status = {p['id']: p['status'] for p in data['packages']}
    busy, (_, _, cl, line, block) = live(root, data), gate(root, data)
    out = []
    for p in data['packages']:
        if not pending(p) or waits(p, status):
            continue
        held = block.get(p['id'], '')
        if p['id'] in cl and not held.startswith('claimed'):
            held = '; '.join(filter(None, [held, f'claimed by you in pull request #{cl[p["id"]][2]}']))
        out.append((p, folders(p), p['id'] in busy, held))
    here = [p for p in data['packages'] if p['id'] in busy]
    return out, line, [p['id'] for p in here], {x for p in here + [p for p in data['packages'] if p['id'] in cl] for x in folders(p)}


def ready_text(root, limit):
    """The ready list and a disjoint set of what sessions can run, so no step the user runs by hand: live and claimed
    packages, ready or waiting, reserve their folders; blocked ones are left out."""
    rows, line, here, used = ready_list(root)
    main = checkouts(root)[0]
    out = [line, *([f'Uncommitted changes of {main} unknown (git status failed): a package edited there may be listed as free.'] if uncommitted(main) is None else []),
           'Ready packages (prerequisites satisfied), in order:']
    out += [f'- {p["id"]} [{p["status"]}{f", {len(followups(p))} follow-up(s)" if followups(p) else ""}, {p["model"]}, {p["size"]}] {", ".join(f)} — {p["label"]}'
            + (' — run by hand' if hand(p) else '') + (' — live here' if busy else '') + (f' — {held}' if held else '') for p, f, busy, held in rows]
    chosen = []
    for p, f, busy, held in rows:
        if len(chosen) == limit:
            break
        if not busy and not held and not hand(p) and not (set(f) & used):
            chosen.append(p); used |= set(f)
    out += ['', f'Disjoint set for {limit} parallel sessions (one folder each; use `claude -w <name>` worktrees and merge after):']
    out += [f'- `{command(p)}` — {p["label"]}' for p in chosen]
    out += [f'Live here (worktree or uncommitted files), folders reserved: {", ".join(here)}.'] if here else []
    out += ['', 'Shared files every session touches (expect small merges): 01-prompts.md, 00-Guidelines/13-Plan/packages.json, '
            '96-Local Testing/00-index.md, 96-Local Testing/01-run.py. Same-folder packages also share 00-index.md and the 998/999 aggregates; run those sequentially. A new or moved row changes the '
            'topic index of the root 00-index.md, which plan.py render rewrites.']
    return '\n'.join(out)


PROCESS_EVERY = 10  # packages verified between process batches (01-principles.md, Rule Freeze)


def reflect_time(root):
    """The time of the last /reflect run, from the main checkout's .claude/reflect/last.json, or None without that record."""
    try:
        return float(json.loads((checkouts(root)[0] / '.claude/reflect/last.json').read_text())['time'])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def process_batch(root):
    """(packages, date) when at least PROCESS_EVERY packages have an `<id>: ... — verified` commit on master since the last
    /reflect run (reflect_time); else None, also without its record."""
    since = reflect_time(root)
    if since is None:
        return None
    log = subprocess.run(['git', 'log', 'master', f'--since=@{int(since)}', '--format=%s'], cwd=root, capture_output=True, text=True).stdout
    done = {m[1] for s in log.splitlines() if (m := re.match(r'([A-Z]+\d+): .* — verified$', s))}
    return (len(done), datetime.date.fromtimestamp(since).isoformat()) if len(done) >= PROCESS_EVERY else None


def without_mini(root):
    """The Core full types without a mini, neither a row nor an entry whose label names it (`01-Core — rationalmini`),
    whose evidence records no `no mini` user decision (03-cpp.md, Headers)."""
    inv = inventories(root)
    minis = {re.sub(r'^\d+-|mini\.hpp$', '', t.split('/')[1]) for t in inv if t.endswith('mini.hpp')}
    manifest = root / PLAN / 'packages.json'
    minis |= {m for p in (load(root)['packages'] if manifest.is_file() else []) if p['folder'] == '01-Core'
              for m in re.findall(r'\b([a-z]+)mini\b', p['label'])}
    return [t for t in sorted(inv) if core_full(t) and re.sub(r'^\d+-|\.hpp$', '', t.split('/')[1]) not in minis
            and not any(NO_MINI.search((root / d).read_text(encoding='utf-8')) for d in docs_for(root, t))]


def unconfirmed(root):
    """`document: candidate` of each Optimization Candidates row whose evidence still says UNCONFIRMED: an allocation,
    alignment or page-size gain awaiting the user's judge submission (05-testing.md, Benchmarks)."""
    out = []
    for t in sorted(inventories(root)):
        for d in docs_for(root, t) if core_full(t) else []:
            text = (root / d).read_text(encoding='utf-8')
            table = text.split(CANDIDATES, 1)[1].split('\n#', 1)[0] if CANDIDATES in text else ''
            out += [f'{d}: {c[1][:80]}' for line in table.splitlines() if line.startswith('|') and UNCONFIRMED in line
                    for c in [cells(line)] if len(c) > 1]
    return out


def waiting(root):
    """What waits on this clone's user, then what waits on others, derived from git, gh and the skills' ledgers: the
    current branch's unpushed commits; open pull requests (the maintainer's `/merge-pr`, a contributor's `gh pr ready`
    once the package has an `<id>: ... — verified` commit, requested changes); in every checkout of the clone, `ask` rows of
    /finish ledgers and their `unseen` ones, decided while the user was away; for the maintainer, verified Core full headers without a candidates
    table, Core full types without a mini, gains awaiting a judge submission, steps the user runs by hand (hand) once their
    prerequisites are verified and a due process batch; /merge-pr checkouts."""
    r, mine, others = role(root), [], []
    run = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True)
    branch, up = current(root), run('rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{upstream}')
    ahead = run('rev-list', '--count', '@{upstream}..HEAD').stdout.strip() if up.returncode == 0 else ''
    data = load(root)
    ids = {p['id'] for p in data['packages']}
    if ahead not in ('', '0'):
        mine.append(f'push: {branch} is {ahead} commit(s) ahead of {up.stdout.strip()}')
    elif up.returncode and claim_of(branch, ids):
        mine.append(f'push: {branch} has no upstream yet')
    prs, why = pull_requests(root, PR_PAGE, 'number,title,headRefName,isDraft,author,reviewDecision,commits')
    if prs is None:
        mine.append(f'pull requests: SKIP ({why})')
    elif len(prs) >= PR_PAGE:
        others.append(f'only the newest {PR_PAGE} open pull requests are listed')
    me = login(root) if prs and r == 'contributor' else ''
    for pr in prs or []:
        n, who, c = pr['number'], pr['author']['login'], claim_of(pr['headRefName'], ids)
        what = f'{c[0]}' + (f' ({c[1]})' if c[1] else '') if c else f'"{pr["title"]}"'
        done = c and any(h.startswith(c[0] + ': ') and h.endswith(' — verified') for h in (x['messageHeadline'] for x in pr['commits']))
        changes = pr['reviewDecision'] == 'CHANGES_REQUESTED'
        if r == 'maintainer':
            line = f'#{n} {what} by @{who}'
            if pr['isDraft'] or changes:
                others.append(f'{line}: ' + ('draft' if pr['isDraft'] else 'changes requested'))
            else:
                mine.append(f'`/merge-pr {n}`: {line}')
        elif who.lower() == me.lower():
            line = f'#{n} {what}'
            if changes:
                mine.append(f'{line}: changes requested; address the review')
            elif not pr['isDraft']:
                others.append(f"{line}: waiting for the maintainer's /merge-pr")
            elif done:
                mine.append(f'`gh pr ready {n}`: {line}, verified')
            else:
                mine.append(f'`/package {c[0]}`: {line}' if c else f'{line}: draft')
    trees = [(t, '' if t.resolve() == root.resolve() else f' in {t}') for t in checkouts(root)]
    for f, there in [(f, there) for t, there in trees for f in sorted((t / '.claude/finish').glob('*.txt'))]:
        states = collections.Counter(re.match(r'[a-z]*', l.rsplit('|', 1)[-1].strip().lower())[0] for l in f.read_text().splitlines() if '|' in l)
        if states['ask']:
            mine.append(f'answer: `/finish {f.stem}` has {states["ask"]} open question(s){there}')
        if states['unseen']:
            mine.append(f'review: `/finish {f.stem}` has {states["unseen"]} decision(s) made while you were away (`gaps.py --decided {f.stem}`){there}')
    if r == 'maintainer':
        if unswept := sweeps(root)[0]:
            mine.append('optimization sweep pending (05-testing.md, Benchmarks): ' + ', '.join(unswept))
        if lone := without_mini(root):
            mine.append('decide whether each gets a mini, recording `No mini (user decision <date>)` in its evidence otherwise '
                        '(03-cpp.md, Headers): ' + ', '.join(lone))
        if gains := unconfirmed(root):
            mine.append(f'submit to a judge to confirm (05-testing.md, Benchmarks; {UNCONFIRMED}): ' + '; '.join(gains))
        status = {p['id']: p['status'] for p in data['packages']}
        mine += [f'run by hand: {p["id"]} ({p["label"]}): `{p["command"]}`, then `plan.py set {p["id"]} verified`'
                 for p in data['packages'] if hand(p) and pending(p) and not waits(p, status)]
        if due := process_batch(root):
            mine.append(f'process batch due: {due[0]} packages verified on master since /reflect last ran ({due[1]}): /reflect, then /tidy '
                        '(01-principles.md, Rule Freeze)')
    for f in sorted((f for t, _ in trees for f in (t / '.claude/merge-pr').glob('*.json')), key=lambda f: (len(f.stem), f.stem)):
        try:
            wt = json.loads(f.read_text()).get('worktree')
        except (ValueError, AttributeError):
            continue
        if wt and Path(wt).is_dir():
            mine.append(f'`/merge-pr {f.stem}`: checked out at {wt}; land or drop it')
    return '\n'.join([f'Role: {r}', 'Waiting on you:' + ('' if mine else ' nothing'), *('- ' + x for x in mine)]
                     + (['Waiting on others:', *('- ' + x for x in others)] if others else []))


def changed_lines(diff):
    """The lines a unified diff adds or removes, without their signs; its file headers are no such lines."""
    out, hunk = [], False
    for l in diff.split('\n'):
        hunk = l.startswith('@@') or hunk and not l.startswith('diff ')
        if hunk and l.startswith(('+', '-')):
            out.append(l[1:] + '\n')
    return ''.join(out)


def impact(root, terms):
    """The search of the impact table (01-principles.md, Scope Discipline, Impact): per area, the files matching any of
    the regular expressions `terms` (ripgrep syntax): tracked and untracked files git does not ignore, then the work in
    flight: /finish ledgers and /pause handoffs of every checkout, the files each other checkout changed since it left
    master (committed, uncommitted or untracked) and the changed lines of open pull requests. What could not be searched
    is named after them."""
    terms_ = [x for t in terms for x in ('-e', t)]
    if not shutil.which('rg'):
        raise SystemExit('impact needs ripgrep (rg); /setup-check prints its install command')
    match = lambda text: subprocess.run(['rg', '-q', *terms_], input=text, capture_output=True, text=True)
    if (probe := match('')).returncode == 2:  # one bad term would leave every search empty
        raise SystemExit(f'impact: {probe.stderr.strip()}')
    areas, flight, missed = collections.defaultdict(list), [], []

    def rg(*a, cwd=root):
        r = subprocess.run(['rg', '-l', '--hidden', *terms_, *a], cwd=cwd, capture_output=True, text=True, errors='surrogateescape',
                           stdin=subprocess.DEVNULL)
        if r.returncode == 2:
            missed.extend(f'{cwd}: {l}' for l in r.stderr.strip().splitlines())
        return [f.removeprefix('./') for f in r.stdout.splitlines()]

    for f in sorted(rg('--glob', '!.git', '.')):
        areas[next(a for a, pat in AREAS if re.match(pat, f))].append(f)
    if (n := git(root, 'rev-list', '--count', 'HEAD..master')) != '0\n':
        missed.append('commits on master, no local master' if n is None else f'{n.strip()} commit(s) on master since this checkout left it')
    for tree in [root, *(t for t in checkouts(root) if t.resolve() != root.resolve())]:
        # In a folder without its .git file git would answer for the checkout around it.
        if not (tree / '.git').exists() or Path((git(tree, 'rev-parse', '--show-toplevel') or '')[:-1]).resolve() != tree.resolve():
            missed.append(f'{tree}: no longer a checkout (git worktree prune)')
            continue
        own = [d for d in FLIGHT if (tree / d).is_dir()]
        found = set(rg('--no-ignore', *own, cwd=tree)) if own else set()
        if tree != root:
            left, work = git(tree, 'diff', '--name-only', '-z', '--no-renames', 'master...HEAD'), uncommitted(tree)
            missed += [f'{tree}: its commits, no fork point from master'] * (left is None) + [f'{tree}: its uncommitted changes, git status failed'] * (work is None)
            changed = sorted(f for f in {*(left or '').split('\0'), *(work or ())} if f and (tree / f).is_file())
            found |= set(rg('--', *changed, cwd=tree)) if changed else set()
        flight += [f if tree == root else f'{tree}: {f}' for f in sorted(found)]
    prs, why = pull_requests(root, PR_PAGE, 'number')
    if prs is None:
        missed.append(f'pull requests: SKIP, {why}')
    elif len(prs) >= PR_PAGE:
        missed.append(f'pull requests older than the newest {PR_PAGE}')
    for n in [x['number'] for x in prs or []]:
        diff, why = gh(root, 'pr', 'diff', str(n), '--repo', config(root, 'compprog.repo') or REPO)
        if diff is None:
            missed.append(f'pull request #{n}: {why}')
        elif match(changed_lines(diff)).returncode == 0:
            flight.append(f'pull request #{n}')
    lines = [f'| {a} | ' + (', '.join(f'`{f}`' for f in areas[a]) or 'none') + ' |' for a, _ in AREAS]
    lines.insert(len(lines) - 1, '| work in flight | ' + (', '.join(f'`{f}`' for f in flight) or 'none')
                 + (f' (not searched: {"; ".join(missed)})' if missed else '') + ' |')
    return '\n'.join([f'Impact search for {", ".join(terms)}: mark each area changed (its files, or the package that will change '
                      'them) or unchanged.', '', '| Area | Files matching |', '|---|---|', *lines]).encode(errors='backslashreplace').decode()


def doctor(root=ROOT, fix=False):
    """Cross-check plan, inventories, files and tests; --fix adds include-derived prerequisites and re-renders the
    checklist. Returns (todo lines, fixed lines)."""
    import ast
    data = load(root)
    if errors := shape(data):
        return {'plan': errors}, []
    try:
        renderable(root, data)
    except SystemExit:  # check names it below; until it is fixed nothing is saved
        fix = False
    pmap = {p['id']: p for p in data['packages']}
    inv = inventories(root)
    owner = {t: p['id'] for p in data['packages'] for t in p['targets']}
    todo, fixed = collections.defaultdict(list), []
    missing = {(x, d) for x, d, _, _ in include_edges(root, data) if d not in pmap[x]['prerequisites']}
    if fix and missing:
        for x, d in sorted(missing):
            pmap[x]['prerequisites'].append(d)
        save(root, data)
        fixed.append(f'Added {len(missing)} include-derived prerequisites: ' + ', '.join(f'{x} -> {d}' for x, d in sorted(missing)))
    for e in check(root):
        if 'out of sync' in e and fix:
            render(root, data); fixed.append('Re-rendered 01-prompts.md and the topic index of 00-index.md')
        else:
            todo['plan'].append(e)
    run = (root / '96-Local Testing/01-run.py').read_text()
    tree = ast.parse(run)
    quick = next((ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'QUICK' for t in n.targets)), set())
    quick_folders = set(re.findall(r"'(0\d-[^']+)'", run.split('x.parent.name in', 1)[1].split(']', 1)[0])) if 'x.parent.name in' in run else set()
    for t, (parts, _) in inv.items():
        folder, name = t.split('/')
        rstatus = row_status(parts)
        exists = (root / t).exists()
        pid = owner.get(t, '?')
        ps = pmap[pid]['status'] if pid in pmap else None
        key = f'{pid} ({folder})'
        if rstatus == 'planned' and exists:
            todo[key].append(f'{name}: file exists but row is planned; set existing-unverified or partial')
        if rstatus in ('verified', 'partial', 'existing-unverified') and not exists:
            todo[key].append(f'{name}: row is {rstatus} but the file is missing')
        if rstatus == 'verified' and ps == 'planned':
            todo[key].append(f'{name}: row verified but package {pid} is planned; finish the package or downgrade the row')
        if ps == 'verified' and rstatus not in ('verified', 'partial'):
            todo[key].append(f'{name}: package verified but row is {rstatus}')
        if ps == 'verified' and rstatus == 'partial' and not followups(pmap[pid]):
            todo[key].append(f'{name}: partial row inside a verified package; operations still missing (see missing:)')
        tests = tests_for(root, t)
        if rstatus == 'verified' and not tests:
            todo[key].append(f'{name}: verified without a tester under 96-Local Testing/{folder}/')
        for x in tests:
            tname = x.split('/')[-1]
            if rstatus == 'verified' and tname.endswith('_tester.py') and '_compile_' not in tname and tname not in quick and folder not in quick_folders:
                todo[key].append(f'{tname}: tester not registered for quick mode in 96-Local Testing/01-run.py')
        if rstatus in ('verified', 'partial') and not re.search(r'\]\(', parts[-1]):
            todo[key].append(f'{name}: {rstatus} row has no evidence link')
        for r in legacy_rows(root, t) if rstatus == 'verified' else []:  # 01-principles.md, Scope Discipline
            link = re.search(r'\]\(<?([^)>]+)>?\)', r[0])
            if link and (root / folder / '97-Legacy' / link[1]).is_file():
                todo[key].append(f'{name}: row verified, so delete its excerpt {folder}/97-Legacy/{link[1]} (02-structure.md, Archive)')
    for p in data['packages']:
        for e in p['evidence']:
            if not (root / e).exists():
                todo[p['id']].append(f'evidence path missing: {e}')
        if p['status'] == 'in-progress' and not p['note']:
            todo[p['id']].append('in-progress without a handoff note; add one with plan.py set --note')
    return todo, fixed


def doctor_text(root, fix):
    todo, fixed = doctor(root, fix)
    out = [f'Fixed: {f}' for f in fixed]
    if not todo:
        return '\n'.join(out + ['doctor: no inconsistencies'])
    for key in sorted(todo):
        out += ['', f'## {key}'] + ['- ' + x for x in todo[key]]
    out += ['', 'Resolve with /package <id> or edit the row/plan; then rerun doctor.']
    return '\n'.join(out)


def place(data, p, after=None):
    """Insert the new entry p after `after`, else after the last entry of its track, and in any case after its prerequisites."""
    pl = data['packages']
    at = [i for i, q in enumerate(pl) if q['id'] == after or (after is None and track(q) == track(p)) or q['id'] in p['prerequisites']]
    pl.insert(max(at, default=len(pl) - 1) + 1, p)


def add(root, a):
    """A new entry (a package, or a step with `--command`): the next id of its folder's prefix, tiers from the inventory,
    prerequisites given plus those its targets' includes imply, placed by place(); returns its id."""
    data, inv = load(root), inventories(root)
    pmap = {p['id']: p for p in data['packages']}
    if a.folder not in PREFIX or a.model not in data['models'] or a.size not in SIZES or a.after and a.after not in pmap:
        raise SystemExit(f'Folder one of {list(PREFIX)}, model one of {list(data["models"])}, size one of {list(SIZES)}, --after a known id')
    if any(t is not None and (not t.strip() or '\n' in t) for t in (a.label, a.command)):
        raise SystemExit('The label and the command are each one non-empty line')
    taken = [t for t in a.targets if any(t in q['targets'] for q in data['packages'])] + [t for t in a.targets if t not in inv or a.targets.count(t) > 1]
    elsewhere = [t for t in a.targets if t.split('/')[0] != a.folder]
    if taken or elsewhere or (a.command and a.targets) or [d for d in a.prerequisites if d not in pmap]:
        raise SystemExit(f'Targets must be inventory rows of the package\'s folder no package owns, each once ({taken + elsewhere}), a step owns none, '
                         'prerequisites must exist')
    if bad := [t for t in a.support_targets if not OWNED.fullmatch(t)]:
        raise SystemExit(f'Bad target {bad}: {SHAPE}')
    held = [t for q in data['packages'] for t in q['support_targets']] + a.support_targets
    if bad := [t for t in a.support_targets if held.count(t) > 1 or not (root / t).is_file()]:
        raise SystemExit(f'Support targets must be existing files no package holds as one, each once: {bad}')
    used = [q['id'] for q in data['packages']] + data.get('retired', [])  # an id is never reused (02-structure.md, Names)
    number = max([int(i[len(PREFIX[a.folder]):]) for i in used if re.fullmatch(PREFIX[a.folder] + r'\d+', i)], default=0) + 1
    p = {'id': f'{PREFIX[a.folder]}{number:02d}', 'label': a.label, 'folder': a.folder, 'targets': a.targets,
         'support_targets': a.support_targets, 'size': a.size, 'model': a.model, 'status': 'planned',
         'tiers': sorted({inv[t][1] for t in a.targets}, key=TIER_RANK.get), 'prerequisites': list(dict.fromkeys(a.prerequisites)),
         'focus': a.focus or a.label, 'evidence': [], 'note': ''}
    if a.command:
        p['command'] = a.command
    owner = {t: q['id'] for q in data['packages'] for t in q['targets']}
    deps = dependencies(root).headers(root)
    p['prerequisites'] += sorted({owner[d] for t in a.targets for d in deps.get(t, ()) if d in owner} - set(p['prerequisites']))
    place(data, p, a.after)
    save(root, data)
    return p['id']


def move(root, ident, before=None, after=None):
    """Move an entry before or after another; refused when it would put an open package before an open prerequisite (one
    that was there already does not keep `move` from repairing another)."""
    data = load(root)
    pl, ids = data['packages'], [p['id'] for p in data['packages']]
    anchor = before or after
    if ident not in ids or anchor not in ids or ident == anchor or bool(before) == bool(after):
        raise SystemExit('Give a known id and exactly one of --before or --after another known id')
    were = late(pl)
    p = pl.pop(ids.index(ident))
    pl.insert([q['id'] for q in pl].index(anchor) + (1 if after else 0), p)
    if bad := [l for l in late(pl) if l not in were]:
        raise SystemExit('Not moved:\n  ' + '\n  '.join(bad))
    save(root, data)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sp = sub.add_parser('show')
    sp.add_argument('id')
    sub.add_parser('status').add_argument('track', nargs='?', choices=TRACKS, help='list the whole queue of this track')
    for name in ('next', 'render', 'check', 'waiting'):
        sub.add_parser(name)
    sub.add_parser('ready').add_argument('--max', type=int, default=3, help='size of the disjoint parallel set')
    sub.add_parser('doctor').add_argument('--fix', action='store_true', help='add include-derived prerequisites, re-render the checklist')
    sub.add_parser('impact').add_argument('terms', nargs='+', help='regular expressions (ripgrep syntax) for every term the change touches')
    s = sub.add_parser('set')
    s.add_argument('id')
    s.add_argument('status')
    s.add_argument('--evidence', nargs='+', default=[], help='append repo-relative evidence paths')
    s.add_argument('--note', help='replace the package note')
    f = sub.add_parser('follow-up', help='file a follow-up on a package (its status stays), or close done ones')
    f.add_argument('id')
    f.add_argument('text', nargs='?', help='one line: the work, its reason and who filed it')
    f.add_argument('--done', type=int, nargs='+', metavar='N', help='close the follow-ups with these numbers (as `show` lists them)')
    n = sub.add_parser('add', help='add a package, or a step with --command, placed at the end of its track')
    n.add_argument('folder', help=f'one of {", ".join(PREFIX)}')
    n.add_argument('label')
    n.add_argument('--size', required=True)
    n.add_argument('--model', default='opus')
    n.add_argument('--targets', nargs='+', default=[])
    n.add_argument('--support-targets', nargs='+', default=[])
    n.add_argument('--prerequisites', nargs='+', default=[])
    n.add_argument('--focus')
    n.add_argument('--command', help='a step: what runs instead of /package')
    n.add_argument('--after', help='place it right after this id')
    m = sub.add_parser('move', help='reorder: the order is stable otherwise')
    m.add_argument('id')
    m.add_argument('--before')
    m.add_argument('--after')
    a = ap.parse_args()
    if a.cmd in ('set', 'follow-up', 'add', 'move') or a.cmd == 'doctor' and a.fix:
        guard_save(ROOT)
    if a.cmd == 'show':
        print(show(ROOT, a.id))
        return 0
    if a.cmd in ('status', 'next', 'ready', 'waiting', 'doctor', 'check', 'impact'):
        if a.cmd == 'next':
            ident = resolve(ROOT, 'next')
            print(ident, end='\n' if ident else '')
            return 0 if ident else 1
        if a.cmd == 'doctor':
            print(doctor_text(ROOT, a.fix))
            return 2 if shape(load(ROOT)) else bool(doctor(ROOT)[0])  # 2: it judged nothing, so /merge-pr excuses no line
        if a.cmd == 'check':
            errors = check(ROOT)
            print('\n'.join(errors) or 'plan check: ok')
            return bool(errors)
        print({'status': lambda: status_text(ROOT, a.track), 'ready': lambda: ready_text(ROOT, a.max),
               'waiting': lambda: waiting(ROOT), 'impact': lambda: impact(ROOT, a.terms)}[a.cmd]())
        return 0
    if a.cmd == 'add':
        print(f'Added {add(ROOT, a)}')
    elif a.cmd == 'move':
        move(ROOT, a.id, a.before, a.after)
    data = load(ROOT)
    pmap = {p['id']: p for p in data['packages']}
    if a.cmd in ('follow-up', 'set') and a.id not in pmap:
        raise SystemExit(f'Unknown package {a.id}')
    if a.cmd == 'follow-up':
        p = pmap[a.id]
        if (a.text is None) == (a.done is None):
            raise SystemExit('Give the follow-up text or --done N..., not both')
        fu, cites = followups(p), []
        if a.text is not None:
            text = ' '.join(a.text.split())
            if not text or text in fu:
                raise SystemExit('Empty follow-up' if not text else f'{a.id} already has this follow-up')
            fu = [*fu, text]
        else:
            if not set(a.done) <= set(range(1, len(fu) + 1)):
                raise SystemExit(f'{a.id} has follow-ups 1 to {len(fu)}' if fu else f'{a.id} has no open follow-up')
            fu = [x for i, x in enumerate(fu, 1) if i not in a.done]
            handed = open_ids(data['packages']) - ({a.id} if not fu else set())
            if not fu and p['status'] == 'verified' and (left := open_limits(ROOT, p, handed)):
                raise SystemExit(f'{a.id} keeps its last follow-up while {len(left)} limit(s) lack a `user decision <date>` '
                                 '(02-structure.md, Names):\n  ' + '\n  '.join(left))
            cites = citing(ROOT, a.id, data['packages'])
            if not fu and (left := [c for c, decided in cites if not decided]):
                raise SystemExit(f'{a.id} keeps its last follow-up while {len(left)} limit(s) hand work to it (`follow-up on {a.id}`) '
                                 'without a `user decision <date>`: delete each item the closed follow-ups settled, decide the rest '
                                 'or hand it on anew (02-structure.md, Names):\n  ' + '\n  '.join(left))
        p.pop('followups', None)
        if fu:
            p['followups'] = fu
        save(ROOT, data)
        print('\n'.join([f'{a.id}: {len(fu)} open follow-up(s)', *(f'{i}. {x}' for i, x in enumerate(fu, 1))]
                        + ([f'Limits citing `follow-up on {a.id}`: delete or update each the closed follow-up(s) settled:',
                            *(f'  {c}' for c, _ in cites)] if cites else [])))
    if a.cmd == 'set':
        p = pmap[a.id]
        if a.status not in data['statuses']:
            raise SystemExit(f'Status must be one of {data["statuses"]}')
        a.evidence = list(dict.fromkeys(Path(e).as_posix() for e in a.evidence))
        if missing := [e for e in a.evidence if not evidence_path(ROOT, e)]:
            raise SystemExit(f'Missing evidence paths (repo-relative): {missing}')
        covered = p['status'] == 'verified' and followups(p)  # open follow-ups cover its limits, as in check()
        if a.status == 'verified' and not covered and (left := open_limits(ROOT, {**p, 'evidence': p['evidence'] + a.evidence},
                                                                            open_ids(data['packages']))):
            raise SystemExit(f'{a.id} not set verified: {len(left)} limit(s) without a `user decision <date>` (02-structure.md, Names). '
                             'Fix each that the package can do, move what the algorithm or contract implies to Contracts, and '
                             'ask the user about the rest:\n  ' + '\n  '.join(left))
        if a.status == 'verified' and (left := unverified_rows(ROOT, p)):
            raise SystemExit(f'{a.id} not set verified: {len(left)} target row(s) not verified (01-principles.md, Evidence). Finish each, '
                             'or mark it partial with `missing: <operations>` and file a follow-up naming them (plan.py follow-up):\n  '
                             + '\n  '.join(left))
        p['status'] = a.status
        p['evidence'] += [e for e in a.evidence if e not in p['evidence']]
        if a.note is not None:
            p['note'] = a.note
        save(ROOT, data)
    render(ROOT, data)
    print(f'Rendered 01-prompts.md ({len(data["packages"])} entries) and the topic index of 00-index.md')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='backslashreplace')  # a text the terminal's encoding lacks never stops a command half done
    sys.exit(main())
