#!/usr/bin/env python3
"""Write and check the Overview of a header's document (02-structure.md, Overview; record: Docs/00-layout.md).

  new HEADER           print the plain text of an Overview with every part and row, to be filled in
  text DOC             print the Overview of DOC as plain text: each table is a block of short lines (below)
  write DOC [FILE]     put the plain text FILE (- for standard input; without it, what DOC holds) back into DOC, its tables, bounds,
                       result types, line counts, copy lists and result columns made from the header; needs libclang
  lines [DOC|DIR ...]  rewrite the line numbers of the copy lists alone, of every document (of the checkout DIR) without a document; no libclang
  confirm DOC [NAME ...]  record that the rows still fit the code they describe (all rows without a name)
  check DOC|HEADER ... the stage `overview` of 07-checks.py: the rules, the examples run, the copy lists compile, no stale row; for
                       every other document whose copy list takes pieces of a header named, that this list is still what grab finds
  rules DOC|HEADER ... the rules of `check` that need no compiler, as 03-consistency.py runs them
  lost DOC REF         numbers, code names, dates and links that DOC held at the commit REF and its reference part holds less often
  read cut DOC DIR [PLANTED.json] | read next DIR | read page DIR [LAST]   the one-pass test, one part of the page at a time
  read again DOC DIR OLD [PLANTED.json]   the test of the items that differ from the copy in the reader folder OLD, up to the last of them

Tables in the plain text, a blank line between rows:

  :::which                       :::functions                        :::lite
  Goal, starting with a verb     call(a, b)                          callLite(a, b)
  = call(a, b)                   secondCall(a, b)                    - What is different
  > Group with the example       - What comes back
  :::                            - Use it for ...                    ! call(a, b)
                                 @ U; O(1); m -> u                   - No Lite form. Use ...
                                 :::                                 :::

`@ time; memory; renamed symbols` stands where the function has no complexity line of its own: a letter takes the bound of the struct
(S, U, Q, T, M), anything else is written as in a complexity line, `-` is a dash. `: type` gives a result type the header cannot
(`auto`, overloads), `% Struct` the struct of an operator row. `:::copy` is written by the tool alone.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import functools
import hashlib
import html
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import _00_layout as layout  # noqa: E402

OPEN, CLOSE = '## Overview', '## Contracts'
PARTS = ('Shared Functions', 'How the Names Work', 'Which One to Use', 'How to Use It', 'Good to Know', 'Functions', 'Lite Forms', 'Copying by Hand')
SMALL = {'a', 'an', 'and', 'as', 'at', 'between', 'by', 'for', 'from', 'in', 'into', 'of', 'on', 'or', 'over', 'per', 'the', 'to', 'under', 'with'}
SPELLED = {'DSU', 'LCA', 'MST', 'CHT', 'GCD', 'LCM', 'DAG', 'BFS', 'DFS', 'XOR', 'AND', 'OR', 'LCP', 'RMQ', 'SCC', 'ID', 'IDS', 'PBDS'}
SHORT = {'ADD', 'DISK', 'FLIP', 'GRID', 'KIND', 'MAP', 'MAPS', 'MEX', 'MOST', 'PATH', 'RUNS', 'SIZE', 'SUM', 'SUMS', 'TREE', 'TWO'}  # words of up to four letters that are no abbreviation
LITE_LINK = 'Short versions for typing by hand are under [Lite Forms](#lite-forms).'
# the terms that several documents explain, word for word the same in each (a term's list stands in `check_terms`)
TERMS = {
    'Range `[l, r)`': 'the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. '
                      'If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.',
    'Range `[l, r)` of `x`': 'the whole numbers from `l` up to `r - 1`. The range `[1, 4)` holds 1, 2, and 3. If a problem includes both ends `l` and `r`, this is the range `[l, r + 1)` here.',
    'Prefix': 'the elements from the start of a list up to some position. The prefix of length 2 of the list 3, 1, 4 is 3, 1.',
    'Operation': 'a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.',
    'Operation with changes': 'a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two elements. It also says what a change does to an element. '
                              '`RangeAddRangeMin<int>` adds a number to each element of a range, and finds the minimum of a range.',
    'Neutral value': 'the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.',
    'Change': 'something that happens to every element of a range at once, such as adding 5 to each.',
    'Condition `pred`': 'a function that gets the result of a range, such as its sum, and returns `true` or `false`. '
                        'If it returns `false` for a range, it must also return `false` for every longer range that contains this one. '
                        'So a limit on the sum, such as `s <= 14`, works only if no element is negative.',
    'Version': 'one state of the data. The versions have the numbers 0, 1, 2, and so on, in the order in which they were made.',
    'Leader of a group': 'one element of the group that stands for all of them. Two elements are in the same group exactly when their groups have the same leader.',
    'Id': 'the number of a line. The first line added has the id 0, the next one has the id 1, and so on.',
    'Line `{m, b}`': 'the function `m * x + b`. The line `{2, 1}` has the value 7 at `x = 3`.',
    'Segment': 'a line that counts only at the positions of a range `[l, r)`.',
    'Parabola': 'the function `a * (x - p)^2 + c`. With `a = 1`, `p = 3`, and `c = 2`, it has the value 3 at `x = 4`.',
}
ALIASES = {'lng': 'a whole number with 64 bits', 'ulng': 'a whole number with 64 bits and no sign', 'uint': 'a whole number with 32 bits and no sign',
           'lll': 'a whole number with 128 bits'}
# the first words of every paragraph the tool writes, by which it finds them again
WHICH_NOTE = 'This table shows the most common tasks, and the code for each.'
INCLUDE_NOTE = 'To use this header, write'
STEP_NOTE = 'The note above each step says what the step does.'
KNOW_NOTE = 'The most important points come first.'
LITE_NOTE = 'These versions are shorter, so you can type them by hand.'
COPY_NOTE = 'The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.'
READ_NOTE = '**Reading the Table:**'
NAMES, SYMBOLS = '**Names in the Calls:**', '**Symbols in the Last Column:**'
TYPE_NOTE = '- **Type:** the paler text under a call is the type of its result.'
COST_NOTE = '- **Time and Memory:** both are for one call. Memory does not count the input.'
CTOR_NOTE = '- **Constructor:** its row shows the time to build the object and the memory the object keeps.'
LABEL_NOTE = {'amortized': '- **Amortized:** the average over all calls, so a single call can take longer.',
              'expected': '- **Expected:** the average over the random choices that the code makes.',
              'per call': '- **Per call:** the time for one call of a function of the struct, such as `op`. The memory below it is for the struct and one element.',
              'in calls of': '- **In calls of `M`:** the number of times that the code calls the functions of `M`. Multiply it by the time of one such call.',
              'beside': '- **Beside `M`:** the time of the functions of `M` comes on top of this time.'}
COST = 'Time<br><span class="more">Memory</span>'
CAP = 88  # characters of a cell line, and the lines of a function above which it needs a row in the Lite table
RESULT = re.compile(r'^(?!\s*//)(.*?;)\s*// ([=≈]) (.*)$')


class Problem(Exception):
    pass


# ---------------------------------------------------------------- bounds, set like mathematics

TOKEN = re.compile(r'\s*(\d+(?:\.\d+)?|[A-Za-z_][\w.:]*(?:\(\))?|[αΑ-ω]|<=|>=|.)')
FUNCTIONS = ('log', 'alpha', 'sqrt', 'max', 'min', 'abs')


def formula(text, rename=()):
    """HTML of the inside of an O(): `n * log(n + 1)` gives n log n in italics. It also reads its own output without the tags, so
    that writing a cell again changes nothing."""
    toks, at = [t for t in TOKEN.findall(text.replace('\u00a0', ' ')) if t.strip()], 0
    rename = dict(rename)

    def peek():
        return toks[at] if at < len(toks) else ''

    def take(want=None):
        nonlocal at
        t = peek()
        if want and t != want:
            raise Problem(f'cannot read the bound `{text}` at `{t}`')
        at += 1
        return t

    def total():
        out = product()
        while peek() in ('+', '-', '<=', '>=', '<', '>', '='):
            out += f' {html.escape(take())} ' + product()
        return out

    def product():
        out = power()
        while peek() and peek() not in ('+', '-', ')', ',', '|', '<=', '>=', '<', '>', '='):
            sep = ' / ' if peek() == '/' else ' '
            if peek() in ('*', '/'):
                take()
            out += sep + power()
        return out

    def power():
        base = atom()
        while peek() == '^':
            take()
            base += f'<sup>{exponent()}</sup>'
        return base

    def exponent():
        if peek() == '(':
            take(); e = total(); take(')')
            return e
        return atom()

    def argument():
        """(html, whether it needs parentheses) of a function's argument, a number added inside a logarithm left out."""
        start = at
        if peek() == '(':
            take(); inner = total(); last = at; take(')')
            body = toks[start + 1:last]
            while len(body) > 2 and body[-2] == '+' and body[-1].isdigit():
                body = body[:-2]
            text_ = formula(' '.join(body), rename) if len(body) < last - start - 1 else inner
            return text_, len(body) > 1 and not (len(body) > 3 and body[0] in FUNCTIONS and body[1] == '(' and closes(body, 1))
        return atom(), False

    def closes(body, k):
        depth = 0
        for i in range(k, len(body)):
            depth += (body[i] == '(') - (body[i] == ')')
            if not depth:
                return i == len(body) - 1
        return False

    def atom():
        t = take()
        if t == '(':
            inner = total(); take(')')
            return f'({inner})'
        if t in ('log', 'alpha', 'α', 'sqrt', '√'):
            up = ''
            if peek() == '^':  # log^2 n, as the tool writes log(n)^2
                take(); up = f'<sup>{exponent()}</sup>'
            wide = peek() == '('
            arg, compound = argument()
            if not up and peek() == '^' and wide and t == 'log':
                take(); up = f'<sup>{exponent()}</sup>'
            if t in ('alpha', 'α'):
                return f'α{up}({arg})'
            if t in ('sqrt', '√'):
                return f'√({arg})' if compound else f'√{arg}'
            return f'log{up}&nbsp;({arg})' if compound else f'log{up}&nbsp;{arg}'
        if t in ('max', 'min', 'abs') and peek() == '(':
            take(); args = [total()]
            while peek() == ',':
                take(); args.append(total())
            take(')')
            return f'{t}({", ".join(args)})'
        if t == '|':
            inner = total(); take('|')
            return f'|{inner}|'
        if t.isdigit() or re.fullmatch(r'\d+\.\d+', t):
            return t
        if not re.match(r'\w', t):
            raise Problem(f'cannot read the bound `{text}` at `{t}`')
        return f'<i>{rename.get(t, t)}</i>'

    out = total()
    if at != len(toks):
        raise Problem(f'cannot read the bound `{text}` at `{peek()}`')
    return out


def closing(text, i):
    depth = 0
    for j in range(i, len(text)):
        depth += (text[j] == '(') - (text[j] == ')')
        if not depth:
            return j
    raise Problem(f'unbalanced parentheses in `{text}`')


def big_o(text, rename=()):
    """text with every O(...) in it set by formula()."""
    out, i = '', 0
    while m := re.compile(r'(?<!\w)O\(').search(text, i):
        end = closing(text, m.end() - 1)
        inner = re.sub(r'^([A-Za-z]\w*) \+ 1$', r'\1', text[m.end():end])  # O(n + 1) differs from O(n) for an empty input alone
        out += text[i:m.start()] + 'O(' + formula(inner, rename) + ')'
        i = end + 1
    return out + text[i:]


def bound_lines(text, rename=()):
    """HTML lines of the bounds of one component, `O(n), O(n^2) for dense g`; a dash for none."""
    if text.strip() in ('', '-', 'NA'):
        return ['—']
    out = []
    for b in re.split(r', (?=O\(|NA\b)', text.strip()):
        end = closing(b, 1) + 1 if b.startswith('O(') else 2
        label = b[end:].strip()
        for a, c in rename:
            label = re.sub(rf'\b{re.escape(a)}\b', c, label)
        out.append(big_o(b[:end], rename) + (('&nbsp;' if ' ' not in label else ' ') + html.escape(label, quote=False) if label else ''))
    return out


# ---------------------------------------------------------------- text cells

def cell(text):
    """HTML of one line of a cell: code spans, links, italic symbols and O()."""
    parts = re.split(r'(`[^`]+`)', text)
    for i, p in enumerate(parts):
        if i % 2:
            parts[i] = '<code>' + html.escape(p[1:-1], quote=False).replace('](', ']&#40;') + '</code>'  # a lambda is no link
        else:
            p = re.sub(r'\*(\w+)\*', r'<i>\1</i>', big_o(html.escape(p, quote=False)) if 'O(' in p else html.escape(p, quote=False))
            parts[i] = p
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', ''.join(parts))


def plain(text):
    """The inverse of cell()."""
    text = re.sub(r'<a href="([^"]*)">(.*?)</a>', r'[\2](\1)', text)
    out, i = '', 0
    while m := re.compile(r'(?<!\w)O\(').search(text, i):
        end = closing(text, m.end() - 1)
        inner = re.sub(r'<sup>(\w+)</sup>', r'^\1', re.sub(r'<sup>(.*?)</sup>', r'^(\1)', text[m.end():end]) if '<sup>' in text[m.end():end] and
                       not re.fullmatch(r'(?:[^<]|<i>|</i>|<sup>\w+</sup>)*', text[m.end():end]) else text[m.end():end])
        out += text[i:m.start()] + 'O(' + re.sub(r'</?i>', '', inner) + ')'
        i = end + 1
    text = out + text[i:]
    return html.unescape(re.sub(r'<i>(\w+)</i>', r'*\1*', re.sub(r'</?code>', '`', text))).replace('\u00a0', ' ')


class Row:
    """One row of a table: the calls, the lines of its text, what the writer set by hand, and the stamp of the code it describes."""

    def __init__(self, calls=(), lines=(), bound='', type='', of='', group='', none=False, seen='', size=''):
        self.calls, self.lines, self.bound, self.type, self.of = list(calls), list(lines), bound, type, of
        self.group, self.none, self.seen, self.size = group, none, seen, size

    def key(self):
        return tuple(self.calls)

    def same(self, other):
        return other is not None and (self.lines, self.bound, self.type) == (other.lines, other.bound, other.type)


def rows_of(text, kind):
    """The rows of a `:::kind` block's lines."""
    out = []
    for part in re.split(r'\n\s*\n', text.strip()):
        r = Row()
        for l in part.split('\n') if part.strip() else ():
            mark, rest = l[:1], l[2:].strip()
            if kind == 'which':
                r.calls.append(rest) if l.startswith('= ') else setattr(r, 'group', rest) if l.startswith('> ') else r.lines.append(l.strip())
            elif l.startswith('- '):
                r.lines.append(rest)
            elif l.startswith('@ '):
                r.bound = rest
            elif l.startswith(': '):
                r.type = rest
            elif l.startswith('% '):
                r.of = rest
            else:
                r.none |= mark == '!'
                r.calls.append(l[1:].strip() if mark == '!' else l.strip())
        if r.calls or r.lines:
            if not r.calls:
                raise Problem(f'a row of `:::{kind}` has no call: {r.lines[0]}')
            if kind == 'which' and not r.lines:
                raise Problem(f'a row of `:::which` has no goal: {r.calls[0]}')
            out.append(r)
    return out


def text_of(rows, kind):
    out = []
    for r in rows:
        if kind == 'which':
            out.append('\n'.join([*r.lines, *('= ' + c for c in r.calls), *(['> ' + r.group] if r.group else [])]))
        else:
            out.append('\n'.join([*(('! ' if r.none and not i else '') + c for i, c in enumerate(r.calls)), *('- ' + l for l in r.lines),
                                  *([': ' + r.type] if r.type else []), *(['% ' + r.of] if r.of else []), *(['@ ' + r.bound] if r.bound else [])]))
    return f':::{kind}\n' + '\n\n'.join(out) + '\n:::'


