#!/usr/bin/env python3
"""PreToolUse guard: protect archives, generated files, git's own files (.git/, any repository) and the experiments the
user accepted (.claude/harness.json, any checkout), block edits of a shared plan file that a landing will overwrite (user
decision 2026-12-26), and block context-blowing reads."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIG = 48 * 1024
PLAN = '00-Guidelines/13-Plan/packages.json'


def deny(reason):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': reason}}))


def result(inp, path):
    """(the file's text now, its text after this Edit or Write)."""
    text = path.read_text() if path.is_file() else ''
    old, new = inp.get('old_string', ''), inp.get('content', inp.get('new_string', ''))
    return text, inp['content'] if 'content' in inp else text.replace(old, new) if inp.get('replace_all') else text.replace(old, new, 1)


def lifts(before, after):
    """What the text `after` of harness.json lifts of the experiment stop and `before` does not: the experiment ids it newly
    accepts (when either text does not parse, every hex id only `after` holds) and each model family it takes out of
    `experiment_stop` (harness.py stops Fable when the file or the list is missing)."""
    def parse(x):
        try:
            v = json.loads(x or '{}')
            stop = v.get('experiment_stop')
            return set(v.get('accepted_experiments') or ()), {str(f) for f in stop} if isinstance(stop, list) else {'claude-fable'}
        except (ValueError, AttributeError, TypeError):
            return None, {'claude-fable'}
    (old, was), (new, now) = parse(before), parse(after)
    if old is None or new is None:
        old, new = (set(re.findall(r'\b[0-9a-f]{8,64}\b', x)) for x in (before, after))
    return sorted(new - old) + [f'{f} out of experiment_stop' for f in sorted(was - now)]


def record(session, inp, path):
    """Journal which package entries this Edit or Write of packages.json changes (plan.py journal(); land.py reads it):
    the entries that differ between the file now and the file the call would leave. When either does not parse: the
    entry the edited region starts in (its nearest preceding id), every id inside the region and every id the new text
    names, and for a Write every id of both texts. shell.py journals what a Bash command changes in the file."""
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    import plan
    text, after = result(inp, path)
    old, new = inp.get('old_string', ''), inp.get('content', inp.get('new_string', ''))
    try:
        return plan.journal(ROOT, json.loads(text or '{}'), json.loads(after), session)
    except ValueError:
        pass
    ids = re.compile(r'"id": "([^"]+)"')
    at = [m.start() for m in re.finditer(re.escape(old), text)] if old else [0]
    touched = ({m[-1] for k in at for m in [ids.findall(text[:k])] if m} | set(ids.findall(new))
               | {i for k in at for i in ids.findall(text[k:k + len(old)])} | (set(ids.findall(text)) if 'content' in inp else set()))
    plan.journal(ROOT, {'packages': [{'id': i} for i in touched]}, {}, session)


def set_back(rel):
    """The folder in which a landing by worktree.py --finish, running or stopped, keeps the edits of this shared plan file,
    which it or its printed commands will write over the file; None for every other file, one to merge by hand included."""
    if not (ROOT / '.git').is_dir():  # a linked worktree lands nothing in place
        return None
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    try:
        import worktree
        found = worktree.recovery(ROOT) if (ROOT / '.git' / worktree.PENDING).exists() else None
    except (Exception, SystemExit):  # a broken tool never stops an edit
        return None
    return found[0] if found and rel in found[3] else None


def main():
    data = json.load(sys.stdin)
    tool, inp = data.get('tool_name'), data.get('tool_input') or {}
    raw = inp.get('file_path') or inp.get('notebook_path')
    if not raw:
        return
    path = Path(raw)
    path = path if path.is_absolute() else ROOT / path
    if tool in ('Edit', 'Write', 'NotebookEdit') and '.git' in (p.casefold() for p in path.resolve().parts):  # any case: macOS, Windows
        return deny("Git's own files (.git/) are not edited with Edit or Write: their config names the hooks that guard pushes "
                    'and commits (CLAUDE.md, Git). Use git commands instead.')
    parts = path.resolve().parts
    if tool in ('Edit', 'Write') and parts[-2:] == ('.claude', 'harness.json') and (found := lifts(*result(inp, path))):
        return deny(f'Accepting a server-side experiment ({", ".join(found)[:200]}) is the user\'s (.claude/skills/experiment/SKILL.md): '
                    'give them the --accept command instead.')
    if tool in ('Edit', 'Write') and ('.claude', 'hooks', '.state') in zip(parts, parts[1:], parts[2:]):
        return deny("The hooks' own state (.claude/hooks/.state) is written by the hooks alone.")
    try:
        rel = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return
    if tool in ('Edit', 'Write', 'NotebookEdit'):
        if (rel.startswith('OLD/') and rel != 'OLD/00-index.md') or ('/97-Legacy/' in rel and not rel.endswith('/97-Legacy/00-index.md')):
            return deny('Archived material under OLD/ and 97-Legacy/ is immutable; account for its features in the inventory and notes instead.')
        if rel in ('99-Workspace/template.cpp', '99-Workspace/template_lite.cpp'):
            return deny(f"{path.name} is generated: edit 01-Core/01-template.hpp, 02-debug.hpp or 02-debug_lite.hpp, then run python3 '97-Online Testing/03-workspace.py'.")
        if folder := set_back(rel):
            return deny(f'A landing by worktree.py --finish keeps the uncommitted edits of {rel} in {folder} and will write them back over this '
                        "one. Edit it once that landing has ended; if it has stopped, run the commands printed by python3 "
                        "'00-Guidelines/13-Plan/worktree.py' '<its worktree>' --finish first.")
        if rel == PLAN and tool in ('Edit', 'Write'):
            record(data.get('session_id') or '', inp, path)
        return
    if tool == 'Read':
        if rel.startswith('95-Resources/') and rel.endswith('.pdf') and not inp.get('pages'):
            return deny('Reference PDFs are not read whole; use the pages parameter for at most a few pages, or rely on the online catalogs in 00-Guidelines/09-sources.md.')
        if rel.startswith('00-Guidelines/Ledgers/') and rel.endswith('.json') and not inp.get('limit'):
            return deny('Machine ledgers are not read whole; query them with rg or a short python3 snippet.')
        if path.is_file() and path.stat().st_size > BIG and not (inp.get('limit') or inp.get('pages')):
            return deny(f'{rel} is {path.stat().st_size // 1024} KB; read a slice with offset/limit or search it with rg.')


if __name__ == '__main__':
    try:
        main()
    except Exception:  # Never break a tool call because the guard failed.
        pass
    sys.exit(0)
