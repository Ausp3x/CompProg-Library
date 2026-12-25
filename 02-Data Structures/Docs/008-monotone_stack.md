# 008-monotone_stack.hpp

## Overview

This header works on lists of numbers and on grids of zeros and ones. In a list, it finds the nearest smaller or greater element on each side of every element. It also finds the smallest or greatest element of every window of `k` elements. If the list gives the heights of bars in a row, it finds the largest rectangle that fits under the bars. In a grid, it finds the largest rectangle or square of ones, or counts all of them. Every function except `maxMinTimesSum2D` takes time in proportion to the size of its input.

**Terms:**

- **Window of length `k`:** `k` elements that stand next to each other. The list 3, 1, 4 has two windows of length 2: the first is 3, 1, and the second is 1, 4.
- **Histogram:** bars that stand next to each other in a row. Each bar is one unit wide, and a list gives their heights.
- **Maximal rectangle:** a rectangle that cannot grow on any side. It need not be the largest one, because something can block a small rectangle on all sides.
- **Checkerboard pattern:** a pattern in which two cells that share a side are always different.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits and `lll` for a whole number with 128 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the nearest smaller element on the left or on the right</td><td><code>previousSmaller(a)</code><br><code>nextSmaller(a)</code></td><td class=mid><a href="#nearest-smaller-and-greater">Nearest Smaller and Greater</a></td></tr>
<tr><td>Find the nearest greater element on the left or on the right</td><td><code>previousGreater(a)</code><br><code>nextGreater(a)</code></td><td class=mid><a href="#nearest-smaller-and-greater">Nearest Smaller and Greater</a></td></tr>
<tr><td>Find the smallest or the greatest element of every window of length <code>k</code></td><td><code>slidingMinimum(a, k)</code><br><code>slidingMaximum(a, k)</code></td><td class=mid><a href="#sliding-windows">Sliding Windows</a></td></tr>
<tr><td>Find the largest rectangle under the bars of a histogram</td><td><code>largestHistogramRectangle(h)</code></td><td class=mid><a href="#largest-rectangles">Largest Rectangles</a></td></tr>
<tr><td>Find the largest rectangle or the largest square of ones in a grid</td><td><code>largestBinaryRectangle(g)</code><br><code>largestBinarySquare(g)</code></td><td class=mid><a href="#largest-rectangles">Largest Rectangles</a></td></tr>
<tr><td>Find the largest rectangle with a checkerboard pattern in a grid</td><td><code>largestCheckerboardRectangle(g)</code></td><td class=mid><a href="#largest-rectangles">Largest Rectangles</a></td></tr>
<tr><td>Count the rectangles or the squares of ones in a grid</td><td><code>countBinaryRectanglesTotal(g)</code><br><code>countBinarySquares(g)</code></td><td class=mid><a href="#counting-rectangles">Counting Rectangles</a></td></tr>
<tr><td>Find the range of a list with the greatest product of its minimum and its sum</td><td><code>maxMinTimesSum(h)</code></td><td class=mid><a href="#minimum-times-sum">Minimum Times Sum</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/008-monotone_stack.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### Nearest Smaller and Greater

```cpp
// Make a list of numbers, the heights of the bars of a histogram, and a grid of zeros and ones.
vector<int> a = {3, 1, 4, 1, 5};
vector<lng> h = {2, 1, 4, 3, 3};
vector<vector<int>> g = {{1, 1, 0, 0}, {1, 1, 1, 1}, {0, 1, 1, 1}};

// For each element of `a`, find the position of the nearest smaller element on its left.
// The result is -1 for an element that has no smaller one on its left.
previousSmaller(a);               // = {-1, -1, 1, -1, 3}

// Do the same on the right. If there is no smaller one, the result is the length of the list, 5.
nextSmaller(a);                   // = {1, 5, 3, 5, 5}

// Do the same for the nearest greater element on the left, and then on the right.
previousGreater(a);               // = {-1, 0, -1, 2, -1}
nextGreater(a);                   // = {2, 2, 4, 4, 5}

// Read the element itself. The nearest smaller element on the left of position 4 is 1.
int p = previousSmaller(a)[4];    // = 3
a[p];                             // = 1
```

```cpp
// Find the nearest element on the left that is smaller or equal.
// The 1 at position 3 has no smaller element on its left, but the 1 at position 1 is equal.
previousSmaller(a, false);    // = {-1, -1, 1, 1, 3}

// For each element, count the number of elements between it and the next greater one on its right.
// The five counts are 1, 0, 1, 0, and 0. Find their sum.
nextGreaterDistanceSum(a);    // = 2
```

#### Sliding Windows

```cpp
// The list 3, 1, 4, 1, 5 has three windows of length 3. They start at the positions 0, 1, and 2.
// For each window, find the position of its smallest element.
slidingMinimum(a, 3);          // = {1, 1, 3}

// The second window, 1, 4, 1, has its smallest element twice, at the positions 1 and 3.
// Write `true` to get the last such position in place of the first one.
slidingMinimum(a, 3, true);    // = {1, 3, 3}

// For each window, find the position of its greatest element.
slidingMaximum(a, 3);          // = {2, 2, 4}
```

#### Largest Rectangles

```cpp
// Find the largest rectangle under bars with the heights 2, 1, 4, 3, 3.
// It is 3 high and lies under the last three bars, so it has the area 9.
HistogramRectangle best = largestHistogramRectangle(h);
best.area;                               // = 9
best.height;                             // = 3

// The rectangle starts at bar `l`, and it stops before bar `r`.
best.l;                                  // = 2
best.r;                                  // = 5

// List all maximal rectangles under the bars, and count them.
maximalHistogramRectangles(h).size();    // = 4
```

