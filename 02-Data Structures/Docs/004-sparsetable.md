# 004-sparsetable.hpp

## Overview

This header combines the elements of any range of a list that does not change. You choose what "combine" means, such as finding the smallest element or the greatest common divisor. After building the table once, `prod` takes only a fixed number of steps, however long the range is. `SparseTable2D` does the same for the rectangles of a grid. For sums, [`PrefixSum`](005-prefix_sum.md) is faster. For operations such as a matrix product, use [`DisjointSparseTable`](028-disjointsparsetable.md). If the elements change, use [`SegmentTree`](003-segmenttree.md).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Condition `pred`:** a function that gets the result of a range, such as its sum, and returns `true` or `false`. If it returns `false` for a range, it must also return `false` for every longer range that contains this one. So a limit on the sum, such as `s <= 14`, works only if no element is negative.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the minimum, the maximum, or the greatest common divisor of a range</td><td><code>SparseTable&lt;Min&lt;int&gt;&gt; t(a)</code><br><code>t.prod(l, r)</code></td><td class=mid><a href="#sparsetable">SparseTable</a></td></tr>
<tr><td>Find a result for which each element must count only once, such as a product of matrices</td><td><code>t.associativeProd(l, r)</code></td><td class=mid><a href="#sparsetable">SparseTable</a></td></tr>
<tr><td>Find the longest range that starts at <code>l</code> and has a result that <code>pred</code> accepts</td><td><code>t.maxRight(l, pred)</code></td><td class=mid><a href="#sparsetable">SparseTable</a></td></tr>
<tr><td>Find the minimum of a rectangle in a grid</td><td><code>SparseTable2D&lt;Min&lt;int&gt;&gt; t2(grid)</code><br><code>t2.prod(x1, y1, x2, y2)</code></td><td class=mid><a href="#sparsetable2d">SparseTable2D</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/004-sparsetable.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### SparseTable

```cpp
// Include one more header. It holds `Min`, `Sum`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Build a table from a list. The operation `Min` makes it find the smallest element of a range.
vector<int> a = {5, 2, 7, 3, 6};
SparseTable<Min<int>> t(a);

// Find the smallest element of the range [0, 3), and then of the range [2, 5).
t.prod(0, 3);                                    // = 2
t.prod(2, 5);                                    // = 3

// Build a table that finds sums. Find the sum of the positions 1, 2, and 3.
// Do not use `prod` for sums, because it counts some elements twice.
SparseTable<Sum<int>> u(a);
u.associativeProd(1, 4);                         // = 12

// Start at position 0, and extend the range to the right as long as its sum is at most 14.
// The longest such range is [0, 3), so the result is its end, 3.
u.maxRight(0, [](int x) { return x <= 14; });    // = 3

// Let the range end with the last element, and extend it to the left as long as its minimum
// is at least 3. The longest such range is [2, 5), so the result is its start, 2.
t.minLeft(5, [](int x) { return x >= 3; });      // = 2
```

#### SparseTable2D

```cpp
// Build a table from a grid with the rows 4 2 8 and 6 1 5.
vector<vector<int>> grid = {{4, 2, 8}, {6, 1, 5}};
SparseTable2D<Min<int>> t2(grid);

// Find the smallest element of the first row. The arguments are the first row, the first column,
// the row after the last one, and the column after the last one.
t2.prod(0, 0, 1, 3);    // = 2

// Find the smallest element of the columns 1 and 2 in both rows.
t2.prod(0, 1, 2, 3);    // = 1
```

### Good to Know

The most important points come first.

- **Which operations:** `prod` counts some elements twice. This is right only if an element combined with itself stays the same, as for `Min`, `Max`, `Gcd`, `And`, and `Or`. For `Sum`, `prod` gives wrong answers without a warning.
- **Large numbers:** every result must fit the type of the elements. If a sum can be greater than about 2 billion, use `SparseTable<Sum<lng>>` with a `vector<lng>`. A `vector<int>` does not compile there.
- **Valid ranges:** a range or a rectangle must be inside the list or the grid, and must not be empty. Otherwise the program stops at an `assert`.
- **Memory:** the table keeps up to log *n* + 1 values for each element. A million values of type `int` need about 76 MB. A `SparseTable2D` needs far more: a grid of 1000 by 1000 `int` values takes about 323 MB.
- **Printing:** `cout << t` writes the values of the list, separated by spaces. A `SparseTable2D` writes one row per line.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`M`:** the operation, such as `Min<int>`
- **`S`:** the type of the elements, such as `int`

**Symbols in the Last Column:**

