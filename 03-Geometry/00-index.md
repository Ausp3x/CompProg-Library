# 03 Geometry — Inventory

Scope: planar and solid geometry with exact integral predicates and explicitly approximate long-double constructions: points, lines, polygons, circles, hulls, sweeps, triangulations, Voronoi/arrangement structures and their query APIs. Mathematics owns floor sums, polynomial root isolation and general LP; Data Structures owns range-tree, Fenwick and convex-hull-trick engines that geometry reuses; Graphs owns combinatorial planar embeddings and duals. Contracts, ownership rules and legacy obligations are in [00-notes.md](Docs/00-notes.md); the source ledger is in [00-sources.md](Docs/00-sources.md).

## Primitives

| Header | Tier | Operations | Status |
|---|---|---|---|
| `001-point.hpp` | Basic | Point2: x, y, cast, operator==, operator<, operator- (unary), +=, -=, *=, /=, +, -, *, /, <<, >>; Point3: x, y, z, cast, operator==, operator<, operator- (unary), +=, -=, *=, /=, +, -, *, /, <<, >>; point; dpoint; dot (2D, 3D); cross (2D, 3D); perp; rotateCW; norm2; dist2; normApprox; distanceApprox; unitApprox (2D, 3D); orient; triple; tetraVolume6; polarLess; canonicalDirection (gcd-normalized, sign-fixed key); argApprox; angleApprox (2D, 3D); signedAngleApprox; argumentSort (Library Checker order); argumentSortApprox (any T); scalarProjectionApprox; normalApprox (2D, 3D); Angle: v, t, ctor, half, t90, t180, t360, +, -, < (turn count); angleDiff; segmentAngles; AngleRange (CCW arc shorter than pi between two directions, exact orientation tests): ctor (two directions; default whole circle), empty, contains, operator& (intersection, O(1)) | partial; [evidence](Docs/001-point.md); missing: AngleRange |
| `002-line_segment.hpp` | Basic | RationalPoint2: x, y, d, approx, operator==; LinearKind; Linear2: segment, ray, line; IntersectionKind; LinearIntersection2; contains; parallel; orthogonal; collinear (same supporting line); intersect (all segment/ray/line pairs, overlap kinds); canonicalLine (gcd-normalized A x + B y = K key); lineFromEquation (lattice line from a x + b y = c); projectLineApprox; reflectLineApprox; reflectDirectionApprox (ray reflection); signedLineDistanceApprox; lineDistanceApprox (parallel lines, point-line); perpendicularBisectorApprox; angleBisectorApprox; pointSegmentDistanceApprox; segmentDistanceApprox; latticeOnSegment; gridCellsCrossed; ccw (five-way: orient and contains); lineIntersectionApprox (floating inputs); linearDistance2 (exact rational, all pairs); linearDistanceApprox (all pairs); bresenhamLine (8-connected digital segment) | partial; [evidence](Docs/002-line_segment.md); missing: bresenhamLine |
| `008-coordinate_transform.hpp` | Basic | Affine2Approx: a, b, c, d, t, applyPoint, applyVector, applyDirection (unit image), applyLinear (segment, ray, line as two points), applyLine (A x + B y = K), applyHomogeneous, determinant, orientation, operator==, operator*, inverse, translation, scaling, rotation, projection, reflection, similarity; cartesianApprox; rotateApprox (Affine2Approx::rotation); Affine2: a, b, c, d, tx, ty, translation, scaling, rotation (rational cosine and sine), projection, reflection, similarity, applyPoint, applyVector, applyLinear, applyLine, operator==, operator*, determinant, inverse (exact rational), isTranslation, isScaling, isRotation, isProjection, isReflection, isSimilarity (exact factory membership) | verified; [evidence](Docs/008-coordinate_transform.md) |
| `009-triangle.hpp` | Basic | Barycentric2: w, d, approx; TriangleApprox: a, b, c, area2, area, sides, perimeter, centroid, angles, altitudes, altitudeFeet, medians, medianFeet, transform (Affine2Approx), barycentric, fromBarycentric, circumcircleApprox, incircleApprox, orthocenter, excircle, ninePointCircle; Triangle2: a, b, c, area2, orient, areaApprox, centroid, angleKind, circumcenter, circumradius2, orthocenter, altitudes2, altitudeFeet, medians2, medianFeet, locate, barycentric, approx; heronAreaApprox | verified; [evidence](Docs/009-triangle.md) |
| `036-exact_predicates.hpp` | Esoteric | Expansion: grow, sum (fast expansion sum, zero elimination); orient2d (fast, exact, adaptive; lll overload, filtered); IntervalPoint2 (interval-filtered sign); sideOfOrientedCircle (integer input, exact __int128) | planned; SHEWCHUK, HIT, CGAL, DEBERG, HDCG, ITMO, KACTL |

## Polygons

