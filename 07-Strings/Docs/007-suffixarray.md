# 007-suffixarray.hpp — Evidence

`007-suffixarray.hpp` implements the Basic suffix-array row. Construction runs SA-IS (`sais` from `012-sais.hpp`, [012-sais.md](012-sais.md)) on order-preserving symbol codes, then derives inverse ranks and the LCP array (`lcpArray`, Kasai, same header); the static builder `SuffixArray<T>::doubling` keeps stable counting-sort prefix doubling as a second, independent algorithm. Exact LCE and accelerated pattern search reuse the verified Data Structures `SparseTable`; callers may omit RMQ to keep linear memory. Two-input longest common substring, longest repeated substring (at least `k` overlapping occurrences) and longest disjoint repeat return deterministic witnesses.

## Contracts

### SuffixArray, longestCommonSubstring

- `SuffixArray<T>` owns a `vector<T>` for integral `T` and keeps the symbols' ordinary signed or unsigned order without narrowing. A brace list (`SuffixArray<int> x({0, 1})`, `x.patternRange({0})`) selects the `initializer_list<T>` overloads, so lists starting with a literal `0` are not ambiguous with `string_view`. `SuffixArray(string_view)` and deduction from `string` or C strings use `T=int` and unsigned byte order, NUL and bytes 128–255 included. A C string ends at its terminating NUL; pass an explicit `string_view` length for embedded NUL.
- Input length `n < INT_MAX`. `sa` holds exactly the `n` nonempty suffix starts, `rank[sa[k]]=k`, and `lcp[k]=LCP(sa[k],sa[k+1])` has `max(0,n-1)` entries. Construction is sentinel-free, reserves no input value, and accepts empty input.
- Construction codes the symbols (`suffixarray_detail::alphabetCodes`). When `max - min < max(4n, 256)` (every byte text; the bound is also capped at `INT_MAX - 1`) it subtracts the minimum in O(n), giving codes in `[0, max - min]`; otherwise `compressAlphabet` sorts positions in O(n * log(n+1)). The user confirmed this refinement of the omission decision (which named `compressAlphabet` for generic `T`) on 2026-10-19 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). The cutoff is measured (Benchmarks): shifting stays faster up to about `8n` at `n = 10^6`, and `4n` keeps the three SA-IS bucket arrays at about `12n` ints. SA-IS then takes O(n + upper) = O(n) time and workspace, inverse ranks O(n), and `lcpArray` (Kasai) O(n) time and workspace, rebuilding the inverse ranks it needs. Without RMQ, byte and dense-range construction is therefore O(n).
- `SuffixArray<T>::doubling(s, with_rmq = true)` returns the same object (`text`, `sa`, `rank`, `lcp`, RMQ configuration) built by one comparison sort of the symbols, then stable radix doubling until all ranks differ: O(n * log(n+1)) time, O(n) workspace. It is an independent algorithm, the oracle of `12` and `14`, and a choice for callers with many short random texts (Benchmarks). Brace lists work through its `vector<T>` parameter; the caller converts byte strings (unsigned order).
- Default construction builds RMQ in O(n * log(n+1)) time and stored space. Pass `false` as the second constructor argument for O(n) storage, then call `buildRmq()` if LCE becomes necessary; repeated `buildRmq()` calls are valid. Queries perform no hidden lazy mutation.
- `lce(i,j)` is exact and requires RMQ and `0 <= i,j <= n`. It returns `n-i` when `i==j` and zero when exactly one argument is the empty suffix `n`. `substringLce(l,r,a,b)` takes half-open intervals, empty ones included, and caps the suffix answer at both interval lengths. Both cost O(1).
- `patternRange(pattern)` returns ranks `[l,r)` in `sa`, so `sa[l..r)` lists the occurrences in suffix order; an absent pattern has `l==r`. An empty pattern returns `[0,n)`: boundary occurrence `n` has no `sa` entry. A query costs O(m+log(n+1)) with RMQ and O(m * log(n+1)) without, `m` being the pattern length. The byte overload uses O(m) conversion storage; the integer overload uses constant query workspace and requires the index's symbol type; the `initializer_list` overload copies the list (O(m)).
- `longestRepeated(k = 2)` returns `{start,length}` of the longest substring with at least `k >= 1` (asserted) occurrences, overlaps allowed. `k = 1` gives the whole text `{0,n}`; no answer, `k > n` included, gives `{0,0}`. Equal lengths select the lexicographically smallest substring, then its earliest start. It takes the maximum over windows of `k-1` adjacent LCP entries of the window minimum with a monotonic deque, then scans the selected LCP group: O(n) time, O(min(k, n)) deque workspace, no RMQ.
- `longestRepeatedDisjoint()` returns `{first,last,length}` of the longest substring with two non-overlapping occurrences (`last - first >= length`), choosing the lexicographically smallest one; `first` and `last` are its earliest and latest starts. No answer gives `{0,0,0}`. It binary-searches the length, each probe scanning LCP groups for the start spread: O(n * log(n+1)) time, O(1) workspace, no RMQ.
- `longestCommonSubstring(a,b)` returns `{start_in_a,start_in_b,length}`, or `{0,0,0}` with no common symbol. Ties choose the lexicographically smallest common substring, then its earliest start independently in each input. Both vectors must use the same integer type; byte overloads use unsigned byte order. It requires `n+m+1 < INT_MAX`, codes the concatenation with `alphabetCodes` (shifted by the union minimum, or sorted when the union range is at least `max(4(n + m), 256)`), adds one so that a fresh separator zero is smaller than every symbol, and builds the joined index with the tested constructor without RMQ. Time is O(n+m) for bytes and dense ranges and O((n+m) * log(n+m+1)) otherwise; storage and workspace O(n+m).
- `rmq` is a `SparseTable<Min<int>>` over `lcp` (the `000-monoids.hpp` preset, also used by `SubstringOrder` in `022-lexicographic_queries.hpp`). Fields are read-only after construction; replace the object to change its input. Copy and move destinations keep their indexes; assign a valid object to a moved-from one before querying it. The construction helpers work on owned fields: `build(with_rmq)` (codes and SA-IS over the owned text) requires only `n < INT_MAX`; `buildIndex(with_rmq)` (inverse ranks, LCP and RMQ) requires `sa` to be the suffix array of `text`. Codes compare through `ulll` differences: for every integral `T` up to 128 bits, `bool`, signed extremes and `__int128` included, `ulll(x) - ulll(min)` is the exact difference, and dense codes stay below `INT_MAX - 1`.

