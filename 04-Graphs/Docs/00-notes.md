# 04 Graphs — Notes

These notes hold the rules that the graph headers share, such as how vertices and edges are numbered. They say which folder owns a task that could stand in several. They also say what was left out and why. Read them before you write a header here or propose an operation.

The operations are on the [folder's page](../00-index.md). What was tested for a header stands in its own document in this folder, such as [001-graph.md](001-graph.md). These notes leave out the first zero of a header's number: `12` is the header whose name starts with `012`.

## Shared Contracts

- **Statement of an API:** Every graph API states n, 0-based vertices, directedness, edge identity (edge ID and arc ID with reverse arc), self-loops, parallel edges, disconnected cases, weight/capacity type and overflow policy. Weights are full-range signed `lng`; path and forest totals and flow values that can exceed 64 bits use `lll`.
- **Witnesses:** Return witnesses (paths, cuts, matchings, cycles, certificates) wherever they cost no more than the objective.
- **Weights:** Nonnegative, arbitrary signed and time-dependent weights are different domains. Dijkstra variants reject or forbid negative arcs; Bellman–Ford, DAG and Floyd–Warshall variants mark negative-infinite vertices explicitly.
- **Capacity and Cost:** They are separate quantities; residual mutation rules are documented per flow engine.
- **Heuristic Engines:** they (SPFA, D'Esopo–Pape, Howard, k-pop Dijkstra) carry their worst-case bound in the contract and are never advertised as generally faster.
- **Exponential Engines:** exact engines (clique, coloring, Hamiltonian, treewidth, feedback sets, isomorphism canonical forms, linear extensions) state their size limit and failure mode.

### Rows 01–06 (GR01 and GR02)

These hold for `001-graph.hpp` to `006-mst.hpp`.

- **Input:** every algorithm accepts `Graph` or `CsrGraph` unless it names `DenseGraph`. Vertices are `[0, n)`, logical edges `[0, m)` and arcs `[0, arcs.size())`, and every count fits `int`.
- **Results:** they hold arc and edge indices into the input graph, so they stay meaningful only while that graph's arc numbering and content are unchanged; result arrays themselves own their storage. Unvisited result fields are `-1`.
- **Public Storage:** that of graphs and results is inspectable but must not be edited behind an algorithm's invariants.
- **Violated Preconditions:** they (such as an out-of-range vertex, wrong directedness and negative weights for Dijkstra) are assertions; a valid input with no answer returns a status field or an empty witness (`03-cpp.md`, API Contracts).
- **Complexity Comments:** they use `m` for the arc count where it differs from the edge count only by a factor of two.

## Lite Forms

Every graph Lite form (`03-cpp.md`, Lite Forms; user decision 2026-12-19) takes 0-based adjacency lists: `vector<vector<int>>` without weights, `vector<vector<pair<int, lng>>>` with entries `(to, w)` with them. An undirected graph lists each edge in both lists. No form takes `Graph`, `CsrGraph` or `GraphLite`; without edge IDs, a form returns vertices where its header returns arc or edge IDs. `GraphLite` (`001-graph_lite.hpp`) stands alone: the edge list with IDs and the adjacency of `(to, edge id)` pairs, for solutions that need edge IDs.

## Ownership Boundaries

| Folder | What It Owns | What Stays Here |
|---|---|---|
| Data Structures | DSU (01, 09 rollback, 29 weighted), link-cut trees (37), Euler-tour trees (38), top trees (39), radix heaps (31), persistent leftist heaps (48), PQ-trees (56), matroid oracles (46) and Mo's algorithm including Mo on trees (`023-range_query_offline.hpp`, `TreeMo`) | `004-dsu.hpp` and `051-lct.hpp`, adapters keyed by graph vertices and edge IDs |
| Mathematics | determinants and the matrix-tree counts (23: spanning trees, arborescences, rooted forests and BEST Eulerian circuits, user decision 2026-11-08; so Euler-trail counting too), permanent/Pfaffian/hafnian (48), convolution (13), polynomial and generating-function kernels (14, 40) and linear algebra (16). Labeled graph-class counts by vertex count (connected, biconnected, DAG, Eulerian, forest, strong digraph, tree, unicyclic) are its generating-function work, not graph rows | `053-graph_counting.hpp`, which adapts graphs to the kernels other than the matrix-tree counts; `016-centroiddecomposition.hpp`, which uses Mathematics convolution for the all-distance histogram |
| Miscellaneous | small-to-large/DSU-on-tree merging (`015-smalltolarge.hpp`), generic Floyd/Brent cycle finding (`014-cyclefinding.hpp`), exchange-rule scheduling (39) and subset DP scaffolding (32) | `014-tree_algorithms.hpp`, which supplies Euler-tour layouts to Miscellaneous 15 and does not duplicate its container merging |
| Geometry | Manhattan MST (`021-manhattan_geometry.hpp`), geometric graph construction (`022-geometricmst.hpp`), geometric arrangements and point location | `029-planar_graph.hpp`, which works on a given combinatorial embedding, and whose `fromDrawing` builds one from a straight-line drawing (cp-algorithms faces, decided 2026-10-28) without resolving nested components |

### Separate Rows

- **Pairs Kept Apart:** walks versus simple paths (`32` vs `59`), cardinality versus weighted general matching (`22` vs `64`), given planar embedding versus recognition (`29` vs `62`), offline versus online fully dynamic connectivity (`26` vs `63`), fundamental versus minimum cycle basis (`28` vs backlog row `72`), and edge connectivity versus vertex triconnectivity (`74` vs `61`) are separate rows.
- **Updates and Queries:** incremental SCC, dynamic connectivity and bridge maintenance, block-cut and bridge-tree queries, tree/HLD aggregates and postman augmentation belong to rows 70, 26, 27, 15 and 69.

### Flows

- **Bounded Flows:** `030-flow_with_demands.hpp` owns lower/upper-bound and vertex-supply reductions and their reconstruction. Its costed-network adapter starts negative-cost edges saturated, so its backend sees nonnegative costs only. That keeps `020-min_cost_flow.hpp` (successive shortest paths, no negative cycles; [020-min_cost_flow.md](020-min_cost_flow.md)) inside its domain, at a cost pseudo-polynomial in the total positive excess after the reversal ([030-flow_with_demands.md](030-flow_with_demands.md)).
- **Signed-Cost Circulation:** Polynomial engines for general signed-cost circulation belong to `065-costscalingflow.hpp` and `066-networksimplex.hpp`, and `065` also owns min-cost b-flow with supplies and demands. These backends may use the bounded-flow model, so the model must not depend on them.
- **Degree Realization:** `039-graphicalsequence.hpp` `directedDegreeRealization` is a flow reduction: paired out-/in-degree copies, admissible-arc capacities and a saturating flow. Its contract must state the loop and parallel-edge restrictions.

### Trees

- **Ancestors:** `007-lca.hpp` owns static LCA, k-th ancestor by binary lifting, path jumps and rerooted LCA. `085-levelancestor.hpp` owns O(1) level ancestor (ladder decomposition) and offline batched level-ancestor queries.
- **Tree Algorithms:** `014-tree_algorithms.hpp` owns diameter/center/centroid, static Euler tours, reroot and subtree DP, size-bounded subtree merge DP, virtual trees and Prüfer codes. `015-hld.hpp` owns path/subtree folds and actions; `016-centroiddecomposition.hpp` owns contour queries; `084-dynamictreedp.hpp` owns point-update tree DP through static top trees, including dynamic diameter under weight updates.
- **Successor Graphs:** `011-functionalgraph.hpp` owns directed successor graphs. Undirected unicyclic (namori/pseudoforest) decomposition belongs to `041-cactusgraph.hpp`.
- **Tree Orderings:** `079-tree_ordering.hpp` stays in Graphs: its objectives are defined on rooted trees and its engines are DSU/heap merges over tree structure.

## Row Notes

- **`001-graph.hpp`:**
  - `lineGraph`, `inducedSubgraph`, `contract` and `simplify` belong here because they are representation utilities.
  - Copied code (`03-cpp.md`, One API per Operation): `graphPower` keeps its own bounded BFS instead of calling `bfs`, for the reason given for `egoGraph` (row 02).
- **`002-traversal.hpp`:** Copied code (`03-cpp.md`, One API per Operation): `egoGraph` runs its own radius-bounded BFS instead of calling `bfs`, so that it costs O(n + d) for the degree sum `d` of the ball rather than a scan of the whole component.
- **`004-dsu.hpp`:** It stays: it is a verified adapter with a real operation (`graphComponents`), not a bare re-export.
- **`005-shortest_path.hpp`:**
  - `shortestPaths` dispatches to `bellmanFord`, `zeroOneBfs` or `dijkstra` only: Dial belongs to row 13, which includes row 05, and the recorded benchmark ([005-shortest_path.md](005-shortest_path.md#benchmarks)) found no density threshold for `dijkstraDense`.
  - Copied code (`03-cpp.md`, One API per Operation): `voronoiCells` runs its own Dijkstra over (distance, center) keys, since `dijkstra` breaks distance ties by settle order and cannot give the smallest nearest center.
  - `dijkstra` and `egoGraphWeighted` share `shortest_path_detail::dijkstra`, whose bounded form stops at the radius, so the ball costs O(n + d * log(d + 1)) rather than a whole Dijkstra.
  - Copied code (`03-cpp.md`, One API per Operation): `criticalPath` repeats the forward relaxation of `dagLongestPathsFrom` because its backward pass needs the same topological order: composing would sort twice and build parent arrays and a `PathWitness`-ready result it never reads.
- **`006-mst.hpp`:** Maximum-weight spanning forests are separate engines of this row because negating full-range `lng` weights overflows.
- **`007-lca.hpp`:**
  - GR03 measured the queries of `SparseTableLCA` faster than `EulerLCA`'s, with a crossover below which `EulerLCA` wins on setup ([007-lca.md](007-lca.md#benchmarks)).
  - Copied code (`03-cpp.md`, One API per Operation): `SparseTableLCA` uses the verified `SparseTable` with a one-line `lca_detail::MinInt` monoid instead of `Min<int>` from `000-monoids.hpp`, whose package DS05 was open on 2026-11-15.
- **`008-scc.hpp`:** Copied code (`03-cpp.md`, One API per Operation): `maximumWeightWalk` runs its longest-path pass over `condensationDag` in component-ID order instead of calling row 05 `dagLongestPath`: component IDs are already topological, and `Graph` arc weights (`lng`) cannot hold a component's summed vertex weight.
- **`009-bridges_articulation.hpp`:**
  - Copied code (`03-cpp.md`, One API per Operation): `localBridges` tests triangle membership itself (each edge scans its lower-degree endpoint) instead of calling row 35 `countTrianglesPerEdge`, whose package GR32 was not verified on 2026-11-15.
  - Copied code (`03-cpp.md`, One API per Operation): `localBridges` runs its own BFS and Dijkstra instead of row 02 `bfs` or row 05 `dijkstra`: each search skips every arc of the pair it measures, stops at the far endpoint and resets only the entries it touched, which neither offers per call.
  - Copied code (`03-cpp.md`, One API per Operation): `BridgesStreaming::bridges` runs a bridge-only lowlink on its kept edges instead of calling `lowlink`, whose `Graph` copy and full result lift the peak at the LOJ #2788 bounds from 9 MB to 33 MB, over its 16 MiB ([009-bridges_articulation.md](009-bridges_articulation.md#bridgesstreaming)).
  - Copied code (`03-cpp.md`, One API per Operation): `mixedStrongOrientation` runs its own DFS instead of calling `lowlink`, which has no one-way edges.
  - Copied code (`03-cpp.md`, One API per Operation): `lowlink_detail::smallCut` contracts by capped maximum adjacency orders instead of calling a global minimum cut (rows 46 and 47): it stops at the first cut below its bound, excepts the cut around one vertex, and shares the order with the sparse certificate.
- **`011-functionalgraph.hpp`:** Functional successor updates are outside the static contract of this row.
- **`012-all_pairs_shortest_path.hpp`:**
  - The min-plus product stays in this row, beside Core Matrix `mulSemiring`.
  - `apspPath` became `AllPairsResult::path` (user decision 2026-11-09).
- **`013-shortest_path_advanced.hpp`:** Shortest-path counting, shortest-path DAG, widest/minimax paths and Goldberg negative-weight scaling were placed here rather than reopening the verified `005-shortest_path.hpp`.
- **`020-min_cost_flow.hpp`:** No catalog of the 2026-10-13 sweep had a convex-cost edge API, so `addConvexEdge` follows the row's piecewise-linear wording.
- **`029-planar_graph.hpp`:** `primalDualTraversal` became `treeCotree` (decided 2026-10-28).
- **`051-lct.hpp`:** `DynamicForest` wraps Data Structures 37 `LinkCutTree` with edge-ID keys and calls it; it is kept (`00-Guidelines/23-Sweep Ledgers/duplicates.md`, Kept by the Sweep).

## Testing

- **Brute Force:** Cross-check small graphs by brute force: shortest paths against Floyd–Warshall, MST against subset enumeration, lowlink against edge/vertex deletion, flow against cuts, matching against enumeration. Include disconnected graphs, loops and multiedges.
- **Legacy Conventions:** The excerpts may use template globals, 1-based indexing or ambiguous directed conventions; their replacements are tested on the canonical `Graph`/`CsrGraph` domain, and legacy input formats convert through `Graph::read`, `Graph::fromAdjacency` or `Graph::fromMatrix`.

## Legacy Obligations

- **Monolith:** `00-Guidelines/Ledgers/monolith-map.json` records the monolith source ranges and hashes of this folder's extracted rows (`00-Guidelines/History/2026-09-27-monolith-transfer.md`).
- **Archive Leads:** The `MinCostMaxFlow`/`MaxFlowMinCut` copies in `OLD/Team Notebook/src/algs.cpp`, `algsbetter.cpp` and `test.cpp` are mapped in `020-min_cost_flow.md`; the other archive leads are in `00-Guidelines/Ledgers/archive-map.json` and the rows' evidence documents. The TODO comments of `OLD/[1] algorithms.cpp` motivated rows `14` and `17`.

## Left Out

### Inventory Rewrite (2026-10-06)

What the inventory rewrite left out.

**Left Out:**

- **OI Wiki random walks on trees and graphs:** expectation computations belong to Mathematics probability.
- **maspypy annulus and tree walk generating functions and the characteristic polynomial of tree adjacency:** they are Mathematics generating-function and polynomial work.
- **hitonanode basepolyhedron and convex_sum:** submodular-function machinery beyond graph contracts; in the backlog since SUP38 (`00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions).
- **OGDF GraphReduction and planar SPQR variants:** embedding-aware SPQR is beyond the row 61 contract.
- **Koosaga LP simplex and bigint:** Mathematics 28.

### GR01 and GR02 Re-audit (2026-10-07)

The completeness sweep ([sources](00-sources.md#fetched-2026-10-07-gr01gr02-re-audit)). An item with the date 2026-11-08 was adopted by the omission sweep of that day.

**Added:**

- **`TopologicalResult: unique` and `KruskalReconstruction: leafRange`:** found by this sweep.
- **The chordless cycle witness (maspypy `find_cycle` with minimality) and the directed odd cycle (maspypy `find_odd_cycle`):** in row 68 as `findChordlessCycle` and `findOddCycle (directed)` (2026-11-08).
- **Congruence shortest path (OI Wiki 同余最短路):** in Mathematics row 03 as `residueShortestPath` (round robin, no Dijkstra) with `frobeniusNumber` and `countRepresentable` (2026-11-08).

**Left Out:**

- **Vertex path to edge path (maspypy `vs_to_es`):** every path witness here already returns arc IDs.
- **Fibonacci-heap or skew-heap Dijkstra and Prim (ei1333, Nyaan):** no practical gain over the binary heap in contest sizes.

### GR03 and GR26 Re-audit (2026-10-07)

The sweep of this day ([sources](00-sources.md#fetched-2026-10-07-gr03gr26-re-audit)). An item with the date 2026-11-08 was adopted by the omission sweep of that day.

**Added:**

- **`LCAFold: pathFold`, `pathIntersection`, the lexicographic `eulerianTrail` option, `LowlinkResult: cut_components`, `FunctionalGraph: jumpAll` and `FunctionalGraphFold: maxStep`:** found by this sweep.
- **Ancestor and path binary search by predicate (hitonanode `max_length`, maspypy `max_path`):** in row 15 as `maxPath` (2026-11-08).
- **DFS-order LCA (OI Wiki):** in row 07 as `SparseTableLCA` (2026-11-08).

**Left Out:**

- **Two-edge-connectivity augmentation and extended block-cut trees:** row 27 (block-cut and bridge trees).
- **Exporting the functional graph's reverse forest as a tree:** `successor`, `depth` and `tin`/`tout` already describe it.
- **`stepUntil` (smallest step where a monotone predicate becomes true):** `maxStep` of the negated predicate plus one.
- **Counting functional graphs (CSES 2415, Functional Graph Distribution):** combinatorics, owned by Mathematics `40` `functionalGraphCount`.

### GR07, GR10, and GR11 (2026-10-09)

The sweeps of this day ([sources](00-sources.md#fetched-2026-10-09-gr07gr10gr11)). The item with the date 2026-11-08 was adopted by the omission sweep of that day.

**Added:**

- **`addVar`, `setValue`, `addEquivalent` and the O(k) form of `addAtMostOne`:** row 18.
- **Dynamic `addEdge`/`eraseEdge`/`augment`:** row 21.
- **`kBestAssignments` and the unrestricted-size option with cost curve:** row 23.
- **The DAG dominator tree by LCA (OI Wiki):** in row 24 as `dominatorTreeDag` (online vertex appends in topological order; 2026-11-08).

**Left Out:**

- **Lexicographically smallest 2-SAT assignment:** needs O(n·m) incremental propagation; no catalog provides it.
- **Incremental 2-SAT, solution counting (#P-hard) and Horn-SAT (suisen):** they are different problems.
- **Rank-maximal matching (maspypy):** row 80 (`080-rankedmatching.hpp`).
- **Automatic bipartition overloads (hitonanode, maspypy):** run `bipartiteCheck` (row 02) and map the sides.
- **Maximum antichain, DAG path and chain covers:** row 31.
- **Bipartite edge colouring:** row 34.
- **Incremental row addition and dynamic Hungarian cost updates (hitonanode `augment`, OI Wiki):** the internal single-row `search` exists, but a public stateful solver with update semantics is not part of any contest catalog interface fetched; rerun `hungarian` or use `kBestAssignments`.
- **Multiple roots and edge dominators:** a super-source and edge subdivision.
- **Exposed semidominators (internal in Koosaga) and iterated dominance frontiers (SSA construction):** outside contest use.

### GR08 (2026-10-10)

The sweep of row 19 ([sources](00-sources.md#fetched-2026-10-10-gr08-max-flow)).

**Added:**

- **The reverse capacity of `addEdge`, `MaxFlow(Graph)`, `changeCapacity` (increase and decrease with repair), `minCutEdges` and `pathDecomposition`:** row 19.

**Left Out:**

- **Residual-graph export:** `g` is public and `edges()`/`edge` give every arc pair; a copied adjacency adds nothing.
- **Super source/sink and vertex capacities:** modelling reductions (one extra vertex with arcs; split v into v_in -> v_out carrying the vertex capacity). Row 45 owns vertex-disjoint path extraction.
- **MPM, ISAP and plain Ford–Fulkerson:** no better bound than Dinic or push-relabel; `flow(s, t, limit)` already costs O(F * (n + m)) for a small flow value F.
- **Floating-point capacities:** `MaxFlow` requires a signed integer `Cap`; scale to integers.
- **`limit` for push-relabel:** use `flow(s, t, limit)`.
- **ei1333 bipartite flow with edge erasure and lexicographic matching:** row 21.
- **Lower bounds:** row 30.
- **Gomory–Hu, global min cut, dynamic star min cut:** rows 46, 47, 76.

### GR09 (2026-10-13)

The sweep of row 20 ([sources](00-sources.md#fetched-2026-10-13-gr09-min-cost-flow)).

**Added:**

- **`potentials`, the `below` bound of `flow`/`slope` (min-cost flow of any amount at `below = 0`) and the DAG-order initialisation:** row 20.
- **`maxCostFlow`:** it joined row 20 under `missing:` (user decision 2026-11-22; source CF 884F).

**Left Out:**

- **Target flow with an infeasible status (ei1333, cp-algorithms):** `flow(s, t, k).first < k`.
- **Dense O(n^2) Dijkstra (OI Wiki footnote):** measured slower than the heap on every benchmarked workload, including a 300-vertex half-dense graph.
- **Primal–dual blocking flow on the zero-reduced-cost network (zkw style):** same worst case; one path per Dijkstra as ACL.
- **Changing an edge's capacity or cost after a flow:** no SSP catalog has it; rebuild, or cancel with row 65.
- **Convex costs given by a callable over a large capacity (capacity scaling, Ahuja–Magnanti–Orlin):** piecewise lists only here; capacity scaling was adopted on 2026-11-08 into row 65 as `minCostBFlow (capacity scaling)` and `capacityScalingMinCostFlow`.
- **Floating-point capacities or costs (legacy `old_mcmf.cpp`):** integers only; scale.
- **Multi-source/sink, supplies and negative cycles:** rows 30 and 65.
- **`minCostMaxFlow`, `bellmanFordPotentials` and `pathReconstruction`:** they left the row ([020-min_cost_flow.md](020-min_cost_flow.md#legacy-mapping)). They are `flow(s, t)`, a step inside `flow`, `slope` and `potentials`, and `MaxFlow::pathDecomposition`.

### GR06 (2026-10-16)

The sweeps of rows 16 and 17 ([sources](00-sources.md#fetched-2026-10-16-gr06)).

**Added:**

- **`NearestMarked: unmark`, `DistanceSum`, `ContourFold`, `ContourApply` and `countPathsWithin`:** row 16.
- **`allRootsClassification` and `rootedTreeIsomorphism`:** row 17.

**Left Out:**

- **Per-centroid callback (maspypy, hitonanode):** `tin`, `order` and `size` expose every component and its child blocks; a callback adds nothing.
- **Static contour sum (suisen `contour_sum`):** `ContourSum` without updates; prefix arrays change only the constant.
- **Rerooted (all-roots) Monte Carlo hash (maspypy, hitonanode, OI Wiki):** `allRootsClassification` is exact and linear within one tree; across trees, `unrootedTreeIsomorphism` maps the orbits.
- **Forest isomorphism and vertex-coloured trees:** no catalog API; join each forest's roots to a new vertex, and encode colours as leaf gadgets or compare ids per colour.
- **Path rolling hash on trees (maspypy `Rolling_Hash_on_Tree`) and unlabeled-tree enumeration and counts (maspypy):** Strings and Mathematics work, not tree isomorphism.
- **Weighted contours and contours on edges:** no catalog offers them.
- **The legacy recursive `par`/`sz` build:** it left row 16 ([016-centroiddecomposition.md](016-centroiddecomposition.md#legacy-mapping)).

### GR69, GR12, and GR28 (2026-10-18)

The sweeps of this day ([sources](00-sources.md#fetched-2026-10-18-gr69gr12gr28)).

**Added:**

- **The all-roots `DirectedMst`, `IncrementalBridgeConnectivity: find`, `componentSizeAfterRemovingVertex`/`Edge`, `mandatoryVertexCount`, `simplePathVertexCount` and `twoEdgeConnectivityAugmentation`:** found by these sweeps.
- **XOR paths of offline dynamic connectivity:** they joined row 026 as `OfflineDynamicConnectivityPotential` (user decision 2026-12-25).
- **Vertex-biconnectivity augmentation:** it joined row 45 as `vertexConnectivityAugmentation` (any k) once SCHRIJVER named it (omission sweep 2026-11-28).

**Left Out:**

- **Gabow–Galil–Spencer–Tarjan O(m + n log n):** Fibonacci heaps, no catalog implementation, no contest gain over O(m log m); unmeasured, follow-up on GR69.
- **Component counts per time of offline dynamic connectivity:** a `run` callback over `count()`.
- **Offline 2-edge-connectivity over time:** in no catalog.
- **OGDF `insertNode`, `repVertex` and an incremental `blockOf`:** SPQR maintenance internals; incremental block ids change under merges, so `sameBlock` is the stable query.
- **Set-of-terminals block queries (SDOI2018):** a row 14 virtual tree over `BlockCutTree::tree`.
- **Flow-based chain cover without closure (maspypy `dag_path_cover`):** the same result as `dagMinimumChainCover`; the closure-free antichain is `maximumWeightedAntichain` with unit weights.
- **Vertex-disjoint path cover of a digraph with cycles:** NP-hard.
- **Greene–Kleitman k-antichains of posets:** in no catalog.

### GR13 (2026-10-28)

The sweeps of rows 28 and 29 ([sources](00-sources.md#fetched-2026-10-28-gr13)). The user confirmed every omission below and the agent's design calls recorded in [028-cycle_basis.md](028-cycle_basis.md) and [029-planar_graph.md](029-planar_graph.md) (user decision 2026-10-28).

**Added:**

- **`XorWalk` and `CutSpaceHash`:** row 28.
- **`fromDrawing`, `outer`, `commonFace`, per-arc capacities and the flow witness of `planarMinCutDual`:** row 29.
- **maspypy's dynamic fundamental cut:** planned row 90 (package GR75; user decision 2026-10-28).
- **Lipton–Tarjan planar separators (OGDF):** row 89, now in the backlog (user decision 2026-10-28).
- **All-pairs planar min cut:** it joined row 46 as `gomoryHuTreePlanar` (user decision 2026-11-27).

**Left Out:**

- **Covering counts per forest edge:** sizes of `fundamentalCuts`; tree differences over the chords give them in O(n + m) without a dedicated API.
- **Integer (gcd) cycle values of signed walks:** no source.
- **Next/previous half-edge around a vertex or face, twins, left and right faces, bridges, face sizes and counts:** `next`, `prev`, `arcs[a].rev`, `face` and `faces`.
- **Embedding validity (NetworkX `check_structure`):** the constructor builds twins from the graph; planarity of the embedding is `genus[c] == 0` for every component.
- **Half-edge insertion and connecting components inside a face (NetworkX, Boost):** permute `g.adj` and rebuild.
- **OGDF embedding edits (split/join faces, subdivide, contract):** no contest use in any fetched catalog.
- **Itai–Shiloach planar flow:** no better bound than the dual shortest path.
- **Planar global min cut:** `dualGraph` with row 68 `weightedGirth`.

### GR27 (2026-10-28)

The sweep of row 30 ([sources](00-sources.md#fetched-2026-10-28-gr27)). The candidates left out stay out by user decision 2026-10-29.

**Added:**

- **The `value` and `cost` fields of `FlowWithDemandsResult` and the signed lower-bound domain (hitonanode `B_Flow`):** row 30.
- **`feasibleFlow` (ei1333 `can_flow(s, t)`) and the `stCut` and `potentials` witnesses:** row 30 (user decision 2026-10-29).

**Left Out:**

- **Lower-bounded s–t flow of a fixed value k:** an added edge `(t, s, k, k)`.
- **Minimum flow by binary search on the t→s capacity (cp-algorithms):** O(log U) max flows, dominated by the second residual max flow.
- **Builder structs with `add_edge(from, to, lo, hi)` (every catalog):** an argument shape; the free functions take the edge list.
- **Min-cost b-flow with a dual certificate (Library Checker `min_cost_b_flow`):** row 65.

### GR32 (2026-10-29)

The sweep of row 35 ([sources](00-sources.md#fetched-2026-10-29-gr32)) and the `/finish` audit. All items are user decisions of 2026-10-29, and those added are in row 35 unless they name another.

**Added:**

- **`countC4PerEdge` (Library Checker `counting_c4`), `countC3C4PerVertex` (maspypy pointwise counts), `countTrianglesPerEdge` (OI Wiki) and `triadicCensus` (NetworkX):** counts that a catalog has.
- **`countPathsP3P4P5`:** fixed as per-vertex counts.
- **`localClustering`, `directedClustering`, `localClusteringWeighted`, `directedClusteringWeighted`, `averageClustering`, `transitivity`, `squareClustering` and `generalizedDegree`:** NetworkX `cluster.py`.
- **`enumerateC4` and `enumerateK4`:** no catalog source; enumeration counterparts of the counts.
- **`enumerateTriangleEdges`:** beside `enumerateTriangles`, with the edge IDs of every combination of parallel copies (tko919 `EnumTriangle` passes edge indices).
- **`trussDecomposition` (NetworkX `k_truss`):** a planned operation of row 42 (package GR39).

**Left Out:**

- **Totals of the path counts (`sum / 2`) and other pointwise sums of the per-vertex and per-edge counts:** projections. The C4 total is kept as `countC4`.
- **NetworkX `all_triangles`:** the enumeration.
- **Enumerating cliques, counting all cliques and cycles over vertex subsets:** rows 49 and 53.
- **Elementary cycles and girth:** row 68.
- **Subgraph isomorphism:** row 54.
- **CF 985G:** problem-specific inclusion-exclusion.

### GR04 (2026-11-03)

The sweeps of rows 12 and 13 ([sources](00-sources.md#fetched-2026-11-03-gr04)).

**Added:**

- **`top2Dijkstra` (maspypy):** row 13.
- **suisen's O(n^3 / w) bitset closure:** behind `minimaxFloydWarshall`.

**Left Out:**

- **NetworkX `floyd_warshall_tree`:** same O(n^3) worst case; only its expected bound on random complete digraphs is better.
- **Fixed-length walk counts (cp-algorithms):** row 53 `countWalks`.
- **All-pairs Bellman–Ford (NetworkX):** not lighter, wider or more capable than `floydWarshall`, which takes the same negative weights.
- **The enumeration of all shortest paths (NetworkX):** a bounded enumeration over `shortestPathDag`.
- **Goldberg–Radzik (NetworkX) and the SLF, LLL, stack and heap SPFA variants (OI Wiki):** none is lighter, wider, measured faster or more capable than `spfa` (`01-principles.md`, Priority); `desopoPape` represents the deque heuristics.
- **Least or greatest arc count among shortest paths (CSES Investigation):** a DP over `shortestPathDag`.
- **Minimum-weight cycle by Floyd and Floyd transitive closure (OI Wiki):** rows 68 and 40.

### GR05 (2026-11-03)

The sweeps of rows 14 and 15 ([sources](00-sources.md#fetched-2026-11-03-gr05)). The candidates left out stay out by a contributor proposal (2026-11-04, `/finish GR05`). In the GR04 and GR05 records that means mattblferrer's call, on which the maintainer has not ruled (`/merge-pr 4`, 2026-11-09): it does not bind.

**Added:**

- **`BfsNumbering: levelRange, diskRanges` and `Rerooting: get(v, p)`:** row 14.
- **`maxPath`, `TreeMonoid: get, set` and `edgeVertex`:** row 15.

**Left Out:**

- **Invertible-merge rerooting (suisen):** the same O(n) bound and results; it only drops the prefix and suffix products.
- **HLD `jump` and median `meet(a, b, c)`:** row 07's (`LCA::jump`, `meet`; user decision 2026-11-15).
- **A weighted tree center inside an edge (maspypy `tree_center`):** `treeEccentricities` reports vertex centers; the point center is row 75 `absoluteCenter`.

### GR70 (2026-11-04)

The sweep of row 85 ([sources](00-sources.md#fetched-2026-11-04-gr70)) found no operation to add to row 85.

**Added:**

- **Macro-micro O(n) preprocessing (Bender–Farach-Colton):** filed as row 94 `LinearLevelAncestor`, package GR80, because the paper was not readable (user decision 2026-11-09); row 85 keeps jumps at long-path bottoms, O(n + l * log(n)).

**Left Out:**

- **Online leaf addition (Dietz):** no swept catalog ships it, so it is not a standard alternative under `01-principles.md`, Priority.
- **`query(v, d)` by target depth:** `query(v, dep[v] - d)`.

### Omission Sweep (2026-11-08)

Left out by the 2026-11-08 sweep (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): exact duplicates, second implementations and items another row owns. Handoff notes name where a candidate is implemented instead.

**Left Out:**

- **`PlusMinusOneRMQ` in row 07 (EI, CPA):** Data Structures row 54 keeps it public (`duplicates.md`, Recorded Decisions); `EulerLCA` will call it once that row lands (DS40) instead of keeping a copy of its own.
- **`kShortestWalksAll` (k-pop Dijkstra, every target) (OI):** the same k-pop Dijkstra as `kShortestWalksSimple`, which waits in the backlog (row 32) since SUP38 as the every-target form.
- **`optimalTopologicalOrder` (tree precedence) (TKO, LC, MAS):** another name for row 79 `rootedTreeMinimumInversionOrder` (an in-tree reduces to it by reversal); removed from row 79.
- **`Unicyclic: distance` (MAS):** implement through row 41 `CactusDecomposition: distance` (a unicyclic component is a cactus); row 41 says so.
- **Random graph generators `randomTree` (Prüfer), `randomBinaryTree`, `randomGraph` and the other maspypy and OGDF generators (MAS, OGDF):** they are test generators. `09-Contest Testing` plans seeded graph generators for when a task needs them (`09-Contest Testing/00-index.md`, Planned), so no Graphs row lists them.

### GR04, GR05, and GR70 Tree-DP Presets (2026-11-08)

The presets for tree DP that the catalogs ship ([sources](00-sources.md#fetched-2026-11-08-gr04gr05gr70-tree-dp-presets)).

**Added:**

- **`subtreeDepthSum` (maspypy):** the only shipped preset row 14 owns.

**Left Out:**

- **`subtreeHash` (maspypy):** row 17's.
- **The static `tree_path_composite_sum`:** row 84's `pathCompositeSum`.
- **Tour lengths:** they appear only in catalog tests or documentation, as a single `Rerooting` instance.

### SUP26 Re-review (2026-11-10)

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation, 2026-11-08), its legacy guard and what the user settled on 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). The items added below returned to rows; every other omission recorded here stands ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)). As the user settled on 2026-11-10, the GR13, GR27 and GR32 confirmations of 2026-10-28/29 yield to the 2026-11-08 adoption.

**Added:**

- **`001-graph.hpp`:** inDegrees; edgeId (u, v).
- **`002-traversal.hpp`:** classifyArcs (tree, back, forward, cross).
- **`003-toposort.hpp`:** topologicalSortLargest; topologicalGenerations (Kahn layers, Mirsky).
- **`005-shortest_path.hpp`:** zeroOneBfs ({0, c} weights); voronoiCells (centers).
- **`012-all_pairs_shortest_path.hpp`:** fixedLengthShortestPathAtMost; wienerIndex, hyperWienerIndex, schultzIndex, gutmanIndex; harmonicDiameter.
- **`013-shortest_path_advanced.hpp`:** onSomeShortestPath (s, t); shortestPathsAll (bounded); shortestPathArcExtremes.
- **`014-tree_algorithms.hpp`:** connectedSubtreeCounts; treeLinearExtensionCounts; treeEccentricities (vertex offsets); treeMaximumWeightIndependentSet.
- **`018-twosat.hpp`:** TwoSat::addNand.
- **`019-max_flow.hpp`:** MaxFlow::minCutFewestEdges.
- **`021-matching_bipartite.hpp`:** maximumMatchingLexicographic; konigVertexCoverLexicographic (order).
- **`023-assignment.hpp`:** bottleneckAssignment (threshold search over hopcroftKarp).
- **`024-dominatortree.hpp`:** DominatorTree::dominatedCount; postDominatorTree (g, exit).
- **`025-directedmst.hpp`:** kBestArborescences; maximumArborescence; DirectedMst::arborescenceAnyRoot.
- **`027-blockcuttree.hpp`:** BlockCutTree::mandatoryVertexCount (vertex set).
- **`028-cycle_basis.hpp`:** CycleBasis::inCycleSpace, CycleBasis::cycleSpaceCoordinates, CycleBasis::enumerateCycleSpace.
- **`030-flow_with_demands.hpp`:** mixedEulerCircuit (mixed directed and undirected edges, by feasibleFlow).
- **`031-path_cover.hpp`:** minimumChainCover (digraph with cycles).
- **`035-subgraph_enumeration.hpp`:** averageClusteringWeighted.
- **`062-planarity.hpp`:** planarCanonicalOrdering; straightLineDrawing; isStraightLineDrawing; makeBiconnectedPlanar; makeMaximalPlanar.
- **`095-graph_problems.hpp` (MAS, OI, CF, NX), `096-flow_problems.hpp` (MAS) and `097-network_measures.hpp` (NX):** new Esoteric rows, with the operations their rows list except those added on 2026-11-14 ([GR01](#gr01-2026-11-14)). Row 97 also takes the NetworkX families `Docs/00-sources.md` had left out as "not contest algorithms" (user decision 2026-11-10), and its `effectiveResistanceApprox` takes the name of Mathematics row 23's `effectiveResistance` ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).

**Left Out:**

- **`TwoSat::answerLexicographic`:** not returned by SUP26; it waits for its source question (`omissions.md`, Open Questions, GR07/GR10/GR11).

### GR01 (2026-11-14)

The GR01 sweeps ([sources](00-sources.md#fetched-2026-11-14-gr01)) left nothing out of rows 01–04 (user decision 2026-11-14: every candidate is adopted). Some were placed in other rows, and some are only other names.

**Added:**

- **`egoGraphWeighted` and `criticalPath`:** row 05 (a Dijkstra radius and the AOE longest-path passes).
- **`attractingComponents` and `isSemiconnected`:** row 08.
- **The one-problem `inverseLineGraph`, `pathCycleDecomposition` and `bipartiteAfterEdgeRemoval`:** row 95.
- **`stochasticGraphApprox`:** row 97 (floating-point arc weights, which `Graph` cannot hold).

**Left Out:**

- **NetworkX `contracted_nodes`, `quotient_graph`:** aliases of `contract` and `simplify`.
- **NetworkX `non_edges`:** an alias of `complementGraph`.
- **NetworkX `union`/`disjoint_union`:** aliases of `disjointUnion`.
- **NetworkX's `*_all` forms:** repeated binary calls.
- **NetworkX `create_empty_copy`:** the constructor.
- **maspypy `rearrange`:** an alias of `inducedSubgraph`.

### GR02 (2026-11-14)

The sweeps of rows 05 and 06 ([sources](00-sources.md#fetched-2026-11-14-gr02)).

**Added:**

- **`shortestPaths` and `dagLongestPath`:** row 05 (user decision 2026-11-14).

**Left Out:**

- **Prim on a cost oracle (maspypy `mst_prim(N, cost)`, hitonanode `mst_edges`):** an implicit-graph engine, a follow-up on GR58 for row 43 beside `implicitBoruvka`.
- **XOR minimum spanning tree (CF888G, named by OI Wiki):** a one-problem composition of row 43's `implicitBoruvka`, which stays in row 43 (`02-structure.md`, Tiers and Core Order); a follow-up on GR58.
- **Camerini's O(m) minimum bottleneck spanning tree, Filter-Kruskal, presorted Kruskal and reverse-delete:** only Wikipedia names them, no swept catalog; any MST is a bottleneck tree, and `KruskalReconstruction` answers bottleneck queries.
- **Held–Karp 1-tree (hitonanode `minimum_one_tree`):** a TSP bound, a follow-up for row 73.
- **Segment-tree and `std::set` Dijkstra, two-vector 0-1 BFS:** the bounds of the binary heap and the deque with no wider domain.
- **Hop-limited Bellman–Ford (at most k arcs):** no catalog names it; row 12 owns at-most-k-arc paths.

**Kept:**

- **SPFA, D'Esopo–Pape, Dial and radix-heap Dijkstra:** they stay in row 13.

### GR03 (2026-11-15)

The sweeps of rows 07 to 10 ([sources](00-sources.md#fetched-2026-11-15-gr03)).

**Added:**

- **`lcaSet`:** row 07.
- **`maximumWeightWalk` and `reachabilityRealization`:** row 08.
- **`BridgesStreaming`, `evenOutdegreeOrientation` and `localBridges`:** row 09.

**Left Out:**

- **DAG LCA (NetworkX `lowest_common_ancestor` on a DAG):** another problem than forest LCA, named by no CP catalog or judge problem (user decision 2026-11-15).
- **Naive LCA by climbing, level-ancestor binary search (suisen), Euler tour with a segment tree or sqrt blocks (cp-algorithms), Gabow–Tarjan linear offline LCA:** dominated; naive climbing needs the same `Forest`, so it is not half the lines of `LCA`.
- **Gabow's path-based SCC:** Tarjan's bound and domain at the same length, no measured crossover.
- **Difference-array bridges and blocks (OI Wiki), chain-decomposition bridges (row 60 `chainDecomposition`), Fleury and adjacency-matrix Hierholzer:** dominated.

**Kept:**

- **`meet` (row 07):** beside `rerootedLCA` (user decision 2026-11-15, `duplicates.md`, Recorded Decisions).

### Omission Sweep (2026-11-27)

Left out from the candidates of the 2026-11-27 catalog survey (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`; user decisions in `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): second implementations and slower algorithms that Priority does not admit.

**Left Out:**

- **Karger's repeated contraction (ITMO, ERICKSON, THEALGO, WIKI):** O(n^4 log n), slower than row 47 `kargerStein` on the same domain and heavier than `stoerWagnerDense`, which needs no DSU (`01-principles.md`, Priority).
- **Karzanov's preflow blocking flow (ITMO, DADS):** O(n^3), no better bound than row 19 `pushRelabel` on the same domain and not lighter than `flow` (Dinic), the ground of the recorded MPM omission (`01-principles.md`, Priority).

### Omission Sweep (2026-11-28)

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)). Each is a slower second implementation that `01-principles.md` (Priority) and `03-cpp.md` (One API per Operation) exclude.

**Left Out:**

- **FIFO preflow-push (AMO):** FIFO selection gives O(n³), no better bound than the kept `pushRelabel` (highest label, O(n²√m)) on the same domain and not lighter than `flow` (Dinic), as in the recorded MPM and Karzanov omissions.
- **Repeated capacity scaling (AMO):** Orlin's enhanced capacity scaling solves the same strongly polynomial domain with a better bound.
- **Tardos's strongly polynomial minimum-cost circulation (SCHRIJVER):** Orlin's enhanced capacity scaling has a better strongly polynomial bound on the same domain.
- **Eades's spring embedder (EOA):** the force model that Fruchterman–Reingold refines on the same domain; it is neither lighter by half, wider, measured faster nor more capable.

### GR03 Follow-Ups (2026-12-22)

The completeness research for rows 09 and 10 ([sources](00-sources.md#fetched-2026-12-22-gr03-follow-ups)). Candidates of other rows are follow-ups on their packages.

**Added:**

- **`reachabilityOrientation`, `maxMinReachOrientation` and `mixedStrongOrientation`:** row 09, beside `kArcConnectedOrientation` from the omission sweep.
- **`eulerianTrails`, `minimumTrailDecomposition` and `eulerianAugmentation`:** row 10, beside `eulerianOrientation` from the omission sweep.

**Left Out:**

- **Count-only forms (HDU 3018, Luogu P1636, Codeforces 555E):** the size or the flag of these results.

### GR02 (2026-12-22)

The sweep of this day ([sources](00-sources.md#fetched-2026-12-22-gr02)). Kruskal by relabelling and Fibonacci-heap Prim are excluded by `01-principles.md` (Priority).

**Added:**

- **`kargerKleinTarjan` and `ultrametricTree`:** `006-mst.hpp`, with the mirror `kargerKleinTarjanMaximum` (user decision 2026-12-22): its source, Library Checker `minimum_spanning_tree`, asks for the minimum forest only, but every other forest algorithm of the row has a maximum form.

**Left Out:**

- **Kruskal by relabelling without a DSU:** slower than `primSparse`, which needs none either.
- **Fibonacci-heap Prim:** `kargerKleinTarjan` beats its bound.
- **The spanning tree with exactly k marked edges and the minimum-product tree:** follow-ups on GR18 for row 52.

### Omission Sweep (2026-12-22)

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 002, 006, 014, 016, 021, 039, 042, 043, 048, 052, 053, 073, 095, 096, each named in its owning package's plan note or follow-up.

### SUP26 Limits Recheck (2026-12-22)

NetworkX candidates the 2026-11-10 re-review had found but not recorded ([00-duplicate-rereview.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-duplicate-rereview.md>)).

**Added:**

- **`digraphPeriod` (NX):** row 008, since AtCoder ABC306 G asks it; Mathematics row 026 `MarkovChain::period` is a wrapper that calls it on the support digraph.

**Left Out:**

- **`dagToBranching`, `colliders` and `vStructures` (NX):** they wait in the backlog.
- **`isAperiodic` (NX):** `digraphPeriod(...) == 1` on a strongly connected graph, a form of the same operation.
- **`transitiveClosureDag` (NX):** row 040 `transitiveClosure` gives the same closure, for any digraph.

### Omission Sweep (2026-12-25)

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 005, 007, 008, 012, 013, 014, 015, 016, 017, 026, 031, 042, 043, 048, 052, 053, 055, 062, 069, 071, 073, 084, 086, 095, 096, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 25 candidates or leads went to the backlog.

**Left Out:**

- **`addConvexEdge` with a callable marginal cost (DROGSKOL):** pieces of one unit passed to row 020 `addConvexEdge` give the same edge, another form of the same operation (`03-cpp.md`, One API per Operation).

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 04-Graphs, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 415 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
