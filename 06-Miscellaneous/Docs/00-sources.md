# 06 Miscellaneous — Sources

This list names the sources that were read for this folder, with the date and what each one gave. Open it to see where an operation comes from, or to check what was really read. What was left out, with the reasons, is in [00-notes.md](00-notes.md).

Each dated section is one reading, oldest first. Sweep means here a search of many contest sites and libraries for missing operations. A short name in capitals, such as `KACTL`, is a key. It stands for one source, which [09-sources.md](../../00-Guidelines/09-sources.md) names under Source Keys. A number such as `012` is a row of the folder's [inventory](../00-index.md). `Filed Copy` names the saved file under `95-Resources`.

Row `03` of this folder, fast input and output, is now `23-fastio.hpp` in `01-Core`, whose [source list](../../01-Core/Docs/00-sources.md) continues it. Where `03` stands below, it means that former row.

## Source Keys

The keys are the library's (`00-Guidelines/09-sources.md`, Source Keys). Rows `03` (fast I/O) and planned `17` (advanced fast I/O) moved to `01-Core/23-fastio.hpp` on 2026-11-01 (C04).

## Read 2026-09-27 (Inventory Audit)

The 2026-09 audit read OI Wiki pages and compared cp-algorithms, CSES, Library Checker, OI Wiki navigation and the Japanese library catalogs.

- **Pages:** knapsack, digit DP, state DP, plug DP, dynamic DP, slope trick, IDA*, alpha-beta, job ordering, expression parsing, majority candidates, Garsia–Wachs and annealing.
- **Conflict:** the Garsia–Wachs page has conflicting complexity wording (the `48` contract in [00-notes.md](00-notes.md)).
- **Inspections of Each Package:** dates, page revisions and read scopes are in the evidence documents [001-random.md](001-random.md), [002-customhash.md](002-customhash.md), [23-fastio.md](../../01-Core/Docs/23-fastio.md) (row `03` until 2026-11-01), [004-compression.md](004-compression.md), [006-bit_operations.md](006-bit_operations.md), [007-permutation.md](007-permutation.md), [008-sequence_algorithms.md](008-sequence_algorithms.md), [009-interval_algorithms.md](009-interval_algorithms.md), [010-offline_queries.md](010-offline_queries.md), [011-sorting_selection.md](011-sorting_selection.md), [012-enumeration.md](012-enumeration.md), [013-knapsack.md](013-knapsack.md) and [014-cyclefinding.md](014-cyclefinding.md). The timestamps for scripts are in [research-sources.json](../../00-Guidelines/Ledgers/research-sources.json).
- **Independent Code:** code in every verified header was written independently from the mathematical recurrences. No external source text was adapted.

## Fetched 2026-10-06 (Catalog Sweep)

| Source | URL | Used For |
|---|---|---|
| Library Checker problem repository (category directories) | https://github.com/yosupo06/library-checker-problems | Category list; the judge home page itself renders only client-side and listed no problems |
| Library Checker `sample` | https://github.com/yosupo06/library-checker-problems/tree/master/sample | `aplusb`, `many_aplusb`, `many_aplusb_128bit` confirm `03` 128-bit integer I/O |
| Library Checker `other` | https://github.com/yosupo06/library-checker-problems/tree/master/other | `longest_increasing_subsequence` (`08`); linear recurrences and 2-SAT are owned by Mathematics and Graphs |
| Library Checker `enumerative_combinatorics` | https://github.com/yosupo06/library-checker-problems/tree/master/enumerative_combinatorics | `sharp_p_subset_sum` kept as the FPS-count lead in `29`; `number_of_subsequences` not adopted ([00-notes.md](00-notes.md#catalog-sweep-2026-10-06)) |
| cp-algorithms index | https://cp-algorithms.com/ | DP, combinatorics, numerical, miscellaneous and schedules article lists: knapsack, LIS, broken profile, bracket sequences, 15-puzzle, MEX, scheduling, annealing, tortoise-hare |
| cp-algorithms balanced bracket sequences | https://cp-algorithms.com/combinatorics/bracket_sequences.html | Operations of `53`: balance check, count, next, all, rank, kth, multiple bracket types |
| cp-algorithms scheduling on one machine | https://cp-algorithms.com/schedules/schedule_one_machine.html | `39` penalty orderings and the Livshits–Kladov limitation |
| cp-algorithms scheduling on two machines | https://cp-algorithms.com/schedules/schedule_two_machines.html | `39` Johnson's rule |
| cp-algorithms deadlines and durations | https://cp-algorithms.com/schedules/schedule-with-completion-duration.html | `39` heap-based deadline schedule |
| cp-algorithms 15 puzzle | https://cp-algorithms.com/others/15-puzzle.html | `35` parity solvability criterion |
| KACTL `content/various` | https://github.com/kth-competitive-programming/kactl/tree/main/content/various | BumpAllocator/SmallPtr (`23`), FastInput (`03`), FastKnapsack (`29`), IntervalCover (`09`), LIS, TernarySearch (Mathematics); IntervalContainer is Data Structures `24` |
| KACTL `content/combinatorial` | https://github.com/kth-competitive-programming/kactl/tree/main/content/combinatorial | IntPerm (permutation rank/unrank, `07`); multinomial is Mathematics |
| OI Wiki 杂项 (misc) | https://oi-wiki.org/misc/ | Discretization, two pointers, offline, CDQ, parallel binary search, Mo variants, fractional programming, randomization, hill climbing/annealing, expression evaluation, job scheduling, majority, Garsia–Wachs, 15-puzzle, Josephus, Kahan summation |
| OI Wiki 动态规划 (dp) | https://oi-wiki.org/dp/ | Knapsack basic/advanced, interval DP, state compression, digit DP, plug DP, dynamic DP, slope trick, WQS |
| OI Wiki 背包 DP 进阶 | https://oi-wiki.org/dp/knapsack/advanced/ | `29`: generalized items, group knapsack, undo knapsack, witness output, optimal-solution counts, kth-best, mixed, two-dimensional cost, dependency (tree) knapsack |
| OI Wiki 区间 DP | https://oi-wiki.org/dp/interval/ | `52`: merging stones (linear and circular), necklace/matrix instances |
| OI Wiki 分数规划 | https://oi-wiki.org/misc/frac-programming/ | `55`: binary search and Dinkelbach, 0-1 selection, ratio MST and mean-cycle applications |
| OI Wiki 基础 / 搜索 | https://oi-wiki.org/basic/ | Sorting family (`11`), prefix/difference, binary search/doubling (Mathematics/Graphs), DFS/BFS, bidirectional, A*/IDA*, backtracking, dancing links, alpha-beta |
| Nyaan library index | https://nyaannyaan.github.io/library/ | misc: base64 (`28`), compress, fastio, interval-union, mo, rng, timer (`49`), vector-pool (`23`); dp: branch-and-bound, knapsack01, LIS, inversion counting, maximal rectangle (Data Structures); hashmap (Data Structures `61`) |
| maspypy `other` | https://github.com/maspypy/library/tree/main/other | timer, dice (`51`), knight_distance (`51`), mex (`08`), io_mmap (`17`), sliding_puzzle_solver (`35`), connected_dp (`33`), reduce_intervals (`09`), exp/fibonacci/golden search (Mathematics), optimize_1d_beam (`38`) |
| maspypy `knapsack` | https://github.com/maspypy/library/tree/main/knapsack | knapsack01, branch-and-bound, subset_sum, subset_sum_count (`29`/`22`/`30`) |
| maspypy `random` | https://github.com/maspypy/library/tree/main/random | hash_pair/hash_vector (`19`), shuffle (`01`), random_bracket (`53`), random_real (`01` randDouble); random graph/polygon/matrix/Monge generators are contest-testing generators |
| maspypy `seq` | https://github.com/maspypy/library/tree/main/seq | cycle_decomposition, kth_next_permutation, factorial_digit_system (`07`), inversion and LIS (`08`); recurrences/tableaux are Mathematics |
| maspypy index (offline_query, slope_trick, enumerate, game) | https://maspypy.github.io/library/ | Slope trick variants (`34`), enumerate/partition and product (`12`), parallel_binary_search (`20`), mo/rollback_mo (Data Structures), game directory (Mathematics) |
| ei1333 library index | https://ei1333.github.io/library/ | other: compress, dice, connected-grid-states, timer, random, scanner/printer, vector-pool; dp: knapsack variants, LIS, monotone minima/SMAWK (Mathematics); structure/others: slope-trick, generalized-slope-trick |
| suisen library index | https://suisen-cp.github.io/cp-library-cpp/ | util: coordinate_compressor, permutation, subset_iterator, timer, zobrist_hash, object_pool, rot90/transpose/grid_utils, search; dp: grid_connectivity; algorithm: horn_sat (`26`), inversion_number; io streams |
| hitonanode library index | https://hitonanode.github.io/cplib-cpp/ | other_algorithms: bounded_knapsack, hilbert_order_mos (2D/3D), slope_trick, dual_slope_trick, LIS; random: custom_hash, xorshift, shuffle; utilities: next_combination, timer, reader/writer, rotate90/transpose, run_length_encoding (Strings) |
| tko919 library index | https://tko919.github.io/library/ | Utility: fastio, random, timer; Algorithm: mo, rollbackmo, monge/monotone minima (Mathematics), project selection (Graphs); DataStructure slopetrick |
| noshi91 library index | https://noshi91.github.io/Library/ | algorithm: Axiotis–Tzamos (unbounded) knapsack (`29` small-weight lead), SMAWK/LARSCH (Mathematics); other: bit width/popcount/select64, fast_ios, random_integer |
| Algorithmica HPC | https://en.algorithmica.org/hpc/ | External memory (external sorting, list ranking, cache-oblivious), binary search/Eytzinger and static B-trees (`44`), SIMD and arithmetic chapters (Core profile) |
| AtCoder Library documentation | https://atcoder.github.io/ac-library/production/document_en/ | No miscellaneous component; all twelve components are owned by other folders |

## Fetched 2026-10-07 (MI01/MI02 Re-audit Sweep)

Fetched by `@researcher` for rows `01`–`07`; per-header use is recorded in the evidence documents.

| Source | URL | Used For |
|---|---|---|
| Nyaan rng / fastio / gray-code / enumerate-set | https://nyaannyaan.github.io/library/misc/rng.hpp, https://raw.githubusercontent.com/NyaanNyaan/library/master/misc/fastio.hpp, https://nyaannyaan.github.io/library/math/gray-code.hpp, https://nyaannyaan.github.io/library/set-function/enumerate-set.hpp | `01` randDouble(l, r); `03` variadic read/print; `06` Gray code and superset step |
| maspypy random_real / io / index_compression / kth_next_permutation / factorial_digit_system | https://raw.githubusercontent.com/maspypy/library/main/random/random_real.hpp, https://raw.githubusercontent.com/maspypy/library/main/other/io.hpp, https://maspypy.github.io/library/ds/index_compression.hpp, https://raw.githubusercontent.com/maspypy/library/main/seq/kth_next_permutation.hpp, https://raw.githubusercontent.com/maspypy/library/main/seq/factorial_digit_system.hpp | `01` real draws; `03` print precision default; `04` stableRanks; `07` kthNextPermutation |
| hitonanode rand_nondeterministic / reader | https://hitonanode.github.io/cplib-cpp/random/rand_nondeterministic.hpp, https://hitonanode.github.io/cplib-cpp/utilities/reader.hpp | `01` URBG interface; `03` |
| OI Wiki random / discretization / bit | https://oi-wiki.org/misc/random/, https://oi-wiki.org/misc/discrete/, https://oi-wiki.org/math/bit/ | `01` URBG; `04` stableRanks; `06` parity |
| KACTL HashMap.h / FastInput.h | https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/HashMap.h, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/various/FastInput.h | `02` safe_gp_hash_table; `03` |
| yosupo fastio, ei1333 scanner/printer/compress | https://raw.githubusercontent.com/yosupo06/yosupo-library/main/src/yosupo/fastio.hpp, https://ei1333.github.io/library/other/scanner.hpp, https://ei1333.github.io/library/other/printer.hpp, https://ei1333.github.io/library/other/compress.hpp | `03` range read/write and end bytes; `04` bulk ranks |
| suisen coordinate_compressor / bit_utils / permutation | https://suisen-cp.github.io/cp-library-cpp/library/util/coordinate_compressor.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/bit_utils.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/permutation.hpp | `04`, `06` parity, `07` |
| cp-algorithms Gray code / bit manipulation | https://cp-algorithms.com/algebra/gray-code.html, https://cp-algorithms.com/algebra/bit-manipulation.html | `06` |

## Fetched 2026-10-08 (MI03/MI14 Re-audit Sweep)

Fetched by `@researcher` for rows `08`–`11`. Adoption decisions are in the Limits and Handoffs sections of [008-sequence_algorithms.md](008-sequence_algorithms.md), [009-interval_algorithms.md](009-interval_algorithms.md), [010-offline_queries.md](010-offline_queries.md) and [011-sorting_selection.md](011-sorting_selection.md), with reasons in [00-notes.md](00-notes.md).

