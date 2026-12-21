# 006-sqrt_decomposition.hpp — Evidence

Package DS02 (rows 05–08; DS01 owns rows 01–04). The contracts common to rows 01–08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). C01 supplies the verified template, integer aliases and PBDS imports.

## Contracts

### SqrtDecomp

`M` is a monoid (`S`, associative `op`, two-sided identity `e`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract), kept as `m` and passed last as `mon = {}` (`SqrtDecomp(N = 0, B = 0, mon = {})`, `SqrtDecomp(vector<S>, B = 0, mon = {})`); left-to-right operand order is kept. `0 <= n <= INT_MAX`, points are zero-based, ranges half-open, and an empty product returns `e()`. `B = 0` picks the block width `width = max(1, floor(sqrt(n)))` (the field is `width` because `m` is the monoid); a positive `B` is the width. The size and vector constructors are `explicit`; the braced-list constructor is not, so a braced list always means values.

`rebuild(a, B)` replaces every point and picks a fresh width in O(n), keeping the stored monoid, so it also works when the monoid is not assignable (a capturing lambda through `Monoid`). `get` is O(1) (by value for `S = bool`, through `vector<S>::const_reference`), `values` copies in O(n), and `set` and `apply` rebuild one block in O(width). `apply(i, x)` sets `v[i] = op(v[i], x)`. `prod` is O(width + n / width). The protected helper `pull(bi)` recomputes block `bi` from `v`, without a bounds check. Public state must not be edited directly. Costs count `op` calls and `S` copies as O(1).

`os << d` writes the `n` points in order, each through `S`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time; the `debugView` hook (`03-cpp.md`, Printing) records `v` as one sequence.

### SqrtRangeSum

`T` is a commutative ring with `T(0)`, `T(1)`, `T(length)`, `+`, `*` and `==`; every intermediate, including pending tags, must fit `T` unless `T` is modular. Points, ranges and block widths match `SqrtDecomp`. `affine(l, r, a, b)` maps each x to `a * x + b`. New tags compose after pending ones: `(a, b)` after `(c, d)` is `(a * c, a * d + b)`. Assignment uses `a = 0` and needs no inverse; `add`, `assign`, `multiply` and `set` are affine special cases. `get` is O(1); `values` is O(n) and leaves tags intact. The protected helpers `apply(bi, a, b)` (a tag on a whole block), `push` and `pull` are unchecked block helpers; `pull` requires the block's tags to be pushed already.

`os << d` writes the current values (pending tags applied) in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; it reads through `get` and leaves the tags pending. The `debugView` hook records `values()` as one sequence.

### SortedBlocks

