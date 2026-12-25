#!/usr/bin/env python3
"""Land a package beside live sessions: /finish step 7 in the main checkout (user decisions 2026-12-19).

  land.py <key> --message-file F --since REV   commit the complete entries of the shared plan files from a temporary
                                                worktree at master, fast-forward master, reset those index entries
  land.py <key> --message TEXT --since REV --fields [ID:FIELD,... ...]
                                                the same for a skill without a package (below)
  land.py <key> --dry-run                       classify, render and check only: what would land, what is held and why

The key is the package id, or for a /finish without a package its branch name, whose finish-log lines are then all it
lands of its own. The landing session first commits its own files, each staged whole and never a shared plan file.
While one of them waits because another session also edits it, the package is not complete and does not land:
land.py refuses while a file of the package differs from HEAD (its entry's evidence, targets and support targets and
the files its review record .claude/finish/<key>.review.json covers, the shared plan files and --exclude aside, which
names a file of another session that record took in). It refuses too while the landing run lacks a recorded pass for a
file committed since --since, --exclude aside (unproved(); 05-testing.md, Landing Run; user decision 2026-12-24), and a
landing without such a file says so in the output's `landing_run`. Then the session appends its finish-log line, runs
this with the message `<key>: plan entries` and --since the HEAD before its first commit, and sends each message of the
output's `notices` with SendMessage, so every other live session in this checkout learns what landed and what stays.

Without a package (/reflect, /tidy, the sweeps, /optimization-check, /judge-sources; user decisions 2026-12-19, 2026-12-26): the skill first commits its other files, then
runs this with its name as the key, --since the HEAD before that commit and --fields naming each field of another
package's entry it edited (`--fields SUP35:focus C16:note,targets`, or nothing when it only filed), and sends the
notices. A named field lands whole, as the working copy has it, even while its package is open, so name only a field
whose whole change (`git diff`) is the skill's. The rest of the entry follows the rules below, and a named field without
a change is refused. --with-text names 01-prompts.md or the root 00-index.md when the skill edited its other text.
--fields also works with a package's key.

While worktree.py --finish lands in this checkout, or its PENDING folder is left by a stopped one, the shared plan files
may lack other sessions' edits: land.py refuses, with the commands that finish that landing, and holds the landing lock
shared while it runs, so that no --finish starts meanwhile.

The shared plan files are packages.json and finish-log.tsv, with the plan block of 01-prompts.md, which the committed
plan.py renders from them, and the topic block of the root 00-index.md, which it renders from the inventories; their
other text is HEAD's unless --with-text names the file, whose working-copy text then lands, and a working copy whose
other text differs is reported held.
Complete is:
- the landing package's entry, or its removal with its `retired` id, and its new finish-log lines where the working
  copy has them; one on master that the working copy lacks or has changed stops the landing (user decision 2026-12-19);
- every filing: a new package, or an added follow-up line that no removed line of its package resembles (difflib ratio
  below REWORD; user decision 2026-12-19);
- another package's whole entry (a closed or reworded follow-up, a removal with its `retired` id, any field) once it
  has ended: no other live session's name holds its id as a word, no other live Claude Code process changed its entry
  (JOURNAL, which plan.py's saves, Edit or Write calls through .claude/hooks/guard.py and Bash commands through
  .claude/hooks/shell.py write), no .claude/finish/<id>.txt ledger, <id>.start.json or <id>.review.json, <id>-proto
  folder or .claude/pause/<id> handoff exists, and either this session's process changed its entry (by a journal line
  not marked unsure, as a Bash command's is) or its newest finish-log line on master came from a commit that left
  packages.json out and is no land.py commit (trailer TRAILER), as landings before land.py did.
A filing or ended entry with which the committed plan.py fails to render, or whose check prints an error HEAD's does
not, is held, and the rest lands; when the commit hook refuses, every filing and ended entry is held for one more
try. The landing package and named fields are never held: land.py stops when its own change fails. A move of packages
and any other top-level change are held for a landing by hand, and so is every other difference, other ids' finish-log
lines and removed or changed ones included. The working copy is never written: only master and the index entries of the landed
paths move, those another session staged meanwhile excepted (`index_kept`); SIGTERM, SIGINT and SIGHUP wait from the
fast-forward until the report is printed. The output (JSON) lists the commit, what landed, what was held with its
reason, and the notices; on a failure after master moved it also names the command that finishes the index reset."""
import argparse
import difflib
import functools
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
PLAN, LOG = '00-Guidelines/13-Plan/packages.json', '00-Guidelines/13-Plan/finish-log.tsv'
RENDERED = ('01-prompts.md', '00-index.md')
SHARED = (PLAN, LOG, *RENDERED)
TRIES = 3  # rebuilds when master moves between the build and the fast-forward
REWORD = 0.6  # an added follow-up line this similar to a removed one (difflib ratio) is a rewording, not a filing
TRAILER = 'Landed-by: land.py'
NAMED = 'named field'  # classify()'s reason for a field --fields names
JOURNAL = '.claude/hooks/.state/plan-journal.jsonl'  # plan.py journal(): which session changed which entries
STOPS = {getattr(signal, s) for s in ('SIGTERM', 'SIGINT', 'SIGHUP') if hasattr(signal, s)}


