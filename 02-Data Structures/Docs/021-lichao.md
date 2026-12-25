# 021-lichao.hpp

## Overview

This header keeps a set of lines `y = m * x + b`. At any position `x`, it finds the smallest value that a line has there. A line can also count only at some of the positions, and is then called a segment. You can add lines at any time and in any order. With `LiChaoTree<true>`, you find the greatest value instead. `PerLiChaoTree` keeps every version, and `LiChaoTreeCompressed` also finds which line has the smallest value. If the slopes `m` arrive in order, [`MonotoneCHT`](022-convexhulltrick.md) is faster. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Line `{m, b}`:** the function `m * x + b`. The line `{2, 1}` has the value 7 at `x = 3`.
- **Range `[l, r)` of `x`:** the whole numbers from `l` up to `r - 1`. The range `[1, 4)` holds 1, 2, and 3. If a problem includes both ends `l` and `r`, this is the range `[l, r + 1)` here.
- **Segment:** a line that counts only at the positions of a range `[l, r)`.
- **Parabola:** the function `a * (x - p)^2 + c`. With `a = 1`, `p = 3`, and `c = 2`, it has the value 3 at `x = 4`.
- **Version:** one state of the data. The versions have the numbers 0, 1, 2, and so on, in the order in which they were made.
- **Id:** the number of a line. The first line added has the id 0, the next one has the id 1, and so on.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the smallest value of all lines at any whole number <code>x</code> in the range <code>[lo, hi)</code></td><td><code>LiChaoTree&lt;&gt; t(lo, hi)</code><br><code>t.query(x)</code></td><td class=mid><a href="#lichaotree">LiChaoTree</a></td></tr>
<tr><td>Find the greatest value of all lines at any whole number <code>x</code> in the range <code>[lo, hi)</code></td><td><code>LiChaoTree&lt;true&gt; t(lo, hi)</code><br><code>t.query(x)</code></td><td class=mid><a href="#lichaotree">LiChaoTree</a></td></tr>
<tr><td>Find the smallest value of <code>a * (x - p)^2 + c</code> over many pairs of <code>p</code> and <code>c</code></td><td><code>LiChaoTree&lt;&gt; s(lo, hi)</code><br><code>s.addParabola(a, p, c)</code><br><code>s.queryParabola(a, x)</code></td><td class=mid><a href="#lichaotree">LiChaoTree</a></td></tr>
<tr><td>Take back the line that you added last</td><td><code>LiChaoTree&lt;false, true&gt; u(lo, hi)</code><br><code>u.undo()</code></td><td class=mid><a href="#lichaotree">LiChaoTree</a></td></tr>
<tr><td>Let a line count only at the positions of a range <code>[l, r)</code></td><td><code>t.addSegment(l, r, {m, b})</code></td><td class=mid><a href="#lichaotree">LiChaoTree</a></td></tr>
<tr><td>Keep every version, and find the smallest value at <code>x</code> in any of them</td><td><code>PerLiChaoTree&lt;&gt; p(lo, hi)</code><br><code>p.query(v, x)</code></td><td class=mid><a href="#perlichaotree">PerLiChaoTree</a></td></tr>
<tr><td>Find the smallest value and the line that has it, at positions that you know in advance</td><td><code>LiChaoTreeCompressed&lt;&gt; c(points)</code><br><code>c.query(x)</code></td><td class=mid><a href="#lichaotreecompressed">LiChaoTreeCompressed</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/021-lichao.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### LiChaoTree

```cpp
// Make a tree without lines, for the positions from -10 to 10.
LiChaoTree<> t(-10, 11);

// Add the lines 2 * x + 1 and -x + 4.
t.addLine({2, 1});
t.addLine({-1, 4});

// At x = 0, the lines have the values 1 and 4. Find the smaller one.
t.query(0);    // = 1

// At x = 5, they have the values 11 and -1.
t.query(5);    // = -1

// Add a line with the value -10 everywhere, but let it count only in the range [2, 4).
t.addSegment(2, 4, {0, -10});
t.query(3);    // = -10
t.query(4);    // = 0
```

```cpp
// Make another tree for the same positions. Its only line has the value -5 everywhere.
LiChaoTree<> other(-10, 11);
other.addLine({0, -5});

// Add all lines of `other` to the first tree.
t.merge(other);
t.query(4);    // = -5

// Make a tree that finds the greatest value, which is the first `true`.
// The second `true` allows calls of `undo`.
LiChaoTree<true, true> u(0, 10);

// Add the line x and a line with the value 5 everywhere. Find the greater value at x = 2.
u.addLine({1, 0});
u.addLine({0, 5});
u.query(2);    // = 5

// Take back the line that was added last.
u.undo();
u.query(2);    // = 2
```

```cpp
// Add the parabolas (x - 3)^2 + 2 and (x - 8)^2. The arguments are `a`, `p`, and `c`.
LiChaoTree<> s(0, 10);
s.addParabola(1, 3, 2);
s.addParabola(1, 8, 0);

// At x = 4, the parabolas have the values 3 and 16. Find the smaller one.
// The first argument is again `a`, which is 1 for both.
s.queryParabola(1, 4);    // = 3

// Make the line 2 * x + 1 without a tree, and find its value at x = 3.
LiChaoTree<>::Line f{2, 1};
f.eval(3);                // = 7
```

```cpp
// Use functions of your own, here c + sqrt(x + s). Two such functions cross at most once.
struct Root {
    double c, s;
    double eval(lng x) const { return c + std::sqrt(double(x) + s); }
};

// Add 2 + sqrt(x) and sqrt(x + 9). Find the greatest value at x = 0, and then at x = 16.
LiChaoTree<true, false, Root> w(0, 100);
w.addLine({2, 0});
w.addLine({0, 9});
w.query(0);     // = 3
w.query(16);    // = 6
```

#### PerLiChaoTree

```cpp
// Make a tree for the positions from 0 to 9, and make room for 100 tree nodes.
PerLiChaoTree<> p(0, 10);
p.reserve(100);

// Make version 1 from version 0, with the line x. The result is the number of the new version.
int v1 = p.addLine(0, {1, 0});    // = 1

// Make version 2 from version 0 too, with a line that has the value 5 everywhere.
int v2 = p.addLine(0, {0, 5});    // = 2

// Find the smallest value at x = 7 in version 1, and then in version 2.
p.query(v1, 7);                   // = 7
p.query(v2, 7);                   // = 5
```

```cpp
// Make version 3 from version 1. Its new line has the value 1, but counts only in the range [3, 6).
int v3 = p.addSegment(v1, 3, 6, {0, 1});    // = 3
p.query(v3, 4);                             // = 1

// Make version 4 from version 0, with the parabola (x - 3)^2 + 2.
int v4 = p.addParabola(0, 1, 3, 2);         // = 4

// Find the smallest value at x = 4 in version 4. The second argument is the `a` of the parabolas.
p.queryParabola(v4, 1, 4);                  // = 3
```

#### LiChaoTreeCompressed