Correctness: both codings are strictly increasing maps of the symbols (a shift, or ranks among the distinct values), so suffix order, LCPs and every derived answer are unchanged; SA-IS correctness is argued in [012-sais.md](012-sais.md). For `doubling`, at width `k` each rank describes the first `k` symbols of its suffix. Suffixes of length at most `k` have a missing second rank, smaller than every real rank; listing those starts first, then subtracting `k` from the current suffix order where possible, sorts all starts by second rank, and a stable counting sort on first ranks then sorts the rank pairs. Consecutive unequal pairs receive consecutive ranks, preserving equality and lexicographic order for width `2k`. The width eventually covers every suffix, and unique ranks permit early termination. Missing ranks use the internal value `-1`, never a text symbol; width and index calculations avoid overflowing signed sums.

`lcpArray` (Kasai) scans starts in text order. Removing a common leading symbol lowers the known adjacent-suffix LCP by at most one, and the lexicographic neighbors of the shortened suffix share at least that remaining prefix, so the carried lower bound is valid and the total extension work is linear. All suffixes sharing a prefix form a contiguous lexicographic interval, so the LCP of two suffixes is the minimum adjacent LCP between their ranks, which the sparse table answers exactly.

Pattern binary search keeps an anchor suffix with the largest prefix match so far. If the next suffix diverges from the anchor before that matched prefix ends, suffix-rank order decides its comparison with the pattern; otherwise matching resumes at the known prefix length and every successful comparison increases the best match. Each bound search uses O(log(n+1)) RMQs and at most O(m) successful symbol comparisons, plus one terminating comparison per binary-search step.

