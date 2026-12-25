# 006-sqrt_decomposition.hpp

## Overview

This header has five structs that cut a list into blocks of about √n elements. Most of them store a result for each block. So a call for a range looks only at the whole blocks inside the range and at the single elements at its two ends. This takes about √n steps, and is called square root decomposition. It is slower than a tree, but it can answer questions that a tree cannot. For a sum or a minimum of a range, use [`SegmentTree`](003-segmenttree.md), or [`LazySegmentTree`](012-lazysegmenttree.md) if whole ranges change.

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

In the row for `BlockDecomp`, `Block` is a struct that you write, and `block` is an object of it. The 0 lets the struct choose the length of the blocks.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Change single elements, and find the minimum of a range, with very little code</td><td><code>SqrtDecomp&lt;Min&lt;int&gt;&gt; t(a)</code><br><code>t.set(i, x)</code><br><code>t.prod(l, r)</code></td><td class=mid><a href="#sqrtdecomp">SqrtDecomp</a></td></tr>
<tr><td>Add to, multiply, or replace a whole range, and find the sum of a range</td><td><code>SqrtRangeSum&lt;lng&gt; s(b)</code><br><code>s.add(l, r, x)</code><br><code>s.sum(l, r)</code></td><td class=mid><a href="#sqrtrangesum">SqrtRangeSum</a></td></tr>
<tr><td>Add to or replace a whole range, and count the elements of a range less than <code>x</code></td><td><code>SortedBlocks&lt;int&gt; c(a)</code><br><code>c.add(l, r, x)</code><br><code>c.countLess(l, r, x)</code></td><td class=mid><a href="#sortedblocks">SortedBlocks</a></td></tr>
<tr><td>Write the code for a block yourself, for questions that no other struct answers</td><td><code>BlockDecomp&lt;Block, Min&lt;int&gt;&gt; d(n, 0, block)</code><br><code>d.apply(l, r, x)</code><br><code>d.prod(l, r)</code></td><td class=mid><a href="#blockdecomp">BlockDecomp</a></td></tr>
<tr><td>Insert and erase elements at any position</td><td><code>BlockList&lt;int&gt; f(a)</code><br><code>f.insert(i, x)</code><br><code>f.erase(i)</code></td><td class=mid><a href="#blocklist">BlockList</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/006-sqrt_decomposition.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### SqrtDecomp

```cpp
// Include one more header. It holds `Min`, `Sum`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Build the structure from a list. The operation `Min` makes it find the smallest element.
vector<int> a = {5, 2, 7, 3, 6};
SqrtDecomp<Min<int>> t(a);

// Find the smallest element at the positions 1, 2, and 3.
t.prod(1, 4);    // = 2

// Replace the element at position 1 by 8, which gives 5, 8, 7, 3, 6.
t.set(1, 8);
t.get(1);        // = 8

// Combine the element at position 2, which is 7, with 4. The smaller one, 4, takes its place.
t.apply(2, 4);
t.values();      // = {5, 8, 4, 3, 6}

// Replace the whole list by 9, 1. Find its smallest element.
t.rebuild({9, 1});
t.prod(0, 2);    // = 1
```

#### SqrtRangeSum

```cpp
// Build the structure from a list. Find the sum of the positions 1, 2, and 3.
vector<lng> b = {5, 2, 7, 3, 6};
SqrtRangeSum<lng> s(b);
s.sum(1, 4);    // = 12

// Add 10 to the first three elements. Then replace the last two elements by 1.
s.add(0, 3, 10);
s.assign(3, 5, 1);
s.values();     // = {15, 12, 17, 1, 1}

// Multiply the first two elements by 2. Then replace each x of the other three by 3 * x + 1.
s.multiply(0, 2, 2);
s.affine(2, 5, 3, 1);
s.values();     // = {30, 24, 52, 4, 4}

// Replace the element at position 0 by 9.
s.set(0, 9);
s.get(0);       // = 9
```

#### SortedBlocks

```cpp
// Build the structure from the list 5, 2, 7, 3, 6.
// In the range [0, 5), count the number of elements that are less than 5.
SortedBlocks<int> c(a);
c.countLess(0, 5, 5);       // = 2

// Count the number of elements that are at most 5.
c.countLeq(0, 5, 5);        // = 3

// Count the number of elements that are greater than 5.
c.countGreater(0, 5, 5);    // = 2

// Count the number of elements that are at least 5.
c.countGeq(0, 5, 5);        // = 3

// Count the number of elements that are equal to 5.
c.countEqual(0, 5, 5);      // = 1
```

```cpp
// Add 1 to the first three elements. Then replace the last two elements by 4.
c.add(0, 3, 1);
c.assign(3, 5, 4);
c.values();                  // = {6, 3, 8, 4, 4}
c.get(0);                    // = 6

// Find the greatest element of the range [0, 5) that is less than 6.
// The result says whether there is one, and `best` receives it.
int best = 0;
c.maxLess(0, 5, 6, best);    // = true
best;                        // = 4
```

