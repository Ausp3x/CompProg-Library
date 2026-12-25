# 04 Graphs — Sources

Catalog inspection establishes operation names and testable families, never implementation correctness (`01-principles.md`, Evidence).

## Source Keys

Status-cell keys are the library's (`00-Guidelines/09-sources.md`, Source Keys); this folder read under each as follows. The navigation-level read scopes and caveats of the 2026-09-27 audit, which the 2026-10-06 sweep superseded for this folder, are in `00-Guidelines/History/2026-09-27-inventory-audit.md`.

- **LC**: Library Checker problem repository (graph and tree directories) — independently testable operations.
- **CPA**: cp-algorithms graph section — article-level operation names; implementation-time article review still required.
- **KACTL**: KACTL `content/graph` headers.
- **OI**: OI Wiki graph navigation.
- **MAS**: maspypy graph/flow/tree catalog paths.
- **NYA**: Nyaan graph/tree catalog paths.
- **EI**: ei1333 graph catalog paths.
- **SUI**: suisen graph/tree catalog paths.
- **BFC04**: Bender and Farach-Colton, The Level Ancestor Problem simplified, Theoretical Computer Science 321 (2004); not readable on 2026-11-04 (HTTP 403), read from the user's copy on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).
- **HIT**: hitonanode graph/flow/tree/combinatorial_opt catalog paths.
- **TKO**: tko919 Graph catalog paths; weighted-matching source documentation previously inspected.
- **NOSHI**: noshi91 library index.
- **KOO**: Koosaga `Library/codes/graph` and `combinatorial_optimization` file lists; focused skew-symmetric-flow comments, extreme-set function and tree-packing code inspected in the 2026-09-27 audit.
- **NX**: NetworkX algorithm reference headings; planarity, cycles and eulerize API documentation inspected in the 2026-09-27 audit (eulerize is unweighted; the Edmonds–Johnson reference motivates weighted T-joins).
- **OGDF**: OGDF class and group documentation (graph decomposition, planar embedding, flow, separators).
- **CSES**: CSES problem set titles (functional graphs, Hamiltonian flights), 2026-09-27 audit.
- **SPOJ**: problem COT (k-th smallest on a tree path), named by the DS23 sweep (`02-Data Structures/Docs/00-notes.md`, DS23 Omissions); the statement was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).
- **HDT**: https://github.com/tomtseng/dynamic-connectivity-hdt — README scope and Holm/de Lichtenberg/Thorup 2001 citation, 2026-09-27 audit; connectivity only.
- **AUDIT**: candidate list supplied with the 2026-10-06 rewrite task (level ancestor, linear extensions, exact vertex cover/dominating set, feedback sets, minimum ratio cycle, widest path, shortest-path counting/DAG, planar dual cut, Tutte-matrix matching, convex-cost flow, Hao–Orlin, tree knapsack, Hall violator, graph-class recognition, pseudoforests, degree-constrained MST, Wilson sampling, line graphs, weighted girth); each verified against at least one catalog or standard reference before adoption.
- **WIKI**: English Wikipedia articles named in the row (2026-11-04: Level ancestor problem); URLs in [Fetched 2026-11-08](#fetched-2026-11-08-omission-sweep).

## Fetched 2026-10-06

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker home | https://judge.yosupo.jp/ | 2026-10-06 | Returned no problem list through the fetch tool; replaced by the problem repository below |
| Library Checker graph problems | https://github.com/yosupo06/library-checker-problems/tree/master/graph | 2026-10-06 | 38 problem ids mapped to rows 02, 08, 09, 10, 21, 22, 23, 24, 25, 26, 32, 33, 34, 35, 36, 43, 49, 50, 53, 60, 64, 65, 67, 70, 71, 74, 75, 76 |
| Library Checker tree problems | https://github.com/yosupo06/library-checker-problems/tree/master/tree | 2026-10-06 | 20 problem ids mapped to rows 07, 14, 15, 16, 17, 79, 84 and to Data Structures 27, 37, 39, 55 |
| cp-algorithms index | https://cp-algorithms.com/ | 2026-10-06 | Graph section article list: fixed-length shortest paths (12), D'Esopo–Pape (13), second-best MST (52), Prüfer (14), online bridges (26), edge/vertex connectivity (45), MPM (not adopted) |
| AtCoder Library index | https://atcoder.github.io/ac-library/production/document_en/ | 2026-10-06 | Module list |
| ACL maxflow | https://atcoder.github.io/ac-library/production/document_en/maxflow.html | 2026-10-06 | `flow (limit)`, `min_cut`, `get_edge`, `edges`, `change_edge` for row 19 |
| ACL mincostflow | https://atcoder.github.io/ac-library/production/document_en/mincostflow.html | 2026-10-06 | `flow (limit)`, `slope`, `edges` for row 20 |
| ACL scc | https://atcoder.github.io/ac-library/production/document_en/scc.html | 2026-10-06 | Confirms row 08 coverage |
| ACL twosat | https://atcoder.github.io/ac-library/production/document_en/twosat.html | 2026-10-06 | `satisfiable`, `answer` for row 18 |
| KACTL graph chapter | https://github.com/kth-competitive-programming/kactl/tree/main/content/graph | 2026-10-06 | 29 headers: CompressTree (14), MaximumIndependentSet/MaximalCliques/MaximumClique (49), MinimumVertexCover (21), GeneralMatching Tutte-matrix (22), EdgeColoring (34), GlobalMinCut (47), GomoryHu (46), DirectedMST (25) |
| OI Wiki graph section | https://oi-wiki.org/graph/ | 2026-10-06 | Tree center/centroid/diameter (14), tree hashing (17), difference constraints (44), node splitting (45), ring counting (35), minimum cycle (68), chordal (33), planar (29/62), LGV and matrix tree (53), dominator (24), stable matching (38); modular shortest path (Mathematics 03 `residueShortestPath`); random walks not adopted |
| Nyaan library index | https://nyaannyaan.github.io/library/ | 2026-10-06 | graph/ and tree/ paths: namori (41), dimension-expanded graph (43), offline dynamic connectivity (26), auxiliary tree, rerooting, Prüfer, Euler tour, tree-query (14), dynamic diameter and dynamic rerooting (84), rooted tree hash (17), process-of-merging-tree (06); the flow/ directory page returned 404 |
| maspypy library index | https://maspypy.github.io/library/ | 2026-10-06 | graph/, graph/bitset, graph/blackbox, graph/count, graph/ds, graph/shortest_path, graph/tree_dp, flow/: fast LCA, find C4/even cycle, K4 and P3–P5 counts, vertex cover, maximum antichain, line-graph matching and path/cycle decomposition, unicyclic graph, blackbox complement/interval/MST, bitset BFS/SCC/closure/reduction, count/* families, fundamental cut, range edge components, remove-one-edge/vertex connectivity, top2 Dijkstra, dual MCF, dense bipartite matching, incremental maxflow, min-cost b-flow, rank-maximal matching |
| ei1333 library index | https://ei1333.github.io/library/ | 2026-10-06 | graph/* paths: three-edge components (74), bipartite flow with Dulmage–Mendelsohn (21), capacity-scaling Dinic and push-relabel (19), primal-dual MCF (20), extreme vertex sets (83), dynamic star min cut (76), offline DAG reachability (40), complement shortest path (43), radix-heap Dijkstra (13), k-shortest path/walk (59/32), tree decomposition width 2 (50), static top tree DP (84) |
| suisen library index | https://suisen-cp.github.io/cp-library-cpp/ | 2026-10-06 | library/graph and library/tree: level ancestor (85), minmax Floyd–Warshall (12), remove multiedges (01), SCC tournament (77), segment-tree graph (43), tree decomposition tw2 DP (50), contour sums (16), tree isomorphism classification (17), rerooting invertible (14) |
| hitonanode library index | https://hitonanode.github.io/cplib-cpp/ | 2026-10-06 | graph/, flow/, tree/, combinatorial_opt/: extended block-cut trees (27), shortest cycle 0/1 (68), segment-edge shortest path (43), bitset SCC (40), b-flow and cost scaling (65), network simplex (66), lower-bound maxflow (30), submodular optimization via cut (37), edge-disjoint spanning forests and matroid union/parity (48), linear sum assignment (23) |
| tko919 library index | https://tko919.github.io/library/ | 2026-10-06 | Graph/: bipolar (60), chromatic polynomial (67), contour (16), count Euler/spanning (53), DM decomposition (21), general weighted matching (64), optimal toposort (79), shortest path with removed edge (52), static top tree (84), Steiner (36) |
| noshi91 library index | https://noshi91.github.io/Library/ | 2026-10-06 | Three-edge-connected component decomposition (74), incremental bridge connectivity (26); potentialized union find is Data Structures 29 |
| Koosaga library codes | https://github.com/koosaga/olympiad/tree/master/Library/codes | 2026-10-06 | Directory list only; subdirectories fetched separately |
| Koosaga graph | https://github.com/koosaga/olympiad/tree/master/Library/codes/graph | 2026-10-06 | 20 files: chordal (33), count 4-cycles (35), disjoint spanning trees (48), dominator (24), Vizing and bipartite edge coloring (34), extreme vertex sets (83), k shortest paths (59), negative-cycle scaling O(m√n log W) (13), offline dynamic MST (71), st-order (60), tree decomposition width 2 (50), tree isomorphism (17), triedge connectivity (74) |
| Koosaga combinatorial optimization | https://github.com/koosaga/olympiad/tree/master/Library/codes/combinatorial_optimization | 2026-10-06 | 13 files: Dinitz/Gomory–Hu (19/46), cost flows (20/65), bipartite and general matching (21/22), weighted matching dense/sparse (64), skew-symmetric flow (82); LP files are Mathematics 28 |
| NetworkX algorithm reference | https://networkx.org/documentation/stable/reference/algorithms/index.html | 2026-10-06 | 72 category headings: chains and ear decompositions (60), cores and greedy coloring (42), covering (21/22), dominance frontier (24), dominating sets (49), graphical degree sequences (39), isomorphism VF2/WL (54), simple paths (59), time dependent (55), tournament (77), walks (53), threshold graphs (87); centrality, communities, link analysis and similarity (97) and planar drawing (62), returned by SUP26 (user decision 2026-11-10) |
| OGDF decomposition group | https://ogdf.github.io/doc/ogdf/group__decomp.html | 2026-10-06 | 9 classes: static/dynamic SPQR trees (61), DynamicBCTree (27 incremental block-cut tree); GraphReduction and planar SPQR variants not adopted |

## Fetched 2026-10-07 (GR01/GR02 Re-audit)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy graph base | https://maspypy.github.io/library/graph/base.hpp | 2026-10-07 | Degree arrays (`inDegrees`), endpoint edge lookup (`edgeId`) and `rearrange` with kept edge IDs (`inducedSubgraph` with its edge map), row 01; the first two returned by SUP26 on 2026-11-10 |
| maspypy find_cycle, find_odd_cycle | https://maspypy.github.io/library/graph/find_cycle.hpp | 2026-10-07 | Minimal cycle and directed odd cycle: row 68 `findChordlessCycle`, `findOddCycle` (2026-11-08) |
| Nyaan graph template and utility | https://nyaannyaan.github.io/library/graph/graph-template.hpp | 2026-10-07 | Row 01 storage comparison; tree utilities belong to row 14 |
| cp-algorithms, Depth-first search | https://cp-algorithms.com/graph/depth-first-search.html | 2026-10-07 | Entry/exit times and edge classification (row 02 `classifyArcs`) |
| cp-algorithms, Breadth-first search | https://cp-algorithms.com/graph/breadth-first-search.html | 2026-10-07 | Shortest-path DAG vertices/edges (row 13) and BFS tie order |
| OI Wiki, 拓扑排序 | https://oi-wiki.org/graph/topo/ | 2026-10-07 | Unique-order check (`TopologicalResult::unique`), lexicographic orders |
| OI Wiki, 最小生成树 | https://oi-wiki.org/graph/mst/ | 2026-10-07 | Kruskal reconstruction tree DFS-order leaf intervals (`leafRange`), maximum spanning forests |
| OI Wiki, 同余最短路 | https://oi-wiki.org/graph/mod-shortest-path/ | 2026-10-07 | Congruence shortest path (Mathematics 03 `residueShortestPath`) |
| hitonanode shortest_path | https://hitonanode.github.io/cplib-cpp/graph/shortest_path.hpp | 2026-10-07 | 0/c-weight BFS (row 05 `zeroOneBfs`) |
| maspypy minimum_spanning_tree | https://maspypy.github.io/library/graph/minimum_spanning_tree.hpp | 2026-10-07 | MST operation list; cycle data and second-best MST belong to row 52 |

## Fetched 2026-10-07 (GR03/GR26 Re-audit)

Fetched by the completeness sweeps for rows 07–11; Library Checker task lists were read from the GitHub problem repository because the judge site needs JavaScript.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| hitonanode binary lifting | https://hitonanode.github.io/cplib-cpp/other_algorithms/binary_lifting.hpp | 2026-10-07 | Path monoid products on lifting tables (`LCAFold::pathFold`); ancestor predicate search left to row 15 |
| maspypy tree | https://maspypy.github.io/library/graph/tree.hpp | 2026-10-07 | `path_intersection` and `meet` (`pathIntersection`; `meet` equals `rerootedLCA`) |
| maspypy fast_lca, ei1333 doubling LCA, Nyaan tree-query, suisen LCA | https://maspypy.github.io/library/graph/fast_lca.hpp | 2026-10-07 | Row 07 operation comparison; nothing else missing |
| OI Wiki, 最近公共祖先 | https://oi-wiki.org/graph/lca/ | 2026-10-07 | DFS-order LCA (row 07 `SparseTableLCA`, 2026-11-08) |
| OI Wiki, 欧拉图 | https://oi-wiki.org/graph/euler/ | 2026-10-07 | Lexicographically smallest Euler trail by greedy Hierholzer (`eulerianTrail(..., true)`) |
| maspypy euler_walk, suisen directed_eulerian_graph | https://maspypy.github.io/library/graph/euler_walk.hpp | 2026-10-07 | Row 10 comparison; existence and start modes already covered |
| cp-algorithms, SCC and Euler path; ACL scc; OI Wiki SCC | https://cp-algorithms.com/graph/strongly-connected-components.html | 2026-10-07 | Row 08 comparison; incremental, tournament and bitset SCC owned by rows 70, 77, 40 |
| suisen low_link | https://suisen-cp.github.io/cp-library-cpp/library/graph/low_link.hpp | 2026-10-07 | `connected_component_num_if_removed` (`LowlinkResult::cut_components`) |
| Library Checker two_edge_connected_components, biconnected_components | https://github.com/yosupo06/library-checker-problems/tree/master/graph | 2026-10-07 | Output formats already covered by `components` and `block_vertices` |
| OI Wiki 割点和桥, 双连通分量; KACTL BiconnectedComponents; Nyaan, maspypy, ei1333, hitonanode lowlink | https://oi-wiki.org/graph/cut/ | 2026-10-07 | Row 09 comparison |
| suisen functional_graph | https://suisen-cp.github.io/cp-library-cpp/library/graph/functional_graph.hpp | 2026-10-07 | `kth_iterate` for all vertices in O(n) (`FunctionalGraph::jumpAll`) |
| maspypy functional_graph and doubling | https://maspypy.github.io/library/graph/functional_graph.hpp | 2026-10-07 | `jump_all`, `max_jump`/`max_step` (`FunctionalGraphFold::maxStep`) |
| hitonanode doubling | https://hitonanode.github.io/cplib-cpp/other_algorithms/doubling.hpp | 2026-10-07 | First step at which a monotone condition holds, reduced to `maxStep` |
| CSES problem set | https://cses.fi/problemset/ | 2026-10-07 | Planets Queries/Cycles operations, covered by `jump`, `depth` and cycle lengths |

## Fetched 2026-10-09 (GR07/GR10/GR11)

Fetched by the completeness sweeps for rows 18, 21, 23 and 24. The judge site rendered only titles, so Library Checker statements came from the GitHub problem repository where available (`two_sat` task.md returned 404).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| KACTL 2sat.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/2sat.h | 2026-10-09 | `addVar`, `setValue`, O(k) at-most-one with prefix variables |
| ACL twosat; cp-algorithms 2-SAT; OI Wiki 2-SAT | https://raw.githubusercontent.com/atcoder/ac-library/master/atcoder/twosat.hpp | 2026-10-09 | Row 18 comparison; `satisfiable`/`answer` |
| ei1333 two-satisfiability, Nyaan two-sat, maspypy twosat, suisen two_sat, Koosaga twosat, hitonanode 2sat test | https://ei1333.github.io/library/graph/others/two-satisfiability.hpp | 2026-10-09 | `set_true`/`set_val`/`set` (`setValue`), `add_nand` (`TwoSat::addNand`), Horn-SAT (not adopted) |
| maspypy bipartite_matching, bipartite_matching_dense, rank_maximal_bipartite_matching | https://maspypy.github.io/library/flow/bipartite_matching_dense.hpp | 2026-10-09 | Dense bitset Kuhn with cover (`bipartiteMatchingDense`); rank-maximal matching (row 80) |
| ei1333 bipartite-flow | https://ei1333.github.io/library/graph/flow/bipartite-flow.hpp | 2026-10-09 | Edge erase with re-augmentation (`eraseEdge` + `augment`); lexicographic matching and cover (`maximumMatchingLexicographic`, `konigVertexCoverLexicographic`) |
| suisen bipartite_matching; hitonanode bipartite_matching; Nyaan flow-on-bipartite-graph | https://suisen-cp.github.io/cp-library-cpp/library/graph/bipartite_matching.hpp | 2026-10-09 | Incremental solve (`addEdge` + `augment`); automatic bipartition (omitted); capacity edges (`bMatching`) |
| cp-algorithms Kuhn; OI Wiki 二分图最大匹配; Koosaga matching_bipartite | https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html | 2026-10-09 | Row 21 comparison; greedy initialisation recorded as a heuristic |
| hitonanode linear_sum_assignment | https://hitonanode.github.io/cplib-cpp/combinatorial_opt/linear_sum_assignment.hpp | 2026-10-09 | k-best assignments by Murty partitioning with warm duals (`kBestAssignments`); row augmentation (omitted as public API) |
| OI Wiki 二分图最大权匹配 | https://oi-wiki.org/graph/graph-matching/bigraph-weight-match/ | 2026-10-09 | Non-perfect maximum-weight matching (`linearSumAssignment(..., maxCardinality = false)`); dynamic Hungarian (omitted) |
| cp-algorithms Hungarian; SciPy linear_sum_assignment; KACTL WeightedMatching; maspypy and ei1333 hungarian; Library Checker assignment | https://cp-algorithms.com/graph/hungarian-algorithm.html | 2026-10-09 | Row 23 comparison; rectangular and maximize semantics |
| OI Wiki 支配树 | https://oi-wiki.org/graph/dominator-tree/ | 2026-10-09 | Lengauer–Tarjan; DAG LCA method (`dominatorTreeDag`) and dominated counts (`DominatorTree::dominatedCount`) |
| Library Checker dominatortree task | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/dominatortree/task.md | 2026-10-09 | Root and unreachable output convention |
| NetworkX dominance, dominance_frontiers | https://networkx.org/documentation/stable/reference/algorithms/dominance.html | 2026-10-09 | `dominanceFrontier` definition |
| maspypy dominator_tree, ei1333 dominator-tree, Koosaga dominator | https://maspypy.github.io/library/graph/dominator_tree.hpp | 2026-10-09 | Row 24 comparison; all compression-only |

## Fetched 2026-10-10 (GR08 Max Flow)

Fetched by the row 19 completeness sweep. Code was written from the algorithms; no implementation was copied.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| ACL maxflow document | https://github.com/atcoder/ac-library/blob/master/document_en/maxflow.md | 2026-10-10 | `MaxFlow` API shape: `addEdge`, `flow(s, t, limit)` resumable, `minCut`, `edge`, `edges`, `changeEdge`; multi-push blocking DFS from t |
| KACTL Dinic, PushRelabel, MinCut, EdmondsKarp | https://github.com/kth-competitive-programming/kactl/tree/master/content/graph | 2026-10-10 | Reverse capacity on `addEdge` (`rev_cap`), scaling inside Dinic, highest-label push-relabel with gap; unit-capacity bound |
| cp-algorithms Edmonds–Karp, Dinic, MPM, push-relabel (faster) | https://cp-algorithms.com/graph/dinic.html | 2026-10-10 | Dinic phase/blocking-flow bounds, highest-label O(V^2 sqrt(E)) |
| OI Wiki 最大流, 最小割 | https://oi-wiki.org/graph/flow/max-flow/ | 2026-10-10 | HLPP with BFS initial labels, gap and global relabel; fewest-edge min cut reduction (`MaxFlow::minCutFewestEdges`) |
| hitonanode maxflow, maxflow_pushrelabel | https://hitonanode.github.io/cplib-cpp/flow/maxflow_pushrelabel.hpp | 2026-10-10 | Global relabel frequency proportional to m; second phase returning excess so edge flows are a valid flow |
| maspypy maxflow, incremental_maxflow | https://maspypy.github.io/library/flow/maxflow.hpp | 2026-10-10 | `pathDecomposition`, `changeCapacity` with push-back on decrease, edge insertion after flow |
| ei1333 dinic, ford-fulkerson | https://ei1333.github.io/library/graph/flow/dinic.hpp | 2026-10-10 | Row 19 comparison; nothing else missing |
| CSES Police Chase | https://cses.fi/problemset/ | 2026-10-10 | Min cut edge list (`minCutEdges`) |

## Fetched 2026-10-13 (GR09 Min Cost Flow)

Fetched by the row 20 completeness sweep. Code was written from the algorithms; no implementation was copied. The Library Checker `min_cost_b_flow` page, rendered by script at the time (its `task.md` was read), was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)) and agrees with it. Not fetched: the last 15k characters of the Nyaan index, and search-only hits (ferin's convex-edge blog, beet-aizu capacity scaling). The ABC393 editorial, a search-only hit then, was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| ACL mincostflow document and source | https://github.com/atcoder/ac-library/blob/master/document_en/mincostflow.md | 2026-10-13 | `addEdge`, `flow(s, t, limit)`, `slope`, `edge`, `edges`; dual bound `-(n-1)C <= dual <= 0`; the documented ban on repeated `flow`/`slope` calls, which a member potential removes |
| KACTL MinCostMaxFlow | https://github.com/kth-competitive-programming/kactl/blob/main/content/graph/MinCostMaxFlow.h | 2026-10-13 | `setpi` Bellman–Ford initial potentials for negative costs, no negative cycles |
| maspypy min_cost_flow, min_cost_b_flow, dual_mcf, cyclic_b_flow | https://github.com/maspypy/library/tree/main/flow | 2026-10-13 | `get_potentials` (`potentials`), `DAG=true` initial potentials, `path_decomposition` (row 19's `pathDecomposition`); b-flow and dual variants belong to rows 65 and 44 |
| hitonanode mincostflow, mincostflow_nonegativeloop, b-flow | https://hitonanode.github.io/cplib-cpp/flow/mincostflow.hpp | 2026-10-13 | Linear-time DAG initial potentials; nonnegative-cost contract; pre-saturating negative arcs (b-flow, row 65) |
| ei1333 primal-dual | https://ei1333.github.io/library/graph/flow/primal-dual.hpp | 2026-10-13 | Target-flow form returning -1 (the `flow` limit with a size check) |
| suisen min_cost_flow | https://suisen-cp.github.io/cp-library-cpp/library/graph/min_cost_flow.hpp | 2026-10-13 | `min_cost_arbitrary_flow` (the `below` bound), member potentials kept across calls, DAG/Bellman–Ford/Dijkstra initialisers |
| Koosaga flow_cost_dijkstra, flow_cost_cubic | https://github.com/koosaga/olympiad/tree/master/Library/codes/combinatorial_optimization | 2026-10-13 | SPFA then Dijkstra; cost scaling belongs to row 65 |
| cp-algorithms Minimum-cost flow | https://cp-algorithms.com/graph/min_cost_flow.html | 2026-10-13 | SSP bound and target-flow form |
| OI Wiki 费用流 | https://oi-wiki.org/graph/flow/min-cost/ | 2026-10-13 | Primal–dual with potentials; dense O(n^2) Dijkstra footnote (measured, not adopted); negative cycles need cycle cancelling |
| Library Checker min_cost_b_flow task | https://github.com/yosupo06/library-checker-problems/blob/master/graph/min_cost_b_flow/task.md | 2026-10-13 | b-flow with potentials and infeasibility (row 65) |
| misawa flow library design | https://misawa.github.io/others/flow/library_design.html | 2026-10-13 | Max-gain flow by cost negation (needs negative-cost support): row 20 `maxCostFlow` (user decision 2026-11-22; source CF 884F) |

## Fetched 2026-10-16 (GR06)

Fetched by the row 16 and 17 completeness sweeps. Code was written from the algorithms; no implementation was copied. Not fetched: judge.yosupo.jp problem pages (rendered by script; the `task.md` files were read, and their numeric limits are unrendered placeholders), the suisen `point_add_range_contour_sum` pages, the tko919 file pages, the maspypy unlabeled-tree enumeration pages, the CSES task pages and any cp-algorithms tree-isomorphism article (none found).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker tree tasks | https://github.com/yosupo06/library-checker-problems/tree/master/tree | 2026-10-16 | `vertex_add_range_contour_sum_on_tree` and `vertex_get_range_contour_add_on_tree` ([l, r) with distance 0 included), `frequency_table_of_tree_distance` (unordered pairs, distances 1..n-1), `rooted_tree_isomorphism_classification` (exact classes, K and ids) |
| maspypy centroid_decomposition, contour_query_range, distance_sum, incremental_centroid, subtree_hash | https://maspypy.github.io/library/graph/centroid_decomposition.hpp | 2026-10-16 | Per-centroid hook (preorder blocks here), binarized subtraction-free contours (`ContourFold`), `DistanceSum`, unweighted contour contract; incremental centroid (row 95 `IncrementalCentroid`); rerooted subtree hash |
| suisen point_set_range_contour_sum, point_get_range_contour_operate, contour_sum, tree_isomorphism_classification | https://suisen-cp.github.io/cp-library-cpp/library/tree/point_get_range_contour_operate.hpp | 2026-10-16 | Monoid point-set contour fold, commutative-operator contour apply, static contour sum; per-instance classification ids and `classify_rerooting` (`allRootsClassification`) |
| hitonanode centroid_decomposition, tree_isomorphism | https://hitonanode.github.io/cplib-cpp/tree/centroid_decomposition.hpp | 2026-10-16 | Callback over centroid components; all-roots hash |
| Nyaan centroid-decomposition, tree-hash, rooted-tree-hash | https://nyaannyaan.github.io/library/tree/tree-hash.hpp | 2026-10-16 | Centroid tree views; hash prod(x[height] + child) mod 2^61 - 1 (`rootedTreeHash`) |
| ei1333 centroid-decomposition, tree-isomorphism | https://ei1333.github.io/library/graph/tree/tree-isomorphism.hpp | 2026-10-16 | Centroid tree views; unrooted isomorphism test |
| OI Wiki 点分治, 树哈希, AHU | https://oi-wiki.org/graph/tree-divide/ | 2026-10-16 | Weighted path counting with dist <= k (`countPathsWithin`, P4178), edge divide-and-conquer (row 95 `EdgeCentroidDecomposition`); AHU canonical names, rerooting hash, automorphism counts mod 998244353 (https://oi-wiki.org/graph/tree-hash/, https://oi-wiki.org/graph/tree-ahu/) |
| cp-algorithms centroid decomposition | https://cp-algorithms.com/graph/centroid_decomposition.html | 2026-10-16 | Paths of length k (a `treeDistanceFrequency` entry) |
| Koosaga tree_isomorphism | https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/graph/tree_isomorphism.cpp | 2026-10-16 | Recursive sort-based classification, per-call ids |
| NetworkX isomorphism | https://networkx.org/documentation/stable/reference/algorithms/isomorphism.html | 2026-10-16 | `rooted_tree_isomorphism` and `tree_isomorphism` return a mapping (`rootedTreeIsomorphism`, `unrootedTreeIsomorphism`) |

## Fetched 2026-10-18 (GR69/GR12/GR28)

Fetched by the row 25, 26, 27 and 31 completeness sweeps. Code was written from the algorithms; no implementation was copied. Not fetched: judge.yosupo.jp problem pages (rendered by script; the `task.md` files were read), upstream KACTL Dilworth notes, and the Library Checker problem list for path covers. The Tarjan (1977) and Gabow–Galil–Spencer–Tarjan papers were read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker directedmst | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/directedmst/task.md | 2026-10-18 | Nonnegative weights, reachable root, output `p_S = S` (`parentEdge[root] = -1` here) |
| KACTL DirectedMST | https://github.com/kth-competitive-programming/kactl/blob/main/content/graph/DirectedMST.h | 2026-10-18 | Skew-heap contraction with rollback reconstruction, O(E log V), -1 when unreachable (`ok`) |
| maspypy directed_mst, dag_path_cover, maximum_antichain, maximum_weighted_antichain | https://maspypy.github.io/library/graph/directed_mst.hpp | 2026-10-18 | Edge-ID output; flow-based chain cover without closure (not adopted); antichain routines on a closed relation (here the closure is internal or avoided) |
| maspypy block_cut, remove_one_vertex_connectivity, remove_one_edge_connectivity, incremental_bridge_connectivity, range_edge_connected_component_query, grid_decremental_connectivity | https://maspypy.github.io/library/graph/block_cut.hpp | 2026-10-18 | Extended numbering (vertices then blocks), pair and size queries after one removal (O(log deg) vertex, O(1) edge), range edge components by link-cut forest plus Fenwick (replaced by bottleneck-forest divide and conquer), grid decremental connectivity (row 95 `GridDecrementalConnectivity`) |
| ei1333 directed-mst, block-cut-tree, incremental-bridge-connectivity, offline-dynamic-connectivity | https://ei1333.github.io/library/graph/connected-components/incremental-bridge-connectivity.hpp | 2026-10-18 | `find` of the 2-edge-connected representative, component count member, super-vertex trick for a free root |
| hitonanode directed_mst, extended_block_cut_trees, incremental_bridge_connectivity, offline_dynamic_connectivity | https://hitonanode.github.io/cplib-cpp/graph/extended_block_cut_trees.hpp | 2026-10-18 | O(NM) Chu–Liu/Edmonds (adopted on 2026-11-08 into row 25 as `chuLiuEdmonds`), singleton blocks for isolated vertices, `find`, Begins/Ends schedule (DS row 63) |
| Koosaga directed_mst | https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/graph/directed_mst.cpp | 2026-10-18 | Single-root contraction without an unreachable check |
| Nyaan block-cut-tree, offline-dynamic-connectivity | https://nyaannyaan.github.io/library/graph/offline-dynamic-connectivity.hpp | 2026-10-18 | Cut-vertex numbering, `run(add, del, query)` callback form (`run`) |
| tko919 blockcut | https://tko919.github.io/library/Graph/blockcut.hpp | 2026-10-18 | Block-cut tree catalog comparison |
| OGDF BCTree, DynamicBCTree | https://ogdf.github.io/doc/ogdf/classogdf_1_1_dynamic_b_c_tree.html | 2026-10-18 | Incremental `updateInsertedEdge`, `bComponent` (`sameBlock`), `insertNode` (not adopted) |
| cp-algorithms online bridges, deleting in O(log n) | https://cp-algorithms.com/graph/bridge-searching-online.html | 2026-10-18 | Forest over 2-edge-connected components, small-to-large rerooting, `find_2ecc`; offline segment tree over time (https://cp-algorithms.com/data_structures/deleting_in_log_n.html) |
| OI Wiki 最小树形图, 圆方树, 偏序理论 | https://oi-wiki.org/graph/dmst/ | 2026-10-18 | Tarjan contraction tree with O(n) expansion per root (`DirectedMst::arborescence`); block-forest mandatory vertices and simple-path vertex sums (https://oi-wiki.org/graph/block-forest/); Dilworth and Mirsky (https://oi-wiki.org/math/order-theory/) |
| NetworkX branchings, connectivity, dag | https://networkx.org/documentation/stable/reference/algorithms/tree.html | 2026-10-18 | `minimum_spanning_arborescence`, `maximum_branching`, `ArborescenceIterator` (row 25 `kBestArborescences`); `k_edge_augmentation` (two-edge-connectivity augmentation); `antichains`, `antichain_width` |

## Fetched 2026-10-28 (GR13)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| NetworkX cycles | https://networkx.org/documentation/stable/reference/algorithms/cycles.html | 2026-10-28 | `cycle_basis` (Paton; node lists) as the form of `fundamentalCycleBasis`; no fundamental-cut API |
| NetworkX cycle_basis | https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.cycles.cycle_basis.html | 2026-10-28 | Undirected-only contract of row 28 |
| NetworkX cuts | https://networkx.org/documentation/stable/reference/algorithms/cuts.html | 2026-10-28 | No fundamental cut-set function |
| maspypy fundamental_cut | https://maspypy.github.io/library/graph/ds/fundamental_cut.hpp | 2026-10-28 | Dynamic pair switching over tree-edge cuts: planned row 90 |
| OI Wiki linear basis | https://oi-wiki.org/math/linear-algebra/basis/ | 2026-10-28 | Maximum XOR path exercise (Luogu P4151): `XorWalk` |
| AtCoder ABC451 G | https://atcoder.jp/contests/abc451/tasks/abc451_g | 2026-10-28 | Minimum XOR walk and walk-value counting: `XorWalk::minXorWalk`, `count` |
| AtCoder ABC419 editorial | https://atcoder.jp/contests/abc419/editorial/13662 | 2026-10-28 | Cycle-space membership by even degrees and enumeration as path XOR cycles (row 28 `CycleBasis::inCycleSpace`, `enumerateCycleSpace`) |
| Gloid on BZOJ 3569 | https://www.cnblogs.com/Gloid/p/9382450.html | 2026-10-28 | Random cut-space labels and GF(2) dependence: `CutSpaceHash::disconnects` |
| maspypy planar_graph | https://maspypy.github.io/library/graph/planar_graph.hpp | 2026-10-28 | Faces from a drawing, outer face 0, left faces and twins: `fromDrawing`, `outer`, `face`, `next` |
| cp-algorithms planar faces | https://cp-algorithms.com/geometry/planar.html | 2026-10-28 | Angle-sorted rotations, face walks, outer face by signed area: `fromDrawing` |
| OI Wiki planar graphs | https://oi-wiki.org/graph/planar/ | 2026-10-28 | Euler formula, dual graph, bridges as dual loops, min cut as dual shortest path (BZOJ 1001): `planarMinCutDual` |
| NetworkX PlanarEmbedding | https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.planarity.PlanarEmbedding.html | 2026-10-28 | Half-edge accessors, `traverse_face`, `check_structure`, `connect_components` |
| Boost planar graphs | https://www.boost.org/doc/libs/1_86_0/libs/graph/doc/planar_graphs.html | 2026-10-28 | Face traversal; make_biconnected/maximal_planar and canonical ordering (row 62) |
| OGDF ConstCombinatorialEmbedding | https://ogdf.github.io/doc/ogdf/classogdf_1_1_const_combinatorial_embedding.html | 2026-10-28 | `findCommonFace`, left/right face, `isBridge`, `externalFace`: `commonFace`, `outer` |
| OGDF CombinatorialEmbedding | https://ogdf.github.io/doc/ogdf/classogdf_1_1_combinatorial_embedding.html | 2026-10-28 | Embedding edits (not adopted) |
| OGDF DualGraphBase | https://ogdf.github.io/doc/ogdf/classogdf_1_1_dual_graph_base.html | 2026-10-28 | Primal-dual ID correspondence, kept as dual vertex f = face f and dual edge e = edge e |
| OGDF flow group | https://ogdf.github.io/doc/ogdf/group__ga-flow.html | 2026-10-28 | `MaxFlowSTPlanarDigraph` (flow from dual distances, Hassin) and Itai–Shiloach: the flow witness of `planarMinCutDual` |
| OGDF SeparatorLiptonTarjan | https://ogdf.github.io/doc/ogdf/classogdf_1_1_separator_lipton_tarjan.html | 2026-10-28 | Planar separators: planned row 89 |
| maspypy, Nyaan, ei1333, hitonanode, suisen, tko919, KACTL, Library Checker (v3 API problem list) | catalog indexes as in the 2026-10-06 table; https://v3.api.judge.yosupo.jp/problems | 2026-10-28 | No planar-embedding, face, cycle-basis or XOR-path entry beyond those listed above. Planar sweep read maspypy to 300k of 392k characters and Nyaan, ei1333, hitonanode and suisen to 200k; the cycle-basis sweep read maspypy fully and the others to 100k, plus tko919, noshi91, PyRival and the first Koosaga listing page |

Both headers were written independently from these descriptions; no catalog code was copied. Read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)): the statements of CF 845G, Luogu P4151, NOI2010 海拔 (Luogu P2046) and CF 1889E, and the papers of Hassin (1981), Eppstein (2003), Reif (1983) and Italiano et al. (2011). Luogu P7916 was read on 2026-11-22 too ([Source Check](#fetched-2026-11-22-source-check)); it backs no claim. Not inspected: BZOJ 1001 (search snippets only).

## Fetched 2026-10-28 (GR27)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| cp-algorithms flows with demands | https://cp-algorithms.com/graph/flow_with_demands.html | 2026-10-28 | Super source/sink reduction of lower bounds (`feasibleCirculation`); minimum flow by binary search on the t→s capacity (not adopted) |
| OI Wiki 上下界网络流 | https://oi-wiki.org/graph/flow/bound/ | 2026-10-28 | Feasible circulation, s–t feasible flow through a t→s arc, maximum and minimum flow by a second residual max flow (`maxFlowWithLowerBounds`, `minFlowWithLowerBounds`) |
| ei1333 maxflow-lower-bound | https://ei1333.github.io/library/graph/flow/maxflow-lower-bound.hpp | 2026-10-28 | `can_flow`, `max_flow`, `min_flow` (negative minimum allowed) |
| maspypy maxflow_with_lower_bound, min_cost_b_flow, cyclic_b_flow | https://maspypy.github.io/library/flow/maxflow_with_lower_bound.hpp | 2026-10-28 | Per-edge flow result in insertion order; `add_source`/`add_sink` supplies; costed b-flow is row 65 (https://maspypy.github.io/library/flow/min_cost_b_flow.hpp); `cyclic_b_flow` (row 96 `cyclicMinCostBFlow`) |
| hitonanode maxflow_lowerbound, b-flow | https://hitonanode.github.io/cplib-cpp/flow/maxflow_lowerbound.hpp | 2026-10-28 | Lower-bounded max flow; `B_Flow` accepts signed lower bounds and supplies (https://hitonanode.github.io/cplib-cpp/flow/b-flow.hpp): the signed-bound domain of row 30 |
| Nyaan, suisen, KACTL, NetworkX flow, Library Checker (v3 API problem list) | catalog indexes; https://networkx.org/documentation/stable/reference/algorithms/flow.html; https://v3.api.judge.yosupo.jp/problems | 2026-10-28 | No lower-bound or demand flow entry; `min_cost_b_flow` is row 65. Nyaan and suisen indexes read to 100k characters |

The header was written independently from these descriptions; no catalog code was copied. LEMON `Circulation` (connection refused then) was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)). Not inspected: ACL (no bounded-flow API).

