# 001-random.hpp — Evidence

`001-random.hpp` (batch MI01, package MI01) provides `Random`: an MT19937-64 engine with explicit or clock seeds, a URBG interface, unbiased inclusive integer draws over the full 64-bit domains, `randDouble` on `[0,1)` and `[l,r)`, Fisher–Yates `shuffle`, `randomPermutation`, and the global `rng`. Dependency: C01 (template).

## Contracts

### Scope

The row covers the engine, uniform scalar draws, `shuffle` and `randomPermutation`. Reservoir, weighted and distinct sampling, alias tables, non-uniform distributions and random set partitions belong to the planned row `018-randomized_algorithms.hpp` ([00-notes.md](00-notes.md)). The Contest profile requires no benchmark here: each operation is one algorithm, with no reduction backend and no dispatch threshold, and no speed claim is made.

### Random

- Engine: public `std::mt19937_64 rng`. `Random()` seeds from `steady_clock` ticks, which varies but guarantees neither entropy nor uniqueness. `Random(ulng)` accepts every 64-bit seed; record an explicit seed to replay, and reseed by assignment, `g = Random(x)`. Copy and move preserve the engine state. Callers synchronize shared objects.
- URBG: `result_type = ulng`, `min() = 0`, `max() = 2^64 - 1`, and `operator()()` returns the next engine word, so `Random` satisfies `std::uniform_random_bit_generator` and works with `std::shuffle`, `std::sample` and `<random>` distributions. How those standard algorithms consume words is implementation-defined; only the library's own methods replay across standard libraries.
- `randLng(l, r)`, `randUlng(l, r)`: inclusive bounds over the whole representable domain, singleton and full-width intervals included; precondition `l <= r` (asserted). The protected helper `randBelow(n)` behind them and `shuffle` needs `n > 0` and returns a value in `[0, n)`.
- `randDouble()`: `(word >> 11) * 2^-53`, uniform over the 2^53 multiples of 2^-53 in `[0, 1)`; one word per call.
- `randDouble(l, r)`: finite `l < r` with finite `r - l` (asserted). It returns `l + (r - l) * u` with `u` from `randDouble()` and redraws while the rounded value reaches `r`, so the result lies in `[l, r)`. The result is the rounded affine image of the 2^-53 grid, not exactly uniform over the doubles of the interval. Expected draws are below two when the interval spans at least two doubles; the one-ulp interval `[l, nextafter(l))` always returns `l` after an expected two draws. Bit-exact replay between builds needs the same contraction of `l + (r - l) * u`: x86-64 `-O2` rounds it twice, while `-march=native` with FMA (AtCoder, Library Checker) and aarch64 round it once. The `[l, r)` guarantee holds either way, since the rounded sum is at least `l` and the loop tests `r`.
- `shuffle(first, last)`: a valid mutable random-access range, not reversed (asserted); proxy and move-only elements are allowed. Fisher–Yates with `randBelow`, expected O(n) time, O(1) workspace; sizes zero and one consume no words.
- `randomPermutation(n)`: a uniform permutation of `0..n-1` as a `vector<int>`; precondition `n >= 0` (asserted), and `n = 0` gives an empty vector. It is `iota` plus `shuffle`, so it consumes the words `shuffle` does; expected O(n) time and O(n) space, the result.
- Printing (`03-cpp.md`, Printing): `<<` writes the engine state as `std::mt19937_64` does, 312 words and the position, apart by one space, so that reading the text into a `std::mt19937_64` replays the generator. The `debugView` hook records the same 313 numbers as the sequence `rng`. Neither changes the state.
- Violated preconditions with assertions off (`NDEBUG`) stay bounded: `randDouble(l, r)` makes one draw when the interval is empty, reversed or infinitely wide or a bound is NaN, a reversed `randLng` or `randUlng` interval draws over its width modulo 2^64, `randBelow(0)` returns 0, and `shuffle` leaves a reversed range as it is. `randomPermutation` of a negative size throws `std::length_error` from the vector's constructor.
- `inline Random rng`: the legacy global convenience object, one instance across translation units.
- Failure model: draws from an interval are Las Vegas (a rejection loop with no finite worst case under the ideal-word model); MT19937-64 is not cryptographic.

