# 001-mod_arithmetic.hpp — Evidence

`001-mod_arithmetic.hpp` implements stateless scalar fixed-width arithmetic. The signed-input APIs accept every `lng` value, including its minimum, and wide results never narrow the magnitude `2^63`. The header uses native division and 128-bit products, with no Barrett or Montgomery context.

## Contracts

### ExtendedGcd, gcd64, lcmWide, extendedGcd

- `gcd64(a, b)` returns the nonnegative gcd as `ulng`, so `gcd(MIN, 0) = 2^63` fits; `gcd(0, 0) = 0`. `lcmWide` returns the nonnegative lcm in `lll` (at most `2^126`), and 0 when either input is 0.
- `extendedGcd(a, b)` returns `ExtendedGcd {g, x, y}` in `lll` with `a * x + b * y = g >= 0`; `(0, 0)` gives `(0, 1, 0)`.
- Printing (`03-cpp.md`, Printing): `<<` of `ExtendedGcd` writes `g x y`, and its `debugView` hook records the three fields by name.

Correctness: Euclid replaces `(u, v)` with `(v, u - q * v)` and keeps both as linear combinations of the inputs. The final value is the gcd up to sign, and negating all three outputs keeps the identity. Coefficients for signed 64-bit inputs fit the 128-bit workspace. Lcm divides by the gcd before multiplying the absolute values. Both take O(log) word operations.

### floorDiv, ceilDiv, modNorm, modMul, modMul64

- `floorDiv(a, b)` and `ceilDiv(a, b)` divide signed 128-bit values of either sign. They assert a nonzero divisor and a representable quotient, which excludes only the `lll` minimum divided by `-1`.
- `modNorm(a, m)` takes a signed 128-bit value and a positive `lng` modulus (asserted) and returns the representative in `[0, m)`.
- `modMul(a, b, m)` accepts any signed operands and positive `m`; the product of two `lng` values fits 128 bits, so it is reduced once. `modMul64(a, b, m)` accepts full unsigned operands and nonzero unsigned `m` (asserted).

Correctness: truncating division differs from floor or ceiling by exactly one when its nonzero remainder has the matching sign. Testing remainder signs avoids risky products and never negates the signed minimum. Normalization adds the modulus only to a negative remainder, so it cannot overflow. All are O(1).

### floorDivStrict, ceilDivStrict, divModFloor

- `floorDivStrict(a, b)` is the largest integer strictly below `a / b`, `ceilDiv(a, b) - 1`; `ceilDivStrict(a, b)` is the smallest strictly above, `floorDiv(a, b) + 1` (Nyaan `under`, `over`). They differ from `floorDiv` and `ceilDiv` exactly when `b` divides `a`. Preconditions (asserted) are those of `floorDiv` and a representable result, which excludes `(lll MIN, 1)` for `floorDivStrict` and `(lll MAX, 1)` and `(-lll MAX, -1)` for `ceilDivStrict`.
- `divModFloor(a, b)` returns `{q, r}` with `q = floorDiv(a, b)` and `r = a - b * q`, so `r` has the sign of `b` (or is zero) and `|r| < |b|`. This is Python `divmod`, widened from maspypy's `b > 0`. Preconditions are those of `floorDiv`.

Correctness: `floor(x) < x` unless `x` is an integer, so `ceil(x) - 1` is the largest integer below `x` in both cases, and symmetrically for the strict ceiling. `b * q` can leave `lll` (`a = lll MIN, b = 3`), so `divModFloor` forms `a - b * q` in wrapping `ulll` arithmetic; the true remainder fits, and arithmetic modulo `2^128` recovers it exactly. O(1).

### checkedAdd, checkedMul, saturatingAdd, saturatingMul

- `checkedAdd(a, b, out)` and `checkedMul(a, b, out)` return true and write the exact `lng` result when it fits; otherwise they return false and leave `out` unchanged. `out` may alias an input.
- `saturatingAdd` and `saturatingMul` return the exact result when it fits, and otherwise `INT64_MIN` if the true result is negative, else `INT64_MAX`.

Correctness: GCC overflow builtins work on a temporary. A signed sum overflows only when both operands share a sign, so the sign of `b` gives the saturation direction; a product overflows toward the sign `(a < 0) != (b < 0)`. O(1).

