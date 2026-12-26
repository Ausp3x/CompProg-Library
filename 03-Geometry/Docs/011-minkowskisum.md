# 011-minkowskisum.hpp

## Overview

This header adds convex polygons. The sum of two polygons holds every point that you get when you add a point of the first to a point of the second. This sum is again a convex polygon, and the functions return its corners. They can also add many polygons at once, or subtract one polygon from another. The difference shows whether two polygons touch, and how far one can move before they do. All results are exact. The corners are [`point`](001-point.md) values with whole coordinates. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Adding two points:** the `x` values are added, and so are the `y` values. The sum of (1, 2) and (3, 0) is (4, 2).
- **Convex polygon:** a polygon without dents. The straight line between any two of its points stays inside it.
- **Counterclockwise:** against the direction in which the hands of a clock turn. The corners (0, 0), (1, 0), (0, 1) stand in this order.
- **Convex hull:** the smallest convex polygon that contains all the given points.

### Which One to Use

This table shows the most common tasks, and the code for each. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits and `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th></tr>
<tr><td>Add two convex polygons</td><td><code>minkowskiSum(p, q)</code></td></tr>
<tr><td>Add many convex polygons</td><td><code>minkowskiSum(ps)</code></td></tr>
<tr><td>Find out whether two convex polygons share a point</td><td><code>minkowskiDifference(p, q)</code></td></tr>
<tr><td>Add two sets of points that stand in any order</td><td><code>minkowskiSumHull(a, b)</code></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/011-minkowskisum.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12.

```cpp
// Make a rectangle and a square. The corners of each one stand in counterclockwise order.
vector<point> p = {{0, 0}, {2, 0}, {2, 1}, {0, 1}};
vector<point> q = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};

// Add the rectangle and the square. The first corner has the smallest `x`, and the others follow.
minkowskiSum(p, q);           // = {[x: 0, y: 0], [x: 3, y: 0], [x: 3, y: 2], [x: 0, y: 2]}

// Subtract the square from the rectangle.
minkowskiDifference(p, q);    // = {[x: -1, y: -1], [x: 2, y: -1], [x: 2, y: 1], [x: -1, y: 1]}

// Add the rectangle and two copies of the square.
vector<vector<point>> ps = {p, q, q};
minkowskiSum(ps);             // = {[x: 0, y: 0], [x: 4, y: 0], [x: 4, y: 3], [x: 0, y: 3]}

// Take two lists of points in any order. The first three points lie on one line.
vector<point> a = {{0, 0}, {2, 2}, {1, 1}}, b = {{1, 0}, {0, 1}};