- ***cols*:** the number of columns of the grid
- ***n*:** the length of the list
- ***rows*:** the number of rows of the grid

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="74b96fab"><th rowspan="5">SparseTable</th><td><code>SparseTable&lt;M&gt; t(a)</code></td><td>A table for the ranges of the list <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="ba86a80c" data-bound="Q; O(1)"><td><code>t.prod(l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code><br><span class="more">Use it for operations such as <code>Min</code>, <code>Max</code>, and <code>Gcd</code>, where elements may count twice</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="813c7089"><td><code>t.associativeProd(l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code>, combined from left to right<br><span class="more">Use it for operations such as <code>Sum</code>, where each element must count only once</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9ad4f10e"><td><code>t.maxRight(l, pred)</code><br><code class="more">int</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="eaa95441"><td><code>t.minLeft(r, pred)</code><br><code class="more">int</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ce894832"><th rowspan="2">SparseTable2D</th><td><code>SparseTable2D&lt;M&gt; t2(grid)</code></td><td>A table for the rectangles of a grid, whose rows must have the same length</td><td class=time>O(<i>rows</i> <i>cols</i> log&nbsp;<i>rows</i> log&nbsp;<i>cols</i>)<br><span class="more">O(<i>rows</i> <i>cols</i> log&nbsp;<i>rows</i> log&nbsp;<i>cols</i>)</span></td></tr>
<tr data-seen="b10b7dac" data-bound="Q; O(1)"><td><code>t2.prod(x1, y1, x2, y2)</code><br><code class="more">S</code></td><td>The result of the rows <code>x1</code> to <code>x2 - 1</code> and the columns <code>y1</code> to <code>y2 - 1</code><br><span class="more">Use it for operations such as <code>Min</code>, where a cell may count twice and in any order</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`004-sparsetable.hpp`](<../004-sparsetable.hpp>).
3. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
4. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>SparseTable</code></td><td><ol><li><code>SparseTable</code> <span class="more">7–69</span></li></ol></td></tr>
<tr><td><code>SparseTable2D</code></td><td><ol><li><code>SparseTable2D</code> <span class="more">73–115</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS01. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Disjoint sparse tables (row 28), Cartesian trees (row 27) and linear-preprocessing RMQ (row 54) are separate rows. No claim is made that ordinary sparse-table preprocessing is the theoretical minimum for RMQ.

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- An empty range, and an index or range outside the list or grid, reads outside the tables.
- A search with a predicate that breaks its contract ends after `bit_width(n)` steps with a meaningless result.

### SparseTable

- **Input:** An immutable sequence with `0 <= n <= INT_MAX`; empty construction is valid. `M` supplies `S` and an associative `op` under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract) (kept as `m`, passed as `SparseTable(vector<S> a = {}, M mon = {})`). `e` is never called, so a semigroup works and `S` need not be default-constructible.
- **Fields:** The public `v` holds only valid blocks: level `i` has `n - 2^i + 1` entries. The capacities of `v` and of its levels are unspecified, in both tables (user decision 2026-11-12).
- **Methods:**
  - `prod(l, r)` is O(1) on a nonempty `[l, r)` and also requires idempotence. Noncommutative idempotent operations (rectangular bands) are valid, because the two overlapping blocks are combined in order.
  - `associativeProd(l, r)` is O(log(n + 1)), needs only associativity, and combines disjoint blocks left to right.
  - `maxRight(l, pred)` (`0 <= l <= n`) returns the largest `r` in `[l, n]` with `r == l` or `pred(associativeProd(l, r))`; `minLeft(r, pred)` (`0 <= r <= n`) returns the smallest `l` in `[0, r]` with `l == r` or `pred(associativeProd(l, r))`. Both need only associativity.
  - `maxRight` and `minLeft`: `pred` must be deterministic and stay false once a growing range fails it. It is never called on an empty range, so no identity is needed, and it is called at most `bit_width(n)` times, each time on a nonempty range starting at `l` (ending at `r`).
- **Cost:** Build and storage are O(n * log(n + 1)), `prod` O(1), `associativeProd` O(log(n + 1)).
- **Algorithm:**
  - `maxRight` finds the largest length `L <= n - l` with `g(L)`, where `g(L) = L == 0 or pred(associativeProd(l, l + L))` is true on a prefix of lengths. It tries `2^i` for `i` from `bit_width(n) - 1` down, with `acc` the product of the accepted blocks; a step to `L + 2^i` costs one `op` with block `v[i][l + L]`.
  - A failed `2^i` leaves less than `2^i` to gain, so the greedy result is the binary expansion of the largest true length. `minLeft` mirrors it with `v[i][l - 2^i]` on the left of `acc`. Each costs O(log(n + 1)) `op` and `pred` calls. maspypy binary-searches the endpoint over the idempotent `prod` and asserts `check(e)`; the descent needs neither.
- **Why It Works:** Dyadic blocks preserve input order. The overlap duplicates a contiguous aggregate B, so associativity and B·B = B suffice, even without commutativity. `associativeProd` partitions the range into disjoint blocks in order.

