# 008-monotone_stack.hpp — Evidence

Package DS02 (rows 05–08; DS01 owns rows 01–04). The contracts common to rows 01–08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). C01 supplies the verified template, integer aliases and PBDS imports.

## Contracts

### previousSmaller, nextSmaller, previousGreater, nextGreater

All sequence and matrix dimensions fit `int`. `less` is a pure strict weak order; "smaller" means earlier in that order. `strict = true` treats comparator-equivalent elements as not smaller; `strict = false` accepts them. A missing previous index is -1 and a missing next index is n. `previousGreater`/`nextGreater` use `std::greater<T>`. The functions take O(n) time and O(n) space including the returned indices. `nextGreaterDistanceSum(a, strict)` returns `sum over i of nextGreater(a, strict)[i] - i - 1` in `lng` (at most n(n - 1) / 2); with `strict = false` it is POJ 3250's count of the cows each cow sees over strictly shorter ones.

### slidingMinimum, slidingMaximum

`slidingMinimum`/`slidingMaximum(a, k)` return the index of the extremum of each window `[i, i + k)`, with `k > 0` asserted; `k > n` gives no windows. Equivalent extrema use the leftmost index unless `rightmost`. Workspace is O(min(n, k)) plus O(max(0, n - k + 1)) returned indices.

### HistogramRectangle and BinaryRectangle

Plain result records. With no positive rectangle (including empty input), the area is 0, every coordinate is -1, and `height` is 0.

`os << x` writes the fields in declaration order separated by single spaces, `area l r height` for a `HistogramRectangle` (its `lll` area in decimal digits with a leading `-` when negative, since `ostream` has no 128-bit output) and `area top left bottom right` for a `BinaryRectangle`; the empty record prints `0 -1 -1 0` and `0 -1 -1 -1 -1`. The `debugView` hooks (`03-cpp.md`, Printing) record the same fields as one `name: value` line each. Both take O(1) time and space.

### largestHistogramRectangle

Nonnegative `lng` heights (asserted once at entry) and unit-width bars. The `lll` area covers the full domain. The witness is `[l, r) x [0, height)`, and ties take the smallest `(l, r)`. O(n) time and space.

### largestBinaryRectangle and maxZeroSubmatrix

`largestBinaryRectangle(a, value)` takes a rectangular matrix of 0/1 cells, validated once at entry, and `value` in {0, 1}; empty dimensions are allowed. The witness is `[top, bottom) x [left, right)`, and ties take the smallest `(top, left, bottom, right)`. `int` dimensions keep the `lng` area exact. `maxZeroSubmatrix(a)` is the legacy area-only adapter: any nonzero `int` blocks, and the `lng` result widens the old `int` area. Both take O(n * m + n) time, where the `+ n` checks row shapes even when m = 0, and O(m) workspace.

### maximalHistogramRectangles

Nonnegative `lng` heights, asserted once. It returns every maximal rectangle `[l, r) x [0, height)` with `height > 0` (`height = min a[l, r)`, `a[l - 1] < height` when `l > 0`, `a[r] < height` when `r < n`) exactly once as a `HistogramRectangle` with its `lll` area, ordered by `r`, then by decreasing height. At most n results; O(n) time and space.

### maximalBinaryRectangles

The matrix contract of `largestBinaryRectangle`. It returns every all-`value` rectangle that no row or column can extend in any of the four directions exactly once, as `BinaryRectangle`s ordered by bottom, then right, then decreasing height. O(n * m + n) time and O(m) workspace plus the output, which has at most n * m entries (each is reported at its bottom row by at most one popped bar).

### largestBinarySquare and countBinarySquares

The same matrix contract. `largestBinarySquare` returns the largest all-`value` square as a `BinaryRectangle` (area = side^2), ties taking the smallest `(top, left)`, and the empty record when none exists. `countBinarySquares` returns the number of all-`value` squares of every size, which fits `lng` while `n * m < 2^42` (it is at most `n * m * min(n, m)`). Both run the side DP `side(i, j) = 1 + min(up, left, diagonal)` over one row of O(m) state in O(n * m + n).

### countBinaryRectangles and countBinaryRectanglesTotal

