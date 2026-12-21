# 003-segmenttree.hpp — Evidence

Package DS01 (rows 01–04; DS02 owns rows 05–08). The contracts common to rows 01–08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). C01 supplies the verified template, integer aliases and PBDS imports.

## Contracts

### SegmentTree

`0 <= n <= 2^29`, so doubled indices and search arithmetic stay in `int`. `M` is a monoid (`S`, associative `op`, two-sided identity `e`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract): the tree keeps it as `m` and takes it as constructor argument `mon = {}` after the data, so a preset (`SegmentTree<Max<lng>>`), a stateful struct or a lambda through `Monoid{unit, f}` all work, and an empty monoid adds no size. Operand order is preserved and the empty range returns `e()`. Size (`SegmentTree(N = 0, mon = {})`), vector and braced-list constructors exist. Costs count calls of `op` and copies of `S` as O(1).

- `get` and `allProd` return `vector<S>::const_reference`: a reference owned by the tree, or a `bool` value for `S = bool`. `values()` copies the leaves in O(n). `apply(p, x)` sets point `p` to `op(a[p], x)`.
- `maxRight(l, pred)` returns the largest `r` in `[l, n]` with `pred(prod(l, r))`; `n` means no failure. `minLeft(r, pred)` returns the smallest `l` in `[0, r]`; 0 means no failure. Predicates are deterministic, true on `e()` (asserted), and stay false as the range grows.
- `fold(l, r, x, act)` returns `act(...act(act(x, a[l]), a[l + 1])..., a[r - 1])` and `foldRight(l, r, x, act)` returns `act(a[l], act(a[l + 1], ...act(a[r - 1], x)...))` for `x` of any type `X`. `act` is a right action (`act(act(x, s), t) == act(x, op(s, t))`, `act(x, e()) == x`) or a left action (`act(s, act(t, x)) == act(op(s, t), x)`, `act(e(), x) == x`), called at most `2 * bit_width(base)` times on canonical nodes. Neither forms the product, so neither is `act(x, prod(l, r))` in another form: for `K`-vectors over `K × K` matrices a query costs `O(K^2 log(n))` instead of `O(K^3 log(n))`. A chain DP uses row-vector transitions with `fold` or column-vector ones with `foldRight`.
- `setManySorted(a)` takes pairs `(p, x)` with `0 <= p < n` and `p` nondecreasing (asserted at entry in O(k)) and writes each leaf in order, so a repeated `p` keeps its last `x`; the tree ends as the same `set` calls in order would leave it. `a` is only read, so it may come from `values()`. An empty `a` is a no-op.
- `prodIds(l, r)` returns the canonical nodes of `[l, r)` left to right as indices into `tree` (node `i` covers the leaves below it, the root is 1, leaf `p` is `base + p`): the maximal dyadic blocks partitioning the range, at most `2 * bit_width(base)` of them (tested on every range), empty for `l == r`. Their `op` product in order is `prod(l, r)`. They stay valid until a constructor or assignment replaces `tree`.
- Callbacks must not mutate the tree.
- `os << t` writes the leaf values `a[0..n)` in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; it needs `os << S`. The `debugView` hook (`03-cpp.md`, Printing) records `values()` as one sequence.
- The protected static `checkedSize(n)` asserts `n <= MAX_SIZE` for the vector constructor and returns `n` as `int`.

### SegmentTreeLite

