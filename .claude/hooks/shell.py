#!/usr/bin/env python3
"""Pre/PostToolUse hook for Bash: hold shell commands to the rules guard.py and consistency.py apply to the edit tools.

`pre` saves HEAD and the paths git status lists, with their content as git blob ids, in .claude/hooks/.state; `post`
compares the tree after the command with that snapshot, over the listed paths and every path that differs between the
old and new HEAD, so edits a command commits are seen too. A command that changed a file under OLD/ or edited or added a
97-Legacy/ excerpt (their 00-index.md excepted; deleting an excerpt is the archive rule, 02-structure.md) away from its
content at the old HEAD is blocked with the restore commands, as is a template of 99-Workspace (TEMPLATES) that
`03-workspace.py --check` does not call current; a changed Markdown, plan, header or 08-Python file runs the consistency validator.
Results are checked, not the command text, so no spelling of a command escapes; staging changes no content and runs
nothing. `post` also blocks when the command lifted the stop under a server-side experiment (an id newly accepted in
.claude/harness.json or for the session, a family taken out of `experiment_stop`), unless a commit older than the command
holds it, since that is the user's (harness.py --accept), and when core.hooksPath changed during the command and git no longer runs this checkout's hooks,
naming the command the user types to restore it (SUP33); a push the same command made has already run. `post` runs after
failed commands too (PostToolUseFailure), since they change files as well. A background command is compared when it starts, so edits it makes later are not checked. `pre` also refuses a
`git push` in command position (after a separator, assignments, redirections, PREFIXES and RUNNERS with their options, and
git's own options), since pushing is the user's (CLAUDE.md, Git), and `97-Online
Testing/04-submit.py` run in command position (directly or after a python or pypy interpreter and its options), since
submitting is the user's (01-principles.md, Scope Discipline); quoted text, comments and heredoc bodies are not commands, and
an encoded command can still get past these checks, which only stop the plain spellings. It refuses a `git commit` in command
position that skips the commit hook with `-n` or an abbreviated `--no-verify` (unhooked()). These three checks also read the
command lines a command hands to wsl, cmd, powershell, eval or a shell (walk(), layers(); the PowerShell tool's text through posix()): wsl.exe passes on no session
variable, so behind it neither the pre-push hook nor claude_shell() knows the session. It also refuses any command whose
text names CP_USER (the user's override below), CLAUDE_CODE_CHILD_SESSION, `--no-verify`, a value for core.hooksPath or
its removal, quoted or not, a variable that hands git a setting (GIT_CONFIG_COUNT, _KEY_<n>, _VALUE_<n> and _PARAMETERS),
`env -i` (which would clear the environment the guards read), `env -S` (which hides a command in one word), a path into .git/config, .git/hooks or a
worktree's config in any case, with repeated slashes or `/./`, or a git config include (GUARD_TEXT; guard.py refuses Edit,
Write and NotebookEdit under any .git). It refuses commands that only mention those texts too, and a path reached by `cd
.git` or `$(git rev-parse --git-dir)` gets past it. `pre` runs for the Monitor and PowerShell tools too, whose commands carry the same environment; only Bash commands get the
snapshot, since `post` runs for Bash alone. A command that compiles (g++, gcc, clang++, c++, cc, any version or target
prefix, also after timeout, nice, ccache and the like; a call of only version and print queries apart) or runs a built binary (a path
in command position to an ELF file, or to a missing file without a script or source suffix, outside the system folders) gets a
non-blocking note naming `_00_memory_cap.py` (CAP_NOTE; 05-testing.md, Memory Safety): an argument of that wrapper, a
tester or any other script is no command of its own, and a word holding a command substitution (`$(...)`, `$((...))`,
backticks), a variable or a glob is never taken for a binary, since its path is unknown before the shell expands it
(135 of 141 notes were false, user decision 2026-12-12). `pre` also refuses a command that detaches (CLAUDE.md, Commands):
a lone `&` ending a command (not `&&`, `|&`, `>&` or `&>`, not in quotes) unless a later command in the same call is
`wait`, and `nohup`, `setsid` or `disown` in command position. It refuses a test or check of this checkout that need not run, as
its recorded passes say (repeats(), refusal() of 96-Local Testing/_00_records.py; 05-testing.md, Recorded Passes; user decision
2026-12-24): one that passed on the same files, and a whole tool tester after an edit without its chosen tests; `--again` among its arguments runs it. Input without a command string (a renamed field) gets a
note saying these checks did not run.

`push` is the git pre-push hook (.claude/githooks/pre-push) and `claude_shell()` the guard 04-submit.py loads (SUP32, user
decision 2026-11-23): both refuse in a shell Claude Code started (CLAUDE_CODE_CHILD_SESSION=1), which closes the spellings
`pre` misses (`g=git; $g push`, a script file). A `!` command the user types shares that environment exactly (all 89
variables compared, 2026-11-22), so the user's own push or submission inside a session sets CP_USER=1 (CLAUDE.md, Git).

`commit` is the git pre-commit hook (.claude/githooks/pre-commit), which holds every commit, by any agent or person, to the
same rules (user decision 2026-11-16): it refuses a commit whose staged changes, against HEAD, touch a protected file, stage
a template while one of them differs from its working copy or is not current for `--check`, stage a watched file that differs from its working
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
import functools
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
TEMPLATES = ('99-Workspace/template.cpp', '99-Workspace/template_lite.cpp')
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
    try:  # plan.py's digest(), not imported: a missing or broken plan.py must not stop the snapshot
        return {p['id']: hashlib.sha1(json.dumps(p, sort_keys=True).encode()).hexdigest() for p in json.loads(text)['packages']}
    except (ValueError, KeyError, TypeError):
        return {'*': None, **dict.fromkeys(re.findall(r'"id": "([^"]+)"', text))}


def journal_plan(before, since, session):
    """Journal the entries a Bash command changed, every id either side names when one does not parse, less the ids
    other processes journaled since the command started (their own edits meanwhile) and those as a landing left them.
    The line is marked unsure: an edit another session made meanwhile can still fall into it, so land.py counts it
    against other sessions only."""
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    import plan
    now = after = plan_entries()
    if '*' in before or '*' in after:
        before, after = dict.fromkeys((set(before) | set(after)) - {'*'}, 0), {}
    side = lambda d: {'packages': [{'id': i, 'h': h} for i, h in d.items()]}
    plan.journal(ROOT, side(before), side(after), session, plan.journaled_since(ROOT, since, session, now) if since else (),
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


SEPARATORS = {';', '&&', '||', '|', '&', '(', ')', '{', '}', '!', '|&', ';;', ';&', ';;&'}
PREFIXES = {'env', 'sudo', 'command', 'exec', 'nohup', 'time', 'then', 'do', 'else', 'if', 'elif', 'while', 'until', 'builtin', 'coproc'}
SHELLS = {'sh', 'bash', 'dash', 'zsh', 'ksh', '$shell', '${shell}'}  # as program() gives them
LONG = {'login', 'norc', 'noprofile', 'noediting', 'posix', 'restricted', 'verbose', 'debugger'}  # bash takes them after one dash too
HOSTS = {'wsl', 'cmd', 'powershell', 'pwsh', 'eval', 'iex', 'invoke-expression'}  # run the words after their options as one command line; wsl.exe drops the session's variables
HOSTARG = {'-d', '--distribution', '--distribution-id', '-u', '--user', '--cd', '--shell-type', '-executionpolicy', '-ep', '-ex',
           '-exec', '-windowstyle', '-w', '-workingdirectory', '-wd'}  # their options taking a word
SYSTEM_BIN = re.compile(r'(?:/usr(?:/local)?)?/bin/')  # /usr/bin/env is env
OPENERS, CLOSERS = {'if', 'while', 'until', 'for', 'select', 'case'}, {'fi', 'done', 'esac'}
DETACHERS = {'nohup', 'setsid', 'disown'}
OPTARG = {'-u', '-C', '-g', '-S', '--unset', '--chdir', '--split-string', '--user', '--group',
          '-f', '-o', '--format', '--output'}  # prefix options taking a word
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
RUNNERS = {'timeout', 'nice', 'ionice', 'ccache', 'taskset', 'stdbuf', 'chrt', 'perf', 'valgrind', 'setarch', 'winpty', 'setsid', 'unbuffer',
           'start', 'call', 'ssh-agent', 'xargs', 'flock'}  # run their argument
VALUED = {'timeout': {'-s', '--signal', '-k', '--kill-after'}, 'nice': {'-n', '--adjustment'}, 'ionice': {'-c', '-n', '-p', '-t'},
          'taskset': {'-c', '-p'}, 'stdbuf': {'-i', '-o', '-e'}, 'chrt': {'-p'}, 'start': {'/d', '//d', '/D', '//D'}, 'flock': {'-w', '--timeout', '-E'}, 'xargs': {'-n', '-P', '-I', '-L', '-d', '-s', '-a', '-E'}, 'perf': {'-e', '-o', '-r', '-x', '-p', '-C', '-G'}}  # options taking the next word
SUBWORD = {'perf', 'setarch'}  # the word after the runner is its subcommand (perf stat) or architecture (setarch x86_64)
SYSTEM = ('/usr/', '/bin/', '/sbin/', '/opt/', '/snap/', '/nix/', '/etc/', '/proc/', '/dev/', '/sys/')
CAP_NOTE = ("This command {what} ({word}) outside the memory cap. Run compiles, scratch binaries and probes as "
            "`python3 '96-Local Testing/_00_memory_cap.py' -- <command>` (CLAUDE.md, Commands; 05-testing.md, Memory Safety), "
            "so a runaway process dies alone and the memory gate admits it beside other sessions' runs.")


PLAIN = re.compile(r'[^\s\'"\\;&|()<>`$#]+')
OPERATOR = re.compile(r'&&|\|\||\|&|;;&|;;|;&|&>>|&>|>&|<&|>>|>\||<>|<<<|<<|[;&|()<>]')
SUBSCRIPT = re.compile(r'[A-Za-z_]\w*\[(?:[^\]\n\'"`\\$]|\$(?!\())*\]\+?=')  # a[i&1]=, whose operators are arithmetic
HEREDOC = re.compile(r'<<(-?)[ \t]*(?:([\'"])([^\'"\n]+)\2|\\?([^\s;&|()<>\'"\\]+))(?=[\s;&|()<>]|\Z)')
REDIRECT = {'<', '>', '>>', '>&', '<&', '&>', '&>>', '>|', '<>', '<<'}


class Op(str):
    """An operator token; a quoted or escaped `&` is a plain word."""


class Doc(str):
    """A token holding a heredoc's body, which is data."""


