#!/usr/bin/env python3
"""Checks for 09-Contest Testing/10-grab.py (the symbol extractor) and the pure functions of 96-Local Testing/05-extraction.py.

Fixture libraries are written to per-process temporary roots: a light template header (cstdint, cstdio, cstdlib,
functional, `using lng`), a debug header, `02-Data Structures/01-alpha.hpp` (units of every kind, a detail namespace,
an `#ifdef __AVX2__` pair, a pruned struct with an unparsed `#ifdef` branch, a class template with a constructor
template, friends and a dependent member call), `05-Mathematics/01-beta.hpp` (includes alpha and the debug header)
and `05-Mathematics/02-unrelated.hpp` (a same-named `gammaF`, `boom` with a static_assert). Except in the Cache tests,
fixture indexes are built with Index(build=False) plus 10-grab.index_header per stale header, so a defect in Index's own
build step fails the Cache tests alone. Restructure and LiteHarness write fixtures of their own: headers for namespace
blocks, member lookup, access labels, a debugView hook and Lite forms sharing a point type, and an inventory whose rows
have Lite forms of 88, 89 and 88 lines plus a hook, two 08-Python modules and a notebook selection. Compiles and runs go through _00_memory_cap.capped.
quick: every fixture test (units, selection table compiled and run on $CXX, rendering, resolve, CLI, token mode,
--into, bundle, fallback, cache, harness functions), bellTable from the repository on $CXX, and 1 random library.
full: quick on $CXX and g++-14 (deduplicated, SKIP when missing), plus the repository DSU and isPrime oracles, the
real `--into` CLI on a solution file, and 3 random libraries. stress: full with --rounds random libraries (default 8).
Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED.
Oracles (independent of grab): hand-written kept and dropped source lines per root and expected program output of each
extraction compiled after the template; the fixture headers' own text for every `#line` run and a static_assert
diagnostic's file:line; hand-listed units, groups and includes; a Bell triangle in Python (validated on its first
terms), a relabelling union-find and trial division plus a Miller-Rabin cross-checked against a sieve; for random
libraries a generator-side model (reachability, values mod 1000003, which names must be absent); hand-built inventory,
plan and tester trees for the harness, with hand-counted Lite and paste line counts; for run_tester's timeout, a fake tester writing its queue state. Failures print seed, mode, fixture root, root names and compiler output.

Feature map:
units and merge (namespace-scope functions, overloads, detail namespace, concept, alias, variable, class template and
specialization, struct members with `always`, out-of-line definition attach owner, free operator and std::hash attach
refs, both `#ifdef __AVX2__` definitions, a branch no configuration parsed absent, one Point unit across configurations,
groups, system includes) -> test_units_alpha;
selection (root whole; references to functions, types, aliases in template defaults, concepts in requires-clauses;
pruned dependency structs: fields, constructors incl. constructor templates, destructor, conversion, operators incl.
friends, static data, typedefs, nested types, protocol names; other methods and friends dropped; member reached by a
resolved call; member called on a dependent object, also as a member template (s.template as<M>()); a struct whose
requires-clause holds braces before its name; ADL friend with dependent arguments; overload sets and
specializations together, a downstream overload only with other code of its header or a type it names from beyond the
called one's closure (test_downstream_overload); free operator and std::hash kept with Point and dropped without; out-of-line member with its
declaration; dependent names only within the include closures of headers with kept code, also across them
(argument-dependent, test_dependent_lookup_across_kept_headers); two declarations on one line; comment lines above;
system includes kept, quoted includes and pragma once not; template and debug headers absent; the unparsed
`#ifdef SOME_UNDEFINED_MACRO` branch kept and compiled with the macro; the AVX2 group checked with -mavx2) ->
test_selection_table, test_unparsed_branch_compiles, test_std_hash_with_type, test_out_of_line_member, test_avx2_group;
rendering (typing order across headers, one contiguous run per header, blank line only where a blank was skipped,
--lines runs equal the header lines, a static_assert diagnostic at its header line) -> test_render_order,
test_render_lines, test_lines_diagnostic;
resolve (exact qualified, qualified suffix, top-level first, Type::member, unknown; Alias::member keeps the alias,
test_alias_member_and_whole) -> test_resolve, test_grab_unknown;
suggest (did you mean: case ignored, closest first, at most five, resolvable, top-level for bare names, members for
qualified ones, no detail or far names) -> test_grab_suggest, test_grab_unknown;
CLI (names to stdout, --lines, unknown name exit 1, --find on a library without inventories, --into, mutually
exclusive arguments, --no-copy, a fake wl-copy receiving the text, no clipboard tool) -> test_cli_*;
token mode (declared, every comma declarator, no type at a line end, roots_of with and without allowed, qualified
detail pairs, names a file declares at namespace scope but not members or typename X<..>::y, #define names excluded and
#define bodies counted, names used only as locals, parameters or members excluded, structs pruned by the file's
identifiers) -> test_declared, test_roots_of, test_roots_of_macros_and_locals, test_grab_text;
--into (roots whole as grab keeps them, --min pruned to the members the file names, insert above solve, compile and
run, rerun identical, stale block replaced, block removed, no solve, begin
without end, end before begin, above a helper, never inside a user namespace) -> test_into_*;
bundle (template and debug whole with #line, extraction emitted at the include that reaches it, a #define between
includes acting on the same code, an include under #if refused, source numbering restored and checked by a compile
error's line, an include adding nothing blanked, non-library include, no includes unchanged, template-only include,
aggregates) -> test_bundle_*;
fallback without libclang (whole closures, unknown name, grab_text, bundle, SKIP message, --find without the index) ->
test_fallback_*;
cache (first build writes one file per header and builds each once, reuse builds nothing, records of two analyses and of two
texts of a header stay side by side, those unused for KEEP_DAYS are pruned on a write, a header
edited while it is indexed, undone or not, stops the run and leaves no record, an edit rebuilds exactly the
headers whose closure holds it, a corrupt file rebuilds that header, build=False reports stale and builds nothing,
serial jobs from an unregistered module and forked workers once registered in sys.modules, a key changed by every
analysis constant and helper, libclang's version read even where the bindings declare clang_getClangVersion as
int (clang 21, Ubuntu 26.04), system-header stamps stored and checked; main_checkout() and the default cache, the main
checkout's in a linked worktree) -> test_cache_*;
clang 21 (abbreviated templates whose extents are blanked on any libclang keep hand-counted extents, clang's units and
their place in a selection; the resource directory ignores the current directory) ->
test_abbreviated_templates_with_empty_extents, test_resource_dir_ignores_current_directory; extents libclang starts late
or ends early in any other declaration, hand-counted (parenthesized declarators, coroutines, prose in #if 0, a macro call or
keyword before template and trailing attributes included), and what grab prints of them -> test_extents_completed_from_tokens; a parsed header freed when its
analysis returns -> test_analyze_frees_translation_unit;
input types (a template default, inference from the members a template uses: own header first, base members counted,
a type lacking one skipped; sequences, monoids, detail templates and non-templates none; pruned like dependency structs
by a whole template (restructure R5) and by a pruned one, a command-line Type::member and in file mode the members the file
names kept; undefaulted in the harness) -> test_input_types; file mode keeping members called on structs
the file never names and no type the file declares, however reached (--into and --min; on the repository, dijkstra(...).path)
-> test_into_called_members_and_own_types, test_repo_into_cli; a using-declaration of a dependent base's members keeping
them -> test_using_declaration_members; no over-reach (an out-of-line member only with its class, `C::mul` through a
template parameter and an unqualified call in one detail namespace keeping no other namespace's function, while
argument-dependent lookup and a using-directive still reach one) -> test_no_over_reach;
lookup rules (enum ADL, out-of-line namespace members by their declaration and namespace, namespace aliases, `::name`,
namespace-scope and block-scope using-declarations (the former also as a file's own name), out-of-line class members
only with their in-class declaration, nested namespaces, `ns::template f`, explicit specializations in and out of their
namespace and of class members,
aliases per include closure and in chains, ADL in a type's innermost namespace only, no out-of-line definition as a
command-line name, names in member access or trailing return types, a pruned struct keeping a friend declaration without a
body so that the function it names reaches a protected member) and the harness's out-of-closure check -> test_lookup_rules;
harness: split (template brackets), operations (operators, operator()), rows, targets (bases, nested structs and enums,
operators; test_targets_nested_enum_bases_operators), core_full (fixture and repository), final, full_only,
full_only_cached (full_only's hand-written result on a miss and a hit, {key, result} stored by rename, no write on a hit;
recomputed when found, full, a library header's bytes, a found row's evidence document (appearing, changing, gone),
ix.records, the script or the source of grab, _11_search.py or 05-dependencies.py change; corrupt or wrong-shaped store recomputed and rewritten; an unwritable
store still answers), cpp_testers,
scratch (per-header stubs under their quoted includes, copies, .run-stats.json when present, compiled use), run_tester (the
memory queue's time outside --timeout and the seconds), own_names (prose excluded), aggregate
closures, mini-first parsing (scope-aware full_type_names, wrapped full_defaults, mini_first_split strict and pending)
-> test_harness_*; an uninstantiated variable template, at namespace scope and as a static member, keeping the type,
constant and namespace it spells without the whole namespace or a same-named function its lambda's local shadows (libclang
exposes no references in its pattern; follow-up 1 on SUP22): `.template f` on a pruned struct in file mode, an unnamed
constrained parameter's concept, `int(K * NAME)` (no parameter declaration, also in a file), comments skipped ->
test_variable_template_references; a namespace an unparsed branch names kept whole (its `using namespace` reaching
an operator) -> test_unparsed_branch_namespace;
probes (candidate arguments, control rounds, presets, a dropped member caught, check_ops end to end on
a fixture inventory) -> test_ops_instantiation_oracle;
repository oracles: bellTable (n <= 60), DSU on random operations, isPrime, `--into` through the real CLI ->
test_repo_*;
random libraries (functions, overloads, structs, class templates, template functions with dependent member and
dependent free calls, same-named decoys outside the closure, kept when named on the command line or when a header
holding kept code includes them (instantiation-time lookup); structs with a member and a hidden friend named like a free
function: the member kept only for a dependent call inside a struct, the friend for any dependent call (restructure R5);
every reachable declaration kept, every unreachable function and method absent, values equal to the model, --lines runs
equal the headers) -> test_random_libraries;
restructure R5 (namespace blocks no overload set; no blank line before a closing brace; an unqualified call outside a
struct names no member, a hidden friend found by ADL, a call inside a member template and a qualified T::k naming
members, an out-of-line member definition calling a member unqualified, a defaulted hidden friend named, on the repository dijkstra without
ShortestPathResult::relax; access labels kept only above a kept member and
all in a whole struct; debugView hooks kept with a pruned struct, uncounted by counted and the CLI's line count, with
the member and label only a hook needs; a stream << with the protected helper only it names and their label uncounted, a
shift << counted; the hooks and stream << of nested structs, at any depth, uncounted with a function or protected helper only they call, a
friend shift << and a line a hook shares with other code counted, and no struct kept for its nested hook; a namespace-scope struct two Lite forms define alike printed once, in names,
--into and bundles, with the members either copy keeps, and a free operator they share likewise; differing copies and
non-Lite copies printed twice; a type the forms share inside a namespace block printed in one block, no empty shell,
counted alike; group labels never printed, with `#line` still right; a qualified ns::f keeping f's block, never the empty nearest earlier block) -> test_namespace_blocks,
test_member_lookup, test_repo_dijkstra_relax, test_access_labels, test_group_labels, test_debug_view_hooks, test_lite_copies,
test_lite_copies_namespaced, test_lite_copies_operators, test_lite_copies_members;
harness Lite forms (lite, lite_roots, check_ops compiling each Lite file and failing a form, with what it uses, above 88 counted lines: 88
passes, 89 fails, a file of two independent forms of 88 and 10 lines passes, an overload counts with every form of its name, a hook uncounted;
Debug Lite whole: 201 lines fail; an 08-Python _lite.py whole: 88 lines pass, 89 fail) and the lite report (measure over Basic,
Advanced and notebook-selected implemented rows, template excluded, names declaring nothing left out; formed() by a
`<name>Lite` of the Lite file, a member through its type's form, a Docs/00-notes.md line naming the header file and the
operation and saying no Lite form, not one naming another operation or not saying it; report_lite with --check and --filter; py_measure on hand-counted modules: comments, decorators, a class whole for
Type::member, a module's own helpers and imports, blank lines, a store into a name beside its binding, a binding inside
a top-level if; report_lite's lines) ->
test_harness_lite_cap, test_harness_lite_measure.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import contextlib
import importlib.util
import hashlib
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
import time
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap
from _00_cpp_test_runner import Builder

_00_memory_cap.ensure()

ROOT = Path(__file__).resolve().parents[2]
GRAB_PY = ROOT / '09-Contest Testing/10-grab.py'
HARNESS_PY = ROOT / '96-Local Testing/05-extraction.py'
CXX = os.environ.get('CXX', 'g++')
MODE, SEED, ROUNDS = 'full', 42, 8
FULL = {'test_repo_dsu', 'test_repo_is_prime', 'test_repo_into_cli'}
COMPILE_MB, RUN_MB = 2048, 1024
A, B, U = '02-Data Structures/01-alpha.hpp', '05-Mathematics/01-beta.hpp', '05-Mathematics/02-unrelated.hpp'
T, D = '01-Core/01-template.hpp', '01-Core/02-debug.hpp'


ABBR = '02-Data Structures/26-abbreviated.hpp'
ABBREVIATED = '''#pragma once
#include "../01-Core/01-template.hpp"
struct Abbr { int v;
public:
    // comment { ; }
    static constexpr int multi(auto a,
        auto b) noexcept { return a + b; }
    Abbr(auto x, int) : v{int(x)}, w(1) {}
    int w; bool operator==(auto x) const { return x; } int same(auto x) { return x; }
    int decl(auto x); int declConst(auto x) const noexcept;
    auto trail(auto x) const -> decltype(x + 1) { return x; }
    int lateReq(auto x) requires (sizeof(x) > 1) { return x; }
    friend int friendDef(Abbr, auto x) { return x; }
    friend int friendDecl(Abbr, auto x);
    int dflt(auto x, int y = int{3}) { return y; }
#if defined(NEVER) || \\
    defined(NEITHER)
#else
    int afterElse(auto x) { return x; }
#endif
    template<class T> int headed(T x, auto y) { return y; }
};
int Abbr::decl(auto x) { return x; }
namespace abbr { int inNs(auto x) { return x; } }
int bodyless(auto x);
[[gnu::noinline]] int attrFree(auto x) { return x; }
inline int tryBody(auto x) try { return x; } catch (...) { return 0; }
inline int pointer(int (*g)(int), auto x) { return g(x); }
inline int caller() { return attrFree(1); }
template<class T> struct Gen { int m(auto x); int c(auto x); };
template<class T>
int Gen<T>::m(auto x) { return x; }
template<class T> requires requires(T t) { t + 1; }
int needs(T x, auto y) { return y; }
template<int N> struct Num {};
struct Zero { constexpr operator int() const { return 0; } };
int before(auto x) requires (sizeof(x) > 1) { return x; }
Num<Zero{}> braced(auto x) { return {}; }
int gone(auto x)
    = delete;
/* note:
# 1 */ int noted(auto x) { return x; }
[[gnu::noinline]]
int attrLine(auto x) { return x; }
#define ABBR_MACRO(x) \\
    (x)
int afterDefine(auto x) { return x; }
template<class T> requires requires(T t) { t + 1; }
struct Con { int q(auto x); };
template<class T> requires requires(T t) { t + 1; }
int Con<T>::q(auto x) { return x; }
template<class T> concept Any = true;
template<class T> requires Any<T> and requires(T t) { t + 1; }
struct Alt { int r(auto x); };
template<class T> requires Any<T> and requires(T t) { t + 1; }
int Alt<T>::r(auto x) { return x; }
struct One { int v = 1; };
Num<One{}
    .v> member(auto x) { return {}; }
#define ABBR_DECLARE(n) template<class T> T n(T x);
ABBR_DECLARE(declared)
namespace branches {
inline int twice(int x) {
#ifdef ABBR_NEVER
    return x; } }
#else
    return x + 1; } }
#endif
int afterBranches(auto x) { return x; }
Num<int{1}
    xor 1> xored(auto x) { return {}; }
struct Cells { constexpr int operator[](int i) const { return i; } };
Num<Cells{}
    [1]> cell(auto x) { return {}; }
template<class T> requires Any<T> && requires(T t) { t + 1; }
struct Both { int s(auto x); };
template<class T> requires Any<T> && requires(T t) { t + 1; }
int Both<T>::s(auto x) { return x; }
template<class T> requires Any<T> || requires(T t) { t + 1; }
struct Either { int u(auto x); };
template<class T> requires Any<T> || requires(T t) { t + 1; }
int Either<T>::u(auto x) { return x; }
struct Sum2 { int v; friend int operator+(Sum2, auto x) { return x; } };
template<class T> struct Guided { Guided(T, T); };
Guided(auto x, auto y) -> Guided<int>;
int afterGuide(auto x) { return x; }
'''
# name -> extents (line, column, end line, end column) counted by hand; the text here and in LATE_TEXT keeps `class`, which grab
# reads as it reads `typename`, in a contestant's own file too
ABBR_EXT = {'multi': [[6, 5, 7, 43]], 'operator==': [[9, 12, 9, 55]], 'same': [[9, 56, 9, 86]], 'trail': [[11, 5, 11, 62]],
            'lateReq': [[12, 5, 12, 63]], 'friendDef': [[13, 5, 13, 53]], 'dflt': [[15, 5, 15, 51]], 'afterElse': [[19, 5, 19, 40]],
            'headed': [[21, 5, 21, 60]], 'inNs': [[24, 18, 24, 48]], 'bodyless': [[25, 1, 25, 21]], 'attrFree': [[26, 1, 26, 53]],
            'tryBody': [[27, 1, 27, 71]], 'pointer': [[28, 1, 28, 59]], 'm': [[30, 32, 30, 45], [31, 1, 32, 36]],
            'needs': [[33, 1, 34, 37]], 'before': [[37, 1, 37, 58]], 'braced': [[38, 1, 38, 42]], 'gone': [[39, 1, 40, 13]],
            'noted': [[42, 8, 42, 39]], 'attrLine': [[43, 1, 44, 35]], 'afterDefine': [[47, 1, 47, 38]],
            'q': [[49, 14, 49, 27], [50, 1, 51, 36]], 'r': [[54, 14, 54, 27], [55, 1, 56, 36]], 'member': [[58, 1, 59, 38]],
            'declared': [[61, 1, 61, 23]], 'afterBranches': [[69, 1, 69, 40]],
            'decl': [[10, 5, 10, 21], [23, 1, 23, 37]], 'declConst': [[10, 23, 10, 59]], 'Abbr': [[3, 1, 22, 2], [8, 5, 8, 43]],
            'xored': [[70, 1, 71, 40]], 'cell': [[73, 1, 74, 37]], 's': [[76, 15, 76, 28], [77, 1, 78, 37]],
            'u': [[80, 17, 80, 30], [81, 1, 82, 39]], 'operator+': [[83, 22, 83, 70]], 'afterGuide': [[86, 1, 86, 37]]}

LATE = '02-Data Structures/27-extents.hpp'
LATE_TEXT = '''#pragma once
#include "../01-Core/01-template.hpp"
template<class T>
struct Late {
    template<class U>
    int h(U x);
    template<class U>
    struct In;
    template<class U>
    static int v;
    [[nodiscard]]
    int attr() const { return 1; }
    Late()
        = default;
    Late(int)
        = delete;
    [[maybe_unused]]
    int field = 0;
};
template<class T>
template<class U>
int Late<T>::h(U x) { return 1; }
template<class T>
template<class U>
struct Late<T>::In { int a; };
template<class T>
template<class U>
int Late<T>::v = 3;
template<>
template<>
int Late<int>::h<int>(int x) { return 2; }
int deleted(int)
    = delete;
[[nodiscard]]
int attrPlain(int x) { return x; }
[[maybe_unused]]
static int attrVar = 3;
[[maybe_unused]]
typedef int AttrType;
struct Out { Out(); };
Out::Out()
    = default;
inline int lam1 = [] { int q = 1; return q; }(),
    lam2 = 4;
template<class T> concept AnyLate = true;
struct Ref { template<class T> int f(T) && requires (AnyLate<T>); };
template<class T>
int Ref::f(T) && requires (AnyLate<T>) { return 1; }
int afterRef(auto x) { return x; }
typedef
struct { int z; } Plain;
inline int twice(int x) { return 2 * x; }
inline int (*fp)(int) = twice;
int (*pick(auto x))[3];
#if 0
1) try a table
#endif
inline int afterProse(int x) { return x; }
_Pragma("GCC diagnostic push")
template<class T> int pragma(T t) { return t; }
using Vec8 = int
    __attribute__((vector_size(32)));
enum En { E1 }
    __attribute__((packed));
struct Packed { int b;
}
    __attribute__((packed));
struct Buddy { int c;
    [[gnu::optimize("O3")]] friend int dist(Buddy x, Buddy y) { return x.c - y.c; }
    int unusedBuddy() { return c; }
};
template<class T> int useDist(T x) { return dist(x, x); }
inline int viaAdl(Buddy x) { return useDist(x); }
int two1(int), two2(int);
struct Quaint { int q; };
__extension__ template<class T> int spelled(const T &t) { return t.q; }
namespace notes {
inline int first(int x) { return x; }
#if 0
1) "try" a table
#endif
inline int second(auto x) { return x; }
inline int split = 3
    ;
template<class T> struct Heads { template<class U> int m(U x); };
template<class T>
#ifdef LATE_NEVER
#endif
template<class U> int Heads<T>::m(U x) { return 1; }
struct Used { int r; };
}
using notes::Used;
inline int viaUsing(Used x) { return x.r; }
struct Dep { int s = 0;
    int node(int) const { return 1; }
};
template<class T> requires (sizeof(T) > 1)
struct Tree { Dep d; template<class R> void debugView(R &out) const; };
template<class T> requires (sizeof(T) > 1)
template<class R>
void Tree<T>::debugView(R &out) const { out.node(d.s); }
'''
CORO = '02-Data Structures/28-coroutine.hpp'
CORO_TEXT = '''#pragma once
#include <coroutine>
struct Task { struct promise_type {
    Task get_return_object() { return {}; } std::suspend_never initial_suspend() { return {}; }
    std::suspend_never final_suspend() noexcept { return {}; } void return_void() {} void unhandled_exception() {} }; };
inline Task run(int x) { co_return; }
inline Task runAuto(auto x) { co_return; }
struct After { int a; };
'''
# (name, extent) counted by hand, in the order of the text
LATE_EXT = [('Late', [3, 1, 19, 2]), ('h', [5, 5, 6, 15]), ('In', [7, 5, 8, 14]), ('v', [9, 5, 10, 17]), ('attr', [11, 5, 12, 35]),
            ('Late<T>', [13, 5, 14, 18]), ('Late<T>', [15, 5, 16, 17]), ('field', [17, 5, 18, 18]), ('h', [20, 1, 22, 34]),
            ('In', [23, 1, 25, 30]), ('a', [25, 22, 25, 27]), ('v', [26, 1, 28, 19]), ('h', [29, 1, 31, 43]),
            ('deleted', [32, 1, 33, 13]), ('attrPlain', [34, 1, 35, 35]), ('attrVar', [36, 1, 37, 23]), ('AttrType', [38, 1, 39, 21]),
            ('Out', [40, 1, 40, 22]), ('Out', [40, 14, 40, 19]), ('Out', [41, 1, 42, 14]), ('lam1', [43, 1, 44, 13]),
            ('lam2', [43, 1, 44, 13]), ('AnyLate', [45, 1, 45, 41]), ('Ref', [46, 1, 46, 68]), ('f', [46, 14, 46, 65]),
            ('f', [47, 1, 48, 53]), ('afterRef', [49, 1, 49, 35]), ('Plain', [51, 1, 51, 18]), ('z', [51, 10, 51, 15]),
            ('Plain', [50, 1, 51, 24]), ('twice', [52, 1, 52, 42]), ('fp', [53, 1, 53, 30]), ('pick', [54, 1, 54, 23]),
            ('afterProse', [58, 1, 58, 43]), ('pragma', [60, 1, 60, 48]), ('Vec8', [61, 1, 62, 37]), ('En', [63, 1, 64, 28]),
            ('Packed', [65, 1, 67, 28]), ('b', [65, 17, 65, 22]), ('Buddy', [68, 1, 71, 2]), ('c', [68, 16, 68, 21]),
            ('dist', [69, 5, 69, 84]), ('unusedBuddy', [70, 5, 70, 36]), ('useDist', [72, 1, 72, 58]), ('viaAdl', [73, 1, 73, 50]),
            ('two1', [74, 1, 74, 25]), ('two2', [74, 1, 74, 25]), ('Quaint', [75, 1, 75, 25]), ('q', [75, 17, 75, 22]),
            ('spelled', [76, 1, 76, 72]), ('notes', [77, 1, 91, 2]), ('first', [78, 1, 78, 38]), ('second', [82, 1, 82, 40]),
            ('split', [83, 1, 84, 6]), ('Heads', [85, 1, 85, 65]), ('m', [85, 34, 85, 62]), ('m', [86, 1, 89, 53]),
            ('Used', [90, 1, 90, 23]), ('r', [90, 15, 90, 20]), ('Used', [92, 1, 92, 18]), ('viaUsing', [93, 1, 93, 44]),
            ('Dep', [94, 1, 96, 2]), ('s', [94, 14, 94, 23]), ('node', [95, 5, 95, 38]), ('Tree', [97, 1, 98, 71]),
            ('d', [98, 15, 98, 20]), ('debugView', [98, 22, 98, 68]), ('debugView', [99, 1, 101, 57])]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


G = load(GRAB_PY, 'grab_under_test')  # not in sys.modules: test_cache_parallel_jobs registers it to fork workers
H = load(HARNESS_PY, 'extraction_under_test')
HAVE_CLANG = G.cindex() is not None

TEMPLATE = ('#pragma once\n#include <cstdint>\n#include <cstdio>\n#include <cstdlib>\n#include <functional>\n'
            'using namespace std;\nusing lng = int64_t;\n')
DEBUG = '#pragma once\n#include "01-template.hpp"\n#define trace(...) 0\n'
ALPHA = r'''#pragma once
#include <cassert>
#include "../01-Core/01-template.hpp"

// helperA adds.
// second comment line
inline int helperA(int x) { return x + 1; }
inline int helperA(int x, int y) { return x + y; }
inline int unusedA(int x) { return x * 7; }
inline int gammaF(int x) { return x * 3; }
inline int helperB(int x) { return x - 4; }

namespace alpha_detail {
    inline int twice(int x) { return 2 * x; }
    inline int thrice(int x) { return 3 * x; }
} // namespace alpha_detail

template<typename T>
concept Small = sizeof(T) <= 8;

using Cell = lng;

constexpr int ALPHA_K = 5;

template<typename T>
struct Trait { static constexpr int v = 1; };
template<>
struct Trait<int> { static constexpr int v = 2; };

struct Point {
    int x, y;
#ifdef SOME_UNDEFINED_MACRO
    int debugField = 7;
#else
    int plainField = 0;
#endif
    Point(int a = 0, int b = 0) : x(a), y(b) {}
    ~Point() {}
    explicit operator bool() const { return x || y; }
    bool operator<(const Point &o) const { return x < o.x; }
    friend Point operator+(Point a, Point b) { return Point(a.x + b.x, a.y + b.y); }
    friend int dotP(Point a, Point b) { return a.x * b.x + a.y * b.y; }
    static inline int counter = 0;
    using value_type = int;
    struct Inner { int z; };
    int size() const { return 2; }
    int norm() const { return x * x + y * y; }
    int twiceNorm() const { return 2 * norm(); }
    int manhattan() const;
    static bool isOdd(int v) { return v % 2 != 0; }
};
inline int Point::manhattan() const { return abs(x) + abs(y); }
inline bool operator==(Point a, Point b) { return a.x == b.x && a.y == b.y; }
template<>
struct std::hash<Point> { size_t operator()(const Point &p) const { return size_t(p.x * 31 + p.y); } };

inline bool isOdd(int v) { return v & 1; }
inline int useNorm(Point p) { return p.norm(); }

template<Small T = Cell>
T useAlias(T x) { return T(alpha_detail::twice(int(x)) + ALPHA_K); }

template<typename T> requires Small<T>
T useConcept(T x) { return x + T(Trait<T>::v); }

inline int a1 = 1; inline int a2 = helperB(3);

#ifdef __AVX2__
inline int simdSum(int a, int b) { return a + b + 0; }
#else
inline int simdSum(int a, int b) { return b + a; }
#endif

template<typename M>
struct Box {
    M v;
    Box() : v() {}
    template<typename U>
    Box(U u) : v(M(u)) {}
    M get() const { return v; }
    M foo() const { return v + 1; }
    M bar() const { return v + 2; }
    friend M peek(const Box &b) { return b.v * 10; }
    friend M poke(const Box &b) { return b.v * 20; }
    template<typename U> U as() const { return U(v * 3); }
};
template<typename M>
M callFoo(M x) { Box<M> s(x); return s.foo(); }
template<typename M>
M callAs(M x) { Box<M> s(x); return s.template as<M>() + 1; }
template<typename T>
requires requires(T x) { x + x; }
struct Req {
    T v;
    int used() const { return int(v) + 1; }
    int unused() const { return 2; }
};
inline int useReq() { Req<int> r{4}; return r.used(); }
template<typename M>
M callPeek(M x) { Box<M> s(x); return peek(s); }

namespace outer::inner {
    inline int deep(int x) { return x + 100; }
}
'''
BETA = r'''#pragma once
#include <numeric>
#include "../02-Data Structures/01-alpha.hpp"
#include "../01-Core/02-debug.hpp"

inline int betaUse(int x) { return helperA(x) * 2; }
template<typename T>
T betaDep(T x) { return gammaF(x) + 1; }
inline int betaPoint(int a) { Point p(a, a); return p.manhattan(); }
'''
UNRELATED = r'''#pragma once
#include "../01-Core/01-template.hpp"

inline int gammaF(lng x) { return int(x) * 1000; }
inline int lonely(int x) { return x; }
template<typename T>
int boom(T x) {
    static_assert(sizeof(T) == 0, "boom fired");
    return int(x);
}
'''
FILES = {T: TEMPLATE, D: DEBUG, A: ALPHA, B: BETA, U: UNRELATED}
GLOBAL_DROPPED = ['#pragma once', 'using lng = int64_t;', '#define trace(...) 0', '#include <cstdint>']
DECL, DEF = 'int manhattan() const;', 'inline int Point::manhattan() const { return abs(x) + abs(y); }'
EQ = 'inline bool operator==(Point a, Point b) { return a.x == b.x && a.y == b.y; }'
HASH = 'struct std::hash<Point> { size_t operator()(const Point &p) const { return size_t(p.x * 31 + p.y); } };'
PRUNED_POINT = ['int x, y;', '#ifdef SOME_UNDEFINED_MACRO', 'int debugField = 7;', '#else', 'int plainField = 0;', '#endif',
                'Point(int a = 0, int b = 0) : x(a), y(b) {}', '~Point() {}', 'explicit operator bool() const { return x || y; }',
                'bool operator<(const Point &o) const { return x < o.x; }',
                'friend Point operator+(Point a, Point b) { return Point(a.x + b.x, a.y + b.y); }',
                'static inline int counter = 0;', 'using value_type = int;', 'struct Inner { int z; };',
                'int size() const { return 2; }', EQ, HASH]
POINT_METHODS = {'norm': 'int norm() const { return x * x + y * y; }', 'twiceNorm': 'int twiceNorm() const { return 2 * norm(); }',
                 'isOdd': 'static bool isOdd(int v) { return v % 2 != 0; }',
                 'dotP': 'friend int dotP(Point a, Point b) { return a.x * b.x + a.y * b.y; }'}
HELPER_A = ['// helperA adds.', '// second comment line', 'inline int helperA(int x) { return x + 1; }',
            'inline int helperA(int x, int y) { return x + y; }']


def point(*methods):
    """Kept and dropped lines of a pruned Point keeping methods."""
    return PRUNED_POINT + [POINT_METHODS[m] for m in methods], [POINT_METHODS[m] for m in POINT_METHODS if m not in methods]


# root -> kept lines (stripped), dropped lines, main body, expected output
_PK, _PD = point('norm')
SELECTION = {
    'helperA': (['#include <cassert>', *HELPER_A], ['inline int unusedA(int x) { return x * 7; }', 'struct Point {', EQ, HASH],
                'printf("%d %d\\n", helperA(1), helperA(2, 3));', '2 5\n'),
    'useAlias': (['namespace alpha_detail {', 'inline int twice(int x) { return 2 * x; }', '} // namespace alpha_detail',
                  'concept Small = sizeof(T) <= 8;', 'using Cell = lng;', 'constexpr int ALPHA_K = 5;'],
                 ['inline int thrice(int x) { return 3 * x; }', 'struct Trait { static constexpr int v = 1; };', *HELPER_A[2:]],
                 'printf("%lld %d\\n", (long long)useAlias(lng(4)), useAlias(3));', '13 11\n'),
    'useConcept': (['concept Small = sizeof(T) <= 8;', 'struct Trait { static constexpr int v = 1; };',
                    'struct Trait<int> { static constexpr int v = 2; };'], ['using Cell = lng;'],
                   'printf("%d %lld\\n", useConcept(5), (long long)useConcept(lng(5)));', '7 6\n'),
    'callFoo': (['M v;', 'Box() : v() {}', 'template<typename U>', 'Box(U u) : v(M(u)) {}', 'M get() const { return v; }',
                 'M foo() const { return v + 1; }'],
                ['M bar() const { return v + 2; }', 'friend M peek(const Box &b) { return b.v * 10; }',
                 'friend M poke(const Box &b) { return b.v * 20; }'], 'printf("%d\\n", callFoo(4));', '5\n'),
    'useReq': (['requires requires(T x) { x + x; }', 'struct Req {', 'int used() const { return int(v) + 1; }'],
               ['int unused() const { return 2; }'], 'printf("%d\\n", useReq());', '5\n'),
    'callAs': (['template<typename U> U as() const { return U(v * 3); }'], ['M foo() const { return v + 1; }'],
               'printf("%d\\n", callAs(4));', '13\n'),
    'callPeek': (['friend M peek(const Box &b) { return b.v * 10; }', 'Box(U u) : v(M(u)) {}'],
                 ['M foo() const { return v + 1; }', 'M bar() const { return v + 2; }', 'friend M poke(const Box &b) { return b.v * 20; }'],
                 'printf("%d\\n", callPeek(4));', '40\n'),
    'useNorm': (_PK + ['inline int useNorm(Point p) { return p.norm(); }'], _PD + ['inline bool isOdd(int v) { return v & 1; }'],
                'Point p(3, 4);\nprintf("%d %d\\n", useNorm(p), int(p == Point(3, 4)));\n#ifdef SOME_UNDEFINED_MACRO\nprintf("%d\\n", p.debugField);\n#endif',
                '25 1\n'),
    'Point::norm': (*point('norm'), 'printf("%d\\n", Point(1, 2).norm());', '5\n'),
    'Point::twiceNorm': (*point('norm', 'twiceNorm'), 'printf("%d\\n", Point(1, 2).twiceNorm());', '10\n'),
    'Point::isOdd': (point('isOdd')[0], point('isOdd')[1] + ['inline bool isOdd(int v) { return v & 1; }'],
                     'printf("%d\\n", int(Point::isOdd(3)));', '1\n'),
    'isOdd': (['inline bool isOdd(int v) { return v & 1; }'], ['struct Point {', POINT_METHODS['isOdd'], EQ, HASH],
              'printf("%d\\n", int(isOdd(4)));', '0\n'),
    'Point': (PRUNED_POINT + list(POINT_METHODS.values()) + [DECL, DEF], ['inline int useNorm(Point p) { return p.norm(); }'],
              'Point a(1, 2), b(3, 4);\nprintf("%d %d %d %d\\n", dotP(a, b), (a + b).manhattan(), int(Point::isOdd(5)), a.twiceNorm());',
              '11 10 1 10\n'),
    'a1': (['inline int helperB(int x) { return x - 4; }', 'inline int a1 = 1; inline int a2 = helperB(3);'], [],
           'printf("%d %d\\n", a1, a2);', '1 -1\n'),
    'simdSum': (['#ifdef __AVX2__', 'inline int simdSum(int a, int b) { return a + b + 0; }', '#else',
                 'inline int simdSum(int a, int b) { return b + a; }', '#endif'], [], 'printf("%d\\n", simdSum(2, 3));', '5\n'),
    'betaUse': (['#include <cassert>', '#include <numeric>', *HELPER_A, 'inline int betaUse(int x) { return helperA(x) * 2; }'],
                ['inline int gammaF(int x) { return x * 3; }'], 'printf("%d\\n", betaUse(3));', '8\n'),
    'betaDep': (['inline int gammaF(int x) { return x * 3; }', 'T betaDep(T x) { return gammaF(x) + 1; }'],
                ['inline int gammaF(lng x) { return int(x) * 1000; }'], 'printf("%d\\n", betaDep(2));', '7\n'),
    'betaPoint': (PRUNED_POINT + [DECL, DEF, 'inline int betaPoint(int a) { Point p(a, a); return p.manhattan(); }'],
                  list(POINT_METHODS.values()), 'printf("%d\\n", betaPoint(-3));', '6\n'),
    'outer::inner::deep': (['namespace outer::inner {', 'inline int deep(int x) { return x + 100; }', '}'], [],
                           'printf("%d\\n", outer::inner::deep(1));', '101\n'),
    'lonely': (['inline int lonely(int x) { return x; }'], ['#include <cassert>', 'int boom(T x) {', *HELPER_A[2:]],
               'printf("%d\\n", lonely(9));', '9\n'),
    'Trait': (['struct Trait { static constexpr int v = 1; };', 'struct Trait<int> { static constexpr int v = 2; };'], [],
              'printf("%d %d\\n", Trait<int>::v, Trait<char>::v);', '2 1\n'),
    'Box': (['M bar() const { return v + 2; }', 'friend M poke(const Box &b) { return b.v * 20; }',
             'friend M peek(const Box &b) { return b.v * 10; }'], ['M callFoo(M x) { Box<M> s(x); return s.foo(); }'],
            'Box<int> b(3);\nprintf("%d %d %d %d\\n", b.bar(), poke(b), peek(b), b.get());', '5 60 30 3\n'),
}


def plain(x):
    """x as JSON reads it back (tuples become lists)."""
    return json.loads(json.dumps(x))


def write_tree(root: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')
    return root


RECORDS: dict[tuple[str, str], dict] = {}  # (header, grab's content key) -> record: an identical closure analyzes once


def built(root: Path, cache: Path | None = None):
    """Index of root whose stale records are built here (two threads), not by Index's own build step."""
    ix = G.Index(root, cache, quiet=True, build=False)
    keys = {h: (h, G.key(root, ix.graph, h)) for h in ix.stale}
    todo = [h for h in ix.stale if keys[h] not in RECORDS]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        RECORDS.update((keys[h], rec) for h, rec in zip(todo, pool.map(lambda h: G.index_header(root, h), todo)))
    for h in ix.stale:
        ix.records[h] = copy.deepcopy(RECORDS[keys[h]])
    ix.link()
    return ix