## Fetched 2026-10-29 (GR32)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| Library Checker enumerate_triangles | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/enumerate_triangles/task.md | 2026-10-29 | `triangleProductSum` contract: simple graph, sum of x_a x_b x_c mod 998244353, N, M <= 10^5 (`info.toml`) |
| Library Checker counting_c4 | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/counting_c4/task.md | 2026-10-29 | `countC4PerEdge`: 4-cycles through each edge, parallel edges allowed, N, M <= 3 * 10^5 (`info.toml`) |
| maspypy count_C3_C4, count_P3_P4_P5, count_K4, find_C4 | https://raw.githubusercontent.com/maspypy/library/main/graph/count/count_C3_C4.hpp | 2026-10-29 | Totals and pointwise C3/C4 (`countC3C4PerVertex`); per-vertex paths with 3, 4, 5 vertices (`count_P3_P4_P5.hpp`, `countPathsP3P4P5`); K4 by bitsets on each out-neighbourhood, O(m^1.5 + m^2 / w) (`count_K4.hpp`); one 4-cycle witness (`find_C4.hpp`, CF 1468M) |
| Koosaga count_4_cycles | https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/graph/count_4_cycles.cpp | 2026-10-29 | Per-edge 4-cycle counts with parallel edges by multiplicity |
| OI Wiki 环计数 | https://oi-wiki.org/graph/rings-count/ | 2026-10-29 | Degree-ordered triangle and 4-cycle counting, O(m sqrt(m)); per-edge triangle counts (HDU 6184) |
| ei1333, suisen, hitonanode enumerate_triangles | https://ei1333.github.io/library/graph/others/enumerate-triangles.hpp | 2026-10-29 | Aliases of `enumerateTriangles` (suisen https://suisen-cp.github.io/cp-library-cpp/library/graph/enumerate_triangles.hpp, hitonanode https://hitonanode.github.io/cplib-cpp/other_algorithms/enumerate_triangles.hpp); simple graphs only |
| NetworkX triads | https://networkx.org/documentation/stable/reference/algorithms/triads.html | 2026-10-29 | `triadicCensus`: the 16 triad names and their order |
| NetworkX triads.py | https://raw.githubusercontent.com/networkx/networkx/main/networkx/algorithms/triads.py | 2026-10-29 | `TRICODES`, `TRIAD_NAMES` and the `_tricode` bit order, embedded verbatim in the tester as the census oracle |
| tko919 enumtriangle | https://raw.githubusercontent.com/tko919/library/main/Graph/enumtriangle.hpp | 2026-10-29 | `EnumTriangle(n, es, query)`: degree-ordered orientation, `query(u, v, w, i, j, k)` with the three edge indices; alias of `enumerateTriangleEdges` |
| NetworkX cluster.py | https://raw.githubusercontent.com/networkx/networkx/main/networkx/algorithms/cluster.py | 2026-10-29 | `clustering` (undirected and unweighted directed), `transitivity`, `square_clustering` (the `potential` formula of the current code), `generalized_degree`: contracts and oracles of `localClustering`, `directedClustering`, `transitivity`, `squareClustering`, `generalizedDegree`; weighted clustering (undirected and directed) and `average_clustering`: contracts and oracles of `localClusteringWeighted`, `directedClusteringWeighted`, `averageClustering` |
| Nyaan, KACTL, cp-algorithms | https://nyaannyaan.github.io/library/; https://github.com/kth-competitive-programming/kactl/tree/main/content/graph; https://cp-algorithms.com/ | 2026-10-29 | Nothing in scope. Nyaan index read to 100k characters |

