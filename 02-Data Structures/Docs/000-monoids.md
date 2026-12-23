# 000-monoids.hpp

## Overview

Each struct in this header is an operation: a rule that combines two elements into one, such as adding them or taking the smaller one. You give an operation to a data structure, which then combines whole ranges of a list. For example, [`SegmentTree<Min<int>>`](003-segmenttree.md) finds the minimum of a range. Operations whose names start with `Range` can also change whole ranges, and you give them to a [`LazySegmentTree`](012-lazysegmenttree.md). If no operation fits, the adapters at the end of the header build a new one from your own functions or from other operations.

**Terms:**

- **Neutral value:** the value that changes nothing when it is combined with another. It is 0 for `Sum`, and the greatest possible number for `Min`.
- **Change:** something that happens to every element of a range at once, such as adding 5 to each.

### Shared Functions

The structs share the names below. `m` stands for an object of any of them, such as `Sum<int> m`. A tree calls most of these functions for you. You mainly call `leaf`, `eval`, and the functions that make a change, such as `m.add(5)`. Most operations need no object: `Sum<int>::op(x, y)` is the same as `m.op(x, y)`.

Every operation has these:

- **`S`:** the type of the elements that the operation combines. For `Sum<int>`, it is `int`. Many operations must remember more than one value, so their `S` is a struct with several fields.
- **`m.op(x, y)`:** returns the result of the operation for `x` and `y`. For `Sum`, it is `x + y`. For `Min`, it is the smaller of the two. For some operations, such as `MatrixProduct`, `m.op(y, x)` gives another result.
- **`m.e()`:** returns the neutral value.

Some operations also have these:

- **`m.leaf(x)`:** turns `x`, one element of your list, into an `S`. If an operation has it, call it for every element before you build a tree.
- **`m.inv(x)`:** returns the element that cancels `x`. If you combine the two, you get the neutral value.
- **`m.eval(f, x)`:** returns the value of the function `f` at `x`. Only operations that combine functions instead of numbers have it, such as `AffineComposite`. If `f` is the function `2 * x + 1`, then `m.eval(f, 3)` is 7.

Operations that change ranges also have these:

- **`F`:** the type of a change.
- **`m.mapping(f, x)`:** returns the element `x` after the change `f`.
- **`m.composition(f, g)`:** joins two changes into one, which does `g` first and then `f`.
- **`m.id()`:** returns the change that does nothing.
- **`m.add(5)`, `m.assign(5)`, and similar:** return a change. For example, `m.add(5)` returns the change that adds 5 to an element. The call `t.apply(l, r, m.add(5))` then adds 5 to the elements `l` to `r - 1` of a tree `t`.

### How the Names Work

The name of an operation that changes ranges has two halves, and both start with `Range`. The first half says how a range can change, and the second half says what a tree finds in a range. So `RangeAddRangeSum` adds a number to a range, and finds the sum of a range.

**Words in the First Half:**

- **`Add`:** adds the same number to every element.
- **`ArithmeticAdd`:** adds numbers that grow by equal steps, such as 5 to the first element, 7 to the second, and 9 to the third.
- **`Chmin`:** replaces every element that is greater than a limit by this limit.
- **`Chmax`:** replaces every element that is less than a limit by this limit.
- **`Assign`:** replaces every element by the same value.
- **`Flip`:** turns every 0 into 1, and every 1 into 0.
- **`Affine`:** replaces every element `x` by `a * x + b`, with the same `a` and `b` for all elements.
- **`Linear`:** multiplies every element by the same matrix. Here, each element is a list of numbers.
- **`AndOrXor`:** combines every element with the same number by `&`, `|`, or `^`.
- **`GcdLcm`:** replaces every element by its greatest common divisor or its least common multiple with the same number.

**Words in the Second Half:**

- **`Sum`:** finds the sum of all elements.
- **`Min`:** finds the smallest element.
- **`Max`:** finds the greatest element.
- **`Index`:** additionally finds the position of the minimum or the maximum.
- **`Count`:** additionally counts the number of times the minimum or the maximum occurs.
- **`TopKCount`:** finds the `K` greatest different values, and counts the number of times each occurs.
- **`Product`:** finds the result of any operation, which stands in the angle brackets. `RangeAssignRangeProduct<Gcd<int>>` finds the greatest common divisor.
- **`Composite`:** finds one function that does the same as all functions of the range, one after the other. Here, each element is a function. For `2 * x` and then `x + 1`, the result is `2 * x + 1`.
- **`MaxSubarray`:** finds the greatest sum of elements that stand next to each other. `MinSubarray` finds the smallest one.
- **`RunCount`:** counts the number of blocks of equal elements. The list 1, 1, 2, 1 has three such blocks: 1 1, then 2, and then 1.
- **`Inversion`:** counts the number of pairs of a 1 and a 0 to its right.
- **`SumSquares`:** finds the sum of the squares of all elements.
- **`PowerSums`:** finds the sum of `x^i` over all elements `x`, for each `i` below `K`.
- **`AndOrXor`:** combines all elements with `&`, with `|`, and with `^`.
- **`GcdLcm`:** finds the greatest common divisor or the least common multiple of all elements.
- **`HistoricMax`:** finds the greatest value that any element of the range has ever had. `HistoricMin` finds the smallest one.
- **`HistoricSum`:** finds the sum of all values that were recorded. The change `tick()` records the present value of every element.

Every struct with `AndOrXor`, `GcdLcm`, or `Chmin` in its name also has the change `assign`, which its name does not show.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the sum or the greatest common divisor</td><td><code>Sum&lt;T&gt;</code><br><code>Gcd&lt;T&gt;</code></td><td class=mid><a href="#basic-operations">Basic Operations</a></td></tr>
<tr><td>Find the minimum, its position, or how often it occurs</td><td><code>Min&lt;T&gt;</code><br><code>MinIndex&lt;T&gt;</code><br><code>MinCount&lt;T&gt;</code></td><td class=mid><a href="#minimum-and-maximum">Minimum and Maximum</a></td></tr>
<tr><td>Find the greatest sum of elements that stand next to each other</td><td><code>MaxSubarray&lt;T&gt;</code></td><td class=mid><a href="#subarrays-and-runs">Subarrays and Runs</a></td></tr>
<tr><td>Apply functions <code>a * x + b</code> one after the other</td><td><code>AffineComposite&lt;T&gt;</code></td><td class=mid><a href="#function-composition">Function Composition</a></td></tr>
<tr><td>Multiply square matrices, each with <code>K</code> rows and <code>K</code> columns</td><td><code>MatrixProduct&lt;T, K&gt;</code></td><td class=mid><a href="#matrices">Matrices</a></td></tr>
<tr><td>Add a number to a range, and find the sum or the minimum of a range</td><td><code>RangeAddRangeSum&lt;T&gt;</code><br><code>RangeAddRangeMin&lt;T&gt;</code></td><td class=mid><a href="#range-add">Range Add</a></td></tr>
<tr><td>Add to a range or replace it by one value, and find the minimum or maximum of a range</td><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;</code></td><td class=mid><a href="#range-add">Range Add</a></td></tr>
<tr><td>Replace all elements of a range by one value, and find the sum of a range</td><td><code>RangeAssignRangeSum&lt;T&gt;</code></td><td class=mid><a href="#range-assign-and-flip">Range Assign and Flip</a></td></tr>
<tr><td>Add to a range, multiply it, or replace it by one value, and find the sum of a range</td><td><code>RangeAffineRangeSum&lt;T&gt;</code></td><td class=mid><a href="#range-affine">Range Affine</a></td></tr>
<tr><td>Build an operation from your own function</td><td><code>Monoid{unit, f}</code></td><td class=mid><a href="#adapters">Adapters</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/000-monoids.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

```cpp
// Include one more header. It holds `LazySegmentTree`, which the examples use.
#include "02-Data Structures/012-lazysegmenttree.hpp"

// Make a list of numbers.
vector<lng> a = {2, -3, 4, 1};

// Write a helper that turns every element of a list into a leaf, and combines all leaves.
template<typename M, typename T>
auto combineAll(M m, const vector<T> &list) {
    auto res = m.e();
    for (T x : list) { res = m.op(res, m.leaf(x)); }
    return res;}

// Write a helper that turns every element of a list into a leaf, and builds a tree from the leaves.
// The type of a leaf is `M::S`. In a template, C++ needs the word `typename` in front of it.
template<typename M, typename T>
LazySegmentTree<M> makeTree(M m, const vector<T> &list) {
    vector<typename M::S> leaves;
    for (T x : list) { leaves.push_back(m.leaf(x)); }
    return LazySegmentTree<M>(leaves, m);}
```

#### Basic Operations

```cpp
// Combine the numbers 6 and 4 with each operation.
Sum<int>::op(6, 4);    // = 10
Mul<int>::op(6, 4);    // = 24
Gcd<int>::op(6, 4);    // = 2
Lcm<int>::op(6, 4);    // = 12
And<int>::op(6, 4);    // = 4
Or<int>::op(6, 4);     // = 6
Xor<int>::op(6, 4);    // = 2

// Get the neutral value of `Sum`. Adding it to a number changes nothing.
Sum<int>::e();         // = 0

// Get the number that cancels 6. For `Sum` it is -6, because 6 + (-6) is the neutral value 0.
Sum<int>::inv(6);      // = -6

// For `Xor` it is 6 itself, because 6 ^ 6 is the neutral value 0.
Xor<int>::inv(6);      // = 6
```

#### Minimum and Maximum

```cpp
// Combine the numbers 6 and 4 with each operation.
Min<int>::op(6, 4);    // = 4
Max<int>::op(6, 4);    // = 6

// Find the minimum and the maximum of the list 2, -3, 4, 1 together.
auto both = combineAll(MinMax<lng>(), a);
both.mn;               // = -3
both.mx;               // = 4
```

```cpp
// Make a list, and find its minimum and the position of the minimum.
// Each leaf gets two arguments here: the position of an element, and its value.
vector<int> b = {5, 2, 7, 2};
MinIndex<int> least;
auto low = least.e();
for (int i = 0; i < 4; ++i) { low = least.op(low, least.leaf(i, b[i])); }
low.x;     // = 2
low.i;     // = 1

// Find the maximum and its position in the same way.
MaxIndex<int> greatest;
auto high = greatest.e();
for (int i = 0; i < 4; ++i) { high = greatest.op(high, greatest.leaf(i, b[i])); }
high.x;    // = 7
high.i;    // = 2
```

```cpp
// Find the minimum of the list 5, 2, 7, 2, and count the number of times it occurs.
auto lows = combineAll(MinCount<int>(), b);
lows.x;       // = 2
lows.cnt;     // = 2

// Do the same for the maximum.
auto highs = combineAll(MaxCount<int>(), b);
highs.x;      // = 7
highs.cnt;    // = 1

// Find the greatest value, the greatest value below it, and the number of times each occurs.
auto top = combineAll(Max2<int>(), b);
top.x1;       // = 7
top.c1;       // = 1
top.x2;       // = 5
top.c2;       // = 1

// Find the smallest value, the smallest value above it, and the number of times each occurs.
auto bottom = combineAll(Min2<int>(), b);
bottom.x1;    // = 2
bottom.c1;    // = 2
bottom.x2;    // = 5
bottom.c2;    // = 1
```

```cpp
// Find the 3 greatest elements of the list 5, 2, 7, 2.
combineAll(TopK<int, 3>(), b).x;                       // = {7, 5, 2}

// Find the 3 smallest elements. Both 2s count.
// The comparison `std::greater<int>` turns the order around.
combineAll(TopK<int, 3, std::greater<int>>(), b).x;    // = {2, 2, 5}

// Now each element has a value and a colour, and the colour is the key.
// Three elements have the values 9, 8, and 5, and the colours 1, 1, and 2, respectively.
TopKDistinctKeys<int, int, 2> best;
auto two = best.op(best.leaf(9, 1), best.leaf(8, 1));
two = best.op(two, best.leaf(5, 2));

// Read the 2 greatest values with different colours. The 8 is left out,
// because the 9 has the same colour.
two.x;                                                 // = {(9, 1), (5, 2)}
```

#### Subarrays and Runs

```cpp
// Choose elements of the list 2, -3, 4, 1 that stand next to each other.
// Find the greatest sum that they can have, which is 4 + 1, and the smallest one, which is -3.
combineAll(MaxSubarray<lng>(), a).best;      // = 5
combineAll(MinSubarray<lng>(), a).best;      // = -3

// Choose two elements, and subtract the left one from the right one.
// Find the greatest result, which is 4 - (-3).
combineAll(MaxGain<lng>(), a).best;          // = 7

// Find the smallest result, which is -3 - 2.
combineAll(MinGain<lng>(), a).best;          // = -5

// Count the number of blocks of equal elements. Here, they are 1 1, then 2 2 2, and then 1.
vector<int> blocks = {1, 1, 2, 2, 2, 1};
combineAll(RunCount<int>(), blocks).runs;    // = 3

// Find the only element that can fill more than half of a list.
vector<int> votes = {3, 1, 3, 3};
combineAll(MajorityVote<int>(), votes).x;    // = 3
```

```cpp
// Take a list of zeros and ones. Find the length of its longest block of ones.
vector<int> bits = {1, 1, 0, 1};
auto ones = combineAll(LongestRun(), bits);
ones.best;     // = 2

// Count the number of ones in the whole list.
ones.ones;     // = 3

// Read the brackets ")((" from left to right. Use 1 for "(", and 0 for ")".
vector<int> brackets = {0, 1, 1};
auto left = combineAll(BracketBalance(), brackets);

// Count the number of "(" that no later ")" closes.
left.open;     // = 2

// Count the number of ")" that have no "(" before them to close.
left.close;    // = 1
```

#### Function Composition

```cpp
// The elements are functions now, and {a, b} stands for the function a * x + b.
// Combine 2 * x + 3 with 5 * x + 1. The left one is applied first, so the result is 10 * x + 16.
AffineComposite<lng> affine;
auto f = affine.op({2, 3}, {5, 1});
f.a;                           // = 10
f.b;                           // = 16

// Apply the combined function to the value x = 1. The function `eval` does this.
affine.eval(f, 1);             // = 26

// Make the function that turns every value into 4, and apply it to the value 9.
Assign<int> set;
set.eval(set.assign(4), 9);    // = 4

// The neutral value `e()` is the function that keeps every value. Apply it to the value 9.
set.eval(set.e(), 9);          // = 9
```

```cpp
// Build a function in three steps: add 5, then lower the result to at most 10,
// and then raise it to at least 8.
AddChminChmax<int> limits;
auto g = limits.op(limits.add(5), limits.chmin(10));
g = limits.op(g, limits.chmax(8));

// Apply it to the values 4, 70, and -7.
limits.eval(g, 4);                    // = 9
limits.eval(g, 70);                   // = 10
limits.eval(g, -7);                   // = 8

// Make the function that turns every value into 3, and apply it to the value 70.
limits.eval(limits.assign(3), 70);    // = 3
```

```cpp
// Build a function in two steps: keep only the bits of 6, and then flip the bit of 1.
BitwiseComposite<int> bitwise;
auto h = bitwise.op(bitwise.andWith(6), bitwise.xorWith(1));

// Apply it to the value 12. First, 12 & 6 is 4. Then, 4 ^ 1 is 5.
bitwise.eval(h, 12);                    // = 5

// Make the function that sets the bit of 8, and apply it to the value 1.
bitwise.eval(bitwise.orWith(8), 1);     // = 9

// Make the function that turns every value into 3, and apply it to the value 12.
bitwise.eval(bitwise.assign(3), 12);    // = 3

// Build a function in two steps: add 5, and then divide by 3 and round down.
AddFloorDivComposite divide;
auto d = divide.op(divide.add(5), divide.floorDiv(3));

// Apply it to the values 6 and -9.
divide.eval(d, 6);                      // = 3
divide.eval(d, -9);                     // = -2
```

```cpp
// The list {1, 2, 0} stands for the permutation that moves 0 to 1, 1 to 2, and 2 to 0.
PermutationComposite<3> perm;
array<int, 3> p = {1, 2, 0}, q = {0, 2, 1};
perm.eval(p, 0);    // = 1

// Do `p` first and then `q`. So 0 moves to 1, and then from 1 to 2.
perm.op(p, q);      // = {2, 1, 0}

// Get the permutation that undoes `p`. It moves 1 back to 0, 2 back to 1, and 0 back to 2.
perm.inv(p);        // = {2, 0, 1}
```