```cpp
// Make a tree for the positions in a list. You can only ask for these positions.
vector<lng> points = {10, 1000000000000, -5};
LiChaoTreeCompressed<> c(points);

// Add the line x, which gets the id 0, and a line with the value 20, which gets the id 1.
c.addLine({1, 0});
c.addLine({0, 20});

// Find the smallest value at x = 10, and the id of the line that has it.
c.query(10);               // = (10, 0)
c.query(1000000000000);    // = (20, 1)

// Add a line with the value -100 that counts only at the positions from -10 to -1.
// It gets the id 2.
c.addSegment(-10, 0, {0, -100});
c.query(-5);               // = (-100, 2)
```

```cpp
// Make a tree that allows calls of `undo`. Add the parabolas x^2 and (x - 10)^2 + 3.
LiChaoTreeCompressed<false, true> d(points);
d.addParabola(1, 0, 0);
d.addParabola(1, 10, 3);

// At x = 10, the parabolas have the values 100 and 3. Find the smaller one and its id.
d.queryParabola(1, 10);    // = (3, 1)

// Take back the second parabola.
d.undo();
d.queryParabola(1, 10);    // = (100, 0)
```

### Good to Know

The most important points come first.

- **Large numbers:** `m * x` and `m * x + b` must fit into 64 bits at every position where the line counts. This holds even for positions that you never ask for, or the results are wrong. So make the range `[lo, hi)` no longer than you need. A parabola is stored as the line with `m = -2 * a * p` and `b = a * p^2 + c`. This line must fit too.
- **Parabolas:** all parabolas of a tree must have the same `a`, and `queryParabola` needs this `a` too. Never put lines and parabolas into the same tree, or into the same version of a `PerLiChaoTree`.
- **Valid positions:** `x` must be in the range `[lo, hi)`. For `LiChaoTreeCompressed`, it must be one of the points. Otherwise the program stops at an `assert`.
- **Undo:** it needs `true` as the second argument in the angle brackets, as in `LiChaoTree<false, true>`. One call takes back one `addLine`, `addParabola`, `addSegment`, or `merge`. Without such a call left, the program stops at an `assert`.
- **No line there:** if no line counts at `x`, the result is the constant `t.NONE`, so compare with it before you calculate with the result. It is the greatest possible number, or the smallest possible one in a tree for the greatest value.
- **Merging many trees:** always merge the smaller tree into the larger one. The other way can be very slow. Before `t.merge(other)`, write `if (t.fs.size() < other.fs.size()) { swap(t, other); }`. Here, `fs` is the list of the lines of a tree.
- **Other functions:** the last argument in the angle brackets can be a struct of your own with a function `eval(x)`. Any two of these functions may cross at most once.
- **Printing:** `cout << t` writes `m` and `b` of every line, in the order in which you added them. After a `merge`, the order can be different.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`T`:** the type of the values. It is `lng` unless you use functions of your own

**Symbols in the Last Column:**

