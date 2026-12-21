# 029-weighteddsu.hpp — Evidence

Package DS25. New header. It closes the weighted and parity part of the row 01 legacy handoff ([001-dsu.md](001-dsu.md#legacy-mapping)) and reuses row 09's undo contract ([009-rollbackdsu.md](009-rollbackdsu.md)) by inheritance; row 09 does not depend on this header. Groups are row 00 monoids with `inv` ([000-monoids.md](000-monoids.md#group-contract)). Each call asserts its preconditions once; `WeightedDSU::findSet` asserts and calls the recursive `root`, whose depth is at most `floor(log2(n)) + 1` under union by size.

## Contracts

### Relations and Groups

`G` provides `S` with `==`, an associative `op`, a two-sided identity `e` and a two-sided inverse `inv`, under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract). `G mon = {}` is the constructor's last argument and is kept as `m`, so presets (`Sum<T>`, `Xor<T>`), stateful structs (a runtime modulus) and user groups all work. `G` need not be commutative.

Each vertex `u` carries an unknown value `x_u` in `S`. `uniteSets(u, v, w)` records the relation `x_u^-1 x_v = w`, that is `x_v = op(x_u, w)` (for `Sum`, `x_v - x_u = w`; for `Xor<bool>`, `x_u xor x_v = w`). `diff(u, v)` is `x_u^-1 x_v` as the accepted relations imply it, so `diff(v, u) = inv(diff(u, v))` and `diff(u, v) · diff(v, y) = diff(u, y)`. Relations compose along a chain in chain order, so orientation matters for non-commutative groups.

### WeightedDSU<G>

Vertices `[0, n)`, `0 <= n <= INT_MAX`. Union by size (on equal sizes the first argument's root stays the root) with path compression; representatives are arbitrary and may change after a union.

- `uniteSets(u, v, w)` returns `true` exactly when it merges two components. If `u` and `v` are already connected, it returns `false`. A consistent relation changes nothing; a contradicting one (`diff(u, v) != w`) increments its component's contradiction count and is otherwise ignored, so the potentials always satisfy every accepted relation. `uniteSets(u, u, w)` contradicts exactly when `w != e`.
- `potential(u)`: `x_r^-1 x_u` for `r = findSet(u)`, so it changes when the root changes. It returns a `vector<S>::const_reference`, valid until the next `uniteSets` or `findSet`-based call.
- `diff(u, v)`: asserts that `u` and `v` are connected.
- `contradictions(u)`: the number of contradicting `uniteSets` calls inside `u`'s component, summed through merges. `contradictions(u) == 0` means every recorded relation was accepted; for `Xor<bool>` with `w = true` on every edge this is bipartiteness.
- `findSet`, `isSameSet`, `size`, `count`, `groups` as row 01 `DSU` (`groups` in O(n), groups and members ordered by smallest vertex).
- A root's stored potential is always `e`. A union costs two `op` and one or two `inv`; compressing a node costs one `op`. Bounds: O(alpha(n)) amortized group operations per call, O(n) memory of `S`.
- `Sum<T>` over a signed `T` needs every value and every sum along a chain of relations to be representable, and no value equal to the lowest `T` (negation).
- Printing: `os << d` writes the leader of every vertex in order, separated by single spaces (nothing for `n = 0`), in O(n log(n)) time; it walks parents without compressing, so it takes a `const WeightedDSU`. The `debugView` hook (`03-cpp.md`, Printing) records `leaders`, `potentials` (`x_r^-1 x_u` for each vertex `u` and its leader `r`, which `S` must print) and `contradictions` (each vertex's set count), one sequence each, by the same walk.
- Protected helpers: `root(u)`, the recursive find with path compression that `findSet` calls after its assertion, folding each bypassed parent's potential into the node; `climb(u)`, `{root, x_root^-1 x_u}` by one walk without compression, for printing.

### ParityDSU

Vertices `[0, n)`, `0 <= n <= INT_MAX / 2`. A row 01 `DSU` over `2n` nodes, where node `u` means "same parity as `u`" and node `u + n` "opposite parity of `u`".

- `uniteSets(u, v, w)` records `parity(u) xor parity(v) = w` (`false` same, `true` different) by two DSU unions and returns `true` exactly when `u` and `v` were unrelated before the call (`parity(u, v) == -1`). Every relation is applied: a contradicting one merges a component with its mirror and makes it non-bipartite, as an odd cycle does in a graph. Callers who must reject contradictions check `parity` first.
- `parity(u, v)`: `0` when some chain of relations of even total parity links `u` and `v`, else `1` when an odd chain does, else `-1`. In a component that is not bipartite both exist, so the result is `0` for every pair there.
- `isBipartite(u)`: no odd closed chain in `u`'s component.
- O(alpha(n)) amortized per call, memory O(n).
- Printing: `os << p` writes the inner `DSU`'s `<<`, the leader of each of the `2n` nodes (nodes `u + n` after the first `n`), the DSU shape of `03-cpp.md` (Printing) over the nodes rather than the `n` vertices, since the leaders of `u` and `u + n` together give `u`'s set and parity and `n` leaders alone would lose the parity, in O(n log(n)) time; the hook forwards to the inner `DSU`'s, one sequence of the same leaders.
- `WeightedDSU<Xor<bool>>` differs: it ignores and counts contradicting relations, so its potentials stay a valid 2-colouring of the accepted relations.

### RollbackWeightedDSU<G>

`RollbackDSU` (row 09) plus `WeightedDSU`'s relation contract, without path compression. Depth stays at most `floor(log2(n))`, so every query and `uniteSets` costs O(log(n)) worst case, and `undo` costs O(1) plus one integer copy. Memory O(n + q) for q live records.

- It inherits `findSet`, `isSameSet`, `size`, `count`, `groups` and `snapshot`. It defines its own `uniteSets(u, v, w)`, `undo` and `rollback`, which keep the contradiction counts. Never call `RollbackDSU::uniteSets`, `undo` or `rollback` on it (qualified, or through a base reference).
- History: as row 09, every `uniteSets` call is one record, merging, consistent-redundant or contradicting. `undo` reverts the latest record and restores its component's contradiction count; `rollback(t)` undoes down to `snapshot() == t`. Tokens are counts.
- `climb(u)` (protected): the root of `u` and `x_root^-1 x_u` in one walk, asserting `u` in range. `potential(u)` is its second part, `diff(u, v)` asserts a common root and `contradictions(u)` reads the root.
- Printing: `os << d` writes every vertex's leader (`findSet`) as `WeightedDSU`'s does, and the hook records the same three sequences through `climb`, both in O(n log(n)) time.
- A root's stored potential is never read, so `undo` leaves a separated root's stale value in place.

### Violated Preconditions

Under `NDEBUG`, an out-of-range vertex reads outside the arrays, `diff` across components returns a meaningless product, `ParityDSU(N)` with `N > INT_MAX / 2` overflows `2N`, and a negative size makes `vector` throw `length_error`. `undo` on an empty history returns unchanged, and `rollback(t)` stops at an empty history for `t < 0` and does nothing for `t > snapshot()` (Internals). Every loop and recursion is bounded by the depth or the history length.

### Legacy Mapping

- `OLD/algorithms.cpp:1402–1477` and `OLD/Team Notebook/src/graph/dsu.cpp` `DSU`: `uniteSets(u, v, w)` recorded `x_u - x_v = w`, which is `WeightedDSU<Sum<lng>>::uniteSets(v, u, w)`; `dis` and `getDis` (narrowed to `int`) → `potential`; `is_bip` and `isBipartite` with the default `w = 1` → `ParityDSU::uniteSets(u, v, true)` and `isBipartite`, or `WeightedDSU<Xor<bool>>::contradictions(u) == 0`; `esz` and `getEsiz` → row 09 `RollbackDSUAggregate::edgeCount`.
- Planned `NoncommutativeWeightedDSU` → `WeightedDSU<G>` with a non-commutative `G` (decision recorded in `duplicates.md`, Kept by the Sweep).
- Catalog names: maspypy `get(v)` → `findSet` and `potential`; maspypy `get_path`, noshi91 `distance`, Nyaan and suisen `diff` → `diff`; ei1333 `weight` → `potential`; Nyaan and hitonanode `unite`/`merge` returning `false` on conflict → `isSameSet` and `diff` before `uniteSets`, or `contradictions`; ei1333 `BipartiteGraph` and cp-algorithms parity DSU → `ParityDSU`; OI Wiki extended-domain DSU (k copies, NOI2011 food chain) → `WeightedDSU` over Z/k (`Sum<ModInt>` or a runtime `ModAdd`); maspypy `time()`/`rollback(t)` → `snapshot`/`rollback`.
- SUP27 rename, 2026-11-10: `getSize` → `size`.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `uniteSets`: of `WeightedDSU`.
  - `S x = m.op(m.op(pot[u], w), m.inv(pot[v]));`: `x = x_ru^-1 x_rv`, the potential `rv` takes when it hangs below `ru` (inverted when the swap hangs `ru` below `rv`).
- `RollbackWeightedDSU::undo`: restores the contradiction count of the root, then undoes the `RollbackDSU` entry.
  - Guard, `if (his.empty()) { return; }`: with `NDEBUG` an `undo` on an empty history returns instead of reading `his.back()` and `old.back()` of empty vectors and writing `bad` through the garbage; with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block calls it on a fresh structure and past the history, then checks later valid calls.
- `RollbackWeightedDSU::rollback`: undoes entries until `snapshot()` is `t`.
  - Guard, `while (snapshot() > max(t, 0))`: with `NDEBUG` a negative `t` stops at an empty history instead of calling `undo` forever; with assertions on, `0 <= t` holds and `max(t, 0)` is `t`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/029-weighteddsu_tester.cpp`, entry `029-weighteddsu_tester.py` (driver `_00_contest_runner.py`; three builds; 13 assertion probes). Groups: `Sum<lng>`, `Xor<bool>`, `Perm` (S5 under composition, non-commutative) and `ModAdd` (runtime modulus chosen by the seed from 7, 10^9+7 and 998244353). History groups run 300 rounds each in full mode (30 quick, 1000 stress; `ModAdd` and the rollback `Xor<bool>` half, the n <= 40 group a tenth).

| Operation | Group | Oracle |
|---|---|---|
| `WeightedDSU` `uniteSets` (return value), `findSet`, `potential`, `diff`, `isSameSet`, `size`, `count`, `groups`, `contradictions` | `weightedHistories` over all four groups (n <= 12, 60 steps; `Perm` also n <= 40 with 150 steps), relations true to hidden values 3 times in 4 and random otherwise; half the rounds check after every step, the rest every 16 steps (deeper uncompressed paths) | Brute force: BFS over the accepted relations composes edge labels in chain order (`d[b] = op(d[a], w)`); a relation is accepted when its endpoints were unreachable, and contradiction events are counted per BFS component; `findSet` must be a member and the same vertex for the whole component; exact `groups` order |
| `ParityDSU` `uniteSets` (return value), `parity`, `isBipartite` | `parityHistories` (n <= 10, 40 steps, every pair after every step; relations true to hidden colours 5 times in 6) | Brute force: BFS over (vertex, parity) states using every relation |
| `RollbackWeightedDSU` `uniteSets`, `undo`, `snapshot`, `rollback` (random targets and reused tokens), `climb` through `potential` and `diff`, `contradictions`, inherited queries | `rollbackHistories` over `Sum<lng>`, `Perm`, `Xor<bool>` (n <= 10, 50 steps) | The brute force rebuilt from the live record list after every operation; the `uniteSets` return value against the rebuilt brute force before the call |
| Scale, depth bound | `large`: n = 2 * 10^5 and 2^16 with 4 * 10^5 and 3 * 10^5 operations (full); n = 10^6 with 3 * 10^6 (stress) | Hidden potentials `x` with wrong relations only inside components: `diff == x_v - x_u`; row 01 `DSU` (weighted) and row 09 `RollbackDSU` driven in parallel (rollback) for connectivity, sizes, counts and per-component contradiction counts from a replay of the live records; rollback depth at most `floor(log2(n))`; `ParityDSU` against hidden colours and per-component odd flags |
| `<<`, `debugView` of the three structures | `printing` | Literal text: empty structures; a `WeightedDSU` with a two-level uncompressed path, a contradiction and a singleton, parents unchanged after printing; `Perm` potentials (nested); a `ParityDSU` relation; a `RollbackWeightedDSU` merge and contradiction |
| Empty structures, self relations, copies, non-commutative composition and its swapped order, `undo` of a contradiction, runtime-modulus diffs, empty-group layout | `edges` | Direct values; `sizeof` against a mirror struct without `m` |
| Preconditions | `invalid` | Out-of-range and negative vertices, negative size, `diff` across components, oversized and negative `ParityDSU`, out-of-range `parity` and `isBipartite`, empty `undo`, future `rollback`, rollback `diff` across components, out-of-range `potential` |

A hand mutation check on 2026-10-23 (quick mode, seed 3) caught each of eight seeded faults: union orientation, compression order, the missing inverse on a swapped union, lost contradiction counts on merge and on `undo`, a rollback potential stored unoriented, `climb` composing in reverse, and `parity` preferring odd chains.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 872 MB; optimized 0.2 + 10.8 s, checked 23.9 + 21.2 s, ASan-UBSan 33.4 + 93.9 s; MEMORY peak 1074 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 938 MB; optimized 0.2 + 13.4 s, checked 30.3 + 21.5 s, ASan-UBSan 37.5 + 85.8 s; MEMORY peak 1050 MB |
| `01-run.py --mode quick` | Optimized 51.0 + 1.5 s, checked 26.5 + 12.4 s; MEMORY peak 869 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 887 MB; optimized 0.1 + 18.2 s, checked 10.1 + 41.6 s, ASan-UBSan 13.3 + 166.7 s; MEMORY peak 1176 MB |

Latest per-header runs on the same machine, in the optimized, checked and ASan/UBSan builds: SUP27 on 2026-11-10 did not record counts, so the counted rows are those of 2026-10-23 (CPython 3.14.7).

| Command | Result |
|---|---|
| 2026-11-10 SUP27: `029-weighteddsu_tester.py --mode full` on g++ and g++-14, `--mode stress`, extraction | PASS (counts not recorded) |
| 2026-10-23: `029-weighteddsu_tester.py --mode full --seed 20261023` (GCC 16.2.1) | PASS, 3 configurations, 15,257,795 checks per configuration, 13 assertion probes, MEMORY peak 869 MB |
| 2026-10-23: `CXX=g++-14 029-weighteddsu_tester.py --mode full --seed 20261023` (GCC 14.4.1, floor) | PASS, 15,257,795 checks per configuration, MEMORY peak 849 MB |
| 2026-10-23: `029-weighteddsu_tester.py --mode stress --seed 7` | PASS, 59,186,521 checks per configuration, MEMORY peak 1205 MB |
| 2026-10-23: `02-integration.py` | PASS, 174 standalone and aggregate headers, multi-TU, workspace; MEMORY peak 714 MB |
| 2026-10-23: `03-consistency.py`, `plan.py check` | No errors |

```bash
python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 20261023
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 20261023
python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
```

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 86 MB) and g++-14 (peak 85 MB), one stress round (peak 1241 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `RollbackWeightedDSU::undo` on an empty history returns at once and `rollback` stops at zero records (tagged, two items under Internals), the probe `rollback-potential-past` covers a potential read after a rollback, and the evidence gives the reason `ParityDSU` prints 2n leaders. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. The extraction `lite` stage of `029-weighteddsu.hpp` then found `RollbackWeightedDSU` at 90 lines with what it uses, the two new guards counted, so `RollbackDSU::undo` and `RollbackWeightedDSU::undo` each join two statements on one line (88 lines, tokens unchanged); a second run (`07-checks.py --only`, the same day) passed the full runs, the stress round, the extraction stages and the coverage run on that text and sampled it from master, the records above. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `4b302a525984`; `05-testing.md`, Coverage), the stage `029-weighteddsu coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 104 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 34 branches, 10 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 20, 33, 37, 87, 96, 98, 131, 138, 145 and 164, which the checked build's `--invalid` probes reach in processes the coverage run does not count.
Mutation sample (2026-12-21, header blob `4b302a525984`): 48 of 50 killed; equivalent: 149 dropping the assertion of `ParityDSU::isBipartite`: for u outside [0, n), u or u + n fails the bound assertion of the inner DSU as well (u + n overflows only for u > INT_MAX - n, and then wraps below 0 there too); 446 `u != a.n` in `RollbackWeightedDSU`'s `<<`: u counts up from 0 by one to a bound that is never negative


## Sources

| Source | Actual reading and use |
|---|---|
| maspypy `potentialized_unionfind.hpp`, `rollback_potentialized_unionfind.hpp`; ei1333 `weighted-union-find.hpp`, `bipartite-graph.hpp`; Nyaan `union-find-with-potential.hpp`; suisen `weighted_union_find.hpp`; hitonanode `potentialized_unionfind.hpp`; tko919 `weightedunionfind.hpp`; noshi91 `potentialized_union_find.cpp` | Potentials over groups and their orientation, `size`/`count`/`groups`, rollback by time token, the 2n-node parity DSU. |
| cp-algorithms *Disjoint Set Union*, OI Wiki *并查集* | Distance to the representative, online bipartiteness by parity, extended-domain DSU. |

Fetched 2026-10-23 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-23-ds25ds32ds52-sweep)); the implementation was written from the contract. The Library Checker statements `unionfind_with_potential` and `unionfind_with_potential_non_commutative_group` were not read (the pages render client-side).

## Limits and Handoffs

- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `WeightedDSU::makeSet` from its missing list to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for them exactly (`09-sources.md`, Scope Matching; user decision 2026-12-15).
- Left out with reasons in [00-notes.md](00-notes.md#ds25ds32ds52-omissions): a persistent weighted DSU.
- Row 09 owns the generic undo substrate, row 63 drives rollback structures for offline deletion, and Graphs `026-dynamic_connectivity.hpp` owns bipartiteness under deletions. Component-wide actions with point reads are row 65 `DualDSU`.

## Aliases

Renamed aliases (SUP27, 2026-11-10): `getSize`.

Search aliases (SUP24, grab --find): 并查集, 并查集应用, 带权并查集, 边带权并查集, 种类并查集, 扩展域并查集, 奇偶并查集, 可撤销带权并查集, 二分图判定.

## History

- 2026-10-23: DS25 first implementation (user decisions: `ParityDSU` as a 2n-node DSU, `inv` on row 00 `Sum`/`Xor`); the review's 7 findings were fixed across the package (here `findSet` split from the recursive `root` and a negative `ParityDSU` probe); full (seed 20261023) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
- 2026-11-10: SUP27 rename (`getSize` → `size`); full on g++ and g++-14, stress and extraction passed.
