# 003-equation_solvers.hpp — Evidence

`003-equation_solvers.hpp` covers two-variable linear Diophantine equations, one-variable linear congruences and nonnegative representations by several coins (同余最短路). It builds on `extendedGcd`, `floorDiv`, `ceilDiv` and `modNorm` from `001-mod_arithmetic.hpp`. Every operation is deterministic. The Diophantine and congruence operations are logarithmic in the coefficient sizes with constant-size results; the representation operations are linear in the smallest coin, with the O(m) residue table as their only allocation. There is no cache.

## Contracts

### DioSolution, solveDioEq

`solveDioEq(a, b, c)` solves `a * x + b * y = c` for every `lng` `a`, `b`, `c`. The returned `DioSolution` has:

- `dimension`: `-1` when there is no solution, `1` for the line `(x, y) + t * (dx, dy)` over every integer `t`, and `2` for all of `Z^2` when `a = b = c = 0`.
- `x`, `y`, `dx`, `dy` and `g`, all signed 128-bit.
- `g = gcd(|a|, |b|)` on every result, including no-solution results; it is 0 only when `a = b = 0`.
- For `b != 0`, the canonical `0 <= x < |b / g|`; for `b = 0`, `y = 0`.

`<<` writes `dimension x y dx dy g` and the `debugView` hook records the six fields by name (`03-cpp.md`, Printing).

Evaluating an arbitrary parameter `t` must fit the caller's chosen arithmetic. Every bounded parameter returned by `solveDioBox` evaluates safely in 128 bits.

Correctness: for nonzero `(a, b)`, Bézout gives `a * u + b * v = g > 0`, so a solution exists exactly when `g` divides `c`, and scaling by `c / g` gives a particular solution. When `b != 0`, reducing `x` modulo `|b / g|` and recomputing `y = (c - a * x) / b` keeps it integral. Two solutions differ by a vector with `(a / g) * dx = -(b / g) * dy`; coprimality makes it a multiple of `(b / g, -a / g)`, so the line holds all solutions and only solutions. With one zero coefficient the same primitive vector covers the free coordinate; with both zero the equation is inconsistent or no constraint. Widths: the extended-gcd coefficients and `c / g` are at most `2^63` in magnitude, so products are at most `2^126`; the canonical `x` lies in `[0, 2^63)`, `c - a * x` fits 128 bits, and `|y| <= 2^63 / |b| + |a| / g <= 2^64` (the `b = 0` case also fits).

### DioBox, solveDioBox

`solveDioBox(a, b, c, xl, xr, yl, yr)` counts and parameterizes the solutions in the half-open box `[xl, xr) * [yl, yr)`, with `lng` endpoints, `xl <= xr` and `yl <= yr` (asserted). The returned `DioBox` has:

- `solution`: the unrestricted `solveDioEq` result.
- `count`: an unsigned 128-bit point count. A zero count means no point lies in the box, even when an unrestricted solution exists; empty boxes return count 0.
- `[l, r)`: the integer parameter range for `dimension == 1`. For `dimension == 2` every point of the box is a solution and `l`, `r` are unused. They are 0 whenever they hold no range: for a zero count and for `dimension == 2`.
- Printing: `<<` writes the six fields of `solution`, then `l r count`, on one line; the `debugView` hook records the four fields by name.

Each coordinate width is at most `2^64 - 1`, so the count fits even for `0 * x + 0 * y = 0` on the largest box, `(2^64 - 1)^2` points. The exclusive endpoints are `lng`, so a box cannot contain `INT64_MAX`; the unbounded result still represents such solutions. When converting a legacy inclusive range, check the upper endpoint before adding one. Enumerating a parameter range costs `O(count)` extra.

To optimize a linear objective `p * x + q * y` over a nonempty line intersection, use its slope in `t`, `p * dx + q * dy`: pick `l` for a nonnegative slope and `r - 1` for a negative one. On the whole plane, pick each box endpoint by the sign of its coefficient.

