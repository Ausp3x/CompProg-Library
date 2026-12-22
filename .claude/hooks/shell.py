#!/usr/bin/env python3
"""Pre/PostToolUse hook for Bash: hold shell commands to the rules guard.py and consistency.py apply to the edit tools.

`pre` saves HEAD and the paths git status lists, with their content as git blob ids, in .claude/hooks/.state; `post`
compares the tree after the command with that snapshot, over the listed paths and every path that differs between the
old and new HEAD, so edits a command commits are seen too. A command that changed a file under OLD/ or edited or added a
97-Legacy/ excerpt (their 00-index.md excepted; deleting an excerpt is the archive rule, 02-structure.md) away from its
content at the old HEAD is blocked with the restore commands, as is a 99-Workspace/template.cpp that
`03-workspace.py --check` rejects; a changed Markdown, plan, header or 08-Python file runs the consistency validator.
Results are checked, not the command text, so no spelling of a command escapes; staging changes no content and runs
nothing. `post` also blocks when the command lifted the stop under a server-side experiment (an id newly accepted in
.claude/harness.json or for the session, a family taken out of `experiment_stop`), unless a commit older than the command
holds it, since that is the user's (harness.py --accept), and when core.hooksPath changed during the command and git no longer runs this checkout's hooks,
naming the command the user types to restore it (SUP33); a push the same command made has already run. `post` runs after
failed commands too (PostToolUseFailure), since they change files as well. A background command is compared when it starts, so edits it makes later are not checked. `pre` also refuses a
`git push` in command position (after a separator, variable assignments and env/sudo/command/exec/nohup/time, with git's
own options between, and the options of env and sudo), since pushing is the user's (CLAUDE.md, Git), and `97-Online
Testing/04-submit.py` run in command position (directly or after a python or pypy interpreter and its options), since
submitting is the user's (01-principles.md, Scope Discipline); quoted text and heredoc bodies are not commands, and an
encoded command can still get past these checks, which only stop the plain spellings. It refuses a `git commit` in command
position that skips the commit hook with `-n` or an abbreviated `--no-verify` (unhooked()). It also refuses any command whose
text names CP_USER (the user's override below), CLAUDE_CODE_CHILD_SESSION, `--no-verify`, a value for core.hooksPath or
its removal, quoted or not, a variable that hands git a setting (GIT_CONFIG_COUNT, _KEY_<n>, _VALUE_<n> and _PARAMETERS),
`env -i` (which would clear the environment the guards read), `env -S` (which hides a command in one word), a path into .git/config, .git/hooks or a
worktree's config in any case, with repeated slashes or `/./`, or a git config include (GUARD_TEXT; guard.py refuses Edit,
Write and NotebookEdit under any .git). It refuses commands that only mention those texts too, and a path reached by `cd
.git` or `$(git rev-parse --git-dir)` gets past it. `pre` runs for the Monitor tool too, whose commands carry the same environment; only Bash commands get the
snapshot, since `post` runs for Bash alone. A command that compiles (g++, gcc, clang++, c++, cc, any version or target
prefix, also after timeout, nice, ccache and the like; a call of only version and print queries apart) or runs a built binary (a path
in command position to an ELF file, or to a missing file without a script or source suffix, outside the system folders) gets a
non-blocking note naming `_00_memory_cap.py` (CAP_NOTE; 05-testing.md, Memory Safety): an argument of that wrapper, a
tester or any other script is no command of its own, and a word holding a command substitution (`$(...)`, `$((...))`,
backticks), a variable or a glob is never taken for a binary, since its path is unknown before the shell expands it
(135 of 141 notes were false, user decision 2026-12-12). `pre` also refuses a command that detaches (CLAUDE.md, Commands):
a lone `&` ending a command (not `&&`, `|&`, `>&` or `&>`, not in quotes) unless a later command in the same call is
`wait`, and `nohup`, `setsid` or `disown` in command position. Input without a command string (a renamed field) gets a
note saying these checks did not run.

`push` is the git pre-push hook (.claude/githooks/pre-push) and `claude_shell()` the guard 04-submit.py loads (SUP32, user
decision 2026-11-23): both refuse in a shell Claude Code started (CLAUDE_CODE_CHILD_SESSION=1), which closes the spellings
`pre` misses (`sh -c "git push"`, `g=git; $g push`). A `!` command the user types shares that environment exactly (all 89
variables compared, 2026-11-22), so the user's own push or submission inside a session sets CP_USER=1 (CLAUDE.md, Git).

`commit` is the git pre-commit hook (.claude/githooks/pre-commit), which holds every commit, by any agent or person, to the
same rules (user decision 2026-11-16): it refuses a commit whose staged changes, against HEAD, touch a protected file, stage
a template.cpp that differs from its working copy or fails `--check`, stage a watched file that differs from its working
copy (the validator reads the working tree), or touch a watched file while the validator fails. A commit to master that
leaves other changes uncommitted (unstaged or untracked files) also passes the validator, `plan.py check` included, on a
clean checkout of the staged tree, side by side with the run in place, since files left behind can hide what the commit
lacks (SUP49, user decision 2026-12-22: 44c387d broke master so); clean_errors() says which errors are only listed.
It checks the checkout git runs it in (its working directory), with the main checkout's copy of this script, since
core.hooksPath names that one; in a /merge-pr worktree (.claude/worktrees/PR<N>) only the path rules apply, as running
its validator or generator would run the pull request's untrusted code (`merge_pr.py gates` runs them sandboxed). The
template and the validator are checked in the working tree, so other files' unstaged edits still count; the CI workflow
(.github/workflows/checks.yml) checks the pushed tree itself, with `range <base>` for the path rules over the push. An
internal error refuses the commit."""
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consistency  # noqa: E402

