#!/usr/bin/env python3
"""Checks for 98-Team Notebook/05-dependencies.py and the include-edge rules of 00-Guidelines/13-Plan/plan.py.

quick: every fixture test (strip_cpp, includes, scan, closure, describe, chart, CLI), the compiler oracles (`$CXX -MM`
closure; the closure concatenated in typing order, quoted includes removed, compiles with `-fsyntax-only`) on a fixed
sample of 15 headers, every other repository oracle (scanner graph, typing order, line counts, describe text) on all
headers, the plan.py checks on a copy of the working tree, and 20 seeded random DAGs.
full: quick with both compiler oracles on every 01-07 header (thread pool; the compile oracle skips the 998/999
aggregates and admits its compiles within the memory cap in force, COMPILE_MB each) and 100 random DAGs.
stress: full with --rounds random DAGs (default 1000), each also written to disk and checked through headers(),
closure() and describe().
Oracles: an os.walk/line scanner for the include graph, the preprocessor's own dependency list for closures, an
iterative post-order and a fixed-point reachability set for random graphs, a newline count for line counts, and an
independent owner/edge computation for plan.py. Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED; CXX picks the
compiler (default g++). Failing tests print the seed, mode and retained fixture directory.

Feature map: headers -> test_headers_scan_*, test_repo_graph_matches_scanner; closure -> test_closure_*,
test_repo_mm_closure, test_repo_typing_order, test_random_dags; lines -> test_lines_count, test_repo_line_counts;
strip_cpp/includes -> test_strip_cpp_*, test_includes_*; scan/headers(found) -> test_headers_conditional_*;
describe -> test_describe_text, test_repo_describe, test_random_dags (stress: on disk); chart -> test_chart_*; CLI -> test_cli_*;
plan.py include_edges -> test_plan_include_edges_*; set keeps the order -> test_plan_set_keeps_order; check (undeclared edges,
late prerequisites, cycles, and each refusal on a mutated manifest, an entry without a string id and a target outside its folder among them) -> test_plan_check_*; doctor -> test_plan_doctor_fix_*; move -> test_plan_move_cli. The notebook page's JS tick handler is
run under node and in headless Chromium in 03-notebook_tester.py (explicit SKIP when either is absent).
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap
from _00_cpp_test_runner import Builder, cache_env, cached

_00_memory_cap.ensure()

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "98-Team Notebook" / "05-dependencies.py"
PLAN = ROOT / "00-Guidelines" / "13-Plan" / "plan.py"
CXX = os.environ.get("CXX", "g++")
COMPILE_MB = 1300  # one -fsyntax-only TU: the 05-Mathematics closure peaked at 1189 MB on g++-14 with C03's 07-modint.hpp (2026-11-27)
MODE, SEED, ROUNDS = "full", 42, 1000
SAMPLE = ["05-Mathematics/012-combinatorics_advanced.hpp", "03-Geometry/014-minimumenclosingcircle.hpp",
          "05-Mathematics/007-primality_factorization.hpp", "01-Core/19-poly.hpp", "05-Mathematics/999-all.hpp",
          "01-Core/01-template.hpp", "01-Core/07-modint.hpp", "01-Core/11-rational.hpp", "01-Core/999-all.hpp",
          "02-Data Structures/001-dsu.hpp", "02-Data Structures/999-all.hpp", "04-Graphs/999-all.hpp",
          "06-Miscellaneous/002-customhash.hpp", "07-Strings/999-all.hpp", "03-Geometry/998-basic.hpp"]
QUICK_SKIP = {"test_repo_mm_closure_all", "test_repo_compile_closure_all"}


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DEPS = load(TOOL, "dependencies_under_test")


def write(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))


def inc(*names: str) -> str:
    return "".join(f'#include "{n}"\n' for n in names)


def quoted_include(line: str) -> str | None:
    """`[ws]#[ws]include[ws]"x"` -> x, by successive prefix tests (no regex)."""
    rest = line.lstrip(" \t")
    if not rest.startswith("#"):
        return None
    rest = rest[1:].lstrip(" \t")
    if not rest.startswith("include"):
        return None
    rest = rest[7:].lstrip(" \t")
    return rest[1:rest.index('"', 1)] if rest.startswith('"') and '"' in rest[1:] else None


def scan(root: Path) -> dict[str, list[str]]:
    """Independent include scanner: os.walk, line prefix tests, os.path normalisation."""
    out = {}
    for top in sorted(p for p in root.iterdir() if p.is_dir() and re.fullmatch(r"0[1-7]-.*", p.name)):
        for current, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "97-Legacy"]
            for f in files:
                if not f.endswith(".hpp"):
                    continue
                rel = os.path.relpath(os.path.join(current, f), root)
                found = []
                for line in Path(current, f).read_text(encoding="utf-8").split("\n"):
                    if (name := quoted_include(line)) is not None:
                        found.append(os.path.normpath(os.path.join(os.path.dirname(rel), name)))
                out[rel.replace(os.sep, "/")] = [x.replace(os.sep, "/") for x in found]
    return out


def count_lines(path: Path) -> int:
    data = path.read_bytes()
    return data.count(b"\n") + (bool(data) and not data.endswith(b"\n"))


def post_order(graph, root):
    """Iterative DFS post-order oracle."""
    seen, order = {root}, []
    stack = [(root, iter(graph.get(root, [])))]
    while stack:
        node, it = stack[-1]
        for d in it:
            if d not in seen:
                seen.add(d)
                stack.append((d, iter(graph.get(d, []))))
                break
        else:
            stack.pop()
            order.append(node)
    return order


def reach(graph, root):
    """Fixed-point reachability oracle."""
    found, changed = {root}, True
    while changed:
        changed = False
        for u in list(found):
            for d in graph.get(u, []):
                if d not in found:
                    found.add(d)
                    changed = True
    return found


def describe_lines(root: Path, order: list[str]) -> list[str]:
    """Expected `describe` lines for a typing order: header line, one line per file, the extraction pointer."""
    total = sum(count_lines(root / h) for h in order)
    return ([f"{order[-1]}: {len(order)} files, {total} lines"] + [f"{count_lines(root / h):6}  {h}" for h in order]
            + ["Extract only what a name reaches: python3 '09-Contest Testing/10-grab.py' <name>"])


def mm(header: str) -> set[str]:
    """Repository files the preprocessor reads for one header (`-MM`, Make escapes undone)."""
    r = subprocess.run([*shlex.split(CXX), "-std=gnu++20", "-MM", "-MT", "x", "-x", "c++", header], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise AssertionError(f"{CXX} -MM {header} exited {r.returncode}: {r.stderr[-800:]}")
    text, toks, cur, i = r.stdout.replace("\\\n", " "), [], "", 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text) and text[i + 1] in " #":
            cur, i = cur + text[i + 1], i + 2
        elif text[i].isspace():
            toks, cur, i = toks + [cur] * bool(cur), "", i + 1
        else:
            cur, i = cur + text[i], i + 1
    toks += [cur] * bool(cur)
    if toks[:1] != ["x:"]:
        raise AssertionError(f"unexpected {CXX} -MM output for {header}: {r.stdout[:200]!r}")
    return {Path(os.path.normpath(ROOT / t)).relative_to(ROOT).as_posix() for t in toks[1:]}


class Base(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="deps-test-"))
        self.addCleanup(self.clean)

    def clean(self):
        result = self._outcome.result
        if any(t is self or getattr(t, "test_case", None) is self for t, _ in result.failures + result.errors):
            print(f"\nREPRO seed={SEED} mode={MODE} rounds={ROUNDS} CXX={CXX} test={self.id()} fixture={self.root}",
                  file=sys.stderr)
        else:
            shutil.rmtree(self.root)

    def assert_typing_order(self, graph, order, ctx=""):
        self.assertEqual(len(order), len(set(order)), f"duplicates {ctx}: {order}")
        pos = {h: i for i, h in enumerate(order)}
        for h in order:
            for d in graph.get(h, []):
                self.assertIn(d, pos, f"{ctx}: {h} includes {d}, missing from {order}")
                self.assertLess(pos[d], pos[h], f"{ctx}: {d} not before {h} in {order}")


CORE = {"01-Core/01-template.hpp": "#pragma once\n#include <bits/stdc++.h>\n",
        "01-Core/03-barrett.hpp": "#pragma once\n" + inc("01-template.hpp") + "struct B {};\n",
        "01-Core/05-montgomery.hpp": "#pragma once\n" + inc("01-template.hpp", "03-barrett.hpp") + "struct M {};\n" * 3,
        "01-Core/07-modint.hpp": "#pragma once\n" + inc("01-template.hpp", "03-barrett.hpp", "05-montgomery.hpp")
        + "// x\n" * 40,
        "01-Core/08-modintmini.hpp": "#pragma once\n" + inc("01-template.hpp") + "// m\n" * 5}


class Fixtures(Base):
    def test_headers_scan_normalisation_and_exclusions(self):
        write(self.root, {
            **CORE,
            "02-Data Structures/01-a.hpp": inc("../01-Core/01-template.hpp", "./sub/../02-b.hpp") + "#include <vector>\n"
            + '  #include "indented.hpp"\n#  include <set>\n// #include "commented.hpp"\n#include "01-a.hpp"\n',
            "02-Data Structures/02-b.hpp": inc("../01-Core/07-modint.hpp", "../01-Core/01-template.hpp"),
            "02-Data Structures/sub/deep/03-c.hpp": inc("../../../01-Core/01-template.hpp", "../../02-b.hpp", "../x.hpp"),
            "02-Data Structures/97-Legacy/04-old.hpp": inc("../01-a.hpp"),
            "03-Geometry/x/97-Legacy/05-old.hpp": inc("../../01-p.hpp"),
            "03-Geometry/01-p.hpp": "#pragma once\n",
            "03-Geometry/02-q.cpp": inc("01-p.hpp"),
            "03-Geometry/03-r.py": inc("01-p.hpp"),
            "08-Python/01-s.hpp": inc("x.hpp"),
            "09-Contest Testing/01-t.hpp": inc("x.hpp"),
            "00-Guidelines/01-u.hpp": "",
            "01-Core/CRLF.hpp": '#include "01-template.hpp"\r\n',
        })
        graph = DEPS.headers(self.root)
        self.assertEqual(graph["02-Data Structures/01-a.hpp"],
                         ["01-Core/01-template.hpp", "02-Data Structures/02-b.hpp", "02-Data Structures/indented.hpp",
                          "02-Data Structures/01-a.hpp"])
        self.assertEqual(graph["02-Data Structures/sub/deep/03-c.hpp"],
                         ["01-Core/01-template.hpp", "02-Data Structures/02-b.hpp", "02-Data Structures/sub/x.hpp"])
        self.assertEqual(graph["01-Core/CRLF.hpp"], ["01-Core/01-template.hpp"])
        self.assertEqual(graph, scan(self.root))
        for absent in ("02-Data Structures/97-Legacy/04-old.hpp", "03-Geometry/x/97-Legacy/05-old.hpp",
                       "08-Python/01-s.hpp", "09-Contest Testing/01-t.hpp", "00-Guidelines/01-u.hpp"):
            self.assertNotIn(absent, graph)
        self.assertFalse(any(h.endswith((".cpp", ".py")) for h in graph))

    def test_headers_scan_empty_root(self):
        self.assertEqual(DEPS.headers(self.root), {})
        self.assertEqual(DEPS.chart({}, "01-Core").splitlines(), ["flowchart LR",
                                                                  "%% 0 other headers in 01-Core include only the template"])

    def test_closure_chain_diamond_dedup(self):
        chain = {"a": ["b"], "b": ["c"], "c": []}
        self.assertEqual(DEPS.closure(chain, "a"), ["c", "b", "a"])
        self.assertEqual(DEPS.closure(chain, "c"), ["c"])
        diamond = {"a": ["b", "c", "b"], "b": ["d"], "c": ["d", "e"], "d": [], "e": ["d"]}
        self.assertEqual(DEPS.closure(diamond, "a"), ["d", "b", "e", "c", "a"])
        self.assert_typing_order(diamond, DEPS.closure(diamond, "a"))
        self.assertEqual(DEPS.closure({"a": ["x"]}, "a"), ["x", "a"])  # unknown include is a leaf
        self.assertEqual(DEPS.closure({}, "z"), ["z"])

    def test_lines_count(self):
        for name, text, n in (("e.hpp", "", 0), ("one.hpp", "x", 1), ("nl.hpp", "x\n", 1), ("two.hpp", "x\n\ny", 3),
                              ("crlf.hpp", "a\r\nb\r\n", 2), ("blank.hpp", "\n\n", 2), ("nonl.hpp", "a\nb", 2),
                              ("crlfnonl.hpp", "a\r\nb", 2), ("nl1.hpp", "\n", 1),
                              ("other-breaks.hpp", "a\fb\x0bc\x1cd\x85e\u2028f\n", 1),  # only \n ends a line
                              ("lone-cr.hpp", "a\rb\n", 1), ("cr-end.hpp", "a\r", 1)):
            write(self.root, {name: text})
            self.assertEqual(DEPS.lines(self.root, name), n, name)
            self.assertEqual(count_lines(self.root / name), n, name)

    def test_strip_cpp_keeps_layout_and_directives(self):
        text = ('#include "a.hpp" // keep\nint x = 1; // gone\n/* block\n spans */ int y;\nconst char *s = "/* no";\n'
                "char c = '\"'; int z = 1'000;\n#define M(a) \\\n  a /* m */\nauto r = R\"(raw // x)\";\n"
                '#define D 1 /* multi\n line */ + 2 "lit"\n#define S "/*"\n')
        for directives in (False, True):
            out = DEPS.strip_cpp(text, directives)
            self.assertEqual(len(out), len(text))
            self.assertEqual([i for i, c in enumerate(out) if c == "\n"], [i for i, c in enumerate(text) if c == "\n"])
            for gone in ("gone", "block", "spans", "/* no", "raw", "keep", "/* m */", "multi", "line */"):
                self.assertNotIn(gone, out, (directives, gone))
            for kept in ("int x = 1;", "int y;", "const char *s = \"", "int z = 1'000;", "auto r = R"):
                self.assertIn(kept, out, (directives, kept))
            for kept in ('#include "a.hpp"', "#define M(a) \\", "#define D 1", '+ 2 "lit"', '#define S "/*"'):
                self.assertEqual(kept in out, directives, (directives, kept))
            self.assertEqual("#" in out, directives)  # without directives every preprocessor line is blanked

    def test_strip_cpp_splices_and_unterminated(self):
        cases = ['#define MSG "a\\\nb"\nint f() { return 0; }\n', '#define S "abc\\', "#define T 'x\\\ny'\nint g;\n",
                 '#define F 1 // note \\\n  #include "z.hpp"\n#include "y.hpp"\n', '#define U "x', "#define C /* open"]
        for text in cases:
            for directives in (False, True):
                with self.subTest(text=text, directives=directives):
                    out = DEPS.strip_cpp(text, directives)
                    self.assertEqual(len(out), len(text))
                    self.assertEqual([i for i, c in enumerate(out) if c == "\n"], [i for i, c in enumerate(text) if c == "\n"])
        for directives in (False, True):
            self.assertIn("int f() { return 0; }", DEPS.strip_cpp(cases[0], directives))
            self.assertIn("int g;", DEPS.strip_cpp(cases[2], directives))
            self.assertNotIn("z.hpp", DEPS.strip_cpp(cases[3], directives))
            self.assertEqual('#include "y.hpp"' in DEPS.strip_cpp(cases[3], directives), directives)
        self.assertIn('"a\\\nb"', DEPS.strip_cpp(cases[0], True))  # literal kept whole on a directive line
        self.assertNotIn("a", DEPS.strip_cpp(cases[0], False).split("\n")[0])
        self.assertEqual(DEPS.includes(cases[3]), [("y.hpp", False)])

    def test_strip_cpp_directive_comment_regressions(self):
        # A block comment opened on a directive line hides the following lines (as the preprocessor does).
        self.assertEqual(DEPS.includes('#include "a.hpp" /* note\n#include "b.hpp"\n*/\nint x;\n'), [("a.hpp", False)])
        self.assertEqual(DEPS.includes('#include "x.hpp" // note\n'), [("x.hpp", False)])
        self.assertEqual(DEPS.includes('#define D /* a\n b */ 1\n#include "y.hpp"\n'), [("y.hpp", False)])
        write(self.root, {
            "05-Mathematics/01-hidden.hpp": '#include "../01-Core/03-barrett.hpp" /* old\nstruct XCompact {};\n*/\n',
            "05-Mathematics/02-define.hpp": '#include "../01-Core/03-barrett.hpp"\n#define S "/*"\nstruct YCompact {};\n',
            "05-Mathematics/03-both.hpp": '#include "../01-Core/03-barrett.hpp" /* old\nstruct XCompact {};\n*/\n'
                                          "struct ZCompact {};\n"})
        code = {h: DEPS.strip_cpp((self.root / h).read_text()) for h in DEPS.headers(self.root)}
        self.assertEqual({h: re.findall(r"\b\w+Compact\b", c) for h, c in code.items()},
                         {"05-Mathematics/01-hidden.hpp": [], "05-Mathematics/02-define.hpp": ["YCompact"],
                          "05-Mathematics/03-both.hpp": ["ZCompact"]})

    def test_includes_comments_literals_and_depth(self):
        text = ('#include "a.hpp"\n/* #include "b.hpp" */\n/*\n#include "c.hpp"\n*/\n// #include "d.hpp"\n'
                'const char *s = "/*";\n#include "e.hpp"\n#if 0\n#include "f.hpp"\n#ifdef X\n#include "g.hpp"\n#else\n'
                '#include "h.hpp"\n#endif\n#elif 1\n#include "i.hpp"\n#endif\n#include "j.hpp"\n  #include "k.hpp"\n'
                '#ifndef Y\n#  include "l.hpp"\n#include "m.hpp" // trailing\n  #  endif\n#include "n.hpp"\n'
                '#include <vector>\n\t#\tinclude\t"o.hpp"\n#include"p.hpp"\n')
        self.assertEqual(DEPS.includes(text), [("a.hpp", False), ("e.hpp", False), ("f.hpp", True), ("g.hpp", True),
                                               ("h.hpp", True), ("i.hpp", True), ("j.hpp", False), ("k.hpp", False),
                                               ("l.hpp", True), ("m.hpp", True), ("n.hpp", False), ("o.hpp", False),
                                               ("p.hpp", False)])
        self.assertEqual(DEPS.includes('  # include "w.hpp"\n'), [("w.hpp", False)])
        self.assertEqual(DEPS.includes('#define F 1 // note \\\n  #include "z.hpp"\n#include "y.hpp"\n'), [("y.hpp", False)])
        self.assertEqual(DEPS.includes(""), [])

    def test_headers_conditional_and_legacy_root(self):
        files = {"01-Core/01-template.hpp": "#pragma once\n",
                 "01-Core/02-debug.hpp": '#include "01-template.hpp"\n',
                 "02-Data Structures/01-a.hpp": '#include "../01-Core/01-template.hpp"\n#ifdef LOCAL\n'
                                                '#include "../01-Core/02-debug.hpp"\n#endif\n'}
        for base in (self.root, self.root / "97-Legacy" / "copy"):
            write(base, files)
            self.assertEqual(DEPS.headers(base), {"01-Core/01-template.hpp": [], "01-Core/02-debug.hpp": ["01-Core/01-template.hpp"],
                                                  "02-Data Structures/01-a.hpp": ["01-Core/01-template.hpp", "01-Core/02-debug.hpp"]})
            found = DEPS.scan(base)
            self.assertEqual(found, {"01-Core/01-template.hpp": [], "01-Core/02-debug.hpp": [("01-Core/01-template.hpp", False)],
                                     "02-Data Structures/01-a.hpp": [("01-Core/01-template.hpp", False),
                                                                     ("01-Core/02-debug.hpp", True)]})
            self.assertEqual(DEPS.headers(base, found), DEPS.headers(base))
            self.assertEqual(DEPS.headers(base, {"x.hpp": [("y.hpp", True)]}), {"x.hpp": ["y.hpp"]})
        write(self.root / "97-Legacy" / "copy", {"03-Geometry/97-Legacy/01-x.hpp": ""})
        self.assertNotIn("03-Geometry/97-Legacy/01-x.hpp", DEPS.headers(self.root / "97-Legacy" / "copy"))

    def describe_fixture(self):
        write(self.root, {
            **CORE,
            "05-Mathematics/01-x.hpp": inc("../01-Core/01-template.hpp", "../01-Core/03-barrett.hpp",
                                           "../01-Core/05-montgomery.hpp") + "inline int mulCompact(int a) { return a; }\n",
            "05-Mathematics/02-y.hpp": inc("../01-Core/01-template.hpp", "../01-Core/03-barrett.hpp",
                                           "../01-Core/07-modint.hpp") + "struct YCompact {};\n",
            "05-Mathematics/03-z.hpp": inc("../01-Core/01-template.hpp", "../01-Core/03-barrett.hpp") + "struct Z {};\n",
            "05-Mathematics/04-w.hpp": inc("../01-Core/01-template.hpp", "01-x.hpp") + "struct WCompact {};\n",
            "05-Mathematics/05-v.hpp": inc("../01-Core/01-template.hpp", "../01-Core/07-modint.hpp") + "// v\n",
        })
        return DEPS.headers(self.root)

    def test_describe_text(self):
        g = self.describe_fixture()
        t, b, m, mi = "01-Core/01-template.hpp", "01-Core/03-barrett.hpp", "01-Core/05-montgomery.hpp", "01-Core/07-modint.hpp"
        for h, order in (("05-Mathematics/01-x.hpp", [t, b, m, "05-Mathematics/01-x.hpp"]),  # a `*Compact` twin skips nothing
                         ("05-Mathematics/04-w.hpp", [t, b, m, "05-Mathematics/01-x.hpp", "05-Mathematics/04-w.hpp"]),
                         ("05-Mathematics/05-v.hpp", [t, b, m, mi, "05-Mathematics/05-v.hpp"]),  # no mini note
                         (t, [t])):
            with self.subTest(header=h):
                self.assertEqual(DEPS.closure(g, h), order)
                self.assertEqual(DEPS.describe(self.root, g, h).split("\n"), describe_lines(self.root, order))

    def chart_fixture(self):
        write(self.root, {
            **CORE,
            "06-Miscellaneous/02-hash.hpp": inc("../01-Core/01-template.hpp"),
            "03-Geometry/001-point.hpp": inc("../01-Core/01-template.hpp", "../01-Core/07-modint.hpp"),
            "03-Geometry/02-line.hpp": inc("../01-Core/01-template.hpp", "001-point.hpp", "../06-Miscellaneous/02-hash.hpp"),
            "03-Geometry/03-alone.hpp": inc("../01-Core/01-template.hpp"),
            "03-Geometry/04-alone.hpp": "",
            "03-Geometry/05-leaf.hpp": inc("../01-Core/01-template.hpp"),
            "03-Geometry/06-uses.hpp": inc("05-leaf.hpp"),
            "03-Geometry/sub/07-nested.hpp": inc("../001-point.hpp"),
            "03-Geometry/998-basic.hpp": inc("001-point.hpp", "02-line.hpp"),
            "03-Geometry/999-all.hpp": inc("998-basic.hpp", "03-alone.hpp"),
        })
        return DEPS.headers(self.root)

    def parse_chart(self, text):
        lines = text.splitlines()
        self.assertEqual(lines[0], "flowchart LR")
        labels, groups, edges, group = {}, {}, set(), None
        for line in lines[1:-1]:
            if m := re.fullmatch(r'  subgraph g(\d\d)\["([^"]+)"\]', line):
                self.assertIsNone(group, line)
                group = m[2]
                self.assertEqual(m[1], group[:2])
                self.assertNotIn(group, groups)
                groups[group] = []
            elif line == "  end":
                self.assertIsNotNone(group)
                group = None
            elif m := re.fullmatch(r'    (n\d+)\["([^"]+)"\]', line):
                self.assertNotIn(m[1], labels)
                labels[m[1]] = f"{group}/{m[2]}"
                groups[group].append(m[1])
            elif m := re.fullmatch(r"  (n\d+) --> (n\d+)", line):
                edges.add((labels[m[1]], labels[m[2]]))
            else:
                self.fail(f"unexpected chart line {line!r}")
        self.assertIsNone(group)
        return labels, groups, edges, lines[-1]

    def test_chart_edges_groups_and_isolated_count(self):
        g = self.chart_fixture()
        own = [h for h in g if h.startswith("03-Geometry/")]
        labels, groups, edges, tail = self.parse_chart(DEPS.chart(g, "03-Geometry"))
        want = {(h, d) for h in own if not re.match(r"03-Geometry/99[89]-", h) for d in g[h] if d != DEPS.TEMPLATE}
        self.assertEqual(edges, want)
        self.assertEqual(set(labels.values()), {x for e in want for x in e})
        self.assertNotIn(DEPS.TEMPLATE, labels.values())
        self.assertFalse(any("/998-" in x or "/999-" in x for x in labels.values()))
        self.assertEqual(set(groups), {"03-Geometry", "01-Core", "06-Miscellaneous"})
        self.assertEqual(list(groups)[0], "03-Geometry")
        alone = {"03-Geometry/03-alone.hpp", "03-Geometry/04-alone.hpp"}
        self.assertEqual(tail, f"%% {len(alone)} other headers in 03-Geometry include only the template")
        labels, _, edges, tail = self.parse_chart(DEPS.chart(g, "01-Core"))
        self.assertEqual(edges, {(h, d) for h in CORE for d in g[h] if d != DEPS.TEMPLATE})
        alone = set(CORE) - set(labels.values())
        self.assertEqual(alone, {DEPS.TEMPLATE, "01-Core/08-modintmini.hpp"})
        self.assertEqual(tail, "%% 2 other headers in 01-Core include only the template")
        node = next(iter(labels))
        plain, linked = DEPS.chart(g, "01-Core"), DEPS.chart(g, "01-Core", {labels[node]: "x.html", "03-Geometry/none.hpp": "y.html"})
        self.assertEqual(sorted(linked.splitlines()), sorted([*plain.splitlines(), f'  click {node} "x.html"']))

    def run_cli(self, *args, root=None):
        return subprocess.run([sys.executable, str(root or ROOT) + "/98-Team Notebook/05-dependencies.py", *args],
                              cwd=self.root, capture_output=True, text=True, timeout=60)

    def test_cli_fixture_exit_codes_and_output(self):
        g = self.chart_fixture()
        write(self.root, {"98-Team Notebook/05-dependencies.py": TOOL.read_text(encoding="utf-8")})
        r = self.run_cli("closure", "03-Geometry/02-line.hpp", root=self.root)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertEqual(r.stdout, DEPS.describe(self.root, g, "03-Geometry/02-line.hpp") + "\n")
        r = self.run_cli("closure", root=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "\n\n".join(DEPS.describe(self.root, g, h) for h in g) + "\n")
        r = self.run_cli("closure", "03-Geometry/02-line.hpp", "03-Geometry/nope.hpp", "x.hpp", root=self.root)
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("Unknown header", r.stderr)
        self.assertIn("03-Geometry/nope.hpp, x.hpp", r.stderr)
        r = self.run_cli("chart", "03-Geometry", root=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "%% 03-Geometry\n" + DEPS.chart(g, "03-Geometry") + "\n")
        r = self.run_cli("chart", root=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(re.findall(r"^%% (0\d-[^\n]+)$", r.stdout, re.M), ["01-Core", "03-Geometry", "06-Miscellaneous"])
        for bad in (["chart", "09-Nope"], ["chart", "03-Geometry", "03-Geo"]):
            r = self.run_cli(*bad, root=self.root)
            self.assertEqual((r.returncode, r.stdout), (1, ""), bad)
            self.assertIn("Unknown folder: " + bad[-1], r.stderr)
        self.assertEqual(self.run_cli(root=self.root).returncode, 2)
        self.assertEqual(self.run_cli("bogus", root=self.root).returncode, 2)

    def test_cli_repository(self):
        g = DEPS.headers(ROOT)
        h = "05-Mathematics/007-primality_factorization.hpp"
        r = self.run_cli("closure", h)
        self.assertEqual((r.returncode, r.stdout), (0, DEPS.describe(ROOT, g, h) + "\n"), r.stderr)
        r = self.run_cli("chart")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(re.findall(r"^flowchart LR$", r.stdout, re.M)), len({x.split("/")[0] for x in g}))
        self.assertEqual(self.run_cli("closure", "05-Mathematics/07-nope.hpp").returncode, 1)

    def test_random_dags(self):
        rounds = ROUNDS if MODE == "stress" else 100 if MODE == "full" else 20
        rng = random.Random(SEED)
        for case in range(rounds):
            n = rng.randint(1, 14)
            names = [f"h{i}" for i in range(n)]
            graph = {names[i]: [names[rng.randrange(i)] for _ in range(rng.randint(0, min(i, 5)) if i else 0)]
                     for i in range(n)}
            root = names[rng.randrange(n)]
            with self.subTest(seed=SEED, case=case, graph=graph, root=root):
                got = DEPS.closure(graph, root)
                self.assertEqual(set(got), reach(graph, root))
                self.assertEqual(got, post_order(graph, root))
                self.assertEqual(got[-1], root)
                self.assert_typing_order(graph, got, f"case {case}")
            if MODE == "stress":
                self.random_disk(rng, case)

    def random_disk(self, rng, case):
        """Random on-disk fixture: headers(), closure() and describe() against the oracles above."""
        base = self.root / f"r{case}"
        names = ["01-Core/01-template.hpp", "01-Core/03-barrett.hpp", "01-Core/07-modint.hpp", "01-Core/08-modintmini.hpp"]
        names += [f"0{rng.choice('2345')}-F/{i:02}-h.hpp" for i in range(10, 10 + rng.randint(1, 8))]
        files = {}
        for i, h in enumerate(names):
            deps = sorted({names[rng.randrange(i)] for _ in range(rng.randint(0, min(i, 4)))}) if i else []
            body = "".join(f'#include "{os.path.relpath(d, os.path.dirname(h))}"\n' for d in deps)
            files[h] = body + "// pad\n" * rng.randint(0, 30) + ("inline int fCompact() { return 0; }\n" if rng.random() < 0.5 else "")
        write(base, files)
        g = DEPS.headers(base)
        self.assertEqual(g, scan(base))
        for h in g:
            with self.subTest(seed=SEED, case=case, header=h, fixture=str(base)):
                order = post_order(g, h)
                self.assertEqual(DEPS.closure(g, h), order)
                self.assertEqual(DEPS.describe(base, g, h).split("\n"), describe_lines(base, order))


class Repository(Base):
    graph = DEPS.headers(ROOT)

    def test_repo_graph_matches_scanner(self):
        self.assertEqual(self.graph, scan(ROOT))
        self.assertGreater(len(self.graph), 100)
        for h in SAMPLE:
            self.assertIn(h, self.graph)

    def check_mm(self, hs):
        if not shutil.which((shlex.split(CXX) or [""])[0]):
            self.skipTest(f"SKIP compiler {CXX} not found")
        with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
            for h, files in zip(hs, pool.map(mm, hs)):
                with self.subTest(header=h, CXX=CXX):
                    c = DEPS.closure(self.graph, h)
                    self.assertEqual(files, set(c), f"{CXX} -std=gnu++20 -MM -x c++ '{h}': only preprocessor "
                                     f"{sorted(files - set(c))}, only closure {sorted(set(c) - files)}")

    def test_repo_mm_closure_sample(self):
        self.check_mm(SAMPLE)

    def test_repo_mm_closure_all(self):
        self.check_mm(sorted(set(self.graph) - set(SAMPLE)))

    def check_compile(self, hs):
        if not shutil.which((shlex.split(CXX) or [""])[0]):
            self.skipTest(f"SKIP compiler {CXX} not found")
        hs = [h for h in hs if not re.search(r"/99[89]-", h)]
        builder = Builder(shlex.split(CXX), self.root)  # admits compiles within the cap in force: one at a time under the pre-flight's

        def run(h):
            order = DEPS.closure(self.graph, h)
            tu = "".join(f'#line 1 "{x}"\n' + re.sub(r'^[ \t]*#[ \t]*(include[ \t]*"[^"\n]+"|pragma[ \t]+once\b).*$', "",
                                                    (ROOT / x).read_text(encoding="utf-8"), flags=re.M) + "\n"
                         for x in order)
            name = hashlib.sha1(tu.encode()).hexdigest()[:20] + ".cpp"  # named by content, so an unchanged TU hits ccache
            Path(self.root, name).write_text(tu, encoding="utf-8")
            command = [*cached(shlex.split(CXX)), "-std=gnu++20", "-fsyntax-only", "-x", "c++", name]
            with builder.admitted(COMPILE_MB):
                return order, command, subprocess.run(command, cwd=self.root, capture_output=True, text=True, timeout=600, env=cache_env())
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
            for h, (order, command, r) in zip(hs, pool.map(run, hs)):
                with self.subTest(header=h, CXX=CXX):
                    self.assertEqual(r.returncode, 0, f"typing order {order} does not compile as one TU "
                                     f"(in {self.root}: {shlex.join(command)}):\n{r.stderr[-1500:]}")
        print(f"compile oracle: {len(hs)} TUs with {CXX}", file=sys.stderr, flush=True)

    def test_repo_compile_closure_sample(self):
        self.check_compile(SAMPLE)

    def test_repo_compile_closure_all(self):
        self.check_compile(sorted(set(self.graph) - set(SAMPLE)))

    def test_repo_typing_order(self):
        for h in self.graph:
            c = DEPS.closure(self.graph, h)
            with self.subTest(header=h):
                self.assertEqual(c[-1], h)
                self.assertEqual(set(c), reach(self.graph, h))
                self.assert_typing_order(self.graph, c, ctx=h)

    def test_repo_line_counts(self):
        for h in self.graph:
            self.assertEqual(DEPS.lines(ROOT, h), count_lines(ROOT / h), h)

    def test_repo_describe(self):
        for h in self.graph:
            with self.subTest(header=h):
                self.assertEqual(DEPS.describe(ROOT, self.graph, h).split("\n"),
                                 describe_lines(ROOT, post_order(self.graph, h)))


def copy_tree(dst: Path) -> None:
    # only files git lists: the git-ignored caches (.judge-cache) hold gigabytes and /tmp may be RAM
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT,
                            capture_output=True, text=True, check=True).stdout.split("\0")
    for rel in filter(None, listed):
        src = ROOT / rel
        if rel.split("/")[0] in ("OLD", "95-Resources") or not os.path.lexists(src):
            continue
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst / rel, follow_symlinks=False)


class PlanRules(Base):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="deps-plan-")
        cls.copy = Path(cls.temp.name) / "library copy"
        copy_tree(cls.copy)
        cls.saved = {n: (cls.copy / n).read_bytes() for n in ("00-Guidelines/13-Plan/packages.json", "01-prompts.md")}
        cls.plan = load(cls.copy / "00-Guidelines/13-Plan/plan.py", "plan_under_test")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        super().setUp()
        self.restore()

    def restore(self):
        for n, data in self.saved.items():
            (self.copy / n).write_bytes(data)

    def json(self):
        return json.loads((self.copy / "00-Guidelines/13-Plan/packages.json").read_text())

    def dump(self, data):
        (self.copy / "00-Guidelines/13-Plan/packages.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    def oracle(self):
        """Independent include edges between owner packages, and the declared prerequisites."""
        data = self.json()
        owner = {t: p["id"] for p in data["packages"] for t in p["targets"]}
        edges = {(owner[h], owner[d], h, d) for h, ds in scan(self.copy).items() if h in owner for d in ds
                 if d in owner and owner[d] != owner[h]}
        return data, edges, {p["id"]: p["prerequisites"] for p in data["packages"]}

    def render(self):
        (self.copy / "01-prompts.md").write_text(self.plan.rendered_file(self.copy, self.plan.load(self.copy)))

    def cli(self, *args):
        return subprocess.run([sys.executable, str(self.copy / "00-Guidelines/13-Plan/plan.py"), *args],
                              capture_output=True, text=True, timeout=300)

    def test_plan_check_real_copy_passes(self):
        self.assertEqual(self.plan.check(self.copy), [])
        r = self.cli("check")
        self.assertEqual((r.returncode, r.stdout), (0, "plan check: ok\n"), r.stderr)

    def test_plan_include_edges_oracle(self):
        data, edges, pre = self.oracle()
        got = self.plan.include_edges(self.copy, data)
        self.assertEqual(self.plan.include_edges(self.copy, data, self.plan.dependencies(self.copy).scan(self.copy)), got)
        self.assertEqual(len(got), len(set(got)))
        self.assertEqual(set(got), edges)
        self.assertGreater(len(edges), 0)
        for p, d, _, _ in edges:
            self.assertIn(d, pre[p])

    def pairs(self):
        """Include-derived (package, prerequisite) pairs: (edges per pair, single-edge pairs, pairs also reachable transitively)."""
        _, edges, pre = self.oracle()
        count = {}
        for p, d, h, i in edges:
            count.setdefault((p, d), []).append((h, i))

        def via(p, d):
            seen, todo = set(), [x for x in pre[p] if x != d]
            while todo:
                x = todo.pop()
                if x not in seen:
                    seen.add(x)
                    todo += pre[x]
            return d in seen
        return count, sorted(p for p in count if len(count[p]) == 1), sorted(p for p in count if via(*p))

    def remove(self, pairs):
        data = self.json()
        for p, d in pairs:
            next(x for x in data["packages"] if x["id"] == p)["prerequisites"].remove(d)
        self.dump(data)

    def undeclared(self, errors):
        out = set()
        for e in errors:
            m = re.fullmatch(r"Undeclared include edge: (.+) -> (.+); add (\S+) to the prerequisites of (\S+) "
                             r"\(plan\.py doctor --fix\)", e)
            self.assertIsNotNone(m, f"unexpected check error: {e}")
            out.add((m[4], m[3], m[1], m[2]))
        return out

    def test_plan_check_undeclared_include_edge(self):
        count, single, transitive = self.pairs()
        self.assertTrue(single and transitive, "fixture repository lacks single-edge or transitive include pairs")
        first = next((p for p in single if p not in transitive), single[0])
        chosen = [first, next(p for p in transitive if p != first)]
        for pair in chosen:
            with self.subTest(pair=pair, transitive=pair in transitive):
                self.restore()
                self.remove([pair])
                errors = self.plan.check(self.copy)
                self.assertEqual(len(errors), len(count[pair]), errors)
                self.assertEqual(self.undeclared(errors), {(*pair, h, i) for h, i in count[pair]})
        self.assertEqual(len(count[first]), 1)

    def test_plan_doctor_fix_restores_prerequisites(self):
        _, single, transitive = self.pairs()
        pairs = sorted({single[0], transitive[-1]})
        self.remove(pairs)
        before = (self.copy / "00-Guidelines/13-Plan/packages.json").read_bytes()
        _, fixed = self.plan.doctor(self.copy, fix=False)
        self.assertEqual(fixed, [])
        self.assertEqual((self.copy / "00-Guidelines/13-Plan/packages.json").read_bytes(), before)
        _, fixed = self.plan.doctor(self.copy, fix=True)
        self.assertEqual(fixed[0], f"Added {len(pairs)} include-derived prerequisites: " + ", ".join(f"{p} -> {d}" for p, d in pairs))
        original = json.loads(self.saved["00-Guidelines/13-Plan/packages.json"])
        for new, old in zip(self.json()["packages"], original["packages"]):
            self.assertEqual(set(new["prerequisites"]), set(old["prerequisites"]), new["id"])
        self.assertEqual(self.plan.check(self.copy), [])
        self.assertEqual(self.plan.doctor(self.copy, fix=True)[1], [])  # idempotent

    def shift(self, mover, before):
        """Place mover right before `before` in the manifest by hand; returns the new order."""
        data = self.json()
        pl = data["packages"]
        item = next(p for p in pl if p["id"] == mover)
        pl.remove(item)
        pl.insert(next(i for i, p in enumerate(pl) if p["id"] == before), item)
        self.dump(data)
        self.render()
        return [p["id"] for p in pl]

    def set_status(self, ident, status):
        data = self.json()
        next(p for p in data["packages"] if p["id"] == ident)["status"] = status
        self.dump(data)
        self.render()

    def late_oracle(self):
        """Expected late errors: a prerequisite after its package while neither is verified."""
        data, _, pre = self.oracle()
        ids = [p["id"] for p in data["packages"]]
        status = {p["id"]: p["status"] for p in data["packages"]}
        return sorted(f"Prerequisite after its package: {p} -> {d} (plan.py move)" for p in pre for d in pre[p]
                      if ids.index(d) > ids.index(p) and "verified" not in (status[d], status[p]))

    def edge(self, sp, sd):
        data, _, pre = self.oracle()
        status = {p["id"]: p["status"] for p in data["packages"]}
        return next((p, d) for p in pre for d in sorted(pre[p]) if sp(status[p]) and sd(status[d]))

    def test_plan_check_late_only_while_both_open(self):
        verified = lambda s: s == "verified"
        scenarios = [("both open", self.edge(lambda s: s == "planned", lambda s: not verified(s)), None, True),
                     ("package planned, prerequisite verified", self.edge(lambda s: s == "planned", verified), None, False),
                     ("both verified", self.edge(verified, verified), None, False),
                     ("package verified, prerequisite in-progress", self.edge(verified, verified), "in-progress", False)]
        for label, (mover, before), prereq_status, error in scenarios:
            with self.subTest(label, mover=mover, before=before):
                self.restore()
                self.shift(mover, before)
                if prereq_status:
                    self.set_status(before, prereq_status)
                errors = self.plan.check(self.copy)
                self.assertEqual(sorted(errors), self.late_oracle())
                self.assertEqual(f"Prerequisite after its package: {mover} -> {before} (plan.py move)" in errors, error, errors)

    def test_plan_move_cli(self):
        ids = [p["id"] for p in self.json()["packages"]]
        mover, before = self.edge(lambda s: s == "planned", lambda s: s != "verified")
        r = self.cli("move", mover, "--before", before)  # an open package before its open prerequisite: refused, unchanged
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"Prerequisite after its package: {mover} -> {before}", r.stderr)
        self.assertEqual((self.copy / "00-Guidelines/13-Plan/packages.json").read_bytes(), self.saved["00-Guidelines/13-Plan/packages.json"])
        mover, before = self.edge(lambda s: s == "verified", lambda s: s == "verified")
        r = self.cli("move", mover, "--before", before)  # a verified pair may be inverted: only the mover changes place
        self.assertEqual(r.returncode, 0, r.stderr)
        want = [x for x in ids if x != mover]
        want.insert(want.index(before), mover)
        self.assertEqual([p["id"] for p in self.json()["packages"]], want)
        self.assertEqual(self.plan.check(self.copy), [])  # re-rendered
        r = self.cli("move", mover, "--after", ids[ids.index(mover) - 1] if ids.index(mover) else ids[1])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([p["id"] for p in self.json()["packages"]], ids if ids.index(mover) else want)
        for bad in ((mover, "--before", mover), (mover, "--before", before, "--after", before), ("NOPE01", "--before", before)):
            self.assertNotEqual(self.cli("move", *bad).returncode, 0, bad)

    def test_plan_set_keeps_order(self):
        data, _, pre = self.oracle()
        status = {p["id"]: p["status"] for p in data["packages"]}
        ids = [p["id"] for p in data["packages"]]
        mover = [p for p in ids if status[p] == "planned" and all(status[d] == "verified" for d in pre[p])][-1]
        r = self.cli("set", mover, "in-progress", "--note", "testing")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([p["id"] for p in self.json()["packages"]], ids, "set never reorders")
        self.assertEqual(self.plan.check(self.copy), [])

    def add_prerequisite(self, pid, prereq):
        data = self.json()
        next(x for x in data["packages"] if x["id"] == pid)["prerequisites"].append(prereq)
        self.dump(data)

    def cycle_nodes(self, errors):
        errors = [e for e in errors if "cycle" in e]  # the injected edge may also be scheduled late
        self.assertEqual(len(errors), 1, errors)
        m = re.fullmatch(r"Prerequisite cycle: (.+)", errors[0])
        self.assertIsNotNone(m, errors)
        nodes = m[1].split(" -> ")
        pre = {p["id"]: p["prerequisites"] for p in self.json()["packages"]}
        self.assertEqual(nodes[0], nodes[-1])
        self.assertEqual(len(nodes) - 1, len(set(nodes)))
        for x, y in zip(nodes, nodes[1:]):
            self.assertIn(y, pre[x], f"{x} -> {y} is not a prerequisite edge")
        return set(nodes)

    def test_plan_check_cycles(self):
        self.assertFalse([e for e in self.plan.check(self.copy) if "cycle" in e])
        _, _, pre = self.oracle()
        a, b = next((a, b) for a in sorted(pre) for b in pre[a])
        self.add_prerequisite(b, a)  # a -> b exists: a 2-cycle
        self.assertEqual(self.cycle_nodes(self.plan.check(self.copy)), {a, b})
        self.restore()
        paths = {}

        def count(x, target):  # number of prerequisite paths x ->* target (the real graph is acyclic)
            if (x, target) not in paths:
                paths[x, target] = 1 if x == target else sum(count(y, target) for y in pre[x])
            return paths[x, target]
        a, b, c = next((a, b, c) for a in sorted(pre) for b in pre[a] for c in pre[b] if len({a, b, c}) == 3 and count(a, c) == 1)
        self.add_prerequisite(c, a)
        self.assertEqual(self.cycle_nodes(self.plan.check(self.copy)), {a, b, c})

    def test_plan_check_refusals(self):
        """Each refusal of check() on a mutated copy of the real manifest: the expected message is reported."""
        def entry(data, pred):
            return next(p for p in data["packages"] if pred(p))
        verified = lambda p: p["status"] == "verified" and p["targets"]
        planned = lambda p: p["status"] == "planned" and p["targets"] and not p["prerequisites"]
        step = lambda p: "command" in p

        def owned_twice(d):
            entry(d, planned)["targets"].append(entry(d, verified)["targets"][0])

        def add_field(d):
            entry(d, verified)["phase"] = "x"
        cases = [
            ("Duplicate package ids", lambda d: d["packages"].append(dict(d["packages"][0]))),
            ("Bad retired", lambda d: d.__setitem__("retired", [d["packages"][0]["id"]])),
            ("Bad fields", add_field),
            ("Bad fields", lambda d: entry(d, verified).pop("note")),
            ("Bad fields", lambda d: entry(d, verified).pop("id")),
            ("Bad fields", lambda d: entry(d, verified).__setitem__("id", 7)),
            ("Target outside its package's folder", lambda d: entry(d, lambda p: p["folder"] == "02-Data Structures" and p["targets"])["targets"].__setitem__(
                0, next(t for p in d["packages"] for t in p["targets"] if t.startswith("05-Mathematics/")))),
            ("Bad id or folder", lambda d: entry(d, lambda p: p["folder"] == "02-Data Structures").__setitem__("id", "GE999")),
            ("Bad id or folder", lambda d: entry(d, planned).__setitem__("folder", "10-Nowhere")),
            ("A step owns no targets", lambda d: entry(d, step).__setitem__("targets", ["01-Core/01-template.hpp"])),
            *(("Bad manifest", lambda d, k=k, v=v: d.__setitem__(k, v)) for k, v in (
                ("packages", None), ("statuses", None), ("statuses", ["planned", "in-progress", "verified", 7]), ("models", []),
                ("models", {"opus": None}), ("retired", None), ("phases", []))),
            ("Bad manifest", lambda d: d.pop("retired")),
            ("Bad manifest", lambda d: d["packages"].append(7)),
            ("Bad retired", lambda d: d.__setitem__("retired", [[]])),
            *(("Bad followups", lambda d, v=v, w=w: entry(d, w).__setitem__("followups", v)) for v in (7, None, [7]) for w in (verified, planned)),
            ("Bad model", lambda d: [p.__setitem__("model", "gpt") for p in d["packages"]]),
            ("Support target held 2 times", lambda d: entry(d, lambda p: p["targets"] and not p["support_targets"])["support_targets"].append(
                entry(d, lambda p: p["support_targets"])["support_targets"][0])),
            ("Missing support target", lambda d: entry(d, planned)["support_targets"].append("05-Mathematics/990-nope.hpp")),
            *(("Missing evidence", lambda d, v=v: entry(d, verified)["evidence"].append(v)) for v in ("", ".")),
            *(("Bad fields", lambda d, k=k, v=v: entry(d, planned).__setitem__(k, v)) for k, v in (
                ("targets", None), ("support_targets", None), ("prerequisites", None), ("tiers", "Core"), ("evidence", [7]), ("prerequisites", [[]]),
                ("evidence", ["a", "a"]), ("command", 7), ("command", ""), ("label", "a\nb"), ("label", " "), ("folder", []), ("status", []), ("note", None))),
            ("Bad size", lambda d: entry(d, planned).__setitem__("size", "XXL")),
            ("Missing evidence", lambda d: entry(d, verified)["evidence"].append(str(self.copy / "01-prompts.md"))),
            ("Bad target", lambda d: entry(d, planned)["targets"].append("05-Mathematics/nope.hpp")),
            ("Bad target", lambda d: entry(d, planned)["support_targets"].append(".claude/hooks/shell.py")),
            ("Unknown/self prerequisite", lambda d: entry(d, planned)["prerequisites"].append("ZZ99")),
            ("Unknown/self prerequisite", lambda d: (lambda p: p["prerequisites"].append(p["id"]))(entry(d, planned))),
            ("Bad status", lambda d: entry(d, planned).__setitem__("status", "done")),
            ("Bad model", lambda d: entry(d, planned).__setitem__("model", "gpt")),
            ("Bad followups", lambda d: entry(d, planned).__setitem__("followups", [])),
            ("Bad followups", lambda d: entry(d, planned).__setitem__("followups", ["a", "a"])),
            ("Bad followups", lambda d: entry(d, planned).__setitem__("followups", ["a\nb"])),
            ("Missing evidence", lambda d: entry(d, verified)["evidence"].append("nowhere/missing.md")),
            ("Inventory target owned 2 times", owned_twice),
            ("Package target not in any inventory", lambda d: entry(d, planned)["targets"].append("05-Mathematics/990-nope.hpp")),
            ("Tier mismatch", lambda d: entry(d, planned).__setitem__("tiers", ["Nowhere"])),
            ("Verified ", lambda d: entry(d, planned).__setitem__("status", "verified")),
        ]
        for message, mutate in cases:
            with self.subTest(message, mutate=mutate):
                self.restore()
                data = self.json()
                mutate(data)
                self.dump(data)
                errors = self.plan.check(self.copy)
                self.assertTrue(any(e.startswith(message) for e in errors), errors[:5])
        self.restore()
        data = self.json()
        shown = re.findall(r"\*\*([A-Z]+\d+)\*\*", (self.copy / "01-prompts.md").read_text())
        entry(data, lambda p: p["id"] == shown[0])["label"] += " (relabelled)"  # shown in the queue, not re-rendered
        self.dump(data)
        self.assertEqual(self.plan.check(self.copy), ["01-prompts.md plan block out of sync; run plan.py render"])

    def test_plan_check_conditional_include(self):
        data, _, _ = self.oracle()
        owned = sorted(t for p in data["packages"] for t in p["targets"] if t.startswith("05-Mathematics/"))
        host = next(t for t in owned if (self.copy / t).exists())
        original = (self.copy / host).read_bytes()
        self.addCleanup((self.copy / host).write_bytes, original)
        for block, n in (('#ifdef LOCAL\n#include "../01-Core/01-template.hpp"\n#endif\n', 1),
                         ('#if 0\n#else\n#include "../01-Core/01-template.hpp"\n#ifndef X\n'
                          '#include "../01-Core/01-template.hpp"\n#endif\n#endif\n', 2),
                         ('/*\n#ifdef LOCAL\n*/\n#include "../01-Core/01-template.hpp"\n', 0),
                         ('#ifdef LOCAL\n  #  include "../01-Core/01-template.hpp"\n#endif\n', 1)):
            with self.subTest(block=block):
                (self.copy / host).write_bytes(original + block.encode())
                self.assertEqual(self.plan.check(self.copy), [
                    f"Conditional include (the dependency graph treats every include as active): {host} -> "
                    "01-Core/01-template.hpp"] * n)

    def test_plan_include_edges_unowned_files(self):
        data, edges, _ = self.oracle()
        owned = {t for p in data["packages"] for t in p["targets"]}
        host = next(t for t in sorted(owned) if t.startswith("05-Mathematics/") and (self.copy / t).exists())
        folder = self.copy / "05-Mathematics"
        self.assertNotIn("05-Mathematics/999-all.hpp", owned)
        original = (self.copy / host).read_bytes()
        self.addCleanup((self.copy / host).write_bytes, original)
        self.addCleanup((folder / "90-unowned.hpp").unlink, missing_ok=True)
        (folder / "90-unowned.hpp").write_text('#pragma once\n#include "' + host.split("/")[1] + '"\n')
        (self.copy / host).write_bytes(original + b'#include "90-unowned.hpp"\n#include "999-all.hpp"\n')
        self.assertEqual(set(self.plan.include_edges(self.copy, data)), edges)
        self.assertEqual(self.plan.check(self.copy), [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=("quick", "full", "stress"), default=os.environ.get("CP_TEST_MODE", "full"))
    parser.add_argument("--seed", type=int, default=int(os.environ.get("CP_TEST_SEED", "42")))
    parser.add_argument("--rounds", type=int, default=1000, help="random DAGs in stress mode")
    args = parser.parse_args()
    MODE, SEED, ROUNDS = args.mode, args.seed, args.rounds
    suite = unittest.TestSuite()
    for case in (Fixtures, Repository, PlanRules):
        names = [n for n in unittest.defaultTestLoader.getTestCaseNames(case) if MODE != "quick" or n not in QUICK_SKIP]
        suite.addTests(case(n) for n in names)
    print(f"dependency checks: mode={MODE} seed={SEED} rounds={ROUNDS if MODE == 'stress' else '-'} CXX={CXX} "
          f"tests={suite.countTestCases()}", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f"\033[{32 if ok else 31}m" if tty else "") + ("PASS" if ok else "FAIL") + ("\033[0m" if tty else ""), flush=True)
    raise SystemExit(not result.wasSuccessful())