`003-segmenttree_lite.hpp` is the Lite form (`00-Guidelines/03-cpp.md`, Lite Forms) of `SegmentTree`, the same bottom-up tree over `base` leaves, `base` the least power of two at least `max(n, 1)`, with the same results on the shared domain. Under the folder's input convention ([00-notes.md](00-notes.md#lite-forms)) it is `SegmentTreeLite<T, F>`, an associative `op` of type `F` and its two-sided identity `e` passed after the data: `SegmentTreeLite(n, op, e)` fills `n` leaves with `e`, `SegmentTreeLite(a, op, e)` builds from a `vector<T>` and `SegmentTreeLite({...}, op, e)` from a braced list. `0 <= n <= 2^29`, asserted (a vector's size is clamped to `2^30` before its conversion to `int`, so no size wraps past the check). The identity is not deduced, so `SegmentTreeLite t(a, f, 0)` deduces `T` from `a` and `F` from `f`; `F` defaults to the function pointer `T (*)(T, T)`, so `SegmentTreeLite<lng> t(n, [](lng x, lng y) { return x + y; }, 0)` takes a captureless lambda without naming its type (a stateful callable or a lambda's own type, deduced, avoids the indirect call).

- Kept, in the row's order, each with the contract and bound of the full type: the size, vector and braced-list constructors, `get`, `allProd`, `values`, `set`, `apply`, `prod`, `fold`, `maxRight`, `minLeft`, and the `debugView` hook with the same text. `get` and `allProd` return `T` by value, so `T = bool` needs no proxy reference. Every assertion of the full type on these operations stays, the bounds ones and the `pred(e)` check of the searches alike.
- Left out: `<<`, since the hook prints the same values (`03-cpp.md`, Lite Forms); the monoid object `M` (an `op` and `e` stored as fields instead), with the full type's `MAX_SIZE` and `checkedSize`; and, for the 88-line limit (84 used, each of these taking 8 to 11), `setManySorted`, `prodIds` and `foldRight`, the row's least used operations in contest code (point updates by `set`, node lists and left actions are rare).

### Correctness and Cost

Ordered left and right accumulators preserve noncommutative products. `fold` applies the left-side canonical nodes as the climb finds them (ascending) and the right-side ones, stacked in at most 30 slots because `base <= 2^29`, in reverse; `foldRight` mirrors it. Both visit the nodes in range order, and the action laws make the node-wise result equal the element-wise fold. Identity padding makes the root and the searches valid for nonpowers of two and empty trees. Build and storage are O(n+1), updates and range searches O(log(n+1)), `get` and `allProd` O(1). `apply` and `values` are one-line compositions of verified operations.

`setManySorted`: the touched leaves are all at depth `log(base)` and the list of touched nodes stays sorted level by level, so deduplicating adjacent parents gives each touched ancestor once; children are final before their parent is rebuilt because levels go bottom up. Level `j` above the leaves has at most `min(m, base / 2^j)` touched nodes for `m` distinct positions, which sums to O(m * log(2 * n / m)) `op` calls plus O(k) leaf writes, against `k * log(n)` for `k` calls to `set` (maspypy `set_many_sorted`).

### Scope

Lazy and dual segment trees are row 12, dynamic ones row 13 and persistent ones row 18. The presets and adapters (`Sum`, `Min`, `Monoid` and the rest) live in row 00, `000-monoids.hpp`, which `998-basic.hpp` includes and this header does not. `reset`/`build` are left out, since constructing a new object does the same ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)).

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `SegmentTree::SegmentTree`: the size constructor sets `base` to the least power of two at least `max(n, 1)`; the vector constructor fills the leaves and builds the inner nodes bottom-up.
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: under `NDEBUG` a size outside `[0, 2^29]` is clamped into it, so the doubling of `base` ends (past `2^30` it would overflow `int` and never end) and `2 * base` stays in `int`; with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) builds sizes -5, `2^30 + 1` and `INT_MAX`.
  - Guard, `std::copy_n(a.begin(), n, tree.begin() + base)`: copies the `n` leaves the tree holds, all of `a` for a valid vector; under `NDEBUG` a vector longer than `2^29` keeps its first `2^29` values instead of writing past the tree (tested in `bounded` in full mode).
- `SegmentTreeLite::SegmentTreeLite`: the same constructors in the Lite form.
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: as in `SegmentTree`.
  - Guard, `std::copy_n(a.begin(), n, tree.begin() + base)`: as in `SegmentTree`; `int(a.size())` wraps modulo `2^32` past `INT_MAX`, and the clamp then bounds it.

### Legacy Mapping