The same matrix contract. `countBinaryRectangles` returns an n x m table, `res[h - 1][w - 1]` the number of h x w all-`value` subrectangles (an empty vector for n = 0, n empty rows for m = 0), as CSES 1148 prints it, in O(n * m + n) time and the O(n * m) output. `countBinaryRectanglesTotal` returns their sum in O(m) workspace and asserts `(n + 1) * (m + 1) <= 2^32`, which keeps the total `<= n(n + 1) / 2 * m(m + 1) / 2` in `lng`. `countBinaryRectanglesAreaAtMost(a, k, value)` (ABC420 F) sums the table's entries with `h * w <= k` (0 for `k < 1`) under the same assertion, in O(n * m + n) time and the table's O(n * m) space.

### maxMinTimesSum and maxMinTimesSum2D

`maxMinTimesSum(a)` (UVa 1619) returns the maximum over nonempty `[l, r)` of `min a[l, r) * sum a[l, r)` as a `HistogramRectangle` (`area` in `lll`, `height` the minimum), ties taking the smallest `(l, r)`, and the empty record when every product is 0. It asserts `a[i] >= 0` and `max(a) * sum(a)` within `lll`. For each i the best interval with minimum `a[i]` is its maximal span from `previousSmaller` and `nextSmaller`, because extending a span with nonnegative values never lowers the sum, so `monotone_detail::weightedRectangle(a, a)` checks n spans with prefix sums in O(n).

`maxMinTimesSum2D(a)` (ABC311 G) takes a rectangular matrix with `a >= 0` and `max * total <= LLONG_MAX` (asserted) and returns the best submatrix as a `BinaryRectangle`, ties taking the smallest `(top, left, bottom, right)`. For each row pair it folds column minima and sums and runs `weightedRectangle(min, sum)`, in O(n^2 * m + n) time and O(m) workspace. `weightedRectangle(h, w)` needs `w[j] > 0` where `h[j] > 0`, which column sums of nonnegative cells satisfy, so the best interval for each height is its maximal span; within a row pair its smallest `(l, r)` is the global smallest for that pair.

### largestCheckerboardSquare and largestCheckerboardRectangle

The same binary matrix contract. A checkerboard region has every pair of side-adjacent cells different (Luogu P1169). Xoring cell `(i, j)` with `(i + j) & 1` maps checkerboards to constant regions, so the result is the better of `largestBinarySquare` or `largestBinaryRectangle` for values 0 and 1 on the transformed copy, ties taking the smallest `(top, left, bottom, right)`, and the empty record for an empty matrix. O(n * m + n) time and O(n * m) for the copy.

### Scope

General sliding-window aggregation is row 30 (`030-aggregation_queue.hpp`).

### Correctness and Cost

Each index is pushed and popped at most once. Discarded neighbour and deque candidates are dominated by nearer or better candidates. The histogram stack emits a span for every popped positive bar with `below`, the larger of its two neighbouring heights; the final equal-height representative inherits the full left span, and exactly the spans with `height > below` are maximal (an earlier equal bar has `below = height`). For each threshold `t`, the maximal runs of columns with height `>= t` are exactly the spans with `below < t <= height`. The by-size table therefore adds one run of width `W = r - l` at every height in `(below, height]` (a difference over heights, then two suffix sums over widths turn runs into `W - w + 1` placements per width), and the total adds `W(W + 1) / 2 * (height - below)`. A rectangle emitted at its bottom row is maximal upward, left and right; it is maximal downward exactly when the next row holds a non-`value` cell inside `[l, r)`, checked with that row's prefix counts. The square side DP is the standard largest-square recurrence. The `monotone_detail` helpers cost: `histogram` O(n) time and O(1) beyond the caller's reused stack; `isBinaryMatrix` O(n * m + n); `columnHeights` and `squareSides` O(n * m + n) time and O(m) space; `weightedRectangle` O(n); `matrixRectangle` O(n * m + n) time and O(m) space; `checkerboard` O(n * m + n) plus its two calls of `largest`, and O(n * m) for the copy. Every positive matrix rectangle appears in the histogram at its bottom row. Sequence functions are O(n) time and space; matrix functions O(rows * cols + rows) time and O(cols) workspace.

## Feature-to-Test Map

