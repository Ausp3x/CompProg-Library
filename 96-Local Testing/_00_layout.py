"""Declarations of a C++ header and the layout rules on them (03-cpp.md, Style and Comments).

`parse(path)` reads a header without a compiler. Its users: the layout check of 03-consistency.py, the block check of 06-compare.py
(`moved`) and the tables and line numbers of 09-overview.py. A node's lines count from 1, `first` to `last` hold its code
(`template<...>` included) and `top` is the first of the comment lines directly above it.
"""
from __future__ import annotations

import collections
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('layout_dependencies', ROOT / '98-Team Notebook/05-dependencies.py')
_deps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_deps)
strip_cpp = _deps.strip_cpp

SCOPE = re.compile(r'(?:^|[>\s])(?:namespace|struct|class|union|enum)\b[^(){};=]*$')  # the text before a `{` that opens a namespace or a type
LABEL = re.compile(r'\s*// --- (.*?) ---\s*$')
NAME = re.compile(r'[A-Z0-9]+(?:-[A-Z0-9]+)*(?: [A-Z0-9]+(?:-[A-Z0-9]+)*){0,3}')
BOUND = re.compile(r'\s*// [TSUQM]: ')
STRUCT_LABELS = ('CONSTRUCTION', 'ACCESS', 'MUTATION', 'QUERIES', 'OPERATORS', 'ALGORITHMS')
FILE_LIMIT, STRUCT_LIMIT, GROUP_LIMIT = 8, 15, 10  # when a file and a struct get labels, and the most a group holds
KEEPS_BUILDERS = ('01-Core/19-poly.hpp',)  # its static builders stay with their algorithm family (03-cpp.md, Style)


def bare(head):
    """A declaration's text without attributes, template parameter lists and requires-clauses."""
    text = re.sub(r'(?<=\w) << (?=\w)', ' + ', re.sub(r'\s+', ' ', head)).strip()  # a shift in a default argument opens no list
    for pattern in (r'\[\[', r'__attribute__\s*\(\(', r'\btemplate\s*<', r'\brequires\s*\(', r'\balignas\s*\('):
        if 'requires' in pattern and text.startswith('requires'):  # requires (A<T>) && B<T> struct X
            depth = 0
            for m in re.finditer(r'[(\[{]|[)\]}]|\b(?:struct|class|union)\b', text):
                depth += (m[0] in '([{') - (m[0] in ')]}')
                if m[0].isalpha() and not depth:
                    text = text[m.start():]
                    break
        while m := re.search(pattern, text):
            opener = text[m.end() - 1]
            depth, close = 0, {'[': ']', '(': ')', '<': '>'}[opener]
            for j in range(m.end() - 1 - (text[m.end() - 2] == opener), len(text)):  # `[[` and `((` count both brackets
                depth += (text[j] == opener) - (text[j] == close)
                if not depth:
                    break
            text = (text[:m.start()] + ' ' + text[j + 1:]).strip()
    return text


def variables(head):
    """The names a variable declaration declares: `inline constexpr int A = 3, B[2] = {1, 2}` A and B, a specialization its template's."""
    text, parts, depth, angle, value = re.sub(r'<=|>=|->', ' ', bare(head)), [''], 0, 0, False
    for i, c in enumerate(text):
        depth += (c in '([{') - (c in ')]}')
        value |= c == '=' and not depth
        angle += 0 if value else (c == '<') - (c == '>')
        if c == ',' and not depth and not angle and (not value or re.match(r'\s*\w+\s*(?:[=\[{,]|$)', text[i + 1:])):
            parts.append(''); value = False
        else:
            parts[-1] += c
    names = [re.search(r'(\w+)\s*(?:<.*>\s*)?(?:\[[^\]]*\]\s*)*$', re.split(r'[={]', p)[0]) for p in parts]
    return [m[1] for m in names if m]


