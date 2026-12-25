# 014-lyndon.hpp — Evidence

`014-lyndon.hpp` (batch ST07, package ST07) computes the Lyndon (Chen–Fox–Lyndon) factorization by Duval's algorithm, Lyndon tests, the standard factorization, the Lyndon array and the standard Lyndon tree, factorizations of every suffix, an online factorization of every prefix, and lexicographic enumeration of Lyndon words (Fredricksen–Kessler–Maiorana / Duval successor). Contest profile, GNU C++20, no ISA code.

## Contracts

Sequence functions take a random-access sequence with `.size()` below `INT_MAX` and symbols totally ordered by `<` alone (`char` compares as unsigned bytes; integers; any ordered type). A Lyndon word is a nonempty word strictly smaller than each of its proper suffixes, equivalently than each proper rotation. Factorizations are returned as cut vectors `0 = c[0] < c[1] < ... < c[k] = n` (Library Checker `lyndon_factorization` format); the factors `s[c[t], c[t+1])` are Lyndon and lexicographically non-increasing, and the factorization is unique.

### duval, longestLyndonPrefix, isLyndon, standardFactorization

- `duval(s)` returns the cuts in O(n) time and O(k) returned space; empty input gives `{0}`.
- `longestLyndonPrefix(s)` returns the length of the longest Lyndon prefix, the first Duval factor (0 for empty input), in O(n) time and O(1) space. `isLyndon(s)` is `n >= 1 && longestLyndonPrefix(s) == n`.
- `standardFactorization(w)` asserts `w` Lyndon with `|w| >= 2` and returns the split `m` of the standard factorization `w = w[0, m) w[m, n)`, where `w[m, n)` is the longest proper Lyndon suffix (equivalently the smallest proper suffix, the last Duval factor of `w[1, n)`); both parts are Lyndon. O(n) time, O(k) space for the cuts of `w[1, n)`.

Correctness: Duval keeps `s[i, j) = u^t u'` with `u` Lyndon of length `j - k` and `u'` a proper prefix of `u`. `s[j] = s[k]` extends the period, `s[j] > s[k]` makes `s[i, j]` Lyndon, and `s[j] < s[k]` finalizes the `t` copies of `u`. Each outer round advances `i` by at least the work it repeats, so there are at most `4n` comparisons.

### lyndonArray

`lyndonArray(s)` returns `res[i]`, the length of the longest Lyndon prefix of `s[i, n)`, in O(n) space. It maps symbols to codes, builds the suffix array with `12` `sais(code, upper)`, inverts it in place to ranks and takes the next smaller suffix by a stack: `res[i] = nss(i) - i`, where `nss(i)` is the first `j > i` whose suffix is smaller than suffix `i` (the empty suffix `n` is smaller than all).

One-byte integral symbols (`char` as unsigned through `lyndon_detail::at`, `unsigned char`, `signed char` as signed, `char8_t`, `bool`) map directly to `at(s, i) - numeric_limits<C>::min()` in `[0, 255]`, an order-preserving shift of exactly the order `at` compares. So `string`, `string_view` and `vector<char>` all sort bytes unsigned, embedded NUL allowed, in O(n) time. Other symbol types are ranked by a comparison sort on `at` (dense codes, O(n log n), unavoidable for comparison-only symbols), then cost O(n). `12` `sais(const vector<T> &)` is not used because its `compressAlphabet` compares `char` signed.

Proof of the identity (Hohlweg–Reutenauer): let `j = nss(i)`. For `i < t < j`, if `s[t, j)` were a prefix of `s[i, n)`, comparing `s[t, n)` with `s[i, n)` would reduce to suffix `j` against suffix `i + j - t`, and `suffix j < suffix i < suffix i + j - t` would give `suffix t < suffix i`, a contradiction; so `s[t, j)` differs from `s[i, j)` at a position where it is larger, and `s[i, j)` is Lyndon. For `j' > j`, either `s[j, j')` differs from `s[i, n)` within its length, where it is smaller, or it is a proper prefix of `s[i, j')`; both make `s[j, j') < s[i, j')`, so `s[i, j')` is not Lyndon.

