# 004-sparsetable.hpp — Evidence

Package DS01 (rows 01–04; DS02 owns rows 05–08). The contracts common to rows 01–08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). C01 supplies the verified template, integer aliases and PBDS imports.

## Contracts

### SparseTable

An immutable sequence with `0 <= n <= INT_MAX`; empty construction is valid. `M` supplies `S` and an associative `op` under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract) (kept as `m`, passed as `SparseTable(vector<S> a = {}, M mon = {})`). `e` is never called, so a semigroup works and `S` need not be default-constructible.

- `prod(l, r)` is O(1) on a nonempty `[l, r)` and also requires idempotence. Noncommutative idempotent operations (rectangular bands) are valid, because the two overlapping blocks are combined in order.
- `associativeProd(l, r)` is O(log(n + 1)), needs only associativity, and combines disjoint blocks left to right.
- `maxRight(l, pred)` (`0 <= l <= n`) returns the largest `r` in `[l, n]` with `r == l` or `pred(associativeProd(l, r))`; `minLeft(r, pred)` (`0 <= r <= n`) returns the smallest `l` in `[0, r]` with `l == r` or `pred(associativeProd(l, r))`. Both need only associativity. `pred` must be deterministic and stay false once a growing range fails it. It is never called on an empty range, so no identity is needed, and it is called at most `bit_width(n)` times, each time on a nonempty range starting at `l` (ending at `r`).
- `os << t` writes the values `a[0..n)` in order, separated by single spaces (nothing for `n = 0`), in O(n); it needs `os << S`. It replaced the earlier diagnostic layout of every level with inclusive block bounds, which the `debugView` hook (`03-cpp.md`, Printing) now covers: it records the levels `v` as one nested sequence, level `i` holding the folds of the blocks `[j, j + 2^i)`.
- The public `v` holds only valid blocks: level `i` has `n - 2^i + 1` entries. The capacities of `v` and of its levels are unspecified, in both tables (user decision 2026-11-12).

### SparseTable2D

A rectangular `rows x cols` grid (fields `rows`, `cols`; `m` is the stored monoid) with `rows * cols <= INT_MAX`. Equal row lengths are asserted once at build, before the empty-grid return, and the size product is checked before narrowing. Grids with zero rows or zero columns are valid and admit no query. `M::op` must be associative, commutative and idempotent (min, max, gcd, and, or), because a 2D rectangle has no canonical operand order and the four overlapping corner blocks repeat cells. `prod(x1, y1, x2, y2)` folds the nonempty half-open rectangle `[x1, x2) x [y1, y2)` in O(1) and asserts its bounds once. No identity or default-constructible `S` is needed. Level `(i, j)` stores the `2^i x 2^j` block folds for every valid top-left corner, row-major with width `cols - 2^j + 1`; total storage is at most `rows * cols * bit_width(rows) * bit_width(cols)` values. The input grid is copied.

`os << g` writes the grid, each row's values separated by single spaces and rows separated by newlines, with no final newline (nothing when `rows` is 0, and `rows - 1` newlines when only `cols` is 0, as the grids of `005-prefix_sum.hpp` print), in O(rows * cols). The `debugView` hook records the grid as one nested sequence of rows (`{{}, {}}` for two rows of no columns).

### Correctness and Cost

Dyadic blocks preserve input order. The overlap duplicates a contiguous aggregate B, so associativity and B·B = B suffice, even without commutativity. `associativeProd` partitions the range into disjoint blocks in order. Build and storage are O(n log(n+1)), `prod` O(1), `associativeProd` O(log(n+1)). Only valid blocks are stored.

`maxRight` finds the largest length `L <= n - l` with `g(L)`, where `g(L) = L == 0 or pred(associativeProd(l, l + L))` is true on a prefix of lengths. It tries `2^i` for `i` from `bit_width(n) - 1` down, with `acc` the product of the accepted blocks; a step to `L + 2^i` costs one `op` with block `v[i][l + L]`. A failed `2^i` leaves less than `2^i` to gain, so the greedy result is the binary expansion of the largest true length. `minLeft` mirrors it with `v[i][l - 2^i]` on the left of `acc`. Each costs O(log(n + 1)) `op` and `pred` calls. maspypy binary-searches the endpoint over the idempotent `prod` and asserts `check(e)`; the descent needs neither.

SparseTable2D: level `(i, j)` folds the `2^i x 2^j` block at each corner. It is built from `(i, j - 1)` by joining two horizontally adjacent halves, or for `j = 0` from `(i - 1, 0)` by joining two vertical halves, so each entry costs one `op` call. For `2^i <= x2 - x1 < 2^(i + 1)` the row intervals `[x1, x1 + 2^i)` and `[x2 - 2^i, x2)` cover `[x1, x2)`, and the same holds for columns, so the four corner blocks cover the rectangle exactly, with overlaps that idempotence absorbs. Commutativity and associativity make the combination order irrelevant. Build and storage are `sum over (i, j) of (rows - 2^i + 1) * (cols - 2^j + 1)`, which is O(rows * cols * log(rows + 1) * log(cols + 1)); a query is O(1).

