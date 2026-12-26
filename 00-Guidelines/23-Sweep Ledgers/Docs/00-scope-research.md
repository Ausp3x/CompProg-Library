# Scope Research (Restructure R3, SUP38)

## Overview

The library plans many algorithms. This research asked one question about each planned one: does any programming contest need exactly this? It compared the plans with problem lists, contest libraries, and wikis. What a contest asks for stayed in the plan. The rest moved to the [backlog](../backlog.md), a list of ideas that wait for such a source. Read this document to see why a planned algorithm stayed or went, or which source backs it. The rules for the comparison stand in [09-sources.md](../../09-sources.md) (Scope Matching).

**Terms:**

- **Operation:** a function, or a method of a struct, that the library offers.
- **Row:** a line in a folder's list, for one file with its operations.
- **Catalog:** a source that names algorithms, such as a judge's problem list.
- **Key:** the short name of a catalog, such as `CSES`.
- **Verdict:** what the research decided about one operation, such as contest or none.
- **I/O match only:** a problem asks for the same result, but not for the special property of our planned version.
- **Pure generalization:** a planned operation that does more than any contest asks.

## Contracts

### Scope

- **Subject:** restructure R3 measured every planned or missing operation of `02`–`08` against the contest catalogs and moved the ones no contest catalog asks for exactly to the [backlog](../backlog.md) (`01-principles.md`, Completeness; decisions in `10-decisions.md`: 2026-12-11 Completeness over Contest Catalogs and Recheck of Reference-Only Rows, 2026-12-12 Blindspot Check, 2026-12-15 Restructure R3).
- **Rules:** the rules every verdict followed are `09-sources.md`, Scope Matching.
- **Sources:** the sources filed behind the operations kept or added are listed in [00-scope-statements.md](00-scope-statements.md).

### How It Was Done

- **Pass 1:** pass 1 checked the 118 planned rows whose sources were all references (1,386 operations): 275 contest, 78 unclear, 1,033 none; the web-search budget ran out, so 346 verdicts rested on file and title lists only (2026-12-11).
- **Index:** the catalog index of every contest key (173 keys, about 328,000 entries; 24 unavailable, each with its reason) lives in the main checkout's git-ignored `96-Local Testing/.catalog-index/`; `python3 '96-Local Testing/00-Tools/22-catalogs.py' check` validates it and `build` rebuilds it at the pace of every site.
- **Pass 2:** 4,763 operations of `02`–`07` in 18 parts (every pass-1 none, unclear and special verdict, every operation of the 125 mixed-source and 82 contest-only planned rows, and the 446 missing operations of 104 partial rows), each grepped in the index and confirmed by reading the statement or library file (2026-12-11 to 2026-12-12).
- **Rechecks in Pass 2:** two early parts were then re-judged under the later rulings, 85 unclear or snippet verdicts were rechecked through the fallback order, the parts were made consistent with each other, and the 151 operations of nine `08-Python` modules were mirrored from their C++ verdicts.
- **Python Mirrors:** after the apply, every other `08-Python` module was compared by name with its C++ owner rows (`08-Python/Docs/00-notes.md`): `branchAndBound`, `PackedArray: get, set` and `CountMinSketch: add, estimate` followed their C++ operations to the backlog, as did `PackedArray`'s `size`, left alone in `02-Data Structures/040-succinctbitvector.hpp` once its constructor, `get` and `set` had moved.
- **Sort:** the 420 operations whose sources ask only a special case were sorted into capable forms (56, which stay), pure generalizations (355, to the backlog, the asked case added to its row where missing; the POJ 3584 recheck kept 2 of them, Results) and 9 that fit neither (they stay, user decision 2026-12-15).
- **Apply:** the inventories, packages and backlog were rewritten by script from the verdicts, and `05-Mathematics/043-rationalreconstruction.hpp`, which named no source, was researched by `@researcher` (2026-12-15).
- **Provenance:** the per-operation verdicts, notes and sorts are the maintainer's git-ignored `.claude/pause/r3/pass2/final.tsv`, `sort-*.tsv` and `.claude/pause/r3/apply/changes.tsv`; the backlog and this record hold what later work needs.
- **Owner Checks:** the verdicts are per operation; the package that implements a row re-reads its sources in its `/package` step 3 and may bring a backlog entry back when a contest source appears (`01-principles.md`, Completeness).

## Results

### What Did the Verdicts Decide? (2026-12-15)

| Verdict | Operations | Result |
|---|---|---|
| Contest | 2,917 (464 of them I/O match only, 2 from the POJ 3584 recheck) | kept planned (user decision 2026-12-15 for the I/O match only ones) |
| Special, capable form or unsorted | 65 | kept planned |
| Special, pure generalization | 353 | backlog; 93 asked cases added to rows (108 sort entries) |
| None | 1,755 | backlog (25 with a `superset` lead) |
| Unclear | 6 | backlog with the lead |

### What Was Corrected Later? (2026-12-15)

- **POJ 3584:** Small Polynomial Factorization, an integer polynomial of degree at most 10 factored over Z. Pass 2 could not read (poj.org answered 502), so it was read through its PTEZOJ copy on 2026-12-15, so `factorInteger` and `factorIntegerLll` stay in `05-Mathematics/046-polynomial_factorization.hpp`.
- **`OdeStatus`:** `OdeStatus`, the result type of the kept solvers of `05-Mathematics/068-ode_solvers.hpp`, stays although no source names it.
- **Research Row 043:** in the research row of `043-rationalreconstruction.hpp`, `crtReconstructRational` (Codeforces Gym 102354 I, BOJ 18617), `padeApproximant` (Codeforces blog 101628, NTNU), `sumOfRationals` (maspypy, tko919) and `partialFractionSimple` (maspypy, Nyaan) are contest, `rationalReconstruct` is the asked step of the first, and `sumOfRationalsLinear` (maspypy) joined; the rest went to the backlog.

### What Happened to the Rows? (2026-12-15)

38 planned rows lost every operation and left the inventories:

| Folder | Headers |
|---|---|
| `02-Data Structures` | `075-dynamic_permutation.hpp` |
| `03-Geometry` | `047-delaunay3d.hpp`, `049-minimumenclosingellipse.hpp`, `050-alphashape.hpp`, `062-convexdecomposition3d.hpp`, `067-convexhulld.hpp`, `068-movable_separability.hpp`, `070-periodic_triangulation.hpp`, `071-hyperbolic_triangulation.hpp`, `072-mesh3.hpp`, `076-polygon_distance_advanced.hpp`, `078-ellipsoidal_geodesics.hpp`, `079-geometric_coresets.hpp`, `084-geometric_network_design.hpp`, `085-geometric_reconstruction.hpp`, `091-packing_covering.hpp`, `092-persistent_homology.hpp`, `093-polygon_placement.hpp` |
| `04-Graphs` | `072-minimumcyclebasis.hpp`, `089-planarseparator.hpp`, `091-incrementalplanarity.hpp`, `092-modulardecomposition.hpp`, `093-spanner.hpp`, `098-dynamic_matching.hpp`, `100-graph_drawing.hpp`, `101-graph_partitioning.hpp`, `103-metric_embeddings.hpp`, `105-planar_algorithms.hpp`, `106-shortest_path_preprocessing.hpp`, `107-spanning_tree_problems.hpp` |
| `05-Mathematics` | `045-contourintegral.hpp`, `073-quadratic_diophantine.hpp`, `074-sequence_acceleration.hpp`, `079-thueequation.hpp`, `080-multiplicative_weights.hpp`, `081-sparse_elimination.hpp` |
| `06-Miscellaneous` | `047-derandomization.hpp`, `065-boolean_functions.hpp` |

- **Packages:** their 37 packages were deleted and their ids retired (`packages.json`), and package MI12 lost one target.
- **Verified Rows:** the 12 rows whose missing operations all moved are verified (`02-Data Structures` 015, 022, 029; `03-Geometry` 011; `04-Graphs` 001, 028, 029; `05-Mathematics` 067; `06-Miscellaneous` 055, 060; `07-Strings` 011, 017), and their evidence documents name the moved operations.
- **Row That Gained a Case:** `03-Geometry/006-circle.hpp`, which gained the asked case `bresenhamCircle`, is partial with a follow-up on GE02.
- **Follow-ups:** the follow-ups of GR01, GR03, MI02 and MI15 dropped the moved operations, and MI02 and MI15 gained one for the asked cases added to their rows.
- **Sweep Entries:** the `/omission-sweep` entries of 2026-11-27 and 2026-11-28 are marked replaced in part (`omissions.md`).
- **Older Candidates:** the SUP26 one-problem candidates and the unowned handoffs recorded before 2026-11-08 joined the backlog with their leads.

