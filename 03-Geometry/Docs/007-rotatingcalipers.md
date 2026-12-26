# 007-rotatingcalipers.hpp

## Overview

This header measures convex polygons, and finds the two points of a list that are farthest apart. It finds the width of a polygon and the smallest rectangle or parallelogram around it. For this, first make an object `ConvexCalipers c(h)` from the list `h` of the corners. The best answer is chosen exactly, and only the returned numbers are rounded. The name comes from calipers, a tool with two jaws: two parallel lines turn around the polygon in the same way. For other questions about a convex polygon, use [`015-convex_polygon_query.hpp`](015-convex_polygon_query.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Convex polygon:** a polygon without dents. The straight line between any two of its points stays inside it.
- **Counterclockwise:** against the direction in which the hands of a clock turn. The corners (0, 0), (1, 0), (0, 1) stand in this order.
- **Convex hull:** the smallest convex polygon that contains all the given points.
- **Width of a polygon:** the smallest distance between two parallel lines that have the polygon between them.
- **Parallelogram:** a shape with four corners whose opposite sides are parallel. A rectangle is one with right angles.
- **Antipodal pair:** two corners through which two parallel lines can go, with the whole polygon between the lines. The two corners that are farthest apart are such a pair.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Test your own condition on all antipodal pairs</td><td><code>c.antipodalPairs()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the two corners of a convex polygon that are farthest apart</td><td><code>c.diameter()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the width of a convex polygon</td><td><code>c.minimumWidthApprox()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the rectangle with the smallest area around a convex polygon</td><td><code>c.minimumAreaRectangleApprox()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the rectangle with the shortest border around a convex polygon</td><td><code>c.minimumPerimeterRectangleApprox()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the parallelogram with the smallest area around a convex polygon</td><td><code>c.minimumAreaParallelogramApprox()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the average area of the upright box around a polygon that is turned at random</td><td><code>c.expectedBoxAreaApprox()</code></td><td class=mid><a href="#convex-polygons">Convex Polygons</a></td></tr>
<tr><td>Find the two points that are farthest apart in a list</td><td><code>farthestPair(p)</code></td><td class=mid><a href="#farthest-pairs">Farthest Pairs</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/007-rotatingcalipers.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12, and `≈` marks a rounded result.

#### Convex Polygons

```cpp
// Take a convex polygon. Its corners stand in counterclockwise order.
vector<point> h = {{0, 0}, {4, 0}, {5, 3}, {1, 3}};
ConvexCalipers c(h);

// Find the two corners that are farthest apart, and the square of their distance.
ConvexDiameter d = c.diameter();
d.first;       // = 0
d.second;      // = 2
d.squared;     // = 34

// Find the width. One line lies on the side from corner 0 to corner 1.
// The other line goes through corner 2.
ConvexWidthApprox w = c.minimumWidthApprox();
w.width;       // ≈ 3
w.edge;        // = 0
w.opposite;    // = 2
```

```cpp
// Find the rectangle with the smallest area. One of its sides lies on a side of the polygon.
// The first number in b.edges tells you which one: the side from corner 0 to corner 1.
CaliperBoxApprox b = c.minimumAreaRectangleApprox();
b.exists;                                         // = true
b.vertices[2];                                    // = [x: 5, y: 3]
b.area;                                           // ≈ 15
b.edges[0];                                       // = 0

// Find the rectangle with the shortest border.
c.minimumPerimeterRectangleApprox().perimeter;    // ≈ 16

// Find the parallelogram with the smallest area. Here it is the polygon itself.
c.minimumAreaParallelogramApprox().area;          // ≈ 12
```

```cpp
// List all antipodal pairs.
c.antipodalPairs();           // = {(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)}

// Turn the polygon by a random angle. Find the average area of the upright box around it.
c.expectedBoxAreaApprox();    // ≈ 20.3645
```

```cpp
// Find the box around a polygon that is only a segment. It has no area.
vector<point> s = {{0, 0}, {3, 4}};
ConvexCalipers(s).degenerateBox().perimeter;              // ≈ 10

// Compare the fractions 2/3 and 3/4 without rounding.
ConvexCalipers::ratioLess(2, 3, 3, 4);                    // = true

// Find the same two rectangles with shorter but slower functions.
minimumAreaRectangleApproxQuadratic(h).area;              // ≈ 15
minimumPerimeterRectangleApproxQuadratic(h).perimeter;    // ≈ 16
```

#### Farthest Pairs

```cpp
// Find the two points that are farthest apart. Here they are (0, 0) and (3, 4).
vector<point> p = {{1, 1}, {0, 0}, {3, 4}, {3, 0}};
farthestPair(p);                 // = [first: 1, second: 2, squared: 25]

// Find the same pair by testing all pairs.
farthestPairNaive(p).squared;    // = 25
```

### Good to Know

The most important points come first.

- **Order of corners:** `ConvexCalipers` needs the corners of a convex polygon in counterclockwise order, and no three neighbours on one line. The program stops at an `assert` if one of the turns is wrong, but it does not notice a border that crosses itself. For other points, first call `convexHull(p, false)` from [`004-convexhull.hpp`](004-convexhull.md). The word `false` leaves out points in the middle of a side.
- **Large numbers:** coordinates may be at most 10^9, positive or negative. A larger one stops the program at an `assert`.
- **Whole coordinates:** a list of the type `dpoint`, whose points have decimal coordinates, does not compile. The reason is that all choices are made with whole numbers.
- **Several best answers:** if several pairs are equally far apart, you get the one with the smallest first number, and then the smallest second number. For rectangles, any of the best ones can come back.
- **Few points:** for an empty list, the numbers of the points are `-1`. For a single point, both numbers are 0 and the distance is 0.
- **Rounding:** the width, the areas, and the corners of a rectangle are rounded, but the choice of the best one is not. `d.squared` is exact.
- **Speed:** `ConvexCalipers` copies the polygon and prepares it once. Ask all your questions to the same object.
- **Printing:** `cout << d` writes the values of a result in the order of its fields. `cout << c` writes the corners.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Symbols in the Last Column:**

- ***n*:** the number of corners of `h`, or of points in `p`

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="7b51de7d"><th rowspan="23">Convex Polygons</th><td><code>ConvexDiameter d</code></td><td>The two points that are farthest apart, as the other functions return them<br>An empty one has the numbers <code>-1</code> and <code>-1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cf3daec6"><td><code>d.first</code><br><code>d.second</code><br><code class="more">int</code></td><td>The positions of the two points in the list, the smaller one first</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0c853eb8"><td><code>d.squared</code><br><code class="more">lll</code></td><td>The square of their distance, exact</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5ed94ab4"><td><code>ConvexWidthApprox w</code></td><td>The width of a polygon, as <code>c.minimumWidthApprox()</code> returns it</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d3a1ba52"><td><code>w.width</code><br><code class="more">long double</code></td><td>The width, rounded</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="61dc3e75"><td><code>w.edge</code><br><code>w.opposite</code><br><code class="more">int</code></td><td>One line lies on the side from corner <code>edge</code> to the next corner<br>The other line goes through the corner <code>opposite</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="680ca478"><td><code>CaliperBoxApprox b</code></td><td>A rectangle or parallelogram, as the other functions return it</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="64718e25"><td><code>b.exists</code><br><code class="more">bool</code></td><td><code>false</code> only if the polygon has no corners</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b9e77496"><td><code>b.vertices</code><br><code class="more">array&lt;dpoint, 4&gt;</code></td><td>The four corners in counterclockwise order, rounded</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b5b84557"><td><code>b.area</code><br><code>b.perimeter</code><br><code class="more">long double</code></td><td>The area and the length of the border, rounded</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="995eecf0"><td><code>b.edges</code><br><code class="more">array&lt;int, 2&gt;</code></td><td>The numbers of the polygon sides that lie on sides of the shape<br>A rectangle uses only the first number, and the other one is <code>-1</code><br>Both are <code>-1</code> if the polygon has fewer than three corners</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="eb169c12"><td><code>ConvexCalipers c(h)</code></td><td>An object that holds the convex polygon <code>h</code> and answers all questions about it</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="0f5b9363"><td><code>ConvexCalipers::ratioLess(a, b, c, d)</code><br><code class="more">bool</code></td><td>Whether the fraction a / b is less than c / d, without rounding<br><code>b</code> and <code>d</code> must be greater than 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="573a6455" data-bound="Q; O(n)"><td><code>c.antipodalPairs()</code><br><code class="more">vector&lt;pair&lt;int, int&gt;&gt;</code></td><td>All antipodal pairs, each one as two corner numbers, the smaller one first</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8f48593f" data-bound="Q; O(n)"><td><code>c.diameter()</code><br><code class="more">ConvexDiameter</code></td><td>The two corners that are farthest apart</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="d7c9e33b" data-bound="Q; O(1)"><td><code>c.minimumWidthApprox()</code><br><code class="more">ConvexWidthApprox</code></td><td>The width, and where the two lines are</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7ade0021"><td><code>c.degenerateBox()</code><br><code class="more">CaliperBoxApprox</code></td><td>The box around a polygon with one or two corners, which has no area<br>For three or more corners, the result is wrong<br>The rectangle functions call it by themselves</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5ef56da7" data-bound="Q; O(1)"><td><code>c.minimumAreaRectangleApprox()</code><br><code class="more">CaliperBoxApprox</code></td><td>The rectangle with the smallest area around the polygon<br><span class="more">Use it for any number of corners</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cee2cdb4" data-bound="Q; O(1)"><td><code>c.minimumPerimeterRectangleApprox()</code><br><code class="more">CaliperBoxApprox</code></td><td>The rectangle with the shortest border around the polygon<br><span class="more">Use it for any number of corners</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6b35f260" data-bound="Q; O(n)"><td><code>c.minimumAreaParallelogramApprox()</code><br><code class="more">CaliperBoxApprox</code></td><td>The parallelogram with the smallest area around the polygon</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8a3baa46" data-bound="Q; O(n)"><td><code>c.expectedBoxAreaApprox()</code><br><code class="more">long double</code></td><td>The average area of the upright box around the polygon after a random turn<br>Every angle is equally likely</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="731daa6b"><td><code>minimumAreaRectangleApproxQuadratic(h)</code><br><code class="more">CaliperBoxApprox</code></td><td>The rectangle with the smallest area around the polygon<br><span class="more">Use it for less code, up to about 10^4 corners</span></td><td class=time>O(<i>n</i><sup>2</sup>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="80084174"><td><code>minimumPerimeterRectangleApproxQuadratic(h)</code><br><code class="more">CaliperBoxApprox</code></td><td>The rectangle with the shortest border around the polygon<br><span class="more">Use it for less code, up to about 10^4 corners</span></td><td class=time>O(<i>n</i><sup>2</sup>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="6464d518"><th rowspan="2">Farthest Pairs</th><td><code>farthestPair(p)</code><br><code class="more">ConvexDiameter</code></td><td>The two points of <code>p</code> that are farthest apart<br><span class="more">Use it for long lists</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="d362f4a8"><td><code>farthestPairNaive(p)</code><br><code class="more">ConvexDiameter</code></td><td>The two points of <code>p</code> that are farthest apart<br><span class="more">Use it for less code, up to about 10^4 points</span></td><td class=time>O(<i>n</i><sup>2</sup>)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `007-rotatingcalipers_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take points of the type `PLite<T>`, which is part of the code that you copy. For coordinates up to 10^9, choose `lll` as `T`. They do not check the order of the corners.

```cpp
// Find the rectangle with the smallest area. With true, you get the one with the shortest border.
// The area, the length of the border, and the corners come back together.
vector<PLite<lll>> h = {{0, 0}, {4, 0}, {5, 3}, {1, 3}};
auto [area, perimeter, corners] = ConvexCalipersLite<lll>(h).minimumRectangleApprox(false);
area;    // ≈ 15
```

**Lines** counts all the code that one call needs, without blank lines. The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out. `ConvexDiameter`, `ConvexWidthApprox`, and `CaliperBoxApprox` are short enough to copy as they are.

<table class="overview">
<tr><th></th><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><th rowspan="4">Convex Polygons</th><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="f67cc080"><td><code>ConvexCalipersLite&lt;T&gt; c(h)</code></td><td><code>diameter()</code> returns <code>{first, second, squared}</code><br><code>minimumWidthApprox()</code> returns <code>{width, edge, opposite}</code><br><code>minimumRectangleApprox(perimeter)</code> finds both rectangles, the shortest border with <code>true</code><br>It returns <code>{area, perimeter, corners}</code> and needs at least three corners<br>Has no other functions but <code>antipodalPairs()</code></td><td class=time>83</td></tr>
<tr data-seen="128cc442"><td><code>minimumAreaRectangleApproxQuadraticLite(h)</code></td><td>Returns <code>{area, perimeter, corners}</code> and needs at least three corners</td><td class=time>45</td></tr>
<tr data-seen="ab56c047"><td><code>minimumPerimeterRectangleApproxQuadraticLite(h)</code></td><td>Returns <code>{area, perimeter, corners}</code> and needs at least three corners</td><td class=time>45</td></tr>
<tr data-seen="04b9dc34"><th rowspan="2">Farthest Pairs</th><td><code>farthestPairLite(p)</code></td><td>Returns <code>{first, second, squared}</code></td><td class=time>37</td></tr>
<tr data-seen="23755406"><td><code>farthestPairNaiveLite(p)</code></td><td>Returns <code>{first, second, squared}</code></td><td class=time>23</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`007-rotatingcalipers.hpp`](<../007-rotatingcalipers.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `dist2`" means every step in the row of `dist2`. That row also links its file.
4. "In `calipers_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace calipers_detail {
    // Paste the pieces here, such as `ratioLess`.
} // namespace calipers_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="7">Shared Pieces</th><td><code>dist2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span></li><li><code>dist2</code> <span class="more">112–114</span></li></ol></td></tr>
<tr><td><code>distanceApprox</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span>, <code>normApprox</code> <span class="more">147–151</span></li><li><code>distanceApprox</code> <span class="more">153–155</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>orient</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span>, <code>sign</code> <span class="more">6</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>cross</code> <span class="more">84–86, 106–108</span></li><li><code>orient</code> <span class="more">117–119</span></li></ol></td></tr>
<tr><td><code>perp</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>perp</code> <span class="more">89</span></li></ol></td></tr>
<tr><td><code>polarLess</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span>, <code>half</code> <span class="more">7</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>cross</code> <span class="more">84–86, 106–108</span>, <code>norm2</code> <span class="more">110</span></li><li><code>polarLess</code> <span class="more">217–221</span></li></ol></td></tr>
<tr><td><code>convexHullIndices</code><br>in <a href="../../03-Geometry/004-convexhull.hpp"><code>03-Geometry/004-convexhull.hpp</code></a></td><td><ol><li>All of <code>orient</code></li><li>In <code>hull_detail</code>: <code>degenerate</code> <span class="more">7–12</span>, <code>order</code> <span class="more">18–23</span>, <code>chain</code> <span class="more">25–33</span>, <code>cycle</code> <span class="more">35–40</span></li><li><code>convexHullIndices</code> <span class="more">68–69</span></li></ol></td></tr>
<tr><th rowspan="6">Convex Polygons</th><td><code>ConvexDiameter</code></td><td><ol><li><code>ConvexDiameter</code> <span class="more">10–16</span></li></ol></td></tr>
<tr><td><code>ConvexWidthApprox</code></td><td><ol><li><code>ConvexWidthApprox</code> <span class="more">19–25</span></li></ol></td></tr>
<tr><td><code>CaliperBoxApprox</code></td><td><ol><li>All of <code>dpoint</code></li><li><code>CaliperBoxApprox</code> <span class="more">28–39</span></li></ol></td></tr>
<tr><td><code>ConvexCalipers</code></td><td><ol><li>All of <code>dist2</code></li><li>All of <code>distanceApprox</code></li><li>All of <code>dpoint</code></li><li>All of <code>orient</code></li><li>All of <code>perp</code></li><li>All of <code>polarLess</code></li><li><code>ConvexDiameter</code> <span class="more">10–16</span>, <code>ConvexWidthApprox</code> <span class="more">19–25</span>, <code>CaliperBoxApprox</code> <span class="more">28–39</span></li><li>In <code>calipers_detail</code>: <code>ratioLess</code> <span class="more">43–51</span>, <code>bounded</code> <span class="more">53–54</span>, <code>hull</code> <span class="more">56–66</span>, <code>degenerate</code> <span class="more">68–73</span>, <code>rectangle</code> <span class="more">76–85</span></li><li><code>ConvexCalipers</code> <span class="more">104–244</span></li></ol></td></tr>
<tr><td><code>minimumAreaRectangleApproxQuadratic</code></td><td><ol><li>All of <code>distanceApprox</code></li><li>All of <code>dpoint</code></li><li>All of <code>orient</code></li><li>All of <code>perp</code></li><li><code>CaliperBoxApprox</code> <span class="more">28–39</span></li><li>In <code>calipers_detail</code>: <code>ratioLess</code> <span class="more">43–51</span>, <code>bounded</code> <span class="more">53–54</span>, <code>hull</code> <span class="more">56–66</span>, <code>degenerate</code> <span class="more">68–73</span>, <code>rectangle</code> <span class="more">76–85</span>, <code>quadratic</code> <span class="more">88–99</span></li><li><code>minimumAreaRectangleApproxQuadratic</code> <span class="more">248–249</span></li></ol></td></tr>
<tr><td><code>minimumPerimeterRectangleApproxQuadratic</code></td><td><ol><li>All of <code>distanceApprox</code></li><li>All of <code>dpoint</code></li><li>All of <code>orient</code></li><li>All of <code>perp</code></li><li><code>CaliperBoxApprox</code> <span class="more">28–39</span></li><li>In <code>calipers_detail</code>: <code>ratioLess</code> <span class="more">43–51</span>, <code>bounded</code> <span class="more">53–54</span>, <code>hull</code> <span class="more">56–66</span>, <code>degenerate</code> <span class="more">68–73</span>, <code>rectangle</code> <span class="more">76–85</span>, <code>quadratic</code> <span class="more">88–99</span></li><li><code>minimumPerimeterRectangleApproxQuadratic</code> <span class="more">253–254</span></li></ol></td></tr>
<tr><th rowspan="2">Farthest Pairs</th><td><code>farthestPair</code></td><td><ol><li>All of <code>dist2</code></li><li>All of <code>distanceApprox</code></li><li>All of <code>dpoint</code></li><li>All of <code>perp</code></li><li>All of <code>polarLess</code></li><li>All of <code>convexHullIndices</code></li><li><code>ConvexDiameter</code> <span class="more">10–16</span>, <code>ConvexWidthApprox</code> <span class="more">19–25</span>, <code>CaliperBoxApprox</code> <span class="more">28–39</span></li><li>In <code>calipers_detail</code>: <code>ratioLess</code> <span class="more">43–51</span>, <code>bounded</code> <span class="more">53–54</span>, <code>hull</code> <span class="more">56–66</span>, <code>degenerate</code> <span class="more">68–73</span>, <code>rectangle</code> <span class="more">76–85</span></li><li><code>ConvexCalipers</code> <span class="more">104–244</span></li><li><code>farthestPair</code> <span class="more">261–270</span></li></ol></td></tr>
<tr><td><code>farthestPairNaive</code></td><td><ol><li>All of <code>dist2</code></li><li><code>ConvexDiameter</code> <span class="more">10–16</span></li><li>In <code>calipers_detail</code>: <code>bounded</code> <span class="more">53–54</span></li><li><code>farthestPairNaive</code> <span class="more">274–284</span></li></ol></td></tr>
<tr><th rowspan="6">Lite File</th><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li></ol></td></tr>
<tr><td><code>ConvexCalipersLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>ratioLessLite</code> <span class="more">26–32</span>, <code>caliperBoxLite</code> <span class="more">35–42</span></li><li><code>ConvexCalipersLite</code> <span class="more">46–101</span></li></ol></td></tr>
<tr><td><code>minimumAreaRectangleApproxQuadraticLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>ratioLessLite</code> <span class="more">26–32</span>, <code>caliperBoxLite</code> <span class="more">35–42</span>, <code>rectangleQuadraticLite</code> <span class="more">104–113</span></li><li><code>minimumAreaRectangleApproxQuadraticLite</code> <span class="more">117–118</span></li></ol></td></tr>
<tr><td><code>minimumPerimeterRectangleApproxQuadraticLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>ratioLessLite</code> <span class="more">26–32</span>, <code>caliperBoxLite</code> <span class="more">35–42</span>, <code>rectangleQuadraticLite</code> <span class="more">104–113</span></li><li><code>minimumPerimeterRectangleApproxQuadraticLite</code> <span class="more">122–123</span></li></ol></td></tr>
<tr><td><code>farthestPairLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>farthestPairLite</code> <span class="more">130–151</span></li></ol></td></tr>
<tr><td><code>farthestPairNaiveLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>farthestPairNaiveLite</code> <span class="more">155–163</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Owned by package GE02 (closest pair, circles, calipers and transforms, with `005-closestpair.hpp`, `006-circle.hpp` and `008-coordinate_transform.hpp`). `degenerateBox` is in the row because the contest struct exposes it. Every operation in the row has a test with an independent oracle.

- Other rows own convex polygon queries (row 15, GE05), two-polygon distance, separation and farthest pair (row 17, GE25) and hull bridges (row 53).
- Row 17 owns the inner and outer common tangents and the widest separating strip, and the Grenander distance (`076-polygon_distance_advanced.hpp`) is in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>) since SUP38 (2026-12-15) ([00-notes.md](00-notes.md#sup26-re-review-2026-11-10)).

### Numeric Policy

The GE02 numeric policy in [00-notes.md](00-notes.md#rows-0508-ge02) applies. Every support and optimum choice of `ConvexCalipers`, and `farthestPair`, is exact: signed integral coordinates, with every predicate widened to `lll` before arithmetic. Metrics and vertices of the `Approx` results are `long double`.

All selection predicates are exact on `|x|, |y| <= 10^9`:

- Edge components and differences are at most `2 * 10^9` in absolute value.
- Dot and cross products, squared lengths and projection ranges are at most `8 * 10^18`.
- Width and area numerators are at most `6.4 * 10^37`, and the squared half-perimeter numerator at most `2.56 * 10^38`; both fit unsigned 128 bits.

Cross-multiplying two such fractions can exceed 128 bits, so `ratioLess` compares them by continued fractions.

### Violated Preconditions

- Assertions (`calipers_detail::hull`, shared with the quadratic rectangles) catch the coordinate bound, a repeated two-point input and nonpositive consecutive turns; simplicity and convexity of the cycle remain preconditions.
- `farthestPair` and `farthestPairNaive` assert the coordinate bound of every point, and `ratioLess` nonzero denominators.

### ConvexDiameter

- **Fields:**
  - `first`, `second`: the sorted input indices.
  - `squared`: the exact squared distance.
- **No Answer:** Empty input gives `-1, -1, 0`; a singleton gives `0, 0, 0`.

### ConvexWidthApprox

- **Fields:**
  - `width`: the rounded width.
  - `edge`, `opposite`: its supporting edge and opposite vertex. The witnesses are `-1/-1` for an empty hull, `0/0` for a singleton and `0/1` for a segment, all with width `0`.

### CaliperBoxApprox

- **Fields:**
  - `exists`: false only for an empty hull.
  - `vertices`: CCW approximate vertices. A singleton box repeats `p[0]` four times. A segment box is `{p0, p1, p1, p0}`.
  - `area`, `perimeter`: a segment box has area `0` and perimeter twice the segment length.
  - `edges`: rectangles use `edges[0]` (the flush edge); a parallelogram uses both. With fewer than three hull points `edges` stays `{-1, -1}`, because no hull edge supports the box.

### ConvexCalipers

- **Input:** The constructor copies a strictly convex CCW cyclic hull: no repeated start vertex, no collinear vertices, any starting vertex; use `convexHull(points, false)` for an arbitrary cloud. It accepts signed integral `T` with `|x|, |y| <= 10^9` and `n <= INT_MAX / 2`. Empty, singleton and two-distinct-point hulls are supported. Indices refer to the input hull.
- **Fields:**
  - `p`, `n`: the hull widened to `lng`, and its size.
  - `e`, `opposite`, `width`: from three points on, one entry per edge `i`: its vector `e[i] = p[i + 1] - p[i]`, its opposite support vertex `opposite[i]` and its unnormalized width `width[i]`; below three points all three are empty.
- **Methods:**
  - `ratioLess(a, b, c, d)`: compares `a / b < c / d` exactly for `b, d > 0` (asserted) by continued fractions, in `O(1)` words for 128-bit operands; it calls `calipers_detail::ratioLess`, which the quadratic rectangles share.
  - `antipodalPairs()`: each distinct unordered pair `i < j` that admits parallel opposite support lines, including all four endpoint combinations at parallel-edge ties: `O(n)` pairs. A singleton has none; a segment has `{0, 1}`.
  - `diameter()`: the maximum exact squared distance and the lexicographically smallest sorted index pair among ties.
  - `minimumWidthApprox()`, `minimumAreaRectangleApprox()`, `minimumPerimeterRectangleApprox()`, `minimumAreaParallelogramApprox()`: they select their optimum exactly; equal optima keep the first support configuration encountered. Metrics and vertices are converted to `long double` only after selection, so they may lose relative accuracy on very thin hulls.
  - `degenerateBox()`: the box for fewer than three points, which calls `calipers_detail::degenerate`. Called on three or more points, it returns the first point's box, every vertex `p[0]` and area and perimeter 0.
  - `expectedBoxAreaApprox()`: the expected area of the axis-aligned bounding box of the hull rotated by an angle uniform on `[0, 2 pi)`, in rounded `long double` (CF 1578F). Fewer than two points give 0, and a segment of length `L` gives `L^2 / pi`. It selects nothing exactly: it is an `Approx` metric only.
- **Changes:** No query mutates state.
- **Cost:** Construction is `O(n)` with a monotone opposite-support pointer. `expectedBoxAreaApprox` takes `O(n)` time, `2n` `atan2` calls and `O(n)` memory.
- **Algorithm:**
  - Expected box area: with `h` the support function about `p[0]` and `w(t) = h(t) + h(t + pi)` the width in direction `t`, the box area is `w(t) w(t + pi / 2)`. Expanding the product and shifting the four terms over a full period gives `E = (2 / pi) * I`, with `I` the integral of `h(psi - pi / 2) h(psi)` over `[0, 2 pi)`.
  - Its events: parametrized by an edge-direction angle `psi`, `h(psi - pi / 2)` is attained by the vertex after the last edge whose direction is at most `psi`, and `h(psi)` by the vertex after the last edge whose direction is at most `psi + pi / 2`. Both sequences are the cyclically sorted edge angles, merged in `O(n)`.
  - Its two lists: the second takes `atan2` of each integer direction rotated exactly by `-pi / 2`, `(y, -x)`, and each list starts at the edge `polarLess` puts first, so a list never wraps inside even when two nearly parallel edges round to the same angle.
  - Between events the integrand is `(u . (sin psi, -cos psi)) (v . (cos psi, sin psi))` for the two fixed vertices `u`, `v`, whose antiderivative is closed form in `sin^2`, `sin * cos` and `psi`. Taking `h` about `p[0]` keeps every term within the hull's diameter. A segment is the 2-gon of its two opposite edges.
  - Edge-aligned boxes use three monotone support pointers and exact rational objective comparisons.
- **Why It Works:**
  - Rounding of the event angles: within `|x|, |y| <= 10^9` consecutive edge angles differ by at least about `5e-19` against an ulp of at most `4.3e-19`, a margin that rounding in `atan2` could still close; rounding then only reorders events by about an ulp, adding an integral over a span of that size.
  - Opposite support indices advance monotonically around a convex polygon. For vertex `i`, every antipodal partner lies between the support of the preceding edge and that of the following edge, including the second endpoint of a tied support edge. Enumerating that interval and keeping `i < j` yields each unordered pair once. Every diameter pair is antipodal.
  - The minimum-width strip has a hull edge on one boundary, and a minimum-area rectangle has a hull edge flush with one side. A minimum-perimeter rectangle does too: between support events the half-perimeter is `a cos(theta) + b sin(theta)`, which is concave, so its minimum is at an event.
  - Minimum parallelogram: for `D = P - P` and a normal `a`, let `w(a)` be the unnormalized strip width. The parallelogram with normals `a` and `b` has area `w(a) w(b) / |det(a, b)|`, the reciprocal of `|det(a / w(a), b / w(b))|`, a determinant of two boundary points of the polar of `D`. Its maximum over a compact convex polygon is attained at vertices, which are exactly the distinct rays `+-e_i / w_i` (rotated by a common quarter turn).
  - After merging the cyclic orders of `e_i` and `-e_i` and removing same-ray duplicates, the maximizing partner advances monotonically, so the search is `O(n)` including ties. The final corners intersect the two exact support bands before conversion to `long double`.

### minimumAreaRectangleApproxQuadratic, minimumPerimeterRectangleApproxQuadratic

- **Input:** `ConvexCalipers`' hull domain, with the same assertions through `calipers_detail::hull`.
- **Result:** The `CaliperBoxApprox` that `ConvexCalipers(h).minimumAreaRectangleApprox()` and `minimumPerimeterRectangleApprox()` return, bit for bit.
- **Cost:** The scan costs `O(n^2)` time and `O(n)` memory without the support pointers.
- **Algorithm:** They follow Freeman and Shapira: each hull edge `e_i` scans every vertex for the extremes of `dot(e_i, q - p_i)` and the maximum of `cross(e_i, q - p_i)`.
- **Why It Works:** The extremes are the values the calipers' pointers reach (support ties change the vertex, never the value), the objective is the same exact ratio compared with `ratioLess`, and the first edge of least ratio wins in both, so `calipers_detail::rectangle` builds the identical box.
- **Uses:** They are the lighter forms of the calipers' rectangles, kept although not half the lines with dependencies counted (grab: 147 of 162; a Priority exception, user decision 2026-11-27, recorded in `omissions.md`).

### farthestPair

- **Input:** Any point cloud with integral `|x|, |y| <= 10^9`, duplicates and collinear points included.
- **Result:** The original indices of a farthest pair: the lexicographically smallest sorted pair among all pairs of maximum exact squared distance. For `n >= 2` the indices are distinct, so if all points coincide the result is `{0, 1, 0}`.
- **No Answer:** Empty input gives `{-1, -1, 0}` and a singleton `{0, 0, 0}`.
- **Cost:** `O(n * log(n))` time and `O(n)` memory.
- **Algorithm:** `convexHullIndices(p, false)` (first-occurrence indices), then the calipers' antipodal pairs mapped back. The header includes `004-convexhull.hpp` for this function.
- **Why It Works:** Every farthest pair joins two strict hull vertices, and each vertex's smallest index is its first occurrence, so the scan finds the lexicographically smallest pair.

### farthestPairNaive

- **Input:** `farthestPair`'s domain: signed integral `|x|, |y| <= 10^9`, asserted for every point through `calipers_detail::bounded`, the check the `ConvexCalipers` constructor uses.
- **Result:** Exactly `farthestPair`'s result.
- **Cost:** `O(n^2)` time, `O(1)` memory, no hull.
- **Algorithm:** It scans every pair `i < j` in increasing order and keeps the first strictly larger squared distance.
- **Uses:** It is the lighter all-pairs form (user decision 2026-11-14, Priority).

### Lite Forms

`007-rotatingcalipers_lite.hpp` (`03-cpp.md`, Lite Forms) holds five forms over the folder's `PLite<T>` ([00-notes.md](00-notes.md#lite-forms)) for integral `T` whose unsigned type holds every product of four coordinate differences (`T = lll` for `|x|, |y| <= 10^9`, the header's domain).

- Shared helpers: `ratioLessLite` (the header's continued-fraction comparison, on the unsigned type) and `caliperBoxLite` (the header's box arithmetic, so the boxes are bit for bit the header's).
- Grab prints, printing not counted: `ConvexCalipersLite` 88 lines, `farthestPairLite` 38, `farthestPairNaiveLite` 24, `minimumAreaRectangleApproxQuadraticLite` and `minimumPerimeterRectangleApproxQuadraticLite` 46 each.
- `ConvexCalipersLite`: the constructor's fields (`p`, `e`, `opposite`, `width`, `n`), `antipodalPairs`, `diameter` as `{first, second, squared}` and `minimumWidthApprox` as `{width, edge, opposite}`, with the header's degenerate values. Its `debugView` hook records what the header's does.
  - `minimumRectangleApprox(perimeter)`: the least-area (`false`) or least-perimeter (`true`) rectangle as `{area, perimeter, corners}` for `n >= 3` (asserted, since a smaller hull has no edge pair to read), the corners counterclockwise as in `CaliperBoxApprox::vertices`.
  - `diameter` keeps the header's tie-break to the lexicographically smallest pair, which no test makes true because `antipodalPairs` emits its pairs in increasing order on every tested hull, so that the result does not rest on that order.
  - Left out for the line cap, the least used first: `minimumAreaParallelogramApprox` and `expectedBoxAreaApprox` (each over 30 lines), `degenerateBox` and the rectangles below three points (no box exists for the form's tuple to describe), the boxes' `exists` and `edges`, and `ratioLess` as a member (the helper `ratioLessLite` is its form).
- `farthestPairLite`: the same result as `farthestPair`, by the standard simpler route that fits, in `O(n * log(n))` time and `O(n)` memory, as the header. A monotone chain runs over the indices sorted by point then index, so each hull vertex keeps its first occurrence. One sweep of the opposite pointer over the hull edges tests both ends of each edge against the pointer and, at a parallel edge, against its successor too, which visits every antipodal pair.
- `farthestPairNaiveLite`: the all-pairs scan of `farthestPairNaive`.
- `minimumAreaRectangleApproxQuadraticLite`, `minimumPerimeterRectangleApproxQuadraticLite`: the Freeman–Shapira scans, sharing `rectangleQuadraticLite`; they return `ConvexCalipersLite(h).minimumRectangleApprox(false)` and `(true)` for `n >= 3` (asserted, as there), in `O(n^2)` time and `O(1)` memory (the header's `O(n)` holds its hull copy).
- Kept assertion: `n >= 3` in `minimumRectangleApprox` and `rectangleQuadraticLite`, which keeps their edge and vertex reads in bounds (a two-point hull read a missing edge, an empty one `p[-1]`); probes `lite-rectangle` and `lite-quadratic`.
- Dropped assertions (none keeps memory access in bounds): the coordinate bound, convexity, distinctness, the size bounds and `ratioLess`'s nonzero denominators.

### Printing

`03-cpp.md`, Printing. Each `<<` writes the record's fields in declaration order, apart by one space, and each `debugView` hook records them by name, in `O(1)`.

- `ConvexDiameter`: `<<` writes `first second squared`.
- `ConvexWidthApprox`: `<<` writes `width edge opposite`.
- `CaliperBoxApprox`: `<<` writes `exists`, the four vertices as `x y`, `area`, `perimeter` and both `edges`; its hook records `vertices` and `edges` as sequences.
- `ConvexCalipers`: `<<` writes the hull `p` as `x y` per vertex, apart by one space (nothing for an empty hull), in `O(n)`; the `debugView` hook records `p`, `opposite` and `width`, the last two empty below three points.

### Internals

- `CaliperBoxApprox rectangleApprox(bool perimeter) const`: the shared routine of the two rectangle queries, under `protected:` (`03-cpp.md`, API Contracts); `calipers_detail::rectangle` builds its box.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py` drives the C++ suite and Python integer cases.

The corpus of each build:

- all 512 subsets of a 3x3 grid, each hull at every cyclic start;
- 1,000 random clouds with cyclic, rotation and scale/translation variants, and 250 thin high-dynamic-range hulls;
- 10,000 full-128-bit ratio checks, and 3,296 Python integer cases.

Stress uses all 65,536 4x4 subsets and eight times the random rounds. The group `liteHead` checks every member of the shared point type `PLite` and its hook.

| Operation | Test | Oracle |
|---|---|---|
| `ConvexDiameter`, `diameter` and its index ties | Empty, singleton and segment cases | All vertex pairs with independently expanded exact products |
| `antipodalPairs` and tie events | Every input edge direction, all min/max support vertex combinations | Exact set equality and no duplicates |
| `ConvexWidthApprox`, `minimumWidthApprox` | Exact optimum and opposite-support witness; degenerate witnesses `-1/-1`, `0/0`, `0/1` | All edges and vertices, independent 256-bit fraction oracle |
| `CaliperBoxApprox`, `minimumAreaRectangleApprox`, `minimumPerimeterRectangleApprox` | Every edge and point as the four supports; exact selected objective; corners, containment, orthogonality, area and perimeter | Exhaustive support enumeration |
| `minimumAreaParallelogramApprox` | Exact optimum; corner and enclosure properties | Every distinct edge pair with independent 256-bit comparisons |
| `minimumAreaRectangleApproxQuadratic`, `minimumPerimeterRectangleApproxQuadratic` | Every hull `verify` sees (the corpus above, every cyclic start, quarter turns, translations with 7x scale, thin 10^9 hulls, rectangles up to 2e9 x 2e9, segments, empty and one-point inputs); a 32-bit and an 8-bit right triangle with known answers; a 3,001-vertex parabola at two starts (full and stress) | Bitwise equality (`exists`, `edges`, area, perimeter, all eight coordinates with sign bits) with the calipers' rectangles; the first edge of least exact objective from the shared all-edges oracle with 256-bit fractions; the box checks above; the degenerate layout |
| `ConvexDiameter`, `ConvexWidthApprox`, `CaliperBoxApprox`, `ConvexCalipers`: `<<` and `debugView` | `printing()`: default values of each record, a 10^9-scale diameter and one beyond 64 bits through the hook, the triangle's width `2.4 1 0`, a segment's and a right triangle's rectangle, an empty, a two-point and a three-point `ConvexCalipers`; a `static_assert` that the four are writable, with `ConvexDiameter`'s `<<` of the default, the 10^9-scale diameter and a squared distance of `-2^100` | Literal expected text |
| Lite forms: `ConvexCalipersLite` (fields, `antipodalPairs`, `diameter`, `minimumWidthApprox`, `minimumRectangleApprox` both ways), `minimumAreaRectangleApproxQuadraticLite`, `minimumPerimeterRectangleApproxQuadraticLite`, `farthestPairLite`, `farthestPairNaiveLite` | Every hull `verify` sees and every cloud `verifyFarthest` sees, through `liteCalipers`, `verifyQuadratic` and `verifyFarthest`, on `PLite<lll>`; the hook in `printing()` | Identity with the header's result on every call (boxes bit for bit), which the phases' oracles check; the all-pairs scan for the farthest pairs |
| `degenerateBox` | For fewer than three points, all three box queries have `edges == {-1, -1}` and the stated vertex layout | Stated layout |
| `ratioLess` | Edge cases and random full 128-bit operands | Python arbitrary-precision products and the C++ schoolbook 256-bit product |
| `farthestPair`, `farthestPairNaive` | Fixed clouds and 1,000 random clouds (dense, `{-1,0,1}^2`, collinear `y = 3` and `10^9`-scale, half duplicated), each also shuffled; input preserved; `int` coordinates (both) and `int8_t` extremes (`farthestPairNaive`) | All-pairs scan (first strictly larger distance in `(i, j)` order) |
| `expectedBoxAreaApprox` | n = 0 and 1 on every hull (exactly 0); segments including both 10^9 diagonals, reversed (`L^2 / pi`); every hull `verify` sees (regressions, all 3x3 or 4x4 subsets, random and thin 10^9 hulls): `D^2 / pi <= E <= D^2` and `E` at least the minimum-area rectangle; rectangles from 1x1 to 2e9 x 2e9 (`ab + (a^2 + b^2) / pi`); tiny triangles at the origin and at a 10^9 corner; needles 10^9 long and 1 wide; lattice circles of radius 32,045 (324 vertices) and, in full and stress, 1,185,665 (972 vertices) scaled near 10^9 (`E` scales by `k^2`); parabolas of 101 to 30,001 vertices; every cyclic start, quarter turns, translations and a 7x scale | C++ quadrature: the rotated vertices' box area integrated by 10-point Gauss–Legendre between the kinks (edge normals and multiples of `pi / 2`), within `1e-15 D^2` (largest seen `2.8e-17 D^2`); Python oracle: critical angles collected independently, extreme vertices found by brute force at each interval's midpoint, the product integrated exactly with integer extents, within `1e-12 D^2` (largest seen `2.4e-15 D^2`); closed forms; invariances |
| Preconditions | Fifteen checked-build probes: clockwise, collinear, duplicate two-point input and coordinate bound for `ConvexCalipers` and for each quadratic rectangle, a zero fraction denominator, and the `farthestPair` and `farthestPairNaive` coordinate bounds; each was checked by hand to stop on its `calipers_detail::hull` assertion | Expected assertion failure |
| Type domains (`static_assert`) | Once per full or stress run, 15 `-fsyntax-only` compiles: `ConvexCalipers`, both quadratic rectangles, `farthestPair` and `farthestPairNaive` compile for `Point2<lng>` and `Point2<int8_t>` and fail their `static_assert` for `Point2<double>` (unsigned types already fail `Point2`'s own) | Compiler verdict |
| Scale | Strict parabola with 10,001 vertices (full), every query, linear antipodal output bound | Same oracles |

## Commands and Results

2026-12-23 (SUP35, last part), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The runs were stages of the final checks of that part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results). The counts, the extraction and the library-wide stages are those of the final checks of 2026-12-21.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 1,202,303 checks per configuration, 3 configurations, 17 assertion probes, the Lite forms on the same inputs; peak 344 MB |
| full, GCC 14.4.1 | PASS, the same; peak 360 MB |
| stress, one round | PASS; peak 611 MB |
| stress, 2026-12-21 | PASS, 57,146,807 checks per configuration; peak 586 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (657 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-23, header blob `8b084db385c6`; `05-testing.md`, Coverage), the stage `007-rotatingcalipers coverage` of the run above:

Coverage run (2026-12-23, lite blob `dce2e0dd10e2`), the same stage, for `007-rotatingcalipers_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 201 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 108 lines, 1 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/007-rotatingcalipers_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 117 branches, 12 with an outcome never taken; Lite: 68 branches, 3 with an outcome never taken
```

- Branch outcomes never taken: the failure paths of the assertions on lines 44, 58, 61, 65, 180 and 276, and in the Lite form 87 and 107; and the four bound tests of `calipers_detail::bounded` at line 54, which only assertions call, so each false outcome is an assertion's failure path.
- Two more outcomes no input of the domain reaches:
  - the tie-break `pair{i, j} < ...` of `diameter` (line 141, and line 76 of the Lite form): `antipodalPairs` emits its pairs in strictly increasing `(i, j)` order, since for each `i` the scan keeps only `j > i`, the walk from `opposite[i - 1]` to `opposite[i]` that wraps past `n - 1` ends below `i`, and the last pair takes `opposite[i] + 1`, so a later pair of equal length is never smaller;
  - `u < 0` in `minimumAreaParallelogramApprox`'s comparison (line 175): the support list is antipodally symmetric and the walk keeps `q[j].dir` strictly after `q[i].dir` and before its opposite direction, so `u = cross(q[i].dir, q[j].dir)` is never negative; filed on GE02 to remove the dead branch.
- Lite form: line 14 (`PLite`'s `/`) runs in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `7aa7e677c09e`, base blob `8b084db385c6`): identical against bd2cea294ab8, 3 builds, 1157 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `1d9f7de39703`, base blob `dce2e0dd10e2`): identical against bd2cea294ab8, 3 builds, 1157 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Is the Linear Parallelogram Search Faster Than All Edge Pairs?

2026-11-14 (`/finish GE02`, experiment none), i9-11900H, GCC 16.2.1, peak 9 MB, checksum `2.00271e+12`. Other work ran beside it (load average 8.3 on 16 threads), so absolute times are about 1.8 times the unloaded 2026-10-07 medians; the ratios stayed within 3% of those except the largest.

The input is a strictly convex integer parabola, every point a hull vertex. Setup is timed separately, and a warmup precedes seven measurements; the table gives medians. The brute force checks every edge pair with the same exact comparator, and its objective is checked against the polar result.

| n | setup µs | polar µs | all edge pairs µs | brute / polar |
|---:|---:|---:|---:|---:|
| 32 | 4.082 | 7.733 | 5.513 | 0.71 |
| 128 | 11.625 | 30.698 | 83.540 | 2.72 |
| 512 | 22.414 | 128.546 | 1,430.06 | 11.12 |
| 2,048 | 78.931 | 632.975 | 22,347.6 | 35.31 |
| 8,192 | 352.874 | 3,089.91 | 360,641 | 116.72 |

```bash
g++ -std=gnu++20 -O2 -DNDEBUG '96-Local Testing/03-Geometry/007-rotatingcalipers_benchmark.cpp' -o '<scratchpad>/calipers-benchmark'
'<scratchpad>/calipers-benchmark'
```

**Conclusion:** The linear algorithm is kept at every size, without a second implementation or threshold. At `n = 32` the all-pairs brute force is faster by about 2 µs.

## Sources

Inspected on 2026-09-27, except where a date stands. The other papers CGAL cites were not read. The 2026-11-14 sweep's other decisions are in [00-notes.md](00-notes.md#ge02-re-audit-2026-11-14).

| Source | Use |
|---|---|
| [KACTL HullDiameter.h](https://github.com/kth-competitive-programming/kactl/blob/main/content/geometry/HullDiameter.h) | The strict hull contract and the `O(n)` antipodal scan. No code was copied. |
| CGAL `min_quadrilateral_2` [documentation](https://github.com/CGAL/cgal/blob/master/Bounding_volumes/doc/Bounding_volumes/CGAL/min_quadrilateral_2.h) and [implementation](https://github.com/CGAL/cgal/blob/master/Bounding_volumes/include/CGAL/min_quadrilateral_2.h) (`min_parallelogram_2`, lines 444–623) | The API contracts and linear claims. The polar reduction used here was derived independently. |
| Schwarz, Teich, Vainshtein, Welzl and Evans, SoCG 1995, read on 2026-11-22 ([ledger](00-sources.md#fetched-2026-11-22-source-check)) | The minimum parallelogram takes `O(n)`, and some optimal parallelogram has one side of each opposite pair flush with a polygon edge. The polar reduction yields the same fact, since its optimal normals are hull edge normals. The two-page abstract gives no proofs and scans a different characterization, so the argument above cannot be checked against it. |
| OI Wiki's calipers exercises (CF 1578F) | `expectedBoxAreaApprox`. |
| [00-sources.md](00-sources.md#fetched-2026-10-07-ge02-completeness-sweep) | The `farthestPair` sources. |
| `OLD/algorithms.cpp` and `OLD/[1] algorithms.cpp` | They contain no caliper code. |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, GE02, grab --find): 旋转卡壳, 旋转卡尺, 凸包直径, 平面最远点对, 最小矩形覆盖, 最小外接矩形, 凸包宽度, 对踵点, expected bounding box area, random rotation bounding box, Framing Pictures, 随机旋转包围盒期望面积, brute force farthest pair, all pairs diameter, 暴力最远点对.

## History

- 2026-09-27: original GE02, full suite (seed 20260927, 626,364 checks) passed on g++ 16; `farthestPair` missing, degenerate witnesses untested.
- 2026-10-07: re-audit, implemented `farthestPair`; 4 findings fixed; full suite, stress and benchmark passed on g++ 16; independent review reproduced every full count and probe and confirmed one package defect (in `006-circle.hpp`).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (OI Wiki page titles and common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed.
- 2026-11-14: GE02 re-audit (GE02, experiment none): added `expectedBoxAreaApprox` after the completeness sweep; the redundant initial maximum search of `rectangleApprox` and the parallelogram merge's opposite-direction clause removed; independent review: exact polar starts for `expectedBoxAreaApprox` (rounded angles of nearly parallel edges could tie) and a shorter comment; full on g++ and g++-14, stress, extraction and `02-integration.py --sanitizers` passed.
- 2026-11-15: `/finish GE02` (experiment none): added `farthestPairNaive` (user decision 2026-11-14, a Priority exception recorded in `omissions.md`), checked beside `farthestPair` on every cloud, with `int` and `int8_t` rounds and a bound probe; the coordinate check moved to `calipers_detail::bounded`; review fixes to stale counts and seeds in Commands; six type-domain compiles added; benchmark rerun; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: `/package GE02`, Limits recheck (experiment none): the items naming other rows' operations moved to Contracts (Ownership) and their provenance to Sources; Freeman–Shapira's rectangles are to be tried as lighter forms (user decision 2026-11-27, filed as a GE02 follow-up); independent review of the documents; no code or test change.
- 2026-11-27: `/package GE02` follow-ups (experiment none): added `minimumAreaRectangleApproxQuadratic` and `minimumPerimeterRectangleApproxQuadratic` (Freeman–Shapira, a Priority exception, user decision 2026-11-27) and moved the shared hull checks, degenerate box, rectangle builder and `ratioLess` into `calipers_detail`; the edge fields and `degenerateBox` on three or more points written into Contracts; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-27: tests added: the edge fields below three points, `degenerateBox` on a triangle, the six type-domain compiles of 2026-11-15.
- 2026-11-28: `/finish GE02` (experiment none): the independent review of the follow-up diff found no defect in this header; its kept forms entered `duplicates.md` (Keeps).
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 4,293 tokens identical), helpers under `protected:`, `<<` and the `debugView` hooks of `ConvexDiameter`, `ConvexWidthApprox`, `CaliperBoxApprox` and `ConvexCalipers` with the tester's printing test, and Contracts; and the Lite forms, tested through the same test functions, with the group `liteHead`. Two `@reviewer` passes over the folder's conversion, each on four headers, led to four changes here, the first an out-of-bounds read in the new Lite code: `minimumRectangleApprox` and `rectangleQuadraticLite` assert `n >= 3`, with two probes. The tester, which declared a stream `<<` for `lll` before the header, checks the literal texts `-1 -1 0`, `0 2 8000000000000000000` and `3 7 -1267650600228229401496703205376` of `ConvexDiameter`'s `<<`. The Lite file qualifies `std::get`, and the citation of the `lll` stream `<<` names the template's conversion. The tie-break of `diameter` stays although no input takes it (coverage record above). The session also added a farthest-pair case whose tied pair with smaller ids comes later in the Lite form's hull walk. Final checks passed on g++ and g++-14 (logs `~/.cache/cp-checks/SUP35-geo2` and, after that case, `SUP35-geo5`) with the coverage run.
- 2026-12-23: SUP35, last part: the `<<` of `ConvexDiameter` is a plain `friend` and takes its `lll` through the `<<` of `01-template.hpp`; the tester no longer declares one. Full suite passed on g++ and g++-14, stress passed, with extraction and the coverage run.
- 2026-12-26: SUP51 readability conversion: group labels and spacing in the header and its Lite form, and a new order of the Lite form's functions (only blocks moved: the quadratic rectangles before the farthest pairs), whose machine code stayed the same; this document got its Overview and its fixed shape. The coverage record names `minimumAreaParallelogramApprox`, not `minimumRectangleApprox`, for the branch that no input reaches. The first reader of the Overview read 79 items and failed five (the object `c`, `b.edges`, `dpoint`, and the word `false` in two calls), with all tasks right. The second read the changed items and failed none. After the review of the folder two items changed (what the assertion does not notice, and `degenerateBox` for three or more corners). One more reader read them and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
