# 005-shortest_path.hpp — Evidence

Owned by package GR02 (graph foundations, with `001-graph.hpp` through `004-dsu.hpp` and `006-mst.hpp`); see the [common graph contract](00-notes.md#rows-0106-gr01-and-gr02).

## Contracts

### Scope

The row covers single- and multi-source shortest paths, negative cycles anywhere in the graph (`findNegativeCycle`), DAG shortest and longest paths (`dagLongestPath` over the whole DAG), nearest-center cells (`voronoiCells`), the weighted ego graph and the AOE critical path, over the integer weight domain below. All-pairs paths belong to `012-all_pairs_shortest_path.hpp`, advanced single-source variants (Dial, SPFA, path counting, widest paths) to `013-shortest_path_advanced.hpp`, k shortest walks and simple paths to `032-kshortestwalks.hpp` and `059-kshortestsimplepaths.hpp`, implicit graphs to `043-implicit_graph.hpp` and temporal paths to `055-temporal_graph.hpp`.

### Weight Domain

Every weighted algorithm uses exact signed-integer weights from the full `lng` range and `lll` accumulated distances. Status fields distinguish absent, finite and unbounded answers without reserving a numeric weight. Fractional and custom-weight instantiations of the archived notebook templates are outside this integer API.

### Printing

Each `<<` (`03-cpp.md`, Printing) writes the record's fields in declaration order, one line per scalar or list, an empty list an empty line, and a nested record as its own `<<` does; `reachable` and `negative` print as 0 and 1. Each `debugView` hook records the fields by name, a nested record as itself. Both cost O(1) plus the length of the lists.

### PathWitness and ShortestPathResult

`PathWitness.exists` distinguishes an absent path from a source's zero-edge path, whose `vertices` holds that one source. `ShortestPathResult(n, sources)` asserts in-range sources and marks them reachable at distance 0. `dist[v]` is meaningful only when `finite(v)`. `reachable` includes negative-infinite vertices, and `negative` marks exactly those. Parents of finite vertices lead to a source, whose parent is `-1`. `negative_cycle` is one reachable negative directed arc-cycle; an undirected negative edge can contribute both of its reciprocal arcs. `path(g, v)` returns an existence flag and the oriented vertex and arc sequence; it needs the unchanged graph that produced the result, which it uses only in an assert (`[[maybe_unused]]`). `relax(e, a, longest)` is the public relaxation step: it asserts in-range endpoints, a reachable `e.from` and `a >= 0`, and needs a representable candidate sum. The algorithms use the unchecked `shortest_path_detail::relax` after validating their input once at entry.

Sources start at distance zero, duplicate sources are ignored, and an empty source set reaches nothing. Signed DAG and Bellman–Ford paths may improve a source through another source. Among several shortest paths the parent kept is unspecified (it follows each algorithm's scan order), and so is the first vertex of `negative_cycle` (user decision 2026-11-15).

### bfsShortestPaths, zeroOneBfs, dijkstra and dijkstraDense

`bfsShortestPaths` ignores weights, counts arcs, and has the `bfs` tie order. `zeroOneBfs` requires every weight to be 0 or one common c > 0, inferred from the first nonzero arc (any positive `lng`); under `NDEBUG` any other weight returns the sources-only result at once. Its deque holds stale entries, so its workspace is O(n + m). `dijkstra` is a lazy binary heap and requires every arc weight nonnegative, including arcs outside the reached component; a negative weight fails the entry assert, and under `NDEBUG` returns the sources-only result at once rather than looping on a negative cycle. `dijkstraDense` is the O(n^2) array scan over a minimum `DenseGraph` view and requires every source-graph weight nonnegative, even for discarded parallel arcs; its cost excludes the O(n^2 + m) view construction. One source is the list `{s}`.

`dijkstra` runs `shortest_path_detail::dijkstra<false>` after its entry check, and `egoGraphWeighted` runs `dijkstra<true>`. The engine settles vertices in nondecreasing distance. Only the bounded form stops once the heap's minimum exceeds its limit, records the settled vertices and returns false at the first negative arc it scans, so `dijkstra` pays for none of that (counter A/B in Commands and Results).

Correctness and cost: with weights {0, c} every queued distance is d or d + c for the front distance d, exactly as {0, 1} scaled by c, so the deque processes nondecreasing distances, and stale entries avoid rescanning improved candidates. The dense view keeps the best parallel edge with its original arc ID. Sparse heap time is O(k + (n+m) log(n+m+1)) and workspace O(n+m), with m the arc count and k the source count. Dense time is O(n² + m + k) beyond view construction. BFS and 0-1 BFS are linear in n + m + k.

### DagPathResult, dagShortestPaths and dagLongestPathsFrom

Directed graphs with arbitrary signed weights. `dagLongestPathsFrom` maximizes where `dagShortestPaths` minimizes; both call `shortest_path_detail::dagPaths` with the order as a flag. A cyclic graph returns `acyclic = false`, a result that reaches nothing, and a directed cycle witness. Relaxation follows a topological order, and topological induction establishes the minimum or maximum over all source paths.

### DagLongestPathResult and dagLongestPath

`dagLongestPath(g)` is the maximum-weight path of a DAG over every start, a single vertex counting as a path of weight 0 (NetworkX `dag_longest_path`). It calls `dagLongestPathsFrom` seeded at every vertex and takes the first maximum distance, so the path ends at the smallest vertex reaching `length` (NetworkX breaks ties by its topological order instead); `path` is that vertex's parent chain, starting at a vertex no arc improved. A cyclic graph gives `acyclic = false`, a directed cycle witness, `length = 0` and an absent path; an empty graph gives `acyclic = true`, `length = 0` and an absent path.

### VoronoiResult and voronoiCells

`voronoiCells(g, centers)` requires every weight nonnegative (under `NDEBUG` another weight returns the centers-only result at once). `paths` holds the multi-source distances from the centers, and `center[v]` is the smallest center at minimum distance from v, or `-1` when no center reaches v; directed graphs give outward cells (distance from the center). Duplicate centers are ignored, and an empty list reaches nothing. A center at distance 0 from a smaller center joins that center's cell, which keeps every cell a subtree of the parent forest: `center[parent[v]] == center[v]` for every reached non-center vertex. NetworkX `voronoi_cells` keeps each center in its own cell; this library's rule is kept by user decision 2026-11-15.

Correctness: the heap orders (distance, center) pairs lexicographically. Adding a nonnegative weight keeps that order and never decreases a pair, so Dijkstra's argument applies to the pairs, and each vertex settles at its minimum distance, then the smallest center reaching it at that distance. A popped entry is skipped unless both fields match the vertex's current pair. O(k + (n + m) log(n + m + 1)) time, O(n + m) workspace.

### egoGraphWeighted

`egoGraphWeighted(g, center, radius)` returns `inducedSubgraph(g, vs)` for the vertices `vs` within weighted distance `radius` (inclusive) of `center` along out-arcs, in nondecreasing distance with `center` first (NetworkX `ego_graph` with `distance`). It asserts `radius >= 0` and an in-range center. Every weight must be nonnegative, but only the arcs it scans are checked, so the cost stays local: a negative arc leaving a vertex outside the ball goes unnoticed and can make the result differ from the true distances (0→1 of weight 5 and 1→2 of weight −1 with radius 4 return {0}, although vertex 2 is at distance 4). A negative scanned arc fails the assert, and under `NDEBUG` returns the subgraph on `center` alone. The bounded engine stops when the heap minimum exceeds the radius, so the cost is O(n + d * log(d + 1)) for the d arcs scanned from the ball, plus the O(n) result allocation, as for `egoGraph` in row 02.

### CriticalPathResult and criticalPath

`criticalPath(g)` treats a directed graph as an activity-on-arc (AOE) network with signed integer durations (OI Wiki 关键路径). Over one topological order, `earliest[v]` is the maximum weight of a path into v from an in-degree 0 vertex (0 at those vertices); `length` is the maximum `earliest` over out-degree 0 vertices (0 for an empty graph); `latest[v]` is `length` minus the maximum weight of a path from v to an out-degree 0 vertex (`length` at those vertices). Arc a from u to v is critical when its slack `latest[v] - w - earliest[u]` is 0; `critical` lists those arc IDs in increasing order. Several sources and sinks are allowed: every source starts at 0 and every sink must finish by `length`, the AOE rule with one virtual source and sink. It holds for negative durations too, where an inner vertex may have `earliest` above `length`. A cyclic graph gives `acyclic = false`, a directed cycle witness and empty vectors.

Correctness: forward relaxation in topological order computes the maxima into each vertex and backward minimization the latest times; `latest[v] >= earliest[v]` by induction from the sinks, so every slack is nonnegative. With nonnegative durations the critical arcs are exactly those on some source-to-sink path of weight `length`. O(n + m) time and memory.

### shortestPaths

`shortestPaths(g, sources)` scans the weights once and calls `bellmanFord` when any weight is negative, `zeroOneBfs` when every weight is 0 or one common c > 0, and `dijkstra` otherwise (hitonanode `shortest_path::solve` without its Dial and dense branches, [notes](00-notes.md#row-notes)). Its result is that call's, field for field, and its cost is that call's plus O(m).

### bellmanFord and findNegativeCycle

`bellmanFord(g, sources)` runs at most n in-place passes over all arcs. An improvement in pass n seeds negative-infinity propagation along every reachable arc. In-place distances sum at most n * m `lng` weights; with `int`-bounded n and m their magnitude is below 2^125, so `lll` is exact. `findNegativeCycle(g)` seeds every vertex and returns a negative directed arc-cycle anywhere in `g`, including outside any single source's reach, or an empty witness.

Correctness: an improvement in pass n is reachable from a negative cycle, and every vertex reachable from such a vertex is marked negative-infinite. Stepping n predecessors from the last changed vertex reaches a negative cycle, recovered with its original arc orientation; an undirected negative edge legitimately supplies both reciprocal arcs of one logical edge. Strict relaxations keep finite parent chains free of spurious zero-weight cycles.

### Lite Forms

`005-shortest_path_lite.hpp` (`03-cpp.md`, Lite Forms) holds seven forms over adjacency lists `g` of pairs `(to, w)`, `to` in `[0, n)` and `w` any `lng` unless said otherwise (`00-notes.md`, Lite Forms). Distances are `lll`, as in the header, so no path sum overflows and the domain is the header's. The lists hold no arc IDs: `parent_arc` is left out, a path or a cycle is its list of vertices, and a critical arc is its pair `(u, v)`. Grab prints, printing not counted:

- `shortestPathsLite` 78 lines: the header's dispatch, with `bellmanFordLite`, `zeroOneBfsLite` and `dijkstraLite` (43, 33 and 32 lines alone), each the header's algorithm in the header's bound. `zeroOneBfsLite` and `dijkstraLite` settle each vertex once and never relax into a settled one: on the domain that skips only relaxations that would fail, and with a weight below it (the forms check none) both still end and the parents stay a forest, so `path` ends too. Bellman–Ford scans the arcs vertex by vertex, over the vertices with a nonempty list only, not by arc ID, so among several shortest paths it may keep another parent than the header, and it may find another negative cycle; the other two keep the header's parents.
- `findNegativeCycleLite` 49 lines: `bellmanFordLite` from every vertex, returning the closed vertex list, empty when there is no negative cycle.
- `dagShortestPathsLite` and `dagLongestPathsFromLite` 49 lines each, through `dagPathsLite`: `DagPathResultLite` (`acyclic`, `paths`) with the header's distances and parents.
- `dagLongestPathLite` 68 lines: `acyclic`, `length` and the header's `path` as vertices, empty where the header's is absent.
- `egoGraphWeightedLite` 20 lines: `{vertex, graph}`, the header's ball in its order and the lists of the induced subgraph over positions in `vertex`, without the `edge` IDs. It checks no weight and takes nonnegative ones only.
- `criticalPathLite` 40 lines: `acyclic`, `length`, `earliest`, `latest` as in the header and `critical` as pairs `(u, v)` by increasing `u`, then in list order.

`ShortestPathResultLite` keeps `finite`, `relax(u, v, w, longest)` and `path(v)`. The DAG forms leave out the header's cycle witness, which `topologicalSortLite` (`003-toposort_lite.hpp`) gives on the unweighted lists. `bfsShortestPaths`, `dijkstraDense` and `voronoiCells` have no form: grab prints each within 88 lines from the header. Kept assertions, each keeping an index in bounds: the sources, the vertex of `finite` and `path`, both ends of every relaxed arc, the heads `dagOrderLite` counts, the center and the heads `egoGraphWeightedLite` scans. Dropped: the weight checks and the radius check.

### Legacy Mapping

- `Dijkstra(n).runDijkstra(sources, adj)` (vertices `[0, n]`) → `dijkstra(Graph::fromAdjacency(adj, true), sources)` and `dis[u] = reachable[u] ? dist[u] : INF64`. `adj` must hold exactly `n + 1` lists, because lists past `n + 1` become vertices: resize it first. `is_proc` is `reachable`; every call returns a fresh result, so nothing needs a reset; distances have no `INF64` bound. `runGraph(sources, g)` → `dijkstra(g, sources)`.
- `dagLongestPaths(g, sources)` and `dagShortestPaths(g, sources, true)` (flag removed by GR02, user decision 2026-11-14) → `dagLongestPathsFrom(g, sources)`; `dagLongestPaths(g, s)` → `dagLongestPathsFrom(g, {s})`.
- `bellman_ford(src)` and `has_negative_cycle()` (`OLD/Team Notebook/src/graph/old_bellman-ford.cpp`) → `bellmanFord(g, {src})` and its `negative_cycle` witness.
- The single-source overloads `bfsShortestPaths(g, s)`, `zeroOneBfs(g, s)`, `dijkstra(g, s)`, `dijkstraDense(g, s)`, `dagShortestPaths(g, s)` and `bellmanFord(g, s)` → the same call with `{s}`.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `zeroOneBfs`
  - Guard, `if (!ok) { return out; }`: under `NDEBUG` a weight outside {0, c} returns the sources-only result, where a negative cycle would loop.
  - Guard, `if (d != out.dist[u]) { continue; }`: skips a stale deque entry, whose rescan could improve nothing; it saves time only.
- `shortest_path_detail::dijkstra`
  - Guard, `if constexpr (bounded) { order.push_back(u); }`: keeps the order bookkeeping out of `dijkstra`, which discards it.
  - Guard, `if constexpr (bounded) { if (e.w < 0) { return false; }}`: keeps the weight check out of `dijkstra`, which has checked every weight at entry.
- `dijkstra`
  - Guard, `if (ok) { shortest_path_detail::dijkstra<false>(g, out, 0, order); }`: under `NDEBUG` a negative weight returns the sources-only result, where a negative cycle would loop.
- `voronoiCells`
  - Guard, `if (!ok) { return res; }`: as in `dijkstra`, with the centers-only result.
- `egoGraphWeighted`
  - Guard, `return inducedSubgraph(g, ok ? order : vector<int>{center});`: under `NDEBUG` a negative scanned arc returns the subgraph on `center` alone, not one on a partial ball.
- `bellmanFord`
  - Guard, `if (i == g.n - 1 && !out.negative[e.to]) {`: a vertex improved again in the last pass enters `ready` once, so that the propagation scans its arcs once.
- `zeroOneBfsLite`
  - Guard, `if (done[u]) { continue; }`: skips a second deque entry of a settled vertex, whose rescan could improve nothing; it saves time only.
- `bellmanFordLite`
  - Guard, `if (i == n - 1 && !out.negative[v]) {`: as in `bellmanFord`.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/005-shortest_path_tester.py` uses the shared contest runner: optimized `-O2 -DNDEBUG`, checked `-g -D_GLIBCXX_DEBUG` (`-O0` in quick, `-O1` in full and stress), and `-O1` ASan/UBSan in full and stress. Full runs 4,096 signed three-vertex digraphs × all eight source subsets, 1,000 random multigraphs, 1,000 signed DAGs and 1,000 random {0, c} multigraphs. Quick uses two-vertex exhaustive graphs, 100 of each random family and 2,000-vertex chains; stress adds 19,683 looped signed digraphs, 5,000 of each random family and 300,000-vertex chains. Every check runs on `Graph` for every graph, and on `CsrGraph` (except `dijkstraDense`, which has no CSR form) for every random and fixture graph and for the exhaustive graphs whose code is a multiple of 97 (101 in stress), about 1 in 100.

| Operation | Test | Oracle |
|---|---|---|
| `PathWitness`, `ShortestPathResult: finite, path` | Oriented path witnesses on every case | Exact Floyd reachability and distances |
| `ShortestPathResult: relax` | Minimum by default, then maximum, an equal value refused in maximum mode, an arc into vertex 0 with a nonzero ID; its six probes | Expected values and assertion failures |
| `bfsShortestPaths`, `zeroOneBfs`, `dijkstra`, `dijkstraDense` | Every source subset; 100,000-vertex chains for `zeroOneBfs` and `dijkstra` (`bfsShortestPaths` and `dijkstraDense` run on the small and random graphs only) | Exact Floyd distances |
| `zeroOneBfs` ({0, c} weights) | Random directed and undirected {0, c} multigraphs, c in {1, 7, 10^18, 4·10^18, `LLONG_MAX`}; a {0, `LLONG_MAX`} chain past 2^63; two deque-order adversaries with K = 100,000 (2,000 in quick), on which a label-correcting order runs Θ(K^2) | Exact Floyd distances, path witnesses |
| `DagPathResult`, `dagShortestPaths`, `dagLongestPathsFrom` | 1,000 signed DAGs; cyclic inputs; a 100,000-vertex `lng` maximum chain | Floyd distances; independent simple-path maxima |
| `DagLongestPathResult`, `dagLongestPath` | Every DAG case, cyclic inputs, n = 0, a long chain | Enumerated path maxima from every start; smallest end vertex; witness weight |
| `bellmanFord` (negative reachability marks, exact `lll` totals) | Signed digraphs, full-range sums | Floyd reachability and distances, negative-cycle closure |
| `findNegativeCycle` | Oriented negative-cycle witnesses | Negative-cycle closure |
| `VoronoiResult`, `voronoiCells` | Every source list (empty, duplicates) and all vertices as centers; ties, a center 0 away from a smaller one; a long chain; two stale-label adversaries with k = 200,000 (500 in quick, 2,000 in the checked build of the other modes, whose debug heap checks every push) | Floyd multi-source distances; smallest nearest center; tight in-cell tree arcs; witnesses start at the cell's center |
| `egoGraphWeighted` | Every center with radius 0, each distance d and d − 1, 2^100 | Floyd membership; center first, nondecreasing distance; `inducedSubgraph` and brute-force induced edges |
| `CriticalPathResult`, `criticalPath` | Every directed case; a hand-checked textbook network, n = 0, isolated vertices, parallel arcs, negative durations, an n-arc chain | Path enumeration from in-degree 0 and to out-degree 0 vertices; cycle witnesses |
| `shortestPaths` (dispatch) | Signed, {0, c} and nonnegative graphs | Floyd with negative marks; field-for-field equality with the engine the weights select |
| `dijkstra` on `Graph::fromAdjacency` lists (the removed `Dijkstra` cases) | Weighted and unweighted lists, repeated and empty source lists, one vertex, distances beyond `INF64` | Floyd distances; expected values |
| `PathWitness`, `ShortestPathResult`, `VoronoiResult`, `DagPathResult`, `DagLongestPathResult`, `CriticalPathResult`: `<<` and `debugView` | `printing()`: the empty value and a reached and an unreached vertex of each, distances beyond 64 bits of both signs, a negative cycle, cyclic DAG results, and the hooks of the four Lite result structs | Literal expected text |
| Lite forms: `shortestPathsLite`, `bellmanFordLite`, `zeroOneBfsLite`, `dijkstraLite`, `ShortestPathResultLite::finite`, `relax`, `path`, `findNegativeCycleLite`, `dagShortestPathsLite`, `dagLongestPathsFromLite`, `dagLongestPathLite`, `egoGraphWeightedLite`, `criticalPathLite` | Every graph of `checkGraph` through the validators above (`checkLite`, `checkDispatch`, `checkEgo`, `checkCritical`, `checkDagLongest`); the long chains, both deque-order adversaries and, outside the checked build, the Voronoi hub | The oracles above, and identity with the header's distances, marks, parents (Bellman–Ford's apart), paths, ball and critical arcs |
| Lite forms outside their weight domain, and empty lists | `zeroOneBfsLite` and `dijkstraLite` on the negative cycle 0 -> 1 (-1), 1 -> 0 (0) end with a finite `path` (memory-safe, bounded by one scan per vertex); `bellmanFordLite` on 20,000 vertices, all but one without arcs, with a negative loop | Expected values |
| Preconditions | 41 assertion probes, 14 of them on the Lite forms (a source, a relaxed head, a relaxed tail, a DAG head, an ego center and an ego head at n and at −1, `finite` at n, `path` at −1), including `source-past`, `zero-one-smaller` ({3, 2}), `finite-past`, `relax-to-past`, `path-small-graph`, `path-large-graph`, `relax-from-end`, `relax-from-past`, `zero-one` ({2, 3}), `zero-one-negative`, `voronoi-negative`, `voronoi-center`, `ego-negative-radius`, `ego-center`, `ego-negative`, `critical-undirected`, `dag-longest-undirected` | Expected assertion failure |
| Default-constructed `DagPathResult`, `DagLongestPathResult`, `CriticalPathResult` | One fixture | `acyclic` false, `length` 0 |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 3,653 tokens identical. Printing: `<<` and hooks of the result records, with the printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `005-shortest_path_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed the Lite forms: `bellmanFordLite` loops only over vertices with arcs, `zeroOneBfsLite` and `dijkstraLite` never relax into a settled vertex, so the parent links stay a forest even past a forbidden weight, and `relax` asserts both ends; tests of the list order, of weights below the domain and of empty lists; and smaller quick sizes for the Voronoi adversaries.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `005-shortest_path full g++` | PASS, 3 configurations, 17,509,218 to 18,499,219 checks per configuration, 41 assertion probes; `MEMORY peak=1428MB` |
| `005-shortest_path full g++-14` | PASS, the same counts, `MEMORY peak=1503MB` |
| `005-shortest_path stress` | PASS, 3 configurations, 45,290,278 to 46,280,279 checks per configuration, `MEMORY peak=1113MB` |
| `005-shortest_path coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/005-shortest_path_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/005-shortest_path_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/005-shortest_path_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): the `<<` of its five result types is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=919MB`) and g++-14 (`1535MB`) and in one stress round (`1026MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `5221700879d2`; `05-testing.md`, Coverage), the stage `005-shortest_path coverage` of the run above:

Coverage run (2026-12-23, lite blob `aacd11830bc8`), the same stage, for `005-shortest_path_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/005-shortest_path_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 205 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 144 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/005-shortest_path_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 105 branches, 20 with an outcome never taken; Lite: 90 branches, 8 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 30, 32, 35, 41, 71, 72, 92, 128, 152, 171, 174, 180 and 181, and in the Lite form 15, 17, 20, 48, 66, 115, 173 and 182; and the branches that need a weight outside the domain, each behind or beside an assertion: lines 91 and 93 (`zeroOneBfs`), 117 and 175 (`egoGraphWeighted`), 129 (`dijkstra`) and 153 (`voronoiCells`).

Counter A/B of `dijkstra` on 2026-11-15, the evidence for compiling the bounded bookkeeping out (`perf stat -e cycles:u,instructions:u -r 5`, `-O2 -DNDEBUG -falign-functions=64 -falign-loops=32`; 200,000 vertices, 10^6 random arcs, five sources, graph construction included): instructions 1.515 G before GR02, 1.549 G with the shared engine, 1.540 G with its bounded bookkeeping compiled out (adopted); cycles in three alternating rounds 4.78 / 4.62, 4.36 / 4.54, 4.20 / 4.25 G (master / adopted), within noise.

Machine code (2026-12-25, header blob `b6e01fc6c7a8`, base blob `5221700879d2`): identical against ed5217f1f54a, 3 builds, 1521 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `667b7d1aae35`, base blob `aacd11830bc8`): identical against ed5217f1f54a, 3 builds, 1521 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

The [driver](<../../96-Local Testing/04-Graphs/00-path_mst_benchmark.py>) compares sparse and dense Dijkstra (and Prim, recorded in `006-mst.md`) on chains, random sparse multigraphs, complete graphs, an adversarial complete graph and disconnected blocks of at most eight vertices, at sizes 24, 200 and 800. Weights are uniform in [0,10^6] with seed 20260927, except in the adversarial graph: chain arcs u to u + 1 weigh 1 and every other arc u-v (u < v) weighs 2n - 2u, so vertices settle in index order and each improves every later one (Θ(n^2) heap pushes for the sparse form). Five samples follow checked warmups, with repeated runs for smaller cases; all distances are compared. Allocation and result checking are included; input construction is excluded and dense-view setup is measured separately. Conditions, from the git-ignored `00-path_mst_benchmark.json` log that also holds memory accounting and every sample: 11th Gen Intel Core i9-11900H, GCC 16.2.1 20260810, `-std=gnu++20 -O2 -DNDEBUG -mno-avx2`; run 2026-11-15 beside other work, so absolute times are inflated while the ratios stand.

| 800-vertex workload | Dijkstra sparse/dense median ms | Dense setup ms |
|---|---|---|
| Chain | 0.047 / 1.480 | 0.499 |
| Random sparse | 0.429 / 3.400 | 0.626 |
| Complete | 23.539 / 23.898 | 9.896 |
| Adversarial complete | 107.936 / 21.554 | 9.553 |
| Disconnected blocks | 0.007 / 0.020 | 0.385 |

The adversarial row is the case the dense form exists for (`01-principles.md`, Priority: faster below a measured crossover). Dense setup can outweigh its traversal saving for a single call, so the choice stays explicit: no automatic density threshold, general superiority or timing gate is claimed.

```bash
python3 '96-Local Testing/04-Graphs/00-path_mst_benchmark.py'
```

## Sources

Retrieved and inspected on 2026-09-27; no source code was copied.

| Source | Inspected claims and use |
|---|---|
| [cp-algorithms, Bellman–Ford](https://cp-algorithms.com/graph/bellman_ford.html) | The nth-pass negative-cycle criterion, predecessor recovery, downstream unbounded vertices and all-zero initialization. |
| [KACTL, BellmanFord.h](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/BellmanFord.h) (Simon Lindholm, 2015-02-23; CC0) | Independent comparison of finite, unreachable and unbounded contracts and downstream propagation. Its specialized pass ordering is not adopted. |
| [Princeton Algorithms, §4.4 Shortest Paths](https://algs4.cs.princeton.edu/44sp/) | Nonnegative Dijkstra and signed DAG shortest and longest topological relaxation. |
| [cp-algorithms, 0-1 BFS](https://cp-algorithms.com/graph/01_bfs.html) | Deque ordering and zero/one front/back insertion. |

Legacy: the original `Dijkstra` in `OLD/algorithms.cpp:4488–4526` and its duplicate in `OLD/[1] algorithms.cpp` are preserved. Its n+1 indexing, multi-source runs and reset behaviour map to `dijkstra` on `Graph::fromAdjacency` input (Legacy Mapping); the graph APIs are zero-based. The notebook's global negative-cycle detector is covered by `findNegativeCycle`.

The GR02 sweep (2026-11-14) sources are in [00-sources.md](00-sources.md#fetched-2026-11-14-gr02); omitted candidates are in [00-notes.md](00-notes.md#gr02-2026-11-14), and the copied-code reasons in its [Row Notes](00-notes.md#row-notes).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 0-1 BFS, 0-c BFS, single-source shortest paths, DAG shortest path, DAG longest path, dag_longest_path, graph Voronoi diagram, voronoi_cells, nearest facility, weighted ego graph, ego_graph distance, critical path method, CPM, AOE network, activity on edge, shortest_path solve; DAG 上的 DP, 最短路, 有向无环图, 单源最短路, 负环, 迪杰斯特拉, 贝尔曼福特, 双端队列广搜, 最长路, 最短路径, 戴克斯特拉, 关键路径, AOE 网, 关键活动, 最早开始时间, 最迟开始时间.

## History

- 2026-09-27: original GR02, full suite (seed 20260927) and benchmark passed on g++ 16 with integration and 61 package probes; stress not run.
- 2026-10-07: re-audit, 4 findings fixed (brace rule, complexity line placement, unchecked inner-loop `relax`, overload complexity lines) and `[[maybe_unused]]` on `path`; full suite passed on g++ and g++-14, stress passed; independent review: findings 1–3, 5 and 7–14 confirmed fixed, no correctness defect.
- 2026-10-12: prune, removed the legacy `Dijkstra` adapter, `dagLongestPaths` and six single-source overloads (cases moved to `dijkstra` on `Graph::fromAdjacency` input, `dagShortestPaths(g, sources, true)` and `{s}`); full suite passed on g++ and g++-14, stress passed; independent review: no correctness defect.
- 2026-11-03: GR04 cross-package fix (ratified by the maintainer at `/merge-pr 4`, 2026-11-08): `dijkstra` and `zeroOneBfs` return the sources-only result under `NDEBUG` on an out-of-domain weight instead of looping; 05 suite rerun passed.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 added the search aliases; no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-14: GR02, `zeroOneBfs` widened to {0, c} weights; added `voronoiCells`, `egoGraphWeighted`, `criticalPath`, `dagLongestPath` and the `shortestPaths` dispatcher (user decision 2026-11-14); `dagShortestPaths(g, s, true)` became `dagLongestPathsFrom` (flag ruling); `dijkstra` shares a bounded engine with `egoGraphWeighted`; full suite passed on g++ and g++-14, stress passed, extraction passed.
- 2026-11-15: GR02 review fixes: `criticalPath` takes `length` over out-degree 0 vertices (the virtual-sink rule, which differs from the maximum `earliest` once a duration is negative); `DagPathResult` and `DagLongestPathResult` fields initialised; the out-of-domain negative-arc `egoGraphWeighted` fixture removed; CSR sampling stated.
- 2026-11-15: /finish GR02: `dijkstra` runs the engine's unbounded form, compiling out the radius bookkeeping (counter A/B); `findNegativeCycle` runs on every graph; two 0-1 BFS deque-order and two Voronoi stale-label adversaries, the `finite-past`, `relax-to-past` and `zero-one-smaller` probes and an equal-value `relax` check added; the benchmark gained an adversarial complete graph; user decisions recorded (tie parents and cycle start unspecified, the `relax` flag kept, the smallest-center Voronoi rule).
- 2026-11-27: GR02 limits recheck (experiment none): the ownership boundaries moved from Limits and Handoffs to Contracts (Scope), leaving no open limit; no code or test change.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: `<<` unconstrained; full suite passed on g++ and g++-14, stress passed, with the coverage run.