A substring with at least `k` occurrences is a common prefix of `k` consecutive suffixes in `sa`, whose LCP is the minimum of the `k-1` adjacent LCP entries between them; the best window minimum is the maximum length, and the first best window is the lexicographically smallest. Non-overlapping repetition of length `L` is monotone in `L` (shorten both occurrences) and holds exactly when some group of suffixes with pairwise LCP `>= L` has start spread `>= L`. For common substrings, all suffixes with a given prefix form a contiguous group, and a group containing both inputs has an adjacent ownership change. The fresh separator occurs once, so a matching prefix of distinct starts cannot cross the first input's boundary, and the largest adjacent LCP across an ownership change is the common-substring maximum. Scanning in suffix order selects the smallest maximal substring; scanning its whole LCP-connected group selects the earliest witness positions.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| Kasai loop inside `SuffixArray::build` (second implementation; prune, 2026-10-13) | `lcpArray(text, sa)` from `012-sais.hpp`; same `lcp` values |
| Prefix doubling as the default construction (2026-10-19, omission sweep) | `SuffixArray<T>::doubling(s, with_rmq)`; the constructors use SA-IS |
| `build(bytes, with_rmq)` byte flag and its `[0, 256)` precondition (2026-10-19) | `build(with_rmq)`: bytes always take the dense shift |

### Printing

`<<` writes `sa` in order, apart by one space (nothing for an empty text), in O(n); the `debugView` hook records `text`, `sa`, `rank` and `lcp`, and leaves out the RMQ, which `lcp` determines.

### Lite Forms

`007-suffixarray_lite.hpp` holds three forms over `S`, a `string` (bytes unsigned) or a vector of integers. All rank the symbols by sorting (`char` symbols are their own codes) and run `saisLite`, the SA-IS of row `12` without its direct sort of short inputs, so their bounds are those of the full operations except that a dense integer range is sorted too, O(n * log(n + 1)).

- `SuffixArrayLite<S>`: `text`, `sa`, `rank`, `lcp` and `lce`, with the sparse table of `lcp` written out as `rmq`. Left out: the constructor flag `with_rmq` with `build` and `buildRmq`, the brace-list constructors, `doubling`, `substringLce` (the minimum of `lce` and both lengths), `longestRepeated` and `longestRepeatedDisjoint`.
- `patternRangeLite(text, sa, pattern)`: `patternRange` by plain binary search, O(m * log(n + 1)), the full type's bound without RMQ; the O(m + log(n + 1)) search needs `lce` and does not fit in 88 lines with the construction.
- `longestCommonSubstringLite(a, b)`: the full function's algorithm and ties.

`codesLite` and `saisLite` stand byte for byte alike in the forms of `07`, `14` and `29`, so forms pasted together keep one copy.

### Scope

- SA-IS belongs to ST06 (`012-sais.hpp`); DC3 and a small-input dispatch are not adopted ([00-notes.md](00-notes.md)). Generalized indexes and common substrings of arbitrarily many inputs belong to ST11 (`028-multiple_string.hpp`); distinct-substring counting and kth queries to ST04 (`010-suffixautomaton.hpp`) and ST09 (`022-lexicographic_queries.hpp`); suffix trees and dynamic indexing to their own rows. No Basic suffix-array feature is deferred to those packages.

## Feature-to-Test Map

Runnable entry: [007-suffixarray_tester.py](<../../96-Local Testing/07-Strings/007-suffixarray_tester.py>), with the actual-header [C++ suite](<../../96-Local Testing/07-Strings/007-suffixarray_tester.cpp>).

