# 032-static_range_queries.hpp — Evidence

Package DS28. New header of free functions and query structs over a fixed array: distinct counts, value frequency, mex, strict majority and threshold frequency. The Contest profile requires no benchmark here (no ISA code, reduction or tuned threshold); the scratch timings under [Benchmarks](#benchmarks) record the constant. Dependencies: `000-monoids.hpp` (`Min`, `MajorityVote`), `002-fenwick.hpp`, `003-segmenttree.hpp`, `017-waveletmatrix.hpp`, `018-persistentsegmenttree.hpp`. Every algorithm is deterministic and exact.

## Contracts

Ranges are zero-based and half-open, `0 <= l <= r <= n`, asserted once per query (offline functions assert every query before answering). Offline functions return answers in query order and accept queries in any order, duplicates and empty ranges included. Values need only the operators named per item; no hashing is used.

### staticRangeCountDistinct

`staticRangeCountDistinct(a, qs)`: for each `(l, r)` the number of distinct values in `a[l, r)`; an empty range gives 0. `T` needs only `<` (equality is `!(x < y) && !(y < x)`); `n < 2^31`.

- Correctness: sorting `(a[i], i)` stably by value gives `prv[i]`, the previous index with an equal value (or -1). Sweeping `r` upward, after positions `< r` are added the Fenwick tree holds +1 exactly at each value's last occurrence before `r`, since adding `i` moves the mark from `prv[i]` to `i`. So `sum(l, r)` counts the values whose last occurrence before `r` is at least `l`, the distinct values of the range.
- Queries are bucketed by `r` with a counting sort (`static_range_queries_detail::byRight`), O(n + q).
- Cost: O(n * log(n)) sort, O((n + q) * log(n)) sweep, O(n + q) memory.

### StaticRangeFrequency

`StaticRangeFrequency<T>(a)`, `count(l, r, x)`: the number of `i` in `[l, r)` with `a[i]` equivalent to `x` under `<`. `x` need not occur in `a` (gives 0). `T` needs only `<`; `n < 2^31`; default construction gives `n = 0`.

- Storage: the pairs `(a[i], i)` sorted by value, then position. `count` is the difference of two lower bounds on `(x, r)` and `(x, l)`. O(n * log(n)) build, O(log(n)) query, O(n) memory.
- The protected helper `lowerIndex(x, i)` is the number of stored pairs before `(x, i)` in that order; `values()` rebuilds `a` in index order from the pairs in O(n) time and space.
- Printing: `os << f` writes `a` in index order, each value through `T`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time and O(n) space; the `debugView` hook (`03-cpp.md`, Printing) records `a` as one sequence.
- Kept beside row 17 `WaveletMatrix::countEqual`, row 16 `MergeSortTree::countEqual` and row 18 `PersistentValueTree::countEqual` as a constant-factor variant (ruling 4 of `duplicates.md`): O(n) words, one pair of binary searches, and only `<` needed.

### rangeMex

`rangeMex(a, qs)`: for each `(l, r)` the least nonnegative integer absent from `a[l, r)`; an empty range gives 0. `T` is a signed or unsigned integer type other than `bool` and the character types (`std::cmp_less` rejects those); values below 0 or at least `n` are ignored, because a range of length at most `n` has mex at most `n`. `n <= 2^29` (the segment tree's size bound).

- Correctness: sweeping `r`, a `SegmentTree<Min<int>>` over values `[0, n)` holds each value's last occurrence before `r` (or -1). `v` is in `a[l, r)` iff `last[v] >= l`, so the mex is the first `v` with `last[v] < l`. `maxRight(0, x >= l)` returns that `v`, or `n` when all of `[0, n)` occur (the range is then the whole array). The predicate holds on `e() = INT_MAX` and stays false once it fails, as `maxRight` requires.
- Cost: O((n + q) * log(n)) time, O(n + q) memory.

### PersistentRangeMex

`PersistentRangeMex(a)`, `mex(l, r)`: the same results as `rangeMex`, online. `T` is as for `rangeMex`; `n < 2^26`, so the reserved `(m + 2) * (bit_width(n) + 1)` pool nodes, for `m` values in `[0, n)`, fit `int` indices. That bound covers the fill build's at most `2 * (bit_width(n) + 1)` nodes and at most `bit_width(n) + 1` path copies per set, so the pool never grows during the sets; ignored values reserve nothing. Default construction gives `n = 0`.

- Version `ver[r]` of a `PersistentSegmentTree<Min<int>>` (filled with -1) is `rangeMex`'s `last` array at `r`; an ignored value reuses the previous version. A query runs `maxRight` on `ver[r]`.
- Printing: the structure keeps no copy of `a` (ignored values leave no trace), so `os << p` writes what it answers instead: the prefix mexes `mex(0, r)` for `r = 1 … n`, separated by single spaces (nothing for `n = 0`), in O(n * log(n)); the `debugView` hook records the same sequence.
- Cost: O(n * log(n)) build and memory (the pool is reserved up front), O(log(n)) per query. Choose it over `rangeMex` when queries arrive online (forced decoding); the offline sweep uses O(n) memory.

### RangeMajority

`RangeMajority<T>(a)`, `majority(l, r, res)`: returns true and stores in `res` the value occurring more than `(r - l) / 2` times (`2 * count > r - l`), or returns false and leaves `res` untouched. An empty range gives false. `T` is default-constructible (`MajorityVote::e()`), ordered by `<` and comparable by `==`, where `==` agrees with the equivalence of `<` (`x == y` iff neither is less); `n <= 2^29`.

- Candidate: the `SegmentTree<MajorityVote<T>>` product over the range. `MajorityVote::op` is not associative, but every bracketing keeps the invariant of [000-monoids.md](000-monoids.md) (`s_y >= count_y - (len - count_y)` for every value `y`), so a strict majority ends as the candidate. `SegmentTree::prod` combines the range's leaves in order under some bracketing (its left and right accumulators), which is all the invariant needs; row 03's associativity requirement is relaxed here on that implementation property, and the majority tests exercise the tree's real bracketings. `StaticRangeFrequency::count` verifies the candidate. Exact and deterministic: O(n * log(n)) build (the sort), O(log(n)) query, O(n) memory.
- The protected static helper `leaves(a)` maps `a` to the `MajorityVote` leaves of the tree.
- Printing: `os << m` and the `debugView` hook are those of its `StaticRangeFrequency`: `a` in index order, O(n) time and space.
- `RangeThresholdFrequency::frequent` with `t = (r - l) / 2 + 1` gives the same answer by another algorithm; both are kept (user decision 2026-11-02).

### RangeThresholdFrequency

`RangeThresholdFrequency<T>(a)`, `frequent(l, r, t)`: every `(value, count)` with `count >= t` in `[l, r)`, by increasing value; `t >= 1` is asserted. `t = 1` lists all distinct values with their counts, and `t > r - l` gives an empty list. `T` needs `<` and an `==` that agrees with its equivalence (`WaveletMatrix` deduplicates with `unique`); `n < 2^31`.

- Correctness: in sorted order, a value with count `c >= t` fills a block of `c` consecutive ranks, which contains a rank `k` with `k % t == t - 1`, so the candidates are `kth(l, r, k)` at such ranks. One `WaveletMatrix::descend` on a candidate gives both the count below it and its own count (the run it leaves); the scan reports it when its count is at least `t` and jumps to the first sampled rank after its block, so every candidate block is visited once. The rank counter is `lng`, so the jump cannot overflow.
- Cost: O((1 + min(d, (r - l) / t)) * log(n)) per query for `d` distinct values in the range, with at most `(r - l) / t` reported pairs; the wavelet matrix takes O(n * log(n)) build and O(n * log(n)) bits. The scan relies only on `descend`, row 17's public helper with its contract in [017-waveletmatrix.md](017-waveletmatrix.md) (user decision 2026-11-02). The candidate's rank is recomputed by `lowerRank` (one binary search per candidate, dominated by the descents) instead of read from the address `kth` returns, an undocumented internal. A k-majority query (count above `(r - l) / k`) is `t = (r - l) / k + 1`.
- Printing: `os << t` writes `a` in index order through `WaveletMatrix::access`, separated by single spaces (nothing for `n = 0`), in O(n * log(n)); the `debugView` hook records `a` as one sequence.

### PersistentRangeMexLite

`PersistentRangeMexLite(a)`, `mex(l, r)` in `032-static_range_queries_lite.hpp` (`03-cpp.md`, Lite Forms): the Lite form of `PersistentRangeMex`, with its algorithm, domain and results (`T` an integer type other than `bool` and the character types, ignored values below 0 or at least `n`, `n < 2^26`) and the same bounds: O(n * log(n)) build and memory, O(log(n)) per query. 33 lines as `grab` prints it, the hook not counted.

- Storage: a persistent tree over the values `[0, n)` in three parallel arrays `lc`, `rc` and `last` (the left child, right child and the minimum last occurrence of the node's values). Node 0 is the all-absent tree of every size (its children are itself, `last = -1`), so no fill build is needed and an ignored value reuses the previous version, as in the full type. `set` copies the path to the value's leaf, O(log(n)) new nodes.
- `mex` descends from `ver[r]` to the first value whose last occurrence is below `l`, going left whenever the left child holds one; when the whole tree has every value at or above `l` the descent ends at the last leaf and returns `n`, as `maxRight` does in the full type.
- Kept: the bounds assertion of `mex` and the size assertion of the constructor (it keeps the node indices within `int`). Left out: the default constructor (an empty vector gives `n = 0`), the up-front pool reserve of the full type (the arrays grow by `push_back`, amortized O(1) per node), and `<<`, which the hook repeats (Printing). The struct is not a template, like the full type; the constructor's element type `T` is its template parameter, without a default.
- Printing: the `debugView` hook of the full type on the form's fields, the prefix mexes `mex(0, r)` for `r = 1 … n`, with the same text as the full type.

### RangeMajorityLite

`RangeMajorityLite<T>(a)`, `majority(l, r, res)` in `032-static_range_queries_lite.hpp`: the Lite form of `RangeMajority`, with its algorithm, domain and results (`T` default-constructible, ordered by `<` and comparable by an `==` that agrees with it, `n <= 2^29`; `res` untouched on false, an empty range false) and the same bounds: O(n * log(n)) build, O(log(n)) per query, O(n) memory. 31 lines as `grab` prints it, the hook not counted.

- Candidate: the Boyer–Moore vote (`vote`, the `MajorityVote::op` of [000-monoids.md](000-monoids.md) with an `int` count) folded over the range's nodes of a bottom-up tree of `2 * n` nodes, leaves at `n + i`. The iterative query visits disjoint nodes whose union is `[l, r)`; the vote keeps the invariant `s_y >= count_y - (len - count_y)` under every bracketing and order, so a strict majority ends as the candidate, as in the full type.
- Verification: the pairs `(a[i], i)` sorted by `pair`'s order (`T`'s `<`, then the index; C++20 synthesizes it from `<` alone), and the candidate's count is the difference of two lower bounds on `(x, r)` and `(x, l)`, the full type's `StaticRangeFrequency::count`.
- Kept: the bounds assertion of `majority` and the size assertion of the constructor. Left out: the default constructor (an empty vector gives `n = 0`) and `<<`, which the hook repeats (Printing).
- Printing: the `debugView` hook of the full type on the form's fields, `a` in index order read from the leaves, with the same text as the full type.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `RangeThresholdFrequency::frequent`: visits the ranks `t - 1, 2 * t - 1, ...` of `[l, r)`, jumping past each value's whole run.
  - Guard, `for (lng k = lng(t) - 1; t > 0 && k < r - l;)`: with `NDEBUG` a `t <= 0` returns an empty list instead of dividing by `t = 0` or stepping `k` backwards for `t < 0`; with assertions on, `t >= 1` holds and `t > 0` is always true. The probes `frequent-zero-threshold` and `frequent-negative-threshold` stop at the `assert` first.

### Aliases

- Static range frequency (Library Checker `static_range_frequency`): `StaticRangeFrequency::count`. Distinct count (`static_range_count_distinct`, ei1333 `static-range-count-distinct`): `staticRangeCountDistinct`.
- k-majority and Misra–Gries frequent elements: `frequent` with `t = (r - l) / k + 1`. All-distinct test: `staticRangeCountDistinct == r - l`.
- Online distinct count: row 18 `PersistentDistinctCount` (online, kept by user decision 2026-10-27).

Search aliases (SUP24, grab --find): 主元素问题, 线段树与离线询问, 区间数颜色, 区间不同数个数, 区间出现次数, 区间mex, 区间绝对众数, 区间频率.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/032-static_range_queries_tester.cpp`, entry `032-static_range_queries_tester.py` (driver `_00_contest_runner.py`; optimized, checked and ASan/UBSan builds; 34 assertion probes). BF is a brute force over the range with an ordered map or a direct count; the literal hand cases check the brute forces themselves. Seven deliberately broken scratch copies of the header (truncated mex values, an off-by-one majority test, wrong `frequent` ranks and others) all failed the tester (2026-11-02).

| Operation | Groups | Oracle |
|---|---|---|
| `staticRangeCountDistinct` | hand, edges, exhaustive (`int`, `string`, a key with only `<`, a point struct), random, scaleGeneric | literals; BF; Mo's algorithm at scale |
| `StaticRangeFrequency::count` | the same groups; `x` below all, above all, between values, absent, present | BF; an offline prefix sweep at scale |
| `rangeMex` | hand, edges, mexExhaustive (`int`, `lng`, `uint`, `ulng` with -1, 2^32 + 1, `LLONG_MIN`, `UINT_MAX`, `ULLONG_MAX`, values at `n - 1`, `n`, `n + 1`), randomMex (six profiles), scaleMex | BF; Mo's algorithm with sqrt blocks at scale |
| `PersistentRangeMex::mex` | as `rangeMex`, plus default construction and `n = 0` | the same |
| `RangeMajority::majority` | hand, edges, exhaustive, random (`int`, `lng`, `string`, point struct; dominant value at 50, 51, 60, 70, 95%), scaleGeneric samples | BF; a counting tally at scale; `res` checked untouched on false |
| `RangeThresholdFrequency::frequent` | the same; exhaustive tries every `t` in 1 … len + 1; random tries `t` in {1, 2, len/3 + 1, len/2, len/2 + 1, len, len + 1, `INT_MAX`} | BF; a counting tally at scale |
| `PersistentRangeMexLite::mex` | `lite`: the literal, edge (`n = 0`, values beyond 32 bits and the sign bit), mexExhaustive, randomMex and scaleMex cases of `PersistentRangeMex`, through the same functions templated over the type | the same |
| `RangeMajorityLite::majority` | `lite`: the literal, edge, exhaustive (`int`, `string`, point struct), random and scaleGeneric cases of `RangeMajority`, through the same functions templated over the type | the same |
| `<<`, `debugView` of the four structs | `printing` | Literal text of a small value of each (`string` and `Pt` values, a negative value, a value at or above `n` that `PersistentRangeMex` ignores) and of each empty value |
| `debugView` of the two Lite forms | `lite` | The full types' literal text and the full types' own hook output on the same value, and `{}` for an empty value |
| Preconditions | probes: `l > r`, `r > n`, `l < 0` for every operation, the Lite forms included (`lite-*`), and `r > n = 0` for both forms; `t = 0` and `t = -1` for `frequent`; `2^26` values for both persistent forms (`persistent-size`, `lite-persistent-size`) | checked build aborts |

Arrays: tiny and wide alphabets with extremes, one dominant value, all equal, sorted, reversed, runs, permutations of `0 … n - 1` and gapped `0 … k`. Queries: random order with duplicates, empty ranges, `l == r == n`, full, prefix, suffix and short ranges.

Modes: quick runs exhaustive lengths up to 4, 10 random rounds per type and profile with `n <= 24`, and a scale test at n = q = 1000. Full runs exhaustive lengths up to 6 (mex up to 5 over 6 values), 60 generic and 100 mex rounds with `n <= 64`, and scale n = q = 2 · 10^5. Stress runs exhaustive lengths up to 7 (mex 6), 400 and 600 rounds with `n <= 160`, and scale n = 5 · 10^5, q = 10^5; the ASan build runs 1/8 of the rounds at n = q = 2 · 10^5. The checked build's scale tests use n = 3000 in full and stress, since debug `lower_bound` is linear. `mexExhaustive` also covers `int8_t` with -128, -1 and 127.

## Benchmarks

Scratch timing only, not a gate. Conditions: 2026-11-02, AMD Ryzen AI 9 HX 370 (WSL2), `g++` 16.0.1 `-std=gnu++20 -O2`, one run, n = q = 5 · 10^5, uniform values in `[0, σ)` and uniform ranges from `mt19937` seed 1. Each time includes the build, and every answer is summed so the work stays live.

| Operation | σ = 10^9 | σ = 1000 | σ = 2 |
|---|---|---|---|
| `staticRangeCountDistinct` | 51 ms | 56 ms | 50 ms |
| `StaticRangeFrequency` (build + q counts) | 135 ms | 127 ms | 113 ms |
| `rangeMex` | 39 ms | 46 ms | 58 ms |
| `PersistentRangeMex` | 21 ms | 325 ms | 298 ms |
| `RangeMajority` | 194 ms | 207 ms | 266 ms |
| `frequent`, `t = max(1, (r - l) / 4)` | 797 ms | 306 ms | 35 ms |

The `PersistentRangeMex` and `frequent` rows are from a rerun after the review changes (pool reserve, block jump). Peak memory was 132 MB; the Library Checker limit for both problems is 5 s.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 1292 MB; optimized 0.2 + 13.4 s, checked 60.1 + 12.9 s, ASan-UBSan 51.9 + 65.1 s; MEMORY peak 1962 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 1279 MB; optimized 0.1 + 13.4 s, checked 62.7 + 16.3 s, ASan-UBSan 64.0 + 85.6 s; MEMORY peak 1941 MB |
| `01-run.py --mode quick` | Optimized 72.9 + 0.2 s, checked 57.3 + 9.0 s; MEMORY peak 1284 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 1290 MB; optimized 0.1 + 17.7 s, checked 29.2 + 15.6 s, ASan-UBSan 30.4 + 49.6 s; MEMORY peak 1243 MB |

Latest per-header runs, in the optimized, checked and ASan/UBSan builds. The maintainer gate of 2026-11-03 did not record counts; the counted rows are the contributor's run of 2026-11-02 on Linux x86-64 (AMD Ryzen AI 9 HX 370, WSL2), GNU++20, CPython 3.14.4. MEMORY peaks cover the whole runner scope, compiles included; the test binaries stay under 170 MB.

| Command | Result |
|---|---|
| 2026-11-03 maintainer gate `merge_pr.py gates 1`: quick, full on g++ and g++-14, `02-integration.py --sanitizers` | PASS (counts not recorded) |
| 2026-11-03: `03-consistency.py`, `plan.py check` (same gate) | No errors; `plan.py doctor --fix` declared the DS05 prerequisite for the `000-monoids.hpp` include |
| 2026-11-02: `032-static_range_queries_tester.py --mode quick` | PASS, 2 configurations, 478,667 checks (optimized), 478,424 (checked), 24 assertion probes; MEMORY peak 805 MB |
| 2026-11-02: `032-static_range_queries_tester.py --mode full --seed 20261102` (`g++` 16.0.1) | PASS, 3 configurations; 8,584,909 checks (optimized and ASan), 4,240,709 (checked); MEMORY peak 955 MB |
| 2026-11-02: `CXX=g++-14 032-static_range_queries_tester.py --mode full --seed 20261102` (g++-14 14.3.0, floor) | PASS, the same check counts; MEMORY peak 860 MB (pre-flight) |
| 2026-11-02: `032-static_range_queries_tester.py --mode stress --seed 7` | PASS, 3 configurations; 29,103,590 checks (optimized), 21,409,440 (checked), 25,753,609 (ASan); MEMORY peak 955 MB |
| 2026-11-02: `02-integration.py` | PASS, 185 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace; MEMORY peak 1540 MB |
| 2026-11-02: `03-consistency.py --braces` on the header and tester | No closing-brace, comment-cap or free-function violations |

```bash
python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode quick
python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 20261102
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 20261102
python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py' --braces '02-Data Structures/032-static_range_queries.hpp' '96-Local Testing/02-Data Structures/032-static_range_queries_tester.cpp'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 2224 MB) and g++-14 (peak 2252 MB), one stress round (peak 941 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 the precondition probe `lite-persistent-size` was added, which kills the Lite mutant 32 (the size assertion of `PersistentRangeMexLite` removed), and the full runs, the stress round and extraction `testers` were rerun with it and passed.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the loop of `RangeThresholdFrequency::frequent` is tagged as the guard of a threshold below 1, with its item under Internals, and the probe `persistent-size` checks the size assertion of `PersistentRangeMex`. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, the coverage run and the mutation stage, the header's tokens unchanged since its sample. A second run (`07-checks.py --only`, the same day) resampled from master the mutation records that named an earlier text differing only in comments or layout, since `04-mutation.py check` takes only the current text; the lines above are its. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `f5b0e276f790`; `05-testing.md`, Coverage), the stage `032-static_range_queries coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 110 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 44 branches, 9 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 23, 55, 103, 109, 133 and 162, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 13: a size assertion whose failing input the tester does not build: 2^31 values, 2 GB and more; line 82: a size assertion whose failing input the tester does not build: over 2^29 values of an integer type wider than a character, 1 GB and more; line 164: the outcome `t <= 0` of `RangeThresholdFrequency::frequent`, which its assertion `t >= 1` excludes before the loop.

Coverage run (2026-12-21, lite blob `214b5ee39bd5`; `05-testing.md`, Coverage), the stage `032-static_range_queries coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 48 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 23 branches, 4 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 13, 18, 51 and 58, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Mutation sample (2026-12-21, lite blob `214b5ee39bd5`): 49 of 50 killed; equivalent: 218 `i != n` in the constructor of `PersistentRangeMexLite`: i counts up from 0 by one to a bound that is never negative
Mutation sample (2026-12-21, header blob `f5b0e276f790`): 48 of 50 killed; equivalent: 135 dropping `res.reserve(a.size())` in `leaves`: capacity only, the same values are pushed; 538 `i != a.wm.n` in `RangeThresholdFrequency`'s debugView: i counts up from 0 by one to a bound that is never negative

## Sources

| Source | Actual reading and use |
|---|---|
| Library Checker `static_range_count_distinct`, `static_range_frequency`, `majority_voting` (task statements and `info.toml`) | Statements and limits; `majority_voting` has point updates and stays outside the row. |
| ei1333 `other/static-range-count-distinct.hpp` | The offline Fenwick sweep over last occurrences. |
| maspypy `ds/static_range_frequency.hpp` | Position lists per value (a hash map there; a sorted pair array here, which needs only `<`). |

The completeness sweep fetched these on 2026-11-02 ([00-sources.md](00-sources.md#fetched-2026-11-02-ds28-sweep)). The mex sweep, both mex structures, the majority verification and the threshold sampling argument were written from the contracts above.

## Limits and Handoffs

- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions) (user decision 2026-11-02): the all-distinct test and the k-th missing value. Weighted distinct sum, closest equal pair, exact-`k` frequency counts and xored mex are planned Esoteric row 73 (`staticRangeDistinctSum`, `staticRangeClosestEqual`, `staticRangeCountValueEqualsFrequency`, `RangeXoredMex`), and `RangeMexChange` row 71.
- Violated preconditions under `NDEBUG`: an out-of-range query bound makes `byRight` index outside its bucket array, so the offline functions are undefined there, not merely meaningless; judges keep assertions, so the asserts catch it. `PersistentRangeMex::mex` with a bad `r` reads `ver[r]` out of bounds the same way, and a constructor with `n` above about 7.7 · 10^7 (beyond the `2^26` bound) overflows the `int` reserve size. `frequent` with `t <= 0` returns an empty list through its loop guard, and the start rank is computed in `lng`, so `t = INT_MIN` does not overflow; a scratch `-O0 -DNDEBUG -fsanitize=undefined` probe of `t = 0`, `-1` and `INT_MIN` terminated without a report on 2026-11-02.
- `rangeMex` and `RangeMajority` inherit the `2^29` size bound of `SegmentTree`, and `PersistentRangeMex` is limited to `2^26` by its pool indices. These limits do not matter at contest sizes, and no test reaches them.
- Integer types: `bool`, `char` and `char8_t` are rejected at compile time (checked by the `/finish` audit, 2026-11-02); `int8_t`, `int`, `uint`, `lng` and `ulng` are tested; `int16_t`, `uint16_t` and `__int128` compile but are untested.
- The 7 scratch mutants, the `NDEBUG` probes and the timing table were one-off scratch runs with no committed driver.
- API names (`count`, `mex`, `majority` with a `bool` status, `frequent` returning `(value, count)` pairs) kept by user decision 2026-11-02.
- `00-Guidelines/Ledgers/library-checker-coverage.json`: `majority_voting` now targets rows 00, 03 and 16 and `point_set_range_frequency` row 16 only, since row 32 has no point update (user decision 2026-11-02).
- No `97-Online Testing` solution uses this header yet, and the Library Checker problems named above were not submitted (`01-principles.md`, Scope Discipline).

## History

- 2026-11-02: DS28 first implementation; tester follow-ups fixed (type requirements of `RangeMajority` and `RangeThresholdFrequency`, `lng` rank counter in `frequent`); the review's 6 findings and 5 nits fixed (among them the `NDEBUG` loop on `t <= 0`, the majority proof from the bracketing invariant, the pool reserve, the mex type domain with an `int8_t` case, `frequent` jumping past each block); 7/7 scratch mutants caught; quick, full (seed 20261102) on g++ and g++-14, stress (seed 7) and `02-integration.py` passed.
- 2026-11-02: `/finish` audit, 3 defects and 2 nits fixed (`t = INT_MIN` start rank, `n <= 2^29` wording, pool reserve only for values in `[0, n)`), limits recorded; user decisions on the `descend` contract in row 17, the API names and the Library Checker ledger; diff review, 4 nits fixed; quick, full (seed 20261102) on g++ and g++-14, stress (seed 7), row 17 quick, `02-integration.py` and `03-consistency.py` passed.
- 2026-11-03: maintainer `/merge-pr 1`: `03-consistency.py` and `plan.py check` results recorded, the clone-specific limit dropped (SUP17/SUP18/SUP19's note keeps the follow-up); row 17 lists and tests `descend` and `lowerRank`, which `frequent` uses; the gate passed quick, full on g++ and g++-14 and `02-integration.py --sanitizers`.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