def compilers():
    want = [CXX] if MODE == 'quick' else list(dict.fromkeys([CXX, 'g++-14']))
    return [c for c in want if shutil.which((shlex.split(c) or [''])[0])], [c for c in want if not shutil.which((shlex.split(c) or [''])[0])]


def prelude(root: Path) -> str:
    """The include of a fixture tree's template, relative to the tree's parent (where its oracle sources build, so they hit
    the build cache across runs); the repository's stays absolute."""
    return f'#include "{root}/{T}"\n' if root == ROOT else f'#include "{root.name}/{T}"\n'


def unit(tmp: Path, source: str) -> Path:
    """source as a file named by its content, so an unchanged oracle source hits the build cache in every run."""
    tmp.mkdir(parents=True, exist_ok=True)
    cpp = tmp / f'{hashlib.sha1(source.encode()).hexdigest()[:20]}.cpp'
    if not cpp.exists():
        fd, name = tempfile.mkstemp(suffix='.part', dir=tmp)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(source)
        os.replace(name, cpp)  # concurrent writers of one content never expose a partial file
    return cpp


def build_run(tmp: Path, source: str, cxx: str, flags=(), stdin='', opt='-O0') -> str:
    """Compile source through Builder and run it; stdout, or AssertionError with the command and diagnostics."""
    cpp = unit(tmp, source)
    fd, exe = tempfile.mkstemp(suffix='.out', dir=tmp)
    os.close(fd)
    Builder(shlex.split(cxx), tmp, failure=AssertionError).build('grab oracle', ['-std=gnu++20', opt, '-Wall', '-Wextra', *flags], [cpp], exe, 900)
    run = subprocess.run(_00_memory_cap.capped([str(exe)], RUN_MB), input=stdin, capture_output=True, text=True, timeout=120)
    if run.returncode:
        raise AssertionError(f'{exe} exited {run.returncode}: {run.stderr[-2000:]}')
    return run.stdout


def syntax(tmp: Path, source: str, cxx: str, flags=()) -> subprocess.CompletedProcess:
    """A rejection probe: a plain -fsyntax-only command whose diagnostics the test reads (ccache stores no failure)."""
    cpp = unit(tmp, source)
    return subprocess.run(_00_memory_cap.capped([*shlex.split(cxx), '-std=gnu++20', '-O0', '-Wall', '-Wextra', *flags, cpp.name, '-fsyntax-only'], COMPILE_MB),
                          cwd=tmp, capture_output=True, text=True, timeout=900)


def stripped(text: str) -> set[str]:
    return {l.strip() for l in text.split('\n')}


def o_expected_line(line: str) -> str:
    """What an emitted copy of a header line reads: pragma once and quoted includes become blank."""
    return '' if re.match(r'\s*#\s*(pragma\s+once|include\s*")', line) else line


def o_line_problems(out: str, texts: dict[str, list[str]], start: tuple[str, int] | None = None) -> list[str]:
    """Every line after `#line N "h"` must be line N, N+1, ... of h; a blank line directly before a directive only
    separates runs. start names the file of lines before the first directive."""
    lines = out.split('\n')
    cur = list(start) if start else None
    bad = []
    for k, l in enumerate(lines):
        m = re.fullmatch(r'#line (\d+) "([^"]+)"', l)
        if m:
            cur = [m[2], int(m[1])]
            continue
        if (l == '' and k + 1 < len(lines) and lines[k + 1].startswith('#line ')) or (l == '' and k == len(lines) - 1):
            continue
        if cur is None:
            bad.append(f'output line {k + 1} {l!r} before any #line')
            continue
        text = texts.get(cur[0])
        want = o_expected_line(text[cur[1] - 1]) if text is not None and 0 < cur[1] <= len(text) else None
        if want != l:
            bad.append(f'output line {k + 1} {l!r} != {cur[0]}:{cur[1]} {want!r}')
        cur[1] += 1
    return bad


def o_sections(out: str) -> list[str]:
    """Header of each #line run in order."""
    return re.findall(r'^#line \d+ "([^"]+)"$', out, re.M)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='grab-tester-')).resolve()
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True) if self._outcome.success else None)
        self.rng = random.Random(f'{SEED}:{self.id()}')

    def info(self, **kw):
        return f'seed={SEED} mode={MODE} tmp={self.tmp} ' + ' '.join(f'{k}={v!r}' for k, v in kw.items())

    def eq(self, actual, expected, **kw):
        self.assertEqual(actual, expected, self.info(**kw))

    def true(self, cond, **kw):
        self.assertTrue(cond, self.info(**kw))

    def compilers(self):
        found, missing = compilers()
        if not found:
            self.skipTest(f'SKIP compilers: {", ".join(missing)} not installed')
        for c in missing:
            print(f'SKIP {c}: not installed', flush=True)
        return found


class FixtureBase(Base):
    @classmethod
    def setUpClass(cls):
        if not HAVE_CLANG:
            raise unittest.SkipTest('SKIP libclang: python3 cannot import clang.cindex')
        cls.fx_dir = Path(tempfile.mkdtemp(prefix='grab-fixture-')).resolve()
        cls.fx = write_tree(cls.fx_dir / 'lib', FILES)
        cls.ix = built(cls.fx)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.fx_dir, ignore_errors=True)

    def info(self, **kw):
        return super().info(fixture=str(self.fx), **kw)

    def texts(self):
        return {h: t.split('\n') for h, t in FILES.items()}

    def grab(self, *names, directives=False):
        return G.grab(list(names), self.fx, self.ix, directives)

    def lineno(self, header, text):
        hits = [i for i, l in enumerate(FILES[header].split('\n'), 1) if l.strip() == text]
        self.eq(len(hits), 1, what='fixture line is unique', text=text)
        return hits[0]


class Units(FixtureBase):
    def test_units_alpha(self):
        rec = self.ix.records[A]
        units = rec['units']
        top = sorted((u['name'], u['kind'], u['ext'][0]) for u in units if u['parent'] is None)
        L = lambda t: self.lineno(A, t)
        want = sorted([('helperA', 'leaf', L(HELPER_A[2])), ('helperA', 'leaf', L(HELPER_A[3])),
                       ('unusedA', 'leaf', L('inline int unusedA(int x) { return x * 7; }')),
                       ('gammaF', 'leaf', L('inline int gammaF(int x) { return x * 3; }')),
                       ('helperB', 'leaf', L('inline int helperB(int x) { return x - 4; }')),
                       ('alpha_detail', 'ns', L('namespace alpha_detail {')),
                       ('Small', 'leaf', L('concept Small = sizeof(T) <= 8;') - 1), ('Cell', 'leaf', L('using Cell = lng;')),
                       ('ALPHA_K', 'leaf', L('constexpr int ALPHA_K = 5;')),
                       ('Trait', 'type', L('struct Trait { static constexpr int v = 1; };') - 1),
                       ('Trait', 'type', L('struct Trait<int> { static constexpr int v = 2; };') - 1),
                       ('Point', 'type', L('struct Point {')), ('manhattan', 'leaf', L(DEF)), ('operator==', 'leaf', L(EQ)),
                       ('hash', 'type', L(HASH) - 1), ('isOdd', 'leaf', L('inline bool isOdd(int v) { return v & 1; }')),
                       ('useNorm', 'leaf', L('inline int useNorm(Point p) { return p.norm(); }')),
                       ('useAlias', 'leaf', L('template<Small T = Cell>')), ('useConcept', 'leaf', L('template<typename T> requires Small<T>')),
                       ('a1', 'leaf', L('inline int a1 = 1; inline int a2 = helperB(3);')),
                       ('a2', 'leaf', L('inline int a1 = 1; inline int a2 = helperB(3);')),
                       ('simdSum', 'leaf', L('inline int simdSum(int a, int b) { return a + b + 0; }')),
                       ('simdSum', 'leaf', L('inline int simdSum(int a, int b) { return b + a; }')),
                       ('Box', 'type', L('struct Box {') - 1), ('callFoo', 'leaf', L('M callFoo(M x) { Box<M> s(x); return s.foo(); }') - 1),
                       ('callAs', 'leaf', L('M callAs(M x) { Box<M> s(x); return s.template as<M>() + 1; }') - 1),
                       ('Req', 'type', L('requires requires(T x) { x + x; }') - 1),
                       ('useReq', 'leaf', L('inline int useReq() { Req<int> r{4}; return r.used(); }')),
                       ('callPeek', 'leaf', L('M callPeek(M x) { Box<M> s(x); return peek(s); }') - 1),
                       ('outer', 'ns', L('namespace outer::inner {'))])
        self.eq(top, want)
        by = {u['qual']: u for u in units}
        always = {q for q, u in by.items() if q.startswith(('Point::', 'Box::')) and u['always']}
        self.eq(always, {'Point::x', 'Point::y', 'Point::plainField', 'Point::Point', 'Point::~Point', 'Point::operator bool',
                         'Point::operator<', 'Point::operator+', 'Point::counter', 'Point::value_type', 'Point::Inner', 'Point::size',
                         'Box::v', 'Box::Box<M>', 'Box::get'})
        self.eq(sorted(q for q, u in by.items() if q.startswith(('Point::', 'Box::')) and not u['always']),
                ['Box::as', 'Box::bar', 'Box::foo', 'Box::peek', 'Box::poke', 'Point::dotP', 'Point::isOdd', 'Point::manhattan',
                 'Point::norm', 'Point::twiceNorm'])
        self.eq(sum(u['name'] == 'Box<M>' for u in units), 2, what='constructor and constructor template')
        self.eq([(u['name'], u['attach']) for u in units if u['attach']], [('manhattan', 'owner'), ('operator==', 'refs'), ('hash', 'refs')])
        self.true('debugField' not in {u['name'] for u in units}, what='a branch no configuration parsed has no unit')
        self.eq(sum(u['qual'] == 'Point' for u in units), 1, what='Point merged across configurations')
        self.eq(sorted(u['qual'] for u in units if u['detail']), ['alpha_detail::thrice', 'alpha_detail::twice'])
        self.eq(sorted(u['qual'] for u in units if u['parent'] is not None and units[u['parent']]['kind'] == 'ns'),
                ['alpha_detail::thrice', 'alpha_detail::twice', 'outer::inner', 'outer::inner::deep'])
        lines = FILES[A].split('\n')
        dirs = [i for i, l in enumerate(lines, 1) if re.match('#(if|else|endif)', l)]
        groups = [tuple(dirs[:3]), tuple(dirs[3:])]
        self.eq([lines[i - 1] for i in dirs], ['#ifdef SOME_UNDEFINED_MACRO', '#else', '#endif', '#ifdef __AVX2__', '#else', '#endif'])
        self.eq((sorted(map(tuple, rec['groups'])), rec['includes']), (groups, [2]))


class Selection(FixtureBase):
    def test_selection_table(self):
        cxxs = self.compilers()
        texts = self.texts()
        for root, (kept, dropped, main, want) in SELECTION.items():
            with self.subTest(root=root):
                out = self.grab(root)
                lines = stripped(out)
                missing = [k for k in kept if k not in lines]
                present = [d for d in dropped + GLOBAL_DROPPED if d in lines] + [l for l in out.split('\n') if l.lstrip().startswith('#include "')]
                self.eq((missing, present), ([], []), root=root, what='kept lines missing, dropped lines present', out=out)
                self.eq(DECL in lines, DEF in lines, root=root, what='out-of-line member and its declaration together', out=out)
                self.eq(o_line_problems(self.grab(root, directives=True), texts), [], root=root)
                for cxx in cxxs:
                    got = build_run(self.fx.parent, prelude(self.fx) + out + f'int main() {{\n{main}\n}}\n', cxx)
                    self.eq(got, want, root=root, cxx=cxx, out=out)

    def test_unparsed_branch_compiles(self):
        out = self.grab('useNorm')
        for cxx in self.compilers():
            got = build_run(self.fx.parent, prelude(self.fx) + out + 'int main() {\n' + SELECTION['useNorm'][2] + '\n}\n', cxx,
                            ['-DSOME_UNDEFINED_MACRO'])
            self.eq(got, '25 1\n7\n', cxx=cxx, out=out)

    def test_avx2_group(self):
        units = [u for u in self.ix.records[A]['units'] if u['name'] == 'simdSum']
        self.eq(sorted(u['ext'][0] for u in units), sorted([self.lineno(A, 'inline int simdSum(int a, int b) { return a + b + 0; }'),
                                                            self.lineno(A, 'inline int simdSum(int a, int b) { return b + a; }')]))
        out = self.grab('simdSum')
        body = '\n'.join(l for l in out.split('\n') if l and not l.startswith('#include'))
        self.eq(body, '#ifdef __AVX2__\ninline int simdSum(int a, int b) { return a + b + 0; }\n#else\n'
                      'inline int simdSum(int a, int b) { return b + a; }\n#endif', out=out)
        for cxx in self.compilers():
            src = unit(self.fx.parent, prelude(self.fx) + out + 'int main() { return simdSum(1, 2) - 3; }\n')
            Builder(shlex.split(cxx), self.fx.parent, failure=AssertionError).syntax('simdSum -mavx2', ['-std=gnu++20', '-O0', '-Wall', '-Wextra', '-mavx2'], src, 900)

    def test_std_hash_with_type(self):
        for root in ('Point', 'useNorm', 'betaPoint'):
            out = self.grab(root)
            self.true(HASH in stripped(out) and EQ in stripped(out), root=root, what='std::hash and operator== kept with Point', out=out)
        for root in ('helperA', 'isOdd', 'useAlias'):
            out = self.grab(root)
            self.true(HASH not in stripped(out) and EQ not in stripped(out), root=root, what='dropped without Point', out=out)

    def test_out_of_line_member(self):
        for root in ('betaPoint', 'Point::manhattan', 'useNorm', 'Point::norm'):
            out = self.grab(root)
            lines = stripped(out)
            if root in ('betaPoint', 'Point::manhattan'):
                self.true(DECL in lines and DEF in lines, root=root, what='called member keeps declaration and definition', out=out)
            self.eq(DECL in lines, DEF in lines, root=root, what='an out-of-line definition needs its declaration', out=out)


class Render(FixtureBase):
    def test_render_order(self):
        closures = {h: set(G.closure(self.ix.graph, h)) for h in self.ix.graph}
        for names in (['lonely', 'betaUse', 'helperA'], ['betaDep', 'lonely'], ['betaPoint', 'simdSum', 'deep']):
            out = self.grab(*names, directives=True)
            secs = o_sections(out)
            order = list(dict.fromkeys(secs))
            self.eq(secs, sorted(secs, key=order.index), names=names, what='one contiguous run per header', out=out)
            for i, h in enumerate(order):
                self.true(not any(h in closures[e] for e in order[:i]), names=names, header=h, what='after every header including it', order=order)
            self.eq(re.sub(r'^#line .*\n', '', out, flags=re.M), self.grab(*names), names=names, what='directives only added')
            self.true('\n\n\n' not in out and not out.startswith('\n'), names=names, out=out)
        out = self.grab('betaUse')
        self.eq(out, '#include <cassert>\n\n' + '\n'.join(HELPER_A) + '\n\n#include <numeric>\n\n'
                     'inline int betaUse(int x) { return helperA(x) * 2; }\n')
        self.eq(self.grab('a1'), '#include <cassert>\n\ninline int helperB(int x) { return x - 4; }\n\n'
                                 'inline int a1 = 1; inline int a2 = helperB(3);\n', what='blank line only where one was skipped')

    def test_render_lines(self):
        texts = self.texts()
        for names in (['Point'], ['betaPoint', 'lonely'], ['callFoo', 'useAlias', 'outer::inner::deep'], ['useNorm']):
            out = self.grab(*names, directives=True)
            self.eq(o_line_problems(out, texts), [], names=names, out=out)
            self.true(out.startswith('#line '), names=names)

    def test_lines_diagnostic(self):
        out = self.grab('boom', directives=True)
        line = self.lineno(U, 'static_assert(sizeof(T) == 0, "boom fired");')
        for cxx in self.compilers():
            r = syntax(self.fx.parent, prelude(self.fx) + out + 'int main() { return boom(1); }\n', cxx)
            hits = re.findall(rf'^{re.escape(U)}:(\d+):\d+: error', r.stderr, re.M)
            self.true(r.returncode != 0 and hits and int(hits[0]) == line, cxx=cxx, want=line, hits=hits, err=r.stderr[-2000:])


class Resolve(FixtureBase):
    def quals(self, name):
        return sorted((self.ix.units[i]['qual'], self.ix.units[i]['header'], self.ix.units[i]['ext'][0]) for i in self.ix.resolve(name))

    def test_resolve(self):
        L = lambda t: self.lineno(A, t)
        self.eq(self.quals('Point::isOdd'), [('Point::isOdd', A, L(POINT_METHODS['isOdd']))])
        self.eq(self.quals('isOdd'), [('isOdd', A, L('inline bool isOdd(int v) { return v & 1; }'))], what='namespace scope first')
        deep = [('outer::inner::deep', A, L('inline int deep(int x) { return x + 100; }'))]
        self.eq([self.quals(n) for n in ('outer::inner::deep', 'inner::deep', 'deep')], [deep] * 3)
        self.eq(self.quals('alpha_detail::thrice'), [('alpha_detail::thrice', A, L('inline int thrice(int x) { return 3 * x; }'))])
        self.eq(self.quals('gammaF'), sorted([('gammaF', A, L('inline int gammaF(int x) { return x * 3; }')),
                                              ('gammaF', U, self.lineno(U, 'inline int gammaF(lng x) { return int(x) * 1000; }'))]))
        self.eq(self.quals('helperA'), [('helperA', A, L(HELPER_A[2])), ('helperA', A, L(HELPER_A[3]))])
        self.eq([self.quals(n) for n in ('nosuch', 'Point::nosuch', 'inner::isOdd', 'Box::norm')], [[]] * 4)

    def test_grab_unknown(self):
        with self.assertRaises(G.GrabError) as e:
            self.grab('helperA', 'nosuch')
        self.eq(str(e.exception), "unknown name 'nosuch' (try --find)")
        with self.assertRaises(G.GrabError) as e:
            self.grab('helpera')
        self.assertTrue(str(e.exception).startswith("unknown name 'helpera' (did you mean helperA") and str(e.exception).endswith('? try --find)'),
                        self.info(error=str(e.exception)))

    def test_grab_suggest(self):
        # case ignored, closest first, at most five, each one a name grab resolves; bare typos get top-level names only,
        # qualified ones members too; detail names and far names never
        S = lambda n: G.suggest(self.ix, n)
        cases = {'helpera': 'helperA', 'HELPERA': 'helperA', 'isodd': 'isOdd', 'Point::twicenorm': 'Point::twiceNorm', 'Point::nrom': 'Point::norm', 'point': 'Point'}
        for typo, first in cases.items():
            got = S(typo)
            self.assertTrue(got[:1] == [first] and len(got) <= 5 and all(self.ix.resolve(g) for g in got), self.info(typo=typo, got=got))
        for typo in ('twicenorm', 'helpera', 'isodd', 'thrise', 'twise'):
            self.assertTrue(not any('::' in g or g in ('twiceNorm', 'norm', 'dotP') for g in S(typo)), self.info(typo=typo, got=S(typo)))
        for typo in ('thrise', 'twise', 'alpha_detail::thrise', 'alpha_detail::twise'):
            self.assertTrue(not any('thrice' in g or 'twice' == g.split('::')[-1] for g in S(typo)), self.info(typo=typo, got=S(typo)))
        self.eq(S('qqqqqqqq'), [])