#### BlockDecomp

```cpp
// Write a struct for one block. It can add a number to its elements, and it finds the minimum.
// `list` points to the whole list, and the block has the positions `from` to `to - 1`.
struct AddMin {
    vector<int> *list;
    int from = 0, to = 0, added = 0, low = 0;
    int find(int l, int r) { return *std::min_element(list->begin() + l, list->begin() + r); }
    void build(int l, int r) { from = l; to = r; low = find(l, r); }
    void updateAll(int x) { added += x; }
    void updatePart(int l, int r, int x) {
        for (int i = l; i < r; ++i) { (*list)[i] += x; }
        low = find(from, to);}
    int queryAll() { return low + added; }
    int queryPart(int l, int r) { return find(l, r) + added; }
};

// Cut the list 5, 2, 7, 3, 6 into such blocks. The arguments are the length of the list,
// the length of a block, where 0 means the usual one, and a block to copy.
vector<int> list = a;
BlockDecomp<AddMin, Min<int>> d(5, 0, AddMin{&list});

// Find the minimum of the whole list. `Min<int>` combines the results of the blocks.
d.prod(0, 5);    // = 2

// Add 10 to the first three elements, which gives 15, 12, 17. Find the smallest of them.
d.apply(0, 3, 10);
d.prod(0, 3);    // = 12
```

#### BlockList

```cpp
// Build the structure from the list 5, 2, 7, 3, 6. Insert 9 before the element at position 1.
// The list is now 5, 9, 2, 7, 3, 6.
BlockList<int> f(a);
f.insert(1, 9);
f.at(1);     // = 9
f.at(2);     // = 2

// Erase the element at position 3, and replace the one at position 0 by 8.
// The list is now 8, 9, 2, 3, 6.
f.erase(3);
f.at(0) = 8;
f.at(3);     // = 3

// Count the number of elements.
f.size();    // = 5
```

### Good to Know

The most important points come first.

