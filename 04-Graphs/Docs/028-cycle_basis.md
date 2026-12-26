# 028-cycle_basis.hpp — Evidence

Owned by package GR13; omissions are in [00-notes.md](00-notes.md#gr13-2026-10-28). Contest profile: fundamental cycle and cut bases over one BFS spanning forest, GF(2) independence of edge sets, XOR walk values and a randomized cut-space hash. The row is new and has no legacy code.

## Contracts

Every builder takes an undirected `Graph` or `CsrGraph` (asserted; `isIndependentF2` reads only `g.edges.size()`); loops, parallel edges, isolated vertices and `n = 0` are allowed. Edge IDs index `g.edges`, so results stay meaningful only while the graph is unchanged.

**Printing.** Every list goes on a line of its own, its items apart by one space, with no newline after the last line (`graph_detail::writeLines` of `001-graph.hpp`); each `debugView` hook has one line per field, named as the field. `<<` costs the size of what it prints.

- `CycleBasis`: `parent_edge`, `depth`, `chords`, then one line per cycle.
- `CutBasis`: `parent_edge`, `depth`, `tree`, then one line per cut.
- `XorWalk`: `component`, `dist`, then the basis of each component, decreasing; its protected member `rows` lists those bases for `<<` and the hook.
- `CutSpaceHash`: `label` in edge ID order, on one line. A hash prints its digest (`03-cpp.md`, Printing), and here each edge has one.

### Spanning Forest

All builders use one forest. BFS starts from each unreached vertex in increasing order and scans arcs in adjacency order. `parent_edge[v]` is the edge to `v`'s parent (−1 at the root, the component's minimum vertex), and `depth[v]` is the BFS distance from that root. BFS keeps fundamental cycles short: a cycle has at most `2 · depth + 1` edges.

### CycleBasis and fundamentalCycleBasis

`chords` lists the non-forest edges in ascending ID order; loops are always chords. `cycles[i]` is the closed walk of chord `c = chords[i]` as edge IDs. It starts with `c`, goes from `edges[c].u` to `edges[c].v`, then returns to `u` along the forest path, so each edge's direction follows from the walk. A loop's cycle is `{c}`, and a chord parallel to a forest edge gives a two-edge cycle. These `m − n + c` simple cycles form a basis of the cycle space over GF(2), since each contains exactly one chord. Time O(n + m + out), where `out` is the total cycle length (at most `(m − n + c) · n`).

The cycle space of a directed graph is that of its underlying undirected graph. Build the undirected copy (`Graph(n)` with the same `addEdge` calls), which keeps the edge IDs. Each walk's direction against `edges[e]` then gives the ±1 coefficients of the integer flow basis.

### CutBasis and fundamentalCuts

`tree` lists the forest edges in ascending ID order. `cuts[i]` lists, ascending, the edges between the subtree below `tree[i]` and the rest of its component, `tree[i]` included. Loops never appear. A chord `c` lies in the cut of forest edge `t` iff `t` lies on `c`'s cycle (cut–cycle duality), and that is how the cuts are computed. The cuts form a basis of the cut space. Time O(n + m + out), where `out` is the total cut size.

### cycleSpaceDimension

`m − n + c`, where `c` is the number of components (`connectedComponents`). O(n + m).

### isIndependentF2

`isIndependentF2(g, sets)` returns whether the edge sets, read as GF(2) vectors over `[0, m)` (IDs asserted), are linearly independent. Repeated IDs inside a set cancel, so a set that cancels to empty makes the family dependent. No sets gives true, and more than `m` sets gives false. Each set is reduced in one ordered pass against the stored rows, since each row's pivot is absent from every later row. Time O(k · r · m / 64 + s) with `r = min(k, m)` and `s` the total set size. It uses packed words of its own rather than Core `BitMatrix` (row 15 is an unverified legacy excerpt); the duplicates ledger keeps it as the bool form.

### XorWalk

`XorWalk(g)` treats each weight as its 64-bit pattern `ulng(w)`. Walk values are XORs along u–v walks, and edges may repeat. `component` numbers components by increasing minimum vertex. `dist[v]` is the XOR along the forest from the root, and `basis[c]` is a Data Structures row 62 `XorBasis<false>` (no insert masks) of the chord cycle values `dist[u] ^ dist[v] ^ w` (`basis[c].b` fully reduced, sorted in decreasing order). The u–v walk values are exactly `dist[u] ^ dist[v] ^ span(basis)`: a walk differs from the forest path by an even subgraph plus edges walked twice, and any cycle value can be added by walking to the cycle and back.