| Source | URL | Used For |
|---|---|---|
| CSES 1748, 1073, 2168, 2169 | https://cses.fi/problemset/task/1748, https://cses.fi/problemset/task/1073, https://cses.fi/problemset/task/2168, https://cses.fi/problemset/task/2169 | `08` Increasing Subsequence II (`countIncreasingSubsequences`), Towers (dual cover of `increasingSubsequenceLengths`); `09` Nested Ranges Check/Count (`removeNestedIntervals`, `nestedIntervalCounts`) |
| cp-algorithms LIS | https://cp-algorithms.com/dynamic_programming/longest_increasing_subsequence.html | `08` per-index lengths and the minimum non-increasing cover |
| maspypy `seq/inversion.hpp`, `seq/longest_increasing_subsequence.hpp` | https://github.com/maspypy/library/blob/main/seq/inversion.hpp, https://github.com/maspypy/library/blob/main/seq/longest_increasing_subsequence.hpp | `08` `adjacentSwapDistance` (inversion_between), LIS dp array; the all-range inversion table is not adopted |
| KACTL `content/various` (IntervalCover.h, ConstantIntervals.h) | https://github.com/kth-competitive-programming/kactl/tree/main/content/various | `09` `intervalCover`; ConstantIntervals not adopted |
| OI Wiki 快速排序 | https://oi-wiki.org/basic/quick-sort/ | `11` three-way partition and linear-time selection |
| maspypy offline set intersection, ei1333 offline RMQ, hitonanode offline range kth / sum of linear | https://maspypy.github.io/library/ds/offline_query/offline_set_intersection.hpp, https://ei1333.github.io/library/other/offline-rmq.hpp, https://hitonanode.github.io/cplib-cpp/data_structure/range_kth_smallest_offline.hpp, https://hitonanode.github.io/cplib-cpp/utilities/offline_sum_of_linear.hpp | `10` candidates, owned elsewhere (folder notes); offline set intersection was adopted on 2026-11-08 into row `22` as `setIntersectionOffline` |

## Fetched 2026-10-08 (MI15/MI16/MI17 Re-audit Sweep)

Fetched by `@researcher` for rows `12`–`14`. Adoption decisions are in [00-notes.md](00-notes.md) and the Limits and Handoffs sections of [012-enumeration.md](012-enumeration.md), [013-knapsack.md](013-knapsack.md) and [014-cyclefinding.md](014-cyclefinding.md). OI Wiki combinatorics and cycle-detection pages failed (403/404).

| Source | URL | Used For |
|---|---|---|
| maspypy `enumerate` (partition, bits, multiset, xor_range, labeled_tree) | https://maspypy.github.io/library/enumerate/partition.hpp, https://maspypy.github.io/library/enumerate/bits.hpp, https://maspypy.github.io/library/enumerate/multiset.hpp | `12` partition order and part cap, set-partition practicality; compositions not adopted; xor ranges adopted on 2026-11-08 into `06` (`xorRangeBlocks`) |
| suisen `util/subset_iterator` | https://suisen-cp.github.io/cp-library-cpp/library/util/subset_iterator.hpp | `12` `forEachSetBit`, `forEachCombinationSubmask` |
| Nyaan `set-function/enumerate-set` | https://nyaannyaan.github.io/library/set-function/enumerate-set.hpp | `12` `forEachSupermask` |
| hitonanode `number/enumerate_partitions` | https://hitonanode.github.io/cplib-cpp/number/enumerate_partitions.hpp | `12` alternative partition interface (all `m <= N`), not adopted |
| cp-algorithms combinations, submasks | https://cp-algorithms.com/combinatorics/generating_combinations.html, https://cp-algorithms.com/algebra/all-submasks.html | `12` `forEachGrayCombination` (revolving door), `forEachSubmaskPair` |
| KACTL FastKnapsack, maspypy `knapsack/subset_sum`, Nyaan `dp/knapsack01` | https://github.com/kth-competitive-programming/kactl/blob/main/content/various/FastKnapsack.h, https://maspypy.github.io/library/knapsack/subset_sum.hpp, https://nyaannyaan.github.io/library/dp/knapsack01.hpp | `13` Pisinger subset sum and adaptive 0/1 dispatch, handed to `29` |
| CSES problem set (1634, 1635) | https://cses.fi/problemset/task/1634, https://cses.fi/problemset/task/1635 | `13` `minimumCoins`, `compositionCountTable` (ordered ways) |
| Wikipedia cycle detection, Nivasch stack algorithm, cp-algorithms tortoise and hare | https://en.wikipedia.org/wiki/Cycle_detection, https://www.gabrielnivasch.org/fun/cycle-detection, https://cp-algorithms.com/others/tortoise_and_hare.html | `14` algorithm survey; hashing, Gosper, stack and trade-off methods not adopted |
| oraclesqlpuzzle library index §032 | https://oraclesqlpuzzle.ninja-web.net/kyoupro/02-library/index.html | `14` `orbitTerm` (ABC167 D, ABC179 E, ABC258 E, Typical90 058 uses) |

## Fetched 2026-10-08 (MI32 Sweep)

Fetched by `@researcher` for rows `49`–`51`; per-header use is recorded in the evidence documents.

