# 003-segmenttree.hpp

## Overview

This header keeps a list. You can change single elements, and combine the elements of any range quickly. You choose what "combine" means, such as finding the smallest element or the sum. You can also find the longest range whose result still meets a condition. If you change whole ranges at once, use [`LazySegmentTree`](012-lazysegmenttree.md) instead. If you only need sums, [`Fenwick`](002-fenwick.md) is shorter and needs less memory. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.
- **Condition `pred`:** a function that gets the result of a range, such as its sum, and returns `true` or `false`. If it returns `false` for a range, it must also return `false` for every longer range that contains this one. So a limit on the sum, such as `s <= 14`, works only if no element is negative.

### Which One to Use

This table shows the most common tasks, and the code for each. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th></tr>
<tr><td>Change single elements, and find the minimum, the sum, or a similar result of a range</td><td><code>SegmentTree&lt;Min&lt;int&gt;&gt; t(a)</code><br><code>t.set(i, x)</code><br><code>t.prod(l, r)</code></td></tr>
<tr><td>Find the first element from position <code>l</code> on that is at least <code>x</code></td><td><code>SegmentTree&lt;Max&lt;int&gt;&gt; t(a)</code><br><code>t.maxRight(l, [x]&#40;int y) { return y &lt; x; })</code></td></tr>
<tr><td>Add <code>x</code> to one element</td><td><code>t.set(i, t.get(i) + x)</code></td></tr>
<tr><td>Change many elements at once, at positions in increasing order</td><td><code>t.setManySorted({{i, x}, {j, y}})</code></td></tr>
<tr><td>Go through a range from left to right, and update a value <code>x</code> with your function <code>act</code></td><td><code>t.fold(l, r, x, act)</code></td></tr>
<tr><td>Find the longest range that starts at <code>l</code> and has a result that <code>pred</code> accepts</td><td><code>t.maxRight(l, pred)</code></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/003-segmenttree.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

```cpp
// Include one more header. It holds `Min`, `Sum`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Build a tree from a list. The operation `Min` makes it find the smallest element of a range.
vector<int> a = {5, 2, 7, 3, 6};
SegmentTree<Min<int>> t(a);

// Find the smallest element at the positions 1, 2, and 3.
t.prod(1, 4);    // = 2

// Replace the element at position 1 by 8, which gives 5, 8, 7, 3, 6.
t.set(1, 8);
t.get(1);        // = 8
t.prod(0, 3);    // = 5

// Combine the element at position 2, which is 7, with 4. The smaller one, 4, takes its place.
t.apply(2, 4);
t.values();      // = {5, 8, 4, 3, 6}

// Find the smallest element of the whole list.
t.allProd();     // = 3
```

```cpp
// Build a tree that finds sums, from the same list 5, 2, 7, 3, 6.
SegmentTree<Sum<int>> s(a);

// Replace the element at position 0 by 1, and the element at position 3 by 10.
s.setManySorted({{0, 1}, {3, 10}});
s.values();                                      // = {1, 2, 7, 10, 6}

// Start at position 1, and extend the range to the right as long as its sum is at most 19.
// The longest such range is [1, 4), so the result is its end, 4.
s.maxRight(1, [](int x) { return x <= 19; });    // = 4

// Let the range end with the last element, and extend it to the left as long as its sum
// is at most 16. The longest such range is [3, 5), so the result is its start, 3.
s.minLeft(5, [](int x) { return x <= 16; });     // = 3

// The tree stores the sums of certain ranges as numbered blocks. Find the numbers of the blocks
// that make up the range [1, 4).
s.prodIds(1, 4);                                 // = {9, 5}

// Read the sums that these two blocks store. Together they give 2 + 17 = 19.
s.tree[9];                                       // = 2
s.tree[5];                                       // = 17
```

```cpp
// Build a tree that finds maximums, from the same list 5, 2, 7, 3, 6.
SegmentTree<Max<int>> top(a);

// Start at position 1, and extend the range to the right as long as its maximum is less than 6.
// So the result is the first position from 1 on whose element is at least 6.
top.maxRight(1, [](int x) { return x < 6; });    // = 2

// No such element is at least 8, so the result is the length of the list.
top.maxRight(1, [](int x) { return x < 8; });    // = 5

// `MaxSubarray` finds the greatest sum of elements that stand next to each other.
// It needs a leaf for each element, so turn every element of the list into one.
vector<MaxSubarray<int>::S> leaves;
for (int x : a) { leaves.push_back(MaxSubarray<int>::leaf(x)); }
SegmentTree<MaxSubarray<int>> best(leaves);

// Replace the element at position 1 by -9. The new element must be a leaf too.
// The greatest sum is now 7 + 3 + 6.
best.set(1, MaxSubarray<int>::leaf(-9));
best.allProd().best;                             // = 16
```

```cpp
// Write an operation of your own that joins two strings.
// `Monoid` takes its neutral value, the empty string, and the function.
auto join = [](string x, string y) { return x + y; };
Monoid strings{string(), join};

// Build a tree with this operation, and join the first two elements.
SegmentTree w(vector<string>{"a", "b", "c"}, strings);
w.prod(0, 2);                               // = "ab"

// Start with 10, and add the length of every element. This joins no strings,
// so it is faster than `prod`.
auto addLength = [](int x, string y) { return x + int(y.size()); };
w.fold(0, 3, 10, addLength);                // = 13

// Start with "x", and go through the elements from right to left. Put each one in front.
// Here, the function gets the element first and the string so far second.
auto prepend = [](string y, string x) { return y + x; };
w.foldRight(0, 3, string("x"), prepend);    // = "abcx"
```

### Good to Know

The most important points come first.

- **Your own operation:** `op(op(x, y), z)` and `op(x, op(y, z))` must be equal for all elements. Otherwise the results are wrong. `op(x, y)` and `op(y, x)` may differ.
- **Large numbers:** every result must fit the type of the elements. If a sum can be greater than about 2 billion, use `SegmentTree<Sum<lng>>` with a `vector<lng>`. A `vector<int>` does not compile there.
- **Valid positions:** a position must be inside the list of length `n`, and a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`.
- **Sorted changes:** no position for `setManySorted` may be less than the one before it. Otherwise the program stops at an `assert`. If a position occurs twice, its last value counts.
- **Empty range:** its result is the neutral value. The condition for `maxRight` and `minLeft` must accept it.
- **One element:** `SegmentTree<Min<int>> t{5}` is a list with the single element 5. `SegmentTree<Min<int>> t(5)` is a list of five neutral values.
- **Printing:** `cout << t` writes the elements, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`M`:** the operation, such as `Min<int>`
- **`S`:** the type of the elements, such as `int`
- **`X`:** the type of the start value `x` of a `fold`, such as `string`

**Symbols in the Last Column:**

- ***d*:** the number of different positions that `setManySorted` gets
- ***k*:** the number of changes that `setManySorted` gets
- ***n*:** the length of the list

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="2fbdce46"><td><code>SegmentTree&lt;M&gt; t(n)</code></td><td>A list of <code>n</code> neutral values, such as zeros for <code>Sum</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="2fbdce46"><td><code>SegmentTree&lt;M&gt; t(a)</code></td><td>A list with the elements of <code>a</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="2fbdce46"><td><code>SegmentTree&lt;M&gt; t{x, y, z}</code></td><td>A list with exactly the elements between the braces</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="0231400f"><td><code>t.get(i)</code><br><code class="more">const S &amp;</code></td><td>The element at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b1e1b6dd"><td><code>t.allProd()</code><br><code class="more">const S &amp;</code></td><td>The result of the whole list</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f0db71b2"><td><code>t.values()</code><br><code class="more">vector&lt;S&gt;</code></td><td>All elements in order</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b49be745" data-bound="U; O(1)"><td><code>t.set(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="69a09510" data-bound="U; O(1)"><td><code>t.apply(i, x)</code><br><code class="more">void</code></td><td>Replaces the element at position <code>i</code> by the element combined with <code>x</code><br>With <code>Sum</code>, this adds <code>x</code>. With <code>Min</code>, it keeps the smaller one</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7b3ecdf3"><td><code>t.setManySorted(changes)</code><br><code class="more">void</code></td><td>Replaces many elements at once<br><code>changes</code> is a list of pairs: a position, and its new value</td><td class=time>O(<i>k</i> + <i>d</i> log&nbsp;(2 <i>n</i> / <i>d</i>))<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="10a2e9c0" data-bound="Q; O(1)"><td><code>t.prod(l, r)</code><br><code class="more">S</code></td><td>The result of the range <code>[l, r)</code>, combined from left to right</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bcc277a9" data-bound="Q; O(log(n + 1))"><td><code>t.prodIds(l, r)</code><br><code class="more">vector&lt;int&gt;</code></td><td>The numbers of the stored blocks that make up the range <code>[l, r)</code>, from left to right<br><code>t.tree[id]</code> is the result of the block <code>id</code><br><span class="more">Use it to join a vertex of a graph to a whole range with few edges</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(log&nbsp;<i>n</i>)</span></td></tr>
<tr data-seen="73a11274" data-bound="Q; O(1)"><td><code>t.fold(l, r, x, act)</code><br><code class="more">X</code></td><td>Starts with <code>x</code>, and goes through the range <code>[l, r)</code> from left to right<br>Replaces <code>x</code> by <code>act(x, y)</code>, where <code>y</code> is one element or the result of several<br><code>act(act(x, y), z)</code> must be equal to <code>act(x, op(y, z))</code><br><span class="more">Use it when <code>act</code> is faster than <code>op</code>, such as a vector times a matrix</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fc298bc9" data-bound="Q; O(1)"><td><code>t.foldRight(l, r, x, act)</code><br><code class="more">X</code></td><td>Starts with <code>x</code>, and goes through the range <code>[l, r)</code> from right to left<br>Replaces <code>x</code> by <code>act(y, x)</code>, where <code>y</code> is one element or the result of several<br><code>act(y, act(z, x))</code> must be equal to <code>act(op(y, z), x)</code><br><span class="more">Use it when <code>act</code> is faster than <code>op</code>, such as a matrix times a vector</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f50f9dbc" data-bound="Q; O(1)"><td><code>t.maxRight(l, pred)</code><br><code class="more">int</code></td><td>The greatest <code>r</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>l</code> if <code>pred</code> does not accept the element at <code>l</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2afe5c62" data-bound="Q; O(1)"><td><code>t.minLeft(r, pred)</code><br><code class="more">int</code></td><td>The smallest <code>l</code> for which <code>pred</code> accepts the result of the range <code>[l, r)</code><br><code>r</code> if <code>pred</code> does not accept the element at <code>r - 1</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `003-segmenttree_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

You pass the operation as a function, and its neutral value after it.

```cpp
// Find the smallest element of the range [1, 4) of the list 5, 2, 7, 3, 6.
// INT_MAX is the neutral value, because no int is greater.
SegmentTreeLite<int> tl(a, [](int x, int y) { return min(x, y); }, INT_MAX);
tl.prod(1, 4);    // = 2
```

**Lines** counts the whole struct and all other code that it needs, without blank lines.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="0b2dde1c"><td><code>SegmentTreeLite&lt;int&gt; tl(a, op, e)</code></td><td>Takes a function <code>op</code> and its neutral value <code>e</code> instead of an operation such as <code>Min&lt;int&gt;</code><br>Has no <code>foldRight</code>, <code>setManySorted</code>, or <code>prodIds</code><br>Write <code>[]</code> before the function, not <code>[&amp;]</code>. If you need <code>[&amp;]</code>, leave out <code>&lt;int&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>79</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`003-segmenttree.hpp`](<../003-segmenttree.hpp>). A row under Lite File counts the lines of the Lite file.
3. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
4. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="1">This File</th><td><code>SegmentTree</code></td><td><ol><li><code>SegmentTree</code> <span class="more">7–135</span></li></ol></td></tr>
<tr><th rowspan="1">Lite File</th><td><code>SegmentTreeLite</code></td><td><ol><li><code>SegmentTreeLite</code> <span class="more">7–96</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS01. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Lazy and dual segment trees are row 12, dynamic ones row 13 and persistent ones row 18. The presets and adapters (`Sum`, `Min`, `Monoid` and the rest) live in row 00, `000-monoids.hpp`, which `998-basic.hpp` includes and this header does not. `reset`/`build` are left out, since constructing a new object does the same ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)).

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- A size outside `[0, 2^29]` is clamped, and a longer vector keeps its first `2^29` elements (Internals).
- An index or range outside the list may read or write outside the tree.