def separator(w):
    """True for a token between commands: an operator, or `{`, `}` or `!` as a word."""
    return w in SEPARATORS and (isinstance(w, Op) or w in ('{', '}', '!'))


def substitution(text, i, subs):
    """The end of the command substitution at i (`$(...)`, backticks), process substitution (`<(...)`), parameter expansion
    (`${...}`) or `$[...]`, or of the character there when it opens none. Its command goes to subs; an arithmetic or parameter
    expansion gives only the substitutions in it."""
    if text.startswith('(', i + 1) and text[i] in '$<>':
        found, nested, end = scan(text, i + 2, True)
        subs += nested if found is None else [text[i + 2:end - 1]]
        return end
    if text.startswith('${', i):
        j, inner, runs, depth = i + 2, [], bool(re.match(r'[\s|]', text[i + 2:i + 3])), 0  # runs: `${ command; }` of bash 5.3
        while j < len(text) and (text[j] != '}' or depth):
            if text[j] == '"':
                j = quoted(text, j + 1, inner)[1]
            elif m := re.compile(r"\$'(?:[^'\\]|\\.)*'|'[^']*'", re.S).match(text, j):
                j = m.end()
            elif text[j] in '$`':
                j = substitution(text, j, inner)
            else:
                depth += runs and (text[j] == '{') - (text[j] == '}')
                j += 1 + (text[j] == '\\')
        subs += [text[i + 2:j]] if runs else inner
        return j + 1
    m = re.compile(r'`((?:[^`\\]|\\.)*)`|\$\[(?:[^\]\n`$]|\$(?!\())*\]', re.S).match(text, i)
    subs += [m[1]] if m and m[1] is not None else []
    return m.end() if m else i + 1


