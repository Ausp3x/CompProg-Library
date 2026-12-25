# 023-dynamicstringhash.hpp — Evidence

`023-dynamicstringhash.hpp` (batch ST09, package ST09) holds polynomial hashes of strings under edits, all sharing the arithmetic, symbol encoding and `Digest` of `StringHash<KIND>` (`003-stringhash.hpp`):

- `HashMonoid`: a length-aware acted monoid (forward hash, reversed hash, `B^length`, with range assignment) for sequence and segment trees.
- `PointUpdateHash`: point updates over two Fenwick trees (`02-Data Structures/002-fenwick.hpp`).
- `SequenceHash`: an `ImplicitTreap` over `HashMonoid` (`02-Data Structures/019-treap.hpp`) for insertions, erasures, splits, joins, reversals and range assignment.
- `DequeHash`: pushes and pops at both ends.

Contest profile, GNU C++20, no ISA code.

## Contracts

`KIND` is as in `StringHash`: 0 is the default double prime `1e9+7`, `1e9+9`; 1 wraps mod `2^64` and has structured collisions, so it is for speed only; 2 is the Mersenne `2^61 - 1`. A symbol `x` is a `uint`, string bytes read as unsigned, encoded as `x + 1` reduced into the field, with `x < 1000000006` for KIND 0 (asserted). A base must satisfy `StringHash`'s rules (asserted): each residue in `[257, MOD)` for KIND 0, odd and at least 257 for KIND 1, in `[257, 2^61 - 1)` for KIND 2. The default is `StringHash<KIND>::defaultBase()`, and `StringHash<KIND>::randomBase(seed)` draws one. Each structure owns its base for its lifetime; there is no static state. The inverse of a base (`dynamic_hash_detail::inverse`) is a power by Fermat's little theorem for each prime of KIND 0 and for KIND 2, and a Newton iteration modulo `2^64` for the odd words of KIND 1.

A `Digest` from any of these structures equals the `StringHash<KIND>` digest of the same string under the same base and encoding (`get`: forward; `reverseGet`: the hash of the reversed range, as `StringHash::reverseGet`). Equal digests are Monte Carlo evidence of equal strings, with the collision bounds of [003-stringhash.md](003-stringhash.md). `lcp`, `lcs` and `compare` are Monte Carlo through them: binary search on digest equality, then one exact symbol comparison for `compare`. Ranges are half-open and asserted.

### HashMonoid<KIND>