### Which Special Cases Stay Unsorted? (2026-12-15)

- **Rule:** the 9 operations whose sources ask a special case that the sort fitted neither to a capable form nor to a pure generalization stay planned (user decision 2026-12-15); the package that implements each one settles it under `09-sources.md` (Scope Matching), keeping it when its source asks for it exactly and moving it to the backlog otherwise.
- **Notes:** each owner's note points here.

| Header | Operation | Package | Why the sort could not decide |
|---|---|---|---|
| `03-Geometry/025-geometric_median.hpp` | fermatPoint (three points, 120-degree cases) | GE30 | collinear triples are a degenerate case any correct Fermat point handles, so the operation may be the asked one |
| `04-Graphs/082-skew_symmetric_flow.hpp` | fFactor (capacitated) | GR66 | adds only a no-answer status to the asked form that finds the factor when it exists |
| `04-Graphs/082-skew_symmetric_flow.hpp` | SkewFlowResult::ok | GR66 | the same no-answer status, neither a witness nor a wider domain |
| `04-Graphs/057-maximumdensitysubgraph.hpp` | DensestResult::numerator | GR24 | the source asks the vertex set; the exact density beside it is extra derived output |
| `04-Graphs/057-maximumdensitysubgraph.hpp` | DensestResult::denominator | GR24 | as the numerator |
| `05-Mathematics/038-bernoulli.hpp` | bernoulliDenominator | MA19 | Project Euler asks an inverse search over k for a given denominator, not the denominator of a given B_n |
| `05-Mathematics/039-special_functions.hpp` | chebyshevT | MA25 | the source asks the integer coefficients of T_N; the operation evaluates T_n(x) |
| `07-Strings/039-palindrome_advanced.hpp` | isEvenPalstar | ST16 | the source counts substrings that are products of even palindromes; the operation tests one string |
| `08-Python/004-combinatorics.py` | ballotExact | PY01 | the source asks the count with shift K mod 10^9 + 7; the operation is exact but only for K = 0 |

### Which Operations Match Only by Input and Output? (2026-12-15)

- **Rule:** the 464 operations a contest source asks only by their inputs and outputs, without the row's distinctive property (`09-sources.md`, Scope Matching), stay planned (user decision 2026-12-15); the package implementing one keeps it only for a Priority reason (`01-principles.md`).
- **Table:** per header: the operations, the keys, and the research's note on the first of them (the property the source lacks).

