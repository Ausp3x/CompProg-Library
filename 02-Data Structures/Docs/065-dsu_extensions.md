# 065-dsu_extensions.hpp — Evidence

Package DS52. New header, depending only on row 01 `DSU`, row 61 `HashMap` and Miscellaneous `002-customhash.hpp` (the default hash). `LinkedDSU` and `ComponentSumDSU` extend `DSU` and inherit its `findSet`, `isSameSet`, `size`, `count` and `groups`; `SparseDSU` holds a `DSU`, and `MergeHistoryForest` builds with a local one. `DualDSU` keeps its own arrays, because its path compression must update tags. Groups and monoids follow row 00 ([000-monoids.md](000-monoids.md#group-contract)). Each call asserts its preconditions once; `DualDSU::findSet` asserts and calls the recursive `root`, whose depth is at most `floor(log2(n)) + 1` under union by size.

## Contracts

### LinkedDSU

Row 01 `DSU` whose components are also circular singly linked lists through `nxt`. A union swaps `nxt[u]` and `nxt[v]`, which splices the two cycles into one.

- `uniteSets(u, v)` is `DSU::uniteSets` plus the splice, and `makeSet()` is `DSU::makeSet` with a new singleton cycle. Never call `DSU::uniteSets` or `DSU::makeSet` on it, qualified or through a base reference: they skip `nxt`.
- `members(u)`: `u`'s component, unsorted, starting at `u` and following the cycle, in O(size). The cycle order is the same from every member, rotated.
- `unionEnumerate(u, v, f)`: if `u` and `v` lie in different components `A` and `B`, calls `f(a, b)` for every `a` in `A` and `b` in `B` (each newly connected pair once, `a` from `u`'s side) before uniting them, and returns `true`; otherwise it calls nothing and returns `false`. O(|A| * |B| + |A| + |B|) time and O(|A| + |B|) workspace, at most `n(n - 1) / 2` calls over a run.

### ComponentSumDSU<M>

`M` provides `S` and a commutative, associative `op` under the stored-object contract (`mon` kept as `m`; `e` is unused). Commutativity is needed because sizes, not argument order, decide which root absorbs the other. The constructor takes the initial values `a`, and `n = a.size()`.

- `componentValue(u)`: `op` over the initial values of `u`'s component and every `addValue` on it, as a `vector<S>::const_reference` valid until the next non-const call.
- `addValue(u, x)`: folds `x` into `u`'s component, which equals folding it into `u`'s own value.
- `uniteSets(u, v)` is `DSU::uniteSets`, folding the two values on a merge; `makeSet(x)` adds a singleton with value `x`. Never call `DSU::uniteSets` or `DSU::makeSet` on it.
- O(alpha(n)) amortized plus one `op` per call. Row 09 `RollbackDSUAggregate` is the undoable variant without path compression.

### DualDSU<G>

Values in a group `G` (`S`, `op`, `e`, `inv`), not necessarily commutative. The constructor takes the initial values `a`, and `n = a.size()`. Union by size with path compression.

- `apply(u, x)`: replaces the value `y` of every vertex in `u`'s component by `op(y, x)` (the action applied after the earlier ones, as `MonoidAction` composes).
- `get(u)`: the current value of `u`, the product of the tags from the vertex up to its root in that order; `apply` multiplies the root's tag on the right.
- `uniteSets(u, v)`: merges without changing any value and returns whether it merged. The absorbed root's tag becomes `op(tag, inv(tag of the new root))`, cancelling the new root's earlier actions. `findSet` and `isSameSet` are as in `DSU`.
- O(alpha(n)) amortized group operations per call, memory O(n).
- Typical use: add `x` to every vertex of a component (`Sum<lng>`), or expected values per component accumulated before merges (AtCoder ABC314F).

### SparseDSU<K, H>

Keys of any type `K` that `H` (default `CustomHash`) hashes and `==` compares: integers of any width, strings, pairs, tuples. `index(k)` maps a key to a dense id, creating it with `DSU::makeSet` on first use, and `key[id]` maps back; only `uniteSets` creates keys.

- `uniteSets(a, b)`: `DSU::uniteSets` on the keys' ids.
- `findSet(k)`: the representative key of `k`'s component, `k` itself for a key never united. `isSameSet` and `size` (1 for a key never united) read without allocating.
- O(alpha(k)) amortized plus O(1) expected hashing per call; memory O(k) for `k` distinct united keys. The hash's process seed and adversarial behaviour are row 61's ([061-hashmap.md](061-hashmap.md)).

### MergeHistoryForest

Leaves `[0, n)`, `0 <= n <= 2^30`, built from a sequence `unions` of `q` pairs. Union `i` (0-based) happens at time `i + 1`, and time `t` is the state after the first `t` unions. The `k`-th union that merges two components makes node `n + k`, with the two components' nodes as children; redundant unions make nothing. Leaves have time 0, and times grow strictly from a node to its parent.

- `nodeTime(x)`: the time node `x` was created.
- `mergeTime(x)`: the time node `x`'s component was absorbed (its parent's time), or `-1` if it never was. Node `x` is a component during `[nodeTime(x), mergeTime(x))`.
- `earliestConnectTime(u, v)`: the first time `u` and `v` are connected, the time of their lowest common ancestor; 0 when `u == v`, `-1` if never.
- `componentAt(u, t)`: the node that is `u`'s component at time `t >= 0`, the highest ancestor with time `<= t` (any `t >= q` gives the root).
- `leafRange(x)`: `[l, r)` such that `leaves[l..r)` are the members of node `x`'s component. Every subtree's leaves are contiguous, because each root's subtree gets one block and each node's heavy child precedes the other.
- Heavy paths: `child[x][0]` is the child with at least as many leaves (`cnt`), so a light child has at most half its parent's leaves and every leaf-to-root path crosses at most `log2(n)` light edges. A parent's id exceeds its children's, so one pass over decreasing ids sets `depth`, the path head `head`, `start` and `pos`, giving each heavy path a contiguous block from its head down (`order` inverts it). Times fall strictly along a block.
- `earliestConnectTime` lifts the vertex whose path head is deeper to the head's parent until both share a path (`-1` when it passes a root) and returns the time of the shallower one. `componentAt` lifts `u` likewise while the head's time is `<= t`, returning the head when its parent is absent or later than `t`; otherwise it binary searches the block between the head and `u` for the first time `<= t`.
- Construction O(n + q * alpha(n)), queries O(log(n)), memory O(n): ten `int` per node over `m <= 2n - 1` nodes plus `leaves`, about 84 MB at n = 10^6.

### Violated Preconditions

Under `NDEBUG`, out-of-range vertices or nodes read outside the arrays, and a negative `t` in `componentAt` returns the leaf. A negative size makes `vector` throw `length_error`, and `MergeHistoryForest` with `n > 2^30` can overflow its node ids. Loops are bounded by component sizes, depths or the union count.

### Legacy Mapping

No legacy source. Catalog names: Nyaan `union-find-enumerate` and suisen `linked_union_find` `enumerate`/`connected_component`, noshi91 `union_enumerate::enumerate` → `LinkedDSU::members`; Nyaan `unite(x, y, f)` merge callbacks → `unionEnumerate` for the newly connected pairs, or `members` before `uniteSets`; suisen `union_find_component_sum` `sum` → `ComponentSumDSU::componentValue`; maspypy `dual_unionfind` `apply`/`get` → `DualDSU`; Nyaan `dynamic-union-find` → `SparseDSU`; suisen `merge_history_forest` and maspypy `tree_of_unionfind` → `MergeHistoryForest`, whose `same(u, v, t)` is `earliestConnectTime(u, v) <= t` (connected: not `-1`) and `group(i, t)` is `leafRange(componentAt(i, t))`.
- SUP27 rename, 2026-11-10: `getSize` → `size`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/065-dsu_extensions_tester.cpp`, entry `065-dsu_extensions_tester.py` (driver `_00_contest_runner.py`; three builds; 14 assertion probes). Runtime moduli are chosen by the seed from 7, 10^9+7 and 998244353. History groups run 300 rounds each in full mode (30 quick, 2000 stress; some groups a half or a tenth).

| Operation | Group | Oracle |
|---|---|---|
| `LinkedDSU` `uniteSets`, `makeSet`, `members`, `unionEnumerate`; inherited `count`, `groups` | `linkedHistories` (n <= 10 growing by `makeSet`, 40 steps, every vertex after every step) | BFS components of the union edges: `members` sorted equals the component, starts at `u`, and the second member's list is its rotation; `unionEnumerate` pairs sorted equal `A x B` |
| `ComponentSumDSU` `componentValue`, `addValue`, `uniteSets`, `makeSet`, inherited `size` | `sumHistories<SumMax>` (sum mod 10^9+7, maximum and its count), `<Or<bool>>` (`bool` storage), `<ModSum>` (runtime modulus) | BFS components folding each vertex's own value, into which `addValue` operands are folded |
| `DualDSU` `apply`, `get`, `uniteSets`, `findSet`, `isSameSet` | `dualHistories` over `Sum<lng>`, `Perm` (S5, non-commutative; also n <= 60 with 300 steps), `Xor<bool>`, `ModAdd`; half the rounds check every step | Explicit values: `apply` multiplies every member of the BFS component on the right |
| `SparseDSU` `uniteSets`, `findSet`, `isSameSet`, `size` | `sparseHistories` over `lng` (full-range and small keys), `string`, `pair<int, int>` | BFS components over key indices; untouched keys are their own roots and allocate nothing |
| `MergeHistoryForest` build, `nodeTime`, `mergeTime`, `earliestConnectTime`, `componentAt`, `leafRange` | `forestCases` (n <= 9 with q <= 16, n <= 30 with q <= 80; times 0, q/2, q, q + 1, `INT_MAX`) | BFS components of every prefix of the union sequence: node ids and times from the merging unions, member sets, first time of growth, first connected prefix, lifetime of `componentAt` |
| `MergeHistoryForest` on deep and shallow trees | `forestShapes` (n = 300 quick, 4096 otherwise): a chain in increasing and in decreasing vertex order and a star (one heavy path with a light leaf per level; the growing component is the first argument in the chains and the second in the star), and a balanced tree (`log2(n)` light edges per leaf), each with `n / 4` redundant unions inserted; 4000 queries each | As in `large` below |
| Scale | `large`: n = 2 * 10^5 and 2^16 with 4 * 10^5 and 3 * 10^5 operations (full); n = 10^6 with 3 * 10^6 (stress); `dualMedium` n = 3000 with 3 * 10^4 steps (full), n = 5000 with 10^5 (stress) | Row 01 `DSU` with per-root sums (16 checkpoints, 64 vertices each) and member lists (4 vertices: as many distinct members as the size, all in the component); row 10 `PartiallyPersistentDSU::uniteTime` for `earliestConnectTime`, and for `componentAt` 20,000 queries sorted by time against a row 01 `DSU` replaying the unions (size and a random leaf of the range); a key pool indexed by `std::unordered_map` with a `DSU` for `SparseDSU`; explicit member lists for `DualDSU` |
| Empty and singleton structures, self unions, runtime-modulus sums and actions, non-commutative action order, `string` and `pair` keys, queries that must not allocate | `edges` | Direct values |
| Preconditions | `invalid` | Out-of-range `members` and `uniteSets`, negative `addValue`, out-of-range `DualDSU::findSet` and `apply`, forest size negative and above 2^30, out-of-range union endpoint, `earliestConnectTime`, negative time, out-of-range node in `leafRange`, `nodeTime` and `mergeTime` |

A hand mutation check on 2026-10-23 (quick mode, seed 3) caught each of 14 mutants, with faults in the cycle splice, the cancelling tag and its compression order, the leaf block offsets, the heavy-path lengths, the binary search comparison and result, the light-edge stop of `componentAt`, the deeper-head and shallower-vertex choices of `earliestConnectTime`, the absorbing-root value, the untouched-key size and the `-1` of `mergeTime`.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 950 MB; optimized 0.3 + 4.2 s, checked 27.3 + 10.4 s, ASan-UBSan 35.7 + 29.6 s; MEMORY peak 1212 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 946 MB; optimized 0.3 + 5.3 s, checked 49.7 + 14.7 s, ASan-UBSan 53.0 + 40.8 s; MEMORY peak 1201 MB |
| `01-run.py --mode quick` | Optimized 41.3 + 0.2 s, checked 31.0 + 3.4 s; MEMORY peak 939 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 945 MB; optimized 0.1 + 7.1 s, checked 12.8 + 27.4 s, ASan-UBSan 14.6 + 64.6 s; MEMORY peak 909 MB |

Latest per-header runs on the same machine, in the optimized, checked and ASan/UBSan builds: SUP27 on 2026-11-10 did not record counts, so the counted rows are those of 2026-10-23 (CPython 3.14.7).

| Command | Result |
|---|---|
| 2026-11-10 SUP27: `065-dsu_extensions_tester.py --mode full` on g++ and g++-14, `--mode stress`, extraction | PASS (counts not recorded) |
| 2026-10-23: `065-dsu_extensions_tester.py --mode full --seed 20261023` (GCC 16.2.1) | PASS, 3 configurations, 6,009,416 checks per configuration, 14 assertion probes, MEMORY peak 717 MB |
| 2026-10-23: `CXX=g++-14 065-dsu_extensions_tester.py --mode full --seed 20261023` (GCC 14.4.1, floor) | PASS, 6,009,416 checks per configuration, MEMORY peak 720 MB |
| 2026-10-23: `065-dsu_extensions_tester.py --mode stress --seed 7` | PASS, 35,318,293 checks per configuration, MEMORY peak 799 MB |
| 2026-10-23: `02-integration.py` | PASS, 174 standalone and aggregate headers, multi-TU, workspace; MEMORY peak 714 MB |
| 2026-10-23: `03-consistency.py`, `plan.py check` | No errors |

```bash
python3 '96-Local Testing/02-Data Structures/065-dsu_extensions_tester.py' --mode full --seed 20261023
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/065-dsu_extensions_tester.py' --mode full --seed 20261023
python3 '96-Local Testing/02-Data Structures/065-dsu_extensions_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

## Sources

| Source | Actual reading and use |
|---|---|
| Nyaan `union-find-enumerate.hpp`, `dynamic-union-find.hpp`; suisen `linked_union_find.hpp`, `union_find_component_sum.hpp`, `union_find_lazy.hpp`, `merge_history_forest.hpp`; noshi91 `union_enumerate.cpp`; maspypy `dual_unionfind.hpp`, `tree_of_unionfind.hpp`; hitonanode `grid_unionfind.hpp`; OI Wiki *并查集* | Cycle-swap member lists, component sums, hash-keyed vertices, component actions with point reads, the merge-history forest and its time queries; the lazy and deletable variants (the row's missing `LazyDSU`, and `MovableDSU`, in the backlog since SUP38) and the grid variant (left out). |

Fetched 2026-10-23 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-23-ds25ds32ds52-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- Row 65 is partial: `IntervalDSU`, `MergeHistoryForest::ctor` (union batches) and `LazyDSU` (component sums under component actions) are missing, returned by SUP26. SUP38 (restructure R3, 2026-12-15) moved `MovableDSU` to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for exactly it.
- Left out with reasons in [00-notes.md](00-notes.md#ds25ds32ds52-omissions): monoid-only component actions. `GridDSU` stays out as an argument form, a grid vertex being `r * w + c` ([00-notes.md](00-notes.md#sup26-re-review-2026-11-10)).
- Kept beside other rows by the user's decisions of 2026-10-23 (`duplicates.md`, Keeps): `SparseDSU` beside `HashMap` plus `DSU::makeSet`; `MergeHistoryForest` beside Graphs `006-mst.hpp` `KruskalReconstruction` and row 10 `PartiallyPersistentDSU::uniteTime`.

## Aliases

Renamed aliases (SUP27, 2026-11-10): `getSize`.

Search aliases (SUP24, grab --find): 哈希并查集, 连通块和, 连通块枚举, 并查集重构树, 最早连通时间.

## History

- 2026-10-23: DS52 first implementation (user decisions on `SparseDSU` and `MergeHistoryForest`); `DualDSU` added after the completeness sweep; the review's 7 findings fixed across the package (here the direct `CustomHash` include, complexity symbols, three probes, `MergeHistoryForest` rebuilt on heavy paths with O(n) memory instead of binary lifting, deep and shallow forest shapes); full (seed 20261023) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06): the inventory's `MergeHistoryForest` `build` became `ctor`, so `96-Local Testing/05-extraction.py ops` resolves its constructor; no code changed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-10: SUP27 rename (`getSize` → `size`); full on g++ and g++-14, stress and extraction passed.
