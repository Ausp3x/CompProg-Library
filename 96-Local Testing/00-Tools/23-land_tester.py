#!/usr/bin/env python3
"""Checks for .claude/skills/finish/land.py, landing a package's plan entries beside live sessions (/finish step 7).

Synthetic repositories live in per-test temporary directories, with global and system git config at /dev/null and the
role `maintainer`. Each holds a stub 00-Guidelines/13-Plan/plan.py: `render` writes 01-prompts.md and 00-index.md
from packages.json with a version tag below a marker line, keeping the text above it (a package without `status`
makes it fail), `check` prints one error per package
marked `bad` or holding a follow-up with `BAD`. Its working copy is edited to another tag, so a landing that renders
with anything but the committed plan.py shows. A stub pre-commit hook refuses staged files that differ from their
working copies, as the real one does, and on request refuses every commit (REFUSE) or one whose packages.json holds
a word (HOOK_BAD), commits to master from inside the
hook once (MOVE_ONCE) or every time (MOVE_ALWAYS), stages a file in the main checkout (STAGE) or touches a file and
sleeps (SLEEP); a reference-transaction hook takes index.lock once master moves (LOCK_AFTER). Live sessions are
session records naming a running sleeping Python process with its real start time.

Fixture of test_land (packages and the rule each takes):
OWN (the landing package) lands; ENDED (finish-log line committed before land.py, without packages.json; a handoff of
ENDEDX does not count) lands its changes; LIVE (a live session is named after it) holds its note while its filed
follow-up lands; TOKEN (a live session named "fix TOKEN today"), STARTED (a .claude/finish/STARTED.start.json), PAUSED
(a .claude/pause/PAUSED-x.md handoff), PROTO (a .claude/finish/PROTO-proto folder), LEDGER (a .claude/finish/LEDGER.txt),
NORMAL (landed with packages.json), REL (landed before land.py, then again with packages.json) and TOOL (landed by a
land.py commit, trailer Landed-by) hold their notes although each but NORMAL and TOOL landed without packages.json; a
session named "ENDEDX work", a ledger ENDEDX.txt and leftover ENDED.facts.txt and ENDED.since-review.diff do not hold
ENDED; REWORD (a follow-up reworded, an unrelated one filed) lands the
filed line and holds the rewording; CLOSE (a follow-up closed, another filed) the same; ORDER (follow-ups swapped) and
DUP (a follow-up repeated) are held; NEW (a new package) lands after its predecessor; REVIEWED (a
.claude/finish/REVIEWED.review.json) holds its note. finish-log.tsv: OWN's new line after its old one lands in its place and its
appended line at the end, OTHER's new line and TOKEN's changed line are reported held; --since names the commit before TOOL's.
Sessions: a stale start time, a dead pid, a record in another directory, one in a linked worktree of the repository
and the landing session itself get no notice; each other one gets one by name, else session id, with its session id.

Oracles: expected committed files written out here from each fixture; SHA-256 of every working-copy file before and
after; `git diff --cached`; `git worktree list` and the scratch folders left under .claude/finish; for the random
rounds each follow-up line's generated origin (kept, closed, reworded, filed) and each package's role, never the
similarity measure.

Feature map:
classification, committed content, rendering by the committed plan.py, notices, untouched working copies, index sync and
cleanup -> test_land; removals with and without their retired id, a live package's retired removal, a top-level change,
the own removal without its retired id and a lost own finish-log line refused -> test_removal; filings and ended entries plan.py fails with held, the
rest landed; a new own package plan.py fails with stops -> test_check_holds; plan.py errors already at HEAD are the
baseline -> test_head_errors; --dry-run moves nothing and reports unreadable records and uncommitted own files
(evidence, targets, support targets, review record without the shared files, --exclude) and a hand edit of the
root 00-index.md held -> test_dry_run; nothing to land, a `retired` list kept
-> test_nothing; the finish-log merge (own lines in their places within a changed block, a repeated line counted,
every base line lost or changed kept and held, the own one's stopping the landing, other keys' new lines held) -> test_log_lines; refusals (staged shared file, unset and contributor role, not on master, detached HEAD, linked
worktree, unknown id, a --since that is no commit, unreadable session record, uncommitted own file) -> test_refusals;
no --since, and a landing run 07-checks.py --landed calls incomplete for the files committed since it -> test_landing_run;
a branch key lands its finish-log line, and one whose line was lost is refused with that reason -> test_branch_key;
--fields without a package: a named field lands from an open package's entry, the entry's other fields stay held and
filings land, --message, a named follow-up list, a field added and one removed, a check or hook failure on a named field
stops while a filing's is held, another live session's change of the entry named in the reason, a field without a change
refused, an ended entry whole, a key without --fields refused -> test_fields; a stopped --finish's PENDING folder and a
running landing's lock refuse, dry run included, the lock shared with another land.py and held against --finish while
land.py runs, one that waited for a landing reads the plan after it, no flock, Windows (no fcntl, no SIGHUP) and an invalid plan refuse
-> test_pending; landings and commits beside a loop of saves all succeed -> test_beside_saves; the guard refuses an edit of a
plan file set back by a landing, not one waiting for a hand merge, and a landing's journal line is no session's change ->
test_journal_writers, test_journal; text outside a rendered block held, landed with
--with-text -> test_with_text; a hook refusal holds every filing for one more try, one on the own entry stops ->
test_hook_holds; a SIGTERM or SIGHUP after master moved still finishes the report -> test_stop_after_move; a hook refusal, a render
failing on the own entry and at HEAD leave master, index and worktrees as they were -> test_failures; master moved
once: rebuilt on it; moved every time: stops after three tries -> test_master_moved; index.lock held before the
fast-forward: nothing moves; taken right after it: master moved, the report names the recovery command, which works ->
test_reset_blocked; an index entry another session stages meanwhile is kept -> test_index_kept; SIGTERM cleans up,
SIGKILL leaves a folder the next run removes -> test_signals; plan.py's journal: a live other process's line holds an
ended package even under a session id /clear replaced, and so do its unsure line and a line without a process by a
live other session's id; the landing session's lines (by session id, and by process under an old id with its record
in the checkout), a dead session's and malformed lines do not, the landing session's own change lands an entry and its
unsure line does not -> test_journal; plan.py save (inside and outside Claude Code) and the guard hook's Edit (valid
JSON, replace_all, invalid JSON after it, a region spanning two entries, ids the new text names) and Write (valid, and
invalid with every id of both texts), and a Bash command through shell.py pre and post (valid JSON, invalid JSON,
invalid to invalid, back to valid, no change; marked unsure), record the entries they change; ids another process
journals during a command are left out, one journaled before it is not; pruning drops ended processes' lines and
week-old lines without a process -> test_journal_writers; two concurrent landings -> test_concurrent; a move held
and base order kept -> test_move_held; random classification rounds with held ids and the landed and held lists ->
test_random; the real repository's dry run (full and stress; other sessions edit its working copy meanwhile, so the
fixture tests prove it untouched) -> test_real_dry_run.
quick: test_land, test_refusals, test_random (20 rounds). full: everything, 200 random rounds. stress: --rounds R
(default 20) times 100 random rounds. Modes and seeds also come from CP_TEST_MODE and CP_TEST_SEED."""
import copy
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()
import _00_tool_tests  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LAND = ROOT / '.claude/skills/finish/land.py'
PLAN, LOG = '00-Guidelines/13-Plan/packages.json', '00-Guidelines/13-Plan/finish-log.tsv'
ENV = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_SYSTEM='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t',
           GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', CLAUDE_CODE_SESSION_ID='self-session')
MODE, SEED, ROUNDS = 'full', 42, 20
QUICK = {'test_land', 'test_refusals', 'test_random'}
FAILING = 'plan.py fails with it'
FILED = 'worktree.py --finish refuses beside uncommitted plan edits'
WORDS = ['coverage', 'mutation sample', 'benchmark rows', 'evidence links', 'limits section', 'judge sources']
OTHER = ['flaky gate tests on a loaded machine', 'stress peaks of the tester', 'grab drops a variable template type']
STUB = '''import json, sys
from pathlib import Path
TAG = {tag!r}
root = Path.cwd()
d = json.loads((root / '00-Guidelines/13-Plan/packages.json').read_text())
if sys.argv[1:] == ['check']:
    bad = [p['id'] for p in d['packages'] if p.get('bad') or any('BAD' in x for x in p.get('followups', []))]
    print('\\n'.join('Bad package: ' + i for i in bad) or 'plan check: ok')
    sys.exit(1 if bad else 0)
lines = [f"{{p['id']}} {{p['status']}} {{p.get('note', '')}} {{len(p.get('followups', []))}}" for p in d['packages']]
MARK = '<!-- plan -->\\n'
for name, gen in (('01-prompts.md', TAG + '\\n' + '\\n'.join(lines) + '\\n'), ('00-index.md', TAG + ' ' + str(len(lines)) + '\\n')):
    old = (root / name).read_text() if (root / name).exists() else ''
    (root / name).write_text((old.split(MARK)[0] if MARK in old else '') + MARK + gen)
'''
HOOK = '''#!/bin/sh
[ -n "$REFUSE" ] && { echo "refused by the hook"; exit 1; }
[ -n "$HOOK_BAD" ] && git show ":00-Guidelines/13-Plan/packages.json" | grep -q "$HOOK_BAD" && { echo "hook refuses $HOOK_BAD"; exit 1; }
for f in $(git diff --cached --name-only); do
  [ -f "$f" ] && ! git diff --quiet -- "$f" && { echo "staged $f differs from its working copy"; exit 1; }
done
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX
[ -n "$STAGE" ] && git -C "$MAIN" add -- "$STAGE"
[ -n "$SLEEP" ] && { touch "$SLEEP"; sleep 2; }
if [ -n "$MOVE_ALWAYS" ] || { [ -n "$MOVE_ONCE" ] && [ ! -e "$MOVE_ONCE" ]; }; then
  [ -n "$MOVE_ONCE" ] && touch "$MOVE_ONCE"
  git -C "$MAIN" -c core.hooksPath=/dev/null commit -q --allow-empty -m "moved meanwhile"
fi
exit 0
'''
REFS = '''#!/bin/sh
input=$(cat)
[ "$1" = committed ] && [ -n "$LOCK_AFTER" ] && echo "$input" | grep -q ' refs/heads/master$' && touch "$MAIN/.git/index.lock"
exit 0
'''


