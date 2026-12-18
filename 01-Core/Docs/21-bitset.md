# 21-bitset.hpp — Evidence

`21-bitset.hpp` provides `Bitset`, a runtime-length array of bits backed by contiguous 64-bit words (batch C15 of C15, after [C01](01-template.md)). It is independent of BitMatrix and has no runtime CPU dispatch. Arithmetic and indexing follow the GNU C++20 x86-64 contract of Linux and Windows/MinGW ([01-template.md](01-template.md#platform-and-includes)).

## Contracts

### Bitset

- `Bitset(n, value)` initializes exactly `n` bits. `Bitset(string_view)` reads a binary string, most significant bit first; the empty string is an empty set. `fromWords(n, words)` requires exactly `n / 64 + (n % 64 != 0)` words, least significant word first, and discards high padding bits. `toString()` and `blocks()` export these two layouts; the `debugString` ADL hook gives C01 debug formatting the binary string.
- `size`, `empty`, `clear`, `resize`, `pushBack`, `popBack`, copy, move and `swap` manage storage. Growth keeps existing bits and fills new bits with the supplied value; shrinking discards removed bits. Move leaves the source empty; self-move keeps it. Allocation failure propagates the standard allocation exception; lengths must be feasible for `vector<uint64_t>` on the host.
- `test(i)` and const indexing return a bit. Mutable indexing returns an assignable, copyable Boolean proxy with `flip`; copies alias the same bit, and proxy-to-proxy assignment copies the bit value. `set(i, value = true)`, `reset(i)`, `flip(i)` return the set itself; without arguments, `set`, `reset` and `flip` act on the whole set. Indexing requires `i < size`.
- `setRange(l, r, value)`, `resetRange`, `flipRange`, `rangeMask(n, l, r)` and `count(l, r)` take half-open ranges with `0 <= l <= r <= n`; empty ranges are valid. `count`, `any`, `none` and `all` consider exactly the logical bits; `all()` of the empty set is true.
- `findFirst`, `findLast`, `findNext(p)`, `findPrev(p)` return `size()` when no set bit exists. Next and previous are strict; `p <= size()` is required. `findNext(size())` is absent and `findPrev(size())` finds the last set bit. `findFrom(p)` is the inclusive scan: the first set bit at index `>= p`, `size()` when none; `p` in `[0, size()]` (asserted, `p > size()` is a precondition violation) and `findFrom(size())` is `size()`. `findFirst()` equals `findFrom(0)`, and `findNext(p)` equals `findFrom(p + 1)` for `p < size()`; all three stay separate operations. Mutation between repeated scans has ordinary current-value semantics.
- `&`, `|`, `^`, `-` (set difference), their compound assignments, `~`, `intersects`, `isSubsetOf`, `countAnd`, `countOr` and `countXor` work on packed words and require equal lengths. Equality is defined for unequal lengths too and is false then; C++20 supplies `!=`.
- `<<`, `>>` and the compound shifts keep the length, shift toward higher or lower bit indices and zero vacated positions. Every `size_t` amount is supported, `SIZE_MAX` included; an amount of at least the length gives zero. The mutating `rotateLeft` and `rotateRight` reduce modulo a nonzero length; on an empty set they do nothing.
- `combineShift<Op>(b, k, left = true)` applies assignment, AND, OR, XOR or AND-NOT (`Op::Assign`, `And`, `Or`, `Xor`, `AndNot`) without allocating a shifted temporary; `combine<Op>(b)` is its zero-shift case. The result is exactly `old_this OP shifted(old_b)` with equal lengths, self-aliasing included. Subset sum, for example, is `bits.combineShift<Bitset::Op::Or>(bits, weight)`.
- `combineRange<Op>(l, r, b, p = 0)` applies `this[l + j] OP= b[p + j]` for `j` in `[0, r - l)`; it requires `l <= r <= size()` and `p + (r - l) <= b.size()`, lengths may differ, bits outside `[l, r)` are untouched, and `b` may alias the receiver (its source range `[p, p + r - l)` is then copied first through `slice`, so original-value semantics hold at O(1 + (r - l) / 64) cost). `xorSuffix(i, b)` of other libraries is `combineRange<Op::Xor>(i, n, b, i)`. `slice(l, r)` returns a new `(r - l)`-bit set holding bits `[l, r)`.

The fields and the kernel helpers (`apply`, `applyVector`, `popcounts`, `countWords`, `shiftWords`, `range`, `countWith`) are public kernels reached through the operations above. External code must not mutate `n` or `a`, call unlisted kernels, or keep a mutable raw alias to storage. Every operation maintains `a.size() == ceil(n / 64)` and zero unused high bits. Bit proxies and block spans are invalidated by resize, clear, push, pop, assignment, move and swap, and kept by other bit mutations. There are no owning iterators or hidden caches; concurrent mutation is outside the contract. Every mutating operation supports self-aliasing.

### shiftWords

`dst[i] OP= word i of x shifted by s < 64` for `i` in `[0, words)`. Left reads `x[i]`, `x[i - 1]` descending; right reads `x[i]`, `x[i + 1]` ascending. The outer neighbour (`x[-1]` or `x[words]`) is read only when `s != 0`. Each group loads its sources before storing, so `dst` may overlap `x` in the direction of travel.

### Complexity and Correctness Argument

Let `W = ceil(n / 64)`. Bulk operations and scans take worst-case `O(W)` time; scans and Boolean predicates stop early when they can. Single-bit access, size, clear, swap and span access take constant time; range work `O(1 + (r - l) / 64)`. A growing resize takes worst-case `O(old W + new W)` when allocation moves the words; `pushBack` is amortized constant, shrinking and `popBack` constant. Text import and export take `O(n)`. Storage is `O(W)`; text export returns `O(n)` memory, copying operators and rotation use `O(W)` for the result or workspace, and fused mutations use constant workspace.

Bit position `i` is word `i/64`, offset `i%64`. Splitting each shift into whole-word displacement `d` and a residual `s` in `[0,63]` gives the two contributing words. The shared kernel `shiftWords<Op>(dst, x, words, s, left)` applies `dst[i] OP= x[i] << s | x[i-1] >> (64-s)` (left, descending) or `dst[i] OP= x[i] >> s | x[i+1] << (64-s)` (right, ascending) and reads the outer neighbour `x[-1]`/`x[words]` only when `s != 0`; a residual-zero branch avoids scalar shifts by 64. `combineShift` passes the interior words so that both neighbours exist and finishes the single boundary word (`a[d]` for left, `a[size-d-1]` for right) after the kernel, which preserves the descending/ascending order that self-aliasing needs. Each SIMD group loads all contributing source words before writing its four destinations, so the same proof applies to self-aliasing. `combineRange` masks its two edge words with guarded source reads (missing source words read as zero, which only affects masked-out bits because every in-range destination bit maps into `[p, p + r - l)`) and hands the fully-covered interior words to `shiftWords`; for interior words both source neighbours are in bounds because the lowest interior bit maps to a source position `>= p >= 0` and the highest to a position `< p + (r - l) <= b.n`. Aliased calls copy the source range first, so no read sees a modified word. Vacated words are cleared for assignment/AND, and skipped for OR/XOR/AND-NOT. Range count masks its two endpoint words and passes the complete interior words to the same scalar/AVX2 count kernel. All paths mask the last word after shifts, rotations and length-changing operations. Whole-word Boolean operations preserve zero padding. These invariants justify scans, count, equality and subset checks without inspecting storage past its end.

Word counts use division plus a remainder test, without overflowing `n + 63`. Shift amounts are compared against `n` before displacement arithmetic. Range masks handle 0 and 64 explicitly. Scan sentinels never collide with valid indices. The AVX2 popcount uses duplicated nibble tables, byte counts at most eight, and 64-bit SAD reductions, so there is no byte accumulator overflow.

### Optimization Scope

The baseline uses ordinary word arithmetic and `std::popcount` and needs no ISA flag. Under `__AVX2__` unaligned four-word kernels do the directional fused shifts and the nibble-table population counts, fused Boolean counts included; scalar tails handle every alignment and length. The kernels start at 16 words of kernel work: whole counts from 961 bits, fused shifts (whose count excludes the boundary word) from 1,025 bits with `k < 64`. Plain Boolean loops rely on compiler vectorization, because an explicit AVX2 loop measured slower (Benchmarks). FMA and floating-point flags do not affect exact bit operations. The compiler may emit BMI scan instructions when the caller enables them; the header requires neither BMI nor POPCNT.

Fixed-size `std::bitset` remains the compact alternative. Growable word append, formatted stream extraction, hashing and ordering, unset-bit scans and proxy compound assignment are not promised C15 features; they compose from the supported API. Succinct and dynamic rank/select are Data Structures rows 40 and 49 ([00-notes.md](00-notes.md#ownership-boundaries)); compressed (Roaring) bitmaps and sparse set representations have no owner. AVX-512 VPOPCNTDQ and Harley–Seal carry-save population count are alternative backends that are not implemented or claimed here; the header does not promise every ISA or every published popcount backend.

## Feature-to-Test Map

The independent byte-per-bit oracle lives in [21-bitset_tester.cpp](<../../96-Local Testing/01-Core/21-bitset_tester.cpp>), with the runnable [Python entry](<../../96-Local Testing/01-Core/21-bitset_tester.py>). Harness: [`05-testing.md`](../../00-Guidelines/05-testing.md); flags `--mode`, `--seed` (or `CP_TEST_MODE`/`CP_TEST_SEED`) and `--counts-only` (below).

| Public feature | Independent coverage |
|---|---|
| Construction, word/string import/export, debug hook, size/empty | Per-bit reconstruction, MSB-first strings, dirty imported padding, empty and exact/partial words, LOCAL debug across translation units. |
| Access/proxies, set/reset/flip, ranges and range masks | Exhaustive small patterns/ranges, first/last bits, all word boundaries, stable proxy assignment/flip and mutation histories. |
| Count/any/none/all, scans | Byte sums and independently scanned positions, empty/zero/all-one/sparse/random patterns, strict scan endpoints and sentinel. `findFrom(p)` is checked at every `p` in `[0, n]` of every pattern that `verify` scans (exhaustive, boundary and random history sets; byte-vector scan oracle) and in a focused group: the empty set, all-zero and all-one sets of 1/63/64/65/130/200 bits and single set bits at 0/7/62/63/64/65/100/127/128/129/`n - 1`, each at every `p` including `p == n`. |
| Boolean operators and compounds, complements, equality, subset/intersection and fused counts | Exhaustive input pairs through length six, byte Boolean oracles, all self-alias cases, unequal-size equality and checked preconditions. |
| Shifts/rotations and all five fused operations | Exhaustive tiny inputs, both directions, self/distinct source, 0/63/64/65/length/SIZE_MAX amounts, word/AVX2/dispatch neighbors and nonzero tails. |
| Resize, clear/reuse, push/pop, copy/move/swap | Shrink/regrow with both fill values, growth through multiple words, unchanged-size resize, source emptiness after move, self-copy/move/swap and randomized operation histories. |
| Preconditions | 35 separate assertion-death cases: access, malformed ranges/string/word count, scan positions (`findNext`, `findFrom`, `findPrev` past `size()`), empty pop, and every equal-size operation family, `combineRange` order/end/source/offset and `slice` order/end. |
| `slice` | Exhaustive all `(l, r)` for every pattern through length 4 (5 in stress); word-boundary `(l, r)` pairs (0/1/63/64/65/127/128/129/1023/1025 and random) on every boundary length and pattern; `a = a.slice(l, r)` in mutation histories; byte sub-vector oracle. |
| `combineRange<Op>` | Exhaustive receiver/source lengths through 4 (5 in stress) with every mask pair, every `(l, r, p)` and all five ops, plus every aliased `(l, r, p)`; boundary lengths with same-size, exact-length, longer (random or maximal offset) and aliased sources; histories ops 15 (foreign source) and 17 (aliased). Oracle: per-bit `bitOp` on byte vectors. Mutations that drop the last edge word, the AVX2 carry word or the aliasing copy all fail the quick suite. |
| `Reference` copy | Copy-constructed proxy flips the shared bit; `vector<Bitset::Reference>` element assignment copies bit values; `-Werror` build. |
| Debug integration | `Debug::to_string(a[0])` spells `true`/`false`; `Debug::to_string(a)` equals the binary string for every lifecycle length. |
| Kernels (`wordCount`, `lowMask`, `trim`, `apply`, `applyVector`, `load`, `store`, `popcounts`, `countWords`, `countWith`, `range<Op>`, `shiftWords`, `SIMD_WORDS`) | Through every public operation above in the scalar and AVX2 builds, including the 15/16/17-word dispatch neighbours of the count matrix and partial final words. |

Quick mode exhausts unary states through length three and fused pairs through length two, then checks small word boundaries and 8 × 60 mutation steps. Full exhausts unary states and pairs through length six (fused pairs through four), tests zero, one, alternating, boundary, random and sparse patterns through 8193 bits, and runs 32 × 180 history steps. Stress includes every full class, extends boundaries to 32769 bits and runs 96 × 500 history steps. Range tests enumerate every boundary-point pair through 513 bits and above that sample twelve pairs plus the whole range, which keeps the O(n) byte oracle within budget. The 16-word dispatch is covered on both sides and with partial final words.

A focused count regression matrix runs in every mode: whole, fused and range counts, the 15/16/17 interior-word dispatch boundaries with unaligned endpoints, and the value-producing operators. `--counts-only` runs only that group with the selected mode's builds; it does not rerun the whole corpus.

Builds, in every mode: optimized scalar (`-O3 -DNDEBUG -march=x86-64 -mno-avx -mno-avx2 -mno-popcnt`), checked scalar (`-O1 -g -D_GLIBCXX_ASSERTIONS`, same ISA floor) and optimized AVX2 (`-march=x86-64 -mavx2 -mpopcnt`). Full and stress add scalar and AVX2 sanitizer builds (`-O1 -g -D_GLIBCXX_ASSERTIONS -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie`; ASan, UBSan and LeakSanitizer), limited to 600 s (full) and 1,200 s (stress); the sanitized stress run takes about five minutes.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), all PASS. Times are compile + run in seconds; peaks in MB.

| Command | Optimized scalar | Checked scalar | Optimized AVX2+POPCNT | Sanitized scalar | Sanitized AVX2+POPCNT | Pre-flight quick peak | Peak |
|---|---|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 0.1 + 10.0 | 0.2 + 14.2 | 0.1 + 10.2 | 22.2 + 266.1 | 23.3 + 281.2 | 868 | 1567 |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 0.1 + 11.7 | 0.2 + 18.5 | 0.1 + 12.6 | 26.6 + 133.4 | 27.1 + 142.9 | 854 | 1579 |
| `python3 '96-Local Testing/01-run.py' --mode quick` | 38.2 + 1.7 | 35.2 + 3.2 | 51.6 + 2.4 | — | — | — | 1426 |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 0.1 + 17.9 | 0.1 + 25.1 | 0.1 + 17.9 | 12.1 + 394.5 | 13.2 + 418.1 | 48 | 1228 |

Re-audit fix of 2026-10-12 (the `findFrom` contract written and tested directly: a scan at every `p` in `verify`, the focused `findFromCases` group and the `from` precondition probe; header unchanged). GCC 16.2.1 and GCC 14.4.1 (20260915), GNU++20, Linux x86-64 (Intel Core i9-11900H), every build with `-Wall -Wextra -Wshadow -Wconversion -Werror`, other suites running on the machine; all passed. Full mode ran all five configurations (optimized scalar without POPCNT/AVX, checked scalar with 35 precondition deaths, optimized AVX2+POPCNT, scalar and AVX2 ASan/UBSan with leak detection).

```bash
python3 '96-Local Testing/03-consistency.py' --braces '01-Core/19-poly.hpp' '01-Core/21-bitset.hpp' '96-Local Testing/01-Core/19-poly_tester.cpp' '96-Local Testing/01-Core/21-bitset_tester.cpp'   # no closing-brace, comment-cap or free-function violations
python3 '96-Local Testing/01-Core/21-bitset_tester.py' --mode quick --seed 1         # PASS, 3 configurations, 56,139,367 non-removable checks each, 35 precondition probes, 37.88 s, MEMORY peak=623MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/21-bitset_tester.py' --mode full --seed 1          # PASS, 5 configurations, 444,232,435 non-removable checks each, pre-flight quick peak 619 MB, 379.30 s, MEMORY peak=823MB cap=4096MB oom_kills=0
CXX=g++-14 python3 '96-Local Testing/01-Core/21-bitset_tester.py' --mode full --seed 1   # PASS, the same counts, pre-flight quick peak 569 MB, 241.58 s, MEMORY peak=881MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/21-bitset_tester.py' --mode stress --seed 3        # PASS, every configuration, 1,448,633,774 non-removable checks each, peak 1049 MB
python3 '96-Local Testing/02-integration.py' --sanitizers                            # PASS, 136 standalone/aggregate headers, scalar and AVX2 multi-TU, workspace, sanitizer self-tests, peak 2677 MB
python3 '96-Local Testing/03-consistency.py'                                         # 0 errors
```

## Benchmarks

Run of 2026-10-06, raw log `96-Local Testing/01-Core/21-bitset_benchmark.jsonl`. Conditions: GCC 16.2.1, `-O3 -DNDEBUG`, seed 20261006, five repetitions after a doubling warmup to at least 3 ms, 142 checked measurements in each of three configurations: baseline (no AVX/AVX2/POPCNT), POPCNT only and AVX2 (`-mavx2 -mpopcnt -mno-avx512f`); every verification check passed. The run predates the review fix of the aliased `combineRange` branch, which no workload exercises, and overlapped with the sanitized stress suite on another core, so absolute times are slightly pessimistic.

Data is uniform seeded random or one set bit per word; sizes include empty and single-word sets, the 15/16/17-word dispatch neighbours, partial words and lengths through 1,048,576 bits. Input construction and checking are excluded, except that subset sum includes construction, allocations and 96 seeded positive-weight transitions, verified by an independent byte DP. Generic references allow compiler vectorization, count with native scalar POPCNT and shift with ordinary word loops; materialized references use the value-returning operators. Ratios are reference time over library time in the same AVX2 build.

| Operation / reference | 1,024 bits | 65,536 bits | 1,048,576 bits |
|---|---|---|---|
| Count / scalar POPCNT loop | 1.30× | 2.62× | 2.05× |
| Intersection count / fused scalar loop | 1.56× | 2.52× | 2.05× |
| Intersection count / materialized intersection | 2.62× | 1.95× | 2.27× |
| XOR / compiler-vectorized generic loop | 0.97× | 1.03× | 0.84× |
| Fused left-shift XOR / generic word loop | 2.46× | 5.50× | 2.99× |
| Range XOR `[13, n-11)` / materialized shift plus mask | 1.66× | 1.83× | 1.97× |
| Subset sum / temporary-producing shifts | 2.28× | 1.99× | 2.43× |

Threshold neighbours, which confirm the 16-word dispatch for counts and for the shared shift kernel:

- Whole count: 0.93×/0.94× at 15 words (959/960 bits), 1.28×/1.33× at 16 words (961/1,023 bits).
- Range count `[13, n-11)`: 0.88×–0.95× with 15 or fewer interior words (961–1,088 bits), 1.25× at 16 interior words (1,152 bits).
- Fused left shift: 2.35×/1.80×/2.46× with 14–15 kernel words (960/961/1,024 bits, scalar path), 2.84×/4.25×/4.48× with 16–18 kernel words (1,025/1,088/1,152 bits, AVX2 path).

Sparse one-bit-per-word data gives 2.29× (count) and 2.65× (intersection count) at 65,536 bits. The 0.84× XOR figure at 1,048,576 bits compares two plain word loops that GCC vectorizes identically: it is memory-bound timing variation on a loaded host, not a kernel difference. These are shared-host observations, not timing gates.

## Sources

| Reference | Review and use |
|---|---|
| Installed GCC 16.2.1 libstdc++ `<bitset>` and `<tr2/dynamic_bitset>` | Fixed/dynamic word layouts, shifts, scan and padding contracts; implementation comparison, not imported code. |
| [Boost dynamic_bitset public source](https://raw.githubusercontent.com/boostorg/dynamic_bitset/develop/include/boost/dynamic_bitset/dynamic_bitset.hpp), SHA256 `e4902723b4b1f7be712ab3b42893ba97c1a929abf58c9ff983f0c882a8910e79` | Public API/comments inspected for sizing, access, conversions, set algebra, find and subset operations. |
| [suisen-cp dynamic_bitset](https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/master/library/datastructure/util/dynamic_bitset.hpp), SHA256 `1461e85d264f362fd76371e0c53ed65f4c2f287e642a6cc979f949d1c2c1a1ae` | Full source inspected for packed and fused bit operations; its proxy masking and padding choices were not copied. |
| Muła, Kurz, Lemire, [Faster Population Counts Using AVX2 Instructions](https://arxiv.org/abs/1611.07612), v9, 2018-09-05, DOI `10.1093/comjnl/bxx046` | Abstract only, for the measured motivation of SIMD and Boolean popcounts; the paper and its proofs were not reviewed. The nibble-table kernel was written independently and benchmarked locally. |

No external source code was copied into this header. The 2026-10-06 catalog sweep ([00-sources.md](00-sources.md), [00-notes.md](00-notes.md)) added `slice` and `combineRange` (maspypy `slice`, `or_to_range`/`xor_to_range`/`xor_suffix`; hitonanode `join`).

## Limits and Handoffs

- `combineRange` has no dedicated AVX2 edge handling (two masked scalar edge words plus the shared kernel); a self-aliased `combineRange` allocates a copy of the source range.
- BitMatrix (`15-bitmatrix.hpp`) may adopt `combineRange<Op::Xor>` for row elimination when its package runs.
- C15's re-pass writes its Optimization Candidates table (user decision 2026-11-22); as a Core full header it takes no mutation sample (`05-testing.md`, Mutation Testing).

## Aliases

Search aliases (SUP24, grab --find): bitset; 压位, 压位优化, 位集, 比特集, 位集合, 动态位集.

## History

- 2026-09-27: original C15 completion, stress (1,004,660,940 checks per configuration), focused count matrix, integration and workspace check passed; first benchmark record.
- 2026-09-27: integer/style maintenance, full suite (282,326,372 checks per configuration) and integration passed.
- 2026-09-27: post-migration namespace review (renumbered 20 to 18), quick suite, consistency and workspace check passed.
- 2026-10-06: re-audit, 4 findings fixed (T/M line, `Reference` copy constructor, per-word assertion, closers), `slice` and `combineRange` added, `combineShift` moved onto `shiftWords`, full and stress passed on g++; benchmark rerun.
- 2026-10-06: run: full (seed 20261006, 435,609,414 checks per configuration) and stress (seed 1, 1,412,889,926 checks) passed, `02-integration.py --sanitizers` passed, the independent `@reviewer` oracle found no defect.
- 2026-10-08: restyle (`slice` comment reduced to its complexity line, no code change), full (seed 20261008, 435,459,684 checks per configuration) passed on g++ (210.93 s) and g++-14 (135.13 s), `02-integration.py` and `03-consistency.py` passed.
- 2026-10-12: re-audit fix (`findFrom` contract and direct tests, header unchanged), quick and full (seed 1) on g++ and g++-14, stress (seed 3) and `02-integration.py --sanitizers` passed.
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06, fixed here): the inventory's `Reference: bool, =, flip, copy` moved to its own `Bitset::Reference` group with `copy` as `ctor (copy)`, which puts `set` … `==` back in the `Bitset` group so `96-Local Testing/05-extraction.py ops` resolves them; no code change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-08: SUP24, at the user's request, added `比特集` to the search aliases for a held-out corpus query the search missed (`00-search.md`, Evaluation); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared ccache `Builder` in `_00_cpp_test_runner.py`, up to three at once within the memory cap, with the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