The header was written independently from these descriptions; no catalog code was copied.

## Fetched 2026-11-03 (GR04)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| cp-algorithms Floyd–Warshall, fixed-length paths | https://cp-algorithms.com/graph/all-pair-shortest-path-floyd-warshall.html; https://cp-algorithms.com/graph/fixed_length_paths.html | 2026-11-03 | Negative-cycle pairs through a vertex k with d[k][k] < 0; exact-k min-plus power and the at-most-k loop reduction |
| cp-algorithms D'Esopo–Pape | https://cp-algorithms.com/graph/desopo_pape.html | 2026-11-03 | Deque rule (never queued: back; processed and improved: front); negative weights without negative cycles; exponential worst case (hence the bellmanFord fallback) |
| suisen minmax_floyd_warshall | https://suisen-cp.github.io/cp-library-cpp/library/graph/minmax_floyd_warshall.hpp | 2026-11-03 | Arcs in weight order with bitset closure of every new pair, O(n^3 / w); `minimaxFloydWarshall` (an explicit stack replaces its recursion) |
| maspypy top2_dijkstra | https://maspypy.github.io/library/graph/shortest_path/top2_dijkstra.hpp | 2026-11-03 | Nearest and second-nearest distinct source; `top2Dijkstra` |
| Koosaga graph listing | https://github.com/koosaga/olympiad/tree/master/Library/codes/graph | 2026-11-03 | File name `negative_cycle_msqrtnlogw.cpp` only (code not read): Goldberg O(m sqrt(n) log(N)) scaling in a contest catalog. `negativeSsspScaling` follows Goldberg's scheme (bit scaling, refine by layer cut or path elimination) without the paper; its proofs are in [013-shortest_path_advanced.md](013-shortest_path_advanced.md) |
| NetworkX shortest paths, distance measures | https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html; https://networkx.org/documentation/stable/reference/algorithms/distance_measures.html | 2026-11-03 | `johnson`, `floyd_warshall_predecessor_and_distance`, `astar_path`, `bidirectional_dijkstra`, `goldberg_radzik`; eccentricity, radius, diameter, center, periphery |
| OI Wiki shortest paths | https://oi-wiki.org/graph/shortest-path/ | 2026-11-03 | Johnson reweighting, SPFA variants (not adopted), Floyd-based minimum cycle and closure (rows 68, 40) |
| ei1333, Nyaan, hitonanode, KACTL, maspypy indexes | https://ei1333.github.io/library/; https://nyaannyaan.github.io/library/; https://hitonanode.github.io/cplib-cpp/; https://github.com/kth-competitive-programming/kactl/tree/main/content/graph; https://maspypy.github.io/library/ | 2026-11-03 | Aliases: warshall-floyd, radix-heap Dijkstra, SPFA, Dial; ei1333 and Nyaan indexes read to 100k and 200k characters |
| CSES problem set | https://cses.fi/problemset/task/1202 | 2026-11-03 | Investigation (count, minimum and maximum arcs over shortest paths) |

The headers were written independently from these descriptions; no catalog code was copied.

## Fetched 2026-11-03 (GR05)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy tree, tree_monoid, lazy_tree_monoid | https://maspypy.github.io/library/graph/tree.hpp; https://maspypy.github.io/library/graph/ds/tree_monoid.hpp; https://maspypy.github.io/library/graph/ds/lazy_tree_monoid.hpp | 2026-11-03 | Forward and reversed products for noncommutative path folds; edge values at child slots; `max_path` (row 15 `maxPath`); `get_path_decomposition` (ordered `processPath` ranges); rerooted subtree ranges |
| maspypy tree DP, numbering, compress, diameter, centroid, center | https://maspypy.github.io/library/graph/tree_dp/rerooting_dp.hpp; https://maspypy.github.io/library/graph/tree_dp/O_NK_rerooting_tree_dp.hpp; https://maspypy.github.io/library/graph/tree_dp/subtree_depth_sum.hpp; https://maspypy.github.io/library/graph/ds/bfs_numbering.hpp; https://maspypy.github.io/library/graph/compress_tree.hpp; https://maspypy.github.io/library/graph/tree_diameter.hpp; https://maspypy.github.io/library/graph/find_centroid.hpp; https://maspypy.github.io/library/graph/tree_center.hpp; https://maspypy.github.io/library/graph/tree_dp/subtree_diameter.hpp | 2026-11-03 | `subtree_diameter` (row 14 `subtreeDiameter`, 2026-11-08); rerooting with merge, add-vertex and add-edge callbacks; `BfsNumbering` level ranges and the radius-r query (`diskRanges`); virtual tree output shape; centroid pair |
| Nyaan HLD, rerooting, auxiliary tree | https://nyaannyaan.github.io/library/tree/heavy-light-decomposition.hpp; https://nyaannyaan.github.io/library/tree/rerooting.hpp; https://nyaannyaan.github.io/library/tree/auxiliary-tree.hpp | 2026-11-03 | Ranges in traversal order for noncommutative path queries; all-roots rerooting answers |
| ei1333 HLD, rerooting, diameter | https://ei1333.github.io/library/graph/tree/heavy-light-decomposition.hpp; https://ei1333.github.io/library/graph/tree/rerooting.hpp; https://ei1333.github.io/library/graph/tree/tree-diameter.hpp | 2026-11-03 | Edge mode excluding the LCA; weighted diameter with a path witness |
| suisen HLD, rerooting | https://suisen-cp.github.io/cp-library-cpp/library/tree/heavy_light_decomposition.hpp; https://suisen-cp.github.io/cp-library-cpp/library/tree/rerooting.hpp; https://suisen-cp.github.io/cp-library-cpp/library/tree/rerooting_invertible.hpp | 2026-11-03 | Forest roots; point get and set by vertex; invertible rerooting (not adopted) |
| hitonanode HLD, rerooting, auxiliary tree, Euler tour | https://hitonanode.github.io/cplib-cpp/tree/heavy_light_decomposition.hpp; https://hitonanode.github.io/cplib-cpp/tree/rerooting.hpp; https://hitonanode.github.io/cplib-cpp/tree/auxiliary_tree.hpp; https://hitonanode.github.io/cplib-cpp/tree/euler_tour.hpp | 2026-11-03 | `get(v, p)` for a directed edge in O(1); online auxiliary tree (row 14 `OnlineVirtualTree`) |
| tko919 HLD, rerooting | https://tko919.github.io/library/Graph/hld.hpp; https://tko919.github.io/library/Graph/rerooting.hpp | 2026-11-03 | Aliases only |
| KACTL CompressTree | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/CompressTree.h | 2026-11-03 | Virtual tree parent of the i-th preorder vertex is the LCA of it and its predecessor |
| cp-algorithms HLD, tree painting | https://cp-algorithms.com/graph/hld.html; https://cp-algorithms.com/graph/tree_painting.html | 2026-11-03 | Heavy-first layout; legacy tree painting as an edge-mode path sum |
| OI Wiki HLD, tree DP | https://oi-wiki.org/graph/hld/; https://oi-wiki.org/dp/tree/ | 2026-11-03 | O(n * k) bound of size-bounded tree knapsack merges; long-path decomposition (row 14 `LongPathDecomposition`, 2026-11-08) |
| Library Checker problem list | https://v3.api.judge.yosupo.jp/problems | 2026-11-03 | Tree problems: vertex_add_path_sum, vertex_set_path_composite, vertex_add_subtree_sum, tree_diameter, jump_on_tree |

The headers were written independently from these descriptions; no catalog code was copied. The linear Prüfer encode and decode follow the standard smallest-leaf pointer scheme; no Prüfer page was fetched in this sweep (the 2026-10-06 cp-algorithms and Nyaan index rows list it).

## Fetched 2026-11-04 (GR70)

| Source | URL | Fetched | Used for |
|---|---|---|---|
| suisen level_ancestor | https://suisen-cp.github.io/cp-library-cpp/library/tree/level_ancestor.hpp | 2026-11-04 | Depth-bucket binary search, O(log n) query (row 85 `PreorderLevelAncestor`, 2026-11-08); -1 for k outside [0, depth] |
| OI Wiki long-path decomposition, LCA | https://oi-wiki.org/graph/hld/; https://oi-wiki.org/graph/lca/ | 2026-11-04 | Ladders (long paths extended upward by their length) with 2^h jumps: O(1) k-th ancestor |
| Wikipedia level ancestor problem | https://en.wikipedia.org/wiki/Level_ancestor_problem | 2026-11-04 | Jump-pointer and ladder algorithm; O(n) macro-micro bound (row 94 `LinearLevelAncestor`, GR80); depth form LA(v, d) |
| Menghani–Matani | https://ar5iv.arxiv.org/html/1903.01387 | 2026-11-04 | Depth-bucket O(n) / O(log n) method (row 85 `PreorderLevelAncestor`); online leaf addition (Dietz) cited (not adopted) |
| Library Checker jump_on_tree; Nyaan and maspypy jump | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/tree/jump_on_tree/task.md; https://nyaannyaan.github.io/library/verify/verify-yosupo-graph/yosupo-jump-on-tree.test.cpp; https://maspypy.github.io/library/graph/tree.hpp | 2026-11-04 | O(1) path jump as LCA plus level ancestor (row 85 `jump`, adopted by the 2026-11-08 sweep) |
| Luogu P5903 | https://www.luogu.com.cn/problem/P5903 | 2026-11-04 | Standard O(1) k-th ancestor workload (n 5e5, q 5e6) |
| ei1333, hitonanode, KACTL, cp-algorithms binary lifting | https://ei1333.github.io/library/; https://hitonanode.github.io/cplib-cpp/; https://github.com/kth-competitive-programming/kactl/tree/main/content/graph; https://cp-algorithms.com/graph/lca_binary_lifting.html | 2026-11-04 | No level-ancestor or offline batched form beyond binary lifting |

The header was written independently from these descriptions; no catalog code was copied. Storing jumps only at long-path bottoms is the leaves-only case of Bender and Farach-Colton's Observation 9; their paper was not readable then (403) and was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)).

## Fetched 2026-11-08 (Omission Sweep)

