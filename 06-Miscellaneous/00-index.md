# 06 Miscellaneous — Inventory

Scope: reusable contest algorithms and utilities whose primary API is not owned by another topic: randomness, hashing, compression, bit and permutation tools, sequence/interval/offline patterns, enumeration, knapsack and the generic DP, search and heuristic engines. Mathematics owns integer/real search (`02`), algebraic transforms, DP optimizations (Monge/Knuth/SMAWK/alien, `27`) and combinatorial counts; Graphs owns explicit-graph shortest paths, tree DP engines and Hamiltonian/TSP APIs; Core owns fast stream I/O (`01-Core/23-fastio.hpp`); Data Structures owns range-query engines, Mo, heaps and rollback/persistent containers; Strings owns text indexes and LCS. Contracts and ownership rules are in [00-notes.md](Docs/00-notes.md); the source ledger is in [00-sources.md](Docs/00-sources.md).

## Randomization

| Header | Tier | Operations | Status |
|---|---|---|---|
| `001-random.hpp` | Basic | Random: result_type, min, max, operator(), randUlng, randLng, randDouble ([0, 1) and [l, r)), shuffle; rng (global instance) | verified; [evidence](Docs/001-random.md) |
| `018-randomized_algorithms.hpp` | Advanced | reservoirSample; weightedReservoirSample; sampleWithoutReplacement (Floyd); AliasTable: build, draw; randomNormal; rejectionSample (proposal and accept callbacks, expected 1/p trials; uniform from a smaller uniform source); haltonSequence (prime bases, radical inverse; van der Corput in one dimension); randomSetPartition (uniform, Stam's method) | planned; OI, MAS, HIT, LEETCODE, HOS, CRANDALL, TAOCP, GFG, ITMO, NTNU |

## Hashing and Sketches

| Header | Tier | Operations | Status |
|---|---|---|---|
| `002-customhash.hpp` | Basic | CustomHash: splitMix64, combine, operator() (pointer, nullptr, 64/128-bit integer, enum/convertible, string_view, pair, tuple, ordered range); safe_unordered_map; safe_unordered_set; safe_gp_hash_table | verified; [evidence](Docs/002-customhash.md) |
| `019-hash_families.hpp` | Advanced | Zobrist: key, setHash (xor), multisetHash (sum); pairHash; vectorHash (random base); FksHash (static, two-level universal hashing, worst-case O(1) lookup): build, find | planned; NYA, SUI, MAS, HIT, MIT6851, CS166, NAVARRO, EOA, ITMO |
| `045-probabilistic_sketches.hpp` | Esoteric | BloomFilter: insert, mayContain, falsePositiveRate, merge; HyperLogLog: add, estimate, merge; johnsonLindenstrauss (random projection, Gaussian or sparse sign) | planned; OI, CS166, ITMO, WIKI, EOA, YOSUPO, NTNU |
| `046-streaming_algorithms.hpp` | Esoteric | slidingWindowDistinct; StreamReservoir | planned; OI, EOA, CSES, GFG |

## Sorting and Compression

| Header | Tier | Operations | Status |
|---|---|---|---|
| `004-compression.hpp` | Basic | compressEndpoints; argsort; stableRanks; compressCounting; stableRanksCounting; PointCompression; compressPoints; EncounterCompression: add, id, value, size, clear; HashedEncounterCompression: add, id, value, size, clear | verified; [evidence](Docs/004-compression.md) |
| `011-sorting_selection.hpp` | Basic | countingSort (dense signed/unsigned 8–128-bit); stableCountingSort (projected key); radixSort (stable LSD, 8–128-bit key); bucketSort (uniform real keys); binaryInsertionSort (comparator oracle); mergeInsertionSort (Ford–Johnson); tournamentSelect (k smallest); threeWayPartition (Dutch flag); medianOfMedians; pancakeSort (prefix-reversal sequence, at most 2n - 3 flips); bitonicSortNetwork (comparator list); signatureSort (linear time for w >= log^(2+eps) n); smoothsort (in place, O(n) on presorted input); fingerTreeSort (insertion through a finger search tree, O(n log(1 + Inv / n))); adaptiveMergeSort (binary merge sort with finger-search adaptive merging, O(sum log \|Z_i\|) per merge); timsort (stable natural-run merge with galloping, O(n + n log rho)) | partial; [evidence](Docs/011-sorting_selection.md); missing: bucketSort, binaryInsertionSort, mergeInsertionSort, tournamentSelect, pancakeSort, bitonicSortNetwork, signatureSort, smoothsort, fingerTreeSort, adaptiveMergeSort, timsort |
| `044-external_memory.hpp` | Esoteric | externalMergeSort (run generation, k-way merge); kWayMerge; sortMergeJoin; listRanking (independent-set contraction); cacheObliviousTranspose; eytzingerSearch; staticBTreeSearch; LruCache: get, put; beladyEviction (miss count, evicted witness); simulateEviction (LRU, FIFO); LfuCache: get, put (O(1), least recently used among least frequent); funnelsort (cache-oblivious, k-funnel merging); vanEmdeBoasSearch (static search over the layout, O(log_B n) transfers cache-obliviously); FunnelHeap (cache-oblivious priority queue, k-mergers): push, pop, top, size | planned; ALG, THEALGO, MIT6851, MEHTASAHNI, ITMO, NTNU, AOJ, LUOGU, NYA, LEETCODE, CF |

## Bits

| Header | Tier | Operations | Status |
|---|---|---|---|
| `006-bit_operations.hpp` | Basic | BitOps (8–128-bit unsigned): first, last, parity, countLeadingSignBits, rank, select (k-th set bit), countOnesUpTo (W <= 64), lowBit, ceil, lowMask, test, set, flip, clearLowBit, clearTrailingOnes, setLowestZero, mergeBits, shiftLeft, shiftRight, signExtend, swapBitRanges, bitReverse, grayCode, grayDecode, mortonEncode, mortonDecode, hasZeroByte, hasByteEqual, hasByteLess, hasByteGreater, hasByteBetween, prevSubmask, nextSubmask, nextSupermask, prevSupermask, nextCombination, prevCombination, xorSubmaskLowerBound, xorRangeBlocks; BitOps::compressBits (generalized extract, scalar, pext semantics); BitOps::expandBits (generalized insert, scalar, pdep semantics); BitOps::longestOnesRun (length and start); BitOps::grayIncrement (Gray-order successor without decoding); approxInverseSqrt (float, 0x5f3759df, one Newton step); maxXorPairInRange (max a xor b over l <= a <= b <= r) | partial; [evidence](Docs/006-bit_operations.md); missing: BitOps::compressBits, BitOps::expandBits, BitOps::longestOnesRun, BitOps::grayIncrement, approxInverseSqrt (float, 0x5f3759df, one Newton step), maxXorPairInRange (max a xor b over l <= a <= b <= r) |
| `022-bitset_optimization.hpp` | Advanced | bitsetSubsetSum (reachable sums, duplicate folding); bitsetSubsetSumWitness (duplicate folding); bitsetBoundedSubsetSum (binary split shifts); bitsetModularSubsetSum (cyclic shift, witness); BitsetDP: shiftOr; bitsetPairCount (AND/popcount) | planned; OI, CSES, ALGOWIKI, OLDYAN, DACIN, POJ, OPENJUDGE, HOS, USACO |

## Permutations

| Header | Tier | Operations | Status |
|---|---|---|---|
| `007-permutation.hpp` | Basic | kthNextPermutation; isPermutation; permutationInverse; permutationCompose; permutationPower (signed exponent); permutationCycles; permutationSign; cycleType; permutationFromCycles; permute; inversePermute; swapRoundSort; collectingNumbers; permutationOrder (checked ulng); permutationOrderMod; permutationLehmer; permutationFromLehmer; permutationLehmerNaive; permutationFromLehmerNaive; permutationRank; permutationRankMod; permutationRankModNaive; permutationUnrank; permutationRankLinear; permutationUnrankLinear; multisetPermutationRank; multisetPermutationUnrank; multisetPermutationRankMod; distinctPermutationCount; cycleTypeCount; cycleTypeCountMod; minimumCostSort (swap cost a_i + a_j, cycles borrowing the global minimum) | partial; [evidence](Docs/007-permutation.md); missing: minimumCostSort |
| `059-permutation_orders.hpp` | Esoteric | trotterJohnsonRank; trotterJohnsonUnrank; nextTrotterJohnson; forEachTrotterJohnson; forEachHeapPermutation (one swap per step) | partial; [evidence](Docs/059-permutation_orders.md); missing: forEachHeapPermutation |
| `060-permutation_problems.hpp` | Esoteric | permutationWithInversions | verified; [evidence](Docs/060-permutation_problems.md) |

## Sequences

| Header | Tier | Operations | Status |
|---|---|---|---|
| `008-sequence_algorithms.hpp` | Basic | SubarraySum; CircularSubarraySum; SubrectangleSum; WeightedSubsequence; maximumSubarray; boundedMaximumSubarray; circularMaximumSubarray; maximumSubrectangle; maximumAverageSubarray (minimum length); maximumAverageSubarrayLengths (per right end, longest on ties); increasingSubsequenceLengths (per-index chain length, minimum dual-chain cover); longestIncreasingSubsequence (strict/non-strict, witness); countLongestIncreasingSubsequences; countIncreasingSubsequences (all index-distinct chains); weightedIncreasingSubsequence; inversionCount; adjacentSwapDistance (multiset rearrangement); mex (static); monotoneWindowEnds; nonnegativeSumWindowEnds; sortedPairSum; majorityElement; heavyHitters (Misra–Gries exact); subarraySumCount, subarraySumDivisibleCount; threeSum, fourSum; longestCommonIncreasingSubsequence (witness); lexicographicMinSubsequence (length k, monotone stack); logTrick (OR, AND, GCD or another fold of bounded chain height; distinct values of subarrays ending at each index with their start ranges); maximumNonAdjacentSums (every k, regret greedy with linked list and heap); maximumDisjointSubarraySums (every k); longestAlternatingSubsequence (zigzag, strict, witness); intersectSortedGalloping (exponential search, O(m log(n / m))); intersectSortedBaezaYates (median split recursion); minInversionCountRotation (minimum over rotations of a permutation); lexicographicMinAdjacentSwaps (digit strings, alphabet 0-9) | partial; [evidence](Docs/008-sequence_algorithms.md); missing: maximumAverageSubarrayLengths, subarraySumCount, subarraySumDivisibleCount, threeSum, fourSum, longestCommonIncreasingSubsequence, lexicographicMinSubsequence, logTrick, maximumNonAdjacentSums, maximumDisjointSubarraySums, longestAlternatingSubsequence, intersectSortedGalloping, intersectSortedBaezaYates, minInversionCountRotation (minimum over rotations of a permutation), lexicographicMinAdjacentSwaps (digit strings, alphabet 0-9) |
| `053-bracket_sequences.hpp` | Advanced | isBalanced (single, multiple types); countBalanced (prefix completions, k types); nextBalanced; forEachBalanced; rankBalanced (single, multiple types); unrankBalanced (single, multiple types); randomBalanced (uniform); bracketForest (nesting tree with [l, r) spans) | planned; CPA, MAS, TAOCP, CSES, LEETCODE |

## Intervals and Scheduling

| Header | Tier | Operations | Status |
|---|---|---|---|
| `009-interval_algorithms.hpp` | Basic | IntervalDomain; Interval: bounds, empty, contains; mergeIntervals; intervalUnionMeasure; IntervalEvent; intervalEvents; IntervalOverlap; maximumIntervalOverlap; intervalStabbingCounts; IntervalStabbing; minimumIntervalStabbing; maximumIntervalSchedule; IntervalSchedule; weightedIntervalSchedule; intervalCover (minimum cover of a target interval); intervalPartitionAssignment (minimum machines with witness); removeNestedIntervals; nestedIntervalCounts (contained/containing counts); maximumIntervalScheduleInRange; inclusionTree (laminar intervals); circularIntervalCover (arbitrary arcs, nested ones included; minimum cover through each arc) | partial; [evidence](Docs/009-interval_algorithms.md); missing: maximumIntervalScheduleInRange, inclusionTree, circularIntervalCover (arbitrary arcs, nested ones included; minimum cover through each arc) |
| `039-scheduling.hpp` | Advanced | smithOrder (weighted completion ratio); exchangeSort (pairwise exchange comparator); johnsonTwoMachines; mooreHodgson (maximum on-time jobs); lawlerMoore (maximum weight of on-time jobs, tower knapsack); deadlineDurationSchedule (heap); unitJobProfitSchedule (deadlines and profits, regret heap); earliestDeadlineFirst (maximum lateness); kMachineIntervalSchedule (greedy by end time, latest free track); penaltyOrder (linear/exponential/identical monotone, Livshits–Kladov); lawlerPrecedence (1\|prec\|fmax, backward last-job rule); mcnaughtonWrapAround (P\|pmtn\|Cmax); uniformPreemptiveMakespan (Q\|pmtn\|Cmax, Gonzalez–Sahni); preemptiveReleaseLateness (P\|pmtn,r_i\|Lmax, max-flow feasibility over a lateness search); openShopTwoMachines (O2\|\|Cmax, Gonzalez–Sahni); jobShopTwoMachines (J2\|n_i <= 2\|Cmax, Jackson's rule over johnsonTwoMachines); coffmanGraham (P2\|prec, p_j = 1\|Cmax, optimal); huLevelSchedule (P\|intree, p_j = 1\|Cmax, optimal) | planned; CPA, OI, ITMO, EOA, UVA, LUOGU, NTNU, OPENJUDGE, CSES |

## Offline Techniques

| Header | Tier | Operations | Status |
|---|---|---|---|
| `010-offline_queries.hpp` | Basic | OfflineThreshold; offlineSweep (strict/inclusive thresholds, stable ties); OfflineRangeThreshold; rangeCountOffline; rangeSumOffline (count and sum at most a threshold) | partial; [evidence](Docs/010-offline_queries.md); missing: rangeSumOffline |
| `015-smalltolarge.hpp` | Advanced | mergeSmallToLarge (set, map, vector, onInsert callback); DsuOnTree: build (heavy child), run (add, remove, reset, answer callbacks); mergeSortedVectors; gallopingIntersection (two sorted lists, exponential search, O(m log(n / m + 1))) | planned; CPA, OI, NAVARRO, BENQ, KOPRICKY, BEET, KMYK, LEETCODE, AOJ |
| `016-hilbertorder.hpp` | Advanced | hilbertIndex2D; hilbertIndex3D; hilbertOrder (query permutation); blockMoOrder (odd-even alternation); hilbertPoint2D (coordinates from distance); peanoIndex2D | planned; HIT, NYA, OI, HACKERS, LUOGU |
| `020-parallelbinarysearch.hpp` | Advanced | parallelBinarySearch (reset, applyUpdate, check callbacks); ParallelBinarySearchResult: found, time; parallelBinarySearchRollback (undo-based); overallBinarySearch (value-domain divide and conquer over an operation sequence) | planned; OI, MAS, SPAGHETTI, LUOGU |
| `021-cdq.hpp` | Advanced | cdqDivideAndConquer (contribute callback, in-order for DP transitions); dominanceCount3D (strict/weak, equal-point grouping); longestChain3D (strict, per-element lengths and chain counts, forward and backward); LongestChain3DOnline (points arrive in strictly increasing first coordinate; layered 2D staircases, O(log^2 n) per point): insert, length; dominanceCount4D (nested CDQ, O(n log^3 n) time, O(n) space); dynamicInversionCount (inversions after each insertion or deletion, offline CDQ) | planned; OI, KOPRICKY, QOJ, EI, LOJ, LUOGU, SPOJ |
| `042-rollback_framework.hpp` | Esoteric | Rollbackable (value wrapper): assign; RollbackArray: get, set, checkpoint, rollbackTo | planned; OI, MAS |

## Enumeration and Search

| Header | Tier | Operations | Status |
|---|---|---|---|
| `012-enumeration.hpp` | Basic | forEachCombination; forEachMulticombination; forEachSubset; forEachProduct; forEachGrayProduct; forEachSubmask; forEachSupermask; forEachSubsetMask; forEachCombinationMask; forEachGrayMask; forEachIntegerPartition (reverse lexicographic, max part); forEachIntegerPartitionParts (exactly m parts, colexicographic); forEachComposition; forEachWeakComposition; forEachCombinationMaskCoolLex; forEachCombinationCoolLex; combinationRankCoolLex; forEachSetPartition (restricted growth strings); forEachSetPartition (exactly k blocks); combinationRank; combinationUnrank; grayCombinationRank; grayCombinationUnrank; forEachSetBit; forEachCombinationSubmask; forEachSubmaskPair; forEachLabeledTree; forEachGrayCombination; forEachPairing; forEachDerangement; forEachInvolution; forEachMonotoneGrayMask (Savage–Winkler); forEachSubsetWithinCapacity (all subsets of total weight at most W, Algorithm 7.2.1.3F); forEachMultisetCombination (k-combinations of a multiset with bounded multiplicities); forEachSetPartitionGray (one element changes block per step); symmetricChainOf (chain through a given set, next and previous set on it); forEachFactorization (n into factors > 1, without the one-part factorization) | partial; [evidence](Docs/012-enumeration.md); missing: forEachDerangement, forEachInvolution, forEachMonotoneGrayMask, forEachSubsetWithinCapacity, forEachMultisetCombination, forEachSetPartitionGray, symmetricChainOf (chain through a given set, next and previous set on it), forEachFactorization (n into factors > 1, without the one-part factorization) |
| `025-exactcover.hpp` | Advanced | DancingLinks: addRow, solve (first solution), forEachSolution, count; exactCover (row sets over a column universe); sudokuSolve (exact-cover reduction); repeatedCover (DLX, estimate-pruned minimum) | planned; OI, SKIENA, TAOCP, ALGOWIKI, FOREVERBELL, LUOGU, RSK, SPAGHETTI, LEETCODE, NOWCODER |
| `030-meetinthemiddle.hpp` | Advanced | splitEnumerate (half sums, sorted join); subsetSumMitm (exists, witness, count with duplicates); countSubsetSumsAtMost; subsetSumCountBySize; closestSubsetSum; fourListSum (four-way split); mitmPairJoin (two-list predicate join); knapsackMitm (Pareto-pruned halves); schroeppelShamir (subset sum, O(2^(n/2)) time, O(2^(n/4)) space, four sorted lists with heaps) | planned; CPA, OI, EOA, MAS, CSES, LEETCODE, BOJ |
| `035-state_space_search.hpp` | Advanced | backtrack (prune callback); iterativeDeepening; idaStar (admissible heuristic); TranspositionSet: insert, contains; bidirectionalSearch (implicit states); nQueensCount (bitmask, per-row blocked cells); nQueensSolutions; puzzleSolvable (15-puzzle parity); slidingPuzzleSolve (IDA*, Manhattan + linear conflict); slidingPuzzleConstruct (any H x W, duplicate tiles) | planned; OI, CPA, MAS, NYA, TAOCP, EOA, AOJ, UVA, LEETCODE |
| `054-kbest_enumeration.hpp` | Advanced | kSmallestPairSums (two sorted arrays); kSmallestSubarraySums (length in [L, R]); KSmallestSubsets: sums, subset; kSmallestSubsetSums (frontier heap, witness); kSmallestFixedSizeSubsetSums (exactly m elements); KSmallestChoices: sums, choice; kSmallestSortedListSums (one element per list); lawlerKBest (oracle partitioning); kLargest (std::greater comparator); kSmallestSortedLists; kthSmallestPairProduct; kthSmallestSortedMatrix (sorted rows and columns, value only) | partial; [evidence](Docs/054-kbest_enumeration.md); missing: kSmallestSortedLists, kthSmallestPairProduct, kthSmallestSortedMatrix (sorted rows and columns, value only) |
| `058-tree_enumeration.hpp` | Esoteric | forEachUnlabeledTree; forEachAsymmetricUnlabeledTree; forEachUnlabeledRootedForest (canonical level sequences, Algorithm 7.2.1.6O) | planned; MAS, TAOCP, HOS |
| `063-decision_diagrams.hpp` | Esoteric | Zdd (family algebra): unite, intersect, subtract, join, quotient, remainder, count, enumerate (bounded) | planned; SPAGHETTI, TAOCP, MEHTASAHNI, WIKI, SUI |

## Knapsack

| Header | Tier | Operations | Status |
|---|---|---|---|
| `013-knapsack.hpp` | Basic | KnapsackItem; KnapsackStatus; KnapsackResult; KnapsackCount; KnapsackDP: exact, atMost, restore; ValueKnapsackDP: minWeight, bestWithin, restore; knapsackFeasible; KnapsackCounts: exact, atMost; equalPartitionCount; signedSumCount; minimumCoins; compositionCountTable; KnapsackDP::restoreLexicographicMin (0/1 items, lexicographically smallest optimal index set) | partial; [evidence](Docs/013-knapsack.md); missing: KnapsackDP::restoreLexicographicMin |
| `029-knapsack_advanced.hpp` | Advanced | KNAPSACK_UNREACHABLE; boundedKnapsackMonotoneQueue; smallWeightKnapsack (few distinct weights, SMAWK); groupKnapsack (at most one item per group); KnapsackItem2D; twoDimensionalKnapsack (two resources); treeKnapsack (dependency, heavy-last order); RemovableKnapsackCounts: add, remove; kthBestKnapsack (per selection or distinct values); countOptimalSelections; knapsackCountsFps (bounded and unlimited multiplicities); knapsackBranchAndBound (fractional bound); pisingerSubsetSum (balanced, witness); unboundedKnapsackLargeCapacity (doubling); boundedKnapsackSmallValue (huge capacity and counts); connectedSetKnapsack; modularSubsetSum (Potępa, witness); zeroSumKnapsack (maximum value at signed weight sum 0, random order, windowed) | partial; [evidence](Docs/029-knapsack_advanced.md); missing: connectedSetKnapsack, modularSubsetSum, zeroSumKnapsack |
| `056-coin_systems.hpp` | Esoteric | greedyChange; greedyCounterexample (smallest amount); isCanonicalCoinSystem | planned; MAS, CF, LUOGU, KATTIS |

## Functional Graphs

| Header | Tier | Operations | Status |
|---|---|---|---|
| `014-cyclefinding.hpp` | Basic | CycleResult; floydCycle (budget, custom equality); brentCycle (budget, custom equality); orbitTerm | verified; [evidence](Docs/014-cyclefinding.md) |

## Contest Utilities

| Header | Tier | Operations | Status |
|---|---|---|---|
| `049-timer.hpp` | Basic | Timer: reset, elapsed, elapsedUs, elapsedMs, elapsedSec, expired (limit), remaining, progress; ScopedTimer; Timer::measure (f) | partial; [evidence](Docs/049-timer.md); missing: Timer::measure |
| `050-interactive.hpp` | Basic | Interactive: ask, answer, writeLine, used, remaining, budget, reset, readReply (int, token), readLine, error, judgeErrorExit | verified; [evidence](Docs/050-interactive.md) |
| `051-grid_utilities.hpp` | Basic | Grid: DIRS4, DIRS8, dirIndex, inBounds, neighbors (4/8), index, rotate90 (k clockwise quarter turns), transpose, flipRows, flipCols, pad; Dice: roll (N, S, E, W), rotate (k clockwise spins), top, bottom, front, back, left, right, orientations, canonical, operator==; knightDistance (infinite board); Dice::orientationGraph | partial; [evidence](Docs/051-grid_utilities.md); missing: Dice::orientationGraph |
| `023-contestallocator.hpp` | Advanced | BumpAllocator: allocate, deallocate; BumpAllocatorStl (std::allocator adapter); globalBumpNewDelete; ObjectPool: create, destroy, clear; SmallPtr (32-bit index pointer); StackUnion (append-only stacks in one node pool, forward star): push, operator[] (top-first range), reserve, size, nodes; ObjectPool: used (slots handed out) | planned; KACTL, EI, NYA, SUI, CPAUX, BENQ, VERN, MAS |
| `024-memoization.hpp` | Advanced | fix (recursive lambda combinator); memoize (hash-cache wrapper with CustomHash); memoizeDense (array cache with sentinel); MemoTable: get, set, has, clear | planned; OI, BEET, BENQ, OLDYAN, PYRIVAL |
| `043-persistentallocator.hpp` | Esoteric | PersistentArena: allocate, clone, release; PartiallyPersistentLinked (node copying, bounded in-degree): newNode, eraseNode, addLink, eraseLink, set, get (version), follow (version), latest; PersistentArena: compact (copy one live version into a cleared pool) | planned; ALG, KOPRICKY, MAS, EI, TKO |

## Satisfiability

| Header | Tier | Operations | Status |
|---|---|---|---|
| `026-satsolver.hpp` | Advanced | SatSolver (CDCL): addClause, solve, value, model, unsatisfiable; hornSat; dpllSolve (reference); walkSat (WalkSAT local search, seeded, flip budget); lookaheadSat (DPLL with lookahead and double lookahead, Algorithm 7.2.2.2L); SatSolver::addAtMostK (Sinz sequential counter; k = 1 gives at-most-one); schoningSat (k-SAT random walk with restarts, O*((2 - 2/k)^n)); ppszSat (Paturi-Pudlak-Saks-Zane); monienSpeckenmeyerSat (deterministic autarky branching); schoningSatDerandomized (covering codes and deterministic local search) | planned; SUI, TAOCP, EOA, NYA, SPAGHETTI, SHOHAG, KACTL |

## Parsing and Formats

| Header | Tier | Operations | Status |
|---|---|---|---|
| `027-calendar_time.hpp` | Advanced | isLeapYear; daysInMonth; isValidDate; daysFromCivil; civilFromDays; daysFromJulian; julianFromDays; isoWeekFromCivil; dayOfWeek; nthWeekdayOfMonth; dayOfYear; addDays; daysBetween; julianDayNumber; weekdayName | planned; CF, OPENJUDGE, SPAGHETTI, EOLYMP, LUOGU, KEP, UFMG, UVA, LEETCODE, JHUI, KOPRICKY, KATTIS |
| `028-encoding.hpp` | Advanced | utf8Validate; base64Encode; base64Decode; base64EncodeArray (bit-width packed integers); base64DecodeArray; varintDecode; zigzagDecode; moveToFrontEncode, moveToFrontDecode; eliasGammaEncode, eliasGammaDecode; eliasDeltaEncode, eliasDeltaDecode; eliasOmegaEncode, eliasOmegaDecode; arithmeticEncode, arithmeticDecode (bit-level, frequency model); rangeCoderEncode, rangeCoderDecode (byte renormalisation) | planned; NYA, WIKI, NAVARRO, SDSL, ITMO, DADS, LEETCODE, NTNU, QOJ |
| `037-expression_parser.hpp` | Advanced | shuntingYard (to postfix); evaluatePostfix; recursiveDescent (expr/term/factor grammar); PrattParser: parse (precedence/associativity table, unary, parentheses); Ast: build, evaluate, toPrefix, toPostfix, toInfix; evaluateExpression (int, modint, double, rational); ParseError: message | planned; OI, MAS, ALGOWIKI, SPAGHETTI, LEETCODE, TITAN, UFMG, CODECHEF, NTNU, KATTIS, SUI |

## Dynamic Programming

| Header | Tier | Operations | Status |
|---|---|---|---|
| `031-digitdp.hpp` | Advanced | DigitAutomaton: start, transition, accept; DigitDP: count (closed interval, base), sum, forEachDigitState; countDigitOccurrences; digitSumRange; digitsOf; fromDigits; negativeBaseEncode; balancedTernaryEncode; balancedTernaryDecode; fractionToDecimal (repeating part marked, base g); decimalToFraction; champernowneDigit (n-th digit of 123456789101112..., base b); digitProductCounts (n <= N per product of digits, 7-smooth states); negabinaryAdd; complexBaseEncode; digitalRoot (base b); bijectiveBaseEncode (base 26, spreadsheet column titles); bijectiveBaseDecode (base 26, spreadsheet column titles); negativeBaseDecode (base -2) | planned; OI, ENDLESS, ANQOOQIE, HACKERS, YUKI, TAOCP, OLDYAN, MAS, KATTIS, OPENJUDGE, LUOGU, CPA, LEETCODE, UVA, BOJ |
| `032-subset_dp.hpp` | Advanced | submaskTransitionDP; setPartitionDP (minimum-cost grouping, witness); assignmentDP (bitmask, witness); restoreMask; binPackingDP (bins and last-bin load per mask) | planned; OI, CPA, ATCODER, CF, LUOGU, LC, LIGHTOJ, CSES, CPH |
| `033-profile_dp.hpp` | Advanced | brokenProfileTiling (domino tilings: a board with blocked cells by profile DP; an obstacle-free board of huge length by transfer-matrix power); dominoTilingCount (Kasteleyn/FKT Pfaffian); rowMaskDP (valid row masks, compatible pairs); brokenProfileDP (generic frontier transition); PlugDP: cycleCount, pathCount, coverCount (bracket encoding), bestCycle (max-weight), bestPath (max-weight); ConnectedGridStates: encode, decode, transitions; PolygonGridStates (hole-free, no vertex contacts): encode, decode, transitions; ColoredGridStates (two-color connectivity): encode, decode, transitions | planned; CPA, OI, EI, MAS, OPENJUDGE, POJ, CSES, LOJ, LUOGU, TIMUS, HDU, UVA; legacy: `OLD/Team Notebook/src/algs.cpp`, `OLD/Team Notebook/src/algsbetter.cpp` (`brokenProfile`) |
| `034-slope_trick.hpp` | Advanced | SlopeTrick: addConst, addLinear, addXMinusA, addAMinusX, addAbs, prefixMin, suffixMin, shift, slide, min, argminRange, evaluate, size, merge; WeightedSlopeTrick (weighted multiplicities): addConst, addLinear, addXMinusA, addAMinusX, addAbs, restrictDomain, prefixMin, suffixMin, shift, slide, clampSlope, bounded, min, argminRange, evaluate, domain, merge, minPlusConvolution; DualSlopeTrick: atZero, domain, addConst, addLinear, addXMinusA, addAMinusX, shift, slide; WeightedSlopeTrick::fromPoints, WeightedSlopeTrick::minPlusConvolutionSegment, WeightedSlopeTrick::merge (batch); DualSlopeTrick::addAbs | partial; [evidence](Docs/034-slope_trick.md); missing: WeightedSlopeTrick::fromPoints, WeightedSlopeTrick::minPlusConvolutionSegment, WeightedSlopeTrick::merge (batch), DualSlopeTrick::addAbs |
| `052-interval_dp.hpp` | Advanced | IntervalDP: solve (cost, merge callbacks), solve (circular, doubled array), restore; matrixChainOrder (cost, parenthesization); huShing (matrix chain, polygon triangulation); mergingStones (linear, circular, witness); optimalBinarySearchTree | planned; OI, LUOGU, UVA, AOJ, DACIN, LEETCODE |
| `061-connected_component_dp.hpp` | Advanced | ComponentDP (elements in sorted order): run (new component, attach to an end, merge, border callbacks); skyscraperCount (JOI 2016: orderings with adjacent absolute-difference sum at most L) | planned; SHOHAG, LOJ, OJUZ |

## Games

| Header | Tier | Operations | Status |
|---|---|---|---|
| `036-game_search.hpp` | Advanced | minimax; negamax; alphaBeta; TranspositionTable: probe; principalVariation; solveExact (terminal-only values); proofNumberSearch (AND/OR game tree, proof and disproof numbers) | planned; OI, SPAGHETTI, PYRIVAL, FOREVERBELL |

## Optimization

| Header | Tier | Operations | Status |
|---|---|---|---|
| `038-heuristic_optimization.hpp` | Advanced | SimulatedAnnealing: run (neighbor, score, cooling, budget), accept, best, geometricCooling (per-step decay), linearTimeCooling (start to end temperature over elapsed time); MultipointAnnealing: run (population size, time budget); hillClimb; restartSearch (time-budgeted multi-start); beamSearch (width, expand, score); beamOptimize1D; beamOptimize2D; LocalSearchDriver: incumbent, iterations; MultiArmedBandit (softmax exploration): play, reward, best; diversifiedLateAcceptanceSearch (DLAS; fitness history length, idle-iteration budget) | planned; OI, CPA, MAS, JHUI, NYA, TOOMER, KACTL |
| `055-fractional_programming.hpp` | Advanced | dinkelbach (integer weights, exact rational); FractionalSelection; zeroOneFractionalSelect (exactly k items); ratioKnapsack (denominator at least W) | verified; [evidence](Docs/055-fractional_programming.md) |
| `064-approximation_algorithms.hpp` | Esoteric | binPackingHeuristic (next fit, first fit, best fit and their decreasing forms); listScheduling (Graham); setCoverConsecutiveOnes (exact, one block per element on an unknown order, via PQTree) | planned; ALGOWIKI, CLRS, EOA, QOJ, YUKI, SPOJ |
| `066-floorplanning.hpp` | Esoteric | slicingFloorplan (slicing tree or normalized Polish expression, minimum area by shape curves) | planned; MEHTASAHNI, UVA, BOJ |
| `068-machine_learning.hpp` | Esoteric | svmTrain (SMO with kernels; Pegasos, linear); collaborativeFiltering (low-rank factorisation, ALS or SGD); frequentItemsets (FP-growth, minimum support); frequentItemsetsApriori (level-wise candidate generation); weightedMajority (deterministic and randomized); perceptron (mistake-driven linear separator) | planned; ALGOWIKI, EOA, CLRS, ITMO, NTNU, CF |
| `070-online_algorithms.hpp` | Esoteric | cowPathSearch (doubling on a line or m rays; randomized) | planned; CLRS, EOA, USACO |

## Optimal Merging

| Header | Tier | Operations | Status |
|---|---|---|---|
| `040-optimal_merge.hpp` | Advanced | huffmanCost; huffmanCostSorted (presorted weights, two queues, O(n)); huffmanTree (parents, depths); huffmanCodes (canonical); karyHuffman (padding); optimalMergePattern (witness); lengthLimitedHuffman (package-merge); huffmanEncode; huffmanDecode (canonical codes, first-code table); adaptiveHuffmanEncode; adaptiveHuffmanEncodeFgk; unequalLetterCostCode (n equally weighted words, letter costs c0 <= c1) | planned; OI, NAVARRO, DADS, MEHTASAHNI, NOWCODER, NTNU, ALGOSPOT, ITMO, LUOGU, UVA, DMOJ, PE, CF |
| `048-alphabetic_tree.hpp` | Esoteric | garsiaWachs (cost, tree); garsiaWachsQuadratic (array scan); huTucker (cost); alphabeticTreeWitness; alphabeticCodeLengths; garsiaWachsSorted (weights with their sorted order given, Larmore-Przytycka, O(n log log n)) | planned; OI, MEHTASAHNI, POJ, OPENJUDGE, KOO, ECN, NOWCODER |

## Other Problems

| Header | Tier | Operations | Status |
|---|---|---|---|
| `057-misc_problems.hpp` | Esoteric | independentSetKnapsack; manhattanWalk (s, t, d); magicSquare (odd n); pokerHandValue; hanoiMoves (n disks, optimal move sequence); hanoiState (peg of each disk after m optimal moves); arrayFromSubsetSums (signed values from the multiset of 2^n subset sums); RubiksCube (3x3x3, 54 stickers): turn (face U, D, L, R, F, B; quarter turns), apply (move string), isSolved, order (repetitions of a move sequence that restore the cube); gameOfLifeStep (one generation on a word-packed bitmap); lightsOut (grid toggle puzzle over GF(2): solvability, minimum presses by first-row chasing); cryptarithm (one solution of a + b = c, lexicographically lowest); frameStewart (4 pegs, Reve's puzzle); wordSquares (symmetric: k-th row equals k-th column); componentHoleCounts (white holes inside each black component, one nesting level) | planned; MAS, CSES, CP4, ENDLESS, TRUNG, THEALGO, TAOCP, YUKI, ALGOWIKI, EOA, HDU, SPAGHETTI, HOS, LEETCODE, OPENJUDGE, EOLYMP, POJ, KATTIS, UVA, ATCODER, ALGOSPOT, ICPC |
| `067-functional_dependencies.hpp` | Esoteric | attributeClosure (attribute set under functional dependencies); bcnfDecomposition (lossless); fourthNormalFormDecomposition (multivalued dependencies) | planned; ALGOWIKI, ITMO |
| `069-model_checking.hpp` | Esoteric | modelCheckEUntilAG (states satisfying E(x U AG y), explicit fixpoints) | planned; ALGOWIKI, BOJ |
| `071-operating_systems.hpp` | Esoteric | bankersAlgorithm (safety check, safe sequence, request grant) | planned; ALGOWIKI, EOA, HDU |

## Cryptography

| Header | Tier | Operations | Status |
|---|---|---|---|
| `062-cryptography.hpp` | Esoteric | md5; sha1; sha256; caesarEncrypt, caesarDecrypt; vigenereEncrypt, vigenereDecrypt; hillEncrypt, hillDecrypt (key matrix invertible mod 26); a1z26Decode; xorCipher (repeating key, self-inverse); morseDecode; diffieHellman (shared secret, prime field); rsaKeyGen; rsaEncrypt, rsaDecrypt; rsaSign, rsaVerify; ecdh; aesEncrypt, aesDecrypt (one block, 128-, 192- and 256-bit keys); desEncrypt; diffieHellmanPublicKey, diffieHellmanSharedSecret | planned; THEALGO, CRANDALL, BOJ, ALGOWIKI, HACKERRANK, NTNU, EOLYMP, OPENJUDGE, QOJ, CODECHEF, LUOGU, LOJ, NOWCODER, LEETCODE, PE, UVA, HDU, KATTIS |
