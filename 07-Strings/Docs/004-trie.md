# 004-trie.hpp — Evidence

`004-trie.hpp` (batch ST02, package ST02) provides a multiset string trie in two transition layouts from one template: `Trie` (ordered sparse map over all 256 bytes) and `TrieDense<S, BASE>` (fixed-alphabet array rows). Both support counts, prefix counts, all-or-nothing erase with node reclamation, lexicographic enumeration, a node cursor and stored-prefix queries. Contest profile, GNU C++20, no ISA code.

## Contracts

### BasicTrie, Trie, TrieDense

`BasicTrie<S = 0, BASE = 0>` is the implementation. `Trie = BasicTrie<>` keeps sparse `map<unsigned char, int>` transitions. `TrieDense<S = 26, BASE = 'a'> = BasicTrie<S, BASE>` keeps `array<int, S>` rows for keys whose bytes lie in `[BASE, BASE + S)`. The template static-asserts `BASE + S <= 256`, and `BASE = 0` when `S = 0`; `S = 0` selects the map, so `TrieDense<0, 0>` is `Trie`.

Keys are byte strings (`string_view`) of length below `INT_MAX`, including the empty key, embedded NUL and, for `Trie` or `TrieDense<256, 0>`, every byte. Multiplicities are positive `lng`; the total is at most `INT64_MAX` (asserted before mutation); peak live nodes including the root fit `int`. Order is unsigned-byte lexicographic, a key before its extensions.

Complexity, with key or query length `L`, map fanout `A <= 256` and dense row width `S`: map lookups and updates are O(L * log(A + 1)), dense ones O(L); insertion and the free list use amortized allocation bounds. Storage is O(P) for the map and O(P * S) for dense rows, P being peak live nodes. `clear()` is O(P), releases edge allocations and keeps vector capacities.

Operations:

- `insert(s, k = 1)` adds k copies. For `TrieDense`, every byte of `s` must be in range (asserted once at entry).
- `count(s)`, `countPrefix(s)`, `search(s)`, `size()`, `empty()` return the terminal multiplicity, the multiplicity of keys starting with `s` (the empty prefix counts everything), membership, the total multiplicity and emptiness. Queries never assert the dense alphabet: a byte outside it simply has no edge.
- `erase(s, k = 1)` removes exactly k copies and returns true, or returns false without mutation when the key is absent or has fewer copies; O(L) workspace. Nodes whose pass count reaches zero are unlinked and pushed on the free list.
- Node cursor: `Node` has `next`, `terminal` (multiplicity of its key) and `pass` (multiplicity of keys through it); the root is node 0 and exists even when the trie is empty. `step(u, c)` returns the child of `u` along byte `c` or `-1`; `findNode(s)` walks from the root and returns the node of `s` or `-1`. A node exists exactly when its pass count is positive, or it is the root. `newNode()` returns the most recently freed slot, otherwise appends a slot; a node obtained directly is detached and cleared. `insert`, `erase` and `clear` invalidate node ids and references.
- `forEach(prefix, visit)` and `forEach(visit)` call `visit(string_view word, lng multiplicity)` once per distinct key with the prefix, in lexicographic order. Returning false cancels and makes the result false, even at the last key; a missing prefix returns true with no calls. Cost O(L * log(A + 1) + V) for the map and O(L + V * S) dense, V being visited nodes, with O(L + h) workspace for their depth h. The word view lives only during its call. Callbacks may read (nested enumeration included) and may throw; they must not mutate the trie. An explicit stack avoids recursion on long keys.
- `forEachPrefixOf(q, visit)` calls `visit(int length, lng multiplicity)` for every stored key that is a prefix of `q`, shortest first, with the same cancellation rule. `longestPrefix(q)` returns the length of the longest stored key that is a prefix of `q`, or `-1` when none is (a stored empty key gives 0). Both are O(L * log(A + 1)) for the map and O(L) dense.

Copies are independent; moves transfer state; clear or assign a moved-from trie before other use.