```cpp
// Find the largest rectangle of ones in the grid with the rows 1100, 1111, and 0111.
// It lies in the rows 1 and 2 and in the columns 1 to 3.
BinaryRectangle box = largestBinaryRectangle(g);
box.area;                             // = 6

// The first row and column of the rectangle are `top` and `left`.
// It stops before the row `bottom` and before the column `right`.
box.top;                              // = 1
box.left;                             // = 1
box.bottom;                           // = 3
box.right;                            // = 4

// Write 0 as the last argument to find the largest rectangle of zeros.
largestBinaryRectangle(g, 0).area;    // = 2

// List all maximal rectangles of ones, and count them.
maximalBinaryRectangles(g).size();    // = 4

// Find the area of the largest square of ones.
largestBinarySquare(g).area;          // = 4
```

```cpp
// Find the area of the largest rectangle of zeros in a grid that holds other numbers too.
maxZeroSubmatrix({{0, 7, 0}, {0, 0, 0}});    // = 3

// Take a grid whose first two rows have a checkerboard pattern.
vector<vector<int>> b = {{1, 0, 1, 0}, {0, 1, 0, 1}, {0, 0, 1, 1}};

// Find the area of the largest rectangle, and then of the largest square, with this pattern.
largestCheckerboardRectangle(b).area;        // = 8
largestCheckerboardSquare(b).area;           // = 4
```

#### Counting Rectangles

```cpp
// Count the number of rectangles of ones in the grid with the rows 1100, 1111, and 0111.
countBinaryRectanglesTotal(g);            // = 29

// Count the number of those that have at most 2 cells.
countBinaryRectanglesAreaAtMost(g, 2);    // = 20

// Count the number of rectangles for each size. Entry [i][j] is for i + 1 rows and j + 1 columns.
// So entry [1][2] is the number of rectangles with 2 rows and 3 columns.
countBinaryRectangles(g)[1][2];           // = 1

// Count the number of squares of ones, whatever their size.
countBinarySquares(g);                    // = 12
```

#### Minimum Times Sum

```cpp
// Take the list 2, 1, 4, 3, 3. For each range, multiply its minimum by its sum.
// Find the range with the greatest product. It holds 4, 3, 3, and the product is 3 * 10.
HistogramRectangle range = maxMinTimesSum(h);
range.area;                                 // = 30
range.l;                                    // = 2
range.r;                                    // = 5

// Do the same for all rectangles of a grid. The best one is the second row: 3 * (3 + 4).
maxMinTimesSum2D({{1, 2}, {3, 4}}).area;    // = 21
```

### Good to Know

The most important points come first.

- **Equal elements:** to count the ranges in which an element is the smallest, use `previousSmaller(a, false)` and `nextSmaller(a)`. Without `false`, a range that holds its smallest element twice counts twice.
- **No answer:** if there is no nearest element, the result is -1 on the left, and the length of the list on the right. Check for both before you read the element at the result.
- **Valid grids:** all rows of a grid must have the same length. The cells must be 0 or 1, except for `maxZeroSubmatrix` and `maxMinTimesSum2D`. Otherwise the program stops at an `assert`.
- **Negative numbers:** the heights of a histogram and the numbers for `maxMinTimesSum` and `maxMinTimesSum2D` must be at least 0. The functions for nearest elements and windows take any numbers.
- **Large numbers:** in `maxMinTimesSum2D`, the greatest cell times the sum of all cells must fit into 64 bits. Otherwise the program stops at an `assert`.
- **Element type:** a histogram and the list for `maxMinTimesSum` must be a `vector<lng>`. A `vector<int>` does not compile.
- **Zeros:** the functions for ones in a grid also work for zeros. Write 0 as the last argument, such as `countBinarySquares(g, 0)`.
- **Printing:** `cout << box` writes `area`, `top`, `left`, `bottom`, and `right`, such as `6 1 1 3 4`. For a histogram, it writes `area`, `l`, `r`, and `height`.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.

**Symbols in the Last Column:**

