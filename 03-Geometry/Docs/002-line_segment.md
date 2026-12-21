# 002-line_segment.hpp — Evidence

Owned by package GE01 (geometry foundations, with `001-point.hpp`, `003-polygon.hpp` and `004-convexhull.hpp`). Every operation in the row has a test.

## Contracts

### Numeric Policy

The GE01 numeric policy in [00-notes.md](00-notes.md#rows-0104-ge01) applies.

### RationalPoint2

Normalized homogeneous coordinates `(x/d, y/d)` with `d > 0` and `gcd(|x|, |y|, d) = 1`; equality compares this canonical form. The constructor asserts `d != 0` and that no component equals the minimum `lll` value. Past a violated `d != 0` under `NDEBUG`, `(0, 0, 0)` normalizes by 1 instead of dividing by a zero gcd, so the result is meaningless but the call stays bounded (GE23 /finish, user decision 2026-11-15). Code that assigns the public fields must preserve the invariant. It is a construction result, not a rational arithmetic package. `approx()` converts each component to long double independently. Normalization takes `O(log(C))` Euclidean steps. `<<` is declared only when `lll` can be streamed, which `03-cpp.md` (Printing) has `01-template.hpp` provide; until it does (SUP35, when it converts the template), `RationalPoint2` values print through `debugView` alone.

### LinearKind, Linear2, IntersectionKind, LinearIntersection2

`Linear2` is a closed segment, a ray from `a` through `b`, or a full line; all endpoints are closed. For every kind, `a == b` is a singleton point. Integral endpoints satisfy `|coordinate| <= 10^9`, and every linear operation asserts this and a valid kind. In `LinearIntersection2` only the field matching `kind` has meaning: `p` for `Point`, `overlap` for `Segment`, `Ray` and `Line`. A segment overlap stores its endpoints in lexicographic order and reuses the original integral endpoints, so it is itself a valid `Linear2`. `<<` is declared only when `lll` can be streamed, which `03-cpp.md` (Printing) has `01-template.hpp` provide; until it does (SUP35, when it converts the template), `LinearIntersection2` values (`Linear2` prints now) print through `debugView` alone.

### contains, parallel, orthogonal, collinear

Exact. Membership covers singleton degeneracies. A zero direction is both parallel and orthogonal to every direction; `parallel` is row 01's vector `parallel` of the two directions. `collinear` asks whether all endpoints lie on one common line, so any two singletons are collinear.

### intersect

Handles all nine segment/ray/line kind pairs and reports empty, point, segment, ray or line. A nonparallel crossing is an exact `RationalPoint2`. Predicates use degree-2 products and point numerators are degree 3; no rational is ever multiplied by another.

Correctness: for nonparallel objects, Cramer's rule gives two parameters over the same determinant, and a positive denominator reduces segment and ray membership to exact integer comparisons. For collinear non-singleton objects, lexicographic order is monotone along the shared line, so intersecting their finite or infinite endpoint bounds gives the exact overlap kind. Singleton membership is handled before any division.

### canonicalLine

For `s.a != s.b` (asserted), returns `{A, B, K}` with `A x + B y = K` describing the supporting line, ignoring the kind. `(A, B) = canonicalDirection(perp(b - a))`, so `gcd(A, B) = 1` and `B > 0`, or `B == 0` and `A > 0`; `K = A a.x + B a.y`, with `|K| <= 4 * 10^18`. Two linear objects have equal keys exactly when their supporting lines coincide, so the key can count distinct lines in a map.

Correctness: `canonicalDirection` of the normal `perp(b - a)` gives one primitive representative per pair of opposite normals, and any point of the line then fixes `K`.

### lineFromEquation

`lineFromEquation(a, b, c, res)` (user decision 2026-11-12) builds a `Linear2` line for `a x + b y = c`. It asserts `(a, b) != (0, 0)`; every other `lng` triple is valid, `LLONG_MIN` included. A `Linear2` needs two distinct lattice points with `|coordinate| <= 10^9`, so it returns false when the line holds fewer than two, including when `gcd(a, b)` does not divide `c`; `res` is then unspecified. Otherwise `res = Linear2::line(P, Q)` with `P < Q` the two lexicographically smallest such points; `Q - P` is the primitive direction, with positive x, or zero x and positive y. `canonicalLine(res)` is `(a, b, c) / gcd(a, b)` with its sign fixed, so the two operations are inverse on lines that fit.

Correctness: `extendedGcd(a, b)` (Mathematics row 01) gives `g = gcd(a, b) > 0` and `a x + b y = g`. With `k = c / g`, `p = a / g` and `q = b / g`, the points `(k x + t q, k y - t p)` are all lattice points of the line; `(q, -p)` is primitive and sign-fixed lexicographically positive, so they increase lexicographically with `t`. Each coordinate bound gives a range of `t` by exact `ceilDiv` and `floorDiv` (a zero step keeps or rejects its fixed coordinate), and the two smallest are `t = lo` and `lo + 1` when `lo < hi`. Magnitudes: `|k|, |x|, |y| <= 2^63`, so `k x` fits `lll`, and every product `t q` evaluated lies within `10^9` of `-k x`. Cost: `O(log(max(|a|, |b|)))` time, `O(1)` storage.

`lineFromEquation` calls `extendedGcd`, `floorDiv` and `ceilDiv` of `05-Mathematics/001-mod_arithmetic.hpp` (batch MA01 of MA01; on 2026-11-12 that row was `partial` with these three implemented). It is the header's first include outside Core and Geometry, recorded as the batch prerequisite GE01 -> MA01. This suite's own fixtures check the results against an independent big-integer oracle, so a change there that breaks them fails here.

### latticeOnSegment, gridCellsCrossed

Lattice endpoints with `|coordinate| <= 10^9`; both return `lng`. `latticeOnSegment` counts the lattice points on the closed segment, `gcd(|dx|, |dy|) + 1`; a singleton gives 1. `gridCellsCrossed` counts the unit cells whose open interior meets the segment, `|dx| + |dy| - gcd(|dx|, |dy|)`; an axis-parallel or singleton segment gives 0.

Correctness: the lattice points of a segment with primitive step `(dx, dy) / g` are its `g + 1` multiples. The segment crosses `|dx|` vertical and `|dy|` horizontal grid lines in its interior; each crossing enters a new cell, except at the `g - 1` interior lattice points, where a vertical and a horizontal crossing coincide.

### projectLineApprox, reflectLineApprox, signedLineDistanceApprox

The line endpoints must differ, and the direction's length `l = |b - a|`, taken as `normApprox` (`hypot`), must be finite and positive (asserted). The signed distance is `cross(u, p - a) / l`, positive to the left of the directed line `a -> b`.

Every divisor is `l`, applied once per factor, and never `|u|^2` (the GE23 follow-up, 2026-12-20). A direction whose square underflows to a subnormal or overflows therefore keeps its result to rounding: `p = (0, 1)`, `a = (0, 0)`, `b = (3e-2474, 4e-2474)` gives distance 0.6 and projection `(0.48, 0.64)`, where the former `/ |u|^2` gave 0.6000147 and asserted on overflow. The numerators `(p - a) · u` and `cross(u, p - a)` stay exact for integral inputs, so a point on the line has distance exactly 0. For floating inputs the numerators are rounded products, so the result also needs `|p - a| * |b - a|` above the long double minimum, about `2^-16382`: `p = (0, 1) * 2^-8230`, `a = 0`, `b = (3, 4) * 2^-8230` gives 0, not `0.6 * 2^-8230`, because both numerators underflow.

Rounding is pinned (user decision 2026-11-12, divisor updated 2026-12-20): the projection is `a + u * ((p - a) · u / l / l)` measured from `a`, and `reflectLineApprox(p, a, b)` is `projectLineApprox(p, a, b) * 2 - p` in that order. Taken from `b`, the same value can round differently (the tester's `reflection rounds through the projection from a` regression).

### reflectDirectionApprox

Reflects the direction `v` across the direction of line `ab` (`a != b`): `u * (2 (v · u) / l / l) - v` with `u = b - a` and `l = |u|` as above, which is `2 proj_u(v) - v`, the outgoing direction of a ray hitting a mirror along `ab`. `v` follows the coordinate domain of points.

### lineDistanceApprox

The distance between line `ab` (`a != b`) and line `cd`: 0 when the lines are not parallel, otherwise `|signed distance of c from ab|`. `c == d` is allowed and gives the distance from point `c` to line `ab`. For integral inputs the parallel test is exact, because long-double differences and products of `|coordinate| <= 10^9` integers are exact.

### perpendicularBisectorApprox

For `a != b`, returns `{m, m + perp(b - a)}` with `m = (a + b) / 2`. Points closer to `a` lie to the left.

### angleBisectorApprox

For `a != o` and `b != o`, returns `{o, o + w * max(|oa|, |ob|)}`, where `w` points along the internal bisector of the angle `aob` and `|w|` lies in `[sqrt(2), 2]`. For angles up to a right angle, `w` is the sum of the two unit arms; for obtuse angles it is the perpendicular of their difference, which avoids cancellation near a straight angle. At an exactly straight angle (exact for integral inputs) it is the counterclockwise normal of `oa`. The second point lies at least the longer arm's length away, so the direction recovered from the two points has relative error about `ulp(coordinate) / arm length`.

Correctness: `|u| = |v| = 1` makes `u + v` orthogonal to `u - v`. `u + v` has length at least `sqrt(2)` when `u · v >= 0`, and `u - v` when `u · v < 0`, so each branch takes the well-conditioned vector. The sign of `perp(±(u - v))` follows `cross(u - v, u + v) = 2 cross(u, v)`.

### pointSegmentDistanceApprox, segmentDistanceApprox

Singleton segments are allowed. An interior distance uses the perpendicular height, which avoids subtracting nearly equal projected coordinates. Rounding is pinned (user decision 2026-11-12, end tests rewritten 2026-12-20 without a squared length): with `u = b - a` and `v = p - a`, the result is `|v|` when `a == b` or `v · u <= 0`, `|v - u|` when `(v - u) · u >= 0` (the former `n >= |u|^2`), and `|cross(u, v)| / l` strictly between, `l = |u|` by `hypot`; at the far end the height could round differently from `|p - b|` (the tester's `distance at the far endpoint` regression). For integral inputs the dot and cross products are exact, so swapping a segment's endpoints gives identical bits and a point on the segment gives exactly 0.

`closestPointOnSegmentApprox(p, a, b)` returns the point of the segment nearest `p` by the same end tests: `a`, `b`, or `a + u * ((v · u) / l / l)` between (SHOHAG `project_from_point_to_seg`, TRUNG `distToLineSegment`'s witness); `a == b` returns `a`.

`segmentsCross(a, b, c, d)` is true exactly when the integral segments `ab` and `cd` meet in one point interior to both: the exact `orient` signs of each pair's endpoints against the other segment are strictly opposite (BENQ `strictIsect`, INDY `isCrossIntersect`). Touching, an endpoint on the other segment and collinear overlap are all false.

`segmentDistanceApprox` takes integral endpoints and returns 0 when `segmentsCross`, else the least of the four endpoint-to-segment distances. Every other contact puts an endpoint on the other segment, where that distance is exactly 0: with `|coordinate| <= 10^9` the differences, dot product, squared length and cross product are integers below `2^64` and exact in long double. GE01 therefore removed the former explicit touching tests (mutation survivors, 2026-11-12).

Correctness: a disjoint segment pair attains its minimum distance at an endpoint projected onto the other segment, and an intersecting pair has distance zero. Each call takes constant time and storage.

### ccw

`ccw(a, b, c)` takes exact integral points with `|coordinate| <= 10^9` and asserts `a != b`. It returns ei1333's five codes, which are AOJ CGL_1_C's five answers:

| Code | Meaning |
|---|---|
| `+1` | `c` strictly counterclockwise of `a → b` |
| `-1` | `c` strictly clockwise of `a → b` |
| `+2` | `c` on the line strictly behind `a` |
| `-2` | `c` on the line strictly beyond `b` |
| `0` | `c` on the closed segment, endpoints included |

It composes `orient`, then `contains` on `Linear2::segment(a, b)`, then the sign of `(c - a) · (b - a)` to separate behind from beyond.

### Line Constructions: perpendicularLineApprox, shiftLineApprox, lineFromSlopeApprox, lineFromEquationApprox, lineEquationApprox, pointAlongApprox

Rounded long double, returning a line as two points whose left side is positive, like `perpendicularBisectorApprox` (SHOHAG, TRUNG, INDY):

- `perpendicularLineApprox(p, a, b) = {p, p + perp(b - a)}`, the line through `p` perpendicular to `ab`; `a != b` (asserted).
- `shiftLineApprox(a, b, d) = {a + z, b + z}` with `z = d * normalApprox(b - a)`, line `ab` moved by `d` to its left (right for `d < 0`).
- `lineFromSlopeApprox(p, m) = {p, p + (1, m)}`, the line through `p` with slope `m`, directed toward `+x`.
- `lineFromEquationApprox(a, b, c)` is the line `a x + b y = c` for real `(a, b) != (0, 0)` (asserted through `unitApprox`): its foot from the origin `n * (c / |(a, b)|)` with `n` the unit normal, then that point plus `rotateCW(n)`, a unit step, so `a x + b y > c` lies on the left. The exact lattice form is `lineFromEquation`.
- `lineEquationApprox(a, b)` returns `{A, B, K}` with `(A, B) = normalApprox(b - a)`, the unit left normal, and `K = (A, B) · a`, so `A x + B y - K` is the signed distance (to rounding) and `A x + B y = K` the line. For integral input the exact, gcd-normalized key is `canonicalLine`.
- `pointAlongApprox(a, b, d) = a + d * unitApprox(b - a)`, the point at signed distance `d` from `a` toward `b != a`.

### bresenhamLine, ddaLineApprox

- `bresenhamLine(a, b)` takes integral endpoints with `|coordinate| <= 10^9` and returns the `n + 1` points, `n = max(|dx|, |dy|)`, of the 8-connected digital segment from `a` to `b`. Step `i` advances one unit along the major axis, and its minor offset is the integer nearest the exact segment, ties away from `a`: `floor((2 i m + n) / (2 n))` with `m = min(|dx|, |dy|)`. It is the all-octant integer error form of NTNU's graphics notes (which link Zingl's paper on it, not fetched; no claim here rests on that paper), with the error `e` and `2 e` within `4 * 10^9` (`lng`). Cost `O(n)` time and output.
- `ddaLineApprox(a, b)` is NTNU's DDA for real endpoints (a slower algorithm kept because its domain is wider; `00-notes.md`, GE01 Re-audit Decisions (2026-12-20)). It takes any finite `T` with `|coordinate| <= 10^9` (asserted) and returns the points `llround(a + (b - a) * i / n)` for `i = 0..n` with `n = ceil(max(|dx|, |dy|))`, halves rounded away from zero, and a single point when `a == b`. Consecutive points differ by at most one in each coordinate, up to rounding at exact halves. NTNU accumulates `p += gap`; the product form here has the same cost without accumulated drift.

### lineIntersectionApprox

`lineIntersectionApprox(a, b, c, d)` intersects the lines `ab` and `cd`. It accepts any `Point2<T>`, floating `T` included, so it is wider than the integral `intersect`. Integral inputs need `|coordinate| <= 10^9` (asserted); floating inputs must be finite. After the conversion to long double it asserts that `|u|^2` and `|v|^2` are finite and positive and `|c - a|^2` is finite (probes `line-intersection-underflow`, `-overflow`, `-far`), as the other floating constructions do, since a squared length that underflows to 0 or overflows makes the rounded crossing meaningless. It returns:

- `{Point, x}` with the crossing `x = a + u * (((c - a) × v) / (u × v))`, where `u = b - a` and `v = d - c`;
- `{Empty, {}}` for distinct parallel lines;
- `{Line, {}}` for coincident lines.

The arithmetic is rounded long double with no tolerance. The parallel test is the rounded `u × v == 0`, so nearly parallel lines give a far, ill-conditioned crossing. KACTL `lineInter` returns `1`, `0` and `-1` for these three cases.

### linearDistance2, linearDistanceApprox

`linearDistance2<Q = Rational<lll>>(s, t)` is the exact squared Euclidean distance between two closed `Linear2` sets, for all nine kind pairs. A singleton (`a == b`, any kind) is a point, so this one operation covers every point, segment, ray and line pair, as CGAL `squared_distance` does. The result is 0 exactly when `intersect(s, t)` is not `Empty`. The domain is that of `Linear2` (`|coordinate| <= 10^9`, asserted by `intersect`). `Q` is Core `Rational<lll>` (`01-Core/11-rational.hpp`); another type needs construction from `lll` and `(lll, lll)` and `<`, and for `linearDistanceApprox` also `toLongDouble()`. `linearDistanceApprox(s, t)` is the square root after that one long double conversion.

Correctness:
- For two disjoint closed convex sets, a nearest pair with both points in the relative interiors makes the connecting segment perpendicular to both directions. The objects are then parallel, and the distance is constant along the overlap, so an endpoint also attains it. Hence the minimum over the endpoints of each object (the ray origin, both segment ends, a singleton's point) against the other object is exact; two disjoint lines are parallel, and `s.a` against `t` attains it.
- For a point `p` against `z = (a, b)`, the parameter `n = (p - a) · (b - a)` against `d = |b - a|^2` picks the nearest endpoint when it clamps; otherwise the squared height is `((b - a) × (p - a))^2 / d`.
- Magnitudes: the cross product is at most `|b - a| * |p - a| <= 8 * 10^18`, so its square, at most `6.4 * 10^37`, fits `lll`, and `d <= 1.6 * 10^19`.
- `Rational` normalizes by the gcd and compares exactly with wide products.
- Cost: `intersect` is `O(log(C))`, and the `O(1)` candidate rationals are each normalized in `O(log(C))`.

### Legacy Mapping

| Removed (prune, 2026-10-12) | Replacement |
|---|---|
| `onSegment(p, a, b)` | `contains(Linear2::segment(a, b), p)` |

### Lite Forms

`002-line_segment_lite.hpp` (`03-cpp.md`, Lite Forms) holds one form for each of the 23 operations that `grab` prints in more than 88 lines, over the folder's `PLite<T>` (`00-notes.md`, Lite Forms): `containsLite`, `parallelLite`, `orthogonalLite`, `collinearLite`, `ccwLite`, `intersectLite` (all nine kind pairs and every overlap kind), `linearDistance2Lite`, `linearDistanceApproxLite`, `projectLineApproxLite`, `reflectLineApproxLite`, `reflectDirectionApproxLite`, `signedLineDistanceApproxLite`, `lineDistanceApproxLite`, `shiftLineApproxLite`, `lineFromEquationApproxLite`, `lineEquationApproxLite`, `pointAlongApproxLite`, `angleBisectorApproxLite`, `lineIntersectionApproxLite`, `pointSegmentDistanceApproxLite`, `closestPointOnSegmentApproxLite`, `segmentsCrossLite` and `segmentDistanceApproxLite`, with the helpers `paramLite`, `orientLite`, `lessLite` and `pointLinear2Lite`. Grab prints each in 16 to 58 lines with what it uses.

- Interface: a segment, ray or line is `a, b, k` with `k` 0, 1 or 2 for the three kinds; `parallelLite`, `orthogonalLite` and `collinearLite` take four points. `LinearIntersectionLite<T>{kind, p, q, d}` keeps the full kind codes 0 to 4: a crossing is `p / d` with `d > 0`, not reduced, and an overlap is the points `p` and `q`; it keeps a `debugView` hook and no `<<`. `linearDistance2Lite` returns the reduced pair `{numerator, denominator}`, denominator positive, in place of `Q`. `lineIntersectionApproxLite` returns `pair<int, PLite<T>>` with the codes 0, 1 and 4.
- `linearDistance2Lite` finds a proper crossing by its parameter test and every other contact through the endpoint candidates, which then give 0, without calling `intersectLite`: the same result in fewer lines.
- The exact forms equal the full operations whenever their products fit `T` (`lll` for `|coordinate| <= 10^9`); the floating forms compute in `T` with `std::hypot` as the header does, bit for bit equal on long double. `segmentDistanceApproxLite` takes a floating `T`, and its crossing test is exact only when the cross products of coordinate differences are exact in `T`, as in long double for `|coordinate| <= 10^9`.
- Left out: `Linear2`, `RationalPoint2` and `IntersectionKind` (the point-and-code interface above), the `Q` parameter, and every assertion, since none keeps memory access in bounds; no form has a precondition probe.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `RationalPoint2`: the normalizing constructor.
  - Guard, `lll g = max(gcd(gcd(x, y), d), lll(1));`: past a violated `d != 0` under `NDEBUG`, `(0, 0, 0)` divides by 1 instead of by a zero gcd, so the call stays bounded; with assertions on, `d != 0` already makes the gcd positive.
- `lineFromEquation`: the divisibility test.
  - Guard, `if (!g || c % g) { return false; }`: past a violated `(a, b) != (0, 0)` under `NDEBUG`, `g = 0` returns false instead of taking `c % 0`, which raises SIGFPE (review 2026-12-21); with assertions on, `g > 0` already.
- `bresenhamLine`: the step loop.
  - Guard, `for (lng i = max(dx, dy); i > 0; --i) {`: the loop runs the `max(dx, dy)` steps that size the reservation instead of testing `p != b`, which past a violated coordinate bound under `NDEBUG` (`LLONG_MIN` to `LLONG_MAX`, where `b.x - a.x` wraps) needed about `2^64` steps and grew until killed (review 2026-12-21); within the domain the algorithm moves the major axis by one each step, so it reaches `b` after exactly `max(dx, dy)` steps and the output is unchanged.
- `ddaLineApprox`: the step count.
  - Guard, `lng n = m <= 4e9L ? lng(m) : 0;`: past a violated coordinate bound under `NDEBUG` (a NaN, an infinity or a coordinate beyond `10^9`), `n` becomes 0 instead of `llround`'s unspecified value, which at `-O2` let the loop and the allocation run unbounded (review 2026-12-21); within the domain `m <= 2 * 10^9`, so the test never binds.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/002-line_segment_tester.py` runs the optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan/UBSan builds of the shared runner [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>). Quick mode omits the sanitizers and shrinks the exhaustive and random corpora; stress mode extends them.

| Operation | Test | Oracle |
|---|---|---|
| `RationalPoint2`: normalization, equality, `approx` | `002-line_segment_tester` | Python Fraction |
| Lite forms: `containsLite`, `parallelLite`, `orthogonalLite`, `collinearLite`, `intersectLite`, `LinearIntersectionLite` | `intersectionFixture`, `equationFixture`, `values` on `Lite` (`PLite<lll>`) | Exact equality with the full operation, which the Python `Fraction` topology checks |
| Lite forms: `ccwLite`, `segmentsCrossLite` | `ccwFixture`, `crossFixture`, `values` on `Lite` | Exact equality with the full operation; implicit-equation and `Fraction` oracles |
| Lite forms: `linearDistance2Lite`, `linearDistanceApproxLite` | `distanceFixture`, `values` on `Lite` | The equal reduced pair; relative 4 ulp against the full result and the 80-digit root |
| Lite forms: the 16 floating forms from `projectLineApproxLite` to `segmentDistanceApproxLite` | `metricFixture`, `lineCase`, `extremeFixture`, `unitCase`, `unitFixture`, `constructionFixture`, `values` on `Lite` (`PLite<long double>`) | Bit for bit equal to the full result; `Decimal` and `Fraction` oracles |
| `LinearIntersectionLite` `debugView` | `printing()` | Literal text for an empty, a point and a segment result |
| `RationalPoint2`, `Linear2`, `LinearIntersection2`: `<<` and `debugView` | `printing()`, with the tester's own `lll` stream `<<` declared before the include so the `lll`-backed types print: rationals `0 0 1`, `-2 3 1` and one past 64 bits; linear objects default `0 0 0 0 0`, ray `0 0 1 1 1`, line `-1 2 3 -4 2`; intersections empty, point and segment; every hook's `name=value` fields | Literal expected text |
| `Linear2` factories, `LinearKind`, `contains` | Membership including singleton degeneracies; every fixture also checks `contains(Linear2::segment(s.a, s.b), p)` whatever the kind of `s` | Python Fraction topology via implicit line equations |
| `parallel`, `orthogonal`, `collinear` | `002-line_segment_tester` | Python Fraction topology; an orthogonality bit from exact dot products |
| `intersect`, `IntersectionKind`, `LinearIntersection2` | Every line/segment/ray intersection pair with all five output kinds, reversed operands, and singleton degeneracies (54,256 Fraction topology fixtures) | Python Fraction topology via implicit line equations |
| `canonicalLine` | Key equality against same-line bits, normalization, endpoint incidence and extreme constants | Python Fraction same-line bits |
| `lineFromEquation` | `equationFixture()` (tag `E`): all 12^3 triples of the extremes `LLONG_MIN`, `LLONG_MAX`, `±2^62`, `±(10^9 + 1)`, `±10^9`, `±1`, 0; box-edge lines with exactly 0, 1 or 2 points (steps `2 * 10^9`, `2 * 10^9 ± 1`, corners), scaled up to the `lng` limit; seeded small, large-gcd, non-divisible, axis and huge triples; round trip through `canonicalLine` and `contains` | Python modular-inverse solution with exact Fraction ceil/floor parameter bounds, itself checked against brute enumeration of a 7 x 7 box and five hand-worked cases |
| `projectLineApprox`, `reflectLineApprox`, `signedLineDistanceApprox`, `pointSegmentDistanceApprox`, `segmentDistanceApprox` | Projection, reflection, signed and unsigned distances (3,902 metric fixtures) | 80-digit Decimal references |
| `lineDistanceApprox` | Parallel, antiparallel, crossing and point-line inputs | 80-digit Decimal references |
| `perpendicularBisectorApprox`, `angleBisectorApprox`, `reflectDirectionApprox` | Both bisectors including near-straight and exactly straight angles; ray reflection (6,044 construction fixtures) | 80-digit Decimal references, including a bisector reference built from the plain unit sum |
| `ccw` | All grid triples, random 10^9 points, collinear points at 10^9 scale, extreme corners; antisymmetry `ccw(b, a, c) == -ccw(a, b, c)` | Line-equation side and an exact rational parameter along one axis |
| `lineIntersectionApprox` | Integral pairs as `lng`, `int`, `double`, `long double`; each pair swapped and reversed; exactly representable floating fixtures (general, parallel, coincident) and random well-separated lines | Python `Fraction` solution of the two line equations; exact kind, scale-aware point tolerance |
| `linearDistance2` | All grid pairs of every kind (singletons, touching, crossing, same line, parallel, rays toward and away), extreme 10^9 pairs, near-parallel pairs, a fixed 4·10^18 cross product squared before reduction; reduced fraction with positive denominator, zero exactly when `intersect` is not `Empty`, symmetry and reversed endpoints | Exact Python minimization of the quadratic over each parameter box or half-line, face by face, with its own contact oracle and no call to `intersect` |
| `linearDistanceApprox` | The `linearDistance2` cases | 80-digit square root, relative tolerance 4 ulp |
| `latticeOnSegment`, `gridCellsCrossed` | All pairs of a 5×5 grid, random `[-12, 12]` pairs, and the `±10^9` diagonal and coprime extremes (681 lattice/cell fixtures) | Lattice-point enumeration and exact Fraction cell-interior tests that do not use gcd |
| `projectLineApprox`, `reflectLineApprox`, `signedLineDistanceApprox`, `pointSegmentDistanceApprox`, `reflectDirectionApprox` at extreme magnitudes | Tag `U`: 726 fixtures in full, small integers times `2^e` with `e` near ±8190, ±8230, -16250 and 0, so that `abs(b - a)^2` underflows or overflows; literal `p = (0, 1)`, `a = 0`, `b = (3e-2474, 4e-2474)` and `(3e2466, 4e2466)` giving distance 0.6, projection `(0.48, 0.64)`, reflection and reflected direction `(0.96, 0.28)`; an `LDBL_MAX` segment of height 1 | Exact Python `Fraction`, relative tolerance `64 * eps` |
| Exact zero on contact | Every `I` fixture: `pointSegmentDistanceApprox == 0` exactly on the segment, `signedLineDistanceApprox == 0` exactly on the line, `segmentDistanceApprox == 0` exactly when the segments meet | Python membership bits; an `lll` cross product in the tester |
| `segmentsCross` | Tag `S`: all grid quadruples and seeded `10^9` pairs with endpoint touches, lattice crossings and collinear overlaps (11,854 fixtures in full), each in 3 argument orders; a crossing pair has distance 0 | `Fraction` parameters strictly inside `(0, 1)` for both |
| `closestPointOnSegmentApprox` | Tag `M` fields for `lng`, `long double` and `double`; singleton segments return `a`; tag `U` extremes | `Fraction` projection clamped to `[0, 1]` |
| `perpendicularLineApprox`, `shiftLineApprox`, `lineFromSlopeApprox`, `lineEquationApprox`, `pointAlongApprox`, `lineFromEquationApprox` | Tag `K`: 2,148 fixtures in full for `lng`, `long double` and `double`; literal `y = 3`, `x = -2`, a 3-4-5 direction and a left shift of `+y` | 40-digit `Decimal` unit normals; exact integer and dyadic identities (the equation residual equals the signed distance; the equation line satisfies its equation at both points and runs along `b - a`) |
| `bresenhamLine` | Tag `B`: every pair of `[-4, 4]^2` (`[-2, 2]^2` quick), seeded pairs up to 200 steps at ±10^9, one 100,000-step line; unit 8-connected steps, reversal without ties, a literal tie at the bound | Python `floor((2 * i * m + n) / (2 * n))` with a tie flag |
| `ddaLineApprox` | Tag `A`: 6,959 fixtures in full on integral and dyadic endpoints for `double`, `long double`, `float` when exact and `lng`, `int` when integral; a single point, a step below one unit, the ±10^9 bound | Exact `Fraction` recomputation, halves away from zero; cases within `1e-9` of a half skipped |
| Preconditions | 53 assertion probes (`line-equation-zero` for `(a, b) == (0, 0)`; 2026-12-20: `metric-underflow` removed, since the hypot divisor makes it a valid input, now a regression; `metric-overflow` redefined as `projectLineApprox` with `b - a` overflowing; added `signed-distance-overflow`, `closest-overflow`, `closest-large`, `cross-large`, `bresenham-large`, `bresenham-large-start` (2026-12-21, the first endpoint's check), `slope-large` (2026-12-21, `lineFromSlopeApprox`'s coordinate check), `dda-large`, `dda-large-integral`, `dda-nan`, `perpendicular-singleton`, `shift-singleton`, `equation-approx-zero`, `line-equation-approx-singleton`, `along-singleton`) | Expected assertion failure in a subprocess |
| The Lite point type `PLite` every form of the file opens with: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` (2026-12-21) | Hand-computed literals |

Approximate checks use scale-aware tolerances on these fixtures; they do not establish a universal error bound for ill-conditioned floating inputs.

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, mewt 4.0.0, Python 3.14, GNU++20. The final checks of GE01, `python3 '96-Local Testing/07-checks.py' GE01` (`05-testing.md`, Package Checks), ran on 2026-12-20 and, after the independent review's fixes, again in full on 2026-12-21 over the four headers together: 57 of 61 stages passed, and the four mutation samples failed only until their survivors got the notes below, which the check reads. After `/finish GE01`'s review fixes they ran again in full on 2026-12-21: 57 of 61 stages passed, the four mutation stages failing only on the records of the changed blobs; each sample was then rerun with `04-mutation.py sample` over every line changed since `master` and recorded below. After the polygon fixes that the review of `/finish GE01`'s changes asked for, the checks ran a last time on 2026-12-21: all 61 stages passed in 2,026 s; the tables show the counts of that run, and the memory peaks of the run before, since the unchanged suites replayed their cached results.

| Stage | Result |
|---|---|
| `002-line_segment full g++` | PASS, 9,142,758 checks per configuration, 53 assertion probes, `MEMORY peak=1256MB` |
| `002-line_segment full g++-14` | PASS, the same, `MEMORY peak=1221MB` |
| `002-line_segment stress` | PASS, 22,441,078 checks, `MEMORY peak=1133MB` |
| `002-line_segment coverage` | PASS, listing below |
| `002-line_segment mutation` | samples below |
| `extraction ops`, `testers` and `lite` for `002-line_segment` | PASS (every row operation and Lite form extracted and compiled on g++ and g++-14, each form within 88 lines) |
| `migration`, `integration`, `workspace`, `consistency`, `braces` | PASS |
| quick mode of the dependent `03-Geometry` testers 005–011, 013–017, 019 and 054, and full mode of the changed tool testers | PASS |

```bash
python3 '96-Local Testing/07-checks.py' GE01
python3 '96-Local Testing/03-Geometry/002-line_segment_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/002-line_segment_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/002-line_segment_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `a3721d1f99f4`; `05-testing.md`, Coverage), the stage `002-line_segment coverage` of the run above:

Coverage run (2026-12-21, lite blob `7722f12c1eef`), the same stage, for `002-line_segment_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/002-line_segment_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 221 lines with a counter in 2 builds, 3 never executed; no function body without a counter; Lite: 140 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/002-line_segment_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 101 branches, 15 with an outcome never taken; Lite: 75 branches, none with an outcome never taken
```

- Lines never executed: 11 (`RationalPoint2() = default`) and the assertions on 254 (`perpendicularLineApprox`) and 285 (`perpendicularBisectorApprox`). Each runs, but the optimized and `-O1` checked builds fold its code into the caller or the function's first line, so gcov records no count there (a code placement the compiler decides).
- Branch outcomes never taken: the false outcome of `RationalPoint2`'s defaulted `==` (line 20), which the compiler generates; the failure paths of the assertions on lines 13, 58, 67, 69, 99, 159, 207, 219, 254, 285, 291 and 301; and two guards reached only past a violated precondition (Internals): the true outcome of `!g` on line 167 and the false outcome of `m <= 4e9L` on line 209.

Mutation sample (2026-12-21, header blob `a3721d1f99f4`): 47 of 50 killed; equivalent: 282 `reserve` changes the capacity, never the contents; 489 `max` is symmetric; 1592 `0` and `0.0` return the same `long double` (identical binaries)

Mutation sample (2026-12-21, lite blob `7722f12c1eef`): 49 of 50 killed; equivalent: 1018 a segment (k = 0) sets both bounds and returns above, so k <= 1 here means k == 1

## Benchmarks

`segmentDistanceApprox` against `linearDistanceApprox` on random segment pairs, from the shared GE01 driver: [004-convexhull.md](004-convexhull.md#benchmarks) (2026-11-12: 16.2 to 18.5 times faster).

## Sources

GE01 run of 2026-12-20 (sources with their SHA-256 and the parts read): [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-12-20).

The implementation was written independently from the geometric identities. Notebook implementations were compared, not copied as correctness guarantees. Completeness-sweep sources: [00-sources.md](00-sources.md#ge01-completeness-sweep-fetched-2026-10-07); candidates not adopted: [00-notes.md](00-notes.md#ge01-completeness-decisions-2026-10-07). GE01 re-audit sources: [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-11-11); its decisions: [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-11-11).

- [KACTL team notebook PDF](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/kactl.pdf), saved November 24, 2024 edition: printed pp. 16–18 (line and segment), read for operations, overflow warnings and degeneracy conventions.
- [Stanford ICPC notebook, 2015–16 PDF](https://raw.githubusercontent.com/jaehyunp/stanfordacm/master/notebook.pdf), miscellaneous geometry section 2.2, pp. 6–7. Its approximate EPS predicates are not adopted for exact integer topology or sorting.
- Legacy: `OLD/Team Notebook/src/geometry/intersection.cpp` and its counterparts in `algs.cpp` and `algsbetter.cpp`. This header covers their segment and line intersection, with explicit widening and degeneracy contracts. The historical name `isIntscLinSeg` is not a compatibility API; consumers of the old coefficient-form line intersection migrate to endpoint-defined `Linear2`. The circle routines of the old `intersection.cpp` are covered by `006-circle.hpp` ([evidence](006-circle.md)). The legacy bytes are untouched.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 二维计算几何基础, 线段相交, 直线交点, 点到直线距离, 点到线段距离, 线段间距离, 点到直线投影, 中垂线, 线段上整点.
Aliases (GE01, 2026-12-20): closest point on segment, project point to segment, proper segment intersection, strict segment intersection, perpendicular through point, shift line, parallel line at distance, line from slope, line from ax + by = c, line equation from two points, point along line, Bresenham, digital line, rasterize segment, DDA line, 布雷森漢姆, 直线光栅化, 点到线段最近点, 平移直线.
Aliases (GE01): ccw, counterclockwise test, exact segment distance, squared segment distance, line-line intersection, line from equation, line from coefficients, ax + by = c, 顺逆时针判断, 两直线交点, 直线一般式.

## History

- 2026-09-27: original GE01, full suite (seed 20260927, 1,152,578 checks) passed on g++ 16.
- 2026-10-07: re-audit, implemented the seven missing line operations plus `canonicalLine`; 5 findings fixed (complexity comments, explicit `approx` casts, `LinearIntersection2` comment, braces, comment cap); full suite and stress passed on g++ 16; two-translation-unit GE01 smoke, a `-Wall -Wextra -Wconversion` sweep over all eight `T` and `02-integration.py --sanitizers` passed; independent review confirmed three package defects, all fixed (none in this header).
- 2026-10-12: prune, removed `onSegment` (cases moved to `contains` on `Linear2::segment`; call sites in `segmentDistanceApprox`, `017-polygon_distance.hpp` and the 10 and 16 testers migrated); full suite passed on g++ and g++-14, stress passed.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (`grab --find`): OI Wiki page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed. Header edit for `-Werror`: `[[maybe_unused]]` on names only an `assert` uses, no logic change; no mutation campaign in SUP25 (user decision 2026-11-10).
- 2026-11-12: GE01 re-audit (GE01, started 2026-11-11): added `ccw` (its first form checked coordinates only on the collinear path; it now checks all three points), `lineIntersectionApprox`, `linearDistance2` (Core `Rational<lll>` as `Q`, user decision 2026-11-11) and `linearDistanceApprox`; the header includes `01-Core/09-rational.hpp`; independent review: 4 findings fixed (`lineIntersectionApprox` finiteness assert with 3 probes, `linearDistanceApprox` forwarding `Q`, `segmentDistanceApprox` recorded as kept in `duplicates.md`, the probe count); first mutation campaign, whose survivors added 5 probes and 2 pinned-rounding regressions (user decision 2026-11-12) and removed the dead absolute values before `gcd` and the touching tests of `segmentDistanceApprox`; full, `CXX=g++-14` full, stress, extraction and `02-integration.py` passed.
- 2026-11-12: /finish GE01: added `lineFromEquation` by user decision (include of `05-Mathematics/001-mod_arithmetic.hpp`, batch prerequisite GE01 -> MA01); the `Q` contract names `toLongDouble`; `w` renamed; the `segmentDistanceApprox` keep measured (16.2 to 18.5 times faster); changed-lines mutation campaign; full suite passed on g++ and g++-14, stress passed.
- 2026-11-15: /finish GE23 (user decision 2026-11-15): the `RationalPoint2` constructor normalizes by `max(gcd, 1)`, so `(0, 0, 0)` past a violated assertion under `NDEBUG` no longer divides by zero; changed-lines mutation campaign; full suite passed on g++ and g++-14, extraction and `02-integration.py` passed.
- 2026-11-15: mutation record (mewt 4.0.0, 1 changed line): 2 killed of 5, 3 equivalent survivors; earlier campaigns 2026-11-12 (whole file, a sample of 500 of 1,153; the simplified `gcd` and crossing test; `/finish GE01`'s changed lines), their open survivors equivalent; tests added: 5 probes and 2 pinned-rounding regressions (2026-11-12); full record: `git show 'bfa4ff3:03-Geometry/Docs/002-line_segment.md'`.
- 2026-12-20: GE01 run (`/package GE01`, to 2026-12-21): `projectLineApprox`, `reflectLineApprox`, `reflectDirectionApprox` and `signedLineDistanceApprox` divide by the `hypot` length (follow-up 1); added `bresenhamLine` and `ddaLineApprox` (omission sweep); converted (comment shapes, 135-character layout, `debugView` hooks on `RationalPoint2`, `Linear2` and `LinearIntersection2`, the `// guard` in `RationalPoint2`, Contracts); 23 Lite forms in `002-line_segment_lite.hpp`; probe `metric-underflow` removed as now valid, `bresenham-large-start` added from the mutation sample; final checks passed (Commands and Results).
- 2026-12-21: GE01 independent review (`@reviewer`, xhigh), fixes here: guards on `ddaLineApprox`'s step count and on `lineFromEquation`'s zero gcd past violated preconditions; the domain clauses of `parameter`, `latticeOnSegment`, `gridCellsCrossed` and `bresenhamLine`; probe `slope-large`; final checks rerun in full and passed (Commands and Results).
- 2026-12-21: `/finish GE01` review (`@reviewer`, xhigh, 14 findings, all fixed). Here: `bresenhamLine` runs a fixed `max(dx, dy)` steps, so it stays bounded past a violated coordinate bound (Internals); the domain clauses of `contains`, `ccw`, `segmentsCross` and `segmentDistanceApprox` state the coordinate bound; the printing of the `lll`-backed types documented. Final checks rerun (Commands and Results); mutation samples over every line changed since `master`: header 47 of 50, Lite 49 of 50.
