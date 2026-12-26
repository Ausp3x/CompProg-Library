# 035-persistentarray.hpp

## Overview

This header keeps every version of a list. Each change makes a new version, and leaves the old ones as they were. You can read any version, and start a change from any version, not only from the newest one. Both take only a few steps, even in a very long list. If you also need the sum or the minimum of a range, use [`PersistentSegmentTree`](018-persistentsegmenttree.md) instead.

**Terms:**

- **Version:** one state of the data. The versions have the numbers 0, 1, 2, and so on, in the order in which they were made.

### How to Use It

To use this header, write `#include "02-Data Structures/035-persistentarray.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The library writes `lng` for a whole number with 64 bits.

```cpp
// Make an array whose version 0 is the list 5, 1, 4.
vector<int> list = {5, 1, 4};
PersistentArray<int> a(list);

// Make a new version from version 0, with 9 at position 1.
// The result is the number of the new version.
int b = a.set(0, 1, 9);    // = 1

// Make another version from version 0, with 7 at position 2.
int c = a.set(0, 2, 7);    // = 2

// Read the element at position 1 in the versions 0, 1, and 2.
a.get(0, 1);               // = 1
a.get(b, 1);               // = 9
a.get(c, 1);               // = 1
```

```cpp
// Read the whole list of version 1, and then of version 2.
a.toVector(b);             // = {5, 9, 4}
a.toVector(c);             // = {5, 1, 7}

// Count the number of versions.
a.versionCount();          // = 3

// Make an array with a billion zeros. This takes almost no time and almost no memory.
PersistentArray<lng> z(1000000000, 0);