### invMod2p64

`invMod2p64(a)` asserts that `a` is odd and returns the unique `x` with `a * x = 1 (mod 2^64)`. The start `(3 * a) ^ 2` is correct to 5 bits, and each Newton step `x *= 2 - a * x` doubles the correct low bits (5, 10, 20, 40, 80), so four steps suffice (O(log w)). All arithmetic intentionally wraps in `ulng`.

### intPow, modPow, modPow64

- `intPow(a, e, out)` takes a signed base and any unsigned exponent, with `0^0 = 1`. It returns false on signed 64-bit overflow and leaves `out` unchanged.
- `modPow(a, b, mod)` requires `mod > 0` and accepts every signed exponent, including the minimum. A negative power uses the Bézout inverse and returns `-1` when `a` is not a unit. Modulus 1 is the zero ring and returns 0, also for negative powers.
- `modPow64(a, e, m)` accepts a full unsigned base, exponent and nonzero modulus; `0^0 = 1 % m`.

Correctness: binary exponentiation keeps `result * base^remaining = original^exponent` and stops squaring once no exponent bits remain. In checked exponentiation, an overflowing square that is still needed means the final absolute value cannot fit; 0 and units never overflow, so false never rejects a representable result. O(log e) multiplications, O(1) memory.

### FixedBasePower

`FixedBasePower(a, m, n, k = 2)` answers `a^e mod m` for one base (光速幂) from `k` tables of base-`B` digits, where `B` is the least integer at least 2 with `B^k > n`.

- Domain: any `lng` `a` (normalized), `m > 0`, `n >= 0`, `k >= 2` (asserted). `get(e)` asserts `0 <= e <= n`; `0^0 = 1 % m`.
- `k = 2` is the sqrt form (`B = isqrt(n) + 1`) with one product per query. `k = 4` serves every `lng` exponent (`n = INT64_MAX` gives `B = 55,109` and 220,436 entries). Larger `k` trades query products for memory (`k = 63` gives `B = 2`). The caller chooses `k` so that `k * B` entries fit in memory.
- Members: `mod`; `n`; `k`, raised to 2 when a violated precondition passes under `NDEBUG`; `base = B`; `pw[j * B + d] = a^(d * B^j)` for `j < k`, `d < B`.
- Construction makes `k * B` modular products, in O(k * B) time and memory. `<<` writes the `k * B` entries of `pw` in order, apart by one space, in O(k * B); the `debugView` hook records `mod`, `n`, `base`, `k` and `pw`. `get` multiplies the `k` digit entries (`k - 1` products, O(k)); a zero digit's entry is `1 % m`. Under `NDEBUG` an exponent outside `[0, n]` is read through the `k` low base-`B` digits of its `ulng` value, so every index stays inside `pw` and the result is meaningless but bounded.
- The object is immutable after construction, so queries may interleave freely. maspypy's `Power_Query` (base 1024, levels added lazily, any exponent) is the same digit form; here `B` follows from `n` and `k`.

Correctness: `B^k > n >= e`, so `e = sum d_j * B^j` with `k` digits `d_j < B`, and `a^e` is the product of the entries `pw[j * B + d_j]`. While filling table `j` the construction keeps `a = a^(B^j)` and multiplies `a^((B - 1) * B^j)` by it to reach `a^(B^(j + 1))`. Every product is formed in `lll` from residues below `m < 2^63`. `B` is found exactly, without floating point: a descending bit search from `2^32` (enough, since `k >= 2`) finds the largest `b` with `b^k <= n`, each power check in `lll` stopping once the power exceeds `n`, so a check stays below `2^96`. Then `B = b + 1`, and `n = 0` gives `B = 2`. For many exponents of one base this replaces `modPow`'s O(log e) per query.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `inline lng modNorm(lll a, lng m)`: the shift of a negative remainder.
  - Guard, `return r < 0 ? lng(ulng(r) + ulng(m)) : r;`: for `m > 0` the sum cannot overflow, but under `NDEBUG` a negative `m` and a negative `r` could; the unsigned sum wraps instead.
- `inline lng modPow(lng a, lng b, lng mod)`: the squaring.
  - Guard, `if (e) { a = lng(lll(a) * a % mod); }`: time only. The square after the last exponent bit is never used.