ROOT = consistency.ROOT
STATE = ROOT / '.claude/hooks/.state'
TEMPLATE = '99-Workspace/template.cpp'
SUBMIT = '04-submit.py'
PLAN = '00-Guidelines/13-Plan/packages.json'
CONF = '.claude/harness.json'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, timeout=20).stdout


def blob(rel, root=ROOT):
    """The git blob id of rel's current content (a symlink's target), or None when it is absent."""
    p = root / rel
    data = os.readlink(p).encode('utf-8', 'surrogateescape') if p.is_symlink() else p.read_bytes() if p.is_file() else None
    return None if data is None else hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def tree(rev, paths):
    """{path: blob id} at rev for those of paths it has."""
    out, paths = {}, sorted(paths)
    for i in range(0, len(paths) if rev else 0, 200):
        for e in git('ls-tree', '-z', rev, '--', *paths[i:i + 200]).split(b'\0'):
            if b'\t' in e:
                meta, rel = e.split(b'\t', 1)
                out[rel.decode('utf-8', 'surrogateescape')] = meta.split()[2].decode()
    return out


def snapshot():
    """(HEAD or '', {path: [git status XY, blob id]}) with untracked files listed one by one."""
    out = subprocess.run(['git', 'status', '--porcelain=v1', '-z', '-uall', '--no-renames'], cwd=ROOT,
                         capture_output=True, timeout=20, check=True).stdout
    paths = {rel: [e[:2].decode(), blob(rel)] for e in out.split(b'\0') if e for rel in [e[3:].decode('utf-8', 'surrogateescape')]}
    return git('rev-parse', '-q', '--verify', 'HEAD').decode().strip(), paths


def plan_entries():
    """{package id: digest of its entry} of packages.json; when it does not parse, {'*': None} and None for each id its
    text names: what a command changed in it goes to plan.py's journal (land.py; user decision 2026-12-19)."""
    try:
        text = (ROOT / PLAN).read_text()
    except OSError:
        return {}
    try:
        return {p['id']: hashlib.sha1(json.dumps(p, sort_keys=True).encode()).hexdigest() for p in json.loads(text)['packages']}
    except (ValueError, KeyError, TypeError):
        return {'*': None, **dict.fromkeys(re.findall(r'"id": "([^"]+)"', text))}


def journal_plan(before, since, session):
    """Journal the entries a Bash command changed, every id either side names when one does not parse, less the ids
    other processes journaled since the command started (their own edits meanwhile). The line is marked unsure: an edit
    another session made meanwhile can still fall into it, so land.py counts it against other sessions only."""
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    import plan
    after = plan_entries()
    if '*' in before or '*' in after:
        before, after = dict.fromkeys((set(before) | set(after)) - {'*'}, 0), {}
    side = lambda d: {'packages': [{'id': i, 'h': h} for i, h in d.items()]}
    plan.journal(ROOT, side(before), side(after), session, plan.journaled_since(ROOT, since, session) if since else (),
                 unsure=True)


def stop_state(session):
    """[text of .claude/harness.json, the experiment ids accepted for the session (harness.py --accept --once), every ref's commit]."""
    def text(path):
        try:
            return path.read_text(errors='replace')
        except OSError:
            return ''
    common = git('rev-parse', '--path-format=absolute', '--git-common-dir').decode('utf-8', 'surrogateescape').strip()
    mine = text(Path(common).parent / '.claude/hooks/.state/harness' / re.sub(r'[^A-Za-z0-9_-]', '', session)[:100] / 'accepted.json')
    return [text(ROOT / CONF), re.findall(r'"([0-9a-f]{8,64})"', mine), git('for-each-ref', '--format=%(objectname)').decode().split()]