- ***C*:** the number of positions, which is `hi - lo`
- ***n*:** the number of lines
- ***q*:** the number of points
- ***s*:** the number of lines that are segments
- ***w*:** the number of tree nodes that `merge` or `undo` reads or changes, or that `reserve` makes room for

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="0808b3b7" data-bound="S; O(n + s * log(C)), O(n * log(C) + s * log(C)^2) for trees with undo"><th rowspan="10">LiChaoTree</th><td><code>LiChaoTree&lt;&gt; t(lo, hi)</code></td><td>A tree without lines, for the whole numbers <code>x</code> in the range <code>[lo, hi)</code><br><span class="more">Use it when you know the range of the positions, but not the positions themselves</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i> + <i>s</i> log&nbsp;<i>C</i>)<br>O(<i>n</i> log&nbsp;<i>C</i> + <i>s</i> log<sup>2</sup>&nbsp;<i>C</i>) for trees with undo</span></td></tr>
<tr data-seen="2fc74d28"><td><code>LiChaoTree&lt;&gt;::Line f{m, b}</code></td><td>The line <code>m * x + b</code><br><code>cin &gt;&gt; f</code> reads <code>m</code> and then <code>b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="dccf0e98" data-bound="O(1); O(1)"><td><code>f.eval(x)</code><br><code class="more">T</code></td><td>The value of the line at <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="eeb483b4" data-bound="U; O(1), O(log(C)) for trees with undo"><td><code>t.addLine({m, b})</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)<br>O(log&nbsp;<i>C</i>) for trees with undo</span></td></tr>
<tr data-seen="9781d225" data-bound="U; O(1), O(log(C)) for trees with undo"><td><code>t.addParabola(a, p, c)</code><br><code class="more">void</code></td><td>Adds the parabola <code>a * (x - p)^2 + c</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)<br>O(log&nbsp;<i>C</i>) for trees with undo</span></td></tr>
<tr data-seen="7209a354" data-bound="O(log(C)^2); O(log(C)), O(log(C)^2) for trees with undo"><td><code>t.addSegment(l, r, {m, b})</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, which counts only in the range <code>[l, r)</code></td><td class=time>O(log<sup>2</sup>&nbsp;<i>C</i>)<br><span class="more">O(log&nbsp;<i>C</i>)<br>O(log<sup>2</sup>&nbsp;<i>C</i>) for trees with undo</span></td></tr>
<tr data-seen="9ffbcbdc" data-bound="O(w); O(w)"><td><code>t.merge(other)</code><br><code class="more">void</code></td><td>Adds all lines of the tree <code>other</code>, which must have the same <code>lo</code> and <code>hi</code></td><td class=time>O(<i>w</i>)<br><span class="more">O(<i>w</i>)</span></td></tr>
<tr data-seen="4301c58c" data-bound="O(w); O(1)"><td><code>t.undo()</code><br><code class="more">void</code></td><td>Takes back the last call of <code>addLine</code>, <code>addParabola</code>, <code>addSegment</code>, or <code>merge</code></td><td class=time>O(<i>w</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="eb12f94f" data-bound="Q; O(1)"><td><code>t.query(x)</code><br><code class="more">T</code></td><td>The smallest value of all lines at <code>x</code>, or the greatest one for <code>LiChaoTree&lt;true&gt;</code><br><code>NONE</code> if no line counts at <code>x</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ac46ac18" data-bound="Q; O(1)"><td><code>t.queryParabola(a, x)</code><br><code class="more">T</code></td><td>The smallest value of all parabolas at <code>x</code>, or the greatest one for <code>LiChaoTree&lt;true&gt;</code><br><code>NONE</code> if there is no parabola</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4c9f24c5"><th rowspan="7">PerLiChaoTree</th><td><code>PerLiChaoTree&lt;&gt; p(lo, hi)</code></td><td>A tree whose version 0 has no lines, for the whole numbers <code>x</code> in the range <code>[lo, hi)</code><br><span class="more">Use it when you still need older versions after a change</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i> log&nbsp;<i>C</i> + <i>s</i> log<sup>2</sup>&nbsp;<i>C</i>)</span></td></tr>
<tr data-seen="d7787d5b" data-bound="O(w); O(w)"><td><code>p.reserve(nodes)</code><br><code class="more">void</code></td><td>Makes room for that many tree nodes, which saves time and memory while the tree grows</td><td class=time>O(<i>w</i>)<br><span class="more">O(<i>w</i>)</span></td></tr>
<tr data-seen="fe849327" data-bound="U; O(log(C))"><td><code>p.addLine(v, {m, b})</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the line <code>m * x + b</code><br>Returns the number of the new version</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(log&nbsp;<i>C</i>)</span></td></tr>
<tr data-seen="5fc93bd4" data-bound="U; O(log(C))"><td><code>p.addParabola(v, a, p, c)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the parabola <code>a * (x - p)^2 + c</code><br>Returns the number of the new version</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(log&nbsp;<i>C</i>)</span></td></tr>
<tr data-seen="24695d3e" data-bound="O(log(C)^2); O(log(C)^2)"><td><code>p.addSegment(v, l, r, {m, b})</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with a line that counts only in the range <code>[l, r)</code><br>Returns the number of the new version</td><td class=time>O(log<sup>2</sup>&nbsp;<i>C</i>)<br><span class="more">O(log<sup>2</sup>&nbsp;<i>C</i>)</span></td></tr>
<tr data-seen="3cbb3b73" data-bound="Q; O(1)"><td><code>p.query(v, x)</code><br><code class="more">T</code></td><td>The smallest value at <code>x</code> in version <code>v</code>, or the greatest one for <code>PerLiChaoTree&lt;true&gt;</code><br><code>NONE</code> if no line of version <code>v</code> counts at <code>x</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5af4bb0c" data-bound="Q; O(1)"><td><code>p.queryParabola(v, a, x)</code><br><code class="more">T</code></td><td>The smallest value of all parabolas of version <code>v</code> at <code>x</code><br>The greatest value instead for <code>PerLiChaoTree&lt;true&gt;</code><br><code>NONE</code> if version <code>v</code> has no parabola</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9367c279" data-bound="S; O(n + m), O(m + n * log(m) + s * log(m)^2) for trees with undo; m -&gt; q"><th rowspan="7">LiChaoTreeCompressed</th><td><code>LiChaoTreeCompressed&lt;&gt; c(points)</code></td><td>A tree without lines, for the positions in the list <code>points</code><br><span class="more">Use it when you need the id of the line, or when the positions are very far apart</span></td><td class=time>O(<i>q</i> log&nbsp;<i>q</i>)<br><span class="more">O(<i>n</i> + <i>q</i>)<br>O(<i>q</i> + <i>n</i> log&nbsp;<i>q</i> + <i>s</i> log<sup>2</sup>&nbsp;<i>q</i>) for trees with undo</span></td></tr>
<tr data-seen="b57c7f33" data-bound="U; O(1), O(log(m)) for trees with undo; m -&gt; q"><td><code>c.addLine({m, b})</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, which gets the next id</td><td class=time>O(log&nbsp;<i>q</i>)<br><span class="more">O(1)<br>O(log&nbsp;<i>q</i>) for trees with undo</span></td></tr>
<tr data-seen="42968e98" data-bound="U; O(1), O(log(m)) for trees with undo; m -&gt; q"><td><code>c.addParabola(a, p, c)</code><br><code class="more">void</code></td><td>Adds the parabola <code>a * (x - p)^2 + c</code>, which gets the next id</td><td class=time>O(log&nbsp;<i>q</i>)<br><span class="more">O(1)<br>O(log&nbsp;<i>q</i>) for trees with undo</span></td></tr>
<tr data-seen="6864ced8" data-bound="O(log(m)^2); O(1), O(log(m)^2) for trees with undo; m -&gt; q"><td><code>c.addSegment(l, r, {m, b})</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, which counts only in the range <code>[l, r)</code>, and gets the next id</td><td class=time>O(log<sup>2</sup>&nbsp;<i>q</i>)<br><span class="more">O(1)<br>O(log<sup>2</sup>&nbsp;<i>q</i>) for trees with undo</span></td></tr>
<tr data-seen="98c7a2a9" data-bound="O(w); O(1)"><td><code>c.undo()</code><br><code class="more">void</code></td><td>Takes back the last call of <code>addLine</code>, <code>addParabola</code>, or <code>addSegment</code><br>The next line that you add gets the id of the line that you took back</td><td class=time>O(<i>w</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c74e367e" data-bound="Q; O(1); m -&gt; q"><td><code>c.query(x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all lines at <code>x</code>, and the id of the line that has it<br>The greatest value instead for <code>LiChaoTreeCompressed&lt;true&gt;</code><br>If several lines have this value, the smallest of their ids<br>The pair (<code>NONE</code>, -1) if no line counts at <code>x</code></td><td class=time>O(log&nbsp;<i>q</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="460d73a0" data-bound="Q; O(1); m -&gt; q"><td><code>c.queryParabola(a, x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all parabolas at <code>x</code>, and the id of the parabola that has it<br>The greatest value instead for <code>LiChaoTreeCompressed&lt;true&gt;</code><br>The pair (<code>NONE</code>, -1) if there is no parabola</td><td class=time>O(log&nbsp;<i>q</i>)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `021-lichao_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

You write the type of the values in the angle brackets, and you pass `m` and `b` without braces.

```cpp
// Make a tree for the positions from -10 to 10, and add the lines 2 * x + 1 and -x + 4.
// At x = 5, they have the values 11 and -1. Find the smaller one.
LiChaoTreeLite<lng> tl(-10, 11);
tl.addLine(2, 1);
tl.addLine(-1, 4);
tl.query(5);    // = -1
```

**Lines** counts the whole struct and all other code that it needs, without blank lines.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="c91f656c"><td><code>LiChaoTreeLite&lt;lng&gt; tl(lo, hi)</code></td><td>Takes lines, segments, and parabolas, but no functions of your own<br>For the greatest value, write <code>LiChaoTreeLite&lt;lng, true&gt;</code><br>To allow <code>undo</code>, write <code>LiChaoTreeLite&lt;lng, false, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>83</td></tr>
<tr data-seen="e7df9ac4"><td><code>PerLiChaoTreeLite&lt;lng&gt; pl(lo, hi)</code></td><td>Takes lines, segments, and parabolas, but no functions of your own<br>For the greatest value, write <code>PerLiChaoTreeLite&lt;lng, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>67</td></tr>
<tr data-seen="92110705"><td><code>LiChaoTreeCompressedLite&lt;lng&gt; cl(points)</code></td><td>Takes lines, segments, and parabolas, but no functions of your own<br>For the greatest value, write <code>LiChaoTreeCompressedLite&lt;lng, true&gt;</code><br>To allow <code>undo</code>, write <code>LiChaoTreeCompressedLite&lt;lng, false, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>81</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`021-lichao.hpp`](<../021-lichao.hpp>). A row under Lite File counts the lines of the Lite file.
3. "In `lichao_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste every piece only once, even if two functions need it.