#### Matrices

```cpp
// Multiply the matrix with the rows 1 1 and 1 0 by itself.
MatrixProduct<lng, 2> product;
array<array<lng, 2>, 2> step = {{{1, 1}, {1, 0}}};
product.op(step, step);                           // = {{2, 1}, {1, 1}}

// Describe a graph with two edges: from 0 to 1 with weight 5, and from 1 to 0 with weight 2.
// Entry [i][j] holds the weight of the edge from i to j, or `none` if there is no edge.
const lng none = MaxPlusMatrix<lng, 2>::NONE;
array<array<lng, 2>, 2> edges = {{{none, 5}, {2, none}}};

// Combine the matrix with itself. Entry [i][j] is now the weight of the heaviest path
// from i to j with exactly 2 edges.
MaxPlusMatrix<lng, 2>::op(edges, edges)[0][0];    // = 7
```

```cpp
// Do the same for the lightest path. There are two paths from 0 to 0 with 2 edges.
// They weigh 1 + 1 and 5 + 2.
array<array<lng, 2>, 2> roads = {{{1, 5}, {2, 3}}};
MinPlusMatrix<lng, 2>::op(roads, roads)[0][0];    // = 2
```

#### Powers

```cpp
// Combine 4 copies of the number 3 with `Mul`. This is 3 * 3 * 3 * 3.
monoidPow<Mul<lng>>(3, 4);                           // = 81

// Combine -3 copies of the number 5 with `Sum`. This is -3 * 5.
// A negative number of copies needs an operation with the function `inv`.
monoidPow<Sum<lng>>(5, -3);                          // = -15

// Combine 10 copies of a matrix. Entry [0][1] of this power is the Fibonacci number F(10).
array<array<lng, 2>, 2> step = {{{1, 1}, {1, 0}}};
monoidPow<MatrixProduct<lng, 2>>(step, 10)[0][1];    // = 55
```

#### Range Add

```cpp
// Build a tree from the list 2, -3, 4, 1. Add 10 to the positions 1 and 2, and find the sum.
// The list is now 2, 7, 14, 1.
RangeAddRangeSum<lng> addSum;
auto sums = makeTree(addSum, a);
sums.apply(1, 3, addSum.add(10));
sums.allProd().sum;    // = 24
```

```cpp
// Build a tree with 4 zeros. Each leaf gets the position of an element and its value.
RangeArithmeticAddRangeSum<lng> addSteps;
LazySegmentTree<RangeArithmeticAddRangeSum<lng>> steps(4);
for (int i = 0; i < 4; ++i) { steps.set(i, addSteps.leaf(i, 0)); }

// Add 5 to position 1, and 2 more at each next position. The list is now 0, 5, 7, 9.
// `progression` takes the first position, the first number, and the step.
steps.apply(1, 4, addSteps.progression(1, 5, 2));
steps.get(3).sum;       // = 9
steps.allProd().sum;    // = 21
```

```cpp
// Build a tree from the list 2, -3, 4, 1. This operation has no `leaf`, so the tree takes the list
// as it is. Add 10 to the positions 1 and 2, and find the minimum. The list is now 2, 7, 14, 1.
RangeAddRangeMin<lng> addMin;
LazySegmentTree<RangeAddRangeMin<lng>> minimums(a);
minimums.apply(1, 3, addMin.add(10));
minimums.allProd();    // = 1

// Make the same change, and find the maximum.
RangeAddRangeMax<lng> addMax;
LazySegmentTree<RangeAddRangeMax<lng>> maximums(a);
maximums.apply(1, 3, addMax.add(10));
maximums.allProd();    // = 14
```

```cpp
// Make the same change, and find the minimum and its position.
// Each leaf gets the position of an element and its value.
RangeAddRangeMinIndex<lng> addMinIndex;
LazySegmentTree<RangeAddRangeMinIndex<lng>> lowest(4);
for (int i = 0; i < 4; ++i) { lowest.set(i, addMinIndex.leaf(i, a[i])); }
lowest.apply(1, 3, addMinIndex.add(10));
lowest.allProd().x;     // = 1
lowest.allProd().i;     // = 3

// Make the same change, and find the maximum and its position.
RangeAddRangeMaxIndex<lng> addMaxIndex;
LazySegmentTree<RangeAddRangeMaxIndex<lng>> highest(4);
for (int i = 0; i < 4; ++i) { highest.set(i, addMaxIndex.leaf(i, a[i])); }
highest.apply(1, 3, addMaxIndex.add(10));
highest.allProd().x;    // = 14
highest.allProd().i;    // = 2
```

```cpp
// Build a tree from the list 5, 4, 1. Add 3 to position 2, which gives 5, 4, 4.
// Find the minimum, and count the number of times it occurs.
vector<lng> c = {5, 4, 1};
RangeAddRangeMinCount<lng> addMinCount;
auto lows = makeTree(addMinCount, c);
lows.apply(2, 3, addMinCount.add(3));
lows.allProd().x;       // = 4
lows.allProd().cnt;     // = 2

// Make the same change. Find the maximum, and count the number of times it occurs.
RangeAddRangeMaxCount<lng> addMaxCount;
auto highs = makeTree(addMaxCount, c);
highs.apply(2, 3, addMaxCount.add(3));
highs.allProd().x;      // = 5
highs.allProd().cnt;    // = 1

// Make the same change. Find the 2 greatest different values,
// and count the number of times each occurs.
RangeAddRangeTopKCount<lng, 2> addTop;
auto top = makeTree(addTop, c);
top.apply(2, 3, addTop.add(3));
top.allProd().x;        // = {5, 4}
top.allProd().cnt;      // = {1, 2}
```

```cpp
// Build a tree from the list 2, -3, 4, 1. Add 5 to every element, which gives 7, 2, 9, 6.
RangeAddChminChmaxRangeMinMax<lng> clamp;
auto limited = makeTree(clamp, a);
limited.apply(0, 4, clamp.add(5));

// Lower every element to at most 8, which gives 7, 2, 8, 6. Find the maximum.
limited.apply(0, 4, clamp.chmin(8));
limited.allProd().mx;    // = 8

// Raise every element to at least 3, and replace the first one by 4. This gives 4, 3, 8, 6.
limited.apply(0, 4, clamp.chmax(3));
limited.apply(0, 1, clamp.assign(4));
limited.allProd().mn;    // = 3
```

#### Range Assign and Flip

```cpp
// Build a tree from the list 2, -3, 4, 1. Replace the elements at the positions 0 to 2 by 5.
// The list is now 5, 5, 5, 1. Find the sum.
RangeAssignRangeSum<lng> setSum;
auto sums = makeTree(setSum, a);
sums.apply(0, 3, setSum.assign(5));
sums.allProd().sum;      // = 16

// The list 2, 5, 7 becomes 3, 3, 7. Find the product, which is 3 * 3 * 7.
// You can write any other operation in place of `Mul<lng>`.
RangeAssignRangeProduct<Mul<lng>> setProduct;
auto products = makeTree(setProduct, vector<lng>{2, 5, 7});
products.apply(0, 2, setProduct.assign(3));
products.allProd().x;    // = 63
```

```cpp
// Each element is a function here: 2 * x + 1, and then x + 3.
RangeAssignRangeComposite<lng> setFunction;
vector leaves = {setFunction.leaf(2, 1), setFunction.leaf(1, 3)};
LazySegmentTree<RangeAssignRangeComposite<lng>> functions(leaves);

// Apply all functions from left to right. Together, they are 2 * x + 4.
functions.allProd().a;    // = 2
functions.allProd().b;    // = 4

// Replace both functions by 3 * x. Together, they are now 9 * x.
functions.apply(0, 2, setFunction.assign(3, 0));
functions.allProd().a;    // = 9
functions.allProd().b;    // = 0
```

```cpp
// The list 2, -3, 4, 1 becomes -5, -5, -5, 1.
// Find the greatest sum of elements that stand next to each other, which is only the 1.
RangeAssignRangeMaxSubarray<lng> setMost;
auto most = makeTree(setMost, a);
most.apply(0, 3, setMost.assign(-5));
most.allProd().best;     // = 1

// Make the same change. Find the smallest such sum, which is -5 - 5 - 5.
RangeAssignRangeMinSubarray<lng> setLeast;
auto least = makeTree(setLeast, a);
least.apply(0, 3, setLeast.assign(-5));
least.allProd().best;    // = -15

// Make the same change. Count the number of blocks of equal elements: -5 -5 -5, and then 1.
RangeAssignRangeRunCount<lng> setRuns;
auto runs = makeTree(setRuns, a);
runs.apply(0, 3, setRuns.assign(-5));
runs.allProd().runs;     // = 2
```

```cpp
// Build a tree from the bits 1, 0, 0, 1, and flip all of them. They are now 0, 1, 1, 0.
// Find the length of the longest block of ones.
vector<int> bits = {1, 0, 0, 1};
RangeAssignFlipRangeProduct<LongestRun> flipRun;
auto longest = makeTree(flipRun, bits);
longest.apply(0, 4, flipRun.flip());
longest.allProd().x.best;    // = 2

// Set the last two bits to 1. The bits are now 0, 1, 1, 1.
longest.apply(2, 4, flipRun.assign(true));
longest.allProd().x.best;    // = 3

// Take the bits 1, 0, 0, 1 again. Count the number of pairs of a 1 and a 0 further right.
RangeFlipRangeInversion flipPairs;
auto inversions = makeTree(flipPairs, bits);
inversions.allProd().inv;    // = 2

// Flip the first bit, which gives 0, 0, 0, 1. No 0 stands to the right of the 1 now.
inversions.apply(0, 1, flipPairs.flip());
inversions.allProd().inv;    // = 0
```

#### Range Affine

```cpp
// Build a tree from the list 2, -3, 4, 1. Replace each x at the positions 0 to 2 by 2 * x + 1.
// The list is now 5, -5, 9, 1. Find the sum.
RangeAffineRangeSum<lng> affineSum;
auto sums = makeTree(affineSum, a);
sums.apply(0, 3, affineSum.affine(2, 1));
sums.allProd().sum;      // = 10

// Make the same change. Find the sum of the squares, which is 25 + 25 + 81 + 1.
RangeAffineRangeSumSquares<lng> affineSquares;
auto squares = makeTree(affineSquares, a);
squares.apply(0, 3, affineSquares.affine(2, 1));
squares.allProd().sq;    // = 132

// Make the same change. Find the sums of x^0, x^1, x^2, and x^3 over all elements x.
RangeAffineRangePowerSums<lng, 4> affinePowers;
auto powers = makeTree(affinePowers, a);
powers.apply(0, 3, affinePowers.affine(2, 1));
powers.allProd();        // = {4, 10, 132, 730}
```

```cpp
// Build a tree from the list 2, -3, 4, 1. Each leaf gets the position of an element and its value.
RangeAffineRangeSumMinMaxIndex<lng> affineMax;
LazySegmentTree<RangeAffineRangeSumMinMaxIndex<lng>> extremes(4);
for (int i = 0; i < 4; ++i) { extremes.set(i, affineMax.leaf(i, a[i])); }

// Multiply every element by -1, which gives -2, 3, -4, -1.
extremes.apply(0, 4, affineMax.affine(-1, 0));

// Find the maximum and its position, and then the minimum and its position.
extremes.allProd().mx;     // = 3
extremes.allProd().mxi;    // = 1
extremes.allProd().mn;     // = -4
extremes.allProd().mni;    // = 2

// Each element is a pair of numbers here. The list holds the pairs (1, 10) and (2, 20).
vector<array<lng, 2>> pairs = {{1, 10}, {2, 20}};
LazySegmentTree<RangeLinearRangeSum<lng, 2>> vectors(pairs);

// Replace every pair (x, y) by (x + y, y). The matrix with the rows 1 1 and 0 1 does this.
vectors.apply(0, 2, {{{1, 1}, {0, 1}}});
vectors.allProd();         // = {33, 30}
```

#### Range Bitwise and GCD

```cpp
// Build a tree from the list 5, 3, 6. In every element, keep only the bits of 6.
// This gives 4, 2, 6.
vector<int> numbers = {5, 3, 6};
RangeAndOrXorRangeAndOrXor<int> bitAll;
auto all = makeTree(bitAll, numbers);
all.apply(0, 3, bitAll.andWith(6));

// Combine all elements with `&`, with `|`, and with `^`.
all.allProd().band;    // = 0
all.allProd().bor;     // = 6
all.allProd().bxor;    // = 0

// Set the bit of 1 in every element, which gives 5, 3, 7.
all.apply(0, 3, bitAll.orWith(1));

// Flip the bit of 2 in every element, which gives 7, 1, 5.
all.apply(0, 3, bitAll.xorWith(2));

// Replace the last element by 3, which gives 7, 1, 3. Combine all elements with `&`.
all.apply(2, 3, bitAll.assign(3));
all.allProd().band;    // = 1
```

```cpp
// Make the same changes, but find the sum. The 3 in the angle brackets is the number of bits
// that the elements can have.
RangeAndOrXorRangeSum<int, 3> bitSum;
auto sums = makeTree(bitSum, numbers);
sums.apply(0, 3, bitSum.andWith(6));

// The function `sum` turns the result of the tree into the sum of 4, 2, 6.
bitSum.sum(sums.allProd());    // = 12

// The list becomes 7, 1, 3.
sums.apply(0, 3, bitSum.orWith(1));
sums.apply(0, 3, bitSum.xorWith(2));
sums.apply(2, 3, bitSum.assign(3));
bitSum.sum(sums.allProd());    // = 11
```

```cpp
// Build a tree from the list 12, 18, 30. The word `true` says that you also want the lcm.
RangeGcdLcmRangeGcdLcm<lng, true> gcdLcm;
auto divisors = makeTree(gcdLcm, vector<lng>{12, 18, 30});

// Replace each element x by gcd(x, 12), which gives 12, 6, 6. Find the gcd and the lcm.
divisors.apply(0, 3, gcdLcm.gcdWith(12));
divisors.allProd().g;    // = 6
divisors.allProd().l;    // = 12

// Replace each of the first two elements x by lcm(x, 4), and the last element by 8.
// This gives 12, 12, 8.
divisors.apply(0, 2, gcdLcm.lcmWith(4));
divisors.apply(2, 3, gcdLcm.assign(8));
divisors.allProd().g;    // = 4
divisors.allProd().l;    // = 24
```

#### Range Add with History

```cpp
// Add 10 to every element of the list 2, -3, 4, 1. Then subtract 20 from every element.
RangeAddRangeHistoricMax<lng> addRecord;
auto records = makeTree(addRecord, a);
records.apply(0, 4, addRecord.add(10));
records.apply(0, 4, addRecord.add(-20));

// Find the maximum now, and the greatest value that any element has ever had.
records.allProd().x;    // = -6
records.allProd().h;    // = 14

// Take the list 2, -3, 4, 1 again. Subtract 10 from every element, and then add 20.
// Find the minimum now, and the smallest value that any element has ever had.
RangeAddRangeHistoricMin<lng> addWorst;
auto worst = makeTree(addWorst, a);
worst.apply(0, 4, addWorst.add(-10));
worst.apply(0, 4, addWorst.add(20));
worst.allProd().x;      // = 7
worst.allProd().h;      // = -13
```

```cpp
// Replace the first two elements by 9, which gives 9, 9, 4, 1. Then subtract 5 from every element.
RangeAddAssignRangeMaxHistoricMax<lng> setRecord;
auto best = makeTree(setRecord, a);
best.apply(0, 2, setRecord.assign(9));
best.apply(0, 4, setRecord.add(-5));

// Find the maximum now, and the greatest value ever.
best.allProd().x;     // = 4
best.allProd().h;     // = 9

// Take the list 2, -3, 4, 1 again. Replace the first two elements by 9, and then add 5 to
// every element. Find the minimum now, and the smallest value ever.
RangeAddAssignRangeMinHistoricMin<lng> setWorst;
auto least = makeTree(setWorst, a);
least.apply(0, 2, setWorst.assign(9));
least.apply(0, 4, setWorst.add(5));
least.allProd().x;    // = 6
least.allProd().h;    // = -3
```