`S = {h, r, p}` holds the forward hash, the hash of the reversal and `B^length`, so concatenation needs no length lookup: `op(a, b) = {a.h * b.p + b.h, b.r * a.p + a.r, a.p * b.p}`, `e() = {0, 0, 1}`, and `reverse` swaps `h` and `r`. It is a static preset under the stored-object monoid contract ([000-monoids.md](<../../02-Data Structures/Docs/000-monoids.md#monoid-contract>)): `ImplicitTreap` and `LazySegmentTree` store it as an empty member `m`, and `ImplicitTreap` calls `m.reverse`. The base stays in `SequenceHash`, because only `leaf` and `assignment` need it.

`F = {k, assign}` is a range assignment. `mapping` gives every symbol of the range the code `c`: `h = r = k (p - 1)` with `k = c / (B - 1)`, the geometric sum `c (B^L - 1) / (B - 1)`. `id()` has `assign = false` and maps every value to itself; `composition(f, g)` returns `f` when `f` assigns, else `g`, so the newer action wins. Assignments need `B - 1` invertible, so not KIND 1 (a `static_assert` in `SequenceHash::assignment`). The interface (`S`, `F`, `op`, `e`, `mapping`, `composition`, `id`, `reverse`) plugs into `ImplicitTreap` and into `LazySegmentTree` (`012-lazysegmenttree.hpp`) for fixed-length range assignment (tested). O(1) per operation.

### PointUpdateHash<KIND>

`PointUpdateHash(vector<uint> s, base)` or `(string_view, base)`: O(n) setup with one modular inverse of the base. Fenwick tree `forward` stores `code_i B^(n-1-i)` and `backward` stores `code_i B^i`; with O(n) precomputed powers and inverse powers, `get(l, r)` is the forward range sum times `B^-(n-r)` and `reverseGet(l, r)` the backward range sum times `B^-l`.

- `set(i, x)`: O(log n); adds the code difference to both trees.
- `get`, `reverseGet`: O(log n).
- `lcp(l, r, a, b)` and `lcs(l, r, a, b)`: the longest common prefix or suffix of `s[l, r)` and `s[a, b)`, O(log^2 n).
- `compare(l, r, a, b)`: -1/0/1, a proper prefix being smaller, O(log^2 n).
- `size()`, and the field `symbols` holding the current symbols; `common(..., suffix)` and `checkRange` are the queries' shared helpers.

`M: O(n)`. Palindrome queries under updates are `get(l, r) == reverseGet(l, r)`.

### SequenceHash<KIND>

`SequenceHash(base, seed)` is an `ImplicitTreap<HashMonoid<KIND>>` with one base. Trees are root ids in one pool (0 is the empty tree), as in the treap's contract, and the treap's operations act on leaves and assignments built here: `insert(v, i, leaf(x))`, `erase(v, i)`, `set(v, i, leaf(x))`; `split(v, k)` and `merge(a, b)` (join), which concatenates two sequences of the same pool; `reverse(v, l, r)` and `apply(v, l, r, assignment(x))` (range assignment); `at`, `size`, `values`, `build(leaves(s))`. All are O(log n) expected, `build` O(n). The structure adds:

- `leaf(x)`: the monoid value of one symbol; `leaves(s)`: the batch form for a string or a symbol vector.
- `assignment(x)`: the action giving every symbol in a range the value `x`; not for KIND 1.
- `get(v, l, r)` and `reverseGet(v, l, r)`: from `prod`, O(log n) expected. Kept by user decision 2026-10-16: the typed `Digest` (length, base) compares soundly with other digests, and `prod`'s raw value does not.
- `lcp`, `lcs`, `compare(v, l, r, a, b)` on two ranges of one sequence: O(log^2 n) expected; `compare` reads the two symbols at the first difference with `at`.

Queries split and re-merge the tree. The shape depends only on the priorities, so it is unchanged; root ids may change and are passed by reference.

### DequeHash<KIND>

`DequeHash(base)` keeps `prefix`, a deque of `size() + 1` field values in which `prefix[i] - prefix[j] B^(i-j)` is the hash of positions `[j, i)` from the current front, and a power table grown to the largest size reached. `pushBack(x)` appends `prefix.back() B + code`; `pushFront(x)` prepends `(prefix.front() - code) B^-1`, the base inverse being computed once at construction; `popBack()` and `popFront()` drop an end value and assert a nonempty deque; `get(l, r)` is the usual prefix difference. All operations are O(1) amortized; memory is O(max size).

### Legacy Mapping

- `mutableLcp` (row) → `SequenceHash::lcp` (user decision 2026-10-16; point-update LCP is `PointUpdateHash::lcp`).
- `SequenceHash: insert, erase, split, join, reverse` (row) → the inherited `ImplicitTreap` operations with `leaf` values; `join` is `merge`.

### Aliases

maspypy `Monoid_Rolling_Hash` and suisen's `DynamicRollingHash` node are `HashMonoid`; maspypy `combine` is `HashMonoid::op` (or `StringHash::concat`); Nyaan `RollingHashOnSegmentTree::same` is digest equality; maspypy `deque_rolling_hash` is `DequeHash`; suisen push/pop at the ends of a dynamic sequence are `insert`/`erase` at `0` and `size`.

Search aliases (SUP24, grab --find): 字符串哈希, 带修改字符串哈希, 动态字符串哈希, 带修哈希, 线段树维护哈希, 平衡树维护哈希, 树状数组维护哈希.

### Printing

`<<` of `PointUpdateHash` and `DequeHash` writes the digest value of the whole string (two residues apart by one space for KIND 0, one word otherwise; zero for the empty string), O(log(n + 1)) and O(1). Their `debugView` hooks record `digest`, `base` and `symbols` or `size`. `HashMonoid` holds no value, and `SequenceHash` prints as the `ImplicitTreap` it derives from, whose hook and `<<` belong to `019-treap.hpp`.

### Lite Forms

`023-dynamicstringhash_lite.hpp` holds forms of the four structs with the field `2^61 - 1` alone (KIND 2, one residue at 64-bit collision odds; KIND 0 needs two and KIND 1 is not sound). `get` and `reverseGet` return the bare hash, not a `Digest`, so the caller compares ranges of equal length; the hashes equal those of `StringHash<2>` under the same base. The default base is fixed: pass a random one in `[257, 2^61 - 1)` where hacks are possible.

- `HashMonoidLite`: every member of `HashMonoid`.
- `PointUpdateHashLite`: every member but `lcs` (`lcp` on the reversed string) and the constructor from a `string_view` (pass the bytes as a `vector<uint>`).
- `SequenceHashLite`: the treap written out with `insert`, `erase`, `set`, `split`, `merge`, `reverse`, `size`, `get`, `reverseGet` and `lcp`; the priorities a linear congruential sequence from `seed`, by default `rndLite`, the clock once per process (user decision 2026-12-23), as the full type takes the clock. Left out: range assignment (`assignment`, `apply`), `lcs`, `compare`, `at`, `values`, `build` and `leaves`.
- `DequeHashLite`: every member.

### Internals

`Guard` marks a statement that carries the tag `// guard`, with what it protects.

- `void set(int i, uint x)`:
  - Guard, `if (i < 0 || i >= n) { return; }`: with assertions off, an index outside `[0, n)` changes nothing instead of a write outside the arrays.
- `PointUpdateHashLite::set`: as `PointUpdateHash::set`.
  - Guard, `if (i < 0 || i >= n) { return; }`: as in the full type; there `i = -1` would also keep the loop at index 0 forever.
- `void popBack()`:
  - Guard, `void popBack() { assert(size() > 0); if (size() > 0) { prefix.pop_back(); } }`: with assertions off, a pop of an empty deque changes nothing; removing the last entry of `prefix` would make the next push read an empty deque.
- `void popFront()`:
  - Guard, `void popFront() { assert(size() > 0); if (size() > 0) { prefix.pop_front(); } }`: as in `popBack`.
- `SequenceHashLite::set`: the assignment of one symbol.
  - Guard, `void set(int &v, int i, const S &x) { range(v, i, i + 1, [&](int u) { if (u) { t[u].val = t[u].sum = x; } }); }`: with assertions off, a position past the end gives the empty tree 0, whose value every later query reads; it stays unwritten.
- `DequeHashLite::popBack`: as `DequeHash::popBack`.
  - Guard, `void popBack() { assert(size() > 0); if (size() > 0) { prefix.pop_back(); } }`: as in the full type.
- `DequeHashLite::popFront`: as `DequeHash::popFront`.
  - Guard, `void popFront() { assert(size() > 0); if (size() > 0) { prefix.pop_front(); } }`: as in the full type.

### Scope

- Not adopted (reasons in [00-notes.md](00-notes.md)): `reverseGet`, `lcp` and `compare` on `DequeHash` (no contest catalog asks for them; `47` `DynamicString` answers LCE and comparison under edits), multi-base hashing as a separate operation, period checks.
- `lcp`, `lcs` and `compare` are O(log^2 n); an O(log n) dynamic LCE is the Optimal Dynamic Strings row `47`.
- Tests include `06-Miscellaneous/002-customhash.hpp` and `02-Data Structures/019-treap.hpp` first under a `-Wshadow` suppression, since their constructor parameters `seed` shadow members (owned by MI01 and DS10). This header builds with `-Wshadow`.

## Feature-to-Test Map

Runner: [`023-dynamicstringhash_tester.py`](<../../96-Local Testing/07-Strings/023-dynamicstringhash_tester.py>). Oracle: an independent polynomial hash of a mirrored `vector`/`deque` (per-KIND arithmetic written in the tester), brute prefix and suffix scans and brute lexicographic comparison; `StringHash<KIND>` agreement is supporting evidence. All three KINDs; default and random bases.

| Operation | Coverage |
|---|---|
| PointUpdateHash (construction, set, get, reverseGet, lcp, lcs, compare, size) | 30/200/800 rounds of 60 steps (half point sets) on 0..119 symbols, alphabets 1..3 and the full symbol range; equal-length range pairs a third of the time; `StringHash` agreement after edits; a high-byte `string_view`; periodic texts of 20000/100000/300000 symbols with 2000/20000/20000 long-prefix queries and point edits. |
| SequenceHash (leaf, leaves, assignment, get, reverseGet, lcp, lcs, compare, with insert, erase, set, split, merge, reverse, apply, at, size, values, build) | 20/120/500 rounds of 80 random edits (split checked on both parts, then merge as a rotation; assignment for KIND 0 and 2) with queries after every edit; a high-byte string; large periodic texts against `PointUpdateHash`. |
| DequeHash (pushFront, pushBack, popFront, popBack, get, size) | 20/150/600 rounds of 300 random end operations with a random range digest after each; 20000/100000/300000 front pushes. |
| HashMonoid (e, op, reverse, mapping, composition, id) | 100/1000/4000 rounds: identity, associativity, forward, reversed and power fields against the brute hash, reversal, assignment mapping and composition, `mapping(id, x) = x`, `composition` with `id` on either side, `mapping(f, e) = e`; `LazySegmentTree<HashMonoid>` with 400 mixed assignments and products (it applies `id`). |
| Preconditions | Checked builds abort on nineteen probes, eight of them on the Lite forms (`PointUpdateHashLite` index, range, reversed range and `compare` on a reversed range, `SequenceHashLite` range, `DequeHashLite` both pops on empty and range): point index, range, symbol and lcp ranges, a base below 257, an even KIND 1 base, popping an empty deque at both ends, a deque range, a sequence lcp range, a sequence symbol. The build without assertions also runs `violated()`: pops of an empty deque, a `set` outside `[0, n)` on `PointUpdateHash` and its Lite form, and a `set` past the end of a `SequenceHashLite` tree, then valid digests. |
| `<<` and `debugView` of PointUpdateHash and DequeHash | `printing()`: literal text of `<<` and of the hook for all three KINDs, empty and `ab`, the digest computed in the tester |
| Lite forms: HashMonoidLite, PointUpdateHashLite, SequenceHashLite, DequeHashLite | The generic tests of the full types at KIND 2 (`pointUpdate`, `sequence`, `doubleEnded`, `monoid`, `large`) against the same independent hash, brute scans and `StringHash<2>` digests; the hooks against the full types' |

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 3,099 tokens identical. Printing: `<<` and the hooks of `PointUpdateHash` and `DequeHash`, with the printing test. Other code changes: the pops of an empty `DequeHash` do nothing (Internals), and the internal `Value` drops an `operator+` nothing instantiates. The Lite form is new (Contracts, Lite Forms). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found one undefined behavior on a valid input (`twoWayLite` of [016-string_matching.md](016-string_matching.md)); its eighteen findings are fixed. In this row: `compare` of `PointUpdateHashLite` out of range read out of bounds, now asserted; the guards of `set` in the Lite form and of the pops in both; the `NDEBUG` test and three probes.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: `DequeHash` aborted at `INT_MAX - 1` symbols, inside its domain. With assertions off, `set` of `PointUpdateHash` and its Lite form ignores an index out of range, which wrote outside the arrays or never ended. The complexity line of `assignment`; the limit handed to DS10 is listed.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin07b`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `023-dynamicstringhash full g++` | PASS, 3 configurations, each with 5,880 cases and 1,868,424 checks at most; 19 assertion probes; `MEMORY peak=1311MB` |
| `023-dynamicstringhash full g++-14` | PASS, 3 configurations, each with 5,880 cases and 1,868,424 checks at most; 19 assertion probes; `MEMORY peak=1274MB` |
| `023-dynamicstringhash stress` | PASS, 3 configurations, each with 23,600 cases and 7,251,981 checks at most; 19 assertion probes; `MEMORY peak=464MB` |
| `023-dynamicstringhash coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 33 names measured, 31 over 88 lines, each with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

SUP35, last part (2026-12-23): `SequenceHashLite` took the priorities from the fixed seed 1: now its default seed is drawn from the clock once per process (`rndLite`; user decision 2026-12-23). In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=1284MB`) and g++-14 (`1298MB`) and in one stress round (`464MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `c41c95d9cdaa`; `05-testing.md`, Coverage), the stage `023-dynamicstringhash coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 149 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 115 lines, 1 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 42 branches, 13 with an outcome never taken; Lite: 39 branches, 7 with an outcome never taken
```

Coverage run (2026-12-23, lite blob `3f0ca7d51201`), the same stage, for `023-dynamicstringhash_lite.hpp`.

- Header, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 12, 13, 14, 16, 21, 95, 114, 146, 211, 246, 248, 252, 262.
- Lite form, lines never run and branch outcomes never taken: the failure paths of the assertions on lines 65, 78, 96, 157, 179, 181, 184; line 35, `id` in the Lite form, folded into its callers by the compiler, so that g++ keeps no run of it: a constant.

Earlier runs:

Configurations: optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan-UBSan, as built by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>), on an Intel Core i9-11900H (Linux x86-64) with GNU++20 and CPython 3.14.7.

