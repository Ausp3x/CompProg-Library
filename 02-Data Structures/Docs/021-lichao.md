# 021-lichao.hpp — Evidence

Package DS11. Rewrite of the unchanged legacy extraction (`OLD/algorithms.cpp:3935-4116`, `4232-4423`): three Li Chao trees over one function type `F`, each keeping one envelope chosen by `MAX`. The header has no ISA code, reduction or dispatch threshold, so the Contest profile requires no benchmark. Each call asserts its preconditions once.

## Contracts

### Function Type and Envelope

- `F` is copyable and has `T eval(lng x) const`; `T` is ordered by `<` and has `std::numeric_limits`. The default `Line {m, b}` evaluates `m * x + b` in `lng`; it lives in `lichao_detail` and is public as `LiChaoTree<>::Line` and the other trees' `Line`. Calls take an `F` (`addLine({m, b})`). `os << f` writes `m b`, `is >> f` reads them in that order (a line as contest input gives it), and the `debugView` hook (`03-cpp.md`, Printing) records `m` and `b` by name. Floating `T` is compared as computed: the trees return the best computed value, and single crossing must hold for the computed values. Tested types are `lng` lines and parabolas and `double` parabolas; other integer `T` are untested.
- Single crossing: for any two stored functions `f` and `g`, the domain points where `f` is strictly better than `g` form a prefix or a suffix of the domain. Any two lines qualify, and so do parabolas `a (x - p)^2 + c` with a common `a`. Every value at every domain point a function covers is exact (no overflow, no NaN) and strictly between `NONE` and the opposite limit.
- `MAX = false` keeps the lower envelope and `true` the upper one; `better` is strict `<` or `>`. `NONE` is `std::numeric_limits<T>::max()` for min or `lowest()` for max, returned when no stored function covers `x`; it never collides with a value, because values stay strictly inside it.
- Each node keeps the function that is better at its midpoint (the lower midpoint for even length). The loser can win only on one side, which the comparison at the left end decides, and moves down one level. Insertion therefore touches one root path, and every domain point's optimum lies on its root path. Ties keep the stored function.

### LiChaoTree<MAX = False, UNDO = False, F = Line>

- `LiChaoTree(lo, hi)`: the domain is the integers `[lo, hi)`; asserts `lo < hi` and accepts any `lng` bounds, so `x <= LLONG_MAX - 1`. `std::midpoint` never overflows, and a node is a leaf when its midpoint equals its left end, so the depth is at most 64. Nodes are created on demand: `t` holds `{function id, left, right}` per node (an offset into `t`, -1 for none) with the root at 0, and `fs` holds the inserted functions.
- `addLine(f)`: O(log(C)) with C = hi - lo; creates at most one node.
- `addSegment(l, r, f)`: `f` covers `[l, r)` intersected with `[lo, hi)`; an empty intersection stores `f` and changes nothing else. O(log(C)^2) time and O(log(C)) nodes.
- `query(x)`: asserts `lo <= x < hi`; returns the best value at `x` or `NONE`. O(log(C)).
- `merge(o)`: inserts every function stored in a node of `o` at that node's position in `*this`, creating the path, so a function only moves down. Asserts `this != &o` and equal domains; `o` is unchanged. Cost: O(nodes of o) plus one step per level a function moves down, at most log(C) per function over its lifetime. Merging the smaller tree into the larger (`std::swap` the objects first) gives O(N (log(N) + log(C))) over a tree DP of N functions (OI Wiki). Copying node by node keeps trees independent objects (user decision 2026-10-28, against one shared node pool).
- `undo()`: needs `UNDO = true` (`static_assert`). Reverts the latest `addLine`, `addSegment` or `merge` not yet reverted, restoring every node write and removing the nodes and functions it added, in O(writes of that call). Asserts there is a call to revert; under `NDEBUG` it returns. With `UNDO`, each call records its sizes and every node write logs `(slot, old value)`: at most log(C) + 1 pairs per line, O(log(C)^2) per segment and O(nodes of o + moves) per merge.
- Memory: O(n + s log(C)) `int` triples for n calls with s segments, plus the log.
- Printing: `os << t` writes the stored functions `fs` in id order (insertion order, merged functions after their merge), each through `F`'s `<<`, separated by single spaces, nothing when empty, in O(n) time; a segment's function prints without its range, and `F` needs `<<` only when the tree is printed. The `debugView` hook records `functions` (the same list) and then every node from the root in preorder as `out.node(depth, "[l, r)", function id)`, with -1 for a node that keeps none, through `lichao_detail::view`, which `PerLiChaoTree` shares.
- Protected helpers: `node` (appends a node), `set` (a logged node write), `save` (the sizes an `undo` restores), `better`, `descend` (the insertion of one function into a subtree), `segment` (the nodes a segment covers) and `absorb` (the descent of `merge`).

