# 011-minkowskisum.hpp — Evidence

Owned by package GE03, with [010-halfplaneintersection.md](010-halfplaneintersection.md). Every operation of the row has a test, and the row is verified. `minkowskiSumReducedConvolution` (nonconvex polygons, holes), which the SUP26 re-review of 2026-11-10 had returned to it, is no longer planned: SUP38 (restructure R3, 2026-12-15) moved `minkowskiSumReducedConvolution` to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for exactly it.

## Contracts

### Numeric Policy

All four operations are exact. Points are integral `Point2<T>`; a `static_assert` rejects floating `T`. Every vertex sum, every edge vector (the difference of consecutive vertices of an input or intermediate ring) and, for `minkowskiDifference`, every negated vertex must fit `T`. Sums alone are not enough: `{(-1.5 * 10^9, 0), (1.5 * 10^9, 0)}` in `int` overflows its edge vector. Edge comparisons are cross products of edge vectors in `lll`. For `lng`, `|x|, |y| <= 10^18` suffices: sums and edge vectors stay within `2 * 10^18` and crosses within `8 * 10^36`.

### minkowskiSum (two polygons), minkowskiDifference

Each input is a strictly convex CCW ring, which is what `convexHull(..., false)` returns; any rotation, a single point and two distinct points are accepted. This is asserted in `O(n)` at entry: three or more vertices must turn strictly left everywhere, and two vertices must differ. An empty input gives an empty result. Each ring is rotated to its lexicographic minimum by `(x, y)`, as in the hull convention, so its edges increase in angle over `(-π/2, 3π/2]`, and the two edge sequences are merged. Parallel edges advance both pointers together, so the output is strictly convex.

The result follows the `convexHull` convention: it starts at the lexicographic minimum (the sum of the two minima), runs CCW, never repeats its start, has no collinear vertices, and is a point or a two-point segment when the sum is degenerate. `minkowskiDifference(p, q) = minkowskiSum(p, -q)`, the competitive-programming convention used for collision and distance (`P ∩ Q ≠ ∅` iff the origin lies in `P ⊕ (−Q)`), not morphological erosion. Cost: `O(n + m)` time and memory. `minkowski_detail::merge` returns the vertex index pairs, which [017-polygon_distance.md](017-polygon_distance.md) reuses for witnesses.

### minkowskiSum (family)

Input: `k` strictly convex rings with `n` vertices in total, under the same domain. The family is summed by divide and conquer over halves at `O(n)` per level, so the total is `O(n * log(k))` time and `O(n)` memory, matching a merge of `k` sorted edge lists. The empty family returns the origin, the identity of the sum; a family with an empty member returns an empty result.

### minkowskiSumHull

Input: any two point sets, duplicates and collinear points allowed. It returns `minkowskiSum(convexHull(p), convexHull(q))`, which is the exact convex hull of the sum because `conv(A ⊕ B) = conv(A) ⊕ conv(B)`. `O((n + m) * log(n + m))`.

### Lite Forms

`011-minkowskisum_lite.hpp` (`03-cpp.md`, Lite Forms) holds the forms `minkowskiSumLite` (both overloads, two polygons and a family), `minkowskiDifferenceLite` and `minkowskiSumHullLite` over the folder's `PLite<T>` (`00-notes.md`, Lite Forms), with the helpers `minkowskiStartLite` (rotation to the lexicographic minimum) and `minkowskiHullLite`. They compute in `T` without widening, so they equal the header whenever every vertex sum, edge vector and cross product of two edge vectors fits `T`; a caller with `|coordinate| <= 10^18` passes `lll`, as the tests do. The edge merge, the parallel-edge rule, the family's halving recursion and the empty cases are the header's. Grab prints `minkowskiSumLite` in 43 lines, `minkowskiDifferenceLite` in 49 and `minkowskiSumHullLite` in 62 with what each uses.

- Left out: the header's `O(n)` entry assertions of strict convexity and orientation, which keep no memory access in bounds (an input outside the domain gives a meaningless ring of at most `n + m` vertices).
- `minkowskiSumHullLite` cannot call `convexHull` (a Lite file includes only `01-template.hpp`), so `minkowskiHullLite` is Andrew's monotone chain, returning the distinct strictly convex counterclockwise hull from the lexicographic minimum, a point or two points when degenerate: `convexHull(p)`'s result.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/011-minkowskisum_tester.py` provides quick, full and stress modes in the optimized, checked and ASan/UBSan configurations, with four assertion probes: a clockwise ring, a collinear vertex, a repeated two-point ring and a nonconvex family member.

**Oracle.** The convex hull of every pairwise vertex sum (or difference), itself validated against a supporting-line brute force on sets of up to 40 points.

| Operation | Test | Oracle |
|---|---|---|
| `minkowskiSum` (two polygons) | Every pair of the distinct hulls of subsets of the 3×3 grid (empty, points, segments, triangles and more), in random rotations; empty, point, collinear segments, perpendicular segments, squares; random hulls at coordinate scales 5, 1,000 and `10^18`; `int` coordinates; commutativity; 200,000-vertex parabola hulls (strict convexity and start); 2,000 unit squares summed into one exact square | Hull of all sums |
| `minkowskiDifference` | The same corpus; wide `±10^18` squares | Hull of all differences |
| `minkowskiSum` (family) | Two-member families equal to the pairwise sum; random families of 1–6 hulls; the empty family; an empty member | Iterated hull of sums |
| `minkowskiSumHull` | Random point sets with duplicates and collinear points | Hull of all pairwise sums of the raw sets |
| Lite forms: `minkowskiSumLite` (both), `minkowskiDifferenceLite`, `minkowskiSumHullLite` | The `lite` pass: `main` runs `suite` a second time from the same seed with `lite` set, so `sumOf`, `differenceOf` and `sumHullOf` call the forms on points widened to `PLite<lll>` and narrow each result back; every phase above, the `int` and `10^18` cases included | The same oracles |
| The Lite point type `PLite`: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` | Hand-computed literals |

