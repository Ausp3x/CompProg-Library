# 029-weighteddsu.hpp

## Overview

This header works with elements whose values you do not know. The elements are the numbers from 0 to `n - 1`. You add facts such as "the value of 1 is the value of 0 plus 5". Each fact joins the groups of its two elements. For any two elements of a group, you can then find the difference of their values. `ParityDSU` is for facts that only say "same kind" or "different kinds", and `RollbackWeightedDSU` can also take facts back. If you only need the groups, use [`DSU`](001-dsu.md).

**Terms:**

- **Fact:** one call of `uniteSets`. `w.uniteSets(u, v, x)` says that the value of `v` is the value of `u` plus `x`.
- **Difference from `u` to `v`:** the value of `v` minus the value of `u`. If `u` has the value 2 and `v` has the value 7, it is 5.
- **Contradiction:** a fact that cannot be true together with the earlier ones. If the difference from 0 to 1 is 5, a fact that says it is 3 is a contradiction.
- **Leader of a group:** one element of the group that stands for all of them. Two elements are in the same group exactly when their groups have the same leader.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Bipartite:** a graph is bipartite if each vertex can get one of two colours so that every edge joins two different colours.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the difference between the values of two elements</td><td><code>WeightedDSU&lt;Sum&lt;lng&gt;&gt; w(n)</code><br><code>w.uniteSets(u, v, x)</code><br><code>w.diff(u, v)</code></td><td class=mid><a href="#weighteddsu">WeightedDSU</a></td></tr>
<tr><td>Find the sum of a range when you only know the sums of other ranges</td><td><code>WeightedDSU&lt;Sum&lt;lng&gt;&gt; s(n + 1)</code><br><code>s.uniteSets(l, r, x)</code><br><code>s.diff(l, r)</code></td><td class=mid><a href="#weighteddsu">WeightedDSU</a></td></tr>
<tr><td>Find out whether two elements are of the same kind</td><td><code>ParityDSU p(n)</code><br><code>p.parity(u, v)</code></td><td class=mid><a href="#paritydsu">ParityDSU</a></td></tr>
<tr><td>Add edges to a graph, and find out whether the group of <code>u</code> is still bipartite</td><td><code>p.uniteSets(u, v, true)</code><br><code>p.isBipartite(u)</code></td><td class=mid><a href="#paritydsu">ParityDSU</a></td></tr>
<tr><td>Find differences, and take back the last facts</td><td><code>RollbackWeightedDSU&lt;Sum&lt;lng&gt;&gt; r(n)</code><br><code>r.undo()</code></td><td class=mid><a href="#rollbackweighteddsu">RollbackWeightedDSU</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/029-weighteddsu.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### WeightedDSU

```cpp
// Include one more header. It holds `Sum`, `Xor`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Start with the elements 0 to 4. Nothing is known about their values.
// The operation `Sum` means that a difference is a number to add.
WeightedDSU<Sum<lng>> w(5);

// Add the fact that the value of 1 is the value of 0 plus 5. The result is true if the
// elements were in two different groups.
w.uniteSets(0, 1, 5);     // = true

// Add the fact that the value of 2 is the value of 1 minus 3.
w.uniteSets(1, 2, -3);    // = true

// Find the difference from 0 to 2, which is 5 - 3, and then the difference from 2 to 0.
w.diff(0, 2);             // = 2
w.diff(2, 0);             // = -2
```

```cpp
// Add a fact that contradicts the others. It does not change any difference.
w.uniteSets(0, 2, 9);    // = false
w.diff(0, 2);            // = 2

// Count the number of contradictions in the group that holds 0.
w.contradictions(0);     // = 1

// Find the leader of the group that holds 2, and the difference from the leader to 2.
w.findSet(2);            // = 0
w.potential(2);          // = 2

// Ask whether 0 and 3 are in the same group.
w.isSameSet(0, 3);       // = false

// Count the number of elements in the group that holds 0.
w.size(0);               // = 3

// Count the number of groups. Then list them with their elements.
w.count();               // = 3
w.groups();              // = {{0, 1, 2}, {3}, {4}}
```

