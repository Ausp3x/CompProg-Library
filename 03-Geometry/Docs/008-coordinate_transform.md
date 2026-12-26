# 008-coordinate_transform.hpp

## Overview

This header moves, turns, stretches, and mirrors points. Such a change is stored as an object, called a map, that you can use for as many points as you like. Two maps can be joined into one, and most maps can be undone. `Affine2Approx` works with decimal numbers, and its results are rounded. `Affine2` works with fractions, and its results are exact. If you only want to turn one point, `rotateApprox` does it in one call. For adding points, multiplying them, and measuring angles, use [`001-point.hpp`](001-point.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Map:** here, a rule that gives every point of the plane a new place. Points of one line land on one line again, or all on one point. The exact name is affine map.
- **Image:** the place where a map puts a point, or the line on which it puts the points of a line.
- **Vector:** a pair (x, y) that says how far to go from a point, not where the point is. Moving everything does not change a vector.
- **Projection onto a line:** the map that puts every point on the point of the line that is closest to it.
- **Reflection in a line:** the map that mirrors every point at the line.
- **Similarity:** here, a map that turns, moves, and makes everything larger or smaller by the same factor. It never mirrors.
- **Determinant:** the number by which a map multiplies areas. It is negative if the map mirrors, and 0 if the map puts all points on one line or on one point.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the map that puts two points on two other points</td><td><code>Affine2Approx::similarity(p, q, u, v)</code></td><td class=mid><a href="#affine2approx-construction">Affine2Approx: Construction</a></td></tr>
<tr><td>Move, turn, stretch, or mirror many points in the same way</td><td><code>f.applyPoint(p)</code></td><td class=mid><a href="#affine2approx-queries">Affine2Approx: Queries</a></td></tr>
<tr><td>Undo a map</td><td><code>f.inverse(out)</code></td><td class=mid><a href="#affine2approx-queries">Affine2Approx: Queries</a></td></tr>
<tr><td>Join two maps into a single one that does <code>g</code> first and then <code>f</code></td><td><code>f * g</code></td><td class=mid><a href="#affine2approx-operators">Affine2Approx: Operators</a></td></tr>
<tr><td>Turn one point around another point</td><td><code>rotateApprox(p, angle, center)</code></td><td class=mid><a href="#approximate-maps">Approximate Maps</a></td></tr>
<tr><td>Get exact results for points with whole coordinates or fractions</td><td><code>e.applyPoint(p)</code></td><td class=mid><a href="#affine2-applying-the-map">Affine2: Applying the Map</a></td></tr>
<tr><td>Find out whether a map only turns, or only mirrors</td><td><code>e.isRotation()</code><br><code>e.isReflection()</code></td><td class=mid><a href="#affine2-kind-of-map">Affine2: Kind of Map</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/008-coordinate_transform.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12, and `≈` marks a rounded result. The first block makes what the other blocks use.

#### Affine2Approx: Construction

```cpp
// Make the map that moves every point by 5 to the right and by 1 up.
Affine2Approx f = Affine2Approx::translation({5, 1});
f.applyPoint({2, 3});    // = [x: 7, y: 4]

// Make the same map with exact fractions. The examples of Affine2 below use it.
Affine2<> e = Affine2<>::translation({5, 1});
```

```cpp
// Stretch by 2 from left to right, and by 3 from bottom to top. The point (0, 0) stays there.
Affine2Approx::scaling(2, 3).applyPoint({1, 1});                 // = [x: 2, y: 3]

// Turn by a quarter counterclockwise around (1, 1). In radians, a quarter turn is pi / 2.
Affine2Approx turn = Affine2Approx::rotation(std::acos(-1.0L) / 2, {1, 1});
turn.applyPoint({2, 1}).x;                                       // ≈ 1
turn.applyPoint({2, 1}).y;                                       // ≈ 2

// Put a point on the line through (0, 0) and (1, 0), and mirror a point at this line.
Affine2Approx::projection({0, 0}, {1, 0}).applyPoint({2, 3});    // = [x: 2, y: 0]
Affine2Approx::reflection({0, 0}, {1, 0}).applyPoint({2, 3});    // = [x: 2, y: -3]

// Find the similarity that puts (0, 0) on (1, 1), and (1, 0) on (1, 3).
Affine2Approx s = Affine2Approx::similarity({0, 0}, {1, 0}, {1, 1}, {1, 3});
s.applyPoint({2, 0});                                            // = [x: 1, y: 5]

// Read the numbers of the map. It puts (x, y) on (a * x + b * y + t.x, c * x + d * y + t.y).
f.a;                                                             // = 1
f.b;                                                             // = 0
f.c;                                                             // = 0
f.d;                                                             // = 1
f.t;                                                             // = [x: 5, y: 1]
```

#### Affine2Approx: Queries

```cpp
// Use the map on a vector. It does not change, because the map only moves things.
f.applyVector({2, 3});            // = [x: 2, y: 3]

// Find the image of a direction. The result always has the length 1.
f.applyDirection({0, 7});         // = [x: 0, y: 1]

// Move the segment from (0, 0) to (2, 0). A dpoint is a point with decimal coordinates.
array<dpoint, 2> s = {dpoint{0, 0}, dpoint{2, 0}};
f.applyLinear(s)[0];              // = [x: 5, y: 1]
f.applyLinear(s)[1];              // = [x: 7, y: 1]

// Move the line x = 2. The three numbers are a, b, and c of the line a * x + b * y = c.
array<long double, 3> line = {1, 0, 2}, image;
f.applyLine(line, image);         // = true
image;                            // = {1, 0, 7}

// Move the point (4 / 2, 6 / 2), which is written with the common denominator 2.
f.applyHomogeneous({4, 6, 2});    // = [x: 14, y: 8, z: 2]

// Ask for the determinant and its sign. The sign 1 means that the map does not mirror.
f.determinant();                  // = 1
f.orientation();                  // = 1

// Find the map that undoes `f`.
Affine2Approx back;
f.inverse(back);                  // = true
back.applyPoint({7, 4});          // = [x: 2, y: 3]
```

#### Affine2Approx: Operators

```cpp
// Join two maps. The right one comes first, so this mirrors at the x-axis and then moves.
Affine2Approx g = Affine2Approx::scaling(1, -1);
(f * g).applyPoint({2, 3});    // = [x: 7, y: -2]

// Compare two maps.
f == g;                        // = false
```

#### Approximate Maps

```cpp
// Turn the point (2, 1) by a quarter counterclockwise around (1, 1).
dpoint p = rotateApprox({2, 1}, std::acos(-1.0L) / 2, {1, 1});
p.y;                              // ≈ 2

// Divide the coordinates 4 and 6 by their common denominator 2.
dpoint q;
cartesianApprox({4, 6, 2}, q);    // = true
q;                                // = [x: 2, y: 3]
```

#### Affine2: Construction

```cpp
// Turn around (0, 0) by the angle whose cosine is 3/5 and whose sine is 4/5.
using Q = Rational<lll>;
Affine2<> r = Affine2<>::rotation(Q(3, 5), Q(4, 5));
r.applyPoint({5, 0});                                                        // = {3, 4}

// Make other maps in the same way as above.
Affine2<>::scaling(2, 3).applyPoint({1, 1});                                 // = {2, 3}
Affine2<>::projection({0, 0}, {1, 1}).applyPoint({1, 0});                    // = {1/2, 1/2}
Affine2<>::reflection({0, 0}, {1, 1}).applyPoint({1, 0});                    // = {0, 1}
Affine2<>::similarity({0, 0}, {1, 0}, {1, 1}, {1, 3}).applyPoint({2, 0});    // = {1, 5}

// Read the numbers of the map. It puts (x, y) on (a * x + b * y + tx, c * x + d * y + ty).
r.a;                                                                         // = 3/5
r.b;                                                                         // = -4/5
r.c;                                                                         // = 4/5
r.d;                                                                         // = 3/5
r.tx;                                                                        // = 0
r.ty;                                                                        // = 0
```

#### Affine2: Applying the Map

```cpp
// Use the map on a point and on a vector. The coordinates can be fractions.
e.applyPoint({Rational<lll>(1, 2), 3});    // = {11/2, 4}
e.applyVector({2, 3});                     // = {2, 3}

// Move the segment from (0, 0) to (2, 0).
array<array<Rational<lll>, 2>, 2> s;
s[1] = {2, 0};
e.applyLinear(s);                          // = {{5, 1}, {7, 1}}

// Move the line x = 2. The three numbers are a, b, and c of the line a * x + b * y = c.
array<Rational<lll>, 3> line = {1, 0, 2}, image;
e.applyLine(line, image);                  // = true
image;                                     // = {1, 0, 7}
```

#### Affine2: Determinant and Inverse

```cpp
// Find the determinant, and the map that undoes `e`.
e.determinant();            // = 1
Affine2<> back;
e.inverse(back);            // = true
back.applyPoint({7, 4});    // = {2, 3}
```

#### Affine2: Kind of Map

```cpp
// Ask what `e` is. It moves all points, so it is a translation. It is also a similarity.
e.isTranslation();    // = true
e.isSimilarity();     // = true
e.isScaling();        // = false
e.isRotation();       // = false
e.isProjection();     // = false
e.isReflection();     // = false
```

#### Affine2: Operators

```cpp
// Mirror at the x-axis, and then move. The right map comes first.
Affine2<> m = Affine2<>::reflection({0, 0}, {1, 0});
(e * m).applyPoint({2, 3});    // = {7, -2}

// Compare two maps. Mirroring twice changes nothing, as the map without arguments does.
m * m == Affine2<>();          // = true
```

### Good to Know

The most important points come first.

- **Order:** in `f * g`, the right map `g` comes first. The other order usually gives another map.
- **Angles:** angles are in radians, and a positive angle turns counterclockwise. For degrees, multiply by pi and divide by 180.
- **Rounding:** `Affine2Approx` rounds, so the comparison `f == g` of two maps that should be equal is often `false`. Compare maps of the type `Affine2` instead.
- **Exact turns:** an `Affine2` can turn only by an angle whose cosine and sine are both fractions, such as 3/5 and 4/5. If the sum of their squares is not 1, the program stops at an `assert`.
- **Large numbers:** `Affine2` works with `Rational<lll>`. If a number gets too large for it, the program stops at an `assert`. Then include `01-Core/09-infint.hpp` and use `Affine2<Rational<InfInt>>`, whose whole numbers can be as large as you need.
- **No inverse:** if the determinant is 0, nothing can undo the map. Then `inverse` and `applyLine` return `false` and do not change `out`.
- **Equal points:** projections, reflections, and similarities need two different points `p` and `q`. Otherwise the program stops at an `assert`.
- **Printing:** `cout << f` writes the six numbers `a`, `b`, `c`, `d`, `t.x`, and `t.y`, separated by spaces.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`R`:** the type of the numbers in an exact map, `Rational<lll>` if you leave it out. The times count each calculation with two such numbers as one step.

**`Affine2Approx`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="8f76a7ac"><th rowspan="9">Construction</th><td><code>Affine2Approx f</code></td><td>A map that leaves every point in its place<br><span class="more">Use it for decimal coordinates and for any angle</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b5292f38"><td><code>f.a</code><br><code>f.b</code><br><code>f.c</code><br><code>f.d</code><br><code class="more">long double</code></td><td>Four of the numbers of the map<br>The image of (x, y) is (a * x + b * y + t.x, c * x + d * y + t.y)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1ea6792c"><td><code>f.t</code><br><code class="more">dpoint</code></td><td>The image of the point (0, 0)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1d19fe2b" data-bound="O(1); O(1)"><td><code>Affine2Approx::translation(v)</code><br><code class="more">Affine2Approx</code></td><td>The map that adds <code>v</code> to every point</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bbc90471" data-bound="O(1); O(1)"><td><code>Affine2Approx::scaling(x, y, center)</code><br><code class="more">Affine2Approx</code></td><td>The map that stretches by <code>x</code> from left to right, and by <code>y</code> from bottom to top<br>The point <code>center</code> stays in its place, which is (0, 0) if you leave it out</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9c47f59b" data-bound="O(1); O(1)"><td><code>Affine2Approx::rotation(angle, center)</code><br><code class="more">Affine2Approx</code></td><td>The map that turns counterclockwise by <code>angle</code> radians around <code>center</code><br>Leave out <code>center</code> to turn around (0, 0)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b44a440a" data-bound="O(1); O(1)"><td><code>Affine2Approx::projection(p, q)</code><br><code class="more">Affine2Approx</code></td><td>The projection onto the line through <code>p</code> and <code>q</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="100c7795" data-bound="O(1); O(1)"><td><code>Affine2Approx::reflection(p, q)</code><br><code class="more">Affine2Approx</code></td><td>The reflection in the line through <code>p</code> and <code>q</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="00a8b3b6" data-bound="O(1); O(1)"><td><code>Affine2Approx::similarity(p, q, u, v)</code><br><code class="more">Affine2Approx</code></td><td>The similarity that puts <code>p</code> on <code>u</code>, and <code>q</code> on <code>v</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8bcb999b" data-bound="O(1); O(1)"><th rowspan="9">Queries</th><td><code>f.applyPoint(p)</code><br><code class="more">dpoint</code></td><td>The image of the point <code>p</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d4c8cc1a" data-bound="O(1); O(1)"><td><code>f.applyVector(v)</code><br><code class="more">dpoint</code></td><td>The image of the vector <code>v</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1e2e54c2" data-bound="O(1); O(1)"><td><code>f.applyDirection(v)</code><br><code class="more">dpoint</code></td><td>The image of the vector <code>v</code>, with the length changed to 1<br>The image must not be the vector (0, 0)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0ef93a43" data-bound="O(1); O(1)"><td><code>f.applyLinear(s)</code><br><code class="more">array&lt;dpoint, 2&gt;</code></td><td>The images of the two points in <code>s</code><br>They can be the ends of a segment, or two points that give a line or a ray</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6beec761" data-bound="O(1); O(1)"><td><code>f.applyLine(l, out)</code><br><code class="more">bool</code></td><td>Writes the image of the line <code>l</code> to <code>out</code><br>The three numbers <code>{a, b, c}</code> are the line a * x + b * y = c<br><code>false</code> if the determinant is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8a5dd0b2" data-bound="O(1); O(1)"><td><code>f.applyHomogeneous(p)</code><br><code class="more">Point3&lt;long double&gt;</code></td><td>The image of the point (p.x / p.z, p.y / p.z), with the same denominator <code>p.z</code><br>With <code>p.z</code> = 0, the image of the vector (p.x, p.y)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cab35987" data-bound="O(1); O(1)"><td><code>f.determinant()</code><br><code class="more">long double</code></td><td>The determinant</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bae08643" data-bound="O(1); O(1)"><td><code>f.orientation()</code><br><code class="more">int</code></td><td>The sign of the determinant: 1, 0, or <code>-1</code><br><code>-1</code> means that the map mirrors</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3d9209cb" data-bound="O(1); O(1)"><td><code>f.inverse(out)</code><br><code class="more">bool</code></td><td>Writes the map that undoes <code>f</code> to <code>out</code><br><code>false</code> if the determinant is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="33e8ddb5" data-bound="O(1); O(1)" data-of="Affine2Approx"><th rowspan="2">Operators</th><td><code>f * g</code></td><td>The map that does <code>g</code> first and then <code>f</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="33e8ddb5" data-bound="O(1); O(1)" data-of="Affine2Approx"><td><code>f == g</code></td><td>Whether all six numbers are equal</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

**Approximate Maps:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="abe68905"><th rowspan="2">Approximate Maps</th><td><code>cartesianApprox(p, out)</code><br><code class="more">bool</code></td><td>Writes the point (p.x / p.z, p.y / p.z) to <code>out</code><br><code>false</code> if <code>p.z</code> is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2169d19d"><td><code>rotateApprox(p, angle, center)</code><br><code class="more">dpoint</code></td><td>The point <code>p</code>, turned counterclockwise by <code>angle</code> radians around <code>center</code><br>Leave out <code>center</code> to turn around (0, 0)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

**`Affine2`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="10755f0f"><th rowspan="8">Construction</th><td><code>Affine2&lt;R&gt; e</code></td><td>A map that leaves every point in its place<br><span class="more">Use it for exact results</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4af5ecf5"><td><code>e.a</code><br><code>e.b</code><br><code>e.c</code><br><code>e.d</code><br><code>e.tx</code><br><code>e.ty</code><br><code class="more">R</code></td><td>The numbers of the map<br>The image of (x, y) is (a * x + b * y + tx, c * x + d * y + ty)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="184dc70f" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::translation(v)</code><br><code class="more">Affine2</code></td><td>The map that adds <code>v</code> to every point</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cc5e442e" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::scaling(x, y, center)</code><br><code class="more">Affine2</code></td><td>The map that stretches by <code>x</code> from left to right, and by <code>y</code> from bottom to top<br>The point <code>center</code> stays in its place, which is (0, 0) if you leave it out</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="31d481a4" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::rotation(co, si, center)</code><br><code class="more">Affine2</code></td><td>The map that turns counterclockwise around <code>center</code><br>The angle is the one with the cosine <code>co</code> and the sine <code>si</code><br>Leave out <code>center</code> to turn around (0, 0)</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a50b9486" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::projection(p, q)</code><br><code class="more">Affine2</code></td><td>The projection onto the line through <code>p</code> and <code>q</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7dd8acec" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::reflection(p, q)</code><br><code class="more">Affine2</code></td><td>The reflection in the line through <code>p</code> and <code>q</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="221cf3e2" data-bound="O(1); O(1)"><td><code>Affine2&lt;R&gt;::similarity(p, q, u, v)</code><br><code class="more">Affine2</code></td><td>The similarity that puts <code>p</code> on <code>u</code>, and <code>q</code> on <code>v</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c3ff29db" data-bound="O(1); O(1)"><th rowspan="4">Applying the Map</th><td><code>e.applyPoint(p)</code><br><code class="more">array&lt;R, 2&gt;</code></td><td>The image of the point <code>p</code>, an array of two numbers</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c9c510a5" data-bound="O(1); O(1)"><td><code>e.applyVector(v)</code><br><code class="more">array&lt;R, 2&gt;</code></td><td>The image of the vector <code>v</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f1acf071" data-bound="O(1); O(1)"><td><code>e.applyLinear(s)</code><br><code class="more">array&lt;array&lt;R, 2&gt;, 2&gt;</code></td><td>The images of the two points in <code>s</code><br>They can be the ends of a segment, or two points that give a line or a ray</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8e40ddbe" data-bound="O(1); O(1)"><td><code>e.applyLine(l, out)</code><br><code class="more">bool</code></td><td>Writes the image of the line <code>l</code> to <code>out</code><br>The three numbers <code>{a, b, c}</code> are the line a * x + b * y = c<br><code>false</code> if the determinant is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="645d9784" data-bound="O(1); O(1)"><th rowspan="2">Determinant and Inverse</th><td><code>e.determinant()</code><br><code class="more">R</code></td><td>The determinant</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9078900b" data-bound="O(1); O(1)"><td><code>e.inverse(out)</code><br><code class="more">bool</code></td><td>Writes the map that undoes <code>e</code> to <code>out</code><br><code>false</code> if the determinant is 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d957aed9" data-bound="O(1); O(1)"><th rowspan="6">Kind of Map</th><td><code>e.isTranslation()</code><br><code class="more">bool</code></td><td>Whether <code>translation</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="91fa1784" data-bound="O(1); O(1)"><td><code>e.isScaling()</code><br><code class="more">bool</code></td><td>Whether <code>scaling</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7901ded1" data-bound="O(1); O(1)"><td><code>e.isRotation()</code><br><code class="more">bool</code></td><td>Whether <code>rotation</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2a28f3d9" data-bound="O(1); O(1)"><td><code>e.isProjection()</code><br><code class="more">bool</code></td><td>Whether <code>projection</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="acef8883" data-bound="O(1); O(1)"><td><code>e.isReflection()</code><br><code class="more">bool</code></td><td>Whether <code>reflection</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a113b44a" data-bound="O(1); O(1)"><td><code>e.isSimilarity()</code><br><code class="more">bool</code></td><td>Whether <code>similarity</code> can make this map</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9c88c8ed" data-bound="O(1); O(1)" data-of="Affine2"><th rowspan="2">Operators</th><td><code>e * g</code></td><td>The map that does <code>g</code> first and then <code>e</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9c88c8ed" data-bound="O(1); O(1)" data-of="Affine2"><td><code>e == g</code></td><td>Whether all six numbers are equal</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `008-coordinate_transform_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take points of the type `PLite<T>`, which is part of the code that you copy. Choose `long double` for `Affine2ApproxLite`. For `Affine2Lite`, bring your own type for fractions, such as `Rational<lll>`. They do not check their arguments.

```cpp
// Turn the point (2, 1) by a quarter counterclockwise around (1, 1).
auto turn = Affine2ApproxLite<long double>::rotation(std::acos(-1.0L) / 2, {1, 1});
turn.applyPoint({2, 1}).y;    // ≈ 2
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. `cartesianApprox` and `rotateApprox` are short enough to copy as they are.

<table class="overview">
<tr><th></th><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><th rowspan="2">Approximate Maps</th><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="f4db226d"><td><code>Affine2ApproxLite&lt;T&gt; f</code></td><td><code>applyHomogeneous</code> takes and returns an array of three numbers</td><td class=time>69</td></tr>
<tr data-seen="e1ae4901"><th rowspan="1">Exact Maps</th><td><code>Affine2Lite&lt;R&gt; e</code></td><td>A point is a <code>PLite&lt;R&gt;</code>, not an array<br>You must always write the type <code>R</code></td><td class=time>69</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`008-coordinate_transform.hpp`](<../008-coordinate_transform.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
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
<tr><th rowspan="6">Shared Pieces</th><td><code>Rational</code><br>in <a href="../../01-Core/11-rational.hpp"><code>01-Core/11-rational.hpp</code></a></td><td><ol><li>In <code>rational_detail</code>: <code>W2</code> <span class="more">6</span>, <code>mulW</code> <span class="more">7–11</span>, <code>addW</code> <span class="more">12–13</span>, <code>subW</code> <span class="more">14–15</span>, <code>shlW</code> <span class="more">16–18</span>, <code>divW</code> <span class="more">20–30</span>, <code>narrowW</code> <span class="more">31–33</span>, <code>low128</code> <span class="more">34–36</span>, <code>bitLen</code> <span class="more">37–39</span>, <code>gcdM</code> <span class="more">40</span></li><li><code>Rational</code> <span class="more">44–294</span></li><li><code>hash</code> <span class="more">298–300</span></li></ol></td></tr>
<tr><td><code>Point3</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point3</code> <span class="more">44–73</span></li></ol></td></tr>
<tr><td><code>cross</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>Point3</code></li><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span></li><li><code>cross</code> <span class="more">84–86, 106–108</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>geometry_detail::sign</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>sign</code> <span class="more">6</span></li></ol></td></tr>
<tr><td><code>unitApprox</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>Point3</code></li><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>point</code> <span class="more">74</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span>, <code>normApprox</code> <span class="more">147–151</span></li><li><code>unitApprox</code> <span class="more">158–160</span></li></ol></td></tr>
<tr><th rowspan="3">Approximate Maps</th><td><code>Affine2Approx</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>All of <code>geometry_detail::sign</code></li><li>All of <code>unitApprox</code></li><li><code>Affine2Approx</code> <span class="more">11–82</span></li></ol></td></tr>
<tr><td><code>cartesianApprox</code></td><td><ol><li>All of <code>Point3</code></li><li>All of <code>dpoint</code></li><li><code>cartesianApprox</code> <span class="more">86–88</span></li></ol></td></tr>
<tr><td><code>rotateApprox</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>All of <code>geometry_detail::sign</code></li><li>All of <code>unitApprox</code></li><li><code>Affine2Approx</code> <span class="more">11–82</span></li><li><code>rotateApprox</code> <span class="more">92–93</span></li></ol></td></tr>
<tr><th rowspan="1">Exact Maps</th><td><code>Affine2</code></td><td><ol><li>All of <code>Rational</code></li><li><code>Affine2</code> <span class="more">100–180</span></li></ol></td></tr>
<tr><th rowspan="3">Lite File</th><td><code>Affine2ApproxLite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li><li><code>Affine2ApproxLite</code> <span class="more">21–85</span></li></ol></td></tr>
<tr><td><code>Affine2Lite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li><li><code>Affine2Lite</code> <span class="more">89–159</span></li></ol></td></tr>
<tr><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">6–17</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Owned by package GE02 (closest pair, circles, calipers and transforms, with `005-closestpair.hpp`, `006-circle.hpp` and `007-rotatingcalipers.hpp`). Every implemented operation in the row has a test with an independent oracle.

- `Affine2Approx`, `rotateApprox` and `cartesianApprox` use ordinary `long double` arithmetic, under the GE02 numeric policy in [00-notes.md](00-notes.md#rows-0508-ge02). `Affine2` is exact over its field `R`.
- 3D frames are row 26 (`026-geometry3d.hpp`, `Frame3`, GE31).

### Violated Preconditions

- `Affine2Approx`: all inputs, intermediates and results must be finite. A finite angle, a nonzero finite length between `p` and `q`, and a nonzero image direction are asserted.
- `Affine2`: `co^2 + si^2 == 1` and `p != q` are asserted. `Rational<lll>` asserts on overflow, as does `Rational<lng>` in 64 bits; `Rational<InfInt>` never overflows.

### Affine2Approx

- **Input:** The default is the identity. Angles are CCW radians.
- **Fields:**
  - `a`, `b`, `c`, `d`, `t`: the map `p -> [[a, b], [c, d]] * p + t`.
- **Methods:**
  - `translation(v)`: the factory that adds `v`.
  - `scaling(x, y, center)`: independent axis scaling about a center.
  - `rotation(angle, center)`: the angle must be finite.
  - `projection(p, q)`, `reflection(p, q)`: orthogonal projection and reflection in the infinite line through `p != q`, which must have a nonzero finite computed length.
  - `similarity(p, q, u, v)`: the direct similarity mapping `p -> u` and `q -> v`. It needs `q != p`; `u == v` gives a constant map, and reflections are not included.
  - `applyPoint(p)`, `applyVector(v)`: `applyPoint` adds `t`; `applyVector` does not, and is the image of a direction up to positive scale (CGAL's `Direction_2` image).
  - `applyDirection(v)`: `unitApprox(applyVector(v))`, the unit image direction; the computed image must be nonzero, which `unitApprox` asserts.
  - `applyLinear({p, q})`: `{applyPoint(p), applyPoint(q)}`, the image of a segment, ray or line in the folder's two-point form, keeping the endpoint roles, so the caller's kind still applies. A singular map may send it to a single point (`p == q`), which `Linear2`'s convention reads as a singleton.
  - `applyLine({A, B, K}, out)`: maps the line `A x + B y = K`. It returns `false` exactly when `inverse` does (a computed zero determinant), leaving `out` unchanged. `out` may alias the input, and `(A, B) = (0, 0)` stays `(0, 0)`.
  - `applyHomogeneous((x, y, w))`: multiplies the translation by `w` and preserves `w`. Points have `w != 0` and directions have `w == 0`; the algebraic zero vector is allowed but is not a projective point.
  - `determinant()`, `orientation()`: `a d - b c` and its computed sign: `+1` preserves orientation, `-1` reverses it, `0` collapses a dimension. No epsilon or exact-predicate guarantee applies: a mathematically singular map built through rounding can have a small nonzero computed determinant.
  - `inverse(out)`: returns `false` when the computed determinant is zero, leaving `out` unchanged; `out` may alias `*this`. Near singularity, inversion is arbitrarily ill-conditioned.
  - `operator==`: compares the six computed coefficients exactly (`-0 == 0`).
  - `operator*`: `f * g` applies `g` first, then `f`; singular maps compose normally.
- **Algorithm:**
  - The maps multiply as homogeneous 3x3 affine matrices stored as six coefficients. The inverse is the adjugate over the determinant, followed by the negated image of the translation.
  - Projection is the outer product of a unit direction, and reflection is twice the projection minus the identity. Dot and cross products of the source and target directions give the direct similarity.
  - `applyLine`: with `g` the computed inverse, it sets `out = {x, y, K + x t.x + y t.y}` for `(x, y) = (g.a A + g.c B, g.b A + g.d B)`, the inverse transpose of the normal.
- **Why It Works:** Since `A x' + B y'` of a preimage equals `x X + y Y` of its image, the image line of `applyLine` keeps the sign of `A x + B y - K` at every point, so the positive side maps to the positive side.
- **Left Out:** Factory-membership predicates: rounding breaks the coefficient identities they would test (user decision 2026-11-27; `Affine2` has them exactly).

### cartesianApprox

- **Input:** A homogeneous point `(x, y, w)`; no normalization is needed. Input and quotients must be finite.
- **Result:** `out = (x / w, y / w)`.
- **No Answer:** `false` for `w == 0`, leaving `out` unchanged.

### rotateApprox

- **Result:** `p` rotated by `angle` CCW radians about `center`.
- **Algorithm:** It calls `Affine2Approx::rotation(angle, center).applyPoint(p)`, so it has `rotation`'s domain (a finite angle, asserted) and rounding.

### Affine2

- **Input:** A field type `R`: any type with field arithmetic, `==` and construction from `1` works. The default is `R = Rational<lll>` (`01-Core/11-rational.hpp`). The default map is the identity. Points and vectors are `array<R, 2>`.
- **Fields:**
  - `a`, `b`, `c`, `d`, `tx`, `ty`: the map `p -> [[a, b], [c, d]] * p + (tx, ty)`, exact over `R`.
- **Methods:**
  - `translation(v)`: the factory that adds `v`. The factories mirror `Affine2Approx`'s with exact coefficients.
  - `scaling(x, y, center = {})`: independent axis scaling about a center; zero factors give singular maps.
  - `rotation(co, si, center = {})`: the rotation with cosine `co` and sine `si`, which must satisfy `co^2 + si^2 == 1` (asserted); over the rationals these are the Pythagorean-triple angles such as `(3/5, 4/5)`.
  - `projection(p, q)`, `reflection(p, q)`: orthogonal projection onto, and reflection in, the line through `p != q` (asserted).
  - `similarity(p, q, u, v)`: the direct similarity mapping `p -> u` and `q -> v`, with `q != p` (asserted); `u == v` gives a constant map, and reflections are not included.
  - `applyPoint(p)`, `applyVector(v)`: `applyPoint` adds the translation and `applyVector` does not. There is no exact unit direction; `applyVector` is the direction image.
  - `applyLinear(s)`, `applyLine(l, out)`: `Affine2Approx`'s, evaluated exactly: `applyLine` returns `false` exactly when the determinant is zero, and otherwise the exact image line with the same positive side.
  - `determinant()`: `a d - b c`; its sign is the orientation, exactly.
  - `inverse(out)`: returns `false` exactly when the determinant is zero, leaving `out` unchanged; otherwise `out` is the exact inverse, and it may alias `*this`.
  - `isTranslation`, `isScaling`, `isRotation`, `isProjection`, `isReflection`, `isSimilarity`: each is true exactly when the factory of that name builds the map from some arguments over `R`. They are CGAL's `is_translation`, `is_scaling`, `is_rotation` and `is_reflection`, decided from the coefficients rather than a stored constructor tag. `Rational<lll>` asserts on overflow of the products.
  - `operator==`: equality of the six coefficients under `R`'s `==`, which for gcd-normalized `Rational` is equality of maps.
  - `operator*`: `f * g` applies `g` first, then `f`.
- **Cost:** Every operation costs `O(1)` operations of `R`.
- **Algorithm:**
  - The same homogeneous 3x3 algebra as `Affine2Approx`, evaluated exactly. Projection, reflection and similarity divide once by the squared length instead of normalizing the direction with a square root, which keeps every coefficient rational.
  - With `v = q - p`, the projection's linear part is `v v^T / (v . v)`, rational for rational input.
  - The similarity's linear part is `[[co, -si], [si, co]]` with `co = (x . y) / |x|^2` and `si = cross(x, y) / |x|^2` for `x = q - p`, `y = v - u`, rational for rational input.
- **Why It Works:** The predicates, with linear part `L = [[a, b], [c, d]]` and translation `t`:
  - translation: `L = I`;
  - scaling: `b = c = 0`, and `t_x = 0` where `a = 1`, `t_y = 0` where `d = 1` (otherwise the center `t_x / (1 - a)`, `t_y / (1 - d)` exists);
  - rotation: a similarity with `a^2 + c^2 = 1` and `t = 0` when `a = 1` (then `L = I`); otherwise `I - L` has determinant `(1 - a)^2 + c^2 > 0`, so a center exists;
  - projection: `L` symmetric with trace 1 and determinant 0, so `L = v v^T / (v . v)` for a rational column `v` of `L`, and `L t = 0`, so `p = t` is a fixed point and `p`, `q = p + v` build it;
  - reflection: `a = -d`, `b = c`, `a^2 + b^2 = 1`, so `(L + I) / 2` is such a projection, and `(L + I) t = 0`, which excludes glide reflections; `p = t / 2` is fixed and `q = p + v`;
  - similarity: `a = d`, `b = -c` (any translation through `fixing`; the zero map included).

### Lite Forms

`008-coordinate_transform_lite.hpp` (`03-cpp.md`, Lite Forms) holds two forms over the folder's `PLite<T>` ([00-notes.md](00-notes.md#lite-forms)).

- `Affine2ApproxLite<T>`: `Affine2Approx` for a floating `T`, with every member of the row; `grab` prints 73 lines with `PLite`.
  - Its lines (`applyLine`) and homogeneous points (`applyHomogeneous`) are `array<T, 3>`.
  - It performs the header's floating operations in the same order, so for `T = long double` every result equals the header's bit for bit.
  - It keeps no assertion, since none of the header's guards memory: a non-finite angle, a zero or infinite direction length and a zero image direction are its preconditions unchecked.
  - Its hook records the same fields as the header's, `t` a `PLite` where the header's is a `dpoint`: the tests show the text equal with `t` written as its two coordinates, as the header's point writes itself, which a recorder of the tester does for `PLite`. How debug writes a nested `PLite` is the debug format's (SUP41).
- `Affine2Lite<R>`: `Affine2` over a field type `R` without a default, points as `PLite<R>`, with every member of the row and the helper `fixing`, public there; `grab` prints 74 lines with `PLite`.
  - The file includes no `Rational`, so the caller passes its own exact fraction type (`Rational<lll>` of `01-Core/11-rational.hpp`, or one typed by hand).
  - It performs the header's `R` operations in the same order, so a bounded `R` overflows on exactly the inputs where the header's does, and equal inputs give equal maps.
  - It drops the header's assertions `co^2 + si^2 = 1` of `rotation` and `p != q` of `projection`, `reflection` and `similarity`, none of which guards memory. Its hook records the six fields as the header's does.
- Left out: `cartesianApprox` and `rotateApprox` have no form, since `grab` prints each within 88 lines.

### Printing

- `Affine2Approx`: `<<` writes the six coefficients `a b c d t.x t.y` apart by single spaces, as the stream formats them; the hook `debugView` records `a`, `b`, `c`, `d` and `t` one line each.
- `Affine2`: `<<` writes `a b c d tx ty` apart by single spaces, each by `R`'s `<<` (a `Rational` as `p/q`, or `p` when `q = 1`), and exists only when `R` has one; the hook `debugView` records the six fields one line each.

### Internals

- `Affine2 fixing(const array<R, 2> &p, const array<R, 2> &u) const`: the factories' shared helper, protected: the same linear part with the translation that maps `p` to `u`.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/008-coordinate_transform_tester.py` drives the suite. Ordinary `Fraction` comparisons use `2e-15`. Inverse checks use `2e-14` times the larger of one, the output magnitude and the absolute pre-cancellation terms over the absolute determinant. Geometric constructions use `2e-12` times the larger of the output and input scales.

| Operation | Test | Oracle |
|---|---|---|
| Coefficients, `applyPoint`, `applyVector`, `operator*` (composition order) | Identity and composed maps | Python `Fraction` matrix multiplication with separate point and vector homogeneous coordinates |
| `translation`, `rotation` (centered), `scaling` | Fixed centers, inverse rotations, negative-scale orientation | Direct formulas, polar-coordinate rotation |
| `projection`, `reflection` | Fixed points, idempotence, involution, determinant | Implicit-normal equations |
| `similarity` | Both mapped endpoints, rotated and scaled displacement, constant maps | Direct formulas |
| `determinant`, `orientation`, `inverse` | Singular fixtures, unchanged failure output, self-aliasing, rank zero and one, tiny determinants | `Fraction` determinant and inverse |
| `applyHomogeneous`, `cartesianApprox` | Negative and zero weights, scale invariance, unchanged no-point output | `Fraction` products |
| Preconditions and scale | Six assertion probes (non-finite angle, `p == q` for projection, reflection and similarity, and an infinite length for projection and similarity from the span `-LDBL_MAX` to `LDBL_MAX`); fixtures from `1e-8` to `1e8` with arithmetic-aware tolerances | Expected assertion failure; scaled tolerances |
| `rotateApprox` (default and explicit center) | The geometry loop, 100/5,000/40,000 cases (quick/full/stress) | Bitwise equal (value and sign bit) to `Affine2Approx::rotation(angle, center).applyPoint(p)`; polar-coordinate oracle within `2e-12` of the point scale |
| `Affine2` default (identity, `R = Rational<lll>`) | `Affine2<>{}.applyPoint(p) == p` on every record; `static_assert` of the default type | Definition |
| `Affine2` factories `translation`, `scaling`, `rotation`, `projection`, `reflection`, `similarity`, and `fixing` | Coefficients of both maps of every record (147/3,027/12,027 records over `Rational<lng>`, `Rational<lll>` and `Rational<InfInt>`, each record on the narrowest type that holds its intermediates); `fixing(p, u)` (protected, reached through a derived `Open`) maps `p` to `u` | Python `Fraction` 3x3 homogeneous matrices built pointwise from the definitions (complex arithmetic for rotation, scaling and similarity; the implicit normal equation for projection), exact equality |
| `Affine2` `applyPoint`, `applyVector`, `determinant`, `operator*` | Every record; `f * g`, `g * f` and `(f * g)(p) == f(g(p))` | Matrix products; Gauss–Jordan determinant |
| `Affine2::inverse` | Existence flag, coefficients, `f * inv` and `inv * f` equal to the identity, self-aliased `h.inverse(h)`; singular maps of rank 0 and 1 (zero scalings, projections, constant similarities) leave a sentinel `out`, and a self-aliased call leaves the map, unchanged | Gauss–Jordan inverse |
| `Affine2` metamorphic identities | Projection idempotent, reflection an involution of determinant -1, rotation fixing its center with determinant 1, similarity mapping `p -> u` and `q -> v` | Definitions |
| `Affine2` scale | `lll` records near 2^126 (one at least 2^120 is required), Pythagorean rotations from `m, n` near 2^30; `InfInt` records from 2^130 to 2^200 (one past 2^127 required), rotations from `m, n` near 2^90 | As above |
| `Affine2Approx::applyDirection` | Every `Fraction` record, the image normalized with an 80-digit square root, within `2e-15`, and bitwise equal to `unitApprox(applyVector(v))`; rotation against the polar direction and similarity against `unitApprox(perp(v))` in the geometry loop; probe `direction-zero` (`scaling(0, 1).applyDirection({1, 0})`) | `Fraction` image; definition; expected assertion failure |
| `Affine2Approx::applyLinear`, `Affine2::applyLinear` | Every record: bitwise equal to the two `applyPoint` calls and to the `Fraction` (exact: `Fraction`, exact equality) images of both endpoints; projection feet in the geometry loop | `Fraction` images |
| `Affine2Approx::applyLine`, `Affine2::applyLine` | Every record, on the line through two random integer points (exact: through `u` and `v`): coefficients within `2e-14` of the inverse's pre-cancellation terms (exact: equal), both line points on the image line, a positive-side point keeping its value and sign, the value at `f(p)` equal to the value at `p`; singular maps (782 of the 3,078 exact records with seed 2) return `false` with a sentinel `out` unchanged; self-aliased calls; four-point value invariance under rotation, reflection, scaling and similarity, and projections returning `false` exactly on a computed zero determinant | `Fraction` image line from the exact images of two points scaled by a third point's value, never through the inverse |
| `operator==` (both maps) | Every record: equality of `f` and `g` against `Fraction` equality, a copy, a one-ulp (exact: any single coefficient) change; `-0.0` coefficients and the identity built as `translation({})`, `scaling(1, 1)`, `rotation(0, c)`; `f * inverse` and `inverse * f` equal `Affine2{}` | `Fraction` equality |
| `isTranslation`, `isScaling`, `isRotation`, `isProjection`, `isReflection`, `isSimilarity` | Every predicate on `f`, `g`, `f * g` and `g * f` of every exact record (73,681 verdicts with seed 2, 14,141 true), plus 17 boundary pairs per type: identity, pure translation, zero and constant maps, axis scalings with factor 1 and a translation, glide reflections, a projection moved along its line, projections and reflections moved along their normal, oblique rank-one idempotents, `(1/2) I`, half and quarter turns, an opposite similarity as a glide and as a true reflection, non-unit forms, axis-parallel lines moved along themselves, two reflections composing to a rotation and to a translation | Constructive `Fraction` oracle: it solves for each factory's arguments (fixed points by a 2x2 solver for singular systems, the line direction from a nonzero column, scaling centres axis by axis) and rebuilds the map pointwise, exact equality |
| `<<`, `debugView` (both maps) | `printing` group: the identity and a general map of each, `Affine2<>` with fractions, `Affine2<Rational<InfInt>>` beyond 128 bits | Literal expected text through `printOf` and `viewOf` |
| Lite forms `Affine2ApproxLite` (every member) | `fractions<LiteMap>` and `geometry<LiteMap>`: every Fraction record and geometric case through an adapter that runs the form on each call, aliased calls aliased | The header's oracles, and bitwise equality with the header on every call |
| Lite form `Affine2Lite` (every member and `fixing`) | `exact<LiteExact>`: every exact record of the three types through the same adapter | The header's oracles, and exact equality with the header on every call |
| Lite hooks, `PLite` | `printing`: the identity and a general map of each form recorded with the header's text; `liteHead`: each `PLite` member on `lng` | The header's hook text; hand-computed literals |
| `Affine2` preconditions | Six checked-build probes: rotation with the non-unit pairs `(3/5, 3/5)` and `(4/5, 4/5)` (sum of squares below and above 1); projection, reflection and similarity with `p == q`; a `Rational<lll>` overflow from squaring a scaling by 2^100; plus `rotateApprox` with a NaN angle | Expected assertion failure |

## Commands and Results

2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The runs were stages of the final checks after the review's fixes (logs `~/.cache/cp-checks/SUP35-geo2`).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 2,496,189 checks, 3 configurations, 14 assertion probes; 3,078 exact `Affine2` records (521 `lng`, 887 `lll`, 1,670 `InfInt`), the Lite forms on the same records; peak 1557 MB |
| full, GCC 14.4.1 | PASS, the same; peak 1579 MB |
| stress | PASS, 15,515,099 checks, 12,078 exact records; peak 758 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS: 53 operations in 34 extractions on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (210 headers, 274 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/008-coordinate_transform_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/008-coordinate_transform_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `cf4b8f82dafc`; `05-testing.md`, Coverage), the stage `008-coordinate_transform coverage` of the run above:

Coverage run (2026-12-21, lite blob `c802f3ef3523`), the same stage, for `008-coordinate_transform_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/008-coordinate_transform_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 103 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 93 lines, 1 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/008-coordinate_transform_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 40 branches, 8 with an outcome never taken; Lite: 32 branches, none
```

- Branch outcomes never taken: the failure paths of the assertions on lines 24, 30, 40, 112, 117 and 126, and at lines 73 and 165 an outcome of the defaulted `operator==` of `Affine2Approx` and `Affine2`, a branch the compiler generates.
- Lite form: line 13 (`PLite`'s `<`) runs in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `72b0d82665d6`, base blob `cf4b8f82dafc`): identical against bd2cea294ab8, 3 builds, 1845 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `66d799156672`, base blob `c802f3ef3523`): identical against bd2cea294ab8, 3 builds, 1845 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

The implementation is derived independently and was compared with these sources. The decisions on what to take from CGAL are in [00-notes.md](00-notes.md#ge02-re-audit-2026-11-14).

| Source | Use |
|---|---|
| KACTL `Point::rotate` and `linearTransformation.h` (printed pp. 17–18, 2024 edition) | Comparison |
| Stanford's rotation and projection routines (section 2.2) | Comparison |
| CGAL `Aff_transformation_2` (Translation, Scaling, Reflection, Rotation from a rational sine and cosine; `transform` of points, vectors, directions and lines; `is_translation` and the others) | `Affine2`'s factories, the line and direction images, map equality and the `is` predicates, added by user decisions 2026-11-27. Its rational rotation approximation is not adopted |
| The archived `point.cpp` and `intersection.cpp` | They contain no affine API |

## Limits and Handoffs

- The row is `partial`: its `missing:` list in [00-index.md](../00-index.md) names the operations left (follow-up on GE02).

## Aliases

Search aliases (SUP24, GE02, grab --find): 坐标变换, 仿射变换, 点的旋转, 平移变换, 缩放变换, 反射变换, 齐次坐标, 变换矩阵, exact affine transformation, rational affine map, Aff_transformation_2, rotate point, 有理仿射变换, 精确坐标变换.

## History

- 2026-09-27: original GE02, full suite (seed 20260927, 265,418 checks) and stress passed on g++ 16.
- 2026-10-07: re-audit, 1 finding fixed, contract comments moved to this document; full suite and stress passed on g++ 16; independent review reproduced every full count and probe and confirmed one package defect (in `006-circle.hpp`).
- 2026-10-14: floor check, full suite (seed 20261014) passed with g++-14.
- 2026-11-07: SUP24 follow-up added Chinese search aliases (common names, Simplified and Taiwan or Hong Kong terms); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; inputs and checks unchanged; the library-wide runs passed.
- 2026-11-14: GE02 re-audit (GE02, experiment none): added `rotateApprox` and the exact `Affine2` on `Rational` (fields, builders, application, composition, determinant, inverse) after the completeness sweep; three assertion probes added; independent review nits fixed (`inverse` before `operator*`, `len2`); full on g++ and g++-14, stress, extraction and `02-integration.py --sanitizers` passed.
- 2026-11-27: `/package GE02`, Limits recheck (experiment none): 3D frames (row 26) moved to Contracts (Ownership), and the uncertified floating claim is the folder policy the Numeric Policy links; line and direction images and map equality are to be added (user decision 2026-11-27, filed as a GE02 follow-up); independent review of the documents; no code or test change.
- 2026-11-27: `/package GE02` follow-ups (experiment none): added `applyDirection`, `applyLinear`, `applyLine` and `operator==` to `Affine2Approx`, and `applyLinear`, `applyLine`, `operator==` and the six exact factory-membership predicates to `Affine2` (user decisions 2026-11-27; no `Affine2Approx` predicates); tests with a constructive `Fraction` oracle; full on g++ and g++-14, stress, extraction and `02-integration.py` passed.
- 2026-11-28: `/finish GE02` (experiment none): the independent review of the follow-up diff found no defect in this header; its kept forms entered `duplicates.md` (Keeps).
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 2,457 tokens identical), helpers under `protected:`, `<<` and the `debugView` hooks of `Affine2Approx` and `Affine2` with the tester's printing test, and Contracts; and the Lite forms, tested through the same test functions. Two `@reviewer` passes over the folder's conversion, each on four headers, led to three changes here. Five statements broken although they fit 135 characters were rejoined (tokens unchanged). `Affine2`'s domain line says that the bounds count operations of `R`. The evidence states that the tester's Lite recorder writes a nested `PLite` as its coordinates. Final checks passed on g++ and g++-14, coverage run.
- 2026-12-26: SUP51 readability conversion: group labels, spacing and a new order of the methods in the header and its Lite forms (only blocks moved: the methods of a struct by task), whose machine code stayed the same; this document got its Overview and its fixed shape. The first reader of the Overview read 109 items and failed three (the order in `f * g`, `dpoint`, `InfInt`), with all tasks right. The second read the changed items and failed none. After the review of the folder two items changed (the include that `InfInt` needs, and what the times count). One more reader read them and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