def declaration(head):
    """(kind, name) of a member or namespace-scope declaration, kind one of 'friend', 'using', 'alias', 'type', 'function', 'data',
    'other'; name the declared name where it has one, None for data (variables)."""
    text = bare(head)
    if not text or re.match(r'static_assert\b', text):
        return 'other', None
    if re.match(r'friend\b', text):
        name = re.search(r'(\boperator\b[^(]*|~?\w+)\s*\(', text)
        return 'friend', name and ('operator' if name[1].startswith('operator') else name[1])
    if m := re.match(r'(?:typedef\b.*?(\w+)$|using (\w+) =)', text):
        return 'alias', m[1] or m[2]
    if re.match(r'using\b', text):
        return 'using', None
    if m := re.match(r'(?:(?:static|constexpr|inline|const|mutable|extern)\s+)*(?:struct|class|union|enum)\b(?:\s+(?:class|struct)\b)?\s*(?:\w+::)*(\w*)', text):
        return ('type', m[1] or None) if re.fullmatch(r'\s*(?:<.*>)?\s*(?:final\b.*|:.*)?', text[m.end():]) else ('data', None)
    text = re.sub(r'\bdecltype\s*\((?:[^()]|\([^()]*\))*\)', 'auto', text)
    before = text.split('(')[0]
    if '(' in text and '=' not in before and not re.search(r'\boperator\b', before):
        return 'function', re.search(r'(~?\w+)\s*$', before)[1] if re.search(r'\w\s*$', before) else None
    if re.search(r'\boperator\b', before):
        return 'function', 'operator'
    return 'data', None


class Node:
    """One declaration: kind ('file', 'ns', 'pp' for the lines of an #if block, or a kind of declaration()), name, lines, its head
    (code before the body, comments stripped), whether it has a body, its members (a type's or namespace's) and, for a type, its
    access labels."""

    def __init__(self, kind, name=None, first=1, head='', body=False):
        self.kind, self.name, self.first, self.last, self.top = kind, name, first, first, first
        self.head, self.body, self.members, self.access, self.opened = head, body, [], [], first

    def public(self):
        end = min((n for n, label in self.access if label != 'public'), default=1 << 60)
        return [m for m in self.members if m.first < end]

    def __repr__(self):
        return f'{self.kind} {self.name} {self.first}-{self.last}'


class Header:
    """A parsed header: its lines, the root node, and its group labels as (line, name)."""

    def __init__(self, text):
        self.lines = text.split('\n')
        self.code = strip_cpp(text).split('\n')
        self.root = tree(text)
        self.literal = set()  # the lines inside a raw string, whose `//` is no comment
        for m in re.finditer(r'R"(\w*)\(.*?\)\1"', text, re.S):
            line = text.count('\n', 0, m.start()) + 1
            if '//' not in text[text.rfind('\n', 0, m.start()) + 1:m.start()]:
                self.literal |= set(range(line + 1, line + m[0].count('\n') + 1))
        self.labels = [(i, m[1]) for i, l in enumerate(self.lines, 1) if (m := LABEL.match(l))]
        self._tops(self.root)
        _conditionals(self.root, self.lines)

    def _tops(self, node):
        for m in node.members:
            t = m.first
            while t > 1 and re.match(r'\s*//', self.lines[t - 2]) and not LABEL.match(self.lines[t - 2]):
                t -= 1
            m.top = t
            self._tops(m)

    def comments(self, node):
        return [l.strip() for l in self.lines[node.top - 1:node.first - 1]]

    def bound(self, node):
        """The complexity line above a node, without its slashes; '' without one."""
        return next((c[3:] for c in self.comments(node) if BOUND.match(c)), '')

    def text(self, node, literals=False):
        """A node's code, one line per line, without comments (literals: string and character literals kept)."""
        if not literals:
            return '\n'.join(self.code[node.first - 1:node.last])
        out = []
        for i in range(node.first, node.last + 1):
            raw, code = self.lines[i - 1], self.code[i - 1]
            if i in self.literal:
                out.append(raw)
                continue
            guard = re.search(r'\s*// guard$', raw)
            raw = raw[:guard.start()] if guard else raw
            out.append('' if not code.strip() and re.match(r'\s*//', raw) else raw.rstrip())
        return '\n'.join(out)

    def labels_in(self, node):
        """(line, name) of the labels directly inside a node: of a struct, or of the file outside every declaration."""
        inside = lambda m, n: m.first <= n <= m.last
        return [(n, name) for n, name in self.labels
                if (node.kind == 'file' or inside(node, n)) and not any(inside(m, n) for m in node.members)]

    def groups(self, node):
        """[(label or None, members)] of the file or a struct, in order; None holds what stands above the first label. A struct's
        members under `protected:` are left out."""
        members = node.members if node.kind == 'file' else node.public()
        labels = self.labels_in(node)
        out = [(None, [m for m in members if not labels or m.first < labels[0][0]])]
        for (n, name), end in zip(labels, [l for l, _ in labels[1:]] + [1 << 60]):
            out.append((name, [m for m in members if n < m.first < end]))
        return out


