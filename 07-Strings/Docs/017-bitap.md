# 017-bitap.hpp — Evidence

`017-bitap.hpp` (batch ST08, package ST08) holds the bit-parallel matchers: pattern masks (plain patterns and character classes), Shift-And and Shift-Or for patterns of at most 64 symbols, multiword Shift-Or with active-word tracking, k-mismatch and k-edit (Wu–Manber) Bitap for any pattern length, and `BitsetText`, a text stored as per-symbol position bitsets that answers occurrence queries under point updates (the Codeforces 914F technique). Contest profile, GNU C++20, plain `ulng` words, no ISA code. Myers' bit-vector edit distance and bit-parallel LCS stay in `18` and `19`.

## Contracts

Symbols are `char` (read as unsigned bytes, default `S = 256`) or integers in `[0, S)`; pattern and text symbols are asserted in range once at entry. Sizes are below `INT_MAX`. Exact searches return all starts ascending with overlaps; the empty pattern gives `0..n`. Every search has two overloads: `f(masks, text, ...)` takes a prebuilt `PatternMasks` (reusable across texts, and the only way to search character classes), and `f(pattern, text, ..., S = 256)` builds the masks first.

### PatternMasks, patternMasks

`PatternMasks{m, sigma, words, bits}` stores `words = ceil(m / 64)` words per symbol: bit `i % 64` of `bits[c * words + i / 64]` is set when pattern position `i` accepts `c` (Shift-And convention). `masks[c]` points to symbol `c`'s words and `accepts(i, c)` reads one bit. Memory O(S * words).

- `patternMasks(pattern, S)` sets one symbol per position, in O(m + S * words).
- `patternMasks(classes, S)` accepts at position `i` exactly the symbols listed in `classes[i]`, in O(sum |classes[i]| + S * words). Duplicates are harmless, an empty class accepts nothing and a full class is a wildcard.

### shiftAnd, shiftOr

`m <= 64` (asserted), O(n) scan. Shift-And keeps `D = ((D << 1) | 1) & mask[c]` and reports when bit `m - 1` is set. Shift-Or keeps the complement `D = (D << 1) | ~mask[c]` (precomputed per symbol in O(S)) and reports when bit `m - 1` is clear.

### shiftOrMultiword

Any `m`. The Shift-Or state spans `words` words. Words above the highest one holding a live prefix (a zero bit) are all ones and unchanged by a step, so each step updates only words `0..top + 1` and then lowers `top` past all-ones words. Bits above `m - 1` in the last word stay one because the complemented masks are one there. Worst case O(n * words), for example a unary text and pattern; when live prefixes rarely exceed `a * 64` symbols a step costs O(a + 1).

### bitapHamming(…, k)

Returns the starts `s` in `[0, n - m]` with at most `k` positions `i` where `pattern[i]` does not accept `text[s + i]`. Rows `R_0..R_k` run Shift-And with error counts, `R'_d = ((R_d << 1 | 1) & mask[c]) | (R_{d-1} << 1 | 1)`, updated from `d = k` down so the previous row is still old. `k >= 0` (asserted); `k > m` is clamped to `m`. O(n * (k + 1) * words) time, O(k * words + out) memory.

### bitapEdit(…, k)

Wu–Manber: returns every end `e` in `[0, n]` such that some substring `text[s, e)` is within Levenshtein distance `k` of the pattern; a class mismatch costs one substitution. Initial rows have `d` low bits set (deleting the first `d` pattern symbols), so `e = 0` is reported exactly when `m <= k`. The update for ascending `d` is `R'_d = ((R_d << 1 | 1) & mask[c]) | R_{d-1} | (R_{d-1} << 1 | 1) | (R'_{d-1} << 1 | 1)` (match, insertion, substitution, deletion). Same bounds as `bitapHamming`. For large `k`, Myers' bit-vector search (O(n * ceil(m / w)), independent of `k`) is asymptotically better; `myersSearch`, in the backlog since SUP38, while `18` owns Myers' edit distance. This function is the named Wu–Manber algorithm.

### BitsetText

`BitsetText(s, S = 256)` stores the symbols and one bitset of `ceil(n / 64)` words per symbol, O(n + S * n / 64) setup and memory.

- `get(i)` and `set(i, c)` (`0 <= i < n`, `0 <= c < S`, asserted) are O(1).
- `count(pattern, l = 0, r = -1)` and `occurrences(pattern, l, r)` consider the starts `i` in `[l, r - m]`, that is the occurrences inside `[l, r)`; exactly `r = -1` means `n`, otherwise `0 <= l <= r <= n` (asserted). The candidate words covering those starts are intersected with `bits[pattern[j]] >> j` for every `j`, so a query costs O(m * ((r - l) / 64 + 1)). Pattern symbols outside `[0, S)` match nothing; the empty pattern occurs at every start in `[l, r]`. `count` returns `int`, `occurrences` the starts ascending.
- `scan(pattern, l, r, f)` exposes the raw candidate words: in `f(w, x)`, bit `b` of `x` is start `64 * w + b`.
- Queries do not mutate; `set` changes only later answers.

