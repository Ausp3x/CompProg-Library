# 016-circle_polygon.hpp — Evidence

Owned by package GE24; the package's other headers are listed in [010-halfplaneintersection.md](010-halfplaneintersection.md). Every operation in the row has a test.

## Contracts

### Numeric Policy

Every operation is approximate. It takes a `CircleApprox` (finite center, radius `r >= 0`, asserted by its constructor) and integral or floating polygon points, and computes in ordinary rounded `long double` with computed signs, no hidden epsilon and no certified bound; the GE02 policy in [00-notes.md](00-notes.md#rows-0508-ge02) applies. The two topological decisions in `circleArcsInPolygonApprox` use exact equality: a vertex lies on the circle when `norm2(v - c) == r * r`, and a tangency is `r^2 * |d|^2 - cross^2 == 0`. Both quantities are exact in `long double` (all products below `2^64`) when the center, the radius and the vertices are integers, `r <= 2^14` and every coordinate differs from the center by at most `2^14`; touches are then classified exactly. Elsewhere touches and near-tangent crossings are computed classifications; for example, the reviewer's case at `r = 484968289` misses a true `2.9e-10` rad arc.

### diskTriangleAreaApprox

The signed area of the disk intersected with the triangle `(c.c, a, b)`: positive when `c.c, a, b` turn CCW, zero for a degenerate triangle or `r = 0`. On each edge the segment is clipped to the chord interval `[m - s, m + s]` of its line through the disk. The result sums circular-sector terms `r^2 / 2 * atan2(cross, dot)` on the outer parts and the triangle term `cross(u, v) / 2` on the inner chord. `O(1)`.

### diskPolygonAreaApprox, diskRingsAreaApprox

`diskPolygonAreaApprox(c, ring)` sums the fan terms over the edges of a closed walk (no repeated closing vertex). The result is the signed area: positive for a CCW simple ring, negative for a CW one, and for any closed walk the winding-weighted area inside the disk. `diskRingsAreaApprox(c, rings)` sums the rings, so `{outer CCW, holes CW}` gives the area of the disk intersected with the polygon with holes. Rings are polygon rings (the 003-polygon convention), not annuli. `O(n + r)`.

### circleArcsInPolygonApprox

Input: a polygon as a ring or as rings, nonzero winding counting as inside (consistent with `polygonContains`), and `r > 0` (asserted). Output: the circle's arcs inside the polygon as CCW angle pairs `(begin, end)` about `c.c`, with `begin` in `[-π, π)` and `begin < end <= begin + 2π`, sorted by `begin` and disjoint; touching points do not split an arc. A circle entirely inside gives `{(-π, π)}`, one entirely outside no arcs.

Each crossing contributes an event, a winding step of ±1 by the sign of `dot(edge direction, crossing - c.c)`. The number of crossings on an edge comes from its endpoint statuses (inside, on, outside), each computed once per vertex, so adjacent edges always agree. A vertex on the circle counts as inside a radius `r + ε` circle; edges leaving or arriving tangentially there produce a step at the vertex. An outside-outside edge crosses twice exactly when its closest point lies inside the segment and the discriminant is positive. Roots are clamped to the segment and used only for angles. Touches (on-circle vertices and tangencies) add zero steps, which keeps the reference angle, the midpoint of the largest gap between event angles, off the boundary. A single `polygonWinding` query there seeds the sweep, which runs counterclockwise from the reference angle; an arc open at that angle closes last and takes the begin of the last opening. Arcs carry the original event angles; only a `begin` of exactly π is shifted to −π. `O(n * log(n))` time, `O(n)` memory.

Near-degenerate rounded inputs can split or join an arc across a gap of about `1e-19` rad. The same happens when two edges cross the circle at one point that is not a shared vertex, for example rings crossing each other on the circle. By the numeric policy no epsilon merges such events. A single simple integral ring within the exact range above produces no slivers, and the tests check that.

### Lite Forms

`016-circle_polygon_lite.hpp` (`03-cpp.md`, Lite Forms) holds the forms `diskTriangleAreaApproxLite`, `diskPolygonAreaApproxLite`, `diskRingsAreaApproxLite` and `circleArcsInPolygonApproxLite` (ring and rings) over the folder's `PLite<T>` (`00-notes.md`, Lite Forms), with the helpers `diskFanLite` (the header's `fan`) and `circleWindingLite`. A circle is its center `PLite<T> c` and radius `T r`, since the file cannot include `006-circle.hpp`. `T` is floating and every value is computed in `T` by the header's expressions in the header's order, so for `T = long double` (the header computes in `long double`) each form returns the header's value bit for bit, which the tests require through every exact comparison of the suite. Grab prints the three area forms in 30, 33 and 40 lines and `circleArcsInPolygonApproxLite` in 74, with what each uses.

