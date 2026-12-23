# 005-closestpair.hpp — Evidence

Owned by package GE02, with `006-circle.hpp`, `007-rotatingcalipers.hpp` and `008-coordinate_transform.hpp`. Every operation in the row has a test with an independent oracle.

## Contracts

### Numeric Policy

The GE02 numeric policy in [00-notes.md](00-notes.md#rows-0508-ge02) applies. `closestPair`, `closestPairSimple`, `closestPairRandomized` and `closestPair3` are exact: signed integral coordinates, every predicate widened to `lll`, no epsilon and no floating arithmetic (`cellSide`'s rounded root only sizes windows and cells, as argued below). Only `closestPairRandomized` and `closestPairApprox` draw random numbers, and they affect only the running time. `closestPairApprox` and `minimumPerimeterTriangleApprox` compare computed `long double` values under the policy's rounding rules.

### ClosestPair, closestPair

`closestPair(const vector<Point2<T>> &)` returns `ClosestPair { pair<int,int> ids; lll distance2; }`. `T` is a signed integral type of at most 64 bits; the tests instantiate `int8_t`, `int16_t`, `int` and `lng`. The input is preserved. `ids` are original indices in increasing order, and the lexicographically smallest index pair wins every squared-distance tie. Fewer than two points return `ids = {-1, -1}, distance2 = 0`. A duplicate pair is a valid answer with zero distance, told apart from the no-answer case by its indices.

Preconditions: `n <= INT_MAX`, and the squared bounding-box diagonal is at most `2^127 - 1`. `closest_detail::fits` asserts the span with unsigned 128-bit subtraction, which cannot overflow even for a fully spread signed-64-bit input. Differences widen before subtraction, so every distance fits signed `lll`. Coordinates may use the full signed-64-bit range (extreme singletons and tight clusters near either end work); the restriction is on the span. Under `-DNDEBUG` the bounds remain preconditions.

Worst case: deterministic `O(n * log(n))` time and `O(n)` memory (two `int` arrays plus `O(log(n))` stack). The initial sort by (point, original index) reproduces a stable (x, y) sort with `std::sort`'s worst-case bound, and the y merges keep that order on equal y.

Correctness: in (point, index) order each group of equal points is contiguous with its two smallest indices adjacent, so scanning adjacent equal pairs yields the lexicographically smallest zero-distance answer. That prepass returns at once, so no strip meets arbitrarily many tied zero-distance pairs. On a horizontal or vertical line an optimum is an adjacent pair in coordinate order, so the function scans adjacent pairs and returns. The recursion splits the fixed x order; brute-force leaves settle their pairs, and each return produces y order by a linear merge. A cross-half pair at least as good as the current answer lies in the closed x strip and the closed y window. Both filters reject only distances `>` the current one, so equal-distance pairs stay eligible for the tie rule. Each half has no pair closer than the global best, and the half-square packing argument bounds the candidates per point by a constant. Shrinking the best during the scan cannot invalidate an earlier exclusion.

The recursion follows the archived divide and conquer but replaces its arithmetic domain, no-answer value, sort, duplicate handling and ties, avoiding the archive's finite INF64 sentinel, 64-bit squaring and subtraction overflow and unspecified pair order. The archived bytes are unchanged.

Printing: `<<` writes the record's fields in declaration order, `ids.first ids.second distance2`, apart by single spaces (`-1 -1 0` for no pair). The `debugView` hook records `ids` as a pair and `distance2`. `ClosestPair` has no member functions, so no helper stands under `protected:`.

### closestPairRandomized

`closestPairRandomized(const vector<Point2<T>> &, ulng seed = CustomHash::rnd)` has `closestPair`'s domain, assertions, result and tie rule, and returns exactly `closestPair`'s answer for every seed. It is Las Vegas: the seed (from `06-Miscellaneous/002-customhash.hpp`) changes only the running time, `O(n)` expected for every input, with `O(n)` memory (a hash table of `2^ceil(log2(2n))` slots and four `int` arrays).

Algorithm (Rabin 1976, as in cp-algorithms): draw `n` uniform pairs of distinct indices and let `d` be their least squared distance. Grid the plane by cells of side `s = cellSide(d)`, keyed by `floor((x - x_min) / s)` and `floor((y - y_min) / s)` as `ulng` (a span of `2^64 - 1` fits), hashed by SplitMix64 with the advanced seed and linear probing. Scan every pair inside a cell and between a cell and its four forward neighbours `(1, -1), (1, 0), (1, 1), (0, 1)`. A neighbour key past an edge, including `y - 1` wrapping to `2^64 - 1` below the first row, names no occupied cell, because `fits` keeps every cell index below `2^63.5 + 1`. `d == 0` takes `s = 1`, whose cells are single points, and updates only each cell's first two members, its two smallest indices, since counting-sort placement keeps members in increasing index order.

Correctness: the optimum `D <= d`, and a pair within `sqrt(d)` has integer `|dx|, |dy| <= floor(sqrt(d)) <= s`, so it differs by at most one cell per axis; every pair at distance `D` is examined, and the shared `update` applies the tie rule. With `d == 0` the zero-distance pairs are the pairs of equal points, and the smallest of them is the smallest first-two pair over all cells. Time: the pairs closer than `d` number the rank of the minimum of `n` samples among `n(n - 1) / 2` pairs, `O(n)` expected. The pairs in neighbouring cells number `O(n + #pairs within sqrt(2) * 2s)`, which splitting each cell into four quarter cells bounds by a constant times `n` plus the pairs closer than `d`. For `d >= 6` a quarter cell has diameter `s / sqrt(2) <= (sqrt(d) + 1) / sqrt(2) <= sqrt(d)`, and since cells are half-open, two lattice points in one quarter cell are strictly closer than `d`; below that a cell spans at most 3 x 3 lattice positions, whose repeated points are pairs closer than `d`. A sampled `d == 0` would break the bound, since every pair of a repeated point is within 0; hence the one update per single-point cell.

`cellSide(d)` is `lll(sqrt((long double)ulll(d)))`, which is `floor(sqrt(d))` or one more. For `1 <= d <= 2^127 - 1` (`fits`) let `F = floor(sqrt(d)) < 2^63.5`. The conversion and the root each round to nearest with a 64-bit significand, so the computed root of any `d >= F^2` is at least `F * (1 - 2^-65)` before its own rounding, less than half a spacing below the representable `F`. When `F` is a power of two the gap can reach half a spacing, but then `F^2` is representable and the converted `d` is at least `F^2`, so the root is at least `F`. It therefore rounds to at least `F`, and symmetrically to at most `F + 1` for `d < (F + 1)^2`. A scratch check of 312 million values (every `F < 2 * 10^6`, a window around each power of two up to `2^64`, the top `3 * 10^6` values of `F` and random ones; at each, `F^2`, `F^2 + 1`, `F^2 + F` and the two values below `(F + 1)^2`) found every result in `[F, F + 1]`. The argument needs the 64-bit significand of x87 extended precision, which GCC on x86-64 Linux and on mingw-w64 (Codeforces) provides; a 53-bit `long double` would break it. A negative `d`, possible only past a violated `fits` under `NDEBUG`, converts to an unsigned value below `2^128`, so `s <= 2^64`: `closestPair3` stays `O(n log n)`, while `closestPairRandomized` may truncate `s = 2^64` to a zero side and stop on an integer division trap. Either way the process ends within the operation's bound with no meaningful result (`03-cpp.md`, violated preconditions).

### closestPairApprox

`closestPairApprox(const vector<Point2<T>> &, ulng seed = CustomHash::rnd)` takes floating `T` (`float`, `double`, `long double`, and any wider type such as GCC's `__float128`, whose points it converts to `long double` points once at entry, as `dist2` rounds them), finite (asserted; under `NDEBUG` a non-finite coordinate returns `{-1, -1}` before any allocation or sort), `n <= INT_MAX`, and returns the increasing index pair; fewer than two points return `{-1, -1}`. For every seed it returns exactly the brute-force pair minimizing the computed `dist2(p[i], p[j])` of `001-point.hpp` (coordinates widened to `long double`, subtracted, squared, summed), the lexicographically smallest on equal computed values. Squared differences must neither overflow nor underflow, so distinct points keep a nonzero computed distance; for a wider `T` points are distinct after the conversion, so two that round to the same `long double` point are a repeated point at distance 0. It is Las Vegas: the seed changes only the running time, `O(n)` expected on distinct points while every rebuild's side stays in `[2^-1020, 2^980)` and above `span / 2^40` (the guards below), `O(n * log(n))` expected otherwise (the work before the fallback plus the divide and conquer), and `O(n^3)` in the worst case over seeds (a rebuild at every insertion, each insert probing every slot), with `O(n)` memory (a table of `2^ceil(log2(2n))` 24-byte slots, two `int` arrays and a `lng` list of used slots, plus the divide and conquer's on a fallback).

Algorithm (Khuller and Matias's random-incremental grid, as maspypy's `closest_pair`): shuffle the indices by Fisher–Yates with SplitMix64 from the seed, start from the best of the first two, and insert the points in that order into a hashed grid. Fine cells have side `s = sqrt(d) (1 + 2^-8)` for the best computed squared distance `d` at the last rebuild, indexed by `trunc(double(x - x_min) * fl(1 / s))` with the subtraction in `double` (in `long double` for `long double` input), and the table keys coarse cells of side `2 s` (fine indices shifted right by one), so a point's fine neighbours fill the `2 x 2` coarse block its fine index's low bits select: four lookups. Slots hash with `CustomHash::combine` of the seeded SplitMix64, as `closestPairRandomized` does, and probe linearly; a rebuild clears only the used slots. A point that lowers the best rebuilds the grid over the points inserted so far. The grid gives up and the shared divide and conquer `closest_detail::closest2` answers instead when `s` falls outside `[2^-1020, 2^980)` (`d == 0` from a repeated point gives `s = 0`) or `span >= 2^40 s` (`span` the larger coordinate range). Below 1,024 points the divide and conquer answers directly, the crossover measured under Benchmarks.

Correctness: on a rebuild the guards hold, so `1 / s` is finite, each computed fine coordinate is below `2^40` and it is off its real value `(x - x_min) / s` by less than `2^-10`: the subtraction rounds by at most `span 2^-53` (plus `2^-1075` among subnormals), the conversion to `double` by a relative `2^-53` plus at most `2^-1075`, which is below `2^-55 s`, and the reciprocal and the product each by a relative `2^-53`. Without the lower bound a subnormal `s` made `1 / s` infinite, turning cell indices into a NaN conversion and every point into one cell. Two points whose fine indices differ by two or more therefore have computed coordinates more than one apart, so `|x_i - x_j| > s (1 - 2^-9) > sqrt(d) (1 + 2^-10)`, and the computed `dist2`, which loses a relative few `2^-64`, exceeds `d`. When a point arrives, every earlier point is in the grid and `d` is at least the current best, so every earlier point within the current best (ties included) is in the scanned block. Every pair whose computed distance is at most the final best is thus examined when its later point arrives, and the shared `update` applies the tie rule, which gives the brute-force answer. The fallback is the divide and conquer argued below.

Time: the `k`-th point lowers the best only if it belongs to every closest pair among the first `k`, with probability at most `2 / k` over the shuffle, and that rebuild costs `O(k)`, so rebuilds cost `O(n)` expected. Inserted points are pairwise more than `sqrt(d) (1 - 2^-60)` apart, so a coarse cell holds `O(1)` of them; the seeded hash keeps probe sequences `O(1)` expected. Repeated points cost the incremental work done before the first zero distance plus the divide and conquer.

The divide and conquer `closest_detail::closest2` is shared with `closestPair`. Its exclusions stay exact on computed values because rounding is monotone: `fl(fl(dx^2) + fl(dy^2)) >= fl(dx^2)`, so a strip point with `fl(dx^2) > best` cannot beat or tie `best`, and `fl(y_a - y_j)` grows as `y_j` falls, so the backward window scan stops correctly. The collinear shortcut is off for floating input: on rounded values a non-adjacent pair can tie the best adjacent pair with smaller indices.

### closestPairSimple

`closestPairSimple(const vector<Point2<T>> &)` has exactly `closestPair`'s domain, assertions, result and tie rule. It is KACTL's sweep: after the shared `sorted` prepass (which settles every zero distance and returns), the points are swept by increasing y, and an `std::map` keyed by `(x, y)` in `lll` holds the points less than `w = cellSide(best) + 1` below the current one. Each point scans the map from `(x - w, y)` to `(x + w, y)` and is then inserted. Since `w > sqrt(best)` and both bounds exclude only points at least `w` away in one axis, every earlier point within the current best is scanned, ties included, so the shared `update` gives `closestPair`'s answer. Coordinates and window bounds are widened to `lll`, so a full signed-64-bit span cannot overflow. The scanned points of one window are pairwise at least `sqrt(best)` apart in a `2 w x w` box with `w <= 2 sqrt(best) + 1`, hence `O(1)` of them: `O(n * log(n))` time and `O(n)` memory. It is the lighter form of `closestPair` (KACTL `ClosestPair.h`), kept although not half the lines with dependencies counted (grab: 130 of 148; a Priority exception, user decision 2026-11-27, recorded in `omissions.md`).

### closestPair3

`closestPair3(const vector<Point3<T>> &)` has `closestPair`'s result type, tie rule, input preservation, no-answer value and type domain. The asserted span condition is `dx^2 + dy^2 + dz^2 <= 2^127 - 1`. Worst case: deterministic `O(n * log(n))` time and `O(n)` memory (six `int` arrays and one `lll` row-key array, plus `O(log(n))` stack), with no hashing or randomization.

Correctness: the recursion maintains two merged orders, by y and by z. At a merge, `d` is the current best (`d >= 1` after the prepass) and `s = cellSide(d)`, so `floor(sqrt(d)) <= s <= floor(sqrt(d)) + 1`. Slab points satisfy `(x - x_m)^2 <= d`. The slab is bucketed into rows by the truncated quotient `y / s`; row 0 spans `(-s, s)` and every other row `s` values, each at least `s` tall, and the quotient is monotone in y. Ranks come from the y order, and a stable counting sort of the z order makes every row z-sorted in `O(slab)`. A pair within `sqrt(d)` has `|dy| <= s`, so it lies in one row or two adjacent rows. Each point back-scans its own row while `dz^2 <= best`, and a monotone pointer scans the previous adjacent row for `|dz| <= s`. Points on one side are pairwise at least `sqrt(d)` apart, so a `2 sqrt(d) x 4 sqrt(d) x 4 sqrt(d)` box holds `O(1)` of them and both scans examine `O(1)` points each. Each level is `O(n)`, giving `O(n * log(n))` after the initial sort, which matches the `Omega(n * log(n))` algebraic decision-tree lower bound deterministically.

### minimumPerimeterTriangleApprox

`minimumPerimeterTriangleApprox(const vector<Point2<T>> &)` takes integral `T` of at most 64 bits or floating `T`, finite (asserted on the `long double` points; under `NDEBUG` a non-finite one returns `{-1, -1, -1}` before the sort), `n <= INT_MAX`; for floating `T` coordinate differences must be zero or normal, since the slack below is relative. With `q` the points cast to `long double`, it returns increasing ids `i < j < k` minimizing the computed `distanceApprox(q[i], q[j]) + distanceApprox(q[j], q[k]) + distanceApprox(q[i], q[k])` (in that order on the sorted ids), the lexicographically smallest triple on equal computed values. Collinear and repeated points form degenerate triangles (three equal points give 0); fewer than three points return `{-1, -1, -1}`. Worst case `O(n * log(n))` time, `O(n)` memory.

Algorithm (the divide and conquer of cp-algorithms' closest-pair article, extended to triangles): sort by (point, id); runs of three or more equal points settle a zero perimeter at once and return their smallest triple. Otherwise recurse on the x order, brute-force blocks of fewer than six points, merge by y, keep the points within `per / 2` in x of the split, and for each strip point scan the pairs that follow it within `per / 2` in y.

Correctness: a triangle of perimeter at most `per` has every side at most `per / 2`, so a triangle crossing the split lies in the strip and spans at most `per / 2` in y from its lowest vertex. The filters use `per / 2 * (1 + 2^-40)`, far above the rounding of the computed sums and differences, so every triple whose computed perimeter ties or beats `per` is examined and the result equals the brute force on computed values; the slack only admits extra candidates. Time: after the prepass each point repeats at most twice, and every triple on one side has perimeter at least `per`, so a square of side `per / 5` holds at most two points of a side (three would form a triangle of perimeter at most `4 per / 5`). A `per x per / 2` window therefore holds at most 36 points, and each strip point examines `O(1)` triples.

### closestPairNaive, closestPair3Naive, minimumPerimeterTriangleApproxNaive

All-pairs and all-triples scans with exactly the domain, assertions, result and tie rule of `closestPair`, `closestPair3` and `minimumPerimeterTriangleApprox` (user decision 2026-11-14, Priority: lighter). The pair scans share `closest_detail::update` and the exact `lll` distances, so ties fall to the smallest ids in any scan order. The triangle scan shares `updateTriangle`, the sorted-triple perimeter expression the divide and conquer evaluates, so both return the same triple. Cost: `O(n^2)` time (`O(n^3)` for triangles) and `O(1)` extra memory (`O(n)` for the triangle's `long double` copy).

### Lite Forms

`005-closestpair_lite.hpp` (`03-cpp.md`, Lite Forms) holds nine forms over the folder's `PLite<T>`, and the 3D ones over `P3Lite<T>` (`00-notes.md`, Lite Forms), with the shared helpers `closestUpdateLite`, `closestSortLite`, `closestNaiveLite` and `trianglePerimeterLite`. The pair forms return `pair<T, pair<int, int>>`, the squared distance and the increasing ids, in place of `ClosestPair`: comparing such pairs lexicographically is the tie rule, so every update is one `min`, and fewer than two points give `{0, {-1, -1}}`. They compute in `T` without widening, so they are exact when every squared distance fits `T`; a caller with 64-bit coordinates passes `lll`, as the tests do. Grab prints each with what it uses (printing not counted):

- `closestPairLite` (55 lines): the header's divide and conquer with the same prepass, strip and window filters and tie rule, merging with `std::inplace_merge` (`O(n)` per merge with the temporary buffer libstdc++ allocates). It leaves out the header's collinear shortcut, which only saves time on a horizontal or vertical line, where the recursion is already `O(n * log(n))`.
- `closestPairNaiveLite` (30) and `closestPair3NaiveLite` (44): the all-pairs scan, shared as `closestNaiveLite`.
- `closestPairSimpleLite` (45): the ordered-set sweep, a `map` keyed by `PLite<T>`, whose lexicographic order is the header's `(x, y)` key. Integral `T`; the window bounds `x +- w` must fit `T`.
- `closestPairRandomizedLite` (58): Rabin's sampled grid as in the header, expected `O(n)` for every seed, drawing from `std::mt19937_64(seed)` instead of `CustomHash` (default `rndLite`, the clock once per process; pass a seed for a reproducible run), and hashing cells by two SplitMix64 finalizer rounds with a drawn salt into linear-probed slots that head per-cell lists. Points enter in decreasing index order, so each list is increasing and a single-point cell's first two entries are its two smallest ids, as the header's counting sort gives. Integral `T`.
- `closestPairApproxLite` (59): the ids of `closestPairLite` on floating `T`, `O(n * log(n))` in the worst case, the header's answer whenever its distances are computed in the same type (`T = long double`, since the header computes in `long double`). The header's random-incremental grid does not fit: the grid with its exactness guards needs the divide and conquer as its fallback, about 35 lines over these 59. It therefore leaves out the seed, and the `{-1, -1}` return for a non-finite coordinate under `NDEBUG`.
- `closestPair3Lite` (84): the header's slab rows (truncated `y / s` rows, a counting placement of the z order, the own-row back scan and the adjacent-row z window), deterministic `O(n * log(n))`. Integral `T`.
- `minimumPerimeterTriangleApproxLite` (53) and `minimumPerimeterTriangleApproxNaiveLite` (30): the header's divide and conquer and triple scan, computing in `long double` from any `T` of the header's domain exactly as the header does (coordinates converted before subtracting, `std::hypot` as `distanceApprox`, the sorted-triple sum order, the `1 + 2^-40` slack).

No form keeps an assertion: none of the header's (`n <= INT_MAX`, the span bound, finite coordinates) keeps a memory access in bounds, and the `static_assert`s on the coordinate type go with the widening they guard.

### Ownership

Range-restricted closest pair is row 29 (`029-point_set_queries.hpp`, `rangeClosestPair`; [00-notes.md](00-notes.md#ownership-boundaries)).

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `closest2`: the planar divide and conquer behind `closestPair` and `closestPairApprox`.
  - Guard, `if (b.d == W(0) || line) { return b; }`: ends the search after the sort when a duplicate point gives distance 0 among sorted neighbours, or when every integral point lies on one axis-parallel line (`line`), where the sorted neighbours already hold the closest pair and its smallest ids. Time only: without it the divide and conquer returns the same pair, so every test passes either way.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/005-closestpair_tester.py` drives the C++ suite and a Python bigint oracle in both dimensions; its docstring states the mode coverage. The header and its Lite forms run the same C++ suite with the same seeds in two processes at once, and the run fails when either does. C++ oracle failures shrink by single-point deletion to a locally minimal input before printing it. Python failures print the seed, the full input, the expected and actual values and the command.

| Operation | Test | Oracle |
|---|---|---|
| `ClosestPair`, `closestPair`, `closestPair3`: empty, singleton, no answer, extreme singletons, duplicate groups, input preserved | Fixed C++ regressions and the Python bigint protocol in every configuration | Expected values; Python bigint |
| `closestPair`: original indices and lexicographic ties | Exhaustive ordered 2x2 lists through length 7; all 512 3x3 subsets in natural and shuffled order; tied-x and tied-y grids | O(n^2) oracle |
| `closestPair`: divide, merge and strip crossings | 1,200 random grid, sparse wide, tied-x and tied-y clouds; shuffles, quarter turns and translations; 500, 50,000 and 250,000-point lattice, vertical line, horizontal line, all-equal and duplicates-off-a-line inputs with known answers, the last within 5 s in the optimized build | O(n^2) oracle |
| `closestPair3`: ties and degeneracies | Exhaustive ordered 2x2x2 lists through length 5 (37,449 lists); 4,000 random 3x3x3 subsets, each also shuffled | O(n^2) oracle |
| `closestPair3`: slab rows and adjacent-row scan | 1,200 random clouds (wide 3e18, dense 13^3, 81^3) including fixed-x planes, fixed-y planes and the slanted `y = x, z = 0` plane, with axis rotations, quarter turns and translations; 64,001-point lattices (cube, plane) and a diagonal line; a 1,000,001-point (1,001 in quick) y-line and two-row plane that put the whole input in one slab, each with a known index answer | O(n^2) oracle; known answer |
| Arithmetic width and domain (2D and 3D) | Python arbitrary-integer cases per configuration (509 in 2D, 505 in 3D), each also through `closestPairNaive` and `closestPair3Naive`: exact distances beyond float precision, near-`2^127` squared span, signed-64-bit endpoint clusters, wide random and duplicate data | Python bigint |
| Coordinate types | `int8_t`, `int16_t`, `int`, `lng` (2D); `int8_t`, `int` (3D); `int` distances above signed 64 bits | O(n^2) oracle |
| `closestPairNaive`, `closestPair3Naive`, `minimumPerimeterTriangleApproxNaive` | Every oracle-checked case of their fast forms (exhaustive, subset and random rounds; 2D typed rounds; 3D `int` and `int8_t` extremes) and, for the pair scans, the Python bigint protocol (`--oracle-naive`, `--oracle3-naive`); probes `naive-span-x` and `naive-diagonal3` | O(n^2) and O(n^3) oracles; Python bigint |
| Type domains (`static_assert`) | Once per full or stress run, 31 `-fsyntax-only` compiles: each operation compiles for its documented coordinate types (`closestPairSimple` for `int`, `lng` and `int8_t`; `closestPairApprox` also for `float` and `long double`) and fails its `static_assert` for `lll` and for the other number kind (`double` for the exact operations, `int` for `closestPairApprox`) | Compiler verdict and `static assertion failed` |
| `closestPairRandomized`: every seed equals the exact answer | The default seed, of the header and of the Lite form, on each large shape. Every 2D `verify` case (ordered 2x2 lists, 3x3 subsets, random tied grids) also runs with seeds 0, `~0` and 1, 4 or 8 more (quick, full, stress); typed rounds (28, 700 or 5,600 per `int8_t`, `int16_t`, `int`, `lng`) with one-axis spans at both ends of the type (about 1.3e19 for `lng`), tight clusters, pools of 1 to 3 repeated points, 5x5 lattices, diagonals and wide clouds; large clouds (random, clustered, extreme span with tiny second spread) and the known-answer shapes, including 50,000 copies of one point | O(n^2) oracle; `closestPair`; known answer |
| `closestPairRandomized`: arithmetic width | `--oracle-randomized`: three seeds per Python bigint 2D case, the extreme-span cases included | Python bigint |
| `closestPairSimple` | Every 2D `verify` case (regressions, ordered 2x2 lists, 3x3 subsets and permutations, random grid, sparse, tied and isometry rounds, typed `int8_t`, `int16_t`, `int`, `lng` rounds with spans near `isqrt(2^127 - 1)`); `int`, `int16_t`, `int8_t` extremes; the five large known-minimum shapes (grid, two lines, all-equal, duplicates plus one point) at 500, 50,000 and 250,000 points and four large clouds (random, clustered, extreme span, near the domain limit), within 5 s in the optimized build; the Python bigint protocol (`--oracle-simple`, 509 cases); probe `simple-span-x` | O(n^2) oracle and `closestPair`; known answer; Python bigint |
| `closestPairApprox`: seeds and fallbacks | Every oracle case below with seeds `CustomHash::rnd`, 0, `~0`, the 1, 4 or 8 drawn seeds and one fresh seed per case; fixed fallback cases (duplicates; a pair `1e-12` apart beside a point at `1e20`; spans one below, at and above `2^40` sides; `+-1e308`; pairs `2^978`, `2^979`, `2^980` and `2^980 (1 - 2^-9)` apart; subnormal doubles; a float duplicate; long double points `1e600`, `1e300` and `1e-320` apart); 14, 700 or 5,600 random fallback rounds in seven classes (a duplicate at a random position, a `1e-12` or `1e-6` pair in a cloud, a point at `1e20`, long double multiples of `1e600`, jittered lattices at `2^975`, `2^980`, `2^-1074`, `2^-1030` and `2^-1000`), each also shuffled | Brute force on the same `long double` expression, exact ids, for every seed |
| `closestPairApprox`: grid path at scale | 200,000 doubles (2,000 in quick), multiples of `2^-6` below `2^25`: random, a jittered lattice with a planted pair `1/64` apart, a shuffled line with tied gaps, 200-point clusters; jittered 40-wide lattices of 50,000 points (2,000 in quick) scaled by `2^-1074` in `double` and `2^-1063` in `long double`; each within 5 s per seed in the optimized build; a 1,201-point `__float128` line whose gaps `4 * 2^-60` at 1 lie below the double ulp, with a point `2^-60` from one of them, which a grid computed in `double` answers wrongly | `closestPair` on the integer numerators (exact, since the squares fit the 64-bit significand) and the planted known answer |
| `closestPairApprox` | Fixed `-0` equal to `0`, and a rounding tie that must return `(0, 1)` although the exact minimum is `(2, 3)`; random rounds (24, 1,200 or 8,000 per `float`, `double`, `long double`) of grids, sub-ulp offsets that tie after rounding, values near `+-1e16`, wide exponents, signed zeros, three kinds of collinear line and far clusters; planted shapes of 500, 50,000 and 250,000 points and as many equal points, the latter within 5 s in the optimized build; `__float128`: distinct points that round to one `long double` point (a fixed case and a 2,000-point one), and the random rounds above with a third of the points moved by a relative `2^-100` and a repeat; probe `approx-nan` (the finite assertion) and, in the optimized build, `{-1, -1}` past it for a NaN or infinite x or y | Brute force on the same `long double` expression, exact ids; known answer |
| `minimumPerimeterTriangleApprox` | Fixed cases; all ordered lists over a 2x2 grid (length 5, 7, 8) and over a 3-point line (length 7); all 3x3 subsets, and all 4x4 subsets outside quick; random rounds (16, 800 or 6,000 per seven types) of grids, groups of 2 and 3+ duplicates, collinear sets, thin strips, 1e9 and 1e18 clouds and clusters; 2,000 points in quick and 200,000 otherwise (`lng`, `double`, plus `int`, `float` outside quick): a planted triangle in a jittered lattice, a line, duplicate pairs, all-equal points and one point followed by copies of another, each under a 20 s bound in the optimized build | O(n^3) brute force with the identical summation, exact ids; known answer |
| Preconditions | Thirteen checked-build assertion probes: 2D x span, y span and diagonal; the same three for `closestPairRandomized`; 3D z span and three-axis diagonal; `closestPairNaive` and `closestPairSimple` x span and `closestPair3Naive` diagonal; a NaN coordinate for `closestPairApprox` (`approx-nan`) and `minimumPerimeterTriangleApprox` (`triangle-nan`). The `n <= INT_MAX` assertion is inspected; the huge allocation is not run | Expected assertion failure |
| `ClosestPair`: `<<` and `debugView` | `printing()`: the empty record and one whose distance exceeds 64 bits | Literal expected text |
| Lite forms: all nine | The `lite` pass: `main` runs every phase a second time from the same seed with `lite` set, so `solve`, `naiveSolve`, `simpleSolve`, `randomizedSolve`, `approxSolve`, `triangleSolve` and `triangleNaiveSolve` call the forms on points widened to `PLite<Wide<T>>` and `P3Lite<lll>` and convert each result back; only the white-box grid checks, the assertion probes, the Python protocol, the type-domain compiles and the `NDEBUG` non-finite check stay with the header | The same oracles as the header |
| The Lite point types `PLite` and `P3Lite`: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on every coordinate, `dot`, `cross` and both hooks on `lng` | Hand-computed literals |

## Commands and Results

Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20.

SUP35 conversion (2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 6,576 tokens identical. Access: the helpers stand under `protected:`. Printing: `<<` of `ClosestPair`, with the tester's printing test. Contracts: `## Contracts` above. It also wrote the Lite forms of `005-closestpair_lite.hpp` (Lite Forms above), tested through the same test functions.

Review (2026-12-21): two `@reviewer` passes over the folder's conversion, each on four headers, led to these changes here: the domain lines of `minimumPerimeterTriangleApprox` and of the Lite pair form state that differences and squared distances are 0 or normal; the collinear shortcut of `closest2` carries `// guard` with its item under Internals; and the citation of the `lll` stream `<<` names the template's conversion. The first stress round of the final checks then failed on seed 1: on five points whose perimeters tie exactly, the tester's brute force for `minimumPerimeterTriangleApproxNaive` took side lengths through a rounded `sqrt` and split the tie, while the header, its divide and conquer and both Lite forms agreed on the tied answer through `std::hypot`. The brute force now uses `std::hypot`. The tester also checks under `-DNDEBUG` that `minimumPerimeterTriangleApprox` returns `{-1, -1, -1}` on non-finite points, the guard at line 314 that no test reached, and its limit per compile and run is 1,500 s instead of 720 s: the Lite pass runs the whole suite a second time, and with three other sessions' runs beside it the sanitized build ran 706 s (full) and 717 s (stress).

The final checks, `python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6`, ran after the review's fixes on 2026-12-21 (logs `~/.cache/cp-checks/SUP35-geo2`), and after the tester's fixes its own stages and the coverage run ran again (logs `~/.cache/cp-checks/SUP35-geo3`); every stage passed:

| Stage | Result |
|---|---|
| `005-closestpair full g++` | PASS, 2,120,629 checks optimized and 2,120,293 in each other configuration, 13 assertion probes, 32 type-domain compiles; Python big-integer oracles on 509 cases (2D, through `closestPairNaive` and `closestPairSimple`) and 505 (3D); the Lite forms on the same inputs; `MEMORY peak=2545MB` |
| `005-closestpair full g++-14` | PASS, the same, `MEMORY peak=2453MB` |
| `005-closestpair stress` | PASS, 21,583,017 checks optimized and 21,582,537 in each other configuration, `MEMORY peak=2076MB` |
| `005-closestpair coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| `migration`, `integration` (657 s), `workspace`, `consistency`, `braces` | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers 03-Geometry/005-closestpair.hpp 03-Geometry/007-rotatingcalipers.hpp 03-Geometry/008-coordinate_transform.hpp 03-Geometry/009-triangle.hpp 03-Geometry/011-minkowskisum.hpp 03-Geometry/014-minimumenclosingcircle.hpp 03-Geometry/016-circle_polygon.hpp 03-Geometry/054-fixed_radius_queries.hpp --jobs 6
python3 '96-Local Testing/03-Geometry/005-closestpair_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/03-Geometry/005-closestpair_tester.py' --mode full --seed 1
python3 '96-Local Testing/03-Geometry/005-closestpair_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): the `<<` of `ClosestPair` is a plain `friend`; `closestPairRandomizedLite`: its default seed is drawn from the clock once per process (`rndLite`; user decision 2026-12-23), with a test of the default. In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the stress round passed optimized but exceeded the time limit of 1,500 s under ASan and UBSan, twice, on a loaded machine; without the limit it passed. The tester now runs the header's suite and the Lite forms' in two processes with the same checks and seeds, and a failure planted in either one, in a scratch copy, failed the run. Rerun so (logs `~/.cache/cp-checks/SUP35-land`), it passed in full mode on g++ (`MEMORY peak=2826MB`) and g++-14 (`2739MB`) and in one stress round (`2996MB`; 21,583,025 checks optimized and 21,582,545 in each other configuration, the longest process 384 s), with extraction and the coverage run, whose counts equal the record below.

Coverage run (2026-12-23, header blob `945da59e620b`; `05-testing.md`, Coverage), the stage `005-closestpair coverage` of the run above:

Coverage run (2026-12-23, lite blob `0126cb3672e6`), the same stage, for `005-closestpair_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/005-closestpair_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 289 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 202 lines, 7 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/005-closestpair_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 138 branches, 11 with an outcome never taken; Lite: 84 branches, none with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 26, 151, 161, 170, 191, 242, 251, 300, 309, 313 and 350.
- Lite form: lines 10, 11, 15, 23, 25, 26 and 30 (`PLite`'s and `P3Lite`'s `*`, `/` and `cross`, `P3Lite`'s `+`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

## Benchmarks

`python3 '96-Local Testing/03-Geometry/005-closestpair_benchmark.py'` writes its record (CPU, compiler, flags, seed, one warmup plus five repetitions, medians, dependency hashes, output checksum) to `96-Local Testing/03-Geometry/005-closestpair_benchmark.json`. Sizes are 32, 512, 2,048 and 200,000:

- **2D:** `closestPair`, `closestPairSimple` and `closestPairRandomized` (a fresh seed per repetition) against the preserved legacy recurrence (on its safe domain, distance only) and brute force for `n <= 2048`; `closestPairApprox` on `long double` points against a floating brute force.
- **Floating:** `closestPairApprox` (a fresh seed per repetition) against the grid alone (`closest_detail::incremental`) and the divide and conquer `closest_detail::closest2` it falls back to, at 256, 512, 768, 1,024, 1,536, 2,048, 4,096 and 200,000 points (both sides of the 1,024-point dispatch), on `double` and `long double` points: uniform in `[-10^6, 10^6]^2`, a `447`-column unit grid jittered by `10^-3`, ten clusters of side 10, a horizontal line, and every point given twice.
- **3D:** `closestPair3` against brute force for `n <= 2048`.
- **Triangle:** `minimumPerimeterTriangleApprox` on random, grid and duplicate-pair inputs, against an `O(n^3)` brute force for `n <= 512` and a windowed brute-force check above.

Every timed output is checked. Input generation and checking are excluded; allocation and sorting are included. Peak memory is not measured.

2026-11-28 (GE02 `/finish`; experiment none; 353 measurements, seed 20260927, checksum `295440571884`), Intel Core i9-11900H, GCC 16.2.1, `-O2 -DNDEBUG`, load average 8 from other sessions' runs (the driver held the exclusive reservation, but ungated work still ran, so medians of identical code differ by up to 20%):

| n = 200,000 | median (ms) | compared |
|---|---:|---|
| 2D random | 42.19 | simple 40.01, randomized 34.96, legacy 41.54 |
| 2D grid | 54.60 | simple 70.38, randomized 19.69, legacy 23.20 |
| 2D vertical | 3.64 | simple 16.57, randomized 22.23, legacy 14.85 |
| 2D duplicates | 6.03 | simple 4.99, randomized 7.18, legacy 9.69 |
| 2D random, `closestPairApprox` (`long double`) | 36.99 | — |
| 3D random | 100.49 | — |
| 3D lattice | 143.92 | — |
| 3D plane | 123.16 | — |
| 3D duplicates | 6.49 | — |
| Triangle random | 68.25 | — |
| Triangle grid | 82.12 | — |
| Triangle duplicate pairs | 232.87 | — |

`closestPairApprox`, the grid alone (`closest_detail::incremental`) and the divide and conquer (median ms, `closestPairApprox` / grid / divide and conquer; the grid alone gives up on repeated points):

| Shape | `double`, n = 2,048 | `double`, n = 200,000 | `long double`, n = 2,048 | `long double`, n = 200,000 |
|---|---:|---:|---:|---:|
| Random | 0.188 / 0.187 / 0.366 | 28.12 / 23.29 / 51.01 | 0.230 / 0.214 / 0.362 | 33.61 / 36.54 / 66.95 |
| Jittered grid | 0.284 / 0.276 / 0.305 | 36.23 / 38.98 / 54.48 | 0.329 / 0.322 / 0.315 | 58.69 / 57.56 / 62.73 |
| Clusters | 0.214 / 0.205 / 0.284 | 24.03 / 29.39 / 52.64 | 0.200 / 0.190 / 0.315 | 36.16 / 41.57 / 60.28 |
| Line | 0.178 / 0.175 / 0.193 | 26.12 / 30.83 / 29.28 | 0.185 / 0.177 / 0.222 | 43.23 / 36.86 / 43.35 |
| Duplicates | 0.060 / — / 0.037 | 7.84 / — / 5.85 | 0.085 / — / 0.057 | 11.71 / — / 8.95 |

The random-incremental grid is adopted as `closestPairApprox`'s fast path (follow-up 4, user decision 2026-11-27). At 200,000 points it is 1.5 to 2.2 times faster than the divide and conquer on random, clustered and (in `double`) jittered-grid points, and 1.0 to 1.1 times on the line and the `long double` jittered grid; an earlier run the same day, at load average 0.7, measured 1.26 to 1.75 times on every one of these shapes. At 2,048 points it is up to 1.95 times faster, except on the `long double` jittered grid, 4% slower. The recorded trade-off is repeated points: the grid stops at the first zero distance and the divide and conquer answers, so an input made only of duplicate pairs pays the grid's setup on top, 1.3 to 1.6 times the divide and conquer's time.

Dispatch threshold: below 1,024 points `closestPairApprox` calls the divide and conquer directly. The divide and conquer's time over the grid's, on the four shapes without repeats (random, jittered grid, clusters, line) and their geometric mean:

| n | `double` | mean | `long double` | mean |
|---:|---|---:|---|---:|
| 256 | 0.47, 0.39, 0.47, 0.42 | 0.44 | 0.53, 0.55, 0.61, 0.59 | 0.57 |
| 512 | 0.98, 0.83, 0.83, 0.51 | 0.77 | 0.96, 0.79, 0.80, 0.67 | 0.80 |
| 768 | 1.35, 1.01, 1.12, 0.65 | 1.00 | 1.56, 1.01, 0.99, 0.76 | 1.04 |
| 1,024 | 1.32, 0.99, 1.20, 0.69 | 1.02 | 1.77, 1.02, 1.38, 0.79 | 1.19 |
| 1,536 | 2.01, 1.01, 1.79, 1.06 | 1.40 | 1.61, 1.05, 1.57, 1.33 | 1.37 |
| 2,048 | 1.96, 1.11, 1.39, 1.10 | 1.35 | 1.69, 0.98, 1.65, 1.25 | 1.36 |
| 4,096 | 2.23, 1.00, 1.77, 1.19 | 1.47 | 2.09, 1.11, 1.96, 1.29 | 1.55 |

Both types cross at about 768 points, so one threshold serves both; 1,024 is the first measured size at which both means exceed 1. A scratch probe at the quiet load of the earlier run (GCC 15.3, the minimum over seven passes of 15-repetition medians) placed the crossings at 512 to 768 points for `long double` and 1,024 to 1,536 for `double`, which 1,024 also lies between. The line crosses last, at 1,536 points, where the divide and conquer's sorted strips are cheapest.

At n = 2,048, 2D random takes 0.28 ms against 4.05 ms for brute force, and 3D random 0.57 ms against 7.68 ms. `closestPairRandomized` overtakes `closestPair` between n = 512 (56 µs against 50 µs) and n = 2,048 (0.23 ms against 0.28 ms) on random and grid inputs, and is 1.2 to 2.8 times faster at 200,000; on the vertical line, where the sorted-axis early return applies, the deterministic code is about 6 times faster. Both stay, as the row records (expected `O(n)` beside deterministic `O(n log n)`). `closestPairSimple`, the lighter sweep, is within 5% of `closestPair` on random points and 17% faster on duplicates at 200,000, 1.3 times slower on the grid, where every map window holds several equal-distance points, and 4.6 times slower on the vertical line, where `closestPair` takes its collinear shortcut. The legacy code is faster on equal-distance grids because it neither keeps exact 128-bit distances nor resolves index ties. The 3D lattice and plane are `closestPair3`'s worst observed inputs: every point ties at the minimum distance, so the slab scans do their maximal constant work. The triangle is slowest on duplicate pairs (every point of a spacing-10 grid given twice), where many triangles tie near the minimum perimeter.

## Sources

- The 2D recursion follows the archived divide-and-conquer recurrence (bytes unchanged), reworked as described under Contracts; the folder notes list `OLD/Team Notebook/src/geometry/getnearestpair.cpp` as superseded by GE02. The benchmark times the preserved legacy recurrence.
- `closestPairRandomized` follows Rabin's sampled grid as cp-algorithms presents it, `minimumPerimeterTriangleApprox` the divide-and-conquer extension in the same article, `closestPairApprox` the random-incremental grid of maspypy's `closest_pair` (Khuller–Matias) over the floating divide and conquer, and `closestPairSimple` KACTL's `ClosestPair.h` sweep. The decisions and the alternatives not adopted are in [00-notes.md](00-notes.md#ge02-re-audit-decisions-2026-11-14).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): nearest pair of points, nearest points (OI Wiki: 平面最近点对), closest pair, 三维最近点对, 分治求最近点对.

Search aliases (GE02, grab --find): closest pair randomized, Rabin closest pair, expected linear closest pair, 随机化最近点对, 期望线性最近点对, floating closest pair, minimum perimeter triangle, closest triple, 最小周长三角形, 平面最小周长三角形, brute force closest pair, all pairs closest pair, 暴力最近点对.

## History

- 2026-09-27: original GE02, full suite (seed 20260927, 55,373 checks) passed on g++ 16; `closestPair3` missing.
- 2026-10-07: re-audit, implemented `closestPair3`; 4 findings fixed; full suite, stress and benchmark passed on g++ 16; independent review reproduced every full count and probe and confirmed one package defect (in `006-circle.hpp`).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-07: SUP24 added the search aliases (`grab --find`), then common Chinese names (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; inputs and checks unchanged; library-wide runs passed. `[[maybe_unused]]` added on names only an `assert` uses, no logic changed.
- 2026-11-14: GE02 re-audit (experiment none): implemented `closestPairRandomized`, `closestPairApprox` and `minimumPerimeterTriangleApprox` after the completeness sweep; grid-edge guards and the 3D floor correction removed; 3D line, two-row plane and timed duplicate shapes added; independent review: 5 findings fixed (timed shapes added, an unbounded `ceilSqrt` under `NDEBUG` past a violated precondition, replaced by `cellSide`; the triangle's underflow domain; stale text) plus naming and `static_assert` nits; type-domain compiles added; full on g++ and g++-14, stress, extraction, benchmark and `02-integration.py --sanitizers` passed.
- 2026-11-14: `/finish GE02` (experiment none): added `closestPairNaive`, `closestPair3Naive` and `minimumPerimeterTriangleApproxNaive` (user decision, a Priority exception recorded in `omissions.md`), with two probes; `closestPair3` asserts its own spans through a 3D `fits`; review fixes (the 2D division trap past a violated `fits`, the 64-bit significand and power-of-two clauses of the `cellSide` argument, stale counts, `std::abs`, two missing type-domain compiles); full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: `/package GE02`, Limits recheck (experiment none): the range closest pair item (row 29) moved to Contracts (Ownership); the ordered-set sweep (a lighter form) and the random-incremental grid (a floating fast path) are to be tried (user decision 2026-11-27, filed as a GE02 follow-up); independent review of the documents; no code or test change.
- 2026-11-27: `/package GE02` follow-ups (experiment none): added `closestPairSimple` (KACTL's sweep, a Priority exception, user decision 2026-11-27) and made the random-incremental grid `closestPairApprox`'s fast path from 1,024 points, with the divide and conquer as its fallback; tests for both, the grid driven directly on small cases; full on g++ and g++-14 and stress passed.
- 2026-11-28: `/finish GE02` (experiment none): benchmark rerun with `closestPairSimple` and the grid against the divide and conquer, and the 1,024-point crossover measured; two independent reviews found two wrong answers on `__float128` (cells computed in `double`, and distinct points that round to one `long double` point missed as a repeat), now fixed by converting wider types to `long double` points at entry; unasserted finite preconditions in `closestPairApprox` and `minimumPerimeterTriangleApprox` (now asserted, each returning its no-answer value under `NDEBUG` before any sort); slot indices that wrapped past `2^30` points; complexity bounds that left out the side guard and understated the worst case; the dispatch threshold measured in the benchmark; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-28: tests added: the spans of `2^60` above a zero minimum, the 3D line, two-row plane and timed duplicate shapes.
- 2026-12-21: SUP35 conversion (comments, access, `<<`, Contracts) and Lite forms; two reviews, 3 findings fixed; the stress round's tie split by the brute force's `sqrt` fixed in the tester; final checks passed on g++ and g++-14 with the coverage run.
- 2026-12-23: SUP35, last part: `<<` unconstrained, the Lite form's default seed random; full suite passed on g++ and g++-14, stress passed, with the coverage run.
