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
PR_PAGE = 30  # open pull requests `waiting` lists: their commits must stay under GitHub's GraphQL node limit
TARGET = re.compile(r'`(\d{2,3}-[^`]+\.(?:hpp|py))`')
# Re-attachment room (SUP33, SUP34; 00-harness-review.md): after a compaction Claude Code re-attaches each invoked skill's
# first 5,000 tokens, its `!` output included (docs, Skills). The scripts a skill's `!` lines run fit their output to what
# its text leaves, and 03-consistency.py warns (skill_reattach) below MIN_FACTS; every one of them reads these.
REATTACH_TOKENS = 5000
SKILL_CHARS_PER_TOKEN = 2.5  # skill text: 2.5 or more measured from transcript usage (user decision 2026-11-24)
OUTPUT_CHARS_PER_TOKEN = 2.0  # printed facts, any `!` output: gaps.py's median about 2.0 (user decision 2026-11-24)
MIN_FACTS = 2500  # the least room a `!` line's output may get
FLOOR = 1500  # the least room a script fits its output to
CUT = 160  # the least room in which fit() prints part of a first or kept line too long to print whole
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


def load(root=ROOT):
    return json.loads((root / PLAN / 'packages.json').read_text())


def save(root, data):
    try:
        before = load(root)
    except (OSError, ValueError):
        before = {}
    (root / PLAN / 'packages.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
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


def journal(root, before, after, session, skip=(), unsure=False):
    """Append to the journal which package entries a session changed (plan.py's own saves, Edit or Write calls through
    .claude/hooks/guard.py and Bash commands through .claude/hooks/shell.py), so that land.py holds an ended package's
    changes while the Claude Code process that edited them runs (user decision 2026-12-19). A line holds the session id,
    the process ([pid, start time]), the ids and the time; ids in skip are left out, and `unsure` marks a line that may
    name another session's change (a Bash command's), which counts against other sessions only. Past PRUNE bytes the
    lines of processes that have ended, and of lines without one older than a week, are dropped, under the same lock
    as appends. Without a session id or process, or when the journal is unwritable, nothing is recorded."""
    B, A = ({p.get('id'): p for p in d.get('packages', []) if isinstance(p, dict)} for d in (before, after))
    ids = sorted(i for i in B.keys() | A.keys() if isinstance(i, str) and B.get(i) != A.get(i) and i not in skip)
    proc = claude_process()
    if not ids or not (session or proc):
        return
    try:
        import fcntl
        (root / JOURNAL).parent.mkdir(parents=True, exist_ok=True)
        with (root / JOURNAL).open('a+') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(json.dumps({'session': session, 'proc': proc, 'ids': ids, 't': time.time(), **({'unsure': True} if unsure else {})})
                    + '\n')
            if f.tell() > PRUNE:
                f.seek(0)
                keep = [l for l in f.read().splitlines() if journal_alive(l)]
                f.seek(0)
                f.truncate()
                f.write(''.join(l + '\n' for l in keep))
    except (OSError, ImportError):
        pass


def journaled_since(root, since, session):
    """The ids that other Claude Code processes (or, for a line without one, other sessions) journaled at or after the
    time since: shell.py leaves them out of what a Bash command changed meanwhile."""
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
            out |= set(d['ids']) if d.get('t', 0) >= since and other else set()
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
        for line in (folder / '00-index.md').read_text().splitlines():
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


def rendered_file(root, data):
    text = (root / '01-prompts.md').read_text() if (root / '01-prompts.md').exists() else ''
    if BEGIN in text and END in text:
        return text[:text.index(BEGIN)] + render_text(root, data) + text[text.index(END) + len(END):]
    return render_text(root, data) + '\n' + ('\n' + text if text.strip() else '')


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
    text = (root / '00-index.md').read_text() if (root / '00-index.md').exists() else ''
    if TOPICS[0] in text and TOPICS[1] in text:
        return text[:text.index(TOPICS[0])] + '\n'.join(block) + text[text.index(TOPICS[1]) + len(TOPICS[1]):]
    return text.rstrip('\n') + '\n\n## Topics\n\n' + '\n'.join(block) + '\n'


def render(root, data):
    """Write the plan block of 01-prompts.md and the topic block of the root 00-index.md."""
    (root / '01-prompts.md').write_text(rendered_file(root, data))
    (root / '00-index.md').write_text(topic_index(root))


def gh(root, *args):
    """(stdout, '') of a gh command, or (None, reason) when gh is missing, fails or times out."""
    if not shutil.which('gh'):
        return None, 'gh not installed'
    try:
        r = subprocess.run(['gh', *args], cwd=root, capture_output=True, text=True, timeout=10)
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


def claims(root, data):
    """({package id: (author, branch, number, draft)}, SKIP reason): the open pull requests whose head branch is a claim
    branch of a package (CLAIM) in the canonical repository (`REPO`); the reason is empty unless gh could not list them
    or printed something other than a list of pull requests."""
    out, why = gh(root, 'pr', 'list', '--repo', config(root, 'compprog.repo') or REPO, '--state', 'open', '--limit', str(CLAIM_PAGE), '--json', 'number,headRefName,isDraft,author')
    if out is None:
        return {}, why
    ids, res = {p['id'] for p in data['packages']}, {}
    try:
        if not isinstance(prs := json.loads(out), list):
            raise TypeError
        if len(prs) >= CLAIM_PAGE:  # gh lists the newest first, so the oldest claims, which win, would be cut
            return {}, f'gh pr list reached its limit of {CLAIM_PAGE} open pull requests'
        for pr in sorted(prs, key=lambda pr: pr['number']):
            a, b, n, d = pr['author']['login'], pr['headRefName'], pr['number'], pr['isDraft']
            if not (isinstance(a, str) and isinstance(b, str) and type(n) is int and type(d) is bool):
                raise TypeError
            if c := claim_of(b, ids):
                res.setdefault(c[0], (a, b, n, d))
    except (ValueError, RecursionError):  # RecursionError: nesting deeper than json.loads recurses
        return {}, 'gh pr list printed no JSON'
    except (TypeError, KeyError, AttributeError):
        return {}, 'gh pr list printed JSON of another shape'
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


def check(root=ROOT):
    errors = []
    require = lambda cond, msg: cond or errors.append(msg)
    data = load(root)
    pl = data['packages']
    ident = lambda p: p.get('id') if isinstance(p.get('id'), str) else ''  # an entry without a string id gets a Bad fields line
    pmap = {ident(p): p for p in pl if ident(p)}
    require(len(pmap) == len([p for p in pl if ident(p)]), 'Duplicate package ids')
    retired = data.get('retired', [])
    require(isinstance(retired, list) and len(set(retired)) == len(retired) and not set(retired) & set(pmap)
            and all(isinstance(r, str) and ID.fullmatch(r) for r in retired), 'Bad retired: distinct ids of deleted entries, none in use')
    keys = {'id', 'label', 'folder', 'targets', 'support_targets', 'size', 'model', 'status', 'tiers', 'prerequisites', 'focus', 'evidence', 'note'}
    for p in pl:
        require(keys <= set(p) and set(p) <= keys | {'followups', 'command'}, f'Bad fields: {p.get("id")} (need {sorted(keys)}; optional followups, command)')
        require(p.get('folder') in PREFIX and re.fullmatch(PREFIX.get(p.get('folder'), '') + r'\d{2,}', ident(p)),
                f'Bad id or folder: {p.get("id")} {p.get("folder")} (the folder\'s prefix and a number; plan.py add)')
        require(not p.get('command') or not p.get('targets'), f'A step owns no targets: {p.get("id")}')
    if errors:
        return errors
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
    order, status = {p['id']: i for i, p in enumerate(pl)}, {p['id']: p['status'] for p in pl}
    for p in pl:
        for d in p['prerequisites']:
            require(d not in order or order[d] < order[p['id']] or 'verified' in (status[d], p['status']),
                    f'Prerequisite after its package: {p["id"]} -> {d} (plan.py move)')
        require(p['status'] in data['statuses'], f'Bad status: {p["id"]} {p["status"]}')
        for t in p['targets']:
            require(t.split('/')[0] == p['folder'], f'Target outside its package\'s folder: {p["id"]} -> {t}')
        require(p['model'] in data['models'], f'Bad model: {p["id"]} {p["model"]}')
        fu = p.get('followups', [])
        require(isinstance(fu, list) and fu and all(isinstance(x, str) and x.strip() and '\n' not in x for x in fu) and len(set(fu)) == len(fu)
                if 'followups' in p else True, f'Bad followups: {p["id"]} (a non-empty list of distinct one-line texts, absent when none)')
        for e in p['evidence']:
            require((root / e).exists(), f'Missing evidence: {p["id"]} -> {e}')
        if p['status'] == 'verified' and not fu:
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
    for p in pl:
        require(set(p['tiers']) == {inv[t][1] for t in p['targets'] if t in inv}, f'Tier mismatch: {p["id"]}')
        for row in unverified_rows(root, p, inv) if p['status'] == 'verified' and all(isinstance(x, str) for x in p.get('followups', [])) else []:
            require(False, f'Verified {p["id"]} with an unfinished row: {row} (01-principles.md, Evidence)')
    require((root / '01-prompts.md').exists() and rendered_file(root, data) == (root / '01-prompts.md').read_text(),
            '01-prompts.md plan block out of sync; run plan.py render')
    require((root / '00-index.md').exists() and topic_index(root) == (root / '00-index.md').read_text(),
            '00-index.md topic block out of sync; run plan.py render')
    return errors


ROW_REF = re.compile(r'\brows?\s+(\d+(?:\s*(?:,|and|/|–|-)\s*\d+)*)')
PREFIX_REF = re.compile(r'\b(\d{2,3})-[a-z]')  # `021-lichao`, `003-number_theory` stems


def row_refs(line):
    """The row numbers a ledger line names: `row 12`, `rows 3, 5 and 7` or a `021-lichao` stem."""
    return {int(n) for g in ROW_REF.findall(line) for n in re.findall(r'\d+', g)} | {int(n) for n in PREFIX_REF.findall(line)}


def stem(name):
    return re.sub(r'^\d{2,3}-|\.(hpp|py)$', '', name)


def row_stem(name):
    """Prefix 00 is shared with folder-level files, so a 00 row's files must also match its stem."""
    return stem(name) if name.startswith('00-') else ''


def tests_for(root, target):
    folder, name = target.split('/')
    prefix, base = re.search(r'\d+', name)[0], root / '96-Local Testing' / folder
    return sorted(str(p.relative_to(root)) for p in base.iterdir() if p.is_file()
                  and re.match(r'_?(\d+)[-_]', p.name) and re.match(r'_?(\d+)', p.name)[1] == prefix
                  and re.sub(r'^_?\d+[-_]', '', p.name).startswith(row_stem(name))) if base.is_dir() else []


def legacy_rows(root, target):
    """Cells of the 97-Legacy index rows that inform target's row: naming its stem, or its number (`Informs row 12`)."""
    folder, name = target.split('/')
    index = root / folder / '97-Legacy/00-index.md'
    base, n = stem(name).lower(), int(re.search(r'\d+', name)[0])
    keys = {base, base.replace('_', ''), base.replace('_', ' ')}
    informs = lambda l: n in {int(x) for m in re.findall(r'\brows? (\d+(?:(?:,? and |, )\d+)*)', l) for x in re.findall(r'\d+', m)}
    return [cells(l) for l in index.read_text().splitlines()
            if l.startswith('| [') and (any(k in l.lower() for k in keys) or informs(l))] if index.exists() else []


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


MACHINE = re.compile(r'Machine code \(\d{4}-\d\d-\d\d, header blob `([0-9a-f]{12})`, base blob `([0-9a-f]{12})`\): (identical|printing only) against ')


def alike(text, blobs, verdicts=('identical', 'printing only')):
    """blobs and each header blob an evidence text's `Machine code` line of one of the verdicts (06-compare.py same) proves
    alike to one of them, transitively: the blobs a record of the blobs given stands for (05-testing.md, Coverage)."""
    found, pairs = set(blobs), [(x, y) for x, y, v in MACHINE.findall(text) if v in verdicts]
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
    header with a table the names its Operation column holds."""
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
            named[target] |= {x.strip() for x in re.sub(r'`', '', r[0]).split(',')}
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
    return None if ok else f'WARNING: commit hook off ({detail}). Give the user that command; this warning does not stop the run.'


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


def fit(lines, size, rest, keep=lambda line: False):
    """`lines` printed one per line within `size` characters (at least len(rest) + 140 when they do not all fit), each
    counted by cost() (SUP34): all when they fit, else whole lines, the first and
    those `keep` marks chosen before the others, kept in their order; then the first and kept lines too long for that
    are cut to what is left, when at least CUT characters are (a brief's Focus); then one line numbering the lines cut
    or left out and naming `rest`, the file or command that holds them all."""
    if sum(map(cost, lines)) <= size:
        return list(lines)
    chosen, left = {}, size - len(rest) - 140  # the closing line: at most 133 characters besides `rest`
    order = sorted(range(len(lines)), key=lambda i: (i > 0 and not keep(lines[i]), i))
    for i in order:
        if cost(lines[i]) <= left:
            chosen[i] = lines[i]
            left -= cost(lines[i])
    for i in order:
        if i not in chosen and (i == 0 or keep(lines[i])) and left >= CUT:
            chosen[i] = lines[i][:left - 3] + ' …'
            left -= cost(chosen[i])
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
    each, any other above nine tenths of the characters re-attached, and an unpiped `plan.py show` line not fitted to its
    own skill with `--skill <name>`."""
    out, whole = [], REATTACH_TOKENS * SKILL_CHARS_PER_TOKEN
    for skill in sorted((root / '.claude/skills').glob('*/SKILL.md')):
        text, rel, name = skill.read_text(), skill.relative_to(root), skill.parent.name
        bangs = BANG.findall(text)
        if bangs and (r := room(text)) < MIN_FACTS:
            out.append(f'{rel}: leaves {r} characters for the output of each of its {len(bangs)} `!` line(s) (at least {MIN_FACTS})')
        elif not bangs and len(text) > 0.9 * whole:
            out.append(f'{rel}: {len(text)} characters, near the {whole:g} re-attached after a compaction')
        out += [f'{rel}: `plan.py show` not fitted to this skill: add --skill {name}' for line in bangs
                if re.search(r'plan\.py"? show\b', line) and '|' not in line and f'--skill {name} ' not in line + ' ']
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


def live(root, data):
    """Package ids being worked on in this clone: named by a linked worktree's branch or directory name (`DS27`), or owning
    a file with uncommitted changes in the main checkout (a target, its tests and docs, or package evidence)."""
    git = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True).stdout
    names = [Path(v).name if k == 'worktree' else v.removeprefix('refs/heads/')
             for block in git('worktree', 'list', '--porcelain').split('\n\n')[1:]
             for k, _, v in (l.partition(' ') for l in block.splitlines()) if k in ('worktree', 'branch')]
    ids = {p['id'] for p in data['packages']}
    names = ' '.join(c[0] if (c := claim_of(n, ids)) else n for n in names)  # a claim's user part names nothing
    out = {t for t in map(str.upper, re.findall(r'(?<![A-Za-z0-9])[A-Za-z]+\d+(?![A-Za-z0-9])', names)) if t in ids}
    changed = set(filter(None, (git('diff', '--name-only', '-z', 'HEAD') + git('ls-files', '-oz', '--exclude-standard')).split('\0')))
    for p in data['packages']:
        if pending(p) and p['id'] not in out:
            files = set(p['evidence']) | {f for t in p['targets'] + p['support_targets'] for f in [t, *docs_for(root, t), *tests_for(root, t)]}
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
    """The ready list and a disjoint set: live and claimed packages, ready or waiting, reserve their folders; blocked ones
    are left out."""
    rows, line, here, used = ready_list(root)
    out = [line, 'Ready packages (prerequisites satisfied), in order:']
    out += [f'- {p["id"]} [{p["status"]}{f", {len(followups(p))} follow-up(s)" if followups(p) else ""}, {p["model"]}, {p["size"]}] {", ".join(f)} — {p["label"]}'
            + (' — live here' if busy else '') + (f' — {held}' if held else '') for p, f, busy, held in rows]
    chosen = []
    for p, f, busy, held in rows:
        if len(chosen) == limit:
            break
        if not busy and not held and not (set(f) & used):
            chosen.append(p); used |= set(f)
    out += ['', f'Disjoint set for {limit} parallel sessions (one folder each; use `claude -w <name>` worktrees and merge after):']
    out += [f'- `{command(p)}` — {p["label"]}' for p in chosen]
    out += [f'Live here (worktree or uncommitted files), folders reserved: {", ".join(here)}.'] if here else []
    out += ['', 'Shared files every session touches (expect small merges): 01-prompts.md, 00-Guidelines/13-Plan/packages.json, '
            '96-Local Testing/00-index.md, 96-Local Testing/01-run.py. Same-folder packages also share 00-index.md and the 998/999 aggregates; run those sequentially. A new or moved row changes the '
            'topic index of the root 00-index.md, which plan.py render rewrites.']
    return '\n'.join(out)


PROCESS_EVERY = 10  # packages verified between process batches (01-principles.md, Rule freeze)


def reflect_time(root):
    """The time of the last /reflect run, from the main checkout's .claude/reflect/last.json, or None without that record."""
    common = subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=root, capture_output=True, text=True).stdout.strip()
    try:
        return float(json.loads((Path(common).parent / '.claude/reflect/last.json').read_text())['time']) if common else None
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
    once the package has an `<id>: ... — verified` commit, requested changes); `ask` rows of /finish ledgers and their
    `unseen` ones, decided while the user was away; for the maintainer, verified Core full headers without a candidates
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
    out, why = gh(root, 'pr', 'list', '--repo', config(root, 'compprog.repo') or REPO, '--state', 'open', '--limit', str(PR_PAGE),
                  '--json', 'number,title,headRefName,isDraft,author,reviewDecision,commits')
    try:
        prs = json.loads(out) if out is not None else None
    except ValueError:
        prs, why = None, 'gh pr list printed no JSON'
    if prs is None:
        mine.append(f'pull requests: SKIP ({why})')
    elif len(prs) >= PR_PAGE:
        others.append(f'only the newest {PR_PAGE} open pull requests are listed')
    me = login(root) if prs and r == 'contributor' else ''
    for pr in sorted(prs or [], key=lambda pr: pr['number']):
        n, who, c = pr['number'], pr['author']['login'], claim_of(pr['headRefName'], ids)
        what = f'{c[0]}' + (f' ({c[1]})' if c[1] else '') if c else f'"{pr["title"]}"'
        done = c and any(h.startswith(c[0] + ': ') and h.endswith(' — verified') for h in (x.get('messageHeadline', '') for x in pr.get('commits', [])))
        changes = pr.get('reviewDecision') == 'CHANGES_REQUESTED'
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
    for f in sorted((root / '.claude/finish').glob('*.txt')):
        states = collections.Counter(re.match(r'[a-z]*', l.rsplit('|', 1)[-1].strip().lower())[0] for l in f.read_text().splitlines() if '|' in l)
        if states['ask']:
            mine.append(f'answer: `/finish {f.stem}` has {states["ask"]} open question(s)')
        if states['unseen']:
            mine.append(f'review: `/finish {f.stem}` has {states["unseen"]} decision(s) made while you were away (`gaps.py --decided {f.stem}`)')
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
                        '(01-principles.md, Rule freeze)')
    for f in sorted((root / '.claude/merge-pr').glob('*.json'), key=lambda f: (len(f.stem), f.stem)):
        try:
            wt = json.loads(f.read_text()).get('worktree')
        except (ValueError, AttributeError):
            continue
        if wt and Path(wt).is_dir():
            mine.append(f'`/merge-pr {f.stem}`: checked out at {wt}; land or drop it')
    return '\n'.join([f'Role: {r}', 'Waiting on you:' + ('' if mine else ' nothing'), *('- ' + x for x in mine)]
                     + (['Waiting on others:', *('- ' + x for x in others)] if others else []))