def pkg(i, status='verified', note='', followups=None, **extra):
    return {'id': i, 'status': status, 'note': note, **({'followups': followups} if followups else {}), **extra}


def git(repo, *args, check=True, env=ENV):
    run = subprocess.run(['git', *args], cwd=repo, capture_output=True, text=True, env=env)
    if check and run.returncode:
        raise AssertionError(f'git {args}: {run.stderr}')
    return run.stdout


def dump(d):
    return json.dumps(d, indent=2, ensure_ascii=False) + '\n'


MARK = '<!-- plan -->\n'


def render(packages, tag):
    lines = [f"{p['id']} {p['status']} {p.get('note', '')} {len(p.get('followups', []))}" for p in packages]
    return MARK + tag + '\n' + '\n'.join(lines) + '\n', MARK + f'{tag} {len(lines)}\n'


def start_time(pid):
    stat = Path(f'/proc/{pid}/stat').read_text()
    return stat[stat.rindex(')') + 2:].split()[19]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='cp-land-'))
        self.repo, self.sessions = self.tmp / 'main', self.tmp / 'sessions'
        self.sessions.mkdir()
        self.sleepers, self.env = [], {}

    def tearDown(self):
        for p in self.sleepers:
            p.kill()
            p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, files):
        for rel, text in files.items():
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / rel).write_text(text)

    def commit(self, files, msg, trailer=None):
        self.write(files)
        git(self.repo, 'add', '--', *files)
        git(self.repo, '-c', 'core.hooksPath=/dev/null', 'commit', '-q', '-m', msg, *(['--trailer', trailer] if trailer else []))

    def plan(self, packages, **top):
        return dump({'models': {'opus': 'x'}, **top, 'packages': packages})

    def init(self, packages, log='date\tkey\n', **top):
        self.repo.mkdir()
        git(self.repo, 'init', '-q', '-b', 'master')
        git(self.repo, 'config', 'compprog.role', 'maintainer')
        hooks = self.tmp / 'hooks'
        hooks.mkdir()
        for name, text in (('pre-commit', HOOK), ('reference-transaction', REFS)):
            (hooks / name).write_text(text)
            (hooks / name).chmod(0o755)
        git(self.repo, 'config', 'core.hooksPath', str(hooks))
        prompts, index = render(packages, 'v1')
        self.commit({PLAN: self.plan(packages, **top), LOG: log, '01-prompts.md': prompts, '00-index.md': index,
                     '00-Guidelines/13-Plan/plan.py': STUB.format(tag='v1'),
                     '.gitignore': '.claude/finish/\n.claude/pause/\n.claude/worktrees/\n'}, 'base')
        (self.repo / '00-Guidelines/13-Plan/plan.py').write_text(STUB.format(tag='v2-uncommitted'))

    def session(self, name, cwd=None, stale=False, dead=False, drop=None, sid=None, pid=None):
        """A session record naming a new running sleeping process, or the process pid; its record."""
        if pid is None:
            p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'])
            self.sleepers.append(p)
            pid = p.pid
        rec = {'pid': pid, 'procStart': str(int(start_time(pid)) + (7 if stale else 0)), 'cwd': str(cwd or self.repo), 'name': name,
               'sessionId': sid or f'{name}-session'}
        rec.pop(drop, None)
        if dead:
            p.kill()
            p.wait()
        (self.sessions / f'{pid}.json').write_text(json.dumps(rec))
        return rec

    def args(self, own, extra, root=None):
        (self.tmp / 'msg').write_text('land it\n')
        return ([sys.executable, str(LAND), own, '--root', str(root or self.repo), '--sessions', str(self.sessions),
                 *([] if '--dry-run' in extra else ['--message-file', str(self.tmp / 'msg')]),
                 *([] if {'--dry-run', '--since'} & {*extra} else ['--since', 'HEAD']), *extra],
                dict(ENV, MAIN=str(self.repo), **self.env))

    def land(self, own, *extra, root=None):
        cmd, env = self.args(own, extra, root)
        return subprocess.run(cmd, capture_output=True, text=True, env=env)

    def spawn(self, own, *extra):
        cmd, env = self.args(own, extra)
        return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)

    def snapshot(self):
        return {str(p.relative_to(self.repo)): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.repo.rglob('*')
                if p.is_file() and '.git' not in p.parts}

    def committed(self, rel, rev='HEAD'):
        return git(self.repo, 'show', f'{rev}:{rel}')

    def packages(self):
        return json.loads(self.committed(PLAN))['packages']

    def head(self):
        return git(self.repo, 'rev-parse', 'HEAD').strip()

    def scratch(self):
        return sorted(p.name for p in (self.repo / '.claude/finish').glob('land-*'))

    def assertClean(self):
        """No land.py worktree or scratch folder left, nothing staged."""
        self.assertNotIn('/land-', git(self.repo, 'worktree', 'list'))
        self.assertEqual(self.scratch(), [])
        self.assertEqual(git(self.repo, 'diff', '--cached', '--name-only'), '')

    def assertUnmoved(self, run, head, before, text):
        self.assertNotEqual(run.returncode, 0)
        self.assertIn(text, run.stderr)
        self.assertEqual((self.head(), self.snapshot()), (head, before))
        self.assertClean()


