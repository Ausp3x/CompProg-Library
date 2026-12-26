# Operation-Name Renames (SUP27)

## Overview

The library names its functions by fixed rules, so that the same word means the same thing in every folder. This sweep looked for older names that broke them and gave each a new one. Nearly all new names are in use now. The section Limits and Handoffs names the few that still wait. This document lists every old name with its new one, and the names that were kept on purpose. Read it when an old name in a note or a solution no longer exists. The rules themselves stand in [02-structure.md](../../02-structure.md) (Operation Names).

**Terms:**

- **Row:** a line in a folder's list, for one file with its operations.
- **Variant word:** a word such as `Offline` or `Weighted` that sets one form of an operation apart. It stands behind the name of the operation.
- **Mirror:** a Python function that offers the same operation as a C++ one, under the same name.
- **Call site:** a place in other code that uses a function.

## Contracts

### Scope

- **Subject:** evidence of the scoped renames that brought existing names in line with `02-structure.md` (Operation Names).
- **Decisions:** the user decisions of 2026-11-10 are in `10-decisions.md` (2026-11-10 SUP27 Operation Renames).
- **Inputs:** the brief's list, the SUP23 note (variant word first, `phiTrial`, `primitiveRoot`) and the SUP26 handoff (`Docs/00-duplicate-rereview.md`, Limits and Handoffs).
- **Own Scan:** every Operations cell of the `01`–`08` inventories, checked for a `get` prefix, a trailing `Real`, `Brute`, `Slow` or `Fast`, a variant word placed first, `Int`/`Arithmetic` suffixes and `Trial`. The scan script lived in the session scratchpad.
- **Per Rename:** each one updated, together:
  - the row and the code;
  - the testers and benchmarks;
  - the call sites;
  - the folder notes and source ledgers;
  - the evidence documents, with a `Legacy Mapping` entry and a `Renamed aliases (SUP27, …)` line so that `grab --find` still reaches the row by its old name;
  - the pending `23-Sweep Ledgers/duplicates.md` rows;
  - the notes of open packages.
- **Not Touched:** no judge source, notebook selection or `08-Python` module used a renamed name. History lines and lines that cite `OLD` names keep the name they record.

### Kept Names

- **Trial Division:** `phiTrial`, `isPrimeTrial`, `factorizeTrial`, Python `divisorsTrial`: `Trial` is the short name of trial division (user decision 2026-11-10).
- **Catalog Phrases:** these stay (user decision 2026-11-10):
  - the leading-word forms `sparseSuffixArray`, `exactCover`, `onlineOfflineDp`, `offlineSweep`, `offlineFallback`, `naiveSearch`, `sortedPairSum`;
  - `maximumWeightMatching`, `maximumWeightedAntichain` and `maximumWeightedIndependentSet`, each the catalog's maximum-weight problem name;
  - the `weighted…` names `weightedIntervalSchedule`, `weightedMatroidIntersection`, `weightedAncestor(s)`, `weightedEditDistance`, `weightedGirth`, `weightedReservoirSample`, `weightedIncreasingSubsequence`, and the later Miscellaneous row 68 `weightedMajority` (the weighted majority algorithm);
  - types such as `OfflineDynamicConnectivity`. The rule names operations.
- **Counts and Quantifiers:** `count…` and `all…` task names (`countTriangles`, `allTopologicalSorts`, `allProd`): the verb or quantifier is part of the task's name, not a variant suffix.
- **Legacy Names:** `getManhattanMSTEdges`, `getDis`: these names appear only in `legacy:` cells and legacy mappings, never as operations.
- **Real Domains:** `bestRationalApproximationReal`, `minConvexSumUnderLinearConstraintReal`, `isReal`, Python `randReal`: they take a real-valued domain, which `Real` names.
- **Integer Exponents:** Mathematics row 63 `bigPowInt` and `DoubleDouble::powInt`: `Int` names the integer exponent; the real-exponent `bigPow` is in the backlog.
- **Paths of a Matching:** Graphs `pathWeightedMatching`, `pathWeightedMatchingInRange`: no unweighted `pathMatching` exists, so `Weighted` is part of the task's name.
- **Algorithm First:** names that put an algorithm or structure first and are established as they stand, such as `bidirectionalDijkstra`, `lagrangeInterpolate`, `chienSearch` and `eytzingerSearch`.
- **`isSquareFree`:** Strings `isSquareFree`: the same meaning as Mathematics `isSquarefree` on another argument type.

## Results

### Which Names Changed in Code? (2026-11-10)