Scope `02`–`07` (SUP23); decisions are in the rows, the folder notes (Omission Sweep 2026-11-08) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used for |
|---|---|
| https://networkx.org/documentation/stable/reference/functions.html | 01: `edgeSubgraph` |
| https://networkx.org/documentation/stable/reference/algorithms/operators.html | 01: `complementGraph` |
| https://ogdf.github.io/doc/ogdf/group__graph-generators.html | 01: `complementGraph` |
| https://maspypy.github.io/library/graph/toposort.hpp | 03: `topologicalSort` |
| https://networkx.org/documentation/stable/reference/algorithms/dag.html | 03: `allTopologicalSorts`; 40: `warshallClosure` |
| https://ei1333.github.io/library/structure/others/plus-minus-one-rmq.hpp | 07: `PlusMinusOneRMQ` |
| https://cp-algorithms.com/graph/rmq_linear.html | 07: `PlusMinusOneRMQ` |
| https://oi-wiki.org/graph/lca/ | 07: `SparseTableLCA`, `lca` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/LCA.h | 07: `SparseTableLCA`, `lca` |
| https://maspypy.github.io/library/graph/fast_lca.hpp | 07: `SparseTableLCA`, `lca` |
| https://ei1333.github.io/library/graph/tree/rmq-lowest-common-ancestor.hpp | 07: `SparseTableLCA`, `lca` |
| https://cses.fi/problemset/task/1685 | 08: `strongConnectivityAugmentation` |
| https://cses.fi/problemset/task/2080 | 14: `LongPathDecomposition`, `build` |
| https://cses.fi/problemset/task/1681 | 53: `countDagPaths` |
| https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html | 12: `apspBfs`; 13: `bidirectionalBfs` |
| https://networkx.org/documentation/stable/reference/algorithms/distance_measures.html | 12: `barycenter` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.distance_measures.centroid.html | 12: `barycenter` |
| https://maspypy.github.io/library/graph/shortest_path/top2_dijkstra.hpp | 13: `nearestTwoSources` |
| https://cses.fi/problemset/task/3303 | 13: `nearestTwoSources` |
| https://cses.fi/problemset/task/1203 | 13: `mandatoryOnShortestPaths` |
| https://oi-wiki.org/graph/tree-diameter/ | 14: `treeDiameter` |
| https://oi-wiki.org/graph/hld/ | 14: `LongPathDecomposition`, `build`; 85: `LevelAncestor`, `jump` |
| https://oi-wiki.org/graph/tree-centroid/ | 14: `subtreeCentroids` |
| https://maspypy.github.io/library/graph/tree_dp/subtree_diameter.hpp | 14: `subtreeDiameter` |
| https://maspypy.github.io/library/graph/tree_dp/O_NK_rerooting_tree_dp.hpp | 14: `subtreeMergeDp` |
| https://cses.fi/problemset/task/1130 | 14: `treeMaximumMatching` |
| https://maspypy.github.io/library/graph/tree_dp/rerooting_dp.hpp | 14: `Rerooting`, `dpParent` |
| https://maspypy.github.io/library/graph/tree_dp/subtree_depth_sum.hpp | 14: `Rerooting`, `dpParent` |
| https://nyaannyaan.github.io/library/tree/euler-tour.hpp | 14: `EulerTour`, `pathRanges`; 15: `TreeGroup`, `pathSum` |
| https://suisen-cp.github.io/cp-library-cpp/library/tree/euler_tour.hpp | 14: `EulerTour`, `pathRanges` |
| https://oi-wiki.org/ds/global-bst/ | 15: `GlobalBalancedTree`, `lca` |
| https://maspypy.github.io/library/graph/tree.hpp | 15: `maxPath` |
| https://maspypy.github.io/library/graph/ds/tree_abeliangroup.hpp | 15: `TreeGroup`, `pathSum` |
| https://github.com/yosupo06/library-checker-problems/tree/master/tree | 15: `TreeGroup`, `pathSum`; 51: `DynamicForest`, `pointSet`, `DynamicForest`, `subtreeFold`; 84: `pathCompositeSum`, `DynamicRerootingDp`, `setEdge`; 85: `LevelAncestor`, `jump` |
| https://oi-wiki.org/basic/prefix-sum/ | 15: `pathAddOffline`, `pathSumStatic` |
| https://cses.fi/problemset/task/1136 | 15: `pathAddOffline`, `pathSumStatic` |
| https://oi-wiki.org/graph/dynamic-tree-divide/ | 16: `MarkedDiameter`, `toggle` |
| https://oi-wiki.org/math/game-theory/impartial-game/ | 21: `graphPathGame` |
| https://maspypy.github.io/library/game/graph_path_game.hpp | 21: `graphPathGame` |
| https://oi-wiki.org/graph/graph-matching/general-match/ | 22: `perfectMatchingAllowedEdges` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/GeneralMatching.h | 22: `perfectMatchingAllowedEdges` |
| https://hitonanode.github.io/cplib-cpp/graph/general_matching.hpp | 22: `perfectMatchingAllowedEdges` |
| https://oi-wiki.org/graph/dominator-tree/ | 24: `dominatorTreeDag` |
| https://oi-wiki.org/graph/dmst/ | 25: `chuLiuEdmonds` |
| https://hitonanode.github.io/cplib-cpp/graph/directed_mst.hpp | 25: `chuLiuEdmonds` |
| https://arxiv.org/abs/2208.02590 | 25: `directedMstDense` |
| https://www.cnblogs.com/xiao-ju-ruo-xjr/p/6699488.html | 26: `OfflineDynamicConnectivityLct` |
| https://oi-wiki.org/ds/lct/ | 26: `OfflineDynamicConnectivityLct`; 51: `DynamicForest`, `pointSet`, `DynamicForest`, `findRoot`, `DynamicForest`, `subtreeFold` |
| https://oi-wiki.org/graph/kth-path/ | 32: `kShortestWalksAll` |
| https://oi-wiki.org/graph/chord/ | 33: `chordalMaximalCliques`, `chordalMinimumCliqueCover` |
| https://networkx.org/documentation/stable/reference/algorithms/chordal.html | 33: `chordalMaximalCliques`, `completeToChordal` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.chordal.chordal_graph_cliques.html | 33: `chordalMaximalCliques` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.chordal.complete_to_chordal_graph.html | 33: `completeToChordal` |
| https://oi-wiki.org/graph/color/ | 34: `bipartiteEdgeColoring` |
| https://github.com/kth-competitive-programming/kactl/blob/main/content/graph/EdgeColoring.h | 34: `bipartiteEdgeColoring` |
| https://ei1333.github.io/library/graph/others/bipartite-graph-edge-coloring.hpp | 34: `bipartiteEdgeColoring` |
| https://maspypy.github.io/library/graph/bipartite_edge_coloring.hpp | 34: `bipartiteEdgeColoring` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/graph/edgecolor_bipartite.cpp | 34: `bipartiteEdgeColoring` |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/bipartite_edge_coloring/task.md | 34: `bipartiteEdgeColoring` |
| https://hitonanode.github.io/cplib-cpp/graph/minimum_steiner_tree.hpp | 36: `steinerTreeDense` |
| https://maspypy.github.io/library/graph/steiner_tree.hpp | 36: `steinerTree` |
| https://oi-wiki.org/graph/steiner-tree/ | 36: `steinerTree` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.steinertree.steiner_tree.html | 36: `metricClosureApproximation` |
| https://networkx.org/documentation/stable/reference/algorithms/approximation.html | 36: `metricClosureApproximation`; 50: `treeDecompositionMinDegree`, `treeDecompositionMinFillIn`; 57: `densestSubgraphPeeling`; 73: `metricTspApproximation` |
| https://maspypy.github.io/library/flow/binary_optimization.hpp | 37: `ternarySubmodularTerm` |
| https://hitonanode.github.io/cplib-cpp/flow/submodular_optimization_via_graph_cut.hpp | 37: `ternarySubmodularTerm`, `allOrNothingPenalty`, `binarySubmodularMinimization` |
| https://oi-wiki.org/graph/graph-matching/stable-match/ | 38: `topTradingCycles` |
| https://maspypy.github.io/library/graph/degree_sequence.hpp | 39: `treeFromDegreeSequence` |
| https://networkx.org/documentation/stable/reference/generators.html | 39: `treeFromDegreeSequence` |
| https://maspypy.github.io/library/graph/tournament.hpp | 39: `tournamentFromScores` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.graphical.is_digraphical.html | 39: `kleitmanWang` |
| https://networkx.org/documentation/stable/reference/generated/networkx.generators.degree_seq.directed_havel_hakimi_graph.html | 39: `kleitmanWang` |
| https://networkx.org/documentation/stable/reference/algorithms/graphical.html | 39: `kleitmanWang`, `isMultigraphical`, `isPseudographical` |
| https://maspypy.github.io/library/graph/reachability.hpp | 40: `countReachable` |
| https://maspypy.github.io/library/graph/bitset/transitive_reduction.hpp | 40: `warshallClosure` |
| https://immortalco.blog.uoj.ac/blog/1955 | 41: `CactusDecomposition`, `distance`, `cactusDiameter` |
| https://oi-wiki.org/graph/block-forest/ | 41: `CactusDecomposition`, `distance` |
| https://github.com/maspypy/library/blob/main/graph/is_cactus.hpp | 41: `isCactus` |
| https://github.com/maspypy/library/blob/main/graph/unicyclic_graph.hpp | 41: `Unicyclic`, `distance` |
| https://networkx.org/documentation/stable/reference/algorithms/core.html | 42: `onionLayers` |
| https://github.com/maspypy/library/blob/main/graph/decompose_complete.hpp | 42: `completeGraphDecomposition` |
| https://github.com/maspypy/library/tree/main/graph | 42: `completeGraphDecomposition` |
| https://github.com/maspypy/library/blob/main/graph/blackbox/scc.hpp | 43: `implicitScc` |
| https://github.com/maspypy/library/tree/main/graph/blackbox | 43: `implicitScc` |
| https://github.com/maspypy/library/blob/main/graph/blackbox/toposort.hpp | 43: `implicitTopologicalSort` |
| https://maspypy.github.io/library/graph/blackbox/toposort.hpp | 43: `implicitTopologicalSort` |
| https://hitonanode.github.io/cplib-cpp/graph/grid_graph_template.hpp | 43: `implicitZeroOneBfs` |
| https://hitonanode.github.io/cplib-cpp/graph/segment_edge_shortest_path.hpp | 43: `implicitZeroOneBfs` |
| https://nyaannyaan.github.io/library/graph/dimension-expanded-graph.hpp | 43: `implicitZeroOneBfs` |
| https://github.com/maspypy/library/blob/main/graph/blackbox/mst.hpp | 43: `implicitBoruvka` |
| https://networkx.org/documentation/stable/reference/algorithms/connectivity.html | 45: `isKEdgeConnected`, `isKVertexConnected`, `allMinimumVertexCuts`, `minimumEdgeCut`, `minimumVertexCut`; 46: `GomoryHuTree`, `kEdgeComponents` |
| https://cp-algorithms.com/graph/edge_vertex_connectivity.html | 45: `minimumEdgeCut`, `minimumVertexCut` |
| https://networkx.org/documentation/stable/reference/algorithms/flow.html | 46: `GomoryHuTree`, `kEdgeComponents`; 65: `capacityScalingMinCostFlow`, `minCostBFlow`; 66: `NetworkSimplex`, `totalCost` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.connectivity.stoerwagner.stoer_wagner.html | 47: `stoerWagnerSparse`, `stoerWagnerDense` |
| https://oi-wiki.org/graph/stoer-wagner/ | 47: `stoerWagnerSparse`, `stoerWagnerDense` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/GlobalMinCut.h | 47: `stoerWagnerSparse`, `stoerWagnerDense` |
| https://hitonanode.github.io/cplib-cpp/combinatorial_opt/matroid_union.hpp | 48: `matroidUnion` |
| https://tko919.github.io/library/Algorithm/matroid.hpp | 48: `weightedMatroidIntersection` |
| https://oi-wiki.org/math/matroid/ | 48: `weightedMatroidIntersection` |
| https://maspypy.github.io/library/graph/find_vertex_cover.hpp | 49: `vertexCoverAtMost` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.treewidth.treewidth_min_fill_in.html | 50: `treeDecompositionMinDegree`, `treeDecompositionMinFillIn` |
| https://networkx.org/documentation/stable/reference/algorithms/index.html | 50: `treeDecompositionMinDegree`, `treeDecompositionMinFillIn`; 67: `cliqueCover` |
| https://cp-algorithms.com/graph/second_best_mst.html | 52: `secondBestMst` |
| https://oi-wiki.org/graph/mst/ | 52: `secondBestMst` |
| https://tko919.github.io/library/Graph/shortestpathremedge.hpp | 52: `replacementPaths` |
| https://networkx.org/documentation/stable/reference/algorithms/tree.html | 52: `kBestSpanningTrees` |
| https://maspypy.github.io/library/graph/count/count_tree_subgraph.hpp | 53: `countSpanningTreesAllSubsets` |
| https://networkx.org/documentation/stable/reference/algorithms/isomorphism.html | 54: `subgraphMonomorphism`, `allIsomorphisms`, `isomorphism`, `subgraphIsomorphism`, `canonicalForm` |
| https://networkx.org/documentation/stable/reference/algorithms/graph_hashing.html | 54: `canonicalForm` |
| https://www.vldb.org/pvldb/vol7/p721-wu.pdf | 55: `fastestPath`, `shortestTemporalPath`, `earliestArrival` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.density.densest_subgraph.html | 57: `densestSubgraphPeeling` |
| https://sites.cs.ucsb.edu/~suri/psdir/alenex03.pdf | 59: `kShortestSimplePaths` |
| https://arxiv.org/html/1512.02157v2 | 59: `kShortestSimplePaths` |
| https://github.com/yosupo06/library-checker-problems/tree/master/graph | 60: `stNumbering`; 63: `FullyDynamicConnectivity`, `addValue` |
| https://github.com/yosupo06/library-checker-problems/blob/master/graph/st_numbering/task.md | 60: `stNumbering` |
| https://maspypy.github.io/library/graph/st_numbering.hpp | 60: `stNumbering` |
| https://ogdf.github.io/doc/ogdf/classogdf_1_1_s_p_q_r_tree.html | 61: `SpqrTree`, `typeOf`, `SpqrTree`, `nodeOfEdge` |
| https://en.wikipedia.org/wiki/SPQR_tree | 61: `SpqrTree`, `typeOf`, `separationPairCount`, `separationPairs` |
| https://ogdf.github.io/doc/ogdf/classogdf_1_1_dynamic_s_p_q_r_tree.html | 61: `SpqrTree`, `nodeOfEdge`, `IncrementalSpqrTree`, `addEdge` |
| https://ogdf.github.io/doc/ogdf/group__decomp.html | 61: `IncrementalSpqrTree`, `addEdge` |
| https://www.mathe2.uni-bayreuth.de/EWS/demoucron.pdf | 62: `planarEmbeddingDmp` |
| https://en.wikipedia.org/wiki/Planarity_testing | 62: `planarEmbeddingDmp`; 91: `IncrementalPlanarity`, `addEdge` |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/dynamic_graph_vertex_add_component_sum/task.md | 63: `FullyDynamicConnectivity`, `addValue`, `FullyDynamicConnectivity`, `insertEdge` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/data_structures/HDLT.cpp | 63: `FullyDynamicConnectivity`, `insertEdge` |
| https://networkx.org/documentation/stable/reference/algorithms/matching.html | 64: `maximumWeightMatching`, `minimumWeightMatching` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/combinatorial_optimization/matching_weighted_sparse.cpp | 64: `maximumWeightMatching` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/combinatorial_optimization/matching_weighted_dense.cpp | 64: `maximumWeightMatchingDense` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.flow.capacity_scaling.html | 65: `capacityScalingMinCostFlow`, `minCostBFlow` |
| https://oi-wiki.org/graph/flow/min-cost/ | 65: `capacityScalingMinCostFlow`, `minCostCirculation` |
| https://maspypy.github.io/library/flow/min_cost_b_flow.hpp | 65: `minCostBFlow` |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/graph/min_cost_b_flow/task.md | 65: `minCostBFlow`; 66: `NetworkSimplex`, `addEdge` |
| https://tko919.github.io/library/Graph/mincostflow.hpp | 65: `minCostBFlow` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/combinatorial_optimization/flow_cost_cubic.cpp | 65: `minCostBFlow` |
| https://hitonanode.github.io/cplib-cpp/flow/mcf_costscaling.hpp | 65: `minCostBFlow` |
| https://hitonanode.github.io/cplib-cpp/flow/networksimplex.hpp | 66: `NetworkSimplex`, `addEdge`, `NetworkSimplex`, `supplyType`, `NetworkSimplex`, `totalCost` |
| https://github.com/kth-competitive-programming/kactl/tree/main/content/graph | 67: `cliqueCover` |
| https://oi-wiki.org/graph/max-clique/ | 67: `cliqueCover` |
| https://maspypy.github.io/library/graph/find_odd_cycle.hpp | 68: `findOddCycle` |
| https://maspypy.github.io/library/graph/find_cycle.hpp | 68: `findChordlessCycle` |
| https://networkx.org/documentation/stable/reference/algorithms/cycles.html | 68: `findChordlessCycle`, `boundedSimpleCycles`; 72: `minimumCycleBasis` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.cycles.simple_cycles.html | 68: `boundedSimpleCycles` |
| https://oi-wiki.org/graph/min-cycle/ | 68: `weightedGirth` |
| https://hitonanode.github.io/cplib-cpp/graph/shortest_cycle01.hpp | 68: `shortestCycleThroughVertex` |
| https://hitonanode.github.io/cplib-cpp/graph/shortest_cycle.hpp | 68: `shortestCycleThroughVertex` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.cycles.minimum_cycle_basis.html | 72: `minimumCycleBasis` |
| https://cses.fi/problemset/task/1690 | 73: `countHamiltonianPaths` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.traveling_salesman.traveling_salesman_problem.html | 73: `minimumHamiltonianPath`, `metricTspApproximation` |
| https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.traveling_salesman.christofides.html | 73: `metricTspApproximation` |
| https://cses.fi/problemset/task/1689 | 73: `knightsTour` |
| https://arxiv.org/abs/2002.04727 | 74: `cutPairs`, `threeEdgeConnectivityCertificate` |
| https://oi-wiki.org/graph/hamilton/ | 77: `tournamentHamiltonianCycle` |
| https://maspypy.github.io/library/graph/outerplanar.hpp | 77: `outerplanarHamiltonianCycle` |
| https://maspypy.github.io/library/graph/shortest_path/nonzero_group_product_shortest_path.hpp | 78: `nonzeroGroupProductShortestPath` |
| https://hitonanode.github.io/cplib-cpp/graph/nonzero_path_of_group_labeled_graph.hpp | 78: `nonzeroGroupProductShortestPath` |
| https://ei1333.github.io/library/graph/shortest-path/shortest-nonzero-path.hpp | 78: `nonzeroGroupProductShortestPath` |
| https://tko919.github.io/library/Graph/opttoposort.hpp | 79: `optimalTopologicalOrder` |
| https://github.com/yosupo06/library-checker-problems/blob/master/tree/rooted_tree_topological_order_with_minimum_inversions/task.md | 79: `optimalTopologicalOrder` |
| https://maspypy.github.io/library/graph/optimal_product_on_tree.hpp | 79: `optimalTopologicalOrder` |
| https://networkx.org/documentation/stable/reference/algorithms/broadcasting.html | 79: `treeBroadcastTime`, `treeBroadcastCenter` |
| https://ei1333.github.io/library/graph/others/extreme-vertex-set.hpp | 83: `ExtremeVertexSets`, `parent` |
| https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/graph/extreme_vertex_sets.cpp | 83: `ExtremeVertexSets`, `parent` |
| https://ei1333.github.io/library/graph/flow/global-minimum-cut-of-dynamic-star-augmented-graph.hpp | 83: `ExtremeVertexSets`, `parent` |
| https://maspypy.github.io/library/graph/ds/static_toptree.hpp | 84: `pathCompositeSum` |
| https://maspypy.github.io/library/graph/ds/dynamic_rerooting_tree_dp.hpp | 84: `pathCompositeSum`, `DynamicRerootingDp`, `setEdge` |
| https://nyaannyaan.github.io/library/tree/dynamic-rerooting.hpp | 84: `DynamicRerootingDp`, `setEdge` |
| https://ei1333.github.io/library/graph/tree/static-top-tree-dp.hpp | 84: `DynamicRerootingDp`, `setEdge` |
| https://oi-wiki.org/dp/dynamic/ | 84: `dynamicDp` |
| https://github.com/yosupo06/library-checker-problems/blob/master/tree/jump_on_tree/task.md | 85: `LevelAncestor`, `jump` |
| https://suisen-cp.github.io/cp-library-cpp/library/tree/level_ancestor.hpp | 85: `PreorderLevelAncestor`, `build` |
| https://ar5iv.labs.arxiv.org/html/1406.7716 | 85: `TreeWeightedAncestor`, `build` |
| https://arxiv.org/abs/2103.00462 | 85: `TreeWeightedAncestor`, `build` |
| https://maspypy.github.io/library/graph/ds/tree_wavelet_matrix.hpp | 88: `TreePathKth`, `sumLess`, `TreePathKth`, `TreeWaveletMatrix`, `countRange` |
| https://ogdf.github.io/doc/ogdf/classogdf_1_1_separator_har_peled.html | 89: `cycleSeparator` |
| https://ogdf.github.io/doc/ogdf/classogdf_1_1_planar_separator_module.html | 89: `cycleSeparator`, `fundamentalCycleSeparator`, `refineSeparator` |
| https://ogdf.github.io/doc/ogdf/classogdf_1_1_separator_dual_f_c.html | 89: `fundamentalCycleSeparator` |
| https://ogdf.github.io/doc/ogdf/namespaceogdf_1_1planar__separators.html | 89: `refineSeparator` |
| https://en.wikipedia.org/wiki/Modular_decomposition | 92: `ModularDecomposition`, `build` |
| https://networkx.org/documentation/stable/reference/algorithms/sparsifiers.html | 93: `greedySpanner`, `baswanaSenSpanner` |
| https://ogdf.github.io/doc/ogdf/group__ga-spanner.html | 93: `greedySpanner`, `baswanaSenSpanner` |

## Fetched 2026-11-08 (GR04/GR05/GR70 Tree-DP Presets)

Read through a summarizing fetch, so code quotes are not byte-checked; catalog indexes were truncated at 100,000 to 200,000 characters.

| Source | URL | Fetched | Used for |
|---|---|---|---|
| maspypy presets | https://maspypy.github.io/library/graph/tree_dp/subtree_depth_sum.hpp; https://maspypy.github.io/library/graph/tree_dp/subtree_hash.hpp | 2026-11-08 | The only shipped presets on a rerooting contract: `subtreeDepthSum` (row 14), `subtreeHash` (row 17) |
| Generic rerooting templates | https://maspypy.github.io/library/graph/tree_dp/rerooting_dp.hpp; https://nyaannyaan.github.io/library/tree/rerooting.hpp; https://ei1333.github.io/library/graph/tree/rerooting.hpp; https://suisen-cp.github.io/cp-library-cpp/library/tree/rerooting.hpp; https://tko919.github.io/library/Graph/rerooting.hpp | 2026-11-08 | No preset in the header |
| suisen tests | https://suisen-cp.github.io/cp-library-cpp/test/src/tree/rerooting/edpc_v.test.cpp; https://suisen-cp.github.io/cp-library-cpp/test/src/tree/rerooting/abc160_f.test.cpp; https://suisen-cp.github.io/cp-library-cpp/test/src/tree/rerooting/abc222_f.test.cpp | 2026-11-08 | Instances in tests, not shipped |
| hitonanode, OI Wiki | https://hitonanode.github.io/cplib-cpp/tree/rerooting.hpp; https://oi-wiki.org/dp/tree/ | 2026-11-08 | Worked examples, not shipped |
| Library Checker | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/tree/tree_path_composite_sum/task.md | 2026-11-08 | Row 84's `pathCompositeSum` |

## Fetched 2026-11-10 (SUP26 Re-review)

Pages the SUP26 re-review agents read to confirm the returns in `Docs/00-notes.md` (SUP26 Re-review 2026-11-10).

- <https://networkx.org/documentation/stable/reference/algorithms/voronoi.html>
- <https://networkx.org/documentation/stable/reference/algorithms/wiener.html>
- <https://networkx.org/documentation/stable/reference/algorithms/tree.html>
- <https://networkx.org/documentation/stable/reference/algorithms/dag.html>
- <https://networkx.org/documentation/stable/reference/algorithms/distance_measures.html>
- <https://networkx.org/documentation/stable/reference/algorithms/edge_connectivity.html>
- <https://raw.githubusercontent.com/maspypy/library/main/graph/base.hpp>
- <https://oi-wiki.org/graph/topo/>
- <https://oi-wiki.org/graph/block-forest/>
- <https://oi-wiki.org/graph/tree-divide/>
- <https://cp-algorithms.com/graph/depth-first-search.html>
- <https://cp-algorithms.com/graph/breadth-first-search.html>
- <https://cp-algorithms.com/graph/fixed_length_paths.html>
- <https://en.wikipedia.org/wiki/Linear_bottleneck_assignment_problem>
- <https://en.wikipedia.org/wiki/Dominator_(graph_theory)>
- <https://en.wikipedia.org/wiki/Arboricity>
- <https://www.boost.org/doc/libs/1_86_0/libs/graph/doc/table_of_contents.html>
- <https://arxiv.org/abs/1310.5037>

## Fetched 2026-11-14 (GR01)

