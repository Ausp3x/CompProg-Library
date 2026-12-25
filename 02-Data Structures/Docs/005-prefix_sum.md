# 005-prefix_sum.hpp

## Overview

This header has two kinds of structs. The first kind finds the sum of any part of a list or grid that does not change. The second kind does the reverse: you add numbers to many ranges, and read the finished list at the end. Almost every sum and every change takes only a few steps, however large the range is. There are versions for more dimensions, other operations, lists that repeat, and triangles and diamonds in a grid. If you must change and read in any order, use [`Fenwick`](002-fenwick.md). Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Range `[l, r)`:** the positions from `l` up to `r - 1`, where the first element has position 0. The range `[1, 4)` holds the positions 1, 2, and 3. If a problem counts from 1 and includes both ends, its range from `l` to `r` is `[l - 1, r)` here.
- **Prefix:** the elements from the start of a list up to some position. The prefix of length 2 of the list 3, 1, 4 is 3, 1.
- **Operation:** a struct from [`000-monoids.hpp`](000-monoids.md) whose function `op` combines two values. `Sum<int>` adds them, and `Min<int>` takes the smaller one.
- **Product:** what an operation gives for several elements together. It need not be a multiplication.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the sum of a range</td><td><code>PrefixSum&lt;lng&gt; p(a)</code><br><code>p.sum(l, r)</code></td><td class=mid><a href="#prefix-sums">Prefix Sums</a></td></tr>
<tr><td>Find the sum of a rectangle in a grid</td><td><code>PrefixSum2D&lt;lng&gt; p2(grid)</code><br><code>p2.sum(x1, y1, x2, y2)</code></td><td class=mid><a href="#prefix-sums">Prefix Sums</a></td></tr>
<tr><td>Add a number to many ranges, and then read the whole list</td><td><code>DifferenceArray&lt;lng&gt; d(n)</code><br><code>d.add(l, r, x)</code><br><code>d.values()</code></td><td class=mid><a href="#difference-arrays">Difference Arrays</a></td></tr>
<tr><td>Add numbers that grow by equal steps to a range, such as 5, 7, and 9</td><td><code>DifferenceArray&lt;lng&gt; d(n)</code><br><code>d.addArithmetic(l, r, x, step)</code></td><td class=mid><a href="#difference-arrays">Difference Arrays</a></td></tr>
<tr><td>Read the elements from left to right, and add numbers to later ranges in between</td><td><code>OnlineDifferenceArray&lt;lng&gt; o(n)</code><br><code>o.get(i)</code><br><code>o.add(l, r, x)</code></td><td class=mid><a href="#difference-arrays">Difference Arrays</a></td></tr>
<tr><td>Find the xor of a range</td><td><code>PrefixProduct&lt;Xor&lt;int&gt;&gt; g(a)</code><br><code>g.prod(l, r)</code></td><td class=mid><a href="#prefix-products">Prefix Products</a></td></tr>
<tr><td>For each element, multiply or combine all the others</td><td><code>PrefixProductCompanion::productsExceptSelf&lt;M&gt;(a)</code></td><td class=mid><a href="#prefix-products">Prefix Products</a></td></tr>
<tr><td>Find the sum of the positions <code>k</code>, <code>k + step</code>, <code>k + 2 * step</code>, and so on, in a range</td><td><code>StepSum&lt;lng&gt; s(a, step)</code><br><code>s.sum(k, l, r)</code></td><td class=mid><a href="#periodic-sums">Periodic Sums</a></td></tr>
<tr><td>Find the sum of a range of a list that repeats without end</td><td><code>PeriodicPrefixSum&lt;lng&gt; c(a)</code><br><code>c.sum(l, r)</code></td><td class=mid><a href="#periodic-sums">Periodic Sums</a></td></tr>
<tr><td>Find the sum of a diamond in a grid: all cells within <code>r</code> steps of one cell</td><td><code>RhombusSum&lt;lng&gt; h(grid)</code><br><code>h.sum(x, y, r)</code></td><td class=mid><a href="#grid-shapes">Grid Shapes</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/005-prefix_sum.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### Prefix Sums

```cpp
// Make a list, a grid with 3 rows and 3 columns, and a 3D array of size 2 x 2 x 2.
vector<lng> a = {3, 1, 4, 1, 5};
vector<vector<lng>> grid = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
vector<vector<vector<lng>>> cube = {{{1, 2}, {3, 4}}, {{5, 6}, {7, 8}}};

// Find the sum of the positions 1, 2, and 3 of the list, which is 1 + 4 + 1.
PrefixSum<lng> p(a);
p.sum(1, 4);           // = 6

// Find the sum of the first 3 elements, which is 3 + 1 + 4.
p.prefixSum(3);        // = 8

// Append the element 9. Find the sum of the last two elements, which is 5 + 9.
p.push(9);
p.sum(4, 6);           // = 14

// Find the sum of the rows 0 and 1 in the columns 1 and 2, which is 2 + 3 + 5 + 6.
// The first two arguments are where the rectangle starts, and the others are where it stops.
PrefixSum2D<lng> p2(grid);
p2.sum(0, 1, 2, 3);    // = 16

// Find the sum of the cells in the first 1 row and the first 2 columns.
p2.prefixSum(1, 2);    // = 3
```

```cpp
// Find the sum of a box in the 3D array: all cells whose third coordinate is 1.
// The first three arguments are where the box starts, and the others are where it stops.
PrefixSum3D<lng> p3(cube);
p3.sum(0, 0, 1, 2, 2, 2);    // = 20

// Find the sum of the box that starts at (0, 0, 0) and has the size 1 x 2 x 2.
p3.prefixSum(1, 2, 2);       // = 10

// Use an array with any number of dimensions. This one has 2 rows and 3 columns.
// Give all cells in one list, row after row, and then the size of each dimension.
vector<lng> cells = {1, 2, 3, 4, 5, 6};
vector<int> shape = {2, 3};
PrefixSumND<lng> pn(cells, shape);

// Find the sum of the rows 0 and 1 in the columns 1 and 2. Then find the sum of the first row
// in its first 2 columns.
pn.sum({0, 1}, {2, 3});      // = 16
pn.prefixSum({1, 2});        // = 3
```

```cpp
// Take the first 3 elements of the list `a`, which are 3, 1, 4. Their nonempty ranges are 3, 1, 4,
// then 3 1 and 1 4, and then 3 1 4. Find the sum of each range, and add up all these sums.
SubarraySums<lng> v(a);
v.sum(0, 3);    // = 25
```

#### Difference Arrays

```cpp
// Start with a list of 5 zeros. Add 10 to the positions 1, 2, and 3.
DifferenceArray<lng> d(5);
d.add(1, 4, 10);

// Add 1, 3, 5, 7, and 9 to the positions 0 to 4, respectively.
// The last two arguments are the first number, 1, and the step, 2.
d.addArithmetic(0, 5, 1, 2);
d.values();    // = {1, 13, 15, 17, 9}

// Set all elements back to zero.
d.clear();
d.values();    // = {0, 0, 0, 0, 0}

// Start with the list 3, 1, 4, 1, 5, and add 1 to the first two elements.
DifferenceArray<lng> e(a);
e.add(0, 2, 1);
e.values();    // = {4, 2, 4, 1, 5}
```

```cpp
// Start with a grid of zeros that has 2 rows and 3 columns.
// Add 5 to the cells in the rows 0 and 1 and in the columns 1 and 2.
DifferenceArray2D<lng> d2(2, 3);
d2.add(0, 1, 2, 3, 5);
d2.values();    // = {{0, 5, 5}, {0, 5, 5}}

// Start with a 3D array of zeros of size 2 x 1 x 2. Add 4 to all cells whose third coordinate is 1.
DifferenceArray3D<lng> d3(2, 1, 2);
d3.add(0, 0, 1, 2, 1, 2, 4);
d3.values();    // = {{{0, 4}}, {{0, 4}}}

// Start with a grid of zeros that has 2 rows and 3 columns. Add 7 to the columns 1 and 2.
// The result lists all cells, row after row.
vector<int> shape = {2, 3};
DifferenceArrayND<lng> dn(shape);
dn.add({0, 1}, {2, 3}, 7);
dn.values();    // = {0, 7, 7, 0, 7, 7}
```

```cpp
// This struct lets you read elements between the changes, from left to right.
// Start with 4 zeros, add 2 to the positions 0 to 2, and read position 0.
OnlineDifferenceArray<lng> o(4);
o.add(0, 3, 2);
o.get(0);      // = 2

// You may now change only positions greater than 0. Add 5 to the positions 1 to 3.
o.add(1, 4, 5);
o.get(1);      // = 7

// Add 1 to position 2, and 2 to position 3.
o.addArithmetic(2, 4, 1, 1);
o.values();    // = {2, 7, 8, 7}
```

```cpp
// Add numbers that a polynomial gives. The struct starts with 5 zeros here, and it allows
// polynomials of degree 2 or less.
PolynomialDifferenceArray<lng> q(5, 2);

// Add i * i + 1 for i = 0, 1, 2, 3 to the positions 1 to 4, which adds 1, 2, 5, 10.
// The third argument is the degree of the polynomial.
q.addPolynomial(1, 5, 2, [](lng i) { return i * i + 1; });
q.values();    // = {0, 1, 2, 5, 10}

// Add the binomial coefficients C(1, 1), C(2, 1), and C(3, 1) to the positions 0, 1, and 2.
// These are 1, 2, and 3. The last argument is the second number of each, which is 1.
q.addBinomial(0, 3, 1);
q.values();    // = {1, 3, 5, 5, 10}

// Add 1 to a triangle in a grid of 3 rows and 3 columns. Its top is the cell (0, 0).
// Below the top are 2 more rows, and each has one more cell than the row above.
TriangleDifferenceArray<lng> w(3, 3);
w.add(0, 0, 2, 1);
w.values();    // = {{1, 0, 0}, {1, 1, 0}, {1, 1, 1}}
```

#### Prefix Products

```cpp
// Include one more header. It holds `Xor`, `Mul`, `Gcd`, and many other operations.
#include "02-Data Structures/000-monoids.hpp"

// Find the xor of the positions 1 and 2 of the list 5, 1, 7, which is 1 ^ 7.
PrefixProduct<Xor<int>> g({5, 1, 7});
g.prod(1, 3);                                                       // = 6

// Find the xor of the first 2 elements, which is 5 ^ 1.
g.prefixProd(2);                                                    // = 4

// Append the element 2. Find the xor of the last two elements, which is 7 ^ 2.
g.push(2);
g.prod(2, 4);                                                       // = 5

// For each position, multiply all the other elements. For position 0, this is 3 * 0.
PrefixProductCompanion::productsExceptSelf<Mul<lng>>({2, 3, 0});    // = {0, 0, 6}

// Leave out the positions 1 and 2 of the list 12, 18, 8, 20.
// Find the greatest common divisor of the rest, 12 and 20.
PrefixSuffixProduct<Gcd<lng>> b({12, 18, 8, 20});
b.prodExcept(1, 3);                                                 // = 4
```

#### Periodic Sums

```cpp
// Find the sum of every second element of the list 3, 1, 4, 1, 5, which is 3 + 4 + 5.
// The 2 is the step. The arguments of `sum` are the remainder of the positions, 0, and the range.
StepSum<lng> s(a, 2);
s.sum(0, 0, 5);        // = 12

// Repeat the list without end: 3, 1, 4, 1, 5, 3, 1, 4, 1, 5, and so on.
// Find the sum of the positions 3 to 11.
PeriodicPrefixSum<lng> c(a);
c.sum(3, 12);          // = 24

// Repeat the grid without end in both directions. Find the sum of the first 6 rows and 6 columns.
PeriodicPrefixSum2D<lng> c2(grid);
c2.sum(0, 0, 6, 6);    // = 180
```

#### Grid Shapes

```cpp
// Find the sum of a diamond: the cell (1, 1) and all cells at most 1 step away from it.
// The arguments are the row, the column, and the number of steps.
RhombusSum<lng> h(grid);
h.sum(1, 1, 1);                   // = 25

// Start at the cell (0, 0), and go down to the right. Find the sum of 3 cells: 1 + 5 + 9.
DiagonalPrefixSum<lng> f(grid);
f.diagonalSum(0, 0, 3);           // = 15

// Start at the cell (0, 2), and go down to the left. Find the sum of 2 cells: 3 + 5.
f.antiDiagonalSum(0, 2, 2);       // = 8

// Find the sum of the cells that are exactly 1 step away from (1, 1): 2 + 4 + 6 + 8.
f.rhombusBorderSum(1, 1, 1);      // = 20

// Find the sum of a triangle: 1 2 3 in the first row, 4 5 in the second row, and 7 in the third.
// From its right angle at (0, 0), it reaches 2 cells further. The two 1s mean down and right.
TrianglePrefixSum<lng> t(grid);
t.triangleSum(0, 0, 2, 1, 1);     // = 22

// Find the sum of a pyramid with its top at (0, 1) and 1 more row below: 2 + 4 + 5 + 6.
t.pyramidSum(0, 1, 1);            // = 17

// Find the sum of a pyramid that stands on its tip (2, 1), with 1 more row above: 8 + 4 + 5 + 6.
t.invertedPyramidSum(2, 1, 1);    // = 23

// Find the sum of a diamond around the corner (0, 0): 1 + 2 + 4. Cells outside the grid count as 0.
t.rhombusSum(0, 0, 1);            // = 7
```

```cpp
// This struct has the same functions and needs less memory, but it takes longer for large shapes.
TrianglePrefixSumSimple<lng> u(grid);
u.triangleSum(0, 0, 2, 1, 1);     // = 22
u.pyramidSum(0, 1, 1);            // = 17
u.invertedPyramidSum(2, 1, 1);    // = 23
u.rhombusSum(0, 0, 1);            // = 7
```

