#!/usr/bin/env python3
"""Checks for 96-Local Testing/09-overview.py, the Overview tables, and _00_layout.py, the layout rules and the block check.

Every mode runs every test. Oracles: hand-written headers, rows and documents with the tables, bounds, line numbers and messages the
rules of 03-cpp.md (Style, Comments) and 02-structure.md (Overview, The Rest of the Document) name, and one fixture library on which the tool
runs as a session runs it, its document then broken one rule at a time.

Feature map:
bounds: products, powers, logarithms with a number added, nested functions, cases, own output read again -> test_formula;
cells there and back, code, links, symbols, bounds -> test_cells; labels in Title Case -> test_title; the groups of rows -> test_groups;
plain text to rows and back -> test_plain_text; the fixed introductions, shared terms, sorted names, rows in the header's order, a function described in the row of its struct -> test_fixture, test_groups; a message in place of a traceback -> test_wrong_input; results in one column -> test_align; result types and field types -> test_types;
public names of a detail namespace, base types there -> test_exported; copy lists of the presets' own header -> test_presets; a public function with a helper's
name -> test_trimmed; helpers, pieces that need each other and whole files of other headers -> test_copy_model, test_long_file; the time of a type's calls -> test_costs; calls of a PBDS tree, one method in two structs -> test_native;
what a stamp covers -> test_seen;
the sentence for one piece, the list for more -> test_copy_section;
the sentences above the Lite table -> test_lines_note;
the pieces of a header with their lines -> test_pieces; parser: namespaces, bodies on one line, braces in declarations, #if blocks, labels, access, bounds -> test_parse;
layout rules and the names of operations that change ranges, one broken header per message -> test_layout, one order of methods in a folder -> test_method_order, a Lite file in its header's order -> test_lite_order; the block check, moves accepted and every change refused -> test_moved,
test_moved_places;
fixture library, written, read back, renumbered after an edit without libclang, checked with the compiler, each broken rule found, a
stale row found and confirmed, a wrong result, a wrong name and a missing piece found, the finished page against the header and against
the terms of other documents -> test_fixture (SKIP without libclang);
the reference part, one broken document per rule -> test_reference; nothing lost -> test_lost; the one-pass test -> test_fixture, its changed
items -> test_changed_parts;
VS Code's minimap labels and preview styles -> test_editor_settings.
The real tree: 20-consistency_tester.py (test_layout_pending, test_run).
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

os.environ.setdefault('CP_TEST_PREFLIGHT', '0')  # every mode runs the same tests (05-testing.md, Memory Safety)
_00_memory_cap.ensure()
import _00_tool_tests  # noqa: E402

import _00_layout as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


O = load(ROOT / '96-Local Testing/09-overview.py', 'overview_under_test')

BOX = '''#pragma once

#include "../01-Core/01-template.hpp"

namespace box_detail {
    // R: a + b
    inline int added(int a, int b) { return a + b; }

    inline int twice(int a) { return added(a, a); }
} // namespace box_detail

// S: O(n * log(n + 1)); U: O(log(n + 1)) amortized; Q: O(n), O(1) for size; M: O(n)
struct Box {
    vector<int> items;

    Box() {}
    explicit Box(const vector<int> &a) : items(a) { sort(items.begin(), items.end()); }

    int size() const { return int(items.size()); }

    void add(int x) { items.insert(upper_bound(items.begin(), items.end(), x), x); }

    lng total() const { return accumulate(items.begin(), items.end(), 0LL); }
};

// T: O(n); M: O(1)
// D: a not empty; R: twice the greatest value
inline int twiceGreatest(const vector<int> &a) { return box_detail::twice(*max_element(a.begin(), a.end())); }

// T: as twiceGreatest; M: O(1)
inline std::optional<int> least(const vector<int> &a) {
    if (a.empty()) { return std::nullopt; }
    return *min_element(a.begin(), a.end());}
'''
BOX_LITE = '''#pragma once

#include "../01-Core/01-template.hpp"

// T: O(n); M: O(1)
// D: a not empty; R: twice the greatest value
inline int twiceGreatestLite(const vector<int> &a) { return 2 * *max_element(a.begin(), a.end()); }
'''
HULL = '''#pragma once

#include "../01-Core/01-template.hpp"

namespace hull_detail {
    template<typename T>
    struct Line {
        T m, b;

        T eval(T x) const { return m * x + b; }
    };
} // namespace hull_detail

// S: O(n); Q: O(1); M: O(n)
template<typename T = lng>
struct Hull {
    using Line = hull_detail::Line<T>;

    vector<Line> lines;

    explicit Hull(int n) : lines(n) {}
};

struct Best {
    int at;
};

// T: O(n); M: O(1)
template<typename H = Hull<>>
Best best(const H &h) { return {int(h.lines.size())}; }
'''
PAIR = '''#pragma once

#include "../01-Core/01-template.hpp"
#include "001-box.hpp"

// T: O(n); M: O(1)
// R: the smallest and twice the greatest value, 0 without values
inline pair<int, int> ends(const vector<int> &a) { return {least(a).value_or(0), a.empty() ? 0 : twiceGreatest(a)}; }

// T: O(1); M: O(1)
inline int three() { return 3; }
'''
PAIR_TEXT = '''## Overview

It finds the two ends of a list.

### How to Use It

```cpp
// Find both ends.
vector<int> a = {3, 1, 2};
ends(a); // = (1, 6)
three(); // = 3
```

### Functions

**Symbols in the Last Column:**

- ***n*:** the number of values

:::functions
ends(a)
- The smallest number and twice the greatest

three()
- The number 3
:::

### Copying by Hand

:::copy
:::
'''
HELPED = '    return *min_element(a.begin(), a.end());}', '    return box_detail::twice(*min_element(a.begin(), a.end())) / 2;}'
INDEX = '''# 02 Data Structures — Inventory

| Header | Tier | Operations | Status |
|---|---|---|---|
| `001-box.hpp` | Basic | Box: ctor, size, add, total; twiceGreatest; least | verified |
'''
TEXT = '''## Overview

A box keeps numbers in order. Short versions for typing by hand are under [Lite Forms](#lite-forms).

### Which One to Use

:::which
Add up many numbers
= b.total()
> Box

Find the smallest number
= least(a)
> Functions
:::

### How to Use It

`a` is the same list throughout.

#### Box

```cpp
// Write a helper that adds up a list. It works for every type.
// The word `typename` starts the name of a type.
template<typename T>
T sumOf(const vector<T> &list) { return accumulate(list.begin(), list.end(), T(0)); }

// Build a box from a list.
vector<int> a = {3, 1, 2};
Box b(a);
b.items; // = {1, 2, 3}

// Add a number.
b.add(9);
b.size(); // = 4
b.total(); // = 15
int all = 2, bad = 3;
all + bad; // = 5
Box empty;
```

#### Functions

```cpp
// Find the smallest number and twice the greatest.
*least(a); // = 1
sumOf(a); // = 6
vector<vector<int>>{a, {9}}; // = {{3, 1, 2}, {9}}
twiceGreatest(a) / 7.0; // ≈ 0.857
```

### Good to Know

- **Empty list:** `least` gives `nullopt` for it.
- **Printing:** `cout << b.size()` prints one number.

### Functions

**Symbols in the Last Column:**

- ***n*:** the number of values

:::functions
Box b(a)
- A box with the numbers of `a`

Box empty
- A box without numbers

b.items
- The numbers from the smallest to the greatest

b.size()
- How many numbers the box holds
@ Q; O(1)

b.add(x)
- Puts `x` into the box
@ U; O(1)

b.total()
- All numbers added up
@ Q; O(1)

twiceGreatest(a)
- Twice the greatest number

least(a)
- The smallest number
- `nullopt` if `a` is empty
:::

### Lite Forms

They stand in `001-box_lite.hpp`.

```cpp
// Double the greatest number.
twiceGreatestLite(a); // = 6
```

:::lite
twiceGreatestLite(a)
- Uses no helper
:::

### Copying by Hand

:::copy
:::
'''
REST = '''## Contracts

### Scope

The box, owned by DS99.

### Violated Preconditions

None.

### Box

- **Input:** any list.
- **Result:** the numbers in order.

### twiceGreatest, least

- **No Answer:** `nullopt` for an empty list in `least`.

## Feature-to-Test Map

`001-box_tester.py`, modes quick and full.

| Operation | Test | Oracle |
|---|---|---|
| all | `test_box` | a sorted copy |

## Commands and Results

2026-12-23, one machine, g++.

| Run | Result |
|---|---|
| full | passed, 1,234 cases |

## Sources

| Source | Use |
|---|---|
| none | own work |

## Limits and Handoffs

None.

## History

- 2026-12-01: written.
- 2026-12-23: Overview.
'''


LABELLED = '''#pragma once


// --- ROUND SHAPES ---

// S: O(1); Q: O(1); M: O(1)
struct Shape {
    int x = 0;

    // --- CONSTRUCTION ---

    explicit Shape(int x) : x(x) {}

    // --- QUERIES ---

    int a() const { return x; }
};

// T: O(1); M: O(1)
inline int area(int x) { return x; }


// --- OTHER SHAPES ---

// S: O(1); Q: O(1); M: O(1)
struct Plain {
    int x = 0;
    explicit Plain(int x) : x(x) {}
};

// T: O(1); M: O(1)
inline int other(int x) { return x; }
'''


class Text(unittest.TestCase):
    def test_formula(self):
        for bound, want in {
            'O(n + m * log(m + 1))': 'O(<i>n</i> + <i>m</i> log&nbsp;<i>m</i>)',
            'O((n + m) * log(n + 1))': 'O((<i>n</i> + <i>m</i>) log&nbsp;<i>n</i>)',
            'O(n^2)': 'O(<i>n</i><sup>2</sup>)',
            'O(log(n + m))': 'O(log&nbsp;(<i>n</i> + <i>m</i>))',
            'O(log(n)^2)': 'O(log<sup>2</sup>&nbsp;<i>n</i>)',
            'O(alpha(n))': 'O(α(<i>n</i>))',
            'O(n * sqrt(n))': 'O(<i>n</i> √<i>n</i>)',
            'O(log(log(max(n, 2))))': 'O(log&nbsp;log&nbsp;max(<i>n</i>, 2))',
            'O(n * m / w)': 'O(<i>n</i> <i>m</i> / <i>w</i>)',
            'O(2^(k + 1))': 'O(2<sup><i>k</i> + 1</sup>)',
            'O(out)': 'O(<i>out</i>)',
            'O(1)': 'O(1)',
            'O(n + 1)': 'O(<i>n</i>)',
            'O(n / k + 1)': 'O(<i>n</i> / <i>k</i> + 1)',
        }.items():
            got = O.big_o(bound)
            self.assertEqual(got, want, bound)
            self.assertEqual(O.big_o(O.plain(got)), want, 'written twice: ' + bound)
        self.assertEqual(O.bound_lines('O(log(n + 1)) amortized, O(n^2) for dense g, NA'), ['O(log&nbsp;<i>n</i>)&nbsp;amortized', 'O(<i>n</i><sup>2</sup>) for dense g', 'NA'])
        self.assertEqual(O.bound_lines('NA'), ['—'])
        self.assertEqual(O.bound_lines('O(m)', [('m', 'u')]), ['O(<i>u</i>)'])
        for bad in ('O(n', 'O(n + )', 'O(n n]'):
            with self.assertRaises(O.Problem):
                O.big_o(bad)

    def test_cells(self):
        for text, want in {
            '`a < b` in O(n * k)': '<code>a &lt; b</code> in O(<i>n</i> <i>k</i>)',
            'The number *m* + `v`': 'The number <i>m</i> + <code>v</code>',
            'Write `[x](int y) { return y < x; }`': 'Write <code>[x]&#40;int y) { return y &lt; x; }</code>',
            'Use [`Max`](000-monoids.md) here': 'Use <a href="000-monoids.md"><code>Max</code></a> here',
        }.items():
            self.assertEqual(O.cell(text), want)
            self.assertEqual(O.cell(O.plain(want)), want)

    def test_title(self):
        self.assertEqual([O.title(x) for x in ('PATH SUMS', 'WALKS ON A TREE', 'DSU TREES', 'TWO-POINTER SCANS', '2D RANGES', 'AND SUMS')],
                         ['Path Sums', 'Walks on a Tree', 'DSU Trees', 'Two-Pointer Scans', '2D Ranges', 'AND Sums'])
        with self.assertRaisesRegex(O.Problem, 'the label word `QED` is short'):
            O.title('QED SUMS')

    def test_plain_text(self):
        prose, tables = O.from_text(TEXT)
        self.assertEqual([n for n, _ in prose], ['', *O.PARTS[2:]])
        self.assertEqual({k: len(v) for k, v in tables.items()}, {'which': 2, 'functions': 8, 'lite': 1, 'copy': 0})
        self.assertEqual(tables['functions'][3].bound, 'Q; O(1)')
        for kind, rows in tables.items():
            if rows:
                again = O.rows_of('\n'.join(O.text_of(rows, kind).split('\n')[1:-1]), kind)
                self.assertEqual(O.text_of(again, kind), O.text_of(rows, kind))
        red = O.rows_of('! f(a)\ng(a)\n- No Lite form\n\nh(a)\n- x\n: int', 'lite')
        self.assertEqual([(r.calls, r.none, r.type) for r in red], [(['f(a)', 'g(a)'], True, ''), (['h(a)'], False, 'int')])
        for bad in (':::which\na\n= b', ':::other\na\n:::'):
            with self.assertRaises(O.Problem):
                O.from_text(bad)

    def test_align(self):
        self.assertEqual(O.align('// Note. // = no\nab(1); // = 2\nlonger(3);   // ≈ 0.5\nx;'),
                         '// Note. // = no\nab(1);        // = 2\nlonger(3);    // ≈ 0.5\nx;')

    def test_types(self):
        def node(code):
            return L.Header(code + '\n').root.members[0]
        for code, want in {
            'template<typename T = pair<int, int>>\n[[nodiscard]] inline constexpr T f(int a) { return a; }': 'T',
            'const vector<int> &f() { return x; }': 'const vector<int> &',
            'T& f() { return x; }': 'T &',
            'template<typename T> requires (A<T> && B<T>) lng f(T a) { return a; }': 'lng',
            'inline auto f(int a) -> pair<int, lng> { return {a, a}; }': 'pair<int, lng>',
            'typename vector<S>::const_reference f(int i) const { return x[i]; }': 'const S &',
            'typename vector<S>::reference f(int i) { return x[i]; }': 'S &',
            'inline auto f(int a) { return a; }': '',
            'void f();': 'void',
            'inline std::optional<int> f(const vector<int> &a) { return a[0]; }': 'std::optional<int>',
        }.items():
            self.assertEqual(O.result_type(node(code)), want, code)
        self.assertEqual(O.field_type(node('vector<int> a, b;'), 'b'), 'vector<int>')
        self.assertEqual(O.field_type(node('static constexpr int N = 5;'), 'N'), 'int')
        self.assertIsNone(O.field_type(node('int a;'), 'b'))

    def test_groups(self):
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            path = Path(d) / '02-Data Structures/001-hull.hpp'
            path.parent.mkdir()
            path.write_text(HULL)
            src = O.Source(path)
            rows = O.rows_of('Hull<> h(n)\n- x\n\nHull<>::Line f{m, b}\n- x\n\nf.eval(x)\n- x\n\nBest r = best(h)\n- x\n\nr.at\n- x', 'functions')
            groups, entities = O.groups_of(rows, src)
            self.assertEqual([(s, [(g, [r.calls[0] for r in rs]) for g, rs in gs]) for s, gs in groups],
                             [(None, [('Hull', ['Hull<> h(n)', 'Hull<>::Line f{m, b}', 'f.eval(x)']), ('Functions', ['Best r = best(h)', 'r.at'])])])
            mixed = O.groups_of(rows[::-1], src)[0]
            self.assertEqual([[r.calls[0] for r in rs] for _, gs in mixed for _, rs in gs], [[r.calls[0] for r in rs] for _, gs in groups for _, rs in gs], 'rows in any order')
            self.assertEqual([(e.kind, e.struct) for r in rows for e in entities[id(r)]][:3], [('ctor', 'Hull'), ('type', 'Hull'), ('member', 'Hull')])
            path.write_text('#pragma once\n#include "../01-Core/01-template.hpp"\n\n' + '\n\n'.join(
                f'// T: O(1); M: O(1)\ninline int {x} {{ return 0; }}' for x in ('sum(int a, int b)', 'less(int a, int b)', 'sum(const vector<int> &a)', 'last(int a)')) + '\n')
            rows = O.rows_of('last(a)\n- x\n\nsum(v)\n- x\n\nless(a, b)\n- x\n\nsum(a, b)\n- x', 'functions')
            self.assertEqual([r.calls[0] for _, gs in O.groups_of(rows, O.Source(path))[0] for _, rs in gs for r in rs], ['sum(a, b)', 'sum(v)', 'less(a, b)', 'last(a)'],
                             'the overloads of one name stand together where the first one does')
            path.write_text(LABELLED)
            src = O.Source(path)
            rows = O.rows_of('area(1)\n- x\n\nShape s(a)\n- x\n\ns.a()\n- x\n\nother(1)\n- x\n\nPlain p(a)\n- x', 'functions')
            groups = O.groups_of(rows, src)[0]
            self.assertEqual([(s, [g for g, _ in gs]) for s, gs in groups], [('Shape', ['Construction', 'Queries']), (None, ['Round Shapes', 'Other Shapes'])],
                             'a label counts from the first declaration that is no labelled struct')

    def test_exported(self):
        """A function of a detail namespace that a using-declaration makes public, under labels, and a base type in a detail namespace."""
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            path = Path(d) / '02-Data Structures/001-shared.hpp'
            path.parent.mkdir()
            others = ''.join(f'\n// T: O(1); M: O(1)\ninline int {n}(int x) {{ return x; }}\n' for n in 'abcdef')
            path.write_text('''#pragma once


// --- POWERS ---

namespace shared_detail {
    // T: O(log(k + 1)); M: O(1)
    inline int power(int x, int k) { return k ? x * power(x, k - 1) : 1; }

    inline int hidden(int x) { return x; }

    struct Base {
        int size() const { return 1; }
    };
} // namespace shared_detail

using shared_detail::power;

// S: O(1); Q: O(1); M: O(1)
struct Real : shared_detail::Base {
    int x;
};


// --- OTHERS ---
''' + others)
            self.assertEqual(L.layout_violations(path, 'x.hpp'), [])
            src = O.Source(path)
            self.assertEqual(L.file_operations(src.head), ['power', 'Real', *'abcdef'])
            self.assertEqual([m.name for _, m in src.named('power')], ['power'])
            self.assertEqual(src.named('hidden'), [])
            self.assertEqual(src.named('Base'), [])
            self.assertEqual([m.name for _, m in src.members('Real', 'size')], ['size'])
            self.assertEqual(src.members('Base', 'size'), [])
            rows = O.rows_of('power(2, 5)\n- x\n\nReal r{{}, 3}\n- x\n\nr.size()\n- x\n\na(1)\n- x', 'functions')
            groups, _ = O.groups_of(rows, src)
            self.assertEqual([(s, [(g, [r.calls[0] for r in rs]) for g, rs in gs]) for s, gs in groups],
                             [(None, [('Powers', ['power(2, 5)', 'Real r{{}, 3}', 'r.size()']), ('Others', ['a(1)'])])])

    def test_presets(self):
        """A copy list from the header of the presets: the use brings a preset the list lacks, and a missing piece still shows, a function too."""
        home = '02-Data Structures/000-monoids.hpp'
        pieces = [(home, q) for q in ('monoid_detail::monoidPow', 'monoidPow', 'Assign', 'RangeAssignRangeProduct')]
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d, mock.patch.object(O, 'closure', lambda *a: [(home, 'Sum')]), \
                mock.patch.object(O, 'probe', lambda *a: [['template struct RangeAssignRangeProduct<Sum<lng>>;']]):
            self.assertIsNone(O.copy_error('RangeAssignRangeProduct', home, pieces, d))
            for gone in ('Assign', 'monoidPow'):
                self.assertIn(gone, O.copy_error('RangeAssignRangeProduct', home, [p for p in pieces if p[1] != gone], d) or '', gone)

    def test_trimmed(self):
        """A public function with the name of a helper leaves a copy list only when no piece calls it by its plain name."""
        texts = {'a_detail::power': 'inline int power(int x) { return x; }', 'power': 'inline int power(int x) { return a_detail::power(x); }',
                 'plain': 'inline int plain(int x) { return power(x); }', 'typed': 'inline int typed(int x) { return a_detail::power(x); }  // power',
                 'member': 'template<typename M> int member(M m) { return m.power(1); }'}
        with mock.patch.object(O, 'pasted', lambda ps: '#include\n' + '\n'.join(texts[q] for _, q in ps)), mock.patch.object(O, 'copy_error', lambda *a: None):
            for name, kept in (('plain', True), ('typed', False), ('member', False)):
                pieces = [('h', q) for q in ('a_detail::power', 'power', name)]
                self.assertEqual(('h', 'power') in O.trimmed(name, 'h', pieces, ''), kept, name)
        with mock.patch.object(O, 'pasted', lambda ps: '#include\n' + '\n'.join(texts[q] for _, q in ps)), mock.patch.object(O, 'copy_error', lambda *a: 'error'):
            self.assertEqual(len(O.trimmed('typed', 'h', pieces, '')), 3, 'the compiler decides last')

    def test_copy_section(self):
        """One piece gets a sentence; each struct of a list has a row of its own."""
        head = L.Header('#pragma once\n\nstruct A {\n    int x;\n};\n\nstruct B {\n    int y;\n};\n')
        doc = types.SimpleNamespace(src=types.SimpleNamespace(rel='02-X/001-a.hpp', head=head, lite=None, file_labels=lambda: False), over='')
        one = O.copy_section(doc, [('This File', [(['A'], '', [('', ['A'])])])])
        self.assertTrue(one.endswith('Then paste all of `A`, lines 3–5 of [`001-a.hpp`](<../001-a.hpp>).'), one)
        two = O.copy_section(doc, [('This File', [(['A'], '', [('', ['A'])]), (['B'], '', [('', ['A']), ('', ['B'])])])])
        self.assertEqual(two.count('<tr><td>'), 2)
        self.assertIn('<tr><td><code>B</code></td><td><ol><li><code>A</code> <span class="more">3–5</span></li><li><code>B</code> <span class="more">7–9</span></li></ol>', two)

    def test_copy_model(self):
        """What a copy list takes from other files: a helper of a detail namespace alone, two pieces that need each other, a whole file."""
        a, b, c, home = '01-Core/02-a.hpp', '01-Core/03-b.hpp', '01-Core/04-c.hpp', '02-Data Structures/001-use.hpp'
        big = [(b, 'Big'), (b, 'hash')]
        needs = {'a_detail::check': [(a, 'a_detail::check')], 'Big': big, 'hash': big, 'f': [(a, 'a_detail::check'), (home, 'f')], 'g': [*big, (home, 'g')],
                 'h': [(c, ''), (home, 'h')]}
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d, mock.patch.object(O, 'closure', lambda n, h: needs[n]), \
                mock.patch.object(O, 'index', lambda: None), mock.patch.object(O, 'trimmed', lambda n, h, ps, w: ps):
            path = Path(d) / home
            path.parent.mkdir()
            path.write_text('#pragma once\n\n' + '\n\n'.join(f'// T: O(1); M: O(1)\ninline int {x}(int a) {{ return a; }}' for x in 'fgh') + '\n')
            src = O.Source(path)
            src.rel, src.lite_rel = home, home.replace('.hpp', '_lite.hpp')
            model = dict(O.copy_model(SimpleNamespace(src=src), {'functions': O.rows_of('\n\n'.join(f'{x}(1)\n- x' for x in 'fgh'), 'functions')}))
        self.assertEqual(model['Shared Pieces'], [(['a_detail::check'], a, [('a_detail', ['check'])]), (['Big'], b, [('', ['Big']), ('', ['hash'])])])
        self.assertEqual(model['This File'], [(['f'], '', [('all', 'a_detail::check'), ('', ['f'])]), (['g'], '', [('all', 'Big'), ('', ['g'])]),
                                              (['h'], '', [('file', c), ('', ['h'])])])

    def test_long_file(self):
        """A file that includes only the template and gives over LONG_FILE lines is one piece; another long file and a short one give their pieces."""
        units = [{'header': h, 'qual': q, 'ext': (1, 0, last)} for h, q, last in (
            ('a.hpp', 'A', 700), ('a.hpp', 'B', 700), ('b.hpp', 'C', 1400), ('c.hpp', 'D', 10), ('home.hpp', 'f', 1400))]
        with mock.patch.object(O, 'included', lambda h: ['01-template.hpp', *(['a.hpp'] if h == 'b.hpp' else [])]):
            self.assertEqual(O.pieces_of(units, 'home.hpp'), [('a.hpp', ''), ('b.hpp', 'C'), ('c.hpp', 'D'), ('home.hpp', 'f')])

    def test_wrong_input(self):
        """A row without a call or a goal, a symbol without its new name, and a file that does not exist give a message."""
        for text, kind, part in (('- x', 'functions', 'has no call: x'), ('= f(a)', 'which', 'has no goal: f(a)'), ('Do it', 'which', 'has no call: Do it')):
            with self.assertRaisesRegex(O.Problem, re.escape(part)):
                O.rows_of(text, kind)
        for args in (['text', 'none.md'], ['write', 'none.md'], ['new', 'none.hpp'], ['check', 'none.md'], ['read', 'next', 'none']):
            out = io.StringIO()
            with contextlib.redirect_stderr(out):
                self.assertEqual(O.main(args), 1, args)
            self.assertIn('No such file', out.getvalue(), args)

    def test_seen(self):
        """A type's stamp covers the public members without a row; its printing and the methods with rows leave it alone."""
        text = '''#pragma once

// T: O(1) per call; M: O(1)
struct Least {
    int x;
    static int op(int a, int b) { return min(a, b); }
    static int leaf(int a) { return a; }
    template<typename Out> friend void debugView(const Least &a, Out &out) { out(a.x); }

protected:
    int help() { return 1; }
};
'''
        rows = O.rows_of('Least\n- x\n\nLeast::leaf(x)\n- y', 'functions')
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            stamps = []
            for k, (a, b) in enumerate((('', ''), ('min(a, b)', 'max(a, b)'), ('return a;', 'return -a;'), ('out(a.x)', 'out(x)'), ('return 1', 'return 2'))):
                h = Path(d) / f'{k}/02-X/001-a.hpp'
                h.parent.mkdir(parents=True)
                h.write_text(text.replace(a, b) if a else text)
                src = O.Source(h)
                own = O.covered(rows, src)
                stamps.append([O.seen([O.entity(r.calls[0], src, {})], src, False, own) for r in rows])
        first = stamps[0]
        self.assertEqual([[x != y for x, y in zip(s, first)] for s in stamps], [[False, False], [True, False], [False, True], [False, False], [False, False]])

    def test_costs(self):
        """A type with the time of one call shows it; a result type without bounds shows a dash."""
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            h = Path(d) / '02-Data Structures/001-ops.hpp'
            h.parent.mkdir()
            h.write_text('''#pragma once

// T: O(K) per call; M: O(K)
template<int K>
struct Ops {
    static int op(int a, int b) { return a + b; }
};

struct Result {
    int x;
};
''')
            src = O.Source(h)
            for call, want in (('Ops<K>', (['O(<i>K</i>) per call'], ['O(<i>K</i>)'])), ('Result', (['—'], ['—']))):
                row = O.rows_of(f'{call}\n- x', 'functions')[0]
                self.assertEqual(O.cost(row, O.entity(call, src, {}), src), want)
        for kind, time, want in (('ctor', 'O(<i>n</i>)', True), ('ctor', '—', False), ('ctor', 'O(<i>K</i>) per call', False), ('function', 'O(1)', False)):
            self.assertEqual(O.builds([SimpleNamespace(kind=kind)], [time]), want, (kind, time))

    def test_lines_note(self):
        struct, call = '**Lines** counts the whole struct and all other code that it needs, without blank lines.', '**Lines** counts all the code that one call needs, without blank lines.'
        for kinds, rest, want in (
                ({'ctor'}, [], struct),
                ({'type'}, ['A'], f'{struct} `A` is short enough to copy as it is.'),
                ({'function'}, ['f', 'g'], f'{call} Unused parts of a struct are left out. `f` and `g` are short enough to copy as they are.'),
                ({'ctor', 'member'}, ['f', 'g', 'h'], f'{call} The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out. '
                                                      '`f`, `g`, and `h` are short enough to copy as they are.'),
                ({'ctor'}, list('abcdef'), f'{struct} All other structs and functions of this header are short enough to copy as they are.')):
            with self.subTest(kinds=kinds, rest=rest):
                self.assertEqual(O.lines_note(kinds, rest), want)

    def test_changed_parts(self):
        part = lambda text, items: {'text': text, 'items': items}
        old = [part('Head\n(1) a\n(2) b', 2), part('(1) c', 1), part('(1) d\n(2) e', 2), part('(1) f', 1)]
        self.assertEqual(O.changed_parts(old, old), [])
        new = [part('Head\n(1) a\n(2) b', 2), part('(1) C', 1), part('(1) d\n(2) E\n(3) G', 3), part('(1) f', 1)]
        self.assertEqual(O.changed_parts(new, old), [part('Head\na\nb\n\n(1) C', 1), part('d\n(1) E\n(2) G', 2)])

    def test_native(self):
        """Calls of an aliased PBDS tree, and one method in two structs."""
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            h = Path(d) / '02-Data Structures/001-two.hpp'
            h.parent.mkdir()
            h.write_text('''#pragma once

// S: O(1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n)
template<typename T>
using Tree = __gnu_pbds::tree<T, __gnu_pbds::null_type>;

// S: O(n); Q: O(1); M: O(n)
struct One {
    vector<int> v;
    explicit One(int n, pair<int, int> p = make(1, 2)) : v(n) {}
    int size() const { return int(v.size()); }
};

// S: O(n); Q: O(1); M: O(n)
struct Two {
    vector<int> v;
    int size() const { return int(v.size()); }
};
''')
            src = O.Source(h)
            _, tables = O.from_text(''':::functions
Tree<int> t
- An empty tree

t.insert(x)
- Adds a number
: bool
@ U; O(1)

t[k]
- A number
: int
@ Q; O(1)

One a(5)
- Five zeros

a.size()
- How many
@ O(1); O(1)

Two b
- Nothing

b.size()
- How many
@ O(1); O(1)
:::''')
            rows = tables['functions']
            grouped, entities = O.groups_of(rows, src)
            self.assertEqual([(s, [(n, [r.calls[0] for r in rs]) for n, rs in gs]) for s, gs in grouped],
                             [(None, [('Tree', ['Tree<int> t', 't.insert(x)', 't[k]']), ('One', ['One a(5)', 'a.size()']), ('Two', ['Two b', 'b.size()'])])])
            es = [entities[id(r)] for r in rows]
            self.assertEqual([e[0].kind for e in es], ['ctor', 'native', 'native', 'ctor', 'member', 'ctor', 'member'])
            self.assertEqual(O.cost(rows[1], es[1][0], src), (O.bound_lines('O(log(n + 1))'), O.bound_lines('O(1)')))
            self.assertEqual(O.type_of(rows[1], es[1], src), 'bool')
            rows[1].type, rows[1].bound = '', ''
            self.assertRaisesRegex(O.Problem, 'add `: type`', O.type_of, rows[1], es[1], src)
            self.assertRaisesRegex(O.Problem, 'no complexity line', O.cost, rows[1], es[1][0], src)

            meant, said = {r.calls[0]: entities[id(r)][0] for r in rows}, []
            O._tables(None, tables, meant, [], said.append)
            self.assertEqual([m for m in said if 'Use it' in m], [f'`{c}.size()` gives the same as another row, so the struct `{s}` needs a line that starts with "Use it"'
                                                                  for c, s in (('a', 'One'), ('b', 'Two'))])
            rows[3].lines.append('Use it for five numbers')
            rows[5].lines.append('Use it for none')
            said.clear()
            O._tables(None, tables, meant, [], said.append)
            self.assertEqual(said, [])
            self.assertIn('One x(int n, pair<int, int> p = make(1, 2))', O.skeleton(h))

    def test_lost(self):
        old = '# A\n\n`f` takes 1,234 steps on 2026-12-01, see [x](y.md). `f` again, 7.\n'
        new = '# A\n\n## Overview\n\n`f` 1,234 7\n\n## Contracts\n\n`f` takes 1,234 steps on 2026-12-01, see [x](y.md).\n'
        self.assertEqual(O.lost(old, new), [('number 7', 1, 0)])
        self.assertEqual(O.lost('`find` `find` 2026-12-02', '\n## Contracts\n`find`'), [('date 2026-12-02', 1, 0), ('name find', 2, 1)])
        self.assertEqual(O.lost('rows 01–04; 1,234', '\n## Contracts\nrows 01–04, 1,234, x'), [], 'a comma after a number is no part of it')