### Printing

`<<` of `PatternMasks` writes `m sigma words`, then one line of `words` mask words per symbol; its hook records the four fields. `<<` of `BitsetText` writes the symbols as integers in order, apart by one space (nothing when empty); its hook records `text`, `sigma` and `bits`.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `template<typename P> PatternMasks patternMasks(const P &pattern, int sigma = 256)`:
  - Guard, `if (int c = bitap_detail::code(pattern[i]); 0 <= c && c < sigma) { res.bits[lng(c) * words + (i >> 6)] |= 1ULL << (i & 63); }}`: with assertions off, a symbol outside `[0, S)` sets no bit, so its position matches nothing, instead of a write outside the masks.
- `inline PatternMasks patternMasks(const vector<vector<int>> &classes, int sigma)`:
  - Guard, `if (0 <= c && c < sigma) { res.bits[lng(c) * words + (i >> 6)] |= 1ULL << (i & 63); }}}`: as for a pattern.
- `void set(int i, int c)`:
  - Guard, `if (!ok) { return; }`: with assertions off, a position or symbol out of range changes nothing instead of a write outside `text` or `bits`; the constructor leaves such a symbol of its text without a bit, and `get` reads 0 there.
- `template<typename P, typename F> void scan(const P &pattern, int l, int r, F f) const`:
  - Guard, `r = std::clamp(r, 0, min(n, INT_MAX - 1)); l = std::clamp(l, 0, r);`: with assertions off, a range past the text would allocate and scan up to `INT_MAX` candidates and read outside `bits`; the loop to `r = INT_MAX` for the empty pattern would never end, also on a text of `INT_MAX` symbols.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): multi-pattern Shift-And, optional or repeatable symbols and bounded gaps.
- Glushkov regex simulation is row `24` (`Nfa: fromRegex (Glushkov)`) and BNDM row `49` (`bndm`), both planned.
- `BitsetText` memory is `S * n / 8` bytes, which for byte texts (`S = 256`) is `32 n` bytes.

## Feature-to-Test Map

Runner: [`017-bitap_tester.py`](<../../96-Local Testing/07-Strings/017-bitap_tester.py>). Oracles: brute window scans (exact and Hamming), Sellers' semi-global edit DP (checked against brute Levenshtein over every substring on small cases), and brute substring scans for `BitsetText`.

| Operation | Coverage |
|---|---|
| patternMasks (both), PatternMasks::accepts | Every case, every position and symbol against the class lists. |
| shiftAnd, shiftOr | Every case with `m <= 64`, masks and pattern overloads; byte strings; large binary texts at `m` = 1, 63, 64. |
| shiftOrMultiword | Every case (up to 200 symbols, four words); a large binary text at `m` = 1, 63, 64, 65, 130, 1000; a unary 300-symbol pattern over a unary text. |
| bitapHamming, bitapEdit | Every case for `k` in {0, 1, 2, 3, m/2, m-1, m, m+2} (deduplicated), both overloads; brute Levenshtein on exhaustive cases; a large binary text (20000/100000/500000 symbols) at `m <= 130`. |
| Character classes | Exhaustive ternary class patterns (each position any of the 8 subsets, empty and wildcard included) and random class patterns. |
| BitsetText (get, set, scan, count, occurrences) | 40/500/5000 random texts (quick/full/stress) up to 400 symbols, alphabets 1..3 and 256, 30 interleaved `set`/`get`/range queries each, `scan` with its words ascending and its bits equal to the brute starts, patterns up to 150 symbols, default ranges, foreign symbols (`-1`, `S`), byte-string construction; a 20000/200000-symbol binary text with updates. |
| `<<` and `debugView` of PatternMasks and BitsetText | `printing()`: literal text of `<<` and of the hook for the default values, one and two words per symbol and a binary text |