- **Large numbers:** `SqrtRangeSum` and `SortedBlocks` join the changes of a block into one. So the sums and products of the changes must fit the type `T` too, even if all elements are 0.
- **Valid positions:** a position must be inside the list of length `n`, and a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`.
- **Old references:** `f.at(i)` returns a reference, so you can write to it. Do not use it after the next `insert` or `erase`.
- **Your own block:** a `BlockDecomp` needs a struct with the functions `build`, `updateAll`, `updatePart`, `queryAll`, and `queryPart`. These functions get positions in the whole list, not in the block.
- **Block length:** you can choose it with the second argument, as in `SqrtDecomp<Min<int>> t(a, 300)`. Without it, the struct chooses a good length.
- **Printing:** `cout << s` writes the elements, separated by spaces. A `BlockDecomp` can only be printed if your block has a `<<`.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Amortized:** the average over all calls, so a single call can take longer.

**Names in the Calls:**

- **`M`:** the operation, such as `Min<int>`
- **`S`:** the type of the elements that `M` combines, such as `int`
- **`T`:** the type of the elements, such as `lng`

**Symbols in the Last Column:**

- ***k*:** the length of a block. Usually, it is about √*n*, and for `SortedBlocks` about √(*n* log *n*)
- ***n*:** the length of the list

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="e8ca7d2c"><th rowspan="9">SqrtDecomp</th><td><code>SqrtDecomp&lt;M&gt; t(n)</code></td><td>A list of <code>n</code> neutral values, such as zeros for <code>Sum</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="e8ca7d2c"><td><code>SqrtDecomp&lt;M&gt; t(a)</code></td><td>A list with the elements of <code>a</code><br><span class="more">Use it when single elements change</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="e8ca7d2c"><td><code>SqrtDecomp&lt;M&gt; t{x, y, z}</code></td><td>A list with exactly the elements between the braces</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="ee1ac837" data-bound="S; M"><td><code>t.rebuild(a)</code><br><code class="more">void</code></td><td>Replaces the whole list by <code>a</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="4044b2cb"><td><code>t.get(i)</code><br><code class="more">const S &amp;</code></td><td>The element at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="72f3b745"><td><code>t.values()</code><br><code class="more">vector&lt;S&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="be1fe422" data-bound="U; O(1)"><td><code>t.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1b0abd99" data-bound="U; O(1)"><td><code>t.apply(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by the element combined with <code>x</code></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7cc10e48" data-bound="Q; O(1)"><td><code>t.prod(l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code>, combined from left to right</td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7cd6e4e8"><th rowspan="11">SqrtRangeSum</th><td><code>SqrtRangeSum&lt;T&gt; s(n)</code></td><td>A list of <code>n</code> zeros</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="7cd6e4e8"><td><code>SqrtRangeSum&lt;T&gt; s(b)</code></td><td>A list with the elements of <code>b</code><br><span class="more">Use it when whole ranges change, and you need sums</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="7cd6e4e8"><td><code>SqrtRangeSum&lt;T&gt; s{x, y, z}</code></td><td>A list with exactly the elements between the braces</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="39b279a4"><td><code>s.get(i)</code><br><code class="more">T</code></td><td>The element at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="14da1706"><td><code>s.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="05332256" data-bound="O(k); O(1)"><td><code>s.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3e007faa" data-bound="U; O(1); m -&gt; k"><td><code>s.add(l, r, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to each element of the range <code>[l, r)</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="50ee992f" data-bound="U; O(1); m -&gt; k"><td><code>s.assign(l, r, x)</code><br><code class="more">void</code></td><td>Replaces each element of the range <code>[l, r)</code> by <code>x</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b3a08419" data-bound="U; O(1); m -&gt; k"><td><code>s.multiply(l, r, x)</code><br><code class="more">void</code></td><td>Multiplies each element of the range <code>[l, r)</code> by <code>x</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f7db1851" data-bound="U; O(1); m -&gt; k"><td><code>s.affine(l, r, p, q)</code><br><code class="more">void</code></td><td>Replaces each element <code>x</code> at the positions <code>l</code> to <code>r - 1</code> by <code>p * x + q</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="637a7ccd" data-bound="Q; O(1); m -&gt; k"><td><code>s.sum(l, r)</code><br><code class="more">T</code></td><td>The sum of the range <code>[l, r)</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="88184c9e"><th rowspan="11">SortedBlocks</th><td><code>SortedBlocks&lt;T&gt; c(a)</code></td><td>A list with the elements of <code>a</code><br><span class="more">Use it when whole ranges change, and you compare elements with a number</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="ec68dd3c"><td><code>c.get(i)</code><br><code class="more">T</code></td><td>The element at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2b4abab6"><td><code>c.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="637372f1" data-bound="U; O(k)"><td><code>c.add(l, r, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to each element of the range <code>[l, r)</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="8ba67a10" data-bound="U; O(k)"><td><code>c.assign(l, r, x)</code><br><code class="more">void</code></td><td>Replaces each element of the range <code>[l, r)</code> by <code>x</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="60d24670" data-bound="Q; O(1)"><td><code>c.countLess(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are less than <code>x</code></td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d987348e" data-bound="Q; O(1)"><td><code>c.countLeq(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are at most <code>x</code></td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="38d92c12" data-bound="Q; O(1)"><td><code>c.countGeq(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are at least <code>x</code></td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="09523bc9" data-bound="Q; O(1)"><td><code>c.countGreater(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are greater than <code>x</code></td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a3e935c2" data-bound="Q; O(1)"><td><code>c.countEqual(l, r, x)</code><br><code class="more">int</code></td><td>The number of elements of the range <code>[l, r)</code> that are equal to <code>x</code></td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e65874d4" data-bound="Q; O(1)"><td><code>c.maxLess(l, r, x, best)</code><br><code class="more">bool</code></td><td>Writes the greatest element of the range <code>[l, r)</code> that is less than <code>x</code> into <code>best</code><br><code>true</code> if there is one. Otherwise <code>false</code>, and <code>best</code> does not change</td><td class=time>O(<i>k</i> + (<i>n</i> / <i>k</i>) log&nbsp;<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="47f4b13b"><th rowspan="3">BlockDecomp</th><td><code>BlockDecomp&lt;Block, M&gt; d(n, 0, block)</code></td><td>Cuts a list of <code>n</code> elements into blocks, and each block starts as a copy of <code>block</code><br>Calls <code>build(l, r)</code> for each block, where <code>[l, r)</code> is its range<br>The times of <code>BlockDecomp</code> count each call of your functions as one step<br><span class="more">Use it when no other struct answers your question</span></td><td class=time>O(<i>n</i> / <i>k</i> + 1)<br><span class="more">O(<i>n</i> / <i>k</i> + 1)</span></td></tr>
<tr data-seen="c5d0f044" data-bound="U; O(1)"><td><code>d.apply(l, r, x)</code><br><code class="more">void</code></td><td>Changes the range <code>[l, r)</code><br>Calls <code>updateAll(x)</code> for each block inside the range<br>Calls <code>updatePart(from, to, x)</code> for a block that is only partly inside the range</td><td class=time>O(<i>n</i> / <i>k</i> + 1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f1508519" data-bound="Q; O(1)"><td><code>d.prod(l, r)</code><br><code class="more">S</code></td><td>The results of all blocks in the range <code>[l, r)</code>, combined with <code>M</code> from left to right<br>Calls <code>queryAll()</code> for each block inside the range<br>Calls <code>queryPart(from, to)</code> for a block that is only partly inside the range</td><td class=time>O(<i>n</i> / <i>k</i> + 1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bc1493c8"><th rowspan="5">BlockList</th><td><code>BlockList&lt;T&gt; f(a)</code></td><td>A list with the elements of <code>a</code><br><span class="more">Use it when you insert and erase elements in the middle of the list</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="55b6056e" data-bound="O(1); O(1)"><td><code>f.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ac289c21" data-bound="Q; O(1)" data-type="T &amp;"><td><code>f.at(i)</code><br><code class="more">T &amp;</code></td><td>The element at position <code>i</code>, which you can also change</td><td class=time>O(<i>n</i> / <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a4a352f6" data-bound="O(k + n / k) amortized; O(n)"><td><code>f.insert(i, x)</code><br><code class="more">void</code></td><td>Inserts <code>x</code> before the element at position <code>i</code>, or at the end if <code>i</code> is the length</td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)&nbsp;amortized<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="6a6c8754" data-bound="O(k + n / k) amortized; O(n)"><td><code>f.erase(i)</code><br><code class="more">void</code></td><td>Removes the element at position <code>i</code></td><td class=time>O(<i>k</i> + <i>n</i> / <i>k</i>)&nbsp;amortized<br><span class="more">O(<i>n</i>)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`006-sqrt_decomposition.hpp`](<../006-sqrt_decomposition.hpp>).
3. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
4. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>SqrtDecomp</code></td><td><ol><li><code>SqrtDecomp</code> <span class="more">7–54</span></li></ol></td></tr>
<tr><td><code>SqrtRangeSum</code></td><td><ol><li><code>SqrtRangeSum</code> <span class="more">58–126</span></li></ol></td></tr>
<tr><td><code>SortedBlocks</code></td><td><ol><li><code>SortedBlocks</code> <span class="more">130–217</span></li></ol></td></tr>
<tr><td><code>BlockDecomp</code></td><td><ol><li><code>BlockDecomp</code> <span class="more">221–255</span></li></ol></td></tr>
<tr><td><code>BlockList</code></td><td><ol><li><code>BlockList</code> <span class="more">259–323</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS02. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Mo (row 23) and the sqrt tree (row 34) are separate rows.
- `SqrtDecomp` `maxRight`/`minLeft` and monoid range actions are left out, since the segment trees of rows 03 and 12 give them a better bound ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)); `SqrtRangeSum` and `BlockDecomp` carry the range actions.
- `BlockList` set, reverse, split and merge are left out: `at` returns a mutable reference, and sequence split, merge and reverse are rows 19 and 20 ([00-notes.md](00-notes.md#ds02-sweep-2026-11-12)).

### Violated Preconditions

Public operations check their ranges once at entry. Under `NDEBUG` a violated size or range stays bounded (`03-cpp.md`, Toolchain and Judges) through the guards under Internals; the result is then meaningless.

### SqrtDecomp

- **Input:**
  - `M` is a monoid (`S`, associative `op`, two-sided identity `e`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract), kept as `m` and passed last as `mon = {}` (`SqrtDecomp(N = 0, B = 0, mon = {})`, `SqrtDecomp(vector<S>, B = 0, mon = {})`); left-to-right operand order is kept.
  - `0 <= n <= INT_MAX`, points are zero-based, ranges half-open, and an empty product returns `e()`.
  - `B = 0` picks the block width `width = max(1, floor(sqrt(n)))` (the field is `width` because `m` is the monoid); a positive `B` is the width. The size and vector constructors are `explicit`; the braced-list constructor is not, so a braced list always means values.
- **Fields:** Public state must not be edited directly.
- **Methods:**
  - `rebuild(a, B)` replaces every point and picks a fresh width in O(n), keeping the stored monoid, so it also works when the monoid is not assignable (a capturing lambda through `Monoid`).
  - `get` is O(1) (by value for `S = bool`, through `vector<S>::const_reference`), `values` copies in O(n), and `set` and `apply` rebuild one block in O(width). `apply(i, x)` sets `v[i] = op(v[i], x)`. `prod` is O(width + n / width).
- **Cost:**
  - Costs count `op` calls and `S` copies as O(1). A generic point update rebuilds its block in O(B); a query is O(B + n/B). Build and materialization are O(n), storage O(n + 1).
  - The default sqrt width balances B + n/B analytically, and callers can tune B for their workloads; no universally fastest width is claimed. Generic monoid point updates remain O(B); the scalar affine specialization covers the further range operations.
- **Algorithm:** The protected helper `pull(bi)` recomputes block `bi` from `v`, without a bounds check.
- **Why It Works:** Blocks store ordered folds; a query concatenates full blocks and at most two tails.

### SqrtRangeSum

- **Input:** `T` is a commutative ring with `T(0)`, `T(1)`, `T(length)`, `+`, `*` and `==`; every intermediate, including pending tags, must fit `T` unless `T` is modular. Points, ranges and block widths match `SqrtDecomp`.
- **Methods:**
  - `affine(l, r, a, b)` maps each x to `a * x + b`. New tags compose after pending ones: `(a, b)` after `(c, d)` is `(a * c, a * d + b)`. Assignment uses `a = 0` and needs no inverse; `add`, `assign`, `multiply` and `set` are affine special cases.
  - `get` is O(1); `values` is O(n) and leaves tags intact.
- **Cost:** Scalar range update and query are O(B + n/B), point get O(1), point set O(B).
- **Algorithm:**
  - The scalar affine sum maps s to `a*s + b*length` and composes new tags after old ones; partial mutations push old tags and then rebuild, while reads apply tags without mutation.
  - The protected helpers `apply(bi, a, b)` (a tag on a whole block), `push` and `pull` are unchecked block helpers; `pull` requires the block's tags to be pushed already.

### SortedBlocks

- **Input:**
  - `SortedBlocks<T>(a = {}, B = 0)` needs from `T` only `T(0)`, copies, `+` and a strict total order `<` that `+` preserves (`y < z` implies `y + x < z + x`, which the merge of shifted runs and the tagged `partition_point` rely on); no `+=` and no default constructor.
  - Every current value must fit `T`, and so must each block's pending add, the sum of the full-block adds since the block's last partial update (as for `SqrtRangeSum`'s tags): `{LLONG_MIN + 5}` with width 1 under `add(0, 1, LLONG_MAX)` then `add(0, 1, LLONG_MAX - 10)` keeps representable values but overflows the tag.
  - Points are zero-based and ranges half-open (asserted); empty ranges are allowed (counts 0, `maxLess` false).
- **Methods:**
  - `countLess(l, r, x)` counts values `< x` and `countLeq` values with `!(x < value)`; the derived counts `countGeq = (r - l) - countLess`, `countGreater = (r - l) - countLeq` and `countEqual = countLeq - countLess` take the same ranges and cost.
  - `maxLess(l, r, x, res)` returns false and leaves `res` unchanged when no value is below `x`, else true with the largest such value; it takes `x` by value, so `x` and `res` may be the same object.
  - `get` is O(1), `values` O(n).
- **Cost:** `B = 0` picks the block width `k = max(1, floor(sqrt(n * log2(n + 1))))`, which balances `O(k)` partial work against `O((n / k) * log(k + 1))` full-block searches; a positive `B` is the width. No universally fastest width is claimed.
- **Algorithm:**
  - Each block keeps the raw values `v`, the sorted indices `ord`, the sorted values `s = v[ord]`, a pending add `add_tag`, and an assigned flag with `set_val`; a value is `set_val` in an assigned block and `v[i] + add_tag` otherwise. A full-block `add` adds to `set_val` or `add_tag` and a full-block `assign` sets the flag, both O(1).
  - A partial update materializes the block, changes `v[lo, hi)`, then `stable_partition`s `ord` into the unchanged and changed indices, each still sorted (an add shifts all changed values equally, an assignment makes them equal), and `inplace_merge`s them: O(k) instead of a sort.
  - A full block answers by `partition_point` over `s` with the pending add, or by one comparison when assigned.
  - The protected helpers are unchecked: `blocks(l, r, full, part)` visits the blocks of `[l, r)` left to right, calling `full(bi)` for a covered block and `part(bi, lo, hi)` for a clipped one; `first(bi, below)` is the first position of block `bi` in `s` whose tagged value fails `below`; `countBelow` counts the values of `[l, r)` that satisfy `below`; `reorder(bi, lo, hi, f)` requires `[lo, hi)` inside block `bi`, materializes the block's tags, applies `f` to `v[lo, hi)` and merges the two sorted runs in O(k).

### BlockDecomp

- **Input:**
  - `BlockDecomp<Block, M>(N = 0, B = 0, proto = {}, mon = {})` runs a caller's block policy; `B = 0` picks the width `k = max(1, floor(sqrt(n)))`. Each block is a copy of `proto` (so it may carry pointers to caller data) and then receives `build(l, r)` with its global range, in order.
  - Ranges are asserted half-open, with `N >= 0` and `B >= 0`. Block ends are computed as `start + min(k, n - start)`, so any width up to `INT_MAX` is safe.
- **Methods:**
  - `apply(l, r, x)` calls `updateAll(x)` on each fully covered block and `updatePart(l', r', x)` with the global clipped range on at most two partial blocks, left to right; `x` is any type the policy accepts.
  - `prod(l, r)` folds `queryAll()` or `queryPart(l', r')` results left to right with `m.op` from `m.e()` (monoid `M`, stored as `m`; noncommutative allowed).
  - Both methods are non-const so a policy may push tags during a query.
- **Cost:** Construction makes `ceil(n / k)` `build` calls; `apply` makes O(n / k + 1) `updateAll` calls and at most two `updatePart` calls, `prod` O(n / k + 1) `queryAll` calls and at most two `queryPart` calls. The header's bounds count each policy call as O(1); the policy owns its own costs and invariants.

### BlockList

- **Input:** `BlockList<T>(a = {}, B = 0)` stores a sequence in a vector of blocks. `T` needs only to be movable: a split erases the moved tail instead of resizing, so no default constructor is needed.
- **Fields:** The block shapes (public `blks`) are unspecified beyond the invariants below (user decision 2026-11-12).
- **Methods:** `insert(i, x)` (0 <= i <= n, n < INT_MAX) moves `x` into place, `erase(i)` (0 <= i < n) removes it, `at(i)` returns `vector<T>::reference` (or `const_reference`), so `BlockList<bool>` yields bit proxies, and `size()` is O(1).
- **Valid Until:** References from `at` are invalidated by any later `insert` or `erase`.
- **Cost:** With `B = 0` the width follows the size, `k = max(1, floor(sqrt(n)))`: when n leaves `[k^2 / 4, 4 * k^2]` every block is rebuilt in O(n) with the new width, at least about `3 * n / 4` operations after the previous rebuild, so the amortized cost is O(sqrt(n)). A positive `B` fixes `k`, and operations then cost O(k + n / k).
- **Algorithm:**
  - After every operation no block is empty, each holds at most `2 * k` elements, and each adjacent pair holds at least `k`, so there are at most `2 * n / k + 1` blocks. An insert splits an overfull block at `k`. An erase removes an emptied block, or merges the block with its left neighbour when their total drops below `k`, else with its right one; one merge restores the pair bound, because the merged block exceeds the old left part by at least one element.
  - `reshape` steps by `min(k, n - i)`, so widths up to `INT_MAX` are safe. The protected helpers: `locate(i)` returns the block and offset of position `i` (asserting `0 <= i < n`), `merge(bi)` appends block `bi + 1` to block `bi`, `refresh()` rebuilds with a new width when the adaptive condition above fires, and `reshape(a)` cuts `a` into blocks of the current width.

### Printing

- `SqrtDecomp`: `os << d` writes the `n` points in order, each through `S`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time; the `debugView` hook (`03-cpp.md`, Printing) records `v` as one sequence.
- `SqrtRangeSum`: `os << d` writes the current values (pending tags applied) in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; it reads through `get` and leaves the tags pending. The `debugView` hook records `values()` as one sequence.
- `SortedBlocks`: `os << d` writes the current values in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; the `debugView` hook records `values()` as one sequence.
- `BlockDecomp`: `os << d` writes the blocks in order, each through `Block`'s own `<<` (which a policy that is printed must define), separated by single spaces (nothing for `n = 0`); the `debugView` hook records `blks` as one sequence. Both are instantiated only when used, so a policy without `<<` still works for every other operation.
- `BlockList`: `os << d` writes the elements in order, each through `T`'s own `<<`, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; the `debugView` hook records `blks` as a sequence of blocks, so it also shows the block shapes.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `SqrtDecomp::SqrtDecomp`: the size constructor builds `N` copies of `e()`.
  - Guard, `rebuild(vector<S>(max(N, 0), m.e()), B)`: with `NDEBUG` a negative `N` builds an empty structure instead of asking for a vector of `2^64 - abs(N)` elements; with assertions on, `assert(N >= 0)` stops first.
- `SqrtDecomp::prod`: folds the partial blocks by element and the whole blocks by their products.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SqrtRangeSum::SqrtRangeSum`: the size constructor builds `N` zeros.
  - Guard, `SqrtRangeSum(vector<T>(max(N, 0), T(0)), B)`: with `NDEBUG` a negative `N` builds an empty structure instead of asking for a vector of `2^64 - abs(N)` elements; with assertions on, `assert(N >= 0)` stops first.
