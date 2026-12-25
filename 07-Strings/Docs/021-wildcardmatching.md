# 021-wildcardmatching.hpp — Evidence

`021-wildcardmatching.hpp` (batch ST21, package ST21) holds single-symbol wildcard matching with wildcards in the text, the pattern or both (Clifford–Clifford with random symbol values, Monte Carlo; bitwise alphabet decomposition, exact), whole-text glob matching with `*` and `?` by greedy leftmost segments, and `GlobAutomaton`, the bit-parallel NFA of a glob for streaming texts. Contest profile, GNU C++20, number-theoretic transforms from `05-Mathematics/013-convolution.hpp` over `mint` (998244353), no ISA code.

## Contracts

Sequences are `string`, `string_view` or `vector<T>` for integral `T` (any type with `value_type`, `size()` and `operator[]`; string literals need a `string_view`). `char` symbols compare as unsigned bytes for ranking and equality, integral symbols by value as 64-bit words, also where the text, the pattern and the wildcard mix both. Sizes are below `INT_MAX`. The pattern of both matchers has at most `2^22` symbols (asserted at entry), and so does every middle glob segment holding `any` (asserted when that segment is searched). This keeps every block within the `2^23` NTT limit and makes `m * bit_width(S) < 998244353`. Under `NDEBUG` a longer pattern returns no starts, and such a glob segment matches nowhere, instead of overrunning the transform. Results are all match starts ascending, overlaps included; the empty pattern matches at `0..n`; a pattern longer than the text has none.

### Matching Engine (Both Matchers)

A start `i` matches when every position `j` has `pattern[j]` or `text[i + j]` equal to the wildcard, or both equal. Both matchers first run the exact scan `wildcard_detail::scan`: starts ascend, each compares until its first mismatch, and the scan may spend `BUDGET = 16` comparisons per examined start plus `16 * m` in total; typical texts end there in O(n + m). When the budget runs out, the remaining starts go to the block convolution: blocks of `bit_ceil(min(n', SPREAD * m))` text symbols (`SPREAD = 8`, `n'` the remaining length, capped at `2^23`), overlapping by `m - 1`, against the transformed reversed pattern rows, so each block yields `len - m + 1` starts from one cyclic transform per text row and one inverse. Worst case O(16 * (n + m)) for the scan plus O(n * log(m + 1) * rows) for the blocks.

### wildcardMatch(text, pattern, wildcard, seed = CustomHash::rnd)

Clifford–Clifford: symbol `x` gets the value `1 + splitMix64(seed ^ x) mod (p - 1)` and the wildcard 0, and a start matches exactly when `sum_j p_j t_j (p_j - t_j)^2 = sum p^3 t - 2 p^2 t^2 + p t^3` is zero over the integers (three text rows, three pattern rows). Modulo `p = 998244353`, this sum, as a polynomial in independent uniform symbol values, has a nonzero coefficient (the count of the pair, below `p`) on `x_a^3 x_b` for every mismatching pair `{a, b}`, so by Schwartz–Zippel over the `p - 1` possible values a non-matching start is reported with probability at most `4 / (p - 1)`. Starts settled by the exact scan are never wrong. A fixed `seed` reproduces the run. `T: O(n log(m + 1))`, `M: O(n + m)`.

### wildcardMatchDeterministic(text, pattern, wildcard)

Exact. Pattern symbols are ranked `0..S-1` in sorted order, other text symbols get rank `S`, wildcards are excluded. Fischer–Paterson bitwise alphabet decomposition: with `W` the non-wildcard indicators, `pop` the popcount of a rank and `P_b`, `T_b` its bit `b`, the sum over positions of `popcount(p xor t)` on non-wildcard pairs is `popP * Wt + Wp * popT - 2 sum_b P_b * T_b`. It is at most `m * bit_width(S) < p`, so it is zero modulo `p` exactly when the start matches. `2 + bit_width(S)` rows. `T: O(n log(m + 1) log(S + 1))`, `M: O(n + m log(S + 1))`.