class Cli(FixtureBase):
    def main(self, *argv, path=None):
        out, err = io.StringIO(), io.StringIO()
        env = {'PATH': str(path)} if path else {}
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), patch.object(G, 'Index', lambda *a, **k: self.ix), \
                patch.object(G, 'ROOT', self.fx), patch.dict(os.environ, env):
            try:
                code = G.main(list(argv))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def empty_path(self):
        p = self.tmp / 'bin'
        p.mkdir(exist_ok=True)
        return p

    def test_cli_names(self):
        code, out, err = self.main('--no-copy', 'helperA')
        self.eq((code, out, err), (0, '#include <cassert>\n\n' + '\n'.join(HELPER_A) + '\n', ''))
        code, out, err = self.main('--no-copy', '--lines', 'helperA')
        self.eq((code, out.split('\n')[0], o_line_problems(out, self.texts())), (0, f'#line 2 "{A}"', []), err=err)
        code, out, err = self.main('--no-copy', 'helperA', 'nosuch')
        self.eq((code, out, err), (1, '', "grab: unknown name 'nosuch' (try --find)\n"))

    def test_cli_find(self):
        self.eq(self.main('--find', 'odd'), (0, 'no match\n', ''), what='--find reads inventory rows (14-search_tester.py), never the index')

    def test_cli_arguments(self):
        f = self.tmp / 'a.cpp'
        f.write_text('void solve(int t) {}\n')
        for argv in ([], ['--no-copy'], ['x', '--find', 'y'], ['--into', str(f), '--find', 'y'], ['x', '--into', str(f)]):
            code, out, err = self.main(*argv)
            self.true(code == 2 and 'give names, --into FILE or --find WORDS' in err and out == '', argv=argv, err=err)
        self.eq(f.read_text(), 'void solve(int t) {}\n', what='argument errors leave --into files alone')

    def test_cli_into(self):
        f = self.tmp / 'sol.cpp'
        f.write_text('void solve(int t) { printf("%d\\n", helperA(t)); }\n')
        code, out, err = self.main('--into', str(f))
        self.eq((code, out, err), (0, '', f'{f}: block holds helperA\n'))
        self.true(f.read_text().startswith('// grab begin: helperA\n'), text=f.read_text())
        f.write_text('void solve(int t) { printf("%d\\n", t); }\n')
        self.eq(self.main('--into', str(f)), (0, '', f'{f}: block holds nothing (no library names used)\n'))
        g = self.tmp / 'nosolve.cpp'
        g.write_text('int main() { return helperA(1); }\n')
        code, out, err = self.main('--into', str(g))
        self.eq((code, err), (1, f'grab: {g}: no "void solve(" line to put the block above\n'))
        f.write_text('void solve(int t) { Point p(t, 1); printf("%d\\n", p.norm()); }\n')
        self.eq(self.main('--into', str(f), '--min')[0], 0)
        self.true(POINT_METHODS['isOdd'] not in f.read_text(), text=f.read_text(), what='--min prunes')
        self.eq(self.main('--into', str(f))[0], 0)
        self.true(POINT_METHODS['isOdd'] in f.read_text(), text=f.read_text(), what='default keeps the root whole')
        code, out, err = self.main('--min', 'helperA')
        self.true(code == 2 and '--min needs --into' in err, err=err)
        code, out, err = self.main('--into', str(self.tmp / 'missing.cpp'))
        self.true(code == 1 and err.startswith('grab: ') and 'missing.cpp' in err, err=err, what='OSError reported')

    def test_cli_copy(self):
        code, out, err = self.main('helperA', path=self.empty_path())
        self.eq((code, err), (0, 'grab: 5 lines, not copied (no wl-copy, xclip, xsel or pbcopy)\n'))
        fake = self.tmp / 'fake'
        fake.mkdir()
        sink = self.tmp / 'clipboard.txt'
        tool = fake / 'wl-copy'
        tool.write_text(f"#!/bin/sh\nexec /bin/cat > '{sink}'\n")
        tool.chmod(0o755)
        code, out, err = self.main('helperA', path=fake)
        self.eq((code, err, sink.read_text()), (0, 'grab: 5 lines, copied (wl-copy)\n', out))
        sink.unlink()
        code, out2, err = self.main('--no-copy', 'helperA', path=fake)
        self.eq((code, out2, err, sink.exists()), (0, out, '', False), what='--no-copy prints only')


class Tokens(FixtureBase):
    def test_declared(self):
        code = 'mt19937_64 rng(1); DSU dsu(n); x = a * inv(b);'
        self.eq(G.declared(code) & {'rng', 'dsu', 'inv', 'x', 'a', 'b', 'n', 'DSU', 'mt19937_64'}, {'rng', 'dsu'})
        cases = {'int lonely = 3;': {'lonely'}, 'vector<int> helperA{1};': {'helperA'}, 'struct Point { int q; };': {'Point'},
                 'using Cell = int;': {'Cell'}, 'return useNorm(p);': set(), 'p.norm(); q->size(); A::helperA(2);': set(),
                 'auto f = [&](int k) { return k; };': {'f'}, 'for (int i = 0; i < n; ++i) {}': set(),
                 # members, locals and parameters only shadow; anonymous and named namespaces are namespace scope
                 'struct Brute { ulng phi = 1; };': {'Brute'}, 'int main() { int local = 2; }': {'main'},
                 'namespace { lng cnt = 0; } namespace a::b { int deep; }': {'cnt', 'deep'},
                 'auto pos = [&](typename SortedList<T, C>::iterator it) {};': {'pos'},
                 'struct MyB : public Base, virtual Other { int z; };': {'MyB'},
                 # every declarator of a declaration; a type at the end of a line declares nothing
                 'int n, rng, k;': {'n', 'rng', 'k'}, 'lng a = 1, dot = f(1, 2), *p = nullptr;': {'a', 'dot', 'p'},
                 'std::tuple<int, lng, int> t;': {'t'}, 'std::pair<int, int> p, q;': {'p', 'q'}, 'vector<int> v = {1, 2}, w;': {'v', 'w'},
                 'int x = a < b, y;': {'x', 'y'}, 'bool ok = a == b, z;': {'ok', 'z'}, 'void f() { int a, b; }\nint u, w;': {'f', 'u', 'w'},
                 'static DSU\nd(5);': {'d'}, 'printf("%d", g(a, b));': set()}
        for text, want in cases.items():
            self.eq(G.declared(text), want, text=text)

    def test_roots_of(self):
        text = ('void solve(int t) { int n = 3; Point p(1, 2); printf("%d %d %d %d %d", useNorm(p), p.size(), betaUse(n), '
                'alpha_detail::thrice(2), lonely(1)); } // helperA in a comment, "isOdd" in a string')
        q = lambda roots: sorted(self.ix.units[i]['qual'] for i in roots)
        roots, ids = G.roots_of(self.ix, text)
        self.eq(q(roots), ['Point', 'alpha_detail::thrice', 'betaUse', 'lonely', 'useNorm'])
        self.true({'p', 'size', 'useNorm'} <= ids and 'helperA' not in ids and 'isOdd' not in ids, ids=sorted(ids))
        self.eq(q(G.roots_of(self.ix, text, {A})[0]), ['Point', 'alpha_detail::thrice', 'useNorm'])
        self.eq(q(G.roots_of(self.ix, text, {U, B})[0]), ['betaUse', 'lonely'])
        self.eq(q(G.roots_of(self.ix, 'int lonely = 2; void solve(int t) { lonely += twice(t) + deep(1) + Point::isOdd(1); }')[0]),
                ['Point', 'isOdd', 'outer::inner::deep'], what='own names and unqualified detail names out; Point::isOdd spells isOdd')

    def test_roots_of_macros_and_locals(self):
        q = lambda text: sorted(self.ix.units[i]['qual'] for i in G.roots_of(self.ix, text)[0])
        self.eq(q('#define PT Point // lonely\n#define F(x, helperA) helperA(x) + useNorm(x) + "isOdd"\nvoid solve() { PT p(1, 2); }'),
                ['Point', 'useNorm'], what='#define bodies name roots; their parameters, literals and comments do not')
        self.eq(q('#define lonely 3\nvoid solve() { int x = lonely; }'), [], what='a macro is the file\'s own name')
        self.eq(q('void solve() { auto useNorm = [&](auto &&useNorm, int u) -> int { return u ? useNorm(useNorm, u - 1) : 0; }; useNorm(useNorm, 3); }'), [],
                what='a local lambda')
        self.eq(q('int go(int lonely) { return lonely; }\nstruct S { int betaUse; int f() const { return betaUse; } };\nvoid solve() { S s; s.betaUse = go(1); }'), [],
                what='a parameter and a member')
        self.eq(q('void solve() { { int lonely = 1; } printf("%d", lonely(2)); for (int useNorm = 0; useNorm < 1; useNorm++) {} }'), ['lonely'],
                what='a use outside the local scope names the library')
        self.eq(sorted(G.local_names('void f() { for (auto v : g) h(v); int a = 1, b = a; x = c * d; }')), ['a', 'b', 'v'])

    def test_grab_text(self):
        text = 'void solve(int t) { Point p(t, 1); printf("%d %d\\n", p.norm(), alpha_detail::thrice(t)); }\nint main() { solve(2); }\n'
        out, names = G.grab_text(text, self.fx, self.ix)
        self.eq(names, ['Point', 'alpha_detail::thrice'])
        kept, dropped = point('norm')
        lines = stripped(out)
        self.eq(([k for k in [k for k in kept if k != HASH] + ['namespace alpha_detail {', 'inline int thrice(int x) { return 3 * x; }'] if k not in lines],
                 [d for d in dropped + ['inline int twice(int x) { return 2 * x; }'] if d in lines]), ([], []), out=out)
        self.eq(G.grab_text('int main() { return 0; }\n', self.fx, self.ix), ('', []))
        out, names = G.grab_text(text, self.fx, self.ix, allowed={U})
        self.eq((out, names), ('', []))


class Into(FixtureBase):
    SOL = ('#include <cstdio>\n// solution\nint helperLocal = 1;\n\nvoid solve(int t) {\n'
           '    printf("%d %d %d\\n", helperA(t), useAlias(t), alpha_detail::thrice(t));\n}\nint main() { solve(2); }\n')

    def into(self, f):
        return G.into(f, self.fx, self.ix)

    def test_into_insert_and_rerun(self):
        f = self.tmp / 'sol.cpp'
        f.write_text(self.SOL)
        self.eq(self.into(f), ['alpha_detail::thrice', 'helperA', 'useAlias'])
        text = f.read_text()
        lines = text.split('\n')
        b, e, s = lines.index('// grab begin: alpha_detail::thrice helperA useAlias'), lines.index('// grab end'), lines.index('void solve(int t) {')
        self.true(b == 4 and b < e and e + 1 == s and lines[:4] == self.SOL.split('\n')[:4], text=text)
        self.eq('\n'.join(lines[:b] + lines[e + 1:]), self.SOL, what='only the block was added')
        block = stripped('\n'.join(lines[b:e]))
        self.true({'inline int thrice(int x) { return 3 * x; }', 'inline int twice(int x) { return 2 * x; }', HELPER_A[2]} <= block
                  and 'inline int unusedA(int x) { return x * 7; }' not in block, text=text)
        for cxx in self.compilers():
            self.eq(build_run(self.fx.parent, prelude(self.fx) + text, cxx), '3 9 6\n', cxx=cxx, text=text)
        self.eq(self.into(f), ['alpha_detail::thrice', 'helperA', 'useAlias'])
        self.eq(f.read_text(), text, what='rerun is identical')

    def test_into_stale_and_removed(self):
        f = self.tmp / 'sol.cpp'
        f.write_text(self.SOL)
        self.into(f)
        f.write_text(f.read_text().replace('helperA(t), useAlias(t), alpha_detail::thrice(t)', 'lonely(t), t, t'))
        self.eq(self.into(f), ['lonely'])
        text = f.read_text()
        self.true(text.count('// grab begin:') == 1 and '// grab begin: lonely\n' in text and 'useAlias' not in text.split('// grab end')[0]
                  and 'inline int lonely(int x) { return x; }' in text, text=text)
        for cxx in self.compilers():
            self.eq(build_run(self.fx.parent, prelude(self.fx) + text, cxx), '2 2 2\n', cxx=cxx, text=text)
        f.write_text(text.replace('lonely(t), t, t', 't, t, t'))
        self.eq(self.into(f), [])
        self.eq(f.read_text(), self.SOL.replace('helperA(t), useAlias(t), alpha_detail::thrice(t)', 't, t, t'))

    def test_into_whole_and_min(self):
        src = 'void solve(int t) { Point p(t, 1); printf("%d\\n", p.norm()); }\nint main() { solve(2); }\n'
        f = self.tmp / 'sol.cpp'
        for prune, (kept, dropped) in ((False, (PRUNED_POINT + list(POINT_METHODS.values()) + [DECL, DEF], [])), (True, point('norm'))):
            f.write_text(src)
            self.eq(G.into(f, self.fx, self.ix, prune), ['Point'], prune=prune)
            text = f.read_text()
            block = stripped(text.split('// grab end')[0])
            self.eq(([k for k in kept if k not in block], [d for d in dropped if d in block]), ([], []), prune=prune, text=text)
            for cxx in self.compilers():
                self.eq(build_run(self.fx.parent, prelude(self.fx) + text, cxx), '5\n', cxx=cxx, prune=prune, text=text)

    def test_into_errors(self):
        f = self.tmp / 'sol.cpp'
        for text, msg in (('int main() { return helperA(1); }\n', 'no "void solve(" line to put the block above'),
                          ('// grab begin: helperA\nvoid solve(int t) {}\n', '"// grab begin:" without a following "// grab end"'),
                          ('// grab end\n// grab begin: helperA\nvoid solve(int t) {}\n', '"// grab begin:" without a following "// grab end"')):
            f.write_text(text)
            with self.assertRaises(G.GrabError) as e:
                self.into(f)
            self.eq((str(e.exception), f.read_text()), (f'{f}: {msg}', text))


class Bundle(FixtureBase):
    SRC = ('// sol\n#include "../../../05-Mathematics/01-beta.hpp"\n#include "../../../02-Data Structures/01-alpha.hpp"\n\n'
           'void solve(int t) { printf("%d %d\\n", betaUse(t), useAlias(t)); }\nint main() { solve(3); }\n')
    REL = '97-Online Testing/src/j/sol.cpp'

    def source(self, text, name='sol.cpp'):
        p = self.fx / '97-Online Testing/src/j' / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        self.addCleanup(p.unlink)
        return p

    def test_bundle_compiles_with_lines(self):
        out = G.bundle(self.source(self.SRC), self.fx, self.ix)
        lines = out.split('\n')
        self.eq(lines[:2], ['// sol', f'#line 1 "{T}"'])
        self.true(f'#line 1 "{D}"' in lines and f'#line 3 "{self.REL}"' in lines and '#include "' not in out, out=out)
        texts = self.texts() | {self.REL: [o_expected_line(l) for l in self.SRC.split('\n')]}
        self.eq(o_line_problems(out, texts, (self.REL, 1)), [], out=out)
        self.eq(o_sections(out)[:2], [T, D])
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '8 11\n', cxx=cxx, out=out)

    def test_bundle_error_line(self):
        src = self.SRC.replace('\nvoid solve', '\nint broken = undefined_name_xyz;\nvoid solve')
        want = src.split('\n').index('int broken = undefined_name_xyz;') + 1
        out = G.bundle(self.source(src), self.fx, self.ix)
        for cxx in self.compilers():
            r = syntax(self.tmp, out, cxx)
            hits = re.findall(rf'^{re.escape(self.REL)}:(\d+):\d+: error', r.stderr, re.M)
            self.true(r.returncode and hits == [str(want)], cxx=cxx, want=want, hits=hits, err=r.stderr[-2000:])

    def test_bundle_non_library_include(self):
        (self.fx / '97-Online Testing/src/j').mkdir(parents=True, exist_ok=True)
        local = self.source('#pragma once\n', 'local.hpp')
        self.assertTrue(local.exists())
        p = self.source('#include "../../../02-Data Structures/01-alpha.hpp"\n#include "local.hpp"\nint main() {}\n', 'bad.cpp')
        with self.assertRaises(G.GrabError) as e:
            G.bundle(p, self.fx, self.ix)
        self.eq(str(e.exception), '97-Online Testing/src/j/bad.cpp:2: local.hpp is not a library header (use --bundler oj-bundle)')

    def test_bundle_passthrough_and_template_only(self):
        text = '#include <cstdio>\nint main() { printf("1\\n"); }\n'
        self.eq(G.bundle(self.source(text, 'plain.cpp'), self.fx, self.ix), text)
        src = '#include "../../../01-Core/01-template.hpp"\nint main() { lng x = 4; printf("%lld\\n", (long long)x); }\n'
        out = G.bundle(self.source(src, 'tpl.cpp'), self.fx, self.ix)
        self.true(out.startswith(f'#line 1 "{T}"\n') and f'#line 2 "97-Online Testing/src/j/tpl.cpp"' in out and D not in out, out=out)
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '4\n', cxx=cxx, out=out)


WRAP = '''#pragma once
#include "../01-Core/01-template.hpp"

namespace wrap_detail {
    template<int K>
    struct Value {
        int v;
        Value(int x) : v(x) {}
        int pow() const { return v * K; }
        int sqrt() const { return v + K; }
    };
} // namespace wrap_detail

template<int K>
using Wrap = wrap_detail::Value<K>;
using wrap7 = Wrap<7>;

struct Base {
    int b = 1;
    int get2() const { return 2 * b; }
    bool operator==(const Base &o) const { return b == o.b; }
    struct Inner {
        int w;
        Inner(int x) : w(x) {}
        int twice() const { return 2 * w; }
    };
};

struct Derived : public Base {
    int d = 3;
};

enum class Kind { Plain, Odd };

template<typename T>
struct Box {
    T v;
    T get() const { return v; }
};

template<typename T>
struct UOnly {
    static_assert(std::is_unsigned_v<T>);
    T v;
};

template<typename T>
int callG(T t) { return g(t); }

inline constexpr int POISONW = 5;
#ifdef WRAP_EXTRA
inline int pick() { return POISONW + 1; }
#else
inline int pick() { return 1; }
#endif

template<int K = 2>
int twiceK(int x) { return K * x; }

template<int K = 2>
int useValue(int x) { wrap_detail::Value<K> v(x); return v.pow(); }
'''


MODE_HPP = '#pragma once\n#include "../01-Core/01-template.hpp"\n\ninline int mode() {\n#ifdef B_FAST\n    return 1;\n#else\n    return 2;\n#endif\n}\n'
Y_HPP = '#pragma once\n#include "../01-Core/01-template.hpp"\n\nstruct YT { int y = 5; };\ninline int g(YT t) { return t.y; }\n'
FOLD_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\ntemplate<typename M>\nstruct Folder {\n'
            '    typename M::S fold(typename M::S a) const { return M::op(a, M::e()); }\n};\n')
MONOIDS_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\ntemplate<typename T>\nstruct Sum {\n    using S = T;\n'
               '    static S op(S a, S b) { return a + b; }\n    static S e() { return S(0); }\n};\n')
NET_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\nstruct NetLike { int n = 0; };\n'
           'struct Net {\n    int n = 0, adj[4] = {};\n    void link(int v) { adj[n++] = v; }\n'
           '    int operator[](int v) const { return adj[v]; }\n    int unusedNet() const { return 1; }\n};\n'
           'template<typename G = Net> int netSize(const G &g) { return g.n; }\n'
           'template<typename G> int netFirst(const G &g) { return g[0] + g.n; }\n'
           'template<typename S> int seqLen(const S &s) { return int(s.size()); }\n'
           'struct Walker {\n    int s;\n    template<typename G = Net> Walker(const G &g) : s(g.n) {}\n};\n'
           'struct NetStat {\n    int a;\n    int twice() const { return 2 * a; }\n    int unusedStat() const { return 0; }\n};\n'
           'inline NetStat netStat(int a) { return NetStat{a}; }\n'
           'struct AddM {\n    int op(int a, int b) const { return a + b; }\n    int e() const { return 0; }\n};\n'
           'template<typename M> int foldM(const M &m, int a) { return m.op(a, m.e()); }\n'
           'namespace net_detail {\ntemplate<typename G> int peek(const G &g) { return g[0] + g.n; }\n} // namespace net_detail\n'
           'template<typename T>\nstruct BaseOps {\n    T v{};\n    T add(T x) const { return v + x; }\n    T sub(T x) const { return v - x; }\n'
           '    T unusedOps() const { return v; }\n};\n'
           'template<typename T>\nstruct UsesBase : BaseOps<T> {\n    using B = BaseOps<T>;\n    using B::add, B::sub;\n'
           '    T twiceAdd(T x) const { return add(x) * 2; }\n};\n')
NET_USE_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n#include "09-net.hpp"\n\n'
               'struct BaseG { int n = 1; };\nstruct DerivedG : BaseG {\n    int extra = 2;\n};\n'
               'struct Gr {\n    int n = 2, at[2] = {7, 8};\n    int operator[](int k) const { return at[k]; }\n};\n'
               'template<typename G> int netLast(const G &g) { return g[g.n - 1]; }\n'
               'template<typename G> int derivedSum(const G &g) { return g.extra + g.n; }\n')
REACH_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n#include "09-net.hpp"\n\n'
             'struct Holder {\n    int f(const NetStat &s) const;\n};\n'
             'inline int Holder::f(const NetStat &s) const { return s.a + 1000; }\n'
             'namespace reach_detail {\n    template<typename T> T mul(T a, T b) { return a * b + 1000; }\n'
             '    template<typename T> T key(T x) { return x + 1000; }\n    struct Box { int v; };\n'
             '    inline int open(Box b) { return b.v; }\n    template<typename T> T twice(T x) { return 2 * x; }\n'
             '} // namespace reach_detail\n')
REACH_USE_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n#include "11-reach.hpp"\n\n'
                 'template<typename C> struct Ctx {\n    static int twice(int a) { return C::mul(a, 2); }\n};\n'
                 'struct M2 {\n    static int mul(int a, int b) { return a * b; }\n};\n'
                 'inline int useCtx(int a) { return Ctx<M2>::twice(a); }\n'
                 'namespace use_detail {\n    template<typename T> T key(T x) { return x + 1; }\n'
                 '    template<typename T> T run(T x) { return key(x); }\n} // namespace use_detail\n'
                 'inline int useKey(int x) { return use_detail::run(x); }\n'
                 'template<typename B> int peekBox(B b) { return open(b); }\n'
                 'inline int useBox() { return peekBox(reach_detail::Box{9}); }\n'
                 'template<typename T> T viaUsing(T x) { using namespace reach_detail; return twice(x); }\n')
LOOKUP_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'namespace e_detail {\n'
              '    enum class Color { R, G };\n'
              '    inline int code(Color c) { return int(c) + 7; }\n'
              '} // namespace e_detail\n'
              'template<typename T> int codeOf(T t) { return code(t); }\n'
              'inline int useColor() { return codeOf(e_detail::Color::G); }\n'
              'namespace q_detail {\n'
              '    template<typename T> T helper(T x) { return x + 1; }\n'
              '    template<typename T> T g(T x);\n'
              '} // namespace q_detail\n'
              'template<typename T> T q_detail::g(T x) { return helper(x); }\n'
              'inline int useG() { return q_detail::g(3); }\n'
              'namespace al_detail {\n'
              '    template<typename T> T af(T x) { return x * 5; }\n'
              '    template<typename T> T af(T x, T y) { return x * y; }\n'
              '} // namespace al_detail\n'
              'namespace al = al_detail;\n'
              'template<typename T> T callAl(T x) { return al::af(x); }\n'
              'inline int useAl() { return callAl(2); }\n'
              'template<typename T> T gf(T x) { return x + 5; }\n'
              'template<typename T> T gf(T x, T y) { return x + y; }\n'
              'template<typename T> T callGf(T x) { return ::gf(x); }\n'
              'inline int useGf() { return callGf(2); }\n'
              'namespace ud_detail {\n'
              '    template<typename T> T uf(T x) { return x * 3; }\n'
              '    template<typename T> T uf(T x, T y) { return x - y; }\n'
              '} // namespace ud_detail\n'
              'using ud_detail::uf;\n'
              'template<typename T> T callUf(T x) { return uf(x); }\n'
              'inline int useUf() { return callUf(2); }\n'
              'namespace inner_ns {\n'
              '    template<typename T> T callUf2(T x) { using ud_detail::uf; return uf(x, x + 1); }\n'
              '} // namespace inner_ns\n'
              'inline int useUf2() { return inner_ns::callUf2(2); }\n'
              'struct Other { int v = 4; };\n'
              'template<typename T> struct A {\n'
              '    T x{};\n'
              '    T f() const;\n'
              '    template<typename U> U g(U u) const;\n'
              '    static int cnt;\n'
              '    int unused() const;\n'
              '};\n'
              'template<typename T> T A<T>::f() const { return x + 1; }\n'
              'template<typename T> template<typename U> U A<T>::g(U u) const { return u + U(x); }\n'
              'template<typename T> int A<T>::cnt = 11;\n'
              'template<typename T> int A<T>::unused() const { return 99; }\n'
              'struct B {\n'
              '    int v;\n'
              '    explicit B(int x);\n'
              '    struct Inner { int h() const; };\n'
              '    int take(const Other &o) const;\n'
              '};\n'
              'inline B::B(int x) : v(x) {}\n'
              'inline int B::Inner::h() const { return 21; }\n'
              'inline int B::take(const Other &o) const { return o.v + v; }\n'
              'inline int useOther() { return Other{}.v; }\n'
              'inline int useA() { return A<int>{}.f() + A<int>{}.g(2) + A<int>::cnt; }\n'
              'inline int useB() { return B(3).v + B::Inner{}.h(); }\n'
              'namespace outer {\n'
              '    template<typename T> T nf(T x) { return x + 100; }\n'
              '    template<typename T> T nf(T x, T y) { return x + y; }\n'
              '    namespace mid {\n'
              '        template<typename T> T mf(T x) { return x + 200; }\n'
              '        template<typename T> T mf(T x, T y) { return x + y; }\n'
              '        template<typename T> T callNf(T x) { return nf(x); }\n'
              '    } // namespace mid\n'
              '    template<typename T> T callMf(T x) { return mid::mf(x); }\n'
              '} // namespace outer\n'
              'inline int useNest() { return outer::mid::callNf(1) + outer::callMf(1); }\n'
              'namespace tk_detail {\n'
              '    template<int K, typename T> T tf(T x) { return x + K; }\n'
              '    template<int K, typename T> T tf(T x, T y) { return x + y + K; }\n'
              '} // namespace tk_detail\n'
              'template<typename T> T callTk(T x) { return tk_detail::template tf<3>(x); }\n'
              'inline int useTk() { return callTk(2); }\n'
              'namespace r_detail {\n'
              '    template<int J> int digit(int x) { return x + J; }\n'
              '    template<typename T> T rg(T x);\n'
              '    template<typename T> T rg(T x, T y) { return x + y; }\n'
              '    template<int K> int sum(int x);\n'
              '} // namespace r_detail\n'
              'template<typename T> T r_detail::rg(T x) { return x * 7; }\n'
              'template<int K> int r_detail::sum(int x) { return digit<K>(x); }\n'
              'template<typename T> T callRg(T x) { return r_detail::rg(x); }\n'
              'inline int useRg() { return callRg(2); }\n'
              'inline int useSum() { using namespace r_detail; return sum<3>(4); }\n')
