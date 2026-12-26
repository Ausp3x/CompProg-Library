# 03 Geometry — Notes

Evidence is one document per header: [001-point.md](001-point.md), [002-line_segment.md](002-line_segment.md), [003-polygon.md](003-polygon.md), [004-convexhull.md](004-convexhull.md), [005-closestpair.md](005-closestpair.md), [006-circle.md](006-circle.md), [007-rotatingcalipers.md](007-rotatingcalipers.md), [008-coordinate_transform.md](008-coordinate_transform.md), [009-triangle.md](009-triangle.md), [010-halfplaneintersection.md](010-halfplaneintersection.md), [011-minkowskisum.md](011-minkowskisum.md), [013-segment_union.md](013-segment_union.md), [014-minimumenclosingcircle.md](014-minimumenclosingcircle.md), [015-convex_polygon_query.md](015-convex_polygon_query.md), [016-circle_polygon.md](016-circle_polygon.md), [017-polygon_distance.md](017-polygon_distance.md), [019-lattice_geometry.md](019-lattice_geometry.md) and [054-fixed_radius_queries.md](054-fixed_radius_queries.md).

## Numeric Policy

- Integer predicates are exact on stated coordinate bounds. Integral dot products, determinants, squared distances and coordinate differences inside predicates widen to `lll` before any arithmetic; every intermediate must fit `lll`, and vector arithmetic must fit the stored `T`. Check the degree of every intermediate before choosing `lll` or arbitrary precision. `|coordinate| <= 10^9` is the shared sufficient domain for rows 01–09.
- Division-based constructions return either an exact rational (`RationalPoint2`: gcd-normalized, `d > 0`, no rational ordering) or a separately named `Approx` result in `long double`. A predicate never multiplies two rationals.
- Floating arithmetic (floating `T`, and every API ending in `Approx`, which returns `long double`) uses ordinary rounding with computed signs and comparisons. There is no hidden epsilon, no certified error bound and no adaptive precision, so near cancellation the topology can differ from exact real arithmetic. Inputs, intermediates and results must be finite, and nonzero divisors and geometric distinctions must survive rounding.
- Only membership queries accept an explicit absolute length tolerance `>= 0`: row 06's `locate`, `onBoundary` and `contains`, each defaulting to zero. Sorting and map order never use epsilon equality; `polarLess` and the hulls are integral-only because floating rounding breaks a comparator's strict weak ordering, except `convexHullApprox`, whose sort is exact and whose rounded orientation signs may keep or drop a nearly collinear point (user decision 2026-12-20). In rows 01–08 an approximate construction returns a line as two points (`array<dpoint, 2>`) whose left side is the positive side.
- Exact predicate signs do not make approximate intersections exact; the two guarantees stay separate. Adaptive and filtered floating predicates belong to `036-exact_predicates.hpp`, which any tier may depend on.

### Rows 01–04 (GE01)

- `Point2<T>` and `Point3<T>` accept signed integral and floating `T`. `|x| <= 10^9` is sufficient for every operation, including the cubic `tetraVolume6`, the degree-3 intersection numerators (`<= 24 * 10^27`) and the polygon first moments (terms `<= 4 * 10^27`, summable over `INT_MAX` vertices).
- Exact line topology, `canonicalLine` and the lattice counts require integral coordinates with `|x| <= 10^9` and assert this bound. Point primitives, hulls and the other integral polygon routines also accept wider coordinates as long as every intermediate fits `lll`.

### Rows 05–08 (GE02)

The exact APIs are `closestPair`, `closestPairSimple`, `closestPairRandomized`, `closestPairNaive`, `closestPair3`, `closestPair3Naive`, `circleRelation`, `Affine2` (over its field `R`), every support or optimum choice of `ConvexCalipers`, `farthestPair` and `farthestPairNaive`, all on signed integral coordinates. Every other API is an `Approx` API under the policy above.

## Lite Forms

Every geometry Lite form (`03-cpp.md`, Lite Forms) takes points as `PLite<T>`: fields `x`, `y`, the vector operators `+`, `-`, `* k`, `/ k`, `==`, the lexicographic `<`, the members `dot` and `cross`, and its `debugView` hook. `T` is a template parameter without a default: `int`, `lng`, `lll` or a floating type, chosen by the caller so that every sum and product of two coordinates fits it. The forms therefore do no widening to `lll`: a caller with `|coordinate| <= 10^9` and integral predicates passes `lll`, or `lng` where products of differences stay below `2^63`. Each Lite file opens with the same `PLite` definition byte for byte, so forms pasted together keep one copy. A polygon is a `vector<PLite<T>>` ring without its closing vertex, as in the full rows; a 3D form defines its own `P3Lite<T>` the same way (decided by GE01 on 2026-12-20, the first geometry package with forms).

