# 001-random.hpp — Evidence

`001-random.hpp` (batch MI01, package MI01) provides `Random`: an MT19937-64 engine with explicit or clock seeds, a URBG interface, unbiased inclusive integer draws over the full 64-bit domains, `randDouble` on `[0,1)` and `[l,r)`, Fisher–Yates `shuffle`, and the global `rng`. Advanced random sampling belongs to MI05 (`18`). Dependency: C01/C15 (template).

## Contracts

### Random

- Engine: public `std::mt19937_64 rng`. `Random()` seeds from `steady_clock` ticks, which varies but guarantees neither entropy nor uniqueness. `Random(ulng)` accepts every 64-bit seed; record an explicit seed to replay, and reseed by assignment, `g = Random(x)`. Copy and move preserve the engine state. Callers synchronize shared objects.
- URBG: `result_type = ulng`, `min() = 0`, `max() = 2^64 - 1`, and `operator()()` returns the next engine word, so `Random` satisfies `std::uniform_random_bit_generator` and works with `std::shuffle`, `std::sample` and `<random>` distributions. How those standard algorithms consume words is implementation-defined; only the library's own methods replay across standard libraries.
- `randLng(l, r)`, `randUlng(l, r)`: inclusive bounds over the whole representable domain, singleton and full-width intervals included; precondition `l <= r` (asserted). The protected helper `randBelow(n)` behind them and `shuffle` needs `n > 0` (asserted) and returns a value in `[0, n)`.
- `randDouble()`: `(word >> 11) * 2^-53`, uniform over the 2^53 multiples of 2^-53 in `[0, 1)`; one word per call.
- `randDouble(l, r)`: finite `l < r` with finite `r - l` (asserted; with assertions off any other interval returns `l`). It returns `l + (r - l) * u` with `u` from `randDouble()` and redraws while the rounded value reaches `r`, so the result lies in `[l, r)`. The result is the rounded affine image of the 2^-53 grid, not exactly uniform over the doubles of the interval. Expected draws are below two when the interval spans at least two doubles; the one-ulp interval `[l, nextafter(l))` always returns `l` after an expected two draws. Bit-exact replay assumes the compiler does not contract `l + (r - l) * u` into an FMA (true for the tested x86-64 `-O2` builds without `-march`); the `[l, r)` guarantee holds either way.
- `shuffle(first, last)`: a valid mutable random-access range, not reversed (asserted); proxy and move-only elements are allowed. Fisher–Yates with `randBelow`, expected O(n) time, O(1) workspace; sizes zero and one consume no words.
- `inline Random rng`: the legacy global convenience object, one instance across translation units.
- Printing (`03-cpp.md`, Printing): `os << g` writes the engine's state in the standard library's text, its 312 words and the position in them, apart by one space, so `is >> g.rng` restores it; the `debugView` hook records `rng`. Both are O(1) (313 numbers).
- Failure model: bounded draws are Las Vegas (a rejection loop with no finite worst case under the ideal-word model); MT19937-64 is not cryptographic.

Correctness: Lemire's mapping sets `M = 2^64`, `t = M mod n`, `p = x * n`, accepts when `p mod M >= t` and returns `floor(p / M)`. Every output in `[0, n)` has exactly `floor(M / n)` accepted preimages, so acceptance adds no bias to uniform independent words; at least half the words are accepted, so the expected cost is below two draws. Unsigned subtraction computes the width modulo 2^64, width zero denoting the full domain; signed offsets are added in `lll` and converted once the result fits. `randDouble()` uses the top 53 bits: each grid point has exactly 2^11 preimages and the product with 2^-53 is exact. For `randDouble(l, r)`, `u >= 0` and monotone rounding give `>= l`, the explicit test gives `< r`, and a redraw needs `u` within a few ulps of one unless the interval spans a single double. Fisher–Yates choice sequences are in bijection with the `n!` permutations.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `double randDouble(double l, double r)`: the domain.
  - Guard, `if (!(l < r && std::isfinite(r - l))) { return l; }`: with assertions off, an interval that is empty, reversed or of infinite width would redraw forever.
- `ulng randBelow(ulng n)`: Lemire's rejection.
  - Guard, `if (ulng(p) < n) {`: time only. The threshold `t = 2^64 mod n` is below `n`, so a low word of at least `n` is accepted without the division that computes `t`; without the test every draw divides.

### Legacy Mapping

| Removed (prune, 2026-10-12) | Replacement |
|---|---|
| `seed(x)` | `g = Random(x)` |
| `randInt(l, r)` | `int(randLng(l, r))`, the same value from the same words |

### Scope

