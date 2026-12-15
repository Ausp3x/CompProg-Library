# 08 Python — Inventory

Scope: a deliberate PyPy-first subset of folders `01`–`07`, plus the PyPy performance idioms a Python contestant needs (`04-python.md`). No module is an automatic port of a C++ header. Native `int` and `Fraction` replace the Core numeric types, and the standard library (`heapq`, `bisect`, `itertools`, `math`, `functools`, `random`) counts as existing operations, so no row re-wraps it. A row exists only where a PyPy contestant plausibly runs it inside judge limits; SIMD kernels, whole algorithm families and research string and geometry indexes stay in the C++ folders. Contracts, ownership and omissions are in [00-notes.md](Docs/00-notes.md), sources in [00-sources.md](Docs/00-sources.md).

## Contest Utilities

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_000_template.py` | Basic | INF; main (test-case driver calling solve) | planned; PYRIVAL, PYPY |
| `_051_pypy_idioms.py` | Basic | bootstrap (generator trampoline); packPair; unpackPair; shieldKey; ShieldedDict; ShieldedSet; modMul64; bucketSort; ordersort; ordersortLong; multikeyOrdersort; localsBind | planned; PYRIVAL, PYPY, TITAN, HATENA, QIITA |

## Input and Output

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_001_io.py` | Basic | readToken; readLine; readInt; read (n values or rows; ints or tokens); readNumbersAll (whole-input integer scan); writeLine; writeValue (sequences); flush; FastIO: read, readline, write, flush; Interactive: ask, writeLine, answer | planned; PYRIVAL, PYPY, STDLIB, YOSUPO, KACTL, TITAN, ENDLESS |

## Searching

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_002_search.py` | Basic | firstTrue; lastTrue; binSearch; binSearchRealBracket; ternSearch; ternSearchRealBracket; goldenSearchRealBracket; fibSearch | planned; PYRIVAL, STDLIB, CPA, MAS, KACTL |

## Primes and Sieves

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_003_number_theory.py` | Basic | extendedGcd; inverseXgcd; ceilDiv; SieveOfErath: is_prime, prms; LinearSieve: prms, spf; SegmentedSieve: is_prime, prms; ikthRoot; isPerfectSquare; isPrimeTrial; divisorsTrial; phiTrial; phiTable; mobiusTable; divisorCountTable; divisorSumTable; multiplicativeTable | planned; PYRIVAL, CPA, STDLIB, EI, LC, LUOGU, LEETCODE, OI; legacy: OLD/Team Notebook/src/math/old_crt.py (inv) |

## Combinatorics

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_004_combinatorics.py` | Basic | PrimeCombinatorics: factorial, inverseFactorial, combiNR (binomial), permuNR, combiWR, catalan, inv; factorialTable; catalanExact; ballotExact; derangementTable; fibonacciPair (fast doubling); stirling1Table; stirling2Table; bellTable; partitionTable; eulerianTable; permutationRank; permutationUnrank; nextPermutation; nextBalanced; rankBalanced; unrankBalanced; josephus | planned; PYRIVAL, CPA, LC, STDLIB, TITAN, CSES, LUOGU, ATCODER, EI, EMTHRM, OLDYAN, LEETCODE |

## Sequences

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_005_sequences.py` | Basic | longestIncreasingSubsequence (LIS; strict/non-strict, witness); countLongestIncreasingSubsequences; inversionCount; maximumSubarray; circularMaximumSubarray; compress; PrefixSum: prefixSum, sum; DifferenceArray: add, values; PrefixSum2D: prefixSum, sum; DifferenceArray2D: add, values; previousSmaller; nextSmaller; previousGreater; nextGreater; slidingMinimum; slidingMaximum; SWAGQueue: push, pop, allProd; SWAGDeque: pushFront, pushBack, popFront, popBack, allProd; mex; kthSmallest; majorityElement; cartesianTree; runLengthEncode; monotoneWindowEnds | planned; PYRIVAL, CPA, LC, STDLIB, LEETCODE, TRUNG, LUOGU, OI, CSES, PEGWIKI, SUI, RSK |