Completeness sweeps of rows 01–04 (three `@researcher` passes and a gap recheck of the whole graph sections of MAS, NYA, EI, SUI and HIT, LC's graph directory, KACTL, CPA, ACL and OI). Adopted with the user's confirmation (2026-11-14): row 01 `addPath`, `addCycle`, `addStar`, `restrictedView`, `graphJoin`, `graphUnion`, `graphIntersection`, `graphDifference`, `graphSymmetricDifference`, `rootedProduct`, `coronaProduct`, `modularProduct`, `mycielskian`, `toUndirected`, `toDirected`, `subdivideEdges`; row 02 `classifyBfsArcs`, `egoGraph`; row 05 `egoGraphWeighted`, `criticalPath`; row 08 `attractingComponents`, `isSemiconnected`; row 95 `inverseLineGraph`, `pathCycleDecomposition`, `bipartiteAfterEdgeRemoval`; row 97 `stochasticGraphApprox`.

- <https://networkx.org/documentation/stable/reference/algorithms/operators.html> — 01: compose, intersection, difference, symmetric_difference, full_join, products (cartesian, tensor, strong, lexicographic, rooted, corona, modular), power
- <https://networkx.org/documentation/stable/reference/algorithms/minors.html> — 01: `contract` aliases
- <https://networkx.org/documentation/stable/reference/generators.html> — 01: mycielskian; 02: ego_graph; 95: inverse_line_graph; 97: stochastic_graph
- <https://networkx.org/documentation/stable/reference/functions.html> — 01: add_path, add_cycle, add_star, restricted_view, to_directed, to_undirected, edge_subgraph
- <https://networkx.org/documentation/stable/reference/algorithms/traversal.html> — 02: bfs_labeled_edges, dfs_labeled_edges
- <https://networkx.org/documentation/stable/reference/algorithms/component.html> — 08: attracting_components, is_semiconnected
- <https://networkx.org/documentation/stable/reference/algorithms/dag.html> — 03: topological_generations, all_topological_sorts, lexicographical_topological_sort
- <https://maspypy.github.io/library/graph/toposort.hpp> — 03: lex_min_toposort with inverse permutation (`topologicalSortEarliest`)
- <https://maspypy.github.io/library/graph/path_cycle_decomposition.hpp> — 95: pathCycleDecomposition
- <https://maspypy.github.io/library/graph/bipartite_vertex_coloring_ng1.hpp> — 95: bipartiteAfterEdgeRemoval
- <https://maspypy.github.io/library/graph/base.hpp> — 01: get_eid (`edgeId`), deg_array_inout (`inDegrees`)
- <https://oi-wiki.org/graph/topo/> — 03: max-heap order (`topologicalSortLargest`); 05: AOE critical path
- <https://oi-wiki.org/graph/concept/> — 01: edge subdivision
- <https://oi-wiki.org/graph/dfs/>, <https://oi-wiki.org/graph/bfs/>, <https://cp-algorithms.com/graph/depth-first-search.html> — 02: DFS arc classification

Gap recheck pages (2026-11-14), each read for graph storage, traversal, ordering and DSU-adapter operations absent from rows 01–04:

- <https://maspypy.github.io/library/> (index; its test-file tail unread), <https://maspypy.github.io/library/graph/decompose_complete.hpp>, <https://maspypy.github.io/library/graph/bracket_graph.hpp>, <https://maspypy.github.io/library/graph/bipartite_vertex_coloring_ng1.hpp>, <https://maspypy.github.io/library/graph/tree_of_unionfind.hpp>, <https://maspypy.github.io/library/graph/path_cycle_decomposition.hpp>
- <https://nyaannyaan.github.io/library/>, <https://nyaannyaan.github.io/library/graph/graph-template.hpp>, <https://nyaannyaan.github.io/library/graph/graph-utility.hpp>, <https://nyaannyaan.github.io/library/graph/topological-sort.hpp>
- <https://ei1333.github.io/library/>, <https://ei1333.github.io/library/graph/graph-template.hpp>
- <https://suisen-cp.github.io/cp-library-cpp/>, <https://suisen-cp.github.io/cp-library-cpp/library/graph/topological_sort.hpp>
- <https://hitonanode.github.io/cplib-cpp/>
- <https://judge.yosupo.jp/>, <https://v3.api.judge.yosupo.jp/problems>, <https://github.com/yosupo06/library-checker-problems/tree/master/graph> (GitHub listing possibly partial)
- <https://github.com/kth-competitive-programming/kactl/tree/main/content/graph> (GitHub listing possibly partial), <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/TopoSort.h>
- <https://cp-algorithms.com/>, <https://cp-algorithms.com/graph/depth-first-search.html>, <https://cp-algorithms.com/graph/breadth-first-search.html>, <https://cp-algorithms.com/graph/topological-sort.html>
- <https://atcoder.github.io/ac-library/production/document_en/index.html>
- <https://oi-wiki.org/graph/>, <https://oi-wiki.org/graph/concept/>, <https://oi-wiki.org/graph/save/>, <https://oi-wiki.org/graph/dfs/>, <https://oi-wiki.org/graph/bfs/>, <https://oi-wiki.org/graph/topo/>, <https://oi-wiki.org/graph/dag/>

Varol–Rotem enumeration (`allTopologicalSorts`, user decision 2026-11-14): Y. L. Varol and D. Rotem, "An algorithm to generate all topological sorting arrangements", The Computer Journal 24(1), 1981, and Algorithm V in Knuth, TAOCP 4A, 7.2.1.2. The algorithm was first reconstructed without them; both were read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)), and the header matches Algorithm V. The tests check it against permutation enumeration.

## Fetched 2026-11-14 (GR02)

