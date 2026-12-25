# 002-fenwick.hpp

## Overview

This header keeps a list of numbers. You can change single elements, and find the sum of any range quickly. The structure is also called "binary indexed tree". `FenwickTimestamp` can also set the whole list back to zeros in one step, which helps with many small test cases. If the numbers never change, use [`PrefixSum`](005-prefix_sum.md) instead. To add a number to whole ranges, use [`FenwickRangeAdd`](011-fenwick_tree_advanced.md). For the minimum or the maximum of a range, use [`SegmentTree`](003-segmenttree.md).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Prefix:** the elements from the start of a list up to some position. The prefix of length 2 of the list 3, 1, 4 is 3, 1.
- **Condition `pred`:** a function that gets the result of a range, such as its sum, and returns `true` or `false`. If it returns `false` for a range, it must also return `false` for every longer range that contains this one. So a limit on the sum, such as `s <= 14`, works only if no element is negative.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Change single elements, and find the sum of a range</td><td><code>Fenwick&lt;lng&gt; f(a)</code><br><code>f.add(i, x)</code><br><code>f.sum(l, r)</code></td><td class=mid><a href="#fenwick">Fenwick</a></td></tr>
<tr><td>Keep a collection of small numbers, and find the <code>k</code>-th smallest one</td><td><code>Fenwick&lt;int&gt; f(n)</code><br><code>f.add(x, 1)</code><br><code>f.lowerBound(k)</code></td><td class=mid><a href="#fenwick">Fenwick</a></td></tr>
<tr><td>Find the longest range that starts at <code>l</code> and has a sum that <code>pred</code> accepts</td><td><code>f.maxRight(l, pred)</code></td><td class=mid><a href="#fenwick">Fenwick</a></td></tr>
<tr><td>Find the first position at which the sum of all elements so far reaches <code>x</code></td><td><code>f.lowerBound(x)</code></td><td class=mid><a href="#fenwick">Fenwick</a></td></tr>
<tr><td>Set all elements back to zero in one step</td><td><code>FenwickTimestamp&lt;lng&gt; g(n)</code><br><code>g.clear()</code></td><td class=mid><a href="#fenwicktimestamp">FenwickTimestamp</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/002-fenwick.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### Fenwick

```cpp
// Build the structure from a list.
vector<lng> a = {5, 2, 7, 3, 6};
Fenwick<lng> f(a);

// Find the sum of the first 2 elements, which is 5 + 2.
f.prefixSum(2);    // = 7

// Find the sum of the positions 1, 2, and 3, which is 2 + 7 + 3.
f.sum(1, 4);       // = 12

// Add 4 to the element at position 1, and replace the element at position 3 by 1.
f.add(1, 4);
f.set(3, 1);
f.get(1);          // = 6
f.values();        // = {5, 6, 7, 1, 6}
```

```cpp
// The sums of the first 1, 2, 3, 4, and 5 elements are now 5, 11, 18, 19, and 25, respectively.
// Find the first position at which such a sum is at least 12.
f.lowerBound(12);                                // = 2

// Find the first position at which such a sum is at least 18.
f.lowerBound(18);                                // = 2

// Find the first position at which such a sum is greater than 18.
f.upperBound(18);                                // = 3

// Start at position 1, and extend the range to the right as long as its sum is at most 14.
// The longest such range is [1, 4), so the result is its end, 4.
f.maxRight(1, [](lng s) { return s <= 14; });    // = 4

// Let the range end with the last element, and extend it to the left as long as its sum
// is at most 10. The longest such range is [3, 5), so the result is its start, 3.
f.minLeft(5, [](lng s) { return s <= 10; });     // = 3
```

```cpp
// Keep a collection of numbers from 0 to 9. Element x of the list is the number of times x occurs.
Fenwick<int> seen(10);
seen.add(4, 1);
seen.add(7, 1);
seen.add(4, 1);

// Find the third smallest number of the collection 4, 4, 7.
seen.lowerBound(3);    // = 7

// Count the numbers of the collection that are less than 7.
seen.prefixSum(7);     // = 2
```

#### FenwickTimestamp

```cpp
// Start with a list of 5 zeros, and add 7 to the element at position 2.
FenwickTimestamp<lng> g(5);
g.add(2, 7);
g.sum(0, 3);       // = 7

// Set all elements back to zero.
g.clear();

// Add 4 to the element at position 0, and find the sum of the first 5 elements.
g.add(0, 4);
g.prefixSum(5);    // = 4
```

### Good to Know

The most important points come first.