def quoted(text, i, subs, stop='"'):
    """(value, end) of the double-quoted text whose content starts at i, or with stop '' of a heredoc's body; its command
    substitutions go to subs."""
    out = []
    while i < len(text) and text[i] != stop:
        if m := re.compile(r'[^"\\$`]+' if stop else r'[^\\$`]+').match(text, i):
            out.append(m[0])
            i = m.end()
        elif text[i] == '\\':
            out.append('' if text[i + 1:i + 2] == '\n' else text[i + 1:i + 2] if text[i + 1:i + 2] in '$`"\\' else text[i:i + 2])
            i += 2
        else:
            end = substitution(text, i, subs)
            out.append(text[i:end])
            i = end
    return ''.join(out), i + 1


def scan(text, i=0, nested=False):
    """(tokens, commands of its substitutions, end) of the shell text from i, up to the `)` that closes it when nested (tokens
    None when that ends an arithmetic expansion): words without their quotes, a substitution or `((...))` kept as it is
    written, operators (a newline as `;`) as Op, and each heredoc as Doc. Comments and line continuations are dropped, and an
    unterminated quote or heredoc runs to the end of the text."""
    out, subs, docs, word, first = [], [], [], None, i
    opened, closed = [], (-1, -1)  # (position, index in out, may open `((`, index in subs) of each open `(`, position None for a case; the last closed pair
    procs = []  # the indices in subs of process substitutions, which arithmetic has none of: `i <(n&3)`

    def compare(k):
        """Drops the process substitutions from subs[k] on: they stand in arithmetic."""
        while procs and procs[-1] >= k:
            del subs[procs.pop()]

    def leads(k):
        """True when out[k] would be in command position."""
        return k == 0 or separator(out[k - 1]) or out[k - 1] in PREFIXES

    while i < len(text):
        c, start = text[i], i
        if word is None and (m := SUBSCRIPT.match(text, i)) and leads(len(out)):
            word, i = m[0], m.end()
        elif m := PLAIN.match(text, i):
            word, i = (word or '') + m[0], m.end()
        elif c == '\\':
            word, i = word if text[i + 1:i + 2] == '\n' else (word or '') + text[i + 1:i + 2], i + 2
        elif c == "'":
            i = (text.find("'", i + 1) + 1 or len(text) + 1)
            word = (word or '') + text[start + 1:i - 1]
        elif text.startswith("$'", i):
            m = re.compile(r"(?:[^'\\]|\\.)*", re.S).match(text, i + 2)
            word, i = (word or '') + m[0].replace('\\n', '\n').replace("\\'", "'"), m.end() + 1
        elif c == '"':
            value, i = quoted(text, i + 1, subs)
            word = (word or '') + value
        elif c == '#' and word is None:
            i = (text.find('\n', i) + 1 or len(text) + 1) - 1
        elif c in '#$`' or c in '<>' and text.startswith('(', i + 1) and (i == 0 or text[i - 1] in ' \t\n=(;&|<>'):
            known = len(subs)
            i = substitution(text, i, subs)
            procs += range(known, len(subs)) if c in '<>' else ()
            word = (word or '') + text[start:i]
        else:
            if word is not None:
                if word == 'in' and out[-2:-1] == ['case'] and leads(len(out) - 2):
                    opened.append((None, len(out), False, 0))
                elif word == 'esac' and opened and opened[-1][0] is None and (leads(len(out)) or out[-1] == 'in'):
                    opened.pop()
                out.append(word)
                word = None
            i += 1
            if c == '\n':
                out.append(Op(';'))
                i = start
                shift = any(double or nested and at == first for at, _, double, _ in opened)  # in an open arithmetic expression
                for k, m in docs:  # the bodies follow the line in order; there `<<` is a shift
                    end = re.compile(r'\n%s%s(?=\r?(?:[\n)]|\Z))' % (r'\t*' * bool(m[1]), re.escape(m[3] or m[4]))).search(text, i)
                    if end or not shift:
                        out[k], i = Doc(text[i + 1:end.start() if end else len(text)]), end.end() if end else len(text)
                        if m[4] and '\\' not in m[0]:  # an unquoted end word: bash runs the substitutions of the body
                            quoted(out[k], 0, subs, '')
                docs, i = [], i + (i == start)
            elif m := OPERATOR.match(text, start):
                if m[0] == '<<' and (doc := HEREDOC.match(text, start)):
                    docs.append((len(out), doc))
                    m = doc
                i = m.end()
                if c == '(':
                    opened.append((start, len(out), text.startswith('(', i) and (leads(len(out)) or out[-1] == 'for'), len(subs)))
                elif c == ')' and not opened and nested:
                    if closed == (first, start - 1):
                        compare(0)
                        return None, subs, i
                    return out, subs, i
                elif c == ')' and opened and opened[-1][0] is not None:
                    at, k, double, mark = opened.pop()
                    if double and closed == (at + 1, start - 1):  # ((...)) is arithmetic: its `&` and `<<` are no operators
                        out[k:], docs = [text[at:i]], [d for d in docs if d[0] < k]
                        compare(mark)
                        m = [';']
                    closed = at, start
                out.append(Op('<<' if m[0].startswith('<<') and m[0] != '<<<' else m[0]))
    return out + [word] * (word is not None), subs, i