Completeness sweeps of rows 05 and 06 (two `@researcher` passes). Adopted with the user's confirmation (2026-11-14): row 05 `shortestPaths` (three-branch dispatch) and `dagLongestPath`; the brief's `zeroOneBfs` ({0, c}), `voronoiCells`, `egoGraphWeighted` and `criticalPath` take their contracts from the pages below. Row 06 gained nothing; its candidates are in [00-notes.md](00-notes.md#gr02-omissions).

- <https://hitonanode.github.io/cplib-cpp/graph/shortest_path.hpp> — 05: `shortest_path::solve` dispatch (`shortestPaths`), `zero_one_bfs` with one positive constant (`zeroOneBfs` {0, c})
- <https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.voronoi.voronoi_cells.html>, <https://raw.githubusercontent.com/networkx/networkx/main/networkx/algorithms/voronoi.py> — 05: `voronoiCells` (outward cells by multi-source Dijkstra; ties undocumented there)
- <https://networkx.org/documentation/stable/reference/generated/networkx.generators.ego.ego_graph.html>, <https://raw.githubusercontent.com/networkx/networkx/main/networkx/generators/ego.py> — 05: `egoGraphWeighted` (inclusive radius, induced subgraph, out-arcs, Dijkstra cutoff)
- <https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html> — 05: single- and multi-source aliases; `dag_longest_path` (`dagLongestPath`, named on that page; its reference page was fetched on 2026-11-15, below)
- <https://oi-wiki.org/graph/topo/>, <https://zh.wikipedia.org/zh-hans/AOE%E7%BD%91> — 05: AOE event times ve/vl, activity slack, critical activities (`criticalPath`)
- <https://raw.githubusercontent.com/maspypy/library/main/graph/shortest_path/bfs_01.hpp>, <https://raw.githubusercontent.com/maspypy/library/main/graph/shortest_path/dijkstra.hpp>, <https://raw.githubusercontent.com/maspypy/library/main/graph/shortest_path/bellman_ford.hpp>, <https://github.com/maspypy/library/tree/main/graph/shortest_path> — 05: root labels of multi-source runs, aliases
- <https://cp-algorithms.com/graph/01_bfs.html>, <https://cp-algorithms.com/graph/bellman_ford.html>, <https://oi-wiki.org/graph/shortest-path/>, <https://cses.fi/problemset/> — 05: slower alternatives (dominated or owned by row 13), aliases
- <https://maspypy.github.io/library/graph/blackbox/mst.hpp>, <https://hitonanode.github.io/cplib-cpp/tsp/mst_edges.hpp>, <https://hitonanode.github.io/cplib-cpp/tsp/minimum_one_tree.hpp> — 06: cost-oracle Prim and the 1-tree bound (row 43 and row 73 follow-ups)
- <https://oi-wiki.org/graph/mst/>, <https://networkx.org/documentation/stable/reference/algorithms/tree.html>, <https://nyaannyaan.github.io/library/graph/kruskal.hpp>, <https://ei1333.github.io/library/graph/mst/boruvka.hpp>, <https://maspypy.github.io/library/graph/minimum_spanning_tree.hpp> — 06: aliases and placements
- <https://en.wikipedia.org/wiki/Minimum_bottleneck_spanning_tree>, <https://en.wikipedia.org/wiki/Kruskal%27s_algorithm>, <https://en.wikipedia.org/wiki/Minimum_spanning_tree> — 06: Camerini bottleneck tree, Filter-Kruskal, reverse-delete (no catalog; omitted)
- Index pages read again: <https://hitonanode.github.io/cplib-cpp/>, <https://maspypy.github.io/library/>, <https://nyaannyaan.github.io/library/>, <https://ei1333.github.io/library/>, <https://suisen-cp.github.io/cp-library-cpp/>, <https://tko919.github.io/library/>, <https://github.com/yosupo06/library-checker-problems/tree/master/graph>, <https://github.com/kth-competitive-programming/kactl/tree/main/content/graph>, <https://cp-algorithms.com/>; <https://maspypy.github.io/library/graph/ds/tree_of_unionfind.hpp> answered HTTP 503 (its source was fetched on 2026-11-15, below)
- Fetched 2026-11-15 (/finish GR02): <https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.dag_longest_path.html> — 05: `dag_longest_path(G, weight, default_weight, topo_order)` returns one longest path of a DAG and raises on an undirected graph; ties follow the topological order supplied or computed (its examples return `[0, 1]` or `[0, 2]`), where `dagLongestPath` takes the smallest end vertex.
- Fetched 2026-11-15 (/finish GR02): <https://raw.githubusercontent.com/maspypy/library/main/graph/tree_of_unionfind.hpp> (moved from `graph/ds/`; the docs page answered HTTP 503) — 06: `tree_of_unionfind(N, query, add_root)` builds the merge tree of an arbitrary union sequence, node N + q per query, with no weights; `KruskalReconstruction` is its Kruskal-ordered, weighted case.

## Fetched 2026-11-15 (GR03)

Completeness sweeps of rows 07–10 (three `@researcher` passes and a gap recheck the user asked for). Adopted: row 07 `lcaSet` and `meet` (user decision 2026-11-15, `meet` kept beside `rerootedLCA`); row 08 `maximumWeightWalk` (user decision) and `reachabilityRealization`; row 09 `evenOutdegreeOrientation`, `localBridges` (user decision) and `BridgesStreaming`. Row 10 gained nothing. Left out: [00-notes.md](00-notes.md#gr03-omissions-2026-11-15).

- <https://oi-wiki.org/graph/lca/> — 07: LCA of a set (the LCA of a union is the LCA of the parts' LCAs; `lcaSet` takes the smallest and largest `t_in`), naive climbing (omitted); `SparseTableLCA` (DFS-order sparse table)
- <https://maspypy.github.io/library/graph/tree.hpp>, <https://maspypy.github.io/library/graph/fast_lca.hpp> — 07: `meet` (XOR of the three pairwise LCAs, the median), `Fast_LCA` (alias of `SparseTableLCA`)
- <https://hitonanode.github.io/cplib-cpp/tree/lowest_common_ancestor.hpp>, <https://nyaannyaan.github.io/library/tree/tree-query.hpp>, <https://suisen-cp.github.io/cp-library-cpp/library/tree/lowest_common_ancestor.hpp>, <https://ei1333.github.io/library/graph/tree/offline-lca.hpp>, <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/LCA.h>, <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/BinaryLifting.h> — 07: aliases (Aliases in [007-lca.md](007-lca.md#aliases))
- <https://suisen-cp.github.io/cp-library-cpp/> — 07: level-ancestor-based LCA (dominated)
- <https://cp-algorithms.com/graph/lca.html> — 07: Euler tour with a segment tree or sqrt decomposition (dominated)
- <https://networkx.org/documentation/stable/reference/algorithms/lowest_common_ancestors.html> — 07: DAG LCA (omitted), `tree_all_pairs_lowest_common_ancestor` (`lcaOffline`)
- <https://cses.fi/problemset/task/1686>, <https://oi-wiki.org/graph/scc/> — 08: `maximumWeightWalk` (Coin Collector; OI Wiki's condensation example), Gabow's path-based SCC (dominated)
- <https://cses.fi/problemset/task/1699> — 08: `reachabilityRealization` (Flight Route Requests: per weak component of the requests, size − 1 arcs, or size when it holds a cycle)
- <https://cses.fi/problemset/task/1682> — 08: Flight Routes Check (alias: the first witness arc of `strongConnectivityAugmentation`)
- <https://networkx.org/documentation/stable/reference/algorithms/component.html>, <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/SCC.h>, <https://nyaannyaan.github.io/library/graph/strongly-connected-components.hpp>, <https://ei1333.github.io/library/graph/connected-components/strongly-connected-components.hpp>, <https://hitonanode.github.io/cplib-cpp/graph/strongly_connected_components.hpp>, <https://github.com/maspypy/library/blob/main/graph/strongly_connected_component.hpp> — 08: aliases (`is_strongly_connected`, `number_*`, `condensation`, `scc_dag`, `GenerateTopologicalGraph`)
- <https://networkx.org/documentation/stable/reference/algorithms/bridges.html>, <https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.bridges.local_bridges.html> — 09: `localBridges` (edge in no triangle; `with_span`, `weight`), `has_bridges`/`bridges` aliases
- <https://cses.fi/problemset/task/2179> — 09: Even Outdegree Edges (`evenOutdegreeOrientation`); the task page was read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check))
- <https://oi-wiki.org/graph/bcc/> — 09: bridges over an edge stream in O(n) memory (LOJ #2788; two union-find spanning forests, `BridgesStreaming`), difference-array bridges (dominated)
- <https://oi-wiki.org/graph/euler/>, <https://cp-algorithms.com/graph/euler_path.html>, <https://networkx.org/documentation/stable/reference/algorithms/euler.html>, <https://hitonanode.github.io/cplib-cpp/graph/eulerian_trail.hpp>, <https://suisen-cp.github.io/cp-library-cpp/library/graph/undirected_eulerian_graph.hpp>, <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/EulerWalk.h> — 10: aliases; adjacency-matrix Hierholzer (dominated)
- Index pages read in full on the recheck: <https://maspypy.github.io/library/>, <https://ei1333.github.io/library/>, <https://nyaannyaan.github.io/library/>, <https://hitonanode.github.io/cplib-cpp/>, <https://suisen-cp.github.io/cp-library-cpp/>, <https://cp-algorithms.com/>; listings possibly partial: <https://github.com/yosupo06/library-checker-problems/tree/master/graph> and `tree`, <https://github.com/kth-competitive-programming/kactl/tree/main/content/graph>
- Named only at the time, read on 2026-11-22 ([Source Check](#fetched-2026-11-22-source-check)): Eswaran and Tarjan, "Augmentation problems", SIAM J. Comput. 5(4), 1976 (`strongConnectivityAugmentation`); Nishizeki and Poljak, the two-forest certificate for 2-edge-connectivity (`BridgesStreaming`); the LOJ #2788 statement; the CSES Even Outdegree Edges task page. Each contract still rests on the proof in its evidence document, which says where the paper differs.

## Fetched 2026-11-22 (Source Check)

The user supplied these copies on 2026-11-22. They are personal study copies, kept local and git-ignored under `95-Resources/13-Papers/` and `95-Resources/14-Web Pages/`; the manifest `95-Resources/99-sources.json` lists them. Page numbers are the PDF's, with the printed ones in parentheses.

| Source and local copy | SHA-256 | Read | Finding |
|---|---|---|---|
| R. E. Tarjan, "Finding optimum branchings", Networks 7(1) (1977) 25–35, https://doi.org/10.1002/net.3230070103; `13-Papers/016-finding_optimum_branchings-tarjan_1977.pdf` | `f609ebdc28889239ecdd589dab1351f4865e97f921f14d58584d36f2e25db643` | pp. 2–7 (26–31): §2 Algorithm BRANCH, Lemmas 1–2, Algorithm ROOT; §3 the O(m log n) implementation | The contraction rule and the O(m log n) bound of row 25. Only edges of positive value enter a branching (step G1), as in `maximumBranching`. The extraction rests on Lemma 2, given without proof ("follow easily by induction", p. 4) and refuted by Camerini et al. See [025-directedmst.md](025-directedmst.md#sources). |
| H. N. Gabow, Z. Galil, T. Spencer, R. E. Tarjan, "Efficient algorithms for finding minimum spanning trees in undirected and directed graphs", Combinatorica 6(2) (1986) 109–122, https://doi.org/10.1007/BF02579168; `13-Papers/017-minimum_spanning_trees_in_directed_graphs-gabow_1986.pdf` | `b4cf7486fe190fd1db5e412fabe4a19ad328ca2e597f5bc5580dc520d035c44e` | p. 1 (109): abstract; pp. 5–7 (113–115): §3 | Directed bound O(n log n + m) with Fibonacci heaps ([00-notes.md](00-notes.md#gr69gr12gr28-omissions)). §3 is the contraction phase of `DirectedMst`: dummy edges make the graph strongly connected, one growth path is extended by a cheapest entering edge, and a closed cycle is contracted after each member's chosen-edge cost is subtracted from its entering edges. The expansion is only cited ([3, 15]), with the remark that a varied expansion serves a specified or unspecified root; no proof. |
| R. Hassin, "Maximum flow in (s,t) planar networks", Inf. Process. Lett. 13(3) (1981) 107, https://doi.org/10.1016/0020-0190(81)90120-4; `13-Papers/018-maximum_flow_in_st_planar_networks-hassin_1981.pdf` | `ad44c8db50a5a5f74126a51ec072af8631adb932b3df004b82e4fe7c17dd1bd4` | p. 1 (107), whole note | Flow `f(i, j) = u(j′) − u(i′)` from dual shortest-path distances; observations (1)–(3) prove saturation of the minimum cut, the capacity bound and conservation. Confirms the flow witness of `planarMinCutDual` ([029-planar_graph.md](029-planar_graph.md#sources)). |
| D. Eppstein, "Dynamic Generators of Topologically Embedded Graphs", SODA 2003, https://arxiv.org/abs/cs/0207082; `13-Papers/019-dynamic_generators_of_embedded_graphs-eppstein_2003.pdf` | `1279b44853a08d2cad121b731b43ecfd102296959acb41923229f8e73e939912` | pp. 1–5: §1, §3 (Lemmas 1–2, tree–cotree decomposition); p. 9: §4.4 | Defines the decomposition `(T, C, X)`; planar maps leave `X` empty (citing his [7]); the genus is computed from the size of `X` (p. 9). The count itself (`2g` leftover edges) is not written out; [029-planar_graph.md](029-planar_graph.md#treecotree-and-treecotree) derives it from Euler's formula. |
| J. H. Reif, "Minimum s-t cut of a planar undirected network in O(n log² n) time", SIAM J. Comput. 12(1) (1983) 71–81, https://doi.org/10.1137/0212005; `13-Papers/020-planar_minimum_st_cut-reif_1983.pdf` | `afb159f89ab3e5da903a4b0aafb1116410895f197e9245c92905dea3ee5d411f` | p. 1 (71): abstract and §1 | O(n log² n) minimum s–t cut for any `s`, `t` of an undirected planar network; the (s, t)-planar case is the older dual shortest path. Confirms the Limits line of [029-planar_graph.md](029-planar_graph.md#limits-and-handoffs). |
| G. F. Italiano, Y. Nussbaum, P. Sankowski, C. Wulff-Nilsen, "Improved algorithms for min cut and max flow in undirected planar graphs", STOC 2011, https://doi.org/10.1145/1993636.1993679; `13-Papers/021-min_cut_and_max_flow_in_planar_graphs-italiano_2011.pdf` | `8f847a89610278ef37f39abd3697d9d232397e05ead41537673e61e7e8d7656f` | p. 1: abstract | O(n log log n) min st-cut and max st-flow for any `s`, `t` in undirected planar graphs. Confirms the same Limits line. |
| M. A. Bender, M. Farach-Colton, "The Level Ancestor Problem simplified", Theoret. Comput. Sci. 321(1) (2004) 5–12, https://doi.org/10.1016/j.tcs.2003.05.002; `13-Papers/022-level_ancestor_problem_simplified-bender_2004.pdf` | `a550723c6f7470322155b2769f8dec0d24b628569914a8ee7d7b78d291926601` | pp. 4–6 (8–10): §3.3 ladders, Lemma 5, Theorem 8, §4 Observation 9 | Ladders double each long path (total at most `2n`); one jump pointer and one ladder answer a query (Theorem 8). Observation 9 lets only descendants carry jump pointers; leaves as the only jump nodes is row 85's O(n + l log n) layout. §4 macro-micro is planned row 94 (GR80). See [085-levelancestor.md](085-levelancestor.md#sources). |
| Y. L. Varol, D. Rotem, "An algorithm to generate all topological sorting arrangements", Comput. J. 24(1) (1981) 83–84, https://doi.org/10.1093/comjnl/24.1.83; `13-Papers/023-generating_all_topological_sorts-varol_1981.pdf` | `5b099e1ca9850e0140c0b0216b5cc81653a34391985026109271b091d5f93bdc` | pp. 1–2 (83–84), rendered (scan) | Fig. 1: a mark moves past its neighbour unless the relation forbids it, else rotates back home. Table 2 runs it with the direction reversed and the main loop started at `i = N`, the form `allTopologicalSorts` uses. At most N − 1 rotations fall between two outputs (p. 84). See [003-toposort.md](003-toposort.md#sources). |
| D. E. Knuth, *The Art of Computer Programming*, vol. 4A pre-fascicles (2005), §7.2.1.2, https://www-cs-faculty.stanford.edu/~knuth/taocp.html; `13-Papers/024-art_of_computer_programming_vol4_prefascicles-knuth_2005.pdf` | `1846455c61cd6af4ded38e3657b7bcda2e841715e83f1d8c71f71fef12624e0e` | pp. 616–617 (pre-fascicle 2B, pp. 24–25), rendered: "Topological sorting" and Algorithm V | The copy compiles pre-fascicles, so its pages differ from the printed 4A. Steps V1–V5 match `allTopologicalSorts` step by step (`j ← a′_k`, `l ← a_{j−1}`, move left unless `l ≺ k`, otherwise rotate back and decrease `k`); the sentinel `a_0 = 0 ≺ k` is the `j > 0` test, and `≺` is tested as given, not closed. |
| K. P. Eswaran, R. E. Tarjan, "Augmentation Problems", SIAM J. Comput. 5(4) (1976) 653–665, https://doi.org/10.1137/0205044; `13-Papers/025-augmentation_problems-eswaran_1976.pdf` | `c0a9bfe6bb670382443af1f6e3e75e2234d83c123e1e984aaf0e1fbfa3e19e2e` | pp. 4–11 (656–663): §2 Theorem 2, Lemma 2, algorithms ST and STRONGCONNECT; §3.1 Theorem 5, Lemmas 4–7, BRCONNECT | Both bounds agree: `max(s, t) + q` arcs (isolated vertices counted apart) and `⌈p/2⌉ + q` edges. The bridge construction is the one of `twoEdgeConnectivityAugmentation`; the strong construction differs from `strongConnectivityAugmentation`. See [008-scc.md](008-scc.md#strongconnectivityaugmentation) and [027-blockcuttree.md](027-blockcuttree.md#sources). |
| T. Nishizeki, S. Poljak, "k-Connectivity and decomposition of graphs into forests", Discrete Appl. Math. 55(3) (1994) 295–301, https://doi.org/10.1016/0166-218X(94)90015-9; `13-Papers/026-k_connectivity_and_forest_decomposition-nishizeki_1994.pdf` | `c3bbd6cd62f06f3af982e62af2c19a77e38bc639ec103fc04e5e7eafdf027204` | pp. 1–3 (295–297): Theorem 1.2 and its proof | Adding a maximum forest of the remaining edges raises the edge connectivity of a k-edge-connected graph by one. The per-edge form behind `BridgesStreaming` is [009-bridges_articulation.md](009-bridges_articulation.md#bridgesstreaming)'s own argument, the same exchange as this proof. |
| H. N. Gabow, R. E. Tarjan, "A linear-time algorithm for a special case of disjoint set union", STOC 1983, https://doi.org/10.1145/800061.808753; `13-Papers/027-special_case_of_disjoint_set_union-gabow_1983.pdf` | `b987b72e0ace5c30605dcd09e384157f535bdeade6d09d1eb9ce3a7836b58f37` | p. 1 (246): abstract; p. 5 (250): application (6) | Static tree set union in O(m + n) on a random-access machine; application (6) makes off-line nearest common ancestors linear. Confirms the note in [007-lca.md](007-lca.md#sources); the variant stays unclaimed. |
| R. E. Tarjan, "Depth-First Search and Linear Graph Algorithms", SIAM J. Comput. 1(2) (1972) 146–160, https://doi.org/10.1137/0201010; `13-Papers/028-depth_first_search-tarjan_1972.pdf` | `20b09e061ee78ff795d8b50d684a93710c08dc294f747b5d06287600e9f3b734` | pp. 10–14 (155–159): §4, Lemmas 9–12, STRONGCONNECT, Theorems 13–14 | Point stack; LOWLINK from tree children and from fronds or cross-links to points still on the stack; a root closes when LOWLINK equals NUMBER. These are the `tarjanScc` rules of [008-scc.md](008-scc.md#sccresult-tarjanscc-and-kosarajuscc). |
| T. Lengauer, R. E. Tarjan, "A fast algorithm for finding dominators in a flowgraph", TOPLAS 1(1) (1979) 121–141, https://doi.org/10.1145/357062.357071; `13-Papers/029-dominators_in_a_flowgraph-lengauer_1979.pdf` | `67adf66719b0702f72d28aed79cc44590b2b5865b86b8dc59085b17f98d9b252` | pp. 5–9 (125–129): Theorems 2–4, Corollary 1, steps 1–4; pp. 11–12 (131–132): LINK and EVAL; pp. 19–20 (139–140): Appendix B | Steps 2–4 and the sophisticated EVAL and LINK match `dominatorTree` line by line. See [024-dominatortree.md](024-dominatortree.md#sources). |
| K. D. Cooper, T. J. Harvey, K. Kennedy, "A Simple, Fast Dominance Algorithm", Rice University report, 2001, https://www.cs.tufts.edu/comp/150FP/archive/keith-cooper/dom14.pdf; `13-Papers/030-simple_fast_dominance_algorithm-cooper_2001.pdf` | `2454168c21a1dfeeb5ab91a1057a94964cd722c7109e0afd3c5da630527fe232` | p. 1: abstract; p. 4: iterative framework; pp. 7–8: complexity analysis, Figure 5 | At most d(G) + 3 passes of O(N + E·D) each, and no O(V·E) bound; Figure 5 is the frontier walk. See [024-dominatortree.md](024-dominatortree.md#sources). |
| P. M. Camerini, L. Fratta, F. Maffioli, "A note on finding optimum branchings", Networks 9(4) (1979) 309–312, https://doi.org/10.1002/net.3230090403; `13-Papers/031-note_on_optimum_branchings-camerini_1979.pdf` | `13a681b7f1f7d1921016f1df317cb88f74c38b606d8c902a594347f8369bd269` | pp. 1–4 (309–312), whole note | Counterexample to Tarjan's Lemma 2; the forest F of chosen edges and algorithm LEAF, which is the climb of `DirectedMst::arborescence`; MAX must return updated values. The proof of LEAF is deferred to their reference [3], "The K best spanning arborescences of a network" (then "to be published"); that paper is the next row. |
| P. M. Camerini, L. Fratta, F. Maffioli, "The K best spanning arborescences of a network", Networks 10(2) (1980) 91–110, https://doi.org/10.1002/net.3230100202; `13-Papers/048-k_best_spanning_arborescences-camerini_1980.pdf` | `190b32133bfa78f285216fb9420e728e5755fe4b32600fa6326fd0d033b070ba` | pp. 1–19 (91–109), whole paper; the claim rests on §3, pp. 3–7 (93–97): Lemmas 3.1–3.3, procedure BEST, Properties 3.1–3.6 and the correctness proof of its expanding phase | Proves the expanding phase of BEST, which the paper calls analogous to LEAF. It matches the climb of `DirectedMst::arborescence` for every cycle that avoids the root, but does not cover the cycles through the root that the root-independent contraction creates; details in [025-directedmst.md](025-directedmst.md#sources). |
| J. Westbrook, R. E. Tarjan, "Maintaining bridge-connected and biconnected components on-line", Algorithmica 7 (1992) 433–464, https://doi.org/10.1007/BF01758773; `13-Papers/032-online_bridge_and_biconnected_components-westbrook_1992.pdf` | `cf9b086398faf01df4d6be025af5499ac1b8d04447f8bf0f704cf25f1d8faee0` | pp. 4–9 (436–441): §2 Lemmas 1–2, Theorem 1; §3 Theorem 2 | Block forest of vertex and block nodes; a linking insertion everts the smaller tree, a cycle condenses the block nodes of the path. O(n log n + m) in total (Theorem 2). Confirms `IncrementalBlockCutTree` ([027-blockcuttree.md](027-blockcuttree.md#sources)). |
| A. J. Hoffman, "Some recent applications of the theory of linear inequalities to extremal combinatorial analysis", Proc. Symp. Appl. Math. 10 (1960) 113–127, reprinted in Hoffman's selected papers (2003), https://doi.org/10.1090/psapm/010/0114759; `13-Papers/033-selected_papers-hoffman_2003.pdf` | `18c62695dd8568d1ec021f2d6b05d7af04bd05cf64fa217536cb75f8185bdaec` | pp. 289, 293–294 (volume 244, 248–249; Proc. 113, 117–118): §3, the circulation theorem | The theorem with node bounds `c_i ≤ inflow − outflow ≤ d_i`; with `c = d = −b` its condition reads `b(S) ≤ Σ_out hi − Σ_in lo`. See [030-flow_with_demands.md](030-flow_with_demands.md#sources). |
| Library Checker, Minimum Cost b-flow, https://judge.yosupo.jp/problem/min_cost_b_flow; `14-Web Pages/003-library_checker_min_cost_b_flow-minimum_cost_b_flow.pdf` | `b9a938a47b34c41771f4d482ab85bc6e870b64c4597474799aad0767b031629e` | pp. 1–2 | Agrees with the `task.md` read on 2026-10-13: bounds, supplies, a dual bounded by 10^15 in absolute value, "infeasible", self loops, answers above 2^64. Row 65 (planned). |
| AtCoder ABC393 editorial index, https://atcoder.jp/contests/abc393/editorial; `14-Web Pages/017-atcoder_abc393-editorial.pdf` | `ecf758cf42650e2b819ea0d34640c2aa91a47659a612be8dfc261501bf73596c` | pp. 1–2 | Not applicable: an index of the editorials below. |
| AtCoder ABC393 editorial E, https://atcoder.jp/contests/abc393/editorial/12259; `14-Web Pages/017-atcoder_abc393_e-editorial.pdf` | `f28d7ab9784c5ea28604000e6a87b77fa60a1b3734033ca8a587d0f68c7875c9` | pp. 1–2 | Not applicable: divisor counting, no graph claim. |
| AtCoder ABC393 editorial F, https://atcoder.jp/contests/abc393/editorial/12261; `14-Web Pages/017-atcoder_abc393_f-editorial.pdf` | `ccbddf48f46e65ea326651ead1fafc90a32652cfc11826c8193b11d627c9a420` | p. 1 | Not applicable: prefix LIS queries, no graph claim. |
| AtCoder ABC393 editorial G, https://atcoder.jp/contests/abc393/editorial/12256; `14-Web Pages/017-atcoder_abc393_g-editorial.pdf` | `7d00f29fb7d27a1950bf34ac3d6adace0605ac89ac9a0c4f70bbc9c878078b9b` | pp. 1–15 | The min-cost-flow dual: a convex cost on each potential difference `p_v − p_u` is the LP dual of a min-cost b-flow, and optimal potentials are shortest distances in the final residual graph (complementary slackness). The primal-dual algorithm keeps such potentials with nonnegative reduced costs. This backs row 20 `potentials` (a dual certificate) and planned row 44 `minCostPotentials`. |
| Codeforces 1889E, Doremy's Swapping Trees, https://codeforces.com/problemset/problem/1889/E; `14-Web Pages/018-codeforces_1889e-doremys_swapping_trees.pdf` | `19d447a259d6fff49ec0e1cc8f71e1bbcf9783fa58e265f2f50c1b3aa26c0b66` | pp. 1–2 | Not applicable: counting trees reachable by edge-set swaps; it names no operation of rows 28 or 29. |
| Codeforces 845G, Shortest Path Problem?, https://codeforces.com/problemset/problem/845/G; `14-Web Pages/018-codeforces_845g-shortest_path_problem.pdf` | `f174272e9330af2ec924728ef48faa2aba2cdde7f7767f1f7f84da62b00c3290` | pp. 1–2 | Minimum XOR of a 1–n path, repeated edges counted, loops and parallel edges allowed: `XorWalk::minXorWalk`. |
| Luogu P4151 [WC2011] 最大 XOR 和路径, https://www.luogu.com.cn/problem/P4151; `14-Web Pages/018-luogu_p4151-wc2011_max_xor_path.pdf` | `0598278b8ef2635119ede67f78ef1f59c63911ec5f86390d53cc41aad7e7bead` | pp. 2–3, rendered | Maximum XOR of a 1–N path, repeats counted, parallel edges and loops allowed: `XorWalk::maxXorWalk`. |
| Luogu P2046 [NOI2010] 海拔, https://www.luogu.com.cn/problem/P2046; `14-Web Pages/019-luogu_p2046-noi2010_altitude.pdf` | `00efa00be64f87b4e45c70b1f6f36f6c3c41f848c6a5dcd6fe2c3828acacd4b1` | pp. 2–3, rendered | Grid with a traffic value per road and direction, altitude 0 at the north-west corner and 1 at the south-east one: a directed cut between two outer-face vertices, the case of `planarMinCutDual`. |
| Luogu P7916 [CSP-S 2021] 交通规划, https://www.luogu.com.cn/problem/P7916; `14-Web Pages/019-luogu_p7916-csp_s_2021_traffic_planning.pdf` | `96e4f86824df9baf6b4bd72cd0d68bd8734042ff12527199c44f652e15268d4c` | pp. 2–4, rendered | Grid with nonnegative edge weights and up to 50 black or white terminals on rays outside it; colour the grid to minimize the weight of two-coloured edges. That is a cut with many terminals on the outer face, beyond the two-terminal `planarMinCutDual`; it backs no claim of row 29. |
| LEMON, `Circulation` class reference, https://lemon.cs.elte.hu/pub/doc/latest/a00071.html; `14-Web Pages/020-lemon-circulation_class_reference.html` | `caa18f330193682608816ea44d3b92149cc93c58c4233102fd14383130a63b78` | Detailed Description; `barrier()` | Push-relabel feasible circulation with arc bounds and supplies (`Σ sup ≤ 0`; at 0 every supply and demand is met exactly). Its barrier is the infeasibility certificate of row 30. See [030-flow_with_demands.md](030-flow_with_demands.md#sources). |
| SPOJ COT, Count on a tree, https://www.spoj.com/problems/COT/; `14-Web Pages/021-spoj_cot-count_on_a_tree.pdf` | `35c78605f922bdc9d045884408c16a3e0eba4e130685d4428e4cd72cc95aaeac` | pp. 1–2 | k-th smallest vertex weight on a tree path, `N, M ≤ 10^5`: planned package GR73. |
| LibreOJ #2788, CEOI2015 Day 1 管道 (Pipes), https://loj.ac/p/2788; `14-Web Pages/022-loj_2788-ceoi2015_pipes.pdf` | `432f7b3c0894f27af0954bed3df9ab8137d13935f8fdb3633db7379edbebc3a6` | pp. 1–2, rendered | Bridges of an undirected multigraph without loops, not necessarily connected, `N ≤ 100,000`, `M ≤ 6,000,000`, 16 MiB: `BridgesStreaming`. |
| CSES 2179, Even Outdegree Edges, https://cses.fi/problemset/task/2179; `14-Web Pages/023-cses_2179-even_outdegree_edges.pdf` | `c0be2ac833cab837487df20e0617d4f99be2664779b08ad72fe8ccdf48ea1f1e` | pp. 1–2 | Orient every edge so that every out-degree is even, or print IMPOSSIBLE; simple graphs. `evenOutdegreeOrientation` also allows loops and parallel edges. |

## Fetched 2026-11-27 (Omission Sweep)

Candidates of the 2026-11-27 catalog survey, applied the same day; the catalog pages they came from are listed in `00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md` (Sources), and the decisions are in the rows, the folder notes (Omission Sweep 2026-11-27) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used for |
|---|---|
| https://raw.githubusercontent.com/hos-lyric/libra/master/graph/enumerate_unlabeled_graph.cpp | `forEachUnlabeledGraph` |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Graph%20Theory/Persistent%20Centroid%20Decomposition.cpp | candidate check |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Data%20Structures/Centroid%20Decomposition%20Persistent.cpp | `PersistentCentroidDecomposition` |
| https://raw.githubusercontent.com/old-yan/CP-template/main/TREE/MenghaniMatani.md | checked, already in `085-levelancestor.hpp` |
| https://raw.githubusercontent.com/EndlessCheng/codeforces-go/master/copypasta/graph_tree.go | `treeBlockPartition` |
| https://raw.githubusercontent.com/hos-lyric/libra/master/graph/bisimulation.cpp | `colorRefinement (directed)` |
| https://raw.githubusercontent.com/maspypy/library/main/graph/all_cycle_common_vertices.hpp | checked, already in `095-graph_problems.hpp` |
| https://api.github.com/repos/to-omer/competitive-library/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/to-omer/competitive-library/master/crates/competitive/src/graph/path_weighted_matching.rs | `pathWeightedMatching (exactly k)`, `pathWeightedMatching (every k)`, `pathWeightedMatchingInRange` |
| https://raw.githubusercontent.com/drken1215/algorithm/master/Flow/min_cost_tension.cpp | checked, already in `044-differenceconstraints.hpp` |

## Fetched 2026-11-28 (Omission Sweep)

The sources the user placed for the catalog survey, sampled on 2026-11-28 (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, Sampled and Applied 2026-11-28); the decisions are in the rows, the package notes and follow-ups, and the folder notes (Omission Sweep 2026-11-28). Items counts the candidate decisions of this folder citing the key.

| Key | Source | URL | Filed Copy | Items |
|---|---|---|---|---|
| ALGOWIKI | MIT Algorithm Wiki, problem families index, saved page | https://algorithm-wiki.org/families | `95-Resources/14-Web Pages/050-algorithm_wiki-index.pdf` | 6 |
| AMO | Ahuja, Magnanti, Orlin, Network Flows: Theory, Algorithms, and Applications (1993) | https://www.pearson.com/en-us/subject-catalog/p/network-flows-theory-algorithms-and-applications/P200000003466 | `95-Resources/13-Papers/060-network_flows-ahuja_1993.pdf` | 12 |
| CLRS | Cormen, Leiserson, Rivest, Stein, Introduction to Algorithms, 4th ed. (2022) | https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/ | `95-Resources/13-Papers/072-introduction_to_algorithms-cormen_2022.pdf` | 2 |
| EOA | Kao (ed.), Encyclopedia of Algorithms, 2nd ed. (2016) | https://link.springer.com/referencework/10.1007/978-1-4939-2864-4 | `95-Resources/13-Papers/058-encyclopedia_of_algorithms-kao_2016.pdf` | 107 |
| GUSFIELD | Gusfield, Algorithms on Strings, Trees, and Sequences (1997) | https://doi.org/10.1017/CBO9780511574931 | `95-Resources/13-Papers/062-algorithms_on_strings_trees_sequences-gusfield_1997.pdf` | 1 |
| HDCG | Goodman, O'Rourke, Tóth (eds.), Handbook of Discrete and Computational Geometry, 3rd ed. (2017) | https://www.csun.edu/~ctoth/Handbook/HDCG3.html | `95-Resources/13-Papers/070-handbook_of_discrete_computational_geometry-goodman_2017.pdf` | 4 |
| MEHTASAHNI | Mehta, Sahni (eds.), Handbook of Data Structures and Applications, 2nd ed. (2018) | https://www.routledge.com/Handbook-of-Data-Structures-and-Applications/Mehta-Sahni/p/book/9780367572006 | `95-Resources/13-Papers/064-handbook_of_data_structures-mehta_2018.pdf` | 16 |
| NAVARRO | Navarro, Compact Data Structures: A Practical Approach (2016) | https://doi.org/10.1017/CBO9781316588284 | `95-Resources/13-Papers/067-compact_data_structures-navarro_2016.pdf` | 4 |
| SCHRIJVER | Schrijver, Combinatorial Optimization: Polyhedra and Efficiency (2003) | https://link.springer.com/book/9783540443896 | `95-Resources/13-Papers/071-combinatorial_optimization-schrijver_2003.pdf` | 61 |
| SPOJ | SPOJ problem tags, saved page | https://www.spoj.com/problems/tags/ | `95-Resources/14-Web Pages/045-spoj-tags.pdf` | 3 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1 (2011) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/065-taocp_4a-knuth_2011.pdf` | 2 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4B: Combinatorial Algorithms, Part 2 (2022) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/066-taocp_4b-knuth_2022.pdf` | 2 |

## Returned from the Backlog (User Decision 2026-12-18)

The user returned these general forms from the backlog to their rows as planned operations, although no contest source asks for them exactly ([omissions.md](../../00-Guidelines/23-Sweep%20Ledgers/omissions.md), Recorded Decisions, 2026-12-18). The asked case and its source come from the removed backlog lead.

| Row | Operation | Asked case and source |
|---|---|---|
| 088 | `TreePathXorBasis::pathBasis`, `pathContains` | the path maximum subset xor, Luogu P3292 https://www.luogu.com.cn/problem/P3292 |
| 019 | `MaxFlow::isMinCutUnique` on directed graphs | undirected edges only, ShahjalalShohag code-library |
| 013 | `mandatoryOnShortestPaths` for edges | mandatory vertices only, CSES 1203 https://cses.fi/problemset/task/1203 |
| 013 | `shortestPathLexicographic` with nonnegative weights | unit lengths only, UVa 1599 https://onlinejudge.org/external/15/1599.pdf |
| 071 | `mstWeightChange` (any new weight) | raise-only or delete-only single-edge queries, HDU 4126 https://acm.hdu.edu.cn/showproblem.php?pid=4126 |
| 041 | `cactusDiameter` with edge weights | unit-length cactus diameter, Luogu P4244 https://www.luogu.com.cn/problem/P4244 |

## Fetched 2026-12-22 (Index Re-read)

RE05 read the catalog indexes in full ([00-index-reread.md](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-index-reread.md)); each source below states or implements the operations it is listed for. Library files are at the named commit.

| Filed Copy | Title | URL | SHA-256 | Used for |
|---|---|---|---|---|
| `14-Web Pages/079-cses_3357-fixed_length_walk_queries.html` | CSES 3357 Fixed Length Walk Queries | https://cses.fi/problemset/task/3357 | `f75a886acd10d74998434747a693c66e3f90927a0c7250eacc4df1c84fea8c99` | 002: `walkOfLengthExists` |
| `14-Web Pages/079-cses_3111-transfer_speeds_sum.html` | CSES 3111 Transfer Speeds Sum | https://cses.fi/problemset/task/3111 | `bb2e3beb87185406500c28e769f9990c50ad4a68d078dcc38049cde4783972b5` | 006: `pathMinimumSumAllPairs` |
| `14-Web Pages/079-github_maspypy_alg_monoid_diameter-diameter.hpp` | maspypy/library alg/monoid/diameter.hpp (commit a00811c) | https://maspypy.github.io/library/alg/monoid/diameter.hpp | `31dfd0ce0dd38d483c7cf1b98ba379c2269f4004a52f4ed7799b17c146296129` | 014: `TreeDiameterMonoid` |
| `14-Web Pages/079-github_hitonanode_convolution_convolution_on_tree-convolution_on_tree.hpp` | hitonanode/cplib-cpp convolution/convolution_on_tree.hpp (commit d6b5225) | https://hitonanode.github.io/cplib-cpp/convolution/convolution_on_tree.hpp | `3809989ccd2e8eab743f0afda71bd0ab7a1f82ce6f2cb41017438868f9010ff4` | 014: `convolutionOnTree` |
| `14-Web Pages/079-cses_1752-creating_offices.html` | CSES 1752 Creating Offices | https://cses.fi/problemset/task/1752 | `03978e4b30766cc260387547e6fa7fca993e40790251dca94aa2f144146a2427` | 014: `maximumDispersionTree` |
| `14-Web Pages/079-cses_3114-tree_coin_collecting_i.html` | CSES 3114 Tree Coin Collecting I | https://cses.fi/problemset/task/3114 | `cacd76fb0b90b34e0d3b36eede63a452501d39612827cc14ff360a3399ed4ad9` | 014: `treePathThroughMarked` |
| `14-Web Pages/079-cses_3149-tree_coin_collecting_ii.html` | CSES 3149 Tree Coin Collecting II | https://cses.fi/problemset/task/3149 | `960dad550708e23d138c6304b26ea13904e77ecb66c36645bd3df079ef731679` | 014: `treePathCoveringMarked` |
| `14-Web Pages/079-github_maspypy_graph_ds_distance_sum-distance_sum.hpp` | maspypy/library graph/ds/distance_sum.hpp (commit a00811c) | https://maspypy.github.io/library/graph/ds/distance_sum.hpp | `07f74afdb304e4aa7e866a67fb473c1808a89b8ab4afa08dbce4f4d42cb29661` | 016: `DistanceSum::allPairs`, `DistanceSum::set` |
| `14-Web Pages/079-github_ei1333_graph_flow_bipartite_matching-bipartite_matching.hpp` | ei1333/library graph/flow/bipartite-matching.hpp (commit 5b877b0) | https://ei1333.github.io/library/graph/flow/bipartite-matching.hpp | `8b872e1f9b2eb65058c78c850f229e547f00459d79388aa04b2543824a6ca645` | 021: `BipartiteMatching::addVertex`, `BipartiteMatching::eraseVertex` |
| `14-Web Pages/079-github_maspypy_graph_tournament-tournament.hpp` | maspypy/library graph/tournament.hpp (commit a00811c) | https://maspypy.github.io/library/graph/tournament.hpp | `300cb9895c23e86b572a37f0ecc0c85e6fd7789eb4778149cb46398bf986600e` | 039: `tournamentFromScores` |
| `14-Web Pages/079-github_maspypy_graph_decompose_complete-decompose_complete.hpp` | maspypy/library graph/decompose_complete.hpp (commit a00811c) | https://maspypy.github.io/library/graph/decompose_complete.hpp | `5a95031ead9a9d136b5a76347d97f7ca3ad039cc9e4a85706da932250fe79ef2` | 042: `completeGraphDecomposition` |
| `14-Web Pages/079-github_oi_wiki_docs_graph_color-color.md` | OI-wiki/OI-wiki docs/graph/color.md (commit baa9908) | https://oi-wiki.org/graph/color/ | `a7077dcf45978c2735bce252d6ce34bf8f2d73f2573d7c0ae28836edb7ab34cf` | 042: `greedyColoring` |
| `14-Web Pages/079-cses_3158-bus_companies.html` | CSES 3158 Bus Companies | https://cses.fi/problemset/task/3158 | `32699ff73cc267c4f934e6dc96822786c05454e1552077d50dd5d6e744a9aaa2` | 043: `groupShortestPaths` |
| `14-Web Pages/079-github_hitonanode_combinatorial_opt_basepolyhedron-basepolyhedron.hpp` | hitonanode/cplib-cpp combinatorial_opt/basepolyhedron.hpp (commit d6b5225) | https://hitonanode.github.io/cplib-cpp/combinatorial_opt/basepolyhedron.hpp | `2d6e7bcfe8252cc179c758cf48404f20233e4cd7e113bed9a8c58a52814ec2fa` | 048: `basePolyhedronLinearOptimum` |
| `14-Web Pages/079-github_maspypy_matroid_k_forest-k_forest.hpp` | maspypy/library matroid/K_forest.hpp (commit a00811c) | https://maspypy.github.io/library/matroid/K_forest.hpp | `eaaf3af5f2b92840d0d97446591740b301b3e444ac9ae0197ad52bb9a3af4750` | 048: `isKForestPartitionable` |
| `14-Web Pages/079-cses_3407-mst_edge_check.html` | CSES 3407 MST Edge Check | https://cses.fi/problemset/task/3407 | `a6df1870fb9d9779b4ea44a0d461dfd2a25dfa640b1a6627a9d98abd1dc8f429` | 052: `mstContainsEdges` (one-edge sets) |
| `14-Web Pages/079-cses_3408-mst_edge_set_check.html` | CSES 3408 MST Edge Set Check | https://cses.fi/problemset/task/3408 | `0b7e01df944676b12dd2ec0ea1ef4bdd0d12478f3cf00807f139503a451b7d40` | 052: `mstContainsEdges` |
| `14-Web Pages/057-github_maspypy_graph_count_count_independent_set-count_independent_set.hpp` | maspypy/library graph/count/count_independent_set.hpp (commit a00811c) | https://maspypy.github.io/library/graph/count/count_independent_set.hpp | `18cf701ab6f165c7e89b05b86df5620dc0b76914517c9f5cb3940b79ae2e6364` | 053: `countIndependentSetsBySize` |
| `14-Web Pages/079-github_hitonanode_tsp_calc_lkh_alpha-calc_lkh_alpha.hpp` | hitonanode/cplib-cpp tsp/calc_lkh_alpha.hpp (commit d6b5225) | https://hitonanode.github.io/cplib-cpp/tsp/calc_lkh_alpha.hpp | `e1b5781c3aac7f9d74c17dbf20cfc420380d24322c0f28660239bdadb6c0d67e` | 073: `alphaNearness` |
| `14-Web Pages/057-github_hitonanode_tsp_symmetric_tsp-symmetric_tsp.hpp` | hitonanode/cplib-cpp tsp/symmetric_tsp.hpp (commit d6b5225) | https://hitonanode.github.io/cplib-cpp/tsp/symmetric_tsp.hpp | `fe79120c400c8585acd4554226a6917ebe09934e19e759617a8f0f21596714d7` | 073: `threeOptTour`, `doubleBridgeKick` |
| `14-Web Pages/079-cses_1756-acyclic_graph_edges.html` | CSES 1756 Acyclic Graph Edges | https://cses.fi/problemset/task/1756 | `b4c4066a6986d4e18a11dc60413dff7d71fab5a42734a3b0381551c9d018312d` | 095: `acyclicOrientation` |
| `14-Web Pages/079-github_oi_wiki_docs_basic_construction-construction.md` | OI-wiki/OI-wiki docs/basic/construction.md (commit baa9908) | https://oi-wiki.org/basic/construction/ | `2cfb91354123294a42edd7844c0dedb981f0513879ea869ff233d4e089ae692c` | 095: `equalNeighbourSumGraph` |
| `14-Web Pages/079-cses_2402-two_stacks_sorting.html` | CSES 2402 Two Stacks Sorting | https://cses.fi/problemset/task/2402 | `848d6227e431fea0a31e9ecd802683518ee1d29d9ff763bb7b2106ac5196af4e` | 095: `twoStackSort` |
| `14-Web Pages/079-github_maspypy_flow_dynamic_mcf_on_line-dynamic_mcf_on_line.hpp` | maspypy/library flow/dynamic_mcf_on_line.hpp (commit a00811c) | https://maspypy.github.io/library/flow/dynamic_mcf_on_line.hpp | `7a3d08db6af54ae9664338b04e136ea4dda23be02a29f6986b0680f26038ff8b` | 096: `DynamicMinCostFlowOnLine` |
| `14-Web Pages/079-cses_1189-food_division.html` | CSES 1189 Food Division | https://cses.fi/problemset/task/1189 | `7b2eb7d2c8cccfb2590e7986ca18bec77eae0b8bafa5534156fff3d5cec30a37` | 096: `circularTransportCost` |
| `14-Web Pages/079-cses_3217-knight_moves_grid.html` | CSES 3217 Knight Moves Grid | https://cses.fi/problemset/task/3217 | `e489fabe9f2afd029dfa1a5938d979bddc9f27a98470af10b9ea39859537466d` | 043: `gridBfs` (knight moves) |

## Fetched 2026-12-22 (SUP26 Limits Recheck)

| Filed Copy | Title | URL | SHA-256 | Used for |
|---|---|---|---|---|
| `14-Web Pages/080-atcoder_abc306_g-return_to_1.html` | AtCoder ABC306 G Return to 1 | https://atcoder.jp/contests/abc306/tasks/abc306_g | `746b4df0b78ef636f17be378303bce1fb198acf9cf9b9045a76b3c4a36b03e04` | 008: `digraphPeriod` (a closed walk of length 10^(10^100) through vertex 1 exists exactly when the period of vertex 1 divides that length) |
| `14-Web Pages/080-github_spaghetti_source_graph_betweenness_centrality-betweenness_centrality.cc` | spaghetti-source/algorithm graph/betweenness_centrality.cc | https://github.com/spaghetti-source/algorithm/blob/master/graph/betweenness_centrality.cc | `5b88bb88e24b4a3379b267ec4079b95a97c40155f2034f1c184f4a9f4e84cb38` | 097: `betweennessCentralityApprox` (Brandes, undirected, unweighted) |
| `14-Web Pages/080-cses_1676-road_construction.html` | CSES 1676 Road Construction | https://cses.fi/problemset/task/1676 | `0195d95423b9bbf3e896d831851c21f8c903fa7f16e4d84bd810cc10747749cb` | 097: `bondPercolation` |
| `14-Web Pages/080-luogu_sp2415-kirchhof_law.html` | SPOJ RESIST Kirchhof Law (Luogu SP2415) | https://www.luogu.com.cn/problem/SP2415 | `dc83c59eda9b56c1640ccc6210a302445f80aa1b6d7ccc13b403f27a27437597` | 097: `effectiveResistanceApprox` |
| `14-Web Pages/057-codeforces_me_272e-dima_and_horses.html` | Codeforces 272E: Dima and Horses (codeforces.me copy) | https://codeforces.me/contest/272/problem/E | `9f80d3336988aa4728d8a91c2f4d902601a243147f89f720df1202b94db522a4` | 095: `unfriendlyPartition` |
| `14-Web Pages/057-boj_9470-strahler.html` | BOJ Strahler 순서 | https://www.acmicpc.net/problem/9470 | `3b365de73d30f5951061e44b3f99f59e140bc9130f3b6a41a643244ccd26cfd7` | 095: `strahlerNumber` |
| `14-Web Pages/057-qoj_1481-strahler_order.pdf` | QOJ 1481 Strahler Order | https://relia.uk/problem/1481 | `9e87dbdb2888418c8be7392c9c0aedcda40f0dae8eb95cbe9c0215d454d3b338` | 095: `strahlerNumber` |

## Fetched 2026-12-22 (GR02)

Completeness sweep of row 06 (one `@researcher` pass; every statement below read by the session). CSES 3111 is filed under the index re-read above.

| Filed Copy | Title | URL | SHA-256 | Used for |
|---|---|---|---|---|
| `14-Web Pages/082-atcoder_abc214_d-sum_of_maximum_weights.html` | AtCoder ABC214 D Sum of Maximum Weights | https://atcoder.jp/contests/abc214/tasks/abc214_d | `aacdc3b1094a3a26f2b22a527e80c45d9d149d61338f6bb7fae60ce961a67f2d` | 006: `pathMaximumSumAllPairs` |
| `14-Web Pages/082-codeforces_me_915f-imbalance_value_of_a_tree.html` | Codeforces 915F Imbalance Value of a Tree | https://codeforces.me/contest/915/problem/F | `ada59cb9c8dcffde6075ef7c7591f628c1200325d67dcaae9d47dbb8a775371c` | 006: `pathRangeSumAllPairs` |
| `14-Web Pages/082-codeforces_me_437d-the_child_and_zoo.html` | Codeforces 437D The Child and Zoo | https://codeforces.me/contest/437/problem/D | `96f89d7285cb4e266ab08644d4042dc291632f236b34eadf88fc7fa830960729` | 006: `pathMinimumSumAllPairs` (vertex weights) |
| `14-Web Pages/082-codeforces_me_1213g-path_queries.html` | Codeforces 1213G Path Queries | https://codeforces.me/contest/1213/problem/G | `92f40f9dfa91fa585d769b0eea9f25cd607bbcd2feb1b6f4f983f3b2455e69c4` | 006: `KruskalReconstruction: pairCount` |
| `14-Web Pages/082-luogu_p15098-dangerous_city.html` | Luogu P15098 [ICPC 2025 LAC] Dangerous City | https://www.luogu.com.cn/problem/P15098 | `1767322cc7d45e819962062bf5f2e0a00c69dff9bd329c58238e4481fe97913f` | 006: `pathMaximumSums` |
| `14-Web Pages/082-hdu_4424-conquer_a_new_region.html` | HDU 4424 Conquer a New Region | https://acm.hdu.edu.cn/showproblem.php?pid=4424 | `9886fd2442cb457277b49c61e1af6168d63f4ef0d8c686f1e66dacdf59ac2182` | 006: `KruskalReconstruction: bottleneckSums` |
| `14-Web Pages/082-hdu_3938-portal.html` | HDU 3938 Portal | https://acm.hdu.edu.cn/showproblem.php?pid=3938 | `1fe11dc4c5b1004b0fecd7f90beec4603d582e086eded0cc07e69f56ebc20168` | 006: `KruskalReconstruction: pairCount` |
| `14-Web Pages/082-hdu_4750-count_the_pairs.html` | HDU 4750 Count The Pairs | https://acm.hdu.edu.cn/showproblem.php?pid=4750 | `8ff225012b2ec98e7da30df937fd0ecdc7b00fd2bb1f40aa3e92863388f4584c` | 006: `KruskalReconstruction: pairCount` |
| `14-Web Pages/082-atcoder_abc383_e-sum_of_max_matching.html` | AtCoder ABC383 E Sum of Max Matching | https://atcoder.jp/contests/abc383/tasks/abc383_e | `d2463a0aded31c7b5420a2c43303d7023ac1ac00baa709ea6284869b919d81fe` | 006: `bottleneckMatchingSum` |
| `14-Web Pages/082-kattis_inventing-inventing_test_data.html` | Kattis inventing, Inventing Test Data (IPSC 2008) | https://open.kattis.com/problems/inventing | `8a368975d1436131e37d57015d2f5c347fdff1562a9e67bf4cb988e89bfd3e75` | 006: `minimumCompleteGraphWeight` |
| `14-Web Pages/082-luogu_p1195-kou_dai_de_tian_kong.html` | Luogu P1195 口袋的天空 | https://www.luogu.com.cn/problem/P1195 | `58fcdcb089e5f489a59e6b14a8654f32f3c1cb768f8cd6bf0f871d805dafcfc7` | 006: `kruskalComponents` |
| `14-Web Pages/082-leetcode_ca_1168-optimize_water_distribution.html` | LeetCode 1168 Optimize Water Distribution in a Village (leetcode.ca copy) | https://leetcode.ca/all/1168.html | `16de25351ae5aa7b3064538d495dd9aaee534ac17f2f99329763df52bf34fb52` | 006: `kruskalVertexCosts` |
| `14-Web Pages/082-luogu_p2121-chai_di_tan.html` | Luogu P2121 拆地毯 | https://www.luogu.com.cn/problem/P2121 | `e44df926eeaf2c79a02ad32ae06f30c2caeb0484ae2f5b63edbfe5cf9751d65b` | 006: `kruskalComponentsMaximum` |
| `14-Web Pages/082-luogu_p3101-ski_course_rating.html` | Luogu P3101 [USACO14JAN] Ski Course Rating G | https://www.luogu.com.cn/problem/P3101 | `ebaf9be102ae9927165c2d380ed0e2b5afc4e60d0d5611b7cb374db62a6f0c35` | 006: `KruskalReconstruction: componentOfSize` |
| `14-Web Pages/082-ntnu_algo_spanningtree2-spanning_tree.html` | NTNU 演算法筆記, spanning tree | https://web.ntnu.edu.tw/~algo/SpanningTree2.html | `91323f8b6afbb55020f8aa05c3787b089297fedbaf6de448b4693797ad0ecd55` | 006: `KruskalReconstruction: bottleneckTable` (minimum bottleneck path of every pair) |
| `14-Web Pages/082-luogu_p2619-tree_i.html` | Luogu P2619 Tree I | https://www.luogu.com.cn/problem/P2619 | `06b434411f38dce0c547ba7555dff33ead74a259518f732d48445750960b7b8f` | 052: follow-up on GR18 |
| `14-Web Pages/082-luogu_p5540-minimum_product_spanning_tree.html` | Luogu P5540 [BalkanOI 2011] timeismoney | https://www.luogu.com.cn/problem/P5540 | `3c085a4f86980b1af7ed0f5455a5514d21a01c22ba8e62817bef03b12532e59e` | 052: follow-up on GR18 |

## Fetched 2026-12-22 (GR03 Follow-Ups)

Three `@researcher` passes over the contest catalogs for rows 09 and 10 and for fully dynamic SCC. The statements behind the operations added were read and filed:

| Filed Copy | Title | URL | SHA-256 | Used for |
|---|---|---|---|---|
| `95-Resources/14-Web Pages/080-codeforces_me_555e-case_of_computer_network.html` | Codeforces 555E Case of Computer Network | https://codeforces.me/contest/555/problem/E | `49e2e34fc84772e73bb2df9ddd7c1b5f0eafe5bcd6868b9db30d3813078c3975` | 009: `reachabilityOrientation` (existence) |
| `95-Resources/14-Web Pages/080-luogu_p4652-ceoi2017_one_way_streets.html` | Luogu P4652 [CEOI 2017] One-Way Streets | https://www.luogu.com.cn/problem/P4652 | `3a666c81dcf2265a1119cd3814643a882825c0d67b1d8f9bc00ac1a5082e9ed0` | 009: `reachabilityOrientation` (forced edges) |
| `95-Resources/14-Web Pages/080-codeforces_me_732f-tourist_reform.html` | Codeforces 732F Tourist Reform | https://codeforces.me/contest/732/problem/F | `d425922195b504d18b23631453e15acdb5d18850ee3bdceddbf095eb58acb7a5` | 009: `maxMinReachOrientation` |
| `95-Resources/14-Web Pages/080-ptezoj_poj_1438-one_way_traffic.html` | POJ 1438 One-way Traffic (PTEZOJ copy) | https://www.ptezoj.com/d/poj/p/P1438 | `249695e0c6ff334bafe000b684a88900c8369f25b95ae22b23d895115146f186` | 009: `mixedStrongOrientation` |
| `95-Resources/14-Web Pages/080-hdu_5348-mz_loves_endless_loop.html` | HDU 5348 MZL's endless loop | http://acm.hdu.edu.cn/showproblem.php?pid=5348 | `aae047e0d257ab1a5e1efd1e4b161787d7e06ba87e146eb2042f6b6fae088ec9` | 010: `eulerianOrientation` |
| `95-Resources/14-Web Pages/080-hdu_3018-ant_trip.html` | HDU 3018 Ant Trip | http://acm.hdu.edu.cn/showproblem.php?pid=3018 | `a07c84d5d64a5f77075929d6a5af7cd74dac23fca5bdbb01f3192afb3211c988` | 010: `minimumTrailDecomposition` (count) |
| `95-Resources/14-Web Pages/080-luogu_p1636-einstein_draws.html` | Luogu P1636 Einstein学画画 | https://www.luogu.com.cn/problem/P1636 | `6c0e482eecbcd606f945ccc50de929fe8ae9ca7786df5b7ed60515029de43fff` | 010: `minimumTrailDecomposition` (count) |
| `95-Resources/14-Web Pages/080-luogu_cf209c-trails_and_glades.html` | Codeforces 209C Trails and Glades (Luogu copy) | https://www.luogu.com.cn/problem/CF209C | `5b7479fb1afb4baeb2f00913283c729b7378917174cd2b06fd2bed9fa8a6a66b` | 010: `eulerianAugmentation` |
| `95-Resources/14-Web Pages/080-ei1333_graph_others_eulerian_trail.html` | ei1333 library, graph/others/eulerian-trail.hpp | https://ei1333.github.io/library/graph/others/eulerian-trail.hpp | `a378949f3eecadd4dbdfc11a64e5189fa8de20b83d1eac28706785176d7a5f41` | 010: `eulerianTrails` |
| `95-Resources/14-Web Pages/080-github_tko919_graph_euler-euler.hpp` | tko919 library, Graph/euler.hpp | https://raw.githubusercontent.com/tko919/library/main/Graph/euler.hpp | `08114322efcdf9485c19cfc7eeb82922ed7ba0ed81222744118cf6ad62d3a44b` | 010: `eulerianTrails` |

The Codeforces, Luogu, POJ and HDU copies are downloads of 2026-12-22 made while landing (`/merge-pr 6`), with their SHA-256: these pages carry a token, the server time or a timing in every answer, so the contributor's copies, read for the work, had other fingerprints.

QOJ 4000 (n ≤ 50,000, m and q ≤ 100,000; offline dynamic reachability), read for a follow-up on row 40's package, is `95-Resources/14-Web Pages/080-qoj_4000-dynamic_reachability.pdf` (https://relia.uk/problem/4000, SHA-256 `e245247c0f352c88957bec26c36e6d1f094e9820bf49313decf1ca226bce79f4`). HDU 6311: not fetched (an empty page twice).

- `kArcConnectedOrientation`: no contest source for `k > 1`; Codeforces 118E is `k = 1`, which `strongOrientation` answers.
- Fully dynamic SCC (online insertions and deletions): no contest source asks for it. Insert-only: Library Checker `incremental_scc`, QOJ 2214, Codeforces 1989F. Delete-only: Luogu P5163. Row 108 `FullyDynamicScc` is planned with these narrower asked cases as its sources (user decision 2026-11-28; contributor decision 2026-12-22 (mattblferrer), confirming it).

## Fetched 2026-12-25 (Omission Sweep)

Operations adopted from the scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)). The scan read every linked file and statement; copies are in `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip` (SHA-256 `cccb63998b0bd183251ba6d95b6ee333a847eb34f095c74b3bcce3ccc0af1904`), and a library link names the commit read. Contract describes the linked library file. Where the operation's name is narrower, the judge problem asks only that part, and the rest waits in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>). Counts names the sources that ask for the operation (`09-sources.md`, Scope Matching); a linked library not named there is a lead or has no source key. The two statements read for `ImplicitKaryTree` after the independent check are `14-Web Pages/088-boj_11812-kary_tree.html` and `14-Web Pages/088-atcoder_abc321_e-complete_binary_tree.html`.

| Row | Operation | Contract | Counts | Links |
|---|---|---|---|---|
| 005 | dagVertexDeletionLongestPath (vertex whose deletion leaves the shortest longest path) | DAG; for every vertex the longest path avoiding it, O((n+m) log m) | LUOGU | https://www.luogu.com.cn/problem/P3573 https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/print/5_1_006.hpp |
| 007 | ImplicitKaryTree (complete, any arity, heap numbering): kthAncestor, descendantRange (d levels down), lca, distance, countAtDistance | 64-bit n, any arity k >= 1 (k = 1 is a path of up to 10^15 vertices in BOJ 11812, so no walk over its levels). kthAncestor and descendantRange have the parent and the first and last child as their case d = 1 (WERY, any k); lca is where the two paths of distance meet (distance: BOJ 11812, any k); countAtDistance is asked for k = 2 (ATCODER) and planned for any k (user decision 2026-12-25). Every operation costs at most O(log n) for k >= 2; the binary file of reinsirk, a lead, does all but the count in O(1) | WERY, BOJ, ATCODER | https://www.acmicpc.net/problem/11812 https://atcoder.jp/contests/abc321/tasks/abc321_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Complete_Binary_Tree.cpp https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Distance%20between%20nodes%20in%20full%20binary%20tree.cpp https://github.com/wery0/CP-library/blob/9f81524/Other/Full%20k-ary%20tree%20navigation.cpp |
| 008 | minimumVertexBase (fewest vertices reaching all) | digraph; one vertex (smallest index) from each source component, O(n+m) | LUOGU | https://www.luogu.com.cn/problem/P2746 https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/print/5_10_009.hpp |
| 012 | minimumMetricGraph (undirected, edges and total weight) | n x n distance matrix, unreachable pairs allowed, directed flag; edges and total weight of the unique minimal graph, nullopt when inconsistent, O(n^3) | ATCODER | https://atcoder.jp/contests/arc083/tasks/arc083_b https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Graph_Metric_Realization.cpp |
| 012 | NearTreeDistance (tree plus k edges): distance | unweighted undirected graph; distance query in O(k + log n) after O((k+1)(n+m)) | ATCODER | https://atcoder.jp/contests/past202104-open/tasks/past202104_o https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Near_Tree_Distances/components/body.inc |
| 013 | minimumOrPath; maximumAndPath | graph, 64-bit edge labels, s, t, directed flag; path of least OR or greatest AND with vertices and edge IDs, O((B+1)(n+m)) by greedy bits from the top | ATCODER | https://atcoder.jp/contests/abc408/tasks/abc408_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Bitwise_Path.cpp |
| 013 | palindromicShortestWalks (all pairs) | directed or undirected graph with character labels; for every pair the shortest walk spelling a palindrome, with vertices and edge IDs, O((s+1)n^2 + sum m_c^2) | ATCODER | https://atcoder.jp/contests/abc394/tasks/abc394_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Palindromic_Shortest_Paths.cpp |
| 013 | constrainedShortestPath (refuelling, capped resource) | arcs spend and gain a resource capped at C, positive time; Pareto labels per vertex and least time arriving with at least r, O(mC log(mC)) | ATCODER | https://atcoder.jp/contests/abc164/tasks/abc164_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Resource_Constrained_Paths.cpp |
| 013 | gridDistanceQueries (offline point pairs on a weighted grid) | n x m grid with a weight per cell and direction, q pairs; every distance by divide and conquer on the longer side with one shortest path run per separator cell; about nm sqrt(nm) log(nm) + q sqrt(nm) with Dijkstra (the file runs SPFA) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Graphs/Offline%20shortest%20path%20queries%20on%20grid.cpp |
| 014 | treeMaximumDistancePermutation (unweighted tree; value, witness, count) | weighted tree; maximum of sum dist(v, p(v)), one permutation in O(n), number of optimal permutations in O(n^2) | ATCODER | https://atcoder.jp/contests/arc087/tasks/arc087_d https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Tree_Permutation_Distance.cpp |
| 014 | vertexAtDistance (any vertex at distance k from v) | unweighted forest; any vertex at distance k from v or -1, O(log n), by walking toward the farther diameter end | ATCODER | https://atcoder.jp/contests/abc267/tasks/abc267_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Tree_Distance_Layers/components/body.inc |
| 014 | treePathBitwiseSums (AND, OR and XOR, all pairs) | forest with 64-bit edge labels; per bit the number of pairs whose path AND, OR or XOR has it, O((B+1)(n+m)) | YUKI, ATCODER | https://yukicoder.me/problems/no/1843 https://atcoder.jp/contests/abc201/tasks/abc201_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Tree_Path_Bitwise_Counts.cpp |
| 014 | SubtreeDistinctColors: set (vertex), count (subtree) | rooted forest, one value per vertex; number of distinct values in a subtree, recolour, O(log V) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/graph/queries/CountDistinctSubtreeUpdates.h |
| 014 | forestEqualPathPartition (disjoint paths of exactly k vertices, or none) | A forest and k >= 1; the vertex sequence of every path, or none; bottom-up remainders, O(n + m) (ABC397 E) | ATCODER | https://atcoder.jp/contests/abc397/tasks/abc397_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Equal_Tree_Path_Partition.cpp |
| 014 | treeSubsetMedianCount (medians summed over the k-subsets) | Tree with an optional mask of selectable vertices; for given k, the number of vertices minimising the distance sum, added over all k-subsets, in a ring with a binomial callback; O(n) build, O(e - k) per even k, O(1) per odd k | YUKI | https://yukicoder.me/problems/no/3834 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Tree_Subset_Medians.cpp |
| 015 | CaterpillarDecomposition (a path with its neighbours as O(log n) ranges): build, pathNeighbourhood | rooted tree; an order in which a path together with all its neighbours is O(log n) ranges | SSERXHS | https://github.com/SSerxhs/SSerxhs-ICPC-library/blob/4ef733e/code/%E5%9B%BE%E8%AE%BA/%E6%A0%91%E4%B8%8A%E9%97%AE%E9%A2%98/%E6%AF%9B%E6%AF%9B%E8%99%AB%E5%89%96%E5%88%86.cpp |
| 016 | shallowestDecompositionTree (optimal vertex ranking, O(n)) | forest; decomposition tree of minimum height with parent, depth and label, O(n) | BRUNOVSKY, JAAGUP | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/graphs/shallow_decomposition.hpp https://github.com/imsuck/library/blob/86a494a/graph/shallowest_decomposition.hpp https://github.com/jaaguptamme/data-structures/blob/9f2a059/Tree/MadalaimK%C3%B5dundamine.cpp |
| 017 | unicyclicCanonicalForm (equal exactly for isomorphic graphs) | connected graph with n vertices and n edges; canonical vector, equal exactly for isomorphic graphs: AHU ids of the hanging trees, least rotation over both directions | SSERXHS | https://github.com/SSerxhs/SSerxhs-ICPC-library/blob/4ef733e/code/%E5%9B%BE%E8%AE%BA/%E6%A0%91%E4%B8%8A%E9%97%AE%E9%A2%98/%28%E5%9F%BA%E7%8E%AF%29%E6%A0%91%E5%93%88%E5%B8%8C.cpp https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/print/6_1_008.hpp |
| 026 | IncrementalBridgeConnectivityRollback (link-cut tree): addEdge, undo, bridgeCount, twoEdgeConnected | addEdge, undo of the last edge, bridge count, twoEdgeConnected, O(log V) amortized by link-cut tree | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/graph/components/IncrementalBridgesUndo.h |
| 026 | PersistentTwoEdgeConnectivity (prefixes of an edge list): twoEdgeConnected, componentSize, bridgeCount, firstJoined | edge list in order; for any prefix: same component, its size, bridge count; first prefix joining u and v, O(log V log E) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/graph/components/PartiallyPersistentIncrementalBridges.h |
| 026 | OfflineDynamicConnectivityPotential (group differences, over RollbackWeightedDSU): addEdge (interval), insertEdge, eraseEdge (events), query, run | toggled edges carrying a difference in an abelian group; callback with the potential DSU at each snapshot, O(m log m log n) (user decision 2026-12-25) | HYUNJAE | https://github.com/HyunjaeLee/Algorithms/blob/e8238f1/graph/potentialized_offline_dynamic_connectivity.hpp |
| 031 | dagMinimumEdgePathCover (every edge at least once, witness) | DAG; fewest paths covering every edge at least once, with the paths; the walk version for any digraph gives the size only | LUOGU | https://www.luogu.com.cn/problem/P4843 https://github.com/miscalculation53/library/blob/01a8b18/flow/path_cover.hpp |
| 042 | weightedDegeneracyOrdering (least greatest deletion cost, with the order) | Undirected graph with nonnegative vertex weights; core value of each vertex, deletion order and the minimised maximum deletion cost; O((n + m) log n) (ABC267 E) | ATCODER | https://atcoder.jp/contests/abc267/tasks/abc267_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Core_Decomposition.cpp |
| 043 | gridSlideBfs (unlimited rook or bishop moves) | grid with walls, start, orthogonal or diagonal axes; fewest slides to every cell, O(HW) by BFS over maximal segments | ATCODER | https://atcoder.jp/contests/abc246/tasks/abc246_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Grid_Slide_Distances/components/body.inc |
| 043 | gridStrideBfs (at most K cells in a line) | grid with walls, start, K; fewest moves to every cell, O(HW alpha) by deleting visited cells from row and column successor DSUs | ATCODER | https://atcoder.jp/contests/abc170/tasks/abc170_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Grid_Stride_Distances.cpp |
| 043 | lcmMinimumSpanningTree (complete graph, lcm weights) | positive labels; MST of the complete graph with lcm weights, O(A log^2 A), candidates joined to the least multiple of each divisor | YUKI | https://yukicoder.me/problems/no/3827 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/LCM_Spanning_Tree/components/body.inc |
| 043 | complementShortestPathCounts (modular) | Undirected graph given by its non-edges, a source and any modulus; distance, parent and number of shortest paths; layer totals minus the invalid predecessors, O(n + m) (ABC319 G) | ATCODER | https://atcoder.jp/contests/abc319/tasks/abc319_g https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Complement_Shortest_Paths.cpp |
| 048 | matroidPartition (lower and upper class sizes) | one matroid per class, with a lower and an upper size for each; partition into independent classes meeting the bounds (user decision 2026-12-25) | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/linear/matroids/matroid_partitioning.hpp |
| 052 | replacementPaths (unweighted, directed or undirected, every edge) | unweighted graph, s, t; s-t distance after deleting each edge, -1 when cut; BFS reruns only for the b edges alone on their distance layer, O((b+1)(n+m)) | ATCODER | https://atcoder.jp/contests/abc218/tasks/abc218_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Edge_Removal_Distances.cpp |
| 053 | forestSubsetComponentCounts (vertex subsets by induced components) | forest, optional take/omit weight per vertex, ring T; for each k the weighted count of subsets inducing k components, O(n^2) | ATCODER | https://atcoder.jp/contests/abc287/tasks/abc287_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Forest_Subset_Components.cpp |
| 055 | subsequenceShortestPaths (edges as a subsequence of a schedule) | Directed weighted edges (negative allowed), a sequence of edge ids and a source; all distances and the path with schedule positions; one pass, O(n + m + q) (ABC271 E) | ATCODER | https://atcoder.jp/contests/abc271/tasks/abc271_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Subsequence_Shortest_Paths.cpp |
| 062 | hamiltonianCyclePlanarity (cycle plus chords, side of each chord) | cycle 0..n-1 and m chords; inside or outside for each chord, or none, O(m^2) by 2-SAT or bipartite test. Priority reason, lighter: about 30 lines over row 018 against a full planarity test | POJ, LUOGU | http://poj.org/problem?id=3207 https://www.luogu.com.cn/problem/P3209 https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/print/5_10_016.hpp |
| 069 | directedChinesePostman (imbalance min-cost flow) | digraph with nonnegative weights; cost and edge multiplicities (nullopt when the edges do not lie in one SCC), solve_tour(start) gives the closed walk; min-cost flow over degree imbalances | BRUNOVSKY | https://github.com/qandori/cp-library/blob/8c2a0e6/graph/directed_chinese_postman.hpp https://github.com/brunodccarvalho/competitive/blob/98617c1/code/flow/classical.hpp |
| 071 | RollbackMinimumSpanningForest (link-cut tree): addEdge, undo, weight, edges | addEdge, undo of the last edge, current weight and edges, O(log V) amortized by link-cut tree | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/graph/minimumspanningtree/IncrementalMSTUndo.h |
| 073 | hamiltonianPathPosa (randomized link-cut exchanges, undirected or directed, no guarantee) | n and edges, step budget; a Hamiltonian path or empty after random link-cut exchanges, no guarantee | WERY | https://github.com/wery0/CP-library/blob/9f81524/Graphs/Fast%20hamiltonian%20path%20%26%20cycle%20%28directed%29.cpp |
| 073 | travelingSalesman, minimumHamiltonianPath: lexicographically smallest optimum | matrix with missing edges; least length and the smallest optimal order, O(2^n n^2) (user decision 2026-12-25) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Graphs/Shortest%20lex%20min%20hamiltonian%20cycle.cpp |
| 084 | MonochromaticComponentTree (two colours): recolor, setWeight, componentSum | static tree with vertex colours 0/1 and weights; recolour, reweight, sum of the monochromatic component of v, O(log n) | ATCODER | https://atcoder.jp/contests/abc460/tasks/abc460_g https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Dynamic_Color_Component_Sum/components/header.inc |
| 086 | minimumFeedbackVertexSet (subset DP) | digraph on N vertices; the size and the removed set as its witness (the source returns the size only), by enumerating subsets in order of size with a Kahn check, O(2^N N^2) | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/algo/dynamic_programming.hpp |
| 095 | forestDistanceTwoColoringCount (k colours) | forest; colouring with max degree + 1 colours where vertices at distance 1 or 2 differ, and the number of such colourings with k colours, O(n) | ATCODER | https://atcoder.jp/contests/abc133/tasks/abc133_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Forest_Coloring.cpp |
| 095 | orientTreeWalks (most used edge directions, witness) | Tree and m vertex pairs; directs each path so that the sum over edges of the number of used directions (0 to 2) is maximum, sum of min(2, load), with the flips; O(n + m) (AGC025 E) | ATCODER | https://atcoder.jp/contests/agc025/tasks/agc025_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Graph/Tree_Walk_Orientation.cpp |
| 096 | baseballElimination (eliminating set or win assignment) | wins, remaining games (u,v,count), team k, strict flag; the eliminating set or a win assignment, by max flow | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/flow/classical.hpp |
| 096 | matrixRounding (entries, row sums and column sums) | real matrix; integer matrix with every entry, row sum and column sum rounded down or up, by feasible circulation | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/flow/classical.hpp |
| 096 | consecutiveOnesLp (min-cost circulation) | LP whose columns have consecutive ones, >=/<= rows, variable bounds; optimum by min-cost circulation | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/flow/classical.hpp |

Returned from the backlog by this section: `directedChinesePostman`, `hamiltonianPathPosa`, `minimumFeedbackVertexSet`.