| Feature/domain | Independent verification |
|---|---|
| SA, inverse ranks and LCP (`lcpArray`), SA-IS constructors, direct `build` and `doubling` | Direct lexicographic suffix sorting and direct symbol-by-symbol LCP and LCE for both builders, with and without RMQ, and `build(false)` on a text assigned to a default object; all ternary texts through lengths 5/7/8 in quick/full/stress, every random case, brace-list `doubling`. |
| Exact LCE and substring caps | Every pair of suffix starts including `n`; every pair of half-open substrings for lengths through 5; seeded random interval pairs at larger sizes. |
| Byte, dense and sparse integer alphabets | Embedded NUL, ascending and descending 256-byte alphabets, random bytes, signed and unsigned 64-bit extremes, `__int128` extremes, signed char and `vector<bool>`. Both sides of the code boundary `max(4n, 256)`, each checked through the coding's `upper` and the full oracle: `lng` range 255 and 256 at `n = 5`, `ulng` at the top, `int` range 1199 and 1200 at `n = 300` with a permutation text and a single spike, `__int128` near its minimum and across its full range, empty input; a cutoff off by one fails the quick suite. Constructors deduced from strings, views and literals. |
| Pattern interval and acceleration | Direct suffix and pattern scans for every substring of short inputs, empty, absent and extreme patterns, random patterns, with and without RMQ; unary patterns half the text length and longer than the text; brace-list texts and patterns starting with `0` for `int` and `lng` (a compile-time ambiguity regression). |
| Longest repeated (k), disjoint repeat | Direct enumeration of every distinct substring with its sorted occurrence starts, longest first and lexicographic within a length: `k = 2` for every case, every `k` in `1..n+1` and the disjoint variant for `n <= 24` (all exhaustive ternary texts, binary random texts); unary and period-three closed forms at 5,000/200,000/700,000 for `k` in `{1, 3, n/2, n, n+1}`, `k = 4` and the disjoint witness. |
| Longest common substring | Direct pair-of-starts LCP oracle, all binary input pairs through lengths 3/5/6, random byte, signed and unsigned inputs, empty and disjoint inputs, canonical ties; a large periodic pair. |
| Lifecycle, `text`, `size` and query configuration | `text` equals the input and `size()` its length; deferred and repeated `buildRmq`, default empty queries, copy, move destination, reassignment of a moved-from object, assignment of a different index. |
| Preconditions | Eleven checked subprocesses require an assertion `SIGABRT`: negative and past-end LCE positions (past-end on `SuffixArrayLite` too), absent RMQ, invalid half-open intervals and `longestRepeated(0)`. |
| Warnings | Every configuration compiles with `-Wall -Wextra -Wshadow -Wconversion -Werror`, the `SuffixArray<bool>` and `signed char` instantiations included. |
| Large and adversarial shapes | Unary and period-three texts of length 5,000/200,000/700,000 with closed-form suffix, LCP, LCE and witness oracles; `doubling` on both, and the period-three text over sparse `lng` symbols (sorted coding) against the same order. Dependent suites `10`, `11`, `12`, `14`, `15`, `22`, `29` rerun on the new construction. |
| `<<` and `debugView` of SuffixArray | `printing()`: literal text of `<<` and of the hook for the empty text, bytes, and `lng` symbols without RMQ |
| Lite forms: SuffixArrayLite, patternRangeLite, longestCommonSubstringLite | On every checked integer and byte text: `sa` against the sorted suffixes, `rank` and `lcp` against the full type, `lce` against the direct scan, patterns and common substrings through the same checks as the full operations; the unary and period-three closed forms at full size; the hook against the full type's |

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 2,773 tokens identical. Printing: `<<` and the hook of `SuffixArray`, with the printing test. Other code changes: `buildIndex` stands under `protected:`, and the comparison of `patternRange` no longer sets `cmp = 0` where it is 0. The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: the note on `codesLite` and a complexity line on an internal helper.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: the Lite form: `saisLite` bounds `upper`, the loop over `rmq` no longer doubles past `INT_MAX` from 2^30 entries on, the domain of `longestCommonSubstringLite`, and no complexity line on its two helpers.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `007-suffixarray full g++` | PASS, 3 configurations, each with 5,541 cases and 8,497,959 checks; 11 assertion probes; `MEMORY peak=1854MB` |
| `007-suffixarray full g++-14` | PASS, 3 configurations, each with 5,541 cases and 8,497,959 checks; 11 assertion probes; `MEMORY peak=1832MB` |
| `007-suffixarray stress` | PASS, 3 configurations, each with 20,352 cases and 34,424,295 checks; 11 assertion probes; `MEMORY peak=1172MB` |
| `007-suffixarray coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 16 names measured, 15 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `edb04e966c34`; `05-testing.md`, Coverage), the stage `007-suffixarray coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/007-suffixarray_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 159 lines with a counter in 2 builds, none never executed; Lite form: 99 lines with a counter in 2 builds, 1 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/007-suffixarray_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 93 branches, 12 with an outcome never taken; Lite form: 53 branches, 2 with an outcome never taken
```

Coverage run (2026-12-23, lite blob `f7332a16b19c`), the same stage, for `007-suffixarray_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 10, 39, 46, 88, 95, 100, 121, 129, 185; line 197, `y != n` in `longestCommonSubstring`: the separator is the smallest symbol of the joined text, so its suffix stands at `sa[0]` and never at `sa[i + 1]`; line 200, `first` in the walk down: the entry `lcp[0]`, between the separator's suffix and the next, is 0 and below `best`, so the walk ends at 1 or later; line 205, `p > n`: the walk ends past `sa[0]`, the only place of the separator `p = n`.
- Lite form, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 15, 82; line 98, the symbols of integer texts in `patternRangeLite`, folded into its callers by the compiler, so that g++ keeps no run of it: a copy.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.1 + 2.5 s, checked 45.2 + 10.2 s, ASan-UBSan 52.6 + 42.9 s. Peak 1565 MB, pre-flight quick 1085 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 3.5 s, checked 82.0 + 23.9 s, ASan-UBSan 87.7 + 56.5 s. Peak 1563 MB, pre-flight quick 1148 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 69.5 + 0.9 s, checked 53.1 + 11.7 s. Peak 1081 MB. |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS. Optimized 0.1 + 3.8 s, checked 18.8 + 19.8 s, ASan-UBSan 19.4 + 55.8 s. Peak 1085 MB, pre-flight quick 1099 MB. |