@functools.lru_cache(maxsize=None)
def tokens(command):
    """(tokens, commands of its substitutions) of command."""
    return scan(command)[:2]


def words(command):
    """The shell words of command without heredocs and comments, separators as their own words."""
    return [w for w in tokens(command)[0] if not isinstance(w, Doc)]


def commands(command, prefixes=False):
    """(words, index, word) of each word in command position of a command or its words, after separators, prefixes with their options, and variable
    assignments; with prefixes, each prefix in command position too."""
    ws, start, prefixed, skip = command if isinstance(command, list) else words(command), True, False, False
    for i, w in enumerate(ws):
        if separator(w):
            start, prefixed, skip = True, False, False
        elif skip:
            skip = False
        elif start and isinstance(w, Op):  # a redirection before the command
            skip = True
        elif start and w.isdigit() and isinstance(next(iter(ws[i + 1:i + 2]), ''), Op) and ws[i + 1] in REDIRECT:
            pass
        elif start and (SYSTEM_BIN.sub('', w, 1) in PREFIXES or re.match(r'[A-Za-z_]\w*(?:\[[^\]]*\])?\+?=', w)):
            prefixed = prefixed or '=' not in w
            if prefixes and '=' not in w:
                yield ws, i, w
        elif start and prefixed and re.fullmatch(r'-p?[vV]', w) and ws[i - 1].endswith('command'):  # only looks its word up
            start = False
        elif start and prefixed and w.startswith('-') and w != '-':
            skip = w in OPTARG or bool(re.fullmatch(r'-[A-Za-z]+[ugfo]', w))  # sudo -iu me
        elif start:
            start = False
            yield ws, i, w


def detaches(command):
    """The detaching word of command, or '': a lone `&` ending a command with no `wait` in command position after it, or
    nohup, setsid or disown in command position."""
    ws = words(command)
    found = [(i, w) for _, i, w in commands(command, prefixes=True) if w.rsplit('/', 1)[-1] in DETACHERS]
    if found:
        return found[0][1].rsplit('/', 1)[-1]
    waits = [i for _, i, w in commands(command) if w == 'wait']
    if word := next(filter(None, map(detaches, tokens(command)[1])), ''):
        return word
    return '&' if any(w == '&' and isinstance(w, Op) and not any(j > i for j in waits) for i, w in enumerate(ws)) else ''