```cpp
// Give every element a history, which starts at 0. `tick` adds the present value to the history.
// Call it for the list 2, -3, 4, 1. Then add 1 to every element, and call it again.
RangeAddRangeHistoricSum<lng> history;
auto past = makeTree(history, a);
past.apply(0, 4, history.tick());
past.apply(0, 4, history.add(1));
past.apply(0, 4, history.tick());

// Find the sum of the present values. Then find the sum of the histories, which is 4 + 8.
past.allProd().sum;    // = 8
past.allProd().h;      // = 12
```

#### Adapters

```cpp
// Build an operation that joins two strings. Give it the neutral value and a function.
auto append = [](string x, string y) { return x + y; };
Monoid join{string(), append};
join.op("ab", "c");    // = "abc"

// Join a whole list of strings, starting with the neutral value.
vector<string> words = {"ab", "c", "d"};
string text = join.e();
for (string word : words) { text = join.op(text, word); }
text;                  // = "abcd"

// Write an operation on the numbers 0 and 1 as a table. Row a and column b hold the result
// for a and b. The last argument is the neutral value.
TableMonoid table{{{0, 1}, {1, 0}}, 0};
table.op(1, 1);        // = 0
table.op(1, 0);        // = 1
```

```cpp
// Build an operation that also changes ranges. The function `act` returns x after the change f.
// `Min` uses LLONG_MAX as its neutral value, and a change must keep it.
auto act = [](lng f, lng x) { return x == LLONG_MAX ? x : x + f; };

// Write how to join two changes. Adding g and then f is the same as adding f + g.
auto compose = [](lng f, lng g) { return f + g; };

// The arguments are the operation, the change that does nothing, and your two functions.
ActedMonoid mine{Min<lng>(), lng(0), act, compose};

// Build a tree from the list 2, -3, 4, 1. Add 10 to the first two elements, and find the minimum.
LazySegmentTree tree(a, mine);
tree.apply(0, 2, 10);
tree.allProd();    // = 1
```

```cpp
// Use an operation that has no neutral value. This one always keeps the right element.
struct Last { using S = int; static S op(S x, S y) { return y; } };
OptionalMonoid<Last> last;
last.op(4, 7).value();              // = 7

// The neutral value is now an empty `optional`. It changes nothing.
last.op(4, last.e()).value();       // = 4

// Combine pairs. Take the minimum of the first values, and the sum of the second values.
PairMonoid<Min<int>, Sum<int>> pairs;
pairs.op({3, 3}, {5, 5});           // = (3, 8)

// Combine arrays of 3 numbers. Add the numbers at each position.
ArrayMonoid<Sum<int>, 3> arrays;
arrays.op({1, 2, 3}, {4, 5, 6});    // = {5, 7, 9}
```

```cpp
// Add up every prefix of the list 2, -3, 4, 1. The sums are 0, 2, -1, 3, and 4.
// Find the smallest of these sums, and the sum of the whole list.
PrefixFold<Sum<lng>, Min<lng>> prefix;
auto sums = combineAll(prefix, a);
sums.best;                // = -1
sums.total;               // = 4

// Swap the two sides of `join`. The right string now stands first.
Opposite swapped{join};
swapped.op("ab", "c");    // = "cab"

// Keep the result in both directions: x from left to right, and y from right to left.
Reversible both{join};
auto word = both.op(both.leaf("ab"), both.leaf("c"));
word.x;                   // = "abc"
word.y;                   // = "cab"

// Swap the two directions. A tree uses this function to reverse a range.
both.reverse(word).x;     // = "cab"
```

```cpp
// A `DualSegmentTree` changes ranges and reads single elements. It needs only changes.
// Here, a change gives a number to a range, and each element keeps the greatest one it gets.
DualSegmentTree<MonoidAction<Max<lng>>> kept(4);

// Give the number 5 to the positions 0 to 2, and then the number 2 to the positions 1 to 3.
kept.apply(0, 3, 5);
kept.apply(1, 4, 2);
kept.get(1);                           // = 5
kept.get(3);                           // = 2

// Here, each change is a function a * x + b. Apply the change 2 * x + 3 to the element 10.
MonoidAction<AffineComposite<lng>> functions;
AffineComposite<lng>::S change = {2, 3};
functions.mapping(change, lng(10));    // = 23
```

### Good to Know

The most important points come first.

- **Your own operation:** `op(op(x, y), z)` and `op(x, op(y, z))` must be equal for all elements. Otherwise the results are wrong. `op(x, y)` and `op(y, x)` may differ.
- **Large numbers:** every result must fit the type `T`. So write `Sum<lng>`, not `Sum<int>`, if a sum can be greater than about 2 billion. A tree also joins changes, so the sums and products of the changes must fit too.
- **Start values:** the tree `LazySegmentTree<M> t(n)` holds neutral values, and a change such as `add` leaves them as they are. So set every element first, for example to `m.leaf(0)`. `RangeAddRangeMin` and `RangeAddRangeMax` have no `leaf`. Build their tree from a list, such as `vector<lng>(n)` for zeros.
- **Reserved values:** the minimum and maximum operations use the greatest or smallest number of `T` as their neutral value. No element should ever reach it.
- **No majority:** `MajorityVote` returns some value even if none fills more than half of the range. Count how often the value occurs to be sure.
- **Order of functions:** `op(f, g)` applies `f` first and then `g`. This holds for all operations that combine functions, such as `AffineComposite`. For changes, `composition(f, g)` does `g` first and then `f`.
- **Objects with data:** an object `mine` of `Monoid`, `ActedMonoid`, or `TableMonoid` holds functions or a table. A tree needs these too, so pass the object as the last argument: `LazySegmentTree tree(a, mine)`.
- **Slow assignments:** in `RangeAssignRangeProduct`, `RangeAssignRangeComposite`, and `RangeAssignFlipRangeProduct`, the change `assign` costs more. It takes O(log(*n*)^2) in a tree with *n* elements.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Per call:** the time for one call of a function of the struct, such as `op`. The memory below it is for the struct and one element.
- **In calls of `M`:** the number of times that the code calls the functions of `M`. Multiply it by the time of one such call.
- **Beside `M`:** the time of the functions of `M` comes on top of this time.

**Names in the Calls:**

- **`A`:** the operation that combines the first values of the pairs in `PairMonoid<A, B>`
- **`B`:** the operation that combines the second values of these pairs. In `RangeAndOrXorRangeSum`, the number of bits
- **`K`:** a size, such as the number of rows of a matrix
- **`M`:** an operation, such as `Min<int>`
- **`N`:** an operation that combines the results of `M`
- **`S`:** the type of the elements that `M` combines
- **`T`:** the type of the numbers, such as `lng`. For sums and products modulo `P`, write [`ModIntMini<P>`](../../01-Core/Docs/08-modintmini.md)
- **`U`:** the type of the keys, such as `int`

**Symbols in the Last Column:**

