# 009-triangle.hpp

## Overview

This header answers questions about a single triangle. It finds the area, the angles, the heights, the special points such as the centre of the incircle, and the place of another point. There are two types. `Triangle2` takes corners with whole coordinates, and most of its results are exact. `TriangleApprox` takes corners with decimal coordinates, and its results are rounded. `heronAreaApprox` finds the area from three lengths. For shapes with more corners, use [`003-polygon.hpp`](003-polygon.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Counterclockwise:** against the direction in which the hands of a clock turn. The corners (0, 0), (1, 0), (0, 1) stand in this order.
- **Opposite side of a corner:** the side between the other two corners.
- **Altitude:** the straight line from a corner to the line through the opposite side, at a right angle to it. Its end on that line is its foot.
- **Median:** the straight line from a corner to the middle of the opposite side. That middle point is its foot.
- **Centroid:** the point where the three medians meet. A triangle cut out of cardboard balances on it.
- **Orthocentre:** the point where the lines of the three altitudes meet.
- **Circumcircle:** the circle through all three corners.
- **Incircle:** the largest circle inside the triangle. It touches all three sides.
- **Excircle:** a circle outside the triangle that touches one side and the lines through the other two sides.
- **Nine-point circle:** the circle through the middles of the three sides. It also goes through the feet of the altitudes.
- **Weights of a point:** three numbers that say how close the point is to each corner. The corner `a` has the weights 1, 0, 0, and the centroid has three equal weights. A point outside has a negative weight.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the angles</td><td><code>t.angles()</code></td><td class=mid><a href="#triangleapprox-size-and-shape">TriangleApprox: Size and Shape</a></td></tr>
<tr><td>Find the incircle</td><td><code>t.incircleApprox(out)</code></td><td class=mid><a href="#triangleapprox-centres-and-circles">TriangleApprox: Centres and Circles</a></td></tr>
<tr><td>Find the area from the lengths of the three sides</td><td><code>heronAreaApprox(x, y, z, out)</code></td><td class=mid><a href="#approximate-triangles">Approximate Triangles</a></td></tr>
<tr><td>Find twice the area of a triangle with whole coordinates</td><td><code>e.area2()</code></td><td class=mid><a href="#triangle2-size-and-shape">Triangle2: Size and Shape</a></td></tr>
<tr><td>Find the exact centre of the circumcircle</td><td><code>e.circumcenter()</code></td><td class=mid><a href="#triangle2-centres-and-circles">Triangle2: Centres and Circles</a></td></tr>
<tr><td>Find out whether a point lies inside a triangle</td><td><code>e.locate(p)</code></td><td class=mid><a href="#triangle2-points-and-coordinates">Triangle2: Points and Coordinates</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/009-triangle.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12, and `≈` marks a rounded result. The first block makes what the other blocks use.

#### TriangleApprox: Construction

```cpp
// Make a triangle with a right angle at (0, 0). Its corners are `t.a`, `t.b`, and `t.c`.
TriangleApprox t({0, 0}, {4, 0}, {0, 3});
t.a;    // = [x: 0, y: 0]
t.b;    // = [x: 4, y: 0]

// Make the same triangle with whole coordinates. The examples of Triangle2 below use it.
Triangle2 e({0, 0}, {4, 0}, {0, 3});
```

#### TriangleApprox: Size and Shape

```cpp
// Find twice the area, and the area.
t.area2();        // = 12
t.area();         // = 6

// Find the lengths of the sides opposite `a`, `b`, and `c`, and the sum of the three.
t.sides();        // = {5, 3, 4}
t.perimeter();    // = 12

// Find the angles at `a`, `b`, and `c`. They are in radians, so a right angle is about 1.5708.
t.angles()[0];    // ≈ 1.5708
t.angles()[1];    // ≈ 0.643501
t.angles()[2];    // ≈ 0.927295
```

#### TriangleApprox: Altitudes and Medians

```cpp
// Find the length and the foot of the altitude from `a`.
t.altitudes()[0];         // ≈ 2.4
t.altitudeFeet()[0].x;    // ≈ 1.44
t.altitudeFeet()[0].y;    // ≈ 1.92

// Find the length and the foot of the median from `a`.
t.medians()[0];           // ≈ 2.5
t.medianFeet()[0];        // = [x: 2, y: 1.5]
```

#### TriangleApprox: Centres and Circles

```cpp
// Find the centroid.
t.centroid().x;               // ≈ 1.33333
t.centroid().y;               // ≈ 1

// Find the circumcircle. The function writes it to `out`, and returns `false` if there is none.
CircleApprox out;
t.circumcircleApprox(out);    // = true
out.c;                        // = [x: 2, y: 1.5]
out.r;                        // ≈ 2.5

// Find the incircle.
t.incircleApprox(out);        // = true
out.c;                        // = [x: 1, y: 1]
out.r;                        // ≈ 1

// Find the excircle that touches the side opposite `a`. The corners have the numbers 0, 1, and 2.
t.excircle(0, out);           // = true
out.c;                        // = [x: 6, y: 6]
out.r;                        // ≈ 6

// Find the nine-point circle and the orthocentre.
t.ninePointCircle(out);       // = true
out.r;                        // ≈ 1.25
dpoint h;
t.orthocenter(h);             // = true
h;                            // = [x: 0, y: 0]
```

#### TriangleApprox: Points and Coordinates

```cpp
// Find the weights of the point (1, 0.75).
array<long double, 3> w;
t.barycentric({1, 0.75}, w);                           // = true
w;                                                     // = {0.5, 0.25, 0.25}

// Find the point that has these weights.
dpoint q;
t.fromBarycentric(w, q);                               // = true
q;                                                     // = [x: 1, y: 0.75]

// Move the triangle by 10 to the right.
t.transform(Affine2Approx::translation({10, 0})).b;    // = [x: 14, y: 0]
```

#### Approximate Triangles

```cpp
// Find the area of a triangle whose sides have the lengths 3, 4, and 5.
long double area = 0;
heronAreaApprox(3, 4, 5, area);    // = true
area;                              // ≈ 6

// Try the lengths 1, 2, and 9. No triangle has them, so `area` does not change.
heronAreaApprox(1, 2, 9, area);    // = false
```

#### Exact Triangles

```cpp
// Find the weights of the point (1, 1) in a triangle with whole coordinates.
Barycentric2 v;
Triangle2({0, 0}, {4, 0}, {0, 3}).barycentric({1, 1}, v);    // = true

// Read them. The weights are 5/12, 3/12, and 4/12.
v.w;                                                         // = {5, 3, 4}
v.d;                                                         // = 12
v.approx()[1];                                               // ≈ 0.25
```

#### Triangle2: Construction

```cpp
// Make a triangle with whole coordinates, and then move the corner `c`.
Triangle2 f({0, 0}, {2, 0}, {0, 2});
f.c = {0, 5};
f.area2();    // = 10
```

#### Triangle2: Size and Shape

```cpp
// Find twice the area. It is positive, because the corners stand in counterclockwise order.
e.area2();         // = 12
e.orient();        // = 1
e.areaApprox();    // = 6

// Ask what kind of triangle it is. The result 0 means that it has a right angle.
e.angleKind();     // = 0
```

#### Triangle2: Altitudes and Medians

```cpp
// Find the squares of the lengths of the altitudes, as fractions.
e.altitudes2();       // = {144/25, 16, 9}

// Find the feet of the altitudes. Each one is the point (x / d, y / d).
e.altitudeFeet();     // = {[x: 36, y: 48, d: 25], [x: 0, y: 0, d: 1], [x: 0, y: 0, d: 1]}

// Find the squares of the lengths of the medians, and the foot of the median from `a`.
e.medians2();         // = {25/4, 73/4, 13}
e.medianFeet()[0];    // = [x: 4, y: 3, d: 2]
```

#### Triangle2: Centres and Circles

```cpp
// Find the centroid, the centre of the circumcircle, and the orthocentre.
e.centroid();                   // = [x: 4, y: 3, d: 3]
e.circumcenter();               // = [x: 4, y: 3, d: 2]
e.orthocenter();                // = [x: 0, y: 0, d: 1]

// Find the square of the radius of the circumcircle. It is 25 / 4.
auto r2 = e.circumradius2();
r2.num == 25 && r2.den == 4;    // = true
```

#### Triangle2: Points and Coordinates

```cpp
// Compare points with the triangle: -1 is inside, 0 is on the border, and 1 is outside.
e.locate({1, 1});            // = -1
e.locate({2, 0});            // = 0
e.locate({4, 3});            // = 1

// Find the weights of the point (1, 1). All three are multiplied by `z.d`, so they are whole.
Barycentric2 z;
e.barycentric({1, 1}, z);    // = true
z.w;                         // = {5, 3, 4}

// Turn it into a TriangleApprox to use the functions that only that type has.
e.approx().perimeter();      // = 12
```

### Good to Know

The most important points come first.

- **Large numbers:** the coordinates of a `Triangle2` may be at most 10^9, positive or negative. A larger one stops the program at an `assert`, but a corner that you change later is not checked.
- **Flat triangles:** if the corners lie on one line, there is no circumcircle and no orthocentre. `Triangle2` stops the program at an `assert` then, also in `e.angleKind()`, so ask `e.orient() != 0` first. `TriangleApprox` returns `false`, but because of rounding, it can miss that decimal corners lie on one line.
- **Equal corners:** angles and altitudes need three different corners. Otherwise the program stops at an `assert`.
- **Results in `out`:** a function that returns `false` does not change `out`.
- **Rounding:** never compare rounded results with `==`. A `TriangleApprox` has no function that tests whether a point is inside, because rounding can put a point near the border on the wrong side.
- **Order of results:** a function with three results lists them for `a`, `b`, and `c`. So `t.sides()[0]` is the side opposite `a`.
- **Negative area:** `area2()` is negative if the corners stand in clockwise order, but `area()` and `areaApprox()` are never negative.
- **Printing:** `cout << t` writes the coordinates of the three corners, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`I`:** a type for very large whole numbers, `InfIntMini` if you leave it out
- **`Q`:** the type of an exact fraction, `Rational<lll>` if you leave it out

**Symbols in the Last Column:**

- ***C*:** the greatest number in a fraction before it is reduced: at most 6.4 * 10^37, or about 5 * 10^56 in `circumradius2`

**`TriangleApprox`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="4a038a4e"><th rowspan="2">Construction</th><td><code>TriangleApprox t(a, b, c)</code></td><td>A triangle with the corners <code>a</code>, <code>b</code>, and <code>c</code><br>Without corners, all three are (0, 0)<br><span class="more">Use it for decimal coordinates, and for results that <code>Triangle2</code> does not have</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3905de86"><td><code>t.a</code><br><code>t.b</code><br><code>t.c</code><br><code class="more">dpoint</code></td><td>The corners, which you can read and change</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1fea5bf1" data-bound="O(1); O(1)"><th rowspan="5">Size and Shape</th><td><code>t.area2()</code><br><code class="more">long double</code></td><td>Twice the area<br>Negative if the corners stand in clockwise order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2814f828" data-bound="O(1); O(1)"><td><code>t.area()</code><br><code class="more">long double</code></td><td>The area</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="82fcda28" data-bound="O(1); O(1)"><td><code>t.sides()</code><br><code class="more">array&lt;long double, 3&gt;</code></td><td>The lengths of the sides opposite <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e9ae54db" data-bound="O(1); O(1)"><td><code>t.perimeter()</code><br><code class="more">long double</code></td><td>The sum of the three sides</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d77b51fe" data-bound="O(1); O(1)"><td><code>t.angles()</code><br><code class="more">array&lt;long double, 3&gt;</code></td><td>The angles at <code>a</code>, <code>b</code>, and <code>c</code> in radians</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4b9143f2" data-bound="O(1); O(1)"><th rowspan="4">Altitudes and Medians</th><td><code>t.altitudes()</code><br><code class="more">array&lt;long double, 3&gt;</code></td><td>The lengths of the altitudes from <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9cccf8e2" data-bound="O(1); O(1)"><td><code>t.altitudeFeet()</code><br><code class="more">array&lt;dpoint, 3&gt;</code></td><td>The feet of the altitudes from <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="017557f6" data-bound="O(1); O(1)"><td><code>t.medians()</code><br><code class="more">array&lt;long double, 3&gt;</code></td><td>The lengths of the medians from <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3686f773" data-bound="O(1); O(1)"><td><code>t.medianFeet()</code><br><code class="more">array&lt;dpoint, 3&gt;</code></td><td>The middles of the sides opposite <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="45cd61be" data-bound="O(1); O(1)"><th rowspan="6">Centres and Circles</th><td><code>t.centroid()</code><br><code class="more">dpoint</code></td><td>The centroid</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cbca6fca" data-bound="O(1); O(1)"><td><code>t.circumcircleApprox(out)</code><br><code class="more">bool</code></td><td>Writes the circumcircle to <code>out</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8a925259" data-bound="O(1); O(1)"><td><code>t.orthocenter(out)</code><br><code class="more">bool</code></td><td>Writes the orthocentre to <code>out</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3286d95a" data-bound="O(1); O(1)"><td><code>t.incircleApprox(out)</code><br><code class="more">bool</code></td><td>Writes the incircle to <code>out</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ac37b571" data-bound="O(1); O(1)"><td><code>t.excircle(i, out)</code><br><code class="more">bool</code></td><td>Writes the excircle that touches the side opposite the corner <code>i</code> to <code>out</code><br><code>i</code> is 0 for <code>a</code>, 1 for <code>b</code>, and 2 for <code>c</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="defe0a3e" data-bound="O(1); O(1)"><td><code>t.ninePointCircle(out)</code><br><code class="more">bool</code></td><td>Writes the nine-point circle to <code>out</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="edc35f92" data-bound="O(1); O(1)"><th rowspan="3">Points and Coordinates</th><td><code>t.barycentric(p, out)</code><br><code class="more">bool</code></td><td>Writes the weights of the point <code>p</code> for <code>a</code>, <code>b</code>, and <code>c</code> to <code>out</code>, with the sum 1<br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c750a93c" data-bound="O(1); O(1)"><td><code>t.fromBarycentric(w, out)</code><br><code class="more">bool</code></td><td>Writes the point with the weights <code>w</code> to <code>out</code><br>The sum of the weights does not have to be 1<br><code>false</code> if the sum of the weights is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a88d9004" data-bound="O(1); O(1)"><td><code>t.transform(f)</code><br><code class="more">TriangleApprox</code></td><td>The triangle after the map <code>f</code>, an <code>Affine2Approx</code> from <code>008-coordinate_transform.hpp</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

**Approximate Triangles and Exact Triangles:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="05d11ca1"><th rowspan="1">Approximate Triangles</th><td><code>heronAreaApprox(x, y, z, out)</code><br><code class="more">bool</code></td><td>Writes the area of a triangle whose sides have the lengths <code>x</code>, <code>y</code>, and <code>z</code> to <code>out</code><br><code>false</code> if no triangle has these sides</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f7a10fef"><th rowspan="4">Exact Triangles</th><td><code>Barycentric2 w</code></td><td>The weights that <code>e.barycentric</code> writes, all multiplied by the same number<br>Without values, it holds the weights of the corner <code>a</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="80ed007d"><td><code>w.w</code><br><code class="more">array&lt;lll, 3&gt;</code></td><td>The three weights as whole numbers, for <code>a</code>, <code>b</code>, and <code>c</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="141c8b7a"><td><code>w.d</code><br><code class="more">lll</code></td><td>The sum of the three weights, always greater than 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8d6c118b" data-bound="O(1); O(1)"><td><code>w.approx()</code><br><code class="more">array&lt;long double, 3&gt;</code></td><td>The three weights divided by their sum, rounded</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

**`Triangle2`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="a0bf6f5a" data-bound="O(1); O(1)"><th rowspan="2">Construction</th><td><code>Triangle2 e(a, b, c)</code></td><td>A triangle with the corners <code>a</code>, <code>b</code>, and <code>c</code><br>Without corners, all three are (0, 0)<br><span class="more">Use it for whole coordinates</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="528e966d"><td><code>e.a</code><br><code>e.b</code><br><code>e.c</code><br><code class="more">point</code></td><td>The corners, which you can read and change</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7d88026e" data-bound="O(1); O(1)"><th rowspan="4">Size and Shape</th><td><code>e.area2()</code><br><code class="more">lll</code></td><td>Twice the area, exact<br>Negative if the corners stand in clockwise order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ffa411b6" data-bound="O(1); O(1)"><td><code>e.orient()</code><br><code class="more">int</code></td><td>1 if the corners stand in counterclockwise order, and <code>-1</code> if in clockwise order<br>0 if they lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a61112aa" data-bound="O(1); O(1)"><td><code>e.areaApprox()</code><br><code class="more">long double</code></td><td>The area</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="daa3fc1e" data-bound="O(1); O(1)"><td><code>e.angleKind()</code><br><code class="more">int</code></td><td>0 if one angle is a right angle, and <code>-1</code> if one is greater than that<br>1 if all angles are smaller than a right angle</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f634cb11" data-bound="O(log(C)); O(1)"><th rowspan="4">Altitudes and Medians</th><td><code>e.altitudes2()</code><br><code class="more">array&lt;Q, 3&gt;</code></td><td>The squares of the lengths of the altitudes from <code>a</code>, <code>b</code>, and <code>c</code>, as fractions</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="90518fda" data-bound="O(log(C)); O(1)"><td><code>e.altitudeFeet()</code><br><code class="more">array&lt;RationalPoint2, 3&gt;</code></td><td>The feet of the altitudes from <code>a</code>, <code>b</code>, and <code>c</code><br>Each one is <code>{x, y, d}</code>, the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f9a9efa4" data-bound="O(log(C)); O(1)"><td><code>e.medians2()</code><br><code class="more">array&lt;Q, 3&gt;</code></td><td>The squares of the lengths of the medians from <code>a</code>, <code>b</code>, and <code>c</code>, as fractions</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f4b3bd4e" data-bound="O(log(C)); O(1)"><td><code>e.medianFeet()</code><br><code class="more">array&lt;RationalPoint2, 3&gt;</code></td><td>The middles of the sides opposite <code>a</code>, <code>b</code>, and <code>c</code><br>Each one is <code>{x, y, d}</code>, the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0d44401b" data-bound="O(log(C)); O(1)"><th rowspan="4">Centres and Circles</th><td><code>e.centroid()</code><br><code class="more">RationalPoint2</code></td><td>The centroid as <code>{x, y, d}</code>, the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3b58bd29" data-bound="O(log(C)); O(1)"><td><code>e.circumcenter()</code><br><code class="more">RationalPoint2</code></td><td>The centre of the circumcircle as <code>{x, y, d}</code>, the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cb043222" data-bound="O(log(C)); O(1)"><td><code>e.circumradius2()</code><br><code class="more">Rational&lt;I&gt;</code></td><td>The square of the radius of the circumcircle, as an exact fraction</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="18553282" data-bound="O(log(C)); O(1)"><td><code>e.orthocenter()</code><br><code class="more">RationalPoint2</code></td><td>The orthocentre as <code>{x, y, d}</code>, the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9d98610a" data-bound="O(1); O(1)"><th rowspan="3">Points and Coordinates</th><td><code>e.locate(p)</code><br><code class="more">int</code></td><td><code>-1</code> if the point <code>p</code> is inside, 0 if it is on the border, and 1 if it is outside</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bc6a06a7" data-bound="O(1); O(1)"><td><code>e.barycentric(p, out)</code><br><code class="more">bool</code></td><td>Writes the weights of the point <code>p</code> to <code>out</code>, a <code>Barycentric2</code><br><code>false</code> if the corners lie on one line</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ae318d3b" data-bound="O(1); O(1)"><td><code>e.approx()</code><br><code class="more">TriangleApprox</code></td><td>This triangle as a <code>TriangleApprox</code>, for decimal coordinates</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `009-triangle_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take corners of the type `PLite<T>`, which is part of the code that you copy. Choose `lll` for `Triangle2Lite` and `long double` for `TriangleApproxLite`. They do not check the corners. `heronAreaApprox` has no Lite form, because it is short.

```cpp
// Make a triangle with whole coordinates, and find twice its area.
Triangle2Lite<lll> e{{0, 0}, {4, 0}, {0, 3}};
e.area2();    // = 12
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `heronAreaApprox` and `Barycentric2` are short enough to copy as they are.

<table class="overview">
<tr><th></th><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><th rowspan="2">Approximate Triangles</th><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="215e464d"><td><code>TriangleApproxLite&lt;T&gt; t{a, b, c}</code></td><td>A circle is written to two variables, its centre and its radius<br>Has no <code>transform</code></td><td class=time>82</td></tr>
<tr data-seen="463ada0a"><th rowspan="1">Exact Triangles</th><td><code>Triangle2Lite&lt;T&gt; e{a, b, c}</code></td><td>A point is an array <code>{x, y, d}</code>, and a fraction is a pair that is not reduced<br><code>barycentric(p, w, d)</code> writes the weights and their sum to two variables<br>Has no <code>circumradius2</code> and no <code>approx</code></td><td class=time>74</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`009-triangle.hpp`](<../009-triangle.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `Rational`" means every step in the row of `Rational`. That row also links its file.
4. "In `rational_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace rational_detail {
    // Paste the pieces here, such as `W2`.
} // namespace rational_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="15">Shared Pieces</th><td><code>InfIntMini</code><br>in <a href="../../01-Core/10-infintmini.hpp"><code>01-Core/10-infintmini.hpp</code></a></td><td><ol><li><code>InfIntMini</code> <span class="more">5–251</span></li></ol></td></tr>
<tr><td><code>Rational</code><br>in <a href="../../01-Core/11-rational.hpp"><code>01-Core/11-rational.hpp</code></a></td><td><ol><li>In <code>rational_detail</code>: <code>W2</code> <span class="more">6</span>, <code>mulW</code> <span class="more">7–11</span>, <code>addW</code> <span class="more">12–13</span>, <code>subW</code> <span class="more">14–15</span>, <code>shlW</code> <span class="more">16–18</span>, <code>divW</code> <span class="more">20–30</span>, <code>narrowW</code> <span class="more">31–33</span>, <code>low128</code> <span class="more">34–36</span>, <code>bitLen</code> <span class="more">37–39</span>, <code>gcdM</code> <span class="more">40</span></li><li><code>Rational</code> <span class="more">44–294</span></li><li><code>hash</code> <span class="more">298–300</span></li></ol></td></tr>
<tr><td><code>cross</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span></li><li><code>cross</code> <span class="more">84–86, 106–108</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>geometry_detail::sign</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>sign</code> <span class="more">6</span></li></ol></td></tr>
<tr><td><code>norm2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span></li><li><code>norm2</code> <span class="more">110</span></li></ol></td></tr>
<tr><td><code>angleApprox</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>All of <code>norm2</code></li><li><code>normApprox</code> <span class="more">147–151</span></li><li><code>angleApprox</code> <span class="more">168–179</span></li></ol></td></tr>
<tr><td><code>dist2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>norm2</code></li><li><code>dist2</code> <span class="more">112–114</span></li></ol></td></tr>
<tr><td><code>orient</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>All of <code>geometry_detail::sign</code></li><li><code>orient</code> <span class="more">117–119</span></li></ol></td></tr>
<tr><td><code>perp</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>perp</code> <span class="more">89</span></li></ol></td></tr>
<tr><td><code>unitApprox</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>norm2</code></li><li><code>normApprox</code> <span class="more">147–151</span></li><li><code>unitApprox</code> <span class="more">158–160</span></li></ol></td></tr>
<tr><td><code>linearDistance2</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>Rational</code></li><li>All of <code>dpoint</code></li><li>All of <code>dist2</code></li><li>All of <code>orient</code></li><li><code>RationalPoint2</code> <span class="more">9–23</span>, <code>LinearKind</code> <span class="more">25</span>, <code>Linear2</code> <span class="more">29–37</span>, <code>IntersectionKind</code> <span class="more">39</span>, <code>LinearIntersection2</code> <span class="more">42–50</span></li><li>In <code>linear_detail</code>: <code>check</code> <span class="more">53–57</span>, <code>parameter</code> <span class="more">59–60</span></li><li><code>contains</code> <span class="more">71–75</span>, <code>intersect</code> <span class="more">102–129</span></li><li><code>linearDistance2</code> <span class="more">133–146</span></li></ol></td></tr>
<tr><td><code>circumcircleApprox</code><br>in <a href="../../03-Geometry/006-circle.hpp"><code>03-Geometry/006-circle.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>All of <code>norm2</code></li><li>All of <code>perp</code></li><li>In <code>circle_detail</code>: <code>valid</code> <span class="more">6</span>, <code>tolerance</code> <span class="more">7</span>, <code>length</code> <span class="more">8</span>, <code>angleMinusSin</code> <span class="more">10–13</span></li><li><code>CircleApprox</code> <span class="more">17–45</span></li><li><code>circumcircleApprox</code> <span class="more">137–142</span></li></ol></td></tr>
<tr><td><code>incircleApprox</code><br>in <a href="../../03-Geometry/006-circle.hpp"><code>03-Geometry/006-circle.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>In <code>circle_detail</code>: <code>valid</code> <span class="more">6</span>, <code>tolerance</code> <span class="more">7</span>, <code>length</code> <span class="more">8</span>, <code>angleMinusSin</code> <span class="more">10–13</span></li><li><code>CircleApprox</code> <span class="more">17–45</span></li><li><code>incircleApprox</code> <span class="more">143–149</span></li></ol></td></tr>
<tr><td><code>Affine2Approx</code><br>in <a href="../../03-Geometry/008-coordinate_transform.hpp"><code>03-Geometry/008-coordinate_transform.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>All of <code>geometry_detail::sign</code></li><li>All of <code>unitApprox</code></li><li><code>Affine2Approx</code> <span class="more">11–82</span></li></ol></td></tr>
<tr><th rowspan="2">Approximate Triangles</th><td><code>TriangleApprox</code></td><td><ol><li>All of <code>angleApprox</code></li><li>All of <code>circumcircleApprox</code></li><li>All of <code>incircleApprox</code></li><li>All of <code>Affine2Approx</code></li><li><code>TriangleApprox</code> <span class="more">15–106</span></li></ol></td></tr>
<tr><td><code>heronAreaApprox</code></td><td><ol><li><code>heronAreaApprox</code> <span class="more">110–123</span></li></ol></td></tr>
<tr><th rowspan="2">Exact Triangles</th><td><code>Barycentric2</code></td><td><ol><li><code>Barycentric2</code> <span class="more">129–140</span></li></ol></td></tr>
<tr><td><code>Triangle2</code></td><td><ol><li>All of <code>InfIntMini</code></li><li>All of <code>angleApprox</code></li><li>All of <code>linearDistance2</code></li><li>All of <code>circumcircleApprox</code></li><li>All of <code>incircleApprox</code></li><li>All of <code>Affine2Approx</code></li><li><code>TriangleApprox</code> <span class="more">15–106</span>, <code>Barycentric2</code> <span class="more">129–140</span></li><li><code>Triangle2</code> <span class="more">144–228</span></li></ol></td></tr>
<tr><th rowspan="3">Lite File</th><td><code>TriangleApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li><li><code>TriangleApproxLite</code> <span class="more">21–103</span></li></ol></td></tr>
<tr><td><code>Triangle2Lite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li><li><code>Triangle2Lite</code> <span class="more">107–168</span></li></ol></td></tr>
<tr><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package GE23. Its prerequisites C01, C05 and C06 and GE02 are verified; GE01 is in progress, and the row 01 and 02 operations this header calls are verified there. Every implemented operation of the row has a test with an independent oracle.