def program(word):
    """The program word names: its last path component in lower case, without `.exe`."""
    return re.split(r'[/\\]', word)[-1].lower().removesuffix('.exe')


def target(ws, i):
    """The index of the command that ws[i], a word in command position, finally runs: past runners (`timeout -s KILL 10 x`,
    `perf stat -e y x`, `ccache x`) with their options, and the prefixes and assignments after them."""
    while i < len(ws) and program(ws[i]) in RUNNERS:
        at, runner, i = i, program(ws[i]), i + 1
        i += runner in SUBWORD and i < len(ws) and not ws[i].startswith('-')
        operand = r'[\d.]+[smhd]?|0x[\da-fA-F]+' + {'timeout': r'|\$(?:\{?\w+\}?|\(.*|\{\w+:?-.*)', 'start': r'|//?\w+|[^\\/]*\s[^\\/]*|'}.get(runner, '')
        while i < len(ws) and (ws[i].startswith('-') or re.fullmatch(operand, ws[i])):
            i += 1 + (ws[i] in VALUED.get(runner, ()) and i + 1 < len(ws))
        if runner == 'flock':  # its lock file, then a command or `-c` and a command line, which handed() reads
            i += 1
            if ws[i:i + 1] in (['-c'], ['--command']):
                return at
        i += next((k for _, k, _ in commands(ws[i:])), 0)
    return i


POWERSHELL = re.compile(r"""@'\r?\n(?P<a>.*?)\r?\n'@|'(?P<b>(?:[^']|'')*)'|@"\r?\n(?P<c>.*?)\r?\n"@|"(?P<d>(?:[^"`]|`.|"")*)\"|(?P<note><#.*?#>|(?<![^\s;(){}|&])#[^\n]*)"""
                        r"""|`(?P<e>\r?\n|.)|(?P<set>\$[\w:.]+\s*\+?=)|(?P<brace>[{}])|(?P<list>(?<=['"])\s*,\s*(?=['"])|@\((?=\s*['"]))|\\""", re.S)


def posix(command):
    """The PowerShell text command as scan() reads it: its strings and here-strings in bash's quotes, backslashes literal,
    braces as separators, a list of strings as words, and a leading `$name =`, comments and backtick escapes dropped."""
    def inside(m):
        c = m[1] or m[0]
        return {'n': '\n', 'r': '', 't': '\t'}.get(c, c) if c not in '\\"`$' else '\\' + c

    def one(m):
        text = m['a'] if m['a'] is not None else m['b']
        if text is not None:
            return shlex.quote(text if m['b'] is None else text.replace("''", "'"))
        text = m['c'] if m['c'] is not None else m['d']
        if text is not None:
            return '"%s"' % re.sub(r'`(.)|["\\`]', inside, text if m['d'] is None else text.replace('""', '`"'), flags=re.S)
        return ' ; ' if m['brace'] else '\\\\' if m[0] == '\\' else ' ' if m['note'] or m['set'] or m['list'] or m['e'].strip() == '' else m['e']
    return POWERSHELL.sub(one, command)


def joined(args):
    """args as one command line."""
    return args[0] if len(args) == 1 else ' '.join(shlex.quote(a) if not a or re.search(r'[\s\'"\\]', a) else a for a in args)