### globMatch(text, pattern, any = '?', star = '*')

Bytes; the whole text must match. `star` matches any run, the empty one included; `any` matches one symbol; there are no escapes, so the two metacharacters cannot be literal. Without `star`, the lengths must agree and every position must fit. Otherwise the pattern splits into `S_0 * S_1 * ... * S_k`: `S_0` must fit the text start and `S_k` the text end without overlapping, and each middle segment takes its leftmost occurrence after the previous one, which is optimal by exchange. Empty middle segments come from consecutive stars and match where they are. A segment without `any` is found with `KmpMatcher` (`001-prefixfunction.hpp`); a segment with `any` uses the budgeted scan, with the budget growing with the scanned starts, then the exact blocks with early exit, so a search that advances `d` symbols costs O((d + |S_i|) log |S_i| log S) at worst. Total O(n + m) without `any`, O((n + m) log(m + 1) log(S + 1)) otherwise; `M: O(m)`.

### GlobAutomaton

`GlobAutomaton(pattern, any, star)` works on bytes. The `k` non-star symbols become `PatternMasks` positions (`017-bitap.hpp`), with `k / 64 + 1` words so the accepting bit `k` fits; `any` positions are ORed into all 256 masks in O(256 * words). Bit `i` of `state` means the text read so far matches the pattern up to its `i`-th non-star symbol, and a star before position `i` sets loop bit `i`. One step is `state = ((state & mask[c]) << 1) | (state & loops)`; a star needs no epsilon move, because the boundary state is the state both before and after it. `reset()` restores the initial state (bit 0); `step(c)` consumes one byte and returns `accepted()`, which is true when the text read so far matches the whole pattern. `S: O(m + 256 * k / w)`, `U: O(k / w + 1)`, `Q: O(1)`, `M: O(256 * k / w)`. Streaming several texts needs `reset()` between them; a match ending anywhere is a pattern with a leading star.

### Aliases

Library Checker `wildcard_pattern_matching` (0/1 per start): set entries from the returned starts. maspypy `wildcard_pattern_matching` (`vc<bool>`), Nyaan/ei1333 `WildcardPatternMatching` (`vector<int>`), cp-algorithms FFT matching with pattern wildcards: `wildcardMatch` or `wildcardMatchDeterministic`. Glob DP ("variable-length star DP", LeetCode 44): `globMatch` for one text, `GlobAutomaton` for per-prefix answers.

Search aliases (SUP24, grab --find): 通配符匹配, 带通配符匹配, 通配符.

### Printing

`<<` of `GlobAutomaton` writes its `masks` as `PatternMasks` prints them ([017-bitap.md](017-bitap.md)), then a line of `loops` words and a line of `state` words; the `debugView` hook records `masks`, `loops` and `state`.

### Lite Forms

`021-wildcardmatching_lite.hpp` holds three forms over one block convolution (`correlateLite` with the transform `nttLite`, whose constants are a primitive `2^23`-th root of 1 modulo 998244353, `3^119`, and its inverse), without the exact scan of the full matchers, so each text costs the transforms, O((n + m) * log(m + 1)) per row; the results are the same.

- `wildcardMatchLite(text, pattern, wildcard, seed)`: `S` a `string` or a vector of integers, symbol values from the splitmix64 mix of `seed ^ symbol`, as in the full function; the full function's error bound per start, 4 / 998244352, holds for each start that does not match. The seed has no default: the caller passes one an opponent cannot guess.
- `wildcardMatchDeterministicLite(text, pattern, wildcard)`: exact, through the bits of the symbols' ranks.
- `globMatchLite(text, pattern, any, star)`: the greedy segments of the full function, each middle segment found by the exact matcher (`exactLite`), which stops at the first match, with the 10 rows of a byte alphabet; O((n + m) * log(m + 1)). Every middle segment is limited to `2^22` symbols (asserted), where the full function limits only those that hold `any`.

