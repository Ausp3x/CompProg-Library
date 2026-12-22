# 021-lichao.hpp — Evidence

Package DS11. Rewrite of the unchanged legacy extraction (`OLD/algorithms.cpp:3935-4116`, `4232-4423`): three Li Chao trees over one function type `F`, each keeping one envelope chosen by `MAX`. The header has no ISA code, reduction or dispatch threshold, so the Contest profile requires no benchmark. Each call asserts its preconditions once.

## Contracts

### Function Type and Envelope

- `F` is copyable and has `T eval(lng x) const`; `T` is ordered by `<` and has `std::numeric_limits`. Coordinates (`x`, `lo`, `hi`, the compressed points) are `lng` whatever `T` is (user decision 2026-12-21). The default `Line<T = lng> {m, b}` holds `m` and `b` in `T` and evaluates `m * T(x) + b`; it lives in `lichao_detail` and is public as each tree's `Line`, which is `Line<T>` for the tree's value type `T` (`LiChaoTree<>::Line` is `Line<lng>`). A tree of real slopes takes `F = lichao_detail::Line<double>` or `Line<long double>` (Floating Values). Calls take an `F` (`addLine({m, b})`). `os << f` writes `m b`, `is >> f` reads them in that order (a line as contest input gives it), and the `debugView` hook (`03-cpp.md`, Printing) records `m` and `b` by name. Tested types are `lng` lines and parabolas, `double` and `long double` lines, and `double` parabolas; other integer `T` are untested.
- Single crossing: for any two stored functions `f` and `g`, the domain points where `f` is strictly better than `g` form a prefix or a suffix of the domain. Any two lines qualify, and so do parabolas `a (x - p)^2 + c` with a common `a` (Parabola Reduction). Every value at every domain point a function covers is finite, exact for integer `T` (no overflow), and strictly between `NONE` and the opposite limit.
- `MAX = false` keeps the lower envelope and `true` the upper one; `better` is strict `<` or `>`. `NONE` is `std::numeric_limits<T>::max()` for min or `lowest()` for max, returned when no stored function covers `x`; it never collides with a value, because values stay strictly inside it.
- Each node keeps the function that is better at its midpoint (`std::midpoint(l, r)`, the upper of the two middle points for even length). The loser can win only on one side, which the comparison at the left end decides, and moves down one level. Insertion therefore touches one root path, and every domain point's optimum lies on its root path. Ties keep the stored function in `LiChaoTree` and `PerLiChaoTree`; `LiChaoTreeCompressed` compares in the total order (value, then smaller id) instead (Smallest Id).

### Smallest Id

`LiChaoTreeCompressed::query` and its Lite form return the smallest id among the functions covering `x` that attain the optimum (Luogu P4097, which asks for that id; user decision 2026-12-21). Both `better` and `query` compare in the total order (value, then smaller id). Under single crossing the points where `f` comes first in that order are again a prefix or a suffix: they are the points where `f` is strictly better, together with the points of a tie when `f` has the smaller id, and those ties lie between `f`'s strictly better points and `g`'s. So the Li Chao invariant holds for that order, and the first function in it along the root path of `x` is the first among all functions covering `x`. With floating `T` the order compares computed values, so the id is the smallest among the functions on the root path whose computed values equal the answer.

### Floating Values

