# 002-customhash.hpp — Evidence

`002-customhash.hpp` (batch MI01, package MI01) provides seeded SplitMix64 hashing for scalars, 128-bit integers, pointers, strings, pairs, tuples and ordered ranges, with the `safe_unordered_map`, `safe_unordered_set` and `safe_gp_hash_table` aliases. Dependency: C01 (template).

## Contracts

### Scope

The row covers one seeded hash for hash-table keys and the container aliases over it. Zobrist, vector, multiset and FKS hashing belong to the planned row `019-hash_families.hpp`, open-addressing maps and sets to Data Structures `061-hashmap.hpp` ([00-notes.md](00-notes.md)). The Contest profile requires no benchmark here: each operation is one algorithm, with no reduction backend and no dispatch threshold, and no speed claim is made.

### CustomHash, safe_unordered_map, safe_unordered_set, safe_gp_hash_table

- Seed: `CustomHash()` copies the inline process seed `CustomHash::rnd`, formed from clock ticks xor the address of a function-local static in its initializing lambda (GCC 14 rejects taking `&rnd` inside its own initializer); this gives variation, not secret entropy. `CustomHash(ulng)` gives a reproducible seed. Hash values replay on x86-64 Linux; string chunks use the platform's little-endian representation. Keep the seed fixed while a container holds keys; copies and rehashes retain it.
- Scalars: `splitMix64` (Vigna's increment and finalizer) is a bijection of 64-bit words, so distinct 64-bit values never collide for a fixed seed. 128-bit keys mix both words. Enums and values convertible to `ulng` hash their conversion, which must be defined and must map equal values equally (no NaN or out-of-range floating conversions; fractional values collide after truncation).
- Text: `string`, `string_view` and NUL-terminated character arrays hash their bytes, including embedded NUL in explicit-length views. Chunks are read with `memcpy`, so unaligned buffers are valid, and the tail is zero-padded before the length is mixed. Pointer variables (`char *` and function pointers included) hash their address without dereferencing; `nullptr` is supported.
- Composites: `pair`, `tuple` and const-iterable input ranges mix child hashes in order; tuples and ranges also mix their length. Equality must respect the visited order, so an unordered container is never a key.
- Cost: O(1) for scalars, O(L) for strings, O(k) for composites with `k` recursively visited elements; O(nesting depth) stack and O(1) stored state.
- Guarantee: no universal or cryptographic collision bound; a known seed permits collision construction. The containers keep exact key equality, so collisions cost time, never correctness: expected O(1) table operations can degrade to O(n) each.
- `safe_gp_hash_table<K, V>` is `__gnu_pbds::gp_hash_table<K, V, CustomHash>` (open addressing, linear probing, power-of-two sizes). `safe_gp_hash_table<K, V>(CustomHash(seed))` gives a reproducible seed. Under `-D_GLIBCXX_DEBUG`, PB-DS revalidates every key after each operation (roughly quartic total work), so debug-mode stress runs must not use it.

Correctness: SplitMix64 composes invertible steps (addition modulo 2^64, xorshift-right, multiplication by odd constants).

## Feature-to-Test Map

| Feature | Verification |
|---|---|
| SplitMix, scalars, 128-bit, combine | Arbitrary-precision Python fixtures, boundary and random values, inverse-mixer round trip, 128-bit high-word regression, scalar injectivity sample |
| Conversions, enums, copies and seeds | Signed and unsigned extrema, scoped enum, bool, custom conversion, valid floats and signed zero, copy/move and the fixed process seed |
| Pointers and strings | Pointee mutation, distinct addresses with equal values, typed, void, null and function pointers, C-string pointer versus array; lengths across every 8-byte boundary, empty, binary, high-byte, NUL and unaligned buffers, Python byte-order oracle |
| Pairs, tuples, ranges and container aliases | Pair-collision regression; empty and nested tuples; vector, list, forward-list, array, span and vector-bool; seeded `safe_unordered_map` against `std::map`; binary-string set and seed lifetime across rehash |
| `safe_gp_hash_table` | 100,000 seeded insert/erase operations (40 under `_GLIBCXX_DEBUG`) on keys including `INT64_MIN + [0, 2000]`, compared with `std::map` on erase results, final contents and the stored seed; default-seed pair keys |
| Header and linkage | Each tester includes only its header; an optimized two-TU test in both link orders checks early hash values, the shared seed address and the global `Random` address. Package integration owns the aggregates. |

Modes: quick runs the optimized and checked builds with smaller hash dictionaries. Full adds ASan/UBSan, 100,000 C++ hash operations and 25,682 hash oracle cases per configuration. Stress raises the C++ workloads to 500,000 hash operations. The tester has no assertion probes.

## Commands and Results

Conditions: AMD Ryzen AI 9 HX 370, Linux x86-64 under WSL2, beside another session, GNU++20, `-Wall -Wextra -Wconversion -Werror`, CPython 3.14.4, GCC 16.0.1 20260322 (experimental, Ubuntu's `g++`) and GCC 14.3.0 (`CXX=g++-14`), clang 21.1.8 with llvm-cov; builds made by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>).

`python3 '96-Local Testing/07-checks.py' MI01 --jobs 5`, 2026-12-22 (seed 1; the header is unchanged since 2026-10-09):

| Stage | Result |
|---|---|
| `002-customhash full g++` | PASS, 3 configurations, each with 25,682 exact Python hash cases and 100,000 map, set and `gp_hash_table` cases; both two-TU link orders; `MEMORY peak=1020MB` |
| `002-customhash full g++-14` | PASS, the same counts, `MEMORY peak=1061MB` |
| `002-customhash stress` | PASS, 3 configurations, 150,682 hash cases, 500,000 container cases, `MEMORY peak=213MB` |
| `002-customhash coverage` | PASS, record below |
| extraction `ops`, `testers`, `lite` | PASS: 6 operations in 4 extractions on g++ and g++-14, the tester's quick run on the extracted build, none of 7 names over 88 lines |
| quick runs of the testers that include either MI01 header | PASS |
| `integration` | PASS, 221 standalone and aggregate headers, in a rerun with the Windows ABI part skipped; the first run failed in that part, on `01-Core/07-modint.hpp` under Ubuntu's mingw-w64 GCC 13.2, below the GCC 14 floor (follow-up on SUP18) |
| `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-22, header blob `31925ea12373`): every branch took both outcomes. gcov counted no execution of lines 8 to 10, the initializer of `rnd`: a compiler artifact of code that runs at static initialization, since the seed is nonzero at run time and the tester checks its address and lifetime. The exact commands are those `07-checks.py --coverage 06-Miscellaneous/002-customhash.hpp` prints.

## Sources

- Sebastiano Vigna, [*splitmix64.c*](https://prng.di.unimi.it/splitmix64.c), public domain: the constants and finalizer match the header (2026-09-27).
- Completeness sweep 2026-10-07 (`@researcher`): [KACTL HashMap.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/data-structures/HashMap.h) motivated the `gp_hash_table` alias; the sweep's random sources are listed in [001-random.md](001-random.md).
- `OLD/algorithms.cpp` lines 872–933, read in full for legacy accounting: every retained public name is in the active header.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 哈希表, 无序关联式容器, 自定义哈希, 防卡哈希, 哈希函数, 防哈希攻击.

## History

- 2026-09-27: MI01 first verification; full and stress passed.
- 2026-10-07: MI01 re-audit added `safe_gp_hash_table`, fixed 3 findings and moved contracts out of code comments; full, stress and integration passed.
- 2026-10-09: DS49 fixed the process seed initializer for GCC 14; full passed on g++ 16.2.1 and g++-14 14.4.1.
- 2026-10-12: MI01 prune run (header unchanged); full passed on g++ and g++-14.
- 2026-11-07: SUP24 added Chinese search aliases (OI Wiki page titles and common names of the row's operations, Simplified plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 moved the builds to the shared runner `_00_contest_runner.py` and its ccache `Builder`, with warnings `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: MI01 limits recheck (follow-up 1): the scope, the benchmark note and the hash guarantees stand in Contracts, leaving no open limit; header and tests unchanged; full suite passed on g++ and g++-14, stress passed, with the coverage run.