## Topology and Domains

- Intersection and feasibility results distinguish empty, point, segment/ray/line/plane overlap, coincident and unbounded states. Endpoints are closed; `a == b` is a singleton for every linear kind; a zero direction is parallel to everything; two singletons are always collinear.
- Polygon rings have no repeated closing vertex and `n <= INT_MAX`. Area, moments and winding apply algebraically to any closed walk; their geometric meaning needs a simple polygon. Convexity assumes simplicity, and Pick's theorem needs nonzero area. A polygon with holes is `{outer CCW, holes CW}` with simple, disjoint, non-touching rings. `012-segmentintersection.hpp` owns simplicity validation, not `003-polygon.hpp`.
- Hull output starts at the lexicographic minimum, proceeds CCW and never repeats its start; duplicates are removed; `keep_collinear` retains every distinct boundary point; `convexHullIndices` names the first input occurrence of each hull point. Calipers require a strictly convex CCW hull (`convexHull(..., false)`), accept empty, singleton and segment inputs, and return original indices with lexicographically smallest ties.
- Circles are boundaries and disks are filled sets. Zero radius denotes a point. Intersection counts use `-1` for infinitely many; in a fixed-size result array only the prefix `[0, count)` is meaningful.
- Halfplane and halfspace APIs never disguise unbounded feasibility with an arbitrary bounding box; unbounded answers keep recession data. Clipping needs a justified finite initial polytope.
- Polygon Boolean and arrangement APIs state their handling of multi-polygons, lower-dimensional contacts, touching or overlapping edges, ring orientation and fill rule, and they share one arrangement representation.
- Reporting APIs state detection, counting and reporting costs separately.
- Degeneracy policies are row contracts, not operations: coincident and vertical segments (`012-segmentintersection.hpp`; `multiwayCrossing` waits in the backlog, SUP38), cocircular sites (`031-delaunay.hpp`), tangent sight lines (`039-visibilitygraph.hpp`) and simultaneous kinetic events (`040-kinetic_geometry.hpp`).

## Ownership Boundaries

- Data Structures owns `043-rangetree.hpp` (orthogonal count and report), `011-fenwick_tree_advanced.hpp`, `033-offline_rectangle_queries.hpp`, `021-lichao.hpp`, `022-convexhulltrick.hpp` and `024-interval_set.hpp`. Geometry owns the point-facing kd-tree, R-tree, quadtree and nearest-neighbour APIs and reuses those engines without wrapping or duplicating them (`00-Guidelines/03-cpp.md`, One API per Operation). `029-point_set_queries.hpp` owns range-restricted closest pair and may reuse `028-spatial_index.hpp`.
- Graphs `029-planar_graph.hpp` owns combinatorial half-edge embeddings, faces and duals. Geometry subdivisions own coordinates and events, and `033-linearrangement.hpp` exports to the planar graph instead of duplicating face logic. `022-geometricmst.hpp` reuses the Graphs MST engines; generic DP engines stay in Miscellaneous even when row 41 supplies an angular event order.
- Mathematics owns floor sums and lattice-count kernels (`018-floorsum.hpp`, `055-floor_sum_polynomial.hpp`), real and complex root isolation (`029-polynomial_roots.hpp`), ternary and golden-section search (`002-search_algorithms.hpp`), Simplex LP (`028-simplex.hpp`), numerical integration (`017-numerical_methods.hpp`), sums of two squares (`034-quadratic_congruence.hpp`) and Gaussian integers (`057-quadratic_integer.hpp`). Rows 19, 23, 25, 42 and 44 reuse them without duplicating them.
- `042-randomizedlp.hpp` stays in Geometry because Seidel's fixed-dimension LP is the feasibility engine of row 38 and backlog row 49; general LP is Mathematics `028-simplex.hpp`.
- `044-algebraic_geometry.hpp` stays in Geometry for conic, arc and Bézier intersections only; polynomial root isolation itself is Mathematics.
- Chan's output-sensitive hull is a named variant in row 41, not a requirement of `004-convexhull.hpp`.
- Rows 01–04 hand on within Geometry (2026-12-21, from their evidence): adaptive and exact floating predicates are GE11's, simple-polygon validation and segment-intersection sweeps GE04's, higher-dimensional hulls GE12's, and general rational-lattice counts row 19's (`019-lattice_geometry.hpp`).
- Python mirrors are documented reductions: `08-Python/011-geometry.py` (rows 01–04, 15), `041-geometry_float.py` (01, 02, 06, 08, 14), `044-exact_geometry.py` (12) and `055-geometry_advanced.py` (05, 07, 10, 11, 13, 15).