Library-wide runs 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), this suite's results:

| Command | Result |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS. Compile + run: optimized 0.2 + 2.4 s, checked 32.7 + 7.0 s, ASan-UBSan 37.1 + 28.7 s. Peak 1124 MB, pre-flight quick 941 MB. |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | PASS. Optimized 0.1 + 3.0 s, checked 36.8 + 6.3 s, ASan-UBSan 50.2 + 40.0 s. Peak 1103 MB, pre-flight quick 936 MB. |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS. Optimized 38.9 + 0.5 s, checked 29.0 + 5.6 s. Peak 926 MB. |
| `python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode stress --seed 42` (three suites at a time) | PASS. Optimized 0.1 + 2.5 s, checked 9.3 + 2.6 s, ASan-UBSan 12.4 + 22.4 s. Peak 651 MB, pre-flight quick 942 MB. |

Tester runs 2026-10-17 (DS04/DS05/DS06/DS47 monoid pass), the latest with check counts:

| Command | Result |
|---|---|
| `023-dynamicstringhash_tester.py --mode full --seed 20261017` (GCC 16.2.1) | PASS, 3 configurations, 1,468,101 checks per configuration, 10 assertion probes, MEMORY peak 551 MB |
| `CXX=g++-14 023-dynamicstringhash_tester.py --mode full --seed 20261017` (GCC 14.4.1, floor) | PASS, 1,468,101 checks per configuration, MEMORY peak 558 MB |
| `023-dynamicstringhash_tester.py --mode stress --seed 7` | PASS, 5,712,181 checks per configuration, MEMORY peak 554 MB |
| `02-integration.py --sanitizers` | PASS: 156 standalone/aggregate headers, scalar/available AVX2 multi-TU, workspace, sanitizer self-tests, MEMORY peak 1834 MB |
| `03-consistency.py` | No errors |

