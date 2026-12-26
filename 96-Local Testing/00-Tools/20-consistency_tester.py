#!/usr/bin/env python3
"""Checks for 96-Local Testing/03-consistency.py: the comment rules on a converted header (03-cpp.md, Comments and Complexity Comments), the
header rules of every library header (03-cpp.md, API Contracts, Access; Lite Forms; 01-principles.md, Profiles), the Python 3.10 floor, the
home-path rule and the output of a whole run.

Every mode runs every test: a small fixture header with its evidence document in a temporary directory goes through `03-consistency.py --comments`,
once as written and once per planted fault; fixture headers placed in folders named like the library's (01-Core, 02-Data Structures, ...) and Python
files in 08-Python go through `--braces`; the whole validator runs once on this checkout. Oracle: the fixture and each fault are written by hand from
the rule text, with the message the validator must print; the run's Markdown count is git's own list of the files it tracks or would track.

Feature map:
the three shapes (complexity line, contract line, data line), the tag `// guard`, the namespace closer, a comment inside a nested type, `//` and
`/*` inside a string literal, a digit separator before a tag -> test_clean;
contract line: label order, a label twice, a clause without a label, a sentence -> test_contract;
notation of contract and data lines: implicit product, `^-`, an operator without spaces, a full stop -> test_notation;
120 characters for every line, complexity lines included -> test_length;
position: a blank line, a closing brace or a preprocessor line below, two lines above one declaration, a data line below a complexity line, a
trailing comment that is no tag, a comment in a function body and in the lambda that builds a table, a block comment above a declaration, in a
body and trailing -> test_position;
data line: a name the next line does not declare or holds only as a parameter, a clause that is no equation, the prefix form `NAME_*` -> test_data;
complexity line: `, ` between components, a function without parentheses, the removed tag `[as name]`, a reference mixed with a bound
-> test_complexity;
reference `X: as name`: an unknown name, a name whose line lacks the component, a name whose component is itself a reference -> test_reference;
no date, package id or file name in a comment -> test_names;
a group label at file scope, in a struct and in a module, one of another shape, one in a body -> test_labels; --layout: the rules of
_00_layout.py on a header, none on an aggregate (25-overview_tester.py tests the rules) -> test_layout; LAYOUT_PENDING holds converted headers
with groups alone, and the validator holds every other one to the layout and its document -> test_layout_pending;
`### Internals` of the evidence document: missing while the header has tags, a tag without its Guard item or with two, a Guard item on an untagged
statement or on two tagged lines, an item without a note, a statement and a name the header does not hold -> test_internals; a Lite form's
tags against the items of its header's document that name a `...Lite` declaration, the others left to the header -> test_internals_lite;
one order of methods in the structs of a folder, and none across folders -> test_layout_methods;
a header outside CONVERTED under `--braces` keeps the cap and is not held to the shapes -> test_unconverted;
a module (`#`, 04-python.md): the shapes, tag and Internals of a header, with a comment mark inside a string literal, a decorator and a nested
function; docstrings of a module, class and function, a trailing note, a comment in a body, a sentence, a data line naming another name, a
namespace closer, an unknown reference and 121 characters rejected; `--braces` holds none of it to a module outside CONVERTED -> test_module;
01-template.hpp: its motto line alone, any other comment rejected, a well-formed complexity line included -> test_template;
access labels: a clean struct with helpers, friend declarations, defaults `= {}`, a requires-clause and a nested struct with its own `protected:`;
`public:`, `private:`, a second `protected:`, no blank line or two before it, another indentation, a field, a constant, an alias, a nested type, a
constructor, a destructor, an operator, a conversion, a protocol name, a hidden friend `debugView` or operator defined under it -> test_access;
profile: intrinsics, `asm`, target pragma and both attribute spellings, /dev/urandom, getrandom, mmap, POSIX headers in a contest header, a mini and a
Lite form; the same in a Core full header, comments and longer names allowed; a mini's includes; an aggregate including a Lite form -> test_profile;
template keyword: `class` first, after a comma, on a later line, before a pack, for a template template parameter and inside one, in a header and
a tester; `enum class`, a comment and a string literal pass -> test_keyword;
Lite form: no header beside it, an include beside 01-template.hpp, a struct and a function without the suffix, operators allowed; Debug Lite
(01-Core/02-debug_lite.hpp) with debug's macro, struct and function names and unistd.h for isatty, still held to the profile, its includes and
its header beside it; a type two Lite forms of a folder share, alike or differing in a space, a token or its template head,
and a differing type in another folder -> test_lite;
Lite names: the full type's fields, the monoid's fields beside a stored m, n(N), a parameter the full constructor passes to the field, a
delegating constructor, a field over two lines, a bit-field and a base's field pass; a renamed field, the monoid's fields without m, and a
parameter named neither as its field nor as the full constructor's for that field (in braces, through std::move, after noexcept(...)) fail; a
full type holding a struct of its include closure (through a template default too) and a form without a full type check constructors only; an
unclosed parameter list raises nothing; a public member or free function with the full one's parameter names passes, a renamed one of the same
count fails, and another count or a protected helper is not compared -> test_lite_names;
Python 3.10: `match` allowed, `type` aliases and `except*` rejected in 08-Python and 09-Contest Testing, not checked elsewhere, no C++ rule on a .py
file -> test_python;
a whole run: errors and skill_reattach first, the reported lists as counts, `--lists` printing them in full, the Markdown files exactly those git
tracks or would track, the exit code -> test_run; a manifest nothing can read reported, the run stopped -> test_bad_manifest;
source keys (`--sources`): a kind other than contest or reference, a planned row with only reference keys, an unknown key or none, and
the passing forms (a contest key among references or with a detail, a legacy path, another status), a link alone failing ->
test_sources. --rows: a status cell with a wrong status word, only `missing:`, an unknown key, a legacy: path git does not
track (missing or outside the tree), a repeated operation and a repeated constructor, and the passing forms (a type head
beside its ctor, a tracked legacy: path with a range and a detail, `A as B and C`) -> test_rows. --backlog: a backlog header's or module's prefix reused by another row of its folder -> test_backlog_prefix.
--aggregates: a Basic header missing from 998-basic.hpp, an Advanced one in it, a header missing from 999-all.hpp, an aggregate,
a Lite form and a repeated include in either, a planned row without a file -> test_aggregates. --inventory: topics without
a table, a row before its table head, Core's Basic cell -> test_inventory_shape. --row-of: a Lite form, C++ or Python,
counts against its header's or module's row -> test_row_of. --home: /home/<name> starting a token, after a flag (-I, -isystem),
'=', ':', '(' or file:// flagged; a URL with a host, '~/home/', a relative a/home/b, /home/ alone and /homework not
-> test_home. --links: a fragment naming a GitHub heading id (inline code, link text, a repeated heading's -1) passes, one
naming a second repeat, a heading inside a code fence or none of the target's fails, a missing file fails once, a code span, an
external URL and a fragment into a non-Markdown file are not checked, the links of HTML tables are -> test_links.
_00_documents.py, the documents that are no header's (02-structure.md, Other Documents), on one clean document of each kind and one fault at a
time: the clean ones -> test_clean; the kind of a path -> test_kind; opening: missing, too long, a long sentence, the average, a semicolon, a date
or package -> test_opening; pages: the voice of the whole page, a decision in the text, the last sections -> test_page; labels and items over 100
words -> test_items; sections, columns, Conclusion, Limits and History of a tool document -> test_tool; folder notes -> test_notes; source lists ->
test_sources; inventories and legacy indexes -> test_lists; facts an older text held more often -> test_lost; DOCUMENTS_PENDING and every document
off it in the real library -> test_real.
"""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()
import _00_documents as DOCS  # noqa: E402
import _00_tool_tests  # noqa: E402

VALIDATOR = Path(__file__).resolve().parents[1] / '03-consistency.py'
FIXTURE = r'''#pragma once
#include <cstdint>
namespace fx_detail {
    // D: r < 2 * m; R: r mod m
    constexpr unsigned least(unsigned r, unsigned m) { return r < m ? r : r - m; }
    // TABLE[i] = i^2 for i < 4
    inline constexpr unsigned TABLE[4] = {0, 1, 4, 9};
    // POW_* = the least exponent of each form; POW_B = the second
    inline constexpr int POW_A = 3, POW_B = 4;
    inline constexpr auto CUBES = [] {
        std::array<unsigned, 4> r{};
        for (unsigned i = 0; i < 4; ++i) { r[i] = i * i * i; }
        return r;}();
    // T: O(log(m)); M: O(1)
    // D: m odd; R: m^(-1) mod 2^32; N: 0 when m is even
    constexpr unsigned tryInv(unsigned m) {
        unsigned x = m, big = 1'000;
        for (int i = 0; i < 4; ++i) { x *= 2 - m * x; } // guard
        if (m > big) { x += 0; } // guard
        return m % 2 ? x : 0;}
    // T: as tryInv; M: O(1)
    constexpr unsigned inv(unsigned m) { return tryInv(m); }
    inline const char *URL = "x://y"; // guard
    // S: O(1); Q: O(1); M: O(1)
    struct Box {
        // n = the value, below 2^31
        unsigned n = 0;
        struct Pair {
            // a, b = the two halves of n
            unsigned a, b;
        };
        // R: n; E: n = 0
        constexpr unsigned take() { unsigned r = n; n = 0; return r; }
    };
} // namespace fx_detail
'''
DOC = '''# fx

## Contracts

### Internals

- `fx_detail::tryInv`: Newton's iteration from the low bits.
  - `unsigned x = m, big`: three bits are correct at the start.
  - Guard, `for (int i = 0; i < 4; ++i)`: one chain of steps.
  - Guard, `if (m > big)`: kept for the tester.
- `URL`:
  - Guard, `inline const char *URL`: kept for the tester.

## History
'''