- ***k*:** the number of copies in `monoidPow`
- ***len*:** the number of elements that a tree changes with one call of `mapping`
- ***m*:** the number of rows of the table in `TableMonoid`
- ***x*:** the greatest number that the call gets

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="329b028c"><th rowspan="7">Basic Operations</th><td><code>Sum&lt;T&gt;</code></td><td>Adds elements<br><code>inv(x)</code>: the number <code>-x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fa1fcfe3"><td><code>Mul&lt;T&gt;</code></td><td>Multiplies elements</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="47e8c623"><td><code>Gcd&lt;T&gt;</code></td><td>Finds the greatest common divisor<br>The elements must be at least 0</td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2457c10f"><td><code>Lcm&lt;T&gt;</code></td><td>Finds the least common multiple<br>The elements must be at least 1, and every result must fit the type <code>T</code></td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="42bbe650"><td><code>And&lt;T&gt;</code></td><td>Keeps the bits that are 1 in every element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7ba744a3"><td><code>Or&lt;T&gt;</code></td><td>Keeps the bits that are 1 in at least one element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9bd96d00"><td><code>Xor&lt;T&gt;</code></td><td>Combines the bits of whole numbers with xor<br><code>inv(x)</code>: the number <code>x</code> itself</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7ba17c97"><th rowspan="8">Minimum and Maximum</th><td><code>Min&lt;T&gt;</code></td><td>Takes the smaller element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65ea989b"><td><code>Max&lt;T&gt;</code></td><td>Takes the greater element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a4d6419c"><td><code>MinMax&lt;T&gt;</code></td><td>Finds the minimum <code>mn</code> and the maximum <code>mx</code><br><code>leaf(x)</code>: the element <code>x</code>, which is its own minimum and maximum</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="46855ca7"><td><code>MinIndex&lt;T&gt;</code><br><code>MaxIndex&lt;T&gt;</code></td><td><code>MinIndex</code> finds the minimum, and <code>MaxIndex</code> finds the maximum<br><code>x</code> is this value, and <code>i</code> is its position<br>The leftmost position if the value occurs several times<br><code>i</code> is -1 in the neutral value<br><code>leaf(i, x)</code>: the element <code>x</code> at position <code>i</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="db7e174d"><td><code>MinCount&lt;T&gt;</code><br><code>MaxCount&lt;T&gt;</code></td><td><code>MinCount</code> finds the minimum, and <code>MaxCount</code> finds the maximum<br><code>x</code> is this value, and <code>cnt</code> is the number of times it occurs<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d80fd676"><td><code>Max2&lt;T&gt;</code><br><code>Min2&lt;T&gt;</code></td><td><code>Max2</code> finds the two greatest different values, and <code>Min2</code> finds the two smallest<br><code>x1</code> is the greatest or smallest value, and <code>x2</code> is the next one<br><code>c1</code> and <code>c2</code> are the numbers of times that <code>x1</code> and <code>x2</code> occur<br><code>c2</code> is 0 if there is no second value<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3c5d4f76"><td><code>TopK&lt;T, K&gt;</code></td><td>Finds the <code>K</code> greatest elements, and equal elements count one by one<br><code>x</code> lists them, the greatest first<br><code>cnt</code> is their number, which is less than <code>K</code> if there are fewer elements<br>For the <code>K</code> smallest elements, write <code>TopK&lt;T, K, std::greater&lt;T&gt;&gt;</code><br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="bf4229e4"><td><code>TopKDistinctKeys&lt;T, U, K&gt;</code></td><td>Each element is a value with a key. Finds the <code>K</code> greatest values with different keys<br><code>x</code> lists the pairs (value, key), the greatest value first, and <code>cnt</code> is their number<br><code>leaf(x, key)</code>: the value <code>x</code> with the key <code>key</code></td><td class=time>O(<i>K</i><sup>2</sup>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="d195c75c"><th rowspan="6">Subarrays and Runs</th><td><code>MaxSubarray&lt;T&gt;</code><br><code>MinSubarray&lt;T&gt;</code></td><td><code>MaxSubarray</code> finds the greatest sum of elements that stand next to each other<br><code>MinSubarray</code> finds the smallest such sum<br><code>best</code> is this sum. At least one element is always chosen<br><code>pre</code> and <code>suf</code> are the best sums that start at the left end or stop at the right end<br><code>sum</code> is the sum of all elements, and <code>len</code> is their number<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2c3e216b"><td><code>MaxGain&lt;T&gt;</code><br><code>MinGain&lt;T&gt;</code></td><td>Subtracts an element from one that stands to its right<br><code>best</code> is the greatest result for <code>MaxGain</code>, and the smallest one for <code>MinGain</code><br>It is at least 0 for <code>MaxGain</code>, and at most 0 for <code>MinGain</code>, even if no pair gives 0<br>The greatest loss is <code>-best</code> of <code>MinGain</code><br><code>mn</code> is the minimum, and <code>mx</code> is the maximum<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8f15b474"><td><code>RunCount&lt;T&gt;</code></td><td><code>runs</code> is the number of blocks of equal elements that stand next to each other<br><code>first</code> and <code>last</code> are the first and the last element<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="530747de"><td><code>LongestRun</code></td><td>Works on a list of zeros and ones<br><code>best</code> is the length of the longest block of ones<br><code>pre</code> and <code>suf</code> are the lengths of the blocks of ones at the left and at the right end<br><code>ones</code> is the number of ones, and <code>len</code> is the length of the list<br><code>leaf(bit)</code>: a one if <code>bit</code> is true, otherwise a zero</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2e7b8187"><td><code>BracketBalance</code></td><td><code>open</code> is the number of <code>(</code> that no later <code>)</code> closes<br><code>close</code> is the number of <code>)</code> that have no <code>(</code> before them to close<br>The brackets are balanced if both numbers are 0<br><code>leaf(opening)</code>: the bracket <code>(</code> if <code>opening</code> is true, otherwise <code>)</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f52e5b85"><td><code>MajorityVote&lt;T&gt;</code></td><td><code>x</code> is the only element that can fill more than half of the range<br><code>x</code> can be any element if none fills more than half<br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3a187f19"><th rowspan="6">Function Composition</th><td><code>Assign&lt;T&gt;</code></td><td>The elements are functions that replace every value by a fixed one, or keep every value<br><code>eval(f, x)</code>: the fixed value of <code>f</code>, or <code>x</code> if <code>f</code> keeps every value<br><code>assign(x)</code>: the function that turns every value into <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b678584e"><td><code>AffineComposite&lt;T&gt;</code></td><td>The elements are functions <code>a * x + b</code>, written as <code>{a, b}</code><br><code>eval(f, x)</code>: the number <code>f.a * x + f.b</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b85e42bf"><td><code>AddChminChmax&lt;T&gt;</code></td><td>The elements are functions that add a number or keep a value within limits<br><code>eval(f, x)</code>: the value of <code>f</code> at <code>x</code><br><code>add(x)</code>: the function that adds <code>x</code><br><code>chmin(x)</code>: the function that lowers a value greater than <code>x</code> to <code>x</code><br><code>chmax(x)</code>: the function that raises a value less than <code>x</code> to <code>x</code><br><code>assign(x)</code>: the function that turns every value into <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0b841d80"><td><code>BitwiseComposite&lt;T&gt;</code></td><td>The elements are functions that change the bits of a whole number<br><code>eval(f, x)</code>: the value of <code>f</code> at <code>x</code><br><code>andWith(x)</code>: the function that keeps only the bits that are 1 in <code>x</code><br><code>orWith(x)</code>: the function that sets the bits that are 1 in <code>x</code><br><code>xorWith(x)</code>: the function that flips the bits that are 1 in <code>x</code><br><code>assign(x)</code>: the function that turns every value into <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="38e306b2"><td><code>AddFloorDivComposite</code></td><td>The elements add a number to an <code>lng</code>, or divide it by a number and round down<br>Every number before and after a function must stay between -2^61 and 2^61<br><code>eval(f, x)</code>: the value of <code>f</code> at <code>x</code><br><code>add(x)</code>: the function that adds <code>x</code><br><code>floorDiv(d)</code>: the function that divides by <code>d</code> and rounds down. <code>d</code> is from 1 to 2^62</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="96f67092"><td><code>PermutationComposite&lt;K&gt;</code></td><td>The elements are permutations of the numbers 0 to <code>K - 1</code>, written as lists<br>The permutation <code>f</code> moves <code>i</code> to <code>f[i]</code><br><code>eval(f, i)</code>: the number <code>f[i]</code><br><code>inv(f)</code>: the permutation that undoes <code>f</code></td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="ea5cc3d5"><th rowspan="2">Matrices</th><td><code>MatrixProduct&lt;T, K&gt;</code></td><td>Multiplies matrices with <code>K</code> rows and <code>K</code> columns</td><td class=time>O(<i>K</i><sup>3</sup>) per op<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="c87ab343"><td><code>MaxPlusMatrix&lt;T, K&gt;</code><br><code>MinPlusMatrix&lt;T, K&gt;</code></td><td>The elements are tables of weights, where entry <code>[i][j]</code> is the weight from <code>i</code> to <code>j</code><br><code>op(a, b)</code> joins a path in <code>a</code> from <code>i</code> to any <code>k</code> with a path in <code>b</code> from <code>k</code> to <code>j</code><br><code>MaxPlusMatrix</code> keeps the greatest total weight, and <code>MinPlusMatrix</code> the smallest<br>The entry <code>NONE</code> means that no path exists<br>With <code>monoidPow(x, k)</code>, you get the paths with exactly <code>k</code> edges</td><td class=time>O(<i>K</i><sup>3</sup>) per op<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="b8df0aea"><th rowspan="1">Powers</th><td><code>monoidPow&lt;M&gt;(x, k)</code><br><code class="more">M::S</code></td><td>Combines <code>k</code> copies of <code>x</code> with the operation <code>M</code><br>The neutral value if <code>k</code> is 0<br>If <code>k</code> is negative, <code>M</code> must have <code>inv</code>. Otherwise the program stops at an <code>assert</code></td><td class=time>O(log&nbsp;abs(<i>k</i>)) per call in calls of M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="55f60c74"><th rowspan="8">Range Add</th><td><code>RangeAddRangeSum&lt;T&gt;</code></td><td>Adds a number to a range, and finds the sum<br><code>sum</code> is the sum, and <code>len</code> is the number of elements<br><code>leaf(x)</code>: the element <code>x</code><br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c4f0bdda"><td><code>RangeArithmeticAddRangeSum&lt;T&gt;</code></td><td>Adds numbers that grow by equal steps to a range, and finds the sum <code>sum</code><br><code>leaf(i, x)</code>: the element <code>x</code> at position <code>i</code><br><code>progression(l, x, d)</code>: adds <code>x</code> at position <code>l</code>, <code>x + d</code> at <code>l + 1</code>, and so on<br>Apply a <code>progression</code> only to a range that starts at its <code>l</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="de394119"><td><code>RangeAddRangeMin&lt;T&gt;</code></td><td>Adds a number to a range, and finds the minimum<br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d1e115a9"><td><code>RangeAddRangeMax&lt;T&gt;</code></td><td>Adds a number to a range, and finds the maximum<br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4156764c"><td><code>RangeAddRangeMinIndex&lt;T&gt;</code><br><code>RangeAddRangeMaxIndex&lt;T&gt;</code></td><td>Adds a number to a range, and finds the minimum or the maximum with its position<br><code>x</code> is this value, and <code>i</code> is its leftmost position<br><code>leaf(i, x)</code>: the element <code>x</code> at position <code>i</code><br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="004cff61"><td><code>RangeAddRangeMinCount&lt;T&gt;</code><br><code>RangeAddRangeMaxCount&lt;T&gt;</code></td><td>Adds a number to a range, and finds how many times the minimum or the maximum occurs<br><code>x</code> is this value, and <code>cnt</code> is the number of times it occurs<br><code>leaf(x)</code>: the element <code>x</code><br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="dc289db3"><td><code>RangeAddRangeTopKCount&lt;T, K&gt;</code></td><td>Adds a number to a range, and finds the <code>K</code> greatest different values<br><code>x</code> lists the values, the greatest first, and <code>size</code> is their number<br><code>cnt</code> lists how often each of them occurs<br>For the smallest values, write <code>RangeAddRangeTopKCount&lt;T, K, std::greater&lt;T&gt;&gt;</code><br><code>leaf(x)</code>: the element <code>x</code>. Write <code>leaf(x, w)</code> if it counts <code>w</code> times<br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="fdbd43bd"><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;</code></td><td>Adds to a range or keeps it within limits, and finds the minimum <code>mn</code> and the maximum <code>mx</code><br><code>leaf(x)</code>: the element <code>x</code><br><code>add(x)</code>: the change that adds <code>x</code><br><code>chmin(x)</code>: the change that lowers every element greater than <code>x</code> to <code>x</code><br><code>chmax(x)</code>: the change that raises every element less than <code>x</code> to <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ace6df7e"><th rowspan="7">Range Assign and Flip</th><td><code>RangeAssignRangeSum&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and finds the sum of a range<br><code>sum</code> is the sum, and <code>len</code> is the number of elements<br><code>leaf(x)</code>: the element <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="41a846b0"><td><code>RangeAssignRangeProduct&lt;M&gt;</code></td><td>Replaces the elements of a range by one value, and combines a range with <code>M</code><br><code>x</code> is the result, and <code>len</code> is the number of elements<br><code>leaf(x)</code>: the element <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(log&nbsp;<i>len</i>) for mapping in calls of M<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5d734bb2"><td><code>RangeAssignRangeComposite&lt;T&gt;</code></td><td>The elements are functions <code>a * x + b</code>. Replaces those of a range by one function<br><code>a</code> and <code>b</code> describe the function that applies a whole range from left to right<br><code>leaf(a, b)</code>: the function <code>a * x + b</code><br><code>assign(a, b)</code>: the change that replaces every function by <code>a * x + b</code></td><td class=time>O(log&nbsp;<i>len</i>) for mapping<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="23961d0e"><td><code>RangeAssignRangeMaxSubarray&lt;T&gt;</code><br><code>RangeAssignRangeMinSubarray&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and finds the best sum of neighbours<br><code>best</code> is the greatest or smallest sum of elements that stand next to each other<br><code>leaf(x)</code>: the element <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="223c70a5"><td><code>RangeAssignRangeRunCount&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and counts blocks of equal elements<br><code>runs</code> is the number of blocks of equal elements that stand next to each other<br><code>leaf(x)</code>: the element <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9abccc43"><td><code>RangeAssignFlipRangeProduct&lt;M&gt;</code></td><td>Sets or flips the bits of a range, and combines a range with <code>M</code><br><code>x</code> is the result, and <code>y</code> is what the result would be if all bits were flipped<br><code>M</code> must combine bits, such as <code>LongestRun</code> or <code>RunCount&lt;bool&gt;</code><br><code>leaf(bit)</code>: a one if <code>bit</code> is true, otherwise a zero<br><code>assign(bit)</code>: the change that sets every bit to <code>bit</code><br><code>flip()</code>: the change that turns every 0 into 1, and every 1 into 0</td><td class=time>O(log&nbsp;<i>len</i>) for an assigning mapping in calls of M<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="598281ed"><td><code>RangeFlipRangeInversion</code></td><td>Flips the bits of a range, and counts the number of pairs of a 1 and a 0 to its right<br><code>inv</code> is the number of these pairs<br><code>zero</code> and <code>one</code> are the numbers of zeros and ones<br><code>leaf(bit)</code>: a one if <code>bit</code> is true, otherwise a zero<br><code>flip()</code>: the change that turns every 0 into 1, and every 1 into 0</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a23de9e0"><th rowspan="5">Range Affine</th><td><code>RangeAffineRangeSum&lt;T&gt;</code></td><td>Replaces every <code>x</code> of a range by <code>a * x + b</code>, and finds the sum<br><code>sum</code> is the sum, and <code>len</code> is the number of elements<br><code>leaf(x)</code>: the element <code>x</code><br><code>affine(a, b)</code>: the change that replaces every <code>x</code> by <code>a * x + b</code><br><code>affine(1, b)</code> adds <code>b</code>, <code>affine(a, 0)</code> multiplies by <code>a</code>, and <code>affine(0, b)</code> assigns <code>b</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="78260851"><td><code>RangeAffineRangeSumSquares&lt;T&gt;</code></td><td>Replaces every <code>x</code> of a range by <code>a * x + b</code>, and finds the sum of the squares<br><code>sq</code> is the sum of the squares, <code>sum</code> is the sum, and <code>len</code> is the number of elements<br><code>leaf(x)</code>: the element <code>x</code><br><code>affine(a, b)</code>: the change that replaces every <code>x</code> by <code>a * x + b</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="376edc50"><td><code>RangeAffineRangePowerSums&lt;T, K&gt;</code></td><td>Replaces every <code>x</code> of a range by <code>a * x + b</code>, and finds sums of powers<br>Entry <code>[i]</code> of the result is the sum of <code>x^i</code> over all elements <code>x</code>, for <code>i</code> below <code>K</code><br><code>leaf(x)</code>: the element <code>x</code><br><code>affine(a, b)</code>: the change that replaces every <code>x</code> by <code>a * x + b</code></td><td class=time>O(<i>K</i><sup>2</sup>) for mapping<br>O(<i>K</i>) for the rest<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="3fe87bc8"><td><code>RangeAffineRangeSumMinMaxIndex&lt;T&gt;</code></td><td>Replaces every <code>x</code> of a range by <code>a * x + b</code>, and finds the sum and both extremes<br><code>sum</code> is the sum, <code>mx</code> is the maximum, and <code>mn</code> is the minimum<br><code>mxi</code> and <code>mni</code> are the leftmost positions of <code>mx</code> and <code>mn</code><br><code>leaf(i, x)</code>: the element <code>x</code> at position <code>i</code><br><code>affine(a, b)</code>: the change that replaces every <code>x</code> by <code>a * x + b</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e0bc2df3"><td><code>RangeLinearRangeSum&lt;T, K&gt;</code></td><td>Multiplies every element of a range by a matrix, and finds the sum of the elements<br>Each element is a list of <code>K</code> numbers, and the change is a matrix with <code>K</code> rows</td><td class=time>O(<i>K</i><sup>3</sup>) for composition<br>O(<i>K</i><sup>2</sup>) for mapping and id<br>O(<i>K</i>) for the rest<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="30bf4c1d"><th rowspan="3">Range Bitwise and GCD</th><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;</code></td><td>Changes the bits of a range, and combines a range with <code>&amp;</code>, <code>|</code>, and <code>^</code><br><code>band</code>, <code>bor</code>, and <code>bxor</code> are the three results, respectively<br><code>leaf(x)</code>: the element <code>x</code><br><code>andWith(x)</code>: the change that keeps only the bits that are 1 in <code>x</code><br><code>orWith(x)</code>: the change that sets the bits that are 1 in <code>x</code><br><code>xorWith(x)</code>: the change that flips the bits that are 1 in <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3a59fa17"><td><code>RangeAndOrXorRangeSum&lt;T, B&gt;</code></td><td>Changes the bits of a range, and finds the sum<br>The elements must be from 0 to 2^<code>B</code> - 1. A small <code>B</code> saves time and memory<br><code>leaf(x)</code>: the element <code>x</code><br><code>sum(s)</code>: the sum of a range, where <code>s</code> is what the tree returns for it<br><code>andWith(x)</code>: the change that keeps only the bits that are 1 in <code>x</code><br><code>orWith(x)</code>: the change that sets the bits that are 1 in <code>x</code><br><code>xorWith(x)</code>: the change that flips the bits that are 1 in <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(<i>B</i>) per call<br><span class="more">O(<i>B</i>)</span></td></tr>
<tr data-seen="768ca8c4"><td><code>RangeGcdLcmRangeGcdLcm&lt;T&gt;</code></td><td>Changes a range by a gcd or an lcm, and finds the gcd <code>g</code> of a range<br>For the lcm <code>l</code> of a range too, write <code>RangeGcdLcmRangeGcdLcm&lt;T, true&gt;</code><br>The elements must be at least 0, and every lcm must fit the type <code>T</code><br><code>leaf(x)</code>: the element <code>x</code><br><code>gcdWith(x)</code>: the change that replaces every element by its gcd with <code>x</code><br><code>lcmWith(x)</code>: the change that replaces every element by its lcm with <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7fbb03bc"><th rowspan="3">Range Add with History</th><td><code>RangeAddRangeHistoricMax&lt;T&gt;</code><br><code>RangeAddRangeHistoricMin&lt;T&gt;</code></td><td>Adds a number to a range, and finds the maximum or the minimum<br><code>x</code> is this value now, and <code>h</code> is the greatest or smallest value that there ever was<br><code>leaf(x)</code>: the element <code>x</code><br><code>add(x)</code>: the change that adds <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d916c8ab"><td><code>RangeAddAssignRangeMaxHistoricMax&lt;T&gt;</code><br><code>RangeAddAssignRangeMinHistoricMin&lt;T&gt;</code></td><td>Adds a number to a range or replaces its elements, and finds the maximum or the minimum<br><code>x</code> is this value now, and <code>h</code> is the greatest or smallest value that there ever was<br><code>leaf(x)</code>: the element <code>x</code><br><code>add(x)</code>: the change that adds <code>x</code><br><code>assign(x)</code>: the change that replaces every element by <code>x</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fef15d26"><td><code>RangeAddRangeHistoricSum&lt;T&gt;</code></td><td>Adds a number to a range, and finds the sum of all values that were recorded<br><code>sum</code> is the sum now, and <code>h</code> is the sum of the recorded values<br><code>leaf(x)</code>: the element <code>x</code>, with no recorded value yet<br><code>add(x)</code>: the change that adds <code>x</code><br><code>tick()</code>: the change that records the present value of every element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e1edb16a"><th rowspan="10">Adapters</th><td><code>Monoid{unit, f}</code></td><td>Combines the elements <code>x</code> and <code>y</code> to <code>f(x, y)</code>, where <code>f</code> is your function<br><code>unit</code> is the neutral value. It must have the type of the elements, such as <code>lng(0)</code></td><td class=time>O(1) per call beside f<br><span class="more">O(1)</span></td></tr>
<tr data-seen="03869f08"><td><code>TableMonoid{table, unit}</code></td><td>Combines the whole numbers <code>a</code> and <code>b</code> to <code>table[a][b]</code><br><code>unit</code> is the neutral value</td><td class=time>O(1) per call<br><span class="more">O(<i>m</i><sup>2</sup>)</span></td></tr>
<tr data-seen="86f09dd7"><td><code>ActedMonoid{m, noop, act, compose}</code></td><td>The operation <code>m</code>, together with your own changes for ranges<br><code>noop</code> is the change that does nothing<br><code>act(f, x)</code> returns the element <code>x</code> after the change <code>f</code><br><code>compose(f, g)</code> returns one change that does <code>g</code> first and then <code>f</code></td><td class=time>O(1) per call beside act and compose<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6780cd0b"><td><code>OptionalMonoid&lt;M&gt;</code></td><td>The operation <code>M</code>, with an empty <code>optional</code> as the neutral value<br><span class="more">Use it when <code>M</code> has no neutral value of its own</span></td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2dfef59"><td><code>PairMonoid&lt;A, B&gt;</code></td><td>Combines pairs: the first values with <code>A</code>, and the second values with <code>B</code></td><td class=time>O(1) per call beside A and B<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1ad6900a"><td><code>ArrayMonoid&lt;M, K&gt;</code></td><td>Combines arrays of <code>K</code> elements: at each position with <code>M</code></td><td class=time>O(<i>K</i>) per call in calls of M<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="3acfb428"><td><code>PrefixFold&lt;M, N&gt;</code></td><td>Combines each prefix of a range with <code>M</code>, and then combines all these results with <code>N</code><br><code>best</code> is the final result, and <code>total</code> is the whole range combined with <code>M</code><br>The empty prefix counts too, and its result is the neutral value of <code>M</code><br><code>leaf(x)</code>: the element <code>x</code></td><td class=time>O(1) per call in calls of M and N<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4e75ad4f"><td><code>Opposite&lt;M&gt;</code></td><td>The operation <code>M</code> with its two sides swapped, so <code>op(x, y)</code> is <code>op(y, x)</code> of <code>M</code></td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="776272ea"><td><code>Reversible&lt;M&gt;</code></td><td>Combines a range with <code>M</code> in both directions, for a tree that can reverse ranges<br><code>x</code> is the result from left to right, and <code>y</code> is the result from right to left<br><code>leaf(x)</code>: the element <code>x</code><br><code>reverse(s)</code>: the result <code>s</code> for the reversed range</td><td class=time>O(1) per call in calls of M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="899bfa74"><td><code>MonoidAction&lt;M&gt;</code></td><td>Turns the elements of <code>M</code> into changes, for a <code>DualSegmentTree</code><br>If an element gets the change <code>g</code> and then <code>f</code>, both together are <code>op(g, f)</code> of <code>M</code><br><code>mapping(f, x)</code>: the value <code>x</code> after the change <code>f</code>. It exists only if <code>M</code> has <code>eval</code></td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`000-monoids.hpp`](<../000-monoids.hpp>).
3. "In `monoid_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste every piece only once, even if two functions need it.