def git(*args, cwd=ROOT, check=True):
    run = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True)
    if check and run.returncode:
        raise SystemExit(f'land.py: git {" ".join(args)} failed: {run.stderr.strip() or run.stdout.strip()}')
    return run


def working_plan(root):
    """The working copy's plan; stops while a session's edit has left it invalid."""
    try:
        return json.loads((root / PLAN).read_text())
    except ValueError as e:
        raise SystemExit(f'land.py: the working copy of {PLAN} is not valid JSON ({e}); rerun once it is repaired')


def sessions(root, folder):
    """(live, unreadable): (name, session id, [pid, start time]) of every Claude session alive now in root but outside its
    linked worktrees,
    alive meaning its pid runs with the start time its ~/.claude/sessions/<pid>.json record names; and the records of
    running pids whose fields could not be read, so that a format change stops a landing instead of hiding sessions."""
    linked = [Path(l[9:]).resolve() for l in git('worktree', 'list', '--porcelain', cwd=root).stdout.splitlines()
              if l.startswith('worktree ')][1:]
    live, unreadable = [], []
    for f in sorted(Path(folder).glob('*.json')):
        pid = int(f.stem) if f.stem.isdigit() else 0
        try:
            d = json.loads(f.read_text())
            stat = Path(f'/proc/{int(d["pid"])}/stat').read_text()
            alive = stat[stat.rindex(')') + 2:].split()[19] == str(d['procStart'])
            cwd, name, sid = Path(d['cwd']).resolve(), d.get('name') or '', d['sessionId']
        except FileNotFoundError:
            continue  # the pid has ended
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            if pid and Path(f'/proc/{pid}').exists():
                unreadable.append(f.name)
            continue
        if alive and cwd.is_relative_to(root.resolve()) and not any(cwd.is_relative_to(w) for w in linked):
            live.append((name, sid, [int(d['pid']), str(d['procStart'])]))
    return live, unreadable


def unfinished(root, pid, names):
    """True when pid is a word of a live session's name, or a /finish ledger, start or review record, prototype or
    /pause handoff names it (leftover facts and diffs of gaps.py do not count)."""
    word = re.compile(rf'{re.escape(pid)}(?![A-Za-z0-9])')
    return (any(pid in map(str.upper, re.split(r'[^A-Za-z0-9]+', n)) for n in names)
            or any((root / '.claude/finish' / f'{pid}{x}').exists() for x in ('.txt', '.start.json', '.review.json', '-proto'))
            or any(word.match(p.name) for p in (root / '.claude/pause').glob(f'{pid}*')))


