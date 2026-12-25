# 005-manacher.hpp — Evidence

`005-manacher.hpp` (batch ST02, package ST02) computes sentinel-free palindrome radii for every character center and every gap, reconstructs maximal and nested intervals, and gives the longest palindrome ending and starting at every position. Contest profile, GNU C++20, no ISA code.

## Contracts

### Manacher

`Manacher(s)` takes any sequence with random access, `.size()` and equality, of length below `INT_MAX` (`string`, `string_view`, integer vectors; pass literals as `string_view`), and keeps no reference to it. `Manacher(n, match)` computes the same radii from a predicate `match(i, j)`, called only with `0 <= i < j < n`, O(n) times. The radii are exact when `match(i, j)` equals `key(i) == key(j)` for some key. For an involution relation `match(i, j) = (s[j] == f(s[i]))`, such as complement matching, only `even` is exact: an odd center would need `f(c) = c`, which the algorithm never checks, so `odd`, `centerEnd` of character centers and the per-position arrays are unspecified. The default constructor is the empty sequence.

`odd[i]` includes its center and denotes `[i-odd[i]+1, i+odd[i])`; `even[g]` denotes `[g-even[g], g+even[g])` around gap `g`, with `n + 1` gap entries including zero radii at both ends. A singleton has `odd = {1}, even = {0, 0}`; empty input has `odd = {}, even = {0}`. Fields are read-only after construction; assign a moved-from object before querying it.

`oddInterval(i, k = -1)` and `evenInterval(g, k = -1)` return half-open ranges in O(1); `k = -1` selects the maximum, and an explicit radius must lie in `[1, odd[i]]` or `[0, even[g]]` (asserted). Empty even intervals are `[g, g)`, including `[0, 0)` for empty input: an interval convention, not an absence sentinel.

`centerEnd(c)` takes a doubled center `c` in `[0, 2n-2]` (asserted; even `c` is character `c/2`, odd `c` is gap `(c+1)/2`) and returns the inclusive right end of its maximal palindrome; an empty even palindrome gives `c/2`, below its own start. `longestEnding()[r]` and `longestStarting()[l]` are the lengths of the longest palindromes ending at `r` and starting at `l`, in O(n) time and returned storage; empty input gives `[]`. These three methods compute doubled centers up to `2n` in `int` and require `n < 2^30` (asserted at entry); the constructor, the radii and the interval methods keep the full `n < INT_MAX` domain.

Construction takes O(n) time and stored space.

Correctness: for each parity the loop keeps the rightmost maximal palindrome found so far. A center inside it starts from its reflected radius clipped at the boundary, and every further successful comparison advances the boundary, so total extension work is O(n). Mirror indices `l + (r - i)` avoid overflowing sums of absolute indices. For `longestEnding`, doubled center `c` covers end `r` iff `c <= 2r` and `centerEnd(c) >= r`, with start `c - r`, and the smallest such `c` gives the longest palindrome. Sweeping `c` upward with a pointer at the first unassigned end assigns each end once: every end `e < c/2` was already covered by its own character center `2e`, so the pointer never lags the current center. `longestStarting` is the mirrored sweep downward. Both are O(n).

### Legacy Mapping

| Removed (prune, 2026-10-13) | Replacement |
|---|---|
| `oddInclusive(i, k)` over inclusive `[l, r]` | `oddInterval(i, k)`, `r - 1` |
| `evenInclusive(g, k)` over inclusive `[l, r]` | `evenInterval(g, k)`, `r - 1` |

### Printing

`<<` writes two lines, `odd` and `even`, each with its values apart by one space, in O(n) (an empty sequence gives an empty line and `0`); the `debugView` hook records `odd` and `even`.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): the Library Checker `2n - 1` combined length array (a radius and index conversion), a bulk `enumeratePalindromes` (a loop over the interval methods), the odd-only switch.
- Exact substring palindrome checks and longest-palindrome extraction stay in `08`, the eertree in `13`, inverse Manacher in `31`.
- The `n < 2^30` assertions of `centerEnd`, `longestEnding` and `longestStarting` have no probe: an object violating them holds at least 8 GB of radii, above the 4 GB test cap. With `n < 2^30`, every doubled center, loop bound and length (`2n - 2`, `2r - c + 1`, `c - 2l + 1`) stays below `2^31`.

## Feature-to-Test Map

Runner: [`005-manacher_tester.py`](<../../96-Local Testing/07-Strings/005-manacher_tester.py>). The oracle enumerates every interval and tests it directly, with no mirrored recurrence.

| Operation | Coverage |
|---|---|
| Manacher(s): odd, even, size | Exhaustive ternary strings through length 6/8/9, 300/2000/15000 random byte and extreme-`lng` cases (some forced palindromic), all 256 bytes, unary and alternating lengths 5000/300000/1000000, copy, move, reset and assignment. |
| Manacher(n, match) | The equality predicate matches the sequence constructor array for array on every case; the complement involution `s[j] == (s[i] ^ 1)` is checked on even radii against direct anti-palindrome enumeration. |
| oddInterval, evenInterval | Maximal and every nested radius on every case, empty and endpoint gaps, the default empty object. |
| centerEnd, longestEnding, longestStarting | Every doubled center: `[c - e, e]` is a palindrome and one step wider is not or leaves the string (a direct check, not the index formula); per-position maxima of the enumerated palindromes on every case; closed forms on the large unary and alternating strings; the empty object. |
| `<<` and `debugView` of Manacher | `printing()`: literal text of `<<` and of the hook for the empty sequence and `abbab` |