- Left out: the radius assertions (`CircleApprox`'s `r >= 0` and finite center, the arcs' `r > 0`), which keep no memory access in bounds; at `r = 0` the arcs form returns the whole circle `(-pi, pi)` when the centre lies inside the rings and no arc when it lies outside them.
- `circleWindingLite` replaces the call of `polygonWinding` at the reference point: the same crossing rule, without the boundary test, which the reference point avoids, as it lies inside the largest gap between event angles.

### Renames

| Planned name | Implemented as | Reason |
|---|---|---|
| `circleBoundaryArcsInPolygon` | `circleArcsInPolygonApprox` | Naming policy: rounded `long double` angles |

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header or its Lite file, with what it protects.

- `circle_polygon_detail::fan`: the signed area of the disk intersected with one fan triangle.
  - Guard, `if (dd == 0 || r == 0) { return 0; }`: a degenerate fan (`a = b`, so `d = 0`) or a zero radius returns 0 at once. Without it the general path returns the same value: with `d = 0` the cross `h` is 0, so `g = 0` and the sector `sector(a, a) = 0` is returned (the quotient `m = 0 / 0` is computed but never read); with `r = 0` both `g = -h^2 <= 0` and the sector's factor `r^2 = 0` give 0 (possibly `-0`, which compares equal). It keeps the not-a-number `m` out of the computation and the shortcut out of the reader's doubt, and every test passes without it.
- `diskFanLite`: the same in the Lite file.
  - Guard, `if (dd == 0 || r == 0) { return 0; }`: as in `circle_polygon_detail::fan`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/016-circle_polygon_tester.py` provides quick, full and stress modes in the optimized, checked and ASan/UBSan configurations, with two assertion probes (zero radius for arcs, negative radius).

**Area oracle.** Polar integration about the center. For a ray at angle `t`, the winding intervals come from walking the edge crossings in from infinity, and the integrand is the winding-weighted `sum w * (min(s2, r)^2 - min(s1, r)^2) / 2`, the signed area the contract specifies, overlapping rings included. The integral runs over pieces between vertex angles and crossing angles found by the verified `006-circle` `circleSegmentIntersectionApprox`. Each piece gets adaptive bisection with 16-point Gauss–Legendre, needed because edges passing near the center make the integrand nearly singular: a fixed-rule version was 4e-4 off on such a case, where the header agreed with a 2·10⁷-sample midpoint sum to 1.6e-13. Tolerance `1e-13 * scale^2`.

**Arc oracle.** Membership by `polygonContains` at midpoints between consecutive breakpoints. Both lists are tidied before comparison: slivers and hairline gaps under `1e-12` rad are dropped, and comparison is modulo the ±π branch cut. Endpoints must then agree within `1e-12`. Integral inputs must already be free of slivers.

| Operation | Test | Oracle |
|---|---|---|
| `diskTriangleAreaApprox` | Random fans with the center at a vertex, including zero radius and degenerate triangles; antisymmetry under `a <-> b` | Polar integration |
| `diskPolygonAreaApprox` | Inscribed (π) and circumscribed (4) circles of a square; zero radius; disjoint; clockwise negative; empty; random simple polygons with integral and real circles; Pythagorean polygons with vertices on the circle | Exact values, polar integration |
| `diskRingsAreaApprox` | A square hole inside a disk (`9π - 4`); fixed and random holes | Exact value, sum of rings, polar integration |
| `circleArcsInPolygonApprox` | Full circle; outside; the tangent sides of the rectangle `[-5, 5] x [-3, 3]` with `r = 5` (exact `asin(0.6)` arcs); a box inscribed in the circle; a diamond, a star and a triangle touching at vertices; a wedge from the center; a near-degenerate `r = sqrt(2)` hole; a diamond hole touching the circle from inside (full arc); two rings crossing on the circle at (3, 4); random and Pythagorean cases; ring equals rings; a 200,000-vertex star with one arc per spike | Midpoint membership, exact values |
| Lite forms: all four, the arcs form for a ring and for rings | The `lite` pass: `main` runs `suite` a second time from the same seed with `lite` set, so `triangleAreaOf`, `polygonAreaOf`, `ringsAreaOf` and `arcsOf` call the forms on `long double` points; every phase above, its exact comparisons included | The same oracles |
| The Lite point type `PLite`: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` | Hand-computed literals |

A hand mutation check (2026-10-11, optimized full suite on a copy of the tree) tried 5 mutants. Three were caught: the tangency branch of outside-outside edges dropped, the tangent zero step dropped, and the on-circle vertex zero steps dropped (caught by the diamond hole touching the circle from inside). Two are equivalent: `dot >= 0` changed to `> 0` at an on-circle vertex (at an exact tangency the clamped root equals the vertex angle), and the chord end nudged by `1e-12` (the area is stationary at the true crossing, so the effect is second order).

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20.