def impact(root, terms):
    """The search of the impact table (01-principles.md, Scope Discipline, Impact): per area, the files matching any of
    the regular expressions `terms` (ripgrep syntax): tracked and untracked files git does not ignore, then the work in
    flight: /finish ledgers, /pause handoffs, and of each linked worktree its own ledgers and handoffs and the files it
    changed since it left master (committed, uncommitted or untracked), then the changed lines of open pull requests."""
    terms_ = [x for t in terms for x in ('-e', t)]
    rg = lambda *a, cwd=root: subprocess.run(['rg', '-l', '--hidden', '--no-messages', *terms_, *a],
                                             cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.splitlines()
    if not shutil.which('rg'):
        raise SystemExit('impact needs ripgrep (rg); /setup-check prints its install command')
    areas = collections.defaultdict(list)
    for f in sorted(rg('--glob', '!.git', '.')):
        f = f.removeprefix('./')
        areas[next(a for a, pat in AREAS if re.match(pat, f))].append(f)
    dirs = [d for d in FLIGHT if (root / d).is_dir()]
    flight = rg('--no-ignore', *dirs) if dirs else []
    git = lambda *a, cwd=root: subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True).stdout
    for wt in [l[9:] for l in git('worktree', 'list', '--porcelain').splitlines() if l.startswith('worktree ')][1:]:
        base = git('merge-base', 'master', 'HEAD', cwd=wt).strip() or 'master'
        changed = {f for f in (git('diff', '--name-only', base, cwd=wt) + git('ls-files', '-o', '--exclude-standard', cwd=wt)).splitlines()
                   if f and (Path(wt) / f).is_file()}
        own = [d for d in FLIGHT if (Path(wt) / d).is_dir()]
        found = set(rg('--', *sorted(changed), cwd=wt) if changed else []) | set(rg('--no-ignore', *own, cwd=wt) if own else [])
        flight += [f'{wt}: {f.removeprefix("./")}' for f in sorted(found)]
    out, why = gh(root, 'pr', 'list', '--repo', config(root, 'compprog.repo') or REPO, '--state', 'open', '--limit', str(PR_PAGE), '--json', 'number')
    try:
        prs = json.loads(out or '[]')
    except ValueError:
        prs, why = [], 'gh pr list printed no JSON'
    for n in [x['number'] for x in prs]:
        diff = gh(root, 'pr', 'diff', str(n), '--repo', config(root, 'compprog.repo') or REPO)[0] or ''
        lines = ''.join(l + '\n' for l in diff.splitlines() if l[:1] in '+-')
        flight += [f'pull request #{n}'] if subprocess.run(['rg', '-q', *terms_], input=lines, capture_output=True, text=True).returncode == 0 else []
    lines = [f'| {a} | ' + (', '.join(f'`{f}`' for f in areas[a]) or 'none') + ' |' for a, _ in AREAS]
    lines.insert(len(lines) - 1, '| work in flight | ' + (', '.join(f'`{f}`' for f in flight) or 'none')
                 + (f' (pull requests: SKIP, {why})' if why else '') + ' |')
    return '\n'.join([f'Impact search for {", ".join(terms)}: mark each area changed (its files, or the package that will change '
                      'them) or unchanged.', '', '| Area | Files matching |', '|---|---|', *lines])