- With floating `T` (a `Line<double>` or `Line<long double>` tree, a Lite form over `double` or `long double`, or any `F` returning one) the trees compare computed values. Domain: every `m` and `b` finite and no `m * x + b` overflowing `T` at a point the function covers; `x` is converted to `T`, which rounds beyond 2^53 for `double`. Tie rule: `better` is strict on the computed values, so of two equal computed values the stored function stays (in the compressed tree the smaller id, Smallest Id), and `query` returns the computed value of a stored function covering `x` (with its id in the compressed tree), the best computed value on the root path.
- Rounding can break single crossing near a crossing, so a function may move down the wrong side of a node. The answer is still within `((2 + 4 R) L + 1) E` of the exact optimum. Here E bounds the rounding error of one evaluation (about 1.5 eps (abs(m x) + abs(b)) at most, eps of `T`, for the largest such value over the stored functions and the coordinates), L is the number of levels (at most bit_width(C) + 1, or bit_width(bit_ceil(m)) + 1 in the compressed tree), and R is 1 for `LiChaoTree` and `PerLiChaoTree` and, for `LiChaoTreeCompressed`, the largest (xs[r - 1] - xs[md]) / (xs[md] - xs[l]) over its nodes [l, r) with md the node's middle point (1 for equally spaced points, large for clustered ones).
- Argument: a function f leaves a node to the side away from `x` only when it is computed better than the function g continuing toward `x` at the left end l and computed worse at the middle md. So the exact f - g is below 2 E at l and at least -2 E at md; being linear, it is at least -2 E on [l, md] and at least -(2 + 4 R) E on the right part, where (x - md) / (md - l) <= R (for the integer range, x <= r - 1 and md - l = floor((r - l) / 2) give R = 1). Later losers at the same node compare through the same computed values, so the loss at a node does not add up, and following the optimum down the root path of `x` loses at most that much per level; the returned computed value lies within E of its exact value. The argument takes each function's computed value at a point to be the same at every evaluation, as without contraction; the tester's `native` build, where GCC may contract `m * T(x) + b` to a fused multiply-add, checks the bound there too.
- Integer `T` keeps exact results.

### LiChaoTree<MAX = False, UNDO = False, F = Line>

- `LiChaoTree(lo, hi)`: the domain is the integers `[lo, hi)`; asserts `lo < hi` and accepts any `lng` bounds, so `x <= LLONG_MAX - 1`. `std::midpoint` never overflows, and a node is a leaf when its midpoint equals its left end, so the depth is at most 64. Nodes are created on demand: `t` holds `{function id, left, right}` per node (an offset into `t`, -1 for none) with the root at 0, and `fs` holds the inserted functions.
- `addLine(f)`: O(log(C)) with C = hi - lo; creates at most one node.
- `addSegment(l, r, f)`: `f` covers `[l, r)` intersected with `[lo, hi)`; an empty intersection stores `f` and changes nothing else. O(log(C)^2) time and O(log(C)) nodes.
- `query(x)`: asserts `lo <= x < hi`; returns the best value at `x` or `NONE`. O(log(C)).
- `addParabola(a, p, c)` and `queryParabola(a, x)` exist for `F = Line` only (`requires`): the first adds a (x - p)^2 + c as the line `{-2 a p, a p^2 + c}`, the second returns `query(x) + a x^2`, or `NONE` when `query` does (Parabola Reduction). Every parabola of a tree shares one `a`, the one passed to `queryParabola`.
- `merge(o)`: inserts every function stored in a node of `o` at that node's position in `*this`, creating the path, so a function only moves down. Asserts `this != &o` and equal domains; `o` is unchanged. Cost: O(nodes of o) plus one step per level a function moves down, at most log(C) per function over its lifetime. Merging the smaller tree into the larger (`std::swap` the objects first) gives O(N (log(N) + log(C))) over a tree DP of N functions (OI Wiki). Copying node by node keeps trees independent objects (user decision 2026-10-28, against one shared node pool). Trees own separate node arrays, so `merge` copies `o` node by node: merging a large accumulated tree into each new small one costs Θ(N^2) node copies, and callers merge the smaller tree into the larger. OI Wiki's pointer-sharing merge is O(N log(C)) in any order but needs one node pool for all trees.
- `undo()`: needs `UNDO = true` (`static_assert`). Reverts the latest `addLine`, `addSegment` or `merge` not yet reverted, restoring every node write and removing the nodes and functions it added, in O(writes of that call). Asserts there is a call to revert; under `NDEBUG` it returns. With `UNDO`, each call records its sizes and every node write logs `(slot, old value)`: at most log(C) + 1 pairs per line, O(log(C)^2) per segment and O(nodes of o + moves) per merge.
- Memory: O(n + s log(C)) `int` triples for n calls with s segments, plus the log.
- Printing: `os << t` writes the stored functions `fs` in id order (insertion order, merged functions after their merge), each through `F`'s `<<`, separated by single spaces, nothing when empty, in O(n) time; a segment's function prints without its range, and `F` needs `<<` only when the tree is printed. The `debugView` hook records `functions` (the same list) and then every node from the root in preorder as `out.node(depth, "[l, r)", function id)`, with -1 for a node that keeps none, through `lichao_detail::view`, which `PerLiChaoTree` shares.
- Protected helpers: `newNode` (appends a node), `set` (a logged node write), `save` (the sizes an `undo` restores), `better`, `descend` (the insertion of one function into a subtree), `segment` (the nodes a segment covers) and `absorb` (the descent of `merge`).

