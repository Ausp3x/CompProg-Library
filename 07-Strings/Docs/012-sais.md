# 012-sais.hpp — Evidence

`012-sais.hpp` implements linear-time suffix sorting by induced sorting (SA-IS, Nong–Zhang–Chan) for bounded integer alphabets, byte strings and arbitrary ordered symbols (after `compressAlphabet`), plus Kasai's LCP array.

## Contracts

### sais (integer alphabet with upper bound)

- `template<int NAIVE = 32> vector<int> sais(const vector<int> &s, int upper)`: symbols in `[0, upper]` with `0 <= upper < INT_MAX - 1` (every symbol checked by an O(n) entry assertion) and `n < INT_MAX`. Returns the `n` suffix starts in lexicographic order, sentinel-free: no caller sentinel, no reserved symbol, the empty suffix omitted, and a suffix that is a prefix of a longer one sorts first. O(n + upper) time and workspace (bucket arrays of size `upper + 2`), O(n) per recursion level with halving sizes. Empty input returns `{}`.
- `NAIVE >= 1` (`static_assert`): inputs, reduced recursive inputs included, shorter than `NAIVE` are sorted by direct suffix comparison. The default 32 is measured (Benchmarks); `NAIVE = 1` runs pure SA-IS on every level. The threshold is a compile-time parameter, so no global state exists.
- The position after the end acts as a virtual sentinel (the last symbol is L-type and `n - 1` is induced first), so no sentinel is stored or returned. A caller needing the empty suffix prepends `n`.

### sais (string_view)

- `sais(string_view s)`: bytes compared as `unsigned char` (NUL and 128–255 valid), `upper = 255`, O(n) time and space. `string` arguments bind to this overload.

### compressAlphabet, sais (vector<T>)

- `compressAlphabet(const vector<T> &s)` returns `{codes, k}`: `codes[i]` in `[0, k)` is the rank of `s[i]` among the `k` distinct values, preserving `<` and equality, where equality is `!(a < b) && !(b < a)`; `T` needs only a strict weak order. One index sort: O(n log(n+1)) time, O(n) space (ranking by `lower_bound` would be quadratic under `_GLIBCXX_DEBUG`, which checks each searched range).
- `template<typename T> sais(const vector<T> &s)` compresses, then runs `sais(codes, max(k - 1, 0))`, O(n log(n+1)). For `T = int` this is the overload without an upper bound.

### lcpArray

- `lcpArray(s, sa)` for any indexable `s` (`vector<T>`, `string`, `string_view`) and its suffix array `sa` (size asserted; the order is an unchecked precondition) returns `max(n - 1, 0)` entries, `lcp[i] = LCP(sa[i], sa[i+1])` (the `07` and ACL convention). Kasai: O(n) time and space (inverse ranks).

Correctness: positions are typed S (suffix smaller than its successor) or L, the last one L because the virtual sentinel is smaller than every symbol. LMS positions (S preceded by L), seeded at the tails of their first-symbol buckets, induce an order in which LMS substrings are sorted: one left-to-right pass places L-type predecessors at bucket heads, one right-to-left pass places S-type predecessors at bucket tails. Equal LMS substrings (same length and symbols up to and including the next LMS position; the last one, ending at the virtual sentinel, is unique) receive the same name. The reduced string of names, in text order, has at most `n/2` symbols; its suffix array orders the LMS suffixes, and a final induction in that order sorts all suffixes. When all names differ the reduced order is read directly. Each level costs O(n + alphabet) and sizes halve, so the total is linear. Kasai's lower bound `k - 1` for the next text position is the standard argument also recorded in [007-suffixarray.md](007-suffixarray.md).

### Scope

- `upper` drives bucket memory; sparse integer alphabets should use the generic overload. Prefix doubling, RMQ, LCE and pattern search stay in `07`, which builds through `sais` and `lcpArray`; `29` can derive a BWT from `sais`.

## Feature-to-Test Map

Runnable entry: [012-sais_tester.py](<../../96-Local Testing/07-Strings/012-sais_tester.py>), with the actual-header [C++ suite](<../../96-Local Testing/07-Strings/012-sais_tester.cpp>).