// Add each point of `a` to each point of `b`, and find the convex hull of all these sums.
minkowskiSumHull(a, b);       // = {[x: 0, y: 1], [x: 1, y: 0], [x: 3, y: 2], [x: 2, y: 3]}
```

### Good to Know

The most important points come first.

- **Order of corners:** the corners of each polygon must stand in counterclockwise order, and no three neighbours may lie on one line. The program stops at an `assert` if one of the turns is wrong, but it does not notice a border that crosses itself. For other points, use `minkowskiSumHull`.
- **Large numbers:** all sums and differences of the coordinates must fit into the type of the coordinates. A `point` has room for coordinates up to 10^18. The program does not check this.
- **Whole coordinates:** a list of `dpoint` does not compile, because the functions work only with whole numbers.
- **Shared points:** two convex polygons share a point exactly if (0, 0) lies in their difference or on its border. To test this, use `polygonContains` from [`003-polygon.hpp`](003-polygon.md).
- **Points and segments:** a polygon may also be a single point, or two different points. The result can have one or two corners too.
- **First corner:** a result starts with the corner that has the smallest `x`. If several have it, it starts with the lowest of them. The first corner does not stand again at the end.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.

**Names in the Calls:**

- **`T`:** the type of the coordinates, such as `lng`

**Symbols in the Last Column:**

- ***k*:** the number of polygons in `ps`
- ***m*:** the number of corners of `q`, or of points in `b`
- ***n*:** the number of corners of `p`, of points in `a`, or of corners in all of `ps`

<table class="overview">
<tr><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="dda5023e"><td><code>minkowskiSum(p, q)</code><br><code class="more">vector&lt;Point2&lt;T&gt;&gt;</code></td><td>The corners of the sum of the two polygons<br>An empty list if <code>p</code> or <code>q</code> is empty</td><td class=time>O(<i>n</i> + <i>m</i>)<br><span class="more">O(<i>n</i> + <i>m</i>)</span></td></tr>
<tr data-seen="e153a384"><td><code>minkowskiSum(ps)</code><br><code class="more">vector&lt;Point2&lt;T&gt;&gt;</code></td><td>The corners of the sum of all polygons in the list <code>ps</code><br>An empty list if one of the polygons is empty<br>The single point (0, 0) if <code>ps</code> has no polygons</td><td class=time>O(<i>n</i> log&nbsp;<i>k</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="642c4cb2"><td><code>minkowskiDifference(p, q)</code><br><code class="more">vector&lt;Point2&lt;T&gt;&gt;</code></td><td>The corners of the polygon of all points <code>u - v</code>, where <code>u</code> is in <code>p</code> and <code>v</code> is in <code>q</code><br>An empty list if <code>p</code> or <code>q</code> is empty<br><span class="more">Use it to find out whether two polygons share a point, or how far one can move</span></td><td class=time>O(<i>n</i> + <i>m</i>)<br><span class="more">O(<i>n</i> + <i>m</i>)</span></td></tr>
<tr data-seen="4fafef54"><td><code>minkowskiSumHull(a, b)</code><br><code class="more">vector&lt;Point2&lt;T&gt;&gt;</code></td><td>The convex hull of all sums of a point of <code>a</code> and a point of <code>b</code><br>An empty list if <code>a</code> or <code>b</code> is empty<br><span class="more">Use it if the points stand in any order, repeat, or lie on one line</span></td><td class=time>O((<i>n</i> + <i>m</i>) log&nbsp;(<i>n</i> + <i>m</i>))<br><span class="more">O(<i>n</i> + <i>m</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `011-minkowskisum_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take points of the type `PLite<T>`, which is part of the code that you copy. Choose `T` so that every product of two differences of coordinates fits. `lng` works up to 10^9, and `lll` works up to 10^18. The forms do not check the order of the corners.

```cpp
// Make a triangle and a square with the short point type, and add them. The sum has five corners.
vector<PLite<lng>> p = {{0, 0}, {2, 0}, {0, 2}}, q = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};
minkowskiSumLite(p, q).size();    // = 5
```

