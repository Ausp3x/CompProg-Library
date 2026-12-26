#!/usr/bin/env python3
"""Facts for /finish: target, ledger, brief, recorded gaps, branch changes, overlap with other worktrees.

Usage: gaps.py [id]. Without an argument the target comes from the package id in the branch or worktree name;
with neither, the target is the branch itself.
gaps.py --reviewed <id> [--wrong] records /package's review (step 10): the blobs of the targets, their tests
and evidence documents (stored in git's object database), the reviewer's report read from standard input, and with --wrong
that the review confirmed a wrong answer or undefined behavior. /finish reuses the report while those files are unchanged,
reviews only their diff since the review otherwise (written to .claude/finish/<key>.since-review.diff), and runs a full
audit only without a record or after --wrong (user decision 2026-11-26).
start(), which /package's brief.py calls, records once per key the files uncommitted when the package
starts (.claude/finish/<key>.start.json, deleted with the ledger), which a package without targets leaves out of its review
while they keep that content: in the main checkout they are other work's (SUP34).
gaps.py --not-done <id> prints the Not Done list of /finish's report (step 9) from the ledger's rows in the four
Not Done states, each starting with its reason tag (01-principles.md, Scope Discipline; user decision 2026-12-11), and refuses with exit 1,
printing them, while a row is open or asked, while the user is away or a decision made meanwhile is unseen (unless the
latest `away` row's gap ends `; may land`: the user allowed landing meanwhile, user decision 2026-12-22), and while a
`declined` row lacks the decision's date, a `waiting` row its reset time or its command in backticks, a `blocked` row the
hook or rule, or a `filed` row names no package whose open follow-up it quotes (.claude/hooks/report.py): the landing check.
gaps.py --decided <id> prints the Decided Alone list from the rows `alone` and `unseen`.
Ledger states for the user's absence (01-principles.md, Scope Discipline, Away): a row
`<id> | decision | - | left <date time>[; may land] | user | away` records that the user left (and allowed landing); on their return its gap gains `; back <date time>` and its state becomes `back`. A decision
made without the user is `alone`, its gap holding the decision and its alternatives; one made while the user is away is
`unseen` until the user has seen it, then `alone`.

The facts go in full to .claude/finish/<key>.facts.txt; the printed copy, which /finish's SKILL.md inlines, holds the target,
the ledger's open rows and then whole sections in order of need until the room the skill leaves in the 5,000 tokens Claude
Code re-attaches after a compaction runs out (SUP33; plan.room_of). A ledger line that is not an `id | defect or decision | file:line |
gap | source | state` row is reported as stray: experiments go one row per attempt to .claude/finish/<key>.lab.tsv. An open
row over LONG characters is reported too: a row holds one line of state, and the hook that re-injects the open rows after
a compaction cuts what does not fit (user decision 2026-12-02).
"""
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / d) for d in ('00-Guidelines/13-Plan', '.claude/hooks')]
import plan  # noqa: E402
import report  # noqa: E402
from worktree import uncommitted  # noqa: E402

LIMIT_HEADING = re.compile(r'^#+ .*\b(limit|handoff|open|gap|omission|todo|remaining|known)', re.I)
DEFERRAL = re.compile(r'left out|not adopted|omit|out of scope|defer|not implemented|not fetched|later|filed', re.I)
DECIDED = re.compile(r'by the user|user (decision|decided|chose|asked)', re.I)
SETTLED = ('Recorded Decisions', 'Kept by the Sweep', 'Conventions')
TABLE_RULE = re.compile(r'^\|[\s|:-]+\|?$')
UNDECIDED = re.compile(r'\b(not tried|untried|unmeasured|not measured|never measured|not re-?measured|deferred|until a benchmark|to be measured)\b', re.I)
MARKER = re.compile(r'(#|//|<!--|^\s*([-*]\s*)?)\s*(TODO|FIXME|XXX)\b')
ROW_ID = re.compile(r'[A-Za-z0-9][\w.-]*')
STATES = ('open', 'ask', 'waiting', 'away', 'unseen', 'fixed', 'answered', 'alone', 'back', 'declined', 'filed', 'blocked')  # SKILL.md, Ledger
SHOWN = STATES[:5]  # the rows the facts and the compaction hook show: open work and the user's absence
NOT_DONE = {'declined': 'asked', 'waiting': 'waits', 'filed': 'follow-up on', 'blocked': 'blocked'}  # state: tag (report.py)
LINES = 12  # printed lines per section; the facts file holds up to 400, and every recorded limit


def row(line):
    """The state of a well-formed ledger row (SKILL.md, Ledger), else None."""
    f = [x.strip() for x in line.split('|')]
    state = (re.match(r'[A-Za-z]*', f[5])[0].lower() if len(f) == 6 else '')  # `open:` and `fixed.` read as their word
    ok = len(f) == 6 and ROW_ID.fullmatch(f[0]) and f[1] in ('defect', 'decision') and all(f) and state in STATES
    return state if ok else None


def ledger_rows(text):
    """(open rows, closed rows, numbers of stray lines) of a ledger's text; blank lines are neither."""
    opened, closed, stray = [], [], []
    for i, line in enumerate(text.splitlines(), 1):
        if (state := row(line)) is None:
            stray += [i] * bool(line.strip())
        else:
            (opened if state in SHOWN else closed).append(line.strip())
    return opened, closed, stray