Correctness: each nonconstant coordinate admits a closed interval of integer parameters, given exactly by ceiling and floor division with endpoints swapped for a negative step; making the upper end exclusive and intersecting the two intervals gives the range. An empty side needs no case of its own, since its range closes to nothing: `ceil(k / d) = floor((k - 1) / d) + 1` for `d > 0`, and with the ends swapped `ceil((k - 1) / d) = floor(k / d) + 1` for `d < 0`. A constant coordinate accepts or rejects the whole line. The plane case counts the Cartesian product directly. Endpoint differences, quotients and range widths fit signed 128 bits, and the unsigned box product fits because each width is at most `2^64 - 1`.

### solveModEq

`solveModEq(a, b, m0)` solves `a * x = b (mod m0)` for any `lng` `a` and `b` and positive `m0` (asserted). It returns `{x, m}` with `0 <= x < m`, all solutions being `x + k * m`, where `m = m0 / gcd(a, m0)` is the least positive period. It returns `{-1, -1}` exactly when there is no solution. `m0 == 1`, or `0 * x = 0`, gives `{0, 1}`. `[0, m0)` holds `m0 / m` solutions, so enumerating them costs that much extra.

Correctness: the congruence is the integer equation `a * x + m0 * y = b`. Dividing by the gcd is necessary and sufficient, and the Bézout coefficient of `a` is the inverse of `a / g` modulo `m0 / g`; reducing `u * (b / g)` gives the least nonnegative representative. A positive modulus guarantees a positive period, so the sentinel cannot collide with a valid answer.

### solveDioMinLinear

`solveDioMinLinear(a, b, c, p, q, xl, xr, yl, yr)` returns `{true, x, y}` for a solution of `a * x + b * y = c` in the half-open box `[xl, xr) * [yl, yr)` minimizing `p * x + q * y`, and `{false, 0, 0}` when the box holds none. Domain: every `lng` input, `xl <= xr` and `yl <= yr` (asserted by `solveDioBox`). Ties return one minimizer: the smallest box parameter on a line, and `(xl or xr - 1, yl or yr - 1)` by the signs of `p`, `q` on the whole plane. To maximize, pass `-p`, `-q` (`p, q > INT64_MIN`). The cp-algorithms "minimum x + y" is `p = q = 1`; to minimize over `x, y >= 0` alone, pass the box `[0, INT64_MAX)` for both.

Correctness: on a line the objective is linear in the parameter with slope `p * dx + q * dy`, so its minimum over the range `[l, r)` of `solveDioBox` is at `l` for a nonnegative slope and `r - 1` for a negative one; on the plane each coordinate is chosen independently. Widths: `|dx|, |dy| <= 2^63`, with `dy = 2^63` only when `a = INT64_MIN`, so `q * dy < 2^126` and the slope stays below `2^127`; the point lies in the box, so it fits `lng`. O(log), as `solveDioBox`.

### residueShortestPath, residueShortestPathDijkstra, frobeniusNumber, countRepresentable, countNonRepresentable

- `residueShortestPath(a)` takes coins `a` (nonempty, every `a_i >= 1`, `min(a) * max(a) <= INT64_MAX`, asserted) and returns `d` of size `m = min(a)`: `d[r]` is the least nonnegative integer combination of the coins congruent to `r` modulo `m`, or `-1` when none exists (`gcd(a) > 1` makes whole classes unreachable). An integer `t >= 0` is representable exactly when `d[t mod m] != -1` and `d[t mod m] <= t`. O(k * m) time, O(m) memory.
- `residueShortestPathDijkstra(a)` takes the same coins with the same assertions and returns the same table, by Dijkstra from residue 0 with a binary heap: O(k * m * log(1 + k * m)) time, O(k * m) memory for the heap.
- `frobeniusNumber(d)` returns the largest nonrepresentable integer, `max(d) - m`: `-1` when every nonnegative integer is representable (`m = 1`), and `INT64_MAX` when some `d[r] = -1` (infinitely many). O(m).
- `countRepresentable(d, x)` returns the number of representable `t` in `[0, x]` as `ulng`, `sum over d[r] <= x of floor((x - d[r]) / m) + 1`; 0 for `x < 0`, exact up to `x = INT64_MAX` (at most `2^63`). O(m).
- `countNonRepresentable(d)` returns the number of nonnegative integers that are not representable, `sum over r of floor(d[r] / m)`, and `INT64_MAX` when some `d[r] = -1` (infinitely many). The count is below `(m - 1) * max(a) < INT64_MAX`, so the sentinel cannot collide. O(m).