### SparseTable2D

- **Input:**
  - A rectangular `rows x cols` grid (fields `rows`, `cols`; `m` is the stored monoid) with `rows * cols <= INT_MAX`. Equal row lengths are asserted once at build, before the empty-grid return, and the size product is checked before narrowing. Grids with zero rows or zero columns are valid and admit no query.
  - `M::op` must be associative, commutative and idempotent (min, max, gcd, and, or), because a 2D rectangle has no canonical operand order and the four overlapping corner blocks repeat cells. No identity or default-constructible `S` is needed. The input grid is copied.
- **Methods:** `prod(x1, y1, x2, y2)` folds the nonempty half-open rectangle `[x1, x2) x [y1, y2)` in O(1) and asserts its bounds once.
- **Cost:** Level `(i, j)` stores the `2^i x 2^j` block folds for every valid top-left corner, row-major with width `cols - 2^j + 1`; total storage is at most `rows * cols * bit_width(rows) * bit_width(cols)` values. Build and storage are `sum over (i, j) of (rows - 2^i + 1) * (cols - 2^j + 1)`, which is O(rows * cols * log(rows + 1) * log(cols + 1)); a query is O(1).
- **Algorithm:** Level `(i, j)` folds the `2^i x 2^j` block at each corner. It is built from `(i, j - 1)` by joining two horizontally adjacent halves, or for `j = 0` from `(i - 1, 0)` by joining two vertical halves, so each entry costs one `op` call.
- **Why It Works:** For `2^i <= x2 - x1 < 2^(i + 1)` the row intervals `[x1, x1 + 2^i)` and `[x2 - 2^i, x2)` cover `[x1, x2)`, and the same holds for columns, so the four corner blocks cover the rectangle exactly, with overlaps that idempotence absorbs. Commutativity and associativity make the combination order irrelevant.

### Printing

- `SparseTable`: `os << t` writes the values `a[0..n)` in order, separated by single spaces (nothing for `n = 0`), in O(n); it needs `os << S`. It replaced the earlier diagnostic layout of every level with inclusive block bounds, which the `debugView` hook (`03-cpp.md`, Printing) now covers: it records the levels `v` as one nested sequence, level `i` holding the folds of the blocks `[j, j + 2^i)`.
- `SparseTable2D`: `os << g` writes the grid, each row's values separated by single spaces and rows separated by newlines, with no final newline (nothing when `rows` is 0, and `rows - 1` newlines when only `cols` is 0, as the grids of `005-prefix_sum.hpp` print), in O(rows * cols). The `debugView` hook records the grid as one nested sequence of rows (`{{}, {}}` for two rows of no columns).

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `queryFast(l, r)` over inclusive `[l, r]` (removed by the 2026-10-13 prune) | `prod(l, r + 1)` |
| `querySlow(l, r)` over inclusive `[l, r]` (removed by the 2026-10-13 prune) | `associativeProd(l, r + 1)` |
| `query(l, r)`, `fold(l, r)` (renamed 2026-10-17) | `prod(l, r)`, `associativeProd(l, r)`; the callable argument is the monoid |
| Flat padded public `v` | per-level `v` holding only valid blocks; read through `prod` and `associativeProd` |

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/004-sparsetable_tester.py` runs the oracle suite `004-sparsetable_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). There are 25 assertion probes in total. Quick mode uses length 4, 2D n * m <= 4 and 10 search rounds; stress uses length 9, 2D n * m <= 9, 150 grids and 300 search rounds.