### SegmentTree

- **Input:**
  - `0 <= n <= 2^29`, so doubled indices and search arithmetic stay in `int`. Size (`SegmentTree(N = 0, mon = {})`), vector and braced-list constructors exist.
  - `M` is a monoid (`S`, associative `op`, two-sided identity `e`) under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract): the tree keeps it as `m` and takes it as constructor argument `mon = {}` after the data, so a preset (`SegmentTree<Max<lng>>`), a stateful struct or a lambda through `Monoid{unit, f}` all work, and an empty monoid adds no size. Operand order is preserved and the empty range returns `e()`.
  - Callbacks must not mutate the tree.
- **Methods:**
  - `get` and `allProd` return `vector<S>::const_reference`: a reference owned by the tree, or a `bool` value for `S = bool`. `values()` copies the leaves in O(n). `apply(p, x)` sets point `p` to `op(a[p], x)`.
  - `maxRight(l, pred)` returns the largest `r` in `[l, n]` with `pred(prod(l, r))`; `n` means no failure. `minLeft(r, pred)` returns the smallest `l` in `[0, r]`; 0 means no failure. Predicates are deterministic, true on `e()` (asserted), and stay false as the range grows.
  - `fold(l, r, x, act)` returns `act(...act(act(x, a[l]), a[l + 1])..., a[r - 1])` and `foldRight(l, r, x, act)` returns `act(a[l], act(a[l + 1], ...act(a[r - 1], x)...))` for `x` of any type `X`.
  - `fold` and `foldRight`: `act` is a right action (`act(act(x, s), t) == act(x, op(s, t))`, `act(x, e()) == x`) or a left action (`act(s, act(t, x)) == act(op(s, t), x)`, `act(e(), x) == x`), called at most `2 * bit_width(base)` times on canonical nodes. Neither forms the product, so neither is `act(x, prod(l, r))` in another form: for `K`-vectors over `K x K` matrices a query costs `O(K^2 * log(n))` instead of `O(K^3 * log(n))`. A chain DP uses row-vector transitions with `fold` or column-vector ones with `foldRight`.
  - `setManySorted(a)` takes pairs `(p, x)` with `0 <= p < n` and `p` nondecreasing (asserted at entry in O(k)) and writes each leaf in order, so a repeated `p` keeps its last `x`; the tree ends as the same `set` calls in order would leave it. `a` is only read, so it may come from `values()`. An empty `a` is a no-op.
  - `prodIds(l, r)` returns the canonical nodes of `[l, r)` left to right as indices into `tree` (node `i` covers the leaves below it, the root is 1, leaf `p` is `base + p`): the maximal dyadic blocks partitioning the range, at most `2 * bit_width(base)` of them (tested on every range), empty for `l == r`. Their `op` product in order is `prod(l, r)`. They stay valid until a constructor or assignment replaces `tree`.
