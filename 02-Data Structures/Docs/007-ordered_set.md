# 007-ordered_set.hpp — Evidence

Package DS02 (rows 05–08; DS01 owns rows 01–04). The contracts common to rows 01–08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). C01 supplies the verified template, integer aliases and PBDS imports.

## Contracts

### SortedVector and CoordinateCompression

An immutable sorted sequence with `n <= INT_MAX`. The comparator is a stable strict weak order; custom and stateful comparators, strings, comparator-equivalent unequal objects and `vector<bool>` are supported. Costs: `size` and `empty` are O(1); every rank and neighbour query is O(log(n + 1)).

- `SortedVector` keeps duplicates in unspecified order inside an equivalence class. `rank(x)` counts the elements before x, `upperRank(x)` those not after x, and `count` is their difference. `index(x)` is the first equivalent rank, or -1 if absent; no `operator==` is needed. `findByOrder(k)` returns an iterator, or `end()` for any out-of-range k. `begin`/`end` iterate the sorted values; iterators and ranks last until `rebuild`.
- `minGeq(x, res)`, `minGt(x, res)`, `maxLeq(x, res)` and `maxLt(x, res)` find the least stored value not before x, the least after x, the greatest not after x and the greatest before x under the comparator. Each returns true and copies that value to `res`, or returns false and leaves `res` unchanged; `res` may alias `x` (suisen `coordinate_compressor` `min_geq`/`max_leq`; added in the MI02 `/finish`, user decision 2026-11-17). They read through the protected helper `pick(k, res)`, which copies the value of rank k when `0 <= k < size()` and otherwise returns false with `res` unchanged, like `OrderedMultiSetOffline::pick`. `CoordinateCompression` inherits them.
- `CoordinateCompression` deduplicates by comparator equivalence into ranks `[0, size())`. The representative of a class is unspecified, and distances are not preserved. `encode` maps each key to its rank, or -1 if unknown, in O(k * log(n + 1)). `decode(i)` returns the representative of rank i (through `vector<T>::const_reference`) and asserts the range. `ranks(a)` returns `rank(x)` for every query in order: the insertion rank in `[0, size()]`, so an absent value gets the rank of the first stored class after it (unlike `encode`, which returns -1), in O(k * log(n + 1)) with O(k) output.
- `pointRange(l, r, left_closed = true, right_closed = false)` returns the half-open rank interval `[a, b)` of the stored classes inside the original-coordinate interval with the chosen closures. Bounds follow `C`, so descending comparators take descending endpoints; the precondition `!cmp(r, l)` is asserted, and endpoints need not be stored. For equivalent endpoints every closure choice is empty except closed/closed, which holds that class when present; an empty result has `a == b`, never an absent sentinel.
- Printing: `os << s` writes the stored values in sorted order, each through `T`'s own `<<`, separated by single spaces (nothing when empty), in O(n); the `debugView` hook (`03-cpp.md`, Printing) records `v` as one sequence. Both are hidden friends of `SortedVector`, which argument-dependent lookup finds through the base class, so `CoordinateCompression` prints its distinct representatives the same way.

### OrderedSet and OrderedMap

GNU PBDS order-statistics trees with unique keys: `OrderedSet<T, C>` (`null_type` mapped) and `OrderedMap<K, V, C>`. Both are aliases of a library type the header does not define, so they get no `<<` and no `debugView` hook of their own; their elements are printed by iterating them. The native `insert`/`erase`/`find`/`lower_bound`/`order_of_key`/`find_by_order`/`join`/`split`/`operator[]` APIs are kept; `find_by_order(k)` for `k >= size()` returns `end()`. Never use `less_equal` as `C`. With stateful comparators, use `_GLIBCXX_ASSERTIONS` for checked builds: GNU PBDS's `_GLIBCXX_DEBUG` equality checker default-constructs a separate comparator.

### OrderedMultiSet