LONG = 600  # characters of an open ledger row


def ledger_lines(ledger, root):
    """The ledger section: open rows, the count of closed ones, and a warning naming stray lines."""
    if not ledger.is_file():
        return ['(none: start at step 1)']
    opened, closed, stray = ledger_rows(ledger.read_text(errors='replace'))
    out = []  # the warning and the count first: open rows fill whatever room is left
    if stray:
        shown = ', '.join(map(str, stray[:10])) + (' ...' if len(stray) > 10 else '')
        out.append(f'WARNING {len(stray)} stray line(s) in {ledger.relative_to(root)} (lines {shown}): keep only rows; move each '
                   f'experiment to {ledger.with_suffix(".lab.tsv").relative_to(root)} as one row per attempt (SKILL.md, Ledger)')
    if long := [row.split(' | ')[0] for row in opened if len(row) > LONG]:
        out.append(f'WARNING {len(long)} open row(s) over {LONG} characters ({", ".join(long[:10])}{" ..." if len(long) > 10 else ""}): keep one line '
                   f'of state in each and move the rest to {ledger.with_suffix(".lab.tsv").relative_to(root)} (SKILL.md, Ledger)')
    out.append(f'{len(closed)} closed rows not shown')
    return out + (opened or ['(no open rows)'])


RESET = re.compile(r'\b\d{4}-\d\d-\d\d\b|\b\d{1,2}:\d\d\b|\b(reset|resets|ends|finishes|completes)\b|\bin \d+ ?(s|min|minutes?|h|hours?|days?)\b', re.I)


def ledger_fields(ledger):
    """(state, fields) of each well-formed row of a ledger file, in order."""
    return [(state, [x.strip() for x in line.split('|')]) for line in ledger.read_text(errors='replace').splitlines() if (state := row(line))]


def tagged(state, f, packages):
    """(a Not Done row as an item of the report, why it does not show its reason or ''): the tag, the gap, the source, what
    the state says beside its word and the row's id, held to report.py's rule. A filed row names a package (its id) whose
    open follow-up it quotes or repeats, or that its gap repeats; a waiting row also says when it resets (a date, a time,
    `resets`, `in 3 h`)."""
    text, tag, gap, more = ' | '.join(f[1:]), NOT_DONE[state], f[3], f[5][len(state):].strip(' :.')
    if state == 'filed':
        if not (hit := report.followup(text, packages, [gap])):
            return '', 'names no package with an open follow-up it quotes (plan.py follow-up <id> \'<text>\')'
        tag, more = f'{tag} {hit[0]}', '' if report.flat(hit[1]) == report.flat(gap) else f'"{hit[1]}"'
        gap = gap if more else f'"{hit[1]}"'
    if state == 'waiting' and not RESET.search(text):
        return '', 'gives no reset time'
    item = f'{tag}: {gap} ({"; ".join(filter(None, (f[4], more)))}) [{f[0]}]'
    why = report.untagged(item, packages)
    return item, why and f'{why} in its gap, source or state' or ('' if report.items(f'Not Done\n- {item}') == [item] else 'holds a Not Done label')


def not_done(ledger, packages=()):
    """/finish step 9 and the landing check: (exit status, lines) of the report's Not Done list, or of the refusal naming
    the rows still open or asked, the user's absence and unseen decisions, or the Not Done rows without their reason."""
    if not ledger.is_file():
        return 1, [f'REFUSED: no ledger {ledger.name}: step 2 writes it']
    rows = ledger_fields(ledger)
    line = lambda f: ' | '.join(f)
    if pending := [line(f) for state, f in rows if state in STATES[:2]]:
        return 1, [f'REFUSED: {len(pending)} row(s) still open or asked: fix or ask each (steps 3 to 5) before the report', *pending]
    may_land = [f[3].endswith('; may land') for state, f in rows if state == 'away'][-1:] == [True]  # the latest absence decides
    if not may_land and (away := [line(f) for state, f in rows if state in ('away', 'unseen')]):
        return 1, ['REFUSED: the user is away, or has not seen the decisions made meanwhile: on their return record it (`back`), walk '
                   'them through `gaps.py --decided` and mark each seen (`alone`); nothing lands before, unless the `away` row\'s gap ends '
                   '`; may land` (01-principles.md, Scope Discipline, Away)', *away]
    items = [(f, *tagged(state, f, packages)) for state, f in rows if state in NOT_DONE]
    if bad := [f'{line(f)}  <- {why}' for f, _, why in items if why]:
        return 1, [f'REFUSED: {len(bad)} Not Done row(s) without their proof (01-principles.md, Scope Discipline)', *bad]
    return 0, ['Not Done', *([f'- {item}' for _, item, _ in items] or ['none'])]


def decided(ledger):
    """The report's Decided Alone list: each `alone` or `unseen` row's decision with its alternatives (the gap) and source."""
    rows = ledger_fields(ledger) if ledger.is_file() else []
    items = [f'- {f[3]} ({f[4]}) [{f[0]}]' + (' (decided while the user was away, not yet seen)' if state == 'unseen' else '')
             for state, f in rows if state in ('alone', 'unseen')]
    return ['Decided Alone', *(items or ['none'])]


