# Duplicates

This list holds operations that do the same as another one. Either one operation can be called in two ways in the same place, such as in one struct, or it is written twice. The rule behind it is One API per Operation in `03-cpp.md`. Read the sections Keeps and Kept by the Sweep before you report a duplicate, because it may stay on purpose. The command `/duplicate-sweep` writes the sections of the packages, and `/package <id>` applies them (`.claude/skills/package/duplicates.md`).

Each package has a table with these columns:

- `Item`, `Location`: the duplicate, and the file with its line, or its row in the folder's `00-index.md` when there is no code yet
- `Provided by`: what does the same and stays
- `Decision`, `Reason`: what to do, and why. `remove` takes it out of the code and the row. `remove (row only)` takes it out of the row, because there is no code to change. `ask` waits for the user
- `Tests to move`: tests that must move to what stays
- `Dependents`: files that use the duplicate and must change

## Recorded Decisions

The user decided these since 2026-10-10. They are binding, and only the user changes them.

### Changes

- **GR01/GR02** flags choosing between operations become named mirrors (user decision 2026-11-14): `topologicalSort(g, true)` → `topologicalSortSmallest` (GR01, done), `dagShortestPaths(g, s, true)` → `dagLongestPathsFrom` (`dagLongestPaths` stays retired; GR02, done), `kruskal`/`primSparse`/`boruvka(g, true)` → `kruskalMaximum`/`primSparseMaximum`/`boruvkaMaximum` (GR02, done), `eulerianTrail(g, start, true)` → `eulerianTrailSmallest`; `KruskalReconstruction(g, maximum)` keeps its constructor parameter. Kept as well (user decision 2026-11-15): `ShortestPathResult::relax(e, a, longest)`, a member helper for hand-written relaxation loops whose caller already fixes the direction, and `primDense`'s `DenseGraph::maximum` view, which already chose each pair's minimum or maximum parallel arc. Row 03's lexicographically smallest inverse permutation is `topologicalSortEarliest`.
- **MA01** Mathematics row 01 `divMod` is named `divModFloor`, as Core's flooring `InfInt::divModFloor`, since Core's `divMod` truncates; this reverses SUP26's `divModFloor` → `divMod` rename (`Docs/00-duplicate-rereview.md`) (user decision 2026-11-12).
- **PY01** `08-Python` row `005-sequences`: `kadane` and `kadaneCircular` are named `maximumSubarray` and `circularMaximumSubarray`, as in C++ (`04-python.md` naming).
- **GR32** row 35 `triangleAggregate` is named `triangleProductSum` (decided 2026-10-29).
- **C04** `06-Miscellaneous/03-fastio.hpp` moves to `01-Core/23-fastio.hpp`, a Core full header with no forwarding header in 06, and absorbs MI04/MI05/MI06's planned row 17: `MmapInput` is `FastInput<0>` (a mapped regular file under Linux, else fread), `SyscallOutput` is `FastOutput` (decided 2026-11-01).
- **MA11, GR19** Mathematics row 23 owns the matrix-tree counts (`countSpanningTrees`, `countArborescences`, `countRootedForests`, `eulerianCircuitCountBest`); Graphs row 53 drops `countSpanningTrees`, `countArborescences`, `countSpanningForests` and `countEulerianCircuits` (decided 2026-11-08).
- **DS07** row 14 `RangeChminChmaxAddAssignRangeSumMinMax` stays a BeatsMonoid preset with no builder operations; `SegTreeBeats` keeps chmin, chmax, add and set (decided 2026-11-08).
- **DS40** row 54 `LinearRMQ` takes bitmask microblocks instead of Cartesian (Farach-Colton–Bender) ones: the same bound and results with less code (decided 2026-11-08).
- **GR03, SUP27** Graphs row 07 `getKthAncestor` (clamped negative `k`) merges into `kthAncestor`, which asserts `k >= 0` (user decision 2026-11-10).
- **SUP27** `08-Python` mirrors C++ (user decision 2026-11-10, `04-python.md` Style): `_56` drops its public `BitVector` (C++ row 32 keeps it internal; `_45` `SuccinctBitVector` is the public type); `_25` drops the free `numberOfSubstrings` beside `SuffixAutomaton::distinctSubstrings`; `_38` `crtGeneral` folds into `crt`, which takes noncoprime moduli; `_15` `BoundedFlow` becomes the free `feasibleFlow` and `maxFlowWithLowerBounds` of Graphs row 30; `_18` `ParityDSU` drops `findSet` and `isSameSet`, which C++ lacks (`parity(u, v) >= 0` is the same test); `_43` `digitDp` and `digitDpRange` fold into `DigitDP::count` (closed interval).
- **08-Python** (`/tidy` 2026-11-22; user decision 2026-11-22 to remove standard-library duplicates and doubled operations and to take the C++ names; these items are Claude's own reading of it): `countRange`, `longestIncreasingSubsequenceLength`, `rangeKthSmallest`, `convexHullCollinear`, `SortedList.lt`, `Doubling.jump` and `isBipartite` leave their modules, and the separate `_01` readers and writers merge. The full list of removals with their survivors: `08-Python/Docs/00-notes.md` (Names).
- **DS12** `02-Data Structures/023-range_query_offline.hpp` (pinned): `Mo::getHilOrd` leaves row 23 (decided 2026-10-11); Mo orders queries with Miscellaneous row 16 `hilbertIndex2D` (MI04/MI05/MI06, a prerequisite).

### Keeps

Items a reader could mistake for duplicates.

| Package | Item | Reason |
|---|---|---|
| all | Every type alias and the macros `fi`, `se`, `pb` (`FPS`, `ChthollyTree`, `FenwickSet`, `Barrett`, `Montgomery`, `ModFac`, ...) | Type aliases are kept |
| C01/C15 | Bitset const `operator[]`, `flip(p)`, `debugString` | `std::bitset` spellings; Debug's extension point |
| C02 | Barrett `reduce` | Named special case (the reducer's defining operation) |
| C03/C16 | `ModInt::sqrt` returning -1 | `tryX`/`X` pair with `trySqrt` |
| C03/C16 | `ModInt` explicit integral conversion | Checked `T(x)` conversion |
| DS01/DS02 | `maxZeroSubmatrix` | Larger domain: any nonzero cell blocks; `largestBinaryRectangle` asserts 0/1 |
| DS01/DS02 | `SqrtDecomp::apply` (formerly `opeUpdate`), `SparseTable::operator<<` | Only form |
| DS01/DS02 | `SqrtDecomp::rebuild` | Decided 2026-10-13: larger domain; resets in place with the stored monoid `m`, while assigning a new object needs an assignable `M`, which a `Monoid` over a capturing lambda is not |
| DS01/DS02, DS04/DS05/DS06/DS47 | `SegmentTree` and `LazySegmentTree` `fold`, `foldRight` beside `act(x, prod(l, r))` | Different algorithm: the product is never formed, so `act` replaces `op` (`O(K^2)` instead of `O(K^3)` per node for `K`-vectors over matrices); decided 2026-10-18 |
| GE01 | 2D `angleApprox` | Named special case (unsigned angle; one name for 2D and 3D) |
| GR01/GR02 | `findNegativeCycle`, `bfsShortestPaths` | Named special case (all-vertex seeding); BFS form of `ShortestPathResult` |
| GR03/GR26 | `lca_detail::Forest` inclusive `t_in`/`t_out` | Only form |
| GR03/GR26 | `functionalOrbit`, `condensationDag` | Different domain (walks that stop); replacement differs in weights, order and memory |
| GR03/GR26, GR07/GR10/GR11 | `kosarajuScc`, `kuhn` | Different algorithms from `tarjanScc`, `hopcroftKarp` |
| MA01 | `floorDiv` beside `divModFloor` (`001-mod_arithmetic.hpp`) | User decision 2026-11-12: the quotient alone is the common call; `divModFloor` adds the floored remainder for either sign of `b` |
| MA01/MA02 | `ternSearch`, `ternSearchRealBracket` | Different algorithms from `fibSearch`, `goldenSearchRealBracket` |
| MA01/MA02 | `binSearch(ok, ng, f)` | Decided 2026-10-11: one orientation-free call for the common ok/ng idiom; the replacement needs `lastTrue` or `firstTrue` by orientation plus a result mapping |
| MA01/MA02 | `LinearSieve::phiTable`, `mobiusTable`, `divisorCountTable`, `divisorSumTable` | Reuse the sieve's `spf` table |
| MA01/MA02 | `PrimeCombinatorics` fields `fac`, `inv_fac` | Data, direct indexing |
| MA01/MA02 | `SegmentedSieve::factorize()`, `tables()`, constructor without a base | Named table; batch form; one-call form beside the base-reuse form |
| MA01/MA02 | `permuWR`; the `ballot` and `ballotExact` `strict` flag | Named count (0 for negative b); variant inside one operation |
| MA01/MA02, MA03/MA04 | `solveModEq` `{-1, -1}`, `garner` and `crtMod` returning -1 | Only form |
| MI01/MI02 | global `rng`; `CustomHash` convertible and enum overload | Only shared instance; only hash for those types |
| MI01/MI02 | `BitOps::first`, `last`, `parity` | Named special cases (-1 for zero, index, bool) |
| MI32 | `Timer::elapsed`, `elapsedUs`, `elapsedMs`, `elapsedSec` | Different units |
| ST01/ST02/ST19 | `prefixToZ`, `centerEnd`, `prefixPeriods`, `zPeriods`, `StringHash` field arithmetic | Named conversion; listed operation; mirrored convention; self-contained hashing arithmetic |
| ST03 | `AhoCorasick::countPatterns` | Named per-pattern count |
| C04, C05/C06 | InfInt infinity flag, `INF` token, saturating conversions | Only signed-infinity arithmetic |
| C05/C06 | `InfIntMini` `explicit operator bool` beside `isNil` | As C04 (decided 2026-10-17) |
| C05/C06 | `Rational` `toDouble` beside `toLongDouble`; `read`, `toString` beside `>>`, `<<` | Each conversion rounds the exact value once to its own precision; base 2–36, status and decimal input (decided 2026-10-17) |
| C13 | `steadyState` | Only form; fixed-iteration power method, kept beside the planned converged solver |
| DS23 | `PersistentSegmentTree` over a plain monoid beside row 13 `DynamicSegmentTree<M, true>` and row 35 `PersistentArray` | Decided by the user 2026-10-27: version ids, vector and fill builds, `copyRange`, functional `split`/`merge`, and the binary tree's time and memory tradeoff |
| DS23 | `PersistentValueTree` beside rows 16 `MergeSortTree` and 17 `WaveletMatrix` | Decided by the user 2026-10-27: a different algorithm whose prefix versions can be combined |
| DS23 | `PersistentDistinctCount` beside row 32 `staticRangeCountDistinct` | Decided by the user 2026-10-27: online, where row 32 is offline |
| DS23 | `PersistentSegmentTree::copyRange(v, w, l, r)` beside `copyRange(v, w, l, r, f)` | One operation with an optional action, spelled as an overload because the default `id()` needs the stored monoid; user decision 2026-10-27 |
| DS23 | `PersistentValueTree` `kthMax`, `sumLess`, `countLess`; `reset` on both segment trees | Decided by the user 2026-10-27: `kthMax` as row 17 keeps it, `sumLess` and `countLess` need no least value of `T` (`countRange` does), `reset` reuses the pool's capacity |
| MA03/MA04 | `factorizeTrial`, `isPrimeTrial`, `inversePierce`, `inverseFermat` | Different algorithms |
| MA03/MA04 | `inverseBatch`; `primality_detail::splitmix` | Larger domain (every modular type); internal helper |
| ST04/ST06/ST33 | unit-cost `hirschberg(a, b)` | Named special case (unit-cost alignment) |
| GR07/GR10/GR11 | `TwoSat::ans` | Data behind `answer()` |
| GR07/GR10/GR11 | `addImplication`, `addEquivalent` | Named special cases, as `setValue`; `addNand` stays omitted (decided 2026-10-11) |
| GR07/GR10/GR11 | `hallViolator` | Named certificate (Hall violator) |
| MA06/MA12 | `FastConv::fctGcd`, `fctLcm` | Reuse a caller's `LinearSieve` |
| MA06/MA12 | `FastConv::fctGcdSimple`, `fctLcmSimple` | Different algorithm (harmonic loops) |
| ST34 | `countDistinctSubsequences` (`019-lcs.hpp`) | Different domain from ST08/ST20/ST23's member |
| MA07 | `polynomial_detail::inverses`, `factorials` | Internal helpers |
| ST08/ST20/ST23 | `bwt(s, sentinel)`, `dfaSearch(pattern, text, sigma)` | Headline operation; only form taking a `char` pattern |
| ST09 | `longestCommonSuffix` (row 22) | Decided 2026-10-16: kept as `BidirectionalSuffixArray::longestCommonSuffix`, which owns the forward and reversed suffix arrays (the backward query beside `SuffixArray::substringLce`) |
| ST09 | `SequenceHash::get`, `reverseGet` (row 23) | Decided 2026-10-16: the typed `Digest` (length, base) compares soundly with `StringHash` and `PointUpdateHash` digests and across lengths; the raw `prod` value does neither |
| ST09 | `distinctSubstringsPerPrefix` (row 22) | Decided 2026-10-16: larger domain (integer sequences through `SuffixArray<T>`) beside `distinctSubstringsOnline(string_view)` |
| GE03/GE24/GE25 | `polygon_distance_detail::touch`, `nearest` | Internal helpers |
| DS09/DS10/DS48 | `WaveletMatrix::countEqual`, `kth`/`kthMax`, inclusive `maxLeq`/`minGeq` | Named special case; mirrors (ruling 3); decided 2026-10-13: the only predecessor/successor forms |
| DS09/DS10/DS48 | `rectangleCount`, `rectangleSum` (point sets) | Decided 2026-10-13: larger domain (arbitrary signed x with duplicates, weights), non-legacy builder |
| DS09/DS10/DS48 | `WaveletMatrix::rank(r, x)` | Decided 2026-10-13: the succinct prefix operation that the `countEqual` keep specializes, as `Fenwick::prefixSum` beside `sum` |
| DS09/DS10/DS48 | `WaveletMatrixMonoid::prod` beside row 15 `SegmentTree2DSparse::prod` | Decided 2026-10-13: different algorithm (wavelet levels with per-level segment trees); same name for the same rectangle fold |
| GR09 | `MinCostFlow::flow` (`slope(...).back()`) | Decided 2026-10-13: the family's primary operation; `slope` is its batch form over all amounts |
| DS11/DS27/DS28/DS50 | `LiChaoTree` beside `LiChaoTreeCompressed` | Different domain |
| GR04/GR05/GR70 | `HLD::reorderArray` | Only producer of the segment-tree base array |
| DS12 | `Mo::operator<<` | Only form |
| PY01/PY40 | Python maximum-subarray functions | Only maximum-subarray functions in their row (renamed, see Changes) |
| MA11, MA19 | `productOfGeometricShifts` (row 22) beside `productOfLinearShifts` (row 37) | Row 22's is the product of f(r^k x), not a linear shift; renamed apart from row 37's (decided 2026-10-15) |
| MA24, MA33 | `gramDeterminant` (row 35) beside `latticeDeterminant` (row 49) | Squared covolume from Gram–Schmidt versus the exact lattice determinant; renamed apart (decided 2026-10-15) |
| MA05 | `legendreSymbol` (row 11) beside `kroneckerSymbol` | Decided 2026-10-16: Euler's criterion, a different algorithm |
| DS30/DS31/DS03/DS51 | `PersistentArray` (row 35) beside row 18 `PersistentSegmentTree` get/set | Decided 2026-10-17: k-ary path copying, a different time and memory tradeoff from the binary tree |
| GR12 | `bridgeTree` (row 27) beside `simplify(contract(g, low.component, k))` | Decided 2026-10-18: a dedicated builder |
| GR69/GR12/GR28 | `dagMinimumChainCover` (row 31) beside `dagMinimumPathCover` on row 40 `transitiveClosure` | Decided 2026-10-18: bitset closure and bitset matching in O(n^2/64) memory, no closure Graph |
| GR12 | `connectedAfterRemovingVertex`, `connectedAfterRemovingEdge` (row 27) beside `lowlink` `cut_components[x] <= 1`, `roots.size() + is_bridge[e] == 1` | Decided 2026-10-18: pair queries (u, v after deleting x or e), not the whole-graph fields |
| MA26 | `stirling1Row`, `stirling2Row`, `eulerianRow`, `partitionCount` (row 12) beside Core Poly `stirling1Row`, `stirling2Row`, `eulerianRow`, `partitionNumbers` | Decided 2026-10-19: intended Mathematics duplicates (inventory scope note) |
| MA41 | `tetrationMod` (row 30) beside `iteratedPowerMod` | Decided 2026-10-19: named special case (top exponent 1) |
| MA26/MA41/MA52 | `dyckPaths`, `pathsBelowDiagonal` (row 67) beside row 05 `catalan`, `ballot` | Decided 2026-10-19: general endpoints |
| MA26/MA41/MA52 | `inclusionExclusion` (row 12) beside row 24 `subsetMobius` | Decided 2026-10-19: pruned search over items, a different algorithm |
| MA26 | `BinomialSmallPrimeTable` (row 12) beside `binomialLucas` | Decided 2026-10-19: O(N) p-free factorial table with O(1) queries for n <= N, kept for its constant factor |
| GE05/GE27/GE44 | `segmentUnionLength`, `orthogonalIntersectionCount` (row 13) beside `intervalUnionMeasure`, row 33 `OfflineRectangleSweep` | Decided 2026-10-18: geometry entry points; the union length also takes floating endpoints, the count needs no point and rectangle builder |
| GE27 | `latticeUnderLine` (row 19) beside `floorSum` | Decided 2026-10-18: lattice points under a segment with rational endpoints |
| GE27 | `latticeInHalfplanePolygon` (row 19) beside `latticeInRationalPolygon(halfplaneIntersection(h).vertices)` | Decided 2026-10-18: larger domain; it counts from the integral line equations, while the composition overflows on vertex denominators up to 8 * 10^18 |
| GE05/GE27/GE44 | `latticeInDisk`, `latticeInDiskHull` (row 19) beside `gaussCircleCount`, row 55 `gaussCircleCountHull` | Decided 2026-10-18: larger domain, a rational centre and squared radius |
| GE05 | `convexIntersection`, `cut`, `batchedLocate` (row 15) beside `clipConvex`, `polygonCutApprox`, `contains` | Decided 2026-10-18: better bounds, O(n + m), O(log(n) + out) and O(q log(2 + n / q)) for angle-sorted queries (galloping since round 3) |
| GE05/GE27/GE44 | `maxPointsInDisk` (row 54) beside row 23 `maxDiskDepth` | Decided 2026-10-18: named special case, equal radii |
| GE05 | `maxAreaInscribedKgonSmawk`, `maxPerimeterInscribedKgonSmawkApprox` (row 15) beside `maxAreaInscribedKgon`, `maxPerimeterInscribedKgonApprox` | Decided 2026-10-19: different algorithm (SMAWK layers, O(k n + n log n)); both kept even where one is faster |
| GE05 | `rectangleUnionBoundaryGuting` (row 13) beside `rectangleUnionBoundary` | Decided 2026-10-19: different algorithm (Güting's divide and conquer, O(n log n + out)) |
| GE05/GE27/GE44 | Mathematics `floorSumWide` (row 18) beside `floorSum` | Decided 2026-10-19: larger domain, a 128-bit modulus |
| GE05 | `minimumEnclosingCircleApprox` (row 14) beside `minimumEnclosingCircle` | Decided 2026-10-19: larger domain (floating inputs) |
| GE44 | `SortedGrid` (row 54) beside `GridHash` | Decided 2026-10-19 by the user: deterministic variant (radix-sorted cells), a different algorithm |
| GE05 | `maxAreaInscribedTriangle`, `maxAreaInscribedQuadrilateral` (row 15) beside `maxAreaInscribedKgon` | Decided 2026-10-19: named special cases with a linear bound, different algorithms |
| GE05/GE27/GE44 | `pointDistance2`, `areaLeftOfLine2` (row 15) beside their `Approx` forms | Exact and approximate variants (03-cpp.md, API Contracts) |
| GE05 | `rectangleUnionContours` (row 13) beside `rectangleUnionBoundary` | Decided 2026-10-19 by the user: a derived result (closed rings, cycle structure and orientation) that the pieces do not give |
| DS52 | `SparseDSU` (row 65) beside `HashMap<K, int>` plus `DSU::makeSet` | Decided 2026-10-23 by the user: larger key domain (hashable keys) |
| DS25 | `ParityDSU` (row 29) beside `WeightedDSU` over Z/2 | Decided 2026-10-23 by the user: a different algorithm, a 2n-node DSU |
| DS52 | `MergeHistoryForest` (row 65) beside `KruskalReconstruction` weighted by union index and `PartiallyPersistentDSU::uniteTime` | Decided 2026-10-23 by the user: a separate builder from a union sequence, with no graph or sort |
| MA08 | `nullspace` (`016-linear_algebra.hpp`) beside the basis of `solveLinear(A, 0)` | Decided 2026-10-28 by the user: a standalone kernel basis without a right-hand side; `gaussJordan` left row 16 for `rref` the same day |
| GR32 | `countTriangles` (row 35) beside an `enumerateTriangles` counting callback, `Σ countC3C4PerVertex(g).first / 3` and `Σ countTrianglesPerEdge(g) / 3` | Decided 2026-10-29 by the user: a different algorithm on dense graphs, popcount of oriented-adjacency bitsets in O(m n / 64), and one pass with no per-vertex or per-edge arrays |
| GR32 | `triangleProductSum` (row 35, formerly `triangleAggregate`) beside `enumerateTriangles` summing `x[a] * x[b] * x[c]` | Decided 2026-10-29 by the user: the named vertex-weighted triangle sum (Library Checker enumerate_triangles) |
| GR32 | `countC4` (row 35) beside `countC4PerEdge` summed over the edges of `simplify(g)` and `Σ countC3C4PerVertex(g).second`, each divided by 4 | Decided 2026-10-29 by the user: one counting pass with no per-edge or per-vertex accumulation, kept for its constant factor |
| GR32 | `countK4` and `enumerateK4` (row 35) beside each other, `countC4` beside an `enumerateC4` counting callback | Decided 2026-10-29 by the user: the counts take O(m · d^2 / w) and O(m · d) without the output term; the enumerations report each subgraph |
| GR32 | `enumerateTriangleEdges` beside `enumerateTriangles` (row 35) | Decided 2026-10-29 by the user: multigraph semantics with edge IDs, every combination of parallel copies, against one report per vertex triangle |
| GR32 | `localClustering`, `squareClustering`, `transitivity` and `generalizedDegree` (row 35) beside `countC3C4PerVertex`, `countTriangles` and `countTrianglesPerEdge` with degrees | Decided 2026-10-29 by the user: NetworkX `cluster.py` measures with fixed denominators and zero conventions (`squareClustering` needs P3 and the 4-cycles through v; `generalizedDegree` counts per simple pair) |
| GR32 | `averageClustering` (row 35) beside the mean of `localClustering` or `directedClustering` | Decided 2026-10-29 by the user: NetworkX `average_clustering` with `count_zeros`, dispatching on `g.directed` |
| MI34 | `kSmallestSubsetSums` (`054-kbest_enumeration.hpp`) beside `kSmallestSortedListSums` over lists `{min(0, a_i), max(0, a_i)}` | Decided 2026-10-23 by the user: named special case (subset witnesses, no list construction) |
| MA09 | `isqrt` beside `isqrt128` (row 21) | Decided 2026-11-03 (`/merge-pr 3`): larger domain, a 128-bit argument; `isqrt` keeps the one-`sqrt` 64-bit path |
| DS40/DS41 | `PlusMinusOneRMQ` (row 54) beside the `EulerLCA` kernel (Graphs row 07) | Decided 2026-11-08 by the user (SUP23 omission sweep): row 54 keeps it public and `EulerLCA` calls it instead of a copy of its own |
| GR03 | `meet(t, a, b, c)` (Graphs row 07) beside `rerootedLCA(a, b, c)` | Decided 2026-11-15 by the user (/package GR03): the same median on every input, kept as a free function over every LCA struct that calls `rerootedLCA` |
| DS37 | `SortableArray` (duplicate keys, no monoid) beside `SortableSegmentTree` (distinct keys) | Decided 2026-11-08 by the user: larger domain |
| MA28 | `coefficientExtraction` beside `bostanMori` | Decided 2026-11-08 by the user (SUP23 omission sweep): a wrapper in another row stays and calls its owner |
| MA28 | `labelledSequence` beside `unlabelledSequence` | Decided 2026-11-08 by the user: labelled and unlabelled constructions are separate contexts (`03-cpp.md`, One API per Operation); the labelled form calls the unlabelled one |
| MA21 | `GF2k::carrylessMultiply` beside row 65 `carrylessMultiply` | Decided 2026-11-08 by the user (SUP23 omission sweep): a wrapper on another type, calling row 65 |
| MA22 | `determinantPolynomialMatrix` (row 44) beside row 51 `PolyMatrix::det` | Decided 2026-11-08 by the user (SUP23 omission sweep): a wrapper in another row, calling row 51 |
| MI01/MI02 | `permutationLehmerNaive`, `permutationFromLehmerNaive`, `permutationRankModNaive` (row 07) beside the Fenwick `permutationLehmer`, `permutationFromLehmer`, `permutationRankMod` | Decided 2026-11-16 by the user: O(n^2) scans without the Fenwick dependency, kept as lighter (`01-principles.md`, Priority; `omissions.md`, 2026-11-16) |
| MI02 | `compressCounting`, `stableRanksCounting` (row 04) beside `CoordinateCompression::encode` and `stableRanks` | Decided 2026-11-17 by the user: O(n + V) counting builds for `lng` keys, kept as faster below a measured crossover (span up to about 16n; `06-Miscellaneous/Docs/004-compression.md`, Benchmarks) |
| MI02 | `argsort` beside `stableRanks` (row 04); `HashedEncounterCompression` beside `EncounterCompression` (row 04); `permute` beside `permutationCompose` (row 07) | Decided 2026-11-17 by the user: `argsort` is the inverse permutation of `stableRanks`, a different result; the hashed dictionary is another algorithm (expected O(1), equality instead of comparator equivalence); `permute` takes any element type, a larger domain |

### Rulings

Decided by the user on 2026-10-11 (the sixth on 2026-11-10) for the sweep's policy questions.

- A bool test or defaulted read of another operation's result (`contains`, `search`, `isSubstring`, `reachable`, `none`, `get(k, def)`) is a named special case: keep it.
- The complement of another operation's result (`maximumIndependentSet` beside `konigVertexCover`) is a separate operation: keep it.
- An orientation or sign mirror of an operation (`ceilSum`, `upperEnvelope`, concave max-plus convolution) is a named special case: keep it.
- A second implementation or cheaper projection kept for its constant factor (`convexHull`, `truncatedMul`, `CommutativeDualSegmentTree`, the Tarjan inside `TwoSat`, PyPy-inlined variants) stays.
- A one-vertex overload of a multi-source function (`dijkstra(g, s)` beside `dijkstra(g, sources)`) is an argument shape: remove it; callers write `f(g, {s})`.
- User decisions 2026-11-10 (SUP26 `/finish`): a type's member and a free function for the same operation are two contexts, so the one that calls the other is a wrapper and stays (`Plane3::distanceApprox`, the `DirichletSeries` prefix functions, `BitsetDP::shiftOr` under a name of its own); every flag that chooses between two operations (GR01/GR02's `longest` and `lexicographic`, the MST `maximum` flags, `eulerianTrail`'s `lexicographic`) goes to one GR01/GR02 ask settled under one ruling.

## Kept by the Sweep

Keep decisions of `/duplicate-sweep` that apply the user's rulings and clarified rules; a later sweep revalidates them.

| Package | Item | Reason |
|---|---|---|
| GR04 | `widestPath` beside `minimaxPath` (`013-shortest_path_advanced.hpp`) | Mirror (ruling 3) |
| MI15 | `forEachCombinationMask<U>(n,k)` beside `forEachCombinationSubmask(lowMask(n),k)` (`012-enumeration.hpp`) | Named special case (clarified rule): the low-`n` mask without `select`, by the canonical `BitOps::nextCombination` |
| MI15 | `forEachSubsetMask<U>(n)` beside `forEachSupermask(U(0),n)` (`012-enumeration.hpp`) | Named special case (clarified rule): every low-`n` mask by a plain counter |
| MI15 | `forEachCombinationCoolLex(n,k)` beside `forEachCombinationMaskCoolLex<U>(n,k)` (`012-enumeration.hpp`) | Different algorithm and domain: Ruskey–Williams `Loopless(s,t)` on a byte vector for any `n`, against `Word(s,t)` arithmetic on one word with `n` up to its width; both added by user decision 2026-11-27 |
| GR04 | `radius`, `diameter`, `center`, `periphery` (`012-all_pairs_shortest_path.hpp`) | Fields of the `Eccentricities` result: derived formulas (clarified rule) |
| GR04 | `floydWarshall` beside `johnson` (`012-all_pairs_shortest_path.hpp`) | Different algorithm: O(n^3) dense matrix against SCC Bellman–Ford plus n Dijkstras, same results |
| GR04 | `minimaxFloydWarshall` (row 12) beside `minimaxPath`, `widestPath` (row 13) | Different algorithm and result: bitset closure for every pair against one bottleneck Dijkstra with parents per source set |
| GR04/GR05/GR70 | `spfa`, `desopoPape`, `negativeSsspScaling` (row 13) beside `bellmanFord` (row 05) | Different algorithms: FIFO and deque label correcting, Goldberg bit scaling |
| GR04/GR05/GR70 | `dialDijkstra`, `radixHeapDijkstra`, `aStar`, `bidirectionalDijkstra` (row 13) beside `dijkstra` (row 05) | Different algorithms: bucket and radix queues; s–t searches with a heuristic or from both ends |
| GR04/GR05/GR70 | `LevelAncestor::query` (row 85) beside `LCA::kthAncestor` (row 07) and `HLD::kthAncestor` (row 15) | Different algorithm (clarified rule): ladders with leaf jump pointers, O(1) query |
| GR70 | `levelAncestorOffline` (row 85) beside `LevelAncestor::query` | Batch form (clarified rule), O(n + q) without jump tables |
| DS11/DS27/DS28/DS50 | `MonotoneCHT::query` beside `queryMonotone` | Different algorithm: binary search in O(log(n)) against a pointer walk, amortized O(1) for monotone x; same results for `lng` (tie rule, user decision 2026-10-28) |
| DS11 | `MonotoneCHT`, `LineContainer` (row 22) beside `LiChaoTree` (row 21) | Different algorithms and domains: an amortized O(1) deque hull for extreme slopes, a breakpoint multiset for any slope and any x, a segment tree over an x range that also takes segments and single-crossing functions |
| DS11/DS27/DS28/DS50 | `PerLiChaoTree` beside `LiChaoTree` | Different domain: immutable versions by path copying, O(log(C)) nodes per line against O(1) |
| DS11 | `StaticSegmentCHT` (row 22) beside `LiChaoTreeCompressed` (row 21) | Different algorithm: added by user decision 2026-12-21 on condition of a measured win, kept on its measured crossover (decided alone): offline monotone hulls per segment-tree node over the sorted points, 1.67-1.75x faster on long segments with many points (`Docs/022-convexhulltrick.md`, Benchmarks); lines only, no online queries |
| DS11 | `RollbackCHT` (row 22) beside `LiChaoTree` and `LiChaoTreeCompressed` with `UNDO` (row 21) | Different algorithm, decided by the user 2026-12-21: binary-search insertion with O(1) undo over slope-ordered lines, measured 1.5-6.6x faster than `LiChaoTree` and 3.6-13x than `LiChaoTreeCompressed` with `UNDO` |
| DS11 | `PerMonotoneCHT` (row 22) beside `PerLiChaoTree` (row 21) | Different algorithm and domain, decided by the user 2026-12-21: a version chain with skew-binary jumps over slope-ordered lines, O(1) memory per line against O(log(C)) path copies, any query x |
| DS11 | `MonotoneCHT::merge` beside `LiChaoTree::merge` | Different algorithm, decided by the user 2026-12-21: a linear merge of two slope-ordered hulls against small-to-large reinsertion in a tree |
| DS28 | `PersistentRangeMex` beside `rangeMex` (row 32) | Decided by the user 2026-11-02: online persistent versions in O(n * log(n)) memory against an offline sweep in O(n) |
| DS28 | `RangeMajority` beside `RangeThresholdFrequency::frequent` with `t = (r - l) / 2 + 1` (row 32) | Decided by the user 2026-11-02: a Boyer–Moore segment tree with verification in O(n) memory against wavelet rank sampling |
| DS11/DS27/DS28/DS50 | `XorBasis::rank(x)` beside `size()`; `XorBasis::intersection` beside Core `BitMatrix` `intersectSpace` (row 62) | Decided by the user 2026-11-02: `rank(x)` is the order index of `x` among the span values (the inverse of `kth`), not the dimension; `intersection` is a 64-bit word basis in O(64^2) against packed matrices. `countRepresentable` (`1ull << size()`), `reducedEchelon` (the stored basis is kept reduced) and `min` (`reduce(x)`; the smallest nonzero span value is `kth(1)`) left the row |
| DS50 | `XorBasis::contains` (`062-xorbasis.hpp`) | Named special case of `reduce` (ruling 1) |
| DS50 | `XorBasis::merge` beside `insert` over `o.b` (row 62) | Batch form (clarified rule) |
| DS50 | `PrefixXorBasis::rangeMax`, `rangeContains` beside `XorBasisCompanion::rangeXorBasisQuery` followed by `max` or `contains` (row 62) | Different algorithm and domain: online queries in O(B) over O(n * B) memory against an offline sweep in O(n + q) memory |
| DS50 | `XorBasis<false>` beside `XorBasis<true>` (row 62) | One template: the flag drops the insert masks and `represent`, which Graphs row 28 does not use (they cost 18–41% there, [062-xorbasis.md](<../../02-Data Structures/Docs/062-xorbasis.md#benchmarks>)) |
| C15 | `rangeMask(bits, l, r)` (`21-bitset.hpp`) | Builder: construction plus `setRange` (clarified rule) |
| C15 | `findNext(p)` (`21-bitset.hpp`) | Accepts `p == n`, which `findFrom` rejects (clarified rule) |
| C15 | `none()` (`21-bitset.hpp`) | Named special case (ruling 1) |
| C15 | `combine<Op>` (`21-bitset.hpp`) | Helper of `combineShift`; dropped from the row 2026-10-12 |
| C15 | `setRange(l, r, false)` (`21-bitset.hpp`) | The flag is the value written, as in `set(p, v)` |
| C02 | `redc(x, lazy)` (`05-montgomery.hpp`) | Unchecked kernel public only because there is no `private` |
| DS01 | Fenwick `lowerBound`, `upperBound`, `descend` (`002-fenwick.hpp`) | Named special case; larger domain (`x <= 0`); 11% faster (`Docs/002-fenwick.md`) |
| DS01 | `SegmentTree::apply` (`003-segmenttree.hpp`) | As the recorded keep `SqrtDecomp::apply` |
| DS02 | `DifferenceArray(2D)::clear` (`005-prefix_sum.hpp`) | Named special case, in place |
| DS02 | `PrefixSum` beside `PrefixProduct<Sum<T>>` (`005-prefix_sum.hpp`) | Named special case: the same results for an additive group, taken as a plain `T` with `+` and `-` instead of a group struct, with `prefixSum` and the braced-list constructor; `PrefixProduct` serves noncommutative groups (DS02 review, 2026-11-12) |
| DS02 | `PrefixSum`, `PrefixSum2D`, `PrefixSum3D`, `DifferenceArray`, `DifferenceArray2D`, `DifferenceArray3D` beside `PrefixSumND`, `DifferenceArrayND` (`005-prefix_sum.hpp`) | Named special cases: the same results at k = 1, 2, 3, with nested-vector input and output, fixed-arity O(1) queries and updates without vector arguments, the braced-list constructors and `addArithmetic` in 1D (DS02 follow-up, 2026-11-27) |
| DS01/DS02 | Braced-list constructors (`002-fenwick.hpp`, `003-segmenttree.hpp`, `005-prefix_sum.hpp`, `006-sqrt_decomposition.hpp`) | Without them `Fenwick<lng> f{7}` picks the size constructor (`Docs/00-notes.md`, Common Foundation Contracts) |
| DS02 | `CoordinateCompression::decode` (`007-ordered_set.hpp`) | Named inverse of `encode`; replaces MI02's `value` |
| DS02 | `previousGreater`, `nextGreater`, `slidingMaximum` (`008-monotone_stack.hpp`) | Named special cases |
| GE01 | `signedAreaApprox` (`003-polygon.hpp`) | Another scale: half the doubled area (clarified rule) |
| GE01 | `polygonContains`, `PolygonLocation` (`003-polygon.hpp`) | Derived classification of the winding number (clarified rule) |
| GE01 | `convexHull` (`004-convexhull.hpp`) | Constant-factor variant (ruling 4) |
| GE01 | `lowerHull`, `upperHull` beside `lowerHullIndices`, `upperHullIndices` (`004-convexhull.hpp`) | Constant-factor variant (ruling 4): points without the index sort and lookups, as `convexHull` beside `convexHullIndices` (GE01 /finish review 2026-11-12) |
| GE01 | `segmentDistanceApprox` beside `linearDistanceApprox` on two segments (`002-line_segment.hpp`) | Constant-factor variant (ruling 4): long double from the exact topology, no `Rational` normalization (GE01 review 2026-11-11); measured 16.2 to 18.5 times faster on random segment pairs (`004-convexhull.md`, Benchmarks, 2026-11-12) |
| GE01 | `projectLineApprox`, `reflectLineApprox`, `reflectDirectionApprox` (`002-line_segment.hpp`) | Different computation (the vector form, dividing twice by the `hypot` length `l` so that a subnormal or overflowing `norm2(b - a)` keeps its result to rounding; since 2026-12-20 it is no longer the single division that gave an exact 0.5, restated 2026-12-21) and domain (any `Point2<T>`) |
| GE01 | `polarLess` beside `polarLessFrom({1, 0}, a, b)`, `argumentSort` beside `argumentSortAround(p, {0, 0})` (`001-point.hpp`) | `polarLess`: a cheaper projection kept for its constant factor (ruling 4), picking the half from coordinate signs with no products where `polarLessFrom` needs two cross and dot products per vector; `argumentSort`: a composition a contest source names as a task (`03-cpp.md`, One API per Operation, Wrappers and compositions), Library Checker's `sort_points_by_argument`, which calls `argumentSortAround` (SHOHAG's `polar_sort(v, o)`) (applied by `/finish GE01`, 2026-12-21) |
| GE02 | `Affine2Approx::orientation()` (`008-coordinate_transform.hpp`) | Derived formula: sign of `determinant()` (clarified rule) |
| GE02 | `CircleApprox::onBoundary`, `contains(dpoint)` (`006-circle.hpp`) | Named special case (ruling 1) |
| GE02 | `rectangleApprox(bool perimeter)` (`007-rotatingcalipers.hpp`) | Shared helper; dropped from the row 2026-10-12 (flag between two operations) |
| GE02 | `circleCentersApprox`, `pointTangentsApprox` (`006-circle.hpp`) | Named special cases |
| GE02 | `farthestPair` (`007-rotatingcalipers.hpp`) | Larger domain (any cloud, index ties) |
| GE02 | `closestPairSimple` (`005-closestpair.hpp`) | Different algorithm, the lighter form of `closestPair` (KACTL's sweep; a Priority exception, user decision 2026-11-27, `omissions.md`) |
| GE02 | `minimumAreaRectangleApproxQuadratic`, `minimumPerimeterRectangleApproxQuadratic` (`007-rotatingcalipers.hpp`) | Different algorithm, the lighter forms of the calipers' rectangles (Freeman–Shapira; a Priority exception, user decision 2026-11-27, `omissions.md`) |
| GE02 | `applyLinear` on `Affine2Approx` and `Affine2`, `Affine2Approx::applyDirection` (`008-coordinate_transform.hpp`) | Named compositions: a segment, ray or line as its two mapped points; the unit image of a direction (user decision 2026-11-27, `03-Geometry/Docs/00-notes.md`) |
| GE23 | `Triangle2::areaApprox` (`009-triangle.hpp`) | Derived formula: half the absolute doubled area (clarified rule) |
| GE23 | `TriangleApprox::area()` (`009-triangle.hpp`) | Derived formula: half the absolute doubled area (clarified rule) |
| GE23 | `Triangle2::orient()` (`009-triangle.hpp`) | Derived formula: sign of `area2()` (clarified rule) |
| GE23 | `Triangle2::locate` (`009-triangle.hpp`) | Named special case of row 03 bounded side: O(1) on three fields without a vertex vector, `int` -1/0/1 like `CircleApprox::locate`, a degenerate triangle as its edges |
| GR01/GR02 | `Graph::read` flags, `CsrGraph::reverse`, `dfsForest`, `KruskalReconstruction::bottleneck` (`001-graph.hpp`, `002-traversal.hpp`, `006-mst.hpp`; the `maximum` flags become named mirrors, Changes) | Only forms, named special cases |
| GR03 | `StrongOrientationResult`, `strongOrientation` (`009-bridges_articulation.hpp`) | Derived `ok` flag and Robbins obstruction witness (clarified rule) |
| GR26 | `FunctionalGraph(const G &g)` (`011-functionalgraph.hpp`) | Builds from a `Graph`, not a legacy format (clarified rule) |
| GR26 | `FunctionalGraph::reachable` (`011-functionalgraph.hpp`) | Named special case (ruling 1) |
| GR26 | `FunctionalGraphFold::segment` (`011-functionalgraph.hpp`) | Helper of `fold`, `cycleAggregate`, `maxStep`; dropped from the row 2026-10-12 |
| MA02 | `starsBars`, `starsBarsExact` (`005-combinatorics.hpp`) | The positive variant is a derived formula with a guard (clarified rule) |
| MA02 | `fibonacciExact`, `LinearSieve::divisors` (`005-combinatorics.hpp`; `004-sieve_algorithms.hpp`) | Larger domain (n = 93); reuses `spf`, unsorted |
| MI02 | `compressEndpoints` (`004-compression.hpp`) | Builder over interval endpoints (clarified rule) |
| MI01 | `randBelow(n)` (`001-random.hpp`) | Helper of `randUlng`, `randLng`, `shuffle`; dropped from the row 2026-10-12 |
| MI02 | `permutationRank`, `permutationUnrank` (`007-permutation.hpp`) | Named special case |
| MI32 | `answer(a…)` (`050-interactive.hpp`) | Named special case, unbudgeted |
| MI32 | `Dice::top()` … `bottom()` (`051-grid_utilities.hpp`) | Accessors of a public data member (as `size()`, `val()`) |
| ST01 | `kmpNext(p)` (`001-prefixfunction.hpp`) | Builds the prefix function itself (clarified rule) |
| ST02 | `common(…, suffix)` (`003-stringhash.hpp`) | Helper; dropped from the row 2026-10-12 (flag form) |
| ST02 | `Trie::search`, `Trie::empty` (`004-trie.hpp`) | Named special case (ruling 1) |
| ST03 | `forbidden(u)` (`006-aho.hpp`) | Named special case (ruling 1) |
| C11 | `mulHigh` (`19-poly.hpp`) | Derived: product then shift (clarified rule) |
| C11 | `mulMod(a, b, m)` (`19-poly.hpp`) | Composition: product then remainder (clarified rule) |
| C11 | `reverse(n)` parameter (`19-poly.hpp`) | The length-n reversal, a derived formula (clarified rule) |
| C11 | `integ(a, c)` parameter (`19-poly.hpp`) | A general constant; `integ(a)` is its special case (clarified rule) |
| C11 | `truncatedMul` (`19-poly.hpp`) | Cheaper projection (ruling 4) |
| C11 | `square` (`19-poly.hpp`) | Named special case |
| C11 | `relaxedMul`, `semiRelaxedMul` (`19-poly.hpp`) | Batch forms of an online algorithm |
| C11 | `PolyCompanion::convolutionLng`, `convolution2p64`, `convolutionArbitraryMod` (`19-poly.hpp`) | Only forms of their algorithms; different domain (raw `ulng`, runtime modulus) |
| C11 | `poly_detail::Mont`, `Mont8`; `composeBrentKung` (`19-poly.hpp`) | Different REDC variant without per-call asserts; larger domain (rings) |
| C12 | `integ(a, c)` parameter (`20-polymini.hpp`) | A general constant; `integ(a)` is its special case (clarified rule) |
| DS04 | `DualFenwick` (`011-fenwick_tree_advanced.hpp`) | Different purpose: range add and point get (clarified rule) |
| DS47 | `IntervalMap::fold` (`024-interval_set.hpp`) | Derived accumulation over `enumerate` (clarified rule) |
| DS47 | `IntervalSet::contains` (`024-interval_set.hpp`) | Named special case (ruling 1) |
| DS05 | `CommutativeDualSegmentTree` (`012-lazysegmenttree.hpp`) | Constant-factor variant (ruling 4) |
| DS04/DS05/DS06/DS47 | `IntervalSet::covers` (`024-interval_set.hpp`); `000-monoids.hpp` presets | Only form; named special cases |
| DS49 | `HashTable::contains`, `HashMap::get(k, def)` (`061-hashmap.hpp`) | Named special case (ruling 1) |
| DS49 | `SortedList::contains` (`064-sortedlist.hpp`) | Needs the comparator test; `count` is O(√n) |
| MA04 | `CrtIncremental` (`010-crt.hpp`) | Online form of `crt` (clarified rule) |
| MA04 | `inverseXgcd` (`009-modinverse.hpp`) | Named special case |
| ST06 | `sais(const vector<T> &)` (`012-sais.hpp`) | Compresses the alphabet itself (clarified rule) |
| ST06 | `compressAlphabet` (`012-sais.hpp`) | Different algorithm: one index sort and a scan (clarified rule) |
| ST04 | `SuffixAutomaton::isSubstring` (`010-suffixautomaton.hpp`) | Named special case (ruling 1) |
| GR07 | Tarjan inside `satisfiable` (`018-twosat.hpp`) | Constant-factor variant (ruling 4) |
| GR10 | `maximumIndependentSet()` (`021-matching_bipartite.hpp`) | Separate operation (ruling 2) |
| MA06 | `crossCorrelation` (`013-convolution.hpp`) | Derived: convolution with `b` reversed (clarified rule) |
| MA06 | `convolution2d` (`013-convolution.hpp`) | Rank-2 named special case |
| ST34 | `bitsetLcs` (`019-lcs.hpp`) | Bit-parallel on types where `lcs` falls back to the scalar DP (clarified rule) |
| ST07 | `rotationEquivalent`, `isLyndon` (`015-minrotation.hpp`; `014-lyndon.hpp`) | Named special case (ruling 1) |
| ST34 | `countPalindromicSubsequences(s, distinct)` (`019-lcs.hpp`) | Only form of both DPs |
| DS26 | `SWAGStack` (`030-aggregation_queue.hpp`) | Constant-factor variant: one array, no extra `op(e(), ·)` per fold (ruling 4) |
| DS08 | 2D point `apply` (`015-segment_tree_2d.hpp`) | As `SegmentTree::apply` and the recorded `SqrtDecomp::apply` |
| DS07/DS08/DS26 | `LazySegmentTreeBeats`; merge-sort-tree `countLess`, `countRange`, `countEqual`, `maxLeq`, `minGeq`, `set` (`014-segtreebeats.hpp`; `016-mergesorttree.hpp`) | Larger domain (`fail`); named special cases, cheaper cascades |
| MA07 | `polyMul` (`014-polynomial_algorithms.hpp`) | Composition: convolution then trim (clarified rule) |
| MA07 | `nthTermLinearRecurrence` (`015-linear_recurrence.hpp`) | Builds the generating function itself (clarified rule) |
| MA07 | `consecutiveTerms` (`015-linear_recurrence.hpp`) | Builds the generating function itself (clarified rule) |
| MA07 | `polyDivLinear`, `polyGcd`, `polyInverseMod`, `fiduccia`, `kitamasa`, `berlekampMassey` (`014-polynomial_algorithms.hpp`; `015-linear_recurrence.hpp`) | Named special cases; cheaper (`polyGcd`); only form; `tryX` pair |
| ST08 | `shiftOr`, `shiftAnd` (`017-bitap.hpp`) | Single-word constant-factor variants (ruling 4) |
| ST08 | Pattern overloads of `shiftAnd`, `shiftOr`, `shiftOrMultiword`, `bitapHamming`, `bitapEdit` (`017-bitap.hpp`) | Build the masks themselves (clarified rule) |
| ST08 | `isSubstring` (`016-string_matching.hpp`) | Named special case (ruling 1) |
| ST08/ST20/ST23 | `countOccurrences`, `BitsetText::count`, `lfMapping` (`016-string_matching.hpp`; `017-bitap.hpp`; `029-bwt.hpp`) | Only disjoint form; cheaper counts; standard map |
| ST09 | `lexMinSuffixPerPrefix`, `occurrenceCount` (`022-lexicographic_queries.hpp`) | Batch form with derived starts over `IncrementalLyndon`; derived count, `n + 1` for the empty range (clarified rule) |
| ST09 | `occurrenceRange`, `SubstringOrder` kth queries (`022-lexicographic_queries.hpp`) | Different domain from `SuffixArray::patternRange` (a substring by position, RMQ search) and different algorithm and domain from the automaton kth queries (suffix array, integer sequences) |
| ST09 | `PointUpdateHash::common`, `SequenceHash::common` (`023-dynamicstringhash.hpp`) | Helper of `lcp` and `lcs`, as `StringHash::common` |
| GE03 | `minkowskiDifference` (`011-minkowskisum.hpp`) | Derived: negation then sum (clarified rule) |
| GE03 | `minkowskiSumHull` (`011-minkowskisum.hpp`) | Larger domain: any point sets (clarified rule) |
| GE03 | `halfplane_detail::vertex`; `polygonKernel` (`010-halfplaneintersection.hpp`) | Detail helper; different algorithm, user decision 2026-10-10 (`03-Geometry/Docs/00-notes.md`, GE03/GE24/GE25 Completeness Decisions (2026-10-10)) |
| GE03 | `polygonKernelLinear` (`010-halfplaneintersection.hpp`) beside `polygonKernel` | Different algorithm (Lee–Preparata, `O(n)`), user decision 2026-10-10 (`03-Geometry/Docs/00-notes.md`, GE03/GE24/GE25 Completeness Decisions (2026-10-10)) |
| DS13 | `lcaRmqBridge` (`027-cartesiantree.hpp`) | An LCA–RMQ reduction, not a rename (clarified rule) |
| C04 | `explicit operator bool` beside `isNil` (`09-infint.hpp`) | Decided 2026-10-16: both stay, `isNil` for Poly's `BigInt` concept and the modint-style truthiness |
| C04 | `infint_detail` NTT, FFT and Montgomery kernels beside Poly's and `05-montgomery.hpp` | Decided 2026-10-16: InfInt keeps independent kernels and depends on `01-template.hpp` only |
| C04 | `divModSlow` beside `divMod`; `isPerfectSquare` beside `isqrtRem`; `isProbablePrime` beside Mathematics `bpsw` | Knuth D as a separate algorithm; residue filters before the root; BPSW on arbitrary size (decided 2026-10-16) |
| C04 | `schonhageStrassen` with `Fermat` beside `transformMul` (`09-infint.hpp`) | Tested, undispatched backend kept for completeness; user decision 2026-10-25 (`01-Core/Docs/09-infint.md`, Limits) |
| C04 | `infint_detail::divKnuth` beside `divBasecase` (`09-infint.hpp`) | Decided 2026-11-01 by the user: the in-place Knuth D kernel and its copying entry point, both internal; `divRem` runs `divKnuth` on its own normalised copy, one dividend copy fewer |
| C04 | `fastio_detail` input kernels `dec8`, `decWord`, `hexWord`, `hex8`, `dec19`, `hex16` and output kernels `dec8Chars`, `dec16Chars`, `dec19Chars`, `hex16Chars`, `writeDec` (64-bit: InfInt's `writeDec24`; 128-bit: `writeDec2`), `writeHex`, `DIGITS2`, `POW10` and `decLen` beside InfInt's statics (`23-fastio.hpp`, `09-infint.hpp`) | Decided 2026-11-01 by the user: `dec19` and `hex16` read a 32-byte window before the token's end, which needs the reader's padding, where InfInt's take an exact view and never read past it; the other kernels repeat so each header copies alone, and a change to one is measured and mirrored in the other. Names follow one scheme in both headers (user decision 2026-11-01): parsers `<base><digits>` (`dec8`, `hex8`, `hex16`, `hex32`, `dec19`), digit writers `<base><digits>Chars`, out-of-line tails `<operation>Rest` (`readRest`, `toCharsRest`, `divModRest`; fast I/O names the token kind: `tokenRest`, `intRest`, `textRest`) |
| C04 | `FastInput` `readInt` beside `readToken` + `parseInt`, `readToken(string &)` beside `readToken(string_view &)`, `read<B>`, `readText<B>` beside `readToken` + the type's `read`; `FastOutput` `print` beside `writeValue`, `writeValue` beside the typed writers, `writeText<B>` beside `charsBound` + `toChars`, the `end` byte of `write`, `writeInt`, `writeDouble` | Decided 2026-11-01 by the user: the one-call form; an owned copy where the view borrows the buffer; dispatch over ranges, pairs and tuples (`writeValue` per value, `bool` as 0/1); short text tokens taken by assignment and long ones without a copy; one room check for a value and its separator, with one retry after a drain |
| C04 | InfInt `writeDec` beside `writeDec24` (`09-infint.hpp`); `fastio_detail::hex16` beside `hex32` (`23-fastio.hpp`) | Decided 2026-11-01 by the user: `writeDec` stays inside the caller's bounds where `writeDec24` needs 24 bytes of room; `hex16` is the one-word path of 64-bit and narrower types, `hex32` the two-word path of 128-bit ones |
| DS03 | `PartiallyPersistentDSU::uniteTime` (`010-persistentdsu.hpp`) beside row 65 `MergeHistoryForest::earliestConnectTime` | Different algorithm: a walk over attach times in the union-by-size forest, no merge forest or LCA (clarified rule) |
| DS51 | `OfflineDeletion::insert`, `erase` beside `addInterval` (`063-offline_deletion.hpp`) | Larger domain: unpaired per-key events with multiplicities, paired through an ordered map and closed at `n` (clarified rule) |
| GR12 | `blockOf` (`027-blockcuttree.hpp`) | Maps a vertex to its unique block, -1 at articulation points |
| GR69 | `maximumBranching` (`025-directedmst.hpp`) beside `DirectedMst::arborescence` | Different problem: no root, any number of roots, only positive arcs; built on the contraction engine, not a sign mirror |
| GR12 | `OfflineDynamicConnectivity::insertEdge`, `eraseEdge` beside `addEdge` (`026-dynamic_connectivity.hpp`) | Larger domain: unpaired per-pair events with multiplicities, as DS30/DS31/DS03/DS51 `OfflineDeletion::insert`, `erase` |
| GR12 | `OfflineDynamicConnectivity` (`026-dynamic_connectivity.hpp`) | Named special case of Data Structures row 63 `OfflineDeletion` with `RollbackDSU` (Data Structures `Docs/00-notes.md`, Ownership Boundaries, reworded) |
| MA10 | `ceilSum` (`018-floorsum.hpp`) | Named special case (ruling 3) |
| MA10 | `enumerateQuotients` (`018-floorsum.hpp`) | Stored form beside the callback `forEachQuotientBlock`, as the kept `factorize()` (clarified rule) |
| MA10 | `maxOfModOfLinear` (`018-floorsum.hpp`) beside `minOfModOfLinear` | Mirror (ruling 3) |
| MA10 | `josephus` (`019-josephus.hpp`), `josephusKth` at `t = n - 1`; `josephusK2` | Named special case (the survivor); `josephusK2` is a different algorithm (O(1) closed form). The plain O(n) loop and `josephusLarge` were merged into `josephus` by user decision 2026-10-18 |
| MA10 | `continuedFractionSqrt` (`020-continued_fraction.hpp`), `continuedFractionQuadratic(0, D, 1)` | Named special case |
| MA52 | `gridPaths` (`067-lattice_paths.hpp`) beside `combiNR(dx + dy, dx)` | Larger domain: returns 0 for unreachable targets, which `combiNR` rejects (clarified rule) |
| MA52 | `catalanConvolution`, `catalanTriangle` (`067-lattice_paths.hpp`) beside row 05 `ballot` | Named special case (the k-th power of the Catalan series equals the weak ballot to (n + k - 1, n)) and batch form in any ring (additions only) |
| MA26 | `combinatorics_advanced_detail::inverse` (`012-combinatorics_advanced.hpp`) beside row 09 `inverseXgcd` | Larger domain: a private 128-bit Euclid for moduli up to 2^64 - 1, where `inverseXgcd` takes `lng` |
| ST05 | `isSubstring` (`011-suffixtree.hpp`) | Named special case (ruling 1) |
| DS25 | `WeightedDSU` over non-commutative groups (`029-weighteddsu.hpp`; the planned `NoncommutativeWeightedDSU`) | Larger domain: non-commutative groups (clarified rule); one orientation-correct `WeightedDSU<G>` covers both |
| DS52 | `LinkedDSU::unionEnumerate` (`065-dsu_extensions.hpp`) | Derived: the newly merged pairs (clarified rule) |
| DS52 | `ComponentSumDSU` (`065-dsu_extensions.hpp`) beside row 09 `RollbackDSUAggregate` | Different algorithm: path compression, no undo |
| DS32 | `DecrementalSet` (`036-fastset.hpp`) beside `FastSet` | Different algorithm: a DSU over runs of empty words, O(alpha(n)) amortized on the erase-only domain |
| MA08 | `tridiagonalSolve` (`016-linear_algebra.hpp`) beside `bandedSolve(·, 1, 1, ·)` | Named special case (clarified rule): three-diagonal input without band packing, O(n) |
| MA08 | `inverse` (`016-linear_algebra.hpp`) beside `solveLinearMultiRhs(a, identityMatrix(n), x)` | Named special case (clarified rule): in place, square, singularity status |
| MA08 | `matrixRank` (`016-linear_algebra.hpp`) beside `rref(copy).size()` | Cheaper projection kept for its constant factor (ruling 4): forward elimination only |
| MI34 | `kLargest` (`054-kbest_enumeration.hpp`), every `kSmallest*` under `std::greater<>` | Mirror of `kSmallest*` (ruling 3) |
| MI18 | `treeKnapsack` (`029-knapsack_advanced.hpp`) beside Graphs row 14 `subtreeMergeDp` | Different algorithm: O(n * W) preorder suffix tables against O(n * W^2) subtree merging |
| MI34 | `kSmallestPairSums` (`054-kbest_enumeration.hpp`) beside `kSmallestSortedListSums({a, b})` | Named special case (clarified rule): two sorted arrays, `(sum, i, j)` tie order and index pairs, as `kSmallestSubsetSums` (Keeps) |
| MI18 | `boundedKnapsackMonotoneQueue`, `smallWeightKnapsack` (`029-knapsack_advanced.hpp`) beside `KnapsackDP::exact` (`013-knapsack.hpp`) | Different algorithms: monotone-queue O((n + 1) * (W + 1)) and SMAWK over D distinct weights O(n log n + (D + 1) * (W + 1)) against binary splitting O((W + 1) * (n + 1 + sum(log(c_i + 1)))) |
| MI18 | `knapsackCountsFps` (`029-knapsack_advanced.hpp`) beside `KnapsackCounts<ModInt>` (`013-knapsack.hpp`) | Different algorithm: power-series log/exp O((t + 1) * log(t + 2) + n) against the O((n + 1) * (W + 1)) counting DP, same counts modulo a prime above t |
| GR13 | `cycleSpaceDimension`, `isIndependentF2` (row 28) beside `m - n + connectedComponents(g).count` and `BitMatrix` rank | Derived formula; bool form (ruling 1) |
| GR13 | `eulerCharacteristic` (row 29) beside `n - m + faces().size()` | Derived formula (clarified rule) |
| DS28 | `StaticRangeFrequency::count` (`032-static_range_queries.hpp`) beside `PointSetRangeFrequency(a).count`, `MergeSortTree::countEqual`, `WaveletMatrix::countEqual`, `PersistentValueTree::countEqual` | Constant-factor variant (ruling 4): sorted (value, position) pairs, O(n) words, needs only `<` |
| MA09 | `bisectionRoot` (row 17) beside `binSearchRealBracket` | Root finding with a predicate derived from f (clarified rule) |
| MA09 | `isqrtRemainder` (row 21) beside `isqrt` | Derived formula (clarified rule) |
| MA09 | `ceilKthRoot` beside `ikthRoot` (row 21) | Derived formula: floor plus one unless exact (clarified rule) |
| MA09 | `isqrt`, `icbrt` beside `ikthRoot` (row 21) | Named special cases; `icbrt` also takes signed input |
| MA09 | `isPerfectSquare` beside `isqrtRemainder` (row 21) | Named special case with a residue prefilter |
| MA09 | `kahanSum` beside `neumaierSum` (row 17) | Different recurrence (Neumaier never worse) |
| MA09 | `hornerDerivative` (row 17) beside row 14 `polyEval` | Different result: value and derivative in one pass, over any ring |
| C07 | `/=(Matrix)`, `operator/` (`13-matrix.hpp:326,397`) | Composition MATLAB `mrdivide` names (B/A = B·inv(A)); calls `inv` and `*` |
| C07 | row 13: `solveAll` (row 13) | Batch form: one elimination gives a solution and the kernel; calls `solveLin`, `ker` |
| C07 | `size()` (`13-matrix.hpp:287`) | Accessor of a public data member |
| C07 | `rref<opt>` (`13-matrix.hpp:768`) | Only row-echelon form (`rnk`) |
| C07 | row 13: `StaticMatrix<T, N, M>` (row 13) | Own type (compile-time shape, fixed storage); a copy of `Matrix` code needs its reason in `01-Core/Docs/00-notes.md` |
| C07 | row 13: `rowSpace`, `colSpace` (also BitMatrix) (row 13) | Compositions SymPy names (`rowspace`, `columnspace`); call `rref` |
| C09 | row 15: `solveAll` (row 15) | Batch form: one elimination for both (clarified rule) |
| C09 | `size()` (`15-bitmatrix.hpp:84`) | Accessor of a public data member |
| C13 | `polyMulMod(a, b, c)` (`17-sparsematrix.hpp:108`) | Accepts L = 0 and non-field T, which `PolyModulus` rejects (clarified rule) |
| C13 | `size()` (`17-sparsematrix.hpp:45`) | Accessor of a public data member |
| GR25 | `perfectMatchingExists` (row 22) | Named special case (ruling 1) |
| ST11 | `borders`, `periods` (row 27) | Wrappers in another row (27 beside 01), calling `prefixBorders`, `prefixPeriods` over `prefixFunction(s)`; MAS `periods` |
| ST11 | `isPrimitive` (row 27) | Bool test (ruling 1); calls `prefixPeriod` |
| ST25 | `stringFromPrefixFunction`, `stringFromZ` (row 31) | Wrappers in row 31 calling `validPrefixFunction` (and `zToPrefix`), or a minimum-alphabet witness: kept either way; MAS `inverse_z_algorithm` |
| GR35/GR36/GR37/GR38 | `blockTree`, `isCactus` (row 41) | `blockTree` wraps row 27 `blockCutTree` for cacti (OIW block forest); `isCactus` is a bool test (ruling 1; MAS `is_cactus`) |
| MA11 | `multipointEvaluateGeometric` (row 22) | Wrapper in another row: row 22 owns the general chirp-z (LC `multipoint_evaluation_on_geometric_sequence`); row 65 `bluesteinTransform` calls it with a = 1 |
| MI08 | `exactCover` (row 25) | Batch builder over `DancingLinks` (clarified rule) |
| GR05 | `TreeEccentricities` fields `radius`, `center` (row 14) | Derived formulas of the eccentricities (no `treeRadius`, `treeCenter` functions exist) |
| GR04/GR05/GR70 | `HLD::lca`, `distance`, `kthAncestor` (row 15) beside `LCA`, `EulerLCA` (row 07) (GR04/GR05/GR70 rows) | Different algorithm: heavy-path climbing in O(log(n)) with O(n) memory against binary lifting and Euler RMQ (contributor proposal) |
| GR04/GR05/GR70 | `TreeMonoid::pathFold` (row 15) beside `LCAFold::pathFold` (row 07) (GR04/GR05/GR70 rows) | Larger domain: point updates and path or subtree actions; `LCAFold` is static (contributor proposal) |
| GR05 | `EulerTour` (row 14) beside `lca_detail::Forest` (GR05 rows) | Public static Euler tour with half-open ranges; `Forest` is a detail helper (contributor proposal) |
| MI05 | `vectorHash` (row 19) | Different algorithm: random-base polynomial hash (clarified rule) |
| MI05 | `pairHash` (row 19) | Different algorithm: random-base polynomial hash (MAS `hash_pair`), not `CustomHash` splitmix mixing |
| MI04/MI05/MI06 | `kWayMerge` (rows 15, 44) | Heap merge, O(N log k), a larger domain than a two-way merge (ALG external sorting); row 44 `externalMergeSort` calls it |
| MI04 | `hilbertIndex2D` (row 16) | Row 16 owns Hilbert order (`Docs/00-notes.md`, Advanced and Esoteric Contracts); see DS12 |
| MA13 | `grundySum` (row 25) | Composition over whole games (`grundy`, then `nimSum`) returning a winning component move; NYA, CPALG |
| MA13 | `nimWin` (row 25) | Named special case (ruling 1) |
| MI26 | `evaluateExpression` (row 37) | Named composition (OIW expression): calls `tokenize`, `shuntingYard`, `evaluatePostfix` |
| GR39 | `coreNumbers`, `degeneracyOrdering`, `kCore` (row 42) | Different results (cores, order) and a derived set (clarified rule) |
| GR65 | pair `edgeConnectivity`, `edgeDisjointPaths`, `minimumEdgeCut` (formerly edge `mengerCut`, row 45) | Graph connectivity with unit capacities built inside (decided 2026-10-11) |
| GR39/GR58/GR60/GR65 | global `edgeConnectivity` (rows 45, 43, 44) | Wrapper in row 45 (NetworkX `edge_connectivity`): `stoerWagnerSparse` undirected, `MaxFlow` directed (larger domain) |
| GR39/GR58/GR60/GR65 | `differenceConstraints` (rows 45, 43, 44) | Named composition (OIW difference constraints): calls `bellmanFord` |
| MI33 | `countBalanced` (row 53) | Larger domain: prefix completions and k bracket types (CSES 2187, CPALG, OIW); calls Mathematics `ballot`, `catalan` |
| MI21 | `setPartitionDP` (row 32) | Named composition (EDPC U "Grouping"): calls `submaskTransitionDP`, `restoreMask` |
| GE10 | `diskIntersectionArea` (row 23) | Named special case (k = n) of `diskCoverageArea` with its own convex O(n log n) algorithm |
| GE10/GE30/GE18 | unweighted beside weighted forms (row 25 (and row 48, GE38)) | Named special case (unit weights); the weighted forms have the larger domain |
| GE18 | `greatCircleDistanceApprox` (row 27) | Wrapper on `Point3` calling `angleApprox`, and another formula for angle inputs (KACTL `sphericalDistance`) |
| MA29 | `newtonPolish` (row 29) | Larger domain: complex polynomial roots after Aberth; row 17 `newtonRoot` is real only |
| MI10 | `daysBetween`, `addDays`, `dayOfYear` (row 27) | Named compositions (Python `datetime`): call `daysFromCivil`, `civilFromDays` |
| GE28 | `DynamicUpperHull` (row 20) | Separate operation: fixed universe with active flags, upper hull only (MAS `dynamic_upper_hull`) |
| GE32 | `halfplaneCount`; `manhattanNearestNeighbour` (row 29) | `halfplaneCount`: offline angular sweep, or a row 29 wrapper of row 41 `halfspaceRangeCount`; `manhattanNearestNeighbour`: bipartite domain (MAS `manhattan_nns`), not row 21's one-set sweep |
| GE11 | `orient2d` `lll` overload (row 36, formerly `orient2dInt`) | Larger domain: exact past about 2^62, where row 01 `orient` overflows (SHEWCHUK) |
| GE04 | `countIntersections` (row 12) | `Count` variant, cheaper than the pair list (ruling 4; CPALG, CGAL) |
| GE26 | `triangulatePolygon`; `trapezoidalDecomposition` (row 18) | `triangulatePolygon` (formerly `triangulateSimple`, renamed SUP27): named composition of `monotonePartition`, `triangulateMonotone` (MAS); `trapezoidalDecomposition`: row 18 wrapper of row 34 `TrapezoidalMap::build` |
| GE29 | `tangentCircles(point, point, r)`; point and line cases of `apolloniusCircles` (row 24) | Wrappers in row 24 calling `circleCentersApprox`, `circumcircleApprox`, `incircleApprox` and the excircles (HIT `problem_of_apollonius`) |
| GE09 | `manhattanMst`; `manhattanFarthestPair` (row 21) | Builders over the edges and the Chebyshev transform (clarified rule) |
| GE09/GE08 | `euclideanBottleneck` (rows 21, 22, 32) | Separate operation: unit-disk components at a threshold, composed over `euclideanMst` |
| GE09/GE08 | `euclideanMstQuadratic` (rows 21, 22, 32) | Lighter O(n^2) Prim (Priority); formerly `euclideanMstDense`, renamed SUP27 |
| GE09/GE08 | `Voronoi::adjacency` (rows 21, 22, 32) | Wrapper on another type calling row 31 `Delaunay::adjacency` |
| GE31 | `Plane3::distanceApprox` (row 26) | A type's members are their own context (2026-11-08); calls the free `distanceApprox` |
| GE12 | `hull3SurfaceArea`, `hull3Volume` (row 37) | Computed from the hull itself (clarified rule) |
| PY01 | `binSearch` (formerly `binarySearchInt`); `fibSearch` (formerly `argminUnimodal`) (`002-search`) | `binSearch`: the endpoint-independent `binSearch(ok, ng, f)` C++ keeps beside `firstTrue`; `fibSearch`: Fibonacci search |
| PY02/PY20/PY41 | inlined `SegmentTreeMin`, `SegmentTreeMax`, `SegmentTreeSum`, `SparseTableGcd` (and `_29` range-add variants, PY12/PY21/PY48) (`_08`, `_13`) | PyPy constant-factor variants (ruling 4) |
| PY03 | `dijkstraWitness` (`_09` (:17)) | Named composition (LC `shortest_path`): `dijkstra`, then `restorePath`; named `dijkstraWitness` |
| PY17 | `countOccurrences` (`_10` (:18)) | Derived count (clarified rule) |
| PY19 | `rodCutting` (`_12` (:20)) | Builder over lengths and prices (clarified rule) |
| PY08 | `randomPermutation` (`_27` (:42)) | Derived: a sample of `range(n)` (clarified rule) |
| PY12/PY21/PY48 | `fold` (`_61` (:67)) | Mirrors the kept C++ `IntervalMap::fold` |
| PY18/PY43 | `farthestPair` (`_55` (:61)) | Composition (LC `furthest_pair`) mirroring C++ `farthestPair`: `convexHull`, then `ConvexCalipers.diameter` |
| PY01/PY40 | `inverseXgcd` (formerly `modInv`) (`_003`) | Mirrors C++ Mathematics row 09 `inverseXgcd`, -1 for a nonunit, which stdlib `pow(a, -1, m)` does not give (user decision 2026-11-10, SUP27 mirror rule) |
| PY33/PY46 | `nimSum` (`_58` (:64)) | Named special case (clarified rule) |
| PY47 | `maximumIndependentSet` (`_59` (:65)) | Separate operation (ruling 2) |
| DS22/DS20/DS33/DS53 | `RangeTree::count`, `prod` (row 43) | Wrapper in another row (43) calling row 16 `MergeSortTree::countRange` and row 15 `SegmentTree2DSparse::prod` (NYA abstract range tree) |
| GE13 | `feasiblePoint3` (row 38) | Wrapper in row 38 calling row 42 `seidelLp` (CGAL `halfspace_intersection_interior_point_3`); named `halfspaceInteriorPoint3` |
| GE20 | `upperEnvelope` (row 41) | Named special case (ruling 3) |
| GE20 | `lowerEnvelope` (row 41) | Returns the envelope itself; DS `MonotoneCHT` and `LineContainer` answer queries only (MAS `line_min_function`, CGAL Envelope_2) |
| GE14/GE19/GE20 | `geodesicPath` (row 39) | Named composition (alubiw CS860): row 18 triangulation, then `funnel` |
| GE14 | `shortestPathAmongObstacles` (row 39) | Only form (irrational lengths; Graph weights are `lng`) |
| GE15 | `minimumEnclosingBall` (d = 2) (row 42) | Floating, any d, beside row 14's exact circle (CGAL Bounding_volumes) |
| GE36 | `l1Voronoi` (row 46) | Builder: the Chebyshev transform (clarified rule) |
| GE40 | `alphaShape2` (row 50) | Named composition: filters `alphaComplex2` by alpha (CGAL Alpha_shapes_2); moved to the backlog with its row (SUP38, 2026-12-15) |
| GE41 | `convexPolyhedronIntersection` (row 51) | Composition in row 51 calling row 38 `clipPolyhedronByPlane` |
| GE42 | `continuousFrechet` (row 52) | Distance only, cheaper than the matching (ruling 4); the matching is renamed `continuousFrechetWitness` (SUP27) |
| GR16 | exact `minimumVertexCover`; `cliqueCover` (row 49) | Separate operations (ruling 2) |
| GR15 | `matroidUnion` beside `matroidPartition`; row 42 `forestDecomposition` (rows 48, 42) | Named compositions (HIT `matroid_union`): `matroidPartition` calls `matroidUnion`, which calls `matroidIntersection`; `forestDecomposition` calls `matroidPartition` on graphic matroids (Wikipedia, Arboricity) |
| GR18/GR21/GR24 | `DynamicForest` (`link`, `cut`, `connected`, `lca`, `pathFold`, `pathApply`, `evert`) (row 51) | Wrapper in Graphs row 51 over DS row 37 `LinkCutTree` (KACTL, MAS, TKO); it calls it, never copies it |
| GR18 | `secondBestMst`, `mstForcedEdge`, `mstForbiddenEdge`, `isMstUnique` (row 52) | Named special cases and bool tests (ruling 1) over `mstEdgeSensitivity` (CPALG `second_best_mst`, CF 160D, OIW) |
| GR41 | `bipolarOrientation` (row 60) | Derived orientation (clarified rule) |
| GR41/GR48/GR49/GR71 | `earDecomposition` (rows 60, 68) | Named composition (NetworkX chains): calls `chainDecomposition` |
| GR45 | minimum and maximum perfect matching pair; `maximumWeightMatching` dense and sparse; row 58 `maximumWeightMatchingGabow` (GR22) (rows 64, 58) | The min/max pair is a sign mirror (ruling 3), dense and sparse are different algorithms, Gabow is a third; names to `maximumWeightMatching`, `maximumWeightMatchingDense`, `maximumWeightMatchingGabow` (SUP27) |
| GR53 | `cycleBasisWeight` (row 72) | Derived sum (clarified rule); moved to the backlog with its row (SUP38, 2026-12-15) |
| GR50 | `eulerize` (row 69) | Named composition (NetworkX `eulerize`): calls `minimumTJoin` |
| GR67 | `globalMinCutExtremeSets` (row 83) | Derived minimum (clarified rule) |
| GR68 | `dynamicDiameter` (row 84) | Wrapper in another folder over DS row 39 `TopTree` with its `Diameter` preset (CEOI 2019 "Dynamic Diameter") |
| MA16 | `dirichletConvolutionPrefix`, `dirichletInversePrefix` (row 32) | Free functions calling `DirichletSeries::mul`, `inv`, another context (user decision 2026-11-10) |
| MA19 | `pFreeFactorialModPrime` (row 37) | Separate operation: the unit part of n! mod a large prime by Wilson blocks, not row 12 `factorialValuation` (CPALG, OIW) |
| MA19 | `faulhaber(k)` (row 38) | Named composition in another row by another algorithm (MAS `faulhaber`): calls `bernoulliTable` |
| MA28 | `labelledSet`, `labelledCycle`, `logarithmicTransform` (row 40) | Named compositions (OEIS transforms): call row 14 `fpsExp`, `fpsLog` with the EGF conversions |
| MA28 | `burnsideCount` (row 40) | Reuses the caller's fixed-point counts; see MA49 |
| MA21 | `isIrreducible` (row 42) | Owner; see MA30 |
| MA22 | `circulantMultiply` (row 44) | Wrapper in row 44 calling row 13 `cyclicConvolution` (SUI `circulant_matrix`) |
| MA22 | `toeplitzMultiply` (row 44) | Wrapper in row 44 calling row 13 `middleProduct` (SciPy `scipy.linalg.matmul_toeplitz`) |
| MA22 | `hankelSolve`, `vandermondeSolve` (row 44) | `hankelSolve`: orientation mirror of `toeplitzSolve` (ruling 3), calling it; `vandermondeSolve`: Björck–Pereyra, a different algorithm, with the dual (transposed) solve the row names too |
| MA30 | `isIrreducibleModPrime` (row 46) | Wrapper in row 46 calling row 42 `isIrreducible` (NTL `ZZ_pXFactoring`) |
| MA30 | `composedSum`, `composedProduct` (row 46) | Mod-p power sums against exact arithmetic over Z; annotate both domains |
| GR19 | `countWalks` (row 53) | Named composition (CPALG fixed-length paths): calls Core `Matrix::pow` or Mathematics `matrixPowerVector`; row 53 owns it |
| MA33 | `latticeDeterminant` (row 49) | The only listing now: row 35 lists `gramDeterminant` |
| MA34 | `MultivariateFps::mul` beside `multivariateConvolution (truncated)` (row 50) | Total-degree (in the backlog) against per-coordinate truncation, which row 50 names |
| MA37 | `maxPlusConvolutionConcave*` (row 53) | Named special case (ruling 3) |
| MA40 | `locatorBerlekampMassey` (row 56) | Member of another type and a different algorithm beside `locatorEuclidean`; errors only call row 15 `berlekampMassey` |
| MA45/MA50/MA51 | `SetPowerSeries::mul` (row 66) | Wrapper on another type (LC `subset_convolution`) calling row 24 `subsetConvolution` |
| MA46 | `composedSumExact`, `composedProductExact` (row 61) | Exact over Z (see MA30) |
| MA49 | `burnsideOrbitCount` (row 64) | One-shot form from a group; `burnsideCount` takes the counts (clarified rule) |
| ST12 | `isSubstring` (row 33) | Named special case (ruling 1) |
| ST14 | `BidirectionalFmIndex::count` (row 36) | Wrapper on another type calling `FmIndex::count`, or its own synchronized-interval search if it holds no `FmIndex` |
| ST17 | `deBruijnLinear` (row 41) | Different result: the linear sequence (clarified rule) |
| ST29 | `RIndex::count` (row 46) | Wrapper on another type calling `RlFmIndex::count` (r-index, count and locate) |
| ST31 | `prefixSubstringLcs` (row 48) | Named composition (LC `prefix_substring_lcs`): `SemiLocalLcs` build, then `prefixSubstring` |
| ST32 | `forwardDawg` (row 49) | Different result: occurrences, not matching statistics (clarified rule) |
| PY15/PY16 | `bisectionRoot` (`_50` (:79)) | Named composition mirroring C++ `bisectionRoot`: calls the real bisection on the sign of f |

## Conventions

SUP26 re-classified every package section and kept entry under the 2026-11-08 rule on 2026-11-10 ([Docs/00-duplicate-rereview.md](Docs/00-duplicate-rereview.md)).

Locations are relative to the package's folder and tests to `96-Local Testing/<folder>/`; "row NN" is the `00-index.md` row of header `NN-`, "clarified rule" cites `03-cpp.md`, One API per Operation, and "ruling N" the Nth of the Rulings above. A `remove (row only)` item has no code to change, or its code is a pinned extraction whose body stays until the package rewrites it.

## C07 — 01-Core — matrix (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `Matrix(vector<T>, bool axis)` | `13-matrix.hpp:267` | `Matrix(1, n, v)`, `Matrix(n, 1, v)` | ask | an empty `v` gives 0×0 here and 1×0 or 0×1 from the replacements, so the results differ at the edge (`03-cpp.md` removes only a form with exactly its purpose and results): remove with the edge accepted, or keep | none | `13-matrix.hpp:345,346,421,549` |
| `*=(vector)`, `vector * Matrix`, `Matrix * vector` | `13-matrix.hpp:318,345,346` | `a * Matrix(n, 1, b)`, `Matrix(1, n, b) * a` | remove | argument shape of `*` with a vector builder; same empty-vector fact as the axis constructor (SUP26) | none | none |
| Gauss–Jordan loop in `det`, `solveLin`, `adj`, `ker`, `rref` | `13-matrix.hpp:448-467,492-524,551-584,723-749,770-797` | one shared elimination | remove | body-level ×5 | — | — |
| `FastMatMul::addMatTo`, `subMatTo`; `getMod`, `getModInv` | `13-matrix.hpp:24,36,127,129` | `FastGaussian::addRow`, `subRow`; `T::mod()`; `Montgomery32(mod).inv` | remove | body-level second implementations | — | — |
| 8-lane REDC in `mulRow`, `elimRow` | `13-matrix.hpp:161-179,201-222` | `Montgomery32` `mul8`, `red8` | remove | second implementation of `Montgomery32` `mul8`, `red8`; a copy stays only with a recorded benchmark (ruling 4) | — | — |
| row 13: `matVec`, `vecMat`, `adjugate (singular rank n-1 case)` | row 13 | `*` with a vector builder; `adj` | remove (row only) | argument and result shape; another name | — | — |
| row 13: `solveReal`, `invReal`, `rankReal` | row 13 | the floating branches of the exact names | remove (row only) | another name for the floating instantiation of the same templated `solveLin`, `inv`, `rnk`; `Real` names a real-valued domain beside a non-real default | — | — |

## C09/C10 — 01-Core — bitmatrix, bitmatrixmini (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `BitMatrix(string, axis)` | `15-bitmatrix.hpp:31` | `BitMatrix(1, n, s)`, `BitMatrix(n, 1, s)` | remove (row only) | flag between shapes | none | none |
| dead `tmp`, `mul` in `pow` | `15-bitmatrix.hpp:270-292` | `operator*` | remove (row only) | unused second copy | none | none |
| elimination in `det`, `ref`, `rref`, `solveLin` | `15-bitmatrix.hpp:234-253,333-353,361-382,393-420` | one elimination | remove (row only) | body-level; C09 merges | — | — |
| `-=`, binary `-`, unary `-` | `15-bitmatrix.hpp:109,129,145,151` | `+=`, `+`, unary `+` | ask | equal over GF(2); generic ring code may need them | — | — |

## C13 — 01-Core — sparsematrix (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| Krylov prologue in `det`, `solveLin`, `pow` | `17-sparsematrix.hpp:132-166,183-204,228-249` | planned `minPoly (Wiedemann)` | remove (row only) | body-level; one implementation | — | — |
| row 17: `spmv`, `powVec` | row 17 | `operator*(vector)` (:50); `steadyState(a, v, k)` | remove (row only) | another name | — | — |
| `berlekampMassey` | `17-sparsematrix.hpp:74` | Poly `findLinearRecurrence` | ask | floating T is numerically unsound for Wiedemann; over exact fields it copies Poly `findLinearRecurrence`, kept only with a recorded reason (no `19-poly.hpp` include) | none | `17-sparsematrix.hpp:132-249` |
| row 17: `toCOO`, `toCSR` | row 17 | `entries`, triplet constructor | ask | conversions SciPy names (`tocoo`, `tocsr`, `tocsc`): kept as wrappers only if COO and CSC are distinct types | — | — |
| `steadyState` | `17-sparsematrix.hpp:276` | `pow(a, k, v)` | ask | the binding keep ("fixed-iteration power method") does not match the code: k plain products with no normalization; rename `powNaive` or fold into `pow` as a small-k branch? | none | none |

## ST11/ST25 — 07-Strings — string periodicity, multiple string, string reconstruction (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `wordRoot` | row 27 | `prefixBorders`, `prefixPeriods`, `prefixPeriod(pi, true)`, `prefixOccurrences(pi)` over `prefixFunction(s)` | ask | row 27 wrapper of `prefixPeriod(pi, true)` (wrapper clause) or the same function listed twice (`omissions.md`, 2026-11-08: keep only the owner)? | — | — |
| `borderOccurrenceCounts` | row 27 | `prefixBorders`, `prefixPeriods`, `prefixPeriod(pi, true)`, `prefixOccurrences(pi)` over `prefixFunction(s)` | ask | row 01 `prefixOccurrences(s, s)` gives the same result; the owner name would clash with the `(pi)` overload for `vector<int>` strings | — | — |
| `infeasible` | row 31 | `validPrefixFunction(pi, s)`, `zToPrefix` | remove (row only) | a result convention of row 31 (status), not an operation; it goes to the contracts | — | — |

## ST26 — 07-Strings — multidimensional matching (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `match2DCount` | row 32 | size of `match2D` | ask | a `Count` variant (name `match2DCount`) only if it counts without building the occurrence list; else it is `match2D(...).size()` and goes | — | — |

## MI07 — 06-Miscellaneous — bitset optimization, contestallocator, memoization (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `BitsetDP::shiftOr` | row 22 | Core `Bitset::combineShift<Op::Or>(dp, k)` | ask | kept as a `BitsetDP` member calling Core `combineShift<Op::Or>` (user decision 2026-11-10); `shiftOr` means bitap in Strings row 17, so it needs another name | — | — |

## GR01/GR02 — 04-Graphs — graph, traversal, toposort, dsu, shortest path, mst (verified; the row 10 item waits for its package)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `dagShortestPaths(g, sources, longest)` flag; `006-mst.hpp` `maximum` flags of `kruskal`, `primSparse`, `boruvka`; `eulerianTrail(g, start, lexicographic)` flag | rows 05, 06, 10 | `dagLongestPathsFrom`; `kruskalMaximum`, `primSparseMaximum`, `boruvkaMaximum`; `eulerianTrailSmallest` (named mirrors, ruling 3) | remove (user decision 2026-11-14) | a flag choosing between operations is a removable form; `dagLongestPaths` stays retired (SUP26 guard), `KruskalReconstruction` keeps its constructor parameter; GR01 applied row 03 (`topologicalSortSmallest`), GR02 rows 05 and 06; row 10 waits for the run owning it | the flag cases | callers of the flags |

## MI04/MI05/MI06 — 06-Miscellaneous — smalltolarge, hilbertorder, randomized algorithms, hash families, parallelbinarysearch, cdq (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `mergeSortedVectors` | rows 15, 44 | `std::merge`; row 44 | remove (row only) | one `std::merge` call; no source names it | — | — |

## DS12 — 02-Data Structures — range query offline (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `Mo::getHilOrd` | `023-range_query_offline.hpp:19` | Miscellaneous row 16 `hilbertIndex2D` | remove (row only) | second implementation once MI04/MI05/MI06 adds `hilbertIndex2D` (Changes); pinned body stays until DS12 rewrites Mo | none | `999-all.hpp` |

## MI24/MI25 — 06-Miscellaneous — state space search, game search (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `TranspositionSet` | row 35 | `HashSet` | remove (row only) | another name for `HashSet`; sources name only row 36 `TranspositionTable` | — | — |
| `minimax` beside `negamax` | row 36 | each other | ask | same results under zero-sum scores; `minimax` stays only if the row supports non-zero-sum evaluation | — | — |

## GR39/GR58/GR60/GR65 — 04-Graphs — graph decomposition, implicit graph, differenceconstraints, graph connectivity (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `complementShortestPath` | rows 45, 43, 44 | `stoerWagner`; `complementBfs`; `bellmanFord` after a builder | ask | weighted complement (edges cost a, non-edges b): separate operation; only a path from `complementBfs`: a narrowing in row 43 | — | — |

## MA14 — 05-Mathematics — optimization (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `convexHullTrickDp`, `liChaoDp` | row 27 | DS rows 21, 22 | ask | the "bridges" to DS rows 21 and 22 are a second include path (remove); CPALG names the CHT DP, so a DP driver dp_i = c_i + min_j(dp_j + b_j·a_i) calling `LineContainer`/`MonotoneCHT` would stay: one driver or two? | — | — |

## ST10 — 07-Strings — runs (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `tandemRepeats` | row 26 | one compact form | remove (row only) | another name for squares | — | — |
| `squares (all occurrences)`, `repetitionsCompressed` | row 26 | one compact form | remove (row only) | one result in two shapes: the row keeps one, `squaresAll`, returning the Main–Lorentz compressed groups | — | — |

## GE10/GE30/GE18 — 03-Geometry — circleunion, geometric median, spherical geometry (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `antipodal` | row 27 | `r * angleApprox` (3D), `-p` | remove (row only) | `-p` from another row; no source names it | — | — |

## MI28/MI29 — 06-Miscellaneous — scheduling, optimal merge (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `huffmanCost` | row 40 | `huffmanTree` cost | ask | a cheaper projection with no tree arrays (ruling 4) and a custom-combine overload with a larger domain; it stays only if a constant-factor gain is measured, else it folds into `huffmanTree` | — | — |
| `optimalMergePattern` | row 40 | `huffmanTree` (internal nodes in merge order) | remove (row only) | a result shape of `huffmanTree` in the same row | — | — |

## MI10 — 06-Miscellaneous — calendar time, encoding (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `julianDayNumber` | row 27 | `daysFromCivil(…) + 2440588` | remove (row only) | an index base (epoch + 2440588) of `daysFromCivil` | — | — |

## GE09/GE08 — 03-Geometry — manhattan geometry, geometricmst, voronoi (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `manhattanClosestPair` | rows 21, 22, 32 | the octant sweep; the largest `euclideanMst` edge; `primDense`; row 31 `Delaunay::adjacency` | remove (row only) | the least edge of `manhattanMstEdges` in the same row; no source names it | — | — |

## DS22/DS20/DS33/DS53 — 02-Data Structures — rangetree, kineticheap, persistentqueue, ordermaintenance (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `PersistentDeque` | row 47 | row 57 `FingerTree` | ask | no current source names a persistent deque (LC has only `persistent_queue`); a finger tree keeps it as a row 57 wrapper, Okasaki or Kaplan–Tarjan catenable deques as its own algorithm, if a source is recorded | — | — |

## DS40/DS41 — 02-Data Structures — linearrmq, commonintervaltree (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `strongIntervals` | row 55 | the tree's `nodes` | remove (row only) | projection | — | — |

## GE13 — 03-Geometry — halfspaceintersection3d (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `removeRedundant3` | row 38 | the intersection result | remove (row only) | a projection of the `HalfspaceResult3` faces; no source names it | — | — |

## GE15 — 03-Geometry — randomizedlp (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `lp2d`, `lp3d` | row 42 | `seidelLp` at d = 2, 3; row 14 `minimumEnclosingCircle` | remove (row only) | narrowings of `seidelLp` unless a measured specialization beats it (ruling 4); row 10 `chebyshevCenterLpApprox` calls `seidelLp` | — | — |

## GE40 — 03-Geometry — alphashape (moved to the backlog with row 50, SUP38, 2026-12-15)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `criticalAlphas` | row 50 | views of `alphaComplex2` | remove (row only) | the projected spectrum of `alphaComplex2` | — | — |

## GE41 — 03-Geometry — polyhedron boolean (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `bspBoolean` operation flag | row 51 | a fold of row 38 `clipPolyhedronByPlane`; an operation flag | remove (row only) | a flag choosing between operations; the named union, intersection and difference remain | — | — |

## GR41/GR48/GR49/GR71 — 04-Graphs — stnumbering, coloring exact, cycle enumeration, feedback set (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `minimumCostCycle` | rows 60, 68 | `chainDecomposition`; `weightedGirth`, `directedGirth` | ask | negative arc weights without a negative cycle: a larger domain, kept; otherwise another name for `weightedGirth`, `directedGirth` | — | — |

## GR43 — 04-Graphs — planarity (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `planarEmbedding` | row 62 | `isPlanar` returning row 29 `PlanarEmbedding` | remove (row only) | a result shape: `isPlanar` returns the row 29 `PlanarEmbedding` directly, as NetworkX `check_planarity` does | — | — |

## GR44 — 04-Graphs — fully dynamic connectivity (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `offlineFallback` | row 63 | row 26 `OfflineDynamicConnectivity` | remove (row only) | another name; row 26 owns it and no source names it | — | — |

## GR50/GR54 — 04-Graphs — tjoin, hamiltonian (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `minimumHamiltonianCycle` | row 73 | `travelingSalesman` (settle n ≤ 2) | ask | the recorded keep ("takes a graph; `travelingSalesman` takes a matrix") is an argument shape; it stays only for a larger domain (loops, parallel edges, cycles of length 1–2) | — | — |

## GR52 — 04-Graphs — dynamicmst (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `mstWeightChange` | row 71 | `dynamicMstOffline` | ask | independent single-change queries: a separate operation; cumulative changes: another name for `dynamicMstOffline` | — | — |

## MA19 — 05-Mathematics — fastfactorial, bernoulli (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `wilsonBlock` | row 37 | row 12 `factorialValuation`; `factorialBlockTable` | ask | undefined by any note or source: one entry of `factorialBlockTable` or `consecutiveProducts` (remove), or a distinct quantity (keep)? | — | — |
| `bernoulliNumber` | row 38 | row 14 `prefixSumOfPolynomial(x^k)`; `bernoulliTable` | remove (row only) | a single entry of `bernoulliTable` at the same cost, unless MA19 records a cheaper single-value algorithm | — | — |

## MA25 — 05-Mathematics — special functions (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| gamma, log-gamma, erf, erfc, beta, Bessel, Neumann, zeta, complete elliptic integrals | row 39 | `std::tgamma`, `lgamma`, `erf`, `erfc`, `beta`, `cyl_bessel_*`, `cyl_neumann`, `riemann_zeta`, `comp_ellint_1`, `comp_ellint_2` | ask | `std` is not a library context: keep only forms that differ (an `FnStatus` with an error estimate, another precision, complex or real-order domains)? | — | — |

## MA36/MA37 — 05-Mathematics — relaxed convolution, semiring convolution (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `shortProduct` | row 52 | `013-convolution.hpp` `truncatedConvolution` | remove (row only) | same result | — | — |

## MA45/MA50/MA51 — 05-Mathematics — tableau algorithms, convolution specialized, set power series (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `connectedComponentsBySubset` | row 66 | `SetPowerSeries::log` | remove (row only) | the row defines it so | — | — |
| `spsComposition` | row 66 | `024-transform_algorithms.hpp` `subsetConvolution`; `spsPolynomialComposite` | remove (row only) | the same task as `spsPolynomialComposite` (LC `composition_sps`), which keeps its name | — | — |

## MI12 — 06-Miscellaneous — probabilistic sketches, streaming algorithms (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `StreamReservoir` | row 46 | row 18 `reservoirSample` | remove (row only) | a second listing: row 18 owns the single-pass reservoir (Wikipedia), so it must be incremental; `Docs/00-notes.md` "adapts 18" changes with MI04/MI05/MI06 | — | — |

## MI31 — 06-Miscellaneous — alphabetic tree (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `alphabeticTreeWitness` | row 48 | the `garsiaWachs` tree | remove (row only) | projection | — | — |
| `alphabeticCodeLengths` | row 48 | leaf depths of that tree | remove (row only) | a projected field (leaf depths): the tree result carries depths, as row 40 `huffmanTree` does | — | — |

## ST13/ST37/ST16 — 07-Strings — dynamicaho, approximate matching, palindrome advanced (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `palindromicLength (per prefix)` | row 39 | `013-palindromictree.hpp:91` `palindromicLength()` | remove (row only) | existing operation | — | — |

## ST17/ST18/ST38/ST39 — 07-Strings — stringisomorphism, debruijn, zivlempel, linear string algorithms, combinatorial words (planned)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| `deBruijnCyclic` | row 41 | `deBruijnSequence` | remove (row only) | another name | — | — |
| `injectiveRenamingMatch` | row 40 | `parameterizedMatch` | remove (row only) | an injective renaming of the pattern alphabet into the window's is Baker's p-match: `parameterizedMatch` in the same row | — | — |

## GE05/GE27/GE44 — 03-Geometry — segment union, minimumenclosingcircle, convex polygon query, lattice geometry, fixed radius queries (in progress)

| Item | Location | Provided by | Decision | Reason | Tests to move | Dependents |
|---|---|---|---|---|---|---|
| three-point branches of `EnclosingCircle::center`, `radius2` | `014-minimumenclosingcircle.hpp:65-66,71-72` | `Triangle2(points[0], points[1], points[2]).circumcenter()`, `.circumradius2<InfInt>()` (row 09, GE23 2026-11-15) | remove | body-level second implementation: the same formulas, now public in row 09 | none | none |

## Open Questions

Every remaining `ask` above, with the fact the user decides. `/package` puts a package's `ask` rows to the user before changing anything (user decision 2026-11-10).

- **C09/C10** GF(2) `-=`, `-`, unary `-`: must `BitMatrix` offer the full ring operator set for generic code?
- **C07** `Matrix(vector<T>, bool axis)`: accept the empty-`v` shape change (0×0 against 1×0 or 0×1) and remove it, or keep it?
- **C13** `berlekampMassey`: is floating T a supported domain (recommended: no), and is the exact-field copy of Poly `findLinearRecurrence` kept with a recorded reason? `toCOO`, `toCSR`, `toCSC`: are COO and CSC distinct types? `steadyState`: rename it `powNaive` or fold it into `pow` as a small-k branch?
- **ST11/ST25** row 27 `wordRoot`: a wrapper of row 01 `prefixPeriod` (keep) or the same function listed twice (owner only)? `borderOccurrenceCounts`: a row 27 wrapper, or dropped in favour of row 01 `prefixOccurrences(s, s)`?
- **MI28/MI29** `huffmanCost`: is a constant-factor gain over `huffmanTree` measured (keep), or does it fold in?
- **MI07** `BitsetDP::shiftOr` stays (user decision 2026-11-10): which name other than bitap's `shiftOr`?
- **MI25** `minimax`: does row 36 support non-zero-sum evaluation?
- **GR39/GR58/GR60/GR65** `complementShortestPath`: a weighted complement problem, or a path from `complementBfs`?
- **MA14** the CHT "bridges": one DP driver, two (monotone and Li Chao), or none?
- **ST26** `match2DCount`: does it count without building the occurrence list (`match2DCount`), or is it `match2D(...).size()`?
- **DS22/DS20/DS33/DS53** `PersistentDeque`: which current source names it, and is it a `FingerTree` wrapper or its own algorithm?
- **GR41/GR48/GR49/GR71** `minimumCostCycle`: does it accept negative arcs without a negative cycle?
- **GR50/GR54** `minimumHamiltonianCycle`: does the graph form have a larger domain than `travelingSalesman`?
- **GR52** `mstWeightChange`: independent single-change queries or cumulative changes?
- **MA19** `wilsonBlock`: which quantity does it return?
- **MA25** the `std::` special functions: which forms differ enough to keep?