| Source | URL | Used For |
|---|---|---|
| Nyaan / ei1333 / suisen / hitonanode / tko919 timers | https://nyaannyaan.github.io/library/misc/timer.hpp, https://ei1333.github.io/library/other/chrono-timer.hpp, https://ei1333.github.io/library/other/timer.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/timer.hpp, https://hitonanode.github.io/cplib-cpp/utilities/timer.hpp, https://tko919.github.io/library/Utility/timer.hpp | `49` reading surface, `Timer::measure`; `rdtsc` not adopted |
| shindannin AHC template, thun-c TimeKeeper | https://shindannin.hatenadiary.com/entry/2021/03/06/115415, https://qiita.com/thun-c/items/ecd438fde4d237b1f7bc | `49` progress; throttled check not adopted |
| CSES 3139 / 3305, AtCoder practice_2 | https://cses.fi/problemset/task/3139, https://cses.fi/problemset/task/3305, https://atcoder.jp/contests/language-test-202001/tasks/practice_2 | `50` prefix tokens, range answers, comparison replies |
| Codeforces blog 45307, problem 1999G1 (read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | https://codeforces.com/blog/entry/45307, https://codeforces.com/problemset/problem/1999/G1 | `50` flush, `-1` exit, per-test budget; a wrong answer surfaces as `-1` at the next read |
| maspypy dice / knight_distance / manhattan_walk, ei1333 dice | https://maspypy.github.io/library/other/dice.hpp, https://maspypy.github.io/library/other/knight_distance.hpp, https://maspypy.github.io/library/other/manhattan_walk.hpp, https://ei1333.github.io/library/other/dice.hpp | `51` orientations, canonical, knight formula; row `57` `manhattanWalk` |
| hitonanode rotate90 / multidim_index / grid_graph, suisen rot90 / grid_utils | https://hitonanode.github.io/cplib-cpp/utilities/rotate90.hpp, https://hitonanode.github.io/cplib-cpp/utilities/multidim_index.hpp, https://hitonanode.github.io/cplib-cpp/graph/grid_graph_template.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/rot90.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/grid_utils.hpp | `51` rotation direction, bounds and neighbours; multidim index and grid graph not adopted |

## Fetched 2026-10-13 (MI23 Sweep)

Fetched by `@researcher` for row `34`. Adoption decisions are in [034-slope_trick.md](034-slope_trick.md) and the omissions in [00-notes.md](00-notes.md).

| Source | URL | Used For |
|---|---|---|
| hitonanode slope_trick / dual_slope_trick (doc, raw source, stress test) | https://hitonanode.github.io/cplib-cpp/other_algorithms/slope_trick.hpp, https://hitonanode.github.io/cplib-cpp/other_algorithms/dual_slope_trick.hpp, https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/other_algorithms/dual_slope_trick.hpp, https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/other_algorithms/slope_trick.md, https://hitonanode.github.io/cplib-cpp/other_algorithms/test/slope_trick_stress.test.cpp | Unit operations and `merge`; `DualSlopeTrick` operations (`get_at_zero`, `shift`, `add_linear`, `add_linear_or_zero`, `slide_min`) and their real `O(\|d\| log n)` costs |
| ei1333 slope-trick / generalized-slope-trick | https://ei1333.github.io/library/structure/others/slope-trick.hpp, https://ei1333.github.io/library/structure/others/generalized-slope-trick.hpp | Unit API with `shift(a, b)`; BST variant with key sums (non-destructive `get`) |
| maspypy slope_trick_0 / slope_trick_1 / slope_trick_super, slope trick articles (1) and (3) | https://maspypy.github.io/library/convex/slope_trick/slope_trick_0.hpp, https://maspypy.github.io/library/convex/slope_trick/slope_trick_1.hpp, https://maspypy.github.io/library/convex/slope_trick/slope_trick_super.hpp, https://maspypy.com/slope-trick-1-解説編, https://maspypy.com/slope-trick-3-slope-trick-の凸共役 | `add_linear`, `restrict_domain`, infimal convolution (`convolve`, `convolve_segment`), conjugate duality behind `DualSlopeTrick` |
| Nyaan slope-trick / slope-trick-weighted | https://nyaannyaan.github.io/library/data-structure/slope-trick.hpp.html, https://nyaannyaan.github.io/library/data-structure/slope-trick-weighted.hpp.html | Weighted `add_xma`/`add_amx`/`add_abs` and the `(w, w*x)`-sum BST evaluation |
| suisen slope_trick, tko919 slopetrick | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/slope_trick.hpp, https://tko919.github.io/library/DataStructure/slopetrick.hpp | Aliases (`cumulative_min_left`, `translate`, `sliding_window_minimum`); `lines()` iteration (not adopted) |
| OI Wiki Slope Trick | https://oi-wiki.org/dp/opt/slope-trick/ | Infimal convolution of convex functions, mergeable-heap merge, problem list (CF 713C, APIO 2016 Fireworks, ABC 217 H, ARC 070 E, ARC 123 D) |
| USACO Guide slope trick | https://usaco.guide/adv/slope-trick | Fireworks and tree-merge applications |
| yukicoder 2114, 1077, 1467 | https://yukicoder.me/problems/no/2114, https://yukicoder.me/problems/no/1077, https://yukicoder.me/problems/no/1467 | Verification problems named by HIT, MAS and NYA (statements only) |

KACTL and cp-algorithms have no slope-trick article. maspy's article (2), zscoder's Codeforces tutorial (blog 47821) and ei1333's documentation page returned HTTP 404 or 403 and were not read.

## Fetched 2026-10-23 (MI18/MI34 Sweep)

Fetched by `@researcher` for rows `29`, `54` and `55`. Adoption decisions are in [00-notes.md](00-notes.md) and the evidence documents [029-knapsack_advanced.md](029-knapsack_advanced.md), [054-kbest_enumeration.md](054-kbest_enumeration.md) and [055-fractional_programming.md](055-fractional_programming.md).

| Source | URL | Used For |
|---|---|---|
| OI Wiki 背包 DP (mirror) and 背包 DP 进阶 | https://next.oi-wiki.org/dp/knapsack/, https://oi-wiki.org/dp/knapsack/advanced/ | `29` group, two-dimensional, dependency, undo (counting only), kth-best (strict, HDU 2639) and optimal-count variants |
| cp-algorithms knapsack | https://cp-algorithms.com/dynamic_programming/knapsack.html | `29` monotone-queue bounded knapsack |
| KACTL FastKnapsack | https://github.com/kth-competitive-programming/kactl/blob/main/content/various/FastKnapsack.h | `29` `pisingerSubsetSum` |
| maspypy `knapsack/` (knapsack01, knapsack_branch_bound, subset_sum, subset_sum_count, ancestor_closed_set_knapsack, connected_set_knapsack, independent_set_knapsack), `mod/modular_subset_sum` | https://maspypy.github.io/library/knapsack/knapsack01.hpp, https://maspypy.github.io/library/knapsack/knapsack_branch_bound.hpp, https://maspypy.github.io/library/knapsack/subset_sum.hpp, https://maspypy.github.io/library/knapsack/subset_sum_count.hpp, https://maspypy.github.io/library/knapsack/ancestor_closed_set_knapsack.hpp, https://maspypy.github.io/library/knapsack/connected_set_knapsack.hpp, https://maspypy.github.io/library/knapsack/independent_set_knapsack.hpp, https://maspypy.github.io/library/mod/modular_subset_sum.hpp | `29` branch and bound, Pisinger witness, tree knapsack, `connectedSetKnapsack`, `modularSubsetSum`; row `57` `independentSetKnapsack` |
| Nyaan `dp/knapsack01`, `dp/branch-and-bound` | https://nyaannyaan.github.io/library/dp/knapsack01.hpp, https://nyaannyaan.github.io/library/dp/branch-and-bound.hpp | `29` adaptive 0/1 dispatch (not adopted), branch and bound |
| ei1333 `dp/knapsack`, `dp/knapsack-limitations`, `dp/knapsack-limitations-2` | https://ei1333.github.io/library/dp/knapsack.hpp, https://ei1333.github.io/library/dp/knapsack-limitations.hpp, https://ei1333.github.io/library/dp/knapsack-limitations-2.hpp | `29` monotone queue; `boundedKnapsackSmallValue` (AOJ DPL_1_I) |
| hitonanode `other_algorithms/bounded_knapsack` | https://hitonanode.github.io/cplib-cpp/other_algorithms/bounded_knapsack.hpp | `29` Pisinger bounded form |
| noshi91 `algorithm/axiotis_tzamos_knapsack`, `axiotis_tzamos_unbounded_knapsack` | https://noshi91.github.io/Library/algorithm/axiotis_tzamos_knapsack.cpp, https://noshi91.github.io/Library/algorithm/axiotis_tzamos_unbounded_knapsack.cpp | `29` `smallWeightKnapsack` (concave max-plus per weight class), `unboundedKnapsackLargeCapacity` |
| Library Checker problem repository | https://github.com/yosupo06/library-checker-problems | `sharp_p_subset_sum` is Mathematics `12` `subsetSumCount`; `29` keeps only the multiplicity form |
| maspypy `convex/nth_element_from_sorted_lists`, `convex/nth_element_from_sorted_matrix` | https://maspypy.github.io/library/convex/nth_element_from_sorted_lists.hpp, https://maspypy.github.io/library/convex/nth_element_from_sorted_matrix.hpp | `54` `kSmallestSortedMatrix`, `kSmallestSortedLists` |
| OI Wiki 堆, 可持久化可并堆 | https://oi-wiki.org/ds/heap/, https://oi-wiki.org/ds/persistent-heap/ | `54` frontier heaps; persistent-heap k-best paths are Graphs `32` |
| cnblogs autoint (NOI 2010 超级钢琴) | https://www.cnblogs.com/autoint/p/10671934.html | `54` `kSmallestSubarraySums` range split with an argmin table |
| Qiita tsukasa\_\_diary (Lawler k-best) | https://qiita.com/tsukasa__diary/items/8bc2947d1f65d1451bb3 | `54` `lawlerKBest` |
| algo.monster 2386 | https://algo.monster/liteproblems/2386 | `54` k-th largest subsequence sum as `kSmallestSubsetSums` under `std::greater` |
| Eppstein–Hirschberg, Choosing subsets with maximum weighted average (J. Algorithms 24, 1997; UCI TR 95-12) | https://ics.uci.edu/~eppstein/pubs/EppHir-Algs-97.pdf | `55` engine of `zeroOneFractionalSelect` (Lemmas 1, 4–6, Figure 1); located 2026-10-24 by the `/finish` audit, pages 1–12 read 2026-10-24 |
| OI Wiki 分数规划 | https://oi-wiki.org/misc/frac-programming/ | `55` Dinkelbach, exactly-k selection, ratio applications |
| USACO 2018 Open Gold "Talent Show" solution, USACO forum thread 212 | https://usaco.org/current/data/sol_talent_gold_open18.html, https://forum.usaco.guide/t/talent-show-fake-solve/212 | `55` `ratioKnapsack`; the search-free variant is not adopted |
| cp-algorithms binary search, Nyaan Stern–Brocot binary search, maspypy `nt/rational_binary_search` | https://cp-algorithms.com/num_methods/binary_search.html, https://nyaannyaan.github.io/library/math/stern-brocot-tree-binary-search.hpp.html, https://maspypy.github.io/library/nt/rational_binary_search.hpp | `55` real bisection and exact rational search, owned by Mathematics `02` and `20` |
| Wikipedia parametric search, linear-fractional programming, fractional programming | https://en.wikipedia.org/wiki/Parametric_search, https://en.wikipedia.org/wiki/Linear-fractional_programming, https://en.wikipedia.org/wiki/Fractional_programming | `55` `linearFractionalProgramming` (Charnes–Cooper); Megiddo not adopted |

Codeforces blogs 61211, 146040 and 4190 (HTTP 403), the Luogu CCO 2020 "Shopping Plans" article (HTTP 523), and the poj.org and usaco.guide fractional-programming pages (unreachable) were not read. `kSmallestFixedSizeSubsetSums` is derived and proved in its evidence document, not taken from them.

## Fetched 2026-11-08 (Omission Sweep)

Scope `02`–`07` (SUP23). Decisions are in the rows, the folder notes (Omission Sweep (2026-11-08)) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://maspypy.github.io/library/enumerate/xor_range.hpp | 06: `xorRangeBlocks` |
| https://hitonanode.github.io/cplib-cpp/utilities/xor_of_interval.hpp | 06: `xorRangeBlocks` |
| https://noshi91.github.io/Library/other/select64.cpp | 06: `select` |
| https://oi-wiki.org/math/permutation/ | 07: `permutationRankMod` |
| https://www.luogu.com.cn/problem/P5367 | 07: `permutationRankMod` |
| https://cses.fi/problemset/task/3301 | 08: `maximumAverageSubarrayLengths` |
| https://cp-algorithms.com/schedules/schedule-with-completion-duration.html | 09: `intervalPartitionMachines` (left out; row 09 `intervalPartitionAssignment` owns it) |
| https://github.com/yosupo06/library-checker-problems/tree/master/data_structure | 10: `rangeSumOffline` |
| https://github.com/yosupo06/library-checker-problems/blob/master/data_structure/static_range_sum_with_upper_bound/task.md | 10: `rangeSumOffline` |
| https://oi-wiki.org/basic/bucket-sort/ | 11: `bucketSort` |
| https://oi-wiki.org/basic/sort-intro/ | 11: `bucketSort` |
| https://atcoder.jp/contests/language-test-202001/tasks/practice_2 | 11: `binaryInsertionSort`, `mergeInsertionSort` |
| https://cses.fi/problemset/task/3139 | 11: `binaryInsertionSort`, `mergeInsertionSort` |
| https://oi-wiki.org/basic/tournament-sort/ | 11: `binaryInsertionSort`, `mergeInsertionSort` |
| https://cp-algorithms.com/data_structures/sqrt_decomposition.html | 16: `blockMoOrder` |
| https://oi-wiki.org/misc/parallel-binsearch/ | 20: `overallBinarySearch` |
| https://oi-wiki.org/misc/cdq-divide/ | 21: `cdqDivideAndConquer`, `longestChain3D` |
| https://ei1333.github.io/library/dp/online-offline-dp.hpp | 21: `cdqDivideAndConquer` |
| https://oi-wiki.org/lang/csl/bitset/ | 22: `bitsetDominanceCount` |
| https://maspypy.github.io/library/knapsack/subset_sum.hpp | 22: `bitsetSubsetSum` |
| https://maspypy.github.io/library/ds/offline_query/offline_set_intersection.hpp | 22: `setIntersectionOffline` |
| https://maspypy.github.io/library/mod/modular_subset_sum.hpp | 22: `bitsetModularSubsetSum` |
| https://oi-wiki.org/search/dlx/ | 25: `repeatedCover` |
| https://howardhinnant.github.io/date_algorithms.html | 27: `nthWeekdayOfMonth`, `lastWeekdayOfMonth`, `isoWeekFromCivil`, `civilFromIsoWeek`, `daysFromJulian`, `julianFromDays`, `dayOfWeek` |
| https://nyaannyaan.github.io/library/misc/base64.hpp | 28: `base64EncodeArray`, `base64DecodeArray` |
| https://maspypy.github.io/library/knapsack/knapsack01.hpp | 30: `knapsackMitm` |
| https://nyaannyaan.github.io/library/dp/knapsack01.hpp | 30: `knapsackMitm` |
| https://maspypy.github.io/library/knapsack/subset_sum_count.hpp | 30: `subsetSumCountBySize` |
| https://oi-wiki.org/math/numeral-sys/base/ | 31: `bijectiveBaseEncode`, `bijectiveBaseDecode`, `negativeBaseEncode`, `negativeBaseDecode`, `balancedTernaryEncode`, `balancedTernaryDecode` |
| https://cp-algorithms.com/algebra/balanced-ternary.html | 31: `balancedTernaryEncode`, `balancedTernaryDecode` |
| https://cses.fi/problemset/task/1653 | 32: `binPackingDP` |
| https://oi-wiki.org/dp/state/ | 33: `rowMaskDP` |
| https://oi-wiki.org/dp/plug/ | 33: `dominoTilingCount`, `brokenProfileTiling`, `PlugDP`, `bestCycle`, `ColoredGridStates`, `encode` |
| https://maspypy.github.io/library/other/connected_dp.hpp | 33: `PolygonGridStates` |
| https://oi-wiki.org/search/astar/ | 35: `aStar` (left out; Graphs row 13 owns it) |
| https://maspypy.github.io/library/other/sliding_puzzle_solver.hpp | 35: `slidingPuzzleConstruct` |
| https://cses.fi/problemset/task/1624 | 35: `nQueensCount` |
| https://oi-wiki.org/misc/expression/ | 37: `recursiveDescent`, `Ast`, `toPrefix` |
| https://github.com/maspypy/library/blob/main/other/構文解析.txt | 37: `recursiveDescent` |
| https://nyaannyaan.github.io/library/marathon/sa-manager.hpp | 38: `MultipointAnnealing` |
| https://oi-wiki.org/misc/simulated-annealing/ | 38: `restartSearch`, `SimulatedAnnealing`, `schedule` |
| https://oi-wiki.org/misc/hill-climbing/ | 38: `restartSearch` |
| https://github.com/maspypy/library/tree/main/other | 38: `beamOptimize1D`, `beamOptimize2D` |
| https://github.com/maspypy/library/blob/main/other/optimize_1d_beam.hpp | 38: `beamOptimize1D`, `beamOptimize2D` |
| https://github.com/maspypy/library/blob/main/other/optimize_2d.hpp | 38: `beamOptimize1D`, `beamOptimize2D` |
| https://cp-algorithms.com/num_methods/simulated_annealing.html | 38: `SimulatedAnnealing`, `schedule` |
| https://nyaannyaan.github.io/library/marathon/simulated-annealing.hpp | 38: `SimulatedAnnealing`, `schedule` |
| https://nyaannyaan.github.io/library/marathon/multi-armed-bandit.hpp.html | 38: `MultiArmedBandit`, `play` |
| https://cses.fi/problemset/task/1632 | 39: `kMachineIntervalSchedule` |
| https://oi-wiki.org/basic/greedy/ | 39: `unitJobProfitSchedule` |
| https://en.wikipedia.org/wiki/Huffman_coding | 40: `huffmanCostSorted`, `lengthLimitedHuffman`, `huffmanCost` |
| https://researchwith.njit.edu/en/publications/finding-a-minimum-weight-k-link-path-in-graphs-with-monge-propert/ | 40: `lengthLimitedHuffman` |
| https://maspypy.github.io/library/ds/rollback_array.hpp | 42: `RollbackArray`, `checkpoint` |
| https://maspypy.github.io/library/ds/segtree/rollback_lazy_segtree.hpp | 42: `RollbackArray`, `checkpoint` |
| https://maspypy.github.io/library/ds/node_pool.hpp | 43: `PersistentArena`, `clone` |
| https://suisen-cp.github.io/cp-library-cpp/library/datastructure/segment_tree/persistent_segment_tree.hpp | 43: `PersistentArena`, `clone` |
| https://en.algorithmica.org/hpc/external-memory/list-ranking/ | 44: `listRanking` |
| https://en.algorithmica.org/hpc/ | 44: `listRanking`, `beladyEviction`, `simulateEviction` |
| https://en.algorithmica.org/hpc/external-memory/sorting/ | 44: `sortMergeJoin` |
| https://en.algorithmica.org/hpc/external-memory/policies/ | 44: `LruCache`, `beladyEviction`, `simulateEviction` |
| https://oi-wiki.org/misc/rand-technique/ | 45: `MinHashDistinct`, `estimate`, `KmvSketch`, `estimate` |
| https://en.wikipedia.org/wiki/Streaming_algorithm | 45: `AmsSketch`, `secondMoment`, `KmvSketch`, `estimate` |
| https://en.wikipedia.org/wiki/K-independent_hashing | 45: `AmsSketch`, `secondMoment` |
| https://en.wikipedia.org/wiki/Color-coding | 47: `colorCoding`, `PerfectHashFamily`, `build` |
| https://en.wikipedia.org/wiki/Method_of_conditional_probabilities | 47: `pessimisticIndependentSet` |
| https://cplib.tifa-233.com/src/edh/garsia_wachs/lib.hpp | 48: `garsiaWachsQuadratic` |
| https://oi-wiki.org/misc/garsia-wachs/ | 48: `garsiaWachsQuadratic` |
| https://en.wikipedia.org/wiki/Optimal_binary_search_tree | 48: `approximateAlphabeticTree` |
| https://en.wikipedia.org/wiki/Matrix_chain_multiplication | 52: `huShing` |
| https://github.com/koosaga/olympiad/tree/master/Library/codes/ad_hoc | 52: `huShing` |
| https://oi-wiki.org/dp/interval/ | 52: `IntervalDP`, `solve` |
| https://cp-algorithms.com/combinatorics/bracket_sequences.html | 53: `rankBalanced`, `unrankBalanced`, `countBalanced` |
| https://oi-wiki.org/topic/bracket/ | 53: `rankBalanced`, `unrankBalanced`, `countBalanced` |
| https://cses.fi/problemset/task/2187 | 53: `countBalanced` |
| https://maspypy.github.io/library/graph/bracket_graph.hpp | 53: `bracketForest`, `spans` |
| https://maspypy.github.io/library/other/greedy_coin_counter_example.hpp | 56: `greedyChange`, `greedyCounterexample` |

## Fetched 2026-11-10 (SUP26 Re-review)

Pages the SUP26 re-review agents read to confirm the returns recorded in [00-notes.md](00-notes.md) (SUP26 Re-review (2026-11-10)).

- <https://raw.githubusercontent.com/maspypy/library/main/convex/slope_trick/slope_trick_super.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/knapsack/knapsack01.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/knapsack/connected_set_knapsack.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/mod/modular_subset_sum.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/convex/nth_element_from_sorted_matrix.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/other/dice.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/enumerate/unlabeled_tree.hpp>
- <https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/util/timer.hpp>
- <https://cp-algorithms.com/combinatorics/generating_combinations.html>
- <https://cses.fi/problemset/list/>
- <https://atcoder.jp/contests/abc155/tasks/abc155_d>
- <https://www.luogu.com.cn/problem/P5283>
- <https://en.wikipedia.org/wiki/Linear-fractional_programming>

## Fetched 2026-11-16 (MI02 Sweep)

Pages the batch's `@researcher` sweeps read for rows `04`, `06` and `07`. Decisions are in `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions, 2026-11-16) and [00-notes.md](00-notes.md).

| URL | Used For |
|---|---|
| https://maspypy.github.io/library/ds/index_compression.hpp, https://nyaannyaan.github.io/library/misc/compress.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/coordinate_compressor.hpp, https://oi-wiki.org/misc/discrete/ | 04: nothing new (aliases only) |
| https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/categories.toml | 04, 07: no compression or permutation-rank problem |
| https://raw.githubusercontent.com/maspypy/library/main/setfunc/xor_submask_lower_bound.hpp | 06: `xorSubmaskLowerBound` |
| https://raw.githubusercontent.com/maspypy/library/main/my_template.hpp | 06: `bitReverse` (`bit_reverse`); aliases `topbit`, `lowbit`, `kth_bit` |
| https://maspypy.github.io/library/other/dyadic_intervals.hpp | 06: `xorRangeBlocks` with `x = 0` |
| https://cp-algorithms.com/algebra/bit-manipulation.html | 06: `clearLowBit`, `clearTrailingOnes`, `setLowestZero` |
| https://raw.githubusercontent.com/frederik-hoeft/bit-twiddling-hacks/main/README.md (mirror of Sean Eron Anderson's Bit Twiddling Hacks; the original's certificate was rejected) | 06: `rank`, `mortonEncode`/`mortonDecode`, `signExtend`, `mergeBits`, `swapBitRanges`, the byte tests (user decision 2026-11-16; not a sweep catalog) |
| https://raw.githubusercontent.com/NyaanNyaan/library/master/template/bitop.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/bit_utils.hpp, https://hitonanode.github.io/cplib-cpp/utilities/next_combination.hpp, https://oi-wiki.org/math/binary-set/ | 06: aliases only |
| https://codeforces.com/problemset/problem/1648/C (statement through a web search; the page returned HTTP 403) | 07: `multisetPermutationRankMod` (user decision 2026-11-16; not a sweep catalog) |
| https://cses.fi/problemset/task/3397, https://cses.fi/problemset/task/3398 | 07: aliases of `permutationRank`/`permutationUnrank` and `permutationOrderMod` |
| https://github.com/kth-competitive-programming/kactl/tree/main/content/combinatorial | 07: used-value bitmask technique (`IntPerm.h`) behind `permutationRank` |
| https://oi-wiki.org/math/permutation/ | 07: `distinctPermutationCount` (多重集的排列数); the cycle-type count, adopted into row 07 on 2026-11-17 (`cycleTypeCount`) |

## Fetched 2026-11-17 (MI02 `/finish` Sweep)

Pages the three `@researcher` sweeps of the MI02 `/finish` fetched for rows `04`, `06` and `07` and Data Structures `SortedVector` (row 7), plus the Trotter–Johnson page that session read. Decisions are in `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions, 2026-11-17). Indexes read in part are marked.

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/maspypy/library/main/ds/index_compression.hpp, https://raw.githubusercontent.com/maspypy/library/main/ds/to_small_key.hpp | 04: `compressCounting` and `stableRanksCounting` (`SMALL=true` builds), `HashedEncounterCompression` (`To_Small_Key`) |
| https://suisen-cp.github.io/cp-library-cpp/library/util/coordinate_compressor.hpp | 04 and `SortedVector`: `minGeq`, `maxLeq`, `minGt`, `maxLt` |
| https://raw.githubusercontent.com/maspypy/library/main/my_template.hpp | 04 `argsort`; 07 `permute` (`rearrange`) |
| https://nyaannyaan.github.io/library/misc/compress.hpp, https://ei1333.github.io/library/other/compress.hpp, https://oi-wiki.org/misc/discrete/, https://raw.githubusercontent.com/verngutz/cp-library/master/Data%20Structs%20-%20Coordinate%20Compression.cpp | 04: no 2D compression in any catalog (added by user decision as `compressPoints`); aliases |
| https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/misc/ordersort.py | 04: radix argsort, covered by `011-sorting_selection.hpp` `radixSort` with a projection |
| https://en.wikipedia.org/wiki/Ranking | 04: dense, ordinal and competition rankings map to `ranks`, `stableRanks` and `rank` (source key, not a sweep catalog) |
| https://cp-algorithms.com/algebra/bit-manipulation.html, https://cses.fi/problemset/task/1146 | 06: `countOnesUpTo` |
| https://oi-wiki.org/math/bit/ | 06: `countLeadingSignBits` (`__builtin_clrsb`); signed tricks dominated by `std::` |
| https://oi-wiki.org/math/binary-set/, https://oi-wiki.org/math/numeral-sys/gray-code/, https://raw.githubusercontent.com/atcoder/ac-library/master/atcoder/internal_bit.hpp, https://raw.githubusercontent.com/NyaanNyaan/library/master/template/bitop.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/bit_utils.hpp, https://raw.githubusercontent.com/koosaga/olympiad/master/Library/codes/tools/bithack.cpp, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/misc/bit_hacks.py, https://raw.githubusercontent.com/verngutz/cp-library/master/Bitmasking.cpp | 06: aliases of existing members and `std::<bit>` coverage; nothing else missing |
| https://cses.fi/problemset/task/1698, https://cses.fi/problemset/task/2216, https://cses.fi/problemset/task/2214 | 07: `swapRoundSort`, `collectingNumbers`; 60: `permutationWithInversions` (Inverse Inversions) |
| https://cses.fi/problemset/task/3422, https://cses.fi/problemset/task/2229 | handoffs: Third Permutation to row 57 (MI37/MI38), Mahonian numbers to MA26/MA41/MA52 |
| https://raw.githubusercontent.com/verngutz/cp-library/master/Combinatorics%20-%20Multiset%20Permutations%20(fixed%20length).cpp, https://raw.githubusercontent.com/verngutz/cp-library/master/Brute%20Force%20-%20Paired%20Permutations.cpp | handoffs: multiset k-permutation count to MA26/MA41/MA52, `forEachPairing` to MI15/MI16/MI17 |
| https://suisen-cp.github.io/cp-library-cpp/library/util/permutation.hpp, https://docs.sympy.org/latest/modules/combinatorics/permutations.html | 07: Myrvold-Ruskey order (`PermutationHash`, `rank_nonlex`); row 59 Trotter-Johnson (`rank_trotterjohnson`, SymPy only) |
| https://en.wikipedia.org/wiki/Steinhaus%E2%80%93Johnson%E2%80%93Trotter_algorithm | 59: recursive definition, first and last permutations, Even's speedup (the tester's walk oracle) |
| https://raw.githubusercontent.com/maspypy/library/main/seq/cycle_decomposition.hpp, https://raw.githubusercontent.com/maspypy/library/main/seq/factorial_digit_system.hpp, https://raw.githubusercontent.com/maspypy/library/main/random/shuffle.hpp, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/combinatorial/chapter.tex, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/combinatorics/combinatorics.py | 07: owned or covered (cycles, factorial digits, shuffle, derangements) |
| https://maspypy.github.io/library/, https://nyaannyaan.github.io/library/, https://hitonanode.github.io/cplib-cpp/, https://ei1333.github.io/library/, https://tko919.github.io/library/, https://noshi91.github.io/Library/, https://github.com/ecnerwala/cp-book/tree/master/src, https://github.com/koosaga/olympiad/tree/master/Library/codes, https://github.com/verngutz/cp-library | indexes (maspypy, Nyaan, hitonanode and ei1333 read in part) |

## Fetched 2026-11-22 (Source Check)

The user supplied these copies on 2026-11-22. They are personal study copies, kept local and git-ignored under `95-Resources/13-Papers/` and `95-Resources/14-Web Pages/`; the manifest `95-Resources/99-sources.json` lists them. Page numbers are the PDF's, with the printed ones in parentheses.

| Source | URL | Filed Copy | SHA-256 | Read | Finding |
|---|---|---|---|---|---|
| D. E. Knuth, *The Art of Computer Programming*, vol. 4A pre-fascicles (2005); The file holds the pre-fascicles 2B, 3A and 3B (3A's copyright page: "Zeroth printing (revision 11), 31 March 2005"), not the 2011 book, and its text layer is unreadable, so the pages were rendered as images. | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `13-Papers/024-art_of_computer_programming_vol4_prefascicles-knuth_2005.pdf` | `1846455c61cd6af4ded38e3657b7bcda2e841715e83f1d8c71f71fef12624e0e` | p. 596 (2B p. 4): §7.2.1.2 Algorithm P; pp. 662–664 (3A pp. 4–6): §7.2.1.3 Algorithms L and T, Theorem L, eqs. (19)–(20); pp. 750–751 (3B pp. 26–27): §7.2.1.5 eq. (4) and Algorithm H; pp. 666–667 (3A pp. 8–9), read 2026-11-26: §7.2.1.3 eqs. (25)–(30) and Algorithm R; pp. 726–727 (3B pp. 2–3), read 2026-11-27: §7.2.1.4 Algorithm H and its cost statement | Confirms row 59 `forEachTrotterJohnson` (Algorithm P), row 12 `forEachSetPartition` (Algorithm H) and row 12 `forEachGrayCombination` (Algorithm R). Theorem L ranks combinations in another order than `combinationRank`. Details in [012-enumeration.md](012-enumeration.md#sources) and [059-permutation_orders.md](059-permutation_orders.md#sources). |
| M. Mirzayanov, "Interactive Problems: Guide for Participants", Codeforces blog 45307 | https://codeforces.com/blog/entry/45307 | `14-Web Pages/026-codeforces_blog_45307-interactive_problems_guide.pdf` | `9a9a625824409e8cd515339e49ec7ae2df45b7b939cf5b22cc66eae649d0c048` | pp. 1–3 (the post); the comments only by search | Row 50: output may sit in a buffer, and the judge's reply can be read only after a flush, so flush after every output; `endl` flushes. |
| Codeforces 1999G1, "Ruler (easy version)" | https://codeforces.com/problemset/problem/1999/G1 | `14-Web Pages/026-codeforces_1999g1-ruler_easy_version.pdf` | `0bac9577218775b74df7c9a1d8b92e18496e38a67b00cab7e1557e8299538236` | pp. 1–2 (statement, interaction) | Row 50: at most 10 queries per test case; an extra or invalid query, or a wrong answer, is answered `-1`, after which the program must terminate at once; flush after each query. |

## Fetched 2026-11-26 (MI15 Sweep)

Pages the batch's `@researcher` sweep read for row `12`; it found no missing operation. The interfaces it reports shaped the six new traversals, as [012-enumeration.md](012-enumeration.md#sources) records. The truncated indexes of hitonanode, ei1333 and suisen were read in part, OI Wiki's Gray code page returned no content, and ACL has no enumeration module.

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/maspypy/library/main/enumerate/labeled_tree.hpp, https://raw.githubusercontent.com/maspypy/library/main/enumerate/product.hpp, https://raw.githubusercontent.com/maspypy/library/main/graph/prufer_code.hpp | `12` `forEachLabeledTree`: Pruefer codes in lexicographic order through a product traversal, decoded by the linear pointer method |
| https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/util/subset_iterator.hpp | `12` `forEachSetBit` (`all_setbit`), `forEachCombinationSubmask` (`all_subset_k`, which needs BMI2 `pdep`; the row uses a portable successor) |
| https://cp-algorithms.com/combinatorics/generating_combinations.html, https://doc.sagemath.org/html/en/reference/combinat/sage/combinat/gray_codes.html | `12` `forEachGrayCombination`: the weight-`k` restriction of the reflected Gray code and the `(removed, added)` interface |
| https://cp-algorithms.com/algebra/all-submasks.html | `12` `forEachSubmaskPair` (the `3^n` mask-submask loop) |
| https://raw.githubusercontent.com/verngutz/cp-library/master/Brute%20Force%20-%20Paired%20Permutations.cpp | `12` `forEachPairing` (pairings visited as a permutation, one middle element unpaired for odd `n`; the file's `static_assert` never holds, so it does not compile as written) |
| https://raw.githubusercontent.com/maspypy/library/main/enumerate/bits.hpp, https://raw.githubusercontent.com/maspypy/library/main/enumerate/partition.hpp, https://raw.githubusercontent.com/maspypy/library/main/enumerate/multiset.hpp, https://hitonanode.github.io/cplib-cpp/utilities/next_combination.hpp, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/misc/bit_hacks.py, https://oi-wiki.org/basic/enumerate/, https://oi-wiki.org/math/binary-set/, https://github.com/kth-competitive-programming/kactl/tree/main/content/combinatorial | `12`: aliases of existing operations only |
| https://raw.githubusercontent.com/maspypy/library/main/enumerate/maximal_independent_set.hpp | Graphs: enumeration of all maximal independent sets, a lead for the Graphs sweep, not for row `12` |

Papers filed in `95-Resources/13-Papers` (local-only, backed up in the private repository, 2026-11-27): Bitner–Ehrlich–Reingold, placed by the user on 2026-11-26 for the loopless revolving door, and Ruskey–Williams, fetched by Claude on 2026-11-27 for cool-lex:

| Source | URL | Filed Copy | SHA-256 | Read |
|---|---|---|---|---|
| J. R. Bitner, G. Ehrlich, E. M. Reingold, *Efficient generation of the binary reflected Gray code and its applications*, CACM 19(9) (1976) 517–521 | https://doi.org/10.1145/360336.360343 (from the citation; not confirmed against the publisher) | `95-Resources/13-Papers/050-binary_reflected_gray_code-bitner_1976.pdf` | `09ea74ed06935ba3c4d6f97ce8b381a365aa79a6457e078c69009a55de560e3e` | p. 520 Algorithm 2 and Fig. 2, text of pp. 519–521: `12` `forEachGrayCombination` above the dispatch threshold |
| F. Ruskey, A. Williams, *The coolest way to generate combinations*, Discrete Math. 309(17) (2009) 5305–5320 (fetched 2026-11-27 by Claude, not user-placed) | https://webhome.cs.uvic.ca/~ruskey/Publications/Coollex/coolestDMvanilla.pdf | `95-Resources/13-Papers/051-coolest_way_to_generate_combinations-ruskey_2009.pdf` | `c661caa27936d6fd2d1dd25b880fca9dbb612bda02c9d1624b8e3abeaa3df6a3` | §2.1–2.2 pp. 2–3 (the successor `σ` and the iterative definition), §3.2 pp. 8–9 (`Loopless(s,t)`), §3.3 pp. 10–11 (Lemmas 6–7, `Word(s,t)`), §4 pp. 11–12 (Theorem 2): `12` `forEachCombinationCoolLex`, `forEachCombinationMaskCoolLex`, `combinationRankCoolLex` |

## Fetched 2026-11-26 (MI16 Sweep)

Pages the MI16 `@researcher` sweep of row `13` fetched. Decisions are in `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions, 2026-11-26). Indexes read in part are marked. The OI Wiki page https://oi-wiki.org/dp/knapsack/ returned an empty page, so its Markdown source was read instead. DMOJ Knapsack-3 and Knapsack-4 returned 403 to the sweep; the user supplied copies on 2026-11-26, listed below and in `95-Resources/99-sources.json`.