class Comments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory(prefix='cp-consistency-tester-')
        cls.path, cls.doc = Path(cls.dir.name) / 'fx.hpp', Path(cls.dir.name) / 'Docs/fx.md'
        cls.doc.parent.mkdir()

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def check(self, text, flag='--comments', doc=DOC):
        self.path.write_text(text)
        self.doc.write_text(doc)
        r = subprocess.run([sys.executable, str(VALIDATOR), flag, str(self.path)], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def rejects(self, old, new, message):
        """The fixture with its one occurrence of old replaced by new fails with exactly one violation, which holds message."""
        self.assertEqual(FIXTURE.count(old), 1, old)
        code, out = self.check(FIXTURE.replace(old, new))
        self.assertEqual((code, len(out.strip().split('\n'))), (1, 1), f'{new!r}: {out}')
        self.assertIn(message, out, new)

    def test_clean(self):
        self.assertEqual(self.check(FIXTURE)[0], 0, self.check(FIXTURE)[1])
        self.assertEqual(self.check(FIXTURE.replace('"x://y"', '"x:/*y*/"'))[0], 0, 'a block comment inside a string literal is none')

    def test_contract(self):
        for new in ('R: r mod m; D: r < 2 * m', 'D: r < 2 * m; D: m > 0', 'D: r < 2 * m; one subtraction'):
            self.rejects('D: r < 2 * m; R: r mod m', new, 'a contract line is')
        self.rejects('D: r < 2 * m; R: r mod m', 'reduces r once', 'neither a complexity line')

    def test_notation(self):
        for new, shown in (('D: r < 2 m; R: r mod m', '`2 m`'), ('D: r < 2 * m; R: r * m^-1', '`^-`'), ('D: r < 2*m; R: r mod m', '`2*m`'),
                           ('D: r < 2 * m; R: r mod m.', '`.`')):
            self.rejects('D: r < 2 * m; R: r mod m', new, f'Comment shape: {self.path}:4: {shown}')
        self.rejects('TABLE[i] = i^2 for i < 4', 'TABLE[i] = i^2 for 4 i', '`4 i`')

    def test_length(self):
        long = 'D: r < 2 * m; R: r mod m, ' + 'and ' * 21 + 'so forth'
        self.assertEqual(len(long), 118, long)
        self.rejects('D: r < 2 * m; R: r mod m', long, 'Comment length')
        self.assertEqual(self.check(FIXTURE.replace('D: r < 2 * m; R: r mod m', long[:-1]))[0], 0)
        self.rejects('T: O(log(m)); M: O(1)', 'T: O(log(m)) for ' + 'm ' * 50 + 'odd; M: O(1)', 'Comment length')

    def test_line(self):
        """A code line holds at most 135 characters without its indentation; a preprocessor line is exempt."""
        old = 'constexpr unsigned take() { unsigned r = n; n = 0; return r; }'
        fit = old.replace('n = 0;', 'n = ' + '0' * (136 - len(old)) + ';')
        self.assertEqual(len(fit), 135)
        self.assertEqual(self.check(FIXTURE.replace(old, fit))[0], 0, 'indentation is not counted')
        self.rejects(old, fit.replace('n = 0', 'n = 00'), 'Line length')
        first = FIXTURE.split('\n', 1)
        self.assertEqual(self.check(first[0] + '\n#define FX_LONG ' + 'x' * 140 + '\n' + first[1])[0], 0, 'a preprocessor line is exempt')

    def test_continuation(self):
        """A continuation of a statement (before an operator, after a comma, an assignment or an open parenthesis) counts from the indentation of the
        statement's first line; a list of values wrapped over several lines, in each of its forms, counts each line from its own."""
        old = "        unsigned x = m, big = 1'000;"
        head = "        unsigned x = m, big = 1'000, wide = m + big"
        for start, pad in (('^ ', 11), ('+ ', 21), ('< ', 11), ('>= ', 11), ('<=> ', 11)):  # under the first operand; anywhere further right
            fit = head + '\n' + ' ' * (8 + pad) + start + 'm' * (134 - len(start) - pad) + ';'
            self.assertEqual(self.check(FIXTURE.replace(old, fit))[0], 0, 'a continuation of 135 characters from its statement')
            self.rejects(old, fit.replace('m;', 'mm;'), 'Line length')
        comma = head + ',\n' + ' ' * 17 + 'last = ' + 'm' * 118 + ';'
        self.assertEqual(self.check(FIXTURE.replace(old, comma))[0], 0)
        self.rejects(old, comma.replace('m;', 'mm;'), 'Line length')
        table = 'inline constexpr unsigned TABLE[4] = {0, 1, 4, 9};'
        rows = 'inline constexpr unsigned TABLE[4] = {0, 1,\n' + ' ' * 42 + '4, ' + '0' * 129 + '9};'
        self.assertEqual(self.check(FIXTURE.replace(table, rows))[0], 0, 'a line of a wrapped list counts from its own indentation')
        for first, tail in (("        unsigned x = m, big = 1'000, wide =", ';'), ("        unsigned x = m, big = 1'000, wide = least(", ', m);')):
            broken = first + '\n' + ' ' * 12 + 'm' * (131 - len(tail)) + tail  # a break after an assignment or an open parenthesis continues the statement
            self.assertEqual(self.check(FIXTURE.replace(old, broken))[0], 0, first)
            self.rejects(old, broken.replace('mm', 'mmm', 1), 'Line length')
        for first, prefix, tail in (("        unsigned wide = least({0, 1,", '4, ', '}, m);'),  # a list passed as an argument
                                    ("        std::array<unsigned, 4> wide{0, 1,", '4, ', '};'),  # a list attached to its name
                                    ("        unsigned wide[2][2] = {{0, 1},", '{4, ', '}};'),  # a nested list, its first line closing a brace
                                    ("        for (unsigned p : {0, 1,", '4, ', '}) { x += p; }'),  # a list looped over
                                    ("        unsigned wide[least(4, 5)] = {", '4, ', '};')):  # the brace ends its line, parentheses before it
            last = prefix + '0' * (135 - len(prefix) - len(tail)) + tail
            self.assertEqual(self.check(FIXTURE.replace(old, old + '\n' + first + '\n' + ' ' * 40 + last))[0], 0, first)
            self.rejects(old, old + '\n' + first + '\n' + ' ' * 40 + last.replace('00', '000', 1), 'Line length')

    def test_position(self):
        above = 'a comment stands directly above'
        self.rejects('R: r mod m\n', 'R: r mod m\n\n', above)
        self.rejects('R: r mod m\n', 'R: r mod m\n    // E: nothing\n', above)
        self.rejects('M: O(1)\n    // D: m odd; R: m^(-1) mod 2^32; N: 0 when m is even\n', 'M: O(1)\n    // tryInv = the inverse\n', above)
        self.rejects('return r < m ? r : r - m; }', 'return r < m ? r : r - m; } // one subtraction', 'the only trailing comment')
        self.rejects('        unsigned x = m,', '        // x = the inverse so far\n        unsigned x = m,', 'a function body holds no comment')
        self.rejects('        std::array', '        // r = the cubes\n        std::array', 'a function body holds no comment')
        take = '        constexpr unsigned take() { unsigned r = n; n = 0; return r; }\n'
        self.rejects('        // R: n; E: n = 0\n' + take, take + '        // R: n; E: n = 0\n', above)
        least = '    constexpr unsigned least(unsigned r, unsigned m) { return r < m ? r : r - m; }\n'
        self.rejects('R: r mod m\n' + least, 'R: r mod m\n#ifdef __AVX2__\n' + least + '#endif\n', above)
        for old, new in (('    inline constexpr unsigned TABLE[4]', '    /* TABLE holds squares, measured 2026-12-04 */\n    inline constexpr unsigned TABLE[4]'),
                         ('        unsigned x = m,', '        /* why */ unsigned x = m,'), ('return r < m ? r : r - m; }', 'return r < m ? r : r - m; } /* one subtraction */')):
            self.rejects(old, new, 'a block comment')

    def test_data(self):
        self.rejects('TABLE[i] = i^2', 'TABLES[i] = i^2', 'does not declare `TABLES`')
        self.rejects('POW_* = the least', 'POWER_* = the least', 'does not declare `POWER_`')
        self.rejects('        unsigned n = 0;\n        struct Pair', '        unsigned n_ = 0; constexpr unsigned twice(unsigned n) { return 2 * n; }\n        struct Pair', 'does not declare `n`')
        self.rejects('; POW_B = the second', '; the second is larger', 'neither a complexity line')

    def test_complexity(self):
        for new in ('T: O(log(m)), M: O(1)', 'T: O(log m); M: O(1)', 'T: O(2m); M: O(1)', 'T: O(log(m)) [as inv]; M: O(1)', 'T: O(1) or O(log(m)); M: O(1)'):
            self.rejects('T: O(log(m)); M: O(1)', new, 'Complexity comment')
        self.rejects('T: as tryInv; M: O(1)', 'T: as tryInv, O(1); M: O(1)', 'Complexity comment')

    def test_reference(self):
        missing = 'names no declaration whose complexity line'
        self.rejects('T: as tryInv; M: O(1)', 'T: as tryRoot; M: O(1)', missing)
        self.rejects('T: as tryInv; M: O(1)', 'T: as tryInv; U: as tryInv', missing)
        self.rejects('S: O(1); Q: O(1); M: O(1)', 'S: as inv; Q: O(1); M: O(1)', missing)
        self.rejects('S: O(1); Q: O(1); M: O(1)', 'S: O(1); Q: as inv; M: O(1)', missing)
        self.assertEqual(self.check(FIXTURE.replace('S: O(1); Q: O(1); M: O(1)', 'S: O(1); Q: as tryInv; M: as inv'))[0], 1)
        self.assertEqual(self.check(FIXTURE.replace('S: O(1); Q: O(1); M: O(1)', 'S: O(1); Q: O(1); M: as tryInv'))[0], 0)

    def test_internals_lite(self):
        lite = self.path.with_name('fx_lite.hpp')
        form = '#pragma once\n\nstruct FxLite {\n    int n = 0;\n\n    void pop() {\n        if (n > 0) { --n; } // guard\n        n += 0;}\n};\n'
        both = DOC.replace('- `URL`:', '- `FxLite::pop`: pops one.\n  - Guard, `if (n > 0)`: stops at zero.\n- `URL`:')
        def run(doc):
            lite.write_text(form)
            self.doc.write_text(doc)
            r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(lite)], capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        try:
            self.assertEqual(run(both)[0], 0, 'the header\'s items are not the form\'s: ' + run(both)[1])
            self.assertEqual(self.check(FIXTURE, doc=both)[0], 0, 'the form\'s items are not the header\'s')
            code, out = run(DOC)
            self.assertEqual(code, 1, out)
            self.assertIn('this `// guard` has no Guard item', out)
            code, out = run(both.replace('`FxLite::pop`', '`FxLite::push`'))
            self.assertIn('declares no `push`', out)
        finally:
            lite.unlink()

    def test_names(self):
        for new in ('R: r mod m, since 2026-12-04', 'R: r mod m, as C03 measured', 'R: r mod m, see 07-modint.md'):
            self.rejects('R: r mod m', new, 'Comment reference')

    def test_internals(self):
        for doc, message in ((DOC.replace('### Internals', '### Notes'), 'is missing'),
                             (DOC.replace('  - Guard, `if (m > big)`: kept for the tester.\n', ''), f'{self.path}:19: this `// guard` has no Guard item'),
                             (DOC.replace('  - `unsigned x', '  - Guard, `unsigned x'), 'the Guard item `unsigned x = m, big` is on no line'),
                             (DOC.replace('  - Guard, `if (m > big)`: kept', '  - Guard, `if (m > big)`: kept twice.\n  - Guard, `if (m > big)`: kept'), f'{self.path}:19: this `// guard` has 2 Guard items'),
                             (DOC.replace('`if (m > big)`: kept for the tester.', '`if (m > big)`:'), 'the item `if (m > big)` has no note after its colon'),
                             (DOC.replace('`unsigned x = m, big`: three bits are correct at the start.', '`unsigned x = m, big`: '), 'the item `unsigned x = m, big` has no note'),
                             (DOC.replace('unsigned x = m, big', 'unsigned y = m'), 'holds no statement `unsigned y = m`'),
                             (DOC.replace('fx_detail::tryInv', 'fx_detail::tryInverse'), 'declares no `tryInverse`')):
            code, out = self.check(FIXTURE, doc=doc)
            self.assertEqual((code, len(out.strip().split('\n'))), (1, 1), out)
            self.assertIn(message, out)
        code, out = self.check(FIXTURE.replace('if (m > big) { x += 0; } // guard', 'for (int i = 0; i < 4; ++i) { x += 0; } // guard'),
                               doc=DOC.replace('  - Guard, `if (m > big)`: kept for the tester.\n', ''))
        self.assertEqual((code, out.count('\n')), (1, 1), 'three tags and two Guard items: ' + out)
        self.assertIn('the Guard item `for (int i = 0; i < 4; ++i)` is on 2 lines', out)
        twin = FIXTURE.replace('constexpr unsigned inv(unsigned m) { return tryInv(m); }', 'constexpr unsigned inv(unsigned m) {\n'
                               "        unsigned x = 0, big = 1'000;\n        if (m > big) { x += 0; } // guard\n        return tryInv(m) + x;}")
        item = '- `fx_detail::inv`:\n  - Guard, `if (m > big)`: kept for the tester.\n'
        self.assertEqual(self.check(twin, doc=DOC.replace('- `URL`:', item + '- `URL`:'))[0], 0, 'identical guards in two functions, one item each')
        code, out = self.check(twin, doc=DOC)
        self.assertEqual((code, out.count('this `// guard` has 1 Guard item')), (1, 2), 'two identical guards share one item: ' + out)
        self.doc.unlink()
        self.path.write_text(FIXTURE)
        r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(self.path)], capture_output=True, text=True)
        self.assertIn('is missing', r.stdout)
        self.path.write_text(FIXTURE.replace(' // guard', ''))
        r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(self.path)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, 'a header without tags needs no section: ' + r.stdout)

    MODULE = '''import math

# T: O(log(n)); M: O(1)
# D: n >= 1; R: floor(log2(n))
def lg(n):
    s = '# no comment'
    def half(x):
        return x // 2
    return n.bit_length() - 1 + 0 * len(s)  # guard

# T: as lg; M: O(1)
@staticmethod
def lg2(n): return lg(n)

# TABLE = the squares below 10
TABLE = {i: i * i for i in range(4)}

class Box:
    # n = the size
    n = 0
'''
    MODULE_DOC = '# fx\n\n## Contracts\n\n### Internals\n\n- `def lg`:\n  - Guard, `return n.bit_length() - 1`: kept for the tester.\n'

    def module(self, text, flag='--comments'):
        path = Path(self.dir.name) / '08-Python/fx.py'
        (path.parent / 'Docs').mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        (path.parent / 'Docs/fx.md').write_text(self.MODULE_DOC)
        r = subprocess.run([sys.executable, str(VALIDATOR), flag, str(path)], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_module(self):
        self.assertEqual(self.module(self.MODULE)[0], 0, self.module(self.MODULE)[1])
        for old, new, message in (
                ('import math\n', '"""Logarithms."""\nimport math\n', 'a docstring'),
                ("    s = '# no comment'", "    \'\'\'The logarithm.\'\'\'\n    s = ''", 'a docstring'),
                ('class Box:\n', 'class Box:\n    "A box."\n', 'a docstring'),
                ('return x // 2', 'return x // 2  # half of x', 'only trailing comment is `# guard`'),
                ('        return x // 2', '        # R: x / 2\n        return x // 2', 'a function body or an open bracket holds no comment'),
                ('0 * len(s)  # guard\n', '0 * len(s)  # guard\n    # BOX = the thing\nBOX = 2\n', 'a function body or an open bracket holds no comment'),
                ('TABLE = {i: i * i for i in range(4)}', 'TABLE = [\n    # R: one\n    1, 2]', 'a function body or an open bracket holds no comment'),
                ('for i in range(4)}\n', 'for i in range(4)}\n"The table."\n', 'a string as a statement'),
                ('        return x // 2', '        x += 1\n        "Halve."\n        return x // 2', 'a string as a statement'),
                ('range(4)}', 'range(4)}' + ' | {}' * 25, 'max 135'),
                ('range(4)}', 'range(4)} | dict(\n    a=1,' + ' b=2' + ' + 2' * 32 + ')', 'max 135'),
                ('; R: floor(log2(n))', '; the binary logarithm', 'a contract line is'),
                ('# TABLE = the squares', '# the squares', 'neither a complexity line'),
                ('# TABLE = ', '# TABLES = ', 'does not declare `TABLES`'),
                ('    n = 0\n', '    n = 0  # namespace x\n', 'only trailing comment'),
                ('T: as lg;', 'T: as lgg;', 'names no declaration whose complexity line in this module holds T'),
                ('# n = the size', '# n = the size' + ' and more' * 13, 'characters (max 120)'),
                ('T: O(log(n));', 'T: O(log n);', 'Complexity comment')):
            self.assertEqual(self.MODULE.count(old), 1, old)
            code, out = self.module(self.MODULE.replace(old, new))
            self.assertEqual((code, len(out.strip().split('\n'))), (1, 1), f'{new!r}: {out}')
            self.assertIn(message, out, new)
        code, out = self.module(self.MODULE.replace('  # guard', ''))
        self.assertEqual(code, 1); self.assertIn('is on no line of', out)
        self.assertEqual(self.module('"""A module."""\nx = 1  # one\n', '--braces')[0], 0, 'a module outside CONVERTED')
        self.assertIn('Python beyond 3.10', self.module('type P = int\n')[1])

    def test_labels(self):
        label = '    // --- TABLES OF POWERS ---\n\n'
        self.assertEqual(self.check(FIXTURE.replace('    // POW_* =', label + '    // POW_* =').replace('        // R: n; E:', '    ' + label + '        // R: n; E:'))[0], 0)
        for bad in ('// --- Tables ---', '// --- A B C D E ---', '// ---- TABLES ---', '// --- TABLES --'):
            self.rejects('    // POW_* =', f'    {bad}\n\n    // POW_* =', 'a group label is')
        self.rejects('        unsigned x = m, big', '        // --- TABLES ---\n        unsigned x = m, big', 'a function body')
        for name, code in (('FIRST GROUP', 0), ('first', 1)):
            self.assertEqual(self.module(self.MODULE.replace('class Box:', f'# --- {name} ---\n\nclass Box:'))[0], code)

    def test_layout(self):
        folder = Path(self.dir.name) / '02-Data Structures'
        folder.mkdir(exist_ok=True)
        run = lambda f: subprocess.run([sys.executable, str(VALIDATOR), '--layout', str(f)], capture_output=True, text=True)
        text = '#pragma once\n\ninline int f() { return 1; }\n\n\ninline int g() { return 2; }\n'
        for body, code, part in ((text, 1, 'x.hpp:6: 2 blank lines above `g`, not one'), (text.replace('\n\n\n', '\n\n'), 0, 'no layout violations')):
            (folder / '001-x.hpp').write_text(body)
            r = run(folder / '001-x.hpp')
            self.assertEqual((r.returncode, part in r.stdout), (code, True), r.stdout + r.stderr)

    def test_layout_methods(self):
        """Two structs of one folder hold their methods in one order; structs of two folders need not."""
        paths = {}
        for name, folder, methods in (('A', 'a', 'size get'), ('B', 'a', 'get size'), ('C', 'b', 'get size')):
            paths[name] = Path(self.dir.name) / folder / f'00{len(paths) + 1}-{name.lower()}.hpp'
            paths[name].parent.mkdir(exist_ok=True)
            paths[name].write_text(f'#pragma once\n\nstruct {name} {{\n' + ''.join(f'    int {m}() {{ return 1; }}\n' for m in methods.split()) + '};\n')
        run = lambda *k: subprocess.run([sys.executable, str(VALIDATOR), '--layout', *(str(paths[n]) for n in k)], capture_output=True, text=True)
        self.assertEqual((run('A', 'C').returncode, run('A', 'C').stdout.strip()), (0, 'no layout violations'))
        r = run('A', 'B', 'C')
        self.assertEqual((r.returncode, r.stdout.strip()),
                         (1, f'Layout: {paths["B"]}:5: `B` holds `get` above `size`, and `A` holds them the other way round'), r.stderr)

    def test_layout_pending(self):
        """The real lists: LAYOUT_PENDING holds converted headers with groups alone, and each other one passes its rules."""
        root = VALIDATOR.parents[1]
        lists = {}
        for node in ast.parse(VALIDATOR.read_text()).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('CONVERTED', 'LAYOUT_PENDING'):
                lists[node.targets[0].id] = ast.literal_eval(node.value)
        plain = lambda f: f.startswith('01-Core/0') and f[8:10] in ('01', '02') or '/99' in f or f.endswith('.py')
        self.assertFalse([f for f in lists['LAYOUT_PENDING'] if f not in lists['CONVERTED'] or plain(f)])
        self.assertEqual(len(set(lists['LAYOUT_PENDING'])), len(lists['LAYOUT_PENDING']))
        done = [f for f in lists['CONVERTED'] if f not in lists['LAYOUT_PENDING'] and not plain(f) and (root / f).is_file()]
        r = subprocess.run([sys.executable, str(VALIDATOR), '--layout', *[str(root / f) for f in done]], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, 'no layout violations'), r.stderr)
        for f in done:
            self.assertTrue(f.endswith('_lite.hpp') or '\n## Overview\n' in (root / Path(f).parent / 'Docs' / f'{Path(f).stem}.md').read_text(), f)

    def test_template(self):
        path, motto = Path(self.dir.name) / '01-Core/01-template.hpp', '#pragma once\n\n// 知彼知己，百战不殆\nusing lng = long long;\n'
        path.parent.mkdir(exist_ok=True)
        for text, code in ((motto, 0), (motto + '// T: O(1); M: O(1)\ninline int f() { return 0; }\n', 1), (motto + 'inline int g = 0; // guard\n', 1)):
            path.write_text(text)
            r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(path)], capture_output=True, text=True)
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)
            self.assertEqual('no comment but its motto line' in r.stdout, bool(code), r.stdout)

    def test_unconverted(self):
        old = '#pragma once\n// Returns zero, as measured on 2026-12-04.\n' + ''.join(f'inline int f{i}() {{ return 0; }}\n' for i in range(40))
        self.assertEqual(self.check(old, '--braces')[0], 0, 'a header outside CONVERTED is not held to the shapes')
        self.assertEqual(self.check(old)[0], 1, '--comments holds any file to them')
        code, out = self.check(old.replace('// Returns', '// One.\n// Two.\n// Returns'), '--braces')
        self.assertEqual(code, 1)
        self.assertIn('Comment cap', out)


