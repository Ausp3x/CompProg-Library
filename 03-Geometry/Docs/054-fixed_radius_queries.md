# 054-fixed_radius_queries.hpp

## Overview

This header answers questions about points that are close to each other. You give a list of points and one distance `r`. `GridHash` and `SortedGrid` then find all points within the distance `r` of a point, or all pairs of such points. `maxPointsInDisk` finds the best place for a disk of a given size, so that it covers as many points as possible. All counts are exact. To find only the closest pair, use [`005-closestpair.hpp`](005-closestpair.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Distance:** the length of the straight line between two points. The distance from (0, 0) to (3, 4) is 5.
- **Within the distance `r`:** at a distance of at most `r`. A distance of exactly `r` counts too.
- **Disk:** a circle together with everything inside it.
- **Cell:** a square whose sides have the length `r`. The cells cover the plane like the squares of a chessboard. All points within the distance `r` of a point lie in its own cell or in one of the 8 cells around it.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find all points close to one point</td><td><code>SortedGrid s(p, r)</code><br><code>s.neighbours(i)</code></td><td class=mid><a href="#points-within-a-radius">Points Within a Radius</a></td></tr>
<tr><td>Find all pairs of points that are close to each other</td><td><code>SortedGrid s(p, r)</code><br><code>s.pairsWithin()</code></td><td class=mid><a href="#points-within-a-radius">Points Within a Radius</a></td></tr>
<tr><td>Count the points close to each point</td><td><code>SortedGrid s(p, r)</code><br><code>s.diskCoverCounts()</code></td><td class=mid><a href="#points-within-a-radius">Points Within a Radius</a></td></tr>
<tr><td>Cover as many points as possible with one disk, where <code>r2</code> is its radius squared</td><td><code>maxPointsInDisk(p, r2)</code></td><td class=mid><a href="#most-points-in-disk">Most Points in Disk</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "03-Geometry/054-fixed_radius_queries.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### Points Within a Radius

```cpp
// Take four points and the distance 5. The distance between the points 0 and 1 is exactly 5.
vector<point> p = {{0, 0}, {3, 4}, {4, 4}, {20, 0}};
SortedGrid s(p, 5);

// Find the points close to the point 1, which is (3, 4). The result holds their positions in `p`.
s.neighbours(1);                               // = {0, 2}

// Find all pairs of points within the distance 5.
s.pairsWithin();                               // = {(0, 1), (1, 2)}

// Count the points close to each point. Every point also counts itself.
s.diskCoverCounts();                           // = {2, 3, 2, 1}

// Do the same with GridHash. The results are equal, also in their order.
GridHash g(p, 5);
g.neighbours(1) == s.neighbours(1);            // = true
g.pairsWithin() == s.pairsWithin();            // = true
g.diskCoverCounts() == s.diskCoverCounts();    // = true
```

#### Most Points in Disk

```cpp
// Take a disk with the radius 5. The function gets the square of the radius, which is 25.
vector<point> p = {{0, 0}, {6, 0}, {0, 8}, {20, 0}};
auto [most, centre] = maxPointsInDisk(p, 25);

// Read how many points the best disk covers. All three lie on its border.
most;      // = 3

// Read the centre of the best disk.
centre;    // = [x: 3, y: 4]
```

### Good to Know

The most important points come first.

- **Allowed values:** coordinates may be at most 10^9, positive or negative. `r` must be from 1 to 4 * 10^9, and `r2` from 0 to 4 * 10^18. In `s.neighbours(i)`, `i` must be from 0 to `n - 1`. Otherwise the program stops at an `assert`.
- **Many results:** if many points lie close together, the number of pairs can be huge. `n` equal points have `n * (n - 1) / 2` pairs. `s.diskCoverCounts()` needs the time for them too, but not the memory.
- **Crowded cells:** `s.neighbours(i)` looks at every point in the 9 cells around the point `i`. This can take long if they hold many points, even if none of them is close enough.
- **Order of results:** the points that `s.neighbours(i)` returns are not sorted. Each pair of `s.pairsWithin()` has the smaller position first.
- **Whole coordinates:** points with decimal coordinates do not compile. Multiply all coordinates and `r` by the same number to make them whole.
- **Rounded centre:** the number of points from `maxPointsInDisk` is exact, but the centre is rounded. If you test the points against this centre, allow a small error.
- **Equal points:** the same point may stand in the list several times. Each copy counts.
- **Printing:** `cout << s` writes the coordinates of all points in the order of the list.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Expected:** the average over the random choices that the code makes.

**Symbols in the Last Column:**

- ***c*:** the number of points in the 9 cells around the point `i`
- ***K*:** the number of points that the best disk covers
- ***n*:** the number of points
- ***P*:** the number of pairs of points within the distance `r`

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="28c97590"><th rowspan="8">Points Within a Radius</th><td><code>GridHash g(p, r)</code></td><td>Sorts the points of <code>p</code> into cells with a hash table<br>Its three functions return the same results as those of <code>SortedGrid</code><br><span class="more">Use it only to keep an old program as it is, because <code>SortedGrid</code> is faster</span></td><td class=time>O(<i>n</i>)&nbsp;expected<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="89ad66f9" data-bound="Q; O(c)"><td><code>g.neighbours(i)</code><br><code class="more">vector&lt;int&gt;</code></td><td>The positions of all other points within the distance <code>r</code> of the point <code>i</code></td><td class=time>O(1 + <i>c</i>)&nbsp;expected<br><span class="more">O(<i>c</i>)</span></td></tr>
<tr data-seen="bbfe5549" data-bound="O(n + P) expected; O(P)"><td><code>g.pairsWithin()</code><br><code class="more">vector&lt;pair&lt;int, int&gt;&gt;</code></td><td>All pairs <code>{i, j}</code> of positions with <code>i &lt; j</code> whose points are within the distance <code>r</code></td><td class=time>O(<i>n</i> + <i>P</i>)&nbsp;expected<br><span class="more">O(<i>P</i>)</span></td></tr>
<tr data-seen="09858db9"><td><code>g.diskCoverCounts()</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each point, the number of points within the distance <code>r</code>, itself included</td><td class=time>O(<i>n</i> + <i>P</i>)&nbsp;expected<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b10578a5"><td><code>SortedGrid s(p, r)</code></td><td>Sorts the points of <code>p</code> into cells without random numbers<br><span class="more">Use it for all questions about one distance <code>r</code></span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="4828614b" data-bound="Q; O(c)"><td><code>s.neighbours(i)</code><br><code class="more">vector&lt;int&gt;</code></td><td>The positions of all other points within the distance <code>r</code> of the point <code>i</code></td><td class=time>O(1 + <i>c</i>)<br><span class="more">O(<i>c</i>)</span></td></tr>
<tr data-seen="e7a7aeb9" data-bound="O(n + P); O(P)"><td><code>s.pairsWithin()</code><br><code class="more">vector&lt;pair&lt;int, int&gt;&gt;</code></td><td>All pairs <code>{i, j}</code> of positions with <code>i &lt; j</code> whose points are within the distance <code>r</code></td><td class=time>O(<i>n</i> + <i>P</i>)<br><span class="more">O(<i>P</i>)</span></td></tr>
<tr data-seen="dd1c8519"><td><code>s.diskCoverCounts()</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each point, the number of points within the distance <code>r</code>, itself included</td><td class=time>O(<i>n</i> + <i>P</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="10aa2696"><th rowspan="1">Most Points in Disk</th><td><code>maxPointsInDisk(p, r2)</code><br><code class="more">pair&lt;int, dpoint&gt;</code></td><td>The greatest number of points that a disk can cover, and the centre of such a disk<br><code>r2</code> is the square of the radius<br><code>{0, (0, 0)}</code> if there are no points</td><td class=time>O(<i>n</i> <i>K</i> log&nbsp;<i>K</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `054-fixed_radius_queries_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

These forms take points of the type `PLite<T>`, which is part of the code that you copy. Choose `lll` as `T`. They do not check the coordinates or the distance `r`, but they check `r2` and the position `i`.

```cpp
// Find all pairs of points within the distance 5.
vector<PLite<lll>> p = {{0, 0}, {3, 4}, {4, 4}, {20, 0}};
SortedGridLite<lll>(p, 5).pairsWithin().size();    // = 2
```

**Lines** counts all the code that one call needs, without blank lines. The row of a constructor counts the whole struct. For any other call, unused parts of a struct are left out.

<table class="overview">
<tr><th></th><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="034c191e"><th rowspan="3">Points Within a Radius</th><td><code>PLite&lt;T&gt; p{x, y}</code></td><td>A point with the operators <code>+</code>, <code>-</code>, <code>*</code>, and <code>/</code>, and with <code>dot</code> and <code>cross</code></td><td class=time>13</td></tr>
<tr data-seen="8c2a23ae"><td><code>GridHashLite&lt;T&gt; g(p, r)</code></td><td>Works in the same way</td><td class=time>63</td></tr>
<tr data-seen="9c6c210a"><td><code>SortedGridLite&lt;T&gt; s(p, r)</code></td><td>Works in the same way</td><td class=time>63</td></tr>
<tr data-seen="a33bb7ea"><th rowspan="1">Most Points in Disk</th><td><code>maxPointsInDiskLite(p, r2)</code></td><td>Works only for <code>r2</code> up to 2^30, and stops at an <code>assert</code> for a greater one<br>Takes O(<i>n</i><sup>2</sup> + <i>n</i> <i>K</i> log&nbsp;<i>K</i>) time<br>Can return another centre</td><td class=time>72</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`054-fixed_radius_queries.hpp`](<../054-fixed_radius_queries.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `cross`" means every step in the row of `cross`. That row also links its file.
4. "In `fixed_radius_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
5. Paste every piece only once, even if two functions need it.

```cpp
namespace fixed_radius_detail {
    // Paste the pieces here, such as `floorDiv`.
} // namespace fixed_radius_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="9">Shared Pieces</th><td><code>cross</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point2</code> <span class="more">12–40</span>, <code>Point3</code> <span class="more">44–73</span></li><li><code>cross</code> <span class="more">84–86, 106–108</span></li></ol></td></tr>
<tr><td><code>dpoint</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>dpoint</code> <span class="more">75</span></li></ol></td></tr>
<tr><td><code>perp</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>perp</code> <span class="more">89</span></li></ol></td></tr>
<tr><td><code>point</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li><code>Point2</code> <span class="more">12–40</span></li><li><code>point</code> <span class="more">74</span></li></ol></td></tr>
<tr><td><code>dist2</code><br>in <a href="../../03-Geometry/001-point.hpp"><code>03-Geometry/001-point.hpp</code></a></td><td><ol><li>All of <code>point</code></li><li>In <code>geometry_detail</code>: <code>Wide</code> <span class="more">5</span></li><li><code>Point3</code> <span class="more">44–73</span>, <code>dot</code> <span class="more">79–81, 101–103</span>, <code>norm2</code> <span class="more">110</span></li><li><code>dist2</code> <span class="more">112–114</span></li></ol></td></tr>
<tr><td><code>Linear2</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>point</code></li><li><code>LinearKind</code> <span class="more">25</span></li><li><code>Linear2</code> <span class="more">29–37</span></li></ol></td></tr>
<tr><td><code>linear_detail::check</code><br>in <a href="../../03-Geometry/002-line_segment.hpp"><code>03-Geometry/002-line_segment.hpp</code></a></td><td><ol><li>All of <code>Linear2</code></li><li>In <code>linear_detail</code>: <code>check</code> <span class="more">53–57</span></li></ol></td></tr>
<tr><td><code>CustomHash</code><br>in <a href="../../06-Miscellaneous/002-customhash.hpp"><code>06-Miscellaneous/002-customhash.hpp</code></a></td><td><ol><li><code>CustomHash</code> <span class="more">6–59</span></li></ol></td></tr>
<tr><td><code>HashMap</code><br>in <a href="../../02-Data%20Structures/061-hashmap.hpp"><code>02-Data Structures/061-hashmap.hpp</code></a></td><td><ol><li>All of <code>CustomHash</code></li><li><code>HashTable</code> <span class="more">7–101</span></li><li><code>HashMap</code> <span class="more">104–114</span></li></ol></td></tr>
<tr><th rowspan="2">Points Within a Radius</th><td><code>GridHash</code></td><td><ol><li>All of <code>dist2</code></li><li>All of <code>linear_detail::check</code></li><li>All of <code>HashMap</code></li><li>In <code>fixed_radius_detail</code>: <code>floorDiv</code> <span class="more">8</span>, <code>key</code> <span class="more">10</span>, <code>neighbours</code> <span class="more">96–99</span>, <code>pairsWithin</code> <span class="more">101–104</span>, <code>diskCoverCounts</code> <span class="more">106–109</span></li><li><code>GridHash</code> <span class="more">117–166</span></li></ol></td></tr>
<tr><td><code>SortedGrid</code></td><td><ol><li>All of <code>dpoint</code></li><li>All of <code>dist2</code></li><li>All of <code>linear_detail::check</code></li><li>In <code>fixed_radius_detail</code>: <code>floorDiv</code> <span class="more">8</span>, <code>neighbours</code> <span class="more">96–99</span>, <code>pairsWithin</code> <span class="more">101–104</span>, <code>diskCoverCounts</code> <span class="more">106–109</span></li><li><code>SortedGrid</code> <span class="more">170–230</span></li></ol></td></tr>
<tr><th rowspan="1">Most Points in Disk</th><td><code>maxPointsInDisk</code></td><td><ol><li>All of <code>cross</code></li><li>All of <code>dpoint</code></li><li>All of <code>perp</code></li><li>All of <code>dist2</code></li><li>All of <code>linear_detail::check</code></li><li>In <code>fixed_radius_detail</code>: <code>floorDiv</code> <span class="more">8</span>, <code>compareProducts</code> <span class="more">13–19</span>, <code>Mag</code> <span class="more">22</span>, <code>mag</code> <span class="more">25–27</span>, <code>less</code> <span class="more">29</span>, <code>add</code> <span class="more">31–36</span>, <code>mul</code> <span class="more">38–43</span>, <code>sgn</code> <span class="more">45</span>, <code>signSum</code> <span class="more">48–56</span>, <code>Event</code> <span class="more">58–63</span>, <code>lower</code> <span class="more">66–68</span>, <code>crossSign</code> <span class="more">71–86</span>, <code>before</code> <span class="more">89–93</span>, <code>neighbours</code> <span class="more">96–99</span>, <code>pairsWithin</code> <span class="more">101–104</span>, <code>diskCoverCounts</code> <span class="more">106–109</span></li><li><code>SortedGrid</code> <span class="more">170–230</span></li><li><code>maxPointsInDisk</code> <span class="more">237–263</span></li></ol></td></tr>
<tr><th rowspan="4">Lite File</th><td><code>PLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li></ol></td></tr>
<tr><td><code>GridHashLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>GridHashLite</code> <span class="more">27–80</span></li></ol></td></tr>
<tr><td><code>SortedGridLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span></li><li><code>SortedGridLite</code> <span class="more">84–137</span></li></ol></td></tr>
<tr><td><code>maxPointsInDiskLite</code></td><td><ol><li><code>PLite</code> <span class="more">9–20</span>, <code>DiskEventLite</code> <span class="more">142–147</span>, <code>signSumLite</code> <span class="more">150–154</span>, <code>compareProductsLite</code> <span class="more">157–163</span>, <code>beforeLite</code> <span class="more">166–180</span></li><li><code>maxPointsInDiskLite</code> <span class="more">184–204</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package GE44. Every operation of the row has a test. No legacy code exists for this header.

- `SortedGrid`, the deterministic variant of `GridHash`, is kept beside it by decision (2026-10-19).
- `maxPointsInDisk` is kept by decision (2026-10-18) as the equal-radius special case of row 23 `maxDiskDepth`.
- Chazelle–Lee's `O(n^2)` and the output-sensitive `O(n * K)` are planned as row 56 `maxPointsInDiskQuadratic` and `maxPointsInDiskOutputSensitive` (GE46). Weighted and coloured disks, two disks and the smallest disk covering `k` points are row 56 too (`056-circle_placement.hpp`, planned).
- Radius queries around arbitrary points belong to row 28 `KdTree: radius`. Unit-disk graph components belong to row 22 (`euclideanBottleneck`).

### Numeric Policy

- Points are integral with `|coordinate| <= 10^9`. Distances are compared exactly as `dist2 <= r^2` in `lll`, so disks are closed.
- The grids take `1 <= r <= 4 * 10^9` and `n <= 2^29`.
- `maxPointsInDisk` takes the squared radius `r2` as an integer with `0 <= r2 <= 4 * 10^18`; the radius is `sqrt(r2)`, so every disk that matters for the coordinate domain is allowed. Its count is exact and its centre rounded.

### Violated Preconditions

- The coordinates, `r`, `n`, the index of `neighbours` and `r2` are asserted.
- Under `NDEBUG`, `r2` is clamped into its range (Internals).

### GridHash

- **Input:** Points and a cell size `r`; `neighbours(i)` takes `0 <= i < n`.
- **Methods:**
  - `neighbours(i)`: the indices `j != i` with `dist2(p[i], p[j]) <= r^2`, in cell order.
  - `pairsWithin()`: every pair `i < j` within `r`.
  - `diskCoverCounts()`: for each `i`, the number of points within `r` of `p[i]`, itself included. This is the number of radius-`r` disks centred at input points that cover `p[i]`.
- **Cost:**
  - Build: `O(n)` expected time and `O(n)` memory.
  - `pairsWithin` and `diskCoverCounts`: `O(n + P)` expected for `P` pairs within `r` (at most `36 (n + 2P)` distance tests; the hash lookups make it expected).
  - `neighbours(i)`: `O(1 + points in the 3 × 3 cells around p[i])`, which is not output-sensitive: with `c` copies of `(19, 19)` and `r = 10`, `neighbours` of `(0, 0)` scans all `c` and returns nothing.
- **Algorithm:** Cell keys are the floor quotients `(⌊x / r⌋, ⌊y / r⌋)`, packed into 64 bits; every quotient fits `int32`. A `HashMap` from Data Structures row 61 assigns cell ids, and a counting pass groups the points by cell.
- **Why It Works:** A cell with `c` points splits into four quarter cells of diameter `r / sqrt(2) < r`, one of which holds `c / 4` points, so the cell has `Omega(c^2)` pairs within `r`. Checking two neighbouring cells costs `c1 * c2 <= (c1^2 + c2^2) / 2`, which gives the output-sensitive bound.
- **Uses:**
  - `forEachNear(i, f)` is the helper that scans the 3 × 3 block of cells around `p[i]`. It stands with `cellKey` under `protected:` (`03-cpp.md`, API Contracts).
  - The three queries are shared with `SortedGrid`: each passes `fixed_radius_detail::neighbours`, `pairsWithin` or `diskCoverCounts` a lambda that calls `forEachNear`, so the shared code needs no access of its own.

### SortedGrid

- **Input:** As `GridHash`, asserted the same way.
- **Result:** The same cells and the same results in the same order as `GridHash`, with no hashing.
- **Methods:** `neighbours`, `pairsWithin` and `diskCoverCounts` return exactly `GridHash`'s vectors.
- **Cost:**
  - Build: `O(n)` time (`8 (n + 256)` steps for the sort) and `O(n)` memory (9 ints per cell).
  - `neighbours(i)` is `O(1 + points in the 3 × 3 cells)`, and `pairsWithin` (`O(n + out)`) and `diskCoverCounts` (`O(n + P)`) are output-sensitive by the argument of `GridHash`, deterministically.
  - It is 1.5–2.5× faster than `GridHash` at the measured sizes (Benchmarks), so `maxPointsInDisk` uses it.
- **Algorithm:**
  - Each cell key packs `⌊x / r⌋ + 2^31` and `⌊y / r⌋ + 2^31` into the high and low 32 bits, so key order is the lexicographic order of the cells and a shift by `(dx, dy)` adds a constant without carries.
  - A stable LSD radix sort (eight 8-bit digits, skipping a digit that every key shares) orders the indices, which keeps the indices of one cell increasing as `GridHash` does. Equal keys become cells with start offsets.
  - For each of the 9 shifts `(dx, dy)`, the shifted keys are increasing in cell order, so one monotone pointer finds every neighbouring cell.
  - `forEachNear(i, f)` scans the 9 table entries of `p[i]`'s cell in the order `GridHash` uses (`dx` outer, `dy` inner).
- **Uses:** `cellKey` and `forEachNear` stand under `protected:`, reached by the shared queries as in `GridHash`, with a `friend` declaration for `maxPointsInDisk`, which scans the candidates of each pivot with `forEachNear`.

### maxPointsInDisk

- **Input:** Points and `r2` (Numeric Policy). Duplicates count separately, and `r2 = 0` gives the largest multiplicity.
- **Result:**
  - `{the largest number of points inside a closed disk of radius sqrt(r2), a rounded centre}`.
  - The centre is the arc entry where the maximum is reached, rounded, or `p + (√r2, 0)` when the maximum holds at the starting direction (including a pivot without candidates).
- **No Answer:** `{0, (0, 0)}` for no points.
- **Cost:**
  - Time `O(n * K * log(K + 1))`, `K` the answer, deterministic; `O(n^2 * log(n))` in the worst case, since `K <= n`. Memory `O(n)`.
  - Radii above `sqrt(2^30)` pay the 1.2–1.8× constant of the 384-bit path (Benchmarks).
- **Algorithm:**
  - Some optimal disk has an input point `p` on its boundary. For each pivot `p`, every `q` with `0 < D = |q − p|^2 <= 4 r2` covers an arc of centres on the circle of radius `sqrt(r2)` around `p`. The arc ends are the directions `d * sqrt(D) ± perp(d) * sqrt(X)`, with `d = q − p` and `X = 4 r2 − D`.
  - `SortedGrid` with cell `s = ceil(2 * sqrt(r2))` (at least 1) finds the candidates; `GridHash` would scan them in the same order, so the result is the same with either grid.
  - At equal angles, entries come before exits, which is the closed disk. Arcs whose exit sorts before their entry wrap through the starting direction `+x` and start counted.
- **Why It Works:** The time bound:
  - A closed square of side `sqrt(2 r2)` lies in the closed disk of radius `sqrt(r2)` around its centre, so it holds at most `K` points.
  - For `r2 >= 1`, the 3 × 3 cells around a pivot form a square of side `3 s <= 6 sqrt(r2) + 3`, covered by at most `⌈(6 sqrt(r2) + 3) / sqrt(2 r2)⌉^2 <= 49` such squares (25 once `sqrt(r2) >= 3`). For `r2 = 0`, `s = 1` and the block holds 9 lattice positions, each of multiplicity at most `K`.
  - So each pivot scans at most `49 K` points, sorts at most `98 K` events in `O(K * log(K + 1))`, and the radix-sorted grid costs `O(n)`. Since `K >= 1` when `n >= 1`, the total is `O(n * K * log(K + 1))`.

### Lite Forms

`054-fixed_radius_queries_lite.hpp` (`03-cpp.md`, Lite Forms) holds three forms over the folder's `PLite<T>` (`00-notes.md`, Lite Forms). Grab's line counts below leave out printing.

- `GridHashLite<T>`: 61 lines.
  - `T` is integral and holds `r^2` and every squared coordinate difference (`lll` for the header's domain), with `|coordinate| <= 10^9` as in the header.
  - It has the header's cells, ids in order of first appearance and counting pass, so `neighbours`, `pairsWithin` and `diskCoverCounts` return the header's vectors in the header's order, in the same expected bounds.
  - `std::unordered_map` replaces the Data Structures `HashMap`, hashed by `HashLite`, SplitMix64 of the key plus a seed drawn once from `steady_clock` (as `CustomHash` seeds itself), so that keys built to collide in the identity hash cannot make it quadratic.
  - `forEachNear` stays public, the one scan the three queries share. Its hook records what the header's does.
- `SortedGridLite<T>`: 67 lines.
  - The header's LSD radix sort of the packed cell keys and its table of the 9 neighbouring cells, without the skip of a digit all keys share (same result and bound), so its results equal `GridHashLite`'s. Its hook records what the header's does.
  - `|coordinate| <= 10^9` as in the header keeps every `⌊x / r⌋` above `-2^31`: at `⌊x / r⌋ = -2^31` a packed key's high word is 0, a shifted key wraps and the neighbour pointer skips the cell.
- `maxPointsInDiskLite(pts, r2)`: 73 lines, with `DiskEventLite`, `signSumLite`, `compareProductsLite` and `beforeLite`.
  - The header's exact angular sweep with its `lll` comparator (the path the header takes for `r2 <= 2^30`), for `T = lll`, `|x|, |y| <= 10^9` and `0 <= r2 <= 2^30`.
  - It returns the header's count, and a centre at an arc entry that attains it (rounded, possibly another of equal angle than the header's).
  - Left out: the 384-bit path for `r2 > 2^30` (about 30 lines of magnitudes).
  - It finds candidates by scanning all pairs instead of the sorted grid, `O(n^2 + n * K * log(K + 1))` time against the header's `O(n * K * log(K + 1))`, since the grid alone takes 67 lines.
- Kept assertions: the index bound of `forEachNear` in both grids, and `0 <= r2 <= 2^30` in `maxPointsInDiskLite`, beyond which the `lll` comparator overflows and the sort's comparator is no strict weak order, which let `std::sort` read past the events (review 2026-12-21); probes `lite-grid-index`, `lite-sorted-index` and `lite-disk-r2`. Dropped: the cell-size, coordinate and size bounds, none of which guards memory.

### Printing

`03-cpp.md`, Printing. Both `<<` run in `O(n)`.

- `GridHash`: `<<` writes the stored points `p` as `x y` each, apart by one space (nothing when empty); the `debugView` hook records `r`, `p`, `order` and `start`.
- `SortedGrid`: `<<` as `GridHash`'s; the hook records `r`, `p`, `order`, `start` and `cell`.

### Internals

`Guard` marks a statement that carries the tag `// guard` in the header, with what it protects.

- `maxPointsInDisk`: the angular sweep around each point.
  - Guard, `r2 = min(max(r2, lng(0)), R2);`: past the assertion `0 <= r2 <= 4 * 10^18` under `NDEBUG`, clamps `r2` into the domain: a negative `r2` would convert the root of a negative `4 * r2` to `lng` (undefined), and a larger one would size `SortedGrid` cells past its `r <= 4 * 10^9` bound and the event magnitudes past what the 384-bit comparator holds. The count is then meaningless but bounded.
- `fixed_radius_detail::before`: the exact order of two events.
  - The half-plane class needs the signs of `a sqrt(A) + b sqrt(B)`, by one squaring.
  - The cross product is `sqrt(D1) * P + sqrt(X1) * Q`, where `P` and `Q` are such sums in `D2` and `X2`. When their signs differ, `D1 P^2 − X1 Q^2 = 4 r2 * (P^2 − D1 D2 X1)`. This uses `P^2 + Q^2 = 4 r2 D1 D2`, from Lagrange's identity. That leaves one sum `K + L * sqrt(M)` to decide; its final squaring compares `K^2` with `L^2 * M`.
  - Two arithmetic paths are chosen by `r2`. Write `q = 4 r2`, `c = cross(d1, d2)`, `t = dot(d1, d2)`, `K = c^2 D2 + t^2 X2 − D1 D2 X1`, `L = 2 e c t` and `M = D2 X2`. For every event `0 < D <= q` and `0 <= X = q − D < q`; by Cauchy–Schwarz `|c|, |t| <= sqrt(D1 D2)`, and by Lagrange's identity `c^2 + t^2 = D1 D2`, so `|L| <= D1 D2`.
- `fixed_radius_detail::crossSign<false>`: `r2 <= 2^30`, in `lll`. Then `q <= 2^32`.
  - The half-plane products are at most `D^2` and `D X <= q^2 / 4`.
  - The sums `c^2 D2`, `t^2 X2` and `D1 D2 X1` are at most `q^3 <= 2^96`, so `|K| < 2^97`.
  - The final comparison runs only when `M > 0`, so `X2 > 0`, `D2 <= q − 1` and `|L| <= q (q − 1) < 2^64`. So `L^2 < 2^128` fits `ulll`, and one 256-bit comparison of `|K| * |K|` with `L^2 * M` decides.
  - The bound is tight for this arithmetic: at `r2 = 2^30 + 1`, `q (q − 1)` exceeds `2^64`.
- `fixed_radius_detail::crossSign<true>`: `r2 > 2^30`, in 384-bit magnitudes (`Mag`, six limbs with `mag`, `add`, `less` and a truncated `mul`). Coordinates within `10^9` give `D <= 8 * 10^18 < 2^63`; `q <= 1.6 * 10^19 < 2^64`.
  - The terms `c^2`, `t^2`, `D1 D2`, `|L|` and `M <= q^2 / 4` are below `6.4 * 10^37 < 2^126` and stay in `lll`; the half-plane test stays in `lll` (products at most `6.4 * 10^37`).
  - Every product `a^2 x` of the radical signs is at most `6.4 * 10^37 * 1.6 * 10^19 < 2^190`, three limbs from one `ulll × ulng` product.
  - The sum `K` is the difference of `c^2 D2 + t^2 X2 < 2^191` and `D1 D2 X1 < 2^190`, compared before subtracting, so `|K| < 2^191`; `K^2 < 2^382` and `L^2 M < 2^252 * 2^126 = 2^378`, so six-limb truncated products are exact.

## Feature-to-Test Map

`96-Local Testing/03-Geometry/054-fixed_radius_queries_tester.py` runs quick, full and stress modes in three configurations, with seven assertion probes of the header: for `GridHash` and for `SortedGrid`, `r = 0`, a coordinate of `±2 * 10^9` and `neighbours` out of range; and `r2 = 4 * 10^18 + 1`. Three more probe the Lite form (Lite Forms).

The grid queries are checked against an all-pairs scan. `maxPointsInDisk` is checked against every input point as a centre and both centres of every pair with `0 < D <= 4 r2`; each centre is tested against every point by a one-radical sign test derived separately from the sweep's comparator and evaluated with the tester's own 256-bit magnitudes, `(|d − 2g|^2 + X − 4 r2) * sqrt(D) − 4 e * cross(d, g) * sqrt(X) <= 0`.

| Operation | Test | Oracle |
|---|---|---|
| `GridHash` (build) | Every grid case: empty, one point, duplicates, random sets of up to 60 points at scale 12 with `r` in 1–8, and at scale `10^9` with `r` up to `4 * 10^9`; dense clusters within `r / 2` beside clusters just beyond `r` in the next cell, at both coordinate ends | All-pairs scan |
| `neighbours` | Every point of every grid case | All-pairs scan, sorted |
| `pairsWithin` | Every grid case; 60,000 points with `r = 3000` | All-pairs scan; consistency with `diskCoverCounts` |
| `diskCoverCounts` | Same | All-pairs scan |
| `SortedGrid` (build, `neighbours`, `pairsWithin`, `diskCoverCounts`) | Every grid case above, and the 60,000 points | All-pairs scan; the same vectors as `GridHash`, element by element and in order |
| `GridHash`, `SortedGrid`: `<<` and `debugView` | `printing()`: empty grids, and three points in two cells of size 2 | Literal expected text |
| Lite forms: `GridHashLite`, `SortedGridLite` (`neighbours`, `pairsWithin`, `diskCoverCounts`, hooks) | `liteGrids` in every `gridCase` and on the 60,000-point large set; the hooks in `printing()` | Equality, in order, with the header's results, which the pair scan checks |
| Lite forms: `maxPointsInDiskLite`, `beforeLite` | `diskCase` for every `r2 <= 2^30` and up to 2,000 points (every fixed, random, wide, threshold, cocircular, acute-triangle and near-diameter case in that range); `comparatorCase` for `r2 <= 2^30` | The header's count and the covered-count check of its centre; agreement with the header's comparator, which the rounded-angle and order-law checks test |
| `maxPointsInDisk` | Fixed: a point, duplicates, a diameter pair, a pair beyond the diameter, six cocircular points, a square at radii `sqrt(8)` and `sqrt(7)`. Random sets of 1–19 points at scales 6 and 30 with `r2 < 60`, some duplicated. Sets of 4–29 points within `6 * 10^4` shifted up to `5 * 10^8`, with `r2` up to `4 * 10^8`. Sets of 3–25 points at scales `10^3`, `10^6` and `10^9` with `r2` up to `4 * 10^18` (the 384-bit path). Both sides of the dispatch threshold, `r2 = 2^30` and `2^30 + 1`, on random sets and on diameter pairs. Rings of 14 points just inside the diameter around a pivot at the origin or at the corner `(−10^9, −10^9)`, at `r2 = 2^30`, `2^30 + 1`, `2^31`, random values in `[9 * 10^8, 2^30]` and up to `4 * 10^18`. The 32 lattice points of `x^2 + y^2 = 1105` scaled by 1000 and shifted (`r2 = 1.105 * 10^9`, all on the circle) and one below. The acute triangle `(33, 4), (−24, 23), (−9, −32)` scaled by 1, 1000 and `3 * 10^7`, at its circumradius squared (3 points) and one below (2). The four corners of the `10^9` square plus two points at `r2 = 2 * 10^18 − 1`, `2 * 10^18` and `4 * 10^18`. The old bound `r2 = 4 * 10^8` with a far point. 200-point sets. 60,000 points | Exhaustive exact centre search; the rounded centre covers the count up to `10^-12` times the scale; the known counts |
| Event order | Random events at small radii, at `r2 <= 4 * 10^8` and at `r2` up to `4 * 10^18` with differences up to `2 * 10^9`; events within 64 of the largest offset (offset length about `min(2 sqrt(r2), 2 sqrt(2) * 10^9)`) at `r2 = 2^30`, `2^30 + 1`, `2 * 10^18` and `4 * 10^18` | Irreflexive, asymmetric, transitive (384-bit); the `lll` and 384-bit comparators agree for every `r2 <= 2^30`; agrees with rounded angles separated by more than `10^-12` |

Both final comparisons are reached: an instrumented full run decided 4.7 million `lll` comparisons (557 exact ties) and 346,000 384-bit ones, and the cocircular and acute-triangle cases add exact 384-bit ties (6,716 in quick mode).

## Commands and Results

2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GCC 16.2.1 and GCC 14.4.1, clang 23.1.5 with llvm-cov, Python 3.14, GNU++20. The final checks of the 8 converted headers of this folder first ran with logs `~/.cache/cp-checks/SUP35-geo2`; every stage of this header ran again after the parameter rename and the tester's `liteHead` group (logs `~/.cache/cp-checks/SUP35-geo3`) and passed.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 712,984 checks per configuration, 3 configurations, 10 assertion probes, the Lite forms on the same inputs; peak 1077 MB |
| full, GCC 14.4.1 | PASS, the same; peak 1068 MB |
| quick, seed 1, 2026-12-25 | PASS, 2 configurations, 10 assertion probes; peak 919 MB |
| stress | PASS, 5,388,079 checks per configuration; peak 734 MB |
| coverage | PASS, record below |
| extraction `ops`, `testers`, and `lite` | PASS on g++ and g++-14, the tester's quick run on the extracted build, each Lite form within 88 lines |
| migration, integration (657 s), workspace, consistency, braces | PASS |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 8 converted headers of this folder> --jobs 6
python3 '96-Local Testing/03-Geometry/054-fixed_radius_queries_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/03-Geometry/054-fixed_radius_queries_tester.py' --mode stress --seed 1
```

Coverage run (2026-12-21, header blob `8da74bfc29fa`; `05-testing.md`, Coverage), the stage `054-fixed_radius_queries coverage` of the run above:

Coverage run (2026-12-21, lite blob `034ecb1fe275`), the same stage, for `054-fixed_radius_queries_lite.hpp`.

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/03-Geometry/054-fixed_radius_queries_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # header: 167 lines with a counter in 2 builds, none never executed; no function body without a counter; Lite: 132 lines, 3 never executed
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/03-Geometry/054-fixed_radius_queries_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 98 branches, 5 with an outcome never taken; Lite: 81 branches, 3
```

- Branch outcomes never taken: the failure paths of the assertions on lines 125, 159, 178, 225 and 240, and in the Lite form 53, 113 and 187.
- Lite form: lines 10, 15 and 16 (`PLite`'s fields, `==` and `<`) run in `liteHead` on constants, which the optimized and `-O1` builds fold into the caller.

Machine code (2026-12-26, header blob `876825f852c2`, base blob `8da74bfc29fa`): identical against bd2cea294ab8, 3 builds, 880 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-26, lite blob `7d07421ff2dd`, base blob `034ecb1fe275`): identical against bd2cea294ab8, 3 builds, 880 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### What Does the 384-Bit Path Cost?

`054-fixed_radius_queries_benchmark.py --seed 20260927` (2026-10-19; Intel Core i9-11900H, GCC 16.2.1 `-O2 -DNDEBUG`, one warmup, median of five), run serially on the final code while other sessions kept the load average near 2.2 on the 8-core CPU.

- Case scaled: uniform points with `r2 = 10^8` (the `lll` path), in a square sized for about `m` candidates within `2 * r` of each pivot and at most `10^6` wide, so the scaled copy stays within `10^9`; only row (8,000, 10) reaches the cap, which raises its expected candidates from 10 to 10.05. The same points times 1000 with `r2` times `10^6` take the 384-bit path; both scales must report the same count.
- Case threshold: the same points at `r2 = 2^30` (`lll`) and `2^30 + 1` (384-bit).

| Case | n | m | Count | `lll` (µs) | 384-bit (µs) |
|---|---|---|---|---|---|
| scaled | 500 | 10 | 9 | 3,089 | 3,714 |
| scaled | 500 | 50 | 23 | 20,496 | 37,006 |
| scaled | 2,000 | 10 | 11 | 12,406 | 17,324 |
| scaled | 2,000 | 50 | 29 | 91,049 | 154,947 |
| scaled | 8,000 | 10 | 13 | 48,134 | 67,847 |
| scaled | 8,000 | 50 | 30 | 369,356 | 628,947 |
| threshold | 2,000 | 10 | 11 | 11,605 | 16,195 |
| threshold | 2,000 | 50 | 29 | 89,367 | 150,124 |
| threshold | 8,000 | 10 | 14 | 47,727 | 66,779 |
| threshold | 8,000 | 50 | 31 | 370,228 | 613,692 |

**Conclusion:** On the same inputs the 384-bit path costs 1.2–1.8× the `lll` path, so small radii keep the `lll` path.

### Would Core Integers Do?

2026-10-19, the same machine.

- The `lll` path's 128 × 128-bit product comparison (`compareProducts`, six lines): Core `u256` took 4.7× longer on `10^7` random comparisons (615–636 ms against 132–135 ms).
- The 384-bit path: with Core's `UInt<3>` and `UInt<6>` (`01-Core/09-infint.hpp`) it was 1.6–2.6× slower end to end than with the private magnitudes (two interleaved runs, all ten workloads).

**Conclusion:** Rejected; both helpers stay private.

### Which Grid Is Faster?

The run of the first question, with `r = 1000`, uniform points with about 8 others within `r`, or clusters of 10 inside a 300 × 300 square; both grids on the same points, which must give identical pair lists and cover counts.

| Points | n | Pairs | `GridHash` build + `diskCoverCounts` (µs) | `SortedGrid` build + `diskCoverCounts` (µs) | `GridHash` `pairsWithin` (µs) | `SortedGrid` `pairsWithin` (µs) |
|---|---|---|---|---|---|---|
| uniform | 100,000 | 397,934 | 58,723 | 36,511 | 66,696 | 35,378 |
| clustered | 100,000 | 851,222 | 50,216 | 31,131 | 52,704 | 34,116 |
| uniform | 1,000,000 | 3,994,071 | 2,037,991 | 819,841 | 1,997,469 | 1,067,133 |
| clustered | 1,000,000 | 8,522,937 | 1,423,075 | 832,527 | 1,699,453 | 817,693 |

**Conclusion:** `SortedGrid` is 1.5–2.5× faster in every row.

## Sources

The implementation was written independently. Sources of the completeness sweep are in [00-sources.md](00-sources.md#fetched-2026-10-18-ge05ge27ge44-completeness-sweep).

| Source | Use |
|---|---|
| [USACO Guide, LeetCode 1453 solution](https://usaco.guide/problems/lc-maximum-number-of-darts-inside-of-a-circular-dartboard/solution) | The angular sweep with floating angles and entries before exits. The exact comparator here is new to the catalogs swept. |
| [Chazelle–Lee and later work, arXiv 1312.0389](https://arxiv.org/html/1312.0389v1) and [arXiv 2509.16008](https://arxiv.org/html/2509.16008) | The `O(n^2)` bound (optimal under 3SUM) and the weighted, coloured and two-disk variants, filed as row 56 (GE46). |
| [CGAL Spatial_searching](https://doc.cgal.org/latest/Spatial_searching/index.html) | Fixed-radius search through kd-trees, owned by row 28. |

## Limits and Handoffs

None.

## Aliases

Search aliases (SUP24, grab --find): 圆覆盖最多点, 单位圆覆盖最多点, 网格哈希, 固定半径近邻, 半径内点对, 网格划分.

## History

- 2026-10-18: first implementation (GE44). Independent review: the per-query `GridHash` bound and the centre contract were corrected, `r2` is clamped under `NDEBUG`, and the comment share was reduced. Full suite passed on g++ and g++-14, stress passed.
- 2026-10-19: GE44 re-audit widened `maxPointsInDisk` to `r2 <= 4 * 10^18` with an `I512` comparator. Independent review: the benchmark left the coordinate domain (side now capped), threshold tests added. Full suite passed on g++ and g++-14, stress passed.
- 2026-10-19 (round 3): 384-bit comparator instead of `I512` (4.4–5.1× faster), `lll` threshold raised to `r2 <= 2^30` with a proof, bound restated as `O(n * K * log(K + 1))`, deterministic `SortedGrid` added and used by `maxPointsInDisk`; Core `UInt` measured and rejected (1.6–2.6× slower); near-diameter, cocircular and acute-triangle tests. Full suite passed on g++ and g++-14, stress passed. Independent review: the benchmark compares the full cover-count vectors; the private 128 × 128-bit product kept after Core `u256` measured 4.7× slower; stale wording fixed. Final full suite passed on g++ and g++-14, stress passed.
- 2026-11-06: SUP22 /finish (user decision 2026-11-06, fix here): inventory `build` renamed `ctor` for the `GridHash` and `SortedGrid` constructors, so `96-Local Testing/05-extraction.py ops` resolves them; no code changed.
- 2026-11-07: SUP24 follow-up added common Chinese names of the row's operations to the search aliases (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder` with `-Wall -Wextra -Wconversion -Werror` and the 10 s quick bound; full and stress inputs and checks unchanged; library-wide full, quick and stress passed.
- 2026-12-21: SUP35 conversion (`03-cpp.md`, Comments, Conversion): comments and layout (`06-compare.py tokens` found the 3,806 tokens identical), helpers under `protected:`, `<<` and the `debugView` hooks of `GridHash` and `SortedGrid` with the tester's printing test, and Contracts; and the Lite forms, tested through the same test functions, with a `liteHead` group that checks every member of the shared point type `PLite` and its hook. Two `@reviewer` passes over the folder's conversion, each on four headers, led to these changes here, the first two in Lite code that could fail. `maxPointsInDiskLite` asserts `r2 <= 2^30`, past which `lll` products overflowed and the sort read out of bounds. The Lite grids take the header's domain `|coordinate| <= 10^9`, since a cell index of -2^31 wrapped the sorted grid's key. `GridHashLite` hashes its cells with a seeded SplitMix64 in place of the identity. The clamp of `r2` carries `// guard` with its item under Internals. The precondition probes `lite-grid-index`, `lite-sorted-index` and `lite-disk-r2` test the kept assertions. By a user decision of the same day `maxPointsInDiskLite` names its points `pts`, as the header does. Final checks passed on g++ and g++-14 with the coverage run.
- 2026-12-26: SUP51 readability conversion: group labels and spacing in the header and its Lite form, whose machine code stayed the same; this document got its Overview and its fixed shape. The note that the probe passes predate the runner fix of 2026-11-12 is gone, since the quick run of 2026-12-25 passed all ten probes. The tester has seven probes of the header and three of the Lite form. The first reader of the Overview read 53 items and failed three (`r2`, when to use `GridHash`, what the Lite forms check), with all tasks right. The second read the changed items and failed none. After the review of the folder two items changed (the position `i`, and what the Lite forms check). One more reader read them and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