```cpp
// A list has 4 unknown numbers, and only the sums of some ranges are known.
// Element i stands for the sum of the first i numbers, so 4 numbers need 5 elements.
WeightedDSU<Sum<lng>> s(5);

// The sum of the range [0, 2) is 8, and the sum of the range [2, 4) is 6.
s.uniteSets(0, 2, 8);    // = true
s.uniteSets(2, 4, 6);    // = true

// Find the sum of the whole list.
s.diff(0, 4);            // = 14
```

#### ParityDSU

```cpp
// Start with the elements 0 to 3. Add the facts that 0 and 1 are of different kinds,
// and that 1 and 2 are of different kinds. The argument `true` means "different".
ParityDSU p(4);
p.uniteSets(0, 1, true);    // = true
p.uniteSets(1, 2, true);    // = true

// 0 and 1 are of different kinds, so the result is 1.
p.parity(0, 1);             // = 1

// 0 and 2 are both different from 1, so they are of the same kind, and the result is 0.
p.parity(0, 2);             // = 0

// 0 and 3 are in different groups, so nothing is known, and the result is -1.
p.parity(0, 3);             // = -1
```

```cpp
// Ask whether the group that holds 0 has no contradiction.
p.isBipartite(0);           // = true

// Add the fact that 0 and 2 are of different kinds. This contradicts the other two facts.
p.uniteSets(0, 2, true);    // = false
p.isBipartite(0);           // = false
```

#### RollbackWeightedDSU

```cpp
// Start with the elements 0 to 2. Add the fact that the value of 1 is the value of 0 plus 5.
RollbackWeightedDSU<Sum<lng>> r(3);
r.uniteSets(0, 1, 5);         // = true

// Count the number of facts so far. Keep this number, so that you can come back to this moment.
int before = r.snapshot();    // = 1

// Add the fact that the value of 2 is the value of 1 plus 2.
r.uniteSets(1, 2, 2);         // = true
r.diff(0, 2);                 // = 7

// The leader of this group is 0. Find the difference from the leader to 2.
r.findSet(2);                 // = 0
r.potential(2);               // = 7
```

```cpp
// Add a fact that contradicts the others, and count the number of contradictions.
r.uniteSets(0, 2, 9);    // = false
r.contradictions(0);     // = 1

// Take back the last fact.
r.undo();
r.contradictions(0);     // = 0

// Go back to the moment with 1 fact. Now 0 and 2 are in different groups again.
r.rollback(before);
r.isSameSet(0, 2);       // = false
```

### Good to Know

The most important points come first.

- **Contradictions:** after one, `p.parity(u, v)` is 0 for all elements of the group, so check `p.isBipartite(u)` first. A `WeightedDSU` only counts contradictions, and its differences stay as they were.
- **Large numbers:** a difference is the sum of several facts, and every such sum must fit the type. So use `lng` for large numbers.
- **Passing it on:** never give a `RollbackWeightedDSU` to a function that takes a [`RollbackDSU &`](009-rollbackdsu.md). A join made there has no difference.
- **What `false` means:** the two elements were already in one group. The fact `w.uniteSets(u, v, x)` is a contradiction only if `w.diff(u, v)` is not `x`.
- **Every call counts:** call `r.undo()` once for each call of `r.uniteSets`, not only for those that returned `true`. If no fact is left, the program stops at an `assert`.
- **Valid elements:** every element you pass must be at least 0 and less than `n`. Before `w.diff(u, v)`, ask `w.isSameSet(u, v)`, because the two elements must be in one group. Otherwise the program stops at an `assert`.
- **Other operations:** the operation must be able to undo itself. So `Sum` and `Xor` work, but `Max` does not. With `Xor`, a difference is the XOR of the two values.
- **Printing:** `cout << w` writes the leader of each element, separated by spaces. A `ParityDSU` writes `2 * n` numbers, because it stores each element twice.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Amortized:** the average over all calls, so a single call can take longer.

**Names in the Calls:**

- **`G`:** the operation that combines differences, such as `Sum<lng>`
- **`S`:** the type of the values, such as `lng`

**Symbols in the Last Column:**