- ***m*:** the number of columns of the grid. It can be 0, so some times end in + *n*
- ***n*:** the length of the list, or the number of rows of the grid

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="956c78d9"><th rowspan="5">Nearest Smaller and Greater</th><td><code>previousSmaller(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each element, the position of the nearest smaller element on its left<br><code>-1</code> if there is no such element<br>To find smaller or equal elements, write <code>previousSmaller(a, false)</code><br>For a comparison <code>cmp</code> of your own, write <code>previousSmaller(a, true, cmp)</code><br>Never write <code>previousSmaller(a, cmp)</code>. It compiles, but ignores <code>cmp</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="894fde6a"><td><code>nextSmaller(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each element, the position of the nearest smaller element on its right<br>The length of the list if there is no such element<br>To find smaller or equal elements, write <code>nextSmaller(a, false)</code><br>For a comparison <code>cmp</code> of your own, write <code>nextSmaller(a, true, cmp)</code><br>Never write <code>nextSmaller(a, cmp)</code>. It compiles, but ignores <code>cmp</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="105c0a43"><td><code>previousGreater(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each element, the position of the nearest greater element on its left<br><code>-1</code> if there is no such element<br>To find greater or equal elements, write <code>previousGreater(a, false)</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="1c0b2511"><td><code>nextGreater(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each element, the position of the nearest greater element on its right<br>The length of the list if there is no such element<br>To find greater or equal elements, write <code>nextGreater(a, false)</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="c0985e86"><td><code>nextGreaterDistanceSum(a)</code><br><code class="more">lng</code></td><td>Counts the number of elements between each element and its next greater one<br>The result is the sum of these counts<br>If an element has no next greater one, all elements on its right count<br>To stop at a greater or equal element, write <code>nextGreaterDistanceSum(a, false)</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="5d751392"><th rowspan="2">Sliding Windows</th><td><code>slidingMinimum(a, k)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each window of length <code>k</code>, the position of its smallest element<br>The first such position. For the last one, write <code>slidingMinimum(a, k, true)</code><br>An empty list if <code>k</code> is greater than the length of the list<br><code>k</code> must be at least 1<br>For windows whose length changes, use the queue <a href="030-aggregation_queue.md"><code>SWAGQueue</code></a></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="fd090faf"><td><code>slidingMaximum(a, k)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each window of length <code>k</code>, the position of its greatest element<br>The first such position. For the last one, write <code>slidingMaximum(a, k, true)</code><br>An empty list if <code>k</code> is greater than the length of the list<br><code>k</code> must be at least 1<br>For windows whose length changes, use the queue <a href="030-aggregation_queue.md"><code>SWAGQueue</code></a></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8bf89e67"><th rowspan="10">Largest Rectangles</th><td><code>HistogramRectangle best</code></td><td>A rectangle under the bars <code>l</code> to <code>r - 1</code><br><code>height</code> is its height, and <code>area</code> is its area<br><code>area</code> has the type <code>lll</code>. Write <code>lng(best.area)</code> to use it with <code>max</code><br>From <code>maxMinTimesSum</code>, <code>height</code> is the minimum and <code>area</code> is the product<br>If there is no rectangle, <code>area</code> and <code>height</code> are 0, and <code>l</code> and <code>r</code> are -1</td><td class=time>—<br><span class="more">O(1)</span></td></tr>
<tr data-seen="639952c1"><td><code>BinaryRectangle box</code></td><td>A rectangle in the rows <code>top</code> to <code>bottom - 1</code> and the columns <code>left</code> to <code>right - 1</code><br><code>area</code> is the number of its cells. From <code>maxMinTimesSum2D</code>, it is the product<br>If there is no rectangle, <code>area</code> is 0, and the other fields are -1</td><td class=time>—<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ad23aac4"><td><code>largestHistogramRectangle(h)</code><br><code class="more">HistogramRectangle</code></td><td>The largest rectangle under the bars<br>If several are equally large, the one with the smallest <code>l</code>, then the smallest <code>r</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b6fe5d82"><td><code>maximalHistogramRectangles(h)</code><br><code class="more">vector&lt;HistogramRectangle&gt;</code></td><td>All maximal rectangles under the bars<br>They are sorted by <code>r</code>. For equal <code>r</code>, the higher one comes first</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="6ea1b74f"><td><code>largestBinaryRectangle(g)</code><br><code class="more">BinaryRectangle</code></td><td>The largest rectangle of ones<br>If several are equally large, the one with the smallest <code>top</code>, then the smallest <code>left</code><br>If those are equal too, the one with the smallest <code>bottom</code></td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="8caacde9"><td><code>maxZeroSubmatrix(g)</code><br><code class="more">lng</code></td><td>The area of the largest rectangle of zeros<br><span class="more">Use it if the other cells can hold any numbers, not only 1</span></td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="770f1a9c"><td><code>maximalBinaryRectangles(g)</code><br><code class="more">vector&lt;BinaryRectangle&gt;</code></td><td>All maximal rectangles of ones<br>They are sorted by <code>bottom</code>, then by <code>right</code>. After that, the higher one comes first</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)<br>O(<i>n</i> <i>m</i>) for the output</span></td></tr>
<tr data-seen="4a06ced8"><td><code>largestBinarySquare(g)</code><br><code class="more">BinaryRectangle</code></td><td>The largest square of ones<br>If several are equally large, the one with the smallest <code>top</code>, then the smallest <code>left</code></td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="fcf8ce01"><td><code>largestCheckerboardRectangle(g)</code><br><code class="more">BinaryRectangle</code></td><td>The largest rectangle with a checkerboard pattern</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i>)</span></td></tr>
<tr data-seen="606ff753"><td><code>largestCheckerboardSquare(g)</code><br><code class="more">BinaryRectangle</code></td><td>The largest square with a checkerboard pattern</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i>)</span></td></tr>
<tr data-seen="b84c4fb5"><th rowspan="4">Counting Rectangles</th><td><code>countBinaryRectangles(g)</code><br><code class="more">vector&lt;vector&lt;lng&gt;&gt;</code></td><td>The number of rectangles of ones for each size<br>Entry <code>[i][j]</code> is the number of those with <code>i + 1</code> rows and <code>j + 1</code> columns</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i>)</span></td></tr>
<tr data-seen="5a8941cd"><td><code>countBinaryRectanglesTotal(g)</code><br><code class="more">lng</code></td><td>The number of all rectangles of ones</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="5482c405"><td><code>countBinaryRectanglesAreaAtMost(g, k)</code><br><code class="more">lng</code></td><td>The number of rectangles of ones with at most <code>k</code> cells</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i>)</span></td></tr>
<tr data-seen="d234c9a4"><td><code>countBinarySquares(g)</code><br><code class="more">lng</code></td><td>The number of all squares of ones</td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="25887980"><th rowspan="2">Minimum Times Sum</th><td><code>maxMinTimesSum(h)</code><br><code class="more">HistogramRectangle</code></td><td>The range of the list with the greatest product of its minimum and its sum<br>If several are equally good, the one with the smallest <code>l</code>, then the smallest <code>r</code><br>If every product is 0, there is no such range, and <code>l</code> and <code>r</code> are -1</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="bc5d9042"><td><code>maxMinTimesSum2D(g)</code><br><code class="more">BinaryRectangle</code></td><td>The rectangle of the grid with the greatest product of its minimum and its sum<br>If several are equally good, the one with the smallest <code>top</code>, then the smallest <code>left</code><br>If those are equal too, the one with the smallest <code>bottom</code><br>If every product is 0, there is no such rectangle, and <code>top</code> and <code>left</code> are -1</td><td class=time>O(<i>n</i><sup>2</sup> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`008-monotone_stack.hpp`](<../008-monotone_stack.hpp>).
3. "In `monotone_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste every piece only once, even if two functions need it.