| URL | Used For |
|---|---|
| https://cses.fi/problemset/ (tasks 1093, 1633–1636, 1745, 1158) | `13` `equalPartitionCount` (1093), `minimumCoins` (1634) and `compositionCountTable` (1633, 1635) semantics; aliases |
| https://cp-algorithms.com/dynamic_programming/knapsack.html | `13` `signedSumCount` (its practice list's target-sum task); copy expansion and naive complete knapsack, dominated |
| https://next.oi-wiki.org/dp/knapsack/, https://raw.githubusercontent.com/OI-wiki/OI-wiki/master/docs/dp/knapsack/basic.md | `13` variants already covered |
| https://atcoder.jp/contests/dp/tasks, https://atcoder.jp/contests/dp/tasks/dp_x | `39` `lawlerMoore` (EDPC X, Tower); EDPC D, E, M aliases of `13` |
| https://github.com/kth-competitive-programming/kactl/tree/main/content/various, https://atcoder.github.io/ac-library/production/document_en/, https://github.com/maspypy/library/tree/main/knapsack, https://github.com/cheran-senthil/PyRival/tree/master/pyrival | nothing new for `13` |
| https://nyaannyaan.github.io/library/, https://ei1333.github.io/library/, https://suisen-cp.github.io/cp-library-cpp/, https://hitonanode.github.io/cplib-cpp/ (each read in part) | nothing new for `13`; ei1333 `knapsack-01-2` is `ValueKnapsackDP` |

