# 018-persistentsegmenttree.hpp

## Overview

This header keeps every version of a list. Each change makes a new version, and leaves the old ones as they were. In any version, `PersistentSegmentTree` combines the elements of a range, such as their sum or their minimum. `PersistentDualSegmentTree` changes whole ranges, and reads only single positions. The other two structs keep a list that never changes. `PersistentValueTree` finds the k-th smallest value of a range, and `PersistentDistinctCount` counts the different ones. If you only need the k-th smallest value, [`WaveletMatrix`](017-waveletmatrix.md) is faster. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Version:** one state of the data. The versions have the numbers 0, 1, 2, and so on, in the order in which they were made.
- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Change:** something that happens to every element of a range at once, such as adding 5 to each.
- **Operation with changes:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two elements. It also says what a change does to an element. `RangeAddRangeMin<int>` adds a number to each element of a range, and finds the minimum of a range.
- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.
- **Condition `pred`:** a function that gets the result of a range, such as its sum, and returns `true` or `false`. If it returns `false` for a range, it must also return `false` for every longer range that contains this one. So a limit on the sum, such as `s <= 14`, works only if no element is negative.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

Here, `A` stands for an operation, `a` for a list, `n` for the length of a list, and `f` for a change. The table of [`000-monoids.hpp`](000-monoids.md#which-one-to-use) helps to choose `A`.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Change a list, and find the minimum, the sum, or a similar result in any version</td><td><code>PersistentSegmentTree&lt;A&gt; t(a)</code><br><code>t.set(v, i, x)</code><br><code>t.prod(v, l, r)</code></td><td class=mid><a href="#persistentsegmenttree-mutation">PersistentSegmentTree: Mutation</a></td></tr>
<tr><td>Change whole ranges, and find the result of a range in any version</td><td><code>PersistentSegmentTree&lt;A&gt; t(a)</code><br><code>t.apply(v, l, r, f)</code><br><code>t.prod(v, l, r)</code></td><td class=mid><a href="#persistentsegmenttree-mutation">PersistentSegmentTree: Mutation</a></td></tr>
<tr><td>Replace the range <code>[l, r)</code> of version <code>v</code> by the same range of version <code>w</code></td><td><code>PersistentSegmentTree&lt;A&gt; t(a)</code><br><code>t.copyRange(v, w, l, r)</code></td><td class=mid><a href="#persistentsegmenttree-mutation">PersistentSegmentTree: Mutation</a></td></tr>
<tr><td>Change whole ranges, and read only single positions</td><td><code>PersistentDualSegmentTree&lt;A&gt; u(n)</code><br><code>u.apply(v, l, r, f)</code><br><code>u.get(v, i)</code></td><td class=mid><a href="#persistentdualsegmenttree">PersistentDualSegmentTree</a></td></tr>
<tr><td>Find the <code>k</code>-th smallest value of a range in a list that never changes, from <code>k = 0</code> on</td><td><code>PersistentValueTree&lt;int&gt; w(a)</code><br><code>w.rangeKth(l, r, k)</code></td><td class=mid><a href="#persistentvaluetree">PersistentValueTree</a></td></tr>
<tr><td>Count the number of elements of a range that are less than <code>x</code></td><td><code>PersistentValueTree&lt;int&gt; w(a)</code><br><code>w.countLess(l, r, x)</code></td><td class=mid><a href="#persistentvaluetree">PersistentValueTree</a></td></tr>
<tr><td>Count the number of different values in a range</td><td><code>PersistentDistinctCount&lt;int&gt; y(a)</code><br><code>y.countDistinct(l, r)</code></td><td class=mid><a href="#persistentdistinctcount">PersistentDistinctCount</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/018-persistentsegmenttree.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### PersistentSegmentTree: Construction

```cpp
// Include one more header. It holds `Sum`, `RangeAddRangeMin`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Build a tree from a list, which becomes version 0. `RangeAddRangeMin` can add a number to
// each element of a range, and find the smallest element of a range.
vector<lng> a = {5, 3, 8, 4};
PersistentSegmentTree<RangeAddRangeMin<lng>> t(a);

// Build a tree with a billion zeros. This takes almost no time and almost no memory.
PersistentSegmentTree<Sum<lng>> z(1000000000, 0);

// Build a tree with 5 neutral values, which are zeros here. Make room for 1000 tree nodes.
PersistentSegmentTree<Sum<lng>> s(5);
s.reserve(1000);
```

```cpp
// Make a new version from version 0, with 7 at position 2.
// The result is the number of the new version.
s.set(0, 2, 7);      // = 1

// Count the number of versions.
s.versionCount();    // = 2

// Forget all versions, and start again with 5 zeros in version 0.
s.reset();
s.versionCount();    // = 1
```

#### PersistentSegmentTree: Access

```cpp
// Read the element at position 1 of version 0.
t.get(0, 1);         // = 3

// Find the smallest element of version 0.
t.allProd(0);        // = 3

// Read the whole list of version 0.
t.toVector(0);       // = {5, 3, 8, 4}

// Count the number of versions.
t.versionCount();    // = 1

// Count the number of tree nodes that all versions need together.
t.nodeCount();       // = 7
```

#### PersistentSegmentTree: Mutation

```cpp
// Make a new version from version 0, with 9 at position 1.
// The result is the number of the new version.
int b = t.set(0, 1, 9);                // = 1
t.toVector(b);                         // = {5, 9, 8, 4}

// Make a new version from version 1. Add 10 to each element of the range [1, 4).
int c = t.apply(b, 1, 4, 10);          // = 2
t.toVector(c);                         // = {5, 19, 18, 14}

// Make a new version from version 0, but take the range [2, 4) from version 2.
int d = t.copyRange(0, c, 2, 4);       // = 3
t.toVector(d);                         // = {5, 3, 18, 14}

// Do the same, but add 1 to each element that comes from version 2.
int e = t.copyRange(0, c, 2, 4, 1);    // = 4
t.toVector(e);                         // = {5, 3, 19, 15}
```

```cpp
// Cut version 0 before position 2. This makes two versions. The first keeps the range [0, 2),
// and the second keeps the range [2, 4). All other positions hold the neutral value.
pair<int, int> parts = t.split(0, 2);              // = (5, 6)
t.prod(parts.first, 0, 2);                         // = 3
t.prod(parts.second, 2, 4);                        // = 4

// Make one version from both parts. At each position, it combines the two elements.
// One of them is always the neutral value, so this gives the list of version 0 again.
int whole = t.merge(parts.first, parts.second);    // = 7
t.toVector(whole);                                 // = {5, 3, 8, 4}
```

#### PersistentSegmentTree: Queries

```cpp
// Build a tree that finds sums, from the list 5, 3, 8, 4.
PersistentSegmentTree<Sum<lng>> q(a);

// Make a new version from version 0, with 10 at position 1. Its list is 5, 10, 8, 4.
int f = q.set(0, 1, 10);    // = 1

// Find the sum of the range [0, 3) in version 0, and then in version 1.
q.prod(0, 0, 3);            // = 16
q.prod(f, 0, 3);            // = 23

// Write a condition that accepts a range if its sum is at most 20.
auto small = [](lng x) { return x <= 20; };

// In version 1, start at position 0, and extend the range to the right as long as its sum
// is at most 20. The longest such range is [0, 2), so the result is its end, 2.
q.maxRight(f, 0, small);    // = 2

// Now let the range end with the last element, and extend it to the left as long as its sum
// is at most 20. The longest such range is [2, 4), so the result is its start, 2.
q.minLeft(f, 4, small);     // = 2
```

#### PersistentDualSegmentTree

```cpp
// Build a tree with 5 positions that have no changes yet. `MonoidAction` turns the operation `Sum`
// into changes, so a change is a number to add here.
PersistentDualSegmentTree<MonoidAction<Sum<lng>>> u(5);

// Make room for 1000 tree nodes.
u.reserve(1000);

// Make version 1 from version 0. Add 3 in the range [1, 4).
int g = u.apply(0, 1, 4, 3);    // = 1

// Make version 2 from version 1. Add 2 in the range [0, 5).
int h = u.apply(g, 0, 5, 2);    // = 2

// Read how much was added at position 2 up to version 2.
u.get(h, 2);                    // = 5

// Read how much was added at every position, up to version 1 and up to version 2.
u.toVector(g);                  // = {0, 3, 3, 3, 0}
u.toVector(h);                  // = {2, 5, 5, 5, 2}
```

```cpp
// Count the number of versions.
u.versionCount();    // = 3

// Count the number of tree nodes that all versions need together.
u.nodeCount();       // = 8

// Forget all versions, and start again with version 0 without changes.
u.reset();
u.toVector(0);       // = {0, 0, 0, 0, 0}
```

#### PersistentValueTree

```cpp
// Build a tree for the list 4, 1, 3, 1, 5. Sorted, its values are 1, 1, 3, 4, 5.
vector<int> v = {4, 1, 3, 1, 5};
PersistentValueTree<int> w(v);

// Find the third smallest value of the range [0, 5). Here, `k` counts from 0, so it is 2.
w.rangeKth(0, 5, 2);         // = 3

// Find the second greatest value of the range [0, 5).
w.kthMax(0, 5, 1);           // = 4

// In the range [0, 5), count the number of elements that are less than 4.
w.countLess(0, 5, 4);        // = 3

// Count the number of elements that are equal to 1.
w.countEqual(0, 5, 1);       // = 2

// Count the number of elements that are at least 3 and less than 5.
w.countRange(0, 5, 3, 5);    // = 2
```

```cpp
// The first three elements are 4, 1, 3. Find the greatest of them that is at most 2.
// The result says whether there is one, and `best` receives it.
int best = 0;
w.maxLeq(0, 3, 2, best);    // = true
best;                       // = 1

// Find the smallest of them that is at least 6. There is none, so `best` does not change.
w.minGeq(0, 3, 6, best);    // = false
best;                       // = 1
```

```cpp
// Build a tree for the same list, and give each element a weight.
vector<lng> weight = {10, 20, 30, 40, 50};
PersistentValueTree<int> x(v, weight);

// Find the 2 smallest elements of the range [0, 5), which are the two ones.
// Add up their weights, which are 20 and 40.
x.kthSum(0, 5, 2);     // = 60

// Find all elements of the range [0, 5) that are less than 4, which are 1, 3, and 1.
// Add up their weights, which are 20, 30, and 40.
x.sumLess(0, 5, 4);    // = 90
```

#### PersistentDistinctCount

```cpp
// Build a counter for the list 7, 2, 7, 5, 2.
vector<int> colours = {7, 2, 7, 5, 2};
PersistentDistinctCount<int> y(colours);

// Count the number of different values in the whole list. They are 2, 5, and 7.
y.countDistinct(0, 5);    // = 3

// Count the number of different values in the range [0, 3). They are 2 and 7.
y.countDistinct(0, 3);    // = 2
```

### Good to Know

The most important points come first.

- **Neutral values:** every position of `PersistentSegmentTree<A> t(n)` starts with the neutral value, and most changes do nothing to it. So adding 5 to such a list has no effect. Give each position an element with `set` first, or start from a list.
- **Sums:** with `RangeAddRangeSum<lng>`, store `RangeAddRangeSum<lng>::leaf(x)` for the element `x`, and read the field `sum` of a result. If both versions of a `merge` hold an element at a position, this position then counts as two elements. A later change that adds 5 there raises the sum by 10.
- **Valid positions:** a position must be inside the list of length `n`, and a range needs `0 <= l <= r <= n`. The version must exist. Otherwise the program stops at an `assert`.
- **Weights:** `kthSum` and `sumLess` need a tree with weights. Otherwise the program stops at an `assert`. If the weights do not have the type `lng`, write their type second, as in `PersistentValueTree<int, double>`.
- **Empty range:** its result is the neutral value. The condition for `maxRight` and `minLeft` must accept it.
- **Memory:** in a list of 200000 elements, one call of `set` adds up to 19 tree nodes, or up to 37 after calls of `apply`. One call of `apply` can add about 70. If memory is tight, add up the nodes of all calls, and pass the sum to `reserve` first.
- **Less memory:** if the order of the changes does not matter, such as for adding, write `PersistentSegmentTree<A, true>`. Then `apply` adds fewer nodes.
- **Printing:** `cout << t` writes the elements of the newest version, and `cout << u` its changes. A `PersistentValueTree` writes its list. A `PersistentDistinctCount` writes the position of the previous equal element for each element, or -1.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`A`:** the operation, such as `Sum<lng>`, or the operation with changes, such as `RangeAddRangeMin<lng>`
- **`F`:** the type of a change, such as `lng`
- **`S`:** the type of the elements, such as `lng`
- **`T`:** the type of the elements of a `PersistentValueTree` or a `PersistentDistinctCount`
- **`W`:** the type of the weights. It is `lng` if you leave it out

**Symbols in the Last Column:**

- ***c*:** the number of places in the tree at which both versions of a `merge` have a node
- ***K*:** the sum of *c* over all calls of `merge`
- ***N*:** the number of tree nodes that `reset` deletes, or that `reserve` makes room for
- ***n*:** the length of the list
- ***q*:** the number of changes

**`PersistentSegmentTree`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="12aa4d8c" data-bound="O(1); O(q * log(n) + K)"><th rowspan="5">Construction</th><td><code>PersistentSegmentTree&lt;A&gt; t(n)</code></td><td>Version 0 holds <code>n</code> neutral values<br><span class="more">Use it for a long list in which only few positions ever get a value</span></td><td class=time>O(1)<br><span class="more">O(<i>q</i> log&nbsp;<i>n</i> + <i>K</i>)</span></td></tr>
<tr data-seen="12aa4d8c" data-bound="O(log(n)^2); O(q * log(n) + K)"><td><code>PersistentSegmentTree&lt;A&gt; t(n, x)</code></td><td>Version 0 holds <code>n</code> copies of <code>x</code></td><td class=time>O(log<sup>2</sup>&nbsp;<i>n</i>)<br><span class="more">O(<i>q</i> log&nbsp;<i>n</i> + <i>K</i>)</span></td></tr>
<tr data-seen="12aa4d8c" data-bound="O(n); O(n + q * log(n) + K)"><td><code>PersistentSegmentTree&lt;A&gt; t(a)</code></td><td>Version 0 holds the elements of the list <code>a</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i> log&nbsp;<i>n</i> + <i>K</i>)</span></td></tr>
<tr data-seen="6656222f" data-bound="O(N); O(N)"><td><code>t.reserve(nodes)</code><br><code class="more">void</code></td><td>Makes room for that many tree nodes, which saves time and memory while the tree grows</td><td class=time>O(<i>N</i>)<br><span class="more">O(<i>N</i>)</span></td></tr>
<tr data-seen="0ffd2982" data-bound="O(N); O(1)"><td><code>t.reset()</code><br><code class="more">void</code></td><td>Deletes all versions, and starts again with version 0, which holds <code>n</code> neutral values</td><td class=time>O(<i>N</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="70672b2f" data-bound="Q; O(1)"><th rowspan="5">Access</th><td><code>t.get(v, i)</code><br><code class="more">S</code></td><td>The element at position <code>i</code> of version <code>v</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5ea69007" data-bound="O(1); O(1)"><td><code>t.allProd(v)</code><br><code class="more">S</code></td><td>The result of the whole list in version <code>v</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7f2697ab"><td><code>t.toVector(v)</code><br><code class="more">vector&lt;S&gt;</code></td><td>All elements of version <code>v</code> in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="4a408481" data-bound="O(1); O(1)"><td><code>t.versionCount()</code><br><code class="more">int</code></td><td>The number of versions, with version 0 included</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4bd2711f" data-bound="O(1); O(1)"><td><code>t.nodeCount()</code><br><code class="more">int</code></td><td>The number of tree nodes that all versions need together</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e780221b" data-bound="O(log(n)); O(log(n))"><th rowspan="6">Mutation</th><td><code>t.set(v, i, x)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the element <code>x</code> at position <code>i</code><br>Returns the number of the new version</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="294d82b1" data-bound="O(log(n)); O(log(n))"><td><code>t.apply(v, l, r, f)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, and applies the change <code>f</code> to the range <code>[l, r)</code><br>Returns the number of the new version<br><span class="more">Use it only with an operation with changes, such as <code>RangeAddRangeMin&lt;lng&gt;</code></span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="caf15e20" data-bound="O(log(n)); O(log(n))"><td><code>t.copyRange(v, w, l, r)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, but takes the range <code>[l, r)</code> from version <code>w</code><br>Returns the number of the new version<br><span class="more">Use it when the elements from version <code>w</code> stay as they are</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="4e3c3f54" data-bound="O(log(n)); O(log(n))"><td><code>t.copyRange(v, w, l, r, f)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, but takes the range <code>[l, r)</code> from version <code>w</code><br>Applies the change <code>f</code> to the elements from version <code>w</code><br>Returns the number of the new version<br><span class="more">Use it when the elements from version <code>w</code> must also change</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="97fa5338" data-bound="O(log(n)); O(log(n))"><td><code>t.split(v, i)</code><br><code class="more">pair&lt;int, int&gt;</code></td><td>Makes two new versions from version <code>v</code><br>The first keeps the range <code>[0, i)</code>, and the second keeps the range <code>[i, n)</code><br>All other positions hold the neutral value<br>Returns a pair with the numbers of the two new versions</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="ea60faea" data-bound="O(c); O(c)"><td><code>t.merge(v, w)</code><br><code class="more">int</code></td><td>Makes a new version. Each element is the one of version <code>v</code> combined with the one of <code>w</code><br>Returns the number of the new version</td><td class=time>O(<i>c</i>)<br><span class="more">O(<i>c</i>)</span></td></tr>
<tr data-seen="d8eaf18d" data-bound="Q; O(log(n))"><th rowspan="3">Queries</th><td><code>t.prod(v, l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code> in version <code>v</code>, combined from left to right</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="5ec009ee" data-bound="Q; O(log(n))"><td><code>t.maxRight(v, l, pred)</code><br><code class="more">lng</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="562db2a6" data-bound="Q; O(log(n))"><td><code>t.minLeft(v, r, pred)</code><br><code class="more">lng</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
</table>

**`PersistentDualSegmentTree`, `PersistentValueTree`, and `PersistentDistinctCount`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="a0854360"><th rowspan="8">PersistentDualSegmentTree</th><td><code>PersistentDualSegmentTree&lt;A&gt; u(n)</code></td><td>Version 0 has <code>n</code> positions that have no changes yet<br><span class="more">Use it when you never need the result of a range</span></td><td class=time>O(1)<br><span class="more">O(<i>q</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="e314bb0b" data-bound="O(N); O(N)"><td><code>u.reserve(nodes)</code><br><code class="more">void</code></td><td>Makes room for that many tree nodes, which saves time and memory while the tree grows</td><td class=time>O(<i>N</i>)<br><span class="more">O(<i>N</i>)</span></td></tr>
<tr data-seen="dfad2a43" data-bound="O(N); O(1)"><td><code>u.reset()</code><br><code class="more">void</code></td><td>Deletes all versions, and starts again with version 0, which has no changes</td><td class=time>O(<i>N</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="25a3ef94" data-bound="Q; O(1)"><td><code>u.get(v, i)</code><br><code class="more">F</code></td><td>All changes of position <code>i</code> in version <code>v</code>, combined into one</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c4bf42fa"><td><code>u.toVector(v)</code><br><code class="more">vector&lt;F&gt;</code></td><td>A list with all changes of each position in version <code>v</code>, combined into one</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="9731e155" data-bound="O(1); O(1)"><td><code>u.versionCount()</code><br><code class="more">int</code></td><td>The number of versions, with version 0 included</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c73ddb19" data-bound="O(1); O(1)"><td><code>u.nodeCount()</code><br><code class="more">int</code></td><td>The number of tree nodes that all versions need together</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ea48a3df" data-bound="U; O(log(n))"><td><code>u.apply(v, l, r, f)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, and applies the change <code>f</code> to the range <code>[l, r)</code><br>Returns the number of the new version</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="1d647810"><th rowspan="11">PersistentValueTree</th><td><code>PersistentValueTree&lt;T&gt; w(a)</code></td><td>A tree for the list <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="1d647810"><td><code>PersistentValueTree&lt;T&gt; w(a, weight)</code></td><td>A tree for the list <code>a</code>, in which the element at position <code>i</code> has the weight <code>weight[i]</code><br><span class="more">Use it for <code>kthSum</code> and <code>sumLess</code></span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="946babf2" data-bound="Q; O(1)"><td><code>w.countLess(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c5d0fee8" data-bound="Q; O(1)"><td><code>w.countEqual(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are equal to <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="777107bb" data-bound="Q; O(1)"><td><code>w.countRange(l, r, lo, hi)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are at least <code>lo</code> and less than <code>hi</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="594c58b7" data-bound="Q; O(1)"><td><code>w.rangeKth(l, r, k)</code><br><code class="more">T</code></td><td>The <code>k</code>-th smallest value of the range <code>[l, r)</code>, where <code>k = 0</code> means the smallest<br>Equal values count separately<br><code>k</code> must be at least 0 and less than <code>r - l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c60c65d1" data-bound="Q; O(1)"><td><code>w.kthMax(l, r, k)</code><br><code class="more">T</code></td><td>The <code>k</code>-th greatest value of the range <code>[l, r)</code>, where <code>k = 0</code> means the greatest<br>Equal values count separately<br><code>k</code> must be at least 0 and less than <code>r - l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b904bf26" data-bound="Q; O(1)"><td><code>w.sumLess(l, r, x)</code><br><code class="more">W</code></td><td>The sum of the weights of all elements of the range <code>[l, r)</code> that are less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e82f4d7c" data-bound="Q; O(1)"><td><code>w.kthSum(l, r, k)</code><br><code class="more">W</code></td><td>The sum of the weights of the <code>k</code> smallest elements of the range <code>[l, r)</code><br>Of equal elements, it takes the ones further left first</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2cc15aef" data-bound="Q; O(1)"><td><code>w.minGeq(l, r, x, res)</code><br><code class="more">bool</code></td><td>Writes the smallest element of the range <code>[l, r)</code> that is at least <code>x</code> into <code>res</code><br><code>true</code> if there is one. Otherwise <code>false</code>, and <code>res</code> does not change</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0a9f834a" data-bound="Q; O(1)"><td><code>w.maxLeq(l, r, x, res)</code><br><code class="more">bool</code></td><td>Writes the greatest element of the range <code>[l, r)</code> that is at most <code>x</code> into <code>res</code><br><code>true</code> if there is one. Otherwise <code>false</code>, and <code>res</code> does not change</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c248f572"><th rowspan="2">PersistentDistinctCount</th><td><code>PersistentDistinctCount&lt;T&gt; y(a)</code></td><td>A counter for the list <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="ccf0e12b" data-bound="Q; O(1)"><td><code>y.countDistinct(l, r)</code><br><code class="more">int</code></td><td>The number of different values in the range <code>[l, r)</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `018-persistentsegmenttree_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

You pass the operation as functions. The neutral value follows the first function. In `PersistentLazySegmentTreeLite`, the change that does nothing comes last.

```cpp
// Build a tree that finds sums, from the list 5, 3, 8, 4. The neutral value is 0.
// Make a new version with 10 at position 1, and find the sum of its range [0, 3).
PersistentSegmentTreeLite tl(a, [](lng x, lng y) { return x + y; }, 0);
int k1 = tl.set(0, 1, 10);    // = 1
tl.prod(k1, 0, 3);            // = 23
```

```cpp
// Write a function that combines two elements. This one finds the smaller one.
// Its neutral value is the greatest number, and it must stay the same when you add to it.
const lng NONE = LLONG_MAX;
auto least = [](lng x, lng y) { return min(x, y); };

// Write a function that applies the change f to the element x. This one adds f.
auto add = [](lng f, lng x) { return x == NONE ? NONE : x + f; };

// Write a function that joins two changes into one. The newer change comes first.
auto both = [](lng f, lng g) { return f + g; };

// Build a tree from the list 5, 3, 8, 4. The change that does nothing adds 0.
// Make a new version with 10 added to the range [1, 4), and find the smallest element there.
PersistentLazySegmentTreeLite ll(a, least, NONE, add, both, lng(0));
int k2 = ll.apply(0, 1, 4, 10);    // = 1
ll.prod(k2, 1, 4);                 // = 13
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `PersistentDualSegmentTree`, `PersistentValueTree`, and `PersistentDistinctCount` are short enough to copy as they are.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="c5b484cb"><td><code>PersistentSegmentTreeLite tl(a, op, e)</code></td><td>Cannot change ranges, so it has no <code>apply</code><br>Always starts from a list, and has no <code>toVector</code><br>Cannot be printed with <code>cout</code></td><td class=time>81</td></tr>
<tr data-seen="53b6a75a"><td><code>PersistentLazySegmentTreeLite ll(a, op, e, mapping, composition, id)</code></td><td>Takes the type of a change from <code>id</code>, so write <code>lng(0)</code> there and not <code>0</code><br>Has no <code>split</code>, <code>merge</code>, or <code>minLeft</code>, and no <code>copyRange</code> with a change<br>Always starts from a list, and has no <code>toVector</code><br>Cannot be printed with <code>cout</code></td><td class=time>82</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`018-persistentsegmenttree.hpp`](<../018-persistentsegmenttree.hpp>). A row under Lite File counts the lines of the Lite file.
3. "In `persistentsegmenttree_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
5. Paste every piece only once, even if two functions need it.

```cpp
namespace persistentsegmenttree_detail {
    // Paste the pieces here, such as `NoAction`.
} // namespace persistentsegmenttree_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="4">This File</th><td><code>PersistentSegmentTree</code></td><td><ol><li>In <code>persistentsegmenttree_detail</code>: <code>NoAction</code> <span class="more">6</span>, <code>Action</code> <span class="more">8–10</span></li><li><code>PersistentSegmentTree</code> <span class="more">15–195</span></li></ol></td></tr>
<tr><td><code>PersistentDualSegmentTree</code></td><td><ol><li><code>PersistentDualSegmentTree</code> <span class="more">199–264</span></li></ol></td></tr>
<tr><td><code>PersistentValueTree</code></td><td><ol><li><code>PersistentValueTree</code> <span class="more">268–362</span></li></ol></td></tr>
<tr><td><code>PersistentDistinctCount</code></td><td><ol><li><code>PersistentValueTree</code> <span class="more">268–362</span></li><li><code>PersistentDistinctCount</code> <span class="more">366–387</span></li></ol></td></tr>
<tr><th rowspan="2">Lite File</th><td><code>PersistentSegmentTreeLite</code></td><td><ol><li><code>PersistentSegmentTreeLite</code> <span class="more">7–96</span></li></ol></td></tr>
<tr><td><code>PersistentLazySegmentTreeLite</code></td><td><ol><li><code>PersistentLazySegmentTreeLite</code> <span class="more">100–190</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS23. The header replaces the unchanged extractions `PerSegTree` (`OLD/algorithms.cpp:2445–2725`) and `KSPerSegTree` (`OLD/algorithms.cpp:3461–3649`; the notebook copies `OLD/Team Notebook/src/ds/persegtree.cpp` and `kspersegtree.cpp` hold the same code). Indices are zero-based and ranges `[l, r)` half-open, value ranges `[lo, hi)` too; `k`-th counts from 0. Preconditions are `assert`s checked once per operation.

- Every struct owns its node pool; copies are independent snapshots.
- Destructive meld and split are row 13's (`DynamicSegmentTree`), reclaiming the nodes of unreachable versions is Miscellaneous row 43's (`PersistentArena`), and row 35 is the k-ary persistent array.
- Position-dependent defaults on huge universes and k-th smallest on a tree path stay out of row 18 by user decision 2026-10-27, with the reasons in [00-notes.md](00-notes.md#ds23-2026-10-27); the tree-path query is Graphs row 88, package GR73.

### Versions

- Versions are dense ids from 0 (`versionCount()`); version 0 is the build, and every mutator returns the new id `versionCount() - 1`, leaving every earlier version unchanged (full persistence: any version can be branched from).
- Node 0 is the null tree, holding `e()` at every position; the empty build, the vacated side of `split` and every range never written hold `e()`, while the fill and vector builds hold their values.
- Node ids and version ids are `int`.

### Pools

- `reserve(nodes)` (a count of nodes; a negative one converts to `size_t` as `std::vector::reserve` takes it, so `-1` reserves nothing and below that `std::length_error` is thrown), `nodeCount()` (nodes made, null excluded).
- Pools hold fewer than `2^31` nodes; nothing is recycled, so a history of q updates keeps O(q * log(n)) nodes until `reset`.
- Size the pool with `reserve` when memory is tight: a vector that doubles needs up to three times its final size while it copies, and the bounds per call are under Cost below (Benchmarks has a measured shape).
- `reset()` (user decision 2026-10-27) drops every node and version and leaves the empty build: one version 0 with the null root, `n` and the pool's capacity kept for reuse; earlier version ids are invalid afterwards. It costs O(1) for trivially destructible nodes and O(nodeCount()) otherwise.

### Violated Preconditions

Under `NDEBUG` a bad version id reads `roots` out of range (undefined, as with `vector::operator[]`), and:

- The Lite forms' `get(v, i)` and the lazy form's `set(v, i, x)` end their range at `min(i, n - 1) + 1`, which equals `i + 1` on the domain and cannot overflow, so an index outside `[0, n)` (`INT64_MAX` included) gives a range outside the tree: `get` returns `e`, and `set` a version with the old values (the old root itself when `U` has `operator==`, else one retagged copy of it); the tester checks both under `NDEBUG`.
- A negative size is clamped to 0, so every node range is nonempty and halves per level, and an out-of-range index or range only steers the recursion: `point` and `meld` stop at length `<= 1`, `act`, `copy`, `fold` and the descents stop at covered or disjoint nodes, which every length-1 node is. No call runs past depth `ceil(log2(n)) + 1`.
- The value trees build from vector sizes and walk at most `ceil(log2(n))` levels, but read out of range on a bad index (`roots[r]` for `r > n`), on `rangeKth`, `kthMax`, `maxLeq` or `minGeq` of an empty range (`vals`), and on a short weight vector (`w[i]`).

### PersistentSegmentTree

- **Input:** `PersistentSegmentTree<A, COMMUTATIVE = false>`.
  - `A` is a monoid (`S`, `op`, `e`) or an acted monoid (adds `F`, `mapping`, `composition` new after old, `id`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract), kept as `m` and passed last; the acted laws include `mapping(f, e()) == e()`.
  - A plain monoid gets an empty tag type (`persistentsegmenttree_detail::NoAction`), so its nodes carry no tag and every tag step compiles away, and `apply` is `static_assert`ed away.
  - Positions are `lng` in `[0, n)` for any `n >= 0` up to `INT64_MAX` (user decision 2026-10-27, as the legacy tree took `lng` sizes); every node splits `[a, b)` at `std::midpoint(a, b)`, which cannot overflow, so the depth is `ceil(log2(n)) <= 63`.
  - `COMMUTATIVE = true` makes `apply` keep tags on the partly covered nodes instead of pushing them down (tag permanence). It needs `mapping(composition(f, g), x) == mapping(composition(g, f), x)` for all actions; the other mutators push as usual, so they stay correct in this mode.
- **Methods:**
  - Builds: `PersistentSegmentTree(n)` is all `e()` with a null root, O(1). `PersistentSegmentTree(n, x)` holds `x` everywhere: subtrees of equal length are equal, so one node per distinct length (at most two per level) gives O(log(n)) nodes, also for `n = INT64_MAX`; a linear memo scan makes the time O(log(n)^2). `PersistentSegmentTree(v)` builds `2 * |v| - 1` nodes in O(|v|).
  - `get(v, i)`, `allProd(v)`, `prod(v, l, r)` (`e()` for an empty range), `toVector(v)` (O(n)), `maxRight(v, l, pred)` (largest `r` in `[l, n]` with `pred(prod(v, l, r))`), `minLeft(v, r, pred)` (smallest `l` in `[0, r]`): predicates are deterministic, true on `e()` (asserted) and monotone.
  - `set(v, i, x)`; `apply(v, l, r, f)` (needs an acted monoid); these and `copyRange(v, w, l, r, f)` take `x` and `f` by value, since a node they make can move the pool before the walk reads them, so an argument read from the pool itself (`t.t[k].x`) stays valid.
  - `copyRange(v, w, l, r)`: version `v` outside `[l, r)` and version `w` inside (`v == w` allowed); `copyRange(v, w, l, r, f)` applies `f` to the copied values, after every older action (one pass, no intermediate version; `copyRange(v, w, l, r)` is this with `id()`).
  - `split(v, i)`: two new versions, `{positions < i kept, the rest e()}` then `{positions >= i kept, the rest e()}`.
  - `merge(v, w)`: position `i` holds `op(a_v[i], a_w[i])` (`v == w` allowed), so fields that count positions add up too: merging two `RangeAddRangeSum` versions gives `len = 2` where both hold a leaf, and a later `apply` adds twice there.
  - An empty range gives a new id sharing the old root.
- **Valid Until:** Values are returned by value: a later mutation may reallocate the pool.
- **Cost:**
  - Per call, `set` and each half of `split` make at most 2 nodes per level (path node plus one retagged sibling). `apply` and `copyRange` make at most 4 per level (2 partial path nodes, each with at most one covered and one disjoint retagged child), and `apply` in `COMMUTATIVE` mode at most 2 partial and 2 covered nodes per level. Without `operator==` on `F` the retagged siblings are copied even under `id()`.
  - `merge` makes one node per tree position where both versions have a node, plus retagged frontier copies; it counts positions, not distinct nodes, so merging two fill-built versions visits every position although each holds O(log(n)) nodes.
- **Algorithm:**
  - Nodes are immutable after creation, which gives persistence. A node `k` over `[a, b)` stores `x_k`, the product of its positions with every tag at or below `k` applied, and a tag `f_k` pending for its children: `x_k = mapping(f_k, op(x_l, x_r))` for internal nodes, with `x_0 = e()`. A position's value is the leaf value under the composition of its strict ancestors' tags, the root's outermost.
  - `tagged(k, g)` makes the copy `{mapping(g, x_k), composition(g, f_k)}`, which satisfies the invariant by the composition law, and returns `k` itself when `g == id()` (only when `F` has `operator==`) or when `k` is null (by `mapping(g, e()) == e()`).
  - `set`, `apply`, `copyRange` and `merge` rebuild the visited path with tag `id()`, passing the composed tags of the old path down as `g`. Each subtree they leave untouched is reattached as `tagged(subtree, g)`, so it keeps its values, and a covered subtree of `apply` becomes `tagged(k, composition(f, g))`, which applies `f` after everything older; a covered subtree `j` of `copyRange` with an action becomes `tagged(j, composition(f, h))`, `h` the composed tags of `w`'s path, so `f` lands after `w`'s own actions.
  - In `COMMUTATIVE` mode `apply` keeps `f_k` on its new path nodes and passes `id()`, so `f` lands below older tags, which is correct exactly when actions commute.
  - `node(f, 0, 0)` returns the null node, so a range of `e()` positions is null, a split half without values is null, and `merge` stops at the first null side; it does work only on nodes present in both versions.
  - Queries never write: `fold` applies a partial node's own tag to the product of its children's partial results (the homomorphism law), and `get` and the descents compose the tags of the path.
  - The helpers `map`, `comp`, `id`, `make`, `node`, `tagged`, `commit`, `point`, `act`, `copy`, `meld`, `fold`, `descendRight` and `descendLeft` are protected.

### PersistentDualSegmentTree

- **Input:** `PersistentDualSegmentTree<A, COMMUTATIVE = false>`. Uses `F`, `composition` and `id` of the stored `m` (`MonoidAction<M>` turns a monoid into such an action).
- **Methods:**
  - `apply(v, l, r, f)` composes `f` after every action on `[l, r)` of version `v` and returns the new version; `get(v, i)` is the composition along the root-to-leaf path, ancestors newer (identity initially).
  - `toVector(v)` (user decision 2026-10-27) gives the composed action of every position in O(n): a DFS composes the path tags and fills each null or leaf range.
  - Positions, `reserve`, `reset`, `nodeCount`, `versionCount` and the `NDEBUG` bounds as above. Node 0 is the all-identity tree.
- **Algorithm:** Without `COMMUTATIVE`, `apply` pushes the tags of the path into retagged copies of the siblings so that ancestors stay newer than descendants; with it, tags stay in place and the actions must commute. The helpers `make`, `tagged` and `act` are protected.

### PersistentValueTree

- **Input:** `PersistentValueTree<T, W = lng>`. `T` needs only `operator<` (a strict weak order); `W` is an additive group with `W()` as zero, and every partial sum must be representable.
  - Construction `PersistentValueTree(a)` or `PersistentValueTree(a, w)` with `w.size() == a.size()` and `n * (ceil(log2(n)) + 1) < 2^31`, since node ids are `int` (about `n <= 7.7 * 10^7`, far beyond contest memory).
- **Methods:**
  - `countLess(l, r, x)`, `countEqual(l, r, x)`, `countRange(l, r, lo, hi)` (values below `x`, equal to `x`, in `[lo, hi)`; 0 when `!(lo < hi)`): rank bounds by binary search over the sorted values, then one count descent per bound. `countLess` (user decision 2026-10-27) needs no least value of `T`, which `countRange` would. O(log(n)).
  - `rangeKth(l, r, k)`, `kthMax(l, r, k)` (assert `0 <= k < r - l`): the `k`-th smallest or largest value; `kthMax` (user decision 2026-10-27) is `rangeKth` at `r - l - 1 - k`. O(log(n)).
  - `kthSum(l, r, k)` (asserts `0 <= k <= r - l` and a weighted build or `n == 0`): sum of the weights of the `k` smallest values, ties by increasing position, the same order as row 17. With `w = a` it sums values. `sumLess(l, r, x)` (user decision 2026-10-27) is `kthSum` at `countLess(l, r, x)`: the weights of the values below `x`. O(log(n)).
  - `maxLeq(l, r, x, res)`, `minGeq(l, r, x, res)`: the largest value `<= x` or smallest `>= x`; they return `false` and leave `res` untouched when none exists. Among equivalent but distinguishable values, `maxLeq` returns the last and `minGeq` the first in `(value, index)` order. No `x ± 1` arithmetic, so the extremes of `T` are ordinary inputs. O(log(n)).
- **No Answer:** `maxLeq` and `minGeq` return `false` and leave `res` untouched when none exists.
- **Cost:** Build O(n * log(n)); memory at most `n * (ceil(log2(n)) + 1) + 1` nodes of three `int`s, plus one `W` per node when weighted.
- **Algorithm:** Positions are stably sorted by value, leaf `p` is the `p`-th position in `(value, index)` order, and version `i` (`roots[i]`) holds the leaves of `a[0, i)`, each with count 1 and its weight. A query on `a[l, r)` walks versions `r` and `l` together and subtracts. The helpers `insert`, `lowerRank`, `upperRank`, `below` and `leaf` are protected.

### PersistentDistinctCount

- **Input:** `PersistentDistinctCount<T>`. `T` needs `operator<` whose equivalence is equality. The value tree's bound `n * (ceil(log2(n)) + 1) < 2^31` applies.
- **Cost:** Online, O(log(n)) per query, O(n * log(n)) build and memory.
- **Algorithm:** `previous(a)` gives each position the previous position with an equal value, or -1, by a stable sort. The struct keeps a `PersistentValueTree<int, int>` over that array. `countDistinct(l, r)` counts the positions `j` in `[l, r)` with `previous(a)[j] < l`. `previous` is protected.
- **Why It Works:** Each distinct value of `a[l, r)` has exactly one such position, its first occurrence, so the count is the number of distinct values.

### Lite Forms

`018-persistentsegmenttree_lite.hpp` is the Lite form (`00-Guidelines/03-cpp.md`, Lite Forms) of `PersistentSegmentTree`, in two forms.

- `PersistentSegmentTreeLite<T, F>`, over a plain monoid: the same pool of immutable nodes with node 0 as the null tree holding `e` at every position, the same `std::midpoint` splits over `lng` positions in `[0, n)` for any `n` up to `INT64_MAX`, the same dense version ids from 0 and the same results and bounds on the shared domain.
  - Under the folder's input convention ([00-notes.md](00-notes.md#lite-forms)) it is `PersistentSegmentTreeLite<T, F>`, an associative `op` of type `F` and its two-sided identity `e` passed after the data.
  - `PersistentSegmentTreeLite(n, op, e)` is the empty build (all `e`, null root, O(1); `T` deduced from `e`, so `PersistentSegmentTreeLite t(n, f, lng(0))` names it) and `PersistentSegmentTreeLite(v, op, e)` builds `2 * |v| - 1` nodes in O(|v|) from a `vector<T>` (`T` deduced from `v` alone). `F` defaults to the function pointer `T (*)(T, T)`, so `PersistentSegmentTreeLite<lng> t(n, [](lng x, lng y) { return x + y; }, 0)` takes a captureless lambda without naming its type.
  - Kept, in the row's order, each with the contract of the full type: the empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `copyRange(v, w, l, r)`, `split`, `merge`, `prod`, `maxRight`, `minLeft`, and the `debugView` hook with the full type's text (every version `v` as `out.node(0, v, values)`), which reads the values through `get` in O(versionCount() * n * log(n)), printing only.
  - Every bounds assertion of the full type on these operations stays (version ids, positions, ranges, a negative size), and so does the `pred(e)` check of the searches. `get(v, i)` is `prod(v, i, i + 1)` on its domain, written `min(i, n - 1) + 1` so that no index overflows (Violated Preconditions), O(log(n)) like the full type's path walk; `maxRight` and `minLeft` share one walk `descend`, which takes the direction as a flag and returns `-1` when the predicate holds on the whole range.
  - Under `NDEBUG` a negative size is clamped to 0 and every walk stops at length `<= 1` or at a covered or disjoint node, as in the full type (Violated Preconditions).
  - Left out: the acted monoid with `apply`, since tags (`mapping`, `composition`, `id`, `tagged` and a tag argument on every walk) take the form past the 88-line limit, so the second form `PersistentLazySegmentTreeLite` below holds it; `copyRange` with an action, which neither form has;
    - The `COMMUTATIVE` mode, which only saves nodes; the fill build `(n, x)`, since contests build from an array or start empty; `toVector`, since a version's values come from `get` in O(n * log(n)) and contest code reads versions through `prod` and `get`; `<<`, since the hook prints the same values (`03-cpp.md`, Lite Forms); and the monoid object `A` (an `op` and `e` stored as fields instead).
- `PersistentLazySegmentTreeLite<T, U, F, Map, Comp>` (user decision 2026-12-21: an in-contest persistent lazy segment tree is needed), the form of `PersistentSegmentTree` over an acted monoid without `COMMUTATIVE`: the same pool of immutable nodes with node 0 as the null tree holding `e` at every position, the same `std::midpoint` splits over `lng` positions in `[0, n)` for any `n` up to `INT64_MAX`, the same dense version ids, and:
  - The same representation (a node holds its product with its own tag applied and the tag pending for its children; a walk passes the composed tags of its path down and reattaches each subtree it leaves untouched retagged, so nodes stay immutable) and the same results, bounds and nodes per call on the shared domain.
  - Under the folder's input convention ([00-notes.md](00-notes.md#lite-forms)) the acted monoid comes as callables after the data, in the order of the full type's monoid: `PersistentLazySegmentTreeLite(n, op, e, mapping, composition, id)` is the empty build and `PersistentLazySegmentTreeLite(v, op, e, mapping, composition, id)` builds `2 * |v| - 1` nodes from a `vector<T>`, where `T` is the value type, `U` the action type, `mapping(f, x)` applies `f`, `composition(f, g)` is `f` after `g` and `id` is the identity action, with the full type's laws, `mapping(f, e) == e` included.
  - Each constructor parameter carries the name of the field it initializes (user decision 2026-12-21), in both forms: `e` is the monoid identity and `id` the action identity. `F`, `Map` and `Comp` (the types of `op`, `mapping` and `composition`, `F` as in the folder's other Lite forms, though the full type's `F` is its action type, which is `U` here: user decision 2026-12-21) default to the function pointers `T (*)(T, T)`, `T (*)(U, T)` and `U (*)(U, U)`, so `PersistentLazySegmentTreeLite<lng, lng> t(n, op, INF, mapping, composition, 0)` takes captureless lambdas without naming their types.
  - Without the explicit arguments `U` is deduced from `id`: a literal `0` makes it `int` and narrows every `lng` action, so pass `lng(0)` or name `<T, U>`.
  - Kept, in the row's order, each with the contract of the full type: the empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `apply`, `copyRange(v, w, l, r)`, `prod`, `maxRight`, and the `debugView` hook with the full type's text, which reads the values through `get` in O(versionCount() * n * log(n)), printing only.
  - `set` and `apply` take `x` and `f` by value, as the full type does, and share one walk `walk`, which reattaches the disjoint subtrees retagged and hands each maximal covered node with the tags above it to a callable: a new leaf for `set`, the node retagged with `composition(f, g)` for `apply`. `tagged` returns the node itself for a null node and, when `U` has `operator==`, for `f == id`, as the full type does.
  - Every bounds assertion of the full type on these operations stays (version ids, positions, ranges, a negative size), and so does the `pred(e)` check of `maxRight`; an empty `apply` or `copyRange` returns a new id sharing the old root. Under `NDEBUG` a negative size is clamped to 0 and every walk stops at a covered or disjoint node, which every length-1 node is, as in the full type (Violated Preconditions).
  - Left out, for the 88-line limit: `minLeft`, the search least used on a persistent tree with range updates (the Library Checker problem `persistent_range_affine_range_sum` needs `apply`, `copyRange` and `prod`); `copyRange` with an action, `split` and `merge`, which contests rarely combine with range updates; the `COMMUTATIVE` mode, which only saves nodes; the fill build and `toVector`, as in the plain form; and `<<`, since the hook prints the same values (`03-cpp.md`, Lite Forms).

### Printing

- `PersistentSegmentTree`: `os << t` writes the values of the newest version, `toVector(versionCount() - 1)`, separated by single spaces (nothing for `n = 0`), in O(n) time and space, so it needs `n` within memory and `S` printable. The `debugView` hook records every version `v` as `out.node(0, v, toVector(v))`, in O(versionCount() * n).
- `PersistentDualSegmentTree`: `os << t` writes the composed actions of the newest version separated by single spaces and the `debugView` hook records `toVector(v)` for every version `v` as `out.node(0, v, ...)`, with the costs above.
- `PersistentValueTree`: `os << t` writes `a` in index order (`a[i]` is `rangeKth(i, i + 1, 0)`) separated by single spaces, in O(n * log(n)) time and O(1) space. The `debugView` hook records the values of `a` as one sequence, or for a weighted build with `n > 0` the lines `a:` and `w:` (`w[i]` is `kthSum(i, i + 1, 1)`); an empty build records the unweighted form.
- `PersistentDistinctCount`: The values of `a` are not kept, so `os << c` writes `previous(a)` separated by single spaces, and the `debugView` hook records it as the value tree's does; both cost O(n * log(n)).

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `PersistentSegmentTree::PersistentSegmentTree`: the size constructor makes the empty tree, whose root is the null node 0.
  - Guard, `n(max(N, lng(0))), t{{m.e(), id(), 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.
- `PersistentDualSegmentTree::PersistentDualSegmentTree`: the same for the dual tree.
  - Guard, `n(max(N, lng(0))), t{{m.id(), 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.
- `PersistentSegmentTreeLite::PersistentSegmentTreeLite`: the same in the Lite form.
  - Guard, `n(max(N, lng(0))), t{{e, 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.
- `PersistentLazySegmentTreeLite::PersistentLazySegmentTreeLite`: the same in the lazy Lite form.
  - Guard, `n(max(N, lng(0))), t{{e, id, 0, 0}}`: with `NDEBUG` a negative size is clamped to 0 (Violated Preconditions), so every node range stays nonempty and halves per level; with assertions on, `assert(N >= 0)` stops first and `max` changes nothing.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `PerSegTree<Mon>` with `idS/idF/defR/init/ope/map/cmp` | `PersistentSegmentTree<A>` with `e/id/op/mapping/composition`; a uniform `defR` becomes the fill build `(n, x)`, a position-dependent one a vector build (left out on huge universes, see Limits) |
| `PerSegTree(N)`, `PerSegTree(span)`, fixed `reserve(10'000'000)` | `PersistentSegmentTree(n, x)` or `(n)`, `PersistentSegmentTree(vector)`, `reserve(nodes)` |
| `update(ver, l, r, f)` (closed range; out-of-range ranges silently copied the version) | `apply(v, l, r + 1, f)` (asserted) |
| `modify(ver1, ver2, l, r)` | `copyRange(ver1, ver2, l, r + 1)` |
| `query(ver, l, r)`, `queryAll(ver)` | `prod(v, l, r + 1)`, `allProd(v)` |
| `maxR(ver, l, g)`, `minL(ver, r, g)` | `maxRight(v, l, g) - 1`, `minLeft(v, r + 1, g)` |
| `KSPerSegTree(a)` | `PersistentValueTree<lng>(a, a)` (weights equal to values for `kthSum`) |
| `cntEql(l, r, x)`, `cntRan(l, r, x1, x2)` | `countEqual(l, r + 1, x)`, `countRange(l, r + 1, x1, x2 + 1)` |
| `kthMin(l, r, k)` (1-based), `kthSum(l, r, k)` | `rangeKth(l, r + 1, k - 1)`, `kthSum(l, r + 1, k)` |
| `maxLeq`, `minGeq` returning `-INF64` / `INF64` | `maxLeq(l, r + 1, x, res)`, `minGeq(l, r + 1, x, res)` returning `false` |

Catalog forms of the same operations (aliases): maspypy `multiply`, ei1333 `apply(t, k, x)` and Nyaan `add` are `set(v, i, op(get(v, i), x))`; suisen `apply_all` is `apply(v, 0, n, f)`; maspypy `copy_interval` (with its action) and tko919 `copy` are `copyRange`; suisen `clear_pool` and maspypy `reset` are `reset`; suisen and tko919 `dump` are `toVector`; Nyaan `update(t, k, x)` is `set`.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.cpp`, entry `018-persistentsegmenttree_tester.py` (driver `_00_contest_runner.py`; optimized, checked and ASan/UBSan builds; 117 assertion probes).

- Quick: segment-tree sizes {0, 1, 2, 3, 5, 8, 13} with 30 steps, n = 200 with 15 steps per build, the huge universes `INT_MAX` and `INT64_MAX` with 25 steps; dual sizes {0, 1, 2, 3, 5, 8, 13} and the four huge universes with 40 steps.
- Full: 22 sizes up to 100 with 100 steps, n = 1000 with 60 steps per build, the four huge universes with 120 steps, 21 dual sizes {0–13, 16, 17, 31, 33, 64, 100, 1000} with 200 steps, value tree n = 4000, distinct count n = 5000.
- Stress: the full sizes plus 6 random sizes up to 200 with 200 steps, n = 1500 with 100 steps per build, 600 huge-universe steps, the 21 dual sizes plus 8 random sizes in [1, 2000] and the four huge universes with 500 steps, value tree n = 20000, distinct count n = 10000.

| Operation | Test | Oracle |
|---|---|---|
| `PersistentSegmentTree` builds (empty, fill, vector), `reserve`, `nodeCount`, `versionCount` | `history` initial checks, `nullNodes` | `VecOracle` (a full array copy per version); the empty build makes 0 nodes, the fill build at most `2 * bit_width(n) + 2`, the vector build `2n - 1`; `reserve` leaves `nodeCount` unchanged |
| `get`, `allProd`, `toVector`, `prod`, `maxRight`, `minLeft` | `history` verification (every `(l, r)` for `n <= 12`) | `VecOracle` linear folds and linear predicate scans; `PieceOracle` (a map of pieces with power by squaring and binary search, itself checked against `VecOracle` on small `n`) for `n = 2^31 - 1`, `2^30 + 1`, `2^62 + 3` and `INT64_MAX`, with about a quarter of the positions within 3 of `n` and search thresholds reaching the far end; empty builds of every monoid and fill builds of `PairMonoid`, `RangeAddRangeMin` and `AffineNoEq` at every huge `n` (sum fills only up to `INT_MAX`, where the sums stay representable) |
| `set`, `apply`, `copyRange` (both forms; a third of the copies pass a random action, `v == w` about a sixth of the time), `split`, `merge` (`v == w` included) | `history` steps from random versions | Same oracles (`cur[i] = mapping(f, a_w[i])` for a copy with an action); each step checks the returned id, `versionCount` and a bound on new nodes: `2h`, `4h`, `8h` for depth `h`, and for `merge` `3 * min(P(v), P(w)) + 1`, where a DFS counts `P(v)`, the tree positions holding a node of version `v`. Every new version is checked in full, one random older version per step, and every version at the end |
| `reset` | `history`, `dualHistory`: after the first random history | `nodeCount() == 0`, `versionCount() == 1`, capacity not smaller, every position `e()` (or `id()`); a second history at half the steps against a fresh oracle |
| Plain monoids, noncommutative actions, `F` with and without `operator==`, runtime monoid state, `COMMUTATIVE` | `history` over `Sum<lng>` (both modes), `PairMonoid<AffineComposite<mint>, Sum<lng>>`, `RangeAffineRangeSum<mint>`, a test-defined `AffineNoEq` whose `F` has no `operator==` (`static_assert`ed, beside one asserting that `RangeAffineRangeSum<mint>::F` has it), a stateful `HashAffine` (runtime modulus and base, noncommutative `op` and `composition`, identity actions included, compared as literal sequences), `RangeAddRangeSum<lng>` and `RangeAddRangeMin<lng>` in both modes, and `RangeAssignRangeSum<lng>` (a noncommutative action under a predicate on the sum, so the searches see the order of tags) | As above |
| Null node and `mapping(f, e()) == e()` | `nullNodes` (n = 1, 5, 64, `INT_MAX`, `INT64_MAX`), on the full type and, with `LITE = 2` (not `COMMUTATIVE`; also `RangeAddRangeMin<lng>`), on `PersistentLazySegmentTreeLite` | `apply` over never-set positions keeps `nodeCount() == 0` and `get`/`prod`/`allProd` at `e()` |
| `PersistentDualSegmentTree` `get`, `toVector`, `apply`, `reset`, `reserve`, `nodeCount`, `versionCount` | `dualHistory`: affine `mint`, `AffineNoEq`, `HashAffine`, addition in both modes, `MonoidAction<Monoid<lambda>>` | Composed action per position (dense, or a map oracle up to `n = INT64_MAX`); `toVector` on every new and every final version for `n <= 64` |
| `PersistentValueTree` `countLess`, `countEqual`, `countRange`, `rangeKth`, `kthMax`, `sumLess`, `kthSum`, `maxLeq`, `minGeq` | `valueTree` (every `(l, r)` and `k` for `n <= 24`): `lng` with its numeric extremes, `string`, `pair<int, int>` with `W = int`, a key-only order exposing tie order, unweighted builds, `n = 0` | Linear counts and sums over `a[i] < x`, a sort with an explicit `(value, index)` tie-break and its reverse; `res` untouched on `false` |
| `PersistentDistinctCount` `countDistinct` | `distinctCount` (all-equal, all-distinct, random, `string`) | `std::set` |
| `<<`, `debugView` of all four structs | `printing` | Literal text: the empty tree, a fill build with a range add and an `INT64_MAX` set (newest version and all three versions), a dual tree with two applies and an empty one (`<<` and hook), unweighted, weighted, empty (`<<` and hook) and `string` value trees, a distinct count with repeats and an empty one (`<<` and hook) |
| `PersistentSegmentTreeLite`: empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `copyRange`, `split`, `merge`, `prod`, `maxRight`, `minLeft`, `debugView` | `lite` | The same `history` as the full type, instantiated with `LITE = true` (the Lite form built from each spec's monoid `op` and `e`, no actions, no fill build, `get` at every position in place of `toVector`): `Sum<lng>`, `PairMonoid<AffineComposite<mint>, Sum<lng>>`, the stateful noncommutative `HashAffine` and `RangeAddRangeMin<lng>` (identity `INT64_MAX`) over the full type's small and medium sizes against `VecOracle`, and `Sum<lng>`, `PairMonoid` and `RangeAddRangeMin<lng>` at `n = 2^31 - 1` and `INT64_MAX` against `PieceOracle`, with the same returned ids, node bounds, `reserve` and `reset` checks; `debugView` text of an empty tree, of three `Min` versions holding the identity (equal to the full type's text for the same contents) and of a sparse sum tree; 30 `lite-*` probes: a negative size, version ids in `get`, `allProd`, `set`, `copyRange`, `split`, `merge`, `prod` and both searches, positions and reversed or out-of-range ranges (also at `n = INT64_MAX`), predicates false on `e` |
| `PersistentLazySegmentTreeLite`: empty and vector builds, `reserve`, `reset`, `nodeCount`, `versionCount`, `get`, `allProd`, `set`, `apply`, `copyRange`, `prod`, `maxRight`, `debugView` | `lite` | The same `history` instantiated with `LITE = 2` (the form built from each spec's `op`, `e`, `mapping`, `composition` and `id`; `copyRange` without an action, no split, merge or `minLeft`): the noncommutative `RangeAffineRangeSum<mint>` (`F` with `operator==`), `AffineNoEq` (`F` without it), the stateful noncommutative `HashAffine`, `RangeAddRangeSum<lng>`, `RangeAddRangeMin<lng>` and `RangeAssignRangeSum<lng>` over the full type's small and medium sizes against `VecOracle`, and all but `HashAffine` and `RangeAssignRangeSum<lng>` at `n = 2^31 - 1` and `INT64_MAX` against `PieceOracle`, with the same returned ids, node bounds (`2h` per `set`, `4h` per `apply` and `copyRange`), `reserve` and `reset` checks; an identity `apply` on `RangeAffineRangeSum<mint>` makes at most `2h` nodes (`identityApply`, one template for both types); null nodes as in `nullNodes` above; `debugView` text of an empty tree and of three `RangeAddRangeMin` versions built from captureless lambdas through the function-pointer defaults (equal to the full type's text); an empty `apply` and `copyRange` add no node and keep the version, and under `NDEBUG` reversed ones add none; 27 `lazy-*` probes: a negative size, version ids in `get`, `allProd`, `set`, `apply`, `copyRange` (both versions), `prod` and `maxRight`, positions and reversed, negative or out-of-range ranges (also at `n = INT64_MAX`), a predicate false on `e`; `set`, `apply` and, in the full type, `copyRange` with an action, passed a value or action read from the node pool after `shrink_to_fit`, agree with the same call on a copy (the ASan build reports a read of freed memory otherwise) |
| Preconditions | `invalid` | 117 probes (30 `lite-*` and 27 `lazy-*` as in the rows above): version ids (also in `copyRange` with an action, dual `apply`, dual `toVector` and `minLeft`), indices and reversed ranges (`set` at `n`, `copyRange` past `n` in both forms, `split` below 0, also at `n = INT64_MAX`), predicates false on `e()`, value-tree `l < 0`, `rangeKth` and `kthMax` with `k` out of range, `kthSum` and `sumLess` unweighted, `kthSum` with `k > r - l`, reversed `sumLess` ranges, negative sizes, weight size mismatch, dual `get` out of range |

## Commands and Results

2026-12-21 (DS23 `/finish`, after the audit's and the diff review's fixes), Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked and ASan/UBSan builds. The memory peaks are the compilers' (the ASan build); the test binary alone stays under 20 MB, as the tester's author measured.

| Run | Result |
|---|---|
| `07-checks.py DS23`, restricted to this package's stages because other sessions' uncommitted files were changing in the tree | PASS, 11 of 11 stages (`02-integration.py` peak 4853 MB); after the last tester change, its own stages and the validator again, 8 of 8 |
| full, GCC 16.2.1 | PASS, 29,776,781 checks, 117 assertion probes; peak 2974 MB |
| full, GCC 14.4.1 | PASS, 29,776,781 checks, 117 assertion probes; peak 3036 MB |
| stress, one round | PASS, 78,902,940 checks, 117 assertion probes; peak 1699 MB |
| extraction `ops`, `testers` and `lite`, the validator and the coverage runs below | PASS |

Coverage run (2026-12-21, header blob `455781e72345`; `05-testing.md`, Coverage), the stage `018-persistentsegmenttree coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 280 lines with a counter in 2 builds, 2 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 125 branches, 26 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 30, 53, 62, 65, 81, 85, 89, 92, 96, 102, 106, 113, 210, 216, 227, 240, 288, 290, 293, 295, 297, 302, 309, 316, 372 and 380, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 20: `Node`'s implicit special members, which `-fkeep-inline-functions` emits and no code calls, a compiler-generated body; line 140: `return k;` runs whenever `if (k)` at line 139 is false, an outcome clang counts taken; the optimized gcov builds fold that return into line 139. (Line numbers of the header after the move of 2026-12-24, `Machine code` line.)

Coverage run (2026-12-21, lite blob `a0df8e67e472`; `05-testing.md`, Coverage), the stage `018-persistentsegmenttree coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 145 lines with a counter in 2 builds, 1 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/018-persistentsegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 82 branches, 18 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 16, 25, 26, 31, 34, 37, 41, 45, 48, 53, 114, 124, 125, 130, 133, 136, 140 and 143, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 9: `Node`'s implicit special members, which `-fkeep-inline-functions` emits and no code calls, a compiler-generated body.

```bash
python3 '96-Local Testing/07-checks.py' DS23 --only '018-persistentsegmenttree|integration|workspace|^consistency|032-static_range_queries quick'
python3 '96-Local Testing/07-checks.py' DS23 --only '018-persistentsegmenttree|^consistency'
```

The move of 2026-12-23 (SUP51), the stage `018-persistentsegmenttree moved`:

Machine code (2026-12-23, header blob `89132d1d0809`, base blob `455781e72345`): identical against 1ceac4634c98, 3 builds, 6040 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### How Fast Are Range Changes?

Driver `96-Local Testing/02-Data Structures/018-persistentsegmenttree_benchmark.py` (`.cpp` beside it; raw log `018-persistentsegmenttree_benchmark.json`, not committed). Run 2026-10-27 with `lng` positions on an Intel Core i9-11900H, GCC 16.2.1, `-std=gnu++20 -O2 -DNDEBUG`, seed 20261027, one warmup then the median of 5 runs, no `reserve`. Every variant of a workload returns the same checksum. MEMORY peak 443 MB. Another test suite ran on the machine at the same time, so compare the columns rather than the absolute times.

Range add (`RangeAddRangeSum<lng>`, `PersistentSegmentTree` built from n = 2 * 10^5 values) and dual add (`MonoidAction<Sum<lng>>`), q = 2 * 10^5 operations on a random earlier or the latest version; mixed is half `apply`, half `prod` or `get`. The cells give ms and nodes made:

| Workload | Lazy | Lazy `COMMUTATIVE` | Dual | Dual `COMMUTATIVE` |
|---|---|---|---|---|
| Mixed, random version | 324 / 6.34M | 311 / 5.11M | 160 / 5.88M | 136 / 4.70M |
| Mixed, latest version | 374 / 6.41M | 264 / 5.09M | 156 / 6.00M | 137 / 4.69M |
| Apply only, random version | 539 / 12.19M | 481 / 9.81M | 310 / 11.79M | 268 / 9.41M |
| Apply only, latest version | 473 / 12.45M | 417 / 9.81M | 302 / 12.06M | 259 / 9.41M |

**Conclusion:** `COMMUTATIVE` makes 19–22% fewer nodes and is 4–29% faster, which is why the flag exists. The `f == id()` test in `tagged` (affine maps mod 998244353 on (sum, len), 2 * 10^4 range applies, then 2 * 10^5 operations, half `set`, half `prod`) saves 12.7% of the nodes and 8% of the time (348 against 379 ms) over the same `F` without `operator==`.

### How Fast Are the Static Trees?

Static trees, n = q = 2 * 10^5, values in `[0, 10^9)`: `PersistentValueTree` builds in 83 ms (97 ms weighted) with 3.74M nodes; 2 * 10^5 `rangeKth` take 255 ms, `countRange` 195 ms, `kthSum` 289 ms. Row 17's `WaveletMatrix` builds in 49 ms and answers `kth` in 52 ms. `PersistentDistinctCount` with n = q = 5 * 10^5 (the `static_range_count_distinct` shape) builds in 258 ms with 9.98M nodes and answers in 482 ms.

**Conclusion:** the wavelet matrix is the faster choice for plain static range order statistics, and this tree's place is version arithmetic.

### How Much Memory Do Large Inputs Need?

Memory on the `persistent_range_affine_range_sum` shape (the finish audit of 2026-10-27, a scratch probe, not a recorded suite): N = Q = 5 * 10^5 with `RangeAffineRangeSum<mint>` (24-byte nodes) made 68.8 nodes per `apply` and peaked at 1475 MB without `reserve`, 821 MB with `reserve(4e7)`; a third each of `apply`, `copyRange` and `prod` made 24.0M nodes, 743 MB.

**Conclusion:** Library Checker's memory limit is 1 GiB for every problem (`95-Resources/14-Web Pages/001-library_checker-help.pdf`, "Help", https://judge.yosupo.jp/help, SHA-256 `74135cbe911ef7f1a12c8882e0af059b08a1c4109c09e4c25bdeaf46c958226e`, page 1 read 2026-12-21), so that shape needs `reserve`.

The move of 2026-12-24 (SUP51), the stage `018-persistentsegmenttree moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `8db87e723831`, base blob `89132d1d0809`): identical against 2b2b72bd86e9, 3 builds, 6040 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `c29b222c5c33`, base blob `a0df8e67e472`): identical against 2b2b72bd86e9, 3 builds, 6040 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `a0f40317ec17`, base blob `8db87e723831`): identical against ed5217f1f54a, 3 builds, 6040 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `4df7b083e05e`, base blob `c29b222c5c33`): identical against ed5217f1f54a, 3 builds, 6040 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References fetched 2026-10-27 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-27-ds23-sweep)).

| Source | Use |
|---|---|
| suisen `persistent_segment_tree`, `persistent_lazy_segment_tree`, `persistent_dual_segment_tree`, `persistent_commutative_dual_segment_tree` | Operation catalog, the commutative tag-in-place dual tree (the `COMMUTATIVE` flag), pool sizing. |
| maspypy `dynamic_segtree.hpp`, `dynamic_lazy_segtree.hpp` | Persistent mode, `copy_interval`, `enumerate`. |
| ei1333, Nyaan, hitonanode persistent segment trees; tko919 `persistentlazysegtree` | Operation catalog (point update, range apply, copy, dump). |
| OI Wiki `ds/persistent-seg`, `ds/seg` | Prefix versions for range k-th; tag permanence (标记永久化) for commutative tags. |
| Library Checker `range_kth_smallest`, `static_range_count_distinct`, `persistent_range_affine_range_sum` | Target workloads. |

## Limits and Handoffs

None.

## Aliases

persistent seg, chairman tree (主席树), persistent segment tree; 线段树合并 & 分裂, 划分树, 可持久化线段树, 函数式线段树, 静态区间第k小, 可持久化权值线段树, 在线区间数颜色.

## History

- 2026-10-27: DS23 rewrite and first verification; legacy `PerSegTree` and `KSPerSegTree` replaced.
- 2026-10-27: independent review (DS23), 6 findings fixed (`NDEBUG` termination, `lng` positions by user decision, cost and memory wording, loop index type, ledger records); full (seed 20261027) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1559/1586/1556 MB.
- 2026-10-27: `/finish` pass: audit (4 defects, 4 decisions) and diff review (5 findings) fixed; by user decision added `reset`, `copyRange` with an action, dual `toVector`, `countLess`, `sumLess`, `kthMax` and `AffineComposite` `operator==`, filed GR73; full (seed 20261027) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 2047/2002/2048 MB.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, fix here): inventory `PersistentSegmentTree` `build` renamed `ctor` (the empty, fill and vector constructors), so the extraction harness (`96-Local Testing/05-extraction.py ops`) resolves them; no code changed.
- 2026-11-07: SUP24 added the search aliases above (`grab --find`); no code or test change.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change; `划分树` names a related structure answering the same queries, kept as a search synonym (user decision 2026-11-07).
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (4 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 195 MB) and g++-14 (peak 2325 MB), one stress round (peak 1467 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the complexity lines name the merge bound (k positions both versions hold, K their sum) and the vector size a, `tagged` returns k itself also for an identity map, the constructors of `PersistentSegmentTree`, `PersistentDualSegmentTree` and the Lite form take a negative size as 0 (tagged, with three items under Internals), the Lite form's `copyRange` keeps the root of v for an empty range, and the tester adds the exact node count of the dual tree, the empty printing cases, the probes `lite-get-negative` and `lite-min-left-high` and the node count of an empty and, under NDEBUG, a reversed Lite `copyRange`. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run.
- 2026-12-21: DS23 follow-ups: `PersistentLazySegmentTreeLite` added beside `PersistentSegmentTreeLite` (user decision 2026-12-21), both forms' constructor parameters named after their fields (user decision 2026-12-21), the Limits and Handoffs items moved to Contracts and Benchmarks or closed, `AssignSumSpec` added to the tester. The checks: `python3 '96-Local Testing/07-checks.py' DS23 --only '018-persistentsegmenttree|integration|workspace|^consistency|032-static_range_queries quick'` (restricted to this package's stages because other sessions' uncommitted files were changing in the tree) passed the tester in full mode on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite` (both forms at most 88 lines), the coverage run, `02-integration.py` (peak 5906 MB), the quick run of `032-static_range_queries` and the workspace check; its validator stage failed only on another session's file, and `08-migration.py --check DS23` and `03-consistency.py --braces` on this package's files passed. The tester then added `AssignSumSpec` (`RangeAssignRangeSum<lng>` with a predicate on the sum) to the full and lazy histories, so that a predicate reads values under a noncommutative action, and `07-checks.py DS23 --only '018-persistentsegmenttree (full|stress)'` passed again: full mode 29,774,107 checks on g++ 16.2.1 (peak 2935 MB) and on g++-14 (peak 2980 MB), stress 78,900,266 checks (peak 1225 MB), 111 assertion probes each.
- 2026-12-21: DS23 review (`@reviewer`): a use-after-free when `set`, `apply` or `copyRange` got an argument inside the node pool, fixed by taking `x` and `f` by value, with a regression test; the final checks rerun after the fix passed. The independent review (`@reviewer`, 2026-12-21) then found that `set`, `apply` and `copyRange` with an action, in the full type and the lazy form, read their value or action after a node they made could move the pool, a use-after-free when the argument is read from the pool itself; they now take it by value, with a regression test, and the review's other findings were fixed (six probes, the `i + 1` overflow under Violated Preconditions, the test map, the folder's input convention, the manifest) or filed (grab's paste, follow-up on SUP40). `07-checks.py DS23 --only '018-persistentsegmenttree|integration|workspace|032-static_range_queries quick'` then passed the full runs on g++ 16.2.1 (peak 2960 MB) and g++-14 (peak 2928 MB), the stress round (peak 1210 MB), extraction `ops`, `testers` and `lite`, `02-integration.py`, the quick run of `032-static_range_queries`, the workspace check and the coverage run, 117 assertion probes each.
- 2026-12-21: DS23 `/finish` audit (`@reviewer`, no wrong answer): the Lite `get` and lazy `set` end at `min(i, n - 1) + 1` (no overflow at `INT64_MAX` under `NDEBUG`), `nullNodes` also on the lazy Lite form, one `identityApply` template for both types, the deduction of `U` and the domain of `reserve` stated.
- 2026-12-23: SUP51: the Overview, the rest of this document in the shape of `02-structure.md` (Header Documents), and group labels and blank lines in the header; in the header and its Lite file, functions also moved. The boundaries under Limits and Handoffs moved to Contracts (Scope). The run tables of 2026-11-10 (SUP25) and 2026-10-27 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 148 items and failed 4, with all tasks right; the second read the 9 changed items and failed none. After the final review of the same day, a new reader read the 23 changed items and failed 2; the last one read 2 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