def attributes(r):
    out = ' class="none"' if r.none else ''
    for name, value in (('seen', r.seen), ('bound', r.bound), ('type', r.type), ('of', r.of)):
        out += f' data-{name}="{html.escape(value)}"' if value else ''
    return out


def table(heads, groups, mid=()):
    """An Overview table: heads, [(group name or None, [(row attributes, cells)])] and the centred columns."""
    band = any(name for name, _ in groups)
    out = ['<table class="overview">', '<tr>' + ('<th></th>' if band else '') + ''.join(f'<th>{h}</th>' for h in heads) + '</tr>']
    for name, rows in groups:
        for i, (attrs, cells) in enumerate(rows):
            cls = {h: ' class=mid' if h == 'Example' else ' class=time' for h in mid}
            out.append(f'<tr{attrs}>' + (f'<th rowspan="{len(rows)}">{name}</th>' if band and not i else '')
                       + ''.join(f'<td{cls.get(h, "")}>{c}</td>' for h, c in zip(heads, cells)) + '</tr>')
    return '\n'.join([*out, '</table>'])


def rows_in(section, kind):
    """The rows of every table of a section, as the tool wrote them."""
    out = []
    for attrs, body in re.findall(r'<tr([^>]*)>(.*?)</tr>', section, re.S):
        cells = re.findall(r'<td[^>]*>(.*?)</td>', body, re.S)
        if not cells:
            continue
        data = {k: html.unescape(v) for k, v in re.findall(r'data-(\w+)="([^"]*)"', attrs)}
        r = Row(bound=data.get('bound', ''), type=data.get('type', ''), of=data.get('of', ''), seen=data.get('seen', ''), none='class="none"' in attrs)
        at = 1 if kind == 'which' else 0
        r.calls = [html.unescape(c) for c in re.findall(r'<code>(.*?)</code>', cells[at])]
        text = cells[1 - at]
        r.lines = [plain(re.sub(r'</?span[^>]*>', '', l)) for l in text.split('<br>')] if text else []
        if kind == 'which' and len(cells) > 2:
            r.group = plain(cells[2]).split('](')[0].strip('[')
        if kind == 'lite':
            r.size = cells[2] if len(cells) > 2 else ''
        out.append(r)
    return out


def title(label):
    """A label in Title Case: `PATH SUMS` gives Path Sums."""
    words = label.split(' ')
    for w in re.findall(r'\b[A-Z]{1,4}\b', label):
        if w not in SPELLED | SHORT and w.lower() not in SMALL:
            raise Problem(f'the label word `{w}` is short: add it to SPELLED of 09-overview.py if it is an abbreviation, else to SHORT')
    fix = lambda w, edge: w if w in SPELLED and not (w.lower() in SMALL and not edge) or re.search(r'\d', w) else (
        w.lower() if w.lower() in SMALL and not edge else '-'.join(p.capitalize() for p in w.split('-')))
    return ' '.join(fix(w, i in (0, len(words) - 1)) for i, w in enumerate(words))


def slug(heading):
    return re.sub(r'[^\w\- ]', '', heading.strip().lower()).replace(' ', '-')


# ---------------------------------------------------------------- the header behind a document

@functools.lru_cache(maxsize=None)
def parsed(path, stamp):
    return layout.parse(path)


def read_header(path):
    st = path.stat()
    return parsed(path, (st.st_mtime_ns, st.st_size))


def balanced(text, i):
    """Index past the bracket group opening at i: (), [], {} or <>."""
    pair = {'(': ')', '[': ']', '{': '}', '<': '>'}[text[i]]
    depth = 0
    for j in range(i, len(text)):
        depth += (text[j] == text[i]) - (text[j] == pair)
        if not depth:
            return j + 1
    raise Problem(f'unbalanced brackets in `{text}`')


def arguments(text):
    """The number of arguments or parameters between the brackets of text."""
    inner, depth, count = text[1:-1].strip(), 0, 1
    for i, c in enumerate(inner):
        depth += (c in '([{') - (c in ')]}')
        if c == '<' and re.search(r'\w$', inner[:i]) or c == '>' and inner[i - 1:i] not in ('-', '='):
            depth += 1 if c == '<' else -1
        count += c == ',' and depth <= 0
    return count if inner else 0


def result_type(node):
    """The declared result type of a function node, without specifiers; '' where the header shows none (`auto`)."""
    text = ' '.join(node.head.split())
    while m := re.match(r'template\s*<', text):
        text = text[balanced(text, m.end() - 1):].strip()
    if m := re.match(r'requires\s*\(', text):
        text = text[balanced(text, m.end() - 1):].strip()
    text = re.sub(r'\[\[.*?\]\]\s*', '', text)
    name = r'operator\s*(?:\(\s*\)|\[\s*\]|[^\s\w(]+)' if node.name == 'operator' else re.escape(node.name or '')
    m = re.search(rf'(?:^|[\s*&>])({name})\s*\(', text)
    if not m:
        return ''
    before = re.sub(r'\b(?:inline|static|constexpr|friend|explicit|virtual|typename|consteval)\b\s*', '', text[:m.start(1)]).strip()
    if before == 'auto' and (t := re.search(r'\)\s*(?:const\s*)?(?:noexcept\s*)?->\s*([^{]+)$', text[balanced(text, m.end() - 1) - 1:])):
        before = t[1].strip()
    before = re.sub(r'^vector<(.*)>::(const_)?reference$', lambda m: f'{"const " if m[2] else ""}{m[1]} &', before)
    return '' if before.startswith(('auto', 'decltype')) else re.sub(r'\s*&$', ' &', before)


def field_type(node, name):
    """The type of the field name in the data declaration node, or None when it declares no such field."""
    text, depth, cut, names = ' '.join(re.sub(r'\[\[.*?\]\]', '', node.head).split()), 0, None, []
    text = re.sub(r'^(?:(?:static|constexpr|inline|mutable|const)\s+)+', '', text)
    part = ''
    for i, c in enumerate(text + ','):
        depth += (c in '([{<') - (c in ')]}>')
        if c == ',' and not depth:
            head = re.split(r'\s*(?:=|\{|\[)', part.strip())[0]
            if cut is None:
                m = re.match(r'(.*[\s*&>])(\w+)$', head)
                if not m:
                    return None
                cut = m[1].strip(); names.append(m[2])
            else:
                names.append(head.strip('*& '))
            part = ''
        else:
            part += c
    return cut if name in names else None


class Source:
    """The header a document describes, its Lite file and what they include."""

    def __init__(self, header):
        self.path = Path(header)
        self.root = self.path.resolve().parents[1]
        self.rel = f'{self.path.parent.name}/{self.path.name}'
        self.head = read_header(self.path)
        self.lite_path = self.path.with_name(self.path.stem + '_lite.hpp')
        self.lite = read_header(self.lite_path) if self.lite_path.is_file() else None
        self.lite_rel = f'{self.path.parent.name}/{self.lite_path.name}'

    @functools.cached_property
    def included(self):
        """Parsed headers of the include closure, nearest first."""
        out, seen, work = [], {self.path.resolve()}, [self.path]
        while work:
            p = work.pop(0)
            for inc, _ in layout._deps.includes(p.read_text(encoding='utf-8')):
                q = (p.parent / inc).resolve()
                if q not in seen and q.is_file():
                    seen.add(q)
                    work.append(q)
                    if q.name not in ('01-template.hpp', '02-debug.hpp'):
                        out.append(read_header(q))
        return out

    def named(self, name, kinds=('type', 'alias', 'function'), lite=False):
        """(header, node) of the declarations called name outside detail namespaces or made public by a using-declaration: the header's own, else of what it includes."""
        for h in [self.lite] if lite and self.lite else [self.head, *self.included]:
            found = [(h, m) for scope, m in layout.flat(h.root) if m.name == name and m.kind in kinds and not any((s or '').endswith('_detail') for s in scope)]
            if not found and any(layout.exported(m) == name for m in h.root.members):
                found = [(h, m) for _, m in layout.flat(h.root) if m.name == name and m.kind in kinds]
            if found:
                return found
        return []

    def underlying(self, name, lite=False):
        """The type node a type or alias name means: (header, node) or None. `Owner::Alias` is an alias inside a struct, which
        may name a type of a detail namespace."""
        if '::' in name:
            owner, alias = name.split('::')
            for h, a in self.members(owner, alias, lite):
                target = a.kind == 'alias' and re.search(r'=\s*(?:typename\s+)?(?:\w+::)*(\w+)', a.head)
                if target:
                    return next(((h, t) for _, t in layout.flat(h.root) if t.kind == 'type' and t.name == target[1]), None)
            return None
        for _ in range(8):
            found = self.named(name, ('type', 'alias'), lite)
            full = [x for x in found if x[1].kind == 'type' and x[1].members] or [x for x in found if x[1].kind == 'type']
            if full:
                return full[0]
            target = found and re.search(r'=\s*(?:typename\s+)?(?:[\w]+::)*(\w+)', found[0][1].head)
            if not target:
                return None
            name = target[1]
        return None

    def members(self, name, member, lite=False, base=False):
        """(header, node) of the public members called member of a type, its base types included; friends too. Only a base may
        stand in a detail namespace."""
        found = self.underlying(name, lite)
        if not found and base:
            found = next(((h, m) for h in ([self.lite] if lite and self.lite else [self.head, *self.included]) for _, m in layout.flat(h.root) if m.kind == 'type' and m.name == name), None)
        if not found:
            return []
        h, t = found
        out = [(h, m) for m in t.public() if m.name == member or m.kind == 'data' and field_type(m, member) is not None]
        if not out and (bases := re.search(r'\b(?:struct|class)\s+\w+[^:]*:(?!:)(.*)$', ' '.join(t.head.split()))):
            for b in re.findall(r'(?:^|,)\s*(?:public\s+)?(?:\w+::)*(\w+)', re.sub(r'<.*?>', '', bases[1])):
                out = out or self.members(b, member, lite, True)
        return out

    def group_order(self):
        """[(group title, struct name of a labelled struct or None)] in the order of the file. A label counts from the first declaration
        below it that is no labelled struct, whose groups stand on their own."""
        out = []
        labelled = self.labelled()
        for label, members in self.head.groups(self.head.root):
            for m in members:
                if m.kind == 'type' and m.name in labelled:
                    out += [(title(l), m.name) for _, l in self.head.labels_in(m)]
                elif label:
                    out.append((title(label), None))
                elif not self.file_labels() and m.kind in ('type', 'alias') and m.name:
                    out.append((m.name, None))
        if not self.file_labels():
            out.append(('Functions', None))
        return list(dict.fromkeys(out))

    def file_labels(self):
        return bool(self.head.labels_in(self.head.root))

    def labelled(self):
        return [t.name for t in self.head.root.members if t.kind == 'type' and self.head.labels_in(t)]


class Entity:
    """What a call in a table names: kind 'type', 'ctor', 'member', 'native' (of an aliased standard type), 'field' or 'function', the declarations it may mean, its owner."""

    def __init__(self, kind, nodes, owner=None, name='', args=None):
        self.kind, self.nodes, self.owner, self.name, self.args = kind, nodes, owner, name, args

    @property
    def struct(self):
        """The struct at file scope the call belongs to (`LiChaoTree` for the owner `LiChaoTree::Line`), or the name itself."""
        return (self.owner or self.name).split('::')[0]


MEMBER = re.compile(r'`(\w+)\([^`]*\)`: ')  # a line of a struct's row that describes one of its functions
CALL = re.compile(r'([A-Za-z_]\w*)')


def variables(calls, src, lite=False):
    """Variable -> type name, from the calls that build a struct (`DSU d(n)`)."""
    out = {}
    for c in calls:
        m = CALL.match(c)
        if m and src.named(m[1], ('type', 'alias'), lite):
            rest = c[m.end():]
            rest = rest[balanced(rest, 0):] if rest.startswith('<') else rest
            inner = re.match(r'::(\w+)(?=\s)', rest)
            if inner:
                rest = rest[inner.end():]
            if v := re.match(r'\s+(\w+)', rest):
                out[v[1]] = m[1] + (inner[0] if inner else '')
    return out


def lines_note(kinds, rest):
    """The sentences above the Lite table: what Lines counts for calls of these kinds, and the names that have no row because they are short."""
    built = {k for k in kinds if k in ('ctor', 'type')}
    if built and built == kinds:
        out = '**Lines** counts the whole struct and all other code that it needs, without blank lines.'
    else:
        out = ('**Lines** counts all the code that one call needs, without blank lines. '
               + ('The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out.' if built else 'Unused parts of a struct are left out.'))
    names = [f'`{n}`' for n in rest]
    if len(names) == 1:
        return f'{out} {names[0]} is short enough to copy as it is.'
    if len(names) > 5:
        return f'{out} All other structs and functions of this header are short enough to copy as they are.'
    return f'{out} {listed(names)} are short enough to copy as they are.' if names else out


def entity(call, src, names, of='', lite=False):
    """The Entity of a call; names maps variables to types. Raises Problem for a name the header does not declare."""
    m = CALL.match(call)
    if lite and not src.lite:
        raise Problem(f'a `:::lite` table, but no {src.lite_rel}')
    if of:
        nodes = [x for x in src.members(of, 'operator', lite)]
        if not nodes:
            raise Problem(f'`{of}` has no public operator')
        return Entity('operator', nodes, of, 'operator')
    if not m:
        raise Problem(f'cannot read the call `{call}`')
    head, rest = m[1], call[m.end():]
    if head in names:
        if rest.startswith('[') and not src.underlying(names[head], lite):
            return Entity('native', src.named(names[head], ('alias',), lite), names[head], 'operator')
        if rest.startswith(('[', '(')):
            want = r'operator\s*\[' if rest[0] == '[' else r'operator\s*\(\s*\)'
            nodes = [x for x in src.members(names[head], 'operator', lite) if re.search(want, x[1].head)]
            return found(Entity('member', nodes, names[head], 'operator', arguments(rest[:balanced(rest, 0)])), call)
        n = re.match(r'(?:\.|->)(?:template\s+)?(\w+)(?:<[^()]*>)?', rest)
        if not n:
            raise Problem(f'cannot read the call `{call}`')
        if not src.underlying(names[head], lite):  # an alias of a type the library does not define, such as a PBDS tree
            return Entity('native', src.named(names[head], ('alias',), lite), names[head], n[1])
        nodes, tail = src.members(names[head], n[1], lite), rest[n.end():]
        args = arguments(tail[:balanced(tail, 0)]) if tail.startswith('(') else None
        kind = 'field' if nodes and nodes[0][1].kind == 'data' else 'member'
        return found(Entity(kind, nodes, names[head], n[1], args), call)
    if rest.startswith('<'):
        rest = rest[balanced(rest, 0):]
    if rest.startswith('::'):
        n = re.match(r'::(\w+)(?:<[^()]*>)?', rest)
        tail = rest[n.end():]
        if inner := src.underlying(f'{head}::{n[1]}', lite):
            return Entity('type', [inner], head, n[1])
        return found(Entity('member', src.members(head, n[1], lite), head, n[1], arguments(tail[:balanced(tail, 0)]) if tail.startswith('(') else None), call)
    if types := src.named(head, ('type', 'alias'), lite):
        if not rest.strip():
            return Entity('type', types, head, head)
        under = src.underlying(head, lite)
        inits = [(under[0], x) for x in under[1].public() if x.kind == 'function' and x.name == under[1].name] if under else []
        b = re.search(r'[({]', rest)
        return Entity('ctor', inits or types, head, head, arguments(rest[b.start():balanced(rest, b.start())]) if b else 0)
    nodes = src.named(head, ('function',), lite)
    if not nodes:  # a friend function, found by its argument's type
        nodes = [(h, x) for h in ([src.lite] if lite else [src.head]) for t in layout.types(h.root) for x in t.public() if x.kind == 'friend' and x.name == head]
    b = re.match(r'\s*\(', rest)
    return found(Entity('function', nodes, None, head, arguments(rest[b.end() - 1:balanced(rest, b.end() - 1)]) if b else None), call)