Tester runs 2026-10-19 (ST03 omission-sweep apply; GCC 16.2.1, floor GCC 14.4.1, CPython 3.14.7), the latest with check counts:

```bash
python3 '96-Local Testing/07-Strings/007-suffixarray_tester.py' --mode full --seed 20261019
CXX=g++-14 python3 '96-Local Testing/07-Strings/007-suffixarray_tester.py' --mode full --seed 20261019
python3 '96-Local Testing/07-Strings/007-suffixarray_tester.py' --mode stress --seed 7
python3 '96-Local Testing/07-Strings/007-suffixarray_benchmark.py' --reps 5
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
```

| Command | Result |
|---|---|
| full, g++ | PASS, 3 configurations, 5,541 cases and 5,932,460 checks per configuration, 10 assertion probes, MEMORY peak 799 MB |
| full, g++-14 (floor) | PASS, same counts, MEMORY peak 820 MB |
| stress, seed 7 | PASS, 20,352 cases and 23,917,558 checks per configuration, MEMORY peak 1179 MB |
| Dependents on the final code: `11`, `29` full (g++ and g++-14); `10`, `12`, `14`, `15`, `22` quick | PASS: 30,379,721 / 1,267,465 checks per configuration; MEMORY peaks 801 / 673 MB (813 / 698 MB on g++-14) |
| benchmark | PASS, every checksum equal, MEMORY peak 678 MB (tables below) |
| `02-integration.py --sanitizers` (final code) | PASS: 166 standalone and aggregate headers, scalar and available AVX2 multiple-translation-unit builds, workspace, sanitizer self-tests, MEMORY peak 1835 MB |
| `03-consistency.py` | No errors |

Machine code (2026-12-25, header blob `2f95f6f9e4d8`, base blob `edb04e966c34`): identical against ed5217f1f54a, 3 builds, 2148 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `5590b62184d2`, base blob `f7332a16b19c`): identical against ed5217f1f54a, 3 builds, 2148 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Driver: [007-suffixarray_benchmark.py](<../../96-Local Testing/07-Strings/007-suffixarray_benchmark.py>) with [007-suffixarray_benchmark.cpp](<../../96-Local Testing/07-Strings/007-suffixarray_benchmark.cpp>), `python3 '96-Local Testing/07-Strings/007-suffixarray_benchmark.py' --reps 5`, run 2026-10-19 on the final code: seed 20261019, `-std=gnu++20 -O2 -DNDEBUG`, GCC 16.2.1, i9-11900H, shared host with load average 2.1–6.4, not pinned, one warmup plus five rotating repetitions, medians in ms, every checksum equal, MEMORY peak 678 MB. Construction builds `sa`, `rank` and `lcp` without RMQ: `vector` is `SuffixArray<int>(s, false)`, `bytes` is `SuffixArray<int>(string_view, false)`, `doubling` is `SuffixArray<int>::doubling(s, false)`. Chunk workloads split 2,000,000 symbols into independent texts of the given length; letters are `'a' + x`.