| Header | Operations | Keys | Note |
|---|---|---|---|
| `02-Data Structures/011-fenwick_tree_advanced.hpp` | FenwickRangeMax | HDU | I Hate It asks point overwrite + range max (statement read); usually a segment tree, the Fenwick-max form is not required |
| `02-Data Structures/019-treap.hpp` | Treap::count | TITAN | occurrences of a key in an ordered multiset (TITAN AVLTreeMultiset.count) |
| `02-Data Structures/020-balanced_bst.hpp` | lowerBound; split; minLeft; RBST: insert; erase; kth; rank; lowerBound; find; lowerBound; at; BTree (array-backed B+ tree, node size B): insert; erase; lowerBound; TangoTree (O(log log n)-competitive, fixed key set): build; find; lowerBound; FingerSearchTree (level-linked (2,4)-tree, O(log d) search from a finger, O(1) amortized update at a finger): build; split; join; BTree::build (bulk loading from sorted keys, O(n)) | TITAN, OI, ANQOOQIE, LUOGU, MAS | smallest key >= x in an ordered set (P3369 asks strict predecessor/successor only) |
| `02-Data Structures/040-succinctbitvector.hpp` | RRRBitVector (Raman–Raman–Rao block classes and offsets, nH0 + o(n) bits): access; rank0; rank1; select0; select1; HybridBitVector (per-block plain, run-length or sparse encoding): access; rank0; rank1; EliasFano (sd-array: sparse bit vector over a 64-bit universe and monotone sequence): access; rank0; rank1; select0; select1; minGeq; size | SUI, NOSHI, MAS | RRR class/offset encoding (nH0 + o(n) bits) not asked; SUI BitVector::access(i) on a plain rank/select bit vector |
| `02-Data Structures/041-succincttree.hpp` | BalancedParenthesesTree: parent; firstChild; nextSibling; subtreeSize; preorder; depth; lca; findClose; findOpen; excess; rmq; rmqMax; levelAncestor; isAncestor; preorderSelect; height; LOUDS: parent; SuccinctRMQ (Cartesian-tree parentheses excess, 2n + o(n) bits): build; query (leftmost argmin); DFUDS (depth-first unary degree sequence): parent; subtreeSize; preorder; isAncestor; lca; LabeledTree (LOUDS or DFUDS with sorted child labels; cardinal trees as fixed alphabets): labeledChild; parent; SuccinctBinaryTree (balanced parentheses of the derived ordinal tree): leftChild; rightChild; parent; subtreeSize; inorderSelect; lca | OI, MAS, NTNU, LC, YUKI, SUI, KMYK, LEETCODE | BP succinct encoding not asked; OI wiki 树基础 stores parent[u] (只记录父结点), MAS Tree::parent (read) |
| `02-Data Structures/042-vanemdeboas.hpp` | ExponentialSearchTree (Andersson–Thorup, dynamic, fusion-node levels): insert; erase; next; prev | ITMO | Andersson-Thorup exponential search tree not asked; ITMO y-fast trie: insert on w-bit keys (raw wikitext read); LC predecessor_problem also asks contains |
| `02-Data Structures/043-rangetree.hpp` | PrioritySearchTree: build; K2Tree (binary relation, compact k^2-ary quadtree): build; contains; neighbors (row); reverseNeighbors (column); report (rectangle); K2Treap (weighted points, k^2-treap): build; report (rectangle); K2Tree::nearest (closest stored point to a query point, best-first over quadrants) | KOPRICKY, LUOGU, HIT, KACTL | priority search tree (O(n) space, heap on y) not asked; KOPRICKY OrthogonalRangeReport builds a static point structure (read by pass 1) |
| `02-Data Structures/050-dynamic_wavelet.hpp` | DynamicHuffmanWaveletTree::access; DynamicHuffmanWaveletTree::insert; DynamicHuffmanWaveletTree::erase; DynamicHuffmanWaveletTree::rank; DynamicHuffmanWaveletTree::select | TITAN | TITAN DynamicWaveletMatrix gives access on a dynamic sequence; no Huffman-shaped (entropy-space) dynamic wavelet in any contest source |
| `02-Data Structures/060-succinct_sequence.hpp` | SearchablePartialSums::at; SearchablePartialSums::increment; SearchablePartialSums::set; GapEncodedBitVector::access; GapEncodedBitVector::set; GapEncodedBitVector::insert; GapEncodedBitVector::erase; GapEncodedBitVector::rank0; GapEncodedBitVector::rank1; GapEncodedBitVector::select0; GapEncodedBitVector::select1; DynamicSparseVector::at; DynamicSparseVector::set; DynamicSparseVector::insert; DynamicSparseVector::insertNil; DynamicSparseVector::rank; HuffmanWaveletTree::build; HuffmanWaveletTree::access; HuffmanWaveletTree::rank; HuffmanWaveletTree::select; GMRSequence::build; GMRSequence::access; GMRSequence::rank; GMRSequence::select; SuccinctPermutation::inverse; DietzPartialSums::add; DietzPartialSums::prefixSum; RunsPermutation::inverse; AlphabetPartitionedSequence::build; AlphabetPartitionedSequence::access; AlphabetPartitionedSequence::rank; AlphabetPartitionedSequence::select | MAS, TITAN, LC, EI, ACMP, KACTL, ITMO | positional access in a dynamic sequence with insert/erase and sums; succinct space not asked |
| `02-Data Structures/067-dynamicrlestring.hpp` | DynamicRleString::access; DynamicRleString::insert; DynamicRleString::rank; DynamicRleString::select | TITAN | TITAN DynamicWaveletMatrix access(k) on a dynamic string; no run-length dynamic string in contest sources |
| `02-Data Structures/076-classic_structures.hpp` | RedundantBinaryCounter (digits 0 to 2, O(1) worst-case increment and decrement): increment; ResizableArray (O(sqrt n) extra space, O(1) worst-case): pushBack; popBack; at; size; TieredVector (Goodrich-Kloss, n + O(sqrt n) words): at (O(1)); insert (position, O(sqrt n) amortized); erase (position); size | ITMO, OI | O(1) worst-case redundant digits (0 to 2) not asked; ITMO Амортизационный анализ, Двоичный счётчик: increment by one, amortized (raw wikitext read) |
| `02-Data Structures/079-succinct_graphs.hpp` | SequenceGraph::neighbors; SequenceGraph::reverseNeighbors; SequenceGraph::adjacent; SequenceGraph::outDegree; SequenceGraph::inDegree; SequenceGraph::labeledNeighbors; PageGraph::neighbors; PageGraph::degree; PageGraph::adjacent; SuccinctPlanarGraph::neighbors; SuccinctPlanarGraph::degree; SuccinctPlanarGraph::adjacent | OI | adjacency list traversal of u's out-edges; GMR-sequence succinct encoding absent from contest sources |
| `03-Geometry/010-halfplaneintersection.hpp` | halfplaneIntersectionSorted; chebyshevCenterLpApprox | CPA, UVA | sources sort by angle then run the linear deque pass; the O(n) pass on presorted input is not asked as its own entry |
| `03-Geometry/012-segmentintersection.hpp` | reportIntersections (Bentley–Ottmann, output-sensitive, exact rational events; intersecting pairs, endpoint touches optional); reportIntersectionsNaive (all pairs, O(n^2)) | SPAGHETTI, ITMO | exact rational events not asked (SPAGHETTI uses doubles with eps); Bentley-Ottmann reporting all intersections, verified AOJ 1226 and 2448 |
| `03-Geometry/015-convex_polygon_query.hpp` | maxAreaInscribedTriangleQuadratic | KATTIS | second implementation (O(n^2) two pointers) of maxAreaInscribedTriangle; Kattis gives N <= 5000 points, the hull reduces it to the polygon |
| `03-Geometry/018-polygontriangulation.hpp` | triangulateWithHoles (bridging); triangulatePolygonSeidel (randomized trapezoidation, expected O(n log* n)) | ITMO, MAS | bridging not asked; ITMO triangulates polygons with polygonal holes by the monotone method |
| `03-Geometry/022-geometricmst.hpp` | euclideanMstQuadratic (Prim) | LC | Prim O(n^2) is a second implementation of euclideanMst; NTNU Neighbor also lists Prim O(N^2) |
| `03-Geometry/023-circleunion.hpp` | circleUnionAreaPower (power diagram cells, O(n log n) after the diagram) | SPOJ | power-diagram route not asked; second implementation of circleUnionArea |
| `03-Geometry/025-geometric_median.hpp` | geometricMedianApprox (safeguarded Weiszfeld); geometricMedianWeightedApprox | SHOHAG, OI | safeguarded Weiszfeld not asked; geometric_median(p) returns the point minimising the distance sum by nested ternary search |
| `03-Geometry/026-geometry3d.hpp` | Line3: contains; cayleyMenger (exact 288 V^2 from six squared edge lengths, lll) | UFMG, SHOHAG, BEET | exact test not asked (both use eps); UFMG tests a point on a 3D segment, SHOHAG a point's distance to a 3D line |
| `03-Geometry/028-spatial_index.hpp` | boxQuery; boxQuery | ITMO | STR R-tree not asked; ITMO reports the rectangles of a static set that intersect a query rectangle (interval tree, range tree, PST) |
| `03-Geometry/029-point_set_queries.hpp` | PartitionTree (online, linear space, O(sqrt(n) polylog n) query): ctor; halfplaneCount; CuttingTree (online, O(n^(2+eps)) space, polylogarithmic query): ctor; halfplaneCount | LOJ | linear space and O(sqrt(n) polylog n) query not asked; LOJ 6025 (read) asks weighted half-plane sums, count = h=1 instance |
| `03-Geometry/034-pointlocation.hpp` | EntropyLocator (distribution-sensitive, expected query O(H + 1) for a known query distribution): build; locate | ITMO | entropy-bounded expected O(H + 1) query and the query distribution not asked; trapezoidal map builds an online point locator |
| `03-Geometry/035-visibilitypolygon.hpp` | visibilityPolygonTriangulated (expansion) | NTNU | the triangular-expansion method is not asked; NTNU asks the same task as visibilityPolygon (point in a simple polygon to its visible region). |
| `03-Geometry/037-convexhull3d.hpp` | quickhull3; DobkinKirkpatrick (hierarchy over Hull3): ctor; extreme (O(log n)) | KACTL, DACIN | quickhull not asked; KACTL builds the same oriented 3D hull faces incrementally |
| `03-Geometry/039-visibilitygraph.hpp` | visibilityGraphOutputSensitive (Ghosh–Mount); shortestPathAmongObstaclesContinuous (continuous Dijkstra, Hershberger–Suri, O(n log n)) | ITMO | Ghosh-Mount output-sensitive bound not asked; same visibility graph of polygon obstacles (O(n^3), Lee O(n^2 log n)) |
| `03-Geometry/042-randomizedlp.hpp` | lp3d; lp2dDeterministic (Megiddo prune and search, O(n)) | DACIN, LUOGU | a 3D-specific second implementation of the seidelLp row. Instance: DACIN lowdim_lp.cpp (file read, Seidel or Clarkson LP in any fixed d) at d = 3. |
| `03-Geometry/046-weighted_voronoi.hpp` | kNearestSites (point location in orderKVoronoi, O(log n + k) worst case) | LEETCODE, HDU | order-k Voronoi point location (O(log n + k) worst case) is not asked; LC 973 (read) asks the k nearest planar points to one query. HDU 4347 unread. |
| `03-Geometry/052-curve_distance.hpp` | simplifyPolylinePathHull (Hershberger–Snoeyink, O(n log n)) | NTNU | the Hershberger-Snoeyink path-hull O(n log n) method is not asked; NTNU names Douglas-Peucker for the same task and output. |
| `03-Geometry/053-dynamicconvexhull.hpp` | DynamicHullLogarithmic (logarithmic method over deletion-only hulls): insert; erase; contains; DynamicHullRebuild (semi-static, Graham rebuild on hull change): insert; erase; contains; DynamicHullBrodalJacob (amortised O(log n)): insert; erase | ITMO | logarithmic method not asked; same fully dynamic hull insertion (Overmars-van Leeuwen) |
| `03-Geometry/056-circle_placement.hpp` | maxPointsInDiskQuadratic (Chazelle–Lee arrangement, O(n^2)); maxPointsInDiskOutputSensitive (O(n K), K the answer); diskCoverCountsBatched (unit-disk range counting, O(n^(4/3))) | LEETCODE, SHOHAG | the Chazelle-Lee O(n^2) arrangement is not asked; LC 1453 asks the same task (max points in a radius-r disk), solved by angular sweep. |
| `03-Geometry/057-enclosing_shapes.hpp` | minimumEnclosingCircleDeterministic; minimumEnclosingTriangle; minimumVolumeBoundingBox3; minimumPerimeterEnclosingTriangle | LC, NTNU, UVA | Megiddo prune and search O(n) is not asked; LC minimum_enclosing_circle asks the same task. |
| `03-Geometry/058-rectangle_depth.hpp` | rectangleDepthDistribution; rectangleDepthDistributionQuadratic; boxUnionVolume | ATCODER, NTNU, LC, CSES | the O(n^1.5 log n) bound is not asked. typical90 028 (statement read): area covered by exactly k rectangles for every k (coordinates <= 1000). |
| `03-Geometry/059-kgon_klink.hpp` | maxAreaInscribedKgonLargeK; maxAreaInscribedKgonSchieber | NTNU | the concave Monge k-link O(n sqrt(k log n) + n log n) bound is not asked; NTNU Shape2 asks the same task (O(kN + N log N), SMAWK). |
| `03-Geometry/060-wordram_geometry.hpp` | orthogonalIntersectionCountWordRam; rectangleCountOfflineWordRam; maxRectangleOverlapWordRam; inversionCountWordRam; convexHull3WordRam; voronoiWordRam; segmentIntersectionWordRam | CSES, AOJ, LUOGU, OI, KACTL, CPA, NTNU | the word-RAM O(n sqrt(log n)) bound is not asked. CSES 1740 (statement read): count intersection points of n horizontal and vertical segments. |
| `03-Geometry/061-segment_intersection_optimal.hpp` | reportIntersectionsBalaban | SPAGHETTI, ITMO | Balaban O(n log n + k) time with O(n) space not asked; sources report all intersecting pairs (Bentley-Ottmann), same I/O as 012 reportIntersections |
| `04-Graphs/006-mst.hpp` | kargerKleinTarjan | LC | randomized expected O(m) (Karger-Klein-Tarjan) not asked; KOPRICKY Academic/RapidMST.hpp is a Fibonacci-heap MST, not KKT |
| `04-Graphs/013-shortest_path_advanced.hpp` | constrainedShortestPath | POJ | shortest 1-N path within a toll budget; Pareto labels and Lagrangian bound not asked |
| `04-Graphs/019-max_flow.hpp` | MaxFlow::pushRelabelDynamicTrees | AOJ | FIFO push-relabel with dynamic trees not asked; KOPRICKY max_flow_PushRelabel.hpp notes dynamic trees but omits them |
| `04-Graphs/022-matching_general.hpp` | gabowEdmonds | LC | second implementation (Gabow) of maximum general matching |
| `04-Graphs/023-assignment.hpp` | auctionAssignment | LC | Bertsekas auction with epsilon scaling not asked |
| `04-Graphs/025-directedmst.hpp` | chuLiuEdmonds; directedMstDense | LUOGU | O(nm) contraction not asked (fixed-root minimum arborescence) |
| `04-Graphs/026-dynamic_connectivity.hpp` | OfflineDynamicConnectivityLct | LOJ | offline edge insert/delete and connectivity queries; LCT deletion-time spanning forest not required |
| `04-Graphs/033-chordalgraph.hpp` | lexBfs (lexicographic breadth-first order, partition refinement) | NTNU | LexBFS order given with O(V+E) by bucket sort; partition refinement itself not described. |
| `04-Graphs/034-edge_coloring.hpp` | bipartiteEdgeColoring (alternating paths, O(nm)) | CF | second implementation (alternating paths, O(nm)) of the Δ-colour bipartite edge colouring; also BENQ EdgeColorBip.h. |
| `04-Graphs/036-steiner_tree.hpp` | steinerTreeDense (non-terminal subset enumeration) | LC | non-terminal subset enumeration (few non-terminals) not asked; same minimum Steiner tree input and output. |
| `04-Graphs/039-graphicalsequence.hpp` | directedDegreeRealization (capacitated flow, loopless) | NTNU | entry asks a digraph from in/out degrees (Kleitman-Wang); the flow construction is not described. |
| `04-Graphs/040-reachability.hpp` | transitiveClosure (SCC condensation, word bitsets); DynamicTransitiveClosure (Demetrescu-Italiano, O(n^2) amortized per vertex-centred update, O(1) query): insertEdges (vertex); eraseEdges; reachable | MAS, CNOI | bitset closure of any digraph (CF 641F); the SCC-condensation method is not used. Luogu B3611 【模板】传递闭包 asks the same matrix. |
| `04-Graphs/047-stoerwagner.hpp` | stoerWagnerSparse (binary heap, O(n(n + m) log n)); kargerStein (randomized recursive contraction, O(n² log³ n)) | LUOGU | statement read, undirected connected weighted global min cut, n <= 600; the binary-heap O(n(n+m) log n) bound is not asked. |
| `04-Graphs/049-maximumclique.hpp` | maximumCliqueLocalSearch (Grosso–Locatelli–Pullan) | KACTL | sources ask a maximum clique (exact); the Grosso-Locatelli-Pullan local-search heuristic is not asked. |
| `04-Graphs/050-treedecomposition.hpp` | treeDecompositionMinFillIn (heuristic elimination order) | SPAGHETTI | same input and output (heuristic tree decomposition of any graph); the min-fill-in choice is not used. |
| `04-Graphs/052-sensitivity_analysis.hpp` | secondBestMst (Kruskal edge exclusion, O(nm)) | CPA | same second-best MST value; the article's first approach removes each MST edge and reruns Kruskal; the O(nm) bound is not asked as such. |
| `04-Graphs/056-minimummeancycle.hpp` | minimumMeanCycleHoward; minimumRatioCycle (Dinkelbach) | BCW, SPAGHETTI, LUOGU, NTNU | Howard policy iteration not asked; same directed minimum-mean-cycle task as minimumMeanCycle |
| `04-Graphs/057-maximumdensitysubgraph.hpp` | densestSubgraphDinkelbach | EOLYMP | Dinkelbach iteration not asked; Hard Life asks the maximum-density vertex set |
| `04-Graphs/058-gabowmatching.hpp` | micaliVazirani (cardinality, O(m√n)); maximumWeightMatchingGabow (O(nm + n² log n)) | LC | Micali-Vazirani O(m sqrt n) bound not asked; template title asks a maximum matching of a general graph |
| `04-Graphs/059-kshortestsimplepaths.hpp` | kShortestSimplePaths (directed, Hershberger–Maxel–Suri replacement paths, Yen fallback) | NACHIA, EI | Hershberger-Maxel-Suri replacement paths not asked; NACHIA directed simple s-t paths O(n(n+m log m)) each, EI Yen |
| `04-Graphs/062-planarity.hpp` | planarFiveColoring (linear) | ITMO | linear time not asked; ITMO gives Heawood's constructive 5-colouring (Kempe chains) of any planar graph |
| `04-Graphs/065-costscalingflow.hpp` | capacityScalingMinCostFlow (s–t, limit); minCostCirculation (out-of-kilter, warm start from any flow and potentials); minCostBFlow (double scaling, O(nm log U log(nC))); minCostBFlow (enhanced capacity scaling, Orlin, strongly polynomial O(m log n (m + n log n))); minCostBFlow (relaxation, Bertsekas–Tseng) | ACL, LUOGU, INDY, JHUI, LC | capacity scaling not asked; s-t min cost flow up to a flow limit (ACL), P3381 【模板】最小费用最大流 |
| `04-Graphs/071-dynamicmst.hpp` | FullyDynamicMst (Holm-de Lichtenberg-Thorup levels, O(log^4 n) amortized): insertEdge; eraseEdge; weight; FullyDynamicMstSparsified (Frederickson clustering with Eppstein-Galil-Italiano-Nissenzweig sparsification, O(sqrt n) worst case per update): insertEdge; eraseEdge; weight | LUOGU | online O(log^4 n) amortized HDT not asked; P4319 变化的道路 (read): edges live on days [l,r] (offline insertions), MST weight per day |
| `04-Graphs/073-hamiltonian.hpp` | knightsTour (Warnsdorff, n×m board, start cell) | LEETCODE, UVA, NTNU | Warnsdorff not asked; LC 2664 (read): m x n board, m,n<=5, start (r,c), visit order; UVa 10255 N x N<=50 from a start; NTNU N x M with Warnsdorff |
| `04-Graphs/082-skew_symmetric_flow.hpp` | generalBMatching (undirected, capacities) | NTNU | polynomial skew-symmetric flow not asked; NTNU (read) defines u-capacitated b-matching and maximizes by vertex copies plus maximum matching |
| `04-Graphs/083-extremevertexsets.hpp` | globalMinCutExtremeSets | KACTL | extreme-set construction not asked; Stoer-Wagner global min cut value and side |
| `05-Mathematics/017-numerical_methods.hpp` | hornerDerivativeTable | LC | repeated Horner over any ring not asked; LC asks the coefficients of f(x+c), i.e. f^(k)(c)/k!, mod 998244353 |
| `05-Mathematics/022-interpolation.hpp` | barycentricInterpolate (floating); multipointEvaluate (transposed subproduct tree, middle products); chebyshevNodes | NTNU, LC, SPAGHETTI | float lagrange(x) evaluates O(N^2) per query; barycentric weights (O(n) per query) not asked |
| `05-Mathematics/024-transform_algorithms.hpp` | DynamicSubmaskSum | TOOMER | group point add and submask-sum query, but bits split three ways (adaptive), not halves. SHOHAG Dynamic Submask Count.cpp: halves, counts only |
| `05-Mathematics/025-game_theory.hpp` | subtractionGame | KATTIS, HDU, POJ, OI | S-Nim asks win/lose of heap sums under a subtraction set S with heaps <=10000 (direct mex table); period detection not asked |
| `05-Mathematics/026-probability.hpp` | forwardBackward (posteriors, likelihood, scaled); variance | NTNU, UVA | forward/backward give likelihood and gamma posteriors, but no scaling (page suggests log domain) |
| `05-Mathematics/027-optimization.hpp` | minConvexSumUnderLinearConstraintSimple (marginal greedy); moneyForNothing (ICPC WF 2017, SMAWK); lineBreaking (minimum total raggedness, concave least-weight subsequence over larsch) | HIT, KATTIS | same I/O as the full row; the marginal greedy (one unit at a time by heap) is not what HIT uses |
| `05-Mathematics/028-simplex.hpp` | simplexTwoPhase (floating, Bland anti-cycling) | KACTL | two-phase floating simplex, but Dantzig pricing with index tie-break, not Bland; HIT simplex.hpp uses Bland's rule with a big-M start |
| `05-Mathematics/029-polynomial_roots.hpp` | realRootsApprox (bisection on isolated intervals); polyRootsApprox (Aberth, all complex roots) | KACTL, LUOGU, INDY | KACTL returns all real roots in [xmin,xmax] by bisection; Sturm isolation not used |
| `05-Mathematics/031-summatory_functions.hpp` | primeCountDelegliseRivat; primeCountGourdon; primeCountAnalytic (Lagarias–Odlyzko, O(x^(1/2 + eps))) | LC | pi(N) asked; the Deléglise-Rivat bound is not required |
| `05-Mathematics/036-integer_factor_advanced.hpp` | oneLineFactor (Hart); lehmanFactor; siqs (self-initialising, large primes); pollardStrassen (deterministic, O~(n^(1/4))); mckeeFactor (O(n^(1/4 + eps)), Fermat-like); numberFieldSieve (general and special) | LC, SPOJ, CNOI | Hart's one-line method not asked; LC asks factorisation of n ≤ 1e18. |
| `05-Mathematics/037-fastfactorial.hpp` | factorialBlockTable (Wilson blocks) | SUI, MAS | SUI builds (kB)! for every block by sampling-point shift, MAS embeds (k*2^20)! mod 998244353; neither uses Wilson reflection |
| `05-Mathematics/041-padic_arithmetic.hpp` | newtonLiftInverse | LUOGU | Newton lifting not asked; P1082 asks a^{-1} mod b for any b (b = p^k a parameter instance) |
| `05-Mathematics/044-determinant_advanced.hpp` | determinantModReconstruct (CRT over primes, Hadamard bound); charPolyHessenberg; minimalPolynomial (Krylov); blackBoxRank; blockLanczosGf2 (Montgomery, nullspace vectors of a sparse GF(2) matrix) | UVA, LC, HIT, MAS, NYA | CRT reconstruction not asked; UVa 684 asks the exact integer determinant of an integer matrix |
| `05-Mathematics/046-polynomial_factorization.hpp` | berlekampFactor (small field); kaltofenShoupFactor (baby-step giant-step distinct-degree, modular composition) | LC | Berlekamp's algorithm not asked; template factors a monic polynomial over F_p for any prime p into irreducibles with multiplicities |
| `05-Mathematics/048-combinatorial_linear_algebra.hpp` | permanentGlynn | SPAGHETTI, SHOHAG | sources compute the permanent by Ryser or subset DP; Glynn's formula not used |
| `05-Mathematics/050-multivariate_polynomial.hpp` | groebnerBasis (Buchberger, reduced) | NTNU | NTNU describes Buchberger (S-polynomials, add nonzero remainders until all reduce to 0); the reduced basis is not asked |
| `05-Mathematics/052-relaxed_convolution.hpp` | dcDifferentialEquation | NYA | NYA solves f' = F(f) mod x^n, f(0)=f_0 by Newton doubling; divide and conquer not used (row newtonDifferentialEquation) |
| `05-Mathematics/054-discrete_log_advanced.hpp` | pollardRhoLog | LUOGU, LC | Pollard rho (O(1) memory, randomised) not asked; both ask the discrete log mod p (P3846 prime p). |
| `05-Mathematics/056-coding_theory.hpp` | ReedSolomon: locatorEuclidean; ReedSolomon: forneyValues | NTNU | extended Euclidean (Sugiyama) not named; step 2 gets the locator from the syndromes by Berlekamp-Massey or Brent-Gustavson-Yun. |
| `05-Mathematics/057-quadratic_integer.hpp` | fourSquaresFromHurwitz | CSES, MAS | Hurwitz-quaternion construction not asked; CSES asks a,b,c,d>=0 with n=a^2+b^2+c^2+d^2 (sum n<=1e7); MAS uses three squares |
| `05-Mathematics/062-ball_arithmetic.hpp` | ballPi | LUOGU, DMOJ, TOPH | ball enclosure not asked; sources ask π to n digits. |
| `05-Mathematics/065-convolution_specialized.hpp` | convolutionNussbaumer (any commutative ring with 2 a unit, cyclic and negacyclic) | NYA | Nussbaumer not named; inplace_mul/inplace_mul2 give negacyclic/cyclic products over a generic ring, scaled by 2^cnt |
| `05-Mathematics/069-continuous_optimization.hpp` | conjugateGradientMinimize (Polak–Ribière, line search); newtonSystem (nonlinear systems, globally convergent line search); gradientDescent (fixed or Armijo backtracking step, optional projection) | NTNU, BOJ | Polak–Ribière and its line search not given; NTNU describes nonlinear CG (names Fletcher–Reeves) |
| `05-Mathematics/077-combinatorial_designs.hpp` | hadamardSylvester | CF | CF 610C asks any 2^k pairwise orthogonal +-1 vectors (a Hadamard matrix of order 2^k, k<=9), not Sylvester's specifically |
| `06-Miscellaneous/008-sequence_algorithms.hpp` | intersectSortedGalloping; intersectSortedBaezaYates | AOJ | galloping (exponential search) not asked; intersection of two ascending duplicate-free sets, n, m <= 2e5 |
| `06-Miscellaneous/011-sorting_selection.hpp` | signatureSort; fingerTreeSort; adaptiveMergeSort | LUOGU | signature sort and its linear bound for w >= log^(2+eps) n not asked; plain sort template; ITMO uses signature sorting only inside Han O(n log log n) sort |
| `06-Miscellaneous/015-smalltolarge.hpp` | gallopingIntersection (two sorted lists, exponential search, O(m log(n / m + 1))) | AOJ | exponential search and the O(m log(n/m + 1)) bound not asked; intersection of two ascending duplicate-free sets, n, m <= 2e5 |
| `06-Miscellaneous/018-randomized_algorithms.hpp` | sampleWithoutReplacement (Floyd); AliasTable: build; draw; randomSetPartition (uniform, Stam's method) | ITMO, LEETCODE | Floyd O(k) sampling not given; uniform random k-combination of n elements (O(nk) and O(n) shuffle methods) |
| `06-Miscellaneous/021-cdq.hpp` | LongestChain3DOnline (points arrive in strictly increasing first coordinate; layered 2D staircases, O(log^2 n) per point): insert; dominanceCount4D (nested CDQ, O(n log^3 n) time, O(n) space) | SPOJ, LUOGU, QOJ | N<=1e5 pairs in sequence order (= increasing first coordinate), longest chain strict in x and y; the online O(log^2 n) per-point insert is not asked |
| `06-Miscellaneous/022-bitset_optimization.hpp` | bitsetModularSubsetSum (cyclic shift, witness) | HOS | cyclic bitset shifts not used (union-find, O((n + m) log m alpha)); reachable subset sums mod m, operator[] and recover(s) witness |
| `06-Miscellaneous/026-satsolver.hpp` | walkSat (WalkSAT local search, seeded, flip budget); lookaheadSat (DPLL with lookahead and double lookahead, Algorithm 7.2.2.2L); schoningSat (k-SAT random walk with restarts, O*((2 - 2/k)^n)); ppszSat (Paturi-Pudlak-Saks-Zane); monienSpeckenmeyerSat (deterministic autarky branching); schoningSatDerandomized (covering codes and deterministic local search) | NYA | WalkSAT local search (seeded, flip budget, one-sided failure) not given; NYA solves the same CNF instances completely by CDCL |
| `06-Miscellaneous/028-encoding.hpp` | arithmeticEncode; arithmeticDecode (bit-level, frequency model); rangeCoderEncode; rangeCoderDecode (byte renormalisation) | ITMO, NTNU | bit-level output not given; ITMO encodes text under a frequency model into one double, NTNU into base-93 digits; EOLYMP 2883 is a simplest-fraction task |
| `06-Miscellaneous/029-knapsack_advanced.hpp` | zeroSumKnapsack | DMOJ | random-order windowed DP not asked; two teams of equal total strength, maximize value (signed weights, n+m<=1e4, w<=1000) |
| `06-Miscellaneous/030-meetinthemiddle.hpp` | schroeppelShamir (subset sum, O(2^(n/2)) time, O(2^(n/4)) space, four sorted lists with heaps) | CSES | O(2^(n/4)) space not asked; subset sum count n<=40; index grep schroeppel/shamir found nothing |
| `06-Miscellaneous/031-digitdp.hpp` | forEachDigitState | OLDYAN | callback receives (count, state, length) for every reachable final state of numbers <= n |
| `06-Miscellaneous/032-subset_dp.hpp` | assignmentDP (bitmask, witness) | LC, LIGHTOJ | min-cost assignment with the permutation asked (N<=500); the O(2^n n) bitmask DP is not asked (LIGHTOJ 1011 Marriage Ceremonies, n<=16, asks only the max) |
| `06-Miscellaneous/033-profile_dp.hpp` | dominoTilingCount (Kasteleyn/FKT Pfaffian) | CSES, OI | number of domino tilings of an n x m board mod 1e9+7 (n<=10, m<=1000); the Kasteleyn/FKT Pfaffian method is not asked |
| `06-Miscellaneous/035-state_space_search.hpp` | TranspositionSet: insert; contains; slidingPuzzleSolve (IDA*, Manhattan + linear conflict) | AOJ, UVA | another name for HashSet (duplicates ledger); Dictionary: insert str, find str prints yes/no |
| `06-Miscellaneous/037-expression_parser.hpp` | PrattParser: parse (precedence/associativity table, unary, parentheses) | UFMG | Pratt parsing not asked; operator-precedence parse with priority table, right-assoc flag, unary +/- and parentheses |
| `06-Miscellaneous/040-optimal_merge.hpp` | huffmanDecode (canonical codes, first-code table); adaptiveHuffmanEncode | NTNU, DMOJ | canonical first-code table not asked; NTNU decodes by walking the code tree from the root |
| `06-Miscellaneous/043-persistentallocator.hpp` | get (version) | KOPRICKY | no separate get; the data of a node at a version is read from the copy reached through forward at that version |
| `06-Miscellaneous/044-external_memory.hpp` | eytzingerSearch; staticBTreeSearch; funnelsort (cache-oblivious, k-funnel merging); vanEmdeBoasSearch (static search over the layout, O(log_B n) transfers cache-obliviously); FunnelHeap::push; FunnelHeap::pop; FunnelHeap::top; FunnelHeap::size | AOJ, LUOGU, NYA | Eytzinger (BFS) layout not asked; static lower bound in a sorted array |
| `06-Miscellaneous/045-probabilistic_sketches.hpp` | johnsonLindenstrauss (random projection, Gaussian or sparse sign) | NTNU | Gaussian or sparse-sign matrices not specified; random linear map to fewer dimensions that roughly keeps pairwise distances |
| `06-Miscellaneous/048-alphabetic_tree.hpp` | huTucker (cost); garsiaWachsSorted (weights with their sorted order given, Larmore-Przytycka, O(n log log n)) | POJ, OPENJUDGE | optimal alphabetic tree cost of a weight sequence is asked; the Hu-Tucker algorithm is not |
| `06-Miscellaneous/057-misc_problems.hpp` | gameOfLifeStep (one generation on a word-packed bitmap) | LEETCODE | word-packed bitmap not asked; Game of Life: next state of an m x n board |
| `06-Miscellaneous/058-tree_enumeration.hpp` | forEachUnlabeledRootedForest (canonical level sequences, Algorithm 7.2.1.6O) | HOS | level-sequence order not asked; HOS lists every unlabeled rooted tree of n+1 nodes as parent arrays, i.e. every rooted forest of n nodes below the root |
| `06-Miscellaneous/062-cryptography.hpp` | ecdh | KATTIS | asks nP on y^2=x^3+ax+b over F_p (p<2^31), the ECDH shared-secret computation; the key-exchange framing is not asked |
| `06-Miscellaneous/063-decision_diagrams.hpp` | enumerate (bounded) | SPAGHETTI | SPAGHETTI ZDD::disp lists every member set; the output bound is not offered |
| `06-Miscellaneous/068-machine_learning.hpp` | svmTrain (SMO with kernels; Pegasos) | ITMO, NTNU | SMO and Pegasos not given; ITMO derives the soft-margin dual with kernels and names SMO; NTNU the hinge-loss objective |
| `07-Strings/018-editdistance.hpp` | bandedMyersBitVector | CSES | Hyyro banded bit-vector bound O(ceil(d/w) n) not asked; CSES 1639 Edit Distance asks the Levenshtein distance of two strings |
| `07-Strings/019-lcs.hpp` | huntSzymanskiWitness | CSES | Hunt-Szymanski O((r + n) log n) bound not asked; CSES 3403 (read) asks LCS length and one LCS of two integer arrays |
| `07-Strings/024-regular_language.hpp` | fromRegex (Glushkov); minimize (Moore); countAccepted (fixed length, digit-DP bridge); countAccepted (large n, linear recurrence); Dafsa: build (sorted dictionary); accepts | SPAGHETTI, ITMO, NTNU | Glushkov (epsilon-free position automaton) not asked; NFAtoDFA.cc (read) builds the regex NFA by Thompson's construction |
| `07-Strings/025-radixtrie.hpp` | erase; forEach (prefix); forEach (all) | GFG | path compression not asked; deletes a key from a string trie, pruning empty nodes |
| `07-Strings/032-multidimensional_matching.hpp` | match2DAutomaton (Bird–Baker rows via Aho, columns via KMP); match2DDueling (Amir–Benson–Farach, alphabet-independent); match2DAverage (sublinear expected time, Baeza-Yates-Regnier row sampling); match2DGalilPark (alphabet-independent linear-time preprocessing and search) | AOJ | Bird-Baker automaton method not asked; positions of an R x C pattern in an H x W region |
| `07-Strings/033-onlinesuffixtree.hpp` | isSubstring; occurrences | SPOJ | online (Ukkonen) structure not asked; Y/N whether each query string is a substring of M |
| `07-Strings/036-compressed_text_index.hpp` | FmIndex::count; FmIndex::locate (sampled suffix array); BidirectionalFmIndex::extendRight; BidirectionalFmIndex::count; CompressedSuffixArray::lookup; DynamicFmIndex::pushFront; DynamicFmIndex::count; CompressedLcp::build; CompressedLcp::get; CompressedLcpDac::build; CompressedLcpDac::get; CompressedSuffixTree::build; CompressedSuffixTree::root; CompressedSuffixTree::isLeaf; CompressedSuffixTree::parent; CompressedSuffixTree::child; CompressedSuffixTree::sibling; CompressedSuffixTree::depth; CompressedSuffixTree::lca; CompressedSuffixTree::suffixLink; CompressedSuffixTree::leftmostLeaf; CompressedSuffixTree::rightmostLeaf; CompressedSuffixTreeSct3::build; CompressedSuffixTreeSct3::root; CompressedSuffixTreeSct3::isLeaf; CompressedSuffixTreeSct3::parent; CompressedSuffixTreeSct3::child; CompressedSuffixTreeSct3::sibling; CompressedSuffixTreeSct3::depth; CompressedSuffixTreeSct3::lca; CompressedSuffixTreeSct3::suffixLink; CompressedSuffixTreeSct3::leftmostLeaf; CompressedSuffixTreeSct3::rightmostLeaf; LoudsTrie::build; LoudsTrie::search; LoudsTrie::countPrefix; bwtCompactSpace | CSES, LUOGU, MAS, LC, OI, ACL, KACTL, TOOMER, NTNU, KATTIS | compressed FM-index space not asked; Counting Patterns counts occurrences of each of k patterns in one text |
| `07-Strings/037-grammar_compression.hpp` | SlpIndex::count | CPA | grammar self-index (query time independent of grammar size) not asked; CPA counts occurrences of s in rule-defined strings |
| `07-Strings/038-approximate_matching.hpp` | kMismatch (Landau–Vishkin, LCE kangaroo); kMismatch (Amir–Lewenstein–Porat) | OI | O(nk) with O(1) LCE not asked; OI jumps mismatch to mismatch with hash LCE (k<=5) and counts matching alignments |
| `07-Strings/041-debruijn.hpp` | deBruijnSequenceEulerian | EOLYMP | second implementation (Eulerian circuit) of the cycle FKM already gives; EOLYMP 4576 is tagged DFS/graphs |
| `07-Strings/042-zivlempel.hpp` | lz77FromSuffixArray; lz77Online | ITMO | suffix-array construction of the factorization not asked |
| `07-Strings/043-linear_string_algorithms.hpp` | galilSeiferas; breslauerTwoWay; crochemorePartitioning (constant workspace) | KATTIS | constant extra space (Galil-Seiferas) not asked; all occurrence positions of a pattern in a text |
| `07-Strings/044-dynamic_suffix_automaton.hpp` | RollbackSuffixAutomaton: extend; SlidingWindowSuffixAutomaton: pushBack; isSubstring; occurrences; distinctSubstrings | OI, SPOJ, ATCODER | rollback support not asked; standard online SAM extend by one character |
| `07-Strings/046-rindex.hpp` | RlBwt::build; RlBwt::rank; RlBwt::select; RlBwt::countLess; RlFmIndex::count; RIndex::count; RIndex::locate (O(r) samples); RIndex::saAccess; RIndex::isaAccess; RIndex::lcpAccess; RIndex::matchingStatistics (thresholds); LzIndex::build; LzIndex::count; LzIndex::locate | KATTIS, EI, TITAN, CSES, LUOGU, LC, MAS, ACL, CPA, NTNU | run-length representation not asked; Kattis burrowswheeler computes the BWT of a line (up to 1e5 chars) |
| `07-Strings/047-dynamiclce.hpp` | DynamicString::concat; DynamicString::split; DynamicString::equal; DynamicString::lce; DynamicString::substring; RecompressionString::concat; RecompressionString::split; RecompressionString::equal; RecompressionString::lce | NACHIA, SUI, LUOGU | locally consistent parsing not asked; PersistentString operator+ concatenates two strings in O(log n) |
| `07-Strings/049-historical_string_matching.hpp` | simon; galilGiancarlo; notSoNaive; apostolicoGiancarlo; reverseColussi; tunedBoyerMoore; zhuTakaoka; berryRavindran; smith; raita; reverseFactor; turboReverseFactor; forwardDawg; bndm; backwardOracle; orderedAlphabet; optimalMismatch; maximalShift; skipSearch; kmpSkipSearch; alphaSkipSearch; commentzWalter (multi-pattern Boyer–Moore); dueling (Vishkin witness table) | LUOGU, KATTIS | the Simon (sparse MP automaton) algorithm not asked; second implementation of exact matching; 【模板】KMP asks all occurrence positions of s2 in s1 |
| `07-Strings/051-weightedancestor.hpp` | WeightedAncestor::build; WeightedAncestor::query | TOOMER | O(1)-query structure (GLN14, BKPR21) not asked; SuffixTree::new builds heavy-path head/pos arrays that answer weighted-ancestor queries on the suffix tree |
| `07-Strings/052-ternarysearchtree.hpp` | TernarySearchTree::erase; TernarySearchTree::countPrefix; TernarySearchTree::forEach | UFMG, LUOGU, NTNU | ternary node layout not asked; UFMG trie erase(s) removes a stored string in O(/s/); NTNU describes the ternary search tree without code |
| `07-Strings/053-context_free_grammar.hpp` | earleyParse (any CFG, O(n^3), O(n^2) unambiguous, linear for LR(k) with Leo's items) | ITMO | Leo's items (linear time for LR(k)) not asked; ITMO: membership for any CFG, separate O(n^2) unambiguous article |
| `07-Strings/054-cdawg.hpp` | Cdawg::build (Crochemore–Vérin) | CNOI | Crochemore-Verin construction not asked; the paper builds the CDAWG (压缩后缀自动机) offline in O(/S/) by contracting the suffix automaton (4.2) |
| `07-Strings/057-anti_hash.hpp` | antiHash (several (modulus, base) pairs: chained birthday attacks, tree attack on the last) | DACIN | tree attack on the last pair not used; calc_anti_hash chains birthday attacks over all (modulus, base) pairs into one colliding pair |

### What Does the Library Take from Each Catalog? (2026-12-15)

- **Count:** operations in the inventories with a confirmed source under each contest key after R3 (contest and kept special verdicts of pass 2; an operation counts under every key its verdict names), the rows they sit in, their split by folder, and the key's entries in the catalog index (2026-12-11 to 2026-12-12) with the index status.
- **Meaning:** this measures what the library takes from each catalog; the share of each catalog's problems the library answers is left to the omission sweeps, which read the index, and to the Library Checker ledger `Ledgers/library-checker-coverage.json`.

| Key | Operations | Rows | By folder | Index entries | Index status |
|---|---|---|---|---|---|
| MAS | 427 | 112 | 02: 109, 03: 29, 04: 86, 05: 135, 06: 46, 07: 19, 08: 3 | 3,692 | ok |
| OI | 266 | 66 | 02: 91, 03: 5, 04: 26, 05: 80, 06: 37, 07: 15, 08: 12 | 928 | ok |
| NTNU | 212 | 79 | 02: 5, 03: 76, 04: 27, 05: 50, 06: 45, 07: 9 | 6,781 | ok |
| LC | 206 | 83 | 02: 45, 03: 8, 04: 48, 05: 64, 06: 2, 07: 13, 08: 26 | 265 | ok |
| ITMO | 194 | 40 | 02: 38, 03: 63, 04: 2, 05: 10, 06: 52, 07: 29 | 1,681 | ok |
| LUOGU | 192 | 86 | 02: 40, 03: 7, 04: 40, 05: 24, 06: 33, 07: 42, 08: 6 | 18,379 | ok |
| EI | 112 | 31 | 02: 74, 03: 5, 04: 13, 05: 10, 06: 6, 07: 2, 08: 2 | 1,356 | ok |
| NYA | 102 | 31 | 02: 12, 04: 5, 05: 55, 06: 25, 07: 1, 08: 4 | 1,873 | ok |
| SPAGHETTI | 94 | 31 | 02: 8, 03: 15, 04: 13, 05: 15, 06: 27, 07: 16 | 178 | ok |
| TITAN | 90 | 17 | 02: 61, 06: 1, 07: 1, 08: 27 | 618 | ok |
| HIT | 87 | 32 | 02: 16, 04: 26, 05: 35, 06: 3, 07: 7 | 1,543 | ok |
| SUI | 87 | 28 | 02: 32, 03: 3, 04: 6, 05: 30, 06: 12, 07: 2, 08: 2 | 2,341 | ok |
| LEETCODE | 71 | 39 | 02: 3, 03: 5, 04: 5, 05: 2, 06: 36, 07: 11, 08: 9 | 4,138 | ok |
| CPA | 70 | 33 | 02: 2, 03: 12, 04: 6, 05: 10, 06: 14, 07: 8, 08: 18 | 339 | ok |
| SHOHAG | 65 | 30 | 02: 3, 03: 31, 04: 6, 05: 14, 06: 3, 07: 8 | 403 | ok |
| UVA | 63 | 36 | 03: 17, 04: 7, 05: 21, 06: 16, 07: 2 | 4,962 | ok |
| KACTL | 61 | 26 | 02: 3, 03: 18, 04: 6, 05: 13, 06: 7, 07: 12, 08: 2 | 349 | ok |
| CSES | 57 | 35 | 02: 2, 03: 6, 04: 10, 05: 4, 06: 15, 07: 13, 08: 7 | 400 | ok |
| LOJ | 50 | 28 | 02: 6, 03: 6, 04: 14, 05: 17, 06: 6, 07: 1 | 4,442 | ok |
| CF | 47 | 35 | 02: 7, 03: 1, 04: 15, 05: 5, 06: 5, 07: 14 | 14,295 | ok |
| PYRIVAL | 46 | 11 | 06: 3, 08: 43 | 224 | ok |
| TOOMER | 44 | 13 | 02: 3, 04: 5, 05: 19, 06: 4, 07: 13 | 595 | ok |
| NOSHI | 37 | 6 | 02: 34, 05: 3 | 209 | ok |
| CNOI | 32 | 8 | 02: 17, 04: 3, 05: 2, 06: 1, 07: 9 | 2,543 | ok |
| KATTIS | 32 | 26 | 03: 3, 04: 5, 05: 11, 06: 5, 07: 8 | 6,616 | ok |
| KOPRICKY | 30 | 10 | 02: 11, 04: 6, 06: 10, 07: 3 | 290 | ok |
| BOJ | 29 | 20 | 02: 1, 03: 7, 04: 7, 05: 7, 06: 7 | 34,063 | ok, partial |
| OLDYAN | 27 | 10 | 02: 10, 05: 1, 06: 13, 07: 1, 08: 2 | 1,456 | ok |
| AOJ | 27 | 14 | 02: 1, 03: 4, 04: 6, 06: 11, 07: 5 | 232 | partial |
| ANQOOQIE | 25 | 9 | 02: 14, 05: 10, 06: 1 | 1,735 | ok |
| HDU | 23 | 18 | 02: 3, 03: 4, 04: 3, 05: 2, 06: 8, 07: 3 | 7,167 | ok |
| EOLYMP | 23 | 13 | 03: 2, 04: 5, 05: 4, 06: 6, 07: 6 | 9,489 | ok |
| POJ | 23 | 15 | 03: 1, 04: 6, 05: 7, 06: 9 | 3,032 | ok |
| KOO | 22 | 12 | 02: 4, 03: 6, 04: 5, 05: 4, 06: 1, 07: 2 | 2,125 | ok |
| DACIN | 22 | 10 | 03: 8, 04: 3, 05: 4, 06: 3, 07: 4 | 106 | ok |
| SPOJ | 19 | 12 | 02: 1, 03: 3, 04: 1, 05: 4, 06: 2, 07: 8 | 3,674 | partial |
| OPENJUDGE | 19 | 11 | 05: 1, 06: 16, 07: 2 | 3,034 | ok |
| GFG | 17 | 11 | 02: 6, 05: 3, 06: 4, 07: 3, 08: 1 | 691 | partial |
| NACHIA | 17 | 6 | 02: 9, 04: 2, 05: 1, 07: 5 | 212 | ok |
| TKO | 17 | 8 | 02: 1, 04: 1, 05: 15 | 624 | ok |
| ATCODER | 17 | 13 | 03: 2, 04: 8, 05: 2, 06: 3, 07: 1, 08: 1 | 10,092 | ok |
| NOWCODER | 16 | 13 | 03: 7, 04: 3, 05: 1, 06: 5 | 16,579 | ok |
| BEET | 15 | 9 | 02: 1, 03: 4, 04: 7, 06: 3 | 1,324 | ok |
| UFMG | 15 | 7 | 03: 5, 05: 1, 06: 3, 07: 6 | 418 | ok |
| HOS | 14 | 10 | 04: 4, 05: 5, 06: 5 | 196 | ok |
| QOJ | 13 | 10 | 03: 1, 04: 4, 05: 1, 06: 5, 07: 2 | 24,682 | ok |
| INDY | 13 | 8 | 03: 1, 04: 5, 05: 4, 08: 3 | 369 | ok |
| ECN | 13 | 3 | 05: 10, 06: 3 | 155 | ok |
| JHUI | 11 | 8 | 03: 2, 04: 2, 05: 3, 06: 3, 07: 1 | 189 | ok |
| BENQ | 10 | 10 | 02: 1, 03: 3, 04: 2, 05: 1, 06: 3 | 876 | ok |
| CPAUX | 10 | 3 | 05: 2, 06: 8 | 744 | ok |
| KMYK | 9 | 7 | 02: 4, 04: 2, 05: 1, 06: 2 | 572 | ok |
| EMAXX | 9 | 7 | 03: 2, 04: 1, 05: 6 | 147 | ok |
| YUKI | 8 | 7 | 02: 3, 04: 1, 05: 4 | 4,031 | ok |
| EMTHRM | 8 | 3 | 04: 2, 05: 3, 08: 3 | 1,012 | ok |
| TRUNG | 7 | 4 | 03: 2, 06: 3, 08: 2 | 718 | ok |
| RSK | 6 | 5 | 02: 1, 05: 1, 06: 3, 08: 1 | 406 | ok |
| BCW | 6 | 3 | 03: 3, 04: 3 | 1,110 | ok |
| CP4 | 6 | 5 | 04: 2, 05: 4 | 5,624 | ok |
| DRKEN | 6 | 4 | 04: 1, 05: 4, 06: 1 | 622 | ok |
| ACL | 6 | 3 | 04: 1, 07: 5 | 172 | ok |
| CODECHEF | 6 | 4 | 05: 2, 06: 4 | 21,741 | ok |
| PE | 6 | 6 | 05: 5, 06: 1 | 1,012 | ok |
| YOSUPO | 6 | 2 | 06: 3, 08: 3 | 148 | ok |
| ENDLESS | 5 | 4 | 03: 2, 06: 1, 08: 2 | 113 | ok |
| ITMOTB | 5 | 3 | 03: 4, 04: 1 | 430 | ok |
| CNBLOGS | 4 | 4 | 04: 1, 05: 1, 06: 1, 07: 1 | 0 | unavailable |
| DMOJ | 4 | 4 | 05: 2, 06: 2 | 5,274 | ok |
| CPH | 4 | 2 | 05: 3, 06: 1 | 148 | ok |
| T3NSOR | 3 | 1 | 03: 3 | 45 | ok |
| IGOR | 3 | 2 | 03: 2, 04: 1 | 24 | ok |
| LIGHTOJ | 3 | 3 | 04: 1, 05: 1, 06: 1 | 548 | ok |
| UOJ | 3 | 2 | 04: 2, 05: 1 | 1,134 | ok |
| ALGOSPOT | 3 | 2 | 05: 1, 06: 2 | 348 | ok |
| TOPCODER | 3 | 2 | 05: 2, 07: 1 | 6,362 | ok |
| HACKERRANK | 3 | 3 | 05: 2, 06: 1 | 846 | ok |
| ACMP | 2 | 1 | 02: 2 | 1,000 | ok |
| PTC | 2 | 2 | 02: 1, 07: 1 | 150 | ok |
| IPSC | 2 | 2 | 04: 1, 05: 1 | 282 | ok |
| TOPH | 2 | 2 | 05: 2 | 2,543 | ok |
| TIMUS | 2 | 2 | 05: 1, 06: 1 | 1,243 | ok |
| USACO | 2 | 2 | 06: 2 | 1,708 | ok |
| OJUZ | 2 | 2 | 06: 2 | 1,619 | ok |
| VERN | 2 | 2 | 06: 2 | 225 | ok |
| FOREVERBELL | 2 | 2 | 06: 2 | 74 | ok |
| HATENA | 2 | 1 | 08: 2 | 0 | unavailable |
| ZHIHU | 1 | 1 | 02: 1 | 0 | unavailable |
| TATYAM | 1 | 1 | 02: 1 | 29 | ok |
| JIANGLY | 1 | 1 | 04: 1 | 288 | ok |
| ICPC | 1 | 1 | 04: 1 | 274 | ok |
| UNLP | 1 | 1 | 05: 1 | 575 | ok |
| NERC | 1 | 1 | 05: 1 | 2,738 | ok |
| LYD | 1 | 1 | 05: 1 | 79 | ok |
| ACWING | 1 | 1 | 06: 1 | 0 | unavailable |
| KEP | 1 | 1 | 06: 1 | 2,149 | ok |
| PEGWIKI | 1 | 1 | 08: 1 | 242 | ok |
| QIITA | 1 | 1 | 08: 1 | 0 | unavailable |

- **Keys without an Operation:** 76 contest keys back no operation yet: A2OJ, ACLPY, ACMU, ALGOIS, ALGOLEAGUE, ALGOTESTER, ANTBOOK, BEECROWD, BSU, BZOJ, CALICO, CAMPS, CCPC, CEREALCODES, CMU295, COCI, CODEARENA, CODESPRINTLA, CS97SI, CSACADEMY, CSDN, CSGUIDE, CYF, DOJ, DRAGONBYTE, EGOI, FIFTYONENOD, GCJ, GSU, HACKERCUP, HACKEREARTH, INFOARENA, IOI, KILONOVA, LFAC, LIT, LRJ, MCCME, MENDO, MITIT, NEAL, NOI, NOIPH, OIJOURNAL, OITED, OLINFO, OLYMPIADS, OMEGAUP, OPENCUP, PA, PCHALLENGES, PROBCLASS, PYTHONCODE, RASEN, ROBOCONTEST, SAAD, SAMCODING, SANNEMO, SORTME, STANFORD, SZKOPUL, TEAMSCODE, TESSOKU, TIOJ, TLX, TOURIST, UCUP, UOI, VJUDGE, VNOI, VNOJ, YANDEX, YAO, ZEROJUDGE, ZINGARO, ZOJ.

### How Did the QOJ Mirrors Answer? (2026-12-11 and 2026-12-12)

- **2026-12-11:** WebFetch read the category page through relia.uk, oj.qiuly.org, and love.larunatre.cy. All four mirrors served the same statement PDF for problem 12220 (Petrozavodsk Winter 2019, Day 1, problem J). QOJ files about 29,000 problem entries under ICPC, Olympiad in Informatics, Open Cup, Training Camps, Universal Cup, and Misc.
- **2026-12-12, to Recheck after a Mirror Change:** `https://relia.uk/problem/12220` lists the tabs Default and 简体中文 and embeds the PDF. `https://relia.uk/download.php?id=12220&type=statement` serves it. `https://relia.uk/problem/12220/statement/en` answers 404, as on oj.qiuly.org, while `/statement/default` serves the page.

## Feature-to-Test Map

The research has no tester. `python3 '96-Local Testing/00-Tools/22-catalogs.py' check` validates its index.

## Sources

| Source | Use |
|---|---|
| [00-scope-statements.md](00-scope-statements.md) | The sources filed behind the operations kept or added |
| The catalog index (Contracts, How It Was Done) | Every contest key but the 24 unavailable ones, about 328,000 entries |

## Limits and Handoffs

- **Unreadable Archives:** poj.org answered HTTP 502 throughout and the ICPC Live Archive is gone; their problems were read through OpenJudge, PTEZOJ, Luogu and the Wayback Machine where a copy exists (POJ 3304, 3580, 3584; Live Archive 6304). POJ 3714 (bichromatic closest pair) was cited through EndlessCheng's notes only. These sites are listed for the user, who looks for a way to keep them (user decision 2026-12-12).

## History

- 2026-12-11: pass 1 over the 118 planned rows whose sources were all references (1,386 operations; restructure R3, SUP38).
- 2026-12-11 to 2026-12-12: catalog index built and pass 2 over 4,763 operations of `02`–`07`.
- 2026-12-15: special cases sorted and the verdicts applied to the inventories, packages and backlog (user decisions 2026-12-15); 38 planned rows left the inventories.
- 2026-12-26: written in the shape of Other Documents (SUP53).
