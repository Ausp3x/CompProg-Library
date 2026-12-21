# 022-convexhulltrick.hpp — Evidence

Package DS11. New header: a deque hull for slopes arriving at either extreme and the KACTL line container for arbitrary slopes, each keeping one envelope chosen by `MAX`. The header has no ISA code, reduction or dispatch threshold, so the Contest profile requires no benchmark. Each call asserts its preconditions once.

## Contracts

### Common Domain

Both structures take a value type `T`: `lng` (the default) or a floating type (`static_assert`).

- `T = lng`, exact: lines `m * x + b` with `|m|, |b| < 2^62` (asserted), so slope and intercept differences fit `lng` and products of two differences fit `lll`; `|m * x|` and `|m * x + b|` must stay below `2^63 - 1` at every queried `x` for every stored line, so the negated forms below also fit.
- Floating `T` (user decision 2026-10-28), approximate: `|m|` and `|b|` are 0 or in `[2^-E, 2^E]` with `E = max_exponent / 4` (256 for `double`; asserted by `cht_detail::inDomain`), so differences of slopes and intercepts stay normal and their products in the hull test neither overflow nor underflow; `m * x + b` must be finite and strictly inside the `NONE` limits at every queried `x` for every stored line. The hull test and the breakpoints are rounded, so a line optimal only on an interval about as wide as the rounding error may be dropped; the result is the computed value of a stored line within `8 eps (1 + max(abs(m x) + abs(b)))` of the true optimum (tested; the worst error seen was below `1 eps`).
- `NONE` is `std::numeric_limits<T>::max()` (min) or `lowest()` (max), returned only when no line is stored; a value never equals it. Both structures keep the lower envelope internally and negate lines and results for the other orientation (`MonotoneCHT` negates when `MAX`, `LineContainer` when not `MAX`), so `d` and `s` hold the negated lines in that case.

### MonotoneCHT<MAX = False, T = lng>