**Lines** counts all the code that one call needs, without blank lines. The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="4f766719"><td><code>minkowskiSumLite(p, q)</code><br><code>minkowskiSumLite(ps)</code></td><td>Works in the same way</td><td class=time>40</td></tr>
<tr data-seen="99951c3d"><td><code>minkowskiDifferenceLite(p, q)</code></td><td>Works in the same way</td><td class=time>45</td></tr>
<tr data-seen="0056e198"><td><code>minkowskiSumHullLite(a, b)</code></td><td>Finds the convex hull with its own short function</td><td class=time>58</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`011-minkowskisum.hpp`](<../011-minkowskisum.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `orient`" means every step in the row of `orient`. That row also links its file.
4. "In `minkowski_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace minkowski_detail {
    // Paste the pieces here, such as `canonical`.
} // namespace minkowski_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="2">Shared Pieces</th><td><code>orient</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span>, <code>sign</code> <span class="more">6</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span>, <code>cross</code> <span class="more">84–86, 106–108</span></li><li><code>orient</code> <span class="more">117–119</span></li></ol></td></tr>
<tr><td><code>convexHull</code><br>in <a href="../../03-Geometry/004-convexhull.hpp"><code>03-Geometry/004-convexhull.hpp</code></a></td><td><ol><li>All of <code>orient</code></li><li>In <code>hull_detail</code>: <code>degenerate</code> <span class="more">7–12</span>, <code>dedupe</code> <span class="more">14–16</span>, <code>chain</code> <span class="more">25–33</span>, <code>cycle</code> <span class="more">35–40</span></li><li><code>convexHullSorted</code> <span class="more">51–53</span></li><li><code>convexHull</code> <span class="more">56–58</span></li></ol></td></tr>
<tr><th rowspan="3">This File</th><td><code>minkowskiSum</code></td><td><ol><li>All of <code>orient</code></li><li>In <code>minkowski_detail</code>: <code>canonical</code> <span class="more">8–13</span>, <code>compare</code> <span class="more">16–20</span>, <code>merge</code> <span class="more">23–30</span></li><li><code>minkowskiSum</code> <span class="more">35–40, 50–56</span></li></ol></td></tr>
<tr><td><code>minkowskiDifference</code></td><td><ol><li>All of <code>orient</code></li><li>In <code>minkowski_detail</code>: <code>canonical</code> <span class="more">8–13</span>, <code>compare</code> <span class="more">16–20</span>, <code>merge</code> <span class="more">23–30</span></li><li><code>minkowskiSum</code> <span class="more">35–40, 50–56</span></li><li><code>minkowskiDifference</code> <span class="more">44–46</span></li></ol></td></tr>
<tr><td><code>minkowskiSumHull</code></td><td><ol><li>All of <code>convexHull</code></li><li>In <code>minkowski_detail</code>: <code>canonical</code> <span class="more">8–13</span>, <code>compare</code> <span class="more">16–20</span>, <code>merge</code> <span class="more">23–30</span></li><li><code>minkowskiSum</code> <span class="more">35–40, 50–56</span></li><li><code>minkowskiSumHull</code> <span class="more">60–61</span></li></ol></td></tr>
<tr><th rowspan="4">Lite File</th><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li></ol></td></tr>
<tr><td><code>minkowskiSumLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>minkowskiStartLite</code> <span class="more">26–28</span></li><li><code>minkowskiSumLite</code> <span class="more">32–53</span></li></ol></td></tr>
<tr><td><code>minkowskiDifferenceLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>minkowskiStartLite</code> <span class="more">26–28</span>, <code>minkowskiSumLite</code> <span class="more">32–53</span></li><li><code>minkowskiDifferenceLite</code> <span class="more">57–59</span></li></ol></td></tr>
<tr><td><code>minkowskiSumHullLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>minkowskiStartLite</code> <span class="more">26–28</span>, <code>minkowskiSumLite</code> <span class="more">32–53</span>, <code>minkowskiHullLite</code> <span class="more">62–74</span></li><li><code>minkowskiSumHullLite</code> <span class="more">78–79</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package GE03, with [010-halfplaneintersection.md](010-halfplaneintersection.md). Every operation of the row has a test, and the row is verified.

- `minkowskiSumReducedConvolution` (nonconvex polygons, holes), which the SUP26 re-review of 2026-11-10 had returned to the row, is no longer planned: SUP38 (restructure R3, 2026-12-15) moved it to the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>), since no contest source asks for exactly it.
- Exact nonconvex sums by decomposition plus union need rows 18 and 30; a disk-offset buffer is row 48.
- Point-in-sum queries are row 15 `contains` applied to the sum or difference.

### Domains

- All four operations are exact. Points are integral `Point2<T>`; a `static_assert` rejects floating `T`.
- Every vertex sum, every edge vector (the difference of consecutive vertices of an input or intermediate ring) and, for `minkowskiDifference`, every negated vertex must fit `T`. Sums alone are not enough: `{(-1.5 * 10^9, 0), (1.5 * 10^9, 0)}` in `int` overflows its edge vector.
- Edge comparisons are cross products of edge vectors in `lll`. For `lng`, `|x|, |y| <= 10^18` suffices: sums and edge vectors stay within `2 * 10^18` and crosses within `8 * 10^36`.

### Violated Preconditions

- An assertion in `minkowski_detail::canonical` checks each ring in O(n): three or more vertices must turn strictly left everywhere, and two vertices must differ. Under `NDEBUG` such a ring gives a meaningless ring of at most `n + m` vertices, without an access outside the arrays.
- A sum, an edge vector or a negated vertex that leaves `T` is not checked: it is a signed overflow.

### minkowskiSum, minkowskiDifference

- **Input:**
  - Two polygons: each is a strictly convex CCW ring, which is what `convexHull(..., false)` returns; any rotation, a single point and two distinct points are accepted.
  - A family: `k` strictly convex rings with `n` vertices in total, under the same domain.