def git(*args, cwd, raw=False):
    out = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True).stdout
    return out if raw else out.rstrip()  # porcelain lines start with a space


def plan_data(root):
    return plan.load(root)['packages']


def target(root, arg='', data=None, block=None):
    """(key, package, warning): the package id in arg (`next`: the one `plan.py next` prints, from the plan and blocks of
    a gate already run, if given), else in the branch and worktree names; with neither, the key is the branch."""
    ids = {p['id']: p for p in plan_data(root)}
    arg = plan.resolve(root, arg.strip(), data, block) or arg if arg.strip() == 'next' else arg
    branch = git('branch', '--show-current', cwd=root)
    find = lambda *names: next((ids[t] for n in names for t in map(str.upper, re.split(r'[^A-Za-z0-9]+', n)) if t in ids), None)  # whole tokens
    pkg = find(arg)
    warning = f'no package id in "{arg}": the branch and worktree names decide' if arg and not pkg else ''
    pkg = pkg or find(branch, root.name)
    return (pkg['id'] if pkg else re.sub(r'[^\w.-]', '_', branch or 'detached')), pkg, warning


SECTIONS = []  # (title, lines) in the order main() adds them


def section(title, lines, cap=400):
    SECTIONS.append((title, (lines[:cap] + [f'... {len(lines) - cap} more'] if len(lines) > cap else lines) or ['(none)']))


ORDER = ('Ledger', 'Review record', 'Undecided limits', 'Follow-ups', 'Sources', 'Optimization records', 'Coverage records', 'Rule changes',
         'Name collisions', 'Agent-made', 'Open sweep', 'Recorded limits', 'Comparison record', 'Packages filed', 'TODO markers', 'Branch and',
         'Other worktrees', 'Brief')  # most needed first


def emit(head, key, root):
    """Write every section to the facts file and print head, then sections by ORDER within the room SKILL.md leaves."""
    facts = root / '.claude/finish' / f'{key}.facts.txt'
    full = '\n'.join(head + [f'\n### {t}\n' + '\n'.join(lines) for t, lines in SECTIONS]) + '\n'
    try:
        facts.parent.mkdir(parents=True, exist_ok=True)
        facts.write_text(full)
        where = str(facts.relative_to(root))
    except OSError as e:
        where = f'not written ({e.strerror})'
    room = plan.room_of(Path(__file__).with_name('SKILL.md'))
    cost = lambda item: sum(map(plan.cost, item.split('\n')))  # an item of several lines pays each line's floor
    rank = lambda t: next((i for i, p in enumerate(ORDER) if t[0].startswith(p)), len(ORDER))
    out = [*head, f'Full facts: {where} ({len(full)} characters); read it at step 1 when sections below are cut or not printed.']
    head_skip, ordered = '\n### Not printed (in the facts file)\n', sorted(SECTIONS, key=rank)
    left, skipped = room - sum(map(cost, out)), []
    for k, (title, lines) in enumerate(ordered):
        # kept back: the Not printed block naming every section not yet placed, in case none of them fits
        reserve = len(head_skip) + sum(map(cost, [*skipped, *(t for t, _ in ordered[k + 1:])])) + 1
        block = [f'\n### {title}']
        for line in lines if title.startswith('Ledger') else lines[:LINES]:  # open rows: as many as fit
            if left - reserve - sum(map(cost, block)) - cost(line) - 59 < 0:
                break
            block.append(line)
        if len(block) == 1:
            skipped.append(title)
            continue
        if len(block) - 1 < len(lines):
            block.append(f'... {len(lines) - len(block) + 1} more in the facts file')
        out += block
        left -= sum(map(cost, block))
    if skipped:
        out.append(head_skip + '\n'.join(skipped))  # one per line: titles hold semicolons
    print('\n'.join(out))


def limits(doc, root):
    """Each heading LIMIT_HEADING matches as `path:line: heading`, then every non-blank line of its section in full, up to
    the next heading of its level or above: /finish step 9 lists each recorded limit (user decision 2026-11-24)."""
    if not doc.is_file():
        return []
    out, level = [], 0
    for i, line in enumerate(doc.read_text(errors='replace').splitlines(), 1):
        if (m := re.match(r'(#+) ', line)) and level and len(m[1]) <= level:
            level = 0
        if m and not level and LIMIT_HEADING.match(line):
            level = len(m[1])
            out.append(f'{doc.relative_to(root)}:{i}: {line.strip()[:160]}')
        elif level and line.strip():
            out.append(line.rstrip())
    return out


def grep(path, pattern, root, keep=lambda line: True):
    if not path.is_file():
        return []
    return [f'{path.relative_to(root)}:{i}: {line.strip()[:160]}'
            for i, line in enumerate(path.read_text(errors='replace').splitlines(), 1) if pattern.search(line) and keep(line)]