LOOKUP2_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'namespace ov_detail {\n'
              '    struct Heavy { int v = 42; int unusedHeavy() const { return 1; } };\n'
              '    template<typename T> T twice(T x);\n'
              '} // namespace ov_detail\n'
              'template<typename T> T ov_detail::twice(T x) { return x * Heavy{}.v; }\n'
              'inline int twice(int x) { return 2 * x; }\n'
              'namespace cc_detail {\n'
              '    template<typename T> T step(T x) { return x * 3; }\n'
              '} // namespace cc_detail\n'
              'namespace c1 = cc_detail;\n'
              'namespace c2 = c1;\n'
              'template<typename T> T useC(T x) { return c2::step(x); }\n'
              'inline int runC() { return useC(2); }\n'
              'template<typename T> T useD(T x) { using namespace c1; return step(x); }\n'
              'inline int runD() { return useD(2); }\n'
              'namespace ao_detail {\n'
              '    namespace deep {\n'
              '        struct Far { int v = 5; };\n'
              '    } // namespace deep\n'
              '    template<typename T> T far(T x) { return x + 900; }\n'
              '} // namespace ao_detail\n'
              'template<typename T> struct W {\n'
              '    T far(T x) const { return x; }\n'
              '    T go(T x) const { return far(x); }\n'
              '};\n'
              'inline int runFar() { ao_detail::deep::Far f; return W<int>{}.go(f.v); }\n'
              'namespace fd_detail {\n'
              '    struct Tok { int v; friend int peek(Tok t); };\n'
              '    inline int peek(Tok t);\n'
              '} // namespace fd_detail\n'
              'inline int usePeek() { return fd_detail::peek(fd_detail::Tok{6}); }\n'
              'inline int fd_detail::peek(Tok t) { return t.v + 1; }\n'
              'namespace fp_detail {\n'
              '    template<typename F> int viaFriend(int x, F f);\n'
              '    struct Safe {\n'
              '        int open() const { return 1; }\n'
              '    protected:\n'
              '        template<typename F> friend int viaFriend(int x, F f);\n'
              '        friend int alsoFriend(int x);\n'
              '        static int hidden(int x) { return x + 40; }\n'
              '    };\n'
              '    template<typename F> int viaFriend(int x, F f) { return f(Safe::hidden(x)); }\n'
              '    inline int alsoFriend(int x) { return Safe::hidden(x) - 1; }\n'
              '} // namespace fp_detail\n'
              'inline int useFriend() { return fp_detail::viaFriend(1, [](int y) { return y + 1; }); }\n'
              'inline int useFriend2() { return fp_detail::alsoFriend(1); }\n'
              'namespace es_detail {\n'
              '    template<typename T> int f(T) { return 1; }\n'
              '} // namespace es_detail\n'
              'template<> inline int es_detail::f<int>(int) { return 2; }\n'
              'inline int useEs() { return es_detail::f(5) * 10 + es_detail::f(1.5); }\n'
              'template<typename T> int callEs(T x) { return es_detail::f(x); }\n'
              'inline int useEs2() { return callEs(5); }\n')
SPEC_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
            'struct Sel { template<int K> int get() const { return K; } };\n'
            'template<> inline int Sel::get<1>() const { return 100; }\n'
            'template<typename T> struct Bx { int f() const { return 1; } };\n'
            'template<> inline int Bx<int>::f() const { return 2; }\n'
            'inline int f(int) { return 0; }\n')
OVER_A_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'inline int over(int x) { return x + 1; }\n'
              'inline int useOver() { return over(2); }\n'
              'template<typename T> int gen(T t) { return over(t); }\n')
OVER_C_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'struct Ct { int v; };\n')
OVER_B_HPP = ('#pragma once\n#include "19-over_a.hpp"\n#include "21-over_c.hpp"\n\n'
              'struct Big { int v; };\n'
              'inline int over(Big b) { return b.v; }\n'
              'inline int bigUse() { return over(Big{5}); }\n'
              'inline int over(Ct c) { return c.v; }\n')
VARTPL_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n#include <utility>\n\n'
              'namespace vt_detail {\n'
              '    constexpr int VN = 4;\n'
              '    struct Wide { int v[VN]; };\n'
              '    inline int a(int) { return 0; }\n'
              '    inline int helper() { return 0; }\n'
              '    template<bool B> inline constexpr Wide WIDE = [] { // one helper row per entry.\n'
              '        Wide s{}; for (int a = 0; a < VN; ++a) { s.v[a] = a * a + B; } return s;}();\n'
              '    struct Box {\n'
              '        int pad = 1;\n'
              '        template<int M> constexpr int f() const { return M + pad; }\n'
              '        int g() const { return 0; }\n'
              '    };\n'
              '    template<typename T> inline constexpr int TF = T{}.template f<3>();\n'
              '    template<typename T> concept Small = sizeof(T) <= 8;\n'
              '    template<Small> inline constexpr int SM = 4;\n'
              '    inline std::pair<int, int> operator+(std::pair<int, int> x, std::pair<int, int> y) { return {x.first + y.first, x.second + y.second}; }\n'
              '    inline int unusedOps() { return 0; }\n'
              '} // namespace vt_detail\n'
              'constexpr int VT_SCALE = 7;\n'
              'template<int K> inline constexpr int SC = int(K * VT_SCALE);\n'
              '#ifdef WANT_OPS\n'
              'inline std::pair<int, int> doubled(std::pair<int, int> x) { using namespace vt_detail; return x + x; }\n'
              '#else\n'
              'inline std::pair<int, int> doubled(std::pair<int, int> x) { return x; }\n'
              '#endif\n'
              'template<int K> struct Steps {\n'
              '    struct Cell { int x; };\n'
              '    template<typename T> static constexpr T scaled = T(vt_detail::WIDE<K % 2 == 1>.v[2]) * Cell{K}.x;\n'
              '    static int at(int i) { return vt_detail::WIDE<K % 2 == 1>.v[i]; }\n'
              '    int other() const { return 0; }\n'
              '};\n')
ALIAS_A_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'namespace aa_detail {\n'
              '    template<typename T> T pick(T x) { return x + 1; }\n'
              '} // namespace aa_detail\n'
              'namespace h = aa_detail;\n'
              'template<typename T> T useA(T x) { return h::pick(x); }\n'
              'inline int runA() { return useA(1); }\n')
ALIAS_B_HPP = ('#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
              'namespace bb_detail {\n'
              '    template<typename T> T pick(T x) { return x + 2; }\n'
              '} // namespace bb_detail\n'
              'namespace h = bb_detail;\n')
GR_LINE = 'int operator[](int k) const { return at[k]; }'
NET_LINES = ['void link(int v) { adj[n++] = v; }', 'int unusedNet() const { return 1; }', 'int operator[](int v) const { return adj[v]; }']


# Restructure R5 fixtures (namespace blocks, member lookup, access labels, debugView hooks, shared Lite types, the
# harness's Lite cap and its lite report)
R5_DS, R5_GEO = '02-Data Structures', '03-Geometry'
BLOCKS_HPP = """#pragma once
#include "../01-Core/01-template.hpp"

namespace blk_detail {
    inline int one(int x) { return x + 1; }

    inline int spare(int x) { return x * 9; }
} // namespace blk_detail

inline int useOne(int x) { return blk_detail::one(x); }

namespace blk_detail {
    inline int two(int x) { return x + 2; }
} // namespace blk_detail

inline int useTwo(int x) { return blk_detail::two(x); }

struct Gap {
    int a = 1;

    int dropped() const { return 2; }
};
inline int useGap() { return Gap{}.a; }

namespace qq_detail {
    inline int three(int x) { return x + 3; }
} // namespace qq_detail

namespace qq_detail {
    inline int other(int x) { return x * 7; }
} // namespace qq_detail

inline int useThree(int x) { return qq_detail::three(x); }
"""
LOOK_HPP = """#pragma once
#include "../01-Core/01-template.hpp"

struct Sx {
    int v;
    int f() const { return v + 100; }
    int h() const { return v + 300; }
    static int k(int x) { return x + 400; }
    friend int g(const Sx &s) { return s.v + 7; }
    friend int g2(const Sx &s) { return s.v + 8; }
    template<typename F> int m(F fn) const { return fn(v) + 500; }
};
inline int f(int x) { return x + 1; }
inline int h(int x) { return x + 3; }
template<typename T> int callF(T x) { Sx s{1}; return f(x) + s.v; }
template<typename T = Sx> int callG(T x) { return g(x); }
struct Caller {
    template<typename T> int run(T x) const { Sx s{1}; return h(x) + s.v; }
};
template<typename T = Sx> int callK(T x) { return T::k(x.v); }
template<typename T> int callM(T x) { Sx s{2}; return s.m([&](int y) { return y + int(x); }); }
template<typename T> struct Box {
    T v;
    template<typename U> T add(U u) const { return v + T(u); }
    T twice(int k) const;
};
template<typename T> T Box<T>::twice(int k) const { return add(k) + add(k); }
struct Eq {
    int v;
    friend bool operator==(const Eq &, const Eq &) = default;
};
"""
ACC_HPP = """#pragma once
#include "../01-Core/01-template.hpp"

struct Acc {
public:
    int a = 1;
    int used() const { return a + 1; }
protected:
    int hiddenOnly() const { return 5; }
private:
    int b = 2;
public:
    int unusedAcc() const { return 9 + b; }
};
inline int useAcc() { Acc x; return x.used(); }
"""
VIEW_HPP = """#pragma once
#include "../01-Core/01-template.hpp"

struct Dv {
    int a = 1;
    int unusedDv() const { return 0; }
    // describes a
    // for debug only
    template<typename O>
    friend void debugView(const Dv &d, O &out) {
        out("a", d.a);
    }
};
inline int useDv() { return Dv{}.a; }
struct Hk {
    int a = 2;
    int get() const { return a; }

protected:
    int values() const { return a * 3; }
    template<typename O>
    friend void debugView(const Hk &h, O &out) {
        out("v", h.values());
    }
};
inline int useHk() { return Hk{}.get(); }
struct Nd {
    int a = 3;
    int get() const { return a; }
    template<typename O>
    friend void debugView(const Nd &d, O &out) { out.node(0, "a", d.node(0)); out.edge(1); }

protected:
    int node(int x) const { return x + a; }
    int edge(int x) const { return x; }
};
inline int useNd() { return Nd{}.get(); }
struct Nu {
    int a = 4;
    template<typename O>
    friend void debugView(const Nu &d, O &out) { out.node(0, "a", d.a); }
};
template<typename T> struct Bs {
    T a = 5;

protected:
    T node(int x) const { return x + a; }
};
template<typename T> struct Dr : Bs<T> {
    T get() const { return this->a; }
    template<typename O>
    friend void debugView(const Dr &d, O &out) { out.node(0, "a", d.node(0)); }
};
inline int useDr() { return Dr<int>{}.get(); }
"""
SP_HPP = """#pragma once
#include <iostream>
#include "../01-Core/01-template.hpp"

struct Sp {
    int a = 4;
    int get() const { return a; }
    Sp operator<<(int s) const { return Sp{a << s}; }
    friend std::ostream &operator<<(std::ostream &os, const Sp &p) { return os << p.text(); }

protected:
    int text() const { return a * 5; }
};
inline int useSp() { return (Sp{} << 1).get(); }
"""
NEST_HPP = """#pragma once
#include <iostream>
#include "../01-Core/01-template.hpp"

inline int nestShown(int v) { return v * 3; }
struct Ne {
    struct Item {
        struct Tag {
            int t = 1;
            // describes t
            template<typename O>
            friend void debugView(const Tag &g, O &out) { out("t", g.shown()); }

        protected:
            int shown() const { return t; }
        };
        int v = 2;
        Tag tag{};
        friend int operator<<(const Item &i, const Tag &g) { return i.v << g.t; }
        friend std::ostream &operator<<(std::ostream &os, const Item &i) { return os << i.v; }

        template<typename O>
        friend void debugView(const Item &i, O &out) {
            out("v", nestShown(i.v));
            debugView(i.tag, out);
        }
    };
    Item item;
    int unusedNe() const { return 0; }
};
inline int useNe() { Ne n; return n.item << n.item.tag; }
inline int slotShown(int s) { return s + 1; }
struct Nf {
    struct Slot {
        int s = 9;
        template<typename O>
        friend void debugView(const Slot &x, O &out) { out("s", slotShown(x.s)); }
    } slots[2];
};
struct No {
    struct In { int a = 1; template<typename O> friend void debugView(const In &x, O &out) { out("a", x.a); } };
    In in;
};
struct Np {
    struct Cell {
        int c = 3;
        int twice() const { return c * 2; }
        template<typename O>
        friend void debugView(const Cell &x, O &out) { out("c", x.shown()); }

    protected:
        int shown() const { return c + 1; }
    };
    Cell cell;
};
struct Nq {
    struct Cell {
        int c = 3;
        int twice() const { return used() * 2; }
        template<typename O>
        friend void debugView(const Cell &x, O &out) { out("c", x.used() + x.shown()); }

    protected:
        int used() const { return c; }
        int shown() const { return c + 1; }
    };
    Cell cell;
};
struct Nv {
    int a = 6;
    template<typename O>
    friend void debugView(const Nv &d, O &out) { out("a", d.a); }
};
struct Nw : Nv {
    template<typename O>
    friend void debugView(const Nw &d, O &out) { debugView(static_cast<const Nv &>(d), out); }
};
"""
POINT_LITE = """struct PointLite {
    lng x, y;
    PointLite operator-(PointLite o) const { return {x - o.x, y - o.y}; }
    lng cross(PointLite o) const { return x * o.y - y * o.x; }
    lng dot(PointLite o) const { return x * o.x + y * o.y; }
};
"""
LITE_HEAD = '#pragma once\n#include "../01-Core/01-template.hpp"\n\n'
OP_LITE = """struct PtLite { lng x, y; };
inline PtLite operator+(PtLite a, PtLite b) { return {a.x + b.x, a.y + b.y}; }
"""
NS_LITE = 'namespace geo_lite {\n    struct PtNLite { lng x, y; };\n} // namespace geo_lite\n'
LABELS = '''struct Lb {
    int a = 1;

    // --- QUERIES ---

    // T: O(1); M: O(1)
    int get() const { return a; }

    // --- UPDATES ---

    void set(int x) { a = x; }
};


// --- USERS ---

// T: O(1); M: O(1)
inline int useLb() { return Lb{}.get(); }


// --- SECOND GROUP ---

// T: O(1); M: O(1)
inline int lbTwo() { return 2; }
'''
R5_FILES = {
    f'{R5_DS}/27-labels.hpp': LITE_HEAD + LABELS,
    f'{R5_DS}/20-blocks.hpp': BLOCKS_HPP, f'{R5_DS}/21-look.hpp': LOOK_HPP, f'{R5_DS}/22-acc.hpp': ACC_HPP, f'{R5_DS}/23-view.hpp': VIEW_HPP, f'{R5_DS}/26-sp.hpp': SP_HPP, f'{R5_DS}/28-nest.hpp': NEST_HPP,
    f'{R5_GEO}/01-seg_lite.hpp': LITE_HEAD + POINT_LITE + '\ninline lng segLite(PointLite a, PointLite b, PointLite c) { return (b - a).cross(c - a); }\n',
    f'{R5_GEO}/02-hull_lite.hpp': LITE_HEAD + POINT_LITE + '\ninline lng hullLite(PointLite a, PointLite b) { return (b - a).x + a.cross(b); }\n',
    f'{R5_GEO}/03-dot_lite.hpp': LITE_HEAD + POINT_LITE + '\ninline lng dotLite(PointLite a, PointLite b) { return a.dot(b); }\n',
    f'{R5_GEO}/04-opa_lite.hpp': LITE_HEAD + OP_LITE + '\ninline lng opaLite(PtLite p, PtLite q) { return (p + q).x; }\n',
    f'{R5_GEO}/05-opb_lite.hpp': LITE_HEAD + OP_LITE + '\ninline lng opbLite(PtLite p, PtLite q) { return (p + q).y; }\n',
    f'{R5_GEO}/05-c_lite.hpp': LITE_HEAD + 'struct MarkLite { int m = 1; };\ninline int cLite() { return MarkLite{}.m; }\n',
    f'{R5_GEO}/06-d_lite.hpp': LITE_HEAD + 'struct MarkLite { int m = 2; };\ninline int dLite() { return MarkLite{}.m; }\n',
    f'{R5_GEO}/07-e.hpp': LITE_HEAD + 'struct SameT { int s = 3; };\ninline int eFn() { return SameT{}.s; }\n',
    f'{R5_GEO}/08-f.hpp': LITE_HEAD + 'struct SameT { int s = 3; };\ninline int fFn() { return SameT{}.s; }\n',
    f'{R5_GEO}/09-na_lite.hpp': LITE_HEAD + NS_LITE + '\ninline lng naLite(geo_lite::PtNLite p) { return p.x; }\n',
    f'{R5_GEO}/10-nb_lite.hpp': LITE_HEAD + NS_LITE + '\ninline lng nbLite(geo_lite::PtNLite p) { return p.y; }\n'}


def lite_lines(stem, k):
    """k one-line functions, each calling the one before: grab prints the last with what it uses in exactly k lines."""
    return ''.join(f'inline int {stem}Lite{j}(int x) {{ return {f"{stem}Lite{j - 1}(x)" if j else "x"} + {j}; }}\n' for j in range(k))


HOOK = '    // describes x\n    template<typename O>\n    friend void debugView(const {t} &p, O &out) {{\n        out("x", p.x);\n    }}\n'
PY_MAIN = """import functools
from math import gcd

LIMIT = 10


def _twice(x):
    return 2 * x


# scale doubles
# and adds a gcd
def scale(x):
    return _twice(x) + gcd(x, LIMIT)


def unused(x):
    return x


# a point
@functools.total_ordering
class Pt:
    def __init__(self, x):
        self.x = x

    def norm(self):
        return scale(self.x)

    def __repr__(self):
        return str(unused(self.x))

    def __lt__(self, o):
        return self.x < o.x
"""
LONG_FN = 'inline int longFn(int x) {\n' + '    x += 1;\n' * 88 + '    return x;\n}\n'  # 91 lines
HARN_FILES = {
    '01-Core/00-index.md': '## Basic\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n| `01-template.hpp` | yes | chmin | verified |\n',
    f'{R5_DS}/00-index.md': '## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                            '| `20-cap.hpp` | Basic | capFn; ghostName | verified |\n| `23-plan.hpp` | Basic | planFn | planned |\n'
                            '| `24-long.hpp` | Basic | longFn | verified |\n\n'
                            '## Advanced\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                            '| `21-big.hpp` | Advanced | bigFn | verified |\n| `22-hook.hpp` | Advanced | HookPt: ctor | verified |\n',
    f'{R5_DS}/20-cap.hpp': LITE_HEAD + '// adds one\ninline int capHelp(int x) { return x + 1; }\n\ninline int capFn(int x) { return capHelp(x) * 2; }\n',
    f'{R5_DS}/20-cap_lite.hpp': LITE_HEAD + lite_lines('cap', 88) + lite_lines('capTwo', 10),  # two independent forms, 98 lines
    f'{R5_DS}/21-big.hpp': LITE_HEAD + 'inline int bigFn(int x) { return x; }\n',
    f'{R5_DS}/21-big_lite.hpp': LITE_HEAD + lite_lines('big', 89) + 'inline int bigLite88(int x, int y) { return x + y; }\n',
    f'{R5_DS}/22-hook.hpp': LITE_HEAD + 'struct HookPt {\n    int x = 0;\n    HookPt(int v) : x(v) {}\n' + HOOK.format(t='HookPt') + '};\n',
    f'{R5_DS}/25-view.hpp': LITE_HEAD + 'struct ViewPt {\n    int node = 0;\n    template<typename O>\n    friend void debugView(const ViewPt &p, O &out) { out.node(0, "x", p.node); }\n};\n',
    f'{R5_DS}/22-hook_lite.hpp': LITE_HEAD + 'struct HookPtLite {\n    int x = 0;\n' + HOOK.format(t='HookPtLite') + '};\n' + lite_lines('hook', 85),
    f'{R5_DS}/23-plan.hpp': LITE_HEAD + 'inline int planFn() { return 0; }\n',
    f'{R5_DS}/24-long.hpp': LITE_HEAD + LONG_FN,
    '08-Python/00-index.md': '## Basic\n\n| Module | Tier | Operations | Status |\n|---|---|---|---|\n| `01-py.py` | Basic | scale; Pt::norm | verified |\n',
    '08-Python/01-py.py': PY_MAIN, '08-Python/01-py_lite.py': 'def scaleLite(x):\n    return x\n',
    '08-Python/02-fit_lite.py': 'class FitLite:\n    def __init__(self):\n' + '        self.x = 0\n' * 86 + '\n    def __repr__(self):\n        return "x"\n',
    '08-Python/03-over_lite.py': 'def overLite(x):\n' + '    x += 1\n' * 87 + '    return x\n\n',
    '01-Core/02-debug_lite.hpp': '#pragma once\n#define trace(...) 0\n' + '// x\n' * 199,
    '98-Team Notebook/02-selection.json': json.dumps({'selected': ['01-Core/01-template.hpp', f'{R5_DS}/22-hook.hpp']}) + '\n'}


