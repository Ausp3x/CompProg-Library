# 000-monoids.hpp — Evidence

## Overview

Each struct in this header is an operation. It says how to combine two elements, for example how to add them or how to take the smaller one. You give it to a structure such as [`SegmentTree<Min<int>>`](003-segmenttree.md), which then combines whole ranges. The structs whose names start with `Range` also say how to change whole ranges, and [`LazySegmentTree`](012-lazysegmenttree.md) takes them. The adapters build new operations, also from your own functions.

**Terms:**

- **`S`:** the type of the elements that an operation combines. For `Min<int>`, it is `int`. Many operations need more than one number, so their `S` is a struct with several fields.
- **Leaf:** one element of the list in the form `S`. If an operation has a function `leaf`, call it for every element before you build the tree.
- **Neutral value:** the value that changes nothing when you combine it with another. It is 0 for `Sum`. Every operation returns it from `e()`.
- **Change:** what you do to all elements of a range, such as adding 5. Its type is `F`. Functions such as `add` and `assign` make a change.
- **`lng`:** the library's name for a whole number with 64 bits, the same as `int64_t`.

### Which One to Use

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Find the sum, the minimum, the maximum, or the gcd of a range</td><td><code>Sum&lt;T&gt;</code><br><code>Min&lt;T&gt;</code><br><code>Max&lt;T&gt;</code><br><code>Gcd&lt;T&gt;</code></td><td class=mid><a href="#single-values">Single Values</a></td></tr>
<tr><td>Find the position of a minimum, or how often it occurs</td><td><code>MinIndex&lt;T&gt;</code><br><code>MinCount&lt;T&gt;</code></td><td class=mid><a href="#extremes-with-detail">Extremes with Detail</a></td></tr>
<tr><td>Find the greatest sum of neighbouring elements in a range</td><td><code>MaxSubarray&lt;T&gt;</code></td><td class=mid><a href="#sequences">Sequences</a></td></tr>
<tr><td>Apply many functions <code>a * x + b</code> one after the other</td><td><code>AffineComposite&lt;T&gt;</code></td><td class=mid><a href="#functions-under-composition">Functions Under Composition</a></td></tr>
<tr><td>Multiply the matrices of a range</td><td><code>MatrixProduct&lt;T, K&gt;</code></td><td class=mid><a href="#matrices-and-tables">Matrices and Tables</a></td></tr>
<tr><td>Use an operation of your own</td><td><code>Monoid{unit, f}</code></td><td class=mid><a href="#adapters">Adapters</a></td></tr>
<tr><td>Add a number to a range, and find the sum or the minimum of a range</td><td><code>RangeAddRangeSum&lt;T&gt;</code><br><code>RangeAddRangeMin&lt;T&gt;</code></td><td class=mid><a href="#range-add">Range Add</a></td></tr>
<tr><td>Multiply a range by one number, add another one, and find the sum of a range</td><td><code>RangeAffineRangeSum&lt;T&gt;</code></td><td class=mid><a href="#range-affine-maps">Range Affine Maps</a></td></tr>
<tr><td>Replace all elements of a range by one value, and find the sum of a range</td><td><code>RangeAssignRangeSum&lt;T&gt;</code></td><td class=mid><a href="#range-assignment-and-flips">Range Assignment and Flips</a></td></tr>
<tr><td>Change numbers with at most <code>B</code> bits by and, or, and xor, and find the sum of a range</td><td><code>RangeAndOrXorRangeSum&lt;T, B&gt;</code></td><td class=mid><a href="#range-bitwise-operations">Range Bitwise Operations</a></td></tr>
</table>

### How to Use It

A comment with `=` shows the result of its line. The first block is a preparation for all others.

```cpp
// Include one more header. It holds LazySegmentTree and DualSegmentTree.
#include "02-Data Structures/012-lazysegmenttree.hpp"

// Prepare a list, and write a helper `whole`. It makes a leaf of every element and combines them.
vector<lng> a = {2, -3, 4, 1};
auto whole = []<class M>(M m, const auto &list) {
    auto res = m.e();
    for (auto x : list) { res = m.op(res, m.leaf(x)); }
    return res;};

// Write a helper `tree`. It makes a leaf of every element and builds a tree from them.
auto tree = []<class A>(A m, const auto &list) {
    vector<typename A::S> leaves;
    for (auto x : list) { leaves.push_back(m.leaf(x)); }
    return LazySegmentTree<A>(leaves);};
```

#### Powers

```cpp
// Multiply 4 factors 3. This takes few steps, even for a huge number of factors.
monoidPow<Mul<lng>>(3, 4);     // = 81

// Add up -3 times the number 5. A negative count works, because `Sum` has the function `inv`.
monoidPow<Sum<lng>>(5, -3);    // = -15
```

#### Single Values

```cpp
// Combine the numbers 6 and 4 with each operation.
Sum<int>::op(6, 4);            // = 10
Mul<int>::op(6, 4);            // = 24
Min<int>::op(6, 4);            // = 4
Max<int>::op(6, 4);            // = 6
Gcd<int>::op(6, 4);            // = 2
Lcm<int>::op(6, 4);            // = 12
Xor<int>::op(6, 4);            // = 2
And<int>::op(6, 4);            // = 4
Or<int>::op(6, 4);             // = 6

// Find the minimum and the maximum of the list in one step.
whole(MinMax<lng>(), a).mn;    // = -3
whole(MinMax<lng>(), a).mx;    // = 4

// Read a neutral value. Then find the number that takes the number 6 back.
Sum<int>::e();                 // = 0
Sum<int>::inv(6);              // = -6
Xor<int>::inv(6);              // = 6
```

#### Extremes with Detail

```cpp
// Compare the value 5 at position 0 with the value 2 at position 1.
auto low = MinIndex<int>::op(MinIndex<int>::leaf(0, 5), MinIndex<int>::leaf(1, 2));
low.x;                            // = 2
low.i;                            // = 1
auto high = MaxIndex<int>::op(MaxIndex<int>::leaf(0, 5), MaxIndex<int>::leaf(1, 2));
high.i;                           // = 0

// Find the minimum of a list and how often it occurs, and then the maximum in the same way.
vector<int> b = {5, 2, 7, 2};
whole(MinCount<int>(), b).x;      // = 2
whole(MinCount<int>(), b).cnt;    // = 2
whole(MaxCount<int>(), b).cnt;    // = 1
```

```cpp
// Find the greatest and the second greatest value, and how often the second one occurs.
vector<int> c = {6, 4, 6, 4, 4};
whole(Max2<int>(), c).x1;      // = 6
whole(Max2<int>(), c).x2;      // = 4
whole(Max2<int>(), c).c2;      // = 3

// Find the 3 greatest values, with equal values counted one by one.
whole(TopK<int, 3>(), c).x;    // = {6, 6, 4}

// Give each value a colour. Find the 2 best values that have different colours.
using Best = TopKDistinct<int, int, 2>;
auto best = Best::op(Best::op(Best::leaf(9, 1), Best::leaf(8, 1)), Best::leaf(5, 2));
best.x;                        // = {(9, 1), (5, 2)}
```

#### Sequences

```cpp
// The list is 2, -3, 4, 1. Find the greatest sum of neighbours, which is 4 + 1.
whole(MaxSubarray<lng>(), a).best;                             // = 5

// Find the greatest gain when you buy at one position and sell at a later one: 4 - (-3).
whole(MaxGain<lng>(), a).best;                                 // = 7

// Count the blocks of equal neighbours: 1 1, then 2 2 2, then 1.
whole(RunCount<int>(), vector<int>{1, 1, 2, 2, 2, 1}).runs;    // = 3

// Find the longest run of ones, and count all ones.
whole(LongestRun(), vector<int>{1, 1, 0, 1}).best;             // = 2
whole(LongestRun(), vector<int>{1, 1, 0, 1}).ones;             // = 3
```

```cpp
// Read the brackets ")((", with 1 for an opening one. Count the brackets without a partner.
whole(BracketBalance(), vector<int>{0, 1, 1}).open;       // = 2
whole(BracketBalance(), vector<int>{0, 1, 1}).close;      // = 1

// Find the only value that can fill more than half of the list.
whole(MajorityVote<int>(), vector<int>{3, 1, 3, 3}).x;    // = 3
```

#### Functions Under Composition

```cpp
// Write the function 2 * x + 3 as {2, 3}. Apply it first, and then the function 5 * x + 1.
using Affine = AffineComposite<lng>;
Affine::S both = Affine::op({2, 3}, {5, 1});
both.a;                                          // = 10
both.b;                                          // = 16
Affine::eval(both, 1);                           // = 26

// Replace every value by 4. The neutral value is the function that keeps every value.
Assign<int>::eval(Assign<int>::assign(4), 9);    // = 4
Assign<int>::eval(Assign<int>::e(), 9);          // = 9

// Add 5, then take the smaller one of the result and 10, and then the greater one of that and 8.
using Clamp = AddChminChmax<int>;
Clamp::S clamp = Clamp::op(Clamp::op(Clamp::add(5), Clamp::chmin(10)), Clamp::chmax(8));
Clamp::eval(clamp, 4);                           // = 9
Clamp::eval(clamp, 70);                          // = 10
Clamp::eval(clamp, -7);                          // = 8
Clamp::eval(Clamp::assign(3), 70);               // = 3
```

```cpp
// Keep only the bits of 6, and then flip the lowest bit.
using Bits = BitwiseComposite<int>;
Bits::S bits = Bits::op(Bits::andWith(6), Bits::xorWith(1));
Bits::eval(bits, 12);               // = 5
Bits::eval(Bits::orWith(8), 1);     // = 9
Bits::eval(Bits::assign(3), 12);    // = 3

// Add 5, and then divide by 3. The result is always rounded down.
using Div = AddFloorDivComposite;
Div::S div = Div::op(Div::add(5), Div::floorDiv(3));
Div::eval(div, 6);                  // = 3
Div::eval(div, -9);                 // = -2

// Apply a permutation that sends 0 to 1, 1 to 2, and 2 to 0. Then swap 1 and 2.
using Perm = PermutationComposite<3>;
Perm::op({1, 2, 0}, {0, 2, 1});     // = {2, 1, 0}
Perm::eval({1, 2, 0}, 0);           // = 1

// Find the permutation that takes the first one back.
Perm::inv({1, 2, 0});               // = {2, 0, 1}
```

#### Matrices and Tables

```cpp
// Raise a matrix to the power 10. This finds the tenth Fibonacci number.
using Matrix = MatrixProduct<lng, 2>;
Matrix::S step = {{{1, 1}, {1, 0}}};
monoidPow<Matrix>(step, 10)[0][1];    // = 55

// Write the weight of the edge from i to j as the entry [i][j]. `NONE` means that there is no edge.
using Heavy = MaxPlusMatrix<lng, 2>;
const lng NONE = Heavy::NONE;
Heavy::S edges = {{{NONE, 5}, {2, NONE}}};

// Find the heaviest path from 0 back to 0 with exactly 2 edges.
Heavy::op(edges, edges)[0][0];        // = 7
```

```cpp
// Number your elements from 0 on, and write all results in a table. Then name the neutral value.
TableMonoid table{{{0, 1}, {1, 0}}, 0};
table.op(1, 1);    // = 0
table.op(1, 0);    // = 1
```

#### Adapters

```cpp
// Make an operation from its neutral value and a function that combines two elements.
Monoid join{string(), [](string x, string y) { return x + y; }};
join.op("ab", "c");     // = "abc"

// Swap the two sides, so that a range is read from right to left.
Opposite back{join};
back.op("ab", "c");     // = "cab"

// Keep both directions at the same time, and swap them.
Reversible two{join};
auto word = two.op(two.leaf("ab"), two.leaf("c"));
word.x;                 // = "abc"
two.reverse(word).x;    // = "cab"
```

```cpp
// Write how a change f acts on an element x, and how to combine a new change f with an older one g.
auto act = [](lng f, lng x) { return x == LLONG_MAX ? x : x + f; };
auto compose = [](lng f, lng g) { return f + g; };

// Combine them with `Min` and with the change 0, which does nothing. A tree takes the result.
ActedMonoid mine{Min<lng>(), lng(0), act, compose};
LazySegmentTree t(a, mine);
t.apply(0, 2, 10);
t.allProd();                                              // = 1

// Every change gives a number to a range. Each position keeps the greatest number that it gets.
DualSegmentTree<MonoidAction<Max<lng>>> u(4);
u.apply(0, 3, 5);
u.apply(1, 4, 2);
u.get(1);                                                 // = 5

// Let each change be a function, and apply the function 2 * x + 3 to the value 10.
MonoidAction<AffineComposite<lng>> apply;
apply.mapping(AffineComposite<lng>::S{2, 3}, lng(10));    // = 23
```