### PerLiChaoTree<MAX = False, F = Line>

- `PerLiChaoTree(lo, hi)`: domain as in `LiChaoTree`; version 0 is empty. `reserve(nodes)` (user decision 2026-10-28) reserves storage for `nodes` nodes, as row 18's persistent trees do, and changes no result.
- `addLine(ver, f)` and `addSegment(ver, l, r, f)` assert `0 <= ver < roots.size()` and return the new version id (`roots.size() - 1`); earlier versions never change. Path copying creates O(log(C)) nodes per line and O(log(C)^2) per segment; an empty segment returns a new id sharing `ver`'s root.
- `query(ver, x)`: asserts a valid version and `lo <= x < hi`. O(log(C)).
- Printing: `os << t` as `LiChaoTree`'s, over the functions of every version: of the two shapes of `03-cpp.md` (Printing) that fit, a container of functions (its functions in id order) and a persistent structure (its newest version), the first is taken, since the versions share one function list and none records which functions it holds; the hook records `functions`, then each version `i` as `out.node(0, "version", i)` followed by its tree one level deeper, nodes shared between versions once per version.
- Protected helpers: `copy` (a new node copying node `v`, or an empty one), `better`, `descend` and `segment` (the path-copying insertions).
- `LiChaoTree::query` and `PerLiChaoTree::query` return the value only; only `LiChaoTreeCompressed` returns a line id (user decision 2026-10-28).

### LiChaoTreeCompressed<MAX = False, UNDO = False, F = Line>

