# 054-kbest_enumeration.hpp — Evidence

`054-kbest_enumeration.hpp` (batch MI34, package MI34) enumerates the `k` best pair sums, subarray sums, subset sums, fixed-size subset sums and one-per-list sums with priority-queue frontiers, and the `k` best solutions of a 0/1 problem by Lawler partitioning over a caller oracle. Prerequisites: the C01 template (C01) and the verified Data Structures `000-monoids.hpp` `Monoid` and `004-sparsetable.hpp` `SparseTable`. Contest profile; independent implementation, no legacy source. The row's `missing:` operations are not implemented.

## Contracts

Common rules. Values live in an ordered group `T` under the strict weak order `cmp` (default `std::less<>`): `+`, `-` and `T(0)` exist, and `cmp(x, y)` implies `cmp(x + z, y + z)`. Every operation uses the given comparator object, so it may carry state. Passing `std::greater<>()` enumerates the `k` largest instead; that is the row's `kLargest`, not a separate function (user decision 2026-10-23). `k >= 0`; fewer outputs appear when fewer candidates exist, and cost is charged by `k`. Sums must not overflow `T`. Outputs are nondecreasing under `cmp`. Pair and subarray sums break ties by index tuple, the others by discovery order, which is deterministic for a given input.

### kSmallestPairSums

Index pairs `(i, j)` of the `k` smallest `a[i] + b[j]` for `a`, `b` sorted under `cmp`, ordered by `(sum, i, j)`. Row `i < min(n, k)` starts at `(i, 0)`, and popping `(i, j)` pushes `(i, j + 1)`. Rows are nondecreasing in `j`, so the frontier holds every active row's smallest unpopped pair and the heap order `(sum, i, j)` pops the global minimum. A pair in row `i >= k` is preceded by the `k` pairs `(t, 0)` with `t < k`, so those rows never matter. `O((k + 1) * log(k + 2))` time, `O(k + 1)` memory.

### kSmallestSubarraySums

Ranges `[l, r)` with `min_len <= r - l <= max_len` (`1 <= min_len <= max_len`) of the `k` smallest sums, ordered by `(sum, l, r)`. For each `l` the admissible ends form an interval whose best end is the leftmost argmin of the prefix sums, read from a `SparseTable` over prefix indices; its `Monoid` lambda compares with the caller's `cmp` object and keeps the left operand on ties, so overlapping blocks still return the leftmost argmin and stateful comparators work. Popping `(l, r)` from interval `[lo, hi]` pushes `[lo, r - 1]` and `[r + 1, hi]`. The left part has strictly larger sums and the right part sums at least as large with larger `r`, so no child precedes its parent in `(sum, l, r)` order, and the intervals partition the unpopped ranges. `O((n + k + 1) * log(n + k + 2))` time, `O((n + 1) * log(n + 2) + k)` memory. NOI 2010 超级钢琴 is the `std::greater` case.

### KSmallestSubsets, kSmallestSubsetSums

The `k` smallest of the `2^n` subset sums. The first output is the set of `cmp`-negative elements (the minimum): elements with `cmp(a_i, 0)` start taken, and choosing one in the frontier drops it at cost `-a_i`. Every subset is the symmetric difference of that base with a set `S` of positions in the costs `b` sorted ascending, at sum `base + sum_S b`. A frontier state is `S` with its largest position `i`; its children add `i + 1` or replace `i` by `i + 1`. Every nonempty `S` has one parent: drop its largest position `p` if `p - 1` is in `S`, otherwise move `p` to `p - 1`. Both children cost at least their parent because `b` is sorted and nonnegative. Each output stores one node `(position, next)` of a persistent list: the add child links to the parent's node, the replace child to the parent's tail. `subset(e)` returns the sorted original indices in `O(n)` and asserts `0 <= e < sums.size()`. `O((n + 1) * log(n + 2) + k * log(k + 1))` time (heap of at most `2k` entries), `O(n + k)` memory.

### kSmallestFixedSizeSubsetSums

The `k` smallest sums of `m`-element subsets (`m >= 0`; none when `m > n`; only the empty set when `m = 0`), sharing `KSmallestSubsets`. Elements are sorted ascending. A state `(j, p, lim, list)` keeps elements `0..j-1` at positions `0..j-1`, element `j` at position `p < lim`, and the elements above `j` fixed in `list`; the start is `(m - 1, m - 1, n)`. Children: element `j` moves to `p + 1` if `p + 1 < lim`; if `0 < j < p`, element `j - 1` starts moving to position `j`, freezing `j` at `p`. For a subset `q_0 < ... < q_{m-1}` other than the first `m` positions, let `j` be the smallest index with `q_j > j`. Its parent is `(j, q_j - 1)` if `q_j > j + 1` or `j = m - 1`, and otherwise the state with element `j + 1` at `q_{j+1}` that spawned it. So every subset has exactly one parent and appears once. Both moves raise one element's position, so sums never decrease. Time and memory bounds are those of `kSmallestSubsetSums`.

### KSmallestChoices, kSmallestSortedListSums