| Workload | `vector` | `bytes` | `doubling` |
|---|---:|---:|---:|
| chunks n=8 S=4 | 78.4 | 80.4 | 107.4 |
| chunks n=16 S=4 | 89.7 | 92.6 | 99.9 |
| chunks n=32 S=4 | 135.4 | 136.4 | 102.3 |
| chunks n=64 S=4 | 128.6 | 136.4 | 95.7 |
| chunks n=128 S=4 | 136.8 | 137.0 | 88.7 |
| chunks n=256 S=4 | 125.5 | 125.7 | 90.4 |
| chunks n=1024 S=4 | 119.3 | 115.8 | 94.8 |
| chunks n=8 S=26 | 67.0 | 68.0 | 79.0 |
| chunks n=16 S=26 | 66.7 | 69.4 | 75.5 |
| chunks n=32 S=26 | 125.2 | 126.7 | 95.3 |
| chunks n=64 S=26 | 108.8 | 110.4 | 100.5 |
| chunks n=128 S=26 | 97.4 | 98.6 | 99.2 |
| chunks n=256 S=26 | 91.4 | 90.3 | 95.5 |
| chunks n=1024 S=26 | 105.5 | 106.6 | 99.6 |
| unary chunks n=16 | 37.9 | 37.9 | 84.5 |
| unary chunks n=64 | 37.7 | 37.9 | 101.6 |
| unary chunks n=256 | 33.9 | 33.3 | 111.3 |
| random n=1000000 S=2 | 86.4 | 84.2 | 112.0 |
| random n=1000000 S=26 | 83.4 | 85.5 | 119.8 |
| sparse n=1000000 S=10^9 | 179.0 | — | 136.2 |
| fibonacci n=1000000 | 45.2 | 45.1 | 214.9 |
| unary n=1000000 | 24.5 | 24.3 | 143.7 |

At 10^6 symbols SA-IS is 1.3–5.9 times faster than doubling on every dense text. Doubling is 24% faster on random sparse values: almost every symbol is distinct, so it stops after the comparison sort both builders share. On short random texts of 32–1024 symbols doubling is up to 35% faster, because SA-IS pays per-text allocation and recursion setup; on unary texts of 16–256 symbols it is 2.2–3.3 times slower. Length alone does not separate the cases, so a size dispatch would trade a bounded gain on random short texts for a 2–3 times loss on repetitive ones. The constructors keep SA-IS with its linear worst case; callers with many short random texts can call `doubling`.

Code-range cutoff: the same run times SA-IS over shifted codes (`shift`, buckets of `max - min + 1`) against SA-IS through `compressAlphabet` (`compress`), on random values in `[0, range)` totalling 2,000,000 symbols. Texts below 32 symbols use the naive sort, so only the coding differs there.

| n | range | `shift` | `compress` |
|---|---|---:|---:|
| 16 | 64 / 128 / 256 | 37.6 / 35.8 / 36.8 | 54.6 / 53.1 / 54.7 |
| 64 | 64 / 128 / 256 | 84.7 / 86.6 / 94.5 | 132.4 / 128.9 / 129.9 |
| 10^4 | n/2 / n / 2n / 4n / 8n / 16n | 68.4 / 69.8 / 72.6 / 78.6 / 92.2 / 137.7 | 170.8 / 169.9 / 171.7 / 172.4 / 171.8 / 171.8 |
| 10^6 | n/2 / n / 2n / 4n / 8n / 16n | 107.0 / 118.6 / 140.6 / 188.7 / 237.3 / 399.1 | 298.6 / 296.0 / 299.4 / 303.6 / 305.8 / 303.8 |

