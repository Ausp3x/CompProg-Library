# 014-cyclefinding.hpp — Evidence

`014-cyclefinding.hpp` (batch MI17, package MI17) provides budgeted Floyd and Brent cycle detection on one successor orbit and the k-th orbit term built on Brent. Prerequisite: the C01 template (C01); the implementations are independent contest-profile code.

## Contracts

### floydCycle, brentCycle

`floydCycle(start,next,budget,equal)` and `brentCycle(start,next,budget,equal)` analyze one deterministic successor orbit. The budget is required and may be any unsigned 64-bit value, zero and `ULLONG_MAX` included. It limits **every successor invocation**, across cycle detection, entry recovery and cycle-length recovery; equality checks and state copies are not budgeted. Instrumentation side effects are allowed if they change neither successor results nor the equality relation.

Correctness: Floyd's runners compare `x_t` and `x_(2t)`; inside the cycle they meet when the step difference is a multiple of the least period. Resetting one runner to the start and advancing both equally locates the first cycle state, and walking the cycle gives the least period. Brent compares a moving runner with a stationary anchor in blocks of doubling capacity and finds the least period once an anchored block covers a full cycle; two runners separated by that period then recover the entry. Every transition checks `evaluations==budget` before calling the successor, so even `ULLONG_MAX` cannot wrap; tail increments need two successful calls, and period counts never exceed completed transitions. The block capacity `power` is `2^b` after `b` doublings, and its doubling to `2^64` would come only after `2^64 - 1` evaluations, the largest budget, so the next transition fails before the wrapped value is read.

Costs: constant many states and `O(tail+length)` successor and equality calls on success, `O(budget+1)` on failure; state copies and callbacks are extra. A partial successor with an end marker must be adapted to a total transition. Functional-graph decomposition and multi-vertex queries stay with Graphs.

### CycleResult

`CycleResult<T>` holds `found`, `entry`, `tail`, `length` and `evaluations`. On success, `tail` is the first cycle index, `length>0` the least period, `entry` the actual state `f^tail(start)`, and `evaluations<=budget`. On failure, `found=false`, `entry=start`, `tail=length=0` and `evaluations=budget`. Failure means **budget exhaustion**, not proof that the orbit is acyclic; no partial lengths are advertised. Printing (`03-cpp.md`, Printing): `<<` writes the five fields in declaration order, apart by one space (`found` as 0 or 1, `entry` by its own `<<`), and the `debugView` hook records them by name.

States need copy and move construction and assignment. The successor receives an immutable state and returns another; it must be total and deterministic on the visited domain. Equality defaults to `std::equal_to<T>` but may be any equivalence relation the successor preserves; the cycle is then defined on equivalence classes, while the returned entry stays the concrete state reached from the start. With a custom equality, no default constructor, hash, ordering or built-in equality is needed. Callback exceptions propagate, and all algorithm state is local to a call.

### orbitTerm

`orbitTerm(start,next,k,equal)` returns `f^k(start)` for any `ulng k`, 0 and `ULLONG_MAX` included, under the same state, successor and equality contract. It runs `brentCycle` with budget `k`. On success, which spends at least `length + 2 * tail` of the `k` steps and so implies `k > tail`, it reduces `k` to `tail + (k - tail) mod length` and walks the remaining steps from `start`; when Brent exhausts the budget, it walks `k` steps directly. That makes at most `2k` successor calls and at most the Brent bound plus `tail+length` calls: `O(min(k, mu + lambda))` with constant state. With a custom equivalence the result is **equivalent** to the true `f^k(start)` (the concrete state reached after the reduced exponent), not necessarily identical. No budget parameter is exposed, since the call count is already bounded by `2k`.

### Scope