def lifted(before, session, old):
    """What the command lifted of the experiment stop (guard.py lifts()), less what a commit older than the command holds."""
    (conf, ids, tips), (now, mine, _) = before, stop_state(session)
    found = []
    if now != conf:
        import guard
        found = guard.lifts(conf, now)
    if found:  # a merge, checkout or squash brings what others committed
        known = git('log', '--format=%H', *dict.fromkeys(tips + [old] * bool(old)), '--', CONF).decode().split()
        for c in known:
            found = [x for x in found if x in guard.lifts(git('show', f'{c}:{CONF}').decode('utf-8', 'replace'), now)]
    return found + sorted(set(mine) - set(ids))


def hooks_path():
    """The value git reads for core.hooksPath here, or None when unset."""
    r = subprocess.run(['git', 'config', '--get', 'core.hooksPath'], cwd=ROOT, capture_output=True, timeout=20)
    return r.stdout.decode('utf-8', 'surrogateescape').rstrip('\n') if r.returncode == 0 else None


def hooks_lost(before):
    """The block reason when core.hooksPath changed from before and git no longer runs this checkout's hooks
    (setup_check.py, hook_check), else ''."""
    if hooks_path() == before:
        return ''
    spec = importlib.util.spec_from_file_location('shell_setup_check', ROOT / '.claude/skills/setup-check/setup_check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    ok, detail = check.hook_check(ROOT)
    if ok:
        return ''
    state, _, fix = detail.partition('; run: ')
    return (f'This command changed core.hooksPath ({state}), so git no longer runs the commit and push hooks (CLAUDE.md, '
            f'Start Here). Ask the user to restore it by typing `! {fix}`; a push the same command made has already run.')


def protected(rel, now):
    """True when rel may not end up with content `now` (None: deleted) other than its content at the old HEAD."""
    if rel.startswith('OLD/'):
        return rel != 'OLD/00-index.md'
    return '/97-Legacy/' in '/' + rel and not rel.endswith('97-Legacy/00-index.md') and now is not None


SEPARATORS = {';', '&&', '||', '|', '&', '(', ')', '{', '}', '!', '|&', ';;'}
PREFIXES = {'env', 'sudo', 'command', 'exec', 'nohup', 'time', 'then', 'do', 'else'}
DETACHERS = {'nohup', 'setsid', 'disown'}
OPTARG = {'-u', '-C', '-g', '-S', '--unset', '--chdir', '--split-string', '--user', '--group'}  # prefix options taking a word
# the override, the variable the guards read, and the ways around the git hooks: refused wherever they appear (SUP32)
GUARD_TEXT = re.compile(r'\b(?:%s|CLAUDE_CODE_CHILD_SESSION|GIT_CONFIG_(?:COUNT|PARAMETERS|(?:KEY|VALUE)_\d+))\b|--no-verify\b'
                        # the key and a value: past options, and past redirections unless only they follow (a read)
                        r'|(?i:core\.hookspath)(?:\\?[\'"])?(?:\s*=|(?!(?:[ \t]+\d*[<>]+&?[ \t]*[^\s;&|()<>]+)*[ \t]*(?:$|[\n;&|)}#]))'
                        r'(?:[ \t]|\\\n)+(?:-\S*(?:[ \t]|\\\n)+)*[^\s;&|)}#-])'
                        r'|(?i:(?:--)?\bunset(?:-all)?\b[^\n;&|]{0,200}?core\.hookspath'
                        r'|(?:--)?\b(?:remove|rename)-section\b[^\n;&|]{0,200}?[\s\'"]core\b(?!\.))'
                        r'|\benv(?:\s+(?:(?:-[uC]|--unset|--chdir)\s+\S+|-(?!(?:[uC]|-unset|-chdir)\s)\S+|\w+=\S*))*?'
                        r'\s+(?:-[v0]*[iS]|--ignore-environment\b|--split-string\b|-(?=\s|$))'
                        r'|(?i:\.git(?:/\.?)*/(?:config|hooks|worktrees/+[^/\s]+/+config)|\binclude(?:\.path|if\.))\b' % ('CP' + '_USER'))


COMPILER = re.compile(r'(?:[\w.+]+-)*(?:g\+\+|gcc|c\+\+|cc|clang\+\+|clang)(?:-[\d.]+)?')
QUERY = re.compile(r'--?(?:version|v|dumpversion|dumpfullversion|dumpmachine|print-[\w-]+(?:=.*)?)')  # compiler queries, no build
RUNNERS = {'timeout', 'nice', 'ionice', 'ccache', 'taskset', 'stdbuf', 'chrt', 'perf', 'valgrind', 'setarch'}  # run their argument
VALUED = {'timeout': {'-s', '--signal', '-k', '--kill-after'}, 'nice': {'-n', '--adjustment'}, 'ionice': {'-c', '-n', '-p', '-t'},
          'taskset': {'-c', '-p'}, 'stdbuf': {'-i', '-o', '-e'}, 'chrt': {'-p'}, 'perf': {'-e', '-o', '-r', '-x', '-p', '-C', '-G'}}  # options taking the next word
SUBWORD = {'perf', 'setarch'}  # the word after the runner is its subcommand (perf stat) or architecture (setarch x86_64)
SYSTEM = ('/usr/', '/bin/', '/sbin/', '/opt/', '/snap/', '/nix/', '/etc/', '/proc/', '/dev/', '/sys/')
CAP_NOTE = ("This command {what} ({word}) outside the memory cap. Run compiles, scratch binaries and probes as "
            "`python3 '96-Local Testing/_00_memory_cap.py' -- <command>` (CLAUDE.md, Commands; 05-testing.md, Memory Safety), "
            "so a runaway process dies alone and the memory gate admits it beside other sessions' runs.")


HEREDOC = re.compile(r'(?<!<)<<(-?)\s*([\'"]?)([A-Za-z_]\w*)\2')


def code(command):
    """command without its heredoc bodies, which are data."""
    out, lines, i = [], command.split('\n'), 0
    while i < len(lines):
        out.append(lines[i])
        for m in HEREDOC.finditer(lines[i]):
            i += 1
            while i < len(lines) and (lines[i].lstrip('\t') if m[1] else lines[i]) != m[3]:
                i += 1
        i += 1
    return '\n'.join(out)


def words(command):
    """The shell words of command without heredoc bodies, separators as their own words; None when unparsable."""
    try:
        lex = shlex.shlex(code(command).replace('\n', ' ; '), posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        return list(lex)
    except ValueError:
        return None


def commands(command, prefixes=False):
    """(words, index, word) of each word in command position, after separators, prefixes with their options, and variable
    assignments; with prefixes, each prefix in command position too."""
    ws, start, prefixed, skip = words(command) or [], True, False, False
    for i, w in enumerate(ws):
        if w in SEPARATORS:
            start, prefixed, skip = True, False, False
        elif skip:
            skip = False
        elif start and (w in PREFIXES or re.fullmatch(r'[A-Za-z_]\w*=.*', w)):
            prefixed = prefixed or w in PREFIXES
            if prefixes and w in PREFIXES:
                yield ws, i, w
        elif start and prefixed and w.startswith('-') and w != '-':
            skip = w in OPTARG
        elif start:
            start = False
            yield ws, i, w


def detaches(command):
    """The detaching word of command, or '': a lone `&` ending a command with no `wait` in command position after it, or
    nohup, setsid or disown in command position."""
    ws = words(command) or []
    found = [(i, w) for _, i, w in commands(command, prefixes=True) if w.rsplit('/', 1)[-1] in DETACHERS]
    if found:
        return found[0][1].rsplit('/', 1)[-1]
    waits = [i for _, i, w in commands(command) if w == 'wait']
    return '&' if any(re.fullmatch(r'&[;)]*', w) and not any(j > i for j in waits) for i, w in enumerate(ws)) else ''  # `a &)` is one word


def unsubstituted(command):
    """command with each command substitution and arithmetic expansion (`$(...)`, `$((...))`, backticks) replaced by `$_`."""
    out, i = [], 0
    while i < len(command):
        if command.startswith('$(', i):
            depth, j = 0, i + 1
            while j < len(command):
                depth += (command[j] == '(') - (command[j] == ')')
                if not depth:
                    break
                j += 1
            out.append('$_')
            i = j + 1
        elif command[i] == '`' and (j := command.find('`', i + 1)) > 0:
            out.append('$_')
            i = j + 1
        else:
            out.append(command[i])
            i += 1
    return ''.join(out)


def git_calls(command):
    """(subcommand, its words up to the next separator) of each git command in command position; none in unparsable text."""
    for ws, i, w in commands(command):
        if w == 'git' or w.endswith('/git'):
            j = i + 1
            while j < len(ws) and ws[j].startswith('-'):
                j += 1 + (ws[j] in ('-C', '-c') and j + 1 < len(ws))
            if j < len(ws):
                yield ws[j], ws[j + 1:next((k for k in range(j + 1, len(ws)) if ws[k] in SEPARATORS), len(ws))]


def pushes(command):
    """True when command runs `git push` in command position."""
    return any(sub == 'push' for sub, _ in git_calls(command))


def unhooked(command):
    """The option with which a `git commit` in command position skips the commit hook, or '': `-n`, also in a cluster
    (`-anm`), or an abbreviated `--no-verify`. An option's value (`-m -n`, `-mn`) and paths after `--` are none."""
    for sub, args in git_calls(command):
        value = False
        for a in args if sub == 'commit' else ():
            if value:
                value = False
            elif a == '--':
                break
            elif a.startswith('--no-ver') and '--no-verify'.startswith(a):
                return a
            elif m := re.match(r'-[^-mFCctuS]*', a):  # the flags before one that takes a value
                if 'n' in m[0]:
                    return a
                value = len(a) == m.end() + 1 and a[-1] in 'mFCct'
    return ''


def submits(command):
    """True when command runs 04-submit.py itself or through a python or pypy interpreter (options between)."""
    for ws, i, w in commands(command):
        if re.fullmatch(r'(python|pypy)[\d.]*', w.rsplit('/', 1)[-1]):
            i += 1
            while i < len(ws) and ws[i].startswith('-') and ws[i] != '-':
                i += 1 + (ws[i] in ('-X', '-W') and i + 1 < len(ws))
            w = ws[i] if i < len(ws) else ''
        if w.rsplit('/', 1)[-1] == SUBMIT:
            return True
    return False


def binary(word):
    """True when word, in command position, names a built program: an ELF file, or a missing path without a script
    suffix; never a system program or an interpreter."""
    name = word.rsplit('/', 1)[-1]
    if '/' not in word or word.startswith(SYSTEM) or re.fullmatch(r'(?:python|pypy|node|perl|ruby|bash|sh)[\d.]*', name) or re.search(r'[$*?\[`]', word):
        return False
    path = Path(os.path.expanduser(word))
    if path.is_file():  # a regular file only: opening a FIFO or device could block the hook
        try:
            with open(path, 'rb') as f:
                return f.read(4) == b'\x7fELF'
        except OSError:
            return False
    return not path.exists() and not re.search(r'\.(?:py|sh|bash|pl|rb|js|md|txt|json|cpp|cc|cxx|c|hpp|hh|h|tex|toml|yaml|yml|csv|jsonl|log)$', name)


def uncapped(command):
    """CAP_NOTE for the first compile or built-binary run in command position, else ''."""
    for ws, i, w in commands(unsubstituted(command)):
        while w in RUNNERS:  # timeout -s KILL 10 ./a.out, perf stat -e x ./a.out, ccache g++ ...: the runner's options skipped
            runner, i = w, i + 1 + (w in SUBWORD and i + 1 < len(ws) and not ws[i + 1].startswith('-'))
            while i < len(ws) and (ws[i].startswith('-') or re.fullmatch(r'[\d.]+[smhd]?|0x[\da-fA-F]+', ws[i])):
                i += 1 + (ws[i] in VALUED.get(runner, ()) and i + 1 < len(ws))
            w = ws[i] if i < len(ws) and ws[i] not in SEPARATORS else ''
        args = ws[i + 1:next((j for j in range(i + 1, len(ws)) if ws[j] in SEPARATORS), len(ws))]
        if COMPILER.fullmatch(w.rsplit('/', 1)[-1]) and not (args and all(QUERY.fullmatch(a) for a in args)):
            return CAP_NOTE.format(what='compiles', word=w[:80])
        if binary(w):
            return CAP_NOTE.format(what='runs a built binary', word=w[:80])
    return ''


def claude_shell(env=None):
    """True in a shell Claude Code started, unless the command set CP_USER=1 (the user's own `!` command)."""
    env = os.environ if env is None else env
    return env.get('CLAUDE_CODE_CHILD_SESSION') == '1' and env.get('CP_USER') != '1'


def state_file(data):
    key = ''.join(c for c in str(data.get('tool_use_id') or data.get('session_id') or 'session') if c.isalnum() or c in '-_')
    return STATE / f'{key or "session"}.json'


def deny(reason):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': reason}}))


def pre(data):
    """Bash and Monitor: the text checks; Bash alone also the snapshot `post` compares against."""
    command = (data.get('tool_input') or {}).get('command')
    if not isinstance(command, str):
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'additionalContext': (
            'Shell hook: its input carries no tool_input.command string, so the push, submit, detach and memory-cap checks did not run '
            '(.claude/hooks/shell.py pre; check the hook input format).')}}))
        command = ''
    if m := GUARD_TEXT.search(command):
        return deny(f'This command names {m[0]!r}, which would get past the push and submit guards or the git hooks '
                    '(CLAUDE.md, Git and Start Here): pushing and submitting are the user\'s, and the hooks are never bypassed. '
                    'Read, search or edit such text with the Read, Grep or Edit tools.')
    if word := unhooked(command):
        return deny(f'This `git commit` skips the commit hook (`{word}`), which is never bypassed (CLAUDE.md, Start Here): fix what the hook '
                    'reports and commit without it.')
    if pushes(command):
        return deny("Pushing is the user's (CLAUDE.md, Git): print the push command for them to run instead.")
    if submits(command):
        return deny("Submitting is the user's (01-principles.md, Scope Discipline): ask them to run 04-submit.py themselves, "
                    "for example with `! CP_USER=1 python3 '97-Online Testing/04-submit.py'`.")
    if word := detaches(command):
        return deny(f'This command detaches (`{word}`), so it would outlive the session and send no completion notice (CLAUDE.md, '
                    'Commands): run it in the foreground with a timeout of up to 600000 ms, or with the Bash tool\'s run_in_background.')
    if note := uncapped(command):  # a note, never a refusal
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'additionalContext': note}}))
    if data.get('tool_name', 'Bash') != 'Bash':  # post runs for Bash only
        return
    STATE.mkdir(parents=True, exist_ok=True)
    for old in STATE.glob('*.json'):  # snapshots of commands that never finished
        if old.stat().st_mtime < time.time() - 86400:
            old.unlink(missing_ok=True)
    since = time.time()  # before the plan's digests, so no change between them escapes journaled_since
    state_file(data).write_text(json.dumps([*snapshot(), hooks_path(), plan_entries(), since, *stop_state(data.get('session_id') or '')]))


