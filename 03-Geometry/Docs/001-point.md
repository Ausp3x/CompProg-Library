# 001-point.hpp — Evidence

Owned by package GE01 (geometry foundations, with `002-line_segment.hpp`, `003-polygon.hpp` and `004-convexhull.hpp`). Every operation in the row has a test.

## Contracts

### Numeric Policy

The GE01 numeric policy in [00-notes.md](00-notes.md#rows-0104-ge01) applies.

### Point2, Point3, Point, Dpoint

Value types with a defaulted lexicographic `<`, `==`, unary `-`, and compound and binary `+ - * /`. Unary minus and `perp` convert back to `T` explicitly, so for `int8_t` and `int16_t` the negated value must fit `T`, as for all vector arithmetic. Integral `/` truncates toward zero and asserts `k != 0`; quotients must fit `T`. `cast<U>()` requires values in `U`'s range, and floating destinations may round. `point` is `Point2<lng>` and `dpoint` is `Point2<long double>`.

Streams (user decision 2026-11-12): `os << p` writes the coordinates separated by single spaces, each through unary `+`, so `int8_t` prints as a number; the stream's format flags and precision apply. `is >> p` reads the coordinates in order, `int8_t` through `int`, and assigns `p` only when every coordinate was read and fits `T`. After a failed extraction, or an `int8_t` value out of range (failbit set), `p` keeps its prior value. Each operator exists only when the stream has that operation for `T` (not for `lll` or `__float128`), so a requires-check such as the debug header's sees no `<<` there.

### dot, cross, perp, norm2, dist2, orient, triple, tetraVolume6

These return exact `lll` results for integral `T` (a `Point3<lll>` for the 3D `cross`) and `long double` otherwise. `perp` rotates counterclockwise by a quarter turn and keeps `T`. `rotateCW(a) = -perp(a) = (a.y, -a.x)` is the clockwise quarter turn (user decision 2026-11-12); as a composition of `perp` and unary minus it needs both `-a.x` and `-a.y` to fit `T`. `orient(a, b, c)` is the sign of `cross(b - a, c - a)`, `+1` meaning counterclockwise. `triple(a, b, c) = a · (b × c)`. `tetraVolume6` is six times the oriented volume of `abcd`.

Correctness: these are the standard determinant and scalar-product identities, with promotion before any subtraction or multiplication. Each takes constant time and storage.

### normApprox, distanceApprox, unitApprox, withLengthApprox, fromPolarApprox

- `normApprox` is the rounded square root of the exact `lll` squared length for integral `T`. For floating `T` it is `std::hypot` of the coordinates in long double (2D and 3D), so a vector whose squared length underflows to a subnormal or overflows keeps its norm to rounding: `(3e-2474, 4e-2474)` gives `5e-2474` (GE23 follow-up, 2026-12-20). `distanceApprox(a, b)` is `normApprox` of `a - b` taken in `Wide<T>`.
- `unitApprox` (2D and 3D) returns `v / |v|` as a long-double point and asserts a positive, finite norm, so a finite vector whose norm overflows long double fails instead of returning zero.
- `withLengthApprox(a, r)` is `unitApprox(a) * r` (SHOHAG `truncate`).
- `fromPolarApprox(r, theta)` is `(r cos theta, r sin theta)` (OI Wiki 坐标系); its inverse is `normApprox` with `argApprox`.

### conj, cmul, cdivApprox, degToRad, radToDeg

- `conj(a) = (x, -y)` keeps `T`; `-y` must fit `T`.
- `cmul(a, b)` is the complex product `(ax bx - ay by, ax by + ay bx)` as `Point2<Wide<T>>`: exact `lll` for integral `T`, so `|coordinate| <= 2^62` fits. It rotates `a` by the angle of `b` and scales it by `|b|`; ECN's `rotate(u)` is `cmul(a, u)` and `unrotate(u)` is `cmul(conj(u), a)`.
- `cdivApprox(a, b)` is the complex quotient `a / b` in long double, computed as `cmul(a, conj(b / |b|)) / |b|` so that no squared length is formed; `b != 0` is asserted through `unitApprox`. hitonanode's `inv(a)` is `cdivApprox({1, 0}, a)`.
- `degToRad` and `radToDeg` convert by `pi / 180` in long double and are `constexpr`.

### parallel, sameDirection, isReflex

`parallel(a, b)` is `a x b == 0` for 2D and 3D vectors (BENQ `isMult`, MASPYPY `is_parallel`), so a zero vector is parallel to everything; row 02's `parallel` on `Linear2` calls it. `sameDirection(a, b)` adds `a · b > 0`, so it is false when either vector is zero; BENQ's 3D `op` is `sameDirection(a, -b)`. `isReflex(a, b)` is true when the CCW angle from `a` to `b` lies in `[pi, 2 * pi)`: `a x b < 0`, or `a x b == 0` and `a · b < 0` (ECN). All are exact on integral `T` through the `lll` products.

### argApprox, angleApprox, signedAngleApprox

- `argApprox(v) = atan2(y, x)`, in `(-pi, pi]`; the negative x-axis gives `+pi`, even when `y` is a floating negative zero.
- `angleApprox(a, b) = atan2(|a × b|, a · b)`, in `[0, pi]`, in 2D and 3D. The 3D form converts the exact cross product to long double before taking the norm, so it cannot overflow `lll`.
- `signedAngleApprox(a, b) = atan2(a × b, a · b)`, in `(-pi, pi]`, positive counterclockwise, `+pi` for opposite vectors. Adding `+0` turns a floating `-0` cross product into `+0`, so floating opposite vectors such as `(-1, 0), (1, 0)` also give `+pi`.
- All three assert nonzero vectors. The two angle forms also assert that both arguments they pass to `atan2` are finite (GE23 /finish, user decision 2026-11-15; extended to the 3D form and `signedAngleApprox`, user decision 2026-11-16): the dot product, and the cross product, which the 3D form passes as `normApprox` of the cross vector. The 3D form therefore also asserts when that norm's square overflows (`abs(a x b)` above about `1.1e2466` while each component is still finite). A floating input whose products overflow is a precondition violation, not a finite wrong angle.

Correctness: `atan2(sin-proportional, cos-proportional)` is accurate at every angle, while `acos` and `asin` of a normalized product lose accuracy near 0 and `pi`.

### polarLess

Integral only. A strict weak order by angle in `[0, 2 * pi)` starting at `+x`. The zero vector comes before every nonzero vector, and equal angles are ordered by squared length.

Correctness: directions split into two half-planes, and exact determinant signs compare within each half; squared length breaks equal-direction ties. The zero vector needs no branch: it is in the upper half, its cross product with every vector is 0, and its squared length 0 is the least (GE01 removed the former zero test, 2026-11-12). No angle is computed.

### primitiveDirection, canonicalDirection

Integral `T`; each coordinate must be above the minimum of `T` (asserted, both coordinates). `primitiveDirection(a)` is `a / gcd(|x|, |y|)` with its sign kept (ECN `int_unit`); `(0, 0)` stays. `canonicalDirection` is that result with its sign flipped so that `y > 0`, or `y == 0` and `x > 0`. Two vectors get equal keys exactly when they are parallel or antiparallel, so a line direction and its opposite share one key. `(0, 0)` maps to itself.

Correctness: dividing by the gcd leaves a primitive vector. Two primitive vectors are parallel exactly when one is `±` the other, and the sign rule picks one representative per pair. Cost: `O(log(C))` Euclidean steps.

### polarLessFrom, angleBetween, yxLess

- `polarLessFrom(base, a, b)` orders like `polarLess`, but by the CCW angle from `base != 0` in `[0, 2 * pi)` (ECN `angle_less_from`), for integral `T` only (`static_assert`, as `polarLess`). It equals `polarLess` of `cmul(conj(base), a)` and `cmul(conj(base), b)`, which rotate `base` onto `+x` and scale every length by `|base|`, but evaluates that order with degree-2 products only: `v` is in the second half when `cross(base, v) < 0`, or `cross(base, v) == 0` and `dot(base, v) < 0` (the half of the rotated vector), and within one half `cross(a, b)` and then `norm2` decide, since the rotation multiplies both by `|base|^2 > 0`. So the zero vector still comes first, equal angles go by length, and the domain is that of `dot` and `cross` in `lll` (every coordinate below `2^62` in magnitude); the earlier form multiplied the rotated vectors, degree 4, which overflows `lll` once coordinates pass about `4 * 10^9` (`(2^127)^(1/4)`); the review of 2026-12-21 found a wrong order at `base = (10^15, 1)`, `a = (10^15, 2)`, `b = (10^15, 3)`, now a regression (wrong answer fixed). ECN's `angle_less_upto` is the `(base, base + 2 pi]` form of the same order.
- `angleBetween(s, t, p)` is 1, 0 or -1 as `p` lies inside, on the boundary of, or outside the CCW arc from `s` to `t` (ECN `angle_between`): 0 when `p` has the direction of `s` or `t`, otherwise 1 exactly when `polarLessFrom(s, p, t)`. The arc may be reflex; `s` and `t` of one direction give the single direction `s`. `T` is integral, and all three vectors are nonzero (asserted).
- `yxLess` orders by `y`, then `x` (TOURIST, NEAL `yx_compare`), the sweep order.

### argumentSort, argumentSortAround

`argumentSortAround(p, o)` sorts by the argument of `q - o`, with `q == o` at angle 0, and needs every difference to fit `T` (SHOHAG `polar_sort(v, o)`); `argumentSort(p)` is `argumentSortAround(p, {0, 0})`. The rest of this section describes `argumentSort`.

Integral only. Takes the points by value and returns them sorted by argument in `(-pi, pi]`, Library Checker's `sort_points_by_argument` order: angles in `(-pi, 0)`, then angle 0, then `(0, pi]`. The zero vector counts as angle 0 and comes before every `(x > 0, 0)`. Equal angles are ordered by squared length, so the output is unique up to equal points. Cost: `O(n * log(n))` time and the `O(n)` returned copy.

Correctness: in `polarLess` order the points with `y < 0` (angles in `(pi, 2 * pi)`) form a contiguous suffix, exactly the points with angle in `(-pi, 0)`. Rotating that suffix to the front gives the `(-pi, pi]` order and keeps every tie rule.

### argumentSortApprox

Any `T`, floating included (user decision 2026-11-12), so wider than the integral `argumentSort`. It returns a sorted copy of `p` under the key `(argApprox(q), norm2(q), index)`, with angle 0 for the zero vector (`argApprox` asserts a nonzero vector). The order is by rounded argument in `(-pi, pi]`: the negative x-axis comes last, and a `-0.0` coordinate changes nothing (`argApprox` adds `+0`). Ties on the rounded argument go by squared length, then input position; points whose arguments differ by less than the long double rounding of `atan2` may be swapped. For integral `|coordinate| <= 10^4` the angular blocks equal `argumentSort`'s (tested). On the tested toolchain exact multiples of one direction received identical keys and so ran by length; this is an empirical property, not a promise. Coordinates are finite (asserted, also in the Lite form; probes `sort-approx-nan`, `sort-approx-inf`, `sort-approx-lite-nan`): a NaN key is unordered against every key, which breaks the strict weak order `std::sort` requires (review of `/finish GE01`, 2026-12-21). Cost: `O(n * log(n))` time, `O(n)` keys plus the result.

### scalarProjectionApprox, normalApprox

- `scalarProjectionApprox(a, b) = (a · b) / |b|`, the signed length of `a` projected on `b`, in 2D and 3D (cp-algorithms `proj`). It asserts a positive rounded norm of `b`, so a nonzero floating `b` whose norm underflows also fails.
- `normalApprox(a)` is the unit left normal `unitApprox(perp(a))` in 2D; `-a.y` must fit `T`.
- `normalApprox(a, b)` is the unit vector of `a × b` in 3D. It converts the exact cross product to long double before normalizing, so it cannot overflow `lll`.
- All three assert a positive rounded norm (the normals through `unitApprox`) and return rounded long double.

### Angle

`Angle<T>` takes integral signed `T` (default `lng`). It stores a direction `v`, nonzero as the explicit constructor `Angle(v, t = 0)` asserts, and a turn count `t`; its total angle is `arg(v)` in `[0, 2 * pi)` plus `2 * pi * t`. This is KACTL's `Angle` with the direction held as a `Point2<T>`.

- `half()` is 0 for `arg(v)` in `[0, pi)` and 1 for `[pi, 2 * pi)`.
- `t90()`, `t180()` and `t360()` add a quarter, a half and a full turn. The rotation wraps past `2 * pi` exactly when `arg(v) >= 3 * pi / 2` (respectively `>= pi`, always), and the turn count carries it.
- `operator<` compares total angles: turn count, then half, then the exact cross sign. Directions with the same angle but different lengths are equivalent; the order is strict weak.
- `a + b` is the turn-tracked angle of the point `a.v + b`, whose total angle lies in `(a - pi, a + pi)`. Its precondition, that the segment from `a.v` to `a.v + b` avoids the origin, is asserted as `cross(a.v, b) != 0 || dot(a.v, a.v + b) > 0` (probes `angle-step-zero`, `angle-step-through-origin`, `angle-step-back-through-origin`). `a - b` is `a + (-b)`. Vector sums must fit `T`, and turn counts `lng`.
- Unlike KACTL, `operator-` is not the untracked `Angle - Angle` vector difference, which is the construction `Angle(a.v - b.v, a.t)`; moving by a vector, tracked like `+`, is the kept meaning (user decision 2026-11-12).

Correctness of `+`: moving along a segment that avoids the origin changes the true angle by some `delta` in `(-pi, pi)`. The raw result `Angle(a.v + b, a.t)` differs from the truth by `-2 * pi`, `0` or `2 * pi`: it is too large exactly when it exceeds `a + pi`, and too small exactly when it is below `a - pi`, which are the two corrections.

### angleDiff, segmentAngles

- `angleDiff(a, b)` returns `Angle<lll>` for integral `T` (`Wide<T>`). Its direction is `(a.v · b.v, a.v × b.v)`, with angle `arg(b.v) - arg(a.v)` mod `2 * pi`, and its turn count is `b.t - a.t`, minus one when `arg(b.v) < arg(a.v)`. The total is therefore exactly `total(b) - total(a)` and may be negative. The products, and the comparisons on the result, must fit `lll`, which `|coordinate| <= 10^9` guarantees.
- `segmentAngles(a, b)` asserts `a.t == b.t` (kept by user decision 2026-11-12: KACTL's form takes plain directions, and differing turn counts have no single swept arc). It returns `(lo, hi)` with `lo <= hi` and `hi - lo <= pi`, the arc of directions swept by the segment between the points `a.v` and `b.v`: `(a, b)` if the sorted pair is less than half a turn apart, else `(b, a.t360())`. `hi - lo == pi` exactly when the origin lies on the segment, and either arc is then returned.

### AngleRange

`AngleRange<T>` takes integral signed `T` (default `lng`) and is UFMG's `angle_range` with exact orientation tests. It stores directions `l` and `r`:

- `AngleRange(l, r)` is the open CCW arc of directions strictly between `l` and `r`; it asserts `cross(l, r) > 0`, so the arc is shorter than `pi` and both directions are nonzero.
- The default is the whole circle (`l == r == 0`), and `&` may return the empty arc (`l == r != 0`); `empty()` is true only for the latter.
- `contains(q)` asserts `q != 0` and is true for every direction of the whole circle, none of the empty arc, and otherwise exactly when `cross(l, q) > 0` and `cross(q, r) > 0`.
- `p & q` is the intersection: the whole circle is its identity and the empty arc absorbs it. Two proper arcs, each shorter than `pi`, meet in at most one arc. It starts at whichever start lies in the other's half-open `[l, r)` (empty when neither does) and ends at the earlier of the two ends, which both lie less than `pi` after that start. Cost `O(1)`.

The products must fit `lll`, which holds for every `lng` coordinate. This form takes directions, so no angle is computed; UFMG's own form, on real angles, is `AngleRangeApprox`.

### AngleRangeApprox

`AngleRangeApprox` is UFMG's `angle_range` itself: the same arcs, given by real angles in radians, for inputs that are angles rather than lattice directions (added after the review of 2026-12-21, which found the floating domain missing; `01-principles.md`, Priority, wider). It stores the ends `l` and `r`:

- `AngleRangeApprox(l, r)` reduces each finite end modulo `2 * pi` into `[0, 2 * pi]` (`fmod`, then `+ 2 * pi` for a negative remainder, which rounds to `2 * pi` only for a remainder within rounding of 0) and asserts that the counterclockwise arc from `l` to `r` is longer than 0 and shorter than `pi` (probes `range-approx-long`, `range-approx-point`, `range-approx-nan`; a NaN or infinite end fails the same assertion).
- The default is the whole circle (`l == r == WHOLE == 8`), and `&` may return the empty arc (`l == r == EMPTY == -1`); both constants lie outside `[0, 2 * pi]`, as UFMG's `ALL` and `NIL` do. `empty()` is true only for the empty arc.
- `contains(q)` takes a finite angle `q` (asserted, probe `range-approx-contains-nan`) and is true for the whole circle, false for the empty arc, and otherwise exactly when `0 < (q - l) mod 2 * pi < (r - l) mod 2 * pi`, each reduced as above.
- `p & q` follows `AngleRange`'s rule with those reduced differences in place of the orientation tests: the start that lies in the other arc's half-open `[l, r)` (empty when neither does), then the earlier end. UFMG's own intersection compares raw angles case by case and, for two arcs that do not wrap through 0 and share an end `e` (`(0°, 15°) & (15°, 30°)`), returns `{e, e}`, which its `contains` reads as the whole circle but one direction; this one returns the empty arc there (corrected by the review of `/finish GE01`, 2026-12-21, from a brute force over a half-degree grid).
- Rounding: every comparison is of rounded differences, so an angle within rounding of an end may land on either side, and two arcs that touch at an end computed in two different ways (`1` and `1 + 2 * pi`) may meet in an arc of rounding width instead of the empty arc. Ends computed alike compare exactly.

### Lite Forms

`001-point_lite.hpp` (`03-cpp.md`, Lite Forms) holds one form per operation that `grab` prints in more than 88 lines, over the folder's `PLite<T>` (`00-notes.md`, Lite Forms): `unitApproxLite`, `withLengthApproxLite`, `cdivApproxLite`, `sameDirectionLite`, `tetraVolume6Lite` (over `P3Lite<T>`, which has all of `PLite`'s members so that other rows can reuse it), `polarLessLite`, `polarLessFromLite`, `angleBetweenLite`, `angleApproxLite`, `signedAngleApproxLite`, `argumentSortLite`, `argumentSortAroundLite`, `argumentSortApproxLite`, `scalarProjectionApproxLite`, `normalApproxLite`, `AngleLite` (`v`, `t`, `half`, `t90`, `t180`, `t360`, `<`, `+`, `-`), `angleDiffLite`, `segmentAnglesLite` and `AngleRangeLite` (`l`, `r`, aggregate construction, `empty`, `contains`, `&`), with the shared helpers `halfLite` and `normApproxLite` (`sqrt` of the exact square for integral `T`, `hypot` for floating `T`, so the unit, quotient and projection forms equal the full ones bit for bit). Grab prints each in 16 to 38 lines with what it uses.

- The forms compute in `T` without widening, so they equal the full operations whenever every sum and product of two coordinates fits `T`; `angleDiffLite` returns `AngleLite<T>`.
- Left out: the 3D overloads of `parallel`, `sameDirection`, `angleApprox`, `unitApprox`, `withLengthApprox`, `scalarProjectionApprox` and `normalApprox` (each form gives the 2D one), the explicit constructors (aggregate initialization, its domain in the contract lines) and every assertion, since none keeps memory access in bounds; no form has a precondition probe.
- `PLite`, `P3Lite`, `AngleLite` and `AngleRangeLite` keep `debugView` hooks and no `<<`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/001-point_tester.py` runs the optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan/UBSan builds of the shared runner [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>). Quick mode omits the sanitizers and shrinks the exhaustive and random corpora; stress mode extends them.

| Operation | Test | Oracle |
|---|---|---|
| `Point2`, `Point3`: construction, casts, arithmetic and mutation | `001-point_tester` for `int8_t`, `int16_t`, `int`, `lng`, `lll`, `float`, `double` and `long double`; `operators<int8_t>`/`operators<int16_t>`; narrowing compiled as an error (`-Wnarrowing`) | Exact Python integer records |
| Equality and lexicographic order | `001-point_tester` | Exact Python integer records |
| `Point2`, `Point3`: `<<`, `>>` | `streams()` for `lng`, `int`, `int16_t`, `int8_t` (numeric, not characters), `Point3`, long double at `setprecision(21)` over the whole exponent range with signed zeros, default-precision text, mixed whitespace, several points from one stream; `failedRead` on empty, malformed, partial, overflowing and already-failed input; `Writable`/`Readable` concepts reject `lll` and `__float128` and accept the rest | `std::to_string` and `snprintf("%.21Lg")` text, bitwise round trip, failbit plus unchanged prior value |
| `Point2`, `Point3`, `Angle`, `AngleRange`: `<<` and `debugView` | `printing()`: negative `lng`, `int8_t` printed as numbers (with -128), `double`, 3D, zero points, an `Angle` with the default turn and one with a negative turn, whole, proper and empty arcs, an `int8_t` arc; `Writable` accepts `Angle<lng>` and `AngleRange<int8_t>` and rejects `Angle<lll>` and `AngleRange<lll>` | Literal expected text; the tester's own `ViewText` writes `name=value` and recurses into nested hooks in braces |
| Lite forms: `normApproxLite`, `unitApproxLite` | `hypotNorms<Lite>()` (`normCase`, Pythagorean tuples, extremes), `angles<Lite>()` | Scale-split and Pythagorean norms, unit identities |
| Lite forms: `withLengthApproxLite` | `polarForms<Lite>()` (`lengthCase`) | Norm `abs(r)`, parallel, sign |
| Lite forms: `cdivApproxLite` | `complexes<Lite>()`, `pythonOracle<Lite>()` (`cdivCase`) | Exact lattice and Python `Fraction` quotients |
| Lite forms: `sameDirectionLite`, `polarLessFromLite`, `angleBetweenLite` | `vectorPredicates<Lite>()` (`predicateLattice`), `pythonOracle<Lite>()` | Exact pseudo-angle turns, Python records |
| Lite forms: `tetraVolume6Lite` | `exhaustive`, `boundaries`, `randomCases`, `floating<Lite>` (`triple3`), `pythonOracle<Lite>()` | Homogeneous determinant, Python exact |
| Lite forms: `polarLessLite` | `polar<Lite>()`, `angles<Lite>()` | Small-lattice `atan2` order, strict weak order |
| Lite forms: `angleApproxLite`, `signedAngleApproxLite` | `angles<Lite>()` (`angleCase`) | Trigonometric identities, exact sign |
| Lite forms: `argumentSortLite`, `argumentSortAroundLite`, `argumentSortApproxLite` | `argumentOrder`, `aroundOrder`, `approxOrder<Lite>()`, `pythonOracle<Lite>()` | Exact class and cross key; Python `atan2` keys |
| Lite forms: `scalarProjectionApproxLite`, `normalApproxLite` | `projections<Lite>()` (`projectionCase`) | `hypot` oracles, orthogonality |
| Lite forms: `AngleLite`, `angleDiffLite`, `segmentAnglesLite`, `AngleRangeLite` | `turnAngles<Lite>()`, `angleRanges<Lite>()` | Exact quadrant model with winding walks; exact pseudo-angle arc model |
| Lite `debugView` hooks | `printing()` (`printCase`) | The full hooks' literal text |
| `point`, `dpoint` | `static_assert` of both alias identities | Type identity |
| `dot`, `cross`, `norm2`, `dist2`, `normApprox`, `distanceApprox`, `orient`, `perp`, `triple`, `tetraVolume6` | `001-point_tester` | Exact Python integer records; Leibniz homogeneous determinants |
| `rotateCW` | `clockwise()` over `int8_t`, `int`, `lng`, `lll`, `float`, `double`, long double: lattice, signed zeros, random to 10^18 and 2^62 | `(y, -x)` computed directly with zero signs; `cross` equals the exact squared length, `dot` 0; composition with `perp`, two and four turns |
| `polarLess` | Zero vectors and equal-angle ties | Exact Python integer records |
| `canonicalDirection` | Exhaustive on `[-8, 8]^2` in full mode (`[-12, 12]^2` in stress), scaled primitives, random 10^18 values (primitivity also checked), and the `int`, `lng`, `lll`, `int8_t` and `int16_t` limits | A parallel-class oracle that uses `cross == 0` and a brute-force divisor search instead of gcd |
| `unitApprox` (2D, 3D) | `001-point_tester` | Exact Python integer records |
| `argApprox`, `angleApprox` (2D, 3D), `signedAngleApprox` | The small lattice, random 10^9 coordinates, and straight, quarter, near-parallel (cross `-1`) and `1e-300` angles; regressions for `(-1, 0), (1, 0)` and negative-zero inputs | Trigonometric identities (cosine and sine of the angle times both norms equal dot and cross) and agreement of `argApprox` with the exact `polarLess` order |
| `argumentSort` | `argumentOrder()`: the whole lattice doubled and shuffled, empty, singleton and all-zero inputs, a hand-ordered sample, random sets for `int8_t` (with -128), `int16_t`, `int` and `lng` (±3, 10^9, 10^18), collinear rays | An exact key written apart from `polarLess` (group, cross, length), itself checked against `atan2` on the lattice |
| `argumentSortApprox` | `approxOrder()`: lattice, shuffled doubles, empty and zero inputs, the Library Checker sample, `int8_t` extremes, random `int8_t` to `lng`, every multiple of each primitive direction up to 80 inside 10^4 (stress); `approxFloatingCase` for `dpoint` and `Point2<double>` with signed zeros, power-of-two scalings and duplicates | Exact `argumentSort` direction-class sequence for `\|coordinate\| <= 10^4` and the exact multiples order; Python `math.atan2` keys with explicit signed-zero axes, `Fraction` direction groups and exact norm ranks (order checked where keys differ by more than 1e-12); permutation; `length-inversions=0` counted (empirical on this toolchain) |
| `Angle`: `v`, `t`, ctor, `half`, `t90`, `t180`, `t360`, `<`, `+`, `-` | `turnAngles()`: exhaustive lattices for `int8_t`, `int16_t`, `int`, `lng` over `t` in {-1, 0, 1}; random 10^9 and 10^18 `lng`, full-range `int`, turn counts to ±10^6; random closed lattice walks | An exact (turn, quadrant, cross) model with its own half-turn rule, checked against `atan2`; rotation identities (`t90` four times = `t180` twice = `t360`); walk turn counts equal a crossing-number winding (-3 to 3) |
| `angleDiff` | `turnAngles()` | Complex product rotates `a` onto `b`; exact turn carry; `atan2` totals |
| `segmentAngles` | `turnAngles()` | Nine sampled segment points inside the arc; arc at most `pi`, exactly `pi` only with the origin on the segment |
| `scalarProjectionApprox`, `normalApprox` (2D, 3D) | `projections()`: exhaustive small `int`/`int8_t` inputs, random 10^9 `lng` (near-parallel included), `int8_t`, `int16_t`, `float`, `double`, `long double` | `hypot` and exact `lll` dot and cross: unit length, orthogonality, orientation sign (3D triple product) |
| `normApprox`, `distanceApprox` (floating, 2D, 3D), `unitApprox` at extreme scales | `hypotNorms()`: exact Pythagorean tuples (3-4-5 to 119-120-169; 2-3-6-7 to 12-15-16-25) scaled by `2^e` from the smallest subnormal to the maximum exponent, random mixed-scale vectors, `float`, `double` and long double limits, `(3e-2474, 4e-2474)` giving `5e-2474` and `(3e2466, 4e2466)` giving `5e2466`; integral `INT_MIN` coordinates | Exact tuple norms; a scale-split oracle (`m * 2^e` exactly, `sqrt(sum(m^2))` scaled back) |
| `fromPolarApprox`, `withLengthApprox`, `degToRad`, `radToDeg` | `polarForms()`, `lengthCase` (2D, 3D, `int8_t`, `double`, tiny long double), `static_assert`s and random round trips | Norm equals `abs(r)`, `argApprox` matches `theta` modulo `2 * pi` (plus `pi` for `r < 0`), parallel with the dot sign of `r`; `acos(-1)`, `acos(0)`, `atan(1)` |
| `conj`, `cmul`, `cdivApprox` | `complexes()`: every pair of a small `int` and `int8_t` lattice; Python big-integer records (tag 5) for `int8_t` to `lll` with `2^62` extremes; `cdivCase` with huge and tiny quotients | Identities apart from `cmul`'s formula (commutation, `cmul(conj(a), b) = (dot, cross)`, multiplicative norms modulo `2^128`, 1 and i); exact `Fraction` quotient within `16 * eps * abs(a / b)` and the round trip |
| `parallel` (2D, 3D), `sameDirection`, `isReflex`, `polarLessFrom`, `angleBetween`, `yxLess` | `predicateLattice<lng>` and `<int8_t>` over every lattice triple, Python records (tags 6 and 7) for random `10^9` vectors with multiples, perpendiculars, nudged multiples and zeros, and (tag 6, `lng` only) random and nudged-multiple vectors below `2^62`, 3D on `[-2, 2]^3`; fixed arcs (one direction, half turn, reflex, a point on an end) | An exact pseudo-angle in `[0, 4)` written apart from `cross` and `half`; Cauchy–Schwarz equality in 3D; `std::tie(y, x)` |
| `argumentSortAround` | `aroundOrder()`: every lattice centre over a doubled shuffled lattice, the Library Checker sample shifted by `(5, -7)`, the centre among the points, rays through it; `int8_t`, `int`, `lng` to `10^18`; `argumentSort(p) == argumentSortAround(p, 0)` | The exact argument key applied to `q - o` |
| `primitiveDirection`, `canonicalDirection` | `primitives()`: exhaustive `[-16, 16]^2` in full mode (`[-30, 30]^2` stress), random `10^18`, the `int`, `int8_t`, `int16_t`, `lng` and `lll` limits | A brute-force largest-divisor search; positive multiple, primitivity, idempotence, `canonicalDirection` the sign-fixed `primitiveDirection` |
| `AngleRangeApprox`: `WHOLE`, `EMPTY`, `l`, `r`, ctor, `empty`, `contains`, `&`, `<<` and `debugView` | `angleRangesApprox()`: fixed cases (default whole, open ends, an arc through 0, the constructor's reduction, touching and disjoint arcs), then 2,000 random pairs of arcs with whole-degree ends (20,000 full, 100,000 stress), each end shifted by up to 3 turns, every eighth pair touching at an end, each checked at the 360 half-degree directions shifted by random turns, for `p`, `p & q` and `q & p`. `printing()`: the literal text of the whole, a proper and the empty arc | Exact integer membership: a half-degree direction lies at least half a degree from every end, so rounding cannot move it across one; the result is empty exactly when no direction is shared (up to an arc of rounding width at ends computed apart), whole only for two whole arcs, and its ends are reduced ends of `p` or `q` |
| `AngleRange`: `l`, `r`, ctor, `empty`, `contains`, `&` | `angleRanges()`: `contains` on every primitive direction of `[-6, 6]^2` plus each arc's ends, multiples, negations and midpoints; `&` on every pair of lattice arcs (whole, both empty forms, every `cross(l, r) > 0` pair) and random triples to `2.5e8` with shared, scaled and nudged ends | An exact arc model on the pseudo-angle; membership at ends and midpoints decides each set; commutative, associative, idempotent, whole as identity, empty absorbing, result ends taken from the inputs |
| Preconditions | 43 assertion probes (every Lite call is also checked equal to the full operation, exact for integral and bit for bit for floating results): division by zero, zero vectors for each angle/unit/normal/projection form, an overflowing cross product for `angleApprox` (2D, 3D) and `signedAngleApprox` and an overflowing dot product for the 2D `angleApprox`, `INT_MIN` direction, zero `Angle` direction (constructor and `+` step), `+` and `-` steps through the origin, `segmentAngles` with different turn counts, parallel 3D normal; added 2026-12-20: `unit-overflow`, `unit3-overflow`, `cdiv-zero`, `with-length-zero`, `polar-from-zero`, `between-zero-s`, `-t`, `-p`, `primitive-minimum`, `primitive-minimum-y`, `canonical-minimum-y`, `range-parallel`, `range-clockwise`, `range-contains-zero`; added 2026-12-21: `range-approx-long`, `range-approx-point`, `range-approx-nan`, `range-approx-contains-nan`, `sort-approx-nan`, `sort-approx-inf`, `sort-approx-lite-nan` | Expected assertion failure in a subprocess |
| The Lite point type `PLite` and `P3Lite` every form of the file opens with: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` (2026-12-21) | Hand-computed literals |

Approximate checks use scale-aware tolerances on these fixtures; they do not establish a universal error bound for ill-conditioned floating inputs.

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, mewt 4.0.0, Python 3.14, GNU++20. The final checks of GE01, `python3 '96-Local Testing/07-checks.py' GE01` (`05-testing.md`, Package Checks), ran on 2026-12-20 and, after the independent review's fixes, again in full on 2026-12-21 over the four headers together: 57 of 61 stages passed, and the four mutation samples failed only until their survivors got the notes below, which the check reads. After `/finish GE01`'s review fixes they ran again in full on 2026-12-21: 57 of 61 stages passed, the four mutation stages failing only on the records of the changed blobs; each sample was then rerun with `04-mutation.py sample` over every line changed since `master` and recorded below. After the polygon fixes that the review of `/finish GE01`'s changes asked for, the checks ran a last time on 2026-12-21: all 61 stages passed in 2,026 s; the tables show the counts of that run, and the memory peaks of the run before, since the unchanged suites replayed their cached results.

| Stage | Result |
|---|---|
| `001-point full g++` | PASS, 43,752,429 and 43,752,502 checks in the two builds, 43 assertion probes, `MEMORY peak=2506MB` |
| `001-point full g++-14` | PASS, the same counts and probes, `MEMORY peak=2527MB` |
| `001-point stress` | PASS, 195,658,792 and 195,658,897 checks, `MEMORY peak=1988MB` |
| `001-point coverage` | PASS, listing below |
| `001-point mutation` | samples below |
| `extraction ops`, `testers` and `lite` for `001-point` | PASS (every row operation and Lite form extracted and compiled on g++ and g++-14, each form within 88 lines) |
| `migration`, `integration`, `workspace`, `consistency`, `braces` | PASS |
| quick mode of the dependent `03-Geometry` testers 005–011, 013–017, 019 and 054, and full mode of the changed tool testers | PASS |

```bash
python3 '96-Local Testing/07-checks.py' GE01
python3 '96-Local Testing/03-Geometry/001-point_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/001-point_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/001-point_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `c47bca4c9165`; `05-testing.md`, Coverage), the stage `001-point coverage` of the run above:

Coverage run (2026-12-21, lite blob `464f22553e3b`), the same stage, for `001-point_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/001-point_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 218 lines with a counter in 2 builds, 9 never executed; no function body without a counter; Lite: 97 lines, 7 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/001-point_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 88 branches, 23 with an outcome never taken; Lite: 43 branches, 1 with an outcome never taken
```

- Lines never executed: 14–15 and 46–47 (the default member initializers and defaulted constructors of `Point2` and `Point3`), 211 (`degToRad`), 314 (`AngleRange()`), 342 (`AngleRangeApprox()`) and the assertions on 164 (`argApprox`) and 225 (`polarLessFrom`). Each runs, since the tests call it at run time, but the optimized and `-O1` checked builds fold its code into the caller or into the function's first line, so gcov records no count there (a code placement the compiler decides); an `-O0` build of a direct call counts 164 and 225 (2026-12-21).
- Branch outcomes never taken: the false outcome of the defaulted `==` of `Point2` and `Point3` (lines 19 and 51), which the compiler generates; and the failure paths of the assertions on lines 25, 58, 159, 164, 169, 171, 176, 178, 183, 185, 190, 225, 233, 252, 264, 292, 300, 315, 320, 344 and 349.
- Lite form: lines 13 (`PLite::operator<`), 22–23 and 25–28 (`P3Lite`'s fields, `+`, `*`, `/`, `==` and `<`) are folded the same way: `liteHead` calls them on constants, and the Lite file's mutation sample of 2026-12-21 on blob `d541b33393e6` killed every mutant on them. Its one branch outcome never taken is the failure path of the assertion on line 92 (`argumentSortApproxLite`).

Mutation sample (2026-12-21, header blob `c47bca4c9165`): 48 of 50 killed; equivalent: 445 `normApprox` swaps the first two arguments of `std::hypot`, which is symmetric in the 2D call, and in the 3D call libstdc++ divides each by the same maximum and adds the first two squares first, a commutative sum; 1393 no `l` lies below `EMPTY = -1` (the ends lie in [0, 2 * pi], `WHOLE = 8`), so `l > EMPTY` is `l != EMPTY`

Mutation sample (2026-12-21, lite blob `464f22553e3b`): 50 of 50 killed

## Sources

GE01 run of 2026-12-20 (sources with their SHA-256 and the parts read): [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-12-20).

The point operations were written from the geometric identities. `Angle`, `angleDiff` and `segmentAngles` are adapted from KACTL's `Angle` (printed p. 17), with an exact turn correction for `+` and a vector-move `-`. Notebook implementations were compared, not copied as correctness guarantees. Completeness-sweep sources: [00-sources.md](00-sources.md#ge01-completeness-sweep-fetched-2026-10-07); candidates not adopted: [00-notes.md](00-notes.md#ge01-completeness-decisions-2026-10-07). GE01 re-audit sources: [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-11-11); its decisions: [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-11-11).

- [KACTL team notebook PDF](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/kactl.pdf), saved November 24, 2024 edition: printed pp. 16–18 (point and angle) and p. 20 (Point3D, PolyhedronVolume), read for operations, overflow warnings and degeneracy conventions.
- [Stanford ICPC notebook, 2015–16 PDF](https://raw.githubusercontent.com/jaehyunp/stanfordacm/master/notebook.pdf), miscellaneous geometry section 2.2, pp. 6–7. Its approximate EPS predicates are not adopted for exact integer topology or sorting.
- Legacy: `OLD/Team Notebook/src/geometry/point.cpp` and its counterparts in `algs.cpp` and `algsbetter.cpp`. This header covers their 2D vector arithmetic and dot and cross products, with explicit widening contracts. Historical names (`Point`, `PointD`, `sgn`) are not compatibility APIs. The legacy bytes are untouched.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): basic geometry, vector, cross product, argument sort; Library Checker `sort_points_by_argument`; 距离, 内积和外积, 二维计算几何基础, 三维计算几何基础, 叉积, 点积, 极角排序, 叉乘, 点乘, 混合积.
Aliases (GE01, 2026-12-20): complex multiplication, complex division, rotate by vector, unrotate, conjugate, polar to Cartesian, degrees to radians, radians to degrees, primitive vector, int_unit, same direction, reflex angle, angle between, polar sort around a point, angle range intersection, y then x order, truncate vector, 极坐标, 弧度制, 复数乘法.
Aliases (GE01): angle with turn count, KACTL Angle, polar angle sort, floating polar sort, atan2 sort, normal vector, unit normal, scalar projection, clockwise rotation, rotate 90 clockwise, point input output, 法向量, 投影长度, 顺时针旋转.

## History

- 2026-09-27: original GE01, full suite (seed 20260927, 242,646 checks) and stress passed on g++ 16.
- 2026-10-07: re-audit, implemented `canonicalDirection`, `angleApprox`, `signedAngleApprox`, `unitApprox`, `argApprox`; 6 findings fixed; full suite and stress passed on g++ 16; independent review confirmed three package defects, all fixed (here the `signedAngleApprox` negative-zero case).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<typename P = point>`), so `grab` of a function brings that type; quick, full and `CXX=g++-14` full runs of `01-run.py --filter 03-Geometry` and `02-integration.py` passed; no mutation record, so no campaign.
- 2026-11-07: SUP24 added the English search aliases (`grab --find`); no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese search aliases: OI Wiki page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed. Header edit for `-Werror`: explicit `T(...)` assignments in `operator/=`, no logic change; no mutation campaign in SUP25 (user decision 2026-11-10).
- 2026-11-12: GE01 re-audit (GE01, started 2026-11-11): added `argumentSort`, `scalarProjectionApprox`, `normalApprox` (2D, 3D), `Angle` (`half`, `t90`, `t180`, `t360`, `+`, `-`, `<`), `angleDiff`, `segmentAngles`, with `geometry_detail::half` shared with `polarLess`; independent review: 3 findings fixed (the `Angle` step assert with 2 probes, its proof comment moved into the body, the `scalarProjectionApprox` wording); first mutation campaign, whose survivors added division by negative scalars and removed `polarLess`'s dead zero branch; full, `CXX=g++-14` full, stress, extraction and `02-integration.py` passed.
- 2026-11-12: /finish GE01: added `rotateCW`, `Point2`/`Point3` `<<` and `>>` (constrained to stream-capable `T`, range-checked `int8_t` reads, the point unchanged on failure) and `argumentSortApprox` by user decision; the `angleDiff` bound and KACTL provenance fixed; 2 review defects and 1 tester-found defect fixed; changed-lines mutation campaign (7 gaps closed); full suite passed on g++ and g++-14, stress passed.
- 2026-11-15: /finish GE23 (user decision 2026-11-15): `angleApprox` (2D, 3D) and `signedAngleApprox` assert that the cross and dot products passed to `atan2` are finite; 4 overflow probes added; changed-lines mutation campaign; full suite passed on g++ and g++-14, extraction and `02-integration.py` passed.
- 2026-11-15: mutation record (mewt 4.0.0, 9 changed lines): 32 killed of 37; earlier campaigns 2026-11-11 (whole file, a sample of 500 of 844) and 2026-11-12 (the `polarLess` zero branch; `/finish GE01`'s changed lines); the open survivors equivalent except `CR 212` and `COS 811` on `canonicalDirection`'s assertion (Limits and Handoffs); tests added: division by negative scalars and the 7 gap tests of `/finish GE01` (2026-11-12); full record: `git show 'bfa4ff3:03-Geometry/Docs/001-point.md'`.
- 2026-12-20: GE01 run (`/package GE01`, to 2026-12-21): added `fromPolarApprox` (follow-up 2) and `AngleRange` (omission sweep); converted (comment shapes, 135-character layout, `<<` taking `const &`, `debugView` hooks on `Point2`, `Point3`, `Angle` and `AngleRange`, Contracts); 19 Lite forms with `PLite` and `P3Lite` in `001-point_lite.hpp`; `INT_MIN` probes `primitive-minimum`, `primitive-minimum-y`, `canonical-minimum` and `canonical-minimum-y`, which with hand mutants dropping either half of the minimum-value assertion close the survivors `CR 212` and `COS 811` of 2026-11-15; final checks passed (Commands and Results).
- 2026-12-21: GE01 independent review (`@reviewer`, xhigh): 17 findings across rows 01–04, all fixed. Here: `polarLessFrom` gave a wrong order (undefined behavior) once coordinates passed about `4 * 10^9`, since it multiplied the rotated vectors, degree 4 in the coordinates; it now compares half-planes by degree-2 products (its Lite form too), with the failing inputs as regressions; `AngleRangeApprox` added (UFMG's form on real angles, missing from the row) with 3 probes; `parallelLite` removed (grab prints `parallel` within 88 lines); final checks rerun in full and passed (Commands and Results).
- 2026-12-21: `/finish GE01` review (`@reviewer`, xhigh, 14 findings, all fixed). Here: `argumentSortApprox` and its Lite form assert finite coordinates (a NaN broke the strict weak order of the sort; probes `sort-approx-nan`, `sort-approx-inf`, `sort-approx-lite-nan`), `AngleRangeApprox::contains` asserts a finite angle (probe `range-approx-contains-nan`), `polarLessFrom` takes integral `T` only and `angleBetween` says so; the random `polarLessFrom` and `angleBetween` records reach 2^62; the UFMG comparison corrected; `polarLess` and `argumentSort` recorded as kept beside their general forms (`duplicates.md`). Final checks rerun (Commands and Results); mutation samples over every line changed since `master`: header 48 of 50, Lite 50 of 50.