- Neither the legacy index nor `OLD` holds a general orbit-cycle implementation. The archived Pollard–rho routines use a related technique and stay with Mathematics, unmodified.
- Not adopted in the 2026-10-08 sweep: hash-map orbit recording (needs hashing or ordering on states and `O(mu+lambda)` memory, while Brent is within a small constant of the minimal call count at constant memory); Gosper's and Nivasch's stack and multistack algorithms (find the period only, need an order, and give expected rather than worst-case space); Sedgewick–Szymanski–Yao and distinguished points (cryptanalytic time-memory trade-offs). The monoid fold over an implicit orbit joined the row as planned `orbitFold` on 2026-12-25 (user decision); Graphs `FunctionalGraphFold` covers array graphs.
- Graphs `011-functionalgraph.hpp` `functionalOrbit` stays beside these as a different domain, walks that stop ([duplicates.md](<../../00-Guidelines/23-Sweep Ledgers/duplicates.md>), GR26).
- The budgeted `step` and `failed` lambdas are repeated in `floydCycle` and `brentCycle` on purpose: a shared helper would have to carry `next`, the budget and the count, and would save no line.

## Feature-to-Test Map

| Public feature | Coverage |
|---|---|
| Floyd and Brent results | All 3,413 maps on 1–5 states and all 16,739 starting orbits; 366 structured tails and periods around powers of two; 3,000 seeded random maps through 201 states. |
| Strict whole-operation budget | Every budget from zero through first success plus one on exhaustive small maps; exact call accounting and closed forms; partial detection and recovery; `ULLONG_MAX`; million-step nonrepeating prefixes. |
| Generic state, equality and callback contracts | Strings; states without default constructors or `operator==`; a congruent custom equivalence with the exact concrete entry payload; move-only callbacks; immutable callback arguments; reentrancy; successor and equality exceptions. |
| `orbitTerm` | On every exhaustive, structured and random orbit, against the first-visit path wrapped by the oracle tail and period: every `k` through `2*(tail+period)+2` on exhaustive and small structured fixtures, plus `k` in {0, 1, span-1, span, span+1, 2*span+3, 2^40, 2^64-2, 2^64-1}; call counts at most `2k` and `8*(tail+period)+8`; nonrepeating orbits through 1,000,000 steps; a congruent custom equivalence with a reduced huge exponent. |
| `<<` and `debugView` of `CycleResult` | Literal texts of a default value, an exhausted budget, a found cycle and a `string` entry |
| Constant state space | Live-state instrumentation on long orbits, 100,000-state cycles included. |
| Preconditions | Budget zero is valid. Determinism and congruence of the equivalence are semantic preconditions that cannot be checked in general, so there are no assertion probes. |

A visited-state table is the independent entry, tail and period oracle. Exact invocation counts match closed forms: Floyd `3*t+2*mu+lambda`, where `t` is the least positive multiple of `lambda` at least `mu`; Brent `P-1+2*lambda+2*mu`, where `P` is the least power of two greater than `mu` and at least `lambda`. Quick, full and stress exhaust maps through 3, 5 or 6 states, use power-boundary exponents 8, 14 or 17, add 100, 3,000 or 20,000 random maps and use live-state periods of 1,000, 100,000 or 500,000. Each full configuration runs 20,105 orbits, 436,224 algorithm runs and 70,311,058 non-removable checks.

## Commands and Results

SUP35 conversion (2026-12-22; `03-cpp.md`, Comments, Conversion), in its four steps, on an Intel Core i9-11900H beside other sessions, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov. Comments and layout: `06-compare.py tokens` found the 810 tokens identical. Printing: `<<` and the hook of `CycleResult`, with the printing test. Other code changes: `brentCycle` doubles its power without a saturation, which `2^63` successor calls would have to pass first, and `orbitTerm` drops the test `k > res.tail`, which a found cycle implies (Contracts). Contracts: `## Contracts` above.

Review (2026-12-22): one `@reviewer` pass over the folder's conversion found no wrong answer on a valid input and one endless loop past a violated precondition (`randDouble` of [001-random.md](001-random.md)); its nine findings are fixed. In this row: the saturation of `brentCycle`. The coverage run then showed the test of `orbitTerm` never false, and the tester passes its check labels as views, which cut the ASan-UBSan stress run from over 720 s to 112 s.