## Disjoint Sets

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_006_dsu.py` | Basic | DSU: findSet, uniteSets, isSameSet, size, count, groups, leaders, reset | planned; PYRIVAL, ACLPY |
| `_018_rollback.py` | Advanced | RollbackDSU: findSet, uniteSets, isSameSet, size, snapshot, rollback, undo; WeightedDSU: findSet, uniteSets, diff, isSameSet; ParityDSU: uniteSets, parity; OfflineDynamicConnectivity: addEdge (interval), insertEdge, eraseEdge, query, run | planned; PYRIVAL, LC |

## Fenwick Trees

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_007_fenwick.py` | Basic | Fenwick: build, add, prefixSum, sum, get, set, lowerBound, kth; FenwickRangeAdd: add, sum, get; Fenwick2D: add, sum | planned; PYRIVAL, ACLPY |

## Segment Trees

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_008_segmenttree.py` | Basic | SegmentTree: build, set, get, prod, allProd, fold, foldRight, maxRight, minLeft; SegmentTreeMin; SegmentTreeMax; SegmentTreeSum (inlined operation variants) | planned; PYRIVAL, ACLPY |
| `_019_persistent.py` | Advanced | PersistentSegmentTree: build, set, get, prod, versionCount; PersistentValueTree: build, rangeKth, countLess, countRange | planned; PYRIVAL, LC |
| `_029_lazysegmenttree.py` | Advanced | LazySegmentTree: build, set, get, prod, allProd, fold, foldRight, apply (range), maxRight, minLeft; DualSegmentTree: apply (range), get; RangeAddRangeSum; RangeAddRangeMin; RangeAffineRangeSum; RangeAssignRangeSum (inlined variants) | planned; PYRIVAL, ACLPY, LC |

## Graphs and Traversal

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_009_graph.py` | Basic | buildAdj; buildCsr; bfs; bfsShortestPaths; zeroOneBfs; dfs; connectedComponents; bipartiteCheck; topologicalSort; cycleDirected; cycleUndirected; dijkstra; dijkstraWitness; restorePath; kruskal; primSparse; tarjanScc; condensationDag; gridBfs | planned; PYRIVAL, ACLPY, CPA, LC |

## Prefix Function and Z

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_010_strings.py` | Basic | prefixFunction; kmpOccurrences; countOccurrences; prefixPeriod; prefixBorders; zFunction; zOccurrences; manacher; longestPalindrome; countPalindromes; minRotation; StringHash: get, concat, lcp, equal; hashOf; doubleHash; rabinKarp (StringHash.get) | planned; PYRIVAL, ACLPY, CPA |

## Primitives

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_011_geometry.py` | Basic | cross; dot; orient; dist2; manhattan; perp; contains (point on segment); intersect (segments); lineIntersection (Fraction); convexHull (strict, keep_collinear); signedArea2; polygonPerimeter; polygonContains; ConvexPolygonQuery: contains; argumentSort; latticeOnSegment; latticeInterior | planned; PYRIVAL, CPA, LC |
| `_041_geometry_float.py` | Advanced | addApprox; subApprox; scaleApprox; angleApprox; rotateApprox; projectLineApprox; reflectLineApprox; lineDistanceApprox; pointSegmentDistanceApprox; lineIntersectionApprox; circleLineIntersectionApprox; circleIntersectionApprox; commonTangentsApprox; circumcircleApprox; incircleApprox; minimumEnclosingCircleApprox (Welzl) | planned; PYRIVAL, CPA, LC |

## Knapsack

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_012_dp.py` | Basic | knapsack01; knapsack01Witness; knapsackUnbounded; knapsackBounded (binary splitting); knapsackCount; minimumCoins; coinChangeWays; knapsackFeasible; lcs; lcsWitness; hirschbergLcs (Hirschberg); levenshtein; levenshteinWitness; gridPaths; gridMinPathSum; rodCutting | planned; CPA, OI; legacy: OLD/Team Notebook/src/misc/old_lcs.py |

## Range Queries

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_013_sparsetable.py` | Basic | SparseTable: prod; SparseTableMin: prod, argmin; SparseTableGcd: prod; LinearRMQ: query (leftmost argmin); DisjointSparseTable (non-idempotent): prod | planned; PYRIVAL, CPA |
| `_060_sqrt_decomposition.py` | Advanced | SqrtDecomp: build, set, apply, prod, rebuild; RangeMode: build, mode; blockDistinct | planned; CPA, LC |

