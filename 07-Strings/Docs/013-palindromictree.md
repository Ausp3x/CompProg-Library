# 013-palindromictree.hpp — Evidence

`013-palindromictree.hpp` (batch ST07, package ST07) is the eertree (palindromic tree) of Rubinchik and Shur: append-only construction with suffix, series (difference) and parent links, a joint tree over several strings, per-position longest palindromic suffixes, substring palindromic-suffix queries, occurrence counts, and the series-link partition DPs (generic fold, minimum count with witness, even-palindrome partitions). Contest profile, GNU C++20, no ISA code.

## Contracts

### BasicPalindromicTree<S, BASE>, PalindromicTree, PalindromicTreeDense

Symbols are `int`. `S = 0` (`PalindromicTree`) stores transitions in `map<int, int>` and accepts any `int`. `S > 0` (`PalindromicTreeDense<S = 26, BASE = 'a'>`) stores `array<int, S>` and accepts symbols in `[BASE, BASE + S)` (asserted on `append`). String input (`build(string_view)` and the `string_view` constructor) appends bytes as unsigned values 0..255, so NUL and high bytes are valid with `S = 0`. The total stored length `n`, over all strings of a joint tree, is at most `INT_MAX - 3` (asserted on `append`); there are at most `n + 2` nodes. Under `NDEBUG` an out-of-range dense symbol is still appended but creates no transition: results are meaningless, memory stays in bounds.

Nodes: `0` is the imaginary root with `len = -1`, `1` the empty palindrome with `len = 0`; both have `link = 0`, `series = 0`, `parent = 0`, `pos = -1` and `diff = 0`. Every other node `v` is one distinct nonempty palindrome with these fields:

- `len`;
- `link`: the longest proper palindromic suffix (node `1` for length 1);
- `diff = len - nodes[link].len`;
- `series`: the first node on the link chain whose `diff` differs from `diff[v]`, taking `diff = 0` for node `1`, so the walk `v, series[v], ...` reaches `len <= 0` after O(log n) steps;
- `parent`: the node obtained by deleting both end symbols (node `0` for length 1);
- `pos`: end position of the first occurrence, in joint-storage coordinates;
- `next`: children by symbol.

Node ids are creation order, so `link[v] < v` and `parent[v] < v`. The members `s` (all appended symbols), `suffix[i]` (node of the longest palindromic suffix ending at position `i` within its string), `last` (current longest suffix palindrome) and `start` (first position of the current string) are read-only for callers.

Construction and mutation:

- `clear()` resets to the two roots, releasing map storage and keeping vector capacity. `build(t)` clears, then appends every symbol (`string_view`, or a `vector<int>` it copies, so that `t.build(t.s)` works).
- `append(c)` adds one symbol to the current string and returns the new `last`: amortized O(1) link walks plus one transition lookup (O(log(n + 1)) map, O(1) dense) and, dense, the O(S) row of a new node.
- `newString()` starts a new string in the same tree (joint eertree): later palindromes never cross the boundary, existing nodes are shared, and `start` moves to the current size.
- Construction is O(n log(n + 1)) map and O(n * S) dense, by the Rubinchik–Shur amortization: each link step of either walk moves the start of the candidate suffix palindrome right, and that start never moves left between appends. Memory is O(n) map, O(n * S) dense.

Queries (no mutation):

- `size()` counts nodes, roots included; `distinctPalindromes()` = `size() - 2`, the distinct nonempty palindromic substrings of all strings.
- `step(v, c)` returns the child of `v` by `c` (`c X c` for node `X`, `c` for node 0) or `-1`, also for any `int` out of range in the dense tree, `BASE < 0` included.
- `longestSuffixPalindrome(r)`, `r` in `[0, n]` (asserted), is `suffix[r - 1]`, node `1` for `r = 0`.
- `palindrome(v)`, `v >= 2` (asserted), is the half-open interval of the first occurrence.
- `substringSuffixPalindrome(l, r)`, `0 <= l <= r <= n` (asserted) with `l` at or after the start of the string containing `r - 1`, is the length of the longest palindromic suffix of `s[l, r)`, in O(log n). The palindromic suffixes of `s[l, r)` are those of the prefix ending at `r` that fit, and each series group is an arithmetic progression of lengths `len(series) + diff, ..., len`, so the largest fitting member costs O(1) per group.

Counts:

- `occurrenceCounts(l = 0, r = -1)` (exactly `r = -1` means `n`; otherwise `0 <= l <= r <= n`, asserted) returns, per node, the number of occurrences ending at positions in `[l, r)`; per string when `[l, r)` is one string of a joint tree; the two root entries carry no meaning. O(V + r - l), propagating counts from `suffix` along links in reverse creation order.
- `occurrencesAt()` returns, per position, the number of palindromic substrings ending there (the link depth of `suffix[i]`), O(V + n); their sum is the number of palindromic substrings counted with multiplicity.

Partition DPs work on the current string `s[start, n)` with local prefix lengths `0..m` (the whole string for a single-string tree), all in O(m log m) time and O(V + m) space:

- `palindromicFactorization(zero, one, plus, piece, even = false)` returns `res` with `res[0] = one` and `res[i]` the `plus` over every palindromic suffix of the length-`i` prefix of `piece(res[i - len])`, `zero` when there is none. `plus` must be associative and commutative with identity `zero`, and `piece` must distribute over it (`piece(plus(a, b)) = plus(piece(a), piece(b))`). With `even` the odd entries are forced to `zero`, which restricts pieces to even lengths (an odd piece ending at an even position starts at an odd one). It makes O(m log m) calls of `plus` and `piece` by the series-link trick: `series[v]` accumulates the progression of `v`, reusing the value stored for `link[v]` at position `i - diff[v]`, valid because `link[v]` heads its group there. `piece(zero)` may be evaluated in `even` mode, so a minimum fold must saturate.
- `palindromicLength()` is the minimum number of palindromes partitioning each prefix (`int`).
- `evenPalindromePartition<T>()` is the number of partitions of each prefix into even-length palindromes in the ring `T`; `lng` is exact only while counts fit, so use a modular or `ulng` type otherwise.
- `minPalindromePartition()` returns the cuts `0 = c[0] < ... < c[k] = m` (local coordinates) of a minimum partition; ties choose the longest last piece recursively (smallest previous cut).

### Printing

`<<` of a tree writes one line per node in id order, the text of its `Node`: `len link diff series parent pos`, then `symbol child` for each child by ascending symbol. The `debugView` hook records `nodes`, `s`, `suffix`, `last` and `start`; that of a `Node` its seven fields by name, `next` as `{symbol: child}` with the children it has, in both layouts. `Debug::dot` draws the nodes (`4 len: 3`), each child's edge with its symbol, a number, and each suffix link but the root's to itself dashed (user decision 2026-12-24). The Lite form's hooks do the same with its own fields.

### Lite Forms

`013-palindromictree_lite.hpp` holds `BasicPalindromicTreeLite<S, BASE>` with the aliases `PalindromicTreeLite` and `PalindromicTreeDenseLite`: the full type's construction, node ids and bounds for one string. Left out: `newString`, `clear` and `build` (construct a new tree), the fields `parent`, `last` (`suffix.back()`) and `start`, `longestSuffixPalindrome` (`suffix[r - 1]`), `substringSuffixPalindrome`, `occurrencesAt`, the range of `occurrenceCounts` and `minPalindromePartition`; `palindromicFactorization` with `palindromicLength` and `evenPalindromePartition` stay.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `int append(int c)`:
  - Guard, `else if (BASE <= c && lng(c) - BASE < S) { nodes[v].next[c - BASE] = u; }}`: with assertions off, a symbol outside the dense alphabet gets no transition instead of a write outside the array.
- `BasicPalindromicTreeLite::append`: as `BasicPalindromicTree::append`.
  - Guard, `if (S == 0 || (BASE <= c && lng(c) - BASE < S)) { nodes[v].next[c - (S ? BASE : 0)] = u; }}`: as in the full type.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): a separate `seriesLink` method (the `series` field), a raw per-node count field (recomputed by `occurrenceCounts`), k-factorization, per-symbol DP callbacks, rich-string enumeration, persistence (`45`), listing the end positions of one palindrome.
- Row `39` lists `palindromicLength (per prefix)`, which is this operation; the duplicate sweep marks it for removal from row 39 (`duplicates.md`, pending `/prune`).
- Double-ended and rollback eertrees are `45`; range palindrome queries and palindromic characteristics are `39`.

## Feature-to-Test Map

Runner: [`013-palindromictree_tester.py`](<../../96-Local Testing/07-Strings/013-palindromictree_tester.py>). The oracle enumerates substrings and tests palindromes directly; partitions use an O(n^2) table DP.