Second audit (2026-12-23, `/finish SUP35`): three `@reviewer` passes over the headers of 06-Miscellaneous and 07-Strings, their Lite forms, testers and evidence, then a review of the fixes and one of the fixes it led to. In this row: `orbitTerm` moves its `equal` instead of copying it, so that a move-only predicate compiles, now tested; the contract lines; facts of the contract moved from Limits to Scope.

The final checks, `07-checks.py` on the headers the second audit changed, ran on 2026-12-23 on the final files (logs `~/.cache/cp-checks/SUP35-fin06`, the shared stages `SUP35-fin07c`):

| Stage | Result |
|---|---|
| `014-cyclefinding full g++` | PASS, 3 configurations, each with 436,224 runs on 20,105 orbits, 70,311,060 checks; `MEMORY peak=915MB` |
| `014-cyclefinding full g++-14` | PASS, 3 configurations, each with 436,224 runs on 20,105 orbits, 70,311,060 checks; `MEMORY peak=974MB` |
| `014-cyclefinding stress` | PASS, 3 configurations, each with 7,356,158 runs on 317,086 orbits, 618,362,870 checks; `MEMORY peak=676MB` |
| `014-cyclefinding coverage` | PASS, record below |
| extraction `ops`, `testers` and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, 5 names measured, none over 88 lines |
| quick runs of the testers that include the header, `integration`, the tool testers, `workspace`, `consistency`, `braces`, `migration` | PASS |

Coverage run (2026-12-23, header blob `cdb81402458c`; `05-testing.md`, Coverage), the stage `014-cyclefinding coverage` of the run above:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 49 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 23 branches, none with an outcome never taken
```

- Lines never executed and branch outcomes never taken: none.

Earlier runs:

Conditions: Intel Core i9-11900H, Linux x86-64, GNU++20, CPython 3.14, GCC 16.2.1 (`g++`) and GCC 14.4.1 (`CXX=g++-14`); optimized, checked and ASan/UBSan builds made by [`_00_contest_runner.py`](<../../96-Local Testing/_00_contest_runner.py>). The 2026-11-10 library-wide runs used seed 42, ran beside the other suites and emptied the build cache before each cold run; their times are this tester's.

| Date | Command | Result |
|---|---|---|
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode full` | PASS; quick preflight peak 732 MB; optimized 0.1 s compile + 2.7 s run, checked 13.6 s + 3.8 s, ASan-UBSan 15.8 s + 91.1 s; peak 892 MB |
| 2026-11-10 (SUP25) | `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` | PASS; quick preflight peak 792 MB; optimized 0.2 s + 3.7 s, checked 15.5 s + 4.8 s, ASan-UBSan 21.4 s + 106.8 s; peak 903 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode quick` | PASS; optimized 25.2 s + 0.2 s, checked 16.5 s + 1.7 s; peak 729 MB |
| 2026-11-10 (SUP25) | `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | PASS; quick preflight peak 741 MB; optimized 0.1 s + 11.1 s, checked 5.2 s + 15.4 s, ASan-UBSan 6.5 s + 305.3 s; peak 682 MB |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode quick --seed 1` | PASS, 2 configurations |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode full --seed 1` | PASS, 3 configurations |
| 2026-10-08 (MI17) | `CXX=g++-14 python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode full --seed 2` | PASS, 3 configurations |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_tester.py' --mode stress --seed 3` | PASS, 3 configurations, 618,532,217 checks |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/06-Miscellaneous/014-cyclefinding_benchmark.py'` | PASS, 80 comparisons |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/02-integration.py' --sanitizers` | PASS, 102 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace, sanitizers |
| 2026-10-08 (MI17) | `python3 '96-Local Testing/03-consistency.py'` | no errors |

