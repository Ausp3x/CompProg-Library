# 012-lazysegmenttree.hpp

## Overview

This header keeps a list. You can change whole ranges of it at once, and combine the elements of any range quickly. For example, `LazySegmentTree` adds 10 to one range, and then finds the smallest element of another one. `RollbackLazySegmentTree` can also go back to an earlier state. The other structs can do less, but they are faster. Two of them change whole ranges, but read only single positions. `StarrySkyTree` only adds to ranges, and finds minimums or maximums. If you only change single elements, use [`SegmentTree`](003-segmenttree.md) instead. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Change:** something that happens to every element of a range at once, such as adding 5 to each.
- **Operation with changes:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two elements. It also says what a change does to an element. `RangeAddRangeMin<int>` adds a number to each element of a range, and finds the minimum of a range.
- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.
- **Condition `pred`:** a function that gets the result of a range, such as its sum, and returns `true` or `false`. If it returns `false` for a range, it must also return `false` for every longer range that contains this one. So a limit on the sum, such as `s <= 14`, works only if no element is negative.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

Here, `A` stands for an operation with changes, `a` for a list, `n` for the length of a list, and `f` for a change. `leaves` is a list of elements that the function `leaf` of `A` made from numbers. The table of [`000-monoids.hpp`](000-monoids.md#which-one-to-use) helps to choose `A`.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Change whole ranges, and find the minimum, the sum, or a similar result of a range</td><td><code>LazySegmentTree&lt;A&gt; t(a)</code><br><code>t.apply(l, r, f)</code><br><code>t.prod(l, r)</code></td><td class=mid><a href="#lazysegmenttree-mutation">LazySegmentTree: Mutation</a></td></tr>
<tr><td>Change whole ranges, and go back to an earlier state of the list</td><td><code>RollbackLazySegmentTree&lt;A&gt; b(a)</code><br><code>int s = b.snapshot()</code><br><code>b.rollback(s)</code></td><td class=mid><a href="#lazysegmenttree-mutation">LazySegmentTree: Mutation</a></td></tr>
<tr><td>Find the longest range that starts at <code>l</code> and has a result that <code>pred</code> accepts</td><td><code>t.maxRight(l, pred)</code></td><td class=mid><a href="#lazysegmenttree-queries">LazySegmentTree: Queries</a></td></tr>
<tr><td>Add a number to a whole range, and find the sum of a range</td><td><code>LazySegmentTree&lt;RangeAddRangeSum&lt;lng&gt;&gt; q(leaves)</code><br><code>q.apply(l, r, x)</code><br><code>q.prod(l, r).sum</code></td><td class=mid><a href="#lazysegmenttree-queries">LazySegmentTree: Queries</a></td></tr>
<tr><td>Replace a whole range by one number, and find the sum of a range</td><td><code>LazySegmentTree&lt;RangeAssignRangeSum&lt;lng&gt;&gt; h(leaves)</code><br><code>h.apply(l, r, RangeAssignRangeSum&lt;lng&gt;::assign(x))</code><br><code>h.prod(l, r).sum</code></td><td class=mid><a href="#lazysegmenttree-queries">LazySegmentTree: Queries</a></td></tr>
<tr><td>Find the first element from position <code>l</code> on that is less than <code>x</code></td><td><code>LazySegmentTree&lt;RangeAddRangeMin&lt;lng&gt;&gt; t(a)</code><br><code>t.maxRight(l, [x]&#40;lng y) { return y &gt;= x; })</code></td><td class=mid><a href="#lazysegmenttree-queries">LazySegmentTree: Queries</a></td></tr>
<tr><td>Change whole ranges in an order that matters, and read only single positions</td><td><code>DualSegmentTree&lt;A&gt; u(n)</code><br><code>u.apply(l, r, f)</code><br><code>u.get(i)</code></td><td class=mid><a href="#dualsegmenttree">DualSegmentTree</a></td></tr>
<tr><td>Change whole ranges in any order, such as by adding, and read only single positions</td><td><code>CommutativeDualSegmentTree&lt;A&gt; c(n)</code><br><code>c.apply(l, r, f)</code><br><code>c.get(i)</code></td><td class=mid><a href="#commutativedualsegmenttree">CommutativeDualSegmentTree</a></td></tr>
<tr><td>Add a number to a whole range, and find the minimum or the maximum of a range</td><td><code>StarrySkyTree&lt;lng&gt; s(a)</code><br><code>s.add(l, r, x)</code><br><code>s.prod(l, r)</code></td><td class=mid><a href="#starryskytree">StarrySkyTree</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/012-lazysegmenttree.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### LazySegmentTree: Construction

```cpp
// Include one more header. It holds `RangeAddRangeMin`, `RangeAddRangeSum`, and many others.
#include "02-Data Structures/000-monoids.hpp"

// Build a tree from a list. `RangeAddRangeMin` can add a number to each element of a range,
// and find the smallest element of a range.
vector<lng> a = {5, 3, 8, 4};
LazySegmentTree<RangeAddRangeMin<lng>> t(a);

// Build a tree with 3 neutral values. Replace the one at position 1 by 7.
// The neutral value is the greatest possible number, so the smallest element is now 7.
LazySegmentTree<RangeAddRangeMin<lng>> w(3);
w.set(1, 7);
w.allProd();    // = 7

// Build a tree that can also go back to an earlier state.
RollbackLazySegmentTree<RangeAddRangeMin<lng>> b(a);
```

#### LazySegmentTree: Access

```cpp
// Read the element at position 1.
t.get(1);        // = 3

// Find the smallest element of the whole list.
t.allProd();     // = 3

// Read the whole list.
t.values();      // = {5, 3, 8, 4}

// Get a number for the present state of the tree `b`. You need it to go back to this state.
b.snapshot();    // = 0
```

#### LazySegmentTree: Mutation

```cpp
// Add 10 to each element of the range [1, 4), which holds the positions 1, 2, and 3.
t.apply(1, 4, 10);
t.values();    // = {5, 13, 18, 14}

// Add 1 to the element at position 0 only. Then replace the element at position 2 by 9.
t.apply(0, 1);
t.set(2, 9);
t.values();    // = {6, 13, 9, 14}

// Combine the element at position 3, which is 14, with 12. The smaller one, 12, takes its place.
t.combine(3, 12);
t.get(3);      // = 12
```

```cpp
// Keep the number of the present state of `b`. Then add 100 to every element.
int before = b.snapshot();
b.apply(0, 4, 100);
b.values();    // = {105, 103, 108, 104}

// Go back to the state from before.
b.rollback(before);
b.values();    // = {5, 3, 8, 4}
```

#### LazySegmentTree: Queries

```cpp
// The list of `t` is now 6, 13, 9, 12. Find the smallest element at the positions 2 and 3.
t.prod(2, 4);        // = 9

// Build a tree that finds sums, from the list 5, 3, 8, 4. The sum of a range changes by
// more if the range is longer, so each element must also count itself. `leaf` does this.
vector<RangeAddRangeSum<lng>::S> leaves;
for (lng x : a) { leaves.push_back(RangeAddRangeSum<lng>::leaf(x)); }
LazySegmentTree<RangeAddRangeSum<lng>> q(leaves);

// Add 10 to each element of the range [0, 3). The list is now 15, 13, 18, 4.
q.apply(0, 3, 10);

// Find the sum of the range [1, 4). The result has several fields, and `sum` holds the sum.
q.prod(1, 4).sum;    // = 35
```

```cpp
// Build a tree that can replace a whole range by one number, and finds sums.
// Its list is 5, 3, 8, 4.
LazySegmentTree<RangeAssignRangeSum<lng>> h(4);
for (int i = 0; i < 4; ++i) { h.set(i, RangeAssignRangeSum<lng>::leaf(a[i])); }

// Replace the elements of the range [1, 3) by 6. The list is now 5, 6, 6, 4.
// The function `assign` turns the number 6 into a change.
h.apply(1, 3, RangeAssignRangeSum<lng>::assign(6));
h.prod(0, 4).sum;    // = 21
```

```cpp
// Write a condition that accepts a range if its sum is at most 30.
auto small = [](RangeAddRangeSum<lng>::S x) { return x.sum <= 30; };

// Start at position 0, and extend the range to the right as long as its sum is at most 30.
// The longest such range is [0, 2), so the result is its end, 2.
q.maxRight(0, small);    // = 2

// Let the range end with the last element, and extend it to the left as long as its sum
// is at most 30. The longest such range is [2, 4), so the result is its start, 2.
q.minLeft(4, small);     // = 2
```

```cpp
// Start with 100, and go through the list 15, 13, 18, 4 from left to right. Subtract each element.
auto minus = [](lng x, RangeAddRangeSum<lng>::S y) { return x - y.sum; };
q.fold(0, 4, lng(100), minus);             // = 50

// Start with 100, and go through the range [1, 3) from right to left. Subtract each element.
// Here, the function gets the element first and the number so far second.
auto minusLeft = [](RangeAddRangeSum<lng>::S y, lng x) { return x - y.sum; };
q.foldRight(1, 3, lng(100), minusLeft);    // = 69
```

#### DualSegmentTree

```cpp
// Build a tree with 4 positions that have no changes yet. A change {p, q} makes p * x + q of x.
// `AffineComposite` joins such functions, and `MonoidAction` turns them into changes.
DualSegmentTree<MonoidAction<AffineComposite<lng>>> u(4);

// Double the values in the range [0, 3). Then multiply the values in the range [1, 4) by 3
// and add 5.
u.apply(0, 3, {2, 0});
u.apply(1, 4, {3, 5});

// Position 0 has only the first change. It turns 10 into 20.
u.get(0, 10);    // = 20

// Position 1 has both changes. They turn 10 into 20, and then into 65.
u.get(1, 10);    // = 65

// Read the changes of position 1 as one change. It replaces x by 6 * x + 5, and the fields
// `a` and `b` hold the 6 and the 5.
u.get(1).a;      // = 6
u.get(1).b;      // = 5
```

```cpp
// Position 3 replaces x by 3 * x + 5 so far. Add 1 to its value after that.
u.apply(3, {1, 1});
u.get(3, 10);     // = 36

// Forget the changes of position 0. Its only change now adds 1.
u.set(0, {1, 1});
u.get(0, 10);     // = 11

// Read the change of every position, and start another tree with them.
DualSegmentTree<MonoidAction<AffineComposite<lng>>> u2(u.values());
u2.get(1, 10);    // = 65
```

#### CommutativeDualSegmentTree

```cpp
// Build a tree with 5 positions that have no changes yet. Here, a change is a number to add.
CommutativeDualSegmentTree<RangeAddRangeMin<lng>> c(5);

// Add 3 in the range [1, 4). Then add 2 at position 1 only.
c.apply(1, 4, 3);
c.apply(1, 2);

// Read how much was added at position 1.
c.get(1);         // = 5

// Read how much was added at every position.
c.values();       // = {0, 5, 3, 3, 0}

// Find what the value 100 at position 1 has become.
c.get(1, 100);    // = 105
```

```cpp
// Forget the changes of position 1. Its only change now adds 1.
c.set(1, 1);
c.values();    // = {0, 1, 3, 3, 0}

// Build a tree in which position i starts with the change that adds a[i].
// So `get` reads the elements of a list whose ranges you add to.
CommutativeDualSegmentTree<RangeAddRangeMin<lng>> c2(a);
c2.apply(0, 3, 10);
c2.get(2);     // = 18
```

#### StarrySkyTree

```cpp
// Build a tree from the list 5, 3, 8, 4. Add 10 to each element of the range [0, 3).
StarrySkyTree<lng> s(a);
s.add(0, 3, 10);
s.values();      // = {15, 13, 18, 4}

// Find the smallest element of the range [0, 3).
s.prod(0, 3);    // = 13

// Find the smallest element of the whole list.
s.allProd();     // = 4

// Replace the element at position 3 by 20.
s.set(3, 20);

// Combine the element at position 0, which is 15, with 14. The smaller one, 14, takes its place.
s.combine(0, 14);
s.get(0);        // = 14
```

```cpp
// The list is now 14, 13, 18, 20. Start at position 0, and extend the range to the right
// as long as its minimum is at least 14. The first smaller element is at position 1.
s.maxRight(0, [](lng x) { return x >= 14; });    // = 1

// Let the range end with the last element, and extend it to the left as long as its minimum
// is at least 14. The longest such range is [2, 4), so the result is its start, 2.
s.minLeft(4, [](lng x) { return x >= 14; });     // = 2

// Build a tree with 3 zeros that finds maximums. Add 6 to the range [1, 3).
StarrySkyTree<lng, Max<lng>> g(3);
g.add(1, 3, 6);
g.prod(0, 3);                                    // = 6
```

```cpp
// Build a tree that finds the minimum and its position, from the list 5, 3, 8, 4.
StarrySkyTree<lng, MinIndex<lng>> z(a);

// The field `x` holds the smallest element, and `i` holds its position.
z.prod(0, 4).x;         // = 3
z.prod(0, 4).i;         // = 1

// Write a condition that accepts a range if its minimum is at least 4. It must also accept
// the neutral value, whose position is -1.
auto high = [](MinIndex<lng>::S y) { return y.i == -1 || y.x >= 4; };

// Start at position 0, and extend the range to the right as long as `high` accepts it.
// The longest such range is [0, 1), so the result is its end, 1.
z.maxRight(0, high);    // = 1
```

### Good to Know

The most important points come first.

- **Neutral values:** every position of `LazySegmentTree<A> t(n)` starts with the neutral value, and most changes do nothing to it. So adding 5 to such a list has no effect. Give each position an element with `set` first, or start from a list.
- **Differences:** `StarrySkyTree` stores differences of elements, and each must fit the type. Decimal numbers can lose digits, so use `LazySegmentTree<RangeAddRangeMin<double>>` for them.
- **Sums:** with `RangeAddRangeSum<lng>`, store `RangeAddRangeSum<lng>::leaf(x)` for the element `x`, and read the field `sum` of a result. A `vector<lng>` does not compile.
- **Valid positions:** a position must be inside the list of length `n`, and a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`.
- **Empty range:** its result is the neutral value. The condition for `maxRight` and `minLeft` must accept it. For `MinIndex` and `MaxIndex`, it has the position -1.
- **Old states:** after `b.rollback(s)`, you can go back to `s` again later, but no longer to a state that came after it.
- **Memory:** a `RollbackLazySegmentTree` stores old values in almost every call, even in `get` and `prod`. It frees them when you go back.
- **Printing:** `cout << t` writes the elements, separated by spaces, and the two dual trees write the change of each position. Elements and changes that are structs, as in `RangeAddRangeSum`, need a `<<`.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`A`:** the operation with changes, such as `RangeAddRangeMin<lng>`
- **`F`:** the type of a change, such as `lng`
- **`M`:** one of `Min<T>`, `Max<T>`, `MinIndex<T>`, and `MaxIndex<T>`
- **`S`:** the type of the elements, such as `lng`. In `StarrySkyTree`, it is `T`, or the pair of value and position
- **`T`:** the type of the elements of a `StarrySkyTree`, such as `lng`
- **`X`:** the type of the value `x`, such as `lng`

**Symbols in the Last Column:**

- ***k*:** the number of old values that `rollback` restores
- ***n*:** the length of the list
- ***q*:** the number of calls since the oldest state that you may still go back to

**`LazySegmentTree`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="c5329988"><th rowspan="3">Construction</th><td><code>LazySegmentTree&lt;A&gt; t(n)</code></td><td>A list of <code>n</code> neutral values</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="c5329988"><td><code>LazySegmentTree&lt;A&gt; t(a)</code></td><td>A list with the elements of <code>a</code><br><span class="more">Use it for sums, and for everything else that <code>StarrySkyTree</code> cannot do</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="c5329988" data-bound="O(n); O(n + q * log(n))"><td><code>RollbackLazySegmentTree&lt;A&gt; b(a)</code></td><td>A list with the elements of <code>a</code>, which can also go back to an earlier state<br>Has every function of <code>LazySegmentTree</code> too<br><span class="more">Use it only when you need to go back, because it is slower</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i> log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="14af4738" data-bound="Q; O(1)"><th rowspan="4">Access</th><td><code>t.get(i)</code><br><code class="more">S</code></td><td>The element at position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4bb6a228"><td><code>t.allProd()</code><br><code class="more">const S &amp;</code></td><td>The result of the whole list</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="86cf5d90"><td><code>t.values()</code><br><code class="more">vector&lt;S&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="acab0af4"><td><code>b.snapshot()</code><br><code class="more">int</code></td><td>A number for the present state, so that <code>rollback</code> can go back to it</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a00a2494" data-bound="U; O(1)"><th rowspan="5">Mutation</th><td><code>t.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1f7a65ef" data-bound="U; O(1)"><td><code>t.combine(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by the element combined with <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="470a2d10" data-bound="U; O(1)"><td><code>t.apply(i, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to the element at position <code>i</code>, for example adds <code>f</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e55a51dc" data-bound="U; O(1)"><td><code>t.apply(l, r, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to each element of the range <code>[l, r)</code>, for example adds <code>f</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="66676890" data-bound="O(k); O(1)"><td><code>b.rollback(s)</code><br><code class="more">void</code></td><td>Goes back to the state in which <code>b.snapshot()</code> returned <code>s</code></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d468a6be" data-bound="Q; O(1)"><th rowspan="5">Queries</th><td><code>t.prod(l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code>, combined from left to right</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e3443148" data-bound="Q; O(1)"><td><code>t.fold(l, r, x, act)</code><br><code class="more">X</code></td><td>Starts with <code>x</code>, and goes through the range <code>[l, r)</code> from left to right<br>Replaces <code>x</code> by <code>act(x, y)</code>, where <code>y</code> is one element or the result of several<br><code>act(act(x, y), z)</code> must be equal to <code>act(x, op(y, z))</code><br><span class="more">Use it when <code>act</code> is faster than <code>op</code>, such as a vector times a matrix</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1dc64f0d" data-bound="Q; O(1)"><td><code>t.foldRight(l, r, x, act)</code><br><code class="more">X</code></td><td>Starts with <code>x</code>, and goes through the range <code>[l, r)</code> from right to left<br>Replaces <code>x</code> by <code>act(y, x)</code>, where <code>y</code> is one element or the result of several<br><code>act(y, act(z, x))</code> must be equal to <code>act(op(y, z), x)</code><br><span class="more">Use it when <code>act</code> is faster than <code>op</code>, such as a matrix times a vector</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="300a2312" data-bound="Q; O(1)"><td><code>t.maxRight(l, pred)</code><br><code class="more">int</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code><br>If it is less than <code>n</code>, the element there is the first one that breaks the condition</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b00d387e" data-bound="Q; O(1)"><td><code>t.minLeft(r, pred)</code><br><code class="more">int</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

**`DualSegmentTree`, `CommutativeDualSegmentTree`, and `StarrySkyTree`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="1d1f0931"><th rowspan="8">DualSegmentTree</th><td><code>DualSegmentTree&lt;A&gt; u(n)</code></td><td>A list of <code>n</code> positions that have no changes yet<br><span class="more">Use it when the order of the changes matters, such as for <code>p * x + q</code></span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="1d1f0931"><td><code>DualSegmentTree&lt;A&gt; u(f)</code></td><td>A list in which position <code>i</code> starts with the change <code>f[i]</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="9b96cd1e" data-bound="Q; O(1)"><td><code>u.get(i)</code><br><code class="more">F</code></td><td>All changes of position <code>i</code>, combined into one</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="73da7a4c" data-bound="Q; O(1)" data-type="X"><td><code>u.get(i, x)</code><br><code class="more">X</code></td><td>The value that <code>x</code> becomes through all changes of position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4d6b381b"><td><code>u.values()</code><br><code class="more">vector&lt;F&gt;</code></td><td>A list with all changes of each position, combined into one</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="e7699192" data-bound="U; O(1)"><td><code>u.set(i, f)</code><br><code class="more">void</code></td><td>Forgets all changes of position <code>i</code>. Its only change is now <code>f</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c1cfa1d9" data-bound="U; O(1)"><td><code>u.apply(i, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to position <code>i</code>, after the changes that it already has</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="87783295" data-bound="U; O(1)"><td><code>u.apply(l, r, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to the range <code>[l, r)</code>, after the changes that it already has</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2a859442"><th rowspan="8">CommutativeDualSegmentTree</th><td><code>CommutativeDualSegmentTree&lt;A&gt; c(n)</code></td><td>A list of <code>n</code> positions that have no changes yet<br><span class="more">Use it when the order of the changes does not matter, such as for adding</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="2a859442"><td><code>CommutativeDualSegmentTree&lt;A&gt; c(f)</code></td><td>A list in which position <code>i</code> starts with the change <code>f[i]</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="4a79154d" data-bound="Q; O(1)"><td><code>c.get(i)</code><br><code class="more">F</code></td><td>All changes of position <code>i</code>, combined into one</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="db4ae44f" data-bound="Q; O(1)" data-type="X"><td><code>c.get(i, x)</code><br><code class="more">X</code></td><td>The value that <code>x</code> becomes through all changes of position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b351c0d5"><td><code>c.values()</code><br><code class="more">vector&lt;F&gt;</code></td><td>A list with all changes of each position, combined into one</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b676a19d" data-bound="U; O(1)"><td><code>c.set(i, f)</code><br><code class="more">void</code></td><td>Forgets all changes of position <code>i</code>. Its only change is now <code>f</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2a39bcd"><td><code>c.apply(i, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cb3cd539" data-bound="U; O(1)"><td><code>c.apply(l, r, f)</code><br><code class="more">void</code></td><td>Applies the change <code>f</code> to the range <code>[l, r)</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4e3e390f"><th rowspan="11">StarrySkyTree</th><td><code>StarrySkyTree&lt;T, M&gt; s(n)</code></td><td>A list of <code>n</code> zeros</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="4e3e390f"><td><code>StarrySkyTree&lt;T, M&gt; s(a)</code></td><td>A list with the elements of <code>a</code><br><code>M</code> is <code>Min&lt;T&gt;</code> if you leave it out<br><span class="more">Use it when you only add to ranges and find minimums or maximums, because it is faster</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="95f6acee" data-bound="Q; O(1)"><td><code>s.get(i)</code><br><code class="more">T</code></td><td>The element at position <code>i</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9f641355" data-bound="Q; O(1)"><td><code>s.allProd()</code><br><code class="more">S</code></td><td>The minimum or maximum of the whole list</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="03709d55"><td><code>s.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b2e0c3ab" data-bound="U; O(1)"><td><code>s.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="856ae8e5" data-bound="U; O(1)"><td><code>s.combine(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code> if <code>x</code> is smaller<br>For a maximum, replaces it if <code>x</code> is greater</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a03ef033" data-bound="U; O(1)"><td><code>s.add(l, r, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to the range <code>[l, r)</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7a63f3a3" data-bound="Q; O(1)"><td><code>s.prod(l, r)</code><br><code class="more">S</code></td><td>The minimum or maximum of the range <code>[l, r)</code><br>With <code>MinIndex</code> or <code>MaxIndex</code>, a pair of the value <code>x</code> and its position <code>i</code><br>If the value occurs more than once, <code>i</code> is its leftmost position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="46b4d6d0" data-bound="Q; O(1)"><td><code>s.maxRight(l, pred)</code><br><code class="more">int</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the minimum or maximum of the range <code>[l, r)</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code><br>If it is less than <code>n</code>, the element there is the first one that breaks the condition<br>With <code>MinIndex</code> or <code>MaxIndex</code>, <code>pred</code> gets the pair of value and position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="18aaedd4" data-bound="Q; O(1)"><td><code>s.minLeft(r, pred)</code><br><code class="more">int</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the minimum or maximum of the range <code>[l, r)</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code><br>With <code>MinIndex</code> or <code>MaxIndex</code>, <code>pred</code> gets the pair of value and position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `012-lazysegmenttree_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

For `LazySegmentTreeLite` and `RollbackLazySegmentTreeLite`, you pass the operation as functions. The neutral value follows the first function, and the change that does nothing comes last.

```cpp
// Write a function that combines two elements. This one finds the smaller one.
// Its neutral value is the greatest number, and it must stay the same when you add to it.
const lng NONE = LLONG_MAX;
auto least = [](lng x, lng y) { return min(x, y); };

// Write a function that applies the change f to the element x. This one adds f.
auto added = [](lng f, lng x) { return x == NONE ? NONE : x + f; };

// Write a function that joins two changes into one. The newer change comes first.
auto both = [](lng f, lng g) { return f + g; };

// Build a tree from the list 5, 3, 8, 4. The change that does nothing adds 0.
// Add 10 to the range [1, 4), and find its smallest element.
LazySegmentTreeLite tl(a, least, NONE, added, both, lng(0));
tl.apply(1, 4, 10);
tl.prod(1, 4);    // = 13
```

```cpp
// This tree needs no functions, because it only adds to ranges and finds minimums.
// Build it from the list 5, 3, 8, 4. Add 10 to the range [0, 3), and find its smallest element.
StarrySkyTreeLite<lng> sl(a);
sl.add(0, 3, 10);
sl.prod(0, 3);    // = 13
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `DualSegmentTree` and `CommutativeDualSegmentTree` are short enough to copy as they are.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="b7170d99"><td><code>LazySegmentTreeLite tl(a, op, e, mapping, composition, id)</code></td><td>Has no <code>minLeft</code>, <code>fold</code>, <code>foldRight</code>, or <code>combine</code><br>Takes the type of a change from <code>id</code>, so write <code>lng(0)</code> there and not <code>0</code><br>Always starts from a list, so write <code>vector&lt;lng&gt;(n, x)</code> for <code>n</code> copies of <code>x</code><br>Cannot be printed with <code>cout</code></td><td class=time>80</td></tr>
<tr data-seen="6b67a0fe"><td><code>RollbackLazySegmentTreeLite bl(a, op, e, mapping, composition, id)</code></td><td>Has no <code>maxRight</code>, <code>minLeft</code>, <code>fold</code>, <code>foldRight</code>, or <code>combine</code><br>Takes the type of a change from <code>id</code>, so write <code>lng(0)</code> there and not <code>0</code><br>Always starts from a list, so write <code>vector&lt;lng&gt;(n, x)</code> for <code>n</code> copies of <code>x</code><br>Cannot be printed with <code>cout</code></td><td class=time>81</td></tr>
<tr data-seen="ab4ed41e"><td><code>StarrySkyTreeLite&lt;lng&gt; sl(a)</code></td><td>Finds only minimums. For maximums, store <code>-x</code> instead of <code>x</code><br>Has no <code>minLeft</code>, <code>combine</code>, or <code>allProd</code>, and finds no positions<br>Always starts from a list, so write <code>vector&lt;lng&gt;(n)</code> for <code>n</code> zeros<br>Cannot be printed with <code>cout</code></td><td class=time>66</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`012-lazysegmenttree.hpp`](<../012-lazysegmenttree.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `Min`" means every step in the row of `Min`. That row also links its file.
4. "In `monoid_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
6. Paste every piece only once, even if two functions need it.

```cpp
namespace monoid_detail {
    // Paste the pieces here, such as `highest`.
} // namespace monoid_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="1">Shared Pieces</th><td><code>Min</code><br>in <a href="../../02-Data%20Structures/000-monoids.hpp"><code>02-Data Structures/000-monoids.hpp</code></a></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span></li><li><code>Min</code> <span class="more">92–97</span></li></ol></td></tr>
<tr><th rowspan="5">This File</th><td><code>LazySegmentTree</code></td><td><ol><li><code>LazySegmentTree</code> <span class="more">8–187</span></li></ol></td></tr>
<tr><td><code>RollbackLazySegmentTree</code></td><td><ol><li><code>LazySegmentTree</code> <span class="more">8–187</span></li><li><code>RollbackLazySegmentTree</code> <span class="more">191</span></li></ol></td></tr>
<tr><td><code>DualSegmentTree</code></td><td><ol><li><code>DualSegmentTree</code> <span class="more">195–259</span></li></ol></td></tr>
<tr><td><code>CommutativeDualSegmentTree</code></td><td><ol><li><code>CommutativeDualSegmentTree</code> <span class="more">263–329</span></li></ol></td></tr>
<tr><td><code>StarrySkyTree</code></td><td><ol><li>All of <code>Min</code></li><li><code>StarrySkyTree</code> <span class="more">333–445</span></li></ol></td></tr>
<tr><th rowspan="3">Lite File</th><td><code>LazySegmentTreeLite</code></td><td><ol><li><code>LazySegmentTreeLite</code> <span class="more">7–102</span></li></ol></td></tr>
<tr><td><code>RollbackLazySegmentTreeLite</code></td><td><ol><li><code>RollbackLazySegmentTreeLite</code> <span class="more">106–201</span></li></ol></td></tr>
<tr><td><code>StarrySkyTreeLite</code></td><td><ol><li><code>StarrySkyTreeLite</code> <span class="more">205–281</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS05. The header replaces the unchanged extraction `SegTree` (`OLD/algorithms.cpp:2042–2213`); the acted monoids it runs on are row 00 ([000-monoids.md](000-monoids.md)). Indices are zero-based, ranges half-open, preconditions are `assert`s checked once per operation, and a moved-from tree may only be assigned to or destroyed.

- Sizes are `0 <= n <= 2^29` everywhere.

### Violated Preconditions

With `NDEBUG` a size outside `[0, 2^29]` is clamped, so construction stays bounded; an oversized vector keeps its first `2^29` elements. And:

- `rollback(t)` with a negative `t` stops at the build, and one above `snapshot()` does nothing.
- A search start outside `[0, n]` is clamped, and every loop ends for any index or predicate, and a range with `l > r` counts as empty.
- An index outside `[0, n)` may read or write outside the vectors; one between `n` and `base` lands on the padding inside them, and a write there may change later products and searches of the lazy trees.

### LazySegmentTree

- **Input:** `LazySegmentTree<A, ROLLBACK = false>`.
  - Constructors: `LazySegmentTree(N = 0, mon = {})` fills `e()` (length-aware presets then have `len = 0`, so build them from `leaf` values), and `LazySegmentTree(vector<S>, mon = {})` builds in O(n).
  - Callbacks must not touch the tree.
- **Methods:**
  - `get(p)`, `set(p, x)`, `apply(p, f)`, `apply(l, r, f)`; `combine(p, x)` replaces the element at `p` by `op(itself, x)`; `prod(l, r)` returns `e()` for an empty range and preserves operand order; `allProd()` is O(1) and const.
  - `values()` is const and pushes nothing: it composes the pending actions downwards on a copy, in O(n).
  - `maxRight(l, pred)` is the largest `r` in `[l, n]` with `pred(prod(l, r))`, and `minLeft(r, pred)` the smallest `l` in `[0, r]` with `pred(prod(l, r))`. Predicates are deterministic, true on `e()` (asserted) and monotone.
  - `fold(l, r, x, act)` and `foldRight(l, r, x, act)` carry `x` through the range under a right or left action of the monoid part, with the contract of row 03 ([003-segmenttree.md](003-segmenttree.md#segmenttree)), after pushing both boundary paths as `prod` does.
- **Cost:** The searches keep the accumulated product and descend only into a failing node, so each call touches `O(log(n))` nodes; identity padding keeps the right-hand descent valid for nonpowers of two.
- **Algorithm:**
  - An ACL-style iterative tree with `base = 2^lg >= n`. Padding leaves hold `e()` and never receive a non-identity action, because an action lands only on nodes fully inside a real range (and their descendants).
  - The lazy tree is the ACL algorithm: push along both boundary paths before touching canonical nodes (`pushBounds`, shared by `apply`, `prod` and the folds), and pull along them afterwards.

### RollbackLazySegmentTree

- **Input:** `RollbackLazySegmentTree<A>`. The alias of `LazySegmentTree<A, true>`, with every operation above.
- **Methods:** `snapshot()` is the length of the log `his`, and `rollback(t)` restores the tree to the moment `snapshot()` returned `t`; `t` may be used again until a rollback goes below it.
- **Cost:** Every operation but `allProd`, `values` and `snapshot` logs the nodes it may write, reads included, since they push pending actions: at most `1 + 4 * lg` records for `get`, `set`, `apply`, `combine`, `prod` and the folds, and `2 * lg` more for a search. A caller who does not want the records of a read rolls back to a snapshot taken just before it.
- **Why It Works:** Within one operation a node is written only after it was saved. The root is saved first; a pushed node saves both children before it writes them; every canonical node other than the root is the child of a node that strictly holds a range end, which was pushed; a pulled node was pushed; the node a search tests is the root or the child of a pushed ancestor of its start, and it descends by pushes. Restoring the records in reverse order therefore restores every node.

### DualSegmentTree, CommutativeDualSegmentTree

- **Input:** `DualSegmentTree<A>`, `CommutativeDualSegmentTree<A>`. Both accept a `vector<F>` of initial actions and a trailing `mon`; `MonoidAction<M>` turns a plain monoid into their action.
- **Methods:**
  - Both store an action per point: `get(p)` returns the composition of every action applied to `p` (`id()` initially) and `get(p, x)` its value on `x`, which needs `A::mapping` (the acted presets, or `MonoidAction<M>` of a monoid with `eval`).
  - `apply(p, f)` and `apply(l, r, f)` compose `f` after what is there, `set(p, f)` replaces it, and `values()` is const.
- **Algorithm:**
  - `DualSegmentTree` pushes pending actions down the boundary paths before composing, so noncommutative compositions keep their order.
  - `CommutativeDualSegmentTree` uses a bottom-up tree of size `2n` (any `n`), requires a commutative composition and pushes only in `set`; its point `apply` is O(1).

### StarrySkyTree

- **Input:** `StarrySkyTree<T, M = Min<T>>`. Range add and range minimum, or maximum with `M = Max<T>`, without propagation and with one `M::S` per node (the lazy tree holds a value and an action).
  - Padding leaves hold 0, which is why the difference of 0 and any value must be exact in `T`, beside the difference of any two values, held at the same time or not (an `add` moves a node before its sibling is compared). For the same reason a floating `T` holds integers or other values whose differences do not round; for the rest use `LazySegmentTree<RangeAddRangeMin<T>>`, which stores the values themselves.
- **Methods:**
  - `get`, `allProd`, `values`, `set(p, x)`, `combine(p, x)` (chmin or chmax at one point), `add(l, r, x)`, `prod(l, r)` (`M::e()` for an empty range), `maxRight`, `minLeft` as in the lazy tree; `allProd` is `prod(0, n)`, O(log(n)), because the root also covers the padding.
  - With `M = MinIndex<T>` or `MaxIndex<T>` a node also holds the leftmost index of its extreme, and `prod` and `allProd` return `{x, i}`, `i = -1` for an empty range; `get`, `values`, `set`, `combine` and `add` still take and return values, and a search's predicate takes `{x, i}`, true on `i = -1` (user decision 2026-12-23).
  - `maxRight`, `minLeft`: The searches test each node alone, without the product of the part already passed: a predicate that is false on every range holding a failing element is decided by the elements for `min` and `max`, whose product is one of them. It need not be monotone in the value: `x != allProd()` finds the first or last position of the extreme.
- **Algorithm:** `t[k]` is the product under `k` less the sum of `t` over the proper ancestors of `k`, so the product of two siblings is 0 after every `pull`, and a node's true product is `t[k] + above(k)`.
- **Why It Works:** The padding leaves reach no product, since canonical nodes lie inside `[0, n)`, and `maxRight` never tests a node that covers one (`pads`): it goes to the left child instead, and ends at `n` when every element passes.

### Lite Forms

`012-lazysegmenttree_lite.hpp` holds one form for each operation that `grab` prints in more than 88 lines. The first two take the acted monoid as `op`, `e`, `mapping`, `composition`, `id` after the vector, and deduce every template argument from them (write `id` in its exact type) (`02-Data Structures/Docs/00-notes.md`, Lite Forms).

- `LazySegmentTreeLite<T, U, F, Map, Comp>`: `get`, `allProd`, `values`, `set`, `apply` (point and range), `prod`, `maxRight`. Left out for the limit: `minLeft` (the mirror of `maxRight`), `fold`, and `foldRight`. Left out because one call replaces them: `combine` (`t.set(p, t.op(t.get(p), x))`) and the size constructor (pass `vector<T>(n, x)`).
- `RollbackLazySegmentTreeLite<T, U, F, Map, Comp>`: the same with `snapshot` and `rollback` in place of `maxRight`.
- `StarrySkyTreeLite<T>`: the minimum only (negate the values for the maximum), with `get`, `values`, `set`, `add`, `prod`, `maxRight`; `minLeft`, `combine`, `allProd` and the index are left out as rarer. An empty range gives the numeric maximum also on a floating `T`, where the full type gives `inf`.

### Printing

- `LazySegmentTree`, `StarrySkyTree`: `<<` prints the current elements (the current actions in the two dual trees) in index order, one space apart, and needs `<<` on them; `debugView` reports `values()`.
- `DualSegmentTree`, `CommutativeDualSegmentTree`: the same, with the current actions in place of the elements.
- Where nodes are drawn (`Debug::tree`, `Debug::dot`), the hooks of all types and Lite forms report them instead, in preorder, labelled `[l, r)`, `r` cut to `n`, and nodes of padding alone left out. An empty tree has no nodes. A node holds:
  - `LazySegmentTree`, `RollbackLazySegmentTree`: the stored product `d[k]`, in which the actions still waiting above the node are missing, and on a line `tag` below it the action `lz[k]` waiting for its children. The line is left out when the action equals `id()`; an action type without `==` always has one. A `vector` or `array` of such a type (on GCC 14 also a `pair` or `tuple`) claims an `==` that does not compile, so `Debug::tree` and `Debug::dot` of a tree with these actions do not compile either; give the type an `==`.
  - `DualSegmentTree`: the stored action `lz[k]`; an element's action is the composition of those from the root down to its leaf.
  - `CommutativeDualSegmentTree`: the same. Its `2n` slots form several trees when `n` is no power of two: a forest, with one root for each node an action on `[0, n)` touches. Slots whose leaves are no range of positions never hold an action and are left out.
  - `StarrySkyTree`: `prod(l, r)`, since the stored `t[k]` is only a difference. O(n * log(n)) in all, O(n) for the others.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `LazySegmentTree::LazySegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `LazySegmentTree::rollback`
  - Guard, `while (snapshot() > max(t, 0))`: with `NDEBUG` a negative `t` stops at the empty log instead of popping it.
- `LazySegmentTree::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `LazySegmentTree::minLeft`
  - Guard, `r = std::clamp(r, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `DualSegmentTree::DualSegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, lz.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `CommutativeDualSegmentTree::CommutativeDualSegmentTree`
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: with `NDEBUG` it keeps the build within `2^30` nodes for any size.
  - Guard, `std::copy_n(v.begin(), n, lz.begin() + n)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `StarrySkyTree::add`
  - Guard, `if (l >= r) { return; }`: with `NDEBUG` a reversed range counts as empty, so that it changes no element.
- `StarrySkyTree::prod`
  - Guard, `if (l >= r) { return M::e(); }`: with `NDEBUG` a reversed range counts as empty, whose product is `M::e()`.
- `StarrySkyTree::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `StarrySkyTree::minLeft`
  - Guard, `r = std::clamp(r, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `StarrySkyTree::checkedSize`
  - Guard, `return int(std::clamp<lng>(n, 0, MAX_SIZE))`: with `NDEBUG` a size outside the domain is clamped.
- `LazySegmentTreeLite::LazySegmentTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `LazySegmentTreeLite::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.
- `RollbackLazySegmentTreeLite::RollbackLazySegmentTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, d.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `RollbackLazySegmentTreeLite::rollback`
  - Guard, `for (; snapshot() > max(t, 0); his.pop_back())`: with `NDEBUG` a negative `t` stops at the empty log.
- `StarrySkyTreeLite::StarrySkyTreeLite`
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: with `NDEBUG` an oversized vector is cut to `2^29` elements, so `base` cannot overflow.
  - Guard, `std::copy_n(v.begin(), n, t.begin() + base)`: with `NDEBUG` an oversized vector is copied only as far as the tree reaches.
- `StarrySkyTreeLite::add`
  - Guard, `if (l >= r) { return; }`: with `NDEBUG` a reversed range counts as empty, so that it changes no element.
- `StarrySkyTreeLite::prod`
  - Guard, `if (l >= r) { return std::numeric_limits<T>::max(); }`: with `NDEBUG` a reversed range counts as empty, whose product is the numeric maximum.
- `StarrySkyTreeLite::maxRight`
  - Guard, `l = std::clamp(l, 0, n)`: with `NDEBUG` a start outside `[0, n]` is moved to its nearer end, so the climb ends.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.cpp`, entry `012-lazysegmenttree_tester.py` (driver `_00_contest_runner.py`, three builds, 77 assertion probes). Row 00's tester also runs every acted preset through `LazySegmentTree`. The oracle is a plain vector evaluated by loops, independent of `op` and `mapping`, unless stated.

| Operation | Test | Oracle |
|---|---|---|
| LazySegmentTree: every operation of the row but the constructors by size and `<<` | `lazy <Preset>` | `RangeAddRangeSum`, `RangeAssignRangeComposite` (noncommutative), `RangeAffineRangeSumMinMaxIndex` (index-aware leaves) and a stateful affine sum modulo a runtime modulus. All ranges after every step for `n <= 17`; sizes 0–100 (257 in stress); searches with monotone thresholds against scans; folds on fresh copies, at most `2 * (lg + 1)` act calls each. `foldOps` counts `op` calls: none |
| LazySegmentTree, RollbackLazySegmentTree and both lazy Lite forms, one template | `history` | The four presets (the composite over `mint` and `mintmini`), `RangeAddRangeMin` (scalar) and `RangeFlipRangeInversion` (`F = bool`). `combine` with random elements (with `e()` where a real one would change the leaf's length). Every range is asked on a copy or a state rolled back, so pending actions stay in the tree; at most `3 * lg + 4` predicate calls a search; `values()` through a const reference, leaving the arrays unchanged. The Lite forms take capturing lambdas with every template argument deduced, and the default function pointers |
| `snapshot`, `rollback` | `history`, `edges` | Random nested snapshots against saved vectors; the log grows by at most `1 + 4 * lg` an operation; `rollback(0)` equals a fresh build node by node |
| DualSegmentTree, CommutativeDualSegmentTree | `dual`, `dualHistory` | Over `mint` and `mintmini`: per-point affine pairs composed in order, per-point sums, flips: point and range `apply`, `set`, `get`, `get(p, x)`, `values`; every `n` from 0 to 40 (9 in quick) |
| StarrySkyTree with `Min`, `Max`, `MinIndex` and `MaxIndex`, StarrySkyTreeLite | `starryHistory` | The indexed trees take the same steps as the plain ones, against the leftmost position a scan finds. Searches with thresholds and with "differs from the extreme"; every operation and both constructors on `int`, values in `[-5, 5]`, `[-2^30, 2^30 - 1]`, `[0, INT_MAX]` and `[-INT_MAX, 0]` with both ends drawn; `n` 0 to 100, every range and search start for `n <= 17` |
| `<<`, `debugView` | `printing` | Literal texts for every full type; the Lite forms have no `<<` |
| `debugView` where nodes are drawn | `printing`, `history`, `dualHistory`, `starryHistory` | Literal nodes for every type but the indexed starry sky trees. On random histories, every depth and label against halving the range, and each value against the plain vector: a lazy node after the tags above it act on it, a dual leaf as the composition of its path, a starry node as the extreme of its range (also with its index). The roots of the commutative tree are the slots an action on `[0, n)` changes |
| Empty tree, constructors by size, copy and move, folds that push one boundary | `edges` | Direct values |
| Preconditions with assertions | `--invalid` | 77 probes over all seven types |
| Preconditions under `NDEBUG` | `bounded` | `add` and `prod` with `l > r` on both starry sky trees; search starts -100, -1, `n + 1` and `n + 100` under a predicate always true and always false, for `n` 0, 1, 2 and 5; Sizes -5, `2^30 + 1` and `INT_MAX`, `rollback(-1)` and `rollback(INT_MAX)`; in full mode vectors past `2^29`. The vector constructors of `StarrySkyTree` and `StarrySkyTreeLite` have no such run, since theirs needs over 1.5 GB: the full type's clamp is `checkedSize`, tested by size, and the Lite form's is the line the other Lite forms run |

## Commands and Results

2026-12-25 (DS05 follow-up 1, landed with C01), Linux 7.3 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14; the runner's optimized, checked and ASan/UBSan builds.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 55,217,792 checks in the optimized build and 55,217,367 in the others, 77 assertion probes, MEMORY peak 3092 MB |
| full, GCC 14.4.1 (floor) | PASS, the same counts, MEMORY peak 3106 MB |
| stress | PASS, 184,409,197 checks in the optimized build and 184,408,772 in the others, MEMORY peak 1988 MB |
| integration | PASS, 236 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace; MEMORY peak 7433 MB |
| Quick mode of the other testers that include a target | all passed |
| Extraction of every operation and of the tester, Lite forms, migration, validator, braces, workspace | all passed |
| `07-checks.py C01` | one run of all 230 stages passed 228; the other two test tools of the repository (a fixture without the second template, the length of the `/finish` skill) and passed once both were fixed |

```bash
python3 '96-Local Testing/07-checks.py' C01
python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode stress --seed 1
python3 '96-Local Testing/02-integration.py'
```

Coverage run (2026-12-25, header blob `105b956dffea`; `05-testing.md`, Coverage), the stage `012-lazysegmenttree coverage` of that run:

Coverage run (2026-12-25, lite blob `cb6fd36712e4`), the same stage, for `012-lazysegmenttree_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 308 lines with a counter in 2 builds, 1 never executed; no function body without a counter; Lite: 198 lines, none never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/012-lazysegmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 153 branches, 31 with an outcome never taken; Lite: 101 branches, 16
```

- Line never executed: 434 (`StarrySkyTree::val`). Every operation calls it, but g++ folds it into its callers, so gcov records no count there (a code placement the compiler decides); Clang recorded 2.27 million calls in quick mode (seed 1, 2026-12-23).
- Branch outcomes never taken: the failure paths of the assertions alone, in the header on lines 24, 36, 52, 54, 55, 57, 69, 79, 90, 102, 115, 132, 168, 204, 214, 226, 227, 229, 253, 272, 281, 294, 303, 305, 328, 348, 360, 373, 386, 403 and 432, in the Lite form on lines 20, 27, 37, 42, 53, 65, 122, 129, 142, 147, 159, 166, 212, 228, 241 and 253.

The move of 2026-12-23 (SUP51), the stage `012-lazysegmenttree moved`:

Machine code (2026-12-23, header blob `2c83fabad17d`, base blob `a9baf586f2ac`): identical against 1ceac4634c98, 3 builds, 3527 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Is `StarrySkyTree` Faster Than the Lazy Tree?

Driver `012-lazysegmenttree_benchmark.py` with `012-lazysegmenttree_benchmark.cpp`, 2026-12-23, with the machine reserved (`_00_memory_cap.py --alone`): 10^6 operations, half range `add` and half `prod` on random ranges, `lng` values, build included, seed 20261222, median of 5 interleaved passes without a warm-up, equal answer checksums in each table, GNU++20 `-O2 -DNDEBUG`, GCC 16.2.1, Intel Core i9-11900H, MEMORY peak 337 MB.

The range minimum. "Differences" is a point-update tree over the array's differences, as in maspypy `range_add_range_min.hpp`.

| n | `StarrySkyTree` | Differences | `LazySegmentTree<RangeAddRangeMin<lng>>` |
|---|---|---|---|
| 1,000 | 87.4 ms | 77.0 ms | 134.0 ms |
| 200,000 | 126.8 ms | 117.0 ms | 213.1 ms |
| 1,000,000 | 158.9 ms | 209.5 ms | 333.7 ms |

**Conclusion:** `StarrySkyTree` takes 48% to 65% of the lazy tree's time, which is why the row keeps it. The tree of differences is 12% faster at 1,000 points, 8% faster at 200,000 and 32% slower at 1,000,000; it stays out ([00-notes.md](00-notes.md#ds04-ds05-ds06-and-ds47-2026-10-08)).

### What Does the Leftmost Index Cost?

The driver, the date, and the conditions are those of the first question.

The range minimum with its leftmost index: stored in the nodes, found by `maxRight` after the plain `prod`, or on the lazy tree.

| n | `StarrySkyTree<lng, MinIndex<lng>>` | `StarrySkyTree<lng>`, `prod` then `maxRight` | `LazySegmentTree<RangeAddRangeMinIndex<lng>>` |
|---|---|---|---|
| 1,000 | 122.3 ms | 115.6 ms | 169.0 ms |
| 200,000 | 204.2 ms | 180.3 ms | 293.3 ms |
| 1,000,000 | 312.3 ms | 260.0 ms | 452.8 ms |

**Conclusion:** The stored index takes 69% to 72% of the lazy tree's time. The search on the plain tree, whose nodes are half as wide, takes 5% to 17% less than the stored index: `x = t.prod(l, r)`, then `t.maxRight(l, [&](lng y) { return y > x; })`, for a nonempty range whose minimum is below the numeric maximum.

The move of 2026-12-24 (SUP51), the stage `012-lazysegmenttree moved`; since then only the `debugView` hooks have changed:

Machine code (2026-12-24, header blob `c25955c26954`, base blob `2c83fabad17d`): identical against 2b2b72bd86e9, 3 builds, 3527 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `7d9ea7ebb1b0`, base blob `7f2dd996b658`): identical against 2b2b72bd86e9, 3 builds, 3527 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

| Source | Use |
|---|---|
| AtCoder Library lazysegtree (https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html) | Iterative algorithm, `max_right`/`min_left` semantics. ACL is CC0. |
| maspypy `lazy_segtree.hpp`, `dual_segtree.hpp` | `get_all` (`values`), dual `set`. |
| OI Wiki segment tree (https://oi-wiki.org/ds/seg/) | Lazy propagation reference. |
| hitonanode `range-add-range-min.hpp`, maspypy `rollback_lazy_segtree.hpp` (`95-Resources/14-Web Pages/057-github_hitonanode_segmenttree_range_add_range_min-range_add_range_min.hpp`, `057-github_maspypy_ds_segtree_rollback_lazy_segtree-rollback_lazy_segtree.hpp`) | `StarrySkyTree` add, get and prod; the operations of the rollback tree and its snapshot unit. |
| maspypy `range_add_range_min.hpp` (`95-Resources/14-Web Pages/083-github_maspypy_ds_rmq_range_add_range_min-range_add_range_min.hpp`) | `StarrySkyTree` set, combine, allProd, values and searches; the difference tree of the benchmark. |
| maspypy `range_add_range_minidx.hpp` (`95-Resources/14-Web Pages/083-github_maspypy_ds_rmq_range_add_range_minidx-range_add_range_minidx.hpp`) | The minimum with its leftmost index: `prod`, `prod_all`, `-1` for an empty range. |

Fetch dates and URLs: [00-sources.md](00-sources.md) (the 2026-10-08 and 2026-12-22 sections, and the 2026-10-18 section for the folds).

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): lazy segtree, lazy propagation; Library Checker `range_affine_range_sum`, `range_set_range_composite`; 线段树基础, 懒标记线段树, 懒标记, 懒惰标记, 延迟标记, 区间修改区间查询, 区间加区间和, 区间修改单点查询, 区间仿射, 标记永久化; starry sky tree, range add range min, `Range_Add_Range_Min` (maspypy), `range_add_range_min` (hitonanode), non-propagating segment tree, `Range_Add_Range_MinIdx` (maspypy); `Rollback_Lazy_SegTree` (maspypy), undo; `multiply` (maspypy) for `combine`; dual segment tree, 对偶线段树.

## History

- 2026-10-08: DS05 first verification; legacy `SegTree` replaced.
- 2026-10-08: independent review (DS05), 1 finding fixed.
- 2026-10-08: DS05 re-audit (second session), 1 finding fixed; full (seed 20261008) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-17: DS05 monoid pass: the trees store their acted monoid; full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1434/1437/1434 MB.
- 2026-10-18: presets moved to row 00 and their tests to its tester; full (seed 20261018) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 540/558/540 MB.
- 2026-10-18: `fold` and `foldRight` added, boundary pushes shared in `pushBounds`; independent review, 5 findings fixed (two test gaps, three document corrections); full (seed 20261018) on g++ and g++-14, stress (seed 7) and integration passed, MEMORY peak 671/720/888 MB.
- 2026-10-27: DS23 (user decision 2026-10-27 to edit row 00): defaulted `operator==` on `AffineComposite<T>::S`; full (seed 20261027) on g++ and g++-14 passed for rows 00 and 12, MEMORY peak 678/716 MB (row 12).
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide full, quick and stress runs (seed 42) passed.
- 2026-12-23: DS05: `RollbackLazySegmentTree`, both dual trees' `get(p, x)`, `StarrySkyTree`, `combine`, the missing constructors and accessors, printing and the Lite forms; independent review of rows 00 and 12 (11 findings, 3 of them wrong answers, all fixed); full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2418/2442/1313 MB.
- 2026-12-23: `/finish DS05`: second full review (11 findings over rows 00 and 12, 3 of them wrong answers at the ends of a domain) and a review of the fixes (8 findings), all fixed; `StarrySkyTree` with its leftmost index (user decision 2026-12-23); full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2446/2497/1559 MB.
- 2026-12-23: SUP51: group labels in `LazySegmentTree`, the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents). No code changed, and the Lite form is unchanged. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 155 items and failed 5, with all tasks right; the second read the 16 changed items and failed none; the last read 5 later changes and failed none. After the final review of the same day, a new reader read the 26 changed items and failed 2; the last one read 2 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
- 2026-12-25: DS05 follow-up 1 (user decision 2026-12-24), done with C01: the hooks of all types and Lite forms report the nodes to `Debug::tree` and `Debug::dot`, a waiting action on a line `tag`; no operation changed. Independent review; its finding here, a container of an action type without `==`, is under Printing. All final checks passed on g++ and g++-14, with the stress and coverage runs.