def found(e, call):
    if not e.nodes:
        raise Problem(f'`{call}`: the header declares no public `{(e.owner + "::") if e.owner else ""}{e.name}`')
    fits = []
    for h, n in e.nodes:
        if n.kind in ('function', 'friend') and e.args is not None:
            text = ' '.join(n.head.split())
            m = re.search(r'operator\s*(?:\(\s*\)|\[\s*\]|[^\s\w(]+)\s*\(' if n.name == 'operator' else rf'\b{re.escape(n.name)}\s*\(', text)
            params = text[m.end() - 1:balanced(text, m.end() - 1)]
            most = arguments(params)
            least = most - len(re.findall(r'(?<![<>=!])=(?!=)', params))
            if least <= e.args <= most or '...' in params:
                fits.append((h, n))
        else:
            fits.append((h, n))
    if not fits:
        raise Problem(f'`{call}` has {e.args} argument(s), which no `{e.name}` of the header takes')
    e.nodes = fits
    return e


def components(line):
    """{letter: bounds} of a complexity line."""
    return {p[0]: p[3:] for p in re.split(r'; (?=[TSUQM]: )', line) if re.match(r'[TSUQM]: ', p)}


def resolve_as(text, letter, src, h):
    m = re.fullmatch(r'as (\w+)', text.strip())
    if not m:
        return text
    for x in [h, *src.included, src.head]:
        nodes = [n for _, n in layout.flat(x.root)] + [n for t in layout.types(x.root) for n in t.members]
        for n in nodes:
            if n.name == m[1] and letter in (c := components(x.bound(n))):
                return resolve_as(c[letter], letter, src, x)
    raise Problem(f'`as {m[1]}` names no complexity line')


def cost(row, e, src, lite=False):
    """(time lines, memory lines) of a row, as HTML."""
    h, node = e.nodes[0]
    own = components(h.bound(node))
    owner = src.underlying(e.owner, lite) if e.owner else None
    struct = components(owner[0].bound(owner[1])) if owner else {}
    if e.owner and not struct and (alias := [x for x in src.named(e.owner, ('alias',), lite)]):
        struct = components(alias[0][0].bound(alias[0][1]))
        owner = alias[0]
    spec = [s.strip() for s in row.bound.split(';')] if row.bound else []
    rename = [tuple(x.strip() for x in p.split('->')) for p in spec[2].split(',')] if len(spec) > 2 and spec[2] else []
    if any(len(x) != 2 for x in rename):
        raise Problem(f'`{row.calls[0]}`: a renamed symbol is written `m -> u`, not `{spec[2]}`')

    def pick(value, letter):
        if re.fullmatch(r'[SUQTM]', value):
            if value not in struct:
                raise Problem(f'`{row.calls[0]}`: `{e.owner}` has no bound {value}')
            whole = resolve_as(struct[value], value, src, owner[0])
            named = lambda b, names: (c := re.search(r' for (.*)$', b)) and any(re.search(rf'\b{re.escape(n)}\b', c[1]) for n in names)
            each = re.split(r', (?=O\(|NA\b)', whole)  # a case that names methods counts for those alone
            methods = [m.name for m in owner[1].members if m.kind in ('function', 'friend') and m.name] if owner[1].kind == 'type' else []
            return ', '.join([re.sub(r' for .*$', '', b) for b in each if named(b, [e.name])] or [b for b in each if not named(b, methods)] or each)
        return value

    if e.kind == 'type':
        base = own or struct
        time, memory = '-', resolve_as(base.get('M', '-'), 'M', src, h)
        if letter := next((x for x in 'ST' if x in base and not spec), None):  # a type named without a constructor call that is no result struct
            time = resolve_as(base[letter], letter, src, h)
    elif e.kind == 'ctor':
        time = own.get('T') or struct.get('S') or struct.get('T') or '-'
        time = resolve_as(time, 'T' if 'T' in own else 'S', src, h)
        memory = resolve_as(struct.get('M', '-'), 'M', src, h)
    elif e.kind == 'field':
        time, memory = 'O(1)', 'O(1)'
    else:
        time, memory = (resolve_as(own[x], x, src, h) if x in own and e.kind != 'native' else None for x in 'TM')
    if spec and spec[0]:
        time = pick(spec[0], 'T')
    if len(spec) > 1 and spec[1]:
        memory = pick(spec[1], 'M')
    if time is None or memory is None:
        raise Problem(f'`{row.calls[0]}` has no complexity line of its own: add `@ time; memory` (a letter of the struct or a bound)')
    return bound_lines(time, rename), bound_lines(memory, rename)


def type_of(row, entities, src):
    """The quiet line under the calls of a row: '' for a constructor, a struct and an operator row."""
    if row.type:
        return row.type
    kinds = {e.kind for e in entities}
    if 'native' in kinds:
        raise Problem(f'`{row.calls[0]}`: the library does not declare it; add `: type`')
    if kinds <= {'type', 'ctor', 'operator'}:
        return ''
    out = set()
    for e, call in zip(entities, row.calls):
        for h, n in e.nodes:
            kind = field_type(n, e.name) if n.kind == 'data' else result_type(n)
            for _ in range(call.count('[') if n.kind == 'data' else 0):  # an element of the field
                kind = re.sub(r'^(?:std::)?(?:vector|deque|array)<(.*?)(?:, \w+)?>$', r'\1', kind)
            out.add(kind)
    if len(out) != 1 or not next(iter(out)):
        raise Problem(f'`{row.calls[0]}`: the header shows {"no result type" if out <= {""} else "several result types: " + ", ".join(sorted(map(str, out)))}; add `: type`')
    return out.pop()


def covered(rows, src, lite=False):
    """The declarations that rows of their own describe, by id."""
    rows = [r for r in rows if not r.none]
    names = variables([c for r in rows for c in r.calls], src, lite)
    return {id(n) for r in rows for c in r.calls for e in [entity(c, src, names, r.of, lite)] if e.kind != 'type' for _, n in e.nodes}


def seen(entities, src, lite, own):
    """A stamp of the code and comments of what a row describes: for a type its head and the public members without a row in `own`."""
    parts = []
    bare = lambda text: re.sub(r'\s+', '', text)
    for e in entities:
        for h, n in e.nodes:
            comments = h.comments(n)
            if e.owner and (o := src.underlying(e.owner, lite)):
                comments = [*comments, *o[0].comments(o[1])]
            code = bare(h.text(n, True)) if n.kind != 'type' else bare(n.head) + ''.join(
                bare(h.text(m, True)) for m in n.public() if id(m) not in own and m.name != 'debugView' and not re.search(r'operator\s*<<', m.head))
            parts.append('\n'.join(comments) + '\n' + code)
    return hashlib.sha256('\0'.join(sorted(set(parts))).encode()).hexdigest()[:8]


# ---------------------------------------------------------------- a document

class Doc:
    def __init__(self, path):
        path = Path(path)
        if path.suffix == '.hpp':
            path = path.parent / 'Docs' / (re.sub(r'_lite$', '', path.stem) + '.md')
        self.path = path
        self.rel = f'{path.resolve().parents[1].name}/Docs/{path.name}'
        self.src = Source(path.parent.parent / (path.stem + '.hpp'))
        self.text = path.read_text(encoding='utf-8')
        m = re.search(rf'^{OPEN}\n(.*?)(?=^{CLOSE}$)', self.text, re.S | re.M)
        self.over = m[1].strip('\n') if m else ''

    def has(self):
        return bool(self.over)

    def held(self):
        """{kind: rows} of the function and Lite tables as they stand, stamps and line counts included."""
        parts = dict(sections(self.over))
        return {kind: rows_in(parts[name], kind) for kind, name in (('functions', 'Functions'), ('lite', 'Lite Forms')) if name in parts}


def sections(over):
    """[(heading or '', text)] of an Overview at its `###` headings outside code fences; the first is the summary with the terms."""
    out, fence = [['', []]], False
    for l in over.split('\n'):
        fence ^= l.startswith('```')
        if not fence and l.startswith('### '):
            out.append([l[4:].strip(), []])
        else:
            out[-1][1].append(l)
    return [(h, '\n'.join(t).strip('\n')) for h, t in out]


def strip_fixed(section):
    """A section without the sentences and tables the tool writes."""
    out = re.sub(r'<table class="overview">.*?</table>', '\0', section, flags=re.S)
    out = re.sub(rf'(?m)^{re.escape(READ_NOTE)}\n+(?:- .*(?:\n|\Z))+', '', out)
    for start in (WHICH_NOTE, INCLUDE_NOTE, STEP_NOTE, KNOW_NOTE, LITE_NOTE, '**Lines** counts'):
        out = re.sub(rf'(?m)^{re.escape(start)}.*\n?', '', out)
    out = re.sub(r'(?m)^\*\*[^*\n]+:\*\*\n+(?=\0)', '', out)  # the names above a table
    return re.sub(r'\n{3,}', '\n\n', out).strip('\n')


def alias_note(prose, shown):
    """What the names of the library's integer types mean that stand in the prose or in the text shown of the tables."""
    used = [a for a in ALIASES if re.search(rf'\b{a}\b', '\n'.join(b for _, b in prose) + shown)]
    return ['The library writes ' + listed([f'`{a}` for {ALIASES[a]}' for a in used]) + '.'] if used else []


def which_note(prose, shown, linked):
    """The introduction of Which One to Use: what the columns hold, and the integer types, since it is the first part with code."""
    return ' '.join([WHICH_NOTE] + ['The last column links an example.'] * linked + ['The part [Functions](#functions) lists everything in this header.'] + alias_note(prose, shown))


def step_note(prose, shown, rel):
    """The introduction of How to Use It: how to read a result, the integer types where no Which One to Use stands above, and what
    the first block is for."""
    body = '\n'.join(b for _, b in prose)
    code = re.findall(r'(?ms)^```cpp\n(.*?)^```$', dict(prose).get('How to Use It', ''))
    out = [STEP_NOTE, 'The comment after a line shows its result: `// = 12` means that the line gives 12' + (', and `≈` marks a rounded result.' if re.search(r'// ≈ ', body) else '.')]
    if 'Which One to Use' not in dict(prose):
        out += alias_note(prose, shown)
    out.insert(0, f'{INCLUDE_NOTE} `#include "{rel}"` at the top of your program. The path starts at the folder of the library.')
    groups = re.split(r'(?m)^#### ', dict(prose).get('How to Use It', ''))
    if len(groups) > 2 and code:
        made = {m[1] for l in code[0].split('\n') for m in [DECLARED.match(l) or re.match(r'(?:[\w:<>, ]+ )(\w+)\((?:const |int |lng |M )', l)] if m}
        if any(re.search(rf'\b{n}\b', re.sub(r'//.*', '', g)) for n in made for g in groups[2:]):
            out.append('The first block makes what the other blocks use.')
    return ' '.join(out)


def listed(items):
    """`a`, `a and b`, `a, b, and c`."""
    return ' and '.join(items) if len(items) < 3 else ', '.join(items[:-1]) + ', and ' + items[-1]


def to_text(doc):
    """The Overview as plain text."""
    out = [OPEN]
    for name, body in sections(doc.over):
        kind = {'Which One to Use': 'which', 'Functions': 'functions', 'Lite Forms': 'lite'}.get(name)
        if name == 'Copying by Hand':
            body = ':::copy\n:::'
        elif kind:
            rows = rows_in(body, kind)
            rest = strip_fixed(body)
            block = text_of(rows, kind)
            before = rest.split('\0')[0].strip('\n')
            body = (before + '\n\n' if before else '') + block
        out += [f'### {name}', body] if name else [body]
    return '\n\n'.join(p for p in out if p) + '\n'


def from_text(text):
    """({section: prose with \\0 for its table}, {kind: rows}) of the plain text."""
    text = re.sub(rf'^{OPEN}\n', '', text.strip('\n') + '\n')
    tables = {}

    def pull(m):
        if m[1] in tables:
            raise Problem(f'two `:::{m[1]}` blocks')
        tables[m[1]] = rows_of(m[2], m[1])
        return '\0'
    text = re.sub(r'^:::(which|functions|lite|copy)\n(.*?)^:::$', pull, text, flags=re.S | re.M)
    if ':::' in text:
        raise Problem('a `:::` block is not closed or has an unknown name')
    return [(name, strip_fixed(body)) for name, body in sections(text.strip('\n'))], tables


def groups_of(rows, src):
    """[(labelled struct or None, [(group, rows)])] in the order of the file: the rows of the function table under their groups, and a part
    of its own for each labelled struct."""
    names = variables([c for r in rows for c in r.calls], src)
    entities = {id(r): [entity(c, src, names, r.of) for c in r.calls] for r in rows}
    order, labelled, head = src.group_order(), src.labelled(), src.head
    # a struct without a time for its construction only holds a result, so it forms no group of its own
    results = {t.name for t in head.root.members if t.kind == 'type' and not {'S', 'T'} & set(components(head.bound(t)))}
    built = {e.owner for es in entities.values() for e in es if e.owner} - results
    own = {m.name: m for m in head.root.members if m.name}

    def meant(name):
        """The labelled struct that an alias of it names (`RollbackLazySegmentTree` is a `LazySegmentTree`), else the declaration itself."""
        under = src.underlying(name) if own[name].kind == 'alias' else None
        return under[1] if under and under[0] is head and under[1].name in labelled else own[name]

    def using(name):
        """The group of the first declaration below a type that uses it."""
        at = own[name].first
        for scope, m in layout.flat(head.root):
            if m.first > at and m.name and m.name != name and not any((s or '').endswith('_detail') for s in scope) and \
                    m.kind in ('type', 'function') and re.search(rf'\b{name}\b', head.text(m)):
                return place(m.name, m)
        raise Problem(f'`{name}`: no declaration below it uses it, so it has no group')

    def place(name, node):
        if node.kind == 'type' and name in labelled:
            return (title(head.labels_in(node)[0][1]), name)
        if src.file_labels():
            label = next((l for l, ms in head.groups(head.root) if node in ms or any(layout.exported(m) == name for m in ms)), None)
            return (title(label), None) if label else using(name)
        if node.kind == 'type':
            return (name, None) if name in built or (src.underlying(name) and any(e.kind == 'type' and e.name == name for es in entities.values() for e in es)
                                                     and 'S' in components(head.bound(node))) else using(name)
        if node.kind == 'alias':
            target = re.search(r'=\s*(?:\w+::)*(\w+)', node.head)
            if target and target[1] in own and own[target[1]].kind == 'type':
                return place(target[1], own[target[1]])
            k = head.root.members.index(node)
            while k and head.root.members[k - 1].kind == 'alias' and head.root.members[k - 1].last + 1 >= node.top:
                k -= 1; node = head.root.members[k]
            return (node.name, None)
        return ('Functions', None)

    def group(r):
        e = entities[id(r)][0]
        if e.owner:
            node = own.get(e.struct)
            if node is None:
                raise Problem(f'`{r.calls[0]}`: `{e.owner}` is not declared in this header')
            node = meant(e.struct)
            if node.name in labelled:
                for label, ms in head.groups(node):
                    if label and any(n in ms for _, n in e.nodes):
                        return (title(label), node.name)
            return place(node.name, node)
        h, n = e.nodes[0]
        if n.kind == 'friend':
            t = next(t for t in layout.types(head.root) if n in t.members)
            if t.name in labelled:
                return (title(next(l for l, ms in head.groups(t) if n in ms)), t.name)
            return place(t.name, t)
        return place(e.name, n)

    def position(r):
        """Where the header declares what a row describes: a struct, then its constructors, then its other members. A function at file
        scope stands where the first overload of its name in the same group does, so that the overloads stand together (_page)."""
        e = entities[id(r)][0]
        nodes = [n for h, n in e.nodes if h is head] or [n for _, n in e.nodes]
        first = min((n.first for n in nodes), default=0)
        t = (meant(e.struct) if e.struct in own else None) if e.owner else next((t for t in layout.types(head.root) if any(n in t.members for n in nodes)), None)
        at = (first, 0)
        if t and e.owner and not any(h is head for h, _ in e.nodes):  # inherited: where its base has it, above the next method that the struct writes itself
            h, n = e.nodes[0]
            base = next((b.members for b in layout.types(h.root) if n in b.members), [])
            lines = {m.name: m.first for m in reversed(t.public()) if m.name}
            at = (next((lines[m.name] for m in base if m.first > n.first and m.name in lines), t.last) - 0.5, n.first)
        near = [] if t else next((ms for _, ms in head.groups(head.root) if any(n in ms for n in nodes)), [])
        home = min((m.first for m in near if any(m.name and m.name == n.name for n in nodes)), default=first)
        return (t.first if t else home, 0 if e.kind == 'type' and not e.owner else 1 if e.kind == 'ctor' else 2, at)

    by = collections.defaultdict(list)
    for r in sorted(rows, key=position):
        g = group(r)
        if g not in order:
            order.append(g)
        by[g].append(r)
    out = []
    for name, struct in order:
        if by.get((name, struct)):
            if not out or out[-1][0] != struct:
                out.append((struct, []))
            out[-1][1].append((name, by[name, struct]))
    return out, entities


