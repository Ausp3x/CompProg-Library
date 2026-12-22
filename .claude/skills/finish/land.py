#!/usr/bin/env python3
"""Land a package beside live sessions: /finish step 7 in the main checkout (user decisions 2026-12-19).

  land.py <key> --message-file F --since REV   commit the complete entries of the shared plan files from a temporary
                                                worktree at master, fast-forward master, reset those index entries
  land.py <key> --dry-run                       classify, render and check only: what would land, what is held and why

The key is the package id, or for a /finish without a package its branch name, whose finish-log lines are then all it
lands of its own. The landing session first commits its own files, each staged whole and never a shared plan file.
While one of them waits because another session also edits it, the package is not complete and does not land:
land.py refuses while a file of the package differs from HEAD (its entry's evidence, targets and support targets and
the files its review record .claude/finish/<key>.review.json covers, the shared plan files and --exclude aside, which
names a file of another session that record took in). Then the session appends its finish-log line, runs this with the
message `<key>: plan entries` and --since the HEAD before its first commit, and sends each message of the output's
`notices` with SendMessage, so every other live session in this checkout learns what landed and what stays.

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
try. The landing package is never held: land.py stops when its own change fails. A move of packages and any other
top-level change are held for a landing by hand, and so is every other difference, other ids' finish-log lines and
removed or changed ones included. The working copy is never written: only master and the index entries of the landed
paths move, those another session staged meanwhile excepted (`index_kept`); SIGTERM and SIGINT wait from the
fast-forward until the report is printed. The output (JSON) lists the commit, what landed, what was held with its
reason, and the notices; on a failure after master moved it also names the command that finishes the index reset."""
import argparse
import difflib
import fcntl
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
JOURNAL = '.claude/hooks/.state/plan-journal.jsonl'  # plan.py journal(): which session changed which entries
STOPS = {signal.SIGTERM, signal.SIGINT}


