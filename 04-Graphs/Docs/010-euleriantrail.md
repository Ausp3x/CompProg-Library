# 010-euleriantrail.hpp — Evidence

Owned by package GR03 (with `007-lca.hpp`, `008-scc.hpp` and `009-bridges_articulation.hpp`; GR26 `011-functionalgraph.hpp` completes GR03); omissions are in [00-notes.md](00-notes.md#gr03-and-gr26-re-audit-2026-10-07) and [00-notes.md](00-notes.md#gr03-follow-ups-2026-12-22). The header covers GR03's static Euler-trail scope. It uses the verified GR01/GR02 `Graph`/`CsrGraph` representation, accepts loops and parallel edges, ignores weights across the full `lng` domain, leaves inputs unchanged and uses iterative traversals.

## Contracts

### Scope

The row covers static Euler trails on one graph, one per component, the fewest trails that cover it, the fewest edges that give it an Euler circuit, and balanced orientations. Euler-tour counting belongs to Mathematics `023-matrixtree.hpp` (`eulerianCircuitCountBest`), Chinese postman and route augmentation to `069-tjoin.hpp`, and mixed directed and undirected Euler circuits, which need max flow, to row 30 (`mixedEulerCircuit`, planned).

### EulerTrailResult and eulerianTrail

`eulerianTrail(g,start=-1)` accepts directed or undirected input. `start=-1` chooses a valid start; any other start must be a valid vertex. A valid vertex that cannot start an Euler trail is an ordinary no-answer case, and the `exists` flag distinguishes it from an empty successful trail. On success, `vertices[i]` to `vertices[i+1]` follows the original oriented `arcs[i]`, whose logical ID is `edges[i]`, and every logical edge appears once. On failure all three vectors are empty.

A graph without edges returns the given start, or vertex zero, when it has vertices, and successful empty vectors when it has none. Isolated vertices do not obstruct a trail among the edge-bearing vertices. Loops count twice in undirected degrees and once each toward directed indegree and outdegree. Parallel edges keep their own logical IDs. The witness order is deterministic for a fixed adjacency order and start, with no lexicographic guarantee.

Necessary conditions: undirected, zero or two odd vertices, and with two the start must be odd; directed, either all vertices balanced, or one vertex with outdegree−indegree=1 (which must start the open trail), one with −1 and the rest balanced. A start in an edgeless component cannot cover nonempty input. From a valid start, Hierholzer follows unused edges and emits a vertex and its entering arc when no unused outgoing edge remains; reversing the emitted lists splices the closed excursions into one walk. Marking a logical edge consumes both undirected arcs together, loops included. Each adjacency cursor advances once, so the cost is O(n+m) time and O(n+m) storage including the result. Consuming exactly m edges verifies connectivity of the edge-bearing part; otherwise the call fails. Degree balance plus that connectivity is sufficient by the standard cycle-splicing argument, for an open trail after adding the closing edge.

### eulerianTrail Lexicographic Option

`eulerianTrail(g, start, true)` returns the lexicographically smallest vertex sequence among all Euler trails from the chosen start. With `start=-1` the automatic start is already the smallest valid one (the smallest odd vertex, the unique outdegree-surplus vertex, or the smallest edge-bearing vertex), so the result is the smallest sequence overall. Each adjacency list is copied and stably sorted by target: O(n + m * log(m + 1)) time and O(n + m) memory. Arc and edge witnesses follow the same contract; among parallel arcs the first in input order is used first. Stack Hierholzer that always takes the smallest unused arc outputs the lexicographically smallest Euler trail from its start (OI Wiki 欧拉图; USACO "Riding the Fences"), by this argument. The trail `T` is the reversed pop order. When the algorithm takes arc `a` out of the top occurrence `o` of `v`, the part of `T` before `o` is exactly the current stack path, since everything on it is popped later than what lies above it. The arcs `P` popped so far form the suffix of `T`, and every head occurrence in `P` had no unused arc (no unused incident edge, undirected) when it was popped, while `a` was still unused; so `v` is no head in `P`, and no vertex that is one has an arc outside `P` and the stack path. Now let `b` be an arc out of `v` that sorts before `a` and is not on the stack path. The cursor took it before `a`, so `b` lies in `P`, and since `v` is no head there, `b` is the first arc of `P`. A trail that took `b` at `o` would then stay among the heads of `P` and never return to `v`, so it could not use `a`: `b` is infeasible. So at every step `T` takes the smallest arc that still completes an Euler trail of the remaining arcs, and parallel arcs are interchangeable for the vertex sequence, so induction on the first differing position gives the lexicographic minimum. Only the scan order changes, so existence, witnesses and cost follow from the argument above. The tester's exhaustive search also confirms the output on every case with at most 8 edges.

### Printing

`<<` writes `exists`, `vertices`, `edges` and `arcs` of an `EulerTrailResult`, one line each (`03-cpp.md`, Printing); the `debugView` hook records the same four by name.

### eulerianOrientation

`eulerianOrientation(g)` asserts undirected input (loops and parallel edges allowed) and returns one arc ID per edge such that in- and out-degree differ by at most one at every vertex, by exactly its degree's parity. O(n + m) time and memory (HDU 5348, the same contract). Maximal walks along unused edges orient every edge. The first round starts them at vertices of odd remaining degree, taken when the start is reached: such a walk ends at another vertex, whose remaining degree was odd and becomes zero, so each vertex of odd degree is an end of exactly one walk, and it leaves every remaining degree even. The walks of the second round are closed. Only the ends of the first round's walks are unbalanced, each by one. No dummy vertex or added edge is needed.

### eulerianTrails

`eulerianTrails(g, lexicographic = false)` returns one `EulerTrailResult` for each (weakly) connected component with edges, by increasing least vertex: what `eulerianTrail` returns for that component alone, with `exists = false` and empty arrays where it has no trail. An empty list means that `g` has no edges. Components come from `graphComponents`, the degree test runs once over all vertices, and all components share the cursors and marks of one Hierholzer, so the cost is O(n + m · α(n)), plus the sort for the lexicographic option.

### minimumTrailDecomposition

`minimumTrailDecomposition(g)` asserts undirected input and returns the fewest trails that together use every edge once, `max(1, odd / 2)` for each component with edges and `odd` vertices of odd degree; `exists` is true in all of them. O(n + m · α(n)). HDU 3018 and Luogu P1636 ask only for the count, the result's size. A trail has at most two ends of odd degree in it, which gives the lower bound. The construction joins the odd vertices of a component beyond its first two by `odd / 2 − 1` new edges, takes the component's trail, and cuts it at the new edges. The trail starts and ends at the first two, which no new edge touches, and each other odd vertex has one new edge, so no piece is empty.

### eulerianAugmentation

`eulerianAugmentation(g, start = -1)` asserts undirected input and a start in `[0, n)` or `-1`. It returns the fewest vertex pairs whose addition as edges gives a circuit through every edge, passing `start` when one is given; no pair is a loop. O(n + m · α(n)) (Codeforces 209C asks the count for vertex 1). Without edges the answer is empty. Let the parts be the components with edges and, if isolated, `start`. With one part, every odd vertex needs an added end: `odd / 2` edges. With more, each part also needs an edge to another part, and an even graph crosses every cut an even number of times, so a part without odd vertices needs two ends: the sum of `max(1, odd / 2)`. The construction lists each part's odd vertices, or its least vertex twice, in one ring, and joins the second end to the third, the fourth to the fifth, and the last to the first. Each list has even length, so the joins link consecutive parts into a cycle, fix every parity and meet the bound.

### Lite Forms

`010-euleriantrail_lite.hpp` (`03-cpp.md`, Lite Forms) holds a form of each operation that grab prints in more than 88 lines, over adjacency lists of heads (`00-notes.md`, Lite Forms); undirected edges stand in both lists and a loop twice in its own. `EulerTrailResultLite` keeps `exists` and `vertices`. A `directed` flag, last in the parameters, replaces the graph's. Grab prints, printing not counted:

- `eulerianTrailLite(g, start, lexicographic, directed)` 74 lines, calling `eulerianTrailsLite`.
- `eulerianTrailsLite(g, lexicographic, directed, start)` 65 lines, with a union-find by path halving.
- `minimumTrailDecompositionLite(g)` 86 lines, calling `eulerianTrailsLite`.

The logarithm in their bounds is the sort that numbers the undirected edges. Left out: arc and edge IDs, and `eulerianOrientation` and `eulerianAugmentation`, which grab prints within 88 lines from the header. In `minimumTrailDecompositionLite` an added edge parallel to an original one may be taken for it, which changes no vertex sequence's validity: the two copies are interchangeable. `eulerianTrailsLite` takes a `start` last, used in its own component, which `eulerianTrailLite` passes on. Kept assertions: heads in `[0, n)`, symmetric lists with each loop twice, and the start's range.

## Feature-to-Test Map

`96-Local Testing/04-Graphs/010-euleriantrail_tester.py` uses the shared contest runner: GNU++20 optimized `-O2 -DNDEBUG`, checked `-g -D_GLIBCXX_DEBUG` (`-O0` in quick, `-O1` in full and stress), and `-O1 -g` ASan/UBSan with leak detection. Quick omits sanitizers; stress raises the random corpora to 10,000 rounds and chain and cycle sizes to 500,000.

| Operation | Test | Oracle |
|---|---|---|
| `EulerTrailResult`, `eulerianTrail`: existence, selectable start and all witnesses | Every start checked; all looped directed graphs through n=3 and undirected through n=4, two-vertex multiplicities 0..2; 1,500 random multigraph and generated-trail cases with reversal variants | Independent subset DP over possible start vertices for trails using each logical edge once, without degree or connectivity tests |
| `eulerianTrail(..., true)` lexicographic option | Every case with at most 8 edges, automatic start and every explicit start, Graph and CSR; 200,000-vertex reversed-insertion cycles (directed, and undirected with two parallel chords) | Memoized search over used-edge masks for the smallest vertex sequence from every start, cross-checked against the subset DP's existence answer; hand-derived smallest sequence for the large cycles |
| Representations, lifecycle and boundaries | Graph and CSR in every small case, oriented arc and logical-ID validation, zero-edge and n=0 successes, wrong legal starts, degree failures, balanced disconnected graphs, loops and isolates, extreme ignored weights, result move and repeated calls, mutation and snapshot, 200,000-vertex directed and undirected chains and cycles | Same oracles |
| `eulerianTrails` | Every case of the corpus, Graph and CSR, both orders | `eulerianTrail` and the subset DP on each component alone (labels by relaxation); edges covered once; 200,000 vertices in blocks of cycles, paths and stars |
| `eulerianOrientation` | Every undirected case, Graph and CSR, and the blocks | One arc per edge; in minus out equals the degree's parity in absolute value |
| `minimumTrailDecomposition` | Every undirected case, Graph and CSR, and the blocks | Certificates of each trail; every edge once; size against the odd-degree count and, for at most 8 edges, a subset DP over the edge sets a trail can use |
| `eulerianAugmentation` | Every undirected case, no start and each start, Graph and CSR; the blocks, with and without an isolated start | The augmented graph has the circuit by the subset DP (at most 10 edges, else degrees and labels); for `n ≤ 4` and at most 7 edges in all, no set of one edge fewer gives one |
| Lite forms: `eulerianTrailLite`, `eulerianTrailsLite`, `minimumTrailDecompositionLite` | Every case, each start and order; the blocks | The same oracles; each step uses a free copy of an edge; equal to the header's sequence in the lexicographic order |
| `<<` and `debugView` | `printing()`: the empty result and a two-edge trail, and the Lite result's hook | Literal expected text |
| Preconditions | Twelve checked assertion probes: the original three, a directed graph to each undirected operation, `augmentation-start`, and `lite-start`, `lite-trails-start`, `lite-decomposition-head`, `lite-head` and `lite-one-list`; in the optimized build `unchecked()` runs a directed star and unmirrored lists | Expected assertion failure; under `NDEBUG` each call ends in bounds |

## Commands and Results

2026-12-22 (GR03 follow-ups), after the review's fixes. Linux x86-64 (WSL2), AMD Ryzen AI 9 HX 370, GCC 16.0.1 20260322 (experimental) and GCC 14.3.0 (`CXX=g++-14`), clang 21.1.8 with llvm-cov, CPython 3.14.4, GNU++20, `-Wall -Wextra -Wconversion -Werror`; seed 1. The stages of `07-checks.py GR03` ran in parts, since the machine is short of memory:

| Stage | Result |
|---|---|
| `010-euleriantrail full g++` | PASS, 3 configurations, 3,390 cases and 16,356,073 checks per configuration, 12 assertion probes; `MEMORY peak=1190MB` |
| `010-euleriantrail full g++-14` | PASS, the same counts, `MEMORY peak=1153MB` |
| `010-euleriantrail stress` | PASS, 3 configurations, 12,740 cases and 41,739,415 checks per configuration, `MEMORY peak=1013MB` |
| `010-euleriantrail coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| quick mode of the eight dependent testers (012, 013, 014, 021, 026, 027, 031, 085) | PASS |
| `migration`, `workspace`, `consistency`, `braces` | PASS |
| `integration` | PASS: 223 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace, Core full fixtures under the Windows ABI; peak 8070 MB. On the contributor's machine the Windows build of `07-dynmodint32_cases.cpp` did not compile with mingw GCC 13 (`01-Core/07-modint.hpp:702`, a file this package does not change) |
| `10-merge whole`, `12-hooks whole` | PASS on `master`'s copies, on the maintainer's machine; on the contributor's, `test_sandbox_probe`, `test_notify` and `test_notify_click` failed, which depend on the machine |

`/merge-pr 6` (2026-12-22, Intel Core i9-11900H, GCC 16.2.1 and 14.4.1) reran on the final headers the full suites on both compilers, stress, coverage, the quick suites of 026 and 027, extraction `ops` and `lite`, `migration`, `workspace`, `consistency` and `integration`, and all passed; the rows `integration` and `10-merge whole` and the coverage record are its results.

```bash
python3 '96-Local Testing/07-checks.py' GR03
python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-22, header blob `3296d5f30941`; `05-testing.md`, Coverage), the stage `010-euleriantrail coverage`, rerun by `/merge-pr 6` on the maintainer's machine.