def tree(text):
    """The root node of a header's text. A brace inside parentheses, after `=`, `(`, `,`, `[`, `{`, `return` or `requires`, or attached
    to a name opens a list of values or a requires-expression that stays in its declaration."""
    root = Node('file')
    stack = [(root, 'scope')]  # (node, 'scope' | 'body' | 'init')
    head, line, start = '', 1, 1
    closed = None  # a type or enum whose body has ended, waiting for its `;`
    for c in strip_cpp(text):
        line += c == '\n'
        node, state = stack[-1]
        if state != 'scope':
            if c == '{':
                stack.append((node, state))
            elif c == '}':
                stack.pop()
                if stack[-1][1] == 'scope' and state == 'body':
                    node.last, head = line, ''
                    closed = node if node.kind != 'function' and node.kind != 'friend' else None
            continue
        if c == ':' and node.kind == 'type' and re.fullmatch(r'\s*(public|private|protected)\s*', head):
            node.access.append((start, head.strip()))
            head = ''
            continue
        if c == '{' and not SCOPE.search(head) and (head.count('(') > head.count(')') or re.search(
                r'(?:[=(,\[{]|\breturn|\brequires\b(?:\s*\([^()]*\))?)\s*$|[\w>\]]$', head)):
            stack.append((node, 'init'))
            head += '{}'
            continue
        if c == ';' and closed is not None and not re.search(r'\w', head):
            closed.last, closed, head = line, None, ''
            continue
        if c in '{;' and head.strip():
            closed = None
            if re.search(r'\bnamespace\b', head) and c == '{':
                new = Node('ns', (re.search(r'\bnamespace\s+([\w:]+)', head) or [None, None])[1], start, head, True)
            else:
                new = Node(*declaration(head), start, head, c == '{')
            new.last = new.opened = line
            node.members.append(new)
            if c == '{':
                inner = new.kind == 'ns' or new.kind == 'type' and not re.search(r'\benum\b', head)
                stack.append((new, 'scope' if inner else 'body'))
        elif c == '{':
            stack.append((node, 'init'))
        elif c == '}' and len(stack) > 1:
            node.last = line
            stack.pop()
            closed = node if node.kind == 'type' else None
        if c in '{;}':
            head = ''
            continue
        if not c.isspace() and not head.strip():
            start = line
        head += c
    root.last = line
    return root


def _conditionals(node, lines):
    """The members inside one #if block at the scope of node become one node, which never moves and is compared whole."""
    groups, stack = [], []
    for i, l in enumerate(lines, 1):
        if m := re.match(r'\s*#\s*(if|ifdef|ifndef|endif)\b', l):
            if m[1] != 'endif':
                stack.append(i)
            elif stack:
                first = stack.pop()
                if not stack or node.first <= first and i <= node.last:
                    groups.append((first, i))
    outside = lambda a, b: not any(m.first <= a and b <= m.last for m in node.members)
    groups = [(a, b) for a, b in groups if (node.kind == 'file' or node.first < a and b < node.last) and outside(a, b)]
    groups = [(a, b) for a, b in groups if not any(x < a and b < y for x, y in groups)]
    for a, b in groups:
        inside = [m for m in node.members if a <= m.first and m.last <= b]
        new = Node('pp', None, a)
        new.last = b
        at = next((i for i, m in enumerate(node.members) if m.first > a), len(node.members))
        node.members[at:at + len(inside)] = [new]
        new.members = inside
    for m in node.members:
        if m.kind in ('ns', 'type'):
            _conditionals(m, lines)


def parse(path):
    return Header(Path(path).read_text(encoding='utf-8'))


def flat(node, scope=()):
    """(namespaces, node) of every namespace-scope declaration, those inside an #if block included."""
    for m in node.members:
        if m.kind == 'ns':
            yield from flat(m, (*scope, m.name))
        elif m.kind == 'pp':
            yield from flat(m, scope)
        else:
            yield scope, m


def pieces(header):
    """{qualified name: [[first, last], ...]} of the namespace-scope declarations of a header, variables included, a name's overloads with only comments
    between them sharing a range; a declaration inside an #if block has the range of the block."""
    out, whole = {}, [(m.first, m.last) for m in _blocks(header.root)]
    for scope, m in flat(header.root):
        for name in [m.name] if m.name else variables(m.head) if m.kind == 'data' else re.findall(r'::(\w+)$', m.head.strip(' ;')) if m.kind == 'using' else []:
            spans = out.setdefault('::'.join((*scope, name)), [])
            first, last = next((b for b in whole if b[0] <= m.first <= b[1]), (m.first, m.last))
            if spans and (first <= spans[-1][1] or not any(l.strip() for l in header.lines[spans[-1][1]:first - 1] if not re.match(r'\s*//', l))):
                spans[-1][1] = max(last, spans[-1][1])
            else:
                spans.append([first, last])
    return out


