# 022-convexhulltrick.hpp

## Overview

This header keeps a set of lines `y = m * x + b`. At any position `x`, it finds the smallest value that a line has there. This is known as the convex hull trick. `MonotoneCHT` is the fastest struct, but it needs the slopes `m` in order. `LineContainer` takes the lines in any order. With `MonotoneCHT<true>`, you find the greatest value instead, and every other struct has this argument too. If you need segments and must add lines between the questions, use [`LiChaoTree`](021-lichao.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Slope:** the number `m` of a line `m * x + b`. The line `2 * x + 1` has the slope 2.
- **Range `[l, r)` of `x`:** the whole numbers from `l` up to `r - 1`. The range `[1, 4)` holds 1, 2, and 3. If a problem includes both ends `l` and `r`, this is the range `[l, r + 1)` here.
- **Segment:** a line that counts only at the positions of a range `[l, r)`.
- **Version:** one state of the data. The versions have the numbers 0, 1, 2, and so on, in the order in which they were made.
- **Id:** the number of a line. The first line added has the id 0, the next one has the id 1, and so on.
- **Parabola:** the function `a * (x - p)^2 + c`. With `a = 1`, `p = 3`, and `c = 2`, it has the value 3 at `x = 4`.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the smallest value and its line, when the slopes only grow or only shrink</td><td><code>MonotoneCHT&lt;&gt; h</code><br><code>h.query(x)</code></td><td class=mid><a href="#monotonecht">MonotoneCHT</a></td></tr>
<tr><td>Find the smallest value at many sorted <code>x</code>, when the slopes only grow or shrink</td><td><code>MonotoneCHT&lt;&gt; h</code><br><code>h.queryMonotone(x)</code></td><td class=mid><a href="#monotonecht">MonotoneCHT</a></td></tr>
<tr><td>Find the smallest value of <code>a * (x - p)^2 + c</code> when the numbers <code>p</code> only grow or shrink</td><td><code>MonotoneCHT&lt;&gt; h</code><br><code>h.addParabola(a, p, c)</code><br><code>h.queryParabola(a, x)</code></td><td class=mid><a href="#monotonecht">MonotoneCHT</a></td></tr>
<tr><td>Take back the last line, when no slope is greater than the one before it</td><td><code>RollbackCHT&lt;&gt; r</code><br><code>r.undo()</code></td><td class=mid><a href="#rollbackcht">RollbackCHT</a></td></tr>
<tr><td>Keep every version, when no slope is greater than the one before it</td><td><code>PerMonotoneCHT&lt;&gt; p</code><br><code>p.query(v, x)</code></td><td class=mid><a href="#permonotonecht">PerMonotoneCHT</a></td></tr>
<tr><td>Find the smallest value of all lines at <code>x</code>, for lines in any order</td><td><code>LineContainer&lt;&gt; c</code><br><code>c.query(x)</code></td><td class=mid><a href="#linecontainer">LineContainer</a></td></tr>
<tr><td>Add lines and segments first, and then find the smallest value at many positions at once</td><td><code>StaticSegmentCHT&lt;&gt; s</code><br><code>s.query(positions)</code></td><td class=mid><a href="#staticsegmentcht">StaticSegmentCHT</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/022-convexhulltrick.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

#### MonotoneCHT

```cpp
// Make a struct without lines, and add the lines 3 * x, x + 4, and -x + 12.
// The arguments are the slope `m` and the number `b`. The lines get the ids 0, 1, and 2.
MonotoneCHT<> h;
h.addLine(3, 0);
h.addLine(1, 4);
h.addLine(-1, 12);

// At x = 3, the lines have the values 9, 7, and 9. Find the smallest value and the id of its line.
h.query(3);             // = (7, 1)

// Do the same for x = 1 and then for x = 10. `queryMonotone` is faster for many positions
// that only grow.
h.queryMonotone(1);     // = (3, 0)
h.queryMonotone(10);    // = (2, 2)
```

```cpp
// Make another struct with one line, which has the value 1 everywhere.
MonotoneCHT<> other;
other.addLine(0, 1);

// Add all lines of `other` to the first struct. Here, a slope of `other` may lie
// between two slopes of the first struct. The new line gets the id 3.
h.merge(other);
h.query(3);    // = (1, 3)

// Find the greatest value instead. At x = 5, the lines x and 2 * x - 3 have the values 5 and 7.
MonotoneCHT<true> g;
g.addLine(1, 0);
g.addLine(2, -3);
g.query(5);    // = (7, 1)
```

```cpp
// Add the parabolas (x - 3)^2 + 2 and (x - 8)^2. The arguments are `a`, `p`, and `c`.
MonotoneCHT<> a;
a.addParabola(1, 3, 2);
a.addParabola(1, 8, 0);

// At x = 4, the parabolas have the values 3 and 16. Find the smaller one and its id.
// The first argument is again `a`, which is 1 for both.
a.queryParabola(1, 4);    // = (3, 0)
```

#### RollbackCHT

```cpp
// Add the lines 3 * x, x + 4, and -x + 12. They get the ids 0, 1, and 2.
RollbackCHT<> r;
r.addLine(3, 0);
r.addLine(1, 4);
r.addLine(-1, 12);

// At x = 10, the lines have the values 30, 14, and 2. Find the smallest value and its id.
r.query(10);    // = (2, 2)

// Take back the last line.
r.undo();
r.query(10);    // = (14, 1)

// Add a line with the value 5 everywhere. It gets the id 2, which is free again.
r.addLine(0, 5);
r.query(10);    // = (5, 2)
```

```cpp
// Add the parabolas (x - 3)^2 + 2 and (x - 8)^2. At x = 4, they have the values 3 and 16.
RollbackCHT<> b;
b.addParabola(1, 3, 2);
b.addParabola(1, 8, 0);
b.queryParabola(1, 4);    // = (3, 0)
```

#### PerMonotoneCHT

```cpp
// Version 0 has no lines. Make version 1 from it, with the line 2 * x. The result is the number
// of the new version, which is also the id of the line.
PerMonotoneCHT<> p;
int v1 = p.addLine(0, 2, 0);      // = 1

// Make version 2 from version 1, with the line -x + 9.
int v2 = p.addLine(v1, -1, 9);    // = 2

// Make version 3 from version 1 too, with a line that has the value 3 everywhere.
int v3 = p.addLine(v1, 0, 3);     // = 3

// Find the smallest value at x = 5 in version 2, and then in version 3.
p.query(v2, 5);                   // = (4, 2)
p.query(v3, 5);                   // = (3, 3)
```

```cpp
// Make version 4 from version 0, with the parabola (x - 3)^2 + 2.
int v4 = p.addParabola(0, 1, 3, 2);    // = 4

// Find the smallest value at x = 4 in version 4. The second argument is the `a` of the parabolas.
p.queryParabola(v4, 1, 4);             // = (3, 4)
```

#### LineContainer

```cpp
// Add the lines x - 3, 2 * x + 1, and -x + 4. Their order does not matter.
LineContainer<> c;
c.addLine(1, -3);
c.addLine(2, 1);
c.addLine(-1, 4);

// At x = 0, the lines have the values -3, 1, and 4. Find the smallest one.
c.query(0);               // = -3

// At x = 5, they have the values 2, 11, and -1.
c.query(5);               // = -1

// Add the parabolas (x - 8)^2 and (x - 3)^2 + 2. At x = 4, they have the values 16 and 3.
LineContainer<> e;
e.addParabola(1, 8, 0);
e.addParabola(1, 3, 2);
e.queryParabola(1, 4);    // = 3
```

#### StaticSegmentCHT

```cpp
// Add the line x, and a line with the value -5 that counts only in the range [2, 6).
StaticSegmentCHT<> s;
s.addLine(1, 0);
s.addSegment(2, 6, 0, -5);

// Find the smallest values at the positions 1, 3, and 6.
s.query({1, 3, 6});    // = {1, -5, 6}
```

### Good to Know

The most important points come first.

- **Large numbers:** `m * x` and `m * x + b` must fit into 64 bits at every `x` that you ask for. Otherwise the results can be wrong. `m` and `b` must also lie strictly between -2^62 and 2^62, or the program stops at an `assert`.
- **Parabolas:** all parabolas of a struct must have the same `a`, and `queryParabola` needs this `a` too. Never put lines and parabolas into the same struct, or into the same version of a `PerMonotoneCHT`. A parabola is stored as the line with `m = -2 * a * p` and `b = a * p^2 + c`. Every rule for lines holds for this line too.
- **Order for `MonotoneCHT`:** no slope may lie strictly between two earlier slopes. After the slopes 5 and 2, the slopes 7 and 1 are fine, but 3 stops the program at an `assert`.
- **Order otherwise:** in `RollbackCHT` and `PerMonotoneCHT`, no slope may be greater than the one before it. For the greatest value, none may be smaller. Otherwise the program stops at an `assert`. If your slopes go the other way, add every line with `-m` in place of `m`, and ask for `-x` in place of `x`.
- **Nothing to undo:** `r.undo()` needs at least one line. Otherwise the program stops at an `assert`.
- **No line there:** if no line counts at `x`, the value is the constant `h.NONE`, and the id is -1. Check the id before you calculate with the value. `NONE` is the greatest possible number, or the smallest possible one in a struct for the greatest value.
- **Decimal numbers:** write `MonotoneCHT<false, double>`. The results then have small rounding errors.
- **Printing:** `cout << h` writes `m` and `b` of the lines. A line that can no longer have the smallest value may be missing. A `PerMonotoneCHT` writes only its newest version, and a `StaticSegmentCHT` leaves out the ranges.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Amortized:** the average over all calls, so a single call can take longer.

**Names in the Calls:**

- **`T`:** the type of the values. It is `lng` unless you choose `double` or `long double`

**Symbols in the Last Column:**

- ***k*:** the number of lines in the struct `other`
- ***n*:** the number of lines and segments
- ***q*:** the number of positions

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="9a333b2d"><th rowspan="7">MonotoneCHT</th><td><code>MonotoneCHT&lt;&gt; h</code></td><td>A struct without lines<br><span class="more">Use it when the slopes only grow or only shrink, because it is the fastest</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="78110f8d" data-bound="U; O(1)"><td><code>h.addLine(m, b)</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, which gets the next id</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="60e66a2e" data-bound="U; O(1)"><td><code>h.addParabola(a, p, c)</code><br><code class="more">void</code></td><td>Adds the parabola <code>a * (x - p)^2 + c</code>, which gets the next id</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e12ce940" data-bound="O(n + k); O(n + k)"><td><code>h.merge(other)</code><br><code class="more">void</code></td><td>Adds all lines of the struct <code>other</code>, whose slopes may also lie between those of <code>h</code><br>If you added <code>c</code> lines to <code>h</code> before, the line <code>i</code> of <code>other</code> gets the id <code>c + i</code></td><td class=time>O(<i>n</i> + <i>k</i>)<br><span class="more">O(<i>n</i> + <i>k</i>)</span></td></tr>
<tr data-seen="3d54588b" data-bound="Q; O(1)"><td><code>h.query(x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all lines at <code>x</code>, and the id of the line that has it<br>The greatest value instead for <code>MonotoneCHT&lt;true&gt;</code><br>Of several such lines, the one with the greatest slope, or the smallest slope for <code>true</code><br>The pair (<code>NONE</code>, -1) if there is no line<br><span class="more">Use it for positions in any order</span></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d210b1b9" data-bound="Q; O(1)"><td><code>h.queryParabola(a, x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all parabolas at <code>x</code>, and the id of the parabola that has it<br>The greatest value instead for <code>MonotoneCHT&lt;true&gt;</code><br>The pair (<code>NONE</code>, -1) if there is no parabola</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bdff85a6" data-bound="O(n), O(1) amortized for sorted whole numbers; O(1)"><td><code>h.queryMonotone(x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all lines at <code>x</code>, and the id of the line that has it<br>The greatest value instead for <code>MonotoneCHT&lt;true&gt;</code><br>Of several such lines, the one with the greatest slope, or the smallest slope for <code>true</code><br>The pair (<code>NONE</code>, -1) if there is no line<br><span class="more">Use it when the positions are whole numbers that only grow or only shrink</span></td><td class=time>O(<i>n</i>)<br>O(1) amortized for sorted whole numbers<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8dc942d4"><th rowspan="6">RollbackCHT</th><td><code>RollbackCHT&lt;&gt; r</code></td><td>A struct without lines<br><span class="more">Use it when you must take back lines, such as in a walk through a tree</span><br>No slope may be greater than the one before it, or smaller for <code>RollbackCHT&lt;true&gt;</code></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="89f36703" data-bound="U; O(1)"><td><code>r.addLine(m, b)</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, whose id is the number of lines before it<br>Lines that you took back do not count</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="35cbcc7e" data-bound="U; O(1)"><td><code>r.addParabola(a, p, c)</code><br><code class="more">void</code></td><td>Adds the parabola <code>a * (x - p)^2 + c</code>, whose id is the number of parabolas before it<br>Parabolas that you took back do not count</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="22a356fe" data-bound="O(1); O(1)"><td><code>r.undo()</code><br><code class="more">void</code></td><td>Takes back the last line or parabola</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="93baaf9d" data-bound="Q; O(1)"><td><code>r.query(x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all lines at <code>x</code>, and the id of the line that has it<br>The greatest value instead for <code>RollbackCHT&lt;true&gt;</code><br>Of several such lines, the one with the greatest slope, or the smallest slope for <code>true</code><br>The pair (<code>NONE</code>, -1) if there is no line</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="69b5521e" data-bound="Q; O(1)"><td><code>r.queryParabola(a, x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value of all parabolas at <code>x</code>, and the id of the parabola that has it<br>The greatest value instead for <code>RollbackCHT&lt;true&gt;</code><br>The pair (<code>NONE</code>, -1) if there is no parabola</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6dcdffca"><th rowspan="5">PerMonotoneCHT</th><td><code>PerMonotoneCHT&lt;&gt; p</code></td><td>A struct whose version 0 has no lines<br><span class="more">Use it when you still need older versions after a change</span><br>No slope may be greater than the one before it, or smaller for <code>PerMonotoneCHT&lt;true&gt;</code></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="da49cce3" data-bound="U; O(1)"><td><code>p.addLine(v, m, b)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the line <code>m * x + b</code><br>Returns the number of the new version, which is also the id of the line</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ec510659" data-bound="U; O(1)"><td><code>p.addParabola(v, a, p, c)</code><br><code class="more">int</code></td><td>Makes a new version from version <code>v</code>, with the parabola <code>a * (x - p)^2 + c</code><br>Returns the number of the new version, which is also the id of the parabola</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bc50e428" data-bound="Q; O(1)"><td><code>p.query(v, x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value at <code>x</code> in version <code>v</code>, and the id of the line that has it<br>The greatest value instead for <code>PerMonotoneCHT&lt;true&gt;</code><br>Of several such lines, the one with the greatest slope, or the smallest slope for <code>true</code><br>The pair (<code>NONE</code>, -1) if version <code>v</code> has no lines</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="783415cb" data-bound="Q; O(1)"><td><code>p.queryParabola(v, a, x)</code><br><code class="more">pair&lt;T, int&gt;</code></td><td>A pair: the smallest value at <code>x</code> in version <code>v</code>, and the id of the parabola that has it<br>The greatest value instead for <code>PerMonotoneCHT&lt;true&gt;</code><br>The pair (<code>NONE</code>, -1) if version <code>v</code> has no parabolas</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="22c0c757"><th rowspan="5">LineContainer</th><td><code>LineContainer&lt;&gt; c</code></td><td>A struct without lines<br><span class="more">Use it when the slopes arrive in any order</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="81d4a0cf" data-bound="U; O(1)"><td><code>c.addLine(m, b)</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code></td><td class=time>O(log&nbsp;<i>n</i>)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1f0cc0ca" data-bound="U; O(1)"><td><code>c.addParabola(a, p, c)</code><br><code class="more">void</code></td><td>Adds the parabola <code>a * (x - p)^2 + c</code></td><td class=time>O(log&nbsp;<i>n</i>)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2b3985c7" data-bound="Q; O(1)"><td><code>c.query(x)</code><br><code class="more">T</code></td><td>The smallest value of all lines at <code>x</code>, or the greatest one for <code>LineContainer&lt;true&gt;</code><br><code>NONE</code> if there is no line</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a908ed2b" data-bound="Q; O(1)"><td><code>c.queryParabola(a, x)</code><br><code class="more">T</code></td><td>The smallest value of all parabolas at <code>x</code>, or the greatest one for <code>LineContainer&lt;true&gt;</code><br><code>NONE</code> if there is no parabola</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0e697e39" data-bound="S; O(n)"><th rowspan="4">StaticSegmentCHT</th><td><code>StaticSegmentCHT&lt;&gt; s</code></td><td>A struct without lines<br><span class="more">Use it when you know all positions in advance, and most segments cover many of them</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="29688f4b" data-bound="U; O(1)"><td><code>s.addLine(m, b)</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d2eee91e" data-bound="U; O(1)"><td><code>s.addSegment(l, r, m, b)</code><br><code class="more">void</code></td><td>Adds the line <code>m * x + b</code>, which counts only in the range <code>[l, r)</code><br>Adds nothing if <code>l &gt;= r</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b89665b2" data-bound="Q; O(n * log(q) + q)"><td><code>s.query(positions)</code><br><code class="more">vector&lt;T&gt;</code></td><td>A list with the smallest value at each position, in the order of the list <code>positions</code><br>The greatest values instead for <code>StaticSegmentCHT&lt;true&gt;</code><br><code>NONE</code> for a position where no line counts</td><td class=time>O((<i>n</i> + <i>q</i>) log&nbsp;<i>q</i> + <i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i> log&nbsp;<i>q</i> + <i>q</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `022-convexhulltrick_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

You write the type of the values in the angle brackets. These versions do not check that `m` and `b` lie between -2^62 and 2^62.

```cpp
// Add the lines 3 * x and x + 4. At x = 3, they have the values 9 and 7.
// Find the smaller one and its id.
MonotoneCHTLite<lng> hl;
hl.addLine(3, 0);
hl.addLine(1, 4);
hl.query(3);    // = (7, 1)
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `LineContainer` is short enough to copy as it is.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="f3454201"><td><code>MonotoneCHTLite&lt;lng&gt; hl</code></td><td>Does not check the order of the slopes, so a wrong order gives wrong answers<br>For the greatest value, write <code>MonotoneCHTLite&lt;lng, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>72</td></tr>
<tr data-seen="f4b25344"><td><code>RollbackCHTLite&lt;lng&gt; rl</code></td><td>Does not check the order of the slopes, so a wrong order gives wrong answers<br>For the greatest value, write <code>RollbackCHTLite&lt;lng, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>54</td></tr>
<tr data-seen="7faead0f"><td><code>PerMonotoneCHTLite&lt;lng&gt; pl</code></td><td>Does not check the order of the slopes, so a wrong order gives wrong answers<br>For the greatest value, write <code>PerMonotoneCHTLite&lt;lng, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>62</td></tr>
<tr data-seen="5e00c214"><td><code>StaticSegmentCHTLite&lt;lng&gt; sl</code></td><td>For the greatest value, write <code>StaticSegmentCHTLite&lt;lng, true&gt;</code><br>Cannot be printed with <code>cout</code></td><td class=time>50</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`022-convexhulltrick.hpp`](<../022-convexhulltrick.hpp>). A row under Lite File counts the lines of the Lite file.
3. "In `cht_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste every piece only once, even if two functions need it.

```cpp
namespace cht_detail {
    // Paste the pieces here, such as `inDomain`.
} // namespace cht_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="5">This File</th><td><code>MonotoneCHT</code></td><td><ol><li>In <code>cht_detail</code>: <code>inDomain</code> <span class="more">7–12</span>, <code>Wide</code> <span class="more">14–15</span>, <code>bad</code> <span class="more">18–21</span>, <code>notWorse</code> <span class="more">24–25</span>, <code>plusSquare</code> <span class="more">28–29</span></li><li><code>MonotoneCHT</code> <span class="more">34–125</span></li></ol></td></tr>
<tr><td><code>RollbackCHT</code></td><td><ol><li>In <code>cht_detail</code>: <code>inDomain</code> <span class="more">7–12</span>, <code>Wide</code> <span class="more">14–15</span>, <code>bad</code> <span class="more">18–21</span>, <code>notWorse</code> <span class="more">24–25</span>, <code>plusSquare</code> <span class="more">28–29</span></li><li><code>MonotoneCHT</code> <span class="more">34–125</span></li><li><code>RollbackCHT</code> <span class="more">129–192</span></li></ol></td></tr>
<tr><td><code>PerMonotoneCHT</code></td><td><ol><li>In <code>cht_detail</code>: <code>inDomain</code> <span class="more">7–12</span>, <code>Wide</code> <span class="more">14–15</span>, <code>bad</code> <span class="more">18–21</span>, <code>notWorse</code> <span class="more">24–25</span>, <code>plusSquare</code> <span class="more">28–29</span></li><li><code>MonotoneCHT</code> <span class="more">34–125</span></li><li><code>PerMonotoneCHT</code> <span class="more">196–268</span></li></ol></td></tr>
<tr><td><code>LineContainer</code></td><td><ol><li>In <code>cht_detail</code>: <code>inDomain</code> <span class="more">7–12</span>, <code>Wide</code> <span class="more">14–15</span>, <code>plusSquare</code> <span class="more">28–29</span></li><li><code>LineContainer</code> <span class="more">272–329</span></li></ol></td></tr>
<tr><td><code>StaticSegmentCHT</code></td><td><ol><li>In <code>cht_detail</code>: <code>inDomain</code> <span class="more">7–12</span>, <code>Wide</code> <span class="more">14–15</span>, <code>bad</code> <span class="more">18–21</span>, <code>notWorse</code> <span class="more">24–25</span>, <code>plusSquare</code> <span class="more">28–29</span></li><li><code>MonotoneCHT</code> <span class="more">34–125</span></li><li><code>StaticSegmentCHT</code> <span class="more">333–390</span></li></ol></td></tr>
<tr><th rowspan="4">Lite File</th><td><code>MonotoneCHTLite</code></td><td><ol><li><code>MonotoneCHTLite</code> <span class="more">7–85</span></li></ol></td></tr>
<tr><td><code>RollbackCHTLite</code></td><td><ol><li><code>RollbackCHTLite</code> <span class="more">89–149</span></li></ol></td></tr>
<tr><td><code>PerMonotoneCHTLite</code></td><td><ol><li><code>PerMonotoneCHTLite</code> <span class="more">153–222</span></li></ol></td></tr>
<tr><td><code>StaticSegmentCHTLite</code></td><td><ol><li><code>StaticSegmentCHTLite</code> <span class="more">226–278</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS11. A deque hull for slopes arriving at either extreme (with the merge of two such hulls), its rollback and persistent forms for slopes arriving at one end (a tree DP's root path, version branches), the offline envelope of segments over known query points, and the KACTL line container for arbitrary slopes, each keeping one envelope chosen by `MAX`. The header has no ISA code, reduction or dispatch threshold; the rollback and offline forms were measured against the Li Chao trees of row 21 before they were added (Benchmarks, `01-principles.md`, Priority). Each call asserts its preconditions once.

- Left out with reasons in [00-notes.md](00-notes.md#ds11ds27ds28ds50-omissions): `empty`/`size`/`clear`, `CHT_XY` and static envelope pieces (Geometry rows 20 and 41). Single-crossing functions in a monotone hull are planned Esoteric row 74 (`MonotoneCHTFunction`); the k-th best line at a point (VNOI, CF blogs 130766 and 136495) is a planned Esoteric row of its own (user decision 2026-12-21).
- `LineContainer::query` returns the value only (user decision 2026-10-28).

### Domains

Every structure takes a value type `T`: `lng` (the default) or a floating type (`static_assert`).

- `T = lng`, exact: lines `m * x + b` with `|m|, |b| < 2^62` (asserted), so slope and intercept differences fit `lng` and products of two differences fit `lll`; `|m * x|` and `|m * x + b|` must stay below `2^63 - 1` at every queried `x` for every stored line, so the negated forms below also fit.
- Floating `T` (user decision 2026-10-28), approximate: `|m|` and `|b|` are 0 or in `[2^-E, 2^E]` with `E = max_exponent / 4` (256 for `double`; asserted by `cht_detail::inDomain`), so differences of slopes and intercepts stay normal and their products in the hull test neither overflow nor underflow; `m * x + b` must be finite and strictly inside the `NONE` limits at every queried `x` for every stored line.
  - The hull test and the breakpoints are rounded, so a line optimal only on an interval about as wide as the rounding error may be dropped; the result is the computed value of a stored line within `8 eps (1 + max(abs(m x) + abs(b)))` of the true optimum (tested; the worst error seen was about `1.25 eps`, on near-concurrent `long double` lines).
- `NONE` is `std::numeric_limits<T>::max()` (min) or `lowest()` (max), returned only when no line is stored (`StaticSegmentCHT`: none covers `x`); a value never equals it. `MonotoneCHT`, `RollbackCHT`, `PerMonotoneCHT` and `StaticSegmentCHT` keep the lower envelope internally and negate lines and results when `MAX`; `LineContainer` keeps the upper envelope and negates them when not `MAX`; so `d`, `h`, `ns` and `s` hold the negated lines in that case.

### Parabolas

Parabolas (user decision 2026-12-21; hitonanode `add_convex_parabola`, `parabola_get`, `parabola_lower_bound`): `addParabola(a, p, c)` adds a (x - p)^2 + c as the line `{-2 a p, a p^2 + c}` and `queryParabola(a, x)` adds a x^2 to the query's value ([021-lichao.md](021-lichao.md#parabola-reduction)); every parabola of one structure shares `a`, `-2 a p` and `a p^2 + c` meet the slope and intercept domain and the line order rule of `addLine` applies to the slope `-2 a p` (for `a > 0`, `p` increasing gives decreasing slopes).

- For `lng`, `cht_detail::plusSquare` computes `a p^2 + c` and the query's `y + a x^2` in `lll`, so `a p^2` and `a x^2` alone may exceed `lng`; the query's sum must fit.
- A query that returns an id returns the same id; a query on an empty structure returns its `NONE` result unchanged.
- `MonotoneCHT`, `RollbackCHT`, `PerMonotoneCHT` and `LineContainer` have both; `StaticSegmentCHT` has neither.

### Hull Test

- Hull: `d` holds the internal lower hull with strictly decreasing slopes from front to back; a middle line `g` between `f` and `h` is removed when its crossing with `h` is not after its crossing with `f`, `(h.b - g.b)(f.m - g.m) <= (g.b - f.b)(g.m - h.m)`, in `lll` for `lng` (exact; a line optimal at one point only is removed, its neighbours tie there).
- The test is `cht_detail::bad`, which `RollbackCHT`, `PerMonotoneCHT` and `merge` share. It compares the crossings of neighbours through the same differences the queries compare, so for floating `T` a kept hull orders its crossings as the queries see them, up to the rounding of one product.
- Consecutive breakpoints are then strictly increasing, so for any `x` the values along the hull strictly decrease, tie at most once, then strictly increase.
- Neighbouring lines are compared through differences, `(f.m - g.m) x <= g.b - f.b` (`lll` for `lng`, so exact; for floating `T` close slopes and intercepts subtract exactly, so the comparison errs only at the rounding of the difference, not of `m x + b`, and lines whose values coincide in `T` are still ordered).

### Violated Preconditions

Under `NDEBUG` an out-of-bound slope or intercept can overflow the differences (meaningless breakpoints), and a `MonotoneCHT` slope strictly inside the hull's range is pushed at the front, breaking the hull; every loop still pops at most the stored lines and `queryMonotone` moves within the deque, so all calls end within their bounds.

- The one exception is a trap, not a loop: `LineContainer`'s breakpoint division in `lng` can be `LLONG_MIN / -1` once a difference wraps (`addLine(0, 2^62)` then `addLine(-1, -2^62)`), which raises SIGFPE on x86-64.
  - Dividing in `lll` instead costs about 20% of `LineContainer`'s time on valid lines (1,000,000 random `addLine` and `query` calls, g++-15 -O2: 0.26 s against 0.31 to 0.37 s), and a `b == -1` guard before it (`T(0 - ulng(a))`) 3% to 6% on the medians of the same workload (2026-12-22, 7 and 15 alternating runs, g++-15 -O2), so the division stays in `lng` unguarded.
- `RollbackCHT` and `PerMonotoneCHT` searches are bounded by the hull size and the chain's jump pointers, whatever the slopes; an `undo` with nothing to revert returns (Internals); a bad version reads as the empty one (Internals): a query returns `{NONE, -1}` and `addLine` adds a version holding the line alone.
- A self-`merge` would read `o.d` while swapping it away.

### MonotoneCHT

- **Input:** `MonotoneCHT<MAX = false, T = lng>`.
- **Result:** Ties (`T = lng`): when two hull lines are optimal at `x`, both queries return the front-most one, so `query` and `queryMonotone` always give the same `{value, line id}` (user decision 2026-10-28). For floating `T` the rounded neighbour comparisons need not be monotone along the hull, so the two queries may return different lines, each within the approximate contract.
- **Methods:**
  - `addLine(m, b)`: the slope must be at least or at most every stored slope (asserted against the hull's extreme slopes; lines that are not on the hull are dominated, so only the hull's extremes matter). Each call gets the next line id (0, 1, …), also when the line is discarded. Equal slopes keep the better intercept (the earlier line on a tie). Amortized O(1): each line is pushed and popped at most once.
  - `query(x)`: binary search for the first hull line not worse than its successor; returns `{value, line id}`, or `{NONE, -1}`. O(log(n)). Const.
  - `queryMonotone(x)`: moves the pointer `ptr` right while the next line is strictly better and left while the previous line is not worse, then returns as `query`. Correct for any `x` (the strict-then-tie-then-strict shape makes a local optimum global, and the two moves cannot alternate); O(1 + distance moved). For `T = lng` and `x` monotone in either direction across calls, the pointer moves O(n + q) in total: insertions shift it by one per popped line and clamp it into the hull. For floating `T` this amortized bound is not proved (rounding can break unimodality), only the per-call bound.
  - `addParabola(a, p, c)` and `queryParabola(a, x)` (Parabolas).
  - `merge(o)` (hitonanode `merge`; user decision 2026-11-22, back from the backlog by user decision 2026-12-21): adds the hull lines of `o` to `*this` by one merge of the two slope-ordered hulls, popping with `bad` as `addLine` does, in O(n + k) for n lines here and k hull lines of `o`.
    - The ids of `o`'s lines are offset by `cnt`, the `addLine` calls made here (merged lines count as calls of `o`: `cnt += o.cnt`), so ids stay unique and an id names the same line as before for both sides.
    - Of identical lines the earlier one (the one of `*this`) stays, which keeps the front-most tie rule. Lines `o` already discarded are not added; they would never be optimal.
    - `queryMonotone` restarts from the front (`ptr = 0`). Asserts `this != &o`; `o` is unchanged. The slopes of `o` need no order against those here.
- **Algorithm:** The hull and its test: Hull Test. Protected helpers: `result` (a stored line's value at `x` with the negation undone, and its id), `pushBack` (appends a line of the smallest slope, popping with `bad`; shared by `addLine`, `merge` and `StaticSegmentCHT`, a friend); `bad` and `notWorse` (the hull test and the neighbour comparison above) are templates over the line type in `cht_detail`, shared by every structure but `LineContainer`, beside `Wide<T>` (`lll` for `lng`, else `T`) and `plusSquare` (`y + a x^2` in `Wide<T>`), which the parabola wrappers use.

### RollbackCHT

- **Input:** `RollbackCHT<MAX = false, T = lng>`. Rollback convex hull trick (CF blog 51684 and its comments; CEOI 2009 Harbingers; user decision 2026-12-21 after the measurement in Benchmarks): a hull over slopes arriving at one end, `m` at most every stored slope (at least for `MAX`; asserted against the last hull line), with `undo` reverting the latest `addLine` in O(1). The standard use is a tree DP over a root path: add the vertex's line on entry, `undo` on exit.
- **Methods:**
  - `addLine`: Line ids are `his.size()` at the call: the `addLine` calls not undone before it, so an id is reused after its call is undone, as the tree DP's depth.
    - An `addLine` whose slope equals the last hull line's and whose intercept is not better changes nothing and logs a no-op entry, so it still takes an id and `undo` still pairs with it; one with a better intercept replaces that line (the binary search starts below it).
  - `query(x)`: binary search as `MonotoneCHT::query`, over the first `sz` slots; `{value, line id}` or `{NONE, -1}`; O(log(n)).
  - `undo()`: asserts there is a call to revert; under `NDEBUG` it returns (Internals).
  - `addParabola` and `queryParabola` (Parabolas).
- **Cost:** Memory: O(n) for n calls not undone at once, `h` keeping at most that many slots and `his` one entry per call.
- **Algorithm:** `h` holds the internal lower hull in its first `sz` slots, slopes strictly decreasing; the slots past `sz` are stale lines kept for `undo`. `addLine` finds by binary search the first position `l` whose line `bad` would pop (the pops of a deque hull form a suffix, since `bad(h[i - 1], h[i], f)` is monotone in `i` for an exact hull), writes `f` at `l` and sets `sz = l + 1`, logging `{l, old sz, old line at l}` in `his`; `undo` restores the slot and `sz`.
- **Why It Works:** Nothing is erased, so `undo` is O(1) and `addLine` O(log(n)) worst case, not amortized, which is what makes rollback correct (a deque's amortized pops would be repaid on every re-entry).

### PerMonotoneCHT

- **Input:** `PerMonotoneCHT<MAX = false, T = lng>`. Fully persistent monotone hull (Shohag `PersistentCHT`, ITMO `persistent_incremental_CHT`, CF blog 51684; user decision 2026-12-21): version 0 is empty, and `addLine(ver, m, b)` builds a new version from any version `ver`, its slope at most every slope of `ver` (at least for `MAX`; asserted against `ver`'s newest hull line), and returns the new version's id, which is also the line's id (1, 2, …). Earlier versions never change. `addParabola(ver, a, p, c)` likewise.
- **Methods:** `query(ver, x)`: asserts a valid version; `{value, line id}` or `{NONE, -1}` for an empty version; O(log(n)).
- **Algorithm:**
  - A version's hull is the chain from its root node through `par`, internal slopes increasing along it. Nodes are never modified: `addLine` finds where the new line attaches on `ver`'s chain and appends one node pointing there, so the versions form a tree of chains in O(1) memory per call. Equal slopes: a line no better than the root's makes the new version share `ver`'s root; a better one attaches past it.
  - Search: `bad` (removable lines) and `notWorse` (`query`) hold on a prefix of the chain from the root for an exact hull, so `climb` finds the last true node with skew-binary jump pointers. Both predicates are false on the chain's last node (`par = -1`), so a node `climb` stands on has a parent and a jump target other than itself, and it tests neither (`jmp`, `dep`; Myers' scheme): O(log(n)) per call, worst case, with no per-node table of log(n) ancestors as Shohag's has.
  - Protected helpers: `root(ver)` (the root node of a version, guarded; Internals) and `climb(u, pred)`.

### LineContainer

- **Input:** `LineContainer<MAX = false, T = lng>`.
- **Methods:**
  - `addLine(m, b)`: any slope; amortized O(log(n)). `s` is a multiset ordered by slope; `p` is the last `x` where the line is optimal (floor division for `lng`, plain division for floating `T`), `INF` for the last line (`LLONG_MAX`, or infinity), and a line whose `p` reaches its successor's is erased (KACTL `LineContainer`).
  - `query(x)`: the line with the first `p >= max(x, -INF + 1)`; returns the value or `NONE`. O(log(n)).
  - `addParabola(a, p, c)` and `queryParabola(a, x)` (Parabolas); `queryParabola` returns `NONE` on an empty container.
- **Algorithm:** Protected helpers: `div` (floor division for `lng`, plain division for floating `T`) and `isect` (sets `x->p` and reports whether `y` is no longer needed, KACTL's).
- **Why It Works:** A worse parallel line inserted first is never erased and keeps `p = -INF` (KACTL keeps it too); every integer breakpoint is at least `LLONG_MIN + 2 = -INF + 1`, so the search skips it and finds the first undominated line, optimal on all `x <= p` including `LLONG_MIN`. For floating `T`, `-INF + 1` is minus infinity and the key is `x`.

### StaticSegmentCHT

- **Input:** `StaticSegmentCHT<MAX = false, T = lng>`. Offline envelope of segments over known query points (maspypy `static_segment_cht` with `cht_monotone`; user decision 2026-12-21, kept on the measured crossover in Benchmarks). Domain as `MonotoneCHT` at the query points; floating `T` as there, the answer being the best of the node hulls' answers.
- **Methods:**
  - `addLine(m, b)` and `addSegment(l, r, m, b)` record their lines (a line covers every `lng`, `LLONG_MAX` included, a segment `[l, r)`; an empty or reversed segment is dropped; `segs` stores closed ends).
  - `query(xs)` answers every point of `xs` at once: the best value of a line or segment covering it, or `NONE`. `query` is const and may be called again after more calls.
- **Cost:** O((n + q) * log(q) + n * log(n)) time for n lines and q points, O(n * log(q) + q) workspace; the structure itself stores O(n).
- **Algorithm:** `query` sorts and deduplicates the points, sorts the lines by slope, splits each segment into the O(log(m)) canonical nodes of a segment tree over the points (one counting sort groups them by node, slope order kept), and builds each node's hull in one reused `MonotoneCHT` through `pushBack`, the domain having been asserted once per call, then sweeps the node's points with a pointer that only moves forward, for any `T`.
- **Uses:** Use: `LiChaoTreeCompressed` (row 21) answers the same offline problem online in O(log(m)^2) per segment; this form is 1.7 times faster when most segments are long and queries are many, and slower otherwise (Benchmarks). `LiChaoTree` stays the faster choice when every segment is a whole line.

### Lite Forms

`022-convexhulltrick_lite.hpp` (`03-cpp.md`, Lite Forms; written 2026-12-21, when the row's new members took every full form but `LineContainer` past 88 grab lines) holds four forms, each with `T` first and without a default, `lng` or a floating type, and `MAX` second.

- Each keeps its full type's fields, algorithm, ids, tie rule and bounds, its own copy of the hull test of Hull Test (`bad`, `notWorse` written inline where used once), and its `debugView` hook but no `<<`.
- The forms drop the domain assertions (`cht_detail::inDomain`, the slope order), which guard no memory access; the caller keeps those domains.
- `MonotoneCHTLite<T, MAX = false>`: every operation of `MonotoneCHT` (`addLine`, `addParabola`, `merge`, `query`, `queryParabola`, `queryMonotone`); keeps the self-merge assertion.
- `RollbackCHTLite<T, MAX = false>`: every operation of `RollbackCHT`; keeps the assertion of `undo` and its guard (Internals).
- `PerMonotoneCHTLite<T, MAX = false>`: every operation of `PerMonotoneCHT`, with `climb`; keeps the version assertions and their guards (Internals).
- `StaticSegmentCHTLite<T, MAX = false>`: `addLine`, `addSegment` and `query` of `StaticSegmentCHT` with the same canonical decomposition, but a vector of lines per node and a stack hull with a pointer sweep per node in place of the counting sort and the reused `MonotoneCHT`, the same bounds at a larger constant. Its query returns `NONE` where no segment covers a point, through an internal `max()` sentinel that a value never reaches.

`LineContainer` prints in at most 88 lines and needs no form.

### Printing

- `MonotoneCHT`: `os << h` writes the hull's lines in id order (`03-cpp.md`, Printing: a container of functions its functions in id order), as given (`m b` each, negation undone), separated by single spaces, nothing when empty, in O(n * log(n)) time and O(n) space; lines a later one removed from the hull are not printed.
  - The `debugView` hook (`03-cpp.md`, Printing) records `lines` as `(m, b, line id)` front to back (for `MAX = false` the slopes decrease, for `MAX = true` they increase) and `ptr`, the hull position `queryMonotone` starts from.
- `RollbackCHT`: `os << c` writes the current hull lines in id order (hull order is id order here, since each line enters at the end), as given (`m b`), single spaces, nothing when empty; the hook records `lines` as `(m, b, line id)` and `calls`, the `addLine` calls not undone.
- `PerMonotoneCHT`: `os << c` writes the newest version's hull in id order (a persistent structure prints its newest version, `03-cpp.md`, Printing); the hook records `nodes` as `(m, b, line id, par)` in creation order and `roots`, each version's root node (-1 for an empty one).
- `StaticSegmentCHT`: `os << g` writes the stored segments' lines in call order (`m b`); the hook records `segments` as `(l, r, m, b)` with closed ends `l <= x <= r`, a line as `(LLONG_MIN, LLONG_MAX, m, b)`.
- `LineContainer`: `LineContainer` keeps no line ids, so slope order stands in for the id order of `03-cpp.md` (Printing): `os << c` writes the stored lines in slope order of the internal upper envelope (ascending slope for `MAX = true`, descending for `MAX = false`), as given (`m b` each, negation undone), separated by single spaces, nothing when empty, in O(n) time; a dominated parallel line kept with `p = -INF` prints too.
  - The hook records `lines` as `(m, b, p)`, `p` as stored (`INF` for the last line: `LLONG_MAX`, or infinity).

### Internals

Notes on the internals the header's comments do not hold, by declaration (`03-cpp.md`, Comments).

- `RollbackCHT::undo`: reverts the latest `addLine` not yet undone.
  - Guard, `if (his.empty()) { return; }`: an `undo` with nothing to revert returns under `NDEBUG` instead of reading `his.back()` of an empty vector (Violated Preconditions); with assertions on, the `assert` before it stops first. The tester's `NDEBUG` block (`bounded`) undoes an empty and an exhausted history, then checks a later query.
- `RollbackCHTLite::undo`: as `RollbackCHT::undo`.
  - Guard, `if (his.empty()) { return; }`: as in `RollbackCHT::undo`; `bounded` checks the Lite form the same way.
- `PerMonotoneCHT::root`: the root node of version `ver`, for `addLine` and `query`.
  - Guard, `return 0 <= ver && ver < int(roots.size()) ? roots[ver] : -1;`: under `NDEBUG` a bad version reads as the empty one instead of reading `roots` out of range, whose garbage could become a node's own `par` and keep `climb` from moving (Violated Preconditions); with assertions on, the `assert` before each call stops first. `bounded` queries versions -1, past the end and 2^30, adds lines to two bad versions and checks them and a valid version after.
- `PerMonotoneCHTLite::root`: as `PerMonotoneCHT::root`.
  - Guard, `return 0 <= ver && ver < int(roots.size()) ? roots[ver] : -1;`: as in `PerMonotoneCHT::root`; `bounded` checks the Lite form the same way.

### Legacy Mapping

No legacy source (`OLD/[1] algorithms.cpp:661-691`, an unfinished complex-number monotone hull, is accounted for in [021-lichao.md](021-lichao.md#legacy-mapping)).

| Removed | Replacement |
|---|---|
| Planned names: `queryWitness`, `query (monotone pointer)`, `query (binary search)` | `query` and `queryMonotone`, both returning `{value, line id}` (user decision 2026-10-28: `query` was the value field of the witness form) |
| ei1333 `ConvexHullTrickAddMonotone` `add`, `query`, `query_monotone_inc`, `query_monotone_dec` | `addLine`, `query`, `queryMonotone` (non-destructive, either direction) |
| maspypy `CHT_monotone`, suisen `MonotonicCHT` | `MonotoneCHT` |
| KACTL, Nyaan `LineContainer`, maspypy `CHT`, suisen `ConvexHullTrick` | `LineContainer` |
| hitonanode `MonotoneConvexHullTrick` `merge`, `add_convex_parabola`, `parabola_get`, `parabola_lower_bound` | `MonotoneCHT::merge`, `addParabola`, `queryParabola` |
| Shohag `PersistentCHT` `insert`, `query`, ITMO `persistent_incremental_CHT` | `PerMonotoneCHT` `addLine`, `query` |
| rollback CHT, Harbingers CHT | `RollbackCHT` |
| maspypy `Static_Segment_CHT`, offline segment CHT | `StaticSegmentCHT` |

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/022-convexhulltrick_tester.cpp`, entry `022-convexhulltrick_tester.py` (driver `_00_contest_runner.py`; three builds; 39 assertion probes, 7 of them on the Lite forms). Quick mode runs a box of 2 at depth 3/2, 300 random runs and 3000 lines at scale.

- Floating oracle: the tester checks floating lines against a `_Float128` brute force. On aarch64 `long double` is already binary128, so it gains no precision there; the `8 eps (1 + mag)` tolerance was calibrated on x87 and passed the aarch64 quick run.
- Every group runs for both orientations; for `lng`, every `queryMonotone` is preceded by a const `query` at the same `x` and must return the identical `{value, line id}`, and the returned line must be the front-most optimal one (steepest optimal internal slope, then the earliest identical line).

| Operation | Test | Oracle |
|---|---|---|
| `MonotoneCHT` `addLine` (front and back, equal slopes, identical and discarded lines), `query` (through `std::as_const`), `queryMonotone` (increasing, decreasing, constant, random and alternating x, interleaved with insertions at both ends) | `edges`, `crossings` (at, before and after integer and fractional breakpoints, negative ones), `concurrent`, `boundary` (`m * x` or `m * x + b` at `±(2^63 - 2)`, both insertion orders), `extremes` (slopes and intercepts up to `±(2^62 - 1)` with x in {-1, 0, 1}; Library Checker bounds), `exhaustive` (every insertion sequence over a small box, 278k sequences in full, each queried at every x of a window), `random` (5000 runs of up to 12 lines plus 2 * 1250 runs of up to 200 in full), `scale` (2 * 10^5 lines and queries, 4 patterns; 3 * 10^5 in stress) | `__int128` brute force over all added lines; the returned id attains the value; no earlier identical line; a tester-local Li Chao tree at scale (spot-checked against the brute force); total pointer moves at most 3(n + q) + 3 |
| `LineContainer` `addLine` (random, ascending, descending, few distinct and repeated slopes, alternating ends), `query` (including `LLONG_MIN` on a min and a max container) | The same groups | The same brute force; the Li Chao check at scale |
| Tie rule (`lng`) | `ties` (y = x and y = -x at 0, concurrent triples, ties at breakpoints, pointer approaching from both sides) | Expected front-most line id |
| Floating `T` (`double`, `long double`): `addLine`, `query`, `queryMonotone` for both structures | `floating edges`, `floating random` (40 runs of up to 30 lines quick, 400 of up to 80 full; a quarter with integer inputs; x up to 10^6, 1000 or 1), `floating scale` (3000 quick, 10^5 full) | Brute force in `long double` (for `double`) or `_Float128` (for `long double`) within `8 eps (1 + max(abs(m x) + abs(b)))`, eight times the worst error seen; each returned id's line evaluates in `T` exactly to the returned value; a `_Float128` Li Chao oracle at scale |
| `NONE`, `{NONE, -1}` when empty | `edges`, `floating edges` | Literal values (`max()`, `lowest()` for floating `T`) |
| `<<`, `debugView` of every structure | `printing` | Literal text: empty structures, a three-line `MonotoneCHT` after a `queryMonotone` moved its pointer, a `MonotoneCHT` whose front insertion puts id order against hull order, a `MAX` hull (negation undone), a `LineContainer` with a finite and an `INF` breakpoint, a `double` one with an infinite breakpoint, a `RollbackCHT` with a no-op line and after two `undo`s, a `PerMonotoneCHT` branch and a dominated equal slope, a `StaticSegmentCHT` with a line, a segment and an empty segment |
| `MonotoneCHT::merge` | `MonotoneCHT merge` (`mergeRandom`: two random hulls, a third of the runs merging lines of the first again, merges with empty hulls, then further lines at either end and pointer queries); `floating MonotoneCHT merge` (`fmergeRandom`, the same on floating hulls) | The brute force over the union (floating: within `8 eps (1 + mag)`), ids of the second offset by the first's count; front-most optimal id |
| `RollbackCHT` `addLine` (equal slopes kept or replacing, dominated lines), `query`, `undo` (to empty, id reuse) | `RollbackCHT edges`, `RollbackCHT exhaustive` (every sequence of up to 4 lines from a box of 2 through `addLine` and `undo`, every x of a window after each), `RollbackCHT random` (walks of `addLine`, `undo` and queries on the small, Library Checker and extreme boxes), `RollbackCHT scale` (a 2 * 10^5-step walk), `floating RollbackCHT random` | The brute force over the lines not undone; front-most optimal id; floating within `near`'s tolerance |
| `PerMonotoneCHT` `addLine (version)`, `query (version)`, returned ids | `PerMonotoneCHT exhaustive` (every sequence on a chain of versions, every x on each), `PerMonotoneCHT random` (branches from the latest or a random version; answers recorded at creation given again at the end), `PerMonotoneCHT scale` (2 * 10^5 versions), `floating PerMonotoneCHT random` | The brute force over the version's chain of lines; front-most optimal id; old versions unchanged |
| `StaticSegmentCHT` `addLine`, `addSegment` (empty, reversed, unbounded, repeated slopes), `query` (unsorted points with duplicates, segment ends, empty point lists, a second query) | `StaticSegmentCHT random` (small, Library Checker and extreme boxes), `StaticSegmentCHT scale` (2 * 10^5 calls and points, 3000 in the checked build where `_GLIBCXX_DEBUG` makes `lower_bound` linear), `floating StaticSegmentCHT random`, `printing` | `segBrute`: the best covering call in `__int128`, `NONE` where none covers; floating within `near`'s tolerance |
| `addParabola`, `queryParabola` of `MonotoneCHT`, `RollbackCHT`, `PerMonotoneCHT`, `LineContainer` | `parabolas` (a in [-3, 3], p sorted so the slopes arrive in order, 4 random x in [-1200, 1200] after each insertion, empty structures); `parabolaWide` (a = ±1 with a p^2 or a x^2 alone past `lng`, p up to ±3.053e9 or x up to ±3.2e9, every line and answer in the domain); `floating parabolas` (`fparabolas`: real or integer a, p, c, x; empty structures) | The brute force over the parabolas in `__int128`; floating: the brute force over the stored lines plus a x^2 in `Q<T>` within `8 eps (1 + mag)`, mag counting the absolute value of a x^2, and each returned id's line plus `a * x * x` evaluating in `T` to the value |
| Hull test under rounding (`cht_detail::bad`) | `inverted` (three `long double` lines through nearly one point, the last two nearly parallel; 41 points across the interval the old test answered wrongly; every structure, both `MAX`) | The `_Float128` brute force within `near`'s tolerance |
| Lite forms: `MonotoneCHTLite`, `RollbackCHTLite`, `PerMonotoneCHTLite`, `StaticSegmentCHTLite`, every operation and `debugView` | `suite` and `fsuite` (`double`, `long double`) with `LT = true`: every group above on the Lite forms through the aliases `MCHT`, `RCHT`, `PCHT`, `SCHT`, at half the runs and scale; `Lite inverted crossings`; `liteViews` (the full hooks' literals); `bounded` | As for the full types |
| Preconditions | `invalid` | `MonotoneCHT` slope and intercept at `±2^62`, slope strictly inside the hull range (min and max), floating slope `1e200` and intercept `1e-200` outside `[2^-256, 2^256]`, a self-merge; `LineContainer` slope and intercept at `±2^62`, `long double` slope `1e1300`; `RollbackCHT` slope and intercept at `±2^62`, a slope against the order (min and max), a floating slope `1e200`, `undo` on an empty and an exhausted history; `PerMonotoneCHT` versions past the end and negative in `addLine` and `query`, a slope against the order (min and max), a slope at `2^62`; `StaticSegmentCHT` a slope at `2^62` (`addSegment`) and an intercept at `-2^62` (`addLine`); for the Lite forms each assertion they keep (`lite-*`: a self-merge, `undo` on an empty and an exhausted history, versions past the end and negative in `addLine` and in `query`) |

## Commands and Results

2026-12-22 (DS11 `/finish`), Linux 7.2 x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1, after the full audit's and the closing review's fixes (the last of them the version guard of `PerMonotoneCHT`).

| Run | Result |
|---|---|
| `07-checks.py DS11`, 15 stages | PASS, filtered because other sessions' uncommitted files in the same checkout are not DS11's |
| full, GCC 16.2.1 | PASS, 3 configurations, 105,647,289 checks optimized, 105,603,617 checked, 39 assertion probes; peak 3125 MB |
| full, GCC 14.4.1 | PASS; peak 3073 MB |
| stress, one round | PASS; 114,621,121 checks optimized; peak 1106 MB |
| extraction `ops`, `testers` and `lite`, the coverage run below, `08-migration.py --check`, `02-integration.py` (peak 5430 MB), the validator and the brace check | PASS |
| full with seed 20261221, before the hull test's fix | FAIL: found the hull test's rounding defect (History) |
| `022-convexhulltrick_tester.py --mode full --seed 20261221` and `--mode stress --seed 3`, after the fix | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 20261221
python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode stress --seed 3
python3 '96-Local Testing/07-checks.py' DS11 --jobs 4 --only '^022-convexhulltrick |^extraction (ops|testers|lite) 02[12]-|^migration$|^integration$|^consistency$|^braces$|^workspace$'
```

Coverage run (2026-12-22, header blob `401880879e45`; `05-testing.md`, Coverage), the stage `022-convexhulltrick coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 229 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/022-convexhulltrick_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 151 branches, 15 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 51, 57, 72, 142, 163, 213, 233, 288, 341 and 346, which the checked build's `--invalid` probes reach in processes the coverage run does not count; lines 9, 12: the failure outcomes of `cht_detail::inDomain`, which only those assertions call; line 264: the constant condition of `while (true)`, which the compiler decides. Not listed but never taken either: the false outcomes of the slope-order assertions at lines 144 and 216 (`sz == 0 || f.m <= h[sz - 1].m`, `v < 0 || f.m <= ns[v].f.m`), which the branch listing merges with the first operand's outcomes (open follow-up 1 of SUP48); the `--invalid` probes against the order reach them.

Coverage run (2026-12-22, lite blob `0b54edbb068e`; `05-testing.md`, Coverage), the stage `022-convexhulltrick coverage` (its Lite forms, in the same builds):

```
# lines and branches: the commands above
gcov ...      # 175 lines with a counter in 2 builds, 0 never executed; no function body without a counter
llvm-cov ...  # 112 branches, 5 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 44, 123, 175 and 194, reached only by the `--invalid` probes; line 218: the constant condition of `while (true)`.

## Benchmarks

### Is RollbackCHT Faster than a Li Chao Tree with Undo?

The Contest profile keeps a slower algorithm beside a faster one only for a reason of `01-principles.md` (Priority), so the two structures that overlap row 21 were measured against it before they were added (user decisions 2026-12-21). Machine: Intel Core i9-11900H, `g++-15 -O2`, each run alone under the memory cap's exclusive reservation; every structure's answers hashed and identical in every run.

Rollback CHT against Li Chao with `UNDO`: the Harbingers tree DP (dp(v) = min over ancestors u of dp(u) - dist(u) V_v + dist(v) V_v + S_v), one `addLine` on entry and one `undo` on exit, on random trees, paths and caterpillars (edge lengths in [1, 10^4] at n = 10^5, [1, 10^3] at n = 10^6, so every value fits `lng`; seed 1). Median user-space megacycles of 7 in-process repetitions (perf_event_open), the DP alone, with the header's `RollbackCHT` after the `bad` change; `lc` is `LiChaoTree<false, true>` over the depth range, `lcc` `LiChaoTreeCompressed<false, true>` over the depths.

| n | Tree | RollbackCHT | lc | lcc | lc / RollbackCHT | lcc / RollbackCHT |
|---|---|---|---|---|---|---|
| 10^5 | random | 23.3 | 44.3 | 122.4 | 1.9 | 5.3 |
| 10^5 | path | 18.5 | 119.3 | 142.4 | 6.4 | 7.7 |
| 10^5 | caterpillar | 16.4 | 104.7 | 136.0 | 6.4 | 8.3 |
| 10^6 | random | 786.6 | 1177.8 | 2817.0 | 1.5 | 3.6 |
| 10^6 | path | 187.6 | 1242.4 | 2344.6 | 6.6 | 12.5 |
| 10^6 | caterpillar | 171.5 | 1109.0 | 2224.1 | 6.5 | 13.0 |

Peak memory at n = 10^6 on the path: 117 MB against 355 MB (`lc`) and 379 MB (`lcc`). The random-tree rows are dominated by the DFS's cache misses (depth about 30), which all three share. A 35-line prototype without ids and history, measured first on GCC 15 and 16, was faster still (ratios 1.8 to 23); the header pays for the ids and the logged no-op calls.

**Conclusion:** `RollbackCHT` is faster on every row, so it is kept as faster and leaner.

### When Is StaticSegmentCHT Faster than Li Chao?

Measured on 2026-12-21 under the conditions of the first question. Offline segments against Li Chao: n calls and q points in [-10^9, 10^9], slopes in [-10^9, 10^9] and intercepts in [-10^18, 10^18]; long segments have both ends uniform, short ones a length in [1, 10^6], and full ones cover the whole range. Median wall-clock milliseconds of 7 runs, from the calls to the answers; `StaticSegmentCHT` with one reused hull and counting-sorted node lists (a first form with a vector per node and a new hull per node won only 1.31 to 1.64 times on long segments and lost elsewhere).

| n | q | Segments | StaticSegmentCHT | LiChaoTreeCompressed | LiChaoTree | Compressed / Static |
|---|---|---|---|---|---|---|
| 2 * 10^5 | 2 * 10^5 | long | 301 | 503 | 1486 | 1.67 |
| 5 * 10^5 | 5 * 10^5 | long | 1287 | 2250 | 5597 | 1.75 |
| 2 * 10^5 | 2 * 10^5 | short | 202 | 192 | 1022 | 0.95 |
| 2 * 10^4 | 2 * 10^4 | short | 10.2 | 9.3 | 35.1 | 0.92 |
| 2 * 10^5 | 2 * 10^5 | full | 202 | 179 | 36 | 0.88 |
| 2 * 10^5 | 2 * 10^3 | long | 179 | 94 | 1702 | 0.52 |
| 2 * 10^3 | 2 * 10^5 | long | 52 | 51 | 28 | 0.99 |

**Conclusion:** `StaticSegmentCHT` wins 1.7 times when most segments are long and the points are about as many as the calls, the workload of its catalog problem, and loses up to 2 times with few points; it is kept as faster above that crossover (`01-principles.md`, Priority; decided alone on 2026-12-21 under the user's instruction to keep it only on a measured win). The `bad` change of 2026-12-21 keeps the operation count of every hull test, so these numbers stand.

The move of 2026-12-24 (SUP51), the stage `022-convexhulltrick moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `a26590fe4174`, base blob `401880879e45`): identical against f9696e62aaf2, 3 builds, 5730 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `0b54edbb068e`, base blob `0b54edbb068e`): identical against f9696e62aaf2, 3 builds, 5730 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `27024020eb2c`, base blob `a26590fe4174`): identical against ed5217f1f54a, 3 builds, 5730 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `d345bfaa50e1`, base blob `0b54edbb068e`): identical against ed5217f1f54a, 3 builds, 5730 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

The first two rows were fetched on 2026-10-28 by the completeness sweep ([00-sources.md](00-sources.md#fetched-2026-10-28-ds11-sweep)); the implementation was written from the contract. The hitonanode, ShahjalalShohag and ITMO, and maspypy rows were fetched on 2026-12-21 ([00-sources.md](00-sources.md#fetched-2026-12-21-ds11-sweep)), the CF blog 51684 and Harbingers row on 2026-11-22 ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)).

| Source | Use |
|---|---|
| KACTL `LineContainer.h` | Multiset with mutable breakpoints, floor-division intersections, the erase cascade. |
| ei1333 `convex-hull-trick-add-monotone`; maspypy `cht_monotone`; suisen `monotonic_convex_hull_trick`; cp-algorithms *Convex hull trick*; OI Wiki *斜率优化* | Deque insertion at either end, monotone queries in both directions, exact cross-multiplied removal test. |
| hitonanode `convex_hull_trick/add-get-monotone_cht.hpp` (`95-Resources/14-Web Pages/078-github_hitonanode_convex_hull_trick_add_get_monotone_cht-add_get_monotone_cht.hpp`), `convex_hull_trick/convex_hull_trick.hpp` (`95-Resources/14-Web Pages/078-github_hitonanode_convex_hull_trick_convex_hull_trick-convex_hull_trick.hpp`) | `merge` of two monotone hulls and the parabola wrappers `add_convex_parabola`, `parabola_get`, `parabola_lower_bound`. |
| ShahjalalShohag `Persistent CHT.cpp` (`95-Resources/14-Web Pages/078-github_shahjalalshohag_dynamic_programming_optimizations_persistent_cht-persistent_cht.cpp`); ITMO teambook `RationalLineContainer.h` (`95-Resources/14-Web Pages/078-github_gmkirkon_itmo_teambook_kactl_data_structures_rationallinecontainer-rationallinecontainer.h`), `persistent_incremental_CHT` | The persistent monotone hull: a new version from any version by binary lifting over the hull chain. `PerMonotoneCHT` keeps the chain and replaces the lifting table by skew-binary jump pointers. |
| maspypy `convex/static_segment_cht.hpp`, `convex/cht_monotone.hpp` (`95-Resources/14-Web Pages/078-github_maspypy_convex_static_segment_cht-static_segment_cht.hpp`, `95-Resources/14-Web Pages/078-github_maspypy_convex_cht_monotone-cht_monotone.hpp`) | The offline segment envelope: canonical segment-tree nodes over the sorted points, one monotone hull per node, points swept in order. |
| CF blog 51684 *Fully persistent convex hull trick* (`95-Resources/14-Web Pages/009-codeforces_blog_51684-fully_persistent_convex_hull_trick.pdf`), CEOI 2009 *Harbingers* (`95-Resources/14-Web Pages/009-ceoi_2009_harbingers-official_statement.pdf`) | The rollback CHT with binary-search insertion and O(1) undo, and its tree DP, the benchmark above. |

## Limits and Handoffs

None.

## Aliases

convex hull trick, CHT; 斜率优化, 凸包优化, 凸壳优化, 凸包技巧, 动态凸壳; slope optimization, DP slope optimization.

## History

- 2026-10-28: DS11 first implementation; the tester found the `LLONG_MIN` query defect and the review the narrow value domain of the negated side (both fixed, `boundary` group added) plus two style findings; full (seed 20261028) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-28: `/finish` DS11: floating `T` with an asserted magnitude domain and the front-most tie rule for `lng` (user decisions), tolerance tightened to `8 eps (1 + mag)`; neighbours compared through slope and intercept differences (`notWorse`) after floating stress seed 7 failed on two hull lines `3e-10` apart in slope that evaluated to the same `double`; quick, full on g++ and g++-14 and stress (seeds 1 to 5 and 7) passed.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): the floating oracle type `__float128` became `_Float128`, which aarch64 g++ also provides; quick passed on x86-64 and on aarch64 under qemu-user, full on g++ and g++-14.
- 2026-11-07: SUP24 follow-up added the Chinese search aliases (`grab --find`); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-10: `/finish` SUP27 (user decision 2026-11-10): the alias `convex hull trick`, `CHT` restores the `simple` corpus rank that rows added by SUP23 and SUP26 had taken; `14-search_tester.py --mode quick` passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): `06-compare.py tokens` against commit e3d16c3 gave IDENTICAL; helpers under `protected:` (2 structs), `<<` and the `debugView` hook with their printing test, `## Contracts`; the folder review's changes (`MonotoneCHT`'s `<<` in id order from a sorted copy, the data line of `LineContainer`'s envelope, a tester hull whose order differs from the ids); `07-checks.py --headers` passed every stage of this header.
- 2026-12-21: DS11 completeness sweep (user decisions): `RollbackCHT`, `PerMonotoneCHT`, `StaticSegmentCHT`, `MonotoneCHT::merge` and the parabola wrappers added, measured where they overlap row 21 (Benchmarks). The full run's floating `RollbackCHT` test then found the hull test's rounding defect (wrong answers up to 2272 on `long double` lines, shared with `MonotoneCHT`), fixed by comparing neighbouring crossings, with the regression test `inverted`. The Lite forms followed; the coverage run then showed `climb`'s tests of the chain's end never false, and they went.
- 2026-12-21: DS11 package review: `StaticSegmentCHT` and its Lite form left `x = LLONG_MAX` uncovered by lines (a wrong answer), since a line was stored as `[LLONG_MIN, LLONG_MAX)`; segments now keep closed ends, with the test `segEnds`. The node hulls build through `MonotoneCHT::pushBack` without per-line assertions, the negative-version query probes were added, and `LineContainer`'s division trap on out-of-domain lines under `NDEBUG` is documented (Violated Preconditions).
- 2026-12-22: `/finish` DS11: a full `@reviewer` audit (no wrong answer) found the parabola wrappers overflowing `lng` in `a * p^2` and `a * x^2` on in-domain inputs; both now go through `cht_detail::plusSquare` in `Wide<T>`, with the tests `parabolaWide`, `floating parabolas` and `floating MonotoneCHT merge`. The closing review found a bad version hanging `PerMonotoneCHT` and its Lite form under `NDEBUG`, now read as the empty one through the guarded `root`; the Lite domain clause gained `abs(m * x)` and the floating domain; `LineContainer`'s division trap stays documented with a measured guard cost. Final checks passed (Commands and Results).
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
- 2026-12-23: SUP51: the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents); in the header, `LineContainer` moved above `StaticSegmentCHT`, and the Lite forms are unchanged. The boundaries under Limits and Handoffs moved to Contracts (Scope). The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 98 items and failed 2, with all tasks right; the second read the 7 changed items and failed none; the last read 3 later changes and failed none. A first reader that missed a planted mistake was replaced. After the final review of the same day, a new reader read the 15 changed items and failed 1; the last one read 3 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
