# 016-circle_polygon.hpp

## Overview

This header works with one disk and one polygon that overlap. It finds the area that they share, and the parts of the disk's circle that run inside the polygon. The polygon may have dents and holes. All results are close to the exact values, but they are not exact. For a circle and single lines or segments, use [`006-circle.hpp`](006-circle.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Circle and disk:** a circle is only the curve. The disk is everything inside the curve, together with the curve.
- **Counterclockwise:** against the direction in which the hands of a clock turn. The corners (0, 0), (1, 0), (0, 1) stand in this order.
- **Ring:** a list of the corners of a polygon, in the order in which its border runs. The first corner does not stand again at the end.
- **Polygon with holes:** a list of rings. The first ring is the outer border and runs counterclockwise. Each other ring is the border of a hole and runs clockwise.
- **Radian:** a unit for angles. A full turn is `2 * pi` radians, which is about 6.2832.
- **Arc:** a piece of a circle between two of its points. It is given by the angles at which it begins and ends, in radians. The angle 0 points to the right, and angles grow counterclockwise.

### Which One to Use

This table shows the most common tasks, and the code for each. The part [Functions](#functions) lists everything in this header.

<table class="overview">
<tr><th>You Want To</th><th>Use</th></tr>
<tr><td>Find the area that a disk and a polygon share</td><td><code>diskPolygonAreaApprox(c, p)</code></td></tr>
<tr><td>Find this area for a polygon with holes</td><td><code>diskRingsAreaApprox(c, rings)</code></td></tr>
<tr><td>Find the parts of a circle that run inside a polygon</td><td><code>circleArcsInPolygonApprox(c, p)</code></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/016-circle_polygon.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12, and `≈` marks a rounded result.

```cpp
// Make a disk with the centre (0, 0) and the radius 5, and a rectangle that is 8 wide and 20 high.
CircleApprox c({0, 0}, 5);
vector<point> p = {{0, -10}, {8, -10}, {8, 10}, {0, 10}};

// Find the area that both share. It is the right half of the disk.
diskPolygonAreaApprox(c, p);                            // ≈ 39.2699

// Cut a square with the side 2 out of the rectangle. The corners of a hole run clockwise.
vector<vector<point>> rings = {p, {{1, 0}, {1, 2}, {3, 2}, {3, 0}}};
diskRingsAreaApprox(c, rings);                          // ≈ 35.2699

// Find the area that the disk shares with the triangle of the centre, (3, 0), and (0, 4).
diskTriangleAreaApprox(c, point{3, 0}, point{0, 4});    // ≈ 6

// Swap the last two corners. They now run clockwise, so the area is negative.
diskTriangleAreaApprox(c, point{0, 4}, point{3, 0});    // ≈ -6

// Find the parts of the circle inside the rectangle. It is one arc, from the bottom to the top.
auto arcs = circleArcsInPolygonApprox(c, p);
arcs.size();                                            // = 1
arcs[0].first;                                          // ≈ -1.5708
arcs[0].second;                                         // ≈ 1.5708

// Multiply the size of the angle by the radius. This is the length of the arc.
(arcs[0].second - arcs[0].first) * c.r;                 // ≈ 15.708
```

### Good to Know

The most important points come first.

- **Order of corners:** the area is negative if the corners run clockwise. So a hole takes its area away. Use `std::abs` if you do not know the order of a single ring.
- **Radius 0:** `circleArcsInPolygonApprox` needs a radius greater than 0. Otherwise the program stops at an `assert`. The areas are 0 for the radius 0.
- **Rounding:** the numbers are rounded, so never compare a result with `==`. If the circle almost touches a side, a very short arc can be missing, or an arc can be cut in two.
- **Exact touching:** touching is found without mistakes if all numbers are whole and small. The radius and all distances to the centre in `x` and in `y` may be at most `2^14`.
- **Full circle:** a circle that lies inside the polygon gives a single arc from `-pi` to `pi`. A circle outside gives an empty list.
- **Reading an arc:** an arc begins at an angle from `-pi` up to, but not including, `pi`. Its end can be greater than `pi`, because the end is always greater than the beginning.
- **Touching points:** a point where the circle only touches the border does not cut an arc in two.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.

**Symbols in the Last Column:**

- ***n*:** the number of corners, in all rings together
- ***r*:** the number of rings

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="6786f688"><td><code>diskTriangleAreaApprox(c, a, b)</code><br><code class="more">long double</code></td><td>The area that the disk shares with the triangle of its centre, <code>a</code>, and <code>b</code><br>Negative if the centre, <code>a</code>, and <code>b</code> stand in clockwise order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f6362034"><td><code>diskPolygonAreaApprox(c, p)</code><br><code class="more">long double</code></td><td>The area that the disk shares with the polygon<br>Negative if the corners stand in clockwise order</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e914fe80"><td><code>diskRingsAreaApprox(c, rings)</code><br><code class="more">long double</code></td><td>The area that the disk shares with a polygon with holes</td><td class=time>O(<i>n</i> + <i>r</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e539ea1a"><td><code>circleArcsInPolygonApprox(c, p)</code><br><code class="more">vector&lt;pair&lt;long double, long double&gt;&gt;</code></td><td>The arcs of the circle inside the polygon, sorted, each as <code>{begin, end}</code> in radians<br><code>p</code> can also be a list of rings<br>An empty list if no part of the circle is inside</td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `016-circle_polygon_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take the centre `c` and the radius `r` as two arguments. Points have the type `PLite<long double>`, which is part of the code that you copy. The forms do not check the radius.

```cpp
// Find the area that the disk with the centre (0, 0) and the radius 5 shares with a rectangle.
vector<PLite<long double>> p = {{0, -10}, {8, -10}, {8, 10}, {0, 10}};
diskPolygonAreaApproxLite(PLite<long double>{0, 0}, 5.0L, p);    // ≈ 39.2699
```

**Lines** counts all the code that one call needs, without blank lines. The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="aa243c0f"><td><code>diskTriangleAreaApproxLite(c, r, a, b)</code></td><td>Works in the same way</td><td class=time>27</td></tr>
<tr data-seen="f40795a0"><td><code>diskPolygonAreaApproxLite(c, r, p)</code></td><td>Works in the same way</td><td class=time>30</td></tr>
<tr data-seen="3b10872b"><td><code>diskRingsAreaApproxLite(c, r, rings)</code></td><td>Works in the same way</td><td class=time>36</td></tr>
<tr data-seen="7b9fe027"><td><code>circleArcsInPolygonApproxLite(c, r, rings)</code><br><code>circleArcsInPolygonApproxLite(c, r, p)</code></td><td>Works in the same way</td><td class=time>72</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`016-circle_polygon.hpp`](<../016-circle_polygon.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `cross`" means every step in the row of `cross`. That row also links its file.
4. "In `circle_polygon_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace circle_polygon_detail {
    // Paste the pieces here, such as `fan`.
} // namespace circle_polygon_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="6">Shared Pieces</th><td><code>cross</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span></li><li><code>cross</code> <span class="more">84–86, 106–108</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>norm2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span></li><li><code>norm2</code> <span class="more">110</span></li></ol></td></tr>
<tr><td><code>orient</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>cross</code></li><li>In <code>geometry_detail</code>: <code>sign</code> <span class="more">6</span></li><li><code>orient</code> <span class="more">117–119</span></li></ol></td></tr>
<tr><td><code>polygonWinding</code><br>in <a href="../../03-Geometry/003-polygon.hpp"><code>03-Geometry/003-polygon.hpp</code></a></td><td><ol><li>All of <code>orient</code></li><li><code>WindingResult</code> <span class="more">82–88</span></li><li><code>polygonWinding</code> <span class="more">92–111</span></li></ol></td></tr>
<tr><td><code>CircleApprox</code><br>in <a href="../../03-Geometry/006-circle.hpp"><code>03-Geometry/006-circle.hpp</code></a></td><td><ol><li>All of <code>dpoint</code></li><li>In <code>circle_detail</code>: <code>valid</code> <span class="more">6</span>, <code>tolerance</code> <span class="more">7</span>, <code>length</code> <span class="more">8</span>, <code>angleMinusSin</code> <span class="more">10–13</span></li><li><code>CircleApprox</code> <span class="more">17–45</span></li></ol></td></tr>
<tr><th rowspan="4">This File</th><td><code>diskTriangleAreaApprox</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>norm2</code></li><li>All of <code>CircleApprox</code></li><li>In <code>circle_polygon_detail</code>: <code>fan</code> <span class="more">9–18</span></li><li><code>diskTriangleAreaApprox</code> <span class="more">39–40</span></li></ol></td></tr>
<tr><td><code>diskPolygonAreaApprox</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>norm2</code></li><li>All of <code>CircleApprox</code></li><li>In <code>circle_polygon_detail</code>: <code>fan</code> <span class="more">9–18</span>, <code>edges</code> <span class="more">21–25</span></li><li><code>diskPolygonAreaApprox</code> <span class="more">44–47</span></li></ol></td></tr>
<tr><td><code>diskRingsAreaApprox</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>norm2</code></li><li>All of <code>CircleApprox</code></li><li>In <code>circle_polygon_detail</code>: <code>fan</code> <span class="more">9–18</span>, <code>edges</code> <span class="more">21–25</span></li><li><code>diskPolygonAreaApprox</code> <span class="more">44–47</span></li><li><code>diskRingsAreaApprox</code> <span class="more">51–54</span></li></ol></td></tr>
<tr><td><code>circleArcsInPolygonApprox</code></td><td><ol><li>All of <code>norm2</code></li><li>All of <code>polygonWinding</code></li><li>All of <code>CircleApprox</code></li><li>In <code>circle_polygon_detail</code>: <code>edges</code> <span class="more">21–25</span>, <code>approx</code> <span class="more">27–34</span></li><li><code>circleArcsInPolygonApprox</code> <span class="more">58–100</span></li></ol></td></tr>
<tr><th rowspan="5">Lite File</th><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li></ol></td></tr>
<tr><td><code>diskTriangleAreaApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>diskFanLite</code> <span class="more">26–35</span></li><li><code>diskTriangleAreaApproxLite</code> <span class="more">39</span></li></ol></td></tr>
<tr><td><code>diskPolygonAreaApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>diskFanLite</code> <span class="more">26–35</span></li><li><code>diskPolygonAreaApproxLite</code> <span class="more">43–46</span></li></ol></td></tr>
<tr><td><code>diskRingsAreaApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>diskFanLite</code> <span class="more">26–35</span>, <code>diskPolygonAreaApproxLite</code> <span class="more">43–46</span></li><li><code>diskRingsAreaApproxLite</code> <span class="more">50–53</span></li></ol></td></tr>
<tr><td><code>circleArcsInPolygonApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>circleWindingLite</code> <span class="more">59–66</span></li><li><code>circleArcsInPolygonApproxLite</code> <span class="more">70–117</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package GE24. Every operation of the row has a test.

- The arcs replace the planned name `circleBoundaryArcsInPolygon`: the naming policy marks rounded `long double` angles, so it is `circleArcsInPolygonApprox`.
- A region-valued disk intersected with a polygon (arcs plus segments) belongs to row 30 or a CGAL-style circle-segment boolean, not to this row.
- Unions of circles belong to row 23.
- The perimeter of a polygon inside a disk and the listing of circle–polygon intersection points are `006-circle` `circleSegmentIntersectionApprox` applied per edge.

### Numeric Policy

- Every operation is approximate. It takes a `CircleApprox` (finite center, radius `r >= 0`) and integral or floating polygon points, and computes in ordinary rounded `long double` with computed signs, no hidden epsilon and no certified bound; the GE02 policy in [00-notes.md](00-notes.md#rows-0508-ge02) applies.
- The two topological decisions in `circleArcsInPolygonApprox` use exact equality: a vertex lies on the circle when `norm2(v - c) == r * r`, and a tangency is `r^2 * |d|^2 - cross^2 == 0`.
- Both quantities are exact in `long double` (all products below `2^64`) when the center, the radius and the vertices are integers, `r <= 2^14` and every coordinate differs from the center by at most `2^14`; touches are then classified exactly.
- Elsewhere touches and near-tangent crossings are computed classifications; for example, the reviewer's case at `r = 484968289` misses a true `2.9e-10` rad arc.

### Violated Preconditions

- The constructor of `CircleApprox` asserts a finite center and `r >= 0`, and `circleArcsInPolygonApprox` asserts `r > 0`.
- Rings are not checked: any closed walk has a winding-weighted result, and a ring has no repeated closing vertex.

### diskTriangleAreaApprox

- **Result:** The signed area of the disk intersected with the triangle `(c.c, a, b)`: positive when `c.c, a, b` turn CCW, zero for a degenerate triangle or `r = 0`.
- **Cost:** `O(1)`.
- **Algorithm:** On each edge the segment is clipped to the chord interval `[m - s, m + s]` of its line through the disk. The result sums circular-sector terms `r^2 / 2 * atan2(cross, dot)` on the outer parts and the triangle term `cross(u, v) / 2` on the inner chord.

### diskPolygonAreaApprox, diskRingsAreaApprox

- **Input:** Polygon rings (the 003-polygon convention), not annuli: a closed walk without a repeated closing vertex, or several.
- **Result:**
  - `diskPolygonAreaApprox(c, ring)` is the signed area: positive for a CCW simple ring, negative for a CW one, and for any closed walk the winding-weighted area inside the disk.
  - `diskRingsAreaApprox(c, rings)` sums the rings, so `{outer CCW, holes CW}` gives the area of the disk intersected with the polygon with holes.
- **Cost:** `O(n + r)`, `r` the number of rings.
- **Algorithm:** The fan terms of `diskTriangleAreaApprox` summed over the edges.

### circleArcsInPolygonApprox

- **Input:** A polygon as a ring or as rings, nonzero winding counting as inside (consistent with `polygonContains`), and `r > 0`.
- **Result:**
  - The circle's arcs inside the polygon as CCW angle pairs `(begin, end)` about `c.c`, with `begin` in `[-π, π)` and `begin < end <= begin + 2π`, sorted by `begin` and disjoint.
  - Touching points do not split an arc. A circle entirely inside gives `{(-π, π)}`, one entirely outside no arcs.
  - Arcs carry the original event angles; only a `begin` of exactly π is shifted to −π.
  - Near-degenerate rounded inputs can split or join an arc across a gap of about `1e-19` rad. The same happens when two edges cross the circle at one point that is not a shared vertex, for example rings crossing each other on the circle. By the numeric policy no epsilon merges such events.
  - A single simple integral ring within the exact range of the Numeric Policy produces no slivers, and the tests check that.
- **Cost:** `O(n * log(n))` time, `O(n)` memory.
- **Algorithm:**
  - Each crossing contributes an event, a winding step of ±1 by the sign of `dot(edge direction, crossing - c.c)`. The number of crossings on an edge comes from its endpoint statuses (inside, on, outside), each computed once per vertex, so adjacent edges always agree.
  - A vertex on the circle counts as inside a radius `r + ε` circle; edges leaving or arriving tangentially there produce a step at the vertex.
  - An outside-outside edge crosses twice exactly when its closest point lies inside the segment and the discriminant is positive. Roots are clamped to the segment and used only for angles.
  - Touches (on-circle vertices and tangencies) add zero steps, which keeps the reference angle, the midpoint of the largest gap between event angles, off the boundary.
  - A single `polygonWinding` query there seeds the sweep, which runs counterclockwise from the reference angle; an arc open at that angle closes last and takes the begin of the last opening.

### Lite Forms

`016-circle_polygon_lite.hpp` (`03-cpp.md`, Lite Forms) holds the forms over the folder's `PLite<T>` (`00-notes.md`, Lite Forms).

- All forms: a circle is its center `PLite<T> c` and radius `T r`, since the file cannot include `006-circle.hpp`. `T` is floating and every value is computed in `T` by the header's expressions in the header's order. So for `T = long double` (the header computes in `long double`) each form returns the header's value bit for bit, which the tests require through every exact comparison of the suite.
- `diskTriangleAreaApproxLite`, `diskPolygonAreaApproxLite`, `diskRingsAreaApproxLite`: grab prints them in 30, 33 and 40 lines, with the helper `diskFanLite` (the header's `fan`).
- `circleArcsInPolygonApproxLite` (ring and rings): 74 lines with what it uses. Its helper `circleWindingLite` replaces the call of `polygonWinding` at the reference point: the same crossing rule, without the boundary test, which the reference point avoids, as it lies inside the largest gap between event angles.
- Left out: the radius assertions (`CircleApprox`'s `r >= 0` and finite center, the arcs' `r > 0`), which keep no memory access in bounds; at `r = 0` the arcs form returns the whole circle `(-pi, pi)` when the centre lies inside the rings and no arc when it lies outside them.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header or its Lite file, with what it protects.

- `circle_polygon_detail::fan`: the signed area of the disk intersected with one fan triangle.
  - Guard, `if (dd == 0 || r == 0) { return 0; }`: a degenerate fan (`a = b`, so `d = 0`) or a zero radius returns 0 at once. Without it the general path returns the same value. With `d = 0` the cross `h` is 0, so `g = 0` and the sector `sector(a, a) = 0` is returned (the quotient `m = 0 / 0` is computed but never read). With `r = 0` both `g = -h^2 <= 0` and the sector's factor `r^2 = 0` give 0 (possibly `-0`, which compares equal).
  - What it is for: it keeps the not-a-number `m` out of the computation and the shortcut out of the reader's doubt, and every test passes without it.
- `diskFanLite`: the same in the Lite file.
  - Guard, `if (dd == 0 || r == 0) { return 0; }`: as in `circle_polygon_detail::fan`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/016-circle_polygon_tester.py` provides quick, full and stress modes in the optimized, checked and ASan/UBSan configurations, with two assertion probes (zero radius for arcs, negative radius).

- **Area Oracle:** polar integration about the center. For a ray at angle `t`, the winding intervals come from walking the edge crossings in from infinity, and the integrand is the winding-weighted `sum w * (min(s2, r)^2 - min(s1, r)^2) / 2`, the signed area the contract specifies, overlapping rings included.
  - The integral runs over pieces between vertex angles and crossing angles found by the verified `006-circle` `circleSegmentIntersectionApprox`. Tolerance `1e-13 * scale^2`.
  - Each piece gets adaptive bisection with 16-point Gauss–Legendre, needed because edges passing near the center make the integrand nearly singular: a fixed-rule version was 4e-4 off on such a case, where the header agreed with a 2·10⁷-sample midpoint sum to 1.6e-13.
- **Arc Oracle:** membership by `polygonContains` at midpoints between consecutive breakpoints. Both lists are tidied before comparison: slivers and hairline gaps under `1e-12` rad are dropped, and comparison is modulo the ±π branch cut. Endpoints must then agree within `1e-12`. Integral inputs must already be free of slivers.

| Operation | Test | Oracle |
|---|---|---|
| `diskTriangleAreaApprox` | Random fans with the center at a vertex, including zero radius and degenerate triangles; antisymmetry under `a <-> b` | Polar integration |
| `diskPolygonAreaApprox` | Inscribed (π) and circumscribed (4) circles of a square; zero radius; disjoint; clockwise negative; empty; random simple polygons with integral and real circles; Pythagorean polygons with vertices on the circle | Exact values, polar integration |
| `diskRingsAreaApprox` | A square hole inside a disk (`9π - 4`); fixed and random holes | Exact value, sum of rings, polar integration |
| `circleArcsInPolygonApprox` | Full circle; outside; the tangent sides of the rectangle `[-5, 5] x [-3, 3]` with `r = 5` (exact `asin(0.6)` arcs); a box inscribed in the circle; a diamond, a star and a triangle touching at vertices; a wedge from the center; a near-degenerate `r = sqrt(2)` hole; a diamond hole touching the circle from inside (full arc); two rings crossing on the circle at (3, 4); random and Pythagorean cases; ring equals rings; a 200,000-vertex star with one arc per spike | Midpoint membership, exact values |
| Lite forms: all four, the arcs form for a ring and for rings | The `lite` pass: `main` runs `suite` a second time from the same seed with `lite` set, so `triangleAreaOf`, `polygonAreaOf`, `ringsAreaOf` and `arcsOf` call the forms on `long double` points; every phase above, its exact comparisons included | The same oracles |
| The Lite point type `PLite`: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` | Hand-computed literals |

## Commands and Results

2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The runs are the last of the final checks of the 8 converted headers of this folder (logs `~/.cache/cp-checks/SUP35-geo4`, the stress round `~/.cache/cp-checks/SUP35-geo5`), and every stage of this header passed.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 242,447 checks per configuration, 3 configurations, 2 assertion probes, the Lite forms on the same inputs; peak 1179 MB |
| full, GCC 14.4.1 | PASS, the same; peak 1162 MB |
| quick, seed 1, 2026-12-25 | PASS, 2 configurations, 2 assertion probes; peak 959 MB |
| stress | PASS, 1,808,586 checks per configuration; peak 137 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (657 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `e2a5144a4f54`; `05-testing.md`, Coverage), the stage `016-circle_polygon coverage` of the run above:

Coverage run (2026-12-21, lite blob `37fe8d3403f9`), the same stage, for `016-circle_polygon_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 75 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 83 lines, 4 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/016-circle_polygon_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 48 branches, 2 with an outcome never taken; Lite: 56 branches, none
```

- Branch outcomes never taken: the failure paths of the assertions on lines 22 and 60.
- Lite form: lines 10, 14, 15 and 16 (`PLite`'s fields, `/`, `==` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `05dca74a555d`, base blob `e2a5144a4f54`): identical against bd2cea294ab8, 3 builds, 978 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `a506828908f8`, base blob `37fe8d3403f9`): identical against bd2cea294ab8, 3 builds, 978 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Is a Benchmark Needed?

2026-10-11, no timed run. The areas are `O(n)` and the arc sweep is one sort.

**Conclusion:** None required.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#fetched-2026-10-10-ge03ge24ge25-completeness-sweep).

| Source | Use |
|---|---|
| [KACTL `CirclePolygonIntersection.h`](https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/geometry/CirclePolygonIntersection.h) | The edge-by-edge fan decomposition with chord clipping. |
| [ei1333 `geometry/common_area_cp.hpp`](https://ei1333.github.io/library/geometry/common_area_cp.hpp) (verified on AOJ CGL_7_H) and tko919 `Geometry/geometry.hpp` | The same decomposition. |
| [AOJ CGL_7_H](https://judge.u-aizu.ac.jp/onlinejudge/description.jsp?id=CGL_7_H) | Problem domain (CCW, not necessarily convex). |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 圆与多边形面积交, 圆与三角形面积交, 圆与多边形交.

## History

- 2026-10-11: first implementation (GE24). Independent review: three findings fixed (exactness range of touch classification narrowed, sliver claim limited to single simple rings, a two-line body comment).
- 2026-10-12: GE01 prune migrated `onSegment` call sites in the tester; full suite passed ([002-line_segment.md](002-line_segment.md)).
- 2026-11-06: SUP22 `/finish` (user decision 2026-11-06, `03-cpp.md`, Headers): template parameters taking a library type default to it (`template<typename Polygon = vector<point>>`), so `grab` of a function brings that type and calls deduce as before; `01-run.py --filter 03-Geometry` quick, full and `CXX=g++-14` full and `02-integration.py` passed.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; inputs and checks unchanged; library-wide runs passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 1,683 tokens identical) and Contracts; no struct, so no access labels or printing; and the Lite forms, tested through the same test functions. Two `@reviewer` passes over the folder's conversion, each on four headers, led to three changes here. The domain and result lines of the Lite forms say what each computes (the signed area of the disk intersected with the triangle, not a reference to the header), and the header's result lines say "intersected with". Lite Forms above states what the arcs form returns at `r = 0`. The tester's Lite pass requires each form's result to equal the header's bit for bit beside the oracles. The session then added a case with a repeated vertex, on and off the circle, which must change no arc and no area; it reaches the zero-length edge of `circle_polygon_detail::fan` and of `diskFanLite`, whose test now carries `// guard`. The final checks ran four times (logs `SUP35-geo2` to `SUP35-geo5`): GCC 16 rejected the new case's `vector::insert` with a false `-Warray-bounds` error under `-Werror`, so it builds the list in a loop. The stress limit per compile and run was raised from 720 s to 1,500 s: the Lite pass runs the whole suite a second time, and with three other sessions' runs beside it the checked build passed 720 s in stress and the sanitized build ran 574 s.
- 2026-12-26: SUP51 readability conversion: spacing in the header, group labels in its Lite form, whose machine code stayed the same; this document got its Overview and its fixed shape. The note that the probe passes predate the runner fix of 2026-11-12 is gone, since the quick run of 2026-12-25 passed both probes. The first reader of the Overview read 44 items and failed none, with all tasks right; it replaced a reader that called a planted mistake clear. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