def git(*args, cwd=ROOT, check=True):
    run = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True)
    if check and run.returncode:
        raise SystemExit(f'land.py: git {" ".join(args)} failed: {run.stderr.strip() or run.stdout.strip()}')
    return run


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
    line without a process counts by its session id, and with `sure` a line marked unsure (a Bash command's) not at
    all. Read under the journal's lock, which its pruning takes."""
    try:
        with (root / JOURNAL).open() as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            lines = f.read().splitlines()
    except OSError:
        return set()
    out, procs = set(), {(int(p), str(t)) for p, t in procs}
    for l in lines:
        try:
            d = json.loads(l)
            who = (int(d['proc'][0]), str(d['proc'][1])) in procs if d.get('proc') else d['session'] in sids
            who = who and not (sure and d.get('unsure'))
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
    except Exception:  # a broken working-copy plan.py: the session id alone then names this session
        return None
    finally:
        sys.path.pop(0)


def landed_without_plan(root, pid):
    """True when the newest commit that added a finish-log line for pid left packages.json out and is no land.py commit."""
    c = git('log', '-1', '--format=%H', f'-S\t{pid}\t', '--', LOG, cwd=root).stdout.strip()
    return bool(c) and PLAN not in git('show', '--name-only', '--format=', c, cwd=root).stdout.split('\n') and not git(
        'log', '-1', '--format=%(trailers:key=Landed-by,valueonly)', c, cwd=root).stdout.strip()


def classify(base, work, own, ended, hold=frozenset(), why='plan.py fails with it'):
    """(result plan, landed, held): base plus every complete change of work, those of the ids in `hold` held for the
    reason `why`; landed and held as (id, what, reason). The landing package is never held by `hold`."""
    B, W = {p['id']: p for p in base['packages']}, {p['id']: p for p in work['packages']}
    result, landed, held, entries = dict(base), [], [], dict(B)
    retired, gone = list(base.get('retired', [])), set(work.get('retired', [])) - set(base.get('retired', []))
    failing = why
    for i, p in W.items():
        b = B.get(i)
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
    order = [i for i in B if i in entries]
    if [i for i in W if i in B] != [i for i in B if i in W]:
        held.append(('-', 'package order', 'a move: land it by hand'))
    for k, i in enumerate(W):  # a new package after its predecessor in the working order, or first
        if i not in B and i in entries:
            prev = next((j for j in reversed(list(W)[:k]) if j in order), None)
            order.insert(order.index(prev) + 1 if prev else 0, i)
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


def build(root, own, others, me, tree, carry, forced):
    """Classify against HEAD, add the worktree at HEAD and compose there. plan.py's errors at HEAD are the baseline: a
    composition fails when it prints another. Filings and ended entries it fails with are held, each then tried alone
    on the rest; `forced` holds them all, after the commit hook refused. others: the live sessions but this one; me:
    this one's (session id, process); carry: the rendered files whose working-copy text lands. (base, report)."""
    base = git('rev-parse', 'HEAD', cwd=root).stdout.strip()
    names, touched = [n for n, _, _ in others], edited(root, [p for _, _, p in others], {sid for _, sid, _ in others})
    mine = edited(root, [me[1]] if me[1] else [], {me[0]} if me[0] else set(), sure=True)
    ended = functools.cache(lambda i: i not in touched and not unfinished(root, i, names)
                            and (i in mine or landed_without_plan(root, i)))
    show = lambda p: git('show', f'{base}:{p}', cwd=root).stdout
    head, work = json.loads(show(PLAN)), json.loads((root / PLAN).read_text())
    log, lines, logged = log_lines(show(LOG), (root / LOG).read_text(), own)
    git('worktree', 'add', '-q', '--detach', str(tree), base, cwd=root)
    known = compose(tree, head, show(LOG))
    if any(e.startswith('plan.py render') for e in known):
        raise SystemExit('land.py: plan.py render fails at HEAD:\n' + '\n'.join(sorted(known)))
    for f in carry:
        shutil.copyfile(root / f, tree / f)
    why = 'the commit hook refuses with it' if forced else 'plan.py fails with it'
    fails = lambda hold: compose(tree, classify(head, work, own, ended, hold, why)[0], log) - known
    candidates = [i for i, _, _ in classify(head, work, own, ended)[1] if i != own]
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
    plan, landed, held = classify(head, work, own, ended, hold, why)
    held += logged + text_held(root, tree, carry)
    git('add', '--', *SHARED, cwd=tree)
    paths = [p for p in git('diff', '--cached', '--name-only', cwd=tree).stdout.split('\n') if p]
    return base, {'base': base, 'head_errors': sorted(known), 'landed': landed, 'held': held, 'finish_log': lines,
                  'paths': paths, 'candidates': [i for i, _, _ in landed if i != own]}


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
    ap.add_argument('--message-file', help='the commit message (required unless --dry-run)')
    ap.add_argument('--since', help='the commit before this landing\'s first commit, for the notices (default: HEAD now)')
    ap.add_argument('--exclude', action='append', default=[], help='a file of another session the review record took in')
    ap.add_argument('--with-text', action='append', default=[], choices=RENDERED, help='land this file\'s other text too')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default=str(ROOT), help=argparse.SUPPRESS)
    ap.add_argument('--sessions', default=str(Path.home() / '.claude/sessions'), help=argparse.SUPPRESS)
    ap.add_argument('--lock-wait', type=float, default=30, help=argparse.SUPPRESS)  # seconds each index.lock wait lasts
    a = ap.parse_args()
    root, me = Path(a.root).resolve(), os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # a timeout's SIGTERM still runs the cleanup
    if not a.dry_run and not a.message_file:
        raise SystemExit('land.py: --message-file is required')
    if (root / git('rev-parse', '--git-common-dir', cwd=root).stdout.strip()).resolve() != (root / '.git').resolve():
        raise SystemExit('land.py: not the main checkout; a worktree lands with worktree.py --finish')
    if git('config', 'compprog.role', cwd=root, check=False).stdout.strip() != 'maintainer':
        raise SystemExit('land.py: only the maintainer lands on master; a contributor commits on the claim branch (/finish step 7)')
    if git('symbolic-ref', '-q', 'HEAD', cwd=root, check=False).stdout.strip() != 'refs/heads/master':
        raise SystemExit('land.py: the main checkout is not on master')
    staged = set(git('diff', '--cached', '--name-only', cwd=root).stdout.split('\n')) & set(SHARED)
    if staged:
        raise SystemExit(f'land.py: staged changes to {", ".join(sorted(staged))} would be lost; unstage them first')
    since = git('rev-parse', '--verify', '-q', f'{a.since or "HEAD"}^{{commit}}', cwd=root, check=False).stdout.strip()
    if not since:
        raise SystemExit(f'land.py: --since {a.since} is not a commit')
    work = {p['id']: p for p in json.loads((root / PLAN).read_text())['packages']}
    known = a.id in work or a.id in {p['id'] for p in json.loads(git('show', f'HEAD:{PLAN}', cwd=root).stdout)['packages']}
    _, add, logged = log_lines(git('show', f'HEAD:{LOG}', cwd=root).stdout, (root / LOG).read_text(), a.id)
    if not known and not add:
        raise SystemExit(f'land.py: no package {a.id} in the plan and no new finish-log line of it'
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
    (root / '.claude/finish').mkdir(parents=True, exist_ok=True)
    reap(root)
    attempt, forced = 0, False
    while True:
        if attempt == TRIES:
            raise SystemExit(f'land.py: master moved during each of {TRIES} attempts; rerun')
        scratch = Path(tempfile.mkdtemp(prefix=f'land-{os.getpid()}-', dir=root / '.claude/finish'))
        tree = scratch / 'tree'
        try:
            base, report = build(root, a.id, others, (me, me_proc), tree, a.with_text, forced)
            mine = [x for x in report['held'] if x[0] == a.id]
            if mine and not a.dry_run:
                raise SystemExit(f'land.py: {a.id}\'s own change cannot land: ' + '; '.join(f'{w} ({why})' for _, w, why in mine))
            if a.dry_run or not report['paths']:
                report['commit'] = None
                break
            run = git('commit', '-q', '-F', str(Path(a.message_file).resolve()), '--trailer', TRAILER, cwd=tree, check=False)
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
    report.update(unreadable_sessions=unreadable, own_uncommitted=waiting, index_kept=[])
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