class Land(Base):
    def fixture(self):
        notes = ['OWN', 'ENDED', 'LIVE', 'TOKEN', 'STARTED', 'PAUSED', 'PROTO', 'LEDGER', 'NORMAL', 'TOOL', 'REL', 'REVIEWED']
        base = [pkg(i, note='a') for i in notes] + [
            pkg('REWORD', followups=['Contributor flow end-to-end dry run against a bare remote']),
            pkg('CLOSE', followups=['Limits recheck of the evidence', 'keep this one']), pkg('ORDER', followups=['x one', 'y two']),
            pkg('DUP', followups=['same line']), pkg('LAST')]
        base[0]['followups'] = ['close me']
        self.init(base)
        log = 'date\tkey\nd0\tOWN\told\n' + ''.join(f'd1\t{i}\tx\n' for i in ('ENDED', 'TOKEN', 'STARTED', 'PAUSED', 'PROTO', 'LEDGER', 'REL', 'REVIEWED'))
        self.commit({LOG: log}, 'landings before land.py, without their plan entries')
        B = {p['id']: p for p in base}
        B['NORMAL']['note'] = 'landed'
        log += 'd2\tNORMAL\tx\nd2\tREL\tx\n'
        self.commit({PLAN: self.plan(base), LOG: log}, 'NORMAL and REL land with their plan entries')
        log += 'd3\tTOOL\tx\n'
        self.commit({LOG: log}, 'TOOL: plan entries', trailer='Landed-by: land.py')
        work = copy.deepcopy(base)
        W = {p['id']: p for p in work}
        for i in notes[1:]:
            W[i]['note'] = 'changed'
        W['OWN'].pop('followups')
        W['OWN']['note'] = 'done'
        W['ENDED']['followups'] = ['ended filed']
        W['LIVE']['followups'] = ['filed on LIVE']
        W['REWORD']['followups'] = ['Contributor flow end-to-end dry run against a local bare remote', FILED]
        W['CLOSE']['followups'] = ['keep this one', FILED]
        W['ORDER']['followups'] = ['y two', 'x one']
        W['DUP']['followups'] = ['same line', 'same line']
        W['LAST']['followups'] = ['filed on LAST']
        work.insert(2, pkg('NEW', status='planned'))
        self.write({PLAN: self.plan(work), LOG: log.replace('d1\tTOKEN\tx', 'd1\tTOKEN\ty').replace('d0\tOWN\told\n', 'd0\tOWN\told\nd0\tOWN\tnew\n')
                    + 'd4\tOTHER\tz\nd4\tOWN\tw\n',
                    '.claude/finish/LEDGER.txt': 'row\n', '.claude/finish/ENDEDX.txt': 'row\n', '.claude/finish/ENDED.facts.txt': 'x\n',
                    '.claude/finish/ENDED.since-review.diff': 'x\n',
                    '.claude/finish/STARTED.start.json': '{}\n', '.claude/finish/PROTO-proto/draft.hpp': 'x\n',
                    '.claude/finish/REVIEWED.review.json': '{}\n',
                    '.claude/pause/PAUSED-handoff.md': 'x\n', '.claude/pause/ENDEDX-handoff.md': 'a handoff of a longer id\n'})
        git(self.repo, 'worktree', 'add', '-q', '--detach', str(self.repo / '.claude/worktrees/W1'))
        self.session('LIVE')
        self.session('fix TOKEN today')
        self.session('ENDEDX work')
        self.session('OTHERSESSION')
        self.session('NORMAL', stale=True)
        self.session('LEDGER', cwd=self.tmp)
        self.session('ENDED', dead=True)
        self.session('INWORKTREE', cwd=self.repo / '.claude/worktrees/W1')
        self.recs = {'OTHERSESSION': self.session('OTHERSESSION2'), 'tester': self.session('tester', cwd=self.tmp, pid=os.getpid())}
        self.session('ENDED', sid='self-session')  # the landing session (CLAUDE_CODE_SESSION_ID): its name holds back nothing, no notice
        self.session('', sid='anon-session')  # no name: its notice goes by session id
        expect = copy.deepcopy(base)
        E = {p['id']: p for p in expect}
        E['OWN'] = W['OWN']
        E['ENDED'] = W['ENDED']
        E['LIVE']['followups'] = ['filed on LIVE']
        E['LAST']['followups'] = ['filed on LAST']
        E['REWORD']['followups'] = E['REWORD']['followups'] + [FILED]
        E['CLOSE']['followups'] = E['CLOSE']['followups'] + [FILED]
        expect = [E[p['id']] for p in expect]
        expect.insert(2, pkg('NEW', status='planned'))
        return log, expect

    def test_land(self):
        log, expect = self.fixture()
        before, head = self.snapshot(), self.head()
        run = self.land('OWN', '--since', git(self.repo, 'rev-parse', 'HEAD~1').strip())
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        rep = json.loads(run.stdout)
        self.assertEqual((git(self.repo, 'rev-parse', 'HEAD~1').strip(), rep['commit']), (head, self.head()))
        self.assertEqual(json.loads(self.committed(PLAN)), {'models': {'opus': 'x'}, 'packages': expect})
        self.assertEqual(self.committed(LOG), log.replace('d0\tOWN\told\n', 'd0\tOWN\told\nd0\tOWN\tnew\n') + 'd4\tOWN\tw\n')  # in place
        self.assertEqual(rep['finish_log'], ['d0\tOWN\tnew', 'd4\tOWN\tw'])
        self.assertEqual((self.committed('01-prompts.md'), self.committed('00-index.md')), render(expect, 'v1'))
        self.assertEqual(git(self.repo, 'log', '-1', '--format=%(trailers:key=Landed-by,valueonly)').strip(), 'land.py')
        self.assertEqual(self.snapshot(), before)
        self.assertClean()
        held = {(i, 'note', 'package not ended') for i in ('LIVE', 'TOKEN', 'STARTED', 'PAUSED', 'PROTO', 'LEDGER', 'NORMAL', 'TOOL', 'REL',
                                                          'REVIEWED')}
        held |= {(i, 'followups', 'package not ended') for i in ('REWORD', 'CLOSE', 'ORDER', 'DUP')}
        held |= {('OTHER', 'finish-log line', 'not the landing package'), ('TOKEN', 'finish-log line', 'not the landing package'),
                 ('TOKEN', 'finish-log line removed or changed', 'land it by hand')}
        self.assertEqual({tuple(h) for h in rep['held']}, held)
        self.assertEqual({tuple(x) for x in rep['landed']},
                         {('OWN', 'entry', 'own package'), ('ENDED', 'entry', 'package ended'), ('NEW', 'new package', 'filing')}
                         | {(i, '1 follow-up(s) filed', 'filing') for i in ('LIVE', 'LAST', 'REWORD', 'CLOSE')})
        self.assertEqual((rep['index_kept'], rep['head_errors']), ([], []))
        names = ('ENDEDX work', 'LIVE', 'OTHERSESSION', 'OTHERSESSION2', 'anon-session', 'fix TOKEN today')
        self.assertEqual(sorted((n['to'], n['session']) for n in rep['notices']),  # by name, else session id; the id beside it
                         [(n, n if n.endswith('-session') else f'{n}-session') for n in names])
        self.assertTrue(all(x in n['message'] for n in rep['notices'] for x in ('land it', 'TOOL: plan entries', 'REWORD', 'land.py')))

    def test_removal(self):
        self.init([pkg('A'), pkg('B'), pkg('C'), pkg('D'), pkg('E'), pkg('F')], retired=['Z'])
        self.commit({LOG: 'date\tkey\nd1\tB\tx\nd1\tC\tx\nd1\tF\tx\n'}, 'B, C and F landed before land.py')
        self.session('F')
        self.write({PLAN: self.plan([pkg('A', note='x'), pkg('D'), pkg('E')], retired=['Z', 'B', 'D', 'F'], models={'opus': 'changed'})})
        run = self.land('A')
        self.assertEqual(run.returncode, 0, run.stderr)
        rep = json.loads(run.stdout)
        self.assertEqual(json.loads(self.committed(PLAN)), {'models': {'opus': 'x'}, 'retired': ['Z', 'B'],
                                                            'packages': [pkg('A', note='x'), pkg('C'), pkg('D'), pkg('E'), pkg('F')]})
        self.assertEqual({tuple(h) for h in rep['held']}, {('C', 'removed', 'its id is not retired'), ('F', 'removed', 'package not ended'),
                                                           ('-', 'retired', 'ids whose removal does not land'),
                                                           ('-', 'models', 'a top-level change: land it by hand')})
        self.assertIn(['B', 'removed and retired', 'package ended'], rep['landed'])
        self.write({PLAN: self.plan([pkg('C'), pkg('D'), pkg('E'), pkg('F')], retired=['Z', 'B'])})
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('A'), head, before, "A's own change cannot land: removed (its id is not retired)")
        self.write({PLAN: self.plan([pkg('C'), pkg('D'), pkg('E'), pkg('F')], retired=['Z', 'B', 'A'])})
        rep = json.loads(self.land('A').stdout)
        self.assertIn(['A', 'removed and retired', 'own package'], rep['landed'])
        self.assertEqual(json.loads(self.committed(PLAN)), {'models': {'opus': 'x'}, 'retired': ['Z', 'B', 'A'],
                                                            'packages': [pkg('C'), pkg('D'), pkg('E'), pkg('F')]})
        self.write({LOG: 'date\tkey\nd1\tB\tx\nd2\tC\tnew\n'})  # an old copy without C's line, then C's new one: refused
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('C'), head, before,
                           "C's own change cannot land: finish-log line removed or changed (the working copy lacks it: put it back)")

    def test_check_holds(self):
        self.init([pkg('A'), pkg('B'), pkg('E'), pkg('F')])
        self.commit({LOG: 'date\tkey\nd1\tE\tx\n'}, 'E landed before land.py')
        self.write({PLAN: self.plan([pkg('A', note='x'), pkg('NEW1', status='planned'), pkg('BAD', status='planned', bad=True),
                                     pkg('B', followups=['BAD line']), pkg('E', note='e', bad=True), pkg('F', followups=['fine']),
                                     {'id': 'NOSTATUS'}])})
        run = self.land('A')
        self.assertEqual(run.returncode, 0, run.stderr)
        rep = json.loads(run.stdout)
        self.assertEqual(self.packages(), [pkg('A', note='x'), pkg('NEW1', status='planned'), pkg('B'), pkg('E'), pkg('F', followups=['fine'])])
        self.assertEqual(rep['held'], [['BAD', 'new package', FAILING], ['B', '1 follow-up(s) filed', FAILING], ['E', 'entry', FAILING],
                                       ['NOSTATUS', 'new package', FAILING]])
        P = json.loads((self.repo / PLAN).read_text())
        P['packages'].insert(1, pkg('OWN2', status='planned', bad=True))
        self.write({PLAN: dump(P), LOG: self.committed(LOG) + 'd9\tOWN2\tx\n'})
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('OWN2'), head, before, "plan.py fails with OWN2's own changes")

    def test_head_errors(self):
        self.init([pkg('A'), pkg('X', bad=True)])
        self.write({PLAN: self.plan([pkg('A', note='x'), pkg('X', bad=True), pkg('Y', status='planned', bad=True)])})
        rep = json.loads(self.land('A').stdout)
        self.assertEqual(rep['head_errors'], ['plan.py check: Bad package: X'])
        self.assertEqual(rep['held'], [['Y', 'new package', FAILING]])
        self.assertEqual(self.packages(), [pkg('A', note='x'), pkg('X', bad=True)])

    def test_dry_run(self):
        self.fixture()
        self.commit({'tools/s.py': 's\n', 'tools/x.py': 'x\n', 'T.hpp': 't\n'}, 'package files')
        self.session('BROKEN', drop='procStart')
        P = json.loads((self.repo / PLAN).read_text())
        P['packages'][0] |= {'evidence': ['Docs/own.md'], 'targets': ['T.hpp'], 'support_targets': ['tools/s.py']}
        self.write({PLAN: dump(P), 'Docs/own.md': 'draft\n', 'tools/s.py': 's2\n', 'tools/a.py': 'a\n', 'tools/x.py': 'x2\n',
                    '.claude/finish/OWN.review.json': json.dumps({'files': {'tools/a.py': '0', 'tools/x.py': '0', '00-index.md': '0'}}),
                    '00-index.md': 'a topic table edited by hand\n' + (self.repo / '00-index.md').read_text()})
        before, head = self.snapshot(), self.head()
        run = self.land('OWN', '--dry-run', '--exclude', 'tools/x.py')
        self.assertEqual(run.returncode, 0, run.stderr)
        rep = json.loads(run.stdout)
        self.assertEqual((rep['commit'], rep['notices']), (None, []))
        self.assertEqual(set(rep['own_uncommitted']), {'Docs/own.md', 'tools/s.py', 'tools/a.py'})
        self.assertEqual(len(rep['unreadable_sessions']), 1)
        self.assertEqual(set(rep['paths']), {PLAN, LOG, '01-prompts.md', '00-index.md'})
        self.assertIn(['-', '00-index.md text outside its rendered block', "rerun with --with-text 00-index.md when it is this package's"],
                      rep['held'])
        self.assertEqual((self.head(), self.snapshot()), (head, before))
        self.assertClean()

    def test_nothing(self):
        self.init([pkg('A'), pkg('B')], retired=[])
        rep, head = json.loads(self.land('A').stdout), self.head()
        self.assertEqual((rep['commit'], rep['paths'], rep['held'], self.head()), (None, [], [], head))

    def test_refusals(self):
        self.fixture()
        head = self.head()
        refuse = lambda text, *extra, root=None, own='OWN': self.assertIn(text, self.land(own, *extra, root=root).stderr)
        git(self.repo, 'add', PLAN)
        refuse('staged changes')
        git(self.repo, 'reset', '-q')
        for role in ('contributor', None):
            if role:
                git(self.repo, 'config', 'compprog.role', role)
            else:
                git(self.repo, 'config', '--unset', 'compprog.role')
            refuse('only the maintainer')
        git(self.repo, 'config', 'compprog.role', 'maintainer')
        git(self.repo, 'checkout', '-q', '-b', 'side')
        refuse('not on master')
        git(self.repo, 'checkout', '-q', '--detach')
        refuse('not on master')
        git(self.repo, 'checkout', '-q', 'master')
        refuse('not the main checkout', '--dry-run', root=self.repo / '.claude/worktrees/W1')
        refuse('no package NOPE', own='NOPE')
        refuse('--since deadbeef is not a commit', '--since', 'deadbeef')
        self.session('BROKEN', drop='procStart')
        refuse('unreadable')
        for f in self.sessions.glob('*.json'):
            if json.loads(f.read_text()).get('name') == 'BROKEN':
                f.unlink()
        self.write({'.claude/finish/OWN.review.json': json.dumps({'files': {'tools/a.py': '0'}}), 'tools/a.py': 'draft\n'})
        refuse('files of OWN not committed')
        self.assertEqual(self.head(), head)
        self.assertClean()

    def test_landing_run(self):
        """land.py asks this checkout's 07-checks.py --landed about the files committed since --since, the plan files and --exclude
        aside, and lands nothing while it fails; without such files, or in a dry run, it does not ask."""
        self.fixture()
        log = self.tmp / 'asked'
        self.commit({'96-Local Testing/07-checks.py': f'import sys\nopen({str(log)!r}, "a").write(repr(sys.argv[1:]))\nprint("MISSING x full g++")\nsys.exit("bad.py" in sys.argv)\n'}, 'tool')
        since = self.head()
        cmd = self.args('OWN', [])[0]
        run = subprocess.run([x for k, x in enumerate(cmd) if '--since' not in (x, cmd[k - 1])], capture_output=True, text=True, env=dict(ENV, **self.env))
        self.assertIn('land.py: --since is required', run.stderr)
        dry = self.land('OWN', '--dry-run')
        self.assertEqual((dry.returncode, log.exists(), json.loads(dry.stdout)['landing_run']), (0, False, 'not asked: --dry-run'))
        self.commit({'good.md': 'x\n', 'bad.py': 'x\n'}, 'OWN files')
        head, before = self.head(), self.snapshot()
        run = self.land('OWN', '--since', since)
        self.assertUnmoved(run, head, before, 'the landing run is not complete on the committed files')
        self.assertIn('MISSING x full g++', run.stderr)
        self.assertEqual(log.read_text(), "['--landed', '--changed', 'bad.py', 'good.md']")
        log.unlink()
        run = self.land('OWN', '--since', since, '--exclude', 'bad.py')
        self.assertEqual((run.returncode, log.read_text()), (0, "['--landed', '--changed', 'good.md']"), run.stderr)
        self.assertEqual(json.loads(run.stdout)['landing_run'], 'MISSING x full g++')

    def test_landing_run_not_asked(self):
        """A landing whose --since leaves no file to ask about says so in the report."""
        self.fixture()
        self.commit({'96-Local Testing/07-checks.py': 'raise SystemExit(1)\n'}, 'tool')
        run = self.land('OWN', '--since', self.head())
        self.assertEqual((run.returncode, json.loads(run.stdout)['landing_run']), (0, f'not asked: no file but the plan files is committed since {self.head()[:12]}'.replace(self.head()[:12], json.loads(run.stdout)['base'][:12])), run.stderr)

    def test_failures(self):
        self.fixture()
        before, head = self.snapshot(), self.head()
        self.env = {'REFUSE': '1'}
        self.assertUnmoved(self.land('OWN'), head, before, 'refused by the hook')
        self.env = {}
        P = json.loads((self.repo / PLAN).read_text())
        P['packages'][0].pop('status')
        self.write({PLAN: dump(P)})
        before = self.snapshot()
        run = self.land('OWN')
        self.assertUnmoved(run, head, before, "plan.py fails with OWN's own changes")
        self.assertIn('plan.py render: ', run.stderr)
        P['packages'][0]['status'] = 'verified'
        self.commit({PLAN: dump(P)}, 'a plan.py render cannot take')
        P['packages'][1].pop('status')
        self.commit({PLAN: dump(P)}, 'a plan.py render cannot take')
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('OWN'), head, before, 'plan.py render fails at HEAD')

    def test_master_moved(self):
        log, expect = self.fixture()
        self.env = {'MOVE_ONCE': str(self.tmp / 'moved-flag')}
        run = self.land('OWN')
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual(git(self.repo, 'log', '-1', '--format=%s', 'HEAD~1').strip(), 'moved meanwhile')
        self.assertEqual(self.packages(), expect)
        self.assertClean()
        self.env = {'MOVE_ALWAYS': '1'}
        P = json.loads((self.repo / PLAN).read_text())
        P['packages'][0]['note'] = 'again'
        self.write({PLAN: dump(P)})
        head = self.head()
        run = self.land('OWN')
        self.assertIn('master moved during each of 3 attempts', run.stderr)
        self.assertEqual(git(self.repo, 'log', '--format=%s', f'{head}..HEAD').split('\n')[:3], ['moved meanwhile'] * 3)
        self.assertEqual(self.packages(), expect)
        self.assertClean()

    def test_reset_blocked(self):
        log, expect = self.fixture()
        before, head = self.snapshot(), self.head()
        lock = self.repo / '.git/index.lock'
        lock.write_text('')
        run = self.land('OWN', '--lock-wait', '1')
        lock.unlink()
        self.assertUnmoved(run, head, before, 'index.lock stays held; nothing moved')
        self.env = {'LOCK_AFTER': '1'}
        run = self.land('OWN', '--lock-wait', '1')
        lock.unlink()
        self.assertEqual(run.returncode, 1, run.stderr)
        rep = json.loads(run.stdout)
        self.assertEqual((git(self.repo, 'rev-parse', 'HEAD~1').strip(), rep['commit']), (head, self.head()))
        self.assertIn('index reset failed', rep['error'])
        self.assertTrue(rep['notices'])
        self.assertNotEqual(git(self.repo, 'diff', '--cached', '--name-only'), '')
        subprocess.run(rep['recover'], shell=True, cwd=self.repo, check=True, env=ENV)
        self.assertEqual((self.snapshot(), self.packages()), (before, expect))
        self.assertClean()

    def test_index_kept(self):
        self.fixture()
        self.write({'01-prompts.md': 'edited by another session\n'})
        self.env = {'STAGE': '01-prompts.md'}
        before = self.snapshot()
        rep = json.loads(self.land('OWN').stdout)
        self.assertTrue(rep['commit'])
        self.assertEqual(rep['index_kept'], ['01-prompts.md'])
        self.assertEqual(git(self.repo, 'diff', '--cached', '--name-only'), '01-prompts.md\n')
        self.assertEqual(git(self.repo, 'show', ':01-prompts.md'), 'edited by another session\n')
        self.assertEqual(self.snapshot(), before)

    def test_signals(self):
        self.fixture()
        before, head = self.snapshot(), self.head()
        for sig in ('term', 'kill'):
            started = self.tmp / f'hook-{sig}'
            self.env = {'SLEEP': str(started)}
            proc = self.spawn('OWN')
            deadline = time.time() + 60
            while not started.exists() and proc.poll() is None and time.time() < deadline:
                time.sleep(0.05)
            if not started.exists():
                self.fail(proc.communicate())
            proc.terminate() if sig == 'term' else proc.kill()
            proc.communicate(timeout=60)
            time.sleep(2.5)  # the orphaned hook's sleep ends
            if sig == 'term':
                self.assertEqual((self.head(), self.snapshot()), (head, before))
                self.assertClean()
            else:
                self.assertEqual(len(self.scratch()), 1)
                self.env = {}
                self.assertEqual(self.land('OWN', '--dry-run').returncode, 0)
                self.assertEqual((self.head(), self.snapshot()), (head, before))
                self.assertClean()

    def test_concurrent(self):
        log, expect = self.fixture()
        head, runs = self.head(), [None, None]

        def go(k):
            runs[k] = self.land('OWN')
        threads = [threading.Thread(target=go, args=(k,)) for k in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual([r.returncode for r in runs], [0, 0], [r.stderr for r in runs])
        self.assertEqual(sorted(bool(json.loads(r.stdout)['commit']) for r in runs), [False, True])
        self.assertEqual(git(self.repo, 'rev-parse', 'HEAD~1').strip(), head)
        self.assertEqual(self.packages(), expect)
        self.assertClean()

    def test_journal(self):
        """Journal lines count by process, else by session id: a live other process holds an ended package even under a
        session id /clear replaced, and so do its unsure line and a line without a process by a live other session's id; the landing process's own
        change lands an entry, never by a line marked unsure (a Bash command's); dead, malformed and empty lines do
        nothing."""
        self.fixture()
        journal = self.repo / '.claude/hooks/.state/plan-journal.jsonl'
        journal.parent.mkdir(parents=True)
        other, me = self.recs['OTHERSESSION'], self.recs['tester']
        # the landing process's own record, in the checkout under its id from before a /clear: it is no other session
        me.update(cwd=str(self.repo), name='REL work', sessionId='old-id')
        (self.sessions / f'{me["pid"]}.json').write_text(json.dumps(me))
        lines = [{'session': 'self-session', 'ids': ['NORMAL']}, {'session': 'old-id', 'proc': [me['pid'], me['procStart']], 'ids': ['REL']},
                 {'session': 'ENDED-session', 'ids': ['ENDED']}, {'session': 'x', 'proc': [other['pid'], '1'], 'ids': ['ENDED']},
                 'not json', {'session': 'OTHERSESSION-session'},
                 {'session': 'y', 'proc': [other['pid'], other['procStart']], 'ids': ['ENDED', 'REL'], 'landed': True},
                 {'session': 'old-id', 'proc': [me['pid'], me['procStart']], 'ids': ['TOOL'], 'unsure': True}]
        journal.write_text(''.join((x if isinstance(x, str) else json.dumps(x)) + '\n' for x in lines))
        rep = json.loads(self.land('OWN', '--dry-run').stdout)
        for i in ('ENDED', 'NORMAL', 'REL'):  # NORMAL by the landing session's id, REL by its process
            self.assertIn([i, 'entry', 'package ended'], rep['landed'])
        self.assertIn(['TOOL', 'note', 'package not ended'], rep['held'])  # a Bash command's line is never the landing session's
        kept = journal.read_text()
        for d in ({'session': 'y', 'proc': [other['pid'], other['procStart']], 'ids': ['REL'], 'unsure': True},  # a live other
                  {'session': other['sessionId'], 'ids': ['REL']}):  # process's Bash line, a line without one by its session id
            journal.write_text(kept + json.dumps(d) + '\n')
            self.assertIn(['REL', 'note', 'package not ended'], json.loads(self.land('OWN', '--dry-run').stdout)['held'], d)
        with journal.open('a') as f:
            f.write(json.dumps({'session': 'before-clear', 'proc': [other['pid'], other['procStart']], 'ids': ['ENDED', 'X']}) + '\n')
        rep = json.loads(self.land('OWN').stdout)
        self.assertIn(['ENDED', '1 follow-up(s) filed', 'filing'], rep['landed'])
        self.assertIn(['ENDED', 'note', 'package not ended'], rep['held'])
        got = {p['id']: p for p in self.packages()}
        self.assertEqual((got['ENDED'], got['NORMAL']), (pkg('ENDED', note='a', followups=['ended filed']), pkg('NORMAL', note='changed')))

    def test_journal_writers(self):
        """plan.py's save, the guard hook's Edit and Write and the shell hook's Bash commands record the entries they change,
        with the session id."""
        for rel in ('.claude/hooks/guard.py', '00-Guidelines/13-Plan/plan.py'):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, self.tmp / rel)
        plan_json, journal = self.tmp / PLAN, self.tmp / '.claude/hooks/.state/plan-journal.jsonl'
        read = lambda: [(d['session'], d['ids']) for d in map(json.loads, journal.read_text().splitlines())] if journal.exists() else []
        spec = importlib.util.spec_from_file_location('plan_copy', self.tmp / '00-Guidelines/13-Plan/plan.py')
        plan = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plan)
        sid = os.environ.get('CLAUDE_CODE_SESSION_ID')
        self.addCleanup(lambda: os.environ.update(CLAUDE_CODE_SESSION_ID=sid) if sid else os.environ.pop('CLAUDE_CODE_SESSION_ID', None))
        plan_json.write_text(dump({'packages': [pkg('A', note='a1'), pkg('B', note='b1')]}))
        home, real_home = self.tmp / 'home', os.environ['HOME']
        self.addCleanup(os.environ.update, HOME=real_home)
        os.environ.pop('CLAUDE_CODE_SESSION_ID', None)
        os.environ['HOME'] = str(home)  # no session record above this process: outside Claude Code
        self.assertIsNone(plan.claude_process())
        plan.save(self.tmp, {'packages': [pkg('A', note='x'), pkg('B', note='b1')]})
        self.assertEqual(read(), [])  # neither a session id nor a process
        (home / '.claude/sessions').mkdir(parents=True)
        (home / f'.claude/sessions/{os.getpid()}.json').write_text('{}')
        self.assertEqual(plan.claude_process(), [os.getpid(), start_time(os.getpid())])
        os.environ['HOME'] = real_home
        os.environ['CLAUDE_CODE_SESSION_ID'] = 'S0'
        plan.save(self.tmp, {'packages': [pkg('A'), pkg('C')]})
        self.assertEqual(read(), [('S0', ['A', 'B', 'C'])])
        plan_json.write_text(dump({'packages': [pkg('A', note='a1'), pkg('B', note='b1')]}))
        guard = lambda tool, **inp: subprocess.run([sys.executable, str(self.tmp / '.claude/hooks/guard.py')], capture_output=True, text=True,
                                                   input=json.dumps({'tool_name': tool, 'session_id': 'S1',
                                                                     'tool_input': {'file_path': str(plan_json), **inp}})).stdout
        self.assertEqual(guard('Edit', old_string='"note": "b1"', new_string='"note": "b2"'), '')
        self.assertEqual(guard('Edit', old_string='"note": "a1"', new_string='"note": "a2'), '')  # leaves invalid JSON
        self.assertEqual(guard('Write', content=dump({'packages': [pkg('A', note='a1'), pkg('D')]})), '')
        self.assertEqual(guard('Edit', old_string='"status": "verified"', new_string='"status": "planned"', replace_all=True), '')
        text = plan_json.read_text()
        span = text[text.index('"note": "a1"'):text.index('"id": "B"') + len('"id": "B"')]
        self.assertEqual(guard('Edit', old_string=span, new_string='"note": "a3'), '')  # from A's note into B's id, invalid after
        self.assertEqual(guard('Edit', old_string='"note": "b1"', new_string='"note": "b2", {"id": "Q"'), '')  # names Q, invalid after
        self.assertEqual(guard('Write', content='{"packages": [{"id": "W"'), '')  # invalid: every id of both texts
        self.assertEqual(guard('Read'), '')
        self.assertEqual(read()[1:], [('S1', ['B']), ('S1', ['A']), ('S1', ['B', 'D']), ('S1', ['A', 'B']), ('S1', ['A', 'B']),
                                      ('S1', ['B', 'Q']), ('S1', ['A', 'B', 'W'])])
        git(self.tmp, 'init', '-q', '-b', 'master')
        for rel in ('.claude/hooks/shell.py', '.claude/hooks/consistency.py'):
            shutil.copy(ROOT / rel, self.tmp / rel)
        shell = lambda phase: subprocess.run([sys.executable, str(self.tmp / '.claude/hooks/shell.py'), phase], capture_output=True, text=True,
                                             input=json.dumps({'tool_name': 'Bash', 'tool_use_id': 't1', 'session_id': 'S2',
                                                               'tool_input': {'command': 'sed -i s/b1/b3/ packages.json'}}))
        for text, ids in ((dump({'packages': [pkg('A', note='a1'), pkg('B', note='b3')]}), ['B']), ('not json', ['A', 'B']),
                          ('still not json "id": "C"', ['C']), (dump({'packages': [pkg('A', note='a1'), pkg('B', note='b3')]}), ['A', 'B', 'C'])):
            shell('pre')
            plan_json.write_text(text)
            shell('post')
            self.assertEqual(read()[-1], ('S2', ids), text)
        flags = [json.loads(l).get('unsure') for l in journal.read_text().splitlines()]
        self.assertEqual(flags, [None] * 8 + [True] * 4)  # plan.py's and guard's lines are sure, a Bash command's unsure
        n = len(read())
        shell('pre')
        shell('post')  # nothing changed: nothing journaled
        self.assertEqual(len(read()), n)
        with journal.open('a') as f:  # another process's B before the command starts: B still counts for the command
            f.write(json.dumps({'session': 'OTHER', 'proc': [1, '0'], 'ids': ['B'], 't': time.time() - 1}) + '\n')
        shell('pre')  # another process journals A while the command runs: A is its edit, B this command's
        with journal.open('a') as f:
            f.write(json.dumps({'session': 'OTHER', 'proc': [1, '0'], 'ids': ['A'], 't': time.time() + 1}) + '\n')
        plan_json.write_text(dump({'packages': [pkg('A', note='a9'), pkg('B', note='b9')]}))
        shell('post')
        self.assertEqual(read()[-1], ('S2', ['B']))
        shell('pre')  # a landing by this session's own worktree.py --finish changed A: B alone is the command's
        plan.journal(self.tmp, {'packages': [pkg('A')]}, {'packages': [pkg('A', note='z')]}, 'S2', landed=True)
        plan_json.write_text(dump({'packages': [pkg('A', note='z'), pkg('B', note='b10')]}))
        shell('post')
        self.assertEqual([(d['ids'], d.get('landed')) for d in map(json.loads, journal.read_text().splitlines()[-2:])], [(['A'], {'A': plan.digest(pkg('A', note='z'))}), (['B'], None)])
        shell('pre')  # the same, but the command then edits the landed entry too: it is charged with it
        plan.journal(self.tmp, {'packages': [pkg('A', note='z')]}, {'packages': [pkg('A', note='z2')]}, 'S2', landed=True)
        plan_json.write_text(dump({'packages': [pkg('A', note='mine'), pkg('B', note='b10')]}))
        shell('post')
        self.assertEqual(read()[-1], ('S2', ['A']))
        os.environ.pop('CLAUDE_CODE_SESSION_ID')  # a landing outside Claude Code is recorded too
        os.environ['HOME'] = str(self.tmp / 'nobody')
        lines = journal.read_text().splitlines()
        plan.journal(self.tmp, {'packages': []}, {'packages': [pkg('A')]}, '', landed=True)
        self.assertEqual(len(journal.read_text().splitlines()), len(lines) + 1)
        journal.write_text('\n'.join(lines) + '\n')
        os.environ.update(CLAUDE_CODE_SESSION_ID='S0', HOME=real_home)
        folder = self.tmp / '.git' / plan.PENDING  # a landing keeps edits of plan files: refused where its commands overwrite them
        shutil.copy(ROOT / '00-Guidelines/13-Plan/worktree.py', self.tmp / '00-Guidelines/13-Plan/worktree.py')
        files = (PLAN, LOG, '01-prompts.md', '00-index.md')

        def commit(text):
            for f in files:
                (self.tmp / f).write_text(text if f != PLAN else dump({'packages': [pkg('A', note=text)]}))
            git(self.tmp, 'add', '--', *files)
            git(self.tmp, 'commit', '-q', '-m', text)
            return git(self.tmp, 'rev-parse', 'HEAD').strip()

        def edit(f=PLAN):
            return guard('Edit', file_path=str(self.tmp / f), old_string='set back', new_string='edited')
        tip = commit('set back')
        for f in files:
            (folder / 'merged' / f).parent.mkdir(parents=True, exist_ok=True)
            (folder / 'merged' / f).write_text('merged')
        state = json.dumps(dict(branch='b', old='0' * 40, new=tip, kept=list(files)))
        (folder / 'state.json').write_text(state)
        n = len(read())
        for f in files:
            self.assertIn(f'A landing by worktree.py --finish keeps the uncommitted edits of {f}', edit(f))
        self.assertEqual((edit('.claude/hooks/shell.py'), len(read())), ('', n))
        plan_json.write_text(plan_json.read_text() + '\n')  # changed since: a hand merge
        self.assertEqual(edit(), '')
        plan_json.write_text(plan_json.read_text()[:-1])
        (folder / 'state.json').write_text('{')  # unreadable: everything by hand
        self.assertEqual(edit(), '')
        (folder / 'state.json').write_text(state)
        self.assertNotEqual(edit(), '')
        commit('set back again')  # master took another change of these files: restored by hand
        self.assertEqual(edit(), '')
        shutil.rmtree(folder)
        kept = [x for x in read() if x[0] != 'OTHER']  # past PRUNE, an append drops the lines of ended processes and the
        with journal.open('a') as f:  # lines without a process older than a week
            for d in ({'session': 'gone', 'proc': [1, '0'], 'ids': ['Z'], 't': 0}, {'session': 'old', 'ids': ['Y'], 't': 0},
                      {'session': 'recent', 'ids': ['Y'], 't': time.time()}):
                f.write(json.dumps(d) + '\n')
        plan.PRUNE = 1
        os.environ['CLAUDE_CODE_SESSION_ID'] = 'S3'
        plan.journal(self.tmp, {'packages': [pkg('A')]}, {'packages': []}, 'S3')
        self.assertEqual(read(), kept + [('recent', ['Y']), ('S3', ['A'])])

    def test_branch_key(self):
        """A /finish without a package lands its finish-log lines under its branch name; a key with neither is refused."""
        self.init([pkg('A')])
        self.write({LOG: 'date\tkey\nd9\tfix-branch\tx\n'})
        run = self.land('fix-branch')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(self.committed(LOG), 'date\tkey\nd9\tfix-branch\tx\n')
        self.assertIn('no new finish-log line', self.land('other-branch').stderr)
        self.write({LOG: 'date\tkey\n'})  # its landed line lost, no new one: refused with the reason
        self.assertIn('its line on master is missing from the working copy: put it back', self.land('fix-branch').stderr)

    def test_fields(self):
        """A skill without a package (--fields) lands the fields it names beside held edits of the same entries."""
        base = [pkg('A', note='a', focus='old', followups=['close this one']), pkg('B', note='b', tiers=['x']), pkg('C'), pkg('E', note='e')]
        self.init(base)
        self.commit({LOG: 'date\tkey\nd1\tE\tx\n'}, 'E landed before land.py')
        rec = self.session('A')
        work = [pkg('A', note='live edit', focus='new', followups=[FILED]), {'id': 'B', 'status': 'partial', 'targets': ['t'], 'note': 'b2'},
                pkg('C', followups=['fine']), pkg('E', note='e2', focus='f')]
        self.write({PLAN: self.plan(work)})
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('reflect'), head, before, 'no package reflect in the plan')
        for bad in ('A:status', 'C:note,followups', 'NEW:note', 'A', ''):
            self.assertUnmoved(self.land('reflect', '--fields', bad), head, before, f'--fields {bad}: no uncommitted change of')
        journal = self.repo / '.claude/hooks/.state/plan-journal.jsonl'
        journal.parent.mkdir(parents=True)
        journal.write_text(json.dumps({'session': 'x', 'proc': [rec['pid'], rec['procStart']], 'ids': ['A']}) + '\n')
        before = self.snapshot()
        cmd, env = self.args('reflect', ['--dry-run'])
        cmd = [x for x in cmd if x != '--dry-run'] + ['--since', 'HEAD', '--message', 'Reflect: plan entries', '--fields', 'A:focus', 'B:targets,tiers']
        run = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        rep = json.loads(run.stdout)
        expect = [pkg('A', note='a', focus='new', followups=['close this one', FILED]), {'id': 'B', 'status': 'verified', 'targets': ['t'], 'note': 'b'}, work[2], work[3]]
        self.assertEqual(self.packages(), expect)
        self.assertEqual(self.committed(PLAN), self.plan(expect))  # the text too: a field the entry gains takes its place there
        self.assertEqual(self.committed('01-prompts.md'), render(expect, 'v1')[0])
        self.assertEqual({tuple(x) for x in rep['landed']}, {
            ('A', 'focus', 'named field; another live session changed this entry too'), ('A', '1 follow-up(s) filed', 'filing'),
            ('B', 'targets, tiers', 'named field'), ('C', '1 follow-up(s) filed', 'filing'), ('E', 'entry', 'package ended')})
        self.assertEqual({tuple(x) for x in rep['held']}, {('A', 'followups, note', 'package not ended'), ('B', 'note, status', 'package not ended')})
        self.assertEqual(git(self.repo, 'log', '-1', '--format=%s').strip(), 'Reflect: plan entries')
        self.assertEqual([n['to'] for n in rep['notices']], ['A'])
        self.assertEqual(self.snapshot(), before)
        self.assertClean()
        rep = json.loads(self.land('tidy', '--fields', 'A:followups').stdout)  # the whole list, its closed line gone
        self.assertEqual((self.packages()[0], [x[:2] for x in rep['landed']]), (pkg('A', note='a', focus='new', followups=[FILED]), [['A', 'followups']]))
        head = self.head()
        rep = json.loads(self.land('sweep', '--fields').stdout)  # nothing named, nothing filed
        self.assertEqual((rep['commit'], rep['landed'], self.head()), (None, [], head))
        work[1]['bad'] = True
        work[2]['followups'].append('a BAD line')
        self.write({PLAN: self.plan(work)})
        before = self.snapshot()
        self.assertUnmoved(self.land('reflect', '--fields', 'B:bad'), head, before, "plan.py fails with reflect's own changes")
        self.env = {'HOOK_BAD': 'live edit'}
        self.assertUnmoved(self.land('reflect', '--fields', 'A:note'), head, before, 'the commit hook refuses')
        self.env = {}
        rep = json.loads(self.land('reflect', '--fields', 'A:note').stdout)
        self.assertEqual((self.packages()[0], rep['held'][-1]), (work[0], ['C', '1 follow-up(s) filed', FAILING]))

    def test_pending(self):
        """A landing by worktree.py --finish, stopped (its PENDING folder) or running (its lock), refuses land.py."""
        self.init([pkg('A')])
        self.write({PLAN: self.plan([pkg('A', note='x')])})
        folder, head = self.repo / '.git/worktree-finish-pending', self.head()
        folder.mkdir()
        (folder / 'state.json').write_text(json.dumps(dict(branch='b', old='0' * 40, new=head, kept=[PLAN])))
        saved = folder / 'merged' / PLAN
        saved.parent.mkdir(parents=True)
        saved.write_text('merged\n')
        self.write({PLAN: self.committed(PLAN)})
        before = self.snapshot()
        for extra in ((), ('--dry-run',)):
            run = self.land('A', *extra)
            self.assertUnmoved(run, head, before, "may lack other sessions' edits: a landing of b moved master")
            self.assertIn(f'cp -- .git/worktree-finish-pending/merged/{PLAN} {PLAN}', run.stderr)
            self.assertIn('rm -rf -- .git/worktree-finish-pending', run.stderr)
        state = lambda **kw: (folder / 'state.json').write_text(json.dumps(dict(branch='b', old='0' * 40, new='0' * 40, kept=[PLAN]) | kw))
        self.commit({'own.txt': 'x\n'}, 'a session commits its own files, no plan file')
        self.assertIn(f'cp -- .git/worktree-finish-pending/merged/{PLAN} {PLAN}', self.land('A').stderr)
        state(old=head)  # stopped before master moved
        (folder / 'orig' / PLAN).parent.mkdir(parents=True)
        (folder / 'orig' / PLAN).write_text('orig\n')
        self.assertIn(f'cp -- .git/worktree-finish-pending/orig/{PLAN} {PLAN}', self.land('A').stderr)
        self.commit({PLAN: self.plan([pkg('A', note='landed since')])}, 'a plan file changed since')
        for tips in ({'old': head}, {'new': head}):
            state(**tips)
            run = self.land('A')
            self.assertIn('restore the shared plan files from its orig or merged copies by hand', run.stderr)
            self.assertNotIn('cp --', run.stderr)
        shutil.rmtree(folder)
        self.commit({PLAN: self.plan([pkg('A', note='landed since'), pkg('B')])}, 'B')
        self.write({PLAN: self.plan([pkg('A', note='x'), pkg('B', note='y')])})
        before, head = self.snapshot(), self.head()
        tools = self.tmp / 'tools'  # land.py beside a worktree.py another session is editing
        for rel in ('.claude/skills/finish/land.py', '00-Guidelines/13-Plan/plan.py'):
            (tools / rel).parent.mkdir(parents=True)
            shutil.copy(ROOT / rel, tools / rel)
        (tools / '00-Guidelines/13-Plan/worktree.py').write_text('def half(:\n')
        cmd, env = self.args('A', ())
        run = subprocess.run([cmd[0], str(tools / '.claude/skills/finish/land.py'), *cmd[2:]], capture_output=True, text=True, env=env)
        self.assertUnmoved(run, head, before, 'which hold the landing lock, does not load: SyntaxError')
        self.assertNotIn('Traceback', run.stderr)
        with open(f'{folder}.lock', 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            for extra in ((), ('--dry-run',)):
                self.assertUnmoved(self.land('A', *extra), head, before, 'another landing (worktree.py --finish or land.py) or a plan.py save runs in this checkout')
            p = self.spawn('A', '--fields', 'B:note')  # waits for a landing that brings B's note: the plan is read after it
            time.sleep(1)
            self.assertIsNone(p.poll())
            self.commit({PLAN: self.plan([pkg('A', note='landed since'), pkg('B', note='y')])}, 'the landing')
            self.write({PLAN: self.plan([pkg('A', note='x'), pkg('B', note='y')])})
            fcntl.flock(f, fcntl.LOCK_SH)  # another land.py
            self.assertIn('--fields B:note: no uncommitted change of B:note', p.communicate()[1])
            flag = self.tmp / 'committing'
            self.env = {'SLEEP': str(flag)}
            p = self.spawn('A')
            while not flag.exists() and p.poll() is None:
                time.sleep(0.02)
            with open(f'{folder}.lock', 'a') as g, self.assertRaises(BlockingIOError):
                fcntl.flock(f, fcntl.LOCK_UN)
                fcntl.flock(g, fcntl.LOCK_EX | fcntl.LOCK_NB)
            out, err = p.communicate()
        self.assertEqual((p.returncode, self.packages()), (0, [pkg('A', note='x'), pkg('B', note='y')]), err)
        self.assertClean()
        self.env = {}
        self.write({PLAN: self.plan([pkg('A', note='z'), pkg('B', note='y')])})
        before, head = self.snapshot(), self.head()
        cmd, env = self.args('A', ())
        for broken, why in (("import errno, fcntl\ndef flock(*a):\n    raise OSError(errno.ENOLCK, 'no locks')\nfcntl.flock = flock\n", 'no locks'),
                            ("import signal, sys\nsys.modules['fcntl'] = None\ndel signal.SIGHUP\n", 'fcntl')):  # as on Windows
            probe = broken + 'import runpy, sys\nsys.argv.pop(0)\nrunpy.run_path(sys.argv[0], run_name="__main__")\n'
            run = subprocess.run([cmd[0], '-c', probe, *cmd[1:]], capture_output=True, text=True, env=env)
            self.assertUnmoved(run, head, before, f'the landing lock {folder}.lock cannot be taken')
            self.assertIn(why, run.stderr)
            self.assertNotIn('Traceback', run.stderr)
        self.write({PLAN: '{'})
        before = self.snapshot()
        self.assertUnmoved(self.land('A'), head, before, 'is not valid JSON')

    def test_log_lines(self):
        """finish-log.tsv: the landing key's new lines land where the working copy has them, within a changed block too, a
        repeated line counts; every base line the working copy lacks or changed is kept and held, the landing key's too,
        which stops the landing; other keys' new lines are held."""
        spec = importlib.util.spec_from_file_location('land_copy', LAND)
        land = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(land)
        h, o1, o2, x, y, z = 'date\tkey\n', 'd1\tOWN\tpartial\n', 'd2\tOWN\tverified\n', 'd1\tX\tv\n', 'd3\tY\tv\n', 'd1\tZ\tv\n'
        gone = ('OWN', 'finish-log line removed or changed', 'the working copy lacks it: put it back')  # kept: the landing stops
        lost = lambda k: (k, 'finish-log line removed or changed', 'land it by hand')
        new = lambda k: (k, 'finish-log line', 'not the landing package')
        self.assertEqual(land.log_lines(h + o1 + x, h + o2 + x, 'OWN'), (h + o1 + o2 + x, [o2[:-1]], [gone]))  # a changed line
        x2 = 'd1\tX\tw\n'  # both lines of a block changed: each pair keeps its place
        self.assertEqual(land.log_lines(h + o1 + x, h + o2 + x2, 'OWN'), (h + o1 + o2 + x, [o2[:-1]], [gone, lost('X'), new('X')]))
        self.assertEqual(land.log_lines(h + o1, h + o1 + o1, 'OWN'), (h + o1 + o1, [o1[:-1]], []))
        self.assertEqual(land.log_lines(h + o1 + x, h + y + o1, 'OWN'), (h + o1 + x, [], [new('Y'), lost('X')]))
        self.assertEqual(land.log_lines(h + x + o1, h + x, 'OWN'), (h + x + o1, [], [gone]))
        self.assertEqual(land.log_lines(h + o1 + o2, h + o2, 'OWN'), (h + o1 + o2, [], [gone]))
        self.assertEqual(land.log_lines(h + x + o1, h + x + y, 'OWN'), (h + x + o1, [], [gone, new('Y')]))
        self.assertEqual(land.log_lines(h + x + o1 + z, h + x + o2, 'OWN'),  # an old copy restored, then a new line appended
                         (h + x + o1 + o2 + z, [o2[:-1]], [gone, lost('Z')]))
        self.assertEqual(land.log_lines(h + x + z, h + o2 + z, 'OWN'), (h + x + o2 + z, [o2[:-1]], [lost('X')]))  # base lines first
        rx = x * 120  # over 200 lines with a frequent one: no difflib junk heuristic in the outer matcher
        self.assertEqual(land.log_lines(h + rx + o1 + rx + x * 10, h + rx + o2 + rx + x * 9 + y, 'OWN'),
                         (h + rx + o1 + o2 + rx + x * 10, [o2[:-1]], [gone, lost('X'), new('Y')]))
        o0, es = 'd0\tOWN\told\n', [f'e{i}\tOWN\tv\n' for i in range(4)]  # nor in the inner one, which aligns by key
        zs = ''.join(f'd{i}\tZ\tv\n' for i in range(200))
        self.assertEqual(land.log_lines(h + o0 + x, h + zs + ''.join(es), 'OWN')[0], h + o0 + es[0] + x + ''.join(es[1:]))

    def test_with_text(self):
        """Text outside a rendered block is held, and lands with --with-text."""
        log, expect = self.fixture()
        prompts = 'prose by OWN\n' + (self.repo / '01-prompts.md').read_text()
        self.write({'01-prompts.md': prompts})
        rep = json.loads(self.land('OWN').stdout)
        self.assertIn(['-', '01-prompts.md text outside its rendered block', "rerun with --with-text 01-prompts.md when it is this package's"],
                      rep['held'])
        self.assertEqual(self.committed('01-prompts.md'), render(expect, 'v1')[0])
        rep = json.loads(self.land('OWN', '--with-text', '01-prompts.md').stdout)
        self.assertTrue(rep['commit'])
        self.assertEqual(self.committed('01-prompts.md'), 'prose by OWN\n' + render(expect, 'v1')[0])
        self.assertNotIn('01-prompts.md', ' '.join(h[1] for h in rep['held']))

    def test_hook_holds(self):
        """A commit hook refusal holds every filing and ended entry for one more try; one on the own entry stops."""
        self.init([pkg('A'), pkg('B')])
        self.write({PLAN: self.plan([pkg('A', note='x'), pkg('NEWH', status='planned', note='HOOKBAD'), pkg('B', followups=['fine'])])})
        self.env = {'HOOK_BAD': 'HOOKBAD'}
        run = self.land('A')
        self.assertEqual(run.returncode, 0, run.stderr)
        rep = json.loads(run.stdout)
        self.assertEqual(self.packages(), [pkg('A', note='x'), pkg('B')])
        self.assertEqual(rep['held'], [['NEWH', 'new package', 'the commit hook refuses with it'],
                                       ['B', '1 follow-up(s) filed', 'the commit hook refuses with it']])
        self.write({PLAN: self.plan([pkg('A', note='HOOKBAD'), pkg('B')])})
        before, head = self.snapshot(), self.head()
        self.assertUnmoved(self.land('A'), head, before, 'the commit hook refuses')

    def test_stop_after_move(self):
        """A SIGTERM after master moved waits for the index reset and the report, and so does a SIGHUP."""
        log, expect = self.fixture()
        self.stopped(signal.SIGTERM, expect)
        self.env = {}
        self.write({PLAN: self.plan([p | {'note': 'hangup'} if p['id'] == 'OWN' else p for p in expect])})
        self.stopped(signal.SIGHUP, [p | {'note': 'hangup'} if p['id'] == 'OWN' else p for p in expect])

    def stopped(self, stop, expect):
        before, head = self.snapshot(), self.head()
        self.env = {'LOCK_AFTER': '1'}
        proc = self.spawn('OWN', '--lock-wait', '3')
        deadline = time.time() + 60
        while self.head() == head and proc.poll() is None and time.time() < deadline:
            time.sleep(0.02)
        proc.send_signal(stop)
        out, err = proc.communicate(timeout=60)
        (self.repo / '.git/index.lock').unlink()
        self.assertEqual(proc.returncode, 128 + stop, err)
        rep = json.loads(out)
        self.assertIn('index reset failed', rep['error'])
        self.assertTrue(rep['notices'])
        subprocess.run(rep['recover'], shell=True, cwd=self.repo, check=True, env=ENV)
        self.assertEqual((self.snapshot(), self.packages()), (before, expect))
        self.assertClean()

    def test_beside_saves(self):
        """Landings beside a loop of plan writes (plan.replace, which save() uses): no landing and no commit of a session's own
        file fails, and no index.lock stays. The plan is over 32 KB, from which git maps a file it hashes, so that a write in
        place would kill it."""
        sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
        import plan
        big, note, stop = [pkg(f'P{i}', focus='word ' * 4000) for i in range(100)], ['0'], threading.Event()
        self.init([pkg('OWN'), *big])
        text = lambda k: self.plan([pkg('OWN', note=note[0]), pkg('P0', note=str(k), focus='word ' * 4000), *big[1:]])

        def saves():
            k = 0
            while not stop.is_set():
                k += 1
                plan.replace(self.repo / PLAN, text(k % 7).encode())
        writer = threading.Thread(target=saves)
        writer.start()
        try:
            for r in range(2 * ROUNDS if MODE == 'stress' else 6):
                note[0] = f'round {r}'
                time.sleep(0.2)
                run = self.land('OWN')
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertEqual(self.packages()[0], pkg('OWN', note=f'round {r}'))
                self.commit({'own.txt': str(r)}, 'own file')
            self.assertTrue(writer.is_alive(), 'the writes went on')
        finally:
            stop.set()
            writer.join()
        self.assertFalse((self.repo / '.git/index.lock').exists())
        self.assertClean()

    def test_move_held(self):
        self.init([pkg('A'), pkg('B'), pkg('C')])
        self.write({PLAN: self.plan([pkg('B'), pkg('A', note='x'), pkg('C')])})
        rep = json.loads(self.land('A').stdout)
        self.assertIn(['-', 'package order', 'a move: land it by hand'], rep['held'])
        self.assertEqual(self.packages(), [pkg('A', note='x'), pkg('B'), pkg('C')])

    def test_random(self):
        """Each line's origin is known from its generation (kept, closed, reworded, filed), so the oracle needs no
        similarity measure; reworded lines keep most of their text and filed lines share none with any old one."""
        sys.path.insert(0, str(LAND.parent))
        import land
        rng = random.Random(SEED)
        rounds = {'quick': 20, 'full': 200, 'stress': 100 * ROUNDS}[MODE]
        for r in range(rounds):
            n = rng.randint(1, 8)
            olds = [[f'follow-up {i}.{k}: check the {w} of package {i} again' for k, w in enumerate(rng.sample(WORDS, rng.randint(0, 3)))]
                    for i in range(n)]
            base = [pkg(f'P{i}', note=rng.choice(['', 'n']), followups=olds[i]) for i in range(n)]
            work, ended = copy.deepcopy(base), {f'P{i}' for i in range(n) if rng.random() < 0.3}
            own = rng.choice([p['id'] for p in base])
            news = [pkg(f'N{k}', status='planned') for k in range(rng.randint(0, 2))]
            hold = {i for i in [p['id'] for p in base + news] if rng.random() < 0.2}
            fields = {p['id']: {'note'} for p in base if rng.random() < 0.2}
            expect, landed, held = [], set(), set()
            for b, w in zip(base, work):
                kept, filed, changed = [], [], False
                for x in b.get('followups', []):
                    fate = rng.choice(['keep', 'keep', 'close', 'reword'])
                    kept += [x] if fate == 'keep' else [x + ' (reworded)'] if fate == 'reword' else []
                    changed |= fate != 'keep'
                if rng.random() < 0.4:
                    filed = [f'zz{r}{b["id"]}{k} {rng.choice(OTHER)}' for k in range(rng.randint(1, 2))]
                note = rng.random() < 0.25
                w.pop('followups', None)
                if kept + filed:
                    w['followups'] = kept + filed
                if note:
                    w['note'] = 'changed'
                i = b['id']
                if note and i in fields and i != own:  # lands by name, so the rest is judged against it
                    b, note = dict(b, note='changed'), False
                    landed.add(i)
                if i == own or (i in ended and i not in hold):
                    expect.append(w)
                    landed |= {i} if w != b else set()
                elif i in ended:
                    expect.append(b)
                    held |= {i} if w != b else set()
                elif filed and i not in hold:
                    expect.append(dict(b, followups=b.get('followups', []) + filed))
                    landed.add(i)
                    held |= {i} if changed or note else set()
                else:
                    expect.append(b)
                    held |= {i} if filed or changed or note else set()
            for q in news:
                work.insert(rng.randint(0, len(work)), q)
            got, got_landed, got_held = land.classify({'packages': base}, {'packages': work}, own, lambda i: i in ended, hold,
                                                    fields=fields)
            got_ids = [p['id'] for p in got['packages']]
            ctx = (SEED, r, base, work, own, ended, hold, fields)
            self.assertEqual(sorted(got_ids), sorted([p['id'] for p in base] + [q['id'] for q in news if q['id'] not in hold]), ctx)
            self.assertEqual([p for p in got['packages'] if not p['id'].startswith('N')], expect, ctx)
            self.assertEqual({i for i, _, _ in got_landed}, landed | {q['id'] for q in news if q['id'] not in hold}, ctx)
            self.assertEqual({i for i, _, _ in got_held}, held | {q['id'] for q in news if q['id'] in hold}, ctx)
            w_ids = [p['id'] for p in work if p['id'] in got_ids]
            for q in news:  # right after its predecessor in the working order, or first
                if q['id'] in got_ids:
                    k = w_ids.index(q['id'])
                    prev = w_ids[k - 1] if k else None
                    self.assertEqual(got_ids.index(q['id']), got_ids.index(prev) + 1 if prev else 0, (SEED, r, w_ids, got_ids))

    def test_real_dry_run(self):
        if MODE == 'quick':
            self.skipTest('full and stress only')
        if (git(ROOT, 'config', 'compprog.role', check=False, env=os.environ).strip() != 'maintainer'
                or Path(git(ROOT, 'rev-parse', '--absolute-git-dir', env=os.environ).strip()) != ROOT / '.git'):
            self.skipTest("SKIP: not the maintainer's main checkout, where land.py refuses")
        run = subprocess.run([sys.executable, str(LAND), 'SUP47', '--dry-run'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIsNone(json.loads(run.stdout)['commit'])


if __name__ == '__main__':
    args = _00_tool_tests.parser(__doc__, 20, 'random rounds multiplier in stress mode').parse_args()
    MODE, SEED, ROUNDS = args.mode, args.seed, args.rounds
    suite = _00_tool_tests.tests([Land], args.k, lambda n: MODE != 'quick' or n in QUICK)
    print(f"land checks: mode={MODE} seed={SEED} rounds={ROUNDS if MODE == 'stress' else '-'} tests={suite.countTestCases()}", flush=True)
    raise SystemExit(_00_tool_tests.run(suite, args.k))
