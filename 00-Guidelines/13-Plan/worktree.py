#!/usr/bin/env python3
"""Check, sync and retire package worktrees.

Usage: worktree.py [PATH] [--sync | --finish] [--integration] [--remove]
  PATH defaults to the current directory.
  (no flag)      report: clean? branch tip in master? package status on master?
                 A clean, merged worktree is DONE; an unverified package is
                 only reported, since its work is already in master. In a
                 contributor's clone an unlanded worktree is told to wait for
                 /merge-pr and to be removed by hand once it has landed, and
                 --sync and --finish refuse it (a merged one they remove).
  --sync         rebase the branch onto master. Only three conflicts are
                 resolved: packages.json, merged entry by entry and field by
                 field (a field both sides changed differently aborts; the
                 follow-up lists merge as sets) in the order of the side that
                 moved entries, the
                 resource manifest 95-Resources/99-sources.json, merged entry
                 by entry by file, and the generated plan block of
                 01-prompts.md, re-rendered; a conflict marker left anywhere
                 else aborts the rebase and is reported. The
                 consistency validator runs before and after; new errors fail.
                 Notes other worktrees whose uncommitted edits touch the
                 files this branch changes.
  --integration  also run the integration build after a sync.
  --remove       remove the worktree and delete its branch once it is DONE;
                 its recorded passes move to the main checkout.
  --finish       --sync, then fast-forward master (the main checkout must have
                 master checked out), then --remove. When the sync rebased the
                 branch, it stops before the fast-forward: the landing checks
                 ran on the old base, so rerun them and then --finish. It
                 also refuses while the landing run (05-testing.md, Landing Run)
                 lacks a recorded pass on the branch's files (07-checks.py
                 --landed; a pull request's worktree: the passed gates of
                 merge_pr.py on this head; user decision 2026-12-24). Beside
                 live sessions (user decisions 2026-12-19 and 2026-12-20):
                 a changed path with uncommitted edits at, under or above it
                 in the main checkout may only be a shared plan file of
                 land.py. Those copies are saved with the landing merged three
                 ways into them, keeping their edits (packages.json entry by
                 entry, finish-log.tsv as a union, the rest by git merge-file
                 and plan.py render), in the PENDING folder, set back to
                 master's text, and after git merge --ff-only (git 2.27 or
                 later) has moved master and written every changed path, given
                 their merged text unless a session wrote them since (a hand
                 merge then: the folder stays and --finish exits 1). Any
                 other overlap (git-ignored files included) refuses with master
                 unchanged, and so, when such copies exist, do staged plan
                 edits, a clash, a merge or rebase in progress, an unwritable
                 copy, unreadable session records, a copy or ignored file that
                 changed since it was read, and a refused merge (the copies get
                 their edits back). A `notify` line per other live session in
                 the main checkout follows, for SendMessage. While the PENDING
                 folder is left by a stopped landing, --finish refuses and
                 prints the commands that finish it.
  --sync, --remove and --finish must run from outside the worktree (the main
  checkout); the report works from anywhere. /finish runs --finish after
  leaving the worktree, so its own session's lock is not reported as live.
"""
import argparse
import contextlib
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan  # noqa: E402  beside this file

PLAN_JSON = '00-Guidelines/13-Plan/packages.json'
SOURCES_JSON = '95-Resources/99-sources.json'  # parallel worktrees file sources (user decision 2026-11-26)
GENERATED = {'01-prompts.md', '00-index.md', PLAN_JSON, SOURCES_JSON}  # 00-index.md: its topic block (plan.py render)
HELD = {getattr(signal, s) for s in ('SIGTERM', 'SIGINT', 'SIGHUP') if hasattr(signal, s)}  # stops that wait while a landing writes
PENDING = plan.PENDING  # the folder; plan.py's saves and land.py refuse while it exists
replace = plan.replace


def take_lock(main_root, exclusive):
    """The PENDING folder's path, once this process holds the landing lock (plan.take_lock): exclusive for a landing,
    shared for the check of a --finish that no landing runs, and for land.py; refuses when another process
    still keeps it after plan.LOCK_WAIT seconds."""
    marker = main_root / git('rev-parse', '--git-path', PENDING, cwd=main_root).stdout.strip()
    try:
        free = plan.take_lock(marker, exclusive)
    except (ImportError, OSError) as e:  # no fcntl (Windows), or a file system without flock
        raise SystemExit(f'cannot land: the landing lock {marker}.lock cannot be taken ({e}); master unchanged')
    if not free:
        raise SystemExit('cannot land: another landing (worktree.py --finish or land.py) or a plan.py save runs in this checkout; master unchanged, rerun '
                         'once it has ended')
    return marker


MARKER = re.compile(r'^(<{7} |={7}$|>{7} )', re.M)
MISSING = object()


