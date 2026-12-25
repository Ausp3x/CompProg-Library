"""What a quick-mode coverage run left unreached that a full-mode run may reach (05-testing.md, Coverage).

07-checks.py --coverage runs a contest header's testers in quick mode and, when unexplained() names something, in full mode
too. Two kinds of leftovers start no full run: the outcome of an assertion's operand after which the whole assertion can only
fail (fails()), and a line the header's document already lists with a reason, found in today's text by the blob the document
names (cited()), unless neither outcome of a branch there was taken. In doubt a leftover counts as unexplained, which costs time and never a check: the listing prints every one
either way. Tester: 00-Tools/21-checks_tester.py.
"""
import difflib
from pathlib import Path
import re
import subprocess

TOKEN = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|&&|\|\||[()\[\]{}!]|\b(?:and|or|not)\b|[^\s()\[\]{}!&|"\']+|.', re.S)
RUN = re.compile(r'^Coverage run \((\d{4}-\d\d-\d\d), (header|lite) blob `([0-9a-f]{12})`')
CODE = re.compile(r'^Machine code \(\d{4}-\d\d-\d\d, (header|lite) blob `([0-9a-f]{12})`')
NUMBERS = re.compile(r'\blines? (\d+(?:(?:,? and |,? to |, ?|-)\d+)*)')


def tree(text):
    """An assertion's condition as nested tuples ('&&' or '||', left, right) over None, one per operand clang counts; ValueError
    for a condition whose operands clang counts another way (&& or || inside a call, an index, a lambda, ?: or below !)."""
    tokens, at = [t for t in TOKEN.findall(text) if not t.isspace()], 0
    if '?' in text or re.search(r'\b(?:and|or|not)\b', re.sub(r'"(?:\\.|[^"\\\n])*"', '', text)):
        raise ValueError(text)

    def group():  # from the token after an opening bracket to its closing one
        nonlocal at
        start, depth = at, 1
        while depth:
            if at == len(tokens):
                raise ValueError(text)
            depth += (tokens[at] in tuple('([{')) - (tokens[at] in tuple(')]}'))
            at += 1
        return tokens[start:at - 1]

    def operand():
        nonlocal at
        begin, whole = at, None
        while at < len(tokens) and tokens[at] not in ('&&', '||', ')'):
            t = tokens[at]
            at += 1
            if t in tuple('([{'):
                inner = group()
                if {'&&', '||'} & {*inner}:
                    if t != '(' or at - len(inner) - 2 != begin:
                        raise ValueError(text)
                    whole = inner
        if begin == at or whole is not None and at - len(whole) - 2 != begin:
            raise ValueError(text)
        return tree(' '.join(whole)) if whole is not None else None

    def chain(op, below):
        nonlocal at
        left = below()
        while at < len(tokens) and tokens[at] == op:
            at += 1
            left = (op, left, below())
        return left
    out = chain('||', lambda: chain('&&', operand))
    if at != len(tokens):
        raise ValueError(text)
    return out


def order(node, path=()):
    """The paths of a tree's operands in the order clang lists them: for each && or || first the operators inside it, then its own operands."""
    if node is None:
        return [path] if not path else []
    inner = [p for k in (1, 2) if node[k] for p in order(node[k], (*path, k))]
    return inner + [(*path, k) for k in (1, 2) if node[k] is None]


def possible(node, path, value):
    """The outcomes a tree can have when the operand at path is evaluated and has that value."""
    if not path:
        return {value}
    stop, inner = node[0] == '||', possible(node[path[0]], path[1:], value)  # stop: the left value that decides the operator
    return inner if path[0] == 2 else ({stop} if stop in inner else set()) | ({True, False} if (not stop) in inner else set())


def condition(source, line, column):
    """The text between the parentheses of the assert that begins at line and column (from 1) of source, a list of lines, or None."""
    text = '\n'.join(source[line - 1:line + 30])[column - 1:]
    if not (m := re.match(r'assert\s*\(', text)):
        return None
    depth, start = 0, m.end()
    for t in TOKEN.finditer(text, m.end() - 1):
        depth += (t[0] in tuple('([{')) - (t[0] in tuple(')]}'))
        if not depth:
            return text[start:t.start()]
    return None


def fails(source, line, column, j, n, true, false):
    """Whether what the j-th of the n regions clang counts at an assertion leaves untaken is only its failure. The regions are the k
    operands, then, by the C library's assert, one constant (k = 1) or k copies never evaluated and one constant."""
    try:
        operands = order(node := tree(condition(source, line, column) or '?'))
    except (ValueError, RecursionError):
        return False
    k = len(operands)
    if n not in (k, 2 if k == 1 else 2 * k + 1):
        return False
    return j > k or all(True not in possible(node, operands[j - 1], value) for value, count in ((True, true), (False, false)) if not count)


def listed(text):
    """{kind: (blob, lines)} of the newest coverage passage of a document, kind 'header' or 'lite': the numbers it gives
    lines never reached or outcomes never taken with, but for the clauses on assertions' failure paths, which say nothing of
    an operand in the same assertion."""
    rows, fenced = [], False
    for row in text.split('\n'):
        fenced ^= row.startswith('```')
        rows.append('' if fenced or row.startswith('```') else row)
    runs = [(m[1], -i) for i, row in enumerate(rows) if (m := RUN.match(row))]
    if not runs:
        return {}
    first = -max(runs)[1]
    last = next((i for i in range(first, len(rows)) if rows[i].startswith('#')), len(rows))
    blob, lines, pending, default = {}, {'header': set(), 'lite': set()}, set(), 'header'
    for row in rows[first:last]:
        if m := RUN.match(row):
            blob.setdefault(m[2], m[3])
            pending.add(m[2])
        elif re.search(r'\bnever\b|^Not listed', row) and 'lines' in row or re.search(r'\bnever\b.*\bline \d', row):
            if pending:
                default, pending = 'header' if 'header' in pending else 'lite', set()
            kind = {'H': 'header', 'L': 'lite'}[m[1][0]] if (m := re.match(r'(?:- )?(Header|Lite form)\b', row)) else default
            plain = re.sub(r'\((?![^()]*\blines? \d)[^()]*\)', '', re.sub(r'`[^`]*`', '', row))
            for clause in re.split(r';|\.(?=\s|$)', plain):
                if re.search(r'\bfailure (?:paths?|outcomes?) of the assertions?\b', clause):
                    continue
                own = 'lite' if 'Lite form' in clause else kind
                for m in NUMBERS.finditer(re.sub(r'(?<=\d) +(?=,)', '', clause)):
                    parts = re.findall(r'(\d+)(?:(?: to |-)(\d+))?', m[1])
                    lines[own] |= {x for a, b in parts for x in range(int(a), int(b or a) + 1)}
    section = rows[first:last]
    if any('line numbers above are those after it' in row for row in section):
        blob |= {m[1]: m[2] for row in section if (m := CODE.match(row))}
    return {kind: (b, lines[kind]) for kind, b in blob.items()}


def cited(root, header, files, source):
    """{file: the lines of its present text that header's document lists with a reason}: listed() carried over from the blob the
    numbers belong to, a line changed since left out. files: the header and its Lite form, source: their lines."""
    doc = root / header.split('/')[0] / 'Docs' / f'{Path(header).stem}.md'
    found, out = listed(doc.read_text(errors='replace')) if doc.is_file() else {}, {f: set() for f in files}
    for f in files:
        blob, lines = found.get('header' if f == header else 'lite', ('', set()))
        then = subprocess.run(['git', 'cat-file', 'blob', blob], cwd=root, capture_output=True, text=True, errors='replace') if lines else None
        if then and then.returncode == 0:
            for a, b, size in difflib.SequenceMatcher(None, then.stdout.split('\n'), source[f], autojunk=False).get_matching_blocks():
                out[f] |= {x - a + b for x in lines if a < x <= a + size}
    return out