## Legacy Obligations

- Superseded and accounted for by GE01 and GE02 (bytes preserved, no active dependency): `OLD/Team Notebook/src/geometry/point.cpp`, `intersection.cpp`, `polyarea.cpp`, `getnearestpair.cpp`, and their counterparts in `OLD/Team Notebook/src/algs.cpp` and `algsbetter.cpp`. The historical names (`Point`, `PointD`, `sgn`, `polyArea`, `isIntscLinSeg`) are not compatibility APIs. Consumers of the old coefficient-form line intersection migrate to endpoint-defined `Linear2`.
- Superseded and accounted for by GE03/GE24/GE25 (bytes preserved, no active dependency): `halfplane.cpp` (row 10; its `±2 * 10^9` box and `1e-9` predicates are not adopted) and `getminkowskisum.cpp` (row 11).
- Superseded and accounted for by GE05/GE27/GE44 (bytes preserved, no active dependency): `getlensegunion.cpp` (row 13 `segmentUnionLength`) and `welzlmec.cpp` (row 14; its double predicates and clock seed are not adopted).
- Pending until their rows are implemented: `getintersectingsegs.cpp` (row 12) and `getmanhattammstedges.cpp` (row 21). The legacy epsilon predicates (`1e-9`) are not adopted; each successor states its own exact or approximate policy.
- `lichaotree.cpp` in the same directory belongs to Data Structures `021-lichao.hpp`.
- No correctness claim in any legacy snippet is adopted.

## 2026-09-27 Audit: Not Adopted