```cpp
namespace monoid_detail {
    // Paste the pieces here, such as `highest`.
} // namespace monoid_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="7">Basic Operations</th><td><code>Sum</code></td><td><ol><li><code>Sum</code> <span class="more">10–16</span></li></ol></td></tr>
<tr><td><code>Mul</code></td><td><ol><li><code>Mul</code> <span class="more">20–25</span></li></ol></td></tr>
<tr><td><code>Gcd</code></td><td><ol><li><code>Gcd</code> <span class="more">29–34</span></li></ol></td></tr>
<tr><td><code>Lcm</code></td><td><ol><li><code>Lcm</code> <span class="more">38–43</span></li></ol></td></tr>
<tr><td><code>And</code></td><td><ol><li><code>And</code> <span class="more">47–52</span></li></ol></td></tr>
<tr><td><code>Or</code></td><td><ol><li><code>Or</code> <span class="more">56–61</span></li></ol></td></tr>
<tr><td><code>Xor</code></td><td><ol><li><code>Xor</code> <span class="more">65–71</span></li></ol></td></tr>
<tr><th rowspan="11">Minimum and Maximum</th><td><code>Min</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span></li><li><code>Min</code> <span class="more">92–97</span></li></ol></td></tr>
<tr><td><code>Max</code></td><td><ol><li>In <code>monoid_detail</code>: <code>lowest</code> <span class="more">81–84</span></li><li><code>Max</code> <span class="more">101–106</span></li></ol></td></tr>
<tr><td><code>MinMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span>, <code>lowest</code> <span class="more">81–84</span></li><li><code>MinMax</code> <span class="more">110–116</span></li></ol></td></tr>
<tr><td><code>MinIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">120–127</span></li></ol></td></tr>
<tr><td><code>MaxIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">120–127</span></li><li><code>MaxIndex</code> <span class="more">128</span></li></ol></td></tr>
<tr><td><code>MinCount</code></td><td><ol><li><code>MinCount</code> <span class="more">132–142</span></li></ol></td></tr>
<tr><td><code>MaxCount</code></td><td><ol><li><code>MinCount</code> <span class="more">132–142</span></li><li><code>MaxCount</code> <span class="more">143</span></li></ol></td></tr>
<tr><td><code>Max2</code></td><td><ol><li><code>Max2</code> <span class="more">147–161</span></li></ol></td></tr>
<tr><td><code>Min2</code></td><td><ol><li><code>Max2</code> <span class="more">147–161</span></li><li><code>Min2</code> <span class="more">162</span></li></ol></td></tr>
<tr><td><code>TopK</code></td><td><ol><li><code>TopK</code> <span class="more">166–179</span></li></ol></td></tr>
<tr><td><code>TopKDistinctKeys</code></td><td><ol><li><code>TopKDistinctKeys</code> <span class="more">183–198</span></li></ol></td></tr>
<tr><th rowspan="8">Subarrays and Runs</th><td><code>MaxSubarray</code></td><td><ol><li><code>MaxSubarray</code> <span class="more">205–216</span></li></ol></td></tr>
<tr><td><code>MinSubarray</code></td><td><ol><li><code>MaxSubarray</code> <span class="more">205–216</span></li><li><code>MinSubarray</code> <span class="more">217</span></li></ol></td></tr>
<tr><td><code>MaxGain</code></td><td><ol><li><code>MaxGain</code> <span class="more">221–232</span></li></ol></td></tr>
<tr><td><code>MinGain</code></td><td><ol><li><code>MaxGain</code> <span class="more">221–232</span></li><li><code>MinGain</code> <span class="more">233</span></li></ol></td></tr>
<tr><td><code>RunCount</code></td><td><ol><li><code>RunCount</code> <span class="more">236–246</span></li></ol></td></tr>
<tr><td><code>LongestRun</code></td><td><ol><li><code>LongestRun</code> <span class="more">249–257</span></li></ol></td></tr>
<tr><td><code>BracketBalance</code></td><td><ol><li><code>BracketBalance</code> <span class="more">260–268</span></li></ol></td></tr>
<tr><td><code>MajorityVote</code></td><td><ol><li><code>MajorityVote</code> <span class="more">272–280</span></li></ol></td></tr>
<tr><th rowspan="6">Function Composition</th><td><code>Assign</code></td><td><ol><li><code>Assign</code> <span class="more">287–295</span></li></ol></td></tr>
<tr><td><code>AffineComposite</code></td><td><ol><li><code>AffineComposite</code> <span class="more">299–306</span></li></ol></td></tr>
<tr><td><code>AddChminChmax</code></td><td><ol><li><code>AddChminChmax</code> <span class="more">310–324</span></li></ol></td></tr>
<tr><td><code>BitwiseComposite</code></td><td><ol><li><code>BitwiseComposite</code> <span class="more">328–339</span></li></ol></td></tr>
<tr><td><code>AddFloorDivComposite</code></td><td><ol><li><code>AddFloorDivComposite</code> <span class="more">343–356</span></li></ol></td></tr>
<tr><td><code>PermutationComposite</code></td><td><ol><li><code>PermutationComposite</code> <span class="more">360–374</span></li></ol></td></tr>
<tr><th rowspan="3">Matrices</th><td><code>MatrixProduct</code></td><td><ol><li><code>MatrixProduct</code> <span class="more">381–394</span></li></ol></td></tr>
<tr><td><code>MaxPlusMatrix</code></td><td><ol><li><code>MaxPlusMatrix</code> <span class="more">398–417</span></li></ol></td></tr>
<tr><td><code>MinPlusMatrix</code></td><td><ol><li><code>MaxPlusMatrix</code> <span class="more">398–417</span></li><li><code>MinPlusMatrix</code> <span class="more">418</span></li></ol></td></tr>
<tr><th rowspan="1">Powers</th><td><code>monoidPow</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">423–432</span></li><li><code>monoidPow</code> <span class="more">438</span></li></ol></td></tr>
<tr><th rowspan="10">Range Add</th><td><code>RangeAddRangeSum</code></td><td><ol><li>In <code>monoid_detail</code>: <code>SumLen</code> <span class="more">441–447</span></li><li><code>RangeAddRangeSum</code> <span class="more">455–463</span></li></ol></td></tr>
<tr><td><code>RangeArithmeticAddRangeSum</code></td><td><ol><li><code>RangeArithmeticAddRangeSum</code> <span class="more">467–480</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMin</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span></li><li><code>Min</code> <span class="more">92–97</span></li><li><code>RangeAddRangeMin</code> <span class="more">484–492</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>lowest</code> <span class="more">81–84</span></li><li><code>Max</code> <span class="more">101–106</span></li><li><code>RangeAddRangeMax</code> <span class="more">496–504</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMinIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">120–127</span></li><li><code>RangeAddRangeMinIndex</code> <span class="more">508–516</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMaxIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">120–127</span>, <code>RangeAddRangeMinIndex</code> <span class="more">508–516</span></li><li><code>RangeAddRangeMaxIndex</code> <span class="more">517</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMinCount</code></td><td><ol><li><code>MinCount</code> <span class="more">132–142</span></li><li><code>RangeAddRangeMinCount</code> <span class="more">521–529</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMaxCount</code></td><td><ol><li><code>MinCount</code> <span class="more">132–142</span>, <code>RangeAddRangeMinCount</code> <span class="more">521–529</span></li><li><code>RangeAddRangeMaxCount</code> <span class="more">530</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeTopKCount</code></td><td><ol><li><code>RangeAddRangeTopKCount</code> <span class="more">534–556</span></li></ol></td></tr>
<tr><td><code>RangeAddChminChmaxRangeMinMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">75–78</span>, <code>lowest</code> <span class="more">81–84</span></li><li><code>MinMax</code> <span class="more">110–116</span>, <code>AddChminChmax</code> <span class="more">310–324</span></li><li><code>RangeAddChminChmaxRangeMinMax</code> <span class="more">560–572</span></li></ol></td></tr>
<tr><th rowspan="8">Range Assign and Flip</th><td><code>RangeAssignRangeSum</code></td><td><ol><li>In <code>monoid_detail</code>: <code>SumLen</code> <span class="more">441–447</span></li><li><code>RangeAssignRangeSum</code> <span class="more">579–587</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeProduct</code></td><td><ol><li><code>Assign</code> <span class="more">287–295</span></li><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">423–432</span></li><li><code>monoidPow</code> <span class="more">438</span></li><li><code>RangeAssignRangeProduct</code> <span class="more">590–602</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeComposite</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">423–432</span></li><li><code>monoidPow</code> <span class="more">438</span></li><li><code>RangeAssignRangeComposite</code> <span class="more">606–619</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeMaxSubarray</code></td><td><ol><li><code>MaxSubarray</code> <span class="more">205–216</span></li><li><code>RangeAssignRangeMaxSubarray</code> <span class="more">623–634</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeMinSubarray</code></td><td><ol><li><code>MaxSubarray</code> <span class="more">205–216</span>, <code>RangeAssignRangeMaxSubarray</code> <span class="more">623–634</span></li><li><code>RangeAssignRangeMinSubarray</code> <span class="more">635</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeRunCount</code></td><td><ol><li><code>RunCount</code> <span class="more">236–246</span></li><li><code>RangeAssignRangeRunCount</code> <span class="more">638–646</span></li></ol></td></tr>
<tr><td><code>RangeAssignFlipRangeProduct</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">423–432</span></li><li><code>monoidPow</code> <span class="more">438</span></li><li><code>RangeAssignFlipRangeProduct</code> <span class="more">650–668</span></li></ol></td></tr>
<tr><td><code>RangeFlipRangeInversion</code></td><td><ol><li><code>RangeFlipRangeInversion</code> <span class="more">671–683</span></li></ol></td></tr>
<tr><th rowspan="5">Range Affine</th><td><code>RangeAffineRangeSum</code></td><td><ol><li><code>AffineComposite</code> <span class="more">299–306</span></li><li>In <code>monoid_detail</code>: <code>SumLen</code> <span class="more">441–447</span></li><li><code>RangeAffineRangeSum</code> <span class="more">690–698</span></li></ol></td></tr>
<tr><td><code>RangeAffineRangeSumSquares</code></td><td><ol><li><code>AffineComposite</code> <span class="more">299–306</span></li><li><code>RangeAffineRangeSumSquares</code> <span class="more">702–715</span></li></ol></td></tr>
<tr><td><code>RangeAffineRangePowerSums</code></td><td><ol><li><code>AffineComposite</code> <span class="more">299–306</span></li><li><code>RangeAffineRangePowerSums</code> <span class="more">719–746</span></li></ol></td></tr>
<tr><td><code>RangeAffineRangeSumMinMaxIndex</code></td><td><ol><li><code>AffineComposite</code> <span class="more">299–306</span></li><li><code>RangeAffineRangeSumMinMaxIndex</code> <span class="more">750–775</span></li></ol></td></tr>
<tr><td><code>RangeLinearRangeSum</code></td><td><ol><li><code>MatrixProduct</code> <span class="more">381–394</span></li><li><code>RangeLinearRangeSum</code> <span class="more">779–795</span></li></ol></td></tr>
<tr><th rowspan="3">Range Bitwise and GCD</th><td><code>RangeAndOrXorRangeAndOrXor</code></td><td><ol><li><code>BitwiseComposite</code> <span class="more">328–339</span></li><li><code>RangeAndOrXorRangeAndOrXor</code> <span class="more">802–824</span></li></ol></td></tr>
<tr><td><code>RangeAndOrXorRangeSum</code></td><td><ol><li><code>BitwiseComposite</code> <span class="more">328–339</span></li><li><code>RangeAndOrXorRangeSum</code> <span class="more">828–858</span></li></ol></td></tr>
<tr><td><code>RangeGcdLcmRangeGcdLcm</code></td><td><ol><li><code>RangeGcdLcmRangeGcdLcm</code> <span class="more">862–882</span></li></ol></td></tr>
<tr><th rowspan="5">Range Add with History</th><td><code>RangeAddRangeHistoricMax</code></td><td><ol><li><code>RangeAddRangeHistoricMax</code> <span class="more">889–903</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeHistoricMin</code></td><td><ol><li><code>RangeAddRangeHistoricMax</code> <span class="more">889–903</span></li><li><code>RangeAddRangeHistoricMin</code> <span class="more">904</span></li></ol></td></tr>
<tr><td><code>RangeAddAssignRangeMaxHistoricMax</code></td><td><ol><li><code>RangeAddRangeHistoricMax</code> <span class="more">889–903</span></li><li><code>RangeAddAssignRangeMaxHistoricMax</code> <span class="more">908–922</span></li></ol></td></tr>
<tr><td><code>RangeAddAssignRangeMinHistoricMin</code></td><td><ol><li><code>RangeAddRangeHistoricMax</code> <span class="more">889–903</span>, <code>RangeAddAssignRangeMaxHistoricMax</code> <span class="more">908–922</span></li><li><code>RangeAddAssignRangeMinHistoricMin</code> <span class="more">923</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeHistoricSum</code></td><td><ol><li><code>RangeAddRangeHistoricSum</code> <span class="more">927–941</span></li></ol></td></tr>
<tr><th rowspan="10">Adapters</th><td><code>Monoid</code></td><td><ol><li><code>Monoid</code> <span class="more">948–955</span></li></ol></td></tr>
<tr><td><code>TableMonoid</code></td><td><ol><li><code>TableMonoid</code> <span class="more">959–965</span></li></ol></td></tr>
<tr><td><code>ActedMonoid</code></td><td><ol><li><code>ActedMonoid</code> <span class="more">969–979</span></li></ol></td></tr>
<tr><td><code>OptionalMonoid</code></td><td><ol><li><code>OptionalMonoid</code> <span class="more">983–989</span></li></ol></td></tr>
<tr><td><code>PairMonoid</code></td><td><ol><li><code>PairMonoid</code> <span class="more">992–999</span></li></ol></td></tr>
<tr><td><code>ArrayMonoid</code></td><td><ol><li><code>ArrayMonoid</code> <span class="more">1003–1012</span></li></ol></td></tr>
<tr><td><code>PrefixFold</code></td><td><ol><li><code>PrefixFold</code> <span class="more">1016–1025</span></li></ol></td></tr>
<tr><td><code>Opposite</code></td><td><ol><li><code>Opposite</code> <span class="more">1029–1033</span></li></ol></td></tr>
<tr><td><code>Reversible</code></td><td><ol><li><code>Reversible</code> <span class="more">1036–1046</span></li></ol></td></tr>
<tr><td><code>MonoidAction</code></td><td><ol><li><code>MonoidAction</code> <span class="more">1050–1057</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS05. The header replaces the unchanged extractions `MonAlg`/`MonBin`/`MonGcd`/`MonSar`/`MonSet` (`OLD/algorithms.cpp:937–1316`) with presets, adapters and acted presets for the monoid rule of `03-cpp.md` (API Contracts).

- The groups and their order, from single values to actions with the adapters last, are a user decision (2026-12-23, 2026-12-24). The header's labels name them, and the inventory row and the parts below keep the same order. An acted preset is named `Range<changes>Range<results>` (`02-structure.md`, Operation Names). A new preset joins its group.
- `leaf` builders exist where a leaf needs derived fields (lengths, indices, counts); function composites take their builders or `{a, b}` directly.
- Every value bound is part of the domain.

### Monoid Contract

- `op` is associative and `e()` a two-sided identity.
- An acted monoid satisfies `mapping(id(), x) == x`, `mapping(composition(f, g), x) == mapping(f, mapping(g, x))`, `mapping(f, op(x, y)) == op(mapping(f, x), mapping(f, y))` and `mapping(f, e()) == e()`; the last is a length or sentinel guard, which lets row 13's dynamic trees treat untouched ranges as identities.
- Dual consumers use only `F`, `composition` and `id`; `SparseTable` and a semigroup `DisjointSparseTable` use only `S` and `op`.
- Members are `static` (every preset, so `Type<T>::op` works) or `const` members reading runtime state (a modulus, a key array, a comparator flag).
- `M` must be move-constructible (a deleted move constructor is not supported), default-constructible only when `mon` is omitted, and add no size when empty (asserted for `LazySegmentTree`, `SegmentTree` and `DualSegmentTree<MonoidAction<...>>`).
- Consumers: rows 03, 04, 06, 09 (`RollbackDSUAggregate`), 11, 12, 13, 14, 15, 17, 18, 19, 28, 29 (groups), 30, 34 (`SqrtTree`) and 65 (`ComponentSumDSU`, `DualDSU`); Graphs `007-lca.hpp` (`LCAFold`), `011-functionalgraph.hpp` (`FunctionalGraphFold`, `cycleAggregate`, `cycleAggregates`) and `016-centroiddecomposition.hpp` (`ContourFold`, `ContourApply`).

### Group Contract

- A group is a monoid with `inv(a)`, a two-sided inverse: `op(a, inv(a)) == op(inv(a), a) == e()`; `op` need not commute.
- The group presets are `Sum<T>` (`inv` is `T(-a)`: signed values other than the lowest, while unsigned and modular `T` wrap) and `Xor<T>` (`inv(a) = a`).
- A multiplicative group has no preset, because zero has no inverse; a caller's struct over units supplies one.
- Consumers: row 29 (`WeightedDSU`, `RollbackWeightedDSU`), which also needs `==` on `S`, and row 65 (`DualDSU`).
- `PermutationComposite<K>` is the noncommutative group preset.

### Domains

- `T` may be narrower than `int`: every result is converted back to `T`, while a product or a sum of products is computed on `int` and must fit it.
- Actions are composed before they meet a value, so every composition must fit `T` beside the values: the sum of adds a node can collect, the product and the offset of affine maps. `AddChminChmax` keeps its sum in `common_type_t<T, lng>`, so on `int` it is bounded by `lng` alone.

### Actions

- Every preset but `RangeLinearRangeSum` has action builders; `F` is listed by meaning.
- The sum family shares `monoid_detail::SumLen<T>` (`{sum, len}`).
- A preset marked "on `X`" reuses plain preset `X`'s `S`, `op`, `e` and `leaf`, and composition reuses `AffineComposite`, `AddChminChmax`, `BitwiseComposite` or `MatrixProduct` where `F` is theirs.

### Violated Preconditions

Under `NDEBUG`:

- `AddFloorDivComposite::floorDiv(d)` moves a `d` outside `[1, LIM]` to its nearer end (Internals).
- `monoidPow(x, k)` with `k < 0` and an operation without `inv` returns `x^abs(k)`.
- Every other function is a formula on its arguments, without a loop or an index that depends on a precondition.

### Sum, Mul, Gcd, Lcm, And, Or, Xor

- **Input:**
  - `Sum<T>`, `Mul<T>`: ring or modular `T`; `Sum::inv` is negation.
  - `Gcd<T>`, `Lcm<T>`: values `>= 0` (gcd) and `>= 1` with every lcm fitting `T` (lcm); `gcd(0, x) = abs(x)` breaks the identity on negative values.
  - `And<T>`, `Or<T>`, `Xor<T>`: integral `T`; `Xor::inv` is the identity map.
- **Fields:**
  - `Sum<T>`, `Mul<T>`: `S` is `T`, the identity is `T(0)`, `T(1)`.
  - `Gcd<T>`, `Lcm<T>`: `S` is `T`, the identity is `0`, `1`.
  - `And<T>`, `Or<T>`, `Xor<T>`: `S` is `T`, the identity is all ones, `0`, `0`.

### Min, Max, MinMax, MinIndex, MaxIndex, MinCount, MaxCount, Max2, Min2, TopK, TopKDistinctKeys

- **Input:**
  - `Min<T>`, `Max<T>`: `T` with numeric limits; infinite values allowed.
  - `MinMax<T>`: as `Min`/`Max`.
- **Result:**
  - `MinIndex<T, Less>`, `MaxIndex<T>`: leftmost extreme under `Less`; `leaf(i, x)`.
  - `MinCount<T, Less>`, `MaxCount<T>`: extreme and its multiplicity.
  - `Max2<T, Less>`, `Min2<T>`: two largest distinct values under `Less`, for `Min2` the two smallest, with multiplicities (count 0 marks absence).
  - `TopK<T, K, Less>`: the `K` largest values under `Less` in descending order, duplicates kept, the first `cnt` present; `std::greater<T>` gives the `K` smallest, `T = pair<value, index>` the positions; `leaf(x)`; `O(K)` per `op` (user decision of the 2026-12-11 restructure discussion).
  - `TopKDistinctKeys<T, U, K, Less>`: the best value of each of the `K` best keys, as pairs in descending order of value; equal values stand left to right, so `op` commutes only up to ties; `leaf(x, key)`; `O(K^2)` per `op`.
- **Fields:**
  - `Min<T>`, `Max<T>`: `S` is `T`, the identity is numeric max, lowest; `inf`, `-inf` where `T` has infinities.
  - `MinMax<T>`: `S` is `{mn, mx}`, the identity is `mn > mx`.
  - `MinIndex<T, Less>`, `MaxIndex<T>`: `S` is `{x, i}`, the identity is `i = -1`.
  - `MinCount<T, Less>`, `MaxCount<T>`: `S` is `{x, cnt}`, the identity is `cnt = 0`.
  - `Max2<T, Less>`, `Min2<T>`: `S` is `{x1, c1, x2, c2}`, the identity is counts `0`.
  - `TopK<T, K, Less>`: `S` is `{x[K], cnt}`, the identity is `cnt = 0`.
  - `TopKDistinctKeys<T, U, K, Less>`: `S` is `{(x, key)[K], cnt}`, the identity is `cnt = 0`.
- **Why It Works:**
  - `Max2` keeps the top two distinct values of the multiset union.
  - `TopK` merges two sorted lists stably; `TopKDistinctKeys` drops a pair whose key is already there, whose value is then no smaller. Truncation loses nothing: an element outside the best `K` of a part is outside those of the whole.

### MaxSubarray, MinSubarray, MaxGain, MinGain, RunCount, LongestRun, BracketBalance, MajorityVote

- **Input:**
  - `MaxGain<T, Less>`, `MinGain<T>`: differences fit `T`.
  - `LongestRun`: 0/1 sequences.
- **Result:**
  - `MaxSubarray<T, Less>`, `MinSubarray<T>`: best nonempty subarray, prefix and suffix under `Less`, for `MinSubarray` the smallest sums.
  - `MaxGain<T, Less>`, `MinGain<T>`: `best` is the best `a[j] - a[i]` over `i <= j` under `Less`, for `MinGain` the smallest (0 for one element). `-best` of `MinGain` is the greatest drop.
  - `RunCount<T>`: maximal blocks of equal values, with the end values (blocks of ones in a 0/1 sequence are `(runs + first + last) / 2`).
  - `LongestRun`: ones and the longest prefix, suffix and overall runs of ones.
  - `BracketBalance`: unmatched `(` and `)`; balanced iff both are 0, and `len - open - close` characters match.
  - `MajorityVote<T>`: Boyer–Moore candidate. `op` is not associative: every bracketing returns the strict majority of the range when one exists and an arbitrary value otherwise, so the caller verifies the candidate's count (for example with per-value position lists). The only preset outside the associativity contract, adopted by user decision.
- **Fields:**
  - `MaxSubarray<T, Less>`, `MinSubarray<T>`: `S` is `{sum, pre, suf, best, len}`, the identity is `len = 0`.
  - `MaxGain<T, Less>`, `MinGain<T>`: `S` is `{mn, mx, best}`, the identity is `mn > mx`.
  - `RunCount<T>`: `S` is `{first, last, runs}`, the identity is `runs = 0`.
  - `LongestRun`: `S` is `{len, ones, pre, suf, best}`, the identity is all `0`.
  - `BracketBalance`: `S` is `{open, close}`, the identity is `{0, 0}`.
  - `MajorityVote<T>`: `S` is `{x, cnt}`, the identity is `cnt = 0`.
- **Why It Works:**
  - `RunCount` subtracts one block when the boundary values match; `BracketBalance` matches `min(a.open, b.close)` pairs across the boundary; `MaxGain` adds the cross term `b.mx - a.mn`, and `MinGain` adds `b.mn - a.mx`.
  - `MajorityVote`: let `s_y = cnt` if the candidate is `y` and `-cnt` otherwise. Every merge keeps `s_y >= count_y - (len - count_y)` for every value `y` (by cases on equal candidates and on the larger count), so a strict majority `y` ends with `s_y >= 1`, which forces it to be the candidate whatever the bracketing.

### Assign, AffineComposite, AddChminChmax, BitwiseComposite, AddFloorDivComposite, PermutationComposite

- **Input:**
  - `AddChminChmax<T>`: composite of add, chmin, chmax and assign (`add`, `chmin`, `chmax`, `assign`, `eval`);
    - Values and shifted bounds stay strictly inside (lowest, max), the sentinels, and every sum of consecutive adds fits `W = common_type_t<T, lng>`, alone and plus each of them, which on `lng` always holds while values and sums stay below `2^62` in absolute value (user decision 2026-12-23: a check for the overflow beyond took 2,950 million cycles in place of 2,020, `perf stat` user cycles on GCC 16.2.1 `-O2`, 7 trees of 20,000 elements with 200,000 random range updates and queries each).
    - `add` takes a `W`, so `add(-3)` subtracts on `uint`; on `ulng` it wraps.
  - `AddFloorDivComposite`: composite of additions and floor divisions (`add`, `floorDiv` with a divisor in `[1, 2^62]`, `eval`) on `lng`. The start value, the value every composite gives at 0 and every intermediate value stay strictly inside `(-2^61, 2^61)`; `op` works in 128 bits, and a divisor past `LIM = 2^62` is replaced by `LIM`.
  - `PermutationComposite<K>`: the values are a permutation of `[0, K)`.
- **Result:**
  - `Assign<T>`: the last assignment wins; every value of `T` can be assigned; `eval(f, x)`, `assign(x)`; needs `T()`.
  - `AffineComposite<T>`: `op(f, g)` applies `f` first (Library Checker order); `eval(f, x)`; defaulted `operator==` when `T` has one, so row 18 skips copies under the identity action of the affine presets (user decision 2026-10-27, DS23).
  - `BitwiseComposite<T = ulng>`: composite of and, or, xor and assign (`andWith`, `orWith`, `xorWith`, `assign`, `eval`).
  - `PermutationComposite<K>`: `op(f, g)` applies `f` first; `inv`, `eval(f, i)`.
- **Fields:**
  - `Assign<T>`: `S` is `{assign, x}`, the identity is `assign = false`.
  - `AffineComposite<T>`: `S` is `{a, b}` (`x -> a x + b`), the identity is `{1, 0}`.
  - `AddChminChmax<T>`: `S` is `{a, lo, hi}` (`x -> max(min(x + a, hi), lo)`), the identity is `{0, lowest, max}`.
  - `BitwiseComposite<T = ulng>`: `S` is `{a, b}` (`x -> (x & a) ^ b`), the identity is `{~0, 0}`.
  - `AddFloorDivComposite`: `S` is `{a, b, c}` (`x -> floor((x + a) / b) + c`, `0 <= a < b`), the identity is `{0, 1, 0}`.
  - `PermutationComposite<K>`: `S` is `array<int, K>`, the identity is `i -> i`.
- **Why It Works:**
  - `AddChminChmax`: `f` then `g` maps `x` to `max(min(x + f.a + g.a, min(f.hi + g.a, g.hi)), max(min(f.lo + g.a, g.hi), g.lo))` by distributing `min` over `max`; sentinels stay sentinels. The map is nondecreasing, so it commutes with `min` and `max` (`RangeAddChminChmaxRangeMinMax`).
  - Bitwise: `x -> (x & a) ^ b` composes to `{f.a & g.a, (f.b & g.a) ^ g.b}`; the and/or folds follow the per-bit case split (`a` bit 0 forces `b`, `a` bit 1 keeps or complements) and xor uses the parity of `len`; per-bit counts become `len`, `0` or `len - cnt`.
  - `AddFloorDivComposite`: with `y = c1 + a2 = q * b2 + r`, `floor((floor((x + a1) / b1) + y) / b2) = floor((x + a1 + b1 * r) / (b1 * b2)) + q`, and `0 <= a1 + b1 * r < b1 * b2`. The value at 0 is `c`, so the domain bounds `c`, and `y` fits.
    - For `b > LIM` the map takes at most the values `c - 1`, `c`, `c + 1`, stepping at `x = -a` and `x = b - a`; replacing `b` by `LIM` keeps the step that lies within `LIM / 2` of 0, if any, and leaves the others outside the domain.

### MatrixProduct, MaxPlusMatrix, MinPlusMatrix

- **Input:**
  - `MatrixProduct<T, K>`: ring `T`; `op(a, b) = a * b` in `O(K^3)`.
  - `MaxPlusMatrix<T, K, Less>`, `MinPlusMatrix<T, K>`: `(max, +)` and `(min, +)` product for segment-tree DP; `NONE`, numeric lowest and max respectively, means no entry; finite sums fit `T` and never reach `NONE`.
- **Fields:**
  - `MatrixProduct<T, K>`: `S` is `array<array<T, K>, K>`, the identity is identity matrix.
  - `MaxPlusMatrix<T, K, Less>`, `MinPlusMatrix<T, K>`: `S` is `array<array<T, K>, K>`, the identity is `0` diagonal, `NONE` elsewhere.

### monoidPow

- **Input:** A group (a monoid with `inv`) takes any `k`, `LLONG_MIN` included: the inverse is raised to `abs(k)`. The type `M` comes from the argument `m` or is written out, `monoidPow<Mul<mint>>(x, k)`.
- **Result:** `monoidPow(x, k, m = {})` is `x` combined `k` times under `m.op`, `e()` for `k = 0`, in at most `2 * bit_width(abs(k))` calls of `op`; no intermediate holds more than `abs(k)` factors, so a value that fits for `abs(k)` never overflows on the way.
- **No Answer:** Without `inv`, `k < 0` is asserted against, and with `NDEBUG` returns the power `abs(k)`.
- **Uses:** It is a free function by user decision 2026-12-22 (`03-cpp.md`, API Contracts), defined in `monoid_detail`.

### RangeAddRangeSum, RangeArithmeticAddRangeSum, RangeAddRangeMin, RangeAddRangeMax, RangeAddRangeMinIndex, RangeAddRangeMaxIndex, RangeAddRangeMinCount, RangeAddRangeMaxCount, RangeAddRangeTopKCount, RangeAddChminChmaxRangeMinMax

- **Input:**
  - `RangeAddRangeSum<T>`: commutative ring `T`; `len` is a `T` so the dynamic tree can hold 2^62 points; a leaf may carry a weight as `len` (weighted range add).
  - `RangeArithmeticAddRangeSum<T>`: `leaf(i, x)`.
  - `RangeAddRangeMin<T>`, `RangeAddRangeMax<T>`: values stay strictly inside the identity sentinel.
- **Result:**
  - `RangeAddRangeMinIndex<T, Less>`, `RangeAddRangeMaxIndex<T>`: leftmost extreme.
  - `RangeAddRangeMinCount<T, Less>`, `RangeAddRangeMaxCount<T>`: extreme and multiplicity (rectangle-union sweeps, count of zeros).
  - `RangeAddRangeTopKCount<T, K, Less>`: the `K` largest distinct values under `Less` with their total weights, descending, the first `size` present; `leaf(x, w = 1)`; `O(K)` per call; `K = 1` is `RangeAddRangeMaxCount`; `std::greater<T>` gives the `K` smallest.
  - `RangeAddChminChmaxRangeMinMax<T>`: the clamp map is monotone, so it maps min to min and max to max exactly (range sum under chmin needs beats, row 14).
- **Fields:**
  - `RangeAddRangeSum<T>`: `S` is `SumLen`, `F` is add (`add`).
  - `RangeArithmeticAddRangeSum<T>`: `S` is `{sum, len, idx}`, `F` is `{b, d}` adds `b + d i` (`progression(l, a, d)` adds `a + d (i - l)`).
  - `RangeAddRangeMin<T>`, `RangeAddRangeMax<T>`: `S` is on `Min`, `Max`, `F` is add (`add`).
  - `RangeAddRangeMinIndex<T, Less>`, `RangeAddRangeMaxIndex<T>`: `S` is on `MinIndex`, `MaxIndex`, `F` is add (`add`).
  - `RangeAddRangeMinCount<T, Less>`, `RangeAddRangeMaxCount<T>`: `S` is on `MinCount`, `MaxCount`, `F` is add (`add`).
  - `RangeAddRangeTopKCount<T, K, Less>`: `S` is `{x[K], cnt[K], size}`, `F` is add (`add`).
  - `RangeAddChminChmaxRangeMinMax<T>`: `S` is on `MinMax`, `F` is `AddChminChmax` (`add`, `chmin`, `chmax`, `assign`).
- **Why It Works:**
  - The clamp map is that of `AddChminChmax` above.

### RangeAssignRangeSum, RangeAssignRangeProduct, RangeAssignRangeComposite, RangeAssignRangeMaxSubarray, RangeAssignRangeMinSubarray, RangeAssignRangeRunCount, RangeAssignFlipRangeProduct, RangeFlipRangeInversion

- **Input:**
  - `RangeFlipRangeInversion`, `RangeAssignFlipRangeProduct<M>`: 0/1 sequences.
- **Result:**
  - `RangeAssignRangeSum<T>`: newer assignment wins.
  - `RangeAssignRangeProduct<M>`: range assignment under any monoid `M`, stored as `m`; `mapping` calls `monoidPow`, so a range assignment costs `O(log(n)^2)` calls of `M`.
  - `RangeAssignRangeComposite<T>`: `op(p, q)` applies `p` first; `mapping` powers the assigned map by squaring only while bits of `len` remain, so a range assignment costs `O(log(n)^2)`; `leaf(a, b)`.
  - `RangeAssignRangeRunCount<T>`: range painting with block counts (SDOI2011 coloring).
  - `RangeAssignFlipRangeProduct<M>`: `RangeAssignFlipRangeProduct<M>{}`, `leaf(bit)`, `assign(bit)`, `flip()`. Acted monoid: `S {x, y, len}` keeps `M`'s fold of the bits and of their complement; `F {assign, flip}` sets every bit to `assign` (unless `-1`), then flips; `M` needs a static `leaf(bit)`; an assigning mapping costs `O(log(len))` calls of `M` (power by squaring), so a range assignment is `O(log(n)^2)`.
  - `RangeFlipRangeInversion`: inversions count a one before a zero; `leaf(bit)` (AtCoder practice2 L).
- **Fields:**
  - `RangeAssignRangeSum<T>`: `S` is `SumLen`, `F` is `{assign, x}` (`assign`).
  - `RangeAssignRangeProduct<M>`: `S` is `{x, len}`, `F` is `Assign<M::S>` (`assign`).
  - `RangeAssignRangeComposite<T>`: `S` is `{a, b, len}`, `F` is `{assign, a, b}` (`assign`).
  - `RangeAssignRangeMaxSubarray<T, Less>`, `RangeAssignRangeMinSubarray<T>`: `S` is on `MaxSubarray`, `MinSubarray`, `F` is `{assign, x}` (`assign`).
  - `RangeAssignRangeRunCount<T>`: `S` is on `RunCount`, `F` is `{assign, x}` (`assign`).
  - `RangeFlipRangeInversion`: `S` is `{zero, one, inv}` (`lng`), `F` is flip (`flip`).
- **Cost:**
  - Beside `O(log(n))` calls: an assignment of `RangeAssignRangeComposite`, `RangeAssignRangeProduct` or an assigning `RangeAssignFlipRangeProduct` costs `O(log(n)^2)`.
- **Why It Works:**
  - Flip swaps zeros and ones and replaces inversions by `zero * one - inv`; `RangeAssignFlipRangeProduct` keeps both folds, so flip swaps them and an assignment builds `leaf(bit)^len` by squaring.

### RangeAffineRangeSum, RangeAffineRangeSumSquares, RangeAffineRangePowerSums, RangeAffineRangeSumMinMaxIndex, RangeLinearRangeSum

- **Input:**
  - `RangeLinearRangeSum<T, K>`: commutative ring `T`; covers sums of products under two adds (`K = 4` over `(1, a, b, ab)`), Fibonacci values under exponent add, power sums under add or assignment and weighted sums; mapping and `id` `O(K^2)`, composition `O(K^3)`.
- **Result:**
  - `RangeAffineRangeSum<T>`: add, multiply and assign are affine maps.
  - `RangeAffineRangeSumSquares<T>`: `sq' = a^2 sq + 2ab sum + b^2 len`; variance is `sq / len - (sum / len)^2`.
  - `RangeAffineRangePowerSums<T, K>`: `S[i]` is the sum of the `i`-th powers for `i < K`, so `S[0]` counts the elements; mapping `O(K^2)`, composition `O(1)` (`RangeLinearRangeSum` composes in `O(K^3)`); add and assignment are affine maps.
  - `RangeAffineRangeSumMinMaxIndex<T>`: any sign of `a`: negative swaps min/max and their indices, zero assigns and points both indices at `lo`; ties leftmost; `len = 0` marks the identity.