`SortedBlocks<T>(a = {}, B = 0)` needs from `T` only `T(0)`, copies, `+` and a strict total order `<` that `+` preserves (`y < z` implies `y + x < z + x`, which the merge of shifted runs and the tagged `partition_point` rely on); no `+=` and no default constructor. Every current value must fit `T`, and so must each block's pending add, the sum of the full-block adds since the block's last partial update (as for `SqrtRangeSum`'s tags): `{LLONG_MIN + 5}` with width 1 under `add(0, 1, LLONG_MAX)` then `add(0, 1, LLONG_MAX - 10)` keeps representable values but overflows the tag. Points are zero-based and ranges half-open (asserted); empty ranges are allowed (counts 0, `maxLess` false). `B = 0` picks the block width `k = max(1, floor(sqrt(n * log2(n + 1))))`, which balances `O(k)` partial work against `O((n / k) * log(k + 1))` full-block searches; a positive `B` is the width. No universally fastest width is claimed.

Each block keeps the raw values `v`, the sorted indices `ord`, the sorted values `s = v[ord]`, a pending add `add_tag`, and an assigned flag with `set_val`; a value is `set_val` in an assigned block and `v[i] + add_tag` otherwise. A full-block `add` adds to `set_val` or `add_tag` and a full-block `assign` sets the flag, both O(1). A partial update materializes the block, changes `v[lo, hi)`, then `stable_partition`s `ord` into the unchanged and changed indices, each still sorted (an add shifts all changed values equally, an assignment makes them equal), and `inplace_merge`s them: O(k) instead of a sort.

`countLess(l, r, x)` counts values `< x` and `countLeq` values with `!(x < value)`; the derived counts `countGeq = (r - l) - countLess`, `countGreater = (r - l) - countLeq` and `countEqual = countLeq - countLess` take the same ranges and cost. A full block answers by `partition_point` over `s` with the pending add, or by one comparison when assigned. `maxLess(l, r, x, res)` returns false and leaves `res` unchanged when no value is below `x`, else true with the largest such value; it takes `x` by value, so `x` and `res` may be the same object. `get` is O(1), `values` O(n). The protected helpers are unchecked: `blocks(l, r, full, part)` visits the blocks of `[l, r)` left to right, calling `full(bi)` for a covered block and `part(bi, lo, hi)` for a clipped one; `first(bi, below)` is the first position of block `bi` in `s` whose tagged value fails `below`; `countBelow` counts the values of `[l, r)` that satisfy `below`; `reorder(bi, lo, hi, f)` requires `[lo, hi)` inside block `bi`, materializes the block's tags, applies `f` to `v[lo, hi)` and merges the two sorted runs in O(k).

`os << d` writes the current values in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; the `debugView` hook records `values()` as one sequence.

### BlockDecomp

`BlockDecomp<Block, M>(N = 0, B = 0, proto = {}, mon = {})` runs a caller's block policy; `B = 0` picks the width `k = max(1, floor(sqrt(n)))`. Each block is a copy of `proto` (so it may carry pointers to caller data) and then receives `build(l, r)` with its global range, in order. `apply(l, r, x)` calls `updateAll(x)` on each fully covered block and `updatePart(l', r', x)` with the global clipped range on at most two partial blocks, left to right; `x` is any type the policy accepts. `prod(l, r)` folds `queryAll()` or `queryPart(l', r')` results left to right with `m.op` from `m.e()` (monoid `M`, stored as `m`; noncommutative allowed). Ranges are asserted half-open, with `N >= 0` and `B >= 0`. Block ends are computed as `start + min(k, n - start)`, so any width up to `INT_MAX` is safe. Both methods are non-const so a policy may push tags during a query. Construction makes `ceil(n / k)` `build` calls; `apply` makes O(n / k + 1) `updateAll` calls and at most two `updatePart` calls, `prod` O(n / k + 1) `queryAll` calls and at most two `queryPart` calls. The header's bounds count each policy call as O(1); the policy owns its own costs and invariants.

`os << d` writes the blocks in order, each through `Block`'s own `<<` (which a policy that is printed must define), separated by single spaces (nothing for `n = 0`); the `debugView` hook records `blks` as one sequence. Both are instantiated only when used, so a policy without `<<` still works for every other operation.

### BlockList

`BlockList<T>(a = {}, B = 0)` stores a sequence in a vector of blocks. `insert(i, x)` (0 <= i <= n, n < INT_MAX) moves `x` into place, `erase(i)` (0 <= i < n) removes it, `at(i)` returns `vector<T>::reference` (or `const_reference`), so `BlockList<bool>` yields bit proxies, and `size()` is O(1). References from `at` are invalidated by any later `insert` or `erase`. `T` needs only to be movable: a split erases the moved tail instead of resizing, so no default constructor is needed. The block shapes (public `blks`) are unspecified beyond the invariants below (user decision 2026-11-12).

After every operation no block is empty, each holds at most `2 * k` elements, and each adjacent pair holds at least `k`, so there are at most `2 * n / k + 1` blocks. An insert splits an overfull block at `k`. An erase removes an emptied block, or merges the block with its left neighbour when their total drops below `k`, else with its right one; one merge restores the pair bound, because the merged block exceeds the old left part by at least one element. With `B = 0` the width follows the size, `k = max(1, floor(sqrt(n)))`: when n leaves `[k^2 / 4, 4 * k^2]` every block is rebuilt in O(n) with the new width, at least about `3 * n / 4` operations after the previous rebuild, so the amortized cost is O(sqrt(n)). A positive `B` fixes `k`, and operations then cost O(k + n / k). `reshape` steps by `min(k, n - i)`, so widths up to `INT_MAX` are safe. The protected helpers: `locate(i)` returns the block and offset of position `i` (asserting `0 <= i < n`), `merge(bi)` appends block `bi + 1` to block `bi`, `refresh()` rebuilds with a new width when the adaptive condition above fires, and `reshape(a)` cuts `a` into blocks of the current width.

`os << d` writes the elements in order, each through `T`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; the `debugView` hook records `blks` as a sequence of blocks, so it also shows the block shapes.

### Correctness and Cost

Blocks store ordered folds; a query concatenates full blocks and at most two tails. A generic point update rebuilds its block in O(B); a query is O(B + n/B). The scalar affine sum maps s to `a*s + b*length` and composes new tags after old ones; partial mutations push old tags and then rebuild, while reads apply tags without mutation. Scalar range update and query are O(B + n/B), point get O(1), point set O(B). Build and materialization are O(n), storage O(n+1). The default sqrt width balances B + n/B analytically, and callers can tune B for their workloads; no universally fastest width is claimed. Generic monoid point updates remain O(B); the scalar affine specialization covers the further range operations. Public operations check their ranges once at entry.

Under `NDEBUG` a violated size or range stays bounded (`03-cpp.md`, Toolchain and Judges) through the guards under Internals; the result is then meaningless.

### Scope

Mo (row 23) and the sqrt tree (row 34) are separate rows. `SqrtDecomp` `maxRight`/`minLeft` and monoid range actions are left out, since the segment trees of rows 03 and 12 give them a better bound ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)); `SqrtRangeSum` and `BlockDecomp` carry the range actions. `BlockList` set, reverse, split and merge are left out: `at` returns a mutable reference, and sequence split, merge and reverse are rows 19 and 20 ([00-notes.md](00-notes.md#ds02-sweep-2026-11-12)).

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `SqrtDecomp::SqrtDecomp`: the size constructor builds `N` copies of `e()`.
  - Guard, `rebuild(vector<S>(max(N, 0), m.e()), B)`: with `NDEBUG` a negative `N` builds an empty structure instead of asking for a vector of `2^64 - abs(N)` elements; with assertions on, `assert(N >= 0)` stops first.
- `SqrtDecomp::prod`: folds the partial blocks by element and the whole blocks by their products.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SqrtRangeSum::SqrtRangeSum`: the size constructor builds `N` zeros.
  - Guard, `SqrtRangeSum(vector<T>(max(N, 0), T(0)), B)`: with `NDEBUG` a negative `N` builds an empty structure instead of asking for a vector of `2^64 - abs(N)` elements; with assertions on, `assert(N >= 0)` stops first.
- `SqrtRangeSum::affine`: applies the map to whole blocks through their tags and to partial ones element by element.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SqrtRangeSum::sum`: sums the partial blocks by element and the whole blocks by their sums.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SortedBlocks::blocks`: hands each whole block to `full` and each partial one to `part`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `BlockDecomp::apply`: applies `x` to whole blocks through `updateAll` and to partial ones through `updatePart`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `BlockDecomp::prod`: folds whole blocks through `queryAll` and partial ones through `queryPart`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.

### Legacy Mapping

| Legacy | Replacement |
|---|---|
| `SqrtDecomp::setUpdate(i, x)` (removed by the 2026-10-13 prune) | `set(i, x)` |
| `SqrtDecomp::opeUpdate(i, x)`, `query(l, r)` (renamed 2026-10-17) | `apply(i, x)`, `prod(l, r)` |
| `SqrtDecomp` `(id, f)` arguments, default `std::plus` (renamed 2026-10-17) | one monoid such as `Sum<lng>` |
| `SqrtRangeSum::rebuild(a, B)` (removed by the 2026-10-13 prune) | `x = SqrtRangeSum<T>(a, B)`; its body is now the vector constructor, and the size constructor delegates to it |

The legacy `SqrtDecomp` (`OLD/algorithms.cpp:1864–1966`) had invalid constructor defaults, silently clamped inclusive ranges, an unused generic lazy array with no public range mutator, and diagnostic stream output. The monoid API asserts half-open ranges and repairs construction; explicit `values` exposes the actual sequence; scalar affine blocks supply working range actions with a stated algebra. The unreachable lazy bookkeeping and the diagnostic printer stay archived, unported.

## Feature-to-Test Map

The Python entry and the C++ oracle suite share the stem under `96-Local Testing/02-Data Structures`; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test (`006-sqrt_decomposition_tester.cpp` group) | Oracle |
|---|---|---|
| `SqrtDecomp`: `get`, `values`, `set`, `apply`, `prod`, `rebuild` | generic and ordered groups | Ternary generic arrays through length 5 with widths default, 1, 2, n, n+2 and `INT_MAX` over `Sum<lng>`; concatenation and reverse concatenation through the stateful monoid `Join{backwards}` (runtime flag) against an independent lambda, with string `set` |
| `SqrtRangeSum`: `affine`, `add`, `assign`, `multiply`, `sum`, `get`, `set`, `values` | scalar exhaustive and history groups | Every length-2 affine history on small ternary arrays and every half-open range; 100 histories of 200 operations |
| Tag order, constness, value semantics, types | regression groups | Assignment/add/multiply order, pending tags, read constness, copy, move and reconstruction (the removed `rebuild` cases, including reconstruction from `values()` with pending tags), 128-bit, modular, exact dyadic and alias cases |
| `S = bool`, construction | regression groups | Bool OR payload through `Monoid{false, any}` with `get` bound to `const bool &` for widths 0–3; braced singleton and list; constructors not implicitly convertible; 21 probes |
| `SortedBlocks`: construction, width, `get`, `values`, `add`, `assign`, `countLess`, `countLeq`, `countGeq`, `countGreater`, `countEqual`, `maxLess` | `sortedExhaustive`, `sortedRandom`, `sortedExtremes`, `sortedBare` | Linear scans over a plain vector after every operation: every array n <= 3 three steps deep and n = 4–5 two steps; 60 random trials per type (int64 small and wide, exact `double`, a lexicographic struct) of 300 operations, n <= 200, widths 0..n+2 and `INT_MAX`; a `Bare` type with only `T(int)`, copies, `+` and `<` (80 histories); every count on every query, with `countGeq`, `countGreater` and `countEqual` against scans of `!(a[i] < x)`, `x < a[i]` and equivalence (a header copy with an off-by-one `countEqual` failed at once), `Bare` also at x = ±1000 beyond every value; `maxLess(l, r, y, y)` aliasing on every query; the default width against a long-double formula |
| `BlockDecomp`: construction, `apply`, `prod` | `decompCallsWith`, `decompCalls` | A recording block checked call by call (order, kind, global ranges) for every (n <= 12, B, l, r), with concatenation through `Monoid` and `Join` both ways; N near `INT_MAX` with widths 2^30 ± 1 and `INT_MAX`; a range-add range-sum block reaching caller data through a pointer in `proto` against a vector; empty N |
| `BlockList`: `insert`, `erase`, `at` (both overloads), `size`, adaptive width; `BlockList<bool>` writes through the `at` proxy and reads through the const one for widths 0–2 | `listExhaustive`, `listRandom` | A `std::vector` oracle, with the block invariants (no empty block, at most `2 * k`, adjacent pairs at least `k`) checked after every operation; depth-4 exhaustive histories; 50 random trials over `int`, `std::string` and `std::unique_ptr<int>`; growth to 10^4 and back; widths through `INT_MAX` |
| `<<`, `debugView` of all five structs | `printing` | Literal text of a small value of each: `SqrtDecomp` with a negative entry, `SqrtRangeSum` with tags pending on a full block (still pending after printing), `SortedBlocks` with an assigned block and a partial add, `BlockDecomp` over a policy that prints its global range, `BlockList<string>` after an insert (the hook's nested blocks), and the empty value of each |
| Full-block paths | `costCounts` | A counting monoid, ring and ordered type over n = 10^4 with the default width: `SqrtDecomp::prod(0, n)` within n / k + 2k + 2 `op` calls, `SqrtRangeSum::sum(0, n)` within n / k + 4k + 4 additions, `SortedBlocks::countLess(0, n, x)` within (n / k + 1)(bit_width(k) + 2) + 2k + 4 comparisons, each beside its value (a scan of every element costs about 10^4) |
| New preconditions | probes | 30 `sorted-*`, `decomp-*` and `list-*` probes for out-of-range points and ranges, positions and negative widths, among them `sorted-countgeq-reversed`, `-end`, `sorted-countgreater-reversed`, `-end`, `sorted-countequal-reversed`, `-end`, `lazy-get-past-end` and `sorted-get-past-end` (index n + 1, where only the library's own assert prints glibc's form), and `generic-max-size` (`INT_MAX + 1` packed bools under the OR monoid, 256 MiB); 60 probes in all. Full mode also builds exactly `INT_MAX` packed bools under an OR monoid whose `op` throws (the assert passes and the block fold stops at once) |

Quick mode uses generic n <= 3, lazy n <= 2 at depth 1 and 20 trials; stress uses 400 trials. For the DS02 groups, quick / full and stress use: sorted exhaustive n <= 3 one step in quick (n <= 4 put the checked quick run over its 10 s bound once the derived counts joined), then as above; sorted random 10 / 60 / 240 trials; decomposition calls n <= 7 / 12, random 20 / 100 / 400; list depth 3 / 4, random 10 / 50 / 200, growth 2000 / 10^4. The suite reports named corpus groups instead of a scalar check count.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 787 MB | 0.3 + 4.0 | 18.2 + 4.4 | 21.0 + 32.9 | 1000 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 865 MB | 0.2 + 5.8 | 24.9 + 5.8 | 29.0 + 19.3 | 1076 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 27.9 + 0.5 | 22.6 + 1.7 | | 784 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 790 MB | 0.1 + 2.5 | 8.2 + 3.3 | 8.9 + 21.4 | 541 MB |

Package runs of 2026-11-12 (DS02; experiment none): GCC 16.2.1 20260810, GCC 14.4.1 20260915 (`CXX=g++-14`), Python 3.14.7, Linux x86-64, i9-11900H. Suites ran one at a time after the DS02 `/finish` mutation campaigns, beside other sessions, so times are indicative. Run times are optimized / checked / ASan-UBSan; quick runs take 0.3–0.6 s (optimized) and 5.1–9.7 s (checked) beside other sessions and campaigns, 4.3 s checked alone.

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 20261112` | PASS, 3 configurations, 60 probes; run 3.8 / 28.5 / 73.1 s; MEMORY peak 1973 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 20261112` | PASS; run 4.3 / 34.0 / 68.2 s; MEMORY peak 1917 MB |
| `python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode stress --seed 7` | PASS; run 5.7 / 46.3 / 144.5 s; MEMORY peak 839 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --mode full --filter '02-Data Structures/006-sqrt_decomposition.hpp'` | PASS: 32 operations in 25 extractions on g++ and g++-14, 0 failures; one template (`BlockDecomp`, whose `Block` is the caller's policy) has no candidate instantiation |
| `python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 006-sqrt_decomposition_tester` | PASS: 7 names, quick run on the extracted build |
| `python3 '96-Local Testing/02-integration.py'` | PASS: 190 standalone and aggregate headers, scalar and available-AVX2 multi-TU builds, workspace; MEMORY peak 1600 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |
| `python3 '96-Local Testing/03-consistency.py' --braces '02-Data Structures/006-sqrt_decomposition.hpp' '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.cpp'` | no closing-brace, comment-cap or free-function violations |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (4 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 867 MB) and g++-14 (peak 2062 MB), one stress round (peak 883 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the six block loops that stop at `min(r, n)` and the size constructors of `SqrtRangeSum` and `SqrtDecomp` are tagged as guards, with eight items under Internals. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, the coverage run and the mutation stage, the header's tokens unchanged since its sample. A second run (`07-checks.py --only`, the same day) resampled from master the mutation record that named an earlier text differing only in comments or layout, since `04-mutation.py check` takes only the current text; the line above is its. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `4ab1cee17cc9`; `05-testing.md`, Coverage), the stage `006-sqrt_decomposition coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 223 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 103 branches, 21 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 15, 20, 26, 30, 31, 34, 63, 65, 73, 83, 95, 98, 138, 150, 189, 229, 236, 243, 267, 276 and 305, which the checked build's `--invalid` probes reach in processes the coverage run does not count.
Mutation sample (2026-12-21, header blob `4ab1cee17cc9`): 48 of 50 killed; equivalent: 1377 `i != a.n` in `SqrtRangeSum`'s `<<`: i counts up from 0 by one to a bound that is never negative; 1482 the same loop in `SortedBlocks`'s `<<`


## Sources

| Source | Actual reading and use |
|---|---|
| [cp-algorithms: Sqrt Decomposition](https://cp-algorithms.com/data_structures/sqrt_decomposition.html) | Description, implementation and the range increment/sum block variants; the Mo section was not needed or reviewed for this header. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 27 | Block decomposition. |
| [OI Wiki: 块状数组](https://oi-wiki.org/ds/block-array/) | Range add over sorted block copies, counts below or at most a value, predecessor below x: `SortedBlocks`. |
| [Nyaan SquareRootDecomposition](https://nyaannyaan.github.io/library/data-structure/square-root-decomposition.hpp), maspypy sqrt_decomposition | Caller block policy with whole and partial update and query: `BlockDecomp`. |
| [OI Wiki: 块状链表](https://oi-wiki.org/ds/block-list/) | Block linked list and the split of an overfull block: `BlockList`. |
| [ei1333 sqrt-decomposition](https://ei1333.github.io/library/structure/others/sqrt-decomposition.hpp) | Derived counts beside `countLess`: `countGeq`, `countGreater`, `countEqual`. |

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): sqrt decomposition, block decomposition, block array (OI Wiki: 分块, 块状数组); 分块思想, 平方分割, 根号分块, 序列分块; sorted blocks, 块内排序, 数列分块入门, block linked list, 块状链表, sqrt block list.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit: findings 2, 3, 4, 6, 7, 10–12, 14, 16–20, 23 and 24 (of 24 package findings) addressed in this header; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-13: prune removed `SqrtDecomp::setUpdate` and `SqrtRangeSum::rebuild` (cases moved to `set` and the vector constructor); full passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `opeUpdate`/`query` renamed `apply`/`prod`, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 509/520/509 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-12: DS02 added `SortedBlocks` (with `get`, `values`, `countLeq`, `maxLess`, and `countGeq`, `countGreater`, `countEqual` adopted by user decision after the review), `BlockDecomp` and `BlockList`; five defects found by the new tests fixed. The independent review's findings (`NDEBUG`-bounded block loops, `BlockList` without default construction, `reshape` overflow) were fixed. The first mutation campaign's full-block operation counts and the probes `lazy-get-past-end` and `sorted-get-past-end` closed five gaps; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish`: `BlockList::at` returns `vector<T>::reference` (`BlockList<bool>` no longer compiled and its const form dangled), `locate` bounded under `NDEBUG`, the `SortedBlocks` domain comment states that `+` preserves `<`; block shapes recorded as unspecified (user decision); the `generic-max-size` probe and the largest-size build closed `COS 1120` and `COS 1121`, and a `BlockList<bool>` case covers the proxies; changed-line mutation campaign recorded; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: mutation record (mewt 4.0.0, changed lines): 23 killed of 29; the whole-file campaign of the same day killed 464 of 500; the open survivors equivalent or untestable (user decisions 2026-11-12, 2026-11-13); tests added: the full-block operation counts (`costCounts`), probes `lazy-get-past-end`, `sorted-get-past-end`, `generic-max-size`, the largest-size build; full record: `git show 'bfa4ff3:02-Data Structures/Docs/006-sqrt_decomposition.md'`.
- 2026-11-27: DS02 limits recheck: the scope boundaries and legacy notes moved from Limits and Handoffs to Contracts (Scope, Legacy Mapping); headers and tests unchanged.