- The row covers planar single-triangle measurements, coordinates, orientation and point location, vertex angles, affine images, the angle kind and the named centers and circles below, exact for the circumcenter, squared circumradius and orthocenter of an integral triangle.
- It has no approximate `locate`, since a boundary is not decidable from rounded coordinates ([00-notes.md](00-notes.md#ge23-re-audit-2026-11-15)).
- Arbitrary catalogs of named triangle centers are not implied. Triangle and polygon clipping, triangulation, geometric medians and the Fermat point, 3D line-triangle intersection, spherical triangles and certified predicates belong to their own inventory rows.

### Numeric Policy

- Exact APIs (`Triangle2`, `Barycentric2`) use integral `point` coordinates in [-10^9, 10^9]; determinants widen to `lll` before multiplication. Public fields must keep that domain.
- Integral differences have magnitude at most 2 * 10^9, so every determinant and dot product is at most 8 * 10^18 and fits `lll`.
- Approximate APIs (`TriangleApprox`, `heronAreaApprox`) follow the `CircleApprox` policy of [00-notes.md](00-notes.md#rows-0508-ge02).
- A failed bool query leaves its output unchanged, even when the output aliases a vertex.

### Costs

- Every operation takes O(1) time and storage, except two kinds.
  - The rational results of `Triangle2` (`centroid`, `circumcenter`, `orthocenter`, `altitudes2`, `altitudeFeet`, `medians2`, `medianFeet`) normalize by gcd in O(log(C)) word operations, C <= 6.4 * 10^37 (the `altitudes2` numerators; 1.5 * 10^29 for the points).
  - `circumradius2`, and `altitudes2` and `medians2` with a big-integer `Q`, compute with a fixed number of big integers of O(1) words, which allocate, and reduce the fraction by gcd in O(log(C)) word operations too, where C reaches about 5 * 10^56 in `circumradius2`. No other operation allocates.
- With no size threshold, competing algorithm or ISA path, the header has nothing to benchmark.

### Violated Preconditions

- The coordinates of `Triangle2` and of its query points, finite vertices, weights and sides, the index of `excircle`, distinct vertices for angles and altitudes, and a nonzero area for the exact centers and `angleKind` are asserted.
- Overflow, or a nonzero divisor erased by rounding, is a precondition violation, not a no-answer result.

### TriangleApprox

- **Input:** Finite `dpoint` vertices, checked by the constructor; the public vertices keep that domain. A thin triangle can have side lengths that round to an exact equality even though its determinant is nonzero. A side-only query cannot recover that lost information.
- **Methods:**
  - `area2()`, `area()`, `sides()`, `perimeter()`, `centroid()`: the signed twice-area, CCW positive; its absolute half; the side lengths opposite `(a, b, c)` in that order; their sum; the vertex average. All five are defined for collinear and collapsed triangles.
  - `angles()`: the vertex angles at `(a, b, c)` in [0, pi], each `angleApprox` (`001-point.hpp`, `atan2(|cross|, dot)`) of the two edges leaving that vertex, so no angle loses accuracy near 0 or pi as an `acos` would. The three vertices must be distinct (asserted by `angleApprox`); collinear distinct vertices give 0, 0 and pi. The sum is pi only up to rounding.
  - `altitudes()`: the distance from each vertex `(a, b, c)` to the line through the other two, `|cross(e, p - u)| / hypot(e)` for the vertex `p`, the next vertex `u` and the side `e` from `u` to the third vertex; it is 0 for collinear vertices. It asserts a positive finite side length, so the vertices must be distinct, and a finite `cross`.
  - `altitudeFeet()`: the matching feet, `u + d * dot(p - u, d)` with the unit direction `d = e / hypot(e)`, under the same assertions with a finite `dot`; overflow of a vertex difference or of the result is a precondition violation.
  - `medians()`: the distance from each vertex to the midpoint of its opposite side, half the `hypot` length of the sum of the two edges leaving it, so no side length cancels as in Apollonius' formula. Defined for every triangle, repeated vertices included.
  - `medianFeet()`: those midpoints, `(b + c) / 2` and its rotations, rounded once; defined for every triangle too.
  - `circumcircleApprox(out)`, `incircleApprox(out)`: member wrappers that return exactly `circumcircleApprox(a, b, c, out)` and `incircleApprox(a, b, c, out)` of `006-circle.hpp`, false with `out` unchanged included (user decision 2026-11-14, `00-Guidelines/23-Sweep Ledgers/omissions.md`). `orthocenter` and `ninePointCircle` go through the first.
  - `orthocenter(out)`: built from the GE02 circumcenter (`circumcircleApprox`). Returns false on a computed-degenerate triangle. Right, acute and obtuse triangles are supported; the orthocenter of a right triangle is its right-angle vertex.
  - `excircle(opposite, out)`: `opposite` is the vertex index 0, 1 or 2 (asserted). `out.c` is the excenter and `out.r` the exradius. Returns false when the twice-area computed from the opposite vertex, `cross(u, v)`, is zero. Its accuracy and its preconditions stand under Why It Works.
  - `ninePointCircle(out)`: center halfway between the circumcenter and orthocenter, radius `R / 2`. Returns false on a computed-degenerate triangle.
  - `barycentric(p, out)`: normalized signed-area coordinates of a finite `p`. Returns false when the computed area is zero.
  - `fromBarycentric(w, out)`: finite homogeneous weights, possibly negative, normalized by their computed sum. Returns false when the sum is zero (a point at infinity). A degenerate triangle still reconstructs a point.
  - `transform(f)`: the triangle whose vertices are `f.applyPoint` of `(a, b, c)`, for an `Affine2Approx` from `008-coordinate_transform.hpp`; the vertex order is kept, so a reflection flips the sign of `area2`.
- **Why It Works:**
  - The barycentrics use the signed-area identities of `Triangle2`, and the affine reconstruction translates to the first vertex before applying the other two weights. GE02's `circumcircleApprox` solves the equal-distance equations.
  - The orthocenter identity `H = A + B + C - 2 * O` satisfies each altitude equation; the code translates by `A` to avoid cancellation from a common offset. The nine-point center is `(O + H) / 2` with radius `R / 2`.
  - An altitude foot `F = u + e * t` with `t = dot(p - u, e) / |e|^2` lies on the line through `u` and `u + e`, and `dot(p - F, e) = dot(p - u, e) - t * |e|^2 = 0`, so it is the orthogonal projection; the altitude is `|cross(e, p - u)| / |e|`.
  - The altitudes and feet divide by `hypot(e)`, which is accurate to an ulp for every finite `e`, instead of `norm2(e)`, so the rounding error stays that of the vertex differences, one `cross` or `dot` and a division, relative O(eps * L^2 / |area2|) for the altitude like `area2` itself.
  - Neither forms a squared length, so a side whose square is subnormal or overflows keeps its accuracy (user decision 2026-11-27, against row 02's `signedLineDistanceApprox` and `projectLineApprox`, which divide by `norm2(e)`; follow-up on GE01).
  - The median from `p` ends at `(u + v) / 2`, so its vector is half the sum of the two edges leaving `p`.
  - Excircle opposite `o`: let `u` and `v` be the edges to the other two vertices, `x = |v|`, `y = |u|`, `z = |v - u|`, `s = cross(u, v)` and `w = dot(u, v)`.
  - Its center is `o + (u * x + v * y) / (x + y - z)` with radius `|s| / (x + y - z)` (weights `(-z, x, y)`). Since `(x + y)^2 - z^2 = 2 * (x * y + w)`, the gap is `x + y - z = 2 * g / (x + y + z)` with `g = x * y + w`.
  - Its branches: when `w >= 0`, `g` is a sum of nonnegative terms. When `w < 0`, `x * y + w = s^2 / (x * y - w)`, from `x^2 * y^2 = w^2 + s^2`. That form is evaluated as `s / (x * y - w) * s`, so neither branch cancels and no intermediate exceeds the size of `area2`. The code multiplies by `k = (x + y + z) / (2 * g)` instead of dividing by the gap.
  - A direct `min(x, y) - (z - max(x, y))` would lose about `log2(L^2 / gap)` bits. The tests hold this form within 8 eps relative of `(sqrt(1 + h^2) + 1) / h` from `h = 1e-1` down to `1e-2000` (Feature-to-Test Map).
  - Its accuracy: no step cancels beyond `cross` and `dot` themselves. When these are exact (for example integer coordinates with differences below 2^31, possibly scaled by a power of two), the exradius is accurate to a few ulp, even for thin triangles with huge answers.
  - Otherwise rounding in `cross` gives a relative error of O(eps * L^2 / |area2|), where `L` is the longest side, which is the problem's own conditioning. The center has absolute error O(eps * (|o| + r * L^2 / |area2|)).
  - Its first precondition: `g = x * y + w` (about `area2^2 / L^2` for an obtuse angle at `o`) must be a normal number, asserted (user decision 2026-11-16: a subnormal `g` has lost precision and would give a finite but inaccurate result), which fails only when `|area2|` is below about `1.8e-2466 * L` or the sides are near `1e2466`.
  - Its second precondition: `k` must be finite, which fails only when `|area2|` is below about `1e-2466 * L^1.5`, caught by the `CircleApprox` constructor assertion.
  - Its pinned rounding (user decision 2026-11-15): when the angle at the opposite vertex is exactly right (`dot(u, v) == 0`), the gap takes the `x * y + w` branch, so the result is bit-reproducible there.

### heronAreaApprox

- **Input:** Finite nonnegative sides in any order. The four Kahan factors must be finite, and a positive result must be representable; the quartic product itself need not fit the floating range.
- **Result:** True with the area in `out`. Triangle-inequality equality, including collapsed and zero-side cases, returns true with area zero. Heron improves the evaluation of the supplied lengths but does not certify the original coordinates.
- **No Answer:** An impossible triangle returns false with `out` unchanged.
- **Algorithm:**
  - It sorts `a >= b >= c`, then tests `c - (a - b)`: negative is impossible and zero is degenerate. Otherwise it evaluates Kahan's grouping, `16 * area^2 = (a + (b + c)) * (c - (a - b)) * (c + (a - b)) * (a + (b - c))`.
  - `frexp` splits each factor into a mantissa in [1/2, 1) and an exponent. The four mantissas multiply to a value in [1/16, 1), and the exponents add in an `int`. An odd exponent is made even before the square root, and `scalbn` applies the remaining power of two and the division by four.
- **Why It Works:** This avoids an overflowing or underflowing quartic product, and it never normalizes by the largest side, which could erase a tiny third side. The Kahan parentheses require ordinary floating semantics with no unsafe reassociation flags.

### Barycentric2

- **Input:** Written by `Triangle2::barycentric`; the default `{1, 0, 0} / 1` is vertex `a`.
- **Result:** Exact homogeneous weights relative to `(a, b, c)`. They are not gcd-normalized. Negative weights denote points outside the triangle.
- **Fields:**
  - `w`: the three weights.
  - `d`: the denominator, `d > 0` and `sum(w) == d`.
- **Methods:**
  - `approx()`: `w[i] / d` in `long double`; it promises no exact downstream predicate.

### Triangle2

- **Input:** Integral coordinates in [-10^9, 10^9], asserted for the constructor and for the queries `barycentric` and `locate`. Repeated and collinear vertices are allowed.
- **Methods:**
  - `area2()`, `areaApprox()`, `orient()`: the exact signed twice-area in `lll`, CCW positive; its absolute half, converted to `long double`; its sign, `1` counterclockwise, `0` degenerate, `-1` clockwise.
  - `angleKind()`: `1` for an acute, `0` for a right and `-1` for an obtuse triangle. It is the sign of the smallest of the three vertex dot products, each at most 8 * 10^18 in magnitude. Zero area is a precondition violation (asserted), since a degenerate triangle has no angles.
  - `altitudes2<Q>()`: the exact squared distance from each vertex `(a, b, c)` to the line through the other two, `area2^2 / |side|^2`, as `Q`, defaulting to `Rational<lll>` like `linearDistance2` (`002-line_segment.hpp`), which computes it on the vertex as a one-point segment. Numerators stay below 6.4 * 10^37, inside `lll`; collinear vertices give 0. It asserts distinct vertices.
  - `Q` is `Rational<lll>` or a big-integer `Rational`; `Rational<lng>`, which would truncate, is rejected at compile time (also in `medians2`).
  - `altitudeFeet()`: the exact gcd-normalized foot `u + e * dot(p - u, e) / |e|^2` of each vertex `p` on the line through the other two `u` and `v`, `e = v - u`, with numerators below 2.4 * 10^28 and denominator `|e|^2 <= 8 * 10^18`; a vertex on that line is its own foot. It asserts distinct vertices.
  - `medians2<Q>()`: the exact squared median `|(b - a) + (c - a)|^2 / 4` from each vertex, with numerators at most 3.2 * 10^19; defined for every triangle, repeated vertices included.
  - `medianFeet()`: the exact side midpoints `(b + c) / 2` and their rotations, defined for every triangle too.
  - `centroid()`: the exact `RationalPoint2` vertex average, also defined for degenerate triangles; numerators are at most 3 * 10^9. This differs from an area-centroid query on a zero-area polygon.
  - `circumcenter()`: the exact circumcenter as a gcd-normalized `RationalPoint2`, `a + (|v|^2 * perp(u) - |u|^2 * perp(v)) / (2 * cross(u, v))` with `u = b - a`, `v = c - a` (the formula of row 14's `EnclosingCircle::center`). Every numerator stays below 5 * 10^28 and the denominator below 1.6 * 10^19, inside `lll`.
  - `circumradius2<I>()`: the exact squared circumradius `|ab|^2 * |ac|^2 * |bc|^2 / (4 * area2^2)` as a `Rational<I>`, `I` a big integer type defaulting to `InfIntMini` (`03-cpp.md`, Core Type Parameters); `Rational<InfInt>` is the full alternative. The numerator reaches about 5 * 10^56, beyond `lll`.
  - A float conversion of `circumradius2` needs `InfInt`, since `Rational<InfIntMini>::toLongDouble` does not compile (follow-up on C06).
  - `orthocenter()`: the exact orthocenter `a + b + c - 2 * circumcenter()` over the circumcenter's denominator; numerators stay below 1.5 * 10^29.
  - `circumcenter`, `circumradius2` and `orthocenter` assert a nonzero area, like `angleKind`.
  - `locate(p)`: classifies an integral `p` against the closed triangle: `-1` interior, `0` boundary (edges and vertices), `1` outside. A degenerate triangle has no interior: `0` on any of its three edges as segments, else `1`.
  - `barycentric(p, out)`: false on zero area. Otherwise the signed homogeneous `Barycentric2`; when `area2` is negative it flips all signs so that `d` is positive.
  - `approx()`: the triangle as a `TriangleApprox`.
- **Why It Works:**
  - The barycentric numerators are the three oriented subtriangle areas. Their sum equals the full determinant, and their coordinate-weighted sum equals the full determinant times the query point.
  - The exact circumcenter solves `2 * dot(u, x) = |u|^2`, `2 * dot(v, x) = |v|^2` for `x = O - a` by Cramer's rule, whose determinant is `4 * cross(u, v)`; the squared radius is the law of sines `R = |bc| / (2 sin A)` with `sin A = |cross(u, v)| / (|u| |v|)`.
  - `locate` multiplies each edge orientation `orient(a, b, p)`, `orient(b, c, p)`, `orient(c, a, p)` by the triangle's own sign `o`. For `o != 0` the closed triangle is the intersection of the three closed halfplanes left of its edges after that normalization, so a negative product means outside, all positive means interior, and otherwise `p` lies on an edge line inside the other two halfplanes, which is that edge.
  - For `o == 0` the closed point set of `locate` is the convex hull of collinear points, which the union of any two of its three edges covers (the middle point splits it, or one edge spans it).
  - `angleKind` uses the fact that the angle at a vertex is acute, right or obtuse exactly when the dot product of its two edge vectors is positive, zero or negative. At most one angle is non-acute, so the smallest dot product decides the triangle.

### Lite Forms

`009-triangle_lite.hpp` (`03-cpp.md`, Lite Forms) holds two forms over the folder's `PLite<T>` ([00-notes.md](00-notes.md#lite-forms)). Each hook records the vertices as the header's.

- `TriangleApproxLite<T>`: `TriangleApprox` for a floating `T`; grab prints 86 lines with `PLite`.
  - It has every method but `transform`, with the helper `len` (`hypot`). A circle comes out as a center `o` and a radius `r`, both unchanged on `false`.
  - It performs the header's floating operations in the same order (the circumcircle and incircle as `006-circle.hpp` does, the angles as `angleApprox`), so for `T = long double` every result equals the header's bit for bit, and outputs that alias a vertex behave as the header's.
  - It keeps the assertion `0 <= opposite < 3` of `excircle`, which bounds an array index, and drops the others (finite vertices and weights, distinct vertices, a normal excircle gap), none of which guards memory.
  - Left out: `transform`, which needs `Affine2Approx` of row 08 and is its `applyPoint` on each vertex.
- `Triangle2Lite<T>`: `Triangle2` for an integral `T` that holds products of three coordinates, and for `altitudes2` the square of `area2()`, a product of four (`lll` for `|coordinate| <= 10^9`, as in the header: `area2()^2 <= 6.4 * 10^37`); grab prints 76 lines with `PLite`.
  - It has every method but `circumradius2` and `approx`, with the helper `frac`. A rational point is the array `{x, y, d}` reduced with `d > 0`, the fields `RationalPoint2` holds.
  - A squared length is the unreduced pair `{numerator, denominator}` (`area2^2` over the squared side, the squared doubled median over `4`), equal as a fraction to the header's `Rational<lll>`.
  - `barycentric` writes the weights `w` and the denominator `d > 0` of `Barycentric2`, both unchanged on `false`. Every result equals the header's on the header's domain.
  - It drops the assertions of a nonzero area, distinct vertices and the coordinate bound, none of which guards memory.
  - Left out: `circumradius2`, whose numerator reaches about 5 * 10^56 at the coordinate bound and needs a big integer type the Lite file cannot include (the circumcenter gives the center exactly), and `approx`, a conversion of the three vertices.

### Printing

`03-cpp.md`, Printing.

- `Barycentric2`: `<<` writes `w[0] w[1] w[2] d` apart by single spaces, its `lll` through the `<<` of `01-template.hpp`; the hook `debugView` records `w` and `d`.
- `TriangleApprox`, `Triangle2`: `<<` writes the vertices `a b c`, each as its two coordinates, apart by single spaces; the hook `debugView` records `a`, `b` and `c` one line each.

### Legacy Mapping

Removed by the prune of 2026-10-13. The circle queries returned on 2026-11-15 as the members `t.circumcircleApprox(out)` and `t.incircleApprox(out)` (user decision 2026-11-14); the legacy names stay removed.

| Removed | Replacement |
|---|---|
| `t.circumcircle(out)`, `t.incircle(out)` | `circumcircleApprox(t.a, t.b, t.c, out)`, `incircleApprox(t.a, t.b, t.c, out)` |
| `t.circumcenter(p)`, `t.circumradius(r)` | `.c`, `.r` of `circumcircleApprox(t.a, t.b, t.c, out)` |
| `t.incenter(p)`, `t.inradius(r)` | `.c`, `.r` of `incircleApprox(t.a, t.b, t.c, out)` |

## Feature-to-Test Map

`96-Local Testing/03-Geometry/009-triangle_tester.py` runs quick, full and stress modes with its C++ feature suite and the shared contest runner; the Python side uses only the standard library. Failures print the seed, the reproducing input and operation, and the expected and actual values; the runner adds command, configuration and crash or timeout details.

| Operation | Test | Oracle |
|---|---|---|
| `Triangle2` `area2`, `areaApprox` | Bounded exhaustive grids; both orientations, repeated and collinear vertices, coordinate-bound corners | Python bigint expanded shoelace determinants |
| `Triangle2::centroid` | The same corpus, including degenerate triangles | Rational identities and independently normalized Python `Fraction` answers |
| `Triangle2::angleKind` | The exhaustive grid and the fixtures; right, acute and obtuse examples at the coordinate bound; degenerate-input assertion probe | Law of cosines on sorted squared sides (C++ `lll` over the exhaustive grid, Python bigints over the fixtures) |
| `Triangle2::barycentric`, `Barycentric2` `w`, `d`, `approx` | Positive denominator, exact partition of unity; outside and vertex points; unchanged output on degeneracy | Independent subdeterminants and weighted reconstruction |
| `Triangle2::approx`, `TriangleApprox` `area2`, `area`, `sides`, `perimeter`, `centroid` | The binary integer corpus, the 3-4-5 values, opposite-vertex side order, orientation, scaling | Exact agreement and the independent mean |
| `TriangleApprox` `barycentric`, `fromBarycentric` | The grid and fixture corpus, vertex Kronecker weights, random round trips and affine invariance, signed and negated weights, zero sums, degenerate reconstruction and output aliasing | Exact rational weights |
| `circumcircleApprox`, `incircleApprox` on triangles (through the members) | All six vertex permutations, similarities and scaled triangles; thin triangles (circumcircle only); unchanged output on degeneracy; output center passed as a vertex | Known right-triangle values; equal vertex distances and `4 * area * R = a * b * c`; interior orientation, equal side-line distances and `r * perimeter = 2 * area` |
| `TriangleApprox::angles` | Corner, right, thin, collinear and random triangles up to the 10^9 bound; collinear `{0, pi, 0}` with pi at the middle vertex; sum pi within 16 eps; bit-identical permutation equivariance; thin triangles `h` from `1e-3` to `1e-4000`; scaling, similarity and exact-map invariance | Python Decimal law of cosines on exact squared sides within 8 eps relative; exactly pi / 2 at the vertex opposite a Pythagorean side, matching `angleKind() == 0`; exact acute/obtuse classification; laws of cosines and sines on random constructions; an 80-digit arctangent for the thin triangles |
| `TriangleApprox::transform` | Identity, translation, self-assigned scaling, degenerate triangles; nine map kinds per random construction; `t.transform(g).transform(f)` against `t.transform(f * g)`, bit-identical on exact maps | Bit-identical to per-vertex `applyPoint` and close to an independent reverse-order matrix evaluation; `area2` scaled by the determinant (exactly flipped by reflections on integer triangles) |
| `TriangleApprox::circumcircleApprox`, `incircleApprox` (members) | Every triangle case of the free functions runs through the members, false with `out` unchanged on every degenerate triangle included; a `-0` vertex coordinate whose circumcenter keeps `+0` | The free function, bit for bit |
| `Triangle2::orient` | The exhaustive grid and every exact fixture; signs at the coordinate bound, flipped for odd vertex orders across all six permutations | Sign of an independently expanded determinant; Python bigint signs |
| `Triangle2::locate` | The exhaustive grid, every exact fixture and bound-scale fixtures with points placed exactly on edges (vertex plus k primitive steps, k from -2 to g + 2) and nudged by one each way, random and vertex queries, collinear and repeated vertices; equal answers for all six vertex orders | The signs of exact barycentric weights, and for zero area a collinear-plus-bounding-box test on each edge, in C++ and in Python |
| `Triangle2::circumcenter` | Hypotenuse midpoint on right triangles, six-permutation invariance; coordinate-bound corners and thin triangles at 10^9 (values near 10^28) | Python `Fraction` Cramer solution of the perpendicular-bisector equations, compared exactly; equal exact squared distances to the vertices in `InfIntMini`, positive normalized denominator |
| `Triangle2::circumradius2` | The same cases, for `InfIntMini` (default) and `InfInt` | Python `Fraction` squared distance from the independent circumcenter, compared exactly as numerator and denominator; cross-multiplied against the exact circumcenter's squared distance in C++ |
| `Triangle2::orthocenter` | Right-angle vertex on right triangles; six-permutation invariance; agreement with `TriangleApprox::orthocenter` within tolerance when the smallest angle exceeds about 7 degrees | Python `Fraction` intersection of two altitudes, compared exactly; exact perpendicularity to all three sides |
| `Triangle2::altitudes2`, `altitudeFeet` | The exhaustive grid (collinear triangles included), every exact fixture and the bound-scale center fixtures; `Rational<InfInt>` equal to the `lll` default; repeated-vertex assertion probes | In `InfIntMini`: each foot on its side line and perpendicular to it, normalized; `altitudes2 * \|side\|^2 == area2^2` and `altitudes2` equal to the squared vertex-to-foot distance |
| `Triangle2::medians2`, `medianFeet` | Same corpus; `Rational<InfInt>` equal to the `lll` default | Apollonius `4 m^2 == 2 b^2 + 2 c^2 - a^2` in `InfIntMini`; feet equal to the side midpoints, normalized |
| `TriangleApprox` `altitudes`, `altitudeFeet`, `medians`, `medianFeet` | The same corpus, repeated vertices included for the medians; random constructions; the 3-4-5 values at scales `1e-100` to `1e100`; regressions within 8 eps on a side `(3, 4) * 1e-2474` whose square is subnormal and on a leg `4e2470` whose square overflows; repeated-vertex and overflow assertion probes | The exact `Triangle2` values; the foot against the projection formula and perpendicular to its side, `altitude * side == 2 * area`, the median against the vertex-to-midpoint length and Apollonius on the side lengths, the bit-identical midpoint and the centroid two thirds along each median |
| `TriangleApprox::orthocenter` | Right-triangle vertex and conditioned thin-isosceles triangles | Altitude perpendicularity, Euler-line identity and the thin-isosceles formulas |
| `TriangleApprox::excircle` | Bit-exact regression of the pinned right-angle branch; thin obtuse triangles for `h` from `1e-1` to `1e-2000`; halfplane placement; the three 3-4-5 answers | Python Decimal reference from the direct gap at 200 digits or more: exradius within 64 eps relative, excenter within the conditioning bound above; the closed form `(sqrt(1 + h^2) + 1) / h` within 8 eps; product identity `r_a * r_b * r_c = r * s^2` and sum identity `r_a + r_b + r_c = 4 * R + r` within 512 eps relative; equal distances to all three side lines |
| `TriangleApprox::ninePointCircle` | Random constructions | Side midpoints, altitude feet and vertex-orthocenter midpoints on the circle; center and radius identities |
| `heronAreaApprox` | Side permutations, impossible, degenerate and zero sides, exactly degenerate dyadic sides, nearly degenerate sides, huge and tiny scales, mixed exponents; direct subnormal regressions | Exact `Fraction` classification and Heron factors with a Decimal square root |
| `<<`, `debugView` of `Barycentric2`, `TriangleApprox`, `Triangle2` | `printing` group: the default and a general value of each, a `Barycentric2` weight beyond 64 bits through `<<` and the hook (`static_assert` that all three are writable) | Literal expected text through `printOf` and `viewOf` |
| Lite forms `TriangleApproxLite` and `Triangle2Lite` (every member each holds) | `Suite<LiteExact, LiteApprox>` runs every group of the header's suite (basic, exhaustive grid, Python fixtures, random constructions) through adapters that run the form on each call, a vertex-aliased output into the form's own vertex | The header's oracles and bitwise (floating) or exact equality with the header on every call |
| Lite hooks, `PLite`, Lite assertions | `printing`: each form's hook, default and general triangle; `liteHead`: each `PLite` member on `lng`; probes `lite-excircle-index`, `lite-excircle-negative-index` | The header's hook text, hand-computed literals and the expected assertion failure |
| State and preconditions | Defaults, copy and move, public-field mutation, vertex-output aliasing, every bool no-answer preserving output; 34 checked-build assertion probes for coordinate bounds (vertices and the `locate` query), an overflowing or subnormal excircle gap, degenerate `angleKind`, `circumcenter`, `circumradius2` and `orthocenter`, a repeated vertex in `angles`, `altitudes`, `altitudeFeet` and the exact `altitudes2` and `altitudeFeet`, an overflowing `cross` in `altitudes` and side in `altitudeFeet`, an overflowing `transform`, nonfinite points and weights, bad excircle indices, an unrepresentable exradius past a normal gap (`k` overflows, caught by the `CircleApprox` constructor), invalid sides, Heron factor overflow and unrepresentable areas | Unchanged values; expected assertion failure |

Approximate constructions without a tighter oracle use a scaled absolute or relative residual of 4e-13, with conditioned equations for very thin, small or large triangles. Heron uses a purely relative 8e-16 against Decimal references of up to 11,000 digits. These are test tolerances, not certified error bounds. Exact answers are compared as integers or rationals before any conversion.

The cases of each mode:

- **Quick:** 6,561 grid cases, 109 exact, 79 Heron, about 26 excircle, 34 angle, 203 orient/locate and 27 center fixtures, 100 random constructions; optimized and checked builds.
- **Full:** 18,225 grid cases, 2,009 exact, 369 Heron, 406 excircle, 380 angle, 4,635 orient/locate and 367 center fixtures, 2,000 random constructions; optimized, checked and ASan/UBSan builds.
- **Stress:** 390,625 grid cases, 12,009 exact, 1,869 Heron, 2,406 excircle, 2,217 angle, 26,539 orient/locate and 2,161 center fixtures, 12,000 random constructions.

## Commands and Results

2026-12-23 (SUP35, last part), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The runs were stages of the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results). The counts, the extraction and the library-wide stages are those of the final checks of 2026-12-21.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 4,478,513 checks, 3 configurations, 36 assertion probes; 18,225 exact grid cases, 2,009 Python big-integer and `Fraction` cases with the Decimal oracles, 2,000 random constructions, the Lite forms on the same cases; peak 1641 MB |
| full, GCC 14.4.1 | PASS, the same; peak 1609 MB |
| stress | PASS, 59,535,822 checks, 390,625 exact grid cases; peak 980 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS: 47 operations in 39 extractions on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (210 headers, 274 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/009-triangle_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/009-triangle_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-23, header blob `70d2d4fe246d`; `05-testing.md`, Coverage), the stage `009-triangle coverage` of the run above:

Coverage run (2026-12-23, lite blob `d16901257125`), the same stage, for `009-triangle_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/009-triangle_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 127 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 106 lines, 3 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/009-triangle_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 38 branches, 14 with an outcome never taken; Lite: 23 branches, 1 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 42, 48, 49, 96, 71, 78, 160, 195, 200, 169, 174, 111, 119 and 123, and in the Lite form 75.
- Lite form: lines 7, 12 and 13 (`PLite`'s fields, `==` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `5bd1eb0a5871`, base blob `70d2d4fe246d`): identical against bd2cea294ab8, 3 builds, 1539 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `048ce5471123`, base blob `d16901257125`): identical against bd2cea294ab8, 3 builds, 1539 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

Read on 2026-09-27, with the completeness sweep added on 2026-10-07; the 2026-11-15 re-audit sources (CGAL `circumcenter`, `squared_radius`, `side_of_bounded_circle` and `Triangle_2`; hitonanode `triangle.hpp`; suisen `geometry.hpp`) are in [00-sources.md](00-sources.md) under "Fetched 2026-11-15 (GE23 Re-audit)". The implementation follows geometric and arithmetic identities; no external code was copied. Completeness-sweep candidates not adopted are in [00-notes.md](00-notes.md#ge23-2026-10-07) and [00-notes.md](00-notes.md#ge23-re-audit-2026-11-15).

| Source | Use |
|---|---|
| [William Kahan, *Miscalculating Area and Angles of a Needle-like Triangle*](https://people.eecs.berkeley.edu/~wkahan/Triangle.pdf), revision of September 4, 2014, sections 1–4 (printed pages 2–4) | Naive Heron cancellation, decreasing-side ordering, the triangle-inequality test and the parenthesized four-factor formula. Its error analysis excludes overflow and underflow; the exponent-separated product is this implementation's own extension. |
| MathWorld [Barycentric Coordinates](https://mathworld.wolfram.com/BarycentricCoordinates.html), [Triangle Centroid](https://mathworld.wolfram.com/TriangleCentroid.html), [Orthocenter](https://mathworld.wolfram.com/Orthocenter.html), [Incenter](https://mathworld.wolfram.com/Incenter.html) eq. (2), [Inradius](https://mathworld.wolfram.com/Inradius.html) eqs. (2)–(7), [Exradius](https://mathworld.wolfram.com/Exradius.html) eqs. (1)–(6), [Nine-Point Center](https://mathworld.wolfram.com/Nine-PointCenter.html) and [Nine-Point Circle](https://mathworld.wolfram.com/Nine-PointCircle.html) eq. (3) | The identities of the centers and circles; for the exradius area / semiperimeter gap, product and sum identities. |
| CGAL Kernel `angle` (see [00-sources.md](00-sources.md)) | Acute, right and obtuse classification by the sign of a dot product. |
| Preserved `OLD/Team Notebook/main.tex`, lines 232–234 | The elementary Heron formula; `heronAreaApprox` covers it. No other legacy triangle code needs migration, and the archive bytes are unchanged. |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 海伦公式, 海龙公式, 三角形面积, 重心坐标, 三角形重心, 垂心, 旁切圆, 九点圆, 三角形的高, 三角形中线, 中线长.

## History

- 2026-09-27: original GE23, full suite (seed 20260927, 560,820 checks, 16 probes) passed on g++ 16.
- 2026-10-07: re-audit, added `angleKind`; 4 findings fixed (excircle gap cancellation, Heron oracle misclassifying dyadic degenerate sides, `; }` closings, excircle contract conditioning); full suite passed on g++ and g++-14.
- 2026-10-13: prune, removed `TriangleApprox` circumcircle, incircle, circumcenter, incenter, circumradius and inradius (cases moved to `circumcircleApprox` and `incircleApprox`); full suite passed on g++ and g++-14.
- 2026-10-30: SUP18 arm64 portability (user decision 2026-10-30, fixed in SUP18): excircle references printed to 40 digits instead of 30, which binary128 `long double` needs; x86-64 output unchanged; quick passed on x86-64 and on aarch64 under qemu-user, full passed on g++ and g++-14.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed. The header gained `[[maybe_unused]]` on names only an `assert` uses, with no logic change.
- 2026-11-15: GE23 re-audit, added `TriangleApprox::angles`, `transform`, `circumcircleApprox`, `incircleApprox` and `Triangle2::orient`, `locate`, `circumcenter`, `circumradius2`, `orthocenter` (user decisions 2026-11-14 and 2026-11-15); @reviewer found two untested cases (rounding, pinned by the user; a signed zero), both closed by regressions, plus ledger and documentation fixes; 3 probes added; full suite passed on g++ and g++-14, stress and extraction passed.
- 2026-11-15: /finish GE23: excircle asserts a normal gap `g` (2 probes; the unrepresentable-exradius probe moved past it), `circumradius2` rejects integral `I` at compile time, the member-circle failure messages print both circles, a signed-zero regression, the circumcenter formula sign and the excircle accuracy and range claims fixed, row 09 grouped by struct; fixes in `001-point.hpp` and `002-line_segment.hpp` by user decision (their evidence); full suite passed on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: GE23 follow-ups: limits recheck (scope and the omitted approximate `locate` moved to Contracts, the `Rational<InfIntMini>` and row 14 handoffs filed as follow-ups on C06 and GE05); added `TriangleApprox::altitudes`, `altitudeFeet`, `medians`, `medianFeet` and `Triangle2::altitudes2`, `altitudeFeet`, `medians2`, `medianFeet` (user decision 2026-11-27); @reviewer found no wrong answer, and its fixes gave the floating altitudes `hypot` forms (user decision 2026-11-27, row 02's gap filed on GE01), a compile-time rejection of `Rational<lng>`, median tests on repeated vertices, bit-exact altitude tests and 2 overflow probes; full suite passed on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: tests added: the non-dyadic altitude tests (2026-11-27) and the rounding and signed-zero regressions (2026-11-15).
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 2,924 tokens identical), helpers under `protected:`, `<<` and the `debugView` hooks of `Barycentric2`, `TriangleApprox` and `Triangle2` with the tester's printing test, and Contracts; and the Lite forms, tested through the same test functions. Two `@reviewer` passes over the folder's conversion, each on four headers, led to three changes here. `Barycentric2`'s `<<`, then declared only for a streamable `lll`, was instantiated by the tester, which declared a stream `<<` for `lll` before the header and checked the literal texts `1 0 0 1`, `8 4 4 16` and `1180591620717411303424 -3 0 5`. `altitudes2` of the Lite form states that `area2()^2` must fit `T`. The complexity lines of `Triangle2` and its form give the worst case first. Final checks passed on g++ and g++-14 (4,478,513 checks per full run, logs `~/.cache/cp-checks/SUP35-geo2`), coverage run.
- 2026-12-23: SUP35, last part: the `<<` of `Barycentric2` is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. Full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-26: SUP51 readability conversion: group labels, spacing and a new order of the header's functions (only blocks moved: the approximate types before the exact ones, and the methods of a struct by task) and of its Lite form, whose machine code stayed the same; this document got its Overview and its fixed shape. The first reader of the Overview read 114 items and failed three (`area2` as the area, and the costs of the constructor and of `circumradius2`, which reduces a fraction in O(log(C)) and not in O(1)), with all tasks right. The second read the changed items and failed none. After the review of the folder two items changed (corners changed later, and flat triangles). One more reader read them and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