- **Fields:**
  - `RangeAffineRangeSum<T>`: `S` is `SumLen`, `F` is `x -> a x + b` (`affine`).
  - `RangeAffineRangeSumSquares<T>`: `S` is `{sum, sq, len}`, `F` is `x -> a x + b` (`affine`).
  - `RangeAffineRangePowerSums<T, K>`: `S` is `array<T, K>`, `F` is `x -> a x + b` (`affine`).
  - `RangeAffineRangeSumMinMaxIndex<T>`: `S` is `{sum, mx, mn, len, lo, mxi, mni}`, `F` is `x -> a x + b` (`affine`).
  - `RangeLinearRangeSum<T, K>`: `S` is `array<T, K>` (sums of K-vectors), `F` is `K x K` matrix acting as `F * x`, composition `F * G`; the matrix is the action, so there is no builder.
- **Cost:**
  - Beside `O(log(n))` calls: `RangeLinearRangeSum` costs `O(K^3)` a composition.
- **Why It Works:**
  - Sums under affine maps use `len`; sums of squares expand `(a x + b)^2`; min/max under affine maps swap on a negative scale; `RangeLinearRangeSum` is exact because a matrix action is linear and commutes with summation.
  - Power sums expand `(a x + b)^i` with the coefficients of the previous power, updated in place.

