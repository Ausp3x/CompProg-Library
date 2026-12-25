# 08-modintmini.hpp — Evidence

C16 owns `08-modintmini.hpp`, the compact modular-integer mini (`00-Guidelines/01-principles.md`, Profiles, Core mini; user decision 2026-12-19): one static struct `modintmini_detail::Static<W, MOD>` and one dynamic struct `modintmini_detail::Dynamic<W, ID>`, each templated on its word `W` (`uint` or `ulng`), sharing the helpers of `modintmini_detail`. The public names are aliases: `ModIntMini<MOD>` and `ModInt64Mini<MOD>` (static, `MOD > 0`), `DynModIntMini<ID = 0>` and `DynModInt64Mini<ID = 0>` (dynamic), and `mintmini = ModIntMini<998244353>`, which coexists with the full `mint` of `07-modint.hpp`. The header includes `01-template.hpp` alone.

## Contracts

### `ModIntMini`, `ModInt64Mini`, `DynModIntMini`, `DynModInt64Mini`

The 32-bit types support every modulus `1 <= m <= 2^32 - 1` and the 64-bit types every modulus `1 <= m <= 2^64 - 1`. A value stores one canonical residue `n` in `[0, m)` of type `Word`; a direct write to `n` must keep it canonical. Every operation shared with the full types of `07-modint.hpp` gives identical results, except in two stream cases that the compact `<<` and `>>` accept (user decision 2026-12-19):

- Under a locale that groups digits, `<<` groups them, where the full type's plain path does not.
- Under a locale that classes digits or signs as white space, `>>` delimits its token as `is >> std::string` does, where the full type's parser does not.

The tester compares both types on every case but the stream tokens and six static moduli (Feature-to-Test Map).

