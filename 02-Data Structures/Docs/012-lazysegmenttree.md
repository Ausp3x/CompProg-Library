# 012-lazysegmenttree.hpp — Evidence

Package DS05. The header replaces the unchanged extraction `SegTree` (`OLD/algorithms.cpp:2042–2213`); the acted monoids it runs on are row 00 ([000-monoids.md](000-monoids.md)). Indices are zero-based, ranges half-open, preconditions are `assert`s checked once per operation, and a moved-from tree may only be assigned to or destroyed.

## Contracts

Sizes are `0 <= n <= 2^29` everywhere. `<<` prints the current elements (the current actions in the two dual trees) in index order, one space apart, and needs `<<` on them; `debugView` reports `values()`.

### LazySegmentTree<A, ROLLBACK = false>

An ACL-style iterative tree with `base = 2^lg >= n`. Padding leaves hold `e()` and never receive a non-identity action, because an action lands only on nodes fully inside a real range (and their descendants).

- `get(p)`, `set(p, x)`, `apply(p, f)`, `apply(l, r, f)`; `combine(p, x)` replaces the element at `p` by `op(itself, x)`; `prod(l, r)` returns `e()` for an empty range and preserves operand order; `allProd()` is O(1) and const.
- `values()` is const and pushes nothing: it composes the pending actions downwards on a copy, in O(n).
- `maxRight(l, pred)` is the largest `r` in `[l, n]` with `pred(prod(l, r))`, and `minLeft(r, pred)` the smallest `l` in `[0, r]` with `pred(prod(l, r))`. Predicates are deterministic, true on `e()` (asserted) and monotone.
- `fold(l, r, x, act)` and `foldRight(l, r, x, act)` carry `x` through the range under a right or left action of the monoid part, with the contract of row 03 ([003-segmenttree.md](003-segmenttree.md#segmenttree)), after pushing both boundary paths as `prod` does.
- Constructors: `LazySegmentTree(N = 0, mon = {})` fills `e()` (length-aware presets then have `len = 0`, so build them from `leaf` values), and `LazySegmentTree(vector<S>, mon = {})` builds in O(n).
- Callbacks must not touch the tree.

### RollbackLazySegmentTree<A>

The alias of `LazySegmentTree<A, true>`, with every operation above. `snapshot()` is the length of the log `his`, and `rollback(t)` restores the tree to the moment `snapshot()` returned `t`; `t` may be used again until a rollback goes below it.

- Every operation but `allProd`, `values` and `snapshot` logs the nodes it may write, reads included, since they push pending actions: at most `1 + 4 * lg` records for `get`, `set`, `apply`, `combine`, `prod` and the folds, and `2 * lg` more for a search. A caller who does not want the records of a read rolls back to a snapshot taken just before it.
- Correctness: within one operation a node is written only after it was saved. The root is saved first; a pushed node saves both children before it writes them; every canonical node other than the root is the child of a node that strictly holds a range end, which was pushed; a pulled node was pushed; the node a search tests is the root or the child of a pushed ancestor of its start, and it descends by pushes. Restoring the records in reverse order therefore restores every node.

### DualSegmentTree<A>, CommutativeDualSegmentTree<A>

Both store an action per point: `get(p)` returns the composition of every action applied to `p` (`id()` initially) and `get(p, x)` its value on `x`, which needs `A::mapping` (the acted presets, or `MonoidAction<M>` of a monoid with `eval`). `apply(p, f)` and `apply(l, r, f)` compose `f` after what is there, `set(p, f)` replaces it, and `values()` is const. `DualSegmentTree` pushes pending actions down the boundary paths before composing, so noncommutative compositions keep their order. `CommutativeDualSegmentTree` uses a bottom-up tree of size `2n` (any `n`), requires a commutative composition and pushes only in `set`; its point `apply` is O(1). Both accept a `vector<F>` of initial actions and a trailing `mon`; `MonoidAction<M>` turns a plain monoid into their action.

### StarrySkyTree<T, M = Min<T>>

Range add and range minimum, or maximum with `M = Max<T>`, without propagation and with one `M::S` per node (the lazy tree holds a value and an action). With `M = MinIndex<T>` or `MaxIndex<T>` a node also holds the leftmost index of its extreme, and `prod` and `allProd` return `{x, i}`, `i = -1` for an empty range; `get`, `values`, `set`, `combine` and `add` still take and return values, and a search's predicate takes `{x, i}`, true on `i = -1` (user decision 2026-12-23). `t[k]` is the product under `k` less the sum of `t` over the proper ancestors of `k`, so the product of two siblings is 0 after every `pull`, and a node's true product is `t[k] + above(k)`.

- `get`, `allProd`, `values`, `set(p, x)`, `combine(p, x)` (chmin or chmax at one point), `add(l, r, x)`, `prod(l, r)` (`M::e()` for an empty range), `maxRight`, `minLeft` as in the lazy tree; `allProd` is `prod(0, n)`, O(log(n)), because the root also covers the padding.
- Padding leaves hold 0, which is why the difference of 0 and any value must be exact in `T`, beside the difference of any two values, held at the same time or not (an `add` moves a node before its sibling is compared). They reach no product, since canonical nodes lie inside `[0, n)`, and `maxRight` never tests a node that covers one (`pads`): it goes to the left child instead, and ends at `n` when every element passes. For the same reason a floating `T` holds integers or other values whose differences do not round; for the rest use `LazySegmentTree<RangeAddRangeMin<T>>`, which stores the values themselves.
- The searches test each node alone, without the product of the part already passed: a predicate that is false on every range holding a failing element is decided by the elements for `min` and `max`, whose product is one of them. It need not be monotone in the value: `x != allProd()` finds the first or last position of the extreme.

### Lite Forms

`012-lazysegmenttree_lite.hpp` holds one form for each operation that `grab` prints in more than 88 lines. The first two take the acted monoid as `op`, `e`, `mapping`, `composition`, `id` after the vector, and deduce every template argument from them (write `id` in its exact type) (`02-Data Structures/Docs/00-notes.md`, Lite Forms).

- `LazySegmentTreeLite<T, U, F, Map, Comp>` (88 lines): `get`, `allProd`, `values`, `set`, `apply` (point and range), `prod`, `maxRight`. Left out for the limit: `minLeft` (the mirror of `maxRight`), `fold`, `foldRight`, `combine` and the size constructor (pass `vector<T>(n, x)`).
- `RollbackLazySegmentTreeLite<T, U, F, Map, Comp>` (88 lines): the same with `snapshot` and `rollback` in place of `maxRight`.
- `StarrySkyTreeLite<T>` (73 lines): the minimum only (negate the values for the maximum), with `get`, `values`, `set`, `add`, `prod`, `maxRight`; `minLeft`, `combine`, `allProd` and the index are left out as rarer. An empty range gives the numeric maximum also on a floating `T`, where the full type gives `inf`.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `LazySegmentTree::LazySegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `LazySegmentTree::rollback`
  - Guard, `while (snapshot() > max(t, 0))`: with `NDEBUG` a negative `t` stops at the empty log instead of popping it.
- `LazySegmentTree::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `LazySegmentTree::minLeft`
  - Guard, `r = std::clamp(r, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `DualSegmentTree::DualSegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, lz.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `CommutativeDualSegmentTree::CommutativeDualSegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, lz.begin() + n)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `StarrySkyTree::add`
  - Guard, `if (l >= r) { return; }`: with `NDEBUG` a reversed range counts as empty, so that it changes no element.
- `StarrySkyTree::prod`
  - Guard, `if (l >= r) { return M::e(); }`: with `NDEBUG` a reversed range counts as empty, whose product is `M::e()`.
- `StarrySkyTree::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `StarrySkyTree::minLeft`
  - Guard, `r = std::clamp(r, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `StarrySkyTree::checkedSize`
  - Guard, `return int(std::clamp<lng>(n, 0, MAX_SIZE))`: with `NDEBUG` a size outside the domain is clamped.
- `LazySegmentTreeLite::LazySegmentTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `LazySegmentTreeLite::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `RollbackLazySegmentTreeLite::RollbackLazySegmentTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `RollbackLazySegmentTreeLite::rollback`
  - Guard, `for (; snapshot() > max(t, 0); his.pop_back())`: with `NDEBUG` a negative `t` stops at the empty log.
- `StarrySkyTreeLite::StarrySkyTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, t.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `StarrySkyTreeLite::add`
  - Guard, `if (l >= r) { return; }`: with `NDEBUG` a reversed range counts as empty, so that it changes no element.
- `StarrySkyTreeLite::prod`
  - Guard, `if (l >= r) { return std::numeric_limits<T>::max(); }`: with `NDEBUG` a reversed range counts as empty, whose product is the numeric maximum.
- `StarrySkyTreeLite::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.

### Violated Preconditions

With `NDEBUG` a size outside `[0, 2^29]` is clamped, so construction stays bounded; an oversized vector keeps its first `2^29` elements. `rollback(t)` with a negative `t` stops at the build, and one above `snapshot()` does nothing. A search start outside `[0, n]` is clamped, and every loop ends for any index or predicate, and a range with `l > r` counts as empty. An index outside `[0, n)` may read or write outside the vectors; one between `n` and `base` lands on the padding inside them, and a write there may change later products and searches of the lazy trees.

### Correctness and Cost

The lazy tree is the ACL algorithm: push along both boundary paths before touching canonical nodes (`pushBounds`, shared by `apply`, `prod` and the folds), and pull along them afterwards. The searches keep the accumulated product and descend only into a failing node, so each call touches `O(log n)` nodes; identity padding keeps the right-hand descent valid for nonpowers of two.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.cpp`, entry `012-lazysegmenttree_tester.py` (driver `_00_contest_runner.py`, three builds, 77 assertion probes). Row 00's tester also runs every acted preset through `LazySegmentTree`. The oracle is a plain vector evaluated by loops, independent of `op` and `mapping`, unless stated.

| Operation | Group | Inputs and Oracle |
|---|---|---|
| LazySegmentTree: every operation of the row but the constructors by size and `<<` | `lazy <Preset>` | `RangeAddRangeSum`, `RangeAssignRangeComposite` (noncommutative), `RangeAffineRangeSumMinMaxIndex` (index-aware leaves) and a stateful affine sum modulo a runtime modulus. All ranges after every step for `n <= 17`; sizes 0–100 (257 in stress); searches with monotone thresholds against scans; folds on fresh copies, at most `2 * (lg + 1)` act calls each. `foldOps` counts `op` calls: none |
| LazySegmentTree, RollbackLazySegmentTree and both lazy Lite forms, one template | `history` | The four presets (the composite over `mint` and `mintmini`), `RangeAddRangeMin` (scalar) and `RangeFlipRangeInversion` (`F = bool`). `combine` with random elements (with `e()` where a real one would change the leaf's length). Every range is asked on a copy or a state rolled back, so pending actions stay in the tree; at most `3 * lg + 4` predicate calls a search; `values()` through a const reference, leaving the arrays unchanged. The Lite forms take capturing lambdas with every template argument deduced, and the default function pointers |
| `snapshot`, `rollback` | `history`, `edges` | Random nested snapshots against saved vectors; the log grows by at most `1 + 4 * lg` an operation; `rollback(0)` equals a fresh build node by node |
| DualSegmentTree, CommutativeDualSegmentTree | `dual`, `dualHistory` | Over `mint` and `mintmini`: per-point affine pairs composed in order, per-point sums, flips: point and range `apply`, `set`, `get`, `get(p, x)`, `values`; every `n` from 0 to 40 (9 in quick) |
| StarrySkyTree with `Min`, `Max`, `MinIndex` and `MaxIndex`, StarrySkyTreeLite | `starryHistory` | The indexed trees take the same steps as the plain ones, against the leftmost position a scan finds. Searches with thresholds and with "differs from the extreme"; every operation and both constructors on `int`, values in `[-5, 5]`, `[-2^30, 2^30 - 1]`, `[0, INT_MAX]` and `[-INT_MAX, 0]` with both ends drawn; `n` 0 to 100, every range and search start for `n <= 17` |
| `<<` | `printing` | Literal texts for every full type; the Lite forms have none |
| Empty tree, constructors by size, copy and move, folds that push one boundary | `edges` | Direct values |
| Preconditions with assertions | `--invalid` | 77 probes over all seven types |
| Preconditions under `NDEBUG` | `bounded` | `add` and `prod` with `l > r` on both starry sky trees; search starts -100, -1, `n + 1` and `n + 100` under a predicate always true and always false, for `n` 0, 1, 2 and 5; Sizes -5, `2^30 + 1` and `INT_MAX`, `rollback(-1)` and `rollback(INT_MAX)`; in full mode vectors past `2^29`. The vector constructors of `StarrySkyTree` and `StarrySkyTreeLite` have no such run, since theirs needs over 1.5 GB: the full type's clamp is `checkedSize`, tested by size, and the Lite form's is the line the other Lite forms run |


## Commands and Results

Machine: Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.7; the runner's optimized, checked and ASan/UBSan builds. Final checks of 2026-12-23, `python3 '96-Local Testing/07-checks.py' DS05`: all 55 stages passed, on the headers of this document.

| Command or stage | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1` (GCC 16.2.1) | PASS, 3 configurations, 30,965,476 checks in the optimized build and 30,965,051 in the others, 77 assertion probes, MEMORY peak 2446 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1` (GCC 14.4.1, floor) | PASS, the same counts, MEMORY peak 2497 MB |
| `python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode stress --seed 1` | PASS, 91,251,747 checks in the optimized build and 91,251,322 in the others, MEMORY peak 1559 MB |
| `python3 '96-Local Testing/02-integration.py'` | PASS, 224 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace; MEMORY peak 5529 MB |
| Quick mode of the 31 other testers that include a target | all passed |
| Extraction of every operation and of the tester, Lite forms, migration, validator, braces, workspace | all passed |

Coverage run (2026-12-23, header blob `a9baf586f2ac`; `05-testing.md`, Coverage), the stage `012-lazysegmenttree coverage` of that run:

Coverage run (2026-12-23, lite blob `7f2dd996b658`), the same stage, for `012-lazysegmenttree_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 282 lines with a counter in 2 builds, 1 never executed; no function body without a counter; Lite: 177 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 136 branches, 31 with an outcome never taken; Lite: 88 branches, 16
```

- Line never executed: 392 (`StarrySkyTree::val`). Every operation calls it, but g++ folds it into its callers, so gcov records no count there (a code placement the compiler decides); Clang records 2.27 million calls in quick mode (seed 1).
- Branch outcomes never taken: the failure paths of the assertions alone, in the header on lines 22, 32, 46, 47, 49, 51, 63, 71, 82, 94, 107, 124, 148, 184, 194, 206, 207, 209, 227, 246, 255, 268, 277, 279, 292, 312, 324, 337, 350, 367 and 390, in the Lite form on lines 20, 27, 37, 42, 53, 65, 112, 119, 132, 137, 149, 156, 192, 208, 221 and 233.

## Benchmarks

Driver `012-lazysegmenttree_benchmark.py` with `012-lazysegmenttree_benchmark.cpp`, 2026-12-23, with the machine reserved (`_00_memory_cap.py --alone`): 10^6 operations, half range `add` and half `prod` on random ranges, `lng` values, build included, seed 20261222, median of 5 interleaved passes without a warm-up, equal answer checksums in each table, GNU++20 `-O2 -DNDEBUG`, GCC 16.2.1, Intel Core i9-11900H, MEMORY peak 337 MB.

The range minimum. "Differences" is a point-update tree over the array's differences, as in maspypy `range_add_range_min.hpp`.

| n | `StarrySkyTree` | Differences | `LazySegmentTree<RangeAddRangeMin<lng>>` |
|---|---|---|---|
| 1,000 | 87.4 ms | 77.0 ms | 134.0 ms |
| 200,000 | 126.8 ms | 117.0 ms | 213.1 ms |
| 1,000,000 | 158.9 ms | 209.5 ms | 333.7 ms |

`StarrySkyTree` takes 48% to 65% of the lazy tree's time, which is why the row keeps it. The tree of differences is 12% faster at 1,000 points, 8% faster at 200,000 and 32% slower at 1,000,000; it stays out ([00-notes.md](00-notes.md#ds04ds05ds06ds47-omissions)).

The range minimum with its leftmost index: stored in the nodes, found by `maxRight` after the plain `prod`, or on the lazy tree.

| n | `StarrySkyTree<lng, MinIndex<lng>>` | `StarrySkyTree<lng>`, `prod` then `maxRight` | `LazySegmentTree<RangeAddRangeMinIndex<lng>>` |
|---|---|---|---|
| 1,000 | 122.3 ms | 115.6 ms | 169.0 ms |
| 200,000 | 204.2 ms | 180.3 ms | 293.3 ms |
| 1,000,000 | 312.3 ms | 260.0 ms | 452.8 ms |

The stored index takes 69% to 72% of the lazy tree's time. The search on the plain tree, whose nodes are half as wide, takes 5% to 17% less than the stored index: `x = t.prod(l, r)`, then `t.maxRight(l, [&](lng y) { return y > x; })`, for a nonempty range whose minimum is below the numeric maximum.

## Sources

| Source | Actual reading and use |
|---|---|
| AtCoder Library lazysegtree (https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html) | Iterative algorithm, `max_right`/`min_left` semantics. ACL is CC0. |
| maspypy `lazy_segtree.hpp`, `dual_segtree.hpp` | `get_all` (`values`), dual `set`. |
| OI Wiki segment tree (https://oi-wiki.org/ds/seg/) | Lazy propagation reference. |
| hitonanode `range-add-range-min.hpp`, maspypy `rollback_lazy_segtree.hpp` (`95-Resources/14-Web Pages/057-github_hitonanode_segmenttree_range_add_range_min-range_add_range_min.hpp`, `057-github_maspypy_ds_segtree_rollback_lazy_segtree-rollback_lazy_segtree.hpp`) | `StarrySkyTree` add, get and prod; the operations of the rollback tree and its snapshot unit. |
| maspypy `range_add_range_min.hpp` (`95-Resources/14-Web Pages/083-github_maspypy_ds_rmq_range_add_range_min-range_add_range_min.hpp`) | `StarrySkyTree` set, combine, allProd, values and searches; the difference tree of the benchmark. |
| maspypy `range_add_range_minidx.hpp` (`95-Resources/14-Web Pages/083-github_maspypy_ds_rmq_range_add_range_minidx-range_add_range_minidx.hpp`) | The minimum with its leftmost index: `prod`, `prod_all`, `-1` for an empty range. |

Fetch dates and URLs: [00-sources.md](00-sources.md) (the 2026-10-08 and 2026-12-22 sections, and the 2026-10-18 section for the folds).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): lazy segtree, lazy propagation; Library Checker `range_affine_range_sum`, `range_set_range_composite`; 线段树基础, 懒标记线段树, 懒标记, 懒惰标记, 延迟标记, 区间修改区间查询, 区间加区间和, 区间修改单点查询, 区间仿射, 标记永久化; starry sky tree, range add range min, `Range_Add_Range_Min` (maspypy), `range_add_range_min` (hitonanode), non-propagating segment tree, `Range_Add_Range_MinIdx` (maspypy); `Rollback_Lazy_SegTree` (maspypy), undo; `multiply` (maspypy) for `combine`; dual segment tree, 对偶线段树.

## History

- 2026-10-08: DS05 first verification; legacy `SegTree` replaced.
- 2026-10-08: independent review (DS05), 1 finding fixed.
- 2026-10-08: DS05 re-audit (second session), 1 finding fixed; full (seed 20261008) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-17: DS05 monoid pass: the trees store their acted monoid; full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1434/1437/1434 MB.
- 2026-10-18: presets moved to row 00 and their tests to its tester; full (seed 20261018) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 540/558/540 MB.
- 2026-10-18: `fold` and `foldRight` added, boundary pushes shared in `pushBounds`; independent review, 5 findings fixed (two test gaps, three document corrections); full (seed 20261018) on g++ and g++-14, stress (seed 7) and integration passed, MEMORY peak 671/720/888 MB.
- 2026-10-27: DS23 (user decision 2026-10-27 to edit row 00): defaulted `operator==` on `AffineComposite<T>::S`; full (seed 20261027) on g++ and g++-14 passed for rows 00 and 12, MEMORY peak 678/716 MB (row 12).
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide full, quick and stress runs (seed 42) passed.
- 2026-12-23: DS05: `RollbackLazySegmentTree`, both dual trees' `get(p, x)`, `StarrySkyTree`, `combine`, the missing constructors and accessors, printing and the Lite forms; independent review of rows 00 and 12 (11 findings, 3 of them wrong answers, all fixed); full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2418/2442/1313 MB.
- 2026-12-23: `/finish DS05`: second full review (11 findings over rows 00 and 12, 3 of them wrong answers at the ends of a domain) and a review of the fixes (8 findings), all fixed; `StarrySkyTree` with its leftmost index (user decision 2026-12-23); full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2446/2497/1559 MB.
