# 030-aggregation_queue.hpp

## Overview

This header has a queue, a stack, and a deque. A deque can add and remove elements at both ends. Each of them always knows the result of all its elements, such as the smallest one or the sum. A typical use is a window that moves over a list: each step adds an element at one end and removes one at the other. This is called sliding window aggregation, and `SWAG` is short for it. If all windows have the same length, and you need only their minimum or maximum, [`slidingMinimum`](008-monotone_stack.md) is shorter.

**Terms:**

- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Add at the back, remove at the front, and find the minimum, the sum, or a similar result</td><td><code>SWAGQueue&lt;Min&lt;int&gt;&gt; q</code><br><code>q.push(x)</code><br><code>q.pop()</code><br><code>q.allProd()</code></td><td class=mid><a href="#swagqueue">SWAGQueue</a></td></tr>
<tr><td>Add and remove at both ends, and find the minimum, the sum, or a similar result</td><td><code>SWAGDeque&lt;Min&lt;int&gt;&gt; d</code><br><code>d.pushFront(x)</code><br><code>d.popBack()</code><br><code>d.allProd()</code></td><td class=mid><a href="#swagdeque">SWAGDeque</a></td></tr>
<tr><td>Add and remove at the top only, and find the minimum, the sum, or a similar result</td><td><code>SWAGStack&lt;Min&lt;int&gt;&gt; s</code><br><code>s.push(x)</code><br><code>s.pop()</code><br><code>s.allProd()</code></td><td class=mid><a href="#swagstack">SWAGStack</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/030-aggregation_queue.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### SWAGQueue

```cpp
// Include one more header. It holds `Min`, `Max`, `Sum`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Make an empty queue. The operation `Min` makes it find the smallest element.
SWAGQueue<Min<int>> q;

// Add 5, 2, and 7 at the back.
q.push(5);
q.push(2);
q.push(7);

// Find the smallest element of the queue.
q.allProd();    // = 2

// Read the oldest element, and then the newest one.
q.front();      // = 5
q.back();       // = 7

// Remove the two oldest elements. Only the 7 is left.
q.pop();
q.pop();
q.allProd();    // = 7
```

```cpp
// Count the number of elements.
q.size();     // = 1

// Remove all elements, and ask whether the queue is empty.
q.clear();
q.empty();    // = true
```

```cpp
// Find the length of the longest range of the list 6, 4, 8, 9, 3 whose elements have a common
// divisor greater than 1. Add each element, and remove old ones until the rest has such a divisor.
SWAGQueue<Gcd<int>> g;
int longest = 0;
for (int x : {6, 4, 8, 9, 3}) {
    g.push(x);
    while (g.allProd() == 1) { g.pop(); }
    longest = max(longest, g.size());
}
longest;    // = 3
```

#### SWAGDeque

```cpp
// Make an empty deque that finds sums. Add 3 and 1 at the back, and then 5 at the front.
// The elements are now 5, 3, 1.
SWAGDeque<Sum<int>> d;
d.pushBack(3);
d.pushBack(1);
d.pushFront(5);

// Find the sum of all elements.
d.allProd();    // = 9

// Read the element at the front, and then the one at the back.
d.front();      // = 5
d.back();       // = 1

// Remove the element at the front and the one at the back. Only the 3 is left.
d.popFront();
d.popBack();
d.allProd();    // = 3
```

```cpp
// Count the number of elements.
d.size();     // = 1

// Remove all elements, and ask whether the deque is empty.
d.clear();
d.empty();    // = true
```

#### SWAGStack

```cpp
// Make an empty stack that finds the greatest element. Put 3, 8, and 5 on top, in this order.
SWAGStack<Max<int>> s;
s.push(3);
s.push(8);
s.push(5);

// Read the topmost element, which is the newest one.
s.top();        // = 5

// Find the greatest element of the stack.
s.allProd();    // = 8

// Remove the two topmost elements. Only the 3 is left.
s.pop();
s.pop();
s.allProd();    // = 3
```

```cpp
// Count the number of elements.
s.size();     // = 1

// Remove all elements, and ask whether the stack is empty.
s.clear();
s.empty();    // = true
```

### Good to Know

The most important points come first.