| Old | New | Headers (call sites) |
|---|---|---|
| `getSize` | `size` | DS 01, 09, 10, 29, 65 (Graphs 27; `13-grab_tester.py`); DS row 52 planned |
| `getLCA` | `lca` | Graphs 07 (`LCA`, `EulerLCA`; `SparseTableLCA` planned), 15 (14, 27) |
| `getKthAncestor` | `kthAncestor` (merged) | Graphs 07; the `int` overload only clamped negative `k`, so the two names could not coexist. Negative `k` now asserts. The user decided this on 2026-11-10, overriding the GR03/GR26 keep in `duplicates.md` |
| `offlineLCA` | `lcaOffline` | Graphs 07 |
| `weightedDistance` | `distanceWeighted` | Graphs 07 (27) |
| `getEdge` | `edge` | Graphs 19, 20 (21, 30) |
| `weightedClustering`, `weightedDirectedClustering` | `localClusteringWeighted`, `directedClusteringWeighted` | Graphs 35 |
| `LinearSieve::getLpf`, `getNumDiv`, `getSumDiv`, `getPhi`, `getMu` | `lpfTable`, `divisorCountTable`, `divisorSumTable`, `phiTable`, `mobiusTable` | Math 04 (20). The builders fill the fields `lpf`, `num_div`, `phi`, …, so a bare `phi` would clash with its field; `Table` is the vocabulary word |
| `LinearSieve::getPrimeFac`, `getAllFac` | `factorize`, `divisors` | Math 04, Mathematics row 07's words |
| `SegmentedSieve::getPrimeFac`, `getNumDiv`, `getSumDiv`, `getPhi`, `getMu`, `getTables` | `factorize`, `divisorCountTable`, `divisorSumTable`, `phiTable`, `mobiusTable`, `tables` | Math 06 |
| `solveLinearReal`, `matrixRankReal`, `determinantReal` | `solveLinearApprox`, `matrixRankApprox`, `determinantApprox` | Math 16 |
| `FastConv::fctGcdSlow`, `fctLcmSlow` | `fctGcdSimple`, `fctLcmSimple` | Math 24 (lighter harmonic loops) |
| `latticeInDiskFast` | `latticeInDiskHull` | Geometry 19 (convex-curve hull) |
| `offlineRangeCount` | `rangeCountOffline` | Misc 10 |
| `fpsSparseInverse`, `fpsSparseLog`, `fpsSparseExp`, `fpsSparsePow`, `fpsSparseSqrt` | `fpsInverseSparse`, `fpsLogSparse`, `fpsExpSparse`, `fpsPowSparse`, `fpsSqrtSparse` | Math 14 (found by the review) |

### Which Names Changed in Rows Only? (2026-11-10)

- **Geometry:**
  - `reportIntersectionsBrute` → `reportIntersectionsNaive`;
  - `triangulateSimple` → `triangulatePolygon`;
  - `euclideanMstDense` → `euclideanMstQuadratic`;
  - `frechetMatching` → `continuousFrechetWitness`;
  - `offlinePointLocation` → `pointLocationOffline`;
  - the four Geometry 60 names → `rectangleCountOfflineWordRam`, `boxCountOfflineWordRam`, `pointLocationOfflineWordRam`, `nearestNeighbourOfflineWordRam`;
  - `weightedMinimumEnclosingCircle` → `minimumEnclosingCircleWeighted`;
  - `weightedAlphaShape2`/`3` → `alphaShape2Weighted`/`alphaShape3Weighted`;
  - `weightedVoronoiLocate` → `voronoiLocateWeighted`;
  - `weightedGeometricMedianApprox` → `geometricMedianWeightedApprox`;
  - `weightedStraightSkeleton` → `straightSkeletonWeighted`;
  - row 36: `orient2dInt` and `incircleInt` became the `lll` overloads of `orient2d` and `sideOfOrientedCircle`, and the predicate `incircle` became `sideOfOrientedCircle`.
- **Graphs:**
  - Row 64: `weightedBlossomSparse` merged into `maximumWeightMatching`, which is the same heap-driven algorithm;
  - `weightedBlossomDense` → `maximumWeightMatchingDense`;
  - `gabowWeightedMatching` → `maximumWeightMatchingGabow`;
  - `globalMinCutFromExtremeSets` → `globalMinCutExtremeSets`;
  - `offlineDagReachability` → `dagReachabilityOffline`;
  - `denseBfs`, `denseScc` → `bfsDense`, `sccDense`;
  - `offlineDynamicMst` → `dynamicMstOffline`;
  - `exactColoring` → `chromaticNumberWitness`, because `Exact` means a big-integer result elsewhere;
  - `weightedAverageClustering` → `averageClusteringWeighted`.