def edited(root, procs, sids, sure=False):
    """The ids whose entries one of these Claude Code processes ([pid, start time]) changed, by plan.py's journal; a
    line without a process counts by its session id, a line marked landed (worktree.py --finish) not at all, and with
    `sure` neither one marked unsure (a Bash command's). Read under the journal's lock, which its pruning takes."""
    try:
        import fcntl  # here, so that on Windows main() refuses for the landing lock instead of failing at import
        with (root / JOURNAL).open() as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            lines = f.read().splitlines()
    except (ImportError, OSError):
        return set()
    out, procs = set(), {(int(p), str(t)) for p, t in procs}
    for l in lines:
        try:
            d = json.loads(l)
            who = (int(d['proc'][0]), str(d['proc'][1])) in procs if d.get('proc') else d['session'] in sids
            who = who and not d.get('landed') and not (sure and d.get('unsure'))
            out |= set(d['ids']) if who else set()
        except (ValueError, KeyError, TypeError, IndexError):
            continue
    return out


def own_process(folder):
    """[pid, start time] of the Claude Code process land.py runs under (plan.py's claude_process), or None."""
    try:
        sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
        from plan import claude_process
        return claude_process(folder)
    except Exception:  # a broken working-copy plan.py under shell.py (main() refuses it): the session id alone names this session
        return None
    finally:
        sys.path.pop(0)


def landed_without_plan(root, pid):
    """True when the newest commit that added a finish-log line for pid left packages.json out and is no land.py commit."""
    c = git('log', '-1', '--format=%H', f'-S\t{pid}\t', '--', LOG, cwd=root).stdout.strip()
    return bool(c) and PLAN not in git('show', '--name-only', '--format=', c, cwd=root).stdout.split('\n') and not git(
        'log', '-1', '--format=%(trailers:key=Landed-by,valueonly)', c, cwd=root).stdout.strip()


def insert(order, new, source):
    """order with each of new, in turn, after its nearest predecessor in source that order holds, or first."""
    for x in new:
        prev = next((y for y in reversed(source[:source.index(x)]) if y in order), None)
        order.insert(order.index(prev) + 1 if prev is not None else 0, x)
    return order


def classify(base, work, own, ended, hold=frozenset(), why='plan.py fails with it', fields={}):
    """(result plan, landed, held): base plus every complete change of work and the fields `fields` names per id, the
    changes of the ids in `hold` held for the reason `why`; landed and held as (id, what, reason). The landing package
    and named fields are never held by `hold`."""
    B, W = {p['id']: p for p in base['packages']}, {p['id']: p for p in work['packages']}
    result, landed, held, entries = dict(base), [], [], dict(B)
    retired, gone = list(base.get('retired', [])), set(work.get('retired', [])) - set(base.get('retired', []))
    failing = why
    for i, p in W.items():
        b = B.get(i)
        if p == b:
            continue
        if b and i != own and (named := sorted(k for k in fields.get(i, ()) if b.get(k) != p.get(k))):
            keys = insert([k for k in b if k in p or k not in named], [k for k in p if k in named and k not in b], list(p))
            b = entries[i] = {k: p[k] if k in named else b[k] for k in keys}
            landed.append((i, ', '.join(named), NAMED))
            if p == b:
                continue
        if i == own or (i not in hold and (b is None or ended(i))):
            entries[i] = p
            landed.append((i, 'new package' if b is None else 'entry',
                           'own package' if i == own else 'filing' if b is None else 'package ended'))
            continue
        if b is None or ended(i):
            held.append((i, 'new package' if b is None else 'entry', failing))
            continue
        added = [x for x in p.get('followups', []) if x not in b.get('followups', [])]
        lost = [x for x in b.get('followups', []) if x not in p.get('followups', [])]
        filed = [x for x in added if not any(difflib.SequenceMatcher(None, x, y).ratio() >= REWORD for y in lost)]
        whole = dict(b, followups=b.get('followups', []) + filed) if filed else b
        if filed and i in hold:
            held.append((i, f'{len(filed)} follow-up(s) filed', failing))
        elif filed:
            entries[i] = whole
            landed.append((i, f'{len(filed)} follow-up(s) filed', 'filing'))
        if rest := sorted(k for k in set(whole) | set(p) if whole.get(k) != p.get(k)):
            held.append((i, ', '.join(rest), 'package not ended'))
    for i in [i for i in B if i not in W]:
        if i in gone and (i == own or (ended(i) and i not in hold)):
            entries.pop(i)
            retired.append(i)
            landed.append((i, 'removed and retired', 'own package' if i == own else 'package ended'))
        else:
            held.append((i, 'removed', 'its id is not retired' if i not in gone else failing if ended(i) else 'package not ended'))
    order = insert([i for i in B if i in entries], [i for i in W if i not in B and i in entries], list(W))
    if [i for i in W if i in B] != [i for i in B if i in W]:
        held.append(('-', 'package order', 'a move: land it by hand'))
    if set(retired) != set(work.get('retired', [])) and 'retired' in work:
        held.append(('-', 'retired', 'ids whose removal does not land'))
    for k in (set(base) | set(work)) - {'packages', 'retired'}:
        if base.get(k) != work.get(k):
            held.append(('-', k, 'a top-level change: land it by hand'))
    result['packages'] = [entries[i] for i in order]
    if retired:
        result['retired'] = retired
    return result, landed, held