| Operation | Coverage |
|---|---|
| Node fields len, link, diff, series, parent, pos | Every node of every case against the brute palindrome set (first occurrence, longest proper palindromic suffix, stripped parent, brute suffix-length chain for `series`): exhaustive ternary strings through length 6/8/9 (quick/full/stress), 100/800/5000 random strings (forced palindromes, `INT_MIN`/`INT_MAX` symbols), a byte string with NUL and high bytes; Fibonacci words of length 50000/500000/1000000 checked for parent edges and link invariants. |
| clear, build, append, newString, size, distinctPalindromes | Single tree, joint tree (a second string per case), `build` after another string (reset); distinct count against the brute set and closed forms (unary `n`, at most `n` for Fibonacci). |
| step | Every node with every present symbol plus an absent one, against the brute palindrome set. |
| longestSuffixPalindrome, suffix, substringSuffixPalindrome | Every `r` and every `[l, r)` within a string, joint trees included. |
| palindrome | First-occurrence interval of every node. |
| occurrenceCounts, occurrencesAt | Whole storage, each string of a joint tree and an arbitrary range, against brute occurrence scans; unary closed forms `n - len + 1` and `i + 1`; total palindromic substrings on medium strings. |
| palindromicFactorization | Count of all partitions (`ulng`, mod 2^64) and a saturating even minimum against the table DP. |
| palindromicLength, minPalindromePartition, evenPalindromePartition | Table DP on every case and on medium random binary and Thue–Morse strings of length 400/2000/4000 (`ulng` counts); exact witness cuts with the longest-last-piece convention; unary even partitions `2^(i/2 - 1)` mod 10^9 + 7 through a minimal modular type at lengths up to 10^6; the dense tree compared field for field with the map tree. |
| `<<` and `debugView` of BasicPalindromicTree and Node | `printing()`: literal text of `<<` and of the hook for the map and the dense layout: the empty tree and a joint tree of two strings, with the nodes and edges it reports to `Debug::dot` |
| Lite form: BasicPalindromicTreeLite (PalindromicTreeLite, PalindromicTreeDenseLite) | The full type's `verifyTree` and `verifyPartitions` on every single string, map and dense; the Fibonacci words against the full type; the hooks against literal text |

Checked builds run thirteen precondition probes, three of them on the Lite form (`palindrome` on a root, dense `append` below and above the alphabet): `palindrome` on a root and past the end, `longestSuffixPalindrome` below and above range, `substringSuffixPalindrome` reversed and past the end, `occurrenceCounts` past the end and reversed, dense `append` below and above the alphabet.

The build without assertions also runs `violated()`: symbols outside a dense alphabet, then the counts and transitions of the valid ones, on the full type and the Lite form. Every build runs `step` on symbols far outside a dense alphabet with a negative `BASE` (both forms), and `t.build(t.s)`.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: the tokens are those of the old header but for data members declared in several statements where they shared one, checked by eye in the diff. Printing: `<<` and the hooks of `BasicPalindromicTree` and its `Node`, with the printing test. Other code changes: none. The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: the complexity line of `step` in the Lite form and the guard of its transition, with their `NDEBUG` test.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: for `BASE < 0`, `c - BASE` overflowed on a far symbol in `step` and `append` of both forms, now computed in 64 bits and tested; the contract of `longestSuffixPalindrome`; `build` copies its vector, so that `t.build(t.s)` works, which had cleared its own input; the dense bounds of the Contracts.

