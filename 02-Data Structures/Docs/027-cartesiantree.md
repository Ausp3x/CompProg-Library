# 027-cartesiantree.hpp

## Overview

This header builds the Cartesian tree of a list. The smallest element of the list is the root of this tree. The elements to its left form the left subtree, and the elements to its right form the right subtree. Both subtrees are built in the same way. So for each element, the tree shows the longest range in which this element is the smallest. A second function walks around the tree, and its lists help you to find the smallest element of any range.

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Subtree of `i`:** the element at position `i` and all elements below it in the tree. They always form a range of the list.
- **Depth:** the number of steps from the root down to an element. The root has the depth 0.

### How to Use It

To use this header, write `#include "02-Data Structures/027-cartesiantree.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

```cpp
// Build the tree of the list 4, 2, 5, 1, 3.
vector<int> a = {4, 2, 5, 1, 3};
CartesianTree t = cartesianTree(a);

// The root is the position of the smallest element. The element 1 is at position 3.
t.root;                                        // = 3

// For each position, read the position directly above it in the tree. -1 means that there is none.
t.parent;                                      // = {1, 3, 1, -1, 3}

// For each position, read the position directly below it on the left, and then on the right.
t.leftChild;                                   // = {-1, 0, -1, 1, -1}
t.rightChild;                                  // = {-1, 2, -1, 4, -1}

// Read which positions belong to the subtree of position 1. They form the range [0, 3),
// so the element at position 1 is the smallest one in this range.
t.range[1];                                    // = (0, 3)

// Count the ranges whose smallest element is the one at position 1. They start at 0 or 1,
// and they stop before 2 or 3.
auto [l, r] = t.range[1];
(1 - l + 1) * (r - 1);                         // = 4

// Build the tree with the greatest element at the root. The element 5 is at position 2.
cartesianTree(a, std::greater<int>()).root;    // = 2
```

```cpp
// Walk around the tree. Start at the root, go through the left subtree and back, and then through
// the right subtree and back.
auto [tour, depth, first] = lcaRmqBridge(t);

// Read the position at each step of the walk, and its depth in the tree.
tour;     // = {3, 1, 0, 1, 2, 1, 3, 4, 3}
depth;    // = {0, 1, 2, 1, 2, 1, 0, 1, 0}

// For each position, read the first step at which the walk reaches it.
first;    // = {2, 1, 4, 0, 7}
```

```cpp
// Find the position of the smallest element of the range [0, 3). Take the part of the walk
// from the first step at position 0 to the first step at position 2.
auto [from, to] = std::minmax(first[0], first[2]);

