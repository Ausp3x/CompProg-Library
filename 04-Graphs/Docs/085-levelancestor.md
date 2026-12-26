# 085-levelancestor.hpp — Evidence

Owned by package GR70 (level ancestor); omissions are in [00-notes.md](00-notes.md#gr70-2026-11-04). Implementation: [085-levelancestor.hpp](../085-levelancestor.hpp).

## Contracts

### LevelAncestor

`LevelAncestor(g, root=-1)` builds from the canonical `Graph` or `CsrGraph` and inherits the forest layout of `lca_detail::Forest` ([007-lca.md](007-lca.md#lca_detailforest-lca-and-eulerlca)). The input is an undirected forest (loops, parallel edges and cycles violate preconditions) and every vertex is included. An explicit root orients its own component first; every other component, and every component when `root=-1`, is rooted at its smallest vertex. The empty forest is valid. The object owns its state and survives the graph; copies and moves are independent values, and the exposed fields are read-only.

`query(u, k)` returns the k-th ancestor of `u` (`k = 0` is `u`), or `-1` when `k > dep[u]`. It asserts `0 <= u < n` and `k >= 0`. `k` is `lng`, so any 64-bit count is accepted. The ancestor at depth `d` is `query(u, dep[u] - d)`.

Layout: every vertex lies on one long path, following the deep child (the first child of greatest height). For the path with top `t`, bottom leaf `b` and `len` vertices, `ladder` holds `b, parent(b), ...` for `len + min(len, dep[t])` entries. `pos[x]` is the absolute `ladder` index of `x` inside its own path's segment, and `bottom[x]` is its path's leaf. Each leaf `b` stores, for every `2^h <= dep[b]`, the `pos` of its `2^h`-th ancestor at `jumps[jump_start[b] + h]`, which saves a dependent load per query. `ladder.size() <= 2 * n` and `jumps.size()` is the sum over leaves of `bit_width(dep[b])`, so build time and memory are O(n + l log n) with l leaves: O(n) for a path, O(n log n) in the worst case (caterpillar).

Depths are `int`. `n <= INT_MAX / 2` keeps `ladder` indexable and `jumps.size() <= INT_MAX` keeps `jump_start` exact; a caterpillar reaches the second bound near n = 1.7e8, about 9 GB of tables. Neither is asserted.

### levelAncestorOffline

`levelAncestorOffline(g, queries, root=-1)` answers `(u, k)` pairs with the contract of `LevelAncestor::query`, in query order, after one forest traversal. Queries are bucketed by vertex (stable counting sort) and answered in preorder from the current root path. It asserts `queries.size() <= INT_MAX`, every `u` in range and `k >= 0`. Time and memory are O(n + q), with no logarithmic table.

### Violated Preconditions

- Under `NDEBUG` an out-of-range `u` reads (`query`) or writes (`levelAncestorOffline`) out of bounds, as row 07's `LCA` and `lcaOffline` do; no guard branch is added to the O(1) query (user decision 2026-11-09).
- `query` and `levelAncestorOffline` keep their `k < 0` checks so that a negative `k` stays bounded under `NDEBUG` (`03-cpp.md`, user decision 2026-11-09). It is outside the domain, so no test reaches them.

### Correctness

- Preorder keeps `path[0..dep[u]]` equal to the root path of `u`: each entry was last written by the most recently visited vertex at that depth, an ancestor of `u`. Each leaf therefore reads its long path, ladder and jumps from `path`.
- Query: let `b = bottom[u]` and `d = k + dep[b] - dep[u] <= dep[b]`. For `d = 0` the answer is `u`. Otherwise let `h = floor(log2 d)` and `x` the `2^h`-th ancestor of `b`. Then `x` has height at least `2^h + 1`, so its long path `P` has `len >= height(x) > 2^h > r = d - 2^h`. The segment of `P` reaches `(dep[x] - dep[t]) + min(len, dep[t]) >= min(len, dep[x]) >= r` entries above `x`, since `r <= dep[b] - 2^h = dep[x]`. So `ladder[jumps[jump_start[b] + h] + r]` is the answer, and `h < bit_width(dep[b])` keeps the jump index inside `b`'s block.
- Segments of distinct long paths are disjoint, each has `len + min(len, dep[t]) <= 2 * len` entries, and the paths partition the vertices, so `ladder.size() <= 2 * n`.
- Offline: the bucket of `u` is visited exactly when `path` holds `u`'s root path, so `path[dep[u] - k]` is the k-th ancestor.

### Legacy Mapping

No archived level-ancestor implementation exists; the row came from the AUDIT candidate list. `LCA::kthAncestor` (row 07, O(log n)) and `HLD::kthAncestor` (row 15, O(log n), O(n) memory) answer the same query by other algorithms and stay ([duplicates.md](<../../00-Guidelines/23-Sweep Ledgers/duplicates.md>)).

## Feature-to-Test Map

Tester: [085-levelancestor_tester.cpp](<../../96-Local Testing/04-Graphs/085-levelancestor_tester.cpp>) with [085-levelancestor_tester.py](<../../96-Local Testing/04-Graphs/085-levelancestor_tester.py>). The oracle is the tester's own BFS rooting under the documented root rule, with parent walks and a root-path DFS batch; the forest enumeration is checked against OEIS A001858.

| Feature | Tests |
|---|---|
| construction: forest fields, deep-leaf bottoms through the first deepest child, `pos` and segment tiling, `ladder.size() <= 2n`, `jumps.size()` formula, every jump entry is its ancestor's own `pos` | `structure()` on every graph, large ones included |
| `query` on all `(u, k)`, `k` in `[0, n+1]`, `INT_MAX`, `2^40`, `LLONG_MAX`, every root in `{-1, 0..n-1}`, `Graph` and `CsrGraph` | `verify()` in `exhaustive()` (all labeled forests through n=4 quick, 6 full, 7 stress), `randomized()`, `shapes()` |
| ladder and jump edge cases | `shapes()`: path, star, binary, caterpillar, broom, recursive, comb (equal-length ties), spider, path-binary, deep random, multi-component forests, relabeled; `sampled()`: `k = 2^h - 1, 2^h, 2^h + 1, dep - 2^h`, closed forms on the path |
| `levelAncestorOffline` | `verify()` (all pairs, shuffled with duplicates, empty list, CSR input); `sampled()` on large graphs; `boundary()` (n=0, n=1, many queries on one vertex) |
| ownership and rebuild | `boundary()`: snapshots, copy, move, rebuild |
| large inputs | 2,000 (quick), 200,000 (full), 500,000 (stress; path, caterpillar, recursive) vertices, sampled against the oracle |
| preconditions (16 probes) | directed, cycle, loop, parallel, root-negative, root-end, empty-root, query-negative, query-end, k-negative, offline-directed, offline-cycle, offline-root-end, offline-query-negative, offline-query-end, offline-k-negative |

## Commands and Results

The 2026-12-22 rows are stages of a `07-checks.py` run (SUP35; logs `~/.cache/cp-checks/headers-f7b72b55`), all with seed 1. Its `migration` and `lite` stages fail, since the header is not converted yet and has no Lite forms.

Coverage run (2026-12-22, header blob `7eddfdac522e`; `05-testing.md`, Coverage), the stage `085-levelancestor coverage` of that run: `python3 '96-Local Testing/07-checks.py' --coverage 04-Graphs/085-levelancestor.hpp`. 37 lines with a counter in 2 builds, none never executed; 24 branches, 5 with an outcome never taken: the failure paths of the assertions on lines 31, 42 and 45; and `k < 0` at line 32 and `0 <= k` false at line 52, reached only past a violated assertion with assertions off.

The runs use the runner's optimized, checked and ASan/UBSan builds with `-Werror`. The 2026-12 rows ran on an Intel Core i9-11900H with GNU++20, GCC 16.2.1 (`g++`), and GCC 14.4.1 (`g++-14`). The 2026-11-04 rows ran on AMD Ryzen AI 9 HX 370, GCC 16.0.1 20260322 and GCC 14.3.0, CPython 3.14.

| Date | Command | Result |
|---|---|---|
| 2026-12-25 | `085-levelancestor_tester.py --mode quick --seed 1` (library-wide, C01) | PASS, 2 configurations, 3,869,723 checks, 16 assertion probes; MEMORY peak 61 MB (2 of the 2 main runs taken from the result cache) |
| 2026-12-22 | `085-levelancestor_tester.py --mode full --seed 1` | PASS, 3 configurations, 50,076,758 checks per configuration, 16 probes; MEMORY peak 1045 MB |
| 2026-12-22 | `CXX=g++-14 085-levelancestor_tester.py --mode full --seed 1` | PASS, same counts; MEMORY peak 1126 MB |
| 2026-12-22 | `085-levelancestor_tester.py --mode stress --seed 1` | PASS, 3 configurations, 170,824,747 checks per configuration, 16 probes; MEMORY peak 1325 MB |
| 2026-12-22 | `05-extraction.py ops --filter 04-Graphs/085-levelancestor.hpp` | PASS, 3 operations, 0 failures on `g++` and `g++-14` |
| 2026-12-22 | `05-extraction.py testers --filter 085-levelancestor` | PASS, 1 quick run on an extracted build, 0 failures |
| 2026-11-04 | `02-integration.py` | PASS: 190 standalone and aggregate headers, scalar and available AVX2 multi-TU, workspace, MEMORY peak 1715 MB |
| 2026-11-04 | `03-consistency.py` (linked worktree) | No errors |

The 500,000-vertex stress round runs the path, caterpillar and recursive shapes only: the ASan/UBSan stress binary took about 140 s alone against the runner's former 180 s limit.

```bash
python3 '96-Local Testing/04-Graphs/085-levelancestor_tester.py' --mode quick --seed 1
python3 '96-Local Testing/04-Graphs/085-levelancestor_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/085-levelancestor_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/085-levelancestor_tester.py' --mode stress --seed 1
python3 '96-Local Testing/05-extraction.py' ops --filter 04-Graphs/085-levelancestor.hpp
python3 '96-Local Testing/05-extraction.py' testers --filter 085-levelancestor
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
```

Machine code (2026-12-25, header blob `82e27b868342`, base blob `7eddfdac522e`): identical against ed5217f1f54a, 3 builds, 652 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

None is required (Contest profile, no reduction, no threshold). A scratch timing for orientation only, not committed: 2026-11-04, GCC 16.0.1, `-O2`, n = q = 500,000, root 0, uniform `u` and `k <= dep[u]`, medians of three runs, build time including allocation.

| Tree | `LCA` build / queries (ms) | `LevelAncestor` build / queries (ms) | `levelAncestorOffline` (ms) |
|---|---|---|---|
| Random recursive | 244 / 28 | 190 / 11 | 175 |
| Path | 57 / 279 | 21 / 4 | 25 |
| Caterpillar (parent among the last three) | 118 / 254 | 47 / 12 | 31 |

## Sources

[00-sources.md](00-sources.md#fetched-2026-11-04-gr70): the ladder and jump-pointer method (OI Wiki, Wikipedia), suisen's depth-bucket form (row operation `PreorderLevelAncestor`, missing) and the path-jump catalogs (row operation `jump`, missing). The header was written independently; no catalog code was copied. Bender and Farach-Colton (2004), read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)), confirm the layout: ladders that double each long path (§3.3, Lemma 5), one jump and one ladder per query (Theorem 8), and jump pointers kept only at leaves (Observation 9).

## Limits and Handoffs

- The row is `partial`: `LevelAncestor::jump` and `PreorderLevelAncestor` are missing.

## Aliases

Search aliases (SUP24, grab --find): level ancestor, k-th ancestor, ladder decomposition; 树上k级祖先, k级祖先, 第k个祖先.

## History

- 2026-11-04: GR70, new header; review found no correctness defect and 8 findings, all fixed; quick, full on g++ and g++-14, stress (seed 2) and integration passed.
- 2026-11-08: `/merge-pr 4` rebase on master: row set to `partial`, since the SUP23 omission sweep of 2026-11-08 added operations (`missing:` in the row); no code or test change.
- 2026-11-08: `/merge-pr 4` review fixes: `G = Graph` defaults, `levelAncestorOffline` name restored, out-of-domain `NDEBUG` tests removed.
- 2026-11-09: /merge-pr 4 second review round: extraction ops and testers passed.
- 2026-11-10: SUP25 test speed: builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35, call sites of the `007-lca.hpp` helpers: `query` and `levelAncestorOffline` assert the vertex range themselves instead of calling `lca_detail::Forest::check`, no contract or result changed; full suite passed on g++ and g++-14, stress passed, with a coverage run.
- 2026-12-22: SUP24 added the search aliases (`grab --find`); no code or test change; the row lists its missing operations as `Type::member`, or a missing type whole.
- 2026-12-25: C01, library-wide quick run passed on g++.