def handed(ws):
    """(command lines that one simple command, its words without redirections, hands to another shell, the function that
    turns its standard input into command lines for that shell or None). Two lines are two readings of the same one."""
    i = target(ws, next((i for _, i, _ in commands(ws)), len(ws)))
    name, args = program(ws[i]) if i < len(ws) else '', ws[i + 1:]
    if name in SHELLS or name in ('source', '.'):
        reads = text = False
        while args and args[0][:1] in ('-', '+') and args[0] != '-':
            option = args.pop(0)
            letters = option[1:] if option[1:].isalpha() and option[1:] not in LONG else ''
            if 'n' in letters and option[0] == '-':  # only checks the syntax
                return [], None
            reads, text = reads or 's' in letters, text or 'c' in letters
            if letters[-1:] in ('o', 'O') or option.lstrip('-') in ('rcfile', 'init-file'):  # -euo pipefail
                args = args[1:]
            if option == '--':
                break
        if text:
            return args[:1], None
        if args and args[0].startswith('<('):
            return written(args[0]), None
        return [], str if reads or not args or args[0] in ('-', '/dev/stdin') else None  # else an argument is a script file
    if name in ('su', 'runuser', 'script', 'flock'):
        k = next((k for k, a in enumerate(args) if re.fullmatch(r'-[A-Za-z]*c|--(?:session-)?command', a)), len(args))
        if k + 1 < len(args):
            return [args[k + 1]], None
        if name == 'runuser' and args[:1] in (['-u'], ['--user']):
            return [joined(args[3 if args[2:3] == ['--'] else 2:])], None
        return [], str if name in ('su', 'runuser') else None
    if name in ('start-process', 'saps'):  # hands its arguments on joined by spaces, unquoted
        line, args = [], iter(args)
        for a in args:
            key = a[1:].lower() if a[0:1] == '-' and len(a) > 2 else ' '  # a parameter may be cut short
            if any(p.startswith(key) for p in ('windowstyle', 'workingdirectory', 'verb', 'credential', 'redirectstandardinput', 'redirectstandardoutput', 'redirectstandarderror')):
                next(args, None)
            elif not any(p.startswith(key) for p in ('filepath', 'argumentlist', 'args', 'wait', 'nonewwindow', 'passthru')):
                line.append(a.replace(',', ' ') if not re.search(r'\s', a) else a if line else shlex.quote(a))  # the program's path may hold spaces
        line = ' '.join(line)
        return [line.replace('\\', '\\\\'), line], None
    if name not in HOSTS:
        return [], None
    read = posix if name in ('powershell', 'pwsh', 'iex', 'invoke-expression') else str
    given = next((k for k, a in enumerate(args) if name in ('powershell', 'pwsh') and len(a) > 1 and '-command'.startswith(a.lower())), None)
    if given is not None:
        args = args[given + 1:]
    while args and given is None and re.fullmatch(r'-.*|//?\w(:\w+)?|~', args[0], re.S):
        args = args[1 + (args[0].lower() in HOSTARG):]
    if not args or args == ['-']:
        return [], read
    line = joined(args)
    if name == 'cmd':
        line = re.sub(r"""(?i)((?:^|[&|(])\s*start\s+(?://?\w+\s+)*)(?:"[^"]*"|'[^']*')""", r'\1', line)  # a quoted first word of start is a title
    return [read(line)] + [line.replace('\\"', '\\\\"')] * (name == 'cmd' and '\\"' in line), None  # cmd: a folder's last `\` before its quote


@functools.lru_cache(maxsize=None)
def walk(command, fed=()):
    """([(command line, its standard input)] that command, whose standard input holds the texts fed, hands to other shells, the
    texts it may write): the words after wsl, cmd, powershell or eval and their options, the argument of -c of a shell, su or
    script, the heredoc, here-string, piped or substituted text a shell reads, and the substitutions. No git hook knows the
    session behind wsl, so there only these checks stop a push or a submission."""
    found, subs = tokens(command)
    lines = [(s, ()) for s in subs]
    # each open group or compound command: its opener, its input, what it writes (a dict as an ordered set), what handed() gave in it
    stack, closed = [('', fed, {}, [])], []
    ws, docs, away, given, wrote, k = [], [], False, None, None, 0  # given: the texts of the pipe before; wrote and closed: those and the last of the group just closed

    def close():
        nonlocal wrote, closed
        _, _, wrote, closed = stack.pop()
        stack[-1][3].extend(closed)

    found = [*found, Op(';')]
    while k < len(found):
        w, k = found[k], k + 1
        if isinstance(w, Doc) or isinstance(w, Op) and (w == '<<<' or w in REDIRECT):
            fd = ws.pop() if ws and ws[-1].isdigit() else ''
            to = found[k] if k < len(found) and not isinstance(w, Doc) and not isinstance(found[k], (Op, Doc)) else None
            k += to is not None
            if isinstance(w, Doc):
                docs.append(w)
            elif to is not None and w == '<<<':
                docs.append(to)
            elif to is not None and w == '<' and to.startswith('<('):
                docs += written(to)
            elif '>' in w and w != '<>' and fd in ('', '1') and to not in ('1', '/dev/stdout'):
                away = True  # to a file, not to the pipe
            continue
        if not separator(w):
            ws.append(w)
            continue
        if ws and wrote is not None:  # `(...) then ...`
            stack[-1][2].update(wrote)
            wrote = None
        if ws or docs or away or wrote is not None:
            at = next((i for _, i, _ in commands(ws)), len(ws))
            for word in ws[:at + 1]:
                if word in OPENERS:
                    stack.append((word, stack[-1][1] if given is None else given, {}, []))
                    given = None
            if ws[at:at + 1] and ws[at] in CLOSERS and stack[-1][0] in OPENERS:
                close()
            if wrote is not None:  # a heredoc after the group is its commands' input
                lines += [(line, tuple(docs)) for new, _ in closed for line in new if docs] + [(read(t), ()) for _, read in closed for t in docs if read]
                wrote.update(dict.fromkeys(docs))
            else:
                texts = (*docs, *(stack[-1][1] if given is None else given))
                new, read = handed(ws)
                if new or read:
                    stack[-1][3].append((new, read))
                lines += [(line, texts) for line in new] + [(read(t), ()) for t in texts if read]
                if ws[at:at + 1] and ws[at].startswith(('$(', '`', '${')):  # runs what the substitution writes
                    lines += [(t, ()) for t in written(ws[at])]
                at = target(ws, at)
                args = ws[at + 1:]
                if ws[at:at + 1] and program(ws[at]) in ('echo', 'printf', 'write-output'):
                    while args and re.fullmatch(r'-[neE]+', args[0]):
                        args.pop(0)
                    texts = [t.replace('\\n', '\n') for t in (' '.join(args), *args * (program(ws[at]) == 'printf'))]
                else:
                    texts = (*texts, *ws[at:] * (len(ws) == at + 1))  # 'text' | wsl bash, in PowerShell
                wrote = dict.fromkeys(texts)
            wrote = {} if away else wrote
            given = tuple(wrote) if w in ('|', '|&') else None
            if given is None:
                stack[-1][2].update(wrote)
            ws, docs, away, wrote = [], [], False, None
        if w in ('(', '{'):
            stack.append((w, stack[-1][1] if given is None else given, {}, []))
            given = None
        elif (stack[-1][0], w) in (('(', ')'), ('{', '}')):
            close()
    return lines, [t for _, _, texts, _ in stack for t in texts]