`GlobAutomaton` prints in at most 88 lines.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `inline int leftmost(string_view text, int from, int end, string_view seg, char any)`:
  - Guard, `if (m > LIMIT / 2) { return -1; }`: with assertions off, a segment past the transform limit matches nowhere instead of overrunning the transform.
- `vector<int> wildcardMatch(const S &text, const P &pattern, typename S::value_type wildcard, ulng seed = CustomHash::rnd)`:
  - Guard, `if (text.size() >= INT_MAX || pattern.size() > wildcard_detail::LIMIT / 2) { return res; }`: with assertions off, a pattern past the transform limit matches nowhere instead of overrunning the transform, and so does any pattern on a text of `INT_MAX` symbols or more, where the starts of the empty pattern would pass `INT_MAX` without end.
- `vector<int> wildcardMatchDeterministic(const S &text, const P &pattern, typename S::value_type wildcard)`:
  - Guard, `if (text.size() >= INT_MAX || pattern.size() > wildcard_detail::LIMIT / 2) { return res; }`: as in `wildcardMatch`.
- `inline bool globMatch(string_view text, string_view pattern, char any = '?', char star = '*')`:
  - Guard, `if (text.size() >= INT_MAX || pattern.size() >= INT_MAX) { return false; }`: with assertions off, the last starts of a longer text overflow `int` in `leftmost`, which then writes outside its buffers.
- `template<typename G, typename H> void correlateLite(vector<vector<ulng>> rows, int from, int to, G value, H hit)`:
  - Guard, `if (to - from < m || m > 1 << 22) { return; }`: with assertions off, a longer pattern would make the stride `len - m + 1` of the blocks nonpositive and the loop endless. The first test is the case without a start.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): Kalai's one-convolution randomized matcher, the single-backtrack iterative glob, dynamic wildcard matching and wildcard indexing.
- `wildcardMatch` defaults to the per-process `CustomHash::rnd` seed; pass a fixed seed for reproducible runs. Its Monte Carlo bound needs independent uniform symbol values, which the seeded splitmix64 hashes model.
- Tests include `06-Miscellaneous/002-customhash.hpp` first under a `-Wshadow` suppression, since its constructor parameter `seed` shadows the member (owned by MI01). This header builds with `-Wshadow`.

## Feature-to-Test Map

Runner: [`021-wildcardmatching_tester.py`](<../../96-Local Testing/07-Strings/021-wildcardmatching_tester.py>). Oracles: brute window scans at every start, and the glob DP over (text prefix, pattern prefix), itself checked against exponential backtracking on tiny inputs.