// Make a new version from version 0, with 5 at the last position. Then read this element.
z.set(0, 999999999, 5);    // = 1
z.get(1, 999999999);       // = 5
```

### Good to Know

The most important points come first.

- **Old references:** `a.get(v, p)` returns a reference. Do not use it after the next `a.set`. Store the value instead, such as `int x = a.get(v, p)`.
- **Valid arguments:** the version must exist, and the position must be inside the list. Otherwise the program stops at an `assert`.
- **Same list again:** `a.set(v, p, a.get(v, p))` makes a new version that is equal to version `v`. Any position `p` works.
- **Memory:** each `a.set` copies a few small blocks. In a list of a million `int` values, one call adds about 224 bytes, so 100,000 calls add about 22 MB.
- **Block length:** `PersistentArray<int, B>` works with blocks of 2 to the power of `B` elements. `B` must be from 1 to 8, and it is 3 if you leave it out. With 4, `get` is faster, but each `set` needs more memory.
- **Printing:** `cout << a` writes the elements of the newest version, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`T`:** the type of the elements, such as `int`

**Symbols in the Last Column:**

- ***k*:** the length of a block, which is 8 unless you choose another `B`
- ***log_k*:** the logarithm with base *k*
- ***n*:** the length of the list
- ***s*:** the number of calls of `set`

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="f3fb6cbf" data-bound="O(n); M"><td><code>PersistentArray&lt;T&gt; a(list)</code></td><td>An array whose version 0 has the elements of <code>list</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>k</i> <i>s</i> <i>log_k</i> (<i>n</i>))</span></td></tr>
<tr data-seen="f3fb6cbf" data-bound="O(k + log_k(n)); O(k * s * log_k(n) + k)"><td><code>PersistentArray&lt;T&gt; a(n, x)</code></td><td>An array whose version 0 has <code>n</code> copies of <code>x</code><br><span class="more">Use it for a long list in which only few positions ever change</span></td><td class=time>O(<i>k</i> + <i>log_k</i> (<i>n</i>))<br><span class="more">O(<i>k</i> <i>s</i> <i>log_k</i> (<i>n</i>) + <i>k</i>)</span></td></tr>
<tr data-seen="2049cc5d" data-bound="Q; O(1)"><td><code>a.get(v, p)</code><br><code class="more">const T &amp;</code></td><td>The element at position <code>p</code> of version <code>v</code></td><td class=time>O(<i>log_k</i> (<i>n</i>))<br><span class="more">O(1)</span></td></tr>
<tr data-seen="028a447d"><td><code>a.toVector(v)</code><br><code class="more">vector&lt;T&gt;</code></td><td>All elements of version <code>v</code> in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="1f81b241" data-bound="O(1); O(1)"><td><code>a.versionCount()</code><br><code class="more">int</code></td><td>The number of versions, with version 0 included</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c523e4d7" data-bound="U; O(k * log_k(n))"><td><code>a.set(v, p, x)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the element <code>x</code> at position <code>p</code><br>Returns the number of the new version</td><td class=time>O(<i>k</i> <i>log_k</i> (<i>n</i>))<br><span class="more">O(<i>k</i> <i>log_k</i> (<i>n</i>))</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it. Paste `01-Core/01-template.hpp`. Then paste all of `PersistentArray`, lines 7–75 of [`035-persistentarray.hpp`](<../035-persistentarray.hpp>).

## Contracts

### Scope

Package DS31. New header; no legacy source. A fully persistent array by 2^B-ary path copying; row 10's `PersistentDSU` is built on it. Each call asserts its preconditions once.

- k-ary path copying is kept beside row 18's binary `PersistentSegmentTree` get/set as a different time and memory tradeoff (decided 2026-10-17, `duplicates.md`, Keeps).
- Left out with reasons in [00-notes.md](00-notes.md#ds30-ds31-ds03-and-ds51-2026-10-17): in-place set, `size`, node pools and garbage collection, the persistent block array.

### Violated Preconditions

- Under `NDEBUG` a bad version id reads `roots` out of range (undefined).
- An out-of-range `p` reaches some stored chunk: digits are masked, padding children are valid, and both builds hold at least one chunk.
- A negative fill size builds an empty array. No loop runs past `h` levels.

### PersistentArray

- **Input:** `T` is copyable and default-constructible (`T()` pads the last leaf chunk). `1 <= B <= 8`, `k = 2^B`, default `B = 3` ([Benchmarks](#benchmarks)); `0 <= n <= INT_MAX`. Pools hold fewer than 2^31 entries (int ids).
- **Methods:**
  - Build from a vector: O(n) time; `max(ceil(n / k), 1) * k` values plus about `n / (k - 1)` child ids. Children past the last chunk point at a valid node and are never followed for `p < n`.
  - Build from `(n, x)`: one internal node of `k` zero ids and one leaf chunk of `k` copies of `x`. Id 0 names both, so node 0 serves every level and every path ends in the shared chunk. Construction takes O(k + log_k(n)) time and O(k) memory even for `n = INT_MAX`; row 10 starts a DSU of size n this way without O(n) work.
  - `get(v, p)`: `h` child reads. It returns a `vector<T>::const_reference` into `val`.
  - `set(v, p, x)`: branches from any version (full persistence). It copies the `h` internal nodes and the leaf chunk on `p`'s path, shared fill nodes included, so no other version changes, and returns the new id `versionCount() - 1`. Each set adds exactly `h * k` ids and `k` values. `x` is taken by value, so passing a reference from `get` is safe.
  - `toVector(v)` returns version `v` as a vector by DFS in O(n); `versionCount()` is the number of versions.
- **Valid Until:** a reference from `get` is valid until the next `set` (pool growth reallocates). Copies are independent snapshots.
- **Cost:**
  - Arity tradeoff: `get` costs `log_k(n)` reads and `set` copies `k * log_k(n)` words. Memory per set is smallest at `k = 2` or `4`, and reads get cheaper as `k` grows.
  - The default `B = 3` is a time and memory compromise: fastest on the Library Checker-shaped DSU workload and the mixed array workload at 2 * 10^5, and within 30% of the fastest arity everywhere measured. `B = 4` is up to 23% faster on the 10^6-scale workloads but stores 1.4–1.7 times as much.
  - Memory from a fill value is O(k * (s * log_k(n) + 1)) for s sets, against O(n + k * s * log_k(n)) from a vector.
- **Algorithm:**
  - Layout: values live in leaf chunks of `k` (`val`), internal nodes hold `k` child ids (`ch`), and `h` is the least height with `k^(h + 1) >= n`; when `h = 0` the root is a leaf chunk. Index `p` is read in base `k` from the digit at shift `B * h` down to the leaf digit. Versions are dense ids from 0 (the build), and `roots[v]` is version `v`'s root.
  - The protected `clone(t, leaf)` appends a copy of node `t` (of leaf chunk `t` when `leaf`) to its pool and returns the copy's id; `set` clones the root-to-leaf path with it.
- **Uses:** No legacy code. Catalog forms of the same operations: Nyaan `update(root, k, v)`, ei1333 `mutable_get`, hitonanode `ch`/`set`, tko919 `set` and maspypy `set` are `set`; suisen `dump` is `toVector`; ei1333 and hitonanode `build(vector)` and maspypy `new_node(vector)` are the vector build.

### Printing

- `PersistentArray`: `os << a` writes the latest version (`versionCount() - 1`) in index order, separated by single spaces (nothing for `n = 0`), in O(n) time and workspace through `toVector`. The `debugView` hook (`03-cpp.md`, Printing) records every version as a node `v: {values}` in version order, in O(n * versionCount()).

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/035-persistentarray_tester.cpp`, entry `035-persistentarray_tester.py` (driver `_00_contest_runner.py`; three builds; 7 assertion probes).