class Extras(Base):
    """Aliases, unparsed-branch references, --into placement, bundles (aggregates, directives between includes),
    dependent lookup across kept headers, harness targets and probes, and the CLI's index error, on a fixture of their own."""
    W = '02-Data Structures/05-wrap.hpp'
    MODE, Y, FOLD = '02-Data Structures/06-mode.hpp', '02-Data Structures/07-ytype.hpp', '02-Data Structures/08-folder.hpp'
    NET, NET_USE = '02-Data Structures/09-net.hpp', '02-Data Structures/10-netuse.hpp'
    REACH, REACH_USE = '02-Data Structures/11-reach.hpp', '02-Data Structures/12-reachuse.hpp'
    LOOKUP = '02-Data Structures/13-lookup.hpp'
    LOOKUP2, ALIAS_A, ALIAS_B = '02-Data Structures/14-lookup2.hpp', '02-Data Structures/15-alias_a.hpp', '02-Data Structures/16-alias_b.hpp'
    SPEC = '02-Data Structures/17-spec.hpp'
    VARTPL = '02-Data Structures/18-vartpl.hpp'
    OVER_A, OVER_B, OVER_C = '02-Data Structures/19-over_a.hpp', '02-Data Structures/20-over_b.hpp', '02-Data Structures/21-over_c.hpp'

    def setUp(self):
        super().setUp()
        if not HAVE_CLANG:
            self.skipTest('SKIP libclang: python3 cannot import clang.cindex')
        self.root = write_tree(self.tmp / 'extras', {T: FILES[T] + 'using ulng = uint64_t;\n', D: FILES[D], self.W: WRAP,
                                                     '02-Data Structures/998-basic.hpp': '#pragma once\n#include "05-wrap.hpp"\n',
                                                     self.MODE: MODE_HPP, self.Y: Y_HPP, self.FOLD: FOLD_HPP, H.MONOIDS: MONOIDS_HPP,
                                                     self.NET: NET_HPP, self.NET_USE: NET_USE_HPP,
                                                     self.REACH: REACH_HPP, self.REACH_USE: REACH_USE_HPP, self.LOOKUP: LOOKUP_HPP,
                                                     self.LOOKUP2: LOOKUP2_HPP, self.ALIAS_A: ALIAS_A_HPP, self.ALIAS_B: ALIAS_B_HPP,
                                                     self.SPEC: SPEC_HPP, self.VARTPL: VARTPL_HPP, self.OVER_A: OVER_A_HPP,
                                                     self.OVER_B: OVER_B_HPP, self.OVER_C: OVER_C_HPP})
        self.ix = built(self.root)

    def run_with(self, out, main, want, flags=()):
        for cxx in self.compilers():
            self.eq(build_run(self.root.parent, prelude(self.root) + out + main, cxx, flags), want, cxx=cxx, out=out)

    def test_downstream_overload(self):
        out = G.grab(['useOver'], self.root, self.ix)
        self.true('Big' not in out, out=out, what='an overload in a header that includes the called one\'s comes only with other code of its header')
        self.run_with(out, 'int main() { printf("%d\\n", useOver()); }\n', '3\n')
        out = G.grab(['useOver', 'bigUse'], self.root, self.ix)
        self.true('inline int over(Big b)' in out, out=out, what='with other code of its header kept, the downstream overload comes')
        self.run_with(out, 'int main() { printf("%d %d\\n", useOver(), bigUse()); }\n', '3 5\n')
        out = G.grab(['bigUse'], self.root, self.ix)
        self.true('inline int over(int x)' in out, out=out, what='an overload in an included header still comes with its overload set')
        self.run_with(out, 'int main() { printf("%d\\n", bigUse()); }\n', '5\n')
        out = G.grab(['gen', 'Ct'], self.root, self.ix)
        self.true('inline int over(Ct c)' in out, out=out,
                  what='a kept type from beyond the called one\'s closure brings the overload argument-dependent lookup needs')
        self.run_with(out, 'int main() { printf("%d\\n", gen(Ct{7})); }\n', '7\n')

    def test_variable_template_references(self):
        cases = (('Steps::at', 'at(int i)', 'other()', 'Steps<3>::at(2)', '5'), ('Steps::scaled', 'scaled', 'at(int i)', 'Steps<3>::scaled<int>', '15'),
                 ('vt_detail::SM', 'concept Small', 'Wide', 'vt_detail::SM<int>', '4'), ('SC', 'constexpr int VT_SCALE = 7;', 'Wide', 'SC<2>', '14'))
        for name, kept, dropped, expr, want in cases:
            out = G.grab([name], self.root, self.ix)
            wide = name.startswith('Steps')
            self.true(all(x in out for x in (kept, *(('struct Wide { int v[VN]; };', 'constexpr int VN = 4;') if wide else ())))
                      and not any(x in out for x in ('inline int a(int)', 'inline int helper()', 'unusedOps', dropped)), name=name, out=out,
                      what='an uninstantiated variable template (also a static member, kept like static data) keeps the types, '
                           'constants and concepts it spells (an unnamed constrained parameter, `K * VT_SCALE` after a parenthesis, '
                           'past a comment ending in a period), never its locals, comment words or the whole namespace')
            self.run_with(out, f'int main() {{ printf("%d\\n", {expr}); }}\n', want + '\n')
        main = 'int main() { int n = 3; printf("%d %d\\n", vt_detail::TF<vt_detail::Box>, int(n * VT_SCALE)); }\n'
        out = G.grab_text(main, self.root, self.ix)[0]
        self.true('template<int M> constexpr int f() const' in out and 'int g() const' not in out and 'VT_SCALE = 7' in out, out=out,
                  what='file mode: `.template f` in a variable template keeps the member of a pruned struct; `n * VT_SCALE` in '
                       'a call roots VT_SCALE')
        self.run_with(out, main, '4 21\n')

    def test_unparsed_branch_namespace(self):
        out = G.grab(['doubled'], self.root, self.ix)
        self.true('operator+(std::pair<int, int> x' in out, out=out,
                  what='a namespace an unparsed branch names stays whole: its `using namespace` reaches an operator no name finds')
        self.run_with(out, 'int main() { printf("%d\\n", doubled({1, 2}).second); }\n', '4\n', ('-DWANT_OPS',))
        self.run_with(out, 'int main() { printf("%d\\n", doubled({1, 2}).second); }\n', '2\n')

    def test_alias_member_and_whole(self):
        self.eq([self.ix.units[i]['qual'] for i in self.ix.resolve('Wrap::sqrt')], ['wrap_detail::Value::sqrt'])
        self.eq([self.ix.units[i]['qual'] for i in self.ix.resolve('wrap7::pow')], ['wrap_detail::Value::pow'], what='through two aliases')
        self.eq({self.ix.units[i]['name'] for i in H.targets(self.ix, self.W, ['wrap7'], 'ctor')}, {'Value<K>'}, what="libclang spells a class template's constructor Value<K>")
        out = G.grab(['Wrap::sqrt'], self.root, self.ix)
        self.true('int sqrt() const { return v + K; }' in out and 'pow()' not in out, out=out)
        self.run_with(out, 'int main() { printf("%d\\n", Wrap<7>(3).sqrt()); }\n', '10\n')
        out = G.grab(['wrap7'], self.root, self.ix)
        self.true('pow()' in out and 'sqrt()' in out, what='an alias root keeps the type it names whole', out=out)
        self.run_with(out, 'int main() { printf("%d %d\\n", wrap7(3).pow(), wrap7(3).sqrt()); }\n', '21 10\n')

    def test_unparsed_branch_refs(self):
        out = G.grab(['pick'], self.root, self.ix)
        self.true('inline constexpr int POISONW = 5;' in out and 'inline int pick() { return POISONW + 1; }' in out, out=out)
        self.run_with(out, 'int main() { printf("%d\\n", pick()); }\n', '6\n', ['-DWRAP_EXTRA'])
        self.run_with(out, 'int main() { printf("%d\\n", pick()); }\n', '1\n')

    def test_into_above_helper(self):
        f = self.tmp / 'helper.cpp'
        sol = ('#include <cstdio>\nint plain(int x) { return x; }\n\n// counts\nint comps(int n) {\n    Base b;\n'
               '    return b.get2() + plain(n);\n}\n\nvoid solve(int t) { printf("%d\\n", comps(t)); }\nint main() { solve(1); }\n')
        f.write_text(sol)
        self.eq(G.into(f, self.root, self.ix), ['Base'])
        lines = f.read_text().split('\n')
        self.eq(lines.index('// grab begin: Base'), 3, what='above the comment of the first declaration using it', text=f.read_text())
        self.eq(lines[lines.index('// grab end') + 1], '// counts')
        for cxx in self.compilers():
            self.eq(build_run(self.root.parent, prelude(self.root) + f.read_text(), cxx), '3\n', cxx=cxx)
        self.eq(G.into(f, self.root, self.ix), ['Base'])
        self.eq(f.read_text().split('\n'), lines, what='rerun is identical')

    def test_bundle_aggregate(self):
        src = self.root / '97-Online Testing/src/j/agg.cpp'
        write_tree(self.root, {src.relative_to(self.root).as_posix():
                               '#include "../../../02-Data Structures/998-basic.hpp"\nint main() { printf("%d\\n", Base().get2()); }\n'})
        out = G.bundle(src, self.root, self.ix)
        self.true('#include "' not in out and 'struct Base {' in out and 'twiceK' not in out, out=out)
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '2\n', cxx=cxx, out=out)

    def test_ops_instantiation_oracle(self):
        unit = lambda n: self.ix.resolve(n)[0]
        self.eq(H.probes(self.ix, self.ix.resolve('Wrap::sqrt')), ['template struct wrap_detail::Value<4>;'])
        self.eq(H.probes(self.ix, self.ix.resolve('twiceK') + self.ix.resolve('Base') + self.ix.resolve('pick')), ['&twiceK<>'])
        self.eq([H.candidates(self.ix, unit(n)) for n in ('Box', 'Folder', 'twiceK')],
                [['template struct Box<lng>;', 'template struct Box<Sum<lng>>;', 'template struct Box<ulng>;'],
                 ['template struct Folder<lng>;', 'template struct Folder<Sum<lng>>;', 'template struct Folder<ulng>;'], ['&twiceK<>']])
        cxx = self.compilers()[:1]
        work = self.tmp / 'oracle'
        work.mkdir()
        with patch.object(H, 'ROOT', self.root):
            wanted = {(self.ix.units[unit(n)]['header'], unit(n)): H.candidates(self.ix, unit(n)) for n in ('wrap_detail::Value', 'twiceK', 'useValue', 'Box', 'UOnly', 'Folder')}
            chosen = {self.ix.units[k]['qual']: p for (h, k), p in H.control(cxx, wanted, work, 2).items()}
            self.eq(chosen, {'wrap_detail::Value': 'template struct wrap_detail::Value<4>;', 'twiceK': '&twiceK<>', 'useValue': '&useValue<>',
                             'Box': 'template struct Box<lng>;', 'UOnly': 'template struct UOnly<ulng>;', 'Folder': 'template struct Folder<Sum<lng>>;'},
                    what='the first candidate that compiles after the whole header, over rounds')
            fold = ['template struct Folder<Sum<lng>>;']
            self.eq([self.ix.units[i]['qual'] for i in H.preset_roots(self.ix, fold)], ['Sum'])
            src = work / 'fold.cpp'
            src.write_text(H.PRELUDE.format(root=self.root) + G.render(self.ix, G.select(self.ix, self.ix.resolve('Folder') + H.preset_roots(self.ix, fold))) + H.probe_text(fold))
            seen, run = [], subprocess.run
            with patch.object(H.subprocess, 'run', lambda *a, **kw: seen.append((kw.get('env') or {}).get('CP_MEMORY_NEED')) or run(*a, **kw)):
                H.compile_check(cxx[0], str(src))
            self.eq(seen[-1], str(H.COMPILE_NEED_MB), what='the need of its scope declared to the memory gate')
            self.eq(H.compile_check(cxx[0], str(src)), None, what='the extraction carries the preset its probe names')
            index = '## Folds\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `08-folder.hpp` | Basic | Folder: fold | verified |\n| `05-wrap.hpp` | Esoteric | Base: ==, get2; Derived: get2; Kind: Odd | verified |\n'
            write_tree(self.root, {'02-Data Structures/00-index.md': index})
            out = io.StringIO()
            with patch.object(H, 'final', return_value=set()), patch.object(H, 'core_full', return_value=set()), contextlib.redirect_stdout(out):
                failures = H.check_ops(self.ix, argparse.Namespace(filter='', mode='full', seed=1, sample=8, jobs=2, verbose=True), work)
            self.true(failures == 0 and 'ops: 2 rows, 5 operations' in out.getvalue() and '(1 instantiating' in out.getvalue()
                      and 'unresolved' not in out.getvalue(), out=out.getvalue())
            dropped = G.grab(['useValue'], self.root, self.ix).replace('        int pow() const { return v * K; }\n', '')
            src = work / 'dropped.cpp'
            src.write_text(H.PRELUDE.format(root=self.root) + dropped)
            self.eq(H.compile_check(cxx[0], str(src)), None, what='syntax-only misses a dropped member')
            src.write_text(H.PRELUDE.format(root=self.root) + dropped + H.probe_text(['&useValue<>']))
            self.true(H.compile_check(cxx[0], str(src)) is not None, what='the probe instantiates it')
            src.write_text(H.PRELUDE.format(root=self.root) + G.grab(['useValue'], self.root, self.ix) + H.probe_text(['&useValue<>']))
            self.eq(H.compile_check(cxx[0], str(src)), None, what='the real extraction passes the probe')

    def test_targets_nested_enum_bases_operators(self):
        q = lambda r: None if r is None else sorted(self.ix.units[i]['qual'] for i in r)
        t = lambda types, op: q(H.targets(self.ix, self.W, types, op))
        self.eq([t(['Base::Inner'], 'twice'), t(['Base::Inner'], 'ctor'), t(['Base::Inner'], 'thrice')], [['Base::Inner'], ['Base::Inner'], None],
                what='a nested struct is kept whole and stands in for what it spells')
        self.eq([t(['Kind'], 'Odd'), t(['Kind'], 'Even')], [['Kind'], None], what='an enumerator')
        self.eq([t(['Derived'], 'get2'), t(['Base'], 'operator=='), t(['Base'], 'operator!=')], [['Base::get2'], ['Base::operator=='], None],
                what='a base member; an operator')

    def test_into_user_namespace(self):
        f = self.tmp / 'ns.cpp'
        sol = ('#include <cstdio>\nnamespace sol {\nint f() { Base b; return b.get2(); }\n} // namespace sol\n\n'
               'void solve(int t) { printf("%d\\n", sol::f() + t); }\nint main() { solve(1); }\n')
        f.write_text(sol)
        self.eq(G.into(f, self.root, self.ix), ['Base'])
        lines = f.read_text().split('\n')
        self.eq((lines.index('// grab begin: Base'), lines[lines.index('// grab end') + 1]), (1, 'namespace sol {'), what='above the namespace, never inside it')
        for cxx in self.compilers():
            self.eq(build_run(self.root.parent, prelude(self.root) + f.read_text(), cxx), '3\n', cxx=cxx)

    def test_bundle_directives_between_includes(self):
        src = self.root / '97-Online Testing/src/j/mode.cpp'
        inc = '../../../02-Data Structures/'
        text = (f'#include "../../../01-Core/01-template.hpp"\n#define B_FAST\n#include "{inc}06-mode.hpp"\n#include "{inc}07-ytype.hpp"\n'
                f'#include "{inc}05-wrap.hpp"\nint main() {{ printf("%d %d\\n", mode(), callG(YT{{}})); }}\n')
        write_tree(self.root, {src.relative_to(self.root).as_posix(): text})
        out = G.bundle(src, self.root, self.ix)
        lines = out.split('\n')
        self.true(lines.index('#define B_FAST') < lines.index('inline int mode() {') and 'inline int g(YT t) { return t.y; }' in lines, out=out)
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '1 5\n', cxx=cxx, out=out)
            self.eq(build_run(self.tmp, text, cxx, [f'-I{src.parent}']), '1 5\n', cxx=cxx, what='the source itself agrees')
        write_tree(self.root, {src.relative_to(self.root).as_posix(): f'#include "../../../01-Core/01-template.hpp"\n#ifdef LOCAL\n#include "{inc}06-mode.hpp"\n#endif\nint main() {{}}\n'})
        with self.assertRaises(G.GrabError) as e:
            G.bundle(src, self.root, self.ix)
        self.eq(str(e.exception), f'97-Online Testing/src/j/mode.cpp:3: {inc}06-mode.hpp is included under #if (use --bundler oj-bundle)')

    def test_dependent_lookup_across_kept_headers(self):
        out = G.grab(['callG', 'YT'], self.root, self.ix)
        self.true('inline int g(YT t) { return t.y; }' in out, what='g is found by ADL in a header callG does not include', out=out)
        self.run_with(out, 'int main() { printf("%d\\n", callG(YT{})); }\n', '5\n')

    def test_input_types(self):
        q = lambda n, only=False: [self.ix.units[t]['qual'] for i in self.ix.resolve(n) for t in G.inputs(self.ix, i, only)]
        self.eq([q('netSize'), q('netSize', True), q('netFirst', True), q('netLast', True), q('derivedSum', True), q('seqLen'), q('foldM'),
                 q('net_detail::peek'), q('Net')], [['Net'], [], ['Net'], ['Gr'], ['DerivedG'], [], [], [], []],
                what='default; inferred (NetLike lacks operator[]); own header before its includes; base members; sequence, monoid, detail and non-template none')
        main = ('int main() { Net g; g.link(3); g.link(4); printf("%d %d %d %d %d\\n", netSize(g), netFirst(g), netLast(g), Walker(g).s, '
                'derivedSum(DerivedG())); }\n')
        for names in (['netSize', 'netFirst', 'Walker'], ['netSize'], ['netFirst'], ['Walker']):
            out = G.grab(names, self.root, self.ix)
            lines = stripped(out)
            self.true(NET_LINES[2] in lines and 'int n = 0, adj[4] = {};' in lines and not any(l in lines for l in NET_LINES[:2])
                      and 'struct NetLike { int n = 0; };' not in lines and GR_LINE not in lines, names=names, out=out,
                      what='a whole template keeps its input type pruned like a dependency struct (fields, operators; link and '
                           'unusedNet named by nothing dropped), and only the type its members need')
        out = G.grab(['netLast'], self.root, self.ix)
        self.true(GR_LINE in out and NET_LINES[1] not in out, out=out, what='netLast brings Gr')
        out = G.grab(['netSize', 'netFirst', 'netLast', 'Walker', 'derivedSum', 'Net::link'], self.root, self.ix)
        self.true(NET_LINES[0] in out and NET_LINES[1] not in out, out=out, what='a member named on the command line joins the pruned input')
        self.run_with(out, main, '2 5 4 2 3\n')
        out = G.grab_text(main, self.root, self.ix)[0]
        self.true(NET_LINES[0] in out and NET_LINES[1] not in out, out=out, what='file mode keeps the members the file names (g.link)')
        self.run_with(out, main, '2 5 4 2 3\n')
        pruned = G.render(self.ix, G.select(self.ix, self.ix.resolve('netSize'), set()))
        self.true('int unusedNet() const { return 1; }' not in pruned and 'struct Net {' in pruned, out=pruned, what='a pruned root keeps its input pruned')
        self.eq(sorted(H.undefaulted(self.ix, [self.NET, self.NET_USE])),
                [(self.NET, 'netFirst', ['Net']), (self.NET_USE, 'derivedSum', ['DerivedG']), (self.NET_USE, 'netLast', ['Gr'])])

    def test_no_over_reach(self):
        out = G.grab(['netStat'], self.root, self.ix)
        self.true('Holder' not in out, out=out, what='an out-of-line member comes with its class only, never with a type it takes')
        for names, gone, main, want in (
                (['useCtx'], 'a * b + 1000', 'int main() { printf("%d\\n", useCtx(3)); }\n', '6\n'),
                (['useKey'], 'x + 1000', 'int main() { printf("%d\\n", useKey(3)); }\n', '4\n'),
                (['useBox', 'viaUsing'], None, 'int main() { printf("%d %d\\n", useBox(), viaUsing(4)); }\n', '9 8\n')):
            out = G.grab(names, self.root, self.ix)
            if gone:
                self.true(gone not in out, names=names, out=out,
                          what="C::mul through a template parameter and an unqualified call in one detail namespace never keep another namespace's function")
            else:
                self.true('inline int open(Box b)' in out and 'T twice(T x) { return 2 * x; }' in out, names=names, out=out,
                          what='argument-dependent lookup and a using-directive still reach a detail namespace')
            self.run_with(out, main, want)

    def test_lookup_rules(self):
        for name, want in (('useColor', 8), ('useG', 4), ('useAl', 10), ('useGf', 7), ('useUf', 6), ('useUf2', -1), ('useA', 14),
                           ('useB', 24), ('useOther', 4), ('useNest', 302), ('useTk', 5), ('useRg', 14), ('useSum', 7)):
            out = G.grab([name], self.root, self.ix)
            self.run_with(out, f'int main() {{ printf("%d\\n", {name}()); }}\n', f'{want}\n')
            if name == 'useA':
                self.true('unused' not in out, out=out, what='an out-of-line member comes only when its in-class declaration does')
            if name == 'useOther':
                self.true('take' not in out, out=out, what='an out-of-line member never comes with a type it takes')
        for name, want in (('runA', 2), ('runC', 6), ('runD', 6), ('runFar', 5), ('usePeek', 7), ('useEs', 21), ('useEs2', 2), ('useFriend', 42),
                           ('useFriend2', 40)):
            out = G.grab([name], self.root, self.ix)
            self.run_with(out, f'int main() {{ printf("%d\\n", {name}()); }}\n', f'{want}\n')
            if name == 'useFriend':
                self.true('friend int viaFriend' in out and 'friend int alsoFriend' in out and 'int open()' not in out, out=out,
                          what='a friend declaration without a body stays with its struct: it is what lets a function outside reach a protected member')
            if name == 'runFar':
                self.true('x + 900' not in out, out=out, what='argument-dependent lookup looks only in a type\'s innermost namespace')
        self.eq([self.ix.units[i]['header'] for i in self.ix.resolve('twice') if self.ix.units[i]['header'] == self.LOOKUP2], [self.LOOKUP2],
                what='an out-of-line namespace member is no command-line name of its own')
        out = G.grab_text('int main() { printf("%d\\n", twice(3)); }\n', self.root, self.ix)[0]
        self.true('Heavy' not in out and 'inline int twice(int x)' in out, out=out,
                  what='a global function and an out-of-line namespace member of one name are no overload set')
        main = 'int main() { printf("%d %d\\n", uf(2), uf(7, 4)); }\n'
        out = G.grab_text(main, self.root, self.ix)[0]
        self.true('using ud_detail::uf;' in out, out=out, what='a file names what a namespace-scope using-declaration exports')
        self.run_with(out, main, '6 3\n')
        text = 'struct Edge {\n    int u;\n    operator YT() const { return YT{u}; }\n};\nvoid solve() { Edge e{1}; printf("%d\\n", int(sizeof e) + YT(e).y); }\nint main() { solve(); }\n'
        self.eq(G.lines_of(self.ix, text)[1], ['YT'], what='a conversion operator or sizeof naming a library type declares nothing')
        self.eq(G.lines_of(self.ix, 'struct S { int twice() const { return 2; } };\nint main() { S s; printf("%d\\n", s.twice()); }\n')[1], [],
                what='a name spelled only in member access roots no free function')
        main = 'int main() { Sel s; Bx<int> b; printf("%d %d\\n", s.get<1>(), b.f()); }\n'
        for out in (G.grab(['Sel', 'Bx'], self.root, self.ix), G.grab_text(main, self.root, self.ix)[0]):
            self.run_with(out, main, '100 2\n')
        self.true('Bx<int>::f' not in G.grab(['f'], self.root, self.ix), what="a class member's explicit specialization pairs with no free function")
        text = 'void solve() { auto g = [&](int x) -> YT { return YT{x}; }; printf("%d\\n", g(3).y); }\nint main() { solve(); }\n'
        self.eq(G.lines_of(self.ix, text)[1], ['YT'], what='a trailing return type is no member access')
        self.eq(H.beyond(self.ix, self.NET, self.ix.resolve('netStat')), [])
        self.eq(H.beyond(self.ix, self.NET, self.ix.resolve('useCtx')), [self.REACH_USE], what='code outside the include closure is reported')

    def test_using_declaration_members(self):
        out = G.grab(['UsesBase::twiceAdd'], self.root, self.ix)
        self.true('T sub(T x) const { return v - x; }' in out and 'unusedOps' not in out, out=out,
                  what='a kept using-declaration keeps the base members it names')
        self.run_with(out, 'template struct UsesBase<lng>;\nint main() { printf("%lld\\n", (long long)UsesBase<lng>().twiceAdd(3)); }\n', '6\n')

    def test_into_called_members_and_own_types(self):
        f = self.tmp / 'stat.cpp'
        for prune in (False, True):
            f.write_text('void solve(int t) { auto s = netStat(t); printf("%d\\n", s.twice()); }\nint main() { solve(3); }\n')
            self.eq(G.into(f, self.root, self.ix, prune), ['netStat'], prune=prune)
            text = f.read_text()
            self.true('int twice() const { return 2 * a; }' in text and 'unusedStat' not in text, text=text, prune=prune,
                      what='a member called on a struct the file never names stays')
            self.run_with(text, '', '6\n')
        f.write_text('struct Net { int n = 4; };\nvoid solve(int t) { printf("%d\\n", netSize(Net{}) + t); }\nint main() { solve(1); }\n')
        self.eq(G.into(f, self.root, self.ix), ['netSize'])
        text = f.read_text()
        self.true(not any(l in text for l in NET_LINES), text=text, what="no type the file declares itself, input or reference")
        self.run_with(text, '', '5\n')

    def test_cli_index_error(self):
        err = io.StringIO()
        with patch.object(G, 'Index', side_effect=G.GrabError('x.hpp: libclang cannot parse it: e')), contextlib.redirect_stderr(err):
            self.eq(G.main(['helperA', '--no-copy']), 1)
        self.eq(err.getvalue(), 'grab: x.hpp: libclang cannot parse it: e\n')


class Restructure(Base):
    """Restructure R5 rules on a fixture of their own: namespace blocks, member lookup, access labels, debugView hooks
    and their line count, shared Lite types, and no blank line before a closing brace."""

    def setUp(self):
        super().setUp()
        if not HAVE_CLANG:
            self.skipTest('SKIP libclang: python3 cannot import clang.cindex')
        self.root = write_tree(self.tmp / 'r5', {T: FILES[T], D: FILES[D], **R5_FILES})
        self.ix = built(self.root)

    def run_with(self, out, main, want):
        for cxx in self.compilers():
            self.eq(build_run(self.root.parent, prelude(self.root) + out + main, cxx), want, cxx=cxx, out=out)

    def test_namespace_blocks(self):
        for name, n in (('useOne', 'one(int x) { return x + 1; }'), ('useTwo', 'two(int x) { return x + 2; }')):
            out = G.grab([name], self.root, self.ix)
            self.eq(out, f'namespace blk_detail {{\n    inline int {n}\n}} // namespace blk_detail\n\n'
                         f'inline int {name}(int x) {{ return blk_detail::{name[3:].lower()}(x); }}\n', name=name,
                    what='a kept unit keeps only its own namespace block, no empty shell, no blank line before its closing brace')
        self.run_with(G.grab(['useOne', 'useTwo'], self.root, self.ix), 'int main() { printf("%d %d\\n", useOne(1), useTwo(1)); }\n', '2 3\n')
        out = G.grab(['useGap'], self.root, self.ix)
        self.eq(out, 'struct Gap {\n    int a = 1;\n};\ninline int useGap() { return Gap{}.a; }\n',
                what='a skip across a blank line inserts no blank line before a closing brace')
        self.run_with(out, 'int main() { printf("%d\\n", useGap()); }\n', '1\n')
        out = G.grab(['useThree'], self.root, self.ix)
        self.eq(out, 'namespace qq_detail {\n    inline int three(int x) { return x + 3; }\n} // namespace qq_detail\n\n'
                     'inline int useThree(int x) { return qq_detail::three(x); }\n',
                what='a qualified call qq_detail::three keeps the block of three, never the empty shell of the nearest earlier block')
        self.run_with(out, 'int main() { printf("%d\\n", useThree(1)); }\n', '4\n')

    def test_member_lookup(self):
        out = G.grab(['callF'], self.root, self.ix)
        self.eq(out, 'struct Sx {\n    int v;\n};\ninline int f(int x) { return x + 1; }\n'
                     'template<typename T> int callF(T x) { Sx s{1}; return f(x) + s.v; }\n',
                what="an unqualified call at namespace scope keeps the free f, never the member Sx::f of a kept Sx")
        self.run_with(out, 'int main() { printf("%d\\n", callF(2)); }\n', '4\n')
        out = G.grab(['callG'], self.root, self.ix)
        self.eq(out, 'struct Sx {\n    int v;\n    friend int g(const Sx &s) { return s.v + 7; }\n};\n'
                     'template<typename T = Sx> int callG(T x) { return g(x); }\n',
                what='a hidden friend is found by ADL: kept; another hidden friend and the members dropped (the input type pruned)')
        self.run_with(out, 'int main() { printf("%d\\n", callG(Sx{5})); }\n', '12\n')
        out = G.grab(['Caller'], self.root, self.ix)
        self.true('int h() const { return v + 300; }' in out and 'inline int h(int x) { return x + 3; }' in out
                  and 'int f() const' not in out, out=out, what='an unqualified call inside a struct may name a member: Sx::h kept')
        self.run_with(out, 'int main() { printf("%d\\n", Caller{}.run(2)); }\n', '6\n')
        out = G.grab(['callK'], self.root, self.ix)
        self.eq(out, 'struct Sx {\n    int v;\n    static int k(int x) { return x + 400; }\n};\n'
                     'template<typename T = Sx> int callK(T x) { return T::k(x.v); }\n', what='a qualified T::k still names a member')
        self.run_with(out, 'int main() { printf("%d\\n", callK(Sx{4})); }\n', '404\n')
        out = G.grab(['callM'], self.root, self.ix)
        self.eq(out, 'struct Sx {\n    int v;\n    template<typename F> int m(F fn) const { return fn(v) + 500; }\n};\n'
                     'template<typename T> int callM(T x) { Sx s{2}; return s.m([&](int y) { return y + int(x); }); }\n',
                what='a member template called on an object (an overloaded name to libclang) still names a member')
        self.run_with(out, 'int main() { printf("%d\\n", callM(3)); }\n', '505\n')
        out = G.grab(['Box::twice'], self.root, self.ix)
        self.true('T add(U u) const' in out, out=out, what='an out-of-line member definition calling a member unqualified keeps it')
        self.run_with(out, 'int main() { Box<lng> b{1}; printf("%lld\\n", b.twice(2)); }\n', '6\n')
        eq = [i for i in self.ix.by_name.get('operator==', ()) if self.ix.units[self.ix.units[i]['parent']]['name'] == 'Eq']
        self.eq(len(eq), 1, what='a defaulted hidden friend is a named unit, so `ops` resolves `Eq: ==`')

    def test_access_labels(self):
        acc = R5_FILES[f'{R5_DS}/22-acc.hpp'].split('\n')
        self.eq(sorted(self.ix.units[i]['ext'][0] for i in self.ix.labels if self.ix.units[i]['header'] == f'{R5_DS}/22-acc.hpp'), [i for i, l in enumerate(acc, 1) if l.rstrip().endswith(':')],
                what='every access label line is a label unit')
        out = G.grab(['useAcc'], self.root, self.ix)
        self.eq(out, 'struct Acc {\npublic:\n    int a = 1;\n    int used() const { return a + 1; }\nprivate:\n    int b = 2;\n};\n'
                     'inline int useAcc() { Acc x; return x.used(); }\n',
                what='a pruned struct keeps a label only above a kept member, before the next label')
        self.run_with(out, 'int main() { printf("%d\\n", useAcc()); }\n', '2\n')
        out = G.grab(['Acc'], self.root, self.ix)
        self.eq(out, '\n'.join(acc[3:14]) + '\n', what='a whole struct keeps every label')

    def test_debug_view_hooks(self):
        out = G.grab(['useDv'], self.root, self.ix)
        hook = ['    // describes a', '    // for debug only', '    template<typename O>', '    friend void debugView(const Dv &d, O &out) {',
                '        out("a", d.a);', '    }']
        self.eq(out.split('\n'), ['struct Dv {', '    int a = 1;', *hook, '};', 'inline int useDv() { return Dv{}.a; }', ''],
                what='a pruned struct keeps its debugView hook with the comment lines above it')
        self.eq((G.counted(self.ix, *G.roots_for(self.ix, ['useDv'], self.root)), len(out.splitlines())), (4, 10),
                what='the hook and its comments count in no line count')
        self.eq(G.counted(self.ix, *G.roots_for(self.ix, ['useOne'], self.root)), 4, what='no hook: every printed line but the blank one counts')
        out2 = G.grab(['useHk'], self.root, self.ix)
        self.true('int values() const' in out2 and 'protected:' in out2, out=out2, what='a hook keeps the member it calls, under its label')
        self.eq(G.counted(self.ix, *G.roots_for(self.ix, ['useHk'], self.root)), 5, out=out2,
                what='a member and a label kept only for the hook count nothing either')
        self.run_with(out2, 'struct O { void operator()(const char *n, int v) { printf("%s=%d\\n", n, v); } };\n'
                            'int main() { O o; debugView(Hk{}, o); printf("%d\\n", useHk()); }\n', 'v=6\n2\n')
        out4 = G.grab(['Nu'], self.root, self.ix)
        self.true('Nd' not in out4, out=out4, what='a hook\'s recorder (out.node) infers no input type: Nu keeps no Nd, '
                                                 'the first struct declaring node')
        out5 = G.grab(['useNd'], self.root, self.ix)
        self.true('int node(' in out5 and 'int edge(' not in out5, out=out5,
                  what='a member a hook spells only on its recorder (out.edge) is kept for no struct; one it calls (d.node) is')
        self.run_with(out5, 'struct O { void node(int, const char *n, int v) { printf("%s=%d\\n", n, v); } void edge(int) {} };\n'
                            'int main() { O o; debugView(Nd{}, o); printf("%d\\n", useNd()); }\n', 'a=3\n3\n')
        out6 = G.grab(['useDr'], self.root, self.ix)
        self.true('T node(' in out6, out=out6, what='a name a hook spells on its recorder and on its struct (d.node, a dependent base) stays')
        self.run_with(out6, 'struct O { void node(int, const char *n, int v) { printf("%s=%d\\n", n, v); } };\n'
                            'int main() { O o; debugView(Dr<int>{}, o); printf("%d\\n", useDr()); }\n', 'a=5\n5\n')
        out3 = G.grab(['useSp'], self.root, self.ix)
        printing = ['    friend std::ostream &operator<<(std::ostream &os, const Sp &p) { return os << p.text(); }', 'protected:', '    int text() const { return a * 5; }']
        self.true(all(l in out3.split('\n') for l in printing) and 'Sp operator<<(int s)' in out3, out=out3, what='grab keeps the stream << and its helper')
        self.eq(G.counted(self.ix, *G.roots_for(self.ix, ['useSp'], self.root)), len([l for l in out3.splitlines() if l.strip()]) - len(printing), out=out3,
                what='a stream <<, a protected helper only it names and its label count nothing; the shift << counts')
        self.run_with(out3, 'int main() { std::cout << Sp{} << "\\n"; printf("%d\\n", useSp()); }\n', '20\n8\n')
        out7 = G.grab(['useNe'], self.root, self.ix)
        nest = NEST_HPP.split('\n')[4:]
        self.eq([l for l in out7.split('\n') if l], ['#include <iostream>'] + [l for l in nest[:nest.index('inline int slotShown(int s) { return s + 1; }')] if l and 'unusedNe' not in l],
                what='a nested struct stays whole, its hooks and what they call included')
        self.eq((G.counted(self.ix, *G.roots_for(self.ix, ['useNe'], self.root)), G.counted(self.ix, *G.roots_for(self.ix, ['Ne'], self.root))), (13, 13), out=out7,
                what='the hooks and the stream << of nested structs, at any depth, and a function only they call count nothing; a friend shift << counts')
        self.run_with(out7, 'struct O { void operator()(const char *n, int v) { printf("%s=%d\\n", n, v); } };\n'
                            'int main() { O o; debugView(Ne{}.item, o); std::cout << Ne{}.item << std::endl; printf("%d\\n", useNe()); }\n', 'v=6\nt=1\n2\n4\n')
        self.eq([G.counted(self.ix, *G.roots_for(self.ix, [n], self.root)) for n in ('Nf', 'No', 'Np', 'Nq')], [6, 5, 8, 10],
                what='what only the hook of a struct declared with its field calls counts nothing; a line a hook shares with other code counts; '
                     'a protected helper only the hook calls and its label count nothing, one another member calls counts with its label')
        out9 = G.grab(['No'], self.root, self.ix)
        self.true('struct Nf' not in out9 and 'struct Ne' not in out9, out=out9, what='nested hooks of two structs are no overload set')
        out8 = G.grab(['Nw'], self.root, self.ix)
        self.true('struct Nv' in out8 and 'struct Ne' not in out8, out=out8, what='a call of debugView keeps no struct for its nested hook')
        self.run_with(out, 'struct O { void operator()(const char *n, int v) { printf("%s=%d\\n", n, v); } };\n'
                           'int main() { O o; debugView(Dv{}, o); printf("%d\\n", useDv()); }\n', 'a=1\n1\n')
        bin_dir = self.tmp / 'bin'
        bin_dir.mkdir()
        res, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(res), contextlib.redirect_stderr(err), patch.object(G, 'Index', lambda *a, **k: self.ix), \
                patch.object(G, 'ROOT', self.root), patch.dict(os.environ, {'PATH': str(bin_dir)}):
            code = G.main(['useDv'])
        self.eq((code, res.getvalue(), err.getvalue()), (0, out, 'grab: 4 lines, not copied (no wl-copy, xclip, xsel or pbcopy)\n'),
                what='the CLI reports the counted lines')

    def test_group_labels(self):
        text = LITE_HEAD + LABELS
        src = text.split('\n')
        self.eq(G.grab(['Lb'], self.root, self.ix), 'struct Lb {\n    int a = 1;\n\n    // T: O(1); M: O(1)\n    int get() const { return a; }\n\n'
                                                   '    void set(int x) { a = x; }\n};\n', what='a whole struct prints no label and one blank line in its place')
        out = G.grab(['useLb', 'lbTwo'], self.root, self.ix)
        want = ('struct Lb {\n    int a = 1;\n\n    // T: O(1); M: O(1)\n    int get() const { return a; }\n};\n\n'
                '// T: O(1); M: O(1)\ninline int useLb() { return Lb{}.get(); }\n\n// T: O(1); M: O(1)\ninline int lbTwo() { return 2; }\n')
        self.eq(out, want, what='labels at file scope and in a pruned struct go; a comment that is no label stays')
        self.eq(G.counted(self.ix, *G.roots_for(self.ix, ['useLb', 'lbTwo'], self.root)), 9,
                what='nine lines that are not blank')
        runs, at = G.grab(['useLb', 'lbTwo'], self.root, self.ix, True).split('\n'), None
        for l in runs:
            if m := re.match(r'#line (\d+) ', l):
                at = int(m[1])
            elif l.strip():
                self.eq(src[at - 1], l, what='#line directives stay right around a dropped label')
                at += 1
            elif at is not None:
                at += 1
        self.run_with(out, 'int main() { printf("%d %d\\n", useLb(), lbTwo()); }\n', '1 2\n')

    def test_lite_copies(self):
        first = R5_FILES[f'{R5_GEO}/01-seg_lite.hpp'].split('\n')
        want = '\n'.join(first[3:7]) + '\n};\n\n' + first[10] + '\n\n' + R5_FILES[f'{R5_GEO}/02-hull_lite.hpp'].split('\n')[10] + '\n'
        main = 'int main() { PointLite a{0, 0}, b{2, 0}, c{1, 3}; printf("%lld %lld\\n", segLite(a, b, c), hullLite(a, b)); }\n'
        for names in (['segLite', 'hullLite'], ['hullLite', 'segLite']):
            out = G.grab(names, self.root, self.ix)
            self.eq(out, want, names=names, what='one PointLite, the first in typing order, with the members either copy keeps')
        self.run_with(want, main, '6 2\n')
        for names, struct in ((['cLite', 'dLite'], 'struct MarkLite {'), (['eFn', 'fFn'], 'struct SameT {')):
            out = G.grab(names, self.root, self.ix)
            self.eq(out.count(struct), 2, names=names, out=out, what='copies that differ, and copies outside Lite forms, both print')
        f = self.tmp / 'lite.cpp'
        f.write_text('#include <cstdio>\nvoid solve(int t) { PointLite a{0, 0}, b{2, 0}, c{1, 3}; printf("%lld %lld\\n", segLite(a, b, c) + t, hullLite(a, b)); }\n'
                     'int main() { solve(0); }\n')
        self.true({'segLite', 'hullLite'} <= set(G.into(f, self.root, self.ix)))
        text = f.read_text()
        self.eq(text.count('struct PointLite {'), 1, text=text, what='--into prints one copy')
        self.run_with(text, '', '6 2\n')
        src = self.root / '97-Online Testing/src/j/lite.cpp'
        write_tree(self.root, {src.relative_to(self.root).as_posix(): '#include "../../../01-Core/01-template.hpp"\n'
                               '#include "../../../03-Geometry/01-seg_lite.hpp"\n#include "../../../03-Geometry/02-hull_lite.hpp"\n' + main})
        out = G.bundle(src, self.root, self.ix)
        self.eq(out.count('struct PointLite {'), 1, out=out, what='a bundle prints one copy')
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '6 2\n', cxx=cxx, out=out)

    def test_lite_copies_namespaced(self):
        out = G.grab(['naLite', 'nbLite'], self.root, self.ix)
        self.eq((out.count('namespace geo_lite {'), out.count('struct PtNLite')), (1, 1), out=out,
                what='a type two Lite forms share inside a namespace block: one block, no empty shell of the second')
        self.eq(G.counted(self.ix, [self.ix.resolve('naLite')[0], self.ix.resolve('nbLite')[0]]), 5, out=out, what='seven printed lines, two of them blank')
        self.run_with(out, 'int main() { geo_lite::PtNLite p{1, 2}; printf("%lld %lld\\n", naLite(p), nbLite(p)); }\n', '1 2\n')

    def test_lite_copies_operators(self):
        out = G.grab(['opaLite', 'opbLite'], self.root, self.ix)
        self.eq((out.count('struct PtLite {'), out.count('operator+')), (1, 1), out=out, what='a shared free operator prints once too')
        self.run_with(out, 'int main() { PtLite p{1, 2}, q{3, 4}; printf("%lld %lld\\n", opaLite(p, q), opbLite(p, q)); }\n', '4 6\n')

    def test_lite_copies_members(self):
        out = G.grab(['segLite', 'dotLite'], self.root, self.ix)
        self.eq(out.count('struct PointLite {'), 1, out=out)
        self.run_with(out, 'int main() { PointLite a{0, 0}, b{2, 0}, c{1, 3}; printf("%lld %lld\\n", segLite(a, b, c), dotLite(b, c)); }\n',
                      '6 2\n')  # the one copy printed keeps the members the dropped copy kept (dot)