def omissions(path, root, keep):
    """What a folder's notes leave out for the package without a user decision. Under `## Left Out` (02-structure.md, Other Documents) these are
    the items below `**Left Out:**` when the item, the `###` heading above or the text between that heading and its first list names the
    package, and the sub-items that name it alone, unless the item or that text, which holds for every item, names the decision. Outside
    those lists, and in notes not yet in that shape, they are the lines DEFERRAL matches."""
    if not path.is_file():
        return []
    out, inside, named, decided, items, listed, whole, item = [], False, False, False, False, False, False, False
    for i, line in enumerate(path.read_text(errors='replace').splitlines(), 1):
        if re.match(r'##? ', line):
            inside = line.strip() == '## Left Out'
            named = decided = items = listed = False
        elif inside and line.startswith('### '):
            named, decided, items, listed = keep(line), False, False, False
        elif inside and (m := re.match(r'\*\*(Added|Left Out|Kept):\*\*', line)):
            items, listed, whole = m[1] == 'Left Out', True, bool(DECIDED.search(line))
        elif inside and not listed:
            named, decided = named or keep(line), decided or bool(DECIDED.search(line))
        if inside and listed and (m := re.match(r'(\s*)[-*] ', line)):
            if m[1]:
                hit = items and not (decided or whole or item) and keep(line)  # item: the one above is reported or decided
            else:
                hit = items and not (decided or whole) and (named or keep(line))
                item = hit or bool(DECIDED.search(line))
        else:
            hit = DEFERRAL.search(line) and keep(line) and not (inside and line.startswith('#'))
        if hit and not DECIDED.search(line):
            out.append(f'{path.relative_to(root)}:{i}: {line.strip()[:160]}')
    return out


def sweep_rows(path, pkg, root, keep):
    """Lines about the package outside the settled sections of a sweep ledger: its own section in full, and the lines
    `keep` ties to it in a section it shares with other packages (`## GE05/GE27/GE44 — ...`, one package before
    2026-12-14) or elsewhere naming it."""
    if not path.is_file():
        return []
    res, own, shared, settled = [], False, False, False
    named = re.compile(rf'\b{pkg["id"]}\b')
    lines = path.read_text(errors='replace').splitlines() + ['']
    for i, line in enumerate(lines[:-1], 1):
        if line.startswith('## '):
            ids = re.match(r'[\w/]*', line[3:])[0].split('/')
            own, shared, settled = ids == [pkg['id']], pkg['id'] in ids and len(ids) > 1, line[3:].startswith(SETTLED)
        elif (line.strip(' |-:') and not TABLE_RULE.match(lines[i])  # skip table rules and header rows
              and not settled and (own or (shared or named.search(line)) and keep(line))):
            res.append(f'{path.relative_to(root)}:{i}: {line.strip()[:160]}')
    return res


def evidence_doc(target_path):
    folder, name = target_path.split('/', 1)
    return f'{folder}/Docs/{Path(name).stem}.md'


BOOKKEEPING = ('01-prompts.md', '00-Guidelines/13-Plan/packages.json', '00-Guidelines/13-Plan/finish-log.tsv')  # plan.py rewrites these after the review (/package step 11)


def review_paths(root, key, pkg):
    """The files a package review covers: targets, their tests and evidence documents. A package without targets (a support
    package or a step) covers the package's evidence and every file changed on the branch or uncommitted instead, the plan files and
    the run's own records aside, so a later edit reopens the review (user decision 2026-11-23), and of the uncommitted
    ones only those absent from the start record or changed since (SUP34)."""
    targets = pkg['targets'] + pkg['support_targets']
    docs = {evidence_doc(t) for t in targets} | (set() if targets else set(pkg['evidence']))
    tests = {x for t in targets if re.fullmatch(r'\d\d-[^/]+/[^/]+', t) for x in plan.tests_for(root, t)}
    changed = set()
    if not targets:
        if git('rev-parse', '--verify', '--quiet', 'master', cwd=root):
            changed |= set(git('diff', '--name-only', '-z', 'master...HEAD', cwd=root, raw=True).split('\0'))
        work = sorted(p for _, p in uncommitted(root) if (root / p).is_file())
        try:
            before = dict(json.loads((root / '.claude/finish' / f'{key}.start.json').read_text())['files'])
        except (OSError, ValueError, KeyError, TypeError):
            before = {}
        now = blobs(root, [p for p in work if p in before])
        changed |= {p for p in work if p not in before or now[p] != before[p]}
        changed = {p for p in changed if p and p not in BOOKKEEPING and not p.startswith(('.claude/finish/', '.claude/pause/'))}
    return sorted(f for f in {*targets, *docs, *tests, *changed} if (root / f).is_file())


def start(root, arg):
    """Record once per key the files uncommitted when a package starts, with their blobs."""
    key, pkg, _ = target(root, arg)
    record = root / '.claude/finish' / f'{key}.start.json'
    if pkg and not record.exists():  # once per key: a resumed /package keeps the first record
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps({'files': blobs(root, sorted(p for _, p in uncommitted(root) if (root / p).is_file()))}, indent=1))


def blobs(root, paths, store=False):
    """{path: blob} of paths as they are now; store writes the blobs to git's object database, so a later diff finds them."""
    return dict(zip(paths, git('hash-object', *(['-w'] if store else []), '--', *paths, cwd=root).split())) if paths else {}


COMPARISON = re.compile(r'Comparison: (\d{4}-\d\d-\d\d), rig (.+?) ([0-9a-f]{12}), base ([0-9a-f]{12}), headers (.*?), ((?:\S+ [\d.]+, )+)CPU'
                        r'(?:[^\n]*?, \d+ passes(?: and one more over \d+ rows)?, (only the rows [^\n]*?), \d+ rows, \d+ losing)?')


