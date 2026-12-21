# 018-persistentsegmenttree.hpp — Evidence

Package DS23. The header replaces the unchanged extractions `PerSegTree` (`OLD/algorithms.cpp:2445–2725`) and `KSPerSegTree` (`OLD/algorithms.cpp:3461–3649`; the notebook copies `OLD/Team Notebook/src/ds/persegtree.cpp` and `kspersegtree.cpp` hold the same code). Indices are zero-based and ranges `[l, r)` half-open, value ranges `[lo, hi)` too; `k`-th counts from 0. Preconditions are `assert`s checked once per operation. Every struct owns its node pool; copies are independent snapshots.

## Contracts

### PersistentSegmentTree<A, COMMUTATIVE = false>

`A` is a monoid (`S`, `op`, `e`) or an acted monoid (adds `F`, `mapping`, `composition` new after old, `id`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract), kept as `m` and passed last; the acted laws include `mapping(f, e()) == e()`. A plain monoid gets an empty tag type (`persistentsegmenttree_detail::NoAction`), so its nodes carry no tag and every tag step compiles away, and `apply` is `static_assert`ed away. Positions are `lng` in `[0, n)` for any `n >= 0` up to `INT64_MAX` (user decision 2026-10-27, as the legacy tree took `lng` sizes); every node splits `[a, b)` at `std::midpoint(a, b)`, which cannot overflow, so the depth is `ceil(log2(n)) <= 63`. Node ids and version ids are `int`.

- Versions are dense ids from 0 (`versionCount()`); version 0 is the build, and every mutator returns the new id `versionCount() - 1`, leaving every earlier version unchanged (full persistence: any version can be branched from). Node 0 is the null tree, holding `e()` at every position; the empty build, the vacated side of `split` and every range never written hold `e()`, while the fill and vector builds hold their values.
- Builds: `PersistentSegmentTree(n)` is all `e()` with a null root, O(1). `PersistentSegmentTree(n, x)` holds `x` everywhere: subtrees of equal length are equal, so one node per distinct length (at most two per level) gives O(log(n)) nodes, also for `n = INT64_MAX`; a linear memo scan makes the time O(log(n)^2). `PersistentSegmentTree(v)` builds `2 * |v| - 1` nodes in O(|v|).
- `get(v, i)`, `allProd(v)`, `prod(v, l, r)` (`e()` for an empty range), `toVector(v)` (O(n)), `maxRight(v, l, pred)` (largest `r` in `[l, n]` with `pred(prod(v, l, r))`), `minLeft(v, r, pred)` (smallest `l` in `[0, r]`): predicates are deterministic, true on `e()` (asserted) and monotone. Values are returned by value: a later mutation may reallocate the pool.
- `set(v, i, x)`; `apply(v, l, r, f)` (needs an acted monoid); `copyRange(v, w, l, r)`: version `v` outside `[l, r)` and version `w` inside (`v == w` allowed); `copyRange(v, w, l, r, f)` applies `f` to the copied values, after every older action (one pass, no intermediate version; `copyRange(v, w, l, r)` is this with `id()`); `split(v, i)`: two new versions, `{positions < i kept, the rest e()}` then `{positions >= i kept, the rest e()}`; `merge(v, w)`: position `i` holds `op(a_v[i], a_w[i])` (`v == w` allowed), so fields that count positions add up too: merging two `RangeAddRangeSum` versions gives `len = 2` where both hold a leaf, and a later `apply` adds twice there. An empty range gives a new id sharing the old root.
- `COMMUTATIVE = true` makes `apply` keep tags on the partly covered nodes instead of pushing them down (tag permanence). It needs `mapping(composition(f, g), x) == mapping(composition(g, f), x)` for all actions; the other mutators push as usual, so they stay correct in this mode.
- `reserve(nodes)`, `nodeCount()` (nodes made, null excluded). Pools hold fewer than `2^31` nodes; nothing is recycled. `reset()` (user decision 2026-10-27) drops every node and version and leaves the empty build: one version 0 with the null root, `n` and the pool's capacity kept for reuse; earlier version ids are invalid afterwards. It costs O(1) for trivially destructible nodes and O(nodeCount()) otherwise.
- Printing (`03-cpp.md`, Printing): `os << t` writes the values of the newest version, `toVector(versionCount() - 1)`, separated by single spaces (nothing for `n = 0`), in O(n) time and space, so it needs `n` within memory and `S` printable. The `debugView` hook records every version `v` as `out.node(0, v, toVector(v))`, in O(versionCount() * n). The helpers `map`, `comp`, `id`, `make`, `node`, `tagged`, `commit`, `point`, `act`, `copy`, `meld`, `fold`, `descendRight` and `descendLeft` are protected.

