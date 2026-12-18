# 007-rotatingcalipers.hpp — Evidence

Owned by package GE02 (closest pair, circles, calipers and transforms, with `005-closestpair.hpp`, `006-circle.hpp` and `008-coordinate_transform.hpp`). `degenerateBox` is in the row because the contest struct exposes it. Every operation in the row has a test with an independent oracle.

## Contracts

### Numeric Policy

The GE02 numeric policy in [00-notes.md](00-notes.md#ge02-numeric-policy-ge02) applies. Every support and optimum choice of `ConvexCalipers`, and `farthestPair`, is exact: signed integral coordinates, with every predicate widened to `lll` before arithmetic. Metrics and vertices of the `Approx` results are `long double`.

All selection predicates are exact on `|x|, |y| <= 10^9`:

- Edge components and differences are at most `2 * 10^9` in absolute value.
- Dot and cross products, squared lengths and projection ranges are at most `8 * 10^18`.
- Width and area numerators are at most `6.4 * 10^37`, and the squared half-perimeter numerator at most `2.56 * 10^38`; both fit unsigned 128 bits.

Cross-multiplying two such fractions can exceed 128 bits, so `ratioLess` compares them by continued fractions.

### ConvexDiameter, ConvexWidthApprox, CaliperBoxApprox

- `ConvexDiameter { first, second, squared }` stores an exact squared distance and sorted input indices. Empty input gives `-1, -1, 0`; a singleton gives `0, 0, 0`.
- `ConvexWidthApprox { width, edge, opposite }` stores a rounded width with its supporting edge and opposite vertex. The witnesses are `-1/-1` for an empty hull, `0/0` for a singleton and `0/1` for a segment, all with width `0`.
- `CaliperBoxApprox { exists, vertices, area, perimeter, edges }` stores CCW approximate vertices. `exists` is false only for an empty hull. A singleton box repeats `p[0]` four times. A segment box is `{p0, p1, p1, p0}`, with area `0` and perimeter twice the segment length. With fewer than three hull points `edges` stays `{-1, -1}`, because no hull edge supports the box. Rectangles use `edges[0]` (the flush edge); a parallelogram uses both.

### ConvexCalipers

The constructor copies a strictly convex CCW cyclic hull: no repeated start vertex, no collinear vertices, any starting vertex; use `convexHull(points, false)` for an arbitrary cloud. It accepts signed integral `T` with `|x|, |y| <= 10^9` and `n <= INT_MAX / 2`. Empty, singleton and two-distinct-point hulls are supported. Assertions (`calipers_detail::hull`, shared with the quadratic rectangles) catch the coordinate bound, a repeated two-point input and nonpositive consecutive turns; simplicity and convexity of the cycle remain preconditions. Construction is `O(n)` with a monotone opposite-support pointer, and no query mutates state. Indices refer to the input hull. The public fields hold the hull widened to `lng` (`p`, `n`) and, from three points on, one entry per edge `i`: its vector `e[i] = p[i + 1] - p[i]`, its opposite support vertex `opposite[i]` and its unnormalized width `width[i]`; below three points `e`, `opposite` and `width` are empty.

- `ratioLess(a, b, c, d)` compares `a / b < c / d` exactly for `b, d > 0` (asserted) by continued fractions, in `O(1)` words for 128-bit operands; it calls `calipers_detail::ratioLess`, which the quadratic rectangles share.
- `antipodalPairs()` returns each distinct unordered pair `i < j` that admits parallel opposite support lines, including all four endpoint combinations at parallel-edge ties: `O(n)` pairs. A singleton has none; a segment has `{0, 1}`.
- `diameter()` returns the maximum exact squared distance and the lexicographically smallest sorted index pair among ties.
- `minimumWidthApprox()`, `minimumAreaRectangleApprox()`, `minimumPerimeterRectangleApprox()` and `minimumAreaParallelogramApprox()` (with `rectangleApprox(bool perimeter)` as the shared rectangle routine, `calipers_detail::rectangle` building its box, and `degenerateBox()`, which calls `calipers_detail::degenerate`, for fewer than three points; called on three or more points, `degenerateBox()` returns the first point's box, every vertex `p[0]` and area and perimeter 0) select their optimum exactly; equal optima keep the first support configuration encountered. Metrics and vertices are converted to `long double` only after selection, so they may lose relative accuracy on very thin hulls.
- `expectedBoxAreaApprox()` returns the expected area of the axis-aligned bounding box of the hull rotated by an angle uniform on `[0, 2 pi)`, in rounded `long double` (CF 1578F). Fewer than two points give 0, and a segment of length `L` gives `L^2 / pi`. It takes `O(n)` time, `2n` `atan2` calls and `O(n)` memory, and selects nothing exactly: it is an `Approx` metric only.

Correctness:

- Expected box area: with `h` the support function about `p[0]` and `w(t) = h(t) + h(t + pi)` the width in direction `t`, the box area is `w(t) w(t + pi / 2)`. Expanding the product and shifting the four terms over a full period gives `E = (2 / pi) * I`, with `I` the integral of `h(psi - pi / 2) h(psi)` over `[0, 2 pi)`. Parametrized by an edge-direction angle `psi`, `h(psi - pi / 2)` is attained by the vertex after the last edge whose direction is at most `psi`, and `h(psi)` by the vertex after the last edge whose direction is at most `psi + pi / 2`. Both sequences are the cyclically sorted edge angles, merged in `O(n)`. The second list takes `atan2` of each integer direction rotated exactly by `-pi / 2`, `(y, -x)`, and each list starts at the edge `polarLess` puts first, so a list never wraps inside even when two nearly parallel edges round to the same angle. Within `|x|, |y| <= 10^9` consecutive edge angles differ by at least about `5e-19` against an ulp of at most `4.3e-19`, a margin that rounding in `atan2` could still close; rounding then only reorders events by about an ulp, adding an integral over a span of that size. Between events the integrand is `(u . (sin psi, -cos psi)) (v . (cos psi, sin psi))` for the two fixed vertices `u`, `v`, whose antiderivative is closed form in `sin^2`, `sin * cos` and `psi`. Taking `h` about `p[0]` keeps every term within the hull's diameter. A segment is the 2-gon of its two opposite edges.
- Opposite support indices advance monotonically around a convex polygon. For vertex `i`, every antipodal partner lies between the support of the preceding edge and that of the following edge, including the second endpoint of a tied support edge. Enumerating that interval and keeping `i < j` yields each unordered pair once. Every diameter pair is antipodal.
- The minimum-width strip has a hull edge on one boundary, and a minimum-area rectangle has a hull edge flush with one side. A minimum-perimeter rectangle does too: between support events the half-perimeter is `a cos(theta) + b sin(theta)`, which is concave, so its minimum is at an event. Edge-aligned boxes use three monotone support pointers and exact rational objective comparisons.
- Minimum parallelogram: for `D = P - P` and a normal `a`, let `w(a)` be the unnormalized strip width. The parallelogram with normals `a` and `b` has area `w(a) w(b) / |det(a, b)|`, the reciprocal of `|det(a / w(a), b / w(b))|`, a determinant of two boundary points of the polar of `D`. Its maximum over a compact convex polygon is attained at vertices, which are exactly the distinct rays `+-e_i / w_i` (rotated by a common quarter turn). After merging the cyclic orders of `e_i` and `-e_i` and removing same-ray duplicates, the maximizing partner advances monotonically, so the search is `O(n)` including ties. The final corners intersect the two exact support bands before conversion to `long double`.

### farthestPair

`farthestPair(const vector<Point2<T>> &p)` takes any point cloud with integral `|x|, |y| <= 10^9`, duplicates and collinear points included. It returns the original indices of a farthest pair: the lexicographically smallest sorted pair among all pairs of maximum exact squared distance. For `n >= 2` the indices are distinct, so if all points coincide the result is `{0, 1, 0}`. Empty input gives `{-1, -1, 0}` and a singleton `{0, 0, 0}`. It runs in `O(n * log(n))` time and `O(n)` memory: `convexHullIndices(p, false)` (first-occurrence indices), then the calipers' antipodal pairs mapped back. Every farthest pair joins two strict hull vertices, and each vertex's smallest index is its first occurrence, so the scan finds the lexicographically smallest pair. The header includes `004-convexhull.hpp` for this function.

### farthestPairNaive

`farthestPairNaive(p)` scans every pair `i < j` in increasing order and keeps the first strictly larger squared distance, so it returns exactly `farthestPair`'s result on the same domain: signed integral `|x|, |y| <= 10^9`, asserted for every point through `calipers_detail::bounded`, the check the `ConvexCalipers` constructor uses. It is the lighter all-pairs form (user decision 2026-11-14, Priority): `O(n^2)` time, `O(1)` memory, no hull.

### minimumAreaRectangleApproxQuadratic, minimumPerimeterRectangleApproxQuadratic

`minimumAreaRectangleApproxQuadratic(h)` and `minimumPerimeterRectangleApproxQuadratic(h)` take `ConvexCalipers`' hull domain, with the same assertions through `calipers_detail::hull`, and return the `CaliperBoxApprox` that `ConvexCalipers(h).minimumAreaRectangleApprox()` and `minimumPerimeterRectangleApprox()` return, bit for bit. They follow Freeman and Shapira: each hull edge `e_i` scans every vertex for the extremes of `dot(e_i, q - p_i)` and the maximum of `cross(e_i, q - p_i)`, so the scan costs `O(n^2)` time and `O(n)` memory without the support pointers. The extremes are the values the calipers' pointers reach (support ties change the vertex, never the value), the objective is the same exact ratio compared with `ratioLess`, and the first edge of least ratio wins in both, so `calipers_detail::rectangle` builds the identical box. They are the lighter forms of the calipers' rectangles, kept although not half the lines with dependencies counted (grab: 147 of 162; a Priority exception, user decision 2026-11-27, recorded in `omissions.md`).

### Ownership

Other rows own convex polygon queries (row 15, GE05), two-polygon distance, separation and farthest pair (row 17, GE25) and hull bridges (row 53); row 17 owns the inner and outer common tangents and the widest separating strip, and the Grenander distance (`076-polygon_distance_advanced.hpp`) is in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>) since SUP38 (2026-12-15) ([00-notes.md](00-notes.md#sup26-re-review-2026-11-10)).

## Feature-to-Test Map

`96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py` drives the C++ suite and Python integer cases. The corpus: all 512 subsets of a 3x3 grid, each hull at every cyclic start; 1,000 random clouds with cyclic, rotation and scale/translation variants; 250 thin high-dynamic-range hulls; 10,000 full-128-bit ratio checks; and 3,296 Python integer cases per build. Stress uses all 65,536 4x4 subsets and eight times the random rounds.

| Operation | Test | Oracle |
|---|---|---|
| `ConvexDiameter`, `diameter` and its index ties | Empty, singleton and segment cases | All vertex pairs with independently expanded exact products |
| `antipodalPairs` and tie events | Every input edge direction, all min/max support vertex combinations | Exact set equality and no duplicates |
| `ConvexWidthApprox`, `minimumWidthApprox` | Exact optimum and opposite-support witness; degenerate witnesses `-1/-1`, `0/0`, `0/1` | All edges and vertices, independent 256-bit fraction oracle |
| `CaliperBoxApprox`, `minimumAreaRectangleApprox`, `minimumPerimeterRectangleApprox` | Every edge and point as the four supports; exact selected objective; corners, containment, orthogonality, area and perimeter | Exhaustive support enumeration |
| `minimumAreaParallelogramApprox` | Exact optimum; corner and enclosure properties | Every distinct edge pair with independent 256-bit comparisons |
| `minimumAreaRectangleApproxQuadratic`, `minimumPerimeterRectangleApproxQuadratic` | Every hull `verify` sees (the corpus above, every cyclic start, quarter turns, translations with 7x scale, thin 10^9 hulls, rectangles up to 2e9 x 2e9, segments, empty and one-point inputs); a 32-bit and an 8-bit right triangle with known answers; a 3,001-vertex parabola at two starts (full and stress) | Bitwise equality (`exists`, `edges`, area, perimeter, all eight coordinates with sign bits) with the calipers' rectangles; the first edge of least exact objective from the shared all-edges oracle with 256-bit fractions; the box checks above; the degenerate layout |
| `degenerateBox` | For fewer than three points, all three box queries have `edges == {-1, -1}` and the stated vertex layout | Stated layout |
| `ratioLess` | Edge cases and random full 128-bit operands | Python arbitrary-precision products and the C++ schoolbook 256-bit product |
| `farthestPair`, `farthestPairNaive` | Fixed clouds and 1,000 random clouds (dense, `{-1,0,1}^2`, collinear `y = 3` and `10^9`-scale, half duplicated), each also shuffled; input preserved; `int` coordinates (both) and `int8_t` extremes (`farthestPairNaive`) | All-pairs scan (first strictly larger distance in `(i, j)` order) |
| `expectedBoxAreaApprox` | n = 0 and 1 on every hull (exactly 0); segments including both 10^9 diagonals, reversed (`L^2 / pi`); every hull `verify` sees (regressions, all 3x3 or 4x4 subsets, random and thin 10^9 hulls): `D^2 / pi <= E <= D^2` and `E` at least the minimum-area rectangle; rectangles from 1x1 to 2e9 x 2e9 (`ab + (a^2 + b^2) / pi`); tiny triangles at the origin and at a 10^9 corner; needles 10^9 long and 1 wide; lattice circles of radius 32,045 (324 vertices) and, in full and stress, 1,185,665 (972 vertices) scaled near 10^9 (`E` scales by `k^2`); parabolas of 101 to 30,001 vertices; every cyclic start, quarter turns, translations and a 7x scale | C++ quadrature: the rotated vertices' box area integrated by 10-point Gauss–Legendre between the kinks (edge normals and multiples of `pi / 2`), within `1e-15 D^2` (largest seen `2.8e-17 D^2`); Python oracle: critical angles collected independently, extreme vertices found by brute force at each interval's midpoint, the product integrated exactly with integer extents, within `1e-12 D^2` (largest seen `2.4e-15 D^2`); closed forms; invariances |
| Preconditions | Fifteen checked-build probes: clockwise, collinear, duplicate two-point input and coordinate bound for `ConvexCalipers` and for each quadratic rectangle, a zero fraction denominator, and the `farthestPair` and `farthestPairNaive` coordinate bounds; each was checked by hand to stop on its `calipers_detail::hull` assertion | Expected assertion failure |
| Type domains (`static_assert`) | Once per full or stress run, 15 `-fsyntax-only` compiles: `ConvexCalipers`, both quadratic rectangles, `farthestPair` and `farthestPairNaive` compile for `Point2<lng>` and `Point2<int8_t>` and fail their `static_assert` for `Point2<double>` (unsigned types already fail `Point2`'s own) | Compiler verdict |
| Scale | Strict parabola with 10,001 vertices (full), every query, linear antipodal output bound | Same oracles |

## Commands and Results

Package run, 2026-11-27 (GE02 follow-ups, `/package`; experiment none): Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and 14.4.1, Python 3.14.8, GNU++20, beside other sessions' runs.

| Command | Result |
|---|---|
| `007-rotatingcalipers_tester.py --mode full --seed 1` (optimized, checked, ASan/UBSan; GCC 16.2.1) | PASS, 1,152,002 checks per configuration; 3,296 Python integer cases; Python box-area oracle on 423 hulls (1,689 calls with cyclic starts, quarter turns and translations); 15 assertion probes; 15 type-domain compiles; `MEMORY peak=1394MB` |
| `CXX=g++-14 007-rotatingcalipers_tester.py --mode full --seed 2` (GCC 14.4.1) | PASS, 1,155,402 checks per configuration; the same Python counts, probes and compiles; `MEMORY peak=1367MB` |
| `007-rotatingcalipers_tester.py --mode stress --seed 3` (all three configurations) | PASS, 54,380,274 checks per configuration; 21,296 Python integer cases; box-area oracle on 2,024 hulls (8,093 calls); 15 probes and compiles; `MEMORY peak=581MB` |
| `05-extraction.py ops --filter 007-rotatingcalipers`; `testers --filter 03-Geometry/0` | PASS: 24 operations in 16 extractions on g++ and g++-14; 14 names, quick on the extracted build |
| `02-integration.py` | PASS, 192 standalone and aggregate headers; `MEMORY peak=3498MB` |
| `04-mutation.py run 03-Geometry/007-rotatingcalipers.hpp` | See History, 2026-11-27 |

Library-wide runs, 2026-11-10 (SUP25; same machine, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), this suite's lines, all PASS:

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | `MEMORY` peak |
|---|---|---|---|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | 815 MB | 0.2 s compile + 0.5 s run | 16.2 + 0.5 s | 18.2 + 1.0 s | 1005 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | 856 MB | 0.3 + 0.5 s | 28.0 + 0.9 s | 28.5 + 2.3 s | 1049 MB |
| `01-run.py --mode quick` | — | 20.4 + 0.1 s | 23.1 + 0.3 s | — | 811 MB |
| `01-run.py --mode stress --rounds 1` | 822 MB | 0.1 + 2.5 s | 8.4 + 7.9 s | 8.6 + 25.3 s | 611 MB |

```bash
python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode full --seed 2
python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode stress --seed 3
python3 '96-Local Testing/05-extraction.py' ops --filter 007-rotatingcalipers
python3 '96-Local Testing/05-extraction.py' testers --filter 03-Geometry/0
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
```

## Benchmarks

```sh
g++ -std=gnu++20 -O2 -DNDEBUG '96-Local Testing/03-Geometry/007-rotatingcalipers_benchmark.cpp' -o '<scratchpad>/calipers-benchmark'
'<scratchpad>/calipers-benchmark'
```

The input is a strictly convex integer parabola, every point a hull vertex. Setup is timed separately, and a warmup precedes seven measurements; the table gives medians. The brute force checks every edge pair with the same exact comparator, and its objective is checked against the polar result. Checksum `2.00271e+12`. Latest run 2026-11-14 (`/finish GE02`, experiment none), i9-11900H, GCC 16.2.1, `MEMORY peak=9MB`. Mutation campaigns of this and other sessions ran beside it (load average 8.3 on 16 threads), so absolute times are about 1.8 times the unloaded 2026-10-07 medians; the ratios stayed within 3% of those except the largest.

| n | setup µs | polar µs | all edge pairs µs | brute / polar |
|---:|---:|---:|---:|---:|
| 32 | 4.082 | 7.733 | 5.513 | 0.71 |
| 128 | 11.625 | 30.698 | 83.540 | 2.72 |
| 512 | 22.414 | 128.546 | 1,430.06 | 11.12 |
| 2,048 | 78.931 | 632.975 | 22,347.6 | 35.31 |
| 8,192 | 352.874 | 3,089.91 | 360,641 | 116.72 |

At `n = 32` the all-pairs brute force is faster by about 2 µs; the linear algorithm is kept at every size, without a second implementation or threshold.

## Sources

Inspected on 2026-09-27:

- [KACTL HullDiameter.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/HullDiameter.h): the strict hull contract and the `O(n)` antipodal scan. No code was copied.
- CGAL `min_quadrilateral_2` [documentation](https://github.com/CGAL/cgal/blob/master/Bounding_volumes/doc/Bounding_volumes/CGAL/min_quadrilateral_2.h) and [implementation](https://github.com/CGAL/cgal/blob/master/Bounding_volumes/include/CGAL/min_quadrilateral_2.h) (`min_parallelogram_2`, lines 444–623): the API contracts and linear claims. The polar reduction used here was derived independently.
- Schwarz, Teich, Vainshtein, Welzl and Evans, SoCG 1995, read on 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)): the minimum parallelogram takes `O(n)`, and some optimal parallelogram has one side of each opposite pair flush with a polygon edge. The polar reduction yields the same fact, since its optimal normals are hull edge normals. The two-page abstract gives no proofs and scans a different characterization, so the argument above cannot be checked against it. The other papers CGAL cites were not read.
- `expectedBoxAreaApprox` comes from OI Wiki's calipers exercises (CF 1578F); the 2026-11-14 sweep's other decisions are in [00-notes.md](00-notes.md#ge02-re-audit-decisions-2026-11-14).
- The `farthestPair` sources are in [00-sources.md](00-sources.md#ge02-completeness-sweep-fetched-2026-10-07) and the sweep's decisions in [00-notes.md](00-notes.md#ge02-completeness-decisions-2026-10-07). `OLD/algorithms.cpp` and `OLD/[1] algorithms.cpp` contain no caliper code.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 旋转卡壳, 旋转卡尺, 凸包直径, 平面最远点对, 最小矩形覆盖, 最小外接矩形, 凸包宽度, 对踵点.

Search aliases (GE02, grab --find): expected bounding box area, random rotation bounding box, Framing Pictures, 随机旋转包围盒期望面积, brute force farthest pair, all pairs diameter, 暴力最远点对.

## History

- 2026-09-27: original GE02, full suite (seed 20260927, 626,364 checks) passed on g++ 16; `farthestPair` missing, degenerate witnesses untested.
- 2026-10-07: re-audit, implemented `farthestPair`; 4 findings fixed; full suite, stress and benchmark passed on g++ 16; independent review reproduced every full count and probe and confirmed one package defect (in `006-circle.hpp`).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (OI Wiki page titles and common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed.
- 2026-11-14: GE02 re-audit (GE02, experiment none): added `expectedBoxAreaApprox` after the completeness sweep; the first mutation campaign removed the redundant initial maximum search of `rectangleApprox` and the parallelogram merge's opposite-direction clause; independent review: exact polar starts for `expectedBoxAreaApprox` (rounded angles of nearly parallel edges could tie) and a shorter comment; two changed-lines campaigns; full on g++ and g++-14, stress, extraction and `02-integration.py --sanitizers` passed.
- 2026-11-15: `/finish GE02` (experiment none): added `farthestPairNaive` (user decision 2026-11-14, a Priority exception recorded in `omissions.md`), checked beside `farthestPair` on every cloud, with `int` and `int8_t` rounds and a bound probe; the coordinate check moved to `calipers_detail::bounded`; review fixes to stale counts and seeds in Commands; the changed-lines campaign's one non-equivalent survivor (a loosened `static_assert`, `LOS 830`) is caught by six new type-domain compiles; benchmark rerun; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: `/package GE02`, Limits recheck (experiment none): the items naming other rows' operations moved to Contracts (Ownership) and their provenance to Sources; Freeman–Shapira's rectangles are to be tried as lighter forms (user decision 2026-11-27, filed as a GE02 follow-up); independent review of the documents; no code or test change.
- 2026-11-27: `/package GE02` follow-ups (experiment none): added `minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` (Freeman–Shapira, a Priority exception, user decision 2026-11-27) and moved the shared hull checks, degenerate box, rectangle builder and `ratioLess` into `calipers_detail`; the edge fields and `degenerateBox` on three or more points written into Contracts; changed-lines mutation campaign, 2 survivors closed by tests and 3 equivalent; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: mutation record (mewt 4.0.0, 71 changed lines): 47 killed of 50; earlier campaigns 2026-11-15 (changed lines) and 2026-11-14 (whole file, a sample of 500 of 1,214; 2 and 10 changed lines); the open survivors equivalent, backed for four lines by a differential run of 2026-11-14; tests added: the edge fields below three points, `degenerateBox` on a triangle, the six type-domain compiles of 2026-11-15; full record: `git show 'bfa4ff3:03-Geometry/Docs/007-rotatingcalipers.md'`.
- 2026-11-28: `/finish GE02` (experiment none): the independent review of the follow-up diff found no defect in this header; its kept forms entered `duplicates.md` (Keeps).