def comparison(doc, root):
    """The newest `Comparison:` line of 06-compare.py in an evidence document against the current rig, Core headers and
    deciding compiler, the first it lists (05-testing.md, Stale Evidence; user decision 2026-11-26): one line saying it is
    current, or what changed, and that it is not the full gate when its run timed only some rows (--since, --filter) and
    does not rest on one. A Core header whose `Machine code` line proves it identical to the blob timed (plan.alike) counts
    as unchanged (05-testing.md, Benchmarks). A gate on the changed rows rests on the line before it when its base commit holds the headers
    that line timed, so a chain of such gates back to a full gate keeps the record current (05-testing.md, Gate Loop)."""
    name = doc.relative_to(root)
    found = COMPARISON.findall(doc.read_text(errors='replace')) if doc.is_file() else []
    if not found:
        return f'{name}: no Comparison line (96-Local Testing/06-compare.py)'
    date, rig, rig_blob, _, headers, compilers, only = found[-1]
    blob = lambda path: git('hash-object', '--', str(path), cwd=root)[:12] if path.is_file() else 'missing'
    doc_of = lambda h: (d := root / evidence_doc(f'01-Core/{h}')).is_file() and d.read_text(errors='replace') or ''
    changed = [f'{label} changed' for label, path, old in [('the rig', root / rig, rig_blob), *((h, root / '01-Core' / h, b) for h, b in re.findall(r'(\S+) ([0-9a-f]{12})', headers))]
               if blob(path) != old and (label == 'the rig' or blob(path) not in plan.alike(doc_of(label), {old}, ('identical',)))]
    for exe, version in re.findall(r'(\S+) ([\d.]+), ', compilers)[:1]:
        now = subprocess.run([exe, '-dumpfullversion'], capture_output=True, text=True).stdout.strip() if shutil.which(exe) else 'not installed'
        if now != version:
            changed.append(f'{exe} {version} is now {now}')
    k, chain = len(found) - 1, []
    at = lambda base, h: git('rev-parse', '--verify', '--quiet', f'{base}:01-Core/{h}', cwd=root)[:12]
    while k and found[k][6] and all(at(found[k][3], h) == b for h, b in re.findall(r'(\S+) ([0-9a-f]{12})', found[k - 1][4])):
        chain.append(found[k - 1][0])
        k -= 1
    gate = (f'; NOT THE FULL GATE ({found[k][6]}): run 06-compare.py run --gate without --since and --filter' if found[k][6]
            else f'; rows changed since the full gate of {chain[-1]} timed again' if chain else '')
    return f'{name}: comparison of {date} ' + ('is current' if not changed else 'is STALE, rerun it: ' + ', '.join(changed)) + gate


LIBRARY = re.compile(r'0[1-8]-[^/]+/(?!99[89]-)\d{2,3}-[^/]+\.(?:hpp|py)')  # a library header or module or a Lite form
COVERAGE = re.compile(r'Coverage run \((\d{4}-\d\d-\d\d), (header|module|lite) blob `([0-9a-f]{12})`')


def coverage(root, headers):
    """For each library header or module the work changed (05-testing.md, Coverage): its evidence document's `Coverage
    run` line naming the header's current blob; one line per record missing or stale. No `Mutation sample` line is needed
    (05-testing.md, Mutation Testing; user decision 2026-12-21). A Lite form's record is the `lite blob` line of its
    header's document, made by its header's stage. A `Machine code` line naming the current blob of the header, or of the
    Lite form (06-compare.py same: identical, or printing only), stands for it when its base blob has one (plan.alike;
    05-testing.md, Coverage; user decisions 2026-12-18, 2026-12-20, 2026-12-23), and an identical one also when its base blob is the one
    the branch started from on master and the text differs from it only in `class` read as `typename` and in whitespace: that change
    needs no run, with or without an older record (user decision 2026-12-24)."""
    out, start = [], git('merge-base', 'master', 'HEAD', cwd=root)
    for h in headers:
        header = re.sub(r'_lite(?=\.(?:hpp|py)$)', '', h)
        doc, now, lite = root / evidence_doc(header), git('hash-object', '--', h, cwd=root)[:12], header != h
        text = doc.read_text(errors='replace') if doc.is_file() else ''
        stem = Path(header).stem
        blobs = {b: d for d, k, b in COVERAGE.findall(text) if (k == 'lite') == lite}
        kind, landed = 'lite' if lite else 'header', start and git('rev-parse', '--verify', '--quiet', f'{start}:{h}', cwd=root)[:12]
        if landed and plan.spelling(git('show', f'{start}:{h}', cwd=root)) != plan.spelling((root / h).read_text(errors='replace')):
            landed = ''
        if now not in plan.alike(text, blobs, kind=kind) | (plan.alike(text, {landed}, ('identical',), kind) if landed else set()):
            out.append(f'{h}: ' + (f'the coverage run of {max(blobs.values())} names another blob' if blobs else 'no Coverage run line')
                       + f' ({"lite" if lite else "header"} blob now {now}): run 96-Local Testing/07-checks.py --headers \'{h}\' --only \'{stem} coverage\' and record it')
    return out