| Renamed (DS04/DS05/DS06/DS47 monoid pass, 2026-10-17) | Replacement |
|---|---|
| `query(l, r)`, `allQuery()` | `prod(l, r)`, `allProd()` |
| `(id, f)` constructor arguments | one monoid `mon` |

## Feature-to-Test Map

The Python entry and the C++ oracle suite share the stem under `96-Local Testing/02-Data Structures`; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test (`003-segmenttree_tester.cpp` group) | Oracle |
|---|---|---|
| `get`, `set`, `prod`, `allProd`, `maxRight`, `minLeft`, `values`, `apply` | `exhaustive` | Ternary arrays through length 6, every range and search threshold, `values`, `apply` |
| `S = bool` | `booleans` | Every bool array through length 8 for OR and AND trees through `Monoid` lambdas: `get`/`allProd` bound to `const bool &`, `values`, every range, `maxRight`/`minLeft` against scans, `apply` (run under ASan/UBSan); `base` is the least power of two at least `max(n, 1)`; `checkedSize(MAX_SIZE)` (through a derived `Open`) and an OR tree of `n = MAX_SIZE` (`2^30` bits) with `set`, `prod`, `maxRight` |
| Random histories | `randomHistories` | 100 arrays of up to 220 points with 250 operations; each `maxRight` and `minLeft` calls `pred` at most `3 * bit_width(base) + 1` times |
| Runtime monoid state | `stateful` | Sums modulo 2, 7, 97 and 10^9+7 through a member (`ModSum{mod}`) and a capturing lambda in `Monoid`; 60 arrays (10 quick, 300 stress) of up to 59 points, 100 random `prod`/`apply` steps each against a modular left fold |
| `fold`, `foldRight` | `folds`, `booleans` | Every range of 80 arrays (10 quick, 250 stress) of up to 39 points, three point-update rounds each: 3×3 max-plus matrices with missing entries on row vectors (`fold`) and column vectors (`foldRight`) against leaf-by-leaf products, at most `2 * bit_width(base)` act calls; Point Set Range Composite (affine maps modulo 97 acting on values) against direct evaluation, and composite maps (`foldRight`) by exact coefficients; strings both ways with an `op`-counting monoid that must see no call during either fold; AND/OR trees on `bool`; 6 probes (negative, reversed and past-the-end ranges) |
| Operand order and construction | `noncommutative` | Ordered strings and direct affine evaluation modulo 97; `apply` operand order on strings at every point and on affine maps against `g(old(x))`; direction-sensitive search; nondefault payload; identity, empty, alias, copy and move; braced singleton and list; 15 probes including `apply-end` and `apply-end-full` (`n == base`, so a missing assert reads past `tree`) |
| `prodIds` | `exhaustive`, `noncommutative` | Every range of every enumerated array: the nodes lie in `[1, 2 * base)`, cover `[l, r)` contiguously left to right and are maximal (each parent leaves `[l, r)`), which characterizes the canonical decomposition; concatenating `tree[id]` over random string trees equals the direct concatenation; 3 `prod-ids-*` probes |
| `<<`, `debugView` | `printing` | Literal `<<` and `debugView` text of a 3-value sum tree after `set`, the empty and identity-filled trees, and a `Min<int>` tree holding its identity `INT_MAX` |
| `SegmentTreeLite`: size, vector and braced-list constructors, `get`, `allProd`, `values`, `set`, `apply`, `prod`, `fold`, `maxRight`, `minLeft`, `debugView` | `lite` | The same template functions as the full type, instantiated with `AsLite`, which builds the Lite form from each test's monoid object: `exhaustive`, `booleans` (including the `n = 2^29` OR tree through the size constructor), `randomHistories`, `stateful`, `noncommutative` and `folds` without the full-only `prodIds` and `foldRight` checks, and the `debugView` text of `printing`; the default `F` through a captureless lambda; 9 `lite-*` probes: a negative and an oversized size, `get`, `set`, `apply`, `prod`, `fold` out of range, the `maxRight` identity and the `minLeft` index |
| `setManySorted` | `setManyExhaustive`, `setManyRandom`, `setManyPayloads` | Every nondecreasing position multiset of length <= 4 on n <= 8 (two values, three starting arrays, sum and string concatenation): `values`, `allProd`, every `prod` and the internal `tree` against a brute-force fold and a twin tree driven by `set`; `op` calls counted and equal to the distinct ancestors (`std::set` of `(base + p) >> j`); 40 random rounds on n <= 4096 (k = n, random k, clustered duplicates) interleaved with `set`/`apply`/`prod`/`maxRight` against a vector; stateful `ModSum`, capturing lambda, `vector<bool>`, affine composition, `Box`; pairs built from `values()`; 5 `set-many-*` probes |