A GNU PBDS tree over `(key, insertion ID)` pairs, so equivalent keys stay in insertion order. IDs in `[1, LLONG_MAX)` are never reused, even after `clear` or `rebuild`. At most `LLONG_MAX - 1` lifetime insertions and `INT_MAX` live elements are allowed (asserted). `C` is a stable strict weak order, and comparator equivalence determines key identity. Public state must not be edited directly.

- `insert` returns its token `(key, ID)`, and `erase(token)` removes exactly that occurrence; an erased token returns false and can safely be retried within the current history. `eraseOne(x)` erases the earliest surviving equivalent occurrence, or returns false.
- `lowerBound`/`upperBound` give the first element `>= x` / `> x`, and `prev(x)` the last element `<= x`; all three return `end()` when absent. Ranks and `findByOrder` follow `SortedVector` (a negative or out-of-range k gives `end()`).
- Copies keep existing tokens, and later histories are local to each copy. Assignment replaces the destination history and invalidates its old tokens. Tokens from unrelated or replaced histories must not be passed to `erase`.
- `clear` is O(n) and `rebuild` O(n + k * log(k + 1)) with `k = a.size()`; both invalidate iterators and tokens but keep the ID history. Native PBDS iterator lifetime rules apply.
- Printing: `os << s` writes the keys in order (insertion order among equivalent keys), each through `T`'s own `<<`, separated by single spaces (nothing when empty), in O(n), without the insertion IDs; the `debugView` hook records the same keys as one sequence.

### OrderedMultiSet::split and OrderedMultiSet::join

`split(x, other)` asserts `&other != this` and calls PBDS `split` at `(x, LLONG_MAX)`: every element whose key compares greater than `x` moves to `other`, whose previous content is discarded (PBDS clears it first, so its old tokens become invalid), and elements with keys `<= x` stay. `other.next_id` becomes `max(other.next_id, next_id)`, so later inserts into either set cannot reuse a moved id. Tokens of moved elements stay valid in `other` and those of kept elements in this set; a stale token of this set's history passed to `other` returns false.

`join(other)` asserts `&other != this` and that the keys of `other` all compare strictly greater, or all strictly less, than this set's keys (either side may be empty). The check is on keys, because PBDS compares `(key, id)` pairs and equal boundary keys would pass or throw `join_error` depending on the ids. All elements move here, `other` is left empty, `next_id` becomes the larger of the two, and live tokens of both sides stay valid. Stale (erased) tokens of either side must not be passed after a join, since the two histories may share ids. `join` is O(log(n + 1)) structure work. Both operations invalidate the iterators of both sets, and the comparators must be equivalent.

Split cost is a recorded limit (user decision 2026-11-12, keep PBDS). PBDS `split` moves the subtrees above the split key one node at a time (`rb_tree_map_/split_join_fn_imps.hpp`); `bin_search_tree_/split_join_fn_imps.hpp` then counts the moved part with `std::distance` in GCC 14.4.1 (line 136) and in GCC 15.3.0 (`g++-15`, line 136) and reads the maintained subtree size in GCC 16.2.1 (line 138). The GCC 15.2.0 file, the release AtCoder and Library Checker run, is byte-identical to 15.3.0's (checked 2026-11-27, see Sources), and the installed PBDS sources of 14.4.1 and 15.3.0 differ only in copyright lines and system-header pragmas, so the GCC 14.4.1 column below also stands for 15.x. No worst case is proven, since the rotations of each `split_at_node` step can bring nodes from other subtrees onto the walk; the header's O(n * log(n + 1)) is the observed bound, not a guarantee. A caller who needs guaranteed fast splits uses row 19's treap.

Measurement: `96-Local Testing/02-Data Structures/007-ordered_set_benchmark.py` (2026-11-12, i9-11900H, Linux x86-64, `-O2 -DNDEBUG`, seed 20261112, run alone): `OrderedMultiSet<int>` of keys 0..n-1 inserted sorted or shuffled, a fresh tree per run, one `split(fraction * n)` then `join` back, results checked; median of 5 runs; raw log `007-ordered_set_benchmark.json` (git-ignored). n = 2^20:

| Insertion order, moved part | split, GCC 16.2.1 | split, GCC 14.4.1 |
|---|---|---|
| shuffled, 0.1% moved | 6.1 µs | 110 µs |
| shuffled, half moved | 14.7 µs | 54.3 ms |
| shuffled, all but 0.1% moved | 216 µs | 115 ms |
| sorted, 0.1% moved | 7.4 µs | 11.7 µs |
| sorted, half moved | 79.0 ms | 80.5 ms |
| sorted, all but 0.1% moved | 0.99 ms | 12.3 ms |

On shuffled trees GCC 16 is near polylogarithmic and GCC 14 linear in the moved part. After sorted insertion a midpoint split costs about 150 ns per moved element on both (medians 2.77, 14.7, 79.0 ms for n = 2^16, 2^18, 2^20 on GCC 16; 2.79, 15.7, 80.5 ms on GCC 14). `join` stayed at 0.5–2.6 µs on both.

### OrderedMultiSetOffline

An offline ordered multiset (user decision 2026-11-12: row 07 owns it; maspypy `ds/pbds.hpp` only comments that compression plus a BIT is much faster than PBDS, with no code): a `Fenwick<int>` of counts over the `CoordinateCompression` ranks of a universe fixed at construction, with m distinct classes.

- `insert(x)` asserts that x is equivalent to a universe key and that fewer than `INT_MAX` elements are live. `eraseOne(x)` removes one equivalent occurrence or returns false (also for a key outside the universe).
- `count`, `rank` (elements `< x`) and `upperRank` (elements `<= x`) accept any key. `findByOrder(k)` asserts `0 <= k < size()` and returns the universe representative of the k-th element, through `vector<T>::const_reference`.
- `lowerBound`, `upperBound` and `prev` write the first element `>= x`, the first `> x` and the last `<= x` (as `OrderedMultiSet::prev`) to `res` and return true, or return false and leave `res` unchanged; `x` and `res` may alias, since the rank is taken before `res` is written.
- Equivalent occurrences are indistinguishable: there are no tokens and no iteration. `clear` rebuilds the empty Fenwick in O(m); the universe stays. Copies are independent. `pick` is a protected helper, not an operation.
- Printing: `os << s` writes the elements in order (each the universe representative of its class, repeated by its count), separated by single spaces (nothing when empty), through `findByOrder` in O(n * log(m + 1)); the `debugView` hook records the same elements as one sequence.
- Build is O(u * log(u + 1)) for a universe of u entries (duplicates included), every other operation O(log(m + 1)), memory O(u).

Correctness: the Fenwick holds the count of each class, so `rank(x)` is the prefix count over the classes below x (`CoordinateCompression::rank`) and `upperRank` the prefix through x's class. Since counts are nonnegative and `0 <= k < size()`, `Fenwick::upperBound(k)` is the first class whose prefix count exceeds k, the class of the k-th element, and its representative is `decode` of it.

### OrderedMultiSetOfflineLite

The Lite form `007-ordered_set_lite.hpp` (`00-Guidelines/03-cpp.md`, Lite Forms) of `OrderedMultiSetOffline`, self-contained over `01-template.hpp`: the same Fenwick tree of counts over the sorted distinct keys of a universe fixed at construction, written inline (`cnt`, the protected helpers `add` and `sum`, and the descent of `Fenwick::upperBound` in `findByOrder`), with the same bounds and the same results on the shared domain.