The Python entry and the C++ oracle suite share the stem under `96-Local Testing/02-Data Structures`; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test (`008-monotone_stack_tester.cpp` group) | Oracle |
|---|---|---|
| Neighbour functions, sliding windows | boundaries group | Ternary arrays through length 7 for all neighbour and window policies |
| Default `rightmost` | boundaries group | `slidingMinimum` and `slidingMaximum` called without the flag on every array with ties and every window, leftmost index expected |
| `largestHistogramRectangle` | histograms group | Quaternary histograms through length 7 against every interval; full `lng` heights and a 100,000-bar plateau |
| `largestBinaryRectangle`, `maxZeroSubmatrix` | matrices group | All shapes through 4x4 with at most 12 cells against every rectangle for both bits; arbitrary legacy blockers |
| Random and generic | random/generic and size-limit groups | 100 random cases, generic comparator equivalence, independent witness validation and complement symmetry; `slidingMinimum` on a half-length window over 65536 equal values (`n * k = 2^31`), leftmost `i` and rightmost `i + k - 1` expected; in full and stress mode, `slidingMinimum` with `n = k = INT_MAX` and `2^30` packed bools and a throwing comparator expects the comparator's exception (the largest admitted size and window); 11 probes |
| `maximalHistogramRectangles` | `exhaustiveFamilies`, `randomFamilies`, `scale` | O(n^2) span enumeration with the maximality test, compared exactly in order, over every histogram with heights 0..3 through length 7; its largest area equals `largestHistogramRectangle`; flat and rising closed forms |
| `maximalBinaryRectangles`, `largestBinarySquare`, `countBinarySquares`, `countBinaryRectangles`, `countBinaryRectanglesTotal` | `families` (from `exhaustiveFamilies`, `randomFamilies`), `identities`, `scale` | `bruteCensus` over every rectangle (O(n^2 m^2) with prefix sums; itself checked against a cell-by-cell count and `bruteMatrix`): the four-direction extension test, order (bottom, right, top), the square tie rule; every matrix through 4x4 with at most 12 cells for both values; 100 random matrices up to 30x30; metamorphic identities (table sum = total, diagonal sum = squares, largest side from the table, complement symmetry, default `value`); all-ones 2000x1500 and staircase-2000 closed forms |
| `nextGreaterDistanceSum` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted` | A direct scan for both `strict` settings and the default, also on strings; every array over {-1, 0, 1} through length 7 (stress 9); flat, rising and falling arrays of 10^5 against closed forms past 2^31 |
| `maxMinTimesSum` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted` | An O(n^2) scan of every interval, the exact record with the tie rule; every array over 0..3 through length 7 and over 0..4 through length 6 (stress 9 and 8; 0..4 reaches tie shapes such as `{2, 4, 1, 4, 1, 4}`); the tight `lll` bound `{LLONG_MAX, LLONG_MAX, 2}`; random values up to 2^59; reversal keeps the value; `{LLONG_MAX, LLONG_MAX}`; plateau and rising 10^5 closed forms |
| `maxMinTimesSum2D` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted`, `binaryExtras` | An O(n^2 m^2) scan of every submatrix; every 0..2 matrix through 4x4 with at most 8 cells (stress 9); random up to 30x30 with values up to 10^8; one row or column equals `maxMinTimesSum`, transposition keeps the value, 0/1 matrices give `largestBinaryRectangle`'s area; `{{INT_MAX, INT_MAX}}`; all-equal 200x150 |
| `largestCheckerboardSquare`, `largestCheckerboardRectangle` | `binaryExtras` (through `families`), `randomAdopted`, `scaleAdopted` | Every rectangle scanned with prefix counts of equal neighbours; the complement gives the same record; near-checkerboards with random flips; 2000x1500 perfect boards of both phases, row and column stripes, constant and empty matrices |
| `countBinaryRectanglesAreaAtMost` | `families`, `identities`, `scaleAdopted` | The brute by-size table summed over h * w <= k for k from `LLONG_MIN` through cells + 1 and `LLONG_MAX`; k >= n * m gives `countBinaryRectanglesTotal`, k = 0 gives 0, k = 1 the cell count; complement and default `value`; all-ones 2000x1500 at k = n * m / 7 against a formula |
| `<<`, `debugView` of `HistogramRectangle`, `BinaryRectangle` | `printing` | Literal text of the empty records, of `largestHistogramRectangle({LLONG_MAX, LLONG_MAX})` (a 65-bit area), of a negative 71-bit area and of `largestBinaryRectangle({{1, 1}, {0, 1}})` |
| New preconditions | probes | 39 probes: `maximal-histogram-negative`, `maximal-histogram-late-negative` and the `value`, cell and ragged probes of `maximal-binary`, `square`, `count-squares`, `count-rectangles`, `total`; `value` -1 and 2 on all seven value-taking functions; negative entries, short and long rows and non-0/1 cells of the adopted operations; `min-sum-overflow` (three `LLONG_MAX`) and `min-sum-2d-overflow` (three `INT_MAX`), `legacy-short-row`, `next-smaller-max-size` (`INT_MAX + 1` packed bools, 256 MiB); 51 in all. The `(n + 1) * (m + 1) <= 2^32` bound needs about 2^31 cells and has no probe |

Quick mode uses histograms through length 4, matrices up to 9 cells, 10 random cases, all-ones 120x90 and staircase 60. Stress uses length 9, all binary matrices through 4x4 (16 cells), 500 random cases and a million-bar plateau.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 752 MB | 0.3 + 0.7 | 16.5 + 1.2 | 20.7 + 7.4 | 889 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 817 MB | 0.2 + 0.8 | 20.0 + 1.1 | 21.7 + 7.2 | 981 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 24.3 + 0.1 | 19.8 + 0.5 | | 752 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 755 MB | 0.1 + 2.2 | 6.3 + 4.1 | 6.6 + 30.9 | 923 MB |

Package runs of 2026-11-12 (DS02; experiment none): GCC 16.2.1 20260810, GCC 14.4.1 20260915 (`CXX=g++-14`), Python 3.14.7, Linux x86-64, i9-11900H. Suites ran one at a time after the DS02 `/finish` mutation campaigns, beside other sessions, so times are indicative. Run times are optimized / checked / ASan-UBSan; quick builds run in 0.14 s (optimized) and 2.5–4.5 s (checked).

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 20261112` | PASS, 3 configurations, 2,515,279 checks, 51 probes; run 3.8 / 26.0 / 64.8 s; MEMORY peak 1238 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 20261112` | PASS; run 9.1 / 41.1 / 143.1 s; MEMORY peak 1151 MB |
| `python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode stress --seed 7` | PASS, 24,160,108 checks; run 20.9 / 83.8 / 274.0 s (ASan-UBSan at 38% of the 720 s limit); MEMORY peak 1634 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --mode full --filter '02-Data Structures/008-monotone_stack.hpp'` | PASS: 23 operations in 23 extractions on g++ and g++-14, 0 failures |
| `python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 008-monotone_stack_tester` | PASS: 23 names, quick run on the extracted build |
| `python3 '96-Local Testing/02-integration.py'` | PASS: 190 standalone and aggregate headers, scalar and available-AVX2 multi-TU builds, workspace; MEMORY peak 1600 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |
| `python3 '96-Local Testing/03-consistency.py' --braces '02-Data Structures/008-monotone_stack.hpp' '96-Local Testing/02-Data Structures/008-monotone_stack_tester.cpp'` | no closing-brace, comment-cap or free-function violations |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 286 MB) and g++-14 (peak 1169 MB), one stress round (peak 1889 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Coverage run (2026-12-20, header blob `ec785b405ded`; `05-testing.md`, Coverage), the stage `008-monotone_stack coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 201 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 105 branches, 16 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 9, 20, 47, 110, 112, 116, 171, 181, 189, 196, 200, 281 and 286, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 105: the failure outcomes of `monotone_detail::isBinaryMatrix`, which only the assertions of `largestBinaryRectangle`, `maximalBinaryRectangles`, `countBinaryRectangles`, `largestBinarySquare`, `countBinarySquares`, `countBinaryRectanglesTotal`, `largestCheckerboardSquare` and `largestCheckerboardRectangle` call.

Mutation sample (2026-12-20, header blob `ec785b405ded`): 50 of 50 killed

## Sources

| Source | Actual reading and use |
|---|---|
| [cp-algorithms: Minimum Stack / Minimum Queue](https://cp-algorithms.com/data_structures/stack_queue_modification.html) | Monotone deque, amortized push/pop and sliding-window extrema. |
| [cp-algorithms: Finding the largest zero submatrix](https://cp-algorithms.com/dynamic_programming/zero_matrix.html) | Row histograms and nearest barriers, equal plateaus, O(rows * columns) time and O(columns) workspace; article update 2022-06-08. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 8 | Sliding windows. |
| [suisen maximum_rectangle](https://suisen-cp.github.io/cp-library-cpp/library/algorithm/maximum_rectangle.hpp), maximum_square; tko919 maximalrect | Half-open witnesses and the zero-count filter for maximal rectangles: `largestBinarySquare`, `maximalHistogramRectangles`, `maximalBinaryRectangles`. |
| [CSES 1148](https://cses.fi/problemset/task/1148), 3413, 3414 | Per-size rectangle table, total squares, total rectangles: `countBinaryRectangles`, `countBinarySquares`, `countBinaryRectanglesTotal`. |
| [OI Wiki: 悬线法](https://oi-wiki.org/misc/hoverline/) (UVa 1619, Luogu P1169) | Max of min times sum, the checkerboard parity xor: `maxMinTimesSum`, `largestCheckerboardSquare`, `largestCheckerboardRectangle`. |
| [OI Wiki: 单调栈](https://raw.githubusercontent.com/OI-wiki/OI-wiki/master/docs/ds/monotonic-stack.md) (POJ 3250) | Sum of next-greater distances: `nextGreaterDistanceSum`. |
| [AtCoder ABC420 F](https://atcoder.jp/contests/abc420/tasks/abc420_f), [ABC311 G](https://atcoder.jp/contests/abc311/tasks/abc311_g) | Rectangles of area at most K; subgrid sum times minimum: `countBinaryRectanglesAreaAtMost`, `maxMinTimesSum2D`. |

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 单调队列/单调栈优化, 单调栈, 单调队列, 悬线法, 滑动窗口最值, 直方图最大矩形, 最大子矩形, 最大全零子矩阵, 下一个更大元素, 单调堆栈; maximal rectangles, 极大子矩形, largest square, 最大正方形, count rectangles, 子矩形计数, 全1子矩形个数, feel good, 区间最小值乘区间和, 棋盘制作, checkerboard rectangle, bad hair day.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit, 11 findings fixed, full and stress passed on g++; the independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-13: DS02 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-10-14: floor check, full (seed 20261014) passed on g++-14.
- 2026-11-07: SUP24 added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); `悬线法` names a related technique answering the same queries, kept as a search synonym (user decision 2026-11-07); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-12: DS02 added `largestBinarySquare`, `countBinarySquares`, `maximalHistogramRectangles`, `maximalBinaryRectangles`, `countBinaryRectangles`, `countBinaryRectanglesTotal` (the histogram helper now reports each span's neighbour floor) and, adopted by user decision after the review, `countBinaryRectanglesAreaAtMost`, `largestCheckerboardSquare`, `largestCheckerboardRectangle`, `maxMinTimesSum`, `maxMinTimesSum2D`, `nextGreaterDistanceSum`. The tests found `maxMinTimesSum2D`'s assert-only locals breaking the `-DNDEBUG -Werror` build (fixed). Mutation campaigns on the pre-adoption and final blobs; gaps closed by tests and a redundant last-row check removed; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish`, header unchanged: the half-length window check and the `next-smaller-max-size` probe closed `AOS 399` and `CR 128`, the largest admitted windows with a throwing comparator `COS 796` and `AOS 398`; DS02 sources recorded; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: mutation record (mewt 4.0.0, whole file, uniform sample of 1253): 451 killed of 500, the open survivors equivalent or untestable (user decision 2026-11-12); tests added by it and an earlier campaign that day: the default-`rightmost` window checks, the `value` -1 and 2 probes, the tight `lll` bound, `legacy-short-row`, the 0..4 tie arrays, the half-length window, `next-smaller-max-size`, the largest admitted windows; full record: `git show 'bfa4ff3:02-Data Structures/Docs/008-monotone_stack.md'`.
- 2026-11-27: DS02 limits recheck: the scope boundary moved from Limits and Handoffs to Contracts (Scope), the legacy `maxZeroSubmatrix` sentence dropped as already stated there; headers and tests unchanged.
