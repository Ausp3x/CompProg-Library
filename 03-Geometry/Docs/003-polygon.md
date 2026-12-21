# 003-polygon.hpp — Evidence

Owned by package GE01 (geometry foundations, with `001-point.hpp`, `002-line_segment.hpp` and `004-convexhull.hpp`). Every operation in the row has a test.

## Contracts

### Numeric Policy

The GE01 numeric policy in [00-notes.md](00-notes.md#rows-0104-ge01) applies.

### Polygon Conventions

- A ring has no repeated closing vertex, and the total vertex count is at most `INT_MAX`.
- Area, moments and winding apply algebraically to any oriented closed walk. Geometric area, centroid, convexity and Pick interpretations need a simple polygon; simplicity validation belongs to GE04's sweep.
- A polygon with holes is `{outer CCW, holes CW}`. Its rings must be simple and disjoint, with holes that do not touch and lie strictly inside the outer ring. Signed sums subtract holes.
- In complexity comments, `n` is the total vertex count and `r` the ring count (`r = 1` for a single ring).
- Traversals are linear, with constant auxiliary storage apart from the cut's output. Lattice gcd work adds `O(log(C))` per edge.

### PolygonMoments, polygonMoments, signedArea2, signedAreaApprox

`area2` is twice the signed area, and `x6` and `y6` are six times the signed first moments, all exact for integral `T` within the common bound. The area is positive for a CCW simple polygon and zero for an empty walk. `signedAreaApprox` halves the area in long double. `<<` is declared only when `lll` can be streamed, which `03-cpp.md` (Printing) has `01-template.hpp` provide; until it does (SUP35, when it converts the template), integral `PolygonMoments` (with `lll` fields) print through `debugView` alone.

Correctness: area and first moments sum signed edge wedges, and linear summation handles oriented holes.

### makeCCW

`makeCCW(p)` (user decision 2026-11-12) takes one ring, a `vector<Point2<T>>` (a vector of rings does not compile), by value. It returns the ring reversed (`std::reverse`, so the start vertex becomes the last) when `signedArea2(p) < 0`, and unchanged otherwise, including zero area and fewer than three points. For integral `T` the result's signed area is therefore `>= 0` and `makeCCW` is idempotent. For floating `T` the rounded area of the reversed ring need not be the negation of the input's, so both can be negative and neither claim holds. For a self-intersecting ring the sign is that of the total signed area. It composes `signedArea2` and `reverse`, with their domain: integral exact, floating as rounded. Cost: `O(n)` time, `O(1)` beyond the returned ring.

### centroidExact, centroidApprox

Both return `false` when the signed area is zero (computed zero for the floating form) and then leave `out` unchanged. The exact form requires integral coordinates and supports signed rings; the `log(n * C^3)` term in its cost is the gcd normalization.

Correctness: dividing the first-moment numerators by `3 * area2` gives the centroid.

### PolygonLocation, WindingResult, polygonWinding, polygonContains

The boundary is checked first; winding then counts upward and downward crossings with opposite signs, using half-open vertical intervals. When `boundary` is true, `winding` is unspecified. Empty, point and segment walks have no interior. The rings overload uses nonzero fill, and a point on any ring's boundary is reported as boundary.

### polygonPerimeter

Closed-walk length: an empty walk or a single point gives 0, two points give twice their distance, and the rings overload includes hole boundaries.

### polygonConvex

Assumes a simple ring, in either orientation; it is not a simplicity test. `strict` rejects collinear consecutive vertices, while the weak form allows forward-collinear ones. Fewer than 3 vertices, zero area, zero-length edges and backtracking always return `false`.

Correctness: a simple polygon is convex exactly when its turn signs are consistent and nonzero, with backtracking and repeated edges rejected.

### latticeBoundary, latticeInterior

Integral coordinates with `|coordinate| <= 10^9`, asserted per vertex. `latticeBoundary` sums the edge gcds, which counts distinct boundary points only for simple rings of nonzero area. `latticeInterior` applies Pick's theorem to a simple ring of nonzero area in either orientation. The rings overload requires one CCW outer ring and `r - 1` CW holes (asserted) and applies the Euler correction `1 - h`.

Correctness: Pick's theorem gives `I = (abs(area2) - B) / 2 + 1` for a simple lattice ring, where `B` is the sum of edge gcds; subtracting holes changes the constant to `1 - h`.

### polygonCutApprox

Takes a ring `p` and a directed line `a -> b` (`a != b`, asserted) and returns, by the Sutherland–Hodgman step, the part of `p` in the closed left half-plane. A kept vertex has `orient >= 0`, and a crossing point is inserted only on a strict sign change, so no crossing is duplicated. The output has at most `2 * n` vertices. It may contain collinear vertices and zero-width bridges along the cut line, and for a nonconvex input it may be a non-simple walk; for a simple input its signed area equals the area of the clipped region. Signs are exact for integral `T`. For `|coordinate| <= 10^9` each crossing parameter is the quotient of two exactly computed long-double crosses, so it is rounded once. Floating input uses computed signs.

Correctness: the cut replaces each excursion into the open right half-plane with a path along the cut line. Every point in the open left half-plane keeps its winding number, and every point in the open right half-plane gets winding 0, because the new walk lies in the closed left half-plane. The signed area is the integral of the winding number, so it equals the area of the polygon intersected with the half-plane, even with bridges present.

### rasterizePolygon, rasterizePolygonNaive

Integral `T` with `|coordinate| <= 10^9` (asserted), one ring or rings (a polygon with holes) that are simple, pairwise disjoint and non-touching, with nonzero area, in any orientation (NTNU 演算法筆記, scanline fill). For each lattice row `y` from the lowest to the highest vertex, the result lists the maximal runs `{y, x1, x2}` of consecutive lattice points: rows ascend, runs ascend within a row, and rows without points are omitted. With `boundary = true` (the default) it covers the closed region, every lattice point inside or on the boundary. With `boundary = false` it covers only the interior. The plan's "interior lattice spans" did not say whether boundary points count, so both are offered (`00-notes.md`, GE01 Re-audit Decisions (2026-12-20)).

Correctness: for a region that is the closure of its interior, the closed set on line `y` is the union of the closures of its cross-sections just above and just below `y`. Each cross-section is paired from the sorted crossings of the edges that span the strip, `lo <= y < hi` above and `lo < y <= hi` below. A crossing is the exact rational `x = (a.x * dy + (y - a.y) * dx) / dy`, whose numerator is below `6 * 10^18` and fits `lng`. Crossings are sorted by `lll` cross-multiplication, and the runs are rounded with `ceilDiv` and `floorDiv`. A horizontal edge, a vertex touching the row and an edge ending on it are all limits of one of the two strips, so no case is special. An interior point has an open neighbourhood inside the region, so it lies in an open span of both strips. Conversely, a point inside an open span of both is off every edge through the row: a non-horizontal edge through it would be an endpoint of a span, and a horizontal edge through it would leave one strip outside. So the interior runs are the intersection of the two strips' open spans, taken in one merge. Pairing by sorted order is the even-odd rule, which equals the nonzero rule on simple disjoint rings.

Cost: `O(n * log(n) + H + sum of k * log(k))` time, with `H` lattice rows and `k` edges spanning a row, and `O(n + output)` storage. The active edges are kept in a list, refilled from the edges sorted by lower end and filtered each row. The ring forms copy the ring into a one-ring list, spelled `vector<vector<Point2<T>>>{p}`: `vector{p}` would deduce a copy of the ring and recurse into the same overload.

`rasterizePolygonNaive` returns the same runs by testing every lattice point of the bounding box with `polygonWinding`, a point counting as inside when its winding is odd (the even-odd rule, which equals the scanline's pairing for any orientation of the rings, holes wound like the outer ring included) (NTNU's 試誤法, a slower algorithm kept as lighter by its dependencies: it needs rows 01 and 03 only, against rows 01 to 03 and `05-Mathematics/001-mod_arithmetic.hpp` for the scanline; by lines it is not lighter, `grab` printing more lines for it (140 against 103 on 2026-12-21, printing included); `01-principles.md`, Priority). It asserts the coordinate bound on every vertex (2026-12-21). Cost: `O(X * Y * n)` for an `X` by `Y` box.

### Lite Forms

`003-polygon_lite.hpp` (`03-cpp.md`, Lite Forms) holds one form per operation that `grab` prints in more than 88 lines: `polygonMomentsLite`, `centroidExactLite`, `centroidApproxLite`, `polygonWindingLite`, `polygonContainsLite`, `polygonPerimeterLite`, `polygonConvexLite`, `latticeInteriorLite`, `polygonCutApproxLite`, `rasterizePolygonLite` and `rasterizePolygonNaiveLite`, each with its ring and rings overloads and flags. They take the folder's `PLite<T>` (`00-notes.md`, Lite Forms) and compute in `T` without widening, so they equal the full operations whenever every sum and product of two coordinates fits `T` (`lll` for `|coordinate| <= 10^9`). Grab prints each in 25 to 51 lines with `PLite`.

- Results: moments as `array<T, 3>` `{area2, x6, y6}`; `centroidExactLite` as a reduced `{x, y, d}` with `d > 0`, or `d = 0` for zero area; `centroidApproxLite` as `bool` with an out-parameter, like the header; winding as `pair<int, bool>` `{winding, boundary}`, winding 0 on the boundary; containment as `0`, `1`, `2` for Outside, Boundary, Inside; raster runs as `vector<array<T, 3>>`.
- `latticeInteriorLite` takes the absolute total area, so it also accepts a clockwise outer ring with counterclockwise holes, and equals the header on the header's domain.
- Dropped assertions (none keeps memory access in bounds): the coordinate bounds of the lattice and raster forms, `latticeInterior`'s orientation and nonzero-area checks, the cut's `a != b` and the `INT_MAX` size checks.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `rasterizePolygon` (rings): the row loop, guarded on every vertex.
  - Guard, `if (!polygon_detail::bounded(p[i])) { return {}; }`: past a violated coordinate bound under `NDEBUG`, `rasterizePolygon` ran about `2^63` rows from `-4 * 10^18` to `4 * 10^18` and grew until killed, a vertex at `y = LLONG_MAX` made `y <= hi` always true and `++y` overflow, and an `x` beyond the bound overflowed the crossing numerators; the Naive form did the same over its bounding box (reviews 2026-12-21). Such an input now returns no runs. The test runs in `T` before any cast to `lng`, so an `lll` coordinate of `2^64` is seen rather than truncated, and it never negates the minimum of `T` as `abs` would. Within the domain it never binds: every row and column lies in `[-10^9, 10^9]`, so the loops end at their last row and column without overflow, and an empty input, whose Naive box is `[max, min]` of `T`, never enters them. It replaces span caps of `2 * 10^9` (`/finish GE01`), whose boundary mutants only a valid span of exactly `2 * 10^9` rows could kill and whose Naive form overflowed `__int128` on an empty input at `T = lll`, and the `y == hi`, `x == x1` and `y == y1` breaks they made redundant.
- `rasterizePolygonNaive` (rings): the row and column loops over the bounding box, guarded on every vertex.
  - Guard, `if (!polygon_detail::bounded(q)) { return {}; }`: the same guard as in `rasterizePolygon` above, for the bounding box, with the same reasons.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/003-polygon_tester.py` runs the optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan/UBSan builds of the shared runner [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>). Quick mode omits the sanitizers and shrinks the exhaustive and random corpora; stress mode extends them.

The base oracle is unions of unit grid cells, which supply area, first moments, occupancy, perimeter and enumerated lattice points. Reversal, triangle barycenters, floating dyadic and wide-coordinate regressions supplement it.

| Operation | Test | Oracle |
|---|---|---|
| `PolygonMoments` (`+=` through the rings overload), `polygonMoments`, `signedArea2`, `signedAreaApprox` (ring, rings) | Signed area and moments, oriented holes, every ring overload | Grid-cell union area and first moments; reversal |
| `PolygonMoments`, `WindingResult`: `<<` and `debugView` | `printing()`: floating moments default `0 0 0` and `1.5 -2.25 0`, `lll` moments through the hook past 64 bits, winding results default `0 0`, `-2 0` and `3 1`; `static_assert`s that `WindingResult`, `PolygonMoments<double>`, `<float>` and `Linear2` are writable and that `PolygonMoments<int>`, `<lng>`, `RationalPoint2` and `LinearIntersection2` are not while `lll` has no stream `<<` | Literal expected text |
| `centroidExact`, `centroidApprox` | Exact and approximate centroids, including `out` left unchanged on zero area | Grid-cell first moments; triangle barycenters |
| `PolygonLocation`, `WindingResult`, `polygonWinding`, `polygonContains` | Winding, nonzero-fill containment and boundary, holes | Grid-cell occupancy |
| `polygonPerimeter` (ring, rings) | Perimeter including holes | Grid-cell union perimeter |
| `polygonConvex` (strict, weak) | Strict/weak convexity | Grid-cell histogram fixtures |
| `latticeBoundary`, `latticeInterior` (ring, rings) | Lattice gcd counts and Pick, with holes | Enumerated lattice points |
| `makeCCW` | `verifyCCW` on 17 fixed `lng` rings (empty, 1 and 2 points, collinear and backtracking, both square orientations, zero-area bowtie, area2 -8 self-intersecting ring, doubled square, ±10^9 slivers and thin triangles), `int` and long double fixed rings, the default `vector<point>` call, and random `lng`, `int` and quarter-step long double rings with their reverses and self-cancelling concatenations | Exact trapezoid-sum sign in `lll` (not `cross` or `signedArea2`) decides reversed or unchanged; idempotence; nonnegative result area |
| `polygonCutApprox` | 14 lines per histogram polygon plus empty, edge-line, whole, wide-diagonal, nonconvex-bridge and floating regressions; the output-size bound; vertices on the closed left side | Expected area integrates each cell's clipped column heights piecewise-linearly, self-checked by complementary half-planes summing to 1 per cell |
| `rasterizePolygon`, `rasterizePolygonNaive` (ring and rings, both `boundary` values, the default, `int` coordinates) | 14 hand cases in both orientations (spikes with vertices on a row, V notches, combs, a dart, slivers, corners at ±10^9); 10 x rounds random rings (convex hulls, stars, 2-opt untangled, x-monotone with horizontal edges, slivers, inserted collinear vertices, moved near ±10^9); 2 x rounds outer rings with up to 9 holes; a unit-width column of 10^6 rows (2 * 10^4 quick); a tall parallelogram; holes wound like the outer ring; the triangle literal `{{0, 0, 4}, {1, 1, 3}, {2, 2, 2}, {3, 2, 2}}` through the ring overload; empty input (`raster no rings`, and the empty ring and rings at `T = lll` and `int`, whose Naive box is `[max, min]` of `T`) | Brute force over the bounding box with the tester's own exact on-edge test and even-odd ray count (not `polygonWinding`); Pick's theorem as a second check on the totals |
| Lite forms: `polygonMomentsLite`, `centroidExactLite`, `centroidApproxLite`, `polygonWindingLite`, `polygonContainsLite`, `polygonPerimeterLite`, `polygonConvexLite`, `latticeInteriorLite`, `polygonCutApproxLite` (ring and rings) | `basic<Lite>`, and `suite<Lite>` runs every header phase from the same seed (histogram cells, exhaustive small histograms, long wide walk, holes cells, triangle barycenter) through the `Lite` adapter | The header's oracles (cell sums, incident cells, cell-integrated cuts, Pick by enumeration) and exact equality with the header operation on every call |
| Lite forms: `rasterizePolygonLite`, `rasterizePolygonNaiveLite` (ring and rings, both `boundary` values) | `verifyRaster<Lite>` and `raster<Lite>`: every hand, random, hole, tall-column and same-orientation-hole case | Brute force with even-odd counting, Pick totals, run-for-run equality with the header |
| `PLite` `debugView` | `printing`: `x=-3;y=1000000000000000000;` and `x=1.5;y=0;` | Literal text |
| Preconditions | 18 assertion probes (`raster-large`, `raster-small` added 2026-12-20, `raster-naive-large` 2026-12-21, `raster-naive-large-x`, `raster-naive-negative-x`, `raster-naive-negative-y` by the `/finish GE01` review 2026-12-21, and `raster-wide` (an `lll` coordinate of `2^64`, which the cast to `lng` had hidden), `raster-naive-min` and `lattice-min` (the minimum of `lll`, which `abs` had negated) by the review of its fix), including `a == b` for the cut and `holes-flat`, `holes-zero-total`, `holes-negative-total` for the rings form of `latticeInterior` | Expected assertion failure in a subprocess |
| The Lite point type `PLite` every form of the file opens with: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` (2026-12-21) | Hand-computed literals |

Approximate checks use scale-aware tolerances on these fixtures; they do not establish a universal error bound for ill-conditioned floating inputs.

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, mewt 4.0.0, Python 3.14, GNU++20. The final checks of GE01, `python3 '96-Local Testing/07-checks.py' GE01` (`05-testing.md`, Package Checks), ran on 2026-12-20 and, after the independent review's fixes, again in full on 2026-12-21 over the four headers together: 57 of 61 stages passed, and the four mutation samples failed only until their survivors got the notes below, which the check reads. After `/finish GE01`'s review fixes they ran again in full on 2026-12-21: 57 of 61 stages passed, the four mutation stages failing only on the records of the changed blobs; each sample was then rerun with `04-mutation.py sample` over every line changed since `master` and recorded below. After the polygon fixes that the review of `/finish GE01`'s changes asked for, the checks ran a last time on 2026-12-21: all 61 stages passed in 2,026 s; the tables show the counts of that run, and the memory peaks of the run before, since the unchanged suites replayed their cached results.

| Stage | Result |
|---|---|
| `003-polygon full g++` | PASS, 1,127,730 checks per configuration, 18 assertion probes, `MEMORY peak=1607MB` |
| `003-polygon full g++-14` | PASS, the same, `MEMORY peak=1617MB` |
| `003-polygon stress` | PASS, 7,350,640 checks, `MEMORY peak=1155MB` |
| `003-polygon coverage` | PASS, listing below |
| `003-polygon mutation` | samples below |
| `extraction ops`, `testers` and `lite` for `003-polygon` | PASS (every row operation and Lite form extracted and compiled on g++ and g++-14, each form within 88 lines) |
| `migration`, `integration`, `workspace`, `consistency`, `braces` | PASS |
| quick mode of the dependent `03-Geometry` testers 005–011, 013–017, 019 and 054, and full mode of the changed tool testers | PASS |

```bash
python3 '96-Local Testing/07-checks.py' GE01
python3 '96-Local Testing/03-Geometry/003-polygon_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/003-polygon_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/003-polygon_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `714d7a8d5d8a`; `05-testing.md`, Coverage), the stage `003-polygon coverage` of the run above:

Coverage run (2026-12-21, lite blob `2e6275c98aa9`), the same stage, for `003-polygon_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/003-polygon_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 172 lines with a counter in 2 builds, 3 never executed; no function body without a counter; Lite: 137 lines, 3 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/003-polygon_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 108 branches, 27 with an outcome never taken; Lite: 80 branches, none with an outcome never taken
```

- Lines never executed: 20 (`return *this;}` of `PolygonMoments::operator+=`) and the assertions on 156 (`latticeBoundary`) and 242 (`rasterizePolygonNaive`). Each runs (the branch counts below show the assertions evaluated about 250,000 and 505,000 times), but the optimized and `-O1` checked builds fold its code into the caller or the loop's first line (a code placement the compiler decides).
- Branch outcomes never taken: the false outcomes of the four comparisons of `polygon_detail::bounded` (line 10) and the failure paths of the assertions on lines 29, 39, 44, 51, 93, 107, 121, 128, 134, 153, 156, 163, 168 (both), 173, 175, 177, 183, 198, 200 and 242, which only a violated precondition takes (the probes take them in their own builds); and the true outcomes of the vertex guards on lines 201 (`rasterizePolygon`) and 243 (`rasterizePolygonNaive`), reached only past a violated coordinate bound (Internals).
- Lite form: line 7 (`PLite`'s fields) and lines 11 and 13 (`PLite`'s `/` and `<`), folded the same way: `liteHead` calls them on constants, and the Lite file's mutation sample of 2026-12-21 on blob `0d2c3d2325d0` killed their mutants.

Mutation sample (2026-12-21, header blob `714d7a8d5d8a`): 47 of 50 killed; equivalent: 234 the vertex guard of `rasterizePolygonNaive` binds only past the asserted coordinate bound; 252 a horizontal edge is active only on its own row, where neither `y < b.y` nor `a.y < y` holds, so it adds no crossing; 1013 differs only for a ring of exactly INT_MAX vertices, inside the domain, where the mutant fails its assertion: no test can build those 2^31 - 1 points (32 GB of input), so this survivor is untestable rather than equivalent

Mutation sample (2026-12-21, lite blob `2e6275c98aa9`): 49 of 50 killed; equivalent: 150 below three vertices the loop returns false anyway: n = 0 never sets `sign`, n = 1 has a == b, and n = 2 has a zero turn, which fails when strict and gives (b - a).dot(a - b) < 0 when not

## Sources

GE01 run of 2026-12-20 (sources with their SHA-256 and the parts read): [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-12-20).

The implementation was written independently from the geometric identities. Notebook implementations were compared, not copied as correctness guarantees. Completeness-sweep sources: [00-sources.md](00-sources.md#ge01-completeness-sweep-fetched-2026-10-07); candidates not adopted: [00-notes.md](00-notes.md#ge01-completeness-decisions-2026-10-07). GE01 re-audit sources: [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-11-11); its decisions: [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-11-11).

- [KACTL team notebook PDF](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/kactl.pdf), saved November 24, 2024 edition: printed pp. 16–18 (polygon area, centroid, containment), read for operations, overflow warnings and degeneracy conventions.
- [Stanford ICPC notebook, 2015–16 PDF](https://raw.githubusercontent.com/jaehyunp/stanfordacm/master/notebook.pdf), miscellaneous geometry section 2.2, pp. 6–7. Its approximate EPS predicates are not adopted for exact integer topology or sorting.
- [cp-algorithms: Area of simple polygon](https://cp-algorithms.com/geometry/area-of-simple-polygon.html) and [Pick's theorem](https://cp-algorithms.com/geometry/picks-theorem.html), inspected September 27, 2026. The holes formula is derived here by subtracting each hole's interior and boundary lattice points.
- [KACTL PolygonCut.h](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/PolygonCut.h), fetched 2026-10-07. KACTL keeps the right side and inserts on a `(a < 0) != (b < 0)` change; this library keeps the closed left side and inserts only on strict sign changes, so no crossing is duplicated.
- Legacy: `OLD/Team Notebook/src/geometry/polyarea.cpp` and its counterparts in `algs.cpp` and `algsbetter.cpp`. This header covers their absolute area. The historical name `polyArea` is not a compatibility API. The legacy bytes are untouched.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): Pick's theorem, shoelace formula, polygon area; Pick 定理, 二维计算几何基础, 多边形面积, 点在多边形内, 鞋带公式, 皮克定理, 多边形重心, 环绕数, 凸多边形判定, 多边形切割.
Aliases (GE01): make counterclockwise, orient polygon, reverse orientation, 逆时针化.

## History

- 2026-09-27: original GE01, full suite (seed 20260927, 289,431 checks) passed on g++ 16.
- 2026-10-07: re-audit, added `polygonCutApprox`; 5 findings fixed; full suite and stress passed on g++ 16; independent review confirmed three package defects, all fixed (here pre-existing `-Wsign-compare` warnings in five polygon asserts).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<typename Polygon = vector<point>>`), so `grab` of a function brings that type; quick, full and `CXX=g++-14` full runs of `01-run.py --filter 03-Geometry` and `02-integration.py` passed; no mutation record, so no campaign.
- 2026-11-07: SUP24 added the English search aliases (`grab --find`); no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese search aliases: OI Wiki page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: GE01 re-audit (GE01): header unchanged; full, `CXX=g++-14` full, stress, extraction (`testers`) and `02-integration.py` passed against the changed `001-point.hpp` and `002-line_segment.hpp`; no mutation campaign, since the header was unchanged.
- 2026-11-12: /finish GE01: added `makeCCW` by user decision (one ring; a vector of rings does not compile); first mutation record (whole file, 7 test gaps closed, 3 probes added); full suite passed on g++ and g++-14, stress passed.
- 2026-11-12: mutation record (mewt 4.0.0, whole file, uniform sample of 818): 451 killed of 500, the 49 survivors equivalent, untestable at `INT_MAX` vertices or masked by an earlier assertion; tests added: the 7 gap tests of an earlier campaign that day, 3 of them probes; full record: `git show 'bfa4ff3:03-Geometry/Docs/003-polygon.md'`.
- 2026-12-20: GE01 run (`/package GE01`, to 2026-12-21): added `rasterizePolygon` and `rasterizePolygonNaive` (omission sweep; before landing, their ring overloads recursed forever through `vector{p}` and the Naive form filled same-oriented holes, both fixed and tested); converted (comment shapes, 135-character layout, `debugView` hooks on `PolygonMoments` and `WindingResult`, Contracts); 11 Lite forms in `003-polygon_lite.hpp`; every assertion probe of rows 03 and 04 rechecked to die by glibc's own `Assertion` line, none by a libstdc++ check; final checks passed (Commands and Results).
- 2026-12-21: GE01 independent review (`@reviewer`, xhigh), fixes here: `rasterizePolygon` and `rasterizePolygonNaive` end their loops at the last row and column (guards past a violated coordinate bound), the Naive form asserts the coordinate bound, probe `raster-naive-large`; final checks rerun in full and passed (Commands and Results).
- 2026-12-21: `/finish GE01` review (`@reviewer`, xhigh, 14 findings, all fixed). Here: `rasterizePolygon` and `rasterizePolygonNaive` first capped their row and column spans past a violated coordinate bound, probes `raster-naive-large-x`, `raster-naive-negative-x`, `raster-naive-negative-y`; the review of this run's changes (6 findings, all fixed) found that cap overflowing `__int128` on an empty `lll` input and its boundary mutants untested, so both now return no runs once a vertex leaves the bound, tested in `T` by `polygon_detail::bounded` before any cast (Internals), and the one review of that fix (5 findings, all fixed) added the vertex check on `x` too, the check before the cast to `lng` (probe `raster-wide`) and an assertion without `abs`, which negated the minimum of `lll` (probes `raster-naive-min`, `lattice-min`, also in `latticeBoundary`), and the Naive loops start from `lng(x0)` and `lng(y0)`, since `T = lll` failed `-Wconversion`; the header includes `05-Mathematics/001-mod_arithmetic.hpp` directly for `ceilDiv` and `floorDiv`; the closed-region default of `rasterizePolygon` recorded as decided without the user (`00-notes.md`). Final checks rerun (Commands and Results); mutation samples over every line changed since `master`: header 47 of 50, Lite 49 of 50.