- `count(u, v)`: the number of distinct walk values, `2^rank` as `ulll`, or 0 when disconnected.
- `contains(u, v, x)`: whether `x` is a walk value (false when disconnected).
- `minXorWalk`, `maxXorWalk`: assert that `u` and `v` are connected.
- `kth(u, v, k)`: the `k`-th smallest walk value, 0-based; asserts `k < count(u, v)`. In a fully reduced basis each element owns its leading bit, so choosing basis elements by the bits of `k` orders the values.

`u = v` asks for closed walks, so 0 is always a value. Build time O(n + m · 64), query O(64), memory O(n + m).

### CutSpaceHash

`CutSpaceHash(g, seed = CustomHash::rnd)` gives each chord the label `splitMix64(splitMix64(seed) + e)`, so adjacent seeds give unrelated labels. Each forest edge gets the XOR of the labels of the chords crossing its fundamental cut, computed as a subtree XOR, so the labels of any cut XOR to zero and a set outside the cut space XORs to a uniform random value. `disconnects(edges)` takes distinct IDs (asserted) and reports whether deleting them increases the number of components, using the GF(2) dependence of their labels.

Deleting `S` disconnects a component iff some nonempty subset of `S` is a cut, so true answers are always reported. A false true needs the random map to kill some nonzero vector of a space of dimension at most `k = |S|`, with probability below `2^(k − 64)`. The answer is meaningful only for small `k`: the bound is about 6% at `k = 60`, so the usable range is about `k ≤ 40`, and every set of more than 64 edges reports true at once, its 64-bit labels being dependent. 64-bit labels are an accepted limit (user decision 2026-10-28). A seed gives reproducible labels; pass a fresh seed (the default `CustomHash::rnd`) against adaptive hacks. Build O(n + m), query O(min(k, 64)^2).

### Lite Forms

`028-cycle_basis_lite.hpp` (`03-cpp.md`, Lite Forms) covers the two operations that grab in more than 88 lines, over the folder's adjacency lists ([00-notes.md](00-notes.md#lite-forms)), each undirected edge in both lists (a loop twice in its own). Neighbors out of range are asserted. Grab prints, printing not counted: `XorWalkLite` 57 lines, `CutSpaceHashLite` 45.

- `XorWalkLite(g)` takes `vector<vector<pair<int, lng>>>` and keeps every member of `XorWalk`, with equal `component` and answers; `dist` may differ by a cycle value where the lists order the arcs otherwise than the header's graph. `basis[c]` is the reduced basis itself, decreasing, equal to the header's `basis[c].b`, with insertion, reduction and selection written out in place of `XorBasis`. It inserts every arc's value instead of skipping the forest edges, whose value is 0.
- `CutSpaceHashLite(g, seed)` takes `vector<vector<int>>`. Without edge IDs, `label` maps `{u, v}`, `u <= v`, to the XOR of the labels of the parallel `u`-`v` edges and their number (doubled for a loop), and `disconnects` takes vertex pairs, one per removed copy; parallel edges leave a component split only when all of them go, so a pair with a copy left is skipped. The map gives its own bounds: build O(n + m log m), query O(k (log m + min(k, 64))). The one-sided error bound and the shortcut for more than 64 edges are the header's. The seed defaults to `rndLite`, the clock once per process (user decision 2026-12-23), the labels to `std::mt19937_64`, so they differ from the header's for one seed.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `fundamentalCycleBasis`: the state after the forest.
  - Guard, `if (g.directed) { return res; }`: under `NDEBUG` a directed graph returns the forest alone; its forest need not join the ends of every edge, so a walk would leave a root through edge −1.
- `fundamentalCuts`: the state after the forest.
  - Guard, `if (g.directed) { return res; }`: as in `fundamentalCycleBasis`.
- `isIndependentF2`: the elimination over the sets.
  - Guard, `if (sets.size() > size_t(m)) { return false; }`: time only. More than `m` vectors of dimension `m` are dependent, and the elimination would reach a zero row and return false by itself.
- `XorWalk`: the insertion of the cycle values.
  - Guard, `if (parent_edge[u] != e && parent_edge[v] != e)`: time only. A forest edge has the value `dist[u] ^ dist[v] ^ w = 0`, whose insertion changes nothing.
- `CutSpaceHash::disconnects`: the test before the elimination.
  - Guard, `if (edges.size() > 64) { return true; }`: time only. Among 65 labels of 64 bits one depends on the others, so the elimination returns true by itself.

## Aliases

- `cycleSpaceDimension`: cyclomatic number, circuit rank, nullity, first Betti number; corank of the graphic matroid.
- `fundamentalCycleBasis`: NetworkX `cycle_basis` (node lists, undirected).
- `fundamentalCuts`: fundamental cut-sets (bonds) of a spanning tree.
- `XorWalk::maxXorWalk`: Luogu P4151 maximum XOR path; `minXorWalk`: CF 845G, ABC451 G.
- `CutSpaceHash::disconnects`: BZOJ 3569 "DZY Loves Chinese II".