The three queries take the table, so one O(k * m) build serves any number of them: `frobeniusNumber(residueShortestPath(a))`.

Correctness: residues modulo `m`, with an edge `r -> (r + a_i) mod m` of weight `a_i`, form a graph whose shortest distances from 0 are `d`: adding `m` keeps the class, so `d[r] + k * m` is representable for every `k >= 0`, and nothing smaller in the class is. The round robin (Böcker and Lipták, COCOON 2005, Theorem 1 and Section 3) adds one coin at a time. With `s = a_i mod m` the edges split into `gcd(m, s)` cycles of length `m / gcd(m, s)`; each cycle is relaxed once around, starting from its minimum, which is final because every path into it along this coin's edges starts at a smaller value. Skipping a cycle with no finite value is correct, and coins with `s = 0` add nothing. Width: every value written is a combination of fewer than `m` coins (the reachable classes before a coin form a subgroup `H`, and a class outside `H` is at most `|H + <s>| / |H| - 1` steps after a class in `H` along its cycle), so values stay at most `(m - 1) * max(a)` and `d[u] + a_i <= m * max(a) <= INT64_MAX`. Frobenius: the largest gap of class `r` is `d[r] - m`. Count: class `r` contributes `d[r], d[r] + m, ..., <= x`. Gaps: class `r` misses `r, r + m, ..., d[r] - m`, which is `floor(d[r] / m)` values; the sum is Selmer's formula `N = (1 / m) * sum(d) - (m - 1) / 2` (Ramírez Alfonsín and Rødseth, eq. (3); the residues add up to `m (m - 1) / 2`).

Dijkstra: each residue is settled once, at its first pop, which carries its least distance, and every edge out of it is relaxed then. A value `du + a_i` stays at most `m * max(a) <= INT64_MAX`, since a shortest path uses fewer than `m` coins. The settled flag also bounds a call past the assertion under `NDEBUG`: with `a = {3, 2^62}` a wrapped `du + a_i` reads as unreached, yet each residue still relaxes its `k` edges once, so at most `k * m + 1` entries are pushed (without the flag, the 2026-11-14 review found it requeued without end), and the residue of `u + a_i` is taken in unsigned arithmetic, so it stays in `[0, m)` when the sum itself overflows (`a = {3, 2^63 - 1}`). It is slower and lighter, 14 lines against the round robin's 18, short of the half-the-lines test of `01-principles.md` (Priority); it stays as a recorded exception (user decision 2026-11-13, `23-Sweep Ledgers/omissions.md`).

### frobeniusNumberSylvester, countNonRepresentableSylvester

Two coins `a, b >= 1` (asserted), in O(log(max(a, b))) for the gcd. When `gcd(a, b) = 1`, `frobeniusNumberSylvester(a, b) = a * b - a - b` and `countNonRepresentableSylvester(a, b) = (a - 1) * (b - 1) / 2` (Sylvester 1882 and 1884; Ramírez Alfonsín and Rødseth, eq. (11)), both as `lll`, exact for every `lng` pair. A coin equal to 1 gives `-1` and `0`; `gcd(a, b) > 1` gives `std::numeric_limits<lll>::max()`. They agree with `frobeniusNumber` and `countNonRepresentable` on `residueShortestPath({a, b})` without its O(min(a)) memory, so they serve coins up to `INT64_MAX`. The two-coin count of representable values below a bound, through `floorSum`, is planned in row 18 as `countRepresentableSylvester` (user decision 2026-11-12): row 03 cannot include `018-floorsum.hpp`, whose batch MA10 depends on MA01.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `inline vector<lng> residueShortestPath(const vector<lng> &a)`: the loop over the cycles of one coin.
  - Guard, `for (lng r = 0; s && r < m / len; ++r)`: time only. A coin divisible by `m` has `s = 0` and `m` cycles of one residue, which relax nothing.