### Scope

Disjoint sparse tables (row 28), Cartesian trees (row 27) and linear-preprocessing RMQ (row 54) are separate rows. No claim is made that ordinary sparse-table preprocessing is the theoretical minimum for RMQ.

### Legacy Mapping

| Legacy | Replacement |
|---|---|
| `queryFast(l, r)` over inclusive `[l, r]` (removed by the 2026-10-13 prune) | `prod(l, r + 1)` |
| `querySlow(l, r)` over inclusive `[l, r]` (removed by the 2026-10-13 prune) | `associativeProd(l, r + 1)` |
| `query(l, r)`, `fold(l, r)` (renamed 2026-10-17) | `prod(l, r)`, `associativeProd(l, r)`; the callable argument is the monoid |
| Flat padded public `v` | per-level `v` holding only valid blocks; read through `prod` and `associativeProd` |

## Feature-to-Test Map

The Python entry and the C++ oracle suite share the stem under `96-Local Testing/02-Data Structures`; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test (`004-sparsetable_tester.cpp` group) | Oracle |
|---|---|---|
| `prod`, `associativeProd`, `<<`, `debugView` | `exhaustive` | Ternary arrays through length 7, all min/max/sum folds, the exact `<<` text and the levels the hook records against direct block minima |
| `<<`, `debugView` (both tables) | `printing` | Literal text of a 3-value table, the empty table, a 2 x 3 grid, a grid of two rows and no columns, and the empty grid |
| Random and sizes | `randomized` | 80 random arrays and powers of two ±1 through 129 |
| Operand order, payloads, runtime state | `noncommutative` | Ordered concatenation and direct affine evaluation, noncommutative idempotent rectangular bands, nondefault elements, ownership, copy and move; a stateful `ArgminByKey{key}` (index of the leftmost smallest key in a runtime array) checked by `prod` and `associativeProd` on every range of 10 (quick) to 250 (stress) arrays; the semigroup structs have no `e` |
| `maxRight`, `minLeft` | `exhaustive`, `randomized`, `noncommutative`, `searchDiscipline` | Every `l` and `r` of every ternary array through length 7 with `sum <= cap` and `sum < cap` for every cap on the nonnegative shift, `min >= t`, `max <= t`, always-false and always-true, against a direct outward scan with `op`; random arrays and powers of two ±1 through 129; string prefix and suffix targets, a range-tagged affine `Chain` that rejects nonadjacent operands and is not default-constructible, `Ends`, stateful `ArgminByKey`; a counting `pred` asserting at most `bit_width(n)` calls, each on a recorded nonempty fold from `l` (to `r`); 5 search probes |
| Cost and size | `opCount` | `associativeProd` on every range of `n` in {0, 1, 2, 3, 7, 8, 9, 63, 64, 65, 300} (80 quick) with an `op`-counting sum: the value and exactly `popcount(r - l) - 1` calls; every table holds `h` levels; `n = 2^16 + 3` against a direct minimum on 200 random ranges (20 quick); probe `oversize` (`2^31` `bool` values) |
| `SparseTable2D::prod` | `grids` | Every ternary grid with n * m <= 8 (all shapes, including 0 x m and n x 0) and every rectangle for min/max/gcd against incremental brute force; 40 random grids up to 20 x 20 with input ownership; shapes 1x33, 33x1, 8x9, 16x16, 17x15, 2x64; `lng` extremes; nondefault payload and the stateful key-array monoid; 10 `grid-*` probes, including `grid-ragged-empty-first` (a ragged grid whose first row is empty), `grid-reversed-rows`, `grid-reversed-columns` and `grid-oversize` (2 rows of `2^30` `bool` values, past `rows * cols <= INT_MAX`) |

There are 25 assertion probes in total. Quick mode uses length 4, 2D n * m <= 4 and 10 search rounds; stress uses length 9, 2D n * m <= 9, 150 grids and 300 search rounds.

## Commands and Results

Machine: Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8; the runner's optimized, checked and ASan/UBSan builds.

Library-wide runs of 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 862 MB | 0.3 + 4.2 | 23.3 + 4.8 | 25.5 + 48.2 | 1067 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 935 MB | 0.2 + 3.6 | 21.9 + 4.1 | 23.1 + 18.5 | 1044 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 25.8 + 0.3 | 22.7 + 1.9 | | 864 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 871 MB | 0.1 + 4.4 | 9.7 + 5.5 | 9.7 + 59.3 | 564 MB |