def leaders(root, target):
    """Whether a Core full header has a Library Checker problem (05-testing.md, Benchmarks, Judge Leaders): a judge source of
    97-Online Testing/src that names the header and Library Checker, or a Library Checker heading in its evidence."""
    name, doc = Path(target).name, root / evidence_doc(target)
    src = [f for f in (root / '97-Online Testing/src').rglob('*') if f.is_file()] if (root / '97-Online Testing/src').is_dir() else []
    return (any(name in (t := f.read_text(errors='replace')) and 'judge.yosupo.jp' in t for f in src)
            or doc.is_file() and bool(re.search(r'^#+ .*Library Checker', doc.read_text(errors='replace'), re.M)))


def optimization(root, targets):
    """The Core full records of the targets (05-testing.md, Benchmarks): undecided wording, the candidates table, the
    `Rounds: <n>` line and, with a Library Checker problem, the `### Optimality Gap` section of /speed-sweep scout."""
    out = []
    for t in targets:
        doc = root / evidence_doc(t)
        text = doc.read_text(errors='replace') if doc.is_file() else ''
        out += grep(doc, UNDECIDED, root)
        out += [f'{doc.relative_to(root)}: no "{what}"{why}' for what, there, why in (
            ('### Optimization Candidates', '\n### Optimization Candidates\n' in text, ' table'),
            ('Rounds: <n>', bool(re.search(r'^Rounds: \d+', text, re.M)), ' line under ## Benchmarks (05-testing.md, Rounds)'),
            ('### Optimality Gap', '\n### Optimality Gap\n' in text or not leaders(root, t),
             f' section, though {Path(t).name} has a Library Checker problem: run /speed-sweep scout first'))
            if doc.is_file() and not there]
    return out


RULES = re.compile(r'00-Guidelines/0[^/]*\.md|CLAUDE\.md|\.claude/(?!finish/|pause/).+')  # 01-principles.md, Rule freeze


def rule_changes(root, changed, key):
    """Each rule file the work changed (guidelines 0*.md, CLAUDE.md, .claude/ but the ledgers and handoffs) that no entry
    of 00-Guidelines/10-decisions.md dated within the work's span names beside a user decision, unless /reflect ran in
    that span (a process batch; 01-principles.md, Rule freeze). The span starts at the earlier of the package's start record
    (start(), written once) and its first commit on the branch, else today: on master the work has no commit of its own."""
    rules = [f for f in changed if RULES.fullmatch(f)]
    if not rules:
        return []
    today, begun = datetime.date.today().isoformat(), root / '.claude/finish' / f'{key}.start.json'
    first = git('log', '--reverse', '--format=%cs', 'master..HEAD', cwd=root).split('\n')[0] if git('rev-parse', '--verify', '--quiet', 'master', cwd=root) else ''
    start = min(filter(None, (first, begun.is_file() and datetime.date.fromtimestamp(begun.stat().st_mtime).isoformat())), default=today)
    reflect = plan.reflect_time(root)
    if reflect and start <= datetime.date.fromtimestamp(reflect).isoformat():
        return []
    log = root / '00-Guidelines/10-decisions.md'
    entries = re.split(r'^## ', log.read_text(errors='replace'), flags=re.M)[1:] if log.is_file() else []
    dated = [e for e in entries if (d := re.search(r'\d{4}-\d\d-\d\d', e.split('\n')[0])) and start <= d[0] <= today and DECIDED.search(e)]

    def names(f):
        parts = f.split('/')
        if f.startswith('.claude/skills/') and parts[-1] == 'SKILL.md':
            return [f'/{parts[2]}', f'{parts[2]}/SKILL.md']
        return [parts[-1]] + ([f'@{Path(f).stem}'] if f.startswith('.claude/agents/') else [])
    return [f'{f}: no entry of 00-Guidelines/10-decisions.md dated {start} to {today} names it with a user decision'
            for f in rules if not any(n in e for e in dated for n in names(f))]


def collisions(root, targets):
    """The validator's name_collisions (02-structure.md, Operation Names) that name a target row, from its report cached in
    .claude/finish/name-collisions.json while the inventories and the validator's scripts are unchanged; None without
    the validator."""
    script = root / '96-Local Testing/03-consistency.py'
    if not script.is_file():
        return None
    inputs = sorted(root.glob('0[1-8]-*/00-index.md')) + sorted((root / '96-Local Testing').glob('*.py')) + sorted((root / '09-Contest Testing').glob('*.py'))
    key = hashlib.sha256(b''.join(f.read_bytes() for f in inputs)).hexdigest()
    cache = root / '.claude/finish/name-collisions.json'
    try:
        found = json.loads(cache.read_text())
        found = found['collisions'] if found['key'] == key and isinstance(found['collisions'], list) else None
    except (OSError, ValueError, KeyError, TypeError):
        found = None
    if found is None:
        out = subprocess.run([sys.executable, str(script), '--lists'], cwd=root, capture_output=True, text=True).stdout
        try:
            found = json.loads(out[out.index('{'):])['name_collisions']
            if not isinstance(found, list):
                raise ValueError(found)
        except (ValueError, KeyError):
            return ['the validator printed no name_collisions report: run 96-Local Testing/03-consistency.py --again']
        cache.parent.mkdir(parents=True, exist_ok=True)
        part = cache.with_name(f'{cache.name}.{os.getpid()}')
        part.write_text(json.dumps({'key': key, 'collisions': found}))
        part.replace(cache)
    return [c for c in found if set(c.split(': ', 1)[-1].split(', ')) & set(targets)]


