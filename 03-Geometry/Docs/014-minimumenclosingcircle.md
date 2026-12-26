# 014-minimumenclosingcircle.hpp

## Overview

This header finds the smallest circle that has all the given points inside it or on it. For points with whole coordinates, the answer is exact. It also tells you which points decide the circle, and whether any other point lies inside, on, or outside. For points with decimal coordinates, there is a second function with a rounded answer. For circles that you already know, use [`006-circle.hpp`](006-circle.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Smallest enclosing circle:** the circle with the smallest radius that has no given point outside it. There is always exactly one.
- **Support points:** one, two, or three of the given points that already decide the circle. The smallest enclosing circle of the support points alone is the same circle, and all of them lie on it.

### Which One to Use

This table shows the most common tasks, and the code for each. The part [Functions](#functions) lists everything in this header. The library writes `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th></tr>
<tr><td>Test if a point is inside, on, or outside the circle <code>e</code> of <code>minimumEnclosingCircle</code></td><td><code>e.locate(q)</code></td></tr>
<tr><td>Find the smallest circle around points with whole coordinates</td><td><code>minimumEnclosingCircle(p)</code></td></tr>
<tr><td>Find the smallest circle around points with decimal coordinates</td><td><code>minimumEnclosingCircleApprox(p)</code></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/014-minimumenclosingcircle.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12, and `≈` marks a rounded result.

```cpp
// Find the smallest circle around four points. The point (2, 1) will lie inside.
// The 1 after p starts the random numbers that the function uses. You can leave it out.
vector<point> p = {{0, 0}, {4, 0}, {0, 4}, {2, 1}};
EnclosingCircle e = minimumEnclosingCircle(p, 1);

// Read the rounded centre and the rounded radius.
e.circle.c;            // = [x: 2, y: 2]
e.circle.r;            // ≈ 2.82843

// Get the exact centre as x, y, and d. It is the point (x / d, y / d).
RationalPoint2 c = e.center();
c;                     // = [x: 2, y: 2, d: 1]

// Get the exact square of the radius as a fraction.
e.radius2();           // = 8

// Compare points with the circle. The result is -1 inside, 0 on the circle, and 1 outside.
e.locate({2, 1});      // = -1
e.locate({4, 4});      // = 0
e.locate({5, 5});      // = 1
e.contains({4, 4});    // = true
```

```cpp
// The list e.support holds the positions of the support points in p, and e.points holds the
// points themselves. So both lists have the same size.
e.support.size() == e.points.size();    // = true

// Find the smallest circle around points with decimal coordinates.
vector<dpoint> w = {{0.5, 0}, {2.5, 0}, {1, 0.5}};
CircleApprox a = minimumEnclosingCircleApprox(w);
a.c;                                    // = [x: 1.5, y: 0]
a.r;                                    // ≈ 1
```

### Good to Know

The most important points come first.

- **Empty list:** the list `p` must not be empty. Otherwise the program stops at an `assert`.
- **Large numbers:** whole coordinates may be at most 10^9, positive or negative, also those of `q` in `e.locate(q)`. A larger one stops the program at an `assert`.
- **Rounding:** `e.circle` is rounded, but `e.center()`, `e.radius2()`, `e.locate(q)`, and `e.contains(q)` are exact. To compare two circles, compare their values of `radius2()`.
- **Close points:** `minimumEnclosingCircleApprox` can make a small mistake if points are extremely close to each other. If you can multiply all coordinates to whole numbers, do so and use `minimumEnclosingCircle`.
- **Random order:** both functions first mix the points with random numbers. The exact circle is always the same, but the support points and the last digits of rounded numbers can differ. Pass a fixed number as `seed` to get the same ones in every run.
- **Equal points:** the list may hold the same point several times. If all points are equal, the radius is 0.
- **Printing:** `cout << e` writes the positions of the support points in `p`, the support points themselves, the rounded centre, and the rounded radius.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Expected:** the average over the random choices that the code makes.

**Symbols in the Last Column:**

- ***C*:** the greatest number in a fraction before it is reduced, about 5 * 10^56 at most
- ***n*:** the number of points

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="d2918669" data-bound="O(1); O(1)"><td><code>EnclosingCircle e</code></td><td>What <code>minimumEnclosingCircle</code> returns</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9d5b944a"><td><code>e.support</code><br><code class="more">vector&lt;int&gt;</code></td><td>The positions of the support points in the list <code>p</code>, one to three numbers</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b5c49ced"><td><code>e.points</code><br><code class="more">vector&lt;point&gt;</code></td><td>The support points themselves, in the same order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5c36723a"><td><code>e.circle</code><br><code class="more">CircleApprox</code></td><td>The rounded circle, with the centre <code>e.circle.c</code> and the radius <code>e.circle.r</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e60d1d89" data-bound="T; M"><td><code>e.center()</code><br><code class="more">RationalPoint2</code></td><td>The exact centre as <code>{x, y, d}</code>, which is the point <code>(x / d, y / d)</code></td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="dafbfb63" data-bound="T; M"><td><code>e.radius2()</code><br><code class="more">Rational&lt;InfInt&gt;</code></td><td>The exact square of the radius, as a fraction of two whole numbers of any size</td><td class=time>O(log&nbsp;<i>C</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b2154899" data-bound="T; M"><td><code>e.locate(q)</code><br><code class="more">int</code></td><td><code>-1</code> if the point <code>q</code> is inside, 0 if it is on the circle, and 1 if it is outside</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="025a29f7" data-bound="T; M"><td><code>e.contains(q)</code><br><code class="more">bool</code></td><td>Whether the point <code>q</code> is inside or on the circle</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="20ce505a"><td><code>minimumEnclosingCircle(p, seed)</code><br><code class="more">EnclosingCircle</code></td><td>The smallest circle that has all points of <code>p</code> inside it or on it<br>Leave out <code>seed</code> to mix the points differently in every run<br><span class="more">Use it for points with whole coordinates</span></td><td class=time>O(<i>n</i>)&nbsp;expected<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="6f1c6fca"><td><code>minimumEnclosingCircleApprox(p, seed)</code><br><code class="more">CircleApprox</code></td><td>The smallest enclosing circle, rounded, with the centre <code>c</code> and the radius <code>r</code><br>Leave out <code>seed</code> to mix the points differently in every run<br><span class="more">Use it for points with decimal coordinates</span></td><td class=time>O(<i>n</i>)&nbsp;expected<br><span class="more">O(<i>n</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `014-minimumenclosingcircle_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take points of the type `PLite<T>`, which is part of the code that you copy. For whole coordinates up to 10^9, choose `lll` as `T`. You must pass `seed`, which can be any number.

```cpp
// Find the smallest circle around three points. Its rounded radius is the field `r`.
vector<PLite<lll>> p = {{0, 0}, {4, 0}, {0, 4}};
EnclosingCircleLite<lll> e = minimumEnclosingCircleLite(p, 1);
e.r;    // ≈ 2.82843
```

**Lines** counts all the code that one call needs, without blank lines. The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="6b052f72"><td><code>EnclosingCircleLite&lt;T&gt;</code></td><td>Has the fields <code>c</code> and <code>r</code> instead of <code>circle</code><br><code>center()</code> returns three numbers <code>{x, y, d}</code><br>Has no <code>radius2()</code></td><td class=time>45</td></tr>
<tr data-seen="68dd246e"><td><code>minimumEnclosingCircleLite(p, seed)</code></td><td>Can find other support points</td><td class=time>69</td></tr>
<tr data-seen="84f3786d"><td><code>minimumEnclosingCircleApproxLite(p, seed)</code></td><td>Returns a pair of the centre and the radius</td><td class=time>37</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`014-minimumenclosingcircle.hpp`](<../014-minimumenclosingcircle.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `Rational`" means every step in the row of `Rational`. That row also links its file.
4. "In `enclosing_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace enclosing_detail {
    // Paste the pieces here, such as `locate`.
} // namespace enclosing_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="12">Shared Pieces</th><td><code>Rational</code><br>in <a href="../../01-Core/11-rational.hpp"><code>01-Core/11-rational.hpp</code></a></td><td><ol><li>In <code>rational_detail</code>: <code>W2</code> <span class="more">6</span>, <code>mulW</code> <span class="more">7–11</span>, <code>addW</code> <span class="more">12–13</span>, <code>subW</code> <span class="more">14–15</span>, <code>shlW</code> <span class="more">16–18</span>, <code>divW</code> <span class="more">20–30</span>, <code>narrowW</code> <span class="more">31–33</span>, <code>low128</code> <span class="more">34–36</span>, <code>bitLen</code> <span class="more">37–39</span>, <code>gcdM</code> <span class="more">40</span></li><li><code>Rational</code> <span class="more">44–294</span></li><li><code>hash</code> <span class="more">298–300</span></li></ol></td></tr>
<tr><td><code>cross</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span></li><li><code>cross</code> <span class="more">84–86, 106–108</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>orient</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>In <code>geometry_detail</code>: <code>sign</code> <span class="more">6</span></li><li><code>orient</code> <span class="more">117–119</span></li></ol></td></tr>
<tr><td><code>point</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>point</code> <span class="more">74</span></li></ol></td></tr>
<tr><td><code>dist2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>point</code></li><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point3</code> <span class="more">44–73</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span></li><li><code>dist2</code> <span class="more">112–114</span></li></ol></td></tr>
<tr><td><code>distanceApprox</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>point</code></li><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point3</code> <span class="more">44–73</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span>, <code>normApprox</code> <span class="more">147–151</span></li><li><code>distanceApprox</code> <span class="more">153–155</span></li></ol></td></tr>
<tr><td><code>Linear2</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>point</code></li><li><code>LinearKind</code> <span class="more">25</span></li><li><code>Linear2</code> <span class="more">29–37</span></li></ol></td></tr>
<tr><td><code>RationalPoint2</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>dpoint</code></li><li>All of <code>point</code></li><li><code>RationalPoint2</code> <span class="more">9–23</span></li></ol></td></tr>
<tr><td><code>linear_detail::check</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>Linear2</code></li><li>In <code>linear_detail</code>: <code>check</code> <span class="more">53–57</span></li></ol></td></tr>
<tr><td><code>CircleApprox</code><br>in <a href="../../03-Geometry/006-circle.hpp"><code>03-Geometry/006-circle.hpp</code></a></td><td><ol><li>All of <code>dpoint</code></li><li>In <code>circle_detail</code>: <code>valid</code> <span class="more">6</span>, <code>tolerance</code> <span class="more">7</span>, <code>length</code> <span class="more">8</span>, <code>angleMinusSin</code> <span class="more">10–13</span></li><li><code>CircleApprox</code> <span class="more">17–45</span></li></ol></td></tr>
<tr><td><code>CustomHash</code><br>in <a href="../../06-Miscellaneous/002-customhash.hpp"><code>06-Miscellaneous/002-customhash.hpp</code></a></td><td><ol><li><code>CustomHash</code> <span class="more">6–59</span></li></ol></td></tr>
<tr><th rowspan="3">Enclosing Circles</th><td><code>EnclosingCircle</code></td><td><ol><li>All of <code>Rational</code></li><li>All of <code>orient</code></li><li>All of <code>dist2</code></li><li>All of <code>RationalPoint2</code></li><li>All of <code>linear_detail::check</code></li><li>All of <code>CircleApprox</code></li><li>The whole file <code>01-Core/09-infint.hpp</code>, without the line that includes <code>01-template.hpp</code></li><li>In <code>enclosing_detail</code>: <code>locate</code> <span class="more">12–17</span></li><li><code>EnclosingCircle</code> <span class="more">61–92</span></li></ol></td></tr>
<tr><td><code>minimumEnclosingCircle</code></td><td><ol><li>All of <code>Rational</code></li><li>All of <code>orient</code></li><li>All of <code>dist2</code></li><li>All of <code>distanceApprox</code></li><li>All of <code>RationalPoint2</code></li><li>All of <code>linear_detail::check</code></li><li>All of <code>CircleApprox</code></li><li>All of <code>CustomHash</code></li><li>The whole file <code>01-Core/09-infint.hpp</code>, without the line that includes <code>01-template.hpp</code></li><li>In <code>enclosing_detail</code>: <code>locate</code> <span class="more">12–17</span>, <code>welzl</code> <span class="more">20–44</span>, <code>run</code> <span class="more">47–53</span></li><li><code>EnclosingCircle</code> <span class="more">61–92</span></li><li><code>minimumEnclosingCircle</code> <span class="more">96–113</span></li></ol></td></tr>
<tr><td><code>minimumEnclosingCircleApprox</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dist2</code></li><li>All of <code>CircleApprox</code></li><li>All of <code>CustomHash</code></li><li>In <code>enclosing_detail</code>: <code>welzl</code> <span class="more">20–44</span>, <code>run</code> <span class="more">47–53</span></li><li><code>minimumEnclosingCircleApprox</code> <span class="more">117–132</span></li></ol></td></tr>
<tr><th rowspan="4">Lite File</th><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li></ol></td></tr>
<tr><td><code>EnclosingCircleLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>EnclosingCircleLite</code> <span class="more">27–60</span></li></ol></td></tr>
<tr><td><code>minimumEnclosingCircleLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>EnclosingCircleLite</code> <span class="more">27–60</span></li><li><code>minimumEnclosingCircleLite</code> <span class="more">64–86</span></li></ol></td></tr>
<tr><td><code>minimumEnclosingCircleApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>minimumEnclosingCircleApproxLite</code> <span class="more">90–111</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package GE05, with [013-segment_union.md](013-segment_union.md) and [015-convex_polygon_query.md](015-convex_polygon_query.md). Every operation of the row has a test.

- `minimumEnclosingCircleApprox` is kept beside `minimumEnclosingCircle` (`03-cpp.md`, One API per Operation) because floating inputs are a domain the exact version rejects.
- Megiddo's deterministic linear algorithm and the enclosing circle of circles are planned as row 57 `minimumEnclosingCircleDeterministic` and `minimumEnclosingCircleOfCircles` (GE47), and the smallest circle covering `k` points as row 56 `smallestDiskCoveringK` (GE46).
- Incremental insertion and the rectangular p-centre (row 21) stay not adopted. The 3D ball belongs to row 42.

### Numeric Policy

- `minimumEnclosingCircle` takes integral points with `|coordinate| <= 10^9`. Every decision is an exact integer predicate:
  - the diametral test `dot(a − q, b − q)`, below `8 * 10^18`;
  - the incircle determinant `Σ |a'|^2 * cross(b', c')` with `x' = x − q`. Each of its three products is below `8 * 10^18 * 8 * 10^18 = 6.4 * 10^37`, so the sum of two fits `lll`, and the sign of the full sum is the comparison of that partial sum with the negated third product.
- The exact centre has numerators below `5 * 10^28` and denominator `2 * cross(b − a, c − a)`, below `1.6 * 10^19`.
- The exact squared radius of three support points is `|u|^2 |v|^2 |u − v|^2 / (4 cross(u, v)^2)` (circumradius `abc / (4K)`). Its numerator reaches `(8 * 10^18)^3 = 5.12 * 10^56 < 2^189` and its denominator `2.56 * 10^38 < 2^128`, beyond `lll`.
- `radius2` therefore returns Core's `Rational<InfInt>`: one exact value that reduces, compares (`<=>`, about 317-bit cross products for two radii), prints (`toString`) and rounds correctly (`toLongDouble`). A pair of fixed-width integers would leave every comparison to the caller. Only `circle` is rounded, because the radius is irrational in general.
- `minimumEnclosingCircleApprox` follows the floating policy in [00-notes.md](00-notes.md#numeric-policy): it is exact only up to rounding, and only where every decision survives rounding (its Input below).

### Violated Preconditions

- `locate`, `center` and `radius2` assert a nonempty support; `locate` also asserts query coordinates within `10^9`. Under `NDEBUG` an empty support gives the origin, radius 0, and `locate` 1 (outside).
- `minimumEnclosingCircle` asserts a nonempty input, `n < INT_MAX` and the coordinate bound; under `NDEBUG` an empty input returns an empty `EnclosingCircle`.
- `minimumEnclosingCircleApprox` asserts the same sizes and finite coordinates (in `O(n)`); under `NDEBUG` an empty input returns a default `CircleApprox`.

### EnclosingCircle

- **Input:** The value `minimumEnclosingCircle` returns; a query point has integral coordinates within `10^9`.
- **Result:** The circle is the point (one support point), the diametral circle (two) or the circumcircle (three, never collinear).
- **Fields:**
  - `support`: 1 to 3 distinct input indices.
  - `points`: their coordinates, in the same order.
  - `circle`: a `CircleApprox` with the rounded exact centre and the rounded distance to `points[0]`.
- **Methods:**
  - `center()`: the exact centre as a `RationalPoint2`.
  - `radius2()`: the exact squared radius as `Rational<InfInt>`: 0, `|a − b|^2 / 4`, or the circumradius formula above.
  - `locate(q)`: `-1` inside, `0` on the circle, `1` outside, exact. It covers Library Checker `minimum_enclosing_circle`, which asks for every input point on the circle.
  - `contains(q)`: `locate(q) <= 0`.
- **Cost:** `locate` and `contains` are `O(1)`. `center` and `radius2` reduce a fraction by gcd in `O(log(C))` steps, `C` up to about 5 * 10^56 (the numerator of `radius2`, a product of three squared distances).
- **Why It Works:** Two support points are the ends of a diameter, and three always form an acute triangle: each of the three was found outside a strictly smaller disk that holds the other two, and such a disk holds the whole minor arc between them. So no support point can be left out. The optimality certificate, which the tests check, is that the centre lies in the convex hull of all input points on the circle.

### minimumEnclosingCircle

- **Input:** `1 <= n < INT_MAX` integral points (the linked list holds `n + 1` entries), duplicates allowed. The default seed is `CustomHash::rnd`, which varies by run so that a fixed shuffle cannot be attacked; pass a fixed seed to reproduce support indices.
- **Result:** The algorithm is Las Vegas: the result is the unique minimum enclosing circle for every seed, and the seed affects only time and which support is reported, which is reproducible for a fixed seed.
- **Cost:**
  - Expected `O(n)` time and `O(n)` memory. The first pass costs at most `32 n + 64` tests.
  - The fallback is Welzl's randomized incremental algorithm over a fresh uniform shuffle, expected `O(n)` (backward analysis: at each level the next point is outside with probability at most `3 / i`, `2 / i`, `1 / i`). At most two passes run.
  - Move-to-front alone has no proven bound (Welzl: "we do not know how to analyze" it); the budget keeps the guarantee.
  - In a one-off instrumented run (not kept in the driver), move-to-front made 3.4–5.3 tests per point where the plain scans made 6–15 (`n` up to `10^6`, four distributions), so the budget is 6–9 times its measured cost.
- **Algorithm:**
  - The indices are shuffled by a Fisher–Yates pass with SplitMix64 from `seed`, so the run is reproducible.
  - The scans are Welzl's, three nested ones in which the points `i` and `j` of the outer scans stay on the boundary, over a linked list of the shuffled positions (`enclosing_detail::welzl`, driven by `enclosing_detail::run`).
  - First pass, move-to-front: each point that becomes a support point moves to the front of the list, so later scans meet it first (Welzl's MTF heuristic). The pass stops after `32 n + 64` point tests.
  - Fallback: if the budget runs out, the positions are reshuffled (the seed continues) and the scans run again without move-to-front and without a budget.
- **Why It Works:** With exact predicates the inner circle never needs three collinear points: Welzl's lemma guarantees that the constrained circle exists and passes through both fixed points, and a collinear third point outside would contradict it. An `assert` guards this.

### minimumEnclosingCircleApprox

- **Input:**
  - `vector<Point2<T>>` with floating `T` (`float`, `double`, `long double`), finite coordinates, `1 <= n < INT_MAX`.
  - Every decision must survive rounding (Numeric Policy). Out of domain: points a few double ulps apart and nearly tangent to the current circle lie inside or outside by about `δ^2 / R`, below `long double` rounding, so a decision can flip and pin two near-duplicates to the boundary. In 300,000 sets of collinear doubles moved by up to 3 ulps, one returned a circle `4.9 * 10^-4` too large; no point was left outside.
  - `long double` inputs that differ only in their last bits can also round a three-point support to collinear; its centre is then not finite and `CircleApprox` asserts.
- **Result:**
  - The `CircleApprox` (centre and radius) of the minimum enclosing circle; floating problems ask for the centre and radius, so no support is returned.
  - The accuracy measured in domain: worst centre or radius error `1.7 * 10^-18` of the coordinate scale on integer sets up to `10^9` (against the exact circle); `6.8 * 10^-19` on random doubles at scales `10^-3` to `10^15` (against the Python exact oracle).
- **Cost:** As `minimumEnclosingCircle`.
- **Algorithm:**
  - The same seeding, passes and budget as `minimumEnclosingCircle`, in `long double` with ordinary rounding and no epsilon. The circle through 1, 2 or 3 support points is the point, the midpoint, or the circumcentre `a + (v.y |u|^2 − u.y |v|^2, u.x |v|^2 − v.x |u|^2) / (2 cross(u, v))`.
  - The squared radius is the largest rounded squared distance from the rounded centre to the support points. A support point and its exact duplicates therefore always test inside, so rounding never makes a scan pick them again.

### Lite Forms

`014-minimumenclosingcircle_lite.hpp` (`03-cpp.md`, Lite Forms) holds three forms over the folder's `PLite<T>` (`00-notes.md`, Lite Forms), self-contained where the header's `EnclosingCircle` reaches over 3,000 lines through `Rational<InfInt>`. Grab's line counts below leave out printing.

- `EnclosingCircleLite<T>`: 48 lines.
  - `T` is integral and holds every product of four coordinates (`lll` for `|coordinate| <= 10^9`, the header's domain).
  - It has `support`, `points`, the rounded circle as `c` and `r` (the fields of the header's `CircleApprox`), `center()` as the reduced `{x, y, d}` with `d > 0` that `RationalPoint2` holds, and `locate` and `contains`, exact by the header's predicates. Its `debugView` hook records what the header's does.
  - Left out: `radius2`, whose numerator reaches `2^189` and needs the big integers (`Rational<InfInt>`) the form exists to avoid; `r`, or `center()` with a support point, gives it.
- `minimumEnclosingCircleLite(p, seed)`: 72 lines with the struct.
  - The standard simpler form, Welzl's randomized incremental scans over a `std::mt19937_64` shuffle of `seed`, without the header's move-to-front list and its budget: expected `O(n)` time and `O(n)` memory, the same bound.
  - It returns the same circle (exact centre, rounded centre, every side) as the header; its support may differ where four or more points are cocircular, and its radius by rounding, since it measures from its own first support point. The seed has no default.
- `minimumEnclosingCircleApproxLite(p, seed)`: 38 lines. The same scans in rounded `long double`, with the header's centre formulas and its radius rule (the largest rounded distance to the support), returning `{centre, radius}`.
- Kept assertions: the nonempty input and the support size of `center` and `locate`, which keep `points[0]` and `q[0]` in bounds. Dropped: the coordinate bound, finiteness and `n < INT_MAX`.

### Printing

`03-cpp.md`, Printing. Both are `O(1)`.

- `EnclosingCircle`: `<<` writes the fields in declaration order, apart by one space: the support indices, the support points as `x y`, then the rounded circle's centre `x y` and radius; a default (empty) value writes `0 0 0`. The `debugView` hook records `support`, `points`, `c` and `r` (the rounded circle's fields).

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `enclosing_detail::locate`: the exact position of `q` against the circle of a support of `k` points.
  - Guard, `if (k <= 1) { return k ? s[0] != q : 1; }`: `k = 0` is reached only from `EnclosingCircle::locate` on an empty support, which it asserts against; Welzl's scan fits a one-point support before its first test. Under `NDEBUG` it answers 1 (outside) without reading `s[0]`.
- `EnclosingCircle::center`: the exact centre of the support.
  - Guard, `if (k <= 1) { return k ? RationalPoint2(points[0]) : RationalPoint2(); }`: an empty support, past the assertion `k >= 1`, gives the origin under `NDEBUG` instead of reading `points[0]`.
- `minimumEnclosingCircle`: Welzl's algorithm on the integral points.
  - Guard, `if (!n) { return {}; }`: an empty input, past the assertion `!p.empty()`, returns an empty `EnclosingCircle` under `NDEBUG` instead of reading `q[0]` in the first fit.
- `minimumEnclosingCircleApprox`: the same on floating points.
  - Guard, `if (!n) { return {}; }`: an empty input, past the same assertion, returns a default `CircleApprox` under `NDEBUG`.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `WelzlMEC::getMEC(vector<complex<double>>)` (`OLD/Team Notebook/src/geometry/welzlmec.cpp`; double coordinates, clock seed, `variant` of two or three points) | `minimumEnclosingCircleApprox(points, seed)` on floating points; `minimumEnclosingCircle(points, seed)` on integral points with exact predicates, where `EnclosingCircle::points` holds the defining points |
| `WelzlMEC::isInside`, `indicator` | `EnclosingCircle::contains`, `locate`; `CircleApprox::locate` for the floating circle |

## Feature-to-Test Map

`96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py` runs quick, full and stress modes in three configurations, with six assertion probes: empty input, a coordinate of `2 * 10^9`, `locate` on an empty support, `radius2` on an empty support, empty floating input, and a NaN among ten floating points with a fixed seed. A NaN that the shuffle does not place first is never selected by the tests, so only the entry check rejects it.

The oracles:

- Small coordinates: every circle through 1, 2 or 3 non-collinear input points, with exact rational squared radius and centre; the smallest enclosing one is chosen by exact rational comparison.
- Medium (`10^8`) and full (`10^9`) coordinates: the optimality criterion (the centre lies in the closed hull of the points on the circle), checked with exact rational orientation tests that compare products instead of subtracting them.
- At `10^9`, an independent 256-bit side test, `|q d − N|^2` against `|s d − N|^2` for the exact centre `N / d` and a support point `s`, checks `locate` on every point.
- `radius2` at every scale: `|s d − N|^2 / d^2` in `InfInt` from the exact centre for every support point, a different derivation from the side lengths.
- The rounded circle on integer sets, as `double`, `long double` and (below `2^24`) `float`: the three agree bit for bit and match the exact centre and `sqrt(radius2)` within `10^-9` of the scale.
- A Python oracle, an exact `Fraction` brute force over every 1-, 2- and 3-point candidate with the textbook circumcentre formula.
  - It checks `radius2` and `center` exactly on integer sets up to `10^9`, a quarter of them cocircular lattice sets on `x^2 + y^2 = 1105^2` scaled by 900,000, and the rounded circle within `10^-12` of the scale on random doubles at scales `10^-3` to `10^15`.
  - Quick 80, full 800, stress 8,000 rows. The binary runs both versions with the run's `--seed`, so any floating discrepancy reproduces from the printed seed.
- Forced budgets: `enclosing_detail::run` with budgets from 0 to `2n` on small sets and `n` on the large set, against the public result; `welzl` with budget 0 reports exhaustion.

| Operation | Test | Oracle |
|---|---|---|
| `minimumEnclosingCircle` | Fixed: one point, three duplicates, collinear points, a square with its centre, obtuse and acute triangles. Random sets of 1–10 points at scales 3 and 20, some with duplicates. 12 cocircular lattice points on `x^2 + y^2 = 625`, shuffled. Medium random sets. Extremes at `±10^9`. `int` coordinates. 400,000 sorted points in a disk. 100,000 duplicates. A 100,000-point collinear run. Forced fallback runs | Brute-force minimum; hull criterion; known centres and radii; Python `Fraction` brute force; the public result |
| `EnclosingCircle::support`, `points` | Every case: 1–3 distinct indices naming their points, each on the circle | Direct |
| `EnclosingCircle::center` | Every brute-force case; known centres `(2, 0)`, `(12/6, 5/6)`, `(0, 0)`; Python rows | Brute-force centre; `Fraction` centre |
| `EnclosingCircle::radius2` | Every case at every scale; known values 0, 4, `169/36`, 625, `2 * 10^18`; Python rows | Brute-force squared radius; `InfInt` distance from the exact centre; `Fraction` brute force |
| `EnclosingCircle::locate` | Every point of every brute-force case; every point of the random `10^9` sets | Exact rational side of the brute-force circle; 256-bit side test |
| `EnclosingCircle::contains` | Every point of every case | Must hold for all input points |
| `EnclosingCircle::circle` | Every case | Within `10^-15` times the coordinate scale of the exact centre and support distance; `sqrt(radius2)` |
| `EnclosingCircle`: `<<` and `debugView` | `printing()`: the default value (`0 0 0`), one, two and three support points with a rounded circumcircle | Literal expected text |
| Lite forms: `EnclosingCircleLite` (`center`, `locate`, `contains`, hook), `minimumEnclosingCircleLite`, `minimumEnclosingCircleApproxLite` | `liteCheck` wherever `approxCheck` runs (every fixed, cocircular, small, medium, extreme and large case, same seed), on `PLite<lll>`, `PLite<double>` and `PLite<long double>`; the hook in `printing()` on each printed value | The header's exact centre and rounded centre, its side of every input point, its radius within `10^-15` of the scale, support points on the circle; the floating forms within `10^-9` of the scale of the exact circle |
| `minimumEnclosingCircleApprox` | Every integer case above as `double`, `long double` and `float`; 1–40 random dyadic doubles of mixed exponents; all-equal points; Python random doubles; the 400,000-point disk, duplicates and collinear run | The exact circle within `10^-9` of the scale; enclosure; seed independence; bit equality across input types; `Fraction` brute force within `10^-12` |
| Seed | Seeds 7 and 8 on random sets | Same circle for every seed; the same support when the seed repeats |

## Commands and Results

2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The final checks of the 8 converted headers of this folder first ran with logs `~/.cache/cp-checks/SUP35-geo2`; this header's own stages ran again after the tester's `liteHead` group was added (logs `~/.cache/cp-checks/SUP35-geo3`), and every stage passed.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 2,684,310 checks per configuration, 3 configurations, 6 assertion probes, the Lite forms on the same inputs; peak 1331 MB |
| full, GCC 14.4.1 | PASS, the same; peak 1322 MB |
| quick, seed 1, 2026-12-25 | PASS, 2 configurations, 6 assertion probes; peak 993 MB |
| stress | PASS, 14,806,934 checks per configuration; peak 928 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (657 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `ffb5f02e3198`; `05-testing.md`, Coverage), the stage `014-minimumenclosingcircle coverage` of the run above:

Coverage run (2026-12-21, lite blob `e860fccbdb8b`), the same stage, for `014-minimumenclosingcircle_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 93 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 76 lines, 2 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/014-minimumenclosingcircle_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 47 branches, 10 with an outcome never taken; Lite: 33 branches, 4
```

- Branch outcomes never taken: the failure paths of the assertions on lines 68, 75, 82, 98, 119 and 122, and in the Lite form 37, 49, 65 and 92; and the four guards of Internals, each reached only past a violated assertion with assertions off: `k` false at lines 13 and 69 (an empty support) and `!n` true at lines 100 and 121 (an empty input).
- Lite form: lines 13 and 16 (`PLite`'s `*` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `a71a2d14a4ff`, base blob `ffb5f02e3198`): identical against bd2cea294ab8, 3 builds, 1428 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `d265bc98815b`, base blob `e860fccbdb8b`): identical against bd2cea294ab8, 3 builds, 1428 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Does Move-to-Front Help?

`014-minimumenclosingcircle_benchmark.py --seed 20260927` (2026-10-19; Intel Core i9-11900H, GCC 16.2.1 `-O2 -DNDEBUG`, one warmup, median of five, shuffle included), run serially on the final code while other sessions kept the load average near 2.2 on the 8-core CPU. Both exact versions must return the same centre and `radius2`, and the floating radius must agree within `10^-9` of the scale. Coordinates are within `10^9`: uniform in the square, uniform in the disk of radius `9 * 10^8`, on that circle (rounded), and Gaussian with deviation `2 * 10^8`.

| Points | n | `minimumEnclosingCircle` (µs) | plain three scans, no move-to-front (µs) | `minimumEnclosingCircleApprox` (µs) |
|---|---|---|---|---|
| square | 10^3 / 10^4 / 10^5 / 10^6 | 48 / 375 / 2,581 / 56,351 | 60 / 576 / 2,764 / 90,375 | 24 / 248 / 2,278 / 40,112 |
| disk | 10^3 / 10^4 / 10^5 / 10^6 | 46 / 556 / 4,884 / 53,047 | 101 / 1,278 / 10,336 / 103,880 | 25 / 263 / 2,370 / 35,621 |
| circle | 10^3 / 10^4 / 10^5 / 10^6 | 64 / 684 / 4,017 / 53,473 | 131 / 1,608 / 6,823 / 85,085 | 31 / 309 / 2,146 / 34,158 |
| Gaussian | 10^3 / 10^4 / 10^5 / 10^6 | 63 / 420 / 6,107 / 69,730 | 121 / 725 / 13,203 / 129,352 | 33 / 224 / 3,313 / 41,768 |

**Conclusion:** Budgeted move-to-front is faster in every row, by 1.07–2.4×. The floating version is 1.1–2.2× faster than the exact one: one squared distance per test instead of an exact incircle determinant.

### Do Extreme Points First Help?

A scratch comparison (not kept as a driver) seeded the shuffle with the four axis-extreme points. It helped only Gaussian inputs alone (2.3× at `10^6`), was neutral or slower elsewhere, and gave no consistent gain together with move-to-front.

**Conclusion:** Not adopted.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#fetched-2026-10-18-ge05ge27ge44-completeness-sweep).

| Source | Use |
|---|---|
| Library Checker `minimum_enclosing_circle` ([task](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/task.md) and [reference solution](https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/geo/minimum_enclosing_circle/sol/correct.cpp)) | Exact `long long` predicates; it asks for every point on the circle, which `locate` provides. |
| [KACTL MinimumEnclosingCircle.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/MinimumEnclosingCircle.h), [cp-algorithms enclosing circle](https://cp-algorithms.com/geometry/enclosing-circle.html), [OI Wiki 最小圆覆盖](https://oi-wiki.org/geometry/random-incremental/), [maspypy minimum_enclosing_circle](https://maspypy.github.io/library/geo/minimum_enclosing_circle.hpp) and [tko919 Enclosing.hpp](https://tko919.github.io/library/Geometry/Enclosing.hpp) | The three-loop form, with epsilon predicates in KACTL and OI Wiki and exact ones in maspypy. |
| [CGAL Min_circle_2](https://doc.cgal.org/latest/Bounding_volumes/classCGAL_1_1Min__circle__2.html) | Exact bounded-side queries and support sets. |
| [Welzl 1991, Smallest enclosing disks (balls and ellipsoids)](https://www.stsci.edu/~RAB/Backup%20Oct%2022%202011/f_3_CalculationForWFIRSTML/Bob1.pdf), read 2026-10-19 | The expected-linear analysis, the move-to-front heuristic, its measured gains (Table 1) and the absence of an analysis for it. |
| `OLD/Team Notebook/src/geometry/welzlmec.cpp` | Legacy, double arithmetic, superseded. |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 最小圆覆盖, 随机增量法, 最小覆盖圆, 最小包围圆, 最小外接圆; minimum enclosing circle, smallest enclosing circle, randomized incremental construction, Welzl.

## History

- 2026-10-18: first implementation (GE05). Independent review: the comment share was reduced, empty input under `NDEBUG` returns an empty result, and `10^9` sets gained the hull criterion and a 256-bit side oracle. Full suite passed on g++ and g++-14, stress passed.
- 2026-10-19: GE05 re-audit rerun, header unchanged; full suite passed on g++ and g++-14, stress passed.
- 2026-10-19 (round 3): exact `radius2` as `Rational<InfInt>`; `minimumEnclosingCircleApprox`; budgeted move-to-front (1.07–2.4× faster in the serial benchmark); `center` defined on an empty support under `NDEBUG`; six probes and a Python exact oracle. Independent review: `locate` on an empty support returns 1 under `NDEBUG`, `n < INT_MAX` stated and asserted, the Python oracle seeded from `--seed`, benchmark ratios corrected. Final full suite passed on g++ and g++-14, stress passed.
- 2026-11-07: SUP24 follow-up added Chinese names to the search aliases: OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; library-wide full, quick and stress passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 2,154 tokens identical), helpers under `protected:`, `<<` and the `debugView` hook of `EnclosingCircle` with the tester's printing test, and Contracts; and the Lite forms, tested through the same test functions, with a `liteHead` group that checks every member of the shared point type `PLite` and its hook. Two `@reviewer` passes over the folder's conversion, each on four headers, led to two changes here: the four guards of `locate`, `center`, `minimumEnclosingCircle` and `minimumEnclosingCircleApprox` carry `// guard` with their items under Internals, and the Lite file qualifies `std::shuffle`. Final checks passed on g++ and g++-14 with the coverage run.
- 2026-12-22: SUP24 added English names to the search aliases (`grab --find`); no code or test change.
- 2026-12-26: SUP51 readability conversion: the group label and spacing in the header, group labels in its Lite form, and the bound O(log(C)) in the complexity lines of both, whose machine code stayed the same; this document got its Overview and its fixed shape. The note that the probe passes predate the runner fix of 2026-11-12 is gone, since the quick run of 2026-12-25 passed all six probes. The first reader of the Overview read 46 items and failed six (the object `e`, the seed, `support` in two places, the cost of the result, `InfInt`), with all tasks right. The second read the changed items and failed none. After the review of the folder four items changed (what a seed can change, and the cost of `center` and `radius2`, which reduce a fraction in O(log(C))). One more reader read them and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
