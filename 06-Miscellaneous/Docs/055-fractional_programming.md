# 055-fractional_programming.hpp — Evidence

`055-fractional_programming.hpp` (batch MI34, package MI34) provides Dinkelbach's method over a caller oracle with exact rational termination and two direct applications: exactly-k 0/1 selection (Eppstein–Hirschberg after a few Dinkelbach steps) and the ratio knapsack with a denominator floor. SUP38 (restructure R3, 2026-12-15) moved `linearFractionalProgramming` to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for exactly it. Prerequisites: the C01 template (C01) and the MI01 `CustomHash` seed (MI01). Contest profile; independent implementation, no legacy source.

## Contracts

### dinkelbach

`dinkelbach(oracle, p, q)` maximizes `N / D` over a finite family of feasible sets with `D > 0`. `oracle(p, q)` returns `{N, D}` of a feasible set maximizing `q * N - p * D` (the parametric objective `N - λD` at `λ = p / q`, scaled by `q > 0`). The start needs `q > 0` and `p / q` at most the optimum (any feasible ratio or a lower bound). With `|p|, |q|, |N|, |D| < 2^63` every comparison `q * N - p * D` is exact in `__int128`. The result is the last oracle result, an optimal pair. Minimize by negating the numerators and the returned numerator.

Asserted: `q > 0` on entry, and `D > 0` and `q * N - p * D >= 0` for every oracle result; the first catches a start above the optimum, the later ones a nonmaximizing oracle. The loop also stops at 256 calls, the bound below for `|N|, D < 2^63`, asserting that the last value is zero, so even a nonmaximizing oracle costs at most 256 calls under `NDEBUG`. An oracle result with `D <= 0` ends the loop even under `NDEBUG`.

Correctness: `F(λ) = max (N - λD)` is strictly decreasing because `D > 0`, and `F(λ*) = 0` at the optimum `λ*`. While `λ = p / q <= λ*`, the optimal set gives `q * N* - p * D* >= 0`, so the oracle value is nonnegative. If it is zero, no set exceeds `p / q`, and the returned argmax satisfies `q * n = p * d`, so `n / d = λ*`. Otherwise `n / d > p / q`, and the next `λ = n / d` is a feasible ratio, still at most `λ*`. Ratios strictly increase over a finite family, so the loop ends. All arithmetic is integer; there is no tolerance.

Iterations: let `A >= |N|` and `B >= D` over the feasible sets, and let the calls run at `λ_0, ..., λ_t`, positive before `λ_t` and zero at `λ_t`. With `S_k` the answer at `λ_k`, `λ_{k+1} = N_k / D_k` gives `F(λ_k) = (λ_{k+1} - λ_k) * D_k`, and the optimality of `S_k` at `λ_k` gives `F(λ_k) - F(λ_{k+1}) >= (λ_{k+1} - λ_k) * D_{k+1}`. So `F(λ_{k+1}) / F(λ_k) + D_{k+1} / D_k <= 1`: `D` never increases, and at every step `F` or `D` at least halves. Over `k = 1 .. t - 2`, `D` halves at most `log2(B)` times and `F` at most `log2(F(λ_1) * B)` times, since `F(λ_{t-1}) >= 1 / B` (an integer over `q <= B`) and `F(λ_1) <= A + A * B` (`|λ_1| <= A`). Hence at most `4 + log2(A + 1) + 3 * log2(B)` oracle calls (2 when `A = 0`), about 250 for 62-bit sums: `O(log(A * B + 2) * oracle)` time, `O(1)` extra memory. The tester checks this bound on every run.

### FractionalSelection

`{num, den, items}`: `num = sum a` and `den = sum b` over the chosen items, `items` in increasing index order. `den = 0` (with `num = 0` and no items) is the infeasible sentinel, returned by `ratioKnapsack` when `sum b < W` and by both functions outside their domain under `NDEBUG`. Printing (`03-cpp.md`, Printing): `<<` writes `num den` and the items, all apart by one space (`0 0` for the sentinel); the `debugView` hook records the three fields by name.

### zeroOneFractionalSelect

Exactly `k` of `n` items maximizing `sum a / sum b` (POJ 2976 keeps `n - k'` tests). Domain: `1 <= k <= n`, `b_i > 0`, `sum |a_i| < 2^62`, `sum b_i < 2^62`, all asserted together after one `__int128` pass over the common length. Outside the domain under `NDEBUG` it returns the empty `den = 0` result, because the rounds need consistent sizes and positive `b`. Inside it, every bound, crossing and set ratio has `lng` parts below `2^62`, and every product, key and test value is below `2^125`. `seed` (default `CustomHash::rnd`) draws the pivots: the ratio is optimal for every seed and only the time depends on it (Las Vegas); with several optimal sets, the witness may differ between seeds.