def post(data):
    f = state_file(data)
    try:
        old, before, *rest = json.loads(f.read_text())  # core.hooksPath before the command (SUP33), the plan's entries
    except (OSError, ValueError):
        return
    f.unlink(missing_ok=True)
    new, after = snapshot()
    paths = set(before) | set(after)
    if old and new != old:
        paths |= {p.decode('utf-8', 'surrogateescape') for p in git('diff', '--name-only', '-z', '--no-renames', old, new or 'HEAD').split(b'\0') if p}
    base = tree(old, paths)
    now = {p: blob(p) for p in paths}
    changed = sorted(p for p in paths if now[p] != (before[p][1] if p in before else base.get(p)))
    hooks = rest[:1]
    if PLAN in changed and len(rest) > 1:
        try:
            journal_plan(rest[1] or {}, rest[2] if len(rest) > 2 else None, data.get('session_id') or '')
        except Exception:  # the journal never stops the checks below
            pass
    bad = [p for p in changed if now[p] != base.get(p) and protected(p, now[p])]
    if TEMPLATE in changed and subprocess.run([sys.executable, '97-Online Testing/03-workspace.py', '--check'], cwd=ROOT,
                                              capture_output=True, timeout=60).returncode:
        bad.append(TEMPLATE)
    out = {}
    if bad:
        fresh = [p for p in bad if after.get(p, ['  '])[0] == '??']
        known = [p for p in bad if p not in fresh]
        fix = [f'git restore --source={old[:12] or "HEAD"} --staged --worktree -- {" ".join(map(shlex.quote, known))}'] * bool(known)
        fix += [f'rm -- {" ".join(map(shlex.quote, fresh))}'] * bool(fresh)
        out = {'decision': 'block', 'reason': (
            'This command changed protected files: ' + ', '.join(bad) + '. OLD/ and 97-Legacy/ excerpts are immutable '
            '(01-principles.md, Scope Discipline) and template.cpp is generated (97-Online Testing/03-workspace.py). Restore: '
            + '; '.join(fix) + ('; then amend or revert the commit that holds them' if new != old else '') + '.')}
    if len(rest) > 5 and (found := lifted(rest[3:6], data.get('session_id') or '', old)):
        out = {'decision': 'block', 'reason': ' '.join(filter(None, [out.get('reason'), (
            f'This command lifted the experiment stop: {", ".join(found)}. Accepting a server-side experiment is the user\'s '
            '(.claude/skills/experiment/SKILL.md): unless they ran --accept meanwhile or it came with a commit of theirs, undo it and give them the command.')]))}
    if hooks and (lost := hooks_lost(hooks[0])):
        out = {'decision': 'block', 'reason': ' '.join(filter(None, [out.get('reason'), lost]))}
    if any(consistency.watched(p) for p in changed) and (err := consistency.validate()):
        out['hookSpecificOutput'] = {'hookEventName': data.get('hook_event_name') or 'PostToolUse',
                                     'additionalContext': 'Consistency validator FAILED:\n' + consistency.changed_only(err, data.get('session_id'))}
    elif any(consistency.watched(p) for p in changed):
        consistency.changed_only('', data.get('session_id'))  # a pass: the next failure is reported in full
    if out:
        print(json.dumps(out))


EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'
SECONDS = 180  # a commit's limit for each validator run, about 20 s on an idle machine


def changes(root, *args):
    """{path: status letter} of `git diff --name-status --no-renames *args` in root."""
    fields = subprocess.run(['git', 'diff', '--name-status', '-z', '--no-renames', *args], cwd=root, capture_output=True,
                            timeout=60, check=True).stdout.split(b'\0')
    return {fields[i + 1].decode('utf-8', 'surrogateescape'): fields[i].decode() for i in range(0, len(fields) - 1, 2)}


def offending(changed):
    """The protected paths among changed ({path: status}), sorted."""
    return sorted(p for p, status in changed.items() if protected(p, None if status == 'D' else status))


def pushed(base):
    """Exit code of the CI path check (.github/workflows/checks.yml): the protected files HEAD changes against base."""
    if bad := offending(changes(Path.cwd(), base, 'HEAD')):
        print(f'Protected files changed since {base[:12]}: ' + ', '.join(bad) + '. OLD/ and 97-Legacy/ excerpts are immutable '
              '(01-principles.md, Scope Discipline).', file=sys.stderr)
    return int(bool(bad))


def index_tree(root):
    """The tree of the index git commits (a partial commit's or `commit -a`'s own), written from a copy of it, so that another
    git command holding index.lock does not matter."""
    git = lambda *args, **env: subprocess.run(['git', *args], cwd=root, env=os.environ | env, capture_output=True, text=True,
                                              timeout=60, check=True).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        return git('write-tree', GIT_INDEX_FILE=shutil.copyfile(root / git('rev-parse', '--git-path', 'index'), f'{tmp}/index'))


