# 004-convexhull.hpp — Evidence

Owned by package GE01 (geometry foundations, with `001-point.hpp`, `002-line_segment.hpp` and `003-polygon.hpp`). Every operation in the row has a test.

## Contracts

### Numeric Policy

The GE01 numeric policy in [00-notes.md](00-notes.md#rows-0104-ge01) applies.

### convexHull, convexHullIndices, convexHullGraham

Exact integral hulls with `n <= INT_MAX`. Orientation and squared-distance intermediates must fit `lll`, which `|coordinate| <= 10^9` guarantees. Each function works on a copy and removes duplicates. The output starts at the lexicographic minimum, runs CCW and never repeats its start. `keep_collinear` keeps every distinct boundary input point. An entirely collinear set gives its two sorted endpoints, or every sorted distinct point when collinear points are kept. `convexHullIndices` returns the same cycle as `convexHull`, naming each point by its first occurrence in the input; `lowerHullIndices` and `upperHullIndices` do the same for `lowerHull` and `upperHull` (user decision 2026-11-12). All three share the index order `hull_detail::order`. Graham is the angular-scan alternative; its integral angle comparison avoids non-transitive floating predicates.

Correctness and cost: monotone chain keeps the lower and upper hulls by removing turns that violate convexity, and each item enters and leaves each stack at most once. `hull_detail::chain` runs over points or indices through an accessor, so `convexHull` and `convexHullIndices` share one implementation. Ordering indices by `(point, index)` and then removing duplicates by point keeps the first occurrence. Graham scan uses an extreme pivot, exact angular order and, when collinear boundary points are kept, a reversal of the final ray. All three take `O(n * log(n))` time and `O(n)` storage including the output.

### convexHullApprox

Floating `T` only (user decision 2026-12-20; LUOGU P2742 and UVA 10652 ask for a hull of real points), the one exception to the integral-only hulls of the folder's Numeric Policy. Every coordinate must be finite (asserted, probes `approx-nan`, `approx-nan-y`, `approx-inf`, 2026-12-21: a NaN would leave `<` no strict weak order for `sort`). It sorts lexicographically, which is exact, removes equal points (`-0` equals `0`), and runs the same monotone chain as `convexHull` (`hull_detail::cycle`) with `orient` signs rounded in long double. Where every orientation it evaluates rounds to its exact sign (for example, coordinates that are short dyadic rationals), the output equals the exact hull: CCW from the lexicographic minimum, `keep_collinear` as for `convexHull`. Otherwise a nearly collinear point may be kept or dropped, and a nearly degenerate set may be judged collinear or not, differently from exact arithmetic; the result is still a cycle of distinct input points. Coordinates must be finite, and cost is `O(n * log(n))` time and `O(n)` storage.

### convexHullSorted

Same output as `convexHull(p, keep_collinear)` on lexicographically nondecreasing input, asserted with one `O(n)` scan; duplicates are allowed. It skips the sort and runs in `O(n)`, so it reuses a caller's sorted array (maspypy's presorted mode). `convexHull` is `sort` followed by `convexHullSorted`, sharing `hull_detail::cycle`.

### lowerHull, upperHull, lowerHullSorted, upperHullSorted

