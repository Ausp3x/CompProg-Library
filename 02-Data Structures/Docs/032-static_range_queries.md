# 032-static_range_queries.hpp

## Overview

This header works on a list that never changes. For any range of it, you can count the number of different values, or count how often a value occurs. You can also find the smallest number that is missing in the range, and the values that occur often. If you know all ranges in advance, `staticRangeCountDistinct` and `rangeMex` answer all of them in one call. The structs answer one range at a time. To count the number of different values one range at a time, use [`PersistentDistinctCount`](018-persistentsegmenttree.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Mex:** the smallest of the numbers 0, 1, 2, and so on that does not occur. The mex of 2, 0, 1 is 3, and the mex of 2, 5 is 0.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Count the number of different values in each of many ranges that you know in advance</td><td><code>staticRangeCountDistinct(a, qs)</code></td><td class=mid><a href="#counting-values">Counting Values</a></td></tr>
<tr><td>Count the number of times <code>x</code> occurs in a range</td><td><code>StaticRangeFrequency&lt;int&gt; f(a)</code><br><code>f.count(l, r, x)</code></td><td class=mid><a href="#counting-values">Counting Values</a></td></tr>
<tr><td>Find the mex of each of many ranges that you know in advance</td><td><code>rangeMex(a, qs)</code></td><td class=mid><a href="#mex">Mex</a></td></tr>
<tr><td>Find the mex of a range when you do not know the other ranges yet</td><td><code>PersistentRangeMex p(a)</code><br><code>p.mex(l, r)</code></td><td class=mid><a href="#mex">Mex</a></td></tr>
<tr><td>Find the value that fills more than half of a range</td><td><code>RangeMajority&lt;int&gt; m(a)</code><br><code>m.majority(l, r, res)</code></td><td class=mid><a href="#frequent-values">Frequent Values</a></td></tr>
<tr><td>Find all values that occur at least <code>t</code> times in a range</td><td><code>RangeThresholdFrequency&lt;int&gt; h(a)</code><br><code>h.frequent(l, r, t)</code></td><td class=mid><a href="#frequent-values">Frequent Values</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/032-static_range_queries.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### Counting Values

```cpp
// Build a counter for the list 2, 0, 2, 1, 2, 5.
vector<int> a = {2, 0, 2, 1, 2, 5};
StaticRangeFrequency<int> f(a);

// Count the number of times 2 occurs in the whole list, and then in the range [1, 3).
f.count(0, 6, 2);    // = 3
f.count(1, 3, 2);    // = 1

// The value 9 does not occur at all.
f.count(0, 6, 9);    // = 0
```

```cpp
// Write down three ranges: the whole list 2, 0, 2, 1, 2, 5, then [1, 3), and an empty range.
vector<pair<int, int>> qs = {{0, 6}, {1, 3}, {4, 4}};

// Count the number of different values in each range.
staticRangeCountDistinct(a, qs);    // = {4, 2, 0}
```

#### Mex

```cpp
// Build the struct for the list 2, 0, 2, 1, 2, 5.
PersistentRangeMex p(a);

// Find the mex of the whole list. The numbers 0, 1, and 2 occur, and 3 does not.
p.mex(0, 6);        // = 3

// Find the mex of the range [2, 5), which holds 2, 1, 2. The number 0 does not occur.
p.mex(2, 5);        // = 0

// Declare another struct first, and give it the list later.
PersistentRangeMex later;
later = PersistentRangeMex(a);
later.mex(0, 2);    // = 1
```

```cpp
// Write down three ranges: the whole list 2, 0, 2, 1, 2, 5, then [1, 3), and an empty range.
vector<pair<int, int>> qs = {{0, 6}, {1, 3}, {4, 4}};

// Find the mex of each range.
rangeMex(a, qs);    // = {3, 1, 0}
```

#### Frequent Values

```cpp
// Build the struct for the list 2, 0, 2, 1, 2, 5.
RangeMajority<int> m(a);

// Find the value that fills more than half of the range [0, 5), where 2 occurs 3 times.
// The result says whether there is one, and `res` receives it.
int res = -1;
m.majority(0, 5, res);    // = true
res;                      // = 2

// In the whole list, 2 fills exactly half of the positions, which is not enough.
m.majority(0, 6, res);    // = false
```

```cpp
// Build the struct for the list 2, 0, 2, 1, 2, 5.
RangeThresholdFrequency<int> h(a);

// Find all values that occur at least 2 times in the whole list. Each pair holds a value
// and the number of times it occurs.
h.frequent(0, 6, 2);    // = {(2, 3)}

// Find all values that occur at least once in the range [0, 4).
h.frequent(0, 4, 1);    // = {(0, 1), (1, 1), (2, 2)}
```

### Good to Know

The most important points come first.

- **Mex types:** for the mex, the elements must be whole numbers of a type such as `int` or `lng`. With `char` or `bool`, the code does not compile. Negative elements have no effect.
- **Valid ranges:** in a list of length `n`, a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`.
- **Mex memory:** a `PersistentRangeMex` of 500000 elements needs about 120 MB. If you know all ranges in advance, `rangeMex` needs much less.
- **Smaller parts:** a `RangeThresholdFrequency` also finds the values that fill more than one third of a range. Call `h.frequent(l, r, (r - l) / 3 + 1)` for that. This works for every other part in the same way.
- **List comes later:** declare any of the structs without a list, such as `RangeMajority<int> m;`. Later, write `m = RangeMajority<int>(a);`.
- **Other questions:** for the `k`-th smallest value of a range, or the number of elements less than `x`, use [`WaveletMatrix`](017-waveletmatrix.md). For the sum, use [`PrefixSum`](005-prefix_sum.md), and for the minimum, use [`SparseTable`](004-sparsetable.md).
- **Printing:** `cout << f` writes the list, separated by spaces. A `PersistentRangeMex` does not store the list, so it writes the mex of `[0, 1)`, `[0, 2)`, and so on.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`T`:** the type of the elements, such as `int`

**Symbols in the Last Column:**

- ***d*:** the number of elements in the range of a call of `frequent`
- ***n*:** the length of the list
- ***q*:** the number of ranges in `qs`
- ***t*:** the last argument of `frequent`

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="ec19855e"><th rowspan="3">Counting Values</th><td><code>staticRangeCountDistinct(a, qs)</code><br><code class="more">vector&lt;int&gt;</code></td><td>A list with the number of different values in each range of <code>qs</code><br><code>qs</code> is a list of pairs <code>{l, r}</code>, and the result has the same order</td><td class=time>O((<i>n</i> + <i>q</i>) log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)</span></td></tr>
<tr data-seen="0c5feea1"><td><code>StaticRangeFrequency&lt;T&gt; f(a)</code></td><td>A counter for the list <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="c8c257c8" data-bound="Q; O(1)"><td><code>f.count(l, r, x)</code><br><code class="more">int</code></td><td>The number of times <code>x</code> occurs in the range <code>[l, r)</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5b35c210"><th rowspan="4">Mex</th><td><code>rangeMex(a, qs)</code><br><code class="more">vector&lt;int&gt;</code></td><td>A list with the mex of each range of <code>qs</code><br><code>qs</code> is a list of pairs <code>{l, r}</code>, and the result has the same order<br><span class="more">Use it when you know all ranges in advance, because it needs less memory</span></td><td class=time>O((<i>n</i> + <i>q</i>) log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)</span></td></tr>
<tr data-seen="92ada99f" data-bound="O(1); O(1)"><td><code>PersistentRangeMex p</code></td><td>A struct for an empty list<br><span class="more">Use it when you get the list later, and then write <code>p = PersistentRangeMex(a)</code></span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="92ada99f"><td><code>PersistentRangeMex p(a)</code></td><td>A struct for the list <code>a</code><br><span class="more">Use it when you do not know all ranges in advance</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="a6faa823" data-bound="Q; O(1)"><td><code>p.mex(l, r)</code><br><code class="more">int</code></td><td>The mex of the range <code>[l, r)</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65a702e0"><th rowspan="4">Frequent Values</th><td><code>RangeMajority&lt;T&gt; m(a)</code></td><td>A struct for the list <code>a</code><br><span class="more">Use it to find the value that fills more than half of a range</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b73e5533" data-bound="Q; O(1)"><td><code>m.majority(l, r, res)</code><br><code class="more">bool</code></td><td>Writes the value that fills more than half of the range <code>[l, r)</code> into <code>res</code><br><code>true</code> if there is one. Otherwise <code>false</code>, and <code>res</code> does not change</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d4d3f9d6"><td><code>RangeThresholdFrequency&lt;T&gt; h(a)</code></td><td>A struct for the list <code>a</code><br><span class="more">Use it to find all values that occur often in a range</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="f8ca4607" data-bound="O((1 + d / t) * log(n)); O(1 + d / t)"><td><code>h.frequent(l, r, t)</code><br><code class="more">vector&lt;pair&lt;T, int&gt;&gt;</code></td><td>All values that occur at least <code>t</code> times in the range <code>[l, r)</code>, the smallest one first<br>Each pair holds a value and the number of times it occurs<br><code>t</code> must be at least 1</td><td class=time>O((1 + <i>d</i> / <i>t</i>) log&nbsp;<i>n</i>)<br><span class="more">O(1 + <i>d</i> / <i>t</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `032-static_range_queries_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

```cpp
// Build the struct for the list 2, 0, 2, 1, 2, 5. Find the mex of the whole list.
PersistentRangeMexLite pl(a);
pl.mex(0, 6);               // = 3

// Find the value that fills more than half of the range [0, 5).
// The result says whether there is one, and `best` receives it.
RangeMajorityLite<int> ml(a);
int best = -1;
ml.majority(0, 5, best);    // = true
best;                       // = 2
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `staticRangeCountDistinct`, `StaticRangeFrequency`, `rangeMex`, and `RangeThresholdFrequency` are short enough to copy as they are.

<table class="overview">
<tr><th></th><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="119fe4a9"><th rowspan="1">Mex</th><td><code>PersistentRangeMexLite pl(a)</code></td><td>Always starts from a list, so <code>PersistentRangeMexLite pl;</code> does not compile<br>Cannot be printed with <code>cout</code></td><td class=time>29</td></tr>
<tr data-seen="b5084a36"><th rowspan="1">Frequent Values</th><td><code>RangeMajorityLite&lt;int&gt; ml(a)</code></td><td>Always starts from a list, so <code>RangeMajorityLite&lt;int&gt; ml;</code> does not compile<br>Cannot be printed with <code>cout</code></td><td class=time>27</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`032-static_range_queries.hpp`](<../032-static_range_queries.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `Min`" means every step in the row of `Min`. That row also links its file.
4. "In `static_range_queries_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace static_range_queries_detail {
    // Paste the pieces here, such as `occurrences`.
} // namespace static_range_queries_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="6">Shared Pieces</th><td><code>MajorityVote</code><br>in <a href="../../02-Data%20Structures/000-monoids.hpp"><code>02-Data Structures/000-monoids.hpp</code></a></td><td><ol><li><code>MajorityVote</code> <span class="more">272–280</span></li></ol></td></tr>
<tr><td><code>Min</code><br>in <a href="../../02-Data%20Structures/000-monoids.hpp"><code>02-Data Structures/000-monoids.hpp</code></a></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span></li><li><code>Min</code> <span class="more">92–97</span></li></ol></td></tr>
<tr><td><code>Fenwick</code><br>in <a href="../../02-Data%20Structures/002-fenwick.hpp"><code>02-Data Structures/002-fenwick.hpp</code></a></td><td><ol><li><code>Fenwick</code> <span class="more">7–82</span></li></ol></td></tr>
<tr><td><code>SegmentTree</code><br>in <a href="../../02-Data%20Structures/003-segmenttree.hpp"><code>02-Data Structures/003-segmenttree.hpp</code></a></td><td><ol><li><code>SegmentTree</code> <span class="more">7–135</span></li></ol></td></tr>
<tr><td><code>WaveletMatrix</code><br>in <a href="../../02-Data%20Structures/017-waveletmatrix.hpp"><code>02-Data Structures/017-waveletmatrix.hpp</code></a></td><td><ol><li><code>WaveletMatrix</code> <span class="more">7–117</span></li></ol></td></tr>
<tr><td><code>PersistentSegmentTree</code><br>in <a href="../../02-Data%20Structures/018-persistentsegmenttree.hpp"><code>02-Data Structures/018-persistentsegmenttree.hpp</code></a></td><td><ol><li>In <code>persistentsegmenttree_detail</code>: <code>NoAction</code> <span class="more">6</span>, <code>Action</code> <span class="more">8–10</span></li><li><code>PersistentSegmentTree</code> <span class="more">15–195</span></li></ol></td></tr>
<tr><th rowspan="2">Counting Values</th><td><code>staticRangeCountDistinct</code></td><td><ol><li>All of <code>Fenwick</code></li><li>In <code>static_range_queries_detail</code>: <code>occurrences</code> <span class="more">11–18</span>, <code>byRight</code> <span class="more">20–26</span></li><li><code>staticRangeCountDistinct</code> <span class="more">33–48</span></li></ol></td></tr>
<tr><td><code>StaticRangeFrequency</code></td><td><ol><li>In <code>static_range_queries_detail</code>: <code>occurrences</code> <span class="more">11–18</span></li><li><code>StaticRangeFrequency</code> <span class="more">51–79</span></li></ol></td></tr>
<tr><th rowspan="2">Mex</th><td><code>rangeMex</code></td><td><ol><li>All of <code>Min</code></li><li>All of <code>SegmentTree</code></li><li>In <code>static_range_queries_detail</code>: <code>byRight</code> <span class="more">20–26</span></li><li><code>rangeMex</code> <span class="more">86–98</span></li></ol></td></tr>
<tr><td><code>PersistentRangeMex</code></td><td><ol><li>All of <code>Min</code></li><li>All of <code>PersistentSegmentTree</code></li><li><code>PersistentRangeMex</code> <span class="more">101–126</span></li></ol></td></tr>
<tr><th rowspan="2">Frequent Values</th><td><code>RangeMajority</code></td><td><ol><li>All of <code>MajorityVote</code></li><li>All of <code>SegmentTree</code></li><li>In <code>static_range_queries_detail</code>: <code>occurrences</code> <span class="more">11–18</span></li><li><code>StaticRangeFrequency</code> <span class="more">51–79</span></li><li><code>RangeMajority</code> <span class="more">133–159</span></li></ol></td></tr>
<tr><td><code>RangeThresholdFrequency</code></td><td><ol><li>All of <code>WaveletMatrix</code></li><li><code>RangeThresholdFrequency</code> <span class="more">163–188</span></li></ol></td></tr>
<tr><th rowspan="2">Lite File</th><td><code>PersistentRangeMexLite</code></td><td><ol><li><code>PersistentRangeMexLite</code> <span class="more">7–41</span></li></ol></td></tr>
<tr><td><code>RangeMajorityLite</code></td><td><ol><li><code>RangeMajorityLite</code> <span class="more">45–77</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS28. New header of free functions and query structs over a fixed array: distinct counts, value frequency, mex, strict majority and threshold frequency. The Contest profile requires no benchmark here (no ISA code, reduction or tuned threshold); the scratch timings under [Benchmarks](#benchmarks) record the constant. Dependencies: `000-monoids.hpp` (`Min`, `MajorityVote`), `002-fenwick.hpp`, `003-segmenttree.hpp`, `017-waveletmatrix.hpp`, `018-persistentsegmenttree.hpp`. Every algorithm is deterministic and exact.

- API names (`count`, `mex`, `majority` with a `bool` status, `frequent` returning `(value, count)` pairs) kept by user decision 2026-11-02.
- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions) (user decision 2026-11-02): the all-distinct test and the k-th missing value. Weighted distinct sum, closest equal pair, exact-`k` frequency counts and xored mex are planned Esoteric row 73 (`staticRangeDistinctSum`, `staticRangeClosestEqual`, `staticRangeCountValueEqualsFrequency`, `RangeXoredMex`), and `RangeMexChange` row 71.
- `00-Guidelines/Ledgers/library-checker-coverage.json`: `majority_voting` now targets rows 00, 03 and 16 and `point_set_range_frequency` row 16 only, since row 32 has no point update (user decision 2026-11-02).

### Ranges and Queries

Ranges are zero-based and half-open, `0 <= l <= r <= n`, asserted once per query (offline functions assert every query before answering). Offline functions return answers in query order and accept queries in any order, duplicates and empty ranges included. Values need only the operators named per item; no hashing is used.

### Domains

- `rangeMex` and `RangeMajority` inherit the `2^29` size bound of `SegmentTree`, and `PersistentRangeMex` is limited to `2^26` by its pool indices. These limits do not matter at contest sizes, and no test reaches them.
- Integer types: `bool`, `char` and `char8_t` are rejected at compile time (checked by the `/finish` audit, 2026-11-02); `int8_t`, `int`, `uint`, `lng` and `ulng` are tested; `int16_t`, `uint16_t` and `__int128` compile but are untested.

### Violated Preconditions

Under `NDEBUG`:

- An out-of-range query bound makes `byRight` index outside its bucket array, so the offline functions are undefined there, not merely meaningless; judges keep assertions, so the asserts catch it.
- `PersistentRangeMex::mex` with a bad `r` reads `ver[r]` out of bounds the same way, and a constructor with `n` above about 7.7 * 10^7 (beyond the `2^26` bound) overflows the `int` reserve size.
- `frequent` with `t <= 0` returns an empty list through its loop guard, and the start rank is computed in `lng`, so `t = INT_MIN` does not overflow; a scratch `-O0 -DNDEBUG -fsanitize=undefined` probe of `t = 0`, `-1` and `INT_MIN` terminated without a report on 2026-11-02.
- The `NDEBUG` probes and the timing table were one-off scratch runs with no committed driver.

### staticRangeCountDistinct

- **Input:** `staticRangeCountDistinct(a, qs)`. `T` needs only `<` (equality is `!(x < y) && !(y < x)`); `n < 2^31`.
- **Result:** For each `(l, r)` the number of distinct values in `a[l, r)`; an empty range gives 0.
- **Cost:** O(n * log(n)) sort, O((n + q) * log(n)) sweep, O(n + q) memory.
- **Algorithm:** Queries are bucketed by `r` with a counting sort (`static_range_queries_detail::byRight`), O(n + q).
- **Why It Works:** Sorting `(a[i], i)` stably by value gives `prv[i]`, the previous index with an equal value (or -1). Sweeping `r` upward, after positions `< r` are added the Fenwick tree holds +1 exactly at each value's last occurrence before `r`, since adding `i` moves the mark from `prv[i]` to `i`. So `sum(l, r)` counts the values whose last occurrence before `r` is at least `l`, the distinct values of the range.
- **Uses:** Distinct count (`static_range_count_distinct`, ei1333 `static-range-count-distinct`): `staticRangeCountDistinct`. All-distinct test: `staticRangeCountDistinct == r - l`.
  - Online distinct count: row 18 `PersistentDistinctCount` (online, kept by user decision 2026-10-27).

### StaticRangeFrequency

- **Input:** `StaticRangeFrequency<T>(a)`. `T` needs only `<`; `n < 2^31`; default construction gives `n = 0`.
- **Methods:** `count(l, r, x)`: the number of `i` in `[l, r)` with `a[i]` equivalent to `x` under `<`. `x` need not occur in `a` (gives 0).
- **Cost:** O(n * log(n)) build, O(log(n)) query, O(n) memory.
- **Algorithm:** Storage: the pairs `(a[i], i)` sorted by value, then position. `count` is the difference of two lower bounds on `(x, r)` and `(x, l)`.
  - The protected helper `lowerIndex(x, i)` is the number of stored pairs before `(x, i)` in that order; `values()` rebuilds `a` in index order from the pairs in O(n) time and space.
- **Uses:** Static range frequency (Library Checker `static_range_frequency`): `StaticRangeFrequency::count`.
  - Kept beside row 17 `WaveletMatrix::countEqual`, row 16 `MergeSortTree::countEqual` and row 18 `PersistentValueTree::countEqual` as a constant-factor variant (ruling 4 of `duplicates.md`): O(n) words, one pair of binary searches, and only `<` needed.

### rangeMex

- **Input:** `rangeMex(a, qs)`. `T` is a signed or unsigned integer type other than `bool` and the character types (`std::cmp_less` rejects those); values below 0 or at least `n` are ignored, because a range of length at most `n` has mex at most `n`. `n <= 2^29` (the segment tree's size bound).
- **Result:** For each `(l, r)` the least nonnegative integer absent from `a[l, r)`; an empty range gives 0.
- **Cost:** O((n + q) * log(n)) time, O(n + q) memory.
- **Why It Works:** Sweeping `r`, a `SegmentTree<Min<int>>` over values `[0, n)` holds each value's last occurrence before `r` (or -1). `v` is in `a[l, r)` iff `last[v] >= l`, so the mex is the first `v` with `last[v] < l`. `maxRight(0, x >= l)` returns that `v`, or `n` when all of `[0, n)` occur (the range is then the whole array). The predicate holds on `e() = INT_MAX` and stays false once it fails, as `maxRight` requires.

### PersistentRangeMex

- **Input:** `PersistentRangeMex(a)`. `T` is as for `rangeMex`; `n < 2^26`, so the reserved `(m + 2) * (bit_width(n) + 1)` pool nodes, for `m` values in `[0, n)`, fit `int` indices.
  - That bound covers the fill build's at most `2 * (bit_width(n) + 1)` nodes and at most `bit_width(n) + 1` path copies per set, so the pool never grows during the sets; ignored values reserve nothing. Default construction gives `n = 0`.
- **Methods:** `mex(l, r)`: the same results as `rangeMex`, online.
- **Cost:** O(n * log(n)) build and memory (the pool is reserved up front), O(log(n)) per query. Choose it over `rangeMex` when queries arrive online (forced decoding); the offline sweep uses O(n) memory.
- **Algorithm:** Version `ver[r]` of a `PersistentSegmentTree<Min<int>>` (filled with -1) is `rangeMex`'s `last` array at `r`; an ignored value reuses the previous version. A query runs `maxRight` on `ver[r]`.

### RangeMajority

- **Input:** `RangeMajority<T>(a)`. `T` is default-constructible (`MajorityVote::e()`), ordered by `<` and comparable by `==`, where `==` agrees with the equivalence of `<` (`x == y` iff neither is less); `n <= 2^29`.
- **Methods:** `majority(l, r, res)`: returns true and stores in `res` the value occurring more than `(r - l) / 2` times (`2 * count > r - l`), or returns false and leaves `res` untouched. An empty range gives false.
- **Cost:** Exact and deterministic: O(n * log(n)) build (the sort), O(log(n)) query, O(n) memory.
- **Algorithm:** Candidate: the `SegmentTree<MajorityVote<T>>` product over the range. `StaticRangeFrequency::count` verifies the candidate. The protected static helper `leaves(a)` maps `a` to the `MajorityVote` leaves of the tree.
- **Why It Works:**
  - `MajorityVote::op` is not associative, but every bracketing keeps the invariant of [000-monoids.md](000-monoids.md) (`s_y >= count_y - (len - count_y)` for every value `y`), so a strict majority ends as the candidate.
  - `SegmentTree::prod` combines the range's leaves in order under some bracketing (its left and right accumulators), which is all the invariant needs; row 03's associativity requirement is relaxed here on that implementation property, and the majority tests exercise the tree's real bracketings.
- **Uses:** `RangeThresholdFrequency::frequent` with `t = (r - l) / 2 + 1` gives the same answer by another algorithm; both are kept (user decision 2026-11-02).

### RangeThresholdFrequency

- **Input:** `RangeThresholdFrequency<T>(a)`. `T` needs `<` and an `==` that agrees with its equivalence (`WaveletMatrix` deduplicates with `unique`); `n < 2^31`.
- **Methods:** `frequent(l, r, t)`: every `(value, count)` with `count >= t` in `[l, r)`, by increasing value; `t >= 1` is asserted. `t = 1` lists all distinct values with their counts, and `t > r - l` gives an empty list.
- **Cost:** O((1 + min(d, (r - l) / t)) * log(n)) per query for `d` distinct values in the range, with at most `(r - l) / t` reported pairs; the wavelet matrix takes O(n * log(n)) build and O(n * log(n)) bits.
- **Algorithm:** One `WaveletMatrix::descend` on a candidate gives both the count below it and its own count (the run it leaves); the scan reports it when its count is at least `t` and jumps to the first sampled rank after its block, so every candidate block is visited once. The rank counter is `lng`, so the jump cannot overflow.
  - The scan relies only on `descend`, row 17's public helper with its contract in [017-waveletmatrix.md](017-waveletmatrix.md) (user decision 2026-11-02). The candidate's rank is recomputed by `lowerRank` (one binary search per candidate, dominated by the descents) instead of read from the address `kth` returns, an undocumented internal.
- **Why It Works:** In sorted order, a value with count `c >= t` fills a block of `c` consecutive ranks, which contains a rank `k` with `k % t == t - 1`, so the candidates are `kth(l, r, k)` at such ranks.
- **Uses:** A k-majority query (count above `(r - l) / k`) is `t = (r - l) / k + 1`. k-majority and Misra–Gries frequent elements: `frequent` with `t = (r - l) / k + 1`.

### Lite Forms

Both stand in `032-static_range_queries_lite.hpp` (`03-cpp.md`, Lite Forms).

- `PersistentRangeMexLite(a)`, `mex(l, r)`: the Lite form of `PersistentRangeMex`, with its algorithm, domain and results (`T` an integer type other than `bool` and the character types, ignored values below 0 or at least `n`, `n < 2^26`) and the same bounds: O(n * log(n)) build and memory, O(log(n)) per query.
  - Storage: a persistent tree over the values `[0, n)` in three parallel arrays `lc`, `rc` and `last` (the left child, right child and the minimum last occurrence of the node's values). Node 0 is the all-absent tree of every size (its children are itself, `last = -1`), so no fill build is needed and an ignored value reuses the previous version, as in the full type. `set` copies the path to the value's leaf, O(log(n)) new nodes.
  - `mex` descends from `ver[r]` to the first value whose last occurrence is below `l`, going left whenever the left child holds one; when the whole tree has every value at or above `l` the descent ends at the last leaf and returns `n`, as `maxRight` does in the full type.
  - Kept: the bounds assertion of `mex` and the size assertion of the constructor (it keeps the node indices within `int`). Left out: the default constructor (an empty vector gives `n = 0`), the up-front pool reserve of the full type (the arrays grow by `push_back`, amortized O(1) per node), and `<<`, which the hook repeats (Printing). The struct is not a template, like the full type; the constructor's element type `T` is its template parameter, without a default.
- `RangeMajorityLite<T>(a)`, `majority(l, r, res)`: the Lite form of `RangeMajority`, with its algorithm, domain and results (`T` default-constructible, ordered by `<` and comparable by an `==` that agrees with it, `n <= 2^29`; `res` untouched on false, an empty range false) and the same bounds: O(n * log(n)) build, O(log(n)) per query, O(n) memory.
  - Candidate: the Boyer–Moore vote (`vote`, the `MajorityVote::op` of [000-monoids.md](000-monoids.md) with an `int` count) folded over the range's nodes of a bottom-up tree of `2 * n` nodes, leaves at `n + i`. The iterative query visits disjoint nodes whose union is `[l, r)`; the vote keeps the invariant `s_y >= count_y - (len - count_y)` under every bracketing and order, so a strict majority ends as the candidate, as in the full type.
  - Verification: the pairs `(a[i], i)` sorted by `pair`'s order (`T`'s `<`, then the index; C++20 synthesizes it from `<` alone), and the candidate's count is the difference of two lower bounds on `(x, r)` and `(x, l)`, the full type's `StaticRangeFrequency::count`.
  - Kept: the bounds assertion of `majority` and the size assertion of the constructor. Left out: the default constructor (an empty vector gives `n = 0`) and `<<`, which the hook repeats (Printing).

### Printing

- `StaticRangeFrequency`: `os << f` writes `a` in index order, each value through `T`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time and O(n) space; the `debugView` hook (`03-cpp.md`, Printing) records `a` as one sequence.
- `PersistentRangeMex`: the structure keeps no copy of `a` (ignored values leave no trace), so `os << p` writes what it answers instead: the prefix mexes `mex(0, r)` for `r = 1 … n`, separated by single spaces (nothing for `n = 0`), in O(n * log(n)); the `debugView` hook records the same sequence.
- `RangeMajority`: `os << m` and the `debugView` hook are those of its `StaticRangeFrequency`: `a` in index order, O(n) time and space.
- `RangeThresholdFrequency`: `os << t` writes `a` in index order through `WaveletMatrix::access`, separated by single spaces (nothing for `n = 0`), in O(n * log(n)); the `debugView` hook records `a` as one sequence.
- `PersistentRangeMexLite`: the `debugView` hook of the full type on the form's fields, the prefix mexes `mex(0, r)` for `r = 1 … n`, with the same text as the full type.
- `RangeMajorityLite`: the `debugView` hook of the full type on the form's fields, `a` in index order read from the leaves, with the same text as the full type.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `RangeThresholdFrequency::frequent`: visits the ranks `t - 1, 2 * t - 1, ...` of `[l, r)`, jumping past each value's whole run.
  - Guard, `for (lng k = lng(t) - 1; t > 0 && k < r - l;)`: with `NDEBUG` a `t <= 0` returns an empty list instead of dividing by `t = 0` or stepping `k` backwards for `t < 0`; with assertions on, `t >= 1` holds and `t > 0` is always true. The probes `frequent-zero-threshold` and `frequent-negative-threshold` stop at the `assert` first.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/032-static_range_queries_tester.cpp`, entry `032-static_range_queries_tester.py` (driver `_00_contest_runner.py`; optimized, checked and ASan/UBSan builds; 34 assertion probes). BF is a brute force over the range with an ordered map or a direct count; the literal hand cases check the brute forces themselves. Seven deliberately broken scratch copies of the header (truncated mex values, an off-by-one majority test, wrong `frequent` ranks and others) all failed the tester (2026-11-02).

- Arrays: tiny and wide alphabets with extremes, one dominant value, all equal, sorted, reversed, runs, permutations of `0 … n - 1` and gapped `0 … k`.
- Queries: random order with duplicates, empty ranges, `l == r == n`, full, prefix, suffix and short ranges.
- Modes: quick runs exhaustive lengths up to 4, 10 random rounds per type and profile with `n <= 24`, and a scale test at n = q = 1000. Full runs exhaustive lengths up to 6 (mex up to 5 over 6 values), 60 generic and 100 mex rounds with `n <= 64`, and scale n = q = 2 · 10^5.
- Stress runs exhaustive lengths up to 7 (mex 6), 400 and 600 rounds with `n <= 160`, and scale n = 5 · 10^5, q = 10^5; the ASan build runs 1/8 of the rounds at n = q = 2 · 10^5. The checked build's scale tests use n = 3000 in full and stress, since debug `lower_bound` is linear. `mexExhaustive` also covers `int8_t` with -128, -1 and 127.

| Operation | Test | Oracle |
|---|---|---|
| `staticRangeCountDistinct` | hand, edges, exhaustive (`int`, `string`, a key with only `<`, a point struct), random, scaleGeneric | literals; BF; Mo's algorithm at scale |
| `StaticRangeFrequency::count` | the same groups; `x` below all, above all, between values, absent, present | BF; an offline prefix sweep at scale |
| `rangeMex` | hand, edges, mexExhaustive (`int`, `lng`, `uint`, `ulng` with -1, 2^32 + 1, `LLONG_MIN`, `UINT_MAX`, `ULLONG_MAX`, values at `n - 1`, `n`, `n + 1`), randomMex (six profiles), scaleMex | BF; Mo's algorithm with sqrt blocks at scale |
| `PersistentRangeMex::mex` | as `rangeMex`, plus default construction and `n = 0` | the same |
| `RangeMajority::majority` | hand, edges, exhaustive, random (`int`, `lng`, `string`, point struct; dominant value at 50, 51, 60, 70, 95%), scaleGeneric samples | BF; a counting tally at scale; `res` checked untouched on false |
| `RangeThresholdFrequency::frequent` | the same; exhaustive tries every `t` in 1 … len + 1; random tries `t` in {1, 2, len/3 + 1, len/2, len/2 + 1, len, len + 1, `INT_MAX`} | BF; a counting tally at scale |
| `PersistentRangeMexLite::mex` | `lite`: the literal, edge (`n = 0`, values beyond 32 bits and the sign bit), mexExhaustive, randomMex and scaleMex cases of `PersistentRangeMex`, through the same functions templated over the type | the same |
| `RangeMajorityLite::majority` | `lite`: the literal, edge, exhaustive (`int`, `string`, point struct), random and scaleGeneric cases of `RangeMajority`, through the same functions templated over the type | the same |
| `<<`, `debugView` of the four structs | `printing` | Literal text of a small value of each (`string` and `Pt` values, a negative value, a value at or above `n` that `PersistentRangeMex` ignores) and of each empty value |
| `debugView` of the two Lite forms | `lite` | The full types' literal text and the full types' own hook output on the same value, and `{}` for an empty value |
| Preconditions | probes: `l > r`, `r > n`, `l < 0` for every operation, the Lite forms included (`lite-*`), and `r > n = 0` for both forms; `t = 0` and `t = -1` for `frequent`; `2^26` values for both persistent forms (`persistent-size`, `lite-persistent-size`) | checked build aborts |

## Commands and Results

2026-12-21 (SUP35), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-11-02 (DS28).

| Run | Result |
|---|---|
| `07-checks.py --headers`, the 14 headers the review of 2026-12-21 changed, 190 stages | PASS |
| full, GCC 16.2.1 | PASS, 3 configurations, 34 assertion probes; peak 2224 MB. On 2026-11-02 (seed 20261102): 8,584,909 checks (optimized and ASan), 4,240,709 (checked) |
| full, GCC 14.4.1 | PASS, 34 assertion probes; peak 2252 MB. On 2026-11-02: the same check counts |
| stress, one round | PASS; peak 941 MB. On 2026-11-02 (seed 7): 29,103,590 checks (optimized), 21,409,440 (checked), 25,753,609 (ASan) |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |

```bash
python3 '96-Local Testing/07-checks.py' --headers '02-Data Structures/032-static_range_queries.hpp'
python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 20261102      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode stress --seed 7
```

Coverage run (2026-12-21, header blob `f5b0e276f790`; `05-testing.md`, Coverage), the stage `032-static_range_queries coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 110 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 44 branches, 9 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 23, 58, 109, 115, 142 and 171, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 13: a size assertion whose failing input the tester does not build: 2^31 values, 2 GB and more; line 88: a size assertion whose failing input the tester does not build: over 2^29 values of an integer type wider than a character, 1 GB and more; line 173: the outcome `t <= 0` of `RangeThresholdFrequency::frequent`, which its assertion `t >= 1` excludes before the loop.

Coverage run (2026-12-21, lite blob `214b5ee39bd5`; `05-testing.md`, Coverage), the stage `032-static_range_queries coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 48 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/032-static_range_queries_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 23 branches, 4 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 13, 18, 51 and 58, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

## Benchmarks

### How Long Do Half a Million Questions Take?

Scratch timing only, not a gate. Conditions: 2026-11-02, AMD Ryzen AI 9 HX 370 (WSL2), `g++` 16.0.1 `-std=gnu++20 -O2`, one run, n = q = 5 · 10^5, uniform values in `[0, σ)` and uniform ranges from `mt19937` seed 1. Each time includes the build, and every answer is summed so the work stays live.

| Operation | σ = 10^9 | σ = 1000 | σ = 2 |
|---|---|---|---|
| `staticRangeCountDistinct` | 51 ms | 56 ms | 50 ms |
| `StaticRangeFrequency` (build + q counts) | 135 ms | 127 ms | 113 ms |
| `rangeMex` | 39 ms | 46 ms | 58 ms |
| `PersistentRangeMex` | 21 ms | 325 ms | 298 ms |
| `RangeMajority` | 194 ms | 207 ms | 266 ms |
| `frequent`, `t = max(1, (r - l) / 4)` | 797 ms | 306 ms | 35 ms |

The `PersistentRangeMex` and `frequent` rows are from a rerun after the review changes (pool reserve, block jump). Peak memory was 132 MB.

**Conclusion:** every operation answers in less than a second; the Library Checker limit for both problems is 5 s.

The move of 2026-12-24 (SUP51), the stage `032-static_range_queries moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `0d4c4e4d0691`, base blob `f5b0e276f790`): identical against 2b2b72bd86e9, 3 builds, 2907 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `214b5ee39bd5`, base blob `214b5ee39bd5`): identical against 2b2b72bd86e9, 3 builds, 2907 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `4e1d3e6f4e14`, base blob `0d4c4e4d0691`): identical against ed5217f1f54a, 3 builds, 2907 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `3f4c6e910dbb`, base blob `214b5ee39bd5`): identical against ed5217f1f54a, 3 builds, 2907 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