def written(word):
    """The texts that the substitutions of word may write."""
    return [t for sub in tokens(word)[1] for t in walk(sub)[1]]


def layers(command):
    """command and every command line it hands to another shell, however deep."""
    found = {(command, ()): None}
    lines = list(found)
    for line in lines:
        for new in walk(*line)[0]:
            if new not in found:
                found[new] = None
                lines.append(new)
    return list(dict.fromkeys(line for line, _ in lines))


def git_calls(command):
    """(subcommand, its words up to the next separator) of each git command in command position."""
    for ws, i, _ in commands(command):
        i = target(ws, i)
        if i < len(ws) and program(ws[i]) == 'git':
            j = i + 1
            while j < len(ws) and ws[j].startswith('-'):
                j += 1 + (ws[j] in ('-C', '-c', '--git-dir', '--work-tree', '--namespace') and j + 1 < len(ws))
            if j < len(ws):
                yield ws[j], ws[j + 1:next((k for k in range(j + 1, len(ws)) if separator(ws[k])), len(ws))]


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


def script(ws, i):
    """The index of the script that a python or pypy interpreter at i runs, past its options; i for any other program."""
    if i < len(ws) and re.fullmatch(r'(python|pypy|py)[\d.]*', program(ws[i])):
        i += 1
        while i < len(ws) and ws[i].startswith('-') and ws[i] != '-':
            i += 1 + (ws[i] in ('-X', '-W') and i + 1 < len(ws))
    return i


def submits(command):
    """True when command runs 04-submit.py itself or through a python or pypy interpreter (options between)."""
    for ws, i, _ in commands(command):
        i = script(ws, target(ws, i))
        if i < len(ws) and program(ws[i]) == SUBMIT:
            return True
    return False


QUIET = {'cd', 'pushd', 'popd', 'ls', 'echo', 'printf', 'cat', 'head', 'tail', 'grep', 'rg', 'true', 'test', '[', 'date', 'export', 'set', 'sleep'}  # change no file a check reads
WRITES = {'>', '>>', '>|', '&>', '&>>', '<>', '>&'}  # redirections that may (repeats())


def repeats(command, cwd):
    """Why a test or check that command runs need not run (refusal() of _00_records.py), or ''. One whose folder, arguments or
    environment the text leaves open (a cd before a relative path, input without its folder, a variable, a glob, an exported
    setting) runs, and so does one after a command that may change a file or pass a chosen test (none of QUIET, or one that
    writes to a file), and every one when the records cannot be read."""
    if not re.search(r'_tester\.py|0[237]-(?:integration|consistency|checks)\.py', command):
        return ''
    moved, changed, setting = not cwd, False, re.compile(r'(CXX|CP_(?:TEST|COMPARE)_\w+)=(.*)', re.S)
    try:
        sys.path.insert(0, str(ROOT / '96-Local Testing'))
        import _00_records as records
        named = {m for m in re.findall(r'\b(CXX|CP_(?:TEST|COMPARE)_\w+)=', command) if m not in records.SAME}
        for ws, i, w in commands(command):
            moved = moved or w in ('cd', 'pushd', 'popd')
            at = target(ws, i)
            start = next((k + 1 for k in range(at - 1, -1, -1) if separator(ws[k])), 0)
            if changed or any(isinstance(ws[k], Op) and ws[k] in WRITES and ws[k + 1] != '/dev/null' and not (ws[k] == '>&' and re.fullmatch(r'\d+|-', ws[k + 1])) for k in range(start)):
                break
            changed = at < len(ws) and not separator(ws[at]) and program(ws[at]) not in QUIET
            i = script(ws, at)
            if i >= len(ws) or i > at and program(ws[at]) not in ('python', 'python3'):  # another interpreter is another check
                continue
            end = next((k for k in range(i, len(ws)) if separator(ws[k]) or isinstance(ws[k], Op)), len(ws))
            name, *argv = ws[i:end] or ['']
            argv = argv[:-1] if end < len(ws) and argv and argv[-1].isdigit() and ws[end] in REDIRECT else argv  # the 2 of `2>&1`
            path = Path(cwd or '', name)
            if moved and not Path(name).is_absolute() or any(re.search(r'[$`*?\[]', x) for x in (name, *argv)) or not path.is_file():
                continue
            env = dict(m.groups() for x in ws[start:at] if (m := setting.fullmatch(x)))
            if named <= env.keys() and (path := path.resolve()).is_relative_to(ROOT) and not any('$' in v or '`' in v for v in env.values()):
                if why := records.refusal(ROOT, path.relative_to(ROOT).as_posix(), argv, os.environ | env):
                    return f'{path.name}: {why}'
    except Exception:  # a record or module of another shape never stops a command
        pass
    return ''


