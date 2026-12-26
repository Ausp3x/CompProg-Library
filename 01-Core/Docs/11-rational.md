# 11-rational.hpp — Evidence

C06 owns `11-rational.hpp`: the canonical rational `Rational<T>` over `T` in {`lng`, `lll`, `InfInt`}, the alias `Frac = Rational<lng>`, the `rational_detail` wide-arithmetic kernels and `std::hash<Rational<T>>`. The header includes only `01-template.hpp`. `Rational<InfInt>` needs `09-infint.hpp` included by the caller; the header does not include it because the full big integer (over 200 KB) would push every bundled `Frac` solution past Codeforces' 64 KB source limit.

## Contracts

### Representation

`T num, den` for `T` = `lng`, `lll` or `InfInt` (other integral types, such as `Rational<int>` or Linux's `Rational<long long>`, fail a `static_assert`, since they would pick the generic kernels and wrap; a class type is accepted as an unbounded `T`): `den > 0`, `gcd(|num|, den) = 1`, zero is `0/1`, so `==` is member equality (defaulted) and `std::hash` depends only on the value. Every constructor, builder and operation returns this canonical form; after editing the fields directly a caller restores it with `normalize()`. `BOUNDED` is true for `lng` and `lll`; `M` is the magnitude type (`ulng`, `ulll`, or `InfInt` itself). The bounded types store every canonical value with `MIN(T) <= num <= MAX(T)` and `1 <= den <= MAX(T)`; for `InfInt` the components must be finite (asserted), and InfInt's infinity sentinel is never a rational value.

### Construction and Conversion

| Feature | Contract |
|---|---|
| `Rational()`, `Rational(T n, T d = 1)` | Default `0/1`. `d != 0` (asserted); the reduced value must fit `T` (asserted; e.g. `Frac(1, LLONG_MIN)` fails, `Frac(2, LLONG_MIN) = -1/2^62` fits); without assertions an unrepresentable or zero-denominator pair becomes `0/1`. The gcd runs on unsigned magnitudes, so minima are safe. Integer operands of the arithmetic operators and comparisons convert through this constructor. |
| `Rational(I n)` (InfInt only) | Every integral `I` through 128 bits, so `Rational<InfInt> r = 5` and `r + 1` compile (InfInt's own constructor is a user-defined conversion). |
| `explicit Rational(const Rational<U> &o)` | Value-preserving conversion between the three `T`; no gcd (the value stays reduced). Narrowing asserts that both components fit (`0/1` without assertions). |
| Floating arguments | Deleted: `Frac(0.5)`, `Frac(1, 2.5)`, `x + 0.5` and `x == 0.5` do not compile (they would truncate); `fromDouble` is the exact path. |
| `Rational::raw(n, d)` | `d > 0` (asserted; `0/1` without assertions) and `gcd(n, d) = 1` (the caller's guarantee, not checked: checking would cost the gcd that `raw` exists to skip). |
| `Rational::fromDouble(long double x)` | `x` finite (asserted); the exact dyadic value `m 2^e` (a `double` argument converts exactly). For `lng` and `lll` the value must fit (asserted: `0.1` is `3602879701896397/2^55` and fits `Frac`, `1e-30` does not). |
| `normalize()` | Restores the canonical form of `num/den` with `den != 0`, under the constructor's rules. |
| `num`, `den`, `sign()`, `isInteger()` | Public fields; `sign()` is `-1`, `0` or `1`; `isInteger()` is `den == 1`. |

### Arithmetic and Comparison

| Feature | Contract |
|---|---|
| `tryAdd(x, y, res)`, `trySub(x, y, res)` | True iff the exact sum or difference fits `T` (always for `InfInt`), then stored in `res`; `res` is unchanged on false and may alias `x` or `y`. Knuth's algorithm (Arithmetic Justification): a false status means only that the reduced result does not fit. |
| `tryMul(x, y, res)`, `tryDiv(x, y, res)` | Same status contract. Cross-cancelled: `g1 = gcd(a, d)`, `g2 = gcd(c, b)`, result `((a/g1)(c/g2)) / ((b/g2)(d/g1))`, already reduced, so the checked products overflow exactly when the result does not fit. `tryDiv` swaps the divisor's components; a zero divisor asserts (false without assertions). Division by `MIN(T)` works when the quotient fits (`MIN / MIN = 1`). |
| `+=`, `-=`, `*=`, `/=`, `+`, `-`, `*`, `/` | The try forms with an asserted status: overflow is a precondition violation, never undefined behaviour (the products use `__builtin_mul_overflow` on unsigned magnitudes; the result is unchanged under `NDEBUG`). Self-aliasing is allowed. |
| unary `+`, unary `-`, `abs(x)`, `inv(x)` | Exact; `-x` and `abs(x)` assert `num != MIN(T)`; `inv` asserts `x != 0` and that `1/x` fits (`inv(MIN)` does not). |
| `pow(x, e)` | Any `lng` exponent (`LLONG_MIN` included); `e < 0` inverts and asserts `x != 0`; `pow(0, 0) = 1`. Because `num` and `den` are coprime, `num^\|e\| / den^\|e\|` is reduced; the result must fit (asserted; square-and-multiply on magnitudes stops at the first overflow, so the cost stays O(log e) word products). |
| `<=>`, `==` | Exact order: for `lng` the signed 128-bit cross products directly; otherwise signs first, then `\|a\| d` against `\|c\| b` one width up (128-bit products for `lng`, 256-bit products from four 64-bit multiplies for `lll`, InfInt products), never overflowing. Mixed integer operands convert through the constructor. |
| `trunc`, `floor`, `ceil`, `round` | Return `T`: truncation, floor, ceiling and rounding half away from zero (`round(5/2) = 3`, `round(-5/2) = -3`, as `std::round`). Each fits `T` because its magnitude is at most `\|num\|`. |
| `fracPart(x)` | `x - floor(x)` in `[0, 1)`, through `raw` (the remainder stays coprime to `den`). |

`Rational<InfInt>` costs the InfInt gcd per operation; long sums of InfInt rationals are dominated by gcds, as in GMP.

### Floating, Text and Modular Conversion

| Feature | Contract |
|---|---|
| `toDouble()`, `toLongDouble()` | Each rounds the exact value once to nearest, ties to even, at its own precision (53 bits; `long double` 64 on x86-64, 113 on aarch64), including subnormal results and overflow to infinity (`InfInt` only; bounded values lie in `[2^-127, 2^127]`); `toDouble` is not `double(toLongDouble())`, which can round twice (both kept: [duplicates.md](../../00-Guidelines/23-Sweep%20Ledgers/duplicates.md), Keeps, the C05/C06 row of 2026-10-17). For `long double` the x87 precision must be the default 64 bits, as on Linux and MinGW-w64. Construction: Arithmetic Justification. |
| `read(string_view s, uint base = 10)` | `base` in `[2, 36]` (asserted; clamped otherwise). Grammar: optional sign, then `p/q` (digit strings, no signs or points inside), or digits with at most one radix point (`5`, `5.`, `.5`, `-2.25`) and, in base 10 only, an exponent `e`/`E`, optional sign, decimal digits (`1.5e-3`, `7E+2`); letters are digits from base 11 on, either case, so `e` is a digit in bases 15 and above. The value is exact. Rejections and the bounded rule follow the table. |
| `toString(uint base = 10)` | `p` or `p/q`, uppercase digits, `-` for negatives; `read` accepts the output in the same base. |
| `toDecimal(int k)` | `k >= 0` (asserted): the integer part, a point and exactly `k` digits (no point for `k = 0`), rounded half away from zero like `round`; a value that rounds to zero prints without a sign (`-1/1000` at `k = 2` is `0.00`). Digits come from ten modular additions per digit, so no intermediate exceeds `2 den`; cost O(k) word operations (InfInt operations for `InfInt`). |
| `toFloat<F>()` | The shared implementation of the two conversions; it rounds correctly for any IEEE binary `F` (`float` too). |
| `toMod<Mint>()` | `num * den^-1` in any modular type with an integral constructor through 128 bits and `/` (`ModInt`, `ModInt64`, `DynModInt`, `DynModInt64`, the minis); `den` must be a unit modulo `Mint::mod()` (the modular type's `/` asserts it). `InfInt` components are reduced modulo `Mint::mod()` first. |
| `>>`, `<<` | `>>` reads one whitespace-delimited token through `read` in base 10 (failbit and no change when malformed; end of input leaves the value unchanged); `<<` writes `toString()`. InfInt's `SetBase` does not apply. |
| `std::hash<Rational<T>>` | Combines `std::hash<T>` of the canonical components (boost `hash_combine` mixing); equal values hash equally. |

`read` returns false and leaves the value unchanged for:

- malformed text or a zero denominator;
- a power of the base outside `[-2^31, 2^31)` after the radix-point shift and the removal of trailing zeros;
- a value that does not fit `T`;
- for `lng` and `lll`, a `p`, `q` or significand (all digits without trailing zeros) that exceeds the unsigned type of `T`'s width.

A negative power first cancels each prime of the base from the significand, so only the reduced denominator must fit: `512e-20` is `1/195312500000000000` and `0.5000000000000000000000` is `1/2` in `Frac`, while `1e-19` fails there and reads in `Rational<lll>`; `1000...0/1000...0` with 40 digits each is read only by `Rational<InfInt>`. For `InfInt` the power is formed exactly, at a cost of O(M(\|e\|)) time and O(\|e\|) memory (`1e2147483647` builds a 7-billion-bit integer, as Python's `Fraction` does).

### Arithmetic Justification

**Addition.** `tryAdd` and `trySub` follow Knuth (TAOCP 4.5.1, GMP `mpq_add`): `g = gcd(b, d)`; if `g = 1` the result is `(a d ± c b) / (b d)`, else `t = a (d/g) ± c (b/g)`, `g2 = gcd(t mod g, g)` and the result is `(t / g2) / ((b/g) (d/g2))`, which is reduced. The cross sum `t` is computed one width up (`ulll` for `lng`, a (high, low) pair of `ulll` for `lll`) with signs on unsigned magnitudes, so cancellation of an intermediate above 2^127 is exact.

**Floating conversion.** When both components of a bounded `T` fit the mantissa, one IEEE division of the exact operands rounds once. Otherwise `Q = floor(\|num\| 2^s / den)` with `s = min(MANT + 1 - e, 1 - EMIN)` for `e = bitLength(\|num\|) - bitLength(den)`, so `Q` has `MANT + 1` or `MANT + 2` bits (fewer for subnormals) and the dropped part is one or two bits plus a sticky remainder bit; the integer `round(Q / 2^k)` with `k` in {1, 2} times `2^(s - k)` is exact in the target type. The quotient uses native 128-bit division for `lng`, a 256-by-128 shift-subtract loop for `lll` when the shifted numerator exceeds 128 bits, and InfInt division otherwise.

### rational_detail Kernels

`mulW`, `addW`, `subW`, `shlW`, `divW`, `narrowW`, `low128`, `bitLen`, `gcdM` take magnitudes: for `ulng` the wide type is `ulll`, for `ulll` a `(high, low)` pair of `ulll` (`mulW` from four 64-bit products, `divW` by a divisor below 2^127 natively when the high word is zero, else the high word natively and the low word by a 128-step shift-subtract loop), and for any other type (InfInt) the type's own operators, `divMod`, `bitLength` and ADL `gcd`. They are internal helpers, not API.

### Boundedness without Assertions

Under `NDEBUG` every violated precondition stays bounded and free of undefined behaviour: overflowing arithmetic leaves the left operand unchanged, the constructor and the narrowing conversion map unrepresentable values and zero denominators to `0/1`, `raw` with `d <= 0` returns `0/1`, `inv(0)` and `pow(0, -k)` return `0/1`, bases are clamped, and `read` rejects powers outside `[-2^31, 2^31)` before forming them (for `lng` and `lll` the checked power stops at the first overflow).

### Operation Decisions

- Adopted from the 2026-10-17 sweep ([00-sources.md](00-sources.md)): `toMod` (Nyaan `to_mint`, FLINT `fmpq_mod_fmpz`), `raw` (Nyaan `raw`, maspypy's coprime flag), the converting constructor (Boost), `trySub` and `tryDiv` (`tryAdd(a, -b)` fails when `b.num` is the minimum), `toDecimal` (Python `format`; requested 2026-10-17 with decimal input).
- Decided 2026-10-17 ([duplicates.md](../../00-Guidelines/23-Sweep%20Ledgers/duplicates.md)): `toDouble` beside `toLongDouble`, `read`/`toString` with a base beside the streams; `parse` became `read`, the name InfInt uses.
- Not adopted, with reasons:
  - `height`, a rational `gcd`, `%`/`divMod` of rationals and `mulPow2`: rare; `num`/`den` and the operators express them.
  - `limitDenominator`/best approximation, mediant, Stern–Brocot, continued fractions, simplest-between and fraction binary search: Mathematics `020-continued_fraction.hpp` owns them.
  - `floorDiv`/`ceilDiv`: Mathematics `001-mod_arithmetic.hpp`.
  - Exact `sqrt`: no catalog has it; integer roots are Mathematics `021-integer_roots.hpp` and InfInt.
  - `numerator()`/`denominator()`, comparison and arithmetic with integers, `min`/`max`, `++`/`--`, `operator bool`/`!`, `isOne`, `addmul`/`submul`, `as_integer_ratio`: the fields, the converting constructor and `std::` algorithms already say the same.
  - A `den == 0` infinity: rationals exclude infinity ([00-notes.md](00-notes.md)).

## Feature-to-Test Map

`96-Local Testing/01-Core/11-rational_tester.py` builds `11-rational_tester.cpp` with the second translation unit `11-rational_tester_tu.cpp` (every `T`) as optimized (`-O2 -DNDEBUG`), checked (`-O1 -g -D_GLIBCXX_ASSERTIONS`) and, from full mode, ASan/UBSan (`-O1 -fsanitize=address,undefined`, quarantine capped at 64 MB) programs, all with `-Wall -Wextra -Wshadow -Wconversion -Werror`. Every run also runs the driver's compile steps (header alone without InfInt, `999-all`, five compile-fail checks, the `Poly<Frac>` consumer). It runs the self-tests and streams the `--protocol` cases for `Rational<lng>`, `Rational<lll>` and `Rational<InfInt>` against Python's `fractions.Fraction` and exact integer models.

| Feature | Verification (self-test; protocol command) |
|---|---|
| Constructors and normalization (negative denominators, zero, `MIN/MIN`, `2/MIN`), `normalize` after a direct edit, `raw`, converting constructors in all six directions (only fitting values for narrowing), InfInt's integral constructor | identities; `nm` (pairs scaled by -6 to 3^39 and 2^69), `rw`, `cv` |
| `tryAdd`, `trySub`, `tryMul`, `tryDiv` (exact status against `fits(T, exact)`, operators against the try forms, the result unchanged after every false status, aliasing), bounds at `MAX`, `MIN`, `-1 - MAX`, `MIN / MIN`; constructed sums whose cross sum overflows the width before a large `gcd(t, g)` cancels it (`lll`: above 2^128, the 256-bit `mulW`/`divW` path) | identities; `ar` |
| `<=>`, `==` with mixed signs, equal values and cross products above 2^127 (`lll`) and 2^64 (`lng`); a sort of 3000 `Frac` against an independent 128-bit cross-product comparator | identities; `ar` |
| unary `-`, `abs`, `inv` (minimum and zero excluded by the protocol, asserted in probes), `sign`, `isInteger`, `floor`, `ceil`, `trunc`, `round` (ties both signs), `fracPart`, hash of a renormalized copy, unary `+` | `un` |
| `pow` with exponents -9 to 40 (results that fit), `0^0`, `LLONG_MIN` exponent, the minimum to the first power | identities; `pw` |
| `toDouble`, `toLongDouble`: an exact Python rounding model (checked against `float(Fraction)` for every case) over random values, 16,000-bit denominators (long double subnormals), 2^-1100 (double subnormals and zero), 2000-bit numerators (infinity), signed zero; fixed boundaries: 2^16384 and the largest long double, its rounding tie, 3^10400 and its inverse, `2^1024 - 2^970` (rounds to infinity) and `2^1024 - 2^971` (largest double), 2^-1075 (tie to zero), `3 / 2^1076`, ±`2^-16446` | `fl` |
| `fromDouble` from hexadecimal `double` (53-bit odd mantissas, exponents -140..79, -1100..999 for InfInt) and `long double` (64-bit mantissas, exponents 5000 and -9000 outside double range) literals | `fd` |
| `read`: canonical and scaled `p/q` in bases 2, 7, 10, 16, 36; radix-point forms with signs, empty integer or fraction parts and trailing zeros; base-10 exponents; 36 edge strings (empty, lone signs and points, two points, `1e`, `e5`, `1/`, `/2`, `1/0`, `1//2`, `1/-2`, `--1`, `1e5.5`, `1.5/2`, `0x10`, `inf`, `1e+`, `5.`, `-.5`, `+3/6`, `1e3` in base 16, `0e999999999`, `1e2147483648`, `0e-2147483648`, `3e-2147483649`, 40 trailing zeros, 40-digit `p/q`, `512e-20`, `2^-20` in decimal, `1e-19`, `1e-38`, base-2 fractions of 2^-31 and 2^-65); the self-tests add the prime cancellation in `Frac`; the model applies the bounded rule and is checked against `Fraction(s)` for every base-10 `InfInt` case | `rd` |
| `toString` in bases 2, 3, 8, 10, 16, 36; `toDecimal` with `k` in {0, 1, 2, 5, 17, 40} and carries into a new digit (`9.999` at 2, `-9.9995` at 3, `19/2` at 0), unsigned zero | identities; `ts`, `dc` |
| `toMod` for `mint`, `ModInt61`, `ModIntMini<1000000007>` and `DynModInt64` modulo 10^12 (composite), nonunits excluded | identities; `md` |
| Streams (`p/q`, decimal with exponent, failbit on `0.5/2`, end of input), `std::hash` with `unordered_set` | identities |
| Preconditions under the checked build (19 `--invalid` cases: zero denominator, unrepresentable constructor, `raw` denominator, `inv` of 0 and of the minimum, `pow(0, -1)`, `pow` overflow, division by zero, `+` and `*` overflow, unary minus and `abs` of the minimum, `fromDouble` of NaN and of an unrepresentable value, bases 37 and 1, `toDecimal(-1)`, a narrowing conversion, an InfInt sentinel) | `--invalid` |
| Header alone without InfInt (`Frac`, `Rational<lll>`), two translation units, `999-all`; compile-fail checks (floating constructor, floating second argument, floating operand, floating comparison, `Rational<int>`); `Poly<Frac>` product, `divMod`, `eval` and `deriv` against hand results | the driver's compile steps; `otherUnit` |

Quick runs 150 values per type (about 6,300 protocol cases), full 1500 per type plus the sanitizer build (61,409 Python-oracle cases and 47 self-test checks per configuration and 19 probes, 2026-10-17), stress 5000 per type per `--rounds` seed.

Records of 2026-10-17, quick mode: the quick corpus executed every line of the header under gcov, and each of 13 hand-seeded faults (tie rule of `round`, the sticky bit, the `g2` cancellation, the sign of `<=>` for negatives, trailing-zero stripping, the decimal carry digit, the minimum's range check, the 128-bit shift, the last bit of the 256-bit division, the high word of the 256-bit product, the carry of the 256-bit sum, the guard bit of `s`, the native remainder) failed the suite.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run; compile limits in `96-Local Testing/Docs/00-parallel.md`), all PASS. Times are compile + run in seconds; peaks in MB.

| Command | Optimized | Checked | Sanitized | Pre-flight quick peak | Peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 0.1 + 13.0 | 0.2 + 13.2 | 48.5 + 13.6 | 1019 | 715 |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 0.3 + 23.3 | 0.3 + 22.7 | 86.6 + 23.4 | 1048 | 752 |
| `python3 '96-Local Testing/01-run.py' --mode quick` | 102.7 + 2.3 | 94.2 + 2.5 | — | — | 1016 |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 0.1 + 8.5 | 0.1 + 7.7 | 30.3 + 3.1 | 994 | 717 |

2026-11-22 (`/finish C03`, rerun on the committed `07-modint.hpp`, [07-modint.md](07-modint.md#commands-and-results)): `python3 '96-Local Testing/01-Core/11-rational_tester.py' --mode quick --seed 1` passed, 2 configurations, 26 s.

Checks of 2026-10-17 (GCC 16.2.1, Intel Core i9-11900H), the latest run of each:

```bash
python3 '96-Local Testing/01-Core/11-rational_tester.py' --mode quick --seed 11                  # PASS, 2 configurations, 6,327 Python-oracle cases each, 46 s, MEMORY peak=524MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/11-rational_tester.py' --mode full --seed 20261017             # PASS, 3 configurations, 61,409 Python-oracle cases and 47 self-test checks each, 19 probes, 124 s, MEMORY peak=683MB cap=4096MB oom_kills=0
CXX=g++-14 python3 '96-Local Testing/01-Core/11-rational_tester.py' --mode full --seed 20261017   # PASS, the same counts, 139 s, MEMORY peak=687MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/11-rational_tester.py' --mode stress --seed 7 --rounds 2       # PASS, seeds 7 and 8: 204,475 and 204,509 cases per optimized and checked run, sanitized full 61,397 and 61,504, 136 s, MEMORY peak=685MB cap=4096MB oom_kills=0
python3 '96-Local Testing/03-consistency.py' --braces 01-Core/11-rational.hpp '96-Local Testing/01-Core/11-rational_tester.cpp' '96-Local Testing/01-Core/11-rational_tester_tu.cpp' '96-Local Testing/01-Core/11-rational_benchmark.cpp'   # no violations
python3 '96-Local Testing/02-integration.py'                                                     # PASS, 149 standalone/aggregate headers, scalar and AVX2 multi-TU, workspace, MEMORY peak=650MB
python3 '96-Local Testing/03-consistency.py'                                                     # no errors
```

## Benchmarks

Command: `python3 '96-Local Testing/01-Core/11-rational_benchmark.py' --output '96-Local Testing/01-Core/11-rational_benchmark.jsonl'` (driver `11-rational_benchmark.cpp`; 2026-10-17, 3 min). Conditions: 11th Gen Intel Core i9-11900H, GCC 16.2.1, `-std=gnu++20 -O2 -DNDEBUG -march=x86-64`, seed 20261017, uniform operands of the stated bit sizes, medians of 9 runs (3 for sorts, 5 for InfInt); other worktrees ran test suites at the same time. `naive` is the usual unchecked contest fraction (full 128-bit cross products and one `std::gcd`); its results are compared with Rational's before the record is written, and it is not exact on overflow.

| T | Operation | Operand bits | Rational ns/op | Naive ns/op |
|---|---|---|---|---|
| lng | add | 8 | 36.5 | 72.1 |
| lng | mul | 8 | 51.2 | 66.7 |
| lng | sort | 8 | 89.8 | 81.6 |
| lng | toDouble | 8 | 6.5 | 1.2 |
| lng | add | 20 | 75.0 | 166.3 |
| lng | mul | 20 | 123.4 | 159.6 |
| lng | sort | 20 | 90.8 | 86.2 |
| lng | toDouble | 20 | 6.4 | 1.2 |
| lng | add | 30 | 103.0 | 239.5 |
| lng | mul | 30 | 178.5 | 232.4 |
| lng | sort | 30 | 94.2 | 86.2 |
| lng | toDouble | 30 | 6.4 | 1.1 |
| lll | tryAdd | 40 | 190.7 | — |
| lll | compare | 40 | 9.7 | — |
| lll | toDouble | 40 | 11.0 | — |
| lll | tryAdd | 60 | 262.4 | — |
| lll | compare | 60 | 9.3 | — |
| lll | toDouble | 60 | 29.5 | — |
| lll | tryAdd | 120 | 672.1 | — |
| lll | compare | 120 | 9.1 | — |
| lll | toDouble | 120 | 570.1 | — |
| InfInt | add | 256 | 2924.4 | — |
| InfInt | add | 2048 | 51076.3 | — |

Knuth's addition is about twice as fast as the textbook full cross product (smaller gcds), and the cross-cancelled product about 25% faster. Sorting runs within 10% of the unchecked 128-bit comparator. `toDouble` takes one IEEE division when both components fit the mantissa (6 ns; the naive `double(p) / double(q)` takes 1 ns but rounds twice for components above 2^53), and the 256-by-128-bit shift-subtract loop only for `lll` values whose shifted numerator exceeds 128 bits (570 ns at 120-bit operands). `Rational<lll>` additions of 120-bit operands mostly overflow and take the 256-bit path.

### Optimality Gap

Speed sweep of 2026-12-23 (`/speed-sweep 01-Core/11-rational.hpp`, scout; the first for this header, commit e5b6962):

- No judge standing. No `97-Online Testing/src` source includes this header and none of Library Checker's 256 problems puts a rational type on its hot path: `rational_approximation` and `stern_brocot_tree` are integer continued-fraction tasks of Mathematics `020-continued_fraction.hpp`, and `minimum_enclosing_circle` builds one `Rational<InfInt>` per answer. There are therefore no leaders, no regenerated tests and no tests commit. The secondary rankings give no ruler either ([00-sources.md](00-sources.md#fetched-2026-12-23-speed-sweep)): Kattis Rational Arithmetic is the one candidate problem (four operations on fractions of components below 10^9; listed runtimes 0.00–0.01 s, no sources, outside `07-judge.py`).
- Rulers instead of leaders: GMP 6.3.0 `mpq` (linked, measured on the same operands) and the unchecked contest fraction; FLINT `fmpq`, Boost.Rational, CPython `fractions`, libstdc++ and libgcc and six contest libraries by reading.
- Local side: i9-11900H, GCC 15.3 (`g++-15 -std=gnu++20 -O2 -DNDEBUG -march=x86-64`), seed 20261017 and the operand generator of the benchmark above, 200,000 operations per pass (50,000 for `lll`, 20,000 and 2,000 for InfInt), the minimum over two runs of the minimum of nine passes (five for InfInt), each run alone on the machine. A `-march=native` build of the ruler gave the same ratios within 15%, except the unchecked `toDouble` (1.0 ns) and the InfInt 2048-bit rows (ours 32.5 and 50.4 µs, 2.2 and 2.1 times `mpq`).
- Who measured what: the drivers are scratch files of the main session (not kept in the repository), every result of ours checked against `mpq`'s; `@speedscout` read the rulers' sources through fetch summaries and ran nothing.

Ruler rows, ns per operation. `Reference` is the unchecked form that is exact on these operands: the 128-bit cross product with one 128-bit gcd for `add`, `mul` and `ctor(p, q)`; a plain store for `ctor(k)`; `p + k q` without a gcd for `x + k`; one 64-bit gcd for `x * k`; one gcd of the numerator sum for equal denominators; `double(p) / double(q)` for `toDouble`. `Gap` is ours over the faster of the two; `mpq_get_d` truncates, so it is no ruler for the rounding of `toDouble`.

| T | Operation | Bits | Ours | `mpq` | Reference | Gap |
|---|---|---|---|---|---|---|
| lng | add | 8 / 20 / 30 | 32.6 / 64.8 / 89.6 | 74.1 / 78.1 / 93.1 | 60.1 / 145.6 / 212.9 | 0.54 / 0.83 / 0.96 |
| lng | mul | 8 / 20 / 30 | 42.0 / 104.5 / 154.2 | 78.9 / 115.3 / 144.1 | 55.8 / 129.5 / 198.1 | 0.75 / 0.91 / 1.07 |
| lng | compare | 8 / 20 / 30 | 1.1 / 1.0 / 1.0 | 20.0 / 21.0 / 20.2 | 1.0 / 1.0 / 1.0 | 1.1 / 1.0 / 1.0 |
| lng | toDouble | 8 / 20 / 30 | 4.9 / 5.0 / 5.1 | — | 2.1 / 2.1 / 2.2 | 2.3 / 2.4 / 2.3 |
| lng | `Frac(p, q)`, unreduced | 8 / 20 / 30 | 26.1 / 58.7 / 79.0 | 30.7 / 46.3 / 60.5 | 38.7 / 83.0 / 116.5 | 0.85 / 1.27 / 1.31 |
| lng | `Frac(k)` | 8 / 20 / 30 | 12.9 / 20.6 / 26.6 | 3.5 / 3.8 / 3.6 | 0.5 / 0.5 / 0.5 | 26 / 41 / 53 |
| lng | `x + k` | 8 / 20 / 30 | 33.5 / 48.9 / 60.6 | 54.0 / 48.0 / 42.2 | 0.8 / 0.7 / 0.9 | 42 / 70 / 67 |
| lng | `x * k` | 8 / 20 / 30 | 37.5 / 84.4 / 119.9 | 71.0 / 95.6 / 88.7 | 20.2 / 50.6 / 71.5 | 1.9 / 1.7 / 1.7 |
| lng | add, equal denominators | 8 / 20 / 30 | 36.5 / 65.1 / 94.5 | 77.4 / 96.8 / 113.4 | 36.4 / 81.6 / 120.6 | 1.0 / 0.80 / 0.83 |
| lll | tryAdd | 40 / 60 / 120 | 160.9 / 228.2 / 576.5 | 104.3 / 128.8 / 263.6 | — | 1.5 / 1.8 / 2.2 |
| lll | tryMul | 40 / 60 / 120 | 267.3 / 419.3 / 794.7 | 162.4 / 212.6 / 480.8 | — | 1.6 / 2.0 / 1.7 |
| lll | compare | 40 / 60 / 120 | 8.7 / 8.5 / 8.1 | 14.3 / 13.9 / 14.1 | — | 0.61 / 0.61 / 0.57 |
| lll | toDouble | 40 / 60 / 120 | 9.5 / 23.9 / 464.0 | 25.9 / 22.6 / 40.1 (truncating) | — | 0.37 / 1.06 / 11.6 |
| InfInt | add | 256 / 2048 | 2331 / 38716 | 1186 / 12664 | — | 2.0 / 3.1 |
| InfInt | mul | 256 / 2048 | 4098 / 73510 | 2225 / 23522 | — | 1.8 / 3.1 |
| InfInt | compare | 256 / 2048 | 124 / 1586 | 49 / 1190 | — | 2.6 / 1.3 |

Every `lll` sum and product fits at 40 and 60 bits and none at 120, where ours returns false after the whole computation while `mpq` forms the full result.

Where our time goes (one run of the `-march=x86-64` build, the minimum of nine passes, each kernel behind a call; the shares against the rows above come from separate runs; its `-march=native` pass was not run and is the re-pass's last check: follow-up on C06, user decision 2026-12-23):

| Kernel, ns per call | 8 bits | 20 | 30 | 60 |
|---|---|---|---|---|
| `std::gcd<ulng>` of two reduced random denominators (`gcdM`, line 40) | 19.7 | 57.8 | 83.3 | 159.8 |
| The same by a scratch gcd that takes the minimum and the difference without a swap | 15.6 | 37.1 | 52.5 | 100.9 |
| `std::gcd<ulng>(k, 1)` | 10.9 | 18.5 | 23.8 | 41.8 |
| The scratch gcd on `(k, 1)` | 13.7 | 28.9 | 39.9 | 73.3 |
| `std::gcd<ulll>` on the 64-bit operands of the first row | 34.4 | 84.6 | 120.5 | 238.3 |
| One 64-bit or 128-bit division of these operands | 2.6 | 2.6 | 2.6 | 2.5 |

At 120 bits the 256-by-128 `divW` (lines 22–30) takes 469.6 ns per call, `std::gcd<ulll>` 459.5 and a 128-bit division by an 80-bit divisor 11.4. For InfInt, `gcd` takes 2153 ns at 256 bits and 40.6 µs at 2048 against `mpz_gcd`'s 1167 ns and 12.5 µs; a product 42.1 and 774 ns against 23.4 and 667; an exact division of a double-length dividend 146 and 1745 ns against `mpz_divexact`'s 50 and 497; a division by a gcd that is 1 (61% and 59% of the pairs) 25 and 70 ns.

Rulers (kernel; exactness):

| Ruler | Kernel | Exact |
|---|---|---|
| GMP `mpq` | Knuth addition with a coprime branch that divides nothing, cross-cancelled products, every division skipped on gcd 1; word gcd `mpn_gcd_11` (odd operands, minimum and absolute difference by masks, no data branch in the loop); comparison by signs, limb and bit counts before the products; `mpq_get_d` from two quotient limbs | exact integer, unbounded; `mpq_get_d` rounds toward zero |
| FLINT `fmpq` | small-operand paths in two words with branches for equal denominators (one gcd), a zero numerator and a denominator 1 (no gcd for addition, one for a product); `_fmpq_canonicalise` returns at once on denominator 1; `n_gcd` returns 1 at an odd part of 1, else GMP's `gcd_11` | exact integer, promotes to `mpz` |
| Boost.Rational | two gcds for addition, cross-cancelled products, integer `+=` as `num ± i den` without a gcd, comparison by continued-fraction expansion | add and subtract overflow silently |
| CPython `fractions` | `_add` with a `g == 1` fast path, else the second gcd against `g`; `_mul` cross-cancelled | exact integer, unbounded |
| libstdc++ `std::gcd` (ours) | Stein with a compare and swap per step; no exit for an operand 1; generic over the width, so 128-bit throughout for `ulll` | exact integer |
| libgcc `__udivmodti4` (ours for `lll`) | one Knuth D step for a divisor above 64 bits; quotient and remainder are separate calls | exact integer |
| Nyaan | equal denominators add numerators, else the full cross product and one gcd; constructor skips the gcd at `y == 1`; `binary_gcd` with selects instead of a swap | wraps on overflow |
| maspypy, ei1333, suisen, hitonanode, tko919 | cross products or cross-cancelling with `std::gcd` or Euclid; same-width comparisons | wrap on overflow |

Ranked causes, by the gap each explains:

1. Integer operands and a denominator of 1 (`Frac(k)` 26–53 times a store, `x + k` 42–70 times `p + k q`, `x * k` 1.7–1.9 times one gcd). `Rational(T n, T d = 1)` (line 51) runs `normalize` (line 163), whose `gcdM(|n|, 1)` costs 10.9–41.8 ns because libstdc++'s loop has no exit at 1; `addTo` then takes `gcdM(b, 1)` (line 227) and `mulTo` `gcdM(a, 1)` (line 242). FLINT, Nyaan and Boost branch on the denominator 1. No cost to the contract.
2. The word gcd kernel (every `lng` arithmetic row; `Frac(p, q)` 1.27–1.31 and `mul` at 30 bits 1.07 against `mpq`). One `std::gcd` of the denominators is 83 of the 90 ns of an addition at 30 bits; the swap-free scratch form is 1.3–1.6 times faster on random operands (52.5 against 83.3 ns at 30 bits) but slower on `(k, 1)`, so it needs cause 1's guard. `mpq`'s `Frac(p, q)` (60.5 ns with its division) bounds what `gcd_11`'s form reaches. Exact, identical results, scalar.
3. `Rational<lll>` runs the gcd 128 bits wide (tryAdd 1.5–2.2, tryMul 1.6–2.0 against `mpq`). `std::gcd<ulll>` costs 1.45–1.75 times the 64-bit call on operands that fit a word and 2.2–2.4 times the scratch form; no ruler narrows either (Nyaan's `binary_gcd128` stays wide). Entering the word kernel when both high words are zero, on entry and once the operands have shrunk, is exact.
4. The 256-by-128 shift-subtract loop (`toDouble` of `lll` at 120 bits 11.6 times `mpq`'s truncating conversion; `tryAdd` at 120 bits). One `divW` call is 470 ns, the whole of `toDouble`'s 464; `addTo` calls it twice when `g != 1` (line 232). Knuth's Algorithm D on 64-bit limbs (two 3-by-2 steps) is the exact alternative; its gain is unmeasured. A reciprocal (Möller–Granlund) does not pay, since each divisor is used once. Beside it, `addTo` can fail early with the same status: when the high half of `t` is at least `g`, `t / g2 >= t / g >= 2^128` (2^64 for `lng`) and `narrowW` (line 233) must fail, so both divisions can be skipped.
5. `Rational<InfInt>` (2.0–3.1 times `mpq`) is InfInt's `gcd`: 2153 of the 2331 ns of an addition at 256 bits and all of it at 2048 bits, 1.8 and 3.2 times `mpz_gcd` at 4 and 32 words. This is `09-infint.hpp` (C04), whose follow-up 2 covers only the recursive gcd of long operands: follow-up on C04 (user decision 2026-12-23). Its exact division (2.9 and 3.5 times `mpz_divexact`) and 4-word product (1.8 times, the `compare` gap at 256 bits) are smaller parts.
6. `toDouble` of `lng` on the one-division path (2.3 times the reference, 4.7 under `-march=native`): two unsigned conversions, two bit widths and a sign multiply (line 180) where `F(num) / F(den)` on the signed components is bit-identical once both magnitudes fit the mantissa. At most 3 ns per call.
7. Divisions when a gcd is 1 (61% of random pairs) and the separate quotient and remainder of `divW`: `b / g`, `d / g`, `d / g2` (lines 227, 233), four in `mulTo` (line 243) and two in `normalize`. Each is 2.6 ns for word operands, so at most 10 of the 42 ns of a product at 8 bits; 11.4 ns each at 120 bits; 25–70 ns for InfInt. GMP and CPython branch on gcd 1.

No gap, so the next package need not re-examine them: `lng` `<=>` (the reference's two widening products), addition of random fractions (ahead of `mpq` at every size), equal denominators (at or below both rulers; FLINT's one-gcd branch is unmeasured), `lll` comparison (ahead of `mpq`'s bit-length tests) and `lll` `toDouble` to 60 bits. Not compared, no ruler row: `read`, `toString`, `toDecimal`, `toMod`, `fromDouble`, `pow`. Not recommended: the full cross product with one gcd (Nyaan, tko919, hitonanode: slower here and without the exact overflow status), same-width comparisons (wrap), comparison by continued fractions (Boost, suisen: more divisions than a widening product) and `mpq_get_d`'s truncation.

Targets, the times of the best exact ruler per row (ns):

| Row | Now | Target | Ruler |
|---|---|---|---|
| `Frac(k)` | 12.9 / 20.6 / 26.6 | 3.5 or less | `mpq_set_si`; a plain store is 0.5 |
| `x + k` | 33.5 / 48.9 / 60.6 | below 42 at every size; the checked `p + k q` is unmeasured | `mpq` at 30 bits; the unchecked form is 0.8 |
| `x * k` | 37.5 / 84.4 / 119.9 | 20.2 / 50.6 / 71.5 | one 64-bit gcd |
| `Frac(p, q)` | 26.1 / 58.7 / 79.0 | 26.1 / 46.3 / 60.5 | `mpq_canonicalize` |
| lng mul at 30 bits | 154.2 | 144.1 | `mpq_mul` |
| lng toDouble | 4.9–5.1 | 2.1–2.2 | signed one-division form |
| lll tryAdd | 160.9 / 228.2 / 576.5 | 104.3 / 128.8 / 263.6 | `mpq_add` |
| lll tryMul | 267.3 / 419.3 / 794.7 | 162.4 / 212.6 / 480.8 | `mpq_mul` |
| lll toDouble at 120 bits | 464.0 | 40 (truncating; the correctly rounded cost is unmeasured) | `mpq_get_d` |
| InfInt add, mul | 2331 / 38716, 4098 / 73510 | 1186 / 12664, 2225 / 23522 | `mpq`; C04's `gcd` |

The targets of causes 1 to 4, 6 and 7 are filed for the re-pass: follow-up on C06 (user decision 2026-12-23).

Verify runs:

| Date | Commit | Problem | Local max ms | Judge max ms | Rank | Best leader ms |
|---|---|---|---|---|---|---|

## Sources

GMP `mpq` and FLINT `fmpq` (canonical form, Knuth addition, cross-cancelled products, exact conversion), Python `fractions` (grammar of decimal and exponent input, `__round__`, `__format__`), Boost.Rational (converting constructor), and the Nyaan, maspypy, ei1333, suisen, hitonanode and tko919 rational headers; the full list with URLs is in [00-sources.md](00-sources.md).

## Limits and Handoffs

- `19-poly.hpp`: `Poly<Frac>` compiles and its product, `divMod`, `eval` and `deriv` match hand results (this tester's consumer step); overflow in `Frac` coefficients asserts. C20 adds Rational coefficients to Poly's row with Poly-suite tests (user decision 2026-11-22) ([19-poly.md](19-poly.md#limits-and-handoffs)).
- `toFloat<F>()` is a public member the row does not name; `03-cpp.md` (API Contracts, Access) puts it after `protected:`: follow-up on C06.
- C06's re-pass writes its Optimization Candidates table (user decision 2026-11-22).

## Aliases

Search aliases (SUP24, grab --find): fraction, 分数类, 有理数, 分数运算, 有理数取模, 小数转分数.

## History

- 2026-10-17: C06 new header, tester and benchmark verified; 13 seeded faults caught; the review's findings (NDEBUG narrowing, unsupported `T`, floating arguments, doc bounds, test gaps) fixed, the base-prime cancellation in `read` and the `lng` comparison and `toDouble` fast paths added; full suites passed on g++ and g++-14, two stress rounds passed.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30): the `long double` model follows the target's format; quick passed on x86-64 and aarch64 under qemu-user, full on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases; no code or test change.
- 2026-11-08: SUP24, at the user's request, added `fraction` to the search aliases for a held-out corpus query the search missed (`00-search.md`, How Well the Search Finds Rows); no code or test change.
- 2026-11-10: SUP25 test speed: builds moved to the shared ccache `Builder`, compile limit raised; inputs and checks unchanged; the runs above passed.
- 2026-11-22: `/finish C03` reran the quick suite on the committed `05-modint.hpp`; passed.
- 2026-12-23: speed sweep (scout), the first for this header: no judge problem uses a rational type, so GMP `mpq` and the unchecked fraction are the rulers; ahead of `mpq` on random `lng` fractions and comparisons, behind on integer operands (`Frac(k)` 13–27 ns against a store), `Rational<lll>` arithmetic (1.5–2.2 times), `lll` `toDouble` at 120 bits (464 against 40 ns) and `Rational<InfInt>` (2–3 times, InfInt's `gcd`) (Optimality Gap).