Representation and correctness. Nodes are immutable after creation, which gives persistence. A node `k` over `[a, b)` stores `x_k`, the product of its positions with every tag at or below `k` applied, and a tag `f_k` pending for its children: `x_k = mapping(f_k, op(x_l, x_r))` for internal nodes, with `x_0 = e()`. A position's value is the leaf value under the composition of its strict ancestors' tags, the root's outermost. `tagged(k, g)` makes the copy `{mapping(g, x_k), composition(g, f_k)}`, which satisfies the invariant by the composition law, and returns `k` itself when `g == id()` (only when `F` has `operator==`) or when `k` is null (by `mapping(g, e()) == e()`). `set`, `apply`, `copyRange` and `merge` rebuild the visited path with tag `id()`, passing the composed tags of the old path down as `g`. Each subtree they leave untouched is reattached as `tagged(subtree, g)`, so it keeps its values, and a covered subtree of `apply` becomes `tagged(k, composition(f, g))`, which applies `f` after everything older; a covered subtree `j` of `copyRange` with an action becomes `tagged(j, composition(f, h))`, `h` the composed tags of `w`'s path, so `f` lands after `w`'s own actions. In `COMMUTATIVE` mode `apply` keeps `f_k` on its new path nodes and passes `id()`, so `f` lands below older tags, which is correct exactly when actions commute. `node(f, 0, 0)` returns the null node, so a range of `e()` positions is null, a split half without values is null, and `merge` stops at the first null side; it does work only on nodes present in both versions. Queries never write: `fold` applies a partial node's own tag to the product of its children's partial results (the homomorphism law), and `get` and the descents compose the tags of the path.

Cost. Per call, `set` and each half of `split` make at most 2 nodes per level (path node plus one retagged sibling). `apply` and `copyRange` make at most 4 per level (2 partial path nodes, each with at most one covered and one disjoint retagged child), and `apply` in `COMMUTATIVE` mode at most 2 partial and 2 covered nodes per level. Without `operator==` on `F` the retagged siblings are copied even under `id()`. `merge` makes one node per tree position where both versions have a node, plus retagged frontier copies; it counts positions, not distinct nodes, so merging two fill-built versions visits every position although each holds O(log(n)) nodes.

### PersistentDualSegmentTree<A, COMMUTATIVE = false>

Uses `F`, `composition` and `id` of the stored `m` (`MonoidAction<M>` turns a monoid into such an action). `apply(v, l, r, f)` composes `f` after every action on `[l, r)` of version `v` and returns the new version; `get(v, i)` is the composition along the root-to-leaf path, ancestors newer (identity initially). Without `COMMUTATIVE`, `apply` pushes the tags of the path into retagged copies of the siblings so that ancestors stay newer than descendants; with it, tags stay in place and the actions must commute. `toVector(v)` (user decision 2026-10-27) gives the composed action of every position in O(n): a DFS composes the path tags and fills each null or leaf range. Positions, `reserve`, `reset`, `nodeCount`, `versionCount` and the `NDEBUG` bounds as above. Node 0 is the all-identity tree. `os << t` writes the composed actions of the newest version separated by single spaces and the `debugView` hook records `toVector(v)` for every version `v` as `out.node(0, v, ...)`, with the costs above. The helpers `make`, `tagged` and `act` are protected.

### PersistentValueTree<T, W = lng>

`T` needs only `operator<` (a strict weak order); `W` is an additive group with `W()` as zero, and every partial sum must be representable. Construction `PersistentValueTree(a)` or `PersistentValueTree(a, w)` with `w.size() == a.size()` and `n * (ceil(log2(n)) + 1) < 2^31`, since node ids are `int` (about `n <= 7.7 * 10^7`, far beyond contest memory): positions are stably sorted by value, leaf `p` is the `p`-th position in `(value, index)` order, and version `i` (`roots[i]`) holds the leaves of `a[0, i)`, each with count 1 and its weight. A query on `a[l, r)` walks versions `r` and `l` together and subtracts. Build O(n log(n)); memory at most `n * (ceil(log2(n)) + 1) + 1` nodes of three `int`s, plus one `W` per node when weighted.