Quick mode uses length 4, bool length 5, and `setManySorted` on n <= 5 with k <= 3. Stress uses length 8, bool length 10, and `setManySorted` on n <= 10 with k <= 5 and on n <= 16384.

## Commands and Results

Machine: Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8; the runner's optimized, checked and ASan/UBSan builds.

Library-wide runs of 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 813 MB | 0.3 + 2.3 | 21.9 + 2.7 | 23.1 + 21.5 | 1025 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 872 MB | 0.3 + 2.4 | 24.8 + 2.7 | 29.4 + 15.3 | 1017 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 28.4 + 0.3 | 19.7 + 1.9 | | 806 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 817 MB | 0.1 + 3.5 | 8.7 + 4.7 | 9.2 + 38.9 | 574 MB |

Package runs of 2026-11-12 (DS01 `/finish`; experiment `none`):

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 20261112` (GCC 16.2.1) | PASS, 3 configurations, 29 assertion probes, 5,465,498 checks per configuration, MEMORY peak 1300 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 20261112` (GCC 14.4.1, floor) | PASS, 3 configurations, 29 assertion probes, MEMORY peak 1278 MB |
| `python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode stress --seed 7` | PASS, 3 configurations, 77,356,102 checks per configuration, MEMORY peak 1006 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --filter '02-Data Structures/003-segmenttree.hpp'`; `python3 '96-Local Testing/05-extraction.py' testers --mode full --filter '02-Data Structures/0'` | PASS on g++ and g++-14; the tester's quick run passes on the extracted build |
| `python3 '96-Local Testing/01-run.py' --mode quick` (after the header edits) | PASS, 187 suites; `00-Tools/15-harness_tester.py` (outside this package) failed beside other suites and passed alone |
| `python3 '96-Local Testing/02-integration.py'` | PASS: 190 standalone and aggregate headers, scalar and available-AVX2 multi-TU, workspace; MEMORY peak 2722 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (1 struct). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 1450 MB) and g++-14 (peak 1498 MB), one stress round (peak 843 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. The stress round's ASan-UBSan build first hit its 720 s limit while another session loaded the machine (its optimized and checked builds passed), and clang rejected the tester's `AsLite` adapter, which declared two variables of different lambda types with one `auto` (ill-formed, `03-cpp.md`, Toolchain and Judges); with one functor type per monoid in its place, the full runs, the stress round (673 s), extraction `testers`, the coverage run and the mutation sample were rerun on 2026-12-21 and passed.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: past a violated size precondition the size constructor clamps n into [0, 2^29] and the vector constructor copies only those n values, in the full type and the Lite form, each line tagged with its item under Internals, and the tester builds both under NDEBUG at sizes -5, 2^30 + 1 and 2^31 - 1 and from a vector of 2^29 + 3 values. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. Its stress round timed out there at 720 s in the ASan-UBSan build while six stages and another session's checks shared the machine, and passed when rerun alone the same day (ASan-UBSan 420 s). `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `918893af821b`; `05-testing.md`, Coverage), the stage `003-segmenttree coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 92 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 52 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 16, 26, 33, 36, 41, 52, 59, 69, 79, 90, 106 and 128, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Coverage run (2026-12-21, lite blob `92d9f34595be`; `05-testing.md`, Coverage), the stage `003-segmenttree coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 61 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 31 branches, 8 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 15, 25, 32, 35, 38, 47, 58 and 74, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Mutation sample (2026-12-21, header blob `918893af821b`): 11 of 12 killed; equivalent: 158 `std::clamp(0, n, MAX_SIZE)` in the size constructor: libstdc++ computes clamp(v, lo, hi) as min(max(v, lo), hi), and max(0, n) = max(n, 0), so every n gives the same size
Mutation sample (2026-12-21, lite blob `92d9f34595be`): 12 of 13 killed; equivalent: 106 `std::clamp(0, n, 1 << 29)` in the size constructor: libstdc++ computes clamp(v, lo, hi) as min(max(v, lo), hi), and max(0, n) = max(n, 0), so every n gives the same size