- **Mathematics:**
  - `interpolateFast` → `interpolate`, the subproduct-tree default beside `lagrangeInterpolate`, as Core `Poly::interpolate`;
  - `gaussCircleFast` → `gaussCircleCountHull`, beside row 34 `gaussCircleCount`;
  - `composedSumArithmetic`, `composedProductArithmetic` → `composedSumExact`, `composedProductExact`;
  - `onlineFpsInverse`, `Exp`, `Log`, `Pow`, `Division`, `Square`, `Sqrt` → `fpsInverseOnline`, `fpsExpOnline`, `fpsLogOnline`, `fpsPowOnline`, `fpsDivOnline`, `fpsSquareOnline`, `fpsSqrtOnline`;
  - row 29 (`/finish SUP27`): `polyRootsComplex` → `polyRootsApprox` (Aberth, all complex roots; floating result) and `polyRootsReal` → `realRootsApproxSimple` (the lighter KACTL derivative recursion beside `realRootsApprox`).
- **Miscellaneous:** `offlineRangeSum` → `rangeSumOffline`; `offlineSetIntersection` → `setIntersectionOffline`; row 06 `approxInverseSqrt` → `inverseSqrtApprox` (2026-12-22; SUP38 added the planned name on 2026-12-15), with its backlog row and MI02's follow-up.
- **Strings:**
  - `count2D` → `match2DCount`;
  - `squares (all occurrences)` → `squaresAll`;
  - the Eulerian `deBruijnSequence` → `deBruijnSequenceEulerian`;
  - row 27 `primitiveRoot` → `wordRoot`.
- **Since Moved:** SUP38 (restructure R3, 2026-12-15) moved seven of these planned names to the [backlog](../backlog.md), which keeps the new spelling: Geometry `boxCountOfflineWordRam`, `continuousFrechetWitness`, `alphaShape2Weighted`, `alphaShape3Weighted`, `voronoiLocateWeighted` and `straightSkeletonWeighted`, and Graphs `averageClusteringWeighted`.

### Which Python Names Changed? (2026-11-10)

- **Rule:** the `04-python.md` mirror rule (user decision 2026-11-10) governs these; all 61 rows were audited against the C++ inventories, and every row is planned.
- **Table:** the table records SUP27's renames; the 2026-11-22 `/tidy` renamed and merged further modules (user decision 2026-11-22), listed after the table; `08-Python/00-index.md` holds the current names.