def log_lines(base, work, own):
    """(finish-log.tsv: base with own's new lines where the working copy has them, repeated lines counted; own's added
    lines; the held differences as (id, what, reason): other ids' new lines and every base line the working copy lacks,
    own's included, which stop the landing: a changed line and one lost to a restored old copy look alike)."""
    b, w = base.splitlines(), work.splitlines()
    key = lambda l: l.split('\t')[1] if l.count('\t') else '-'
    lines, add, held = [], [], []

    def swap(bs, ws):  # base lines bs became working lines ws: bs stay, own's new lines land after them
        for l in bs:
            lines.append(l)
            held.append((key(l), 'finish-log line removed or changed',
                         'the working copy lacks it: put it back' if key(l) == own else 'land it by hand'))
        for l in ws:
            if key(l) == own:
                add.append(l)
                lines.append(l)
            else:
                held.append((key(l), 'finish-log line', 'not the landing package'))

    for op, i, j, k, m in difflib.SequenceMatcher(None, b, w, autojunk=False).get_opcodes():
        if op == 'equal':
            lines += b[i:j]
            continue
        keys = [list(map(key, x)) for x in (b[i:j], w[k:m])]  # align a changed block by key, so each line keeps its place
        for op2, i2, j2, k2, m2 in difflib.SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
            bs, ws = b[i + i2:i + j2], w[k + k2:k + m2]
            if op2 != 'equal':
                swap(bs, ws)
                continue
            for x, y in zip(bs, ws):
                swap([x], [y])
    return ''.join(l + '\n' for l in lines), add, held


def compose(tree, plan, log):
    """Write the plan files into the worktree, then render and check with its committed plan.py: the set of lines it
    printed for the first step that failed, each marked with the step; empty when both pass."""
    (tree / PLAN).write_text(json.dumps(plan, indent=2, ensure_ascii=False) + '\n')
    (tree / LOG).write_text(log)
    for step in ('render', 'check'):
        run = subprocess.run([sys.executable, str(tree / '00-Guidelines/13-Plan/plan.py'), step], cwd=tree, capture_output=True,
                             text=True)
        if run.returncode:
            return {f'plan.py {step}: {l}' for l in (run.stdout + run.stderr).strip().splitlines() or ['failed']}
    return set()