## Sources

| Source | Actual reading and use |
|---|---|
| [maspypy segtree](https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/segtree.hpp) | Fetched 2026-11-11: `set_many_sorted` and `prod_ids`, the sources of `setManySorted` and `prodIds`. |
| [AtCoder Library: Segment Tree](https://github.com/atcoder/ac-library/blob/master/document_en/segtree.md) | Monoid contract, ordered range products, empty identity, max-right/min-left predicates and endpoints. ACL is CC0. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 9 | Fenwick and segment structures. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | SegmentTree reference. |
| [ecnerwala cp-book `seg_tree.hpp`](https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/ds/seg_tree.hpp) | `for_each_l_to_r`/`for_each_r_to_l`, canonical-node iteration in range order: the only library form of `fold`/`foldRight` found. |
| [Library Checker Point Set Range Composite](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/point_set_range_composite/task.md) | `f_{r-1}(...f_l(x))`, the `fold` semantics; test target. |
| [betrue12, matrices on a segment tree](https://betrue12.hateblo.jp/entry/2020/03/30/220421) | `O(K^3 log(n))` matrix-product queries applied to an initial vector, which `fold` replaces. |

References inspected on 2026-09-27; the fold sources were fetched on 2026-10-18 ([00-sources.md](00-sources.md), 2026-10-18 section).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): segtree, seg (OI Wiki: 线段树); Library Checker `point_set_range_composite`; 线段树基础, RMQ, zkw线段树, 非递归线段树, 单点修改区间查询, 线段树上二分, 区间最值查询, 区间求和.

## History

- 2026-09-27: original DS01 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS01 re-audit, 13 findings fixed, `values` and `apply` added, full and stress passed on g++; the independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed (here `apply` operand order, restated contract comments).
- 2026-10-13: DS01 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-10-14: floor check, full (seed 20261014) passed on g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `prod`/`allProd` names, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 473/487/522 MB.
- 2026-10-18: `fold` and `foldRight` added; independent review, 5 findings fixed (two test gaps, three document corrections); full (seed 20261018) on g++ and g++-14, stress (seed 7) and integration passed, MEMORY peak 514/531/578 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-12: DS01: `setManySorted` and `prodIds` added (sweep) with their test groups; the first mutation campaign closed 9 test gaps (probes `set-many-past` and `apply-end-full`, the `pred` call bound, the `MAX_SIZE` and `base` checks) and was recorded with 19 equivalent survivors; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: DS01 `/finish`: `set` bounded for a negative index under `NDEBUG` (it now ends after its out-of-bounds write instead of looping at -1), the `prodIds` bound corrected to `2 * bit_width(base)` and tested on every range, a stale omission clause removed; full on g++ and g++-14, stress, extraction and integration passed; changed-line mutation campaign recorded (1 untestable survivor).
- 2026-11-12: mutation record (mewt 4.0.0, changed lines): 21 killed of 22, 1 untestable survivor (user decision 2026-11-13); the whole-file campaign of the same day killed 481 of 500, leaving 19 equivalent survivors; tests added: probes `set-many-past`, `apply-end-full`, the `pred` call bound, the `MAX_SIZE` and `base` checks; full record: `git show 'bfa4ff3:02-Data Structures/Docs/003-segmenttree.md'`.
- 2026-11-27: DS01 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); headers and tests unchanged.