These catalog items of the [2026-09-27 audit](00-sources.md#read-2026-09-27-inventory-audit) stay out:

- maspypy `definite_integral` and `modint_real`: numerical integration is Mathematics `017-numerical_methods.hpp`, and modular reals are not geometry.
- hitonanode `point2d_w_error` as a public type: it is absorbed as the `IntervalPoint2` filter inside row 36 rather than a separate header.
- cp-algorithms "Finding faces of a planar graph": Graphs `029-planar_graph.hpp`.
- CGAL Linear and Quadratic Programming Solver: Mathematics `028-simplex.hpp`.
- OI Wiki 随机增量法 as a separate header: row 14 (Welzl) and row 31 (incremental Delaunay) cover it.
- Lattice points on a circle boundary (sums of two squares): Mathematics `034-quadratic_congruence.hpp` (`twoSquaresCount`, `twoSquaresAll`); row 19 has only the disk counts.

## GE01 Completeness Decisions (2026-10-07)

- Not adopted for `001-point.hpp`: `operator!=` (synthesized from `==`); epsilon `sgn` and `eq` (they contradict the exact-first policy, and row 36 owns robust predicates); rotation by an angle (row 08).
- Not adopted for `002-line_segment.hpp`: epsilon `sideOf` (use `orient` or `signedLineDistanceApprox`).
- Not adopted for `004-convexhull.hpp`: Quickhull and Akl–Toussaint (no better contest bound).

## GE23 Completeness Decisions (2026-10-07)

- Not adopted for `009-triangle.hpp` (confirmed by user decision 2026-11-27): an approximate angle kind (a right angle is not decidable from rounded coordinates; use the exact type) and the Fermat point (row 25 `fermatPoint`).
- Altitude and median lengths and feet joined row 09 (user decision 2026-11-27).
- `TriangleApprox::altitudes` and `altitudeFeet` keep their own arithmetic instead of composing row 02's `signedLineDistanceApprox` and `projectLineApprox`: they divide by `hypot`, where those divide by `norm2`, which loses precision on subnormal squares (user decision 2026-11-27).
- `Triangle2::altitudeFeet` keeps its own arithmetic too: it projects in `lll` with one gcd into a `RationalPoint2`, where row 08's `Affine2<>::projection(b, c).applyPoint(a)` gives the same values as `Rational<lll>` pairs through a dozen normalized rational operations.

The GE23 re-audit (2026-11-15, user decisions 2026-11-15) added `Triangle2::circumcenter` and `circumradius2` (CGAL; exact, while row 14's `EnclosingCircle` is exact only for its own support) and `orthocenter` (exact `A + B + C - 2O`) to row 09. It did not adopt:

- `Triangle2::circumcircleLocate` (CGAL `side_of_bounded_circle`): row 36 owns `sideOfOrientedCircle`, and its determinant exceeds `lll` at the coordinate bound;
- CGAL `Triangle_2` `opposite`, `is_degenerate`, `vertex` and `operator==` up to rotation (trivial forms of existing members), and `bbox` (row 28);
- an approximate `locate` (a boundary is not decidable from rounded coordinates);
- the 3D circumcenter and squared radius, which row 26 provides as `circumsphere3` (user decision 2026-11-22).

`Triangle2::locate` keeps its own three orientations instead of calling row 03's bounded side: it is O(1) on the struct's fields with no vertex vector, returns an `int` -1/0/1 like `CircleApprox::locate`, and locates a degenerate triangle as its edges.

## GE03/GE24/GE25 Completeness Decisions (2026-10-10)

- **Added to `010-halfplaneintersection.hpp`:** `polygonKernelLinear` (Lee–Preparata, `O(n)`) beside `polygonKernel`, a different algorithm kept by user decision 2026-10-10.
- **Not Adopted for `010-halfplaneintersection.hpp`:**
  - halfplanes from coefficients `A x + B y + C <= 0` (integral endpoints need not exist inside the coordinate domain);
  - a bounding-box helper (it is four `Halfplane` values, and unbounded results are exact here).
- **Not Adopted for `011-minkowskisum.hpp`:** exact sums of nonconvex polygons by convex decomposition (CGAL; needs rows 18 and 30) and optimal convex decomposition (row 18).
- **Not Adopted for `016-circle_polygon.hpp`:**
  - circle boundary length inside a polygon (the sum of the returned arcs times `r`);
  - polygon perimeter inside a disk and intersection point listing (`006-circle` per edge).
- **Not Adopted for `017-polygon_distance.hpp`:**
  - exact rational squared distance (exceeds 128 bits);
  - distance between hulls of point sets (a `convexHull` composition; row 42 has the fixed-dimension `polytopeDistance`).
- **General Functions:** `polygonsIntersect` and `polygonDistanceApprox` stay `O(n * m)`, decided 2026-10-10 (no recorded decider). Rows 12, 45 and 46 own the optimal sweeps; the handoff is in [017-polygon_distance.md](017-polygon_distance.md#limits-and-handoffs).

## GE05/GE27/GE44 Completeness Decisions (2026-10-18)

Five `@researcher` passes, one per row; sources are in [00-sources.md](00-sources.md#fetched-2026-10-18-ge05ge27ge44-completeness-sweep). The user settled the duplicate questions, recorded in `duplicates.md` (Keeps).

- **Decided by the User (2026-10-18):**
  - `coverageCount` is the 1D depth histogram;
  - `batchedLocate` is the merge for angle-sorted queries;
  - both disk counts take a rational centre;
  - `verifyEnclosing` becomes the exact `EnclosingCircle::contains`;
  - `segmentUnionLength`, `orthogonalIntersectionCount`, `latticeUnderLine`, `latticeInHalfplanePolygon`, `convexIntersection`, `cut` and `maxPointsInDisk` stay.
- **Not Adopted for `014-minimumenclosingcircle.hpp`:**
  - incremental insertion (`O(n)` worst case per point);
  - extreme-point seeding (Smolik–Skala; measured in round 3).
- **Not Adopted for `015-convex_polygon_query.hpp`:** circumscribing k-gons beyond row 59, largest inscribed homothets and axis rectangles (no contest catalog).
- **Not Adopted for `019-lattice_geometry.hpp`:** the generic convex-region lattice count and the lattice hull under a line. Mathematics row 55 owns the engines (`convexFloorSum`, `floorSumPolynomial`; `convexLatticeHull` and `latticeHullUnderLine` joined it in the 2026-12-20 omission sweep).
- **Not Adopted for `054-fixed_radius_queries.hpp`:**
  - approximation schemes (papers only);
  - unit-disk components (row 22 `euclideanBottleneck`) and hop distances (Esoteric, not filed).

## GE05/GE27/GE44 Re-audit Decisions (2026-10-19)

The user requested this audit after the first verification; the decisions are recorded in `duplicates.md` (Keeps).

- **Variants Kept beside the First Versions:**
  - `maxAreaInscribedKgonSmawk` and `maxPerimeterInscribedKgonSmawkApprox` beside the divide-and-conquer k-gons (a different algorithm, kept although the plain versions are faster at the measured sizes);
  - `rectangleUnionBoundaryGuting` beside the sweep.
- **Domains Widened:**
  - `maxPointsInDisk` to `r2 <= 4 * 10^18`;
  - rational lattice counts to `V * D <= 4 * 10^18` (primitive directions, a floored line constant, 256-bit products and Mathematics row 18 `floorSumWide`).

## GE05/GE27/GE44 Round-3 Decisions (2026-10-19)

A user-requested audit compared every operation of rows 13, 14, 15, 19 and 54 (and Mathematics `floorSumWide`) with the best known algorithms for bound, exactness, accepted inputs, memory and test gaps; sources are in [00-sources.md](00-sources.md#fetched-2026-10-19-ge05ge27ge44-round-3-audit-sources). Proven lower bounds, and randomized expected bounds kept beside their deterministic variants, stay by design.

- **Filed as Esoteric Rows** (bounds impractical now, and scope items the user asked to track): `056-circle_placement.hpp` (GE46), `057-enclosing_shapes.hpp` (GE47), `058-rectangle_depth.hpp` (GE48), `059-kgon_klink.hpp` (GE49) and `060-wordram_geometry.hpp` (GE50); the user filed the word-RAM bounds (Chan–Pătraşcu) although they are expected to be slower at contest sizes.
- **Decided by the User:** a deterministic grid with sorted cells joins row 54 as a variant of `GridHash`; rational lattice domains are not widened again.

## Validation Rules

- Beside the `05-testing.md` oracles, check topology against independent constructions and check area and volume conservation.
- Always include repeated, collinear and coplanar points, vertical and coincident segments, cocircular and cospherical sets, exact boundary contacts, holes, reversed orientation, huge coordinates and zero-area or zero-volume results.

## Omission Sweep 2026-11-08

The 2026-11-08 sweep left out exact duplicates, second implementations and items another row owns (user decisions, `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions). Each item names where the candidate is implemented instead.

- `minimumEnclosingParallelogram` (CGAL): row 07 `minimumAreaParallelogramApprox` already computes it by Rote's linear algorithm with exact selection, so row 57 dropped its planned copy too.
- `yaoGraph` and `thetaGraph` in row 22 (CGAL, a reference): they wait in the backlog under row 63 `geometric_spanners` (SUP38).
- `gaussCircleCountHull (convex hull)` in row 19: found in the library with no catalog source; Mathematics row 55 owns it, and row 19 keeps `latticeInDiskHull`.

## SUP26 Re-review 2026-11-10

SUP26 re-read every omission recorded here before 2026-11-08 under `00-Guidelines/03-cpp.md` (One API per Operation), its legacy guard and the user decisions of 2026-11-10 (`00-Guidelines/23-Sweep Ledgers/omissions.md`). It returned operations to rows 01, 02, 04, 05, 08, 09, 11, 12, 13, 17, 25, 28, 30, 33 and 45 and added Esoteric rows 68–76; the omissions still listed in this file stand ([evidence](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-duplicate-rereview.md)).

- CGAL packages: rows 28, 30, 33 and 45 take Spatial Sorting, Polygon Repair, Snap Rounding and 2D mesh refinement, and rows 68–75 the other families. Interval Skip List is Data Structures row 68 `contains`.
- maspypy `minimum_three_distance_sum` is the sum at `fermatPoint` (row 25). The incremental anchored rectangle union is row 13, since no Data Structures row owned it. Common tangents of two convex polygons are row 17, since row 53 lists only `DynamicHull::bridge`.
- `TriangleApprox::circumcircleApprox` and `incircleApprox` (row 09) are member wrappers over the row 06 operations (user decision 2026-11-14, `omissions.md`); the legacy names `circumcircle` and `incircle`, which the GE23 prune removed, do not return.

## GE01 Re-audit Decisions (2026-11-11)

Four `@researcher` passes, one per GE01 row; sources are in [00-sources.md](00-sources.md#fetched-2026-11-11-ge01-re-audit).

- **Added to `001-point.hpp`:** `Angle` fields `v`, `t` and members `half`, `t90`, `t180`, `t360` (KACTL); `argumentSort` (Library Checker order, a composition of `polarLess`); `scalarProjectionApprox` (cp-algorithms `proj`); `normalApprox` in 2D and 3D forms. By user decision 2026-11-12: `rotateCW`, stream `<<` and `>>` for `Point2` and `Point3` (KACTL, maspypy), and `argumentSortApprox` (any `T`, floating included, so wider than `argumentSort`).
- **Added to `002-line_segment.hpp`:** `lineIntersectionApprox` (any `Point2<T>`, floating included, so wider than `intersect`); `linearDistance2` (exact squared distance of every point, segment, ray and line pair as Core `Rational<lll>`; user decision 2026-11-11) and `linearDistanceApprox`; by user decision 2026-11-12, `lineFromEquation` (false when fewer than two lattice points fit).
- **Added to `003-polygon.hpp`:** `makeCCW` (user decision 2026-11-12).
- **Added to `004-convexhull.hpp`:** `lowerHullSorted` and `upperHullSorted` (maspypy `convex_hull.hpp` sorted mode; they reuse the caller's sort like `convexHullSorted`, under the presorted rule of `omissions.md`, a 2026-11-11 review finding); by user decision 2026-11-12, `lowerHullIndices` and `upperHullIndices` (index forms beside `convexHullIndices`).
- **`keep_collinear` for `convexHullMelkman`:** added by user decision 2026-11-12 and dropped by user decision 2026-11-22; GE01 removed it on 2026-12-20.
- **Kept beside `linearDistanceApprox`:** `segmentDistanceApprox` (long double from exact topology, without `Rational` normalization; a constant-factor variant, ruling 4 of `duplicates.md`).
- **Not Adopted:** KACTL's untracked `Angle - Angle` (it is `Angle(a.v - b.v, a.t)`; here `operator-` moves by a vector and tracks turns like `+`; user decision 2026-11-12); OI Wiki ray casting and angle-sum winding for row 03 (same bound, narrower or inexact; `polygonWinding` covers them); the OI Wiki bounding-box prefilter for segment tests (the same exact test); Bykat (Quickhull's divide and conquer, no better bound); CGAL's partial Jarvis march between two extreme points (a form of `convexHullJarvis`; user decision 2026-11-12).
- **Follow-Ups outside GE01 (/finish GE01, 2026-11-12):** `Rational<InfIntMini>::toLongDouble` does not compile because `InfIntMini` has no shift `<<` (`01-Core/11-rational.hpp`), so `linearDistanceApprox<Rational<InfIntMini>>` is unavailable (follow-up on C06). `015-convex_polygon_query.hpp` keeps its own copies of `half` and `angleLess`, which `geometry_detail::half` and `polarLess` now provide (follow-up on GE05).

## GE02 Re-audit Decisions (2026-11-14)

Four `@researcher` passes, one per GE02 row; sources are in [00-sources.md](00-sources.md#fetched-2026-11-14-ge02-re-audit). Rows 05 and 06 had no missing operation.

- **Added to `007-rotatingcalipers.hpp`:** `ConvexCalipers::expectedBoxAreaApprox` (OI Wiki's calipers exercise CF 1578F). It is a one-problem algorithm with its own `atan2` event sweep over the struct's hull, kept as a `ConvexCalipers` member in Basic row 07 rather than an Esoteric header (user decision 2026-11-14).
- **Added to `008-coordinate_transform.hpp`:** the `Affine2` coefficients and its exact factories `translation`, `scaling`, `rotation` (rational cosine and sine), `projection`, `reflection` and `similarity` (CGAL `Aff_transformation_2`; the exact counterparts of the `Affine2Approx` factories). By user decisions 2026-11-27: `applyLinear` (segments, rays and lines as two points) and `applyLine` (the equation `A x + B y = K`) on both maps, `Affine2Approx::applyDirection` (the unit image direction), `operator==` on both, and on `Affine2` the exact factory-membership predicates `isTranslation`, `isScaling`, `isRotation`, `isProjection`, `isReflection` and `isSimilarity` (CGAL `Aff_transformation_2`'s `is_*`, decided from the coefficients instead of a stored tag). `Affine2Approx` gets no predicates: rounding breaks the coefficient identities (the computed cosine and sine of `rotation(0.5)` do not square-sum to 1), and the folder admits tolerances only on membership queries of row 06.
- **Not Adopted, Dominated (Priority; user decision 2026-11-27):**
  - suisen's floating divide and conquer: a second implementation of `closestPairApprox` with the same bound and domain.
  - The ternary-search diameter: `O(n log n)` and also incorrect, since the distances from a hull vertex can have several peaks. On the CCW hull (-44,-15) (-24,-22) (47,-46) (48,2) (32,47) the vertex-0 distances 449, 9242, 8753, 9620 send it to 9242, below the diameter 9620; the GE02 review found 3 failures in 5,732 random hulls.
  - Nyaan's `acos` circle intersection: a second implementation of `circleIntersectionApprox` with a narrower domain. It divides by the first radius, so a zero-radius circle on the other boundary gives NaN points, and it always returns two points with no count.
- **Added, Lighter Forms (a Priority exception, user decision 2026-11-27, recorded in `omissions.md`):** KACTL's ordered-set sweep as `closestPairSimple` beside `closestPair`, and Freeman–Shapira's quadratic rectangles as `minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` beside the calipers' rectangles, each with the full contract of the operation it shadows. Neither is half the lines with dependencies counted (grab: 130 of 148, and 147 of 162).
- **Adopted:** maspypy's random-incremental grid (`closest_pair`; Khuller–Matias) as `closestPairApprox`'s fast path, falling back to the divide and conquer on repeated points or a scale the cells cannot resolve; it runs from 1,024 points, the measured crossover ([005-closestpair.md](005-closestpair.md#benchmarks); user decision 2026-11-27 to try it).
- **Not Adopted:** CGAL's rational rotation that approximates a direction to a given error (no contest use).
- **Added, All-Pairs Scans (a Priority exception, user decision 2026-11-14, recorded in `omissions.md`):** `closestPairNaive`, `closestPair3Naive` and `minimumPerimeterTriangleApproxNaive` in row 05 and `farthestPairNaive` in row 07. Each is a short scan beside the divide and conquer or the hull and calipers it shadows, with the same domain, result and tie rule (row 12's `reportIntersectionsNaive` is the precedent).
- **Handed to Other Rows:**
  - `fromPolarApprox` (OI Wiki 坐标系) to row 01 beside `argApprox` and `normApprox` (follow-up on GE01).
  - The onion and spiral triangulations, quadrangulation and wedge placement of the Wikipedia calipers list to backlog row 77, `077-calipers_triangulations.hpp` (user decision 2026-11-27).
  - Art gallery guarding to row 18 alone (`artGalleryGuards`); row 77 and its package GE68 were retired (user decision 2026-12-15).
  - The thinnest-strip and shortest transversals are in the backlog; the shortest one on a line is Miscellaneous row 009 `shortestIntervalTransversal`.

## Omission Sweep 2026-11-27

Left out from the candidates of the 2026-11-27 catalog survey (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`; user decisions in `00-Guidelines/23-Sweep Ledgers/omissions.md`, Recorded Decisions): second implementations and slower algorithms that Priority does not admit.

- M-tree (WIKI, a reference): a paged dynamic metric index, a candidate only a reference shows; row 28 `CoverTree`, which it would have matched, waits in the backlog since SUP38.

## Omission Sweep 2026-11-28

Left out from the candidates of the 2026-11-28 sample of the sources the user placed (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)).

- BAR trees (MEHTASAHNI, a reference): a second implementation of `BbdTree` approximate queries with the same bounds (One API per Operation); `BbdTree` waits in the backlog since SUP38.
- Lin–Canny closest features and the Voronoi-based marching algorithm (MEHTASAHNI): second implementations of row 42 `polytopeDistance` and row 17 `convexSeparated` with no better bound (One API per Operation).
- Virtual quadtrees and the translation-invariant data structure (MEHTASAHNI): other encodings of the binary images `RegionQuadtree` handles, with the same operations (One API per Operation).
- Separating chains and fractional cascading for point location (MEHTASAHNI): a second implementation of row 34's `O(log n)` point location (`SlabLocator`, `TrapezoidalMap`, `KirkpatrickLocator`) with no better bound (One API per Operation).
- Triangulation by monotone mountains (OROURKE): the same `O(n log n)` bound and result as row 18's `monotonePartition` plus `triangulateMonotone`, and no Priority criterion applies (One API per Operation).
- Preparata–Hong divide-and-conquer convex hull (OROURKE): the same `O(n log n)` bound and output as `convexHull`, like Quickhull, Akl–Toussaint and Bykat, which GE01 Completeness Decisions (2026-10-07) and GE01 Re-audit Decisions (2026-11-11) above reject (One API per Operation; Priority).
- Local-search k-median and metric facility location (EOA, a reference): in the backlog with `facilityLocationGreedy` and `kMedianLocalSearch` (SUP38), where a candidate only references show waits.

## GE01 Re-audit Decisions (2026-12-20)

Four `@researcher` passes, one per GE01 row; sources are in [00-sources.md](00-sources.md#fetched-2026-12-20-ge01-re-audit).

- **Added to `001-point.hpp`:** `conj`, `cmul` and `cdivApprox` (ECN, BENQ: complex product and quotient of points), `degToRad` and `radToDeg` (EI1333, SHOHAG), `primitiveDirection` (ECN `int_unit`, the sign kept; `canonicalDirection` now flips it), `polarLessFrom` and `angleBetween` (ECN `angle_less_from`, `angle_between`), `sameDirection` and `isReflex` (ECN), `parallel` for 2D and 3D vectors (BENQ `isMult`, MASPYPY `is_parallel`), `withLengthApprox` (SHOHAG `truncate`), `yxLess` (TOURIST, NEAL), `argumentSortAround` (SHOHAG `polar_sort(v, o)`), and from the plan `fromPolarApprox` (follow-up of GE02) and `AngleRange` (UFMG, open arcs as its `angle_range`); `AngleRangeApprox`, UFMG's form on real angles, followed after the review of 2026-12-21.
- **Added to `002-line_segment.hpp`:** `closestPointOnSegmentApprox`, `perpendicularLineApprox`, `shiftLineApprox`, `pointAlongApprox`, `lineEquationApprox`, `lineFromEquationApprox` (SHOHAG, TRUNG, INDY), `lineFromSlopeApprox` (TRUNG), `segmentsCross` (BENQ `strictIsect`, INDY `isCrossIntersect`), `bresenhamLine` (NTNU, from the plan) and `ddaLineApprox` (NTNU's DDA, a slower algorithm kept as wider: real endpoints; `01-principles.md`, Priority).
- **Added to `003-polygon.hpp`:** `rasterizePolygon` (NTNU scanline fill, from the plan), with a rings form, and `rasterizePolygonNaive` (NTNU 試誤法, a slower algorithm kept as lighter: fewer dependencies, rows 01 and 03 against rows 01 to 03 and Mathematics row 001). Both return the closed region by default and the interior with `boundary = false`, since the plan's "interior lattice spans" left open whether boundary points count (decided without the user on 2026-12-20, keeping both, the option that keeps the most (`01-principles.md`, Scope Discipline); listed under Decided Alone in the reports of `/package GE01` and `/finish GE01`).
- **Added to `004-convexhull.hpp`:** `convexHullApprox` for floating coordinates (LUOGU P2742, UVA 10652; user decision 2026-12-20, the exception under Numeric Policy).
- **Aliases, not operations (another name or form of an operation the row has):** ECN `rotate(u)` is `cmul`, `unrotate(u)` is `cmul(conj(u), a)`, hitonanode's `inv` is `cdivApprox({1, 0}, a)`, ECN `angle_less_upto` is the half-open `(base, base + 2 pi]` form of `polarLessFrom`, BENQ 3D `op` is `sameDirection(a, -b)`; hull area and hull perimeter (UVA 11096, KATTIS robotprotection, CP4) are aggregates of `convexHull` (`09-sources.md`, Scope Matching, Instances count).
- **Not Adopted, Dominated:** per-x interpolation without connectivity (NTNU), flood-fill and convex-only scanline fills (NTNU), Kirkpatrick–Seidel (same bound as row 41 `chanHull`), the star-shaped and monotone-polygon Graham variants (`convexHullMelkman` covers them), the incremental hull for static input (row 20 is the online form) and the cubic brute-force hull.
- **Handed to Other Packages (follow-ups):** L1 and L-infinity point distances to row 21 (GE09, NEAL); cylindrical coordinates to row 27 (GE18, OI 坐标系); the angular range count of ATCODER ABC442 E to row 29 (GE32); `segmentInPolygon`, now asked by ITMOTB and JHUI, to row 30's backlog line (GE06); diagonal splits into region cycles to row 18 (GE26, TRUNG, TOOMER); the longest segment inside a polygon, simple polygonization of a point set, the smallest regular polygon through three points, the largest polygon from side lengths, the star polygon area and the Bentley–Faust–Preparata approximate hull to row 80 (GE71).
- **Backlog (unconfirmed leads):** Xiaolin Wu antialiased lines (NTNU links them without code), listing every grid cell a segment crosses (no contest source found), voxel DDA traversal (NTNU ray marching, rows 26 or 28) and the relative convex hull (NTNU Geodesic heading only).

## Omission Sweep 2026-12-22

RE05 read the full indexes of maspypy, Nyaan, ei1333, hitonanode, noshi91, suisen, tko919, OI Wiki and CSES against every inventory (`00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md`; one verdict per entry in `00-Guidelines/23-Sweep Ledgers/index-reread.tsv`). It adopted operations into rows 041, 083, 088, each named in its owning package's plan note or follow-up.

## Omission Sweep 2026-12-25

The scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)) adopted operations into rows 001, 003, 008, 009, 013, 015, 017, 020, 023, 025, 026, 028, 029, 031, 033, 034, 042, 045, 065, 080, each named in its owning package's plan note or follow-up; [00-sources.md](00-sources.md#fetched-2026-12-25-omission-sweep) gives their contracts and sources. 26 candidates or leads went to the backlog.

## Backlog

Operations that no contest catalog asks for exactly wait in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), section 03-Geometry, until a contest source asks for exactly one of them (`09-sources.md`, Scope Matching); restructure R3 (SUP38, 2026-12-15) moved 507 of this folder's planned or missing operations there ([research](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md>)). The dated sections above record what each sweep adopted, returned or planned on its day: an operation they name that its row no longer lists is in the backlog, and the inventory row decides.