- ***k*:** the number of facts that `rollback` takes back
- ***n*:** the number of elements
- ***q*:** the number of facts that you have not taken back
- ***α*:** a function that grows so slowly that *α*(*n*) is at most 4 for every *n* you can store

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="5c8deac3"><th rowspan="10">WeightedDSU</th><td><code>WeightedDSU&lt;G&gt; w(n)</code></td><td><code>n</code> groups of one element each, without any facts<br><span class="more">Use it when you never take a fact back</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="bf88c9db" data-bound="U; O(1)"><td><code>w.uniteSets(u, v, x)</code><br><code class="more">bool</code></td><td>Says that the value of <code>v</code> is the value of <code>u</code> plus <code>x</code>, and joins their groups<br><code>true</code> if they were in two different groups, and <code>false</code> if not<br>If the fact is a contradiction, only counts it</td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="322463b0" data-bound="Q; O(1)"><td><code>w.findSet(u)</code><br><code class="more">int</code></td><td>The leader of the group that holds <code>u</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="34fb5629" data-bound="Q; O(1)"><td><code>w.potential(u)</code><br><code class="more">const S &amp;</code></td><td>The difference from the leader <code>w.findSet(u)</code> to <code>u</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="44ba4a0b" data-bound="Q; O(1)"><td><code>w.diff(u, v)</code><br><code class="more">S</code></td><td>The difference from <code>u</code> to <code>v</code>, which must be in the same group</td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cd1de6e9" data-bound="Q; O(1)"><td><code>w.isSameSet(u, v)</code><br><code class="more">bool</code></td><td><code>true</code> if <code>u</code> and <code>v</code> are in the same group, otherwise <code>false</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="efde4e16" data-bound="Q; O(1)"><td><code>w.size(u)</code><br><code class="more">int</code></td><td>The number of elements in the group of <code>u</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="35443ef9" data-bound="O(1); O(1)"><td><code>w.count()</code><br><code class="more">int</code></td><td>The number of groups</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9dd90e7d" data-bound="Q; O(1)"><td><code>w.contradictions(u)</code><br><code class="more">int</code></td><td>The number of contradictions in the group of <code>u</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cea8155c"><td><code>w.groups()</code><br><code class="more">vector&lt;vector&lt;int&gt;&gt;</code></td><td>All groups, each with its elements in increasing order<br>The groups are sorted by their smallest element</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="784e6380"><th rowspan="4">ParityDSU</th><td><code>ParityDSU p(n)</code></td><td><code>n</code> groups of one element each, without any facts<br><span class="more">Use it when a fact only says whether two elements are of the same kind</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="919003c6" data-bound="U; O(1)"><td><code>p.uniteSets(u, v, x)</code><br><code class="more">bool</code></td><td>Says that <code>u</code> and <code>v</code> are of different kinds if <code>x</code> is <code>true</code>, and of the same kind if not<br>Joins their groups<br><code>true</code> if they were in two different groups, and <code>false</code> if not</td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="719b69f5" data-bound="Q; O(1)"><td><code>p.parity(u, v)</code><br><code class="more">int</code></td><td>0 if <code>u</code> and <code>v</code> are of the same kind, and 1 if they are of different kinds<br><code>-1</code> if <code>u</code> and <code>v</code> are in different groups</td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7e42e07f" data-bound="Q; O(1)"><td><code>p.isBipartite(u)</code><br><code class="more">bool</code></td><td><code>true</code> if the group of <code>u</code> has no contradiction, otherwise <code>false</code></td><td class=time>O(α(<i>n</i>))&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="db932d33"><th rowspan="8">RollbackWeightedDSU</th><td><code>RollbackWeightedDSU&lt;G&gt; r(n)</code></td><td><code>n</code> groups of one element each, without any facts<br>Has the functions <code>findSet</code>, <code>isSameSet</code>, <code>size</code>, <code>count</code>, and <code>groups</code> too<br><span class="more">Use it when you must take facts back</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)</span></td></tr>
<tr data-seen="e7b6a84f" data-bound="O(1); O(1)"><td><code>r.snapshot()</code><br><code class="more">int</code></td><td>The number of facts that you have not taken back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0a34e47b" data-bound="U; O(1)"><td><code>r.uniteSets(u, v, x)</code><br><code class="more">bool</code></td><td>Says that the value of <code>v</code> is the value of <code>u</code> plus <code>x</code>, and joins their groups<br><code>true</code> if they were in two different groups, and <code>false</code> if not<br>If the fact is a contradiction, only counts it<br>Counts as one fact for <code>undo</code> in every case</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2570f25b" data-bound="O(1); O(1)"><td><code>r.undo()</code><br><code class="more">void</code></td><td>Takes back the last fact</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fb2999f8" data-bound="O(k); O(1)"><td><code>r.rollback(t)</code><br><code class="more">void</code></td><td>Takes back facts, the newest first, until only the first <code>t</code> are left<br><span class="more">Use it with a number that <code>r.snapshot()</code> returned earlier</span></td><td class=time>O(<i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="609e9d4a" data-bound="Q; O(1)"><td><code>r.potential(u)</code><br><code class="more">S</code></td><td>The difference from the leader <code>r.findSet(u)</code> to <code>u</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="20c4a4b5" data-bound="Q; O(1)"><td><code>r.diff(u, v)</code><br><code class="more">S</code></td><td>The difference from <code>u</code> to <code>v</code>, which must be in the same group</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="90bbe297" data-bound="Q; O(1)"><td><code>r.contradictions(u)</code><br><code class="more">int</code></td><td>The number of contradictions in the group of <code>u</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`029-weighteddsu.hpp`](<../029-weighteddsu.hpp>), or in the file that its row names.
3. "All of `DSU`" means every step in the row of `DSU`. That row also links its file.
4. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
5. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="2">Shared Pieces</th><td><code>DSU</code><br>in <a href="../../02-Data%20Structures/001-dsu.hpp"><code>02-Data Structures/001-dsu.hpp</code></a></td><td><ol><li><code>DSU</code> <span class="more">7–65</span></li></ol></td></tr>
<tr><td><code>RollbackDSU</code><br>in <a href="../../02-Data%20Structures/009-rollbackdsu.hpp"><code>02-Data Structures/009-rollbackdsu.hpp</code></a></td><td><ol><li><code>RollbackDSU</code> <span class="more">7–66</span></li></ol></td></tr>
<tr><th rowspan="3">This File</th><td><code>WeightedDSU</code></td><td><ol><li><code>WeightedDSU</code> <span class="more">9–77</span></li></ol></td></tr>
<tr><td><code>ParityDSU</code></td><td><ol><li>All of <code>DSU</code></li><li><code>ParityDSU</code> <span class="more">81–103</span></li></ol></td></tr>
<tr><td><code>RollbackWeightedDSU</code></td><td><ol><li>All of <code>RollbackDSU</code></li><li><code>RollbackWeightedDSU</code> <span class="more">107–168</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS25. It closes the weighted and parity part of the row 01 legacy handoff ([001-dsu.md](001-dsu.md#legacy-mapping)) and reuses row 09's undo contract ([009-rollbackdsu.md](009-rollbackdsu.md)) by inheritance; row 09 does not depend on this header. Groups are row 00 monoids with `inv` ([000-monoids.md](000-monoids.md#group-contract)). Each call asserts its preconditions once; `WeightedDSU::findSet` asserts and calls the recursive `root`, whose depth is at most `floor(log2(n)) + 1` under union by size.

- Row 09 owns the generic undo substrate, row 63 drives rollback structures for offline deletion, and Graphs `026-dynamic_connectivity.hpp` owns bipartiteness under deletions. Component-wide actions with point reads are row 65 `DualDSU`.
- The row is verified: every operation it lists has a test. SUP38 (restructure R3, 2026-12-15) moved `WeightedDSU::makeSet` from its missing list to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>): no contest source asks for them exactly (`09-sources.md`, Scope Matching; user decision 2026-12-15).
- Left out with reasons in [00-notes.md](00-notes.md#ds25ds32ds52-omissions): a persistent weighted DSU.

### Relations and Groups

- `G` provides `S` with `==`, an associative `op`, a two-sided identity `e` and a two-sided inverse `inv`, under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract). `G mon = {}` is the constructor's last argument and is kept as `m`, so presets (`Sum<T>`, `Xor<T>`), stateful structs (a runtime modulus) and user groups all work. `G` need not be commutative.
- Each vertex `u` carries an unknown value `x_u` in `S`. `uniteSets(u, v, w)` records the relation `x_u^-1 x_v = w`, that is `x_v = op(x_u, w)` (for `Sum`, `x_v - x_u = w`; for `Xor<bool>`, `x_u xor x_v = w`). `diff(u, v)` is `x_u^-1 x_v` as the accepted relations imply it, so `diff(v, u) = inv(diff(u, v))` and `diff(u, v) * diff(v, y) = diff(u, y)`. Relations compose along a chain in chain order, so orientation matters for non-commutative groups.

### Violated Preconditions

- Under `NDEBUG`, an out-of-range vertex reads outside the arrays, `diff` across components returns a meaningless product, `ParityDSU(N)` with `N > INT_MAX / 2` overflows `2N`, and a negative size makes `vector` throw `length_error`.
- `undo` on an empty history returns unchanged, and `rollback(t)` stops at an empty history for `t < 0` and does nothing for `t > snapshot()` (Internals).
- Every loop and recursion is bounded by the depth or the history length.

### WeightedDSU

- **Input:** Vertices `[0, n)`, `0 <= n <= INT_MAX`. Union by size (on equal sizes the first argument's root stays the root) with path compression; representatives are arbitrary and may change after a union. `Sum<T>` over a signed `T` needs every value and every sum along a chain of relations to be representable, and no value equal to the lowest `T` (negation).
- **Methods:**
  - `uniteSets(u, v, w)` returns `true` exactly when it merges two components. If `u` and `v` are already connected, it returns `false`. A consistent relation changes nothing; a contradicting one (`diff(u, v) != w`) increments its component's contradiction count and is otherwise ignored, so the potentials always satisfy every accepted relation. `uniteSets(u, u, w)` contradicts exactly when `w != e`.
  - `potential(u)`: `x_r^-1 x_u` for `r = findSet(u)`, so it changes when the root changes. It returns a `vector<S>::const_reference`, valid until the next `uniteSets` or `findSet`-based call.
  - `diff(u, v)`: asserts that `u` and `v` are connected.
  - `contradictions(u)`: the number of contradicting `uniteSets` calls inside `u`'s component, summed through merges. `contradictions(u) == 0` means every recorded relation was accepted; for `Xor<bool>` with `w = true` on every edge this is bipartiteness.
  - `findSet`, `isSameSet`, `size`, `count`, `groups` as row 01 `DSU` (`groups` in O(n), groups and members ordered by smallest vertex).
- **Cost:** A root's stored potential is always `e`. A union costs two `op` and one or two `inv`; compressing a node costs one `op`. Bounds: O(alpha(n)) amortized group operations per call, O(n) memory of `S`.
- **Algorithm:** Protected helpers: `root(u)`, the recursive find with path compression that `findSet` calls after its assertion, folding each bypassed parent's potential into the node; `climb(u)`, `{root, x_root^-1 x_u}` by one walk without compression, for printing.

### ParityDSU

- **Input:** Vertices `[0, n)`, `0 <= n <= INT_MAX / 2`.
- **Methods:**
  - `uniteSets(u, v, w)` records `parity(u) xor parity(v) = w` (`false` same, `true` different) by two DSU unions and returns `true` exactly when `u` and `v` were unrelated before the call (`parity(u, v) == -1`). Every relation is applied: a contradicting one merges a component with its mirror and makes it non-bipartite, as an odd cycle does in a graph. Callers who must reject contradictions check `parity` first.
  - `parity(u, v)`: `0` when some chain of relations of even total parity links `u` and `v`, else `1` when an odd chain does, else `-1`. In a component that is not bipartite both exist, so the result is `0` for every pair there.
  - `isBipartite(u)`: no odd closed chain in `u`'s component.
- **Cost:** O(alpha(n)) amortized per call, memory O(n).
- **Algorithm:** A row 01 `DSU` over `2n` nodes, where node `u` means "same parity as `u`" and node `u + n` "opposite parity of `u`".
- **Uses:** `WeightedDSU<Xor<bool>>` differs: it ignores and counts contradicting relations, so its potentials stay a valid 2-colouring of the accepted relations.

### RollbackWeightedDSU

- **Input:** `RollbackDSU` (row 09) plus `WeightedDSU`'s relation contract, without path compression.
- **Methods:**
  - It inherits `findSet`, `isSameSet`, `size`, `count`, `groups` and `snapshot`. It defines its own `uniteSets(u, v, w)`, `undo` and `rollback`, which keep the contradiction counts. Never call `RollbackDSU::uniteSets`, `undo` or `rollback` on it (qualified, or through a base reference).
  - History: as row 09, every `uniteSets` call is one record, merging, consistent-redundant or contradicting. `undo` reverts the latest record and restores its component's contradiction count; `rollback(t)` undoes down to `snapshot() == t`. Tokens are counts.
  - `climb(u)` (protected): the root of `u` and `x_root^-1 x_u` in one walk, asserting `u` in range. `potential(u)` is its second part, `diff(u, v)` asserts a common root and `contradictions(u)` reads the root.
- **Cost:** Depth stays at most `floor(log2(n))`, so every query and `uniteSets` costs O(log(n)) worst case, and `undo` costs O(1) plus one integer copy. Memory O(n + q) for q live records.
- **Why It Works:** A root's stored potential is never read, so `undo` leaves a separated root's stale value in place.

### Printing

- `WeightedDSU`: `os << d` writes the leader of every vertex in order, separated by single spaces (nothing for `n = 0`), in O(n * log(n)) time; it walks parents without compressing, so it takes a `const WeightedDSU`. The `debugView` hook (`03-cpp.md`, Printing) records `leaders`, `potentials` (`x_r^-1 x_u` for each vertex `u` and its leader `r`, which `S` must print) and `contradictions` (each vertex's set count), one sequence each, by the same walk.
- `ParityDSU`: `os << p` writes the inner `DSU`'s `<<`, the leader of each of the `2n` nodes (nodes `u + n` after the first `n`), the DSU shape of `03-cpp.md` (Printing) over the nodes rather than the `n` vertices, since the leaders of `u` and `u + n` together give `u`'s set and parity and `n` leaders alone would lose the parity, in O(n * log(n)) time; the hook forwards to the inner `DSU`'s, one sequence of the same leaders.
- `RollbackWeightedDSU`: `os << d` writes every vertex's leader (`findSet`) as `WeightedDSU`'s does, and the hook records the same three sequences through `climb`, both in O(n * log(n)) time.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `uniteSets`: of `WeightedDSU`.
  - `S x = m.op(m.op(pot[u], w), m.inv(pot[v]));`: `x = x_ru^-1 x_rv`, the potential `rv` takes when it hangs below `ru` (inverted when the swap hangs `ru` below `rv`).
- `RollbackWeightedDSU::undo`: restores the contradiction count of the root, then undoes the `RollbackDSU` entry.
  - Guard, `if (his.empty()) { return; }`: with `NDEBUG` an `undo` on an empty history returns instead of reading `his.back()` and `old.back()` of empty vectors and writing `bad` through the garbage; with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block calls it on a fresh structure and past the history, then checks later valid calls.
- `RollbackWeightedDSU::rollback`: undoes entries until `snapshot()` is `t`.
  - Guard, `while (snapshot() > max(t, 0))`: with `NDEBUG` a negative `t` stops at an empty history instead of calling `undo` forever; with assertions on, `0 <= t` holds and `max(t, 0)` is `t`.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `OLD/algorithms.cpp:1402–1477` and `OLD/Team Notebook/src/graph/dsu.cpp` `DSU`: `uniteSets(u, v, w)` recorded `x_u - x_v = w` | `WeightedDSU<Sum<lng>>::uniteSets(v, u, w)` |
| its `dis` and `getDis` (narrowed to `int`) | `potential` |
| its `is_bip` and `isBipartite` with the default `w = 1` | `ParityDSU::uniteSets(u, v, true)` and `isBipartite`, or `WeightedDSU<Xor<bool>>::contradictions(u) == 0` |
| its `esz` and `getEsiz` | row 09 `RollbackDSUAggregate::edgeCount` |
| planned `NoncommutativeWeightedDSU` | `WeightedDSU<G>` with a non-commutative `G` (decision recorded in `duplicates.md`, Kept by the Sweep) |
| maspypy `get(v)` | `findSet` and `potential` |
| maspypy `get_path`, noshi91 `distance`, Nyaan and suisen `diff` | `diff` |
| ei1333 `weight` | `potential` |
| Nyaan and hitonanode `unite`/`merge` returning `false` on conflict | `isSameSet` and `diff` before `uniteSets`, or `contradictions` |
| ei1333 `BipartiteGraph` and cp-algorithms parity DSU | `ParityDSU` |
| OI Wiki extended-domain DSU (k copies, NOI2011 food chain) | `WeightedDSU` over Z/k (`Sum<ModInt>` or a runtime `ModAdd`) |
| maspypy `time()`/`rollback(t)` | `snapshot`/`rollback` |
| `getSize` (SUP27 rename, 2026-11-10) | `size` |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/029-weighteddsu_tester.cpp`, entry `029-weighteddsu_tester.py` (driver `_00_contest_runner.py`; three builds; 13 assertion probes). Groups: `Sum<lng>`, `Xor<bool>`, `Perm` (S5 under composition, non-commutative) and `ModAdd` (runtime modulus chosen by the seed from 7, 10^9+7 and 998244353). History groups run 300 rounds each in full mode (30 quick, 1000 stress; `ModAdd` and the rollback `Xor<bool>` half, the n <= 40 group a tenth).

| Operation | Test | Oracle |
|---|---|---|
| `WeightedDSU` `uniteSets` (return value), `findSet`, `potential`, `diff`, `isSameSet`, `size`, `count`, `groups`, `contradictions` | `weightedHistories` over all four groups (n <= 12, 60 steps; `Perm` also n <= 40 with 150 steps), relations true to hidden values 3 times in 4 and random otherwise; half the rounds check after every step, the rest every 16 steps (deeper uncompressed paths) | Brute force: BFS over the accepted relations composes edge labels in chain order (`d[b] = op(d[a], w)`); a relation is accepted when its endpoints were unreachable, and contradiction events are counted per BFS component; `findSet` must be a member and the same vertex for the whole component; exact `groups` order |
| `ParityDSU` `uniteSets` (return value), `parity`, `isBipartite` | `parityHistories` (n <= 10, 40 steps, every pair after every step; relations true to hidden colours 5 times in 6) | Brute force: BFS over (vertex, parity) states using every relation |
| `RollbackWeightedDSU` `uniteSets`, `undo`, `snapshot`, `rollback` (random targets and reused tokens), `climb` through `potential` and `diff`, `contradictions`, inherited queries | `rollbackHistories` over `Sum<lng>`, `Perm`, `Xor<bool>` (n <= 10, 50 steps) | The brute force rebuilt from the live record list after every operation; the `uniteSets` return value against the rebuilt brute force before the call |
| Scale, depth bound | `large`: n = 2 * 10^5 and 2^16 with 4 * 10^5 and 3 * 10^5 operations (full); n = 10^6 with 3 * 10^6 (stress) | Hidden potentials `x` with wrong relations only inside components: `diff == x_v - x_u`; row 01 `DSU` (weighted) and row 09 `RollbackDSU` driven in parallel (rollback) for connectivity, sizes, counts and per-component contradiction counts from a replay of the live records; rollback depth at most `floor(log2(n))`; `ParityDSU` against hidden colours and per-component odd flags |
| `<<`, `debugView` of the three structures | `printing` | Literal text: empty structures; a `WeightedDSU` with a two-level uncompressed path, a contradiction and a singleton, parents unchanged after printing; `Perm` potentials (nested); a `ParityDSU` relation; a `RollbackWeightedDSU` merge and contradiction |
| Empty structures, self relations, copies, non-commutative composition and its swapped order, `undo` of a contradiction, runtime-modulus diffs, empty-group layout | `edges` | Direct values; `sizeof` against a mirror struct without `m` |
| Preconditions | `invalid` | Out-of-range and negative vertices, negative size, `diff` across components, oversized and negative `ParityDSU`, out-of-range `parity` and `isBipartite`, empty `undo`, future `rollback`, rollback `diff` across components, out-of-range `potential` |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1; the optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-10-23 (CPython 3.14.7).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 13 assertion probes; peak 86 MB. On 2026-10-23 (seed 20261023): 15,257,795 checks per configuration |
| full, GCC 14.4.1 | PASS; peak 85 MB. On 2026-10-23 (seed 20261023): 15,257,795 checks per configuration |
| stress, one round | PASS; peak 1241 MB. On 2026-10-23 (seed 7): 59,186,521 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 20261023
python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
```

Coverage run (2026-12-21, header blob `4b302a525984`; `05-testing.md`, Coverage), the stage `029-weighteddsu coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 104 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/029-weighteddsu_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 34 branches, 10 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 20, 33, 37, 87, 96, 98, 131, 138, 145 and 164, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

Machine code (2026-12-25, header blob `90071f1ffe96`, base blob `4b302a525984`): identical against ed5217f1f54a, 3 builds, 900 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-23 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-23-ds25ds32ds52-sweep)); the implementation was written from the contract. The Library Checker statements `unionfind_with_potential` and `unionfind_with_potential_non_commutative_group` were not read (the pages render client-side).

| Source | Use |
|---|---|
| maspypy `potentialized_unionfind.hpp`, `rollback_potentialized_unionfind.hpp`; ei1333 `weighted-union-find.hpp`, `bipartite-graph.hpp`; Nyaan `union-find-with-potential.hpp`; suisen `weighted_union_find.hpp`; hitonanode `potentialized_unionfind.hpp`; tko919 `weightedunionfind.hpp`; noshi91 `potentialized_union_find.cpp` | Potentials over groups and their orientation, `size`/`count`/`groups`, rollback by time token, the 2n-node parity DSU. |
| cp-algorithms *Disjoint Set Union*, OI Wiki *并查集* | Distance to the representative, online bipartiteness by parity, extended-domain DSU. |

## Limits and Handoffs

None.

## Aliases

weighted union-find, DSU with potentials, parity DSU, online bipartiteness; 并查集, 并查集应用, 带权并查集, 边带权并查集, 种类并查集, 扩展域并查集, 奇偶并查集, 可撤销带权并查集, 二分图判定; renamed: `getSize`.

## History

- 2026-10-23: DS25 first implementation (user decisions: `ParityDSU` as a 2n-node DSU, `inv` on row 00 `Sum`/`Xor`); the review's 7 findings were fixed across the package (here `findSet` split from the recursive `root` and a negative `ParityDSU` probe); full (seed 20261023) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-10: SUP27 rename (`getSize` → `size`); full on g++ and g++-14, stress and extraction passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 86 MB) and g++-14 (peak 85 MB), one stress round (peak 1241 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `RollbackWeightedDSU::undo` on an empty history returns at once and `rollback` stops at zero records (tagged, two items under Internals), the probe `rollback-potential-past` covers a potential read after a rollback, and the evidence gives the reason `ParityDSU` prints 2n leaders. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run. The extraction `lite` stage of `029-weighteddsu.hpp` then found `RollbackWeightedDSU` at 90 lines with what it uses, the two new guards counted, so `RollbackDSU::undo` and `RollbackWeightedDSU::undo` each join two statements on one line (88 lines, tokens unchanged); a second run (`07-checks.py --only`, the same day) passed the full runs, the stress round, the extraction stages and the coverage run on that text.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header is unchanged. The run tables of 2026-11-10 (SUP25) and 2026-10-23 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 81 items and failed none, with all tasks right; the last read 7 later changes and failed none. After the final review of the same day, a new reader read the 18 changed items and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