| Module | Renames |
|---|---|
| `_01` | `readStr` → `readToken`; `flushOut` → `flush`; `tell` → `writeLine`; `finish` → `answer` |
| `_02` | `binarySearchInt` → `binSearch`; `binarySearchReal` → `binSearchRealBracket`; `ternaryMinInt` → `ternSearch`; `ternaryMinReal` → `ternSearchRealBracket`; `goldenSection` → `goldenSearchRealBracket`; `argminUnimodal` → `fibSearch` |
| `_03` | `phiSieve` → `phiTable`; `mobiusSieve` → `mobiusTable`; `divisorCountSieve` → `divisorCountTable`; `divisorSumSieve` → `divisorSumTable`; `multiplicativeSieve` → `multiplicativeTable`; `extgcd` → `extendedGcd`; `iroot` → `ikthRoot`; `isSquare` → `isPerfectSquare`; `phiOne` → `phiTrial`; `modInv` → `inverseXgcd`; `spfSieve` → `spfTable` |
| `_04` | `fact` → `factorial`; `invFact` → `inverseFactorial`; `fibPair` → `fibonacciPair`; `bracketNext` → `nextBalanced`; `bracketRank` → `rankBalanced`; `bracketUnrank` → `unrankBalanced`; `C` → `combiNR`; `P` → `permuNR`; `H` → `combiWR`; `catalanNumber` → `catalanExact`; `derangements` → `derangementTable`; `Comb` → `PrimeCombinatorics`; `ballot` → `ballotExact` |
| `_05` | `kadane` → `maximumSubarray`; `kadaneCircular` → `circularMaximumSubarray`; `lisCount` → `countLongestIncreasingSubsequences`; `inversions` → `inversionCount`; `prevLess` → `previousSmaller`; `nextLess` → `nextSmaller`; `prevGreater` → `previousGreater`; `slidingMin` → `slidingMinimum`; `slidingMax` → `slidingMaximum`; `Swag` → `SWAGQueue`; `DequeSwag` → `SWAGDeque`; `majority` → `majorityElement`; `lisLength` → `longestIncreasingSubsequenceLength`; `twoPointersWindow` → `monotoneWindowEnds`; `prefix2d, rangeSum2d` → `PrefixSum2D: prefixSum, sum`; `difference2d` → `DifferenceArray2D: add, values`; `prefixSums` → `PrefixSum: prefixSum, sum`; `differenceArray` → `DifferenceArray: add, values`; `lisWitness, lisNonStrict` → `longestIncreasingSubsequence (strict/non-strict, witness)` |
| `_06` | `find` → `findSet`; `unite` → `uniteSets`; `same` → `isSameSet` |
| `_07` | `prefix` → `prefixSum`; `RangeFenwick` → `FenwickRangeAdd` |
| `_09` | `bfs01` → `zeroOneBfs`; `dfsIter` → `dfs`; `components` → `connectedComponents`; `topoSort` → `topologicalSort`; `dijkstraPath` → `dijkstraWitness`; `condensation` → `condensationDag`; `bfsDist` → `bfsShortestPaths`; `oddCycle` → `bipartiteCheck`; `prim` → `primSparse`; `scc` → `tarjanScc` |
| `_10` | `kmpFind` → `kmpOccurrences`; `periodOf` → `prefixPeriod`; `zFind` → `zOccurrences`; `RollingHash` → `StringHash`; `combine` → `concat`; `kmpCount` → `countOccurrences`; `borders` → `prefixBorders` |
| `_11` | `distSq` → `dist2`; `perimeter` → `polygonPerimeter`; `pointInPolygon` → `polygonContains`; `latticePointsOnSegment` → `latticeOnSegment`; `pickInterior` → `latticeInterior`; `rotate90` → `perp`; `polygonArea2` → `signedArea2` |
| `_12` | `coinChangeMin` → `minimumCoins`; `lcsLength` → `lcs`; `lcsWitnessLowMemory` → `hirschbergLcs`; `editDistance` → `levenshtein`; `editDistanceAlignment` → `levenshteinWitness`; `subsetSumReachable` → `knapsackFeasible` |
| `_13` | `BlockRmq: prod` → `LinearRMQ: query (leftmost argmin)` |
| `_14` | `isSquareFree` → `isSquarefree`; `countPrimes` → `primeCount` |
| `_15` | `Dinic` → `MaxFlow` (`flow (Dinic)`); `projectSelection` (class) → `maximumWeightClosure` (function, as C++); `BoundedFlow: addEdge, feasible, flow, edges` → `feasibleFlow (lower bounds)`, `maxFlowWithLowerBounds` (Graphs row 30 functions) |
| `_16` | `minVertexCover` → `konigVertexCover`; `hopcroftKarp, kuhn, minVertexCover, maxIndependentSetBipartite` → `BipartiteMatching: hopcroftKarp, kuhn, konigVertexCover, maximumIndependentSet`; `blossomMatching` → `edmondsBlossom` |
| `_17` | `LcaBinaryLift` → `LCA`; `dist` → `distance`; `LcaEuler` → `EulerLCA`; `Hld` → `HLD`; `diameter` → `treeDiameter`; `centroid` → `treeCentroid`; `treeIsomorphismClasses` → `rootedTreeClassification`; `pathRanges` → `processPath`; `kthOnPath` → `jump`; `center` → `treeEccentricities` |
| `_18` | `RollbackDsu` → `RollbackDSU`; `WeightedDsu` → `WeightedDSU`; `ParityDsu` → `ParityDSU`; `find` → `findSet`; `unite` → `uniteSets`; `same` → `isSameSet`; `offlineDynamicConnectivity` → `OfflineDynamicConnectivity: addEdge, insertEdge, eraseEdge, query, run`; `ParityDSU` drops `findSet`, `isSameSet` (not in C++) |
| `_19` | `PersistentCountTree` → `PersistentValueTree`; `kth` → `rangeKth`; `versions` → `versionCount` |
| `_20` | `convolve` → `convolution`; `convolveNtt` → `convolutionNtt`; `convolveMod` → `convolutionArbitraryMod`; `convolveFft` → `convolutionFft`; `polyInv` → `fpsInverse`; `polyLog` → `fpsLog`; `polyExp` → `fpsExp`; `polyPow` → `fpsPow`; `polySqrt` → `fpsSqrt`; `multipointEval` → `multipointEvaluate`; `convolveInt` → `convolutionExact`; `lagrangeAtPoint` → `lagrangeEvaluate` |
| `_21` | `matMul` → `matrixProduct`; `matPow` → `matrixPower`; `matIdentity` → `identityMatrix`; `matMulMod` → `matrixProductMod`; `matPowMod` → `matrixPowerMod`; `rankMod` → `matrixRankMod`; `detMod` → `determinantMod`; `solveMod` → `solveLinearMod`; `solveFraction` → `solveLinearExact`; `inverseFraction` → `inverseExact`; `solveFloat` → `solveLinearApprox`; `gaussMod` → `rrefMod`; `gaussFraction` → `rrefExact`; `detFraction` → `determinantExact`; `rankF2, detF2, solveF2, inverseF2, nullspaceF2` → `BitMatrix (GF(2)): rnk, det, solveLin, inv, ker` |
| `_22` | `lowbit` → `lowBit`; `nextSamePopcount` → `nextCombination`; `subsetSumBitset` → `bitsetSubsetSum`; `lcsBitset` → `bitsetLcs`; `intersect` → `intersection`; `submasks` → `forEachSubmask`; `supermasks` → `forEachSupermask`; `witness` → `represent` |
| `_23` | `maxXor` → `xorMax`; `minXor` → `xorMin`; `xorAll` → `applyXor`; `Trie.contains` → `search`; `Trie.enumerate` → `forEach` |
| `_24` | `addPattern` → `add`; `next` → `step`; `findAll` → `forEachMatch`; `countOccurrences` → `countPatterns`; `terminalCounts` → `stateCounts` |
| `_25` | `lcp` → `lce`; `countOccurrences` → `occurrenceCount`; `SuffixArrayIndex` → `SuffixArray`; `find` → `patternRange`; `endposSizes` → `endposSize`; `numberOfSubstrings` dropped for `SuffixAutomaton.distinctSubstrings`; `SuffixAutomaton.contains` → `isSubstring`; `longestRepeatedSubstring` → `longestRepeated` |
| `_26` | `offlineLcaTarjan` → `lcaOffline`; `offlineRangeDistinct` → `staticRangeCountDistinct`; `offlineRangeInversions` → `staticRangeInversions`; `offlineRectangleSum` → `rectangleSumOffline`; `cdqDominanceCount` → `dominanceCount3D`; `moQueries` → `Mo: addQuery, solve`; `moWithUpdates` → `MoUpdates: addQuery, addUpdate, solve`; `moOnTree` → `TreeMo: addPathQuery, addUpdate, solve` |
| `_30` | `divideAndConquerDp` → `divideConquerDp`; `boundedKnapsackMonotone` → `boundedKnapsackMonotoneQueue`; `alienTrick` → `aliensTrick`; `minPlusConvolutionConvex` → `minPlusConvolutionConvexConvex`; `addLeft` → `addAMinusX`; `addRight` → `addXMinusA` |
| `_31` | `WordSet` → `FastSet` |
| `_32` | `ConvexHullTrick, ConvexHullTrickBinary (add)` → `MonotoneCHT (addLine, query, queryMonotone)`; `LiChao, LiChaoDynamic` → `LiChaoTree` |
| `_33` | `setTrue` → `setValue`; `assignment` → `answer` |
| `_35` | `eulerTrailDirected, eulerTrailUndirected, eulerCircuitDirected, eulerCircuitUndirected, hasEulerTrail` → `eulerianTrail (directed, undirected; circuit when one exists)` |
| `_36` | `negativeCycleWitness` → `findNegativeCycle` |
| `_37` | `minCostAssignment` → `linearSumAssignment` |
| `_38` | `bsgs, exBsgs` → `discreteLogEx`; `discreteRoot` → `kthRootModPrime`; `linearDiophantine` → `solveDioEq`; `linearCongruence` → `solveModEq`; `minOfModLinear` → `minOfModOfLinear`; `duSieve` → `dujiaoSieve`; `lucas` → `binomialLucas`; `powerTower` → `powerTowerMod`; `binomialPrimePower` → `BinomialPrimePower: ctor, operator(), unitFactorial`; `binomialAnyMod` → `BinomialCompositeMod: operator()`; `sqrtMod` → `sqrtModPrimeCipolla` (its Tonelli–Shanks qualifier dropped: the C++ row has Cipolla only); `crtGeneral` folded into `crt` (noncoprime moduli) |
| `_39` | `zetaSubset` → `subsetZeta`; `mobiusSubset` → `subsetMobius`; `zetaSuperset` → `supersetZeta`; `mobiusSuperset` → `supersetMobius`; `convolveOr` → `orConvolution`; `convolveAnd` → `andConvolution`; `convolveXor` → `xorConvolution`; `convolveGcd` → `gcdConvolution`; `convolveLcm` → `lcmConvolution`; `gcdTransform` → `multipleZeta`; `gcdInverse` → `multipleMobius`; `lcmTransform` → `divisorZeta`; `lcmInverse` → `divisorMobius` |
| `_40` | `bfsStates` → `implicitBfs`; `meetInTheMiddleSubsetSum` → `subsetSumMitm`; `meetInTheMiddleEnumerate` → `splitEnumerate` |
| `_41` | `angle` → `angleApprox`; `rotate` → `rotateApprox`; `project` → `projectLineApprox`; `reflect` → `reflectLineApprox`; `distPointLine` → `lineDistanceApprox`; `distPointSegment` → `pointSegmentDistanceApprox`; `lineIntersectionF` → `lineIntersectionApprox`; `circleLineIntersection` → `circleLineIntersectionApprox`; `circleCircleIntersection` → `circleIntersectionApprox`; `minimumEnclosingCircle` → `minimumEnclosingCircleApprox`; `addF` → `addApprox`; `subF` → `subApprox`; `scaleF` → `scaleApprox`; `circleTangents` → `commonTangentsApprox` (two circles; `pointTangentsApprox` is outside the subset); `incenter` → `incircleApprox`; `circleFrom3, circumcenter` → `circumcircleApprox` |
| `_42` | `kthSuccessor` → `jump`; `tailLength` → `depth`; `entryPoint` → `entry` |
| `_43` | `tspBitmask` → `travelingSalesman`; `hamiltonianPathCount` → `countHamiltonianPaths`; `dominoTiling` → `brokenProfileTiling`; `optimalBst` → `optimalBinarySearchTree`; `digitDp, digitDpRange` → `DigitDP: count (closed interval, base)`; `profileDp` → `brokenProfileDP` |
| `_44` | `anySegmentsIntersect` → `anyIntersection`; `segmentIntersectionsSweep` → `reportIntersections`; `intersectionPointsExact` → `intersectionPoints` |
| `_45` | `RankSelect` → `SuccinctBitVector` |
| `_47` | `linearRecurrenceKth` → `nthTermLinearRecurrence`; `linearRecurrenceKthKitamasa` → `kitamasa`; `rationalSeriesCoefficient` → `bostanMori`; `linearRecurrenceTerms` → `consecutiveTerms` |
| `_48` | `burnside` → `burnsideCount`; `cycleIndexCyclic, cycleIndexDihedral` → `polyaCycleIndex (cyclic, dihedral)`; `evaluateCycleIndex` → `polyaEnumeration`; `polyaNecklace` → `necklaceCount`; `polyaBracelet` → `braceletCount` |
| `_49` | `solutions` → `forEachSolution` |
| `_50` | `add` → `insert`; `simpson` → `simpsonFixed`; `adaptiveSimpson` → `simpsonAdaptive` |
| `_52` | `RemovableHeap` → `ErasableHeap`; `remove` → `erase`; `DoubleEndedHeap` → `DoubleEndedPriorityQueue`; `decrease` → `decreaseKey`; `KeyHeap` → `BinaryHeap` |
| `_53` | `Eertree` → `PalindromicTree`; `add` → `append`; `occurrences` → `occurrenceCounts` |
| `_54` | `deBruijn` → `deBruijnSequence`; `lyndonFactorization` → `duval` |
| `_55` | `halfPlaneIntersection` → `halfplaneIntersection`; `convexCut` → `polygonCutApprox` |
| `_56` | `prevValue` → `maxLeq`; `nextValue` → `minGeq`; `BitVector` dropped: C++ row 32 keeps it internal and `_45` `SuccinctBitVector` is the public type; `rangeFreq` dropped for `countRange` |
| `_57` | `bestRationalApprox` → `bestRationalApproximation` |
| `_58` | `retrogradeSolve` → `retrogradeAnalysis`; `nimGame` → `nimWin` |
| `_59` | `maxClique` → `maximumClique`; `maxIndependentSet` → `maximumIndependentSet`; `maximalCliques` → `bronKerbosch` |
| `_60` | `pointUpdate` → `set`; `rangeApply` → `apply` |
| `_61` | `rangeApply` → `apply`; `intervals` → `enumerate` |

