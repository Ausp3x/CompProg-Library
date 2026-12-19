#!/usr/bin/env python3
"""PreToolUse guard: protect archives, generated files and git's own files (.git/, any repository), and block
context-blowing reads."""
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


def record(session, inp, path):
    """Journal which package entries this Edit or Write of packages.json changes (plan.py journal(); land.py reads it):
    the entries that differ between the file now and the file the call would leave. When either does not parse: the
    entry the edited region starts in (its nearest preceding id), every id inside the region and every id the new text
    names, and for a Write every id of both texts. shell.py journals what a Bash command changes in the file."""
    sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
    import plan
    text = path.read_text() if path.is_file() else ''
    old, new = inp.get('old_string', ''), inp.get('content', inp.get('new_string', ''))
    after = inp['content'] if 'content' in inp else text.replace(old, new) if inp.get('replace_all') else text.replace(old, new, 1)
    try:
        return plan.journal(ROOT, json.loads(text or '{}'), json.loads(after), session)
    except ValueError:
        pass
    ids = re.compile(r'"id": "([^"]+)"')
    at = [m.start() for m in re.finditer(re.escape(old), text)] if old else [0]
    touched = ({m[-1] for k in at for m in [ids.findall(text[:k])] if m} | set(ids.findall(new))
               | {i for k in at for i in ids.findall(text[k:k + len(old)])} | (set(ids.findall(text)) if 'content' in inp else set()))
    plan.journal(ROOT, {'packages': [{'id': i} for i in touched]}, {}, session)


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
    try:
        rel = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return
    if tool in ('Edit', 'Write', 'NotebookEdit'):
        if (rel.startswith('OLD/') and rel != 'OLD/00-index.md') or ('/97-Legacy/' in rel and not rel.endswith('/97-Legacy/00-index.md')):
            return deny('Archived material under OLD/ and 97-Legacy/ is immutable; account for its features in the inventory and notes instead.')
        if rel == '99-Workspace/template.cpp':
            return deny("template.cpp is generated: edit 01-Core/01-template.hpp or 02-debug.hpp, then run python3 '97-Online Testing/03-workspace.py'.")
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