The Sorted forms take lexicographically nondecreasing input, asserted with one `O(n)` scan, duplicates allowed, and run in `O(n)` (maspypy's sorted mode); `lowerHull` and `upperHull` sort first. All four remove duplicates and return the distinct points of the lower or upper chain from left to right, with both lexicographic extremes included, as in maspypy and Nyaan (CGAL runs both chains CCW and omits one end). `keep_collinear` keeps every distinct input point on the chain.

- A vertical left edge belongs to the upper chain and a vertical right edge to the lower chain.
- Empty input gives an empty result and a single distinct point gives that point. For a collinear set both chains are the two extremes, or every sorted distinct point when collinear points are kept.
- For a hull of positive area, `lowerHull` without its last point followed by `upperHull` reversed without its last point is `convexHull` under the same policy.

Each is one monotone-chain pass of `hull_detail::chain` (the upper one reversed) with no degenerate special case, since a collinear set is a valid chain. Cost: `O(n * log(n))` time unsorted, `O(n)` for the Sorted forms, `O(n)` storage.

### convexHullMelkman

The input is the vertices of a simple polyline or simple polygon ring (no repeated closing vertex), in order and in either orientation. Consecutive equal vertices are allowed, and `n <= INT_MAX / 2` is asserted, since the deque has `2 * n + 1` slots. The output equals `convexHull(p)`: CCW from the lexicographic minimum, without collinear boundary points. Cost: `O(n)` time and storage. Simplicity is not checked: non-simple input gives an unspecified hull, but the loops stay bounded.

Correctness (Melkman's algorithm, Sources):
- A simple polyline is monotone along its collinear prefix, so `p[0]` and the prefix's last point span it.
- The deque starts as the CCW triangle on the first point off that line, which sits at both ends.
- A new point strictly left of both end edges lies inside the hull of the polyline so far: by simplicity, the segment from the last vertex into the hull cannot leave it. Any other point pops the ends that see it, weakly (`orient <= 0`), and is pushed on both.
- A point on a middle hull edge is strictly left of both end edges and is skipped. A point on the line of an end edge next to the last vertex is pushed while one end pops that vertex and the other keeps it; later pushes move the kept collinear vertex into the middle, so the deque is a weakly convex CCW cycle. One chain pass from its lexicographic minimum, a strict vertex, plus a wrap check removes those vertices.

Melkman's paper (pp. 11–12, [00-sources.md](00-sources.md#fetched-2026-11-22-source-check)) takes the vertices of a simple polyline, or of a simple polygon in traversal order, which is the input above. It charges one push and one pop to each vertex for the `O(n)` bound. Its Claim (p. 12) gives the reason of the third bullet: a point on or inside both end edges lies in the hull, since the simple polyline joining the deque's top to it cannot cross the rest of the chain. The paper orients the deque clockwise, so its signs are mirrored here. Three points are the library's own and are argued only above. The paper assumes the first three vertices are not collinear and never repeats a vertex, so the collinear prefix (first two bullets) and equal neighbours are extensions. The paper skips a point on an end edge's line and pops weakly, so its deque stays strictly convex; the header skips only points strictly inside and removes the collinear vertices in its final pass (fourth bullet), and the paper's test is the output-equivalent mutant `COS 565`, `COS 570` (Mutation Testing). The paper returns hull vertices only and has no collinear-retaining mode, as here.

`convexHullMelkman` has no `keep_collinear` (user decision 2026-11-22, removed 2026-12-20): the policy returned the same hull as `convexHull(p, true)` on a narrower domain and measured 1.1 to 1.3 times slower on the star polygon, so `01-principles.md` (Priority) does not keep it, and its exception in `omissions.md` (Recorded Decisions, 2026-11-12) is closed. `convexHull(p, true)` keeps collinear boundary points of any input.

### convexHullJarvis

Any input, duplicates allowed; the output equals `convexHull(p, keep_collinear)`. Cost: `O(n * out)` time and `O(out)` storage, which beats the `O(n * log(n))` hulls when the hull is small (Benchmarks).

The march starts at the lexicographic minimum. At each point `a` it chooses the most clockwise other point; among collinear candidates it takes the farthest, as CGAL does, or the nearest when collinear points are kept. It skips the points on the incoming edge's line behind `a`, which are already visited. The remaining candidates lie in a half-open cone narrower than `pi`: directions in `(-pi / 2, pi / 2]` from the start, and later from the incoming direction up to, but excluding, its reverse. The exact `orient` comparison is therefore a strict order on them, and equal orientation means the same ray. The march ends on returning to the start or when no candidate remains, which happens at the far end of a collinear set and gives the documented collinear outputs. In the domain the hull has at most `n` points; the loop also stops at `n`, so coordinates whose `orient` overflows its wide type (a violated precondition) still terminate in `O(n^2)`.

### Lite Forms

`004-convexhull_lite.hpp` (`03-cpp.md`, Lite Forms) holds the 13 forms `convexHullLite`, `convexHullApproxLite`, `convexHullSortedLite`, `convexHullIndicesLite`, `convexHullGrahamLite`, `convexHullMelkmanLite`, `convexHullJarvisLite`, `lowerHullLite`, `upperHullLite`, `lowerHullSortedLite`, `upperHullSortedLite`, `lowerHullIndicesLite` and `upperHullIndicesLite`, with `keep_collinear` where the header has it, over the folder's `PLite<T>` (`00-notes.md`, Lite Forms), and the shared helpers `hullFlatLite`, `hullChainLite` and `hullIdsLite`. Computing in `T` without widening, they equal the full hulls whenever every orientation fits `T`; `convexHullApproxLite` rounds its orientation signs in `T`, so it equals `convexHullApprox` for `T = long double`. The index forms map each hull point to its first input index through a `map`, `O(n * log(n))` like the header. Grab prints each in 30 to 55 lines with what it uses.

- Kept assertion: `convexHullMelkmanLite`'s `p.size() <= INT_MAX / 2`, which sizes its deque (no probe: it needs more than `2^30` points).
- Dropped assertions: the sortedness checks of the `Sorted` forms, the `INT_MAX` size checks and `convexHullApprox`'s finiteness check.
- `convexHullApproxLite` calls `convexHullLite`, whose body serves both number types.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `convexHullJarvis`: the gift-wrapping march.
  - Guard, `prev = a; a = b;} while (a != prev && a != s && h.size() < p.size());`: the bound `h.size() < p.size()` never ends a march in the domain, where the hull has at most `n` points; it stops one whose `orient` overflowed its wide type (a violated precondition) after `n` points, so the call stays `O(n^2)`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/004-convexhull_tester.py` runs the optimized, checked (`-D_GLIBCXX_DEBUG`) and ASan/UBSan builds of the shared [contest runner](<../../96-Local Testing/_00_contest_runner.py>). Quick mode omits the sanitizers and shrinks the exhaustive and random corpora; stress mode extends them.

| Operation | Test | Oracle |
|---|---|---|
| `convexHull`, `convexHullGraham` (both `keep_collinear` policies) | Canonical orientation and start; duplicates; empty and singleton input; all-collinear input under both policies; caller's input unchanged; exhaustive 3×3-grid subsets and seeded adversarial point sets | Independent supporting-edge (Jarvis) oracle; agreement between hull implementations is supplemental |
| `convexHullIndices` | Index ranges, first-duplicate indices and agreement with the oracle hull on every case, including 20,001-point parabolas | Supporting-edge oracle |
| `convexHullSorted` | Every `verify` case on a sorted copy (both policies), large parabola and collinear sets; probe `sorted-unsorted` | Supporting-edge oracle; expected assertion failure |
| `convexHullJarvis` | Every `verify` case (both policies, input unchanged), large square spiral, 20,001 random points at ±10^9, large collinear set | Supporting-edge oracle; `convexHull` on the large cases |
| `lowerHull`, `upperHull` | Every `verify` case; chain-convention hand cases (square with collinear points, vertical left and right edges, vertical segment, duplicates, empty); large parabola and collinear sets | The oracle's CCW cycle split at the lexicographic maximum; literal expected values |
| `lowerHullSorted`, `upperHullSorted` | Every `verify` case on a sorted copy (both policies), large parabola and collinear sets; probes `lower-sorted-unsorted`, `upper-sorted-unsorted` and the three `-retain` probes through the shared sortedness assertion | The same split oracle; expected assertion failures |
| `lowerHullIndices`, `upperHullIndices` | Every `verify` case under both policies (index range, first-duplicate index, order); `duplicate-heavy and collinear multisets`; empty, duplicate-segment and 32-bit cases; large parabola and line | Supporting-edge oracle chains |
| `convexHullMelkman` | Hand cases with explicit strict answers (n = 0, 1, 2, equal neighbours, collinear polylines, the 3 x 3 lattice ring, points exactly on diagonals from the lexicographic minimum); every case below under `Melkman strict` (the retaining mode was removed 2026-12-20), plus `rectangle(w, h)` with every lattice boundary point and `fan(n, r)` rings with edge lattice points and diagonal dents; sorted sequences and convex-position rings in `verify`; simple polylines and rings (x-monotone polylines with collinear prefixes and vertical runs, star polygons, self-avoiding grid walks and their thinnings, x-monotone rings, rectangles) under the 8 lattice symmetries, reversed, rotated, sliced, with repeated neighbours, input unchanged; 20,001-vertex parabola and square spiral | Supporting-edge oracle, strict answer. An independent review on 2026-11-12 (scratch, outside the suite) checked every simple polyline on the 3 x 3 grid up to length 7 and on the 4 x 3 and 4 x 4 grids up to length 6, also with repeated neighbours and as closed rings, under both policies of the then retaining mode: 0 mismatches against `convexHull`. The generators are simple by construction; no brute-force check of that is recorded |
| `convexHullApprox` | Probes `approx-nan`, `approx-nan-y`, `approx-inf`; 8 fixed sets (empty, singleton, duplicates, all collinear, the 3 x 3 grid) at scales `2^0`, `2^-3`, `2^-60` and `2^40` for `double`, `float` and long double with zeros randomly negated, explicit `-0` cases, 25 (quick) or 1000 (full) random sets per mode (random, collinear, up to `10^6 * 2^e`, long double at `2^(e - 70)`), integers to `10^9` held in `double`; both `keep_collinear` values, the default, input unchanged | The tester's Jarvis oracle on the unscaled integers; inputs chosen so every orientation is exact in long double |
| Lite forms: all 13 hull forms, both `keep_collinear` policies | `suite<Lite>` repeats every header phase through the `Lite` adapter from the same seed (`verify`, `melkman`, `checkMelkman`, `approxCase` on `float`, `double` and long double, large parabola, spiral, collinear) | The independent supporting-edge Jarvis oracle, chain split, first-occurrence indices and cycle-for-cycle equality with the header |
| The Lite point type `PLite` every form of the file opens with: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` (2026-12-21) | Hand-computed literals |

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, mewt 4.0.0, Python 3.14, GNU++20. The final checks of GE01, `python3 '96-Local Testing/07-checks.py' GE01` (`05-testing.md`, Package Checks), ran on 2026-12-20 and, after the independent review's fixes, again in full on 2026-12-21 over the four headers together: 57 of 61 stages passed, and the four mutation samples failed only until their survivors got the notes below, which the check reads. After `/finish GE01`'s review fixes they ran again in full on 2026-12-21: 57 of 61 stages passed, the four mutation stages failing only on the records of the changed blobs; each sample was then rerun with `04-mutation.py sample` over every line changed since `master` and recorded below. After the polygon fixes that the review of `/finish GE01`'s changes asked for, the checks ran a last time on 2026-12-21: all 61 stages passed in 2,026 s; the tables show the counts of that run, and the memory peaks of the run before, since the unchanged suites replayed their cached results.

| Stage | Result |
|---|---|
| `004-convexhull full g++` | PASS, 4,103,187 checks per configuration, 9 assertion probes, `MEMORY peak=1551MB` |
| `004-convexhull full g++-14` | PASS, the same, `MEMORY peak=1557MB` |
| `004-convexhull stress` | PASS, 31,013,187 checks, `MEMORY peak=847MB` |
| `004-convexhull coverage` | PASS, listing below |
| `004-convexhull mutation` | samples below |
| `extraction ops`, `testers` and `lite` for `004-convexhull` | PASS (every row operation and Lite form extracted and compiled on g++ and g++-14, each form within 88 lines) |
| `migration`, `integration`, `workspace`, `consistency`, `braces` | PASS |
| quick mode of the dependent `03-Geometry` testers 005–011, 013–017, 019 and 054, and full mode of the changed tool testers | PASS |

```bash
python3 '96-Local Testing/07-checks.py' GE01
python3 '96-Local Testing/03-Geometry/004-convexhull_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/004-convexhull_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/004-convexhull_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `74c1a249803c`; `05-testing.md`, Coverage), the stage `004-convexhull coverage` of the run above:

Coverage run (2026-12-21, lite blob `0ae20114f2f1`), the same stage, for `004-convexhull_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/004-convexhull_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 121 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 109 lines, 3 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/004-convexhull_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 58 branches, 10 with an outcome never taken; Lite: 48 branches, 5 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 15, 19, 62, 63, 124 and 152, and in the Lite form 114; and four outcomes no input of the domain reaches, at lines 81, 141, 146 and 165 and the same tests of the Lite form at 76, 131, 136 and 153:
  - `i > 1` false in `convexHullGraham`: an all-collinear input returns earlier through `degenerate`, so some point lies off the line through `o` and the last point and the scan stops above 1;
  - `top - 1 > bot` false in `convexHullMelkman`: the deque stays a convex polygon of at least three vertices with `x` outside it, so the top pops stop before reaching `d[bot] = x` (Melkman's Theorem, Sources);
  - `h.size() >= 3` false in `convexHullMelkman`'s closing test: a non-collinear input keeps at least three hull vertices, and the test pops only a collinear wrap point (a brute force over 3 · 10^6 simple polylines and rings on grids up to 5 x 5 found no reflex wrap and no size-3 pop, 2026-12-21);
  - `h.size() < p.size()` false in `convexHullJarvis`: the guard, reached only past a violated precondition (Internals).
- Lite form: lines 8, 10 and 11 (`PLite`'s `+`, `*` and `/`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller; the Lite file's mutation sample of 2026-12-21 on blob `1f7a9c9ae0a9` killed their mutants.

Mutation sample (2026-12-21, header blob `74c1a249803c`): 43 of 50 killed; equivalent: 113 the asserted bound n <= INT_MAX of `convexHullApprox` fails only for 2^31 points (32 GB of input), beyond any test machine; 276 `min` and `max` are symmetric; 518 differs only at n = INT_MAX, inside the domain, where the mutant fails its assertion: no test can build those 2^31 - 1 points (32 GB of input), so this survivor is untestable rather than equivalent; 575 the scan leaves with i <= n, so `i >= n` is `i == n`; 622 `convexHullMelkman` reaches its closing test with three non-collinear points, whose hull keeps at least three vertices, and at three the closing turn is counterclockwise, so `!= 3` stops where `>= 3` fails the turn test; 625 as 622, for `> 3`; 626 the deque is convex, so the closing turn is never clockwise and `<= 0` is `== 0`

Mutation sample (2026-12-21, lite blob `0ae20114f2f1`): 49 of 50 killed; equivalent: 683 as 622 of the header, for `convexHullMelkmanLite`

## Benchmarks

The [benchmark driver](<../../96-Local Testing/03-Geometry/00-foundations_benchmark.py>) with `96-Local Testing/03-Geometry/00-foundations_benchmark.json` times `convexHull` (monotone chain), `convexHullGraham`, `convexHullSorted` (on a presorted copy), `convexHullJarvis` (skipped when hull size times `n` exceeds 5·10^7) and `convexHullMelkman` (on the star polygon) at 32, 2,048 and 32,768 points, under both retention policies. Inputs: random coordinates, duplicate-heavy grids, collinear points, parabolic convex-position points, a square's 4 corners plus interior points, and a star-shaped simple polygon in angular order. The same driver times `segmentDistanceApprox` against `linearDistanceApprox` on 2,048 and 32,768 random segment pairs at `|coordinate| <= 10^9` (row 02's ruling-4 keep, `duplicates.md`). There are 151 measurements, each the median of five timed calls after one warmup. Hull timings include the input copy and output allocation; every complete canonical output is checked outside the timed interval. Distances are stored in the timed loop and compared afterwards with the exact rational distance (relative `1e-9`). Flags are `-std=gnu++20 -O2 -DNDEBUG`. The record includes the seed, CPU and compiler, input settings, code hashes and a checksum. Every hull uses `O(n)` storage (Jarvis `O(out)`); no peak-RSS claim is made.

Latest run: 2026-11-12 (`/finish GE01`, experiment none), Intel Core i9-11900H, GCC 16.2.1, seed 20260927, run alone after the mutation campaigns on the final headers.

- Monotone chain stays the default, about 2.3 times faster than Graham on random points. `convexHullSorted` saves the sort (2.5 to 20 times faster).
- Jarvis wins below a crossover of about 5 to 10 hull points: at 32,768 points it is faster with 2, 4 and 5 hull points (collinear strict, square, grid strict) and slower from 12 (grid at 2,048) and 27 (random) on. Collinear retention makes it quadratic.
- On the unsorted simple polygon, strict Melkman beats monotone chain by 3.7 times, but Melkman with `keep_collinear` is 1.1 to 1.3 times slower than `convexHull(p, true)`: its per-point `O(log(out))` boundary search costs more than the sort it avoids. This 2026-11-12 measurement is the evidence for removing that policy (Contracts, `convexHullMelkman`); the driver no longer times it.
- `segmentDistanceApprox` is 18.5 (2,048 pairs) and 16.2 (32,768 pairs) times faster than `linearDistanceApprox`.

Medians in microseconds, strict policy unless noted:

| Distribution (n, hull size) | Monotone chain | Graham | Sorted | Jarvis | Melkman |
|---|---|---|---|---|---|
| Random (32,768, 27) | 2,914 | 6,604 | 1,183 | 6,384 | — |
| Random (2,048, 19) | 136 | 279 | 53 | 240 | — |
| Square corners (32,768, 4) | 2,843 | 6,604 | 1,074 | 994 | — |
| Square corners (2,048, 4) | 142 | 307 | 58 | 64 | — |
| Grid (32,768, 5) | 2,446 | 3,865 | 367 | 1,225 | — |
| Grid (2,048, 12) | 121 | 266 | 31 | 149 | — |
| Collinear (32,768, 2) | 1,866 | 1,767 | 92 | 553 | — |
| Collinear retained (2,048, 2,048) | 62 | 73 | 6 | 36,672 | — |
| Parabola (32,768, 32,768) | 2,122 | 3,922 | 396 | skipped | — |
| Star polygon (32,768, 111) | 2,647 | 6,556 | 1,076 | 25,636 | 725 |
| Star polygon retained (32,768, 111) | 2,637 | 6,491 | 1,060 | 25,612 | 2,995 |
| Star polygon (2,048, 41) | 123 | 292 | 54 | 577 | 33 |
| Star polygon retained (2,048, 41) | 121 | 293 | 53 | 566 | 158 |

| Segment pairs | `segmentDistanceApprox` | `linearDistanceApprox` |
|---|---|---|
| 32,768 | 1,768 | 28,626 |
| 2,048 | 95 | 1,753 |

```bash
python3 '96-Local Testing/03-Geometry/00-foundations_benchmark.py' --seed 20260927
```

## Sources

GE01 run of 2026-12-20 (sources with their SHA-256 and the parts read): [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-12-20).

The implementation was written independently from the algorithms below. Notebook implementations were compared, not copied as correctness guarantees. Completeness-sweep sources: [00-sources.md](00-sources.md#ge01-completeness-sweep-fetched-2026-10-07); candidates not adopted: [00-notes.md](00-notes.md#ge01-completeness-decisions-2026-10-07). GE01 re-audit sources: [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-11-11); its decisions: [00-notes.md](00-notes.md#ge01-re-audit-decisions-2026-11-11).

- [KACTL team notebook PDF](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/kactl.pdf), November 24, 2024 edition, printed pp. 16–18 (hull): operations, overflow warnings and degeneracy conventions.
- [cp-algorithms: Convex hull construction](https://cp-algorithms.com/geometry/convex-hull.html), inspected September 27, 2026.
- A. A. Melkman, "On-line construction of the convex hull of a simple polyline", Information Processing Letters 25 (1987) 11–12, read in full on 2026-11-22 from the local copy ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)): Algorithm Hull, the Theorem and its proof back `convexHullMelkman` (compared under Correctness). The implementation was also compared with CGAL's `ch_melkman_impl.h` (fetched 2026-11-11, [00-sources.md](00-sources.md#ge01-re-audit-fetched-2026-11-11)).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 凸包, 二维凸包, 求凸包, 安德鲁算法, 单调链, 格雷厄姆扫描, 葛立恒扫描法.
Aliases (GE01): Melkman, Melkman algorithm, simple polygon hull, Jarvis march, gift wrapping, lower hull, upper hull, presorted hull, hull indices, lower hull indices, 卷包裹法, 礼品包装算法, 上凸壳, 下凸壳.

## History

- 2026-09-27: original GE01, full suite (seed 20260927, 1,151,038 checks) and benchmark passed on g++ 16.
- 2026-10-07: re-audit, added `convexHullIndices` and the shared `hull_detail::chain`; 3 findings fixed; full suite, stress and benchmark passed on g++ 16; independent review confirmed three package defects, all fixed, none in this header.
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (OI Wiki page titles and common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: GE01 re-audit (GE01, started 2026-11-11): added `convexHullSorted`, `lowerHull`, `upperHull`, `lowerHullSorted`, `upperHullSorted`, `convexHullMelkman` and `convexHullJarvis`, with `hull_detail` reorganized (`dedupe`, `chain`, `cycle`, `side`); independent review: 4 findings fixed (the Sorted chain forms, Melkman `n <= INT_MAX / 2`, the Jarvis loop bound, the Melkman collinear-vertex argument); first mutation campaign, whose survivors added default-policy calls and removed Melkman's redundant equal-neighbour test; benchmark rerun with five algorithms and six distributions; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-12: `/finish GE01`: added `lowerHullIndices`, `upperHullIndices` and Melkman `keep_collinear` by user decision; Melkman source entry; benchmark rerun on the final headers (Melkman `keep_collinear` slower than `convexHull(p, true)`); the tester's probe fallback, which passed the runner's death check, fixed and `hull_detail::boundary` tested directly; changed-lines mutation campaign; full on g++ and g++-14 and stress passed.
- 2026-11-12: mutation record (mewt 4.0.0, 41 changed lines): 192 killed of 210; earlier campaigns that day (whole file, a sample of 500 of 666; 3 lines after Melkman's equal-neighbour test was removed); the open survivors equivalent or on size assertions; tests added: the default-policy calls; full record: `git show 'bfa4ff3:03-Geometry/Docs/004-convexhull.md'`.
- 2026-12-20: GE01 run (`/package GE01`, to 2026-12-21): added `convexHullApprox` (user decision 2026-12-20); `convexHullMelkman`'s `keep_collinear` removed (user decision 2026-11-22); converted (comment shapes, 135-character layout, the `// guard` in `convexHullJarvis`, Contracts); 13 Lite forms in `004-convexhull_lite.hpp`; final checks passed (Commands and Results).
- 2026-12-21: GE01 independent review (`@reviewer`, xhigh), fixes here: `convexHullApprox` asserts finite coordinates (probe `approx-nan`), and its Lite form calls `convexHullLite`; final checks rerun in full and passed (Commands and Results).
- 2026-12-21: `/finish GE01` review (`@reviewer`, xhigh, 14 findings, all fixed). Here: probes `approx-nan-y` and `approx-inf` for `convexHullApprox`, and a stale pointer fixed; the header is unchanged. Final checks rerun (Commands and Results); mutation samples over every line changed since `master`: header 43 of 50, Lite 49 of 50.
