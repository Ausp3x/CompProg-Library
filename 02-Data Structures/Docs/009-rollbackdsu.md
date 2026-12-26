# 009-rollbackdsu.hpp

## Overview

This header keeps elements in groups that you can join, and it can take back the last joins. The elements are the numbers from 0 to `n - 1`, and each one starts in a group of its own. You can ask whether two elements are in the same group, or go back to an earlier moment. `RollbackDSUAggregate` also keeps a value for each group, such as the sum or the maximum of its elements. To remove edges of a graph in any order, use [`OfflineDeletion`](063-offline_deletion.md) too. If you never take a join back, [`DSU`](001-dsu.md) is faster.

**Terms:**

- **Leader of a group:** one element of the group that stands for all of them. Two elements are in the same group exactly when their groups have the same leader.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Action:** one call of `uniteSets`, even if it changes nothing. In `RollbackDSUAggregate`, a call of `addValue` is an action too. When an action is taken back, everything is again as it was before that call.

### How to Use It

To use this header, write `#include "02-Data Structures/009-rollbackdsu.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The library writes `lng` for a whole number with 64 bits.

#### RollbackDSU

```cpp
// Start with the elements 0 to 4. Each one is a group of its own.
RollbackDSU d(5);

// Join the group of the first element with the group of the second one.
// The result is true if these were two different groups, and false if nothing changed.
d.uniteSets(0, 1);            // = true
d.uniteSets(1, 2);            // = true

// Count the number of actions so far. Keep this number, so that you can come back to this moment.
int before = d.snapshot();    // = 2

// Call `uniteSets` two more times. The second call changes nothing, but it is an action too.
d.uniteSets(3, 4);            // = true
d.uniteSets(4, 3);            // = false

// Take back only the last action. The elements 3 and 4 are still in the same group.
d.undo();
d.isSameSet(3, 4);            // = true

// Go back to the moment with 2 actions. Now 3 and 4 are in different groups again.
d.rollback(before);
d.isSameSet(3, 4);            // = false
```

```cpp
// List all groups with their elements.
d.groups();      // = {{0, 1, 2}, {3}, {4}}

// Count the number of groups.
d.count();       // = 3

// Count the number of elements in the group that holds 2.
d.size(2);       // = 3

// Find the leader of the group that holds 2.
d.findSet(2);    // = 0
```

#### RollbackDSUAggregate

```cpp
// Include one more header. It holds `Sum`, `Max`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Give the elements 0 to 3 the values 5, 1, 7, and 2. The operation `Sum` adds the values
// of each group.
RollbackDSUAggregate<Sum<lng>> g({5, 1, 7, 2});

// Join the elements 0, 1, and 2. Find the sum of their group, which is 5 + 1 + 7.
g.uniteSets(0, 1);      // = true
g.uniteSets(1, 2);      // = true
g.componentValue(0);    // = 13

// Add 10 to the sum of the group that holds 2.
g.addValue(2, 10);
g.componentValue(0);    // = 23
```

```cpp
// Join two elements that are already in the same group. This changes no group.
g.uniteSets(0, 2);      // = false

// Count the number of calls of `uniteSets` that belong to the group of 0. If each call stands
// for an edge of a graph, this is the number of edges in the group.
g.edgeCount(0);         // = 3

// Take back the last action, which was the third call of `uniteSets`.
g.undo();
g.edgeCount(0);         // = 2