### RangeAndOrXorRangeAndOrXor, RangeAndOrXorRangeSum, RangeGcdLcmRangeGcdLcm

- **Input:**
  - `RangeAndOrXorRangeSum<T = ulng, B>`: values in `[0, 2^B)`; per-bit counts make and/or/xor/assign exact on the sum, `O(B)` per call; `sum(s)` is the range sum modulo `2^w` for unsigned `T`; a node holds `B + 1` counters (520 bytes at the default `B = 64`, so a lazy tree over 2^18 points needs about 270 MB: pick `B` from the value range).
  - `RangeGcdLcmRangeGcdLcm<T, LCM = false>`: values `>= 0`; `l` is kept only when `LCM`, and every lcm of applied operands must fit `T`.
- **Result:**
  - `RangeAndOrXorRangeAndOrXor<T = ulng>`: exact per-bit case split; `len` parity handles xor.
- **Fields:**
  - `RangeAndOrXorRangeAndOrXor<T = ulng>`: `S` is `{band, bor, bxor, len}`, `F` is `BitwiseComposite` (`andWith`, `orWith`, `xorWith`, `assign`).
  - `RangeAndOrXorRangeSum<T = ulng, B>`: `S` is `{cnt[B], len}`, `F` is `BitwiseComposite` (same builders).
  - `RangeGcdLcmRangeGcdLcm<T, LCM = false>`: `S` is `{g, l, len}`, `F` is `x -> lcm(gcd(x, a), b)` (`gcdWith`, `lcmWith`, `assign`).
- **Cost:**
  - Beside `O(log(n))` calls: `RangeAndOrXorRangeSum` costs `O(B)` a node.
- **Why It Works:**
  - The bitwise case split and the per-bit counts are those of `BitwiseComposite` above.
  - Gcd/lcm commute with `x -> lcm(gcd(x, a), b)` because gcd and lcm distribute over each other on the divisibility lattice.

### RangeAddRangeHistoricMax, RangeAddRangeHistoricMin, RangeAddAssignRangeMaxHistoricMax, RangeAddAssignRangeMinHistoricMin, RangeAddRangeHistoricSum

- **Result:**
  - `RangeAddRangeHistoricMax<T, Less>`, `RangeAddRangeHistoricMin<T>`: `x` the maximum under `Less`, `h` the largest value any element of the range has held since its `leaf`, its first value included; a point `set` starts a new history.
  - `RangeAddAssignRangeMaxHistoricMax<T, Less>`, `RangeAddAssignRangeMinHistoricMin<T>`: Luogu P4314 and its mirror; the maximum of values held after each action.
  - `RangeAddRangeHistoricSum<T>`: `tick()` adds each covered value to its history, on any range; histories start at 0, so LOJ 193, whose history starts at the array, ticks once after the build.
- **Fields:**
  - `RangeAddRangeHistoricMax<T, Less>`, `RangeAddRangeHistoricMin<T>`: `S` is `{x, h}`, the identity is `NONE` in both (numeric lowest, max for the minimum), `F` is add (`add`).
  - `RangeAddAssignRangeMaxHistoricMax<T, Less>`, `RangeAddAssignRangeMinHistoricMin<T>`: `S` is on `RangeAddRangeHistoricMax`, `F` is add, assign (`add`, `assign`).
  - `RangeAddRangeHistoricSum<T>`: `S` is `{sum, h, len}`, `F` is add (`add`), record (`tick`).
- **Why It Works:**
  - Historic maximum (the minimum mirrors it under `Less`): `up` is the largest prefix sum of the pending adds, the empty one included, so the history of a value `x` gains `x + up`. With assignments, `up` covers the adds before the first assignment and `top` every value held from it on. `h >= x` always holds, so the identity action changes nothing.
  - Historic sum: one add or tick maps `(x, h)` linearly, and `(t, b, c)` composes to `(t1 + t2, b1 + b2, c1 + c2 + t2 * b1)`.

### Monoid, TableMonoid, ActedMonoid, OptionalMonoid, PairMonoid, ArrayMonoid, PrefixFold, Opposite, Reversible, MonoidAction