### Which Python Names Changed Later? (2026-11-22)

The 2026-11-22 `/tidy` changed these Python rows further, old name to new (removals in `08-Python/Docs/00-notes.md`, Names):

- **Merged Module:** `_28_io_advanced.py` merged into `001-io.py` under the `01-Core/23-fastio.hpp` names: `nextInt`, `nextToken`, `nextLine` became `readInt`, `readToken`, `readLine`; `read` replaces `readAll`, `readInts`, `nextInts`, `readTokens`, `readMatrix` and `readGraphEdges`; `writeValue` replaces `writeInts` and `writeAll`.
- **C++ Names:** renamed to the C++ name:
  - `DSU.roots` to `leaders`;
  - `SortedList` `add`, `remove`, `discard`, `pop`, `bisectLeft`, `bisectRight`, `ge`, `gt`, `le`, `min`, `max`, `len` to `insert`, `erase` (all equivalents), `eraseOne`, `eraseKth`, `rank`, `upperRank`, `lowerBound`, `upperBound`, `prev`, `front`, `back`, `size`;
  - `sieve` and `primeList` to `SieveOfErath`;
  - `linearSieve` and `spfTable` to `LinearSieve`;
  - `segmentedSieve` to `SegmentedSieve`;
  - `onSegment` to `contains`;
  - `segmentsIntersect` to `intersect`;
  - `sortByAngle` to `argumentSort`;
  - `pointInConvex` to `ConvexPolygonQuery.contains`;
  - `gridPathCount` to `gridPaths`;
  - `eulerTour` to `EulerTour`;
  - `virtualTree` to `VirtualTree`;
  - `reroot` to `Rerooting`;
  - `Doubling` to `FunctionalGraphFold`;
  - `intervalDp` and `reconstruct` to `IntervalDP.solve` and `restore`;
  - `convexDiameter` to `ConvexCalipers.diameter`;
  - `directedMst` to `DirectedMst.arborescence`;
  - `rangeMode` to `RangeMode`;
  - `Dpll` to `SatSolver`.