Package runs of 2026-11-12 (DS01; experiment `none`):

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode full --seed 20261111` (GCC 16.2.1) | PASS, 3 configurations, 25 assertion probes, 12,500,736 checks per configuration, MEMORY peak 1242 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode full --seed 20261111` (GCC 14.4.1, floor) | PASS, 3 configurations, 25 assertion probes, MEMORY peak 1248 MB |
| `python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode stress --seed 7` | PASS, 3 configurations, 88,311,413 checks per configuration, MEMORY peak 785 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --filter '02-Data Structures/004-sparsetable.hpp'`; `python3 '96-Local Testing/05-extraction.py' testers --mode full --filter '02-Data Structures/0'` | PASS on g++ and g++-14; the tester's quick run passes on the extracted build |
| `python3 '96-Local Testing/01-run.py' --mode quick` (after the death-check change in `_00_contest_runner.py`) | PASS, 187 suites |
| `python3 '96-Local Testing/02-integration.py'` (after the descent loops changed) | PASS: 190 standalone and aggregate headers, scalar and available-AVX2 multi-TU, workspace; MEMORY peak 2817 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 419 MB) and g++-14 (peak 419 MB), one stress round (peak 884 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `SparseTable2D`'s `<<` prints its rows - 1 line breaks for a grid of zero columns, as one row per line asks, with its test. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the printing stage, whose `Machine code` line above stands for the coverage run and the mutation sample. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-20, header blob `7902badcf540`; `05-testing.md`, Coverage), the stage `004-sparsetable coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 78 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 40 branches, 7 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 15, 27, 32, 43, 55, 83 and 99, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Mutation sample (2026-12-20, header blob `7902badcf540`): 47 of 50 killed; equivalent: 593 `x != a.rows` in `SparseTable2D`'s `<<`: x counts up from 0 by one to a bound that is never negative; 598 `y != a.cols` there: the same for y; 603 `x != a.rows` in its debugView: the same loop
Machine code (2026-12-21, header blob `cc67e48a299c`, base blob `7902badcf540`): printing only against f0deb569368b, 3 builds, 6149 functions identical, 3 printing functions differ, g++-15 15.3.0 -fno-inline

## Sources

| Source | Actual reading and use |
|---|---|
| [maspypy sparse_table](https://raw.githubusercontent.com/maspypy/library/main/ds/sparse_table/sparse_table.hpp) | Fetched 2026-11-11: `max_right`/`min_left` by binary search over the idempotent `prod` with `check(e)`; this header descends the levels instead, needing neither idempotence nor `e`. |
| [cp-algorithms: Sparse Table](https://cp-algorithms.com/data_structures/sparse-table.html) | Dyadic preprocessing, disjoint logarithmic folds, overlapping idempotent O(1) query, alternative static RMQ structures. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | RMQ reference. |

References inspected on 2026-09-27. Bibliographic mentions of Fischer–Heun are not claims that the original proofs were inspected.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): ST table (OI Wiki: ST 表), RMQ (range minimum query); Library Checker `staticrmq`; 倍增, 稀疏表, 静态区间最值, 区间最值查询, 二维ST表, 可重复贡献.

## History

- 2026-09-27: original DS01 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS01 re-audit: findings 5, 10–12, 14, 17, 19, 20, 23 and 24 (of 24 package findings) addressed in this header; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed (here `SparseTable2D` ragged rows with an empty first row).
- 2026-10-13: prune removed `queryFast` and `querySlow` (cases moved to `query` and `fold`); full passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `query`/`fold` renamed `prod`/`associativeProd`, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 540/548/573 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-12: DS01: `maxRight` and `minLeft` added (descent over the levels, no identity); mutation closed the test gaps (probes `grid-reversed-rows`, `grid-reversed-columns`, `oversize`, `grid-oversize`, the exact `op` count, the n = 0 level count, `n = 2^16 + 3`) and the descents became `for (int i = h; i-- > 0;)` (user decision); full on g++ and g++-14, stress, extraction and integration passed; first mutation campaign recorded (26 equivalent, 2 untestable survivors).
- 2026-11-12: DS01 `/finish`: the capacity of `v` declared unspecified and `COS 528` classified untestable (user decisions), the maspypy source row added; header and tests unchanged.
- 2026-11-12: mutation record (mewt 4.0.0, whole file, uniform sample of 630): 472 killed of 500, 26 equivalent and 2 untestable survivors (user decision 2026-11-12); tests added by it and two earlier campaigns that day: probes `grid-reversed-rows`, `grid-reversed-columns`, `oversize`, `grid-oversize`, the exact `op` count, the n = 0 level count, `n = 2^16 + 3`; full record: `git show 'bfa4ff3:02-Data Structures/Docs/004-sparsetable.md'`.
- 2026-11-27: DS01 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope), the diagnostic-format sentence dropped as already stated there; headers and tests unchanged.