### LyndonTree, lyndonTree, suffixFactorization

`lyndonTree(lambda)` takes `lambda = lyndonArray(s)`, asserting `1 <= lambda[i] <= n - i` (other invalid arrays give a bounded but meaningless tree), and returns `LyndonTree{l, r, left, right, roots}` in O(n) time and space. Nodes `0..n-1` are the leaves `[i, i + 1)` with `left = right = -1`. Internal nodes follow, each with interval `[l, r)` and children `left = [l, m)` and `right = [m, r)`, where `[m, r)` is the longest proper Lyndon suffix of `s[l, r)` (standard bracketing). `roots` lists the trees of the Lyndon factors left to right, so a Lyndon word has one root; there are `2n - (number of factors)` nodes. Correctness: scanning `i` downward, the stack holds the factor trees of `s[i + 1, n)`, whose last element is the minimal suffix. Merging while the top ends by `i + lambda[i]` builds `s[i, i + lambda[i])` with the last merged factor as right child, which is the minimal proper suffix of the merged word and hence its standard right factor.

`suffixFactorization(lambda, i)`, `i` in `[0, n]` (asserted), returns the cuts of the Lyndon factorization of `s[i, n)` by following `i, i + lambda[i], ...` in O(out). Every visited entry is asserted in `[1, n - i]` and the walk advances by at least one, so an invalid array stays bounded under `NDEBUG`, where `i` and each entry are clamped to their ranges (Internals). It is correct because the first factor of a factorization is the longest Lyndon prefix.

### IncrementalLyndon<T>

Online Duval over symbols of type `T` ordered by `<` (for bytes use `T = int` with unsigned values or `T = unsigned char`), for fewer than `INT_MAX - 1` symbols.

- `add(c)` appends a symbol in amortized O(1); the total is at most the offline Duval work on the final string. `size()` is the length.
- `minSuffix(m)`, `m` in `[0, size()]` (asserted), is the length of the last Lyndon factor of the length-`m` prefix, its minimal nonempty suffix (0 for `m = 0`).
- `factorize(m)`, `m` in `[0, size()]` (asserted, and clamped under `NDEBUG`), returns the cuts of that prefix's factorization in O(number of factors).
- The fields `s`, `mn`, `i`, `j`, `k` are the Duval state and must not be edited.

Correctness: with the state `s[i, j) = u^t u'`, the factorization of a prefix ending in the current round is the finished factors, then `u^t`, then the factorization of `u'`, which equals that of the earlier prefix ending at `i + |u'|` restricted to `[i, ...)`. Hence `mn[j] = mn[k]` when `|u'| > 0` (with `k = j - |u|`), `mn[j] = |u|` when `u'` is empty, and `mn[j] = j - i` when `s[i, j)` becomes Lyndon. Restarts reprocess positions whose prefix values do not change.

### nextLyndonWord, lyndonWords

- `nextLyndonWord(w, n, k)` turns a Lyndon word `w` over `[0, k)` with `1 <= |w| <= n` (asserted) into the next Lyndon word of length at most `n` in lexicographic order and returns `true`; after the last word (`{k - 1}`) it clears `w` and returns `false`. Under `NDEBUG` an empty `w` returns `false` and an over-long `w` is not extended, so a violated precondition stays bounded. O(n) worst case per call, amortized O(1) over a full enumeration (Berstel–Pocchiola).
- `lyndonWords(n, k, f, exact = false)` calls `f(const vector<int> &)` for every Lyndon word of length at most `n` (only length `n` when `exact`) in lexicographic order; `n <= 0` or `k <= 0` produce nothing, and negative values also assert. O(n + number of Lyndon words of length at most n) amortized, plus the cost of `f`.

### Printing

`<<` of `LyndonTree` writes five lines, `l`, `r`, `left`, `right` and `roots`, each with its values apart by one space (empty lines for the empty tree), in O(n); its hook records the same fields. `<<` of `IncrementalLyndon` writes the symbols added so far, apart by one space; its hook records `s` and `mn`.