ACCESS = r'''#pragma once
#include "../01-Core/01-template.hpp"
template<typename T>
struct Box {
    T v{};
    static constexpr int N = 4;
    using Value = T;
    struct Node { int l, r; };
    explicit Box(T x = {}) : v(x) {}
    int size() const { return N; }
    T get() const { return twice(v); }
    friend bool operator==(const Box &a, const Box &b) { return a.v == b.v; }
    template<typename Out> friend void debugView(const Box &x, Out &out) { out("v", x.v); }

protected:
    template<typename U> friend struct Peer;
    friend int peek(const Box &b);
    static T twice(T x) { return x + x; }
    template<typename F> requires std::invocable<F, T> void each(F f, const vector<T> &a = {}) const { for (const T &x : a) { f(x); } }
    static_assert(sizeof(T) > 0);
    void reset(vector<int> a = {}, int k = 0) { v = T(int(a.size()) + k); }
};
struct Outer : protected Box<int> {
    struct Inner {
        int x = 0;
        int read() const { return bump(x); }

    protected:
        static int bump(int y) { return y + 1; }
    };
    Inner in;
    using Box<int>::twice;
};
'''


class Headers(unittest.TestCase):
    """Fixture headers in folders named like the library's go through `--braces`."""
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory(prefix='cp-consistency-headers-')
        cls.root = Path(cls.dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def check(self, rel, text, **others):
        """(exit code, output lines) of `--braces` on the file rel holding text, with the files others (a name with `/` as `__`) beside it."""
        for f in [p for p in self.root.rglob('*') if p.is_file()]:
            f.unlink()
        for name, body in [(rel, text), *((k.replace('__', '/'), v) for k, v in others.items())]:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(body)
        r = subprocess.run([sys.executable, str(VALIDATOR), '--braces', str(self.root / rel)], capture_output=True, text=True)
        return r.returncode, [l for l in (r.stdout + r.stderr).strip().split('\n') if l and not l.startswith('no closing-brace')]

    def one(self, rel, text, message, **others):
        code, lines = self.check(rel, text, **others)
        self.assertEqual((code, len(lines)), (1, 1), f'{message}: {lines}')
        self.assertIn(message, lines[0])

    def test_access(self):
        rel = '02-Data Structures/001-box.hpp'
        self.assertEqual(self.check(rel, ACCESS), (0, []))
        tail = '    void reset('
        for old, new, message in (('struct Box {\n', 'struct Box {\npublic:\n', '`public:`; a struct holds no access label but one `protected:`'),
                                  ('    Inner in;\n', 'private:\n    Inner in;\n', '`private:`'),
                                  (tail, 'protected:\n' + tail, '`protected:`; a struct holds no access label but one'),
                                  ('\n\nprotected:', '\nprotected:', 'follows exactly one blank line'),
                                  ('\n\nprotected:', '\n\n\nprotected:', 'follows exactly one blank line'),
                                  ('\nprotected:', '\n    protected:', 'stands at the indentation of its struct (0 spaces)'),
                                  ('\n    protected:\n        static', '\n        protected:\n        static', 'indentation of its struct (4 spaces)')):
            self.assertEqual(ACCESS.count(old), 1, old)
            self.one(rel, ACCESS.replace(old, new), message)
        for member, message in (('    int hidden = 0;', 'a field or constant under `protected:`'), ('    vector<T> pool{1, 2};', 'a field or constant'),
                                ('    static constexpr int M = 2;', 'a field or constant'), ('    using Inner = T;', 'a type alias under'),
                                ('    typedef T Inner;', 'a type alias'), ('    struct Hidden { int a; };', 'a nested type under'),
                                ('    enum class Kind { A, B };', 'a nested type'), ('    Box() = default;', '`Box` under `protected:`'),
                                ('    ~Box() {}', '`~Box` under'), ('    bool operator<(const Box &o) const { return v < o.v; }', '`operator` under'),
                                ('    explicit operator bool() const { return true; }', '`operator` under'),
                                ('    bool empty() const { return false; }', '`empty` under'),
                                ('    template<typename Out> friend void debugView(const Box &x, Out &out) { out(x.v); }', '`debugView` under'),
                                ('    friend bool operator!=(const Box &a, const Box &b) { return !(a == b); }', '`operator` under')):
            self.one(rel, ACCESS.replace(tail, member + '\n' + tail), message)
        for member in ('    friend bool operator<(const Box &a, const Box &b);', '    template<typename Out> friend void debugView(const Box &, Out &);',
                       '    using Box::twice;', '    [[gnu::always_inline]] static int lane(int x) { return x; }'):
            self.assertEqual(self.check(rel, ACCESS.replace(tail, member + '\n' + tail)), (0, []), member)

    def test_profile(self):
        clean = '#pragma once\n#include <bits/stdc++.h>\n// asm, mmap and getrandom in a comment are no code\ninline int targetSum(int mmapped) { return mmapped; }\n'
        bad = (('#include <immintrin.h>', 'Profile'), ('#include <x86intrin.h>', 'Profile'), ('inline void f(int x) { asm("" : "+r"(x)); }', 'Profile'),
               ('inline void f(int x) { __asm__ volatile("" : "+r"(x)); }', 'Profile'), ('#pragma GCC target("avx2")', 'Profile'),
               ('#pragma GCC optimize("O3")', 'Profile'), ('[[gnu::target("avx2")]] inline int f() { return 0; }', 'Profile'),
               ('__attribute__((target("avx2"))) inline int f() { return 0; }', 'Profile'),
               ('inline const char *PATH = "/dev/urandom";', 'Portability'), ('inline int f() { return int(getrandom(nullptr, 0, 0)); }', 'Portability'),
               ('inline bool f() { return mmap(nullptr, 0, 0, 0, -1, 0); }', 'Portability'), ('#include <sys/resource.h>', 'Portability'),
               ('#include <unistd.h>', 'Portability'), ('#include <sys/mman.h>', 'Portability'))
        for rel in ('02-Data Structures/001-x.hpp', '07-Strings/005-y.hpp', '01-Core/06-xmini.hpp', '01-Core/05-x_lite.hpp'):
            others = {'01-Core__05-x.hpp': '#pragma once\n'} if rel.endswith('_lite.hpp') else {}
            lite = rel.endswith('_lite.hpp')
            base = clean.replace('targetSum', 'targetSumLite') if lite else clean
            self.assertEqual(self.check(rel, base, **others), (0, []), rel)
            for line, message in bad:
                text = base + (line.replace(' f(', ' fLite(') if lite else line) + '\n'
                self.one(rel, text, message, **others)
        for line, _ in bad:
            self.assertEqual(self.check('01-Core/05-x.hpp', clean + line + '\n'), (0, []), 'a Core full header: ' + line)
        mini = '#pragma once\n#include "01-template.hpp"\n#include "../01-Core/08-modintmini.hpp"\n#include "20-polymini.hpp"\n'
        self.assertEqual(self.check('01-Core/08-xmini.hpp', mini), (0, []))
        for inc in ('07-modint.hpp', '../02-Data Structures/001-dsu.hpp', '03-barrett.hpp'):
            self.one('01-Core/08-xmini.hpp', mini + f'#include "{inc}"\n', f'Mini include: ')
        aggregate = '#pragma once\n#include "001-dsu.hpp"\n'
        for name in ('998-basic.hpp', '999-all.hpp'):
            self.assertEqual(self.check(f'02-Data Structures/{name}', aggregate), (0, []))
            self.one(f'02-Data Structures/{name}', aggregate + '#include "001-dsu_lite.hpp"\n', 'includes the Lite form `001-dsu_lite.hpp`')

    def test_keyword(self):
        text = ('#pragma once\n#include "../01-Core/01-template.hpp"\n// a comment: template<class T>, class U\nenum class Kind { A, B };\n'
                'inline const char *NAME = "template<class T>";\ntemplate<typename T, typename ...U> T first(T x, U ...) { return x; }\n'
                'template<template<typename> typename W, typename T> T held(const W<T> &w) { return w.v; }\n'
                '#define MAKE(n) template<typename V> V n(V x);\n#define SAID "template<class T>"\ntemplate<typename T>\nclass Bar;\n'
                'template<typename T> class Baz { T x; };\n')
        for rel in ('02-Data Structures/001-x.hpp', '96-Local Testing/02-Data Structures/001-x_tester.cpp'):
            self.assertEqual(self.check(rel, text), (0, []), rel)
            for old, new, line in (('<typename T, typename ...U>', '<class T, typename ...U>', 6), ('typename ...U', 'class ...U', 6),
                                   ('<typename T, typename ...U>', '<typename T,\n    class ...U>', 7), ('> typename W', '> class W', 7),
                                   ('<typename> typename W', '<class> typename W', 7), ('typename W, typename T', 'typename W, class T', 7),
                                   ('<typename T, typename ...U>', '<typename T, // note\n    class ...U>', 7), ('<typename T, typename ...U>', '</* c */ class T, typename ...U>', 6),
                                   ('<typename V>', '<class V>', 8), ('<typename> typename W', '<typename X> requires (sizeof(X) > 1) class W', 7)):
                self.assertEqual(text.count(old), 1, old)
                self.one(rel, text.replace(old, new), f'{Path(rel).name}:{line}: `class` declares a template parameter; write `typename`')

    def test_lite(self):
        rel, beside = '04-Graphs/005-shortest_path_lite.hpp', {'04-Graphs__005-shortest_path.hpp': '#pragma once\n'}
        text = ('#pragma once\n#include "../01-Core/01-template.hpp"\nstruct EdgeLite { int to; lng w; };\n'
                'inline ostream &operator<<(ostream &os, const EdgeLite &e) { return os << e.to; }\n'
                'template<typename T> vector<T> dijkstraLite(const vector<vector<pair<int, T>>> &g, int s) { return vector<T>(g.size() + s); }\n'
                'namespace sp_lite_detail {\n    inline int hopLite(int x) { return x; }\n} // namespace sp_lite_detail\n')
        self.assertEqual(self.check(rel, text, **beside), (0, []))
        self.one(rel, text, 'no 005-shortest_path.hpp beside it')
        self.one(rel, text + '#include "005-shortest_path.hpp"\n', 'includes `005-shortest_path.hpp`; a Lite form includes only 01-template.hpp', **beside)
        for old, new, name in (('struct EdgeLite', 'struct Edge', 'Edge'), ('dijkstraLite', 'dijkstra', 'dijkstra'), ('hopLite', 'hop', 'hop')):
            self.one(rel, text.replace(old, new).replace('const EdgeLite', 'const Edge' if name == 'Edge' else 'const EdgeLite'),
                     f'`{name}` lacks the suffix `Lite`', **beside)
        point = 'template<typename T>\nstruct PointLite {\n    T x, y;\n    PointLite operator-(const PointLite &o) const { return {x - o.x, y - o.y}; }\n};\n'
        head = '#pragma once\n#include "../01-Core/01-template.hpp"\n'
        hull = head + point + 'template<typename T> vector<PointLite<T>> hullLite(vector<PointLite<T>> p) { return p; }\n'
        area = head + point + 'template<typename T> T areaLite(const vector<PointLite<T>> &p) { return T(p.size()); }\n'
        geo = {'03-Geometry__004-convexhull.hpp': '#pragma once\n', '03-Geometry__003-polygon.hpp': '#pragma once\n'}
        self.assertEqual(self.check('03-Geometry/004-convexhull_lite.hpp', hull, **geo, **{'03-Geometry__003-polygon_lite.hpp': area}), (0, []),
                         'a shared type, byte for byte alike')
        for changed in (point.replace('T x, y;', 'T x, y; ') , point.replace('{x - o.x, y - o.y}', '{o.x - x, o.y - y}'),
                        point.replace('template<typename T>', 'template<typename T >')):
            self.one('03-Geometry/004-convexhull_lite.hpp', hull, '`PointLite` differs from its copy in 003-polygon_lite.hpp',
                     **geo, **{'03-Geometry__003-polygon_lite.hpp': area.replace(point, changed)})
        self.assertEqual(self.check('03-Geometry/004-convexhull_lite.hpp', hull, **geo, **{'02-Data Structures__001-dsu_lite.hpp': area.replace(
            point, point.replace('T x, y;', 'T x, y, z;'))}), (0, []), 'another folder is no copy')
        debug = ('#pragma once\n#include "01-template.hpp"\n#ifdef LOCAL\n#include <unistd.h>\n#define debug(...) Debug::print(#__VA_ARGS__, __VA_ARGS__)\n'
                 'struct Debug {\n    template<typename... T> static void print(const char *names, const T &...x) { (std::cerr << ... << x) << names; }\n};\n'
                 'inline bool colour() { return isatty(2); }\n#else\n#define debug(...)\n#endif\n')
        beside = {'01-Core__02-debug.hpp': '#pragma once\n'}
        self.assertEqual(self.check('01-Core/02-debug_lite.hpp', debug, **beside), (0, []), "Debug Lite keeps debug's names and isatty")
        self.one('01-Core/02-debug_lite.hpp', debug + '#include <sys/mman.h>\n', 'Portability', **beside)
        self.one('01-Core/02-debug_lite.hpp', debug + '#include <immintrin.h>\n', 'Profile', **beside)
        self.one('01-Core/02-debug_lite.hpp', debug + '#include "07-modint.hpp"\n', 'a Lite form includes only 01-template.hpp', **beside)
        self.one('01-Core/02-debug_lite.hpp', debug, 'no 02-debug.hpp beside it')

    def test_lite_names(self):
        rel, head = '02-Data Structures/005-tree_lite.hpp', '#pragma once\n#include "../01-Core/01-template.hpp"\n'
        full = (head + 'template<typename M>\nstruct Tree {\n    [[no_unique_address]] M m;\n    int n;\n    vector<int> tree;\n\n'
                '    Tree(int N, const vector<int> &h, M mon = {}) : m(mon), n(N), tree(h) {}\n};\n')
        lite = (head + 'template<typename T, typename F = T (*)(T, T)>\nstruct TreeLite {\n    F op;\n    T e;\n    int n;\n    vector<T> tree;\n\n'
                '    TreeLite(int N, const vector<T> &h, F op, T e) : op(op), e(e), n(N), tree(h) {}\n};\n')
        beside = {'02-Data Structures__005-tree.hpp': full}
        self.assertEqual(self.check(rel, lite, **beside), (0, []), "the full type's fields, the monoid's fields, n(N) and its parameter h")
        renamed = lite.replace('vector<T> tree;', 'vector<T> t;').replace('&h', '&t').replace('tree(h)', 't(t)')
        self.one(rel, renamed, 'field `t` of `TreeLite` is no field of `Tree`', **beside)
        self.one(rel, lite.replace('T e)', 'T id)').replace('e(e)', 'e(id)'), '`TreeLite` initializes `e` from the parameter `id`', **beside)
        self.one(rel, lite.replace('const vector<T> &h', 'const vector<T> &a').replace('tree(h)', 'tree(a)'),
                 '`TreeLite` initializes `tree` from the parameter `a`', **beside)
        for clause in ('requires std::is_integral_v<int>', 'requires (sizeof(M) > 0)', 'requires (sizeof(M) > 0) && std::is_integral_v<int>',
                       'requires requires(int a) { a + 1; }'):
            constrained = {'02-Data Structures__005-tree.hpp': full.replace('template<typename M>\n', f'template<typename M> {clause}\n')}
            self.assertEqual(self.check(rel, lite, **constrained), (0, []), f'the full type after `{clause}` keeps its parameter h')
        held = {'02-Data Structures__005-tree.hpp': full.replace('template<typename M>', 'struct Inner {\n    int x;\n};\n\ntemplate<typename M>')
                .replace('    int n;\n', '    int n;\n    Inner in;\n')}
        self.assertEqual(self.check(rel, renamed, **held), (0, []), 'a full type holding a library struct leaves the fields to the form')
        other = renamed.replace('TreeLite', 'OtherLite')
        self.assertEqual(self.check(rel, other, **beside), (0, []), 'no full type of the name: no field check')
        self.one(rel, other.replace('&t', '&h').replace('t(t)', 't(h)'), '`OtherLite` initializes `t` from the parameter `h`', **beside)
        ctor = '    TreeLite(int N, const vector<T> &h, F op, T e) : op(op), e(e), n(N), tree(h) {}\n'
        for new, message in (('    TreeLite(int q, const vector<T> &h, F op, T e) : op(op), e(e), n{q}, tree(h) {}\n', 'initializes `n` from the parameter `q`'),
                             ('    TreeLite(int N, vector<T> a, F op, T e) : op(op), e(e), n(N), tree(std::move(a)) {}\n', 'initializes `tree` from the parameter `a`'),
                             ('    TreeLite(int N, const vector<T> &h, F mon, T e) noexcept(true) : op(mon), e(e), n(N), tree(h) {}\n',
                              'initializes `op` from the parameter `mon`')):
            self.one(rel, lite.replace(ctor, new), message, **beside)
        delegating = ctor + '    TreeLite(const vector<T> &h, F op, T e) : TreeLite(int(h.size()), h, op, e) {}\n'
        self.assertEqual(self.check(rel, lite.replace(ctor, delegating), **beside), (0, []), 'a delegating constructor initializes no field')
        self.assertEqual(self.check(rel, lite.replace('n(N)', 'n(max(N, 0))'), **beside), (0, []), 'an expression is no parameter name')
        broken = self.check(rel, lite.replace(ctor, '    TreeLite(int N : n(N) {}\n'), **beside)
        self.assertNotIn('Traceback', '\n'.join(broken[1]), 'an unclosed parameter list is skipped, never a crash')
        plain = {'02-Data Structures__005-tree.hpp': full.replace('    [[no_unique_address]] M m;\n', '').replace('m(mon), ', '')}
        code, lines = self.check(rel, lite, **plain)
        self.assertEqual((code, len(lines)), (1, 2), lines)
        self.assertTrue('field `op`' in lines[0] and 'field `e`' in lines[1], 'the monoid names only beside a stored monoid m')
        layouts = full.replace('    vector<int> tree;\n', '    vector<pair<int,\n                int>> tree;\n').replace('    int n;\n', '    unsigned n : 30;\n')
        self.assertEqual(self.check(rel, lite, **{'02-Data Structures__005-tree.hpp': layouts}), (0, []), 'a field over two lines and a bit-field')
        inherited = {'02-Data Structures__005-tree.hpp': full.replace('template<typename M>\nstruct Tree {', 'struct Base {\n    int extra;\n};\n\n'
                                                                       'template<typename M>\nstruct Tree : Base {')}
        self.assertEqual(self.check(rel, lite.replace('    int n;\n', '    int n, extra;\n'), **inherited), (0, []), "a base's field")
        included = {'02-Data Structures__005-tree.hpp': full.replace('#include "../01-Core/01-template.hpp"\n', '#include "006-inner.hpp"\n')
                    .replace('template<typename M>', 'template<typename M, typename B = Inner>').replace('    int n;\n', '    int n;\n    B in;\n'),
                    '02-Data Structures__006-inner.hpp': '#pragma once\nstruct Inner {\n    int x;\n};\n'}
        self.assertEqual(self.check(rel, renamed, **included), (0, []), "a struct of the include closure held through a template default")
        tail = '};\n'
        fns = {'02-Data Structures__005-tree.hpp': full.replace('    Tree(int N', '    int prod(int l, int r) const { return l + r; }\n    int walk(int k) const { return k; }\n\n    Tree(int N')
               + 'inline int sumOf(const vector<int> &pts, int r) { return int(pts.size()) + r; }\n'}
        member = lite.replace('    TreeLite(int N', '    T prod(int l, int r) const { return T(l + r); }\n\n    TreeLite(int N')
        free = 'template<typename T> T sumOfLite(const vector<T> &pts, T r) { return T(pts.size()) + r; }\n'
        self.assertEqual(self.check(rel, member + free, **fns), (0, []), "a member and a free function with the full type's parameter names")
        self.one(rel, member + free.replace('&pts', '&p').replace('(pts', '(p'), '`sumOfLite(p, r)` names the parameters of `sumOf(pts, r)`', **fns)
        self.one(rel, member.replace('prod(int l, int r)', 'prod(int a, int b)').replace('l + r', 'a + b') + free,
                 '`TreeLite::prod(a, b)` names the parameters of `prod(l, r)`', **fns)
        hidden = member.replace(tail, '\nprotected:\n    T walk(int a) const { return T(a); }\n' + tail)
        self.assertEqual(self.check(rel, hidden + free.replace('const vector<T> &pts, T r', 'const vector<T> &p').replace('T(pts.size()) + r', 'T(p.size())'), **fns),
                         (0, []), 'another parameter count and a protected helper are not compared')

    def test_python(self):
        for rel in ('08-Python/01-x.py', '09-Contest Testing/11-x.py'):
            self.assertEqual(self.check(rel, 'match 3:\n    case 3:\n        x = {1: (2, 3)}\n'), (0, []), 'Python 3.10 syntax; no C++ rule')
            self.one(rel, 'type Pair = tuple[int, int]\n', 'Python beyond 3.10')
            self.one(rel, 'try:\n    pass\nexcept* ValueError:\n    pass\n', 'Python beyond 3.10')
        self.assertEqual(self.check('tools/x.py', 'type Pair = int\n'), (0, []), 'outside the library and contest tools')


TOOL = '''# a.py

## Overview

This tool lists the files. Read this page before you change it.

**Terms:**

- **File:** one entry of the list.

### How to Use It

| Command | What It Does |
|---|---|
| `a.py` | Lists the files. |

## Contracts

### Scope

- **Files:** it covers `a.py`; its package is SUP01.

## Feature-to-Test Map

| Feature | Test | Oracle |
|---|---|---|
| list | `test_list` | a second list |

## Benchmarks

### Is It Fast? (2026-12-01)

| Size | Time |
|---|---|
| 1 | 2 s |

**Conclusion:** yes.

## Limits and Handoffs

None.

## History

- 2026-12-01: first run.
- 2026-12-02: second run.
'''
PAGE = '''# Tools

This folder holds tools. To test a solution, open another folder.

## Tasks

Run the tool. It prints a list.

## Details

- **Exact Rule:** it reads each file once; a missing one is an error (user decision 2026-12-01).

## Planned

- a list that needs no label

## Decisions

| Rule | Date |
|---|---|
| One list | 2026-12-01 |
'''
NOTES = '''# 02 Data Structures — Notes

These notes hold the rules that all files of the folder share.

## Shared Contracts

- **Empty Ranges:** a query on one returns the identity.

## Ownership Boundaries

| Folder | What It Owns | What Stays Here |
|---|---|---|
| 04 | trees | lists |

## Left Out

### Sweep (2026-12-01)

**Left Out:**

- **a very long operation name of some other library here:** slower than `f`.

**Kept:**

- **g:** wider.

### DS01 (2026-12-02)

**Added:**

- **h:** asked for by a judge.
'''
SOURCES = '''# 02 Data Structures — Sources

This list names what was read for this folder.

## Source Keys

| Key | Source | What Was Read |
|---|---|---|
| ACL | AtCoder | all |

## Fetched 2026-12-01 (Sweep)

| Row | Key | URL | Finding |
|---|---|---|---|
| 1 | ACL | u | f |

## Read 2026-12-02 (DS01)

| Operation | Source | Read |
|---|---|---|
| f | s | p. 1 |
'''
INVENTORY = '# 02 Data Structures — Inventory\n\nScope: this folder holds data structures. Trees are in another folder.\n\n## Lists\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n| a | b | c | d |\n'
GUIDE = '---\npaths:\n  - "x"\n---\n\n# Style\n\nThese are the rules for style. Read them before you write code.\n\n## Names\n\n- **Case:** names are lowercase.\n- **Order:** the parts run so:\n  - first\n  - second\n\nThe parts are:\n\n- one\n- two\n'
LEGACY = '# Old Files\n\nThese files are kept for reference.\n\n| File | What It Holds | Known Problems |\n|---|---|---|\n| [a](a) | b | c |\n'
AT = {'98-Team Notebook/Docs/00-a.md': TOOL, '09-Contest Testing/00-index.md': PAGE, '02-Data Structures/Docs/00-notes.md': NOTES,
      '02-Data Structures/Docs/00-sources.md': SOURCES, '02-Data Structures/00-index.md': INVENTORY, '00-Guidelines/03-cpp.md': GUIDE,
      '04-Graphs/97-Legacy/00-index.md': LEGACY}
T, P, N, S, I, G, L = AT


class Documents(unittest.TestCase):
    def one(self, rel, old, new, message):
        """Replacing old by new in the clean document of rel gives exactly one message, which holds message."""
        self.assertEqual(AT[rel].count(old), 1, old)
        found = DOCS.violations(rel, AT[rel].replace(old, new))
        self.assertEqual(len(found), 1, found)
        self.assertIn(message, found[0])

    def test_clean(self):
        for rel, text in AT.items():
            with self.subTest(rel):
                self.assertEqual(DOCS.violations(rel, text), [])

    def test_kind(self):
        for rel, kind in ((T, 'tool'), (P, 'page'), (N, 'notes'), (S, 'sources'), (I, 'inventory'), (G, 'guide'), (L, 'legacy'), ('OLD/00-index.md', 'archive'),
                          ('00-Guidelines/10-decisions.md', 'record'), ('00-Guidelines/History/2026-12-14-package-ids.md', 'record'),
                          ('00-Guidelines/23-Sweep Ledgers/backlog.md', 'ledger'), ('00-Guidelines/23-Sweep Ledgers/00-index.md', 'page'),
                          ('00-Guidelines/23-Sweep Ledgers/Docs/00-a.md', 'tool'), ('00-Guidelines/13-Plan/Docs/00-landing.md', 'tool'),
                          ('01-Core/Docs/00-renumber.md', 'tool'), ('README.md', 'page'), ('01-prompts.md', 'page'), ('98-Team Notebook/03-notes.md', 'printed'),
                          ('02-Data Structures/Docs/001-dsu.md', ''), ('CLAUDE.md', ''), ('AGENTS.md', ''), ('.claude/skills/tidy/SKILL.md', ''), ('01-Core/01-template.hpp', '')):
            self.assertEqual(DOCS.kind(rel), kind, rel)

    def test_opening(self):
        long = ' '.join(['word'] * 26)
        self.one(P, 'This folder holds tools.', f'{long}.', '26 words, more than 25')
        self.one(P, 'This folder holds tools.', 'This folder holds tools; it has two.', 'semicolon')
        self.one(P, 'This folder holds tools.', 'This folder holds tools of 2026-12-01.', 'names no date')
        self.one(P, 'This folder holds tools.', 'This folder holds tools of SUP01.', 'names no date')
        self.one(P, 'This folder holds tools.', ('It holds tools. ' * 30 + '\n\n') * 2, 'more than 150')
        self.one(P, 'This folder holds tools. To test a solution, open another folder.', ' '.join(['One' + ' two' * 23 + '.'] * 4), 'on average')
        self.one(P, 'This folder holds tools. To test a solution, open another folder.\n\n', '', 'directly under the title')
        self.one(P, '# Tools\n\n', '# Tools\n', 'title and an empty line')
        self.one(T, '# a.py\n\n', '# a.py\n\nA line.\n\n', 'nothing stands between')
        self.one(G, GUIDE[:GUIDE.index('# Style')], '', 'front matter `paths`')
        self.one(G, 'These are the rules for style.', 'One. Two. These are the rules for style.', 'more than three')
        self.assertEqual(DOCS.violations(P, PAGE.replace('holds tools.', 'holds [tools](2026-12-01-a.md) and `a; SUP01`.')), [])

    def test_page(self):
        self.one(P, 'Run the tool.', ' '.join(['word'] * 26) + '.', 'Tasks: a sentence has 26 words')
        for added in ('(user decision 2026-12-01)', 'as decided on 2026-12-01', 'for SUP53', 'by a contributor decision'):
            self.one(P, 'It prints a list.', f'It prints a list {added}.', 'Tasks names no date, package or decision')
        table = 'It prints a list.\n\n| Command | What It Does |\n|---|---|\n| `a.py` | Lists the files. |'
        self.assertEqual(DOCS.violations(P, PAGE.replace('It prints a list.', table)), [])
        self.one(P, 'It prints a list.', table.replace('What It Does', 'Effect'), 'a table of commands has the columns')
        self.assertEqual(DOCS.violations(P, PAGE.replace('It prints a list.', 'It prints an R&amp;D list.\n\n~~~\na; b (user decision 2026-12-01)\n~~~')), [])
        self.one(P, '- **Exact Rule:** it reads', '- it reads', 'starts with a label')
        self.one(P, '| Rule | Date |', '| Date | Rule |', 'has the columns Rule, Date')
        planned = '## Planned\n\n- a list that needs no label\n\n'
        self.assertEqual(len(found := DOCS.violations(P, PAGE.replace(planned, '').replace('## Details', planned + '## Details'))), 1, found)
        self.assertIn('ends with Details, Planned, Decisions', found[0])

    def test_items(self):
        self.one(N, '**Empty Ranges:**', '**Empty ranges:**', 'Title Case')
        self.one(N, '**Empty Ranges:**', '**One Two Three Four Five Six:**', 'one to five words')
        self.one(N, '**Empty Ranges:**', '**Empty Ranges**:', 'starts with a label')
        self.one(N, 'returns the identity.', 'word ' * 100, 'more than 100')
        self.one(G, '**Case:** names', 'names', 'starts with a label')
        for between in ('### Other', '```bash\nls\n```', '| a |\n|---|\n| b |'):  # each ends the reach of the sentence before the list
            self.one(G, '- one\n- two\n', f'- one\n- two\n\n{between}\n\n- an unlabelled rule stands here\n', 'starts with a label')
        self.one(G, '- **Order:** the parts run so:\n', '- **Order:** the parts run.\n\n  They are:\n- an unlabelled rule stands here\n', 'starts with a label')
        self.assertEqual(DOCS.violations(N, NOTES.replace('**Empty Ranges:**', '**`kth` Without a Rank:**').replace('Without a', 'without a')), [])

    def test_tool(self):
        self.one(T, '## Limits and Handoffs\n\nNone.\n\n## History', '## History', 'the sections are')
        self.one(T, '## Benchmarks', '## Campaign Cost', 'the sections are')
        self.one(T, '### Scope', '### Files', 'starts with `### Scope`')
        self.one(T, '**Conclusion:** yes.', 'Yes.', 'no line starts with **Conclusion:**')
        self.one(T, '### How to Use It', '### Usage', 'not Usage')
        self.one(T, '| Command | What It Does |', '| Command | Effect |', 'has the columns Command')
        self.one(T, '| Feature | Test | Oracle |', '| Test | Feature | Oracle |', 'has the columns Feature')
        self.one(T, 'None.', 'Nothing is open.', 'or the word `None.`')
        self.one(T, '- 2026-12-02: second', '- Second', 'starts with its date')
        self.assertIn('History has no entry', DOCS.violations(T, TOOL[:TOOL.index('## History')] + '## History\n')[0])
        benchmarks = TOOL[TOOL.index('## Benchmarks'):TOOL.index('## Limits and Handoffs')]
        self.one(T, benchmarks, '## Benchmarks\n\nIt takes 5 s.\n\n', 'one `###` for each question')
        self.one(T, '- 2026-12-02: second', '- 2026-11-02: second', 'from the oldest date')
        self.assertEqual(DOCS.violations(T, TOOL.replace('| Test | Oracle |\n|---|---|---|', '| Test |\n|---|---|').replace(' | a second list |', ' |')), [])

    def test_notes(self):
        self.one(N, '# 02 Data Structures — Notes', '# Notes', 'the title is')
        self.one(N, '## Left Out\n', '## Omissions\n', 'the sections are')
        self.one(N, '### Sweep (2026-12-01)', '### Sweep of December', 'a heading is `### <Packages or Sweep>')
        self.one(N, '### Sweep (2026-12-01)', '### Sweep (2026-12-03)', 'in date order')
        self.one(N, '**Kept:**', '**Rejected:**', 'not Rejected')
        self.one(N, '- **g:** wider.', '- g is wider.', 'an item is `**<operation>:** <reason>`')
        self.one(N, '| Folder | What It Owns |', '| Folder | Owner |', 'has the columns Folder')

    def test_sources(self):
        self.one(S, '# 02 Data Structures — Sources', '# Sources', 'the title is')
        self.one(S, '## Source Keys', '## Keys', '`## Source Keys` is the first')
        self.one(S, '| Key | Source | What Was Read |', '| Source | Key | What Was Read |', 'Source Keys: a table')
        self.one(S, '## Fetched 2026-12-01 (Sweep)', '## Sweep', 'a heading is `## Fetched')
        self.one(S, '## Fetched 2026-12-01 (Sweep)', '## Fetched 2026-12-03 (Sweep)', 'in date order')
        self.one(S, '| Row | Key | URL | Finding |', '| Key | Row | URL | Finding |', 'has the columns Row')

    def test_lists(self):
        self.one(I, 'Scope: this', 'This', 'starts with `Scope:`')
        self.one(L, '| File | What It Holds | Known Problems |', '| File | Contents | Known Problems |', 'has the columns File')

    def test_lost(self):
        old = 'It takes 5 s with `--fast` (user decision 2026-12-01), see [a](b.md). It takes 5 s.'
        self.assertEqual(DOCS.lost(old, old), [])
        self.assertTrue(DOCS.lost(old, old.replace('5 s with', '6 s with')))
        self.assertTrue(DOCS.lost(old, old.replace('2026-12-01', '2026-12-02')))
        self.assertTrue(DOCS.lost(old, old.replace('--fast', '--slow')))
        self.assertTrue(DOCS.lost(old, old.replace('b.md', 'c.md')))

    def test_real(self):
        """DOCUMENTS_PENDING holds documents of the six kinds alone, each once, and every other one of the real library passes."""
        node = next(n for n in ast.parse(VALIDATOR.read_text()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DOCUMENTS_PENDING')
        pending, kinds = ast.literal_eval(node.value), DOCS.documents()
        self.assertEqual(len(set(pending)), len(pending))
        self.assertFalse([f for f in pending if f not in kinds or f in DOCS.ROOTS])
        self.assertTrue({'README.md', 'CONTRIBUTING.md', '09-Contest Testing/00-index.md'} <= kinds.keys())
        self.assertFalse([f for f in kinds if f.startswith('.') or '/97-Legacy/' in f and not f.endswith('00-index.md')])
        for f in kinds.keys() - set(pending):
            self.assertEqual(DOCS.violations(f, (DOCS.ROOT / f).read_text()), [], f)
        self.assertIn('errors.extend(documents.violations(target, ', VALIDATOR.read_text())
        self.assertIn("f'DOCUMENTS_PENDING lists {target}, which is no document", VALIDATOR.read_text())

    def test_cli(self):
        """The command line on real files: the figures of --strict, --kinds, --lost against a commit, and the exit statuses."""
        def run(*args):
            r = subprocess.run([sys.executable, str(DOCS.ROOT / '96-Local Testing/_00_documents.py'), *args], capture_output=True, text=True, cwd=DOCS.ROOT)
            return r.returncode, r.stdout
        code, out = run('--strict', P)
        self.assertEqual(code, 0, out)
        self.assertRegex(out, rf'^{P}: \d+ strict sentences, [\d.]+ words on average, at most \d+\nno violations of Other Documents\n$')
        self.assertEqual(run('CLAUDE.md'), (1, 'Document: CLAUDE.md: Other Documents does not hold for it\n'))
        code, out = run('--kinds')
        self.assertEqual(code, 0)
        self.assertIn(f'page\t{P}\n', out)
        self.assertNotIn('CLAUDE.md', out)
        self.assertEqual(run('--lost', 'HEAD', 'LICENSE'), (0, 'nothing lost\n'))
        code, out = run('--lost', 'HEAD', 'LICENSE', '00-Guidelines/01-principles.md')
        self.assertEqual(code, 0)
        self.assertRegex(out, r'(?m)^date \d{4}-\d\d-\d\d: [1-9]\d* -> 0$')


class Run(unittest.TestCase):
    def test_sources(self):
        """--sources: a kind other than contest or reference; a planned row with only reference keys, an unknown key or none, and
        the rows that pass (a contest key among references, a detail after the key, a legacy path, a non-planned status); a link
        alone names no source."""
        src = ('# Sources\n\n## Source Keys\n\n| Key | Kind | Source |\n|---|---|---|\n| LC | contest | Library Checker |\n'
               '| CLRS | reference | Cormen et al. |\n| BOOST | reference | Boost |\n| ODD | catalog | a wrong kind |\n\n## Other\n\n| ZZ | contest | after the table |\n')
        rows = [('`001-a.hpp`', 'planned; CLRS, BOOST'), ('`002-b.hpp`', 'planned; CLRS, LC (problem x)'), ('`003-c.hpp`', 'planned; ZZ'),
                ('`004-d.hpp`', 'planned'), ('`005-e.hpp`', 'planned; legacy: `OLD/x.cpp`'), ('`006-f.hpp`', 'planned; [evidence](Docs/f.md)'), ('`010-j.hpp`', 'planned; see [x](y.md); LC'),
                ('`007-g.hpp`', 'partial; [evidence](Docs/g.md); missing: y'), ('`008-h.hpp`', 'verified; CLRS'), ('`009-i.hpp`', 'planned; LC')]
        inv = '## Basic\n\n| Header | Operations | Status |\n|---|---|---|\n' + ''.join(f'| {h} | op | {s} |\n' for h, s in rows)
        with tempfile.TemporaryDirectory(prefix='cp-consistency-sources-') as d:
            (Path(d) / 'sources.md').write_text(src)
            (Path(d) / 'index.md').write_text(inv)
            run = subprocess.run([sys.executable, str(VALIDATOR), '--sources', str(Path(d) / 'sources.md'), str(Path(d) / 'index.md')],
                                 capture_output=True, text=True)
        out = run.stdout.strip().splitlines()
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(out[0], 'Source key kind must be contest or reference (00-Guidelines/09-sources.md, Source Keys): ODD: catalog')
        self.assertEqual([l.rsplit(': ', 2)[-2:] for l in out[1:]],
                         [['`001-a.hpp`', 'planned; CLRS, BOOST'], ['`003-c.hpp`', 'planned; ZZ'], ['`004-d.hpp`', 'planned'],
                          ['`006-f.hpp`', 'planned; [evidence](Docs/f.md)']])
        self.assertTrue(all(l.startswith('Planned row names no contest source key') for l in out[1:]), out)

    def test_rows(self):
        """--rows: each status-cell fault and each repeated operation named once; the passing forms give nothing."""
        src = '# Sources\n\n## Source Keys\n\n| Key | Kind | Source |\n|---|---|---|\n| LC | contest | Library Checker |\n'
        rows = [('`001-a.hpp`', 'DSU: ctor, find, size', 'verified; [evidence](Docs/a.md)'),
                ('`002-b.hpp`', 'Fenwick: ctor (size), ctor (size), add', 'verified; LC'), ('`003-c.hpp`', 'f; g; f (x); f', 'planned; LC'),
                ('`004-d.hpp`', 'op', 'partial; missing: y'), ('`005-e.hpp`', 'op', 'planned; legacy: `OLD/nope.cpp`'),
                ('`006-f.hpp`', 'op', 'planned; legacy: `OLD/algorithms.cpp:31–574` (Mo, x), OLD/algorithms.cpp'),
                ('`007-g.hpp`', 'op', 'done; LC'), ('`008-h.hpp`', 'op', 'verified; XX (detail)'),
                ('`009-i.hpp`', 'A as B and C: ctor', 'verified; LC'), ('`010-j.hpp`', 'op', 'planned; legacy: ../../etc/hostname')]
        inv = '## Basic\n\n| Header | Operations | Status |\n|---|---|---|\n' + ''.join(f'| {h} | {o} | {s} |\n' for h, o, s in rows)
        with tempfile.TemporaryDirectory(prefix='cp-consistency-rows-') as d:
            (Path(d) / 'sources.md').write_text(src)
            (Path(d) / 'index.md').write_text(inv)
            run = subprocess.run([sys.executable, str(VALIDATOR), '--rows', str(Path(d) / 'sources.md'), str(Path(d) / 'index.md')],
                                 capture_output=True, text=True)
            out = [l.replace(str(Path(d) / 'index.md') + ': ', '') for l in run.stdout.strip().splitlines()]
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(out, [
            'Operation listed twice in one row (03-cpp.md, One API per Operation): `002-b.hpp`: Fenwick',
            'Operation listed twice in one row (03-cpp.md, One API per Operation): `003-c.hpp`: f',
            'Status cell names no evidence link, source key or legacy: path (02-structure.md, Inventory Contract): `004-d.hpp`',
            'Status legacy: entry names no tracked file: `005-e.hpp`: legacy: `OLD/nope.cpp`',
            'Status cell must start with a status word: `007-g.hpp`: done; LC',
            'Unknown source key (00-Guidelines/09-sources.md, Source Keys): `008-h.hpp`: XX (detail)',
            'Status legacy: entry names no tracked file: `010-j.hpp`: legacy: ../../etc/hostname'])

    def test_aggregates(self):
        """--aggregates: 998-basic.hpp includes the headers of the Basic rows that exist, 999-all.hpp every header that
        exists (a planned row's absent file, a Lite form and the aggregates apart), each once; each fault named."""
        index = ('## T\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `001-a.hpp` | Basic | a | verified |\n'
                 '| `002-b.hpp` | Advanced | b | verified |\n| `003-c.hpp` | Basic | c | planned |\n')
        inc = lambda *names: '#pragma once\n' + ''.join(f'#include "{n}"\n' for n in names)
        A = 'Aggregate 02-Data Structures/'
        cases = [(inc('001-a.hpp'), inc('001-a.hpp', '002-b.hpp'), []),
                 (inc(), inc('001-a.hpp', '002-b.hpp'), [A + '998-basic.hpp lacks 001-a.hpp (02-structure.md, Aggregates)']),
                 (inc('001-a.hpp', '002-b.hpp'), inc('998-basic.hpp', '002-b.hpp'),
                  [A + '998-basic.hpp includes 002-b.hpp, which it must not (02-structure.md, Aggregates)',
                   A + '999-all.hpp lacks 001-a.hpp (02-structure.md, Aggregates)',
                   A + '999-all.hpp includes 998-basic.hpp, which it must not (02-structure.md, Aggregates)']),
                 (inc('001-a.hpp', '001-a.hpp'), inc('001-a.hpp', '002-b.hpp', '002-b_lite.hpp'),
                  [A + '998-basic.hpp includes 001-a.hpp twice (02-structure.md, Aggregates)',
                   A + '999-all.hpp includes 002-b_lite.hpp, which it must not (02-structure.md, Aggregates)'])]
        with tempfile.TemporaryDirectory(prefix='cp-consistency-aggregates-') as d:
            folder = Path(d) / '02-Data Structures'
            folder.mkdir()
            (folder / '00-index.md').write_text(index)
            for n in ('001-a.hpp', '002-b.hpp', '002-b_lite.hpp'):
                (folder / n).write_text('#pragma once\n')
            for basic, everything, want in cases:
                with self.subTest(basic=basic, everything=everything):
                    (folder / '998-basic.hpp').write_text(basic)
                    (folder / '999-all.hpp').write_text(everything)
                    run = subprocess.run([sys.executable, str(VALIDATOR), '--aggregates', str(folder)], capture_output=True, text=True)
                    self.assertEqual((run.returncode, run.stdout.strip().splitlines()), (int(bool(want)), want or ['no aggregate violations']), run.stderr)

    def test_backlog_prefix(self):
        """--backlog: a backlog header's or module's prefix taken by another row of its folder fails; the row itself, another
        folder's row of that prefix and a free prefix pass."""
        backlog = ('# Backlog\n\n## 02-Data Structures\n\n| Header | Operations |\n|---|---|\n| `045-kinetic.hpp` | k |\n| `050-free.hpp` | f |\n'
                   '\n## 08-Python\n\n| Module | Operations |\n|---|---|\n| `045-succinct.py` | s |\n')
        with tempfile.TemporaryDirectory(prefix='cp-consistency-backlog-') as d:
            for folder, rows in (('02-Data Structures', ['045-other.hpp', '046-x.hpp']), ('08-Python', ['045-succinct.py', '046-y.py']),
                                 ('03-Geometry', ['050-z.hpp'])):
                (Path(d) / folder).mkdir()
                (Path(d) / folder / '00-index.md').write_text('| Header | Operations | Status |\n|---|---|---|\n' + ''.join(f'| `{r}` | op | planned |\n' for r in rows))
            (Path(d) / 'backlog.md').write_text(backlog)
            run = lambda *folders: subprocess.run([sys.executable, str(VALIDATOR), '--backlog', str(Path(d) / 'backlog.md'),
                                                   *(str(Path(d) / f / '00-index.md') for f in folders)], capture_output=True, text=True)
            r = run('02-Data Structures', '08-Python', '03-Geometry')
            self.assertEqual((r.returncode, r.stdout.splitlines()),
                             (1, ['Prefix of a backlog header reused (02-structure.md, Names): 02-Data Structures/045-kinetic.hpp: 02-Data Structures/045-other.hpp']))
            (Path(d) / '08-Python/00-index.md').write_text('| Module | Operations | Status |\n|---|---|---|\n| `045-other.py` | op | planned |\n')
            r = run('08-Python', '03-Geometry')
            self.assertEqual((r.returncode, r.stdout.splitlines()),
                             (1, ['Prefix of a backlog header reused (02-structure.md, Names): 08-Python/045-succinct.py: 08-Python/045-other.py']), 'a module too')

    def test_links(self):
        a = ['# Title', '', '## Package Checks', '', '## Same `Code` [Here](x.md)', '', '## Repeat', '', '## Repeat', '', '```text',
             '## Not a Heading', '```', '',
             '[a](b.md#mutation-testing) [b](#package-checks) [c](#same-code-here) [d](#repeat) [e](#repeat-1) '
             '[f](<b.md#mutation-testing>) [g](https://x.org/#Y) [h](c.hpp#L3) [o](b%20c.md#x-y) `[i](#zz)`',
             '[j](#repeat-2)', '[k](#not-a-heading)', '[l](missing.md#x)', '[m](b.md#nope)',
             '<tr><td><a href="#repeat">R</a></td><td><a href="b%20c.md#x-y">X</a> <a href="#nowhere">N</a> <a href="gone.hpp"><code>g</code></a></td></tr>']
        with tempfile.TemporaryDirectory() as d:
            for name, text in {'a.md': a, 'b.md': ['# B', '', '## Mutation Testing'], 'b c.md': ['## X Y'], 'c.hpp': [''], 'x.md': ['']}.items():
                (Path(d) / name).write_text('\n'.join(text) + '\n')
            run = lambda *f: subprocess.run([sys.executable, str(VALIDATOR), '--links', *f], capture_output=True, text=True, cwd=d)
            r = run('a.md')
            self.assertEqual((r.returncode, r.stdout.splitlines()),
                             (1, ['Broken link fragment: a.md:16 -> #repeat-2', 'Broken link fragment: a.md:17 -> #not-a-heading',
                                  'Broken link: a.md:18 -> missing.md', 'Broken link fragment: a.md:19 -> b.md#nope',
                                  'Broken link fragment: a.md:20 -> #nowhere', 'Broken link: a.md:20 -> gone.hpp']), r.stderr)
            r = run('b.md')
            self.assertEqual((r.returncode, r.stdout.strip()), (0, 'no broken links'), r.stderr)

    def test_home(self):
        # a clone works anywhere: /home/<name> starting a token or after a flag, '=', ':', ',', ';' or '/' is a home path
        cases = {'cd {H}alice': 1, '-I{H}alice/include': 1, '-isystem{H}a/x': 1, '"{H}a.b/c"': 1, 'file://{H}x': 1, 'x={H}bob': 1,
                 'PATH=/usr/bin:{H}u/bin': 1, '({H}c)': 1, 'https://example.com{H}x': 0, '~{H}y': 0, '{H}': 0, 'see /homework': 0,
                 'a{H}b': 0, 'docs{H}index.md': 0}
        cases = {k.replace('{H}', '/ho' 'me/'): v for k, v in cases.items()}  # split, so this file names no home path itself
        with tempfile.TemporaryDirectory() as d:
            files = []
            for k, (text, want) in enumerate(cases.items()):
                f = Path(d) / f'{k}-{want}.txt'
                f.write_text(f'before {text} after\n')
                files.append(f)
            run = subprocess.run([sys.executable, str(VALIDATOR), '--home', *map(str, files)], capture_output=True, text=True)
            self.assertEqual((run.returncode, run.stdout.split()), (1, [str(f) for f in files if f.stem.endswith('-1')]),
                             (run.stderr, {f.name: f.read_text() for f in files}))

    def test_row_of(self):
        paths = ['08-Python/005-x_lite.py', '04-Graphs/005-y_lite.hpp', '08-Python/005-x.py', '01-Core/02-debug_lite.hpp', '07-Strings/001-a_lite_b.hpp']
        run = subprocess.run([sys.executable, str(VALIDATOR), '--row-of', *paths], capture_output=True, text=True)
        self.assertEqual((run.returncode, run.stdout.split()),
                         (0, ['08-Python/005-x.py', '04-Graphs/005-y.hpp', '08-Python/005-x.py', '01-Core/02-debug.hpp', '07-Strings/001-a_lite_b.hpp']),
                         run.stderr)

    def test_inventory_shape(self):
        """--inventory: topic sections each with a table, its head the folder's (Core's Basic column, Python's Module)
        above its rows, a tier per row in Basic, Advanced, Esoteric order within its topic whatever the topic's place
        (Core: one of the four Basic values), prefixes of the folder's width; each violation once, and the passing shapes."""
        head = '| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
        good = ('# 02\n\nScope: x.\n\n## Trees\n\n' + head + '| `001-a.hpp` | Basic | a | planned |\n| `003-c.hpp` | Esoteric | c | planned |\n'
                '\n## Sets\n\n' + head + '| `002-b.hpp` | Basic | b | planned |\n')
        cases = [('02-Data Structures', good, []),
                 ('01-Core', '## Mod\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n| `03-x.hpp` | yes until mini exists | x | planned |\n', []),
                 ('08-Python', '## Io\n\n| Module | Tier | Operations | Status |\n|---|---|---|---|\n| `001-io.py` | Advanced | r | planned |\n', []),
                 ('02-Data Structures', good.replace('| `003-c.hpp` | Esoteric', '| `003-c.hpp` | Rare'), ['Tier cell must be one of Basic, Advanced, Esoteric: 02-Data Structures/003-c.hpp']),
                 ('02-Data Structures', good.replace('| `001-a.hpp` | Basic', '| `001-a.hpp` | Advanced').replace('| `003-c.hpp` | Esoteric', '| `003-c.hpp` | Basic'),
                  ['Tier order Basic, Advanced, Esoteric within topic Trees: 02-Data Structures']),
                 ('02-Data Structures', good.replace('## Sets', '## Trees'),
                  ['Repeated topic Trees (02-structure.md, Topics): 02-Data Structures',
                   'One table per topic (02-structure.md, Inventory Contract): 02-Data Structures: Trees',
                   'Tier order Basic, Advanced, Esoteric within topic Trees: 02-Data Structures']),
                 ('02-Data Structures', good.replace('## Trees\n\n', ''), ['Row outside a topic section (02-structure.md, Topics): 02-Data Structures/001-a.hpp',
                                                                       'Row outside a topic section (02-structure.md, Topics): 02-Data Structures/003-c.hpp']),
                 ('02-Data Structures', good.replace('| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `002',
                                                     '| Header | Operations | Status |\n|---|---|---|\n| `002').replace('| `002-b.hpp` | Basic | b', '| `002-b.hpp` | b'),
                  ['Inventory table head must be | Header | Tier | Operations | Status | (02-structure.md, Inventory Contract): 02-Data Structures: Sets',
                   'Tier cell must be one of Basic, Advanced, Esoteric: 02-Data Structures/002-b.hpp']),
                 ('08-Python', '## Io\n\n' + head + '| `001-io.py` | Basic | r | planned |\n',
                  ['Inventory table head must be | Module | Tier | Operations | Status | (02-structure.md, Inventory Contract): 08-Python: Io']),
                 ('02-Data Structures', good.replace('| `002-b.hpp` | Basic', '| `002-b.hpp` | Advanced'), []),  # a topic without Basic rows last
                 ('02-Data Structures', good.replace('| `001-a.hpp` | Basic', '| `001-a.hpp` | Advanced'),
                  ['A topic with Basic rows comes before one without (02-structure.md, Topics): 02-Data Structures']),
                 ('02-Data Structures', good + '\n' + head + '| `004-d.hpp` | Esoteric | d | planned |\n',
                  ['One table per topic (02-structure.md, Inventory Contract): 02-Data Structures: Sets']),
                 ('02-Data Structures', good.replace('`002-b.hpp`', '`02-b.hpp`').replace('`003-c.hpp`', '`001-c.hpp`'),
                  ['Row prefix needs 3 digits (02-structure.md, Names): 02-Data Structures/02-b.hpp', 'Repeated target prefix: 02-Data Structures']),
                 ('02-Data Structures', good + '\n## Notes\n\nProse.\n\n## Empty Topic\n',
                  ['Topic without a table (02-structure.md, Inventory Contract): 02-Data Structures: Notes',
                   'Topic without a table (02-structure.md, Inventory Contract): 02-Data Structures: Empty Topic']),
                 ('02-Data Structures', good.replace('## Sets\n\n' + head, '## Sets\n\n'),
                  ['Row before its table head (02-structure.md, Inventory Contract): 02-Data Structures/002-b.hpp',
                   'Topic without a table (02-structure.md, Inventory Contract): 02-Data Structures: Sets']),
                 ('01-Core', '## Mod\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n| `03-x.hpp` | maybe | x | planned |\n'
                  '| `04-y.hpp` | yes when implemented | y | planned |\n| `05-z.hpp` | no | z | planned |\n| `06-w.hpp` | yes | w | planned |\n',
                  ['Basic cell must be one of yes, no, yes when implemented, yes until mini exists (02-structure.md, Inventory Contract): 01-Core/03-x.hpp'])]
        with tempfile.TemporaryDirectory(prefix='cp-consistency-inventory-') as d:
            for folder, text, want in cases:
                with self.subTest(folder=folder, text=text):
                    (Path(d) / 'index.md').write_text(text)
                    run = subprocess.run([sys.executable, str(VALIDATOR), '--inventory', folder, str(Path(d) / 'index.md')], capture_output=True, text=True)
                    self.assertEqual((run.returncode, run.stdout.strip().splitlines()), (int(bool(want)), want or ['no inventory shape violations']), run.stderr)

    def test_bad_manifest(self):
        """Regression (SUP37): a manifest entry of a wrong shape ended the run in a traceback of a later reader, which hid
        plan.check's message; the run now reports it and stops (plan.py shape)."""
        code = ('import json, runpy, sys\nload = json.loads\n'
                'def bad(text, *a, **k):\n    d = load(text, *a, **k)\n'
                '    if isinstance(d, dict) and "retired" in d and "packages" in d: d["packages"][0]["support_targets"] = None\n    return d\n'
                'json.loads = bad\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name="__main__")\n')
        r = subprocess.run([sys.executable, '-c', code, str(VALIDATOR)], capture_output=True, text=True, cwd=VALIDATOR.parents[1])
        out = json.JSONDecoder().raw_decode(r.stdout)[0] if r.stdout.startswith('{') else {}
        self.assertEqual((r.returncode, list(out)), (1, ['errors', 'stopped']), r.stderr[-400:])
        self.assertTrue(any(e.startswith('Bad fields: ') and ': support_targets (' in e for e in out['errors']), out)

    def test_run(self):
        """A whole run on this checkout (B3, B4): errors first, counts by default, lists with --lists, the Markdown of git's list."""
        root = VALIDATOR.parents[1]
        runs = [subprocess.run([sys.executable, str(VALIDATOR), *flag], capture_output=True, text=True, cwd=root) for flag in ([], ['--lists'])]
        short, full = (json.JSONDecoder().raw_decode(r.stdout)[0] for r in runs)  # a capped caller adds a MEMORY line after it
        self.assertEqual(list(short)[:2], ['errors', 'skill_reattach'])
        self.assertEqual([r.returncode for r in runs], [int(bool(short['errors']))] * 2)
        checks = [r['targets'].pop('full_only_check') for r in (short, full)]  # its row count grows when another session indexes headers between the runs
        self.assertTrue(all(c.startswith(('checked', 'SKIP')) for c in checks), checks)
        for key in ('optimization_sweep_pending', 'mini_first_pending', 'name_collisions', 'lite_names_pending'):
            self.assertIsInstance(short[key], int, key)
            if key != 'mini_first_pending' or checks[0] == checks[1]:  # it holds that check's findings
                self.assertEqual(len(full[key]), short[key], key)
        self.assertEqual({k: v for k, v in full.items() if not isinstance(v, list) or k in ('errors', 'skill_reattach')},
                         {k: v for k, v in short.items() if not isinstance(v, int) or k not in full or not isinstance(full[k], list)})
        tracked = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z', '--', '*.md'], cwd=root, capture_output=True, text=True).stdout
        self.assertEqual(short['markdown_files'], len({p for p in tracked.split('\0') if p and (root / p).is_file()}))


if __name__ == '__main__':
    args = _00_tool_tests.parser(__doc__, random=False).parse_args()
    MODE = args.mode
    suite = _00_tool_tests.tests((Comments, Headers, Documents, Run), args.k)
    print(f'consistency checks: mode={MODE} tests={suite.countTestCases()}', flush=True)
    raise SystemExit(_00_tool_tests.run(suite, args.k))