### Good to Know

The most important points come first.

- **Large numbers:** every sum that a struct stores must fit the type `T`, even if your answers are small. With elements up to 10^9, a `SubarraySums<lng>` is enough for about 2000 elements. If the answer is asked modulo `P`, use [`ModIntMini<P>`](../../01-Core/Docs/08-modintmini.md) in place of `lng`.
- **Element type:** `PrefixSum<lng>` needs a `vector<lng>`. A `vector<int>` does not compile, so copy it first: `vector<lng> b(a.begin(), a.end())`.
- **Valid ranges:** in a list of length `n`, a range needs `0 <= l <= r <= n`. Otherwise the program stops at an `assert`. In the two periodic structs, `r` can be greater than `n`. Diamonds, triangles, and pyramids may reach over the edge of the grid, where cells count as 0.
- **Changing too late:** after `get(i)`, an `OnlineDifferenceArray` allows changes only at positions greater than `i`. Otherwise the program stops at an `assert`.
- **Operations with `inv`:** `prod(l, r)` of a `PrefixProduct` needs an operation that can be undone, such as `Sum` or `Xor`. It does not compile with `Min`, `Max`, or `Gcd`. For these, use [`SparseTable`](004-sparsetable.md).
- **Reading too early:** `values()` goes through the whole list each time, so call it after the last change.
- **Copies:** each struct copies your list. If you change the list later, the answers stay the same.
- **Printing:** `cout << x` writes the values, one row of a grid per line. A `PrefixSuffixProduct` writes its products of prefixes and of suffixes instead.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.
- **Amortized:** the average over all calls, so a single call can take longer.

**Names in the Calls:**

- **`G`:** an operation with the function `inv`, such as `Xor<int>`
- **`K`:** the greatest degree of a polynomial that you add
- **`M`:** any operation, such as `Gcd<lng>`
- **`S`:** the type of the elements that the operation combines, such as `int`
- **`T`:** the type of the elements, such as `lng`

**Symbols in the Last Column:**