### PerLiChaoTree<MAX = False, F = Line>

- `PerLiChaoTree(lo, hi)`: domain as in `LiChaoTree`; version 0 is empty. `reserve(nodes)` (user decision 2026-10-28) reserves storage for `nodes` nodes, as row 18's persistent trees do, and changes no result.
- `addLine(ver, f)` and `addSegment(ver, l, r, f)` assert `0 <= ver < roots.size()` and return the new version id (`roots.size() - 1`); earlier versions never change. Path copying creates O(log(C)) nodes per line and O(log(C)^2) per segment; an empty segment returns a new id sharing `ver`'s root.
- `query(ver, x)`: asserts a valid version and `lo <= x < hi`. O(log(C)).
- `addParabola(ver, a, p, c)` (returning the new version id) and `queryParabola(ver, a, x)`, for `F = Line` only, as in `LiChaoTree`.
- Printing: `os << t` as `LiChaoTree`'s, over the functions of every version: of the two shapes of `03-cpp.md` (Printing) that fit, a container of functions (its functions in id order) and a persistent structure (its newest version), the first is taken, since the versions share one function list and none records which functions it holds; the hook records `functions`, then each version `i` as `out.node(0, "version", i)` followed by its tree one level deeper, nodes shared between versions once per version.
- Protected helpers: `copy` (a new node copying node `v`, or an empty one), `better`, `descend` and `segment` (the path-copying insertions).
- `LiChaoTree::query` and `PerLiChaoTree::query` return the value only; only `LiChaoTreeCompressed` returns a line id (user decision 2026-10-28).

### LiChaoTreeCompressed<MAX = False, UNDO = False, F = Line>

