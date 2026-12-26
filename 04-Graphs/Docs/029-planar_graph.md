# 029-planar_graph.hpp — Evidence

Owned by package GR13; omissions are in [00-notes.md](00-notes.md#gr13-2026-10-28). Contest profile: a half-edge rotation system over the canonical `Graph` arcs, with face tracing, a builder from straight-line drawings, a dual graph, tree–cotree decomposition, and the s–t minimum cut of a plane network by a dual shortest path, with a max-flow witness. The row is new and has no legacy code; planarity testing is row 62.

## Contracts

### PlanarEmbedding

`PlanarEmbedding(g)` takes an undirected `Graph` or `CsrGraph` (asserted) and reads `g[v]` as `v`'s arcs in counter-clockwise order. Any rotation system is accepted, of any genus, with loops and parallel edges. Half-edges are the arcs of `g` (arc `a` runs from `arcs[a].from` to `arcs[a].to`, with twin `arcs[a].rev`), so arc and edge IDs match the input graph; to fix a rotation, permute `g.adj[v]` before building. Under `NDEBUG` a directed graph gets components, `outer` and `genus` but no faces, so every cut query returns the zero cut. That case and genus-1 cuts with negative capacities under `NDEBUG` were checked by ad-hoc ASan probes in the 2026-10-28 review, since optimized-build test inputs stay inside the domain (`05-testing.md`, Memory Safety). Fields:

- `next[a]`: the next arc on the face to the left of `a`. For `a = u→v`, it is the arc clockwise after `v→u` around `v`. `prev` is its inverse, and `next[arcs[a].rev]` steps clockwise around `a`'s tail.
- `first[v]`: `g[v][0]`, or −1 for an isolated vertex.
- `faces`: the orbits of `next` as arc lists in boundary order. Faces are numbered by scanning `v = 0..n−1` and `v`'s arcs in rotation order, starting a face at each unassigned arc. An isolated vertex gets one empty face at its scan position, so `n − m + F = 2 · components − 2 · Σ genus[c]` holds for every input. A bridge appears twice on its face.
- `face[a]`: the face to the left of `a`. The face to the right of `a` is `face[arcs[a].rev]`.
- `component`, `components`: connected components, numbered by increasing minimum vertex.
- `genus[c]`: the genus of component `c`'s rotation system, `(2 − (V_c − E_c + F_c)) / 2`, where an isolated vertex's empty face counts in its component; computed during face tracing.
- `outer[c]`: the outer face of component `c`. It is −1 unless `c` is a single isolated vertex (its empty face) or the embedding came from `fromDrawing`. Nested components are not resolved; that is point location (Geometry row 34).

Construction costs O(n + m) time and memory. `eulerCharacteristic()` is `n − m + F` in O(1); the total genus `Σ genus[c]` is `(2 · components − eulerCharacteristic()) / 2`.

**Printing.** `os << e` writes the faces, one line per face with its arc IDs in boundary order (an empty line for an isolated vertex), in O(n + m). The `debugView` hook records `first`, `next`, `prev`, `face`, `faces`, `component`, `outer` and `genus`, one line per field, by index and without following `next`.

### fromDrawing

`PlanarEmbedding::fromDrawing(g, xy)` takes a crossing-free straight-line drawing of a simple graph with distinct integer points and `|x|, |y| ≤ 2^61`. The coordinate bound and the absence of zero and repeated directions around each vertex (loops, coincident edge endpoints, parallel edges) are asserted in O(n + m); coincident points that share no edge, and crossings, are not checked. Each rotation is sorted by exact counter-clockwise angle from direction (1, 0) inclusive: half 0 is `[0, π)`, half 1 is `[π, 2π)`, and ties are broken by the sign of an `lll` cross product of differences, which stay below 2^62. A zero vector goes to half 2, so the comparator stays a strict weak order under `NDEBUG`. The embedding then sets `outer[c]` to the face with nonpositive doubled signed area: bounded faces trace counter-clockwise with positive area, the outer face traces clockwise, and a tree's single face has area 0. The area sum wraps in `ulll`, which is exact because the final value is bounded by the bounding-box area, below 2^125. O(n + m log m).

### commonFace

`commonFace(u, v)` (`u ≠ v`, asserted) returns the smallest face whose boundary contains both vertices, or −1 when there is none. An isolated vertex shares no face with another vertex. It walks both rotations, sorts `u`'s faces and searches them: O((deg u + deg v) · log deg u).

### dualGraph

An undirected `Graph` with dual vertex `f` = face `f`. Dual edge `e` joins the faces to the left and right of edge `e`'s first arc, and keeps weight `w`. Bridges become dual loops, and a primal loop becomes a dual bridge unless its two sides coincide. O(F + m).

### TreeCotree and treeCotree

Three lists of edge IDs, ascending, that partition `[0, m)`:

- `tree`: a spanning forest taken greedily in ID order with a DSU over vertices.
- `cotree`: a spanning forest of the dual taken greedily over the remaining edges, by their dual endpoints.
- `leftover`: the rest.

Euler's formula gives `|leftover| = 2 · Σ genus[c]`, so planar embeddings have no leftovers, and the dual of the complement of a primal spanning tree is then a spanning tree. This is Eppstein's tree–cotree decomposition (2003, §3); he notes the planar case and reads the genus off the leftover count, but does not write the count out. O((n + m + F) · α).

`<<` writes the three lists on a line each, in this order; the hook has one line per list.

### PlanarCut and planarMinCutDual

`planarMinCutDual(s, t, cap = {})` asserts that `s ≠ t` are in range and, when they are connected, that their component has genus 0 (`genus`, an O(1) check, so other components may be non-planar; user decision 2026-10-28) and that they share a face (`commonFace`). `cap[a] ≥ 0` is the capacity of arc `a`, so directed networks are allowed, up to `LLONG_MAX`; an empty `cap` gives both arcs the edge weight (undirected). If `s` and `t` are disconnected, the result is a zero cut with zero flow. Under `NDEBUG`, a missing common face returns the zero cut, and negative capacities (or a `cap` of the wrong size, which falls back to the weights) are clamped to 0, so Dijkstra never meets a negative cycle.

The method inserts a virtual chord `s–t` into the smallest common face `f`: the arcs of `f` from `t` round to `s` move to a new dual vertex `k`, and the rest of `f` stays at `f`. Each arc `a` becomes a dual arc from its left side to its right side with length `cap[a]`. A dual path from `f` to `k` crosses arcs from the `s` side to the `t` side, so its length is the capacity of a cut, and every cut arises this way; Dijkstra (row 05) therefore returns the minimum cut. This is the OI Wiki 平面图最小割 / BZOJ 1001 reduction with oriented dual arcs (NOI2010 海拔).

Result:

- `value`: the minimum cut, `lll`.
- `arcs`: the dual path's arcs, ascending, whose capacities sum to `value`.
- `flow[e]`: `d(right) − d(left)` for edge `e`'s first arc. Dual shortest-path distances are potentials (Hassin 1981). Feasibility follows from `d(right) ≤ d(left) + cap[a]` and `d(left) ≤ d(right) + cap[rev]`. Conservation holds because around any vertex other than `s` and `t` the differences telescope over the cyclic sequence of corner faces. At `s` and `t` the virtual chord breaks the cycle and leaves `value`.

Faces of other components get no flow. O((n + m) log(n + m)).

`<<` writes `value`, `arcs` and `flow` on a line each; the hook has one line per field.

### Lite Forms

`029-planar_graph_lite.hpp` (`03-cpp.md`, Lite Forms) takes the folder's adjacency lists ([00-notes.md](00-notes.md#lite-forms)), `vector<vector<int>>` (weight 1) or `vector<vector<pair<int, lng>>>`, with `g[v]` counter-clockwise. Without edge IDs only a simple graph has one reading as a rotation system, so loops and parallel edges are outside the domain. Arcs are numbered by tail, then by place in its list: `offset[v] + i` is the arc to `g[v][i]`, and its weight `w` is its own capacity, so a directed network gives the two directions different weights (0 where there is no arc). Grab prints, printing not counted: `PlanarEmbeddingLite` 55 lines, `fromDrawingLite` 67, `dualGraphLite` 50, `treeCotreeLite` 68, `planarMinCutDualLite` 87. The builder and the queries are free functions beside the struct, since one struct with all of them would not fit in 88 lines.

- `PlanarEmbeddingLite(g)`: `offset`, `from`, `to`, `rev`, `w`, `next`, `prev`, `face`, `faces`, `component`, `components`, `outer`, `genus`, `eulerCharacteristic` and `commonFace`, with the header's numbering of faces and components. It pairs each arc with its reciprocal in O(n + m): the arcs into `v` come sorted by tail, and one pass over them sorts the arcs out of every vertex by head.
- `fromDrawingLite(g, xy)`: `fromDrawing`, the lists in any order.
- `dualGraphLite(e)`: the dual as adjacency lists, one entry per arc in the list of its left face, so a bridge stands twice in the list of its face.
- `treeCotreeLite(e)`: the three lists as vertex pairs `u < v`, greedy in arc order; the header's result when its edge IDs follow the same order.
- `planarMinCutDualLite(e, s, t)`: `value`, the cut arcs as vertex pairs from the `s` side to the `t` side, and `flow` per arc (`flow[rev[a]] = -flow[a]`). Capacities are the weights `e.w`, which may be changed between calls.
- Kept assertions: neighbors in range, as many arcs into as out of each vertex, vertices in range, `s != t`, a common face, the size of `xy`. Dropped, since none keeps memory access in bounds: genus 0 of the component of `s`, the signs of the capacities (a negative one counts as 0 in the search, as in the header under `NDEBUG`, so the search ends), `u != v` in `commonFace`, the coordinate bound and the repeated directions.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects. All four matter only past an assertion under `NDEBUG`.

- `PlanarEmbedding`: the face tracing.
  - Guard, `if (g.directed) { return; }`: the arcs of a directed graph have `rev = -1`, which would index `next` out of range.
- `PlanarEmbedding::planarMinCutDual`: the common face and the dual arcs.
  - Guard, `if (f == -1) { return res; }`: without a common face the walk over `faces[f]` would read out of range; the result is the zero cut.
  - Guard, `lng c = cap.size() == arcs.size() ? cap[a] : arcs[a].w;`: a `cap` of the wrong size falls back to the weights instead of being read out of range.
  - Guard, `max<lng>(c, 0)`: a negative capacity counts as 0, so Dijkstra never meets a negative cycle.

## Aliases

- NetworkX `traverse_face`, Boost `planar_face_traversal`, maspypy `get_face_data` are `faces`. OGDF `rightFace` and maspypy `left_face` are `face`. OGDF `findCommonFace` is `commonFace`, and OGDF `externalFace` and maspypy face 0 are `outer`.
- OGDF `MinSTCutDijkstra` over `DualGraph` and `MaxFlowSTPlanarDigraph` are `planarMinCutDual` (cut and flow).
- Row name `primalDualTraversal` became `treeCotree` (user decision 2026-10-28). `faceOf(a)` left the row in review: it was `face[a]` behind a range assert (One API per Operation).

Search aliases (SUP24, grab --find): 平面图, 对偶图, 平面图最小割, 平面图转对偶图, 平面嵌入, 欧拉公式, 欧拉示性数, 亏格, 余树.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/029-planar_graph_tester.py` runs on the shared contest runner with `-Werror` warnings: optimized, checked with 24 assertion probes, 7 of them on the Lite forms, and ASan/UBSan in full and stress.

| Operation | Test | Oracle |
|---|---|---|
| Constructor fields `next`, `prev`, `first`, `faces`, `face`, `component`, `components`, `outer`, `genus` | `randomRotations` (multigraphs n ≤ 7, m ≤ 10, loops, multiedges, isolated vertices, random rotations of any genus); `large` (random trees and cycles up to 600,000 vertices); hand cases (n = 0, 1, single edge, loop, parallel pair, K3,3) | Own orbit computation and face numbering scan, self-checked (permutation, closed walks, lengths sum to 2m); BFS components; per-component V − E + F for `genus`; Graph and CsrGraph agree |
| `fromDrawing` rotation and `outer` | `randomDrawings` (crossing-free n ≤ 12), `midDrawings` (n ≤ 200), 300×300 grid with diagonals, `hugeDrawings` at \|x\|, \|y\| ≤ 2^61 | Own exact quarter-plane and cross-product order (validated against `atan2`), shuffle invariance, scaling and shift invariance; outer face from the lowest-then-leftmost vertex and exact face areas |
| `eulerCharacteristic` | Every embedding | `n − m + F`, even genus ≥ 0, exactly `2c` on drawings, genus ≥ 1 on K3,3 |
| `commonFace` | All pairs n ≤ 12; sampled pairs on mid drawings; grid pair with no common face | Brute face scan |
| `dualGraph` | Every embedding, repeated | Endpoints from the oracle faces, weights, bridges as loops |
| `treeCotree`, `TreeCotree` | Every embedding, repeated | Own greedy DSU over vertices then faces; sizes `n − c`, `F − c`, `2 · Σ genus[c]` |
| `planarMinCutDual`, `PlanarCut` | Every ordered face-sharing pair on drawings n ≤ 12 and genus-0 multigraph rotations, undirected plus directed capacities (zeros, up to 2^61, capacities up to `LLONG_MAX`, totals beyond 64 bits); sampled pairs on mid drawings and the grid; trees and cycles; disconnected pairs; `mixedComponents` (a drawing beside K3,3 or a genus-1 K4) and genus-0 components of mixed-genus rotations | Brute minimum over vertex subsets, `MaxFlow` (row 19), closed forms on trees and cycles; cut arcs sum to `value`, leave no positive s→t path and point away from the s side; flow bounds, conservation, net `value`, zero flow outside the s–t component |
| `<<` and `debugView` of `PlanarEmbedding`, `PlanarCut`, `TreeCotree`; hooks of the Lite structs | `printing()` | Literal text on a drawn triangle beside an isolated vertex, and on empty values |
| Lite forms: `PlanarEmbeddingLite`, `fromDrawingLite`, `dualGraphLite`, `treeCotreeLite`, `planarMinCutDualLite` | `verifyLite` on every simple graph of the sections above (drawings, rotations of any genus, mixed components, grid, tree, cycle), lists with and without weights, drawings with shuffled lists | The same checks as the header's (`compare`, `verifyCommon`, `verifyDualTree`, `verifyCutsBrute`) through an adapter that renames the arcs; every field, `commonFace`, cut value and flow equal to the header's |
| Assertion probes | `--invalid` | directed input, `commonFace(u, u)` and range, `s = t`, range, genus-1 rotations (K3,3, K4, and s, t inside the K3,3 of a mixed graph), no common face, negative capacity or weight, `cap` size, `xy` size, drawing loop, parallel edge, coincident points, coordinate 2^62; on the Lite forms a neighbor out of range (both builders), an arc without its reciprocal, vertices out of range (`commonFace`, cut), no common face, `xy` size |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 2,246 tokens identical. Printing: `<<` and hooks of the embedding and its result records, with the printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `029-planar_graph_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-22): one `@reviewer` pass over the conversion found no wrong answer on valid input; its findings changed `planarMinCutDualLite`, whose search now counts a negative capacity as 0 and ends, with a test, the cost lines of `<<` and the list of dropped assertions under Lite Forms.

