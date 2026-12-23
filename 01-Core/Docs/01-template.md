# 01-template.hpp — Evidence

`01-template.hpp` (package C01 with `02-debug.hpp`; see [02-debug.md](02-debug.md)) is the contest preamble: standard and PBDS includes, exact-width aliases, legacy macros, PBDS order-statistics aliases, finite sentinels and `chmin`/`chmax`. The rest of Core uses its width aliases.

## Contracts

### Platform and Includes

GNU C++20 on the compiler floor (`03-cpp.md`, Toolchain and Judges), on Linux and Windows (MinGW) x86-64, with standard and PBDS includes. The header sets no global ISA or floating-point flags and does no executable I/O initialization. The Windows contract rests on an argument: the header uses only PBDS, `__int128` and `<cstdint>` aliases, no `long` and no POSIX calls, and MinGW-w64 GCC 14 provides all of them.

### Width Aliases

`uint`, `lng`, `ulng`, `lll` and `ulll` have 32, 64, 64, 128 and 128 bits, checked independently against `uint32_t`, `int64_t`, `uint64_t`, `__int128_t` and `__uint128_t`.

### Constants and Macros

`INF32` and `INF64` are finite repeated-`0x3f` sentinels; they do not prevent arithmetic overflow. `fi`, `se` and `pb` keep their existing spelling.

### indexed_set, indexed_map

`indexed_set<T>` is a GNU PBDS red-black ordered unique set; `indexed_map<K, V>` is the same tree with a mapped type (`operator[]`, iterators to `pair<const K, V>`). Both order by `std::less`. `find_by_order(k)` returns end when k is out of range; `order_of_key(x)` counts the keys strictly below x. Duplicates are represented explicitly with pair keys. Insertion, erase, rank and select take O(log(n)); storage is O(n).

### chmin, chmax

One comparison; assignment only on strict improvement; the result says whether it assigned. Both arguments have the same type, whose comparison and assignment costs belong to T. A floating NaN never improves either operand. Both are constexpr when T permits.

### << (lll, ulll)

`os << x` writes an `lll` or `ulll` in decimal, a minus sign before a negative one, the whole 128-bit range included (the magnitude is taken in `ulll`, so the minimum `lll` does not overflow). It writes one string, so `setw`, `setfill` and `left` apply as to a number; `hex`, `oct` and `showpos` do not, and `internal` pads before the sign. `O(1)` time and memory, at most 40 characters.

It is a function template for exactly these two types: every other type streams as it did before, and a program that defines its own non-template `<<` for `__int128` still compiles and uses its own. One that defines its own as a template (the `enable_if` form some snippets take) is ambiguous with it and does not compile: it drops its own.

The two types have no associated namespace, so argument-dependent lookup never finds this `<<`: it is found by ordinary lookup from the place that prints. A namespace that declares a `<<` of its own hides it for code written inside that namespace, which then writes `using ::operator<<;` in it; the `friend` `<<` of a struct outside such a namespace keeps working when called from inside. Code inside `std` does not find it either, so `std::ostream_iterator<lll>` and an rvalue stream (`std::ostringstream() << x`) do not compile. No library namespace declares a namespace-scope `<<`.

### Comments

The header holds no comment but its motto line (`03-cpp.md`, Comments; `06-online.md`), and `03-consistency.py` rejects any other.

## Feature-to-Test Map

| Operation | Test | Oracle |
|---|---|---|
| Includes, width aliases | `01-template_tester.cpp::testAliases`; standalone and multiple-TU builds | Independent underlying-type assertions against the `<cstdint>`/`__int128` types |
| `INF32`, `INF64`, `fi`, `se`, `pb` | `testMacrosAndConstants` | Exact values, safe doubling, expanded field/insertion behavior |
| `indexed_set`, `indexed_map` | `testIndexedSet` | Empty/out-of-range, duplicates, pair keys, deletion, map overwrite, deterministic random histories against independent `std::set`/`std::map` iteration |
| `<<` of `lll` and `ulll` | `testWideOutput`: zero, one digit, trailing zeros, both ends of both ranges, `2^64`; width, fill and `left`; 20,000 random values of every magnitude and sign; an `int`-convertible struct, `char`, `bool` and `double` streaming as before; `static_assert`s that a namespace with its own `<<` does not see it, that one with `using ::operator<<;` does, and a `friend` `<<` holding both types called from the first | Literal texts; the digits read back by Horner; `std::to_string` on 64-bit values |
| `chmin`, `chmax` | `testChminChmax` | constexpr, boundaries, ties, self-alias, strings, counted custom operations, NaN |

Quick runs the optimized configuration with 500 random histories, full 5,000 histories per configuration, and stress the full configuration set with 30,000 histories at the requested seed. The fixed boundary tests run in every mode.