| Source | URL | Filed Copy | SHA-256 | Read | Finding |
|---|---|---|---|---|---|
| DMOJ, "Knapsack 3" | https://dmoj.ca/problem/knapsack | `95-Resources/14-Web Pages/029-dmoj_knapsack-knapsack_3.pdf` | `abe9788543ddda626d7d4befbb55816d62053bd85ea68565415212c5414dba77` | pp. 1–2 (statement, constraints, sample) | Bounded knapsack, one of M capacities at most 5000 with a fixed cost each: a bounded `KnapsackDP` and `atMost(c_i) - f_i`, an alias of row `13`; row `29` `boundedKnapsackMonotoneQueue` is the O(N * W) form. |
| DMOJ, "Knapsack 4" (2020 Multi-University Training Contest 4, Problem C, Rope Pulling) | https://dmoj.ca/problem/knapsack4 | `95-Resources/14-Web Pages/029-dmoj_knapsack4-knapsack_4.pdf` | `366546cc331552d2408bfe6b2eec3ad1dfe5b92b3bf0f528c21fabcd575242c9` | pp. 1–2 (statement, constraints, sample) | Maximum signed value of two teams with equal total strength (weights at most 1000, sum of n + m at most 10^4): two exact `KnapsackDP` tables cost O((n + m) * S) with S up to 10^6; the random-order windowed DP goes to row `29` as planned `zeroSumKnapsack` (user decision 2026-11-26). |

## Fetched 2026-11-27 (Omission Sweep)

Candidates of the 2026-11-27 catalog survey, applied the same day; the catalog pages they came from are listed in `00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md` (Sources), and the decisions are in the rows and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/kopricky/My-Algorithm/master/DataStructure_Advanced/LIS2D.hpp | `LongestChain3DOnline` |
| https://raw.githubusercontent.com/kopricky/My-Algorithm/master/Competitive_Programming/DataStructure_Advanced/LIS2D.hpp | `LongestChain3DOnline` |
| https://raw.githubusercontent.com/cp-algorithms/cp-algorithms-aux/main/cp-algo/structures/stack_union.hpp | `StackUnion` |
| https://github.com/TheAlgorithms/C-Plus-Plus/tree/master/ciphers | repository file list for the candidate check |
| https://github.com/TheAlgorithms/C-Plus-Plus/tree/master/hashing | repository file list for the candidate check |
| https://github.com/ngthanhtrung23/ACM_Notebook_new/tree/master/Misc | repository file list for the candidate check |
| https://raw.githubusercontent.com/ngthanhtrung23/ACM_Notebook_new/master/Misc/Rubik.h | `RubiksCube` |
| https://github.com/ShahjalalShohag/code-library/tree/main/Dynamic%20Programming%20Optimizations | repository file list for the candidate check |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Dynamic%20Programming%20Optimizations/Connected%20Component%20DP.cpp | `ComponentDP`, `skyscraperCount` |
| https://anqooqie.github.io/library/ | repository file list for the candidate check |
| https://anqooqie.github.io/proconlib/ | repository file list for the candidate check |
| https://anqooqie.github.io/proconlib/tools/kth_smallest_by_oracle.hpp | candidate check |
| https://anqooqie.github.io/proconlib/tools/digit_product_frequency.hpp | candidate check |
| https://github.com/justiceHui/icpc-teamnote | `diversifiedLateAcceptanceSearch` |

## Fetched 2026-11-28 (Omission Sweep)

The sources the user placed for the catalog survey, sampled on 2026-11-28 (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)); the decisions are in the rows, the package notes and follow-ups, and the folder notes (Omission Sweep (2026-11-28)). The Items column counts this folder's candidate decisions that cite the key, so the two TAOCP volumes share one count.

| Key | Source | URL | Filed Copy | Items |
|---|---|---|---|---|
| ALGOWIKI | MIT Algorithm Wiki, problem families index, saved page | https://algorithm-wiki.org/families | `95-Resources/14-Web Pages/050-algorithm_wiki-index.pdf` | 25 |
| BOJ | solved.ac tag list, 8 saved pages | https://solved.ac/problems/tags | `95-Resources/14-Web Pages/043-solved_ac-tags1.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags2.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags3.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags4.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags5.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags6.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags7.pdf`, `95-Resources/14-Web Pages/043-solved_ac-tags8.pdf` | 1 |
| CLRS | Cormen, Leiserson, Rivest, Stein, Introduction to Algorithms, 4th ed. (2022) | https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/ | `95-Resources/13-Papers/072-introduction_to_algorithms-cormen_2022.pdf` | 7 |
| CRANDALL | Crandall, Pomerance, Prime Numbers: A Computational Perspective, 2nd ed. (2005) | https://link.springer.com/book/10.1007/0-387-28979-8 | `95-Resources/13-Papers/069-prime_numbers-crandall_2005.pdf` | 7 |
| EOA | Kao (ed.), Encyclopedia of Algorithms, 2nd ed. (2016) | https://link.springer.com/referencework/10.1007/978-1-4939-2864-4 | `95-Resources/13-Papers/058-encyclopedia_of_algorithms-kao_2016.pdf` | 65 |
| GUSFIELD | Gusfield, Algorithms on Strings, Trees, and Sequences (1997) | https://doi.org/10.1017/CBO9780511574931 | `95-Resources/13-Papers/062-algorithms_on_strings_trees_sequences-gusfield_1997.pdf` | 2 |
| HACKERS | Warren, Hacker's Delight, 2nd ed. (2012) | https://www.informit.com/store/hackers-delight-9780321842688 | `95-Resources/13-Papers/059-hackers_delight-warren_2012.pdf` | 19 |
| LEETCODE | LeetCode problem list with topic tags (4,124 problems, 175 topics), exported | https://leetcode.com/problemset/ | `95-Resources/14-Web Pages/046-leetcode-topic_tags.csv` | 1 |
| MEHTASAHNI | Mehta, Sahni (eds.), Handbook of Data Structures and Applications, 2nd ed. (2018) | https://www.routledge.com/Handbook-of-Data-Structures-and-Applications/Mehta-Sahni/p/book/9780367572006 | `95-Resources/13-Papers/064-handbook_of_data_structures-mehta_2018.pdf` | 16 |
| NAVARRO | Navarro, Compact Data Structures: A Practical Approach (2016) | https://doi.org/10.1017/CBO9781316588284 | `95-Resources/13-Papers/067-compact_data_structures-navarro_2016.pdf` | 4 |
| QOJ | QOJ template problems (tag 模板题), saved page | https://qoj.ac/problems?tag=%E6%A8%A1%E6%9D%BF%E9%A2%98 | `95-Resources/14-Web Pages/044-qoj-template_problems.pdf` | 1 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1 (2011) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/065-taocp_4a-knuth_2011.pdf` | 46 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4B: Combinatorial Algorithms, Part 2 (2022) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/066-taocp_4b-knuth_2022.pdf` | 46 |
| YUKI | yukicoder tag statistics, saved page (logged in) | https://yukicoder.me/statistics/tags | `95-Resources/14-Web Pages/047-yukicoder-tags.pdf` | 3 |

## Returned from the Backlog 2026-12-18 (User Decision)

The user returned these general forms from the backlog to their rows as planned operations, although no contest source asks for them exactly ([omissions.md](../../00-Guidelines/23-Sweep%20Ledgers/omissions.md), Recorded Decisions, 2026-12-18). `Finding` and `URL` give the asked case and its source, from the removed backlog lead.