The final checks, `07-checks.py` on the ten converted headers of this folder and on `014`, `027` and `085`, whose call sites changed, ran on 2026-12-22 on the final code in two parts (logs `~/.cache/cp-checks/headers-f7b72b55`). Every stage of this header passed:

| Stage | Result |
|---|---|
| `029-planar_graph full g++` | PASS, 3 configurations, 47,066,893 to 62,312,088 checks per configuration, 24 assertion probes; `MEMORY peak=1548MB` |
| `029-planar_graph full g++-14` | PASS, the same counts, `MEMORY peak=1522MB` |
| `029-planar_graph stress` | PASS, 3 configurations, 77,242,975 to 248,191,538 checks per configuration, `MEMORY peak=1188MB` |
| `029-planar_graph coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `integration`, `workspace`, `consistency`, `braces` | PASS |

The `migration` stage fails on `014`, `027` and `085` alone: only their call sites changed here, and the packages of those partial rows convert them.

```bash
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 6 --only '^extraction (ops|lite)'
python3 '96-Local Testing/07-checks.py' --headers 04-Graphs/001-graph.hpp 04-Graphs/002-traversal.hpp 04-Graphs/003-toposort.hpp 04-Graphs/004-dsu.hpp 04-Graphs/005-shortest_path.hpp 04-Graphs/007-lca.hpp 04-Graphs/008-scc.hpp 04-Graphs/014-tree_algorithms.hpp 04-Graphs/017-treeisomorphism.hpp 04-Graphs/027-blockcuttree.hpp 04-Graphs/028-cycle_basis.hpp 04-Graphs/029-planar_graph.hpp 04-Graphs/085-levelancestor.hpp --jobs 7 --only '^(?!extraction (ops|lite))'
python3 '96-Local Testing/04-Graphs/029-planar_graph_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/029-planar_graph_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/029-planar_graph_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): the `<<` of `PlanarCut` is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=1548MB`) and g++-14 (`1561MB`) and in one stress round (`1148MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `fc1484e2dc81`; `05-testing.md`, Coverage), the stage `029-planar_graph coverage` of the run above:

Coverage run (2026-12-23, lite blob `69b2f9872c87`), the same stage, for `029-planar_graph_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/029-planar_graph_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 106 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 111 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/029-planar_graph_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 58 branches, 13 with an outcome never taken; Lite: 56 branches, 7 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 50, 73, 74, 84, 100, 136, 140, 142 and 151, and in the Lite form 21, 27, 52, 69, 74, 138 and 142; and the guards of Internals at lines 53 (a directed graph) and 143 (no common face), reached only past a violated assertion with assertions off; `d.second` false at line 77, which needs an arc of zero direction, outside the domain; and the end of the loop at line 144, which always breaks, since the common face holds an arc from `t`.

`MaxFlow` cross-checks run only when every capacity is at most 2^61, because `MaxFlow::addEdge` asserts `cap + rev_cap ≤ LLONG_MAX`; the brute subset cuts cover the rest. The checked build uses quick-size mid drawings and a 40×40 grid, because libstdc++ debug mode re-checks the heap on every push and makes Dijkstra quadratic. In stress the checked and ASan builds run 2× rounds, and the optimized build 5× rounds with a 450×450 grid and 600,000-vertex trees and cycles.

Machine code (2026-12-25, header blob `50fa799fa381`, base blob `fc1484e2dc81`): identical against ed5217f1f54a, 3 builds, 1464 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `acec9254159d`, base blob `69b2f9872c87`): identical against ed5217f1f54a, 3 builds, 1464 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

None required (Contest profile, no Barrett or Montgomery reduction).

## Sources

[00-sources.md](00-sources.md#fetched-2026-10-28-gr13): maspypy planar_graph, cp-algorithms planar faces, OI Wiki planar graphs, NetworkX PlanarEmbedding, Boost planar graphs, OGDF embedding, dual graph, flow and separator pages. The code was written independently from the algorithm descriptions; no catalog code was copied. Read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)):

- Hassin (1981) sets the flow to `u(j′) − u(i′)` from dual shortest-path distances and proves saturation, the capacity bound and conservation, as argued for `flow[e]` above.
- Reif (1983) and Italiano et al. (2011) handle any `s`, `t` in undirected planar graphs, in O(n log² n) and O(n log log n).
- The NOI2010 海拔 statement (Luogu P2046) is a directed cut between two outer-face vertices of a grid, the case `planarMinCutDual` covers.

Luogu P7916 (CSP-S 2021 交通规划), read on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)), places up to 50 terminals on the outer face of a grid. That needs more than the two-terminal `planarMinCutDual`, and no claim here rests on it. Not fetched: BZOJ 1001 (search snippets only).

## Limits and Handoffs

- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `PlanarEmbedding::insertEdge`, `eraseEdge`, `splitVertex` and `contractEdge`, `homotopic`, `shortestNonContractibleCycle` and `shortestNonSeparatingCycle` from its missing list to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for them exactly (`09-sources.md`, Scope Matching; user decision 2026-12-15).
- Design calls confirmed by the user (user decision 2026-10-28): rotation `g[v]` counter-clockwise with faces on the left, an empty face per isolated vertex, `outer` −1 unless built by `fromDrawing`, `commonFace` returns the smallest face, per-arc capacities with the Hassin flow witness, greedy ID-order `treeCotree`, and clamping of negative or missized capacities under `NDEBUG`.
- Planar separators (`089-planarseparator.hpp`) are in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>) since restructure R3 (SUP38, 2026-12-15).
- `planarMinCutDual` needs `s` and `t` on a common face. General s–t pairs in plane graphs (Reif, Italiano et al.) are not covered; use row 19 `MaxFlow`.
- Embedding edits, augmentation to biconnected or maximal planar, and canonical orderings are not provided.
- Planarity testing and embedding construction are row 62; Geometry owns arrangements and point location.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## History

- 2026-10-28: new row (GR13); `primalDualTraversal` → `treeCotree`; sweep added fromDrawing, outer, commonFace, directed capacities and the flow witness; review: 8 findings fixed (NDEBUG bounds, drawing preconditions, `faceOf` removed, cost lines, tests); full suite passed on g++ and g++-14, stress passed.
- 2026-10-28: `/finish` audit: per-component `genus` and O(1) genus check, `NDEBUG`-bounded directed input, F defined, docs and provenance; full suite passed on g++ and g++-14, stress passed.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; quick, full, `CXX=g++-14` full and integration passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases (`grab --find`): OI Wiki page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and Lite forms; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: `<<` unconstrained; full suite passed on g++ and g++-14, stress passed, with the coverage run.