```cpp
namespace lichao_detail {
    // Paste the pieces here, such as `Line`.
} // namespace lichao_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="3">This File</th><td><code>LiChaoTree</code></td><td><ol><li>In <code>lichao_detail</code>: <code>Line</code> <span class="more">7–16</span>, <code>NONE</code> <span class="more">18–19</span>, <code>better</code> <span class="more">21–22</span>, <code>plusSquare</code> <span class="more">25–28</span>, <code>query</code> <span class="more">31–42</span>, <code>print</code> <span class="more">45–48</span>, <code>view</code> <span class="more">51–57</span></li><li><code>LiChaoTree</code> <span class="more">62–172</span></li></ol></td></tr>
<tr><td><code>PerLiChaoTree</code></td><td><ol><li>In <code>lichao_detail</code>: <code>Line</code> <span class="more">7–16</span>, <code>NONE</code> <span class="more">18–19</span>, <code>better</code> <span class="more">21–22</span>, <code>plusSquare</code> <span class="more">25–28</span>, <code>query</code> <span class="more">31–42</span>, <code>print</code> <span class="more">45–48</span>, <code>view</code> <span class="more">51–57</span></li><li><code>PerLiChaoTree</code> <span class="more">176–256</span></li></ol></td></tr>
<tr><td><code>LiChaoTreeCompressed</code></td><td><ol><li>In <code>lichao_detail</code>: <code>Line</code> <span class="more">7–16</span>, <code>NONE</code> <span class="more">18–19</span>, <code>better</code> <span class="more">21–22</span>, <code>plusSquare</code> <span class="more">25–28</span>, <code>query</code> <span class="more">31–42</span>, <code>print</code> <span class="more">45–48</span>, <code>view</code> <span class="more">51–57</span></li><li><code>LiChaoTreeCompressed</code> <span class="more">260–368</span></li></ol></td></tr>
<tr><th rowspan="3">Lite File</th><td><code>LiChaoTreeLite</code></td><td><ol><li><code>LiChaoTreeLite</code> <span class="more">7–102</span></li></ol></td></tr>
<tr><td><code>PerLiChaoTreeLite</code></td><td><ol><li><code>PerLiChaoTreeLite</code> <span class="more">106–187</span></li></ol></td></tr>
<tr><td><code>LiChaoTreeCompressedLite</code></td><td><ol><li><code>LiChaoTreeCompressedLite</code> <span class="more">191–286</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS11. Rewrite of the unchanged legacy extraction (`OLD/algorithms.cpp:3935-4116`, `4232-4423`): three Li Chao trees over one function type `F`, each keeping one envelope chosen by `MAX`. The header has no ISA code, reduction or dispatch threshold, so the Contest profile requires no benchmark. Each call asserts its preconditions once.

- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions) (user decision 2026-10-28): real x coordinates, line deletion, node-pool reset. Minimum over an x-range and lazy-tag extended trees are planned Esoteric row 74 (`ExtendedLiChaoTree`).

### Function Type and Envelope

- `F` is copyable and has `T eval(lng x) const`; `T` is ordered by `<` and has `std::numeric_limits`. Coordinates (`x`, `lo`, `hi`, the compressed points) are `lng` whatever `T` is (user decision 2026-12-21). The default `Line<T = lng> {m, b}` holds `m` and `b` in `T` and evaluates `m * T(x) + b`; it lives in `lichao_detail` and is public as each tree's `Line`, which is `Line<T>` for the tree's value type `T` (`LiChaoTree<>::Line` is `Line<lng>`). A tree of real slopes takes `F = lichao_detail::Line<double>` or `Line<long double>` (Floating Values).
- Calls take an `F` (`addLine({m, b})`). Tested types are `lng` lines and parabolas, `double` and `long double` lines, and `double` parabolas; other integer `T` are untested.
- Single crossing: for any two stored functions `f` and `g`, the domain points where `f` is strictly better than `g` form a prefix or a suffix of the domain. Any two lines qualify, and so do parabolas `a (x - p)^2 + c` with a common `a` (Parabola Reduction). Every value at every domain point a function covers is finite, exact for integer `T` (no overflow), and strictly between `NONE` and the opposite limit.
- `MAX = false` keeps the lower envelope and `true` the upper one; `better` is strict `<` or `>`. `NONE` is `std::numeric_limits<T>::max()` for min or `lowest()` for max, returned when no stored function covers `x`; it never collides with a value, because values stay strictly inside it.
- Each node keeps the function that is better at its midpoint (`std::midpoint(l, r)`, the upper of the two middle points for even length). The loser can win only on one side, which the comparison at the left end decides, and moves down one level. Insertion therefore touches one root path, and every domain point's optimum lies on its root path. Ties keep the stored function in `LiChaoTree` and `PerLiChaoTree`; `LiChaoTreeCompressed` compares in the total order (value, then smaller id) instead (Smallest Id).

### Smallest Id

`LiChaoTreeCompressed::query` and its Lite form return the smallest id among the functions covering `x` that attain the optimum (Luogu P4097, which asks for that id; user decision 2026-12-21). Both `better` and `query` compare in the total order (value, then smaller id).

- Under single crossing the points where `f` comes first in that order are again a prefix or a suffix: they are the points where `f` is strictly better, together with the points of a tie when `f` has the smaller id, and those ties lie between `f`'s strictly better points and `g`'s. So the Li Chao invariant holds for that order, and the first function in it along the root path of `x` is the first among all functions covering `x`.
- With floating `T` the order compares computed values, so the id is the smallest among the functions on the root path whose computed values equal the answer.

### Floating Values

- With floating `T` (a `Line<double>` or `Line<long double>` tree, a Lite form over `double` or `long double`, or any `F` returning one) the trees compare computed values.
  - Domain: every `m` and `b` finite and no `m * x + b` overflowing `T` at a point the function covers; `x` is converted to `T`, which rounds beyond 2^53 for `double`.
  - Tie rule: `better` is strict on the computed values, so of two equal computed values the stored function stays (in the compressed tree the smaller id, Smallest Id), and `query` returns the computed value of a stored function covering `x` (with its id in the compressed tree), the best computed value on the root path.
- Rounding can break single crossing near a crossing, so a function may move down the wrong side of a node. The answer is still within `((2 + 4 R) L + 1) E` of the exact optimum.
  - Here E bounds the rounding error of one evaluation (about 1.5 eps (abs(m x) + abs(b)) at most, eps of `T`, for the largest such value over the stored functions and the coordinates), L is the number of levels (at most bit_width(C) + 1, or bit_width(bit_ceil(m)) + 1 in the compressed tree),
  - R is 1 for `LiChaoTree` and `PerLiChaoTree` and, for `LiChaoTreeCompressed`, the largest (xs[r - 1] - xs[md]) / (xs[md] - xs[l]) over its nodes [l, r) with md the node's middle point (1 for equally spaced points, large for clustered ones).
- Argument: a function f leaves a node to the side away from `x` only when it is computed better than the function g continuing toward `x` at the left end l and computed worse at the middle md.
  - So the exact f - g is below 2 E at l and at least -2 E at md; being linear, it is at least -2 E on [l, md] and at least -(2 + 4 R) E on the right part, where (x - md) / (md - l) <= R (for the integer range, x <= r - 1 and md - l = floor((r - l) / 2) give R = 1).
  - Later losers at the same node compare through the same computed values, so the loss at a node does not add up, and following the optimum down the root path of `x` loses at most that much per level; the returned computed value lies within E of its exact value.
  - The argument takes each function's computed value at a point to be the same at every evaluation, as without contraction; the tester's `native` build, where GCC may contract `m * T(x) + b` to a fused multiply-add, checks the bound there too.
- Integer `T` keeps exact results.

### Parabola Reduction

Parabolas a (x - p)^2 + c that share one a are lines plus a common term: a (x - p)^2 + c = (-2 a p) x + (a p^2 + c) + a x^2, and a x^2 is the same for every function at a given x.

- So a tree of the lines {-2 a p, a p^2 + c} answers the minimum or maximum of the parabolas at x as `query(x) + a * x * x` (unless `query` returns `NONE`), for a of either sign and a = 0, and the same holds for every convex hull trick (`MonotoneCHT` and `LineContainer` of row 22 too); it lets a Lite form, which takes lines only, serve parabolas (user decision 2026-12-21).
- Domain: -2 a p, a p^2 + c, every m x + b and the final sum exact in `T`; `lichao_detail::plusSquare` (and the Lite forms' `W`) computes a p^2 + c and the sum y + a x^2 in `lll` for integer `T`, so a p^2 and a x^2 alone may exceed `T`.
- The tester's `parabolaReduction` checks it for `LiChaoTree` and `LiChaoTreeLite`, both `MAX` values, with a negative, zero and positive a.
- The wrappers `addParabola` and `queryParabola` (user decision 2026-12-21, after hitonanode's `add_convex_parabola` and `parabola_lower_bound`) write the reduction once in every tree over lines and every Lite form, and in row 22's structures.

### Violated Preconditions

Under `NDEBUG`, termination still holds. With `lo >= hi` every segment is empty, and insertions stop where the midpoint reaches the left end; the range halves or is already degenerate at each level, so every path stays within 64 levels and each `addLine` creates at most one node (path copying one per level).

- A query outside the domain walks one root path and returns a meaningless value. A bad version id reads `roots` out of range.
- A compressed query at a non-point walks from the leaf of the next larger point and evaluates `F` at `x` (a meaningless value); above the last point it starts from leaf `m`, which is out of range when `m` is a power of two, as with `vector::operator[]`.
- Overflowing or NaN values break the comparisons, not termination.

### LiChaoTree

- **Input:** `LiChaoTree<MAX = false, UNDO = false, F = Line>`. `LiChaoTree(lo, hi)`: the domain is the integers `[lo, hi)`; asserts `lo < hi` and accepts any `lng` bounds, so `x <= LLONG_MAX - 1`. `std::midpoint` never overflows, and a node is a leaf when its midpoint equals its left end, so the depth is at most 64.
- **Fields:** Nodes are created on demand: `t` holds `{function id, left, right}` per node (an offset into `t`, -1 for none) with the root at 0, and `fs` holds the inserted functions.
- **Methods:**
  - `addLine(f)`: O(log(C)) with C = hi - lo; creates at most one node.
  - `addSegment(l, r, f)`: `f` covers `[l, r)` intersected with `[lo, hi)`; an empty intersection stores `f` and changes nothing else. O(log(C)^2) time and O(log(C)) nodes.
  - `query(x)`: asserts `lo <= x < hi`; returns the best value at `x` or `NONE`. O(log(C)).
  - `addParabola(a, p, c)` and `queryParabola(a, x)` exist for `F = Line` only (`requires`): the first adds a (x - p)^2 + c as the line `{-2 a p, a p^2 + c}`, the second returns `query(x) + a x^2`, or `NONE` when `query` does (Parabola Reduction). Every parabola of a tree shares one `a`, the one passed to `queryParabola`.
  - `merge(o)`: inserts every function stored in a node of `o` at that node's position in `*this`, creating the path, so a function only moves down. Asserts `this != &o` and equal domains; `o` is unchanged. Cost: O(nodes of o) plus one step per level a function moves down, at most log(C) per function over its lifetime.
  - `undo()`: needs `UNDO = true` (`static_assert`). Reverts the latest `addLine`, `addSegment` or `merge` not yet reverted, restoring every node write and removing the nodes and functions it added, in O(writes of that call). Asserts there is a call to revert; under `NDEBUG` it returns.
- **Cost:**
  - `merge`: Merging the smaller tree into the larger (`std::swap` the objects first) gives O(N * (log(N) + log(C))) over a tree DP of N functions (OI Wiki). Copying node by node keeps trees independent objects (user decision 2026-10-28, against one shared node pool). Trees own separate node arrays, so `merge` copies `o` node by node: merging a large accumulated tree into each new small one costs Θ(N^2) node copies, and callers merge the smaller tree into the larger. OI Wiki's pointer-sharing merge is O(N * log(C)) in any order but needs one node pool for all trees.
  - With `UNDO`, each call records its sizes and every node write logs `(slot, old value)`: at most log(C) + 1 pairs per line, O(log(C)^2) per segment and O(nodes of o + moves) per merge.
  - Memory: O(n + s * log(C)) `int` triples for n calls with s segments, plus the log.
- **Algorithm:** Protected helpers: `newNode` (appends a node), `set` (a logged node write), `save` (the sizes an `undo` restores), `better`, `descend` (the insertion of one function into a subtree), `segment` (the nodes a segment covers) and `absorb` (the descent of `merge`).

### PerLiChaoTree

- **Input:** `PerLiChaoTree<MAX = false, F = Line>`. `PerLiChaoTree(lo, hi)`: domain as in `LiChaoTree`; version 0 is empty.
- **Methods:**
  - `reserve(nodes)` (user decision 2026-10-28) reserves storage for `nodes` nodes, as row 18's persistent trees do, and changes no result.
  - `addLine(ver, f)` and `addSegment(ver, l, r, f)` assert `0 <= ver < roots.size()` and return the new version id (`roots.size() - 1`); earlier versions never change. Path copying creates O(log(C)) nodes per line and O(log(C)^2) per segment; an empty segment returns a new id sharing `ver`'s root.
  - `query(ver, x)`: asserts a valid version and `lo <= x < hi`. O(log(C)).
  - `addParabola(ver, a, p, c)` (returning the new version id) and `queryParabola(ver, a, x)`, for `F = Line` only, as in `LiChaoTree`.
  - `LiChaoTree::query` and `PerLiChaoTree::query` return the value only; only `LiChaoTreeCompressed` returns a line id (user decision 2026-10-28).
- **Algorithm:** Protected helpers: `copy` (a new node copying node `v`, or an empty one), `better`, `descend` and `segment` (the path-copying insertions).

### LiChaoTreeCompressed

- **Input:**
  - `LiChaoTreeCompressed<MAX = false, UNDO = false, F = Line>`. Kept beside `LiChaoTree` for its other domain, a known point set instead of an integer range (`03-cpp.md`, One API per Operation; `duplicates.md`, Recorded Decisions, Keeps).
  - `LiChaoTreeCompressed(xs)`: sorts and deduplicates the m query points in O(m * log(m)). The tree is a perfect binary tree over `sz = bit_ceil(max(m, 1))` leaves, padded with the largest point; functions are evaluated only at real points. An empty point set is allowed and then admits no query.
- **Methods:**
  - `addLine(f)`: O(log(m)). `addSegment(l, r, f)`: `f` covers the points `x` with `l <= x < r`, O(log(m)^2).
  - `query(x)`: asserts that `x` is a point. Returns `{value, line id}`, where the id is the index in `fs` (insertion order of the `addLine` and `addSegment` calls not undone) of the function attaining the optimum with the smallest id among those covering `x` (Smallest Id); or `{NONE, -1}`.
  - `addParabola(a, p, c)` and `queryParabola(a, x)`, for `F = Line` only, as in `LiChaoTree`; `queryParabola` returns `{query(x).first + a x^2, id}`, or `{NONE, -1}`, the id being the smallest one attaining the optimum, since adding a x^2 keeps the order at `x`.
  - `undo()`: as in `LiChaoTree` (no nodes are created); the next insertion reuses the reverted function's id. With `UNDO`, the log holds at most log(m) + 1 pairs per line and O(log(m)^2) per segment.
- **Cost:** The complexity line writes `k` for the functions and `m` for the constructor's points, since the member `n` is the number of distinct points.
- **Algorithm:** Protected helpers: `set`, `better`, `descend`, `segment` and `index` (the position of `x` among the points), as in `LiChaoTree` over heap indices, and `viewNodes` (the hook's preorder over the nodes).

### Lite Forms

- `LiChaoTreeLite<T, MAX = false, UNDO = false>`:
  - Lite form of `LiChaoTree` (`021-lichao_lite.hpp`, `03-cpp.md`, Lite Forms). It keeps the same algorithm, node layout, tie rule and bounds over lines only: `T` (no default) is the type of `m`, `b` and the results, an integer or floating type with `std::numeric_limits` (tested: `lng`, `double`, `long double`), while `x`, `lo` and `hi` are `lng` as in the full type (user decision 2026-12-21); every `m * x + b` at a covered point is finite, exact for integer `T`, and strictly between the limits, and floating `T` follows Floating Values. `NONE` is as in `LiChaoTree`.
  - Keeps `addLine(m, b)`, `addParabola(a, p, c)`, `addSegment(l, r, m, b)`, `merge(o)`, `undo()` (under `UNDO`), `query(x)` and `queryParabola(a, x)`, with the results of `LiChaoTree<MAX, UNDO>` for the same calls. `set` stands on one line to make room for the parabola wrappers (user decision 2026-12-21: the wrappers go into the Lite forms where they fit). The fields `fs` (the lines as `{m, b}` pairs in id order), `t`, `his` and `saves` mean what they mean there.
  - Asserts the domain `lo < hi`, `lo <= x < hi` in `query`, `this != &o` and equal domains in `merge` (a self-merge would read `o.t` while it reallocates), and a call left to revert in `undo`. It drops the `static_assert` on `undo` without `UNDO` (the empty `saves` assertion then fires).
  - Leaves out `Line` with `eval`, `<<` and `>>` and the function type `F`: the form takes `m` and `b` directly, so parabolas with different `a` and other single-crossing functions need the full type (parabolas sharing one `a` go through the wrappers); `<<`, since the form keeps the `debugView` hook (`03-cpp.md`, Printing).
  - Printing: the hook records `functions` as strings `m b` written through a stream, the text a full type's `Line` prints with `<<` (floating values included), and the nodes in preorder through a recursive lambda, so the tester's recorder, which writes a value through its `<<`, shows the same contents as the same text. A recorder that marks strings (debug quotes them, `01-Core/02-debug.hpp`) shows each function in quotes, where the full type's `Line` goes through its own hook.
- `PerLiChaoTreeLite<T, MAX = false>`:
  - Lite form of `PerLiChaoTree`, over lines with `T` and the `lng` coordinates as in `LiChaoTreeLite`. Keeps `reserve(nodes)`, `addLine(ver, m, b)`, `addParabola(ver, a, p, c)`, `addSegment(ver, l, r, m, b)` (each returning the new version id), `query(ver, x)` and `queryParabola(ver, a, x)`, every row operation but `<<`, with the full type's path copying, bounds and results.
  - Asserts the domain, a valid version in each update and query, and `lo <= x < hi`.
  - Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records the functions and every version's tree as the full type's does.
- `LiChaoTreeCompressedLite<T, MAX = false, UNDO = false>`:
  - Lite form of `LiChaoTreeCompressed`, over lines with `T` the type of `m`, `b` and the results as in `LiChaoTreeLite`, and the points `lng`. Keeps the constructor from the points, `addLine(m, b)`, `addParabola(a, p, c)`, `addSegment(l, r, m, b)`, `undo()` (under `UNDO`), `query(x)` returning `{value, smallest line id}` or `{NONE, -1}` and `queryParabola(a, x)`, every row operation but `<<`, with the full type's heap layout, ids, tie order and bounds.
  - Asserts in `query` that `x` is a point (`p < n` keeps the leaf in bounds) and in `undo` a call to revert; drops the `static_assert` as `LiChaoTreeLite`.
  - Leaves out the function type `F` and `<<`, as `LiChaoTreeLite`. The hook records `points`, `functions` and the clipped heap nodes as the full type's does.

### Printing

- `Line`: `os << f` writes `m b`, `is >> f` reads them in that order (a line as contest input gives it), and the `debugView` hook (`03-cpp.md`, Printing) records `m` and `b` by name.
- `LiChaoTree`: `os << t` writes the stored functions `fs` in id order (insertion order, merged functions after their merge), each through `F`'s `<<`, separated by single spaces, nothing when empty, in O(n) time; a segment's function prints without its range, and `F` needs `<<` only when the tree is printed. The `debugView` hook records `functions` (the same list) and then every node from the root in preorder as `out.node(depth, "[l, r)", function id)`, with -1 for a node that keeps none, through `lichao_detail::view`, which `PerLiChaoTree` shares.
- `PerLiChaoTree`: `os << t` as `LiChaoTree`'s, over the functions of every version: of the two shapes of `03-cpp.md` (Printing) that fit, a container of functions (its functions in id order) and a persistent structure (its newest version), the first is taken, since the versions share one function list and none records which functions it holds; the hook records `functions`, then each version `i` as `out.node(0, "version", i)` followed by its tree one level deeper, nodes shared between versions once per version.
- `LiChaoTreeCompressed`: `os << t` as `LiChaoTree`'s, in O(k) time for k functions. The hook records `points` (the n distinct points ascending), `functions`, then the heap nodes in preorder as `out.node(depth, "[l, r)", function id)` over point indices, `r` clipped to `n` and nodes wholly past the last point left out.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `LiChaoTree::undo`: reverts the last `addLine`, `addSegment` or `merge`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeCompressed::undo`: reverts the last `addLine` or `addSegment`, over point indices.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeLite::undo`: as `LiChaoTree::undo`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.
- `LiChaoTreeCompressedLite::undo`: as `LiChaoTreeCompressed::undo`.
  - Guard, `if (saves.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `saves.back()` of an empty vector and resizing by its garbage (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history of each `UNDO` tree, full and Lite, then checks a later query.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `LiChaoTree(Mn_x, Mx_x)` over the closed `[Mn_x, Mx_x]`, 2.5M-node reserve | `LiChaoTree<MAX>(lo, hi + 1)`; nodes grow on demand |
| `addLine(m, b)` (updated both envelopes) | `addLine({m, b})` on a `LiChaoTree<false>` and a `LiChaoTree<true>` |
| `addSegm(l, r, m, b)` (closed; ignored unless `mn_x <= l <= r <= mx_x`) | `addSegment(l, r + 1, {m, b})` (clipped to the domain) |
| `maxQuery(x)`, `minQuery(x)` (±`INF64` outside the domain or when empty) | `LiChaoTree<true>::query(x)`, `LiChaoTree<false>::query(x)` (asserted domain, `NONE` when empty) |
| `PerLiChaoTree` `addLine(ver, m, b)`, `addSegm(ver, l, r, m, b)`, `maxQuery(ver, x)`, `minQuery(ver, x)`, 10M-node reserve | `PerLiChaoTree<MAX>` `addLine(ver, {m, b})`, `addSegment(ver, l, r + 1, {m, b})`, `query(ver, x)` |
| `OLD/[1] algorithms.cpp:661-691` `LiChaoTree` (complex-number hull skeleton without queries; was `97-Legacy/04-lichao_older.cpp`) | Not adopted: an unfinished monotone hull; `MonotoneCHT` (row 22) is the finished structure |
| `OLD/Team Notebook/src/geometry/lichaotree.cpp` (notebook copy of the legacy `LiChaoTree`) | As the `LiChaoTree` rows above |
| Planned row names `queryWitness`, `addSegm` | `LiChaoTreeCompressed::query` returning `{value, line id}` (user decision 2026-10-28: `query` was the value field of the witness form); `maxQuery`/`minQuery` → `query` under `MAX` (user decision 2026-10-28); `addSegment` |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/021-lichao_tester.cpp`, entry `021-lichao_tester.py` (driver `_00_contest_runner.py`; three builds, and outside quick mode a fourth, `native`, built with `-march=native` for floating-point contraction; 38 assertion probes, 16 of them on the Lite forms). Quick mode runs 40 steps, 2 tiny rounds and n = 2000 at scale.

- Function types: lines, integer parabolas `a (x - p)^2 + c` with one `a` per tree, double parabolas `0.5 (x - p)^2 + c` compared exactly against the same doubles, and `double` and `long double` lines (`floats`: half of them through three shared points with `b` moved by up to three ulps, so computed comparisons near a crossing round either way, the rest of every scale, on tiny, Library Checker and ±2^62 domains), each answer checked against the exact optimum in `_Float128` within the bound of Floating Values (`expect`, with R computed from the compressed tree's points).
- Every generated function is checked in `__int128` or `_Float128` against the value domain, so the `-DNDEBUG` build stays inside the contract.

| Operation | Test | Oracle |
|---|---|---|
| `Line::eval` | `edges` (fixed and 1000 random; `double` and `long double` values; each tree's `Line` follows its value type) | `__int128`; exact binary fractions |
| Floating values (Floating Values): every tree, full and Lite, both `MAX`, `UNDO` on and off, segments, merge, undo, versions and compressed ids | `floats` scenes through `treeRandom`, `mergeChain`, `perRandom`, `compressedRandom` (full in `suites`, Lite in `lite`) | Exact optimum in `_Float128` within ((2 + 4 R) L + 1) E; a compressed id's exact value within E of the answer; a version's answers unchanged at the end |
| Parabola Reduction | `parabolaReduction` (`LiChaoTree`, `LiChaoTreeLite`; both `MAX`; a negative, zero, positive; lines and segments; every x after each insertion) | Brute force over the parabolas in `__int128` |
| `addParabola`, `queryParabola` of all six trees (versions for both persistent ones) | `parabolaWrappers` (both `MAX`; a negative, zero, positive; p and c from a small range, so ties are frequent; every x after each insertion, every older version again at the end, empty trees and version 0); `parabolaWide` (a = ±1 with a p^2 or a x^2 alone past `lng`, p up to ±3.053e9 or x up to ±3.2e9, every line and answer in `lng`; 24 points of `[-X, X)` after each insertion) | Brute force over the parabolas in `__int128`; for the compressed trees the smallest attaining id |
| `LiChaoTree` `addLine`, `addSegment` (clipped, empty, outside), `query`, `merge`, `undo`; both `MAX`, `UNDO` on and off | `treeRandom` (300 steps per tree in full, 1000 in stress; every x of tiny and singleton domains, sampled x on Library Checker and full-`lng` domains including `LLONG_MIN`, `LLONG_MAX - 1`), `mergeChain` (small-to-large with `std::swap`, merges of empty and segment trees, merge then undo), `largeDense`, `largeSparse` (n = 2 * 10^5 full, 4 * 10^5 stress) | Brute force over the stored function list (union after merges, truncated after undo); a dense envelope array at scale |
| `PerLiChaoTree` `addLine(ver)`, `addSegment(ver)`, `query(ver)`, returned ids, `reserve` | `perRandom` (branches from random older versions; `reserve` before updates and on a quarter of the steps, capacity at least 3 * nodes and existing nodes unchanged), `edges`, `largePer` (10^5 full, 2 * 10^5 stress; `reserve(40 n)` then no reallocation) | Parent chain of function lists per version; answers recorded at creation re-checked at the end (old versions unchanged) |
| `LiChaoTreeCompressed` constructor (unsorted, duplicates, empty), `addLine`, `addSegment` (half-open in x, between and outside points), `query` (value and id), `undo` (id reuse) | `compressedRandom`, `edges`, `largeCompressed` (n = 2 * 10^5; 5000 in the checked build, where `_GLIBCXX_DEBUG` makes `lower_bound` linear) | Brute value; the id must be the smallest id of a live stored function covering `x` that attains it, or `{NONE, -1}` (floating values: a live covering function within E of the answer) |
| `Line` `<<`, `>>`, `debugView`; each tree's `<<` and `debugView` | `printing` | Literal text: a line read and written, a `double` tree and a `double` Lite form (`0.5 -1.25`), each tree empty, a `LiChaoTree` with a line moved down a level and a segment two levels deep, a version branch, a compressed tree with a segment and a node clipped to the points |
| `LiChaoTreeLite` `addLine`, `addSegment`, `merge`, `undo`, `query`; `PerLiChaoTreeLite` `reserve`, `addLine(ver)`, `addSegment(ver)`, `query(ver)`; `LiChaoTreeCompressedLite` constructor, `addLine`, `addSegment`, `undo`, `query`; both `MAX`, `UNDO` on and off; each form's `debugView` and the absence of `<<` | `lite`: the full types' `treeRandom`, `mergeChain`, `perRandom`, `compressedRandom` on every line scene, `largeDense`, `largeSparse`, `largePer`, `largeCompressed`, the fixed cases of `edges` (`structures`) and `printing` (`views`), each templated over the type | As for the full types; the printing literals are the full types' |
| Preconditions | `invalid` | `lo >= hi` (both trees), queries below and above the domain, merge across domains and with itself, undo on an empty history (both `UNDO` trees) and on an exhausted one (both), bad versions in `addLine`, `addSegment`, `query`, compressed query at a non-point; for the Lite forms each assertion they keep (`lite-*`: inverted and empty domains, query below and above, merge across domains and with itself, exhausted and empty undo, bad versions in `addLine`, `addSegment` and `query`, compressed query at a non-point and above the points) |

## Commands and Results

2026-12-22 (DS11 `/finish`), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1, after the full audit's and the closing review's fixes.

| Run | Result |
|---|---|
| `07-checks.py DS11`, 19 stages | PASS, filtered because other sessions' uncommitted files in the same checkout are not DS11's |
| full, GCC 16.2.1 | PASS, 4 configurations with `native`, 11,497,230 checks optimized, 11,406,246 checked, 38 assertion probes; peak 1895 MB |
| full, GCC 14.4.1 | PASS; peak 1839 MB |
| stress, one round | PASS; 56,341,229 checks optimized; the ASan-UBSan build ran 541 s of its 720 s limit; peak 363 MB |
| extraction `ops`, `testers` and `lite`, the coverage run below, `08-migration.py --check`, `02-integration.py`, the validator and the brace check | PASS |
| the shared stages after the closing review's fixes to row 22 | PASS, 15 of 15 with 022's |

The ASan-UBSan compile alone peaks at 1956 MB, so the tester declares `memory=2000`.

```bash
python3 '96-Local Testing/07-checks.py' DS11 --jobs 4 --only '^(021-lichao|022-convexhulltrick) |^extraction (ops|testers|lite) 02[12]-|^migration$|^integration$|^consistency$|^braces$|^workspace$'
```

Coverage run (2026-12-22, header blob `fa39e09a4e9e`; `05-testing.md`, Coverage), the stage `021-lichao coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 217 lines with a counter in 3 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/021-lichao_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 3 binaries> -instr-profile=<merged>   # 82 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 76, 97, 105, 114, 186, 191, 203, 210, 302 and 311, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 143, 341: the constant condition of `while (true)`, which the compiler decides.

Coverage run (2026-12-22, lite blob `dbd536f87508`; `05-testing.md`, Coverage), the stage `021-lichao coverage` (its Lite forms, in the same builds):

```
# lines and branches: the commands above
gcov ...      # 200 lines with a counter in 3 builds, 0 never executed; no function body without a counter
llvm-cov ...  # 92 branches, 12 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 21, 34, 39, 48, 118, 123, 131, 138, 226 and 235, reached only by the `--invalid` probes; lines 76, 271: the constant condition of `while (true)`.

Machine code (2026-12-25, header blob `8b7d67c88b66`, base blob `fa39e09a4e9e`): identical against ed5217f1f54a, 4 builds, 6408 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `6963c4072cb9`, base blob `dbd536f87508`): identical against ed5217f1f54a, 4 builds, 6408 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Fetched 2026-10-28 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-28-ds11-sweep)); the implementation was written from the contract. The last two rows were fetched on 2026-12-21 ([00-sources.md](00-sources.md#fetched-2026-12-21-ds11-sweep)).

| Source | Use |
|---|---|
| OI Wiki *李超线段树*; cp-algorithms *Convex hull trick and Li Chao tree* | Midpoint invariant, segment insertion in O(log^2), Li Chao merge and its depth argument. |
| Nyaan `li-chao-tree-abstruct`; maspypy `dynamic_lichao`; ei1333 `li-chao-tree`, `dynamic-li-chao-tree`; suisen, tko919, hitonanode Li Chao trees | Operation catalog, generic function types, persistence, compressed query points, segment conventions. |
| Luogu P4097 *【模板】李超线段树 / [HEOI2013] Segment* (`95-Resources/14-Web Pages/078-luogu_p4097-heoi2013_segment_li_chao_template.html`) | Asks for the smallest segment id attaining the maximum at a point: the tie rule of Smallest Id. |
| maspypy `convex/static_segment_cht.hpp`, `convex/cht_monotone.hpp` (`95-Resources/14-Web Pages/078-github_maspypy_convex_static_segment_cht-static_segment_cht.hpp`, `95-Resources/14-Web Pages/078-github_maspypy_convex_cht_monotone-cht_monotone.hpp`) | The offline segment envelope over known query points, one monotone hull per segment-tree node: the alternative to `LiChaoTreeCompressed` adopted as row 22's `StaticSegmentCHT` ([022-convexhulltrick.md](022-convexhulltrick.md#staticsegmentcht)). |

## Limits and Handoffs

None.

## Aliases

斜率优化, 李超线段树, 李超树, 李超树合并, 可持久化李超树, 插入线段求最值, 一次函数最值; Li Chao tree, slope optimization. Catalog aliases: `chmin_line`, `update`, `add` → `addLine`; `get`, `get_val`, `getmin`, `operator()` → `query`; ei1333 `persistent-dynamic-li-chao-tree`, maspypy `PERSISTENT` flag → `PerLiChaoTree`; Nyaan `li-chao-tree-abstruct`, maspypy `FUNC` → the `F` parameter; Library Checker `line_add_get_min`, `segment_add_get_min` → `LiChaoTree` or `LiChaoTreeCompressed` (half-open segments); to-omer `OfflineLiChaoTree` (query points known in advance) → `LiChaoTreeCompressed`; hitonanode `add_convex_parabola`, `parabola_lower_bound` → `addParabola`, `queryParabola`.

## History

- 2026-10-28: DS11 rewrite; the independent review's 3 findings were fixed (degenerate-domain leaf test `md == l`, lowercase constructor parameters, the merge cost note); full (seed 20261028) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-28: `/finish` DS11: `PerLiChaoTree::reserve`, the same-line tie rule and the kept small-to-large merge (user decisions), a compressed exhausted-undo probe, documentation and citation fixes; quick, full on g++ and g++-14 and stress (seed 7) passed.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): `06-compare.py tokens` against commit e3d16c3 gave IDENTICAL; helpers under `protected:` (3 structs), `<<` and the `debugView` hook with their printing test, `## Contracts`; the folder review's changes (the Lite forms' empty-history guard of `undo`, the `UNDO = false` memory bound of `PerLiChaoTree`, the guards under Internals, the Lite printing claim, why `PerLiChaoTree` prints every function); `07-checks.py --headers` passed every stage of this header.
- 2026-12-21: DS11 follow-ups: real slopes (`Line<T>`, Lite coordinates `lng` with `T` values, the bound of Floating Values) and the parabola reduction; tests added for both. From the completeness sweep of the same day (user decisions): the smallest-id tie rule of the compressed trees and the parabola wrappers of every tree over lines.
- 2026-12-22: `/finish` DS11: a full `@reviewer` audit (no wrong answer) found the parabola wrappers overflowing `T` in `a * p^2` and `a * x^2` on in-domain inputs; both now go through `lichao_detail::plusSquare` (`lll` for integer `T`; the Lite forms' `W`), with the test `parabolaWide`. The helper `node` became `newNode`, since grab tied the recorder's `out.node` to it; five version probes added; documentation corrected (fetch dates, midpoint, grab counts, superseded runs). Final checks passed (Commands and Results).
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); the header and its Lite forms are unchanged. The boundaries under Limits and Handoffs moved to Contracts (Scope). The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 94 items and failed none, with all tasks right; the last read 6 later changes and failed none. After the final review of the same day, a new reader read the 12 changed items and failed 2; the last one read 3 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