- **Your own operation:** `op(op(x, y), z)` and `op(x, op(y, z))` must be equal for all elements. Otherwise the results are wrong. `op(x, y)` and `op(y, x)` may differ.
- **Old references:** `front()`, `back()`, and `top()` return references. Do not use them after the next change. Store the value instead, such as `int x = q.front()`.
- **Empty structure:** removing or reading an element of it stops the program at an `assert`. But `allProd()` works, and its result is the neutral value.
- **Printing:** `cout << q` writes the elements from the front to the back, separated by spaces. For a stack, it writes them from the bottom to the top.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Amortized:** the average over all calls, so a single call can take longer.

**Names in the Calls:**

- **`M`:** the operation, such as `Min<int>`
- **`S`:** the type of the elements, such as `int`

**Symbols in the Last Column:**

- ***n*:** the number of elements

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="efca6a4f"><th rowspan="9">SWAGQueue</th><td><code>SWAGQueue&lt;M&gt; q</code></td><td>An empty queue<br><span class="more">Use it when the oldest element goes out first</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8682d387" data-bound="Q; O(1)"><td><code>q.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7f1eec59" data-bound="Q; O(1)"><td><code>q.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no elements, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="80eeffcf" data-bound="Q; O(1)"><td><code>q.front()</code><br><code class="more">const S &amp;</code></td><td>The element at the front, which is the oldest one</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5719fcf2" data-bound="Q; O(1)"><td><code>q.back()</code><br><code class="more">const S &amp;</code></td><td>The element at the back, which is the newest one</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8963ec90" data-bound="U; O(1)"><td><code>q.push(x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at the back</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="feb98129" data-bound="U; O(n)"><td><code>q.pop()</code><br><code class="more">void</code></td><td>Removes the element at the front, which is the oldest one</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="200559e1" data-bound="O(n); O(1)"><td><code>q.clear()</code><br><code class="more">void</code></td><td>Removes all elements</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c30d235d" data-bound="Q; O(1)"><td><code>q.allProd()</code><br><code class="more">S</code></td><td>The result of all elements, combined from the front to the back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2e113740"><th rowspan="11">SWAGDeque</th><td><code>SWAGDeque&lt;M&gt; d</code></td><td>An empty deque<br><span class="more">Use it when you add or remove elements at both ends</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8682d387" data-bound="Q; O(1)"><td><code>d.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7f1eec59" data-bound="Q; O(1)"><td><code>d.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no elements, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3f983e2a" data-bound="Q; O(1)"><td><code>d.front()</code><br><code class="more">const S &amp;</code></td><td>The element at the front</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d8fdb726" data-bound="Q; O(1)"><td><code>d.back()</code><br><code class="more">const S &amp;</code></td><td>The element at the back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a5afee49" data-bound="U; O(1)"><td><code>d.pushFront(x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at the front</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7e4f2358" data-bound="U; O(1)"><td><code>d.pushBack(x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at the back</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1ad82564" data-bound="U; O(n)"><td><code>d.popFront()</code><br><code class="more">void</code></td><td>Removes the element at the front</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="9278545a" data-bound="U; O(n)"><td><code>d.popBack()</code><br><code class="more">void</code></td><td>Removes the element at the back</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="35631f40" data-bound="O(n); O(1)"><td><code>d.clear()</code><br><code class="more">void</code></td><td>Removes all elements</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1c1b8493" data-bound="Q; O(1)"><td><code>d.allProd()</code><br><code class="more">S</code></td><td>The result of all elements, combined from the front to the back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2fe96b1e"><th rowspan="8">SWAGStack</th><td><code>SWAGStack&lt;M&gt; s</code></td><td>An empty stack<br><span class="more">Use it when the newest element goes out first</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="966e1f7d" data-bound="Q; O(1)"><td><code>s.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="762b117c" data-bound="Q; O(1)"><td><code>s.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no elements, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c98b4a24" data-bound="Q; O(1)"><td><code>s.top()</code><br><code class="more">const S &amp;</code></td><td>The topmost element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5453e523" data-bound="U; O(1)"><td><code>s.push(x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at the top</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e915dcad" data-bound="U; O(1)"><td><code>s.pop()</code><br><code class="more">void</code></td><td>Removes the topmost element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d02afc54" data-bound="O(n); O(1)"><td><code>s.clear()</code><br><code class="more">void</code></td><td>Removes all elements</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="72c60de7" data-bound="Q; O(1)"><td><code>s.allProd()</code><br><code class="more">S</code></td><td>The result of all elements, combined from the bottom to the top</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`030-aggregation_queue.hpp`](<../030-aggregation_queue.hpp>).
3. "In `aggregation_queue_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
5. Paste every piece only once, even if two functions need it.

```cpp
namespace aggregation_queue_detail {
    // Paste the pieces here, such as `print`.
} // namespace aggregation_queue_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>SWAGQueue</code></td><td><ol><li>In <code>aggregation_queue_detail</code>: <code>print</code> <span class="more">7–10</span></li><li><code>SWAGQueue</code> <span class="more">14–52</span></li></ol></td></tr>
<tr><td><code>SWAGDeque</code></td><td><ol><li>In <code>aggregation_queue_detail</code>: <code>print</code> <span class="more">7–10</span></li><li><code>SWAGDeque</code> <span class="more">55–102</span></li></ol></td></tr>
<tr><td><code>SWAGStack</code></td><td><ol><li>In <code>aggregation_queue_detail</code>: <code>print</code> <span class="more">7–10</span></li><li><code>SWAGStack</code> <span class="more">105–134</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS26. New header; no legacy source. No indices are exposed; every structure owns its storage and copies as an independent snapshot. Each operation asserts its preconditions once.

- `008-monotone_stack.hpp` keeps the idempotent sliding minimum; `047-persistentqueue.hpp` and `063-offline_deletion.hpp` (queue undo) are separate rows.
- Left out with reasons in [00-notes.md](00-notes.md#ds07-ds08-and-ds26-2026-10-10): random access `operator[]`, separate front and back folds (`lprod`/`rprod`), pop returning the value, iterator constructors, separate value and product types.

### Monoid Contract

- `M` provides `S`, an associative `op(a, b)` that need not be commutative, and a two-sided identity `e()`, under the stored-object contract of [000-monoids.md](000-monoids.md#monoid-contract): each structure keeps it as `m` and takes it in its only constructor `X(M mon = {})`.
- `allProd()` of an empty structure returns `e()`, so by design an empty structure and an identity product look the same; both Library Checker composite problems print `x` for an empty queue.

### Violated Preconditions

- Under `NDEBUG`, popping an empty structure is a no-op, because the pops never move the vector end below its start; `front`, `back` and `top` on an empty structure read invalid memory.
- All calls stay O(1) amortized.

### SWAGQueue

- **Input:** `SWAGQueue<M>(mon = {})`, which starts empty.
- **Methods:** `push(x)` appends at the back and `pop()` removes the front (asserts nonempty). `front()` and `back()` assert nonempty and return references valid until the next mutation. `allProd()` returns `op(oldest, ..., newest)`; `size()`, `empty()` and `clear()` complete the interface.
- **Cost:** Each element moves at most once, so `pop` is O(1) amortized and every other operation O(1) worst case.
- **Algorithm:** The back stack keeps raw values and their running product `acc`; the front stack keeps pairs of a value and the product of it and every newer front element. When `pop` finds the front stack empty, it moves the back stack across in O(k) and resets `acc`.

### SWAGDeque

- **Input:** `SWAGDeque<M>(mon = {})`, which starts empty.
- **Methods:** `pushFront`, `pushBack`, `popFront`, `popBack` (pops assert nonempty), `front`, `back`, `allProd` (front to back), `size`, `empty`, `clear`.
- **Algorithm:**
  - Both sides store pairs of a value and the product toward the middle. A pop on an empty side rebuilds both sides from the other side and gives the side that ran out `ceil(k / 2)` elements (`(k + fr.empty()) / 2` to the front).
  - The protected helpers are `frProd()` and `bkProd()` (the product of each side toward the middle, `e()` when the side is empty), `elements()` (front to back, which printing writes) and `rebalance()`, which rebuilds both sides from `elements()`.
- **Why It Works:** With potential `|size(front) - size(back)|`, which is `k` when a rebuild of `k` elements happens, at most 1 after it, and changes by at most 1 per push or pop, every operation is O(1) amortized. Moving everything to one side instead would let alternating pops cost O(n) each.

### SWAGStack

- **Input:** `SWAGStack<M>(mon = {})`, which starts empty.
- **Methods:** `push`, `pop` (asserts nonempty), `top`, `allProd` (bottom to top), `size`, `empty`, `clear`; all O(1) worst case.

### Printing

- All three structures: `os << x` writes the elements in the order `allProd` multiplies them (here oldest to newest), apart by single spaces and each by `S`'s own `<<`, nothing when empty; the `debugView` hook records them as one sequence with `out(elements)`. Both take a `const` structure, leave it unchanged and cost O(n) time and memory.
- `SWAGQueue`: The queue's protected `elements()` lists them, the front stack from its top down and then the back values, and `aggregation_queue_detail::print` writes such a list.
- `SWAGStack`: Printing writes the elements bottom to top; the protected `elements()` collects them.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `SWAGQueue::pop`: pops the front, first moving the back stack to the front when the front is empty.
  - Guard, `if (!fr.empty()) { fr.pop_back(); }`: under `NDEBUG` a pop on an empty structure returns without popping an empty vector (Violated Preconditions); with assertions on, the `assert` before it stops first, so no test reaches it.
- `SWAGDeque::popFront`: pops the front, first splitting the back half over when the front is empty.
  - Guard, `if (!fr.empty()) { fr.pop_back(); }`: under `NDEBUG` a pop on an empty structure returns without popping an empty vector (Violated Preconditions); with assertions on, the `assert` before it stops first, so no test reaches it.
- `SWAGDeque::popBack`: the same at the back.
  - Guard, `if (!bk.empty()) { bk.pop_back(); }`: under `NDEBUG` a pop on an empty structure returns without popping an empty vector (Violated Preconditions); with assertions on, the `assert` before it stops first, so no test reaches it.
- `SWAGStack::pop`: pops the top.
  - Guard, `if (!st.empty()) { st.pop_back(); }`: under `NDEBUG` a pop on an empty structure returns without popping an empty vector (Violated Preconditions); with assertions on, the `assert` before it stops first, so no test reaches it.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `fold()` (DS04/DS05/DS06/DS47 monoid pass, 2026-10-17) | `allProd()` |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/030-aggregation_queue_tester.cpp`, entry `030-aggregation_queue_tester.py` (driver `_00_contest_runner.py`; three builds; 9 assertion probes).

| Operation | Test | Oracle |
|---|---|---|
| SWAGQueue `push`, `pop`, `front`, `back`, `allProd`, `size`, `empty`, `clear` | `queueRandom<Affine>`, `queueRandom<Concat>` | `std::deque` plus a left-to-right fold after every step; affine maps mod 998244353 (Library Checker composite order) and string concatenation are both noncommutative |
| SWAGDeque `pushFront`, `pushBack`, `popFront`, `popBack`, `front`, `back`, `allProd`, `size`, `empty`, `clear` | `dequeRandom<Affine>`, `dequeRandom<Concat>` | Same |
| SWAGStack `push`, `pop`, `top`, `allProd`, `size`, `empty`, `clear` | `stackRandom<Affine>`, `stackRandom<Concat>` | Same |
| Amortized O(1) | `amortized` | Counts `op` calls on patterns that force rebuilds on alternating sides (alternate front/back pops of n elements, refill/drain on switching sides, queue with interleaved pops) and fails above `8 * operations + 8` |
| Empty product, copy and move independence, reuse after `clear`, side switching on one element; pushes of a reference into the structure's own storage (`push(back())`, 200 times per structure); default members copy-list-initialized inside an aggregate; runtime monoid state | `edges` | Direct values; ordered affine composites modulo a member modulus (7 and 1000003) in all three structures over 300 mixed operations against a left fold |
| `<<`, `debugView` of the three structures | `printing` | Literal text of `Concat` values after transfers and a deque rebuild, the empty structures, and a queue of affine pairs recorded as nested tuples |
| Preconditions | `invalid` | Pops, `front`, `back` and `top` on empty structures |

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1; the optimized, checked, and ASan/UBSan builds. The counts of checks come from the runs of 2026-10-17 (DS04/DS05/DS06/DS47, CPython 3.14.7).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 9 assertion probes; peak 78 MB. On 2026-10-17 (seed 20261017): 1,446,854 checks per configuration |
| full, GCC 14.4.1 | PASS; peak 1075 MB. On 2026-10-17 (seed 20261017): 1,446,854 checks per configuration |
| stress, one round | PASS; peak 645 MB. On 2026-10-17 (seed 7): 8,673,704 checks per configuration |
| extraction `ops`, `testers`, and `lite` | PASS |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator, and the brace check | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/030-aggregation_queue_tester.py' --mode full --seed 20261017
python3 '96-Local Testing/02-Data Structures/030-aggregation_queue_tester.py' --mode stress --seed 7
python3 '96-Local Testing/02-integration.py' --sanitizers
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6
```

Coverage run (2026-12-20, header blob `b85a4ed1702e`; `05-testing.md`, Coverage), the stage `030-aggregation_queue coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/030-aggregation_queue_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 73 lines with a counter in 2 builds, 3 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/030-aggregation_queue_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 38 branches, 13 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 27, 28, 32, 66, 67, 72, 76, 116 and 119, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 32, 72, 76: the lone `assert(!empty());` of `pop`, `popFront` and `popBack`, which runs: clang counts it taken over 870000 times in each; gcov's checked build ties its code to the next line; line 36: the guard `if (!fr.empty())` of `SWAGQueue::pop` (Internals), past a violated precondition; line 74: the guard `if (!fr.empty())` of `SWAGDeque::popFront` (Internals), past a violated precondition; line 78: the guard `if (!bk.empty())` of `SWAGDeque::popBack` (Internals), past a violated precondition; line 119: the guard `if (!st.empty())` of `SWAGStack::pop` (Internals), past a violated precondition.

Machine code (2026-12-21, header blob `5ac86dc701a5`, base blob `b85a4ed1702e`): identical against f0deb569368b, 3 builds, 2750 functions identical, 0 printing functions differ, g++-15 15.3.0 -fno-inline

Machine code (2026-12-25, header blob `52304006c2c2`, base blob `5ac86dc701a5`): identical against ed5217f1f54a, 3 builds, 617 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-10 by the completeness sweep ([00-sources.md](00-sources.md)); the implementation was written from the contract.

| Source | Use |
|---|---|
| Library Checker `queue_operate_all_composite`, `deque_operate_all_composite` task statements | Fold order (oldest map applied first) and the empty-fold answer. |
| noshi91 `stack_aggregation`, `queue_aggregation` | `top`, `empty` and the two-stack queue layout. |
| ei1333 `deque-operate-aggregation`, suisen `deque_aggregation`/`queue_aggregation`, Nyaan `slide-window-aggregation-deque`, tko919 `dequeswag`, maspypy `sliding_window_aggregation` | `size`, `empty`, `front`, `back`, `clear` and the half-split rebuild with its potential argument. |
| cp-algorithms, Minimum stack / Minimum queue | Two-stack queue reduction. |

## Limits and Handoffs

None.

## Aliases

sliding window aggregation, SWAG, two-stack queue, minimum queue, minimum stack; 双栈模拟队列, 双栈队列, 滑动窗口聚合, 双栈双端队列.

## History

- 2026-10-10: DS26 first implementation and verification.
- 2026-10-10: DS26 review: no defects; the deque's per-side helper folds became `frFold`/`bkFold` to mark them internal.
- 2026-10-17: DS04/DS05/DS06/DS47 monoid pass (stored-object contract, `allProd` name, stateful tests). Review fix: `SWAGQueue::push` read its argument after `push_back` could reallocate, so `push(back())` used freed memory (ASan); it now combines first, with a regression test, and the constructors stay implicit so default members still copy-list-initialize. Full (seed 20261017) on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (3 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 78 MB) and g++-14 (peak 1075 MB), one stress round (peak 645 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21. On 2026-12-21 the four `if (!...empty())` guards of the `pop` operations got their `// guard` tags and Internals items; `06-compare.py same --printing` then gave the `Machine code` line, which stands for the coverage run of the blob before it.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `SWAGDeque` has the data line of its two sides. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the printing stage, whose `Machine code` line above stands for the coverage run.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header is unchanged. The run tables of 2026-11-10 (SUP25) and 2026-10-17 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 70 items and failed 1, with all tasks right; the second read the 12 changed items and failed none. After the final review of the same day, a new reader read the 13 changed items and failed 1; the last one read 1 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