| Operation | Coverage |
|---|---|
| wildcardMatch, wildcardMatchDeterministic | Exhaustive texts over `{a,b,?}` against patterns over `{a,b,?}` (quick 5/3, full 7/4, stress 8/5 symbols). Random cases with cheap texts, unary texts and late unary tails, at least a tenth (asserted) handing over to the blocks. Budget neighbours `m` = 14..19; single and multiple blocks (`n` = `m - 1`, `m`, `m + 1`, `8m`, `8m + 1`, `30m`). All-wildcard texts and patterns; `lng` symbols with `LLONG_MIN` as the wildcard; high bytes with NUL as the wildcard; `int` symbols with 0; fresh seeds per case. `mixedTypes()`: 100/1000 rounds of `char` beside `int` with bytes above 127, and a pattern whose last symbol alone, a negative integer, fails in the blocks. The build without assertions also runs `violated()`, a text of `INT_MAX` symbols. Large texts (30000/300000/1500000) with `m` = 41, 1000, `min(30000, n / 4)`, and a periodic text with an analytic oracle (even starts). |
| globMatch | Exhaustive binary texts (quick 4, full 6, stress 7) against patterns over `{a,b,?,*}` (4/5/6). Random globs with KMP, naive and convolution segments; consecutive, leading and trailing stars; custom metacharacters `#`/`%`; high bytes; multi-block searches in 3000..6000-symbol texts; unary texts whose segments are asserted to hand over to the blocks. A planted 6-segment glob and an absent symbol on the large text. |
| GlobAutomaton (reset, step, accepted) | Every prefix of every glob case against the DP row, `accepted()` before any step, `reset()` and reuse. Automata of 63, 64, 65, 127, 128 and 129 non-star symbols. A planted 6x2000 pattern on the large text. |
| Preconditions | Checked builds abort on a 2^22 + 1 pattern (both matchers), a 2^22 + 1 glob segment holding `any`, and a 2^22 + 1 pattern of `wildcardMatchLite`. |
| Wide alphabets on the block path | 10/60/60 `int` cases with up to 2000 distinct pattern symbols (13 rows) behind a zero prefix, and 60-byte-alphabet glob segments, each asserted to hand over to the blocks. |
| `<<` and `debugView` of GlobAutomaton | `printing()`: literal text of `<<` and of the hook for the empty pattern, `a*` before and after a step, and a pattern of two words |
| Lite forms: wildcardMatchLite, wildcardMatchDeterministicLite, globMatchLite | On every case of the full matchers against the brute scans and the glob DP, large texts included |

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 3,251 tokens identical. Printing: `<<` and the hook of `GlobAutomaton`, with the printing test. Other code changes: none. The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: two guard tags with their items, and two sentences on the Lite forms. The stress run then passed its limit of 720 s in the sanitized build: `nttLite` raised a root to a power per level of every transform, and now reads a table of roots.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: both matchers compared a `char` text and an integer pattern by `==` in the scan and by unsigned byte in the blocks, so they lost and invented starts for bytes above 127; one comparison (`pairs`) now serves both, tested on mixed types. The block loops of both forms and the mask index of `GlobAutomaton` computed near `INT_MAX` in 32 bits, where `globMatch` returned a wrong answer (checked by hand on the last blocks of a text of `INT_MAX - 1` symbols, where the old header overflows). With assertions off, both matchers answer nothing on a text of `INT_MAX` symbols, where the empty pattern never ended, and `globMatch` answers `false`, where it wrote outside its buffers.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `021-wildcardmatching full g++` | PASS, 3 configurations, each with 573,685 cases and 3,912,975 checks at most; 4 assertion probes; `MEMORY peak=1409MB` |
| `021-wildcardmatching full g++-14` | PASS, 3 configurations, each with 573,685 cases and 3,912,975 checks at most; 4 assertion probes; `MEMORY peak=1423MB` |
| `021-wildcardmatching stress` | PASS, 3 configurations, each with 4,989,051 cases and 30,663,854 checks at most; 4 assertion probes; `MEMORY peak=1407MB` |
| `021-wildcardmatching coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 8 names measured, 3 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `4e3ef37995ef`; `05-testing.md`, Coverage), the stage `021-wildcardmatching coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/021-wildcardmatching_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 182 lines with a counter in 2 builds, none never executed; Lite form: 100 lines with a counter in 2 builds, 3 never executed; no function body without a counter
# branches: the arcs of the same gcov run, since clang++ 23.1.5 cannot build this tester (below)
```

Coverage run (2026-12-23, lite blob `759a17fa15e5`), the same stage, for `021-wildcardmatching_lite.hpp`.

- Header, lines never run: none.
- Lite form, lines never run: lines 9, 10, 11, the lambda that builds the root table of `nttLite`, which runs only in constant evaluation and whose table every transform tests.
- Branches: `clang++` cannot build this tester, for its constant evaluation of the tables of `01-Core/07-modint.hpp`: one unit alone was stopped after 590 s at 10.7 GB. Of gcov's arcs, those never taken are exception edges, the empty checks of containers that are never empty, and tests another instantiation takes; at the level of the source, the failure paths of the assertions, the guards of Internals on a text, pattern or segment past its limit (lines 108, 136, 161 and 176, and the second test of line 28 of the Lite form), and the exit of the loop of `globMatchLite` on line 104, whose last round always returns.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`; it runs stress at full-mode sizes) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.2 + 3.0 s, checked 23.0 + 27.8 s, ASan-UBSan 22.7 + 45.0 s. Peak 1132 MB, pre-flight quick 919 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.2 + 3.9 s, checked 30.0 + 31.8 s, ASan-UBSan 36.5 + 31.4 s. Peak 1106 MB, pre-flight quick 932 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 23.2 + 0.5 s, checked 23.9 + 20.2 s. Peak 922 MB. |
| `python3 '96-Local Testing/07-Strings/021-wildcardmatching_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 4.7 s, checked 8.5 + 11.6 s, ASan-UBSan 8.7 + 82.5 s. Peak 1042 MB, pre-flight quick 50 MB. |

Tester runs 2026-10-16 on the final code, the latest with check counts:

```bash
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 1 --no-integration  # PASS, 23 suites (this one: 2 configurations, 3 assertion probes)
python3 '96-Local Testing/07-Strings/021-wildcardmatching_tester.py' --mode full --seed 1  # PASS, 3 configurations, 2,936,728 checks each (652 block handovers), 3 assertion probes, MEMORY peak 558 MB
CXX=g++-14 python3 '96-Local Testing/07-Strings/021-wildcardmatching_tester.py' --mode full --seed 2  # PASS, 3 configurations, 2,933,618 checks each, MEMORY peak 572 MB
python3 '96-Local Testing/07-Strings/021-wildcardmatching_tester.py' --mode stress --seed 3  # PASS, 3 configurations, 22,122,502 checks (optimized, ASan/UBSan; 2864 handovers), 2,947,679 (checked), MEMORY peak 1028 MB
python3 '96-Local Testing/07-Strings/021-wildcardmatching_benchmark.py'  # medians in Benchmarks, MEMORY peak 369 MB
python3 '96-Local Testing/02-integration.py'  # PASS, 146 standalone/aggregate headers, scalar/available AVX2 multi-TU, workspace
python3 '96-Local Testing/03-consistency.py'  # PASS, errors: []
```

2026-10-19 MA26/MA41/MA52 follow-up: dependent full run passed (counts not recorded; [013-convolution.md](../../05-Mathematics/Docs/013-convolution.md#commands-and-results)).

Machine code (2026-12-25, header blob `b26855ae8219`, base blob `4e3ef37995ef`): identical against ed5217f1f54a, 3 builds, 968 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `0166ba63d705`, base blob `759a17fa15e5`): identical against ed5217f1f54a, 3 builds, 968 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Driver [`021-wildcardmatching_benchmark.py`](<../../96-Local Testing/07-Strings/021-wildcardmatching_benchmark.py>) (raw JSONL beside it, git-ignored), on the i9-11900H, GCC 16.2.1, `-std=gnu++20 -O2 -DNDEBUG`, seed 20261016, one warmup and five timed repetitions, medians in ms. The reference is the same deterministic path with another scan rate or block length.

Scan budget (n = 2,000,000; rate 0 hands over at once, "naive" never does):

| Input | m | rate 0 | 4 | 8 | 16 | 32 | 64 | naive | wildcardMatch |
|---|---|---|---|---|---|---|---|---|---|
| unary text, pattern `a^(m-1) b` | 32 | 135 | 157 | 154 | 157 | 88 | 91 | 85 | 112 |
| | 256 | 184 | 182 | 184 | 188 | 167 | 179 | 367 | 141 |
| | 4096 | 240 | 241 | 247 | 244 | 243 | 243 | 5905 | 189 |
| periodic `ab`, one late mismatch | 32 | 149 | 146 | 145 | 33 | 32 | 31 | 33 | 29 |
| | 256 | 184 | 185 | 197 | 207 | 204 | 197 | 116 | 164 |
| | 4096 | 246 | 248 | 239 | 245 | 240 | 241 | 1345 | 178 |
| random over 4 symbols | 32 | 183 | 11 | 11 | 11 | 11 | 11 | 10 | 10 |
| | 4096 | 252 | 9 | 9 | 10 | 10 | 10 | 10 | 11 |
| sparse hits every 997 | 256 | 163 | 3 | 3 | 3 | 3 | 3 | 3 | 6 |
| | 4096 | 221 | 223 | 7 | 7 | 7 | 7 | 7 | 10 |

A rate of 16 keeps typical and sparse inputs in the scan (10–60 times faster than the blocks), while adversarial inputs pay at most about 16 comparisons per symbol, about 16% above the blocks alone (157 against 135 ms), before handing over. Larger rates help only patterns of 16..63 symbols on unary-like texts and raise that worst case.

Block spread (n = 4,000,000, random over 4 symbols, every fifth pattern symbol a wildcard; block length `bit_ceil(c * m)`):

| m | c = 2 | 4 | 8 | 16 | 32 | one block |
|---|---|---|---|---|---|---|
| 64 | 541 | 381 | 383 | 385 | 399 | 3534 |
| 1024 | 834 | 678 | 594 | 574 | 663 | 3707 |
| 32768 | 1154 | 853 | 817 | 909 | 978 | 3482 |

`SPREAD = 8` is best or within 4% of best at every `m`; one whole-text block is 4–9 times slower.

Headline (n = 4,000,000): random binary and 26-letter texts with every seventh pattern symbol a wildcard settle in the scan (11–35 ms for `m` = 1000 and 100000, both matchers). Unary adversarial `m = 4096`: `wildcardMatch` 189 ms, deterministic 244 ms. `globMatch` with six planted 2000-symbol segments: 24 ms with `?`, 18 ms without (KMP). `GlobAutomaton` over the 4M-symbol text: 12 ms (k = 64), 71 ms (k = 1024).

## Sources

Code is independently implemented from the cited descriptions; catalog sweep in [00-sources.md](00-sources.md#fetched-2026-10-16-st21st09-sweeps).

- [P. Clifford, R. Clifford, "Simple deterministic wildcard matching", preprint](https://ics.uci.edu/~goodrich/teach/cs262P/notes/StringMatchingWithFFT.pdf) (pages 1–3 read 2026-10-16): the three-convolution sum, block splitting for O(n log m), and the Fischer–Paterson and Kalai references.
- [Library Checker `wildcard_pattern_matching` task](https://github.com/yosupo06/library-checker-problems/blob/master/string/wildcard_pattern_matching/task.md) (fetched 2026-10-16): both-sided wildcards, 0/1 per start.
- [Nyaan](https://nyaannyaan.github.io/library/string/wildcard-pattern-matching.hpp), [ei1333](https://ei1333.github.io/library/string/wildcard-pattern-matching.hpp), [maspypy](https://maspypy.github.io/library/string/wildcard_pattern_matching.hpp) (fetched 2026-10-16 by the researcher): three-prime exact, one caller modulus, and a random shift with three middle products.
- [Wikipedia, Matching wildcards](https://en.wikipedia.org/wiki/Matching_wildcards) and [R. Cox, "Glob matching can be simple and fast too"](https://research.swtch.com/glob) (fetched 2026-10-16): the glob DP and the backtracking hazard. The greedy leftmost-segment bound with block searches is derived here; no fetched source states it.

## Limits and Handoffs

None.

## History

- 2026-10-16: implemented and verified (ST21), independent review found 1 defect and 5 rule findings, fixed; full suite passed on g++ and g++-14.
- 2026-10-19: dependent rerun after the MA26/MA41/MA52 follow-up changed `05-Mathematics/013-convolution.hpp` (no change here): full mode passed (recorded in [013-convolution.md](../../05-Mathematics/Docs/013-convolution.md#commands-and-results)).
- 2026-11-07: SUP24 added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
