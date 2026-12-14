#!/usr/bin/env python3
"""Checks for the comment rules of 96-Local Testing/03-consistency.py on a converted header (03-cpp.md, Comments and Complexity Comments).

Every mode runs every test: a small fixture header with its evidence document in a temporary directory goes through `03-consistency.py --comments`,
once as written and once per planted fault. Oracle: the fixture and each fault are written by hand from the rule text, with the message the validator must print.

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
`### Internals` of the evidence document: missing while the header has tags, a tag without its Guard item or with two, a Guard item on an untagged
statement or on two tagged lines, an item without a note, a statement and a name the header does not hold -> test_internals;
a header outside CONVERTED under `--braces` keeps the cap and is not held to the shapes -> test_unconverted.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()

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

    def test_names(self):
        for new in ('R: r mod m, since 2026-12-04', 'R: r mod m, as P005 measured', 'R: r mod m, see 05-modint.md'):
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
        self.doc.unlink()
        self.path.write_text(FIXTURE)
        r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(self.path)], capture_output=True, text=True)
        self.assertIn('is missing', r.stdout)
        self.path.write_text(FIXTURE.replace(' // guard', ''))
        r = subprocess.run([sys.executable, str(VALIDATOR), '--comments', str(self.path)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, 'a header without tags needs no section: ' + r.stdout)

    def test_unconverted(self):
        old = '#pragma once\n// Returns zero, as measured on 2026-12-04.\n' + ''.join(f'inline int f{i}() {{ return 0; }}\n' for i in range(40))
        self.assertEqual(self.check(old, '--braces')[0], 0, 'a header outside CONVERTED is not held to the shapes')
        self.assertEqual(self.check(old)[0], 1, '--comments holds any file to them')
        code, out = self.check(old.replace('// Returns', '// One.\n// Two.\n// Returns'), '--braces')
        self.assertEqual(code, 1)
        self.assertIn('Comment cap', out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--mode', choices=('quick', 'full', 'stress'), default=os.environ.get('CP_TEST_MODE', 'full'))
    parser.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '42')), help='unused: no randomness')
    MODE = parser.parse_args().mode
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Comments)
    print(f'consistency checks: mode={MODE} tests={suite.countTestCases()}', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f'\033[{32 if ok else 31}m' if tty else '') + ('PASS' if ok else 'FAIL') + ('\033[0m' if tty else ''), flush=True)
    raise SystemExit(not ok)