Shifting wins through `8n` and loses at `16n` for `n = 10^6`. Its cost is the three SA-IS bucket arrays, about `12 * (max - min)` bytes. The cutoff `max - min < max(4n, 256)` keeps a 1.4–2.8 times gain over sorting everywhere below it while bounding those arrays at about `48n` bytes, comparable to the rest of an RMQ-free build.

## Sources

Inspected live on 2026-09-28; implementations were independently written from the algorithms and the contracts above, with no source code copied.

| Source | Inspected scope and use |
|---|---|
| [cp-algorithms, “Suffix Array”](https://cp-algorithms.com/string/suffix-array.html), [source](https://raw.githubusercontent.com/cp-algorithms/cp-algorithms/master/src/string/suffix-array.md) | Doubling and counting-sort argument, sentinel conversion, binary-search occurrences, rank comparison, Kasai and RMQ proof, distinct-substring reduction. This header sorts finite suffixes directly and avoids the article's literal `$` sentinel restriction. |
| [AtCoder Library `string.hpp`](https://github.com/atcoder/ac-library/blob/master/atcoder/string.hpp) | Comparator doubling, sparse integer rank compression, byte wrapper and Kasai reference. Its SA-IS is the reference of `12`, which this header calls. Comparator doubling is O(n * log(n)^2) in general; this implementation uses counting-sort passes for the owned O(n * log(n)) contract. |
| [KACTL `SuffixArray.h`](https://github.com/kth-competitive-programming/kactl/blob/main/content/strings/SuffixArray.h), authors 罗穗骞/chilli, dated 2019-04-11 | Source and comments: `n+1` suffix convention, preceding-neighbor LCP, no-NUL restriction and doubling. Compared domain and conventions only; its source reports an unknown license. This header accepts every byte, omits the empty suffix and uses succeeding-neighbor LCP. |
| [Preserved `old_lcssubstr.py`](<../../OLD/Team Notebook/src/misc/old_lcssubstr.py>) | All 30 lines: two-input longest common substring DP with a printed witness and undefined trailing demo arguments. The two-input API accounts for the length and witness with deterministic ties and no printing or import side effects. Its multi-document and Python archive ownership is unchanged. |
| [ei1333 `longest-common-substring.hpp`](https://ei1333.github.io/library/string/longest-common-substring.hpp) (read 2026-10-19) | Two-input common substring over a joined suffix array, O(n) uncompressed and O(n * log(n)) compressed; matches the bounds of `longestCommonSubstring`. |
| [OI Wiki, 后缀数组](https://oi-wiki.org/string/sa/) (read 2026-10-08) | Longest substring occurring at least `k` times (window minimum over `k-1` adjacent heights) and non-overlapping repeats (binary search on the length, group spread), adopted as `longestRepeated(k)` and `longestRepeatedDisjoint`; its RMQ per group is replaced by a linear group scan. |

No local suffix-array implementation was found in the inspected notebook monoliths or the focused archive search, and `07-Strings/97-Legacy` does not exist.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 后缀数组简介, 最长公共子串, 最长重复子串, 不可重叠最长重复子串, 最长公共前缀, 高度数组, 后缀排序, 最长共同子字符串.

## History

- 2026-09-28: verified under the previous system (ST03).
- 2026-10-08: re-audit baseline, full suite seed 1 passed in 3 configurations before any change.
- 2026-10-08: re-audit, `longestRepeated(k)` and `longestRepeatedDisjoint` added, 4 findings fixed; quick, full and stress passed on g++, full on g++-14, integration with sanitizers passed.
- 2026-10-13: prune, the inline Kasai loop replaced by `lcpArray` from `012-sais.hpp` (construction 4–7% slower at `n = 10^6`, accepted); full suite passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (the `Min<int>` preset replaces the nested `Minimum`; `rmq.prod` calls; no API change); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 694/686/895 MB.
- 2026-10-19: ST03 omission-sweep apply: SA-IS default construction with dense-range coding, `doubling` static builder, `longestCommonSubstring` through the same coding (O(n + m) for bytes); construction benchmark added, no size dispatch; full passed on g++ and g++-14, stress passed, dependents rerun; independent review: 1 evidence defect and 6 low findings fixed (code-range cutoff measured and set to `4n`, confirmed by the user).
- 2026-11-07: SUP24 added Chinese search aliases: OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ; no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