// Go back to the moment after the first two actions. The 10 is no longer part of the sum.
g.rollback(2);
g.componentValue(0);    // = 13
```

### Good to Know

The most important points come first.

- **Order of values:** a group combines its values in no fixed order. So `op(x, y)` and `op(y, x)` must be equal, as for `Sum`, `Max`, and `Xor`.
- **Passing it on:** never give a `RollbackDSUAggregate` to a function that takes a `RollbackDSU &`. A change made there does not reach the values.
- **Old moments:** a number from `snapshot` stands for its moment only until you go back to an earlier one. After that, new actions can give the same number to another moment.
- **Every call counts:** call `undo` once for each call of `uniteSets`, not only for those that returned `true`.
- **Valid elements:** every element you pass must be at least 0 and less than `n`. Otherwise the program stops at an `assert`. If the vertices have the numbers 1 to `n`, build `RollbackDSU d(n + 1)`.
- **Nothing to undo:** `d.undo()` needs at least one action to take back, and `d.rollback(t)` needs at least `t` of them. Otherwise the program stops at an `assert`.
- **Cycles:** call `uniteSets` for each edge of a graph. The group of `u` has a cycle exactly when `g.edgeCount(u) >= g.size(u)`.
- **Printing:** `cout << d` writes the leader of each element, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`M`:** the operation that combines values, such as `Sum<lng>`
- **`S`:** the type of the values, such as `lng`

**Symbols in the Last Column:**

- ***k*:** the number of actions that `rollback` takes back
- ***n*:** the number of elements
- ***q*:** the number of actions that you have not taken back

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="fabdd059"><th rowspan="10">RollbackDSU</th><td><code>RollbackDSU d(n)</code></td><td><code>n</code> groups of one element each</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)</span></td></tr>
<tr data-seen="f2d5ffb4" data-bound="O(1); O(1)"><td><code>d.snapshot()</code><br><code class="more">int</code></td><td>The number of actions that you have not taken back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d0db20ef" data-bound="U; O(1)"><td><code>d.uniteSets(u, v)</code><br><code class="more">bool</code></td><td>Joins the group of <code>u</code> and the group of <code>v</code><br><code>true</code> if they were two different groups, and <code>false</code> if nothing changed<br>Counts as one action in both cases</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="40d39d9d"><td><code>d.undo()</code><br><code class="more">void</code></td><td>Takes back the last action</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="36f4806a" data-bound="O(k); O(1)"><td><code>d.rollback(t)</code><br><code class="more">void</code></td><td>Takes back actions, the newest first, until only the first <code>t</code> are left<br><span class="more">Use it with a number that <code>d.snapshot()</code> returned earlier</span></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4d9002d9" data-bound="Q; O(1)"><td><code>d.findSet(u)</code><br><code class="more">int</code></td><td>The leader of the group that holds <code>u</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4c9e0cb8" data-bound="Q; O(1)"><td><code>d.isSameSet(u, v)</code><br><code class="more">bool</code></td><td><code>true</code> if <code>u</code> and <code>v</code> are in the same group, otherwise <code>false</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c778dd56" data-bound="Q; O(1)"><td><code>d.size(u)</code><br><code class="more">int</code></td><td>The number of elements in the group of <code>u</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4b817116" data-bound="O(1); O(1)"><td><code>d.count()</code><br><code class="more">int</code></td><td>The number of groups</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="75681399"><td><code>d.groups()</code><br><code class="more">vector&lt;vector&lt;int&gt;&gt;</code></td><td>All groups, each with its elements in increasing order<br>The groups are sorted by their smallest element</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="7f43df63"><th rowspan="7">RollbackDSUAggregate</th><td><code>RollbackDSUAggregate&lt;M&gt; g(a)</code></td><td>One group for each element, and <code>a[u]</code> is the value of the element <code>u</code><br>Has every function of <code>RollbackDSU</code> too<br><span class="more">Use it when you need a value for each group, such as a sum or a maximum</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)</span></td></tr>
<tr data-seen="7470633c" data-bound="U; O(1)"><td><code>g.uniteSets(u, v)</code><br><code class="more">bool</code></td><td>Joins the group of <code>u</code> and the group of <code>v</code>, and combines their values<br><code>true</code> if they were two different groups, and <code>false</code> if nothing changed<br>Counts as one action in both cases</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f14583ad" data-bound="U; O(1)"><td><code>g.addValue(u, x)</code><br><code class="more">void</code></td><td>Combines <code>x</code> with the value of the group of <code>u</code>, such as adding it for <code>Sum</code><br>Counts as one action</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f7e12c98"><td><code>g.undo()</code><br><code class="more">void</code></td><td>Takes back the last action, which can be a call of <code>uniteSets</code> or <code>addValue</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e5caab12" data-bound="O(k); O(1)"><td><code>g.rollback(t)</code><br><code class="more">void</code></td><td>Takes back actions, the newest first, until only the first <code>t</code> are left</td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7c110de6" data-bound="Q; O(1)"><td><code>g.componentValue(u)</code><br><code class="more">const S &amp;</code></td><td>The value of the group that holds <code>u</code>, such as the sum of its elements</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8eb7b859" data-bound="Q; O(1)"><td><code>g.edgeCount(u)</code><br><code class="more">int</code></td><td>The number of calls <code>uniteSets(x, y)</code> for which <code>x</code> and <code>y</code> are now in the group of <code>u</code><br>Calls that you took back do not count</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`009-rollbackdsu.hpp`](<../009-rollbackdsu.hpp>).
3. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
4. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>RollbackDSU</code></td><td><ol><li><code>RollbackDSU</code> <span class="more">7–66</span></li></ol></td></tr>
<tr><td><code>RollbackDSUAggregate</code></td><td><ol><li><code>RollbackDSU</code> <span class="more">7–66</span></li><li><code>RollbackDSUAggregate</code> <span class="more">70–115</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS03. It carries the row 01 legacy handoff ([001-dsu.md](001-dsu.md#legacy-mapping)): the old DSU's component edge counts `esz`/`getEsiz` (`OLD/algorithms.cpp:1402–1477`) are `RollbackDSUAggregate::edgeCount`. Preconditions are `assert`s checked once per call.

- Row 29 owns potential and parity DSUs and their rollback variant; row 63 drives this structure for offline deletion; Graphs `026-dynamic_connectivity.hpp` owns connectivity orchestration.
- Left out, with reasons in [00-notes.md](00-notes.md#ds30-ds31-ds03-and-ds51-2026-10-17): `makeSet`, a reporting `undo`, union by rank, a history-clearing `snapshot`, `reset`.

### Violated Preconditions

- Under `NDEBUG`, an out-of-range vertex reads outside the arrays (undefined).
- `undo` on an empty history returns unchanged, and `rollback(t)` stops at an empty history for `t < 0` and does nothing for `t > snapshot()` (Internals).
- Every loop is bounded by the depth or the history length.

### RollbackDSU

- **Input:** Vertices are `[0, n)` with `0 <= n <= INT_MAX`.
- **Methods:**
  - `findSet(u)`: representatives are arbitrary. Union by size; on equal sizes the first argument's root stays the root.
  - `undo()` reverts the latest record in O(1) and asserts a nonempty history.
  - `snapshot()` is the record count, used as a token.
  - `rollback(t)` asserts `0 <= t <= snapshot()` and undoes records until `snapshot() == t`, in O(snapshot() − t).
  - `count()` is the number of components.
  - `groups()` runs in O(n) by a memoized walk; groups are ordered by smallest vertex and members ascend, as in row 01 `DSU::groups`.
- **Changes:** Every `uniteSets` call appends exactly one record, merging or redundant (self-loops included).
- **Valid Until:** A token is a count: after undoing below it and adding new records, it names the new prefix of that length. Copies are independent snapshots.
- **Cost:** Memory is O(n + q) for q live records.
- **Why It Works:** There is no path compression: `findSet` follows parents. Union by size keeps every depth at most `floor(log2(n))`, because each step up at least doubles the subtree size, so `findSet`, `isSameSet`, `size` and `uniteSets` cost O(log(n)) worst case. That worst-case bound is what keeps rollback sound: path compression's amortized bound does not survive undo.

### RollbackDSUAggregate

- **Input:**
  - `M` provides `S` and `op(a, b)`, commutative and associative, under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract): `RollbackDSUAggregate(a, mon = {})` keeps it as `m`, so static presets, stateful structs and `Monoid` lambdas all work. `e()` is not used. Commutativity is needed because which root absorbs the other depends on sizes, not on argument order.
  - The constructor takes the initial vertex values `a`; `n = a.size()`.
- **Methods:**
  - It inherits `findSet`, `isSameSet`, `size`, `count`, `groups` and `snapshot`, and defines its own `uniteSets`, `undo` and `rollback`, which also maintain the aggregates. Never call `RollbackDSU::uniteSets`, `undo` or `rollback` on an aggregate (qualified, or through a base reference): they skip the aggregate state.
  - `componentValue(u)` is `op` over `a[w]` for every member `w` and over every live `addValue` on the component.
  - `addValue(u, x)` records one entry (counted by `snapshot`, reverted by `undo`) and folds `x` into `u`'s component. History is LIFO, so an `addValue` is reverted before any union that formed its component, which makes it the same as folding `x` into `u`'s own value.
  - `edgeCount(u)` is the number of live `uniteSets` records whose endpoints lie in `u`'s component, merging and redundant, self-loops included: the legacy `esz`. `edgeCount(u) - size(u) + 1` is the component's cycle rank, so `edgeCount(u) >= size(u)` exactly when the component has a cycle (multi-edges and self-loops count).
- **Valid Until:** `componentValue(u)` returns `vector<S>::const_reference`, valid until the next mutation.
- **Cost:** `uniteSets` and `addValue` cost O(log(n)) plus one `op`; `undo` costs O(1) plus one copy of `S`. Edge counts are `int`: at most `INT_MAX` live records. Memory is O(n + q) values of `S`.
- **Why It Works:** Each record saves the touched root's value and edge count, and `undo` restores them, so `M` needs no inverse.

### Printing

- `RollbackDSU`: `os << d` writes the representative of every vertex in order, separated by single spaces (nothing for `n = 0`), in O(n * log(n)) time and O(1) extra space. The `debugView` hook (`03-cpp.md`, Printing) records the same representatives as one sequence. No member is a helper: the row names every one.
- `RollbackDSUAggregate`: `os << g` is the inherited `RollbackDSU` output (each vertex's representative). The aggregate's own `debugView` hook records three sequences indexed by vertex: `leaders` (each representative), `values` (`componentValue`) and `edges` (`edgeCount`).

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

| Removed | Replacement |
|---|---|
| `historySize` (planned row) | left the row by the user's decision of 2026-10-17: `snapshot()` returns the history length. |
| `RollbackDSUAggregate::contradictions` (planned row) | became `edgeCount` by the user's decision of 2026-10-17. Potential and parity contradictions belong to row 29. |
| `esz`, `getEsiz` (`OLD/algorithms.cpp`) | `edgeCount` |
| KACTL `time()`/`rollback(t)`, Nyaan `get_state()`/`rollback(state)`, tko919 `get()`, and maspypy `time()` | `snapshot`/`rollback` |
| ACL `leader` | `findSet` |
| hitonanode `set_weight` | `addValue` (folding instead of overwriting) |
| maspypy and hitonanode `reset()` | `rollback(0)` |
| `getSize` (SUP27 rename, 2026-11-10) | `size` |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/009-rollbackdsu_tester.cpp`, entry `009-rollbackdsu_tester.py` (driver `_00_contest_runner.py`, three builds, 10 assertion probes). Quick mode runs a smoke subset, full mode every group, and stress adds the larger sizes the table names.