## Heaps

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_052_heaps.py` | Basic | ErasableHeap: push, pop, top, erase, size, empty; MaxHeap: push, pop, top; RunningMedian: add, remove, median, size; DoubleEndedPriorityQueue: push, popMin, popMax, min, max, size; BinaryHeap: push, pop, decreaseKey | planned; PYRIVAL, LC, STDLIB, TITAN, NYA, CSES, LUOGU, INDY, OI |

## Multiplicative Functions

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_014_prime_factor.py` | Advanced | isPrime; isProbablePrime; millerRabin; pollardRhoBrent; factorize; divisors; divisorCount; divisorSum; phiFromFactors; isPrimePower; isSquarefree; primeCount (Lucy) | planned; PYRIVAL, CPA, LC |

## Flows

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_015_flow.py` | Advanced | MaxFlow: addEdge, flow (Dinic), minCut, edges, edge, changeEdge, reset; feasibleFlow (lower bounds); maxFlowWithLowerBounds; maximumWeightClosure (project selection) | planned; PYRIVAL, ACLPY, CPA, LC |
| `_037_mincostflow.py` | Advanced | MinCostFlow: addEdge, flow, slope, edges, potentials, initPotentials; linearSumAssignment | planned; ACLPY, CPA, LC |

## Matching

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_016_matching.py` | Advanced | BipartiteMatching: hopcroftKarp, kuhn, konigVertexCover, maximumIndependentSet; hungarian (rectangular, duals); edmondsBlossom (unweighted general) | planned; PYRIVAL, CPA, LC |

## Trees

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_017_tree.py` | Advanced | rootTree; subtreeSizes; EulerTour: tin, tout; LCA: lca, kthAncestor, distance, jump, pathFold; EulerLCA: lca; HLD: head, pos, lca, processPath, subtreeRange, jump; VirtualTree: build; treeDiameter; treeEccentricities; treeCentroid; CentroidDecomposition: build, parent, order; Rerooting: get; rootedTreeClassification; pruferEncode; pruferDecode | planned; PYRIVAL, CPA, LC |

## Polynomials

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_020_polynomial.py` | Advanced | convolution; convolutionNtt; convolutionArbitraryMod (three primes); convolutionExact (Kronecker big-int); convolutionFft; ntt; intt; polyAdd; polySub; polyMul; polyDivmod; polyEval; polyDerivative; polyIntegral; fpsInverse; fpsLog; fpsExp; fpsPow; fpsSqrt; taylorShift; multipointEvaluate; interpolate; lagrangeEvaluate | planned; PYRIVAL, ACLPY, CPA, LC |

## Linear Algebra

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_021_matrix.py` | Advanced | matrixProduct; matrixPower; identityMatrix; matrixProductMod; matrixPowerMod; rrefMod; matrixRankMod; determinantMod (any modulus); solveLinearMod; inverseMod; nullspaceMod; rrefExact; determinantExact; solveLinearExact; inverseExact; solveLinearApprox; BitMatrix (GF(2)): rnk, det, solveLin, inv, ker | planned; PYRIVAL, CPA, LC |

## Bits

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_022_bitset.py` | Advanced | lowBit; forEachSubmask; forEachSupermask; nextCombination; bitsetFromList; bitsetToList; bitsetSubsetSum; bitsetLcs; transitiveClosure; XorBasis: insert, contains, max, min, kth, size, represent, reduce, intersection | planned; PYRIVAL, CPA, LC |

## Tries

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_023_trie.py` | Advanced | Trie: insert, erase, count, countPrefix, search, longestPrefix, forEach; BinaryTrie: insert, erase, count, xorMax, xorMin, kth, countLess, applyXor | planned; PYRIVAL, LC |

## Pattern Matching

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_024_aho.py` | Advanced | AhoCorasick: add, build, step, forEachMatch, countPatterns, stateCounts, stateOf, dictLinks | planned; CPA, LC |