- **Cost:**
  - Costs count calls of `op` and copies of `S` as O(1). Build and storage are O(n + 1), updates and range searches O(log(n + 1)), `get` and `allProd` O(1). `apply` and `values` are one-line compositions of verified operations.
  - `setManySorted`: Level `j` above the leaves has at most `min(m, base / 2^j)` touched nodes for `m` distinct positions, which sums to O(m * log(2 * n / m)) `op` calls plus O(k) leaf writes, against `k * log(n)` for `k` calls to `set` (maspypy `set_many_sorted`).
- **Algorithm:** `fold` applies the left-side canonical nodes as the climb finds them (ascending) and the right-side ones, stacked in at most 30 slots because `base <= 2^29`, in reverse; `foldRight` mirrors it. Both visit the nodes in range order, and the action laws make the node-wise result equal the element-wise fold.
- **Why It Works:**
  - Ordered left and right accumulators preserve noncommutative products. Identity padding makes the root and the searches valid for nonpowers of two and empty trees.
  - `setManySorted`: the touched leaves are all at depth `log(base)` and the list of touched nodes stays sorted level by level, so deduplicating adjacent parents gives each touched ancestor once; children are final before their parent is rebuilt because levels go bottom up.

### Lite Forms

- `SegmentTreeLite`: `003-segmenttree_lite.hpp` is the Lite form (`00-Guidelines/03-cpp.md`, Lite Forms) of `SegmentTree`, the same bottom-up tree over `base` leaves, `base` the least power of two at least `max(n, 1)`, with the same results on the shared domain.
  - Under the folder's input convention ([00-notes.md](00-notes.md#lite-forms)) it is `SegmentTreeLite<T, F>`, an associative `op` of type `F` and its two-sided identity `e` passed after the data: `SegmentTreeLite(N, op, e)` fills `N` leaves with `e`, `SegmentTreeLite(a, op, e)` builds from a `vector<T>` and `SegmentTreeLite({...}, op, e)` from a braced list. `0 <= N <= 2^29`, asserted (a vector's size is clamped to `2^30` before its conversion to `int`, so no size wraps past the check).
  - The identity is not deduced, so `SegmentTreeLite t(a, f, 0)` deduces `T` from `a` and `F` from `f`; `F` defaults to the function pointer `T (*)(T, T)`, so `SegmentTreeLite<lng> t(n, [](lng x, lng y) { return x + y; }, 0)` takes a captureless lambda without naming its type (a stateful callable or a lambda's own type, deduced, avoids the indirect call).
  - Kept, in the row's order, each with the contract and bound of the full type: the size, vector and braced-list constructors, `get`, `allProd`, `values`, `set`, `apply`, `prod`, `fold`, `maxRight`, `minLeft`, and the `debugView` hook with the same text. `get` and `allProd` return `T` by value, so `T = bool` needs no proxy reference. Every assertion of the full type on these operations stays, the bounds ones and the `pred(e)` check of the searches alike.
  - Left out: `<<`, since the hook prints the same values (`03-cpp.md`, Lite Forms); the monoid object `M` (an `op` and `e` stored as fields instead), with the full type's `MAX_SIZE` and `checkedSize`; and `setManySorted`, `prodIds`, and `foldRight`, the row's least used operations in contest code (point updates go by `set`; node lists and left actions are rare). Each of the three takes 8 to 11 lines, and the 88-line limit has no room for them together.

### Printing

- `SegmentTree`: `os << t` writes the leaf values `a[0..n)` in order, separated by single spaces (nothing for `n = 0`), in O(n) time and O(1) extra space; it needs `os << S`. The `debugView` hook (`03-cpp.md`, Printing) records `values()` as one sequence.
- Where nodes are drawn (`Debug::tree`, `Debug::dot`), the hook of both types reports them instead, in preorder: `[l, r): product`, `r` cut to `n`, and nodes of padding alone left out. So a node half in the padding has the label of its left child when both hold the same elements. An empty tree has no nodes. O(n) calls of `out.node`.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `SegmentTree::SegmentTree`: the size constructor sets `base` to the least power of two at least `max(n, 1)`; the vector constructor fills the leaves and builds the inner nodes bottom-up.
  - Guard, `n = std::clamp(n, 0, MAX_SIZE)`: under `NDEBUG` a size outside `[0, 2^29]` is clamped into it, so the doubling of `base` ends (past `2^30` it would overflow `int` and never end) and `2 * base` stays in `int`; with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) builds sizes -5, `2^30 + 1` and `INT_MAX`.
  - Guard, `std::copy_n(a.begin(), n, tree.begin() + base)`: copies the `n` leaves the tree holds, all of `a` for a valid vector; under `NDEBUG` a vector longer than `2^29` keeps its first `2^29` values instead of writing past the tree (tested in `bounded` in full mode).