Correctness: every live edge appends its byte to the root-to-node key; `terminal` is that key's multiplicity and `pass` equals `terminal` plus the children's `pass`. Insert changes exactly one root path, and checking the root total before incrementing prevents every subordinate overflow. Erase checks the whole terminal multiplicity first, then subtracts along the same path. A zero-pass suffix of that path has no live branch, since a child's pass never exceeds its parent's, so unlinking it bottom-up and recycling its emptied nodes preserves all other keys; recycled slots have no children and zero counters, which `newNode` relies on. Depth-first traversal emits a node's key before its children in increasing byte order, which is lexicographic order. `forEachPrefixOf` visits exactly the nodes on the root path of `q`, so every reported length is a stored prefix and none is skipped.

### Printing

`<<` of a trie writes one line `word count` per distinct word in byte order (an empty word leaves the line starting with the space), nothing for an empty trie; its `debugView` hook records the tree in pre-order, one `out.node` per node with the byte that leads to it (`root` at the root) and `(terminal, pass)`. `<<` of a `Node` writes `symbol child` for each child in byte order, then `terminal` and `pass`; its hook records `next` (the children as pairs), `terminal` and `pass`. Both take time linear in the text written plus the children scanned.

### Lite Forms

`004-trie_lite.hpp` holds `BasicTrieLite<S, BASE>` with the aliases `TrieLite` and `TrieDenseLite`: the full type's algorithm, bounds and results. Left out: `clear` and `empty` (assign a new trie; `size() == 0`) and both `forEach`, which did not fit beside the queries contests use more. It asserts what the full type asserts but the word length and the node count below `INT_MAX`.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `void insert(string_view s, lng k = 1)`:
  - Guard, `if (!ok) { return; }`: with assertions off, a nonpositive count, a total past `INT64_MAX` or a byte outside the dense alphabet leaves the trie unchanged, so later valid calls keep their answers; the byte would otherwise be written outside the row.
- `bool erase(string_view s, lng k = 1)`:
  - Guard, `if (k <= 0) { return false; }`: with assertions off, a nonpositive count changes nothing instead of adding copies.
- `BasicTrieLite::insert`: as `BasicTrie::insert`.
  - Guard, `if (!ok) { return; }`: as in the full type.
- `BasicTrieLite::erase`: as `BasicTrie::erase`.
  - Guard, `if (k <= 0) { return false; }`: as in the full type.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): kth key and rank by multiplicity (no catalog source; the Data Structures binary trie and row `24` own ranking), per-key id lists (Aho–Corasick `06` owns pattern ids), parent links.
- Radix, compressed and persistent tries stay with row `25`, binary integer and XOR tries with Data Structures; `06` `fromTrie` may consume this node cursor.

## Feature-to-Test Map

Runner: [`004-trie_tester.py`](<../../96-Local Testing/07-Strings/004-trie_tester.py>). One generic suite runs on `Trie`, `TrieDense<26, 'a'>`, `TrieDense<2, 'a'>`, `TrieDense<256, 0>` and `TrieDense<4, 'a'>` against an ordered-map multiset oracle.

| Operation | Coverage |
|---|---|
| insert, count, countPrefix, search, size, empty, erase | Every multiset of binary keys of length at most 2 with multiplicities 0..2 (2187 states) per alphabet variant, with absent and insufficient erases and partial and final removals; 1000/7000/40000 seeded operations per variant. |
| Node, findNode, step | Every audit: `findNode` is `-1` exactly when no key has the prefix (root excepted), node `terminal` and `pass` equal the oracle's count and prefix count, and a `step` walk reaches the same node; a structural walk checks subtree sums, unique live children, cleared free slots and that every slot is accounted for. |
| newNode | Returns the last freed slot after a deep erase and appends `nodes.size()` on a fresh trie. |
| forEachPrefixOf, longestPrefix | Every audit compares against all stored prefixes of the query, including cancellation after the first call; deep-key longest prefix. |
| forEach (prefix, all) | Ordered enumeration against the oracle on every audit; all 256 one-byte keys plus two-byte complements; cancellation at the first, second, middle and last key; nested reads; a propagated exception. |
| TrieDense alphabet | Queries and erases with out-of-alphabet bytes on `TrieDense<4, 'a'>` return absence; checked probes reject inserts below and above the alphabet and dense total overflow. |
| clear, copy, move, counts | Copy independence, move destination, moved-from clear, `INT64_MAX` totals and terminal counts, 100,000-byte keys (10,000 for 256-way dense rows) with erase and slot reuse. |
| `<<` and `debugView` of BasicTrie and Node | `printing()`: literal text of `<<` and of the hook for the map and two dense layouts: the empty trie, words that share a prefix, the empty word, a trie after an erase |
| Lite form: BasicTrieLite (TrieLite, TrieDenseLite) | The same generic checks as the full type (`exhaustive`, `special`, `randomCases`), all but `clear`, `empty` and `forEach`, on the map and the dense alphabets of 2, 4 and 256 symbols; its hook against the full type's |