- **Input:** How each is written:
  - `Monoid<T, Op>`: `Monoid{unit, f}` (CTAD; write `lng(0)`, not `0`, so `T` matches the tree's values).
  - `TableMonoid`: `TableMonoid{table, unit}`; the table is associative and `unit` its identity.
  - `ActedMonoid<M, U, Map, Comp>`: `ActedMonoid{m, noop, act, compose}`.
  - `OptionalMonoid<M>`: `OptionalMonoid<M>{}` or `OptionalMonoid{m}`.
  - `PairMonoid<A, B>`: `PairMonoid<A, B>{}` or `PairMonoid{a, b}`.
  - `ArrayMonoid<M, K>`: `ArrayMonoid<M, K>{}`.
  - `PrefixFold<M, N>`: `PrefixFold<M, N>{}` or `PrefixFold{m, k}`, `leaf(x)`.
  - `Opposite<M>`: `Opposite<M>{}` or `Opposite{m}`.
  - `Reversible<M>`: `Reversible<M>{}`.
  - `MonoidAction<M>`: `MonoidAction<M>{}` or `MonoidAction{m}`.
- **Result:** What it gives:
  - `Monoid<T, Op>`: `op = f`, `e = unit`; `f` associative with identity `unit`; capturing lambdas carry runtime state.
  - `TableMonoid`: elements of a finite monoid by index, `op(a, b) = table[a][b]`; `S` is `int`, the identity is `unit`.
  - `ActedMonoid<M, U, Map, Comp>`: extends monoid `m` with `mapping = act(f, x)`, `composition = compose(f, g)` (`f` after `g`), `id = noop`.
  - `OptionalMonoid<M>`: adds an identity to a semigroup: `S = optional<M::S>`, the empty optional is `e()`; `M` needs only `S` and `op`.
  - `PairMonoid<A, B>`: `S = pair<A::S, B::S>`, componentwise.
  - `ArrayMonoid<M, K>`: `S = array<M::S, K>`, componentwise; `M::S` default-constructible.
  - `PrefixFold<M, N>`: `S {total, best}`: the `M`-product and the `N`-fold of the products of all prefixes, the empty one included (`PrefixFold<Sum<T>, Max<T>>`: the best prefix sum, at least 0). `N` works on `M`'s values, is idempotent, and `M` distributes over it from the left; `N`'s own identity is never used.
  - `Opposite<M>`: `op(a, b) = M::op(b, a)`: products read right to left; keeps an acted `M`'s action; `Opposite<MinIndex<T>>` gives the rightmost minimum.
  - `Reversible<M>`: `S {x, y}` holds the product and the reversed product, `reverse(s)` swaps them (the `ImplicitTreap` reverse hook), `leaf(v) = {v, v}`; an acted `M` acts on both halves.
  - `MonoidAction<M>`: `M`'s values as dual-tree actions: `F = S`, `composition(f, g) = op(g, f)` (older first), `id = e`; covers range add, chmax, affine, clamp and bitwise point-get trees, and lambdas through `MonoidAction{Monoid{...}}`; where `M` has `eval`, `mapping` is `eval`, which `get(p, x)` of the dual trees uses.
- **Why It Works:**
  - `PrefixFold`: a prefix of `ab` is a prefix of `a` or `a` followed by a prefix of `b`, and `M` distributes over `N` from the left; idempotence lets the empty prefix count twice.
  - `Opposite` and `Reversible` reverse operand order, so `op` stays associative; `Reversible`'s mapping acts on both halves, which is valid because the action distributes over either operand order.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `AddFloorDivComposite::floorDiv`
  - Guard, `return {0, std::clamp<lng>(d, 1, LIM), 0}`: with `NDEBUG` a divisor outside `[1, LIM]` is moved to its nearer end, so that a later `op` or `eval` never divides by 0.

### Legacy Mapping

| Removed | Replacement |
|---|---|
| `RangeSetRangeComposite`, flag `set` in `F` of the assign presets | `RangeAssignRangeComposite`, flag `assign` |
| `RangeAddRangeArgmin` | `RangeAddRangeMinIndex` (reuses `MinIndex`) |
| `RangeAffineRangeMinMaxArg` | `RangeAffineRangeSumMinMaxIndex` |
| `RangeBitwiseRangeAndOrXor` | `RangeAndOrXorRangeAndOrXor` (row 14 keeps `RangeAndOrRangeSumMax`, already regular) |
| `RangeGcdLcm` | `RangeGcdLcmRangeGcdLcm` |
| `RangeAssignMaxSubarray` | `RangeAssignRangeMaxSubarray` |
| `RangeAssignFlip`, `TopKDistinct` | `RangeAssignFlipRangeProduct`, `TopKDistinctKeys` |
| `MonAlg`, `MonBin`, `MonGcd<opt>`, `MonSar` | `RangeAffineRangeSumMinMaxIndex`, `RangeAndOrXorRangeAndOrXor`, `RangeGcdLcmRangeGcdLcm<T, LCM>`, `RangeAssignRangeMaxSubarray` |
| `MonSet` (placeholder scaffold: range set with custom states) | the assign presets, or `ActedMonoid` with the user's states |
| members `init(i, x)` / `defR(l, r)` | `leaf(...)` builders and, for row 13, the user's fill functor |

Each consumer's evidence maps its own renames (`query` to `prod`, `fold` to `allProd` or `associativeProd`, `(id, f)` to `mon`).

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/000-monoids_tester.cpp`, entry `000-monoids_tester.py` (driver `_00_contest_runner.py`, three builds). Its assertion probes are `power-negative`, a negative exponent on a monoid without `inv`, and `floor-div-zero` and `floor-div-past-lim`, divisors outside `[1, LIM]`. The consumers are the harness: `LazySegmentTree`, `SegmentTree` and the dual trees. The seed picks the runtime modulus of the stateful groups from `{1000000007, 998244353, 10007, 97}`.

| Operation | Test | Oracle |
|---|---|---|
| Every acted preset with its `leaf` and action builders; `RangeAssignFlipRangeProduct<LongestRun>`; `Opposite` and `Reversible` over the composite; `ActedMonoid` with plain and capturing lambdas; a stateful struct | `lazy <Preset>` (`RangeAndOrXorRangeSum` at 6 and 64 bits, `RangeGcdLcmRangeGcdLcm` without and with lcm) | A plain vector mutated by each action's meaning (`v += x`, `v = a v + b`, `min`/`max`/assign for the clamp, the and/or/xor/assign case table, gcd/lcm, flips, matrix-vector products modulo 998244353) and brute aggregates (sums, sums of squares, leftmost extremes, counts, Kadane for the greatest and the smallest sum, block counts, run lengths, inversion pairs, composites left to right and right to left, vector sums), independent of `op`/`mapping`. All `O(n^2)` ranges after every step for `n <= 17`; sizes 0–100 (257 in stress); 300 steps per size (60 quick, 600 stress; four times as many for `n > 17`); searches with monotone threshold families against brute scans |
| Plain presets; `Opposite<MinIndex>`; `Monoid` with plain and capturing lambdas; `PairMonoid`; `ArrayMonoid`; `Opposite` and `Reversible` over concatenation | `plain <Preset>` | Brute meaning of the raw values (sums, products modulo P, extremes, bit folds, Euclid gcd and lcm, affine, clamp and bitwise chains evaluated on probe inputs, the two greatest and the two smallest by `map`, Kadane both ways, gain by double loop, blocks, runs, a bracket stack, naive matrix, max-plus and min-plus products, majority by counting, concatenations both ways). All ranges at every step for `n <= 17`, otherwise a random range and the whole range; 200 steps per size (40 quick, 400 stress); left and right identity of `e()` on every leaf, and left and right inverses wherever the preset has `inv` (`Sum`, `Xor`); `MajorityVote` checked only where a strict majority exists |
| `MonoidAction` over `AddChminChmax`, `BitwiseComposite`, `AffineComposite`, `Max` and a capturing `Monoid` | `MonoidAction on dual trees` | Per-point brute application of each action in order, compared through `eval` on per-point start values and through `get(p, x)` (also `Assign`, and xor maps on `CommutativeDualSegmentTree`) |
| `TopK`, `TopKDistinctKeys`, `Assign`, `AddFloorDivComposite`, `PermutationComposite`, `TableMonoid`, `OptionalMonoid`, `PrefixFold` | `plain <Preset>` | Raw values: stable sorts (K = 1 and 3, `greater`, tagged pairs for the order of equal values), first occurrences of each key, the last assignment, `__int128` floor steps one by one, points followed through the maps (all 27 maps of 3 points for `TableMonoid`), a stateful noncommutative semigroup with absent elements, the maximum over every prefix, the empty one included |
| `AddFloorDivComposite` at its limits | `floorDivs` | Random and explicit chains, folded from the left and under random brackets, evaluated on both sides of each jump and at the ends of the domain; each of the three saturation cases reached; divisors up to `2^62` |
| `monoidPow` | `monoidPowers` | `k` 0 to 40 and one up to 700 against the meaning of `k` equal values, on 9 monoids; negative `k` on `Sum`, `Xor` and `PermutationComposite`, `LLONG_MIN` and `LLONG_MAX` included; at most `2 * bit_width(k)` calls of `op`, counted by a stateful monoid passed as the argument; `3^39`, which an extra squaring would overflow |
| `RangeAddRangeTopKCount` with `std::less` and `std::greater`, `RangeAddRangeHistoricMax`, `RangeAddRangeHistoricMin`, `RangeAddRangeHistoricSum`, `RangeAddAssignRangeMaxHistoricMax`, `RangeAddAssignRangeMinHistoricMin`, `RangeAffineRangePowerSums`, `RangeAssignRangeProduct` | `lazy <Preset>`, `laws` | Every element and its history updated after each action, ticks of a subrange included; weights 0 included. `laws`: identities, associativity, `mapping(id, x)`, `mapping(f, e)`, distribution over `op`, and composition against mapping twice, on operands with a past. K = 1 of the two K presets runs in `laws` alone. `RangeAssignRangeMaxSubarray`, `RangeAssignRangeMinSubarray` and `RangeAssignRangeRunCount` run in `laws` too, which maps an assignment onto `e()` |
| `AddFloorDivComposite::floorDiv` under `NDEBUG` | `floorDivs` | Divisors 0, -1 and `LLONG_MIN` act as 1, `LIM + 1` and `LLONG_MAX` as `LIM` |
| `Min`, `Max`, `MinMax` on `double` | `infinities` | Ranges of infinities, and the identities beside `-inf`, finite values and `inf`; `e()` on `lng` and `uint8_t` |
| The acted presets that add to, scale or assign numbers, `MatrixProduct`, `MaxPlusMatrix` and `MinPlusMatrix`, on `short` | `narrow <Preset>`; `RangeAddChminChmaxRangeMinMax<uint>` beside them | The same preset on `lng`, whose own group has the brute oracle: products of leaves under composed actions; values and products stay inside `short` |
| Historic maxima and minima at `-LLONG_MAX` and `LLONG_MAX`; `MonoidAction::mapping` present exactly where M has `eval`, its type that of `eval` | `limits` | Direct values; `get(p, x)` of both dual trees with an `int` literal and an answer past `int` |
| `AddChminChmax<T>`, `RangeAddChminChmaxRangeMinMax<T>` for `int` and `lng` | `clampSums` | Chains whose sums of adds pass the largest value, with values up to one below the sentinels and sums up to the end of `lng`, against the steps taken one by one on `lll`; folded in two parts and through the lazy tree |
| Types beside `mint`, `ulng` and `lng` | `lazy` or `plain`: `RangeAffineRangeSum`, `Mul`, `AffineComposite` and `MatrixProduct` on `mintmini`. `laws`: `RangeAffineRangeSumSquares`, `RangeAffineRangePowerSums` and `RangeLinearRangeSum` on `mintmini`, `RangeAndOrXorRangeAndOrXor` on `int` and `uint8_t`, `RangeAndOrXorRangeSum` on `int`, `RangeGcdLcmRangeGcdLcm` on `int` and `short` | As the group of the first type |
| Assignment powers, empty-monoid layout, group inverses at the domain edges | `contract` | Composite power 1000 and `RangeAssignFlipRangeProduct` power 700 against direct values; `sizeof` against a mirror struct without the monoid member; `inv` of `Sum<ulng>`, `Sum<uint8_t>` (wrapping), `Sum<mint>`, `Sum<lng>` at `LLONG_MAX` and `Xor<bool>` against direct values |

Every consumer tester also runs a stateful monoid (runtime modulus, key array or comparator flag) beside its static presets, as its own evidence records.

## Commands and Results

2026-12-23, Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.7; the runner's optimized, checked and ASan/UBSan builds. The final checks of DS05 ran on the headers of this document.

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations, 21,736,050 checks in the optimized build and 21,736,045 in the others, 3 assertion probes, MEMORY peak 2294 MB |
| full, GCC 14.4.1 (floor) | PASS, the same counts, MEMORY peak 2550 MB |
| stress | PASS, 53,820,757 checks in the optimized build and 53,820,752 in the others, MEMORY peak 1087 MB |
| integration | PASS, 224 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace; MEMORY peak 5529 MB |
| Quick mode of the 31 other testers that include a target | all passed |
| Extraction of every operation and of the tester, Lite forms, migration, validator, braces, workspace | all passed |
| `07-checks.py DS05` | all 55 stages passed |

```bash
python3 '96-Local Testing/07-checks.py' DS05
python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode stress --seed 1
python3 '96-Local Testing/02-integration.py'
```

Coverage run (2026-12-23, header blob `a57e8c12ee8a`; `05-testing.md`, Coverage), the stage `000-monoids coverage` of that run:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # 447 lines with a counter in 2 builds, 15 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 154 branches, 1 with an outcome never taken
```

- Lines never executed: 8, 10, 14 and 16 (`monoid_detail::highest` and `lowest`), 120 (`Xor::inv`), 568, 580, 592, 604, 617 and 644 (`add`), 730, 747 and 778 (`affine`) and 937 (`RangeFlipRangeInversion::flip`). Each runs, since the tests call it, but g++ folds its one return into the caller, so gcov records no count there (a code placement the compiler decides). Clang, which counts before inlining, records 94 to 183,000 calls of each in quick mode (seed 1). (Line numbers of the header after the move of 2026-12-23, `Machine code` line.)
- Branch outcomes never taken: the failure path of the assertion on line 376. (Line numbers of the header after the move of 2026-12-23, `Machine code` line.)

The move of 2026-12-23 (SUP51), the stage `000-monoids moved`:

Machine code (2026-12-23, header blob `59fe0aec3229`, base blob `a57e8c12ee8a`): identical against 1ceac4634c98, 3 builds, 6738 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

| Source | Use |
|---|---|
| AtCoder Library lazysegtree (https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html) | `op/e/mapping/composition/id` contract and the flip/inversion example. ACL is CC0. |
| maspypy `alg/monoid`, `alg/acted_monoid`, `alg/acted_set` | Clamp, top-two, bitwise-function and monoid-as-action presets; min-with-count. |
| ei1333 `structure/class` (`monoid.hpp`, `acted-monoid.hpp`, `act.hpp`), hitonanode `segmenttree/trees`, suisen `algebra/monoid`, Nyaan lazy utility, KACTL LazySegmentTree | Adapter shapes, `Range<Action>Range<Fold>` naming, clamp and assign/add presets. |
| to-omer `algebra` (`operations.rs`, `lazy_map.rs`, `magma.rs`), Nachia `range-add-count-top-k.hpp`, noshi91 `semigroup_to_monoid.cpp`, maspypy `max2.hpp`, `assign.hpp` | `TopK`, `TopKDistinctKeys`, `PrefixFold`, `PermutationComposite`, `TableMonoid`, `RangeAffineRangePowerSums`, `RangeAssignRangeProduct`, the signed `monoidPow`, `RangeAddRangeTopKCount`, `OptionalMonoid`, `Assign`; read in full where adopted, filed copies in [00-sources.md](00-sources.md) (2026-12-22). |
| maspypy `alg/monoid_pow.hpp`, `alg/monoid/add_divide.hpp` (`95-Resources/14-Web Pages/057-github_maspypy_alg_monoid_pow-monoid_pow.hpp`, `057-github_maspypy_alg_monoid_add_divide-add_divide.hpp`) | `monoidPow`; the normalized form and saturation of `AddFloorDivComposite`. |
| LOJ 193, Luogu P4314, OI Wiki segment tree beats, Zhihu 678395540 (`95-Resources/14-Web Pages/057-loj_193-statement.json`, `057-luogu_p4314-cpu.html`, `057-oi_wiki_ds_seg_beats-seg_beats.md`, `057-zhihu_678395540-page.html`) | The historic presets: recording after every operation, histories starting at 0 or at the array, the tag of adds and assignments. |
| Contest problems (AtCoder ABC 223F, 261E, 285F, 322F, 343F, 357F, 360F; practice2 L; CF 380C, 718C, 145E, 2057D; Luogu P1471, P2572, P7453, P6327; SDOI2011 coloring) | Which presets recur; listed per preset above. CF 2057D (`MaxGain`) and SDOI2011 coloring (`RangeAssignRangeRunCount`) were read on 2026-11-22 and agree ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)). |

Fetch dates, URLs and failed fetches: [00-sources.md](00-sources.md) (2026-10-08, 2026-10-17 and 2026-12-22 sections).

## Limits and Handoffs

None.

## Aliases

Catalog names covered by the presets above (sweeps of 2026-10-17): maspypy `minidx`/`maxidx`/`minmincnt`/`minmax`/`affine`/`monoid_reverse`/`add_pair`/`summax`/`summin` (`MinIndex`, `MaxIndex`, `MinCount`, `MinMax`, `AffineComposite`, `Opposite`, `PairMonoid`), `sum_mul`, `min_assign`, `max_assign`, `minmax_add`, `summax_assign`, `summin_add`, `cntsum_add`, `cntsum_affine` (the affine presets), `max_max`/`min_min` (`MonoidAction<Max>`/`<Min>` on a dual tree, `RangeAddChminChmaxRangeMinMax` on a lazy tree), `add_array` (`ArrayMonoid<Sum>`), `from_monoid` (`MonoidAction`); ei1333 `LambdaMonoid`, `LambdaActedMonoid`, `Act` (`Monoid`, `ActedMonoid`, `MonoidAction{Monoid{...}}`); suisen `AffineClamp` (`AffineComposite` then `AddChminChmax`); Nyaan `Update*` presets and KACTL's add/set/max node (assign through the affine presets), `Range_Weighted_Add_Range_Sum` (`RangeAddRangeSum` with weighted `len`); Library Checker `range_set` (assign); maspypy `max2`/`min2` (`TopKDistinctKeys` with `K = 2`), `assign`, `add_divide` (`Assign`, `AddFloorDivComposite`), `monoid_pow` and hitonanode `pow_op` (`monoidPow`); to-omer `TopkOperation`/`BottomkOperation` (`TopK`), `DedupedTopkOperation` (`TopKDistinctKeys`), `PrefixFoldOperation`, `FixedPermutationOperation`, `TableOperation`, `LastOperation` (`Assign`), `FirstOperation` (`Opposite<Assign>`), `CountingOperation` (`MinCount`, `MaxCount`), `BidirectionalMap` (`Reversible`), `RangePowerSumRangeLinear`, `RangeProductRangeUpdate`, `signed_pow` (`monoidPow` on a group); noshi91 `semigroup_to_monoid` (`OptionalMonoid`); Nachia `RangeAddCountTopK` (`RangeAddRangeTopKCount`); ABC357F's sum of products (`RangeLinearRangeSum<T, 4>`). Search aliases (SUP24, grab --find): 幺半群, 半群, 幺半群作用, 区间信息合并, 区间最大子段和, 区间仿射变换, 历史最大值, 历史和, 历史版本和, 前 K 大, 快速幂.

## History

- 2026-10-08: DS05 first verification, within row 12; legacy `Mon*` presets replaced.
- 2026-10-08: independent review (DS05), 1 finding fixed; re-audit, 1 finding fixed in this header; full (seed 20261008) on g++ and g++-14 and stress (seed 7) passed.
- 2026-10-17: DS05 monoid pass: stored-object contract, regular preset names, 26 plain presets, 8 adapters and 8 new acted presets after catalog and problem sweeps; independent review, 9 findings fixed.
- 2026-10-18: own row 00 (split from row 12) with its own tester and evidence, the monoid rule in `03-cpp.md` and an explicit comment-cap exemption; full (seed 20261018) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1377/1400/1376 MB.
- 2026-10-23: DS25/DS32/DS52, with the user's yes to editing this row: `inv` on `Sum` and `Xor`, the group contract, inverse checks in `plain` and, after the DS25/DS32/DS52 independent review, at the domain edges in `contract`; full (seed 20261023) on g++ and g++-14 and stress (seed 7) passed, MEMORY peak 1371/1387/1370 MB.
- 2026-10-27: DS23 (user decision 2026-10-27 to edit this row): defaulted `operator==` on `AffineComposite<T>::S`; full (seed 20261027) on g++ and g++-14 passed for rows 00 and 12, MEMORY peak 1366/1384 MB (row 00) and 678/716 MB (row 12).
- 2026-11-07: SUP24 added common Chinese names of the row's operations to the search aliases (`grab --find`; Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide full, quick and stress runs (seed 42) passed.
- 2026-12-23: DS05: `TopK` and 7 further plain presets and adapters, 6 acted presets, `monoidPow` public; presets grouped by topic (user decision 2026-12-23); independent review of rows 00 and 12 (11 findings, 3 of them wrong answers, all fixed); full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2125/2372/1281 MB.
- 2026-12-23: `/finish DS05`: second full review (11 findings over rows 00 and 12, 3 of them wrong answers at the ends of a domain) and a review of the fixes (8 findings), all fixed: infinite identities, narrow `T`, the domains of `AddChminChmax` and `MaxPlusMatrix`, `floorDiv` without assertions; full (seed 1) on g++ and g++-14, stress, coverage and the other final checks passed, MEMORY peak 2294/2550/1087 MB.
- 2026-12-23: SUP51: group labels and blank lines in the header, the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents). The tables of the presets and adapters became one list per group, and the list of groups left this document, because the labels of the header hold it. The blocks of the header only moved, and two structs got new names: `TopKDistinctKeys` (before, `TopKDistinct`) and `RangeAssignFlipRangeProduct` (before, `RangeAssignFlip`). The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 287 items and failed 6, with all tasks right; the last read 58 later changes and failed none. It read everything that the user's review of 2026-12-24 changed. After the final review of the same day, a new reader read the 46 changed items and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
- 2026-12-24: SUP51: the missing minimum forms (user decision 2026-12-24): `Min2`, `MinSubarray`, `MinGain`, `MinPlusMatrix`, `RangeAddRangeHistoricMin`, `RangeAddAssignRangeMinHistoricMin`, `RangeAssignRangeMinSubarray`, and `RangeAddRangeTopKCount` with a second comparison. Each is its maximum form with `std::greater<T>`.