def build(root, own, others, me, tree, carry, forced, fields):
    """Classify against HEAD, add the worktree at HEAD and compose there. plan.py's errors at HEAD are the baseline: a
    composition fails when it prints another. Filings and ended entries it fails with are held, each then tried alone
    on the rest; `forced` holds them all, after the commit hook refused. others: the live sessions but this one; me:
    this one's (session id, process); carry: the rendered files whose working-copy text lands; fields: the named fields
    per id. (base, report)."""
    base = git('rev-parse', 'HEAD', cwd=root).stdout.strip()
    names, touched = [n for n, _, _ in others], edited(root, [p for _, _, p in others], {sid for _, sid, _ in others})
    mine = edited(root, [me[1]] if me[1] else [], {me[0]} if me[0] else set(), sure=True)
    ended = functools.cache(lambda i: i not in touched and not unfinished(root, i, names)
                            and (i in mine or landed_without_plan(root, i)))
    show = lambda p: git('show', f'{base}:{p}', cwd=root).stdout
    head, work = json.loads(show(PLAN)), working_plan(root)
    log, lines, logged = log_lines(show(LOG), (root / LOG).read_text(), own)
    git('worktree', 'add', '-q', '--detach', str(tree), base, cwd=root)
    known = compose(tree, head, show(LOG))
    if any(e.startswith('plan.py render') for e in known):
        raise SystemExit('land.py: plan.py render fails at HEAD:\n' + '\n'.join(sorted(known)))
    for f in carry:
        shutil.copyfile(root / f, tree / f)
    why = 'the commit hook refuses with it' if forced else 'plan.py fails with it'
    fails = lambda hold: compose(tree, classify(head, work, own, ended, hold, why, fields)[0], log) - known
    complete = lambda landed: [i for i, _, reason in landed if i != own and reason != NAMED]
    candidates = complete(classify(head, work, own, ended, fields=fields)[1])
    hold = set(candidates) if forced else set()
    if fails(hold):
        hold = set(candidates)
        if err := fails(hold):
            raise SystemExit(f'land.py: plan.py fails with {own}\'s own changes:\n' + '\n'.join(sorted(err)))
        for i in [] if forced else candidates:
            if not fails(hold - {i}):
                hold.discard(i)
        if err := fails(hold):
            raise SystemExit('land.py: plan.py fails:\n' + '\n'.join(sorted(err)))
    plan, landed, held = classify(head, work, own, ended, hold, why, fields)
    tried = complete(landed)
    landed = [(i, what, f'{reason}; another live session changed this entry too' if reason == NAMED and i in touched else reason)
              for i, what, reason in landed]
    held += logged + text_held(root, tree, carry)
    git('add', '--', *SHARED, cwd=tree)
    paths = [p for p in git('diff', '--cached', '--name-only', cwd=tree).stdout.split('\n') if p]
    return base, {'base': base, 'head_errors': sorted(known), 'landed': landed, 'held': held, 'finish_log': lines,
                  'paths': paths, 'candidates': tried}


def text_held(root, tree, carry):
    """The rendered files not carried whose working copy differs from the composed one outside the rendered blocks:
    each is rendered from the composed plan once more on its working-copy text; the composed files are restored."""
    done = {f: (tree / f).read_text() for f in RENDERED}
    for f in RENDERED:
        if f not in carry:
            shutil.copyfile(root / f, tree / f)
    subprocess.run([sys.executable, str(tree / '00-Guidelines/13-Plan/plan.py'), 'render'], cwd=tree, capture_output=True)
    held = [('-', f'{f} text outside its rendered block', f'rerun with --with-text {f} when it is this package\'s')
            for f in RENDERED if f not in carry and (tree / f).read_text() != done[f]]
    for f, text in done.items():
        (tree / f).write_text(text)
    return held