- It keeps every operation of the row's `OrderedMultiSetOffline`: the constructor over a universe (`vector<T>`, the folder's input convention, `00-notes.md`, Lite Forms), `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size` and `empty`, each with the contract of the full type above (60 of its 88 lines used), and the `debugView` hook. `<<` is left out, since the hook prints the same values (`03-cpp.md`, Lite Forms); no operation was left out for lack of lines.
- It drops the comparator: `T` (a template parameter without a default) is totally ordered by its `<`, keys are equal when neither is less (the universe is deduplicated with `==`, which must agree), and a class is one key. It drops the `CoordinateCompression` and `Fenwick` dependencies, and `findByOrder` returns `T` by value instead of `vector<T>::const_reference`, so `bool` and other keys need no proxy.
- `insert` asserts that x is a universe key and that fewer than `INT_MAX` elements are live; `findByOrder` asserts `0 <= k < size()`. `clear` refills the counts in O(m) and keeps their storage. `index` (the key's position or -1) and `pick` are protected helpers like the full type's.
- Printing: the `debugView` hook records the same text as the full type's for the same contents.

### ConsecutivePairs

A set of distinct keys with the multiset of differences between neighbours (catalog survey 2026-11-27): `keys` is a `std::set<T>` and `gaps` a `std::multiset<T>`, both public members. `T` is totally ordered by `<` with `-`, and every difference of two keys must fit `T` (signed: keys within a range of width at most its maximum; unsigned: any keys).

- `insert(x)` returns false and changes nothing when x is present; otherwise it replaces the gap between x's neighbours, if both exist, by the gaps to each neighbour present. `erase(x)` returns false when x is absent and otherwise undoes that. `toggle(x)` inserts an absent x and erases a present one, and returns whether x is present afterwards. Each takes x by value, so x may be a key or gap of the structure itself (`insert(*gaps.begin())`), and is O(log(n + 1)).
- `minGap(res)` and `maxGap(res)` write the least and greatest difference between consecutive keys and return true, or return false and leave `res` unchanged when fewer than two keys are present, in O(1).
- Printing: `os << p` writes the keys in increasing order, separated by single spaces (nothing when empty), in O(n); the `debugView` hook records `keys: {...}` and `gaps: {...}` (the gap multiset in increasing order) on two lines.

Correctness: by induction the gap multiset equals the multiset of differences of consecutive keys, since inserting x between neighbours a < x < b replaces the consecutive pair (a, b) by (a, x) and (x, b) and changes no other pair, at an end only adds (a, x) or (x, b), and erasure is the inverse.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `OrderedMultiSetOfflineLite::add`: the Fenwick update of the key counts.
  - Guard, `for (; uint(i) < uint(cnt.size()); i |= i + 1)`: `insert` of a key outside the universe gives `index` -1, and with `NDEBUG` the `assert` before it is gone; `-1 | 0` is -1, so a signed bound would write `cnt[-1]` forever, while the unsigned one stops at once and changes no count. With assertions on, `insert` stops first. The tester's `NDEBUG` block inserts such a key.

### Scope

Dynamic balanced and persistent ordered trees are rows 19, 20 and 58. Distinct-by-position ranks and the counting builds are Miscellaneous row 04 (`stableRanks`, `compressCounting`, `stableRanksCounting`; [00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)). `OrderedMultiSetOffline` needs its universe up front and has no tokens or iteration; `OrderedMultiSet` has both.

### Correctness and Cost

Sorting and binary search preserve order classes; compression preserves order, not coordinate distances. `pointRange` takes the first allowed class (`rank` of a closed left end, `upperRank` of an open one) and the first excluded class (`upperRank` of a closed right end, `rank` of an open one); when both ends exclude the same class, raising the right rank to the left one gives a valid empty range. The static build is O(n log(n+1)), selection O(1), ranks O(log(n+1)). Strict (key, unique-ID) PBDS ordering gives O(log(n+1)) dynamic operations. IDs stay strictly between the rank sentinels and are never recycled after `clear` or `rebuild`, so old tokens cannot erase new occurrences. All storage is O(n).

## Feature-to-Test Map

The Python entry and the C++ oracle suite share the stem under `96-Local Testing/02-Data Structures`; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test (`007-ordered_set_tester.cpp` group) | Oracle |
|---|---|---|
| SortedVector `rank`, `upperRank`, `count`, `index`, `findByOrder`, `size`, `empty`, `rebuild`, `begin`..`end` | static group | A `std::multiset` oracle; static 3-symbol vectors through length 6 and stateful, descending, string, bool and int64-extreme keys |
| SortedVector and CoordinateCompression `minGeq`, `minGt`, `maxLeq`, `maxLt` | static group (`neighbours`) | A linear scan for the least or greatest qualifying stored value under the comparator, at every probe of every static case of both structures: the flag, comparator equivalence with the scan's value, the result being a stored element, `res` unchanged on false, and an aliased `minGeq(x, x)`; `pick` called through a derived test struct at -2, -1, `size()` and `size() + 1`. Covers exhaustive arrays with duplicates, the stateful descending and width comparators, signed extremes, `string`, `bool`, `pair` and `lll` keys, random narrow and full-width trials, a `std::greater<lng>` case with `LLONG_MIN` and `LLONG_MAX` and hand-computed answers, empty structures, and `CoordinateCompression<Box, BoxLess>` (no default constructor) |
| CoordinateCompression `encode`, `decode`, `rebuild`, iteration | static group | A `std::set` oracle; rebuild replacement against a `std::set` of the new values; 2 probes |
| CoordinateCompression `ranks`, `pointRange` | static group | Linear counts over the `std::set` classes: bulk ranks against the per-probe less-than count; for every ordered probe pair and all four closures, `a` equals the classes excluded on the left, `b` equals `max(a, classes admitted on the right)` and `b - a` the classes inside. Exhaustive arrays, stateful descending and width-equivalence comparators, strings, packed `bool`, composite pairs, 128-bit and int64-extreme keys, full-width random arrays, empty query; `range-order` probe |
| OrderedMultiSet `insert`, `erase`, `eraseOne`, `clear`, `rebuild`, `size`, `empty`, `begin`, `end`, `lowerBound`, `upperBound`, `prev`, `rank`, `upperRank`, `count`, `findByOrder` | dynamic-history and random groups | Five-action histories through depth 5 and 12 random histories of 180 operations against a sorted token vector; stale and exact tokens, copy and move, ID exhaustion; `prev` at every rank probe |
| Id limit, `pointRange` defaults | PBDS adapter group | `rebuild` ending exactly at `next_id = LLONG_MAX` and with `next_id = 2^62` succeeds; `pointRange(l, r)` without flags is `[rank(l), rank(r))` |
| OrderedSet, OrderedMap | PBDS adapter group | `std::set`/`std::map` with a stateful comparator |
| OrderedMultiSet `split`, `join` | split/join group | Per-set (key, id) token lists and `next_id`, checked after every step (contents, order, ranks, bounds, `prev`, `findByOrder`, erasing every token): exhaustive two-set histories over keys 0–2 with 22 actions (inserts and erases in both sets, splits both ways at -1..2, joins both ways when the keys are separated), depth 4; descending and width-2 comparators at depth 3; random trials of about 3000 elements (split into a non-empty set, round trips, inserts into both halves then join); a 1500-element sorted-insertion shape; last representable id, signed extremes, string and box keys |
| ConsecutivePairs `insert`, `erase`, `toggle`, `minGap`, `maxGap` | consecutive pairs group | A sorted vector of the live keys, whose adjacent differences are recomputed after every step (keys, the whole gap multiset, both gaps, the `false` status with `res` unchanged below two keys), with each operation's returned status: every history of the three actions on keys -2, 0, 1, 3, 4 through depth 4 (quick 3, stress 5; 15 actions a step); 30 random trials of 2,000 steps (quick 5 and 300, stress 120) over narrow ranges that repeat gaps, mid ranges and keys up to `LLONG_MAX / 2` in magnitude; copy independence; signed extremes and the width bound reached exactly (keys {0, `LLONG_MAX`} and {`LLONG_MIN`, -1}, split and merged); arguments aliasing a gap or key node in `insert`, `erase` and `toggle` (the review's use-after-free before x was taken by value); `ulng` keys at `ULLONG_MAX` and `double` keys |
| `<<`, `debugView` of `SortedVector`, `CoordinateCompression`, `OrderedMultiSet`, `OrderedMultiSetOffline`, `ConsecutivePairs` | `printing`, `offlinePrinting` | Literal text of a small value of each (duplicates in `SortedVector`, `OrderedMultiSet` and `OrderedMultiSetOffline`, string keys in `CoordinateCompression`, the two named lines of `ConsecutivePairs`) and of each empty value |
| OrderedMultiSetOffline `ctor (universe)`, `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size`, `empty` | offline group (`offlineTests`) | The live values in a plain vector, scanned linearly and stably sorted, checked after every step (size, every rank, select against the sorted values and membership in the universe, all three bounds with the unchanged `res` on a miss, the aliased `lowerBound(x, x)`): every universe of up to 3 keys over 0–3 (duplicates included) with ascending and descending comparators, and a width-2 comparator on all of them but four in five 3-key universes; every history of inserts, `eraseOne` of universe keys and of -1 and 4 (outside), and `clear`, through depth 3 (quick 2, stress 4); 20 random trials of 300 steps with random comparators and universes; copy independence, move, empty universe, string, `bool` and signed-extreme keys; 4 probes |
| OrderedMultiSetOfflineLite `ctor (universe)`, `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size`, `empty`, `debugView` | `lite` | The offline group's template functions on the Lite form under the plain order alone: `offlineTests` (every universe of up to 3 keys over 0–3 with every history through depth 3, 20 random trials of 300 steps, copy, move, empty universe, string, `bool` and signed-extreme keys) and `offlinePrinting` (the `viewOf` literal text of duplicates, of an empty set and of string keys, which the full type's run checks with `printOf` too); 4 probes, one per kept assertion |