```cpp
// Use two operations side by side: the minimum of the first parts, and the sum of the second parts.
PairMonoid<Min<int>, Sum<int>> pairs;
pairs.op({3, 3}, {5, 5});                            // = (3, 8)

// Use one operation on each position of an array.
ArrayMonoid<Sum<int>, 3> sums;
sums.op({1, 2, 3}, {4, 5, 6});                       // = {5, 7, 9}

// Find the greatest sum of a beginning of the list 2, -3, 4, 1. The empty beginning has the sum 0.
whole(PrefixFold<Sum<lng>, Max<lng>>(), a).best;     // = 4
whole(PrefixFold<Sum<lng>, Max<lng>>(), a).total;    // = 4

// Give a neutral value to an operation that has none. This one always keeps the right element.
struct Last { using S = int; static S op(S x, S y) { return y; } };
OptionalMonoid<Last> last;
last.op(4, 7).value();                               // = 7
last.op(4, last.e()).value();                        // = 4
```

#### Range Add

```cpp
// Add 10 to the positions 1 and 2, which gives 2, 7, 14, 1. Then find the sum of all elements.
using AddSum = RangeAddRangeSum<lng>;
auto sum = tree(AddSum(), a);
sum.apply(1, 3, AddSum::add(10));
sum.allProd().sum;    // = 24

// Do it again, but find the minimum, and then the maximum. These two need no leaves.
LazySegmentTree<RangeAddRangeMin<lng>> lo(a);
lo.apply(1, 3, RangeAddRangeMin<lng>::add(10));
lo.allProd();         // = 1
LazySegmentTree<RangeAddRangeMax<lng>> hi(a);
hi.apply(1, 3, RangeAddRangeMax<lng>::add(10));
hi.allProd();         // = 14
```

```cpp
// Find the minimum and its position. Here, a leaf also needs its position.
using AddMinIndex = RangeAddRangeMinIndex<lng>;
LazySegmentTree<AddMinIndex> li(4);
for (int i = 0; i < 4; ++i) { li.set(i, AddMinIndex::leaf(i, a[i])); }
li.apply(1, 3, AddMinIndex::add(10));
li.allProd().x;    // = 1
li.allProd().i;    // = 3

// Find the maximum and its position.
using AddMaxIndex = RangeAddRangeMaxIndex<lng>;
LazySegmentTree<AddMaxIndex> hx(4);
for (int i = 0; i < 4; ++i) { hx.set(i, AddMaxIndex::leaf(i, a[i])); }
hx.apply(1, 3, AddMaxIndex::add(10));
hx.allProd().i;    // = 2
```

```cpp
// Add 3 to position 2 of the list 5, 4, 1, which gives 5, 4, 4. Count how often the minimum occurs.
using AddMinCount = RangeAddRangeMinCount<lng>;
auto lc = tree(AddMinCount(), vector<lng>{5, 4, 1});
lc.apply(2, 3, AddMinCount::add(3));
lc.allProd().x;       // = 4
lc.allProd().cnt;     // = 2

// Count how often the maximum occurs, after the same change.
using AddMaxCount = RangeAddRangeMaxCount<lng>;
auto hc = tree(AddMaxCount(), vector<lng>{5, 4, 1});
hc.apply(2, 3, AddMaxCount::add(3));
hc.allProd().cnt;     // = 1

// Find the 2 greatest different values and how often each of them occurs, after the same change.
using AddTop = RangeAddRangeTopKCount<lng, 2>;
auto top = tree(AddTop(), vector<lng>{5, 4, 1});
top.apply(2, 3, AddTop::add(3));
top.allProd().x;      // = {5, 4}
top.allProd().cnt;    // = {1, 2}
```

```cpp
// Start with 4 zeros. Add 5, 7, 9 to the positions 1 to 3: start at 5, and go up by 2.
using AddSteps = RangeArithmeticAddRangeSum<lng>;
LazySegmentTree<AddSteps> steps(4);
for (int i = 0; i < 4; ++i) { steps.set(i, AddSteps::leaf(i, 0)); }
steps.apply(1, 4, AddSteps::progression(1, 5, 2));
steps.get(3).sum;       // = 9
steps.allProd().sum;    // = 21
```

```cpp
// Add 10 to all elements, and then subtract 20. Find the maximum now, and the greatest value ever.
using Record = RangeAddRangeHistoricMax<lng>;
auto rec = tree(Record(), a);
rec.apply(0, 4, Record::add(10));
rec.apply(0, 4, Record::add(-20));
rec.allProd().x;      // = -6
rec.allProd().h;      // = 14

// This one can also replace all elements of a range by one value.
using Record2 = RangeAddAssignRangeMaxHistoricMax<lng>;
auto rec2 = tree(Record2(), a);
rec2.apply(0, 2, Record2::assign(9));
rec2.apply(0, 4, Record2::add(-5));
rec2.allProd().x;     // = 4
rec2.allProd().h;     // = 9

// Call `tick` to add the present value of each element to its history. Then change the elements.
using History = RangeAddRangeHistoricSum<lng>;
auto old = tree(History(), a);
old.apply(0, 4, History::tick());
old.apply(0, 4, History::add(1));
old.apply(0, 4, History::tick());
old.allProd().sum;    // = 8
old.allProd().h;      // = 12
```

#### Range Affine Maps

```cpp
// Replace each x at the positions 0 to 2 by 2 * x + 1. The list becomes 5, -5, 9, 1.
using MulSum = RangeAffineRangeSum<lng>;
auto ms = tree(MulSum(), a);
ms.apply(0, 3, MulSum::affine(2, 1));
ms.allProd().sum;    // = 10

// Find the sum of the squares after the same change: 25 + 25 + 81 + 1.
using MulSquares = RangeAffineRangeSumSquares<lng>;
auto sq = tree(MulSquares(), a);
sq.apply(0, 3, MulSquares::affine(2, 1));
sq.allProd().sq;     // = 132

// Find the sums of the powers 0 to 3 after the same change. The first one counts the elements.
using MulPowers = RangeAffineRangePowerSums<lng, 4>;
auto po = tree(MulPowers(), a);
po.apply(0, 3, MulPowers::affine(2, 1));
po.allProd();        // = {4, 10, 132, 730}
```

```cpp
// Multiply all elements by -1, which gives -2, 3, -4, -1. Find the maximum and its position.
using MulMax = RangeAffineRangeSumMinMaxIndex<lng>;
LazySegmentTree<MulMax> mm(4);
for (int i = 0; i < 4; ++i) { mm.set(i, MulMax::leaf(i, a[i])); }
mm.apply(0, 4, MulMax::affine(-1, 0));
mm.allProd().mx;     // = 3
mm.allProd().mxi;    // = 1
mm.allProd().mn;     // = -4

// Let each element be a pair (x, y). The change replaces every pair by (x + y, y).
using Linear = RangeLinearRangeSum<lng, 2>;
LazySegmentTree<Linear> li2(vector<Linear::S>{{1, 10}, {2, 20}});
li2.apply(0, 2, {{{1, 1}, {0, 1}}});
li2.allProd();       // = {33, 30}
```

#### Range Assignment and Flips

```cpp
// Replace the elements at the positions 0 to 2 by 5, which gives 5, 5, 5, 1. Find the sum.
using SetSum = RangeAssignRangeSum<lng>;
auto ss = tree(SetSum(), a);
ss.apply(0, 3, SetSum::assign(5));
ss.allProd().sum;     // = 16

// Find the greatest sum of neighbours after the same change with -5, which gives -5, -5, -5, 1.
using SetBest = RangeAssignRangeMaxSubarray<lng>;
auto sb = tree(SetBest(), a);
sb.apply(0, 3, SetBest::assign(-5));
sb.allProd().best;    // = 1

// Count the blocks of equal neighbours after the same change.
using SetRuns = RangeAssignRangeRunCount<lng>;
auto sr = tree(SetRuns(), a);
sr.apply(0, 3, SetRuns::assign(-5));
sr.allProd().runs;    // = 2
```

```cpp
// Let each element be a function: 2 * x + 1, then x + 3. Apply all of them from left to right.
using SetFunctions = RangeAssignRangeComposite<lng>;
LazySegmentTree<SetFunctions> sf(vector{SetFunctions::leaf(2, 1), SetFunctions::leaf(1, 3)});
sf.allProd().a;    // = 2
sf.allProd().b;    // = 4

// Replace both functions by 3 * x, which gives 9 * x for the two together.
sf.apply(0, 2, SetFunctions::assign(3, 0));
sf.allProd().a;    // = 9

// Replace elements under any operation, here `Mul`. The list 2, 5, 7 becomes 3, 3, 7.
using SetProduct = RangeAssignRangeProduct<Mul<lng>>;
auto sp = tree(SetProduct(), vector<lng>{2, 5, 7});
sp.apply(0, 2, SetProduct::assign(3));
sp.allProd().x;    // = 63
```

```cpp
// Take the bits 1, 0, 0, 1. Flip all of them, and find the longest run of ones.
using Flips = RangeAssignFlip<LongestRun>;
auto fl = tree(Flips(), vector<int>{1, 0, 0, 1});
fl.apply(0, 4, Flips::flip());
fl.allProd().x.best;    // = 2

// Set the last two bits to 1, which gives 0, 1, 1, 1.
fl.apply(2, 4, Flips::assign(true));
fl.allProd().x.best;    // = 3

// Count the pairs in which a 1 stands somewhere left of a 0, before and after flipping all bits.
using Inversions = RangeFlipRangeInversion;
auto in = tree(Inversions(), vector<int>{1, 0, 0, 1});
in.allProd().inv;       // = 2
in.apply(0, 4, Inversions::flip());
in.allProd().inv;       // = 2
```

#### Range Bitwise Operations

```cpp
// Take the list 5, 3, 6. Keep only the bits of 6, which gives 4, 2, 6. Combine all elements.
vector<int> bitsList = {5, 3, 6};
using BitAll = RangeAndOrXorRangeAndOrXor<int>;
auto ba = tree(BitAll(), bitsList);
ba.apply(0, 3, BitAll::andWith(6));
ba.allProd().band;            // = 0
ba.allProd().bor;             // = 6
ba.allProd().bxor;            // = 0

// Find the sum instead. The number 3 says that all values have at most 3 bits.
using BitSum = RangeAndOrXorRangeSum<int, 3>;
auto bs = tree(BitSum(), bitsList);
bs.apply(0, 3, BitSum::andWith(6));
BitSum::sum(bs.allProd());    // = 12
```

```cpp
// Continue with 4, 2, 6. Set the lowest bit, flip the bit of 2, and replace the last element by 7.
bs.apply(0, 3, BitSum::orWith(1));
bs.apply(0, 3, BitSum::xorWith(2));
bs.apply(2, 3, BitSum::assign(7));
BitSum::sum(bs.allProd());    // = 15

// Make the same three changes in the other tree. Its elements are now 7, 1, 7.
ba.apply(0, 3, BitAll::orWith(1));
ba.apply(0, 3, BitAll::xorWith(2));
ba.apply(2, 3, BitAll::assign(7));
ba.allProd().band;            // = 1
```

#### Range GCD and Clamp

```cpp
// Prepare an operation that finds the gcd. The word true below says that you want the lcm too.
using GcdLcm = RangeGcdLcmRangeGcdLcm<lng, true>;
auto gl = tree(GcdLcm(), vector<lng>{12, 18, 30});

// Replace each element x of 12, 18, 30 by gcd(x, 12), which gives 12, 6, 6.
gl.apply(0, 3, GcdLcm::gcdWith(12));
gl.allProd().g;    // = 6
gl.allProd().l;    // = 12

// Replace the first two elements by lcm(x, 4), and the last one by 8. This gives 12, 12, 8.
gl.apply(0, 2, GcdLcm::lcmWith(4));
gl.apply(2, 3, GcdLcm::assign(8));
gl.allProd().g;    // = 4
```

```cpp
// Take the list 2, -3, 4, 1. Add 5, which gives 7, 2, 9, 6. Then make every element at most 8.
using ClampAll = RangeAddChminChmaxRangeMinMax<lng>;
auto ca = tree(ClampAll(), a);
ca.apply(0, 4, ClampAll::add(5));
ca.apply(0, 4, ClampAll::chmin(8));
ca.allProd().mx;    // = 8

// Make every element at least 3, and replace the first one by 4. This gives 4, 3, 8, 6.
ca.apply(0, 4, ClampAll::chmax(3));
ca.apply(0, 1, ClampAll::assign(4));
ca.allProd().mn;    // = 3
```

### Good to Know