### Lite Forms

`014-lyndon_lite.hpp` holds `lyndonArrayLite(s)`, `s` a `string` (bytes unsigned) or a vector of integers: the full algorithm with `codesLite` and `saisLite` of row `07`'s forms, O(n) for `char` and O(n * log(n + 1)) otherwise. The other operations print in at most 88 lines.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `inline vector<int> suffixFactorization(const vector<int> &lambda, int i)`:
  - Guard, `i = std::clamp(i, 0, n);`: with assertions off, a start outside `[0, n]` would read outside `lambda`.
  - Guard, `res.push_back(i += std::clamp(lambda[i], 1, n - i));}`: with assertions off, an entry outside `[1, n - i]` still advances the walk and keeps it in `[0, n]`, so it ends in at most `n` steps.
- `vector<int> factorize(int m) const`:
  - Guard, `m = std::clamp(m, 0, size());`: with assertions off, a length outside `[0, size()]` would read outside `mn`, and the cuts could grow without bound.
- `inline bool nextLyndonWord(vector<int> &w, int n, int k)`:
  - Guard, `for (int i = m; m && i < n; ++i) { w.push_back(w[i - m]); }`: with assertions off, an empty word has no symbol to repeat, and the loop would read past the end.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): Lyndon-word rank, unrank and k-th word (exponential counts need big integers; no competitive-programming catalog has them).
- Runs (`26`) can consume `lyndonArray` and `lyndonTree` under both orders; de Bruijn sequences (`41`) can consume `nextLyndonWord`; per-prefix lexicographically minimal suffixes (`22`) are `IncrementalLyndon::minSuffix`.

## Feature-to-Test Map

Runner: [`014-lyndon_tester.py`](<../../96-Local Testing/07-Strings/014-lyndon_tester.py>). The oracle tests Lyndon-ness directly (strictly below every proper suffix, O(n^2)) and factorizes greedily by longest Lyndon prefix.

| Operation | Coverage |
|---|---|
| duval, longestLyndonPrefix, isLyndon | Exhaustive ternary strings through length 6/8/9 (quick/full/stress); 200/1500/10000 random byte strings (some periodic, a third over 256 bytes), also as extreme-`lng` vectors; 256 bytes ascending and descending; brute factors checked non-increasing. |
| standardFactorization | Every Lyndon case of length at least 2 against the longest proper Lyndon suffix; the left part checked Lyndon. |
| lyndonArray, suffixFactorization | Every position of every case against brute longest Lyndon prefixes and brute suffix factorizations; large unary closed form. Byte order: every string over `{00, 7f, 80, ff}` through length 5/7/7 (quick/full/stress) as `string`, through 5/6/6 as `vector<char>` and `vector<signed char>` (signed order), and through 5 as `vector<unsigned char>` and `u8string`, against the brute force. Non-byte path: 200/1000/2000 random `vector<string>`, `deque<int16_t>` and `vector<uint16_t>` cases of length at most 20 against the brute force. Large: random 256-byte, random `{00, ff}` and `(7f^4 80)^*` strings of length 20000/1000000/1000000, every position checked against the independent `07` prefix-doubling suffix array (`SuffixArray<int>::doubling` over unsigned byte codes): suffix `i + res[i]` smaller, every suffix strictly inside larger by sparse-table minimum; `vector<char>` equal to `string`. |
| LyndonTree, lyndonTree | Node count `2n - factors`, roots equal to the factors, every node Lyndon, leaves, child partition, right child equal to the brute longest proper Lyndon suffix; large trees checked for size and contiguous roots. |
| IncrementalLyndon: add, size, minSuffix, factorize | After every add, `factorize(p)` and `minSuffix(p)` for every prefix `p` against the brute factorization and minimal suffix. |
| nextLyndonWord, lyndonWords | All words of length up to `n` over `k <= 4` letters, filtered by the brute test and sorted, compared with both enumeration modes for `n <= 6/9/11`; the successor of every word and clearing after the last; the empty word with assertions off. |
| cross-checks at scale | Duval, IncrementalLyndon and `suffixFactorization(lyndonArray(s), 0)` agree on random binary, `a^6 b` periodic and Thue–Morse strings of length 20000/300000/1000000. |
| `<<` and `debugView` of LyndonTree and IncrementalLyndon | `printing()`: literal text of `<<` and of the hook for the empty values, the tree of `001` and two `int` symbols |
| Lite form: lyndonArrayLite | Against the brute force on every case and byte order, and the full function on the large texts |

