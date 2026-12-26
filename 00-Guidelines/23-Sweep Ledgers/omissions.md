# Omissions

This list holds gaps that the command `/omission-sweep` found. A gap is an operation that a contest site or library has and this library lacks. Read Recorded Decisions before you propose an operation, because it may have been settled already. What a folder left out, with the reasons, is in its `Docs/00-notes.md`.

Planned work is cut into packages, and each package looks after certain files. A sweep writes one section for each package whose files have gaps. Its table has these columns:

- `Id`: a short name and number for the gap
- `Operation`, `Row`: what is missing, and the file it belongs to, which is a row in its folder's `00-index.md`
- `Purpose`, `Sources`: what it is for, and who has it
- `Decision`, `Reason`: adopt, omit, or `ask`, and why. Each `ask` waits for the user and stands under Open Questions too

A gap that needs a new file stands in a table under New Rows. Its other columns are the proposed name of the file (`Proposed header`), how common its task is (`Tier`), and who would write it (`Owner`).

Then `/omission-sweep apply` moves the decided gaps into rows, packages, and folder notes, and deletes them here. So there may be no such section now.

## Recorded Decisions

The user decided each item unless its line names the maintainer or a contributor, who may record a slower-algorithm exception (`01-principles.md`, Priority). The items are binding, and only the user changes them.