- `countLess(l, r, x)`, `countEqual(l, r, x)`, `countRange(l, r, lo, hi)` (values below `x`, equal to `x`, in `[lo, hi)`; 0 when `!(lo < hi)`): rank bounds by binary search over the sorted values, then one count descent per bound. `countLess` (user decision 2026-10-27) needs no least value of `T`, which `countRange` would. O(log(n)).
- `rangeKth(l, r, k)`, `kthMax(l, r, k)` (assert `0 <= k < r - l`): the `k`-th smallest or largest value; `kthMax` (user decision 2026-10-27) is `rangeKth` at `r - l - 1 - k`. O(log(n)).
- `kthSum(l, r, k)` (asserts `0 <= k <= r - l` and a weighted build or `n == 0`): sum of the weights of the `k` smallest values, ties by increasing position, the same order as row 17. With `w = a` it sums values. `sumLess(l, r, x)` (user decision 2026-10-27) is `kthSum` at `countLess(l, r, x)`: the weights of the values below `x`. O(log(n)).
- `maxLeq(l, r, x, res)`, `minGeq(l, r, x, res)`: the largest value `<= x` or smallest `>= x`; they return `false` and leave `res` untouched when none exists. Among equivalent but distinguishable values, `maxLeq` returns the last and `minGeq` the first in `(value, index)` order. No `x ± 1` arithmetic, so the extremes of `T` are ordinary inputs. O(log(n)).
- Printing: `os << t` writes `a` in index order (`a[i]` is `rangeKth(i, i + 1, 0)`) separated by single spaces, in O(n log(n)) time and O(1) space. The `debugView` hook records the values of `a` as one sequence, or for a weighted build with `n > 0` the lines `a:` and `w:` (`w[i]` is `kthSum(i, i + 1, 1)`); an empty build records the unweighted form. The helpers `insert`, `lowerRank`, `upperRank`, `below` and `leaf` are protected.

### PersistentDistinctCount<T>

`T` needs `operator<` whose equivalence is equality. `previous(a)` gives each position the previous position with an equal value, or -1, by a stable sort. The struct keeps a `PersistentValueTree<int, int>` over that array. `countDistinct(l, r)` counts the positions `j` in `[l, r)` with `previous(a)[j] < l`. Each distinct value of `a[l, r)` has exactly one such position, its first occurrence, so the count is the number of distinct values. Online, O(log(n)) per query, O(n log(n)) build and memory; the value tree's bound `n * (ceil(log2(n)) + 1) < 2^31` applies. The values of `a` are not kept, so `os << c` writes `previous(a)` separated by single spaces, and the `debugView` hook records it as the value tree's does; both cost O(n log(n)). `previous` is protected.

### PersistentSegmentTreeLite<T, F>

`018-persistentsegmenttree_lite.hpp` is the Lite form (`00-Guidelines/03-cpp.md`, Lite Forms) of `PersistentSegmentTree` over a plain monoid: the same pool of immutable nodes with node 0 as the null tree holding `e` at every position, the same `std::midpoint` splits over `lng` positions in `[0, n)` for any `n` up to `INT64_MAX`, the same dense version ids from 0 and the same results and bounds on the shared domain. Under the folder's input convention ([00-notes.md](00-notes.md#lite-forms)) it is `PersistentSegmentTreeLite<T, F>`, an associative `op` of type `F` and its two-sided identity `e` passed after the data: `PersistentSegmentTreeLite(n, op, e)` is the empty build (all `e`, null root, O(1); `T` deduced from `e`, so `PersistentSegmentTreeLite t(n, f, lng(0))` names it) and `PersistentSegmentTreeLite(v, op, e)` builds `2 * |v| - 1` nodes in O(|v|) from a `vector<T>` (`T` deduced from `v` alone). `F` defaults to the function pointer `T (*)(T, T)`, so `PersistentSegmentTreeLite<lng> t(n, [](lng x, lng y) { return x + y; }, 0)` takes a captureless lambda without naming its type.