Checked builds run fourteen assertion probes: nonpositive insert and erase counts, total overflow for both layouts, and dense symbols outside the alphabet; for the Lite form a negative insert count, total overflow, nonpositive erase counts and dense symbols.

The build without assertions also runs `violated()`: inserts with symbols outside a dense alphabet, with `k <= 0` or past `INT64_MAX` copies, and erases of `k <= 0` copies, then the counts of the valid words and their erases, on the full type and the Lite form.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 1,449 tokens identical. Printing: `<<` and the hooks of `BasicTrie` and its `Node`, with the printing test. Other code changes: `insert` links only a byte of the alphabet (Internals). The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: `erase` of the Lite form with a count below 1 of an absent word crashed, now asserted and answered `false`; the guard of `insert` in both forms; the `NDEBUG` test and two probes.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: `insert` and `erase` of both forms check their whole domain before the first change, where a refused insert had already raised the counts of a prefix (the old `NDEBUG` test expected the wrong count); `forEach(visit)` has its complexity line.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07a`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `004-trie full g++` | PASS, 3 configurations, each with 11,174,231 checks at most; 14 assertion probes; `MEMORY peak=1401MB` |
| `004-trie full g++-14` | PASS, 3 configurations, each with 11,174,231 checks at most; 14 assertion probes; `MEMORY peak=1286MB` |
| `004-trie stress` | PASS, 3 configurations, each with 42,629,885 checks at most; 14 assertion probes; `MEMORY peak=669MB` |
| `004-trie coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 19 names measured, 3 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `a024f47e2d25`; `05-testing.md`, Coverage), the stage `004-trie coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 110 lines with a counter in 2 builds, 2 never executed; Lite form: 65 lines with a counter in 2 builds, 1 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 53 branches, 6 with an outcome never taken; Lite form: 34 branches, 2 with an outcome never taken
```