| Row | Operation | URL | Finding |
|---|---|---|---|
| 033 | `brokenProfileTiling` on boards with blocked cells | https://cses.fi/problemset/task/2181 | obstacle-free boards, CSES 2181 |
| 009 | `circularIntervalCover` with nested arcs | https://loj.ac/p/2007 | pairwise non-nested arcs, LOJ 2007 |
| 021 | `dynamicInversionCount` (insertions and deletions; replaces the deletions-only `inversionCountDeletions`) | https://www.luogu.com.cn/problem/P3157 | deletions only, Luogu P3157 |
| 025 | `DancingLinks::count` on any matrix | https://leetcode.com/problems/n-queens-ii/ | n-queens counting only, LeetCode 52 |
| 019 | `Zobrist::multisetHash` (sum) |  | no contest source found |

## Fetched 2026-12-22 (Index Re-read)

RE05 read the catalog indexes in full ([00-index-reread.md](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-index-reread.md)); each source below states or implements the operations it is listed for. Library files are at the named commit.

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| CSES 2217 Collecting Numbers II | https://cses.fi/problemset/task/2217 | `14-Web Pages/079-cses_2217-collecting_numbers_ii.html` | `5a08dbeb2a17d0c8ff21c1756667fd699b3bbf87e9397474af6941583902a05b` | 007: `DynamicCollectingNumbers` |
| suisen-cp/cp-library-cpp library/number/factorial_number.hpp (commit c49e847) | https://suisen-cp.github.io/cp-library-cpp/library/number/factorial_number.hpp | `14-Web Pages/079-github_suisen_cp_number_factorial_number-factorial_number.hpp` | `afb47d2094d40c65904b362218788ec8bd81b52ba47dc584e1ed23db342aaf84` | 007: `FactorialNumber` |
| CSES 1191 Cyclic Array | https://cses.fi/problemset/task/1191 | `14-Web Pages/079-cses_1191-cyclic_array.html` | `86264d7c4e73f2fb328631237e71ba018eb5d59ffbf2af2d8e3f2bb3eea4090a` | 008: `circularMinSegments` |
| CSES 3421 Distinct Values Subsequences | https://cses.fi/problemset/task/3421 | `14-Web Pages/079-cses_3421-distinct_values_subsequences.html` | `f7bc4ee6e8f2371c0e064bd17b5e97cdde1085d3468db822f7272fc225129985` | 008: `countSubsequencesDistinctElements` |
| CSES 3190 Distinct Values Splits | https://cses.fi/problemset/task/3190 | `14-Web Pages/079-cses_3190-distinct_values_splits.html` | `e089e18b2adf6f8af9aeddbf10d2b036bc3a2343ff45c2caf0b8bc2dfd58e382` | 008: `distinctSegmentSplitCount` |
| maspypy/library seq/inversion.hpp (commit a00811c) | https://maspypy.github.io/library/seq/inversion.hpp | `14-Web Pages/079-github_maspypy_seq_inversion-inversion.hpp` | `283423c855371b348480d60945ff411ee3d2ecc46ba137a9b0fb67aa8db137a9` | 008: `inversionCountRotations` |
| CSES 1085 Array Division | https://cses.fi/problemset/task/1085 | `14-Web Pages/079-cses_1085-array_division.html` | `4e7ac76cf04db869dcb859234f90846f84f674aa177d54de7ea64dca269dceb3` | 008: `minimizeMaximumSegmentSum` |
| CSES 1074 Stick Lengths | https://cses.fi/problemset/task/1074 | `14-Web Pages/079-cses_1074-stick_lengths.html` | `43bf8d5b9fe70f17a9495d7cf981194c565f3a6cb222ed15cc5e1b62a734d7b9` | 008: `minimumDistanceSum` |
| CSES 1094 Increasing Array | https://cses.fi/problemset/task/1094 | `14-Web Pages/079-cses_1094-increasing_array.html` | `8887a67a327f39f63d9abc284b16945e7c32193f686b780060f06cb848b804bd` | 008: `nondecreasingIncrementCost` |
| CSES 1084 Apartments | https://cses.fi/problemset/task/1084 | `14-Web Pages/079-cses_1084-apartments.html` | `997b2c4e4fccf74f9b637ed353b5dcd316a813a8d389ca0488490a28f4773e73` | 008: `pairWithinTolerance` |
| CSES 1090 Ferris Wheel | https://cses.fi/problemset/task/1090 | `14-Web Pages/079-cses_1090-ferris_wheel.html` | `79bdbed37cc9b1ac533754624780f7b38999bacc67815fab7c126f8aae86dd53` | 008: `pairUnderCapacity` |
| CSES 1747 Pyramid Array | https://cses.fi/problemset/task/1747 | `14-Web Pages/079-cses_1747-pyramid_array.html` | `d852be3b6d6f40a0fce5c372f7884c335753587b1a597184929cff150b62a0c7` | 008: `pyramidSwaps` |
| CSES 1743 String Reorder | https://cses.fi/problemset/task/1743 | `14-Web Pages/079-cses_1743-string_reorder.html` | `01daa708528123cc9f3f7841024b63679a0540c7cdfcccfe9d6f8f5ca2da1619` | 008: `rearrangeNoEqualAdjacent` |
| CSES 2183 Missing Coin Sum | https://cses.fi/problemset/task/2183 | `14-Web Pages/079-cses_2183-missing_coin_sum.html` | `ecb6ee343a436ac48333e44ab462219a1045e81f6d4e29eaf63b423bbdcfa412` | 008: `smallestMissingSubsetSum` |
| CSES 3150 Distinct Values Sum | https://cses.fi/problemset/task/3150 | `14-Web Pages/079-cses_3150-distinct_values_sum.html` | `23a8e367783bd9b92fbb6b27f6e120034cf7e3930fd4c104e1efbc22561e4fce` | 008: `sumOfDistinctCounts` |
| CSES 3151 Bubble Sort Rounds I | https://cses.fi/problemset/task/3151 | `14-Web Pages/079-cses_3151-bubble_sort_rounds_i.html` | `1ab885c840892536f94b44f26a12fdd4b8301fb19961bb0b87d5d9e8c4b396ee` | 011: `bubbleSortRounds` |
| CSES 3152 Bubble Sort Rounds II | https://cses.fi/problemset/task/3152 | `14-Web Pages/079-cses_3152-bubble_sort_rounds_ii.html` | `6098eea66d43454f96db004192a64c320aed214e9a1ce02ddcf299b5fabeaaca` | 011: `bubbleSortAfterRounds` |
| CSES 1162 Sorting Methods | https://cses.fi/problemset/task/1162 | `14-Web Pages/079-cses_1162-sorting_methods.html` | `52d4a863ae777cb1acf3fbf196b7b616a2f9eb1e14bc49abc62d8ef749b0d61a` | 011: `moveToFrontSortCount` |
| CSES 2075 Reversal Sorting | https://cses.fi/problemset/task/2075 | `14-Web Pages/079-cses_2075-reversal_sorting.html` | `3286c0760be7cb073e32c0e414118b4af2dc982c1986f2f4c05a4ac1ad52aeb1` | 011: `sortBySubarrayReversals` |
| maspypy/library ds/offline_query/offline_set_intersection.hpp (commit a00811c) | https://maspypy.github.io/library/ds/offline_query/offline_set_intersection.hpp | `14-Web Pages/079-github_maspypy_ds_offline_query_offline_set_intersection-offline_set_intersection.hpp` | `03407c2b28b04337e91a9fbe2fe8912f34430ab1551a09f36c92d2f805a42fa9` | 022: `setIntersectionOffline` |
| CSES 1637 Removing Digits | https://cses.fi/problemset/task/1637 | `14-Web Pages/079-cses_1637-removing_digits.html` | `1b17635dbd769a73f1a53f2d323a3fae83ef76c83a49f52f7099498d94a00ce8` | 031: `digitRemovalSteps` |
| CSES 2174 Removing Digits II | https://cses.fi/problemset/task/2174 | `14-Web Pages/079-cses_2174-removing_digits_ii.html` | `add198439b6d30ae9fe2adae5937ce1e0b02edbd6a12f46de0eda23d2b9baecd` | 031: `digitRemovalSteps` |
| CSES 3425 Same Sum Subsets | https://cses.fi/problemset/task/3425 | `14-Web Pages/079-cses_3425-same_sum_subsets.html` | `1621c4cae9b7d805983e8b1dc1a1a864581d4b34451487f6b3e110ba20d0ec96` | 032: `equalSumDisjointSubsets` |
| maspypy/library setfunc/maxmin_partition.hpp (commit a00811c) | https://maspypy.github.io/library/setfunc/maxmin_partition.hpp | `14-Web Pages/079-github_maspypy_setfunc_maxmin_partition-maxmin_partition.hpp` | `a73b67a505b2f1bdd153c67142b904462c02b524ede6ce49c8af2e8750f842a2` | 032: `maxMinGroupPartition` |
| NyaanNyaan/library marathon/top-k.hpp (commit b3981ad) | https://nyaannyaan.github.io/library/marathon/top-k.hpp | `14-Web Pages/079-github_nyaannyaan_marathon_top_k-top_k.hpp` | `0662a83e7faea55d3711a303700dd66813c87857e73a20c5418727d287cba8d0` | 038: `beamSearch` |
| CSES 3224 Sliding Window Mode | https://cses.fi/problemset/task/3224 | `14-Web Pages/079-cses_3224-sliding_window_mode.html` | `756b6b2871188d8e9a778f1fbdc44df4b8ffff940464a8de34f4d9dc131a4871` | 046: `slidingWindowMode` |
| CSES 3215 Bouncing Ball Steps | https://cses.fi/problemset/task/3215 | `14-Web Pages/079-cses_3215-bouncing_ball_steps.html` | `ced5ec4ad409a54d841c868d18f417caeab21561b20c47d8782138d3d89b02c3` | 051: `bouncingBallPosition` |
| CSES 3216 Bouncing Ball Cycle | https://cses.fi/problemset/task/3216 | `14-Web Pages/079-cses_3216-bouncing_ball_cycle.html` | `6a3e04959e32d03ca94335e4f1c0a35425cc1f54ab5c62e52700eca4e8e364bc` | 051: `bouncingBallCycle` |
| CSES 3218 Knight Moves Queries | https://cses.fi/problemset/task/3218 | `14-Web Pages/079-cses_3218-knight_moves_queries.html` | `14bae5262fbac801975753d8efc669ba3d26916b86bf503c5c98c61e03d5f68d` | 051: `knightDistanceToCorner` |
| CSES 1080 Empty String | https://cses.fi/problemset/task/1080 | `14-Web Pages/079-cses_1080-empty_string.html` | `c07f48a6ec4ce8e48b1e353dc638b71aa4e1ec0dfeff7dae26ebb29859c5bf26` | 052: `adjacentPairRemovalCount` |
| CSES 1097 Removal Game | https://cses.fi/problemset/task/1097 | `14-Web Pages/079-cses_1097-removal_game.html` | `3cdac0f9a87df4ef7e1c76a900417e3a4e811f8538c41ba4be9d2d3b1e5c031f` | 052: `endRemovalScore` |
| CSES 1744 Rectangle Cutting | https://cses.fi/problemset/task/1744 | `14-Web Pages/079-cses_1744-rectangle_cutting.html` | `24ceedbb980a1bd17fe7534e5210aae4e01dd85f6ee7824940f93b445977078f` | 052: `minimumSquareCuts` |
| CSES 2414 List of Sums | https://cses.fi/problemset/task/2414 | `14-Web Pages/079-cses_2414-list_of_sums.html` | `71302fc51fb10a0040de5a9f225cf32c117541587977089625d1de3c84897c3c` | 057: `arrayFromPairSums` |
| CSES 2430 Binary Subsequences | https://cses.fi/problemset/task/2430 | `14-Web Pages/079-cses_2430-binary_subsequences.html` | `8a262109afa0c53513ee897c4aa23e12435551a5a6b8ac68d882cbd9654571fb` | 057: `binaryStringWithSubsequences` |
| CSES 3399 Raab Game I | https://cses.fi/problemset/task/3399 | `14-Web Pages/079-cses_3399-raab_game_i.html` | `70b11e2dee71622b4c83b160c35ec2a84f45ee96e5e56ec7c5488ee4ffd79701` | 057: `cardGameWithScores` |
| CSES 3417 Border Subgrid Count I | https://cses.fi/problemset/task/3417 | `14-Web Pages/079-cses_3417-border_subgrid_count_i.html` | `c73daa7178c5cc3ed557ee677bb1f8c9856d5f924cc9148709378c71efc1756e` | 057: `countBorderSquares` |
| CSES 3418 Border Subgrid Count II | https://cses.fi/problemset/task/3418 | `14-Web Pages/079-cses_3418-border_subgrid_count_ii.html` | `34fe957032ef0c5e4685bb6950129943d1038da1aec5efd602ecb10adda74c19` | 057: `countBorderRectangles` |
| CSES 3415 All Letter Subgrid Count I | https://cses.fi/problemset/task/3415 | `14-Web Pages/079-cses_3415-all_letter_subgrid_count_i.html` | `b1d82d61d5ce4b29db803905c5742afd1547dd3ab1446b19b73c985ac14f120a` | 057: `countSubgridsWithAllLetters` |
| CSES 3416 All Letter Subgrid Count II | https://cses.fi/problemset/task/3416 | `14-Web Pages/079-cses_3416-all_letter_subgrid_count_ii.html` | `ef3ea28a0495af2d95577781bf9f47c1eaf63170333942f2e4befbb4aa2eb0b6` | 057: `countSubgridsWithAllLetters` |
| maspypy/library other/solve_hukumenzan.hpp (commit a00811c) | https://maspypy.github.io/library/other/solve_hukumenzan.hpp | `14-Web Pages/079-github_maspypy_other_solve_hukumenzan-solve_hukumenzan.hpp` | `df59f1fc58be3fec5d74bfda3c3ffd632e829c4114589b6ef2f41f319aa9d4df` | 057: `cryptarithmAll` |
| CSES 3424 Distinct Sums Grid | https://cses.fi/problemset/task/3424 | `14-Web Pages/079-cses_3424-distinct_sums_grid.html` | `85cddc9818c93509021e55ecf0f82829e5b2f258ab284c326765257a29aa80ef` | 057: `distinctLineSumsGrid` |
| CSES 2186 Special Substrings | https://cses.fi/problemset/task/2186 | `14-Web Pages/079-cses_2186-special_substrings.html` | `05afd0c6a60e7331094ff6f939081a33f556707bfd6632627f6e4a9aee59d013` | 057: `equalFrequencySubstringCount` |
| maspypy/library other/equal_4square_sum_grid.hpp (commit a00811c) | https://maspypy.github.io/library/other/equal_4square_sum_grid.hpp | `14-Web Pages/079-github_maspypy_other_equal_4square_sum_grid-equal_4square_sum_grid.hpp` | `5f0f9a5bf7b37b1d9b075934484bea9fa6e14c885e34363e065b67f60c1cac3f` | 057: `equalSquareSumGrid` |
| CSES 3311 Grid Coloring I | https://cses.fi/problemset/task/3311 | `14-Web Pages/079-cses_3311-grid_coloring_i.html` | `3ff4776ac7903ccf299d3eb52c02dddb530705be49af15203314e4c1bd14d80b` | 057: `gridRecolor` |
| CSES 2427 Letter Pair Move Game | https://cses.fi/problemset/task/2427 | `14-Web Pages/079-cses_2427-letter_pair_move_game.html` | `554d07bf2385ef3ed1a353cd0d8c64f893d4c3f4842397c8bea5cf566848480b` | 057: `letterPairMoves` |
| CSES 3359 Minimal Grid Path | https://cses.fi/problemset/task/3359 | `14-Web Pages/079-cses_3359-minimal_grid_path.html` | `7bd970d5933023a84b5878505efcdc54998c4f3d1e857c03e00909a172500496` | 057: `lexMinGridPath` |
| maspypy/library other/min_cost_cycle_interval_permutation.hpp (commit a00811c) | https://maspypy.github.io/library/other/min_cost_cycle_interval_permutation.hpp | `14-Web Pages/079-github_maspypy_other_min_cost_cycle_interval_permutation-min_cost_cycle_interval_permutation.hpp` | `a07241e908a9bf98c13163ed6e89c98f3cdc75e84dd9be83d4987a15c2cee55f` | 057: `minCostCyclicPairing` |
| CSES 1071 Number Spiral | https://cses.fi/problemset/task/1071 | `14-Web Pages/079-cses_1071-number_spiral.html` | `455b09bddc8e9a31d71c1ff9d1239ec8009335d62175030aa8d2208becd78d92` | 057: `numberSpiralValue` |
| CSES 1072 Two Knights | https://cses.fi/problemset/task/1072 | `14-Web Pages/079-cses_1072-two_knights.html` | `9c7fc24167d8b925a6f716afb31ee1621285ead3a1edfbb879d45985c2102ff6` | 057: `twoKnightsCount` |
| CSES 1083 Missing Number | https://cses.fi/problemset/task/1083 | `14-Web Pages/079-cses_1083-missing_number.html` | `dd8cd71dcd602b5ea0240067d8d1f467582a0b4fa1d0bc937fabb690dbbef74b` | 057: `missingNumber` |
| CSES 1092 Two Sets | https://cses.fi/problemset/task/1092 | `14-Web Pages/079-cses_1092-two_sets.html` | `511db74e9aa70d38aa887c046e0f032b60475f96321c1dab165007eac479caf7` | 057: `equalSumSplit` |
| CSES 1625 Grid Path Description | https://cses.fi/problemset/task/1625 | `14-Web Pages/079-cses_1625-grid_path_description.html` | `4550ac3aed468fb8afa392450e93a0169f37d858364faea5db084774c6098265` | 057: `gridPathDescriptionCount` |
| CSES 1754 Coin Piles | https://cses.fi/problemset/task/1754 | `14-Web Pages/079-cses_1754-coin_piles.html` | `93140db9df9cadb11d163d185a3e2b25a3bcc721ee5acfe5d6e9733f894256ce` | 057: `coinPilesEmptiable` |
| CSES 3419 Mex Grid Construction | https://cses.fi/problemset/task/3419 | `14-Web Pages/079-cses_3419-mex_grid_construction.html` | `09940d335e3551b8e1dc072725c617e4aa0b5001491c22002c2ce76dd95de2ae` | 057: `mexGridValue` |
| CSES 3140 Inversion Sorting | https://cses.fi/problemset/task/3140 | `14-Web Pages/079-cses_3140-inversion_sorting.html` | `ba07c13a3af6a397e303574d59227d2e8cb27fa3ecfca4cc4af4d0e491679665` | 057: `sortByReversalsInversionOracle` |
| CSES 3228 Permuted Binary Strings | https://cses.fi/problemset/task/3228 | `14-Web Pages/079-cses_3228-permuted_binary_strings.html` | `4b36c58f040fcd55ea2a841c4cefa2a0f784affd3102e182a3684311ec517cde` | 057: `permutationFromBinaryQueries` |
| CSES 3273 Colored Chairs | https://cses.fi/problemset/task/3273 | `14-Web Pages/079-cses_3273-colored_chairs.html` | `b3fa1eaf29f629767e15c21c7c1195450945e0427e838c0b130713c6ed4926a5` | 057: `equalNeighboursOnOddCycle` |
| CSES 3159 Replace with Difference | https://cses.fi/problemset/task/3159 | `14-Web Pages/079-cses_3159-replace_with_difference.html` | `3bec35647adc08dc46fa39d867c2c70a19f869db2d7ef18593ea05c055632cd2` | 057: `reduceToZeroByDifferences` |
| CSES 3401 Stick Difference | https://cses.fi/problemset/task/3401 | `14-Web Pages/079-cses_3401-stick_difference.html` | `d7ee9f4928e59f69d05812bacc79d04c2ad24973159a1f094f54ee2f9e053499` | 057: `stickCutDifferences` |
| CSES 3422 Third Permutation | https://cses.fi/problemset/task/3422 | `14-Web Pages/079-cses_3422-third_permutation.html` | `4ae4c800090f1ca7f7e246032a268c633ff922dfdae87739868c98146c06fc45` | 057: `thirdPermutation` |
| CSES 2423 Filling Trominos | https://cses.fi/problemset/task/2423 | `14-Web Pages/079-cses_2423-filling_trominos.html` | `a0e4fe63cb7d447c889ef204bb7c1e302f40b36b71826186a1a712eb0264803a` | 057: `trominoTiling` |
| CSES 2426 Programmers and Artists | https://cses.fi/problemset/task/2426 | `14-Web Pages/079-cses_2426-programmers_and_artists.html` | `1636015ef342924ee2f57e40e0b868ce498941c700deae964aeb4dc351923cf1` | 057: `twoRoleSelection` |
| CSES 2180 Coin Arrangement | https://cses.fi/problemset/task/2180 | `14-Web Pages/079-cses_2180-coin_arrangement.html` | `ec9f729f06a5ce00ae042f81c2a0ff880ed5ed1b014306eba4393bb6a7e37e15` | 057: `twoRowCoinMoves` |
| CSES 1070 Permutations | https://cses.fi/problemset/task/1070 | `14-Web Pages/079-cses_1070-permutations.html` | `a4f73215ed62b8a84e792f399de99829dd39d271616f04e565f04bafdf58b0d1` | 060: `beautifulPermutation` |
| CSES 1075 Counting Permutations | https://cses.fi/problemset/task/1075 | `14-Web Pages/079-cses_1075-counting_permutations.html` | `7fa869f32d0356101452e1ba0ed258c2f874dcc174bad1442dd46fe6c2cc354e` | 060: `beautifulPermutationCount` |
| CSES 3175 Beautiful Permutation II | https://cses.fi/problemset/task/3175 | `14-Web Pages/079-cses_3175-beautiful_permutation_ii.html` | `3262363b1145c44b1e4443d0a113e3c5143928bc02d139de21402309b0adec9e` | 060: `beautifulPermutation` |
| OI-wiki/OI-wiki docs/basic/construction.md (commit baa9908) | https://oi-wiki.org/basic/construction/ | `14-Web Pages/079-github_oi_wiki_docs_basic_construction-construction.md` | `2cfb91354123294a42edd7844c0dedb981f0513879ea869ff233d4e089ae692c` | 060: `permutationDistinctPrefixSums`, `permutationDistinctPrefixProducts`; 057: `unitFractionTriple`, `knapsackWithSolutionCount` |
| CSES 2215 Monotone Subsequences | https://cses.fi/problemset/task/2215 | `14-Web Pages/079-cses_2215-monotone_subsequences.html` | `47b5c10c65b55943b45c504179803e4a382d0bcc24fad73ea77efb9b79261d89` | 060: `permutationWithMonotoneLength` |
| CSES 3423 Permutation Prime Sums | https://cses.fi/problemset/task/3423 | `14-Web Pages/079-cses_3423-permutation_prime_sums.html` | `2668cf7dc0f7f9d2d463dbd0d1bb0427353bf2b5d577f1c4c2333b8c5db381e8` | 060: `permutationsPrimeSums` |
| maspypy/library seq/famous/simple_permutations.hpp (commit a00811c) | https://maspypy.github.io/library/seq/famous/simple_permutations.hpp | `14-Web Pages/057-github_maspypy_seq_famous_simple_permutations-simple_permutations.hpp` | `99bbb2484b28f34283b37a988e31682befe2aa43966839624d71a1e5f769f36d` | 060: `simplePermutation` |
| CSES 1665 Coding Company | https://cses.fi/problemset/task/1665 | `14-Web Pages/079-cses_1665-coding_company.html` | `c63d5b8ce5bc8963f20ebfce32a20f2014aa1b0aed18f75629633694864ee51b` | 061: `teamSpreadPartitionCount` |
| suisen-cp/cp-library-cpp library/datastructure/ZDD.hpp (commit c49e847) | https://suisen-cp.github.io/cp-library-cpp/library/datastructure/ZDD.hpp | `14-Web Pages/057-github_suisen_cp_library_datastructure_zdd-zdd.hpp` | `26172c61cf59851782988b012fd44ff2a61ee325d8f546fe0a8984edb4ababee` | 063: `Zdd::change`, `Zdd::onset0`, `Zdd::onset1`, `Zdd::offset`, `Zdd::symmetricDifference`, `Zdd::restrict`, `Zdd::permit`, `Zdd::longestSet` |