| Header | Tier | Operations | Status |
|---|---|---|---|
| `003-polygon.hpp` | Basic | PolygonMoments: area2, x6, y6, +=; polygonMoments (ring, rings); signedArea2 (ring, rings); signedAreaApprox; makeCCW; centroidExact; centroidApprox; PolygonLocation; WindingResult; polygonWinding (ring, rings); polygonContains; polygonPerimeter (ring, rings); polygonConvex (strict, weak); latticeBoundary (ring, rings); latticeInterior (ring, rings); polygonCutApprox (closed left half-plane); rasterizePolygon (scanline fill, interior lattice spans per row) | partial; [evidence](Docs/003-polygon.md); missing: rasterizePolygon |
| `011-minkowskisum.hpp` | Advanced | minkowskiSum (convex, edge merge, lexicographic-minimum start); minkowskiSum (family of k convex polygons); minkowskiDifference (P + (−Q)); minkowskiSumHull (exact hull of the sum of point sets) | verified; [evidence](Docs/011-minkowskisum.md) |
| `015-convex_polygon_query.hpp` | Advanced | ConvexLineIntersection; ConvexPolygonQuery: contains, batchedLocate (angle-sorted queries), extreme (direction support), tangents (external point), pointDistanceApprox, pointDistance2 (exact fraction), lineIntersection (segment, ray, line), cut (left of line), areaLeftOfLineApprox, areaLeftOfLine2 (exact, ExactArea2), prefixArea2; ExactArea2; convexIntersection (two convex polygons, O(n + m)); InscribedKgon; maxAreaInscribedKgon (k given, strictly convex); maxPerimeterInscribedKgonApprox; maxAreaInscribedKgonSmawk (O(k n + n log n)); maxPerimeterInscribedKgonSmawkApprox; maxAreaInscribedTriangle (O(n), Jin–Zhu–Luo); maxAreaInscribedTriangleQuadratic (two monotone pointers per root vertex, O(n^2)); maxAreaInscribedQuadrilateral (O(n), Rote) | partial; [evidence](Docs/015-convex_polygon_query.md); missing: maxAreaInscribedTriangleQuadratic |
| `017-polygon_distance.hpp` | Advanced | PolygonDistanceApprox: distance, p, q; convexPolygonDistanceApprox (Minkowski-difference merge, witnesses); convexSeparated (separating axis witness); convexPolygonMaxDistance (exact farthest pair); polygonDistanceApprox (general); pointPolygonDistanceApprox (ring, rings); polygonsIntersect (general, closed); penetrationDepth (convex polygons and polytopes, minimum translation through the Minkowski difference) | partial; [evidence](Docs/017-polygon_distance.md); missing: penetrationDepth |
| `030-polygon_boolean.hpp` | Advanced | polygonUnion; polygonIntersection; polygonSymmetricDifference; polygonUnionAreaApprox (O(n^2) edge coverage, no arrangement); convexUnionAreaApprox; polygonLineIntersection (nonconvex, pieces inside, boundary-only pieces optional); diskPolygonIntersectionApprox (circle-segment boundary); polygonUnion (family) | planned; KACTL, MAS, CGAL, BOOST, GEOS, UVA, CF |
| `048-polygonoffset.hpp` | Esoteric | straightSkeleton; inwardOffset (via skeleton); outwardOffset (mitred, exterior straight skeleton) | planned; CGAL, ITMO, NTNU |

## Convex Hulls

| Header | Tier | Operations | Status |
|---|---|---|---|
| `004-convexhull.hpp` | Basic | convexHull (Andrew monotone chain, keep_collinear); convexHullSorted (lexicographically presorted input, O(n)); convexHullIndices (first-occurrence indices, keep_collinear); convexHullGraham (keep_collinear); convexHullMelkman (simple polyline or polygon, O(n), keep_collinear); convexHullJarvis (gift wrapping, O(n h)); lowerHull, upperHull; lowerHullSorted, upperHullSorted (presorted input, O(n)); lowerHullIndices, upperHullIndices (first-occurrence indices) | verified; [evidence](Docs/004-convexhull.md) |
| `020-convex_hull_updates.hpp` | Advanced | IncrementalHull: insert, contains, vertices, area2 (maintained); OfflineHullActivation: activate, deactivate, query; HullSegtree: ctor (n, f), set (i, exist, x, y), side, minDot (whole, range [L, R)), hull; DecrementalUpperHull: ctor (sorted distinct points), erase, size, empty, hull; convexLayers; DynamicUpperHull: ctor (points, active flags), insert, erase, hull (output-sensitive) | planned; MAS, SUI, EI, LC, NOWCODER, SHOHAG |
| `064-disk_hull.hpp` | Advanced | DiskHullArc: lo, hi, disk; diskHull (divide and conquer over angular support functions); diskHullPerimeterApprox | planned; KOO |
| `041-geometric_duality.hpp` | Esoteric | dualPoint; dualLine; lowerEnvelope (lines); upperEnvelope (lines); chanHull (output-sensitive O(n log h)); rotatingSwaps (allowable sequence); convexPolygonDpOrder; halfspaceRangeCount; lineTransversal (segments, dual double-wedge intersection, O(n log n)) | planned; MAS, CGAL, OI, DEBERG, HDCG, ITMO, CPA, NOWCODER, LOJ, POJ |
| `053-dynamicconvexhull.hpp` | Esoteric | DynamicHull: insert, erase, contains, bridge, vertices (Overmars–van Leeuwen); DynamicHullLogarithmic (logarithmic method over deletion-only hulls): insert, erase, contains; DynamicHullRebuild (semi-static, Graham rebuild on hull change): insert, erase, contains; DynamicHullBrodalJacob (amortised O(log n)): insert, erase | planned; CGAL, MAS, ITMO |