def _blocks(node):
    for m in node.members:
        if m.kind == 'pp':
            yield m
        elif m.kind == 'ns':
            yield from _blocks(m)


# ---------------------------------------------------------------- layout rules

def exported(m):
    """The name that `using family_detail::name;` makes public, or None for any other declaration."""
    found = m.kind == 'using' and re.fullmatch(r'using\s+\w+_detail::(\w+)\s*;?', m.head.strip())
    return found[1] if found else None


def file_operations(header):
    """Names of the functions, structs and aliases at file scope with a complexity line, overloads once; a function of a detail
    namespace counts when a using-declaration makes it public."""
    bound = {m.name for scope, m in flat(header.root) if scope and m.name and header.bound(m)}
    return list(dict.fromkeys(m.name or exported(m) for scope, m in flat(header.root) if not scope and (m.name and header.bound(m) or exported(m) in bound)))


def methods(node):
    """Names of a struct's public member functions, overloads once, all operators together as `operator`, no debugView."""
    return list(dict.fromkeys(m.name for m in node.public() if m.kind in ('function', 'friend') and m.name and m.name != 'debugView'))


def types(node):
    for m in node.members:
        if m.kind in ('ns', 'pp'):
            yield from types(m)
        elif m.kind == 'type' and m.body and m.members:
            yield m


def mixed(header):
    """Whether a file holds structs that answer something (a time in their complexity line, so no result struct) beside free functions,
    three or more pieces in all. Such a file gets labels below FILE_LIMIT too."""
    names, made = file_operations(header), {exported(m) for m in header.root.members if exported(m)}
    kinds = {m.kind for scope, m in flat(header.root) if (not scope or m.name in made) and m.name in names
             and (m.kind == 'function' or m.kind == 'type' and re.search(r'(?:^|; )[ST]: (?!NA)', header.bound(m)))}
    return len(names) > 2 and kinds >= {'type', 'function'}


# the fixed order of pairs (03-cpp.md, Style, Order): a name with the second word stands below the same name with the first
PAIRS = (('min', 'max'), ('previous', 'next'), ('prev', 'next'), ('left', 'right'), ('front', 'back'), ('push', 'pop'), ('prefix', 'suffix'))
CHANGES = re.compile(r'(?:insert|erase|push|pop|add|set|assign|multiply|affine|apply|combine|update|remove|unite|undo|rollback|clear)(?![a-z])')  # methods that change what is stored


def partners(name):
    """The names that stand below name, its partner in a pair: `maxLeq` for `minGeq`, `nextSmaller` for `previousSmaller`."""
    out = set()
    for a, b in PAIRS:
        for x, y in ((a, b), (a.capitalize(), b.capitalize())):
            for m in re.finditer(rf'(?<![a-z]){x}(?![a-z])' if x[0].islower() else rf'{x}(?![a-z])', name):
                other = name[:m.start()] + y + name[m.end():]
                out |= {other, other.replace('Geq', 'Leq').replace('Gt', 'Lt')}
    return out - {name}


def _pairs(h, scope, members, say):
    """Pairs in their fixed order among the declarations of one scope; an alias follows its type, and a function what it calls."""
    at = {}
    for m in members:
        if m.name and m.kind in ('function', 'friend', 'type', 'alias'):
            at.setdefault(m.name, m)
    for name, m in at.items():
        for other in partners(name):
            if (o := at.get(other)) and o.first < m.first and 'alias' not in (m.kind, o.kind) and not _calls(h.text(m), other):
                say(m.first, f'`{name}` stands above `{other}`' + (f' in `{scope}`' if scope else ''))


def method_order(paths):
    """[(path, line, message)]: two structs of these headers that hold the same two methods in opposite orders, both reading or both
    changing the object. Overloads count once, where the first stands. Monoids are left out: they hold no data."""
    seen, out = {}, []
    for path in paths:
        h = parse(path)
        for t in types(h.root):
            names = [m for m in methods(t) if m not in (t.name, 'operator')]
            if 'op' in names or 'mapping' in names:
                continue
            first = {n: next(m.first for m in t.public() if m.name == n) for n in names}
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    if bool(CHANGES.match(a)) != bool(CHANGES.match(b)):
                        continue
                    if (b, a) in seen:
                        out.append((path, first[b], f'`{t.name}` holds `{a}` above `{b}`, and `{seen[b, a]}` holds them the other way round'))
                    else:
                        seen.setdefault((a, b), t.name)
    return out