- ***d*:** the number of dimensions of a `PrefixSumND` or a `DifferenceArrayND`
- ***k*:** the size of a 3D array in its third dimension
- ***m*:** the number of columns
- ***N*:** the number of cells of an array with *d* dimensions, as if each dimension were one longer
- ***n*:** the length of the list, or the number of rows
- ***p*:** the argument `k` of one `addPolynomial` or `addBinomial`
- ***r*:** the size of a shape in a grid

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="0dcf36d1"><th rowspan="19">Prefix Sums</th><td><code>PrefixSum&lt;lng&gt; p(a)</code><br><code>PrefixSum&lt;lng&gt; p = {3, 1, 4}</code></td><td>A table for the sums of the list</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="0dcf36d1"><td><code>PrefixSum&lt;lng&gt; p(n)</code></td><td>A list of <code>n</code> zeros<br><span class="more">Use it with <code>n</code> = 0 when you append the elements one by one with <code>p.push(x)</code></span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="dc2326a2" data-bound="U; O(1)"><td><code>p.push(x)</code><br><code class="more">void</code></td><td>Appends the element <code>x</code></td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6e2f1fed" data-bound="Q; O(1)"><td><code>p.prefixSum(r)</code><br><code class="more">T</code></td><td>The sum of the first <code>r</code> elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="306b31e9" data-bound="Q; O(1)"><td><code>p.sum(l, r)</code><br><code class="more">T</code></td><td>The sum of the range <code>[l, r)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8aff7b01"><td><code>PrefixSum2D&lt;lng&gt; p2(grid)</code></td><td>A table for the sums of a grid, whose rows must have the same length</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="8aff7b01"><td><code>PrefixSum2D&lt;lng&gt; p2(n, m)</code></td><td>A grid of zeros with <code>n</code> rows and <code>m</code> columns</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="e70398e4" data-bound="Q; O(1)"><td><code>p2.prefixSum(x, y)</code><br><code class="more">T</code></td><td>The sum of the cells in the first <code>x</code> rows and the first <code>y</code> columns</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5d90b9e9" data-bound="Q; O(1)"><td><code>p2.sum(x1, y1, x2, y2)</code><br><code class="more">T</code></td><td>The sum of the cells in the rows <code>x1</code> to <code>x2 - 1</code> and the columns <code>y1</code> to <code>y2 - 1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="75767966"><td><code>PrefixSum3D&lt;lng&gt; p3(cube)</code></td><td>A table for the sums of a 3D array</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1) (<i>k</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1) (<i>k</i> + 1))</span></td></tr>
<tr data-seen="75767966"><td><code>PrefixSum3D&lt;lng&gt; p3(n, m, k)</code></td><td>A 3D array of zeros of size <code>n</code> x <code>m</code> x <code>k</code></td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1) (<i>k</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1) (<i>k</i> + 1))</span></td></tr>
<tr data-seen="616bb1ef" data-bound="Q; O(1)"><td><code>p3.prefixSum(x, y, z)</code><br><code class="more">T</code></td><td>The sum of the box from <code>(0, 0, 0)</code> to <code>(x - 1, y - 1, z - 1)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5e6f17af" data-bound="Q; O(1)"><td><code>p3.sum(x1, y1, z1, x2, y2, z2)</code><br><code class="more">T</code></td><td>The sum of the cells <code>(x, y, z)</code> in a box<br><code>x</code> goes from <code>x1</code> to <code>x2 - 1</code>, <code>y</code> from <code>y1</code> to <code>y2 - 1</code>, and <code>z</code> from <code>z1</code> to <code>z2 - 1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f025b80c" data-bound="S; M; k -&gt; d"><td><code>PrefixSumND&lt;lng&gt; pn(cells, shape)</code></td><td>A table for the sums of an array with any number of dimensions<br><code>shape</code> lists the length of each dimension<br><code>cells</code> lists all cells, and the last coordinate changes fastest</td><td class=time>O(<i>N</i> log&nbsp;<i>N</i> + <i>d</i>)<br><span class="more">O(<i>N</i> + <i>d</i>)</span></td></tr>
<tr data-seen="f025b80c" data-bound="S; M; k -&gt; d"><td><code>PrefixSumND&lt;lng&gt; pn(shape)</code></td><td>A table for an array of zeros, where <code>shape</code> lists the length of each dimension</td><td class=time>O(<i>N</i> log&nbsp;<i>N</i> + <i>d</i>)<br><span class="more">O(<i>N</i> + <i>d</i>)</span></td></tr>
<tr data-seen="c4c310ed" data-bound="O(d); O(1)"><td><code>pn.prefixSum(c)</code><br><code class="more">T</code></td><td>The sum of the cells whose coordinate <code>i</code> goes from 0 to <code>c[i] - 1</code>, for each <code>i</code></td><td class=time>O(<i>d</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="94dd3874" data-bound="O(2^d); O(d)"><td><code>pn.sum(lo, hi)</code><br><code class="more">T</code></td><td>The sum of the cells whose coordinate <code>i</code> goes from <code>lo[i]</code> to <code>hi[i] - 1</code>, for each <code>i</code></td><td class=time>O(2<sup><i>d</i></sup>)<br><span class="more">O(<i>d</i>)</span></td></tr>
<tr data-seen="68f32782"><td><code>SubarraySums&lt;lng&gt; v(a)</code></td><td>A table for the sums of all ranges inside a range</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8e605b1c" data-bound="Q; O(1)"><td><code>v.sum(l, r)</code><br><code class="more">T</code></td><td>Adds up the sums of all nonempty ranges that are inside the range <code>[l, r)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="05ec5633"><th rowspan="36">Difference Arrays</th><td><code>DifferenceArray&lt;lng&gt; d(a)</code><br><code>DifferenceArray&lt;lng&gt; d = {3, 1, 4}</code></td><td>A list that starts with the given elements</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="05ec5633"><td><code>DifferenceArray&lt;lng&gt; d(n)</code></td><td>A list of <code>n</code> zeros<br><span class="more">Use it when you read the list only after the last change</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="31d55d45" data-bound="O(1); O(1)"><td><code>d.add(l, r, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to each element of the range <code>[l, r)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8def7540" data-bound="O(1), O(n) for the first call; O(1), O(n) for the first call"><td><code>d.addArithmetic(l, r, x, step)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at position <code>l</code>, <code>x + step</code> at <code>l + 1</code>, and so on, up to position <code>r - 1</code></td><td class=time>O(1)<br>O(<i>n</i>) for the first call<br><span class="more">O(1)<br>O(<i>n</i>) for the first call</span></td></tr>
<tr data-seen="bbc8c197" data-bound="O(n); O(1)"><td><code>d.clear()</code><br><code class="more">void</code></td><td>Sets all elements to zero<br>The next <code>d.addArithmetic</code> is then as slow as the first one</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c0ab7d22" data-bound="Q; O(n)"><td><code>d.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>The list after all changes</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="84a83d75"><td><code>DifferenceArray2D&lt;lng&gt; d2(grid)</code></td><td>A grid that starts with the given cells</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="84a83d75"><td><code>DifferenceArray2D&lt;lng&gt; d2(n, m)</code></td><td>A grid of zeros with <code>n</code> rows and <code>m</code> columns, for changes of rectangles</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="b46bd781" data-bound="U; O(1)"><td><code>d2.add(x1, y1, x2, y2, w)</code><br><code class="more">void</code></td><td>Adds <code>w</code> to the cells in the rows <code>x1</code> to <code>x2 - 1</code> and the columns <code>y1</code> to <code>y2 - 1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f7d3efba"><td><code>d2.clear()</code><br><code class="more">void</code></td><td>Sets all cells to zero</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O(1)</span></td></tr>
<tr data-seen="56645459" data-bound="Q; O((n + 1) * (m + 1))"><td><code>d2.values()</code><br><code class="more">vector&lt;vector&lt;T&gt;&gt;</code></td><td>The grid after all changes of rectangles</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="33b480fd"><td><code>DifferenceArray3D&lt;lng&gt; d3(cube)</code></td><td>A 3D array that starts with the given cells</td><td class=time>O(<i>n</i> <i>m</i> <i>k</i> + <i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i> <i>k</i>)</span></td></tr>
<tr data-seen="33b480fd"><td><code>DifferenceArray3D&lt;lng&gt; d3(n, m, k)</code></td><td>A 3D array of zeros of size <code>n</code> x <code>m</code> x <code>k</code>, for changes of boxes</td><td class=time>O(<i>n</i> <i>m</i> <i>k</i> + <i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i> <i>k</i>)</span></td></tr>
<tr data-seen="2600ed5b" data-bound="U; O(1)"><td><code>d3.add(x1, y1, z1, x2, y2, z2, w)</code><br><code class="more">void</code></td><td>Adds <code>w</code> to the cells <code>(x, y, z)</code> in a box<br><code>x</code> goes from <code>x1</code> to <code>x2 - 1</code>, <code>y</code> from <code>y1</code> to <code>y2 - 1</code>, and <code>z</code> from <code>z1</code> to <code>z2 - 1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="31c21b05"><td><code>d3.clear()</code><br><code class="more">void</code></td><td>Sets all cells of the 3D array to zero</td><td class=time>O(<i>n</i> <i>m</i> <i>k</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="77153091" data-bound="Q; O(n * m * k + n * m + n)"><td><code>d3.values()</code><br><code class="more">vector&lt;vector&lt;vector&lt;T&gt;&gt;&gt;</code></td><td>The 3D array after all changes</td><td class=time>O(<i>n</i> <i>m</i> <i>k</i> + <i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i> <i>k</i> + <i>n</i> <i>m</i> + <i>n</i>)</span></td></tr>
<tr data-seen="727a4660" data-bound="S; M; k -&gt; d"><td><code>DifferenceArrayND&lt;lng&gt; dn(cells, shape)</code></td><td>An array with any number of dimensions that starts with the given cells<br><code>shape</code> lists the length of each dimension<br><code>cells</code> lists all cells, and the last coordinate changes fastest</td><td class=time>O(<i>N</i> log&nbsp;<i>N</i> + <i>d</i>)<br><span class="more">O(<i>N</i> + <i>d</i>)</span></td></tr>
<tr data-seen="727a4660" data-bound="S; M; k -&gt; d"><td><code>DifferenceArrayND&lt;lng&gt; dn(shape)</code></td><td>An array of zeros, where <code>shape</code> lists the length of each dimension<br><span class="more">Use it when you add numbers to many boxes, and read the cells at the end</span></td><td class=time>O(<i>N</i> log&nbsp;<i>N</i> + <i>d</i>)<br><span class="more">O(<i>N</i> + <i>d</i>)</span></td></tr>
<tr data-seen="37b05b35" data-bound="O(2^d); O(d)"><td><code>dn.add(lo, hi, w)</code><br><code class="more">void</code></td><td>Adds <code>w</code> to the cells whose coordinate <code>i</code> goes from <code>lo[i]</code> to <code>hi[i] - 1</code>, for each <code>i</code></td><td class=time>O(2<sup><i>d</i></sup>)<br><span class="more">O(<i>d</i>)</span></td></tr>
<tr data-seen="a0c7fb0e"><td><code>dn.clear()</code><br><code class="more">void</code></td><td>Sets the cells of every dimension to zero</td><td class=time>O(<i>N</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ed927c27" data-bound="Q; O(N + d); k -&gt; d"><td><code>dn.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>A list of all cells after all changes</td><td class=time>O(<i>N</i> log&nbsp;<i>N</i> + <i>d</i>)<br><span class="more">O(<i>N</i> + <i>d</i>)</span></td></tr>
<tr data-seen="bd5aa3ef"><td><code>OnlineDifferenceArray&lt;lng&gt; o(a)</code><br><code>OnlineDifferenceArray&lt;lng&gt; o(n)</code></td><td>A list that starts with the elements of <code>a</code>, or with <code>n</code> zeros<br><span class="more">Use it when a change depends on elements further left, as in many dynamic programs</span></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="1fa2724b" data-bound="O(1); O(1)"><td><code>o.add(l, r, x)</code><br><code class="more">void</code></td><td>Adds <code>x</code> to each element of the range <code>[l, r)</code><br>The range must start after the last position that you read</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e11aeb12" data-bound="O(1), O(n) for the first call; O(1), O(n) for the first call"><td><code>o.addArithmetic(l, r, x, step)</code><br><code class="more">void</code></td><td>Adds <code>x</code> at position <code>l</code>, <code>x + step</code> at <code>l + 1</code>, and so on, up to position <code>r - 1</code><br>The range must start after the last position that you read</td><td class=time>O(1)<br>O(<i>n</i>) for the first call<br><span class="more">O(1)<br>O(<i>n</i>) for the first call</span></td></tr>
<tr data-seen="2f954a50" data-bound="O(n); O(1)"><td><code>o.clear()</code><br><code class="more">void</code></td><td>Sets all elements to zero, and allows changes at every position again<br>The next <code>o.addArithmetic</code> is then as slow as the first one</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="19e680b9" data-bound="Q; O(1)"><td><code>o.get(i)</code><br><code class="more">T</code></td><td>The element at position <code>i</code><br>After this call, you may change only positions greater than <code>i</code></td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="63a0e476"><td><code>PolynomialDifferenceArray&lt;lng&gt; q(a, K)</code><br><code>PolynomialDifferenceArray&lt;lng&gt; q({3, 1, 4}, K)</code></td><td>A list that starts with the given elements<br>Allows changes by polynomials of degree <code>K</code> or less</td><td class=time>O((<i>n</i> + 1) (<i>K</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>K</i> + 1))</span></td></tr>
<tr data-seen="63a0e476"><td><code>PolynomialDifferenceArray&lt;lng&gt; q(n, K)</code></td><td>A list of <code>n</code> zeros<br>Allows changes by polynomials of degree <code>K</code> or less<br><span class="more">Use it when the numbers that you add follow a polynomial, such as 1, 2, 5, 10</span></td><td class=time>O((<i>n</i> + 1) (<i>K</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>K</i> + 1))</span></td></tr>
<tr data-seen="ebe5ce3c" data-bound="U; O(k); k -&gt; p"><td><code>q.addPolynomial(l, r, k, f)</code><br><code class="more">void</code></td><td>Adds <code>f(0)</code> at position <code>l</code>, <code>f(1)</code> at <code>l + 1</code>, and so on, up to position <code>r - 1</code><br><code>f</code> must be a polynomial of degree <code>k</code> or less<br>It is called with numbers up to <code>r - l + k</code></td><td class=time>O(<i>p</i><sup>2</sup> + 1)<br><span class="more">O(<i>p</i>)</span></td></tr>
<tr data-seen="587b1c39" data-bound="O(k + 1) amortized; O(K); k -&gt; p"><td><code>q.addBinomial(l, r, k)</code><br><code class="more">void</code></td><td>Adds C(<code>k</code>, <code>k</code>) at position <code>l</code>, C(<code>k + 1</code>, <code>k</code>) at <code>l + 1</code>, and so on, up to <code>r - 1</code><br>If <code>k</code> is 2 or more, <code>T</code> must compute modulo a prime greater than <code>k</code><br>For example, <code>T</code> can be <code>ModIntMini&lt;998244353&gt;</code></td><td class=time>O(<i>p</i>)&nbsp;amortized<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="0e92d6b8"><td><code>q.clear()</code><br><code class="more">void</code></td><td>Sets all elements to zero, and keeps <code>K</code></td><td class=time>O((<i>n</i> + 1) (<i>K</i> + 1))<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d1010439" data-bound="Q; O(n)"><td><code>q.values()</code><br><code class="more">vector&lt;T&gt;</code></td><td>The list after all changes by polynomials and binomial coefficients</td><td class=time>O((<i>n</i> + 1) (<i>K</i> + 1))<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="5ae0e459"><td><code>TriangleDifferenceArray&lt;lng&gt; w(n, m)</code></td><td>A grid of zeros with <code>n</code> rows and <code>m</code> columns, for changes of triangles</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="d64b43d2" data-bound="U; O(1)"><td><code>w.add(x, y, r, v)</code><br><code class="more">void</code></td><td>Adds <code>v</code> to a triangle in the rows <code>x</code> to <code>x + r</code><br>Its first row is the cell <code>(x, y)</code>, and each later row has one more cell on the right<br>The whole triangle must be inside the grid</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a28f27b5"><td><code>w.clear()</code><br><code class="more">void</code></td><td>Sets all cells to zero and forgets the triangles</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O(1)</span></td></tr>
<tr data-seen="52b10c4a" data-bound="Q; O((n + 1) * (m + 1))"><td><code>w.values()</code><br><code class="more">vector&lt;vector&lt;T&gt;&gt;</code></td><td>The grid after all changes of triangles</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="612b45ef"><th rowspan="7">Prefix Products</th><td><code>PrefixProduct&lt;G&gt; g(a)</code></td><td>A table for the products of ranges, for an operation <code>G</code> that has <code>inv</code></td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="08eb22c1" data-bound="U; O(1)"><td><code>g.push(x)</code><br><code class="more">void</code></td><td>Appends the element <code>x</code> to the list</td><td class=time>O(1)&nbsp;amortized<br><span class="more">O(1)</span></td></tr>
<tr data-seen="612cf724" data-bound="Q; O(1)"><td><code>g.prefixProd(r)</code><br><code class="more">S</code></td><td>The product of the first <code>r</code> elements, from left to right<br>This also works for an operation without <code>inv</code>, such as <code>Min</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="95d04837" data-bound="Q; O(1)"><td><code>g.prod(l, r)</code><br><code class="more">S</code></td><td>The product of the range <code>[l, r)</code>, from left to right</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6d485a62"><td><code>PrefixProductCompanion::productsExceptSelf&lt;M&gt;(a)</code><br><code class="more">vector&lt;M::S&gt;</code></td><td>For each position, the product of all other elements, from left to right<br>This works for every operation, and elements may be 0</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="ffa3618a"><td><code>PrefixSuffixProduct&lt;M&gt; b(a)</code></td><td>A table for the products of a list without one of its ranges</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8e4b59f2" data-bound="Q; O(1)"><td><code>b.prodExcept(l, r)</code><br><code class="more">S</code></td><td>The product of all elements outside the range <code>[l, r)</code>, from left to right</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="be0e3f7c"><th rowspan="6">Periodic Sums</th><td><code>StepSum&lt;lng&gt; s(a, step)</code></td><td>A table for the sums of every <code>step</code>-th element of the list</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="5bde442c" data-bound="Q; O(1)"><td><code>s.sum(k, l, r)</code><br><code class="more">T</code></td><td>The sum of the positions <code>i</code> of the range <code>[l, r)</code> with <code>i % step == k</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="726a1590"><td><code>PeriodicPrefixSum&lt;lng&gt; c(a)</code></td><td>A table for the sums of the list <code>a</code>, repeated without end<br>The list must not be empty</td><td class=time>O(<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="c536780b" data-bound="Q; O(1)"><td><code>c.sum(l, r)</code><br><code class="more">T</code></td><td>The sum of the range <code>[l, r)</code> of the endless list</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a02db53c"><td><code>PeriodicPrefixSum2D&lt;lng&gt; c2(grid)</code></td><td>A table for the sums of the grid, repeated without end in both directions<br>The grid must have at least one cell</td><td class=time>O(<i>n</i> <i>m</i>)<br><span class="more">O(<i>n</i> <i>m</i>)</span></td></tr>
<tr data-seen="2df1b387" data-bound="Q; O(1)"><td><code>c2.sum(x1, y1, x2, y2)</code><br><code class="more">T</code></td><td>The sum of the rows <code>x1</code> to <code>x2 - 1</code> and the columns <code>y1</code> to <code>y2 - 1</code> of the endless grid</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fa639098"><th rowspan="16">Grid Shapes</th><td><code>RhombusSum&lt;lng&gt; h(grid)</code></td><td>A table for the sums of diamonds in a grid<br><span class="more">Use it when the grid has about as many rows as columns</span></td><td class=time>O((<i>n</i> + <i>m</i>) (<i>n</i> + <i>m</i>))<br><span class="more">O((<i>n</i> + <i>m</i>) (<i>n</i> + <i>m</i>))</span></td></tr>
<tr data-seen="5a998aed" data-bound="Q; O(1)"><td><code>h.sum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of all cells at most <code>r</code> steps from <code>(x, y)</code>, where a step goes to a neighbour<br><span class="more">Use it for diamonds in a grid with about as many rows as columns, where it is fastest</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fa5cda30"><td><code>DiagonalPrefixSum&lt;lng&gt; f(grid)</code></td><td>A table for the sums of the diagonals of a grid</td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="656f9dc4" data-bound="Q; O(1)"><td><code>f.diagonalSum(x, y, len)</code><br><code class="more">T</code></td><td>The sum of <code>len</code> cells from <code>(x, y)</code> on, each one row down and one column to the right</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9a62a6da" data-bound="Q; O(1)"><td><code>f.antiDiagonalSum(x, y, len)</code><br><code class="more">T</code></td><td>The sum of <code>len</code> cells from <code>(x, y)</code> on, each one row down and one column to the left</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d9fc6612" data-bound="Q; O(1)"><td><code>f.rhombusBorderSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of the cells that are exactly <code>r</code> steps from <code>(x, y)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="547c3e77"><td><code>TrianglePrefixSum&lt;lng&gt; t(grid)</code></td><td>A table for the sums of triangles, pyramids, and diamonds in a grid<br><span class="more">Use it when the shapes can be large</span></td><td class=time>O((<i>n</i> + 1) (<i>m</i> + 1))<br><span class="more">O((<i>n</i> + 1) (<i>m</i> + 1))</span></td></tr>
<tr data-seen="0f77e98a" data-bound="Q; O(1)"><td><code>t.triangleSum(x, y, r, dx, dy)</code><br><code class="more">T</code></td><td>The sum of a triangle with its right angle at <code>(x, y)</code> and <code>r + 1</code> cells along both legs<br><code>dx</code> is 1 if it opens downward and -1 if upward<br><code>dy</code> is 1 if it opens to the right and -1 if to the left<br><span class="more">Use it when <code>r</code> can be large</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="62d0fbf4" data-bound="Q; O(1)"><td><code>t.pyramidSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of a pyramid with its top at <code>(x, y)</code> and <code>r</code> more rows below<br>Each row reaches one cell further on both sides than the row above<br><span class="more">Use it when <code>r</code> can be large</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="957c59fd" data-bound="Q; O(1)"><td><code>t.invertedPyramidSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of a pyramid that stands on its tip <code>(x, y)</code>, with <code>r</code> more rows above<br>Each row reaches one cell further on both sides than the row below<br><span class="more">Use it when <code>r</code> can be large</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="36c8c39e" data-bound="Q; O(1)"><td><code>t.rhombusSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of all cells at most <code>r</code> steps from <code>(x, y)</code>, where a step goes to a neighbour<br><span class="more">Use it for diamonds in a long and thin grid, or if you need the triangles anyway</span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b3db6621"><td><code>TrianglePrefixSumSimple&lt;lng&gt; u(grid)</code></td><td>A table for the sums of triangles, pyramids, and diamonds in a grid<br><span class="more">Use it when the shapes are small, or when memory is short</span></td><td class=time>O(<i>n</i> <i>m</i> + <i>n</i>)<br><span class="more">O(<i>n</i> <i>m</i> + <i>n</i>)</span></td></tr>
<tr data-seen="1b4bc8df" data-bound="Q; O(1)"><td><code>u.triangleSum(x, y, r, dx, dy)</code><br><code class="more">T</code></td><td>The sum of a triangle with its right angle at <code>(x, y)</code> and <code>r + 1</code> cells along both legs<br><code>dx</code> is 1 if it opens downward and -1 if upward<br><code>dy</code> is 1 if it opens to the right and -1 if to the left<br><span class="more">Use it when <code>r</code> is small</span></td><td class=time>O(min(<i>r</i>, <i>n</i>) + 1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="50008dc1" data-bound="Q; O(1)"><td><code>u.pyramidSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of a pyramid with its top at <code>(x, y)</code> and <code>r</code> more rows below<br>Each row reaches one cell further on both sides than the row above<br><span class="more">Use it when <code>r</code> is small</span></td><td class=time>O(min(<i>r</i>, <i>n</i>) + 1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5ce5d9e6" data-bound="Q; O(1)"><td><code>u.invertedPyramidSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of a pyramid that stands on its tip <code>(x, y)</code>, with <code>r</code> more rows above<br>Each row reaches one cell further on both sides than the row below<br><span class="more">Use it when <code>r</code> is small</span></td><td class=time>O(min(<i>r</i>, <i>n</i>) + 1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a99eb7f5" data-bound="Q; O(1)"><td><code>u.rhombusSum(x, y, r)</code><br><code class="more">T</code></td><td>The sum of all cells at most <code>r</code> steps from <code>(x, y)</code>, where a step goes to a neighbour<br><span class="more">Use it when <code>r</code> is small</span></td><td class=time>O(min(<i>r</i>, <i>n</i>) + 1)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `005-prefix_sum_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

```cpp
// Find the sum of a pyramid with its top at (0, 1) and 1 more row below: 2 + 4 + 5 + 6.
TrianglePrefixSumLite<lng> tl(vector<vector<lng>>{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}});
tl.pyramidSum(0, 1, 1);    // = 17

// Find the sum of a diamond: the cell (1, 1) and all cells at most 1 step away from it.
tl.rhombusSum(1, 1, 1);    // = 25
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. All other structs and functions of this header are short enough to copy as they are.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="081f553e"><td><code>TrianglePrefixSumLite&lt;lng&gt; tl(grid)</code></td><td>Does not check <code>r</code>, <code>dx</code>, and <code>dy</code>, so wrong arguments give wrong numbers without a warning<br>Cannot be printed with <code>cout</code></td><td class=time>61</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`005-prefix_sum.hpp`](<../005-prefix_sum.hpp>). A row under Lite File counts the lines of the Lite file.
3. "In `prefix_sum_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste your operation too, such as `Sum`. Its pieces are in the list of [`000-monoids.hpp`](000-monoids.md#copying-by-hand).
5. Paste every piece only once, even if two functions need it.

```cpp
namespace prefix_sum_detail {
    // Paste the pieces here, such as `checkedSize`.
} // namespace prefix_sum_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="5">Prefix Sums</th><td><code>PrefixSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum</code> <span class="more">81–104</span></li></ol></td></tr>
<tr><td><code>PrefixSum2D</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum2D</code> <span class="more">108–134</span></li></ol></td></tr>
<tr><td><code>PrefixSum3D</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>integrateAxes</code> <span class="more">27–33</span>, <code>shape3D</code> <span class="more">45–50</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum3D</code> <span class="more">138–169</span></li></ol></td></tr>
<tr><td><code>PrefixSumND</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>strides</code> <span class="more">9–15</span>, <code>emptyBox</code> <span class="more">18–24</span>, <code>integrateAxes</code> <span class="more">27–33</span>, <code>differentiateAxes</code> <span class="more">36–42</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSumND</code> <span class="more">173–223</span></li></ol></td></tr>
<tr><td><code>SubarraySums</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>SubarraySums</code> <span class="more">227–250</span></li></ol></td></tr>
<tr><th rowspan="7">Difference Arrays</th><td><code>DifferenceArray</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DifferenceArray</code> <span class="more">256–295</span></li></ol></td></tr>
<tr><td><code>DifferenceArray2D</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DifferenceArray2D</code> <span class="more">298–336</span></li></ol></td></tr>
<tr><td><code>DifferenceArray3D</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>integrateAxes</code> <span class="more">27–33</span>, <code>differentiateAxes</code> <span class="more">36–42</span>, <code>shape3D</code> <span class="more">45–50</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DifferenceArray3D</code> <span class="more">340–380</span></li></ol></td></tr>
<tr><td><code>DifferenceArrayND</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>strides</code> <span class="more">9–15</span>, <code>emptyBox</code> <span class="more">18–24</span>, <code>integrateAxes</code> <span class="more">27–33</span>, <code>differentiateAxes</code> <span class="more">36–42</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DifferenceArrayND</code> <span class="more">384–423</span></li></ol></td></tr>
<tr><td><code>OnlineDifferenceArray</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DifferenceArray</code> <span class="more">256–295</span></li><li><code>OnlineDifferenceArray</code> <span class="more">426–448</span></li></ol></td></tr>
<tr><td><code>PolynomialDifferenceArray</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PolynomialDifferenceArray</code> <span class="more">452–508</span></li></ol></td></tr>
<tr><td><code>TriangleDifferenceArray</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>TriangleDifferenceArray</code> <span class="more">511–545</span></li></ol></td></tr>
<tr><th rowspan="3">Prefix Products</th><td><code>PrefixProduct</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixProduct</code> <span class="more">552–577</span></li></ol></td></tr>
<tr><td><code>PrefixProductCompanion</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span></li><li><code>PrefixProductCompanion</code> <span class="more">579–590</span></li></ol></td></tr>
<tr><td><code>PrefixSuffixProduct</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSuffixProduct</code> <span class="more">594–614</span></li></ol></td></tr>
<tr><th rowspan="3">Periodic Sums</th><td><code>StepSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum</code> <span class="more">81–104</span></li><li><code>StepSum</code> <span class="more">620–645</span></li></ol></td></tr>
<tr><td><code>PeriodicPrefixSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum</code> <span class="more">81–104</span></li><li><code>PeriodicPrefixSum</code> <span class="more">649–664</span></li></ol></td></tr>
<tr><td><code>PeriodicPrefixSum2D</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum2D</code> <span class="more">108–134</span></li><li><code>PeriodicPrefixSum2D</code> <span class="more">668–687</span></li></ol></td></tr>
<tr><th rowspan="4">Grid Shapes</th><td><code>RhombusSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum2D</code> <span class="more">108–134</span></li><li><code>RhombusSum</code> <span class="more">694–724</span></li></ol></td></tr>
<tr><td><code>DiagonalPrefixSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>DiagonalPrefixSum</code> <span class="more">728–766</span></li></ol></td></tr>
<tr><td><code>TrianglePrefixSum</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>PrefixSum2D</code> <span class="more">108–134</span></li><li><code>TrianglePrefixSum</code> <span class="more">770–839</span></li></ol></td></tr>
<tr><td><code>TrianglePrefixSumSimple</code></td><td><ol><li>In <code>prefix_sum_detail</code>: <code>checkedSize</code> <span class="more">6</span>, <code>table</code> <span class="more">53–61</span>, <code>DEPTH</code> <span class="more">64–65</span>, <code>print</code> <span class="more">68–73</span></li><li><code>TrianglePrefixSumSimple</code> <span class="more">843–885</span></li></ol></td></tr>
<tr><th rowspan="1">Lite File</th><td><code>TrianglePrefixSumLite</code></td><td><ol><li><code>TrianglePrefixSumLite</code> <span class="more">7–74</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS02. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Difference arrays reconstruct offline; online range-update and range-query structures are rows 11 and 12.
- Tree prefix sums and path differences need LCA and belong to Graphs ([00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)).
- The `(n, f(i))` constructor, clamped `sum` and the `add`-then-`build` forms are argument forms of the vector constructors and `sum`, left out ([00-notes.md](00-notes.md#ds02-sweep-2026-11-12)).

### Domains

- Ranges and rectangles are zero-based and half-open, `[x1, x2) x [y1, y2)` in (row, column) order; 2D arguments are `(row1, col1, row2, col2)`. Each dimension is in `[0, INT_MAX - 1]`.
- `T` is an additive commutative group with zero `T(0)`; every stored prefix and intermediate must fit `T`, or `T` is modular. Input vectors are copied.
- An empty outer vector means 0 x 0; the dimension constructor also represents 0 x m and n x 0. Rows must have equal length (asserted). The 1D types take a braced list (`std::initializer_list<T>`; [00-notes.md](00-notes.md#common-foundation-contracts)).

### Correctness and Cost

- Prefix accumulation and inclusion-exclusion cancel exactly the unwanted intervals. Endpoint and corner updates of the difference arrays cancel outside the added region, and axis-by-axis integration is their inverse.
- Build, storage and materialization are O(n + 1) in 1D, O((n + 1) * (m + 1)) in 2D and O((n + 1) * (m + 1) * (k + 1)) in 3D; queries and updates are O(1).
- The k-dimensional and grid-shape bounds are in their parts below. Returned arrays are a further copy of the corresponding storage.
- The detail helpers cost:
  - `checkedSize` O(1); `strides` O(k) time and memory; `emptyBox` O(k) time;
  - `integrateAxes` and `differentiateAxes` (per-axis passes over a flat row-major array of N cells, one the inverse of the other, shared by the 3D and k-dimensional types) O(N * log(N + 1) + k) time and O(1) memory, in place;
  - `shape3D` O(n * m) time; `table` O(n) calls of `f`; `print` linear in the values written.

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- The guards under Internals keep the k-dimensional types, `OnlineDifferenceArray::get` and `PolynomialDifferenceArray` inside their tables.
- Everywhere else, an index or range outside the list or grid, or rows of unequal length, may read or write outside the tables.

### PrefixSum, PrefixSum2D

- **Input:** `PrefixSum<T>(a)` from a `vector<T>` or a braced list, `PrefixSum2D<T>(a)` from a `vector<vector<T>>`, and `PrefixSum<T>(n)`, `PrefixSum2D<T>(n, m)` for zeros.
- **Methods:**
  - `PrefixSum::push(x)` is the operation `PrefixProduct::push` below: O(1) amortized, up to n = INT_MAX - 1 (asserted).
  - `sum(l, r)` and `prefixSum(r)`, in 2D `sum(x1, y1, x2, y2)` and `prefixSum(x, y)`, over the domains above.

### PrefixSum3D, DifferenceArray3D

- **Input:**
  - Boxes are `[x1, x2) x [y1, y2) x [z1, z2)` with arguments `(x1, y1, z1, x2, y2, z2)`, stored flat in row-major `(x, y, z)` order. `PrefixSum3D` needs `(n + 1) * (m + 1) * (k + 1) <= INT_MAX` and `DifferenceArray3D` needs `n * max(m, 1) * max(k, 1) <= INT_MAX` (both asserted), so every flat index fits `int`.
  - The vector constructors take an n x m x k nested vector with equal plane and row lengths (asserted). An empty outer vector is 0 x 0 x 0 and n planes of no rows are n x 0 x 0; the dimension constructors also represent the other empty shapes.
  - `T` is as in the 2D types; every box sum and intermediate difference must fit `T`.
- **Methods:** `clear` zeroes in place.
- **Algorithm:**
  - `PrefixSum3D` copies the cells into the zero-bordered array and runs one prefix pass per axis; `sum` takes two z-differences per column and combines four columns, so each intermediate is a box sum.
  - `DifferenceArray3D` updates the eight corners with inclusion-exclusion signs, skipping corners on the far border; the vector constructor takes backward differences per axis, and `values()` integrates a copy per axis and returns a nested vector.
- **Why It Works:**
  - With no empty axis every per-axis loop bound such as `m * k` fits too. With an empty axis, `values()` skips the per-axis pass before forming one, and the shapes the vector constructor passes to `differentiateAxes` are those of a real nested vector, so `m * k` fits there (`DifferenceArray3D<char>(0, 50000, 50000)` is valid).
  - `values()` builds each plane's rows only inside its plane loop, so no planes cost nothing however large m is; `DifferenceArray3D::values()` returns n planes of m rows and costs O(n * m * k + n * m + n).

### PrefixSumND, DifferenceArrayND

- **Input:**
  - The k-dimensional forms (OI Wiki's higher-dimensional prefix sums, one pass per axis; user decision 2026-11-27) take a `shape` of k >= 0 axis lengths `n_i >= 0` and flat row-major cells: cell `(c_0, ..., c_(k-1))` is at index `((c_0 * n_1 + c_1) * n_2 + ...)`, `prod(n_i)` cells in all, and k = 0 is one cell.
  - Boxes are `[lo_i, hi_i)` on every axis, passed as two vectors of length k, with `0 <= lo_i <= hi_i <= n_i` (asserted with the lengths); a box empty on any axis sums to `T(0)` and `add` leaves the array unchanged. `T` is as in `PrefixSum`.
- **Methods:**
  - `PrefixSumND(shape)` is all zeros and `PrefixSumND(a, shape)` asserts `a.size() == prod(n_i)`. It needs a zero-bordered table of `N = prod(n_i + 1) <= INT_MAX` entries (asserted).
  - `prefixSum(c)`, `0 <= c_i <= n_i`, is the sum of the cells below `c` on every axis, in O(k).
  - `PrefixSumND::sum(lo, hi)`: O(k + 2^f) with f <= 19, for the f axes with `lo_i > 0`.
  - `DifferenceArrayND(shape)` is all zeros and `DifferenceArrayND(a, shape)` asserts `a.size() == prod(n_i)` and takes backward differences per axis. It needs `prod(n_i) <= INT_MAX` (asserted); a shape with a zero-length axis holds no cells and admits any other lengths (`{0, INT_MAX, INT_MAX}`, `{50000, 50000, 0}`), wider than `DifferenceArray3D`, whose flat bound counts an empty middle or last axis as 1.
  - `add(lo, hi, w)`: O(k + 2^f) with f <= 30, for the f axes with `hi_i < n_i`.
  - `values()` integrates a copy per axis and returns it flat in O(N * log(N + 1) + k); `clear` zeroes in place. As in 3D, every box sum and intermediate difference must fit `T`.
- **Algorithm:**
  - Build of `PrefixSumND`: the table is filled by an odometer walk over the cells (skipped when there are none, and stepping each axis only after its carry check, so the offset never passes the last cell) and one prefix pass per axis of length above 1, O(N * log(N + 1) + k) since at most `log2(N)` axes have length above 1.
  - `PrefixSumND::sum`: it takes the corners only over the f axes with `lo_i > 0` (a zero lower corner reads the zero border) and subtracts them recursively axis by axis, so every intermediate is the sum of a box and fits `T` whenever the box sums do.
  - Strides of `DifferenceArrayND`: they use `max(n_i, 1)` with the product capped at `INT_MAX + 1`; a stride at the cap (`{0, INT_MAX, INT_MAX}` stores `int(2^31)`, which wraps) belongs to a shape without cells and is never read.
  - `add`: it updates the `2^f` corners for the f axes with `hi_i < n_i` (corners on the far border are skipped), in Gray order (step `t` flips corner bit `countr_zero(t)`) so each step moves one axis and the sign alternates.
- **Why It Works:**
  - `sum` and `add` check every axis of the box (`emptyBox`) before returning on an empty one, so an invalid axis after an empty one still asserts.
  - Under `NDEBUG` a violated precondition stays bounded: the stride product is capped at `INT_MAX + 1`, and a box with `lo_i < 0`, `lo_i >= hi_i` (so also `hi_i < 0`) or `hi_i > n_i` on any axis is treated as empty. A box that is not empty therefore lies inside the shape, so every axis is nonempty, cells exist, every offset read or written is in range and f stays within the bounds above.
  - Under `NDEBUG` the value constructor copies at most `prod(n_i)` cells of a longer input (Internals).

### SubarraySums

- **Input:** `T` is a commutative ring; `lng` holds every intermediate at the bounds of AtCoder ABC423 E (n = 3 * 10^5, values up to 100).
- **Result:** `SubarraySums<T>(a).sum(l, r)` is the total over all subarrays inside `[l, r)` of their sums, 0 for an empty range.
- **Algorithm:** With `P` the prefix sums of `a`, this is the sum of `P[j] - P[i]` over `l <= i < j <= r`; `P[x]` occurs `x - l` times with a plus and `r - x` times with a minus, so the total is `2 * sum(x * P[x]) - (l + r) * sum(P[x])` over `x` in `[l, r]`, from two prefix tables.

### DifferenceArray, DifferenceArray2D

- **Input:** Offline range or rectangle additions over the same domains; `add` on an empty range or rectangle is a no-op.
- **Methods:**
  - `values()` reconstructs the array in O(n) or O(n * m) without changing the state, and `clear` resets to zeros in place.
  - `addArithmetic(l, r, x, step)` adds `x + (i - l) * step` at each `i` in `[l, r)`, with `0 <= l <= r <= n` asserted and an empty range a no-op. It needs `T(int)` and `*` beside the group operations, so `T` is a commutative ring here. Every value, difference and running slope must fit `T`, and so must the product `(r - 1 - l) * step` on its own: n = 4 with `addArithmetic(0, 3, -2^62, 2^62)` keeps every value in `lng` but overflows it.
  - The 2D update delta is named `w` so that it does not clash with the coordinates `x1` and `x2`.
- **Cost:** The first call after construction or `clear` allocates the slope-difference array `s` (O(n)); later calls are O(1). `values()` is still O(n) with it.
- **Algorithm:**
  - Unused far-border subtractions are skipped, so a whole-array (singleton) update by `LLONG_MIN` never computes its unrepresentable negation; intermediate sums and differences must still fit `T`.
  - `addArithmetic`: The value change is a first difference of `+x` at `l`, `+step` on `[l + 1, r)` and `-(x + (r - 1 - l) * step)` at `r`; the middle run is itself a range add on the first differences, kept in `s`. `values()` folds the running slope into the first differences, then integrates, still in O(n).
  - Updates at `r == n` are skipped, as in `add`. `clear` zeroes `d` in place and empties `s` (its capacity stays).

### OnlineDifferenceArray

- **Input:** `OnlineDifferenceArray<T>` is a `DifferenceArray<T>` read while it is updated.
- **Methods:**
  - `get(i)` returns the current value at `i` and closes `[0, i]`: every later `add` and `addArithmetic` must start past the largest index read (asserted, also for an empty range), which is what a forward DP does. The read values stand in `a`, so any index may be read again, in any order.
  - `values()`, `<<` and the hook are the base's and give the whole array, read or not; `clear` also reopens every index.
- **Cost:** `get` extends `a` by one step of the two integrations per index, O(1) amortized over the array.
- **Why It Works:** An update at `l >= a.size()` changes only differences at indices not yet read, so no value in `a` can change.
- **Uses:** For a pass from the right, mirror the indices (`i` to `n - 1 - i`).

### PolynomialDifferenceArray

- **Input:**
  - `PolynomialDifferenceArray<T>(n, K)` or `(a, K)` takes updates of degree at most `K`, asserted.
  - A braced list means values, as in `DifferenceArray`: `({7})` is the array {7} and `({1, 1, 1}, 2)` three values with K = 2.
- **Methods:**
  - `addPolynomial(l, r, k, f)` adds `f(i - l)`, `f` callable with an `lng` and a polynomial of degree at most `k`. It is called at `0, ..., k` and at `r - l, ..., r - l + k`, cut at the end of the array, so it is evaluated past the range.
  - `addBinomial(l, r, k)` adds `C(k + i - l, k)`, the `(k + 1)`-fold prefix sum of a single 1. The factors `1, ..., k` must be invertible in `T` (a prime modulus above `k`). Integers do not qualify for `k >= 2`, which is asserted for the built-in integer types; whether a modulus exceeds `k` is left to the caller.
- **Cost:**
  - `addPolynomial`: O(k^2) operations and 2 * (k + 1) calls.
  - `addBinomial`: The inverses are computed once per object, which makes the update O(k + 1) amortized.
  - Memory is O(n * (K + 1)): 10^7 values at the bounds of Codeforces 407C (n = 10^5, K = 100).
- **Algorithm:**
  - `d[k]` holds the part of the array that still needs `k + 1` prefix sums; `values()` runs from `k = K` down to 0, adding `d[k]` before each summation, so one pass serves every degree.
  - `addPolynomial`: The `(k + 1)`-th difference of a sequence that is 0 before `l` and `f` from `l` on vanishes after `k + 1` entries; the same difference of the tail from `r` on is subtracted. No division: `T` is any commutative ring, `lng` included, whose operations hold the intermediate differences and sums.
  - `addBinomial`: The tail follows Vandermonde's identity, `C(y + L + k, k) = sum over t of C(L - 1 + t, t) * C(y + k - t, k - t)` with `L = r - l`, so entry `r` of `d[k - t]` loses `C(L - 1 + t, t)`. These come from one another by a factor `(L - 1 + t) / t`.

### TriangleDifferenceArray

- **Input:** `add(x, y, r, w)` adds `w` at the cells `(x + s, y + t)` with `0 <= t <= s <= r`: the right angle at `(x + r, y)`, legs down column `y` and along row `x + r`. The triangle must lie in the grid (asserted).
- **Algorithm:**
  - In row `x + s` the row differences are `+w` at column `y` and `-w` at column `y + s + 1`: the first runs down a column and the second down a diagonal, each starting at row `x` and cancelled at row `x + r + 1`.
  - `values()` sums `dv` down its columns, `dg` down its diagonals and their total along each row.
- **Uses:** JOI 2012 Final D asks for the count of nonzero cells after unit updates.
- **Left Out:** The source has this one orientation; a mirrored grid gives the others.

### PrefixProduct

- **Input:**
  - `PrefixProduct<G>(a = {}, mon = {})` works over a group `G` (`S`, `op`, `e`, `inv`; [000-monoids.md](000-monoids.md#group-contract)) stored as `[[no_unique_address]] G m`; `op` need not commute. The input is copied.
  - There is no size constructor (a product of identities has no use), and so no braced-list constructor either.
- **Methods:**
  - It keeps `p[i] = a[0] * ... * a[i - 1]`, and `prod(l, r)` returns `inv(p[l]) * p[r] = a[l] * ... * a[r - 1]` in order, `e()` for an empty range, with `0 <= l <= r <= n` asserted.
  - `push(x)` appends an element in O(1) amortized, up to n = INT_MAX - 1 (asserted), so a DP may query sums of the elements already known. `PrefixSum::push` is the same operation. Both take their argument from the structure's own storage safely, since the new prefix is formed before the vector grows.
  - `prefixProd(r)` returns `p[r]`. `push` and `prefixProd` never call `inv`, so over a plain monoid the type answers prefixes, and only `prod` and printing need the group.
- **Cost:** The build costs O(n + 1) operations and a query two.
- **Uses:** For growth at the front, reverse the order (`Opposite<G>` for a noncommutative `op`).

### PrefixProductCompanion, PrefixSuffixProduct

- **Input:**
  - `PrefixProductCompanion::productsExceptSelf<M>(a, mon = {})` and `PrefixSuffixProduct<M>(a = {}, mon = {})`: `M` is any monoid, so zeros and elements without an inverse are allowed, where dividing the total fails.
  - The input is read only; the result may be assigned to it.
- **Result:** `productsExceptSelf` returns, for every `i`, the product of all elements but `a[i]`, in order: `a[0] * ... * a[i - 1] * a[i + 1] * ... * a[n - 1]`. An empty input gives an empty result and a single element gives `{e()}`.
- **Methods:** `PrefixSuffixProduct` keeps both tables and answers `prodExcept(l, r)`, the product of the elements outside `[l, r)`, `0 <= l <= r <= n` asserted, by one operation. The empty range gives the whole product, so every prefix and suffix, the whole array included, must fit `S`.
- **Algorithm:** `productsExceptSelf`: A forward pass writes the prefix products into the result and a backward pass multiplies the suffix products on, at most 3 * n operations.
- **Why It Works:** Neither pass forms the product of the whole array, so with a bounded `S` only the proper prefixes, the proper suffixes and the results must fit.

### StepSum

- **Input:** `StepSum<T>(a, step)` asserts `step >= 1` (any step, also above n; n may be 0) and keeps one `PrefixSum` per residue class present: `min(step, n)` chains holding n values in total.
- **Methods:** `sum(k, l, r)` asserts `0 <= k < step` and `0 <= l <= r <= n` and returns the sum of `a[i]` over `i` in `[l, r)` with `i % step == k`, `T(0)` for a class with no element. `T` is as in `PrefixSum`.
- **Cost:** Setup and space are O(n + 1), a query O(1).
- **Algorithm:** Chain k holds `a[k], a[k + step], ...`, and `before(x) = ceil((x - k) / step)` for `x > k` (0 otherwise) counts its elements below index x, so the answer is the chain's sum over `[before(l), before(r))`.

### PeriodicPrefixSum, PeriodicPrefixSum2D

- **Input:**
  - `PeriodicPrefixSum<T>(a)` answers `sum(l, r)` on the infinite array `a[i mod n]`, and `PeriodicPrefixSum2D<T>(a)` answers `sum(x1, y1, x2, y2)` on the plane tiled by the grid, for `lng` coordinates `>= 0`. The pattern must be nonempty (asserted).
  - `T` needs a constructor from `lng` and a product, and every intermediate must fit, or `T` is modular: in 1D every prefix sum over `[0, x)`, `x <= r`; in 2D every sum over `[0, x) x [0, y)`, `x <= x2`, `y <= y2`, and those over `[x1, x2) x [0, y1)` and `[x1, x2) x [0, y2)`. Nonnegative values need only the sum up to the far corner.
- **Algorithm:** With `x = q * n + s`, the prefix up to `x` is `q` times the total plus the prefix of length `s`, and the grid applies this along each axis.

### RhombusSum, DiagonalPrefixSum, TrianglePrefixSum, TrianglePrefixSumSimple

- **Input:**
  - The grid shapes (catalog survey 2026-11-27; contracts and formulas derived here) take an n x m nested vector with `n, m < INT_MAX` and equal row lengths (asserted; an empty outer vector is 0 x 0, n empty rows are n x 0) and keep only their tables, not the grid.
  - Every shape is clipped to the grid: its center, apex or start may be any `int` cell, inside the grid or not, and cells outside contribute nothing. Radii and lengths are `int`, `r >= 0` and `len >= 0` asserted; coordinates are combined in `lng`, so `INT_MIN` and `INT_MAX` arguments are exact.
  - `T` is an additive commutative group; for an integer `T` every sum of a subset of cells must fit `T`, which covers every intermediate (each is a subset sum, and each subtraction removes a subset of the set it is taken from).
- **Methods:**
  - `rhombusSum(x, y, r)`, `RhombusSum::sum` too: a rhombus at `(x, y)` of radius r holds the cells with `|i - x| + |j - y| <= r`.
  - `pyramidSum(x, y, r)` adds the cells with `|j - y| <= i - x <= r` (apex `(x, y)` on top, `r + 1` rows widening downward), and `invertedPyramidSum(x, y, r)` the cells with `|j - y| <= x - i <= r` (apex at the bottom).
  - `triangleSum(x, y, r, dx, dy)`, `dx, dy` in `{-1, 1}` (asserted), adds the cells `(x + dx * s, y + dy * t)` with `s, t >= 0` and `s + t <= r`, the isosceles right triangle with its right angle at `(x, y)` and legs of `r + 1` cells along `dx` and `dy`.
  - `DiagonalPrefixSum::diagonalSum(x, y, len)` adds the cells `(x + t, y + t)` and `antiDiagonalSum(x, y, len)` the cells `(x + t, y - t)`, over `t` in `[0, len)`.
  - `rhombusBorderSum(x, y, r)` adds the cells with `|i - x| + |j - y| == r`.
- **Cost:**
  - `RhombusSum`: setup and memory are O((n + m)^2): about 4 n m entries on a square grid, and impractical on a skinny one (a 20 x 50000 grid needs 2.5e9 entries), for which `TrianglePrefixSum::rhombusSum` gives the same answers in O(n * m). Its k = n + m - 1 is asserted below `INT_MAX`.
  - `TrianglePrefixSumSimple`: each grid row the shape meets adds one clipped row-prefix difference, so a query costs O(min(r, n) + 1), and a large radius stays bounded by the grid.
- **Algorithm:**
  - `RhombusSum::sum` is the 45-degree rotated `PrefixSum2D`: cell `(i, j)` goes to row `u = i + j` and column `v = i - j + m - 1` of a k x k grid, `k = n + m - 1` (asserted below `INT_MAX`), and the rhombus is the rectangle `[x + y - r, x + y + r] x [x - y + m - 1 - r, x - y + m - 1 + r]` there, clipped to the grid, so a query is one rectangle sum.
  - `RhombusSum` builds the rotated grid in place in the `PrefixSum2D` table. The data line's `k = n + m - 1` is the side of that rotated grid.
  - `TrianglePrefixSum` holds two slanted tables of n * m entries, `su(p, s)` (cells with `i <= p`, `i + j <= s`) and `sv(p, d)` (cells with `i <= p`, `i - j <= d`), each built by one row prefix plus the entry of the row above, one column over, and a `PrefixSum2D` of the grid.
  - Reductions of `TrianglePrefixSum`: Every other argument reduces to a stored one: rows past `n - 1` hold nothing; for `su` no row past `s` holds a cell and `s - p >= m - 1` takes whole rows; for `sv` no row past `d + m - 1` holds one and `p - d <= 0` takes whole rows.
  - Within rows `<= p` no cell has both `i + j > s` and `i - j > d` when `2p <= s + d + 1` (their sum would put it below row `p`), so `cone(p, s, d) = sv(p, d) - (rows(p) - su(p, s))` sums the cells with `i <= p`, `i + j <= s`, `i - j <= d`.
  - The protected helpers `belowU(p, s)` and `belowV(p, d)` read `su` and `sv` with that reduction, `rows(p)` sums the rows `<= p`, `cone` is the formula above and `corner(p, q)` sums the cells with `i <= p`, `j <= q` from the 2D prefix.
  - `TrianglePrefixSum::rhombusSum` is four quadrant sums `Q(U, V) = cone(floor((U + V) / 2), U, V)` (cells with `i + j <= U`, `i - j <= V`, also when `U + V` is odd) by inclusion-exclusion over the rotated rectangle above.
  - `TrianglePrefixSum::pyramidSum` takes the cells of rows `<= x + r` with `i + j >= x + y` and `i - j >= x - y`, that is `(rows - su) - (sv - Q)` at `p = x + r` with `Q` the quadrant below both bounds, and `invertedPyramidSum` is `cone(x, ...) - cone(x - r - 1, ...)`.
  - `TrianglePrefixSum::triangleSum`: within its `r + 1` rows `(top, bottom]` the hypotenuse bound (`i + j` for `dx == dy`, `i - j` otherwise) implies the leg column bound except on one rectangle, which the 2D prefix subtracts.
  - `TrianglePrefixSumSimple` offers the same four operations with the same contracts from one row-prefix table of n * (m + 1) entries. The protected `rowsSum(x, r, dir, cols)` adds, over the grid rows `x + dir * s` for `s` in `[0, r]`, the columns `[lo, hi]` that `cols(s)` gives, clipped.
  - `DiagonalPrefixSum`: the grid cells form one interval of `t`, read from a zero-bordered prefix table along each direction ((n + 1) * (m + 1) entries each). The protected `line(x, y, len, dir)` is the clipped run of either direction and `id(i, j)` the flat index of the bordered tables.
  - `rhombusBorderSum` adds the cell itself for `r = 0`, else four diagonal runs of `r` cells clockwise from the top (top to right, right to bottom, bottom to left, left to top), each holding its first corner, so each of the `4r` border cells is counted once.
- **Uses:** `TrianglePrefixSumSimple` is the lighter form Priority keeps: 40 lines against 84 for `TrianglePrefixSum` by `10-grab.py`'s counts with dependencies, and a third of its memory. Its rhombus is also faster than `TrianglePrefixSum`'s below the crossover in Benchmarks.

### Lite Forms

- `TrianglePrefixSumLite`, in `005-prefix_sum_lite.hpp` (`00-Guidelines/03-cpp.md`, Lite Forms):
  - It copies `TrianglePrefixSum`, with its `PrefixSum2D` and `prefix_sum_detail` helpers, the folder's input convention first: the element type `T` is a template parameter without a default and it builds from the grid `vector<vector<T>>`.
  - It keeps the algorithm, bounds and results on the shared domain: the slanted tables `su` and `sv` and the reductions of `belowU`, `belowV`, `rows`, `cone` and `corner` described above, with the 2D prefix of the grid inlined as the flat zero-bordered table `box` of (n + 1) * (m + 1) entries, filled from the same row prefix as `su`;
  - It has all four operations `triangleSum` (four orientations), `pyramidSum`, `invertedPyramidSum` and `rhombusSum` with their O(1) queries; the hook `debugView`, through a protected `cells()` that reads each cell as `pyramidSum(i, j, 0)`, writes the same text as the full type for the same grid, and the form has no `<<` (Printing).
  - Every index into `box` is computed in `size_t`, so the bound `n, m < INT_MAX` of the full type's `checkedSize` is not needed: the kept ragged-row assertion makes `m` equal to `a[0].size()` exactly.
  - It keeps the assertion that every row has `m` entries, which keeps the constructor's reads in bounds, and drops against the full type: the assertions `r >= 0` and `dx, dy in {-1, 1}` (every read is clipped to the tables whatever the arguments, so a violated one returns a meaningless sum and never leaves memory), the `n, m < INT_MAX` bound (above), and the default constructor (build from an empty grid).
  - Its domain: every sum of a subset of the cells fits `T`, `T` with `+=` and binary `+` and `-`, `r >= 0`, `dx` and `dy` in `{-1, 1}`, any apex or center, cells outside the grid counting nothing.
- The row's other types have no Lite form: `grab` prints each in at most 88 lines without its printing.

### Printing

- Every type (`03-cpp.md`, Printing):
  - `os << x` writes the values the structure represents through `prefix_sum_detail::print`, the entries of a row apart by one space, the rows of a grid apart by a line break and the planes of a 3D array apart by an empty line (an n x 0 grid writes `n - 1` line breaks, an empty structure nothing), each value by `T`'s own `<<`.
  - The `debugView` hook records the same values as one nested sequence through `out(values)`; the k-dimensional types record `out("shape", n)` and then `out("cells", values)` with the cells flat in row-major order. Both take a `const` object and leave it unchanged.
  - Where the type keeps no plain copy of its values, the protected `cells()` rebuilds them from its public queries with `prefix_sum_detail::table` (`{f(0), ..., f(n - 1)}`, or the n x m grid of `f(i, j)`).
- `PrefixSum` writes `a[i] = sum(i, i + 1)` in O(n) time and memory, `PrefixSum2D` the grid `sum(i, j, i + 1, j + 1)` in O((n + 1) * (m + 1)).
- `DifferenceArray`, `DifferenceArray2D`: `<<` and the hook write `values()`, at its cost.
- `PrefixSum3D` prints the cells `sum(x, y, z, x + 1, y + 1, z + 1)` in O((n + 1) * (m + 1) * (k + 1)) time and memory, `DifferenceArray3D` its `values()`. The flat index `id(x, y, z)` of each type is a protected helper.
- `PrefixSumND`, `DifferenceArrayND`: Printing writes the cells flat in row-major order, nothing for a shape with a zero-length axis and the one cell for k = 0. `DifferenceArrayND` writes `values()`; `PrefixSumND`'s protected `cells()` differentiates a copy of its table per axis and keeps the entries with every padded coordinate above 0, O(N * (k + 1)) time and O(N) memory.
- `PrefixProduct`: `<<` writes `a[i] = prod(i, i + 1)` for every `i`, which needs a `<<` for `S`, in O(n) operations and memory.
- `PrefixSuffixProduct`: `<<` writes the prefix products and then the suffix products, one row each, since a monoid does not give the elements back; the hook names the two.
- `StepSum`: `<<` writes the sequence `a[i] = sum(i % step, i, i + 1)` in O(n) time and memory.
- `PeriodicPrefixSum`, `PeriodicPrefixSum2D`: printing writes one period.
- Grid shapes: each grid shape writes the grid it was built from, cell `(i, j)` read back by `RhombusSum::sum(i, j, 0)`, `diagonalSum(i, j, 1)` or `pyramidSum(i, j, 0)` (O(1) each), in O((n + 1) * (m + 1)) time and memory.

### Internals

- `inline bool emptyBox(const vector<int> &lo, const vector<int> &hi, const vector<int> &n)`
  - Guard, `if (lo[i] < 0 || lo[i] >= hi[i] || hi[i] > n[i]) { empty = true; }}`: with `NDEBUG` the assertion above it is gone, and a box with `lo_i < 0` or `hi_i > n_i` on some axis is reported empty, so `PrefixSumND::sum` and `DifferenceArrayND::add` never read or write outside the table. With assertions on, `0 <= lo_i <= hi_i <= n_i` holds and only `lo_i >= hi_i` can be true.
- `PrefixSumND(const vector<T> &a, const vector<int> &shape)`
  - Guard, `if (std::ranges::any_of(n, [](int x) { return x <= 0; })) { return; }`: a valid `a` is empty exactly when some axis has length 0, so this is `a.empty()` there. With `NDEBUG` an `a` whose size breaks the asserted cell count would step the odometer past a zero-length axis, a stride per surplus value, and write past `p`; on positive axes it wraps inside the table. The tester's `NDEBUG` block passes values with shapes `{0}` and `{0, 2}`.
- `T get(int i)`
  - Guard, `i = min(i, this->n - 1);`: with `NDEBUG` an index past the end would integrate and store a value per index up to it, reading `d` out of bounds; the clamp stops at the last value. With assertions on, `i < n` holds.
- `void addPolynomial(int l, int r, int k, F f)`
  - Guard, `if (k > K) { return; }`: with `NDEBUG` a degree past `K` would index a missing row and take O(k^2) steps. With assertions on, `k <= K` holds.
- `void addBinomial(int l, int r, int k)`
  - Guard, `if (k > K) { return; }`: with `NDEBUG` a degree past `K` would index missing rows and grow `inv` to `k + 1` entries. With assertions on, `k <= K` holds.
- `DifferenceArrayND(const vector<T> &a, const vector<int> &shape)`
  - Guard, `std::ranges::copy(a.begin(), a.begin() + min(a.size(), d.size()), d.begin());`: with `NDEBUG` a longer `a` than the shape's cell count would write past `d`; the `min` keeps the copy inside it. With assertions on, `a.size() == d.size()` holds and the `min` changes nothing.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `rebuild(a)` of `PrefixSum`, `PrefixSum2D`, `DifferenceArray`, `DifferenceArray2D` (prune, 2026-10-13) | `x = PrefixSum<T>(a)` and likewise for each type; the new object is built before the assignment, so `a` may be `x`'s own storage, with one more copy of the storage alive meanwhile |

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/005-prefix_sum_tester.py` runs the oracle suite `005-prefix_sum_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02). What each mode runs:

- Quick mode uses length 4, 2x2, depth 2 and 15 cases; arithmetic histories of length 4 and depth 2, products through length 2, 3D dimensions <= 2 and 3D depth 2.
- Stress uses length 8, history depth 4 and 400 cases; products through length 4 (346,201) and 600 product trials; 3D depth 4 (2x2x2 capped at depth 3; 2.13M nodes) and 250 random 3D trials.
- The ND groups use, by mode quick / full / stress: every 53rd box at k = 4..6 in quick (every box otherwise), history depth 2 / 3 / 4, 15 / 120 / 500 random trials, 9 / 12 / 12 axes of length 2 with 30 / 150 / 150 operations, a 2,000 / 100,000 / 100,000-cell line, 150 / 1,500 / 6,000 extreme-value tries, 16 / 20 / 20 unit axes, and the largest admitted shapes in full and stress only.
- The groups of 2026-12-22, quick / full / stress:
  - `exceptSelf` permutations through length 2 / 3 / 4, ternary arrays through 5 / 7 / 8 and 20 / 150 / 600 random trials;
  - `pushes` 10 / 60 / 200; `exceptRange` n <= 6 / 12 / 20; `online` 60 / 600 / 3000 histories; `polynomials` n <= 5 / 8 / 8 and 20 / 150 / 600 histories;
  - `triangles` grids to 4 / 6 / 6 and 20 / 150 / 600 random; `periodics` periods to 3 / 4 / 4 and 200 / 2000 / 10000 far ranges; `subarraySums` 30 / 200 / 800 arrays.

| Operation | Test | Oracle |
|---|---|---|
| `PrefixSum`/`DifferenceArray`: `prefixSum`, `sum`, `add`, `values` | `arrays` | Ternary arrays through length 7, all range sums and updates, and depth-3 histories |
| `PrefixSum2D`/`DifferenceArray2D` | `matrices` | Every ternary matrix through 2x3 and every rectangle |
| Rectangle update histories | `randomized` | 100 histories of 120 rectangle updates against literal cell loops |
| `clear`, construction, types | `arrays`, `matrices`, `randomized`, `boundaries` | Empty dimensions; clear, copy, move and repeated reconstruction (the removed `rebuild` cases: reconstruction after copy or move in `arrays` and `matrices`, periodic reconstruction in `randomized`, reconstruction from the object's own storage in `boundaries`); argument and input aliases; int64, 128-bit, modular and exact dyadic cases; braced singleton and list, and non-convertibility from `int`; 16 probes |
| `DifferenceArray::addArithmetic` (mixed with `add`, `clear`, `values`; lazy slope array) | `arithmeticHistories`, `arithmeticRandom`, `arithmeticBoundaries` | Literal loops `a[i] += x + (i - l) * step`; every history of length <= 6 and depth 3 (2.40M nodes); 100 random trials each over int64, 128-bit and `uint32_t` (n <= 40, 150 operations); far-border and extreme cases |
| `PrefixProduct::prod` | `products` | Left-to-right fold over every range: every sequence of 4-element permutations through length 3 (14,425), and 150 random trials over permutations, 2x2 matrices mod 7, a stateful 2x2 group mod 1e9+7, `Sum<lng>`, `Xor<ulng>`, `Sum<uint>`; inverse laws and noncommutativity checked on the oracle groups |
| `PrefixSum3D`: both constructors, `prefixSum`, `sum` | `boxes`, `randomBoxes`, `boxBoundaries` | Triple loops over every box of every shape with each dimension <= 3 (4,875 arrays, exhaustive ternary through 6 cells); 60 random trials up to 7 per dimension |
| `DifferenceArray3D`: both constructors, `add`, `values`, `clear` | `boxes`, `randomBoxes`, `boxBoundaries` | Literal cell loops; every history of non-empty boxes and `clear` through depth 3 (223,896 nodes); random histories of 80 operations; boxes empty in each axis on a cell holding `LLONG_MAX` leave it untouched (corner updates there would overflow, which the ASan-UBSan build traps) |
| New preconditions | probes | 28 probes: `arith-negative`, `arith-end`, `arith-reversed`, `product-negative`, `product-end`, `product-reversed`, `3d-negative-dimension`, `3d-oversize` (1290^3), `3d-difference-negative`, `3d-difference-oversize` (1291^3), `3d-ragged-plane`, `3d-ragged-row`, `3d-prefix`, `3d-range-reversed`, `3d-range-end`, `3d-add-reversed`, `3d-add-end`, `3d-difference-flat-oversize` (n * max(m, 1) * max(k, 1) with k = 0), `step-zero`, `step-class-end`, `step-class-negative`, `step-range-reversed`, `step-range-end`, `step-class-past-end` (k = step + 1, where the class lookup alone would return 0), `difference-negative-size`, and `difference-max-size`, `2d-difference-max-rows`, `2d-difference-max-columns` (`INT_MAX` packed bools, or `INT_MAX` empty rows); 44 probes in all. Full and stress mode also build `PrefixSum3D<bool>(INT_MAX - 1, 0, 0)`, the largest admitted cell count (`INT_MAX`, prime), 256 MiB |
| `PrefixSumND`: both constructors, `prefixSum`, `sum` | `ndShapes`, `ndRandom`, `ndBoundaries`, `agreeND` | Brute force over explicit cell coordinates (`forBox` walks them, `flatND` takes the row-major index by Horner's rule, never the header's strides), itself checked to visit each cell once in order: every shape with k <= 3 axes of length 0..3 and k = 4..6 of length 0..2 (1,138 shapes), every point and every box (quick: every box for k <= 3, every 53rd for k = 4..6), on distinct powers of two as `ulng` (each sum names its cell subset) and random `lng`; random histories; 9 and 12 axes of length 2 (2^12 corner terms); k = 0; zero-length axes (also 40 of them); 16 and 20 unit axes; `int64` extremes against a 128-bit oracle, so no intermediate overflows under UBSan (7 hand-made arrays, 934 random arrays whose every box sum fits); `lll`, wrapping `uint32_t`, exact dyadic `double`; a 100,000-cell line (quick 2,000) against `PrefixSum`; the largest admitted `bool` shapes `{INT_MAX - 1}`, `{1, 1073741822}`, `{0, 46339, 46339}` (full and stress); the value constructor on 1000 empty axes before a 4,194,304 axis and on ten unit axes before a 1,399,012 axis as `uint8_t` (1.43e9 padded cells), whose stride sum and last carry overflowed `int` before the review fix (full and stress, UBSan); copy and move |
| `DifferenceArrayND`: both constructors, `add`, `values`, `clear` | `ndShapes`, `ndHistories`, `ndRandom`, `ndBoundaries`, `agreeND` | The same cell loops: the inverse check `values() == a` on every exhaustive shape, every box added to a copy and compared; every history of nonempty adds, `clear` and reconstruction from `values()` on `{}`, `3x2` and `1x2x1x2` (depth 2 / 3 / 4 by mode, 64,861 nodes in full); random histories over `lng`, `lll`, `uint32_t` with k <= 5; 12 axes of length 2 (4,096 corners in Gray order); `LLONG_MIN` on the full box, a suffix box touching one corner, empty boxes beside a `LLONG_MAX` cell; zero-length axes beside any lengths (`{0, 50000, 50000}`, `{50000, 50000, 0}`, `{0, INT_MAX, INT_MAX}` and five more, nothing allocated); 40 unit axes; the largest admitted `bool` shapes `{INT_MAX}`, `{2, 1073741823}` (full and stress); reconstruction from the object's own members; copy independence and move |
| k = 1, 2, 3 against the fixed-dimension types | `agreeND` | Every box sum and add against `PrefixSum`/`DifferenceArray`, `PrefixSum2D`/`DifferenceArray2D` and `PrefixSum3D`/`DifferenceArray3D` (supporting, not the oracle) |
| `NDEBUG` boundedness of `sum` and `add` | `ndBoundaries`, optimized build only | `#ifdef NDEBUG`: reversed boxes and `hi = -1` on 64 zero-length axes return at once and allocate nothing (they would make 2^64 corner terms if counted); boxes past the end (`hi > n`) on a zero-length axis beside 40 of length 2, in a fresh object and one copy-assigned over a kept buffer (2^40 corners of a cell-less array before the `/finish` fix), and on `{3}` and `{0, 2}` return `T(0)` or leave the array unchanged. These are the memory-safe boundedness checks `05-testing.md` (Memory Safety) admits in an optimized build: each call allocates nothing, is bounded by construction and is the only test of boundedness under `NDEBUG` (user decision 2026-11-28) |
| ND preconditions | probes | 20 probes: `nd-negative-dimension`, `nd-difference-negative-dimension`, `nd-oversize` (`{1, 1073741823}`), `nd-oversize-ones` (31 unit axes), `nd-difference-oversize` (`{2, 1073741824}`), `nd-size-mismatch`, `nd-difference-size-mismatch`, `nd-prefix-arity`, `nd-prefix-negative`, `nd-prefix-end`, `nd-range-arity`, `nd-range-negative`, `nd-range-reversed`, `nd-range-end`, `nd-range-after-empty`, `nd-add-arity`, `nd-add-negative`, `nd-add-reversed`, `nd-add-end`, `nd-add-after-empty` (an invalid axis after an empty one) |
| `RhombusSum::sum`; `DiagonalPrefixSum`: `diagonalSum`, `antiDiagonalSum`, `rhombusBorderSum`; `TrianglePrefixSum` and `TrianglePrefixSumSimple`: `triangleSum` (four orientations), `pyramidSum`, `invertedPyramidSum`, `rhombusSum` | `shapeGrids`, `shapeExtremes`, `shapeRandom` | A cell-by-cell scan of each shape's defining inequality (`Shapes::brute`), itself checked on a 41x41 all-ones grid against the closed counts `2r^2 + 2r + 1`, `4r`, `(r + 1)^2` and `(r + 1)(r + 2) / 2`: every grid up to 6x6 (quick 4x4, stress 7x7), 0 x 0 and n x 0 included, at every center from which a shape reaches the grid and every radius past its diameter (197,568 centers and radii in full, 374,784 in stress); `INT_MIN`, `INT_MAX` and other extremes for center and radius on six shapes; `lng` cells at `LLONG_MAX / (n * m)` of one sign and of alternating signs, so every subset sum fits and UBSan traps any intermediate overflow; wrapping `ulng`; 40 random grids up to 40x40, 1 x m, n x 1 and 300 x 3 with 1,000 queries each (quick 6 and 200, stress 160) |
| Grid-shape preconditions | probes | 23 probes: `rhombus-ragged`, `rhombus-radius`, `rhombus-max-columns`, `rhombus-rotated-size` (two rows of `INT_MAX - 1` bools, so only `k = n + m - 1` exceeds the bound), `diagonal-ragged`, `diagonal-length`, `antidiagonal-length`, `border-radius`, `diagonal-max-columns`, `triangle-ragged`, `triangle-radius`, `triangle-dx`, `triangle-dy`, `pyramid-radius`, `inverted-radius`, `triangle-rhombus-radius`, `simple-ragged`, `simple-rhombus-radius`, `simple-triangle-radius`, `simple-triangle-dx`, `simple-triangle-dy`, `simple-pyramid-radius`, `simple-inverted-radius`. The `max-columns` probes pass one row of `INT_MAX` packed bools (256 MiB), which reaches `checkedSize` before any table is allocated; `TrianglePrefixSum<bool>` does not instantiate (its flat `vector<bool>` tables give no `T &`), and its bound is the same `checkedSize`, probed by `oversize` |
| `TrianglePrefixSumLite`: constructor, `triangleSum` (four orientations), `pyramidSum`, `invertedPyramidSum`, `rhombusSum`, `debugView` | `lite` | The shape groups `shapeGrids`, `shapeExtremes` and `shapeRandom`, templated over the triangle type, run again on the Lite form: the same cell-by-cell scan `Shapes::brute` on every grid up to 6x6 (quick 4x4, stress 7x7) at every center and radius, the `INT_MIN`/`INT_MAX` extremes, subset sums at the `lng` bound, wrapping `ulng` and the random grids; `debugView` equal to the full type's on a 2 x 3 grid, an n x 0 grid and the empty grid; 1 probe: `lite-triangle-ragged` |
| `PrefixProductCompanion::productsExceptSelf` | `exceptSelf` | The literal product over `j != i`: every sequence of 4-element permutations through length 3 and every array over {-1, 0, 2} through length 7; random `Mul<ulng>`, `Min<lng>`, `Mul<bool>` and 2x2 matrices mod 2, 7 and 1e9+7, singular ones included; letters through a stateful `Monoid` lambda, with at most 3 * n operations; arrays whose whole product is 2^63, which UBSan would trap |
| `PrefixSum::push`, `PrefixProduct::push`, `prefixProd` | `pushes` | Direct sums and folds of every range after every push, over integers, permutations and string concatenation without `inv`; pushes of the structure's own last prefix |
| `PrefixSuffixProduct::prodExcept` | `exceptRange` | The literal product outside every range for n <= 12: concatenation, `Gcd`, 2x2 matrices mod 7 |
| `OnlineDifferenceArray`: `add`, `addArithmetic`, `get`, `clear` | `online` | Cell loops on a plain array: 600 random histories of 30 operations, all values compared after each; a forward DP against its recurrence; with `NDEBUG`, `get` past the end stores n values |
| `PolynomialDifferenceArray`: both constructors, `addPolynomial`, `addBinomial`, `values`, `clear` | `polynomials` | Horner's rule and Pascal's triangle cell by cell: every range of n <= 8 at every k <= K <= 4, `addPolynomial` over `lng`; 150 histories with n < 120 and K <= 100 over a prime field; braced lists; with `NDEBUG`, a degree of 2 * 10^9 past K changes nothing |
| `TriangleDifferenceArray`: `add`, `values`, `clear` | `triangles` | The defining inequalities cell by cell: every triangle of every grid up to 6x6, alone and accumulated; 150 random grids |
| `PeriodicPrefixSum::sum`, `PeriodicPrefixSum2D::sum` | `periodics` | Cell loops over every range within three periods (1D) and every rectangle within two periods and a cell (2D), periods up to 4; 2,000 far ranges, to 1e18 and 1e9 x 1e9, against the count of each residue class |
| `SubarraySums::sum` | `subarraySums` | Direct double loops over every range of 200 arrays in `lng`, `uint` and a prime field; the closed form at n = 3 * 10^5 |
| Preconditions of the 2026-12-22 operations | probes | 43 probes: `except-self-max-size`, `push-full`, `product-push-full`, `except-range-*`, `prefix-prod-*`, `online-*`, `poly-*`, `binomial-*`, `triangle-add-*`, `periodic-*`, `subarray-*` |
| `<<`, `debugView` of all 21 types | `printing` | Literal text of a small value of each type: 1D sequences, 2 x 3 grids, 2 x 1 x 2 and 2 x 1 x 1 arrays, a 2 x 3 shape, `addArithmetic` and box updates; the empty value of every type but the periodic two, whose pattern is nonempty, a 2 x 0 grid, and k = 0 and a zero-length axis for both ND types |
| `StepSum`: ctor, `sum` | `stepSums` | A direct loop over `[l, r)` keeping `i % step == k`: every n <= 8 (quick 5), step 1..n + 3, every k and l <= r, on distinct powers of two (each index set has its own total) and random ternary values (126 arrays); 100 random trials (n <= 200, 200 queries); `PrefixSum::sum` at step 1; 128-bit and wrapping `uint32_t`, n = 0, step `INT_MAX`, k >= n, int64 extremes that cancel, copy, move and reconstruction |

## Commands and Results

2026-12-22 (DS02 follow-ups 1 and 2), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1, beside other sessions at a load of 30 to 75 on 16 threads, so times are upper bounds. Run times are optimized / checked / ASan-UBSan.

| Run | Result |
|---|---|
| full, seed 1, GCC 16.2.1 | PASS, 3 configurations, 22,252,837 checks each (17 more with `NDEBUG`), 132 probes; run 30.2 / 94.7 / 330.8 s; MEMORY peak 2182 MB |
| full, seed 1, GCC 14.4.1 | PASS, same checks and probes; run 31.8 / 58.2 / 290.1 s; MEMORY peak 1975 MB |
| stress, seed 1 | PASS, 54,205,117 checks, 132 probes; run 44.1 / 92.1 / 606.4 s (limit 720 s); MEMORY peak 2262 MB |
| extraction `ops`, `testers`, and `lite --check` | PASS: 79 operations in 59 extractions on g++ and g++-14, the tester's quick run on its extracted build, 0 failures |
| `02-integration.py` | PASS |
| `08-migration.py --check DS02`, `03-workspace.py --check`, `03-consistency.py` and `--braces` | PASS |

```bash
python3 '96-Local Testing/07-checks.py' DS02
python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode stress --seed 1
python3 '96-Local Testing/05-extraction.py' ops --mode full --filter 005-prefix_sum
python3 '96-Local Testing/02-integration.py'
```

Coverage run (2026-12-22, header blob `4b9b3f8d4d21`; `05-testing.md`, Coverage), the stage `005-prefix_sum coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 512 lines with a counter in 2 builds, 1 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 250 branches, 60 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 6, 19, 22, 48, 87, 93, 95, 96, 114, 118, 123, 125, 144, 154, 156, 181, 184, 196, 198, 241, 262, 269, 275, 304, 308, 317, 346, 356, 396, 435, 437, 442, 460, 470, 484, 518, 523, 564, 567, 569, 608, 626, 634, 653, 656, 672, 676, 703, 713, 736, 744, 746, 749, 803, 808, 813, 851, 860, 863 and 866, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 419: the return of `values()` of `DifferenceArrayND` after named-return elision: the lines before it run, and gcov ties only the destructor of `a` on the exception path to it, a compiler-generated edge. (Line numbers of the header after the move of 2026-12-24, `Machine code` line.)

Coverage run (2026-12-22, lite blob `59df83be5f4c`; `05-testing.md`, Coverage), the stage `005-prefix_sum coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 46 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/005-prefix_sum_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 21 branches, 1 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at line 16, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

The move of 2026-12-23 (SUP51), the stage `005-prefix_sum moved`:

Machine code (2026-12-23, header blob `6d9c7e792308`, base blob `4b9b3f8d4d21`): identical against 1ceac4634c98, 3 builds, 3504 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### Rhombus Sums

Rhombus sums by `RhombusSum::sum`, `TrianglePrefixSum::rhombusSum` and `TrianglePrefixSumSimple::rhombusSum` (`96-Local Testing/02-Data Structures/005-prefix_sum_benchmark.py --runs 3`, 2026-11-28): i9-11900H, GCC 15.3.0 and GCC 16.2.1 at `-O2` with assertions, `lng` cells uniform in [0, 1000), 10^6 uniform centers inside the grid shared by the three types, sums compared; medians of 3 runs in ns per query on GCC 15.3.0, beside other sessions, so wall-clock varies by about 10–20% (GCC 16.2.1 ranks the forms the same way). Raw log `005-prefix_sum_benchmark.json` (git-ignored).

| Grid | r = 0 | r = 1 | r = 3 | r = 4 | r = 8 | r = 16 | r = 64 |
|---|---|---|---|---|---|---|---|
| 100 x 100 | 3.3 / 16.3 / 3.8 | 3.5 / 17.7 / 6.2 | 3.4 / 17.7 / 9.6 | 3.4 / 18.0 / 11.4 | 3.6 / 20.2 / 21.3 | 3.9 / 21.2 / 35.9 | 4.1 / 25.3 / 97.2 |
| 1000 x 1000 | 18.0 / 71.0 / 15.0 | 20.6 / 87.3 / 18.6 | 24.0 / 96.0 / 28.9 | 20.4 / 83.7 / 39.1 | 19.7 / 97.0 / 76.8 | 24.5 / 109.8 / 123.3 | 22.9 / 106.4 / 423.1 |
| 2000 x 2000 | 28.0 / 112.6 / 27.5 | 30.9 / 126.5 / 53.4 | 33.5 / 123.1 / 92.5 | 35.1 / 130.7 / 127.4 | 36.6 / 125.5 / 206.3 | 33.2 / 124.9 / 411.8 | 36.6 / 132.8 / 1465.9 |
| 20 x 50000 | — / 79.1 / 16.5 | — / 100.8 / 18.5 | — / 89.7 / 26.7 | — / 102.8 / 29.6 | — / 87.1 / 50.9 | — / 87.3 / 65.6 | — / 78.5 / 67.8 |

Cells are rotated / tables / per row; the driver skips the rotated grid above 2^27 entries (the 20 x 50000 grid needs 2.5e9).

**Conclusion:** The rotated grid's single rectangle sum is the fastest wherever it fits, so `RhombusSum` is that form; the slanted tables read 12 entries in different rows and are 4–6 times slower, and stay in `TrianglePrefixSum`, which needs them for the triangles and gives the rhombus in O(n * m) memory.

The per-row form is faster than the tables below a crossover between r = 4 (2000 x 2000) and r = 16 (1000 x 1000), and at every radius on a grid of few rows (the 20 x 50000 grid), since it reads at most min(2r + 1, n) rows; it matches the rotated grid only at r <= 1, within noise.

An earlier run of 2026-11-28 (the slanted tables against the per-row form, also at 3000 x 3000, GCC 15 and 16) gave the same crossover, and a scratch run of the per-row form reading its row prefixes from `su` (two reads in two rows) won only at r = 0.

The move of 2026-12-24 (SUP51), the stage `005-prefix_sum moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `f46c9a909e3d`, base blob `6d9c7e792308`): identical against f9696e62aaf2, 3 builds, 3504 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `59df83be5f4c`, base blob `59df83be5f4c`): identical against f9696e62aaf2, 3 builds, 3504 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `75b9d3da7894`, base blob `f46c9a909e3d`): identical against ed5217f1f54a, 3 builds, 3504 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `c38774489e39`, base blob `59df83be5f4c`): identical against ed5217f1f54a, 3 builds, 3504 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

The sources of 2026-12-22 are filed ([00-sources.md](00-sources.md#fetched-2026-12-22-ds02-follow-up)). References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

| Source | Use |
|---|---|
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 9 | pp84–85/93 independently support 1D/2D prefix inclusion-exclusion and endpoint differences. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | SubMatrix reference. Its empty-input constructor is not copied; empty matrices need an explicit contract here. |
| [OI Wiki: 前缀和 & 差分](https://oi-wiki.org/basic/prefix-sum/) | 1D/2D prefix sums, four-corner difference signs and offline reconstruction (page update 2026-03-26 at the 2026-09-27 reading); reread 2026-11-12 for higher-dimensional prefix sums one axis at a time: `PrefixSum3D`, `DifferenceArray3D`, and on 2026-11-27 (footer commit `3753eecca`, 2026-11-26; filed as `95-Resources/14-Web Pages/031-oi_wiki-prefix_sum.html`, SHA-256 `ceb699b1834d6b40561fa3fc0a16f9fdcd61c642374f01eb7830a25ffb7b3de1`, the higher-dimensional and difference sections) for the pass over any number of axes, O(k * N), the 2^k-term inclusion-exclusion it calls impractical for large k, and the O(2^k) multidimensional difference update: `PrefixSumND`, `DifferenceArrayND`. |
| [hitonanode offline_sum_of_linear](https://hitonanode.github.io/cplib-cpp/utilities/offline_sum_of_linear.hpp) | Arithmetic-progression range adds through a second-order difference: `DifferenceArray::addArithmetic`. |
| [maspypy Static_Range_Product_Group](https://maspypy.github.io/library/ds/static_range_product_group.hpp) | Group prefix products `inv(p[l]) * p[r]`: `PrefixProduct`. |
| [suisen step_sum](https://suisen-cp.github.io/cp-library-cpp/library/util/step_sum.hpp) | Prefix sums per residue class: `StepSum`. |
| [maspypy all_but_one_products](https://maspypy.github.io/library/other/all_but_one_products.hpp) | Prefix products in the result, then a backward pass: `productsExceptSelf`. Its backward pass also forms the whole product, which is not copied. |
| CodeChef GCDQ editorial; GeeksforGeeks gcd except a range | Prefix and suffix tables: `PrefixSuffixProduct`. |
| anqooqie `online_cumsum`, `online_imos`, `second_order_imos` | Sums and range updates interleaved in index order: `push`, `prefixProd`, `OnlineDifferenceArray`. |
| NowCoder NC225628; Codeforces 407C | Range adds of a polynomial (degree <= 5) and of binomials (k <= 100): `PolynomialDifferenceArray`. |
| JOI 2012 Final D | Triangle updates on a 5000 x 5000 grid: `TriangleDifferenceArray`. |
| TITAN `cycle_cumsum`; AtCoder ABC331 D | `PeriodicPrefixSum`, `PeriodicPrefixSum2D`. |
| AtCoder ABC423 E | `SubarraySums`. |

## Limits and Handoffs

None.

## Aliases

rhombus sum, diamond sum, Manhattan ball sum, 菱形求和, 斜前缀和, 对角线前缀和, triangle sum, 三角形前缀和, pyramid sum; cumulative sum, difference array (OI Wiki: 前缀和 & 差分); Library Checker `static_range_sum`, 二维前缀和, 二维差分, 差分数组, 子矩阵和, 静态区间和; 3D prefix sum, 三维前缀和, 三维差分, 高维前缀和, k-dimensional prefix sum, N-dimensional difference array, 多维前缀和, 高维差分, arithmetic progression add, 等差数列加, 二阶差分, prefix product, 前缀积, step sum, residue class sum, 等间隔求和; product of array except self (LeetCode 238), all but one products, product array puzzle, 除自身以外数组的乘积, 缺一问题; gcd except a range; online cumulative sum, online imos, imos method, いもす法, 累積和; range add polynomial, 区间加多项式, 区间加组合数, Curious Array; triangle imos, 三角形差分; cyclic prefix sum, tiled grid sum, 周期前缀和; sum of subarray sums, 子数组和之和.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit: findings 3, 4, 10–15, 17, 19, 20, 23 and 24 (of 24 package findings) addressed in this header; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-13: prune removed the four `rebuild` methods (cases moved to reconstruction by assignment); full passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases, including common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS02 added `DifferenceArray::addArithmetic`, `PrefixProduct`, `PrefixSum3D`, `DifferenceArray3D` (sweep: hitonanode, maspypy, OI Wiki) and `StepSum` (suisen; adopted by user decision after the review), with 25 probes. The independent review's findings (product bound, `DifferenceArray3D` flat bound, the `PrefixSum` keep row) were fixed or recorded. full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish`: `integrate3D` returns before forming `m * k` on an empty axis (`DifferenceArray3D` with no planes and wide planes overflowed); `values()` no longer builds an m-row prototype when there are no planes (the review's `(0, 50000000, 1)` took 1.2 GB, and `(0, INT_MAX, 0)` would take 48 GiB); the dead empty-axis return of `differentiate3D` removed; the `DifferenceArray3D` complexity line gained its shape terms. full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-27: DS02 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); the open three-dimension cap became `PrefixSumND` and `DifferenceArrayND` (user decision 2026-11-27), with the 3D types moved onto the shared per-axis helpers; the tests found invalid axes after an empty one unchecked and a zero-axis domain narrower than 3D (both fixed), and a test closed the `NDEBUG` corner blow-up (an optimized-build exception, user decision 2026-11-27); the independent review found signed `int` overflow in the `PrefixSumND(a, shape)` odometer on valid shapes near `INT_MAX` and `hi < 0` not counted as empty under `NDEBUG` (both fixed, with regression tests); 20 probes added; full on g++ and g++-14, stress, extraction and integration passed.
- 2026-11-28: DS02 `/finish` follow-up 2 (omission sweep 2026-11-27): `RhombusSum` (the rotated `PrefixSum2D` the row names), `DiagonalPrefixSum`, `TrianglePrefixSum` (slanted prefix tables in O(n * m), with `rhombusSum` for grids too skinny for the rotated one) and its lighter per-row form `TrianglePrefixSumSimple` added on the Benchmarks measurements; the extremes test found `int` overflow at `INT_MIN` in two `triangleSum` offsets (fixed); the reviews corrected the `rhombusBorderSum` side description and the Priority reasons, and added the size probes; 23 probes added. The `ndBoundaries` row now cites the adopted `NDEBUG` boundedness rule.
- 2026-11-28: tests added: probes `difference-negative-size`, `step-class-past-end`, the boxes empty in one axis on a `LLONG_MAX` cell, three max-size probes, the largest admitted `PrefixSum3D`, the wide-plane test, the `NDEBUG` test of 64 empty axes.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (11 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above and the guards under `### Internals`. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 2335 MB) and g++-14 (peak 2308 MB), one stress round (peak 2540 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: the values constructor of `PrefixSumND` returns at once when an axis has no cell or a negative length (tagged, with its item under Internals), its update line names the amortized bound of `add` and `addArithmetic`, `TrianglePrefixSum` has the data line of its two diagonal tables, and the tester covers values beside a zero-length or negative axis, an add from a negative lo and a box from a negative lo under NDEBUG. `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run. The negative-axis test of that guard was added after this run.
- 2026-12-22: DS02 follow-ups 1 and 2: `productsExceptSelf` (RE05, maspypy) and the operations its completeness sweep found: `push`, `prefixProd`, `PrefixSuffixProduct`, `OnlineDifferenceArray`, `PolynomialDifferenceArray`, `TriangleDifferenceArray`, `PeriodicPrefixSum`, `PeriodicPrefixSum2D`, `SubarraySums`; 31 probes added. `excludeOne`, `steepTriangleCover` and `boundedKnapsackExceptItem` went to their rows 063, 071 and 06/029. The review's eight findings were fixed; full on g++ and g++-14, stress, coverage, extraction and integration passed. A first ASan-UBSan full run, on the header before the review's fixes and at a load of 75 to 110, hit the 720 s limit; the runs above repeat it. One `@reviewer` pass over both follow-ups confirmed the algorithms with its own probes and found no wrong answer. Fixed from it: braced lists of `PolynomialDifferenceArray` mean values; `get`, `addPolynomial` and `addBinomial` stay bounded under `NDEBUG`; `addBinomial` asserts a field for k >= 2; the overflow contract of the periodic types; four complexity lines and the missing ones of `clear` and `<<`; 12 probes and the mode sizes.
- 2026-12-23: SUP51: the Overview, the groups and the order of the header's structs (only blocks moved), and the rest of this document in the shape of `02-structure.md` (Header Documents). The run table of 2026-11-10 (SUP25) left Commands and Results, which keeps the latest run; git holds it. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 191 items and failed 9, with all tasks right; the second read the 18 changed items and failed none. After the final review of the same day, a new reader read the 17 changed items and failed 1. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