class LiteHarness(Base):
    """05-extraction.py's Lite form checks (lite, lite_roots, the cap in check_ops) and its lite report (measure,
    py_measure, report_lite) on a fixture inventory with hand-counted lines."""

    def setUp(self):
        super().setUp()
        if not HAVE_CLANG:
            self.skipTest('SKIP libclang: python3 cannot import clang.cindex')
        self.root = write_tree(self.tmp / 'harn', {T: FILES[T], D: FILES[D], **HARN_FILES})
        self.ix = built(self.root)

    def test_harness_lite_cap(self):
        self.eq([H.lite(f'{R5_DS}/20-cap.hpp'), H.lite('08-Python/01-py.py')], [f'{R5_DS}/20-cap_lite.hpp', '08-Python/01-py_lite.py'])
        form = f'{R5_DS}/22-hook_lite.hpp'
        roots = H.lite_roots(self.ix, form)
        self.eq(sorted(self.ix.units[i]['qual'] for i in roots), sorted(['HookPtLite'] + [f'hookLite{j}' for j in range(85)]),
                what='the public namespace-scope units of the form')
        self.eq((len(G.render(self.ix, G.select(self.ix, roots)).splitlines()), G.counted(self.ix, roots)), (93, 88),
                what='3 struct lines + 85 functions count; the hook and its comment (5 lines) do not')
        for stem, k, whole in (('20-cap', 88, 98), ('21-big', 90, 90)):
            roots = H.lite_roots(self.ix, f'{R5_DS}/{stem}_lite.hpp')
            self.eq((max(G.counted(self.ix, [i]) for i in roots), G.counted(self.ix, roots)), (k, whole), stem=stem,
                    what='the longest form with what it uses, and the file whole')
        work = self.tmp / 'work'
        work.mkdir()
        out = io.StringIO()
        with patch.object(H, 'ROOT', self.root), patch.object(H, 'final', return_value=set()), patch.object(H, 'core_full', return_value=set()), \
                contextlib.redirect_stdout(out):
            failures = H.check_ops(self.ix, argparse.Namespace(filter='', mode='full', seed=1, sample=8, jobs=2, verbose=True), work)
        text = re.sub(r'\x1b\[[0-9;]*m', '', out.getvalue())
        fails = [l for l in text.splitlines() if l.startswith('FAIL')]
        self.eq((failures, fails), (3, [f'FAIL {R5_DS}/21-big_lite.hpp: bigLite88 prints 90 lines, above the Lite cap of 88 (03-cpp.md, Lite Forms)',
                                        'FAIL 01-Core/02-debug_lite.hpp: 201 lines, above the Debug Lite cap of 200 (03-cpp.md, Lite Forms)',
                                        'FAIL 08-Python/03-over_lite.py: overLite prints 89 lines, above the Lite cap of 88 (03-cpp.md, Lite Forms)']),
                out=text, what='each form with what it uses: 88 lines pass, 89 fail, two forms of 88 and 10 lines in one file pass, a one-line '
                                       'overload counts with its name (90 lines), a debugView hook or __repr__ counts nothing')
        self.eq(H.undefaulted(self.ix, [f'{R5_DS}/25-view.hpp']), [],
                what='a hook whose recorder grab would infer as the header\'s own type (out.node, field node) is printing, not reported')
        self.true('ops: 4 rows, 7 operations in 7 distinct extractions' in text, out=text,
                  what='each Lite form compiles like an operation: capFn, longFn, bigFn, HookPt ctor and three forms')

    def test_harness_lite_measure(self):
        # blank lines count nothing. scale: lines 1-2 (imports), 4 (LIMIT), 7-8 (_twice), 11-14 (two comments, def) = 9;
        # Pt::norm: scale's 9 and the class whole with its decorator and comment (21-34, 14 lines, 3 of them blank) less
        # __repr__ (2 lines): 18; unused, which only __repr__ calls, is not kept
        self.eq([H.py_measure(self.root, '01-py.py', n) for n in ('scale', 'Pt::norm', 'Pt', 'unused', 'missing')], [9, 18, 18, 4, 0])
        # unused: the two imports (1-2), lines 17-18; missing: nothing
        (self.root / '08-Python/02-stores.py').write_text('import sys\n\nTABLE = [0] * 10\nTABLE[0] = 1\n\ndef f(x):\n    return TABLE[x]\n\n'
                                                       'if sys.maxsize > 2:\n    def g(x):\n        return f(x)\n')
        # f: import, both TABLE statements (the first binds it, the second stores into it), f = 5;
        # g: f's 5, the whole top-level if that binds it (9-11) = 8
        self.eq([H.py_measure(self.root, '02-stores.py', n) for n in ('f', 'g')], [5, 8])
        (self.root / '08-Python/04-labels.py').write_text('class Row:\n    x = 1\n\n    # --- QUERIES ---\n\n    def get(self):\n        # --- no label\n'
                                                         '        return self.x\n')
        self.eq(H.py_measure(self.root, '04-labels.py', 'Row'), 5, what='a group label counts nothing, another comment does')
        # a Basic 01-Core row past the cap is left out: a Core type's short form is its mini (03-cpp.md, Lite Forms)
        (self.root / '01-Core/08-longmini.hpp').write_text('#pragma once\n#include "01-template.hpp"\ninline int longMini() {\n    int x = 0;\n'
                                                           + '    x += 1;\n' * 95 + '    return x;}\n')
        with open(self.root / '01-Core/00-index.md', 'a') as f:
            f.write('| `08-longmini.hpp` | yes | longMini | verified |\n')
        self.ix = built(self.root)
        self.eq(G.counted(self.ix, self.ix.resolve('longMini')) > 88, True, what='longMini would print past the cap')
        found = H.measure(self.ix, self.root)
        self.eq(sorted(found), sorted([(f'{R5_DS}/20-cap.hpp', 'capFn', 3, f'{R5_DS}/20-cap_lite.hpp'),  # comment, capHelp, capFn
                                       (f'{R5_DS}/21-big.hpp', 'bigFn', 1, f'{R5_DS}/21-big_lite.hpp'),  # an Advanced row (user decision 2026-12-20)
                                       (f'{R5_DS}/24-long.hpp', 'longFn', 91, None),
                                       (f'{R5_DS}/22-hook.hpp', 'HookPt', 4, f'{R5_DS}/22-hook_lite.hpp'),  # selected; hook not counted
                                       ('08-Python/01-py.py', 'scale', 9, '08-Python/01-py_lite.py'),
                                       ('08-Python/01-py.py', 'Pt::norm', 18, '08-Python/01-py_lite.py')]),
                what='Basic, Advanced or selected implemented rows, template excluded, ghostName (declares nothing) left out')
        self.eq(len(G.grab(['HookPt'], self.root, self.ix).splitlines()), 9, what='HookPt prints its 5-line hook')
        out = io.StringIO()
        with patch.object(H, 'ROOT', self.root), contextlib.redirect_stdout(out):
            self.eq(H.report_lite(self.ix), 0)
        self.eq(out.getvalue(), f'OVER    91 {R5_DS}/24-long.hpp: longFn (no Lite form)\nlite: 5 rows, 6 names measured; 1 names in 1 rows print '
                                'more than 88 lines, 1 of those names without a Lite form or a note\n')
        self.eq([H.formed(self.ix, self.root, f'{R5_DS}/{h}', n) for h, n in (('22-hook.hpp', 'HookPt'), ('22-hook.hpp', 'HookPt::x'), ('24-long.hpp', 'longFn'))],
                [True, True, False], what='HookPtLite in its Lite file forms HookPt and its members; longFn has no form')
        self.eq([H.formed(self.ix, self.root, '08-Python/01-py.py', n) for n in ('scale', 'Pt::norm')], [True, False],
                what='a module: scaleLite at the top level of its Lite file; no PtLite')
        for check, filter_, code, first in ((True, '', 1, 'FAIL'), (True, '20-cap', 0, None), (False, '', 0, 'OVER')):
            out = io.StringIO()
            with patch.object(H, 'ROOT', self.root), contextlib.redirect_stdout(out):
                self.eq(H.report_lite(self.ix, filter_, check), code, check=check, filter=filter_)
            self.eq(out.getvalue().split()[0], first or 'lite:', check=check, filter=filter_)
        notes = self.root / R5_DS / 'Docs/00-notes.md'
        notes.parent.mkdir(exist_ok=True)
        for line, code in (('- `24-long.hpp` `longFn`: no Lite form fits, its loop is the algorithm.\n', 0),
                           ('- `24-long.hpp` `longFnX`: no Lite form fits.\n', 1), ('- `24-long.hpp` `longFn`: fits nothing.\n', 1)):
            notes.write_text(line)
            with patch.object(H, 'ROOT', self.root), contextlib.redirect_stdout(io.StringIO()):
                self.eq(H.report_lite(self.ix, '', True), code, note=line, what='a note names the header file and the operation and says no Lite form')


class Fallback(FixtureBase):
    def setUp(self):
        super().setUp()
        p = patch.object(G, 'cindex', return_value=None)
        p.start()
        self.addCleanup(p.stop)
        self.ixn = G.Index(self.fx, None)

    def whole(self, *headers):
        out = []
        for h in headers:
            out += [o_expected_line(l) for l in FILES[h].split('\n')]
        return '\n'.join(out).rstrip('\n') + '\n'

    def test_fallback_whole(self):
        self.eq((self.ixn.ci, self.ixn.records), (None, {}))
        self.eq(G.grab(['helperA'], self.fx, self.ixn), self.whole(A))
        self.eq(G.grab(['Point::norm'], self.fx, self.ixn), self.whole(A), what='last component of a qualified name')
        out = G.grab(['betaUse'], self.fx, self.ixn)
        self.eq(out, self.whole(A, B))
        for cxx in self.compilers():
            self.eq(build_run(self.fx.parent, prelude(self.fx) + out + 'int main() { printf("%d\\n", betaUse(3)); }\n', cxx), '8\n', cxx=cxx)
        self.eq(G.grab(['lonely'], self.fx, self.ixn, True), f'#line 1 "{U}"\n' + self.whole(U))
        with self.assertRaises(G.GrabError) as e:
            G.grab(['nosuch'], self.fx, self.ixn)
        self.eq(str(e.exception), 'no header defines nosuch')
        self.eq(G.grab_text('void solve() { lonely(1); }', self.fx, self.ixn), (self.whole(U), [U]))

    def test_fallback_namespace_scope_names(self):
        text = 'void solve(int t) { Point p(1, 2); int size = p.size(); printf("%d", size + t); }'
        self.eq(G.grab_text(text, self.fx, self.ixn), (self.whole(A), [A]), what='members, keywords and own names match no header')

    def test_fallback_bundle(self):
        src = self.fx / '97-Online Testing/src/j/fb.cpp'
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(Bundle.SRC)
        self.addCleanup(src.unlink)
        out = G.bundle(src, self.fx, self.ixn)
        self.eq(o_sections(out), [T, D, A, B, '97-Online Testing/src/j/fb.cpp'])
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, out, cxx), '8 11\n', cxx=cxx, out=out)

    def test_fallback_cli(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), patch.object(G, 'Index', lambda *a, **k: self.ixn), \
                patch.object(G, 'ROOT', self.fx):
            codes = [G.main(['--no-copy', 'helperA']), G.main(['--find', 'odd'])]
        lines = err.getvalue().splitlines()
        self.eq((codes, [l.split(':')[0] for l in lines], out.getvalue()), ([0, 0], ['SKIP libclang'], self.whole(A) + 'no match\n'),
                what='--find needs no libclang')


class Cache(Base):
    def setUp(self):
        super().setUp()
        if not HAVE_CLANG:
            self.skipTest('SKIP libclang: python3 cannot import clang.cindex')
        self.fx = write_tree(self.tmp / 'lib', FILES)
        self.cache = self.tmp / 'cache'
        G.analysis_id()  # read once: a later read, after an edit of grab, would file this code's records under the new code's key
        self.addCleanup(G._ANALYSIS.__setitem__, slice(None), G._ANALYSIS[:])

    def index(self, **kw):
        G.analysis_id()  # reads index_header's source, so before the spy replaces it
        with patch.object(G, "index_header", wraps=G.index_header) as spy:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                ix = G.Index(self.fx, self.cache, jobs=1, **kw)
        return ix, sorted(c.args[1] for c in spy.call_args_list), err.getvalue()

    def records(self):
        return {h: G.index_header(self.fx, h) for h in (A, B, U)}

    def test_cache_build_and_reuse(self):
        ix, built_, err = self.index()
        self.eq((built_, err), (sorted([A, B, U]), 'grab: indexing 3 header(s) with libclang\n'))
        want = plain(self.records())
        self.eq(plain(ix.records), want, what='fresh records equal build()')
        self.eq(sorted(json.loads(f.read_text())['record']['header'] for f in self.cache.glob('*.json')), sorted([A, B, U]))
        ix, built_, err = self.index()
        self.eq((built_, err, plain(ix.records), ix.stale), ([], '', want, []))
        self.eq([ix.units[i]['qual'] for i in ix.resolve('Point::isOdd')], ['Point::isOdd'], what='the reused index resolves')

    def test_cache_edit_rebuilds_closure(self):
        self.index()
        (self.fx / A).write_text(ALPHA + 'inline int addedLater(int x) { return x; }\n')
        ix, built_, _ = self.index()
        self.eq(built_, sorted([A, B]), what='alpha and beta, whose closure holds alpha')
        self.true(ix.resolve('addedLater'), what='edited header reindexed')
        (self.fx / D).write_text(DEBUG + '// edited\n')
        self.eq(self.index()[1], [B], what='the excluded debug header is in beta\'s closure only')

    def test_cache_versions_side_by_side(self):
        # worktrees whose headers or grab differ once overwrote each other's records, each run indexing them again
        G._ANALYSIS.clear()
        self.index()
        with patch.object(G, 'KEYWORDS', G.KEYWORDS | {'zz'}):
            G._ANALYSIS.clear()
            self.eq(self.index()[1], sorted([A, B, U]), what='another analysis indexes for itself')
            self.eq(self.index()[1], [], what='and finds its records again')
        G._ANALYSIS.clear()
        self.eq(self.index()[1], [], what='the first analysis keeps its records')
        (self.fx / U).write_text(FILES[U] + '\n')
        self.eq(self.index()[1], [U], what='an edited header')
        (self.fx / U).write_text(FILES[U])
        self.eq(self.index()[1], [], what='the header before the edit keeps its record')
        self.eq(len(list(self.cache.iterdir())), 7)

    def test_cache_prunes_unused_records(self):
        self.index()
        now, day = time.time(), 86400
        old = {n: self.cache / n for n in ('gone.json', 'killed.12.tmp', 'recent.json', 'notes.txt')}
        for n, f in old.items():
            f.write_text('{}')
            os.utime(f, (now, now - (G.KEEP_DAYS + (-1 if n == 'recent.json' else 1)) * day))
        mine = [f for f in self.cache.iterdir() if f not in old.values()]
        used = lambda: len(mine) == 3 and all(f.stat().st_mtime > now - day for f in mine)
        for kw in ({}, {'build': False}):
            for f in mine:
                os.utime(f, (now, now - 2 * day))
            self.eq(self.index(**kw)[1], [])
            self.true(used(), kw=kw, what='a used record counts as new')
        (self.fx / U).write_text(FILES[U] + '\n')
        self.eq((self.index(build=False)[0].stale, all(f.exists() for f in old.values())), ([U], True), what='without a write nothing is deleted')
        real = Path.unlink

        def unlink(f, *a, **kw):  # another session pruned the file first
            real(f, *a, **kw)
            raise FileNotFoundError(f)
        with patch.object(G.Path, 'unlink', unlink):
            self.eq(self.index()[1], [U])
        self.eq({n for n, f in old.items() if f.exists()}, {'recent.json', 'notes.txt'}, what='unused records and leftovers are gone')
        self.true(used(), what='used records stay')

    def test_cache_header_edited_while_indexed(self):
        # a record read from other text than its key names misled this run and every worktree with that text
        real, whole = G.index_header, {h: FILES[h] for h in (A, U)}
        more = lambda h: (self.fx / h).write_text(whole[h] + 'inline int addedLater(int x) { return x; }\n')

        def run(at, before, after):
            def index_header(root, h):
                if h == at:
                    before()
                rec = real(root, h)
                if h == at:
                    after()
                return rec
            with patch.object(G, 'index_header', index_header), self.assertRaises(G.GrabError) as e:
                G.Index(self.fx, self.cache, jobs=1, quiet=True)
            for h, text in whole.items():
                (self.fx / h).write_text(text)
            return str(e.exception), self.index()
        times = lambda h: (os.stat(self.fx / h).st_atime_ns, os.stat(self.fx / h).st_mtime_ns)

        def undo(h):  # as a restored copy does, with the old modification time
            (self.fx / h).write_text(whole[h])
            os.utime(self.fx / h, ns=kept[h])
        no = lambda: None
        for name, at, before, after, stale in (
                ('edited', U, lambda: more(U), no, [U]), ('edited after its parse', U, no, lambda: more(U), [U]),
                ('edited and undone', U, lambda: more(U), lambda: undo(U), [U]), ('deleted', U, no, (self.fx / U).unlink, [U]),
                ('an include edited and undone', B, lambda: more(A), lambda: undo(A), [A, B]),
                ('the cache folder deleted too', U, lambda: more(U), lambda: shutil.rmtree(self.cache), None)):
            shutil.rmtree(self.cache, ignore_errors=True)
            kept = {h: times(h) for h in whole}
            err, (ix, built_, _) = run(at, before, after)
            self.true(err.endswith(f'{stale[0] if stale else U}: edited while indexed, run again'), name=name, err=err)
            self.true({(stale or [U])[-1]} <= set(built_) and (stale != [U] or built_ == [U]), name=name, built=built_, what='no record left')
            self.eq(ix.resolve('addedLater'), [], name=name)

    def test_cache_edited_outside_the_header_indexed(self):
        # the texts, graph and records of one run agree: a header changed at any time between its start and end stops it
        real, library, kept = G.index_header, G.library, (self.fx / A).read_text()

        def attempt(**patches):
            with patch.multiple(G, **patches), self.assertRaises(G.GrabError) as e:
                G.Index(self.fx, self.cache, jobs=1, quiet=True)
            (self.fx / A).write_text(kept)
            return str(e.exception)

        def edit():
            (self.fx / A).write_text('// a line above\n' + kept)

        def index_header(root, h):
            if h == U:
                edit()
            return real(root, h)

        def graph(root):
            found = library(root)
            edit()
            return found

        def gone(root):
            found = library(root)
            (self.fx / A).unlink()
            return found

        def broken(root, h):  # its parse fails on a half-saved text
            edit()
            raise IndexError
        self.index()
        for k, (name, patches) in enumerate((
                ('a cached header', {'index_header': index_header}), ('after the graph was read', {'library': graph}),
                ('deleted', {'library': gone}), ('while it was parsed', {'index_header': broken}))):
            (self.fx / U).write_text(FILES[U] + '\n' * (k + 1))  # its record is missing
            self.eq(attempt(**patches), f'{A}: edited while indexed, run again', name=name)
        self.eq(self.index()[1], [U], what='every record whose closure did not change stays')

    def test_cache_system_header_changed_while_parsed(self):
        real, outside = G.analyze, self.tmp / 'outside.h'
        outside.write_text('inline int outside() { return 1; }\n')
        (self.fx / U).write_text(f'#include <{outside}>\n' + FILES[U])

        def analyze(*args):
            found = real(*args)
            outside.write_text('inline int outside() { return 2; }\n')
            return found
        with patch.object(G, 'analyze', analyze):
            self.index()
        time.sleep(0.05)
        self.eq([self.index()[1], self.index()[1]], [[U], []], what='rebuilt once, then fresh')

    def test_cache_version_with_int_bindings(self):
        # bindings before clang 23 declare clang_getClangVersion as returning int; the key still holds the version string
        f = G.cindex().conf.lib.clang_getClangVersion
        self.addCleanup(setattr, f, 'restype', f.restype)
        for restype in (__import__('ctypes').c_int, f.restype):
            f.restype = restype
            G._ANALYSIS.clear()
            self.true(re.match(r'(\w+ )?clang version \d+\.', G.analysis_id()), restype=restype, got=G.analysis_id()[:60])

    def test_analyze_frees_translation_unit(self):
        # a closure over the parsed header in analyze's helpers, which refer to each other, kept it until a collection (1.7 GB a worker)
        import gc
        unit = G.cindex().TranslationUnit
        gc.collect()
        gc.disable()
        self.addCleanup(gc.enable)
        G.analyze(str(self.fx), A, [])
        self.eq(sum(isinstance(o, unit) for o in gc.get_objects()), 0, what='translation units alive after analyze')

    def test_resource_dir_ignores_current_directory(self):
        # a library name without a directory once found `lib/clang` below the current directory (Ubuntu 26.04, run from /)
        write_tree(self.tmp, {'lib/clang/99/include/stddef.h': '', 'clang/99/include/stddef.h': ''})
        want = G.resource_dir()
        with contextlib.chdir(self.tmp), patch.object(G.cindex().conf.lib, '_name', 'libclang.so'):
            self.eq(G.resource_dir(), want)
            with patch.object(G.Path, 'read_text', side_effect=OSError):  # no /proc: only the bare name is left
                self.eq(G.resource_dir(), [])

    def test_abbreviated_templates_with_empty_extents(self):
        # clang 21 gives `f(auto x)` an empty extent, clang 23 one that may start late or end early; here every libclang
        # gives an empty one (a null range, so no tokens either)
        ci = G.cindex()
        K, real, text = ci.CursorKind, ci.Cursor.extent.fget, ABBREVIATED.split('\n')
        blanked = set()

        def extent(c):
            e = real(c)
            if c.kind != K.FUNCTION_TEMPLATE and not (c.kind == K.FRIEND_DECL and any(x.kind == K.FUNCTION_TEMPLATE for x in c.get_children())) \
                    or str(c.location.file) != str(root / ABBR) or e.start.line and text[e.start.line - 1][e.start.column - 1:].startswith(('template', 'ABBR_')):
                return e
            blanked.add((c.location.line, c.location.column))
            return ci.SourceRange()
        root = write_tree(self.tmp / 'empty', {T: FILES[T], D: FILES[D], ABBR: ABBREVIATED})
        native, _ = G.analyze(str(root), ABBR, [])
        with patch.object(ci.Cursor, 'extent', property(extent)):
            units, _ = G.analyze(str(root), ABBR, [])
            blank = G.Index(root, None, jobs=1, quiet=True)
        self.eq(len(blanked), 42, what='every abbreviated template and friend lost its extent')
        want = sorted((n, e) for n, es in ABBR_EXT.items() for e in es)
        self.eq(sorted((u['name'], u['ext']) for u in units if u['name'] in ABBR_EXT), want)
        self.eq(native, units, what='the same units from the extents of this libclang')
        for ix in (blank, G.Index(root, None, jobs=1, quiet=True)):
            for name, first, last in (('caller', 26, 29), ('gone', 39, 40), ('attrLine', 43, 44), ('Con', 48, 51), ('Alt', 52, 56)):
                kept = [l for l in text[first - 1:last] if name != 'caller' or 'attrFree' in l]
                self.eq(G.grab([name], root, ix), ''.join(l + '\n' for l in kept), name=name, what='the declaration and what it reaches, whole')

    def test_extents_completed_from_tokens(self):
        # libclang starts a declaration after an attribute at namespace scope or the outer template<...> of an out-of-line
        # member, and ends one before `= delete`, `= default` or a later declarator; an out-of-line nested class (In) is
        # not kept with its class (00-extraction.md, Bounds)
        root = write_tree(self.tmp / 'late', {T: FILES[T], D: FILES[D], LATE: LATE_TEXT})
        units, _ = G.analyze(str(root), LATE, [])
        self.eq([(u['name'], u['ext']) for u in units], LATE_EXT)
        self.eq([u['head'] for u in units if u['kind'] == 'type'], [[3, 4, 19], [23, 25, 25], [40, 40, 40], [46, 46, 46], [51, 51, 51], [65, 65, 66], [68, 68, 71], [75, 75, 75],
                 [85, 85, 85], [90, 90, 90], [94, 94, 96], [97, 98, 98]],
                what='first line and brace lines')
        ix, text = G.Index(root, None, jobs=1, quiet=True), LATE_TEXT.split('\n')
        for name, spans in (('Late', [(3, 22), (26, 31)]), ('deleted', [(32, 33)]), ('attrPlain', [(34, 35)]), ('attrVar', [(36, 37)]),
                            ('AttrType', [(38, 39)]), ('Out', [(40, 42)]), ('lam1', [(43, 44)]), ('afterRef', [(49, 49)]),
                            ('fp', [(52, 53)]), ('afterProse', [(58, 58)]), ('Vec8', [(61, 62)]), ('Packed', [(65, 67)]),
                            ('viaAdl', [(68, 69), (71, 73)]), ('spelled', [(75, 76)]),
                            ('second', [(77, 77), (82, 82), (91, 91)]), ('split', [(77, 77), (83, 84), (91, 91)]),
                            ('Heads', [(77, 77), (85, 89), (91, 91)]), ('viaUsing', [(77, 77), (90, 93)]),
                            ('Tree', [(94, 94), (96, 101)])):  # its hook's `out.node` is no Dep::node
            want = ''.join(l + '\n' for first, last in spans for l in text[first - 1:last])
            got = G.grab([name], root, ix)
            self.eq(re.sub(r'\n\n+', '\n', got), want, name=name)
        write_tree(root, {CORO: CORO_TEXT})  # a coroutine's body is no compound statement of its function
        units, _ = G.analyze(str(root), CORO, [])
        self.eq([(u['name'], u['ext']) for u in units if u['name'] in ('run', 'runAuto', 'After')],
                [('run', [6, 1, 6, 38]), ('runAuto', [7, 1, 7, 43]), ('After', [8, 1, 8, 24])])

    def test_cache_key_inputs_and_system_stamps(self):
        graph = G.library(self.fx)
        G._ANALYSIS.clear()
        base = G.key(self.fx, graph, A)
        for name, value in (('PROTOCOL', G.PROTOCOL | {'zz'}), ('HOOK', 'zz'), ('EXCLUDED', G.EXCLUDED + ('x.hpp',)), ('CONFIGS', {'scalar': []}),
                            ('DIRECTIVE', re.compile(r'\s*#\s*(if)\b')), ('SYSTEM_INCLUDE', re.compile(r'\s*#\s*import\b')),
                            ('RESERVED', G.RESERVED | {'zz'}), ('KEYWORDS', G.KEYWORDS | {'zz'}), ('IDENT', re.compile(r'[A-Za-z]\w*'))):
            G._ANALYSIS.clear()
            with patch.object(G, name, value):
                self.true(G.key(self.fx, graph, A) != base, name=name, what='an analysis input changes the key')
        G._ANALYSIS.clear()
        self.eq(G.key(self.fx, graph, A), base)
        G._ANALYSIS.clear()
        with patch.object(G.inspect, 'getsource', return_value='edited'):
            self.eq(G.key(self.fx, graph, A), base, what='grab edited while it runs keeps the key of the code that runs')
        ix, _, _ = self.index()
        system = ix.records[U]['system']
        self.true(system and all(not f.startswith(str(self.fx)) and v and v == G.stamp(f) for f, v in system.items()), system=sorted(system)[:5])
        self.true({'cstdio', 'functional'} <= {Path(f).name for f in system}, what='the template\'s system headers are stamped')
        f = next(f for f in self.cache.glob('*.json') if json.loads(f.read_text())['record']['header'] == U)
        data = json.loads(f.read_text())
        data['record']['system'][next(iter(system))] = [0, 0]
        f.write_text(json.dumps(data))
        self.eq(self.index()[1], [U], what='a changed system header rebuilds')
        data = json.loads(f.read_text())
        del data['record']['system']
        f.write_text(json.dumps(data))
        self.eq(self.index()[1], [U], what='a record without stamps rebuilds')

    def test_cache_corrupt_file(self):
        self.index()
        bad = [f for f in self.cache.glob('*.json') if json.loads(f.read_text())['record']['header'] == U]
        self.eq(len(bad), 1)
        bad[0].write_text('{not json')
        ix, built_, _ = self.index()
        self.eq((built_, plain(ix.records[U])), ([U], plain(G.index_header(self.fx, U))))
        bad[0].write_text(json.dumps({'key': 'other', 'record': {}}))
        self.eq(self.index()[1], [U], what='a key mismatch rebuilds')

    def test_cache_stale_without_build(self):
        ix, built_, err = self.index(build=False)
        self.eq((sorted(ix.stale), built_, ix.records, err, list(self.cache.glob('*'))), (sorted([A, B, U]), [], {}, '', []))
        self.index()
        (self.fx / B).write_text(BETA + '\n')
        ix, built_, _ = self.index(build=False)
        self.eq((ix.stale, built_, sorted(ix.records)), ([B], [], sorted([A, U])))

    def test_cache_parallel_jobs(self):
        real, pools = concurrent.futures.ProcessPoolExecutor, []

        def spy(*a, **kw):
            pools.append(kw.get('mp_context') or a[1:2])
            return real(*a, **kw)
        for registered in (False, True):
            shutil.rmtree(self.cache, ignore_errors=True)
            pools.clear()
            with patch.object(concurrent.futures, 'ProcessPoolExecutor', spy), \
                    patch.dict(sys.modules, {G.__name__: G} if registered else {}):
                ix = G.Index(self.fx, self.cache, jobs=2, quiet=True)
            self.eq(plain(ix.records), plain(self.records()), registered=registered)
            self.eq(len(pools), int(registered), registered=registered,
                    what='forked workers only when the module is registered in sys.modules, as the expander and harness do')


