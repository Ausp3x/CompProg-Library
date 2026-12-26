# 06 Miscellaneous — Notes

These notes hold the rules that the headers of this folder share, and say which folder owns a task that could stand in several. They also say what was left out and why. Read them before you write a header here or propose an operation.

The operations are listed only on the [folder's page](../00-index.md), and the sources in the [list of sources](00-sources.md). These notes leave out the first zero of a header's number: `12` is the header whose name starts with `012`.

## Shared Contracts

### Basic Contracts

The first six items are the common rules of headers `08` to `11`.

- **Sizes and Ranges:** Sizes are below `INT_MAX`, and indices and ranges follow `03-cpp.md`.
- **Inputs:** They are borrowed and never mutated unless a contract says so.
- **Ties and Comparators:** Ties are deterministic but otherwise arbitrary. Comparators are pure strict weak orders, and equality callbacks are pure equivalences. The headers do not assert these obligations.
- **Projections and Predicates:** They are pure and depend on element values, not on addresses or positions.
- **Exceptions:** Callback exceptions propagate, with no rollback once mutation has begun.
- **Cost:** Each bound counts a comparison, projection, copy, move or `Count` operation as O(1).
- **Sequences:** approximate frequency summaries belong to `45`/`46`; `heavyHitters` in `08` is the exact Misra–Gries pass.
- **Intervals:** dynamic interval maps belong to Data Structures `024-interval_set.hpp`. `intervalPartitionAssignment` is the canonical minimum-machine partition (Omission Sweep (2026-11-08)). `intervalUnionMeasure` is the exact interval engine; Geometry `13`'s `segmentUnionLength` stays beside it (decided 2026-10-18, [duplicates.md](<../../00-Guidelines/23-Sweep Ledgers/duplicates.md>), Keeps).
- **Offline Sweep:** parallel binary search and CDQ keep their own rows (`20`, `21`).
- **Cycle Finding:** whole-functional-graph queries belong to Graphs `011-functionalgraph.hpp`.

### Advanced and Esoteric Contracts

- **Small-to-Large:** Row `15` is the canonical merging and DSU-on-tree engine; Graphs `014-tree_algorithms.hpp` supplies subtree layouts and does not duplicate container merging. Amortized bounds include callback costs, and ownership of merged containers is explicit.
- **Hilbert Order:** Row `16` is used by Data Structures `023-range_query_offline.hpp` and also works without Mo; coordinate width and tie order are deterministic.
- **Randomized Algorithms and Hashes:** Rows `18` (algorithms) and `19` (hash families) also state their collision accounting (seeds and failure guarantees: `03-cpp.md`, API Contracts).
- **Parallel Binary Search:** Row `20` returns the first satisfying time per query, or absent. It requires a monotone check and either a reset-and-replay or a rollback update model. `overallBinarySearch` instead splits the answer-value range over a time-ordered list of updates and queries.
- **CDQ:** Row `21` calls `contribute(left, right)` once per split in order (left half, contribute, right half), so DP transitions read final left values; it requires a strict tie order and merge invariants. 2D offline rectangle sums belong to Data Structures `33`.
- **Bitset Optimization:** Row `22` reuses Core `21-bitset` or `std::bitset` for storage and shifts: scalar contest code only, with no second dynamic-bitset engine.
- **Allocator, Memoization, and Rollback:** Allocator (`23`; `deallocate` is a no-op), memoization (`24`), rollback (`42`) and persistent arena (`43`) document reset semantics, alignment, object destruction, state lifetime, stack depth and version lifetime. Side effects are recorded in the undo log before mutation.
- **Exact Cover and SAT:** Exact cover (`25`) enumerates bounded solutions with secondary columns. SAT (`26`) `hornSat` runs in linear time. 2-SAT is Graphs `018-twosat.hpp`.
- **Calendar:** Row `27` uses the proleptic Gregorian calendar (`daysFromJulian` and `julianFromDays` the proleptic Julian one) and timezone-free day numbers.
- **Encoding:** Row `28` rejects overlong UTF-8, surrogates and code points above `0x10FFFF`.
- **Advanced Knapsack:** Row `29` owns value, count and witness variants; grouped, two-resource and `O(n·W)` tree (dependency) knapsack; k-best and optimal-selection counts.
- **Exact and Bounded Weights:** The optimization tables of `29` are exact-weight with `KNAPSACK_UNREACHABLE`, while `kthBestKnapsack` and `countOptimalSelections` count each selection of weight at most `w` once.
- **Subset-Sum Counts:** The 0/1 sharp-P subset sum is Mathematics `12` `subsetSumCount`; `knapsackCountsFps` of `29` adds bounded and unlimited multiplicities under the same prime-modulus condition and is never conflated with Boolean reachability, which is `22`. Meet in the middle is `30`.
- **Meet in the Middle:** Row `30` counts duplicate multiplicities exactly, prunes to the Pareto front only when justified, and documents the memory tradeoff of the four-list split.
- **Digit DP:** In row `31`, memoization keys include every state (position, tight, leading zero, automaton state), and signed intervals follow an explicit policy.
- **Subset DP:** Row `32` documents `O(3^n)` submask costs and reconstruction; Graphs `73` owns the Hamiltonian/TSP API and depends on `32`, never the reverse.
- **Profile DP:** Row `33` states canonical frontier labels, boundary closure and state invariants.
- **State-Space Search:** Row `35` distinguishes exact exhaustion from budget-stopped outcomes and requires admissible lower bounds for IDA*. Explicit-graph engines remain in Graphs, and `043-implicit_graph.hpp` owns implicit BFS and Dijkstra.
- **Game Search:** Row `36` distinguishes solved values from heuristic horizons and documents depth and window semantics.
- **Expression Parsing:** Row `37` reports exact error offsets, supports configurable evaluation domains and never evaluates arbitrary code.
- **Heuristic Optimization:** Row `38` gives no optimality guarantee; seeds replay deterministically and incumbents are retained.
- **Scheduling:** Row `39` records the exchange-argument assumptions of each ordering rule (Livshits–Kladov limits them to linear, exponential and identical monotone penalties). Weighted interval scheduling reuses `09`, flow formulations reuse Graphs, and rooted-tree precedence orders are Graphs `79`.
- **Optimal Merge:** Row `40` handles zero weights, the one-symbol case and ties, using the Data Structures heap engine. Alphabetic (ordered) constraints are `48`, whose claimed `O(n log n)` Garsia–Wachs bound must be verified independently of the OI Wiki wording.
- **External Memory:** Row `44` covers cache-aware and offline algorithms for unusually large input; external sorting is the only sorting variant outside `11`.
- **Sketches and Summaries:** Sketches (`45`) and streaming summaries (`46`) state error, failure probability, memory and adversarial-stream contracts. `slidingWindowDistinct` adapts `45`'s HyperLogLog and `StreamReservoir` adapts `18`. Mergeability is claimed only for KLL, HLL and Count-Min, not GK. Derandomization (backlog row 47) distinguishes deterministic constructions, Monte Carlo repetition and parameterized costs.
- **Interval DP:** `52` interval DP reuses the Mathematics `27` Knuth adapter for the optimal BST.
- **Bracket Sequences:** `53` bracket sequences order lexicographically with `(` before `)` and reuse Mathematics `05` Catalan numbers.
- **K-Best Enumeration:** `54` k-best enumerations are charged `O(k log k)` with an explicit tie order, and `kLargest` is the `std::greater<>` comparator argument of every `kSmallest*`.
- **Fractional Programming:** `55` Dinkelbach takes an oracle maximizing `sum(a - t*b)` and terminates exactly on integer weights by comparing rationals in `lll`.

## Lite Forms

The Lite forms of this folder (`<prefix>-<stem>_lite.hpp`; `03-cpp.md`, Lite Forms) take their input as 0-based `vector<T>`, `T` an integer type of at most 64 bits deduced from the call, and return indices into it.

## Ownership Boundaries

| Folder | What It Owns | What Stays Here |
|---|---|---|
| Mathematics | integer and real binary, ternary and golden-section search (`002-search_algorithms.hpp`); the Monge, Knuth, SMAWK and alien adapters (`027-optimization.hpp`); Josephus (`19`); Sprague–Grundy and retrograde analysis (`25`) | `52`, which calls the adapters and never re-implements them; row 08 `mex`, which the Grundy values of `25` call |
| Data Structures | open-addressing hash maps and sets (`061-hashmap.hpp`); two-heaps running or sliding median and top-k sums (`025-heap_deque.hpp`); histogram and maximal rectangle (`008-monotone_stack.hpp`); Mo and Hilbert-ordered range queries (`23`); exact static range mode (`53`); chain dynamic DP, a `SegmentTree` over a `000-monoids.hpp` matrix monoid, with `fold` carrying the state vector | `16`, which the Hilbert-ordered queries use |
| Graphs | tree DP with updates (`084-dynamictreedp.hpp`); bitset transitive closure (`40`); a minimum-ratio spanning tree (POJ 2728, `dinkelbach` over a dense Prim oracle), which belongs beside `56`/`57` and is planned in GR23's note (user decision 2026-10-24); `14` `subtreeMergeDp`, a different algorithm kept beside `29` (`duplicates.md`, Kept by the Sweep) | Dinkelbach fractional programming (`55`), which Graphs `56`/`57` call; capacity-indexed tree (dependency) knapsack (`29`) |
| Strings | LCS and bitset LCS (`19`) | |

## Row Notes

- **`004-compression.hpp`:** `HashedEncounterCompression` includes `002-customhash.hpp` for its default hash, which makes MI01 a prerequisite of MI02 (MI02 `/finish`, 2026-11-17).
- **`007-permutation.hpp`:**
  - `multisetPermutationRankMod` builds its own factorial and inverse-factorial tables instead of calling Mathematics `PrimeCombinatorics`. Its contract needs only a field where 1..n are units (no prime-modulus test, which `ModIntMini` lacks), and it skips the other tables that structure builds.
  - Row 07 owns `cycleTypeCount`. One-problem compositions of its own operations (`swapRoundSort`, `collectingNumbers`) stay in it (`02-structure.md`, Tiers and Core Order). Both are user decisions of 2026-11-17 (`omissions.md`).
- **`012-enumeration.hpp`:** `forEachLabeledTree` copies the linear Prüfer decoding of Graphs `pruferDecode` (`04-Graphs/014-tree_algorithms.hpp`) instead of calling it. The call would make a Miscellaneous row include the Graphs tree header and its graph, traversal and LCA dependencies, and would build a `Graph` per tree. The copy writes `(child, parent)` pairs into one reused vector.
- **`029-knapsack_advanced.hpp`:** `kthBestKnapsack` and `countOptimalSelections` support bounded multiplicities (a sliding-window fold along residue chains, [029-knapsack_advanced.md](029-knapsack_advanced.md); user decision 2026-10-23, `/finish` audit).
- **`054-kbest_enumeration.hpp`:** `kSmallestSubsetSums` stays beside `kSmallestSortedListSums` as a named special case (`duplicates.md`, Keeps; user decision 2026-10-23, `/finish` audit).
- **`055-fractional_programming.hpp`:** `zeroOneFractionalSelect` uses Eppstein–Hirschberg selection, and its leading Dinkelbach steps are measured in [055-fractional_programming.md](055-fractional_programming.md) (user decision 2026-10-24). MI34's prerequisites are its includes only (C01, DS01, DS05, MI01), with MA01 and MI16 dropped (user decision 2026-10-24).
- **`059-permutation_orders.hpp`:** It includes row 07 for `isPermutation`, `permutationInverse` and `permutationSign`, and row 06 for `BitOps::select`.

## Legacy Obligations

- **Deleted Excerpts:** `OLD/algorithms.cpp` keeps the originals of the deleted `97-Legacy` excerpts `001-random.cpp` (lines 856–870: an old global `rng` without bounds asserts) and `002-customhash.cpp` (lines 872–933: different seeding and pair, tuple and string handling); the active headers supersede both. `OLD/6-Miscellaneous/random.hpp` and `customhash.hpp` and the archived notebook's `OLD/Team Notebook/src/misc/old_random.cpp` and `old_customhash.cpp` archive further versions of the same two families.
- **`FastConv`:** Legacy `FastConv` is an arithmetic transform, not fast I/O, and belongs to Mathematics.
- **Knapsack and Kadane:** Legacy `knapsack01`, `knapsackComplete` and `knapsackMultiple` in `OLD` are accounted for by `13` ([013-knapsack.md](013-knapsack.md)), and legacy `old_kadane.cpp` by `08`.
- **Transfer:** Its provenance is in [2026-09-27-monolith-transfer.md](../../00-Guidelines/History/2026-09-27-monolith-transfer.md).

## Left Out

### Catalog Sweep (2026-10-06)

Left out from the catalogs of the 2026-10-06 sweep ([00-sources.md](00-sources.md#fetched-2026-10-06-catalog-sweep)), with their owners.

**Added:**

- **noshi91 select64:** joined row `06` as `BitOps::select` on 2026-11-08.
- **cp-algorithms largest zero submatrix and the maximal rectangle and maximum square of Nyaan, ei1333, suisen and tko919:** Data Structures `008-monotone_stack.hpp` adopted `maximalHistogramRectangles`, `maximalBinaryRectangles` and `largestBinarySquare` on 2026-11-08.

**Left Out:**

- **cp-algorithms Josephus and Sprague–Grundy:** to the owners in Ownership Boundaries, as for the next two.
- **KACTL DivideAndConquerDP, KnuthDP and TernarySearch:** to the owners in Ownership Boundaries.
- **maspypy exp_search, fibonacci_search, golden_search and binary_search_real_abs_rel:** to the owners in Ownership Boundaries.
- **Library Checker `number_of_subsequences` (distinct subsequence count):** Strings rows `19` and `20` provide `countDistinctSubsequences`.
- **Library Checker `find_linear_recurrence`, `kth_term_of_linearly_recurrent_sequence` and `sum_of_exponential_times_polynomial`:** Mathematics `015-linear_recurrence.hpp` and generating functions.
- **Library Checker `two_sat`:** Graphs `018-twosat.hpp`.
- **cp-algorithms RMQ, Stern–Brocot and games on graphs:** Data Structures and Mathematics owners.
- **KACTL SIMD, Unrolling and FastMod, and Algorithmica SIMD argmin, prefix sum, matrix multiplication and Montgomery:** the Core full profile.
- **OI Wiki Mo variants, 珂朵莉树 and 悬线法:** Data Structures.
- **OI Wiki 有限状态自动机, 计算理论基础, 字节顺序 and 空间优化简介:** expository, with no API.
- **OI Wiki Kahan summation:** Mathematics numerics.
- **OI Wiki 倍增 (doubling) and Nyaan and hitonanode doubling and binary_lifting:** Graphs `011-functionalgraph.hpp`.
- **maspypy anulus_scheduling:** problem-specific, with no reusable family.
- **maspypy, ei1333, suisen and hitonanode monotone minima, SMAWK, LARSCH, Monge shortest path and min- and max-plus convolutions:** Mathematics `27` and `53`.
- **maspypy random_graph, random_polygon, random_matrix and random_monge:** test generators for `09-Contest Testing`.
- **suisen project_selection_problem and k_project_selection_problem, hitonanode combinatorial_opt (matroids, simplex, assignment) and tko919 projectselection:** Graphs and Mathematics.
- **hitonanode tsp (Held–Karp, LKH):** Graphs `073-hamiltonian.hpp`.
- **hitonanode run_length_encoding and suisen run_length_encoder:** Strings `009-runlength.hpp`.
- **Nyaan bitset-find-prev and noshi91 popcount and bit_width:** Core `21-bitset` and row `06` already cover scalar scans.
- **Nyaan and ei1333 cumulative sums and 2D cumulative sums, and suisen cumulative_sum:** Data Structures `005-prefix_sum.hpp`.
- **noshi91 monoid and action adapters:** Data Structures segment-tree policies.

### MI01 and MI02 Re-audit (2026-10-07)

What the re-audit of MI01 and MI02 left out, one reason each. The user added some of it later.

**Added:**

- **`bitReverse`:** by user decision (2026-11-16).
- **`countOnesUpTo`, `permute`/`inversePermute`, `argsort` (row 04), `permutationFromCycles`, `cycleType`, and the linear Myrvold–Ruskey rank:** by user decision (2026-11-17).
- **The compression neighbour queries, counting builds, hashed encounter ids, and 2D compression:** by user decision (2026-11-17, `omissions.md`).

**Left Out:**

- **`randomPermutation(n)`:** `iota` plus `shuffle`. Sampling families are `18`.
- **A faster engine (xoshiro, xorshift):** swapping the engine would break replay of recorded seeds and the standard 10000th-word fixture. MT19937-64 costs a few ns per word, which no contest workload here makes the bottleneck.
- **An incremental compression builder:** see [004-compression.md](004-compression.md), Limits and Handoffs.
- **Dynamic cycles:** they went to Data Structures row 75, now in the backlog.
- **Permutation roots:** they stay with Mathematics 64.

### MI15, MI16, and MI17 (2026-10-08)

What the sweeps of MI15, MI16, and MI17 left out, one reason each. Some of it was added later. The other reasons for row 14 are in [014-cyclefinding.md](014-cyclefinding.md).

**Added:**

- **`forEachSupermask` (row 12):** the MI01/MI02 handoff.
- **Xor-range block decomposition:** it joined row `06` as `BitOps::xorRangeBlocks` on 2026-11-08.
- **`forEachCombinationMaskCoolLex`, `forEachComposition` with `forEachWeakComposition`, and `forEachIntegerPartitionParts` (row 12):** the three items this sweep left out. The last gives exactly `m` parts (Knuth's Algorithm H). They were adopted under the omission rules of 2026-11-08 and 2026-11-10 (MI15 `/finish`, user decision 2026-11-27).
- **The any-`n` vector traversal `forEachCombinationCoolLex` and the rank `combinationRankCoolLex` (row 12):** the mask form is limited to machine words. No cool-lex unrank was asked for (user decision 2026-11-27).
- **`equalPartitionCount` and `signedSumCount` (row 13):** by user decisions in MI16 (2026-11-26).
- **Tower knapsack:** it went to row `39` as `lawlerMoore` (user decisions in MI16, 2026-11-26).
- **The zero-sum two-team knapsack (DMOJ Knapsack 4):** it went to row `29` as `zeroSumKnapsack` (user decisions in MI16, 2026-11-26). Two exact `KnapsackDP` tables also answer it, in O((n + m) * S), S the smaller side's total.
- **`orbitTerm` (row 14):** adopted.

**Left Out:**

- **Partitions into at most `m` parts (row 12):** they are the conjugates of `forEachIntegerPartition(n, m)`, or the union of `forEachIntegerPartitionParts(n, j)` over `j <= m`.
- **The adaptive weight/value/meet-in-the-middle 0/1 dispatcher (row 13):** a lead for `29`.
- **Copy expansion of bounded items, O(W * sum(c_i)) (row 13):** binary splitting dominates it, and a caller gets it anyway by passing `c` items of count 1.
- **Naive complete knapsack, O(n * W^2) (row 13):** dominated by the ascending update.
- **The unrolled two-dimensional table (row 13):** its only extra is reconstruction, which the trace already gives.
- **Hash-map orbit recording, Gosper, the Nivasch stack, Sedgewick–Szymanski–Yao, and distinguished points (row 14):** the reasons are in [014-cyclefinding.md](014-cyclefinding.md).

### MI03 and MI14 (2026-10-08)

What the sweeps of MI03 and MI14 decided, one reason each.

**Added:**

- **The k-machine maximum schedule:** it joined row `39` as `kMachineIntervalSchedule` on 2026-11-08.
- **Offline set intersection:** it joined row `22` as `setIntersectionOffline` on 2026-11-08.

**Left Out:**

- **The all-range inversion table:** Data Structures `59` `rangeInversionTable`.
- **KACTL ConstantIntervals:** Mathematics `02` search.
- **Offline RMQ:** Data Structures `28`.
- **Offline range k-th:** Data Structures `16`/`17` `kth`, and `20` for the parallel-binary-search form.
- **Offline arithmetic-progression adds:** Data Structures `05` DifferenceArray.
- **Partial sort and k-way merge:** `std::partial_sort`. `44` and `15` own merging.

### MI32 (2026-10-08)

Omitted in the 2026-10-08 sweep, one reason each.

**Left Out:**

- **A throttled cached expiry check (row 49):** `expired` costs about 18 ns, and `if ((it & 1023) == 0 && t.expired(limit))` at the call site is one line and keeps the struct stateless.
- **`elapsed<Unit>()` and `operator()` (row 49):** aliases of existing readings.
- **Iteration-count budgets (row 49):** they belong to the heuristic engine `38`.
- **Laps (row 49):** in no reference.
- **`rdtsc` (row 49):** ISA-specific, excluded by the profile.
- **`readVerdict` (row 50):** `readReply()` after `answer` already exits on `-1`.
- **`readBool` and `readCmp` (row 50):** `readReply<string>() == "YES"` at the call site, since protocol tokens vary.
- **Comparator adapters (row 50):** a lambda over `ask`.
- **`readVec(n)` (row 50):** a loop over `readReply`, unconfirmed in sources.
- **A local interactor (row 50):** owned by `09-Contest Testing/05-interactor.py`.
- **A multidimensional index (row 51):** mixed radix, with no 2D contest use beyond `index`.
- **Grid BFS, wall parsing and grid-to-graph (row 51):** Graphs `43`.
- **Chebyshev/Manhattan conversion and king distance (row 51):** Geometry `21`.
- **Knight distance on a finite n x n board (row 51):** BFS, with no closed form in any catalog; the board that ends only at one corner joined row 51 from CSES 3218.

### MI23 (2026-10-13)

Omitted in the 2026-10-13 sweep, one reason each.

**Left Out:**

- **Meldable-heap `merge` (OI Wiki, USACO Guide):** binary heaps cannot meld, and a leftist heap merges only one-sided functions. Treap union gives the same `O(n log n)` total over a merge tree for two-sided functions.
- **`restrictDomain`, `clampSlope` and `minPlusConvolution` on `SlopeTrick`:** they delete or re-rank the far end of a binary heap. `WeightedSlopeTrick` provides them.
- **`breakpoints` and `lines` iteration (SUI):** solution recovery uses `argminRange` with backward clamping, and `SlopeTrick` exposes `left`, `right`, `addl` and `addr`.
- **`slopeAt(x)`:** `evaluate(x + 1) - evaluate(x)` on the integer domain.
- **`clear` (NYA):** assign a default-constructed object.
- **A floating-point `WeightedSlopeTrick`:** splitting real weights at a real `wl` is ill-conditioned under rounding. `SlopeTrick<double>` covers real positions with unit slopes.
- **`DualSlopeTrick::evaluate` and `min`:** conjugate evaluation costs `O(n)`. Use `shift` with `atZero`, or `WeightedSlopeTrick`.
- **`DualSlopeTrick::restrictDomain`:** it deletes the extreme slopes, the far ends of the binary heaps. `WeightedSlopeTrick` provides it.
- **`DualSlopeTrick::merge`:** the conjugate of a sum is the infimal convolution of the conjugates, which binary heaps cannot form. `WeightedSlopeTrick` provides it.
- **TKO's negative-argument sliding maximum:** not convexity-preserving.

### MI18 and MI34 (2026-10-23)

What the 2026-10-23 sweep decided, one reason each. Two further points, settled with the user in the `/finish` audit of that day, stand in Row Notes, `029` and `054`.

**Added:**

- **Modular subset sum (maspypy):** cyclic bitset reachability was adopted on 2026-11-08 into row `22` as `bitsetModularSubsetSum`.
- **Subset-sum counts by cardinality (maspypy `subset_sum_count_by_size`):** adopted on 2026-11-08 into row `30` as `subsetSumCountBySize`.

**Left Out:**

- **`largeWeightSmallValueKnapsack`:** `ValueKnapsackDP` (`13`), since `KnapsackItem::weight` became `lng` (decided 2026-10-23).
- **`fractionalBinarySearch`:** Mathematics `binSearchRealBracket` over `oracle(t) >= 0` (decided 2026-10-23). Exact rational search without a witness is Mathematics `20` `fractionBinarySearch`.
- **The `subsetSumCountFPS` 0/1 form:** Mathematics `12` `subsetSumCount`.
- **`kSmallestSubsetSumsWitness`:** merged into `kSmallestSubsetSums`, since a sums-only form would be a projection of the witness form at the same cost.
- **Mixed knapsack:** a per-item choice of `13`'s recurrences, and generalized items are max-plus convolution (Mathematics `53`).
- **The k-th pair sum by value search and the k-th subset sum by threshold DFS (CF 61211, not read):** k-th value selection is Mathematics `02` `binSearch` over a monotone count, not frontier enumeration.
- **Persistent-heap k-best paths:** Graphs `32`.
- **Minimum-ratio spanning tree:** Graphs (Ownership Boundaries).
- **At-least-k fractional selection:** no catalog states it.
- **The search-free Talent Show DP (USACO forum):** the source gives no correctness proof.
- **Megiddo parametric search:** no reusable contest interface.
- **Maximum average subarray:** `08` `maximumAverageSubarray`.
- **The adaptive 0/1 dispatcher (Nyaan, maspypy):** it would pick among `13` `KnapsackDP`, `ValueKnapsackDP` and `30` `knapsackMitm`, which was adopted on 2026-11-08. It waits as `knapsack01` (SUP26 Re-review below).

### Omission Sweep (2026-11-08)

The 2026-11-08 sweep left out exact duplicates, second implementations and items another row owns (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions). Each handoff names where the candidate is implemented instead.

**Left Out:**

- **`intervalPartitionMachines` in row 39 (CPA):** row 09 `intervalPartitionAssignment` owns it, and it was removed from row 39 (MI28/MI29).
- **`aStar` (consistent heuristic, implicit states) in row 35 (OI):** Graphs row 13 `aStar` owns it.

### SUP26 Re-review (2026-11-10)

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation), its legacy guard and what the user settled on 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). The returned items are in rows `08`, `09`, `12`, `13`, `28`, `29`, `34`, `49`, `51`, `54` and `55` and the new Esoteric rows `57` and `58`; every omission still listed here stands ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).

**Added:**

- **maspypy's ancestor-closed knapsack:** row 29 `treeKnapsack`.
- **Unlabelled trees, which maspypy enumerates:** row 58.
- **The k-th pair product, which AtCoder ABC155 D names:** row 54.

**Left Out:**

- **`knapsack01` (the dispatcher, row 29):** it waits on the legacy-name question (`omissions.md`, Open Questions, MI18/MI34).

### MI02 Sweep (2026-11-16)

Row `04` gained nothing. The adoptions of rows `06` and `07` are recorded in `00-Guidelines/23-Sweep Ledgers/omissions.md` (2026-11-16).

**Added:**

- **The portable scalar `compressBits`, `expandBits`, and `sheepAndGoats` (row 06):** they joined on 2026-11-27 (user decision).

**Left Out:**

- **BMI2 `pdep` select:** ISA-specific, outside the Contest profile.

**Kept:**

- **The O(n^2) Lehmer and rank scans (row 07):** they stay as `*Naive` forms, lighter than the Fenwick ones (user decision 2026-11-16, after the review).

### MI02 `/finish` Sweep (2026-11-17)

User decisions in `omissions.md`.

**Added:**

- **The standalone k-inversion greedy `permutationWithInversions`:** the Esoteric row 60 (user decision 2026-11-17).
- **The Trotter–Johnson order:** the Esoteric row 59.

**Left Out:**

- **A modular or big-integer Trotter–Johnson rank for `n > 20` (row 59):** no catalog names one.

### MI15 (2026-11-26)

The sweep of row `12` found no missing operation.

**Added:**

- **`grayCombinationRank`/`grayCombinationUnrank` and set partitions into exactly `k` blocks (row 12):** the reviewer raised them, and no catalog lists them (user decision).

### Omission Sweep (2026-11-28)

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)).