## Proximity

| Header | Tier | Operations | Status |
|---|---|---|---|
| `005-closestpair.hpp` | Basic | ClosestPair: ids, distance2; closestPair (2D exact divide and conquer, original-index ties); closestPairNaive (all pairs, O(n^2)); closestPairSimple (ordered-set sweep, O(n log(n))); closestPairRandomized (Rabin sampled grid, expected O(n), seeded, Las Vegas); closestPairApprox (floating coordinates, random-incremental grid, seeded, Las Vegas); closestPair3 (3D exact divide and conquer); closestPair3Naive (all pairs, O(n^2)); minimumPerimeterTriangleApprox (divide and conquer); minimumPerimeterTriangleApproxNaive (all triples, O(n^3)) | verified; [evidence](Docs/005-closestpair.md) |
| `022-geometricmst.hpp` | Advanced | euclideanMst (Delaunay edges + Kruskal); euclideanMstQuadratic (Prim); euclideanBottleneck (threshold); gabrielGraph; relativeNeighborhoodGraph; nearestNeighborGraph | planned; CPA, KACTL, LC, IGRAPH, LUOGU, UVA, NTNU, HDU |
| `028-spatial_index.hpp` | Advanced | BoundingBox: merge; KdTree: build, insert (dynamic: scapegoat rebuild or binary grouping), erase, nearest, kNearest, farthest, box; Quadtree: insert, box; StrRtree: boxQuery; Rtree (dynamic, R* insertion with forced reinsertion): boxQuery; VpTree (any metric, caller distance): ctor, nearest, kNearest; RandomBallCover (any metric, seeded, exact): ctor, nearest; BkTree (integer-valued metric, dynamic): insert, radius (every point within distance d); BspTree (2D segments, 3D triangles; randomized auto-partition): ctor, paintersOrder (viewpoint); Octree: insert; AabbTree (bounding volume hierarchy over 3D segments and triangles): ctor, intersects (box, segment, ray), firstIntersection (ray shooting); RegionQuadtree (binary image): build, unite, area; SegmentWindowing::reportCrossing (segments crossing the window boundary); CompressedQuadtree (2D): build, locate, insert, erase | planned; KACTL, STANFORD, CGAL, WIKI, BOOST, SPAGHETTI, INDY, DEBERG, MEHTASAHNI, NTNU, MAS, ENDLESS, HDU, ITMO, IGOR, UVA |
| `054-fixed_radius_queries.hpp` | Advanced | GridHash: ctor (cell size r), neighbours, pairsWithin (output-sensitive), diskCoverCounts; SortedGrid (deterministic, radix-sorted cells): ctor, neighbours, pairsWithin, diskCoverCounts; maxPointsInDisk (exact angular sweep, centre witness) | verified; [evidence](Docs/054-fixed_radius_queries.md) |
| `063-geometric_spanners.hpp` | Esoteric | allNearestNeighbours (WSPD); bichromaticClosestPair (two point sets, O(n log n)) | planned; CGAL, WIKI, MEHTASAHNI, HDCG, EOA, ENDLESS, CNBLOGS, KACTL |
| `087-high_dimensional_search.hpp` | Esoteric | johnsonLindenstraussProject (Gaussian or sparse sign projection to O(log n / eps^2) dimensions, seeded) | planned; HDCG, CMU750, ALGOWIKI, NTNU |

## Circles