- **Result:**
  - The ring follows the `convexHull` convention: it starts at the lexicographic minimum by `(x, y)` (the sum of the two minima), runs CCW, never repeats its start, has no collinear vertices, and is a point or a two-point segment when the sum is degenerate.
  - `minkowskiDifference(p, q) = minkowskiSum(p, -q)`, the competitive-programming convention used for collision and distance (`P ∩ Q ≠ ∅` iff the origin lies in `P ⊕ (−Q)`), not morphological erosion.
- **No Answer:** An empty input gives an empty result, and so does a family with an empty member. The empty family returns the origin, the identity of the sum.
- **Cost:** `O(n + m)` time and memory for two polygons. The family is summed by divide and conquer over halves at `O(n)` per level, so the total is `O(n * log(k))` time and `O(n)` memory, matching a merge of `k` sorted edge lists.
- **Algorithm:** Each ring is rotated to its lexicographic minimum, as in the hull convention, so its edges increase in angle over `(-π/2, 3π/2]`, and the two edge sequences are merged. Parallel edges advance both pointers together, so the output is strictly convex.
- **Uses:** `minkowski_detail::merge` returns the vertex index pairs, which [017-polygon_distance.md](017-polygon_distance.md) reuses for witnesses.

### minkowskiSumHull

- **Input:** Any two point sets, duplicates and collinear points allowed.
- **Result:** `minkowskiSum(convexHull(p), convexHull(q))`, the exact convex hull of the sum.
- **Cost:** `O((n + m) * log(n + m))`.
- **Why It Works:** `conv(A ⊕ B) = conv(A) ⊕ conv(B)`.

### Lite Forms

`011-minkowskisum_lite.hpp` (`03-cpp.md`, Lite Forms) holds the forms over the folder's `PLite<T>` (`00-notes.md`, Lite Forms). They compute in `T` without widening, so they equal the header whenever every vertex sum, edge vector and cross product of two edge vectors fits `T`; a caller with `|coordinate| <= 10^18` passes `lll`, as the tests do.

- `minkowskiSumLite` (both overloads, two polygons and a family): grab prints it in 43 lines with what it uses. Its helper `minkowskiStartLite` rotates a ring to its lexicographic minimum. The edge merge, the parallel-edge rule, the family's halving recursion and the empty cases are the header's.
- `minkowskiDifferenceLite`: 49 lines with what it uses.
- `minkowskiSumHullLite`: 62 lines with what it uses. It cannot call `convexHull` (a Lite file includes only `01-template.hpp`), so `minkowskiHullLite` is Andrew's monotone chain, returning the distinct strictly convex counterclockwise hull from the lexicographic minimum, a point or two points when degenerate: `convexHull(p)`'s result.
- Left out: the header's `O(n)` entry assertions of strict convexity and orientation, which keep no memory access in bounds (an input outside the domain gives a meaningless ring of at most `n + m` vertices).

## Feature-to-Test Map

`96-Local Testing/03-Geometry/011-minkowskisum_tester.py` provides quick, full and stress modes in the optimized, checked and ASan/UBSan configurations, with four assertion probes: a clockwise ring, a collinear vertex, a repeated two-point ring and a nonconvex family member. The oracle is the convex hull of every pairwise vertex sum (or difference), itself validated against a supporting-line brute force on sets of up to 40 points.

| Operation | Test | Oracle |
|---|---|---|
| `minkowskiSum` (two polygons) | Every pair of the distinct hulls of subsets of the 3×3 grid (empty, points, segments, triangles and more), in random rotations; empty, point, collinear segments, perpendicular segments, squares; random hulls at coordinate scales 5, 1,000 and `10^18`; `int` coordinates; commutativity; 200,000-vertex parabola hulls (strict convexity and start); 2,000 unit squares summed into one exact square | Hull of all sums |
| `minkowskiDifference` | The same corpus; wide `±10^18` squares | Hull of all differences |
| `minkowskiSum` (family) | Two-member families equal to the pairwise sum; random families of 1–6 hulls; the empty family; an empty member | Iterated hull of sums |
| `minkowskiSumHull` | Random point sets with duplicates and collinear points | Hull of all pairwise sums of the raw sets |
| Lite forms: `minkowskiSumLite` (both), `minkowskiDifferenceLite`, `minkowskiSumHullLite` | The `lite` pass: `main` runs `suite` a second time from the same seed with `lite` set, so `sumOf`, `differenceOf` and `sumHullOf` call the forms on points widened to `PLite<lll>` and narrow each result back; every phase above, the `int` and `10^18` cases included | The same oracles |
| The Lite point type `PLite`: each member | `liteHead`: `+`, `-`, `*`, `/`, `==`, `<` on both coordinates, `dot`, `cross` and the hook on `lng` | Hand-computed literals |