```bash
python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode full --seed 20261017
CXX=g++-14 python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode full --seed 20261017
python3 '96-Local Testing/07-Strings/023-dynamicstringhash_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
```

Machine code (2026-12-25, header blob `1ed6d4ce7b1f`, base blob `c41c95d9cdaa`): identical against ed5217f1f54a, 3 builds, 1493 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `ab59dba21970`, base blob `3f0ca7d51201`): identical against ed5217f1f54a, 3 builds, 1493 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

No dispatch threshold and no Barrett/Montgomery: each structure is one algorithm over `StringHash` arithmetic, so no benchmark is required.

## Sources

Code is independently implemented from the cited descriptions; catalog sweep in [00-sources.md](00-sources.md#fetched-2026-10-16-st21st09-sweeps).

- [maspypy `alg/monoid/rolling_hash.hpp`](https://raw.githubusercontent.com/maspypy/library/main/alg/monoid/rolling_hash.hpp) and [`string/deque_rolling_hash.hpp`](https://raw.githubusercontent.com/maspypy/library/main/string/deque_rolling_hash.hpp) (fetched 2026-10-16 by the researcher): the `(B^len, hash)` monoid and the inverse-base front push.
- [suisen `DynamicRollingHash`](https://suisen-cp.github.io/cp-library-cpp/library/string/dynamic_rolling_hash.hpp) and [Nyaan `rolling-hash-on-segment-tree`](https://nyaannyaan.github.io/library/string/rolling-hash-on-segment-tree.hpp) (fetched 2026-10-16): point replace and equality on dynamic sequences.
- The target problems, statements read 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)). Luogu P4036 (BZOJ 1014) asks to insert after a position, replace a symbol, and give the longest common prefix of two suffixes: `SequenceHash` `insert`, `set` and `lcp`. CF 580E assigns a digit to a range and asks whether `s[l, r]` has period `d`: `apply` with `assignment`, then `get(l - 1, r - d) == get(l - 1 + d, r)`. CSES Palindrome Queries updates a point and tests a palindrome: `PointUpdateHash` `set` and `get == reverseGet`.

## Limits and Handoffs

- With assertions off, `SequenceHash::set` past the end writes node 0 of the `ImplicitTreap` it derives from, which every later query reads (follow-up on DS10).

## History

- 2026-10-16: implemented and verified (ST09), independent review found 4 rule and test-gap findings, fixed; full suite passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (`ImplicitTreap` stores `HashMonoid` as an empty object; no API change); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 551/558/554 MB.
- 2026-11-07: SUP24 added Chinese search aliases (`grab --find`): OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ; no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: the priorities of the Lite form seeded at random; full suite passed on g++ and g++-14, stress passed, with the coverage run.