Coverage run (2026-12-23, lite blob `85ad802f49cc`), the same stage, for `004-trie_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 49, 61, 76, 91, 138; line 76, the text of `assert(ok);`, which gcov counts on the failure path alone; line 115, `first` in the dense trie, folded into its callers by the compiler, so that g++ keeps no run of it: the constant 0; line 74, the term of `ok` for a word of `INT_MAX` bytes.
- Lite form, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 50, 64; line 50, the text of `assert(ok);`, which gcov counts on the failure path alone.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H with GNU++20.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.1 + 2.7 s, checked 22.6 + 10.7 s, ASan-UBSan 32.2 + 52.0 s. Peak 1036 MB, pre-flight quick 894 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.3 + 5.8 s, checked 30.1 + 14.6 s, ASan-UBSan 47.8 + 57.1 s. Peak 1038 MB, pre-flight quick 960 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 33.5 + 0.4 s, checked 32.5 + 5.3 s. Peak 921 MB. |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS. Optimized 0.1 + 5.7 s, checked 10.1 + 23.4 s, ASan-UBSan 14.4 + 67.5 s. Peak 663 MB, pre-flight quick 901 MB. |

Tester runs 2026-10-08, the latest with check counts:

```bash
python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode quick --seed 1  # PASS, 2 configurations
python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode full --seed 1  # PASS, 3 configurations, 6,839,561 checks each, 8 assertion probes
CXX=g++-14 python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode full --seed 2  # PASS, 3 configurations, 7,168,862 checks each
python3 '96-Local Testing/07-Strings/004-trie_tester.py' --mode stress --seed 3  # PASS, 3 configurations, 27,456,095 checks each
python3 '96-Local Testing/02-integration.py' --sanitizers  # PASS, 102 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace, sanitizers
python3 '96-Local Testing/01-run.py' --mode quick --filter 07-Strings --seed 1 --no-integration  # PASS, 9 suites
python3 '96-Local Testing/03-consistency.py'  # no errors
```

2026-10-30 SUP18: quick on x86-64 and on aarch64 under qemu-user, and full on g++ and g++-14, passed (counts not recorded).

Machine code (2026-12-25, header blob `d42b154b25d1`, base blob `a024f47e2d25`): identical against ed5217f1f54a, 3 builds, 1213 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `d4b9c0cb3beb`, base blob `85ad802f49cc`): identical against ed5217f1f54a, 3 builds, 1213 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

[`004-trie_benchmark.py`](<../../96-Local Testing/07-Strings/004-trie_benchmark.py>) times a full insert, query (`count + 3 * countPrefix + longestPrefix` over stored keys and stored prefixes) and erase pipeline for `Trie` and `TrieDense<26, 'a'>`; the checksums must agree. Run 2026-10-08 on the i9-11900H, GCC 16.2.1, `-O2 -DNDEBUG`, seed 20261008, one warmup and five rotating repetitions; local log `004-trie_benchmark.json` (git-ignored).

| Keys | Map build / query / erase / total ms | Dense build / query / erase / total ms |
|---|---|---|
| 1000, length 1..8, 26 letters | 0.437 / 0.453 / 0.607 / 1.518 | 0.276 / 0.041 / 0.165 / 0.496 |
| 200,000, length 1..8, 26 letters | 152.7 / 254.7 / 251.8 / 655.8 | 44.2 / 32.3 / 53.3 / 130.5 |
| 200,000, length 1..20, 4 letters | 230.8 / 345.6 / 333.5 / 910.7 | 106.2 / 90.4 / 119.9 / 318.7 |
| 20,000, length 1..200, 2 letters | 171.9 / 102.2 / 166.6 / 444.1 | 157.9 / 83.8 / 102.5 / 347.2 |

Dense rows are 1.3–5 times faster here at the cost of `4 * S` bytes per node; the map stays the default for byte keys and sparse alphabets. These are shared-host observations, not gates.

## Sources

Code is independently implemented.

- [OI Wiki, 字典树 (Trie)](https://oi-wiki.org/string/trie/): definition and transition model.
- [cp-algorithms, Aho–Corasick, construction of the trie](https://cp-algorithms.com/string/aho_corasick.html#construction-of-the-trie): dense-array versus map transition trade-off.
- [suisen `trie_array` / `trie_map`](https://suisen-cp.github.io/cp-library-cpp/) and [Nyaan `string/trie.hpp`](https://nyaannyaan.github.io/library/string/trie.hpp) (fetched 2026-10-08): fixed-alphabet arrays and a node cursor (`move`/`find`).
- [ei1333 `structure/trie/trie.hpp`](https://ei1333.github.io/library/structure/trie/trie.hpp) (fetched 2026-10-08): `query(str, f)` visiting stored prefixes of a query, the basis of `forEachPrefixOf`; parity with the planned Python `longestPrefix`.
- Preserved `OLD/Team Notebook/src/algs.cpp` lines 2374–2397 and `algsbetter.cpp` lines 3332–3402 (lowercase-26 trie with terminal and pass counters and erase-one) are accounted for by `TrieDense<26, 'a'>`; original bytes unchanged.
- Catalog sweep 2026-10-08 and ST02 re-sweep 2026-11-14 in [00-sources.md](00-sources.md#fetched-2026-11-14-st02-re-sweep).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 字典树 (Trie), 前缀树, 单词查找树, 最长前缀匹配.

## History

- 2026-09-28: map `Trie` verified under the previous system (ST02).
- 2026-10-08: re-audit baseline, full suite seed 1 passed in 3 configurations before any change.
- 2026-10-08: re-audit, one `BasicTrie` template now provides `Trie` and `TrieDense`, `step`, `forEachPrefixOf` and `longestPrefix` added, 3 findings fixed, contracts moved out of the header; quick, full and stress passed on g++, full on g++-14, integration with sanitizers passed.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): the tester silences, inside `special()` only, a `-Warray-bounds` false positive of aarch64 g++ 16 on the inlined `emplace_back` of a full one-node vector; x86-64 output unchanged; quick passed on x86-64 and on aarch64 under qemu-user, full on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`): OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ; no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run above passed.
- 2026-11-14: ST02 re-sweep: no operation added; recorded in `00-sources.md` and `00-notes.md`; no code or test change.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