There are 22 assertion probes: `id-exhaustion`, `rebuild-id-exhaustion`, `decode-end`, `decode-past-end` (index size + 1, where only the library's own assert prints glibc's form), `decode-negative`, `range-order`, `split-self`, `join-self`, `join-self-empty`, `join-overlap`, `join-equal-above`, `join-equal-below`, `offline-unknown-insert`, `offline-kth-end`, `offline-kth-negative`, `offline-size-limit` (live count set to `INT_MAX`), their Lite counterparts `lite-unknown-insert`, `lite-kth-end`, `lite-kth-negative` and `lite-size-limit`, and `sorted-max-size` and `multiset-rebuild-max-size`. The last two pass `INT_MAX + 1` packed bools (256 MiB) with a comparator that throws when called, so a build without the size assert fails at once instead of sorting or inserting them. Full and stress mode pass exactly `INT_MAX` packed bools to `SortedVector` and `OrderedMultiSet::rebuild` with that comparator and expect its exception, so the largest admitted size passes both asserts. Erasure is checked by id plus comparator-equivalent key, since with a width comparator a token whose key is only equivalent erases the element. A hand mutation check (2026-10-12, quick mode) failed on `pointRange` with its right closure swapped, without its empty-range normalization, and on `ranks` returning `upperRank`.