// The step with the least depth in this part is at the smallest element.
auto best = std::min_element(depth.begin() + from, depth.begin() + to + 1);
tour[best - depth.begin()];    // = 1
```

### Good to Know

The most important points come first.

- **Editing the tree:** do not change `t` before you call `lcaRmqBridge(t)`. If `t` is no longer a tree, the lists are wrong, or the program crashes.
- **Equal elements:** the leftmost one stands above the others. Write `cartesianTree(a, std::less_equal<int>())` if the rightmost one must stand above the others.
- **Range of `i`:** on the right, `t.range[i]` stops before the next smaller element. On the left, it stops before the next smaller or equal one. So each range of the list counts for exactly one of its smallest elements.
- **Deep trees:** the tree of a sorted list is a chain of all its elements. A recursive function that walks down such a tree can run out of stack memory. The list `tour` of `lcaRmqBridge(t)` holds such a walk without recursion.
- **Empty list:** `t.root` is then -1, and all lists are empty.
- **Only the minimum:** if you only need the smallest element of many ranges, use [`SparseTable`](004-sparsetable.md).
- **Only the neighbours:** if you only need the nearest smaller elements, use [`previousSmaller` and `nextSmaller`](008-monotone_stack.md).
- **Printing:** `cout << t` writes the parent of each element, separated by spaces. The root has the parent -1.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.

**Symbols in the Last Column:**

- ***n*:** the length of the list

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="c31bceb6"><td><code>CartesianTree t</code></td><td><code>root</code> is the position of the smallest element, or -1 for an empty list<br><code>parent[i]</code> is the position directly above <code>i</code> in the tree, or -1 for the root<br><code>leftChild[i]</code> is the position directly below <code>i</code> on the left, or -1 if there is none<br><code>rightChild[i]</code> is the position directly below <code>i</code> on the right, or -1 if there is none<br><code>range[i]</code> is a pair (<i>l</i>, <i>r</i>), and the range <code>[l, r)</code> holds the subtree of <code>i</code></td><td class=time>—<br><span class="more">—</span></td></tr>
<tr data-seen="08b85c75"><td><code>cartesianTree(a)</code><br><code class="more">CartesianTree</code></td><td>The tree of the list <code>a</code>, with the smallest element at the root<br>For another order, pass a comparison such as <code>std::greater&lt;int&gt;()</code> as the second argument</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="61a4d5d4"><td><code>lcaRmqBridge(t)</code><br><code class="more">tuple&lt;vector&lt;int&gt;, vector&lt;int&gt;, vector&lt;int&gt;&gt;</code></td><td>Walks around the tree, and returns the three lists <code>tour</code>, <code>depth</code>, and <code>first</code><br><code>tour</code> holds the position at each step<br><code>depth</code> holds the depth at each step, which changes by exactly 1 from step to step<br><code>first[i]</code> is the first step at which the walk reaches position <code>i</code><br><span class="more">Use it when a method for range minimums needs a list whose neighbours differ by 1</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`027-cartesiantree.hpp`](<../027-cartesiantree.hpp>).
3. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>CartesianTree</code></td><td><ol><li><code>CartesianTree</code> <span class="more">5–20</span></li></ol></td></tr>
<tr><td><code>cartesianTree</code></td><td><ol><li><code>CartesianTree</code> <span class="more">5–20</span></li><li><code>cartesianTree</code> <span class="more">24–41</span></li></ol></td></tr>
<tr><td><code>lcaRmqBridge</code></td><td><ol><li><code>CartesianTree</code> <span class="more">5–20</span></li><li><code>lcaRmqBridge</code> <span class="more">45–57</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS13. Rewritten from the legacy reference `OLD/Team Notebook/src/ds/cartesiantree.cpp`. An algorithm header of free functions with a result struct; preconditions are asserted.

- Row 08 owns nearest smaller values and the histogram rectangle, row 19 the linear treap build, row 54 linear and ±1 RMQ, row 55 the permutation tree, Graphs `007-lca.hpp` `EulerLCA`.
- Left out with reasons in [00-notes.md](00-notes.md#ds13-and-ds29-2026-10-14): weighted subarray counts by minimum, depth or traversal arrays.

### Violated Preconditions

- The size limits are out of reach in memory tests (`2^30` vertices need more than 8 GB of output), so they have no assertion probes.
- A `CartesianTree` mutated into a non-tree may make `lcaRmqBridge` read out of range, a caller contract like every public data member in this folder; the walk still stops after `2n` steps.

### CartesianTree

- **Result:** The in-order traversal is `0, 1, ..., n - 1`.
- **Fields:** The result struct holds `root` (-1 for an empty array), `parent`, `leftChild` and `rightChild` (-1 when absent), and `range[i] = [l, r)`, the index interval of the subtree of `i`, which is the maximal interval where `a[i]` is the tie-broken minimum.
- **Changes:** The data is public; mutating it voids the `lcaRmqBridge` precondition.

### cartesianTree

- **Input:** `n <= INT_MAX`. The comparator is `comp = less<T>()` unless given.
- **Result:**
  - `comp` a strict weak order: a min-tree for `less`, a max-tree for `greater`; among equal elements the leftmost is the ancestor (an equal later element is not popped), so the root of `[l, r)` is the leftmost argmin, matching row 54 `LinearRMQ` and Graphs `EulerLCA`.
  - `comp` the reflexive closure of a strict weak order (`less_equal`, `greater_equal`): an equal later element pops the earlier one, so the rightmost equal element is the ancestor. This is the strict order on the keys `(a[i], -i)`.
- **Algorithm:** One left-to-right stack pass: element `i` pops every stack element `j` with `comp(a[i], a[j])`. The last popped element becomes its left child and the remaining stack top its parent; a popped `j` gets `range[j].second = i`, and `range[i].first` is the remaining stack top plus 1. Each index is pushed and popped once, so the pass makes O(n) comparisons.
- **Why It Works:** The tree is unique for each rule because it is the Cartesian tree of distinct keys `(a[i], ±i)`.

### lcaRmqBridge

- **Input:** `n < 2^30`, since the tour has `2n - 1` entries.
- **Result:**
  - Returns `(tour, depth, first)`: the Euler tour of `t` from the root (each vertex is written on entry and after each child returns), the depth of each tour entry (consecutive depths differ by exactly 1), and the first tour position of each vertex.
  - For vertices `u` and `v`, the minimum depth on positions `[min(first[u], first[v]), max(...)]` is attained only at `lca(u, v)`.
- **Cost:** The walk follows parent pointers iteratively in O(n); an empty tree gives three empty vectors.
- **Uses:**
  - With `t = cartesianTree(a)`, `lca(l, r - 1)` is the tie-broken argmin of `a[l, r)`, so the bridge reduces range minimum to ±1 range minimum (Farach-Colton and Bender), which row 54 `PlusMinusOneRMQ` or any RMQ structure answers.
  - `duplicates.md` keeps this reduction by decision as an LCA–RMQ reduction, not a rename of `LinearRMQ::query` or `EulerLCA`; the research sweep found the row name vague, so this contract fixes its result.

### Printing

- `CartesianTree`: `os << t` writes `parent[i]` for every `i` in index order, separated by single spaces, -1 for the root (nothing for an empty array), in O(n): the parent array alone determines the tree, the other fields follow from it, and it is the contest output of a Cartesian tree (Library Checker `cartesian_tree` asks for it, with the root as its own parent), so it stands in for the record shape of `03-cpp.md` (Printing), whose every field the hook records.
  - The `debugView` hook (`03-cpp.md`, Printing) records five named lines: `root`, then the sequences `parent`, `leftChild`, `rightChild` and `range` (each interval as a pair).

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `lcaRmqBridge`: walks the tour iteratively, from each vertex to its next child or back to its parent.
  - Guard, `for (int v = t.root, from = -1, d = 0; v != -1 && int(tour.size()) < 2 * n;)`: the bound `int(tour.size()) < 2 * n` stops the walk after `2 * n` steps on a `CartesianTree` whose public links were edited into a non-tree (Violated Preconditions); a tree's tour has `2 * n - 1` entries, so the walk ends at `v == -1` first and no test reaches it.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `OLD/Team Notebook/src/ds/cartesiantree.cpp`: `CartesianTree<T, Comp>` constructor (stack build, `par`, `lc`, `rc`, `root`) | `cartesianTree(a, comp)` returning `parent`, `leftChild`, `rightChild`, `root` (same stack algorithm and tie rule) |
| `OLD/Team Notebook/src/ds/cartesiantree.cpp`: Stored reference `a`, `n`, `comp` | Not adopted: the result owns no reference to the input, so it stays valid after the array changes |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/027-cartesiantree_tester.cpp`, entry `027-cartesiantree_tester.py` (driver `_00_contest_runner.py`; three builds; no assertion probes, see Violated Preconditions).