| Feature/domain | Independent verification |
|---|---|
| `sais(vector<int>, upper)` | Comparison-sorted suffixes for every ternary text through lengths 6/10/11 (quick/full/stress; also `upper = 4` with unused symbols through length 6); every binary text of lengths 13–14 in quick, and of lengths 13–16 plus every 7th of lengths 17–18 in full and stress; random texts up to 300 symbols (every seventh round of length 30–34, the default threshold's neighbours) with `upper` up to about 2,000 and periodic overrides; all at `NAIVE` = default, 1 (pure SA-IS at every level) and 4. |
| `sais(string_view)` / `string` | Unsigned byte order oracle on random bytes, ternary bytes, the full ascending and descending byte alphabet, 50 NULs and the empty string. |
| `sais(vector<T>)`, `compressAlphabet` | Comparison-sorted suffixes and a sorted-unique rank oracle for `int`, `lng` extremes, `ulng` extremes, `signed char` (negative symbols) and `string` symbols; pairwise order preservation. |
| `lcpArray` | Direct character-by-character LCP for every overload. Large texts are checked against binary lifting over exact names of power-of-two blocks (`blockLcp`: a hash map keyed by the pair of half-block names, so equal names mean equal blocks; itself checked against direct LCP on the exhaustive ternary and random integer texts). `SuffixArray::lcp` is no oracle, since `07` computes it with `lcpArray` (ST03 prune). |
| Large/adversarial | Unary, period 3, Fibonacci, Thue–Morse, random 4-letter and sparse random (values below 10^6) texts of 3,000/200,000/700,000 symbols against `SuffixArray<int>::doubling` (`07` prefix doubling, an independent algorithm; `07`'s constructors call `sais` since 2026-10-19); generic overload agreement. |
| Preconditions | Five checked subprocesses require an assertion `SIGABRT`: negative `upper`, `upper = INT_MAX - 1`, a symbol above `upper`, a negative symbol, an `lcpArray` size mismatch. |

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 1,502 tokens identical. Printing: no type to print. Other code changes: none. Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: the split of its limits.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: `upper >= INT_MAX - 1` overflowed `upper + 2` inside the stated domain; it is now `upper < INT_MAX - 1`, asserted, with a probe. The sizes of the quick mode are those of the code.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `012-sais full g++` | PASS, 3 configurations, each with 283,735 cases and 10,292,701 checks; 5 assertion probes; `MEMORY peak=84MB` |
| `012-sais full g++-14` | PASS, 3 configurations, each with 283,735 cases and 10,292,701 checks; 5 assertion probes; `MEMORY peak=166MB` |
| `012-sais stress` | PASS, 3 configurations, each with 520,882 cases and 47,853,008 checks; 5 assertion probes; `MEMORY peak=62MB` |
| `012-sais coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 3 names measured, none over 88 lines |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `8a39b44e8f8b`; `05-testing.md`, Coverage), the stage `012-sais coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 80 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 46 branches, 7 with an outcome never taken
```

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 8, 9, 60, 67, 85; line 19, `i > 0` in `lms`: its one caller starts at 1; line 91, `k < n - j` in `lcpArray`: of two neighbours in `sa` the first is smaller, so when one suffix ends within the match it is the first, and `k < n - i` ends the loop.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20. Integration and consistency are recorded in [007-suffixarray.md](007-suffixarray.md#commands-and-results).

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.1 + 4.7 s, checked 29.1 + 48.7 s, ASan-UBSan 31.4 + 70.1 s. Peak 1263 MB, pre-flight quick 946 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 7.8 s, checked 48.7 + 95.8 s, ASan-UBSan 44.2 + 121.6 s (the slowest build, within the runner's 720 s limit). Peak 1198 MB, pre-flight quick 942 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 32.6 + 0.2 s, checked 37.3 + 10.7 s. Peak 956 MB. |
| `python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 8.7 s, checked 12.3 + 55.1 s, ASan-UBSan 13.0 + 86.7 s. Peak 956 MB, pre-flight quick 951 MB. |

Tester runs 2026-10-19 (ST03; GCC 16.2.1 and floor GCC 14.4.1, Python 3.14.7), the latest with check counts; the stress line is from the 2026-10-13 prune:

```bash
python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode full --seed 20261019  # PASS, 3 configurations, 283,735 cases and 10,115,167 checks each, 4 assertion probes, MEMORY peak=814MB
CXX=g++-14 python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode full --seed 20261019  # PASS, 3 configurations, same counts, MEMORY peak=849MB
CP_TEST_PREFLIGHT=0 python3 '96-Local Testing/07-Strings/012-sais_tester.py' --mode stress --seed 20261013 --configuration checked  # PASS, 520,882 cases and 47,710,170 checks, 4 assertion probes, MEMORY peak=523MB
python3 '96-Local Testing/07-Strings/012-sais_benchmark.py' --reps 5  # PASS, every checksum equal, MEMORY peak=358MB
```

Machine code (2026-12-25, header blob `a15ad138eed8`, base blob `8a39b44e8f8b`): identical against ed5217f1f54a, 3 builds, 1077 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Driver: [012-sais_benchmark.py](<../../96-Local Testing/07-Strings/012-sais_benchmark.py>) with [012-sais_benchmark.cpp](<../../96-Local Testing/07-Strings/012-sais_benchmark.cpp>), `python3 '96-Local Testing/07-Strings/012-sais_benchmark.py' --reps 5`. Run 2026-10-19 (ST03): seed 20261009, `-std=gnu++20 -O2 -DNDEBUG`, GCC 16.2.1, i9-11900H on a shared host (load average 2.2–3.2), one warmup plus five rotating repetitions, medians in ms, every method's suffix-array checksum equal, peak 358 MB. Chunk workloads are 2,000,000 symbols split into independent texts of the given length. `doubling` is `07`'s `SuffixArray<int>::doubling(s, false)` (suffix array, inverse ranks and `lcpArray`), so it does more work than the `sais` columns.

| Workload | `sais<1>` | `sais<8>` | `sais<16>` | `sais<32>` | `sais<64>` | `doubling` |
|---|---:|---:|---:|---:|---:|---:|
| chunks n=8 S=4 | 102.5 | 103.3 | 35.6 | 35.7 | 35.1 | 100.1 |
| chunks n=16 S=4 | 103.8 | 103.2 | 102.6 | 52.9 | 52.1 | 92.8 |
| chunks n=24 S=4 | 101.1 | 100.3 | 98.3 | 80.6 | 80.9 | 98.0 |
| chunks n=32 S=4 | 103.2 | 104.0 | 96.3 | 99.1 | 92.2 | 96.7 |
| chunks n=64 S=4 | 106.8 | 108.1 | 106.5 | 94.4 | 92.9 | 88.7 |
| chunks n=256 S=4 | 91.7 | 92.9 | 93.2 | 93.8 | 93.1 | 85.0 |
| unary chunks n=16 | 27.4 | 27.1 | 26.7 | 18.1 | 18.4 | 80.1 |
| unary chunks n=32 | 25.8 | 25.7 | 25.4 | 25.7 | 53.1 | 91.0 |
| unary chunks n=48 | 24.7 | 24.3 | 24.4 | 24.8 | 105.6 | 95.6 |
| unary chunks n=64 | 25.0 | 25.9 | 25.7 | 25.3 | 25.3 | 95.4 |
| random n=1000000 S=2 | 54.5 | 53.4 | 54.0 | 54.3 | 54.0 | 116.6 |
| random n=1000000 S=4 | 56.1 | 57.0 | 55.7 | 55.6 | 55.7 | 115.9 |
| random n=1000000 S=26 | 53.8 | 54.1 | 54.9 | 54.5 | 54.5 | 102.3 |
| fibonacci n=1000000 | 28.6 | 28.4 | 28.2 | 27.4 | 27.3 | 223.4 |
| unary n=1000000 | 12.5 | 12.0 | 11.3 | 11.5 | 11.5 | 141.3 |

Threshold: `NAIVE = 32`. Against 16 it halves random 16-symbol texts (102.6 to 52.9 ms) and cuts 24-symbol texts by 18%, 64-symbol texts by 11% and unary 16-symbol texts by 32%; it is no worse beyond noise anywhere else, including every 10^6-symbol input, where the reduced strings are rarely short enough to matter. `NAIVE = 64` is rejected: the comparison sort is quadratic in compared symbols on periodic texts (unary 48-symbol texts: 105.6 ms against 24.8 ms). At 10^6 symbols SA-IS is 1.9–2.1 times faster than prefix doubling on random texts, 8.2 times on Fibonacci and 12.3 times on unary. On many tiny independent texts both are allocation-bound and doubling is 2–9% faster at 32–256 symbols, which is why `07` keeps prefix doubling as `SuffixArray<T>::doubling` beside its SA-IS constructors ([007-suffixarray.md](007-suffixarray.md#benchmarks)).

## Sources

| Source | Use |
|---|---|
| G. Nong, S. Zhang, W. H. Chan, “Linear Suffix Array Construction by Almost Pure Induced-Sorting”, DCC 2009 (`not fetched`; algorithm as described in the sources below) | SA-IS structure: S/L types, LMS substrings, induced sorting, naming and recursion. |
| [AtCoder Library `string.hpp`](https://github.com/atcoder/ac-library/blob/master/atcoder/string.hpp) | Sentinel-free convention, overload set (`vector<int>` with upper, `vector<T>`, `string`), compile-time naive/doubling thresholds (10/40), `lcp_array` convention. Read for API and conventions; the implementation here was written independently. |
| [OI Wiki, 后缀数组](https://oi-wiki.org/string/sa/) | SA-IS outline and the LCP (`height`) lemma. |
| maspypy, ei1333, Nyaan suffix-array pages (ST06 sweep in [00-sources.md](00-sources.md)) | API survey: inverse suffix array and `n + 1`-entry LCP conventions (not adopted, see notes). |

No legacy SA-IS implementation exists in `OLD` (archive map and text search).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): SA-IS, suffix array; Library Checker `suffixarray`; 后缀数组简介, 诱导排序, 线性后缀数组, 高度数组, 后缀排序.

## History

- 2026-10-09: implemented and verified (ST06), independent review found 2 issues, fixed.
- 2026-10-13: ST03 prune, `07` `SuffixArray` now builds its LCP with `lcpArray`, so the large `lcpArray` check moved from `SuffixArray::lcp` to an exact block-name lifting oracle; full suite passed on g++ and g++-14, checked stress passed, benchmark rerun.
- 2026-10-19: ST03, `07`'s constructors now call `sais`, so the large suffix-order oracle and the benchmark's `doubling` column use `SuffixArray<int>::doubling`; full suite passed on g++ and g++-14, benchmark rerun.
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: OI Wiki page titles and common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, Contracts); independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