Coverage run (2026-12-22, lite blob `44f17ee6ad57`), the same stage, for `010-euleriantrail_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 116 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 79 lines, the same
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 77 branches, 4 with an outcome never taken; Lite: 57 branches, 4
```

- Branch outcomes never taken: the failure paths of the assertions on lines 53, 84, 122 and 145, and in the Lite form 12, 39, 48 and 92.

Earlier runs. Intel Core i9-11900H, GNU++20. The 2026-11-10 rows are library-wide runs (SUP25, seed 42, beside the other suites, build cache emptied before each cold run) with this tester's stage times.

| Date | Command | Result |
|---|---|---|
| 2026-11-10 | `01-run.py --mode full` (GCC 16.2.1) | PASS, counts not recorded: optimized 0.2 s compile + 1.4 s run, checked 22.2 s + 8.0 s, ASan-UBSan 22.3 s + 33.9 s; peak 1014 MB |
| 2026-11-10 | `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | PASS, counts not recorded: 0.3 s + 2.1 s, 29.9 s + 12.9 s, 28.9 s + 43.2 s; peak 1036 MB |
| 2026-11-10 | `01-run.py --mode quick` | PASS: optimized 24.6 s + 0.1 s, checked 28.4 s + 4.9 s; peak 793 MB |
| 2026-11-10 | `01-run.py --mode stress --rounds 1` | PASS, counts not recorded: 0.1 s + 1.5 s, 8.1 s + 9.0 s, 7.8 s + 35.0 s; peak 1051 MB |
| 2026-10-07 | `010-euleriantrail_tester.py --mode full --seed 20260927` (GCC 16.2.1) | PASS 3 configurations, 3,390 cases, 16,171,778 checks, 3 probes |
| 2026-10-14 | `CXX=g++-14 010-euleriantrail_tester.py --mode full --seed 20261014` (GCC 14.4.1) | PASS 3 configurations, 3,390 cases, 16,169,676 checks per configuration, 3 probes; peak 630 MB |
| 2026-10-07 | `010-euleriantrail_tester.py --mode stress --seed 1` | PASS 3 configurations, 12,740 cases |
| 2026-10-07 | `02-integration.py` and `02-integration.py --sanitizers` | PASS: 102 standalone and aggregate headers, scalar and available-AVX2 multi-TU, workspace, sanitizer self-tests |
| 2026-10-07 | `@reviewer`: own brute-force lexicographic check, 200k Euler multigraphs with up to 11 edges, ASan/UBSan/`_GLIBCXX_DEBUG` | PASS |

```bash
python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 20260927
CXX=g++-14 python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode full --seed 20261014
python3 '96-Local Testing/04-Graphs/010-euleriantrail_tester.py' --mode stress --seed 1
python3 '96-Local Testing/01-run.py' --mode full
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
```

Machine code (2026-12-25, header blob `91290c43810d`, base blob `3296d5f30941`): identical against ed5217f1f54a, 3 builds, 988 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `82946b664a66`, base blob `44f17ee6ad57`): identical against ed5217f1f54a, 3 builds, 988 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Retrieved and inspected on 2026-09-27. The code was written independently from the algorithms and compared with these references; it copies neither.

| Source | Inspected claim and application |
|---|---|
| [cp-algorithms, Finding the Eulerian path in O(M)](https://cp-algorithms.com/graph/euler_path.html), last update 2026-09-18 | Undirected multigraph and loop degree conditions, exclusion of isolates, iterative Hierholzer and the unused-edge connectivity check. Its matrix example does not establish the adjacency-list complexity. |
| [KACTL, EulerWalk.h](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/graph/EulerWalk.h), Simon Lindholm, 2019-12-31, CC0 | Directed and undirected logical edge marking, iterative trail recovery and start-sensitive validity. This API checks the degree conditions explicitly and returns both arc and logical-edge certificates. |

Filed for the operations of 2026-12-22 (read then; nothing copied):

- [HDU 5348](http://acm.hdu.edu.cn/showproblem.php?pid=5348) (`95-Resources/14-Web Pages/080-hdu_5348-mz_loves_endless_loop.html`): `eulerianOrientation`, loops and parallel edges included.
- [HDU 3018](http://acm.hdu.edu.cn/showproblem.php?pid=3018) (`95-Resources/14-Web Pages/080-hdu_3018-ant_trip.html`) and [Luogu P1636](https://www.luogu.com.cn/problem/P1636) (`95-Resources/14-Web Pages/080-luogu_p1636-einstein_draws.html`): the size of `minimumTrailDecomposition`. HDU 6311 was not fetched (its page came back empty twice), so nothing rests on it.
- [Codeforces 209C](https://www.luogu.com.cn/problem/CF209C) (`95-Resources/14-Web Pages/080-luogu_cf209c-trails_and_glades.html`): `eulerianAugmentation` from vertex 1.
- [ei1333, eulerian-trail.hpp](https://ei1333.github.io/library/graph/others/eulerian-trail.hpp) (`95-Resources/14-Web Pages/080-ei1333_graph_others_eulerian_trail.html`) and [tko919, euler.hpp](https://raw.githubusercontent.com/tko919/library/main/Graph/euler.hpp) (`95-Resources/14-Web Pages/080-github_tko919_graph_euler-euler.hpp`): one trail per component, `eulerianTrails`.

The lexicographic option's sources (OI Wiki 欧拉图; USACO "Riding the Fences") are in [00-sources.md](00-sources.md#fetched-2026-10-07-gr03gr26-re-audit); rejected candidates are in [00-notes.md](00-notes.md#gr03-and-gr26-re-audit-2026-10-07).

Legacy: the `EulerPath` sections of `OLD/Team Notebook/src/algsbetter.cpp` (line 1590), `algs.cpp` (1532) and `test.cpp` (394) provide repeatable undirected Hierholzer with logical edge marks, odd-degree selection and a vertex witness. This header adds directed graphs, explicit starts and arc and edge witnesses, and replaces the old `{0}` result on a zero-vertex graph with the empty successful result. Archived names and signatures are not compatibility APIs. The archived `EulerTourTree` concerns subtree flattening, not Euler trails.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): Euler path, 欧拉图, 欧拉回路, 欧拉路径, 一笔画, 欧拉通路, 字典序最小欧拉路径.

Search aliases (GR03 follow-ups, grab --find): Eulerian orientation, balanced orientation, endless loop, Euler trail per component, minimum trail decomposition, fewest strokes, Ant Trip, Trails and Glades, fewest edges for an Euler circuit; 欧拉定向, 平衡定向, 最少笔画, オイラー路, 一筆書き.

## History

- 2026-09-27: original GR03, full suite (seed 20260927, 3,390 cases, 14,683,272 checks, 3 probes) and integration passed on g++ 16; stress not run.
- 2026-10-07: re-audit, added the lexicographic option; no findings for this header; full suite, stress and integration passed on g++ 16; independent review: all eight package findings confirmed fixed, its own brute-force checks of every addition passed under ASan/UBSan/`_GLIBCXX_DEBUG`.
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<class G = Graph>`), so `grab` of a function brings that type; calls deduce as before. `01-run.py --filter 04-Graphs` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-08: SUP24 user request added `Euler path` to the search aliases for a held-out corpus query the search missed (00-search.md, How Well the Search Finds Rows); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; library-wide quick, full (g++ and g++-14) and stress runs passed.
- 2026-11-15: GR03 completeness re-check (two `@researcher` passes, [sources](00-sources.md#fetched-2026-11-15-gr03)): nothing missing from the row; aliases and dominated algorithms only. No code or test change.
- 2026-11-27: GR03 limits recheck: the ownership boundaries moved to Contracts (Scope); the lexicographic option's correctness argument written (it was cited only); independent review; documents only, no run.
- 2026-12-22: GR03 follow-ups: converted (comments, layout, `<<` and hook), Hierholzer moved into `eulerian_detail`; added `eulerianOrientation` (omission sweep), `eulerianTrails`, `minimumTrailDecomposition` and `eulerianAugmentation` (completeness research), and three Lite forms; independent review: no wrong answer, 14 findings fixed (missing assertions and unbounded or out-of-bounds calls outside the domain in the Lite forms, two time bounds, contract lines, a test skipped outside quick mode, dead code, source records)
- 2026-12-22: `/merge-pr 6` review (no wrong answer on valid input): `minimumTrailDecompositionLite` read past its list of odd vertices, and then an empty trail, on unmirrored lists such as `{{1}, {2}, {0}}`; it now ends in bounds, or at the symmetry assertion, and `unchecked()` calls it on such lists.