def _calls(code, name):
    """Whether code calls name unqualified or through its own namespace's name, never as a member."""
    return any(not re.search(r'(?:\.|->|::)\s*(?:template\s*)?$', code[:m.start()]) for m in re.finditer(rf'\b{re.escape(name)}\s*(?=[(<])', code))


ACTED = re.compile(r'Range(?!Range)[A-Z]\w*?Range[A-Z]\w*')  # the name of an operation that changes ranges


def layout_violations(path, rel=None):
    """What breaks the order, spacing and label rules a script can see (03-cpp.md, Style and Comments), one message per finding."""
    h, rel, out = parse(path), rel or str(path), []
    say = lambda line, text: out.append(f'Layout: {rel}:{line}: {text}')
    _spacing(h, h.root, say)
    _order(h, say)
    full = Path(path).with_name(Path(path).name.replace('_lite.hpp', '.hpp'))
    if full.name != Path(path).name and full.is_file():
        _lite_order(h, parse(full), say)
    names = file_operations(h)
    labels = h.labels_in(h.root)
    if len(names) >= FILE_LIMIT and not labels:
        say(1, f'{len(names)} functions and structs with a complexity line and no group labels ({FILE_LIMIT} or more get them)')
    elif mixed(h) and not labels:
        say(1, 'a file with structs and free functions gets group labels, so that a function stands with the struct for its task')
    if labels and len(names) < FILE_LIMIT and not mixed(h):
        say(labels[0][0], f'a file with {len(names)} functions and structs gets no group labels (fewer than {FILE_LIMIT})')
    _names(labels, say)
    _pairs(h, '', [m for scope, m in flat(h.root) if not scope], say)
    for name, members in h.groups(h.root):
        found = list(dict.fromkeys(m.name or exported(m) for m in members if m.kind in ('type', 'function') and m.name or exported(m)))
        if name is None and labels:
            blocks = '\n'.join(h.text(m) for m in members if m.kind in ('ns', 'pp'))
            for m in members:
                if m.kind in ('type', 'function', 'alias') and m.name and not re.search(rf'\b{m.name}\b', blocks):
                    say(m.first, f'`{m.name}` stands above the first label, where only detail blocks and the types they need stand')
        elif name and not found:
            say(next(n for n, l in labels if l == name), f'the group {name} is empty')
        elif name and len(found) > GROUP_LIMIT:
            say(next(n for n, l in labels if l == name), f'the group {name} holds {len(found)} functions and structs, more than {GROUP_LIMIT}')
    for t in types(h.root):
        _struct(h, t, rel, say)
        if t.name and t.name.startswith('Range') and any(m.kind == 'function' and m.name == 'mapping' for m in t.members) and not ACTED.fullmatch(t.name):
            say(t.first, f'`{t.name}` changes ranges, so its name is Range<changes>Range<results> (02-structure.md, Operation Names)')
    loose = [n for n, _ in h.labels if n not in {l for l, _ in labels} | {l for t in types(h.root) for l, _ in h.labels_in(t)}]
    for n in loose:
        say(n, 'a label stands at file scope or directly in a struct')
    return sorted(set(out), key=lambda m: int(re.search(r':(\d+): ', m)[1]))


def _lite_order(h, full, say):
    """The forms of a Lite file stand in the order of its header, but for a form that a later one calls."""
    order = {}
    for k, (scope, m) in enumerate(flat(full.root)):
        if not scope and m.name:
            order.setdefault(m.name, k)
    forms = [m for scope, m in flat(h.root) if not scope and m.kind in ('function', 'type') and (m.name or '').endswith('Lite') and m.name[:-4] in order]
    for a, b in zip(forms, forms[1:]):
        if order[a.name[:-4]] > order[b.name[:-4]] and not _calls(h.text(b), a.name):
            say(b.first, f'`{b.name}` stands below `{a.name}`, unlike `{b.name[:-4]}` in the header')


def _names(labels, say):
    seen = set()
    for n, name in labels:
        if not NAME.fullmatch(name) or len(name) > 36:
            say(n, f'label `{name}`: one to four words of capitals, digits and hyphens, at most 36 characters')
        if name in ('OTHER', 'MISCELLANEOUS'):
            say(n, f'label `{name}` does not say what the group is for')
        if name in seen:
            say(n, f'label `{name}` repeats in its scope')
        seen.add(name)