## Fetched 2026-12-22 (SUP26 Limits Recheck)

Read through the codeforces.me mirror, since codeforces.com answered with a bot check.

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| Codeforces 1227A Math Problem | https://codeforces.com/problemset/problem/1227/A | `14-Web Pages/080-codeforces_me_1227a-math_problem.html` | `cd75af50c22589667e082dea22981e2d706d2ffdeb02c126ed2930dcda20ba0d` | 009: `shortestIntervalTransversal` |

## Fetched 2026-12-22 (DS02 Follow-up)

Read by the DS02 follow-up on Data Structures row 005, which found this operation of row 029.

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| Luogu P4095 | https://www.luogu.com.cn/problem/P4095 | `14-Web Pages/081-luogu_p4095-eden_dolls.html` | `1e0d6cdf374668694b3a197649c055829c49f1e49fc8fcb221e63fa8cb2f155b` | 029: `boundedKnapsackExceptItem` |

## Fetched 2026-12-25 (Omission Sweep)

Operations adopted from the scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)). The scan read every linked file and statement; copies are in `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip` (SHA-256 `cccb63998b0bd183251ba6d95b6ee333a847eb34f095c74b3bcce3ccc0af1904`), and a library link names the commit read.

`Contract` describes the linked library file. Where the operation's name is narrower, the judge problem asks only that part, and the rest waits in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>). `Key` names the sources that ask for the operation (`09-sources.md`, Scope Matching); a linked library not named there is a lead or has no source key.