def since(root, path, old, new):
    """The diff of path from its reviewed blob old to its blob new (None: absent then or now); a blob git no longer has
    gives the whole file."""
    have = lambda b: b and subprocess.run(['git', 'cat-file', '-e', b], cwd=root, capture_output=True).returncode == 0
    if have(old) and have(new):
        body = git('diff', '--no-color', old, new, cwd=root, raw=True).split('\n')  # four header lines name blobs, not files
        return f'=== {path}\n' + '\n'.join(body[4:])
    if not new:
        return f'=== {path}: deleted since the review\n'
    return f'=== {path}: ' + ('new since the review' if not old else 'its reviewed blob is gone, so the whole file') + '\n'


def main():
    root = Path(git('rev-parse', '--show-toplevel', cwd='.'))
    if sys.argv[1:2] in (['--not-done'], ['--decided']):
        ledger = root / '.claude/finish' / f'{target(root, sys.argv[2] if len(sys.argv) > 2 else "")[0]}.txt'
        status, lines = not_done(ledger, plan_data(root)) if sys.argv[1] == '--not-done' else (0, decided(ledger))
        print(*lines, sep='\n')
        raise SystemExit(status)
    if sys.argv[1:2] == ['--reviewed']:
        key, pkg, _ = target(root, sys.argv[2] if len(sys.argv) > 2 else '')
        if not pkg:
            raise SystemExit('gaps.py --reviewed: no package id')
        files = blobs(root, review_paths(root, key, pkg), store=True)
        record = root / '.claude/finish' / f'{key}.review.json'
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps({'files': files, 'wrong': '--wrong' in sys.argv[3:],
                                      'report': '' if sys.stdin.isatty() else sys.stdin.read().strip()}, indent=1))
        print(f'review of {key} recorded: {len(files)} files, {record.relative_to(root)}')
        return
    worktrees = [l.split(' ', 1)[1] for l in git('worktree', 'list', '--porcelain', cwd=root).splitlines() if l.startswith('worktree ')]
    branch = git('branch', '--show-current', cwd=root)
    packages = plan_data(root)
    arg, role, data = sys.argv[1] if len(sys.argv) > 1 else '', plan.role(root), plan.load(root)
    gated = plan.gate(root, data) if role == 'contributor' or arg.strip() == 'next' else None  # the claims looked up once
    key, pkg, warning = target(root, arg, data, gated and gated[4])
    has_master = bool(git('rev-parse', '--verify', '--quiet', 'master', cwd=root))
    position = (f'{git("rev-list", "--count", "master..HEAD", cwd=root)} ahead, {git("rev-list", "--count", "HEAD..master", cwd=root)} behind master'
                if has_master else 'NO local master branch: branch changes and landing unavailable')
    head = [f'### Target\nkey {key} | package {pkg["id"] + " (" + pkg["status"] + ")" if pkg else "none: the branch changes are the scope"}'
          f' | branch {branch or "(detached)"} | {"worktree " + str(root) if Path(worktrees[0]) != root else "main checkout"}'
          f' | {position}' + (f'\nWARNING {warning}' if warning else '')]
    if role == 'maintainer':
        head.append('role maintainer: step 7 lands on master')
    else:
        _, me, cl, _, _ = gated
        fu = f'FU{datetime.date.today():%y%m%d}' if pkg and pkg['status'] == 'verified' and plan.followups(pkg) else None
        claim = plan.claim_branch(pkg, fu, branch, cl, me) if pkg else branch
        own = cl.get(pkg['id']) if pkg else None
        head.append(f'role contributor: step 7 commits on branch {claim or "(detached)"} and stops before landing; repository '
              f'{plan.config(root, "compprog.repo") or plan.REPO}; '
              + (f'pull request #{own[2]}; ' if own and own[0].lower() == me.lower() else '')
              + 'mark the pull request ready once verified')
    committed = git('diff', '--name-only', '-z', 'master...HEAD', cwd=root, raw=True).split('\0') if has_master else []
    work = uncommitted(root)
    changed = sorted({p for p in committed if p} | {p for _, p in work})
    ledger = root / '.claude/finish' / f'{key}.txt'
    section(f'Ledger {ledger.relative_to(root)} (open rows)', ledger_lines(ledger, root))

    if pkg:
        brief = subprocess.run([sys.executable, str(root / '00-Guidelines/13-Plan/plan.py'), 'show', key],
                               cwd=root, capture_output=True, text=True).stdout.strip()
        section('Brief', brief.splitlines())
        head += [line for k, line in enumerate(brief.splitlines()) if not k or re.match(r'(WARNING|STOP)\b', line)]  # step 1 acts on these
        targets = pkg['targets'] + pkg['support_targets']
        docs = sorted({root / evidence_doc(t) for t in targets} | (set() if targets else {root / d for d in pkg['evidence']}))
        bare = {re.sub(r'^\d+-', '', Path(t).stem).lower() for t in targets}
        names = bare | {n.replace('_', '') for n in bare}  # file stems and struct names, any case
        tiny = [re.escape(n) for n in names if len(n) <= 3]  # `io`, `dp`: whole words only
        short = re.compile(r'\b(' + '|'.join(tiny) + r')\b', re.I) if tiny else None
        mentions = lambda line, extra: (any(n in line.lower() for n in names if len(n) > 3) or bool(short and short.search(line)) or extra in line)
        notes = sorted({root / t.split('/', 1)[0] / 'Docs/00-notes.md' for t in targets})
        found = [line for d in docs for line in limits(d, root)]
        section('Recorded limits (evidence headings)', found, max(len(found), 1))
        handed = plan.open_ids(packages)
        section('Undecided limits (no `user decision <date>` or open `follow-up on <id>`: fix, move to Contracts or ask; plan.py set verified refuses them)',
                [plan.limit_line(d.relative_to(root), i, t, handed) for d in docs for i, t in plan.undecided(d, handed)])
        fu = plan.followups(pkg)
        section(f'Follow-ups of {pkg["id"]} (close each one done: plan.py follow-up {pkg["id"]} --done <n>)',
                [f'{i}. {x}' for i, x in enumerate(fu, 1)])
        section('Agent-made omissions and deferrals (notes lines without a user decision)',
                [hit for f in notes for hit in omissions(f, root, lambda line: mentions(line, pkg['id']))])
        record = root / '.claude/finish' / f'{key}.review.json'
        if record.is_file():  # /finish step 2: one full review per package (user decisions 2026-11-17, 2026-11-26)
            data, now = json.loads(record.read_text()), blobs(root, review_paths(root, key, pkg), store=True)
            moved = sorted(f for f in {*now, *data['files']} if now.get(f) != data['files'].get(f))
            if data.get('wrong'):
                lines = ['the review found a wrong answer or undefined behavior: step 2 runs the full audit']
            elif moved:
                diff = root / '.claude/finish' / f'{key}.since-review.diff'
                diff.write_text(''.join(since(root, f, data['files'].get(f), now.get(f)) for f in moved))
                lines = [f'changed since the review: step 2 reviews only these changes, in {diff.relative_to(root)}:', *moved]
            else:
                lines = ['covers the current files: step 2 reuses this report and starts no audit', *data['report'].splitlines()]
            section("Review record (/package step 10)", lines, 200)
        else:
            section("Review record (/package step 10)", ['none: step 2 runs the full audit'])
        full = sorted({t for t in targets if plan.core_full(t)})
        if full:  # 05-testing.md, Benchmarks, Rounds: an open candidate is filed as a follow-up
            section('Optimization records (Core full evidence: candidates, Rounds, Optimality Gap)', optimization(root, full))
            section('Comparison record (05-testing.md, Stale Evidence)', [comparison(root / d, root) for d in sorted({evidence_doc(t) for t in full})])
        if (found := collisions(root, targets)) is not None:
            section('Name collisions naming a target row (02-structure.md, Operation Names: settle each in /package step 10)', found)
        section(f'Packages filed by {pkg["id"]}', [f'{p["id"]} ({p["status"]}): {p["label"]}' for p in packages
                                                   if re.search(rf'Filed by {pkg["id"]}\b', p['note'] or '')])
        sweeps = root / '00-Guidelines/23-Sweep Ledgers'
        prefixes = {int(m.group(1)) for t in targets for m in [re.match(r'(\d+)', Path(t).name)] if m}
        mine = lambda line: mentions(line, key) or bool(plan.row_refs(line) & prefixes)
        section('Open sweep ledger rows', [hit for f in ('duplicates.md', 'omissions.md') for hit in sweep_rows(sweeps / f, pkg, root, mine)])

    section('Branch and uncommitted changes', (git('diff', '--name-status', 'master...HEAD', cwd=root).splitlines() if has_master else [])
            + [f'uncommitted {code} {path}' for code, path in work], 60)
    section('Coverage records of changed headers (05-testing.md, Coverage)',
            coverage(root, [f for f in changed if LIBRARY.fullmatch(f) and (root / f).is_file()]))
    section('Rule changes without a user decision (01-principles.md, Rule freeze; none in a process batch)', rule_changes(root, changed, key))
    script = root / '95-Resources/00-sources.py'
    if script.is_file():  # every source the work used is filed and backed up (95-Resources/00-index.md, Storage)
        spec = importlib.util.spec_from_file_location('finish_sources', script)
        sources = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sources)
        section('Sources (95-Resources/00-index.md, Storage; 00-sources.py check)', sources.problems({key, *(pkg and [pkg['id']] or [])}))
    section('TODO markers in changed files', [hit for f in changed if (root / f).suffix in ('.hpp', '.cpp', '.py', '.md')
                                                for hit in grep(root / f, MARKER, root)])
    overlap = []
    for block in git('worktree', 'list', '--porcelain', cwd=root).split('\n\n') if has_master else []:
        other = re.search(r'branch refs/heads/(\S+)', block)
        if other and other.group(1) not in ('master', branch):
            shared = set(changed) & set(git('diff', '--name-only', '-z', f'master...{other.group(1)}', cwd=root, raw=True).split('\0'))
            if shared:
                overlap.append(f'{other.group(1)}: {", ".join(sorted(shared)[:8])}' + (' ...' if len(shared) > 8 else ''))
    section('Other worktrees touching the same files (committed work; worktree.py --finish adds their uncommitted edits)', overlap)
    emit(head, key, root)


if __name__ == '__main__':
    main()