- `inline vector<lng> residueShortestPathDijkstra(const vector<lng> &a)`: the residue an edge leads to.
  - Guard, `lng v = lng((ulng(u) + ulng(b)) % ulng(m));`: under `NDEBUG` a coin past the bound can overflow `u + b`, and the signed remainder would index before `d` and `done`.

### Legacy Mapping

| Removed (prune, 2026-10-12) | Replacement |
|---|---|
| `solveDioEq(a, b, c, x, y, g)` returning `bool` | `auto s = solveDioEq(a, b, c)`: `s.dimension >= 0` for success, `lll` fields `s.x`, `s.y`, `s.g` (`g = 2^63` for `(MIN, 0, 0)`, `y = 2^63` for `(0, -1, MIN)`) |

## Feature-to-Test Map

Entry: [`003-equation_solvers_tester.py`](<../../96-Local Testing/05-Mathematics/003-equation_solvers_tester.py>). Counts given as a / b / c are for quick / full / stress mode.

| Feature | Independent evidence |
|---|---|
| `solveDioEq`, `DioSolution`: solvability, canonical point, primitive direction, `g` | Exhaustive small signed coefficients with point substitution and unsigned `std::gcd`; every boundary coefficient/RHS triple and seeded full-width cases, with explicit `g = 2^63` for `(MIN, 0, 0)` and `y = 2^63` for `(0, -1, MIN)`; the Python built-in modular inverse with arbitrary-precision substitution. `s.g` is checked before the no-solution branch, and the Python oracle expects `g` on no-solution results. |
| Complete parameterization | Every solution in a brute-force `[-8, 9)^2` grid maps to an integral parameter, and every bounded parameter maps back to a solution. |
| `solveDioBox`, `DioBox`: half-open boxes, signs and zeros | Every box with endpoints in `[-2, 3]` against direct enumeration; independently computed Python parameter bounds over arbitrary signed 64-bit ranges. |
| Wide arithmetic and count | Signed minima and maxima with their neighbours, `-1`, zero, impossible-gcd cases, the full-length diagonal `2^64 - 1`, and the exact count `(2^64 - 1)^2`. |
| `solveModEq` | Every residue for signed `a`, `b` through magnitude 40 and moduli through 40: the sentinel, the least representative, the least period and every solution residue; a Python arbitrary-precision inverse oracle. |
| `solveDioMinLinear` | Every `a, b` in `±2` (full `±4`), `c` in `±4` (`±8`), `p, q` in `±2` (`±3`) over eight boxes, empty ones included, against enumeration of the objective's minimum; signed64 `p, q` on fixed lines; `a = b = 0` with `c = 0` and `c != 0`; one zero coefficient; random small boxes with signed64 `p, q` (1,000 / 20,000 / 200,000). Python big-integer oracle: the point solves the equation inside the box and its objective equals the better of the two parameter-range ends (2,344 / 6,944 / 51,944 cases). |
| `<<` and `debugView` of `DioSolution` and `DioBox` | Literal texts in the `printing` group: default records, a line, `g = 2^63`, a box with four points of a line, and the whole plane with count `(2^64 - 1)^2`. |
| `residueShortestPath`, `residueShortestPathDijkstra`, `frobeniusNumber`, `countRepresentable` | Both tables, compared entry by entry, against an independent knapsack DP over all pairs through 12 (full 25), triples through 7 (12), quadruples through 7 in full, named sets, and 200 / 3,000 / 30,000 random sets with duplicates, a coin 1 and `gcd > 1`: every table entry, the Frobenius number (and both sentinels) and prefix counts. Coprime pairs at signed64 scale (100 / 2,000 / 20,000): table entries `j * b mod a`, Sylvester `a * b - a - b`, and exact counts up to `x = INT64_MAX`, including `min * max = INT64_MAX` with gcd 7 and `m = 1`, for both tables. A Python Dijkstra oracle (the oracle binary marks any row where the two tables differ), itself checked against Sylvester and gcd scaling, on 12 boundary sets plus 30 / 250 / 2,500 random sets. 300,001 coins `{2, 600001, 599999, ..., 3}`, whose one odd residue improves 300,000 times, so a heap that relaxed stale entries would do 9 * 10^10 steps (1,001 coins in the checked build, whose debug heap checks itself on every push). |
| `countNonRepresentable` | The same knapsack DP (a shared reachability sieve, self-checked on `{3, 5}`) over the pairs, triples and quadruples above and 200 / 3,000 / 30,000 random sets of 1–6 coins up to 60 (every fifth with gcd 2–4, every seventh with a duplicate, every eleventh with a 1): the number of unreachable values; `INT64_MAX` when gcd > 1; `{0}` (m = 1) gives 0. Identities `count == F + 1 - countRepresentable(d, F)` and `2 * count >= F + 1`; on coprime pairs up to signed 64-bit scale, `(m - 1)(b - 1) / 2`. |
| `frobeniusNumberSylvester`, `countNonRepresentableSylvester` | Every pair in `[1, 60]^2` against the sieve (largest unreachable value or -1, count of unreachable values, the sieve range closed by a run of `min(a, b)` reachable values) and against `frobeniusNumber` and `countNonRepresentable` of `residueShortestPath({a, b})`, sentinels included (lll max beside `INT64_MAX`); 40 / 400 / 4,000 random pairs up to `10^6` against the table route; 1,076 / 5,676 / 50,676 rows against exact Python integers (`a * b - a - b`, `(a - 1) * (b - 1) // 2`, `2^127 - 1` for gcd > 1): edge pairs near `2^31`, `2^32`, `2^62` and `INT64_MAX`, powers of two with odd numbers, consecutive integers and uniform pairs. Probes `sylvester-zero` and `sylvester-negative`, with each coin at fault. |
| Preconditions | Twenty checked-build death probes: zero or negative modulus, with and without a solution; reversed intervals for `solveDioBox` and `solveDioMinLinear`; `residue-empty`, `residue-zero`, `residue-negative`, `residue-overflow` and the same four for `dijkstra`; `sylvester-zero`, `sylvester-zero-second`, `sylvester-negative`, `sylvester-negative-first`. |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 1,784 tokens identical. Printing: `<<` and the `debugView` hook of `DioSolution` and `DioBox`, with the printing test. Other code changes: `solveDioBox` loses its early exit for an empty side and its `initialized` flag, since its bounds start at the `lll` extremes, and `residueShortestPathDijkstra` adds residues in `ulng` (`### Internals`). Contracts: `## Contracts` above.