Checked builds run twelve precondition probes: ten center and radius probes on the interval methods, and `centerEnd` below and above its range.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 803 tokens identical. Printing: `<<` and the hook of `Manacher`, with the printing test. Other code changes: none. Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: the split of its limits.

The final checks, `07-checks.py` on the folder's sixteen converted headers, ran on 2026-12-22 on the final files, the shared stages again on 2026-12-23 after a rebase (logs `~/.cache/cp-checks/SUP35-str1`; the shared stages `SUP35-str3`):

| Stage | Result |
|---|---|
| `005-manacher full g++` | PASS, 3 configurations, each with 13,842 cases and 4,538,777 checks; 12 assertion probes; `MEMORY peak=839MB` |
| `005-manacher full g++-14` | PASS, 3 configurations, each with 13,842 cases and 4,538,777 checks; 12 assertion probes; `MEMORY peak=899MB` |
| `005-manacher stress` | PASS, 3 configurations, each with 59,525 cases and 20,834,442 checks; 12 assertion probes; `MEMORY peak=611MB` |
| `005-manacher coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 10 names measured, none over 88 lines |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-22, header blob `81149fff73be`; `05-testing.md`, Coverage), the stage `005-manacher coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/005-manacher_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 51 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/005-manacher_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 32 branches, 9 with an outcome never taken
```

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 12, 25, 30, 32, 36, 38, 43, 49, 58.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.2 + 0.3 s, checked 13.5 + 0.8 s, ASan-UBSan 13.6 + 11.5 s. Peak 828 MB, pre-flight quick 702 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.2 + 0.3 s, checked 20.0 + 0.6 s, ASan-UBSan 24.5 + 8.0 s. Peak 858 MB, pre-flight quick 752 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 19.4 + 0.1 s, checked 14.9 + 0.6 s. Peak 706 MB. |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS. Optimized 0.0 + 0.6 s, checked 4.8 + 0.9 s, ASan-UBSan 5.1 + 20.1 s. Peak 606 MB, pre-flight quick 707 MB. |

Tester runs 2026-10-13 (ST02 prune, after the `n < 2^30` assertions; GCC 16.2.1 20260810, GCC 14.4.1 20260915, Python 3.14.7), the latest with check counts:

```bash
python3 '96-Local Testing/07-Strings/005-manacher_tester.py' --mode full --seed 20261013
CXX=g++-14 python3 '96-Local Testing/07-Strings/005-manacher_tester.py' --mode full --seed 20261013
python3 '96-Local Testing/07-Strings/008-palindrome_queries_tester.py' --mode quick --seed 20261013
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/03-consistency.py' --braces '07-Strings/005-manacher.hpp' '96-Local Testing/07-Strings/005-manacher_tester.cpp'
```

- Full, both compilers: PASS in all three configurations with the 12 assertion probes, 13,842 cases and 4,604,043 checks per configuration; 26 s and peak 391 MB on g++, 26 s and peak 414 MB on g++-14 (each beside an integration run, so times are indicative).
- Quick of `008-palindrome_queries`, the only header that includes this one: PASS in both configurations, 719,553 checks each, 6 assertion probes.
- `02-integration.py`: PASS, 135 standalone and aggregate headers, the scalar and available AVX2 multiple-translation-unit builds and the workspace.
- `03-consistency.py`: no errors. `--braces`: no violations.

Machine code (2026-12-25, header blob `668070431f2b`, base blob `81149fff73be`): identical against ed5217f1f54a, 3 builds, 254 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Linear algorithm with no backend choice; no benchmark is required and no speed claim is made.

## Sources

Code is independently implemented.

- [cp-algorithms, Manacher's Algorithm](https://cp-algorithms.com/string/manacher.html): odd and even definitions, reflection clipping, linear proof; palindromic prefix and suffix applications.
- [KACTL Manacher.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/strings/Manacher.h): compact two-parity form; KACTL's odd half-length excludes the center, this API includes it.
- [maspypy `string/manacher.hpp`](https://github.com/maspypy/library/blob/main/string/manacher.hpp) (fetched 2026-10-08): predicate form `manacher(n, match)`.
- [Nyaan `string/manacher.hpp`](https://github.com/NyaanNyaan/library/blob/master/string/manacher.hpp) (fetched 2026-10-08): `enumerate_leftmost_palindromes`, the per-end longest palindrome.
- Catalog sweep 2026-10-08 and ST02 re-sweep 2026-11-14 in [00-sources.md](00-sources.md#fetched-2026-11-14-st02-re-sweep). No legacy Manacher implementation exists in `OLD`.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): palindromes, longest palindromic substring; Library Checker `enumerate_palindromes`; Manacher; 马拉车, 最长回文子串, 回文子串, 回文串, 回文半径, 最长回文子字符串.

## History

- 2026-09-28: verified under the previous system (ST02).
- 2026-10-08: re-audit baseline, full suite seed 1 passed in 3 configurations before any change.
- 2026-10-08: re-audit, predicate constructor, `centerEnd`, `longestEnding` and `longestStarting` added, 2 findings and 1 review note fixed, contracts moved out of the header; quick, full and stress passed on g++, full on g++-14.
- 2026-10-13: prune, removed `oddInclusive` and `evenInclusive` (cases covered by the half-open interval checks), review found 1 defect, fixed; full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 added Chinese search aliases: OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ; no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run above passed.
- 2026-11-14: ST02 re-sweep: no operation added; recorded in `00-sources.md` and `00-notes.md`; no code or test change.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts); independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