| Operation | Contract |
|---|---|
| Default and integer construction | Default zero. Every native signed or unsigned integer, `bool` and the signed and unsigned 128-bit types normalize to `[0, m)`; floating point is rejected. A signed source up to 64 bits reduces its magnitude in 64 bits and negates the remainder, so no 128-bit division runs; a 128-bit source takes one 128-bit remainder. Assignment from an integer goes through a constructed temporary. |
| `mod()`, `val()`, `raw(a)` | The modulus, the canonical residue, and the value with residue `a`; `raw` requires `a < mod()` and asserts it. |
| Unary `+ -`, binary and compound `+ - * /` | Exact modular arithmetic over the whole modulus range; compound forms return `*this` and allow self-aliasing; integer operands of either side convert through the constructor. Division requires a unit divisor and asserts it (through `inv`). |
| `==`, `!=` | Equality of residues of the same type; C++20 rewrites `!=`. No conversion between types, widths or IDs. |
| `tryInv(a, out)`, `inv(a)` | Extended Euclid on the word. `tryInv` returns false for a non-unit and leaves `out` unchanged; `a` and `out` may alias. `inv` asserts a unit. Composite moduli are supported. |
| `pow(a, e)` | Every native integer exponent and the 128-bit types. A negative exponent requires a unit base and inverts it first; signed minima convert to their magnitude without overflow. |
| `is >> a` | Reads one token as `is >> std::string` delimits it (the stream's `skipws`, `width()` and tie apply) and accepts an optional `+` or `-` followed by one or more decimal digits of any length, reduced modulo `mod()`. Any other token, or no token, sets `failbit` and leaves `a` unchanged; the token is consumed either way. |
| `os << a` | Writes exactly what `os << a.val()` writes in every stream state. The full types write ungrouped digits on their plain path under a locale that groups digits ([07-modint.md](07-modint.md#streams)); the mini applies the grouping, as `os << val()` does. |
| Dynamic `setMod(m)` | Requires `m >= 1` and asserts it; without assertions `setMod(0)` divides by zero, which ends the program on x86. O(1). The default modulus is 998244353. |

`tryInv`, `inv`, `pow` and the operators are hidden friends found by argument-dependent lookup. Every static operation but the streams supports constant evaluation, the Montgomery power being skipped there (Algorithms and Cost); the dynamic types promise none. Under modulus one the only value is zero, its inverse is zero (`gcd(0, 1) = 1`) and `pow(0, 0) == 0`, the full types' zero-ring convention.

Each exact width and ID of a dynamic type has its own `inline constinit` modulus and reciprocal, separate from the full types and shared across translation units; they are initialized before dynamic global initialization, so only the order of user `setMod` calls matters. Every `setMod`, even to the same modulus, invalidates existing values, which may only be overwritten or discarded; nothing tags or checks them. Setup and arithmetic follow the single-threaded baseline.

Not provided until C17 brings the minis to parity with the full row ([00-notes.md](00-notes.md#reduction-and-modular-types)): the Montgomery-form types, primality flags and detection, square roots, batch inversion, integer casts, truthiness and `!`, ordering, and increment and decrement. They narrow neither the arithmetic domain nor the division semantics.

### Debug View

`debugView(a, out)` is the printing hook of `03-cpp.md` (Printing), a hidden friend of both structs which only debug code instantiates and which is no operation of the row (user decision 2026-12-12). Its text and its bound are those of the full types, apart from the digit grouping of `<<` above ([07-modint.md](07-modint.md#debug-view) holds the proof): `val()`, and beside it the one fraction `p/q` in lowest terms that equals the value, with `|p| <= b`, `1 <= q <= b`, `q` a unit and `b` the largest integer up to 1000 with `2 b^2 < mod()`. Under 998244353 it gives `499122177 (1/2)`, `427819008 (-3/7)` and `998244352 (-1)`; a value up to `b`, or one without such a fraction, stands alone.

- The hook gives `out` a closure that returns the pair of the value and the modulus, and `modintmini_detail::operator<<(os, f)`, which both structs share, writes the text. The operator takes only a type callable without arguments whose result is exactly `pair<ulng, ulng>`, and argument-dependent lookup finds it for the closures of this namespace.
- Cost: O(log(mod())) divisions, and up to 1000 steps to find `b` under a modulus below 2,000,001.

### `modintmini_detail`

Internal helpers, no public API: the concept `Integer` (the native integers and the 128-bit types), `norm` (construction), `inverse` (extended Euclid), `powMont` (the Montgomery power), `power` (the shared `pow`) and `read` (stream input), the stream operator of the hooks (Debug View), and the protected `Dynamic::mul` (the dynamic product).

### Extraction

The installed header includes `01-template.hpp` for the standard headers and the aliases. A solution takes one type through `grab` (`09-Contest Testing/10-grab.py`), which copies the alias with the struct and helpers it uses; `05-extraction.py ops` compiles each operation's extraction (Commands and Results). The tester compiles the header's body, without its `#pragma` and `#include` lines, after the template alone and runs all four types there. The earlier contract of four independently copyable structs ended with the two-struct layout (user decision 2026-12-19).

### Algorithms and Cost

Construction, `+ - *`, `raw`, access, equality and `setMod` take O(1) word operations; the inverse and division O(log(m)); a power O(1 + log(|e| + 1)) products, plus an O(log(m)) inverse for a negative exponent; stream input O(d) for a token of `d` characters, output O(digits). A value is one word; a dynamic context holds one modulus and one 64-bit reciprocal per width and ID; nothing allocates but the token string of `>>`.

- Static products are one double-width product and a remainder by the constant modulus: for 32-bit words a 64-bit remainder, which the compiler reduces to multiplications, and for 64-bit words a 128-bit remainder, which GCC compiles to a call of `__umodti3`.
- Dynamic 32-bit products use the stored reciprocal `ceil(2^64 / m) mod 2^64` (zero for `m = 1` by design). For canonical `a, b`, `x = a * b < m^2 < 2^64`; the high word of `x * reciprocal` is `floor(x / m)` or one more, its product with `m` fits 64 bits, and one correction gives the canonical remainder. The zero ring has only `x = 0`. Dynamic 64-bit products take the unsigned 128-bit remainder.
- Powers run the binary method on the struct's own product. A 64-bit modulus that is odd and at least `2^32`, with an exponent of at least 8 outside constant evaluation, runs `powMont` instead: `ni = m^(-1) mod 2^64` by five Newton steps, the base converted by one Montgomery product with `2^128 mod m`, and the accumulator kept in plain form, since a Montgomery product of a plain value and a converted one is plain, so the result needs no conversion back. Each product returns `h - l` plus `m` on a borrow, canonical for canonical inputs; `m > 1` keeps the starting accumulator `1` canonical. The result is the same residue the binary method gives.
- Addition compares before the arithmetic, so a full word cannot overflow. Subtraction wraps and adds the modulus under a borrow mask, `n - b + (m & (0 - (n < b)))`, exact in the word's modular arithmetic; written as a select, GCC compiles the dynamic form to a branch that mispredicts on random operands. Euclid's cofactors stay below the modulus in magnitude: signed 64-bit cofactors suffice for 32-bit moduli and signed 128-bit ones for 64-bit moduli. A failed inverse writes nothing.
- Stream input accumulates digits in one 128-bit word `r`, reducing modulo `m` whenever `r >= 2^120`, so `10 * r + 9 < 2^124` never overflows, and once at the end.

## Feature-to-Test Map

The [test entry](<../../96-Local Testing/01-Core/08-modintmini_tester.py>) checks the four types against an independent Python integer oracle in the optimized `-O3 -DNDEBUG`, checked `-O1 -D_GLIBCXX_ASSERTIONS` and ASan/UBSan scalar builds, and, in every mode but the coverage run (below), against the full types of `07-modint.hpp` on every case but the stream tokens and six static moduli (257, 65537, 10^9 + 7, 2^31 + 1, 10^18, 10^18 + 3), whose full types would add their compile-time tables to every build (Python alone checks those). The header has no ISA-specific code; integration and the benchmark also build it with AVX2 and BMI2.

| Feature | Verification |
|---|---|
| Construction, assignment, `raw`, access, equality | Every native signed minimum and unsigned maximum, 128-bit sources, `bool`, default, copy, move and self assignment, integer operands on both sides; `int`, `lng`, `uint` and `ulng` sources (bounds, neighbours of the modulus, two random values) constructed natively under every small ring and boundary modulus, static and dynamic (operation `C`; the random dynamic moduli take none); Python remainders |
| Arithmetic, inverse and division | Exhaustive static rings 1–16 and dynamic rings 1–48, the boundary moduli 17, 97, 257, 65537, 998244353, 10^9 + 7, 2^31 - 1, 2^31, 2^31 + 1, 2^32 - 5, 2^32 - 1 and, for 64-bit words, 2^32, 10^18, 10^18 + 3, 2^61 - 1, 2^63 - 1, 2^63, 2^64 - 2^32 + 1, 2^64 - 59, 2^64 - 1; 512 random pairs per large modulus and 300 random moduli per dynamic width; inverses of 20,000 random and 4,096 boundary operands under dynamic and static moduli, each unit checked by its product |
| Aliasing and failure | Compound operators return the same reference, self-arithmetic, aliased inverse output, unchanged output on a non-unit, the zero ring |
| Powers and constant evaluation | Signed and unsigned exponents through 128 bits, minima and maxima, zero, negative units, the Montgomery threshold's neighbours 7–9, the full type's thresholds' neighbours 63–65, 511–513 and 65535–65537, `m - 1`, `m`, `m + 1`, `2m + 3`, `2^64 + m`; every power computed twice and compared; static assertions, among them powers under the odd moduli `2^64 - 59` and `2^63 + 29` in constant evaluation, which takes the binary method; Python `pow` |
| Streams | Every signed value of the corpus in plain and explicitly signed form, `-0`, `+0`, `0007`, 45 nines with either sign, 10^30, and the failing tokens `-`, `+`, `12a`, `a12`, `1-2`, `--1`, `+-1`, `0x10`, `1e3`, `1.0`: the value or failure, an unchanged value on failure, exactly one token consumed, output equal to `std::to_string(val())`; the printed text of `T(-1) << ' ' << T(5) << ' ' << T(0)` under modulus 17, for each of the four types, against the literal `16 5 0`; empty and blank input failing with the value unchanged |
| `debugView` (printing hook, no operation) | `printings`: literal texts under 17, 998244353, `2^32 - 1` (a denominator that is no unit) and `2^64 - 59`, static and dynamic, with zero, values with and without a fraction, both signs, integers and denominators, and both sides of the bound 1000. The oracle operation `V`, under every modulus of the arithmetic row but the random dynamic ones: the text against a Python search over the denominators, for every residue of a modulus up to 128 and else for the values around the bound on both sides, the middle and 8 random residues; under those larger moduli also random fractions within the bound, expected back as written (8 in quick, 64 in full and 512 in stress mode); the dynamic types also under 127 to 129 and 1,999,999 to 2,000,001, where the bound first reaches 1000. Each text also equals the full type's, except under the six moduli Python alone checks, and `<<` of the same value stays the bare number |
| Dynamic lifecycle | Default modulus, changed and repeated `setMod` with stale values overwritten, separate state per ID, width and tier, default and custom globals in both link orders of two translation units |
| Preconditions and extraction | 18 assertion deaths in the checked build, both zero static moduli rejected under `NDEBUG`, the header's body compiled after the template alone with all four types run there; `05-extraction.py ops` extracts each operation with `grab` |
| Reduced contract | Compile-time absence of floating-point construction and exponents, conversions between types, widths and IDs, integer casts, truthiness and `!`, ordering, increments and decrements, primality, roots and batch inversion; presence of `>>` and `<<`; exact word widths |

Quick keeps every fixture, with dynamic rings through 24, 64 random pairs per large modulus and 40 random moduli per width, in the optimized and checked builds; stress extends dynamic rings to 96, random pairs to 4096 and random moduli to 3000 per width, in all three builds.

## Commands and Results

Latest runs, 2026-12-24, on header blob `a76d118576c0` and master `24a0e68` (Intel Core i9-11900H, GCC 16.2.1, 14.4.1 and 15.3.0, CPython 3.14.10 and 3.10.22). `python3 '96-Local Testing/07-checks.py' C16` passed 23 of 23 stages, the coverage stage skipped as printing only (below), with these runs among them; the Python 3.10 run was started by hand, and the benchmark is that of 2026-12-19:

```bash
python3 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode full --seed 1                  # PASS, 3 configurations, 248,124 cases each, peak 526 MB
CXX=g++-14 python3 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode full --seed 1       # PASS, 3 configurations, 248,124 cases each, peak 545 MB
python3 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode stress --seed 1                # PASS, 3 configurations, 1,308,548 cases each, peak 856 MB
python3.10 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode quick --seed 1              # PASS, 2 configurations, 71,423 cases each, 18 s
python3 '96-Local Testing/06-compare.py' same 01-Core/08-modintmini.hpp --printing                # PASS, the machine code record below
python3 '96-Local Testing/05-extraction.py' ops --mode full --filter 08-modintmini                # PASS
python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 08-modintmini            # PASS
python3 '96-Local Testing/02-integration.py' --sanitizers                                         # PASS, 236 headers
python3 '96-Local Testing/03-consistency.py'                                                      # PASS, and --braces on the header
python3 '96-Local Testing/01-Core/08-modintmini_benchmark.py' --seed 20261219 --repetitions 5 --milliseconds 1 --output '96-Local Testing/01-Core/08-modintmini_benchmark.jsonl'   # 2026-12-19: 10,608 measurements, all verified, 4 min
```

The quick modes of the consumers 07-modint, 09-infint, 10-infintmini, 11-rational, 19-poly, 20-polymini, 23-fastio, 000-monoids, 012-lazysegmenttree, 007-permutation and 013-knapsack passed. The extraction lists `unary +` and `unary -` as names that declare nothing and `modintmini_detail::Static` as a template no candidate argument instantiates, as it does for the full type's row.

The hooks added on 2026-12-24 left the machine code of every other function unchanged, so the coverage run of 2026-12-19 below still holds; its line numbers are those of its own header blob.

Machine code (2026-12-24, header blob `a76d118576c0`, base blob `9137898a6b57`): identical against 24a0e68590c9, 6 builds, 15013 functions identical, 0 printing functions differ, g++-15 15.3.0 -fno-inline

Memory (2026-12-19, follow-up 3 on C16, user decision 2026-12-19): the stress jobs reserve what full mode reserves, 800 MB sanitized and 600 MB otherwise, in place of the whole budget, from the peaks a stress run printed (an extracted copy's compile 375 MB, an oracle run 80 MB sanitized and 15 MB otherwise, the oracle's lines in the tester about 150 MB); all three stress jobs then ran at once with a peak of 744 MB. A compile reserves 2,200 MB sanitized, 1,800 checked and 1,400 optimized, from the peaks of GCC 14, 15 and 16 (2,032, 1,652 and 1,290 MB resident), with a 1,200 s limit, since one sanitized compile took 290 s beside eight others and 441 s in `07-checks.py`; `02-integration.py` reserves 2,624 MB for the sanitized build (scope peak 2,381 MB alone).

Coverage run (2026-12-19, header blob `9137898a6b57`; `05-testing.md`, Coverage), the stage `08-modintmini coverage` of `python3 '96-Local Testing/07-checks.py' C16`, run alone (PASS, 710 s):

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 78 lines with a counter in 21 builds, 2 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/01-Core/08-modintmini_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 21 binaries> -instr-profile=<merged>   # 38 branches, 6 with an outcome never taken
```

Under `CP_TEST_COVERAGE=1` the tester compiles with `MINI_ALONE`, so its agreement cases compare the mini with the Python oracle alone and the full types are never instantiated; the agreement runs in every other mode. With the full types, `-fkeep-inline-functions` emits and instruments every member of each full-type instance, and one instrumented build took over 3,600 s alone, against 62 s for the checked build without them. The coverage exclusions:

- Lines never executed: 51 (`Static::mod()`) and 53 (the static default constructor), which the compiler evaluates at compile time wherever they are called, and which the static assertions of `constantFixture` test (`mod()` directly, the default constructor through `raw` and `inv`).
- Branch outcomes never taken: the false outcome of `!std::is_constant_evaluated()` in `power` (line 32), which only constant evaluation takes and the static assertions on the powers under `2^64 - 59` and `2^63 + 29` test; and the failure paths of the assertions in `Static::raw`, `Static` `inv`, `setMod`, `Dynamic::raw` and `Dynamic` `inv` (lines 56, 84, 98, 104, 132), which the checked build's death tests take in processes that end before writing a profile.

Machine code (2026-12-25, header blob `528d854adb5b`, base blob `a76d118576c0`): identical against ed5217f1f54a, 6 builds, 3650 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

The [benchmark entry](<../../96-Local Testing/01-Core/08-modintmini_benchmark.py>) times the mini, the full type and the native double-width remainder on every main row (`05-testing.md`, Benchmarks): construction from `int` and `lng`, sums, differences and products in element-wise loops, dependent product chains, powers, inverses, divisions, and stream input and output. `96-Local Testing/01-Core/08-modintmini_benchmark.jsonl` (2026-12-19, seed 20261219) holds **10,608 checked measurements** in the scalar `-mno-avx2 -mno-bmi2` build (the full type without ISA flags) and the AVX2/BMI2 build, both `g++ -O3 -DNDEBUG`, with source hashes, commands, host and seed. Each workload doubles its iteration count to at least 1 ms and records the median of five repetitions; every result is checked against exact remainder arithmetic before it is timed. Element-wise rows run at lengths 1, 8, 256, 1024, 2048 and 4096 (construction, inverses, divisions and streams at 1024, 2048 and 4096), chains at 8 to 4096, and powers on 4096 distinct bases at exponents 0, 1, 7, 511–513, 65535–65537, 2^127 and 2^128 - 1, under moduli 1, 1024, 998244353, 2^32 - 5, 2^32 - 1 (32-bit) and 1, 998244353, 2^61 - 1, 2^63, 2^64 - 59, 2^64 - 2, 2^64 - 1 (64-bit), static and dynamic.

Scaling: each element-wise row grows linearly in n, as O(n) predicts: the median time ratio per doubling is 2.00 to 2.13 per family, and 2.40 for differences only because their 64-bit rows run about 30% faster per element at n = 1024 than at 256, 2048 and 4096 (0.50–0.58 against 0.78–0.85 ns).

Speed-ups (`01-principles.md`, Profiles, Core mini), measured with `python3 '96-Local Testing/06-compare.py' run '96-Local Testing/01-Core/08-modintmini_compare.cpp'` and one `--side` per copy of the header without one speed-up or with a neighbouring threshold, `--only` the working header and those copies, `--against work`: cycle and instruction counters, `g++-15 -O2` in the scalar, AVX2/BMI2/FMA and aligned (`-falign-functions=64 -falign-loops=32`) builds, three passes, exclusive reservation, 4096 random operands per row. The [rig](<../../96-Local Testing/01-Core/08-modintmini_compare.cpp>) times 22 rows (sums, differences and products in loops, a dependent chain, division, inverse, powers with exponents in each octave from 1 to 511 and of 30 and 64 bits, construction from random-sign and nonnegative `lng` and from `int`, stream input and output) under the static and dynamic moduli 998244353 (32- and 64-bit words), `2^32 - 5`, `2^64 - 59`, `2^63 + 29` and 10^18. Ratios are the copy's cycles over the header's, over the three builds:

```text
Comparison: 2026-12-19, rig 96-Local Testing/01-Core/08-modintmini_compare.cpp be3880fa9668, base 839ab1653ea7, headers 01-template.hpp 0d43b1c0d688 08-modintmini.hpp 9137898a6b57, g++-15 15.3.0, CPU 11th Gen Intel(R) Core(TM) i9-11900H @ 2.50GHz, 3 passes, 264 rows, 169 losing over 3%.
```

| Speed-up | Lines | Gain on main rows | Slower rows |
|---|---|---|---|
| Construction without the 128-bit remainder (`norm`) | 2 | construction from random-sign `lng` 1.44–1.56 times under dynamic moduli and static moduli below `2^63`, and from `int` 1.50–1.56 times under dynamic moduli and static moduli below `2^31`; from nonnegative `lng` 3.07–3.36 times under static moduli below `2^63`; equal elsewhere | none |
| Montgomery power (`powMont`) for odd 64-bit moduli of at least `2^32`, exponents of at least 8 | 8 | static moduli: 1.15–1.20 times at exponents 8–15, 1.22–1.38 times at 16–511, 1.47–1.49 times at 30 bits, 1.62–1.64 times at 64 bits; dynamic moduli: 1.01–1.02 times at 8–15, 1.08–1.31 times at 16–511, 1.45–1.46 times at 30 bits, 1.61–1.62 times at 64 bits | exponents 2 to 7 under those moduli, which take the binary method behind the dispatch: up to 10% under the static `2^64 - 59`, 12% in the aligned build (3 to 4 cycles and 6 to 8 instructions per call), at most 3% under `2^63 + 29` and under dynamic moduli, kept as an exception to the 3% bound (user decision 2026-12-19); three rows faster without it by 3–12% have equal or higher instruction counts without it (placement) |
| Dynamic 32-bit reciprocal product (`Dynamic::mul`) | 8 | modulus 998244353 and `2^32 - 5`: products 2.54–2.61 times, chains 1.56 times, powers 1.21–2.00 times | none: the rows more than 3% faster without it have instruction counts within 0.4% (placement) |

The Montgomery threshold 8 was chosen on the same counters, with one rig row per exponent octave: with threshold 4, exponents 4 to 7 run 7–11% faster under static moduli but 7–11% slower under dynamic ones; with threshold 16, exponents 8 to 15 run 17–24% slower under static moduli; thresholds 32 to 512 give up the gains of each octave they exclude. Keeping `powMont` out of line recovers 5–9% at exponents 1 to 7 under `2^64 - 59` but makes the Montgomery rows up to 22% slower; marking the dispatch `[[likely]]` or `[[unlikely]]` makes power rows at small exponents up to 30% or 10% slower; all three were rejected (measured on the header before the reader and subtraction changes, which leave `power` unchanged). Two forms cost no line over the ones they replaced: the stream reader's 128-bit accumulator reads 1.20–1.24 times faster for 32-bit words and 1.34–1.46 times for 64-bit words than a division per digit, and the borrow-mask subtraction runs 5.86–6.03 times faster than the select under dynamic moduli (13.8 cycles and 0.48 mispredicted branches per element before, 2.3 cycles and none after) and 1.02–1.04 times under static ones. The earlier mini's dynamic `2^61 - 1` fold and power-of-two masks speed only rare operand classes, which are no main rows (`05-testing.md`, Benchmarks), so they are not kept; the full type keeps them.

Mini against the full type, scalar build, nanoseconds per element at n = 4096 (powers per power):

| Row | Static 998244353 | Dynamic 998244353 | Static `2^64 - 59` | Dynamic `2^64 - 59` |
|---|---|---|---|---|
| Construction from `lng` | 0.93 / 0.81 | 2.33 / 0.94 | 0.55 / 0.54 | 2.34 / 0.98 |
| Sums | 0.62 / 0.51 | 0.65 / 0.71 | 0.71 / 0.76 | 0.79 / 0.84 |
| Differences | 0.56 / 0.52 | 0.66 / 0.67 | 0.80 / 0.74 | 0.83 / 0.80 |
| Products | 0.73 / 0.73 | 0.92 / 0.98 | 2.33 / 1.62 | 2.40 / 2.02 |
| Chain | 2.53 / 2.57 | 3.10 / 3.17 | 4.91 / 4.18 | 4.88 / 4.36 |
| Inverses | 63.4 / 5.2 | 62.8 / 37.2 | 157.0 / 68.2 | 160.8 / 69.4 |
| Divisions | 63.3 / 6.0 | 63.7 / 39.4 | 170.4 / 70.2 | 168.5 / 74.8 |
| Stream input | 38.9 / 9.6 | 39.2 / 10.2 | 76.4 / 13.8 | 80.4 / 17.0 |
| Stream output | 28.6 / 9.3 | 29.0 / 9.3 | 44.8 / 11.0 | 45.3 / 11.3 |
| Power, exponent 65537 | 30.3 / 22.4 | 31.8 / 32.0 | 39.2 / 32.2 | 46.3 / 34.4 |
| Power, exponent `2^128 - 1` | 380.0 / 66.4 | 418.1 / 437.8 | 466.1 / 30.7 | 434.3 / 395.7 |

Each cell is mini / full. The rows ran beside another session's tests, which lengthened most by 5–9%; the ratios matched an earlier quiet run. Over the moduli other than 1, at n = 4096 in the scalar build, the medians of full time over mini time are:

- 1.00–1.05 for 32-bit products and chains;
- 0.93–1.00 for differences;
- 1.04–1.08 for sums, but 0.87 for static 32-bit sums, where the full type adds by inline assembly, which a mini may not use;
- 0.87–0.95 for construction under a static modulus.

The construction rows repeat the same 4096 random signs in every timed iteration, which the branch predictor partly learns, so their cells hold for predictable signs; the speed-up gains above come from the counter rig, which draws new operands for each row and times the mini alone. The full type is faster where it uses what the compact rule leaves to it: its inverse paths (inverses and divisions 1.7 to 12 times), exponent reduction under a static modulus (powers with huge exponents), its 64-bit products, construction under a dynamic modulus, and parsing and printing in the stream buffer (streams 3.1 to 5.5 times). A solution that needs those speeds names the full type (`using mint = ModInt<998244353>;`).

## Sources

Independently written; no external code or license-bearing text was copied. The arithmetic follows the algorithms justified in the C02 reduction evidence ([03-barrett.md](03-barrett.md), [05-montgomery.md](05-montgomery.md)) and the [C03 full modular evidence](07-modint.md).

| Inspected reference | Scope and use |
|---|---|
| [AtCoder modint documentation](https://raw.githubusercontent.com/atcoder/ac-library/master/document_en/modint.md), saved source inspected 2026-09-27 | Canonical construction, raw, arithmetic, inverse and dynamic-context API comparison. ACL's narrower dynamic modulus contract does not justify the full-word domains here. |
| [AtCoder internal math](https://raw.githubusercontent.com/atcoder/ac-library/master/atcoder/internal_math.hpp), `barrett` and `inv_gcd`, saved source inspected 2026-09-27 | Reciprocal quotient and correction, Euclidean cofactor invariants. ACL is CC0; no code copied. |
| [cp-algorithms: Modular Multiplicative Inverse](https://cp-algorithms.com/algebra/module-inverse.html), saved source inspected 2026-09-27 | Composite-modulus unit inverse and the rejection of prime-only inversion shortcuts. |
| Current `03-barrett.hpp`, `05-montgomery.hpp` and `07-modint.hpp` | Full-width carry argument, product domains, the Montgomery product and stream semantics. References, not dependencies. |

The 2026-10-07 sweep of minimal modints (KACTL, ACL, Nyaan, maspypy, ei1333, ecnerwala, Benq, cp-algorithms, OI Wiki) found no operation outside the documented reductions; see [00-sources.md](00-sources.md) and [00-notes.md](00-notes.md).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 取模类, 自动取模, 乘法逆元, 快速幂, 动态模数.

## History

- 2026-09-27: original C16 verification, full suite passed (176,384 cases per configuration); benchmark record.
- 2026-09-27: maintenance review, reduced-contract absence checks added, full suite passed.
- 2026-10-07: re-audit, 3 style findings fixed (closers, lambda form, missing complexity line), full suite passed on g++.
- 2026-10-07: full (seed 20260927, 176,384 cases per configuration, 85.61 s) passed; C16 stress round passed 1,044,573 cases per configuration.
- 2026-10-08: restyle (header unchanged), full suite passed on g++ and g++-14, integration and consistency passed.
- 2026-10-12: the 64-bit structs' per-call Montgomery power helper removed, the benchmark moved to 4096 distinct bases; full suites passed on g++ and g++-14 (176,644 cases per configuration).
- 2026-11-07: SUP24 added Chinese search aliases; no code or test change.
- 2026-11-10: SUP25 test speed: builds moved to the shared ccache `Builder`; every library-wide run passed.
- 2026-11-21: full and quick under CPython 3.10.22 passed as a consumer in C03's `/finish C03` chain; quick passed on the committed tree on 2026-11-22.
- 2026-12-14: C03's `/finish C03` verified the full type; this header unchanged. Full mode passed beside its final checks, and quick, full and stress mode passed under CPython 3.10.22.
- 2026-12-19: follow-ups 1 to 3: compact rewrite (user decision 2026-12-19; the four structs became aliases under the same names, no operation renamed or removed), `<<` and `>>` added, three speed-ups kept, threshold 8, tester and benchmark extended, package checks passed but the merge tester (follow-up on SUP47), coverage recorded.
- 2026-12-24: printing follow-up: the `debugView` hook of the full types added to the four types with its printing tests (user decision 2026-12-12), machine code of every other function unchanged; review, 2 text findings fixed; the package checks passed.
- 2026-12-25: SUP48: `g++-14` builds nothing sanitized any more (user decision 2026-12-24). The tester divided into five units took 179 s of full mode alone on the machine with an empty cache instead of 141 s, so it stays one unit.
