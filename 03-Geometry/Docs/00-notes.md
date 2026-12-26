# 03 Geometry — Notes

These notes hold the rules that the geometry headers share, such as which results are exact. They say which folder owns a task that could stand in several. They also say what was left out and why. Read them before you write a header here or propose an operation.

The operations are on the [folder's page](../00-index.md). What was tested for a header stands in its own document in this folder, such as [001-point.md](001-point.md). These notes leave out the first zero of a header's number: `12` is the header whose name starts with `012`.

## Shared Contracts

### Numeric Policy

- **Exact Predicates:** Integer predicates are exact on stated coordinate bounds. Integral dot products, determinants, squared distances and coordinate differences inside predicates widen to `lll` before any arithmetic; every intermediate must fit `lll`, and vector arithmetic must fit the stored `T`. Check the degree of every intermediate before choosing `lll` or arbitrary precision. `|coordinate| <= 10^9` is the shared sufficient domain for rows 01–09.
- **Divisions:** Division-based constructions return either an exact rational (`RationalPoint2`: gcd-normalized, `d > 0`, no rational ordering) or a separately named `Approx` result in `long double`. A predicate never multiplies two rationals.
- **Floating Arithmetic:** It (floating `T`, and every API ending in `Approx`, which returns `long double`) uses ordinary rounding with computed signs and comparisons. There is no hidden epsilon, no certified error bound and no adaptive precision, so near cancellation the topology can differ from exact real arithmetic. Inputs, intermediates and results must be finite, and nonzero divisors and geometric distinctions must survive rounding.
- **Tolerances:** Only membership queries accept an explicit absolute length tolerance `>= 0`: row 06's `locate`, `onBoundary` and `contains`, each defaulting to zero. Sorting and map order never use epsilon equality; `polarLess` and the hulls are integral-only because floating rounding breaks a comparator's strict weak ordering, except `convexHullApprox`, whose sort is exact and whose rounded orientation signs may keep or drop a nearly collinear point (user decision 2026-12-20). In rows 01–08 an approximate construction returns a line as two points (`array<dpoint, 2>`) whose left side is the positive side.
- **Exact and Approximate:** Exact predicate signs do not make approximate intersections exact; the two guarantees stay separate.
- **Filtered Predicates:** Adaptive and filtered floating predicates belong to `036-exact_predicates.hpp`, which any tier may depend on.

### Rows 01–04 (GE01)

- **Coordinates:** `Point2<T>` and `Point3<T>` accept signed integral and floating `T`. `|x| <= 10^9` is sufficient for every operation, including the cubic `tetraVolume6`, the degree-3 intersection numerators (`<= 24 * 10^27`) and the polygon first moments (terms `<= 4 * 10^27`, summable over `INT_MAX` vertices).
- **Line Topology and Lattice Counts:** Exact line topology, `canonicalLine` and the lattice counts require integral coordinates with `|x| <= 10^9` and assert this bound. Point primitives, hulls and the other integral polygon routines also accept wider coordinates as long as every intermediate fits `lll`.

### Rows 05–08 (GE02)

The exact APIs are `closestPair`, `closestPairSimple`, `closestPairRandomized`, `closestPairNaive`, `closestPair3`, `closestPair3Naive`, `circleRelation`, `Affine2` (over its field `R`), every support or optimum choice of `ConvexCalipers`, `farthestPair` and `farthestPairNaive`, all on signed integral coordinates. Every other API is an `Approx` API under the policy above.

### Topology and Domains

- **Result States:** Intersection and feasibility results distinguish empty, point, segment/ray/line/plane overlap, coincident and unbounded states. Endpoints are closed; `a == b` is a singleton for every linear kind; a zero direction is parallel to everything; two singletons are always collinear.
- **Polygon Rings:** They have no repeated closing vertex and `n <= INT_MAX`. Area, moments and winding apply algebraically to any closed walk; their geometric meaning needs a simple polygon. Convexity assumes simplicity, and Pick's theorem needs nonzero area. A polygon with holes is `{outer CCW, holes CW}` with simple, disjoint, non-touching rings. `012-segmentintersection.hpp` owns simplicity validation, not `003-polygon.hpp`.
- **Hulls and Calipers:** Hull output starts at the lexicographic minimum, proceeds CCW and never repeats its start; duplicates are removed; `keep_collinear` retains every distinct boundary point; `convexHullIndices` names the first input occurrence of each hull point. Calipers require a strictly convex CCW hull (`convexHull(..., false)`), accept empty, singleton and segment inputs, and return original indices with lexicographically smallest ties.
- **Circles and Disks:** Circles are boundaries and disks are filled sets. Zero radius denotes a point. Intersection counts use `-1` for infinitely many; in a fixed-size result array only the prefix `[0, count)` is meaningful.
- **Unbounded Feasibility:** Halfplane and halfspace APIs never disguise unbounded feasibility with an arbitrary bounding box; unbounded answers keep recession data. Clipping needs a justified finite initial polytope.
- **Boolean and Arrangement APIs:** Polygon Boolean and arrangement APIs state their handling of multi-polygons, lower-dimensional contacts, touching or overlapping edges, ring orientation and fill rule, and they share one arrangement representation.
- **Reporting:** Reporting APIs state detection, counting and reporting costs separately.
- **Degenerate Inputs:** Degeneracy policies are row contracts, not operations: coincident and vertical segments (`012-segmentintersection.hpp`; `multiwayCrossing` waits in the backlog, SUP38), cocircular sites (`031-delaunay.hpp`), tangent sight lines (`039-visibilitygraph.hpp`) and simultaneous kinetic events (`040-kinetic_geometry.hpp`).

## Lite Forms

Every geometry Lite form (`03-cpp.md`, Lite Forms) takes points as `PLite<T>`: fields `x`, `y`, the vector operators `+`, `-`, `* k`, `/ k`, `==`, the lexicographic `<`, the members `dot` and `cross`, and its `debugView` hook.

`T` is a template parameter without a default: `int`, `lng`, `lll` or a floating type, chosen by the caller so that every sum and product of two coordinates fits it. The forms therefore do no widening to `lll`: a caller with `|coordinate| <= 10^9` and integral predicates passes `lll`, or `lng` where products of differences stay below `2^63`.

Each Lite file opens with the same `PLite` definition byte for byte, so forms pasted together keep one copy. A polygon is a `vector<PLite<T>>` ring without its closing vertex, as in the full rows; a 3D form defines its own `P3Lite<T>` the same way (decided by GE01 on 2026-12-20, the first geometry package with forms).

## Ownership Boundaries

| Folder | What It Owns | What Stays Here |
|---|---|---|
| Data Structures | `043-rangetree.hpp` (orthogonal count and report), `011-fenwick_tree_advanced.hpp`, `033-offline_rectangle_queries.hpp`, `021-lichao.hpp`, `022-convexhulltrick.hpp` and `024-interval_set.hpp` | the point-facing kd-tree, R-tree, quadtree and nearest-neighbour APIs, which reuse those engines without wrapping or duplicating them (`00-Guidelines/03-cpp.md`, One API per Operation); `029-point_set_queries.hpp`, which owns range-restricted closest pair and may reuse `028-spatial_index.hpp` |
| Graphs | combinatorial half-edge embeddings, faces and duals (`029-planar_graph.hpp`); the MST engines | the coordinates and events of subdivisions; `033-linearrangement.hpp`, which exports to the planar graph instead of duplicating face logic; `022-geometricmst.hpp`, which reuses the MST engines |
| Mathematics | floor sums and lattice-count kernels (`018-floorsum.hpp`, `055-floor_sum_polynomial.hpp`), real and complex root isolation (`029-polynomial_roots.hpp`), ternary and golden-section search (`002-search_algorithms.hpp`), Simplex and general LP (`028-simplex.hpp`), numerical integration (`017-numerical_methods.hpp`), sums of two squares (`034-quadratic_congruence.hpp`) and Gaussian integers (`057-quadratic_integer.hpp`) | rows 19, 23, 25, 42 and 44, which reuse them without duplicating them; `042-randomizedlp.hpp`, because Seidel's fixed-dimension LP is the feasibility engine of row 38 and backlog row 49; `044-algebraic_geometry.hpp`, for conic, arc and Bézier intersections only |
| Miscellaneous | generic DP engines | the angular event order that row 41 supplies to them |
| 08-Python | documented reductions: `011-geometry.py` (rows 01–04, 15), `041-geometry_float.py` (01, 02, 06, 08, 14), `044-exact_geometry.py` (12) and `055-geometry_advanced.py` (05, 07, 10, 11, 13, 15) | |

### Inside the Folder

- **Chan's Hull:** the output-sensitive hull is a named variant in row 41, not a requirement of `004-convexhull.hpp`.
- **Handed on by Rows 01–04:** adaptive and exact floating predicates are GE11's, simple-polygon validation and segment-intersection sweeps GE04's, higher-dimensional hulls GE12's, and general rational-lattice counts row 19's (`019-lattice_geometry.hpp`; 2026-12-21, from their evidence).

## Row Notes

- **`002-line_segment.hpp`:** `linearDistanceApprox<Rational<InfIntMini>>` is unavailable: `Rational<InfIntMini>::toLongDouble` does not compile because `InfIntMini` has no shift `<<` (`01-Core/11-rational.hpp`; follow-up on C06, from `/finish GE01`, 2026-11-12).
- **`003-polygon.hpp`:** `rasterizePolygon` and `rasterizePolygonNaive` return the closed region by default and the interior with `boundary = false`, since the plan's "interior lattice spans" left open whether boundary points count (decided without the user on 2026-12-20, keeping both, the option that keeps the most (`01-principles.md`, Scope Discipline); listed under Decided Alone in the reports of `/package GE01` and `/finish GE01`).
- **`009-triangle.hpp`:**
  - `TriangleApprox::altitudes` and `altitudeFeet` keep their own arithmetic instead of composing row 02's `signedLineDistanceApprox` and `projectLineApprox`: they divide by `hypot`, where those divide by `norm2`, which loses precision on subnormal squares (user decision 2026-11-27).
  - `Triangle2::altitudeFeet` keeps its own arithmetic too: it projects in `lll` with one gcd into a `RationalPoint2`, where row 08's `Affine2<>::projection(b, c).applyPoint(a)` gives the same values as `Rational<lll>` pairs through a dozen normalized rational operations.
  - `Triangle2::locate` keeps its own three orientations instead of calling row 03's bounded side: it is O(1) on the struct's fields with no vertex vector, returns an `int` -1/0/1 like `CircleApprox::locate`, and locates a degenerate triangle as its edges.
  - `TriangleApprox::circumcircleApprox` and `incircleApprox` are member wrappers over the row 06 operations (user decision 2026-11-14, `omissions.md`).
- **`013-segment_union.hpp`:** `coverageCount` is the 1D depth histogram (user decision 2026-10-18).
- **`014-minimumenclosingcircle.hpp`:** `verifyEnclosing` becomes the exact `EnclosingCircle::contains` (user decision 2026-10-18).
- **`015-convex_polygon_query.hpp`:**
  - `batchedLocate` is the merge for angle-sorted queries (user decision 2026-10-18).
  - It keeps its own copies of `half` and `angleLess`, which `geometry_detail::half` and `polarLess` now provide (follow-up on GE05, from `/finish GE01`, 2026-11-12).
- **`019-lattice_geometry.hpp`:** Both disk counts take a rational centre (user decision 2026-10-18).

## Testing

- **Independent Constructions:** Beside the `05-testing.md` oracles, check topology against independent constructions and check area and volume conservation.
- **Required Inputs:** Always include repeated, collinear and coplanar points, vertical and coincident segments, cocircular and cospherical sets, exact boundary contacts, holes, reversed orientation, huge coordinates and zero-area or zero-volume results.

## Legacy Obligations

- **Superseded by GE01 and GE02:** accounted for (bytes preserved, no active dependency): `OLD/Team Notebook/src/geometry/point.cpp`, `intersection.cpp`, `polyarea.cpp`, `getnearestpair.cpp`, and their counterparts in `OLD/Team Notebook/src/algs.cpp` and `algsbetter.cpp`. The historical names (`Point`, `PointD`, `sgn`, `polyArea`, `isIntscLinSeg`) are not compatibility APIs. Consumers of the old coefficient-form line intersection migrate to endpoint-defined `Linear2`.
- **Superseded by GE03/GE24/GE25:** accounted for (bytes preserved, no active dependency): `halfplane.cpp` (row 10; its `±2 * 10^9` box and `1e-9` predicates are not adopted) and `getminkowskisum.cpp` (row 11).
- **Superseded by GE05/GE27/GE44:** accounted for (bytes preserved, no active dependency): `getlensegunion.cpp` (row 13 `segmentUnionLength`) and `welzlmec.cpp` (row 14; its double predicates and clock seed are not adopted).
- **Pending:** These wait until their rows are implemented: `getintersectingsegs.cpp` (row 12) and `getmanhattammstedges.cpp` (row 21). The legacy epsilon predicates (`1e-9`) are not adopted; each successor states its own exact or approximate policy.
- **`lichaotree.cpp`:** It stands in the same directory and belongs to Data Structures `021-lichao.hpp`.
- **Correctness Claims:** No correctness claim in any legacy snippet is adopted.

## Left Out

### Inventory Audit (2026-09-27)

These catalog items of the [2026-09-27 audit](00-sources.md#read-2026-09-27-inventory-audit) stay out:

**Left Out:**

- **maspypy `definite_integral` and `modint_real`:** numerical integration is Mathematics `017-numerical_methods.hpp`, and modular reals are not geometry.
- **hitonanode `point2d_w_error` as a public type:** it is absorbed as the `IntervalPoint2` filter inside row 36 rather than a separate header.
- **cp-algorithms "Finding faces of a planar graph":** Graphs `029-planar_graph.hpp`.
- **CGAL Linear and Quadratic Programming Solver:** Mathematics `028-simplex.hpp`.
- **OI Wiki 随机增量法 as a separate header:** row 14 (Welzl) and row 31 (incremental Delaunay) cover it.
- **Lattice points on a circle boundary (sums of two squares):** Mathematics `034-quadratic_congruence.hpp` (`twoSquaresCount`, `twoSquaresAll`); row 19 has only the disk counts.

### GE01 (2026-10-07)

What the first sweep of the GE01 rows left out, one reason each.

**Left Out:**

- **`operator!=` (row 01):** synthesized from `==`.
- **Epsilon `sgn` and `eq` (row 01):** they contradict the exact-first policy, and row 36 owns robust predicates.
- **Rotation by an angle (row 01):** row 08.
- **Epsilon `sideOf` (row 02):** use `orient` or `signedLineDistanceApprox`.
- **Quickhull and Akl–Toussaint (row 04):** no better contest bound.

### GE23 (2026-10-07)

What the first sweep of row 09 (`009-triangle.hpp`) left out. The user confirmed it on 2026-11-27.

**Added:**

- **Altitude and median lengths and feet (row 09):** user decision 2026-11-27.

**Left Out:**

- **An approximate angle kind (row 09):** a right angle is not decidable from rounded coordinates; use the exact type (user decision 2026-11-27).
- **The Fermat point (row 09):** row 25 `fermatPoint` (user decision 2026-11-27).

### GE03, GE24, and GE25 (2026-10-10)

What the sweeps of rows 10, 11, 16, and 17 added and left out.

**Added:**

- **`polygonKernelLinear` (Lee–Preparata, `O(n)`; row 10):** beside `polygonKernel`, a different algorithm kept by user decision 2026-10-10.

**Left Out:**

- **Halfplanes from coefficients `A x + B y + C <= 0` (row 10):** integral endpoints need not exist inside the coordinate domain.
- **A bounding-box helper (row 10):** it is four `Halfplane` values, and unbounded results are exact here.
- **The kernel of a polygon with holes (row 10):** `halfplaneIntersection` of the edge halfplanes of all rings.
- **Exact sums of nonconvex polygons by convex decomposition (CGAL; row 11):** needs rows 18 and 30.
- **Optimal convex decomposition (row 11):** row 18.
- **Circle boundary length inside a polygon (row 16):** the sum of the returned arcs times `r`.
- **Polygon perimeter inside a disk and intersection point listing (row 16):** `006-circle` per edge.
- **Exact rational squared distance (row 17):** exceeds 128 bits.
- **Distance between hulls of point sets (row 17):** a `convexHull` composition; row 42 has the fixed-dimension `polytopeDistance`.

**Kept:**

- **`polygonsIntersect` and `polygonDistanceApprox` (row 17):** they stay `O(n * m)`, decided 2026-10-10 (no recorded decider). Row 12 owns the optimal intersection sweep, and the structures for the optimal distance wait in the backlog; the handoff is in [017-polygon_distance.md](017-polygon_distance.md#limits-and-handoffs).

### GE05, GE27, and GE44 (2026-10-18)

Five `@researcher` passes, one per row; sources are in [00-sources.md](00-sources.md#fetched-2026-10-18-ge05ge27ge44-completeness-sweep). The user settled the duplicate questions, recorded in `duplicates.md` (Keeps).

**Left Out:**

- **Incremental insertion (row 14):** `O(n)` worst case per point.
- **Extreme-point seeding (row 14):** Smolik–Skala; measured in round 3.
- **Circumscribing k-gons beyond row 59, largest inscribed homothets and axis rectangles (row 15):** no contest catalog.
- **The generic convex-region lattice count and the lattice hull under a line (row 19):** Mathematics row 55 owns the engines (`convexFloorSum`, `floorSumPolynomial`; `convexLatticeHull` and `latticeHullUnderLine` joined it in the 2026-12-20 omission sweep).
- **Approximation schemes (row 54):** papers only.
- **Unit-disk components (row 54):** row 22 `euclideanBottleneck`.
- **Hop distances (row 54):** Esoteric, not filed.

**Kept:**

- **`segmentUnionLength`, `orthogonalIntersectionCount`, `latticeUnderLine`, `latticeInHalfplanePolygon`, `convexIntersection`, `cut` and `maxPointsInDisk`:** they stay (user decision 2026-10-18).

### GE05, GE27, and GE44 Re-audit (2026-10-19)

The user requested this audit after the first verification; the decisions are recorded in `duplicates.md` (Keeps).

**Added:**

- **`maxPointsInDisk`:** its domain widened to `r2 <= 4 * 10^18`.
- **Rational lattice counts:** their domain widened to `V * D <= 4 * 10^18` (primitive directions, a floored line constant, 256-bit products and Mathematics row 18 `floorSumWide`).

**Kept:**

- **`maxAreaInscribedKgonSmawk` and `maxPerimeterInscribedKgonSmawkApprox`:** beside the divide-and-conquer k-gons (a different algorithm, kept although the plain versions are faster at the measured sizes).
- **`rectangleUnionBoundaryGuting`:** beside the sweep.

### GE05, GE27, and GE44 Round 3 (2026-10-19)

A user-requested audit compared every operation of rows 13, 14, 15, 19 and 54 (and Mathematics `floorSumWide`) with the best known algorithms for bound, exactness, accepted inputs, memory and test gaps; sources are in [00-sources.md](00-sources.md#fetched-2026-10-19-ge05ge27ge44-round-3-audit-sources). Proven lower bounds, and randomized expected bounds kept beside their deterministic variants, stay by design.

**Added:**

- **`056-circle_placement.hpp` (GE46), `057-enclosing_shapes.hpp` (GE47), `058-rectangle_depth.hpp` (GE48) and `059-kgon_klink.hpp` (GE49):** filed as Esoteric rows, for bounds impractical now and scope items the user asked to track.
- **`060-wordram_geometry.hpp` (GE50):** filed as an Esoteric row; the user filed the word-RAM bounds (Chan–Pătraşcu) although they are expected to be slower at contest sizes.
- **A deterministic grid with sorted cells (row 54):** it joins as a variant of `GridHash` (decided by the user).

**Left Out:**

- **Wider rational lattice domains:** they are not widened again (decided by the user).

### Omission Sweep (2026-11-08)

The 2026-11-08 sweep left out exact duplicates, second implementations and items another row owns (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions). Each item names where the candidate is implemented instead.

**Left Out:**

- **`minimumEnclosingParallelogram` (CGAL):** row 07 `minimumAreaParallelogramApprox` already computes it by Rote's linear algorithm with exact selection, so row 57 dropped its planned copy too.
- **`yaoGraph` and `thetaGraph` in row 22 (CGAL, a reference):** they wait in the backlog under row 63 `geometric_spanners` (SUP38).
- **`gaussCircleCountHull (convex hull)` in row 19:** found in the library with no catalog source; Mathematics row 55 owns it, and row 19 keeps `latticeInDiskHull`.

### SUP26 Re-review (2026-11-10)

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation), its legacy guard and the user decisions of 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). It returned operations to rows 01, 02, 04, 05, 08, 09, 11, 12, 13, 17, 25, 28, 30, 33 and 45 and added Esoteric rows 68–76; the omissions still listed in this file stand ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).

**Added:**

- **CGAL Spatial Sorting, Polygon Repair, Snap Rounding and 2D mesh refinement:** rows 28, 30, 33 and 45; rows 68–75 take the other families of its packages.
- **Interval Skip List (CGAL):** Data Structures row 68 `contains`.
- **maspypy `minimum_three_distance_sum`:** the sum at `fermatPoint` (row 25).
- **The incremental anchored rectangle union:** row 13, since no Data Structures row owned it.
- **Common tangents of two convex polygons:** row 17, since row 53 lists only `DynamicHull::bridge`.

**Left Out:**

- **The legacy names `circumcircle` and `incircle`:** the GE23 prune removed them, and they do not return.

### GE01 Re-audit (2026-11-11)

Four `@researcher` passes, one per GE01 row; sources are in [00-sources.md](00-sources.md#fetched-2026-11-11-ge01-re-audit).

**Added:**

- **`Angle` fields `v`, `t` and members `half`, `t90`, `t180`, `t360` (row 01):** KACTL.
- **`argumentSort` (row 01):** Library Checker order, a composition of `polarLess`.
- **`scalarProjectionApprox` (row 01):** cp-algorithms `proj`.
- **`normalApprox` (row 01):** in 2D and 3D forms.
- **`rotateCW`, and stream `<<` and `>>` for `Point2` and `Point3` (row 01):** KACTL, maspypy (user decision 2026-11-12).
- **`argumentSortApprox` (row 01):** any `T`, floating included, so wider than `argumentSort` (user decision 2026-11-12).
- **`lineIntersectionApprox` (row 02):** any `Point2<T>`, floating included, so wider than `intersect`.
- **`linearDistance2` and `linearDistanceApprox` (row 02):** exact squared distance of every point, segment, ray and line pair as Core `Rational<lll>` (user decision 2026-11-11), and its approximate form.
- **`lineFromEquation` (row 02):** false when fewer than two lattice points fit (user decision 2026-11-12).
- **`makeCCW` (row 03):** user decision 2026-11-12.
- **`lowerHullSorted` and `upperHullSorted` (row 04):** maspypy `convex_hull.hpp` sorted mode; they reuse the caller's sort like `convexHullSorted`, under the presorted rule of `omissions.md` (a 2026-11-11 review finding).
- **`lowerHullIndices` and `upperHullIndices` (row 04):** index forms beside `convexHullIndices` (user decision 2026-11-12).

**Left Out:**

- **`keep_collinear` for `convexHullMelkman` (row 04):** added by user decision 2026-11-12 and dropped by user decision 2026-11-22; GE01 removed it on 2026-12-20.
- **KACTL's untracked `Angle - Angle` (row 01):** it is `Angle(a.v - b.v, a.t)`; here `operator-` moves by a vector and tracks turns like `+` (user decision 2026-11-12).
- **OI Wiki ray casting and angle-sum winding (row 03):** same bound, narrower or inexact; `polygonWinding` covers them.
- **The OI Wiki bounding-box prefilter for segment tests:** the same exact test.
- **Bykat:** Quickhull's divide and conquer, no better bound.
- **CGAL's partial Jarvis march between two extreme points:** a form of `convexHullJarvis` (user decision 2026-11-12).

**Kept:**

- **`segmentDistanceApprox` (row 02):** beside `linearDistanceApprox` (long double from exact topology, without `Rational` normalization; a constant-factor variant, ruling 4 of `duplicates.md`).

### GE02 Re-audit (2026-11-14)

Four `@researcher` passes, one per GE02 row; sources are in [00-sources.md](00-sources.md#fetched-2026-11-14-ge02-re-audit). Rows 05 and 06 had no missing operation.

**Added:**

- **`ConvexCalipers::expectedBoxAreaApprox` (row 07):** OI Wiki's calipers exercise CF 1578F. It is a one-problem algorithm with its own `atan2` event sweep over the struct's hull, kept as a `ConvexCalipers` member in Basic row 07 rather than an Esoteric header (user decision 2026-11-14).
- **The `Affine2` coefficients and exact factories (row 08):** `translation`, `scaling`, `rotation` (rational cosine and sine), `projection`, `reflection` and `similarity` (CGAL `Aff_transformation_2`; the exact counterparts of the `Affine2Approx` factories).
- **`applyLinear`, `applyLine` and `operator==` on both maps (row 08):** the first maps segments, rays and lines as two points, the second the equation `A x + B y = K` (user decisions 2026-11-27).
- **`Affine2Approx::applyDirection` (row 08):** the unit image direction (user decisions 2026-11-27).
- **`isTranslation`, `isScaling`, `isRotation`, `isProjection`, `isReflection` and `isSimilarity` on `Affine2` (row 08):** exact factory-membership predicates (CGAL `Aff_transformation_2`'s `is_*`, decided from the coefficients instead of a stored tag; user decisions 2026-11-27).
- **`closestPairSimple` (row 05):** KACTL's ordered-set sweep beside `closestPair`, a lighter form with the full contract of the operation it shadows. It is not half the lines with dependencies counted (grab: 130 of 148), so it is a Priority exception (user decision 2026-11-27, recorded in `omissions.md`).
- **`minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` (row 07):** Freeman–Shapira's quadratic rectangles beside the calipers' rectangles, lighter forms with the full contract of the operations they shadow. They are not half the lines either (grab: 147 of 162), so they are a Priority exception (user decision 2026-11-27, recorded in `omissions.md`).
- **maspypy's random-incremental grid (`closest_pair`; Khuller–Matias; row 05):** `closestPairApprox`'s fast path, falling back to the divide and conquer on repeated points or a scale the cells cannot resolve. It runs from 1,024 points, the measured crossover ([005-closestpair.md](005-closestpair.md#benchmarks); user decision 2026-11-27 to try it).
- **`closestPairNaive`, `closestPair3Naive`, `minimumPerimeterTriangleApproxNaive` (row 05) and `farthestPairNaive` (row 07):** all-pairs scans, a Priority exception (user decision 2026-11-14, recorded in `omissions.md`). Each is a short scan beside the divide and conquer or the hull and calipers it shadows, with the same domain, result and tie rule (row 12's `reportIntersectionsNaive` is the precedent).

**Left Out:**

- **Predicates on `Affine2Approx` (row 08):** rounding breaks the coefficient identities (the computed cosine and sine of `rotation(0.5)` do not square-sum to 1), and the folder admits tolerances only on membership queries of row 06.
- **suisen's floating divide and conquer (row 05):** dominated, a second implementation of `closestPairApprox` with the same bound and domain (Priority; user decision 2026-11-27).
- **The ternary-search diameter (row 07):** dominated (Priority; user decision 2026-11-27): `O(n log n)` and also incorrect, since the distances from a hull vertex can have several peaks. On the CCW hull (-44,-15) (-24,-22) (47,-46) (48,2) (32,47) the vertex-0 distances 449, 9242, 8753, 9620 send it to 9242, below the diameter 9620; the GE02 review found 3 failures in 5,732 random hulls.
- **Nyaan's `acos` circle intersection (row 06):** dominated, a second implementation of `circleIntersectionApprox` with a narrower domain (Priority; user decision 2026-11-27). It divides by the first radius, so a zero-radius circle on the other boundary gives NaN points, and it always returns two points with no count.
- **CGAL's rational rotation that approximates a direction to a given error:** no contest use.
- **`fromPolarApprox` (OI Wiki 坐标系):** handed to row 01, beside `argApprox` and `normApprox` (follow-up on GE01).
- **The onion and spiral triangulations, quadrangulation and wedge placement of the Wikipedia calipers list:** handed to backlog row 77, `077-calipers_triangulations.hpp` (user decision 2026-11-27).
- **Art gallery guarding:** row 18 alone (`artGalleryGuards`); row 77 and its package GE68 were retired (user decision 2026-12-15).
- **The thinnest-strip and shortest transversals:** in the backlog; the shortest one on a line is Miscellaneous row 009 `shortestIntervalTransversal`.

### GE23 Re-audit (2026-11-15)

The user decided these items for row 09 (user decisions 2026-11-15).

**Added:**

- **`Triangle2::circumcenter` and `circumradius2` (CGAL):** exact, while row 14's `EnclosingCircle` is exact only for its own support.
- **`orthocenter`:** exact `A + B + C - 2O`.

**Left Out:**

- **`Triangle2::circumcircleLocate` (CGAL `side_of_bounded_circle`):** row 36 owns `sideOfOrientedCircle`, and its determinant exceeds `lll` at the coordinate bound.
- **CGAL `Triangle_2` `opposite`, `is_degenerate`, `vertex` and `operator==` up to rotation:** trivial forms of existing members.
- **CGAL `Triangle_2` `bbox`:** row 28.
- **An approximate `locate`:** a boundary is not decidable from rounded coordinates.
- **The 3D circumcenter and squared radius:** row 26 provides them as `circumsphere3` (user decision 2026-11-22).

### Omission Sweep (2026-11-27)

Left out from the candidates of the 2026-11-27 catalog survey (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`; user decisions in `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): second implementations and slower algorithms that Priority does not admit.

**Left Out:**

- **M-tree (WIKI, a reference):** a paged dynamic metric index, a candidate only a reference shows; row 28 `CoverTree`, which it would have matched, waits in the backlog since SUP38.

### Omission Sweep (2026-11-28)

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)).

**Left Out:**

- **BAR trees (MEHTASAHNI, a reference):** a second implementation of `BbdTree` approximate queries with the same bounds (One API per Operation); `BbdTree` waits in the backlog since SUP38.
- **Lin–Canny closest features and the Voronoi-based marching algorithm (MEHTASAHNI):** second implementations of row 42 `polytopeDistance` and row 17 `convexSeparated` with no better bound (One API per Operation).
- **Virtual quadtrees and the translation-invariant data structure (MEHTASAHNI):** other encodings of the binary images `RegionQuadtree` handles, with the same operations (One API per Operation).
- **Separating chains and fractional cascading for point location (MEHTASAHNI):** a second implementation of row 34's `O(log n)` point location (`SlabLocator`, `TrapezoidalMap`, `KirkpatrickLocator`) with no better bound (One API per Operation).
- **Triangulation by monotone mountains (OROURKE):** the same `O(n log n)` bound and result as row 18's `monotonePartition` plus `triangulateMonotone`, and no Priority criterion applies (One API per Operation).
- **Preparata–Hong divide-and-conquer convex hull (OROURKE):** the same `O(n log n)` bound and output as `convexHull`, like Quickhull, Akl–Toussaint and Bykat, which GE01 (2026-10-07) and GE01 Re-audit (2026-11-11) above reject (One API per Operation; Priority).
- **Local-search k-median and metric facility location (EOA, a reference):** in the backlog with `facilityLocationGreedy` and `kMedianLocalSearch` (SUP38), where a candidate only references show waits.

### GE01 Re-audit (2026-12-20)

Four `@researcher` passes, one per GE01 row; sources are in [00-sources.md](00-sources.md#fetched-2026-12-20-ge01-re-audit).

**Added:**

- **`conj`, `cmul` and `cdivApprox` (row 01):** ECN, BENQ: complex product and quotient of points.
- **`degToRad` and `radToDeg` (row 01):** EI1333, SHOHAG.
- **`primitiveDirection` (row 01):** ECN `int_unit`, the sign kept; `canonicalDirection` now flips it.
- **`polarLessFrom` and `angleBetween` (row 01):** ECN `angle_less_from`, `angle_between`.
- **`sameDirection` and `isReflex` (row 01):** ECN.
- **`parallel` for 2D and 3D vectors (row 01):** BENQ `isMult`, MASPYPY `is_parallel`.
- **`withLengthApprox` (row 01):** SHOHAG `truncate`.
- **`yxLess` (row 01):** TOURIST, NEAL.
- **`argumentSortAround` (row 01):** SHOHAG `polar_sort(v, o)`.
- **`fromPolarApprox` (row 01):** from the plan (follow-up of GE02).
- **`AngleRange` (row 01):** from the plan (UFMG, open arcs as its `angle_range`). `AngleRangeApprox`, UFMG's form on real angles, followed after the review of 2026-12-21.
- **`closestPointOnSegmentApprox`, `perpendicularLineApprox`, `shiftLineApprox`, `pointAlongApprox`, `lineEquationApprox` and `lineFromEquationApprox` (row 02):** SHOHAG, TRUNG, INDY.
- **`lineFromSlopeApprox` (row 02):** TRUNG.
- **`segmentsCross` (row 02):** BENQ `strictIsect`, INDY `isCrossIntersect`.
- **`bresenhamLine` (row 02):** NTNU, from the plan.
- **`ddaLineApprox` (row 02):** NTNU's DDA, a slower algorithm kept as wider: real endpoints (`01-principles.md`, Priority).
- **`rasterizePolygon` (row 03):** NTNU scanline fill, from the plan, with a rings form.
- **`rasterizePolygonNaive` (row 03):** NTNU 試誤法, a slower algorithm kept as lighter: fewer dependencies, rows 01 and 03 against rows 01 to 03 and Mathematics row 001.
- **`convexHullApprox` (row 04):** for floating coordinates (LUOGU P2742, UVA 10652; user decision 2026-12-20, the exception under Numeric Policy).

**Left Out:**

- **ECN `rotate(u)`:** an alias, not an operation (another name or form of an operation the row has), as are the next five: it is `cmul`.
- **ECN `unrotate(u)`:** `cmul(conj(u), a)`.
- **hitonanode's `inv`:** `cdivApprox({1, 0}, a)`.
- **ECN `angle_less_upto`:** the half-open `(base, base + 2 pi]` form of `polarLessFrom`.
- **BENQ 3D `op`:** `sameDirection(a, -b)`.
- **Hull area and hull perimeter (UVA 11096, KATTIS robotprotection, CP4):** aggregates of `convexHull` (`09-sources.md`, Scope Matching, Instances count).
- **Per-x interpolation without connectivity (NTNU), and flood-fill and convex-only scanline fills (NTNU):** dominated.
- **Kirkpatrick–Seidel:** dominated, the same bound as row 41 `chanHull`.
- **The star-shaped and monotone-polygon Graham variants:** dominated; `convexHullMelkman` covers them.
- **The incremental hull for static input:** dominated; row 20 is the online form.
- **The cubic brute-force hull:** dominated.
- **L1 and L-infinity point distances:** follow-up to row 21 (GE09, NEAL).
- **Cylindrical coordinates:** follow-up to row 27 (GE18, OI 坐标系).
- **The angular range count of ATCODER ABC442 E:** follow-up to row 29 (GE32).
- **`segmentInPolygon`, now asked by ITMOTB and JHUI:** follow-up to row 30's backlog line (GE06).
- **Diagonal splits into region cycles:** follow-up to row 18 (GE26, TRUNG, TOOMER).
- **The longest segment inside a polygon, simple polygonization of a point set, the smallest regular polygon through three points, the largest polygon from side lengths, the star polygon area and the Bentley–Faust–Preparata approximate hull:** follow-up to row 80 (GE71).
- **Xiaolin Wu antialiased lines:** backlog, an unconfirmed lead (NTNU links them without code).
- **Listing every grid cell a segment crosses:** backlog, an unconfirmed lead (no contest source found).
- **Voxel DDA traversal:** backlog, an unconfirmed lead (NTNU ray marching, rows 26 or 28).
- **The relative convex hull:** backlog, an unconfirmed lead (NTNU Geodesic heading only).

### Omission Sweep (2026-12-22)

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 041, 083, 088, each named in its owning package's plan note or follow-up.

### Omission Sweep (2026-12-25)

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 001, 003, 008, 009, 013, 015, 017, 020, 023, 025, 026, 028, 029, 031, 033, 034, 042, 045, 065, 080, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 26 candidates or leads went to the backlog.

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 03-Geometry, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 507 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