- 2026-12-25, Library Checker profile scan apply (user decisions on its 12 open questions; rows, plan notes, follow-ups and backlog applied the same day, each folder's `Docs/00-notes.md`, Omission Sweep (2026-12-25)):
  - `TruncatedMatroid` and `RestrictedMatroid` join Data Structures row 046 and `EvalLinkForest` row 029.
  - `OfflineDynamicConnectivityPotential` joins Graphs row 026 as a composition over `RollbackWeightedDSU`.
  - `matroidPartition` gets a named form with lower and upper class sizes in Graphs row 048, beside the plain one.
  - `travelingSalesman` and `minimumHamiltonianPath` (Graphs row 073) promise the lexicographically smallest optimum.
  - `quadraticMinOnInterval`, `quadraticMaxOnInterval` and `linearInverseMinOnInterval` join Mathematics row 017.
  - `lowerLargestElements` joins Miscellaneous row 008, `streetGridDistance` row 051, `scheduleMaximumTasks` row 039 beside `mooreHodgson`, and `blockAndWholeCyclicShifts` the Esoteric row 057 instead of row 008.
  - Strings row 018 gets `optimalStringAlignment` and `damerauLevenshtein` with four costs, the second for 2 transpose >= insert + delete.
  - `orbitFold` joins Miscellaneous row 014 for any associative operation, an exception, since the judge problem asks only the sum (AtCoder ABC179 E) and both libraries with the fold are leads.
  - After the independent check of the same day (user decision): `ImplicitKaryTree::countAtDistance` (Graphs row 007) is planned for any arity, a recorded exception, since its only counted source, ATCODER abc321_e, asks the binary tree.
- 2026-12-25, Library Checker profile scan (user decisions): what an AI-assisted library held before its first AI sign counts as a source if it had been public for a year, any single sign is enough, and a contributor's own library is no source (`09-sources.md`, Scope Matching). Of the scan's rows, 12 are adopted on such an older version, 46 go to the backlog for want of one, and 5 because only a contributor's library has them.
- 2026-12-22, RE05 index re-read (user decisions): `ImplicitRedBlackTree::maxRight` (Data Structures row 020, leaving the backlog) and `PiecewiseConstantSlide::min`, `max` over a range (row 071) are adopted as exceptions, since no contest source has them in that form. OI Wiki's bubble, selection, shell and heap sort and `Fenwick::maxRight` with the end index in its predicate stay out. The rest of what RE05 decided alone is confirmed ([00-index-reread.md](Docs/00-index-reread.md), User Decisions).
- 2026-12-21, DS11 (user decisions; the SUP26 open question on the rollback convex hull trick, and the package's completeness sweep):
  - `RollbackCHT` joins row 22, faster than `LiChaoTree` and `LiChaoTreeCompressed` with `UNDO` on the Harbingers tree DP by 1.5 to 6.6 and 3.6 to 13 times and leaner (`02-Data Structures/Docs/022-convexhulltrick.md`, Benchmarks).
  - `PerMonotoneCHT`, `MonotoneCHT::merge` (back from the backlog), the parabola wrappers and the smallest-id tie rule of `LiChaoTreeCompressed` join rows 21 and 22.
  - `StaticSegmentCHT` joins row 22 on its measured crossover (decided alone under the user's instruction to keep it only on a measured win).
  - The k-th best line at a point becomes planned Esoteric row 080 (package DS67).
- 2026-12-20, Omission Sweep 05 apply, Mathematics (user decisions; rows, plan notes and follow-ups applied the same day, `05-Mathematics/Docs/00-notes.md`, Omission Sweep (2026-12-20)):
  - No named Tonelli–Shanks, since `kthRootModPrime(a, 2, p)` answers sqrt_mod; row 034 adopts `eisensteinNormCount` on OI Wiki.
  - `prevPrime` joins row 007 for 3 <= n <= 2^64 and `prevPrime128` row 036 for n <= 2^128, on SPOJ PAGAIN, PAGAIN2 and PAGAIN3 (the last two placed by the user).
  - split-FFT `convolutionArbitraryModSplitFft` reopens as a follow-up on MA06, kept only on a measured crossover.
  - Row 052 keeps its fast composition beside Core Poly `compose`.
  - No `fpsPowBinary` in row 014, since `polyPowMod(a, k, x^n)` answers it.
  - Row 032 keeps Zhou's `dirichletConvolutionPrefixFft` beside the n^(2/3) method with their crossover recorded.
  - `necklaceCount` joins row 040 as a composition.
  - `schurCohnTest` joins row 029 (open unit disc, real coefficients, SPOJ KMSL4B).
  - `connectedComponentsBySubset` leaves row 066 for Graphs 053.
  - `toeplitzSolve` stays in Core Matrix and joins row 044 too, while `hankelSolve` stays in the backlog.
  - `implicitMidpoint` (wider) joins row 068, `piHexDigit` (leaner) row 063, `beattySum` (cp-algorithms) row 055, `entropy` with `conditionalEntropy` (ITMO) row 026, `symmetricGroupConvolution` (to-omer) row 065, and `minMaxInclusionExclusion` row 012.
  - `gaussNewton` (row 069) and `ReedSolomon::decodeFft` (row 056) are planned and kept only if lighter or on a measured crossover.
  - Mathematics gets its own `leastSquares` in row 016 (`02-structure.md`, Tiers and Core Order) with `linearRegression` in row 026 calling it.
  - Row 064 keeps `Permutation` as a wrapper calling Miscellaneous row 07.
  - The user asked to review the identities left out as identities: `vandermondeConvolution` joins row 012, and `orderOfPower` and `quadraticNonResidue` join row 011, which empties those omissions.
  - `floorProduct` stays in row 055, defined as LOJ 6440's sum of A^x B^floor((P x + R) / Q).
- 2026-12-19, RE01 omission sweep (user decisions): kineticheap:1 `LinearAddMinSegmentTree::max (range)` joins row 045 on BZOJ 2388 as read on the acm.taifua.com mirror, leaving the backlog; kineticheap:6 makes `KineticSegmentTree` generic over an s-alternating function type `F` with a crossing-time oracle (CNOI 2020 §3); kineticheap:10 `KineticMaxSubarraySqrt` and kineticheap:11 `MaxSubarrayGlobalAdd` (signed adds) join row 045 on the Luogu P4118 and P5073 statements the user placed; the four decisions made while the user was away (kineticheap:11 to ask, kineticheap:12 kept only if lighter, geometry3d:22 adopted, `Sphere3` contains and locate to the backlog) stand.
- 2026-12-18, backlog returns (user decision, asked after SUP46):
  - 21 operations return from [backlog.md](backlog.md) to their rows as planned operations although no contest source asks for them exactly, as general forms of asked cases or, for two, as contest-useful forms with no source found.
  - Each folder's `Docs/00-sources.md` lists them under Returned from the Backlog with the asked case and its source.
  - Data Structures: OnlineRangeInversions with repeated values, MovableDSU, DynamicSegmentTree2D, DynamicLazySegmentTree::meld, DynamicLazySegmentTreeBeats.
  - Graphs: TreePathXorBasis pathBasis and pathContains, directed MaxFlow::isMinCutUnique, mandatoryOnShortestPaths for edges, weighted shortestPathLexicographic, mstWeightChange, weighted cactusDiameter.
  - Mathematics: infiniteTetrationMod for any base, lcmMod.
  - Miscellaneous: brokenProfileTiling with blocked cells, circularIntervalCover with nested arcs, dynamicInversionCount (replacing inversionCountDeletions), DancingLinks::count, Zobrist::multisetHash.
  - Strings: overlapMatrix, GeneralizedSuffixArray::documentOf, occurrenceCountInRange.
  - Declined in the same round, staying in the backlog: commonSubstringCounts and runWithStack (covered by longestCommonSubstringAtLeast and bootstrap), lexicographicMinAdjacentSwaps, postDominatorTree, bijectiveBaseEncode and Decode, maxWeightInDisk; every other backlog row stays too.
  - The owning packages implement them; a verified row turned partial.
- 2026-12-12, MA28 Mathematics row 40 (user decision; `10-decisions.md`, Blindspot Check, Orphaned Candidates): maspypy `composition_f_x_plus_1x` and `schroder` (iterated composition, yukicoder 3621) go to restructure R3's backlog with their leads; FLINT `acb_modular` and `acb_theta` (row 62's family) and Kattis "towers" `powerTowerCompare` on its bounded domain are candidates too. Done: in the [backlog](backlog.md) since SUP38 (2026-12-15). Since 2026-12-22 (RE05, confirmed by the user the same day) maspypy's two files are back in Mathematics row 40.
- 2026-12-12, unowned handoffs (user decision; `10-decisions.md`, Blindspot Check, Orphaned Candidates):
  - The handoffs recorded before 2026-11-08 that no row lists, CSES functional-graph counting (Graphs notes, to Mathematics), a tree-path rolling hash (to Strings), maspypy tree-adjacency characteristic polynomials and annulus or tree walk generating functions (to Mathematics), hitonanode `convolution_on_tree` and `basepolyhedron`/`convex_sum` (to Graphs), `mcrt` with a modulus per equation (Mathematics row 49 `modularSolve` takes one), go to restructure R3's backlog with their leads, with no separate sweep.
  - Done: in the [backlog](backlog.md) since SUP38 (2026-12-15).
  - Since 2026-12-22 (RE05, confirmed by the user the same day) these are back in their rows, except `convex_sum`, which Mathematics row 27 already answers.
- 2026-11-28, placed sources (user decision): the sources the user placed for the catalog survey are sampled now and every candidate applied under the rules of 2026-11-27 below, checked by one agent per folder and confirmed by a second ([00-catalog-survey.md](Docs/00-catalog-survey.md), What Was Applied? (2026-11-28)). Replaced in part by restructure R3 (2026-12-15; `10-decisions.md`, 2026-12-11 Completeness over Contest Catalogs): only contest catalogs add operations now, and the operations this entry added that no contest catalog asks for exactly moved to the [backlog](backlog.md).
- 2026-11-27, catalog survey (user decisions, replacing the same day's choice to defer them to the next sweep):
  - Every candidate of [00-catalog-survey.md](Docs/00-catalog-survey.md) is applied now under Apply, checked by one agent per folder and confirmed by a second; verified owners stay verified with a follow-up.
  - The out-of-contest-scope candidates (cryptographic hashes, classical ciphers, check digits, Jaro–Winkler and phonetic codes, k-means, ant colony, ellipsoidal geodesics, Quine–McCluskey, Knuth–Bendix, LFU cache, the date of Easter) join as Esoteric operations in algorithmic form.
  - Portable bit compress, expand and sheep-and-goats (*Hacker's Delight* §7-4, §7-5, §7-7) join the Miscellaneous bit row as scalar code, which ends the BMI2 `pdep`/`pext` omission of 2026-11-17 below, whose reason the survey contradicted.
  - The auction algorithm joins the assignment row as planned, kept by its package only on a measured crossover (`01-principles.md`, Priority).
  - Priority exception: structures whose only gain over a kept operation is space (the RRR, hybrid and Elias–Fano bitvectors, directly addressable codes, coded integer vectors, the succinct permutation, the sorted-integer stack and the k²-tree) join as Esoteric operations, a memory gain counting as more capable when a judge memory limit binds.
  - The planar Gomory–Hu tree joins the Gomory–Hu row, kept only on a measured crossover, which withdraws the GR13/GR27/GR32 omission ("research level").
  - The catalog rule of `09-sources.md` and the `plan.py follow-up --done` refusal stand as written.
  - Replaced in part by restructure R3 (2026-12-15; `10-decisions.md`, 2026-12-11 Completeness over Contest Catalogs): only contest catalogs add operations now, and the operations this entry added that no contest catalog asks for exactly moved to the [backlog](backlog.md).
- 2026-11-27, GE02 follow-ups (user decision, a Priority exception): `005-closestpair.hpp` keeps `closestPairSimple` (KACTL's ordered-set sweep) beside `closestPair`, and `007-rotatingcalipers.hpp` keeps `minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` (Freeman–Shapira, `O(n^2)`) beside the calipers' rectangles, each with the full contract of the operation it shadows though not half its lines with dependencies counted (grab: 130 of 148, and 147 of 162) (`03-Geometry/Docs/00-notes.md`, GE02 Re-audit Decisions).
- 2026-11-26, MI16 `/package` research (user decisions): row 13 adds `equalPartitionCount` (CSES 1093, unordered equal-sum splits) and `signedSumCount` (cp-algorithms' target-sum practice task), named compositions over `KnapsackCounts`; tower knapsack (AtCoder EDPC X), the weighted on-time jobs problem, joins planned row 39 as `lawlerMoore` beside `mooreHodgson` instead of row 13. At `/finish`, DMOJ Knapsack 4 (two teams of equal total weight, maximum signed value) joins row 29 as planned `zeroSumKnapsack` (random item order, DP window O(sqrt(n) * W) around zero) for MI18/MI34, beside `pisingerSubsetSum`.
- 2026-11-22, `/tidy` (user decision): Graphs row 20 `MinCostFlow` gains `maxCostFlow` under `missing:`, sourced by CF 884F as seen through a third-party library; GR09 reopens and chooses between the member `MinCostFlow::maxCostFlow` and a free function. This settles GR09's half of the GR07/GR10/GR11/GR09 open question.
- 2026-11-22, `/tidy` (user decision): `convexHullMelkman` drops its `keep_collinear` policy, which closes the 2026-11-12 exception below. GE01 reopens to remove it from the code, row 04's Operations cell and the Limits of `03-Geometry/Docs/004-convexhull.md` together; done 2026-12-20.
- 2026-11-17, MI02 `/finish` (user decisions, after the user asked for strong omission reasons and three fresh `@researcher` sweeps):
  - Row 04 adds `argsort`, `compressCounting` and `stableRanksCounting` (each kept only on a measured crossover against its sorting form), `compressPoints` and `HashedEncounterCompression`.
  - Row 06 adds `countOnesUpTo` (W <= 64, 128-bit result) and `countLeadingSignBits`.
  - Row 07 adds `cycleType` (counts a[k]), `permutationFromCycles`, `permute`, `inversePermute`, `swapRoundSort` (CSES 1698), `collectingNumbers` (CSES 2216), `permutationRankLinear`/`permutationUnrankLinear` (Myrvold-Ruskey) and `cycleTypeCount`/`cycleTypeCountMod`.
  - New Esoteric row 59 `trotterJohnsonRank`, `trotterJohnsonUnrank`, `nextTrotterJohnson` and Even's plain-changes enumerator `forEachTrotterJohnson`.
  - New Esoteric row 60 `permutationWithInversions` (CSES 2214, a standalone greedy rather than a composition of row 07).
  - `HashedEncounterCompression` takes its map as a template parameter, default `unordered_map<T, int, Hash>` because a `HashMap` default would make MI02 and DS49 prerequisites of each other, with `HashMap<T, int, Hash>` passable.
  - Data Structures `SortedVector` gains `minGeq`, `maxLeq`, `minGt`, `maxLt` (DS01/DS02's file, fixed here with the user's yes).
  - Handoffs: Third Permutation (CSES 3422) to row 57 (MI37/MI38), Mahonian numbers (CSES 2229) and the multiset k-permutation count (VERN) to MA26/MA41/MA52, `forEachPairing` (VERN) to MI15/MI16/MI17, dynamic cycles under swaps to the new Esoteric Data Structures row 75 (DS62).
  - Still omitted, with strong reasons: BMI2 `pdep`/`pext` (ISA-specific, and no catalog names a portable compress/expand), k-th roots (Mathematics 64), inversion count (row 08), counting sort (row 11), rank/select bit vectors (`SuccinctBitVector`), Gray and combination sequences (row 12), exact real bisection (Mathematics), incremental compression builders (a form of `rebuild`), branchless lower bound (an implementation detail).
- 2026-11-16, MI02 `/package` research (user decisions): row 06 `BitOps` adopts `xorSubmaskLowerBound` (maspypy), `bitReverse` (maspypy `my_template`; the earlier omission reason was false), `clearLowBit`, `clearTrailingOnes`, `setLowestZero` (cp-algorithms), the Bit Twiddling Hacks items outside the sweep catalogs (`rank`, `mortonEncode`/`mortonDecode`, `signExtend`, `mergeBits`, `swapBitRanges`, the byte tests `hasZeroByte`, `hasByteEqual`, `hasByteLess`, `hasByteGreater`, `hasByteBetween`) and, on the user's request for anything else missed, `nextSubmask`, `prevSupermask` and `prevCombination`, which complete the stepping pairs; row 07 adopts `multisetPermutationRankMod(values, target)` in the general Codeforces 1648C form (arrangements of a multiset below an arbitrary target, modulo a prime).
- 2026-11-16, MI02 `/package` (user decision, SUP26 open question): row 07 gains `distinctPermutationCount(values, out)`, the number of distinct arrangements of a value list (OI Wiki 多重集的排列数, CSES 1715), exact in `ulng` or false, a named composition over `multinomialExact`; the removed name `multisetPermutationCount` is not revived.
- 2026-11-16, MI02 `/package` review (user decision): row 07 keeps the O(n^2) Cantor scans as `permutationLehmerNaive`, `permutationFromLehmerNaive` and `permutationRankModNaive`, lighter than the Fenwick forms (no Fenwick dependency; `01-principles.md`, Priority), after `@reviewer` found the earlier omission reason ("dominated") wrong under the Contest profile.
- 2026-11-15, GE23 `/package` research (user decisions): `Triangle2` gains the exact `circumcenter`, `circumradius2` (CGAL `circumcenter`, `squared_radius`) and `orthocenter`; `Triangle2::circumcircleLocate` (CGAL `side_of_bounded_circle`) stays with row 36 `sideOfOrientedCircle` (`03-Geometry/Docs/00-notes.md`, GE23 Completeness Decisions).
- 2026-11-14, GE02 `/finish` (user decision, a Priority exception): `005-closestpair.hpp` keeps `closestPairNaive`, `closestPair3Naive` and `minimumPerimeterTriangleApproxNaive`, and `007-rotatingcalipers.hpp` keeps `farthestPairNaive`, as all-pairs (all-triples) scans beside the fast forms. Each is under half its fast form's own lines but not half with dependencies counted (grab: 112 of 148, 112 of 158, 94 of 124 and 121 of 163 lines), as row 12's `reportIntersectionsNaive` already is (`03-Geometry/Docs/00-notes.md`, GE02 Re-audit Decisions).
- 2026-11-14, GE23 (user decision, SUP26 open question): `TriangleApprox` gains the members `circumcircleApprox(out)` and `incircleApprox(out)`, wrappers in the type's member context calling the `006-circle.hpp` operations of the same names (hitonanode, suisen); the removed legacy names `circumcircle`, `incircle` stay out.
- 2026-11-13, MA01 `/finish` (user decision, a Priority exception): `003-equation_solvers.hpp` keeps `residueShortestPathDijkstra` beside the round robin `residueShortestPath`, slower and lighter (14 lines against 18, short of the half-the-lines test) and the textbook form of 同余最短路 (`05-Mathematics/Docs/00-notes.md`, MA01 Research Decisions).
- 2026-11-12, DS02 `/finish` (user decision 2026-11-12): row 07 owns the offline ordered multiset, a Fenwick over `CoordinateCompression` ranks of a fixed universe (maspypy `ds/pbds.hpp`), built in that run as `OrderedMultiSetOffline`; row 11 does not.
- 2026-11-12, GE01 `/finish` (user decision to adopt `convexHullMelkman`'s `keep_collinear`, recorded as a slower-algorithm exception while the user was away, on their instruction to decide and log): the policy returns `convexHull(p, true)` on simple chains and measured 1.1 to 1.3 times slower than it on the star polygon (`03-Geometry/Docs/004-convexhull.md`, Benchmarks), a measurement taken after the decision. Closed 2026-11-22: the user dropped the policy (above).
- 2026-11-10, SUP26 `/finish` (user decisions): the NetworkX families left out of Graphs (communities, link analysis, similarity, summarization, small-world, structural holes, swaps, node classification) join planned row 97; the CGAL Spatial Sorting, Polygon Repair, Snap Rounding and Interval Skip List families stay joined to the planned rows that own their tasks (Geometry 28, 30, 33, Data Structures 68) instead of new Esoteric rows; a one-problem item that composes a row's own operations stays in that row, a standalone one goes to an Esoteric row (`02-structure.md`, Tiers and Core Order).
- 2026-11-10, SUP26 re-review (user decisions):
  - Every omission recorded before 2026-11-08 is re-read under the 2026-11-08 rule and its legacy guard, those left out only as rare, one-catalog, low-value or of no contest use included (Completeness first, the Esoteric tier holding the rare ones; `08-Python`'s low PyPy value stays a reason).
  - The 2026-10-28/29 confirmations of the GR13, GR27 and GR32 omissions yield to the 2026-11-08 adoption of compositions and wrappers.
  - The CGAL families the 2026-09-27 Geometry audit excluded return as planned Esoteric rows owned by new research packages, whose completeness research fills in the operations.
  - SUP26's item-level questions go to the ledgers' Open Questions and their owning packages settle them.
- 2026-11-08, SUP23 omission sweep 02–07 (user decisions):
  - Every candidate is adopted except exact duplicates or second implementations and items another row owns, which are omitted with their reasons in the folders' `Docs/00-notes.md` (Omission Sweep (2026-11-08)).
  - Compositions and wrappers are adopted, including Esoteric items no contest catalog shows, which go to new research packages when no planned owner fits.
  - `Unicyclic: distance` (answered by `CactusDecomposition: distance`), `palindromicLength` (row 13 owns it) and random graph generators (`09-Contest Testing`) become handoff notes, not omissions.
  - Geometry's scope widens past the 2026-09-27 exclusion of molecular surfaces, mesh generation and cartographic simplification.
  - Presorted-input fast paths are named forms (`convexHullSorted`, `halfplaneIntersectionSorted`, `huffmanCostSorted`: a presorted input has the same argument types, so the form needs its own name, as caller precomputation does under `03-cpp.md`, One API per Operation).
  - A second listing of an operation: a pure rename is dropped; a wrapper on another type or in another folder stays and calls the owner's implementation (`coefficientExtraction`, `Permutation`, Geometry `kineticTournament`, `GF2k::carrylessMultiply`, row 44 `determinantPolynomialMatrix`, `burnsideCount` beside `burnsideOrbitCount`); the same function listed twice keeps only its owner (Claude's reading of that decision for `primitiveRoot`, `isSquareFree`, `pathCompositeSum` and the Graphs row 48 matroid types; the user may revise it).
- 2026-10-25, user decision (a Priority exception, recorded 2026-11-05): `09-infint.hpp` keeps Schönhage–Strassen as a tested multiplication backend that dispatch never selects, for completeness (`01-Core/Docs/00-notes.md`, Integers).
- 2026-10-19, suffixtree:3: `011-suffixtree.hpp` adopts a node-returning `lca` (O(1) through the LCP RMQ argmin and a split-to-node map, as ecnerwala `get_split`), rather than composing `lce` and `weightedAncestor`.
- 2026-10-19, `007-suffixarray.hpp`: the default constructor builds through `sais` (generic `T` through `compressAlphabet`); the static builder `SuffixArray<T>::doubling(s, with_rmq)` keeps prefix doubling (a different algorithm and row 12's independent oracle); a small-input dispatch only if the package measures a real crossover.
- 2026-10-19, refinement (ST03): symbol ranges with `max - min < max(4n, 256)` (bytes included) are shifted by the minimum in `O(n)` instead of going through `compressAlphabet`; sparse ranges still use it.
- 2026-10-19, suffixtree:2 reversed: `011-suffixtree.hpp` adopts an O(1) `suffixLink` (links precomputed at build time by an offline LCA pass) and `weightedAncestors`, an offline batch in O((n + q)·α(n)); the online `weightedAncestor` stays O(log n).
- 2026-10-19, 07-Strings (user decision): a new Esoteric row, an O(1)-query weighted-ancestor structure for suffix trees built on `SuffixTree` (GLN 2014, or the simpler CPM 2021 structure if confirmed): build, query, and a benchmark against row 11's jump pointers.

## Open Questions

Left by the SUP26 re-review (2026-11-10) for the owning packages, which put them to the user before implementing (user decision 2026-11-10).

- **DS04/DS05/DS06/DS47** `applyXorRange` (row 72) needs row 12's internals: a recorded copy or a member hook? maspypy `IntervalsFast` (FastSet backend on [0, n)): keep it for a bounded universe with a benchmark?
- **MI18/MI34** an item whose Operation-names form is a removed or legacy name, which the SUP26 guard forbids: Miscellaneous row 29 `knapsack01` (a dispatcher over the row's 0/1 knapsack algorithms; `OLD` has a `knapsack01`): return it under that name, under another, or not at all? Not in its row until settled.
- **GE03/GE24/GE25** row 11: keep the decomposition Minkowski sum beside `minkowskiSumReducedConvolution` only with a measured crossover (CGAL: faster with many reflex vertices)?
- **GR07/GR10/GR11** row 18 `TwoSat::answerLexicographic`: is HDU 1814's loose "minimum sequence" wording enough of a source? It is not in the row until settled. It waits in the backlog since 2026-12-25, when a library that is only a lead was found to have it.
- **GE04** row 12 `firstSelfIntersection`: a composition over `anyIntersection` with collinear overlaps, or a standalone one-problem algorithm in Esoteric?