- **Negative elements:** `lowerBound` and `upperBound` give wrong answers without a warning if any element is negative. So do `maxRight` and `minLeft` if their condition is a limit on the sum.
- **Large numbers:** every sum must fit the type of the elements. If a sum can be greater than about 2 billion, use `Fenwick<lng>` with a `vector<lng>`. A `vector<int>` does not compile there.
- **Valid positions:** a position must be inside the list of length `n`, and a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`.
- **Empty range:** its sum is 0. The condition for `maxRight` and `minLeft` must accept it, so `pred(0)` must be `true`.
- **One element:** `Fenwick<lng> f{5}` is a list with the single element 5. `Fenwick<lng> f(5)` is a list of five zeros.
- **Printing:** `cout << f` writes the elements, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`T`:** the type of the elements, such as `lng`

**Symbols in the Last Column:**

- ***n*:** the length of the list

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="a4f9aa18"><th rowspan="13">Fenwick</th><td><code>Fenwick&lt;T&gt; f(n)</code></td><td>A list of <code>n</code> zeros</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="a4f9aa18"><td><code>Fenwick&lt;T&gt; f(a)</code></td><td>A list with the elements of <code>a</code><br><span class="more">Use it instead of <code>FenwickTimestamp</code> if you never clear the whole list</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="a4f9aa18"><td><code>Fenwick&lt;T&gt; f{x, y, z}</code></td><td>A list with exactly the elements between the braces</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="7d31ca01" data-bound="Q; O(1)"><td><code>f.get(i)</code><br><code class="more">T</code></td><td>The element at position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="75837b9f"><td><code>f.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="afda7de9" data-bound="U; O(1)"><td><code>f.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="29a4442f" data-bound="U; O(1)"><td><code>f.add(i, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to the element at position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cd3a1471" data-bound="Q; O(1)"><td><code>f.prefixSum(r)</code><br><code class="more">T</code></td><td>The sum of the first <code>r</code> elements</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b4c4ceef" data-bound="Q; O(1)"><td><code>f.sum(l, r)</code><br><code class="more">T</code></td><td>The sum of the elements at the positions <code>l</code> to <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e0e5df66" data-bound="Q; O(1)"><td><code>f.maxRight(l, pred)</code><br><code class="more">int</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the sum of the positions <code>l</code> to <code>r - 1</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a4e05dff" data-bound="Q; O(1)"><td><code>f.minLeft(r, pred)</code><br><code class="more">int</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the sum of the positions <code>l</code> to <code>r - 1</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="986fd3a1" data-bound="Q; O(1)"><td><code>f.lowerBound(x)</code><br><code class="more">int</code></td><td>The first position <code>i</code> at which the sum of the elements 0 to <code>i</code> is at least <code>x</code><br>The length of the list if the sum of all elements is less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1ccbdb1b" data-bound="Q; O(1)"><td><code>f.upperBound(x)</code><br><code class="more">int</code></td><td>The first position <code>i</code> at which the sum of the elements 0 to <code>i</code> is greater than <code>x</code><br>The length of the list if the sum of all elements is at most <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2d590f4"><th rowspan="5">FenwickTimestamp</th><td><code>FenwickTimestamp&lt;T&gt; g(n)</code></td><td>A list of <code>n</code> zeros, which <code>clear</code> can bring back in one step<br><span class="more">Use it when you solve many small test cases with one large list</span><br>Has only the functions <code>add</code>, <code>clear</code>, <code>prefixSum</code>, and <code>sum</code><br><code>g.sum(i, i + 1)</code> is the element at position <code>i</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="7357be33" data-bound="U; O(1)"><td><code>g.add(i, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to the element at position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f04cd062"><td><code>g.clear()</code><br><code class="more">void</code></td><td>Sets all elements to zero</td><td class=time>O(<i>n</i>)<br>O(1) for all but one in 2^32 calls<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3e0e46c6" data-bound="Q; O(1)"><td><code>g.prefixSum(r)</code><br><code class="more">T</code></td><td>The sum of the first <code>r</code> elements</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b4c4ceef" data-bound="Q; O(1)"><td><code>g.sum(l, r)</code><br><code class="more">T</code></td><td>The sum of the elements at the positions <code>l</code> to <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`002-fenwick.hpp`](<../002-fenwick.hpp>).
3. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>Fenwick</code></td><td><ol><li><code>Fenwick</code> <span class="more">7–82</span></li></ol></td></tr>
<tr><td><code>FenwickTimestamp</code></td><td><ol><li><code>FenwickTimestamp</code> <span class="more">86–122</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS01. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Range-add and multidimensional Fenwick trees are row 11 (`011-fenwick_tree_advanced.hpp`). `reset`/`build` are left out, since constructing a new object does the same ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)).

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- `add` with an index outside `[0, n)` changes nothing, and `prefixSum` of a negative `r` is `T(0)`; a larger `r` than `n` reads outside the arrays.
- A search with a predicate that breaks its contract ends after `bit_width(n)` steps with a meaningless result.
- A negative size makes `vector` throw `std::length_error`.

### Fenwick

- **Input:**
  - `0 <= n <= INT_MAX`. `add` and `get` are zero-based, `prefixSum(r)` sums `[0, r)` and `sum(l, r)` sums `[l, r)`. `T` is an additive commutative group with identity `T(0)`, `+=`, `+`, `-` and `-=`; every intermediate prefix and range sum must fit `T` unless `T` is explicitly modular.
  - Vector, size and braced-list (`std::initializer_list<T>`) constructors exist; `Fenwick<lng> f{n}` holds one value.
- **Fields:** The public `n` and `v` must not be edited directly.
- **Methods:**
  - `get(i)` is `sum(i, i + 1)` and `set(i, x)` is `add(i, x - get(i))`, both O(log(n)). `values()` returns the point values in O(n) by undoing the linear build.
  - `maxRight(l, pred)` returns the largest `r` in `[l, n]` with `pred(sum(l, r))`, and `minLeft(r, pred)` the smallest `l` in `[0, r]` with `pred(sum(l, r))`. Both assert `pred(T(0))`; `pred` must be deterministic and stay false once the range has grown past a failure. They need no ordering on `T` (tested with `lng` and wrapping `uint`).
  - `lowerBound(x)` is the first `i` with `prefixSum(i + 1) >= x` and `upperBound(x)` the first `i` with `prefixSum(i + 1) > x`; both return `n` when absent. `lowerBound` returns 0 for `x <= 0` and `upperBound` for `x < 0`. They require ordered `T`, nonnegative point values and exact sums; individual updates may be negative while this holds.
- **Cost:** Costs count `T` operations as O(1). Construction is O(n); Update, prefix and search are O(log(n)); storage is O(n).
- **Algorithm:**
  - Each cell covers the interval ending at its low-bit boundary. Construction in increasing index order sends each completed cell to its parent exactly once, so it is O(n). Subtraction requires an additive commutative group.
  - The protected `descend(x, below)` is the shared top-down descent of `lowerBound` and `upperBound`: the largest `i` whose prefix sum stays `below` `x` cell by cell.
  - `maxRight` uses `g(r) = r <= l or pred(P(r) - P(l))`, which is true at 0 and true-prefix because `pred` stays false as the range grows. `minLeft` returns 0 when `pred(P(r))` holds; otherwise it descends on `h(i) = i < r and not pred(P(r) - P(i))`, again true-prefix, and returns the largest such `i` plus one. Only differences of prefix sums are evaluated, which the group contract already requires.
  - `lowerBound` and `upperBound` mean `maxRight(0, s < x)` and `maxRight(0, s <= x)` but share a direct descent (`descend`) instead of calling `maxRight` (see Benchmarks).
- **Why It Works:**
  - Searches: cell `v[i + d - 1]` covers `(i, i + d]` whenever `i` is a multiple of `2d`, so the top-down descent visits each power of two once and finds the largest `r` with a monotone true-prefix property `g(r)`.
  - `values` runs the linear build backwards: when index `i` is processed in decreasing order, cell `i` still holds its tree value, because only smaller indices subtract from it.

### FenwickTimestamp

- **Input:** `0 <= n <= INT_MAX`; zero-based `add(i, x)`, `prefixSum(r)` over `[0, r)` and `sum(l, r)` over `[l, r)`, with the Fenwick algebra and asserts.
- **Fields:** The public `n`, `cur`, `v` and `stamp` must not be edited directly. Copies and moves keep the current values.
- **Methods:** `clear()` sets every value to `T(0)` in O(1). It serves many test cases on one size, or a sweep that resets between phases (CDQ), without the O(n) refill.
- **Cost:** `clear` is O(1) except once in 2^32 calls, when `cur` wraps and it zeroes `v` in O(n).
- **Why It Works:**
  - Cell `i` holds its Fenwick value when `stamp[i] == cur` and 0 otherwise. `add` zeroes a stale cell before adding to it and `prefixSum` skips stale cells, so every cell reads as the Fenwick cell of the values added since the last `clear`, which only increments `cur`.
  - When `cur` wraps to 0 after 2^32 clears, `clear` zeroes `v` in O(n): every stale cell then reads 0 whatever its stamp, so a stamp left equal to a later `cur` still reads 0 until `add` writes it.

### Printing

- `Fenwick`: `os << f` writes the point values in index order, separated by single spaces (nothing for `n = 0`), in O(n) time and workspace through `values()`; it needs `os << T`. The `debugView` hook (`03-cpp.md`, Printing) records the same values as one sequence.
- `FenwickTimestamp`: `os << t` writes the current point values in index order, separated by single spaces (nothing for `n = 0`), each as `sum(i, i + 1)`, in O(n * log(n)) time and O(1) extra space; the `debugView` hook records them as one sequence.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `add1(i, x)`, `i` in `[1, n]` | `add(i - 1, x)` |
| `prefixSum1(r)` over inclusive `[1, r]` | `prefixSum(r)` |
| `sum1(l, r)` over inclusive `[l, r]` | `sum(l - 1, r)` |
| `lowerBound1(x)`, one-based, 0 when absent | `lowerBound(x) + 1`; absent when `lowerBound(x) == n` |

The names were removed on 2026-10-13 (prune).

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/002-fenwick_tester.py` runs the oracle suite `002-fenwick_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). Quick mode uses n <= 4, 35 trials and boundaries through n <= 1,025, with timestamped histories on n <= 4 and 40 random trials. Stress uses 600 trials and boundaries through n <= 262,145, with timestamped histories on n <= 7 and 800 random trials. The suite reports named corpus groups instead of a scalar check count.

| Operation | Test | Oracle |
|---|---|---|
| `add`, `prefixSum`, `sum`, `get`, `set`, `values` | `exhaustive` | Signed ternary arrays through length 6 with all ranges, point deltas and `set` values; `get` and `values` at every verify |
| `lowerBound`, `upperBound`, `maxRight`, `minLeft` | `exhaustive` | Quaternary frequencies through length 7 with every `lowerBound`/`upperBound` threshold and sentinel, and every `maxRight(l)`/`minLeft(r)` with `s <= cap`, `s < cap` and `0 <= s <= cap` predicates, against direct scans (the last is false on the negative partial differences before `l`, which exercises the skip guard); a length-17 `s == 0` regression and a wrapping `uint` table |
| Random histories | `randomCases` | 150 random signed and frequency histories with sampled predicate searches |
| Sizes, linear build | `boundaries` | Powers of two ±1 through 65,537; linear-build operation count |
| `FenwickTimestamp`: `add`, `prefixSum`, `sum`, `clear` | `exhaustiveStamped`, `randomStamped`, `wrapStamped`, `typeStamped` | Every history of `add(i, {-1, 2})` and `clear` on n <= 6 by iterative deepening (shortest failing history first), lengths capped by a leaf budget (full: 12, 12, 8, 6, 6, 5, 5 for n = 0..6), from `cur = 0` and `cur = UINT_MAX - 1`, each step against a plain vector and each cell against the Fenwick cell of that vector; 200 random histories of 400 steps on n <= 300 (n = 0, 1, 255–257, repeated clears); clears across the 2^32 wrap with stale cells; `lng`, wrapping `uint`, `lll`, copy and move; 9 `timestamp-*` probes |
| `<<`, `debugView` (both structs) | `printing` | Literal text of a 4-value Fenwick after an update, the empty and singleton values; a 3-value FenwickTimestamp before and after `clear`, and the empty one |
| Types, construction | `typeCases`, `boundaries` | Signed extrema, 128-bit (`set`, `upperBound`), unsigned modular, exact dyadic, braced singleton and list, argument aliasing, copy and move; 15 Fenwick probes |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 24 assertion probes (counted on 2026-11-12); peak 79 MB |
| full, GCC 14.4.1 | PASS; peak 79 MB |
| stress, one round | PASS; peak 913 MB |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
python3 '96-Local Testing/02-Data Structures/002-fenwick_tester.py' --mode full --seed 20261112      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/002-fenwick_tester.py' --mode stress --seed 7
```