def notices(root, own, since, report, others):
    """One message per other live session in this checkout, addressed by name (else session id), always with its session
    id, which tells apart two sessions of one name: the commits since `since`, what landed, what stays."""
    commits = git('log', '--format=%h %s', f'{since}..HEAD', cwd=root).stdout.strip().splitlines()
    files = sorted({p for p in git('diff', '--name-only', f'{since}..HEAD', cwd=root).stdout.split('\n') if p})
    landed = '; '.join(f'{i} {what}' for i, what, _ in report['landed']) or 'none'
    held = '; '.join(f'{i} {what} ({why})' for i, what, why in report['held']) or 'none'
    return [{'to': name or sid, 'session': sid, 'message': (
        f'{own} landed on master in this checkout. Commits: {"; ".join(commits) or "none"}. Files changed: {", ".join(files) or "none"}. '
        f'Plan entries landed: {landed}. Your working copies are untouched; held, still uncommitted: {held}. When you land, '
        'commit your own files without the shared plan files, then run /finish step 7 (.claude/skills/finish/land.py), '
        'which commits only complete entries.')} for name, sid, _ in others]


def own_uncommitted(root, key, entry, exclude):
    """The package's files that differ from HEAD: its entry's evidence, targets and support targets and the files its
    review record covers, less exclude."""
    paths = set(entry.get('evidence', []) + entry.get('targets', []) + entry.get('support_targets', []))
    try:
        paths |= set(json.loads((root / '.claude/finish' / f'{key}.review.json').read_text())['files'])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    paths = sorted(paths - set(exclude) - set(SHARED))
    return [l[3:] for l in git('status', '--porcelain', '--', *paths, cwd=root).stdout.splitlines()] if paths else []


def named_fields(specs, head, work):
    """{id: fields} of --fields' ID:FIELD,... items; stops at one that names no change of an entry both plans hold."""
    fields = {}
    for spec in specs or []:
        i, _, names = spec.partition(':')
        for k in names.split(','):
            if i not in head or i not in work or head[i].get(k) == work[i].get(k):
                raise SystemExit(f'land.py: --fields {spec}: no uncommitted change of {i}:{k} (a new package lands without being named)')
            fields.setdefault(i, set()).add(k)
    return fields


def unproved(root, since, exclude):
    """(what 07-checks.py --landed misses for the files committed since `since`, the shared plan files and exclude aside, or '';
    what it looked at, for the report)."""
    tool = root / '96-Local Testing/07-checks.py'
    files = [p for p in git('diff', '--name-only', '--no-renames', '-z', f'{since}..HEAD', cwd=root).stdout.split('\0') if p and p not in {*SHARED, *exclude}]
    if not files or not tool.is_file():  # nothing to run, or a tree without the library's tests
        return '', f'not asked: {"no 07-checks.py here" if files else f"no file but the plan files is committed since {since[:12]}"}'
    run = subprocess.run([sys.executable, str(tool), '--landed', '--changed', *files], cwd=root, capture_output=True, text=True)
    said = (run.stdout + run.stderr).strip()
    return said if run.returncode else '', said


def reap(root):
    """Remove the folders and worktree records of land.py runs whose process has ended (a kill skips their cleanup), also
    one a killed `git worktree add` left locked and too incomplete for `git worktree remove`."""
    for d in (root / '.claude/finish').glob('land-*-*'):
        pid = d.name.split('-')[1]
        if pid.isdigit() and not Path(f'/proc/{pid}').exists():
            git('worktree', 'unlock', str(d / 'tree'), cwd=root, check=False)
            shutil.rmtree(d, ignore_errors=True)
    git('worktree', 'prune', cwd=root, check=False)