Exhaustive cases: binary patterns through length 3/4/5 against binary texts through 5/7/8, and ternary class patterns through length 2 against texts through 4/4/5. Random cases: 100/1500/6000, alphabets 1..4 and 256, half with `m < 70` and half up to 200, a third periodic. Checked builds run nine precondition probes: Shift-And and Shift-Or with `m = 65`; text, pattern and class symbols outside the alphabet; negative `k`; `BitsetText::set` out of range; `l > r`; `r = -5`. The build without assertions also runs `violated()`: ranges and `set` outside the text, a text of `INT_MAX` symbols with the empty pattern, and symbols outside the alphabet in texts, patterns and classes.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 2,817 tokens identical. Printing: `<<` and the hooks of `PatternMasks` and `BitsetText`, with the printing test. Other code changes: none. Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: a direct test of `BitsetText::scan`.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: the word count overflowed for more than `INT_MAX - 63` symbols (checked by hand with a pattern of `INT_MAX - 1`). With assertions off, `scan` clamps its range, which ran or allocated without bound, and a symbol outside the alphabet is skipped instead of written outside the masks. `scan` also ends for the empty pattern on a text of `INT_MAX` symbols, and drops a test that always held.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `017-bitap full g++` | PASS, 3 configurations, each with 18,238 cases and 8,078,183 checks at most; 9 assertion probes; `MEMORY peak=976MB` |
| `017-bitap full g++-14` | PASS, 3 configurations, each with 18,238 cases and 8,078,183 checks at most; 9 assertion probes; `MEMORY peak=1018MB` |
| `017-bitap stress` | PASS, 3 configurations, each with 64,765 cases and 31,443,945 checks at most; 9 assertion probes; `MEMORY peak=763MB` |
| `017-bitap coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 16 names measured, none over 88 lines |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `01f6abed8afe`; `05-testing.md`, Coverage), the stage `017-bitap coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 166 lines with a counter in 2 builds, 2 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 72 branches, 11 with an outcome never taken
```

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 31, 40, 74, 83, 87, 96, 112, 178, 183, 188, 196; line 175, the defaulted constructor, which the compiler generates; line 188, the text of `assert(ok);`, which gcov counts on the failure path alone.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20. The checked build runs stress at full sizes.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.3 + 2.5 s, checked 16.6 + 47.2 s, ASan-UBSan 19.0 + 40.4 s. Peak 918 MB, pre-flight quick 739 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.2 + 3.6 s, checked 20.1 + 88.4 s, ASan-UBSan 20.1 + 70.5 s. Peak 997 MB, pre-flight quick 806 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 21.2 + 0.7 s, checked 14.5 + 33.9 s. Peak 744 MB. |
| `python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 3.7 s, checked 5.8 + 19.2 s, ASan-UBSan 6.1 + 63.5 s. Peak 895 MB, pre-flight quick 48 MB. |

Tester runs 2026-10-11 on the final code, the latest with check counts:

```bash
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 1 --no-integration  # PASS, 20 suites (this one: 2 configurations, 9 assertion probes)
python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode full --seed 1  # PASS, 3 configurations, 8,058,159 checks each, MEMORY peak 780 MB
CXX=g++-14 python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode full --seed 2  # PASS, 3 configurations, 7,526,189 checks each, MEMORY peak 721 MB
python3 '96-Local Testing/07-Strings/017-bitap_tester.py' --mode stress --seed 3  # PASS, 3 configurations, 31,339,657 checks (optimized, ASan/UBSan), 7,578,493 (checked), MEMORY peak 845 MB
python3 '96-Local Testing/02-integration.py'  # PASS, 129 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace
python3 '96-Local Testing/02-integration.py' --sanitizers  # FAIL outside this package: the Core 19-poly_tester.cpp self-test is linked alone and misses its second translation unit (otherUnitConvolution); all earlier stages passed
python3 '96-Local Testing/03-consistency.py'  # PASS, errors: []
```

Machine code (2026-12-25, header blob `f69fa5110854`, base blob `01f6abed8afe`): identical against ed5217f1f54a, 3 builds, 471 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

Each function is one algorithm, with no dispatch threshold and no Barrett or Montgomery reduction; the single-word and multiword functions keep separate names (the row's contract), so no benchmark is required.

## Sources

Code is independently implemented from the cited descriptions.

- [Lecroq, Shift-Or](https://www-igm.univ-eiffel.fr/~lecroq/string/node6.html) (fetched 2026-10-10): Shift-Or with complemented masks, `m <= w`.
- [Wikipedia, Bitap algorithm](https://en.wikipedia.org/wiki/Bitap_algorithm) (fetched 2026-10-10): exact, k-mismatch and Wu–Manber k-error recurrences; character classes credited to Baeza-Yates–Gonnet.
- [G. Navarro, "Pattern Matching", J. Applied Statistics 2004](https://users.dcc.uchile.cl/~gnavarro/ps/jstat04.pdf) (pages 1–6 and 8–13 read 2026-10-10): classes, multiword simulation, error recurrences.
- Codeforces 914F, statement read 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)): point updates `1 i c` and queries `2 l r y` counting the occurrences of `y` inside `s[l, r]` (1-based), `|s|, q ≤ 10^5`, total `|y| ≤ 10^5`. That is `BitsetText::set` and `count(y, l - 1, r)`. The statement names no technique; the bitset AND comes from search results, and the cost rests on the contract's own argument.
- Catalog sweep in [00-sources.md](00-sources.md#fetched-2026-10-10-st08st20st23-sweeps).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 位并行匹配, 近似匹配, 模糊匹配, 近似字符串匹配, 汉明距离匹配.

## History

- 2026-10-11: implemented and verified (ST08), independent review found 1 defect, fixed.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts); independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