The `k` smallest sums taking one element from every list, each list sorted under `cmp`. An empty list gives no outputs; no lists give the single empty choice. Lists with at least two elements are stably sorted by first gap `l[1] - l[0]`. A state `(p, t, rest)` has sorted list `p` at element `t >= 1`, later lists at element 0, and earlier choices in `rest`. Children: advance to `t + 1`; next (list `p + 1` takes element 1); and, when `t = 1`, swap (list `p` returns to 0, list `p + 1` takes 1).

The parent of `(p, t)` is `(p, t - 1)` for `t > 1`. For `t = 1` it is the next child of list `p - 1` when that list is nonzero, the swap child otherwise, and the root push when `p = 0`. Every move adds a nonnegative amount: a later gap, a next gap, or the difference of two gaps in sorted order. `choice(e)` returns the chosen element of every list in `O(m)` and asserts the range. `O((m + 1) * log(m + 2) + k * log(k + 1))` time (heap of at most `3k` entries), `O(m + k)` memory; only the elements reached are read.

### lawlerKBest

The `k` best solutions of a 0/1 problem with `n` variables, in order. `oracle(fixed)` gets `fixed[i]` in `{-1 free, 0, 1}` and returns `std::optional{value, x}` with `x` minimal under `cmp`, or `nullopt` when infeasible. For an output with constraints `f`, solution `x` and free variables `i_1 < ... < i_r`, child `c` fixes `i_1..i_{c-1}` to `x` and flips `i_c`. With `{x}`, these `r` subproblems partition the solutions of `f`, so every solution appears once and the heap always pops the best remaining one.

A child is pushed with its optimum value and solved again when popped, so memory stays `O(k * n)` instead of a stored solution per child. The re-solve is the same subproblem, so its optimum equals the pushed value; any optimal `x` is accepted, and the re-solve is asserted feasible with a value equal to the pushed one under `cmp`. Ties are broken by discovery. `O((k * (n + 1) + 1) * oracle + k * n * log(k * n + 2))` time, `O(k * n)` memory besides the oracle's.

### Legacy Mapping

| Removed (2026-10-23 sweep) | Replacement |
|---|---|
| `kSmallestSubsetSumsWitness` | `kSmallestSubsetSums`, whose witnesses cost `O(1)` per output |

## Feature-to-Test Map

| Public feature | Independent coverage |
|---|---|
| `kSmallestPairSums` | All `n * m` pairs sorted by `(sum, i, j)` under the same comparator; exact output order for every `k <= n * m + 1`; large `n = k` with a two-pointer certificate (every pair below the last sum present, all distinct, sorted). |
| `kSmallestSubarraySums` | All ranges with length in `[min_len, max_len]` sorted by `(sum, l, r)`; exact order for every `k` and every `min_len <= max_len <= n + 1`; large `std::greater` order, validity and distinctness. |
| `kSmallestSubsetSums`, `KSmallestSubsets::subset` | All `2^n` subset sums sorted; sums equal the sorted prefix; every witness valid, sorted, sum-consistent and pairwise distinct; first output equals the negative set; large order and sampled witnesses. |
| `kSmallestFixedSizeSubsetSums` | All `m`-subsets for every `m <= n + 1`; the same witness checks with exact size `m`; large minimum equals the `n / 2` smallest elements. |
| `kSmallestSortedListSums`, `KSmallestChoices::choice` | Every choice vector enumerated; empty lists, no lists, singletons, ties; choices valid, sum-consistent and distinct; large minimum, order and sampled witnesses. |
| `lawlerKBest` | Every feasible 0/1 vector of `sum c_i x_i + d * popcount(x)^2` under a weight limit (a nonlinear objective), sorted; exact values, feasible distinct solutions, oracle calls at most `1 + k * (n + 1)`. Half the cases use an oracle returning a uniformly random optimum, so a re-solve may return another vector of equal value (all-zero objectives included). |
| Comparators | Besides `std::less<>` and `std::greater<>`, every operation runs a quarter of the seeded rounds under a stateful comparator (`s * x < s * y` with `s = 1` and `s = -1`; a default-constructed one ties everything, so ignoring the passed object fails). |
| `kLargest` | Every operation above also runs under `std::greater<>()`. |
| Element types | `int` subset sums, `double` pair and list sums. |
| Preconditions | 16 probes: negative `k` for each operation, `min_len = 0`, `min_len > max_len`, `m < 0`, out-of-range `subset` and `choice` indices on both sides, `n < 0`, a Lawler oracle that fails to re-solve its own output, and one whose re-solve reports another value. |

Exhaustive cases use the alphabet `{-2, 0, 1, 1, 3}` (duplicates and zero included) through `n = 3/4/5` (quick/full/stress) with every `k` (for `n = 5`, `k <= 6` and `31..33`, since smaller `k` give prefixes of `k = 2^n`), every `m` and every `L <= R`. Seeded rounds: 150/2000/12000 per standard comparator and 37/500/3000 per stateful one (`n <= 10`, Lawler `n <= 6`, values to `1e12`); large fixtures use `n = k = 2000/100000/300000`. The debug-container build caps large fixtures at `n = 1000` and runs stress as full, because its heaps validate the whole range on every push and pop.