## Commands and Results

Harness: [`05-testing.md`](../../00-Guidelines/05-testing.md); flags `--mode` and `--seed` (or `CP_TEST_MODE`/`CP_TEST_SEED`). Every configuration builds with `-Wall -Wextra -Wshadow -Wconversion -Werror`: optimized `-O2 -DNDEBUG`; checked `-O0 -g -D_GLIBCXX_ASSERTIONS` (PBDS under `_GLIBCXX_DEBUG` is impractically slow); `-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -fno-pie -no-pie` with leak detection; and a standalone build.

SUP35 (2026-12-23; [00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results): the header holds its motto comment only and gained the `<<` of `lll` and `ulll`. Full mode passed on g++ (peak 744 MB) and g++-14 (765 MB), one stress round passed (527 MB), and `02-integration.py --sanitizers`, the extraction stages and the quick runs of every tester that includes the header passed.

Coverage run (2026-12-23, header blob `c549a2c36fd9`; `05-testing.md`, Coverage), the stage `01-template coverage` of that run:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/01-Core/01-template_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 7 lines with a counter in 1 build, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/01-Core/01-template_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <the binary> -instr-profile=<merged>   # header: 5 branches, none with an outcome never taken
```

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, run beside the other suites, build cache emptied before each cold run), all PASS:

| Command | Compiler | This suite | Memory peak |
|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` | GCC 16.2.1 | preflight quick peak 350 MB; optimized-NDEBUG 0.3 s compile + 0.1 s run, checked 8.0 s + 1.1 s, ASan-UBSan 20.0 s + 2.3 s | 727 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` | GCC 14.4.1 | preflight quick peak 362 MB; optimized-NDEBUG 0.2 s + 0.2 s, checked 14.8 s + 1.8 s, ASan-UBSan 31.5 s + 5.7 s | 753 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | GCC 16.2.1 | optimized-NDEBUG 11.8 s + 0.0 s | 353 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | GCC 16.2.1 | preflight quick peak 28 MB; optimized-NDEBUG 0.1 s + 0.4 s, checked 3.8 s + 3.3 s, ASan-UBSan 10.1 s + 8.9 s | 731 MB |

Restyle checks of 2026-10-08 (GCC 16.2.1 and GCC 14.4.1 (20260915), Linux x86-64), the latest run of each, all passed: no brace or comment-cap violations, integration and consistency without errors, Workspace regenerated unchanged.

```bash
python3 '96-Local Testing/03-consistency.py' --braces 01-Core/01-template.hpp 01-Core/02-debug.hpp 01-Core/21-bitset.hpp
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '97-Online Testing/03-workspace.py' && python3 '97-Online Testing/03-workspace.py' --check
```

## Sources

- `OLD/1-Core/01-template.hpp`: the feature and API reference; the active template keeps its aliases, helper names, PBDS alias, constants and macros.
- `OLD/algorithms.cpp` lines 1–30: its `all(x)`, `ral(x)` and narrowing `sze(x)` macros are superseded by explicit begin/end/rbegin/rend/size expressions and are not reintroduced.
- 2026-10-06 catalog sweep: [00-sources.md](00-sources.md); `indexed_map` follows KACTL OrderStatisticTree and hitonanode `pbds_map`; the items not adopted are in [00-notes.md](00-notes.md) (Template and Debug).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 平衡树, 缺省源, 万能头文件, 平板电视, 名次树, 比赛模板.

## History

- 2026-09-27: original C01 verification, full (seed 335597) and stress (seed 42) passed on GCC 16.2.1.
- 2026-09-27: integer/style maintenance, header unchanged, full suite passed.
- 2026-09-27: post-migration namespace review, header unchanged, quick suite, consistency and workspace check passed.
- 2026-10-06: re-audit, 2 findings fixed (Windows contract, tester braces), `indexed_map` added, full and stress passed on g++.
- 2026-10-06: re-audit, full (seed 335597) and stress (seed 1) passed on g++, closing-brace check and workspace check passed.
- 2026-10-06: closing-brace check passed; the bitset review's edge cases fixed ([21-bitset.md](21-bitset.md)).
- 2026-10-08: restyle, full suite (seed 20261008) passed on g++ and g++-14, integration, consistency and workspace check passed.
- 2026-11-07: SUP24 added Chinese search aliases; no code or test change.
- 2026-11-10: SUP25 test speed: builds moved to the shared ccache `Builder`; inputs and checks unchanged; the runs above passed.
- 2026-12-23: SUP35: the motto as the only comment, `<<` for `lll` and `ulll`; independent review, full suite passed on g++ and g++-14, stress passed, with the coverage run.