- Randomness is noncryptographic (MT19937-64). `randDouble(l, r)` replays bit-exactly only without FMA contraction.
- Advanced random sampling belongs to `18`; `randomPermutation(n)` is `iota` plus `shuffle` ([00-notes.md](00-notes.md)).
- No benchmark: there is no reduction backend or tuned threshold.

## Feature-to-Test Map

| Feature | Verification |
|---|---|
| MT engine, explicit and default seeds, reseed by assignment, copy/move, global `rng` | MT19937-64 10000th-word fixture, replay and state comparisons, assignment reseed against a fresh `std::mt19937_64`, default-constructor smoke, global identity across translation units |
| URBG interface | `static_assert(std::uniform_random_bit_generator<Random>)`, `min`/`max` values, `operator()` equals the engine sequence, `std::shuffle` and `std::uniform_int_distribution` accept `Random` |
| Bounded draws, full signed and unsigned width | Arbitrary-precision Python mapping on the raw engine words; minimum, maximum, singleton and full-width intervals, powers of two and their neighbours, and the former `randInt` intervals `[-2^31, 2^31)`, `[-7, 9]`, `[0, 0]` through `randLng`; the full run exercises 22,335 rejected words |
| `randDouble` (both overloads) | Exact Python oracle replaying raw words: `(w >> 11) * 2^-53` and the affine map with its rejection loop over `[0,1)`, `[-2.5,7.5)`, one-ulp `[1, nextafter(1))`, `[-8e307, 8e307)`, subnormal-scale `[1e-300, 3e-300)`, `[-5, -4.999)`, `[0, 5e-324)`; the full run has 200 cases with 15,054 redraws; C++ range and fixed-seed mean regression checks |
| `<<` and `debugView` of `Random` | The text of seeds 0, 5489 and the test seed against an independent `std::mt19937_64` of the same seed, 313 numbers, the literal first words of seeds 0 and 5489, and the state read back through the engine's `>>` |
| Rejection uniformity argument | Exhaustive reduced words of 1–10 bits for every nonzero width |
| Fisher–Yates | Exact Python shuffle oracle, exhaustive abstract choices through n = 7, empty, singleton, duplicate, deque, proxy and move-only cases, replay |
| Invalid `Random` preconditions | Six checked assertion probes: zero bound, reversed `lng` and `ulng` intervals, reversed shuffle range, empty and infinite-width `randDouble` intervals; in the `NDEBUG` builds the empty, reversed, infinite-width and infinite `randDouble` intervals return `l` |
| Header and linkage | Each tester includes only its header; an optimized two-TU test in both link orders checks early hash values, the shared seed address and the global `Random` address. Package integration owns the aggregates. |

Modes: quick runs the optimized and checked builds with 5,000 random draws and reduced words through 8 bits. Full adds ASan/UBSan, 100,000 C++ draws, 725 exact `Random` oracle cases and 200 `randDouble` cases per configuration, and reduced words through 10 bits. Stress raises the C++ workloads to 1,000,000 draws. Fixed-seed frequency checks are regressions, not uniformity proofs.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 427 tokens identical. Printing: `<<` and the hook of `Random`, with the printing test. Other code changes: `randDouble(l, r)` returns `l` past its assertion instead of looping forever (Internals); `randBelow` is a helper under `protected:`. Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found no wrong answer on a valid input and one endless loop past a violated precondition (`randDouble` of [001-random.md](001-random.md)); its nine findings are fixed. In this row: the loop of `randDouble`, and the reason of the `randBelow` guard.

The final checks, `07-checks.py` on the folder's six converted headers, ran on 2026-12-22 on the final files (logs `~/.cache/cp-checks/SUP35-misc2`, the shared stages `SUP35-misc3`):