| Row | Operation | Contract | Key | URL |
|---|---|---|---|---|
| 008 | countSubarraysMedianAtMost (x) | array and threshold; number of subarrays whose median is at most x, by +-1 prefix walk; O(n) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Count%20subsegs%20with%20median%20leq.cpp https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Subarray_Median_Order.cpp |
| 008 | medianOfSubarrayMedians | k-th smallest median over all subarrays by binary search over the count; O(n log n) | ATCODER | https://atcoder.jp/contests/arc101/tasks/arc101_b https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Subarray_Median_Order.cpp |
| 008 | rearrangeWithoutFixedValues (a_i != m_i) | two multisets a and m of length n; order a so that a[i] != m[i] for every i, or report none; O(n) after grouping | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Derangement%20solver.cpp |
| 008 | subarrayMexHistogram | integer array; for every k, the number of nonempty subarrays whose mex is k; O(n log n), O(n) memory | YUKI | https://yukicoder.me/problems/no/3466 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Range_Mex.cpp |
| 008 | lowerLargestElements (total k, least maximum) | lowers elements by k units in total so that the maximum is smallest, and returns the array; O(n log n) (user decision 2026-12-25) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Decreasing%20elements%20of%20sorted%20array.cpp |
| 008 | longestArithmeticProgression (largest subset, positions) | n values; positions of a longest progression with positive difference, order ignored (Timus 1395); our form is the standard O(n^2) DP (the source sorts, hashes and prunes, O(n^3) worst case) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Longest%20increasing%20arithmetic%20progression.cpp |
| 008 | exactExtremaSubarrays (count) | array, a <= b; number of subarrays with minimum exactly a and maximum exactly b, and the longest one; O(n) | ATCODER, LEETCODE | https://atcoder.jp/contests/abc247/tasks/abc247_e https://leetcode.com/problems/count-subarrays-with-fixed-bounds/ https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Exact_Subarray_Extrema.cpp |
| 008 | countPartitionsAvoidingSum (one forbidden part sum) | signed array, set of k forbidden sums; number of splits into contiguous parts with no part sum forbidden, in any ring; expected O(n k) | ATCODER | https://atcoder.jp/contests/abc370/tasks/abc370_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Forbidden_Sum_Partitions.cpp |
| 008 | countInversionLimitedPartitions (each part at most K inversions) | array, K; number of splits into parts with at most K inversions each, and the leftmost valid start per right end; O(n log n) | ATCODER | https://atcoder.jp/contests/typical90/tasks/typical90_ck https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Inversion_Limited_Partitions.cpp |
| 008 | lisMembership (each index in no, some or every LIS) | array, strict or not; per index none, some or all longest increasing subsequences (toyuzuko: only whether in some); O(n log n) | ATCODER, YUKI | https://atcoder.jp/contests/abc354/tasks/abc354_f https://yukicoder.me/problems/no/1804 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/LIS_Statistics.cpp https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/subseq.py https://github.com/firiexp/library/blob/c2ed521/dp/lis.cpp |
| 008 | longestBitonicSubsequence (strict/non-strict, witness) | array; longest subsequence that rises then falls, with indices and peak (toyuzuko: length); O(n log n) | ATCODER | https://atcoder.jp/contests/typical90/tasks/typical90_bh https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Longest_Bitonic_Subsequence.cpp https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/subseq.py |
| 008 | subrectangleSumCount (sum equal to a target) | signed matrix, target; number of non-empty subrectangles with that sum; expected O(min(h,w)^2 max(h,w)) | LEETCODE, ATCODER | https://leetcode.com/problems/number-of-submatrices-that-sum-to-target/ https://atcoder.jp/contests/abc410/tasks/abc410_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Target_Sum_Subrectangles.cpp |
| 008 | boundedZigzagSubsequence (step sizes in [lo, hi], weighted, witness) | values, weights, step bounds; maximum-weight alternating subsequence whose neighbours differ by lo to hi, with witness; O(n log n) | ATCODER | https://atcoder.jp/contests/awc0207/tasks/awc0207_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Bounded_Zigzag_Subsequence.cpp |
| 008 | intervalLis (each element chosen from its own range) | n integer ranges [l_i, r_i]; least tail for each length of a strictly increasing subsequence with free choice in each range; O(n log n) with a treap | YUKI | https://yukicoder.me/problems/no/686 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Interval_LIS.cpp |
| 008 | maximumProductOfK (signed) | signed array, k; largest product of exactly k elements, exact or by magnitude with the result mod p; O(n log n) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Max%20product%20of%20k.cpp |
| 008 | shortestCoveringWindow (required multiset) | sequence and required multiset; shortest subarray holding it, or 0; expected O(n) | LEETCODE | https://leetcode.com/problems/minimum-window-substring/ https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/window.py |
| 008 | shortestSubarraySumAtLeast (negative values allowed) | signed array, bound; least length of a non-empty subarray with sum at least the bound, or 0; O(n) with a monotone deque of prefix sums | LEETCODE | https://leetcode.com/problems/shortest-subarray-with-sum-at-least-k/ https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/window.py |
| 008 | subarraySumRangeCount (sum in [lo, hi]; positive values also with a greatest length) | signed array, optional sum bounds, length bounds; number of matching subarrays; O(n log n), O(n) when nonnegative (toyuzuko: nonnegative, upper bound only) | LEETCODE, ATCODER | https://leetcode.com/problems/count-of-range-sum/ https://atcoder.jp/contests/awc0198/tasks/awc0198_d https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Subarray_Sum_Counts.cpp https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/window.py |
| 008 | prefixLisQueries (prefix, values at most x) | offline queries (r, x); LIS length of a[0, r) using values at most x; O((n + q) log n) | ATCODER | https://atcoder.jp/contests/abc393/tasks/abc393_f https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/sequence/subseq.py |
| 008 | subarrayTripleBalance (three symbols with distinct frequencies) | text and three distinct symbols; number of substrings by equality of the three counts; prefix differences in a hash map, O(n) expected | ATCODER | https://atcoder.jp/contests/abc455/tasks/abc455_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Three_Symbol_Frequency_Counts/components/body.inc |
| 009 | maxUnionOfKIntervals | n intervals; largest union length of exactly k of them; DP O(kn log n) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Dynamic%20programming/Max%20union%20of%20k%20contiguous%20segments.cpp |
| 009 | maximumWeightStabbing (any number of points) | weighted intervals (negative weights in the free form); points maximizing the total weight of intervals hit, witness; O((n+m) log n), at most K points with a further log W by Lagrangian search | ATCODER | https://atcoder.jp/contests/dp/tasks/dp_w https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Weighted_Interval_Stabbing.cpp |
| 013 | fractionalKnapsack | items (value, positive weight), capacity; best value when items may be split; O(n log n) | AOJ | https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=ALDS1_15_B https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/optimization/knapsack.py |
| 014 | orbitFold (monoid product of the first k states, 64-bit k) | the first k states of x, f(x), ... in order through an associative operation, 64-bit k; the judge problem asks their sum, and the general fold is an exception of the user (user decision 2026-12-25) | ATCODER | https://atcoder.jp/contests/abc179/tasks/abc179_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/State_Cycle.cpp https://github.com/miscalculation53/library/blob/01a8b18/algo/orbit_cycle.hpp |
| 016 | sierpinskiIndex2D | point in a 2^k square; position on the Sierpinski curve; O(k) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/MO/Space-filling%20curves/Sierpinski%20curve.cpp |
| 016 | peanoPoint2D (base-3 Peano curve) | distance along the curve, dimension K, order; coordinates; K = 2 gives the operation | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/MO/Space-filling%20curves/Peano%20curve.cpp |
| 018 | sobolSequence (given irreducible polynomial) | polynomial over GF(2), bit count; i-th term of a one-dimensional Sobol sequence, scaled to an interval; O(bits) | NOYA | https://github.com/noya2ruler/noya2_Library/blob/91736c7/misc/QMC.hpp |
| 028 | romanEncode, romanDecode (1 to 3999) | integer 1..3999 to and from Roman numerals; O(1) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Roman%20numeral%20system.cpp |
| 028 | numberToWords (English) | integer with absolute value below 10^45; English words; linear in the digits | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Number%20to%20text%20%28eng%29.cpp |
| 031 | MixedRadix (big-integer value): capacity, encode, decode | Positive radices, most significant first; capacity, encode(digits), decode(value) with a product tree over big integers, O(D log^2 D log n); wery0 packs several sequences of different bases into base-b digits in O(output x input) | WERY | https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Math/Mixed_Radix.cpp https://github.com/wery0/CP-library/blob/9f81524/Math%20%26%20number%20theory/Base%20change%20universal.cpp |
| 031 | minimizeShiftedDigitSum (one shift added to every number) | N numbers, base D; least sum of digit sums of A_i + x over x >= 0; O(N D log_D max) by carry order | POTATO | https://github.com/potato167/po167_library/blob/b16641a/no_test/minimize_digit_sum.hpp |
| 032 | minimumWeightSetCover (witness) | m sets with costs over n small elements; least total cost cover with the chosen sets, or none; O(m 2^n) | ATCODER | https://atcoder.jp/contests/abc142/tasks/abc142_e https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/optimization/cover.py |
| 033 | maximalDominoPackingCount (inclusion-maximal, height 3) | h <= 5, width up to 2^64, modulus; number of domino placements that are perfect, arbitrary or maximal (no further domino fits); transfer-matrix power | YUKI | https://yukicoder.me/problems/no/621 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Narrow_Grid_Domino_Packings.cpp |
| 039 | meetingRoomSimulation (fixed number of rooms, waiting meetings) | n rooms, meetings with start and length; smallest free room, delayed meetings keep their length; actual start and room of each; O(m log) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Meeting%20simulator.cpp |
| 039 | scheduleMaximumTasks (durations of any sign, order) | tasks with duration (zero and negative allowed) and latest finish, start time 0; largest number of schedulable tasks and an order; O(n log n) (user decision 2026-12-25) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Algorithms/Task%20scheduler.cpp |
| 051 | hexSpiralIndex, hexSpiralPoint | index on a hexagonal spiral to and from axial coordinates; O(sqrt n) as written, closed form possible | DNX | https://github.com/dnx04/algo/blob/114e91e/misc/HexGrid.h |
| 051 | WallGrid: insert, erase, nearest (four directions) | sparse set of walls on an unbounded grid; nearest wall up, down, left or right of a cell, and the cell before it; O(log n) | ATCODER, KEMUNIKU | https://atcoder.jp/contests/abc370/tasks/abc370_d https://atcoder.jp/contests/abc241/tasks/abc241_f https://github.com/kemuniku/cplib/blob/fc8f17f/src/cplib/utils/grid_searcher.nim |
| 051 | streetGridDistance (streets at multiples of b) | two points on lines x = bZ or y = bZ; shortest distance along streets; O(1) (user decision 2026-12-25) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Distance%20between%20points%20on%20lattice%20grid.cpp |
| 052 | expressionValues (every parenthesization) | expression without precedence and user operators that may refuse; set of values over every evaluation order; interval DP over value sets | LEETCODE, AOJ | https://leetcode.com/problems/different-ways-to-add-parentheses/ https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=2255 https://github.com/kuhaku-space/algo/blob/c74e8aa/lib/parser/ambiguous_expr.hpp |
| 054 | ModularPairSums: countAtMost, kth ((a_i + b_j) mod m) | two arrays reduced mod m (64-bit); pairs with (a+b) mod m <= x in O(n+m') and the k-th smallest in O((n+m') log m) after sorting | YUKI | https://yukicoder.me/problems/no/1597 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Modular_Pair_Sum_Order.cpp |
| 054 | maximumAllowedPair (largest a_i + b_j outside forbidden pairs) | two arrays, p forbidden index pairs; best allowed sum with its pair, or none; O(n + m + p + min(n,m) log k) | ATCODER | https://atcoder.jp/contests/abc331/tasks/abc331_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Maximum_Allowed_Pair.cpp |
| 057 | PalindromicNumbers (decimal): next, prev, index | walks the decimal palindromes from a given palindrome and tracks its index; O(1) amortized per step | WERY | https://github.com/wery0/CP-library/blob/9f81524/Data%20structures/Palindrome%20numbers%20enumerator.cpp |
| 057 | lineChipFiring (final positions and number of moves) | up to 2^20 chip positions on a line, two chips on one cell move apart by one; final positions and total moves; O(n log n) by merging clusters | YUKI | https://yukicoder.me/problems/no/3801 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Algorithm/Line_Chip_Firing.cpp |
| 057 | blockAndWholeCyclicShifts (offline rotations of every block or the whole array) | array of n, block size k dividing n; offline rotations of every block or of the whole array; final array in O(n + q) (user decision 2026-12-25) | WERY | https://github.com/wery0/CP-library/blob/9f81524/Other/Periodic%20cyclic%20shifts%20simulation.cpp |

Returned from the backlog by this section: `peanoPoint2D`.