- `inline ulng modPow64(ulng a, ulng e, ulng m)`: the squaring.
  - Guard, `if (e) { a = modMul64(a, a, m); }`: as in `modPow`.
- `FixedBasePower(lng a, lng m, lng N, int K = 2)`: the stored parameters.
  - Guard, `n(N), k(max(K, 2))`: under `NDEBUG`, `K = 1` would allocate a table of up to `2^33 + 1` entries, `K = 0` an empty one that `get` reads, and `K < 0` ask for an impossible size. A negative `N` needs no clamp: it gives `base = 2` and four entries for `K = 2`.
- `lng get(lng e) const`: the digits of the exponent.
  - Guard, `ulng u = ulng(e), b = ulng(base);`: under `NDEBUG` a negative `e` would have negative signed digits, which index before `pw`; its unsigned digits lie in `[0, base)`.

### Legacy Mapping

| Removed (prune, 2026-10-12) | Replacement |
|---|---|
| `exGcd(a, b, x, y)` | `auto [g, x, y] = extendedGcd(a, b)`: `lll` fields, also for `gcd(MIN, 0) = gcd(MIN, MIN) = 2^63` |
| `modPow(a, b)`, default modulus `INF64` | `modPow(a, b, INF64)` |

## Feature-to-Test Map

Tester: [`001-mod_arithmetic_tester.cpp`](<../../96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.cpp>), driven by [`001-mod_arithmetic_tester.py`](<../../96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py>). The oracle is exact Python integers. Quick mode runs 200 random rounds, full 5,000 and stress 30,000; each adds the exhaustive and boundary corpus, for 24,276, 111,027 and 562,506 rows with seed 1. 29 assertion probes run in the checked build.