- **Missing leaves:** `RangeAddRangeSum` and many others must know how many elements a value stands for. Make every element with `leaf`, because a tree of `n` neutral values stays 0 forever.
- **Too large numbers:** changes are combined before they meet an element. So also the sums and products of the changes must fit the type `T`.
- **Neutral values:** `RangeAddRangeMin`, `RangeAddRangeMax`, and similar operations use the greatest or smallest number of `T` as the neutral value. Your elements must never reach it.
- **Majority:** `MajorityVote` always returns some value. Count how often it occurs, because it may fill less than half of the range.
- **Change order:** `composition(f, g)` applies `g` first and then `f`. In `AffineComposite` and its neighbours, `op(f, g)` applies `f` first.
- **Only maximums:** `MaxSubarray`, `Max2`, and `MaxPlusMatrix` only know the maximum. Store `-x` instead of `x`, and change the sign of the result.
- **Objects:** `Monoid`, `ActedMonoid`, and `TableMonoid` hold functions or a table. Pass such an object to the tree as its last argument, as in `LazySegmentTree t(a, mine)`.
- **Slower assignments:** the function `assign` of `RangeAssignRangeComposite`, `RangeAssignRangeProduct`, and `RangeAssignFlip` makes a change that takes O(log(*n*)^2) in a tree with *n* elements.

### Functions

`T` is the type of the numbers. `S` is the type of the elements that an operation combines, and `F` is the type of a change. `K` is a size that you choose. `M`, `N`, `A`, and `B` are other operations, but in `RangeAndOrXorRangeSum`, `B` is a number of bits. In `m.mapping(f, x)`, `X` is the type of the value `x`.

**Symbols:** *x* is the greatest number that the call gets, for a gcd or an lcm. *m* is the number of elements in the table of `TableMonoid`. *k* is the number of copies in `monoidPow`. *len* is the number of elements to which a tree gives the same change at once. *In calls of* `M` means that one call of a function of `M` counts as one step. *Beside* `M` means that these calls do not count.

**Type:** the paler text under a call is the type of its result. `lng` is a 64-bit integer.