class Layout(unittest.TestCase):
    def test_parse(self):
        h = L.Header('''#pragma once
#include <x>

namespace a_detail {
    struct P { int x = 1; vector<int> v{1, 2}; P(int q) : x{q} {} int f() const { return x; } };
} // namespace a_detail

// --- FIRST ONES ---

// T: O(1); M: O(1)
// R: x
template<typename T>
    requires requires(T t) { t.f(); }
int g(T t = {}, vector<int> w = {1}) {
    if (t) { return 1; }
    return 2;}
#ifdef __AVX2__
inline int k() { return 1; }
#else
inline int k() { return 2; }
#endif
struct S {
    int a; // guard

    // --- ACCESS ---

    int size() const { return a; }

protected:
    int hidden() { return 1; }
};
''')
        kinds = [(m.kind, m.name, m.first, m.last) for m in h.root.members]
        self.assertEqual(kinds, [('ns', 'a_detail', 4, 6), ('function', 'g', 12, 16), ('pp', None, 17, 21), ('type', 'S', 22, 31)])
        g, s = h.root.members[1], h.root.members[3]
        self.assertEqual((g.top, h.bound(g), h.comments(g)), (10, 'T: O(1); M: O(1)', ['// T: O(1); M: O(1)', '// R: x']))
        self.assertEqual([m.name for m in h.root.members[0].members[0].members][-2:], ['P', 'f'])
        self.assertEqual([m.name for m in s.public()], [None, 'size'])
        self.assertEqual((h.labels_in(h.root), h.labels_in(s)), ([(8, 'FIRST ONES')], [(25, 'ACCESS')]))
        self.assertEqual(L.pieces(h)['k'], [[17, 21]])
        self.assertEqual(L.pieces(h)['a_detail::P'], [[5, 5]])

    def test_pieces(self):
        """Variables, using-declarations, specializations and names behind awkward heads have their lines; a comma in a value is no name."""
        h = L.Header('''namespace b_detail {
    template<typename T> constexpr int DEPTH = 0;
    template<typename T> constexpr int DEPTH<vector<T>> = DEPTH<T> + 1;
    constexpr size_t PAGE = size_t(1) << 21, LAST = max(PAGE, 3), ROW[2] = {1, 2};
    template<typename C> decltype(auto) key(const C &c) { return (c); }
    map<int, int> seen;
} // namespace b_detail

using b_detail::key;

template<int N = 1 << 16>
struct Input {
    int a;
};

template<> struct std::hash<Input<2>> {
    int b;
};
''')
        self.assertEqual(L.pieces(h), {'b_detail::DEPTH': [[2, 3]], 'b_detail::PAGE': [[4, 4]], 'b_detail::LAST': [[4, 4]], 'b_detail::ROW': [[4, 4]],
                                       'b_detail::key': [[5, 5]], 'b_detail::seen': [[6, 6]], 'key': [[9, 9]], 'Input': [[11, 14]], 'hash': [[16, 18]]})

    def layout(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'x.hpp'
            p.write_text(text)
            return L.layout_violations(p, 'x.hpp')

    def file(self, groups=(('FIRST', 'abcd'), ('SECOND', 'efgh')), head='#pragma once\n'):
        out = head
        for label, names in groups:
            out += f'\n\n// --- {label} ---\n' if label else ''
            out += ''.join(f'\n// T: O(1); M: O(1)\ninline int {n}(int x) {{ return x; }}\n' for n in names)
        return out

    def test_layout(self):
        good = self.file()
        self.assertEqual(self.layout(good), [])
        self.assertEqual(self.layout(self.file(((None, 'abc'),))), [])
        self.assertEqual(self.layout('#pragma once\n\nstruct A;\nstruct B;\n\nstruct A {\n    int x;\n};\nusing C = A;\n\nint f(int);\nint f(A);\n'), [])

        def bad(text, *parts):
            found = self.layout(text)
            for part in parts:
                self.assertTrue([m for m in found if part in m], f'{part!r} not in {found}')
        bad(self.file(((None, 'abcdefgh'),)), 'no group labels')
        bad(self.file((('ONE', 'abc'),)), 'gets no group labels')
        bad(good.replace('SECOND', 'FIRST'), 'repeats in its scope')
        bad(good.replace('SECOND', 'OTHER'), 'does not say')
        bad(good.replace('SECOND', 'second'), 'capitals')
        bad(good.replace('SECOND', 'A B C D E'), 'one to four words')
        bad(good.replace('\n\n\n// --- SECOND', '\n\n// --- SECOND'), '1 blank lines above a label')
        bad(good.replace('SECOND ---\n\n', 'SECOND ---\n'), 'below a label')
        bad(good.replace('\n\n// T: O(1); M: O(1)\ninline int b', '\n// T: O(1); M: O(1)\ninline int b'), '0 blank lines above `b`')
        bad(self.file((('ONE', 'abcdefghijk'),)), 'holds 11')
        bad(self.file((('ONE', 'abcdefgh'), ('TWO', ''))) + '\n', 'TWO is empty')
        kinds = '#pragma once\n\n// S: O(1); M: O(1)\nstruct A {\n    int x;\n};\n\n// T: O(1); M: O(1)\ninline int f() { return 1; }\n'
        self.assertEqual(self.layout(kinds), [], 'two pieces of two kinds')
        bad(kinds + '\n// T: O(1); M: O(1)\ninline int g() { return 1; }\n', 'a file with structs and free functions gets group labels')
        self.assertEqual(self.layout(kinds.replace('S: O(1)', 'T: NA') + '\n// T: O(1); M: O(1)\ninline int g() { return 1; }\n'), [], 'a result struct is no second kind')
        pair = lambda a, b, more='': f'#pragma once\n\ninline int {a}() {{ return 1; }}\n\ninline int {b}() {{ return {more or 1}; }}\n'
        for a, b in (('minGeq', 'maxLeq'), ('previousSmaller', 'nextSmaller'), ('turnLeft', 'turnRight'), ('front', 'back'), ('pushBack', 'popBack'), ('prefixSum', 'suffixSum')):
            self.assertEqual(self.layout(pair(a, b)), [], (a, b))
            bad(pair(b, a), f'`{a}` stands above `{b}`')
        self.assertEqual(self.layout(pair('popBack', 'pushBack', 'popBack()')), [], 'the caller stands below')
        self.assertEqual(self.layout('#pragma once\n\nstruct MaxGain {\n    int x;\n};\nusing MinGain = MaxGain;\n'), [], 'an alias follows its type')
        ends = '#pragma once\n\nstruct A {\n    int x;\n\n    %s\n    %s\n    int get() const { return x; }\n};\n'
        clear, push = 'void clear() { x = 0; }', 'void push(int y) { x = y; }'
        self.assertEqual(self.layout(ends % (push, clear)), [])
        bad(ends % (clear, push), '`A::clear` stands last among the methods that change the object')
        acted = '#pragma once\n\nstruct %s {\n    static int mapping(int f, int x) { return f + x; }\n};\n'
        for name in ('RangeAddRangeSum', 'RangeAssignFlipRangeProduct', 'Shifted'):
            self.assertEqual(self.layout(acted % name), [], name)
        for name in ('RangeAssignFlip', 'RangeRangeSum', 'RangeAddRange'):
            bad(acted % name, 'Range<changes>Range<results>')
        self.assertEqual(self.layout(acted.replace('mapping', 'mode') % 'RangeMajority'), [])
        bad('#pragma once\n\nstruct A {\n    int x;\n};\n\nint f();\n\nusing B = A;\n', '`B` directly follows')
        bad('#pragma once\n\nstruct A {\n    int x;\n};\n\nusing B = A;\n', 'blank line(s) above `B`')
        bad('#pragma once\n\ninline int f() { return g(); }\n\ninline int g() { return 1; }\n', '`f` calls `g`')
        bad('#pragma once\n\nnamespace a_detail {\n    inline int f() { return 1; }\n} // namespace a_detail\n\nint x();\n\ninline int g() { return a_detail::f(); }\n',
            'directly above `g`')
        block = 'namespace a_detail {\n    inline int f() { return 1; }\n} // namespace a_detail\n\n'
        first = '// T: O(1); M: O(1)\ninline int a(int x)'
        self.assertIn(first, good)
        inside = good.replace(first, block + first).replace('int a(int x) { return x; }', 'int a(int x) { return a_detail::f(); }')
        bad(inside, '`a_detail` stands above the label')
        label = inside[inside.index('// --- FIRST'):inside.index(block)]
        self.assertEqual(self.layout(inside.replace(label + block, block + '\n' + label)), [])
        guide = '#pragma once\n\ntemplate<typename T>\nstruct A {\n    T x;\n    A(T x) : x(x) {}\n};\n%stemplate<typename T> A(T) -> A<T>;\n'
        self.assertEqual(self.layout(guide % ''), [])
        bad(guide % '\nint f();\n\n', '`A` directly follows')
        two = '''#pragma once

namespace a_detail {
    inline int f() { return 1; }
} // namespace a_detail

inline int g() { return a_detail::f(); }

namespace a_detail {
    inline int h() { return f(); }
} // namespace a_detail

inline int k() { return a_detail::h(); }
'''
        self.assertEqual(self.layout(two), [])
        bad(two.replace('{ return a_detail::h(); }', '{ return a_detail::f(); }\n\ninline int l() { return a_detail::h(); }'), 'directly above `l`')
        self.assertEqual(self.layout('#pragma once\n\nstruct A {\n    int g() { return 1; }\n};\n\ninline int f(A a) { return a.g(); }\n\ninline int g() { return 1; }\n'), [])

        def struct(groups, fields='    int x;\n', count=None):
            out = '#pragma once\n\nstruct S {\n' + fields
            for label, names in groups:
                out += f'\n    // --- {label} ---\n\n' if label else '\n'
                out += ''.join(f'    int {n}() const {{ return x; }}\n' for n in names)
            return out + '};\n'
        names = [f'm{i}' for i in range(15)]
        self.assertEqual(self.layout(struct((('ACCESS', names[:5]), ('MUTATION', names[5:9]), ('QUERIES', names[9:])))), [])
        bad(struct(((None, names),)), '15 public member functions and no group labels')
        bad(struct((('ACCESS', names[:9]),)), 'gets no group labels')
        bad(struct((('QUERIES', names[:9]), ('ACCESS', names[9:]))), 'stand in the order')
        bad(struct((('QUERIES', names),)), 'replaced by task names')
        bad(struct((('ACCESS', names[:5]), ('SUMS', names[5:8]), ('PATHS', names[8:]))), 'has 10 queries')
        self.assertEqual(self.layout(struct((('ACCESS', names[:4]), ('SUMS', names[4:7]), ('PATHS', names[7:])))), [])
        bad(struct((('ACCESS', names[:4]), ('SUMS', names[4:5]), ('PATHS', names[5:]))), 'the group SUMS of `S` holds 1')
        bad(struct((('ACCESS', names),), fields='').replace('};', '    int late;\n};'), 'stands above the first label')
        bad(struct((('ACCESS', names),)).replace('\n    // --- ACCESS', '    // --- ACCESS'), '0 blank lines above a label in a struct')

    def test_method_order(self):
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            def found(*structs):
                paths = []
                for k, (name, methods) in enumerate(structs):
                    paths.append(Path(d) / f'{k:03}-{name.lower()}.hpp')
                    paths[-1].write_text(f'#pragma once\n\nstruct {name} {{\n' + ''.join(f'    int {m}() {{ return 1; }}\n' for m in methods.split()) + '};\n')
                return [(p.name, line, text) for p, line, text in L.method_order(paths)]
            self.assertEqual(found(('A', 'add set get sum'), ('B', 'get add sum set')), [], 'reads beside changes in any order')
            self.assertEqual(found(('A', 'get sum'), ('B', 'sum get')), [('001-b.hpp', 5, '`B` holds `sum` above `get`, and `A` holds them the other way round')])
            self.assertEqual(len(found(('A', 'add set'), ('B', 'set add'))), 1)
            self.assertEqual(found(('A', 'e op'), ('B', 'op e')), [], 'monoids hold no data')

    def test_lite_order(self):
        with tempfile.TemporaryDirectory(prefix='cp-overview-test-') as d:
            line = lambda n, code='1': f'inline int {n}() {{ return {code}; }}\n'
            (Path(d) / '001-a.hpp').write_text('#pragma once\n\n' + '\n'.join(map(line, 'fgh')))
            lite = Path(d) / '001-a_lite.hpp'
            for forms, part in (((line('fLite'), line('hLite')), None), ((line('hLite'), line('fLite')), '`fLite` stands below `hLite`'),
                                ((line('hLite'), line('fLite', 'hLite()')), None), ((line('hLite'), line('ownLite'), line('gLite')), '`gLite` stands below')):
                lite.write_text('#pragma once\n\n' + '\n'.join(forms))
                found = L.layout_violations(lite)
                self.assertTrue([m for m in found if part in m] if part else not found, (forms, found))

    def test_moved(self):
        old = '''#pragma once
namespace a_detail {
    inline int one() { return 1; }
    inline int two() { return 2; }
} // namespace a_detail
// T: O(1); M: O(1)
struct S {
    int a, b;
    int c;
    int f() const { return a; }
    int g() const { return "x"[0]; }
protected:
    int h() { return b; }
};
inline int u() { return a_detail::one(); }
inline int v() { return a_detail::two(); }
'''
        new = '''#pragma once

namespace a_detail {
    inline int two() { return 2; }

    inline int one() { return 1; }
} // namespace a_detail

inline int v() { return a_detail::two(); }

// T: O(1); M: O(1)
// R: x
struct S {
    int a, b;
    int c;

    // --- QUERIES ---

    int g() const { return "x"[0]; }
    int f() const { return a; }

protected:
    int h() { return b; }
};


// --- LAST ---

inline int u() { return a_detail::one(); }
'''
        self.assertEqual(L.moved(old, new), [])
        one = '    inline int one() { return 1; }\n'
        self.assertIn('\n' + one + '}', new)
        apart = new.replace('\n' + one, '').replace('inline int v()', 'namespace a_detail {\n' + one + '} // namespace a_detail\n\ninline int v()')
        self.assertEqual(L.moved(old, apart), [])
        self.assertTrue(L.moved(old, apart.replace('return 1;', 'return 5;')))
        for a, b, part in (('return 2;', 'return 3;', 'stands 1 time(s) before and 0 after'), ('"x"', '"y"', '"x"'),
                           ('    int a, b;\n    int c;\n', '    int c;\n    int a, b;\n', 'data members'),
                           ('protected:\n    int h()', '    int h()', 'S'), ('#pragma once', '#pragma once\n#include <x>', 'preprocessor'),
                           ('inline int u() { return a_detail::one(); }\n', '', '`inline int u()'), ('struct S {', 'struct S final {', 'S')):
            self.assertIn(a, new)
            found = L.moved(old, new.replace(a, b))
            self.assertTrue([m for m in found if part in m], (a, found))

    def test_moved_places(self):
        """What a move changes although every declaration keeps its text."""
        f, g, h = ('inline int %s() { return %d; }\n' % (n, i) for i, n in enumerate('fgh'))
        v, w = 'inline int v = 1;\n', 'namespace n_detail {\n    inline int w = 2;\n}\n'
        over, uses, special = 'inline int f(double) { return 5; }\n', 'template<typename T> int k(T x) { return f(x); }\n', 'template<> inline int f<int>(int) { return 7; }\n'
        struct = 'struct S {\n    int f();\nprotected:\n    int h();\n};\n'
        raw = 'inline const char *t = R"(a\n// b\n)";\n'
        for old, new, part in (
                (f + '#define X 1\n' + g + '#undef X\n' + h, f + '#define X 1\n#undef X\n' + g + h, 'over a preprocessor line'),
                (f + '#pragma GCC push_options\n' + g + '#pragma GCC pop_options\n', '#pragma GCC push_options\n' + g + f + '#pragma GCC pop_options\n', 'over a preprocessor line'),
                ('#define X(a) \\\n    a + 1\n' + f, '#define X(a) \\\n    a + 2\n' + f, 'preprocessor lines differ'),
                (v + w, w + v, 'moved against each other'), (over + uses, uses + over, None), (f + over + uses, f + uses + over, 'stand above it'),
                ('template<typename T> int f(T) { return 6; }\n' + special + uses, 'template<typename T> int f(T) { return 6; }\n' + uses + special, 'stand above it'),
                (struct, struct.replace('protected', 'private'), 'access labels'), (raw, raw.replace('// b', '// c'), 'time(s) before'),
                (f + '#include <x>\n' + g, g + '#include <x>\n' + f, None), (f + g + h, h + f + g, None)):
            found = L.moved(old, new)
            self.assertTrue([m for m in found if part in m] if part else not found, (old, new, found))


class Editor(unittest.TestCase):
    def test_editor_settings(self):
        """.vscode/settings.json: the minimap finds the name of every group label of the real headers, and no other line; the
        preview's styles are files that style the tables."""
        s = json.loads((ROOT / '.vscode/settings.json').read_text())
        self.assertIs(s['editor.minimap.showMarkSectionHeaders'], True)
        mark = re.compile(s['editor.minimap.markSectionHeaderRegex'].replace('(?<', '(?P<'), re.M)  # JavaScript's named group
        found = 0
        for path in sorted((ROOT / '02-Data Structures').glob('*.hpp')):
            text = path.read_text()
            names = [m[1] for l in text.splitlines() if (m := L.LABEL.match(l))]
            self.assertEqual([m['label'] for m in mark.finditer(text)], names, path.name)
            found += len(names)
        self.assertGreater(found, 0)
        for style in s['markdown.styles']:
            self.assertIn('.overview th', (ROOT / style).read_text(), style)


class Documents(unittest.TestCase):
    """The tool on a library of one header, in a tree of its own with copies of the tools it calls."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory(prefix='cp-overview-test-')
        r = cls.root = Path(cls.dir.name)
        for f in ('01-Core/01-template.hpp', '01-Core/02-debug.hpp', '98-Team Notebook/05-dependencies.py', *(
                str(p.relative_to(ROOT)) for d, g in (('09-Contest Testing', '*.py'), ('96-Local Testing', '*.py')) for p in (ROOT / d).glob(g))):
            (r / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, r / f)
        d = r / '02-Data Structures'
        (d / 'Docs').mkdir(parents=True)
        (d / '001-box.hpp').write_text(BOX)
        (d / '001-box_lite.hpp').write_text(BOX_LITE)
        (d / '00-index.md').write_text(INDEX)
        cls.doc = d / 'Docs/001-box.md'
        cls.doc.write_text('# 001-box.hpp\n\n' + REST)
        cls.tool = load(r / '96-Local Testing/09-overview.py', 'overview_fixture')
        try:
            cls.tool.index()
        except cls.tool.Problem as e:
            cls.tool = None
            print(f'SKIP: test_fixture: {e}')

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = self.tool.main(list(map(str, args)))
        return code, out.getvalue()

    def rules(self, text):
        self.doc.write_text(text)
        return self.tool.violations(self.doc)

    def test_fixture(self):
        if self.tool is None:
            self.skipTest('no libclang')
        T, doc, header = self.tool, self.doc, self.root / '02-Data Structures/001-box.hpp'
        code, out = self.run_tool('new', header)
        self.assertEqual(code, 0, out)
        for part in ('### Which One to Use', 'Box x', 'x.total()', 'least()', 'twiceGreatestLite()'):
            self.assertIn(part, out)
        (self.root / 'plain.txt').write_text(TEXT)
        code, out = self.run_tool('write', doc, self.root / 'plain.txt')
        self.assertEqual(code, 0, out)
        good = doc.read_text()
        for part in ('<td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td>',
                     '<td class=time>O(log&nbsp;<i>n</i>)&nbsp;amortized<br><span class="more">O(1)</span></td>',
                     '<code>b.size()</code><br><code class="more">int</code>', '<code>least(a)</code><br><code class="more">std::optional&lt;int&gt;</code>',
                     '<th rowspan="6">Box</th>', '<a href="#functions">Functions</a>', 'The library writes `lng` for a whole number with 64 bits.', '<td class=mid>',
                     O.WHICH_NOTE + ' The last column links an example.', ', and `≈` marks a rounded result.', 'The first block makes what the other blocks use.', O.KNOW_NOTE, O.READ_NOTE,
                     'They stand in `001-box_lite.hpp`',
                     '<li>In <code>box_detail</code>: <code>added</code> <span class="more">7</span>, <code>twice</code> <span class="more">9</span></li>'
                     '<li><code>twiceGreatest</code> <span class="more">28</span></li>',
                     'b.total();    // = 15', '- **Amortized:** the average over all calls'):
            self.assertIn(part, good)
        size = re.search(r'<code>b.size\(\)</code>.*', good)[0]
        self.assertIn('<td class=time>O(1)<br>', size)
        self.assertEqual(T.violations(doc), [])
        code, out = self.run_tool('text', doc)
        self.assertEqual(T.rows_of(re.search(r':::functions\n(.*?)\n:::', out, re.S)[1], 'functions')[3].bound, 'Q; O(1)')
        code, _ = self.run_tool('write', doc)
        self.assertEqual((code, doc.read_text()), (0, good), 'written again from its own text')
        code, out = self.run_tool('check', doc)
        self.assertEqual(code, 0, out)
        self.assertIn('9 of 9 results match', out)

        index = self.root / '02-Data Structures/00-index.md'
        for link, found in (('guide', []), ('evidence', ['links it as `[guide](Docs/001-box.md)`'])):
            index.write_text(INDEX.replace('| verified |', f'| verified; [{link}](Docs/001-box.md) |'))
            self.assertEqual([m[-len(found[0]):] if found else m for m in T.violations(doc)], found, link)
        index.write_text(INDEX)

        # each rule, broken alone
        for a, b, part in (
                ('# 001-box.hpp\n', '# 001-box.hpp — Evidence\n', 'the title is the name of the header'),
                ('A box keeps numbers in order.', 'word ' * 101, 'words, more than 100'),
                (' Short versions for typing by hand are under [Lite Forms](#lite-forms).', '', 'the summary ends with'),
                ('### Good to Know', '### Good to Hear', 'the parts are'),
                ('<code>b.total()</code></td><td class=mid>', '<code>Box<int> Good Box</code></td><td class=mid>', '`Box<int> Good Box` in Which One to Use is no C++'),
                ('in order. Short', 'in order.\n\n**Terms:**\n\n- **Prefix:** the first elements.\n\nShort', 'the term Prefix reads the same'),
                ('in order. Short', 'in order.\n\n**Terms:**\n\n- **`lng`:** a number.\n\nShort', 'so it is no term'),
                ('in order. Short', 'in order.\n\n**Terms:**\n\n- **Lid:** what you close a box with.\n\nShort', 'the term Lid says what the word means, without "you"'),
                ('in order. Short', 'in order.\n\n**Terms:**\n\n- **Lid:** it closes a box.\n- **Box:** it holds numbers.\n\nShort', 'the term Lid uses the term Box'),
                (O.KNOW_NOTE, 'Read all of it.', 'not what the tool writes'),
                ('**Empty list:** `least`', '**Empty list:** beside [`Boxes`](001-box.md), `least`', 'a link names `Boxes`, which 001-box.hpp does not hold'),
                ('- ***n*:** the number of values', '- ***n*:** the number of values\n- ***m*:** nothing', 'names m, which the table does not hold'),
                ('- ***n*:** the number of values', '- ***m*:** nothing', 'lacks n'),
                ('- ***n*:** the number of values', '- *n* is the number of values', 'a name in bold with its meaning'),
                ('**Symbols in the Last Column:**', 'Some text.\n\n**Symbols in the Last Column:**', 'stand only the lists'),
                ('// The word `typename` starts the name of a type.', '// The word `typename` starts the name', 'full sentences'),
                ('// The word `typename` starts the name of a type.', '// One line.\n// Another line.', 'one or two lines'),
                ('How many numbers the box holds', '`none(x)`: nothing', 'which the struct does not have'),
                ('**Empty list:**', '**What an empty list gives:**', 'bold topic'),
                ('- **Empty list:** `least` gives `nullopt` for it.', '- **Empty:** x.\n' * 9, 'more than eight'),
                ('gives `nullopt` for it.', 'gives `nullopt` for it; so check.', 'semicolon'),
                ('gives `nullopt` for it.', 'gives ' + 'very ' * 25 + 'much.', 'more than 25'),
                ('// Add a number.\n', '', 'starts with its note'),
                ('// Add a number.', '// add a number', 'full sentences'),
                ('Box empty;\n', 'Box empty;' + '\nb.size();' * 25 + '\n', 'more than 30'),
                ('b.add(9);', 'b.add(9); // adds', 'only a result'),
                ('b.add(9);', 'b.items.push_back(9);', 'no example calls `add`'),
                ('#### Functions', '#### Others', 'the examples stand under'),
                ('Puts <code>x</code> into the box', 'Puts <code>x</code> into the box.', 'full stop'),
                ('Puts <code>x</code> into the box', 'P' * 89, '89 characters'),
                ('Puts <code>x</code> into the box', 'puts it', 'starts with a capital'),
                ('Puts <code>x</code> into the box', 'The same as above', 'points at another row'),
                ('How many numbers the box holds', 'All numbers added up', 'starts with "Use it"'),
                ('<span class="more">28</span>', '<span class="more">29</span>', 'old line numbers'),
                ('<th rowspan="6">Box</th>', '<th rowspan="6">Boxes</th>', 'not what the tool writes'),
                ('b.size()</code><br>', 'b.length()</code><br>', 'no public `Box::length`'),
                ('b.size()</code><br>', 'b.size(1)</code><br>', '1 argument(s)'),
                ('<a href="#box">Box</a>', '<a href="#boxes">Boxes</a>', 'links `Boxes`')):
            self.assertIn(a, good)
            found = self.rules(good.replace(a, b, 1))
            self.assertTrue([m for m in found if part in m], (a, b, found))
        row = re.search(r'<tr[^>]*><td><code>b.add\(x\)</code>.*\n', good)[0]
        inside = good.replace(row, '').replace('rowspan="6"', 'rowspan="5"').replace('A box with the numbers of <code>a</code>', 'A box with the numbers of <code>a</code><br><code>add(x)</code>: puts <code>x</code> into it')
        found = self.rules(inside)
        self.assertFalse([m for m in found if '`Box::add`' in m], ('a line of the row of a struct describes its function', found))
        row = re.search(r'<tr[^>]*><td><code>b.total\(\)</code>.*\n', good)[0]
        found = self.rules(good.replace(row, '').replace('rowspan="6"', 'rowspan="5"'))
        self.assertTrue([m for m in found if 'no row for `Box::total`' in m], found)

        # the finished page against the header, and one word against another document
        table = re.search(r'(?s)### Functions\n.*?### Lite Forms', good)[0]
        box = re.search(r'(?s)(<tr[^>]*><th rowspan="6">Box</th>.*?)(<tr[^>]*><th rowspan="2">Functions</th>.*?)(</table>)', table)
        found = self.rules(good.replace(box[0], box[2] + box[1] + box[3]))
        self.assertTrue([m for m in found if 'the function table shows `Box` below `least`, unlike the header' in m], found)
        found = self.rules(good.replace(box[0], box[0].replace('<th rowspan="2">Functions</th>', '<th rowspan="2">Box</th>')))
        self.assertTrue([m for m in found if 'the group Box stands in 2 places of the table under Functions' in m], found)
        lists = re.search(r'(?s)### Copying by Hand.*', good)[0]
        row = next(l for l in lists.split('\n') if '<ol>' in l and '<code>least</code>' in l.split('<ol>')[0])
        found = self.rules(good.replace(row + '\n', ''))
        self.assertTrue([m for m in found if 'the copy list has no row for least' in m], found)
        other = doc.with_name('009-lid.md')
        term = 'in order.\n\n**Terms:**\n\n- **Lid:** the top of a box.\n\nShort'
        other.write_text(good.replace('in order. Short', term.replace('the top', 'a part')))
        T.told.cache_clear() if hasattr(T.told, 'cache_clear') else None
        found = self.rules(good.replace('in order. Short', term))
        self.assertTrue([m for m in found if 'the term Lid reads otherwise in 02-Data Structures/Docs/009-lid.md' in m], found)
        other.unlink()
        T.told.cache_clear() if hasattr(T.told, 'cache_clear') else None

        # the checks that compile
        doc.write_text(good.replace('// = 15', '// = 16').replace('≈ 0.857', '≈ 0.958'))
        code, out = self.run_tool('check', doc)
        self.assertIn('b.total() gives 15, the document says 16', out)
        self.assertIn('the document says about 0.958', out)
        doc.write_text(good.replace('// Find the smallest number and twice', 'int c = b.none();\n// Find the smallest number and twice'))
        self.assertIn('the examples do not compile', self.run_tool('check', doc)[1])
        pieces = [('02-Data Structures/001-box.hpp', q) for q in ('box_detail::twice', 'twiceGreatest')]
        self.assertIn('added', T.copy_error('twiceGreatest', pieces[0][0], pieces, str(self.root)) or '')

        # an edit above shifts the lines, and a changed body makes its row stale
        doc.write_text(good)
        header.write_text(BOX.replace('// S: O(n', '// N: a note\n// S: O(n').replace('0LL', '0'))
        self.assertTrue([m for m in T.violations(doc) if 'old line numbers' in m])
        with mock.patch.object(T, 'index', side_effect=AssertionError('no libclang')):
            code, out = self.run_tool('lines')
        self.assertEqual((code, out.strip()), (0, 'renumbered 02-Data Structures/Docs/001-box.md'))
        doc.write_text(good)
        with mock.patch.object(T, 'ROOT', self.root / 'elsewhere'):
            self.assertEqual(self.run_tool('lines', self.root)[1].strip(), out.strip(), 'the documents of another checkout')
        self.assertIn('<code>twiceGreatest</code> <span class="more">29</span>', doc.read_text())
        out = self.run_tool('check', doc)[1]
        self.assertIn('`b.total()` changed since its row was written', out)
        self.assertNotIn('`least(a)` changed', out)
        self.assertIn('no row calls none', self.run_tool('confirm', doc, 'total', 'none')[1])
        self.assertIn('`b.total()` changed', self.run_tool('check', doc)[1], 'nothing confirmed beside a wrong name')
        self.assertEqual(self.run_tool('confirm', doc, 'b.total()')[0], 0, 'a name as the message prints it')
        self.assertNotIn('`b.total()` changed', self.run_tool('check', doc)[1])
        self.assertEqual(self.run_tool('confirm', doc)[0], 0)
        self.assertEqual(self.run_tool('check', doc)[0], 0)
        header.write_text(BOX)
        doc.write_text(good)

        # a document without an Overview, a wrong commit, a Lite table without a Lite file
        doc.write_text('# 001-box.hpp\n\n' + REST)
        for command in ('text', 'write', 'confirm'):
            self.assertIn('has no `## Overview`', self.run_tool(command, doc)[1], command)
        doc.write_text(good)
        lite = header.with_name('001-box_lite.hpp')
        lite.unlink()
        self.assertIn('no 02-Data Structures/001-box_lite.hpp', self.run_tool('write', doc, self.root / 'plain.txt')[1])
        lite.write_text(BOX_LITE)

        # a helper added below another header's copy list
        other = header.with_name('002-pair.hpp')
        other.write_text(PAIR)
        paired = doc.with_name('002-pair.md')
        paired.write_text('# 002-pair.hpp\n\n' + REST)
        (self.root / 'pair.txt').write_text(PAIR_TEXT)
        forget = lambda: [f.cache_clear() for f in vars(T).values() if hasattr(f, 'cache_clear')]  # each session's run starts anew
        forget()
        code, out = self.run_tool('write', paired, self.root / 'pair.txt')
        self.assertEqual(code, 0, out)
        self.assertIn('001-box.hpp</code></a>', paired.read_text())
        self.assertNotIn('002-pair', self.run_tool('check', doc)[1])
        header.write_text(BOX.replace(*HELPED))
        forget()
        self.assertIn('002-pair.md: the copy list is not what grab finds', self.run_tool('check', doc)[1])
        self.assertNotIn('002-pair', self.run_tool('check', self.root)[1].split('001-box.md: 9 of')[0])
        kept = doc.read_text()  # a header not converted, with a document or without one: the lists that cite it alone
        doc.write_text('# 001-box.hpp\n\n' + REST)
        code, out = self.run_tool('check', header)
        self.assertEqual((code, out.strip().count('\n')), (1, 0), out)
        self.assertIn('002-pair.md: the copy list is not what grab finds', out)
        header.write_text(BOX)
        forget()
        self.assertEqual(self.run_tool('check', header)[1].strip().split('\n')[-1], 'PASS: 0 document(s), the copy lists of 1 more')
        doc.unlink()
        self.assertEqual(self.run_tool('check', header)[0], 0)
        doc.write_text(kept)
        header.write_text(BOX)
        other.unlink()
        paired.unlink()
        forget()

        # the one-pass test
        planted = self.root / 'planted.json'
        planted.write_text(json.dumps([['A box keeps numbers in order.', 'A box keeps numbers in florp.']]))
        there = self.root / 'reader'
        self.assertEqual(self.run_tool('read', 'cut', doc, there, planted)[0], 0)
        first = self.run_tool('read', 'next', there)[1]
        self.assertIn('florp', first)
        self.assertNotIn('Add up many numbers', first)
        with mock.patch('sys.stdin', io.StringIO('nothing')):
            self.assertIn('No answer yet for [1]', self.run_tool('read', 'next', there)[1])
        self.assertIn('Read all parts first', self.run_tool('read', 'page', there)[1])
        with mock.patch('sys.stdin', io.StringIO('(1) CLEAR: it keeps numbers')):
            self.assertIn('Add up many numbers | b.total() | Box', self.run_tool('read', 'next', there)[1])
        self.assertIn('(1) CLEAR: it keeps numbers', (there / 'answers.md').read_text())
        again = self.root / 'again'
        same = self.root / 'same'
        self.assertEqual(self.run_tool('read', 'cut', doc, there)[0], 0)
        self.assertEqual(self.run_tool('read', 'again', doc, again, there, planted)[0], 0)
        parts = json.loads((again / 'parts.json').read_text())
        self.assertEqual([p['items'] for p in parts], [1])
        self.assertRegex(parts[0]['text'], r'(?m)^\(1\) .*florp')
        self.assertEqual(self.run_tool('read', 'again', doc, same, there)[0], 0)
        self.assertEqual(json.loads((same / 'parts.json').read_text()), [])

    def test_reference(self):
        if self.tool is None:
            self.skipTest('no libclang')
        T = self.tool
        good = '# 001-box.hpp\n\n' + REST
        with mock.patch.object(T, 'rule_violations', return_value=[]):
            self.assertEqual(self.rules(good), [])
            for a, b, part in (
                    ('## Sources', '## Provenance', 'the sections are'), ('### Scope\n', '### Range\n', '`### Scope` is the first'),
                    ('### Scope', 'Text.\n\n### Scope', 'text stands under Contracts'),
                    ('- **Input:** any list.\n- **Result:** the numbers in order.', '- **Result:** the numbers in order.\n- **Input:** any list.', 'stand once each'),
                    ('### Violated Preconditions\n', '### Rules\n', 'is the last rule of the whole header'),
                    ('### Violated Preconditions\n', '### Violated Preconditions\n\nNone.\n\n### Rules\n', 'is the last rule of the whole header'),
                    ('- **Input:** any list.\n- **Result:**', '- **Methods:**', 'a struct with **Methods** has an **Input**'),
                    ('- **Input:** any list.', '- **Domain:** any list.', 'each item starts with'), ('- **Input:** any list.', 'Any list.', 'each item starts with'),
                    ('### twiceGreatest, least\n', '### Printing\n\nx\n\n### least\n', 'Contracts holds the rules'),
                    ('any list.', 'word ' * 101, 'more than 100'), ('| Operation | Test | Oracle |', '| Operation | Check | Oracle |', 'holds one table'),
                    ('## Limits and Handoffs\n\nNone.', '## Limits and Handoffs\n\nNothing is open.', 'or the word `None.`'), ('- 2026-12-01: written.', '- written.', 'starts with its date'),
                    ('- 2026-12-01: written.', '- 2026-12-31: written.', 'oldest date')):
                self.assertIn(a, good)
                found = self.rules(good.replace(a, b, 1))
                self.assertTrue([m for m in found if part in m], (a, found))
            swapped = good.replace('### Box\n', '### X\n').replace('### twiceGreatest, least\n', '### Box\n').replace('### X\n', '### twiceGreatest, least\n')
            self.assertTrue([m for m in self.rules(swapped) if 'order of the header' in m])
            marks = good.replace('## Sources', '## Benchmarks\n\n### Is it fast?\n\nYes.\n\n## Sources')
            self.assertTrue([m for m in self.rules(marks) if 'Conclusion' in m])
            self.assertEqual(self.rules(marks.replace('Yes.', '**Conclusion:** yes.')), [])


if __name__ == '__main__':
    args = _00_tool_tests.parser(__doc__, random=False).parse_args()  # every mode runs every test
    cases = [c for c in list(globals().values()) if isinstance(c, type) and issubclass(c, unittest.TestCase)]
    raise SystemExit(_00_tool_tests.run(_00_tool_tests.tests(cases, args.k), args.k))