- **Split Modules:** `049-sat.py` and `050-approximation.py` split along their C++ rows: `DancingLinks` moved to `062-exactcover.py` (06/25) and the sketches to `063-probabilistic_sketches.py` (06/45).

### What Did the Recheck Rename? (2026-12-22)

Planned names whose variant or algorithm word stood first, or that used a vocabulary word in another sense, with their plan notes, folder notes, source ledgers and scope ledgers:

- Data Structures row 59: `staticRangeWeightedLIS` → `staticRangeLISWeighted`;
- Graphs row 56: `howardMinimumMeanCycle` → `minimumMeanCycleHoward`;
- Mathematics row 12: `partitionsExactPartsTable`, `distinctPartsExactPartsTable` → `partitionsKPartsTable`, `partitionsDistinctKPartsTable`, because `Exact` means a big-integer or rational result;
- row 31: `lmoPrimeCount`, `delegliseRivatPrimeCount`, `gourdonPrimeCount` → `primeCountLmo`, `primeCountDelegliseRivat`, `primeCountGourdon`;
- row 44: `wiedemannDeterminant`, `wiedemannSolve`, `wiedemannMinPoly` → `determinantWiedemann`, `solveLinearWiedemann`, `minimalPolynomialWiedemann`;
- row 71: `schoofPointCount`, `seaPointCount` → `pointCountSchoof`, `pointCountSea`;
- row 65: `divisionFreeXorConvolution` → `xorConvolutionDivisionFree`;
- Miscellaneous row 06: `approxInverseSqrt` → `inverseSqrtApprox` (Which Names Changed in Rows Only?).