| API | Independent coverage |
|---|---|
| `gcd64`, `lcmWide` | `math.gcd` and `math.lcm` on exhaustive `[-24,24]^2`, a signed boundary matrix and random pairs (op `g`) |
| `extendedGcd` | Python gcd plus the exact Bézout identity (op `g`), including `gcd(MIN, 0)` and `gcd(MIN, MIN)`; boundary regression `extendedGcd(MIN, 0)` checks `g = 2^63` and Bézout |
| `floorDiv`, `ceilDiv` | Python floor arithmetic on every small sign pair, `lll` minima and maxima and random signed-128 pairs (op `d`); probes for a zero divisor and `MIN / -1` |
| `floorDivStrict`, `ceilDivStrict` | Ops `s`, `t` against `-(-a // b) - 1` and `a // b + 1`: every pair in `[-24, 24]^2`; a 19 x 19 grid of `lll` and `±2^63` extremes with neighbours; exact multiples `b * q` and `b * q ± 1` for ten divisors (`±2^64`, `2^126 + 1`, `MAX / 3`, `MIN / 3` among them) with `q` at its range ends; random 128-bit pairs and random exact multiples. Probes `floor-strict-zero`, `ceil-strict-zero`, `floor-strict-overflow` `(MIN, 1)`, `floor-strict-overflow-negative` `(MIN, -1)`, `ceil-strict-overflow` `(MAX, 1)`, `ceil-strict-overflow-negative` `(-MAX, -1)`, `ceil-strict-overflow-min` `(MIN, -1)` |
| `divModFloor` | Op `r` against Python `divmod` on the same pairs, including those where `b * q` leaves `lll` (`MIN / 3`, `MIN / MAX`); probes `divmod-zero`, `divmod-overflow` |
| `FixedBasePower` | Op `f` against `pow(a, e, m)` with moduli 1, 2, 97, `10^9 + 7`, `INT64_MAX` and random, and ten bases (`LLONG_MIN`, `LLONG_MIN + 1`, `-10^18`, -2 to 3, `INT64_MAX`). Every `e` for `n` in 0 to 3 and `j^2`, `j^2 ± 1` (`j <= 10`). For `n` near 1,000, `10^6`, `10^8` (moduli 1, 2) and `10^12`: the endpoints, `j * B ± 1` and random exponents. Level counts `k` = 3, 4, 5, 7, 63, 64, 128 (`n = 5`) and 200 up to `n = INT64_MAX` (quick: `k = 4` at `INT64_MAX`, `k` = 128 and 200, and the small cases), with exponents `c * B^i - 1`, `c * B^i`, `c * B^i + 1` for `c` in 1, 2, `B - 1`, `floor(n / B^i)`, `floor(n / B^i) - 1` and three random values, and small cases where `B^k` meets `n` (`k = 4`, `n` = 15 and 16); five base and modulus pairs for each. The default `k` and an explicit `k = 2`; repeated `get` on one object; `base` against the least `B` with `B^k > n` by exact integer bisection, and `pw.size() == k * B`. Probes `power-mod-zero`, `power-mod-negative`, `power-n-negative`, `power-get-negative`, `power-get-past`, `power-levels-one` |
| `<<` and `debugView` of `ExtendedGcd` and `FixedBasePower` | Literal texts in the `printing` group: a zero and an ordinary `ExtendedGcd` and one with `g = 2^63`; a `FixedBasePower` with four entries and the least one, `n = 0` with modulus 1 |
| `modNorm`, `modMul`, `modMul64` | Python `%` on exact products, including minimum 128-bit inputs and `(2^64 - 1)^2` (ops `n`, `m`, `u`); zero and negative modulus probes (`mul-negative` for `modMul`) |
| `checkedAdd`, `checkedMul`, `saturatingAdd`, `saturatingMul` | Op `c` against exact sums and products with range checks and clamping: signed boundary matrix, random pairs, and random small-times-shifted pairs near the product threshold. Untouched outputs are checked through the sentinel 123; `out` aliasing an input is checked for a result that fits and one that does not |
| `invMod2p64` | Op `v` against `pow(a, -1, 2^64)` for 1, 3, 5, `2^64 - 1`, `2^64 - 3`, `2^63 ± 1`, the 64 smallest odd words and random odd words; probe `inv-even` |
| `intPow` | Exact powers for bounded exponents, zero and unit huge exponents, the kth-root overflow thresholds for every exponent 2–63, and the boundary regression `(-2)^63` (op `i`) |
| `modPow` | Three-argument `pow` (op `p`) with moduli 1, 2, 6, 97, `INT64_MAX`, `INF64 = 0x3f3f3f3f3f3f3f3f` and random; nonunits, the signed-minimum exponent, modulus one, and the probes `pow-zero`, `pow-negative` |
| `modPow64` | Full-width boundaries and random inputs (op `q`); zero-modulus probes with and without a multiplication (`pow64-zero` on `2, 3, 0`, `pow64-zero-exponent` on `2, 0, 0`) |

## Commands and Results

Linux x86-64, Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), clang 23.1.5 with llvm-cov, CPython 3.14, GNU++20, `-Wall -Wextra -Wconversion -Werror`.

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: `06-compare.py tokens` found the 1,660 tokens identical. Printing: `<<` and the `debugView` hook of `ExtendedGcd` and `FixedBasePower`, with the printing test. Other code changes, each removing a redundant step: `modPow64` no longer reduces `a` before the loop, `modMul` reduces the product once, `lcmWide` tests `a` alone for zero, and `FixedBasePower` stores `n` as given and `k` raised to 2, and `get` indexes without casts. Contracts: `## Contracts` above.

The old and new versions of every function whose code changed, in `001-mod_arithmetic.hpp` and `003-equation_solvers.hpp` together, agreed on 4,969,434 inputs under UBSan (scratch comparison, 2026-12-22).

Review (2026-12-22): a first `@reviewer` pass over the conversion found no wrong answer on the documented domain; its findings changed the single reduction of `modMul`, the zero test of `lcmWide`, the clamp and the guard reason of `FixedBasePower`, the casts of `get`, and the tests (aliased arguments of `checkedAdd` and `checkedMul`, probes `mul-negative` and `pow-negative`). A second pass, a full audit of the fixed code, found no wrong answer or undefined behavior on the documented domain and changed no header; it added the probes `floor-strict-overflow-negative` and `ceil-strict-overflow-min`.