Machine code (2026-12-25, header blob `3ef30dcc14e5`, base blob `cdb81402458c`): identical against ed5217f1f54a, 3 builds, 384 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

The [benchmark driver](<../../96-Local Testing/06-Miscellaneous/014-cyclefinding_benchmark.py>) and its local, git-ignored `014-cyclefinding_benchmark.json` (2026-10-08, GCC 16.2.1, GNU++20, `-O2 -DNDEBUG`, i9-11900H) passed 80 workload and method comparisons.

Twenty explicit tail and period shapes, through 65,539 states, include self-loops, pure cycles, long tails and lengths around powers of two. Each runs both algorithms with either a table lookup or a synthetic successor performing 16 rounds of integer mixing. One warmup and five rotating-order repetitions time complete detection and recovery. Every result, the independent closed-form call count, the exact and one-short budgets and a retained expensive-work checksum are verified outside the timed region, as is setup.

Brent/Floyd median time ratios ranged 0.476–0.977 for instrumented table lookups and 0.492–1.017 for the expensive successor. Both methods pay the cost of a volatile call counter, which is material for cheap successors. These are shared-host observations limited to integer states, contiguous tables, warm caches and a synthetic successor cost; the slight regression near the boundary is kept. No universal winner or automatic algorithm selector is claimed.

## Sources

Inspected on 2026-09-28 (catalog sweep of 2026-10-08 in [00-sources.md](00-sources.md)); the code is implemented independently, adapting no external code:

- R. P. Brent, [*An improved Monte Carlo factorization algorithm*](https://maths-people.anu.edu.au/~brent/pd/rpb051i.pdf), BIT 20 (1980), 176–184, [author publication page](https://maths-people.anu.edu.au/~brent/pub/pub051.html): §§1–3, pp. 176–179, for the Floyd comparison, doubling and worst-case analysis; §4, pp. 179–180, for the historical average-case assumptions only. The paper calls the older algorithm "attributed to Floyd"; no Floyd-authored paper was read. Brent's average improvement concerns function-evaluation counts under random-function assumptions, not a universal runtime guarantee.
- [CP-algorithms tortoise and hare](https://cp-algorithms.com/others/tortoise_and_hare.html): the full detection and entry proof. Its linked-list null handling is a different domain from this header's explicitly total successor.
- [Cycle detection overview](https://en.wikipedia.org/wiki/Cycle_detection): the Floyd, Brent and time-space sections and citations, as secondary comparison evidence.
- Gabriel Nivasch, [*Cycle detection and the stack algorithm*](https://www.gabrielnivasch.org/fun/cycle-detection), author exposition updated November 2004, migrated August 2021: problem and model, stack proof, partitioning and comparison; linked paper IPL 90(3), 2004, 135–140, DOI 10.1016/j.ipl.2004.01.016. Its ordering and random-rank assumptions differ from these equality-only APIs, and logarithmic expected space is not a worst-case constant-state guarantee.

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 判圈算法, Floyd判圈, 弗洛伊德判圈, 龟兔赛跑算法, 布伦特判圈, 循环节; tortoise and hare, Floyd's cycle finding, Brent's cycle finding.

## History

- 2026-09-28: Floyd and Brent verified (MI17, previous system).
- 2026-10-08: re-audit added `orbitTerm`, restyled for the comment cap and closing braces, inlined the budget helper and fixed 2 findings; full suites, g++-14 full and the benchmark passed.
- 2026-11-07: SUP24 added common Chinese names of the row's operations to the search aliases (Simplified plus Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 moved the builds to the shared runner `_00_contest_runner.py` and its ccache `Builder`, with warnings `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs above passed.
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
- 2026-12-22: SUP35 conversion (comments, layout, `<<` and hooks, Contracts); independent review, its findings fixed; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: second independent audit and its fixes (`/finish SUP35`); full suite passed on g++ and g++-14, stress passed, with the coverage run.
