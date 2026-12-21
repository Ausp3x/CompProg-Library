# 014-minimumenclosingcircle.hpp — Evidence

Package GE05 owns this header together with [013-segment_union.md](013-segment_union.md) and [015-convex_polygon_query.md](015-convex_polygon_query.md). Every operation in the row has a test.

## Contracts

### Numeric Policy

`minimumEnclosingCircle` takes integral points with `|coordinate| <= 10^9`, asserted. Every decision is an exact integer predicate:

- the diametral test `dot(a − q, b − q)`, below `8 * 10^18`;
- the incircle determinant `Σ |a'|^2 * cross(b', c')` with `x' = x − q`. Each of its three products is below `8 * 10^18 * 8 * 10^18 = 6.4 * 10^37`, so the sum of two fits `lll`, and the sign of the full sum is the comparison of that partial sum with the negated third product.

The exact centre has numerators below `5 * 10^28` and denominator `2 * cross(b − a, c − a)`, below `1.6 * 10^19`.

The exact squared radius of three support points is `|u|^2 |v|^2 |u − v|^2 / (4 cross(u, v)^2)` (circumradius `abc / (4K)`). Its numerator reaches `(8 * 10^18)^3 = 5.12 * 10^56 < 2^189` and its denominator `2.56 * 10^38 < 2^128`, beyond `lll`. `radius2` therefore returns Core's `Rational<InfInt>`: one exact value that reduces, compares (`<=>`, about 317-bit cross products for two radii), prints (`toString`) and rounds correctly (`toLongDouble`). A pair of fixed-width integers would leave every comparison to the caller. Only `circle` is rounded.

`minimumEnclosingCircleApprox` follows the floating policy in [00-notes.md](00-notes.md#numeric-policy); see its subsection.

### EnclosingCircle

- `support`: 1 to 3 distinct input indices.
- `points`: their coordinates, in the same order.
- The circle is the point (one support point), the diametral circle (two) or the circumcircle (three, never collinear).
- `circle`: a `CircleApprox` with the rounded exact centre and the rounded distance to `points[0]`.
- `center()`: the exact centre as a `RationalPoint2`.
- `radius2()`: the exact squared radius as `Rational<InfInt>`: 0, `|a − b|^2 / 4`, or the circumradius formula above.
- `locate(q)`: `-1` inside, `0` on the circle, `1` outside, exact. It covers Library Checker `minimum_enclosing_circle`, which asks for every input point on the circle.
- `contains(q)`: `locate(q) <= 0`.

`locate`, `center` and `radius2` assert a nonempty support; `locate` also asserts query coordinates within `10^9`. Under `NDEBUG` an empty support gives the origin, radius 0, and `locate` 1 (outside). Each is `O(1)`.

Printing (`03-cpp.md`, Printing): `<<` writes the fields in declaration order, apart by one space: the support indices, the support points as `x y`, then the rounded circle's centre `x y` and radius; a default (empty) value writes `0 0 0`. The `debugView` hook records `support`, `points`, `c` and `r` (the rounded circle's fields). Both are `O(1)`.

The support determines the circle but need not be minimal: when four or more input points are cocircular, three support points can form an obtuse triangle while other boundary points certify optimality. The optimality certificate, which the tests check, is that the centre lies in the convex hull of all input points on the circle.

### minimumEnclosingCircle

Input: `1 <= n < INT_MAX` integral points (the linked list holds `n + 1` entries), duplicates allowed (asserted nonempty; under `NDEBUG` an empty input returns an empty `EnclosingCircle`). The indices are shuffled by a Fisher–Yates pass with SplitMix64 from `seed`, so the run is reproducible.

The algorithm is Welzl's, as three nested scans in which the points `i` and `j` of the outer scans stay on the boundary, over a linked list of the shuffled positions (`enclosing_detail::welzl`, driven by `enclosing_detail::run`):