The final checks, `07-checks.py` on `001-mod_arithmetic.hpp` and `003-equation_solvers.hpp`, ran on 2026-12-22 on the final headers (logs `~/.cache/cp-checks/SUP35-math1`): 45 of 46 stages passed. The other, the tool tester `20-consistency`, failed on two row counts that differed between two validator runs, as RE05 had found the same day while other sessions rewrote the shared grab index; it passed after the rebase onto `1caaa30` (logs `SUP35-math2`). The stages of the two headers' testers ran again after the audit added its probes (logs `SUP35-math3`); the quick runs of the other testers and `integration` are from the first run, on the same header bytes:

| Stage | Result |
|---|---|
| `001-mod_arithmetic full g++` | PASS, 3 configurations, each with 111,027 exact Python cases; 29 assertion probes; `MEMORY peak=764MB` |
| `001-mod_arithmetic full g++-14` | PASS, the same counts, `MEMORY peak=810MB` |
| `001-mod_arithmetic stress` | PASS, 3 configurations, each with 562,506 exact Python cases; `MEMORY peak=645MB` |
| `001-mod_arithmetic coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS: 26 operations in 21 extractions on g++ and g++-14, the tester's quick run on the extracted build, and none of 27 names over 88 lines |
| quick runs of the testers that include either header | PASS |
| `integration` | PASS, 220 standalone and aggregate headers; two compiles failed beside the others, one at its 360 s limit and one killed at the 8192 MB cap, and passed when rerun alone |
| `workspace`, `consistency`, `braces`, `migration` | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers 05-Mathematics/001-mod_arithmetic.hpp 05-Mathematics/003-equation_solvers.hpp --jobs 7
python3 '96-Local Testing/07-checks.py' --headers 05-Mathematics/001-mod_arithmetic.hpp 05-Mathematics/003-equation_solvers.hpp --jobs 6 --only '^(00[13]-(mod_arithmetic|equation_solvers) |extraction|workspace|consistency|braces|migration)'
python3 '96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py' --mode full --seed 1
CXX=g++-14 python3 '96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py' --mode full --seed 1
python3 '96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py' --mode stress --seed 1
```

SUP35, last part (2026-12-23): the `<<` of `ExtendedGcd` is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. In the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results) the tester passed in full mode on g++ (`MEMORY peak=397MB`) and g++-14 (`406MB`) and in one stress round (`702MB`), with extraction and the coverage run below.