def _single(m):
    return m.first == m.last and (m.kind in ('alias', 'data', 'using', 'other') or m.kind in ('type', 'function') and not m.body)


def _follows(a, b):
    """Whether b is an alias or a deduction guide of the type a, or stands with one after it."""
    named = lambda t: t.name and re.search(rf'\b{t.name}\b', b.head.split('=', 1)[-1] if b.kind == 'alias' else b.head)
    return a.kind == 'type' and (b.kind == 'alias' or b.kind == 'function' and not b.body) and bool(named(a))


def _spacing(h, node, say):
    before = None
    for m in node.members:
        if before is not None:
            between = range(before.last + 1, m.top)
            label = next((n for n in between if LABEL.match(h.lines[n - 1])), None)
            if label:
                above = next(k for k in range(1, label) if h.lines[label - 1 - k].strip()) - 1
                if above != 2:
                    say(label, f'{above} blank lines above a label at file scope, not two')
            elif not any(h.lines[n - 1].strip() for n in between):
                blank = len(between)
                either = _single(before) and _single(m)
                together = before.kind == m.kind == 'function' and before.name == m.name or _follows(before, m) or either and before.kind == m.kind
                noted = m.top < m.first and not (before.kind == 'function' and before.name == m.name)
                if blank and together and not noted:
                    say(m.top, f'{blank} blank line(s) above `{m.name}`, which stands directly below `{before.name}`')
                elif blank != 1 and not together and not (either and not blank):
                    say(m.top, f'{blank} blank lines above `{m.name or m.kind}`, not one')
        elif node.kind == 'file' and h.labels_in(node) and (n := h.labels_in(node)[0][0]) < m.top:
            if h.lines[n - 2].strip() or h.lines[n - 3].strip() or not h.lines[n - 4].strip():
                say(n, 'a label at file scope has exactly two blank lines above it')
        if m.kind == 'ns':
            _spacing(h, m, say)
        before = m
    for n, _ in h.labels:
        if n >= len(h.lines) or h.lines[n].strip() or not h.lines[n + 1:] or not h.lines[n + 1].strip():
            say(n, 'exactly one blank line stands below a label')


def _order(h, say):
    nodes = [m for m in h.root.members]
    for i, m in enumerate(nodes):
        if m.kind == 'ns' and m.name and m.name.endswith('_detail'):
            alone = sum(x.kind == 'ns' and x.name == m.name for x in nodes) == 1
            held = '|'.join(re.escape(x.name) for x in m.members if x.name) or '$^'  # the namespace may be opened again, each part above its own user
            uses = lambda x: re.search(rf'\b(?:{held})\b' if x.kind == 'ns' and x.name == m.name else rf'\b{m.name}\b' if alone else rf'\b{m.name}\s*::\s*(?:{held})\b', h.text(x))
            user = next((j for j, x in enumerate(nodes) if j != i and uses(x)), None)
            if user is not None and (user < i or any(x.kind not in ('ns', 'pp') for x in nodes[i + 1:user])):
                say(m.first, f'`{m.name}` stands directly above `{nodes[user].name}`, the first declaration that uses it')
            label = max((n for n, _ in h.labels_in(h.root) if n < m.first), default=0)
            public = any(exported(x) in [y.name for y in m.members] for x in nodes if exported(x))  # it holds a function of the group itself
            if label and not public and (i == 0 or nodes[i - 1].last < label):
                say(m.first, f'`{m.name}` stands above the label of the group that it opens')
        guide = m.kind == 'function' and not m.body and re.search(rf'\)\s*->\s*{m.name}\b', m.head)
        if target := re.search(rf'({m.name})' if guide else r'=\s*(?:typename\s+)?(\w+)', m.head) if guide or m.kind == 'alias' else None:
            at = max((j for j, t in enumerate(nodes) if t.kind == 'type' and t.name == target[1]), default=None)
            if at is not None and any(not _follows(nodes[at], x) for x in nodes[at + 1:i]):
                say(m.first, f'`{m.name}` directly follows its type `{target[1]}`')
    placed = [(scope, m) for scope, m in flat(h.root)]
    first = {}
    for k, (scope, m) in enumerate(placed):
        if m.kind == 'function' and m.name and m.name != 'operator':
            first.setdefault((scope, m.name), k)
    for k, (scope, m) in enumerate(placed):
        if m.kind != 'function' or not m.body:
            continue
        code = h.text(m)
        code = code[code.index('{') + 1:] if '{' in code else code
        for (where, name), at in first.items():
            if at > k and name != m.name and where == scope and _calls(code, name) and not re.search(rf'(?<!\breturn)(?<!\belse)(?<=[\w>&*\]])\s+[&*]?{name}\s*[=({{;,]', code):
                say(m.first, f'`{m.name}` calls `{name}`, which stands below it (line {placed[at][1].first})')