A hand mutation check (2026-10-11) caught parallel edges advancing only one pointer.

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, mewt 4.0.0, Python 3.14, GNU++20.

SUP35 conversion (2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 887 tokens identical. Access and printing: the header defines no struct, so neither applies. Contracts: `## Contracts` above. It also wrote the Lite form of `011-minkowskisum_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-21): two `@reviewer` passes over the folder's conversion, each on four headers, led to one change here: the Lite form's domain line states that vertex sums, edge vectors and their cross products fit `T`.

The final checks, `python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6`, ran after the review's fixes on 2026-12-21 (logs `~/.cache/cp-checks/SUP35-geo2`), and every stage of this header passed:

| Stage | Result |
|---|---|
| `011-minkowskisum full g++` | PASS, 1,918,881 checks per configuration, 3 configurations, 4 assertion probes, the Lite form on the same inputs; `MEMORY peak=77MB` |
| `011-minkowskisum full g++-14` | PASS, the same, `MEMORY peak=158MB` |
| `011-minkowskisum stress` | PASS, 4,217,021 checks per configuration, `MEMORY peak=825MB` |
| `011-minkowskisum coverage`, `mutation` | PASS, records below; the header's tokens are unchanged since blob `626e7ac9f500`, so its sample held no mutant |
| extraction `ops`, `testers` and `lite` | PASS: 5 operations in 4 extractions on g++ and g++-14, the tester's quick run on the extracted build, the Lite form within 88 lines |
| `migration`, `integration` (210 headers, 274 s), `workspace`, `consistency`, `braces` | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers 03-Geometry/005-closestpair.hpp 03-Geometry/007-rotatingcalipers.hpp 03-Geometry/008-coordinate_transform.hpp 03-Geometry/009-triangle.hpp 03-Geometry/011-minkowskisum.hpp 03-Geometry/014-minimumenclosingcircle.hpp 03-Geometry/016-circle_polygon.hpp 03-Geometry/054-fixed_radius_queries.hpp --jobs 6
python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `6e8ccfe45175`; `05-testing.md`, Coverage), the stage `011-minkowskisum coverage` of the run above:

Coverage run (2026-12-21, lite blob `8e65eb66685d`), the same stage, for `011-minkowskisum_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 36 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 50 lines, 2 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 29 branches, 2 with an outcome never taken; Lite: 29 branches, none
```

- Branch outcomes never taken: the failure paths of the assertions on lines 11 and 48.
- Lite form: lines 11 and 14 (`PLite`'s `/` and `dot`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Mutation sample (2026-12-21, lite blob `8e65eb66685d`): 49 of 50 killed; equivalent: 351 `i == en` to `i >= en`: i starts at 0 <= en and steps by one only while i < en, so it never exceeds en

## Benchmarks

None required: the merge is linear and allocation-bound, and the 200,000-vertex case runs within the full suite.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#ge03ge24ge25-completeness-sweep-fetched-2026-10-10).

- [cp-algorithms: Minkowski sum of convex polygons](https://cp-algorithms.com/geometry/minkowski.html): the edge merge and the distance application. That page starts from the lowest point, then the leftmost; this header uses the library's lexicographic hull convention.
- [maspypy `geo/minkowski_sum.hpp`](https://maspypy.github.io/library/geo/minkowski_sum.hpp): strict output and translation of a single point; it cites CF 87E for sums of several polygons.
- [OI Wiki convex hull page (闵可夫斯基和)](https://oi-wiki.org/geometry/convex-hull/) and [CGAL Minkowski_sum_2](https://doc.cgal.org/latest/Minkowski_sum_2/index.html): the nonconvex methods, of which reduced convolution is planned in this row.
- `OLD/Team Notebook/src/geometry/getminkowskisum.cpp`: legacy, superseded. It assumed at least two vertices per polygon and kept collinear output vertices.

## Limits and Handoffs

- `minkowskiSumReducedConvolution` is in the backlog (SUP38). Exact nonconvex sums by decomposition plus union need rows 18 and 30; a disk-offset buffer is row 48.
- Point-in-sum queries are row 15 `contains` applied to the sum or difference.
- No `04-mutation.py` record exists yet.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## Aliases

Search aliases (SUP24, grab --find): 闵可夫斯基和, 闵科夫斯基和, 明可夫斯基和, 闵氏和, 闵可夫斯基差.

## History

- 2026-10-11: first implementation (GE03). Independent review: one finding (edge vectors must also fit `T`) fixed in the contract.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; inputs and checks unchanged; library-wide runs passed.
- 2026-12-21: SUP35 conversion (comments, Contracts; no struct, so no access labels or printing) and Lite form; two reviews, 1 finding fixed; final checks passed on g++ and g++-14, coverage run, Lite mutation sample 49 of 50 (1 equivalent).