def headings(tables, src):
    """The `####` headings the examples need, in the order of the file: one per group, none when there is one group. A label of a struct
    carries the struct's name when the file has other groups too."""
    order = [(name, s) for s, gs in tables for name, _ in gs]
    return [f'{s}: {name}' if s and len(tables) > 1 else name for name, s in order] if len(order) > 1 else []


def align(block):
    """Every result of a code block in one column, four spaces behind the longest line that has one."""
    lines = block.split('\n')
    hits = [RESULT.match(l) for l in lines]
    width = max((len(m[1]) for m in hits if m), default=0) + 4
    return '\n'.join(m[1].ljust(width) + f'// {m[2]} {m[3].strip()}' if m else l.rstrip() for m, l in zip(hits, lines))


def builds(entities, time):
    """Whether a row shows the time to build an object, which CTOR_NOTE explains."""
    return any(e.kind == 'ctor' for e in entities) and any('O(' in x and 'per call' not in x for x in time)


def build(doc, prose, tables, copy, sizes, old=()):
    """The Overview of doc: prose sections, tables, the copy section and {Lite call: lines}; old rows lend their stamps."""
    src, out = doc.src, []
    before = {(k, r.key()): r for k, rows in dict(old).items() for r in rows}
    grouped, entities = groups_of(tables.get('functions', []), src)
    heads = headings(grouped, src)
    code = lambda calls: '<br>'.join(cell(f'`{c}`') for c in calls)
    text = lambda lines: '<br>'.join(f'<span class="more">{cell(x)}</span>' if x.startswith('Use it') else cell(x) for x in lines)

    own = {kind: covered(tables.get(kind, []), src, kind == 'lite') for kind in ('functions', 'lite')}

    def stamped(kind, r, es, lite=False):
        r.seen = r.seen or (before[kind, r.key()].seen if r.same(before.get((kind, r.key()))) else '') or seen(es, src, lite, own[kind])

    def functions():
        types, labels, ctor, parts = set(), '', False, []
        for struct, groups in grouped:
            shown = []
            for name, rows in groups:
                cells = []
                for r in rows:
                    es = entities[id(r)]
                    kind = type_of(r, es, src)
                    types |= set(re.findall(r'\w+', kind))
                    time, memory = cost(r, es[0], src)
                    ctor |= builds(es, time)
                    labels += ' '.join(time + memory)
                    stamped('functions', r, es)
                    cells.append((attributes(r), (code(r.calls) + (f'<br><code class="more">{html.escape(kind, quote=False)}</code>' if kind else ''), text(r.lines),
                                                  '<br>'.join(time) + f'<br><span class="more">{"<br>".join(memory)}</span>')))
                shown.append((name if len(heads) else None, cells))
            names = [f'`{struct}`'] if struct else [f'`{name}`' if src.named(name) else name for name, _ in groups]
            parts.append((f'**{listed(names)}:**\n\n' if len(grouped) > 1 else '') + table(['Call', 'Gives', COST], shown, (COST,)))
        notes = [READ_NOTE + '\n', TYPE_NOTE, COST_NOTE, *([CTOR_NOTE] if ctor else []), *(n for w, n in LABEL_NOTE.items() if w in labels)]
        return '\n'.join(notes), '\n\n'.join(parts)

    def which():
        place = {id(r): k for k, r in enumerate(r for _, gs in grouped for _, rs in gs for r in rs)}
        under = {id(r): name for _, gs in grouped for name, rs in gs for r in rs}

        def position(w):
            called = set(re.findall(r'\w+', w.calls[0]))
            hits = [place[id(r)] for r in tables['functions'] if (not heads or under[id(r)] in (w.group, w.group.split(': ')[-1]))
                    and any(e.name.split('::')[-1] in called for e in entities[id(r)])]
            return heads.index(w.group) if w.group in heads else len(heads), min(hits, default=len(place))
        rows = sorted(tables['which'], key=position)
        linked = lambda g: f'<a href="#{slug(g)}">{g}</a>'
        cols = ['You Want To', 'Use', 'Example'] if heads else ['You Want To', 'Use']
        return table(cols, [(None, [('', (cell(r.lines[0]), code(r.calls), *([linked(r.group)] if heads else []))) for r in rows])], ('Example',))

    def lite():
        rows = tables.get('lite', [])
        names, full = variables([c for r in rows for c in r.calls if not r.none], src, True), variables([c for r in tables.get('functions', []) for c in r.calls], src)
        of = {}
        for struct, groups in grouped:  # a labelled struct stands under its label in the file, as in the copy list
            home = next((title(l) for l, ms in src.head.groups(src.head.root) if l and any(m.name == struct for m in ms)), None) if struct else None
            for name, rs in groups:
                for r in rs:
                    for e in entities[id(r)]:
                        of.setdefault(e.struct, home or name)
        cells, order, kinds = collections.defaultdict(list), list(dict.fromkeys(of.values())), set()
        for r in rows:
            es = [entity(c, src, full if r.none else names, '', not r.none) for c in r.calls]
            base = es[0].owner or es[0].name
            group = of.get(base if r.none else base.removesuffix('Lite'), order[0]) if src.file_labels() else None
            if not r.none:
                kinds |= {e.kind for e in es}
                stamped('lite', r, es, True)
            size = '—' if r.none else str(max(int(sizes.get(c, 0)) for c in r.calls) or '?')
            cells[group].append((attributes(r), (code(r.calls), text(r.lines), size)))
        keys = [g for g in order if g in cells] if src.file_labels() else [None]
        have = {e.struct.removesuffix('Lite') for r in rows for c in r.calls for e in [entity(c, src, full if r.none else names, '', not r.none)]}
        rest = [n for n in dict.fromkeys(e.struct for _, gs in grouped for _, rs in gs for r in rs for e in entities[id(r)] if e.kind != 'type') if n not in have]
        return '\n\n'.join([lines_note(kinds, rest), table(['Call', 'What Is Different', 'Lines'], [(k if len(keys) > 1 else None, cells[k]) for k in keys], ('Lines',))])

    shown = ' '.join(x for _, gs in grouped for _, rs in gs for r in rs for x in [type_of(r, entities[id(r)], src), *r.calls, *r.lines])
    for name, body in prose:
        fill = {'Which One to Use': which, 'Functions': functions, 'Lite Forms': lite}.get(name)
        if name == 'Copying by Hand':
            body = copy
        elif '\0' in body:
            if not fill:
                raise Problem(f'a table stands under `{name or "the summary"}`')
            made = fill()
            if name == 'Functions':
                body = made[0] + '\n\n' + body.replace('\0', made[1])
            else:
                body = body.replace('\0', made)
        note = {'Which One to Use': which_note(prose, shown, bool(heads)), 'How to Use It': step_note(prose, shown, src.rel), 'Good to Know': KNOW_NOTE,
                'Lite Forms': f'{LITE_NOTE} They stand in `{Path(src.lite_rel).name}` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.'}.get(name)
        if note:
            body = note + '\n\n' + body
        body = re.sub(r'(?ms)^```cpp\n(.*?)^```$', lambda m: '```cpp\n' + align(m[1].rstrip('\n')) + '\n```', body)
        out += [f'### {name}', body] if name else [body]
    return '\n\n'.join(p for p in out if p)


def put(doc, over):
    """The document's text with this Overview, which stands between the title and the Contracts."""
    text = re.sub(rf'^{OPEN}\n.*?(?=^{CLOSE}$)', '', doc.text, count=1, flags=re.S | re.M)
    if not re.search(rf'^{CLOSE}$', text, re.M):
        raise Problem(f'{doc.rel}: no `{CLOSE}`')
    head, rest = re.split(rf'(?=^{CLOSE}$)', text, maxsplit=1, flags=re.M)
    return head.rstrip('\n') + f'\n\n{OPEN}\n\n{over.strip()}\n\n' + rest


# ---------------------------------------------------------------- the copy lists

def spans(ranges):
    return ', '.join(f'{a}–{b}' if a < b else f'{a}' for a, b in ranges)


def piece(name, ranges):
    return f'<code>{name}</code>' + (f' <span class="more">{spans(ranges)}</span>' if ranges else '')


def href(rel):
    return '../../' + quote(rel)