| Stage | Result |
|---|---|
| `001-random full g++` | PASS, 3 configurations, each with 725 exact `Random` oracle cases (22,618 rejected words) and 200 `randDouble` cases (15,004 redraws); 6 assertion probes; `MEMORY peak=872MB` |
| `001-random full g++-14` | PASS, the same counts, `MEMORY peak=907MB` |
| `001-random stress` | PASS, 3 configurations, each with 3,045 `Random` cases (95,721 rejected words) and 840 `randDouble` cases (63,222 redraws); `MEMORY peak=579MB` |
| `001-random coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 11 names measured, none over 88 lines |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-22, header blob `2a9359b68f4b`; `05-testing.md`, Coverage), the stage `001-random coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/06-Miscellaneous/001-random_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 34 lines with a counter in 2 builds, 2 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/06-Miscellaneous/001-random_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 13 branches, 5 with an outcome never taken
```

- Lines never executed: 11 and 12, `min()` and `max()`, evaluated only at compile time by the standard library's generator checks.
- Branch outcomes never taken: the failure paths of the assertions on lines 17, 22, 29, 40 and 51. The guard on line 30 runs only past the assertion above it with assertions off.

Earlier runs:

Conditions: Intel Core i9-11900H, Linux x86-64, GNU++20, CPython 3.14.7, GCC 16.2.1 (`g++`) and GCC 14.4.1 (`CXX=g++-14`); optimized, checked and ASan/UBSan builds made by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>). The 2026-11-10 library-wide runs used seed 42, ran beside the other suites and emptied the build cache before each cold run; their times are this tester's.

| Date | Command | Result |
|---|---|---|
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode full` | PASS; quick preflight peak 748 MB; optimized 0.3 s compile + 1.7 s run, checked 11.9 s + 1.4 s, ASan-UBSan 12.9 s + 2.5 s; peak 871 MB |
| 2026-11-10 (SUP25) | `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` | PASS; quick preflight peak 790 MB; optimized 0.2 s + 1.9 s, checked 19.4 s + 3.3 s, ASan-UBSan 19.0 s + 4.3 s; peak 938 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode quick` | PASS; optimized 20.8 s + 0.4 s, checked 18.9 s + 0.6 s; peak 738 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS; quick preflight peak 746 MB; optimized 0.1 s + 1.2 s, checked 5.2 s + 1.3 s, ASan-UBSan 5.2 s + 4.1 s; peak 503 MB |
| 2026-10-30 (SUP18) | `python3 '96-Local Testing/06-Miscellaneous/001-random_tester.py' --mode full --seed 20260927`, on `g++` and `g++-14` | passed (counts not recorded) |
| 2026-10-12 (MI01 prune) | the same command on `g++` | PASS, 3 configurations, 725 exact `Random` oracle cases (22,335 rejected words), 200 `randDouble` cases (15,054 redraws), 6 assertion probes, `MEMORY peak=429MB` |
| 2026-10-12 (MI01 prune) | the same command with `CXX=g++-14` | PASS, the same counts, `MEMORY peak=446MB` |
| 2026-10-12 (MI01 prune) | the other MI01 suites, the call-site suites (`007-ordered_set`, `008-sequence_algorithms`, `012-enumeration`), `02-integration.py` and `03-consistency.py` | PASS (2026-10-12) |

Machine code (2026-12-25, header blob `baf41509e363`, base blob `2a9359b68f4b`): identical against ed5217f1f54a, 3 builds, 374 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

- Daniel Lemire, [*Fast Random Integer Generation in an Interval*, arXiv:1805.10941v4](https://arxiv.org/html/1805.10941v4): Algorithm 5, Lemma 4.1 and the Fisher–Yates description (read 2026-09-27).
- [cppreference `std::mersenne_twister_engine`](https://en.cppreference.com/w/cpp/numeric/random/mersenne_twister_engine.html): `mt19937_64` parameters and the 10000th-value fixture (2026-09-27).
- Completeness sweep 2026-10-07 (`@researcher`): [Nyaan rng](https://nyaannyaan.github.io/library/misc/rng.hpp), [maspypy random_real](https://raw.githubusercontent.com/maspypy/library/main/random/random_real.hpp) and [base](https://raw.githubusercontent.com/maspypy/library/main/random/base.hpp), [hitonanode rand_nondeterministic](https://hitonanode.github.io/cplib-cpp/random/rand_nondeterministic.hpp), [OI Wiki random](https://oi-wiki.org/misc/random/), [KACTL HashMap.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/HashMap.h). They motivated the URBG interface, the `[l, r)` real overload (Nyaan's `rng() * 2^-64` can round up to 1.0, which the 53-bit form avoids) and the `gp_hash_table` alias.
- `OLD/algorithms.cpp` lines 856–870, read in full for legacy accounting: every legacy feature maps to an active operation (`randInt` through the Legacy Mapping above).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 随机函数, 随机数, 随机数生成, 随机打乱, 洗牌算法, 梅森旋转, 乱数.

## History

- 2026-09-27: MI01 first verification; full and stress passed.
- 2026-10-07: MI01 re-audit added the URBG interface and `randDouble`, moved contracts out of code comments and normalized brace style; full, stress and integration passed; `@reviewer` (2026-10-08) found no defects.
- 2026-10-12: prune removed `seed(x)` and `randInt` (their cases moved to assignment reseeding and `randLng`); full passed on g++ and g++-14.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): the tester builds with `-ffp-contract=off`, a new per-tester flag of the `06-Miscellaneous` runner, so the exact `randDouble(l, r)` oracle holds where g++ would fuse the multiply-add (aarch64); x86-64 output unchanged; quick passed on x86-64 and on aarch64 under qemu-user, full passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 moved the builds to the shared runner `_00_contest_runner.py` and its ccache `Builder`, with warnings `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts); independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