- `LiChaoTreeCompressed(xs)`: sorts and deduplicates the m query points in O(m log(m)). The tree is a perfect binary tree over `sz = bit_ceil(max(m, 1))` leaves, padded with the largest point; functions are evaluated only at real points. An empty point set is allowed and then admits no query.
- `addLine(f)`: O(log(m)). `addSegment(l, r, f)`: `f` covers the points `x` with `l <= x < r`, O(log(m)^2).
- `query(x)`: asserts that `x` is a point. Returns `{value, line id}`, where the id is the index in `fs` (insertion order of the `addLine` and `addSegment` calls not undone) of a function attaining the optimum, the first on the leaf-to-root path; or `{NONE, -1}`.
- `undo()`: as in `LiChaoTree` (no nodes are created); the next insertion reuses the reverted function's id. With `UNDO`, the log holds at most log(m) + 1 pairs per line and O(log(m)^2) per segment.
- The complexity line writes `k` for the functions and `m` for the constructor's points, since the member `n` is the number of distinct points.
- Printing: `os << t` as `LiChaoTree`'s, in O(k) time for k functions. The hook records `points` (the n distinct points ascending), `functions`, then the heap nodes in preorder as `out.node(depth, "[l, r)", function id)` over point indices, `r` clipped to `n` and nodes wholly past the last point left out.
- Protected helpers: `set`, `better`, `descend`, `segment` and `index` (the position of `x` among the points), as in `LiChaoTree` over heap indices, and `viewNodes` (the hook's preorder over the nodes).

### LiChaoTreeLite<T, MAX = False, UNDO = False>

- Lite form of `LiChaoTree` (`021-lichao_lite.hpp`, `03-cpp.md`, Lite Forms), 87 grab lines. It keeps the same algorithm, node layout, tie rule and bounds over lines only: `T` (no default) is the type of `m`, `b`, `x`, `lo` and `hi`, an integer type for which `std::midpoint` and `std::numeric_limits` work (tested: `lng`), and every `m * x + b` at a covered point is exact in `T` and strictly between the limits. `NONE` is as in `LiChaoTree`.
- Keeps `addLine(m, b)`, `addSegment(l, r, m, b)`, `merge(o)`, `undo()` (under `UNDO`) and `query(x)`, with the results of `LiChaoTree<MAX, UNDO>` for the same calls. The fields `fs` (the lines as `{m, b}` pairs in id order), `t`, `his` and `saves` mean what they mean there.
- Asserts the domain `lo < hi`, `lo <= x < hi` in `query`, `this != &o` and equal domains in `merge` (a self-merge would read `o.t` while it reallocates), and a call left to revert in `undo`. It drops the `static_assert` on `undo` without `UNDO` (the empty `saves` assertion then fires) and the `NDEBUG` return of an empty `undo`.
- Leaves out `Line` with `eval`, `<<` and `>>` and the function type `F`: the form takes `m` and `b` directly, so parabolas and other single-crossing functions need the full type; `<<`, since the form keeps the `debugView` hook (`03-cpp.md`, Printing).
- Printing: the hook records `functions` as strings `m b`, the text a full type's `Line` prints with `<<`, and the nodes in preorder through a recursive lambda, so the tester's recorder, which writes a value through its `<<`, shows the same contents as the same text. A recorder that marks strings (debug quotes them, `01-Core/02-debug.hpp`) shows each function in quotes, where the full type's `Line` goes through its own hook.

### PerLiChaoTreeLite<T, MAX = False>

- Lite form of `PerLiChaoTree`, 69 grab lines, over lines with `T` as in `LiChaoTreeLite`. Keeps `reserve(nodes)`, `addLine(ver, m, b)`, `addSegment(ver, l, r, m, b)` (each returning the new version id) and `query(ver, x)`, every row operation but `<<`, with the full type's path copying, bounds and results.
- Asserts the domain, a valid version in each update and query, and `lo <= x < hi`.
- Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records the functions and every version's tree as the full type's does.

### LiChaoTreeCompressedLite<T, MAX = False, UNDO = False>

- Lite form of `LiChaoTreeCompressed`, 78 grab lines, over lines with `T` the type of `m`, `b` and the points. Keeps the constructor from the points, `addLine(m, b)`, `addSegment(l, r, m, b)`, `undo()` (under `UNDO`) and `query(x)` returning `{value, line id}` or `{NONE, -1}`, every row operation but `<<`, with the full type's heap layout, ids and bounds.
- Asserts in `query` that `x` is a point (`p < n` keeps the leaf in bounds) and in `undo` a call to revert; drops the `static_assert` and the `NDEBUG` return as `LiChaoTreeLite`.
- Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records `points`, `functions` and the clipped heap nodes as the full type's does.

### Violated Preconditions

Under `NDEBUG`, termination still holds. With `lo >= hi` every segment is empty, and insertions stop where the midpoint reaches the left end; the range halves or is already degenerate at each level, so every path stays within 64 levels and each `addLine` creates at most one node (path copying one per level). A query outside the domain walks one root path and returns a meaningless value. A bad version id reads `roots` out of range. A compressed query at a non-point walks from the leaf of the next larger point and evaluates `F` at `x` (a meaningless value); above the last point it starts from leaf `m`, which is out of range when `m` is a power of two, as with `vector::operator[]`. Overflowing or NaN values break the comparisons, not termination.

### Legacy Mapping

| Legacy | Replacement |
|---|---|
| `LiChaoTree(Mn_x, Mx_x)` over the closed `[Mn_x, Mx_x]`, 2.5M-node reserve | `LiChaoTree<MAX>(lo, hi + 1)`; nodes grow on demand |
| `addLine(m, b)` (updated both envelopes) | `addLine({m, b})` on a `LiChaoTree<false>` and a `LiChaoTree<true>` |
| `addSegm(l, r, m, b)` (closed; ignored unless `mn_x <= l <= r <= mx_x`) | `addSegment(l, r + 1, {m, b})` (clipped to the domain) |
| `maxQuery(x)`, `minQuery(x)` (±`INF64` outside the domain or when empty) | `LiChaoTree<true>::query(x)`, `LiChaoTree<false>::query(x)` (asserted domain, `NONE` when empty) |
| `PerLiChaoTree` `addLine(ver, m, b)`, `addSegm(ver, l, r, m, b)`, `maxQuery(ver, x)`, `minQuery(ver, x)`, 10M-node reserve | `PerLiChaoTree<MAX>` `addLine(ver, {m, b})`, `addSegment(ver, l, r + 1, {m, b})`, `query(ver, x)` |
| `OLD/[1] algorithms.cpp:661-691` `LiChaoTree` (complex-number hull skeleton without queries; was `97-Legacy/04-lichao_older.cpp`) | Not adopted: an unfinished monotone hull; `MonotoneCHT` (row 22) is the finished structure |
| `OLD/Team Notebook/src/geometry/lichaotree.cpp` (notebook copy of the legacy `LiChaoTree`) | As the `LiChaoTree` rows above |
| Planned row names `queryWitness`, `addSegm` | `LiChaoTreeCompressed::query` returning `{value, line id}` (user decision 2026-10-28: `query` was the value field of the witness form); `maxQuery`/`minQuery` → `query` under `MAX` (user decision 2026-10-28); `addSegment` |

Catalog aliases: `chmin_line`, `update`, `add` → `addLine`; `get`, `get_val`, `getmin`, `operator()` → `query`; ei1333 `persistent-dynamic-li-chao-tree`, maspypy `PERSISTENT` flag → `PerLiChaoTree`; Nyaan `li-chao-tree-abstruct`, maspypy `FUNC` → the `F` parameter; Library Checker `line_add_get_min`, `segment_add_get_min` → `LiChaoTree` or `LiChaoTreeCompressed` (half-open segments).

Search aliases (SUP24, grab --find): 斜率优化, 李超线段树, 李超树, 李超树合并, 可持久化李超树, 插入线段求最值, 一次函数最值.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `LiChaoTree::undo`: reverts the last `addLine`, `addSegment` or `merge`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeCompressed::undo`: reverts the last `addLine` or `addSegment`, over point indices.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeLite::undo`: as `LiChaoTree::undo`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeCompressedLite::undo`: as `LiChaoTreeCompressed::undo`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/021-lichao_tester.cpp`, entry `021-lichao_tester.py` (driver `_00_contest_runner.py`; three builds; 33 assertion probes, 13 of them on the Lite forms). Function types: lines, integer parabolas `a (x - p)^2 + c` with one `a` per tree, and double parabolas `0.5 (x - p)^2 + c` compared exactly against the same doubles. Every generated function is checked in `__int128` against the value domain, so the `-DNDEBUG` build stays inside the contract. Quick mode runs 40 steps, 2 tiny rounds and n = 2000 at scale.

| Operation | Group | Oracle |
|---|---|---|
| `Line::eval` | `edges` (fixed and 1000 random) | `__int128` |
| `LiChaoTree` `addLine`, `addSegment` (clipped, empty, outside), `query`, `merge`, `undo`; both `MAX`, `UNDO` on and off | `treeRandom` (300 steps per tree in full, 1000 in stress; every x of tiny and singleton domains, sampled x on Library Checker and full-`lng` domains including `LLONG_MIN`, `LLONG_MAX - 1`), `mergeChain` (small-to-large with `std::swap`, merges of empty and segment trees, merge then undo), `largeDense`, `largeSparse` (n = 2 * 10^5 full, 4 * 10^5 stress) | Brute force over the stored function list (union after merges, truncated after undo); a dense envelope array at scale |
| `PerLiChaoTree` `addLine(ver)`, `addSegment(ver)`, `query(ver)`, returned ids, `reserve` | `perRandom` (branches from random older versions; `reserve` before updates and on a quarter of the steps, capacity at least 3 * nodes and existing nodes unchanged), `edges`, `largePer` (10^5 full, 2 * 10^5 stress; `reserve(40 n)` then no reallocation) | Parent chain of function lists per version; answers recorded at creation re-checked at the end (old versions unchanged) |
| `LiChaoTreeCompressed` constructor (unsorted, duplicates, empty), `addLine`, `addSegment` (half-open in x, between and outside points), `query` (value and id), `undo` (id reuse) | `compressedRandom`, `edges`, `largeCompressed` (n = 2 * 10^5; 5000 in the checked build, where `_GLIBCXX_DEBUG` makes `lower_bound` linear) | Brute value; the id must be a live stored function covering `x` that attains it, or `{NONE, -1}` |
| `Line` `<<`, `>>`, `debugView`; each tree's `<<` and `debugView` | `printing` | Literal text: a line read and written, each tree empty, a `LiChaoTree` with a line moved down a level and a segment two levels deep, a version branch, a compressed tree with a segment and a node clipped to the points |
| `LiChaoTreeLite` `addLine`, `addSegment`, `merge`, `undo`, `query`; `PerLiChaoTreeLite` `reserve`, `addLine(ver)`, `addSegment(ver)`, `query(ver)`; `LiChaoTreeCompressedLite` constructor, `addLine`, `addSegment`, `undo`, `query`; both `MAX`, `UNDO` on and off; each form's `debugView` and the absence of `<<` | `lite`: the full types' `treeRandom`, `mergeChain`, `perRandom`, `compressedRandom` on every line scene, `largeDense`, `largeSparse`, `largePer`, `largeCompressed`, the fixed cases of `edges` (`structures`) and `printing` (`views`), each templated over the type | As for the full types; the printing literals are the full types' |
| Preconditions | `invalid` | `lo >= hi` (both trees), queries below and above the domain, merge across domains and with itself, undo on an empty history (both `UNDO` trees) and on an exhausted one (both), bad versions in `addLine`, `addSegment`, `query`, compressed query at a non-point; for the Lite forms each assertion they keep (`lite-*`: inverted and empty domains, query below and above, merge across domains and with itself, exhausted and empty undo, bad versions in `addLine`, `addSegment` and `query`, compressed query at a non-point and above the points) |

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 1200 MB; optimized 0.1 + 6.0 s, checked 42.4 + 18.1 s, ASan-UBSan 54.1 + 52.3 s; MEMORY peak 1776 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 1208 MB; optimized 0.3 + 12.3 s, checked 92.3 + 26.8 s, ASan-UBSan 113.0 + 105.8 s; MEMORY peak 1739 MB |
| `01-run.py --mode quick` | Optimized 77.4 + 0.3 s, checked 49.0 + 4.5 s; MEMORY peak 1195 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 1202 MB; optimized 0.1 + 11.8 s, checked 28.0 + 21.6 s, ASan-UBSan 31.1 + 81.2 s; MEMORY peak 1050 MB |

Latest per-header run 2026-10-28 on the same machine with CPython 3.14.8, in the optimized, checked and ASan/UBSan builds:

| Command (2026-10-28) | Result |
|---|---|
| `021-lichao_tester.py --mode quick` | PASS, 2 configurations, 165,117 checks per configuration, 20 assertion probes, MEMORY peak 725 MB |
| `021-lichao_tester.py --mode full --seed 20261028` (GCC 16.2.1) | PASS, 3 configurations, 4,643,818 checks per configuration, 20 assertion probes, MEMORY peak 889 MB |
| `CXX=g++-14 021-lichao_tester.py --mode full --seed 20261028` (GCC 14.4.1, floor) | PASS, 3 configurations, 4,643,818 checks per configuration, 20 assertion probes, MEMORY peak 857 MB |
| `021-lichao_tester.py --mode stress --seed 7` | PASS, 3 configurations, 18,429,975 checks per configuration, 20 assertion probes, MEMORY peak 888 MB |
| `02-integration.py` | PASS, 178 standalone and aggregate headers, multi-TU, workspace; MEMORY peak 1592 MB (cap 8192 MB) |
| `03-consistency.py`, `plan.py check` | No errors |

```bash
python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode quick
python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 20261028
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 20261028
python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (3 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 2115 MB) and g++-14 (peak 2137 MB), one stress round (peak 1067 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 a printing test of a tree over an odd range was added, which kills the Lite mutant 322 (the arguments of `midpoint` swapped), and the full runs, the stress round and extraction `testers` were rerun with it and passed.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the Lite forms keep the empty-history guard of `undo`, the memory bound of `PerLiChaoTree` and its Lite form names the `UNDO = false` case, four items under Internals name the guards, the Lite printing claim is narrowed to the tester's recorder, since debug quotes strings, and the evidence gives the reason `PerLiChaoTree` prints every function rather than its newest version. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. A second run (`07-checks.py --only`, the same day) resampled from master the mutation records that named an earlier text differing only in comments or layout, since `04-mutation.py check` takes only the current text; the lines above are its. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `ecf356a716d7`; `05-testing.md`, Coverage), the stage `021-lichao coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 200 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 74 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 69, 87, 95, 104, 171, 176, 184, 191, 275 and 284, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 128, 307: the constant condition of `while (true)`, which the compiler decides.

Coverage run (2026-12-21, lite blob `3ecd4ea9cfc4`; `05-testing.md`, Coverage), the stage `021-lichao coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 193 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 84 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 20, 32, 37, 46, 117, 122, 129, 136, 221 and 230, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 75, 261: the constant condition of `while (true)`, which the compiler decides.

Mutation sample (2026-12-21, lite blob `3ecd4ea9cfc4`): 48 of 50 killed; equivalent: 1044 `c <= 1` in `absorb`: c is 1 or 2; 1203 `p != n` in the assertion of `LiChaoTreeCompressedLite::query`: `index` returns a position in [0, n], so p != n and p < n agree
Mutation sample (2026-12-21, header blob `ecf356a716d7`): 49 of 50 killed; equivalent: 317 `if constexpr (true)` in `LiChaoTreeCompressed::set`: without UNDO no save is recorded, so `undo` never reads the extra `his` entries, and only memory grows

## Sources

| Source | Actual reading and use |
|---|---|
| OI Wiki *李超线段树*; cp-algorithms *Convex hull trick and Li Chao tree* | Midpoint invariant, segment insertion in O(log^2), Li Chao merge and its depth argument. |
| Nyaan `li-chao-tree-abstruct`; maspypy `dynamic_lichao`; ei1333 `li-chao-tree`, `dynamic-li-chao-tree`; suisen, tko919, hitonanode Li Chao trees | Operation catalog, generic function types, persistence, compressed query points, segment conventions. |

Fetched 2026-10-28 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-28-ds11-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions) (user decision 2026-10-28): real x coordinates, line deletion, node-pool reset. Minimum over an x-range and lazy-tag extended trees are planned Esoteric row 74 (`ExtendedLiChaoTree`).
- `merge` copies `o` node by node, because trees own separate node arrays. Merging a large accumulated tree into each new small one costs Θ(N^2) node copies, so callers merge the smaller tree into the larger. OI Wiki's pointer-sharing merge is O(N log(C)) in any order but needs one node pool for all trees.
- `LiChaoTree` and `LiChaoTreeCompressed` stay separate: an integer range versus a known point set (`duplicates.md`, Recorded Decisions, Keeps).

## History

- 2026-10-28: DS11 rewrite; the independent review's 3 findings were fixed (degenerate-domain leaf test `md == l`, lowercase constructor parameters, the merge cost note); full (seed 20261028) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-28: `/finish` DS11: `PerLiChaoTree::reserve`, the same-line tie rule and the kept small-to-large merge (user decisions), a compressed exhausted-undo probe, documentation and citation fixes; quick, full on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