- `SegmentTreeLite::SegmentTreeLite`: the same constructors in the Lite form.
  - Guard, `n = std::clamp(n, 0, 1 << 29)`: as in `SegmentTree`.
  - Guard, `std::copy_n(a.begin(), n, tree.begin() + base)`: as in `SegmentTree`; `int(a.size())` wraps modulo `2^32` past `INT_MAX`, and the clamp then bounds it.
- The protected static `checkedSize(n)` asserts `n <= MAX_SIZE` for the vector constructor and returns `n` as `int`.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `query(l, r)`, `allQuery()` | `prod(l, r)`, `allProd()` |
| `(id, f)` constructor arguments | one monoid `mon` |

The names changed in the DS04/DS05/DS06/DS47 monoid pass (2026-10-17).

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/003-segmenttree_tester.py` runs the oracle suite `003-segmenttree_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). Quick mode uses length 4, bool length 5, and `setManySorted` on n <= 5 with k <= 3. Stress uses length 8, bool length 10, and `setManySorted` on n <= 10 with k <= 5 and on n <= 16384.

| Operation | Test | Oracle |
|---|---|---|
| `get`, `set`, `prod`, `allProd`, `maxRight`, `minLeft`, `values`, `apply` | `exhaustive` | Ternary arrays through length 6, every range and search threshold, `values`, `apply` |
| `S = bool` | `booleans` | Every bool array through length 8 for OR and AND trees through `Monoid` lambdas: `get`/`allProd` bound to `const bool &`, `values`, every range, `maxRight`/`minLeft` against scans, `apply` (run under ASan/UBSan); `base` is the least power of two at least `max(n, 1)`; `checkedSize(MAX_SIZE)` (through a derived `Open`) and an OR tree of `n = MAX_SIZE` (`2^30` bits) with `set`, `prod`, `maxRight` |
| Random histories | `randomHistories` | 100 arrays of up to 220 points with 250 operations; each `maxRight` and `minLeft` calls `pred` at most `3 * bit_width(base) + 1` times |
| Runtime monoid state | `stateful` | Sums modulo 2, 7, 97 and 10^9+7 through a member (`ModSum{mod}`) and a capturing lambda in `Monoid`; 60 arrays (10 quick, 300 stress) of up to 59 points, 100 random `prod`/`apply` steps each against a modular left fold |
| `fold`, `foldRight` | `folds`, `booleans` | Every range of 80 arrays (10 quick, 250 stress) of up to 39 points, three point-update rounds each: 3×3 max-plus matrices with missing entries on row vectors (`fold`) and column vectors (`foldRight`) against leaf-by-leaf products, at most `2 * bit_width(base)` act calls; Point Set Range Composite (affine maps modulo 97 acting on values) against direct evaluation, and composite maps (`foldRight`) by exact coefficients; strings both ways with an `op`-counting monoid that must see no call during either fold; AND/OR trees on `bool`; 6 probes (negative, reversed and past-the-end ranges) |
| Operand order and construction | `noncommutative` | Ordered strings and direct affine evaluation modulo 97; `apply` operand order on strings at every point and on affine maps against `g(old(x))`; direction-sensitive search; nondefault payload; identity, empty, alias, copy and move; braced singleton and list; 15 probes including `apply-end` and `apply-end-full` (`n == base`, so a missing assert reads past `tree`) |
| `prodIds` | `exhaustive`, `noncommutative` | Every range of every enumerated array: the nodes lie in `[1, 2 * base)`, cover `[l, r)` contiguously left to right and are maximal (each parent leaves `[l, r)`), which characterizes the canonical decomposition; concatenating `tree[id]` over random string trees equals the direct concatenation; 3 `prod-ids-*` probes |
| `<<`, `debugView` | `printing`, `exhaustive`, `booleans`, `noncommutative` | Literal `<<` and `debugView` text of a 3-value sum tree after `set`, the empty and identity-filled trees, and a `Min<int>` tree holding its identity `INT_MAX`; literal nodes of trees of 3, 1 and 0 elements; the nodes of every enumerated array, of every bool array of `booleans` and of the random string trees after `set` and `apply` against a text built by halving the range, each product folded from the elements |
| `SegmentTreeLite`: size, vector and braced-list constructors, `get`, `allProd`, `values`, `set`, `apply`, `prod`, `fold`, `maxRight`, `minLeft`, `debugView` | `lite` | The same template functions as the full type, instantiated with `AsLite`, which builds the Lite form from each test's monoid object: `exhaustive`, `booleans` (including the `n = 2^29` OR tree through the size constructor), `randomHistories`, `stateful`, `noncommutative` and `folds` without the full-only `prodIds` and `foldRight` checks, and the `debugView` text of `printing`; the default `F` through a captureless lambda; 9 `lite-*` probes: a negative and an oversized size, `get`, `set`, `apply`, `prod`, `fold` out of range, the `maxRight` identity and the `minLeft` index |
| `setManySorted` | `setManyExhaustive`, `setManyRandom`, `setManyPayloads` | Every nondecreasing position multiset of length <= 4 on n <= 8 (two values, three starting arrays, sum and string concatenation): `values`, `allProd`, every `prod` and the internal `tree` against a brute-force fold and a twin tree driven by `set`; `op` calls counted and equal to the distinct ancestors (`std::set` of `(base + p) >> j`); 40 random rounds on n <= 4096 (k = n, random k, clustered duplicates) interleaved with `set`/`apply`/`prod`/`maxRight` against a vector; stateful `ModSum`, capturing lambda, `vector<bool>`, affine composition, `Box`; pairs built from `values()`; 5 `set-many-*` probes |