def _struct(h, t, rel, say):
    labels, count = h.labels_in(t), methods(t)
    _pairs(h, t.name, t.public(), say)
    last = max((m.first for m in t.public() if m.kind == 'function' and m.name and CHANGES.match(m.name)), default=0)
    clear = next((m for m in t.public() if m.kind == 'function' and m.name == 'clear'), None)
    if clear and clear.first < last:
        say(clear.first, f'`{t.name}::clear` stands last among the methods that change the object')
    if not labels:
        if len(count) >= STRUCT_LIMIT:
            say(t.first, f'`{t.name}` has {len(count)} public member functions and no group labels ({STRUCT_LIMIT} or more get them)')
        return
    if len(count) < STRUCT_LIMIT:
        say(labels[0][0], f'`{t.name}` has {len(count)} public member functions and gets no group labels (fewer than {STRUCT_LIMIT})')
    _names(labels, say)
    for n, _ in labels:
        above = next(k for k in range(1, n) if h.lines[n - 1 - k].strip()) - 1
        if above != 1:
            say(n, f'{above} blank lines above a label in a struct, not one')
    known = [name for _, name in labels if name in STRUCT_LABELS]
    if known != sorted(known, key=STRUCT_LABELS.index):
        say(labels[0][0], f'`{t.name}`: the labels stand in the order {", ".join(STRUCT_LABELS)}')
    own = [(n, name) for n, name in labels if name not in STRUCT_LABELS]
    if own and 'QUERIES' in known:
        say(own[0][0], f'`{t.name}`: task names replace QUERIES and do not stand beside it')
    for n, name in own if rel not in KEEPS_BUILDERS else ():
        before = [x for l, x in labels if l < n and x in STRUCT_LABELS]
        after = [x for l, x in labels if l > n and x in STRUCT_LABELS]
        if any(x in ('OPERATORS', 'ALGORITHMS') for x in before) or any(x in ('CONSTRUCTION', 'ACCESS', 'MUTATION') for x in after):
            say(n, f'`{t.name}`: the task name {name} stands where QUERIES would')
    asked = 0
    for name, members in h.groups(t):
        found = list(dict.fromkeys(m.name for m in members if m.kind in ('function', 'friend') and m.name))
        if name is None:
            for m in members:
                if m.kind in ('function', 'friend'):
                    say(m.first, f'`{t.name}::{m.name}` stands above the first label')
            continue
        at = next(n for n, l in labels if l == name)
        for m in members:
            if m.kind in ('data', 'alias', 'type'):
                say(m.first, f'a field, nested type, alias or constant of `{t.name}` stands above the first label')
        if not found:
            say(at, f'the group {name} of `{t.name}` is empty')
        if name == 'QUERIES' and len(found) > GROUP_LIMIT:
            say(at, f'QUERIES of `{t.name}` holds {len(found)} methods: above {GROUP_LIMIT} it is replaced by task names')
        if name not in STRUCT_LABELS:
            asked += len(found)
            if rel not in KEEPS_BUILDERS and not 2 <= len(found) <= GROUP_LIMIT:
                say(at, f'the group {name} of `{t.name}` holds {len(found)} methods, not two to {GROUP_LIMIT}')
    if own and rel not in KEEPS_BUILDERS and asked <= GROUP_LIMIT:
        say(own[0][0], f'`{t.name}` has {asked} queries: up to {GROUP_LIMIT} they stand under QUERIES')


# ---------------------------------------------------------------- the block check

def blocks(header, node=None):
    """A comparable form of a node: the code of each declaration without comments and blank lines, a type and a namespace as its head
    and the sorted forms of its members, data members and namespace-scope variables also in their order."""
    node = node or header.root
    squeeze = lambda text: '\n'.join(l for l in text.split('\n') if l.strip())
    if node.kind not in ('file', 'ns') and not (node.kind == 'type' and node.members):
        return squeeze(header.text(node, True))
    inner = [blocks(header, m) for m in node.members]
    fixed = [b for m, b in zip(node.members, inner) if m.kind in ('data', 'pp')]
    if node.kind == 'file':  # a namespace opened several times counts as one
        once = {}
        for b in [b for m, b in zip(node.members, inner) if m.kind == 'ns']:
            if whole := once.get(b['head']):
                inner.remove(b)
                for part in ('fixed', 'members'):
                    whole[part] += b[part]
            else:
                once[b['head']] = b
    guarded = sorted(str(blocks(header, m)) for m in node.members if m not in node.public()) if node.kind == 'type' else []
    head = '' if node.kind == 'file' else squeeze('\n'.join(header.lines[node.first - 1:node.opened]))
    return {'head': head, 'fixed': fixed, 'protected': guarded, 'access': [label for _, label in node.access], 'members': inner}