- **First pass, move-to-front.** Each point that becomes a support point moves to the front of the list, so later scans meet it first (Welzl's MTF heuristic). The pass stops after `32 n + 64` point tests.
- **Fallback.** If the budget runs out, the positions are reshuffled (the seed continues) and the scans run again without move-to-front and without a budget.
- **Expected `O(n)`.** The first pass costs at most `32 n + 64` tests. The fallback is Welzl's randomized incremental algorithm over a fresh uniform shuffle, expected `O(n)` (backward analysis: at each level the next point is outside with probability at most `3 / i`, `2 / i`, `1 / i`). At most two passes run. Move-to-front alone has no proven bound (Welzl: "we do not know how to analyze" it); the budget keeps the guarantee.
- **Measured.** In a one-off instrumented run (not kept in the driver), move-to-front made 3.4–5.3 tests per point where the plain scans made 6–15 (`n` up to `10^6`, four distributions), so the budget is 6–9 times its measured cost. The benchmark below shows 1.07–2.4× less time.

With exact predicates the inner circle never needs three collinear points: Welzl's lemma guarantees that the constrained circle exists and passes through both fixed points, and a collinear third point outside would contradict it. An `assert` guards this.

The algorithm is Las Vegas: the result is the unique minimum enclosing circle for every seed, and the seed affects only time and which support is reported, which is reproducible for a fixed seed. Memory `O(n)`. The default seed is `CustomHash::rnd`, which varies by run so that a fixed shuffle cannot be attacked; pass a fixed seed to reproduce support indices.

### minimumEnclosingCircleApprox

Input: `vector<Point2<T>>` with floating `T` (`float`, `double`, `long double`), finite coordinates (asserted in `O(n)`), `1 <= n < INT_MAX` (asserted; under `NDEBUG` an empty input returns a default `CircleApprox`). It returns the `CircleApprox` (centre and radius) of the minimum enclosing circle; floating problems ask for the centre and radius, so no support is returned.

- **Algorithm.** The same seeding, passes and budget as `minimumEnclosingCircle`, in `long double` with ordinary rounding and no epsilon. The circle through 1, 2 or 3 support points is the point, the midpoint, or the circumcentre `a + (v.y |u|^2 − u.y |v|^2, u.x |v|^2 − v.x |u|^2) / (2 cross(u, v))`.
- **Radius.** The squared radius is the largest rounded squared distance from the rounded centre to the support points. A support point and its exact duplicates therefore always test inside, so rounding never makes a scan pick them again.
- **Domain.** Every decision must survive rounding (numeric policy). Out of domain: points a few double ulps apart and nearly tangent to the current circle lie inside or outside by about `δ^2 / R`, below `long double` rounding, so a decision can flip and pin two near-duplicates to the boundary. In 300,000 sets of collinear doubles moved by up to 3 ulps, one returned a circle `4.9 * 10^-4` too large; no point was left outside. `long double` inputs that differ only in their last bits can also round a three-point support to collinear; its centre is then not finite and `CircleApprox` asserts.
- **Accuracy measured in domain.** Worst centre or radius error `1.7 * 10^-18` of the coordinate scale on integer sets up to `10^9` (against the exact circle); `6.8 * 10^-19` on random doubles at scales `10^-3` to `10^15` (against the Python exact oracle).

It is kept beside `minimumEnclosingCircle` (`03-cpp.md`, One API per Operation) because floating inputs are a domain the exact version rejects.

### Lite Forms

`014-minimumenclosingcircle_lite.hpp` (`03-cpp.md`, Lite Forms) holds three forms over the folder's `PLite<T>` (`00-notes.md`, Lite Forms), self-contained where the header's `EnclosingCircle` reaches over 3,000 lines through `Rational<InfInt>`. Grab prints, printing not counted: `EnclosingCircleLite` 48 lines, `minimumEnclosingCircleLite` 72 (with the struct), `minimumEnclosingCircleApproxLite` 38.

- `EnclosingCircleLite<T>`, integral `T` holding every product of four coordinates (`lll` for `|coordinate| <= 10^9`, the header's domain): `support`, `points`, the rounded circle as `c` and `r` (the fields of the header's `CircleApprox`), `center()` as the reduced `{x, y, d}` with `d > 0` that `RationalPoint2` holds, and `locate` and `contains`, exact by the header's predicates. Its `debugView` hook records what the header's does. Left out: `radius2`, whose numerator reaches `2^189` and needs the big integers (`Rational<InfInt>`) the form exists to avoid; `r`, or `center()` with a support point, gives it.
- `minimumEnclosingCircleLite(p, seed)`: the standard simpler form, Welzl's randomized incremental scans over a `std::mt19937_64` shuffle of `seed`, without the header's move-to-front list and its budget: expected `O(n)` time and `O(n)` memory, the same bound. It returns the same circle (exact centre, rounded centre, every side) as the header; its support may differ where four or more points are cocircular, and its radius by rounding, since it measures from its own first support point. The seed has no default.
- `minimumEnclosingCircleApproxLite(p, seed)`: the same scans in rounded `long double`, with the header's centre formulas and its radius rule (the largest rounded distance to the support), returning `{centre, radius}`.
- Kept assertions: the nonempty input and the support size of `center` and `locate`, which keep `points[0]` and `q[0]` in bounds. Dropped: the coordinate bound, finiteness and `n < INT_MAX`.

### Legacy Mapping

| Old name | Replacement |
|---|---|
| `WelzlMEC::getMEC(vector<complex<double>>)` (`OLD/Team Notebook/src/geometry/welzlmec.cpp`; double coordinates, clock seed, `variant` of two or three points) | `minimumEnclosingCircleApprox(points, seed)` on floating points; `minimumEnclosingCircle(points, seed)` on integral points with exact predicates, where `EnclosingCircle::points` holds the defining points |
| `WelzlMEC::isInside`, `indicator` | `EnclosingCircle::contains`, `locate`; `CircleApprox::locate` for the floating circle |

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `enclosing_detail::locate`: the exact position of `q` against the circle of a support of `k` points.
  - Guard, `if (k <= 1) { return k ? s[0] != q : 1; }`: `k = 0` is reached only from `EnclosingCircle::locate` on an empty support, which it asserts against; Welzl's scan fits a one-point support before its first test. Under `NDEBUG` it answers 1 (outside) without reading `s[0]`.
- `EnclosingCircle::center`: the exact centre of the support.
  - Guard, `if (k <= 1) { return k ? RationalPoint2(points[0]) : RationalPoint2(); }`: an empty support, past the assertion `k >= 1`, gives the origin under `NDEBUG` instead of reading `points[0]`.
- `minimumEnclosingCircle`: Welzl's algorithm on the integral points.
  - Guard, `if (!n) { return {}; }`: an empty input, past the assertion `!p.empty()`, returns an empty `EnclosingCircle` under `NDEBUG` instead of reading `q[0]` in the first fit.
- `minimumEnclosingCircleApprox`: the same on floating points.
  - Guard, `if (!n) { return {}; }`: an empty input, past the same assertion, returns a default `CircleApprox` under `NDEBUG`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py` runs quick, full and stress modes in three configurations, with six assertion probes: empty input, a coordinate of `2 * 10^9`, `locate` on an empty support, `radius2` on an empty support, empty floating input, and a NaN among ten floating points with a fixed seed. A NaN that the shuffle does not place first is never selected by the tests, so only the entry check rejects it.

**Oracles.**
- Small coordinates: every circle through 1, 2 or 3 non-collinear input points, with exact rational squared radius and centre; the smallest enclosing one is chosen by exact rational comparison.
- Medium (`10^8`) and full (`10^9`) coordinates: the optimality criterion (the centre lies in the closed hull of the points on the circle), checked with exact rational orientation tests that compare products instead of subtracting them.
- At `10^9`, an independent 256-bit side test, `|q d − N|^2` against `|s d − N|^2` for the exact centre `N / d` and a support point `s`, checks `locate` on every point.
- `radius2` at every scale: `|s d − N|^2 / d^2` in `InfInt` from the exact centre for every support point, a different derivation from the side lengths.
- The rounded circle on integer sets, as `double`, `long double` and (below `2^24`) `float`: the three agree bit for bit and match the exact centre and `sqrt(radius2)` within `10^-9` of the scale.
- A Python oracle, an exact `Fraction` brute force over every 1-, 2- and 3-point candidate with the textbook circumcentre formula. It checks `radius2` and `center` exactly on integer sets up to `10^9`, a quarter of them cocircular lattice sets on `x^2 + y^2 = 1105^2` scaled by 900,000, and the rounded circle within `10^-12` of the scale on random doubles at scales `10^-3` to `10^15`. Quick 80, full 800, stress 8,000 rows. The binary runs both versions with the run's `--seed`, so any floating discrepancy reproduces from the printed seed.
- Forced budgets: `enclosing_detail::run` with budgets from 0 to `2n` on small sets and `n` on the large set, against the public result; `welzl` with budget 0 reports exhaustion.

| Operation | Test | Oracle |
|---|---|---|
| `minimumEnclosingCircle` | Fixed: one point, three duplicates, collinear points, a square with its centre, obtuse and acute triangles. Random sets of 1–10 points at scales 3 and 20, some with duplicates. 12 cocircular lattice points on `x^2 + y^2 = 625`, shuffled. Medium random sets. Extremes at `±10^9`. `int` coordinates. 400,000 sorted points in a disk. 100,000 duplicates. A 100,000-point collinear run. Forced fallback runs | Brute-force minimum; hull criterion; known centres and radii; Python `Fraction` brute force; the public result |
| `EnclosingCircle::support`, `points` | Every case: 1–3 distinct indices naming their points, each on the circle | Direct |
| `EnclosingCircle::center` | Every brute-force case; known centres `(2, 0)`, `(12/6, 5/6)`, `(0, 0)`; Python rows | Brute-force centre; `Fraction` centre |
| `EnclosingCircle::radius2` | Every case at every scale; known values 0, 4, `169/36`, 625, `2 * 10^18`; Python rows | Brute-force squared radius; `InfInt` distance from the exact centre; `Fraction` brute force |
| `EnclosingCircle::locate` | Every point of every brute-force case; every point of the random `10^9` sets | Exact rational side of the brute-force circle; 256-bit side test |
| `EnclosingCircle::contains` | Every point of every case | Must hold for all input points |
| `EnclosingCircle::circle` | Every case | Within `10^-15` times the coordinate scale of the exact centre and support distance; `sqrt(radius2)` |
| `EnclosingCircle`: `<<` and `debugView` | `printing()`: the default value (`0 0 0`), one, two and three support points with a rounded circumcircle | Literal expected text |
| Lite forms: `EnclosingCircleLite` (`center`, `locate`, `contains`, hook), `minimumEnclosingCircleLite`, `minimumEnclosingCircleApproxLite` | `liteCheck` wherever `approxCheck` runs (every fixed, cocircular, small, medium, extreme and large case, same seed), on `PLite<lll>`, `PLite<double>` and `PLite<long double>`; the hook in `printing()` on each printed value | The header's exact centre and rounded centre, its side of every input point, its radius within `10^-15` of the scale, support points on the circle; the floating forms within `10^-9` of the scale of the exact circle |
| `minimumEnclosingCircleApprox` | Every integer case above as `double`, `long double` and `float`; 1–40 random dyadic doubles of mixed exponents; all-equal points; Python random doubles; the 400,000-point disk, duplicates and collinear run | The exact circle within `10^-9` of the scale; enclosure; seed independence; bit equality across input types; `Fraction` brute force within `10^-12` |
| Seed | Seeds 7 and 8 on random sets | Same circle for every seed; the same support when the seed repeats |

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20.

SUP35 conversion (2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 2,154 tokens identical. Access: the helpers stand under `protected:`. Printing: `<<` and the `debugView` hook of `EnclosingCircle`, with the tester's printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `014-minimumenclosingcircle_lite.hpp` (Lite Forms above), tested through the same test functions, and a `liteHead` group that checks every member of the shared point type `PLite` and its hook.

Review (2026-12-21): two `@reviewer` passes over the folder's conversion, each on four headers, led to these changes here: the four guards of `locate`, `center`, `minimumEnclosingCircle` and `minimumEnclosingCircleApprox` carry `// guard` with their items under Internals, and the Lite file qualifies `std::shuffle`.

The final checks, `python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6`, first ran on 2026-12-21 (logs `~/.cache/cp-checks/SUP35-geo2`), and after the tester's `liteHead` group was added its own stages ran again (logs `~/.cache/cp-checks/SUP35-geo3`); every stage passed:

| Stage | Result |
|---|---|
| `014-minimumenclosingcircle full g++` | PASS, 2,684,310 checks per configuration, 3 configurations, 6 assertion probes, the Lite forms on the same inputs; `MEMORY peak=1331MB` |
| `014-minimumenclosingcircle full g++-14` | PASS, the same, `MEMORY peak=1322MB` |
| `014-minimumenclosingcircle stress` | PASS, 14,806,934 checks per configuration, `MEMORY peak=928MB` |
| `014-minimumenclosingcircle coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `migration`, `integration` (657 s), `workspace`, `consistency`, `braces` | PASS |

The mutation sample is no longer a final check (user decision 2026-12-21), so this run recorded none.

```bash
python3 '96-Local Testing/07-checks.py' --headers 03-Geometry/005-closestpair.hpp 03-Geometry/007-rotatingcalipers.hpp 03-Geometry/008-coordinate_transform.hpp 03-Geometry/009-triangle.hpp 03-Geometry/011-minkowskisum.hpp 03-Geometry/014-minimumenclosingcircle.hpp 03-Geometry/016-circle_polygon.hpp 03-Geometry/054-fixed_radius_queries.hpp --jobs 6
python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `ffb5f02e3198`; `05-testing.md`, Coverage), the stage `014-minimumenclosingcircle coverage` of the run above:

Coverage run (2026-12-21, lite blob `e860fccbdb8b`), the same stage, for `014-minimumenclosingcircle_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 93 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 76 lines, 2 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 47 branches, 10 with an outcome never taken; Lite: 33 branches, 4
```

- Branch outcomes never taken: the failure paths of the assertions on lines 62, 69, 76, 92, 113 and 116, and in the Lite form 31, 43, 59 and 86; and the four guards of Internals, each reached only past a violated assertion with assertions off: `k` false at lines 13 and 63 (an empty support) and `!n` true at lines 94 and 115 (an empty input).
- Lite form: lines 10 and 13 (`PLite`'s `*` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

## Benchmarks

`014-minimumenclosingcircle_benchmark.py --seed 20260927` (2026-10-19; Intel Core i9-11900H, GCC 16.2.1 `-O2 -DNDEBUG`, one warmup, median of five, shuffle included), run serially on the final code while other sessions kept the load average near 2.2 on the 8-core CPU. Both exact versions must return the same centre and `radius2`, and the floating radius must agree within `10^-9` of the scale. Coordinates are within `10^9`: uniform in the square, uniform in the disk of radius `9 * 10^8`, on that circle (rounded), and Gaussian with deviation `2 * 10^8`.

| Points | n | `minimumEnclosingCircle` (µs) | plain three scans, no move-to-front (µs) | `minimumEnclosingCircleApprox` (µs) |
|---|---|---|---|---|
| square | 10^3 / 10^4 / 10^5 / 10^6 | 48 / 375 / 2,581 / 56,351 | 60 / 576 / 2,764 / 90,375 | 24 / 248 / 2,278 / 40,112 |
| disk | 10^3 / 10^4 / 10^5 / 10^6 | 46 / 556 / 4,884 / 53,047 | 101 / 1,278 / 10,336 / 103,880 | 25 / 263 / 2,370 / 35,621 |
| circle | 10^3 / 10^4 / 10^5 / 10^6 | 64 / 684 / 4,017 / 53,473 | 131 / 1,608 / 6,823 / 85,085 | 31 / 309 / 2,146 / 34,158 |
| Gaussian | 10^3 / 10^4 / 10^5 / 10^6 | 63 / 420 / 6,107 / 69,730 | 121 / 725 / 13,203 / 129,352 | 33 / 224 / 3,313 / 41,768 |

Budgeted move-to-front is faster in every row, by 1.07–2.4×. The floating version is 1.1–2.2× faster than the exact one: one squared distance per test instead of an exact incircle determinant.

Seeding the shuffle with the four axis-extreme points was not adopted. In a scratch comparison (not kept as a driver) it helped only Gaussian inputs alone (2.3× at `10^6`), was neutral or slower elsewhere, and gave no consistent gain together with move-to-front.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#ge05ge27ge44-completeness-sweep-fetched-2026-10-18).

- Library Checker `minimum_enclosing_circle` ([task](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/task.md) and [reference solution](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/sol/correct.cpp)): exact `long long` predicates; it asks for every point on the circle, which `locate` provides.
- [KACTL MinimumEnclosingCircle.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/MinimumEnclosingCircle.h), [cp-algorithms enclosing circle](https://cp-algorithms.com/geometry/enclosing-circle.html), [OI Wiki 最小圆覆盖](https://oi-wiki.org/geometry/random-incremental/), [maspypy minimum_enclosing_circle](https://maspypy.github.io/library/geo/minimum_enclosing_circle.hpp) and [tko919 Enclosing.hpp](https://tko919.github.io/library/Geometry/Enclosing.hpp): the three-loop form, with epsilon predicates in KACTL and OI Wiki and exact ones in maspypy.
- [CGAL Min_circle_2](https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__circle__2.html): exact bounded-side queries and support sets.
- [Welzl 1991, Smallest enclosing disks (balls and ellipsoids)](https://www.stsci.edu/~RAB/Backup%20Oct%2022%202011/f_3_CalculationForWFIRSTML/Bob1.pdf), read 2026-10-19: the expected-linear analysis, the move-to-front heuristic, its measured gains (Table 1) and the absence of an analysis for it.
- `OLD/Team Notebook/src/geometry/welzlmec.cpp`: legacy, double arithmetic, superseded.

## Limits and Handoffs

- `circle` is rounded because the radius is irrational in general; `center` and `radius2` are exact.
- `minimumEnclosingCircleApprox` is exact only up to rounding, and only where every decision survives rounding (see its contract).
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.
- Megiddo's deterministic linear algorithm, the enclosing circle of circles and the smallest circle covering `k` points are planned as row 57 `minimumEnclosingCircleDeterministic` and `minimumEnclosingCircleOfCircles` (GE47) and row 56 `smallestDiskCoveringK` (GE46). Incremental insertion and the rectangular p-centre (row 21) stay not adopted. The 3D ball belongs to row 42.

## Aliases

Search aliases (SUP24, grab --find): 最小圆覆盖, 随机增量法, 最小覆盖圆, 最小包围圆, 最小外接圆.

## History

- 2026-10-18: first implementation (GE05). Independent review: the comment share was reduced, empty input under `NDEBUG` returns an empty result, and `10^9` sets gained the hull criterion and a 256-bit side oracle. Full suite passed on g++ and g++-14, stress passed.
- 2026-10-19: GE05 re-audit rerun, header unchanged; full suite passed on g++ and g++-14, stress passed.
- 2026-10-19 (round 3): exact `radius2` as `Rational<InfInt>`; `minimumEnclosingCircleApprox`; budgeted move-to-front (1.07–2.4× faster in the serial benchmark); `center` defined on an empty support under `NDEBUG`; six probes, a Python exact oracle and 26 hand-made mutants (22 caught, 4 equivalent or runtime only). Independent review: `locate` on an empty support returns 1 under `NDEBUG`, `n < INT_MAX` stated and asserted, the Python oracle seeded from `--seed`, benchmark ratios corrected. Final full suite passed on g++ and g++-14, stress passed.
- 2026-10-19: hand mutation check (quick, optimized and checked builds): 22 killed of 26, the other 4 equivalent or runtime only; no mewt campaign; no tests added; full record: `git show 'bfa4ff3:03-Geometry/Docs/014-minimumenclosingcircle.md'`.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; library-wide full, quick and stress passed.
- 2026-12-21: SUP35 conversion (comments, access, `<<` and hook, Contracts) and Lite forms; two reviews, 2 findings fixed; final checks passed on g++ and g++-14 with the coverage run.