- Kept, in the row's order, each with the contract of the full type: the empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `copyRange(v, w, l, r)`, `split`, `merge`, `prod`, `maxRight`, `minLeft`, and the `debugView` hook with the full type's text (every version `v` as `out.node(0, v, values)`), which reads the values through `get` in O(versionCount() * n * log(n)), printing only. Every bounds assertion of the full type on these operations stays (version ids, positions, ranges, a negative size), and so does the `pred(e)` check of the searches. `get(v, i)` is `prod(v, i, i + 1)`, O(log(n)) like the full type's path walk; `maxRight` and `minLeft` share one walk `descend`, which takes the direction as a flag and returns `-1` when the predicate holds on the whole range. Under `NDEBUG` a negative size is clamped to 0 and every walk stops at length `<= 1` or at a covered or disjoint node, as in the full type (Violated Preconditions).
- Left out: the acted monoid with `apply`, `copyRange` with an action and the `COMMUTATIVE` mode, since tags (`map`, `comp`, `id`, `tagged` and a tag argument on every walk) take the form past the 88-line limit (87 used), and persistent range updates are the row's less common use beside point set and range product; the fill build `(n, x)`, since contests build from an array or start empty; `toVector`, since a version's values come from `get` in O(n * log(n)) and contest code reads versions through `prod` and `get`; `<<`, since the hook prints the same values (`03-cpp.md`, Lite Forms); and the monoid object `A` (an `op` and `e` stored as fields instead).

### Violated Preconditions

