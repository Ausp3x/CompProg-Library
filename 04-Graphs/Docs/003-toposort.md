# 003-toposort.hpp — Evidence

Owned by package GR01 (graph foundations, with `001-graph.hpp`, `002-traversal.hpp` and `004-dsu.hpp` through `006-mst.hpp`); see the [common graph contract](00-notes.md#rows-0106-gr01-and-gr02).

## Contracts

### TopologicalResult, topologicalSort and topologicalSortDfs

Every operation requires a directed graph and ignores weights. `topologicalSort(g)` is Kahn's algorithm with a FIFO queue (O(n + m)). `topologicalSortSmallest(g)` and `topologicalSortLargest(g)` run Kahn with a min-heap and a max-heap (O(m + n log n)) and return the lexicographically smallest and largest orders. `topologicalSortEarliest(g)` returns the order whose position array is lexicographically smallest: vertex 0 as early as possible, then vertex 1, and so on (the "labeling" problem). It is not the smallest order in general: with arcs `2 -> 0` and vertex 1 free, the smallest order is `1 2 0` and the earliest `2 0 1`. Parallel arcs count separately in in-degrees. `topologicalSortDfs(g)` returns the reverse finishing order of `dfsForest(g)`: roots in increasing vertex order, out-arcs in adjacency (ID) order. On a cycle, `acyclic` is false, `order` is empty and `cycle` is a directed witness from `dfsForest`. `unique` is true exactly when the order is the only topological order; an empty or one-vertex graph has a unique order, and a cyclic graph has `unique = false`.

Correctness of the heap sorts: Kahn may emit any ready vertex next, and every prefix it builds extends to a complete order, so taking the smallest (largest) ready vertex at each step is lexicographically optimal at every position. `topologicalSortEarliest` runs the max-heap sort on `g.reverse()` and reverses the result. The reversed order fills positions from the back, and putting the largest available sink last minimizes the position of vertex 0, then that of vertex 1 among such orders, and so on (the classic exchange argument; the smallest-first greedy on `g` fails, as the example shows). The reverse graph costs O(n + m) memory.

A topological order is unique exactly when every consecutive pair is joined by an arc. If a consecutive pair `x, y` has no arc `x -> y`, no path joins them either (it would pass through vertices strictly between them), so swapping them gives a second order; conversely, a Hamiltonian path fixes the order. `toposort_detail::ordered` checks this in O(n + m) for Kahn and DFS orders.

Printing (`03-cpp.md`, Printing): `<<` writes `acyclic`, `order`, the vertices of `cycle`, its arcs and `unique`, one line each (an empty list an empty line); the `debugView` hook records the four fields by name, `cycle` as a `CycleWitness`. Both are O(n).

### GenerationsResult and topologicalGenerations

`topologicalGenerations(g)` returns `layers`, where `layers[i]` holds, in increasing vertex order, the vertices whose longest incoming path has exactly `i` arcs (NetworkX `topological_generations`). Each layer is an antichain and the layer count equals the vertex count of a longest path, so the layers are a minimum antichain partition (Mirsky's theorem). On a cycle `acyclic` is false, `layers` is empty and `cycle` is the witness of `topologicalSort`. A longest-path DP along the FIFO order computes the levels and a bucket pass emits them sorted, O(n + m). `<<` writes `acyclic`, each layer, the vertices of `cycle` and its arcs, one line each; the `debugView` hook records the three fields by name.

### allTopologicalSorts

`allTopologicalSorts(g, limit)` asserts `limit >= 0`; under `NDEBUG` a negative limit ends the call in O(n + m). It returns up to `limit` distinct topological orders, all of them when there are at most `limit`. The result is empty exactly when `limit == 0` or `g` has a cycle, which `topologicalSort` checks first, so a cyclic graph never starts an exponential search; an empty graph has one empty order. The first order is `topologicalSort(g).order`; the order of later outputs is unspecified.

Enumeration is Varol and Rotem's algorithm (Knuth, TAOCP 7.2.1.2, Algorithm V; user decision 2026-11-14, replacing Knuth–Szwarcfiter backtracking, which cost Θ(n + m) per order on a dense DAG). Vertices are relabelled by their position in the Kahn order, so the identity is a topological order. Element `k` (from `n - 1` down) moves one place left past its neighbour `l` unless `l -> k` is an arc; when it cannot move, it rotates back to its home position `k` and the next smaller element tries. Invariant: while `k` moves, every larger element is at home to its right, so its left neighbour `l` is smaller. The elements below `k` keep their relative order during its sweep, so the sweeps form a mixed-radix counter in which every linear extension appears exactly once. Two neighbours in a linear extension are comparable only through a direct arc, since a path between them would pass through a vertex placed between them, so one arc test per step suffices: a lookup of the label pair `l * n + k` in a `HashSet<lng>` (`02-Data Structures/061-hashmap.hpp`) of the relabelled arcs, parallel arcs stored once, O(1) expected. Each output costs O(n) for its copy, O(n) for the failed tests of the larger elements, and the rotations, which earlier moves pay for, so the bound is O(n + m + limit * n) expected time and O(n + m + limit * n) memory with the output. The hash set replaced binary search in sorted predecessor lists, O(log n) per test, on the 2026-11-27 counter A/B ([Benchmarks](#benchmarks)). The search is iterative.

### Lite Forms

`003-toposort_lite.hpp` (`03-cpp.md`, Lite Forms) holds a form of every function of the row, over adjacency lists `g` of the heads of each vertex in `[0, n)` (`00-notes.md`, Lite Forms). Every form gives the header's results on the graph whose arcs have the lists' order, with one field changed: `cycle` is the closed list of vertices `v, ..., v` of the header's witness, without its arcs, since the lists hold no arc IDs. Grab prints, printing not counted:

- `topologicalSortLite` 49 lines, `topologicalSortSmallestLite` and `topologicalSortLargestLite` 57 each, `topologicalSortEarliestLite` 62, `topologicalSortDfsLite` 38: the header's algorithms, returning `TopologicalResultLite` (`acyclic`, `order`, `cycle`, `unique`). They share `inDegreesLite`, `kahnHeapLite` (Kahn over a `priority_queue`), `dfsOrderLite` (one iterative DFS giving the reverse finishing order, or the first cycle it closes, which is `dfsForest`'s) and `orderedLite`, which counts the consecutive pairs joined by an arc by scanning each vertex's list once.
- `topologicalGenerationsLite` 71 lines, returning `GenerationsResultLite` (`acyclic`, `layers`, `cycle`).
- `allTopologicalSortsLite` 80 lines: Varol and Rotem's enumeration with the header's output order, its arc set an `unordered_set` under a time-seeded mixing hash in place of `HashSet`, so the bound stays O(n + m + limit * n) expected. A negative limit is outside its domain and not asserted.

Kept assertion: every head lies in `[0, n)`, checked where the lists are first read (`inDegreesLite`, `dfsOrderLite`, the reversal of `topologicalSortEarliestLite`). The hooks of the two result structs record their own fields; the forms have no `<<`.

### Legacy Mapping

- `topologicalSort(g, true)` → `topologicalSortSmallest(g)` (flags choosing between operations become named mirrors, user decision 2026-11-14); `topologicalSort(g, false)` → `topologicalSort(g)`.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `allTopologicalSorts`
  - Guard, `if (limit <= 0 || !t.acyclic) { return res; }`: a negative limit, which the assertion rejects, returns no order under `NDEBUG`; with `limit == 0` in its place it would return one.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/003-toposort_tester.py` uses the shared contest runner: optimized `-O2 -DNDEBUG`, checked `-g -D_GLIBCXX_DEBUG` (`-O0` in quick, `-O1` in full and stress), and `-O1` ASan/UBSan in full and stress. Full runs 4,697 exhaustive graphs (loopless through four vertices, looped through three) and 1,200 random graphs, each with a parallel-edge variant when it has an edge. Quick uses smaller exhaustive domains, 100 random cases and 4,000-vertex chains, to stay inside the 10 s quick bound; stress raises random counts to 10,000 and chains to 500,000. Every operation also runs on `CsrGraph`. The all-ready heap fixture has 2,000 vertices because checked libstdc++ validates the whole heap on each operation; the 200,000-vertex deep cases remain.

| Operation | Test | Oracle |
|---|---|---|
| `topologicalSort` (Kahn FIFO), `TopologicalResult: acyclic, order, cycle` | Exhaustive and random graphs, parallel arcs; 200,000-vertex chains and closed chains; oriented witnesses | Independent permutation enumeration through seven vertices gives existence |
| `topologicalSortSmallest`, `topologicalSortLargest` | Same corpus; 2,000 simultaneously ready vertices; 200,000-vertex ascending and descending chains | The first and the last valid permutation |
| `topologicalSortEarliest` | Same corpus; the hand-solved `2 -> 0` case; a deep case (free odd vertices, descending even chain) where it differs from the smallest order | The valid permutation with the lexicographically smallest position array |
| `topologicalSortDfs` | Same corpus | Permutation enumeration for validity; through 2,000 vertices the exact reverse finishing order of an independent recursive DFS (roots increasing, arcs in adjacency order) |
| `TopologicalResult: unique` | Same corpus; a chain with skip arcs, with and without one missing link | Fewer than two valid permutations |
| `GenerationsResult`, `topologicalGenerations` | Same corpus, deep chains, cyclic cases with witnesses | Longest incoming path per vertex by n rounds of arc relaxation |
| `allTopologicalSorts` | Limits 0, 1, count − 1, count and `INT_MAX`; cyclic graphs; n = 0; a 20-vertex antichain at limit 1,000; two disjoint chains (all C(2a, a) orders, and limit 1,000 at a = 10); a transitive tournament of `c` vertices with some doubled arcs beside `f` free vertices ((c + 1)⋯(c + f) orders: all of them at c = 8 (quick) or 30, f = 3, and limit 1,000 at c = 300, f = 8 outside quick) | The set of valid permutations; distinctness, validity, `min(limit, count)` outputs, first order equal to `topologicalSort` |
| `TopologicalResult`, `GenerationsResult`: `<<` and `debugView` | `printing()`: a default value, an acyclic and a cyclic result of each, and the hooks of `TopologicalResultLite` and `GenerationsResultLite` on the same three | Literal expected text |
| Lite forms: `topologicalSortLite`, `topologicalSortSmallestLite`, `topologicalSortLargestLite`, `topologicalSortEarliestLite`, `topologicalSortDfsLite`, `topologicalGenerationsLite`, `allTopologicalSortsLite` | Every `Graph` case above, through the same test functions (`graphCase<Lite>`, `enumerations<Lite>`) | The oracles above, and identity with the header's result, the cycle's vertices included |
| Preconditions | 14 assertion probes: every sort, `topologicalGenerations` and `allTopologicalSorts` on undirected graphs, `allTopologicalSorts` with limit −1, and a head n and a head −1 in the lists of `topologicalSortLite`, `topologicalSortEarliestLite` and `topologicalSortDfsLite` | Expected assertion failure |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 1,529 tokens identical. Printing: `<<` and hooks of `TopologicalResult` and `GenerationsResult`, with the printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `003-toposort_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed the cost lines of `<<` and the tester's docstring; the quick sizes of the chain and width tests also shrank to keep the checked quick run short.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `003-toposort full g++` | PASS, 3 configurations, 13,348,043 to 13,348,046 checks per configuration, 14 assertion probes; `MEMORY peak=1155MB` |
| `003-toposort full g++-14` | PASS, the same counts, `MEMORY peak=1173MB` |
| `003-toposort stress` | PASS, 3 configurations, 52,306,471 checks per configuration, `MEMORY peak=1628MB` |
| `003-toposort coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/003-toposort_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/003-toposort_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/003-toposort_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-22, header blob `9720756adc44`; `05-testing.md`, Coverage), the stage `003-toposort coverage` of the run above:

Coverage run (2026-12-22, lite blob `061531b2b1b1`), the same stage, for `003-toposort_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/003-toposort_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 87 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 96 lines, the same
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/003-toposort_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 38 branches, 7 with an outcome never taken; Lite: 42 branches, 4
```

- Branch outcomes never taken: the failure paths of the assertions on lines 67, 80, 87, 94, 103 and 127, and in the Lite form 25, 46 and 83; and the exit of `while (true)` at line 138 and, in the Lite form, line 134, a constant.

`--configuration optimized|checked|ASan-UBSan` selects one build for a targeted retry.

Machine code (2026-12-25, header blob `7f94d27ae90e`, base blob `9720756adc44`): identical against ed5217f1f54a, 3 builds, 961 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `d133fc4716a7`, base blob `061531b2b1b1`): identical against ed5217f1f54a, 3 builds, 961 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

`allTopologicalSorts` arc test, 2026-11-27 (experiment none): the hash set of the current header against the previous header's binary search in sorted predecessor lists, with the same enumeration. The scratch rig built each graph, ran one variant once and folded every order into a checksum; both forms gave identical checksums on every row. Counters: `perf stat -r 5 -e cycles:u,instructions:u`, minus a construction-only run of the same graph; GCC 15.3, `-std=gnu++20 -O2 -DNDEBUG -falign-functions=64 -falign-loops=32`, Intel Core i9-11900H, under the exclusive reservation of `_00_memory_cap.py --alone`.

| Workload (n, orders) | Cycles, binary search → hash (ratio) | Instructions (ratio) |
|---|---|---|
| Transitive tournament on 300 vertices, every arc 64 times, and 8 free vertices (308, 100,000) | 603M → 548M (0.91) | 1,602M → 1,213M (0.76) |
| The same tournament with single arcs (308, 100,000) | 510M → 423M (0.83) | 1,481M → 997M (0.67) |
| Two disjoint 10-vertex chains (20, all 184,756) | 51M → 49M (0.96) | 142M → 146M (1.03) |
| Antichain (20, 2,000,000) | 562M → 578M (1.03) | 1,445M → 1,431M (0.99) |
| Random DAG, each forward pair an arc with probability 1/8 (40, 1,000,000) | 521M → 558M (1.07) | 1,018M → 1,019M (1.00) |
| Random DAG, 4 forward arcs per vertex within 50 labels (2,000, 20,000) | 297M → 297M (1.00) | 493M → 492M (1.00) |
| Random DAG, probability 1/4 (200, 300,000) | 534M → 528M (0.99) | 926M → 910M (0.98) |

Three interleaved rounds of `perf stat -r 10` on the two dense tournaments and the two random DAGs of 40 and 200 vertices repeated the dense gains (cycle ratios 0.83 to 0.91 in every round). The 40-vertex row averaged 526M against 534M cycles (+1.5%) and the 200-vertex row 532M against 534M, both with equal instruction counts, so the 1.07 above is noise. No row is more than 3% slower. A hybrid that kept binary search for predecessor lists of at most 8, 16 or 32 labels matched the hash on every row and was not adopted, since it gains nothing for its extra code. The hash set stores each distinct arc once in slots of 16 bytes at a load of at most one half, which is more memory than the 4-byte predecessor labels it replaces, inside the same O(n + m) bound.

## Sources

Retrieved and inspected on 2026-09-27; no source code was copied. The 2026-11-14 additions follow the pages in [00-sources.md](00-sources.md#fetched-2026-11-14-gr01) (definitions only, no code copied).

| Source | Inspected claims and use |
|---|---|
| [OI Wiki, 拓扑排序](https://oi-wiki.org/graph/topo/) (updated 2026-04-23) | Kahn, DFS and heap-based lexicographic ordering. |
| Varol and Rotem (1981) and Knuth, TAOCP 4A §7.2.1.2, Algorithm V, read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)) | `allTopologicalSorts` follows Algorithm V step by step. Varol and Rotem run their procedure in this direction in their Table 2 and allow at most N − 1 rotations between two outputs. The cost argument under Contracts is this package's own. |

The completeness sweep sources are in [00-sources.md](00-sources.md#fetched-2026-10-07-gr01gr02-re-audit); omitted candidates are in [00-notes.md](00-notes.md#gr01-and-gr02-re-audit-2026-10-07). Legacy: the old Team Notebook `old_topo.cpp` was inspected; its recursive reverse postorder is replaced by the iterative implementation.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 拓扑排序, 有向无环图, 拓扑序, 字典序最小拓扑序, 有向图判环, 字典序最大拓扑序, 反图最大堆, 拓扑分层, 所有拓扑序; lexicographically largest topological order, labeling balls (smallest inverse permutation), topological generations, all topological sorts.

## History

- 2026-09-27: original GR01, full suite (seed 20260927) passed on g++ 16 with integration and 61 package probes; stress not run.
- 2026-10-07: re-audit, added `TopologicalResult::unique`; 2 findings fixed (brace rule, complexity line placement); full suite passed on g++ and g++-14, stress passed; independent review: findings 1–3, 5 and 7–14 confirmed fixed, no correctness defect.
- 2026-10-12: GR01 prune, the cyclic result takes its witness from `dfsForest(g).cycle` (`findCycle` removed); full suite passed on g++ and g++-14, stress passed; independent review: no correctness defect.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-14: GR01, flag ruling (user decision 2026-11-14): `topologicalSort(g, true)` became `topologicalSortSmallest`; added `topologicalSortLargest`, `topologicalSortEarliest`, `topologicalGenerations` and `allTopologicalSorts`; full suite passed on g++ and g++-14, stress passed; independent review: 8 findings (allTopologicalSorts unbounded under NDEBUG for a negative limit, comment cap, missing complexity symbols and output terms, addCycle on an empty list under NDEBUG, duplicated in-degree and layer loops, evidence wording, an unqualified std name) fixed.
- 2026-11-14: /finish GR01, independent audit: 12 findings (1 medium, 11 low) fixed; `allTopologicalSorts` became Varol–Rotem enumeration with binary-searched predecessor lists (user decision 2026-11-14), O(n log n) per order instead of Θ(n + m); the direct `001-graph.hpp` include; an exact recursive oracle for `topologicalSortDfs` and dense tournament enumerations; full suite passed on g++ and g++-14, stress passed. Review of the fix diff: 8 low findings (evidence wording, probe text match, stderr restore, a notes line for the bounded BFS) fixed.
- 2026-11-27: GR01 limits recheck (experiment none): the review found the stale reason for keeping binary search in `allTopologicalSorts`; a counter A/B on GCC 15 adopted a `HashSet` arc test (dense DAGs 9–17% fewer cycles, no row over 3% slower), O(n + m + limit * n) expected; batch prerequisite DS49 added; full suite passed on g++ and g++-14, stress passed, extraction passed, integration passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