| Operation | Test | Oracle |
|---|---|---|
| `prod`, `associativeProd`, `<<`, `debugView` | `exhaustive` | Ternary arrays through length 7, all min/max/sum folds, the exact `<<` text and the levels the hook records against direct block minima |
| `<<`, `debugView` (both tables) | `printing` | Literal text of a 3-value table, the empty table, a 2 x 3 grid, a grid of two rows and no columns, and the empty grid |
| Random and sizes | `randomized` | 80 random arrays and powers of two ±1 through 129 |
| Operand order, payloads, runtime state | `noncommutative` | Ordered concatenation and direct affine evaluation, noncommutative idempotent rectangular bands, nondefault elements, ownership, copy and move; a stateful `ArgminByKey{key}` (index of the leftmost smallest key in a runtime array) checked by `prod` and `associativeProd` on every range of 10 (quick) to 250 (stress) arrays; the semigroup structs have no `e` |
| `maxRight`, `minLeft` | `exhaustive`, `randomized`, `noncommutative`, `searchDiscipline` | Every `l` and `r` of every ternary array through length 7 with `sum <= cap` and `sum < cap` for every cap on the nonnegative shift, `min >= t`, `max <= t`, always-false and always-true, against a direct outward scan with `op`; random arrays and powers of two ±1 through 129; string prefix and suffix targets, a range-tagged affine `Chain` that rejects nonadjacent operands and is not default-constructible, `Ends`, stateful `ArgminByKey`; a counting `pred` asserting at most `bit_width(n)` calls, each on a recorded nonempty fold from `l` (to `r`); 5 search probes |
| Cost and size | `opCount` | `associativeProd` on every range of `n` in {0, 1, 2, 3, 7, 8, 9, 63, 64, 65, 300} (80 quick) with an `op`-counting sum: the value and exactly `popcount(r - l) - 1` calls; every table holds `h` levels; `n = 2^16 + 3` against a direct minimum on 200 random ranges (20 quick); probe `oversize` (`2^31` `bool` values) |
| `SparseTable2D::prod` | `grids` | Every ternary grid with n * m <= 8 (all shapes, including 0 x m and n x 0) and every rectangle for min/max/gcd against incremental brute force; 40 random grids up to 20 x 20 with input ownership; shapes 1x33, 33x1, 8x9, 16x16, 17x15, 2x64; `lng` extremes; nondefault payload and the stateful key-array monoid; 10 `grid-*` probes, including `grid-ragged-empty-first` (a ragged grid whose first row is empty), `grid-reversed-rows`, `grid-reversed-columns` and `grid-oversize` (2 rows of `2^30` `bool` values, past `rows * cols <= INT_MAX`) |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-11-12 (DS01).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 25 assertion probes; peak 419 MB. On 2026-11-12 (seed 20261111): 12,500,736 checks per configuration |
| full, GCC 14.4.1 | PASS, 25 assertion probes; peak 419 MB |
| stress, one round | PASS; peak 884 MB. On 2026-11-12 (seed 7): 88,311,413 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode full --seed 20261111      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/004-sparsetable_tester.py' --mode stress --seed 7
```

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

Machine code (2026-12-21, header blob `cc67e48a299c`, base blob `7902badcf540`): printing only against f0deb569368b, 3 builds, 6149 functions identical, 3 printing functions differ, g++-15 15.3.0 -fno-inline

Machine code (2026-12-25, header blob `fba0ab8b2cd1`, base blob `cc67e48a299c`): identical against ed5217f1f54a, 3 builds, 1170 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References inspected on 2026-09-27. Bibliographic mentions of Fischer–Heun are not claims that the original proofs were inspected.

| Source | Use |
|---|---|
| [maspypy sparse_table](https://raw.githubusercontent.com/maspypy/library/main/ds/sparse_table/sparse_table.hpp) | Fetched 2026-11-11: `max_right`/`min_left` by binary search over the idempotent `prod` with `check(e)`; this header descends the levels instead, needing neither idempotence nor `e`. |
| [cp-algorithms: Sparse Table](https://cp-algorithms.com/data_structures/sparse-table.html) | Dyadic preprocessing, disjoint logarithmic folds, overlapping idempotent O(1) query, alternative static RMQ structures. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | RMQ reference. |

## Limits and Handoffs

None.

## Aliases

ST table (OI Wiki: ST 表), RMQ (range minimum query); Library Checker `staticrmq`; 倍增, 稀疏表, 静态区间最值, 区间最值查询, 二维ST表, 可重复贡献.

## History

- 2026-09-27: original DS01 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS01 re-audit: findings 5, 10–12, 14, 17, 19, 20, 23 and 24 (of 24 package findings) addressed in this header; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed (here `SparseTable2D` ragged rows with an empty first row).
- 2026-10-13: prune removed `queryFast` and `querySlow` (cases moved to `query` and `fold`); full passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `query`/`fold` renamed `prod`/`associativeProd`, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 540/548/573 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS01: `maxRight` and `minLeft` added (descent over the levels, no identity); tests added (probes `grid-reversed-rows`, `grid-reversed-columns`, `oversize`, `grid-oversize`, the exact `op` count, the n = 0 level count, `n = 2^16 + 3`) and the descents became `for (int i = h; i-- > 0;)` (user decision); full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: DS01 `/finish`: the capacity of `v` declared unspecified (user decisions), the maspypy source row added; header and tests unchanged.
- 2026-11-27: DS01 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope), the diagnostic-format sentence dropped as already stated there; headers and tests unchanged.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 419 MB) and g++-14 (peak 419 MB), one stress round (peak 884 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `SparseTable2D`'s `<<` prints its rows - 1 line breaks for a grid of zero columns, as one row per line asks, with its test. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the printing stage, whose `Machine code` line above stands for the coverage run.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header is unchanged. The run tables of 2026-11-10 (SUP25) and 2026-11-12 (DS01) left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 43 items and failed none, with all tasks right. After the final review of the same day, a new reader read the 11 changed items and failed 1; the last one read 2 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