def wait_lock(root, seconds):
    """Wait until no git command holds the main checkout's index.lock; False when it is still held after seconds."""
    lock, deadline = Path(git('rev-parse', '--git-path', 'index.lock', cwd=root).stdout.strip()), time.time() + seconds
    lock = lock if lock.is_absolute() else root / lock
    while lock.exists():
        if time.time() > deadline:
            return False
        time.sleep(0.25)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id')
    message = ap.add_mutually_exclusive_group()  # one of the two unless --dry-run
    message.add_argument('--message-file', help='the commit message\'s file')
    message.add_argument('--message', help='the commit message')
    ap.add_argument('--fields', nargs='*', metavar='ID:FIELD,...', help='fields of other packages\' entries to land by name; '
                    'without a package pass it even with none')
    ap.add_argument('--since', help='the commit before this landing\'s first commit, for the landing run and the notices (required unless --dry-run)')
    ap.add_argument('--exclude', action='append', default=[], help='a file of another session the review record took in')
    ap.add_argument('--with-text', action='append', default=[], choices=RENDERED, help='land this file\'s other text too')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default=str(ROOT), help=argparse.SUPPRESS)
    ap.add_argument('--sessions', default=str(Path.home() / '.claude/sessions'), help=argparse.SUPPRESS)
    ap.add_argument('--lock-wait', type=float, default=30, help=argparse.SUPPRESS)  # seconds each index.lock wait lasts
    a = ap.parse_args()
    root, me = Path(a.root).resolve(), os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    for s in STOPS - {signal.SIGINT}:  # a timeout's SIGTERM or a closed terminal's SIGHUP still runs the cleanup
        signal.signal(s, lambda n, _: sys.exit(128 + n))
    if not a.dry_run and not (a.message_file or a.message):
        raise SystemExit('land.py: --message-file or --message is required')
    if not a.dry_run and not a.since:
        raise SystemExit('land.py: --since is required: the commit before this landing\'s first commit')
    if (root / git('rev-parse', '--git-common-dir', cwd=root).stdout.strip()).resolve() != (root / '.git').resolve():
        raise SystemExit('land.py: not the main checkout; a worktree lands with worktree.py --finish')
    if git('config', 'compprog.role', cwd=root, check=False).stdout.strip() != 'maintainer':
        raise SystemExit('land.py: only the maintainer lands on master; a contributor commits on the claim branch (/finish step 7)')
    if git('symbolic-ref', '-q', 'HEAD', cwd=root, check=False).stdout.strip() != 'refs/heads/master':
        raise SystemExit('land.py: the main checkout is not on master')
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    try:
        import worktree  # here, since it imports this file too
    except Exception as e:  # another session may be editing it or plan.py
        raise SystemExit(f'land.py: the working copy of worktree.py or plan.py, which hold the landing lock, does not load: {e!r}')
    worktree.take_lock(root, exclusive=False)  # until this process ends
    if why := worktree.unfinished(root):
        raise SystemExit(f'land.py: the shared plan files may lack other sessions\' edits: {why}')
    staged = set(git('diff', '--cached', '--name-only', cwd=root).stdout.split('\n')) & set(SHARED)
    if staged:
        raise SystemExit(f'land.py: staged changes to {", ".join(sorted(staged))} would be lost; unstage them first')
    since = git('rev-parse', '--verify', '-q', f'{a.since or "HEAD"}^{{commit}}', cwd=root, check=False).stdout.strip()
    if not since:
        raise SystemExit(f'land.py: --since {a.since} is not a commit')
    work = {p['id']: p for p in working_plan(root)['packages']}
    head = {p['id']: p for p in json.loads(git('show', f'HEAD:{PLAN}', cwd=root).stdout)['packages']}
    known, fields = a.id in work or a.id in head or a.fields is not None, named_fields(a.fields, head, work)
    _, add, logged = log_lines(git('show', f'HEAD:{LOG}', cwd=root).stdout, (root / LOG).read_text(), a.id)
    if not known and not add:
        raise SystemExit(f'land.py: no package {a.id} in the plan and no new finish-log line of it (a skill without a package passes --fields)'
                         + ('; its line on master is missing from the working copy: put it back' if any(x[0] == a.id for x in logged) else ''))
    live, unreadable = sessions(root, a.sessions)
    me_proc = own_process(a.sessions)
    others = [x for x in live if x[1] != me and x[2] != me_proc]
    waiting = own_uncommitted(root, a.id, work.get(a.id, {}), a.exclude)
    if not a.dry_run and (unreadable or waiting):
        raise SystemExit('land.py: ' + '; '.join(
            ([f'session records of running pids unreadable (a format change?): {", ".join(unreadable)}'] if unreadable else [])
            + ([f'files of {a.id} not committed (commit them first; one another session also edits makes the package wait; '
                '--exclude a file of another session): ' + ', '.join(waiting)] if waiting else [])))
    missing, landing_run = ('', 'not asked: --dry-run') if a.dry_run else unproved(root, since, a.exclude)
    if missing:
        raise SystemExit('land.py: the landing run is not complete on the committed files (--exclude names another session\'s):\n' + missing)
    (root / '.claude/finish').mkdir(parents=True, exist_ok=True)
    reap(root)
    attempt, forced = 0, False
    while True:
        if attempt == TRIES:
            raise SystemExit(f'land.py: master moved during each of {TRIES} attempts; rerun')
        scratch = Path(tempfile.mkdtemp(prefix=f'land-{os.getpid()}-', dir=root / '.claude/finish'))
        tree = scratch / 'tree'
        try:
            base, report = build(root, a.id, others, (me, me_proc), tree, a.with_text, forced, fields)
            mine = [x for x in report['held'] if x[0] == a.id]
            if mine and not a.dry_run:
                raise SystemExit(f'land.py: {a.id}\'s own change cannot land: ' + '; '.join(f'{w} ({why})' for _, w, why in mine))
            if a.dry_run or not report['paths']:
                report['commit'] = None
                break
            text = ['-m', a.message] if a.message else ['-F', str(Path(a.message_file).resolve())]
            run = git('commit', '-q', *text, '--trailer', TRAILER, cwd=tree, check=False)
            if run.returncode:
                if not forced and report['candidates']:
                    forced = True
                    continue
                raise SystemExit(f'land.py: the commit hook refuses:\n{(run.stdout + run.stderr).strip()}')
            new = git('rev-parse', 'HEAD', cwd=tree).stdout.strip()
            if not wait_lock(root, a.lock_wait):
                raise SystemExit('land.py: index.lock stays held; nothing moved, rerun once the other git command ends')
            signal.pthread_sigmask(signal.SIG_BLOCK, STOPS)  # from here on the index reset and the report must finish
            if git('update-ref', '-m', f'land.py {a.id}', 'refs/heads/master', new, base, cwd=root, check=False).returncode == 0:
                report['commit'] = new
                break
            signal.pthread_sigmask(signal.SIG_UNBLOCK, STOPS)
            attempt += 1
        finally:
            git('worktree', 'unlock', str(tree), cwd=root, check=False)
            shutil.rmtree(scratch, ignore_errors=True)
            git('worktree', 'prune', cwd=root, check=False)
    report.update(unreadable_sessions=unreadable, own_uncommitted=waiting, index_kept=[], landing_run=landing_run)
    if report['commit']:
        stage = {l.split('\t')[1]: l.split()[1] for l in git('ls-files', '-s', '--', *report['paths'], cwd=root).stdout.splitlines()}
        before = lambda p: git('rev-parse', '-q', '--verify', f'{report["base"]}:{p}', cwd=root, check=False).stdout.strip()
        reset = [p for p in report['paths'] if stage.get(p, '') == before(p)]
        report['index_kept'] = [p for p in report['paths'] if p not in reset]
        deadline = time.time() + a.lock_wait
        while reset and git('reset', '-q', '--', *reset, cwd=root, check=False).returncode:  # another git holds index.lock
            if time.time() > deadline:
                report['error'] = 'master moved but the index reset failed; finish it with the command in recover'
                report['recover'] = 'git reset -q -- ' + ' '.join(map(shlex.quote, reset))
                break
            time.sleep(0.5)
    try:
        report['notices'] = notices(root, a.id, since, report, others) if report['commit'] else []
    except SystemExit as e:
        report['notices'], report['error'] = [], f'{report.get("error", "")} {e}'.strip()
    print(json.dumps(report, indent=1, ensure_ascii=False), flush=True)
    signal.pthread_sigmask(signal.SIG_UNBLOCK, STOPS)
    raise SystemExit(1 if 'error' in report else 0)


if __name__ == '__main__':
    main()