def directives(header):
    """[(line, text)] of the preprocessor lines, each with its continuation lines."""
    out, joined = [], False
    for i, l in enumerate(header.lines, 1):
        if joined:
            out[-1] = (out[-1][0], out[-1][1] + '\n' + l.rstrip())
        elif re.match(r'\s*#', l) and i not in header.literal:
            out.append((i, l.strip()))
        else:
            continue
        joined = l.rstrip().endswith('\\')
    return out


def surroundings(header):
    """What the place of a declaration decides: for each preprocessor line that holds for the code below it, the declarations above it;
    the order of all namespace-scope variables; and for each declaration, the other declarations above it of a name it uses."""
    whole = [(m.first, m.last) for m in _blocks(header.root)]
    nodes = [(('::'.join(s or '' for s in scope)), m, header.text(m, True)) for scope, m in flat(header.root)]
    states = [i for i, l in directives(header) if not re.match(r'#\s*(?:include\b|pragma\s+once\b)', l) and not any(a <= i <= b for a, b in whole)]
    above = [sorted(text for _, m, text in nodes if m.last < i) for i in states]
    order = [text for _, m, text in nodes if m.kind == 'data']
    names = collections.defaultdict(list)
    for scope, m, text in nodes:
        special = m.kind == 'function' and not m.name and re.search(r'(\w+)\s*<.*>\s*$', bare(m.head).split('(')[0])  # f<int>(int x)
        if m.kind in ('function', 'type') and (m.name or special):
            names[m.name or special[1]].append((m.first, text))
    several = {n: v for n, v in names.items() if len(v) > 1}
    uses = {}
    for scope, m, text in nodes:
        for n in set(re.findall(r'\w+', header.text(m))) & several.keys():
            if n != m.name:
                uses.setdefault((scope, text, n), []).append(sorted(x for first, x in several[n] if first < m.first))
    return above, order, {k: sorted(v) for k, v in uses.items()}


def moved(old, new):
    """What differs between two texts of a header beside the order, spacing, labels and comments of its declarations: messages, empty
    when only blocks moved."""
    a, b, out = Header(old), Header(new), []
    if [l for _, l in directives(a)] != [l for _, l in directives(b)]:
        out.append('the preprocessor lines differ')
    (above, order, uses), (above2, order2, uses2) = surroundings(a), surroundings(b)
    if above != above2:
        out.append('a declaration moved over a preprocessor line')
    if order != order2:
        out.append('the namespace-scope variables changed or moved against each other')
    out += [f'`{" ".join(k[1].split())[:80]}`: other declarations of `{k[2]}` stand above it' for k in uses if k in uses2 and uses[k] != uses2[k]]

    def compare(x, y, where):
        if isinstance(x, str) or isinstance(y, str):
            if x != y:
                out.append(f'{where}: the code differs')
            return
        if x['head'] != y['head']:
            out.append(f'{where}: the opening line differs')
        if x['fixed'] != y['fixed']:
            out.append(f'{where}: data members, variables or an #if block changed or moved against each other')
        if x['access'] != y['access']:
            out.append(f'{where}: the access labels differ')
        if x['protected'] != y['protected']:
            out.append(f'{where}: a declaration moved over `protected:` or changed there')
        key = lambda v: v if isinstance(v, str) else v['head']
        show = lambda v: key(v).strip().split('\n')[-1].strip()[:100]
        left, right = collections.defaultdict(list), collections.defaultdict(list)
        for v in x['members']:
            left[key(v)].append(v)
        for v in y['members']:
            right[key(v)].append(v)
        for k in [*left, *(k for k in right if k not in left)]:
            if len(left[k]) != len(right[k]):
                out.append(f'{where}: `{show((left[k] or right[k])[0])}` stands {len(left[k])} time(s) before and {len(right[k])} after')
            elif not isinstance(left[k][0], str):
                for v, w in zip(left[k], right[k]):
                    compare(v, w, f'{where}: `{show(v)}`')

    compare(blocks(a), blocks(b), 'file')
    return out