class Shared(Base):
    def test_cache_main_checkout(self):
        """main_checkout() and the default .grab-cache: the main checkout's in a linked worktree (user decision 2026-11-26)."""
        main, plain = self.tmp / 'repo', self.tmp / 'plain'
        plain.mkdir()
        run = lambda *a: subprocess.run(['git', *a], cwd=main, check=True, capture_output=True)
        main.mkdir()
        run('init', '-q', '-b', 'master')
        run('-c', 'user.name=u', '-c', 'user.email=u@example.invalid', 'commit', '-q', '--allow-empty', '-m', 'init')
        wt = main / '.claude/worktrees/W'
        run('worktree', 'add', '-q', '-b', 'w', str(wt))
        self.eq([G.main_checkout(p) for p in (main, wt, plain)], [main, main, plain])
        for root in (main, wt):  # copies of grab and the two modules it loads at import
            for rel in ('09-Contest Testing/10-grab.py', '09-Contest Testing/_11_search.py', '98-Team Notebook/05-dependencies.py'):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / rel, root / rel)
            self.eq(load(root / '09-Contest Testing/10-grab.py', f'grab_copy_{root.name}').CACHE, main / '09-Contest Testing/.grab-cache', root=root)


class Harness(Base):
    def test_harness_run_tester_queue(self):
        """run_tester leaves out the time a tester, or a compile below it, waits in the memory queue (an entry of the
        gate's file): 5 s queued, by a child after the tester's own admission, and 0.3 s running pass a 3 s timeout, which leaves a loaded machine time to start Python, and the
        seconds count the run alone; 6 s running without a queue fail it."""
        queued, slow = self.tmp / 'q_tester.py', self.tmp / 's_tester.py'
        gate = self.tmp / 'gate.json'
        queued.write_text('import json, os, pathlib, subprocess, sys, time\n'
                          f'sys.path.insert(0, {str(ROOT / "96-Local Testing")!r})\nimport _00_memory_gate as g\n'
                          'child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(5)"])\n'
                          'entry = lambda pid, state: dict(pid=pid, start=g.stat(pid)[1], need=1, state=state, since=1.0)\n'
                          f'pathlib.Path({str(gate)!r}).write_text(json.dumps([entry(os.getpid(), "run"), entry(child.pid, "wait")]))\n'
                          'child.wait(); time.sleep(0.3)\n'
                          'print("done", os.environ["CP_TEST_MODE"], sys.argv[1:], flush=True)\n')
        slow.write_text('import time\ntime.sleep(6)\n')
        with patch.dict(os.environ, CP_MEMORY_GATE=str(gate)), concurrent.futures.ThreadPoolExecutor() as pool:
            (code, out, secs), late = pool.map(H.run_tester, (queued, slow), (3, 3))
        self.eq((code, out), (0, "done quick ['--mode', 'quick']\n"))
        self.true(secs < 3, secs=secs)
        self.eq(late[:2], (-1, 'timeout after 3 s outside the memory queue'))
        self.true(3 <= late[2] < 6, secs=late[2])

    def test_harness_split(self):
        self.eq(H.split('a(b, c), d , ,e', ','), ['a(b, c)', 'd', 'e'])
        self.eq(H.split('A<B, C>, D(x, y), E', ',', True), ['A<B, C>', 'D(x, y)', 'E'])
        self.eq(H.split('A<B, C>, D', ','), ['A<B', 'C>', 'D'])
        self.eq(H.split('x (a; b); y', ';'), ['x (a; b)', 'y'])
        self.eq(H.split('', ','), [])
        self.eq(H.split('H (ids [0, n); B = H<2>): build, push; R', ';'), ['H (ids [0, n); B = H<2>): build, push', 'R'])
        self.eq(H.split('f [l, r), g', ','), ['f [l, r)', 'g'])
        self.eq(H.split('operator<, <<=, a<b, c>, x < y, z', ',', True), ['operator<', '<<=', 'a<b, c>', 'x < y', 'z'],
                what='template brackets only after a name other than operator')

    def test_harness_operations(self):
        cases = {
            'A, B: x, y; z': [(['A', 'B'], 'x'), (['A', 'B'], 'y'), ([], 'z')],
            'SparseTable (M with S and op, no e): prod (idempotent), associativeProd (associative), operator<<; SparseTable2D: prod (rect)':
                [(['SparseTable'], 'prod'), (['SparseTable'], 'associativeProd'), (['SparseTable'], 'operator<<'), (['SparseTable2D'], 'prod')],
            'ModInt<MOD>, mint (alias ModInt<9>): pow, inv': [(['ModInt', 'mint'], 'pow'), (['ModInt', 'mint'], 'inv')],
            'Mo: solve (add, del; ret), f': [(['Mo'], 'solve'), (['Mo'], 'f')],
            'Fast: mul; internals: kernel, red': [(['Fast'], 'mul'), ([], 'kernel'), ([], 'red')],
            'gcd, lcm (any sign), x << y': [([], 'gcd'), ([], 'lcm'), ([], 'x << y')],
            'Barrett32::Multiplier, Barrett64::Multiplier (Shoup): ctor, mul': [(['Barrett32::Multiplier', 'Barrett64::Multiplier'], 'ctor'),
                                                                                (['Barrett32::Multiplier', 'Barrett64::Multiplier'], 'mul')],
            'f(a: b), g': [([], 'f'), ([], 'g')],
            'P<T>: explicit bool cast, +=': [(['P'], 'explicit bool cast'), (['P'], 'operator+=')],
            'R: operator() (pointer, nullptr), \\|=, - (binary, unary), ==, [l, r) sum': [(['R'], 'operator()'), (['R'], 'operator|='), (['R'], 'operator-'),
                                                                               (['R'], 'operator=='), (['R'], '[l, r) sum')],
            'StaticMatrix<T, N, M>: x; W<A, B>, V: y': [(['StaticMatrix'], 'x'), (['W', 'V'], 'y')],
            'B: <<=, >>=, combineShift<Op> (fused), operator<, a': [(['B'], 'operator<<='), (['B'], 'operator>>='), (['B'], 'combineShift<Op>'),
                                                                 (['B'], 'operator<'), (['B'], 'a')],
            'DAryHeap (ids [0, n); BinaryHeap = DAryHeap<2>): build, push; IntervalMap ([l, r) keys): assign':
                [(['DAryHeap'], 'build'), (['DAryHeap'], 'push'), (['IntervalMap'], 'assign')],
        }
        for cell, want in cases.items():
            got = [p for p in H.operations(cell) if p != ([], 'internals')]
            self.eq(got, want, cell=cell)

    def index_tree(self):
        return write_tree(self.tmp / 'lib', {
            T: '#pragma once\n', D: '#pragma once\n', '01-Core/03-fast.hpp': '#pragma once\n', '01-Core/04-pipe.hpp': '', '02-Data Structures/01-a.hpp': '',
            '02-Data Structures/03-p.hpp': '',
            '01-Core/00-index.md': '| Header | Mini | Operations | Status |\n|---|---|---|---|\n| `01-template.hpp` | no | aliases | verified |\n'
                                   '| `03-fast.hpp` | no | Fast: mul | verified; [evidence](Docs/03-fast.md) |\n'
                                   '| `04-pipe.hpp` | no | a \\| b, c | existing-unverified |\n',
            '02-Data Structures/00-index.md': '# Data\n\n## Sets\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `01-a.hpp` | Basic | x, y | verified |\n'
                                              '| `02-missing.hpp` | Advanced | z | verified |\n| `03-p.hpp` | Esoteric | w | planned |\n| not a row | Basic | q | verified |\n'})

    def test_harness_rows(self):
        root = self.index_tree()
        self.eq(H.rows(root), [('01-Core/03-fast.hpp', 'Fast: mul'), ('01-Core/04-pipe.hpp', 'a \\| b, c'), ('02-Data Structures/01-a.hpp', 'x, y')])
        self.eq([s for _, s in H.rows(root, True)], ['verified; [evidence](Docs/03-fast.md)', 'existing-unverified', 'verified'])

    def test_harness_final(self):
        root = self.index_tree()
        plan = root / '00-Guidelines/13-Plan'
        plan.mkdir(parents=True)
        shutil.copy2(ROOT / '00-Guidelines/13-Plan/plan.py', plan / 'plan.py')
        a, f, p = '02-Data Structures/01-a.hpp', '01-Core/03-fast.hpp', '01-Core/04-pipe.hpp'
        entry = lambda status, focus, targets, support: {'status': status, 'focus': focus, 'targets': targets, 'support_targets': support}
        (plan / 'packages.json').write_text(json.dumps({'packages': [entry('verified', 'one', [a, f, p], []),
                                                                     entry('in-progress', 'retrofit (2026-11-05)', [], [f]),
                                                                     entry('verified', 'retrofit (2026-11-05)', [], [a])]}))
        self.eq(H.final(root), {a}, what='verified rows of verified packages minus support targets of open 2026-11-05 packages')
        (plan / 'packages.json').write_text((plan / 'packages.json').read_text().replace('retrofit (2026-11-05)', 'retrofit (2026-11-04)'))
        self.eq(H.final(root), {a, f})

    def test_harness_core_full(self):
        root = write_tree(self.tmp / 'lib', {
            T: '#pragma once\n', D: '#ifdef __AVX2__\n#endif\n', '01-Core/03-fast.hpp': '#ifdef __AVX2__\n#endif\n',
            '01-Core/04-fastmini.hpp': '#ifdef __AVX2__\n#endif\n', '01-Core/05-uses.hpp': '#include "01-template.hpp"\n#include "04-fastmini.hpp"\n',
            '01-Core/06-wide.hpp': '#include "03-fast.hpp"\n', '01-Core/07-scalar.hpp': '#include "01-template.hpp"\nint f();\n',
            '01-Core/08-sse.hpp': '#if defined(__SSE4_2__)\n#endif\n', '01-Core/998-basic.hpp': '#include "03-fast.hpp"\n',
            '01-Core/notes.hpp': '#ifdef __AVX2__\n#endif\n', '01-Core/10-grid.hpp': '#include "01-template.hpp"\n',
            '01-Core/11-gridmini.hpp': '#include "01-template.hpp"\n', '01-Core/12-box.hpp': '#include "01-template.hpp"\n',
            '01-Core/00-index.md': '| `12-box.hpp` | yes | Box: x | verified |\n| `13-boxmini.hpp` | yes | BoxMini: x | planned |\n'})
        self.eq(H.core_full(root), {'01-Core/03-fast.hpp', '01-Core/06-wide.hpp', '01-Core/08-sse.hpp', '01-Core/10-grid.hpp', '01-Core/12-box.hpp'},
                what='a full type with a mini file or a planned mini row is full even when scalar')
        real = H.core_full(ROOT)
        self.true('01-Core/11-rational.hpp' not in real and {'01-Core/07-modint.hpp', '01-Core/19-poly.hpp', '01-Core/15-bitmatrix.hpp',
                                                              '01-Core/17-sparsematrix.hpp'} <= real
                  and not any('mini' in h for h in real), real=sorted(real))

    def test_harness_mini_checks(self):
        names = {'ModInt': '07-modint.hpp', 'Poly': '19-poly.hpp'}
        text = ('template<typename T = ModInt<7>, typename U = typename Poly<T>::Cell, int K = 3>\nstruct A {};\n'
                'template<typename T = mintmini> T f(T x) { return x; } // template<typename Z = ModInt<5>> in a comment\n')
        self.eq(H.full_defaults(text, names), ['ModInt', 'Poly'])
        self.eq(H.full_defaults('template<typename T = ModIntMini<7>>\nstruct B {};\n', names), [])
        self.eq(H.full_defaults('template<typename T = std::conditional_t<true, ModInt<7>, int>, int K = 1>\nstruct C {};\n', names), ['ModInt'],
                what='a wrapped default')
        self.eq(H.mini_first_split([('a.hpp', 'm1'), ('b.hpp', 'm2'), ('a.hpp', 'm3')], {'a.hpp'}), (['m1', 'm3'], ['m2']),
                what='a strict target fails, the others are pending')
        self.eq(H.operation_names('ModIntMini: val, powMini (x [0, n)); internals: ctx', 'partial; missing: sqrt, log'),
                {'val', 'pow', 'ctx', 'sqrt', 'log'})
        self.eq(H.operation_names('A: x; internals:'), {'x'})
        root = write_tree(self.tmp / 'names', {'01-Core/05-full.hpp': 'struct Full {};\ntemplate<typename T>\nusing Alias = T;\n'
                                                                       'namespace full_detail {\n    struct Hidden {};\n    enum class Mode { A };\n} // namespace full_detail\n'
                                                                       'template<typename U, typename V> struct Pair { struct Inner {}; using W = U; };\n'
                                                                       'namespace std { template<> struct hash<Full> {}; }\nstruct std::less<Full> {};\n'})
        self.eq(H.full_type_names(root, {'01-Core/05-full.hpp'}), {n: '05-full.hpp' for n in ('Full', 'Alias', 'Hidden', 'Mode', 'Pair')},
                what='namespace scope, detail namespaces included; no template parameters, members, specializations or std')

    def test_harness_cpp_testers(self):
        t = self.tmp / 'lib/96-Local Testing'
        write_tree(t, {'02-Data Structures/01-alpha_tester.py': 'print(1)\n', '02-Data Structures/01-alpha_helper.cpp': '',
                       '02-Data Structures/02-beta_tester.py': 'print(2)\n', '02-Data Structures/03-gamma_tester.py': 'x = "#include <x>"\n',
                       '02-Data Structures/04-d_compile_tester.py': '#include\n', '02-Data Structures/04-d.cpp': '',
                       '00-Tools/01-x_tester.py': '#include\n', '08-Python/01-y_tester.py': '#include\n',
                       '05-Mathematics/01-m_tester.py': '', '05-Mathematics/01-m.hpp': '', '05-Mathematics/02-n.cpp': ''})
        got = [(p.relative_to(t).as_posix(), sorted(f.name for f in fs)) for p, fs in H.cpp_testers(self.tmp / 'lib')]
        self.eq(got, [('02-Data Structures/01-alpha_tester.py', ['01-alpha_helper.cpp']), ('02-Data Structures/03-gamma_tester.py', []),
                      ('05-Mathematics/01-m_tester.py', ['01-m.hpp'])])


class HarnessIndex(FixtureBase):
    def test_harness_targets(self):
        ix = self.ix
        q = lambda r: None if r is None else sorted((ix.units[i]['qual'], ix.units[i]['ext'][0]) for i in r)
        pt = self.lineno(A, 'struct Point {')
        self.eq(q(H.targets(ix, A, ['Point'], 'norm')), [('Point::norm', self.lineno(A, POINT_METHODS['norm']))])
        self.eq([H.targets(ix, A, ['Point'], 'nonexistent'), H.targets(ix, A, ['Point'], 'explicit bool cast')], [None, None],
                what='never the group type alone')
        self.eq(q(H.targets(ix, A, ['Point'], 'helperA')), sorted([('helperA', self.lineno(A, HELPER_A[2])), ('helperA', self.lineno(A, HELPER_A[3]))]),
                what='a misgrouped name declared in the header')
        self.eq([n for n, _ in q(H.targets(ix, A, ['Point'], 'Point'))], ['Point::Point'], what='the constructor, a member')
        self.eq(q(H.targets(ix, A, [], 'Point')), [('Point', pt)])
        self.eq({n for n, _ in q(H.targets(ix, A, ['Point'], 'ctor'))}, {'Point::Point'}, what='ctor names the constructors')
        self.eq({n.split('::')[-1] for n, _ in q(H.targets(ix, A, [], 'std::hash'))}, {'hash'}, what='a std specialization')
        self.eq(q(H.targets(ix, A, ['Nope', 'Box'], 'foo')), [('Box::foo', self.lineno(A, 'M foo() const { return v + 1; }'))])
        self.eq(q(H.targets(ix, A, [], 'helperA')), sorted([('helperA', self.lineno(A, HELPER_A[2])), ('helperA', self.lineno(A, HELPER_A[3]))]))
        self.eq([H.targets(ix, A, [], 'betaUse'), H.targets(ix, A, [], 'a b'), H.targets(ix, B, ['Point'], 'norm')], [None, None, None])

    def test_harness_full_only(self):
        found = [(B, 'betaUse, betaDep, lonelyMissing'), (U, 'lonely'), ('01-Core/03-x.hpp', 'betaUse')]
        doc = self.fx / '05-Mathematics/Docs/01-beta.md'
        with patch.object(H, 'ROOT', self.fx):
            self.eq(H.full_only(self.ix, found, {A}), [(B, 'betaUse', [A]), (B, 'betaDep', [A])])
            self.eq(H.full_only(self.ix, found, {T}), [], what='the template is never extracted')
            doc.parent.mkdir(parents=True, exist_ok=True)
            self.addCleanup(doc.unlink)
            doc.write_text('# Beta\n\n- `betaUse` is full-only until `pow`.\n- betaDep full-only until x\n- `betaDep` is fine\n')
            self.eq(H.full_only(self.ix, found, {A}), [(B, 'betaDep', [A])])

    def test_harness_full_only_cached(self):
        """full_only_cached equals the hand-written full_only result on a miss and on a hit; every input in its key recomputes."""
        lib = self.tmp / 'lib'
        shutil.copytree(self.fx, lib)
        ix = copy.copy(self.ix)
        ix.root = lib
        found = [(B, 'betaUse, betaDep, lonelyMissing'), (U, 'lonely'), ('01-Core/03-x.hpp', 'betaUse')]
        store, doc, real, calls = self.tmp / 'cache/full-only.json', lib / '05-Mathematics/Docs/01-beta.md', H.full_only, []
        store.parent.mkdir()
        both = [(B, 'betaUse', [A]), (B, 'betaDep', [A])]

        def counted(*a):
            calls.append(1)
            return real(*a)

        def run(what, want, computed, ix=ix, found=found, full=frozenset({A}), where=store):
            calls.clear()
            got = H.full_only_cached(ix, found, set(full), where)
            self.eq((got, len(calls)), (want, int(computed)), what=what)
        with patch.object(H, 'ROOT', lib), patch.object(H, 'full_only', counted):
            run('first call', both, True)
            data = json.loads(store.read_text())
            self.eq((sorted(data), data['result'], sorted(x.name for x in store.parent.iterdir())),
                    (['key', 'result'], [list(r) for r in both], ['full-only.json']), what='{key, result} stored, no temporary left')
            key = data['key']
            run('hit', both, False)
            with patch.object(Path, 'write_text', autospec=True, side_effect=AssertionError('the store is written on a hit')):
                run('a hit writes nothing', both, False)
            run('another found', both, True, found=[found[1], found[0], found[2]])
            run('back to the first found', both, True)
            run('another full set: lonely extracts its own header', both + [(U, 'lonely', [U])], True, full={A, U})
            run('full {T}', [], True, full={T})
            run('full {A} again', both, True)
            (lib / U).write_bytes((lib / U).read_bytes() + b'\n')
            run('a header in ix.graph changed bytes', both, True)
            run('hit after it', both, False)
            doc.parent.mkdir(parents=True, exist_ok=True)
            doc.write_text('# Beta\n\n- `betaUse` is full-only until `pow`.\n')
            run("the found row's evidence document appeared", [(B, 'betaDep', [A])], True)
            run('hit after it', [(B, 'betaDep', [A])], False)
            doc.write_text('# Beta\n\n- `betaUse` is full-only until `pow`.\n- `betaDep` is full-only until `x`.\n')
            run('the evidence document changed', [], True)
            doc.unlink()
            run('the evidence document gone', both, True)
            ix2 = copy.copy(ix)
            ix2.records = {**ix.records, A: {**ix.records[A], 'probe': 1}}
            run('ix.records changed', both, True, ix=ix2)
            run('ix.records back', both, True)
            key = json.loads(store.read_text())['key']
            for text in ('not json', '[]', '{}', json.dumps({'key': key}), json.dumps({'key': key, 'result': None}),
                         json.dumps({'key': key, 'result': [[B, 'betaUse']]}), json.dumps({'key': key, 'result': [[B, 'betaUse', [A], 1]]}), ''):
                store.write_text(text)
                run(f'corrupt or wrong-shaped store {text!r}', both, True)
                self.eq(json.loads(store.read_text()), {'key': key, 'result': [list(r) for r in both]}, what='rewritten', text=text)
            for where in (self.tmp / 'missing/full-only.json', self.tmp / 'cache'):
                run(f'unwritable store {where}', both, True, where=where)
            copied = self.tmp / 'extraction.py'
            shutil.copy(HARNESS_PY, copied)
            with patch.object(H, '__file__', str(copied)):
                run('the script itself (a copy) first', both, True)
                run('hit', both, False)
                copied.write_bytes(copied.read_bytes() + b'\n')
                run('the script changed', both, True)
            for name, module in (('grab', H.grab), ('_11_search', H.grab.SEARCH), ('05-dependencies', H.grab.DEPS)):
                source = self.tmp / f'{name}.py'
                shutil.copy(module.__file__, source)
                with patch.object(module, '__file__', str(source)):
                    run(f'{name} source (a copy) first', both, True)
                    run('hit', both, False)
                    source.write_bytes(source.read_bytes() + b'\n')
                    run(f'{name} source changed', both, True)

    def test_harness_own_names(self):
        f = self.tmp / 'own_tester.py'
        f.write_text('"""Checks helperA and lonely, then useAlias."""\n# useNorm and isOdd;\n'
                     'def g():\n    """betaUse and lonely, x."""\n    raise Failure("struct Point not found; helperA, y")\n'
                     "CODE = '''\nint lonely = 3;\nint main() { int helperA = 1; return helperA; }\n'''\n")
        c = self.tmp / 'own_tester.cpp'
        c.write_text('// int useNorm;\nnamespace { lng betaUse(lng x) { return x; } }\n')
        self.eq(H.own_names([f, c]), {'Point', 'lonely', 'main', 'betaUse'},
                what='prose in docstrings and comments is not a declaration; literals with ; { } or #include are C++')

    def test_harness_aggregate(self):
        (self.fx / '05-Mathematics/999-all.hpp').write_text('#pragma once\n#include "998-basic.hpp"\n#include "02-unrelated.hpp"\n')
        (self.fx / '05-Mathematics/998-basic.hpp').write_text('#pragma once\n#include "01-beta.hpp"\n')
        self.addCleanup(lambda: [(self.fx / f'05-Mathematics/{n}').unlink() for n in ('999-all.hpp', '998-basic.hpp')])
        with patch.object(H, 'ROOT', self.fx):
            self.eq(G.aggregate(self.fx, self.ix.graph, '05-Mathematics/999-all.hpp'), [B, U], what='nested aggregates resolve to headers')

    def test_harness_scratch(self):
        base = self.tmp / 'work'
        base.mkdir()
        tests = self.fx / '96-Local Testing'
        files = {'02-Data Structures/01-alpha_tester.py': "# builds 01-alpha.hpp\nCODE = '''\nint main() { return helperA(1) + lonely(2); }\n'''\n",
                 '02-Data Structures/01-alpha_helper.cpp': 'int helper() { return useAlias(2); }\n', '_00_shared.py': 'X = 1\n',
                 '02-Data Structures/__pycache__/junk.pyc': '', '.run-stats.json': '{"quick 02-Data Structures/01-alpha_tester.py": [90, 1.0]}'}
        write_tree(tests, files)
        (self.fx / '01-Core/998-basic.hpp').write_text('#pragma once\n#include "01-template.hpp"\n')
        self.addCleanup(lambda: (shutil.rmtree(tests), (self.fx / '01-Core/998-basic.hpp').unlink()))
        tester = tests / '02-Data Structures/01-alpha_tester.py'
        with patch.object(H, 'ROOT', self.fx):
            path, names = H.scratch(self.ix, tester, [tests / '02-Data Structures/01-alpha_helper.cpp'], base)
        tree = path.parents[2]
        self.eq((path.relative_to(tree).as_posix(), names, tree.parent), ('96-Local Testing/02-Data Structures/01-alpha_tester.py',
                                                                          ['helperA', 'useAlias'], base), what='lonely is outside the named closure')
        self.eq([(tree / h).read_bytes() for h in (T, D, '01-Core/998-basic.hpp')], [(self.fx / h).read_bytes() for h in (T, D, '01-Core/998-basic.hpp')])
        for h in (A, B, U):  # each stub: its quoted includes, then its own kept lines in their original order
            orig = (self.fx / h).read_text().split('\n')
            incs = [l for l in orig if l.lstrip().startswith('#include "')]
            stub = (tree / h).read_text().split('\n')
            self.eq(stub[:1 + len(incs)], ['#pragma once'] + incs, h=h)
            rest, it = [l for l in stub[1 + len(incs):] if l.strip()], iter(orig)
            self.true(all(any(l == o for o in it) for l in rest), h=h, stub=stub)
            self.eq(bool(rest), h == A, h=h, what='only alpha contributes')
        self.true(HELPER_A[2] in (tree / A).read_text() and 'inline int lonely' not in (tree / A).read_text())
        self.eq(sorted(p.relative_to(tree / '96-Local Testing').as_posix() for p in (tree / '96-Local Testing').rglob('*') if p.is_file()),
                ['.run-stats.json', '02-Data Structures/01-alpha_helper.cpp', '02-Data Structures/01-alpha_tester.py', '_00_shared.py'])
        self.eq((tree / '96-Local Testing/.run-stats.json').read_text(), files['.run-stats.json'], what="the recorded peaks, so the gate reserves the quick peak")
        (tests / '.run-stats.json').unlink()
        (self.tmp / 'work2').mkdir()
        with patch.object(H, 'ROOT', self.fx):
            again = H.scratch(self.ix, tester, [tests / '02-Data Structures/01-alpha_helper.cpp'], self.tmp / 'work2')[0].parents[2]
        self.true(not (again / '96-Local Testing/.run-stats.json').exists(), what='no stats file: none copied')
        for cxx in self.compilers():
            got = build_run(self.tmp, f'#include "{tree}/{A}"\nint main() {{ printf("%d %d\\n", helperA(1), useAlias(3)); }}\n', cxx)
            self.eq(got, '2 11\n', cxx=cxx)