## Commands and Results

2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The final checks of the 8 converted headers of this folder ran after the fixes of the review (logs `~/.cache/cp-checks/SUP35-geo2`), and every stage of this header passed.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 1,918,881 checks per configuration, 3 configurations, 4 assertion probes, the Lite form on the same inputs; peak 77 MB |
| full, GCC 14.4.1 | PASS, the same; peak 158 MB |
| quick, seed 1, 2026-12-25 | PASS, 2 configurations, 4 assertion probes; peak 829 MB |
| stress | PASS, 4,217,021 checks per configuration; peak 825 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS: 5 operations in 4 extractions on g++ and g++-14, the tester's quick run on the extracted build, the Lite form within 88 lines |
| migration, integration (210 headers, 274 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `6e8ccfe45175`; `05-testing.md`, Coverage), the stage `011-minkowskisum coverage` of the run above:

Coverage run (2026-12-21, lite blob `8e65eb66685d`), the same stage, for `011-minkowskisum_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 36 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 50 lines, 2 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/011-minkowskisum_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 29 branches, 2 with an outcome never taken; Lite: 29 branches, none
```

- Branch outcomes never taken: the failure paths of the assertions on lines 11 and 51.
- Lite form: lines 14 and 17 (`PLite`'s `/` and `dot`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `b8aa45c2d1a6`, base blob `6e8ccfe45175`): identical against bd2cea294ab8, 3 builds, 640 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `567e1845ea32`, base blob `8e65eb66685d`): identical against bd2cea294ab8, 3 builds, 640 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Is a Benchmark Needed?

2026-10-11, no timed run. The merge is linear and allocation-bound, and the 200,000-vertex case runs within the full suite.

**Conclusion:** None required.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#fetched-2026-10-10-ge03ge24ge25-completeness-sweep).

| Source | Use |
|---|---|
| [cp-algorithms: Minkowski sum of convex polygons](https://cp-algorithms.com/geometry/minkowski.html) | The edge merge and the distance application. That page starts from the lowest point, then the leftmost; this header uses the library's lexicographic hull convention. |
| [maspypy `geo/minkowski_sum.hpp`](https://maspypy.github.io/library/geo/minkowski_sum.hpp) | Strict output and translation of a single point; it cites CF 87E for sums of several polygons. |
| [OI Wiki convex hull page (闵可夫斯基和)](https://oi-wiki.org/geometry/convex-hull/), [CGAL Minkowski_sum_2](https://doc.cgal.org/latest/Minkowski_sum_2/index.html) | The nonconvex methods, of which reduced convolution was planned in this row until SUP38. |
| `OLD/Team Notebook/src/geometry/getminkowskisum.cpp` | Legacy, superseded. It assumed at least two vertices per polygon and kept collinear output vertices. |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 闵可夫斯基和, 闵科夫斯基和, 明可夫斯基和, 闵氏和, 闵可夫斯基差.

## History

- 2026-10-11: first implementation (GE03). Independent review: one finding (edge vectors must also fit `T`) fixed in the contract.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; inputs and checks unchanged; library-wide runs passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 887 tokens identical) and Contracts; no struct, so no access labels or printing; and the Lite form, tested through the same test functions. Two `@reviewer` passes over the folder's conversion, each on four headers, led to one change here: the Lite form's domain line states that vertex sums, edge vectors and their cross products fit `T`. Final checks passed on g++ and g++-14, coverage run.
- 2026-12-26: SUP51 readability conversion: group labels and spacing in the header and its Lite form, whose machine code stayed the same; this document got its Overview and its fixed shape. The note that the probe passes predate the runner fix of 2026-11-12 is gone, since the quick run of 2026-12-25 passed all four probes. The first reader of the Overview read 42 items and failed none, with all tasks right. After the review of the folder one item changed (what the assertion does not notice). One more reader read it and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