def doctor(root=ROOT, fix=False):
    """Cross-check plan, inventories, files and tests; --fix adds include-derived prerequisites and re-renders the
    checklist. Returns (todo lines, fixed lines)."""
    import ast
    data = load(root)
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
    if a.folder not in PREFIX or a.model not in data['models'] or a.size not in ('S', 'M', 'L', 'XL') or a.after and a.after not in pmap:
        raise SystemExit(f'Folder one of {list(PREFIX)}, model one of {list(data["models"])}, size S, M, L or XL, --after a known id')
    taken = [t for t in a.targets if any(t in q['targets'] for q in data['packages'])] + [t for t in a.targets if t not in inv]
    elsewhere = [t for t in a.targets if t.split('/')[0] != a.folder]
    if taken or elsewhere or (a.command and a.targets) or [d for d in a.prerequisites if d not in pmap]:
        raise SystemExit(f'Targets must be inventory rows of the package\'s folder no package owns ({taken + elsewhere}), a step owns none, '
                         'prerequisites must exist')
    used = [q['id'] for q in data['packages']] + data.get('retired', [])  # an id is never reused (02-structure.md, Names)
    number = max([int(i[len(PREFIX[a.folder]):]) for i in used if re.fullmatch(PREFIX[a.folder] + r'\d+', i)], default=0) + 1
    p = {'id': f'{PREFIX[a.folder]}{number:02d}', 'label': a.label, 'folder': a.folder, 'targets': a.targets,
         'support_targets': a.support_targets, 'size': a.size, 'model': a.model, 'status': 'planned',
         'tiers': sorted({inv[t][1] for t in a.targets}, key=TIER_RANK.get), 'prerequisites': list(a.prerequisites),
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
    """Move an entry before or after another; refused when an open package would come before an open prerequisite."""
    data = load(root)
    pl, ids = data['packages'], [p['id'] for p in data['packages']]
    anchor = before or after
    if ident not in ids or anchor not in ids or ident == anchor or bool(before) == bool(after):
        raise SystemExit('Give a known id and exactly one of --before or --after another known id')
    p = pl.pop(ids.index(ident))
    pl.insert([q['id'] for q in pl].index(anchor) + (1 if after else 0), p)
    save(root, data)
    if bad := [e for e in check(root) if e.startswith('Prerequisite after')]:
        pl.remove(p)
        pl.insert(ids.index(ident), p)
        save(root, data)
        raise SystemExit('Not moved:\n  ' + '\n  '.join(bad))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sp = sub.add_parser('show')
    sp.add_argument('id')
    sp.add_argument('--skill', help="fit the brief to the room this skill's `!` line gets after a compaction")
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
    if a.cmd == 'show':
        lines, skill = show(ROOT, a.id).split('\n'), ROOT / '.claude/skills' / (a.skill or '') / 'SKILL.md'
        if a.skill and not skill.is_file():
            raise SystemExit(f'No skill {a.skill!r}')
        print('\n'.join(fit(lines, room_of(skill), f"run `python3 '{PLAN}/plan.py' show {a.id}` for the whole brief before acting on it",
                            lambda line: line.startswith(('WARNING', 'STOP', 'Focus: '))) if a.skill else lines))
        return 0
    if a.cmd in ('status', 'next', 'ready', 'waiting', 'doctor', 'check', 'impact'):
        if a.cmd == 'next':
            ident = resolve(ROOT, 'next')
            print(ident, end='\n' if ident else '')
            return 0 if ident else 1
        if a.cmd == 'doctor':
            print(doctor_text(ROOT, a.fix))
            return bool(doctor(ROOT)[0])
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
        missing = [e for e in a.evidence if not (ROOT / e).exists()]
        if missing:
            raise SystemExit(f'Missing evidence paths: {missing}')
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
    sys.exit(main())