Coverage run (2026-12-20, header blob `57fddd83c01b`; `05-testing.md`, Coverage), the stage `002-fenwick coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/002-fenwick_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 81 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/002-fenwick_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 41 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 12, 14, 20, 31, 35, 40, 44, 54, 93, 96, 105 and 111, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

## Benchmarks

### Is the Linear Constructor Faster Than n Point Additions?

The [benchmark driver](<../../96-Local Testing/02-Data Structures/00-foundations_benchmark.py>) (raw log `96-Local Testing/02-Data Structures/00-foundations_benchmark.json`) compares the linear constructor with constructing zeros and applying n point additions; both are checked against an independent sum.

```bash
python3 '96-Local Testing/02-Data Structures/00-foundations_benchmark.py' --runs 7 --seed 20260927
```

Conditions: Intel Core i9-11900H @ 2.50GHz; GCC 16, `-std=gnu++20 -O2 -DNDEBUG`; seed 20260927; uniform integer values in `[0,100]`; seven independent process samples, one untimed linear warmup per row. Both timed paths include allocation, construction, a checksum query and destruction; the source vector and the warmup stay outside the timing. Peak live vector payload is about `3 * n * sizeof(lng)` plus allocator overhead. Raw samples and source hashes are retained. Other verification work shared the host, so these are noisy observations without a timing gate.

| n | Builds per sample | Linear median total (ms) | Point-add median total (ms) |
|---|---|---|---|
| 32 | 8192 | 0.299186 | 0.640771 |
| 4096 | 64 | 0.276973 | 1.267312 |
| 262144 | 1 | 1.203464 | 3.001825 |

**Conclusion:** The linear constructor is asymptotically appropriate and faster in every measured case. The header has no ISA kernels, Barrett or Montgomery reduction, or empirically selected dispatch thresholds.

### Do `lowerBound` and `upperBound` Need Their Own Descent?

2026-10-07, same host, GCC 16.2, `-O2`, n = 2^20 values uniform in [0, 99], 2^23 uniform targets, 3 process runs each, beside a running stress suite.

| Form | Median (ms) | Loop before the change, same run (ms) |
|---|---|---|
| through `maxRight` | 2,091 | 1,856 |
| direct descent, paired rerun | 1,853 | 1,966 |

**Conclusion:** the direct descent is at parity with the previous loop and was kept.

The move of 2026-12-24 (SUP51), the stage `002-fenwick moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `713a716e1a9b`, base blob `57fddd83c01b`): identical against 2b2b72bd86e9, 3 builds, 569 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `b29f95782319`, base blob `713a716e1a9b`): identical against ed5217f1f54a, 3 builds, 569 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References inspected on 2026-09-27.