| Header | Tier | Operations | Status |
|---|---|---|---|
| `006-circle.hpp` | Basic | CircleApprox: c, r, locate, onBoundary, contains (point), contains (closed disk), area, perimeter, arcLength, sectorArea, segmentArea; CircleIntersectionApprox; circleLineIntersectionApprox; circleSegmentIntersectionApprox; circleIntersectionApprox; circleCentersApprox; circleRelation (exact integer, common tangent count); CircleTangentApprox; CircleTangentsApprox; commonTangentsApprox (inner, outer); pointTangentsApprox; circumcircleApprox; incircleApprox; diskOverlapAreaApprox; powerApprox; radicalAxisApprox; bresenhamCircle (midpoint circle rasterization) | partial; [evidence](Docs/006-circle.md); missing: bresenhamCircle (midpoint circle rasterization) |
| `014-minimumenclosingcircle.hpp` | Advanced | EnclosingCircle: support, points, circle, center, radius2, locate, contains; minimumEnclosingCircle (Welzl); minimumEnclosingCircleApprox (floating coordinates) | verified; [evidence](Docs/014-minimumenclosingcircle.md) |
| `016-circle_polygon.hpp` | Advanced | diskTriangleAreaApprox (center fan, signed); diskPolygonAreaApprox (signed ring); diskRingsAreaApprox (outer ring and holes); circleArcsInPolygonApprox (ring, rings) | verified; [evidence](Docs/016-circle_polygon.md) |
| `023-circleunion.hpp` | Advanced | circleUnionArea (arc sweep); circleUnionAreaPower (power diagram cells, O(n log n) after the diagram); diskCoverageArea (exactly k, at least k) | planned; OI, TKO, CGAL, HDCG, SPOJ, EOLYMP, NOWCODER |
| `024-circle_constructions.hpp` | Advanced | apollonianCircle (ratio locus PA : PB = a : b); Inversion: center, radius, invertPoint, invertCircle, invertLine; apolloniusCircles (circle triples; point and two circles); tangentCircles (point-line, line-line, circle-circle) | planned; HIT, MAS, OI, EMAXX, UVA |
| `043-minimumwidthannulus.hpp` | Esoteric | AnnulusResult: center, innerRadius, outerRadius, support; minimumWidthAnnulus (farthest-site/nearest-site Voronoi candidates); minimumAreaAnnulus (2D) | planned; CGAL, NTNU |
| `056-circle_placement.hpp` | Esoteric | maxPointsInDiskQuadratic (Chazelle–Lee arrangement, O(n^2)); maxPointsInDiskOutputSensitive (O(n K), K the answer); diskCoverCountsBatched (unit-disk range counting, O(n^(4/3))); smallestDiskCoveringK (k-enclosing circle) | planned; CL86, GR13, WANG22, HPM05, LEETCODE, SHOHAG, CF |
| `057-enclosing_shapes.hpp` | Esoteric | minimumEnclosingCircleDeterministic (Megiddo prune and search, O(n)); minimumEnclosingCircleWeighted (prune and search; bound set by GE47); minimumEnclosingTriangle (O(n)); minimumVolumeBoundingBox3 (O'Rourke); smallestColorSpanningRectangle (axis-parallel, O(n (n − k) log^2 k)); minimumPerimeterEnclosingTriangle (convex polygon, O(n), Bhattacharya–Mukhopadhyay); potatoPeeling (largest-area convex polygon inside a simple polygon, Chang–Yap, O(n^7)) | planned; MEGIDDO83, CGAL, OAMB86, HDCG, ALGOWIKI, LC, NTNU, UVA, AOJ, ATCODER |

## Rotating Calipers

| Header | Tier | Operations | Status |
|---|---|---|---|
| `007-rotatingcalipers.hpp` | Basic | ConvexDiameter: first, second, squared; ConvexWidthApprox: width, edge, opposite; CaliperBoxApprox: exists, vertices, area, perimeter, edges; ConvexCalipers: ratioLess, antipodalPairs, diameter, minimumWidthApprox, degenerateBox, minimumAreaRectangleApprox, minimumPerimeterRectangleApprox, minimumAreaParallelogramApprox, expectedBoxAreaApprox (uniform random rotation); farthestPair (hull wrapper, original indices); farthestPairNaive (all pairs, O(n^2)); minimumAreaRectangleApproxQuadratic, minimumPerimeterRectangleApproxQuadratic (Freeman-Shapira, O(n^2)) | verified; [evidence](Docs/007-rotatingcalipers.md) |
| `059-kgon_klink.hpp` | Esoteric | maxAreaInscribedKgonLargeK (concave Monge k-link path, O(n sqrt(k log n) + n log n)); maxAreaInscribedKgonSchieber (n 2^(O(sqrt(log k log log n)))); maxPerimeterInscribedKgonLargeKApprox | planned; AST94, SCHIEBER98, NTNU |

## Half-Planes and Linear Programming

| Header | Tier | Operations | Status |
|---|---|---|---|
| `010-halfplaneintersection.hpp` | Advanced | Halfplane: a, b, contains (closed, strict; integral and rational points); HalfplaneKind (Empty, Point, Segment, Ray, Line, Polygon, Unbounded); HalfplaneResult: kind, vertices, recession, planes; halfplaneIntersection (exact angle sort and deque, no bounding box); halfplaneIntersectionSorted (angle-presorted input, O(n) deque pass); clipConvex (convex polygon by halfplanes); polygonKernel (halfplane route); polygonKernelLinear (Lee–Preparata march); chebyshevCenterApprox (largest inscribed circle, bisection on offset halfplanes); chebyshevCenterLpApprox (largest inscribed circle as a 3-variable LP via row 42 lp3d, expected O(n)); HalfplaneSet (inside a bounding box) | partial; [evidence](Docs/010-halfplaneintersection.md); missing: halfplaneIntersectionSorted, chebyshevCenterLpApprox, HalfplaneSet (inside a bounding box) |
| `038-halfspaceintersection3d.hpp` | Esoteric | feasiblePoint3 (via randomized LP) | planned; CGAL, DACIN |
| `042-randomizedlp.hpp` | Esoteric | LpStatus (Optimal, Infeasible, Unbounded); seidelLp (fixed dimension, expected linear); lp2d; lp3d; minimumEnclosingBall (fixed dimension, support witnesses); polytopeDistance (fixed dimension, witness points); lp2dDeterministic (Megiddo prune and search, O(n)); clarksonLp (sampling and iterative reweighting, O(d^2 n + d^O(d)) expected) | planned; CGAL, HDCG, DACIN, BOJ, AOJ, NTNU, SHOHAG, LUOGU, OI |

## Sweep Line

| Header | Tier | Operations | Status |
|---|---|---|---|
| `012-segmentintersection.hpp` | Advanced | SweepEvent; anyIntersection (Shamos–Hoey, pair witness); reportIntersections (Bentley–Ottmann, output-sensitive, exact rational events; intersecting pairs, endpoint touches optional); reportIntersectionsNaive (all pairs, O(n^2)); intersectionPoints (distinct points with incident segments, endpoints optional); countIntersections (intersecting pairs, endpoint touches optional); polygonSimple; firstSelfIntersection (axis-parallel polyline) | planned; CPA, SUI, CGAL, CSES, DEBERG, HDCG, SHOHAG, SPAGHETTI, ITMO, UVA, KATTIS, BOJ, QOJ; legacy: `OLD/Team Notebook/src/geometry/getintersectingsegs.cpp`, `OLD/Team Notebook/src/algs.cpp` (Seg, findInterSegs), `OLD/Team Notebook/src/algsbetter.cpp` (Seg, findInterSegs) |
| `013-segment_union.hpp` | Advanced | segmentUnionLength (integral or floating endpoints); coverageCount (1D depth histogram); rectangleUnionArea (integral or floating); rectangleUnionPerimeter; rectangleCoverageArea (exactly k, at least k); maxRectangleOverlap (corner witness); rectangleUnionBoundary (maximal directed segments, sweep); rectangleUnionBoundaryGuting (divide and conquer, O(n log n + out)); rectangleUnionContours (rings, outer CCW, holes CW); orthogonalIntersectionCount (sweep + Fenwick); orthogonalIntersections (report); IncrementalRectangleUnion: add (anchored [0, x] × [0, y]), area | partial; [evidence](Docs/013-segment_union.md); missing: IncrementalRectangleUnion |
| `058-rectangle_depth.hpp` | Esoteric | rectangleDepthDistribution (all depths, O(n^1.5 log n)); rectangleDepthDistributionQuadratic (x sweep, plain depth array, O(n^2)); boxUnionVolume (Klee's measure, Chan, O(n^(d/2))); boxUnionVolumeSweep (Bentley, O(n^(d-1) log n)); rectangleUnionBoundaryLinearMemory (contour sweep, O(n log n + out) time, O(n + out) memory) | planned; BPR17, GUTING84, ATCODER, NTNU, LC, CSES, LUOGU, OI |
| `060-wordram_geometry.hpp` | Esoteric | orthogonalIntersectionCountWordRam (offline dominance counting, O(n sqrt(log n))); rectangleCountOfflineWordRam (points in rectangles, O(n sqrt(log n))); maxRectangleOverlapWordRam (O(n sqrt(log n))); slopeSelectionWordRam (expected O(n sqrt(log n))); inversionCountWordRam (O(n sqrt(log n))); PointLocationWordRam: build, locate (online, O(log n / log log n) query); pointLocationOfflineWordRam (batched, n 2^O(sqrt(log log n))); convexHull3WordRam (randomized, n 2^O(sqrt(log log n))); voronoiWordRam; nearestNeighbourOfflineWordRam; segmentIntersectionWordRam; triangulateWordRam (non-simple polygons) | planned; CP10, CSES, AOJ, LUOGU, NTNU, OI, KACTL, CPA, MAS |
| `061-segment_intersection_optimal.hpp` | Esoteric | reportIntersectionsBalaban (O(n log n + k) time, O(n) space) | planned; WIKI, HDCG, SPAGHETTI, ITMO |

## Triangulations

| Header | Tier | Operations | Status |
|---|---|---|---|
| `018-polygontriangulation.hpp` | Advanced | earClipping; monotonePartition; triangulateMonotone; triangulatePolygon (O(n log n)); triangulateWithHoles (bridging); convexPartition (Hertel–Mehlhorn); trapezoidalDecomposition; minimumWeightTriangulation (simple polygon, O(n^3) DP); artGalleryGuards (Fisk triangulation 3-colouring, at most floor(n/3) vertex guards); triangulatePolygonSeidel (randomized trapezoidation, expected O(n log* n)); optimalTriangulation (min max triangle area) | planned; MAS, CGAL, OI, CPA, MEHTASAHNI, EOA, DEBERG, HDCG, OROURKE, NTNU, ITMO, UVA, SPOJ |
| `083-crossing_free_structures.hpp` | Esoteric | countCrossingFreeSpanningTrees (point set); countTriangulations (simple polygon, O(n^3) DP) | planned; EOA, HDCG, CF, ENDLESS, CPA |
| `090-optimal_triangulation.hpp` | Esoteric | minMaxAngleTriangulation (point set, edge insertion, O(n^2 log n)) | planned; EOA, HDCG, NTNU |

## Lattice Geometry

| Header | Tier | Operations | Status |
|---|---|---|---|
| `019-lattice_geometry.hpp` | Advanced | latticeUnderLine (floor-sum reduction); latticeInRationalPolygon (open, closed); latticeInHalfplanePolygon (open, closed); latticePolynomialSumInHalfplanePolygon (sums of x^i y^j for i <= K1, j <= K2, optional p^x q^y weight); latticeInDisk (rational centre); latticeInDiskHull (rational centre, O(r^(2/3) log r) convex-curve hull) | partial; [evidence](Docs/019-lattice_geometry.md); missing: latticePolynomialSumInHalfplanePolygon |
| `088-lattice_polytopes.hpp` | Esoteric | latticePointCountBarvinok (rational polytope, fixed dimension, short rational generating functions) | planned; HDCG, NTNU |

## Manhattan Geometry

| Header | Tier | Operations | Status |
|---|---|---|---|
| `021-manhattan_geometry.hpp` | Advanced | manhattanMstEdges (candidate edges); manhattanMst; manhattanFarthestPair; ManhattanFarthest: insert, farthest (online, 2^d sign transforms); manhattanDistanceSum (all pairs); toChebyshev; l1DiameterHighDim (2^d sign transforms); rectangularPCenter (p = 3, equal squares) | planned; CPA, KACTL, MAS, OI, CSES, LC, NOWCODER; legacy: `OLD/Team Notebook/src/geometry/getmanhattammstedges.cpp`, `OLD/Team Notebook/src/algs.cpp` (getManhattanMSTEdges), `OLD/Team Notebook/src/algsbetter.cpp` (getManhattanMSTEdges) |

## Point Sets

| Header | Tier | Operations | Status |
|---|---|---|---|
| `025-geometric_median.hpp` | Advanced | fermatPoint (three points, 120-degree cases); geometricMedianApprox (safeguarded Weiszfeld); geometricMedianWeightedApprox; minimumThreeDistanceSumApprox (fermatPoint) | planned; MAS, CF, KATTIS, SHOHAG, OI |
| `029-point_set_queries.hpp` | Advanced | countPointsInTriangles (O(n^2) preprocessing, O(1) query); countPointsOnSegment (same preprocessing, O(1) query); halfplaneCount (offline query lines, points on the left, angular sweep); slopeSelection (k-th smallest pair slope, O(n log n)); rangeClosestPair (offline index ranges); manhattanNearestNeighbour (quadrant sweeps); maxNormSum (subset vector sum, angular order); minSlopeSum (feasible set stated); allFarthestNeighbours; largestEmptyRectangle (bounding box, obstacle contacts, witness); maxCollinearPoints (canonicalDirection hashing); ParetoFront (dynamic 2D staircase): insert (drops dominated points), points (staircase order); PartitionTree (online, linear space, O(sqrt(n) polylog n) query): ctor, halfplaneCount; CuttingTree (online, O(n^(2+eps)) space, polylogarithmic query): ctor, halfplaneCount | planned; MAS, LC, CGAL, UFMG, SPAGHETTI, DEBERG, MEHTASAHNI, HDCG, ALGOWIKI, LOJ, LUOGU, NTNU, LEETCODE, UVA |
| `065-point_set_symmetry.hpp` | Advanced | pointSymmetric; congruent (2D point sets, rotation and translation); polygonCongruent (cyclic matching of edge and angle sequences); convexPolygonSymmetryAxes; patternTranslation (m-point pattern in n points, translation) | planned; HIGHNAM85, KIMROTE16, EOA, HDCG, CF, LUOGU, ATCODER, ENDLESS, QOJ, SPOJ, AOJ |
| `075-point_set_processing.hpp` | Esoteric | dbscan (eps, minPts; core, border and noise labels); kMeansApprox (Lloyd iterations from given centres, iteration limit) | planned; CGAL, GEOS, THEALGO, TITAN, WIKI, MEHTASAHNI, HDCG, EOA, ALGOWIKI, NOWCODER |
| `055-ham_sandwich.hpp` | Esoteric | simplicialDepth (planar point, angular sweep, O(n log n)) | planned; CGAL, HDCG, CF |

## 3D Geometry

| Header | Tier | Operations | Status |
|---|---|---|---|
| `026-geometry3d.hpp` | Advanced | Line3: contains, project; Plane3: fromPoints, side, distanceApprox, project; Sphere3; distanceApprox (point-line, point-plane, line-line, segment-segment); intersectLinePlane; intersectPlanes; intersectLineTriangle; lineSphereIntersectionApprox; rotateAboutAxisApprox; Frame3: toLocal, toWorld; circumsphere3 (3D circumcenter and squared radius); polyhedronSurfaceArea; polyhedronSignedVolume; pointInPolyhedron (solid-angle winding); sphereCapVolume; sphereOverlapVolume; cayleyMenger (exact 288 V^2 from six squared edge lengths, lll); cayleyMengerVolumeApprox (tetrahedron volume from six edge lengths, 0 when not realizable); intersectLines3 (lines only) | planned; STANFORD, KACTL, SUI, MAS, CGAL, BEET, HDCG, UFMG, SHOHAG, T3NSOR, UVA, ITMOTB, BENQ |
| `027-spherical_geometry.hpp` | Advanced | toSphericalApprox (longitude/azimuth, latitude/zenith); fromSphericalApprox; greatCircleDistanceApprox; sphericalOrient; greatCircleArcIntersection; pointOnArc; sphericalCircleIntersectionApprox (small circles on one sphere); sphericalTriangleAreaApprox; sphericalPolygonAreaApprox (signed) | planned; KACTL, CGAL, TRUNG, SHOHAG, UVA, ITMO, ITMOTB |
| `037-convexhull3d.hpp` | Esoteric | Hull3: faces (oriented), adjacency, extreme (direction support); convexHull3 (randomized incremental, conflict graph, expected O(n log n)); convexHull3Quadratic (visible-face incremental, O(n^2)); quickhull3; mergeCoplanarFaces; hull3SurfaceArea; hull3Volume; hulls3Intersect (separating-plane LP via row 42); DobkinKirkpatrick (hierarchy over Hull3): ctor, extreme (O(log n)); convexHull3DivideConquer (Preparata–Hong, deterministic worst-case O(n log n)); convexHull3Jarvis (gift wrapping, O(n h)) | planned; KACTL, CGAL, OROURKE, HDCG, KOO, DACIN, BENQ, HDU, LUOGU, NTNU |
| `051-polyhedron_boolean.hpp` | Esoteric | convexPolyhedronIntersection (plane clipping); minkowskiSumHull3 (convex, hull of pairwise vertex sums) | planned; CGAL, NTNU |
| `066-polyhedral_geodesic.hpp` | Esoteric | SurfaceShortestPath: path (edge crossings) | planned; CGAL, EOLYMP |
| `082-collision_detection.hpp` | Esoteric | gjkDistance (convex shapes given by support functions, 2D and 3D, witness points); epaPenetrationDepth (expanding polytope algorithm after GJK) | planned; HDCG, NTNU |

## Delaunay and Voronoi

| Header | Tier | Operations | Status |
|---|---|---|---|
| `031-delaunay.hpp` | Advanced | delaunay (divide and conquer); delaunayIncremental; Delaunay: triangles, adjacency, locate, insert; delaunayConvexPolygon (convex-position input); voronoiLocate (ordinary Voronoi; vertex, edge or face) | planned; KACTL, CPA, MAS, OI, CGAL, BENQ, BCW, BOJ |
| `032-voronoi.hpp` | Advanced | voronoiFromDelaunay; Voronoi: cells, clip (bounding box), nearestSite, locate (vertex, edge or face), adjacency; largestEmptyCircle (bounded domain); fortuneSweep | planned; CPA, CGAL, MEHTASAHNI, NTNU, BOJ, JHUI |
| `069-natural_neighbour.hpp` | Esoteric | naturalNeighbourCoordinatesApprox | planned; CGAL, HDCG, NTNU |
| `045-constraineddelaunay.hpp` | Esoteric | refine (Ruppert, minimum angle, termination contract) | planned; CGAL, DEBERG, HDCG, NTNU |
| `046-weighted_voronoi.hpp` | Esoteric | farthestSiteVoronoi; convexPolygonEdgeVoronoi (medial axis of a convex polygon, O(n log n)); kNearestSites (point location in orderKVoronoi, O(log n + k) worst case) | planned; CGAL, OROURKE, DEBERG, HDCG, NTNU, LEETCODE, HDU, MAS |

## Arrangements and Point Location

| Header | Tier | Operations | Status |
|---|---|---|---|
| `033-linearrangement.hpp` | Advanced | Arrangement: vertices, edges, faces, buildLines, buildSegments, overlay, toPlanarGraph; snapRounding; hotPixels | planned; CGAL, CPA, ITMO, SPAGHETTI |
| `034-pointlocation.hpp` | Advanced | LocationResult: face, edge; pointLocationOffline (sweep); SlabLocator: build, locate (persistent), rayShootUp, rayShootDown; TrapezoidalMap: build (randomized incremental), locate, rayShootUp, rayShootDown; KirkpatrickLocator (triangulated subdivision, deterministic O(n) build): build, locate; EntropyLocator (distribution-sensitive, expected query O(H + 1) for a known query distribution): build, locate | planned; CPA, CGAL, OROURKE, MEHTASAHNI, DEBERG, HDCG, ITMO |

## Visibility and Motion Planning

| Header | Tier | Operations | Status |
|---|---|---|---|
| `035-visibilitypolygon.hpp` | Advanced | visibilityPolygon (point in simple polygon, Joe–Simpson, O(n)); visibilityPolygonTriangulated (expansion); boundaryPointVisibility; visibilityAmongObstacles (point, disjoint polygons in the open plane) | planned; CGAL, HDCG, NTNU |
| `039-visibilitygraph.hpp` | Esoteric | visibilityGraph (polygon obstacles, Lee rotational sweep, O(n^2 log n)); visibilityGraphOutputSensitive (Ghosh–Mount); tangentVisibilityGraph (bitangent edges only); shortestPathAmongObstacles (visibility graph + Dijkstra); shortestPathAmongObstaclesContinuous (continuous Dijkstra, Hershberger–Suri, O(n log n)); pathHomotopyClass (reduced crossing word with obstacle rays; equal words mean homotopic paths) | planned; CGAL, HDCG, DEBERG, YUKI, ITMO, BOJ |
| `089-motion_planning.hpp` | Esoteric | freeSpace (translating convex polygon among polygonal obstacles: Minkowski sums of obstacles and the reflected robot, then their union); translationalMotionPlan (trapezoidal-map road map of the free space, O(n log n) for a point robot); armReachable (n-link planar arm: reach annulus test and a configuration via the 2-link reduction, O(n)); translationalShortestPath (convex robot among polygonal obstacles: visibility graph of the free space from freeSpace, Dijkstra); maxEscapeDisk (largest disk escaping point obstacles) | planned; DEBERG, OROURKE, HDCG, ITMO, ATCODER, LUOGU, BOJ |

## Curves and Surfaces

| Header | Tier | Operations | Status |
|---|---|---|---|
| `073-surface_reconstruction.hpp` | Esoteric | PoissonFunctionApprox: evaluate; poissonReconstructionApprox; crust (curve reconstruction, Amenta–Bern–Eppstein) | planned; CGAL, EOA, HDCG, NTNU |
| `074-polygon_mesh_processing.hpp` | Esoteric | meshesIntersect; faceNormalsApprox, vertexNormalsApprox; isotropicRemeshingApprox; catmullClarkSubdivideApprox; meshSimplifyApprox (Garland–Heckbert quadric edge collapse, target face count); meshParameterizeApprox (Tutte barycentric, convex boundary); meshParameterizeLscmApprox (least-squares conformal, free boundary) | planned; CGAL, HDCG, ALGOWIKI, NTNU |
| `044-algebraic_geometry.hpp` | Esoteric | CircularArc2: ctor (three points); Bezier2: ctor (control points), evaluate; BSpline2: ctor (degree, knots, control points), evaluate (de Boor); ellipseFromFivePoints (area); ellipseLineIntersection (axis-aligned ellipse) | planned; CGAL, HDCG, TAOCP, QOJ, NTNU, BOJ, NERC, PE |
| `052-curve_distance.hpp` | Esoteric | simplifyPolyline (Douglas–Peucker); simplifyPolylinePathHull (Hershberger–Snoeyink, O(n log n)) | planned; CGAL, BOOST, HDCG, NTNU |

## Other Geometry

| Header | Tier | Operations | Status |
|---|---|---|---|
| `040-kinetic_geometry.hpp` | Esoteric | MovingPoint: position (linear motion); collisionTimeExact (rational); kineticTournament (extremum maintenance) | planned; CGAL, MEHTASAHNI, CF, OI, KOO, JHUI, MAS, ITMOTB |
| `080-geometry_problems.hpp` | Esoteric | projectileMotionApprox (launch velocities from the origin through a target point, speed v and gravity g; 0, 1 or 2 solutions); rectangleInRectangle (fit with rotation allowed, closed-form Carver condition, exact on integral sides) | planned; BEET, TRUNG, ALGOWIKI, EOA, BOJ |
| `081-polyomino_enumeration.hpp` | Esoteric | polyominoCount (fixed, free and one-sided, sizes 1..n; Redelmeier); polyominoAll (fixed, free or one-sided; canonical cell lists) | planned; HDCG, LUOGU, ATCODER, OI |
| `086-gis_algorithms.hpp` | Esoteric | flowAccumulation (D8 flow directions and accumulation on a grid DEM); pointLabelPlacement (two positions per point, 2-SAT) | planned; HDCG, ATCODER, BOJ, POJ |