Under `NDEBUG` a bad version id reads `roots` out of range (undefined, as with `vector::operator[]`). A negative size is clamped to 0, so every node range is nonempty and halves per level, and an out-of-range index or range only steers the recursion: `point` and `meld` stop at length `<= 1`, `act`, `copy`, `fold` and the descents stop at covered or disjoint nodes, which every length-1 node is. No call runs past depth `ceil(log2(n)) + 1`. The value trees build from vector sizes and walk at most `ceil(log2(n))` levels, but read out of range on a bad index (`roots[r]` for `r > n`), on `rangeKth`, `kthMax`, `maxLeq` or `minGeq` of an empty range (`vals`), and on a short weight vector (`w[i]`).

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `PersistentSegmentTree::PersistentSegmentTree`: the size constructor makes the empty tree, whose root is the null node 0.
  - Guard, `n(max(N, lng(0))), t{{m.e(), id(), 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.
- `PersistentDualSegmentTree::PersistentDualSegmentTree`: the same for the dual tree.
  - Guard, `n(max(N, lng(0))), t{{m.id(), 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.
- `PersistentSegmentTreeLite::PersistentSegmentTreeLite`: the same in the Lite form.
  - Guard, `n(max(N, lng(0))), t{{e, 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.

### Legacy Mapping

| Legacy | Replacement |
|---|---|
| `PerSegTree<Mon>` with `idS/idF/defR/init/ope/map/cmp` | `PersistentSegmentTree<A>` with `e/id/op/mapping/composition`; a uniform `defR` becomes the fill build `(n, x)`, a position-dependent one a vector build (left out on huge universes, see Limits) |
| `PerSegTree(N)`, `PerSegTree(span)`, fixed `reserve(10'000'000)` | `PersistentSegmentTree(n, x)` or `(n)`, `PersistentSegmentTree(vector)`, `reserve(nodes)` |
| `update(ver, l, r, f)` (closed range; out-of-range ranges silently copied the version) | `apply(v, l, r + 1, f)` (asserted) |
| `modify(ver1, ver2, l, r)` | `copyRange(ver1, ver2, l, r + 1)` |
| `query(ver, l, r)`, `queryAll(ver)` | `prod(v, l, r + 1)`, `allProd(v)` |
| `maxR(ver, l, g)`, `minL(ver, r, g)` | `maxRight(v, l, g) - 1`, `minLeft(v, r + 1, g)` |
| `KSPerSegTree(a)` | `PersistentValueTree<lng>(a, a)` (weights equal to values for `kthSum`) |
| `cntEql(l, r, x)`, `cntRan(l, r, x1, x2)` | `countEqual(l, r + 1, x)`, `countRange(l, r + 1, x1, x2 + 1)` |
| `kthMin(l, r, k)` (1-based), `kthSum(l, r, k)` | `rangeKth(l, r + 1, k - 1)`, `kthSum(l, r + 1, k)` |
| `maxLeq`, `minGeq` returning `-INF64` / `INF64` | `maxLeq(l, r + 1, x, res)`, `minGeq(l, r + 1, x, res)` returning `false` |

Catalog forms of the same operations (aliases): maspypy `multiply`, ei1333 `apply(t, k, x)` and Nyaan `add` are `set(v, i, op(get(v, i), x))`; suisen `apply_all` is `apply(v, 0, n, f)`; maspypy `copy_interval` (with its action) and tko919 `copy` are `copyRange`; suisen `clear_pool` and maspypy `reset` are `reset`; suisen and tko919 `dump` are `toVector`; Nyaan `update(t, k, x)` is `set`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.cpp`, entry `018-persistentsegmenttree_tester.py` (driver `_00_contest_runner.py`; optimized, checked and ASan/UBSan builds; 88 assertion probes).

| Operation | Group | Oracle |
|---|---|---|
| `PersistentSegmentTree` builds (empty, fill, vector), `reserve`, `nodeCount`, `versionCount` | `history` initial checks, `nullNodes` | `VecOracle` (a full array copy per version); the empty build makes 0 nodes, the fill build at most `2 * bit_width(n) + 2`, the vector build `2n - 1`; `reserve` leaves `nodeCount` unchanged |
| `get`, `allProd`, `toVector`, `prod`, `maxRight`, `minLeft` | `history` verification (every `(l, r)` for `n <= 12`) | `VecOracle` linear folds and linear predicate scans; `PieceOracle` (a map of pieces with power by squaring and binary search, itself checked against `VecOracle` on small `n`) for `n = 2^31 - 1`, `2^30 + 1`, `2^62 + 3` and `INT64_MAX`, with about a quarter of the positions within 3 of `n` and search thresholds reaching the far end; empty builds of every monoid and fill builds of `PairMonoid`, `RangeAddRangeMin` and `AffineNoEq` at every huge `n` (sum fills only up to `INT_MAX`, where the sums stay representable) |
| `set`, `apply`, `copyRange` (both forms; a third of the copies pass a random action, `v == w` about a sixth of the time), `split`, `merge` (`v == w` included) | `history` steps from random versions | Same oracles (`cur[i] = mapping(f, a_w[i])` for a copy with an action); each step checks the returned id, `versionCount` and a bound on new nodes: `2h`, `4h`, `8h` for depth `h`, and for `merge` `3 * min(P(v), P(w)) + 1`, where a DFS counts `P(v)`, the tree positions holding a node of version `v`. Every new version is checked in full, one random older version per step, and every version at the end |
| `reset` | `history`, `dualHistory`: after the first random history | `nodeCount() == 0`, `versionCount() == 1`, capacity not smaller, every position `e()` (or `id()`); a second history at half the steps against a fresh oracle |
| Plain monoids, noncommutative actions, `F` with and without `operator==`, runtime monoid state, `COMMUTATIVE` | `history` over `Sum<lng>` (both modes), `PairMonoid<AffineComposite<mint>, Sum<lng>>`, `RangeAffineRangeSum<mint>`, a test-defined `AffineNoEq` whose `F` has no `operator==` (`static_assert`ed, beside one asserting that `RangeAffineRangeSum<mint>::F` has it), a stateful `HashAffine` (runtime modulus and base, noncommutative `op` and `composition`, identity actions included, compared as literal sequences), `RangeAddRangeSum<lng>` and `RangeAddRangeMin<lng>` in both modes | As above |
| Null node and `mapping(f, e()) == e()` | `nullNodes` (n = 1, 5, 64, `INT_MAX`, `INT64_MAX`) | `apply` over never-set positions keeps `nodeCount() == 0` and `get`/`prod`/`allProd` at `e()` |
| `PersistentDualSegmentTree` `get`, `toVector`, `apply`, `reset`, `reserve`, `nodeCount`, `versionCount` | `dualHistory`: affine `mint`, `AffineNoEq`, `HashAffine`, addition in both modes, `MonoidAction<Monoid<lambda>>` | Composed action per position (dense, or a map oracle up to `n = INT64_MAX`); `toVector` on every new and every final version for `n <= 64` |
| `PersistentValueTree` `countLess`, `countEqual`, `countRange`, `rangeKth`, `kthMax`, `sumLess`, `kthSum`, `maxLeq`, `minGeq` | `valueTree` (every `(l, r)` and `k` for `n <= 24`): `lng` with its numeric extremes, `string`, `pair<int, int>` with `W = int`, a key-only order exposing tie order, unweighted builds, `n = 0` | Linear counts and sums over `a[i] < x`, a sort with an explicit `(value, index)` tie-break and its reverse; `res` untouched on `false` |
| `PersistentDistinctCount` `countDistinct` | `distinctCount` (all-equal, all-distinct, random, `string`) | `std::set` |
| `<<`, `debugView` of all four structs | `printing` | Literal text: the empty tree, a fill build with a range add and an `INT64_MAX` set (newest version and all three versions), a dual tree with two applies and an empty one (`<<` and hook), unweighted, weighted, empty (`<<` and hook) and `string` value trees, a distinct count with repeats and an empty one (`<<` and hook) |
| `PersistentSegmentTreeLite`: empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `copyRange`, `split`, `merge`, `prod`, `maxRight`, `minLeft`, `debugView` | `lite` | The same `history` as the full type, instantiated with `LITE = true` (the Lite form built from each spec's monoid `op` and `e`, no actions, no fill build, `get` at every position in place of `toVector`): `Sum<lng>`, `PairMonoid<AffineComposite<mint>, Sum<lng>>`, the stateful noncommutative `HashAffine` and `RangeAddRangeMin<lng>` (identity `INT64_MAX`) over the full type's small and medium sizes against `VecOracle`, and `Sum<lng>`, `PairMonoid` and `RangeAddRangeMin<lng>` at `n = 2^31 - 1` and `INT64_MAX` against `PieceOracle`, with the same returned ids, node bounds, `reserve` and `reset` checks; `debugView` text of an empty tree, of three `Min` versions holding the identity (equal to the full type's text for the same contents) and of a sparse sum tree; 26 `lite-*` probes: a negative size, version ids in `get`, `allProd`, `set`, `copyRange`, `split`, `merge`, `prod` and both searches, positions and reversed or out-of-range ranges (also at `n = INT64_MAX`), predicates false on `e` |
| Preconditions | `invalid` | 88 probes (28 `lite-*` as in the row above): version ids (also in `copyRange` with an action, dual `apply`, dual `toVector` and `minLeft`), indices and reversed ranges (`set` at `n`, `copyRange` past `n` in both forms, `split` below 0, also at `n = INT64_MAX`), predicates false on `e()`, value-tree `l < 0`, `rangeKth` and `kthMax` with `k` out of range, `kthSum` and `sumLess` unweighted, `kthSum` with `k > r - l`, reversed `sumLess` ranges, negative sizes, weight size mismatch, dual `get` out of range |

Quick: segment-tree sizes {0, 1, 2, 3, 5, 8, 13} with 30 steps, n = 200 with 15 steps per build, the huge universes `INT_MAX` and `INT64_MAX` with 25 steps; dual sizes {0, 1, 2, 3, 5, 8, 13} and the four huge universes with 40 steps. Full: 22 sizes up to 100 with 100 steps, n = 1000 with 60 steps per build, the four huge universes with 120 steps, 21 dual sizes {0–13, 16, 17, 31, 33, 64, 100, 1000} with 200 steps, value tree n = 4000, distinct count n = 5000. Stress: the full sizes plus 6 random sizes up to 200 with 200 steps, n = 1500 with 100 steps per build, 600 huge-universe steps, the 21 dual sizes plus 8 random sizes in [1, 2000] and the four huge universes with 500 steps, value tree n = 20000, distinct count n = 10000. A hand mutation check (2026-10-27, by the tester's author on scratch copies; the patches were not kept): 21 of 21 injected faults detected in quick mode (an `int` midpoint in `fold` and in the dual `get`, caught at `n = INT64_MAX`; composition order in `act`, skipped retagging of disjoint children, `merge` operand order, `split` boundary, `below` boundary, missing left sums in `kthSum`, dual `get`, `act` and `toVector` composition order, `COMMUTATIVE` dropping in-place tags, `copy` with the wrong pending action, the copy action composed in the wrong order, `minLeft` result, `tagged` copying null nodes, `countDistinct` bound, `minGeq` absence test, `kthMax` counting from the bottom, `sumLess` counting values `<= x`, `reset` keeping the old root).

## Commands and Results

Machine: Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8; the runner's optimized, checked and ASan/UBSan builds. The memory peaks are the compilers' (the ASan build); the test binary alone stays under 20 MB, as the tester's author measured.

Library-wide runs of 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 1118 MB | 0.1 + 2.5 | 98.6 + 21.2 | 174.1 + 31.2 | 2056 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 1166 MB | 0.4 + 3.6 | 52.8 + 10.2 | 161.2 + 17.0 | 2009 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 244.8 + 0.5 | 98.5 + 10.2 | | 1113 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 1120 MB | 0.1 + 5.1 | 62.3 + 42.1 | 89.7 + 56.2 | 2134 MB |

Package runs of 2026-10-27 (`/finish` pass):

| Command | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode quick` | PASS, 2 configurations, 1,173,022 checks, 60 assertion probes, MEMORY peak 1091 MB |
| `python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 20261027` (GCC 16.2.1) | PASS, 3 configurations, 18,665,748 checks per configuration, 60 assertion probes, MEMORY peak 2047 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 20261027` (GCC 14.4.1, floor) | PASS, 18,665,748 checks per configuration, MEMORY peak 2002 MB |
| `python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode stress --seed 7` | PASS, 47,957,359 checks per configuration, MEMORY peak 2048 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick --filter '02-Data Structures' --no-integration` (after the `000-monoids.hpp` change) | PASS, 35 suites |
| `python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py'` and `python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py'`, `--mode full --seed 20261027` on g++ and g++-14 | PASS, MEMORY peak 1366/1384 and 678/716 MB |
| `python3 '96-Local Testing/02-integration.py'` | PASS: 177 standalone and aggregate headers, scalar and available-AVX2 multi-TU, workspace; MEMORY peak 2759 MB |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (4 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 195 MB) and g++-14 (peak 2325 MB), one stress round (peak 1467 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the complexity lines name the merge bound (k positions both versions hold, K their sum) and the vector size a, `tagged` returns k itself also for an identity map, the constructors of `PersistentSegmentTree`, `PersistentDualSegmentTree` and the Lite form take a negative size as 0 (tagged, with three items under Internals), the Lite form's `copyRange` keeps the root of v for an empty range, and the tester adds the exact node count of the dual tree, the empty printing cases, the probes `lite-get-negative` and `lite-min-left-high` and the node count of an empty and, under NDEBUG, a reversed Lite `copyRange`. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. Its Lite survivors 435 and 436 (`l < r` to `l != r` and to `l <= r` in `copyRange`) were killed by the node-count tests added after them. A second run (`07-checks.py --only`, the same day) resampled from master the mutation records that named an earlier text differing only in comments or layout, since `04-mutation.py check` takes only the current text; the lines above are its. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `0c96470830ff`; `05-testing.md`, Coverage), the stage `018-persistentsegmenttree coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 280 lines with a counter in 2 builds, 2 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 125 branches, 26 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 26, 49, 58, 61, 73, 77, 81, 84, 88, 92, 96, 103, 198, 206, 217, 228, 276, 278, 281, 283, 285, 290, 297, 304, 360 and 368, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 18: `Node`'s implicit special members, which `-fkeep-inline-functions` emits and no code calls, a compiler-generated body; line 128: `return k;` runs whenever `if (k)` at line 127 is false, an outcome clang counts taken; the optimized gcov builds fold that return into line 127.

Coverage run (2026-12-21, lite blob `7890800b8493`; `05-testing.md`, Coverage), the stage `018-persistentsegmenttree coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 75 lines with a counter in 2 builds, 1 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 44 branches, 10 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 16, 27, 28, 31, 34, 37, 41, 45, 48 and 53, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 9: `Node`'s implicit special members, which `-fkeep-inline-functions` emits and no code calls, a compiler-generated body.

Mutation sample (2026-12-21, lite blob `7890800b8493`): 50 of 50 killed
Mutation sample (2026-12-21, header blob `0c96470830ff`): 50 of 50 killed

## Benchmarks

Driver `96-Local Testing/02-Data Structures/018-persistentsegmenttree_benchmark.py` (`.cpp` beside it; raw log `018-persistentsegmenttree_benchmark.json`, not committed). Run 2026-10-27 with `lng` positions on an Intel Core i9-11900H, GCC 16.2.1, `-std=gnu++20 -O2 -DNDEBUG`, seed 20261027, one warmup then the median of 5 runs, no `reserve`. Every variant of a workload returns the same checksum. MEMORY peak 443 MB. Another test suite ran on the machine at the same time, so compare the columns rather than the absolute times.

Range add (`RangeAddRangeSum<lng>`, `PersistentSegmentTree` built from n = 2 * 10^5 values) and dual add (`MonoidAction<Sum<lng>>`), q = 2 * 10^5 operations on a random earlier or the latest version; mixed is half `apply`, half `prod` or `get`. The cells give ms and nodes made:

| Workload | Lazy | Lazy `COMMUTATIVE` | Dual | Dual `COMMUTATIVE` |
|---|---|---|---|---|
| Mixed, random version | 324 / 6.34M | 311 / 5.11M | 160 / 5.88M | 136 / 4.70M |
| Mixed, latest version | 374 / 6.41M | 264 / 5.09M | 156 / 6.00M | 137 / 4.69M |
| Apply only, random version | 539 / 12.19M | 481 / 9.81M | 310 / 11.79M | 268 / 9.41M |
| Apply only, latest version | 473 / 12.45M | 417 / 9.81M | 302 / 12.06M | 259 / 9.41M |

`COMMUTATIVE` makes 19–22% fewer nodes and is 4–29% faster, which is why the flag exists. The `f == id()` test in `tagged` (affine maps mod 998244353 on (sum, len), 2 * 10^4 range applies, then 2 * 10^5 operations, half `set`, half `prod`) saves 12.7% of the nodes and 8% of the time (348 against 379 ms) over the same `F` without `operator==`.

Static trees, n = q = 2 * 10^5, values in `[0, 10^9)`: `PersistentValueTree` builds in 83 ms (97 ms weighted) with 3.74M nodes; 2 * 10^5 `rangeKth` take 255 ms, `countRange` 195 ms, `kthSum` 289 ms. Row 17's `WaveletMatrix` builds in 49 ms and answers `kth` in 52 ms: the wavelet matrix is the faster choice for plain static range order statistics, and this tree's place is version arithmetic. `PersistentDistinctCount` with n = q = 5 * 10^5 (the `static_range_count_distinct` shape) builds in 258 ms with 9.98M nodes and answers in 482 ms.

## Sources

| Source | Actual reading and use |
|---|---|
| suisen `persistent_segment_tree`, `persistent_lazy_segment_tree`, `persistent_dual_segment_tree`, `persistent_commutative_dual_segment_tree` | Operation catalog, the commutative tag-in-place dual tree (the `COMMUTATIVE` flag), pool sizing. |
| maspypy `dynamic_segtree.hpp`, `dynamic_lazy_segtree.hpp` | Persistent mode, `copy_interval`, `enumerate`. |
| ei1333, Nyaan, hitonanode persistent segment trees; tko919 `persistentlazysegtree` | Operation catalog (point update, range apply, copy, dump). |
| OI Wiki `ds/persistent-seg`, `ds/seg` | Prefix versions for range k-th; tag permanence (标记永久化) for commutative tags. |
| Library Checker `range_kth_smallest`, `static_range_count_distinct`, `persistent_range_affine_range_sum` | Target workloads. |

References fetched 2026-10-27 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-27-ds23-sweep)).

## Limits and Handoffs

- Position-dependent defaults on huge universes stay out by user decision, with the reason in [00-notes.md](00-notes.md#ds23-omissions). k-th smallest on a tree path is filed as GR73 (Graphs row 88).
- Nodes are never reclaimed except by `reset`; a long history needs `O(q log n)` nodes, and reclaiming unreachable versions is Miscellaneous row 43.
- Size the pool with `reserve` when memory is tight: a vector that doubles needs up to three times its final size while it copies. `apply` and `copyRange` make at most `4 * (ceil(log2(n)) + 1)` nodes each, `set` at most `2 * (ceil(log2(n)) + 1)`. The finish audit (2026-10-27, scratch probe, not a recorded suite) measured the `persistent_range_affine_range_sum` shape at N = Q = 5 * 10^5 with `RangeAffineRangeSum<mint>` (24-byte nodes): 68.8 nodes per `apply` and a 1475 MB peak without `reserve`, 821 MB with `reserve(4e7)`; a third each of `apply`, `copyRange` and `prod` made 24.0M nodes, 743 MB. That shape's memory limit was not read (its statement has placeholders).
- `merge` on two dense versions (vector-built or fill-built) costs O(n): only null subtrees short-circuit it.
- Destructive meld and split stay with row 13; row 35 is the k-ary persistent array.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## Aliases

Search aliases (SUP24, grab --find): persistent seg, chairman tree (主席树), persistent segment tree; 线段树合并 & 分裂, 划分树, 可持久化线段树, 函数式线段树, 静态区间第k小, 可持久化权值线段树, 在线区间数颜色.

## History

- 2026-10-27: DS23 rewrite and first verification; legacy `PerSegTree` and `KSPerSegTree` replaced.
- 2026-10-27: independent review (DS23), 6 findings fixed (`NDEBUG` termination, `lng` positions by user decision, cost and memory wording, loop index type, ledger records); full (seed 20261027) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1559/1586/1556 MB.
- 2026-10-27: `/finish` pass: audit (4 defects, 4 decisions) and diff review (5 findings) fixed; by user decision added `reset`, `copyRange` with an action, dual `toVector`, `countLess`, `sumLess`, `kthMax` and `AffineComposite` `operator==`, filed GR73; full (seed 20261027) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 2047/2002/2048 MB.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, fix here): inventory `PersistentSegmentTree` `build` renamed `ctor` (the empty, fill and vector constructors), so the extraction harness (`96-Local Testing/05-extraction.py ops`) resolves them; no code changed.
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change; `划分树` names a related structure answering the same queries, kept as a search synonym (user decision 2026-11-07).
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
