# 004-sieve_algorithms.hpp — Evidence

`004-sieve_algorithms.hpp` covers full-prefix sieves: Eratosthenes (byte flags, odd-only bits and an SPF table), the linear sieve, smallest and largest prime-factor tables, positive factor enumeration, and four multiplicative-function tables. Interval sieving belongs to `006-segmentedsieve.hpp`, and general multiplicative transforms to `008-multiplicative_functions.hpp`.

## Contracts

Every struct keeps the inclusive table convention `[0, n]`: the argument is a maximum value, not a table length. `SieveOfErath`, `SieveOfErathSpf` and `LinearSieve` assert `0 <= n < INT_MAX`, so that `n + 1` and loop sentinels stay representable as `int`; `OddBitSieve` asserts `0 <= n < 2^32` and takes `lng` arguments. Prime lists are ascending.

The public vectors and `n` are query data, not inputs: callers must not modify them and then call methods that rely on the sieve invariant. Copies own independent vectors, and `reset` restores a moved-from object. There is no global cache and no dynamic-modulus state.

`reset(n)` discards old results but may keep vector capacity, so allocated storage is `O(peak_n)`, where `peak_n` is the largest `n` the object has used. Construct a fresh object when releasing that capacity matters.

Overflow: index products are checked in `lng` before the `int` product is formed, and Eratosthenes counters are `lng`. Divisors, counts, totients and prime powers are at most `n`. A divisor sum is below `n * (n + 1) / 2 < 2^61`, and the geometric prime-power sum is at most `2 * n`.

### SieveOfErath

`SieveOfErath(n)` and `reset(n)` build `is_prime[0..n]` and `prms` in `O(n * log(log(3 + n)))` time; zero and one are not prime. `primeCount(x) const` returns pi(x), the number of primes `<= x`, for any `x <= n` (asserted), and 0 for every `x < 2` including negatives, by `upper_bound` on `prms` in `O(log(n))`. Ignoring capacity rounding, the state is `n + 1` bytes of flags plus `4 * pi(n)` bytes of primes.