| Operation | Test | Oracle |
|---|---|---|
| Both builds, `get`, `set`, `toVector`, `versionCount` | `branching<T, B>` for every `n <= 140` (300 in stress, 40 in quick): B = 1, 2, 3 (`int`), 4 (`lng`), 3 (`string`), 2 (`bool`), vector and fill builds; sets branch from the latest, the root or a random version | Full copy of the array per version; every version's `toVector` and every `get` compared for `n <= 64` |
| Larger arities and sizes | `branching` for n in 255–257, 4095–4097, 32768, 32769 with B = 3, 4 (fill), 8 | Same copies, checked on every 37th and the last version |
| Memory accounting | `branching` | `h` is minimal; the fill build holds exactly `k` ids and `k` values; each set adds exactly `h * k` ids and `k` values |
| Long histories | `large<B>`: n = 10^5 with 2 * 10^5 sets (B = 3), 65536 (B = 1), 100003 (B = 4) in full; 10^6 sets on n = 10^6 (B = 3) and 5 * 10^5 on 2^20 (B = 2) in stress | Offline DFS over the version tree with one mutable array answers sampled `get`s |
| Aliasing, copies, empty arrays, `n = INT_MAX` fill with B = 1, B = 8 | `edges` | Direct values |
| `<<`, `debugView` | `printing` | Literal text of a 3-value array with three branching sets (the latest version, then every version), a fill build with one set, and the empty array |
| Preconditions | `invalid` | Bad versions in `get`, `set`, `toVector`; out-of-range and negative positions; negative fill size |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1; the optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-10-17 (CPython 3.14.8).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 7 assertion probes; peak 85 MB. On 2026-10-17 (seed 20261017): 2,863,577 checks per configuration |
| full, GCC 14.4.1 | PASS, 7 assertion probes; peak 85 MB. On 2026-10-17 (seed 20261017): 2,863,577 checks per configuration |
| stress, one round | PASS; peak 1019 MB. On 2026-10-17 (seed 7): 5,413,519 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 20261017
python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-Data Structures/035-persistentarray_benchmark.py' --runs 5
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
```

Coverage run (2026-12-21, header blob `e28195d330c4`; `05-testing.md`, Coverage), the stage `035-persistentarray coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 50 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/035-persistentarray_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 18 branches, 5 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 26, 31, 37 and 50, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 16: a size assertion whose failing input the tester does not build: more than INT_MAX values, 2 GB and more.

## Benchmarks

### Which Arity Is the Best?

Driver `96-Local Testing/02-Data Structures/035-persistentarray_benchmark.py` (C++ `035-persistentarray_benchmark.cpp`), which rewrites the header's default `B` in a temporary copy, so `PersistentDSU` runs on each arity. Run 2026-10-17 with no other suite running: Intel Core i9-11900H, GCC 16.2.1 `-std=gnu++20 -O2 -DNDEBUG`, seed 20261017, 5 runs, median seconds. The pool is the bytes of `ch`, `val` and `roots`, without vector slack. Checksums agree across arities.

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

**Conclusion:** `B = 3` is within 30% of the fastest arity on every row and stores 1.3–1.4 times the minimum; `B = 4` wins the 10^6-scale rows by up to 23% at 1.4–1.7 times `B = 3`'s memory. A caller can pass `B` explicitly.

The move of 2026-12-24 (SUP51), the stage `035-persistentarray moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `700042e89b04`, base blob `e28195d330c4`): identical against 2b2b72bd86e9, 3 builds, 799 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `bf3f505c58b4`, base blob `700042e89b04`): identical against ed5217f1f54a, 3 builds, 799 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-17 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-17-ds30ds31ds03ds51-sweep)); the implementation was written from the contract.

| Source | Use |
|---|---|
| Nyaan `persistent-array.hpp`, ei1333 `persistent-array.hpp`, suisen `persistent_array.hpp`, hitonanode `persistent_array.hpp`, tko919 `persistentarray.hpp`, maspypy `dynamic_array.hpp` | 2^B-ary path copying and its arity defaults (3 or 4), fill construction with shared nodes, `dump`, in-place set (left out). |

## Limits and Handoffs

None.

## Aliases

persistent array, fully persistent array, path copying; 可持久化块状数组, 可持久化数组, 持久化数组, 路径复制.

## History

- 2026-10-17: DS31 first implementation and verification; the fill build shrank to one shared node; after the review an empty vector build holds one chunk and the default-arity wording matches the benchmark; full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06): the inventory's `build` became `ctor` (the vector and fill constructors), so `96-Local Testing/05-extraction.py ops` resolves them; no code changed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (1 struct). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 85 MB) and g++-14 (peak 85 MB), one stress round (peak 1019 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `toVector` calls its walk without an `if (n)` test, since the walk stops once it holds n values. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); in the header, functions only moved. The run tables of 2026-11-10 (SUP25) and 2026-10-17 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 32 items and failed none, with all tasks right. After the final review of the same day, a new reader read the 9 changed items and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