| Operation | Test | Oracle |
|---|---|---|
| `cartesianTree` `parent`, `leftChild`, `rightChild`, `root`, `range` (less, less_equal, greater, greater_equal) | `exhaustive` (every array of length <= 8 over {0, 1, 2}; <= 9 in stress) | Recursive definition: the root of `[l, r)` is its leftmost (or rightmost) minimum, children are the roots of the two sides, `range` is the recursion interval |
| Same for other value types and comparators | `randomSmall` (`int` with random magnitudes, `string`, `double`, an absolute-value comparator) | Same recursive brute force |
| Large and deep inputs (increasing, decreasing, constant, four values, zigzag, uniform; n = 200000 full, 500000 stress) | `large` / `properties` | Heap order under the comparator, the tie rule between equal parent and child, a single root, child links, in-order equal to `0..n-1` (these determine the tree), subtree intervals computed bottom-up from the children |
| `lcaRmqBridge` | `checkBridge` from `exhaustive`, `randomSmall` (every `(l, r)`) and `large` (200 sampled short ranges) | Tour length `2n - 1`, ±1 depth steps, tour edges are tree edges, root at both ends, depths agree with parent depth + 1, `first` equals the first occurrence, and the minimum-depth vertex between `first[l]` and `first[r - 1]` equals both the brute-force argmin of `a[l, r)` and the lca found by walking parents |
| Empty and single arrays, the leftmost and rightmost ties on a sample | `edges` | Direct values |
| `<<`, `debugView` | `printing` | Literal text of the tree of `{3, 1, 2}` and of the empty array |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1; the optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-10-14 (CPython 3.14).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations; peak 77 MB. On 2026-10-14 (seed 20261014): 70,258,594 checks per configuration |
| full, GCC 14.4.1 | PASS; peak 78 MB. On 2026-10-14 (seed 20261014): 70,258,594 checks per configuration |
| stress, one round | PASS; peak 720 MB. On 2026-10-14 (seed 7): 181,013,001 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/027-cartesiantree_tester.py' --mode full --seed 20261014
python3 '96-Local Testing/01-run.py' --mode stress --seed 7 --rounds 1 --filter '02-Data Structures/27' --no-integration
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
```

Coverage run (2026-12-20, header blob `028c934f6a51`; `05-testing.md`, Coverage), the stage `027-cartesiantree coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/027-cartesiantree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 35 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/027-cartesiantree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 20 branches, 3 with an outcome never taken
```

Listed as never run or never taken: line 26: a size assertion whose failing input the tester does not build: more than INT_MAX values, 8 GB of `int` and more; line 47: a size assertion whose failing input the tester does not build: a tree of 2^30 vertices, whose arrays take over 16 GB; line 50: the guard `int(tour.size()) < 2 * n` (Internals), reached only on a `CartesianTree` whose links were edited into a non-tree.

Machine code (2026-12-21, header blob `ead09fe958c4`, base blob `028c934f6a51`): identical against f0deb569368b, 3 builds, 1982 functions identical, 0 printing functions differ, g++-15 15.3.0 -fno-inline

Machine code (2026-12-25, header blob `97d17e418431`, base blob `ead09fe958c4`): identical against ed5217f1f54a, 3 builds, 410 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-14 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-14-ds13ds29-sweep)); the implementation was written from the contract.

| Source | Use |
|---|---|
| Library Checker `tree/cartesian_tree` task statement | Distinct values, parent array with the root as its own parent (the library uses -1). |
| suisen `datastructure/cartesian_tree.hpp`, maspypy `seq/cartesian_tree.hpp`, Nyaan `tree/cartesian-tree.hpp`, ei1333 `graph/others/cartesian-tree.hpp`, hitonanode `tree/cartesian_tree.hpp`, OI Wiki Cartesian tree | Subtree ranges, min/max selection, the leftmost (suisen, maspypy, Nyaan, hitonanode, OI Wiki) and rightmost (ei1333) tie rules. |
| cp-algorithms, Linear RMQ and Farach-Colton–Bender LCA | RMQ to LCA through the Cartesian tree, LCA to ±1 RMQ through the Euler tour. |

## Limits and Handoffs

- `longestGlide` of the row is not implemented yet. DS13, which is in progress, adds it (its plan note).

## Aliases

Cartesian tree, min-tree, RMQ to LCA, Euler tour; 笛卡尔树, RMQ, 笛卡儿树, 欧拉序.

## History

- 2026-10-14: DS13 first implementation and verification; the review's 1 finding was fixed; full (seed 20261014) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 77 MB) and g++-14 (peak 78 MB), one stress round (peak 720 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 the bound of the Euler-tour loop got its `// guard` tag and its Internals item; `06-compare.py same --printing` then gave the `Machine code` line, which stands for the coverage run of the blob before it.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the evidence gives the reason `<<` prints the parent array (Library Checker `cartesian_tree`, the root its own parent). `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the printing stage, whose `Machine code` line above stands for the coverage run.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header is unchanged. The run tables of 2026-11-10 (SUP25) and 2026-10-14 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 34 items and failed 1, with all tasks right. The failed item left the page. After the final review of the same day, a new reader read the 7 changed items and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