Checked builds run twelve precondition probes: `standardFactorization` on a single letter and on a non-Lyndon word, `lyndonTree` with a zero and an overflowing length, `suffixFactorization` below and above range and through a zero-length entry, `minSuffix` above range, `factorize` below range, `nextLyndonWord` on an empty and an over-long word, `lyndonWords` with negative `n`.

The build without assertions also runs `violated()`: `factorize` below and above range, and `suffixFactorization` from a start or through entries out of range.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 1,822 tokens identical before one declaration of data members was split in two. Printing: `<<` and the hooks of `LyndonTree` and `IncrementalLyndon`, with the printing test. Other code changes: `factorize` clamps its length (Internals). The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: the clamp of `factorize`, with its `NDEBUG` test (a length out of range allocated without bound). The coverage run then showed the unmarked guard of `nextLyndonWord`, now tagged and tested.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: with assertions off, `suffixFactorization` clamps its start and entries, which read out of bounds; the bound of `upper` in `saisLite`.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `014-lyndon full g++` | PASS, 3 configurations, each with 51,340 cases and 7,820,346 checks at most; 12 assertion probes; `MEMORY peak=1511MB` |
| `014-lyndon full g++-14` | PASS, 3 configurations, each with 51,340 cases and 7,820,346 checks at most; 12 assertion probes; `MEMORY peak=1459MB` |
| `014-lyndon stress` | PASS, 3 configurations, each with 91,023 cases and 20,729,920 checks at most; 12 assertion probes; `MEMORY peak=917MB` |
| `014-lyndon coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 17 names measured, 1 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `811dc1f4f1bf`; `05-testing.md`, Coverage), the stage `014-lyndon coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 113 lines with a counter in 2 builds, none never executed; Lite form: 51 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 56 branches, 12 with an outcome never taken; Lite form: 31 branches, 1 with an outcome never taken
```

Coverage run (2026-12-23, lite blob `4a4f2c57acfa`), the same stage, for `014-lyndon_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 24, 28, 40, 47, 90, 106, 110, 125, 137, 140, 157, 166.
- Lite form, lines never run and branch outcomes never taken: the failure path of the assertion on line 15.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.1 + 3.6 s, checked 25.8 + 41.4 s, ASan-UBSan 26.4 + 56.1 s. Peak 1173 MB, pre-flight quick 894 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 5.8 s, checked 38.7 + 71.1 s, ASan-UBSan 41.0 + 82.6 s. Peak 1126 MB, pre-flight quick 950 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 33.4 + 0.6 s, checked 23.5 + 34.4 s. Peak 892 MB. |
| `python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 3.1 s, checked 11.0 + 16.9 s, ASan-UBSan 11.2 + 65.3 s. Peak 1063 MB, pre-flight quick 52 MB. |

Tester runs on the final code, the latest with check counts: 2026-10-12 (SA-IS `lyndonArray`, quick and full rerun after the unused `07` include was dropped), except the two full lines, which are the 2026-10-19 ST03 rerun with the large oracle `SuffixArray<int>::doubling`, before `07`'s final code-range cutoff ([007-suffixarray.md](007-suffixarray.md#commands-and-results)):

```bash
python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode quick --seed 1  # PASS, 2 configurations, 1,125,301 checks, 12 assertion probes
python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode full  # PASS, 7,698,991 checks per configuration, MEMORY peak 872 MB
CXX=g++-14 python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode full  # PASS, same counts, MEMORY peak 767 MB
python3 '96-Local Testing/07-Strings/014-lyndon_tester.py' --mode stress --seed 3  # PASS, 3 configurations, 20,745,777 checks (optimized, ASan/UBSan), 7,725,613 (checked), MEMORY peak 960 MB
python3 '96-Local Testing/07-Strings/029-bwt_tester.py' --mode quick --seed 1  # PASS, 2 configurations, 5 assertion probes
python3 '96-Local Testing/02-integration.py' --sanitizers  # PASS, 136 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace, sanitizer self-tests
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 1 --no-integration  # PASS, 20 suites
python3 '96-Local Testing/03-consistency.py' --braces '07-Strings/014-lyndon.hpp' '96-Local Testing/07-Strings/014-lyndon_tester.cpp'  # no violations
python3 '96-Local Testing/03-consistency.py'  # errors: []
```

Machine code (2026-12-25, header blob `acd3cd1f1d38`, base blob `811dc1f4f1bf`): identical against ed5217f1f54a, 3 builds, 1359 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `cc6093fc636b`, base blob `4a4f2c57acfa`): identical against ed5217f1f54a, 3 builds, 1359 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Duval is linear and needs no benchmark. `lyndonArray` on `07`'s prefix-doubling suffix array (`doubling`) against `12` SA-IS (`sais`), identical outputs checked; ad-hoc driver under `_00_memory_cap.py` (peak 180 MB), i9-11900H, `g++` 16.2 `-std=gnu++20 -O2`, seed 1, median of 7 runs after one warm-up check run:

| n | input | `doubling` ms | `sais` ms | speedup |
|---|---|---|---|---|
| 10^6 | random 256 bytes | 208.6 | 86.0 | 2.4x |
| 10^6 | unary | 176.0 | 19.4 | 9.1x |
| 10^6 | random binary | 154.6 | 79.7 | 1.9x |
| 10^6 | random `int` in [0, 10^9) | 286.0 | 216.1 | 1.3x |
| 4·10^6 | random 256 bytes | 1208.1 | 432.3 | 2.8x |
| 4·10^6 | unary | 925.0 | 87.2 | 10.6x |
| 4·10^6 | random binary | 1016.6 | 401.3 | 2.5x |
| 4·10^6 | random `int` in [0, 10^9) | 1604.9 | 1134.9 | 1.4x |

## Sources

Code is independently implemented from the invariants above.

- [cp-algorithms, Lyndon factorization](https://cp-algorithms.com/string/lyndon_factorization.html) (fetched 2026-10-10): Duval's algorithm and its linear bound.
- [OI Wiki, Lyndon 分解](https://oi-wiki.org/string/lyndon/) (fetched 2026-10-10): Duval, minimal rotation application.
- [maspypy `lyndon.hpp`](https://maspypy.github.io/library/string/lyndon.hpp) (fetched 2026-10-10): incremental Lyndon factorization (`add`, per-prefix minimal suffix, factorize); [`lex_min_suffix_for_all_prefix.hpp`](https://maspypy.github.io/library/string/lex_min_suffix_for_all_prefix.hpp) is its projection.
- [hitonanode `lyndon.hpp`](https://hitonanode.github.io/cplib-cpp/string/lyndon.hpp) (fetched 2026-10-10): generic Duval, longest Lyndon prefixes, Lyndon-word enumeration up to length `n`.
- [Library Checker `lyndon_factorization`](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/lyndon_factorization/task.md) (fetched 2026-10-10): cut-vector output format.
- Catalog sweep 2026-10-10 in [00-sources.md](00-sources.md); adopted: `IncrementalLyndon`, `suffixFactorization`, `nextLyndonWord`.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): Lyndon 分解, Duval算法, 最小后缀.

## History

- 2026-10-10: implemented and verified (ST07), independent review found 4 issues, fixed.
- 2026-10-12: `lyndonArray` moved from prefix doubling to `12` SA-IS (O(n) on bytes), byte-order, non-byte and large suffix-array checks added, the unused `007-suffixarray.hpp` include dropped; full suite passed on g++ and g++-14.
- 2026-10-19: ST03, the large oracle is now `SuffixArray<int>::doubling` (the `07` constructors call SA-IS); full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: OI Wiki page titles and common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