```cpp
namespace monotone_detail {
    // Paste the pieces here, such as `histogram`.
} // namespace monotone_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="5">Nearest Smaller and Greater</th><td><code>previousSmaller</code></td><td><ol><li><code>previousSmaller</code> <span class="more">10–18</span></li></ol></td></tr>
<tr><td><code>nextSmaller</code></td><td><ol><li><code>nextSmaller</code> <span class="more">22–30</span></li></ol></td></tr>
<tr><td><code>previousGreater</code></td><td><ol><li><code>previousSmaller</code> <span class="more">10–18</span></li><li><code>previousGreater</code> <span class="more">33–35</span></li></ol></td></tr>
<tr><td><code>nextGreater</code></td><td><ol><li><code>nextSmaller</code> <span class="more">22–30</span></li><li><code>nextGreater</code> <span class="more">38–40</span></li></ol></td></tr>
<tr><td><code>nextGreaterDistanceSum</code></td><td><ol><li><code>nextSmaller</code> <span class="more">22–30</span>, <code>nextGreater</code> <span class="more">38–40</span></li><li><code>nextGreaterDistanceSum</code> <span class="more">43–47</span></li></ol></td></tr>
<tr><th rowspan="2">Sliding Windows</th><td><code>slidingMinimum</code></td><td><ol><li><code>slidingMinimum</code> <span class="more">54–65</span></li></ol></td></tr>
<tr><td><code>slidingMaximum</code></td><td><ol><li><code>slidingMinimum</code> <span class="more">54–65</span></li><li><code>slidingMaximum</code> <span class="more">68–70</span></li></ol></td></tr>
<tr><th rowspan="10">Largest Rectangles</th><td><code>HistogramRectangle</code></td><td><ol><li><code>HistogramRectangle</code> <span class="more">76–86</span></li></ol></td></tr>
<tr><td><code>BinaryRectangle</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li></ol></td></tr>
<tr><td><code>largestHistogramRectangle</code></td><td><ol><li><code>HistogramRectangle</code> <span class="more">76–86</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span></li><li><code>largestHistogramRectangle</code> <span class="more">181–188</span></li></ol></td></tr>
<tr><td><code>maximalHistogramRectangles</code></td><td><ol><li><code>HistogramRectangle</code> <span class="more">76–86</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span></li><li><code>maximalHistogramRectangles</code> <span class="more">192–197</span></li></ol></td></tr>
<tr><td><code>largestBinaryRectangle</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span>, <code>matrixRectangle</code> <span class="more">167–176</span></li><li><code>largestBinaryRectangle</code> <span class="more">201–203</span></li></ol></td></tr>
<tr><td><code>maxZeroSubmatrix</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>columnHeights</code> <span class="more">119–129</span>, <code>matrixRectangle</code> <span class="more">167–176</span></li><li><code>maxZeroSubmatrix</code> <span class="more">207–208</span></li></ol></td></tr>
<tr><td><code>maximalBinaryRectangles</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span></li><li><code>maximalBinaryRectangles</code> <span class="more">212–221</span></li></ol></td></tr>
<tr><td><code>largestBinarySquare</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>squareSides</code> <span class="more">132–141</span></li><li><code>largestBinarySquare</code> <span class="more">225–230</span></li></ol></td></tr>
<tr><td><code>largestCheckerboardRectangle</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span>, <code>checkerboard</code> <span class="more">157–164</span>, <code>matrixRectangle</code> <span class="more">167–176</span></li><li><code>largestBinaryRectangle</code> <span class="more">201–203</span></li><li><code>largestCheckerboardRectangle</code> <span class="more">234–236</span></li></ol></td></tr>
<tr><td><code>largestCheckerboardSquare</code></td><td><ol><li><code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>squareSides</code> <span class="more">132–141</span>, <code>checkerboard</code> <span class="more">157–164</span></li><li><code>largestBinarySquare</code> <span class="more">225–230</span></li><li><code>largestCheckerboardSquare</code> <span class="more">240–242</span></li></ol></td></tr>
<tr><th rowspan="4">Counting Rectangles</th><td><code>countBinaryRectangles</code></td><td><ol><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span></li><li><code>countBinaryRectangles</code> <span class="more">249–263</span></li></ol></td></tr>
<tr><td><code>countBinaryRectanglesTotal</code></td><td><ol><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span></li><li><code>countBinaryRectanglesTotal</code> <span class="more">267–274</span></li></ol></td></tr>
<tr><td><code>countBinaryRectanglesAreaAtMost</code></td><td><ol><li>In <code>monotone_detail</code>: <code>histogram</code> <span class="more">102–111</span>, <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>columnHeights</code> <span class="more">119–129</span></li><li><code>countBinaryRectangles</code> <span class="more">249–263</span></li><li><code>countBinaryRectanglesAreaAtMost</code> <span class="more">278–284</span></li></ol></td></tr>
<tr><td><code>countBinarySquares</code></td><td><ol><li>In <code>monotone_detail</code>: <code>isBinaryMatrix</code> <span class="more">114–116</span>, <code>squareSides</code> <span class="more">132–141</span></li><li><code>countBinarySquares</code> <span class="more">288–292</span></li></ol></td></tr>
<tr><th rowspan="2">Minimum Times Sum</th><td><code>maxMinTimesSum</code></td><td><ol><li><code>previousSmaller</code> <span class="more">10–18</span>, <code>nextSmaller</code> <span class="more">22–30</span>, <code>HistogramRectangle</code> <span class="more">76–86</span></li><li>In <code>monotone_detail</code>: <code>weightedRectangle</code> <span class="more">144–154</span></li><li><code>maxMinTimesSum</code> <span class="more">299–303</span></li></ol></td></tr>
<tr><td><code>maxMinTimesSum2D</code></td><td><ol><li><code>previousSmaller</code> <span class="more">10–18</span>, <code>nextSmaller</code> <span class="more">22–30</span>, <code>HistogramRectangle</code> <span class="more">76–86</span>, <code>BinaryRectangle</code> <span class="more">89–98</span></li><li>In <code>monotone_detail</code>: <code>weightedRectangle</code> <span class="more">144–154</span></li><li><code>maxMinTimesSum2D</code> <span class="more">307–324</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS02. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- General sliding-window aggregation is row 30 (`030-aggregation_queue.hpp`).

### Domains

- All sequence and matrix dimensions fit `int`. `less` is a pure strict weak order; "smaller" means earlier in that order.
- The matrix contract of the binary functions: a rectangular matrix of 0/1 cells, validated once at entry, and `value` in {0, 1}; empty dimensions are allowed.

### Correctness and Cost

- Each index is pushed and popped at most once. Discarded neighbour and deque candidates are dominated by nearer or better candidates.
- Sequence functions are O(n) time and space; matrix functions O(rows * cols + rows) time and O(cols) workspace. Three exceptions:
  - `maxMinTimesSum2D` takes O(n^2 * m + n) time;
  - `countBinaryRectangles` and `countBinaryRectanglesAreaAtMost` use O(n * m) space;
  - `largestCheckerboardSquare` and `largestCheckerboardRectangle` use O(n * m) space.
- The `monotone_detail` helpers cost:
  - `histogram` O(n) time and O(1) beyond the caller's reused stack; `weightedRectangle` O(n);
  - `isBinaryMatrix` O(n * m + n); `columnHeights` and `squareSides` O(n * m + n) time and O(m) space;
  - `matrixRectangle` O(n * m + n) time and O(m) space; `checkerboard` O(n * m + n) plus its two calls of `largest`, and O(n * m) for the copy.
- The histogram stack emits a span for every popped positive bar with `below`, the larger of its two neighbouring heights; the final equal-height representative inherits the full left span, and exactly the spans with `height > below` are maximal (an earlier equal bar has `below = height`).
- Every positive matrix rectangle appears in the histogram at its bottom row.

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- Rows of unequal length are read outside their ends.
- Negative heights, cells other than 0 and 1, and `k <= 0` give a meaningless result.

### previousSmaller, nextSmaller, previousGreater, nextGreater, nextGreaterDistanceSum

- **Input:** `strict = true` treats comparator-equivalent elements as not smaller; `strict = false` accepts them. `previousGreater`/`nextGreater` use `std::greater<T>`.
- **Result:** `nextGreaterDistanceSum(a, strict)` returns `sum over i of nextGreater(a, strict)[i] - i - 1` in `lng` (at most n(n - 1) / 2); with `strict = false` it is POJ 3250's count of the cows each cow sees over strictly shorter ones.
- **No Answer:** A missing previous index is -1 and a missing next index is n.
- **Cost:** The functions take O(n) time and O(n) space including the returned indices.

### slidingMinimum, slidingMaximum

- **Input:** `k > 0` is asserted.
- **Result:** `slidingMinimum`/`slidingMaximum(a, k)` return the index of the extremum of each window `[i, i + k)`, with `k > 0` asserted; `k > n` gives no windows. Equivalent extrema use the leftmost index unless `rightmost`.
- **Cost:** Workspace is O(min(n, k)) plus O(max(0, n - k + 1)) returned indices.

### HistogramRectangle, BinaryRectangle

- **Fields:** Plain result records. With no positive rectangle (including empty input), the area is 0, every coordinate is -1, and `height` is 0.

### largestHistogramRectangle

- **Input:** Nonnegative `lng` heights (asserted once at entry) and unit-width bars.
- **Result:** The `lll` area covers the full domain. The witness is `[l, r) x [0, height)`, and ties take the smallest `(l, r)`.
- **Cost:** O(n) time and space.

### maximalHistogramRectangles

- **Input:** Nonnegative `lng` heights, asserted once.
- **Result:** It returns every maximal rectangle `[l, r) x [0, height)` with `height > 0` (`height = min a[l, r)`, `a[l - 1] < height` when `l > 0`, `a[r] < height` when `r < n`) exactly once as a `HistogramRectangle` with its `lll` area, ordered by `r`, then by decreasing height.
- **Cost:** At most n results; O(n) time and space.

### largestBinaryRectangle, maxZeroSubmatrix

- **Input:** `largestBinaryRectangle(a, value)` takes a rectangular matrix of 0/1 cells, validated once at entry, and `value` in {0, 1}; empty dimensions are allowed.
- **Result:** The witness is `[top, bottom) x [left, right)`, and ties take the smallest `(top, left, bottom, right)`. `int` dimensions keep the `lng` area exact.
- **Cost:** Both take O(n * m + n) time, where the `+ n` checks row shapes even when m = 0, and O(m) workspace.
- **Uses:** `maxZeroSubmatrix(a)` is the legacy area-only adapter: any nonzero `int` blocks, and the `lng` result widens the old `int` area.

### maximalBinaryRectangles

- **Input:** The matrix contract of `largestBinaryRectangle`.
- **Result:** It returns every all-`value` rectangle that no row or column can extend in any of the four directions exactly once, as `BinaryRectangle`s ordered by bottom, then right, then decreasing height.
- **Cost:** O(n * m + n) time and O(m) workspace plus the output, which has at most n * m entries (each is reported at its bottom row by at most one popped bar).
- **Why It Works:** A rectangle emitted at its bottom row is maximal upward, left and right; it is maximal downward exactly when the next row holds a non-`value` cell inside `[l, r)`, checked with that row's prefix counts.

### largestBinarySquare, countBinarySquares

- **Input:** The matrix contract of `largestBinaryRectangle`.
- **Result:**
  - `largestBinarySquare` returns the largest all-`value` square as a `BinaryRectangle` (area = side^2), ties taking the smallest `(top, left)`, and the empty record when none exists.
  - `countBinarySquares` returns the number of all-`value` squares of every size, which fits `lng` while `n * m < 2^42` (it is at most `n * m * min(n, m)`).
- **Algorithm:** Both run the side DP `side(i, j) = 1 + min(up, left, diagonal)` over one row of O(m) state in O(n * m + n). The square side DP is the standard largest-square recurrence.

### largestCheckerboardSquare, largestCheckerboardRectangle

- **Input:** The matrix contract of `largestBinaryRectangle`, without `value`.
- **Result:** A checkerboard region has every pair of side-adjacent cells different (Luogu P1169).
- **Cost:** O(n * m + n) time and O(n * m) for the copy.
- **Algorithm:** Xoring cell `(i, j)` with `(i + j) & 1` maps checkerboards to constant regions, so the result is the better of `largestBinarySquare` or `largestBinaryRectangle` for values 0 and 1 on the transformed copy, ties taking the smallest `(top, left, bottom, right)`, and the empty record for an empty matrix.

### countBinaryRectangles, countBinaryRectanglesTotal, countBinaryRectanglesAreaAtMost

- **Input:** The matrix contract of `largestBinaryRectangle`.
- **Result:**
  - `countBinaryRectangles` returns an n x m table, `res[h - 1][w - 1]` the number of h x w all-`value` subrectangles (an empty vector for n = 0, n empty rows for m = 0), as CSES 1148 prints it, in O(n * m + n) time and the O(n * m) output.
  - `countBinaryRectanglesTotal` returns their sum in O(m) workspace and asserts `(n + 1) * (m + 1) <= 2^32`, which keeps the total `<= n(n + 1) / 2 * m(m + 1) / 2` in `lng`.
  - `countBinaryRectanglesAreaAtMost(a, k, value)` (ABC420 F) sums the table's entries with `h * w <= k` (0 for `k < 1`) under the same assertion, in O(n * m + n) time and the table's O(n * m) space.
- **Why It Works:** For each threshold `t`, the maximal runs of columns with height `>= t` are exactly the spans with `below < t <= height`. The by-size table therefore adds one run of width `W = r - l` at every height in `(below, height]` (a difference over heights, then two suffix sums over widths turn runs into `W - w + 1` placements per width), and the total adds `W(W + 1) / 2 * (height - below)`.

### maxMinTimesSum, maxMinTimesSum2D

- **Input:**
  - `maxMinTimesSum`: It asserts `a[i] >= 0` and `max(a) * sum(a)` within `lll`.
  - `maxMinTimesSum2D(a)` (ABC311 G) takes a rectangular matrix with `a >= 0` and `max * total <= LLONG_MAX` (asserted).
- **Result:**
  - `maxMinTimesSum(a)` (UVa 1619) returns the maximum over nonempty `[l, r)` of `min a[l, r) * sum a[l, r)` as a `HistogramRectangle` (`area` in `lll`, `height` the minimum), ties taking the smallest `(l, r)`, and the empty record when every product is 0.
  - `maxMinTimesSum2D` returns the best submatrix as a `BinaryRectangle`, ties taking the smallest `(top, left, bottom, right)`.
- **Algorithm:**
  - For each i the best interval with minimum `a[i]` is its maximal span from `previousSmaller` and `nextSmaller`, because extending a span with nonnegative values never lowers the sum, so `monotone_detail::weightedRectangle(a, a)` checks n spans with prefix sums in O(n).
  - For each row pair it folds column minima and sums and runs `weightedRectangle(min, sum)`, in O(n^2 * m + n) time and O(m) workspace. `weightedRectangle(h, w)` needs `w[j] > 0` where `h[j] > 0`, which column sums of nonnegative cells satisfy, so the best interval for each height is its maximal span; within a row pair its smallest `(l, r)` is the global smallest for that pair.

### Printing

- `os << x` writes the fields in declaration order separated by single spaces, `area l r height` for a `HistogramRectangle` (its `lll` area in decimal by the `<<` of `01-template.hpp`) and `area top left bottom right` for a `BinaryRectangle`; the empty record prints `0 -1 -1 0` and `0 -1 -1 -1 -1`. The `debugView` hooks (`03-cpp.md`, Printing) record the same fields as one `name: value` line each. Both take O(1) time and space.

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/008-monotone_stack_tester.py` runs the oracle suite `008-monotone_stack_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Quick mode uses histograms through length 4, matrices up to 9 cells, 10 random cases, all-ones 120x90 and staircase 60.
- Stress uses length 9, all binary matrices through 4x4 (16 cells), 500 random cases and a million-bar plateau.

| Operation | Test | Oracle |
|---|---|---|
| Neighbour functions, sliding windows | boundaries group | Ternary arrays through length 7 for all neighbour and window policies |
| Default `rightmost` | boundaries group | `slidingMinimum` and `slidingMaximum` called without the flag on every array with ties and every window, leftmost index expected |
| `largestHistogramRectangle` | histograms group | Quaternary histograms through length 7 against every interval; full `lng` heights and a 100,000-bar plateau |
| `largestBinaryRectangle`, `maxZeroSubmatrix` | matrices group | All shapes through 4x4 with at most 12 cells against every rectangle for both bits; arbitrary legacy blockers |
| Random and generic | random/generic and size-limit groups | 100 random cases, generic comparator equivalence, independent witness validation and complement symmetry; `slidingMinimum` on a half-length window over 65536 equal values (`n * k = 2^31`), leftmost `i` and rightmost `i + k - 1` expected; in full and stress mode, `slidingMinimum` with `n = k = INT_MAX` and `2^30` packed bools and a throwing comparator expects the comparator's exception (the largest admitted size and window); 11 probes |
| `maximalHistogramRectangles` | `exhaustiveFamilies`, `randomFamilies`, `scale` | O(n^2) span enumeration with the maximality test, compared exactly in order, over every histogram with heights 0..3 through length 7; its largest area equals `largestHistogramRectangle`; flat and rising closed forms |
| `maximalBinaryRectangles`, `largestBinarySquare`, `countBinarySquares`, `countBinaryRectangles`, `countBinaryRectanglesTotal` | `families` (from `exhaustiveFamilies`, `randomFamilies`), `identities`, `scale` | `bruteCensus` over every rectangle (O(n^2 m^2) with prefix sums; itself checked against a cell-by-cell count and `bruteMatrix`): the four-direction extension test, order (bottom, right, top), the square tie rule; every matrix through 4x4 with at most 12 cells for both values; 100 random matrices up to 30x30; metamorphic identities (table sum = total, diagonal sum = squares, largest side from the table, complement symmetry, default `value`); all-ones 2000x1500 and staircase-2000 closed forms |
| `nextGreaterDistanceSum` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted` | A direct scan for both `strict` settings and the default, also on strings; every array over {-1, 0, 1} through length 7 (stress 9); flat, rising and falling arrays of 10^5 against closed forms past 2^31 |
| `maxMinTimesSum` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted` | An O(n^2) scan of every interval, the exact record with the tie rule; every array over 0..3 through length 7 and over 0..4 through length 6 (stress 9 and 8; 0..4 reaches tie shapes such as `{2, 4, 1, 4, 1, 4}`); the tight `lll` bound `{LLONG_MAX, LLONG_MAX, 2}`; random values up to 2^59; reversal keeps the value; `{LLONG_MAX, LLONG_MAX}`; plateau and rising 10^5 closed forms |
| `maxMinTimesSum2D` | `exhaustiveAdopted`, `randomAdopted`, `scaleAdopted`, `binaryExtras` | An O(n^2 m^2) scan of every submatrix; every 0..2 matrix through 4x4 with at most 8 cells (stress 9); random up to 30x30 with values up to 10^8; one row or column equals `maxMinTimesSum`, transposition keeps the value, 0/1 matrices give `largestBinaryRectangle`'s area; `{{INT_MAX, INT_MAX}}`; all-equal 200x150 |
| `largestCheckerboardSquare`, `largestCheckerboardRectangle` | `binaryExtras` (through `families`), `randomAdopted`, `scaleAdopted` | Every rectangle scanned with prefix counts of equal neighbours; the complement gives the same record; near-checkerboards with random flips; 2000x1500 perfect boards of both phases, row and column stripes, constant and empty matrices |
| `countBinaryRectanglesAreaAtMost` | `families`, `identities`, `scaleAdopted` | The brute by-size table summed over h * w <= k for k from `LLONG_MIN` through cells + 1 and `LLONG_MAX`; k >= n * m gives `countBinaryRectanglesTotal`, k = 0 gives 0, k = 1 the cell count; complement and default `value`; all-ones 2000x1500 at k = n * m / 7 against a formula |
| `<<`, `debugView` of `HistogramRectangle`, `BinaryRectangle` | `printing` | Literal text of the empty records, of `largestHistogramRectangle({LLONG_MAX, LLONG_MAX})` (a 65-bit area), of a negative 71-bit area and of `largestBinaryRectangle({{1, 1}, {0, 1}})` |
| New preconditions | probes | 39 probes: `maximal-histogram-negative`, `maximal-histogram-late-negative` and the `value`, cell and ragged probes of `maximal-binary`, `square`, `count-squares`, `count-rectangles`, `total`; `value` -1 and 2 on all seven value-taking functions; negative entries, short and long rows and non-0/1 cells of the adopted operations; `min-sum-overflow` (three `LLONG_MAX`) and `min-sum-2d-overflow` (three `INT_MAX`), `legacy-short-row`, `next-smaller-max-size` (`INT_MAX + 1` packed bools, 256 MiB); 51 in all. The `(n + 1) * (m + 1) <= 2^32` bound needs about 2^31 cells and has no probe |

## Commands and Results

2026-12-23 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1. The runs were stages of the final checks of SUP35's last part ([00-comments.md](<../../96-Local Testing/Docs/00-comments.md>), Commands and Results).

| Run | Result |
|---|---|
| full, GCC 16.2.1, seed 1 | PASS, 3 configurations with 2,514,476 checks each; run 12.1 / 87.0 / 279.8 s; peak 288 MB |
| full, GCC 14.4.1, seed 1 | PASS, 3 configurations with 2,514,476 checks each; run 10.8 / 78.5 / 334.7 s; peak 287 MB |
| stress, seed 1 | PASS, 3 configurations with 24,162,312 checks each; run 20.8 / 86.7 / 463.8 s (ASan-UBSan at 64% of the 720 s limit); peak 1727 MB |
| extraction `ops`, `testers` and `lite` | PASS, 23 operations in 23 extractions on g++ and g++-14, 0 failures |
| `02-integration.py --sanitizers` | PASS, 1,686 s |

```bash
python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode stress --seed 1
python3 '96-Local Testing/05-extraction.py' ops --mode full --filter '02-Data Structures/008-monotone_stack.hpp'
python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 008-monotone_stack_tester
python3 '96-Local Testing/02-integration.py' --sanitizers
```

Coverage run (2026-12-23, header blob `8bb3b8cc1383`; `05-testing.md`, Coverage), the stage `008-monotone_stack coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # header: 198 lines with a counter in 2 builds, none never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/008-monotone_stack_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # header: 103 branches, 16 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 12, 24, 56, 121, 123, 127, 182, 193, 235, 241, 300, 308 and 312, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 116: the failure outcomes of `monotone_detail::isBinaryMatrix`, which only the assertions of `largestBinaryRectangle`, `maximalBinaryRectangles`, `countBinaryRectangles`, `largestBinarySquare`, `countBinarySquares`, `countBinaryRectanglesTotal`, `largestCheckerboardSquare` and `largestCheckerboardRectangle` call. (Line numbers of the header after the move of 2026-12-24, `Machine code` line.)