Correctness: Lemire's mapping sets `M = 2^64`, `t = M mod n`, `p = x * n`, accepts when `p mod M >= t` and returns `floor(p / M)`. Every output in `[0, n)` has exactly `floor(M / n)` accepted preimages, so acceptance adds no bias to uniform independent words; at least half the words are accepted, so the expected cost is below two draws. Unsigned subtraction computes the width modulo 2^64, width zero denoting the full domain; signed offsets are added in `lll` and converted once the result fits. `randDouble()` uses the top 53 bits: each grid point has exactly 2^11 preimages and the product with 2^-53 is exact. For `randDouble(l, r)`, `u >= 0` and monotone rounding give `>= l`, the explicit test gives `< r`, and a redraw needs the exact image to round up to `r`, which takes less than half of the draws once the interval spans two doubles. Fisher–Yates choice sequences are in bijection with the `n!` permutations, for `shuffle` and so for `randomPermutation`.

### Legacy Mapping

| Removed (prune, 2026-10-12) | Replacement |
|---|---|
| `seed(x)` | `g = Random(x)` |
| `randInt(l, r)` | `int(randLng(l, r))`, the same value from the same words |

## Feature-to-Test Map

| Feature | Verification |
|---|---|
| MT engine, explicit and default seeds, reseed by assignment, copy/move, global `rng` | MT19937-64 10000th-word fixture, replay and state comparisons, assignment reseed against a fresh `std::mt19937_64`, default-constructor smoke, global identity across translation units |
| URBG interface | `static_assert(std::uniform_random_bit_generator<Random>)`, `min`/`max` values, `operator()` equals the engine sequence, `std::shuffle` and `std::uniform_int_distribution` accept `Random` |
| Bounded draws, full signed and unsigned width | Arbitrary-precision Python mapping on the raw engine words; minimum, maximum, singleton and full-width intervals, powers of two and their neighbours, and the former `randInt` intervals `[-2^31, 2^31)`, `[-7, 9]`, `[0, 0]` through `randLng`; the full run (seed 1) exercises 22,618 rejected words |
| `randDouble` (both overloads) | Exact Python oracle replaying raw words: `(w >> 11) * 2^-53` and the affine map, rounded twice or, in the `native` build, once (exact fractions), with its rejection loop over `[0,1)`, `[-2.5,7.5)`, one-ulp `[1, nextafter(1))`, `[-8e307, 8e307)`, tiny `[1e-300, 3e-300)`, `[-5, -4.999)`, subnormal `[0, 5e-324)`; the full run (seed 1) has 200 cases with 15,004 redraws; C++ range and fixed-seed mean regression checks |
| Rejection uniformity argument | Exhaustive reduced words of 1–10 bits for every nonzero width |
| Fisher–Yates | Exact Python shuffle oracle, exhaustive abstract choices through n = 7, empty, singleton, duplicate, deque, proxy and move-only cases, replay |
| `randomPermutation` | Exact Python Fisher–Yates on the raw words for n = 0, 1, 2, 3, 10, 31, 256, 2000, with the engine's next word, which shows the number of words consumed; equality with `shuffle` of the identity and the set of values for n = 0, 1, 2, 7, 1000; all six outcomes of n = 3 with a fixed-seed frequency regression |
| `<<`, `debugView` | The state text after 0, 1, 311, 312, 313 and 1,000 words equals a Python MT19937-64 written from the published recurrences (seeding and twist), for every oracle seed; the text reads back to the same `std::mt19937_64`; the hook's list holds the same numbers; the state is unchanged. The state always holds 312 words, so no empty value exists |
| Invalid `Random` preconditions | Seven checked assertion probes: zero bound, reversed `lng` and `ulng` intervals, reversed shuffle range, negative permutation size, empty and infinite-width `randDouble` intervals; the optimized (`NDEBUG`) build checks that the empty, reversed and infinite-width `randDouble` intervals, the zero bound and the reversed shuffle range return, as do NaN bounds and reversed integer intervals, and that a negative permutation size throws `std::length_error` |
| Header and linkage | The tester includes only its header and the printing helper `00-print.hpp`; an optimized two-TU test in both link orders checks early hash values, the shared seed address and the global `Random` address. Package integration owns the aggregates. |

Modes: quick runs the optimized and checked builds with 5,000 random draws and reduced words through 8 bits. Full adds ASan/UBSan and an optimized `-march=native` build (skipped where the CPU lacks FMA), 100,000 C++ draws, 925 exact `Random` oracle cases, 150 state texts and 200 `randDouble` cases per configuration, and reduced words through 10 bits. Stress raises the C++ workloads to 1,000,000 draws. Fixed-seed frequency checks are regressions, not uniformity proofs.

## Commands and Results

