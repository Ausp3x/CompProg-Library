# 035-persistentarray.hpp — Evidence

Package DS31. New header; no legacy source. A fully persistent array by 2^B-ary path copying; row 10's `PersistentDSU` is built on it. Each call asserts its preconditions once.

## Contracts

### PersistentArray<T, B>

`T` is copyable and default-constructible (`T()` pads the last leaf chunk). `1 <= B <= 8`, `k = 2^B`, default `B = 3` ([Benchmarks](#benchmarks)); `0 <= n <= INT_MAX`.

- Layout: values live in leaf chunks of `k` (`val`), internal nodes hold `k` child ids (`ch`), and `h` is the least height with `k^(h + 1) >= n`; when `h = 0` the root is a leaf chunk. Index `p` is read in base `k` from the digit at shift `B * h` down to the leaf digit. Versions are dense ids from 0 (the build), and `roots[v]` is version `v`'s root.
- Build from a vector: O(n) time; `max(ceil(n / k), 1) * k` values plus about `n / (k - 1)` child ids. Children past the last chunk point at a valid node and are never followed for `p < n`.
- Build from `(n, x)`: one internal node of `k` zero ids and one leaf chunk of `k` copies of `x`. Id 0 names both, so node 0 serves every level and every path ends in the shared chunk. Construction takes O(k + log_k(n)) time and O(k) memory even for `n = INT_MAX`; row 10 starts a DSU of size n this way without O(n) work.
- `get(v, p)`: `h` child reads. Returns `vector<T>::const_reference` into `val`, valid until the next `set` (pool growth reallocates).
- `set(v, p, x)`: branches from any version (full persistence). It copies the `h` internal nodes and the leaf chunk on `p`'s path, shared fill nodes included, so no other version changes, and returns the new id `versionCount() - 1`. Each set adds exactly `h * k` ids and `k` values. `x` is taken by value, so passing a reference from `get` is safe.
- `toVector(v)` returns version `v` as a vector by DFS in O(n); `versionCount()` is the number of versions.
- Pools hold fewer than 2^31 entries (int ids). Copies are independent snapshots.
- `os << a` writes the latest version (`versionCount() - 1`) in index order, separated by single spaces (nothing for `n = 0`), in O(n) time and workspace through `toVector`. The `debugView` hook (`03-cpp.md`, Printing) records every version as a node `v: {values}` in version order, in O(n * versionCount()). Memory from a fill value is O(k * (s * log_k(n) + 1)) for s sets, against O(n + k * s * log_k(n)) from a vector.
- The protected `clone(t, leaf)` appends a copy of node `t` (of leaf chunk `t` when `leaf`) to its pool and returns the copy's id; `set` clones the root-to-leaf path with it.

Arity tradeoff: `get` costs `log_k(n)` reads and `set` copies `k * log_k(n)` words. Memory per set is smallest at `k = 2` or `4`, and reads get cheaper as `k` grows. The default `B = 3` is a time and memory compromise: fastest on the Library Checker-shaped DSU workload and the mixed array workload at 2 * 10^5, and within 30% of the fastest arity everywhere measured. `B = 4` is up to 23% faster on the 10^6-scale workloads but stores 1.4–1.7 times as much.

### Violated Preconditions

Under `NDEBUG` a bad version id reads `roots` out of range (undefined). An out-of-range `p` reaches some stored chunk: digits are masked, padding children are valid, and both builds hold at least one chunk. A negative fill size builds an empty array. No loop runs past `h` levels.

### Legacy Mapping

No legacy code. Catalog forms of the same operations: Nyaan `update(root, k, v)`, ei1333 `mutable_get`, hitonanode `ch`/`set`, tko919 `set` and maspypy `set` are `set`; suisen `dump` is `toVector`; ei1333 and hitonanode `build(vector)` and maspypy `new_node(vector)` are the vector build.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/035-persistentarray_tester.cpp`, entry `035-persistentarray_tester.py` (driver `_00_contest_runner.py`; three builds; 7 assertion probes).

| Operation | Group | Oracle |
|---|---|---|
| Both builds, `get`, `set`, `toVector`, `versionCount` | `branching<T, B>` for every `n <= 140` (300 in stress, 40 in quick): B = 1, 2, 3 (`int`), 4 (`lng`), 3 (`string`), 2 (`bool`), vector and fill builds; sets branch from the latest, the root or a random version | Full copy of the array per version; every version's `toVector` and every `get` compared for `n <= 64` |
| Larger arities and sizes | `branching` for n in 255–257, 4095–4097, 32768, 32769 with B = 3, 4 (fill), 8 | Same copies, checked on every 37th and the last version |
| Memory accounting | `branching` | `h` is minimal; the fill build holds exactly `k` ids and `k` values; each set adds exactly `h * k` ids and `k` values |
| Long histories | `large<B>`: n = 10^5 with 2 * 10^5 sets (B = 3), 65536 (B = 1), 100003 (B = 4) in full; 10^6 sets on n = 10^6 (B = 3) and 5 * 10^5 on 2^20 (B = 2) in stress | Offline DFS over the version tree with one mutable array answers sampled `get`s |
| Aliasing, copies, empty arrays, `n = INT_MAX` fill with B = 1, B = 8 | `edges` | Direct values |
| `<<`, `debugView` | `printing` | Literal text of a 3-value array with three branching sets (the latest version, then every version), a fill build with one set, and the empty array |
| Preconditions | `invalid` | Bad versions in `get`, `set`, `toVector`; out-of-range and negative positions; negative fill size |

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25) on an Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, with the build cache emptied before each cold run. Each passed; the times are this tester's compile + run.

| Command (2026-11-10) | Result |
|---|---|
| `01-run.py --mode full` (GCC 16.2.1) | Pre-flight quick peak 814 MB; optimized 0.2 + 3.9 s, checked 24.1 + 5.7 s, ASan-UBSan 29.6 + 16.6 s; MEMORY peak 1022 MB |
| `CXX=g++-14 01-run.py --mode full` (GCC 14.4.1) | Pre-flight quick peak 882 MB; optimized 0.3 + 5.0 s, checked 36.2 + 11.8 s, ASan-UBSan 42.8 + 24.4 s; MEMORY peak 1035 MB |
| `01-run.py --mode quick` | Optimized 48.2 + 2.8 s, checked 27.3 + 8.5 s; MEMORY peak 809 MB |
| `01-run.py --mode stress --rounds 1` | Pre-flight quick peak 820 MB; optimized 0.1 + 3.7 s, checked 9.9 + 9.1 s, ASan-UBSan 11.6 + 23.2 s; MEMORY peak 1030 MB |

Latest per-header run 2026-10-17 on the same machine with CPython 3.14.8, in the optimized, checked and ASan/UBSan builds. MEMORY peaks are dominated by compilation.

| Command (2026-10-17) | Result |
|---|---|
| `035-persistentarray_tester.py --mode full --seed 20261017` (GCC 16.2.1) | PASS, 2,863,577 checks per configuration, 7 assertion probes, MEMORY peak 588 MB |
| `CXX=g++-14 035-persistentarray_tester.py --mode full --seed 20261017` (GCC 14.4.1) | PASS, 2,863,577 checks per configuration, 7 assertion probes, MEMORY peak 589 MB |
| `035-persistentarray_tester.py --mode stress --seed 7` | PASS, 3 configurations, 5,413,519 checks per configuration, MEMORY peak 959 MB |
| `02-integration.py --sanitizers` | PASS: 153 standalone and aggregate headers, `999-all.hpp` in two translation units, scalar and AVX2, workspace, sanitizer self-tests; MEMORY peak 1820 MB |
| `03-consistency.py` | No errors |

A hand mutation check (temporary header copies, quick mode seed 7, `-O2 -DNDEBUG`) detected 5 of 5 injected faults: the leaf chunk not copied by `set`, a wrong digit shift in `get`, the fill value ignored, a non-minimal height, and a `toVector` overrun.

```bash
python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 20261017
CXX=g++-14 python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 20261017
python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-Data Structures/035-persistentarray_benchmark.py' --runs 5
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
```

SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (1 struct). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 85 MB) and g++-14 (peak 85 MB), one stress round (peak 1019 MB), extraction `ops`, `testers` and `lite`, and the coverage run and mutation sample below. Its mutation stage first failed only for want of those lines, and once they were written `python3 '96-Local Testing/04-mutation.py' check` passed on the 17 headers and 6 Lite forms. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.

Review (2026-12-21): three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `toVector` calls its walk without an `if (n)` test, since the walk stops once it holds n values. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run; its mutation stage sampled the changed lines and failed only for want of the lines above. `04-mutation.py check` then passed on the 17 headers and 6 Lite forms.

Coverage run (2026-12-21, header blob `e28195d330c4`; `05-testing.md`, Coverage), the stage `035-persistentarray coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 50 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 18 branches, 5 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 26, 31, 39 and 50, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 16: a size assertion whose failing input the tester does not build: more than INT_MAX values, 2 GB and more.

Mutation sample (2026-12-21, header blob `e28195d330c4`): 20 of 20 killed

## Benchmarks

Driver `96-Local Testing/02-Data Structures/035-persistentarray_benchmark.py` (C++ `035-persistentarray_benchmark.cpp`), which rewrites the header's default `B` in a temporary copy, so `PersistentDSU` runs on each arity. Run 2026-10-17 with no other suite running: Intel Core i9-11900H, GCC 16.2.1 `-std=gnu++20 -O2 -DNDEBUG`, seed 20261017, 5 runs, median seconds. The pool is the bytes of `ch`, `val` and `roots`, without vector slack. Checksums agree across arities.

Workloads:
- `array-mixed`: half `set` and half `get` on random versions.
- `array-chain`: q sets on the latest version, then q gets on random versions.
- `dsu-checker`: the Library Checker shape; query i acts on a random earlier version, half `uniteSets`, half `isSameSet`.
- `dsu-chain`: q unions on the latest version, then q `isSameSet` + `size` on random versions.

Each cell is median seconds / pool MB.

| Workload | n | q | B = 1 | B = 2 | B = 3 (default) | B = 4 | B = 5 |
|---|---|---|---|---|---|---|---|
| array-mixed | 2 * 10^5 | 10^6 | 0.391 / 72.1 | 0.245 / 71.6 | **0.218** / 94.3 | 0.263 / 155.2 | 0.286 / 246.7 |
| array-mixed | 10^6 | 10^6 | 0.550 / 85.7 | 0.307 / 83.2 | 0.279 / 112.9 | **0.254** / 158.4 | 0.286 / 249.7 |
| array-chain | 10^6 | 10^6 | 1.386 / 156.4 | 0.792 / 156.4 | 0.578 / 217.4 | **0.446** / 309.0 | 0.495 / 492.1 |
| dsu-checker | 2 * 10^5 | 2 * 10^5 | 0.123 / 28.3 | 0.066 / 28.3 | **0.051** / 37.5 | 0.074 / 62.0 | 0.088 / 98.7 |
| dsu-checker | 10^6 | 10^6 | 0.950 / 156.5 | 0.511 / 156.5 | 0.529 / 217.6 | **0.478** / 309.2 | 0.551 / 492.5 |
| dsu-chain | 2 * 10^5 | 2 * 10^5 | 0.745 / 47.3 | 0.435 / 47.3 | 0.316 / 62.6 | 0.277 / 103.5 | **0.274** / 164.8 |

`B = 3` is within 30% of the fastest arity on every row and stores 1.3–1.4 times the minimum; `B = 4` wins the 10^6-scale rows by up to 23% at 1.4–1.7 times `B = 3`'s memory. A caller can pass `B` explicitly.

## Sources

| Source | Actual reading and use |
|---|---|
| Nyaan `persistent-array.hpp`, ei1333 `persistent-array.hpp`, suisen `persistent_array.hpp`, hitonanode `persistent_array.hpp`, tko919 `persistentarray.hpp`, maspypy `dynamic_array.hpp` | 2^B-ary path copying and its arity defaults (3 or 4), fill construction with shared nodes, `dump`, in-place set (left out). |

Fetched 2026-10-17 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-17-ds30ds31ds03ds51-sweep)); the implementation was written from the contract.

## Limits and Handoffs

- k-ary path copying is kept beside row 18's binary `PersistentSegmentTree` get/set as a different time and memory tradeoff (decided 2026-10-17, `duplicates.md`, Keeps).
- Left out with reasons in [00-notes.md](00-notes.md#ds30ds31ds03ds51-omissions): in-place set, `size`, node pools and garbage collection, the persistent block array.

## Aliases

Search aliases (SUP24, grab --find): 可持久化块状数组, 可持久化数组, 持久化数组, 路径复制.

## History

- 2026-10-17: DS31 first implementation and verification; the fill build shrank to one shared node after a mutation check; after the review an empty vector build holds one chunk and the default-arity wording matches the benchmark; full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06): the inventory's `build` became `ctor` (the vector and fill constructors), so `96-Local Testing/05-extraction.py ops` resolves them; no code changed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs above passed.
