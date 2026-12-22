#!/usr/bin/env python3
"""Stop hook: refuse the end of a turn whose reply holds a Not Done list with an item that does not start with its reason
(01-principles.md, Scope Discipline, the four reasons; SUP49, user decision 2026-12-22). untagged() is the rule, which
gaps.py applies to the list it prints from a ledger, so that list passes here as printed.

A list is what follows the reply's last `Not Done` label: a heading, an emphasized or a plain label that ends its line
or is followed by a colon or dash, or an emphasized `Not Done` with its colon inside a line (`Not done: ...` in plain
prose, `is **not done**: ...` and a label in a quoted line, `> ...`, are none). Its items are the outermost bullets, or the text beside or under the label without any; it ends at a heading, another bold label or an unindented paragraph after a blank line, and
`none` is an empty list. A fenced block belongs to the item above it and counts as a command. The reply comes from the
input's last_assistant_message, since the transcript may lack it at Stop. Input without that field, a plan that does
not load (follow-ups then go unchecked) and an error in this hook are said to the user in a systemMessage and never
hold the turn. Claude Code itself ends a turn after 8 refusals in a row."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FENCE = re.compile(r'^([ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?)(`{3,}(?=[^`\n]*$)|~{3,}).*?(?:^[ \t]*\2[`~]*[ \t]*$|\Z)', re.M | re.S)
MARK, ASIDE = r'(?:\*\*|__|\*|_)', r'(?:[ \t]*\([^)\n]*\))?'  # emphasis; `(two)` after the label
END = rf'{ASIDE}(?:[:—–-]{MARK}|{MARK}?{ASIDE}[ \t]*(?::{MARK}?|[—–]|-(?=\s)|\.?$))'
HEAD = re.compile(rf'(?:^[ \t]*#{{1,6}}[ \t]+(?:\d+[.)][ \t]+)?{MARK}?(?i:not done)(?:,[^\n:]*)?{END}'  # a heading, also `, by Package`
                  rf'|^[ \t]*(?:[-*+][ \t]+)?(?:{MARK}(?i:not done)|Not Done){END}'
                  rf'|(?:^|(?<=[ \t])){MARK}Not Done{ASIDE}(?:[.:—–]{MARK}|{MARK}[ \t]*:))[ \t]*', re.M)
BULLET = re.compile(r'([ \t]*)(?:[-*+•]|\d+[.)])[ \t]+(.*)')
LABEL = re.compile(r'#{1,6} |\*\*[^*]+(?::\*\*|\*\*:|\*\*\s*$)')
NONE = re.compile(r'[*_`]*none[*_`]*\.?[*_`]*', re.I)
TAG = re.compile(r'[*_`]*(asked|waits|blocked|follow-up on [*_`]*([A-Z]+\d+))[*_`]*(?:[ \t]*\([^)]*\))?[*_`]*:', re.I)
QUOTED = re.compile(r'`([^`]+)`|"([^"]+)"|“([^”]+)”')
BLOCKER = re.compile(r'(?i:\b(?:hooks?|push(?:es|ing)?|submi(?:ts?|tting|ssions?)|pre-commit)\b)|\bOLD\b|97-Legacy|\b[\w-]+\.(?:py|md)\b')


def flat(text):
    """text without quote marks, in lower case and with single spaces."""
    return ' '.join(re.sub(r'[`"“”]', '', text).lower().split())


def followup(text, packages, spans=()):
    """(id, span) of the first open follow-up text names: the id of its package, and a span of text in backticks or quotes
    (or of spans) that the follow-up holds, or the whole follow-up when text repeats it; None without one. A span has 8
    characters or more; case and spacing do not count."""
    spans = [q for q in [*(q for g in QUOTED.findall(text) for q in g), *spans] if len(q.strip()) >= 8]
    for p in packages:
        for x in p.get('followups', []) if re.search(rf'\b{re.escape(p["id"])}\b', text, re.I) else []:
            if span := next((q for q in spans if flat(q) in flat(x)), x if flat(x) in flat(text) else None):
                return p['id'], re.sub(r'[`"“”]', '', span)
    return None


def untagged(item, packages=None):
    """Why a Not Done item does not show its reason, else ''; packages None leaves the follow-ups unchecked."""
    m = TAG.match(item)
    if not m:
        return 'starts with no reason tag'
    tag, pid = m[1].lower(), (m[2] or '').upper()
    if tag == 'asked' and not re.search(r'\b\d{4}-\d\d-\d\d\b', item):
        return "gives no date of the user's decision"
    if tag == 'waits' and not re.search(r'`[^`]+`', item):
        return 'gives no command that resumes it, in backticks'
    if tag == 'blocked' and not BLOCKER.search(item, m.end(1)):
        return 'names no hook or rule'
    if pid and packages is not None and not followup(item, [p for p in packages if p['id'] == pid]):
        return f'quotes no open follow-up of {pid} (8 characters or more of its text, in quotes; `plan.py show {pid}` lists them)'
    return ''


def items(text):
    """The items of the reply's last Not Done list, each on one line."""
    text = FENCE.sub(lambda m: m[1] + '`fenced`', text)
    heads = [m for m in HEAD.finditer(text) if not re.match(r'[ \t]*>', text[text.rfind('\n', 0, m.start()) + 1:])]
    out, base, blank = [], None, False  # base: the outermost bullets' indentation
    for line in text[heads[-1].end():].split('\n') if heads else []:
        bullet, body = BULLET.match(line), line.strip()
        if not body:
            blank = True
            continue
        if bullet and (base is None or len(bullet[1]) <= base):
            if base is None:  # the text before them introduces them
                out.clear()
            base = len(bullet[1])
            out.append(bullet[2].strip())
        elif not out and not body.startswith('#'):
            out.append(body)
        elif out and (line[0] in ' \t' or body == '`fenced`' or not (blank or LABEL.match(body))):
            out[-1] += ' ' + body
        else:
            break
        if len(out) == 1 and NONE.fullmatch(out[0]):
            return []
        blank = False
    return out


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or 'last_assistant_message' not in data:
        return {'systemMessage': 'Report hook: its input carries no last_assistant_message, so Not Done lists go unchecked '
                                 '(.claude/hooks/report.py; check the Stop hook input format).'}
    found, out, packages = items(data['last_assistant_message'] or ''), {}, None
    if any((m := TAG.match(i)) and m[2] for i in found):
        try:
            packages = json.loads((ROOT / '00-Guidelines/13-Plan/packages.json').read_text())['packages']
        except (OSError, ValueError, KeyError, TypeError) as exc:
            out['systemMessage'] = f'Report hook: packages.json does not load ({exc}), so cited follow-ups go unchecked.'
    if bad := [f'- {i[:160]}\n  {why}' for i in found if (why := untagged(i, packages))]:
        out |= {'decision': 'block', 'reason': (
            'Not Done items without their reason (01-principles.md, Scope Discipline):\n' + '\n'.join(bad) + '\nStart each bullet with '
            '`asked:` (with the date the user declined or postponed it), `waits:` (the job or limit, and its resume command in backticks), '
            '`follow-up on <id>:` (quoting the open follow-up) or `blocked:` (the hook or rule). Do any other item now, or ask it through '
            'AskUserQuestion; leave out what nobody asked for and no rule requires. Then repeat only the two closing lists, corrected.')}
    return out


if __name__ == '__main__':
    try:
        result = main()
    except Exception as exc:  # a hook must never hold a turn by failing
        result = {'systemMessage': f'Report hook failed ({exc!r}), so Not Done lists go unchecked (.claude/hooks/report.py).'}
    if result:
        print(json.dumps(result))