Method. `F(t)`, the maximum over `k`-sets of `sum (a - t * b)`, decreases strictly and is zero exactly at the optimum `t*`. A test at `t = p / q` takes the `need` largest keys `q * a - p * b` among the live items by `std::nth_element`, plus the items already taken: `F(t) > 0` raises `lo` to that set's ratio (above `t` and at most `t*`, a Dinkelbach step), `F(t) < 0` lowers `hi` to `t`, and `F(t) = 0` returns that set. `lo` starts at the average of all items, a lower bound because `F` there is at least the average of `sum (a - t * b)` over all `k`-sets, which is zero; `hi` starts at `+inf`. Up to 8 tests at `lo` come first: plain Dinkelbach, which settles every non-adversarial benchmark input with as many selections as the replaced engine. Then come the rounds of Eppstein and Hirschberg's randomized algorithm (their Figure 1). A pivot `i` is drawn from the live items by `splitMix64(seed++)`, and each live `j` is classified at `t*` against `i` (their Lemma 5): when the crossing of the lines `a_j - t * b_j` and `a_i - t * b_i` lies at or below `lo` or at or above `hi`, the slopes give the side (`X`: at least item `i` at `t*`; `Y`: at most); equal `b` compares `a`; coincident lines form `E`, which holds `i`; the rest, `Z`, is unknown. While `32 * |Z| > |live|`, a test at the median crossing of `Z` settles at least half of `Z`. An optimal set is any `need` largest values at `t*` with ties broken either way (a set holding a `Y` item can swap it for an unused `X` or `E` item without loss), so: if `|X| + |E| >= need`, all of `Y` leaves with all members of `E` but `max(0, need - |X|)`; otherwise, if `|Y| + |E| >= drop = |live| - need`, all of `X` is taken with all members of `E` but `max(0, drop - |Y|)`. The loop ends when `need` is 0 or equals the live count.