Graph drawing (2026-12-24, follow-up 3 of ST07): the hooks of both forms report the nodes, the children and the suffix links to `Debug::dot`; no operation changed. The second `@reviewer` pass of that day over the debug headers ([02-debug.md](<../../01-Core/Docs/02-debug.md#commands-and-results>)) read the full type and found that the hooks of the Lite form did not follow it; they now do, and the third pass found nothing wrong in either: 27,000 suffix automata and palindromic trees, full and Lite, map and dense, drew the graph of a brute-force search.

The final checks, stages of `07-checks.py C01`, ran on 2026-12-25 on the final files (logs `~/.cache/cp-checks/C01`). The full runs built the tester anew; the stress run took its builds from the cache:

| Stage | Result |
|---|---|
| `013-palindromictree full g++` | PASS, 3 configurations, each with 10,641 cases and 12,176,462 checks at most; 13 assertion probes; `MEMORY peak=1213MB` |
| `013-palindromictree full g++-14` | PASS, 3 configurations, each with 10,641 cases and 12,176,462 checks at most; 13 assertion probes; `MEMORY peak=1175MB` |
| `013-palindromictree stress` | PASS, 3 configurations, each with 34,524 cases and 41,425,506 checks at most; 13 assertion probes; `MEMORY peak=1082MB` |
| `013-palindromictree coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 21 names measured, 5 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-25, header blob `f09ca416369a`; `05-testing.md`, Coverage), the stage `013-palindromictree coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 110 lines with a counter in 2 builds, none never executed; Lite form: 62 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 51 branches, 4 with an outcome never taken; Lite form: 33 branches, 1 with an outcome never taken
```

Coverage run (2026-12-25, lite blob `34f1789a265e`), the same stage, for `013-palindromictree_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 59, 61, 64, 98.
- Lite form, lines never run and branch outcomes never taken: the failure path of the assertion on line 39.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20. The checked build runs stress at full-mode sizes because the debug library is slow.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.1 + 2.3 s, checked 18.4 + 8.4 s, ASan-UBSan 18.6 + 48.6 s. Peak 1073 MB, pre-flight quick 838 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 3.1 s, checked 30.0 + 13.3 s, ASan-UBSan 36.1 + 64.6 s. Peak 1047 MB, pre-flight quick 893 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 28.7 + 0.2 s, checked 25.9 + 5.8 s. Peak 830 MB. |
| `python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 3.7 s, checked 7.2 + 3.3 s, ASan-UBSan 8.2 + 66.2 s. Peak 1041 MB, pre-flight quick 843 MB. |

Tester runs 2026-10-10 on the final code (GCC 16.2.1 and floor GCC 14.4.1), the latest with check counts:

```bash
python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode quick --seed 1  # PASS, 2 configurations, 10 assertion probes
python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode full --seed 1  # PASS, 3 configurations, 8,706,979 checks each, MEMORY peak 854 MB
CXX=g++-14 python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode full --seed 2  # PASS, 3 configurations, 8,693,538 checks each, MEMORY peak 773 MB
python3 '96-Local Testing/07-Strings/013-palindromictree_tester.py' --mode stress --seed 3  # PASS, 3 configurations, 28,632,370 checks (optimized, ASan/UBSan), 8,741,368 (checked), MEMORY peak 881 MB
python3 '96-Local Testing/02-integration.py' --sanitizers  # PASS, 115 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace, sanitizer self-tests, MEMORY peak 2693 MB
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 1 --no-integration  # PASS, 13 suites
python3 '96-Local Testing/03-consistency.py'  # no errors
```

After the rebase onto `master` (which added `10`, `12` and `18` to this folder), the four suites passed quick again, `02-integration.py` passed (124 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace) and the validator reported no errors.

## Benchmarks

Linear construction with no backend choice beyond the documented map and dense storage; no speed claim is made and no benchmark is required.

## Sources

Code is independently implemented from the invariants above.

- [OI Wiki, 回文树](https://oi-wiki.org/string/pam/) (fetched 2026-10-10): construction, series links, minimum palindromic partition.
- [maspypy `palindromic_tree.hpp`](https://maspypy.github.io/library/string/palindromic_tree.hpp) and [`palindrome_decomposition_dp.hpp`](https://maspypy.github.io/library/string/palindrome_decomposition_dp.hpp) (fetched 2026-10-10): first-occurrence position, substring longest palindromic suffix, generic decomposition DP over series links.
- [Library Checker `eertree`](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/eertree/task.md) (fetched 2026-10-10): parent and suffix link per node, node of the longest suffix palindrome per prefix.
- [ei1333](https://ei1333.github.io/library/string/palindromic-tree.hpp), [hitonanode](https://hitonanode.github.io/cplib-cpp/string/palindromic_tree.hpp) (joint trees, yukicoder 263), [tko919](https://tko919.github.io/library/String/palindromictree.hpp) (fetched 2026-10-10).
- [Rubinchik and Shur, EERTREE (arXiv 1506.04862)](https://arxiv.org/abs/1506.04862) (pages 1–2 read): joint eertrees and the linear construction bound.
- adamant, Codeforces blog 13959, read 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)): two roots of lengths `-1` and `0` with a suffix link from the second to the first, at most `n + 2` nodes and amortized linear appends, as in the contract.
- Catalog sweep 2026-10-10 in [00-sources.md](00-sources.md); adopted: eertree `parent`, `pos`/`palindrome`, joint trees (`newString`), `substringSuffixPalindrome`, the generic series-link fold.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): PAM (palindromic automaton), eertree, palindrome tree (回文树); Library Checker `eertree`, 回文自动机, 本质不同回文子串, 最小回文划分, 回文分解, 最长回文后缀, 回文子串出现次数.

## History

- 2026-10-10: implemented and verified (ST07), independent review found no wrong answers and 3 robustness issues, fixed.
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`: common operation names, Simplified plus Taiwan or Hong Kong variants); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` (`-Wall -Wextra -Wconversion -Werror`, 10 s quick bound), inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-24: follow-up 3: `Debug::dot` draws the nodes, children and suffix links of both forms; two independent reviews, their finding fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
