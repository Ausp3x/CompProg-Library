# 002-traversal.hpp — Evidence

Owned by package GR01 (graph foundations, with `001-graph.hpp` and `003-toposort.hpp` through `006-mst.hpp`); see the [common graph contract](00-notes.md#rows-0106-gr01-and-gr02).

## Contracts

### Scope

The row covers unweighted traversal, components, bipartiteness and arc classification. SCCs belong to `008-scc.hpp`; cycle enumeration and odd-cycle extensions belong to `068-cycle_enumeration.hpp` ([00-notes.md](00-notes.md#gr01-and-gr02-re-audit-2026-10-07)).

### CycleWitness and TraversalResult

A present cycle satisfies `vertices.size() == arcs.size() + 1` and `vertices.front() == vertices.back()`, and repeats no other vertex or logical edge; an empty arc list means no cycle. A loop is a one-arc cycle; two parallel undirected edges form a two-arc cycle. `TraversalResult(n)` asserts `n >= 0`. Unreached `parent`, `parent_arc`, `depth` and `root` entries are `-1`; a root has depth 0, no parent and itself as root. `order` is discovery order. DFS also fills `postorder` and its first cycle; BFS leaves both empty. The internal `traversal_detail::treeCycle` closes the tree paths between the ends of a non-tree arc; it is tested through `dfs`, `dfsForest` and `bipartiteCheck`. It lists the arcs from the lowest common ancestor of the ends down to the arc's tail, the arc itself, then the reciprocal arcs back up from its head.

Printing (`03-cpp.md`, Printing): `<<` of every struct of the row writes its fields in declaration order from a new line each, a list with its items apart by one space and an empty list as an empty line; there is no newline after the last field's line. `CycleWitness` writes `vertices` and `arcs`; `TraversalResult` writes `order`, `parent`, `parent_arc`, `depth`, `root`, `postorder` and the two lines of `cycle`, eight lines in all. The hooks record the fields by name. Each takes O(n). The two enums have no `<<`.

### bfs

`bfs(g, sources)` seeds every source, in list order with duplicates ignored, before traversal, so `depth` is the unweighted shortest distance from the source set. Ties follow source order and then arc order: `order`, `parent`, `parent_arc` and `root` equal those of a plain FIFO queue. Every source must be in `[0, n)`; one source is the list `{s}`. An empty source list reaches nothing.

### dfs and dfsForest

`dfs(g, sources)` is an iterative DFS with exactly the recursive discovery order, finishing order and parents. Sources are taken in turn, skipping reached ones, so `depth` is tree depth. Duplicate sources are ignored and an empty list reaches nothing. Directed cycles are detected by gray ancestors; undirected DFS skips only the exact reverse of the parent arc, so loops and parallel edges are detected. `dfsForest(g)` seeds every vertex in order; its `cycle` is the first cycle found anywhere in `g`, or an empty witness.

Correctness: the iterative DFS fetches the adjacency once per frame resume and continues the scan until a child is pushed; the skipped reverse parent arc is computed once per resume.

### ComponentsResult, connectedComponents, BipartiteResult and bipartiteCheck

Both require an undirected graph. Components are numbered by increasing minimum vertex; members follow traversal order. `bipartiteCheck` colors BFS layers; on success `color` is a complete 0/1 coloring, on failure it is partial (`-1` unvisited) and `cycle` is an odd cycle. Both run in O(n + m) time and O(n) memory. `<<` of `ComponentsResult` writes `count`, `id` and one line per group; that of `BipartiteResult` writes `ok` as 0 or 1, `color` and the two lines of `cycle`; the hooks record the fields by name.

Correctness: an edge joining equal colors yields the odd cycle. The two parent-tree paths meet at their common ancestor, so the cycle is contiguous and simple.

### ArcKind and classifyArcs

`classifyArcs(g, t)` takes `t` from `dfs(g, sources)` or `dfsForest(g)` of the same graph (asserted by sizes; a BFS result has no postorder) and labels every arc. `None` marks an arc whose tail the DFS did not reach. Otherwise the arc is `Tree` when it is the parent arc of its head or, undirected, the reverse of its tail's parent arc (both arcs of a tree edge); `Back` when its head is an ancestor of its tail or the tail itself, so every loop is `Back`; `Forward` when its head is a proper descendant; `Cross` otherwise. An undirected non-tree edge has one `Back` and one `Forward` arc, and no `Cross` arc appears there; a parallel copy of a tree edge is such a non-tree edge.

Correctness: `order` and `postorder` give entry and exit ranks, and in a DFS forest `u` is an ancestor of `v` exactly when `u`'s interval contains `v`'s. Every arc out of a reached vertex is scanned before that vertex finishes, so its head is reached too. By the DFS edge-classification theorem (Cormen et al., *Introduction to Algorithms*, §20.3) the head is then gray (ancestor: back), or black and discovered later (descendant: forward) or earlier (neither: cross), which the interval test reproduces afterwards. O(n + m).

### BfsArcKind and classifyBfsArcs

`classifyBfsArcs(g, t)` takes `t` from `bfs(g, sources)` of the same graph. It asserts that `depth` has `n` entries and `postorder` is empty, so a `dfs` result with a source is rejected; `dfs(g, {})` passes and, like `bfs(g, {})`, labels every arc `None`. Labels: `None` for an unreached tail, `Tree` as in `classifyArcs`, then `Level` when both ends have the same depth (every loop), `Forward` when the head is deeper and `Reverse` when it is shallower (NetworkX `bfs_labeled_edges`). A non-tree head is never more than one level deeper, since BFS depth is the hop distance from the source set. O(m).

### egoGraph

`egoGraph(g, center, radius)` with `center` in range and `radius >= 0` (asserted) is `inducedSubgraph(g, vs)` for the vertices within `radius` hops of `center` along out-arcs, in BFS order with `center` first (ties as in `bfs`). `vertex` of the returned `Subgraph` lists them, and the edges follow `inducedSubgraph`'s order. Weights are ignored; a weighted radius is a `005-shortest_path.hpp` composition. The BFS expands no vertex at depth `radius`, so `vs` is a prefix of `bfs(g, {center}).order` and the cost is O(n + d) with `d` the degree sum of the returned vertices (the O(n) term is the depth and position arrays).

### Lite Forms

`002-traversal_lite.hpp` (`03-cpp.md`, Lite Forms) holds the forms of the two operations that print more than 88 lines with `Graph`; they take 0-based adjacency lists `g` and a flag `directed` (default `false`), an undirected graph listing each edge in both lists and a loop twice in its own ([00-notes.md](00-notes.md#lite-forms)). Counted lines, printing not counted: `dfsLite` 31, `dfsForestLite` 37 (with `dfsLite`).

- `dfsLite(g, sources, directed)` runs the algorithm of `dfs` and returns `TraversalResultLite` with its `order`, `parent`, `depth`, `root` and `postorder`; `cycle` holds the witness's `vertices` (`v, ..., v`, empty when absent). On lists in the arc order of a `Graph` every field equals the header's. Without edge IDs `parent_arc` and the arcs of the cycle are left out, and the tree edge is skipped by its head: the first copy of the parent in the list of `u`. A second copy is a parallel edge and closes a two-edge cycle. As the parent is on the path anyway, which copy is skipped changes no order, only which edge closes that cycle.
- `dfsForestLite(g, directed)` is `dfsLite` from every vertex in order; `cycle` is empty exactly when `g` has no cycle.
- Correctness of `cycle`: the path from the current source holds the vertex of depth `i` at position `i`, so a head `v` on the path closes the cycle of the path from position `depth[v]` on.
- Kept assertions: sources and heads in `[0, n)`; the heads are checked as the scan reads them, since no `addEdge` checked them. `bfs`, `connectedComponents`, `bipartiteCheck`, `classifyArcs`, `classifyBfsArcs` and `egoGraph` fit 88 lines with `Graph` and have no form (`05-extraction.py lite`). The hook of `TraversalResultLite` records its fields by name.

### Legacy Mapping

- `findCycle(g)` → `dfsForest(g).cycle`.
- `bfs(g, s)`, `dfs(g, s)` → `bfs(g, {s})`, `dfs(g, {s})`.
- `isBipartite` (`OLD/algorithms.cpp:4768-4795`) → `bipartiteCheck` (`color` replaces `side`; a failure also returns an odd cycle).

## Feature-to-Test Map

`96-Local Testing/04-Graphs/002-traversal_tester.py` uses the shared contest runner: optimized `-O2 -DNDEBUG`, checked `-g -D_GLIBCXX_DEBUG` (`-O0` in quick, `-O1` in full and stress), and `-O1` ASan/UBSan in full and stress. Full runs 4,160 exhaustive and random graph cases (9,231,613 checks per build at seed 1). Quick uses smaller exhaustive domains, 100 random cases and 20,000-vertex chains (707 cases, 1,059,285 checks at seed 1); stress raises random counts to 12,000 and chains to 500,000.

| Operation | Test | Oracle |
|---|---|---|
| `bfs` (multi-source, FIFO tie order), `TraversalResult` | Duplicate and repeated source lists, a repeated source before a new one (`{0, 0, 2, 1}`, also for `dfs`), multiedges and loops, 200,000-vertex chains | Floyd reachability and hop distances; a plain FIFO `std::queue` reference comparing `order`, `parent`, `parent_arc` and `root` exactly |
| `dfs` (multi-source, iterative), `dfsForest` | Discovery and finishing order, parents, 200,000-vertex chains | Recursive traversal order |
| `CycleWitness` (`dfs`, `dfsForest(g).cycle`) | Directed and undirected arc witnesses, loops and parallel edges, closed 200,000-vertex chains | Independently checked simple-cycle witnesses; existence against Floyd reachability or the forest edge count |
| `ComponentsResult`, `connectedComponents` | Numbering and membership | Floyd reachability |
| `BipartiteResult`, `bipartiteCheck` | Colorings and odd-cycle witnesses | Enumerated colorings; independently checked odd-cycle witnesses |
| `ArcKind`, `classifyArcs` | Every `dfs` result (sources none, all, `{0}`, `{n-1}`, repeated) and `dfsForest`, `Graph` and `CsrGraph`; chains (all Tree), the closed chain (Back, and Forward undirected); hand-worked parallel-edge and directed cases (Forward, Cross, Back loop, None) | Independent recursive white/gray/black DFS labelling each arc when examined |
| `BfsArcKind`, `classifyBfsArcs` | Every `bfs` result, chains, hand-worked cases | Tree arcs of a plain-queue BFS; Floyd hop distances from the source set |
| `egoGraph` | Every center at radius 0, 1, 2 and `INT_MAX`, `Graph` and `CsrGraph`; the chain prefix at radius n/2; a directed graph with a loop | Plain-queue BFS order filtered by Floyd distance; the exact edge sequence (source edges with both ends inside, grouped by the position of `u`, IDs increasing) with endpoints, orientation and weight |
| `<<`, `debugView` of `CycleWitness`, `TraversalResult`, `ComponentsResult`, `BipartiteResult` | `printing` | Literal text of empty results, a BFS and a DFS with unreached vertices, a present and an absent cycle, two components, and a coloring and its failure |
| `dfsLite`, `dfsForestLite`, `TraversalResultLite` with its `debugView` | Every call of `dfs` and `dfsForest` above and the chains, the result lifted to arcs (`lifted`); `printing` | The recursive DFS, Floyd reachability and the cycle checks of the header's results; equality with the header's result in every field; literal text |
| Preconditions | 26 assertion probes, including the five `lite-*` ones (sources and heads out of range), `bfs-past-end` and `dfs-past-end` (source n + 1), `classify-size`, `classify-small` (a result of a smaller graph), `classify-order-short`, `classify-bfs-result`, `classify-bfs-size`, `classify-bfs-small`, `classify-bfs-dfs-result`, `ego-negative-radius`, `ego-center-large`, `ego-center-past-end`, `ego-center-negative` | Expected assertion failure |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 2,387 tokens identical. Printing: `<<` and hooks of the four result records, with the printing test. One other code change: `dfs` no longer tests `g.directed` beside `parent_arc[u] == -1`, since a directed arc has `rev = -1` already. Contracts: `## Contracts` above. It also wrote the Lite forms of `002-traversal_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed the result clause of `bfs`, the redundant term in `dfs` and the both-lists domain of the Lite forms.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `002-traversal full g++` | PASS, 3 configurations, 9,231,613 checks per configuration, 26 assertion probes; `MEMORY peak=1101MB` |
| `002-traversal full g++-14` | PASS, the same counts, `MEMORY peak=1051MB` |
| `002-traversal stress` | PASS, 3 configurations, 106,621,897 checks per configuration, `MEMORY peak=1191MB` |
| `002-traversal coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/002-traversal_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/002-traversal_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/002-traversal_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-22, header blob `0b052d30601f`; `05-testing.md`, Coverage), the stage `002-traversal coverage` of the run above:

Coverage run (2026-12-22, lite blob `7b4e617aa71b`), the same stage, for `002-traversal_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/002-traversal_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 140 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 29 lines, the same
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/002-traversal_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 59 branches, 8 with an outcome never taken; Lite: 12 branches, 2
```

- Branch outcomes never taken: the failure paths of the assertions on lines 24, 61, 81, 126, 155, 179, 199 and 214, and in the Lite form 24 and 32.

`--configuration optimized|checked|ASan-UBSan` selects one build for a targeted retry.

Machine code (2026-12-25, header blob `0b37cd6dea08`, base blob `0b052d30601f`): identical against ed5217f1f54a, 3 builds, 846 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `4f05f780ebf3`, base blob `7b4e617aa71b`): identical against ed5217f1f54a, 3 builds, 846 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Retrieved and inspected on 2026-09-27; no source code was copied. The 2026-11-14 additions follow the pages in [00-sources.md](00-sources.md#fetched-2026-11-14-gr01) (definitions only, no code copied).

| Source | Inspected claims and use |
|---|---|
| [cp-algorithms, Breadth-first search](https://cp-algorithms.com/graph/breadth-first-search.html) | Queue layers, parent recovery and unweighted shortest distances. |
| [cp-algorithms, Bipartite check](https://cp-algorithms.com/graph/bipartite-check.html) (updated 2026-04-02) | BFS coloring and parity criterion. |
| [cp-algorithms, Finding a cycle](https://cp-algorithms.com/graph/finding-cycle.html) | Gray-state cycle recovery; its simple-graph limitation is lifted here with reverse-arc identities. |

Legacy: the old Team Notebook `old_cycle-find-dfs.cpp` was inspected; its recursive gray-state recovery is replaced by the iterative implementation. Its broken exploratory destructive cycle-deletion snippet stays archival and is not an API.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): BFS (breadth-first search), DFS (depth-first search), bipartite graph check (OI Wiki: 二分图), cycle detection; Library Checker `cycle_detection`, `cycle_detection_undirected`; 深度优先搜索, 广度优先搜索, 深搜, 广搜, 连通分量, 连通块, 二分图判定, 二分图染色, 判环, 连通组件, 树边, 返祖边, 前向边, 横叉边, DFS 边分类, BFS 边分类; edge classification, tree/back/forward/cross arcs, ego graph.

## History

- 2026-09-27: original GR01, full suite (seed 20260927) passed on g++ 16 with integration and 61 package probes; stress not run.
- 2026-10-07: re-audit, 5 findings fixed; full suite passed on g++ and g++-14, stress passed; independent review: findings 1–3, 5 and 7–14 confirmed fixed, no correctness defect.
- 2026-10-12: prune, removed `findCycle` and the single-source `bfs`/`dfs` overloads (cases moved to `dfsForest(g).cycle` and `{s}`); full suite passed on g++ and g++-14, stress passed; independent review: no correctness defect.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 added the search aliases; no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-14: GR01, added `classifyArcs`, `classifyBfsArcs` and `egoGraph`; full suite passed on g++ and g++-14, stress passed; independent review: 8 findings (allTopologicalSorts unbounded under NDEBUG for a negative limit, comment cap, missing complexity symbols and output terms, addCycle on an empty list under NDEBUG, duplicated in-degree and layer loops, evidence wording, an unqualified std name) fixed.
- 2026-11-14: /finish GR01, independent audit: 12 findings (1 medium, 11 low) fixed; `egoGraph` stops its BFS at the radius (O(n + d)) and asserts its center, `classifyBfsArcs` rejects a `dfs` result; five new probes and an exact `egoGraph` edge-sequence oracle; full suite passed on g++ and g++-14, stress passed. Review of the fix diff: 8 low findings (evidence wording, probe text match, stderr restore, a notes line for the bounded BFS) fixed.
- 2026-11-27: GR01 limits recheck (experiment none): the ownership boundaries moved from Limits and Handoffs to Contracts (Scope), leaving no open limit; no code or test change.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