## Commands and Results

Conditions: Intel Core i9-11900H, Linux x86-64, GNU++20, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), CPython 3.14; optimized (`-O2 -DNDEBUG`), checked (`-O0 -g -D_GLIBCXX_DEBUG`) and ASan/UBSan builds by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>); memory peaks include the compiler. The 2026-11-10 runs are library-wide (seed 42, beside the other suites, build cache emptied before each cold run); their figures are this tester's.

| Date | Command | Result |
|---|---|---|
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS; quick preflight peak 1100 MB; optimized 0.1 s compile + 2.8 s run, checked 45.3 s + 35.8 s, ASan-UBSan 44.8 s + 36.8 s; peak 1693 MB |
| 2026-11-10 (SUP25) | `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` | PASS; quick preflight peak 1177 MB; optimized 0.2 s + 4.1 s, checked 79.3 s + 63.7 s, ASan-UBSan 82.7 s + 82.1 s; peak 1687 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode quick` | PASS; optimized 45.9 s + 0.4 s, checked 33.8 s + 26.1 s; peak 1140 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS; quick preflight peak 56 MB; optimized 0.1 s + 7.2 s, checked 22.4 s + 18.1 s, ASan-UBSan 25.3 s + 19.4 s; peak 977 MB |
| 2026-10-24 | `python3 '96-Local Testing/06-Miscellaneous/054-kbest_enumeration_tester.py' --mode quick --seed 1` | PASS, 2 builds, 16 probes, peak 643 MB |
| 2026-10-24 | `python3 '96-Local Testing/06-Miscellaneous/054-kbest_enumeration_tester.py' --mode full --seed 1` | PASS, 3 builds, peak 753 MB; per build 638,930 cases and 11.4 million checks (checked build 10.8 million) |
| 2026-10-24 | `CXX=g++-14 python3 '96-Local Testing/06-Miscellaneous/054-kbest_enumeration_tester.py' --mode full --seed 2` | PASS, 3 builds, peak 748 MB |
| 2026-10-24 | `python3 '96-Local Testing/06-Miscellaneous/054-kbest_enumeration_tester.py' --mode stress --seed 3` | PASS, 3 builds, peak 755 MB; optimized 3,145,180 cases and 63.8 million checks; the debug-container and ASan builds run stress as full (ASan stress alone took 93 s, 172 s under parallel load, of the runner's former 180 s per-binary limit; ASan full about 34 s) |
| 2026-10-24 | `python3 '96-Local Testing/02-integration.py'` | PASS, 174 standalone and aggregate headers, multi-TU, workspace, peak 704 MB |
| 2026-10-24 | `python3 '96-Local Testing/03-consistency.py'` | no errors |

Machine code (2026-12-25, header blob `36cd806c7cc7`, base blob `7385e7a29906`): identical against ed5217f1f54a, 3 builds, 2361 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-23 by `@researcher` ([00-sources.md](00-sources.md), MI34 sweep); the implementations are written independently:

- [OI Wiki 堆](https://oi-wiki.org/ds/heap/): frontier-heap enumeration of pair and subset sums.
- [cnblogs autoint, NOI 2010 超级钢琴](https://www.cnblogs.com/autoint/p/10671934.html): range splitting at the argmin of prefix sums for length-bounded subarray sums.
- [Qiita tsukasa\_\_diary, Lawler k-best](https://qiita.com/tsukasa__diary/items/8bc2947d1f65d1451bb3): partitioning by fixing a prefix and flipping one variable.
- [algo.monster 2386](https://algo.monster/liteproblems/2386): k-th largest subsequence sum, the `std::greater` case of `kSmallestSubsetSums`.
- Not read: Codeforces blogs 61211, 146040 and 4190 (HTTP 403) and the Luogu CCO 2020 "Shopping Plans" article (HTTP 523). `kSmallestFixedSizeSubsetSums` and the list frontier are derived and proved above.

## Limits and Handoffs

- k-th value selection by threshold DFS without enumeration is Mathematics `02` `binSearch` over a monotone count, and persistent-heap k-best paths are Graphs `32` ([00-notes.md](00-notes.md), MI18 and MI34 (2026-10-23)).
- Lawler's oracle must be exact; an approximate oracle breaks the order guarantee.
- Under `NDEBUG`, any violated asserted precondition may read or write out of bounds; `03-cpp.md` requires only termination without a hang or unbounded allocation (user decisions 2026-10-23 and 2026-10-24).
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## Aliases

Search aliases (SUP24, grab --find): 前k小和, 第k小子集和, 前k小子段和, 序列合并, k优解, 第k小组合.

## History

- 2026-10-23: implemented, independent review (complexity comments, probes; 2 findings fixed) and verified (MI34).
- 2026-10-24: `/finish` audit, five review rounds (`min_len`/`max_len`, Lawler equal-value assert and bound, per-name seeds, 1 probe, `NDEBUG` limit, `kLargest` kept by user decision); ASan stress runs as full; full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 moved builds to the shared runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; every library-wide run passed.