**Left Out:**

- **The exponential-level cache-oblivious priority queue (MEHTASAHNI):** a second implementation of row 44 `FunnelHeap` with the same transfer bounds (`03-cpp.md`, One API per Operation).
- **Constraint graphs, twin binary trees and other floorplan encodings (MEHTASAHNI):** other encodings of the floorplans that row 66 `slicingFloorplan` and the backlog's `sequencePairPacking` evaluate, with the same packing result (`03-cpp.md`, One API per Operation).
- **Multiplication by constants by shift and add (HACKERS):** the compiler's instruction selection for a constant `*`, the same operation as `*` (`03-cpp.md`, One API per Operation); Mathematics row 76 `shortestAdditionChain` owns optimal chains.
- **Node-weighted online problems (EOA):** a class of problems, not an algorithm or operation, which the survey Method excludes as a generic topic; a named problem from it would come in as its own candidate.

### Omission Sweep (2026-12-22)

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 007, 008, 011, 022, 031, 032, 038, 046, 051, 052, 057, 060, 061, 063, each named in its owning package's plan note or follow-up.

**Left Out:**

- **Bubble, selection, shell and heap sort (OI):** row 11's sorts are faster on every input, and row 11's `smoothsort` already sorts in place, so none meets a Priority reason (`01-principles.md`). The round counts CSES asks of bubble sort joined row 11.

### SUP26 Limits Recheck (2026-12-22)

One operation joined row 009.

**Added:**

- **`shortestIntervalTransversal` (Codeforces 1227A, row 009):** the case on a line of the backlog's `shortestTransversal` (section 03-Geometry).

### Omission Sweep (2026-12-25)

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 008, 009, 013, 014, 016, 018, 028, 031, 032, 033, 039, 051, 052, 054, 057, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 31 candidates or leads went to the backlog.

**Added:**

- **`orbitFold` (row 014):** a user exception. AtCoder ABC179 E asks only the sum of the first k states, and the two libraries that fold any associative operation are leads (user decision 2026-12-25).

## Backlog

Restructure R3 (SUP38, 2026-12-15) moved 300 of this folder's planned or missing operations to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 06-Miscellaneous ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)), under `01-principles.md` (Completeness) and `09-sources.md` (Scope Matching); five returned on 2026-12-18 ([00-sources.md](00-sources.md#returned-from-the-backlog-2026-12-18-user-decision)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