The completeness sweep fetched these on 2026-11-02 ([00-sources.md](00-sources.md#fetched-2026-11-02-ds28-sweep)). The mex sweep, both mex structures, the majority verification and the threshold sampling argument were written from the contracts above.

| Source | Use |
|---|---|
| Library Checker `static_range_count_distinct`, `static_range_frequency`, `majority_voting` (task statements and `info.toml`) | Statements and limits; `majority_voting` has point updates and stays outside the row. |
| ei1333 `other/static-range-count-distinct.hpp` | The offline Fenwick sweep over last occurrences. |
| maspypy `ds/static_range_frequency.hpp` | Position lists per value (a hash map there; a sorted pair array here, which needs only `<`). |

## Limits and Handoffs

- No `97-Online Testing` solution uses this header yet, and the Library Checker problems named above were not submitted (`01-principles.md`, Scope Discipline).

## Aliases

主元素问题, 线段树与离线询问, 区间数颜色, 区间不同数个数, 区间出现次数, 区间mex, 区间绝对众数, 区间频率; offline segment tree queries, range distinct count, range majority, range mex, range frequency.

## History

- 2026-11-02: DS28 first implementation; tester follow-ups fixed (type requirements of `RangeMajority` and `RangeThresholdFrequency`, `lng` rank counter in `frequent`); the review's 6 findings and 5 nits fixed (among them the `NDEBUG` loop on `t <= 0`, the majority proof from the bracketing invariant, the pool reserve, the mex type domain with an `int8_t` case, `frequent` jumping past each block); quick, full (seed 20261102) on g++ and g++-14, stress (seed 7) and `02-integration.py` passed.
- 2026-11-02: `/finish` audit, 3 defects and 2 nits fixed (`t = INT_MIN` start rank, `n <= 2^29` wording, pool reserve only for values in `[0, n)`), limits recorded; user decisions on the `descend` contract in row 17, the API names and the Library Checker ledger; diff review, 4 nits fixed; quick, full (seed 20261102) on g++ and g++-14, stress (seed 7), row 17 quick, `02-integration.py` and `03-consistency.py` passed.
- 2026-11-03: maintainer `/merge-pr 1`: `03-consistency.py` and `plan.py check` results recorded, the clone-specific limit dropped (SUP17/SUP18/SUP19's note keeps the follow-up); row 17 lists and tests `descend` and `lowerRank`, which `frequent` uses; the gate passed quick, full on g++ and g++-14 and `02-integration.py --sanitizers`.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 2224 MB) and g++-14 (peak 2252 MB), one stress round (peak 941 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 the precondition probe `lite-persistent-size` was added, which tests the size assertion of `PersistentRangeMexLite`, and the full runs, the stress round and extraction `testers` were rerun with it and passed.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the loop of `RangeThresholdFrequency::frequent` is tagged as the guard of a threshold below 1, with its item under Internals, and the probe `persistent-size` checks the size assertion of `PersistentRangeMex`. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, the coverage run.
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header got group labels, and its Lite forms are unchanged. The boundaries and violated preconditions under Limits and Handoffs moved to Contracts. The run tables of 2026-11-02, 2026-11-03, and 2026-11-10 (SUP25) left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 61 items and failed 1, with all tasks right; the second read the 3 changed items and failed none. After the final review of the same day, a new reader read the 25 changed items and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