Checked builds of this suite use `_GLIBCXX_ASSERTIONS` instead of `_GLIBCXX_DEBUG`: GCC 16 PBDS `debug_map_base` default-constructs its diagnostic comparator, which can disagree with a valid supplied stateful comparator. A reproduced equivalence-width example aborts only in that debug layer; all comparator oracle cases remain in the checked suite. This is an instrumentation limit, not a skipped feature.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 876 MB | 0.1 + 0.1 | 24.0 + 0.2 | 54.6 + 3.0 | 1059 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 911 MB | 0.3 + 0.2 | 31.6 + 0.4 | 64.1 + 2.3 | 1023 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 37.2 + 0.0 | 21.9 + 0.2 | | 864 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 877 MB | 0.1 + 0.4 | 9.9 + 0.5 | 22.9 + 8.1 | 740 MB |

Package runs of 2026-11-28 (DS02 `/finish`, follow-up 2; experiment none): GCC 16.2.1 20260810, GCC 14.4.1 20260915 (`CXX=g++-14`), Python 3.14.8, Linux x86-64, i9-11900H, beside other suites and a mutation campaign, so times are indicative.

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 20261128` | PASS, 3 configurations, 39,052,153 checks per configuration, 18 probes; MEMORY peak 1528 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 20261128` | PASS, same counts; MEMORY peak 1568 MB |
| `python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode stress --seed 11` | PASS, 182,708,765 checks; ASan-UBSan run 224 s of the 720 s limit; MEMORY peak 1107 MB |
| `python3 '96-Local Testing/05-extraction.py' ops --mode full --filter '02-Data Structures/007-ordered_set.hpp'` | PASS: 57 operations in 44 extractions on g++ and g++-14, 0 failures |
| `python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 007-ordered_set_tester` | PASS: 7 names, quick run on the extracted build |
| `python3 '96-Local Testing/02-integration.py'` | PASS: 192 standalone and aggregate headers, scalar and available-AVX2 multi-TU builds, workspace; MEMORY peak 2627 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