def next_plan(root, clean):
    """The text of the plan land.py would land next for this session: clean's with the working copy's filings (new packages
    and follow-ups) and the entries this session changed (plan.py's journal) or is named after. Another session's held
    entries stay out, since master would lack them. None when that changes nothing or cannot be told."""
    try:
        spec = importlib.util.spec_from_file_location('land', ROOT / '.claude/skills/finish/land.py')
        land = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(land)
        base, work = (json.loads((d / PLAN).read_text()) for d in (clean, root))
        folder, sid = Path.home() / '.claude/sessions', os.environ.get('CLAUDE_CODE_SESSION_ID')
        proc = land.own_process(folder)
        mine = land.edited(root, [proc] if proc else [], {sid} if sid else set(), sure=True)
        if proc and (record := folder / f'{proc[0]}.json').is_file():
            mine |= set(re.split(r'[^A-Z0-9]+', (json.loads(record.read_text()).get('name') or '').upper()))
        plan = land.classify(base, work, None, mine.__contains__)[0]
    except Exception:  # it then excuses nothing
        return None
    return None if plan == base else json.dumps(plan, indent=2, ensure_ascii=False) + '\n'


def clean_errors(root, head, tree):
    """The validator's error lines on a clean checkout of tree, the commit's, less those that go away with next_plan() (its
    entries land right after the package's own files: land.py) and those head has too, both listed on stderr. A run that did
    not finish excuses nothing. The checkout lies in a folder named like land.py's, whose next run removes one that a kill
    leaves; its files are written by a git process of its own, which a signal ends before the folder is removed."""
    env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_INDEX_FILE', 'GIT_WORK_TREE', 'GIT_PREFIX')}
    run = lambda *args, cwd=root, env=env, check=True: subprocess.run(['git', *args], cwd=cwd, env=env, capture_output=True, text=True,
                                                                      timeout=60, check=check).stdout.strip()
    validate = lambda: consistency.validate(clean, env, SECONDS).splitlines()
    finished = lambda lines: not (lines and lines[0].startswith(consistency.UNFINISHED))

    def excuse(lines, excused, why):
        if out := [l for l in lines if l in excused]:
            print(f'{len(out)} validator error(s) {why}:', *out, sep='\n', file=sys.stderr)
        return [l for l in lines if l not in excused]
    (root / '.claude/finish').mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix=f'land-{os.getpid()}-', dir=root / '.claude/finish'))
    clean = scratch / 'tree'
    try:
        run('worktree', 'add', '-q', '--no-checkout', '--detach', str(clean), run('commit-tree', '-m', 'staged tree', tree, env=None))
        run('reset', '-q', '--hard', cwd=clean)
        err = validate()
        if err and finished(err) and (plan := next_plan(root, clean)):
            (clean / PLAN).write_text(plan)
            if not subprocess.run([sys.executable, '00-Guidelines/13-Plan/plan.py', 'render'], cwd=clean, env=env,
                                  capture_output=True, timeout=60).returncode and finished(still := validate()):
                err = excuse(err, set(err) - set(still), 'wait for the uncommitted plan entries, to land next (/finish step 7)')
        if err and finished(err) and head != EMPTY_TREE:
            run('checkout', '-q', '--force', '--detach', head, cwd=clean)
            if finished(known := validate()):
                err = excuse(err, set(known), 'already on master')
        return '\n'.join(err)
    finally:
        run('worktree', 'unlock', str(clean), check=False)  # a killed `add` leaves its record locked and too incomplete for `remove`
        shutil.rmtree(scratch, ignore_errors=True)
        run('worktree', 'prune', check=False)