| Operation | Test | Oracle |
|---|---|---|
| `uniteSets` (return value), `undo`, `snapshot`, `rollback`, `findSet`, `isSameSet`, `size`, `count`, `groups` | `baseHistories` (n <= 12 with 60 steps, n <= 60 with 200 steps; self-loops, redundant unions, tokens reused after undos) | Brute force from the live record list: BFS components; `findSet` must be a member and the same vertex for the whole component; exact `groups` order |
| `componentValue`, `addValue`, `edgeCount`, aggregate `uniteSets`, `undo`, `rollback` | `aggregateHistories<SumMax>` (sum mod 1e9+7, maximum and its multiplicity), `<Or>` (`bool` storage); final `rollback(0)` | Brute force: per-component fold of initial values and `addValue` operands; edge counts from unite records |
| Depth bound and large histories | `large`: n = 2 * 10^5 and 2^16 with up to 4 * 10^5 steps of unions and batch rollbacks (full); n = 10^6 with 3 * 10^6 steps (stress) | Checkpoints rebuild row 01's path-compressed `DSU` from the live edges (count, sizes, 2000 random pairs); maximum depth at most `floor(log2(n))` |
| Empty structure, copies, self-loops, redundant counts, `bool` aggregate; runtime monoid state | `edges` | Direct values; component sums modulo a member modulus (5 and 10^9+7) through unions, `addValue` and `rollback` |
| `<<`, `debugView` (both structs) | `printing` | Literal text of a 4-vertex value with two unions and after `undo`, the empty value; an aggregate of three `lng` values after a union, a redundant union and an `addValue`, after `rollback(0)`, and empty |
| Preconditions | `invalid` | Out-of-range and negative vertices, empty `undo`, future and negative `rollback`, negative size, aggregate empty `undo`, future `rollback`, out-of-range `addValue` |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.7, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-10-17 (DS04/DS05/DS06/DS47).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations; peak 77 MB. On 2026-10-17 (seed 20261017): 3,714,962 checks per configuration, 10 assertion probes |
| full, GCC 14.4.1 | PASS; peak 68 MB. On 2026-10-17 (seed 20261017): 3,714,962 checks per configuration |
| quick, seed 1, 2026-12-25 | PASS, 2 configurations; 397,024 checks optimized, 397,018 checked; 10 assertion probes; peak 824 MB |
| stress, one round | PASS; peak 805 MB. On 2026-10-17 (seed 7): 27,165,990 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 20261017      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode stress --seed 7
```

Coverage run (2026-12-21, header blob `5a6ea97e25d1`; `05-testing.md`, Coverage), the stage `009-rollbackdsu coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 74 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/009-rollbackdsu_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 27 branches, 7 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 12, 29, 35, 39, 79, 95 and 103, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