## Commands and Results

2026-12-25 (DS01 follow-up 2, landed with C01), Linux 7.3 x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14, GCC 16.2.1 and GCC 14.4.1; the runner's optimized, checked, and ASan/UBSan builds. The peaks of the full runs come from the first run on these files, whose builds were not cached yet.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 6,605,384 checks per configuration (seed 1), 38 assertion probes; peak 1476 MB |
| full, GCC 14.4.1 | PASS, the same counts; peak 1516 MB |
| stress, one round | PASS, 82,849,942 checks per configuration (seed 1); the ASan-UBSan build alone 423 s, peak 890 MB |
| extraction `ops`, `testers`, and `lite` | PASS |
| `07-checks.py C01` | one run of all 230 stages passed 228; the other two test tools of the repository (a fixture without the second template, the length of the `/finish` skill) and passed once both were fixed |

```bash
python3 '96-Local Testing/07-checks.py' C01
python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
```

Coverage run (2026-12-25, header blob `dc6a792f52e8`; `05-testing.md`, Coverage), the stage `003-segmenttree coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 97 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 55 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 16, 26, 33, 36, 41, 52, 59, 69, 79, 90, 106 and 134, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Coverage run (2026-12-25, lite blob `ef827483557a`; `05-testing.md`, Coverage), the stage `003-segmenttree coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 66 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 34 branches, 8 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 15, 25, 32, 35, 38, 47, 58 and 74, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

