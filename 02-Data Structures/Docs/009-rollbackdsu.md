# 009-rollbackdsu.hpp — Evidence

Package DS03, a new header. It carries the row 01 legacy handoff ([001-dsu.md](001-dsu.md#legacy-mapping)): the old DSU's component edge counts `esz`/`getEsiz` (`OLD/algorithms.cpp:1402–1477`) are `RollbackDSUAggregate::edgeCount`. Preconditions are `assert`s checked once per call.

## Contracts

### RollbackDSU

Vertices are `[0, n)` with `0 <= n <= INT_MAX`. Union by size; on equal sizes the first argument's root stays the root. Representatives are arbitrary.

- There is no path compression: `findSet` follows parents. Union by size keeps every depth at most `floor(log2(n))`, because each step up at least doubles the subtree size, so `findSet`, `isSameSet`, `size` and `uniteSets` cost O(log(n)) worst case. That worst-case bound is what keeps rollback sound: path compression's amortized bound does not survive undo.
- History: every `uniteSets` call appends exactly one record, merging or redundant (self-loops included).
  - `undo()` reverts the latest record in O(1) and asserts a nonempty history.
  - `snapshot()` is the record count, used as a token.
  - `rollback(t)` asserts `0 <= t <= snapshot()` and undoes records until `snapshot() == t`, in O(snapshot() − t).
  - A token is a count: after undoing below it and adding new records, it names the new prefix of that length. Copies are independent snapshots.
- `count()` is the number of components.
- `groups()` runs in O(n) by a memoized walk; groups are ordered by smallest vertex and members ascend, as in row 01 `DSU::groups`.
- Memory is O(n + q) for q live records.
- `os << d` writes the representative of every vertex in order, separated by single spaces (nothing for `n = 0`), in O(n * log(n)) time and O(1) extra space. The `debugView` hook (`03-cpp.md`, Printing) records the same representatives as one sequence. No member is a helper: the row names every one.

### RollbackDSUAggregate<M>

`M` provides `S` and `op(a, b)`, commutative and associative, under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract): `RollbackDSUAggregate(a, mon = {})` keeps it as `m`, so static presets, stateful structs and `Monoid` lambdas all work. `e()` is not used. Commutativity is needed because which root absorbs the other depends on sizes, not on argument order. The constructor takes the initial vertex values `a`; `n = a.size()`.

- It inherits `findSet`, `isSameSet`, `size`, `count`, `groups` and `snapshot`, and defines its own `uniteSets`, `undo` and `rollback`, which also maintain the aggregates. Never call `RollbackDSU::uniteSets`, `undo` or `rollback` on an aggregate (qualified, or through a base reference): they skip the aggregate state.
- `componentValue(u)` is `op` over `a[w]` for every member `w` and over every live `addValue` on the component. It returns `vector<S>::const_reference`, valid until the next mutation.
- `addValue(u, x)` records one entry (counted by `snapshot`, reverted by `undo`) and folds `x` into `u`'s component. History is LIFO, so an `addValue` is reverted before any union that formed its component, which makes it the same as folding `x` into `u`'s own value.
- `edgeCount(u)` is the number of live `uniteSets` records whose endpoints lie in `u`'s component, merging and redundant, self-loops included: the legacy `esz`. `edgeCount(u) - size(u) + 1` is the component's cycle rank, so `edgeCount(u) >= size(u)` exactly when the component has a cycle (multi-edges and self-loops count).
- Each record saves the touched root's value and edge count, and `undo` restores them, so `M` needs no inverse. Memory is O(n + q) values of `S`.
- `uniteSets` and `addValue` cost O(log(n)) plus one `op`; `undo` costs O(1) plus one copy of `S`. Edge counts are `int`: at most `INT_MAX` live records.
- Printing: `os << g` is the inherited `RollbackDSU` output (each vertex's representative). The aggregate's own `debugView` hook records three sequences indexed by vertex: `leaders` (each representative), `values` (`componentValue`) and `edges` (`edgeCount`).

### Violated Preconditions

Under `NDEBUG`, an out-of-range vertex reads outside the arrays (undefined). `undo` on an empty history returns unchanged, and `rollback(t)` stops at an empty history for `t < 0` and does nothing for `t > snapshot()` (Internals). Every loop is bounded by the depth or the history length.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `RollbackDSU::undo`: pops the latest history entry and, for a merge, detaches the merged root.
  - Guard, `if (his.empty()) { return; }`: with `NDEBUG` an `undo` on an empty history returns instead of reading `his.back()` of an empty vector and writing through its garbage; with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block calls it on a fresh structure and past the history, then checks later valid calls.
- `RollbackDSU::rollback`: undoes entries until `snapshot()` is `t`.
  - Guard, `while (snapshot() > max(t, 0))`: with `NDEBUG` a negative `t` stops at an empty history instead of calling `undo` forever; with assertions on, `0 <= t` holds and `max(t, 0)` is `t`.
- `RollbackDSUAggregate::undo`: restores the root's value and edge count, then undoes the `RollbackDSU` entry.
  - Guard, `if (his.empty()) { return; }`: as in `RollbackDSU::undo`, before reading `his.back()` and `old.back()`.
- `RollbackDSUAggregate::rollback`: as in `RollbackDSU`.
  - Guard, `while (snapshot() > max(t, 0))`: as in `RollbackDSU::rollback`.

### Legacy Mapping

- `historySize` (planned row) left the row by the user's decision of 2026-10-17: `snapshot()` returns the history length.
- `RollbackDSUAggregate::contradictions` (planned row) became `edgeCount` by the user's decision of 2026-10-17. Potential and parity contradictions belong to row 29.
- `esz`, `getEsiz` (`OLD/algorithms.cpp`) → `edgeCount`.
- Catalog names: KACTL `time()`/`rollback(t)`, Nyaan `get_state()`/`rollback(state)`, tko919 `get()` and maspypy `time()` → `snapshot`/`rollback`; ACL `leader` → `findSet`; hitonanode `set_weight` → `addValue` (folding instead of overwriting); maspypy and hitonanode `reset()` → `rollback(0)`.
- SUP27 rename, 2026-11-10: `getSize` → `size`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/009-rollbackdsu_tester.cpp`, entry `009-rollbackdsu_tester.py` (driver `_00_contest_runner.py`, three builds, 10 assertion probes).

| Operation | Group | Oracle |
|---|---|---|
| `uniteSets` (return value), `undo`, `snapshot`, `rollback`, `findSet`, `isSameSet`, `size`, `count`, `groups` | `baseHistories` (n <= 12 with 60 steps, n <= 60 with 200 steps; self-loops, redundant unions, tokens reused after undos) | Brute force from the live record list: BFS components; `findSet` must be a member and the same vertex for the whole component; exact `groups` order |
| `componentValue`, `addValue`, `edgeCount`, aggregate `uniteSets`, `undo`, `rollback` | `aggregateHistories<SumMax>` (sum mod 1e9+7, maximum and its multiplicity), `<Or>` (`bool` storage); final `rollback(0)` | Brute force: per-component fold of initial values and `addValue` operands; edge counts from unite records |
| Depth bound and large histories | `large`: n = 2 * 10^5 and 2^16 with up to 4 * 10^5 steps of unions and batch rollbacks (full); n = 10^6 with 3 * 10^6 steps (stress) | Checkpoints rebuild row 01's path-compressed `DSU` from the live edges (count, sizes, 2000 random pairs); maximum depth at most `floor(log2(n))` |
| Empty structure, copies, self-loops, redundant counts, `bool` aggregate; runtime monoid state | `edges` | Direct values; component sums modulo a member modulus (5 and 10^9+7) through unions, `addValue` and `rollback` |
| `<<`, `debugView` (both structs) | `printing` | Literal text of a 4-vertex value with two unions and after `undo`, the empty value; an aggregate of three `lng` values after a union, a redundant union and an `addValue`, after `rollback(0)`, and empty |
| Preconditions | `invalid` | Out-of-range and negative vertices, empty `undo`, future and negative `rollback`, negative size, aggregate empty `undo`, future `rollback`, out-of-range `addValue` |

## Commands and Results

Machine: Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.7; the runner's optimized, checked and ASan/UBSan builds.

Library-wide runs of 2026-11-10 (SUP25; seed 42, beside the other suites, build cache emptied before each cold run), all passed. Times are compile + run seconds for this suite.

| Command | Pre-flight quick peak | Optimized | Checked | ASan-UBSan | MEMORY peak |
|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 782 MB | 0.2 + 2.6 | 17.0 + 3.6 | 19.4 + 21.9 | 994 MB |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 854 MB | 0.2 + 2.8 | 26.7 + 5.3 | 33.4 + 17.2 | 1035 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | | 23.5 + 0.6 | 20.8 + 2.4 | | 786 MB |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 789 MB | 0.1 + 5.1 | 6.7 + 8.8 | 8.2 + 54.7 | 848 MB |

Package runs:

| Date | Command | Result |
|---|---|---|
| 2026-11-10 (SUP27) | full on g++ and g++-14, stress, and `python3 '96-Local Testing/05-extraction.py'` on this header | passed (counts not recorded) |
| 2026-10-17 (DS04/DS05/DS06/DS47) | `python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 20261017` (GCC 16.2.1) | PASS, 3 configurations, 3,714,962 checks per configuration, 10 assertion probes, MEMORY peak 502 MB |
| 2026-10-17 (DS04/DS05/DS06/DS47) | `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 20261017` (GCC 14.4.1, floor) | PASS, 3,714,962 checks per configuration, MEMORY peak 525 MB |
| 2026-10-17 (DS04/DS05/DS06/DS47) | `python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode stress --seed 7` | PASS, 27,165,990 checks per configuration, MEMORY peak 824 MB |
| 2026-10-17 (DS04/DS05/DS06/DS47) | `python3 '96-Local Testing/02-integration.py' --sanitizers` | PASS: 156 standalone and aggregate headers, scalar and available-AVX2 multi-TU, workspace, sanitizer self-tests; MEMORY peak 1834 MB |
| 2026-10-17 (DS04/DS05/DS06/DS47) | `python3 '96-Local Testing/03-consistency.py'` | no errors |

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 77 MB) and g++-14 (peak 68 MB), one stress round (peak 805 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `undo` on an empty history returns without touching the arrays, in `RollbackDSU` and `RollbackDSUAggregate`, `rollback` stops at zero records, and both are tagged, with four items under Internals and a test under NDEBUG. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. The extraction `lite` stage of `029-weighteddsu.hpp` then found `RollbackWeightedDSU` at 90 lines with what it uses, the two new guards counted, so `RollbackDSU::undo` and `RollbackWeightedDSU::undo` each join two statements on one line (88 lines, tokens unchanged); a second run (`07-checks.py --only`, the same day) passed the full runs, the stress round, the extraction stages and the coverage run on that text and sampled it from master, the records above. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `5a6ea97e25d1`; `05-testing.md`, Coverage), the stage `009-rollbackdsu coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 74 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 27 branches, 7 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 12, 26, 32, 36, 78, 94 and 102, which the checked build's `--invalid` probes reach in processes the coverage run does not count.
Mutation sample (2026-12-21, header blob `5a6ea97e25d1`): 47 of 50 killed; equivalent: 264 `u != a.n` in `RollbackDSU`'s `<<`: u counts up from 0 by one to a bound that is never negative; 269 the same loop in its debugView; 299 the same loop in `RollbackDSUAggregate`'s debugView


## Sources

| Source | Actual reading and use |
|---|---|
| KACTL `UnionFindRollback.h`, ei1333 `union-find-undo.hpp`, Nyaan `rollback-union-find.hpp`, suisen `undo_union_find.hpp`, maspypy `rollback_unionfind.hpp`, hitonanode `undo_unionfind.hpp`, tko919 `rollbackunionfind.hpp`, cp-algorithms *Deleting from a data structure* | Time tokens, recording redundant unions (ei1333, hitonanode, tko919) or not (KACTL, Nyaan, suisen, maspypy), `groups`, why amortized path compression is unusable. |
| suisen `undo_union_find_component_sum.hpp`, hitonanode `undo_monoid_unionfind.hpp` | Commutative component aggregates; undoable component weights (`addValue`). |

Fetched 2026-10-17 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-17-ds30ds31ds03ds51-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- Left out, with reasons in [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions): `makeSet`, a reporting `undo`, union by rank, a history-clearing `snapshot`, `reset`.
- Row 29 owns potential and parity DSUs and their rollback variant; row 63 drives this structure for offline deletion; Graphs `026-dynamic_connectivity.hpp` owns connectivity orchestration.
- Probe passes predate the 2026-11-12 runner fix; the package's next run rechecks them.

## Aliases

Renamed aliases (SUP27, 2026-11-10): `getSize`.

Search aliases (SUP24, grab --find): 并查集, 可撤销并查集, 可回滚并查集, 撤销并查集.

## History

- 2026-10-17: DS03 first implementation and verification (user decisions on `snapshot`, `edgeCount`); `rollback(t)` bounded for `t < 0` under `NDEBUG`; the independent review found no defect in this header and added the `rollback` cost to the complexity line.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract for `RollbackDSUAggregate`, stateful-monoid test); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 502/525/824 MB.
- 2026-11-07: SUP24 added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-10: SUP27 rename (`getSize` → `size`); full on g++ and g++-14, stress and extraction passed.