The move of 2026-12-24 (SUP51), the stage `009-rollbackdsu moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `5cb8e338768e`, base blob `5a6ea97e25d1`): identical against 2b2b72bd86e9, 3 builds, 604 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `37614171f2c5`, base blob `5cb8e338768e`): identical against ed5217f1f54a, 3 builds, 604 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-17 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-17-ds30ds31ds03ds51-sweep)); the implementation was written from the contract.

| Source | Use |
|---|---|
| KACTL `UnionFindRollback.h`, ei1333 `union-find-undo.hpp`, Nyaan `rollback-union-find.hpp`, suisen `undo_union_find.hpp`, maspypy `rollback_unionfind.hpp`, hitonanode `undo_unionfind.hpp`, tko919 `rollbackunionfind.hpp`, cp-algorithms *Deleting from a data structure* | Time tokens, recording redundant unions (ei1333, hitonanode, tko919) or not (KACTL, Nyaan, suisen, maspypy), `groups`, why amortized path compression is unusable. |
| suisen `undo_union_find_component_sum.hpp`, hitonanode `undo_monoid_unionfind.hpp` | Commutative component aggregates; undoable component weights (`addValue`). |

## Limits and Handoffs

None.

## Aliases

DSU with rollback, undoable union-find; 并查集, 可撤销并查集, 可回滚并查集, 撤销并查集.; renamed: `getSize`.

## History

- 2026-10-17: DS03 first implementation and verification (user decisions on `snapshot`, `edgeCount`); `rollback(t)` bounded for `t < 0` under `NDEBUG`; the independent review found no defect in this header and added the `rollback` cost to the complexity line.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract for `RollbackDSUAggregate`, stateful-monoid test); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 502/525/824 MB.
- 2026-11-07: SUP24 added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-10: SUP27 rename (`getSize` → `size`); full on g++ and g++-14, stress and extraction passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 77 MB) and g++-14 (peak 68 MB), one stress round (peak 805 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `undo` on an empty history returns without touching the arrays, in `RollbackDSU` and `RollbackDSUAggregate`, `rollback` stops at zero records, and both are tagged, with four items under Internals and a test under NDEBUG. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run. The extraction `lite` stage of `029-weighteddsu.hpp` then found `RollbackWeightedDSU` at 90 lines with what it uses, the two new guards counted, so `RollbackDSU::undo` and `RollbackWeightedDSU::undo` each join two statements on one line (88 lines, tokens unchanged); a second run (`07-checks.py --only`, the same day) passed the full runs, the stress round, the extraction stages and the coverage run on that text.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); in the header, functions only moved. The run tables of 2026-11-10 (SUP25) and 2026-10-17 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 60 items and failed 2, with all tasks right; the second read the 23 changed items and failed none; the last read 3 later changes and failed none. After the final review of the same day, a new reader read the 7 changed items and failed 1; the last one read 1 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