def commit():
    """Exit code of the pre-commit check of the checkout in the working directory; reasons go to stderr."""
    root = Path.cwd()

    def run(*args, check=True):
        return subprocess.run(['git', *args], cwd=root, capture_output=True, timeout=20, check=check).stdout
    head = run('rev-parse', '-q', '--verify', 'HEAD', check=False).decode().strip() or EMPTY_TREE
    staged = changes(root, '--cached', head)
    untrusted = re.fullmatch(r'PR\d+', root.name) and root.parent.as_posix().endswith('/.claude/worktrees')
    errors = []
    if bad := offending(staged):
        errors.append('Protected files: ' + ', '.join(bad) + '. OLD/ and 97-Legacy/ excerpts are immutable (01-principles.md, '
                      'Scope discipline). Unstage them: git restore --staged -- ' + ' '.join(map(shlex.quote, bad)))
    if TEMPLATE in staged and not untrusted and (staged[TEMPLATE] == 'D' or run('diff', '--name-only', '--', TEMPLATE) or subprocess.run(
            [sys.executable, '97-Online Testing/03-workspace.py', '--check'], cwd=root, capture_output=True, timeout=60).returncode):
        errors.append(f"{TEMPLATE} is generated: run python3 '97-Online Testing/03-workspace.py', then stage the whole file.")
    stale, watched = [], [] if untrusted else [p for p in staged if consistency.watched(p)]
    if watched:
        dirty = set(run('diff', '--name-only', '-z').decode('utf-8', 'surrogateescape').split('\0'))
        if stale := sorted(p for p in watched if p in dirty or (staged[p] == 'D' and (root / p).exists())):
            errors.append('Staged files differ from their working copies, which the validator reads: ' + ', '.join(stale)
                          + '. Stage their current versions: git add -A -- ' + ' '.join(map(shlex.quote, stale)))
    beside = (staged and not errors and run('symbolic-ref', '-q', 'HEAD', check=False) == b'refs/heads/master\n'
              and any(e[1:2] not in (b' ', b'') for e in run('status', '--porcelain=v1', '-z', '-unormal', '--no-renames').split(b'\0')))
    result = []  # of the run in place, on a daemon thread, so that a signal ends the hook without waiting for it
    inplace = threading.Thread(target=lambda: result.append(consistency.validate(root, None, SECONDS)), daemon=True)
    if watched and not stale:
        inplace.start()
    alone = clean_errors(root, head, tree := index_tree(root)) if beside else ''
    if inplace.ident:
        inplace.join()
        if err := result[0] if result else consistency.UNFINISHED + 'its thread failed':
            errors.append('Consistency validator FAILED:\n' + err)
    if beside and index_tree(root) != tree:
        errors.append('Another git command changed the staged files during this check: commit again.')
    if alone:
        errors.append('Consistency validator FAILED on the staged files alone, without the changes this checkout leaves uncommitted:\n'
                      + alone + '\nStage the files these lines need, or leave out the changes that need them.')
    if errors:
        print('Commit refused by .claude/hooks/shell.py commit (CLAUDE.md, Start Here):', *errors, sep='\n', file=sys.stderr)
    return int(bool(errors))


if __name__ == '__main__':
    if sys.argv[1:2] == ['range'] and len(sys.argv) == 3:
        sys.exit(pushed(sys.argv[2]))
    if sys.argv[1:2] == ['push']:  # git passes the remote's name and URL
        if claude_shell():
            sys.exit('Push refused by .claude/githooks/pre-push: this shell was started by Claude Code, and pushing is the '
                     "user's (CLAUDE.md, Git). Typed yourself with `!`? Run it as `CP_USER=1 git push ...`.")
        sys.exit(0)
    if sys.argv[1:] == ['commit']:
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # the temporary checkout is still removed
        try:
            sys.exit(commit())
        except Exception as exc:  # unchecked commits are what this hook exists to stop
            sys.exit(f'Commit refused: .claude/hooks/shell.py commit failed ({exc!r}{getattr(exc, "stderr", None) or ""}); fix the cause and commit again.')
    try:
        (pre if sys.argv[1:] == ['pre'] else post if sys.argv[1:] == ['post'] else None)(json.load(sys.stdin))
    except Exception:  # A hook must never fail the tool call.
        pass
    sys.exit(0)