## Suffix Structures

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_025_suffix.py` | Advanced | suffixArray; lcpArray; SuffixArray: patternRange, count, lce, compare; SuffixAutomaton: extend, build, isSubstring, occurrenceCount, distinctSubstrings, longestCommonSubstring, endposSize; longestCommonSubstring (spans); longestRepeated | planned; PYRIVAL, ACLPY, CPA, LC; legacy: OLD/Team Notebook/src/misc/old_lcssubstr.py |

## Offline Techniques

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_026_offline.py` | Advanced | Mo: addQuery, solve; MoUpdates: addQuery, addUpdate, solve; TreeMo: addPathQuery, addUpdate, solve; hilbertOrder; cdqPointAddRectangleSum; dominanceCount3D; parallelBinarySearch; staticRangeCountDistinct; rectangleSumOffline; staticRangeInversions; lcaOffline | planned; CPA, LC |

## Randomization

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_027_randomized.py` | Advanced | randomBase; reservoirSample; randomPermutation; randomTree | planned; PYRIVAL, STDLIB, GFG, LEETCODE, TITAN |

## Dynamic Programming

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_030_dp_optimization.py` | Advanced | divideConquerDp; knuthDp; monotoneQueueDp; boundedKnapsackMonotoneQueue; smawk; monotoneMinima; aliensTrick; SlopeTrick: addAbs, addAMinusX, addXMinusA, shift, prefixMin, min; minPlusConvolutionConvexConvex; minPlusConvolutionConvexArbitrary; onlineOfflineDp | planned; CPA, OI, LC |
| `_043_dp_advanced.py` | Advanced | DigitDP: count (closed interval, base); subsetDp; travelingSalesman; countHamiltonianPaths; setCoverBitmask; brokenProfileTiling (broken profile); brokenProfileDP; IntervalDP: solve, restore; matrixChainOrder; optimalBinarySearchTree | planned; CPA, OI |

## Ordered Sets and Search Trees

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_031_ordered_multiset.py` | Advanced | SortedList: insert, erase, eraseOne, eraseKth, count, contains, rank, upperRank, kth, lowerBound, upperBound, prev, front, back, size; SortedSet; Treap: insert, erase, kth, rank, split, merge, lowerBound, prev, next; FastSet: insert, erase, contains, prev, next, min, max | planned; PYRIVAL, LC |

## Convex Hull Trick

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_032_line_envelope.py` | Advanced | MonotoneCHT: addLine, query (binary search), queryMonotone (pointer); LiChaoTree (nodes on demand): addLine, addSegment, query; compareIntersections | planned; PYRIVAL, CPA, LC |

## Satisfiability

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_033_twosat.py` | Advanced | TwoSat: addClause, addImplication, setValue, addXor, addEquivalent, addAtMostOne, satisfiable, answer | planned; PYRIVAL, ACLPY, LC |
| `_049_sat.py` | Esoteric | SatSolver: addClause, solve | planned; OI |

## Connectivity

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_034_lowlink.py` | Advanced | lowlink; bridges; articulationPoints; twoEdgeConnectedComponents; bridgeTree; biconnectedComponents; blockCutTree | planned; PYRIVAL, CPA, LC |

## Euler and Hamiltonian Paths

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_035_eulertrail.py` | Advanced | eulerianTrail (directed, undirected; circuit when one exists) | planned; PYRIVAL, CPA, LC |

## Shortest Paths

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_036_shortest_paths.py` | Advanced | bellmanFord; findNegativeCycle; affectedByNegativeCycle; floydWarshall; johnson; dijkstraDense; dialDijkstra; restorePathAllPairs | planned; PYRIVAL, CPA, LC |

## Modular Arithmetic

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_038_number_theory_advanced.py` | Advanced | crt (noncoprime moduli); garner; floorSum; enumerateQuotients; solveDioEq; solveModEq; minOfModOfLinear; dujiaoSieve (phi and mu prefix sums); binomialLucas; BinomialPrimePower: ctor, operator() (Granville), unitFactorial; BinomialCompositeMod: operator() (CRT over prime powers); discreteLogEx (extended BSGS); multiplicativeOrder; primitiveRoot; sqrtModPrimeCipolla; kthRootModPrime; powerTowerMod | planned; PYRIVAL, ACLPY, CPA, LC; legacy: OLD/Team Notebook/src/math/old_crt.py |

## Convolution

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_039_transform_algorithms.py` | Advanced | subsetZeta; subsetMobius; supersetZeta; supersetMobius; walshHadamard; orConvolution; andConvolution; xorConvolution; multipleZeta; multipleMobius; divisorZeta; divisorMobius; gcdConvolution; lcmConvolution; subsetConvolution | planned; PYRIVAL, LC |