Coverage run (2026-12-23, header blob `b0afc865b5cc`; `05-testing.md`, Coverage), the stage `001-mod_arithmetic coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 96 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/05-Mathematics/001-mod_arithmetic_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 52 branches, 6 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 62, 68, 94, 123, 137 and 148.

## Benchmarks

The header adds no tuned dispatch or specialized reducer, so it makes no speed claim to benchmark.

## Sources

Inspected on 2026-09-27, in the 2026-10-07 completeness sweep and in the MA01 sweep of 2026-11-12 ([00-sources.md](00-sources.md)):

- [cp-algorithms, Extended Euclidean Algorithm](https://cp-algorithms.com/algebra/extended-euclid-algorithm.html): iterative two-row invariants and coefficient derivation.
- [OI Wiki, 最大公约数](https://oi-wiki.org/math/number-theory/gcd/): Euclid and Stein, the gcd-lcm relation, extended-gcd coefficient bounds. The installed libstdc++ `std::gcd` is already Stein's binary gcd, so no separate binary gcd is kept.
- Newton–Hensel inversion modulo `2^64` is the standard lifting `x <- x * (2 - a * x)`, derived and written here independently from the identity `1 - a * x' = (1 - a * x)^2`.
- [OI Wiki, 快速幂 (光速幂)](https://oi-wiki.org/math/binary-exponentiation/) and [maspypy `power_query.hpp`](https://maspypy.github.io/library/ds/power_query.hpp): the sqrt tables and base-B digit tables of `FixedBasePower`, written as one type with `k` digit levels.
- [Nyaan `int_div.hpp`](https://nyaannyaan.github.io/library/misc/int_div.hpp): `floorDivStrict`, `ceilDivStrict` (`under`, `over`); [maspypy `my_template.hpp`](https://raw.githubusercontent.com/maspypy/library/main/my_template.hpp): the floor quotient and remainder of `divModFloor`, widened to either divisor sign.

## Limits and Handoffs

- `OLD/5-Mathematics/01-exgcdandmodpow.hpp` is unchanged. `modPow` keeps its legacy name and negative-power behavior; `exGcd` and the default modulus map as in Legacy Mapping. Researcher candidates left out are listed with reasons in [00-notes.md](00-notes.md).
- `divModFloor` is named like Core's flooring `InfInt::divModFloor`, since Core's `divMod` truncates (`02-structure.md`, Operation Names). This reverses SUP26's `divModFloor` → `divMod` rename, and `floorDiv` stays beside it as a recorded keep (`23-Sweep Ledgers/duplicates.md`, user decision 2026-11-12). With the user's yes of 2026-11-13, the rename also reached the planned 08-Python row `003-number_theory.py` (`divmodFloor` → `divModFloor`, also in its `duplicates.md` entry) and SUP26's `Docs/00-duplicate-rereview.md`, which notes the reversal.
- Follow-up for the owner of `09-Contest Testing/10-grab.py`: its `local_names` heuristic took `FixedBasePower,` in a comment inside a `def` of the tester's Python entry for a local name and left the struct out of the extracted tester build. MA01 reworded the comment; the heuristic is unchanged.

## Aliases

Search aliases (SUP24, grab --find): modular exponentiation, binary exponentiation, fast power (快速幂), GCD (greatest common divisor), LCM (least common multiple), Euclidean algorithm, extended Euclid, Bezout identity; 最大公约数, 裴蜀定理 & 一次不定方程, 模算术简介, 扩展欧几里得, 扩欧, 最小公倍数, 辗转相除法, 最大公因数, 快速乘, 龟速乘, 光速乘, fixed-base exponentiation, 光速幂, floor division, divmod, 带余除法, 向下取整, 向上取整.

## History

- 2026-09-27: initial MA01 evidence; full mode with seed `20260927` passed before `checkedAdd`, `checkedMul`, `saturatingAdd`, `saturatingMul` and `invMod2p64` existed.
- 2026-10-07: MA01 re-audit baseline, full suite passed on all six headers before any change.
- 2026-10-07: MA01 re-audit added `checkedAdd`, `checkedMul`, `saturatingAdd`, `saturatingMul` and `invMod2p64` and fixed 3 findings; after `@reviewer` (which probed every odd `a < 2 * 10^6` for `invMod2p64`), full, stress (seed 1) and integration passed.
- 2026-10-12: prune removed `exGcd` and the `modPow` default modulus (cases moved to `extendedGcd` and op `p` with modulus `INF64`); full suite passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases, then Chinese names from OI Wiki's page titles and common names of the row's operations (Simplified, plus Taiwan or Hong Kong terms where they differ); `龟速乘` and `光速乘` name related methods for the same problem and stay as search synonyms (user decision 2026-11-07); no code or test change.
- 2026-11-10: SUP25 moved the builds to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; every library-wide run passed.
- 2026-11-10: /finish SUP27 (user decision 2026-11-10): search alias `modular exponentiation` restores the `simple` corpus rank that rows added by SUP23 and SUP26 had taken; `14-search_tester.py --mode quick` passed.
- 2026-11-12: MA01 added `floorDivStrict`, `ceilDivStrict`, `divModFloor` (first named `divMod`) and `FixedBasePower` after a `@researcher` sweep; after two `@reviewer` passes, `ceilDivStrict(-MAX, -1)` asserts, `get` asserts `e <= n`, `FixedBasePower` takes `k` digit levels (exact search for `B`, fixed-length `get`), `modNorm`'s `NDEBUG` addition is wrap-safe and probe `pow64-zero-exponent` exists; full on g++ and g++-14, stress (seed 1), extraction and integration passed.
- 2026-11-12: MA01 reopened (user decisions 2026-11-12): `divMod` renamed `divModFloor`, `floorDiv` kept beside it (`duplicates.md`); full on g++ and g++-14, stress (seed 1) and extraction passed.
- 2026-11-14: `/finish MA01` brought the evidence to the latest-run form and, with the user's yes, carried the rename to the 08-Python row and SUP26's ledger; integration and consistency passed on the final headers; header and tests unchanged.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts) with redundant steps removed; independent review and a full audit, their findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP35, last part: `<<` unconstrained; full suite passed on g++ and g++-14, stress passed, with the coverage run.