Time: their Lemma 6 shows that a round removes at least `49/256` of the live items in expectation (the pivot's rank is uniform and lies at least `|live| / 32` from `1`, `need` and `|live|` with probability `7/8`). A round costs `O(|live|)` plus at most 5 tests, so linear-time selection gives `O(n)` expected. GNU `std::nth_element` (introselect) is linear on average and `O(m * log(m))` worst case, hence the stated `O(n * log(n + 1))` expected; the 8 leading tests stay within it. With `Z` empty a round always removes an item (one of the two cases applies, and `i` lies in `E`), which is guaranteed once fewer than 32 items are live. Memory `O(n)`.

### Lite Forms

`055-fractional_programming_lite.hpp` (`03-cpp.md`, Lite Forms) holds one form, `zeroOneFractionalSelectLite` with its result `FractionalSelectionLite`, since `grab` prints `zeroOneFractionalSelect` with `CustomHash` in more than 88 lines. It is the full function, the 8 leading Dinkelbach tests and the domain check included, with the pivots drawn from `std::mt19937_64 rng(seed)` in place of `CustomHash::splitMix64`; its `seed` defaults to `rndLite`, the clock once per process, as the full function's default changes from run to run; pass a seed for a reproducible run. Its `T` is any integer type of at most 64 bits (`int`, `lng`, ...), deduced from the two vectors; sums and differences are taken in `lng` and `lll`. Domain, results and bounds are those of the full function. `dinkelbach` and `ratioKnapsack` print in at most 88 lines and need no form.

### ratioKnapsack

Maximum `sum a / sum b` over subsets with `sum b >= W` (USACO 2018 Open Gold "Talent Show": weights `b`, talents `a`). Domain: `b_i >= 1` (an `lng`, user decision 2026-10-24, as in `zeroOneFractionalSelect`; the oracle caps every sum at `W`), `1 <= W < INT_MAX` (parameter `need`), `sum |a_i| < 2^62`, `sum b_i < 2^62`, all asserted together; `a` may be negative. Outside the domain under `NDEBUG`, and whenever `sum b < W`, it returns the `den = 0` sentinel. The oracle is a 0/1 knapsack maximizing `t * a - s * b` over capped weights `min(W, c + b_i)`, with state `W` absorbing every sum of at least `W`. The source index `c` runs downward and every move goes to a strictly larger index or keeps `W` at `W` (processed first, from its pre-item value), so each item is used at most once. `from[i][c]` records the source state when item `i` improved state `c`; walking back from `W` reconstructs the argmax set. Partial sums stay below `2^126` in absolute value, above the `-2^126` sentinel. The start is the set of all items. Cost `O(n * (W + 1))` time per iteration and `O(n * (W + 1))` ints for the parent table.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `pair<lng, lng> dinkelbach(F oracle, lng p, lng q)`: the end of the iteration.
  - Guard, `if (d <= 0 || v <= 0 || calls >= 256) { return {n, d}; }`: with assertions off, an oracle that breaks its contract would otherwise loop forever; on the domain `v == 0` alone ends the loop.
- `zeroOneFractionalSelect`: the two loops keep `lo <= t* < hi`, `t*` the optimum. `cls[j]` compares item `j` with the pivot `i` at `t*`: 1 for at least, -1 for at most, 2 for coincident lines, 0 for not yet known. When at least `need` items are at least the pivot, the items below it and the spare coincident ones are dropped; otherwise, when at least `live - need` items are at most it, the items above it and the spare coincident ones are taken.
- `inline FractionalSelection zeroOneFractionalSelect(const vector<lng> &a, const vector<lng> &b, int k, ulng seed = CustomHash::rnd)`: the domain and the leading tests.
  - Guard, `int n = int(min(a.size(), b.size()));`: the domain check reads both vectors before it can reject unequal sizes; the shorter one keeps it in bounds.
  - Guard, `int need = ok ? k : 0;`: with assertions off, no item is asked for outside the domain, so no index leaves the vectors and the result is `den = 0`.
  - Guard, `for (int step = 0; step < 8 && 0 < need && need < n; ++step) { test(lo); }`: time only (zeroOneFractionalSelect, Method; the counts tried stand under Benchmarks). The rounds after it find the optimum alone.
- `FractionalSelectionLite zeroOneFractionalSelectLite(const vector<T> &a, const vector<T> &b, int k, ulng seed = rndLite)`: the same three lines.
  - Guard, `int n = int(min(a.size(), b.size()));`: as in the full function.
  - Guard, `int need = ok ? k : 0;`: as in the full function.
  - Guard, `for (int step = 0; step < 8 && 0 < need && need < n; ++step) { test(lo); }`: as in the full function.
- `inline FractionalSelection ratioKnapsack(const vector<lng> &a, const vector<lng> &b, int need)`: the domain.
  - Guard, `int n = int(min(a.size(), b.size()));`: as in `zeroOneFractionalSelect`.
  - Guard, `if (!ok || q < need) { return {0, 0, {}}; }`: `!ok` acts only with assertions off, where a nonpositive `need` or weight would index outside `dp`; `q < need` is the answer without a feasible set.

### Legacy Mapping

| Removed (user decision 2026-10-23) | Replacement |
|---|---|
| `fractionalBinarySearch` | Mathematics `binSearchRealBracket` over `oracle(t) >= 0` for real bisection; Mathematics `20` `fractionBinarySearch` for exact rational search without a witness |

### Scope

- Graph ratio problems belong to Graphs and call `dinkelbach` with a graph oracle ([00-notes.md](00-notes.md), Ownership Boundaries): the optimum-ratio cycle is row `56`'s planned `minimumRatioCycle`, and the minimum-ratio spanning tree is planned in GR14/GR16/GR23's note (user decision 2026-10-24).
- Not adopted in the 2026-10-23 sweep: [00-notes.md](00-notes.md), MI18 and MI34 Package Record.

## Feature-to-Test Map

| Public feature | Independent coverage |
|---|---|
| `dinkelbach` | Random families of 1–40 `(N, D)` pairs with a brute-force argmax oracle, started from the worst, best and a random member and from the infeasible lower bound `-INT64_MAX / 1`; families with `abs(N)` and `D` within 1 of `INT64_MAX`, or `D <= 3`, reach the `2^63` operand bound. The result must equal the family maximum by exact cross-multiplication and be a family member, within `4 + log2(A + 1) + 3 * log2(B)` oracle calls. Minimization by negated numerators. It is also the engine of `ratioKnapsack`. |
| `zeroOneFractionalSelect`, `FractionalSelection` | Two seeds per case outside the exhaustive section. Every size-`k` subset with exact ratio comparison: exhaustive `a ∈ {-2,0,1,3}`, `b ∈ {1,2,3}`, `n <= 3/4/5` (quick/full/stress), every `k`; seeded `n <= 12` with values to `1e12`, ties, zeros, negatives, values near `2^62`, the two POJ 2976 sample cases, both sums at exactly `2^62 - 1`. Those finish within the Dinkelbach tests, so the Eppstein–Hirschberg rounds run on tangent families (tangents to `(T - t)^2` at distances `2^(j+1)`, on which Dinkelbach halves the gap once per test): `n <= 14` against every subset for every `k`, with fillers, noise, always-chosen items and lowered copies; up to 98 and 1204 items with lowered copies (equal `b`), noise reusing tangent weights, always-chosen items and shifts to negative values, by the certificate below and equal ratios from both seeds; 150/9000/45000 rounds. Large `n = 2000/200000/1000000` over random, duplicate (5 values, `b <= 3`), concurrent (`a = 7b - 5`) and tangent families, `k ∈ {n/3, 1, n - 1}`, by the zero-optimum certificate (the `k` largest keys `a * den - num * b` sum to zero) and witness sums. |
| `ratioKnapsack` | Every subset with `sum b >= W`: exhaustive as above with every `W <= 3n + 1`, including infeasible `W` (`den = 0`); seeded rounds, some with weights within 2 of `INT_MAX` and some up to `2^40` above it; hand fixtures with sums at exactly `2^62 - 1` and with weights from `INT_MAX - 1` to `2^61 - 1` against `W` from 2 to 1000; the Talent Show sample (`32 / 30`, items `{0, 1}`). Large `n = 60/250`, `W = 300/1000` with an independent forward capped-knapsack certificate `dp[W] = 0`. |
| `zeroOneFractionalSelectLite`, `FractionalSelectionLite` | Every case of `zeroOneFractionalSelect` above, through the same check functions and with the same seeds, and on `vector<int>` where every value fits, `INT_MIN` and `INT_MAX` included; 6 probes of the same preconditions |
| `<<` and `debugView` of `FractionalSelection`, `debugView` of `FractionalSelectionLite` | Literal texts of an empty and an ordinary value |
| Witnesses | Indices in range and strictly increasing, sums equal to `num` and `den`, exactly `k` items (selection) and `den >= W` (knapsack). |
| Preconditions | 16 probes of the full functions: start and oracle denominators, a start above the optimum, a rising nonmaximizing oracle (the 256-call cap), both sum bounds of each application, `k = 0`, `k > n`, size mismatches, a nonpositive `b`, `W = 0`, `W = INT_MAX`. |

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 2,002 tokens identical. Printing: `<<` and the hook of `FractionalSelection`, with the printing test. Other code changes: none. Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found no wrong answer on a valid input and one endless loop past a violated precondition (`randDouble` of [001-random.md](001-random.md)); its nine findings are fixed. In this row: three contract lines, the reasons of five guards and the literal cases run on the Lite form too.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: the Lite form took a fixed number type and now deduces it as `T`, as `03-cpp.md` (Lite Forms) asks; a false item on `NDEBUG` is gone, and facts of the contract moved from Limits to Scope.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin06`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `055-fractional_programming full g++` | PASS, 3 configurations, each with 397,367 cases and 8,639,760 checks at most; 22 assertion probes; `MEMORY peak=1029MB` |
| `055-fractional_programming full g++-14` | PASS, 3 configurations, each with 397,367 cases and 8,639,760 checks at most; 22 assertion probes; `MEMORY peak=1047MB` |
| `055-fractional_programming stress` | PASS, 3 configurations, each with 5,726,839 cases and 79,878,804 checks at most; 22 assertion probes; `MEMORY peak=759MB` |
| `055-fractional_programming coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 5 names measured, 1 over 88 lines, with its Lite form |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

SUP35, last part (2026-12-23): `zeroOneFractionalSelectLite`: its default seed is drawn from the clock once per process (`rndLite`; user decision 2026-12-23). In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=1059MB`) and g++-14 (`1063MB`) and in one stress round (`674MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `f75d5ec89798`; `05-testing.md`, Coverage), the stage `055-fractional_programming coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/06-Miscellaneous/055-fractional_programming_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 99 lines with a counter in 2 builds, 2 never executed; no function body without a counter; Lite: 63 lines, 1 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/06-Miscellaneous/055-fractional_programming_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 68 branches, 19 with an outcome never taken; Lite: 46 branches, 8 with an outcome never taken
```