@functools.lru_cache(maxsize=None)
def tool(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


@functools.lru_cache(maxsize=None)
def index():
    ix = tool('overview_grab', '09-Contest Testing/10-grab.py').Index(quiet=True)
    if ix.ci is None:
        raise Problem('libclang is missing (python3 cannot import clang.cindex); see /setup-check')
    return ix


LONG_FILE = 1000  # lines of one other file from which a person pastes the whole file instead of its pieces


def closure(name, home):
    """[(header, qualified name)] a person pastes for the declaration name of the header home, in order, whole declarations only."""
    grab, ix = tool('overview_grab', '09-Contest Testing/10-grab.py'), index()
    top = lambda i: ix.units[i]['kind'] != 'ns' and ix.toplevel(i) and ix.units[i]['qual']
    roots = [i for i in ix.by_name.get(name.split('::')[-1], ()) if ix.units[i]['header'] == home and top(i) and ix.units[i]['qual'] == name]
    if not roots:
        raise Problem(f'grab finds no `{name}` in {home}')
    while True:
        lines = grab.select(ix, roots)
        got = [i for h in grab.topo(ix, list(lines)) for i in sorted(ix.where[h], key=lambda i: ix.units[i]['ext'])
               if top(i) and any(l in lines[h] for l in range(ix.units[i]['ext'][0], ix.units[i]['ext'][2] + 1))]
        if set(got) <= set(roots):
            return pieces_of([ix.units[i] for i in got], home)
        roots = sorted(set(roots) | set(got))


def pieces_of(units, home):
    """[(header, qualified name)] of grab's units. A file that includes only the template and gives over LONG_FILE lines (`09-infint.hpp`)
    stands as one piece without a name, (header, '')."""
    took = collections.Counter()
    for u in units:
        took[u['header']] += u['ext'][2] - u['ext'][0] + 1
    long = {h for h, n in took.items() if n > LONG_FILE and h != home and included(h) == ['01-template.hpp']}
    return list(dict.fromkeys((u['header'], '' if u['header'] in long else u['qual']) for u in units if not u['qual'].startswith('<')))  # a deduction guide has its type's name


def included(h):
    """The names of the library files that the header h includes."""
    return [Path(m).name for m in re.findall(r'(?m)^\s*#include "([^"]+)"', (ROOT / h).read_text(encoding='utf-8'))]


def pasted(pieces):
    """The file a person gets from pasting pieces in order below the template."""
    out = [f'#include "{ROOT}/01-Core/01-template.hpp"']
    for h, q in pieces:
        if not q:
            out.append(re.sub(r'(?m)^(?:#pragma once|\s*#include "[^"]+")\n', '', (ROOT / h).read_text(encoding='utf-8')))
            continue
        head = read_header(ROOT / h)
        ns, _, name = q.rpartition('::')
        if not (ranges := layout.pieces(head).get(q)):
            raise Problem(f'the parser finds no lines of `{q}` in {h}')
        body = '\n'.join('\n'.join(head.lines[a - 1:b]) for a, b in ranges)
        out.append(f'namespace {ns} {{\n{body}\n}}' if ns else body)
    return '\n'.join(out) + '\n'


def probe(name, home):
    """Lines that instantiate the declaration name with the first arguments that fit (05-extraction.py)."""
    ext, ix = extraction(), index()
    out = []
    for i in ix.by_name.get(name.split('::')[-1], ()):
        if ix.units[i]['qual'] == name and ix.units[i]['header'] == home:
            for k in ext.probe_units(ix, [i]):
                out.append(ext.candidates(ix, k))
    return out


@functools.lru_cache(maxsize=None)
def extraction():
    return tool('overview_extraction', '96-Local Testing/05-extraction.py')


def compiles(text, work):
    ext = extraction()
    return ext.compile_check(os.environ.get('CXX', 'g++'), str(ext.write_source(Path(work), text)))


@functools.lru_cache(maxsize=None)
def fitting(name, home, work):
    """For each template that name instantiates, its first use that compiles after the whole header."""
    ext = extraction()
    whole = f'#include "{ROOT}/01-Core/01-template.hpp"\n#include "{ROOT}/{ext.MONOIDS}"\n#include "{ROOT}/{home}"\n'
    return [c for options in probe(name, home) for c in [next((c for c in options if compiles(whole + ext.probe_text([c]), work) is None), None)] if c]


def copy_error(name, home, pieces, work):
    """None when the pieces compile alone with a real use of name, else the error."""
    text, ext, chosen = pasted(pieces), extraction(), fitting(name, home, work)
    before, after, presets = '', '', [p for p in ext.PRESETS if any(re.search(rf'\b{p}<', c) for c in chosen)]
    if presets and not any(h == ext.MONOIDS for h, _ in pieces):
        before = f'#include "{ROOT}/{ext.MONOIDS}"\n'
    elif missing := list(dict.fromkeys(q for p in presets for q in closure(p, ext.MONOIDS) if q not in pieces)):
        after = pasted(missing).split('\n', 1)[1]  # pieces of the presets' own header: what the use adds stands below them, where it hides no missing piece
    return compiles(text.replace('\n', '\n' + before, 1) + after + ext.probe_text(chosen), work)


def trimmed(name, home, pieces, work):
    """pieces without a public function grab kept only because a helper of a detail namespace has its name. A piece outside that
    namespace that calls it by its plain name needs it, although the compiler may find the helper through an argument's type."""
    spaces = collections.defaultdict(set)
    for _, q in pieces:
        ns, _, n = q.rpartition('::')
        spaces[n].add(ns)
    for p in list(pieces):
        others = '\n'.join(pasted([x]).split('\n', 1)[1] for x in pieces if x != p and x[1].rpartition('::')[0] not in spaces[p[1]] - {''})
        if '::' not in p[1] and p[1] != name and len(spaces[p[1]]) > 1 and not re.search(rf'(?<![\w:.])(?<!->){p[1]}\b', re.sub(r'//.*', '', others)):
            fewer = [x for x in pieces if x != p]
            if copy_error(name, home, fewer, work) is None:
                pieces = fewer
    return pieces


def copy_model(doc, tables):
    """[(title, [(names, file or '', steps)])] of the copy list; a step is ('all', name) or (namespace, [name, ...]), the last one
    the function itself."""
    src = doc.src
    entries = []
    for home, kind, lite in ((src.rel, 'functions', False), (src.lite_rel, 'lite', True)):
        rows = [r for r in tables.get(kind, []) if not r.none]
        names = variables([c for r in rows for c in r.calls], src, lite)
        wanted, plain_types = [], set()
        for r in rows:
            for c in r.calls:
                e = entity(c, src, names, r.of, lite)
                n = e.struct
                if e.nodes[0][1].kind == 'friend':
                    n = next(t.name for t in layout.types(src.head.root) if e.nodes[0][1] in t.members)
                result = e.kind == 'type' and e.nodes[0][1].kind == 'type' and not {'S', 'T'} & set(components(e.nodes[0][0].bound(e.nodes[0][1])))
                (plain_types.add(n) if result else wanted.append(n))
        order = {m.name or layout.exported(m): k for k, (scope, m) in reversed(list(enumerate(layout.flat(src.head.root)))) if not scope}
        entries.append((home, sorted(dict.fromkeys(wanted), key=lambda n: order.get(n.removesuffix('Lite') if lite else n, len(order)))))
    with tempfile.TemporaryDirectory(prefix='cp-overview-') as work, concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs = [(h, n) for h, names in entries for n in names]
        index()
        full = dict(zip(jobs, pool.map(lambda j: trimmed(j[1], j[0], closure(j[1], j[0]), work), jobs)))
    outside = lambda h: h not in (src.rel, src.lite_rel)
    whole = functools.lru_cache(maxsize=None)(lambda h, q: closure(q, h) if q else [(h, q)])

    def tops(pieces):
        """The declarations among pieces of other files that no other of them needs: the public ones, and a helper of a detail
        namespace that none of these needs (`linear_detail::check`). Of pieces that need each other the first counts."""
        inner = lambda x: any(s.endswith('_detail') for s in x[1].split('::')[:-1])
        pieces = [x for x in pieces if x[1]]  # a whole file is a step of its own
        public = [x for x in pieces if not inner(x)]
        alone = [x for x in pieces if inner(x) and not any(x in whole(*y) for y in public)]
        return [x for part in (public, alone) for x in part if not any(y != x and x in whole(*y) and (y not in whole(*x) or part.index(y) < part.index(x)) for y in part)]

    shared, work = [], [x for j in jobs for x in tops([p for p in full[j] if outside(p[0])])]
    while work:
        x = work.pop(0)
        if x not in shared:
            shared.append(x)
            work += tops([p for p in whole(*x) if p[0] != x[0]])
    shared.sort()
    placed = []
    while shared:  # a piece stands below the shared pieces it needs
        x = next(s for s in shared if not any(t != s and t in whole(*s) and s not in whole(*t) for t in shared))
        placed.append(x); shared.remove(x)
    ids = {q: h for h, q in placed}

    def steps(pieces, me, home):
        out, rest = [], list(pieces)
        inside = [x for x in placed if x in rest and x != me and me not in whole(*x) and set(whole(*x)) <= set(pieces)]
        inside = [x for x in inside if not any(y != x and x in whole(*y) and (y not in whole(*x) or placed.index(y) < placed.index(x)) for y in inside)]
        covered = set().union(*(whole(*x) for x in inside)) if inside else set()
        out += [('all', q) for h, q in placed if (h, q) in inside]
        late = next((k for k, x in enumerate(rest) if x == me), 0) + 1
        for h, q in [x for x in rest if x not in rest[late:] or me not in whole(*x)]:
            if (h, q) in covered or (h, q) == me:
                continue
            if not q:
                out.append(('file', h))
                continue
            ns, _, n = q.rpartition('::')
            if h != home:
                raise Problem(f'`{me[1]}` needs `{q}` of {h}, which belongs to no shared piece')
            if out and out[-1][0] == ns:
                out[-1][1].append(n)
            else:
                out.append((ns, [n]))
        ns, _, n = me[1].rpartition('::')
        out.append((ns, [n]))
        for h, q in rest[late:]:  # a piece that needs me in turn, such as the `hash` of a type, stands below me
            if me in whole(h, q) and (h, q) not in covered:
                out.append((q.rpartition('::')[0], [q.rpartition('::')[2]]))
        return out

    groups = [('Shared Pieces', [([q], h, steps(whole(h, q), (h, q), h)) for h, q in placed])]
    for (home, names), label in zip(entries, ('This File', 'Lite File')):
        groups.append((label, [([n], '', [*map(tuple, steps(full[home, n], (home, n), home))]) for n in names]))
    return [(t, r) for t, r in groups if r]


def copy_section(doc, model):
    """The text under `### Copying by Hand`."""
    src = doc.src
    file = f'[`{Path(src.rel).name}`](<../{Path(src.rel).name}>)'
    items = [r for _, rows in model for r in rows]
    if len(items) == 1 and len(items[0][0]) == len(items[0][2]) == 1:
        name = items[0][0][0]
        return f'{COPY_NOTE} Paste `01-Core/01-template.hpp`. Then paste all of `{name}`, lines {spans(layout.pieces(src.head)[name])} of {file}.'
    shared = next(([next((r for r in rows if len(r[2]) > 1), rows[0])] for t, rows in model if t == 'Shared Pieces'), None)
    space = next(((s[0], s[1]) for t, rows in sorted(model, key=lambda g: g[0] == 'Shared Pieces') for r in rows for s in r[2] if s[0] not in ('', 'all', 'file')), None)
    steps = ['Paste `01-Core/01-template.hpp`.',
             'Find your function in the list and paste its pieces from top to bottom. '
             f'The numbers after a name are its first and last line in {file}' + (', or in the file that its row names.' if any(r[1] for r in items) else '.')
             + (' A row under Lite File counts the lines of the Lite file.' if any(t == 'Lite File' for t, _ in model) else '')]
    if shared:
        steps.append(f'"All of `{shared[0][0][0]}`" means every step in the row of `{shared[0][0][0]}`. That row also links its file.')
    if space:
        steps.append(f'"In `{space[0]}`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.')
    if re.search(r'(?m)^- \*\*Operation(?: with changes)?:\*\*', doc.over):
        steps.append('Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).')
    steps.append('Paste every piece only once, even if two functions need it.')
    out = [COPY_NOTE, '\n'.join(f'{i}. {s}' for i, s in enumerate(steps, 1))]
    if space:
        out.append(f'```cpp\nnamespace {space[0]} {{\n    // Paste the pieces here, such as `{space[1][0]}`.\n}} // namespace {space[0]}\n```')
    groups = []
    for label, rows in model:
        home = {'This File': src.head, 'Lite File': src.lite}.get(label)
        cells = []
        for names, file, how in rows:
            where = layout.pieces(home or read_header(src.root / file))
            items = []
            for ns, parts in how:
                if ns == 'all':
                    items.append(f'All of <code>{parts}</code>')
                    continue
                if ns == 'file':
                    items.append(f'The whole file <code>{parts}</code>, without the line that includes <code>01-template.hpp</code>')
                    continue
                shown = [piece(p, where.get(f'{ns}::{p}' if ns else p, [])) for p in parts]
                items.append((f'In <code>{ns}</code>: ' if ns else '') + ', '.join(shown))
            first = '<br>'.join(f'<code>{n}</code>' for n in names) + (f'<br>in <a href="{href(file)}"><code>{file}</code></a>' if file else '')
            cells.append(('', (first, '<ol>' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>')))
        if label == 'This File' and src.file_labels():  # the groups of the function table
            of = {layout.exported(m) or m.name: title(l) for l, ms in src.head.groups(src.head.root) if l for m in ms}
            for (names, _, _), c in zip(rows, cells):
                name = of.get(names[0], label)
                if not groups or groups[-1][0] != name:
                    groups.append((name, []))
                groups[-1][1].append(c)
        else:
            groups.append((label, cells))
    show = table(['To Use', 'Paste From Top to Bottom'], groups if len(groups) > 1 else [(None, groups[0][1])])
    return '\n\n'.join([*out, '<details>\n<summary>Show the List</summary>', show, '</details>'])


def renumbered(doc):
    """The document's text with the line numbers of its copy list as the headers stand now; needs no libclang. A piece the header no
    longer holds raises Problem."""
    body = dict(sections(doc.over)).get('Copying by Hand', '')
    src = doc.src

    def fix(ns, name, header):
        ranges = layout.pieces(header).get(f'{ns}::{name}' if ns else name)
        if not ranges:
            raise Problem(f'{doc.rel}: the copy list names `{ns + "::" if ns else ""}{name}`, which its header does not hold')
        return spans(ranges)

    new = re.sub(r'(Then paste all of `(\w+)`, lines )[\d–, ]+( of )', lambda m: m[1] + fix('', m[2], src.head) + m[3], body)
    out, group = [], 'Shared Pieces' if '>Shared Pieces</th>' in new else 'This File'
    for l in new.split('\n'):
        if m := re.search(r'<th rowspan="\d+">(.*?)</th>', l):
            group = m[1]
        if l.startswith('<tr') and '<ol>' in l:
            file = re.search(r'<a href="[^"]*"><code>(.*?)</code></a>', l)
            header = read_header(src.root / html.unescape(file[1])) if file else src.lite if group == 'Lite File' else src.head

            def item(m):
                ns = re.match(r'<li>In <code>([\w:]+)</code>: ', m[0])
                return re.sub(r'<code>(\w+)</code> <span class="more">[^<]*</span>',
                              lambda p: piece(p[1], [[0, 0]]).split(' <span')[0] + f' <span class="more">{fix(ns[1] if ns else "", p[1], header)}</span>', m[0])
            l = re.sub(r'<li>.*?</li>', item, l)
        out.append(l)
    return doc.text.replace(body, '\n'.join(out)) if body else doc.text


def lite_sizes(doc, tables):
    """{Lite call: non-blank lines grab prints for its form, printing not counted}."""
    rows = [r for r in tables.get('lite', []) if not r.none]
    if not rows:
        return {}
    grab, ix = tool('overview_grab', '09-Contest Testing/10-grab.py'), index()
    out, names = {}, variables([c for r in rows for c in r.calls], doc.src, True)
    for r in rows:
        for c in r.calls:
            e = entity(c, doc.src, names, '', True)
            units = [i for i in ix.by_name.get(e.struct, ()) if ix.units[i]['header'] == doc.src.lite_rel and ix.toplevel(i)]
            out[c] = grab.counted(ix, units)
    return out


def full_sizes(doc):
    """{name: non-blank lines of the full operation} of every file-scope name of the header."""
    grab, ix = tool('overview_grab', '09-Contest Testing/10-grab.py'), index()
    names = {m.name for scope, m in layout.flat(doc.src.head.root) if not scope and m.name and m.kind in ('type', 'function')}
    return {n: grab.counted(ix, [i for i in ix.by_name.get(n, ()) if ix.units[i]['header'] == doc.src.rel and ix.toplevel(i)]) for n in names}


# ---------------------------------------------------------------- the examples

def code_blocks(over):
    """[(section heading, group heading, code)] of the examples of an Overview."""
    out = []
    for name, body in sections(over):
        if name in ('How to Use It', 'Lite Forms'):
            group = ''
            for m in re.finditer(r'(?ms)^#### (.*?)$|^```cpp\n(.*?)^```$', body):
                if m[1] is not None:
                    group = m[1].strip()
                else:
                    out.append((name, group, m[2].rstrip('\n')))
    return out


HARNESS = '''int overview_bad = 0, overview_all = 0;
string squeezed(const string &s) { string r; for (char c : s) { if (!isspace(static_cast<unsigned char>(c))) { r += c; } else if (!r.empty() && r.back() != ' ') { r += ' '; } } while (!r.empty() && r.back() == ' ') { r.pop_back(); } return r; }
template<typename T> string shown(const T &x) { std::ostringstream o; auto *b = cerr.rdbuf(o.rdbuf()); debug(x); cerr.rdbuf(b); string s = squeezed(o.str()); size_t i = s.find("]: "); return i == string::npos ? s : s.substr(i + 3); }
void same(const string &got, const string &want, const char *what) { ++overview_all; if (got != squeezed(want)) { ++overview_bad; cout << what << " gives " << got << ", the document says " << want << "\\n"; } }
void near(long double got, long double want, long double eps, const char *what) { ++overview_all; if (!(std::abs(got - want) <= eps)) { ++overview_bad; cout << what << " gives " << got << ", the document says about " << want << "\\n"; } }
'''
DECLARED = re.compile(r'^(?:const\s+)?(?:auto|[A-Za-z_][\w:]*(?:<.*?>)?)\s*&?\s+&?(\w+)\s*(?:=|\{|\()')


def example_source(doc):
    """The program that runs every example in order and compares its results, and one unused function per group that sees only the
    first block and its own. A step that starts with `template<` stands above the functions, and each group has a scope of its own."""
    blocks, includes, helpers = [], [], []
    for s, g, code in code_blocks(doc.over):
        kept = []
        for step in re.split(r'\n\s*\n', code):
            (helpers if re.match(r'(?://.*\n)*template<', step) else kept).append(step)
        blocks.append((s, g, '\n\n'.join(kept)))

    def body(code, run):
        out = []
        for l in code.split('\n'):
            if m := re.match(r'#include "(.+)"$', l):
                includes.append(m[1])
                continue
            m = RESULT.match(l)
            if not m or not run:
                out.append(l)
                continue
            expr, want = m[1].strip().rstrip(';'), m[3].strip()
            if (d := DECLARED.match(expr)) and not expr.startswith('return'):
                out.append(expr + ';')
                expr = d[1]
            what = json.dumps(expr)
            if m[2] == '=':
                out.append(f'same(shown({expr}), {json.dumps(want, ensure_ascii=False)}, {what});')
            else:
                digits = len(want.partition('.')[2])
                out.append(f'near((long double)({expr}), {want}L, {0.51 * 10 ** -digits}L, {what});')
        return '\n'.join(out)

    keys = list(dict.fromkeys((s, g) for s, g, _ in blocks))
    main = '\n'.join(('' if key == blocks[0][:2] else '{\n') + '\n'.join(body(c, True) for s, g, c in blocks if (s, g) == key) + ('' if key == blocks[0][:2] else '\n}') for key in keys)
    alone = []
    for key in keys:
        parts = [c for s, g, c in blocks if (s, g) == key]
        first = '' if key == blocks[0][:2] else body(blocks[0][2], False) + '\n{\n'
        alone.append(f'[[maybe_unused]] static void group{len(alone)}() {{\n' + first + '\n'.join(body(c, False) for c in parts) + ('\n}' if first else '') + '\n}')
    src = doc.src
    files = ['01-Core/01-template.hpp', '01-Core/02-debug.hpp', *dict.fromkeys(includes), src.rel, *([src.lite_rel] if src.lite else [])]
    return '\n'.join([*(f'#include "{src.root}/{f}"' for f in files), HARNESS, *helpers, *alone, 'int main() {', main,
                      'cout << overview_all - overview_bad << " of " << overview_all << " results match\\n"; return overview_bad != 0; }']) + '\n'


def run_examples(doc, work):
    """Problems of the examples: a compile error, a wrong result, or [] when each prints what the document says."""
    import _00_memory_cap
    from _00_cpp_test_runner import cache_env, cached
    path, exe = Path(work) / (doc.path.stem + '.cpp'), Path(work) / doc.path.stem
    path.write_text(example_source(doc))
    cmd = _00_memory_cap.capped([*cached(shlex.split(os.environ.get('CXX', 'g++'))), '-std=gnu++20', '-O1', '-DLOCAL', '-D_GLIBCXX_ASSERTIONS', '-Wno-unused', str(path), '-o', str(exe)], 2048)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=work, env=cache_env())
    if r.returncode:
        errors = [l for l in r.stderr.splitlines() if 'error' in l] or r.stderr.splitlines()
        return [f'{doc.rel}: the examples do not compile: ' + ' | '.join(errors[:4])]
    r = subprocess.run(_00_memory_cap.capped([str(exe)], 1024), capture_output=True, text=True, timeout=60)
    if r.returncode:
        return [f'{doc.rel}: {l}' for l in r.stdout.splitlines()] or [f'{doc.rel}: the examples end with status {r.returncode}: {r.stderr[:300]}']
    print(f'{doc.rel}: {r.stdout.strip()}')
    return []


# ---------------------------------------------------------------- the rules

def sentences(prose):
    """The sentences of Markdown text, code spans and links counted as they read."""
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', prose)
    out = []
    for part in re.split(r'\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )', text):
        part = re.sub(r'^\s*(?:[-*]|\d+\.) ', '', ' '.join(part.split()))
        out += [s for s in re.split(r'(?<=[.!?:])\s+(?=[A-Z*`"(])', part) if s.strip()]
    return out


def words(text):
    return len(re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text).split())


def row_operations(src):
    """(struct names, operation) pairs of the header's inventory row."""
    search = layout.importlib.util.spec_from_file_location('overview_search', ROOT / '09-Contest Testing/_11_search.py')
    m = importlib.util.module_from_spec(search)
    search.loader.exec_module(m)
    index_ = src.path.parent / '00-index.md'
    for l in index_.read_text(encoding='utf-8').splitlines() if index_.is_file() else ():
        if l.startswith(f'| `{src.path.name}` |'):
            return m.operations(m.cells(l)[-2])
    return []


def rule_violations(doc):
    """What breaks the rules of an Overview (02-structure.md, Overview) without a compiler, one message each."""
    out = []
    say = lambda text: out.append(f'Overview: {doc.rel}: {text}')
    if not doc.has():
        return [f'Overview: {doc.rel}: no `{OPEN}` before `{CLOSE}`']
    if not re.match(rf'# [^\n]+\n\n{OPEN}\n', doc.text):
        say(f'`{OPEN}` is the first section, with nothing between it and the title')
    if doc.text.split('\n', 1)[0] != f'# {doc.path.stem}.hpp':
        say(f'the title is the name of the header, `# {doc.path.stem}.hpp`')
    index = doc.path.parent.parent / '00-index.md'
    row = re.search(rf'(?m)^\| `{re.escape(doc.path.stem)}\.hpp` \|.*$', index.read_text(encoding='utf-8')) if index.is_file() else None
    if row and '](' in row[0] and f'[guide](Docs/{doc.path.name})' not in row[0]:
        say(f'its row in `00-index.md` links it as `[guide](Docs/{doc.path.name})`')
    parts = sections(doc.over)
    names = [n for n, _ in parts[1:]]
    want = [p for p in PARTS if p in names or p in ('How to Use It', 'Functions', 'Copying by Hand') or p == 'Lite Forms' and doc.src.lite]
    if not doc.src.lite and 'Lite Forms' in want:
        want.remove('Lite Forms')
    if names != want:
        say(f'the parts are {", ".join(want)}, not {", ".join(names)}')
        return out
    body = dict(parts)
    summary, _, terms = body[''].partition('**Terms:**')
    if words(summary) > 100:
        say(f'the summary has {words(summary)} words, more than 100')
    if doc.src.lite and not summary.strip().endswith(LITE_LINK) or not doc.src.lite and LITE_LINK in summary:
        say(f'the summary {"ends with" if doc.src.lite else "has no Lite file for"} "{LITE_LINK}"')
    _terms(terms, say, doc.rel, doc.src.root)
    for t in re.findall(r'(?m)^- (.*)$', terms):
        if not re.match(r'\*\*[^*]+:\*\* \S', t):
            say(f'a term is a bold word with a colon, then its meaning: {t[:60]}')
        elif len(sentences(re.sub(r'^\*\*[^*]+:\*\* ', '', t))) > 4:
            say(f'a term has at most four sentences: {t[:60]}')
    known = strip_fixed(body.get('Good to Know', ''))
    bullets = re.findall(r'(?m)^- (.*)$', known)
    if len(bullets) > 8:
        say(f'Good to Know has {len(bullets)} bullets, more than eight')
    for b in bullets:
        if not (m := re.match(r'\*\*([^*]+):\*\* \S', b)) or not 1 <= len(m[1].split()) <= 3:
            say(f'a bullet of Good to Know starts with a bold topic of one to three words: {b[:60]}')
    try:
        empty = next((r for k, rows in doc.held().items() for r in rows if not r.calls), None)
        if empty:
            raise Problem(f'a row has no call: {" ".join(empty.lines)[:60]}')
        prose, tables = from_text(to_text(doc))
        grouped, entities = groups_of(tables.get('functions', []), doc.src)
        heads = headings(grouped, doc.src)
        tables |= doc.held()
        rebuilt = build(doc, prose, tables, body['Copying by Hand'], {c: r.size for r in tables.get('lite', []) for c in r.calls if r.size.isdigit()})
    except Problem as e:
        say(str(e))
        return out
    if rebuilt.strip() != doc.over.strip():
        a, b = rebuilt.strip().split('\n'), doc.over.strip().split('\n')
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        say(f'a table or a result column is not what the tool writes (09-overview.py write): {(b[k:k + 1] or ["end"])[0][:140]}')
    entities |= {id(new): entities[id(r)] for r in [r for _, gs in grouped for _, rs in gs for r in rs] for new in tables['functions'] if new.calls == r.calls}
    _coverage(doc, tables, entities, say)
    _page(doc, tables, entities, say)
    _names(doc, tables, body, say)
    _tables(doc, tables, {r.calls[0]: entities[id(r)][0] for _, gs in grouped for _, rs in gs for r in rs}, heads, say)
    _examples(doc, tables, heads, say)
    counts = []
    notes = [' '.join(l[3:].strip() for l in m[0].strip().split('\n')) for _, _, c in code_blocks(doc.over) for m in re.finditer(r'(?m)(?:^// .*\n?)+', c)]
    text = re.sub(r'(?ms)^```.*?^```$|<table.*?</table>|</?[a-z][^>\n]*>|^#.*?$', '', doc.over)
    for s in [*sentences(text), *(x for n in notes for x in sentences(n))]:
        counts.append(len(s.split()))
        if counts[-1] > 25:
            say(f'a sentence has {counts[-1]} words, more than 25: {s[:80]}')
        if ';' in re.sub(r'`[^`]*`', '', s):
            say(f'a sentence has a semicolon: {s[:80]}')
    if counts and sum(counts) / len(counts) > 15:
        say(f'the sentences have {sum(counts) / len(counts):.1f} words on average, more than 15')
    try:
        if renumbered(doc) != doc.text:
            say('the copy list has old line numbers: python3 \'96-Local Testing/09-overview.py\' lines')
    except Problem as e:
        say(str(e).removeprefix(f'{doc.rel}: '))
    return out


@functools.lru_cache(maxsize=None)
def told(root):
    """{term: {document: text}} of every Overview of the library, to compare what two documents say about one word."""
    out = collections.defaultdict(dict)
    for p in sorted(Path(root).glob('0[1-7]-*/Docs/*.md')):
        text = p.read_text(encoding='utf-8')
        if f'\n{OPEN}\n' in text:
            head = text.split(f'\n{OPEN}\n', 1)[1].split('\n### ', 1)[0]
            for m in re.finditer(r'(?m)^- \*\*([^*]+):\*\* (.*)$', head.partition('**Terms:**')[2]):
                out[m[1]][f'{p.parents[1].name}/Docs/{p.name}'] = m[2]
    return out


def _page(doc, tables, entities, say):
    """The order of the finished page against the header alone, so that a mistake of the tool that writes the tables shows: every group
    once, the structs and functions of each table in the order of the header, each method of a labelled struct under its label, and a
    copy row for every struct, function and alias of the function table."""
    src, head = doc.src, doc.src.head
    body = dict(sections(doc.over))
    lines = {}
    for scope, m in layout.flat(head.root):
        if not scope and (m.name or layout.exported(m)):
            lines.setdefault(m.name or layout.exported(m), m.first)

    def top(e):
        """The line of the struct or function at file scope a row belongs to; an alias of a labelled struct counts as that struct."""
        name = e.struct
        if e.nodes[0][1].kind == 'friend':
            name = next((t.name for t in layout.types(head.root) if e.nodes[0][1] in t.members), name)
        under = src.underlying(name)
        if under and under[0] is head and under[1].name in src.labelled():
            name = under[1].name
        return name, lines.get(name)

    last, was = 0, ''
    for r in tables.get('functions', []):
        name, at = top(entities[id(r)][0])
        if at and at < last:
            say(f'the function table shows `{name}` below `{was}`, unlike the header')
        last, was = (at, name) if at else (last, was)
    for part in ('Functions', 'Copying by Hand', 'Lite Forms'):
        for one in re.findall(r'<table class="overview">.*?</table>', body.get(part, ''), re.S):
            for g, k in collections.Counter(re.findall(r'<th rowspan="\d+">(.*?)</th>', one)).items():
                if k > 1:
                    say(f'the group {g} stands in {k} places of the table under {part}')
    labels = {(t.name, m.name): title(l) for t in layout.types(head.root) if t.name in src.labelled() for l, ms in head.groups(t) if l for m in ms}
    group = ''
    for l in body.get('Functions', '').split('\n'):
        if m := re.search(r'<th rowspan="\d+">(.*?)</th>', l):
            group = m[1]
        for r in rows_in(l, 'functions') if l.startswith('<tr') else []:
            es = next((entities[id(x)] for x in tables.get('functions', []) if x.key() == r.key()), [])
            for e in es:
                want = labels.get((top(e)[0], e.name)) if e.kind == 'member' and e.name != 'operator' else None
                if want and want != group:
                    say(f'`{r.calls[0]}` stands under {group}, but its label in the header is {want}')
    have = {n for l in body.get('Copying by Hand', '').split('\n') if '<ol>' in l for n in re.findall(r'<code>(\w+)</code>', l.split('<ol>')[0])}
    result = lambda e: e.kind == 'type' and e.nodes[0][1].kind == 'type' and not {'S', 'T'} & set(components(e.nodes[0][0].bound(e.nodes[0][1])))
    need = {top(e)[0] if e.nodes[0][1].kind == 'friend' else e.struct for r in tables.get('functions', []) for e in entities[id(r)] if not result(e)}
    if have and (missing := sorted(n for n in need - have if n in lines)):
        say(f'the copy list has no row for {", ".join(missing)}')
    for name, stem in re.findall(r'\[`(\w+)(?:<[^`]*>)?`\]\((?:<)?(\d{3}-\w+)\.md', doc.over):
        target = src.path.with_name(f'{stem}.hpp')
        if target.is_file() and not re.search(rf'\b{name}\b', target.read_text(encoding='utf-8')):
            say(f'a link names `{name}`, which {stem}.hpp does not hold')


def _terms(terms, say, me=None, root=ROOT):
    """The Terms: a shared one word for word, each after those its text uses, and none for a name the tool explains."""
    list_ = [(m[1], m[2]) for m in re.finditer(r'(?m)^- \*\*([^*]+):\*\* (.*)$', terms)]
    for k, (head, text) in enumerate(list_):
        if re.search(r'\b[Yy]ou(?:rs?)?\b', text):
            say(f'the term {head} says what the word means, without "you"')
        if head in TERMS and text != TERMS[head]:
            say(f'the term {head} reads the same in every document: {TERMS[head]}')
        elif me and (other := next((d for d, text_ in told(root)[head].items() if d != me and text_ != text), None)):
            say(f'the term {head} reads otherwise in {other}: one word has one meaning')
        if head.strip('`') in ALIASES:
            say(f'the introduction of How to Use It explains {head}, so it is no term')
        for later, _ in list_[k + 1:]:
            word = re.sub(r'\s*`[^`]*`', '', later).strip().lower()
            if word and re.search(rf'\b(?:an?|the|each|every|one|no) (?:\w+ )?{re.escape(word)}\b', text.lower()):
                say(f'the term {head} uses the term {later}, which stands below it')


def _names(doc, tables, body, say):
    """The lists above the function table: every letter of the calls and every symbol of the last column, sorted, and nothing else."""
    prose = strip_fixed(body['Functions']).split('\0')[0].strip()
    parts = re.split(r'(?m)^(\*\*[^*]+:\*\*)$', prose)
    if parts[0].strip() or [p for p in parts[1::2]] != [h for h in (NAMES, SYMBOLS) if h in parts]:
        say(f'above the function table stand only the lists {NAMES} and {SYMBOLS}: {(parts[0].strip() or parts[1])[:60]}')
        return
    text = dict(zip(parts[1::2], parts[2::2]))
    calls = [html.unescape(x) for r in re.findall(r'<td>(<code>.*?)</td>', body['Functions']) for x in re.findall(r'<code[^>]*>(.*?)</code>', r)]
    used = {x for c in calls for x in re.findall(r'(?<![\w.])[A-Z](?!\w)', c)}
    last = ' '.join(re.findall(r'<td class=time>(.*?)</td>', body['Functions']))
    named = set()
    for head, want, form in ((NAMES, used, r'- \*\*`(\w+)`:\*\* \S.*'), (SYMBOLS, {a or b for a, b in re.findall(r'<i>(\w+)</i>|([α-ω])', last)}, r'- \*\*\*([^*]+)\*:\*\* \S.*')):
        have = []
        for l in text.get(head, '').strip().split('\n'):
            if m := re.fullmatch(form, l):
                have.append(m[1])
            elif l:
                say(f'a line under {head} is a name in bold with its meaning: {l[:60]}')
        named = named | set(have) if head == SYMBOLS else set(have)
        if have != sorted(have, key=lambda x: (x.lower(), x)):
            say(f'the names under {head} are sorted: {", ".join(sorted(have, key=lambda x: (x.lower(), x)))}')
        if missing := sorted(want - set(have) - (named if head == SYMBOLS else set())):  # a symbol that is a name of the calls stands there
            say(f'{head} lacks {", ".join(missing)}')
        if extra := sorted(set(have) - want):
            say(f'{head} names {", ".join(extra)}, which the table does not hold')


def _coverage(doc, tables, entities, say):
    src = doc.src
    held = lambda r: [(e.struct, m[1]) for l in r.lines for m in [MEMBER.match(l)] if m for e in entities[id(r)]]
    inside = [x for r in tables.get('functions', []) if id(r) in entities for x in held(r)]
    for t, n in inside:
        if not src.members(t, n):
            say(f'the row of `{t}` describes `{n}`, which the struct does not have')
    have = set(inside) | {(e.owner, e.name) for es in entities.values() for e in es} | {(None, e.name) for es in entities.values() for e in es}
    built = collections.Counter(e.owner for es in entities.values() for e in es if e.kind == 'ctor')
    for owners, op in row_operations(src):
        if op in ('operator<<', 'operator>>', 'ctor') or not re.fullmatch(r'[\w:]+|operator\S+', op):
            continue
        name = op.split('::')[-1]
        owners = owners or ([op.split('::')[0]] if '::' in op else [])
        real = [o for o in owners if src.named(o, ('type', 'alias'))]
        if not any(src.members(o, name) for o in real) and not any(h is src.head for h, _ in src.named(name)):
            continue  # a qualifier or a label, no declaration
        own = [o for o in real if src.members(o, 'operator' if name.startswith('operator') else name)]
        if not (any((o, 'operator' if name.startswith('operator') else name) in have for o in own) or not own and (None, name) in have):
            say(f'the function table has no row for `{(own[0] + "::") if own else ""}{name}`')
    for t in layout.types(src.head.root):
        ctors = [m for m in t.public() if m.kind == 'function' and m.name == t.name and not re.search(
            rf'=\s*(?:default|delete)|{t.name}\s*\(\s*(?:const\s+)?{t.name}(?:<[^()]*>)?\s*&&?\s*\w*\s*\)', m.head)]
        if t.name in built and built[t.name] < len(ctors):
            say(f'`{t.name}` has {len(ctors)} constructors and {built[t.name]} in the function table')


def _tables(doc, tables, meant, heads, say):
    which = tables.get('which', [])
    if 'which' in tables and not 1 <= len(which) <= 10:
        say(f'Which One to Use has {len(which)} rows, not one to ten')
    for r in which:
        if len(r.lines) != 1 or not r.calls:
            say(f'a row of Which One to Use has one goal and one or two calls: {" ".join(r.lines)[:60]}')
        for c in r.calls:
            if re.search(r'[\w>] +[A-Za-z_]\w* +[A-Za-z_]\w*$', c):
                say(f'`{c}` in Which One to Use is no C++')
        if heads and r.group not in heads:
            say(f'Which One to Use links `{r.group}`, which is no heading of the examples')
    first = collections.defaultdict(list)
    for r in tables.get('functions', []):
        first[r.lines[0] if r.lines else ''].append(r)
    use, owner = lambda r: any(l.startswith('Use it') for l in r.lines), lambda r: meant[r.calls[0]].owner
    told = {owner(r) for r in tables.get('functions', []) if use(r) and meant[r.calls[0]].kind in ('ctor', 'type')}
    for rows in first.values():
        if len(rows) > 1:
            alone = collections.Counter(owner(r) for r in rows)
            for r in rows:  # methods of several structs are told apart once, on the struct
                if not use(r) and (alone[owner(r)] > 1 or not owner(r) or owner(r) not in told):
                    whose = f'the struct `{owner(r)}`' if owner(r) and alone[owner(r)] == 1 else 'it'
                    say(f'`{r.calls[0]}` gives the same as another row, so {whose} needs a line that starts with "Use it"')
    for kind, rows in tables.items():
        for r in rows:
            facts_ = [l for l in r.lines if not MEMBER.match(l)]
            if kind != 'which' and not 1 <= len(facts_) <= 5:
                say(f'the row of `{r.calls[0]}` has {len(facts_)} lines, not one to five')
            for l in r.lines:
                shown = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', re.sub(r'[`*]', '', l))
                if len(shown) > CAP:
                    say(f'a line of `{(r.calls or [""])[0]}` has {len(shown)} characters, more than {CAP}: {l[:60]}')
                if l.rstrip().endswith('.'):
                    say(f'a line of `{(r.calls or [""])[0]}` ends with a full stop: {l[:60]}')
                if not re.match(r'[A-Z`*\d{]', l):
                    say(f'a line of `{(r.calls or [""])[0]}` starts with a capital: {l[:60]}')
                if re.search(r'^The same\b|\bthe same as\b|\betc\b|\b(?:see|as) above\b', l):
                    say(f'a line of `{(r.calls or [""])[0]}` points at another row: {l[:60]}')
    calls = [c for r in tables.get('functions', []) for c in r.calls]
    for c, k in collections.Counter(calls).items():
        if k > 1:
            say(f'`{c}` stands in {k} rows')


def _examples(doc, tables, heads, say):
    blocks = code_blocks(doc.over)
    used = [h for h in dict.fromkeys(g for s, g, _ in blocks if s == 'How to Use It') if h]
    if used != heads:
        say(f'the examples stand under the headings {", ".join(heads) or "none"}, not {", ".join(used) or "none"}')
    code = '\n'.join(re.sub(r'//.*', '', c) for s, _, c in blocks)
    for kind in ('functions',):
        for r in tables.get(kind, []):
            for c in r.calls:
                name = re.match(r'(?:\w+(?:<[^()]*>)?(?:\.|->|::))?(?:template )?(\w+)', c)[1] if not r.of else ''
                for x in [name, *(m[1] for l in r.lines for m in [MEMBER.match(l)] if m)]:
                    if x and not re.search(rf'\b{re.escape(x)}\b', code):
                        say(f'no example calls `{x}`' + (f' of `{name}`' if x != name else ''))
    for s, g, c in blocks:
        lines = c.split('\n')
        if len(lines) > 30:
            say(f'an example under {g or s} has {len(lines)} lines, more than 30')
        for l in lines:
            if len(l) > 100:
                say(f'an example line has {len(l)} characters, more than 100: {l[:60]}')
            if '//' in l and not l.lstrip().startswith('//') and not RESULT.match(l):
                say(f'only a result `// = ...` stands behind code: {l[:80]}')
        for para in re.split(r'\n\s*\n', c.strip('\n')):
            p = para.split('\n')
            lines_ = 2 if len(p) > 2 and p[1].startswith('// ') else 1
            note = ' '.join(l[3:].strip() for l in p[:lines_])
            if not p[0].startswith('// '):
                say(f'a step of an example starts with its note: {p[0][:60]}')
            elif not note.endswith(('.', '?')) or not re.match(r'[A-Z`]', note) and not re.search(rf'\b{re.escape(note.split()[0])}\b', code):
                say(f'a note is written in full sentences: {p[0][:60]}')
            if len(p) <= lines_ or any(x.lstrip().startswith('//') for x in p[lines_:]):
                say(f'a step is a note of one or two lines and the code below it: {p[0][:60]}')


# ---------------------------------------------------------------- the reference part

TOPS = ('Contracts', 'Feature-to-Test Map', 'Commands and Results', 'Benchmarks', 'Sources', 'Limits and Handoffs', 'Aliases', 'History')
LASTS = ('Lite Forms', 'Printing', 'Internals', 'Legacy Mapping')
ITEMS = ('Input', 'Result', 'Fields', 'Methods', 'No Answer', 'Changes', 'Valid Until', 'Cost', 'Algorithm', 'Why It Works', 'Uses', 'Left Out')
COLUMNS = {'Feature-to-Test Map': ['Operation', 'Test', 'Oracle'], 'Commands and Results': ['Run', 'Result'], 'Sources': ['Source', 'Use']}


def outline(text, level):
    """[(heading, body)] at one level of a Markdown text, fences respected; the first heading is ''."""
    out, fence, mark = [['', []]], False, '#' * level + ' '
    for l in text.split('\n'):
        fence ^= bool(re.match(r'\s*```', l))
        if not fence and l.startswith(mark):
            out.append([l[level + 1:].strip(), []])
        else:
            out[-1][1].append(l)
    return [(h, '\n'.join(b).strip('\n')) for h, b in out]


def table_heads(body):
    """The column names of each Markdown table of body."""
    lines, out = body.split('\n'), []
    for a, b in zip(lines, lines[1:]):
        if a.startswith('|') and re.fullmatch(r'\|(?:\s*:?-+:?\s*\|)+', b.strip()):
            out.append([c.strip() for c in a.strip().strip('|').split('|')])
    return out


def reference_violations(doc):
    """What breaks the shape of the reference part (02-structure.md, The Rest of the Document)."""
    out = []
    say = lambda text: out.append(f'Reference: {doc.rel}: {text}')
    text = doc.text[doc.text.index('\n' + CLOSE):] if '\n' + CLOSE in doc.text else ''
    tops = outline(text, 2)[1:]
    names = [h for h, _ in tops]
    want = [t for t in TOPS if t in names or t not in ('Benchmarks', 'Aliases')]
    if names != want:
        say(f'the sections are {", ".join(want)}, not {", ".join(names)}')
    body = dict(tops)
    subs = outline(body.get('Contracts', ''), 3)
    if subs[0][1]:
        say('text stands under Contracts before its first heading')
    heads = [h for h, _ in subs[1:]]
    if heads[:1] != ['Scope']:
        say('`### Scope` is the first part of Contracts')
    known = {m.name for h in [doc.src.head, *([doc.src.lite] if doc.src.lite else [])] for _, m in layout.flat(h.root) if m.name}
    family = lambda h: all(re.sub(r'[`\s]|<.*|::.*', '', n) in known for n in h.split(','))
    kinds = ['last' if h in LASTS else 'family' if family(h) else 'rule' for h in heads]
    if kinds != sorted(kinds, key=('rule', 'family', 'last').index):
        say('Contracts holds the rules of the whole header, then one part per family or struct, then ' + ', '.join(LASTS))
    if [h for h, k in zip(heads, kinds) if k == 'rule'][-1:] != ['Violated Preconditions']:
        say('`### Violated Preconditions` is the last rule of the whole header, before the first family or struct')
    if [h for h in heads if h in LASTS] != [h for h in LASTS if h in heads]:
        say(f'Contracts ends with {", ".join(h for h in LASTS if h in heads)} in this order')
    first = {}
    for k, (_, m) in enumerate(layout.flat(doc.src.head.root)):
        first.setdefault(m.name, k)
    order = [first[re.sub(r'[`\s]|<.*|::.*', '', h.split(',')[0])] for h, k in zip(heads, kinds) if k == 'family' and re.sub(r'[`\s]|<.*|::.*', '', h.split(',')[0]) in first]
    if order != sorted(order):
        say('the families of Contracts stand in the order of the header')
    for (h, b), k in zip(subs[1:], kinds):
        if k != 'family':
            continue
        found = []
        for l in re.split(r'\n(?=\S)', b):
            if not l.strip():
                continue
            m = re.match(r'- \*\*([^*:]+):\*\*', l)
            if not m or m[1] not in ITEMS:
                say(f'{h}: each item starts with one of the bold words {", ".join(ITEMS[:3])}, ...: {l[:70]}')
            else:
                found.append(m[1])
        if 'Methods' in found and 'Input' not in found:
            say(f'{h}: a struct with **Methods** has an **Input**')
        if found != sorted(set(found), key=ITEMS.index):
            say(f'{h}: the bold words stand once each, in the order {", ".join(ITEMS)}')
    if 'Legacy Mapping' in heads and table_heads(dict(subs)['Legacy Mapping'])[:1] != [['Removed', 'Replacement']]:
        say('Legacy Mapping is a table Removed, Replacement')
    for name, columns in COLUMNS.items():
        for part, b in outline(body.get(name, ''), 3):
            if not b and not part:
                continue
            if name in body and (not table_heads(b) or any(t != columns for t in table_heads(b))):
                say(f'{name}{": " + part if part else ""} holds one table {", ".join(columns)}')
    marks = outline(body.get('Benchmarks', ''), 3)
    if 'Benchmarks' in body:
        if marks[0][1]:
            say('each question of Benchmarks has its own `###`')
        for h, b in marks[1:]:
            if h != 'Optimization Candidates' and not re.search(r'(?m)^\*\*Conclusion:\*\* ', b):
                say(f'Benchmarks: {h}: no line starts with **Conclusion:**')
    limits = body.get('Limits and Handoffs', '').strip()
    if limits != 'None.' and any(not re.match(r'- |\s', l) for l in limits.split('\n') if l):
        say('Limits and Handoffs is a list, or the word `None.`')
    if 'Aliases' in body and len(body['Aliases'].strip().split('\n')) != 1:
        say('Aliases is one line of search words')
    dates = [re.match(r'- (\d{4}-\d\d-\d\d)', l) for l in body.get('History', '').split('\n') if l and not l.startswith(' ')]
    if not all(dates):
        say('each bullet of History starts with its date')
    elif [d[1] for d in dates] != sorted(d[1] for d in dates):
        say('History runs from the oldest date to the newest')
    for h, b in tops:
        if h in ('Aliases', 'History'):
            continue
        prose = re.sub(r'(?ms)^\s*```.*?^\s*```\s*$', '', b)
        for p in re.split(r'\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )|\n(?=#)', prose):
            if p.strip() and not p.lstrip().startswith(('|', '#')) and len(p.split()) > 100 and not re.search(r'Coverage run|Machine code|^Listed as never run', p):
                say(f'{h}: a paragraph or item has {len(p.split())} words, more than 100: {" ".join(p.split())[:70]}')
    return out


def violations(path):
    """Every message about a converted header's document that needs no compiler."""
    try:
        doc = Doc(path)
    except OSError as e:
        return [f'Overview: {e}']
    return rule_violations(doc) + reference_violations(doc)


# ---------------------------------------------------------------- commands

def stale(doc, tables):
    """Calls of the rows whose code or comments changed since their text was written."""
    out = []
    for kind, lite in (('functions', False), ('lite', True)):
        rows = [r for r in tables.get(kind, []) if not r.none]
        names, own = variables([c for r in rows for c in r.calls], doc.src, lite), covered(rows, doc.src, lite)
        for r in rows:
            if r.seen != seen([entity(c, doc.src, names, r.of, lite) for c in r.calls], doc.src, lite, own):
                out.append(r.calls[0])
    return out


def write(doc, text=None):
    """Write the Overview from its plain text, or again from what the document holds."""
    prose, tables = from_text(text if text is not None else to_text(doc))
    copy = copy_section(doc, copy_model(doc, tables))
    over = build(doc, prose, tables, copy, lite_sizes(doc, tables), doc.held())
    doc.path.write_text(put(doc, over), encoding='utf-8')


def confirm(doc, names):
    over, missing = doc.over, set(names)
    for kind, part, lite in (('functions', 'Functions', False), ('lite', 'Lite Forms', True)):
        body = dict(sections(over)).get(part)
        if body is None:
            continue
        rows = [r for r in rows_in(body, kind) if not r.none]
        known, own = variables([c for r in rows for c in r.calls], doc.src, lite), covered(rows, doc.src, lite)
        new = body
        for r in rows:
            here = {n for n in names if any(re.search(rf'(?<!\w){re.escape(n)}(?!\w)', c) for c in r.calls)}
            missing -= here
            if not names or here:
                stamp = seen([entity(c, doc.src, known, r.of, lite) for c in r.calls], doc.src, lite, own)
                first = '<code>' + html.escape(r.calls[0], quote=False) + '</code>'
                new = '\n'.join(re.sub(r'data-seen="\w*"', f'data-seen="{stamp}"', l) if first in l.split('</td>')[0] else l for l in new.split('\n'))
        over = over.replace(body, new)
    if missing:
        raise Problem(f'{doc.rel}: no row calls {", ".join(sorted(missing))}')
    doc.path.write_text(doc.text.replace(doc.over, over), encoding='utf-8')


def citing(names):
    """The other documents of the checkout whose copy list takes pieces of a header named, or of the header of a document named."""
    named = [Path(n).resolve() for n in names]
    named = [p.parent if p.suffix == '.hpp' else p.parent.parent for p in named], [re.sub(r'_lite$', '', p.stem) for p in named]
    mine = {d / 'Docs' / f'{s}.md' for d, s in zip(*named)}
    links = [f'<code>{html.escape(f"{d.name}/{s}.hpp")}</code></a>' for d, s in zip(*named)]
    return [d for d in documents([str(named[0][0].parent)]) if d.path.resolve() not in mine and any(l in d.over for l in links)]


def bare(name):
    """Whether name is a header without a document, or one whose document has no Overview."""
    doc = Path(name).parent / 'Docs' / (re.sub(r'_lite$', '', Path(name).stem) + '.md')
    return name.endswith('.hpp') and Path(name).is_file() and not (doc.is_file() and Doc(doc).has())


def copied(doc, tables):
    """(copy model, message or None) of a document's copy list against what grab finds now."""
    model = copy_model(doc, tables)
    same = copy_section(doc, model) == dict(sections(doc.over)).get('Copying by Hand')
    return model, None if same else f'{doc.rel}: the copy list is not what grab finds (09-overview.py write)'


def check(docs, others=()):
    """Problems of the stage `overview`: all of docs, and the copy lists alone of others."""
    out = []
    for doc in others:
        try:
            out += [m for m in [copied(doc, doc.held())[1]] if m]
        except Problem as e:
            out.append(f'{doc.rel}: {e}')
    with tempfile.TemporaryDirectory(prefix='cp-overview-') as work:
        for doc in docs:
            out += [m for m in violations(doc.path)]
            if not doc.has():
                continue
            try:
                tables = doc.held()
                out += [f'{doc.rel}: `{c}` changed since its row was written: rewrite the row or run `09-overview.py confirm`' for c in stale(doc, tables)]
                model, old = copied(doc, tables)
                out += [old] if old else []
                sizes = lite_sizes(doc, tables)
                for r in tables.get('lite', []):
                    if not r.none and r.size != str(max(sizes[c] for c in r.calls)):
                        out.append(f'{doc.rel}: `{r.calls[0]}` has {max(sizes[c] for c in r.calls)} lines, not {r.size}')
                out += _long(doc, tables)
                with concurrent.futures.ThreadPoolExecutor(4) as pool:
                    jobs = [(home, n) for home, n in _items(doc, model)]
                    errors = pool.map(lambda j: copy_error(j[1], j[0], _expanded(doc, model, *j), work), jobs)
                    out += [f'{doc.rel}: the pieces of `{n}` do not compile: {e}' for (_, n), e in zip(jobs, errors) if e]
                bare = [n for home, n in jobs if len(fitting(n, home, work)) < len(probe(n, home))]
                print(f'{doc.rel}: {len(jobs)} copy lists compiled')
                if bare:
                    print(f'NOTE {doc.rel}: compile the copy lists of {", ".join(bare)} by hand, with a call of each: no candidate of 05-extraction.py fits')
                out += run_examples(doc, work)
            except Problem as e:
                out.append(f'{doc.rel}: {e}')
    return out


def _long(doc, tables):
    """Rows the Lite table lacks: a function above 88 lines without a Lite form has a red row, and only such a function."""
    if not doc.src.lite:
        return []
    sizes, names = full_sizes(doc), variables([c for r in tables.get('functions', []) for c in r.calls], doc.src)
    forms = {m.name for _, m in layout.flat(doc.src.lite.root) if m.name}
    named = lambda rows, lite: {e.struct for r in rows for c in r.calls for e in [entity(c, doc.src, names if not lite else variables(r.calls, doc.src, True), r.of, lite)]}
    red = named([r for r in tables.get('lite', []) if r.none], False)
    long = {n for n in named(tables.get('functions', []), False) if sizes.get(n, 0) > CAP and n + 'Lite' not in forms}
    out = [f'{doc.rel}: `{n}` has {sizes[n]} lines and no Lite form: the Lite table needs its red row' for n in sorted(long - red)]
    out += [f'{doc.rel}: `{n}` has {sizes.get(n)} lines, so it needs no red row in the Lite table' for n in sorted(red - long)]
    shown = named([r for r in tables.get('lite', []) if not r.none], True)
    made = {n for n in forms if n.endswith('Lite') and next(m for _, m in layout.flat(doc.src.lite.root) if m.name == n).kind != 'data'
            and doc.src.lite.bound(next(m for _, m in layout.flat(doc.src.lite.root) if m.name == n))}
    return out + [f'{doc.rel}: the Lite table has no row for `{n}`' for n in sorted(made - shown)]


def _items(doc, model):
    for label, rows in model:
        for names, file, _ in rows:
            for n in names:
                yield (file or (doc.src.lite_rel if label == 'Lite File' else doc.src.rel)), n


def _expanded(doc, model, home, name):
    """[(header, qualified name)] a reader pastes who follows the row of name."""
    rows = {}
    for label, group in model:
        for names, file, how in group:
            for n in names:
                rows[(file or (doc.src.lite_rel if label == 'Lite File' else doc.src.rel)), n] = how
    shared = {n: h for (h, n), _ in rows.items() if h not in (doc.src.rel, doc.src.lite_rel)}
    out = []

    def walk(h, n):
        for ns, parts in rows[h, n]:
            if ns == 'all':
                walk(shared[parts], parts)
                continue
            if ns == 'file':
                if (parts, '') not in out:
                    out.append((parts, ''))
                continue
            for p in [n] if n in parts and not ns else parts:
                q = (h, f'{ns}::{p}' if ns else p)
                if q not in out:
                    out.append(q)
    walk(home, name)
    return out


def skeleton(header):
    """The plain text of a new Overview: each part, and a row per operation the inventory row names."""
    src = Source(header)
    rows, seen_ = [], set()
    for t in src.head.root.members:
        if t.kind == 'type' and t.name and src.head.bound(t):
            for c in [m for m in t.public() if m.kind == 'function' and m.name == t.name] or [None]:
                i = c.head.index('(') if c else 0
                rows.append(Row([f"{t.name} x{c.head[i:balanced(c.head, i)] if c else ''}"], ['TODO']))
    for owners, op in row_operations(src):
        if op.startswith('operator') or op == 'ctor' or not re.fullmatch(r'[\w:]+', op):
            continue
        *of, op = op.split('::')
        own = next((o for o in [*of, *owners] if src.members(o, op)), None)
        call = f'x.{op}()' if own else f'{op}()' if src.named(op, ('function',)) else ''
        if call and (own, op) not in seen_:
            seen_.add((own, op))
            rows.append(Row([call], ['TODO'], bound='Q; O(1)' if own else ''))
    parts = [OPEN, 'TODO: at most 100 words.' + (' ' + LITE_LINK if src.lite else ''), '### Which One to Use', ':::which\nTODO\n= TODO\n> TODO\n:::',
             '### How to Use It', '```cpp\n// TODO.\n```', '### Good to Know', '- **TODO:** TODO.', '### Functions', '**Symbols:** *n* is TODO.', text_of(rows, 'functions')]
    if src.lite:
        lite = [Row([m.name + ('()' if m.kind == 'function' else ' x()')], ['TODO']) for _, m in layout.flat(src.lite.root) if m.name and src.lite.bound(m)]
        parts += ['### Lite Forms', 'TODO', '```cpp\n// TODO.\n```', text_of(lite, 'lite')]
    return '\n\n'.join([*parts, '### Copying by Hand', ':::copy\n:::']) + '\n'


def facts(text):
    """The numbers, dates, code names and links of a Markdown text, counted."""
    out = collections.Counter()
    for url in re.findall(r'\]\((<[^>]+>|[^\s)]+)\)', text):
        out['link ' + url.strip('<>')] += 1
    text = re.sub(r'\]\((<[^>]+>|[^\s)]+)\)', ']', text)
    dates = re.findall(r'\d{4}-\d\d-\d\d', text)
    out.update('date ' + d for d in dates)
    text = re.sub(r'\d{4}-\d\d-\d\d', ' ', text)
    code = re.findall(r'`+([^`]+)`+', re.sub(r'(?m)^```\w*$', '', text))
    fenced = re.findall(r'(?ms)^```\w*\n(.*?)^```$', text)
    for c in [*code, *fenced]:
        out.update('name ' + n for n in re.findall(r'[A-Za-z_]\w+', c))
    out.update('number ' + n for n in re.findall(r'(?<![\w.])\d+(?:,\d{3}(?!\d))*(?:\.\d+)*', text))
    return out


def lost(old, new):
    """[(fact, before, after)] of what a document's reference part holds less often than the whole document did before."""
    cut = lambda t: re.sub(rf'(?ms)^{OPEN}\n.*?(?=^{CLOSE}$)', '', t)
    a, b = facts(cut(old)), facts(new[new.index('\n' + CLOSE):])
    return [(f, n, b[f]) for f, n in sorted(a.items()) if b[f] < n]


# ---------------------------------------------------------------- the one-pass test

def reading_parts(doc, planted=()):
    """[{text, items}]: the page as a reader sees it, cut into parts, each sentence paragraph, bullet, row and note numbered."""
    text = f'{OPEN}\n\n{doc.over}\n'
    for a, b in planted:
        if text.count(a) != 1:
            raise Problem(f'the text to plant a mistake in stands {text.count(a)} times: {a[:60]}')
        text = text.replace(a, b)
    text = text.split('### Copying by Hand')[0]
    text = re.sub(r'<th rowspan[^>]*>(.*?)</th>', r'[Group: \1] ', text)
    text = re.sub(r'<span class="more">(.*?)</span>', r'(paler: \1)', text)
    text = re.sub(r'<sup>(?:<i>)?(\w+)(?:</i>)?</sup>', r'^\1', re.sub(r'</t[dh]><t[dh][^>]*>', ' | ', text).replace('<br>', ' / '))
    text = html.unescape(re.sub(r'</?(?:i|sup|code|span|table|tr|td|th|a|b|ol|li|details|summary)\b[^>]*>', '', text))
    parts = []
    for sec in re.split(r'\n(?=### )', text):
        name = sec.split('\n')[0]
        cut = r'\n(?=#### )' if 'How to Use' in name else r'\n(?=\[Group|\*\*`\w+`:\*\*)' if name == '### Functions' else None
        parts += re.split(cut, sec) if cut else [sec]
    out = []
    for x in parts:
        k, lines, code = 0, [], False
        for l in x.strip().split('\n'):
            code ^= l.startswith('```')
            item = l.startswith('//') if code else l.strip() and not l.startswith(('#', '```', '**Terms', READ_NOTE, NAMES, SYMBOLS, 'Call |', ' | Call', 'You Want To |', '**`')) and not re.fullmatch(r'\*\*[^*]+:\*\*', l)
            if item:
                k += 1
                l = f'({k}) {l}'
            lines.append(l)
        out.append({'text': '\n'.join(lines), 'items': k})
    return out


def changed_parts(parts, old):
    """The parts up to the last item that the parts old do not hold, those without such an item joined to the next; only such items are numbered."""
    bare = lambda l: re.sub(r'^\(\d+\) ', '', l)
    known = {bare(l) for p in old for l in p['text'].split('\n')}
    out, before = [], []
    for p in parts:
        k, lines = 0, []
        for l in p['text'].split('\n'):
            if new := re.match(r'\(\d+\) ', l) and bare(l) not in known:
                k += 1
            lines.append(f'({k}) {bare(l)}' if new else bare(l))
        before.append('\n'.join(lines))
        if k:
            out.append({'text': '\n\n'.join(before), 'items': k})
            before = []
    return out


def read(args):
    mode, where = args[0], Path(args[2] if args[0] in ('cut', 'again') else args[1])
    if mode in ('cut', 'again'):
        planted = args[3 if mode == 'cut' else 4:]
        parts = reading_parts(Doc(args[1]), json.loads(Path(planted[0]).read_text()) if planted else ())
        if mode == 'again':
            parts = changed_parts(parts, json.loads((Path(args[3]) / 'parts.json').read_text()))
        where.mkdir(parents=True, exist_ok=True)
        (where / 'parts.json').write_text(json.dumps(parts, ensure_ascii=False))
        (where / 'at').write_text('0')
        (where / 'answers.md').write_text('')
        print(len(parts), 'parts', sum(p['items'] for p in parts), 'items')
        return
    parts, at = json.loads((where / 'parts.json').read_text()), int((where / 'at').read_text())
    if mode == 'page':
        last = int(args[2]) if len(args) > 2 else len(parts)
        if at < last:
            raise Problem('Read all parts first.')
        print('\n\n'.join(p['text'] for p in parts[:last]))
        return
    if at and at <= len(parts):
        answer = sys.stdin.read().strip()
        missing = set(range(1, parts[at - 1]['items'] + 1)) - {int(m) for m in re.findall(r'^\((\d+)\) (?:CLEAR|STUMBLED)\b', answer, re.M)}
        if missing:
            raise Problem(f'No answer yet for {sorted(missing)} of the last part. One line each: (number) CLEAR or STUMBLED: meaning')
        with open(where / 'answers.md', 'a') as f:
            f.write(f'## Part {at}\n\n{parts[at - 1]["text"]}\n\n### Answers\n\n{answer}\n\n')
    (where / 'at').write_text(str(at + 1))
    print(f'Part {at + 1} of {len(parts)}\n\n{parts[at]["text"]}' if at < len(parts) else 'That was the last part.')


def overview(name):
    """The Doc of a document that has an Overview."""
    doc = Doc(name)
    if not doc.has():
        raise Problem(f'{doc.rel} has no `{OPEN}`: start one with 09-overview.py new')
    return doc


def documents(names):
    """The Docs of the headers or documents named, or every document of 01 to 07 with an Overview, of the checkout named or this one."""
    root = Path(names[0]) if names and Path(names[0]).is_dir() else ROOT
    if names and root is ROOT:
        return [Doc(n) for n in dict.fromkeys(names)]
    out = []
    for p in sorted(root.glob('0[1-7]-*/Docs/*.md')):
        if not p.name.startswith('00-') and (p.parent.parent / (p.stem + '.hpp')).is_file() and f'\n{OPEN}\n' in p.read_text(encoding='utf-8'):
            out.append(Doc(p))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', choices=['new', 'text', 'write', 'lines', 'confirm', 'check', 'rules', 'lost', 'read'])
    p.add_argument('args', nargs='*')
    a = p.parse_args(argv)
    if a.command not in ('lines', 'check') and not a.args:
        p.error(f'{a.command} needs a document')
    try:
        if a.command == 'new':
            print(skeleton(a.args[0]), end='')
        elif a.command == 'text':
            print(to_text(overview(a.args[0])), end='')
        elif a.command == 'write':
            write((overview if len(a.args) < 2 else Doc)(a.args[0]), None if len(a.args) < 2 else sys.stdin.read() if a.args[1] == '-' else Path(a.args[1]).read_text(encoding='utf-8'))
        elif a.command == 'lines':
            bad = []
            for doc in documents(a.args):
                try:
                    new = renumbered(doc)
                except Problem as e:  # the documents after it still get their numbers
                    bad.append(str(e))
                    continue
                if new != doc.text:
                    doc.path.write_text(new, encoding='utf-8')
                    print('renumbered', doc.rel)
            if bad:
                raise Problem('\n'.join(bad))
        elif a.command == 'confirm':
            confirm(overview(a.args[0]), a.args[1:])
        elif a.command in ('check', 'rules'):
            named = bool(a.args) and not Path(a.args[0]).is_dir()
            others = citing(a.args) if named and a.command == 'check' else []
            whole = [n for n in a.args if not (named and a.command == 'check' and bare(n))]  # of a header not converted, only the lists that cite it
            docs = documents(whole) if whole or not a.args else []
            found_ = check(docs, others) if a.command == 'check' else [m for d in docs for m in violations(d.path)]
            print('\n'.join(found_) if found_ else f'PASS: {len(docs)} document(s)' + (f', the copy lists of {len(others)} more' if others else ''))
            return bool(found_)
        elif a.command == 'lost':
            if len(a.args) != 2:
                p.error('lost needs a document and a commit')
            doc = Doc(a.args[0])
            old = subprocess.run(['git', 'show', f'{a.args[1]}:{doc.rel}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
            found_ = lost(old, doc.text)
            print('\n'.join(f'{f}: {n} before, {m} now' for f, n, m in found_) or 'nothing lost')
            return bool(found_)
        else:
            if len(a.args) < {'next': 2, 'page': 2, 'cut': 3, 'again': 4}.get(a.args[0], 1 << 30):
                p.error('read cut DOC DIR, read next DIR, read page DIR, or read again DOC DIR OLD')
            read(a.args)
    except (Problem, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as e:
        print((e.stderr or str(e)).strip(), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