- Kept beside `LiChaoTree` for its other domain, a known point set instead of an integer range (`03-cpp.md`, One API per Operation; `duplicates.md`, Recorded Decisions, Keeps).
- `LiChaoTreeCompressed(xs)`: sorts and deduplicates the m query points in O(m log(m)). The tree is a perfect binary tree over `sz = bit_ceil(max(m, 1))` leaves, padded with the largest point; functions are evaluated only at real points. An empty point set is allowed and then admits no query.
- `addLine(f)`: O(log(m)). `addSegment(l, r, f)`: `f` covers the points `x` with `l <= x < r`, O(log(m)^2).
- `query(x)`: asserts that `x` is a point. Returns `{value, line id}`, where the id is the index in `fs` (insertion order of the `addLine` and `addSegment` calls not undone) of the function attaining the optimum with the smallest id among those covering `x` (Smallest Id); or `{NONE, -1}`.
- `addParabola(a, p, c)` and `queryParabola(a, x)`, for `F = Line` only, as in `LiChaoTree`; `queryParabola` returns `{query(x).first + a x^2, id}`, or `{NONE, -1}`, the id being the smallest one attaining the optimum, since adding a x^2 keeps the order at `x`.
- `undo()`: as in `LiChaoTree` (no nodes are created); the next insertion reuses the reverted function's id. With `UNDO`, the log holds at most log(m) + 1 pairs per line and O(log(m)^2) per segment.
- The complexity line writes `k` for the functions and `m` for the constructor's points, since the member `n` is the number of distinct points.
- Printing: `os << t` as `LiChaoTree`'s, in O(k) time for k functions. The hook records `points` (the n distinct points ascending), `functions`, then the heap nodes in preorder as `out.node(depth, "[l, r)", function id)` over point indices, `r` clipped to `n` and nodes wholly past the last point left out.
- Protected helpers: `set`, `better`, `descend`, `segment` and `index` (the position of `x` among the points), as in `LiChaoTree` over heap indices, and `viewNodes` (the hook's preorder over the nodes).

### LiChaoTreeLite<T, MAX = False, UNDO = False>

- Lite form of `LiChaoTree` (`021-lichao_lite.hpp`, `03-cpp.md`, Lite Forms), 88 grab lines. It keeps the same algorithm, node layout, tie rule and bounds over lines only: `T` (no default) is the type of `m`, `b` and the results, an integer or floating type with `std::numeric_limits` (tested: `lng`, `double`, `long double`), while `x`, `lo` and `hi` are `lng` as in the full type (user decision 2026-12-21); every `m * x + b` at a covered point is finite, exact for integer `T`, and strictly between the limits, and floating `T` follows Floating Values. `NONE` is as in `LiChaoTree`.
- Keeps `addLine(m, b)`, `addParabola(a, p, c)`, `addSegment(l, r, m, b)`, `merge(o)`, `undo()` (under `UNDO`), `query(x)` and `queryParabola(a, x)`, with the results of `LiChaoTree<MAX, UNDO>` for the same calls. Grab prints it in 88 lines, at the cap: `set` stands on one line to make room for the parabola wrappers (user decision 2026-12-21: the wrappers go into the Lite forms where they fit). The fields `fs` (the lines as `{m, b}` pairs in id order), `t`, `his` and `saves` mean what they mean there.
- Asserts the domain `lo < hi`, `lo <= x < hi` in `query`, `this != &o` and equal domains in `merge` (a self-merge would read `o.t` while it reallocates), and a call left to revert in `undo`. It drops the `static_assert` on `undo` without `UNDO` (the empty `saves` assertion then fires) and the `NDEBUG` return of an empty `undo`.
- Leaves out `Line` with `eval`, `<<` and `>>` and the function type `F`: the form takes `m` and `b` directly, so parabolas with different `a` and other single-crossing functions need the full type (parabolas sharing one `a` go through the wrappers); `<<`, since the form keeps the `debugView` hook (`03-cpp.md`, Printing).
- Printing: the hook records `functions` as strings `m b` written through a stream, the text a full type's `Line` prints with `<<` (floating values included), and the nodes in preorder through a recursive lambda, so the tester's recorder, which writes a value through its `<<`, shows the same contents as the same text. A recorder that marks strings (debug quotes them, `01-Core/02-debug.hpp`) shows each function in quotes, where the full type's `Line` goes through its own hook.

### PerLiChaoTreeLite<T, MAX = False>

- Lite form of `PerLiChaoTree`, 72 grab lines, over lines with `T` and the `lng` coordinates as in `LiChaoTreeLite`. Keeps `reserve(nodes)`, `addLine(ver, m, b)`, `addParabola(ver, a, p, c)`, `addSegment(ver, l, r, m, b)` (each returning the new version id), `query(ver, x)` and `queryParabola(ver, a, x)`, every row operation but `<<`, with the full type's path copying, bounds and results.
- Asserts the domain, a valid version in each update and query, and `lo <= x < hi`.
- Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records the functions and every version's tree as the full type's does.

### LiChaoTreeCompressedLite<T, MAX = False, UNDO = False>

- Lite form of `LiChaoTreeCompressed`, 86 grab lines, over lines with `T` the type of `m`, `b` and the results as in `LiChaoTreeLite`, and the points `lng`. Keeps the constructor from the points, `addLine(m, b)`, `addParabola(a, p, c)`, `addSegment(l, r, m, b)`, `undo()` (under `UNDO`), `query(x)` returning `{value, smallest line id}` or `{NONE, -1}` and `queryParabola(a, x)`, every row operation but `<<`, with the full type's heap layout, ids, tie order and bounds.
- Asserts in `query` that `x` is a point (`p < n` keeps the leaf in bounds) and in `undo` a call to revert; drops the `static_assert` and the `NDEBUG` return as `LiChaoTreeLite`.
- Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records `points`, `functions` and the clipped heap nodes as the full type's does.

### Parabola Reduction

Parabolas a (x - p)^2 + c that share one a are lines plus a common term: a (x - p)^2 + c = (-2 a p) x + (a p^2 + c) + a x^2, and a x^2 is the same for every function at a given x. So a tree of the lines {-2 a p, a p^2 + c} answers the minimum or maximum of the parabolas at x as `query(x) + a * x * x` (unless `query` returns `NONE`), for a of either sign and a = 0, and the same holds for every convex hull trick (`MonotoneCHT` and `LineContainer` of row 22 too); it lets a Lite form, which takes lines only, serve parabolas (user decision 2026-12-21). Domain: -2 a p, a p^2 + c, every m x + b and the final sum exact in `T`; `lichao_detail::plusSquare` (and the Lite forms' `W`) computes a p^2 + c and the sum y + a x^2 in `lll` for integer `T`, so a p^2 and a x^2 alone may exceed `T`. The tester's `parabolaReduction` checks it for `LiChaoTree` and `LiChaoTreeLite`, both `MAX` values, with a negative, zero and positive a. The wrappers `addParabola` and `queryParabola` (user decision 2026-12-21, after hitonanode's `add_convex_parabola` and `parabola_lower_bound`) write the reduction once in every tree over lines and every Lite form, and in row 22's structures.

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

Catalog aliases: `chmin_line`, `update`, `add` → `addLine`; `get`, `get_val`, `getmin`, `operator()` → `query`; ei1333 `persistent-dynamic-li-chao-tree`, maspypy `PERSISTENT` flag → `PerLiChaoTree`; Nyaan `li-chao-tree-abstruct`, maspypy `FUNC` → the `F` parameter; Library Checker `line_add_get_min`, `segment_add_get_min` → `LiChaoTree` or `LiChaoTreeCompressed` (half-open segments); to-omer `OfflineLiChaoTree` (query points known in advance) → `LiChaoTreeCompressed`; hitonanode `add_convex_parabola`, `parabola_lower_bound` → `addParabola`, `queryParabola`.

Search aliases (SUP24, grab --find): 斜率优化, 李超线段树, 李超树, 李超树合并, 可持久化李超树, 插入线段求最值, 一次函数最值; Li Chao tree, slope optimization.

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

Tester `96-Local Testing/02-Data Structures/021-lichao_tester.cpp`, entry `021-lichao_tester.py` (driver `_00_contest_runner.py`; three builds, and outside quick mode a fourth, `native`, built with `-march=native` for floating-point contraction; 38 assertion probes, 16 of them on the Lite forms). Function types: lines, integer parabolas `a (x - p)^2 + c` with one `a` per tree, double parabolas `0.5 (x - p)^2 + c` compared exactly against the same doubles, and `double` and `long double` lines (`floats`: half of them through three shared points with `b` moved by up to three ulps, so computed comparisons near a crossing round either way, the rest of every scale, on tiny, Library Checker and ±2^62 domains), each answer checked against the exact optimum in `_Float128` within the bound of Floating Values (`expect`, with R computed from the compressed tree's points). Every generated function is checked in `__int128` or `_Float128` against the value domain, so the `-DNDEBUG` build stays inside the contract. Quick mode runs 40 steps, 2 tiny rounds and n = 2000 at scale.

| Operation | Group | Oracle |
|---|---|---|
| `Line::eval` | `edges` (fixed and 1000 random; `double` and `long double` values; each tree's `Line` follows its value type) | `__int128`; exact binary fractions |
| Floating values (Floating Values): every tree, full and Lite, both `MAX`, `UNDO` on and off, segments, merge, undo, versions and compressed ids | `floats` scenes through `treeRandom`, `mergeChain`, `perRandom`, `compressedRandom` (full in `suites`, Lite in `lite`) | Exact optimum in `_Float128` within ((2 + 4 R) L + 1) E; a compressed id's exact value within E of the answer; a version's answers unchanged at the end |
| Parabola Reduction | `parabolaReduction` (`LiChaoTree`, `LiChaoTreeLite`; both `MAX`; a negative, zero, positive; lines and segments; every x after each insertion) | Brute force over the parabolas in `__int128` |
| `addParabola`, `queryParabola` of all six trees (versions for both persistent ones) | `parabolaWrappers` (both `MAX`; a negative, zero, positive; p and c from a small range, so ties are frequent; every x after each insertion, every older version again at the end, empty trees and version 0); `parabolaWide` (a = ±1 with a p^2 or a x^2 alone past `lng`, p up to ±3.053e9 or x up to ±3.2e9, every line and answer in `lng`; 24 points of `[-X, X)` after each insertion) | Brute force over the parabolas in `__int128`; for the compressed trees the smallest attaining id |
| `LiChaoTree` `addLine`, `addSegment` (clipped, empty, outside), `query`, `merge`, `undo`; both `MAX`, `UNDO` on and off | `treeRandom` (300 steps per tree in full, 1000 in stress; every x of tiny and singleton domains, sampled x on Library Checker and full-`lng` domains including `LLONG_MIN`, `LLONG_MAX - 1`), `mergeChain` (small-to-large with `std::swap`, merges of empty and segment trees, merge then undo), `largeDense`, `largeSparse` (n = 2 * 10^5 full, 4 * 10^5 stress) | Brute force over the stored function list (union after merges, truncated after undo); a dense envelope array at scale |
| `PerLiChaoTree` `addLine(ver)`, `addSegment(ver)`, `query(ver)`, returned ids, `reserve` | `perRandom` (branches from random older versions; `reserve` before updates and on a quarter of the steps, capacity at least 3 * nodes and existing nodes unchanged), `edges`, `largePer` (10^5 full, 2 * 10^5 stress; `reserve(40 n)` then no reallocation) | Parent chain of function lists per version; answers recorded at creation re-checked at the end (old versions unchanged) |
| `LiChaoTreeCompressed` constructor (unsorted, duplicates, empty), `addLine`, `addSegment` (half-open in x, between and outside points), `query` (value and id), `undo` (id reuse) | `compressedRandom`, `edges`, `largeCompressed` (n = 2 * 10^5; 5000 in the checked build, where `_GLIBCXX_DEBUG` makes `lower_bound` linear) | Brute value; the id must be the smallest id of a live stored function covering `x` that attains it, or `{NONE, -1}` (floating values: a live covering function within E of the answer) |
| `Line` `<<`, `>>`, `debugView`; each tree's `<<` and `debugView` | `printing` | Literal text: a line read and written, a `double` tree and a `double` Lite form (`0.5 -1.25`), each tree empty, a `LiChaoTree` with a line moved down a level and a segment two levels deep, a version branch, a compressed tree with a segment and a node clipped to the points |
| `LiChaoTreeLite` `addLine`, `addSegment`, `merge`, `undo`, `query`; `PerLiChaoTreeLite` `reserve`, `addLine(ver)`, `addSegment(ver)`, `query(ver)`; `LiChaoTreeCompressedLite` constructor, `addLine`, `addSegment`, `undo`, `query`; both `MAX`, `UNDO` on and off; each form's `debugView` and the absence of `<<` | `lite`: the full types' `treeRandom`, `mergeChain`, `perRandom`, `compressedRandom` on every line scene, `largeDense`, `largeSparse`, `largePer`, `largeCompressed`, the fixed cases of `edges` (`structures`) and `printing` (`views`), each templated over the type | As for the full types; the printing literals are the full types' |
| Preconditions | `invalid` | `lo >= hi` (both trees), queries below and above the domain, merge across domains and with itself, undo on an empty history (both `UNDO` trees) and on an exhausted one (both), bad versions in `addLine`, `addSegment`, `query`, compressed query at a non-point; for the Lite forms each assertion they keep (`lite-*`: inverted and empty domains, query below and above, merge across domains and with itself, exhausted and empty undo, bad versions in `addLine`, `addSegment` and `query`, compressed query at a non-point and above the points) |

## Commands and Results

DS11 `/finish` (2026-12-22, on the Intel Core i9-11900H, GNU++20), after the full audit's and the closing review's fixes: `python3 '96-Local Testing/07-checks.py' DS11 --jobs 4 --only <the stages of 021, 022 and the shared ones>`, filtered because other sessions' uncommitted files in the same checkout are not DS11's, passed all 19 stages, those of this header being the tester in full mode on g++ 16.2.1 (4 configurations with `native`, 11,497,230 checks optimized, 11,406,246 checked, 38 assertion probes; peak 1895 MB) and on g++-14 (peak 1839 MB), one stress round (56,341,229 checks optimized; the ASan-UBSan build ran 541 s of its 720 s limit; peak 363 MB), extraction `ops`, `testers` and `lite`, the coverage run below, `08-migration.py --check`, `02-integration.py`, the validator and the brace check. After the closing review's fixes to row 22 the shared stages passed again (15 of 15, with 022's). The ASan-UBSan compile alone peaks at 1956 MB, so the tester declares `memory=2000`.

Coverage run (2026-12-22, header blob `fa39e09a4e9e`; `05-testing.md`, Coverage), the stage `021-lichao coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 217 lines with a counter in 3 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 3 binaries> -instr-profile=<merged>   # 82 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 76, 97, 105, 114, 186, 191, 203, 210, 302 and 311, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 143, 341: the constant condition of `while (true)`, which the compiler decides.

Coverage run (2026-12-22, lite blob `dbd536f87508`; `05-testing.md`, Coverage), the stage `021-lichao coverage` (its Lite forms, in the same builds):

```
# lines and branches: the commands above
gcov ...      # 200 lines with a counter in 3 builds, 0 never executed; no function body without a counter
llvm-cov ...  # 92 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 21, 34, 39, 48, 118, 123, 131, 138, 226 and 235, reached only by the `--invalid` probes; lines 76, 271: the constant condition of `while (true)`.

```bash
python3 '96-Local Testing/07-checks.py' DS11 --jobs 4 --only '^(021-lichao|022-convexhulltrick) |^extraction (ops|testers|lite) 02[12]-|^migration$|^integration$|^consistency$|^braces$|^workspace$'
```


## Sources

| Source | Actual reading and use |
|---|---|
| OI Wiki *李超线段树*; cp-algorithms *Convex hull trick and Li Chao tree* | Midpoint invariant, segment insertion in O(log^2), Li Chao merge and its depth argument. |
| Nyaan `li-chao-tree-abstruct`; maspypy `dynamic_lichao`; ei1333 `li-chao-tree`, `dynamic-li-chao-tree`; suisen, tko919, hitonanode Li Chao trees | Operation catalog, generic function types, persistence, compressed query points, segment conventions. |
| Luogu P4097 *【模板】李超线段树 / [HEOI2013] Segment* (`95-Resources/14-Web Pages/078-luogu_p4097-heoi2013_segment_li_chao_template.html`) | Asks for the smallest segment id attaining the maximum at a point: the tie rule of Smallest Id. |
| maspypy `convex/static_segment_cht.hpp`, `convex/cht_monotone.hpp` (`95-Resources/14-Web Pages/078-github_maspypy_convex_static_segment_cht-static_segment_cht.hpp`, `95-Resources/14-Web Pages/078-github_maspypy_convex_cht_monotone-cht_monotone.hpp`) | The offline segment envelope over known query points, one monotone hull per segment-tree node: the alternative to `LiChaoTreeCompressed` adopted as row 22's `StaticSegmentCHT` ([022-convexhulltrick.md](022-convexhulltrick.md#staticsegmentchtmax--false-t--lng)). |

Fetched 2026-10-28 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-28-ds11-sweep)); the implementation was written from the contract. The last two rows were fetched on 2026-12-21 ([00-sources.md](00-sources.md#fetched-2026-12-21-ds11-sweep)).

## Limits and Handoffs

- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions) (user decision 2026-10-28): real x coordinates, line deletion, node-pool reset. Minimum over an x-range and lazy-tag extended trees are planned Esoteric row 74 (`ExtendedLiChaoTree`).

## History

- 2026-10-28: DS11 rewrite; the independent review's 3 findings were fixed (degenerate-domain leaf test `md == l`, lowercase constructor parameters, the merge cost note); full (seed 20261028) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-28: `/finish` DS11: `PerLiChaoTree::reserve`, the same-line tie rule and the kept small-to-large merge (user decisions), a compressed exhausted-undo probe, documentation and citation fixes; quick, full on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): `06-compare.py tokens` against commit e3d16c3 gave IDENTICAL; helpers under `protected:` (3 structs), `<<` and the `debugView` hook with their printing test, `## Contracts`; the folder review's changes (the Lite forms' empty-history guard of `undo`, the `UNDO = false` memory bound of `PerLiChaoTree`, the guards under Internals, the Lite printing claim, why `PerLiChaoTree` prints every function); `07-checks.py --headers` passed every stage of this header.
- 2026-12-21: DS11 follow-ups: real slopes (`Line<T>`, Lite coordinates `lng` with `T` values, the bound of Floating Values) and the parabola reduction; tests added for both. From the completeness sweep of the same day (user decisions): the smallest-id tie rule of the compressed trees and the parabola wrappers of every tree over lines.
- 2026-12-22: `/finish` DS11: a full `@reviewer` audit (no wrong answer) found the parabola wrappers overflowing `T` in `a * p^2` and `a * x^2` on in-domain inputs; both now go through `lichao_detail::plusSquare` (`lll` for integer `T`; the Lite forms' `W`), with the test `parabolaWide`. The helper `node` became `newNode`, since grab tied the recorder's `out.node` to it; five version probes added; documentation corrected (fetch dates, midpoint, grab counts, superseded runs). Final checks passed (Commands and Results).
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