def binary(word):
    """True when word, in command position, names a built program: an ELF file, or a missing path without a script
    suffix; never a system program or an interpreter."""
    name = word.rsplit('/', 1)[-1]
    if '/' not in word or word.startswith((*SYSTEM, '((')) or re.fullmatch(r'(?:python|pypy|node|perl|ruby|bash|sh)[\d.]*', name) or re.search(r'[$*?\[`]', word):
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
    """CAP_NOTE for the first compile or built-binary run in command position, process substitutions included and command
    substitutions not, else ''."""
    for w in words(command):
        if w.startswith(('<(', '>(')) and w[2:-1] in tokens(command)[1] and (note := uncapped(w[2:-1])):
            return note
    for ws, i, w in commands(command):
        i = target(ws, i)
        w = ws[i] if i < len(ws) and not separator(ws[i]) else ''
        args = ws[i + 1:next((j for j in range(i + 1, len(ws)) if separator(ws[j]) or isinstance(ws[j], Op)), len(ws))]
        args = args[:-1] if args and args[-1].isdigit() else args  # 2>&1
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
    """Bash, Monitor and PowerShell: the text checks; Bash alone also the snapshot `post` compares against."""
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
    if data.get('tool_name') == 'PowerShell':
        command = posix(command)
    try:
        lines = layers(command)
    except RecursionError:
        return deny('This command nests substitutions too deeply for the push and submission checks (.claude/hooks/shell.py): split it.')
    if word := next(filter(None, map(unhooked, lines)), ''):
        return deny(f'This `git commit` skips the commit hook (`{word}`), which is never bypassed (CLAUDE.md, Start Here): fix what the hook '
                    'reports and commit without it.')
    if any(map(pushes, lines)):
        return deny("Pushing is the user's (CLAUDE.md, Git): print the push command for them to run instead.")
    if any(map(submits, lines)):
        return deny("Submitting is the user's (01-principles.md, Scope Discipline): ask them to run 04-submit.py themselves, "
                    "for example with `! CP_USER=1 python3 '97-Online Testing/04-submit.py'`.")
    if data.get('tool_name') != 'PowerShell' and (word := detaches(command)):  # there `&` calls a program
        return deny(f'This command detaches (`{word}`), so it would outlive the session and send no completion notice (CLAUDE.md, '
                    'Commands): run it in the foreground with a timeout of up to 600000 ms, or with the Bash tool\'s run_in_background.')
    if data.get('tool_name') != 'PowerShell' and (why := repeats(command, data.get('cwd'))):
        return deny(why)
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
    bad += outdated([p for p in TEMPLATES if p in changed], ROOT)
    out = {}
    if bad:
        fresh = [p for p in bad if after.get(p, ['  '])[0] == '??']
        known = [p for p in bad if p not in fresh]
        fix = [f'git restore --source={old[:12] or "HEAD"} --staged --worktree -- {" ".join(map(shlex.quote, known))}'] * bool(known)
        fix += [f'rm -- {" ".join(map(shlex.quote, fresh))}'] * bool(fresh)
        out = {'decision': 'block', 'reason': (
            'This command changed protected files: ' + ', '.join(bad) + '. OLD/ and 97-Legacy/ excerpts are immutable '
            '(01-principles.md, Scope Discipline) and the templates of 99-Workspace are generated (97-Online Testing/03-workspace.py). Restore: '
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


def outdated(paths, root):
    """Those of the generated templates `paths` that `03-workspace.py --check` does not call current in the checkout `root`."""
    if not paths:
        return []
    out = subprocess.run([sys.executable, '97-Online Testing/03-workspace.py', '--check'], cwd=root, capture_output=True, timeout=60).stdout
    current = [line for line in out.decode('utf-8', 'replace').splitlines() if line.startswith('Current: ')]
    return [p for p in paths if not any(line.endswith('/' + p) for line in current)]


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
    if not untrusted and any(p in staged for p in TEMPLATES):  # all of them, since one generator run writes them
        index = {p: run('ls-files', '--', p) for p in TEMPLATES}
        ours = [p for p in TEMPLATES if p in staged or index[p] or (root / p).exists()]  # a worktree may be older than one
        old = set(outdated(ours, root))
        if bad := [p for p in ours if p in old or not index[p] or run('diff', '--name-only', '--', p)]:
            errors.append(f"Generated: {', '.join(bad)}: run python3 '97-Online Testing/03-workspace.py', then stage the whole file.")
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