## Sources

References inspected on 2026-09-27; the fold sources were fetched on 2026-10-18 ([00-sources.md](00-sources.md), 2026-10-18 section).

| Source | Use |
|---|---|
| [maspypy segtree](https://raw.githubusercontent.com/maspypy/library/main/ds/segtree/segtree.hpp) | Fetched 2026-11-11: `set_many_sorted` and `prod_ids`, the sources of `setManySorted` and `prodIds`. |
| [AtCoder Library: Segment Tree](https://github.com/atcoder/ac-library/blob/master/document_en/segtree.md) | Monoid contract, ordered range products, empty identity, max-right/min-left predicates and endpoints. ACL is CC0. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 9 | Fenwick and segment structures. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | SegmentTree reference. |
| [ecnerwala cp-book `seg_tree.hpp`](https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/ds/seg_tree.hpp) | `for_each_l_to_r`/`for_each_r_to_l`, canonical-node iteration in range order: the only library form of `fold`/`foldRight` found. |
| [Library Checker Point Set Range Composite](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/data_structure/point_set_range_composite/task.md) | `f_{r-1}(...f_l(x))`, the `fold` semantics; test target. |
| [betrue12, matrices on a segment tree](https://betrue12.hateblo.jp/entry/2020/03/30/220421) | `O(K^3 log(n))` matrix-product queries applied to an initial vector, which `fold` replaces. |

## Limits and Handoffs

None.

## Aliases

segtree, seg (OI Wiki: 线段树); Library Checker `point_set_range_composite`; 线段树基础, RMQ, zkw线段树, 非递归线段树, 单点修改区间查询, 线段树上二分, 区间最值查询, 区间求和.

## History

- 2026-09-27: original DS01 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS01 re-audit, 13 findings fixed, `values` and `apply` added, full and stress passed on g++; the independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed (here `apply` operand order, restated contract comments).
- 2026-10-13: DS01 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-10-14: floor check, full (seed 20261014) passed on g++-14.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object monoid contract, `prod`/`allProd` names, stateful-monoid tests); full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 473/487/522 MB.
- 2026-10-18: `fold` and `foldRight` added; independent review, 5 findings fixed (two test gaps, three document corrections); full (seed 20261018) on g++ and g++-14, stress (seed 7) and integration passed, MEMORY peak 514/531/578 MB.
- 2026-11-07: SUP24 added the search aliases, including OI Wiki's page titles and common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS01: `setManySorted` and `prodIds` added (sweep) with their test groups; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: DS01 `/finish`: `set` bounded for a negative index under `NDEBUG` (it now ends after its out-of-bounds write instead of looping at -1), the `prodIds` bound corrected to `2 * bit_width(base)` and tested on every range, a stale omission clause removed; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-12: tests added: probes `set-many-past`, `apply-end-full`, the `pred` call bound, the `MAX_SIZE` and `base` checks.
- 2026-11-27: DS01 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); headers and tests unchanged.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (1 struct). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 1450 MB) and g++-14 (peak 1498 MB), one stress round (peak 843 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. The stress round's ASan-UBSan build first hit its 720 s limit while another session loaded the machine (its optimized and checked builds passed), and clang rejected the tester's `AsLite` adapter, which declared two variables of different lambda types with one `auto` (ill-formed, `03-cpp.md`, Toolchain and Judges); with one functor type per monoid in its place, the full runs, the stress round (673 s), extraction `testers` and the coverage run were rerun on 2026-12-21 and passed.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: past a violated size precondition the size constructor clamps n into [0, 2^29] and the vector constructor copies only those n values, in the full type and the Lite form, each line tagged with its item under Internals, and the tester builds both under NDEBUG at sizes -5, 2^30 + 1 and 2^31 - 1 and from a vector of 2^29 + 3 values. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run. Its stress round timed out there at 720 s in the ASan-UBSan build while six stages and another session's checks shared the machine, and passed when rerun alone the same day (ASan-UBSan 420 s).
- 2026-12-22: DS01 follow-up 1 (user decision 2026-12-21): the `SegmentTreeLite` constructor parameters renamed after the fields they initialize, `(N, op, e)` in place of `(N, f, id)`, the vector constructor's body calling the member through `this->op`; behavior unchanged (an independent review compared old and new under a call-tracing callable, a copy-counting `T` and the NDEBUG size bounds on g++ and g++-14: identical output). `python3 '96-Local Testing/07-checks.py' DS01` passed 94 of 95 stages, among them the full runs, extraction and the coverage run above; the stress round's ASan-UBSan build hit its 720 s limit at a machine load near 19 from another session's checks and passed when rerun alone (`--only '^003-segmenttree stress$'`, 693 s, peak 818 MB).
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header and its Lite form are unchanged. The run tables of 2026-11-10 (SUP25) and 2026-11-12 (DS01) left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 68 items and failed 5, with all tasks right; the second read the 11 changed items and failed none. After the final review of the same day, a new reader read the 27 changed items and failed 1; the last one read 2 of them again and failed 1. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
- 2026-12-25: DS01 follow-up 2 (user decision 2026-12-24), done with C01: the hook of both types reports the nodes to `Debug::tree` and `Debug::dot`; no operation changed. Independent review; its finding here, no test on a tree of `bool`, is fixed. All final checks passed on g++ and g++-14, with the stress and coverage runs.