Coverage run (2026-12-23, lite blob `7e8f6626ee25`), the same stage, for `055-fractional_programming_lite.hpp`.

- Lines never executed: `assert(ok);`, 41 and 102 of the header and 27 of the Lite form, whose text gcov counts on the failure path alone.
- Branch outcomes never taken: header, the failure paths of the assertions on lines 9, 41 and 102, the terms of `ok` on lines 39, 40, 100 and 101, and the guards of Internals on lines 14, 42 and 103; Lite form, the same on lines 25 to 28. Each needs an input outside the domain, or an oracle that breaks its contract, with assertions off.

Earlier runs:

Intel Core i9-11900H, Linux x86-64, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), GNU++20, CPython 3.14; builds optimized (`-O2 -DNDEBUG`), checked (`-O0 -g -D_GLIBCXX_DEBUG`) and ASan-UBSan from [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>); memory peaks include the compiler. The 2026-11-10 library-wide runs (SUP25) used seed 42, beside the other suites, with the build cache emptied before each cold run; the times are this tester's.

| Date | Command | Result |
|---|---|---|
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | PASS; preflight quick peak 790 MB; optimized 0.1 s compile + 5.2 s run, checked 16.6 s + 33.9 s, ASan-UBSan 18.8 s + 28.6 s; peak 996 MB |
| 2026-11-10 (SUP25) | `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` | PASS; preflight quick peak 848 MB; optimized 0.4 s + 7.2 s, checked 32.6 s + 82.0 s, ASan-UBSan 33.4 s + 50.7 s; peak 1019 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode quick` | PASS; optimized 27.3 s compile + 0.2 s run, checked 23.7 s + 3.9 s; peak 790 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS; preflight quick peak 794 MB; optimized 0.1 s + 15.0 s, checked 7.7 s + 15.1 s, ASan-UBSan 7.7 s + 13.3 s; peak 779 MB |
| 2026-10-24 | `python3 '96-Local Testing/06-Miscellaneous/055-fractional_programming_tester.py' --mode quick --seed 1` | PASS, 2 configurations, 16 probes, peak 431 MB |
| 2026-10-24 | `... --mode full --seed 1` | PASS, 3 configurations, 397,364 cases and 5.06 million checks per configuration, peak 786 MB |
| 2026-10-24 | `CXX=g++-14 ... --mode full --seed 2` | PASS, 3 configurations, peak 792 MB |
| 2026-10-24 | `... --mode stress --seed 3` | PASS, 3 configurations, 5,726,836 cases and 52.5 million checks per configuration (the debug-container and ASan builds run stress as full), peak 769 MB |
| 2026-10-24 | `... --mode full --seed 4 --configuration ASan-UBSan` | PASS, 1 configuration, peak 763 MB; ASan stress alone took 86 s of the runner's former 180 s per-binary limit |
| 2026-10-24 | `python3 '96-Local Testing/02-integration.py'` | PASS, 174 standalone and aggregate headers, multi-TU, workspace, peak 704 MB |
| 2026-10-24 | `python3 '96-Local Testing/03-consistency.py'` | No errors |
| 2026-10-24 | `python3 '96-Local Testing/06-Miscellaneous/055-fractional_programming_benchmark.py'` | PASS, 90 workload/method rows, peak 335 MB (Benchmarks) |

The most oracle calls any `dinkelbach` run needed in these tests was 7.

Machine code (2026-12-25, header blob `8dadee647d78`, base blob `f75d5ec89798`): identical against ed5217f1f54a, 3 builds, 847 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `a5c44bfe56bb`, base blob `7e8f6626ee25`): identical against ed5217f1f54a, 3 builds, 847 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

The [benchmark driver](<../../96-Local Testing/06-Miscellaneous/055-fractional_programming_benchmark.py>) writes the git-ignored `055-fractional_programming_benchmark.json`. Run 2026-10-24: GCC 16.2.1, GNU++20, `-O2 -DNDEBUG`, i9-11900H, one warmup and 5 timed repetitions in alternating order, peak 335 MB. It compares `zeroOneFractionalSelect` with the engine it replaced (Dinkelbach from the first `k` items over an `std::nth_element` oracle with index tie-breaks, kept in the driver) on 45 workloads: `n ∈ {10^3, 10^5, 10^6}`, `k ∈ {1, n/2, n - 1}` and five families (random: `a < 10^6`, `b <= 1000`; wide: `|a| < 2^40`, `b <= 2^20`; duplicates: `a <= 4`, `b <= 3`; concurrent: `a = 7b - 5`; tangent: 28 tangents `b = 2^(j+2)`, `a = b * (2^30 - 2^j)` after `n - 28` fillers `(0, 2^30)`). Every result has `k` sorted distinct items with matching sums and the same ratio from both engines and every seed; the first per workload also passes the zero-optimum certificate.

Medians at `n = 10^6`, ms, this function / replaced engine (its oracle calls):

| Family | `k = 1` | `k = n/2` | `k = n - 1` |
|---|---|---|---|
| random | 33.1 / 21.9 (2) | 118.1 / 107.8 (5) | 71.3 / 87.6 (2) |
| wide | 43.3 / 29.3 (3) | 124.6 / 109.5 (5) | 91.9 / 85.0 (2) |
| duplicates | 30.0 / 32.2 (2) | 71.4 / 55.5 (2) | 88.6 / 91.8 (2) |
| concurrent | 31.8 / 24.0 (2) | 71.0 / 62.7 (2) | 84.0 / 77.7 (2) |
| tangent | 45.1 / 94.8 (29) | 21.6 / 88.5 (2) | 26.8 / 116.1 (2) |

Over all three sizes the time ratio is 0.54–1.79 on the four non-adversarial families, where both run the same number of selections (an instrumented count matched the replaced engine's 2–5 calls), and 0.22–0.53 on the tangent family. For tangent `k = 1`, Dinkelbach needs 29 calls and this function 11 tests and 4 rounds; for the other `k`, the replaced engine's index tie-break slows its selections over the identical fillers. The number of leading Dinkelbach tests was tuned the same day over 0, 4, 6, 8, 10 and 16: with 0 (plain Eppstein–Hirschberg) the non-adversarial families took 0.7–4.3 times the replaced engine; with 4 the 5-call workloads fell into the rounds (up to 3.3 times); 16 lost ground on tangent `k = 1` (up to 0.85); 6, 8 and 10 were within noise of each other.

## Sources

Fetched 2026-10-23 by `@researcher` ([00-sources.md](00-sources.md), MI34 sweep); the implementation is written independently from the mathematics.

- [OI Wiki 分数规划](https://oi-wiki.org/misc/frac-programming/): Dinkelbach iteration, the binary-search alternative, exactly-k selection and the 0/1 ratio knapsack.
- [USACO 2018 Open Gold "Talent Show" solution](https://usaco.org/current/data/sol_talent_gold_open18.html): binary search over the ratio with the capped knapsack; this header runs Dinkelbach over the same oracle. The sample answer 1066 is checked as `floor(1000 * 32 / 30)`.
- D. Eppstein and D. S. Hirschberg, "Choosing subsets with maximum weighted average", J. Algorithms 24 (1997), [PDF](https://ics.uci.edu/~eppstein/pubs/EppHir-Algs-97.pdf), pages 1–12 read 2026-10-24: testing `F` in linear time (Lemma 1), classification by crossings (Lemmas 4–5), the randomized algorithm (Figure 1) and its expected linear time (Lemma 6). `zeroOneFractionalSelect` implements it (user decision 2026-10-24), adding the leading Dinkelbach tests and the Dinkelbach update of `lo` measured under Benchmarks.
- POJ 2976 "Dropping tests": the statement was not read (poj.org unreachable). The two sample cases are hand-computed fixtures (`5 / 6` for 83, `16 / 16` for 100), not judge evidence.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 分数规划, 01分数规划, 最优比率, 最优比率背包.

## History

- 2026-10-23: MI34 implemented, independent review (unbounded loop under `NDEBUG`, the iteration bound, complexity symbols, a probe; 3 findings fixed), verified.
- 2026-10-24: `/finish` audit over five review rounds: `zeroOneFractionalSelect` rebuilt on Eppstein–Hirschberg after 8 Dinkelbach tests (user decision 2026-10-24) with tangent families and a benchmark; `dinkelbach` 256-call cap, `ratioKnapsack` `lng` weights (user decision), the `NDEBUG` domain gate, 5 probes, brute force to `n = 14`, ASan stress run as full; full passed on g++ and g++-14.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases (OI Wiki page titles and common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 moved builds to the shared runner `_00_contest_runner.py` with warnings `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) and the Lite form; independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: the Lite form's default seed random; full suite passed on g++ and g++-14, stress passed, with the coverage run.