Conditions: AMD Ryzen AI 9 HX 370, Linux x86-64 under WSL2, beside another session, GNU++20, `-Wall -Wextra -Wconversion -Werror`, CPython 3.14.4, GCC 16.0.1 20260322 (experimental, Ubuntu's `g++`) and GCC 14.3.0 (`CXX=g++-14`), clang 21.1.8 with llvm-cov; builds made by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>).

Conversion (2026-12-22; `03-cpp.md`, Comments, Conversion): after the comment and layout step alone, `06-compare.py tokens` found the 427 tokens identical. The later steps moved `randBelow` under `protected:` and added `<<` and the `debugView` hook. Two code changes stand apart from the conversion: `randomPermutation` is new, and the redraw loop of `randDouble(l, r)` runs only on a valid interval, since under `NDEBUG` an empty, reversed or infinitely wide one looped forever.

`python3 '96-Local Testing/07-checks.py' MI01 --jobs 5`, 2026-12-22 (seed 1), the `001-random` tester stages rerun with `--only` on the tester as the review left it:

| Stage | Result |
|---|---|
| `001-random full g++` | PASS, 4 configurations, each with 925 exact `Random` oracle cases (22,618 rejected words), 150 state texts and 200 `randDouble` cases (15,004 redraws; the affine map rounded once in `native`, twice in the others); 7 assertion probes |
| `001-random full g++-14` | PASS, the same counts, `MEMORY peak=1328MB` |
| `001-random stress` | PASS, 4 configurations, each with 3,885 `Random` cases, 630 state texts, 840 `randDouble` cases and 1,000,000 draws; `MEMORY peak=628MB` |
| `001-random coverage` | PASS, record below |
| extraction `ops`, `testers`, `lite` | PASS: 11 operations in 9 extractions on g++ and g++-14, the tester's quick run on the extracted build, none of 12 names over 88 lines |
| quick runs of the testers that include either MI01 header | PASS |
| `integration` | PASS, 221 standalone and aggregate headers, in a rerun with the Windows ABI part skipped; the first run failed in that part, on `01-Core/07-modint.hpp` under Ubuntu's mingw-w64 GCC 13.2, below the GCC 14 floor (follow-up on SUP18) |
| tool testers run for the `CONVERTED` entry in `03-consistency.py` | PASS but `12-hooks`: two notification tests fail on every WSL machine (follow-up on SUP32) |
| `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-22, header blob `691b704e8ebf`): every line and both outcomes of every branch, but for `min` and `max`, which run only in constant evaluation and which a static assertion tests, and the failure paths of the six assertions, which the assertion probes reach by aborting. gcov gives `assert(ok)` in `randDouble` no execution, while clang counts 252,500. The exact commands are those `07-checks.py --coverage 06-Miscellaneous/001-random.hpp` prints.

## Sources

- Daniel Lemire, [*Fast Random Integer Generation in an Interval*, arXiv:1805.10941v4](https://arxiv.org/html/1805.10941v4): Algorithm 5, Lemma 4.1 and the Fisher–Yates description (read 2026-09-27).
- [cppreference `std::mersenne_twister_engine`](https://en.cppreference.com/w/cpp/numeric/random/mersenne_twister_engine.html): `mt19937_64` parameters and the 10000th-value fixture (2026-09-27).
- Completeness sweep 2026-10-07 (`@researcher`): [Nyaan rng](https://nyaannyaan.github.io/library/misc/rng.hpp), [maspypy random_real](https://raw.githubusercontent.com/maspypy/library/main/random/random_real.hpp) and [base](https://raw.githubusercontent.com/maspypy/library/main/random/base.hpp), [hitonanode rand_nondeterministic](https://hitonanode.github.io/cplib-cpp/random/rand_nondeterministic.hpp), [OI Wiki random](https://oi-wiki.org/misc/random/), [KACTL HashMap.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/HashMap.h). They motivated the URBG interface, the `[l, r)` real overload (Nyaan's `rng() * 2^-64` can round up to 1.0, which the 53-bit form avoids) and the `gp_hash_table` alias.
- Completeness sweep 2026-12-22 (`@researcher`, [00-sources.md](00-sources.md), MI01 Follow-up Sweep): nothing missing. The ITMO wiki and GeeksforGeeks ask for a uniform random permutation of `n` numbers, which `randomPermutation` answers.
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
- 2026-12-22: MI01 limits recheck (follow-up 1): scope, benchmark note and replay rule moved to Contracts, leaving no open limit; `randomPermutation` added; `randDouble(l, r)` bounded past a violated precondition under `NDEBUG`; header converted with `<<` and `debugView`; the tester gained the `native` build, whose results the oracle checks with one rounding, in place of `-ffp-contract=off` (SUP18), and the state text oracle; independent review, 10 findings fixed, none a wrong answer; full suite passed on g++ and g++-14, stress passed, with the coverage run.
