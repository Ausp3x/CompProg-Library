# 03 Geometry — Sources

This list names the sources that were read for this folder, with the date and what each one gave. Open it to see where an operation comes from, or to check what was really read. What was left out, with the reasons, is in [00-notes.md](00-notes.md).

Each dated section is one reading, oldest first. Sweep means here a search of many contest sites and libraries for missing operations. A short name in capitals, such as `KACTL`, is a key. It stands for one source, which [09-sources.md](../../00-Guidelines/09-sources.md) names under Source Keys. A number such as `012` is a row of the folder's [inventory](../00-index.md). `Filed Copy` names the saved file under `95-Resources`.

## Source Keys

The keys are the library's (`00-Guidelines/09-sources.md`, Source Keys). CGAL is a reference there: it informs contracts and adds no operation. This folder read under these keys as follows:

| Key | What Was Read |
|---|---|
| HIGHNAM85, KIMROTE16 | the URLs under [Fetched 2026-11-08 (Omission Sweep)](#fetched-2026-11-08-omission-sweep) |
| CL86, GR13, WANG22, HPM05, MEGIDDO83, OAMB86, STVWE95, ROTE19, BPR17, GUTING84, AST94, SCHIEBER98, CP10 | the table under [Fetched 2026-10-19 (GE05/GE27/GE44 Round-3 Audit Sources)](#fetched-2026-10-19-ge05ge27ge44-round-3-audit-sources) |
| WANG22, HPM05, MEGIDDO83, OAMB86, STVWE95 | also the pages of the local copies under [Fetched 2026-11-22 (Source Check)](#fetched-2026-11-22-source-check) |

## Read 2026-09-27 (Inventory Audit)

The 2026-09-27 cross-library audit ([2026-09-27-inventory-audit.md](../../00-Guidelines/History/2026-09-27-inventory-audit.md), metadata in [research-sources.json](../../00-Guidelines/Ledgers/research-sources.json)) inspected catalogs, selected API/comments and named paper abstracts. Package-level provenance for the verified rows (KACTL PDF pp. 16–20, Stanford notebook pp. 6–7, cp-algorithms hull/area/Pick/closest-pair/circle pages, KACTL CircleTangents/HullDiameter/ClosestPair, CGAL min_quadrilateral_2, MathWorld circle/triangle pages, Kahan's needle-triangle paper) is recorded with read scope in the per-header evidence documents [001-point.md](001-point.md) through [009-triangle.md](009-triangle.md). Items not adopted are in [00-notes.md](00-notes.md#2026-09-27-audit-not-adopted).

## Fetched 2026-10-06 (Catalog Sweep)

| Source | URL | Used For |
|---|---|---|
| Library Checker geo problems (repository listing; the SPA home page did not render) | https://github.com/yosupo06/library-checker-problems/tree/master/geo | all_furthest_neighbors, closest_pair, convex_layers, count_points_in_triangle, euclidean_mst, furthest_pair, manhattanmst, minimum_enclosing_circle, sort_points_by_argument, static_convex_hull mapped to rows 29, 05, 20, 22, 07, 21, 14, 01, 04 |
| cp-algorithms index | https://cp-algorithms.com/ | Geometry section: line/segment/circle intersections, tangents, union of segments, convex polygon O(log n), Minkowski, Pick, non-lattice polygon lattice points, hull, sweep intersection, planar faces, point location, closest pair, Delaunay/Voronoi, vertical decomposition, half-plane S&I, Manhattan distance, minimum enclosing circle |
| KACTL geometry directory | https://github.com/kth-competitive-programming/kactl/tree/main/content/geometry | Angle, CirclePolygonIntersection, PolygonCut, PolygonUnion, LineHullIntersection, PointInsideHull, kdTree, sphericalDistance, 3dHull, PolyhedronVolume, FastDelaunay, ManhattanMST, linearTransformation |
| OI Wiki geometry index | https://oi-wiki.org/geometry/ | 2D/3D basics, distance, Pick, triangulation, hull, sweep line, calipers, half-plane, closest pair, randomized incremental, enclosing circle, inversion |
| OI Wiki distance | https://oi-wiki.org/geometry/distance/ | Manhattan/Chebyshev conversion and L1 diameter (row 21) |
| OI Wiki inversion | https://oi-wiki.org/geometry/inverse/ | invertPoint/invertCircle/invertLine and Apollonius reduction (row 24) |
| Nyaan library index | https://nyaannyaan.github.io/library/ | geometry/circle, geometry-base, integer-geometry, line, polygon, segment |
| Nyaan circle.hpp, integer-geometry.hpp, polygon.hpp | https://nyaannyaan.github.io/library/geometry/circle.hpp (and sibling pages) | intersect/crosspoint, ArgumentSort, LowerHull/UpperHull, contains_polygon, contains_convex, convex_polygon_diameter |
| maspypy library index | https://maspypy.github.io/library/ | geo/ and geo3d/ files: angle_sort, apollonian_circle, closest_pair, convex_layers, convex_polygon, convex_polygon_dp_order, convex_polygon_union_area, count_points_in_triangles, delaunay (incl. convex polygon variant), dynamic_upper_hull, furthest_pair, incremental_convex_hull, lower_convex_hull_segtree, manhattan_mst, manhattan_nns, max_norm_sum, min_slope_sum, minimum_enclosing_circle, minkowski_sum, perpendicular_bisector, pick_formula, polygon_triangulation, range_closest_pair_query, rotating_swaps |
| maspypy convex_polygon.hpp | https://maspypy.github.io/library/geo/convex_polygon.hpp | side, min_dot/max_dot, visible_range, boundary_cross_line, area_between, left_area (row 15 operations) |
| ei1333 library index | https://ei1333.github.io/library/ | geometry/ files: angle, convex-layers, convex_polygon_contains/cut/diameter, cross_point_cc/cl/cs/ll, distance_ll/lp/pp/sp/ss, is_intersect_*, is_orthogonal, is_parallel, common_area_cp |
| suisen library index | https://suisen-cp.github.io/cp-library-cpp/ | geom/ (closest_pair, convex_hull, geometry, geometry3d, segment_intersections) and integral_geom/ (farthest_pair, convex_hull_inclusion, inclusion, sort_points_by_argument) |
| suisen geometry.hpp, geometry3d.hpp | https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry.hpp (and geometry3d.hpp) | excircles, tangent_num, convex_cut, intersection_area; 3D dist/projection/on_triangle/cross_point |
| hitonanode library index and geometry.hpp | https://hitonanode.github.io/cplib-cpp/ and https://hitonanode.github.io/cplib-cpp/geometry/geometry.hpp | point2d_w_error, point3d, problem_of_apollonius, sort_by_argument, triangle; convex_cut, open-segment intersection |
| tko919 library index, Enclosing.hpp, geometry.hpp | https://tko919.github.io/library/ (and Geometry/Enclosing.hpp, Geometry/geometry.hpp) | Enclosing (Welzl), HalfplaneIntersection, Cut, Closest, InterArea, UnionArea, tangent |
| noshi91 library index | https://noshi91.github.io/Library/ | no geometry directory |
| AtCoder Library docs | https://atcoder.github.io/ac-library/production/document_en/ | no geometry module |
| CSES problem set | https://cses.fi/problemset/ | Geometry section: point location test, segment intersection, polygon area, point in polygon, polygon lattice points, minimum Euclidean distance, convex hull, maximum/all Manhattan distances, intersection points, line segments trace I/II, lines and queries I/II, area of rectangles, robot path |
| CGAL package overview | https://doc.cgal.org/latest/Manual/packages.html | Contest-relevant packages: kernels, 2D/3D/dD hulls, polygons (partition, straight skeleton, Minkowski, polyline simplification, Fréchet, visibility), arrangements/envelopes, triangulations (2D/3D, constrained, alpha shapes), Voronoi (segment, L-infinity, Apollonius), spatial searching, bounding volumes/optimization, kinetic data structures |
| Shewchuk robust predicates | https://www.cs.cmu.edu/~quake/robust.html | orient2d/orient3d/incircle (`sideOfOrientedCircle`)/insphere families, extended-precision register caveat (row 36) |

## Fetched 2026-10-07 (GE01 Completeness Sweep)

| Source | URL | Used For |
|---|---|---|
| KACTL Point.h, Point3D.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point.h, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point3D.h | `unitApprox` (`unit`), `argApprox` (`angle`) |
| maspypy geo/base.hpp | https://maspypy.github.io/library/geo/base.hpp | `argApprox` (`angle`), `canonicalLine` (`normalize`) |
| Nyaan geometry-base.hpp | https://nyaannyaan.github.io/library/geometry/geometry-base.hpp | `argApprox` (`arg`) |
| suisen geom/geometry.hpp | https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry.hpp | `argApprox` (`arg`) |
| cp-algorithms, segment to line | https://cp-algorithms.com/geometry/segment-to-line.html | `canonicalLine` integer normalization |
| ei1333 line.hpp, ccw.hpp | https://ei1333.github.io/library/geometry/line.hpp, https://ei1333.github.io/library/geometry/ccw.hpp | line equation form; five-way `ccw` |
| KACTL PolygonCut.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/PolygonCut.h | `polygonCutApprox` (keeps the left side here, KACTL keeps the right) |
| maspypy geo/convex_hull.hpp, suisen geom/convex_hull.hpp | https://maspypy.github.io/library/geo/convex_hull.hpp, https://suisen-cp.github.io/cp-library-cpp/library/geom/convex_hull.hpp | `convexHullIndices` (index-returning hull) |
| maspypy geo/polygon.hpp, inside_polygon.hpp | https://maspypy.github.io/library/geo/polygon.hpp, https://maspypy.github.io/library/geo/inside_polygon.hpp | row 30 `segmentInPolygon`, `polygonLineIntersection` |
| CGAL Convex_hull_2 reference | https://doc.cgal.org/latest/Convex_hull_2/group__PkgConvexHull2Ref.html | `convexHullMelkman`; `lowerHull`, `upperHull` |

## Fetched 2026-10-07 (GE02 Completeness Sweep)

| Source | URL | Used For |
|---|---|---|
| CP-Algorithms, nearest points; OI Wiki nearest points | https://cp-algorithms.com/geometry/nearest_points.html, https://oi-wiki.org/geometry/nearest-points/ | `closestPair3` (divide and conquer); `minimumPerimeterTriangleApprox`; `closestPairRandomized` |
| maspypy geo/closest_pair.hpp; suisen geom/closest_pair.hpp | https://maspypy.github.io/library/geo/closest_pair.hpp, https://suisen-cp.github.io/cp-library-cpp/library/geom/closest_pair.hpp | `closestPairRandomized` (expected linear), `closestPairApprox` (floating) |
| AOJ CGL_7_A, Nyaan geometry/circle.hpp | https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_7_A, https://nyaannyaan.github.io/library/geometry/circle.hpp | `circleRelation` (4, 3, 2, 1, 0 common tangents) |
| ei1333 geometry/circle.hpp | https://ei1333.github.io/library/geometry/circle.hpp | `circleSegmentIntersectionApprox` (`cross_point_cs`), circle-line/circle-circle cross-checks |
| maspypy geo/apollonian_circle.hpp | https://maspypy.github.io/library/geo/apollonian_circle.hpp | row 24 `apollonianCircle` (ratio locus) |
| maspypy geo/furthest_pair.hpp; Library Checker furthest_pair | https://maspypy.github.io/library/geo/furthest_pair.hpp, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/furthest_pair/task.md | `farthestPair` (point-cloud wrapper with original indices) |
| Toussaint 1983, Solving geometric problems with the rotating calipers; Wikipedia, Rotating calipers | https://www.cs.swarthmore.edu/~adanner/cs97/s08/pdf/calipers.pdf, https://en.wikipedia.org/wiki/Rotating_calipers | two-polygon calipers problems (rows 04, 11, 17, 25, 53 and 76) |
| CGAL Aff_transformation_2 | https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Aff__transformation__2.html | exact rational transforms (`Affine2`); line and direction images, map equality and the exact `is*` predicates (added by the GE02 follow-ups, user decision 2026-11-27) |

## Fetched 2026-10-07 (GE23 Completeness Sweep)

| Source | URL | Used For |
|---|---|---|
| CGAL Kernel global functions (`angle`, `compare_angle`) | https://doc.cgal.org/latest/Kernel_23/group__kernel__global__function.html | `Triangle2::angleKind` (exact acute/right/obtuse classification) |
| suisen geom/geometry.hpp; hitonanode geometry/triangle.hpp | https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry.hpp, https://hitonanode.github.io/cplib-cpp/geometry/triangle.hpp | centroid, orthocenter and excenters (already in the row); incenter and circumcenter through row 06 `incircleApprox` and `circumcircleApprox` |
| ei1333 geometry/angle.hpp; OI Wiki 2D geometry | https://ei1333.github.io/library/geometry/angle.hpp, https://oi-wiki.org/geometry/2d/ | vertex angles (`TriangleApprox::angles`) |
| CGAL Triangle_2; KACTL geometry listing; maspypy triangle_area.hpp | https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Triangle__2.html, https://github.com/kth-competitive-programming/kactl/tree/main/content/geometry, https://maspypy.github.io/library/geo/triangle_area.hpp | `Triangle2::orient`, `Triangle2::locate`, `TriangleApprox::transform`; no further triangle operations |

## Fetched 2026-10-10 (GE03/GE24/GE25 Completeness Sweep)

Five `@researcher` passes: one each for rows 10, 11, 16 and 17, and one for the Lee–Preparata case analysis. Decisions are in [00-notes.md](00-notes.md#ge03ge24ge25-completeness-decisions-2026-10-10).

| Source | URL | Used For |
|---|---|---|
| cp-algorithms half-plane intersection; OI Wiki 半平面交; tko919 geometry.hpp and FracCoord.hpp | https://cp-algorithms.com/geometry/halfplane-intersection.html, https://oi-wiki.org/geometry/half-plane/, https://tko919.github.io/library/Geometry/geometry.hpp | Row 10: deque conventions, same-direction handling, coefficient constructor (not adopted), box helper (not adopted) |
| CGAL Nef_2 | https://doc.cgal.org/latest/Nef_2/index.html | Row 10: symbolic infimaximal box (contrast with exact unbounded kinds) |
| Preparata & Shamos, Section 7.2.6 (book pp. 299–306) | https://www.cs.kent.edu/~dragan/CG/CG-Book.pdf | Row 10: `polygonKernelLinear` case analysis and linear-bound argument |
| Bornstein & Bruckstein (Pattern Recognition 24(11), 1991); Schuierer (Nordic J. Computing 1, 1994) | https://freddy.cs.technion.ac.il/wp-content/uploads/2018/01/finding-the-kernel-of-planar-shapes.pdf, https://www.cs.helsinki.fi/njc/njc1_papers/number4/paper4.pdf | Row 10: existence of the wrap test and turning-angle conditions (the 6π guard here is derived independently) |
| cp-algorithms Minkowski sum; maspypy geo/minkowski_sum.hpp; OI Wiki convex hull (闵可夫斯基和); CGAL Minkowski_sum_2 | https://cp-algorithms.com/geometry/minkowski.html, https://maspypy.github.io/library/geo/minkowski_sum.hpp, https://oi-wiki.org/geometry/convex-hull/, https://doc.cgal.org/latest/Minkowski_sum_2/index.html | Row 11: edge merge, start conventions, family sums (CF 87E), nonconvex sums (`minkowskiSumReducedConvolution`; convex decomposition not adopted) |
| KACTL CirclePolygonIntersection.h; ei1333 common_area_cp.hpp; AOJ CGL_7_H; CGAL Boolean_set_operations_2 | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/CirclePolygonIntersection.h, https://ei1333.github.io/library/geometry/common_area_cp.hpp, https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_7_H, https://doc.cgal.org/latest/Boolean_set_operations_2/index.html | Row 16: fan decomposition; region-valued disk ∩ polygon (row 30 `diskPolygonIntersectionApprox`) |
| Wikipedia rotating calipers; CGAL Polytope_distance_d and do_intersect | https://en.wikipedia.org/wiki/Rotating_calipers, https://doc.cgal.org/latest/Polytope_distance_d/index.html, https://doc.cgal.org/latest/Boolean_set_operations_2/group__boolean__do__intersect.html | Row 17: `convexPolygonMaxDistance`, `widestSeparatingStripApprox`, `commonTangents`; closed versus open intersection semantics |

## Fetched 2026-10-18 (GE05/GE27/GE44 Completeness Sweep)

Five `@researcher` passes, one each for rows 13, 14, 15, 19 and 54. Decisions are in [00-notes.md](00-notes.md#ge05ge27ge44-completeness-decisions-2026-10-18). Pages that failed to load are listed as such.

| Source | URL | Used For |
|---|---|---|
| OI Wiki 扫描线; cp-algorithms segment union length | https://oi-wiki.org/geometry/scanning/, https://cp-algorithms.com/geometry/length-of-segments-union.html | Row 13: area and perimeter sweeps (POJ 1177), 1D union |
| CSES 1740, 1741, 1742; AOJ CGL_6_A, DSL_4_A, DSL_5_B | https://cses.fi/problemset/task/1740, https://cses.fi/problemset/task/1741, https://cses.fi/problemset/task/1742, https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_6_A&lang=en | Row 13: orthogonal counts (touching semantics), union area; Robot Path (row 12 `firstSelfIntersection`) |
| Library Checker area_of_union_of_rectangles task | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/area_of_union_of_rectangles/task.md | Row 13: `rectangleUnionArea` |
| maspypy ds/rectangle_union.hpp, ds/incremental_rectangle_union.hpp, other/cuboid_union_volume.hpp; ei1333 union-rectangle.hpp; hitonanode integer_segments.hpp; suisen geom/segment_intersections.hpp | https://maspypy.github.io/library/ds/rectangle_union.hpp, https://maspypy.github.io/library/ds/incremental_rectangle_union.hpp, https://maspypy.github.io/library/other/cuboid_union_volume.hpp, https://ei1333.github.io/library/structure/others/union-rectangle.hpp, https://hitonanode.github.io/cplib-cpp/utilities/integer_segments.hpp, https://suisen-cp.github.io/cp-library-cpp/library/geom/segment_intersections.hpp | Row 13: union area; `IncrementalRectangleUnion`; 3D union volume (row 58 `boxUnionVolume`); integer coverage reading; closed orthogonal count |
| Barbay, Pérez-Lantero, Rojas-Ledesma, depth distribution | https://arxiv.org/abs/1705.10022 | All-depth distribution bound (row 58) |
| Library Checker minimum_enclosing_circle (task, checker, reference solution) | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/task.md, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/sol/correct.cpp | Row 14: exact predicates, every point on the circle (`locate`) |
| KACTL MinimumEnclosingCircle.h; cp-algorithms enclosing circle; OI Wiki random incremental; maspypy minimum_enclosing_circle; tko919 Enclosing.hpp | https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/MinimumEnclosingCircle.h, https://cp-algorithms.com/geometry/enclosing-circle.html, https://oi-wiki.org/geometry/random-incremental/, https://maspypy.github.io/library/geo/minimum_enclosing_circle.hpp, https://tko919.github.io/library/Geometry/Enclosing.hpp | Row 14: three-loop form, epsilon versus exact predicates |
| CGAL Bounding_volumes, Min_circle_2, Min_sphere_of_spheres_d | https://doc.cgal.org/latest/Bounding_volumes/index.html, https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__circle__2.html, https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__sphere__of__spheres__d.html | Row 14: exact bounded side and support; circles of circles (row 57); p-centres (row 21 `rectangularPCenter`) |
| KACTL LineHullIntersection.h, PointInsideHull.h; cp-algorithms point in convex polygon | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/LineHullIntersection.h, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/PointInsideHull.h, https://cp-algorithms.com/geometry/point-in-convex-polygon.html | Row 15: line intersection results, fan location |
| maspypy geo/convex_polygon.hpp; ei1333 convex_polygon_contains, convex_polygon_cut; hitonanode geometry.hpp; Nyaan polygon.hpp | https://maspypy.github.io/library/geo/convex_polygon.hpp, https://ei1333.github.io/library/geometry/convex_polygon_contains.hpp, https://ei1333.github.io/library/geometry/convex_polygon_cut.hpp, https://hitonanode.github.io/cplib-cpp/geometry/geometry.hpp, https://nyaannyaan.github.io/library/geometry/polygon.hpp | Row 15: `side`, `min_dot`/`max_dot`, `visible_range`, `boundary_cross_line`, `area_between`, `left_area`, `O(n)` cuts |
| CGAL Inscribed_areas; AKMSW (SMAWK applications); Keikha et al. 1705.11035; Kallus 1706.03049; Jin et al. 1707.04071; Rote 1905.11203 | https://doc.cgal.org/latest/Inscribed_areas/group__PkgInscribedAreasRef.html, https://hcsoso.github.io/teaching/topology-f21/papers/SMAWK.pdf, https://arxiv.org/abs/1705.11035, https://arxiv.org/html/1706.03049, https://arxiv.org/abs/1707.04071, https://arxiv.org/html/1905.11203v1 | Row 15: k-gon bounds, the Dobkin–Snyder flaw, linear triangle and quadrilateral algorithms; enclosing triangles (row 57) |
| cp-algorithms lattice points; cp-algorithms continued fractions; OI Wiki 类欧几里得 and Pick | https://cp-algorithms.com/geometry/lattice-points.html, https://cp-algorithms.com/algebra/continued-fractions.html, https://oi-wiki.org/math/number-theory/euclidean/, https://oi-wiki.org/geometry/pick/ | Row 19: per-edge floor sums, boundary treatment, lattice hull under a line (not adopted) |
| maspypy convex/lattice_point_count.hpp, lattice_point_sum_polynomial.hpp, nt/convex_floor_sum.hpp; Nyaan enumerate-convex.hpp; 259-momone blog | https://maspypy.github.io/library/convex/lattice_point_count.hpp, https://maspypy.github.io/library/convex/lattice_point_sum_polynomial.hpp, https://maspypy.github.io/library/nt/convex_floor_sum.hpp, https://nyaannyaan.github.io/library/math/enumerate-convex.hpp, https://259-momone.hatenablog.com/entry/2021/07/25/025655 | Row 19: halfplane counts; Stern–Brocot hull walks (not adopted); polynomial sums (`latticePolynomialSumInHalfplanePolygon`) |
| AtCoder ABC191 D; sethigris/gauss-circle | https://atcoder.jp/contests/abc191/tasks/abc191_d, https://github.com/sethigris/gauss-circle | Row 19: rational-centre disk task; origin hull walk |
| USACO Guide LeetCode 1453 solution; arXiv 1312.0389; arXiv 2509.16008 | https://usaco.guide/problems/lc-maximum-number-of-darts-inside-of-a-circular-dartboard/solution, https://arxiv.org/html/1312.0389v1, https://arxiv.org/html/2509.16008 | Row 54: floating angular sweep and tie rule; `O(n^2)` bound and variants (row 56) |
| CGAL Spatial_searching; OI Wiki nearest points; maspypy geo/closest_pair.hpp | https://doc.cgal.org/latest/Spatial_searching/index.html, https://oi-wiki.org/geometry/nearest-points/, https://maspypy.github.io/library/geo/closest_pair.hpp | Row 54: fixed-radius search ownership (row 28), grid hashing |
| Failed fetches | LeetCode 1453 (HTTP 403), poj.org 1981 (refused), min-25 blog (404), QOJ 6188 (403), Springer BF02574380 (login) | Statements of those pages are not relied on |

## Fetched 2026-10-19 (GE05/GE27/GE44 Re-audit Sources)

Two `@researcher` passes: k-gon interleaving (row 15) and output-sensitive contours (row 13). Decisions are in [00-notes.md](00-notes.md#ge05ge27ge44-re-audit-decisions-2026-10-19).

| Source | URL | Used For |
|---|---|---|
| Keikha, Löffler, Mohades, Urhausen, van der Hoog, arXiv 1705.11035 v1 and v2; arXiv 1708.00681 | https://arxiv.org/pdf/1705.11035v2, https://arxiv.org/pdf/1705.11035v1, https://arxiv.org/pdf/1708.00681 | Row 15: the 9- and 16-vertex counterexamples; Lemma 8 (Boyce Lemma 2.2) treated as valid; the flaw placed in the rooted seed |
| Aggarwal, Klawe, Moran, Shor, Wilber, Algorithmica 2 (1987), §6.1 | https://hcsoso.github.io/teaching/topology-f21/papers/SMAWK.pdf | Row 15: Facts 1 and 2, the constrained root recursion, SMAWK |
| Jin, Zhu, Luo, arXiv 1707.04071 | https://arxiv.org/pdf/1707.04071v1 | Row 15: restatement of rooted interleaving (not relied on); v7 is relied on since round 3, see below |
| Güting, Acta Informatica 21 (1984) 271–291 | https://radhesh-sarma.github.io/DAA_Assignment/assets/Guting%20paper.pdf | Row 13: `rectangleUnionBoundaryGuting` |
| Preparata & Shamos, Computational Geometry, §8.5 | https://www.cs.kent.edu/~dragan/CG/CG-Book.pdf | Row 13: the Lipski–Preparata contour sweep |
| mayoff/RectangleContour; gopchandani/union_of_rectangles | https://github.com/mayoff/RectangleContour, https://github.com/gopchandani/union_of_rectangles | Row 13: survey of implementations (Lipski–Preparata) |
| Failed fetches | Boyce et al. SIAM and ACM PDFs (403), ResearchGate (403), Güting J. Algorithms 1984 (paywalled), Lipski–Preparata full text (2-page preview only) | Not relied on; Boyce et al. was read in round 3 from a copy the user supplied, see below |

## Fetched 2026-10-19 (GE05/GE27/GE44 Round-3 Audit Sources)

Five `@researcher` passes compared every operation of rows 13, 14, 15, 19 and 54 (and Mathematics `floorSumWide`) with the best known bounds; decisions are in [00-notes.md](00-notes.md#ge05ge27ge44-round-3-decisions-2026-10-19). Paper keys used in the new planned rows:

| Key | Source | Read | Used For |
|---|---|---|---|
| CL86 | Chazelle, Lee, On a circle placement problem, Computing 36 (1986) | https://www.cs.princeton.edu/~chazelle/pubs/CirclePlacement.pdf (pp. 1–3) | `56` O(n^2) maximum points in a disk |
| GR13 | Ghasemalizadeh, Razzazi, output-sensitive covering of many points, arXiv 1312.0389 | https://arxiv.org/abs/1312.0389 | `56` O(n K) and two-disk coverage |
| WANG22 | Wang, unit-disk range searching, arXiv 2204.08992 | abstract (2026-10-19); [local copy](#fetched-2026-11-22-source-check) | `56` batched unit-disk counting |
| HPM05 | Har-Peled, Mazumdar, smallest k-enclosing circle, Algorithmica 41 (2005) | not fetched (2026-10-19); [local copy](#fetched-2026-11-22-source-check) | `56` smallest disk covering k points (research first) |
| MEGIDDO83 | Megiddo, linear-time linear programming in R^3 and related problems, SIAM J. Comput. 12 (1983) | not fetched; Wikipedia (2026-10-19): https://en.wikipedia.org/wiki/Smallest-circle_problem; [local copy](#fetched-2026-11-22-source-check) | `57` deterministic linear enclosing circle |
| OAMB86 | O'Rourke, Aggarwal, Maddila, Baldwin, minimal enclosing triangles, J. Algorithms 7 (1986) | not fetched (2026-10-19); [local copy](#fetched-2026-11-22-source-check) | `57` minimum enclosing triangle (research first) |
| STVWE95 | Schwarz, Teich, Vainshtein, Welzl, Evans, minimal enclosing parallelogram, SoCG 1995 | not fetched (2026-10-19); [local copy](#fetched-2026-11-22-source-check) | `57` minimum enclosing parallelogram (now row `07`, notes) |
| ROTE19 | Rote, largest contained quadrilateral and smallest enclosing parallelogram, arXiv 1905.11203 | https://arxiv.org/pdf/1905.11203 (pp. 1–3, 8–10) | `15` linear quadrilateral; `57` parallelogram (Appendix A; now row `07`, notes) |
| BPR17 | Barbay, Pérez-Lantero, Rojas-Ledesma, depth distribution in high dimensions, arXiv 1705.10022 | https://arxiv.org/html/1705.10022v3 | `58` all-depth distribution, O(n^1.5 log n) in 2D |
| GUTING84 | Güting, contour sweep with a contracted segment tree, J. Algorithms (1984) | search snippets only (ScienceDirect 403) | `58` linear-memory contour (obtain the paper first) |
| AST94 | Aggarwal, Schieber, Tokuyama, minimum-weight k-link paths with the concave Monge property, DCG (1994) | https://researchwith.njit.edu/en/publications/finding-a-minimum-weight-k-link-path-in-graphs-with-monge-propert/ | `59` large-k inscribed polygons (check that area weights qualify; they are not Monge, see 015-convex_polygon_query.md) |
| SCHIEBER98 | Schieber, k-link paths with the concave Monge property, J. Algorithms 29 (1998) | https://researchwith.njit.edu/en/publications/computing-a-minimum-weight-k-link-path-in-graphs-with-the-concave/ | `59` |
| CP10 | Chan, Pătraşcu, counting inversions, offline orthogonal range counting, and related problems, SODA 2010; transdichotomous point location (arXiv 1010.1948) | https://people.csail.mit.edu/mip/papers/invs/paper.pdf (pp. 1–4), https://arxiv.org/abs/1010.1948 | `60` word-RAM bounds |
| — | Boyce, Dobkin, Drysdale, Guibas, Finding extremal polygons, STOC 1982, pp. 282–289 | copy supplied by the user (all pages read) | Row 15: Lemmas 2.1–2.3 and the crossing transform (pp. 284–285), the non-interleaving rooted optima (Fig. 10) and the Dobkin–Snyder pentagon (Fig. 12) |
| — | Jin, Zhu, Luo, Maximal area triangles in a convex polygon, arXiv 1707.04071 v7 | https://arxiv.org/pdf/1707.04071v7 (pp. 1–12, 17–22, 29–34, 37–48, read by `@researcher`) | Row 15: `maxAreaInscribedTriangle` (Algorithms 1, 3 and 4, Lemmas 2, 6 and 22) |
| CGAL | Min_sphere_of_spheres_d | https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__sphere__of__spheres__d.html | `57` enclosing circle of circles |
| — | Welzl, Smallest enclosing disks (balls and ellipsoids), 1991 | https://www.stsci.edu/~RAB/Backup%20Oct%2022%202011/f_3_CalculationForWFIRSTML/Bob1.pdf (pp. 359–368) | Row 14: expected-linear analysis, move-to-front, Table 1 |
| — | Smolik, Skala, 2022 | https://informatica.vu.lt/journal/INFORMATICA/article/1251/text | Row 14: extreme-point seeding (measured, not adopted) |
| — | Thomas, Integer Hulls of Rational Polyhedra (Theorem 8.2, Meyer) | https://sites.math.washington.edu//~thomas/teaching/m583_s2008_web/berlinnotes.pdf (pp. 27–29) | Row 19: unbounded lattice counts are 0 or infinite |
| — | Sladkey, arXiv 1206.3369 | https://arxiv.org/abs/1206.3369 | Row 19: log-free hull walk for the hyperbola (not used; no circle proof) |
| — | Mount, lecture notes (fixed-radius grid) | https://graphics.stanford.edu/courses/cs268-09-winter/manuals/davidmount-754lects.pdf (pp. 6–9) | Row 54: output-sensitive grid bound |

## Fetched 2026-11-08 (Omission Sweep)

Scope `02`–`07` (SUP23); decisions are in the rows, the folder notes (Omission Sweep 2026-11-08) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://doc.cgal.org/latest/Convex_hull_2/group__PkgConvexHull2Functions.html | 04: `convexHullMelkman`, `convexHullJarvis` |
| https://doc.cgal.org/latest/Convex_hull_2/group__PkgConvexHull2Ref.html | 04: `convexHullMelkman`, `convexHullJarvis` |
| https://maspypy.github.io/library/geo/convex_hull.hpp | 04: `convexHullSorted` |
| https://cp-algorithms.com/geometry/nearest_points.html | 05: `closestPairRandomized`, `closestPairApprox` |
| https://maspypy.github.io/library/geo/closest_pair.hpp | 05: `closestPairRandomized`, `closestPairApprox` |
| https://v3.api.judge.yosupo.jp/submissions?problem=closest_pair&status=AC&order=%2Btime&dedupUser=true&limit=10 | 05: `closestPairRandomized` |
| https://v3.api.judge.yosupo.jp/submissions/410745 | 05: `closestPairRandomized` |
| https://v3.api.judge.yosupo.jp/submissions/361621 | 05: `closestPairRandomized` |
| https://doc.cgal.org/latest/Bounding_volumes/index.html | 07: `minimumEnclosingParallelogram`; 21: `rectangularPCenter`; 42: `minimumEnclosingBall`; 43: `minimumAreaAnnulus`; 49: `EnclosingEllipse`, `coefficientsApprox` |
| https://doc.cgal.org/latest/Manual/packages.html | 07: `minimumEnclosingParallelogram`; 21: `rectangularPCenter`; 22: `yaoGraph`, `thetaGraph`; 28: `boxIntersections`; 41: `lowerEnvelope`, `upperEnvelope`; 42: `polytopeDistance`, `minimumEnclosingBall`; 52: `simplifyPolylineTopological`; 57: `minimumWidth3`, `minimumVolumeBoundingBox3`; 63: `SplitTree`, `ctor`; 66: `SurfaceShortestPath`, `ctor`; 67: `HullD`, `facets` |
| https://en.wikipedia.org/wiki/Chebyshev_center | 10: `chebyshevCenterLpApprox` |
| https://cp-algorithms.com/geometry/halfplane-intersection.html | 10: `chebyshevCenterLpApprox`, `halfplaneIntersectionSorted` |
| https://en.wikipedia.org/wiki/Bentley%E2%80%93Ottmann_algorithm | 12: `reportIntersectionsNaive`; 61: `reportIntersectionsBalaban` |
| https://cp-algorithms.com/geometry/intersecting_segments.html | 12: `reportIntersectionsNaive`, `reportIntersections`, `countIntersections` |
| https://doc.cgal.org/latest/Surface_sweep_2/index.html | 12: `reportIntersections`, `countIntersections` |
| https://arxiv.org/abs/1705.11035 | 15: `maxAreaInscribedTriangleQuadratic` |
| https://doc.cgal.org/latest/Partition_2/index.html | 18: `optimalConvexPartition` |
| https://maspypy.github.io/library/convex/lattice_point_sum_polynomial.hpp | 19: `latticePolynomialSumInHalfplanePolygon` |
| https://maspypy.github.io/library/convex/lattice_point_count.hpp | 19: `latticePolynomialSumInHalfplanePolygon` |
| https://ei1333.github.io/library/structure/others/decremental-upper-hull.hpp | 20: `DecrementalUpperHull`, `ctor` |
| https://ei1333.github.io/library/geometry/convex-layers.hpp | 20: `DecrementalUpperHull`, `ctor` |
| https://maspypy.github.io/library/geo/convex_layers.hpp | 20: `DecrementalUpperHull`, `ctor` |
| https://arxiv.org/html/2604.00271 | 20: `DecrementalUpperHull`, `ctor`; 53: `DynamicHullLogarithmic`, `DynamicHullRebuild`, `DynamicHullBrodalJacob`, `DynamicHull`, `neighbours` |
| https://arxiv.org/abs/1902.11169 | 20: `DecrementalUpperHull`, `ctor`; 53: `DynamicHullBrodalJacob`, `DynamicHull`, `neighbours` |
| https://maspypy.github.io/library/geo/incremental_convex_hull.hpp | 20: `IncrementalHull`, `area2` |
| https://maspypy.github.io/library/geo/lower_convex_hull_segtree.hpp | 20: `HullSegtree`, `ctor` |
| https://maspypy.github.io/library/geo/dynamic_upper_hull.hpp | 20: `DynamicUpperHull`, `ctor`; 53: `DynamicHull`, `neighbours` |
| https://doc.cgal.org/latest/Bounding_volumes/group__PkgBoundingVolumesRef.html | 21: `rectangularPCenter` |
| https://cses.fi/problemset/task/3410 | 21: `ManhattanFarthest`, `insert` |
| https://cp-algorithms.com/geometry/manhattan-distance.html | 21: `ManhattanFarthest`, `insert` |
| https://en.wikipedia.org/wiki/Power_diagram | 23: `circleUnionAreaPower`; 46: `powerCellsHalfplane` |
| https://maspypy.github.io/library/geo/apollonian_circle.hpp | 24: `apollonianCircle` |
| https://doc.cgal.org/latest/Circular_kernel_3/index.html | 26: `sphereSphereIntersectionApprox`, `threeSphereIntersectionApprox`; 27: `sphericalCircleIntersectionApprox` |
| https://maspypy.github.io/library/geo3d/cross_point.hpp | 26: `intersectLines3`, `Line3`, `contains` |
| https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry3d.hpp | 26: `intersectLines3`, `Line3`, `contains` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point3D.h | 27: `toSphericalApprox`, `fromSphericalApprox` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/sphericalDistance.h | 27: `toSphericalApprox`, `fromSphericalApprox` |
| https://oi-wiki.org/ds/kdt/ | 28: `KdTree`, `insert`, `KdTree`, `farthest` |
| https://doc.cgal.org/latest/Spatial_searching/index.html | 28: `KdTree`, `farthest`, `KdTree`, `nearestIncremental` |
| https://doc.cgal.org/latest/Box_intersection_d/index.html | 28: `boxIntersections` |
| https://maspypy.github.io/library/geo/count_points_in_triangles.hpp | 29: `countPointsOnSegment` |
| https://github.com/yosupo06/library-checker-problems/tree/master/geo | 29: `angularSweep` |
| https://en.wikipedia.org/wiki/Theil%E2%80%93Sen_estimator | 29: `slopeSelection`; 60: `slopeSelectionWordRam` |
| https://people.csail.mit.edu/mip/papers/invs/paper.pdf | 29: `slopeSelection`; 60: `rectangleCountOfflineWordRam`, `boxCountOfflineWordRam`, `slopeSelectionWordRam`, `inversionCountWordRam` |
| https://maspypy.github.io/library/geo/polygon.hpp | 30: `segmentInPolygon`, `polygonLineIntersection` |
| https://maspypy.github.io/library/geo/inside_polygon.hpp | 30: `segmentInPolygon` |
| https://doc.cgal.org/latest/Boolean_set_operations_2/group__PkgBooleanSetOperations2Ref.html | 30: `diskPolygonIntersectionApprox`, `polygonComplement` |
| https://doc.cgal.org/latest/Triangulation_2/index.html | 31: `triangulatePoints`; 45: `removeConstraint`, `ConstrainedDelaunay`, `triangles` |
| https://doc.cgal.org/latest/Triangulation_2/classCGAL_1_1Delaunay__triangulation__2.html | 31: `Delaunay`, `insert`, `Delaunay`, `remove` |
| https://doc.cgal.org/latest/Voronoi_diagram_2/index.html | 32: `Voronoi`, `locate`; 46: `voronoiLocateWeighted` |
| https://doc.cgal.org/latest/Arrangement_on_surface_2/index.html | 33: `Arrangement`, `overlay`, `Arrangement`, `insert`; 34: `rayShootUp`, `rayShootDown` |
| https://cp-algorithms.com/geometry/point-location.html | 34: `rayShootUp`, `rayShootDown` |
| https://doc.cgal.org/latest/Visibility_2/index.html | 35: `visibilityPolygon`, `visibilityWithObstacles` |
| https://www.cs.cmu.edu/afs/cs/project/quake/public/code/predicates.c | 36: `Expansion`, `Expansion`, `estimate` |
| https://www.cs.cmu.edu/~quake/robust.html | 36: `Expansion` |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/3dHull.h | 37: `convexHull3`, `convexHull3Quadratic` |
| https://oi-wiki.org/geometry/convex-hull/ | 37: `convexHull3`, `convexHull3Quadratic` |
| https://doc.cgal.org/latest/Convex_hull_3/index.html | 37: `convexHull3`, `Hull3`, `extreme`, `hulls3Intersect` |
| https://cs.uwaterloo.ca/~alubiw/CS860/Lecture2.pdf | 39: `visibilityGraph`, `visibilityGraphOutputSensitive`, `shortestPathAmongObstacles`, `shortestPathAmongObstaclesContinuous`, `shortestPathTree`, `ShortestPathQuery`, `ctor`, `geodesicPath` |
| https://en.wikipedia.org/wiki/Visibility_graph | 39: `visibilityGraph`, `tangentVisibilityGraph` |
| https://en.wikipedia.org/wiki/Euclidean_shortest_path | 39: `shortestPathAmongObstacles` |
| https://doc.cgal.org/latest/Surface_mesh_shortest_path/index.html | 39: `geodesicPath`; 66: `SurfaceShortestPath`, `ctor` |
| https://doc.cgal.org/4.9/Kinetic_data_structures/index.html | 40: `kineticDelaunay`, `KineticSort`, `insert` |
| https://maspypy.github.io/library/convex/line_min_function.hpp | 41: `lowerEnvelope` |
| https://doc.cgal.org/latest/Envelope_3/index.html | 41: `lowerEnvelope3` |
| https://doc.cgal.org/latest/Envelope_2/index.html | 41: `lowerEnvelope`, `upperEnvelope` |
| https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__annulus__d.html | 43: `minimumAreaAnnulus` |
| https://doc.cgal.org/latest/Arrangement_on_surface_2/classCGAL_1_1Arr__conic__traits__2.html | 44: `ConicArc2`, `boundingBox`, `xMonotoneSplit` |
| https://doc.cgal.org/latest/Arrangement_on_surface_2/classCGAL_1_1Arr__Bezier__curve__traits__2.html | 44: `xMonotoneSplit`, `Bezier2`, `ctor` |
| https://doc.cgal.org/latest/Circular_kernel_2/index.html | 44: `CircularArc2`, `ctor` |
| https://doc.cgal.org/latest/Triangulation_2/classCGAL_1_1Constrained__triangulation__2.html | 45: `removeConstraint`, `ConstrainedDelaunay`, `triangles` |
| https://doc.cgal.org/latest/Mesh_2/index.html | 45: `conformingGabriel` |
| https://doc.cgal.org/latest/Triangulation_2/classCGAL_1_1Regular__triangulation__2.html | 46: `voronoiLocateWeighted` |
| https://doc.cgal.org/latest/Apollonius_graph_2/index.html | 46: `voronoiLocateWeighted` |
| https://maspypy.github.io/library/geo/convex_polygon_edge_voronoi.hpp | 46: `convexPolygonEdgeVoronoi` |
| https://doc.cgal.org/latest/Triangulation_3/index.html | 47: `Delaunay3`, `nearestVertex`, `Delaunay3`, `remove`, `regularTriangulation3` |
| https://doc.cgal.org/latest/Straight_skeleton_2/index.html | 48: `outwardOffset`, `extrudeSkeleton` |
| https://doc.cgal.org/latest/Minkowski_sum_2/index.html | 48: `polygonErode` |
| https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__ellipse__2.html | 49: `EnclosingEllipse`, `coefficientsApprox` |
| https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Approximate__min__ellipsoid__d.html | 49: `EllipsoidApprox`, `quadratic` |
| https://doc.cgal.org/latest/Alpha_shapes_2/index.html | 50: `alphaShape2Weighted`, `alphaShape3Weighted`, `findOptimalAlpha`, `findAlphaSolid`, `AlphaClass`, `alphaClassify` |
| https://doc.cgal.org/latest/Alpha_shapes_3/index.html | 50: `alphaShape2Weighted`, `alphaShape3Weighted`, `findOptimalAlpha`, `findAlphaSolid`, `AlphaClass`, `alphaClassify`, `FixedAlphaShape3`, `ctor` |
| https://doc.cgal.org/latest/Nef_3/index.html | 51: `polyhedronIntersection`, `polyhedronSymmetricDifference` |
| https://doc.cgal.org/latest/Minkowski_sum_3/index.html | 51: `minkowskiSumHull3`, `minkowskiSum3` |
| https://doc.cgal.org/latest/Frechet_distance/index.html | 52: `frechetNearCurves` |
| https://arxiv.org/abs/1204.5333 | 52: `discreteFrechetSubquadratic` |
| https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm | 52: `simplifyPolylinePathHull` |
| https://arxiv.org/abs/2201.01344 | 52: `simplifyPolylineMinCount` |
| https://doc.cgal.org/latest/Polyline_simplification_2/index.html | 52: `simplifyPolylineTopological` |
| https://arxiv.org/abs/2604.00271 | 53: `DynamicHullLogarithmic` |
| https://arxiv.org/pdf/1508.03828 | 55: `simplicialDepth`, `tukeyMedian`, `tukeyDepthRegions`, `regressionDepth`, `deepestRegression` |
| https://en.wikipedia.org/wiki/Smallest-circle_problem | 57: `minimumEnclosingCircleWeighted` |
| https://doc.cgal.org/latest/Polytope_distance_d/index.html | 57: `minimumWidth3` |
| https://doc.cgal.org/latest/Optimal_bounding_box/index.html | 57: `minimumVolumeBoundingBox3` |
| https://oi-wiki.org/geometry/scanning/ | 58: `rectangleDepthDistributionQuadratic` |
| https://arxiv.org/abs/1705.10022 | 58: `boxDepthDistribution` |
| https://arxiv.org/html/1705.10022v3 | 58: `boxDepthDistribution`, `boxUnionVolume`, `maxBoxDepth` |
| https://en.wikipedia.org/wiki/Klee%27s_measure_problem | 58: `boxUnionVolume`, `boxUnionVolumeSweep` |
| https://researchwith.njit.edu/en/publications/finding-a-minimum-weight-k-link-path-in-graphs-with-monge-propert/ | 59: `minAreaEnclosingKgon` |
| https://arxiv.org/abs/1010.1948 | 60: `convexHull3WordRam`, `voronoiWordRam`, `nearestNeighbourOfflineWordRam`, `segmentIntersectionWordRam`, `triangulateWordRam`, `PointLocationWordRam`, `build` |
| https://doc.cgal.org/latest/Convex_decomposition_3/index.html | 62: `convexDecomposition3` |
| https://doc.cgal.org/latest/Cone_spanners_2/index.html | 63: `SplitTree`, `ctor` |
| https://en.wikipedia.org/wiki/Well-separated_pair_decomposition | 63: `SplitTree`, `ctor` |
| https://github.com/koosaga/olympiad/tree/master/Library/codes/geometry | 64: `DiskHullArc`, `disk` |
| https://github.com/koosaga/olympiad/blob/master/Library/codes/geometry/convex_hull_circle.cpp | 64: `DiskHullArc`, `disk` |
| https://publications.ri.cmu.edu/storage/publications/pub_files/pub3/highnam_p_t_1985_1/highnam_p_t_1985_1.pdf | 65: `symmetryAxes`, `rotationalSymmetries` |
| https://arxiv.org/abs/1603.07269 | 65: `symmetryAxes`, `rotationalSymmetries` |
| https://doc.cgal.org/latest/Convex_hull_d/index.html | 67: `HullD`, `facets` |

## Fetched 2026-11-10 (SUP26 Re-review)

Pages the SUP26 re-review agents read to confirm the returns in `Docs/00-notes.md` (SUP26 Re-review 2026-11-10).

- <https://doc.cgal.org/latest/Manual/packages.html>
- <https://doc.cgal.org/latest/Snap_rounding_2/group__PkgSnapRounding2Ref.html>
- <https://doc.cgal.org/latest/Polygon_repair/group__PkgPolygonRepairRef.html>
- <https://doc.cgal.org/latest/Spatial_sorting/group__PkgSpatialSortingRef.html>
- <https://doc.cgal.org/latest/Mesh_2/group__PkgMesh2Ref.html>
- <https://doc.cgal.org/latest/Set_movable_separability_2/group__PkgSetMovableSeparability2Ref.html>
- <https://doc.cgal.org/latest/Interpolation/group__PkgInterpolation2Ref.html>
- <https://doc.cgal.org/latest/Periodic_3_triangulation_3/group__PkgPeriodic3Triangulation3Ref.html>
- <https://doc.cgal.org/latest/Hyperbolic_triangulation_2/group__PkgHyperbolicTriangulation2Ref.html>
- <https://doc.cgal.org/latest/Mesh_3/group__PkgMesh3Ref.html>
- <https://doc.cgal.org/latest/Polygon_mesh_processing/group__PkgPolygonMeshProcessingRef.html>
- <https://doc.cgal.org/latest/Point_set_processing_3/group__PkgPointSetProcessing3Ref.html>
- <https://doc.cgal.org/latest/Minkowski_sum_2/index.html>
- <https://doc.cgal.org/latest/Boolean_set_operations_2/group__boolean__do__intersect.html>
- <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Angle.h>
- <https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point.h>
- <https://raw.githubusercontent.com/maspypy/library/main/geo/minimum_three_distance_sum.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/ds/incremental_rectangle_union.hpp>
- <https://en.wikipedia.org/wiki/Rotating_calipers>
- <https://atcoder.jp/contests/abc189/tasks/abc189_e>
- <https://cses.fi/problemset/task/1742>
- <https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_1_C>

## Fetched 2026-11-11 (GE01 Re-audit)

Four `@researcher` passes, one per GE01 row; decisions in [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-11-11).

| Source | URL | Used For |
|---|---|---|
| KACTL Angle.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Angle.h | `Angle` (`v`, `t`, `half`, `t90`, `t180`, `t360`, `+`, `-`, `<`, `angleDiff`, `segmentAngles`) |
| KACTL Point.h, Point3D.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point.h, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/Point3D.h | `normalApprox` (2D and 3D `normal`) |
| cp-algorithms, basic geometry | https://cp-algorithms.com/geometry/basic-geometry.html | `scalarProjectionApprox` (`proj`); `lineIntersectionApprox` (point-direction `intersect`) |
| Library Checker sort_points_by_argument | https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/sort_points_by_argument/task.md | `argumentSort` order: `(-pi, pi]`, origin at angle 0 |
| Nyaan integer-geometry.hpp, maspypy geo/angle_sort.hpp | https://nyaannyaan.github.io/library/geometry/integer-geometry.hpp, https://maspypy.github.io/library/geo/angle_sort.hpp | `argumentSort` (`ArgumentSort`, `angle_sort`); `lowerHull`, `upperHull` (left to right, both ends) |
| ei1333 ccw.hpp | https://ei1333.github.io/library/geometry/ccw.hpp | `ccw` codes: +1, -1, +2 back, -2 front, 0 on segment |
| AOJ CGL_1_C | https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_1_C | `ccw` (p0 != p1, endpoints on the segment) |
| KACTL lineIntersection.h | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/lineIntersection.h | `lineIntersectionApprox` (unique, none, infinite) |
| CGAL squared_distance | https://doc.cgal.org/latest/Kernel_23/group__squared__distance__grp.html | `linearDistance2`, `linearDistanceApprox` (every point, segment, ray and line pair) |
| CGAL ch_melkman, ch_jarvis, ch_graham_andrew sources | https://raw.githubusercontent.com/CGAL/cgal/master/Convex_hull_2/include/CGAL/Convex_hull_2/ch_melkman_impl.h, https://raw.githubusercontent.com/CGAL/cgal/master/Convex_hull_2/include/CGAL/Convex_hull_2/ch_jarvis_impl.h, https://raw.githubusercontent.com/CGAL/cgal/master/Convex_hull_2/include/CGAL/Convex_hull_2/ch_graham_andrew_impl.h | `convexHullMelkman` (strongly convex CCW output, collinear prefix collapsed), `convexHullJarvis` (farthest collinear first), `lowerHull`, `upperHull` |
| CGAL Convex_hull_2 functions and subsequences | https://doc.cgal.org/latest/Convex_hull_2/group__PkgConvexHull2Functions.html, https://doc.cgal.org/latest/Convex_hull_2/group__PkgConvexHull2Subsequence.html | lower/upper hull conventions (CGAL omits one end; this row keeps both, as maspypy and Nyaan) |
| maspypy geo/convex_hull.hpp | https://maspypy.github.io/library/geo/convex_hull.hpp | `convexHullSorted` (presorted mode), `lowerHull`, `upperHull` |
| OI Wiki 计算几何基础, 凸包 | https://oi-wiki.org/geometry/2d/, https://oi-wiki.org/geometry/convex-hull/ | row 03 aliases (even-odd and nonzero rules); no new operation |
| ei1333, Nyaan, maspypy and KACTL catalog indexes | https://ei1333.github.io/library/, https://nyaannyaan.github.io/library/, https://maspypy.github.io/library/, https://github.com/kth-competitive-programming/kactl/tree/main/content/geometry | rows 01–04 checked; row 03 complete |

## Fetched 2026-11-14 (GE02 Re-audit)

Four `@researcher` passes, one per GE02 row; decisions in [00-notes.md](00-notes.md#ge02-re-audit-decisions-2026-11-14).

| Source | URL | Used For |
|---|---|---|
| OI Wiki 平面最近点对 | https://oi-wiki.org/geometry/nearest-points/ | 05: `closestPair`, `closestPairRandomized`, `minimumPerimeterTriangleApprox` (divide and conquer, expected-linear grid); `closestPairSimple` (set sweep) and `closestPairApprox`'s incremental grid (user decision 2026-11-27) |
| cp-algorithms, nearest points | https://cp-algorithms.com/geometry/nearest_points.html | 05: Rabin's sampled grid (`closestPairRandomized`), the minimum-perimeter triangle extension |
| KACTL ClosestPair.h | https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/ClosestPair.h | 05: `closestPairSimple` (ordered-set sweep, a lighter form kept by user decision 2026-11-27) |
| maspypy geo/closest_pair.hpp, suisen geom/closest_pair.hpp | https://maspypy.github.io/library/geo/closest_pair.hpp, https://suisen-cp.github.io/cp-library-cpp/library/geom/closest_pair.hpp | 05: `closestPairApprox` (complex long double); maspypy's random-incremental grid, adopted as its fast path (2026-11-27); suisen's floating divide and conquer not adopted (user decision 2026-11-27) |
| KACTL, maspypy, Nyaan, ei1333, hitonanode circle files | https://github.com/kth-competitive-programming/kactl/tree/main/content/geometry, https://maspypy.github.io/library/geo/cross_point.hpp, https://nyaannyaan.github.io/library/geometry/circle.hpp, https://ei1333.github.io/library/geometry/circle.hpp, https://hitonanode.github.io/cplib-cpp/geometry/geometry.hpp | 06: every operation already in the row or owned elsewhere |
| AOJ CGL_7_I | https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_7_I | 06: `diskOverlapAreaApprox` |
| OI Wiki 旋转卡壳 | https://oi-wiki.org/geometry/rotating-calipers/ | 07: `expectedBoxAreaApprox` (exercise CF 1578F "Framing Pictures") |
| Wikipedia, Rotating calipers; Toussaint 1983 | https://en.wikipedia.org/wiki/Rotating_calipers, https://www.cs.swarthmore.edu/~adanner/cs97/s08/pdf/calipers.pdf | 07: problem list checked; `minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` (Freeman–Shapira, lighter forms kept by user decision 2026-11-27); the triangulation and placement problems are backlog row 77, art gallery guarding row 18 (user decision 2026-12-15), the transversals checked by GE67 |
| CGAL Aff_transformation_2 | https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Aff__transformation__2.html | 08: `Affine2` translation, scaling, reflection, rotation from a rational sine and cosine; line, ray, segment and direction images (`applyLinear`, `applyLine`, `applyDirection`), `operator==` and the `is_*` predicates (`isTranslation` and the others, user decision 2026-11-27); the rational rotation approximation not adopted |
| KACTL linearTransformation.h | https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/linearTransformation.h | 08: alias of `similarity` then `applyPoint` |
| OI Wiki 坐标系 | https://oi-wiki.org/math/coordinate/ | `fromPolarApprox`, a follow-up for row 01 |

## Fetched 2026-11-15 (GE23 Re-audit)

| Source | URL | Used For |
|---|---|---|
| CGAL Kernel `circumcenter` | https://doc.cgal.org/latest/Kernel_23/group__circumcenter__grp.html | 09: `Triangle2::circumcenter` (exact on exact kernels) |
| CGAL Kernel `squared_radius` | https://doc.cgal.org/latest/Kernel_23/group__squared__radius__grp.html | 09: `Triangle2::circumradius2` |
| CGAL Kernel `side_of_bounded_circle` | https://doc.cgal.org/latest/Kernel_23/group__side__of__bounded__circle__grp.html | 09: not adopted (row 36 owns `sideOfOrientedCircle`) |
| CGAL `Triangle_2` | https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Triangle__2.html | 09: `orient` (`orientation`), `locate` (`bounded_side`, `oriented_side`), `transform`; `opposite`, `is_degenerate`, `vertex`, `bbox` not adopted |
| hitonanode triangle.hpp | https://hitonanode.github.io/cplib-cpp/geometry/triangle.hpp | 09: `circumcircleApprox`, `incircleApprox` members |
| suisen geom/geometry.hpp | https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry.hpp | 09: `pO`, `pI`, `pIabc`, `pH`, `pG` (circle members, excircle, orthocenter, centroid) |

## Fetched 2026-11-22 (Source Check)

The user supplied these copies on 2026-11-22; they are filed under `95-Resources/13-Papers/` (`95-Resources/00-index.md`, Storage). Printed page numbers are given where the source has them.

| Key | Source | URL | Filed Copy | SHA-256 | Read | Finding |
|---|---|---|---|---|---|---|
| WANG22 | H. Wang, "Unit-Disk Range Searching and Applications", arXiv 2204.08992 v1 | https://arxiv.org/abs/2204.08992 | `010-unit_disk_range_searching-wang_2022.pdf` | `eeb941705035958ecf39b4709e94cb354a1c0881f7d8e2d5c5b488843656212b` | pp. 1–3 (abstract, introduction), pp. 21–22 (§3.1, Theorems 7 and 8) | Confirms row 56 `diskCoverCountsBatched`: Theorem 7 counts the points of `n` points in each of `m` unit disks in `O(m^(2/3) n^(2/3) + n log m + m log n)` time, `O(n^(4/3))` for `m = n`, which matches Erickson's lower bound in the partition model (p. 3). Theorem 8 gives `O(n^(2/3) χ^(1/3) + m^(1+δ) + n log n)` for `χ` intersecting disk pairs. The algorithm adapts Chan–Zheng's hierarchical cuttings (p. 21), so it is a research-grade construction. |
| HPM05 | S. Har-Peled, S. Mazumdar, "Fast Algorithms for Computing the Smallest k-Enclosing Circle", Algorithmica 41 (2005) 147–157 | https://doi.org/10.1007/s00453-004-1123-0 | `011-smallest_k_enclosing_circle-har_peled_2005.pdf` | `a2c89e4fd28c2ff71cdf51001e2a2bd4949502d314d2e30b53e12fbccb60e721` | pp. 147–148 (abstract, §1, §2), p. 155 (Theorems 4.6 and 4.7) | Confirms row 56 `smallestDiskCoveringK`: Theorem 4.7 finds the smallest circle covering `k` of `n` points in expected `O(n k)` time and `O(n + k^2)` space, randomized and using the floor function. It runs Matoušek's exact `O(n log n + n k)` algorithm on each grid cluster after Theorem 4.6's expected-linear 2-approximation. Matoušek's paper has not been supplied, so the exact step still needs that source. |
| MEGIDDO83 | N. Megiddo, "Linear-Time Algorithms for Linear Programming in R^3 and Related Problems", SIAM J. Comput. 12(4) (1983) 759–776 | https://doi.org/10.1137/0212052 | `012-linear_programming_in_r3-megiddo_1983.pdf` | `762d9e174ce8dbcd203e29e5cc792865ed8c2255e856c86a6f521c09638e1518` | pp. 759–760 (abstract, §1), p. 766 (§4 headings), pp. 768–769 (§4.3, §4.4) | Confirms row 57 `minimumEnclosingCircleDeterministic`: §4.3 finds the smallest enclosing circle in deterministic `O(n)` time by prune and search, pairing perpendicular bisectors and dropping at least `⌊n/16⌋` points per round with the constrained test of §4.2. Does not back row 57 `minimumEnclosingCircleWeighted (Megiddo prune and search, O(n))`: §4.4 (p. 769) solves the weighted rectilinear 1-center in `O(n)`, but for the weighted Euclidean 1-center says only that these methods "can yield an O(n(log n)^2) algorithm", with "details given elsewhere". |
| OAMB86 | J. O'Rourke, A. Aggarwal, S. Maddila, M. Baldwin, "An optimal algorithm for finding minimal enclosing triangles", J. Algorithms 7(2) (1986) 258–269 | https://doi.org/10.1016/0196-6774(86)90007-6 | `013-minimal_enclosing_triangles-orourke_1986.pdf` | `5ef2a20a38944e3dee93e7b5992ee4246181db2b720c244700d0b89ae87b4594` | pp. 258–260 (abstract, §1, §2 Theorems 1–3), p. 266 (Theorem 4), p. 268 (Theorem 5), p. 269 (§7) | Confirms row 57 `minimumEnclosingTriangle (O(n))` when the input is a convex polygon: Theorem 4 finds all locally minimal area triangles enclosing a convex `n`-gon in `O(n)`, and Theorem 5 shows `Ω(n)` even for one global minimum. A point set needs its hull first. The algorithm walks Klee–Laskowski's characterization (each side's midpoint touches the polygon, one side is flush with an edge) with rotating calipers; Dori and Ben-Bassat's earlier linear algorithm does not always find a minimum (p. 259, footnote). |
| STVWE95 | C. Schwarz, J. Teich, A. Vainshtein, E. Welzl, B. L. Evans, "Minimal enclosing parallelogram with application", SoCG 1995 | https://doi.org/10.1145/220279.220338 | `014-minimal_enclosing_parallelogram-schwarz_1995.pdf` | `43cf97a2ccc64acb4ca89f3d5e767e73ab1d6593bec826c8bc037096eb39510d` | pp. 1–2 (C34–C35), the whole two-page abstract | Confirms the `O(n)` bound of row 07 `minimumAreaParallelogramApprox`: the smallest-area parallelogram enclosing a convex `n`-gon takes linear time, first shown by Vainshtein (1990, in Russian). The abstract states two facts without proof. Some optimal parallelogram has one side of each opposite pair flush with a polygon edge, which alone gives `O(n^2)`. A stronger condition (a line parallel to one pair of sides meets the polygon in the two points touched by the other pair) leaves linearly many candidates, scanned with rotating calipers. The proofs are in technical report TR-94-036, which was not supplied. Row 07 uses a different method, the polar reduction ([007-rotatingcalipers.md](007-rotatingcalipers.md#sources)). |
| — | A. A. Melkman, "On-line construction of the convex hull of a simple polyline", Inf. Process. Lett. 25(1) (1987) 11–12 | https://doi.org/10.1016/0020-0190(87)90086-X | `015-convex_hull_of_a_simple_polyline-melkman_1987.pdf` | `75d3f073a79df048c68d7d4efb1d42f4fba926c1823c2e04456241c2d1da289a` | pp. 11–12 (all) | Row 04 `convexHullMelkman`; the comparison with the contract is in [004-convexhull.md](004-convexhull.md#convexhullmelkman). |

## Fetched 2026-11-27 (Omission Sweep)

Candidates of the 2026-11-27 catalog survey, applied the same day; the catalog pages they came from are listed in `00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md` (Sources), and the decisions are in the rows, the folder notes (Omission Sweep 2026-11-27) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/main/kactl/content/geometry/SphereCircleIntersection.h | checked, already in `027-spherical_geometry.hpp` |
| https://raw.githubusercontent.com/spaghetti-source/algorithm/master/geometry/coordinate_domination.cc | `maximalPoints` |
| https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/Polygons/HalfPlaneSet.h | `HalfplaneSet` |
| https://raw.githubusercontent.com/brunomaletta/Biblioteca/master/Codigo/Problemas/angleRange.cpp | `AngleRange`, `AngleRangeApprox` |
| https://igraph.org/c/doc/igraph-Spatial.html | candidate check |
| https://www.boost.org/doc/libs/latest/libs/geometry/doc/html/geometry/reference/algorithms.html | `relation`, `relate`, `within`, `coveredBy`, `crosses`, `touches`, `overlaps`, `equals`, `intersects` (Boost.Geometry names) |
| https://api.github.com/repos/brunomaletta/Biblioteca/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/brunomaletta/Biblioteca/master/Codigo/Problemas/dominatorPoints.cpp | `ParetoFront` |
| https://beet-aizu.github.io/library/ | repository file list for the candidate check |
| https://beet-aizu.github.io/library/geometry/projectilemotion.cpp | `projectileMotionApprox` |
| https://beet-aizu.github.io/library/math/tetrahedra.cpp | `cayleyMenger`, `cayleyMengerVolumeApprox` |
| https://api.github.com/repos/ngthanhtrung23/ACM_Notebook_new/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/ngthanhtrung23/ACM_Notebook_new/master/Geometry/RectInRect.h | `rectangleInRectangle` |
| https://api.github.com/repos/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/git/trees/main?recursive=1 | repository file list for the candidate check |
| https://api.github.com/repos/bqi343/cp-notebook/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://api.github.com/repos/spaghetti-source/algorithm/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/spaghetti-source/algorithm/master/geometry/random_ball_cover.cc | `RandomBallCover` |
| https://raw.githubusercontent.com/spaghetti-source/algorithm/master/geometry/bk_tree.cc | `BkTree` |
| https://raw.githubusercontent.com/spaghetti-source/algorithm/master/geometry/vantage_point_tree.cc | `VpTree` |
| https://en.wikipedia.org/wiki/Metric_tree | `CoverTree`, `VpTree` |

## Fetched 2026-11-28 (Omission Sweep)

The sources the user placed for the catalog survey, sampled on 2026-11-28 (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, Sampled and Applied 2026-11-28); the decisions are in the rows, the package notes and follow-ups, and the folder notes (Omission Sweep 2026-11-28). The Items column counts this folder's candidate decisions that cite the key.

| Key | Source | URL | Filed Copy | Items |
|---|---|---|---|---|
| ALGOWIKI | MIT Algorithm Wiki, problem families index, saved page | https://algorithm-wiki.org/families | `95-Resources/14-Web Pages/050-algorithm_wiki-index.pdf` | 13 |
| CMU750 | CMU 15-750 Graduate Algorithms, lecture list, saved page | https://www.cs.cmu.edu/~15750/ | `95-Resources/14-Web Pages/049-cmu_15750-lectures.pdf` | 1 |
| DEBERG | de Berg, Cheong, van Kreveld, Overmars, Computational Geometry: Algorithms and Applications, 3rd ed. (2008) | https://link.springer.com/book/10.1007/978-3-540-77974-2 | `95-Resources/13-Papers/061-computational_geometry-de_berg_2008.pdf` | 17 |
| EOA | Kao (ed.), Encyclopedia of Algorithms, 2nd ed. (2016) | https://link.springer.com/referencework/10.1007/978-1-4939-2864-4 | `95-Resources/13-Papers/058-encyclopedia_of_algorithms-kao_2016.pdf` | 29 |
| HDCG | Goodman, O'Rourke, Tóth (eds.), Handbook of Discrete and Computational Geometry, 3rd ed. (2017) | https://www.csun.edu/~ctoth/Handbook/HDCG3.html | `95-Resources/13-Papers/070-handbook_of_discrete_computational_geometry-goodman_2017.pdf` | 113 |
| MEHTASAHNI | Mehta, Sahni (eds.), Handbook of Data Structures and Applications, 2nd ed. (2018) | https://www.routledge.com/Handbook-of-Data-Structures-and-Applications/Mehta-Sahni/p/book/9780367572006 | `95-Resources/13-Papers/064-handbook_of_data_structures-mehta_2018.pdf` | 17 |
| OROURKE | O'Rourke, Computational Geometry in C, 2nd ed. (1998) | https://doi.org/10.1017/CBO9780511804120 | `95-Resources/13-Papers/068-computational_geometry_in_c-orourke_1998.pdf` | 16 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1 (2011) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/065-taocp_4a-knuth_2011.pdf` | 1 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4B: Combinatorial Algorithms, Part 2 (2022) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/066-taocp_4b-knuth_2022.pdf` | 1 |
| YUKI | yukicoder tag statistics, saved page (logged in) | https://yukicoder.me/statistics/tags | `95-Resources/14-Web Pages/047-yukicoder-tags.pdf` | 1 |

## Fetched 2026-12-19 (Omission Sweep)

Candidates of the RE01 omission sweep of `045-kineticheap.hpp`, `026-geometry3d.hpp` and `053-dynamicconvexhull.hpp`, applied the same day; the decisions are in the rows, the package notes and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions, 2026-12-19). Rows marked not fetched failed on 2026-12-19 (Luogu's origin unreachable, HTTP 523; Hydro's proof-of-work page, not bypassed; CSDN HTTP 521; solved.ac HTTP 410), and no adopted operation rests on one alone.

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Geometry/Geometry%203D.cpp | point-triangle, segment-triangle and triangle-triangle distances, `closestPointsApprox`, reflections, `translate`, `shift`, `parallel`, `orthogonal`, `angleApprox`, perpendiculars, `circumcircle3`, `circumsphere3`, `intersectPlanes`, sphere quantities, `reorientFaces`, solid measures, `Sphere3`, `hull3Centroid`, `sphericalAngleApprox` |
| https://maspypy.github.io/library/ | candidate check |
| https://github.com/jaehyunp/stanfordacm/tree/master/code | candidate check |
| https://raw.githubusercontent.com/jaehyunp/stanfordacm/master/code/Geom3D.java | point-ray distance, plane-plane distance |
| https://api.github.com/repos/brunomaletta/Biblioteca/git/trees/master?recursive=1 | repository file list |
| https://raw.githubusercontent.com/brunomaletta/Biblioteca/master/Codigo/Primitivas/geometria3d.cpp | point-segment and point-triangle distances, `intersectLinePlane` (segment), `triangleContains3` |
| https://github.com/bqi343/cp-notebook/tree/master/Implementations/content/geometry%20(13)/3D | candidate check |
| https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/3D/Point3D.h | `triangleContains3`, point-segment distance |
| https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/3D/Quater.h | `Rotation3Approx` |
| https://api.github.com/repos/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/git/trees/main?recursive=1 | repository file list |
| https://api.github.com/repos/t3nsor/codebook/git/trees/master?recursive=1 | repository file list |
| https://raw.githubusercontent.com/t3nsor/codebook/master/geom-3d.cpp | point-ray distance, plane-plane distance |
| https://raw.githubusercontent.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/main/kactl/content/geometry/SphereSegmentDistance.h | `sphericalArcDistanceApprox` |
| https://raw.githubusercontent.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/main/kactl/content/geometry/3dPlaneProjection.h | checked, already in `026-geometry3d.hpp` |
| https://raw.githubusercontent.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook/main/kactl/content/geometry/3dPointRotation.h | checked, already in `026-geometry3d.hpp` |
| https://github.com/yosupo06/library-checker-problems/tree/master/geo | candidate check |
| https://neerc.ifmo.ru/wiki/index.php?title=%D0%94%D0%B8%D0%BD%D0%B0%D0%BC%D0%B8%D1%87%D0%B5%D1%81%D0%BA%D0%B0%D1%8F_%D0%B2%D1%8B%D0%BF%D1%83%D0%BA%D0%BB%D0%B0%D1%8F_%D0%BE%D0%B1%D0%BE%D0%BB%D0%BE%D1%87%D0%BA%D0%B0_%28%D0%B4%D0%BE%D1%81%D1%82%D0%B0%D1%82%D0%BE%D1%87%D0%BD%D0%BE_log%5E2_%D0%BD%D0%B0_%D0%B4%D0%BE%D0%B1%D0%B0%D0%B2%D0%BB%D0%B5%D0%BD%D0%B8%D0%B5%2F%D1%83%D0%B4%D0%B0%D0%BB%D0%B5%D0%BD%D0%B8%D0%B5%29 | `DynamicHull::isVertex` |
| https://www.acmicpc.net/problem/11664 | point-segment distance |
| https://www.acmicpc.net/problem/tag/158 | candidate check |
| https://acm.hdu.edu.cn/showproblem.php?pid=4273 | `hull3Centroid` |
| https://suisen-cp.github.io/cp-library-cpp/library/geom/geometry3d.hpp | mixed line, ray and segment distances, plane distances, `intersectLinePlane` (ray, segment), `intersectLines3` (ray-ray, segment-segment), `parallel`, `orthogonal`, `triangleContains3` |
| https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/geom/geometry3d.hpp | the same, raw source |
| https://cp-algorithms.com/geometry/basic-geometry.html | `intersectPlanes` (three planes) |
| https://oi-wiki.org/geometry/ | candidate check |
| https://oi-wiki.org/geometry/3d/ | `parallel`, `orthogonal`, `angleApprox` |
| https://beet-aizu.github.io/library/ | candidate check |
| https://beet-aizu.github.io/library/geometry/3D/geometry3D.cpp | point-segment distance, `Line3::reflect`, `segmentSphereIntersects`, `Sphere3` |
| https://solved.ac/api/v3/search/problem?query=tag:geometry_3d&sort=solved&direction=desc | not fetched: BOJ 3D-geometry problem list |
| https://www.luogu.com.cn/problem/P2521 | not fetched: [HAOI2011] 防线修建, an unconfirmed lead for a perimeter query on `020-convex_hull_updates.hpp` |
| https://hydro.ac/d/bzoj/p/2300 | not fetched: BZOJ mirror of the same problem |

## Fetched 2026-12-20 (GE01 Re-audit)

Four `@researcher` passes, one per GE01 row, then the library files behind each added operation read with `curl`; decisions in [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-12-20). Filed copies are in `95-Resources/14-Web Pages/`.

| Key | Source | URL | Filed Copy | SHA-256 | Read | Used For |
|---|---|---|---|---|---|---|
| ECN | ecnerwala point.hpp | https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/geometry/point.hpp | `077-github_ecnerwala_src_geometry_point-point.hpp` | `92221377e38aae554d252809f7438bbf6edc02b20bf81c8089aac529b9bbbf7a` | whole file | `conj`, `cmul`, `cdivApprox`, `primitiveDirection` (`int_unit`), `sameDirection`, `isReflex`, `polarLessFrom` (`angle_less_from`), `angleBetween`; aliases `rotate`, `unrotate`, `angle_less_upto` |
| SHOHAG | Geometry 2D.cpp | https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Geometry/Geometry%202D.cpp | `057-github_shahjalalshohag_geometry_geometry_2d-geometry_2d.cpp` | `f007d95d6bdf08fba25f176ba93a821ed4579e1949cec0c5c1e627ec759124b7` | whole file | `degToRad`, `radToDeg`, `withLengthApprox` (`truncate`), `argumentSortAround` (`polar_sort(v, o)`), `closestPointOnSegmentApprox`, `perpendicularLineApprox`, `shiftLineApprox`, `pointAlongApprox`, `lineEquationApprox` (`get_abc`), `lineFromEquationApprox` (`line(a, b, c)`) |
| BENQ | Point.h, Point3D.h, SegIsect.h | https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/Primitives/Point.h, https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/3D/Point3D.h, https://raw.githubusercontent.com/bqi343/cp-notebook/master/Implementations/content/geometry%20(13)/Primitives/SegIsect.h | `077-github_bqi343_implementations_content_geometry_13_primitives_point-point.h`, `077-github_bqi343_implementations_content_geometry_13_3d_point3d-point3d.h`, `077-github_bqi343_implementations_content_geometry_13_primitives_segisect-segisect.h` | `460fa96a09d4b402afc1ec5261eadfeaba18cc30b0caea77ff0a86eecdebe769`, `ff2b3dfb173eb532be17a7b00c916c570617de4714ed7a2d2162af5cab84ba4a`, `d300d9c1b38584ea2537854c2832ef0b209e02e4e4c6c5febafa25255487692b` | whole files | `cmul`, `cdivApprox` (`operator*`, `operator/` on points), `conj`, `parallel` (3D `isMult`), `segmentsCross` (`strictIsect`); alias `op` |
| TRUNG | basic.h | https://raw.githubusercontent.com/ngthanhtrung23/ACM_Notebook_new/master/Geometry/basic.h | `077-github_ngthanhtrung23_geometry_basic-basic.h` | `f7dec1284359f155fc01e615c26aba2ec4b5a5a8fb3c3ad7c7da12c689d01a6d` | whole file | `lineFromSlopeApprox` (`Line(P, m)`), `lineFromEquationApprox`, `closestPointOnSegmentApprox` (`distToLineSegment` witness) |
| INDY | LineGeometry.java | https://raw.githubusercontent.com/indy256/codelibrary/master/java/geometry/LineGeometry.java | `077-github_indy256_java_geometry_linegeometry-linegeometry.java` | `8491041e4ab88f7187d23c982cd123b06d6d5389993fc6010a4d9c963bde922b` | whole file | `segmentsCross` (`isCrossIntersect`), `lineEquationApprox` |
| MASPYPY | geo3d/base.hpp | https://raw.githubusercontent.com/maspypy/library/main/geo3d/base.hpp | `077-github_maspypy_geo3d_base-base.hpp` | `97ba78277a7da092acb346c74a3d3b1caf0940563d0823d4fa05c2633cc3c81e` | whole file | `parallel` (3D `is_parallel`) |
| EI1333 | geometry/angle.hpp | https://raw.githubusercontent.com/ei1333/library/master/geometry/angle.hpp | `077-github_ei1333_geometry_angle-angle.hpp` | `10794bdcf7d08fcb09c808cc427eb2c366eca625e81c71f1e8cdb3ba02d1864d` | whole file | `degToRad`, `radToDeg` |
| NEAL | geometry/point.cc | https://raw.githubusercontent.com/nealwu/competitive-programming/master/geometry/point.cc | `077-github_nealwu_geometry_point-point.cc` | `dcbec5ffeb43b01b9f5af8fccf26528ede315c2de6d9a87589226344e075a635` | whole file | `yxLess` (`yx_compare`); L1 and L-infinity distances handed to row 21 |
| TOURIST | geometry/point.cpp | https://raw.githubusercontent.com/the-tourist/algo/master/geometry/point.cpp | `077-github_the_tourist_geometry_point-point.cpp` | `7fee783db62c3735dcc4f985901b7e566987a32527927b2a5eb5480da4802a6f` | whole file | `yxLess` (`TPoint::operator<`) |
| OI | OI Wiki 坐标系 | https://oi-wiki.org/math/coordinate/ | `077-oi_wiki_math_coordinate-coordinate.html` | `a510af99425a7d292c8cd6426c5a795443610cb0e05c2647bb41f6597aac2af8` | 坐标系 page: 极坐标系 and its conversion formulas | `fromPolarApprox`, `degToRad`, `radToDeg`; cylindrical coordinates handed to row 27 |
| LUOGU | P2742 【模板】二维凸包 | https://www.luogu.com.cn/problem/P2742 | `077-luogu_p2742-convex_hull_template.html` | `f5c31609af17f3510e044a56452dc503edf7e82dbb4574efe54e1ae27246549b` | statement | `convexHullApprox` (real coordinates; user decision 2026-12-20) |
| UVA | 10652 Board Wrapping | https://onlinejudge.org/external/106/10652.pdf | `077-uva_10652-board_wrapping.pdf` | `935df10843023c9318e71ccdafd8a31f66452506dc80ee493447b9a33bdcdfa9` | statement, p. 1 | `convexHullApprox` (floating corners, hull area) |
| UFMG | Codigo/Problemas/angleRange.cpp | https://raw.githubusercontent.com/brunomaletta/Biblioteca/master/Codigo/Problemas/angleRange.cpp | `057-github_brunomaletta_codigo_problemas_anglerange-anglerange.cpp` | `ce58c3f22627444f184f343f0894fac3f126b5c9e4386e928b054e974ef8418d` | whole file | `AngleRange` and `AngleRangeApprox` (open arcs, whole circle, empty, intersection) |
| NTNU | 演算法筆記 Graphics (直線, 簡單多邊形) | https://web.ntnu.edu.tw/~algo/Graphics.html | `057-ntnu_algo_graphics-graphics.html` | `4ff201f8c9293242296fb79ce3f8399e1b57b5e6f4928226049e1c822dd33047` | Graphics page: 直線 (Bresenham, DDA) and 簡單多邊形 (scanline fill, 試誤法) sections | `bresenhamLine`, `ddaLineApprox` (DDA, rounded steps), `rasterizePolygon` (scanline fill), `rasterizePolygonNaive` (試誤法) |

The researchers' other fetches (catalog indexes, statements behind follow-ups on other packages, aliases) are cited by URL in the plan follow-ups and the folder notes, not filed (`95-Resources/00-index.md`, Filing).

## Fetched 2026-12-22 (Index Re-read)

RE05 read the catalog indexes in full ([00-index-reread.md](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-index-reread.md)); each source below states or implements the operations it is listed for. Library files are at the named commit.

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| maspypy/library convex/line_min_function.hpp (commit a00811c) | https://maspypy.github.io/library/convex/line_min_function.hpp | `14-Web Pages/079-github_maspypy_convex_line_min_function-line_min_function.hpp` | `39522245033a0eed49241199e2e2530a3d4639994035adc7bbe6cb308aecf196` | 041: `lowerEnvelope`, `upperEnvelope` |
| maspypy/library enumerate/triangulation.hpp (commit a00811c) | https://maspypy.github.io/library/enumerate/triangulation.hpp | `14-Web Pages/079-github_maspypy_enumerate_triangulation-triangulation.hpp` | `f792c1353c39a0f24d66e18f1c1a9ff42084c6a3f39a48f0f9b02590ed7289ee` | 083: `forEachTriangulation` |
| maspypy/library convex/lower_integer_hull.hpp (commit a00811c) | https://maspypy.github.io/library/convex/lower_integer_hull.hpp | `14-Web Pages/079-github_maspypy_convex_lower_integer_hull-lower_integer_hull.hpp` | `35992600cd4dbbea48beb81dbbe48d623352e293298373196343433e14a40e7d` | 088: `lowerIntegerSlopeHull` |

## Fetched 2026-12-25 (Omission Sweep)

Operations adopted from the scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)). The scan read every linked file and statement; copies are in `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip` (SHA-256 `cccb63998b0bd183251ba6d95b6ee333a847eb34f095c74b3bcce3ccc0af1904`), and a library link names the commit read.

`Contract` describes the linked library file. Where the operation's name is narrower, the judge problem asks only that part, and the rest waits in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>). `Key` names the sources that ask for the operation (`09-sources.md`, Scope Matching); a linked library not named there is a lead or has no source key.

| Row | Operation | Contract | Key | URL |
|---|---|---|---|---|
| 001 | sectionPointApprox (ratio m:n, internal or external) | two points and two weights whose sum (internal) or difference (external) is nonzero; the dividing point; O(1) | KAZUN | https://github.com/Kazun1998/library_for_python/blob/e57f66b/Geometric/Point.py |
| 003 | directionInPolygon (vertex and direction, locally inside) | CCW simple polygon, vertex index, direction; whether a short step from the vertex stays in the closed polygon; O(1), convex and reflex vertices | CKISEKI | https://github.com/OmeletWithoutEgg/ckiseki/blob/fe9bac8/codes/Geometry/DirInPoly.cpp |
| 008 | Affine2::fromPointPairs (three pairs); Affine2::rigidFromPointPairs (two pairs) | three non-collinear points and their images give the affine map; two points and images at equal distance give rotation plus translation; O(1) | KAZUN | https://github.com/Kazun1998/library_for_python/blob/e57f66b/Geometric/Affine.py |
| 009 | TriangleApprox::fromSides; TriangleApprox::fromSas; TriangleApprox::fromAsa; TriangleApprox::fromAas | three sides, or sides and angles; vertices of such a triangle with one side on the x axis; O(1) | KAZUN | https://github.com/Kazun1998/library_for_python/blob/e57f66b/Geometric/Triangle.py |
| 013 | orthogonalPolygonCoverage (offline, polygons covering each cell) | simple axis-parallel polygons in either orientation, may overlap each other, and Q cells; polygons covering each cell centre; O((V+Q) log(V+Q)) sweep of vertical edges | ATCODER | https://atcoder.jp/contests/abc211/tasks/abc211_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Orthogonal_Polygon_Coverage/components/body.inc |
| 013 | maxWeightRectanglePlacement (fixed width and height, weighted points) | points with signed weights, integer width and height; best sum in [l, l+w) x [b, b+h) with its lower-left corner, the empty choice allowed; O(n log n) sweep and lazy tree | YUKI, ATCODER | https://yukicoder.me/problems/no/3214 https://atcoder.jp/contests/abc327/tasks/abc327_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Maximum_Weight_Window/components/body.inc |
| 015 | ConvexPolygonQuery::chordMoments (area and centroid of the part cut off by a chord) | convex polygon, \|x\| <= 1e9; vertices i and j, exact doubled area and the centroid of the piece walked from i to j; O(n) build, O(1) query by prefix moments | ATCODER | https://atcoder.jp/contests/abc472/tasks/abc472_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Polygon_Chord_Moments.cpp https://github.com/firiexp/library/blob/c2ed521/geometry/polygon/polygon_integral.cpp |
| 015 | ConvexPolygonQuery::circleTangents (inner, outer) | CCW convex polygon and a circle strictly outside; the two tangent vertices for inner or outer tangents; O(log n) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/Polygon.h |
| 015 | ConvexPolygonQuery::closestPoint (external point) | strictly convex CCW polygon and a point; the nearest boundary point (hushuqi: with the distance, the point itself when inside); O(log n) through the tangents | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/Polygon.h https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_3_004.hpp |
| 017 | commonTangents (two disjoint convex polygons, outer and inner) | two disjoint CCW convex polygons and a flag; the two inner or the two outer tangents as vertex pairs; O(log n log m). ckiseki walks to one of the outer tangents | WLEUNG, CKISEKI | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/Polygon.h https://github.com/OmeletWithoutEgg/ckiseki/blob/fe9bac8/codes/Geometry/oldfiles/convex_hulls_tangent.cpp |
| 020 | IncrementalHull::pointTangents; IncrementalHull::circleTangents; IncrementalHull::hullTangents; IncrementalHull::closestPoint; IncrementalHull::lineIntersection; IncrementalHull::cut (halfplane) | hull under online insertion in an ordered set; tangents from a point, circle or second hull, nearest boundary point, chord of a line, in O(log n) (two hulls O(log n log m)); cut amortised | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/IncrementalConvexHull.h |
| 020 | IncrementalHull::extreme (direction) | points inserted online; the hull vertex farthest in a direction, O(log n) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/IncrementalConvexHull.h https://github.com/qandori/cp-library/blob/8c2a0e6/geometry/dynamic_convex_hull.hpp https://github.com/miscalculation53/library/blob/01a8b18/convex/convex_hull_trick_dot_product.hpp |
| 023 | polygonCircleUnionArea (simple polygons and disks together) | n CCW simple polygons and m circles; area of the union of all; edge and arc coverage sweep over all pairs, about O(E^2 log E) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/Polygon.h |
| 025 | l1OriginLineFit (line through the origin, least sum of L1 distances) | n int32 points, repeats counted; exact rational slope in [-1, 1] with an axis-swap flag and the exact cost; worst-case O(n) by weighted-median selection in both charts | ATCODER | https://atcoder.jp/contests/abc479/tasks/abc479_g https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/L1_Origin_Line_Fit/components/body.inc |
| 026 | Affine3Approx: apply, compose, inverse, translation, scaling, rotation (axis), reflection, projection | 3 x 3 matrix and a vector; composition and inverse in O(1), factories for each map | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/3d/AffineTransform3D.h |
| 026 | Sphere3::inverse; Sphere3::project; Sphere3::contains (sphere); Sphere3::disjoint | a sphere and a point or second sphere; inversion image, radial projection, and strict, touching or no containment and disjointness; O(1) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/3d/Sphere3D.h https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_6_013.hpp |
| 026 | planeSphereIntersectionApprox | sphere and plane; circle of intersection (centre, radius, plane normal), radius 0 when tangent, none when apart; O(1) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/3d/Sphere3D.h https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_6_013.hpp |
| 026 | sphereSphereIntersectionApprox | two spheres; circle of intersection with its plane, plus apart, contained, tangent and identical; O(1) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/3d/Sphere3D.h https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_6_013.hpp |
| 026 | Sphere3::contains (point); Sphere3::locate | sphere and point; 1 inside, 0 on, -1 outside (wesley), closed membership (hushuqi); O(1) | WLEUNG | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/3d/Sphere3D.h https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_6_007.hpp |
| 026 | triangularPrismLocate (point above, on or beside a triangle) | integer triangle and point, \|x\| <= 1e9; side of the point projected along the normal: inside, boundary, outside, or degenerate; exact, O(1) | YUKI | https://yukicoder.me/problems/no/622 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Integer_Geometry_3D/components/body.inc |
| 028 | KdTree::boxCount; KdTree::diskCount | static points in D dimensions; how many lie in a closed box (any D) or in a disk (the pruning test asserts D = 2); whole subtrees counted by their bounding box | WERY | https://github.com/wery0/CP-library/blob/9f81524/Data%20structures/KD-tree.cpp |
| 028 | KdTree::radius (points within a distance) | number of the points in a disk; the row reports their ids | WERY | https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Kd_Tree_Point_Extractor.cpp https://github.com/wery0/CP-library/blob/9f81524/Data%20structures/KD-tree.cpp |
| 029 | chordCrossingCounts (offline, chords by endpoint order) | M chords and Q query chords as label pairs in circle order; for each query the chords crossing it strictly inside, shared endpoints excluded, duplicates counted; O((M+Q) log(M+Q)) by sort and Fenwick | ATCODER | https://atcoder.jp/contests/abc405/tasks/abc405_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Chord_Crossing_Queries/components/body.inc |
| 029 | countTrapezoids (among n points) | distinct int32 points, collinear ones allowed; number of 4-subsets forming a nondegenerate trapezoid and a parallelogram; O(n^2 log n) by direction, line and midpoint groups | ATCODER, LEETCODE | https://atcoder.jp/contests/abc418/tasks/abc418_e https://leetcode.com/problems/count-number-of-trapezoids-ii/ https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Trapezoid_Count.cpp |
| 029 | minimumAreaTriangle (three points of a set, witness) | n points; the least doubled area over all triples, with the triple in wesley; collinear triples give 0; O(n^2 log n) by the rotating order of the points | WLEUNG, BRUNOVSKY | https://github.com/wesley-a-leung/Resources/blob/dfb32dd/Content/C++/geometry/2d/MinTriangleArea.h https://github.com/brunodccarvalho/competitive/blob/98617c1/code/geometry/all_point_pairs.hpp https://github.com/husqqq/hushuqi-algorithm-template/blob/6d37cc7/hushuqi%E7%AE%97%E6%B3%95%E7%AB%9E%E8%B5%9B%E6%A8%A1%E6%9D%BF/include/full/11_3_014.hpp |
| 031 | triangulatePoints (point set, not Delaunay) | distinct integer points, not all collinear; half-edge mesh of a triangulation of the hull; O(n) after sorting by x | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/geometry/triangulation.hpp |
| 033 | CircleArrangement: faces, faceGraph, locate | floating circles; vertical slabs at every critical x, cells joined by DSU; graph of the faces sharing an arc and the face index of a query point; about O(n^3 log n) | NOYA | https://github.com/noya2ruler/noya2_Library/blob/91736c7/geometry/partition_by_circle.hpp |
| 034 | polygonNestingForest (disjoint simple polygons, parent of each) | vertex list, edges and start offsets of non-touching polygons; the smallest polygon around each, from the edge above and below each vertex; O(V log V). Take the idea, not the code: the loop bound in the source mixes vertices and polygons | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/geometry/point_location.hpp |
| 042 | linearSeparator (two point sets, critical tangent or none) | n red and m blue integer points, no red equal to a blue; whether a strict separator exists and the red and blue point of the critical tangent; expected O(n+m), randomized incremental, exact | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/geometry/cuts.hpp |
| 045 | constrainedTriangulation (points and fixed non-crossing segments, not Delaunay) | distinct integer points and segments that may share endpoints; a triangulation keeping every segment, or only the inside of polygons with holes; O(n log n) sweep, half-edge output | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/geometry/triangulation.hpp |
| 065 | latticeOrientations (quarter turns matching two lattice point sets up to translation) | two int64 point lists; every one of the 4 rotations (8 with reflection) that maps source to target after a translation; O(n log n) | ATCODER | https://atcoder.jp/contests/abc218/tasks/abc218_c https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/Geometry/Lattice_Shape_Transforms.cpp |
| 080 | kochCurveApprox (depth) | two endpoints and a depth; the 4^depth + 1 points of the curve; O(4^depth) | AOJ | https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=ALDS1_5_C https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/geometry/floating.py |

Returned from the backlog by this section: `sectionPointApprox`, `commonTangents`, `IncrementalHull::extreme`, `planeSphereIntersectionApprox`, `sphereSphereIntersectionApprox`, `Sphere3::contains (point)`, `Sphere3::locate`, `KdTree::radius`, `triangulatePoints`.
