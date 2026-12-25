# 04 Graphs — Notes

## Shared Contracts

- Every graph API states n, 0-based vertices, directedness, edge identity (edge ID and arc ID with reverse arc), self-loops, parallel edges, disconnected cases, weight/capacity type and overflow policy. Weights are full-range signed `lng`; path and forest totals and flow values that can exceed 64 bits use `lll`.
- Return witnesses (paths, cuts, matchings, cycles, certificates) wherever they cost no more than the objective.
- Nonnegative, arbitrary signed and time-dependent weights are different domains. Dijkstra variants reject or forbid negative arcs; Bellman–Ford, DAG and Floyd–Warshall variants mark negative-infinite vertices explicitly. Capacity and cost are separate quantities; residual mutation rules are documented per flow engine.
- Heuristic engines (SPFA, D'Esopo–Pape, Howard, k-pop Dijkstra) carry their worst-case bound in the contract and are never advertised as generally faster.
- Exponential exact engines (clique, coloring, Hamiltonian, treewidth, feedback sets, isomorphism canonical forms, linear extensions) state their size limit and failure mode.

## Lite Forms

Every graph Lite form (`03-cpp.md`, Lite Forms; user decision 2026-12-19) takes 0-based adjacency lists: `vector<vector<int>>` without weights, `vector<vector<pair<int, lng>>>` with entries `(to, w)` with them. An undirected graph lists each edge in both lists. No form takes `Graph`, `CsrGraph` or `GraphLite`; without edge IDs, a form returns vertices where its header returns arc or edge IDs. `GraphLite` (`001-graph_lite.hpp`) stands alone: the edge list with IDs and the adjacency of `(to, edge id)` pairs, for solutions that need edge IDs.

## Verification Rules

- Cross-check small graphs by brute force: shortest paths against Floyd–Warshall, MST against subset enumeration, lowlink against edge/vertex deletion, flow against cuts, matching against enumeration. Include disconnected graphs, loops and multiedges.
- Legacy excerpts may use template globals, 1-based indexing or ambiguous directed conventions; their replacements are tested on the canonical `Graph`/`CsrGraph` domain, and legacy input formats convert through `Graph::read`, `Graph::fromAdjacency` or `Graph::fromMatrix`.

## Ownership Boundaries

- Data Structures owns DSU (01, 09 rollback, 29 weighted), link-cut trees (37), Euler-tour trees (38), top trees (39), radix heaps (31), persistent leftist heaps (48), PQ-trees (56), matroid oracles (46) and Mo's algorithm including Mo on trees (`023-range_query_offline.hpp`, `TreeMo`). `004-dsu.hpp` and `051-lct.hpp` are adapters keyed by graph vertices and edge IDs.
- Mathematics owns determinants and the matrix-tree counts (23: spanning trees, arborescences, rooted forests and BEST Eulerian circuits, user decision 2026-11-08), permanent/Pfaffian/hafnian (48), convolution (13), polynomial and generating-function kernels (14, 40) and linear algebra (16). `053-graph_counting.hpp` adapts graphs to the other kernels; `016-centroiddecomposition.hpp` uses Mathematics convolution for the all-distance histogram. Labeled graph-class counts by vertex count (connected, biconnected, DAG, Eulerian, forest, strong digraph, tree, unicyclic) are Mathematics generating-function work, not graph rows.
- Miscellaneous owns small-to-large/DSU-on-tree merging (`015-smalltolarge.hpp`), generic Floyd/Brent cycle finding (`014-cyclefinding.hpp`), exchange-rule scheduling (39) and subset DP scaffolding (32). `014-tree_algorithms.hpp` supplies Euler-tour layouts to Miscellaneous 15 and does not duplicate its container merging.
- Geometry owns Manhattan MST (`021-manhattan_geometry.hpp`) and geometric graph construction (`022-geometricmst.hpp`). Geometric arrangements and point location stay in Geometry; `029-planar_graph.hpp` works on a given combinatorial embedding, and its `fromDrawing` builds one from a straight-line drawing (cp-algorithms faces, decided 2026-10-28) without resolving nested components.
- Walks versus simple paths (`32` vs `59`), cardinality versus weighted general matching (`22` vs `64`), given planar embedding versus recognition (`29` vs `62`), offline versus online fully dynamic connectivity (`26` vs `63`), fundamental versus minimum cycle basis (`28` vs backlog row `72`), and edge connectivity versus vertex triconnectivity (`74` vs `61`) are separate rows.

## Bounded-Flow Ownership

- `030-flow_with_demands.hpp` owns lower/upper-bound and vertex-supply reductions and their reconstruction. Its costed-network adapter starts negative-cost edges saturated, so its backend sees nonnegative costs only. That keeps `020-min_cost_flow.hpp` (successive shortest paths, no negative cycles; [020-min_cost_flow.md](020-min_cost_flow.md)) inside its domain, at a cost pseudo-polynomial in the total positive excess after the reversal ([030-flow_with_demands.md](030-flow_with_demands.md)).
- Polynomial engines for general signed-cost circulation belong to `065-costscalingflow.hpp` and `066-networksimplex.hpp`, and `065` also owns min-cost b-flow with supplies and demands. These backends may use the bounded-flow model, so the model must not depend on them.
- `039-graphicalsequence.hpp` `directedDegreeRealization` is a flow reduction: paired out-/in-degree copies, admissible-arc capacities and a saturating flow. Its contract must state the loop and parallel-edge restrictions.

## Tree Ownership

- `007-lca.hpp` owns static LCA, k-th ancestor by binary lifting, path jumps and rerooted LCA. `085-levelancestor.hpp` owns O(1) level ancestor (ladder decomposition) and offline batched level-ancestor queries.
- `014-tree_algorithms.hpp` owns diameter/center/centroid, static Euler tours, reroot and subtree DP, size-bounded subtree merge DP, virtual trees and Prüfer codes. `015-hld.hpp` owns path/subtree folds and actions; `016-centroiddecomposition.hpp` owns contour queries; `084-dynamictreedp.hpp` owns point-update tree DP through static top trees, including dynamic diameter under weight updates.
- `011-functionalgraph.hpp` owns directed successor graphs. Undirected unicyclic (namori/pseudoforest) decomposition belongs to `041-cactusgraph.hpp`.
- `079-tree_ordering.hpp` stays in Graphs: its objectives are defined on rooted trees and its engines are DSU/heap merges over tree structure.

## Legacy Migration Obligations

- `00-Guidelines/Ledgers/monolith-map.json` records the monolith source ranges and hashes of this folder's extracted rows (`00-Guidelines/History/2026-09-27-monolith-transfer.md`).
- The `MinCostMaxFlow`/`MaxFlowMinCut` copies in `OLD/Team Notebook/src/algs.cpp`, `algsbetter.cpp` and `test.cpp` are mapped in `020-min_cost_flow.md`; the other archive leads are in `00-Guidelines/Ledgers/archive-map.json` and the rows' evidence documents. The TODO comments of `OLD/[1] algorithms.cpp` motivated rows `14` and `17`.

## Placement Decisions Recorded

- `004-dsu.hpp` stays: it is a verified adapter with a real operation (`graphComponents`), not a bare re-export.
- `051-lct.hpp` `DynamicForest` wraps Data Structures 37 `LinkCutTree` with edge-ID keys and calls it; it is kept (`00-Guidelines/23-Sweep Ledgers/duplicates.md`, Kept by the Sweep).
- Shortest-path counting, shortest-path DAG, widest/minimax paths and Goldberg negative-weight scaling were placed in `013-shortest_path_advanced.hpp` rather than reopening the verified `005-shortest_path.hpp`.
- `lineGraph`, `inducedSubgraph`, `contract` and `simplify` belong to `001-graph.hpp` because they are representation utilities; maximum-weight spanning forests are separate `006-mst.hpp` engines because negating full-range `lng` weights overflows.
- Incremental SCC, dynamic connectivity and bridge maintenance, block-cut and bridge-tree queries, tree/HLD aggregates and postman augmentation belong to rows 70, 26, 27, 15 and 69; Euler-trail counting is Mathematics 23's. Functional successor updates are outside row 11's static contract.

## GR01/GR02 Common Contract

Applies to `001-graph.hpp` through `006-mst.hpp`. Every algorithm accepts `Graph` or `CsrGraph` unless it names `DenseGraph`. Vertices are `[0, n)`, logical edges `[0, m)` and arcs `[0, arcs.size())`, and every count fits `int`. Results hold arc and edge indices into the input graph, so they stay meaningful only while that graph's arc numbering and content are unchanged; result arrays themselves own their storage. Public storage of graphs and results is inspectable but must not be edited behind an algorithm's invariants. Violated preconditions (out-of-range vertex, wrong directedness, negative weights for Dijkstra) are assertions; a valid input with no answer returns a status field or an empty witness (`03-cpp.md`, API Contracts). Complexity comments use `m` for the arc count where it differs from the edge count only by a factor of two. Unvisited result fields are `-1`.

## Not Adopted 2026-10-06

Left out by the 2026-10-06 inventory rewrite:

- OI Wiki random walks on trees and graphs: expectation computations belong to Mathematics probability.
- maspypy annulus and tree walk generating functions and the characteristic polynomial of tree adjacency: Mathematics generating-function and polynomial work.
- hitonanode basepolyhedron and convex_sum: submodular-function machinery beyond graph contracts; in the backlog since SUP38 (`00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions).
- OGDF GraphReduction and planar SPQR variants: embedding-aware SPQR is beyond the row 61 contract.
- Koosaga LP simplex and bigint: Mathematics 28.

## GR01/GR02 Re-audit Omissions

The 2026-10-07 completeness sweep ([sources](00-sources.md#fetched-2026-10-07-gr01gr02-re-audit)) added `TopologicalResult: unique` and `KruskalReconstruction: leafRange`. The 2026-11-08 omission sweep adopted the chordless cycle witness (maspypy `find_cycle` with minimality) and the directed odd cycle (maspypy `find_odd_cycle`) into row 68 as `findChordlessCycle` and `findOddCycle (directed)`, and congruence shortest path (OI Wiki 同余最短路) into Mathematics row 03 as `residueShortestPath` (round robin, no Dijkstra) with `frobeniusNumber` and `countRepresentable`. The other candidates stay out:

- Vertex path to edge path (maspypy `vs_to_es`): every path witness here already returns arc IDs.
- Fibonacci-heap or skew-heap Dijkstra and Prim (ei1333, Nyaan): no practical gain over the binary heap in contest sizes.

## GR03/GR26 Re-audit Omissions

The 2026-10-07 sweep ([sources](00-sources.md#fetched-2026-10-07-gr03gr26-re-audit)) added `LCAFold: pathFold`, `pathIntersection`, the lexicographic `eulerianTrail` option, `LowlinkResult: cut_components`, `FunctionalGraph: jumpAll` and `FunctionalGraphFold: maxStep`. The 2026-11-08 sweep adopted ancestor and path binary search by predicate (hitonanode `max_length`, maspypy `max_path`) into row 15 as `maxPath`, and DFS-order LCA (OI Wiki) into row 07 as `SparseTableLCA`; GR03 measured its queries faster than `EulerLCA`'s, with a crossover below which `EulerLCA` wins on setup ([007-lca.md](007-lca.md#benchmarks)). The other candidates stay out:

- Two-edge-connectivity augmentation and extended block-cut trees: row 27 (block-cut and bridge trees).
- Exporting the functional graph's reverse forest as a tree: `successor`, `depth` and `tin`/`tout` already describe it.
- `stepUntil` (smallest step where a monotone predicate becomes true): `maxStep` of the negated predicate plus one.
- Counting functional graphs (CSES 2415, Functional Graph Distribution): combinatorics, owned by Mathematics `40` `functionalGraphCount`.

## GR07/GR10/GR11 Omissions

The 2026-10-09 sweeps ([sources](00-sources.md#fetched-2026-10-09-gr07gr10gr11)) added `addVar`, `setValue`, `addEquivalent` and the O(k) form of `addAtMostOne` to row 18; dynamic `addEdge`/`eraseEdge`/`augment` to row 21; and `kBestAssignments` and the unrestricted-size option with cost curve to row 23. The 2026-11-08 sweep adopted the DAG dominator tree by LCA (OI Wiki) into row 24 as `dominatorTreeDag` (online vertex appends in topological order). The other candidates stay out:

- Lexicographically smallest 2-SAT assignment: needs O(n·m) incremental propagation; no catalog provides it. Incremental 2-SAT, solution counting (#P-hard) and Horn-SAT (suisen) are different problems.
- Rank-maximal matching (maspypy): row 80 (`080-rankedmatching.hpp`).
- Automatic bipartition overloads (hitonanode, maspypy): run `bipartiteCheck` (row 02) and map the sides.
- Maximum antichain, DAG path and chain covers: row 31. Bipartite edge colouring: row 34.
- Incremental row addition and dynamic Hungarian cost updates (hitonanode `augment`, OI Wiki): the internal single-row `search` exists, but a public stateful solver with update semantics is not part of any contest catalog interface fetched; rerun `hungarian` or use `kBestAssignments`.
- Multiple roots and edge dominators: a super-source and edge subdivision. Exposed semidominators (internal in Koosaga) and iterated dominance frontiers (SSA construction) are outside contest use.

## GR08 Max Flow Omissions

The 2026-10-10 sweep ([sources](00-sources.md#fetched-2026-10-10-gr08-max-flow)) added the reverse capacity of `addEdge`, `MaxFlow(Graph)`, `changeCapacity` (increase and decrease with repair), `minCutEdges` and `pathDecomposition` to row 19. The other candidates stay out:

- Residual-graph export: `g` is public and `edges()`/`edge` give every arc pair; a copied adjacency adds nothing.
- Super source/sink and vertex capacities: modelling reductions (one extra vertex with arcs; split v into v_in -> v_out carrying the vertex capacity). Row 45 owns vertex-disjoint path extraction.
- MPM, ISAP and plain Ford–Fulkerson: no better bound than Dinic or push-relabel; `flow(s, t, limit)` already costs O(F * (n + m)) for a small flow value F.
- Floating-point capacities: `MaxFlow` requires a signed integer `Cap`; scale to integers.
- `limit` for push-relabel: use `flow(s, t, limit)`.
- ei1333 bipartite flow with edge erasure and lexicographic matching: row 21; lower bounds: row 30; Gomory–Hu, global min cut, dynamic star min cut: rows 46, 47, 76.

## GR09 Min Cost Flow Omissions

The 2026-10-13 sweep ([sources](00-sources.md#fetched-2026-10-13-gr09-min-cost-flow)) added `potentials`, the `below` bound of `flow`/`slope` (min-cost flow of any amount at `below = 0`) and the DAG-order initialisation to row 20. `minCostMaxFlow` (`flow(s, t)`), `bellmanFordPotentials` (automatic inside `flow`, `slope` and `potentials`) and `pathReconstruction` (`MaxFlow::pathDecomposition`) left the row ([020-min_cost_flow.md](020-min_cost_flow.md#legacy-mapping)). No catalog has a convex-cost edge API, so `addConvexEdge` follows the row's piecewise-linear wording. `maxCostFlow` joined row 20 under `missing:` (user decision 2026-11-22; source CF 884F). The other candidates stay out:

- Target flow with an infeasible status (ei1333, cp-algorithms): `flow(s, t, k).first < k`.
- Dense O(n^2) Dijkstra (OI Wiki footnote): measured slower than the heap on every benchmarked workload, including a 300-vertex half-dense graph.
- Primal–dual blocking flow on the zero-reduced-cost network (zkw style): same worst case; one path per Dijkstra as ACL.
- Changing an edge's capacity or cost after a flow: no SSP catalog has it; rebuild, or cancel with row 65.
- Convex costs given by a callable over a large capacity (capacity scaling, Ahuja–Magnanti–Orlin): piecewise lists only here; capacity scaling was adopted on 2026-11-08 into row 65 as `minCostBFlow (capacity scaling)` and `capacityScalingMinCostFlow`.
- Floating-point capacities or costs (legacy `old_mcmf.cpp`): integers only; scale.
- Multi-source/sink, supplies and negative cycles: rows 30 and 65.

## GR06 Omissions

The 2026-10-16 sweeps ([sources](00-sources.md#fetched-2026-10-16-gr06)) added `NearestMarked: unmark`, `DistanceSum`, `ContourFold`, `ContourApply` and `countPathsWithin` to row 16, and `allRootsClassification` and `rootedTreeIsomorphism` to row 17. The legacy recursive `par`/`sz` build left row 16 ([016-centroiddecomposition.md](016-centroiddecomposition.md#legacy-mapping)). The other candidates stay out:

- Per-centroid callback (maspypy, hitonanode): `tin`, `order` and `size` expose every component and its child blocks; a callback adds nothing.
- Static contour sum (suisen `contour_sum`): `ContourSum` without updates; prefix arrays change only the constant.
- Rerooted (all-roots) Monte Carlo hash (maspypy, hitonanode, OI Wiki): `allRootsClassification` is exact and linear within one tree; across trees, `unrootedTreeIsomorphism` maps the orbits.
- Forest isomorphism and vertex-coloured trees: no catalog API; join each forest's roots to a new vertex, and encode colours as leaf gadgets or compare ids per colour.
- Path rolling hash on trees (maspypy `Rolling_Hash_on_Tree`) and unlabeled-tree enumeration and counts (maspypy): Strings and Mathematics work, not tree isomorphism.

## GR69/GR12/GR28 Omissions

The 2026-10-18 sweeps ([sources](00-sources.md#fetched-2026-10-18-gr69gr12gr28)) added the all-roots `DirectedMst`, `IncrementalBridgeConnectivity: find`, `componentSizeAfterRemovingVertex`/`Edge`, `mandatoryVertexCount`, `simplePathVertexCount` and `twoEdgeConnectivityAugmentation`. The other candidates stay out:

- Gabow–Galil–Spencer–Tarjan O(m + n log n): Fibonacci heaps, no catalog implementation, no contest gain over O(m log m).
- Component counts per time of offline dynamic connectivity: a `run` callback over `count()`. XOR paths joined row 026 as `OfflineDynamicConnectivityPotential` (user decision 2026-12-25).
- Offline 2-edge-connectivity over time: in no catalog.
- OGDF `insertNode`, `repVertex` and an incremental `blockOf`: SPQR maintenance internals; incremental block ids change under merges, so `sameBlock` is the stable query.
- Vertex-biconnectivity augmentation: joined row 45 as `vertexConnectivityAugmentation` (any k) once SCHRIJVER named it (omission sweep 2026-11-28); set-of-terminals block queries (SDOI2018) are a row 14 virtual tree over `BlockCutTree::tree`.
- Flow-based chain cover without closure (maspypy `dag_path_cover`): the same result as `dagMinimumChainCover`; the closure-free antichain is `maximumWeightedAntichain` with unit weights.
- Vertex-disjoint path cover of a digraph with cycles: NP-hard. Greene–Kleitman k-antichains of posets: in no catalog.

## GR13 Omissions

The 2026-10-28 sweeps ([sources](00-sources.md#fetched-2026-10-28-gr13)) added `XorWalk` and `CutSpaceHash` to row 28, and `fromDrawing`, `outer`, `commonFace`, per-arc capacities and the flow witness of `planarMinCutDual` to row 29; `primalDualTraversal` became `treeCotree` (decided 2026-10-28). maspypy's dynamic fundamental cut became planned row 90 (package GR75) and Lipton–Tarjan planar separators (OGDF) row 89, now in the backlog (user decision 2026-10-28). The other candidates stay out (user decision 2026-10-28: every omission below and the agent's design calls recorded in [028-cycle_basis.md](028-cycle_basis.md) and [029-planar_graph.md](029-planar_graph.md) are confirmed):

- Covering counts per forest edge: sizes of `fundamentalCuts`; tree differences over the chords give them in O(n + m) without a dedicated API.
- Integer (gcd) cycle values of signed walks: no source.
- Next/previous half-edge around a vertex or face, twins, left and right faces, bridges, face sizes and counts: `next`, `prev`, `arcs[a].rev`, `face` and `faces`.
- Embedding validity (NetworkX `check_structure`): the constructor builds twins from the graph; planarity of the embedding is `genus[c] == 0` for every component.
- Half-edge insertion and connecting components inside a face (NetworkX, Boost): permute `g.adj` and rebuild.
- OGDF embedding edits (split/join faces, subdivide, contract): no contest use in any fetched catalog.
- Itai–Shiloach planar flow: no better bound than the dual shortest path; planar global min cut: `dualGraph` with row 68 `weightedGirth`. All-pairs planar min cut joined row 46 as `gomoryHuTreePlanar` (user decision 2026-11-27).

## GR27 Omissions

The 2026-10-28 sweep ([sources](00-sources.md#fetched-2026-10-28-gr27)) added the `value` and `cost` fields to `FlowWithDemandsResult` and the signed lower-bound domain (hitonanode `B_Flow`) to row 30. `feasibleFlow` (ei1333 `can_flow(s, t)`) and the `stCut` and `potentials` witnesses were added on user decision 2026-10-29. The other candidates stay out (user decision 2026-10-29):

- Lower-bounded s–t flow of a fixed value k: an added edge `(t, s, k, k)`.
- Minimum flow by binary search on the t→s capacity (cp-algorithms): O(log U) max flows, dominated by the second residual max flow.
- Builder structs with `add_edge(from, to, lo, hi)` (every catalog): an argument shape; the free functions take the edge list.
- Min-cost b-flow with a dual certificate (Library Checker `min_cost_b_flow`): row 65.

## GR32 Omissions

The 2026-10-29 sweep ([sources](00-sources.md#fetched-2026-10-29-gr32)) and the `/finish` audit led to these additions to row 35, all by user decision 2026-10-29:

- `countC4PerEdge` (Library Checker `counting_c4`), `countC3C4PerVertex` (maspypy pointwise counts), `countTrianglesPerEdge` (OI Wiki) and `triadicCensus` (NetworkX);
- `countPathsP3P4P5` fixed as per-vertex counts;
- `localClustering`, `directedClustering`, `localClusteringWeighted`, `directedClusteringWeighted`, `averageClustering`, `transitivity`, `squareClustering` and `generalizedDegree` (NetworkX `cluster.py`);
- `enumerateC4` and `enumerateK4` (no catalog source; enumeration counterparts of the counts);
- `enumerateTriangleEdges` beside `enumerateTriangles`, with the edge IDs of every combination of parallel copies (tko919 `EnumTriangle` passes edge indices).

`trussDecomposition` (NetworkX `k_truss`) became a planned operation of row 42 (package GR39, same decision). The other candidates stay out (user decision 2026-10-29):

- Totals of the path counts (`sum / 2`) and other pointwise sums of the per-vertex and per-edge counts: projections. The C4 total is kept as `countC4`.
- NetworkX `all_triangles`: the enumeration.
- Enumerating cliques, counting all cliques and cycles over vertex subsets: rows 49 and 53. Elementary cycles and girth: row 68. Subgraph isomorphism: row 54.
- CF 985G: problem-specific inclusion-exclusion.

## Omission Sweep 2026-11-08

Left out by the 2026-11-08 sweep (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): exact duplicates, second implementations and items another row owns. Handoff notes name where a candidate is implemented instead.

- `PlusMinusOneRMQ` in row 07 (EI, CPA): Data Structures row 54 keeps it public (`duplicates.md`, Recorded Decisions); `EulerLCA` will call it once that row lands (DS40) instead of keeping a copy of its own.
- `kShortestWalksAll` (k-pop Dijkstra, every target) (OI): the same k-pop Dijkstra as `kShortestWalksSimple`, which waits in the backlog (row 32) since SUP38 as the every-target form.
- `optimalTopologicalOrder` (tree precedence) (TKO, LC, MAS): another name for row 79 `rootedTreeMinimumInversionOrder` (an in-tree reduces to it by reversal); removed from row 79.
- `Unicyclic: distance` (MAS): implement through row 41 `CactusDecomposition: distance` (a unicyclic component is a cactus); row 41 says so.
- Random graph generators `randomTree` (Prüfer), `randomBinaryTree`, `randomGraph` and the other maspypy and OGDF generators (MAS, OGDF): test generators: `09-Contest Testing` plans seeded graph generators for when a task needs them (`09-Contest Testing/00-index.md`, Coverage and Extension Inventory), so no Graphs row lists them.

## GR04 Omissions

The 2026-11-03 sweeps ([sources](00-sources.md#fetched-2026-11-03-gr04)) added `top2Dijkstra` (maspypy) to row 13 and put suisen's O(n^3 / w) bitset closure behind `minimaxFloydWarshall`. `apspPath` became `AllPairsResult::path` (user decision 2026-11-09). The other candidates stay out:

- NetworkX `floyd_warshall_tree`: same O(n^3) worst case; only its expected bound on random complete digraphs is better.
- Fixed-length walk counts (cp-algorithms): row 53 `countWalks`. The min-plus product stays in row 12, beside Core Matrix `mulSemiring`.
- All-pairs Bellman–Ford and the enumeration of all shortest paths (NetworkX): the first is not lighter, wider or more capable than `floydWarshall`, which takes the same negative weights; the second is a bounded enumeration over `shortestPathDag`.
- Goldberg–Radzik (NetworkX) and the SLF, LLL, stack and heap SPFA variants (OI Wiki): none is lighter, wider, measured faster or more capable than `spfa` (`01-principles.md`, Priority); `desopoPape` represents the deque heuristics.
- Least or greatest arc count among shortest paths (CSES Investigation): a DP over `shortestPathDag`.
- Minimum-weight cycle by Floyd and Floyd transitive closure (OI Wiki): rows 68 and 40.

## GR05 Omissions

In the GR04/GR05 records, a "contributor proposal" is mattblferrer's call, on which the maintainer has not ruled (`/merge-pr 4`, 2026-11-09): it does not bind.

The 2026-11-03 sweeps ([sources](00-sources.md#fetched-2026-11-03-gr05)) added `BfsNumbering: levelRange, diskRanges` and `Rerooting: get(v, p)` to row 14, and `maxPath`, `TreeMonoid: get, set` and `edgeVertex` to row 15. The other candidates stay out (contributor proposal 2026-11-04, `/finish GR05`):

- Invertible-merge rerooting (suisen): the same O(n) bound and results; it only drops the prefix and suffix products.
- HLD `jump` and median `meet(a, b, c)`: row 07's (`LCA::jump`, `meet`; user decision 2026-11-15).
- A weighted tree center inside an edge (maspypy `tree_center`): `treeEccentricities` reports vertex centers; the point center is row 75 `absoluteCenter`.

Tree-DP presets, swept 2026-11-08 ([sources](00-sources.md#fetched-2026-11-08-gr04gr05gr70-tree-dp-presets)): `subtreeDepthSum` (maspypy) is the only shipped preset row 14 owns. `subtreeHash` (maspypy) is row 17's, and the static `tree_path_composite_sum` is row 84's `pathCompositeSum`. Tour lengths appear only in catalog tests or documentation, as a single `Rerooting` instance.

## GR70 Omissions

The 2026-11-04 sweep ([sources](00-sources.md#fetched-2026-11-04-gr70)) found no operation to add to row 85. The candidates stay out:

- Macro-micro O(n) preprocessing (Bender–Farach-Colton): filed as row 94 `LinearLevelAncestor`, package GR80, because the paper was not readable (user decision 2026-11-09); row 85 keeps jumps at long-path bottoms, O(n + l * log(n)).
- Online leaf addition (Dietz): no swept catalog ships it, so it is not a standard alternative under `01-principles.md`, Priority.
- `query(v, d)` by target depth: `query(v, dep[v] - d)`.

## SUP26 Re-review 2026-11-10

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation, 2026-11-08), its legacy guard and the user decisions of 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). The items below returned to rows; every other omission recorded here stands ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).

- `001-graph.hpp`: inDegrees; edgeId (u, v).
- `002-traversal.hpp`: classifyArcs (tree, back, forward, cross).
- `003-toposort.hpp`: topologicalSortLargest; topologicalGenerations (Kahn layers, Mirsky).
- `005-shortest_path.hpp`: zeroOneBfs ({0, c} weights); voronoiCells (centers).
- `012-all_pairs_shortest_path.hpp`: fixedLengthShortestPathAtMost; wienerIndex, hyperWienerIndex, schultzIndex, gutmanIndex; harmonicDiameter.
- `013-shortest_path_advanced.hpp`: onSomeShortestPath (s, t); shortestPathsAll (bounded); shortestPathArcExtremes.
- `014-tree_algorithms.hpp`: connectedSubtreeCounts; treeLinearExtensionCounts; treeEccentricities (vertex offsets); treeMaximumWeightIndependentSet.
- `018-twosat.hpp`: TwoSat::addNand.
- `019-max_flow.hpp`: MaxFlow::minCutFewestEdges.
- `021-matching_bipartite.hpp`: maximumMatchingLexicographic; konigVertexCoverLexicographic (order).
- `023-assignment.hpp`: bottleneckAssignment (threshold search over hopcroftKarp).
- `024-dominatortree.hpp`: DominatorTree::dominatedCount; postDominatorTree (g, exit).
- `025-directedmst.hpp`: kBestArborescences; maximumArborescence; DirectedMst::arborescenceAnyRoot.
- `027-blockcuttree.hpp`: BlockCutTree::mandatoryVertexCount (vertex set).
- `028-cycle_basis.hpp`: CycleBasis::inCycleSpace, CycleBasis::cycleSpaceCoordinates, CycleBasis::enumerateCycleSpace.
- `030-flow_with_demands.hpp`: mixedEulerCircuit (mixed directed and undirected edges, by feasibleFlow).
- `031-path_cover.hpp`: minimumChainCover (digraph with cycles).
- `035-subgraph_enumeration.hpp`: averageClusteringWeighted.
- `062-planarity.hpp`: planarCanonicalOrdering; straightLineDrawing; isStraightLineDrawing; makeBiconnectedPlanar; makeMaximalPlanar.
- New Esoteric rows `095-graph_problems.hpp` (MAS, OI, CF, NX), `096-flow_problems.hpp` (MAS) and `097-network_measures.hpp` (NX), with the operations their rows list except those added on 2026-11-14 ([GR01 Omissions](#gr01-omissions-2026-11-14)). Row 97 also takes the NetworkX families `Docs/00-sources.md` had left out as "not contest algorithms" (user decision 2026-11-10), and its `effectiveResistanceApprox` takes the name of Mathematics row 23's `effectiveResistance` ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).
- The GR13, GR27 and GR32 confirmations of 2026-10-28/29 yield to the 2026-11-08 adoption (user decision 2026-11-10).
- Not returned by SUP26: `TwoSat::answerLexicographic` waits for its source question (`omissions.md`, Open Questions, GR07/GR10/GR11).

## GR01 Omissions (2026-11-14)

The GR01 sweeps ([sources](00-sources.md#fetched-2026-11-14-gr01)) left nothing out of rows 01–04 (user decision 2026-11-14: every candidate is adopted). Placed elsewhere: `egoGraphWeighted` and `criticalPath` in row 05 (a Dijkstra radius and the AOE longest-path passes); `attractingComponents` and `isSemiconnected` in row 08; the one-problem `inverseLineGraph`, `pathCycleDecomposition` and `bipartiteAfterEdgeRemoval` in row 95; `stochasticGraphApprox` (floating-point arc weights, which `Graph` cannot hold) in row 97. Aliases only: NetworkX `contracted_nodes`, `quotient_graph` (`contract`, `simplify`), `non_edges` (`complementGraph`), `union`/`disjoint_union` (`disjointUnion`), the `*_all` forms (repeated binary calls), `create_empty_copy` (the constructor), maspypy `rearrange` (`inducedSubgraph`).

Copied code (`03-cpp.md`, One API per Operation): `egoGraph` runs its own radius-bounded BFS instead of calling `bfs`, so that it costs O(n + d) for the degree sum `d` of the ball rather than a scan of the whole component. `graphPower` keeps its own bounded BFS for the same reason.

## GR03 Omissions (2026-11-15)

The GR03 sweeps ([sources](00-sources.md#fetched-2026-11-15-gr03)) added `lcaSet` to row 07, `maximumWeightWalk` and `reachabilityRealization` to row 08, and `BridgesStreaming`, `evenOutdegreeOrientation` and `localBridges` to row 09; `meet` stays in row 07 beside `rerootedLCA` (user decision 2026-11-15, `duplicates.md`, Recorded Decisions). The other candidates stay out:

- DAG LCA (NetworkX `lowest_common_ancestor` on a DAG): another problem than forest LCA, named by no CP catalog or judge problem (user decision 2026-11-15).
- Naive LCA by climbing, level-ancestor binary search (suisen), Euler tour with a segment tree or sqrt blocks (cp-algorithms), Gabow–Tarjan linear offline LCA: dominated; naive climbing needs the same `Forest`, so it is not half the lines of `LCA`.
- Gabow's path-based SCC: Tarjan's bound and domain at the same length, no measured crossover.
- Difference-array bridges and blocks (OI Wiki), chain-decomposition bridges (row 60 `chainDecomposition`), Fleury and adjacency-matrix Hierholzer: dominated.

Copied code (`03-cpp.md`, One API per Operation):

- `localBridges` tests triangle membership itself (each edge scans its lower-degree endpoint) instead of calling row 35 `countTrianglesPerEdge`, whose package GR32 is not verified.
- `localBridges` runs its own BFS and Dijkstra instead of row 02 `bfs` or row 05 `dijkstra`: each search skips every arc of the pair it measures, stops at the far endpoint and resets only the entries it touched, which neither offers per call.
- `maximumWeightWalk` runs its longest-path pass over `condensationDag` in component-ID order instead of calling row 05 `dagLongestPath`: component IDs are already topological, and `Graph` arc weights (`lng`) cannot hold a component's summed vertex weight.
- `SparseTableLCA` uses the verified `SparseTable` with a one-line `lca_detail::MinInt` monoid instead of `Min<int>` from `000-monoids.hpp`, whose package DS05 is open.
- `BridgesStreaming::bridges` runs a bridge-only lowlink on its kept edges instead of calling `lowlink`, whose `Graph` copy and full result lift the peak at the LOJ #2788 bounds from 9 MB to 33 MB, over its 16 MiB ([009-bridges_articulation.md](009-bridges_articulation.md#bridgesstreaming)).

## GR03 Follow-Ups (2026-12-22)

The completeness research for rows 09 and 10 ([sources](00-sources.md#fetched-2026-12-22-gr03-follow-ups)) added `reachabilityOrientation`, `maxMinReachOrientation` and `mixedStrongOrientation` to row 09, and `eulerianTrails`, `minimumTrailDecomposition` and `eulerianAugmentation` to row 10, beside `kArcConnectedOrientation` and `eulerianOrientation` from the omission sweep. Count-only forms (HDU 3018, Luogu P1636, Codeforces 555E) are the size or the flag of these results. Candidates of other rows are follow-ups on their packages.

Copied code (`03-cpp.md`, One API per Operation):

- `mixedStrongOrientation` runs its own DFS instead of calling `lowlink`, which has no one-way edges.
- `lowlink_detail::smallCut` contracts by capped maximum adjacency orders instead of calling a global minimum cut (rows 46 and 47): it stops at the first cut below its bound, excepts the cut around one vertex, and shares the order with the sparse certificate.

## GR02 Omissions

The GR02 sweeps ([sources](00-sources.md#fetched-2026-11-14-gr02)) added `shortestPaths` and `dagLongestPath` to row 05 (user decision 2026-11-14). `shortestPaths` dispatches to `bellmanFord`, `zeroOneBfs` or `dijkstra` only: Dial belongs to row 13, which includes row 05, and the recorded benchmark ([005-shortest_path.md](005-shortest_path.md#benchmarks)) found no density threshold for `dijkstraDense`. The other candidates stay out:

- From the 2026-12-22 sweep ([sources](00-sources.md#fetched-2026-12-22-gr02)), excluded by `01-principles.md` (Priority): Kruskal by relabelling without a DSU, slower than `primSparse`, which needs none either; Fibonacci-heap Prim, whose bound `kargerKleinTarjan` beats. The spanning tree with exactly k marked edges and the minimum-product tree are follow-ups on GR18 for row 52.
- Prim on a cost oracle (maspypy `mst_prim(N, cost)`, hitonanode `mst_edges`): an implicit-graph engine, a follow-up on GR58 for row 43 beside `implicitBoruvka`.
- XOR minimum spanning tree (CF888G, named by OI Wiki): a one-problem composition of row 43's `implicitBoruvka`, which stays in row 43 (`02-structure.md`, Tiers and Core Order); a follow-up on GR58.
- Camerini's O(m) minimum bottleneck spanning tree, Filter-Kruskal, presorted Kruskal and reverse-delete: only Wikipedia names them, no swept catalog; any MST is a bottleneck tree, and `KruskalReconstruction` answers bottleneck queries.
- Held–Karp 1-tree (hitonanode `minimum_one_tree`): a TSP bound, a follow-up for row 73.
- Segment-tree and `std::set` Dijkstra, two-vector 0-1 BFS: the bounds of the binary heap and the deque with no wider domain; SPFA, D'Esopo–Pape, Dial and radix-heap Dijkstra stay in row 13.
- Hop-limited Bellman–Ford (at most k arcs): no catalog names it; row 12 owns at-most-k-arc paths.

Copied code (`03-cpp.md`, One API per Operation): `voronoiCells` runs its own Dijkstra over (distance, center) keys, since `dijkstra` breaks distance ties by settle order and cannot give the smallest nearest center. `dijkstra` and `egoGraphWeighted` share `shortest_path_detail::dijkstra`, whose bounded form stops at the radius, so the ball costs O(n + d * log(d + 1)) rather than a whole Dijkstra. `criticalPath` repeats the forward relaxation of `dagLongestPathsFrom` because its backward pass needs the same topological order: composing would sort twice and build parent arrays and a `PathWitness`-ready result it never reads.

On 2026-12-22 `kargerKleinTarjan` and `ultrametricTree` joined `006-mst.hpp`, with the mirror `kargerKleinTarjanMaximum` (user decision 2026-12-22): its source, Library Checker `minimum_spanning_tree`, asks for the minimum forest only, but every other forest algorithm of the row has a maximum form.

## Omission Sweep 2026-11-27

Left out from the candidates of the 2026-11-27 catalog survey (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`; user decisions in `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): second implementations and slower algorithms that Priority does not admit.

- Karger's repeated contraction (ITMO, ERICKSON, THEALGO, WIKI): O(n^4 log n), slower than row 47 `kargerStein` on the same domain and heavier than `stoerWagnerDense`, which needs no DSU (`01-principles.md`, Priority).
- Karzanov's preflow blocking flow (ITMO, DADS): O(n^3), no better bound than row 19 `pushRelabel` on the same domain and not lighter than `flow` (Dinic), the ground of the recorded MPM omission (`01-principles.md`, Priority).

## Omission Sweep 2026-11-28

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, Sampled and Applied 2026-11-28). Each is a slower second implementation that `01-principles.md` (Priority) and `03-cpp.md` (One API per Operation) exclude.

- FIFO preflow-push (AMO): FIFO selection gives O(n³), no better bound than the kept `pushRelabel` (highest label, O(n²√m)) on the same domain and not lighter than `flow` (Dinic), as in the recorded MPM and Karzanov omissions.
- Repeated capacity scaling (AMO): Orlin's enhanced capacity scaling solves the same strongly polynomial domain with a better bound.
- Tardos's strongly polynomial minimum-cost circulation (SCHRIJVER): Orlin's enhanced capacity scaling has a better strongly polynomial bound on the same domain.
- Eades's spring embedder (EOA): the force model that Fruchterman–Reingold refines on the same domain; it is neither lighter by half, wider, measured faster nor more capable.

## Omission Sweep 2026-12-22

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 002, 006, 014, 016, 021, 039, 042, 043, 048, 052, 053, 073, 095, 096, each named in its owning package's plan note or follow-up.

## SUP26 Limits Recheck 2026-12-22

NetworkX candidates the 2026-11-10 re-review had found but not recorded ([00-duplicate-rereview.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-duplicate-rereview.md>)). Row 008 gains `digraphPeriod`, which AtCoder ABC306 G asks; Mathematics row 026 `MarkovChain::period` is a wrapper that calls it on the support digraph. `dagToBranching`, `colliders` and `vStructures` wait in the backlog.

- `isAperiodic` (NX): `digraphPeriod(...) == 1` on a strongly connected graph, a form of the same operation.
- `transitiveClosureDag` (NX): row 040 `transitiveClosure` gives the same closure, for any digraph.

## Omission Sweep 2026-12-25

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 005, 007, 008, 012, 013, 014, 015, 016, 017, 026, 031, 042, 043, 048, 052, 053, 055, 062, 069, 071, 073, 084, 086, 095, 096, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 25 candidates or leads went to the backlog.

Left out:

- `addConvexEdge` with a callable marginal cost (DROGSKOL): pieces of one unit passed to row 020 `addConvexEdge` give the same edge, another form of the same operation (`03-cpp.md`, One API per Operation).

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 04-Graphs, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 415 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