- `SqrtRangeSum::affine`: applies the map to whole blocks through their tags and to partial ones element by element.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SqrtRangeSum::sum`: sums the partial blocks by element and the whole blocks by their sums.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `SortedBlocks::blocks`: hands each whole block to `full` and each partial one to `part`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `BlockDecomp::apply`: applies `x` to whole blocks through `updateAll` and to partial ones through `updatePart`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.
- `BlockDecomp::prod`: folds whole blocks through `queryAll` and partial ones through `queryPart`.
  - Guard, `while (l < min(r, n))`: with `NDEBUG` an `r` past `n` ends the block loop at `n` instead of spinning at `l = n` past the last block; with assertions on, the `assert` at the operation's entry stops first, and for a valid range `min(r, n)` is `r`.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `SqrtDecomp::setUpdate(i, x)` (removed by the 2026-10-13 prune) | `set(i, x)` |
| `SqrtDecomp::opeUpdate(i, x)`, `query(l, r)` (renamed 2026-10-17) | `apply(i, x)`, `prod(l, r)` |
| `SqrtDecomp` `(id, f)` arguments, default `std::plus` (renamed 2026-10-17) | one monoid such as `Sum<lng>` |
| `SqrtRangeSum::rebuild(a, B)` (removed by the 2026-10-13 prune) | `x = SqrtRangeSum<T>(a, B)`; its body is now the vector constructor, and the size constructor delegates to it |

The legacy `SqrtDecomp` (`OLD/algorithms.cpp:1864–1966`) had invalid constructor defaults, silently clamped inclusive ranges, an unused generic lazy array with no public range mutator, and diagnostic stream output. The monoid API asserts half-open ranges and repairs construction; explicit `values` exposes the actual sequence; scalar affine blocks supply working range actions with a stated algebra. The unreachable lazy bookkeeping and the diagnostic printer stay archived, unported.

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py` runs the oracle suite `006-sqrt_decomposition_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Quick mode uses generic n <= 3, lazy n <= 2 at depth 1 and 20 trials; stress uses 400 trials.
- For the DS02 groups, quick / full and stress use: sorted exhaustive n <= 3 one step in quick (n <= 4 put the checked quick run over its 10 s bound once the derived counts joined), then as above; sorted random 10 / 60 / 240 trials; decomposition calls n <= 7 / 12, random 20 / 100 / 400; list depth 3 / 4, random 10 / 50 / 200, growth 2000 / 10^4. The suite reports named corpus groups instead of a scalar check count.

| Operation | Test | Oracle |
|---|---|---|
| `SqrtDecomp`: `get`, `values`, `set`, `apply`, `prod`, `rebuild` | generic and ordered groups | Ternary generic arrays through length 5 with widths default, 1, 2, n, n+2 and `INT_MAX` over `Sum<lng>`; concatenation and reverse concatenation through the stateful monoid `Join{backwards}` (runtime flag) against an independent lambda, with string `set` |
| `SqrtRangeSum`: `affine`, `add`, `assign`, `multiply`, `sum`, `get`, `set`, `values` | scalar exhaustive and history groups | Every length-2 affine history on small ternary arrays and every half-open range; 100 histories of 200 operations |
| Tag order, constness, value semantics, types | regression groups | Assignment/add/multiply order, pending tags, read constness, copy, move and reconstruction (the removed `rebuild` cases, including reconstruction from `values()` with pending tags), 128-bit, modular, exact dyadic and alias cases |
| `S = bool`, construction | regression groups | Bool OR payload through `Monoid{false, any}` with `get` bound to `const bool &` for widths 0–3; braced singleton and list; constructors not implicitly convertible; 21 probes |
| `SortedBlocks`: construction, width, `get`, `values`, `add`, `assign`, `countLess`, `countLeq`, `countGeq`, `countGreater`, `countEqual`, `maxLess` | `sortedExhaustive`, `sortedRandom`, `sortedExtremes`, `sortedBare` | Linear scans over a plain vector after every operation: every array n <= 3 three steps deep and n = 4–5 two steps; 60 random trials per type (int64 small and wide, exact `double`, a lexicographic struct) of 300 operations, n <= 200, widths 0..n+2 and `INT_MAX`; a `Bare` type with only `T(int)`, copies, `+` and `<` (80 histories); every count on every query, with `countGeq`, `countGreater` and `countEqual` against scans of `!(a[i] < x)`, `x < a[i]` and equivalence (a header copy with an off-by-one `countEqual` failed at once), `Bare` also at x = ±1000 beyond every value; `maxLess(l, r, y, y)` aliasing on every query; the default width against a long-double formula |
| `BlockDecomp`: construction, `apply`, `prod` | `decompCallsWith`, `decompCalls` | A recording block checked call by call (order, kind, global ranges) for every (n <= 12, B, l, r), with concatenation through `Monoid` and `Join` both ways; N near `INT_MAX` with widths 2^30 ± 1 and `INT_MAX`; a range-add range-sum block reaching caller data through a pointer in `proto` against a vector; empty N |
| `BlockList`: `insert`, `erase`, `at` (both overloads), `size`, adaptive width; `BlockList<bool>` writes through the `at` proxy and reads through the const one for widths 0–2 | `listExhaustive`, `listRandom` | A `std::vector` oracle, with the block invariants (no empty block, at most `2 * k`, adjacent pairs at least `k`) checked after every operation; depth-4 exhaustive histories; 50 random trials over `int`, `std::string` and `std::unique_ptr<int>`; growth to 10^4 and back; widths through `INT_MAX` |
| `<<`, `debugView` of all five structs | `printing` | Literal text of a small value of each: `SqrtDecomp` with a negative entry, `SqrtRangeSum` with tags pending on a full block (still pending after printing), `SortedBlocks` with an assigned block and a partial add, `BlockDecomp` over a policy that prints its global range, `BlockList<string>` after an insert (the hook's nested blocks), and the empty value of each |
| Full-block paths | `costCounts` | A counting monoid, ring and ordered type over n = 10^4 with the default width: `SqrtDecomp::prod(0, n)` within n / k + 2k + 2 `op` calls, `SqrtRangeSum::sum(0, n)` within n / k + 4k + 4 additions, `SortedBlocks::countLess(0, n, x)` within (n / k + 1)(bit_width(k) + 2) + 2k + 4 comparisons, each beside its value (a scan of every element costs about 10^4) |
| New preconditions | probes | 30 `sorted-*`, `decomp-*` and `list-*` probes for out-of-range points and ranges, positions and negative widths, among them `sorted-countgeq-reversed`, `-end`, `sorted-countgreater-reversed`, `-end`, `sorted-countequal-reversed`, `-end`, `lazy-get-past-end` and `sorted-get-past-end` (index n + 1, where only the library's own assert prints glibc's form), and `generic-max-size` (`INT_MAX + 1` packed bools under the OR monoid, 256 MiB); 60 probes in all. Full mode also builds exactly `INT_MAX` packed bools under an OR monoid whose `op` throws (the assert passes and the block fold stops at once) |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.8, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds. The count of probes and the count of extracted operations come from the runs of 2026-11-12 (DS02).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 60 probes; peak 867 MB |
| full, GCC 14.4.1 | PASS; peak 2062 MB |
| stress, one round | PASS; peak 883 MB |
| extraction `ops`, `testers`, and `lite` | PASS: 32 operations in 25 extractions; one template (`BlockDecomp`, whose `Block` is the caller's policy) has no candidate instantiation |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6
python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 20261112      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode stress --seed 7
```

