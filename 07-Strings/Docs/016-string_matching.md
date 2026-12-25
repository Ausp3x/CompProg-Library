# 016-string_matching.hpp — Evidence

`016-string_matching.hpp` (batch ST08, package ST08) collects the exact single-pattern matchers: the naive scan, Rabin–Karp with verified hits, Boyer–Moore (strong good suffix plus the Galil rule) with its two tables, Horspool, Sunday (Quick Search), Crochemore–Perrin two-way, the prefix-automaton DFA adapter, and the dispatching queries `firstOccurrence`, `isSubstring` and `countOccurrences`. Contest profile, GNU C++20, no ISA code. KMP, Z, hashing and multi-pattern matching stay in `01`, `02`, `03` and `06`.

## Contracts

Every search takes `(pattern, text)` as random-access sequences with `.size() < INT_MAX` (asserted) and returns the starts of all occurrences ascending, overlaps included. The empty pattern occurs at every position `0..n`; a pattern longer than the text has no occurrence. Pattern and text may be different sequence types (`string`, `string_view`, `vector`); symbols are compared with `==`, a `char` always as its unsigned byte, so the byte 200 equals the integer 200 and no negative one. Integers of two types compare as `==` converts them, so an `int` -1 equals the largest `uint` and an `lng` -1 does not; `rabinKarp` hashes the converted values. Inputs are neither retained nor mutated.

Coded algorithms (`badCharacterTable`, `boyerMoore`, `horspool`, `sunday`, `dfaSearch`) index a table by symbol. `char` symbols are read as unsigned bytes (default `S = 256`); integral symbols must lie in `[0, S)`, checked once at entry for pattern and text by an O(n + m) assertion outside the loops. Under `NDEBUG` an out-of-range symbol of the pattern gets no table entry (Internals) and one of the text reads outside the table, which is undefined, but every shift stays at least 1, so the searches still end (Internals; `boyerMoore` takes the maximum with a good-suffix shift).

### naiveSearch

Window-by-window comparison of equality-comparable symbols, O(n * m) time, O(out) memory.

### rabinKarp(pattern, text, seed = CustomHash::rnd)

Rolling polynomial hash modulo `2^61 - 1` (the `StringHash61` arithmetic of `003-stringhash.hpp`), with the base drawn from `std::mt19937_64(seed)` in `[256, 2^61 - 257)`. Symbols are integral or `char` (bytes unsigned), encoded as their value modulo `2^61 - 1`. Every hash hit is verified symbol by symbol, so the output is exact (Las Vegas: only the running time is random). Time is O(n + m) plus O(m) per hit. True occurrences always cost O(m) each, so the worst case is O(n * m) (for example `a^m` in `a^n`). The default seed is drawn once per process, so no input can be built against it; a passed seed makes the run reproducible, and an adversary who knows it can force collisions.

### badCharacterTable(pattern, S = 256, len = -1)

`res[c]` is the largest `i < len` with `pattern[i] = c`, or `-1`; `len = -1` means `m`, otherwise `0 <= len <= m` (asserted). O(m + S). Boyer–Moore and Sunday use `len = m`, Horspool `len = m - 1`.

### goodSuffixTable(pattern)

Strong good-suffix shifts: for `j` in `[0, m)`, `res[j]` is the smallest `s` in `[1, m]` such that `pattern[k - s] = pattern[k]` for all `k` in `(j, m)` with `k >= s`, and `pattern[j - s] != pattern[j]` when `j >= s`; this is the shift after a mismatch at `j` with `pattern[j + 1, m)` matched. `res[0]` is the smallest period of the pattern (the full-match shift). It is built in O(m) from the Z-function of the reversed pattern (`suff[i] = z[m - 1 - i]` is the longest common suffix of `pattern[0, i]` and `pattern`), following Lecroq's two-pass construction. An empty pattern gives an empty table.

### boyerMoore(pattern, text, S = 256)