def git(*args, cwd, check=True):
    result = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GIT_EDITOR='true'))
    if check and result.returncode:
        raise SystemExit(f'git {" ".join(args)} failed in {cwd}:\n{result.stderr.strip()}')
    return result


def validator_errors(path):
    out = subprocess.run([sys.executable, str(path / '96-Local Testing/03-consistency.py')], cwd=path, capture_output=True, text=True).stdout
    try:
        return set(json.loads(out[out.index('{'):])['errors'])
    except (ValueError, KeyError):
        return {'validator did not produce a report'}


def canon(x):
    """x as canonical JSON (so 1, 1.0 and true differ), MISSING unchanged."""
    return x if x is MISSING else json.dumps(x, sort_keys=True)


def ident(lists):
    """The key naming every entry of these lists of objects: `id` (packages.json) or `file` (99-sources.json), else None."""
    return next((k for k in ('id', 'file') if all(isinstance(e, dict) and isinstance(e.get(k), str) for x in lists for e in x)), None)


def merge3(base, ours, theirs, where, clashes):
    """Three-way merge of JSON values (MISSING: absent), compared as canonical JSON: a change on one side wins over the
    unchanged other; objects merge per key and lists of objects per entry, named by a string `id` or `file` (ident());
    a package's `followups` and the manifest's `retired` ids merge as sets, keeping what either side added and dropping what
    either closed (user decision 2026-11-26); any other value both sides changed differently, or such a list repeating a name, is a clash, appended to
    `clashes` as its path."""
    b, o, t = canon(base), canon(ours), canon(theirs)
    if o == t or t == b:
        return ours
    if o == b:
        return theirs
    if (where.endswith('.followups') or where == 'packages.json.retired') and all(x is MISSING or isinstance(x, list) for x in (base, ours, theirs)):
        b, o, t = ([] if x is MISSING else x for x in (base, ours, theirs))
        merged = [x for x in o if x in t or x not in b] + [x for x in t if x not in o and x not in b]
        return merged or MISSING
    if all(isinstance(x, dict) for x in (base, ours, theirs)):
        merged = {k: merge3(base.get(k, MISSING), ours.get(k, MISSING), theirs.get(k, MISSING), f'{where}.{k}', clashes)
                  for k in [*ours, *(k for k in theirs if k not in ours)]}
        return {k: v for k, v in merged.items() if v is not MISSING}
    if all(isinstance(x, list) for x in (base, ours, theirs)) and (k := ident((base, ours, theirs))):
        maps = [{e[k]: e for e in x} for x in (base, ours, theirs)]
        if any(len(m) != len(x) for m, x in zip(maps, (base, ours, theirs))):
            clashes.append(f'{where} (repeated id)')
            return ours
        merged = [merge3(*(m.get(i, MISSING) for m in maps), f'{where}[{i}]', clashes) for i in order(*(list(m) for m in maps))]
        return [v for v in merged if v is not MISSING]
    clashes.append(where)
    return ours


def order(base, ours, theirs):
    """Merged id order: ours, unless only theirs reordered the ids it shares with base; an id only the other side has
    follows its nearest predecessor there that is placed."""
    def moved(x):
        sb, sx = set(base), set(x)
        return [i for i in x if i in sb] != [i for i in base if i in sx]
    first, other = (theirs, ours) if moved(theirs) and not moved(ours) else (ours, theirs)
    res = list(first)
    for k, i in enumerate(other):
        if i not in res:
            prev = next((j for j in reversed(other[:k]) if j in res), None)
            res.insert(res.index(prev) + 1 if prev else 0, i)
    return res