Correctness: every composite has a prime factor at most its square root. Even composites are cleared first. The odd primes up to `r = floor(sqrt(n))` (`int(std::sqrt(double(n)))`, exact below `2^52` since the square root is correctly rounded) come from the table's own prefix `[0, r]`, sieved first in place by the odd primes up to `sqrt(r)` in `O(sqrt(n) * log(log(n)))`; for `r < 3` there are none. Then each such prime `p` strikes its odd multiples from `p * p`, one 128 KB segment of the table at a time: each prime keeps its next multiple across segments, and a segment `[lo, hi)` visits only primes with `p * p < hi`, which ascend with `p`. Each composite is struck exactly as in the unsegmented sieve and no prime ever is, since smaller multiples already have a smaller prime factor. Each prime's step `2p <= 2 * 46341` is below the segment size, so every active prime pays at least its one strike per segment, and the work stays `O(n * log(log(3 + n)))` (cycle counts against the unsegmented sieve under [Benchmarks](#benchmarks)).

### OddBitSieve

`OddBitSieve(n)` and `reset(n)` build, for `0 <= n < 2^32` (asserted), in `O(n * log(log(3 + n)))` time (user decision 2026-11-14, beside the byte table):

- `bits`, whose bit `k` is set when the odd number `2k + 1 <= n` is prime. Bits past `n` in the last word stay set and are never read, since `primeCount` masks its last word and `block_count` entries cover only whole earlier words.
- `block_count[b]`, the prime bits in words `[0, 8b)`.

The base primes up to `sqrt(n) < 2^16` come from `SieveOfErath(int(std::sqrt(double(n))))`; each strikes its odd multiples from `p * p` in segments of `2^18` bits (32 KB) as above, its step `p < 2^18` again below the segment size. `isPrime(x)` asserts `0 <= x <= n` and reads one bit (2 is the one even prime) in `O(1)`. `primeCount(x)` asserts `x <= n` and returns pi(x), 0 for every `x < 2` including negatives, in `O(1)`: one block count plus at most 8 popcounts. The state is `8 * ceil(ceil(n / 2) / 64)` bytes of words plus 4 bytes per 8 words, about `n / 16 + n / 256` bytes, with no prime list. At `n = 2^32 - 1` that is 272 MB, so a 256 MB judge fits `n` up to about `3.8e9`, where the byte table with its prime list stops near `2.2e8`. Copies own their vectors; `reset` may keep capacity.

### SieveOfErathSpf

`SieveOfErathSpf(n)` and `reset(n)` build `spf[0..n]` and `prms` with `LinearSieve`'s conventions (`spf[0] = spf[1] = -1`, `spf[p] = p`) by Eratosthenes, in `O(n * log(log(3 + n)))` time and `4 * (n + 1)` bytes plus the prime list (user decision 2026-11-14). Even entries get 2 first. Each odd prime `p <= sqrt(n)`, from `SieveOfErath`, then writes itself into the still unset odd multiples from `p * p`, in increasing order per 128 KB segment, so the first write to a composite is its smallest prime factor; the odd entries left unset are the primes. A step `2p` can exceed the segment of `2^15` entries, so a segment may visit an active prime without writing; those visits number at most `(n / 2^15) * pi(sqrt(n)) <= 0.15 * n`, within the bound. It has no factorization or multiplicative tables: those stay with `LinearSieve`, which is linear in the worst case. This table builds in fewer cycles from `n = 1000` to `5e4` and from `1e7` up, and at most 6.3% more between ([Benchmarks](#benchmarks)).

### LinearSieve

`LinearSieve(n)` and `reset(n)` build `spf[0..n]` and `prms` in `O(n)` time, with `spf[0] = spf[1] = -1` where those indices exist and `spf[p] = p` for a prime `p`. The optional tables `lpf`, `num_div`, `sum_div`, `phi` and `mu` stay empty until their builder call, and `reset` clears them. Each builder takes `O(n)` time, may be called repeatedly in any order, and recomputes only its own table.

- `lpfTable()` builds the largest prime factor, with `lpf[0] = lpf[1] = -1`.
- `divisorCountTable()` builds `num_div[a] = tau(a)`, the number of divisors, using `O(n)` temporary integers for the smallest-prime exponent.
- `divisorSumTable()` builds `sum_div[a] = sigma(a)` as `lng`, using `O(n)` temporary `lng` values for `1 + p + ... + p^e`.
- `phiTable()` and `mobiusTable()` build Euler's totient and the Möbius function; `mu` is `int8_t`.
- In all four arithmetic tables, entry 0 is a convenience 0 (it says nothing about divisors of zero) and entry 1 is 1.
- `primeCount(x) const` has the `SieveOfErath` contract on the same `prms`.
- `factorize(a) const` asserts `1 <= a <= n` and returns ascending `(prime, exponent)` pairs, empty for 1, in `O(log(a))`.
- `divisors(a) const` has the same domain and returns every positive divisor once, in unspecified order, with `{1}` for 1, in `O(log(a) + out)` time and `O(out)` returned storage.

Fresh linear state uses `4 * (n + 1)` bytes of SPF plus the prime list. LPF, divisor counts and totients each add `4 * (n + 1)` bytes, divisor sums `8 * (n + 1)` and Möbius `n + 1`, so every table together takes `25 * (n + 1) + 4 * pi(n)` logical bytes, plus up to `8 * (n + 1)` temporary bytes during `divisorSumTable`.

Correctness: every composite `x` has a unique decomposition `x = p * i` with `p = spf[x] <= spf[i]`; iterating primes only up to `spf[i]` builds each once, which sets the correct SPF in linear time, and removing the SPF repeatedly yields the factorization. `lpf[i] = max(spf[i], lpf[i / spf[i]])`, with the sentinel at 1 as the empty maximum. `divisors` multiplies each existing divisor by each power of a new prime, so unique factorization gives every divisor exactly once. For the multiplicative tables write `i = p * j` with `p = spf[i]`. If `p` divides `j`, only that exponent grows: the divisor count replaces `e + 1` by `e + 2`, the divisor sum replaces `1 + ... + p^e` by `1 + ... + p^(e + 1)`, the totient multiplies by `p`, and Möbius becomes 0. Otherwise a new coprime prime appears: the count doubles, the sum multiplies by `1 + p`, the totient by `p - 1`, and Möbius changes sign. Induction from entry 1 proves each table, and the recurrences use exact divisions.

### Legacy Mapping

- P276 rename, 2026-11-10: `getLpf` → `lpfTable`; `getNumDiv` → `divisorCountTable`; `getSumDiv` → `divisorSumTable`; `getPhi` → `phiTable`; `getMu` → `mobiusTable`; `getPrimeFac` → `factorize`; `getAllFac` → `divisors`.

## Feature-to-Test Map

Entry: [`004-sieve_algorithms_tester.py`](<../../96-Local Testing/05-Mathematics/004-sieve_algorithms_tester.py>). Its exact integer oracles do not share the SPF recurrence.

| Feature | Oracle and edge classes |
|---|---|
| `SieveOfErath` (`is_prime`, `prms`), `LinearSieve` (`spf`, `prms`, `lpfTable`) | Trial division for every integer through 50,000 and every prefix through 128; the known prime count at one million, and every flag of the byte table against `LinearSieve`'s `spf[x] == x` there; random larger trial factorizations; zero, one, prime endpoints and prime squares. |
| Small tables and segment edges (`SieveOfErath`, `OddBitSieve`, `SieveOfErathSpf`) | For every `n` from 0 through 128 (32 in quick) and `n` in {32767, 32768, 32769, 131071, 131072, 131073, 262145, 524287, 524288, 524289, 524290} (quick: 131073), every value against trial division: byte and bit flags, the bit sieve's count at every `x` from -2, the byte count every 499th value and at the end, the SPF entry against the first trial divisor, and both prime lists. The bit sieve's storage (word count, set bits past `n`, block prefix counts) is checked as the contract states. |
| `OddBitSieve` (`isPrime`, `primeCount`) | Every prefix 0..128 and the exhaustive table; every flag against `LinearSieve` at one million with 200 random counts against the prime list; the known pi at `10^7`, `10^9` and `2^32 - 1` (quick/full/stress: 664,579, 50,847,534 and 203,280,221) with a 3000-value trial-division window below that top, counts included. |
| `SieveOfErathSpf` (`spf`, `prms`) | The small tables and segment edges above, and equality with `LinearSieve`'s table and list at one million (5 million in stress). |
| `primeCount` (both structs) | A running trial-division count at every `x` from -2 through `n` for every prefix 0..128 and the exhaustive table (50,000 in full); the known pi at the large bound and one below it; 200 random points against a linear scan of `prms`; probes for `x = n + 1`. |
| `factorize`, `divisors` | Trial factorization, and a separate square-root divisor enumeration sorted to check set equality and duplicates, covering prime powers and squarefree products. |
| `divisorCountTable`, `divisorSumTable` | An independent divisor-multiple enumeration. |
| `phiTable`, `mobiusTable` | Inversion of `sum(phi(d)) = n` and `sum(mu(d)) = [n = 1]` over divisors; totients also by gcd counting through 300, Möbius also by trial-factor exponents. |
| `reset`, state and lifetime | Randomized builder order, repeated calls, lazy tables, copy and copy assignment, move construction, reset after a move, and grow and shrink resets, for all four structs. |
| Preconditions | 28 checked-build probes: negative and upper-bound constructor and reset arguments on all four structs (`2^32` and `2^32 + 1` for `OddBitSieve`), out-of-range factor queries, `primeCount` above `n` on the three structs that have it, and `isPrime` at -1 and `n + 1`. |

## Commands and Results

Latest runs on 2026-11-14 (P012 MA02, experiment `none`): GCC 16.2.1 and GCC 14.4.1 (`CXX=g++-14`), GNU++20, CPython 3.14, Linux x86-64, Intel Core i9-11900H. Every suite runs the shared runner's optimized `-O2 -DNDEBUG`, checked and ASan/UBSan configurations. Every command passed.

| Command | Result |
|---|---|
| `python3 '96-Local Testing/05-Mathematics/004-sieve_algorithms_tester.py' --mode full --seed 1` | PASS, 3 configurations, 10,199,724 C++ checks each, 28 assertion probes; quick pre-flight peak 48 MB with cached builds (819 MB with compiles, as in the g++-14 run); checked full run 26.7 s; `MEMORY peak=901MB` |
| same with `CXX=g++-14` | PASS, same counts; pre-flight quick peak 819 MB, `MEMORY peak=986MB` |
| `... --mode stress --seed 1` | PASS, 16,231,224 checks (exhaustive trial table at 250,000, linear comparison at 5,000,000, the bit sieve at `2^32 - 1`); checked build 252 s of its 720 s limit, beside a mutation campaign; pre-flight quick peak 49 MB (cached builds), `MEMORY peak=1048MB` |
| `python3 '96-Local Testing/05-extraction.py' ops --filter 05-Mathematics/004-sieve_algorithms.hpp` | PASS, 21 operations in 15 extractions on g++ and g++-14 |
| `python3 '96-Local Testing/05-extraction.py' testers --filter 004-sieve_algorithms_tester` | PASS, 4 names |
| `python3 '96-Local Testing/02-integration.py'` | PASS, 190 standalone and aggregate headers, scalar and AVX2 multi-TU builds, workspace; `MEMORY peak=2718MB` |

## Benchmarks

Conditions (2026-11-14, P012 MA02 `/finish`): Intel Core i9-11900H (48 KB L1d, 1.25 MB L2 per core), GCC 16.2.1, `-std=gnu++20 -O2 -DNDEBUG`, Linux x86-64, otherwise idle. No Barrett/Montgomery or ISA-specific code is used.

Cycle and instruction counts compare the segmented `SieveOfErath` with the previous unsegmented header, which struck all odd multiples across the whole table: `perf stat -r 3`, user space, one binary built with `-falign-functions=64 -falign-loops=32`, construction repeated so each run takes about 0.3 to 2 s, and the prime count summed so the work stays.

| n | repetitions | previous cycles | segmented cycles | change | previous instructions | segmented instructions |
|---|---|---|---|---|---|---|
| 1,000 | 200,000 | 607M | 643M | +6.0% | 2.57G | 2.76G |
| 10,000 | 30,000 | 808M | 727M | −10% | 3.66G | 3.37G |
| 100,000 | 3,000 | 1,919M | 1,783M | −7.1% | 3.77G | 3.32G |
| 500,000 | 600 | 2,140M | 2,000M | −6.5% | 3.88G | 3.37G |
| 2,000,000 | 150 | 2,480M | 2,032M | −18% | 3.97G | 3.42G |
| 100,000,000 | 3 | 6,586M | 1,961M | −70% | 4.23G | 3.63G |

At `n = 1000` the base-prime vectors cost about 180 cycles per construction, under 0.2 µs. A recursive base sieve (`SieveOfErath(r)`), measured first, cost 823M cycles there (+36%), so the table sieves its own prefix instead. Wall clock at `1e9`, two runs each: 1.43 and 1.57 s segmented against 6.35 and 6.51 s before.

The same harness compares `SieveOfErathSpf` with `LinearSieve`'s constructor (`perf stat -r 5`), both building `spf` and `prms`:

| n | repetitions | `LinearSieve` cycles | `SieveOfErathSpf` cycles | change |
|---|---|---|---|---|
| 32 | 3,000,000 | 1,348M | 2,209M | +64% |
| 1,000 | 300,000 | 1,875M | 1,218M | −35% |
| 50,000 | 6,000 | 2,802M | 2,162M | −23% |
| 2,000,000 | 150 | 2,922M | 2,975M | +1.8% |
| 5,000,000 | 60 | 3,362M | 3,573M | +6.3% |
| 10,000,000 | 30 | 4,181M | 3,840M | −8.2% |
| 100,000,000 | 3 | 5,274M | 4,005M | −24% |

`SieveOfErathSpf` executes about half the instructions at every size from 50,000 (3.5–3.9G against 7.7–7.8G); between 2e6 and 5e6 its scattered 4-byte writes leave it at most 6.3% behind the linear sieve. Its segment of `2^15` ints (128 KB) stays: `2^16`, `2^17` and `2^18` ints took 3–4%, 6–7% and 8–9% fewer cycles at 2e6 and 5e6 on this machine, and 1–3% at 1e8, but the larger two fill or exceed the 512 KB L2 of the judges' Zen 3 cores, and such cache tuning stays judge-unverified (`05-testing.md`, Benchmarks).

The [benchmark driver](<../../96-Local Testing/05-Mathematics/00-foundations_benchmark.py>) with its [C++ workload](<../../96-Local Testing/05-Mathematics/00-foundations_benchmark.cpp>) writes `96-Local Testing/05-Mathematics/00-foundations_benchmark.json`: one warmup and five samples per workload, deterministic inputs, prime lists checked against an independent packed-bit sieve outside the timed region, and the constructor timed with its allocation. Medians in ms:

| n | packed-bit reference | `SieveOfErath` | `OddBitSieve` | `SieveOfErathSpf` | `LinearSieve` |
|---|---|---|---|---|---|
| 50,000 | 0.124 | 0.063 | 0.025 | 0.079 | 0.114 |
| 2,000,000 | 5.46 | 3.36 | 1.29 | 4.57 | 4.86 |
| 5,000,000 | 14.7 | 7.09 | 3.48 | 14.4 | 13.9 |
| 10,000,000 | 26.5 | 12.9 | 6.35 | 28.1 | 32.8 |
| 100,000,000 | 320 | 142 | 70.5 | 301 | 408 |

`OddBitSieve` builds its table and block counts in 38–50% of the time of `SieveOfErath` at every size from 50,000, in a sixteenth of the memory and without a prime list; at `1e9` it took 0.75 s in both wall-clock runs above. The run also records the streaming and materialized segmented-sieve workloads of `006-segmentedsieve.hpp`, whose evidence owns them.

## Sources

Inspected on 2026-09-27; written independently with no code copied.

- [cp-algorithms, Sieve of Eratosthenes](https://cp-algorithms.com/algebra/sieve-of-eratosthenes.html): marking from prime squares, odd-only work, and memory tradeoffs.
- [cp-algorithms, Linear Sieve](https://cp-algorithms.com/algebra/prime-sieve-linear.html): the unique `spf[x] * i` construction and linear work.
- [OI Wiki, 筛法](https://oi-wiki.org/math/number-theory/sieve/): SPF-based recurrences for totient, Möbius, divisor count and divisor sum.
- MA02, 2026-11-14 (`@researcher`): hitonanode `bs_sieve.hpp` `prime_counting`, ei1333 `prime-count.hpp`, suisen `linear_sieve.hpp` `prime_num` and Library Checker `enumerate_primes`, for the `primeCount` convention (primes `<= x`, asserted bound, 0 below 2); URLs in [00-sources.md](00-sources.md).
- MA02 `/finish`, 2026-11-14: cp-algorithms (bit and segmented sieves), maspypy `lpf_table.hpp` and `prime_table.hpp`, suisen `sieve_of_eratosthenes.hpp`, Nyaan `prime-enumerate.hpp` and PyRival `sieve.py`, for `OddBitSieve`, `SieveOfErathSpf` and the segments; URLs in [00-sources.md](00-sources.md).
- [KACTL, `Eratosthenes.h`](https://github.com/kth-competitive-programming/kactl/blob/main/content/number-theory/Eratosthenes.h), CC0: independent comparison of odd marking and prime-list construction.

## Limits and Handoffs

- `OLD/5-Mathematics/04-sieves.hpp` is unchanged, and every ordinary-sieve legacy operation is kept.
- Bit-packed storage is `OddBitSieve`, beside the byte `SieveOfErath`, whose public `is_prime` field stays (user decision 2026-11-14); wheel storage is left out ([00-notes.md](00-notes.md), P012 MA02). Sublinear prime counting is row 31.
- The 2026-10-07 completeness sweep left out three candidates (reasons in [00-notes.md](00-notes.md)): factoring values above `n` is owned by `07` `factorize`; the completely multiplicative `i^K` table is handed to `08` `multiplicativeTable`; an lcm of a list is caller-side work on top of `factorize`.

## Aliases

Renamed aliases (P276, 2026-11-10): `getLpf`, `getNumDiv`, `getSumDiv`, `getPhi`, `getMu`, `getPrimeFac`, `getAllFac`.

Search aliases (P263, grab --find): sieve of Eratosthenes, linear sieve; bit sieve, bitset sieve, odd-only sieve, segmented sieve of Eratosthenes, `lpf_table` (maspypy), `Sieve` (suisen), smallest prime factor table; Library Checker `enumerate_primes`; prime counting, primePi, `prime_counting` (hitonanode), `prime_num` (suisen), 素数计数函数; 欧拉函数, 筛法, 莫比乌斯反演, 线性筛, 埃氏筛, 欧拉筛, 素数筛, 质数筛, 埃拉托斯特尼筛法, 最小质因子, 莫比乌斯函数.

## History

- 2026-09-27: initial P012 evidence; full mode with seed `20260927` passed on all configurations.
- 2026-10-07: P012 re-audit baseline, full suite passed on all six headers before any change.
- 2026-10-07: P012 re-audit fixed 2 findings and 3 brace-style issues; after `@reviewer`, full, stress (seed 1) and integration passed.
- 2026-10-12: P012 prune rerun, header unchanged; full suite passed on g++ and g++-14.
- 2026-11-07: P263 added the search aliases, then Chinese names from OI Wiki's page titles and common names of the row's operations (Simplified, plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: P274 moved the builds to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; library-wide full (g++ and g++-14), quick and stress runs passed.
- 2026-11-10: P276 renamed the `LinearSieve` `get…` builders to `…Table` and `getPrimeFac`/`getAllFac` to `factorize`/`divisors`; full on g++ and g++-14, stress and extraction passed.
- 2026-11-14: P012 MA02 added `SieveOfErath::primeCount` and `LinearSieve::primeCount` with tests and 2 probes; full on g++ and g++-14, stress, extraction and integration passed; first mutation campaign recorded; independent review found no correctness defect and corrected the `IF 102` work ratio; a blank line before `primeCount` (changed-lines campaign, no mutants).
- 2026-11-14: P012 MA02 `/finish` (user decisions) added `OddBitSieve` and `SieveOfErathSpf`; `SieveOfErath` strikes per cache segment after sieving its own prefix, fixing an optimality defect the `/finish` benchmark found (up to 70% fewer cycles); 28 probes and a small-table variant oracle; changed-lines mutation campaign; the final review added `OddBitSieve` storage checks, measured the `LC 143` ratio and stated the `SieveOfErathSpf` segment-visit bound; the `SieveOfErathSpf` speed claim corrected to its measured ranges; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-14: mutation record (mewt 4.0.0, 1 comment line): 0 mutants; earlier campaigns that day (the 74 lines of the MA02 `/finish` rewrite: 12 runtime-only survivors with measured work ratios, user decision 2026-11-14, and 47 equivalent; whole file before the rewrite, 8 survivors open), no tests added; full record: `git show 'bfa4ff3:05-Mathematics/Docs/004-sieve_algorithms.md'`.