Search aliases (SUP24, grab --find): 环基, 环空间, 圈空间, 最大异或和路径, 最小异或路径, 基本回路, 基本割集, 割空间.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/028-cycle_basis_tester.py` runs on the shared contest runner with `-Werror` warnings: optimized, checked with 14 assertion probes, 7 of them on the Lite forms, and ASan/UBSan in full and stress. Oracle self-tests on hand cases cover every brute force below.

| Operation | Test | Oracle |
|---|---|---|
| Forest (`parent_edge`, `depth`) | `verifyBases`, a third of the graphs with shuffled adjacency; hand square with a reversed list | Separate queue BFS; roots are DSU component minima, parents one level up, every edge spans at most one level, `n − c` distinct parent edges |
| `fundamentalCycleBasis`, `CycleBasis` | `verifyBases`: every simple graph and random multigraphs with loops, isolated vertices, parallel edges; K1–K9; large shapes | Chords are exactly the non-forest edges; `m − n + c` cycles, each a simple closed walk chord-first over forest edges; Gauss–Jordan rank; Graph and CsrGraph agree; repeat call |
| `fundamentalCuts`, `CutBasis` | `verifyBases` | Brute split of the forest at each edge (8 sampled per large graph); cut–cycle duality both ways |
| `cycleSpaceDimension` | `verifyDimension` | `2^dim` equals the brute count of even-degree subsets (m ≤ 12); DSU components |
| `isIndependentF2` | `verifyIndependence` | Brute subset enumeration (k ≤ 10, m ≤ 64) or brute rank; duplicates, empty sets, no sets, k > m; cycles, cuts and summed cycles |
| `XorWalk` fields | `verifyXorFull` | DSU component ids; `dist` along the reference forest; `basis` equal to a reduced basis built from a DFS forest rooted at the maximum vertex |
| `count`, `contains`, `minXorWalk`, `maxXorWalk`, `kth` | `verifyXorSmall` (weights < 2^4, loops, parallel edges, u = v); `verifyXorFull` (full-range signed weights) | Exact walk-value sets by BFS over (vertex, xor) states; pivot basis over the other forest, full kth enumeration for rank ≤ 7, monotone samples otherwise, a rank-64 case with count 2^64 and kth(k) = k |
| `CutSpaceHash`, `disconnects` | `verifyHash` (every subset for m ≤ 8, else 100 random sets; two fixed seeds and the default); `midHash` (dense multigraphs n ≤ 12, m ≤ 80: random k in [7, 64], k = 64, chord sets, padded fundamental cuts and stars); large graphs, including 65-edge sets | Deletion DSU, exact for k ≤ 44 with fixed seeds (k ≤ 40 with the default seed; false-true odds below 2^-20 per set) and one-sided above; seed determinism and no label shift between adjacent seeds; on paths any edge disconnects, on cycles one edge does not and two do; more than 64 edges report true |
| `<<` and `debugView` of `CycleBasis`, `CutBasis`, `XorWalk`, `CutSpaceHash`; hooks of the Lite structs | `printing()` | Literal text on a triangle beside a loop with a tail, and on the empty graph |
| Lite forms: `XorWalkLite`, `CutSpaceHashLite` | `verifyXorSmall`, `verifyXorFull`, `verifyHash` and `midHash` run them beside the header on the same graphs, vertices and edge sets; `lite()` | The header's oracles, and the header's own answers; parallel copies, loops, the empty set and the default seed by hand |
| Assertion probes | `--invalid` | directed input, edge out of range, max on disconnected pair, kth out of range, duplicate and out-of-range `disconnects` ids, vertex out of range; on the Lite forms a neighbor out of range (both), a vertex out of range, min and max on a disconnected pair, kth out of range, an absent edge |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 2,179 tokens identical. Printing: `<<` and hooks of `CycleBasis`, `CutBasis`, `XorWalk` and `CutSpaceHash`, with the printing test. One other code change, from the review: under `NDEBUG` a directed graph returns the forest alone from `fundamentalCycleBasis` and `fundamentalCuts`, where a walk read `edges[-1]`. Contracts: `## Contracts` above. It also wrote the Lite forms of `028-cycle_basis_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed the two guards above, the cost line of `XorWalk`'s `<<`, and printing tests of a basis of two rows and of a component without a cycle.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `028-cycle_basis full g++` | PASS, 3 configurations, 19,702,250 checks per configuration, 14 assertion probes; `MEMORY peak=1371MB` |
| `028-cycle_basis full g++-14` | PASS, the same counts, `MEMORY peak=1385MB` |
| `028-cycle_basis stress` | PASS, 3 configurations, 19,702,250 to 61,581,065 checks per configuration, `MEMORY peak=849MB` |
| `028-cycle_basis coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/028-cycle_basis_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/028-cycle_basis_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/028-cycle_basis_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): `CutSpaceHashLite` drew its default seed from the clock for each object: now it is drawn from the clock once per process (`rndLite`; user decision 2026-12-23). In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=1351MB`) and g++-14 (`1379MB`) and in one stress round (`963MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `bf4da4e88781`; `05-testing.md`, Coverage), the stage `028-cycle_basis coverage` of the run above:

Coverage run (2026-12-23, lite blob `060cb9cff976`), the same stage, for `028-cycle_basis_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/028-cycle_basis_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 129 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 77 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/028-cycle_basis_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 54 branches, 10 with an outcome never taken; Lite: 38 branches, 7 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 13, 118, 151, 157, 160, 163, 203 and 206, and in the Lite form 24, 34, 40, 44, 50, 83 and 101; and the two guards of Internals at lines 55 and 89 (a directed graph), reached only past a violated assertion with assertions off; a scratch run under `-DNDEBUG` with ASan and UBSan took them on 2026-12-22.

The checked build (`-O1 -D_GLIBCXX_DEBUG`) runs stress at full-mode sizes (3,000 rounds, 400 hash graphs, 200,000-vertex shapes), a cap chosen when `-O0` took 42.6 s alone against a 180 s limit; the optimized and ASan builds run 15,000 rounds, 1,500 hash graphs and 300,000-vertex shapes.

Machine code (2026-12-25, header blob `6826973fd0cc`, base blob `bf4da4e88781`): identical against ed5217f1f54a, 3 builds, 1392 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `fd1aa546e523`, base blob `060cb9cff976`): identical against ed5217f1f54a, 3 builds, 1392 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