def merge_json(path, rel=PLAN_JSON):
    """Resolve a conflicted JSON file (packages.json, 99-sources.json) from its three index stages with merge3; returns
    the clashes, writing the merged file only when there are none."""
    shown = [git('show', f':{n}:{rel}', cwd=path, check=False) for n in (1, 2, 3)]
    if any(s.returncode for s in shown):
        return [f'{rel} (added or deleted on one side)']
    try:
        base, ours, theirs = (json.loads(s.stdout) for s in shown)
    except ValueError:
        return [f'{rel} (a side is not JSON)']
    clashes = []
    merged = merge3(base, ours, theirs, Path(rel).name, clashes)
    if not clashes:
        (path / rel).write_text(json.dumps(merged, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return clashes


def inspect(path):
    facts = {'branch': git('branch', '--show-current', cwd=path).stdout.strip()}
    facts['dirty'] = git('status', '--porcelain', cwd=path).stdout.strip().splitlines()
    facts['ignored'] = [l for l in git('status', '--porcelain', '--ignored', cwd=path).stdout.splitlines() if l.startswith('!!')]
    facts['ahead'] = git('log', '--oneline', 'master..HEAD', cwd=path).stdout.strip().splitlines()
    facts['behind'] = git('log', '--oneline', 'HEAD..master', cwd=path).stdout.strip().splitlines()
    facts['merged'] = git('merge-base', '--is-ancestor', 'HEAD', 'master', cwd=path, check=False).returncode == 0
    facts['package'] = next((t for name in (facts['branch'], path.name) for t in re.split(r'[^A-Z0-9]+', name.upper())
                             if plan.ID.fullmatch(t)), None)  # ids in any case and joined by any separator, as gaps.target reads them
    facts['status'] = None
    facts['note'] = ''
    if facts['package']:
        show = git('show', 'master:00-Guidelines/13-Plan/packages.json', cwd=path, check=False)
        entries = [p for p in json.loads(show.stdout)['packages'] if p['id'] == facts['package']] if show.returncode == 0 else []
        facts['status'] = entries[0]['status'] if entries else '(not in plan)'
        facts['note'] = entries[0]['note'] if entries else ''
    lock = git('worktree', 'list', '--porcelain', cwd=path).stdout
    pid = re.search(re.escape(str(path)) + r'\n[^\n]*\n[^\n]*\nlocked[^\n]*pid (\d+)', lock)
    facts['live'] = bool(pid) and Path('/proc', pid.group(1)).exists() and int(pid.group(1)) not in ancestors()
    return facts


def uncommitted(path):
    """(status, path) per uncommitted file, NUL-safe, untracked directories expanded."""
    entries, res = iter(git('--no-optional-locks', 'status', '--porcelain', '-z', '--untracked-files=all', cwd=path, check=False).stdout.split('\0')), []
    for e in entries:
        if e:
            res.append((e[:2], e[3:]))
            if 'R' in e[:2] or 'C' in e[:2]:
                res.append((e[:2], next(entries, '')))  # the rename source follows; it changes too
    return res


def overlaps(path, main_root):
    """Other worktrees whose uncommitted edits touch files this branch changes. Reading another worktree is a
    git operation a worktree session may not run, so this runs only with --sync or --finish, from outside."""
    mine = set(git('diff', '--name-only', '-z', 'master...HEAD', cwd=path).stdout.split('\0')) - {''}
    res = []
    for line in git('worktree', 'list', '--porcelain', cwd=main_root).stdout.splitlines():
        other = Path(line.split(' ', 1)[1]) if line.startswith('worktree ') else None
        if other and other not in (path, main_root) and other.is_dir():
            shared = sorted(mine & {p for _, p in uncommitted(other)})
            if shared:
                res.append(f'{other.name} has uncommitted edits to {", ".join(shared[:8])}{" ..." if len(shared) > 8 else ""}; its next rebase may conflict')
    return res


def ancestors():
    """Process ids of this process and its parents, so the calling session's own lock is not reported as live."""
    pid, seen = os.getpid(), set()
    while pid > 1 and pid not in seen:
        seen.add(pid)
        try:
            pid = int(Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return seen


def report(path, facts):
    print(f'worktree {path}\nbranch   {facts["branch"] or "(detached)"}\npackage  {facts["package"] or "(none found)"}')
    problems = []
    if not facts['branch']:
        problems.append('detached HEAD: check out or create the package branch first')
    if facts['dirty']:
        problems.append(f'uncommitted changes ({len(facts["dirty"])} paths): commit or discard them')
    if facts['merged']:
        print('merge    branch tip is contained in master')
    else:
        print(f'merge    NOT in master: {len(facts["ahead"])} commit(s) ahead, {len(facts["behind"])} behind')
        for line in facts['ahead'][:10]:
            print('           ' + line)
        if plan.role(path) == 'contributor':  # their branch lands through /merge-pr, never by a sync and fast-forward here
            problems.append(contributor_advice(path, facts))
        elif facts['behind']:
            problems.append('behind master: run `--sync` (rebase; generated plan file resolved automatically) or `--finish`')
        else:
            problems.append(f'master can fast-forward: `git merge --ff-only {facts["branch"]}` in the main checkout, or `--finish`')
    if facts['package']:
        print(f'plan     {facts["package"]} is {facts["status"]} on master'
              + ('' if facts['status'] == 'verified' else f' (removal still allowed once merged; plan note: {facts["note"] or "EMPTY, so nothing records the remaining work"})'))
    if facts['ignored']:
        print(f'note     {len(facts["ignored"])} git-ignored files present (fine; removal may need --force)')
    if facts['live']:
        print('note     the lock names a Claude session that is still running; let it finish before syncing or removing')
    return problems


def sync(path, facts, integration):
    """Rebase the branch onto master as the docstring says; returns the number of master commits the rebase applied."""
    if facts['dirty']:
        raise SystemExit('sync needs a clean worktree')
    if not facts['behind']:
        print('sync     already based on master; nothing to rebase')
    else:
        before = validator_errors(path)
        print(f'sync     rebasing {facts["branch"]} onto master ({len(facts["behind"])} new commits on master)')
        result = git('rebase', 'master', cwd=path, check=False)
        try:
            while result.returncode:
                conflicts = git('diff', '--name-only', '--diff-filter=U', cwd=path).stdout.splitlines()
                resolved = bool(conflicts) and set(conflicts) <= GENERATED
                if resolved:
                    clashes = [c for f in (PLAN_JSON, SOURCES_JSON) if f in conflicts for c in merge_json(path, f)]
                    resolved, conflicts = not clashes, clashes or conflicts
                if resolved:  # re-render the plan block and the topic index from the merged manifest and inventories
                    subprocess.run([sys.executable, str(path / '00-Guidelines/13-Plan/plan.py'), 'render'], cwd=path, check=True, capture_output=True)
                    conflicts = [f for f in conflicts if MARKER.search((path / f).read_text())]
                    resolved = not conflicts
                if not resolved:
                    raise SystemExit('rebase stopped on conflicts outside the generated plan block and topic index and the packages.json and 99-sources.json entries; aborted. Resolve by hand in the worktree:\n  '
                                     + '\n  '.join(conflicts or [result.stderr.strip()]))
                git('add', *(f for f in GENERATED if (path / f).exists()), cwd=path)
                result = git('rebase', '--continue', cwd=path, check=False)
        except BaseException:  # any failure (a clash, a failing render, a git error) leaves no rebase in progress
            git('rebase', '--abort', cwd=path, check=False)
            raise
        after = validator_errors(path)
        new = after - before
        if new:
            raise SystemExit('rebase done, but the validator reports new errors:\n  ' + '\n  '.join(sorted(new)))
        print('sync     rebase done; validator has no new errors' + (f' ({len(after)} pre-existing)' if after else ''))
    if integration:
        print('sync     running the integration build')
        run = subprocess.run([sys.executable, str(path / '96-Local Testing/02-integration.py')], cwd=path, capture_output=True, text=True)
        if run.returncode:
            raise SystemExit('integration build failed:\n' + (run.stdout + run.stderr)[-2000:])
        print('sync     integration build passed')
    return len(facts['behind'])


def keep_passes(path, main_root):
    """Keep the recorded passes of a worktree about to be removed in the main checkout (_00_records.keep()); not a pull
    request's, whose code is not trusted, nor beside a tree without the library's tests."""
    tests = Path(__file__).resolve().parents[2] / '96-Local Testing'
    if (tests / '_00_records.py').is_file() and not re.fullmatch(r'PR\d+', path.name):
        sys.path.insert(0, str(tests))
        import _00_records
        _00_records.keep(path, main_root)


def remove(path, main_root, facts):
    keep_passes(path, main_root)
    git('worktree', 'unlock', str(path), cwd=main_root, check=False)
    removal = git('worktree', 'remove', str(path), cwd=main_root, check=False)
    if removal.returncode and facts['ignored']:
        print('plain removal refused (ignored files); retrying with --force')
        removal = git('worktree', 'remove', '--force', str(path), cwd=main_root, check=False)
    if removal.returncode:
        raise SystemExit('git worktree remove failed:\n' + removal.stderr.strip())
    git('branch', '-d', facts['branch'], cwd=main_root)
    print(f'removed {path} and branch {facts["branch"]}')


def merged_copies(main_root, old, new, kept, shared):
    """({path: text}, clashes): the landing (old to new) merged three ways into the main checkout's uncommitted copies of
    the shared plan files (user decision 2026-12-20): packages.json by merge3 in master's order, finish-log.tsv as a
    union, 01-prompts.md and the root 00-index.md by git merge-file, conflicts inside their generated blocks left to
    plan.py render."""
    show = lambda p: [git('show', f'{rev}:{p}', cwd=main_root, check=False).stdout for rev in (old, new)]
    out, clashes = {}, []
    for p in kept:
        (o, n), w = show(p), (main_root / p).read_text(encoding='utf-8') if (main_root / p).is_file() else ''
        if git('cat-file', '-e', f'{new}:{p}', cwd=main_root, check=False).returncode:
            clashes.append(f'{p}: deleted by the landing')
            continue
        if p == PLAN_JSON:
            try:
                base, ours, theirs = (json.loads(x) for x in (o, n, w))
            except ValueError:
                clashes.append(f'{p}: a side is not JSON')
                continue
            found = []
            merged = merge3(base, ours, theirs, Path(p).name, found)
            clashes += [f'{p}: {c}' for c in found]
            out[p] = json.dumps(merged, indent=2, ensure_ascii=False) + '\n'
        elif p == shared['log']:
            seen = set(o.splitlines()) | set(n.splitlines())
            out[p] = n + '\n' * (n != '' and not n.endswith('\n')) + ''.join(l + '\n' for l in w.splitlines() if l and l not in seen)
        else:
            with tempfile.TemporaryDirectory(prefix='worktree-merge-') as d:
                files = [Path(d, name) for name in ('yours', 'base', 'landing')]
                for f, x in zip(files, (w, o, n)):
                    f.write_text(x, encoding='utf-8')
                text = git('merge-file', '-p', *map(str, files), cwd=main_root, check=False).stdout
            begin, end = shared['blocks'][p]
            rest = text[:text.index(begin)] + text[text.index(end) + len(end):] if text.count(begin) == text.count(end) == 1 and text.index(begin) < text.index(end) else text
            if MARKER.search(rest):
                clashes.append(f'{p}: text outside its generated block')
            out[p] = text
    return out, clashes


def fast_forward(main_root, branch, sessions_dir):
    """Fast-forward master in the main checkout to branch beside the live sessions there (docstring, --finish) and print
    the result with the notices. Kept copies are set back to master's content, saved with their merged text in the
    PENDING folder first, so that git merge --ff-only updates every changed path and the index; then the merged texts
    are written. The stops in HELD wait from the first write until the report is printed."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude/skills/finish'))
    import land  # its shared plan files and live sessions; imported here, since a worktree report needs neither
    shared = {'log': land.LOG, 'blocks': {'01-prompts.md': (plan.BEGIN, plan.END), '00-index.md': plan.TOPICS}}
    if not land.wait_lock(main_root, 30):  # before the landing lock, which saves would otherwise wait for in vain
        raise SystemExit('cannot fast-forward master: the main checkout\'s index.lock stays held; nothing moved, rerun --finish')
    marker = take_lock(main_root, exclusive=True)  # one landing at a time in this checkout; main() releases it
    if why := unfinished(main_root):
        raise SystemExit(why)
    old, new = (git('rev-parse', f'refs/heads/{b}', cwd=main_root).stdout.strip() for b in ('master', branch))
    if git('merge-base', '--is-ancestor', old, new, cwd=main_root, check=False).returncode:  # master moved since the sync
        raise SystemExit('cannot fast-forward master: it moved since the sync and is no ancestor of the branch; master unchanged, rerun --finish')
    changed = git('diff', '--name-only', '-z', '--no-renames', old, new, cwd=main_root).stdout.split('\0')[:-1]
    lit = ('--literal-pathspecs',)
    touches = lambda q, paths: any(q == p or q.startswith(p + '/') or p.startswith(q + '/') for p in paths)  # at, under or above
    near = sorted({str(q) for p in changed for q in Path(p).parents if str(q) != '.'} | set(changed))  # git replaces ignored files there too
    ignored = lambda: {('!!', q) for p in git(*lit, 'ls-files', '-z', '-o', '-i', '--exclude-standard', '--directory', '--', *near,
                                             cwd=main_root).stdout.split('\0') if p and touches(q := p.rstrip('/'), changed)} if near else set()
    seen = sorted({(st, p.rstrip('/')) for st, p in uncommitted(main_root)} | ignored())  # a nested repository shows as `nest/`
    kept = [p for p in changed if any(touches(q, [p]) for _, q in seen)]
    blocked = [p for p in kept if p not in land.SHARED]
    if blocked:
        raise SystemExit(f'cannot fast-forward master: the main checkout has uncommitted edits at {", ".join(blocked)}, which this '
                         'branch changes; master unchanged. Rerun --finish once the session editing them has committed or landed them')
    live, unreadable = land.sessions(main_root, sessions_dir)
    staged = lambda: [p for p in kept if git(*lit, 'diff', '--cached', '--quiet', old, '--', p, cwd=main_root, check=False).returncode]
    read = lambda p: (main_root / p).read_bytes() if (main_root / p).is_file() else None
    blob = lambda rev, p: subprocess.run(['git', 'show', f'{rev}:{p}'], cwd=main_root, capture_output=True).stdout
    mine, merged = {}, {}
    if kept:
        busy = [n for n in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply')
                if (main_root / git('rev-parse', '--git-path', n, cwd=main_root).stdout.strip()).exists()]
        odd = [p for p in kept if (main_root / p).is_symlink() or not (main_root / p).is_file()]
        locked = [p for p in kept if p not in odd and not (os.access(main_root / p, os.W_OK) and os.access((main_root / p).parent, os.W_OK))]
        mine, was = {p: read(p) for p in kept}, staged()
        merged, clashes = merged_copies(main_root, old, new, kept, shared)
        why = ([f'staged edits to {", ".join(was)} (land.py refuses them too)'] if was else []) + (
            [f'a {busy[0]} in progress'] if busy else []) + ([f'{", ".join(odd)} deleted or not a regular file'] if odd else []) + (
            [f'{", ".join(locked)} not writable'] if locked else []) + (
            [f'the landing and the uncommitted edits clash in {", ".join(clashes)}'] if clashes else []) + (
            [f'unreadable session records {", ".join(unreadable)}, whose sessions no notice reaches'] if unreadable else [])
        if why:
            raise SystemExit('cannot fast-forward master beside the uncommitted plan edits in the main checkout: ' + '; '.join(why)
                             + '; master unchanged. Rerun --finish once that session has landed')
    base = {p: blob(old, p) for p in kept}
    moved, own, set_back, done, failed, rendered = False, False, [], [], None, True
    me, proc = os.environ.get('CLAUDE_CODE_SESSION_ID', ''), land.own_process(sessions_dir)

    def tell(text):
        for name, sid, p in live:
            if sid != me and p != proc:
                print(f'notify   {name or sid} [{sid}]: {text}')
    signal.pthread_sigmask(signal.SIG_BLOCK, HELD)
    try:
        try:
            if kept:  # save both texts, then set the copies back to master's, unless they changed since they were read
                marker.mkdir()
                own = True
                for side, texts in (('orig', mine), ('merged', {p: t.encode() for p, t in merged.items()})):
                    for p, t in texts.items():
                        (marker / side / p).parent.mkdir(parents=True, exist_ok=True)
                        (marker / side / p).write_bytes(t or b'')
                replace(marker / 'state.json', json.dumps(dict(branch=branch, old=old, new=new, kept=kept)).encode())
                changed_meanwhile = SystemExit('cannot fast-forward master: the main checkout changed meanwhile; nothing moved, rerun --finish')
                if staged():
                    raise changed_meanwhile
                for p in kept:
                    if read(p) != mine[p]:
                        raise changed_meanwhile
                    replace(main_root / p, base[p])
                    set_back.append(p)
            # git refuses to overwrite an edited, untracked or ignored file, and stashes nothing
            r = git('merge', '--ff-only', '--no-autostash', '--no-overwrite-ignore', '-q', branch, cwd=main_root, check=False)
            if r.returncode:
                raise SystemExit(f'cannot fast-forward master: git merge --ff-only refused: {r.stderr.strip()[-500:]}; master unchanged, rerun --finish')
            moved = True
            if PLAN_JSON in changed:  # at once: a Bash command that ends now is not charged with these entries
                texts = (mine[PLAN_JSON], merged[PLAN_JSON]) if PLAN_JSON in kept else (blob(old, PLAN_JSON), blob(new, PLAN_JSON))
                with contextlib.suppress(ValueError):
                    plan.journal(main_root, *(json.loads(t or '{}') for t in texts), me, landed=True)
            for p in kept:  # unless a session wrote it since git did: then it waits for a hand merge, its texts in the folder
                if read(p) == blob(new, p):
                    replace(main_root / p, merged[p].encode())
                    done.append(p)
                    for side in ('orig', 'merged'):  # done: the render may change it, so a rerun must not compare it
                        (marker / side / p).unlink()
            if kept:
                render = subprocess.run([sys.executable, str(main_root / '00-Guidelines/13-Plan/plan.py'), 'render'], cwd=main_root, capture_output=True, text=True)
                rendered = not render.returncode
                if not rendered:
                    print(f'warning  plan.py render failed, so the generated blocks may hold conflict markers: {(render.stderr or render.stdout).strip()[-300:]}; '
                          "fix the cause and rerun python3 '00-Guidelines/13-Plan/plan.py' render")
                if len(done) == len(kept):
                    shutil.rmtree(marker)
        except BaseException as e:
            why = e.code if isinstance(e, SystemExit) else f'{type(e).__name__}: {e}'
            if moved:
                failed = why
            else:  # give the copies back their edits, where nothing wrote them since
                kept_back = [p for p in set_back if read(p) != base[p]]
                try:
                    for p in set_back:
                        if p not in kept_back:
                            replace(main_root / p, mine[p])
                            for side in ('orig', 'merged'):  # given back: nothing of it is left to restore
                                (marker / side / p).unlink(missing_ok=True)
                    if own and not kept_back:
                        shutil.rmtree(marker, ignore_errors=True)
                except OSError as x:
                    why += f'; giving the uncommitted copies their edits back failed ({x}): {unfinished(main_root)}'
                if kept_back:
                    saved = f'{os.path.relpath(marker, main_root)}/orig'
                    why += f'; {", ".join(kept_back)} changed meanwhile, so their earlier edits stay in {saved}'
                    tell(f'A landing of {branch} was refused and could not give your uncommitted copies of {", ".join(kept_back)} their '
                         f'edits back, since they changed meanwhile: merge your earlier edits from {saved} into them by hand, then remove '
                         f'{os.path.relpath(marker, main_root)}.')
                raise SystemExit(why)
        commits = git('log', '--format=%h %s', f'{old}..{new}', cwd=main_root).stdout.strip().splitlines()
        hand = [p for p in kept if p not in done]
        text = ' '.join([f'{branch} landed on master in this checkout (worktree.py --finish). Commits: {"; ".join(commits)}. Files changed: '
                         f'{", ".join(changed) or "none"}; each was written in this working copy.'] + [
            f'The landing was merged three ways into your uncommitted copies of {", ".join(done)}, keeping your edits: they changed on disk, '
            'so read them again before editing them.'] * bool(done) + [
            'plan.py render failed here, so the generated blocks of 01-prompts.md and the root 00-index.md may hold conflict markers until it is rerun.'] * (not rendered) + [
            f'The merge into your uncommitted copies of {", ".join(hand)} stopped or met a newer edit: until the landing session has '
            'finished it, they lack your earlier edits or the landing; do not edit, commit or land them meanwhile.'] * bool(hand))
        print(f'master   fast-forwarded to {branch}' + (f'; the landing merged into the uncommitted copies of {", ".join(done)}' if done else ''))
        tell(text)
        if unreadable:
            print(f'note     session records unreadable (a format change?): {", ".join(unreadable)}; tell those sessions by hand')
        if failed or hand:  # status 1 keeps the worktree, and land's record, until the folder is gone
            raise SystemExit('master moved, but the merge into the uncommitted copies ' + (f'stopped ({failed})' if failed else 'met a newer edit')
                             + '; ' + (unfinished(main_root) or 'nothing is left to do'))
    except SystemExit as e:  # printed here, since a stop held meanwhile ends the process at the unblock
        print(e.code, file=sys.stderr, flush=True)
        raise SystemExit(1)
    finally:
        sys.stdout.flush()
        signal.pthread_sigmask(signal.SIG_UNBLOCK, HELD)


def recovery(main_root):
    """The landing beside uncommitted plan copies that has not finished: None without its PENDING folder, else (folder, its
    state or None when unreadable, side, cmds, hand): the saved side that finishes it, None when master is at neither of
    its tips but for commits that leave these files alone, the copies to replace by their saved text, and those whose
    text is neither the one they were set to nor that result, for a hand merge."""
    marker = main_root / git('rev-parse', '--git-path', PENDING, cwd=main_root).stdout.strip()
    if not marker.exists():
        return None
    try:
        st = json.loads((marker / 'state.json').read_text(encoding='utf-8'))
        st = st if isinstance(st, dict) and all(isinstance(st.get(k), str) for k in ('branch', 'old', 'new')) and isinstance(st.get('kept'), list) else None
    except (OSError, ValueError):
        st = None
    if st is None:
        return marker, None, None, [], []
    ok = lambda *args: git(*args, cwd=main_root, check=False).returncode == 0
    tip = next((t for t in (st['new'], st['old']) if ok('merge-base', '--is-ancestor', t, 'refs/heads/master')), None)
    if not tip or not ok('--literal-pathspecs', 'diff', '--quiet', tip, 'refs/heads/master', '--', *st['kept']):
        return marker, st, None, [], []
    side, cmds, hand = 'merged' if tip == st['new'] else 'orig', [], []
    for p in st['kept']:
        f, saved = main_root / p, marker / side / p
        now = f.read_bytes() if f.is_file() else None
        start = subprocess.run(['git', 'show', f'{tip}:{p}'], cwd=main_root, capture_output=True).stdout  # what the copy was set to
        if saved.is_file() and now != saved.read_bytes():  # none: saving stopped before any copy was set back, or the copy is done
            (cmds if now == start else hand).append(p)
    return marker, st, side, cmds, hand


def unfinished(main_root):
    """While a landing beside uncommitted plan copies has not finished (recovery()): why --finish refuses, with the commands
    that finish it, run at once in the main checkout; else None. The folder stays until every hand merge is done."""
    if not (found := recovery(main_root)):
        return None
    marker, st, side, cmds, hand = found
    rel = lambda x: os.path.relpath(x, main_root)
    rm = shlex.join(['rm', '-rf', '--', rel(marker)])
    if st is None:
        return f'{rel(marker)} is unreadable: compare the shared plan files with its orig and merged copies by hand, then {rm}'
    if not side:
        master = git('rev-parse', 'refs/heads/master', cwd=main_root).stdout.strip()
        return (f'{rel(marker)} records a landing of {st["branch"]} from {st["old"][:12]} to {st["new"][:12]}, but master is {master[:12]}: '
                f'restore the shared plan files from its orig or merged copies by hand, then {rm}')
    render = "python3 '00-Guidelines/13-Plan/plan.py' render"
    lines = [shlex.join(['cp', '--', rel(marker / side / p), p]) for p in cmds] + ([render] if side == 'merged' and not hand else []) + ([] if hand else [rm])
    saved = cmds + hand or [p for p in st['kept'] if (marker / side / p).is_file()]
    verb = 'moved master' if side == 'merged' else 'stopped before moving master'
    return (f'a landing of {st["branch"]} {verb}' + ((('; finish merging the landing into' if side == 'merged' else '; give back the edits of')
                                                     + f' the uncommitted copies of {", ".join(saved)}') if saved else ' and left its folder')
            + (f'; run there at once:\n  ' + '\n  '.join(lines) if lines else '')
            + (f'\n{"then " if lines else ""}merge {rel(marker)}/{side}/<file> into {", ".join(hand)} by hand, since they changed since, '
               f'and only then {render + " and " if side == "merged" else ""}{rm}' if hand else ''))


def contributor_advice(path, facts):
    return (f"not landed here: the maintainer lands it with /merge-pr, whose rebase leaves this branch outside master; once it has "
            f"landed, remove it by hand from the main checkout: `git worktree remove '{path}' && git branch -D {facts['branch'] or '<branch>'}`")


def unproved(path, main_root):
    """Why the landing run of the worktree at path does not cover its HEAD (05-testing.md, Landing Run), or '': what its own
    07-checks.py --landed misses, or for a pull request's worktree, whose code runs only sandboxed, that merge_pr.py's gates
    have not passed on that head."""
    if m := re.fullmatch(r'PR(\d+)', path.name):
        try:
            st = json.loads((main_root / f'.claude/merge-pr/{m[1]}.json').read_text())
            passed = st['passed'] is True and st['tested'] == git('rev-parse', 'HEAD', cwd=path).stdout.strip()
        except (OSError, ValueError, KeyError, TypeError):
            passed = False
        return '' if passed else f'the gates have not passed on this head: run `merge_pr.py gates {m[1]}`'
    tool = path / '96-Local Testing/07-checks.py'
    if not tool.is_file():  # a tree without the library's tests
        return ''
    run = subprocess.run([sys.executable, str(tool), '--landed'], cwd=path, capture_output=True, text=True)
    return f'the landing run is not complete on the files that land:\n{(run.stdout + run.stderr).strip()}' if run.returncode else ''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('path', nargs='?', default='.')
    parser.add_argument('--sync', action='store_true')
    parser.add_argument('--finish', action='store_true')
    parser.add_argument('--integration', action='store_true')
    parser.add_argument('--remove', action='store_true')
    parser.add_argument('--sessions', default=str(Path.home() / '.claude/sessions'), help=argparse.SUPPRESS)  # tests
    args = parser.parse_args()
    path = Path(git('rev-parse', '--show-toplevel', cwd=args.path).stdout.strip())
    main_root = Path(git('worktree', 'list', '--porcelain', cwd=path).stdout.split('\n', 1)[0].split(' ', 1)[1])
    if path == main_root:
        raise SystemExit('this is the main checkout, not a package worktree')
    inside = Path(os.getcwd()).resolve().is_relative_to(path)
    if (args.sync or args.finish or args.remove) and inside:
        raise SystemExit('--sync, --finish and --remove must run from outside the worktree, for example the main checkout')
    facts, applied = inspect(path), 0
    if args.finish:  # a merged branch would otherwise skip fast_forward and report DONE
        take_lock(main_root, exclusive=False)
        if why := unfinished(main_root):
            raise SystemExit(why)
        plan.LOCKS.pop().close()  # fast_forward takes it exclusively
    if (args.sync or args.finish) and not facts['merged'] and plan.role(path) == 'contributor':  # it would copy the pushed claim commit
        raise SystemExit('--sync and --finish are for the maintainer (git config compprog.role maintainer); ' + contributor_advice(path, facts))
    if args.sync or args.finish:
        applied = sync(path, facts, args.integration)
        facts = inspect(path)
        for line in overlaps(path, main_root):
            print('note     ' + line)
    if args.finish and not facts['merged']:
        if applied:  # the checks before landing ran on the old base (/finish step 7)
            raise SystemExit(f'master not fast-forwarded: the sync applied {applied} master commit(s), so the checks run before landing '
                             'are stale; rerun them on the rebased branch (the validator and `07-checks.py --landing`), then --finish')
        if facts['dirty'] or facts['behind']:
            raise SystemExit('cannot fast-forward master: worktree dirty or still behind master')
        current = git('branch', '--show-current', cwd=main_root).stdout.strip()
        if current != 'master':
            raise SystemExit(f'the main checkout has {current or "a detached HEAD"} checked out, not master; switch it to master and rerun')
        if why := unproved(path, main_root):
            raise SystemExit('master not fast-forwarded: ' + why)
        fast_forward(main_root, facts['branch'], args.sessions)
        plan.LOCKS.pop().close()  # the report and the removal write no plan file
        facts = inspect(path)
    problems = report(path, facts)
    if problems:
        print('\nNOT DONE')
        for p in problems:
            print(' - ' + p)
        return 1
    print('\nDONE: this worktree can be removed')
    if args.remove or args.finish:
        remove(path, main_root, facts)
    else:
        print(f'remove with `--remove` (or `--finish`) from the main checkout')
    return 0


if __name__ == '__main__':
    sys.exit(main())