Right-to-left comparison, shifting by `max(goodSuffix[j], j - last[text[i + j]])` after a mismatch at `j`. After a full match the window moves by the period `p = goodSuffix[0]` and the comparison stops at `m - p` (Galil rule: the first `m - p` symbols of the new window equal `pattern[p, m)`, which equals `pattern[0, m - p)`). With the strong good-suffix rule and Galil's rule, finding all occurrences takes O(n + m) comparisons (Galil 1979); the tables cost O(m + S). Without the Galil rule, the unary test (`n = 10^6`, `m = 20000`) needs about `n * m = 2 * 10^10` comparisons and times out.

### horspool, sunday

Horspool compares the last window symbol, then the prefix, and shifts by `m - 1 - last_{m-1}[text[i + m - 1]]` (in `[1, m]`). Sunday (Quick Search) compares the window left to right and shifts by `m - last_m[text[i + m]]` (in `[1, m + 1]`), stopping at the last window. Both are O(n * m) in the worst case (`a^m` in `a^n`, or the benchmark's period-2 text for Sunday) and sublinear when shifts are long; tables O(S).

### twoWay

Crochemore–Perrin: the critical factorization is the later of the two maximal suffixes under `<` and its reverse (Lecroq's `maxSuf`/`maxSufTilde`), with local period `per`. If `pattern[0, ell] = pattern[per, per + ell]`, the pattern is periodic and a memory of `m - per` matched symbols skips re-comparison after each match; otherwise the shift after a right-part match is `max(ell + 1, m - ell - 1) + 1`. O(n + m) time, O(1) workspace. Symbols must be totally ordered by `<` with a consistent `==` (bytes unsigned); the order affects only the factorization, never the result.

### dfaSearch(aut, text), dfaSearch(pattern, text, S = 256)

The first overload runs `aut = prefixAutomaton(pattern, S)` (from `01`: `m + 1` rows of `S` transitions, asserted non-empty) over the text in O(n) and reports `i + 1 - m` whenever state `m` is reached; an empty pattern (one row) reports `0..n`. The second codes the pattern (bytes unsigned) and builds the automaton, O((m + 1) * S + n) time and memory.

### firstOccurrence, isSubstring, countOccurrences

The dispatcher uses `boyerMoore` when pattern and text both have `char` symbols and `twoWay` otherwise, which therefore requires ordered symbols; both are O(n + m) worst case, and the choice is measured (Benchmarks). Extra memory is the dispatched matcher's: O(m + S) for `char` (Boyer–Moore tables), O(1) on the two-way path.

- `firstOccurrence` returns the smallest start or `-1`, stopping at the first hit; `isSubstring` is `firstOccurrence >= 0`.
- `countOccurrences(pattern, text, overlapping = true)` counts all occurrences as `lng`. With `overlapping = false` it counts the greedy leftmost set of pairwise disjoint occurrences (each start at least the previous start plus `m`), which has maximum size. The empty pattern counts `n + 1` in both modes (Python `str.count` convention).

### Legacy Mapping

| Removed (prune, 2026-10-13) | Replacement |
|---|---|
| `allOccurrences(pattern, text)` | `boyerMoore(pattern, text)` when both have `char` symbols, `twoWay(pattern, text)` otherwise (the dispatcher's choice; same results) |

### Lite Forms

`016-string_matching_lite.hpp` holds forms of the operations `grab` prints in more than 88 lines, `pattern` and `text` of one type `S`, a `string` or a vector.

- `rabinKarpLite(pattern, text, seed)`: the full algorithm, its hash modulo `2^61 - 1` written out; exact. The default seed `rndLite` is the clock once per process.
- `firstOccurrenceLite`, `isSubstringLite`, `countOccurrencesLite`: always two-way matching (`twoWayLite`), O(n + m) with O(1) memory for every symbol type. The full dispatcher runs Boyer–Moore for `char`, which is faster on typical texts but needs two tables and does not fit beside it.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `template<typename P, typename S, typename F, typename G> void run(const P &p, const S &t, F &f, G scan)`:
  - Guard, `for (lng i = 0; i <= n && f(int(i)); ++i) {}`: with assertions off, a text of exactly `INT_MAX` symbols would keep an `int` counter at or below `n` forever.
- `template<typename P> vector<int> last(const P &p, int sigma, int len)`:
  - Guard, `if (int c = code(p[i]); 0 <= c && c < sigma) { res[c] = i; }}`: with assertions off, a pattern symbol outside `[0, S)` would be written outside the table.
- `template<typename S, typename F> void twoWayLite(const S &p, const S &t, F f)`:
  - Guard, `lng j = 0;`: as in `run`, for the empty pattern and a text of `INT_MAX` symbols.
- `template<typename P, typename S, typename F> void horspool(const P &p, const S &t, int sigma, F f)`:
  - Guard, `for (lng i = 0; i <= n - m; i += lng(1) + skip[code(t[i + m - 1])]) {`: with assertions off, a text symbol outside `[0, S)` reads outside `skip`; an unsigned skip added to 1 in 64 bits still moves the window forward, so the search ends. An `int` shift read there could be 0 or negative.
- `template<typename P, typename S, typename F> void sunday(const P &p, const S &t, int sigma, F f)`:
  - Guard, `for (lng i = 0; i <= n - m; i += lng(1) + skip[code(t[i + m])]) {`: as in `horspool`.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): simplified bad-character-only Boyer–Moore, the b5s/BMHBNFS hybrid, last-occurrence and range-restricted searches, multi-pattern Rabin–Karp.
- Turbo-BM is row `49` `turboBoyerMoore` and Breslauer's two-way is row `43` `breslauerTwoWay`, both planned.
- Coded algorithms need symbols in `[0, S)`; callers with sparse integer alphabets compress first or use `twoWay`.

## Feature-to-Test Map

Runner: [`016-string_matching_tester.py`](<../../96-Local Testing/07-Strings/016-string_matching_tester.py>). The oracle compares every window with `std::equal`; tables use brute definitions.

| Operation | Coverage |
|---|---|
| naiveSearch, rabinKarp, twoWay, firstOccurrence, isSubstring, countOccurrences (both modes) | Every case: exhaustive binary patterns through length 4/5/6 against texts through 7/9/10, and ternary patterns through 3/3/4 against texts through 5/7/6 (quick/full/stress); 2000/8000/20000 random cases (a fifth over 256 bytes, a third periodic, most patterns substrings, some with a foreign last byte), each also as `int`, extreme-`lng` and 5-symbol vectors; `mixedTypes()`: 500/5000 rounds of `char` beside `int` with bytes above 127 and negative integers; `rabinKarp` with the default and a per-case seed; the disjoint count against greedy selection over the brute list. |
| rabinKarp verification | Symbols `5` and `5 + (2^61 - 1)` as `lng`: every window collides, so only verification separates them. |
| boyerMoore, horspool, sunday, dfaSearch (both overloads) | Every coded case (bytes with `S = 100` exhaustive and `S = 256` random, ints, 5-symbol vectors with `S = 5`), and `boyerMoore` at the default `S = 256` on every byte case; large unary hit and miss, period-3 and random binary texts (`n = 10^5/10^6/10^6`, `m = 2000/20000/20000`) against `kmpOccurrences`, with verified `rabinKarp` there only when `hits * m <= 10^8` (its documented worst case). |
| badCharacterTable | Every coded case at `len = m, m - 1, m / 2` and the default, against a brute last-occurrence scan. |
| goodSuffixTable | Every coded case against the brute strong good-suffix definition; `res[0]` against `prefixPeriod(prefixFunction(p))`. |
| Linear worst case | Unary hit (`n - m + 1` occurrences) and unary miss with `m = 20000`, `n = 10^6` for boyerMoore, twoWay, dfaSearch and the dispatcher (`countOccurrences`). |
| Lite forms: rabinKarpLite, firstOccurrenceLite, isSubstringLite, countOccurrencesLite | On every case of the full operations against the brute list, `rabinKarpLite` with the default and a per-case seed, the disjoint count against the greedy selection; the large texts against `kmpOccurrences` |

Checked builds run five precondition probes: a pattern symbol and a text symbol outside `[0, S)`, `badCharacterTable` with `len > m`, and a DFA text symbol and pattern symbol outside the alphabet.

The build without assertions also runs `violated()`: `boyerMoore`, `horspool` and `sunday` on texts with symbols one past the alphabet end, with ascending starts inside the text; pattern symbols outside the alphabet; and `mixedTypes()` there compares `int`, `short`, `uint` and `ulng` symbols.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 3,235 tokens identical. Printing: no type to print. Other code changes: `horspool` and `sunday` read an unsigned table of shifts minus 1, so that every step advances (Internals). The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: `twoWayLite` with an empty pattern, a valid input, formed an iterator before the text of the pattern, which is undefined and aborts under `_GLIBCXX_DEBUG`; and `horspool` and `sunday` on a symbol outside the alphabet, which never ended with assertions off, with their `NDEBUG` test.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: on a `char` sequence beside an integer one, `rabinKarp` and `dfaSearch` read a byte above 127 as unsigned and the other searches as signed, so their answers differed; now every search reads the unsigned byte, tested on mixed types. The review of that fix found `rabinKarp` alone missing `int` -1 beside the `uint` 2^32 - 1, equal under `==`: it now hashes the converted values, tested. With assertions off, a pattern symbol outside the alphabet is no longer written outside the table, and the empty pattern ends on a text of `INT_MAX` symbols (checked by hand on a mapped zero file, 2^31 starts). `goodSuffix` drops a test that always held.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `016-string_matching full g++` | PASS, 3 configurations, each with 233,449 cases and 5,888,813 checks at most; 5 assertion probes; `MEMORY peak=1040MB` |
| `016-string_matching full g++-14` | PASS, 3 configurations, each with 233,449 cases and 5,888,813 checks at most; 5 assertion probes; `MEMORY peak=1053MB` |
| `016-string_matching stress` | PASS, 3 configurations, each with 479,222 cases and 12,097,200 checks at most; 5 assertion probes; `MEMORY peak=603MB` |
| `016-string_matching coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 12 names measured, 4 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

SUP35, last part (2026-12-23): `rabinKarp` takes `CustomHash::rnd` as its default seed, and `rabinKarpLite`: its default seed is drawn from the clock once per process (`rndLite`; user decision 2026-12-23). In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=1057MB`) and g++-14 (`1061MB`) and in one stress round (`643MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `a6f1e95738ea`; `05-testing.md`, Coverage), the stage `016-string_matching coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/016-string_matching_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 164 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 53 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/016-string_matching_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 79 branches, 17 with an outcome never taken; Lite: 26 branches, none with an outcome never taken
```

Coverage run (2026-12-23, lite blob `8bc647e34221`), the same stage, for `016-string_matching_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 20, 125, 152, 154, 159, 164, 169, 174, 187; line 14, the terms of `coded`, called only in assertions: a symbol outside the alphabet fails the assertion; lines 49, 62, 83, 88, 127, 130, `!f(...)` in `naive`, `rabinKarp`, `horspool`, `sunday` and `dfa`: a constant of the instantiation, since only the search for the first occurrence stops early, and it runs `best`.
- Lite form, lines never run and branch outcomes never taken: none.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.3 + 6.4 s, checked 18.1 + 19.3 s, ASan-UBSan 21.2 + 82.2 s. Peak 995 MB, pre-flight quick 776 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.1 + 7.8 s, checked 28.5 + 26.8 s, ASan-UBSan 34.9 + 75.3 s. Peak 1050 MB, pre-flight quick 848 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 23.3 + 1.9 s, checked 17.3 + 32.4 s. Peak 774 MB. |
| `python3 '96-Local Testing/07-Strings/016-string_matching_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 4.3 s, checked 6.4 + 8.3 s, ASan-UBSan 7.9 + 63.3 s. Peak 662 MB, pre-flight quick 49 MB. |

ST08 prune run 2026-10-13, the latest with check counts (GCC 16.2.1 20260810, GCC 14.4.1 20260915, Python 3.14.7, Linux x86-64):

```bash
python3 '96-Local Testing/07-Strings/016-string_matching_tester.py' --mode full --seed 20261013
CXX=g++-14 python3 '96-Local Testing/07-Strings/016-string_matching_tester.py' --mode full --seed 20261013
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 20261013 --no-integration
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/03-consistency.py' --braces '07-Strings/016-string_matching.hpp' '96-Local Testing/07-Strings/016-string_matching_tester.cpp'
```

- Full, seed 20261013: PASS in all three configurations with all 5 assertion probes, 4,442,736 checks per configuration; 148 s and peak 642 MB on g++, 137 s and peak 677 MB on g++-14.
- The quick 07-Strings run passed all 20 suites.
- `02-integration.py` passed 135 standalone and aggregate headers, the scalar and available AVX2 multiple-translation-unit builds and the workspace.
- `03-consistency.py`: no errors; `--braces`: no closing-brace, comment-cap or free-function violations.

Machine code (2026-12-25, header blob `35c27bfe68c4`, base blob `a6f1e95738ea`): identical against ed5217f1f54a, 3 builds, 812 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `e2461ceabeec`, base blob `8bc647e34221`): identical against ed5217f1f54a, 3 builds, 812 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Driver: [`016-string_matching_benchmark.py`](<../../96-Local Testing/07-Strings/016-string_matching_benchmark.py>), run as `python3 '96-Local Testing/07-Strings/016-string_matching_benchmark.py' > '96-Local Testing/07-Strings/016-string_matching_benchmark.jsonl'` (raw JSONL beside it, ignored by git). Measured 2026-10-11: i9-11900H, g++ 16.2.1, `-std=gnu++20 -O2 -DNDEBUG`, seed 20261010, `n = 4 * 10^6`, one warmup and five timed repetitions, median in ms; every repetition's occurrence count is checked against `kmpOccurrences`. Random texts are uniform over `S` letters with the pattern copied from the text. After `rabinKarp` moved to the `StringHash61` arithmetic (2026-10-13), an ad-hoc re-timing with the same machine, flags and seed gave 0.89–1.02 times these times, inside run-to-run noise, so the table stands.

| Workload (bytes) | boyerMoore | horspool | sunday | twoWay | kmpOccurrences | zOccurrences | rabinKarp | string::find | dfaSearch | naiveSearch |
|---|---|---|---|---|---|---|---|---|---|---|
| random S=2, m=4 (250907 hits) | 19.7 | 18.9 | 16.5 | 32.4 | 32.0 | 39.1 | 37.3 | 22.5 | 16.3 | 26.6 |
| random S=2, m=256 | 5.4 | 34.8 | 38.8 | 28.4 | 27.2 | 34.9 | 24.8 | 13.3 | 14.0 | 27.6 |
| random S=4, m=32 | 6.2 | 7.1 | 6.9 | 15.5 | 19.1 | 25.9 | 26.2 | 6.4 | 13.0 | 14.9 |
| random S=26, m=4 | 6.6 | 6.0 | 5.5 | 7.9 | 10.1 | 14.0 | 27.9 | 2.2 | 15.8 | 6.3 |
| random S=26, m=32 | 1.4 | 1.3 | 1.3 | 8.7 | 11.3 | 13.8 | 22.5 | 2.2 | 16.1 | 6.0 |
| random S=256, m=256 | 0.3 | 0.4 | 0.3 | 6.5 | 9.0 | 11.0 | 27.6 | 0.4 | — | 4.7 |
| unary hit, m=256 | 12.3 | 533.7 | 485.3 | 14.5 | 12.2 | 27.1 | 609.0 | 43.1 | 23.1 | — |
| unary miss, m=256 | 24.9 | 25.0 | 276.2 | 6.7 | 9.5 | 16.1 | 25.8 | 45.0 | 13.2 | — |
| period 2, m=256 | 11.1 | 10.0 | 138.9 | 4.6 | 6.8 | 21.2 | 27.0 | 22.5 | 15.9 | — |

| Workload (`vector<int>`) | twoWay | kmpOccurrences | rabinKarp | naiveSearch |
|---|---|---|---|---|
| random S=4, m=4 | 18.7 | 23.0 | 34.7 | 17.7 |
| random S=4, m=64 | 18.0 | 28.9 | 35.9 | 19.0 |
| random S=10^9, m=64 | 6.6 | 9.8 | 32.8 | 4.6 |

The full grid (S in {2, 4, 26, 256}, m in {4, 32, 256}, adversarial at m in {4, 32, 256}) is in the JSONL.

Dispatcher decision: among the matchers with a linear worst case, Boyer–Moore with Galil is fastest on every random byte workload (up to 20x faster than two-way at large alphabets) and stays within 25 ms on the adversarial ones, where Horspool, Sunday and verified Rabin–Karp degrade by 20–50x. Two-way is faster on unary-miss and periodic texts but 2–20x slower on random text. For non-byte symbols Boyer–Moore needs a dense alphabet, so the dispatcher uses two-way, which beats KMP by 20–40%. `string::find` (memchr plus compare) wins at `m = 4` over large alphabets but is quadratic (43–45 ms on the unary workloads at `m = 256`, growing with `m`). No threshold is needed: Boyer–Moore is never more than about 1.3x slower than the best linear matcher on random byte text.

## Sources

Code is independently implemented from the cited descriptions.

- [Lecroq, Exact String Matching Algorithms](https://www-igm.univ-eiffel.fr/~lecroq/string/) (fetched 2026-10-10): Brute Force, Automaton (node4), Karp–Rabin with verified hits (node5), Boyer–Moore `suff`/`bmGs`/`bmBc` (node14), Quick Search (node19), Two Way `maxSuf`/`maxSufTilde` (node26).
- [OI Wiki, Boyer–Moore](https://oi-wiki.org/string/bm/) and [字符串匹配](https://oi-wiki.org/string/match/) (fetched 2026-10-10): Galil rule for linear worst case, Horspool/Sunday variants.
- [cp-algorithms, Rabin–Karp](https://cp-algorithms.com/string/rabin-karp.html) (fetched 2026-10-10): rolling hash windows.
- [maspypy `is_substring.hpp`](https://raw.githubusercontent.com/maspypy/library/main/string/is_substring.hpp) and [PyRival `kmp.py`](https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/strings/kmp.py) (fetched 2026-10-10): boolean substring predicate.
- Z. Galil, "On improving the worst case running time of the Boyer–Moore string matching algorithm", CACM 22(9), 1979, read 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)). Its `BM'` (p. 507) uses the strong match shift and the shift to the rightmost pattern occurrence of the mismatched symbol, the two tables of `boyerMoore`. After a match it shifts by the smallest period `k` and compares only the last `k` pattern positions until the next mismatch, which is the `bound = m - p` rule. Theorem 6 bounds `BM'` by `O(n)` comparisons, by counting chunks of overlapping occurrences on top of Knuth's `7n` bound for a text with no occurrence, and p. 506 gives the `O(m + q)` table cost. The contract above agrees.
- Catalog sweep in [00-sources.md](00-sources.md#fetched-2026-10-10-st08st20st23-sweeps).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 字符串匹配, Boyer–Moore 算法, 模式匹配, 单模式匹配, 子串查找, 暴力匹配, 子串出现次数, 字符串搜索.

## History

- 2026-10-11: implemented and verified (ST08), independent review found 3 issues, fixed; quick, full and stress passed on g++, full on g++-14.
- 2026-10-13: prune, removed `allOccurrences` (its checks moved to `boyerMoore` at the default `S` and to `twoWay`) and the Rabin–Karp copies of the `StringHash61` arithmetic; full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: OI Wiki page titles and common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: default seeds random; full suite passed on g++ and g++-14, stress passed, with the coverage run.