SUP35 conversion (2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 1,683 tokens identical. Access and printing: the header defines no struct, so neither applies. Contracts: `## Contracts` above. It also wrote the Lite forms of `016-circle_polygon_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-21): two `@reviewer` passes over the folder's conversion, each on four headers, led to these changes here: the domain and result lines of the Lite forms say what each computes (the signed area of the disk intersected with the triangle, not a reference to the header), the header's result lines say "intersected with", Lite Forms above states what the arcs form returns at `r = 0`, and the tester's Lite pass requires each form's result to equal the header's bit for bit beside the oracles. The session then added a case with a repeated vertex, on and off the circle, which must change no arc and no area; it reaches the zero-length edge of `circle_polygon_detail::fan` and of `diskFanLite`, whose test now carries `// guard` with its item under Internals.

The final checks, `python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6`, first ran on 2026-12-21 (logs `~/.cache/cp-checks/SUP35-geo2`) and after the guard tags and the repeated-vertex case again (logs `~/.cache/cp-checks/SUP35-geo3`); GCC 16 then rejected the case's `vector::insert` with a false `-Warray-bounds` error under `-Werror`, so it builds the list in a loop, and the tester's own stages ran a third time (logs `~/.cache/cp-checks/SUP35-geo4`), the stress round a fourth after its limit per compile and run was raised from 720 s to 1,500 s (logs `~/.cache/cp-checks/SUP35-geo5`): the Lite pass runs the whole suite a second time, and with three sessions' mutation runs beside it the checked build passed 720 s in stress and the sanitized build ran 574 s; every stage passed:

| Stage | Result |
|---|---|
| `016-circle_polygon full g++` | PASS, 242,447 checks per configuration, 3 configurations, 2 assertion probes, the Lite forms on the same inputs; `MEMORY peak=1179MB` |
| `016-circle_polygon full g++-14` | PASS, the same, `MEMORY peak=1162MB` |
| `016-circle_polygon stress` | PASS, 1,808,586 checks per configuration, `MEMORY peak=137MB` |
| `016-circle_polygon coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `migration`, `integration` (657 s), `workspace`, `consistency`, `braces` | PASS |

The mutation sample is no longer a final check (user decision 2026-12-21), so this run recorded none.

```bash
python3 '96-Local Testing/07-checks.py' --headers 03-Geometry/005-closestpair.hpp 03-Geometry/007-rotatingcalipers.hpp 03-Geometry/008-coordinate_transform.hpp 03-Geometry/009-triangle.hpp 03-Geometry/011-minkowskisum.hpp 03-Geometry/016-circle_polygon.hpp 03-Geometry/016-circle_polygon.hpp 03-Geometry/054-fixed_radius_queries.hpp --jobs 6
python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `e2a5144a4f54`; `05-testing.md`, Coverage), the stage `016-circle_polygon coverage` of the run above:

Coverage run (2026-12-21, lite blob `37fe8d3403f9`), the same stage, for `016-circle_polygon_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 75 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 83 lines, 4 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 48 branches, 2 with an outcome never taken; Lite: 56 branches, none
```

- Branch outcomes never taken: the failure paths of the assertions on lines 21 and 57.
- Lite form: lines 7, 11, 12 and 13 (`PLite`'s fields, `/`, `==` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

## Benchmarks

None required: the areas are `O(n)` and the arc sweep is one sort.

## Sources

Written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#ge03ge24ge25-completeness-sweep-fetched-2026-10-10).

- [KACTL `CirclePolygonIntersection.h`](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/CirclePolygonIntersection.h): the edge-by-edge fan decomposition with chord clipping.
- [ei1333 `geometry/common_area_cp.hpp`](https://ei1333.github.io/library/geometry/common_area_cp.hpp) (verified on AOJ CGL_7_H) and tko919 `Geometry/geometry.hpp`: the same decomposition.
- [AOJ CGL_7_H](https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_7_H): problem domain (CCW, not necessarily convex).

## Limits and Handoffs

- A region-valued disk intersected with a polygon (arcs plus segments) belongs to row 30 or a CGAL-style circle-segment boolean, not to this row.
- Unions of circles belong to row 23.
- The perimeter of a polygon inside a disk and the listing of circle–polygon intersection points are `006-circle` `circleSegmentIntersectionApprox` applied per edge.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## Aliases

Search aliases (SUP24, grab --find): 圆与多边形面积交, 圆与三角形面积交, 圆与多边形交.

## History

- 2026-10-11: first implementation (GE24). Independent review: three findings fixed (exactness range of touch classification narrowed, sliver claim limited to single simple rings, a two-line body comment).
- 2026-10-12: GE01 prune migrated `onSegment` call sites in the tester; full suite passed ([002-line_segment.md](002-line_segment.md)).
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<typename Polygon = vector<point>>`), so `grab` of a function brings that type and calls deduce as before; `01-run.py --filter 03-Geometry` quick, full and `CXX=g++-14` full and `02-integration.py` passed; no mutation record, so no campaign.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; inputs and checks unchanged; library-wide runs passed.
- 2026-12-21: SUP35 conversion (comments, Contracts; no struct, so no access labels or printing) and Lite forms; two reviews, 3 findings fixed; final checks passed on g++ and g++-14 with the coverage run.