The move of 2026-12-23 (SUP51), the stage `008-monotone_stack moved`:

Machine code (2026-12-23, header blob `c306d67fde2a`, base blob `8bb3b8cc1383`): identical against 1ceac4634c98, 3 builds, 1115 functions identical, 0 printing functions differ, g++-15 15.3.0

The move of 2026-12-24 (SUP51), the stage `008-monotone_stack moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `5518a6be25c8`, base blob `c306d67fde2a`): identical against 2b2b72bd86e9, 3 builds, 1115 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `bfbb2b820c16`, base blob `5518a6be25c8`): identical against ed5217f1f54a, 3 builds, 1115 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

| Source | Use |
|---|---|
| [cp-algorithms: Minimum Stack / Minimum Queue](https://cp-algorithms.com/data_structures/stack_queue_modification.html) | Monotone deque, amortized push/pop and sliding-window extrema. |
| [cp-algorithms: Finding the largest zero submatrix](https://cp-algorithms.com/dynamic_programming/zero_matrix.html) | Row histograms and nearest barriers, equal plateaus, O(rows * columns) time and O(columns) workspace; article update 2022-06-08. |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 8 | Sliding windows. |
| [suisen maximum_rectangle](https://suisen-cp.github.io/cp-library-cpp/library/algorithm/maximum_rectangle.hpp), maximum_square; tko919 maximalrect | Half-open witnesses and the zero-count filter for maximal rectangles: `largestBinarySquare`, `maximalHistogramRectangles`, `maximalBinaryRectangles`. |
| [CSES 1148](https://cses.fi/problemset/task/1148), 3413, 3414 | Per-size rectangle table, total squares, total rectangles: `countBinaryRectangles`, `countBinarySquares`, `countBinaryRectanglesTotal`. |
| [OI Wiki: 悬线法](https://oi-wiki.org/misc/hoverline/) (UVa 1619, Luogu P1169) | Max of min times sum, the checkerboard parity xor: `maxMinTimesSum`, `largestCheckerboardSquare`, `largestCheckerboardRectangle`. |
| [OI Wiki: 单调栈](https://raw.githubusercontent.com/OI-wiki/OI-wiki/master/docs/ds/monotonic-stack.md) (POJ 3250) | Sum of next-greater distances: `nextGreaterDistanceSum`. |
| [AtCoder ABC420 F](https://atcoder.jp/contests/abc420/tasks/abc420_f), [ABC311 G](https://atcoder.jp/contests/abc311/tasks/abc311_g) | Rectangles of area at most K; subgrid sum times minimum: `countBinaryRectanglesAreaAtMost`, `maxMinTimesSum2D`. |

## Limits and Handoffs

None.

## Aliases

单调队列/单调栈优化, 单调栈, 单调队列, 悬线法, 滑动窗口最值, 直方图最大矩形, 最大子矩形, 最大全零子矩阵, 下一个更大元素, 单调堆栈; maximal rectangles, 极大子矩形, largest square, 最大正方形, count rectangles, 子矩形计数, 全1子矩形个数, feel good, 区间最小值乘区间和, 棋盘制作, checkerboard rectangle, bad hair day.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit, 11 findings fixed, full and stress passed on g++; the independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-13: DS02 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-10-14: floor check, full (seed 20261014) passed on g++-14.
- 2026-11-07: SUP24 added Chinese names to the search aliases (`grab --find`): OI Wiki's page titles and common names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); `悬线法` names a related technique answering the same queries, kept as a search synonym (user decision 2026-11-07); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS02 added `largestBinarySquare`, `countBinarySquares`, `maximalHistogramRectangles`, `maximalBinaryRectangles`, `countBinaryRectangles`, `countBinaryRectanglesTotal` (the histogram helper now reports each span's neighbour floor) and, adopted by user decision after the review, `countBinaryRectanglesAreaAtMost`, `largestCheckerboardSquare`, `largestCheckerboardRectangle`, `maxMinTimesSum`, `maxMinTimesSum2D`, `nextGreaterDistanceSum`. The tests found `maxMinTimesSum2D`'s assert-only locals breaking the `-DNDEBUG -Werror` build (fixed). Tests added and a redundant last-row check removed; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish`, header unchanged: the half-length window check, the `next-smaller-max-size` probe and the largest admitted windows with a throwing comparator added; DS02 sources recorded; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: tests added: the default-`rightmost` window checks, the `value` -1 and 2 probes, the tight `lll` bound, `legacy-short-row`, the 0..4 tie arrays, the half-length window, `next-smaller-max-size`, the largest admitted windows.
- 2026-11-27: DS02 limits recheck: the scope boundary moved from Limits and Handoffs to Contracts (Scope), the legacy `maxZeroSubmatrix` sentence dropped as already stated there; headers and tests unchanged.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: no struct of the header has a helper member function, so it holds no `protected:`. Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 286 MB) and g++-14 (peak 1169 MB), one stress round (peak 1889 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-23: SUP35, last part: the `lll` area printed by the template's `<<`; full suite passed on g++ and g++-14, stress passed, with the coverage run.
- 2026-12-23: SUP51: the Overview, the group labels and the order of the header's functions (only blocks moved, and `monotone_detail` opens where its first user stands), and the rest of this document in the shape of `02-structure.md` (Header Documents). The run tables of 2026-11-10 (SUP25) and 2026-11-12 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 87 items and failed none, with all tasks right. After the final review of the same day, a new reader read the 17 changed items and failed 1; the last one read 3 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