## Feature-to-Test Map

The sweep has no tester of its own. The testers of the renamed headers ran, as Commands and Results lists.

## Commands and Results

| Run | Result |
|---|---|
| `01-run.py --mode quick` (2026-11-11, after the `/finish` fixes) | PASS, 186 suites |
| The 23 affected testers in `96-Local Testing`, `--mode full --seed 1`, on `g++` (2026-11-10) | passed |
| The same 23 with `CXX=g++-14` (2026-11-10) | passed |
| The same 23, `--mode stress --seed 7` (2026-11-10) | passed |
| `014-polynomial_algorithms_tester.py`, full on `g++` and `g++-14`, and stress (2026-11-10, after the review's `fpsSparse…` renames) | passed |
| `007-lca_tester.py`, quick (2026-11-10, after the brace fix) | passed |
| `05-extraction.py ops --filter <header>` (2026-11-10) | passed for each of the 21 changed headers and Math 14 |
| `05-extraction.py testers --filter <tester>` (2026-11-10) | passed for each of the 19 changed C++ testers and Math 14's |
| `03-consistency.py` (2026-11-10) | no errors; the `primitiveRoot` entry left `name_collisions`, and the four others remain |
| `14-search_tester.py --mode quick` (2026-11-11, `/finish SUP27`) | passed |
| `03-consistency.py` (2026-12-22, limits recheck) | no errors, 5 name collisions before and after |
| `14-search_tester.py --mode quick` (2026-12-22, limits recheck) | FAIL on the `oi` floor alone, below; every other test passed |

- **The 23 Testers:**
  - DS 01, 09, 10, 29, 65;
  - Graphs 04, 07, 14, 15, 19, 20, 21, 26, 27, 30, 35;
  - Math 04, 06, 16, 20, 24;
  - Geometry 19;
  - Misc 10.
- **Search Corpus:** alias lines in Graphs 021, Data Structures 022, Mathematics 001 and Strings 019 hold the `simple` floor without changing weights. On 2026-11-11 `py` stood at 1.000 / 0.811 against floors 0.94 / 0.78, and `simple` at 1.000 / 0.917.
- **`oi` Floor:** recall@5 was 243 of 301, 0.807 against 0.81, as on `master` at 4fd9334 with the same 243 hits (follow-up on SUP24).
- **Python Audit:** on 2026-11-10 all 61 Python rows were compared with the C++ inventories, giving 186 renames, 82 ambiguous items settled by the mirror rule and 36 owner removals, and every proposed name not in a C++ row was checked as a vocabulary-built variant (`10-decisions.md`, 2026-11-10 SUP27 Operation Renames).
- **Name Check:** `03-consistency.py` rejects a Python type in two modules, as `02-structure.md` (Operation Names) states, and reports no errors.
- **Renames Rechecked:** on 2026-12-22 a script compared every rename above with the `01`–`07` headers and the `01`–`08` inventories: no old name is left, and each new name is in its row, the backlog or the 2026-11-22 `/tidy` list.
- **Fresh Scan:** on 2026-12-22 a fresh scan for the patterns of Scope, and one for operations with a word put before another operation's name, gave the renames dated 2026-12-22; the matches left are under Limits and Handoffs or Kept Names, or use the word as part of a task or type (`simplePermutation`, `addArithmetic`, `readInt`, `InfInt`).

```bash
python3 '96-Local Testing/01-run.py' --mode quick
python3 '96-Local Testing/05-extraction.py' ops --filter <header>
python3 '96-Local Testing/05-extraction.py' testers --filter <tester>
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/00-Tools/14-search_tester.py' --mode quick
```

## Limits and Handoffs

- **Core Full Renames:** `InfInt::getBaseId`, `InfInt::divModSlow` and `Poly::sparseMul` keep their old names, since Core full renames need Fable: follow-up on C20.
- **`InfIntMini::getBaseId`:** `InfIntMini::getBaseId` keeps its old name until it is renamed with the full type's: follow-up on C18.
- **`sparseGauss`:** the planned `sparseGauss` of Core row 17 puts the variant word first: follow-up on C13.
- **Row 07:** `rref<1>` stands beside `BitMatrix::ref`, and the row-only `invReal`, `rankReal` and `solveReal` are still to be removed: follow-up on C07.
- **`Mo::getHilOrd`:** `Mo::getHilOrd` leaves Data Structures row 23 with its owner (`duplicates.md`, Recorded Decisions): follow-up on DS12.
- **`gallopingIntersection`:** the planned `gallopingIntersection` of Miscellaneous row 15 repeats row 08's `intersectSortedGalloping`: follow-up on MI04.
- **Graphs Row 13:** Graphs row 13 `dialDijkstra` and `radixHeapDijkstra` put the algorithm word first; a header that changes is converted whole and gets its Lite forms, seven here, which its open package does: follow-up on GR04.

## History

- 2026-11-10: SUP27 renames, 5 user decisions, independent review with 10 findings, all fixed; quick, full, g++-14 full, stress, and extraction passed for the affected headers.
- 2026-11-10: /finish SUP27: Mathematics row 29 renamed, all 61 Python rows mirrored to C++ (4 user decisions), search-corpus floor restored by aliases.
- 2026-11-11: /finish SUP27 review, 10 findings fixed; Python type uniqueness check added; search floors pass.
- 2026-11-11: /finish SUP27 step 5 review, 8 findings fixed.
- 2026-12-22: follow-up 1 (Limits recheck): the Core handoffs, until then plan notes, filed as follow-ups on C07, C13, C18 and C20, with new ones on DS12, GR04 and MI04; every recorded rename rechecked against the tree; 14 later or missed planned names renamed; independent review, 9 findings fixed or handed over.
- 2026-12-26: written in the shape of Other Documents (SUP53).