Coverage run (2026-12-21, header blob `4ab1cee17cc9`; `05-testing.md`, Coverage), the stage `006-sqrt_decomposition coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 223 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/006-sqrt_decomposition_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 103 branches, 21 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 15, 20, 26, 30, 31, 34, 63, 65, 73, 82, 87, 98, 138, 150, 189, 229, 236, 243, 267, 276 and 305, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

The move of 2026-12-24 (SUP51), the stage `006-sqrt_decomposition moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `40e5bbdadd6a`, base blob `4ab1cee17cc9`): identical against 2b2b72bd86e9, 3 builds, 2644 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `0dd9fd7c7806`, base blob `40e5bbdadd6a`): identical against ed5217f1f54a, 3 builds, 2644 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

| Source | Use |
|---|---|
| [cp-algorithms: Sqrt Decomposition](https://cp-algorithms.com/data_structures/sqrt_decomposition.html) | Description, implementation and the range increment/sum block variants; the Mo section was not needed or reviewed for this header. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 27 | Block decomposition. |
| [OI Wiki: 块状数组](https://oi-wiki.org/ds/block-array/) | Range add over sorted block copies, counts below or at most a value, predecessor below x: `SortedBlocks`. |
| [Nyaan SquareRootDecomposition](https://nyaannyaan.github.io/library/data-structure/square-root-decomposition.hpp), maspypy sqrt_decomposition | Caller block policy with whole and partial update and query: `BlockDecomp`. |
| [OI Wiki: 块状链表](https://oi-wiki.org/ds/block-list/) | Block linked list and the split of an overfull block: `BlockList`. |
| [ei1333 sqrt-decomposition](https://ei1333.github.io/library/structure/others/sqrt-decomposition.hpp) | Derived counts beside `countLess`: `countGeq`, `countGreater`, `countEqual`. |

## Limits and Handoffs

None.

## Aliases

sqrt decomposition, block decomposition, block array (OI Wiki: 分块, 块状数组); 分块思想, 平方分割, 根号分块, 序列分块; sorted blocks, 块内排序, 数列分块入门, block linked list, 块状链表, sqrt block list.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit: findings 2, 3, 4, 6, 7, 10–12, 14, 16–20, 23 and 24 (of 24 package findings) addressed in this header; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-13: prune removed `SqrtDecomp::setUpdate` and `SqrtRangeSum::rebuild` (cases moved to `set` and the vector constructor); full passed on g++ and g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `opeUpdate`/`query` renamed `apply`/`prod`, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 509/520/509 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS02 added `SortedBlocks` (with `get`, `values`, `countLeq`, `maxLess`, and `countGeq`, `countGreater`, `countEqual` adopted by user decision after the review), `BlockDecomp` and `BlockList`; five defects found by the new tests fixed. The independent review's findings (`NDEBUG`-bounded block loops, `BlockList` without default construction, `reshape` overflow) were fixed. full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish`: `BlockList::at` returns `vector<T>::reference` (`BlockList<bool>` no longer compiled and its const form dangled), `locate` bounded under `NDEBUG`, the `SortedBlocks` domain comment states that `+` preserves `<`; block shapes recorded as unspecified (user decision); the `generic-max-size` probe and the largest-size build added, and a `BlockList<bool>` case covers the proxies; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: tests added: the full-block operation counts (`costCounts`), probes `lazy-get-past-end`, `sorted-get-past-end`, `generic-max-size`, the largest-size build.
- 2026-11-27: DS02 limits recheck: the scope boundaries and legacy notes moved from Limits and Handoffs to Contracts (Scope, Legacy Mapping); headers and tests unchanged.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (4 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 867 MB) and g++-14 (peak 2062 MB), one stress round (peak 883 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the six block loops that stop at `min(r, n)` and the size constructors of `SqrtRangeSum` and `SqrtDecomp` are tagged as guards, with eight items under Internals. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, the coverage run.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); in the header, functions only moved. The run tables of 2026-11-10 (SUP25) and 2026-11-12 (DS02) left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 96 items and failed 2, with all tasks right; the second read the 12 changed items and failed none. After the final review of the same day, a new reader read the 12 changed items and failed 2; the last one read 2 of them again and failed 1. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