None required (Contest profile, no Barrett or Montgomery reduction). On 2026-11-03, `XorBasis<false>` matched the old mask-free basis (wall time within −9% to +7%, fewer cycles on the `disconnects`-like loop), while the masked `XorBasis<true>` would cost 18–41% ([062-xorbasis.md](<../../02-Data Structures/Docs/062-xorbasis.md#benchmarks>)).

## Sources

[00-sources.md](00-sources.md#fetched-2026-10-28-gr13): NetworkX cycles, maspypy fundamental cut, OI Wiki linear basis, AtCoder ABC451 G and the ABC419 editorial, the Gloid BZOJ 3569 post. The code was written independently from the algorithm descriptions; no catalog code was copied. The CF 845G and Luogu P4151 statements, read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)), ask for the minimum and the maximum XOR over walks with repeated edges counted and loops and parallel edges allowed, as `minXorWalk` and `maxXorWalk` define them. CF 1889E, read the same day, names no operation of this row.

## Limits and Handoffs

- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `CycleBasis::inCycleSpace`, `CycleBasis::cycleSpaceCoordinates` and `CycleBasis::enumerateCycleSpace` to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for exactly them.
- Design calls confirmed by the user (user decision 2026-10-28): the BFS forest, cycles as chord-first edge walks, `XorWalk` over walks with `ulng(w)` patterns and `count` as `ulll`, and a one-sided Monte Carlo `CutSpaceHash`.
- The dynamic fundamental cut is planned row 90 (GR75).
- Explicit cycles and cuts cost their output size, up to O(n · m). For path XOR or parity queries use `XorWalk` or the forest fields.
- `XorWalk` and `CutSpaceHash` use Data Structures row 62 `XorBasis<false>` (migrated by DS50 on 2026-11-03, user decision 2026-10-28); the private `cycle_basis_detail::insert` and `reduce` are gone.
- Minimum-weight cycle bases (`072-minimumcyclebasis.hpp`) are in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>) since restructure R3 (SUP38, 2026-12-15); cycle enumeration is row 68; general GF(2) linear algebra is Core 15 and Data Structures 62.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## History

- 2026-10-28: new row (GR13); sweep added XorWalk and CutSpaceHash; review: 3 findings fixed (cut memory term, `disconnects` cost, tests and docs); full suite passed on g++ and g++-14, stress passed.
- 2026-10-28: `/finish` audit: seed mixing, assert-only duplicate check, mid-size hash sets, shuffled adjacency, checked-build scaling; full suite passed on g++ and g++-14, stress passed.
- 2026-11-03: DS50 migrated `XorWalk` and `CutSpaceHash` onto Data Structures row 62 `XorBasis` (tester compares `basis[c].b`; branchless selects after the `/finish` benchmark); quick, full (seed 1) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-03: DS11/DS27/DS28/DS50 `/merge-pr 1`: `XorWalk` and `CutSpaceHash` use `XorBasis<false>`, removing the mask cost; quick, full (seed 1) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; quick, full, `CXX=g++-14` full and integration passed.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: the Lite form's default seed drawn once per process; full suite passed on g++ and g++-14, stress passed, with the coverage run.