- `addLine(m, b)`: the slope must be at least or at most every stored slope (asserted against the hull's extreme slopes; lines that are not on the hull are dominated, so only the hull's extremes matter). Each call gets the next line id (0, 1, …), also when the line is discarded. Equal slopes keep the better intercept (the earlier line on a tie). Amortized O(1): each line is pushed and popped at most once.
- Hull: `d` holds the internal lower hull with strictly decreasing slopes from front to back; a middle line `g` between `f` and `h` is removed when `(h.b - f.b)(f.m - g.m) <= (g.b - f.b)(f.m - h.m)`, in `lll` for `lng` (exact; a line optimal at one point only is removed, its neighbours tie there). Consecutive breakpoints are then strictly increasing, so for any `x` the values along the hull strictly decrease, tie at most once, then strictly increase.
- Neighbouring lines are compared through differences, `(f.m - g.m) x <= g.b - f.b` (`lll` for `lng`, so exact; for floating `T` close slopes and intercepts subtract exactly, so the comparison errs only at the rounding of the difference, not of `m x + b`, and lines whose values coincide in `T` are still ordered).
- `query(x)`: binary search for the first hull line not worse than its successor; returns `{value, line id}`, or `{NONE, -1}`. O(log(n)). Const.
- `queryMonotone(x)`: moves the pointer `ptr` right while the next line is strictly better and left while the previous line is not worse, then returns as `query`. Correct for any `x` (the strict-then-tie-then-strict shape makes a local optimum global, and the two moves cannot alternate); O(1 + distance moved). For `T = lng` and `x` monotone in either direction across calls, the pointer moves O(n + q) in total: insertions shift it by one per popped line and clamp it into the hull. For floating `T` this amortized bound is not proved (rounding can break unimodality), only the per-call bound.
- Ties (`T = lng`): when two hull lines are optimal at `x`, both queries return the front-most one, so `query` and `queryMonotone` always give the same `{value, line id}` (user decision 2026-10-28). For floating `T` the rounded neighbour comparisons need not be monotone along the hull, so the two queries may return different lines, each within the approximate contract.
- Printing: `os << h` writes the hull's lines in id order (`03-cpp.md`, Printing: a container of functions its functions in id order), as given (`m b` each, negation undone), separated by single spaces, nothing when empty, in O(n * log(n)) time and O(n) space; lines a later one removed from the hull are not printed. The `debugView` hook (`03-cpp.md`, Printing) records `lines` as `(m, b, line id)` front to back (for `MAX = false` the slopes decrease, for `MAX = true` they increase) and `ptr`, the hull position `queryMonotone` starts from.
- Protected helpers: `bad` (the hull test above), `notWorse` (the neighbour comparison above) and `result` (a stored line's value at `x` with the negation undone, and its id).

### LineContainer<MAX = False, T = lng>

- `addLine(m, b)`: any slope; amortized O(log(n)). `s` is a multiset ordered by slope; `p` is the last `x` where the line is optimal (floor division for `lng`, plain division for floating `T`), `INF` for the last line (`LLONG_MAX`, or infinity), and a line whose `p` reaches its successor's is erased (KACTL `LineContainer`).
- Printing: `LineContainer` keeps no line ids, so slope order stands in for the id order of `03-cpp.md` (Printing): `os << c` writes the stored lines in slope order of the internal upper envelope (ascending slope for `MAX = true`, descending for `MAX = false`), as given (`m b` each, negation undone), separated by single spaces, nothing when empty, in O(n) time; a dominated parallel line kept with `p = -INF` prints too. The hook records `lines` as `(m, b, p)`, `p` as stored (`INF` for the last line: `LLONG_MAX`, or infinity).
- Protected helpers: `div` (floor division for `lng`, plain division for floating `T`) and `isect` (sets `x->p` and reports whether `y` is no longer needed, KACTL's).
- `query(x)`: the line with the first `p >= max(x, -INF + 1)`; returns the value or `NONE`. O(log(n)). A worse parallel line inserted first is never erased and keeps `p = -INF` (KACTL keeps it too); every integer breakpoint is at least `LLONG_MIN + 2 = -INF + 1`, so the search skips it and finds the first undominated line, optimal on all `x <= p` including `LLONG_MIN`. For floating `T`, `-INF + 1` is minus infinity and the key is `x`.

### Violated Preconditions

Under `NDEBUG` an out-of-bound slope or intercept can overflow the differences (meaningless breakpoints), and a `MonotoneCHT` slope strictly inside the hull's range is pushed at the front, breaking the hull; every loop still pops at most the stored lines and `queryMonotone` moves within the deque, so all calls terminate.

### Legacy Mapping

No legacy source (`OLD/[1] algorithms.cpp:661-691`, an unfinished complex-number monotone hull, is accounted for in [021-lichao.md](021-lichao.md#legacy-mapping)). Planned names: `queryWitness`, `query (monotone pointer)`, `query (binary search)` → `query` and `queryMonotone`, both returning `{value, line id}` (user decision 2026-10-28: `query` was the value field of the witness form). Catalog aliases: ei1333 `ConvexHullTrickAddMonotone` `add`, `query`, `query_monotone_inc`, `query_monotone_dec` → `addLine`, `query`, `queryMonotone` (non-destructive, either direction); maspypy `CHT_monotone`, suisen `MonotonicCHT` → `MonotoneCHT`; KACTL, Nyaan `LineContainer`, maspypy `CHT`, suisen `ConvexHullTrick` → `LineContainer`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/022-convexhulltrick_tester.cpp`, entry `022-convexhulltrick_tester.py` (driver `_00_contest_runner.py`; three builds; 15 assertion probes). Every group runs for both orientations; for `lng`, every `queryMonotone` is preceded by a const `query` at the same `x` and must return the identical `{value, line id}`, and the returned line must be the front-most optimal one (steepest optimal internal slope, then the earliest identical line). Quick mode runs a box of 2 at depth 3/2, 300 random runs and 3000 lines at scale.

| Operation | Group | Oracle |
|---|---|---|
| `MonotoneCHT` `addLine` (front and back, equal slopes, identical and discarded lines), `query` (through `std::as_const`), `queryMonotone` (increasing, decreasing, constant, random and alternating x, interleaved with insertions at both ends) | `edges`, `crossings` (at, before and after integer and fractional breakpoints, negative ones), `concurrent`, `boundary` (`m * x` or `m * x + b` at `±(2^63 - 2)`, both insertion orders), `extremes` (slopes and intercepts up to `±(2^62 - 1)` with x in {-1, 0, 1}; Library Checker bounds), `exhaustive` (every insertion sequence over a small box, 278k sequences in full, each queried at every x of a window), `random` (5000 runs of up to 12 lines plus 2 * 1250 runs of up to 200 in full), `scale` (2 * 10^5 lines and queries, 4 patterns; 3 * 10^5 in stress) | `__int128` brute force over all added lines; the returned id attains the value; no earlier identical line; a tester-local Li Chao tree at scale (spot-checked against the brute force); total pointer moves at most 3(n + q) + 3 |
| `LineContainer` `addLine` (random, ascending, descending, few distinct and repeated slopes, alternating ends), `query` (including `LLONG_MIN` on a min and a max container) | The same groups | The same brute force; the Li Chao check at scale |
| Tie rule (`lng`) | `ties` (y = x and y = -x at 0, concurrent triples, ties at breakpoints, pointer approaching from both sides) | Expected front-most line id |
| Floating `T` (`double`, `long double`): `addLine`, `query`, `queryMonotone` for both structures | `floating edges`, `floating random` (40 runs of up to 30 lines quick, 400 of up to 80 full; a quarter with integer inputs; x up to 10^6, 1000 or 1), `floating scale` (3000 quick, 10^5 full) | Brute force in `long double` (for `double`) or `_Float128` (for `long double`) within `8 eps (1 + max(abs(m x) + abs(b)))`, eight times the worst error seen; each returned id's line evaluates in `T` exactly to the returned value; a `_Float128` Li Chao oracle at scale |
| `NONE`, `{NONE, -1}` when empty | `edges`, `floating edges` | Literal values (`max()`, `lowest()` for floating `T`) |
| `<<`, `debugView` of both structures | `printing` | Literal text: empty structures, a three-line `MonotoneCHT` after a `queryMonotone` moved its pointer, a `MonotoneCHT` whose front insertion puts id order against hull order, a `MAX` hull (negation undone), a `LineContainer` with a finite and an `INF` breakpoint, a `double` one with an infinite breakpoint |
| Preconditions | `invalid` | `MonotoneCHT` slope and intercept at `±2^62`, slope strictly inside the hull range (min and max), floating slope `1e200` and intercept `1e-200` outside `[2^-256, 2^256]`; `LineContainer` slope and intercept at `±2^62`, `long double` slope `1e1300` |

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 1026 MB; optimized 0.1 + 25.4 s, checked 36.0 + 53.5 s, ASan-UBSan 42.8 + 70.2 s; MEMORY peak 1526 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 1037 MB; optimized 0.1 + 30.3 s, checked 45.7 + 148.9 s, ASan-UBSan 62.0 + 125.5 s; MEMORY peak 1486 MB |
| `01-run.py --mode quick` | Optimized 58.7 + 1.6 s, checked 47.2 + 14.2 s; MEMORY peak 1065 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 1024 MB; optimized 0.1 + 20.8 s, checked 17.6 + 58.3 s, ASan-UBSan 22.9 + 58.1 s; MEMORY peak 851 MB |

Latest per-header run 2026-10-28 on the same machine with CPython 3.14.8, in the optimized, checked and ASan/UBSan builds:

| Command (2026-10-28) | Result |
|---|---|
| `022-convexhulltrick_tester.py --mode quick` | PASS, 2 configurations, 1,855,313 checks per configuration, 15 assertion probes, MEMORY peak 579 MB |
| `022-convexhulltrick_tester.py --mode full --seed 20261028` (GCC 16.2.1) | PASS, 3 configurations, 36,223,679 checks per configuration, 15 assertion probes, MEMORY peak 729 MB |
| `CXX=g++-14 022-convexhulltrick_tester.py --mode full --seed 20261028` (GCC 14.4.1, floor) | PASS, 3 configurations, 36,223,679 checks per configuration, 15 assertion probes, MEMORY peak 731 MB |
| `022-convexhulltrick_tester.py --mode stress --seed 7` | PASS, 3 configurations, 39,701,198 checks per configuration, 15 assertion probes, MEMORY peak 724 MB; seeds 1 to 5 optimized configuration also PASS |
| `02-integration.py` | PASS, 178 standalone and aggregate headers, multi-TU, workspace; MEMORY peak 1592 MB (cap 8192 MB) |
| `03-consistency.py`, `plan.py check` | No errors |

```bash
python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode quick
python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 20261028
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 20261028
python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 1551 MB) and g++-14 (peak 1576 MB), one stress round (peak 605 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 a printing test with a negative breakpoint that divides exactly was added, which kills the mutant 290 (`%` turned into `+` in `div`), and the full runs, the stress round and extraction `testers` were rerun with it and passed.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `MonotoneCHT`'s `<<` prints its lines in id order from a sorted copy, as a container of functions asks, `LineContainer` has the data line of its envelope, and the tester checks a hull whose order differs from the ids. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `302438a70d91`; `05-testing.md`, Coverage), the stage `022-convexhulltrick coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 82 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 58 branches, 7 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 35, 45 and 110, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 9, 12: the failure outcomes of `cht_detail::inDomain`, which only the assertions of `addLine` call.

Mutation sample (2026-12-21, header blob `302438a70d91`): 12 of 12 killed

## Sources

| Source | Actual reading and use |
|---|---|
| KACTL `LineContainer.h` | Multiset with mutable breakpoints, floor-division intersections, the erase cascade. |
| ei1333 `convex-hull-trick-add-monotone`; maspypy `cht_monotone`; suisen `monotonic_convex_hull_trick`; cp-algorithms *Convex hull trick*; OI Wiki *斜率优化* | Deque insertion at either end, monotone queries in both directions, exact cross-multiplied removal test. |

Fetched 2026-10-28 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-28-ds11-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- Row 22 is verified: every operation it lists has a test. `MonotoneCHT::merge`, the merge of two monotone hulls (hitonanode; user decision 2026-11-22), is no longer planned: SUP38 (restructure R3, 2026-12-15) moved `MonotoneCHT::merge` to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for exactly it.
- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions): rollback CHT, `empty`/`size`/`clear`, `CHT_XY` and static envelope pieces (Geometry rows 20 and 41). Single-crossing functions in a monotone hull are planned Esoteric row 74 (`MonotoneCHTFunction`).
- `LineContainer::query` returns the value only (user decision 2026-10-28).
- Geometry row 41 `lowerEnvelope` against this row is an open question of GE14/GE19/GE20 (`duplicates.md`).
- On aarch64 `long double` is already binary128, so the `_Float128` brute force for `long double` lines gains no precision there; the `8 eps (1 + mag)` tolerance was calibrated on x87 and passed the aarch64 quick run.

## Aliases

Search aliases (SUP24, grab --find): convex hull trick, CHT; 斜率优化, 凸包优化, 凸壳优化, 凸包技巧, 动态凸壳.

## History

- 2026-10-28: DS11 first implementation; the tester found the `LLONG_MIN` query defect and the review the narrow value domain of the negated side (both fixed, `boundary` group added) plus two style findings; full (seed 20261028) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-28: `/finish` DS11: floating `T` with an asserted magnitude domain and the front-most tie rule for `lng` (user decisions), tolerance tightened to `8 eps (1 + mag)`; neighbours compared through slope and intercept differences (`notWorse`) after floating stress seed 7 failed on two hull lines `3e-10` apart in slope that evaluated to the same `double`; quick, full on g++ and g++-14 and stress (seeds 1 to 5 and 7) passed.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): the floating oracle type `__float128` became `_Float128`, which aarch64 g++ also provides; quick passed on x86-64 and on aarch64 under qemu-user, full on g++ and g++-14.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-10: `/finish` SUP27 (user decision 2026-11-10): the alias `convex hull trick`, `CHT` restores the `simple` corpus rank that rows added by SUP23 and SUP26 had taken; `14-search_tester.py --mode quick` passed.