The 2026-11-17 runs (MI02 `/finish`, the neighbour queries) passed the same commands with 38,521,070 checks per full configuration.

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 1549 MB) and g++-14 (peak 1579 MB), one stress round (peak 1036 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 `CoordinateCompression::rebuild` briefly dropped the second half of its neighbour test, `!cmp(y, x)`, which never fails after sorting; the review restored it, since `unique` takes an equivalence, so the header is again blob `05c0ab95a279`, whose survivors 604 and 609 turn `k < a.n` into `k != a.n` in the `<<` and `debugView` of `OrderedMultiSetOffline`, where k counts up from 0 by one to a bound that is never negative.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `OrderedMultiSetOfflineLite::add` stops at the end of its counts when the key lies outside the universe (tagged, with its item under Internals, and tested under NDEBUG). `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. Its stress round timed out there at 720 s in the ASan-UBSan build while six stages and another session's checks shared the machine, and passed when rerun alone the same day (ASan-UBSan 252 s). `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `05c0ab95a279`; `05-testing.md`, Coverage), the stage `007-ordered_set coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 156 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 57 branches, 10 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 21, 59, 72, 113, 125, 130, 134, 178 and 191, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 56: the outcome `this->cmp(y, x)` of `same` in `CoordinateCompression::rebuild`: `unique` passes neighbours of the sorted vector, where y never precedes x, so the first test alone decides; the second keeps `same` an equivalence, as `unique` requires.

Coverage run (2026-12-21, lite blob `f945e1748809`; `05-testing.md`, Coverage), the stage `007-ordered_set coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 43 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 14 branches, 2 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 25 and 38, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Mutation sample (2026-12-21, header blob `05c0ab95a279`): 48 of 50 killed; equivalent: 604 `k != a.n` in `OrderedMultiSetOffline`'s `<<`: k counts up from 0 by one to a bound that is never negative; 609 the same loop in its debugView
Mutation sample (2026-12-21, lite blob `f945e1748809`): 17 of 17 killed

## Sources