## Enumeration and Search

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_040_state_search.py` | Advanced | backtrack; implicitBfs; bidirectionalBfs; aStar; idaStar; iterativeDeepening; subsetSumMitm; splitEnumerate; alphaBeta | planned; PYRIVAL, OI |
| `_062_exactcover.py` | Esoteric | DancingLinks: addRow, solve, forEachSolution | planned; OI |

## Functional Graphs

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_042_functionalgraph.py` | Advanced | FunctionalGraph: build, cycles, depth, jump, orbitLength, distance, entry, inCycle, component; FunctionalGraphFold: build, fold; floydCycle | planned; PYRIVAL, CPA |

## Palindromes

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_053_eertree.py` | Advanced | PalindromicTree: append, build, len, link, count, occurrenceCounts, distinctPalindromes, longestSuffixPalindrome; enumeratePalindromes | planned; LC |

## Periodicity and Lyndon Words

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_054_lyndon.py` | Advanced | duval; lyndonEnds; lyndonWords; deBruijnSequence | planned; CPA, LC |

## Polygons

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_055_geometry_advanced.py` | Advanced | ConvexCalipers: diameter (rotating calipers); farthestPair; closestPair; minkowskiSum; polygonCutApprox; halfplaneIntersection; segmentUnionLength; rectangleUnionArea | planned; CPA, LC |

## Wavelet Trees and Range Counting

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_056_wavelet_matrix.py` | Advanced | WaveletMatrix: access, rank, select, kth, countLess, countRange, maxLeq, minGeq | planned; LC |

## Continued Fractions

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_057_rational.py` | Advanced | continuedFraction; convergents; bestRationalApproximation; sternBrocotEncode; sternBrocotDecode; sternBrocotLca; sternBrocotAncestor; sternBrocotRange; fareyNext | planned; CPA, LC, STDLIB, PYRIVAL, TRUNG |

## Games

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_058_game_theory.py` | Advanced | nimSum; grundy; grundyTable; retrogradeAnalysis; nimWin; staircaseNim | planned; CPA |

## Cliques, Coloring and Subgraphs

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_059_graph_advanced.py` | Advanced | dominatorTree; DirectedMst: arborescence; maximumClique; maximumIndependentSet; chromaticNumber; enumerateTriangles; steinerTree (Dreyfus–Wagner); bronKerbosch | planned; LC |

## Interval Sets

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_061_interval_map.py` | Advanced | IntervalMap: assign, get, split, enumerate, apply, count, fold | planned; CPA |

## Sweep Line

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_044_exact_geometry.py` | Esoteric | anyIntersection (sweep); reportIntersections (Bentley–Ottmann, Fraction); intersectionPoints | planned; CPA |

## Succinct Structures

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_045_succinct.py` | Esoteric | SuccinctBitVector: rank1, rank0, select1, select0 | planned; CPA |

## Compression and Text Indexes

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_046_fmindex.py` | Esoteric | bwt; inverseBwt; FmIndex: build, count, locate, extract | planned; CPA |

## Linear Recurrences

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_047_algebraic.py` | Esoteric | berlekampMassey; nthTermLinearRecurrence (Bostan–Mori); kitamasa; consecutiveTerms; bostanMori | planned; PYRIVAL, LC |

## Algebra

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_048_combinatorial_species.py` | Esoteric | burnsideCount; necklaceCount; braceletCount; polyaCycleIndex (cyclic, dihedral); polyaEnumeration | planned; CPA |

## Numerical Methods

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_050_approximation.py` | Esoteric | simpsonFixed; simpsonAdaptive; bisectionRoot; newtonRoot; secantRoot; bracketRoot | planned; PYRIVAL, CPA |

## Hashing and Sketches

| Module | Tier | Operations | Status |
|---|---|---|---|
| `_063_probabilistic_sketches.py` | Esoteric | BloomFilter: insert, mayContain | planned; PYRIVAL, CPA |