The old and new versions of every function whose code changed, in `001-mod_arithmetic.hpp` and `003-equation_solvers.hpp` together, agreed on 4,969,434 inputs under UBSan (scratch comparison, 2026-12-22).

Review (2026-12-22): a first `@reviewer` pass over the conversion found no wrong answer on the documented domain and one older case of undefined behavior past a violated precondition: with assertions off, `residueShortestPathDijkstra` indexed out of bounds when `min(a) * max(a)` passed the signed 64-bit range. The residue is now computed in `ulng` and stays in bounds; a scratch run with `-DNDEBUG` under ASan on coins past the bound (`{3, INT64_MAX}` among them) was clean. The other findings changed the flag of `solveDioBox`, the logarithm in the Dijkstra bound and the tests (probes `min-box-x` and `min-box-y`). A second pass, a full audit of the fixed code, found no wrong answer or undefined behavior on the documented domain and changed no header; it added the probes `sylvester-zero-second` and `sylvester-negative-first` and corrected two sentences of the Contracts (the empty box side for a negative step, the settled flag).

The final checks, `07-checks.py` on `001-mod_arithmetic.hpp` and `003-equation_solvers.hpp`, ran on 2026-12-22 on the final headers (logs `~/.cache/cp-checks/SUP35-math1`): 45 of 46 stages passed. The other, the tool tester `20-consistency`, failed on two row counts that differed between two validator runs, as RE05 had found the same day while other sessions rewrote the shared grab index; it passed after the rebase onto `1caaa30` (logs `SUP35-math2`). The stages of the two headers' testers ran again after the audit added its probes (logs `SUP35-math3`); the quick runs of the other testers and `integration` are from the first run, on the same header bytes:

| Stage | Result |
|---|---|
| `003-equation_solvers full g++` | PASS, 3 configurations, each with 7,719,188 C++ checks and Python oracles on 5,729 inverse and box cases, 6,944 min-linear cases, 262 Dijkstra sets and 5,676 Sylvester pairs; 20 assertion probes; `MEMORY peak=955MB` |
| `003-equation_solvers full g++-14` | PASS, the same counts, `MEMORY peak=1035MB` |
| `003-equation_solvers stress` | PASS, 3 configurations, each with 18,853,114 C++ checks and Python oracles on 50,729 inverse and box cases, 51,944 min-linear cases, 2,512 Dijkstra sets and 50,676 Sylvester pairs; `MEMORY peak=1018MB` |
| `003-equation_solvers coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS: 23 operations in 13 extractions on g++ and g++-14, the tester's quick run on the extracted build, and none of 25 names over 88 lines |
| quick runs of the testers that include either header | PASS |
| `integration` | PASS, 220 standalone and aggregate headers; two compiles failed beside the others, one at its 360 s limit and one killed at the 8192 MB cap, and passed when rerun alone |
| `workspace`, `consistency`, `braces`, `migration` | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers 05-Mathematics/001-mod_arithmetic.hpp 05-Mathematics/003-equation_solvers.hpp --jobs 7
python3 '96-Local Testing/07-checks.py' --headers 05-Mathematics/001-mod_arithmetic.hpp 05-Mathematics/003-equation_solvers.hpp --jobs 6 --only '^(00[13]-(mod_arithmetic|equation_solvers) |extraction|workspace|consistency|braces|migration)'
python3 '96-Local Testing/05-Mathematics/003-equation_solvers_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/05-Mathematics/003-equation_solvers_tester.py' --mode full --seed 1
python3 '96-Local Testing/05-Mathematics/003-equation_solvers_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): the `<<` of `DioSolution` and `DioBox` is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=960MB`) and g++-14 (`1006MB`) and in one stress round (`1049MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `b0a938b43964`; `05-testing.md`, Coverage), the stage `003-equation_solvers coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/05-Mathematics/003-equation_solvers_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 100 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/05-Mathematics/003-equation_solvers_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 54 branches, 8 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 43, 63, 82, 84, 103, 105, 143 and 148.

## Benchmarks

The header has no specialized arithmetic or threshold, so no benchmark is needed. Böcker and Lipták (2005) give the round robin Θ(k * m) time and know no other O(k * m) algorithm; Dijkstra with a binary heap (Nijenhuis) costs O(k * m * log(k * m)) and is kept only as the lighter alternative.

## Sources

Inspected on 2026-09-27 and in the MA01 sweep of 2026-11-12 ([00-sources.md](00-sources.md)); implemented independently from the proofs, with no external code copied.

- [cp-algorithms, Linear Diophantine Equation](https://cp-algorithms.com/algebra/linear-diophantine-equation.html): gcd solvability, the solution lattice, interval intersection and linear-objective endpoints (also `solveDioMinLinear`). Its bounded code excludes zero coefficients and uses closed intervals; this header handles zeros and uses half-open ranges.
- [KACTL, `euclid.h`](https://github.com/kth-competitive-programming/kactl/blob/main/content/number-theory/euclid.h): independent comparison of the Bézout and inverse contract.
- [OI Wiki, 线性同余方程](https://oi-wiki.org/math/number-theory/linear-equation/): the least nonnegative solution and the `n / gcd(a, n)` progression. It follows the same e-maxx lineage, so it serves as exposition only.
- [OI Wiki, 同余最短路](https://oi-wiki.org/graph/mod-shortest-path/): the residue graph, Dijkstra on it and the representable count.
- [dansesacrale, round-robin Frobenius](https://dansesacrale.wordpress.com/2010/09/20/frobenius-numbers-round-robin-algorithm/) and [Böcker and Lipták, COCOON 2005](https://www.yumpu.com/en/document/view/37799071/the-money-changing-problem-revisited-universitat-bielefeld) (LNCS 3595, pp. 965–974): the round robin from each cycle's minimum, Θ(k * m) time (Theorem 1).
- [Ramírez Alfonsín and Rødseth](https://imag.umontpellier.fr/~ramirez/Frobenius-Hilbert.pdf), eqs. (2), (3), (11): Selmer's gap count and the two-coin forms; [OI Wiki, 裴蜀定理](https://oi-wiki.org/math/number-theory/bezouts/) and [Wikipedia, Coin problem](https://en.wikipedia.org/wiki/Coin_problem) for Sylvester's formulas.

## Limits and Handoffs

- Integer systems and lattice normal forms belong to `049-integer_linear_algebra.hpp`.
- The 2026-10-07 completeness sweep handed `firstModInRange` (maspypy `first_mod_range_of_linear`) to `018-floorsum.hpp`. The MA01 sweep planned the n-variable Bézout solve in row 49 (`solveDioEqMulti`) and the two-coin bounded count in row 18 (`countRepresentableSylvester`); the left-out items with reasons are in [00-notes.md](00-notes.md). `/finish` added `residueShortestPathDijkstra` (user decision 2026-11-13).
- `residueShortestPath` needs O(min(a)) memory, 8 bytes per residue, so `min(a)` up to about `3 * 10^7` fits a 256 MB limit. `residueShortestPathDijkstra` adds a settled byte per residue and up to `k * min(a) + 1` heap entries of 16 bytes. Two larger coins take the Sylvester forms.
- The previously active header exposed only a particular solution and one modular progression. `solveDioEq` and `solveModEq` keep their names, with the signed-minimum and normalization overflows removed; the reference-output overload maps as in Legacy Mapping. `OLD` material is unchanged.

## Aliases

Search aliases (SUP24, grab --find): 线性同余方程, 同余方程, 一次不定方程, 二元一次不定方程, 丢番图方程, 不定方程, 同余最短路, Frobenius number, coin problem, money changing problem, Sylvester formula, Chicken McNugget theorem, Apéry set, numerical semigroup genus, 硬币问题, 弗罗贝尼乌斯数.

## History

- 2026-09-27: initial MA01 evidence; full mode with seed `20260927` passed on all configurations.
- 2026-10-07: MA01 re-audit baseline, full suite passed on all six headers before any change.
- 2026-10-07: MA01 re-audit fixed 2 findings; after `@reviewer`, full, stress (seed 1) and integration passed.
- 2026-10-12: prune removed the reference-output `solveDioEq` overload (its `g` and `y` overflow inputs now checked on the result overload); full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 moved the builds to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-12: MA01 added `solveDioMinLinear`, `residueShortestPath`, `frobeniusNumber` and `countRepresentable` after a `@researcher` sweep and removed the dead `y *= c / g` in `solveDioEq`; after two `@reviewer` passes, probes `mod-zero-nosolution` and `mod-negative-nosolution`; full on g++ and g++-14, stress (seed 1), extraction and integration passed.
- 2026-11-13: MA01 reopened (user decisions 2026-11-12): added `countNonRepresentable`, `frobeniusNumberSylvester` and `countNonRepresentableSylvester`, with Sylvester and table-route checks against an exact Python oracle and probes `sylvester-zero`, `sylvester-negative`; the two-coin count went to row 18 (planned), since this row cannot include `018-floorsum.hpp`; a focused `@reviewer` pass fixed a contract heading; full on g++ and g++-14, stress (seed 2), extraction and integration passed.
- 2026-11-14: `/finish MA01` (user decision 2026-11-13) added `residueShortestPathDijkstra` as a recorded Priority exception, checked against the knapsack DP, the pair tables and the round robin, with probes `dijkstra-empty`, `dijkstra-zero`, `dijkstra-negative`, `dijkstra-overflow`; the review's fix, a settled flag, bounds it under `NDEBUG` past the overflow assertion, and a stale-heap-entries case was added; Böcker–Lipták fetched (COCOON 2005); full on g++ and g++-14, stress (seed 2), extraction and integration passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) with redundant steps removed; independent review and a full audit, their findings fixed, one of them older undefined behavior of `residueShortestPathDijkstra` past a violated precondition; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: `<<` unconstrained; full suite passed on g++ and g++-14, stress passed, with the coverage run.