| Source | Actual reading and use |
|---|---|
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 4 | PBDS. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | OrderStatisticTree reference. |
| Installed GCC16 PBDS `tree_policy.hpp` and `order_statistics_imp.hpp` | Strict comparator ordering, `order_of_key` and out-of-range `find_by_order` semantics. |
| [libstdc++ PBDS `split_join_fn_imps.hpp`](https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp) and the installed GCC 16 `rb_tree_map_/split_join_fn_imps.hpp` | `split` clears `other` and moves the keys above the split key node by node; `join` needs separated ranges: `OrderedMultiSet::split`, `join` and the recorded split limit. |
| [GCC 15.2.0 `bin_search_tree_/split_join_fn_imps.hpp`](https://github.com/gcc-mirror/gcc/blob/releases/gcc-15.2.0/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp), filed as `95-Resources/14-Web Pages/030-gcc_15_2_0-pbds_bst_split_join.hpp`, SHA-256 `0a26b881153733ecb3df9ec01eb1d9ea816c6d266762d1b5316e7a7565b5921f`, whole file (153 lines) | Identical to the installed GCC 15.3.0 file; line 136 counts the moved part with `std::distance`: the recorded split limit. |
| [maspypy ds/pbds.hpp](https://maspypy.github.io/library/ds/pbds.hpp) | Offline ordered multiset as a Fenwick over compressed ranks: `OrderedMultiSetOffline`. |
| [suisen coordinate_compressor](https://suisen-cp.github.io/cp-library-cpp/library/util/coordinate_compressor.hpp) | `min_geq`/`max_leq`: the neighbour queries `minGeq`, `minGt`, `maxLeq`, `maxLt` (fetch record in `06-Miscellaneous/Docs/00-sources.md`). |

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

## Limits and Handoffs

- `OrderedMultiSet::split` has no proven worst case; the header's O(n * log(n + 1)) is the observed bound, and row 19's treap is the guaranteed alternative (recorded limit, user decision 2026-11-12; see Contracts).

## Aliases

Search aliases (SUP24, grab --find): discretization (OI Wiki: 离散化), coordinate compression, order statistic tree, 坐标压缩, 平板电视, 名次树, 顺序统计树, 有序集合, 查询排名, min_geq, max_leq, successor, predecessor, 前驱, 后继; pbds split, pbds join, 分裂合并; offline ordered multiset, Fenwick order statistics, consecutive pairs, adjacent differences, minimum gap, 相邻差值, 最小间距, BIT kth element, 权值树状数组, 树状数组求第 k 小.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit, 11 findings fixed; CoordinateCompression `decode`, OrderedMultiSet `prev` and the `OrderedMap` alias added; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-12: MI01/MI02 prune moved `ranks` and `pointRange` into CoordinateCompression with linear-count oracles, the moved `Compression` cases and the `range-order` probe; full passed on g++ and g++-14.
- 2026-10-13: DS02 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases, including common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-12: DS02 added `OrderedMultiSet::split` and `join` (PBDS split cost measured on GCC 16 and 14); the independent review passed this header; the first mutation campaign's probes (`decode-past-end`, `join-self-empty`), the `pointRange` default check and the id-limit rebuilds closed seven gaps; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish` added `OrderedMultiSetOffline` (row 07 owns it, user decision) and recorded the split cost as a limit with the committed benchmark driver and medians (user decision); two max-size probes, the largest-size checks and `offline-size-limit` closed seven earlier survivors and three new ones; changed-line mutation campaign recorded; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-17: MI02 `/finish` added SortedVector `minGeq`, `minGt`, `maxLeq` and `maxLt` (inherited by CoordinateCompression) in this DS02 file, with the user's yes; the review's public-helper gap (`COS 343`) closed by renaming the helper `pick` and testing it out of range; full and stress passed on g++ and g++-14; two mutation campaigns on the changed lines.
- 2026-11-27: DS02 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); the split cost limit stays (user decision 2026-11-12), with the GCC 15.2.0 and 15.3.0 PBDS split sources checked (the 15.2.0 file filed); headers and tests unchanged.
- 2026-11-28: DS02 `/finish` follow-up 2 (omission sweep 2026-11-27): `ConsecutivePairs` added with its oracle group; the review found a use-after-free when the argument aliases a gap node (`const T &` read after the node's erasure), fixed by taking keys by value, with aliasing and width-bound tests.
- 2026-11-28: mutation record (mewt 4.0.0, 37 changed lines): 50 killed of 50; earlier campaigns 2026-11-17 (24 of 24; 45 of 46, its survivor a real gap closed by the `pick` test), 2026-11-12 (DS02 `/finish` 122 of 133, whole file 296 of 323); the open survivors equivalent or untestable (user decision 2026-11-12); tests added: probes `decode-past-end`, `join-self-empty`, `offline-size-limit`, `sorted-max-size`, `multiset-rebuild-max-size`, the `pointRange` default check, the id-limit rebuilds, the largest-size checks, `pick` out of range; full record: `git show 'bfa4ff3:02-Data Structures/Docs/007-ordered_set.md'`.