**Time and Memory:** the last column shows time, with memory below it. Both are for one call, and memory does not count the input. *Per call* means for one call of a function of the struct, such as `op`. The memory below it is what the struct and one element take.

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="b8df0aea"><th rowspan="1">Powers</th><td><code>monoidPow&lt;M&gt;(x, k)</code><br><code class="more">M::S</code></td><td><code>k</code> copies of <code>x</code>, combined with the operation <code>M</code><br>The neutral value if <code>k</code> is 0<br>A negative <code>k</code> works only if <code>M</code> has a function <code>inv</code>. Otherwise the program stops</td><td class=time>O(log&nbsp;abs(<i>k</i>)) per call in calls of M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0c3d41e1"><th rowspan="13">Single Values</th><td><code>Sum&lt;T&gt;</code></td><td>Adds elements</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="614fe784" data-bound="O(1); O(1)"><td><code>Sum&lt;T&gt;::inv(x)</code><br><code class="more">S</code></td><td>The number <code>-x</code>, which takes the addition of <code>x</code> back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fa1fcfe3"><td><code>Mul&lt;T&gt;</code></td><td>Multiplies elements</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7ba17c97"><td><code>Min&lt;T&gt;</code></td><td>Takes the smaller element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65ea989b"><td><code>Max&lt;T&gt;</code></td><td>Takes the greater element</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ce774a8f"><td><code>MinMax&lt;T&gt;</code></td><td>Finds the minimum <code>mn</code> and the maximum <code>mx</code> together</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c10c7742" data-bound="O(1); O(1)"><td><code>MinMax&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="47e8c623"><td><code>Gcd&lt;T&gt;</code></td><td>Takes the greatest common divisor of numbers that are at least 0</td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2457c10f"><td><code>Lcm&lt;T&gt;</code></td><td>Takes the least common multiple of numbers that are at least 1<br>Every result must fit the type <code>T</code></td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="394eb65a"><td><code>Xor&lt;T&gt;</code></td><td>Combines the bits of whole numbers with xor</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="50946039" data-bound="O(1); O(1)"><td><code>Xor&lt;T&gt;::inv(x)</code><br><code class="more">S</code></td><td>The number <code>x</code> itself, because a second xor with <code>x</code> takes the first one back</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="42bbe650"><td><code>And&lt;T&gt;</code></td><td>Keeps the bits that all whole numbers have</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7ba744a3"><td><code>Or&lt;T&gt;</code></td><td>Keeps the bits that at least one whole number has</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="874965c1"><th rowspan="10">Extremes with Detail</th><td><code>MinIndex&lt;T&gt;</code><br><code>MaxIndex&lt;T&gt;</code></td><td>Finds the minimum, or the maximum, as <code>x</code> and its position as <code>i</code><br>Of equal elements, the leftmost one counts<br><code>i</code> is -1 in the neutral value</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="37ff8147" data-bound="O(1); O(1)"><td><code>MinIndex&lt;T&gt;::leaf(i, x)</code><br><code>MaxIndex&lt;T&gt;::leaf(i, x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code> at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0060db1d"><td><code>MinCount&lt;T&gt;</code><br><code>MaxCount&lt;T&gt;</code></td><td>Finds the minimum, or the maximum, as <code>x</code> and how often it occurs as <code>cnt</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5750f4a3" data-bound="O(1); O(1)"><td><code>MinCount&lt;T&gt;::leaf(x)</code><br><code>MaxCount&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code>, which occurs once so far</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="32c05026"><td><code>Max2&lt;T&gt;</code></td><td>Finds the greatest value <code>x1</code> and the greatest value <code>x2</code> below it<br><code>c1</code> and <code>c2</code> say how often they occur, and 0 means that there is no such value</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ab3252bc" data-bound="O(1); O(1)"><td><code>Max2&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code>, with no second value yet</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e11daae1"><td><code>TopK&lt;T, K&gt;</code></td><td>Finds the <code>K</code> greatest values <code>x</code>, from the greatest one on<br><code>cnt</code> says how many of them exist<br><span class="more">Use it when equal values count one by one</span><br>For the smallest values, write <code>TopK&lt;T, K, std::greater&lt;T&gt;&gt;</code></td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="6d46a3ff" data-bound="O(K); O(K)"><td><code>TopK&lt;T, K&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code>, as the only one so far</td><td class=time>O(<i>K</i>)<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="9966eb57"><td><code>TopKDistinct&lt;T, U, K&gt;</code></td><td>Finds the <code>K</code> greatest pairs of a value and a key, such as a colour, with different keys<br><code>x</code> holds the pairs from the greatest value on, and <code>cnt</code> says how many of them exist<br><span class="more">Use it when each key may appear only once</span></td><td class=time>O(<i>K</i><sup>2</sup>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="e74948c2" data-bound="O(K); O(K)"><td><code>TopKDistinct&lt;T, U, K&gt;::leaf(x, key)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code> with the key <code>key</code></td><td class=time>O(<i>K</i>)<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="ff323b6a"><th rowspan="12">Sequences</th><td><code>MaxSubarray&lt;T&gt;</code></td><td>Finds the greatest sum <code>best</code> of one or more neighbours<br><code>pre</code> and <code>suf</code> are the greatest sums at the left end and at the right end<br><code>sum</code> is the sum of all elements, and <code>len</code> is their number</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="896a19c5" data-bound="O(1); O(1)"><td><code>MaxSubarray&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the number <code>x</code>, a list with one element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2a9d36ee"><td><code>MaxGain&lt;T&gt;</code></td><td>Finds the greatest difference <code>best</code> between an element and one further left, or 0<br><code>mn</code> is the minimum, and <code>mx</code> is the maximum</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b6fea76a" data-bound="O(1); O(1)"><td><code>MaxGain&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the element <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0135b07b"><td><code>RunCount&lt;T&gt;</code></td><td>Counts the blocks <code>runs</code> of equal neighbours<br><code>first</code> and <code>last</code> are the elements at the two ends</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="04cc961e" data-bound="O(1); O(1)"><td><code>RunCount&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code>, which is one block</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="20bd974c"><td><code>LongestRun</code></td><td>Finds the length <code>best</code> of the longest block of ones in a list of zeros and ones<br><code>pre</code> and <code>suf</code> are the lengths of the blocks of ones at the two ends<br><code>ones</code> is the number of ones, and <code>len</code> is the length of the list</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f15d9fb2" data-bound="O(1); O(1)"><td><code>LongestRun::leaf(bit)</code><br><code class="more">S</code></td><td>The leaf of a one if <code>bit</code> is true, and of a zero otherwise</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="545030f8"><td><code>BracketBalance</code></td><td>Counts the brackets without a partner<br><code>open</code> is the number of <code>(</code> without a partner, and <code>close</code> is the number of <code>)</code><br>All brackets have a partner if both numbers are 0</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="754a4db1" data-bound="O(1); O(1)"><td><code>BracketBalance::leaf(opening)</code><br><code class="more">S</code></td><td>The leaf of <code>(</code> if <code>opening</code> is true, and of <code>)</code> otherwise</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7f61612b"><td><code>MajorityVote&lt;T&gt;</code></td><td>Finds the only value <code>x</code> that can fill more than half of the range<br>If no value fills more than half, <code>x</code> is any value</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="963f2358" data-bound="O(1); O(1)"><td><code>MajorityVote&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the value <code>x</code>, with one vote for it</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c884a185"><th rowspan="24">Functions Under Composition</th><td><code>Assign&lt;T&gt;</code></td><td>Combines functions that keep every value or replace it by a fixed one<br>The later replacement wins</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0ca72434" data-bound="O(1); O(1)"><td><code>Assign&lt;T&gt;::eval(f, x)</code><br><code class="more">T</code></td><td>The fixed value of <code>f</code>, or <code>x</code> if <code>f</code> keeps every value</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="46835915" data-bound="O(1); O(1)"><td><code>Assign&lt;T&gt;::assign(x)</code><br><code class="more">S</code></td><td>The function that replaces every value by <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7cd74d5c"><td><code>AffineComposite&lt;T&gt;</code></td><td>Combines functions <code>a * x + b</code>, each written as <code>{a, b}</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="eb8b5112" data-bound="O(1); O(1)"><td><code>AffineComposite&lt;T&gt;::eval(f, x)</code><br><code class="more">T</code></td><td>The number <code>f.a * x + f.b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="714b536a"><td><code>AddChminChmax&lt;T&gt;</code></td><td>Combines functions that add a number, or that put a limit on a number</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="deac28ac" data-bound="O(1); O(1)"><td><code>AddChminChmax&lt;T&gt;::eval(f, x)</code><br><code class="more">T</code></td><td>The number that <code>f</code> makes of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cbc565ae" data-bound="O(1); O(1)"><td><code>AddChminChmax&lt;T&gt;::add(x)</code><br><code class="more">S</code></td><td>The function that adds <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e4aa9033" data-bound="O(1); O(1)"><td><code>AddChminChmax&lt;T&gt;::chmin(x)</code><br><code class="more">S</code></td><td>The function that takes the smaller one of its argument and <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a1d85d74" data-bound="O(1); O(1)"><td><code>AddChminChmax&lt;T&gt;::chmax(x)</code><br><code class="more">S</code></td><td>The function that takes the greater one of its argument and <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e7602584" data-bound="O(1); O(1)"><td><code>AddChminChmax&lt;T&gt;::assign(x)</code><br><code class="more">S</code></td><td>The function whose result is always <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e1229216"><td><code>BitwiseComposite&lt;T&gt;</code></td><td>Combines functions that change the bits of a whole number</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="304f2524" data-bound="O(1); O(1)"><td><code>BitwiseComposite&lt;T&gt;::eval(f, x)</code><br><code class="more">T</code></td><td>The number with the bits that <code>f</code> makes of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0c97c971" data-bound="O(1); O(1)"><td><code>BitwiseComposite&lt;T&gt;::andWith(x)</code><br><code class="more">S</code></td><td>The function that keeps only the bits of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a9bc5b4b" data-bound="O(1); O(1)"><td><code>BitwiseComposite&lt;T&gt;::orWith(x)</code><br><code class="more">S</code></td><td>The function that sets all bits of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0def4a14" data-bound="O(1); O(1)"><td><code>BitwiseComposite&lt;T&gt;::xorWith(x)</code><br><code class="more">S</code></td><td>The function that flips all bits of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65ca5b47" data-bound="O(1); O(1)"><td><code>BitwiseComposite&lt;T&gt;::assign(x)</code><br><code class="more">S</code></td><td>The function whose result has exactly the bits of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7b045edc"><td><code>AddFloorDivComposite</code></td><td>Combines functions on <code>lng</code> that add a number, or that divide by a number and round down<br>Every number before and after a function must stay between -2^61 and 2^61</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="380e4221" data-bound="O(1); O(1)"><td><code>AddFloorDivComposite::eval(f, x)</code><br><code class="more">lng</code></td><td>The whole number that <code>f</code> makes of <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="26d47031" data-bound="O(1); O(1)"><td><code>AddFloorDivComposite::add(x)</code><br><code class="more">S</code></td><td>The function that adds the whole number <code>x</code>, which may be negative</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4335d2e5" data-bound="O(1); O(1)"><td><code>AddFloorDivComposite::floorDiv(d)</code><br><code class="more">S</code></td><td>The function that divides by <code>d</code> and rounds down<br><code>d</code> must be from 1 to 2^62. Otherwise the program stops at an <code>assert</code><br>So <code>d</code> may be greater than the numbers that the function changes</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="49ed8b4b"><td><code>PermutationComposite&lt;K&gt;</code></td><td>Combines permutations of the numbers 0 to <code>K - 1</code>, each written as a list<br>The permutation <code>f</code> sends <code>i</code> to <code>f[i]</code></td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="54da7ab7" data-bound="O(K); O(K)"><td><code>PermutationComposite&lt;K&gt;::inv(f)</code><br><code class="more">S</code></td><td>The permutation that takes <code>f</code> back</td><td class=time>O(<i>K</i>)<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="e93c0a5b" data-bound="O(1); O(1)"><td><code>PermutationComposite&lt;K&gt;::eval(f, i)</code><br><code class="more">int</code></td><td>The number <code>f[i]</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ea5cc3d5"><th rowspan="3">Matrices and Tables</th><td><code>MatrixProduct&lt;T, K&gt;</code></td><td>Multiplies matrices with <code>K</code> rows and <code>K</code> columns</td><td class=time>O(<i>K</i><sup>3</sup>) per op<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="4f2d340a"><td><code>MaxPlusMatrix&lt;T, K&gt;</code></td><td>Combines matrices of weights: the entry <code>[i][j]</code> is the greatest <code>a[i][k] + b[k][j]</code><br>The entry <code>NONE</code> says that there is no way from <code>i</code> to <code>j</code></td><td class=time>O(<i>K</i><sup>3</sup>) per op<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="03869f08"><td><code>TableMonoid{table, unit}</code></td><td>Combines the numbers <code>a</code> and <code>b</code> to <code>table[a][b]</code>, and keeps the whole table<br><code>unit</code> is the neutral value</td><td class=time>O(1) per call<br><span class="more">O(<i>m</i><sup>2</sup>)</span></td></tr>
<tr data-seen="e1edb16a"><th rowspan="13">Adapters</th><td><code>Monoid{unit, f}</code></td><td>An operation that combines two elements with your function <code>f(x, y)</code><br><code>unit</code> is the neutral value. Write <code>lng(0)</code> instead of <code>0</code> if the elements are <code>lng</code></td><td class=time>O(1) per call beside f<br><span class="more">O(1)</span></td></tr>
<tr data-seen="86f09dd7"><td><code>ActedMonoid{m, noop, act, compose}</code></td><td>The operation <code>m</code>, with your own changes for whole ranges<br><code>act(f, x)</code> changes the element <code>x</code> by <code>f</code>, and <code>noop</code> is the change that does nothing<br><code>compose(f, g)</code> is one change that does <code>g</code> first and then <code>f</code></td><td class=time>O(1) per call beside act and compose<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6780cd0b"><td><code>OptionalMonoid&lt;M&gt;</code></td><td>The operation <code>M</code>, with an empty <code>optional</code> as the neutral value<br><span class="more">Use it when <code>M</code> has no neutral value of its own</span></td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2dfef59"><td><code>PairMonoid&lt;A, B&gt;</code></td><td>Uses the operation <code>A</code> on the first and <code>B</code> on the second part of a pair</td><td class=time>O(1) per call beside A and B<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1ad6900a"><td><code>ArrayMonoid&lt;M, K&gt;</code></td><td>Uses the operation <code>M</code> on each of the <code>K</code> positions of an array</td><td class=time>O(<i>K</i>) per call in calls of M<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="737849a9"><td><code>PrefixFold&lt;M, N&gt; p</code></td><td>Combines the elements of every beginning of a range with <code>M</code>, and all these results with <code>N</code><br><code>best</code> is the final result, and <code>total</code> is the whole range combined with <code>M</code><br>The empty beginning counts too<br><span class="more">Use it with pairs such as <code>Sum</code> and <code>Max</code>, or <code>Sum</code> and <code>Min</code></span></td><td class=time>O(1) per call in calls of M and N<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9b73b2fb" data-bound="O(1); O(1)"><td><code>p.leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the element <code>x</code>, combined with the empty beginning</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4e75ad4f"><td><code>Opposite&lt;M&gt;</code></td><td>The operation <code>M</code> with its two sides swapped<br><span class="more">Use it when the order matters and you read a range from right to left</span></td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9c2ed3ff"><td><code>Reversible&lt;M&gt;</code></td><td>Keeps the range combined from left to right as <code>x</code>, and from right to left as <code>y</code><br><span class="more">Use it in a tree that can reverse ranges</span></td><td class=time>O(1) per call in calls of M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9e042e3d" data-bound="O(1); O(1)"><td><code>Reversible&lt;M&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the element <code>x</code>, which is the same in both directions</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d51d184f" data-bound="O(1); O(1)"><td><code>Reversible&lt;M&gt;::reverse(s)</code><br><code class="more">S</code></td><td>The value <code>s</code> with its two directions swapped</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0de4332a"><td><code>MonoidAction&lt;M&gt; m</code></td><td>Turns the operation <code>M</code> into changes for a <code>DualSegmentTree</code><br><code>composition(f, g)</code> is <code>g</code> combined with <code>f</code>, so the older change stands on the left</td><td class=time>O(1) per call beside M<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9570a241" data-bound="O(1); O(1)" data-type="X"><td><code>m.mapping(f, x)</code><br><code class="more">X</code></td><td>What the change <code>f</code> makes of <code>x</code><br><span class="more">Use it with an <code>M</code> that has the function <code>eval</code>, such as <code>AffineComposite</code></span></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f4f98b15"><th rowspan="17">Range Add</th><td><code>RangeAddRangeSum&lt;T&gt;</code></td><td>Adds a number to a range, and finds the sum <code>sum</code> and the number <code>len</code> of the elements</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5cb1a3b3"><td><code>RangeAddRangeMin&lt;T&gt;</code></td><td>Adds a number to a range, and finds the minimum</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a5560fe5"><td><code>RangeAddRangeMax&lt;T&gt;</code></td><td>Adds a number to a range, and finds the maximum</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="516e475e"><td><code>RangeAddRangeMinIndex&lt;T&gt;</code><br><code>RangeAddRangeMaxIndex&lt;T&gt;</code></td><td>Adds a number to a range, and finds the minimum, or the maximum, and its position<br>The result has the fields <code>x</code> and <code>i</code> of <code>MinIndex</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8ba9a403"><td><code>RangeAddRangeMinCount&lt;T&gt;</code><br><code>RangeAddRangeMaxCount&lt;T&gt;</code></td><td>Adds a number to a range, and finds how often the minimum, or the maximum, occurs<br>The result has the fields <code>x</code> and <code>cnt</code> of <code>MinCount</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="948a2a55"><td><code>RangeAddRangeTopKCount&lt;T, K&gt;</code></td><td>Adds a number to a range, and finds the <code>K</code> greatest different values<br><code>x</code> holds the values, <code>cnt</code> says how often each occurs, and <code>size</code> says how many exist</td><td class=time>O(<i>K</i>) per call<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="53b7ac22"><td><code>RangeArithmeticAddRangeSum&lt;T&gt;</code></td><td>Adds numbers with equal steps, such as 5, 7, 9, to a range, and finds the sum <code>sum</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="45de03b6"><td><code>RangeAddRangeHistoricMax&lt;T&gt;</code></td><td>Adds a number to a range, and finds the maximum <code>x</code><br><code>h</code> is the greatest value that an element of the range has ever had</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7f98146e"><td><code>RangeAddRangeHistoricSum&lt;T&gt;</code></td><td>Adds a number to a range, and finds the sum <code>sum</code><br>Each element also has a history, which starts at 0. <code>h</code> is the sum of the histories</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fa082c31"><td><code>RangeAddAssignRangeMaxHistoricMax&lt;T&gt;</code></td><td>Adds a number to a range or replaces its elements, and finds the maximum <code>x</code><br><code>h</code> is the greatest value that an element of the range has ever had</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="27e6d65c" data-bound="O(1); O(1)"><td><code>RangeAddRangeSum&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMin&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMax&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMinIndex&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMaxIndex&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMinCount&lt;T&gt;::add(x)</code><br><code>RangeAddRangeMaxCount&lt;T&gt;::add(x)</code><br><code>RangeAddRangeTopKCount&lt;T, K&gt;::add(x)</code><br><code>RangeAddRangeHistoricMax&lt;T&gt;::add(x)</code><br><code>RangeAddRangeHistoricSum&lt;T&gt;::add(x)</code><br><code>RangeAddAssignRangeMaxHistoricMax&lt;T&gt;::add(x)</code><br><code class="more">F</code></td><td>The change that adds <code>x</code> to every element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b65ae99f" data-bound="O(1); O(1)"><td><code>RangeAddRangeSum&lt;T&gt;::leaf(x)</code><br><code>RangeAddRangeMinCount&lt;T&gt;::leaf(x)</code><br><code>RangeAddRangeMaxCount&lt;T&gt;::leaf(x)</code><br><code>RangeAddRangeHistoricMax&lt;T&gt;::leaf(x)</code><br><code>RangeAddRangeHistoricSum&lt;T&gt;::leaf(x)</code><br><code>RangeAddAssignRangeMaxHistoricMax&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of an element with the value <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="17dc9d9f" data-bound="O(K); O(K)"><td><code>RangeAddRangeTopKCount&lt;T, K&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of an element with the value <code>x</code>, with space for <code>K</code> values<br>Write <code>leaf(x, w)</code> for an element that counts <code>w</code> times</td><td class=time>O(<i>K</i>)<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="6a304082" data-bound="O(1); O(1)"><td><code>RangeAddRangeMinIndex&lt;T&gt;::leaf(i, x)</code><br><code>RangeAddRangeMaxIndex&lt;T&gt;::leaf(i, x)</code><br><code>RangeArithmeticAddRangeSum&lt;T&gt;::leaf(i, x)</code><br><code class="more">S</code></td><td>The leaf of an element with the value <code>x</code> at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="acc857af" data-bound="O(1); O(1)"><td><code>RangeArithmeticAddRangeSum&lt;T&gt;::progression(l, x, d)</code><br><code class="more">F</code></td><td>The change that adds <code>x</code> at position <code>l</code>, <code>x + d</code> at the next one, and so on<br>Apply it to a range that starts at <code>l</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3fddea9b" data-bound="O(1); O(1)"><td><code>RangeAddRangeHistoricSum&lt;T&gt;::tick()</code><br><code class="more">F</code></td><td>The change that adds the present value of each element to its history</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8833a42e" data-bound="O(1); O(1)"><td><code>RangeAddAssignRangeMaxHistoricMax&lt;T&gt;::assign(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by <code>x</code>, but remembers the values from before</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6b2a6781"><th rowspan="9">Range Affine Maps</th><td><code>RangeAffineRangeSum&lt;T&gt;</code></td><td>Replaces each <code>x</code> of a range by <code>a * x + b</code>, and finds the sum <code>sum</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="211b0298"><td><code>RangeAffineRangeSumSquares&lt;T&gt;</code></td><td>Replaces each <code>x</code> of a range by <code>a * x + b</code>, and finds the sum of the squares <code>sq</code><br><code>sum</code> is the sum, and <code>len</code> is the number of elements</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9b8ae04e"><td><code>RangeAffineRangePowerSums&lt;T, K&gt;</code></td><td>Replaces each <code>x</code> of a range by <code>a * x + b</code>, and finds the sums of the powers 0 to <code>K - 1</code><br>The result <code>s</code> holds the sum of the <code>i</code>-th powers in <code>s[i]</code></td><td class=time>O(<i>K</i><sup>2</sup>) for mapping<br>O(<i>K</i>) for the rest<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="b49ad1dd"><td><code>RangeAffineRangeSumMinMaxIndex&lt;T&gt;</code></td><td>Replaces each <code>x</code> of a range by <code>a * x + b</code>, and finds the sum, the maximum, and the minimum<br><code>mx</code> and <code>mn</code> are the maximum and the minimum, and <code>mxi</code> and <code>mni</code> are their positions<br>Of equal elements, the leftmost one counts</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0f51bb77" data-bound="O(1); O(1)"><td><code>RangeAffineRangeSum&lt;T&gt;::affine(a, b)</code><br><code>RangeAffineRangeSumSquares&lt;T&gt;::affine(a, b)</code><br><code>RangeAffineRangePowerSums&lt;T, K&gt;::affine(a, b)</code><br><code>RangeAffineRangeSumMinMaxIndex&lt;T&gt;::affine(a, b)</code><br><code class="more">F</code></td><td>The change that replaces every <code>x</code> by <code>a * x + b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="47a9d9cf" data-bound="O(1); O(1)"><td><code>RangeAffineRangeSum&lt;T&gt;::leaf(x)</code><br><code>RangeAffineRangeSumSquares&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of a number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b74138d4" data-bound="O(K); O(K)"><td><code>RangeAffineRangePowerSums&lt;T, K&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of a number <code>x</code>, which holds its powers 0 to <code>K - 1</code></td><td class=time>O(<i>K</i>)<br><span class="more">O(<i>K</i>)</span></td></tr>
<tr data-seen="3c1081de" data-bound="O(1); O(1)"><td><code>RangeAffineRangeSumMinMaxIndex&lt;T&gt;::leaf(i, x)</code><br><code class="more">S</code></td><td>The leaf of a number <code>x</code> at position <code>i</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9eb85239"><td><code>RangeLinearRangeSum&lt;T, K&gt;</code></td><td>Multiplies every element of a range by a matrix, and finds the sum of the elements<br>Each element is a list of <code>K</code> numbers, and the change is a matrix with <code>K</code> rows</td><td class=time>O(<i>K</i><sup>3</sup>) for composition<br>O(<i>K</i><sup>2</sup>) for mapping<br>O(<i>K</i>) for the rest<br><span class="more">O(<i>K</i><sup>2</sup>)</span></td></tr>
<tr data-seen="ca15f89c"><th rowspan="16">Range Assignment and Flips</th><td><code>RangeAssignRangeSum&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and finds the sum <code>sum</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cf302995"><td><code>RangeAssignRangeComposite&lt;T&gt;</code></td><td>Replaces the functions <code>a * x + b</code> of a range by one function, and combines a range of them<br>The function that stands further left is applied first</td><td class=time>O(log&nbsp;<i>len</i>) for mapping<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="73bd81d2"><td><code>RangeAssignRangeProduct&lt;M&gt;</code></td><td>Replaces the elements of a range by one value, and combines a range with <code>M</code><br><code>x</code> is the result, and <code>len</code> is the number of elements</td><td class=time>O(log&nbsp;<i>len</i>) for mapping in calls of M<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cafdb405"><td><code>RangeAssignRangeMaxSubarray&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and finds the greatest sum of neighbours<br>The result has the fields of <code>MaxSubarray</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="44fb8130"><td><code>RangeAssignRangeRunCount&lt;T&gt;</code></td><td>Replaces the elements of a range by one value, and counts the blocks of equal neighbours<br>The result has the fields of <code>RunCount</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="82690ae4" data-bound="O(1); O(1)"><td><code>RangeAssignRangeSum&lt;T&gt;::assign(x)</code><br><code>RangeAssignRangeProduct&lt;M&gt;::assign(x)</code><br><code>RangeAssignRangeMaxSubarray&lt;T&gt;::assign(x)</code><br><code>RangeAssignRangeRunCount&lt;T&gt;::assign(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c22ffdcf" data-bound="O(1); O(1)"><td><code>RangeAssignRangeSum&lt;T&gt;::leaf(x)</code><br><code>RangeAssignRangeProduct&lt;M&gt;::leaf(x)</code><br><code>RangeAssignRangeMaxSubarray&lt;T&gt;::leaf(x)</code><br><code>RangeAssignRangeRunCount&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of an element <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="724b3690" data-bound="O(1); O(1)"><td><code>RangeAssignRangeComposite&lt;T&gt;::assign(a, b)</code><br><code class="more">F</code></td><td>The change that replaces every function by <code>a * x + b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1b54c385" data-bound="O(1); O(1)"><td><code>RangeAssignRangeComposite&lt;T&gt;::leaf(a, b)</code><br><code class="more">S</code></td><td>The leaf of the function <code>a * x + b</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="63ea8703"><td><code>RangeAssignFlip&lt;M&gt;</code></td><td>Sets or flips the bits of a range, and combines a range with <code>M</code><br><code>x</code> is the result, and <code>y</code> is the result for the flipped bits<br><span class="more">Use it with an operation on bits, such as <code>LongestRun</code> or <code>RunCount&lt;bool&gt;</code></span></td><td class=time>O(log&nbsp;<i>len</i>) for an assigning mapping in calls of M<br>O(1) for the rest<br><span class="more">O(1)</span></td></tr>
<tr data-seen="16b7aca9" data-bound="O(1); O(1)"><td><code>RangeAssignFlip&lt;M&gt;::leaf(bit)</code><br><code class="more">S</code></td><td>The leaf of the bit <code>bit</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9e3e0b7f" data-bound="O(1); O(1)"><td><code>RangeAssignFlip&lt;M&gt;::assign(bit)</code><br><code class="more">F</code></td><td>The change that sets every bit to <code>bit</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="ba8006e7" data-bound="O(1); O(1)"><td><code>RangeAssignFlip&lt;M&gt;::flip()</code><br><code class="more">F</code></td><td>The change that flips every bit of a range</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2830814d"><td><code>RangeFlipRangeInversion</code></td><td>Flips the bits of a range, and counts the pairs <code>inv</code> of a 1 and a 0 further right<br><code>zero</code> and <code>one</code> say how many zeros and ones the range has</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5f9d0c69" data-bound="O(1); O(1)"><td><code>RangeFlipRangeInversion::leaf(bit)</code><br><code class="more">S</code></td><td>The leaf of a 1 if <code>bit</code> is true, and of a 0 otherwise</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="24a4018e" data-bound="O(1); O(1)"><td><code>RangeFlipRangeInversion::flip()</code><br><code class="more">F</code></td><td>The change that turns every 0 into 1 and every 1 into 0</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="2efd48bf"><th rowspan="9">Range Bitwise Operations</th><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;</code></td><td>Changes the bits of a range, and combines a range with and, or, and xor<br><code>band</code>, <code>bor</code>, and <code>bxor</code> are the three results</td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a2539d68"><td><code>RangeAndOrXorRangeSum&lt;T, B&gt;</code></td><td>Changes the bits of a range of numbers from 0 to 2^<code>B</code> - 1, and finds the sum<br>Each node of the tree stores <code>B + 1</code> numbers, so do not choose <code>B</code> greater than needed</td><td class=time>O(<i>B</i>) per call<br><span class="more">O(<i>B</i>)</span></td></tr>
<tr data-seen="389344e3" data-bound="O(B); O(1)"><td><code>RangeAndOrXorRangeSum&lt;T, B&gt;::sum(s)</code><br><code class="more">T</code></td><td>The sum of the elements that <code>s</code> stands for</td><td class=time>O(<i>B</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="cd887612" data-bound="O(1); O(1)"><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the whole number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="9c1b7339" data-bound="O(B); O(B)"><td><code>RangeAndOrXorRangeSum&lt;T, B&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of the whole number <code>x</code>, which holds its <code>B</code> bits</td><td class=time>O(<i>B</i>)<br><span class="more">O(<i>B</i>)</span></td></tr>
<tr data-seen="b5dfb1fa" data-bound="O(1); O(1)"><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;::andWith(x)</code><br><code>RangeAndOrXorRangeSum&lt;T, B&gt;::andWith(x)</code><br><code class="more">F</code></td><td>The change that keeps only the bits of <code>x</code> in every element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="17f541bf" data-bound="O(1); O(1)"><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;::orWith(x)</code><br><code>RangeAndOrXorRangeSum&lt;T, B&gt;::orWith(x)</code><br><code class="more">F</code></td><td>The change that sets all bits of <code>x</code> in every element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c8c80cba" data-bound="O(1); O(1)"><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;::xorWith(x)</code><br><code>RangeAndOrXorRangeSum&lt;T, B&gt;::xorWith(x)</code><br><code class="more">F</code></td><td>The change that flips all bits of <code>x</code> in every element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e25e54f2" data-bound="O(1); O(1)"><td><code>RangeAndOrXorRangeAndOrXor&lt;T&gt;::assign(x)</code><br><code>RangeAndOrXorRangeSum&lt;T, B&gt;::assign(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by the whole number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e4ec1ab9"><th rowspan="9">Range GCD and Clamp</th><td><code>RangeGcdLcmRangeGcdLcm&lt;T, LCM&gt;</code></td><td>Changes every element by a gcd or an lcm, and finds the gcd <code>g</code> of a range<br><code>l</code> is the lcm if you write <code>true</code> for <code>LCM</code>. Otherwise it is always 0<br>All numbers must be at least 0, and every lcm must fit the type <code>T</code></td><td class=time>O(log&nbsp;<i>x</i>) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e7c30d85" data-bound="O(1); O(1)"><td><code>RangeGcdLcmRangeGcdLcm&lt;T, LCM&gt;::gcdWith(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by its gcd with <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="a7ddb0e2" data-bound="O(1); O(1)"><td><code>RangeGcdLcmRangeGcdLcm&lt;T, LCM&gt;::lcmWith(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by its lcm with <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c2fdfa65"><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;</code></td><td>Adds numbers and sets limits on a range, and finds the minimum <code>mn</code> and the maximum <code>mx</code></td><td class=time>O(1) per call<br><span class="more">O(1)</span></td></tr>
<tr data-seen="40acf0ea" data-bound="O(1); O(1)"><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;::add(x)</code><br><code class="more">F</code></td><td>The change that adds the number <code>x</code> to every element</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="45375d35" data-bound="O(1); O(1)"><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;::chmin(x)</code><br><code class="more">F</code></td><td>The change that replaces every element greater than <code>x</code> by <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="7fab0259" data-bound="O(1); O(1)"><td><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;::chmax(x)</code><br><code class="more">F</code></td><td>The change that replaces every element less than <code>x</code> by <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bd249aa0" data-bound="O(1); O(1)"><td><code>RangeGcdLcmRangeGcdLcm&lt;T, LCM&gt;::assign(x)</code><br><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;::assign(x)</code><br><code class="more">F</code></td><td>The change that replaces every element by the number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="306f2945" data-bound="O(1); O(1)"><td><code>RangeGcdLcmRangeGcdLcm&lt;T, LCM&gt;::leaf(x)</code><br><code>RangeAddChminChmaxRangeMinMax&lt;T&gt;::leaf(x)</code><br><code class="more">S</code></td><td>The leaf of an element that is the number <code>x</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Copying by Hand

You only need this if you cannot run `grab`.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers behind a name are its first and last line.
3. "In `monoid_detail`" means that the pieces go inside that namespace. Write the namespace around them yourself, as shown below.
4. Paste every piece only once, even if two functions need it.

```cpp
namespace monoid_detail {
    // Paste highest and lowest here.
} // namespace monoid_detail
```

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><td><code>Sum</code><br><code>Xor</code><br><code>MinIndex</code><br><code>MinCount</code><br><code>Max2</code><br><code>TopK</code><br><code>TopKDistinct</code><br><code>MaxSubarray</code><br><code>MaxGain</code><br><code>RunCount</code><br><code>LongestRun</code><br><code>BracketBalance</code><br><code>MajorityVote</code><br><code>Assign</code><br><code>AffineComposite</code><br><code>AddChminChmax</code><br><code>BitwiseComposite</code><br><code>AddFloorDivComposite</code><br><code>PermutationComposite</code><br><code>TableMonoid</code><br><code>Monoid</code><br><code>ActedMonoid</code><br><code>PrefixFold</code><br><code>Reversible</code><br><code>MonoidAction</code><br><code>RangeAddRangeTopKCount</code><br><code>RangeArithmeticAddRangeSum</code><br><code>RangeAddRangeHistoricMax</code><br><code>RangeAddRangeHistoricSum</code><br><code>RangeFlipRangeInversion</code><br><code>RangeGcdLcmRangeGcdLcm</code></td><td><ol><li><code>Sum</code> <span class="more">50–56</span> or <code>Xor</code> <span class="more">115–121</span> or <code>MinIndex</code> <span class="more">146–153</span> or <code>MinCount</code> <span class="more">158–168</span> or <code>Max2</code> <span class="more">172–186</span> or <code>TopK</code> <span class="more">190–203</span> or <code>TopKDistinct</code> <span class="more">207–222</span> or <code>MaxSubarray</code> <span class="more">229–240</span> or <code>MaxGain</code> <span class="more">244–254</span> or <code>RunCount</code> <span class="more">257–267</span> or <code>LongestRun</code> <span class="more">270–278</span> or <code>BracketBalance</code> <span class="more">281–289</span> or <code>MajorityVote</code> <span class="more">293–301</span> or <code>Assign</code> <span class="more">308–316</span> or <code>AffineComposite</code> <span class="more">320–327</span> or <code>AddChminChmax</code> <span class="more">331–345</span> or <code>BitwiseComposite</code> <span class="more">349–360</span> or <code>AddFloorDivComposite</code> <span class="more">364–377</span> or <code>PermutationComposite</code> <span class="more">381–395</span> or <code>TableMonoid</code> <span class="more">442–448</span> or <code>Monoid</code> <span class="more">455–462</span> or <code>ActedMonoid</code> <span class="more">466–476</span> or <code>PrefixFold</code> <span class="more">513–522</span> or <code>Reversible</code> <span class="more">533–543</span> or <code>MonoidAction</code> <span class="more">547–554</span> or <code>RangeAddRangeTopKCount</code> <span class="more">623–645</span> or <code>RangeArithmeticAddRangeSum</code> <span class="more">649–662</span> or <code>RangeAddRangeHistoricMax</code> <span class="more">666–680</span> or <code>RangeAddRangeHistoricSum</code> <span class="more">684–698</span> or <code>RangeFlipRangeInversion</code> <span class="more">926–938</span> or <code>RangeGcdLcmRangeGcdLcm</code> <span class="more">1008–1028</span></li></ol></td></tr>
<tr><td><code>MinMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">7–10</span>, <code>lowest</code> <span class="more">13–16</span></li><li><code>MinMax</code> <span class="more">87–93</span></li></ol></td></tr>
<tr><td><code>MaxIndex</code><br><code>RangeAddRangeMinIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">146–153</span></li><li><code>MaxIndex</code> <span class="more">154</span> or <code>RangeAddRangeMinIndex</code> <span class="more">597–605</span></li></ol></td></tr>
<tr><td><code>MaxCount</code><br><code>RangeAddRangeMinCount</code></td><td><ol><li><code>MinCount</code> <span class="more">158–168</span></li><li><code>MaxCount</code> <span class="more">169</span> or <code>RangeAddRangeMinCount</code> <span class="more">610–618</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeSum</code><br><code>RangeAssignRangeSum</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">7–10</span>, <code>lowest</code> <span class="more">13–16</span>, <code>SumLen</code> <span class="more">18–24</span>, <code>monoidPow</code> <span class="more">28–37</span></li><li><code>RangeAddRangeSum</code> <span class="more">561–569</span> or <code>RangeAssignRangeSum</code> <span class="more">835–843</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMin</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">7–10</span></li><li><code>Min</code> <span class="more">69–74</span></li><li><code>RangeAddRangeMin</code> <span class="more">573–581</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>lowest</code> <span class="more">13–16</span></li><li><code>Max</code> <span class="more">78–83</span></li><li><code>RangeAddRangeMax</code> <span class="more">585–593</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMaxIndex</code></td><td><ol><li><code>MinIndex</code> <span class="more">146–153</span>, <code>RangeAddRangeMinIndex</code> <span class="more">597–605</span></li><li><code>RangeAddRangeMaxIndex</code> <span class="more">606</span></li></ol></td></tr>
<tr><td><code>RangeAddRangeMaxCount</code></td><td><ol><li><code>MinCount</code> <span class="more">158–168</span>, <code>RangeAddRangeMinCount</code> <span class="more">610–618</span></li><li><code>RangeAddRangeMaxCount</code> <span class="more">619</span></li></ol></td></tr>
<tr><td><code>RangeAddAssignRangeMaxHistoricMax</code></td><td><ol><li><code>RangeAddRangeHistoricMax</code> <span class="more">666–680</span></li><li><code>RangeAddAssignRangeMaxHistoricMax</code> <span class="more">702–716</span></li></ol></td></tr>
<tr><td><code>RangeAffineRangeSum</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">7–10</span>, <code>lowest</code> <span class="more">13–16</span>, <code>SumLen</code> <span class="more">18–24</span>, <code>monoidPow</code> <span class="more">28–37</span></li><li><code>AffineComposite</code> <span class="more">320–327</span></li><li><code>RangeAffineRangeSum</code> <span class="more">723–731</span></li></ol></td></tr>
<tr><td><code>RangeAffineRangeSumSquares</code><br><code>RangeAffineRangePowerSums</code><br><code>RangeAffineRangeSumMinMaxIndex</code></td><td><ol><li><code>AffineComposite</code> <span class="more">320–327</span></li><li><code>RangeAffineRangeSumSquares</code> <span class="more">735–748</span> or <code>RangeAffineRangePowerSums</code> <span class="more">752–779</span> or <code>RangeAffineRangeSumMinMaxIndex</code> <span class="more">783–808</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeComposite</code><br><code>RangeAssignFlip</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">28–37</span></li><li><code>monoidPow</code> <span class="more">43</span></li><li><code>RangeAssignRangeComposite</code> <span class="more">847–860</span> or <code>RangeAssignFlip</code> <span class="more">905–923</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeProduct</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">28–37</span></li><li><code>monoidPow</code> <span class="more">43</span>, <code>Assign</code> <span class="more">308–316</span></li><li><code>RangeAssignRangeProduct</code> <span class="more">863–875</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeMaxSubarray</code></td><td><ol><li><code>MaxSubarray</code> <span class="more">229–240</span></li><li><code>RangeAssignRangeMaxSubarray</code> <span class="more">879–890</span></li></ol></td></tr>
<tr><td><code>RangeAssignRangeRunCount</code></td><td><ol><li><code>RunCount</code> <span class="more">257–267</span></li><li><code>RangeAssignRangeRunCount</code> <span class="more">893–901</span></li></ol></td></tr>
<tr><td><code>monoidPow</code></td><td><ol><li>In <code>monoid_detail</code>: <code>monoidPow</code> <span class="more">28–37</span></li><li><code>monoidPow</code> <span class="more">43</span></li></ol></td></tr>
<tr><td><code>RangeAndOrXorRangeAndOrXor</code><br><code>RangeAndOrXorRangeSum</code></td><td><ol><li><code>BitwiseComposite</code> <span class="more">349–360</span></li><li><code>RangeAndOrXorRangeAndOrXor</code> <span class="more">945–967</span> or <code>RangeAndOrXorRangeSum</code> <span class="more">971–1001</span></li></ol></td></tr>
<tr><td><code>RangeAddChminChmaxRangeMinMax</code></td><td><ol><li>In <code>monoid_detail</code>: <code>highest</code> <span class="more">7–10</span>, <code>lowest</code> <span class="more">13–16</span></li><li><code>MinMax</code> <span class="more">87–93</span>, <code>AddChminChmax</code> <span class="more">331–345</span></li><li><code>RangeAddChminChmaxRangeMinMax</code> <span class="more">1032–1044</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS05. The header replaces the unchanged extractions `MonAlg`/`MonBin`/`MonGcd`/`MonSar`/`MonSet` (`OLD/algorithms.cpp:937–1316`) with presets, adapters and acted presets for the monoid rule of `03-cpp.md` (API Contracts).

- The groups and their order, from single values to actions, are a user decision of 2026-12-23. The header's labels name them, and the inventory row and the parts below keep the same order. A new preset joins its group.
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

### Numeric Types

- `T` may be narrower than `int`: every result is converted back to `T`, while a product or a sum of products is computed on `int` and must fit it.
- Actions are composed before they meet a value, so every composition must fit `T` beside the values: the sum of adds a node can collect, the product and the offset of affine maps. `AddChminChmax` keeps its sum in `common_type_t<T, lng>`, so on `int` it is bounded by `lng` alone.

### Actions

- Every preset but `RangeLinearRangeSum` has action builders; `F` is listed by meaning.
- The sum family shares `monoid_detail::SumLen<T>` (`{sum, len}`).
- A preset marked "on `X`" reuses plain preset `X`'s `S`, `op`, `e` and `leaf`, and composition reuses `AffineComposite`, `AddChminChmax`, `BitwiseComposite` or `MatrixProduct` where `F` is theirs.

### monoidPow

- **Input:** A group (a monoid with `inv`) takes any `k`, `LLONG_MIN` included: the inverse is raised to `abs(k)`. The type `M` comes from the argument `m` or is written out, `monoidPow<Mul<mint>>(x, k)`.
- **Result:** `monoidPow(x, k, m = {})` is `x` combined `k` times under `m.op`, `e()` for `k = 0`, in at most `2 * bit_width(abs(k))` calls of `op`; no intermediate holds more than `abs(k)` factors, so a value that fits for `abs(k)` never overflows on the way.
- **No Answer:** Without `inv`, `k < 0` is asserted against, and with `NDEBUG` returns the power `abs(k)`.
- **Uses:** It is a free function by user decision 2026-12-22 (`03-cpp.md`, API Contracts), defined in `monoid_detail`.

### Sum, Mul, Min, Max, MinMax, Gcd, Lcm, Xor, And, Or

- **Input:**
  - `Sum<T>`, `Mul<T>`: ring or modular `T`; `Sum::inv` is negation.
  - `Min<T>`, `Max<T>`: `T` with numeric limits; infinite values allowed.
  - `MinMax<T>`: as `Min`/`Max`.
  - `Gcd<T>`, `Lcm<T>`: values `>= 0` (gcd) and `>= 1` with every lcm fitting `T` (lcm); `gcd(0, x) = abs(x)` breaks the identity on negative values.
  - `Xor<T>`, `And<T>`, `Or<T>`: integral `T`; `Xor::inv` is the identity map.
- **Fields:**
  - `Sum<T>`, `Mul<T>`: `S` is `T`, the identity is `T(0)`, `T(1)`.
  - `Min<T>`, `Max<T>`: `S` is `T`, the identity is numeric max, lowest; `inf`, `-inf` where `T` has infinities.
  - `MinMax<T>`: `S` is `{mn, mx}`, the identity is `mn > mx`.
  - `Gcd<T>`, `Lcm<T>`: `S` is `T`, the identity is `0`, `1`.
  - `Xor<T>`, `And<T>`, `Or<T>`: `S` is `T`, the identity is `0`, all ones, `0`.

### MinIndex, MaxIndex, MinCount, MaxCount, Max2, TopK, TopKDistinct

- **Result:**
  - `MinIndex<T, Less>`, `MaxIndex<T>`: leftmost extreme under `Less`; `leaf(i, x)`.
  - `MinCount<T, Less>`, `MaxCount<T>`: extreme and its multiplicity.
  - `Max2<T>`: two largest distinct values with multiplicities (count 0 marks absence); the smallest two are `Max2` on negated values.
  - `TopK<T, K, Less>`: the `K` largest values under `Less` in descending order, duplicates kept, the first `cnt` present; `std::greater<T>` gives the `K` smallest, `T = pair<value, index>` the positions; `leaf(x)`; `O(K)` per `op` (user decision of the 2026-12-11 restructure discussion).
  - `TopKDistinct<T, U, K, Less>`: the best value of each of the `K` best keys, as pairs in descending order of value; equal values stand left to right, so `op` commutes only up to ties; `leaf(x, key)`; `O(K^2)` per `op`.
- **Fields:**
  - `MinIndex<T, Less>`, `MaxIndex<T>`: `S` is `{x, i}`, the identity is `i = -1`.
  - `MinCount<T, Less>`, `MaxCount<T>`: `S` is `{x, cnt}`, the identity is `cnt = 0`.
  - `Max2<T>`: `S` is `{x1, c1, x2, c2}`, the identity is counts `0`.
  - `TopK<T, K, Less>`: `S` is `{x[K], cnt}`, the identity is `cnt = 0`.
  - `TopKDistinct<T, U, K, Less>`: `S` is `{(x, key)[K], cnt}`, the identity is `cnt = 0`.
- **Why It Works:**
  - `Max2` keeps the top two distinct values of the multiset union.
  - `TopK` merges two sorted lists stably; `TopKDistinct` drops a pair whose key is already there, whose value is then no smaller. Truncation loses nothing: an element outside the best `K` of a part is outside those of the whole.

### MaxSubarray, MaxGain, RunCount, LongestRun, BracketBalance, MajorityVote

- **Input:**
  - `MaxGain<T>`: differences fit `T`.
  - `LongestRun`: 0/1 sequences.
- **Result:**
  - `MaxSubarray<T>`: best nonempty subarray, prefix and suffix; minimum subarray on negated values.
  - `MaxGain<T>`: `best = max a[j] - a[i]` over `i <= j` (0 for one element).
  - `RunCount<T>`: maximal blocks of equal values, with the end values (blocks of ones in a 0/1 sequence are `(runs + first + last) / 2`).
  - `LongestRun`: ones and the longest prefix, suffix and overall runs of ones.
  - `BracketBalance`: unmatched `(` and `)`; balanced iff both are 0, and `len - open - close` characters match.
  - `MajorityVote<T>`: Boyer–Moore candidate. `op` is not associative: every bracketing returns the strict majority of the range when one exists and an arbitrary value otherwise, so the caller verifies the candidate's count (for example with per-value position lists). The only preset outside the associativity contract, adopted by user decision.
- **Fields:**
  - `MaxSubarray<T>`: `S` is `{sum, pre, suf, best, len}`, the identity is `len = 0`.
  - `MaxGain<T>`: `S` is `{mn, mx, best}`, the identity is `mn > mx`.
  - `RunCount<T>`: `S` is `{first, last, runs}`, the identity is `runs = 0`.
  - `LongestRun`: `S` is `{len, ones, pre, suf, best}`, the identity is all `0`.
  - `BracketBalance`: `S` is `{open, close}`, the identity is `{0, 0}`.
  - `MajorityVote<T>`: `S` is `{x, cnt}`, the identity is `cnt = 0`.
- **Why It Works:**
  - `RunCount` subtracts one block when the boundary values match; `BracketBalance` matches `min(a.open, b.close)` pairs across the boundary; `MaxGain` adds the cross term `b.mx - a.mn`.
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

### MatrixProduct, MaxPlusMatrix, TableMonoid

- **Input:**
  - `MatrixProduct<T, K>`: ring `T`; `op(a, b) = a * b` in `O(K^3)`.
  - `MaxPlusMatrix<T, K>`: `(max, +)` product for segment-tree DP; numeric lowest means no entry; finite sums fit `T` and stay above it; min-plus on negated entries.
  - `TableMonoid`: elements of a finite monoid by index, `op(a, b) = table[a][b]`; built as `TableMonoid{table, unit}`; the table is associative and `unit` its identity.
- **Fields:**
  - `MatrixProduct<T, K>`: `S` is `array<array<T, K>, K>`, the identity is identity matrix.
  - `MaxPlusMatrix<T, K>`: `S` is `array<array<T, K>, K>`, the identity is `0` diagonal, lowest elsewhere.
  - `TableMonoid`: `S` is `int`, the identity is `unit`.

### Monoid, ActedMonoid, OptionalMonoid, PairMonoid, ArrayMonoid, PrefixFold, Opposite, Reversible, MonoidAction

- **Input:** how each is written:
  - `Monoid<T, Op>`: `Monoid{unit, f}` (CTAD; write `lng(0)`, not `0`, so `T` matches the tree's values).
  - `ActedMonoid<M, U, Map, Comp>`: `ActedMonoid{m, noop, act, compose}`.
  - `OptionalMonoid<M>`: `OptionalMonoid<M>{}` or `OptionalMonoid{m}`.
  - `PairMonoid<A, B>`: `PairMonoid<A, B>{}` or `PairMonoid{a, b}`.
  - `ArrayMonoid<M, K>`: `ArrayMonoid<M, K>{}`.
  - `PrefixFold<M, N>`: `PrefixFold<M, N>{}` or `PrefixFold{m, k}`, `leaf(x)`.
  - `Opposite<M>`: `Opposite<M>{}` or `Opposite{m}`.
  - `Reversible<M>`: `Reversible<M>{}`.
  - `MonoidAction<M>`: `MonoidAction<M>{}` or `MonoidAction{m}`.
- **Result:** what it gives:
  - `Monoid<T, Op>`: `op = f`, `e = unit`; `f` associative with identity `unit`; capturing lambdas carry runtime state.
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

### RangeAddRangeSum, RangeAddRangeMin, RangeAddRangeMax, RangeAddRangeMinIndex, RangeAddRangeMaxIndex, RangeAddRangeMinCount, RangeAddRangeMaxCount, RangeAddRangeTopKCount, RangeArithmeticAddRangeSum, RangeAddRangeHistoricMax, RangeAddRangeHistoricSum, RangeAddAssignRangeMaxHistoricMax

- **Input:**
  - `RangeAddRangeSum<T>`: commutative ring `T`; `len` is a `T` so the dynamic tree can hold 2^62 points; a leaf may carry a weight as `len` (weighted range add).
  - `RangeAddRangeMin<T>`, `RangeAddRangeMax<T>`: values stay strictly inside the identity sentinel.
  - `RangeArithmeticAddRangeSum<T>`: `leaf(i, x)`.
- **Result:**
  - `RangeAddRangeMinIndex<T, Less>`, `RangeAddRangeMaxIndex<T>`: leftmost extreme.
  - `RangeAddRangeMinCount<T, Less>`, `RangeAddRangeMaxCount<T>`: extreme and multiplicity (rectangle-union sweeps, count of zeros).
  - `RangeAddRangeTopKCount<T, K>`: the `K` largest distinct values with their total weights, descending, the first `size` present; `leaf(x, w = 1)`; `O(K)` per call; `K = 1` is `RangeAddRangeMaxCount`.
  - `RangeAddRangeHistoricMax<T>`: `x` the maximum, `h` the largest value any element of the range has held since its `leaf`, its first value included; a point `set` starts a new history.
  - `RangeAddRangeHistoricSum<T>`: `tick()` adds each covered value to its history, on any range; histories start at 0, so LOJ 193, whose history starts at the array, ticks once after the build.
  - `RangeAddAssignRangeMaxHistoricMax<T>`: Luogu P4314; the maximum of values held after each action.
- **Fields:**
  - `RangeAddRangeSum<T>`: `S` is `SumLen`, `F` is add (`add`).
  - `RangeAddRangeMin<T>`, `RangeAddRangeMax<T>`: `S` is on `Min`, `Max`, `F` is add (`add`).
  - `RangeAddRangeMinIndex<T, Less>`, `RangeAddRangeMaxIndex<T>`: `S` is on `MinIndex`, `MaxIndex`, `F` is add (`add`).
  - `RangeAddRangeMinCount<T, Less>`, `RangeAddRangeMaxCount<T>`: `S` is on `MinCount`, `MaxCount`, `F` is add (`add`).
  - `RangeAddRangeTopKCount<T, K>`: `S` is `{x[K], cnt[K], size}`, `F` is add (`add`).
  - `RangeArithmeticAddRangeSum<T>`: `S` is `{sum, len, idx}`, `F` is `{b, d}` adds `b + d i` (`progression(l, a, d)` adds `a + d (i - l)`).
  - `RangeAddRangeHistoricMax<T>`: `S` is `{x, h}`, `F` is add (`add`).
  - `RangeAddRangeHistoricSum<T>`: `S` is `{sum, h, len}`, `F` is add (`add`), record (`tick`).
  - `RangeAddAssignRangeMaxHistoricMax<T>`: `S` is on `RangeAddRangeHistoricMax`, `F` is add, assign (`add`, `assign`).
- **Why It Works:**
  - Historic maximum: `up` is the largest prefix sum of the pending adds, the empty one included, so the history of a value `x` gains `x + up`. With assignments, `up` covers the adds before the first assignment and `top` every value held from it on. `h >= x` always holds, so the identity action changes nothing.
  - Historic sum: one add or tick maps `(x, h)` linearly, and `(t, b, c)` composes to `(t1 + t2, b1 + b2, c1 + c2 + t2 * b1)`.

### RangeAffineRangeSum, RangeAffineRangeSumSquares, RangeAffineRangePowerSums, RangeAffineRangeSumMinMaxIndex, RangeLinearRangeSum

- **Input:**
  - `RangeLinearRangeSum<T, K>`: commutative ring `T`; covers sums of products under two adds (`K = 4` over `(1, a, b, ab)`), Fibonacci values under exponent add, power sums under add or assignment and weighted sums; mapping `O(K^2)`, composition `O(K^3)`.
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

### RangeAssignRangeSum, RangeAssignRangeComposite, RangeAssignRangeProduct, RangeAssignRangeMaxSubarray, RangeAssignRangeRunCount, RangeAssignFlip, RangeFlipRangeInversion

- **Input:**
  - `RangeFlipRangeInversion`, `RangeAssignFlip<M>`: 0/1 sequences.
- **Result:**
  - `RangeAssignRangeSum<T>`: newer assignment wins.
  - `RangeAssignRangeComposite<T>`: `op(p, q)` applies `p` first; `mapping` powers the assigned map by squaring only while bits of `len` remain, so a range assignment costs `O(log(n)^2)`; `leaf(a, b)`.
  - `RangeAssignRangeProduct<M>`: range assignment under any monoid `M`, stored as `m`; `mapping` calls `monoidPow`, so a range assignment costs `O(log(n)^2)` calls of `M`.
  - `RangeAssignRangeRunCount<T>`: range painting with block counts (SDOI2011 coloring).
  - `RangeFlipRangeInversion`: inversions count a one before a zero; `leaf(bit)` (AtCoder practice2 L).
  - `RangeAssignFlip<M>`: `RangeAssignFlip<M>{}`, `leaf(bit)`, `assign(bit)`, `flip()`. Acted monoid: `S {x, y, len}` keeps `M`'s fold of the bits and of their complement; `F {assign, flip}` sets every bit to `assign` (unless `-1`), then flips; `M` needs a static `leaf(bit)`; an assigning mapping costs `O(log(len))` calls of `M` (power by squaring), so a range assignment is `O(log(n)^2)`.
- **Fields:**
  - `RangeAssignRangeSum<T>`: `S` is `SumLen`, `F` is `{assign, x}` (`assign`).
  - `RangeAssignRangeComposite<T>`: `S` is `{a, b, len}`, `F` is `{assign, a, b}` (`assign`).
  - `RangeAssignRangeProduct<M>`: `S` is `{x, len}`, `F` is `Assign<M::S>` (`assign`).
  - `RangeAssignRangeMaxSubarray<T>`: `S` is on `MaxSubarray`, `F` is `{assign, x}` (`assign`).
  - `RangeAssignRangeRunCount<T>`: `S` is on `RunCount`, `F` is `{assign, x}` (`assign`).
  - `RangeFlipRangeInversion`: `S` is `{zero, one, inv}` (`lng`), `F` is flip (`flip`).
- **Cost:**
  - Beside `O(log(n))` calls: an assignment of `RangeAssignRangeComposite`, `RangeAssignRangeProduct` or an assigning `RangeAssignFlip` costs `O(log(n)^2)`.
- **Why It Works:**
  - Flip swaps zeros and ones and replaces inversions by `zero * one - inv`; `RangeAssignFlip` keeps both folds, so flip swaps them and an assignment builds `leaf(bit)^len` by squaring.

### RangeAndOrXorRangeAndOrXor, RangeAndOrXorRangeSum

- **Input:**
  - `RangeAndOrXorRangeSum<T = ulng, B>`: values in `[0, 2^B)`; per-bit counts make and/or/xor/assign exact on the sum, `O(B)` per call; `sum(s)` is the range sum modulo `2^w` for unsigned `T`; a node holds `B + 1` counters (520 bytes at the default `B = 64`, so a lazy tree over 2^18 points needs about 270 MB: pick `B` from the value range).
- **Result:**
  - `RangeAndOrXorRangeAndOrXor<T = ulng>`: exact per-bit case split; `len` parity handles xor.
- **Fields:**
  - `RangeAndOrXorRangeAndOrXor<T = ulng>`: `S` is `{band, bor, bxor, len}`, `F` is `BitwiseComposite` (`andWith`, `orWith`, `xorWith`, `assign`).
  - `RangeAndOrXorRangeSum<T = ulng, B>`: `S` is `{cnt[B], len}`, `F` is `BitwiseComposite` (same builders).
- **Cost:**
  - Beside `O(log(n))` calls: `RangeAndOrXorRangeSum` costs `O(B)` a node.
- **Why It Works:**
  - The bitwise case split and the per-bit counts are those of `BitwiseComposite` above.

### RangeGcdLcmRangeGcdLcm, RangeAddChminChmaxRangeMinMax

- **Input:**
  - `RangeGcdLcmRangeGcdLcm<T, LCM = false>`: values `>= 0`; `l` is kept only when `LCM`, and every lcm of applied operands must fit `T`.
- **Result:**
  - `RangeAddChminChmaxRangeMinMax<T>`: the clamp map is monotone, so it maps min to min and max to max exactly (range sum under chmin needs beats, row 14).
- **Fields:**
  - `RangeGcdLcmRangeGcdLcm<T, LCM = false>`: `S` is `{g, l, len}`, `F` is `x -> lcm(gcd(x, a), b)` (`gcdWith`, `lcmWith`, `assign`).
  - `RangeAddChminChmaxRangeMinMax<T>`: `S` is on `MinMax`, `F` is `AddChminChmax` (`add`, `chmin`, `chmax`, `assign`).
- **Why It Works:**
  - gcd/lcm commute with `x -> lcm(gcd(x, a), b)` because gcd and lcm distribute over each other on the divisibility lattice.
  - The clamp map is that of `AddChminChmax` above.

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
| `MonAlg`, `MonBin`, `MonGcd<opt>`, `MonSar` | `RangeAffineRangeSumMinMaxIndex`, `RangeAndOrXorRangeAndOrXor`, `RangeGcdLcmRangeGcdLcm<T, LCM>`, `RangeAssignRangeMaxSubarray` |
| `MonSet` (placeholder scaffold: range set with custom states) | the assign presets, or `ActedMonoid` with the user's states |
| members `init(i, x)` / `defR(l, r)` | `leaf(...)` builders and, for row 13, the user's fill functor |

Each consumer's evidence maps its own renames (`query` to `prod`, `fold` to `allProd` or `associativeProd`, `(id, f)` to `mon`).

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/000-monoids_tester.cpp`, entry `000-monoids_tester.py` (driver `_00_contest_runner.py`, three builds). Its assertion probes are `power-negative`, a negative exponent on a monoid without `inv`, and `floor-div-zero` and `floor-div-past-lim`, divisors outside `[1, LIM]`. The consumers are the harness: `LazySegmentTree`, `SegmentTree` and the dual trees. The seed picks the runtime modulus of the stateful groups from `{1000000007, 998244353, 10007, 97}`.

| Operation | Test | Oracle |
|---|---|---|
| Every acted preset with its `leaf` and action builders; `RangeAssignFlip<LongestRun>`; `Opposite` and `Reversible` over the composite; `ActedMonoid` with plain and capturing lambdas; a stateful struct | `lazy <Preset>`, 29 groups (`RangeAndOrXorRangeSum` at 6 and 64 bits, `RangeGcdLcmRangeGcdLcm` without and with lcm) | A plain vector mutated by each action's meaning (`v += x`, `v = a v + b`, `min`/`max`/assign for the clamp, the and/or/xor/assign case table, gcd/lcm, flips, matrix-vector products modulo 998244353) and brute aggregates (sums, sums of squares, leftmost extremes, counts, Kadane, block counts, run lengths, inversion pairs, composites left to right and right to left, vector sums), independent of `op`/`mapping`. All `O(n^2)` ranges after every step for `n <= 17`; sizes 0–100 (257 in stress); 300 steps per size (60 quick, 600 stress; four times as many for `n > 17`); searches with monotone threshold families against brute scans |
| Plain presets; `Opposite<MinIndex>`; `Monoid` with plain and capturing lambdas; `PairMonoid`; `ArrayMonoid`; `Opposite` and `Reversible` over concatenation | `plain <Preset>`, 33 groups | Brute meaning of the raw values (sums, products modulo P, extremes, bit folds, Euclid gcd and lcm, affine, clamp and bitwise chains evaluated on probe inputs, top two by `map`, Kadane, gain by double loop, blocks, runs, a bracket stack, naive matrix and max-plus products, majority by counting, concatenations both ways). All ranges at every step for `n <= 17`, otherwise a random range and the whole range; 200 steps per size (40 quick, 400 stress); left and right identity of `e()` on every leaf, and left and right inverses wherever the preset has `inv` (`Sum`, `Xor`); `MajorityVote` checked only where a strict majority exists |
| `MonoidAction` over `AddChminChmax`, `BitwiseComposite`, `AffineComposite`, `Max` and a capturing `Monoid` | `MonoidAction on dual trees` | Per-point brute application of each action in order, compared through `eval` on per-point start values and through `get(p, x)` (also `Assign`, and xor maps on `CommutativeDualSegmentTree`) |
| `TopK`, `TopKDistinct`, `Assign`, `AddFloorDivComposite`, `PermutationComposite`, `TableMonoid`, `OptionalMonoid`, `PrefixFold` | `plain <Preset>` | Raw values: stable sorts (K = 1 and 3, `greater`, tagged pairs for the order of equal values), first occurrences of each key, the last assignment, `__int128` floor steps one by one, points followed through the maps (all 27 maps of 3 points for `TableMonoid`), a stateful noncommutative semigroup with absent elements, the maximum over every prefix, the empty one included |
| `AddFloorDivComposite` at its limits | `floorDivs` | Random and explicit chains, folded from the left and under random brackets, evaluated on both sides of each jump and at the ends of the domain; each of the three saturation cases reached; divisors up to `2^62` |
| `monoidPow` | `monoidPowers` | `k` 0 to 40 and one up to 700 against the meaning of `k` equal values, on 9 monoids; negative `k` on `Sum`, `Xor` and `PermutationComposite`, `LLONG_MIN` and `LLONG_MAX` included; at most `2 * bit_width(k)` calls of `op`, counted by a stateful monoid passed as the argument; `3^39`, which an extra squaring would overflow |
| `RangeAddRangeTopKCount`, `RangeAddRangeHistoricMax`, `RangeAddRangeHistoricSum`, `RangeAddAssignRangeMaxHistoricMax`, `RangeAffineRangePowerSums`, `RangeAssignRangeProduct` | `lazy <Preset>`, `laws` | Every element and its history updated after each action, ticks of a subrange included; weights 0 included. `laws`: identities, associativity, `mapping(id, x)`, `mapping(f, e)`, distribution over `op`, and composition against mapping twice, on operands with a past. K = 1 of the two K presets runs in `laws` alone. `RangeAssignRangeMaxSubarray` and `RangeAssignRangeRunCount` run in `laws` too, which maps an assignment onto `e()` |
| `AddFloorDivComposite::floorDiv` under `NDEBUG` | `floorDivs` | Divisors 0, -1 and `LLONG_MIN` act as 1, `LIM + 1` and `LLONG_MAX` as `LIM` |
| `Min`, `Max`, `MinMax` on `double` | `infinities` | Ranges of infinities, and the identities beside `-inf`, finite values and `inf`; `e()` on `lng` and `uint8_t` |
| The 18 acted presets that add to, scale or assign numbers, `MatrixProduct` and `MaxPlusMatrix`, on `short` | `narrow <Preset>`; `RangeAddChminChmaxRangeMinMax<uint>` beside them | The same preset on `lng`, whose own group has the brute oracle: products of leaves under composed actions; values and products stay inside `short` |
| Historic maxima at `-LLONG_MAX` and `LLONG_MAX`; `MonoidAction::mapping` present exactly where M has `eval`, its type that of `eval` | `limits` | Direct values; `get(p, x)` of both dual trees with an `int` literal and an answer past `int` |
| `AddChminChmax<T>`, `RangeAddChminChmaxRangeMinMax<T>` for `int` and `lng` | `clampSums` | Chains whose sums of adds pass the largest value, with values up to one below the sentinels and sums up to the end of `lng`, against the steps taken one by one on `lll`; folded in two parts and through the lazy tree |
| Types beside `mint`, `ulng` and `lng` | `lazy` or `plain`: `RangeAffineRangeSum`, `Mul`, `AffineComposite` and `MatrixProduct` on `mintmini`. `laws`: `RangeAffineRangeSumSquares`, `RangeAffineRangePowerSums` and `RangeLinearRangeSum` on `mintmini`, `RangeAndOrXorRangeAndOrXor` on `int` and `uint8_t`, `RangeAndOrXorRangeSum` on `int`, `RangeGcdLcmRangeGcdLcm` on `int` and `short` | As the group of the first type |
| Assignment powers, empty-monoid layout, group inverses at the domain edges | `contract` | Composite power 1000 and `RangeAssignFlip` power 700 against direct values; `sizeof` against a mirror struct without the monoid member; `inv` of `Sum<ulng>`, `Sum<uint8_t>` (wrapping), `Sum<mint>`, `Sum<lng>` at `LLONG_MAX` and `Xor<bool>` against direct values |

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
| to-omer `algebra` (`operations.rs`, `lazy_map.rs`, `magma.rs`), Nachia `range-add-count-top-k.hpp`, noshi91 `semigroup_to_monoid.cpp`, maspypy `max2.hpp`, `assign.hpp` | `TopK`, `TopKDistinct`, `PrefixFold`, `PermutationComposite`, `TableMonoid`, `RangeAffineRangePowerSums`, `RangeAssignRangeProduct`, the signed `monoidPow`, `RangeAddRangeTopKCount`, `OptionalMonoid`, `Assign`; read in full where adopted, filed copies in [00-sources.md](00-sources.md) (2026-12-22). |
| maspypy `alg/monoid_pow.hpp`, `alg/monoid/add_divide.hpp` (`95-Resources/14-Web Pages/057-github_maspypy_alg_monoid_pow-monoid_pow.hpp`, `057-github_maspypy_alg_monoid_add_divide-add_divide.hpp`) | `monoidPow`; the normalized form and saturation of `AddFloorDivComposite`. |
| LOJ 193, Luogu P4314, OI Wiki segment tree beats, Zhihu 678395540 (`95-Resources/14-Web Pages/057-loj_193-statement.json`, `057-luogu_p4314-cpu.html`, `057-oi_wiki_ds_seg_beats-seg_beats.md`, `057-zhihu_678395540-page.html`) | The historic presets: recording after every operation, histories starting at 0 or at the array, the tag of adds and assignments. |
| Contest problems (AtCoder ABC 223F, 261E, 285F, 322F, 343F, 357F, 360F; practice2 L; CF 380C, 718C, 145E, 2057D; Luogu P1471, P2572, P7453, P6327; SDOI2011 coloring) | Which presets recur; listed per preset above. CF 2057D (`MaxGain`) and SDOI2011 coloring (`RangeAssignRangeRunCount`) were read on 2026-11-22 and agree ([00-sources.md](00-sources.md#fetched-2026-11-22-source-check)). |

Fetch dates, URLs and failed fetches: [00-sources.md](00-sources.md) (2026-10-08, 2026-10-17 and 2026-12-22 sections).

## Limits and Handoffs

None.

## Aliases

Catalog names covered by the presets above (sweeps of 2026-10-17): maspypy `minidx`/`maxidx`/`minmincnt`/`minmax`/`affine`/`monoid_reverse`/`add_pair`/`summax`/`summin` (`MinIndex`, `MaxIndex`, `MinCount`, `MinMax`, `AffineComposite`, `Opposite`, `PairMonoid`), `sum_mul`, `min_assign`, `max_assign`, `minmax_add`, `summax_assign`, `summin_add`, `cntsum_add`, `cntsum_affine` (the affine presets), `max_max`/`min_min` (`MonoidAction<Max>`/`<Min>` on a dual tree, `RangeAddChminChmaxRangeMinMax` on a lazy tree), `add_array` (`ArrayMonoid<Sum>`), `from_monoid` (`MonoidAction`); ei1333 `LambdaMonoid`, `LambdaActedMonoid`, `Act` (`Monoid`, `ActedMonoid`, `MonoidAction{Monoid{...}}`); suisen `AffineClamp` (`AffineComposite` then `AddChminChmax`); Nyaan `Update*` presets and KACTL's add/set/max node (assign through the affine presets), `Range_Weighted_Add_Range_Sum` (`RangeAddRangeSum` with weighted `len`); Library Checker `range_set` (assign); maspypy `max2`/`min2` (`TopKDistinct` with `K = 2`), `assign`, `add_divide` (`Assign`, `AddFloorDivComposite`), `monoid_pow` and hitonanode `pow_op` (`monoidPow`); to-omer `TopkOperation`/`BottomkOperation` (`TopK`), `DedupedTopkOperation` (`TopKDistinct`), `PrefixFoldOperation`, `FixedPermutationOperation`, `TableOperation`, `LastOperation` (`Assign`), `FirstOperation` (`Opposite<Assign>`), `CountingOperation` (`MinCount`, `MaxCount`), `BidirectionalMap` (`Reversible`), `RangePowerSumRangeLinear`, `RangeProductRangeUpdate`, `signed_pow` (`monoidPow` on a group); noshi91 `semigroup_to_monoid` (`OptionalMonoid`); Nachia `RangeAddCountTopK` (`RangeAddRangeTopKCount`); ABC357F's sum of products (`RangeLinearRangeSum<T, 4>`). Search aliases (SUP24, grab --find): 幺半群, 半群, 幺半群作用, 区间信息合并, 区间最大子段和, 区间仿射变换, 历史最大值, 历史和, 历史版本和, 前 K 大, 快速幂.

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
- 2026-12-23: SUP51: group labels and blank lines in the header, the Overview, and the rest of this document in the shape of `02-structure.md` (Header Documents). The tables of the presets and adapters became one list per group, and the list of groups left this document, because the labels of the header hold it. No code changed. Its first reader read 236 items and failed 15; the second read the 76 changed items and failed 2. No reader has seen the new wording of what the second reader failed or of what later reviews corrected ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