def o_bell(n):
    """Bell numbers B_0..B_n by the Bell triangle."""
    row, out = [1], [1]
    for _ in range(n):
        new = [row[-1]]
        for v in row:
            new.append(new[-1] + v)
        row = new
        out.append(row[0])
    return out


def o_is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    if n < 10 ** 10:
        return all(n % d for d in range(41, int(n ** 0.5) + 2, 2))
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):  # deterministic below 3.3e24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


class Repo(Base):
    @classmethod
    def setUpClass(cls):
        if not HAVE_CLANG:
            raise unittest.SkipTest('SKIP libclang: python3 cannot import clang.cindex')
        cls.ix = G.Index(ROOT, quiet=True)

    def run_extraction(self, names, main, stdin=''):
        out = G.grab(names, ROOT, self.ix)
        self.true(not any(l.lstrip().startswith('#include "') for l in out.split('\n')) and 'using lng' not in out, names=names)
        res = {}
        for cxx in self.compilers():
            res[cxx] = build_run(self.tmp, prelude(ROOT) + out + main, cxx, stdin=stdin, opt='-O2')
        return res

    def test_repo_bell_table(self):
        bell = o_bell(60)
        self.eq(bell[:8], [1, 1, 2, 5, 15, 52, 203, 877], what='Bell triangle oracle')
        main = 'int main() { int n; cin >> n; auto b = bellTable(n); for (auto &x : b) { cout << x.val() << "\\n"; } }\n'
        for n in (0, 1, 60):
            for cxx, got in self.run_extraction(['bellTable'], main, f'{n}\n').items():
                self.eq(got.split(), [str(v % 998244353) for v in bell[:n + 1]], n=n, cxx=cxx)

    def test_repo_dsu(self):
        main = ('int main() { int n, q; cin >> n >> q; DSU d(n); while (q--) { char c; cin >> c;\n'
                '    if (c == \'u\') { int a, b; cin >> a >> b; cout << d.uniteSets(a, b) << "\\n"; }\n'
                '    else if (c == \'s\') { int a, b; cin >> a >> b; cout << d.isSameSet(a, b) << "\\n"; }\n'
                '    else if (c == \'z\') { int a; cin >> a; cout << d.size(a) << "\\n"; }\n'
                '    else { cout << d.count() << "\\n"; } } }\n')
        for r in range(4):
            n = self.rng.randint(1, 40)
            label = list(range(n))
            ops, want = [], []
            for _ in range(300):
                c = self.rng.choice('uuszc')
                a, b = self.rng.randrange(n), self.rng.randrange(n)
                if c == 'u':
                    ops.append(f'u {a} {b}')
                    want.append(int(label[a] != label[b]))
                    old = label[b]
                    label = [label[a] if x == old else x for x in label]
                elif c == 's':
                    ops.append(f's {a} {b}')
                    want.append(int(label[a] == label[b]))
                elif c == 'z':
                    ops.append(f'z {a}')
                    want.append(label.count(label[a]))
                else:
                    ops.append('c')
                    want.append(len(set(label)))
            for cxx, got in self.run_extraction(['DSU'], main, f'{n} {len(ops)}\n' + '\n'.join(ops) + '\n').items():
                self.eq(got.split(), [str(w) for w in want], round=r, n=n, cxx=cxx)

    def test_repo_is_prime(self):
        sieve = [True] * 100001
        sieve[0] = sieve[1] = False
        for i in range(2, 317):
            if sieve[i]:
                sieve[i * i::i] = [False] * len(sieve[i * i::i])
        self.eq([i for i in range(100001) if o_is_prime(i) != sieve[i]], [], what='oracle against the sieve')
        self.eq([o_is_prime(n) for n in (2 ** 61 - 1, 2 ** 64 - 59, 2 ** 64 - 1, 3215031751, 3825123056546413051)], [True, True, False, False, False])
        nums = list(range(2000)) + [2 ** 61 - 1, 2 ** 64 - 59, 2 ** 64 - 1, 3215031751, 3825123056546413051, 561, 1105, 1729,
                                    4294967291 * 4294967279, 65521 ** 2, 1000000007 * 998244353]
        nums += [self.rng.randrange(2 ** 64) for _ in range(300)] + [self.rng.randrange(10 ** 10) for _ in range(100)]
        main = 'int main() { ulng n; while (cin >> n) { cout << isPrime(n) << "\\n"; } }\n'
        for cxx, got in self.run_extraction(['isPrime'], main, '\n'.join(map(str, nums)) + '\n').items():
            bad = [(n, g) for n, g in zip(nums, got.split()) if g != str(int(o_is_prime(n)))]
            self.eq((len(got.split()), bad[:5]), (len(nums), []), cxx=cxx)

    def test_repo_dijkstra_relax(self):  # restructure R5: an unqualified call outside a struct names no member
        lines = stripped(G.grab(['dijkstra'], ROOT, self.ix))
        self.true('inline bool relax(ShortestPathResult &r, const GraphArc &e, int a, bool longest = false) {' in lines
                  and 'bool relax(const GraphArc &e, int a, bool longest = false);' not in lines
                  and not any(l.startswith('inline bool ShortestPathResult::relax(') for l in lines), lines=sorted(l for l in lines if 'relax' in l),
                  what='shortest_path_detail::relax kept, ShortestPathResult::relax not')

    def test_repo_monoids_whole(self):  # user decision 2026-11-22: a monoid type comes whole however it is reached
        h = '02-Data Structures/000-monoids.hpp'
        lines = (ROOT / h).read_text().split('\n')
        blocks = []  # every struct of the header, nested ones included, as its text from the struct line to its `};`
        for k, l in enumerate(lines):
            m = re.match(r'(\s*)struct \w+', l)
            if m:
                end = k if l.rstrip().endswith('};') else next(j for j in range(k + 1, len(lines)) if lines[j] == m[1] + '};')
                blocks.append('\n'.join(lines[k:end + 1]))
        names = [m[1] for m in re.finditer(r'^(?:struct|template<[^\n]*> using) (\w+)', '\n'.join(lines), re.M)]
        self.true(len(blocks) > 40 and {'RangeAddRangeMax', 'MaxIndex', 'Opposite'} <= set(names), blocks=len(blocks), names=names)
        for n in names:
            for mode, out in (('grab', G.grab([n], ROOT, self.ix)), ('--min', G.grab_text(f'void solve() {{ {n} x; }}\n', ROOT, self.ix)[0])):
                cut = [b.split('\n')[0] for b in blocks if b.split('\n')[0] + '\n' in out and b not in out]
                self.eq(cut, [], name=n, mode=mode, what='a monoid struct kept must be whole')
        main = ('int main() { using M = RangeAddRangeMax<lng>;\n'
                '    cout << M::op(3, 5) << " " << (M::e() == numeric_limits<lng>::lowest()) << " " << M::mapping(2, 7) << "\\n"; }\n')
        for cxx, got in self.run_extraction(['RangeAddRangeMax'], main).items():
            self.eq(got, '5 1 9\n', cxx=cxx, what='Max::op through the derived preset')

    def test_repo_into_cli(self):
        # grab says so when it rebuilds records, which another worktree's session may replace in the shared cache meanwhile
        said = lambda err: re.sub(r'\Agrab: indexing \d+ header\(s\) with libclang\n', '', err)
        f = self.tmp / 'sol.cpp'
        src = ('void solve(int t) {\n    DSU d(3); d.uniteSets(0, 2);\n    cout << d.count() << " " << isPrime(ulng(t)) << "\\n";\n}\n'
               'int main() { solve(7); solve(9); }\n')
        f.write_text(src)
        r = subprocess.run([sys.executable, str(GRAB_PY), '--into', str(f)], capture_output=True, text=True, timeout=600)
        self.eq((r.returncode, r.stdout, said(r.stderr)), (0, '', f'{f}: block holds DSU, isPrime\n'))
        text = f.read_text()
        self.true(text.startswith('// grab begin: DSU isPrime\n') and text.endswith('// grab end\n' + src), text=text[:300])
        for cxx in self.compilers():
            self.eq(build_run(self.tmp, prelude(ROOT) + text, cxx, opt='-O2'), '2 1\n2 0\n', cxx=cxx)
        g = self.tmp / 'dij.cpp'
        g.write_text('void solve() {\n    Graph g(3, true);\n    g.addEdge(0, 1, 5); g.addEdge(1, 2, 7);\n    auto r = dijkstra(g, {0});\n'
                     '    auto p = r.path(g, 2);\n    cout << (long long)r.dist[2] << " " << p.vertices.size() << " " << r.finite(2) << "\\n";\n}\n'
                     'int main() { solve(); }\n')
        for extra in ([], ['--min']):
            r = subprocess.run([sys.executable, str(GRAB_PY), '--into', str(g), *extra], capture_output=True, text=True, timeout=600)
            self.eq(r.returncode, 0, err=r.stderr, extra=extra)
            for cxx in self.compilers():
                self.eq(build_run(self.tmp, prelude(ROOT) + g.read_text(), cxx, opt='-O2'), '12 3 1\n', cxx=cxx, extra=extra,
                        what='members called on structs the file never names (ShortestPathResult::path) stay')
        r = subprocess.run([sys.executable, str(GRAB_PY), '--no-copy', 'nosuchname_xyz'], capture_output=True, text=True, timeout=600)
        self.eq((r.returncode, r.stdout, said(r.stderr)), (1, '', "grab: unknown name 'nosuchname_xyz' (try --find)\n"))


P = 1000003


class Library:
    """A random fixture library and its model: entities with text, references and values mod P."""

    def __init__(self, rng: random.Random):
        self.rng = rng
        self.ents: dict[str, dict] = {}
        k = rng.randint(2, 4)
        self.headers = [f'0{2 + i}-F{i}/0{i + 1}-h{i}.hpp' for i in range(k)]
        self.incs = {h: [d for d in self.headers[:i] if rng.random() < 0.6] for i, h in enumerate(self.headers)}
        self.closure = {}
        for h in self.headers:
            c = {h}
            for d in self.incs[h]:
                c |= self.closure[d]
            self.closure[h] = c
        self.body = {h: [] for h in self.headers}
        n = 0
        for h in self.headers:
            for _ in range(rng.randint(3, 6)):
                kind = rng.choice(['fn', 'fn', 'ovl', 'struct', 'tstruct', 'tfn'])
                if kind == 'tfn' and not self.visible(h, {'tstruct'}):
                    kind = 'fn'
                getattr(self, 'make_' + kind)(h, n)
                n += 1
        decoyed = set()
        for h in self.headers:  # decoys: a same-named free function outside every closure that names it
            for name, e in list(self.ents.items()):
                if e['kind'] == 'fn' and e['dependent_users'] and name not in decoyed and rng.random() < 0.5 \
                        and h not in self.closure[e['header']] and e['header'] not in self.closure[h] \
                        and all(h not in self.closure[u] for u in e['dependent_users']):
                    decoyed.add(name)
                    marker = f'inline lng {name}(lng x, lng y, lng z) {{ return x + y + z; }}'
                    self.ents[f'decoy_{name}'] = dict(kind='decoy', header=h, marker=marker)
                    self.body[h].append(marker)

    def visible(self, h, kinds):
        return [n for n, e in self.ents.items() if e['header'] in self.closure[h] and e['kind'] in kinds]

    def calls(self, h, var, own=()):
        """Up to 2 calls from header h on argument var (a lng): (text, entity, how)."""
        out = []
        pool = self.visible(h, {'fn', 'ovl', 'struct'})
        for _ in range(self.rng.randint(0, 2)):
            if own and self.rng.random() < 0.4:
                m = self.rng.choice(own)
                out.append((f'{m}()', None, ('own', m)))
            elif pool:
                n = self.rng.choice(pool)
                e = self.ents[n]
                if e['kind'] == 'fn':
                    out.append((f'{n}({var})', n, ('fn',)))
                elif e['kind'] == 'ovl':
                    two = self.rng.random() < 0.5
                    out.append((f'{n}({var}, 7)' if two else f'{n}({var})', n, ('ovl', two)))
                else:
                    m = self.rng.choice(e['methods'])
                    out.append((f'{n}({var}).{m}()', n, ('method', m)))
        return out

    def make_fn(self, h, n):
        name, a, b = f'f{n}', self.rng.randint(1, 999), self.rng.randint(0, 999)
        cs = self.calls(h, 'x')
        marker = f'inline lng {name}(lng x) {{'
        self.body[h].append(f'{marker}\n    return (x * {a} + {b}' + ''.join(f' + {t}' for t, _, _ in cs) + f') % {P};}}')
        self.ents[name] = dict(kind='fn', header=h, a=a, b=b, calls=cs, marker=marker, dependent_users=[])

    def make_ovl(self, h, n):
        name, a, b, c = f'o{n}', self.rng.randint(1, 999), self.rng.randint(0, 999), self.rng.randint(1, 999)
        m1, m2 = f'inline lng {name}(lng x) {{ return (x * {a} + {b}) % {P}; }}', f'inline lng {name}(lng x, lng y) {{ return (x * {c} + y) % {P}; }}'
        self.body[h] += [m1, m2]
        self.ents[name] = dict(kind='ovl', header=h, a=a, b=b, c=c, marker=m1, marker2=m2)

    def methods(self, h, name, T):
        ms, defs = [], {}
        for j in range(self.rng.randint(1, 3)):
            m, a, b = f'm{name}_{j}', self.rng.randint(1, 999), self.rng.randint(0, 999)
            cs = self.calls(h, 'd', tuple(ms)) if self.rng.random() < 0.7 else []
            if T == 'T':
                cs = [c for c in cs if c[2][0] in ('own', 'fn')]
            marker = f'    {T} {m}() const {{ return (d * {a} + {b}' + ''.join(f' + {t}' for t, _, _ in cs) + f') % {P}; }}'
            defs[m] = dict(a=a, b=b, calls=cs, marker=marker.strip())
            ms.append(m)
        return ms, defs

    def make_struct(self, h, n):
        name = f'S{n}'
        ms, defs = self.methods(h, name, 'lng')
        lines = [f'struct {name} {{', '    lng d;', f'    {name}(lng v) : d(v % {P}) {{}}', '    lng size() const { return d; }',
                 f'    friend {name} operator+({name} p, {name} q) {{ return {name}(p.d + q.d); }}'] + ['    ' + defs[m]['marker'] for m in ms]
        called = {c[1] for m in ms for c in defs[m]['calls']}
        free = [f for f in self.visible(h, {'fn'}) if f not in called]  # its own methods call none of these names
        extras = {}  # a member and a hidden friend named like a free function a template may call unqualified
        if free and self.rng.random() < 0.8:
            f = self.rng.choice(free)
            extras[f] = ('member', f'lng {f}() const {{ return d + {self.rng.randint(1, 999)}; }}')
        rest = [f for f in free if f not in extras]
        if rest and self.rng.random() < 0.5:
            f = self.rng.choice(rest)
            extras[f] = ('friend', f'friend lng {f}({name} p) {{ return p.d + {self.rng.randint(1, 999)}; }}')
        self.body[h].append('\n'.join(lines + ['    ' + mk for _, mk in extras.values()] + ['};']))
        self.ents[name] = dict(kind='struct', header=h, methods=ms, defs=defs, extras=extras, marker=f'struct {name} {{')

    def make_tstruct(self, h, n):
        name = f'B{n}'
        ms, defs = self.methods(h, name, 'T')
        lines = ['template<typename T>', f'struct {name} {{', '    T d;', f'    {name}(T v) : d(v % {P}) {{}}'] + ['    ' + defs[m]['marker'] for m in ms] + ['};']
        self.body[h].append('\n'.join(lines))
        for m in ms:
            for c in defs[m]['calls']:
                if c[1]:
                    self.ents[c[1]]['dependent_users'].append(h)
        self.ents[name] = dict(kind='tstruct', header=h, methods=ms, defs=defs, marker=f'struct {name} {{')

    def make_tfn(self, h, n):
        name = f't{n}'
        bs = self.rng.choice(self.visible(h, {'tstruct'}))
        m = self.rng.choice(self.ents[bs]['methods'])
        fns = self.visible(h, {'fn'})
        hosts = {f: s for s in self.visible(h, {'struct'}) for f in self.ents[s]['extras']}  # structs with a same-named extra
        pool = [f for f in fns if f in hosts] if hosts and self.rng.random() < 0.8 else fns
        f = self.rng.choice(pool) if pool and self.rng.random() < 0.7 else None
        if f:
            self.ents[f]['dependent_users'].append(h)
        host = hosts.get(f) if f and self.rng.random() < 0.7 else None  # reached with the call: its extra named f is decided
        marker = f'T {name}(T x) {{ {bs}<T> s(x); return (s.{m}()' + (f' + {f}(x)' if f else '') + (f' + {host}(x).size()' if host else '') + f') % {P}; }}'
        self.body[h].append(f'template<typename T>\n{marker}')
        self.ents[name] = dict(kind='tfn', header=h, bs=bs, m=m, f=f, host=host, marker=marker)

    def files(self):
        out = {T: '#pragma once\n#include <cstdint>\n#include <cstdio>\nusing lng = int64_t;\n'}
        for h in self.headers:
            incs = ''.join(f'#include "../{d}"\n' for d in self.incs[h])
            out[h] = '#pragma once\n#include "../01-Core/01-template.hpp"\n' + incs + '\n' + '\n\n'.join(self.body[h]) + '\n'
        return out

    # model
    def value(self, call, x):
        text, name, how = call
        if how[0] == 'fn':
            return self.fn(name, x)
        if how[0] == 'ovl':
            e = self.ents[name]
            return (x * e['c'] + 7) % P if how[1] else (x * e['a'] + e['b']) % P
        return self.method(name, how[1], x)

    def fn(self, name, x):
        e = self.ents[name]
        return (x * e['a'] + e['b'] + sum(self.value(c, x) for c in e['calls'])) % P

    def method(self, struct, m, x, d=None):
        e = self.ents[struct]
        d = x % P if d is None else d
        df = e['defs'][m]
        total = d * df['a'] + df['b']
        for c in df['calls']:
            total += self.method(struct, c[2][1], x, d) if c[2][0] == 'own' else self.value(c, d)
        return total % P

    def tfn(self, name, x):
        e = self.ents[name]
        return (self.method(e['bs'], e['m'], x) + (self.fn(e['f'], x) if e['f'] else 0) + (x % P if e['host'] else 0)) % P

    def reach(self, roots):
        """(entities, methods {struct: set}) reachable from roots: names, or (struct, method). A dependent call's name also
        reaches a same-named decoy in the include closure of any header holding reached code (instantiation-time lookup),
        a same-named hidden friend of a reached struct (argument-dependent lookup), and a same-named member of a reached
        struct only when a call spelling it lies inside a struct (a class template's method; restructure R5). A root
        struct keeps its extras too."""
        ents, methods, work, deps, inner = set(), {}, list(roots), set(), set()
        for w in roots:  # a root struct is whole even when another root reaches it first
            if not isinstance(w, tuple) and self.ents[w]['kind'] in ('struct', 'tstruct'):
                work += [(w, m) for m in self.ents[w]['methods']]
            if f'decoy_{w}' in self.ents:  # a command-line name keeps every same-named global declaration
                ents.add(f'decoy_{w}')

        def target(c, s):
            return (s, c[2][1]) if c[2][0] == 'own' else (c[1], c[2][1]) if c[2][0] == 'method' else c[1]

        def method(s, m):
            if m not in methods.setdefault(s, set()):
                methods[s].add(m)
                ents.add(s)
                if self.ents[s]['kind'] == 'tstruct':
                    deps.update(c[1] for c in self.ents[s]['defs'][m]['calls'] if c[1])
                    inner.update(c[1] for c in self.ents[s]['defs'][m]['calls'] if c[1])
                work.extend(target(c, s) for c in self.ents[s]['defs'][m]['calls'])
        while work:
            w = work.pop()
            if isinstance(w, tuple):
                method(*w)
            elif w not in ents:
                ents.add(w)
                e = self.ents[w]
                if e['kind'] in ('struct', 'tstruct'):
                    methods.setdefault(w, set())
                work.extend(target(c, None) for c in e.get('calls', ()))
                if e['kind'] == 'tfn':
                    work.append((e['bs'], e['m']))
                    if e['host']:
                        work.append(e['host'])
                    if e['f']:
                        work.append(e['f'])
                        deps.add(e['f'])
        for s in ents:
            for f, (how, _) in self.ents[s].get('extras', {}).items():
                if s in roots or f in (inner if how == 'member' else deps):
                    methods[s].add(f)
        while True:
            seen = set().union(*(self.closure[self.ents[e]['header']] for e in ents))
            new = {f'decoy_{n}' for n in deps if f'decoy_{n}' in self.ents and self.ents[f'decoy_{n}']['header'] in seen} - ents
            if not new:
                return ents, methods
            ents |= new

    def expr(self, root):
        """(C++ expression list, values for x) of a root."""
        if isinstance(root, tuple):
            s, m = root
            return [(f'{s}(x).{m}()', lambda x: self.method(s, m, x))]
        e = self.ents[root]
        if e['kind'] == 'fn':
            return [(f'{root}(x)', lambda x: self.fn(root, x))]
        if e['kind'] == 'ovl':
            return [(f'{root}(x)', lambda x: (x * e['a'] + e['b']) % P), (f'{root}(x, 7)', lambda x: (x * e['c'] + 7) % P)]
        if e['kind'] == 'tfn':
            return [(f'{root}(x)', lambda x: self.tfn(root, x))]
        ty = root if e['kind'] == 'struct' else f'{root}<lng>'
        return [(f'{ty}(x).{m}()', lambda x, m=m: self.method(root, m, x)) for m in e['methods']]


class Stress(Base):
    def test_random_libraries(self):
        if not HAVE_CLANG:
            self.skipTest('SKIP libclang: python3 cannot import clang.cindex')
        cxxs = self.compilers()
        rounds = ROUNDS if MODE == 'stress' else 3 if MODE == 'full' else 1
        xs = [0, 1, 7, 123456, 999999]
        for r in range(rounds):
            lib = Library(random.Random(f'{SEED}:{r}'))
            root = write_tree(self.tmp / f'r{r}', lib.files())
            ix = built(root)
            texts = {h: t.split('\n') for h, t in lib.files().items()}
            names = [n for n, e in lib.ents.items() if e['kind'] != 'decoy']
            picks = [[n] for n in lib.rng.sample(names, min(5, len(names)))]
            structs = [n for n in names if lib.ents[n]['kind'] in ('struct', 'tstruct')]
            if structs:
                s = lib.rng.choice(structs)
                picks.append([(s, lib.rng.choice(lib.ents[s]['methods']))])
            picks.append(lib.rng.sample(names, min(2, len(names))))
            for roots in picks:
                cli = [f'{x[0]}::{x[1]}' if isinstance(x, tuple) else x for x in roots]
                ctx = dict(round=r, roots=cli, fixture=str(root))
                out = G.grab(cli, root, ix)
                lines = stripped(out)
                ents, methods = lib.reach(roots)
                missing, extra = [], []
                for n, e in lib.ents.items():
                    want = n in ents
                    for mk in [e['marker']] + ([e['marker2']] if 'marker2' in e else []):
                        if (mk.strip() in lines) != want:
                            (missing if want else extra).append(mk.strip())
                    for m, mk in [(m, e['defs'][m]['marker']) for m in e.get('methods', ())] + [(f, x[1]) for f, x in e.get('extras', {}).items()]:
                        if (mk in lines) != (m in methods.get(n, ())):
                            (missing if m in methods.get(n, ()) else extra).append(mk)
                self.eq((missing, extra), ([], []), what='reachable kept, unreachable absent', out=out, **ctx)
                self.eq(o_line_problems(G.grab(cli, root, ix, True), texts), [], **ctx)
                exprs = [e for x in roots for e in lib.expr(x)]
                main = 'int main() { lng xs[] = {' + ', '.join(map(str, xs)) + '}; for (lng x : xs) { printf("' + ' '.join(['%lld'] * len(exprs)) + '\\n"' + \
                       ''.join(f', (long long)({c})' for c, _ in exprs) + '); } }\n'
                want = ''.join(' '.join(str(f(x)) for _, f in exprs) + '\n' for x in xs)
                for cxx in cxxs:
                    self.eq(build_run(root.parent, prelude(root) + out + main, cxx), want, cxx=cxx, out=out, **ctx)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--mode', choices=('quick', 'full', 'stress'), default=os.environ.get('CP_TEST_MODE', 'full'))
    parser.add_argument('--seed', type=int, default=int(os.environ.get('CP_TEST_SEED', '42')))
    parser.add_argument('--rounds', type=int, default=8, help='random libraries in stress mode')
    args = parser.parse_args()
    MODE, SEED, ROUNDS = args.mode, args.seed, args.rounds
    suite = unittest.TestSuite()
    for case in (Units, Selection, Render, Resolve, Cli, Tokens, Into, Bundle, Extras, Restructure, LiteHarness, Fallback, Cache, Shared, Harness, HarnessIndex, Repo, Stress):
        suite.addTests(case(n) for n in unittest.defaultTestLoader.getTestCaseNames(case) if MODE != 'quick' or n not in FULL)
    print(f"grab checks: mode={MODE} seed={SEED} rounds={ROUNDS if MODE == 'stress' else 3 if MODE == 'full' else 1} "
          f"CXX={CXX} libclang={'yes' if HAVE_CLANG else 'SKIP'} tests={suite.countTestCases()}", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    ok, tty = result.wasSuccessful(), sys.stdout.isatty()
    print((f'\033[{32 if ok else 31}m' if tty else '') + ('PASS' if ok else 'FAIL') + ('\033[0m' if tty else ''), flush=True)
    raise SystemExit(not ok)