| Source | Use |
|---|---|
| [OI Wiki: 树状数组, 时间戳优化](https://oi-wiki.org/ds/fenwick/) | Read through its end on 2026-11-12 (the 2026-11-11 reading stopped at 100k characters): a `tag` per node beside `t`, `add` resets a stale node before adding, `getsum` skips stale nodes, `reset` increments `Tag` in O(1); the source of `FenwickTimestamp`. |
| [cp-algorithms: Fenwick Tree](https://cp-algorithms.com/data_structures/fenwick.html) | Zero- and one-based low-bit intervals, additive and group limitations, linear construction, multidimensional and range-update boundaries. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 9 | Fenwick and segment structures. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | FenwickTree reference. |

## Limits and Handoffs

None.

## Aliases

BIT (binary indexed tree), Fenwick tree; Library Checker `point_add_range_sum`; 树状数组, 二叉索引树, 二元索引树, 芬威克树, 单点修改区间查询, 树状数组上二分, 树状数组倍增; FenwickTimestamp: timestamp clear, multi-test Fenwick, 时间戳优化, 树状数组清空.

## History

- 2026-09-27: original DS01 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS01 re-audit: findings 1, 3, 4, 10–12, 14, 17, 19, 20, 23 and 24 (of 24 package findings) addressed in this header; `get`, `set`, `values`, `upperBound`, `maxRight`, `minLeft` added; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed (here the `maxRight` skip guard, restated contract comments, the domain line).
- 2026-10-13: prune removed `add1`, `prefixSum1`, `sum1` and `lowerBound1` (cases moved to the zero-based operations); full passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-11: DS01: `FenwickTimestamp` (`add`, `prefixSum`, `sum`, O(1) `clear`) added with its test groups and 9 probes, probe `add-past`; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: DS01 `/finish`: both `add` loops bounded for a negative index under `NDEBUG` (`uint(i) < uint(n)`), `clear` got its own complexity line, OI Wiki's timestamp section read to its end; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: tests added: probes `add-past`, `timestamp-add-past`.
- 2026-11-27: DS01 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); headers and tests unchanged.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (1 struct). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 79 MB) and g++-14 (peak 79 MB), one stress round (peak 913 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); in the header, functions only moved. The run tables of 2026-11-10 (SUP25) and 2026-11-12 (DS01) left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 55 items and failed 1, with all tasks right; the second read the 5 changed items and failed none. After the final review of the same day, a new reader read the 14 changed items and failed none; the last one read 1 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
