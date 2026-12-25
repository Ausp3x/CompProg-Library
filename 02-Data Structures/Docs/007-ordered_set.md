# 007-ordered_set.hpp

## Overview

This header keeps values in increasing order. You can ask how many values are less than `x`, which value is at position `k`, and which value comes next after `x`. Different structs hold a list that never changes, a set that changes, and a set that may contain equal values. `CoordinateCompression` replaces large numbers by small ones without changing their order. `ConsecutivePairs` keeps the smallest and the greatest distance between two neighbours. If you never count values or ask for a position, `std::set` is enough. Short versions for typing by hand are under [Lite Forms](#lite-forms).

**Terms:**

- **Position:** the place of a value in increasing order, counted from 0. In 2, 3, 3, 7, the value 7 is at position 3.
- **Multiset:** a set that may contain equal values, such as 2, 3, 3, 7.
- **Neighbours:** two values with no other value between them. In 1, 4, 9, the value 4 has the neighbours 1 and 9.
- **Token:** what the function `insert` of an `OrderedMultiSet` returns. It stands for the one element just added, even if other elements are equal. Pass it to `erase` to remove exactly this element.
- **Iterator:** what some calls return in place of a value, as in the C++ library. Write `*` in front of it to get the value. For an `OrderedMultiSet` or an `OrderedMap`, write `->first` after it instead. If there is no such value, the iterator is equal to `end()`.

### Which One to Use

This table shows the most common tasks, and the code for each. The last column links an example. The part [Functions](#functions) lists everything in this header. The library writes `lng` for a whole number with 64 bits.

<table class="overview">
<tr><th>You Want To</th><th>Use</th><th>Example</th></tr>
<tr><td>Count the number of values less than <code>x</code> in a list that never changes</td><td><code>SortedVector&lt;int&gt; s(a)</code><br><code>s.rank(x)</code></td><td class=mid><a href="#sortedvector-queries">SortedVector: Queries</a></td></tr>
<tr><td>Replace the values of a list by 0, 1, 2, and so on, without changing their order</td><td><code>CoordinateCompression&lt;int&gt; c(a)</code><br><code>c.encode(a)</code></td><td class=mid><a href="#coordinatecompression">CoordinateCompression</a></td></tr>
<tr><td>In a changing set, count the values less than <code>x</code>, or find the value at position <code>k</code></td><td><code>OrderedSet&lt;int&gt; o</code><br><code>o.order_of_key(x)</code><br><code>*o.find_by_order(k)</code></td><td class=mid><a href="#orderedset">OrderedSet</a></td></tr>
<tr><td>Store a value for each key, and find the key at position <code>k</code></td><td><code>OrderedMap&lt;string, int&gt; w</code><br><code>w.find_by_order(k)-&gt;first</code></td><td class=mid><a href="#orderedmap">OrderedMap</a></td></tr>
<tr><td>Count the values less than <code>x</code> in a changing multiset</td><td><code>OrderedMultiSet&lt;int&gt; m(a)</code><br><code>m.rank(x)</code></td><td class=mid><a href="#orderedmultiset-queries">OrderedMultiSet: Queries</a></td></tr>
<tr><td>Find the value at position <code>k</code> of a changing multiset, such as the middle one</td><td><code>OrderedMultiSet&lt;int&gt; m(a)</code><br><code>m.findByOrder(k)-&gt;first</code></td><td class=mid><a href="#orderedmultiset-queries">OrderedMultiSet: Queries</a></td></tr>
<tr><td>Count the values less than <code>x</code> faster, if you know all possible values in advance</td><td><code>OrderedMultiSetOffline&lt;int&gt; f(universe)</code><br><code>f.rank(x)</code></td><td class=mid><a href="#orderedmultisetoffline">OrderedMultiSetOffline</a></td></tr>
<tr><td>Find the smallest distance between two values of a changing set</td><td><code>ConsecutivePairs&lt;int&gt; p</code><br><code>p.minGap(res)</code></td><td class=mid><a href="#consecutivepairs">ConsecutivePairs</a></td></tr>
</table>

### How to Use It

To use this header, write `#include "02-Data Structures/007-ordered_set.hpp"` at the top of your program. The path starts at the folder of the library. The note above each step says what the step does. The comment after a line shows its result: `// = 12` means that the line gives 12. The first block makes what the other blocks use.

#### SortedVector: Construction

```cpp
// Make a list, and build two structs with its values.
vector<int> a = {5, 2, 9, 2, 7};
SortedVector<int> s(a);
OrderedMultiSet<int> m(a);

// Replace all values of `s` by 3 and 1. Then replace them by the values of `a` again.
s.rebuild({3, 1});
s.rebuild(a);
```

#### SortedVector: Access

```cpp
// Count the number of values.
s.size();                                  // = 5

// Ask whether there are no values.
s.empty();                                 // = false

// Copy the values into a list, in increasing order.
vector<int> sorted(s.begin(), s.end());    // = {2, 2, 5, 7, 9}

// Go through the values from the smallest to the greatest, and find their sum.
int total = 0;
for (int x : s) { total += x; }
total;                                     // = 25
```

#### SortedVector: Queries

```cpp
// The values are 2, 2, 5, 7, 9. Count the number of values that are less than 5.
s.rank(5);            // = 2

// Count the number of values that are at most 5.
s.upperRank(5);       // = 3

// Count the number of values that are equal to 2.
s.count(2);           // = 2

// Find the first position of the value 7.
s.index(7);           // = 3

// Find the first position of the value 6. It is not there, so the result is -1.
s.index(6);           // = -1

// Find the value at position 2.
*s.findByOrder(2);    // = 5
```

```cpp
// Find the smallest value that is at least 5.
// The result says whether there is one, and `y` receives it.
int y = 0;
s.minGeq(5, y);    // = true
y;                 // = 5

// Find the smallest value that is greater than 5.
s.minGt(5, y);     // = true
y;                 // = 7

// Find the greatest value that is at most 4.
s.maxLeq(4, y);    // = true
y;                 // = 2

// Find the greatest value that is less than 2. There is none, so `y` stays as it was.
s.maxLt(2, y);     // = false
y;                 // = 2
```

#### CoordinateCompression

```cpp
// The list `a` holds 5, 2, 9, 2, 7. Number its different values 2, 5, 7, 9 from 0 to 3.
CoordinateCompression<int> c(a);

// Replace each value of `a` by its number.
c.encode(a);               // = {1, 0, 3, 0, 2}

// Count the number of different values.
c.size();                  // = 4

// Find the value that has the number 3.
c.decode(3);               // = 9

// Count the number of different values that are less than 1, less than 6, and less than 10,
// respectively.
c.ranks({1, 6, 10});       // = {0, 2, 4}

// Find the values that are at least 2 and less than 6. Their numbers are 0 and 1,
// so the result is the range [0, 2).
c.pointRange(2, 6);        // = (0, 2)

// Number the values 10 and 30 instead. The value 20 has no number, so its result is -1.
c.rebuild({30, 10, 30});
c.encode({10, 30, 20});    // = {0, 1, -1}
```

#### OrderedSet

```cpp
// Insert four values into an empty set. The second 4 changes nothing, so the set is 1, 4, 8.
OrderedSet<int> o;
for (int x : {4, 1, 8, 4}) { o.insert(x); }
o.size();                // = 3

// Count the number of values that are less than 5.
o.order_of_key(5);       // = 2

// Find the value at position 0.
*o.find_by_order(0);     // = 1

// Find the smallest value that is at least 5.
*o.lower_bound(5);       // = 8

// Find the smallest value that is greater than 1.
*o.upper_bound(1);       // = 4

// Ask whether 4 is in the set.
o.find(4) != o.end();    // = true

// Remove 4. The result is true, because it was in the set.
o.erase(4);              // = true
```

#### OrderedMap

```cpp
// Store a score for each player. The keys are the names, in alphabetical order.
OrderedMap<string, int> w;
w["eve"] = 10;
w["ada"] = 7;
w["bob"] = 12;

// Count the number of names that come before "bob".
w.order_of_key("bob");         // = 1

// Find the score of the name at position 0, which is "ada".
w.find_by_order(0)->second;    // = 7
```

#### OrderedMultiSet: Construction

```cpp
// Make an empty multiset. Then replace its elements by 4, 4, and 1.
OrderedMultiSet<int> e;
e.rebuild({4, 4, 1});
e.count(4);    // = 2

// Remove all elements.
e.clear();
e.size();      // = 0
```

#### OrderedMultiSet: Access

```cpp
// Count the number of elements.
m.size();     // = 5

// Ask whether there are no elements.
m.empty();    // = false

// Go through the elements in increasing order. `it->first` is the value of an element.
vector<int> values;
for (auto it = m.begin(); it != m.end(); ++it) { values.push_back(it->first); }
values;       // = {2, 2, 5, 7, 9}
```

#### OrderedMultiSet: Mutation

```cpp
// Insert the value 6 twice, and keep the token of the first one.
auto token = m.insert(6);
m.insert(6);

// Remove the first one. The result is true, because it was still there.
m.erase(token);    // = true
m.count(6);        // = 1

// Remove one of the two elements with the value 2. The elements are now 2, 5, 6, 7, 9.
m.eraseOne(2);     // = true
m.count(2);        // = 1

// Move all elements greater than 6 into another multiset.
OrderedMultiSet<int> high;
m.split(6, high);
high.size();       // = 2

// Move them back.
m.join(high);
m.size();          // = 5

// Replace all elements by the values of `a`, which are 5, 2, 9, 2, 7.
m.rebuild(a);
```

#### OrderedMultiSet: Queries

```cpp
// The elements are 2, 2, 5, 7, 9. Count the number of elements that are less than 5.
m.rank(5);                  // = 2

// Count the number of elements that are at most 5.
m.upperRank(5);             // = 3

// Count the number of elements that are equal to 2.
m.count(2);                 // = 2

// Find the element at position 2. `->first` gives its value.
m.findByOrder(2)->first;    // = 5
```

```cpp
// Find the smallest element that is at least 3.
m.lowerBound(3)->first;         // = 5

// Find the smallest element that is greater than 5.
m.upperBound(5)->first;         // = 7

// Find the greatest element that is at most 8.
m.prev(8)->first;               // = 7

// Look for an element that is at least 10. There is none, so the result is `m.end()`.
m.lowerBound(10) == m.end();    // = true
```

#### OrderedMultiSetOffline

```cpp
// Make an empty multiset that may later contain only the values 1, 3, 5, and 7.
OrderedMultiSetOffline<int> f({1, 3, 5, 7});
f.empty();           // = true

// Insert 5, 5, and 1. Count the number of elements that are less than 5.
for (int x : {5, 5, 1}) { f.insert(x); }
f.rank(5);           // = 1

// Count the number of elements that are at most 5.
f.upperRank(5);      // = 3

// Count the number of elements that are equal to 5.
f.count(5);          // = 2

// Find the value at position 1.
f.findByOrder(1);    // = 5
```

```cpp
// Find the smallest value that is at least 2.
// The result says whether there is one, and `z` receives it.
int z = 0;
f.lowerBound(2, z);    // = true
z;                     // = 5

// Find the smallest value that is greater than 5. There is none, so `z` stays as it was.
f.upperBound(5, z);    // = false

// Find the greatest value that is at most 4.
f.prev(4, z);          // = true
z;                     // = 1

// Remove one of the two elements with the value 5. Then 2 elements are left.
f.eraseOne(5);         // = true
f.size();              // = 2

// Remove all elements.
f.clear();
```

#### ConsecutivePairs

```cpp
// Insert 4, 9, and 1. The values are now 1, 4, 9, and their distances are 3 and 5.
ConsecutivePairs<int> p;
for (int x : {4, 9, 1}) { p.insert(x); }
p.keys;           // = {1, 4, 9}
p.gaps;           // = {3, 5}

// Find the smallest distance between two neighbours.
// The result says whether there is one, and `gap` receives it.
int gap = 0;
p.minGap(gap);    // = true
gap;              // = 3

// Find the greatest distance between two neighbours.
p.maxGap(gap);    // = true
gap;              // = 5
```

```cpp
// Remove 4. Now 1 and 9 are neighbours, and their distance is 8.
p.erase(4);     // = true
p.gaps;         // = {8}

// Insert 2 if it is missing, or remove it if it is there. The result says whether it is there now.
p.toggle(2);    // = true
p.toggle(2);    // = false
```

### Good to Know

The most important points come first.

- **Your own order:** pass a comparison as the last type, such as `OrderedSet<int, std::greater<int>>` for decreasing order. "Less than `x`" then means "before `x`". Never pass `std::less_equal`, because it gives wrong answers.
- **Unsigned result:** `order_of_key(x)` returns a number without a sign, so subtracting from it can give a huge number. Write `int(o.order_of_key(x))` first.
- **Large numbers:** in a `ConsecutivePairs`, the distance between any two values must fit the type `T`. Use `lng` if they can be far apart.
- **No such value:** compare an iterator with `end()` before you write `*` or `->`. Otherwise the program can crash.
- **Values in advance:** an `OrderedMultiSetOffline` takes only the values that you gave to its constructor. For any other `x`, `f.insert(x)` stops the program at an `assert`.
- **Joining:** for `m.join(other)`, every value of one `OrderedMultiSet` must be less than every value of the other. Otherwise the program stops at an `assert`.
- **PBDS trees:** `OrderedSet` and `OrderedMap` come from PBDS, an extension of GCC. They have no `count` and no `contains`, so write `o.find(x) != o.end()`.
- **Printing:** `cout << s` writes the values in increasing order, separated by spaces. It does not work for an `OrderedSet` or an `OrderedMap`.

### Functions

**Reading the Table:**

- **Type:** the paler text under a call is the type of its result.
- **Time and Memory:** both are for one call. Memory does not count the input.
- **Constructor:** its row shows the time to build the object and the memory the object keeps.

**Names in the Calls:**

- **`T`:** the type of the values, such as `int`

**Symbols in the Last Column:**

- ***k*:** the length of the list that you pass
- ***m*:** the number of different values in the list for `OrderedMultiSetOffline`
- ***n*:** the number of stored elements
- ***u*:** the length of the list for the constructor of `OrderedMultiSetOffline`

**`SortedVector`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="d71cf758"><th rowspan="2">Construction</th><td><code>SortedVector&lt;int&gt; s(a)</code></td><td>The values of the list <code>a</code>, sorted, with equal ones kept<br><span class="more">Use it when the values never change</span></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="278299b3" data-bound="S; O(n)"><td><code>s.rebuild(a)</code><br><code class="more">void</code></td><td>Replaces all values by those of <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="8bdcf0ec" data-bound="O(1); O(1)"><th rowspan="3">Access</th><td><code>s.size()</code><br><code class="more">int</code></td><td>The number of values</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b8deabc6" data-bound="O(1); O(1)"><td><code>s.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no values, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="dc38c7d5" data-bound="O(1); O(1)"><td><code>s.begin()</code><br><code>s.end()</code><br><code class="more">Iterator</code></td><td>Iterators for a loop over the values in increasing order, such as <code>for (int x : s)</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="38bea6da" data-bound="Q; O(1)"><th rowspan="9">Queries</th><td><code>s.rank(x)</code><br><code class="more">int</code></td><td>The number of values less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="71a5d374" data-bound="Q; O(1)"><td><code>s.upperRank(x)</code><br><code class="more">int</code></td><td>The number of values less than or equal to <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65a426c1" data-bound="Q; O(1)"><td><code>s.count(x)</code><br><code class="more">int</code></td><td>The number of values equal to <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="dad24911" data-bound="Q; O(1)"><td><code>s.index(x)</code><br><code class="more">int</code></td><td>The first position of <code>x</code><br><code>-1</code> if <code>x</code> is not there</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b2d27d73" data-bound="O(1); O(1)"><td><code>s.findByOrder(k)</code><br><code class="more">Iterator</code></td><td>An iterator to the value at position <code>k</code>, so write <code>*s.findByOrder(k)</code><br><code>s.end()</code> if there is no such position</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="6a3f4954" data-bound="Q; O(1)"><td><code>s.minGeq(x, res)</code><br><code class="more">bool</code></td><td>Writes the smallest value that is at least <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2a5aba8" data-bound="Q; O(1)"><td><code>s.minGt(x, res)</code><br><code class="more">bool</code></td><td>Writes the smallest value greater than <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1f4f651b" data-bound="Q; O(1)"><td><code>s.maxLeq(x, res)</code><br><code class="more">bool</code></td><td>Writes the greatest value that is at most <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c940d796" data-bound="Q; O(1)"><td><code>s.maxLt(x, res)</code><br><code class="more">bool</code></td><td>Writes the greatest value less than <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

**`CoordinateCompression`, `OrderedSet`, and `OrderedMap`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="2170b594"><th rowspan="6">CoordinateCompression</th><td><code>CoordinateCompression&lt;int&gt; c(a)</code></td><td>Numbers the different values of <code>a</code> from 0 on, in increasing order<br>Has all functions of <code>SortedVector</code> too, and they work on the different values</td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="b06bcd5f" data-bound="S; O(n)"><td><code>c.rebuild(a)</code><br><code class="more">void</code></td><td>Forgets the old values, and numbers those of <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="990c2238" data-bound="O(1); O(1)"><td><code>c.decode(i)</code><br><code class="more">const T &amp;</code></td><td>The value with the number <code>i</code>, which must be from 0 to <code>c.size() - 1</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="61bd2ef6" data-bound="O(k * log(n)); O(k)"><td><code>c.encode(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>The number of each value of the list <code>a</code><br>The number is -1 for a value that is not stored</td><td class=time>O(<i>k</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="e7edfd8a" data-bound="O(k * log(n)); O(k)"><td><code>c.ranks(a)</code><br><code class="more">vector&lt;int&gt;</code></td><td>For each value of the list <code>a</code>, the number of stored values that are less<br><span class="more">Use it when the values of <code>a</code> may have no number</span></td><td class=time>O(<i>k</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="54780f66" data-bound="O(log(n)); O(1)"><td><code>c.pointRange(l, r, left_closed, right_closed)</code><br><code class="more">pair&lt;int, int&gt;</code></td><td>A pair (<i>first</i>, <i>end</i>): the values from <code>l</code> to <code>r</code> have the numbers <i>first</i> to <i>end</i> - 1<br>Both numbers are equal if there is no such value<br><code>left_closed</code> is <code>true</code> if <code>l</code> itself counts, and <code>right_closed</code> if <code>r</code> itself counts<br>Without these two arguments, <code>l</code> counts and <code>r</code> does not<br><code>l</code> must not be greater than <code>r</code>. Otherwise the program stops at an <code>assert</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7"><th rowspan="8">OrderedSet</th><td><code>OrderedSet&lt;int&gt; o</code></td><td>An empty set<br><span class="more">Use it when the values change, and equal ones count only once</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="U; O(1)" data-type="pair&lt;iterator, bool&gt;"><td><code>o.insert(x)</code><br><code class="more">pair&lt;iterator, bool&gt;</code></td><td>Adds <code>x</code>, or changes nothing if it is already there<br>The <code>second</code> of the result says whether <code>x</code> is new</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="U; O(1)" data-type="bool"><td><code>o.erase(x)</code><br><code class="more">bool</code></td><td>Removes <code>x</code><br><code>true</code> if <code>x</code> was in the set, otherwise <code>false</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="Q; O(1)" data-type="size_t"><td><code>o.order_of_key(x)</code><br><code class="more">size_t</code></td><td>The number of values less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="Q; O(1)" data-type="iterator"><td><code>o.find_by_order(k)</code><br><code class="more">iterator</code></td><td>An iterator to the value at position <code>k</code><br><code>o.end()</code> if there is no such position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="Q; O(1)" data-type="iterator"><td><code>o.lower_bound(x)</code><br><code class="more">iterator</code></td><td>An iterator to the first value that is at least <code>x</code><br><code>o.end()</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="Q; O(1)" data-type="iterator"><td><code>o.upper_bound(x)</code><br><code class="more">iterator</code></td><td>An iterator to the first value greater than <code>x</code><br><code>o.end()</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="57ccebc7" data-bound="Q; O(1)" data-type="iterator"><td><code>o.find(x)</code><br><code class="more">iterator</code></td><td>An iterator to <code>x</code><br><code>o.end()</code> if <code>x</code> is not there</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="64a5b5e4" data-bound="O(1); O(n)"><th rowspan="4">OrderedMap</th><td><code>OrderedMap&lt;string, int&gt; w</code></td><td>An empty map that stores one value for each key and keeps the keys in increasing order</td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="64a5b5e4" data-bound="O(log(n)); O(1)" data-type="int&amp;"><td><code>w[key]</code><br><code class="more">int&amp;</code></td><td>The value for <code>key</code>, which you can read or change<br>If <code>key</code> is new, it is added with the value 0, or with an empty value such as <code>""</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="64a5b5e4" data-bound="O(log(n)); O(1)" data-type="size_t"><td><code>w.order_of_key(key)</code><br><code class="more">size_t</code></td><td>The number of keys less than <code>key</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="64a5b5e4" data-bound="O(log(n)); O(1)" data-type="iterator"><td><code>w.find_by_order(k)</code><br><code class="more">iterator</code></td><td>An iterator to the key at position <code>k</code>: its <code>first</code> is the key, and its <code>second</code> the value<br><code>w.end()</code> if there is no such position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

**`OrderedMultiSet`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="54ab8090"><th rowspan="3">Construction</th><td><code>OrderedMultiSet&lt;int&gt; m</code></td><td>An empty multiset<br><span class="more">Use it when the values change, and equal ones must all be kept</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="54ab8090" data-bound="O(n * log(n)); M"><td><code>OrderedMultiSet&lt;int&gt; m(a)</code></td><td>A multiset with the values of the list <code>a</code></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="71a5e290"><td><code>m.rebuild(a)</code><br><code class="more">void</code></td><td>Removes all elements, and adds the values of the list <code>a</code><br>No old token works after that</td><td class=time>O(<i>n</i> + <i>k</i> log&nbsp;<i>k</i>)<br><span class="more">O(<i>k</i>)</span></td></tr>
<tr data-seen="3414848c" data-bound="O(1); O(1)"><th rowspan="3">Access</th><td><code>m.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0e5ec380" data-bound="O(1); O(1)"><td><code>m.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no elements, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d39af75d" data-bound="O(1); O(1)"><td><code>m.begin()</code><br><code>m.end()</code><br><code class="more">Iterator</code></td><td>Iterators for a loop over the elements in increasing order, such as <code>for (auto e : m)</code><br><code>e.first</code> is the value of an element <code>e</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="0cf3e473" data-bound="U; O(1)"><th rowspan="6">Mutation</th><td><code>m.insert(x)</code><br><code class="more">Key</code></td><td>Adds an element with the value <code>x</code>, even if there are equal ones<br>Returns the token of the new element</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e45663e6" data-bound="U; O(1)"><td><code>m.erase(token)</code><br><code class="more">bool</code></td><td>Removes the one element that belongs to <code>token</code><br><code>false</code> if it is no longer there</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c55fdb8b" data-bound="U; O(1)"><td><code>m.eraseOne(x)</code><br><code class="more">bool</code></td><td>Removes the oldest element with the value <code>x</code><br><code>false</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="65418946"><td><code>m.split(x, other)</code><br><code class="more">void</code></td><td>Moves all elements greater than <code>x</code> into <code>other</code>, and removes the old elements of <code>other</code><br>The tokens of the moved elements now belong to <code>other</code><br>One call can be slow. If you need many, use a <a href="019-treap.md"><code>treap</code></a></td><td class=time>O(<i>n</i> log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8cf1566c" data-bound="U; O(1)"><td><code>m.join(other)</code><br><code class="more">void</code></td><td>Moves all elements of <code>other</code> into <code>m</code>, so that <code>other</code> is empty<br>Every value of one must be less than every value of the other</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="5697fba9"><td><code>m.clear()</code><br><code class="more">void</code></td><td>Removes all elements</td><td class=time>O(<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="bf9bffb5" data-bound="Q; O(1)"><th rowspan="7">Queries</th><td><code>m.rank(x)</code><br><code class="more">int</code></td><td>The number of elements less than <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="670c90ec" data-bound="Q; O(1)"><td><code>m.upperRank(x)</code><br><code class="more">int</code></td><td>The number of elements less than or equal to <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="87c31edf" data-bound="Q; O(1)"><td><code>m.count(x)</code><br><code class="more">int</code></td><td>The number of elements equal to <code>x</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="abd6662e" data-bound="Q; O(1)"><td><code>m.findByOrder(k)</code><br><code class="more">Iterator</code></td><td>An iterator to the element at position <code>k</code>, so write <code>m.findByOrder(k)-&gt;first</code><br><code>m.end()</code> if there is no such position</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="d7c5f73f" data-bound="Q; O(1)"><td><code>m.lowerBound(x)</code><br><code class="more">Iterator</code></td><td>An iterator to the first element that is at least <code>x</code><br><code>m.end()</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="8a47c274" data-bound="Q; O(1)"><td><code>m.upperBound(x)</code><br><code class="more">Iterator</code></td><td>An iterator to the first element greater than <code>x</code><br><code>m.end()</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="fd955d24" data-bound="Q; O(1)"><td><code>m.prev(x)</code><br><code class="more">Iterator</code></td><td>An iterator to the last element that is at most <code>x</code><br><code>m.end()</code> if there is none</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
</table>

**`OrderedMultiSetOffline` and `ConsecutivePairs`:**

<table class="overview">
<tr><th></th><th>Call</th><th>Gives</th><th>Time<br><span class="more">Memory</span></th></tr>
<tr data-seen="48445bad"><th rowspan="13">OrderedMultiSetOffline</th><td><code>OrderedMultiSetOffline&lt;int&gt; f(universe)</code></td><td>An empty multiset that may only hold values from the list <code>universe</code><br><span class="more">Use it when you know all values in advance, because it is faster than <code>OrderedMultiSet</code></span></td><td class=time>O(<i>u</i> log&nbsp;<i>u</i>)<br><span class="more">O(<i>u</i>)</span></td></tr>
<tr data-seen="36c5462c" data-bound="O(1); O(1)"><td><code>f.size()</code><br><code class="more">int</code></td><td>The number of elements</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="89ff51b1" data-bound="O(1); O(1)"><td><code>f.empty()</code><br><code class="more">bool</code></td><td><code>true</code> if there are no elements, otherwise <code>false</code></td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="1dd0551a" data-bound="U; O(1)"><td><code>f.insert(x)</code><br><code class="more">void</code></td><td>Adds an element with the value <code>x</code>, which must be in <code>universe</code></td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="038ae362" data-bound="U; O(1)"><td><code>f.eraseOne(x)</code><br><code class="more">bool</code></td><td>Removes one element with the value <code>x</code><br><code>false</code> if there is none</td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="212cdd7b"><td><code>f.clear()</code><br><code class="more">void</code></td><td>Removes all elements, and <code>universe</code> stays</td><td class=time>O(<i>m</i>)<br><span class="more">O(<i>m</i>)</span></td></tr>
<tr data-seen="0f972866" data-bound="Q; O(1)"><td><code>f.rank(x)</code><br><code class="more">int</code></td><td>The number of elements less than <code>x</code></td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f67524e2" data-bound="Q; O(1)"><td><code>f.upperRank(x)</code><br><code class="more">int</code></td><td>The number of elements less than or equal to <code>x</code></td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="039207be" data-bound="Q; O(1)"><td><code>f.count(x)</code><br><code class="more">int</code></td><td>The number of elements equal to <code>x</code></td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="59a76307" data-bound="Q; O(1)"><td><code>f.findByOrder(k)</code><br><code class="more">const T &amp;</code></td><td>The value at position <code>k</code>, which must be at least 0 and less than <code>f.size()</code></td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="3d267f9e" data-bound="Q; O(1)"><td><code>f.lowerBound(x, res)</code><br><code class="more">bool</code></td><td>Writes the smallest value that is at least <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c0496e4d" data-bound="Q; O(1)"><td><code>f.upperBound(x, res)</code><br><code class="more">bool</code></td><td>Writes the smallest value greater than <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4010f903" data-bound="Q; O(1)"><td><code>f.prev(x, res)</code><br><code class="more">bool</code></td><td>Writes the greatest value that is at most <code>x</code> into <code>res</code><br><code>false</code> if there is none, and <code>res</code> keeps its value</td><td class=time>O(log&nbsp;<i>m</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="e41ac8af"><th rowspan="8">ConsecutivePairs</th><td><code>ConsecutivePairs&lt;int&gt; p</code></td><td>An empty set that also keeps the distances between neighbours<br><span class="more">Use it to find the smallest or the greatest distance while the set changes</span></td><td class=time>O(1)<br><span class="more">O(<i>n</i>)</span></td></tr>
<tr data-seen="ff4a006e"><td><code>p.keys</code><br><code class="more">set&lt;T&gt;</code></td><td>All values in increasing order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="f2173c6d"><td><code>p.gaps</code><br><code class="more">multiset&lt;T&gt;</code></td><td>All distances between neighbours in increasing order</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="52f1a2a5" data-bound="U; O(1)"><td><code>p.insert(x)</code><br><code class="more">bool</code></td><td>Adds <code>x</code><br><code>false</code> if it was already there</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="4cb51cbb" data-bound="U; O(1)"><td><code>p.erase(x)</code><br><code class="more">bool</code></td><td>Removes <code>x</code><br><code>false</code> if it was not there</td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="918b0309" data-bound="U; O(1)"><td><code>p.toggle(x)</code><br><code class="more">bool</code></td><td>Adds <code>x</code> if it is missing, and removes it if it is there<br><code>true</code> if <code>x</code> is in the set now, otherwise <code>false</code></td><td class=time>O(log&nbsp;<i>n</i>)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="b8edd3f5" data-bound="Q; O(1)"><td><code>p.minGap(res)</code><br><code class="more">bool</code></td><td>Writes the smallest distance between two neighbours into <code>res</code><br><code>false</code> if there are fewer than two values, and <code>res</code> keeps its value</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
<tr data-seen="c4f6582e" data-bound="Q; O(1)"><td><code>p.maxGap(res)</code><br><code class="more">bool</code></td><td>Writes the greatest distance between two neighbours into <code>res</code><br><code>false</code> if there are fewer than two values, and <code>res</code> keeps its value</td><td class=time>O(1)<br><span class="more">O(1)</span></td></tr>
</table>

### Lite Forms

These versions are shorter, so you can type them by hand. They stand in `007-ordered_set_lite.hpp` and need only one other file, the template `01-template.hpp`. Results and times are the same unless the table says otherwise.

```cpp
// Make an empty multiset that may later contain only the values 1, 3, 5, and 7.
// Insert 5, 5, and 1, and count the number of elements that are less than 5.
OrderedMultiSetOfflineLite<int> g({1, 3, 5, 7});
for (int x : {5, 5, 1}) { g.insert(x); }
g.rank(5);    // = 1
```

**Lines** counts the whole struct and all other code that it needs, without blank lines. All other structs and functions of this header are short enough to copy as they are.

<table class="overview">
<tr><th>Call</th><th>What Is Different</th><th>Lines</th></tr>
<tr data-seen="9258414f"><td><code>OrderedMultiSetOfflineLite&lt;int&gt; g(universe)</code></td><td>Compares values only with <code>&lt;</code>, so you cannot pass an order of your own<br>Cannot be printed with <code>cout</code></td><td class=time>54</td></tr>
</table>

### Copying by Hand

The tool [`grab`](<../../09-Contest Testing/10-grab.py>) prints any function or struct with all the code it needs. You only need this part if you cannot run it.

1. Paste `01-Core/01-template.hpp`.
2. Find your function in the list and paste its pieces from top to bottom. The numbers after a name are its first and last line in [`007-ordered_set.hpp`](<../007-ordered_set.hpp>), or in the file that its row names. A row under Lite File counts the lines of the Lite file.
3. "All of `Fenwick`" means every step in the row of `Fenwick`. That row also links its file.
4. Paste every piece only once, even if two functions need it.

<details>
<summary>Show the List</summary>

<table class="overview">
<tr><th></th><th>To Use</th><th>Paste From Top to Bottom</th></tr>
<tr><th rowspan="1">Shared Pieces</th><td><code>Fenwick</code><br>in <a href="../../02-Data%20Structures/002-fenwick.hpp"><code>02-Data Structures/002-fenwick.hpp</code></a></td><td><ol><li><code>Fenwick</code> <span class="more">7–82</span></li></ol></td></tr>
<tr><th rowspan="7">This File</th><td><code>SortedVector</code></td><td><ol><li><code>SortedVector</code> <span class="more">7–54</span></li></ol></td></tr>
<tr><td><code>CoordinateCompression</code></td><td><ol><li><code>SortedVector</code> <span class="more">7–54</span></li><li><code>CoordinateCompression</code> <span class="more">57–84</span></li></ol></td></tr>
<tr><td><code>OrderedSet</code></td><td><ol><li><code>OrderedSet</code> <span class="more">88–90</span></li></ol></td></tr>
<tr><td><code>OrderedMap</code></td><td><ol><li><code>OrderedMap</code> <span class="more">92–93</span></li></ol></td></tr>
<tr><td><code>OrderedMultiSet</code></td><td><ol><li><code>OrderedSet</code> <span class="more">88–90</span></li><li><code>OrderedMultiSet</code> <span class="more">97–180</span></li></ol></td></tr>
<tr><td><code>OrderedMultiSetOffline</code></td><td><ol><li>All of <code>Fenwick</code></li><li><code>SortedVector</code> <span class="more">7–54</span>, <code>CoordinateCompression</code> <span class="more">57–84</span></li><li><code>OrderedMultiSetOffline</code> <span class="more">184–232</span></li></ol></td></tr>
<tr><td><code>ConsecutivePairs</code></td><td><ol><li><code>ConsecutivePairs</code> <span class="more">236–278</span></li></ol></td></tr>
<tr><th rowspan="1">Lite File</th><td><code>OrderedMultiSetOfflineLite</code></td><td><ol><li><code>OrderedMultiSetOfflineLite</code> <span class="more">7–68</span></li></ol></td></tr>
</table>

</details>

## Contracts

### Scope

Package DS02. The contracts common to rows 01 to 08 (indices, preconditions, algebra, moved-from state, braced-list construction, `T = bool`) are in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

- Dynamic balanced and persistent ordered trees are rows 19, 20 and 58.
- Distinct-by-position ranks and the counting builds are Miscellaneous row 04 (`stableRanks`, `compressCounting`, `stableRanksCounting`; [00-notes.md](00-notes.md#ds01ds02-re-audit-omissions)).
- `OrderedMultiSetOffline` needs its universe up front and has no tokens or iteration; `OrderedMultiSet` has both.

### Correctness and Cost

- Sorting and binary search preserve order classes; compression preserves order, not coordinate distances.
- The static build is O(n * log(n + 1)), selection O(1), ranks O(log(n + 1)).
- Strict (key, unique-ID) PBDS ordering gives O(log(n + 1)) dynamic operations. IDs stay strictly between the rank sentinels and are never recycled after `clear` or `rebuild`, so old tokens cannot erase new occurrences. All storage is O(n).

### Violated Preconditions

Under `NDEBUG` the rules of [00-notes.md](00-notes.md#common-foundation-contracts) hold, and:

- `insert` of a key outside the universe of an `OrderedMultiSetOffline` changes no count (Internals).
- `decode` and `findByOrder` with a rank outside the set read outside the array.
- `join` with overlapping keys leaves the PBDS tree in a broken order or throws `join_error`.

### SortedVector, CoordinateCompression

- **Input:** An immutable sorted sequence with `n <= INT_MAX`. The comparator is a stable strict weak order; custom and stateful comparators, strings, comparator-equivalent unequal objects and `vector<bool>` are supported.
- **Methods:**
  - `SortedVector` keeps duplicates in unspecified order inside an equivalence class. `rank(x)` counts the elements before x, `upperRank(x)` those not after x, and `count` is their difference.
  - `index(x)` is the first equivalent rank, or -1 if absent; no `operator==` is needed.
  - `findByOrder(k)` returns an iterator, or `end()` for any out-of-range k. `begin`/`end` iterate the sorted values.
  - `minGeq(x, res)`, `minGt(x, res)`, `maxLeq(x, res)` and `maxLt(x, res)` find the least stored value not before x, the least after x, the greatest not after x and the greatest before x under the comparator. Each returns true and copies that value to `res`, or returns false and leaves `res` unchanged; `res` may alias `x` (suisen `coordinate_compressor` `min_geq`/`max_leq`; added in the MI02 `/finish`, user decision 2026-11-17). `CoordinateCompression` inherits them.
  - `CoordinateCompression` deduplicates by comparator equivalence into ranks `[0, size())`. The representative of a class is unspecified, and distances are not preserved.
  - `encode` maps each key to its rank, or -1 if unknown, in O(k * log(n + 1)). `decode(i)` returns the representative of rank i (through `vector<T>::const_reference`) and asserts the range.
  - `ranks(a)` returns `rank(x)` for every query in order: the insertion rank in `[0, size()]`, so an absent value gets the rank of the first stored class after it (unlike `encode`, which returns -1), in O(k * log(n + 1)) with O(k) output.
  - `pointRange(l, r, left_closed = true, right_closed = false)` returns the half-open rank interval `[a, b)` of the stored classes inside the original-coordinate interval with the chosen closures. Bounds follow `C`, so descending comparators take descending endpoints; the precondition `!cmp(r, l)` is asserted, and endpoints need not be stored. For equivalent endpoints every closure choice is empty except closed/closed, which holds that class when present; an empty result has `a == b`, never an absent sentinel.
- **Valid Until:** Iterators and ranks last until `rebuild`.
- **Cost:** `size` and `empty` are O(1); every rank and neighbour query is O(log(n + 1)).
- **Algorithm:**
  - The four neighbour queries read through the protected helper `pick(k, res)`, which copies the value of rank k when `0 <= k < size()` and otherwise returns false with `res` unchanged, like `OrderedMultiSetOffline::pick`.
  - `pointRange` takes the first allowed class (`rank` of a closed left end, `upperRank` of an open one) and the first excluded class (`upperRank` of a closed right end, `rank` of an open one); when both ends exclude the same class, raising the right rank to the left one gives a valid empty range.

### OrderedSet, OrderedMap

- **Input:** GNU PBDS order-statistics trees with unique keys: `OrderedSet<T, C>` (`null_type` mapped) and `OrderedMap<K, V, C>`. Never use `less_equal` as `C`. With stateful comparators, use `_GLIBCXX_ASSERTIONS` for checked builds: GNU PBDS's `_GLIBCXX_DEBUG` equality checker default-constructs a separate comparator.
- **Methods:** The native `insert`/`erase`/`find`/`lower_bound`/`order_of_key`/`find_by_order`/`join`/`split`/`operator[]` APIs are kept; `find_by_order(k)` for `k >= size()` returns `end()`.

### OrderedMultiSet

- **Input:**
  - A GNU PBDS tree over `(key, insertion ID)` pairs, so equivalent keys stay in insertion order.
  - IDs in `[1, LLONG_MAX)` are never reused, even after `clear` or `rebuild`. At most `LLONG_MAX - 1` lifetime insertions and `INT_MAX` live elements are allowed (asserted). `C` is a stable strict weak order, and comparator equivalence determines key identity. Public state must not be edited directly.
- **Methods:**
  - `insert` returns its token `(key, ID)`, and `erase(token)` removes exactly that occurrence; an erased token returns false and can safely be retried within the current history. `eraseOne(x)` erases the earliest surviving equivalent occurrence, or returns false.
  - `lowerBound`/`upperBound` give the first element `>= x` / `> x`, and `prev(x)` the last element `<= x`; all three return `end()` when absent. Ranks and `findByOrder` follow `SortedVector` (a negative or out-of-range k gives `end()`).
  - `split(x, other)` asserts `&other != this` and calls PBDS `split` at `(x, LLONG_MAX)`: every element whose key compares greater than `x` moves to `other`, whose previous content is discarded (PBDS clears it first, so its old tokens become invalid), and elements with keys `<= x` stay. `other.next_id` becomes `max(other.next_id, next_id)`, so later inserts into either set cannot reuse a moved id.
  - `join(other)` asserts `&other != this` and that the keys of `other` all compare strictly greater, or all strictly less, than this set's keys (either side may be empty). The check is on keys, because PBDS compares `(key, id)` pairs and equal boundary keys would pass or throw `join_error` depending on the ids.
  - `join`: All elements move here, `other` is left empty, `next_id` becomes the larger of the two, and live tokens of both sides stay valid.
- **Changes:** `clear` is O(n) and `rebuild` O(n + k * log(k + 1)) with `k = a.size()`; both invalidate iterators and tokens but keep the ID history. Native PBDS iterator lifetime rules apply.
- **Valid Until:**
  - Copies keep existing tokens, and later histories are local to each copy. Assignment replaces the destination history and invalidates its old tokens. Tokens from unrelated or replaced histories must not be passed to `erase`.
  - `split`: Tokens of moved elements stay valid in `other` and those of kept elements in this set; a stale token of this set's history passed to `other` returns false.
  - `join`: Stale (erased) tokens of either side must not be passed after a join, since the two histories may share ids.
  - `split` and `join`: Both operations invalidate the iterators of both sets, and the comparators must be equivalent.
- **Cost:**
  - `join` is O(log(n + 1)) structure work.
  - Split cost is a recorded limit (user decision 2026-11-12, keep PBDS). The measurement is under Benchmarks.
  - PBDS `split` moves the subtrees above the split key one node at a time (`rb_tree_map_/split_join_fn_imps.hpp`); `bin_search_tree_/split_join_fn_imps.hpp` then counts the moved part with `std::distance` in GCC 14.4.1 (line 136) and in GCC 15.3.0 (`g++-15`, line 136) and reads the maintained subtree size in GCC 16.2.1 (line 138).
  - The GCC 15.2.0 file, the release AtCoder and Library Checker run, is byte-identical to 15.3.0's (checked 2026-11-27, see Sources), and the installed PBDS sources of 14.4.1 and 15.3.0 differ only in copyright lines and system-header pragmas, so the GCC 14.4.1 column of the measurement also stands for 15.x.
  - No worst case is proven, since the rotations of each `split_at_node` step can bring nodes from other subtrees onto the walk; the header's O(n * log(n + 1)) is the observed bound, not a guarantee. A caller who needs guaranteed fast splits uses row 19's treap.

### OrderedMultiSetOffline

- **Input:** An offline ordered multiset (user decision 2026-11-12: row 07 owns it; maspypy `ds/pbds.hpp` only comments that compression plus a BIT is much faster than PBDS, with no code): a `Fenwick<int>` of counts over the `CoordinateCompression` ranks of a universe fixed at construction, with m distinct classes.
- **Methods:**
  - `insert(x)` asserts that x is equivalent to a universe key and that fewer than `INT_MAX` elements are live. `eraseOne(x)` removes one equivalent occurrence or returns false (also for a key outside the universe).
  - `count`, `rank` (elements `< x`) and `upperRank` (elements `<= x`) accept any key. `findByOrder(k)` asserts `0 <= k < size()` and returns the universe representative of the k-th element, through `vector<T>::const_reference`.
  - `lowerBound`, `upperBound` and `prev` write the first element `>= x`, the first `> x` and the last `<= x` (as `OrderedMultiSet::prev`) to `res` and return true, or return false and leave `res` unchanged; `x` and `res` may alias, since the rank is taken before `res` is written.
  - Equivalent occurrences are indistinguishable: there are no tokens and no iteration. `clear` rebuilds the empty Fenwick in O(m); the universe stays. Copies are independent. `pick` is a protected helper, not an operation.
- **Cost:** Build is O(u * log(u + 1)) for a universe of u entries (duplicates included), every other operation O(log(m + 1)), memory O(u).
- **Why It Works:** The Fenwick holds the count of each class, so `rank(x)` is the prefix count over the classes below x (`CoordinateCompression::rank`) and `upperRank` the prefix through x's class. Since counts are nonnegative and `0 <= k < size()`, `Fenwick::upperBound(k)` is the first class whose prefix count exceeds k, the class of the k-th element, and its representative is `decode` of it.

### ConsecutivePairs

- **Input:** A set of distinct keys with the multiset of differences between neighbours (catalog survey 2026-11-27): `keys` is a `std::set<T>` and `gaps` a `std::multiset<T>`, both public members. `T` is totally ordered by `<` with `-`, and every difference of two keys must fit `T` (signed: keys within a range of width at most its maximum; unsigned: any keys).
- **Methods:**
  - `insert(x)` returns false and changes nothing when x is present; otherwise it replaces the gap between x's neighbours, if both exist, by the gaps to each neighbour present. `erase(x)` returns false when x is absent and otherwise undoes that.
  - `toggle(x)` inserts an absent x and erases a present one, and returns whether x is present afterwards. Each takes x by value, so x may be a key or gap of the structure itself (`insert(*gaps.begin())`), and is O(log(n + 1)).
  - `minGap(res)` and `maxGap(res)` write the least and greatest difference between consecutive keys and return true, or return false and leave `res` unchanged when fewer than two keys are present, in O(1).
- **Why It Works:** By induction the gap multiset equals the multiset of differences of consecutive keys, since inserting x between neighbours a < x < b replaces the consecutive pair (a, b) by (a, x) and (x, b) and changes no other pair, at an end only adds (a, x) or (x, b), and erasure is the inverse.

### Lite Forms

- `OrderedMultiSetOfflineLite`, the form in `007-ordered_set_lite.hpp` (`00-Guidelines/03-cpp.md`, Lite Forms) of `OrderedMultiSetOffline`, self-contained over `01-template.hpp`: the same Fenwick tree of counts over the sorted distinct keys of a universe fixed at construction, written inline (`cnt`, the protected helpers `add` and `sum`, and the descent of `Fenwick::upperBound` in `findByOrder`), with the same bounds and the same results on the shared domain.
  - It keeps every operation of the row's `OrderedMultiSetOffline`: the constructor over a universe (`vector<T>`, the folder's input convention, `00-notes.md`, Lite Forms), `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size` and `empty`, each with the contract of the full type above, and the `debugView` hook. `<<` is left out, since the hook prints the same values (`03-cpp.md`, Lite Forms); no operation was left out for lack of lines.
  - It drops the comparator: `T` (a template parameter without a default) is totally ordered by its `<`, keys are equal when neither is less (the universe is deduplicated with `==`, which must agree), and a class is one key.
  - It drops the `CoordinateCompression` and `Fenwick` dependencies, and `findByOrder` returns `T` by value instead of `vector<T>::const_reference`, so `bool` and other keys need no proxy.
  - `insert` asserts that x is a universe key and that fewer than `INT_MAX` elements are live; `findByOrder` asserts `0 <= k < size()`. `clear` refills the counts in O(m) and keeps their storage. `index` (the key's position or -1) and `pick` are protected helpers like the full type's.

### Printing

- `SortedVector`: `os << s` writes the stored values in sorted order, each through `T`'s own `<<`, separated by single spaces (nothing when empty), in O(n); the `debugView` hook (`03-cpp.md`, Printing) records `v` as one sequence. Both are hidden friends of `SortedVector`, which argument-dependent lookup finds through the base class, so `CoordinateCompression` prints its distinct representatives the same way.
- `OrderedSet`, `OrderedMap`: Both are aliases of a library type the header does not define, so they get no `<<` and no `debugView` hook of their own; their elements are printed by iterating them.
- `OrderedMultiSet`: `os << s` writes the keys in order (insertion order among equivalent keys), each through `T`'s own `<<`, separated by single spaces (nothing when empty), in O(n), without the insertion IDs; the `debugView` hook records the same keys as one sequence.
- `OrderedMultiSetOffline`: `os << s` writes the elements in order (each the universe representative of its class, repeated by its count), separated by single spaces (nothing when empty), through `findByOrder` in O(n * log(m + 1)); the `debugView` hook records the same elements as one sequence.
- `ConsecutivePairs`: `os << p` writes the keys in increasing order, separated by single spaces (nothing when empty), in O(n); the `debugView` hook records `keys: {...}` and `gaps: {...}` (the gap multiset in increasing order) on two lines.
- `OrderedMultiSetOfflineLite`: the `debugView` hook records the same text as the full type's for the same contents.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `OrderedMultiSetOfflineLite::add`: the Fenwick update of the key counts.
  - Guard, `for (; uint(i) < uint(cnt.size()); i |= i + 1)`: `insert` of a key outside the universe gives `index` -1, and with `NDEBUG` the `assert` before it is gone; `-1 | 0` is -1, so a signed bound would write `cnt[-1]` forever, while the unsigned one stops at once and changes no count. With assertions on, `insert` stops first. The tester's `NDEBUG` block inserts such a key.

## Feature-to-Test Map

`96-Local Testing/02-Data Structures/007-ordered_set_tester.py` runs the oracle suite `007-ordered_set_tester.cpp`, whose groups the table names; the runner, configurations and failure reporting are described in [00-notes.md](00-notes.md#foundations-rows-0108-ds01ds02).

| Operation | Test | Oracle |
|---|---|---|
| SortedVector `rank`, `upperRank`, `count`, `index`, `findByOrder`, `size`, `empty`, `rebuild`, `begin`..`end` | static group | A `std::multiset` oracle; static 3-symbol vectors through length 6 and stateful, descending, string, bool and int64-extreme keys |
| SortedVector and CoordinateCompression `minGeq`, `minGt`, `maxLeq`, `maxLt` | static group (`neighbours`) | A linear scan for the least or greatest qualifying stored value under the comparator, at every probe of every static case of both structures: the flag, comparator equivalence with the scan's value, the result being a stored element, `res` unchanged on false, and an aliased `minGeq(x, x)`; `pick` called through a derived test struct at -2, -1, `size()` and `size() + 1`. Covers exhaustive arrays with duplicates, the stateful descending and width comparators, signed extremes, `string`, `bool`, `pair` and `lll` keys, random narrow and full-width trials, a `std::greater<lng>` case with `LLONG_MIN` and `LLONG_MAX` and hand-computed answers, empty structures, and `CoordinateCompression<Box, BoxLess>` (no default constructor) |
| CoordinateCompression `encode`, `decode`, `rebuild`, iteration | static group | A `std::set` oracle; rebuild replacement against a `std::set` of the new values; 2 probes |
| CoordinateCompression `ranks`, `pointRange` | static group | Linear counts over the `std::set` classes: bulk ranks against the per-probe less-than count; for every ordered probe pair and all four closures, `a` equals the classes excluded on the left, `b` equals `max(a, classes admitted on the right)` and `b - a` the classes inside. Exhaustive arrays, stateful descending and width-equivalence comparators, strings, packed `bool`, composite pairs, 128-bit and int64-extreme keys, full-width random arrays, empty query; `range-order` probe |
| OrderedMultiSet `insert`, `erase`, `eraseOne`, `clear`, `rebuild`, `size`, `empty`, `begin`, `end`, `lowerBound`, `upperBound`, `prev`, `rank`, `upperRank`, `count`, `findByOrder` | dynamic-history and random groups | Five-action histories through depth 5 and 12 random histories of 180 operations against a sorted token vector; stale and exact tokens, copy and move, ID exhaustion; `prev` at every rank probe |
| Id limit, `pointRange` defaults | PBDS adapter group | `rebuild` ending exactly at `next_id = LLONG_MAX` and with `next_id = 2^62` succeeds; `pointRange(l, r)` without flags is `[rank(l), rank(r))` |
| OrderedSet, OrderedMap | PBDS adapter group | `std::set`/`std::map` with a stateful comparator |
| OrderedMultiSet `split`, `join` | split/join group | Per-set (key, id) token lists and `next_id`, checked after every step (contents, order, ranks, bounds, `prev`, `findByOrder`, erasing every token): exhaustive two-set histories over keys 0–2 with 22 actions (inserts and erases in both sets, splits both ways at -1..2, joins both ways when the keys are separated), depth 4; descending and width-2 comparators at depth 3; random trials of about 3000 elements (split into a non-empty set, round trips, inserts into both halves then join); a 1500-element sorted-insertion shape; last representable id, signed extremes, string and box keys |
| ConsecutivePairs `insert`, `erase`, `toggle`, `minGap`, `maxGap` | consecutive pairs group | A sorted vector of the live keys, whose adjacent differences are recomputed after every step (keys, the whole gap multiset, both gaps, the `false` status with `res` unchanged below two keys), with each operation's returned status: every history of the three actions on keys -2, 0, 1, 3, 4 through depth 4 (quick 3, stress 5; 15 actions a step); 30 random trials of 2,000 steps (quick 5 and 300, stress 120) over narrow ranges that repeat gaps, mid ranges and keys up to `LLONG_MAX / 2` in magnitude; copy independence; signed extremes and the width bound reached exactly (keys {0, `LLONG_MAX`} and {`LLONG_MIN`, -1}, split and merged); arguments aliasing a gap or key node in `insert`, `erase` and `toggle` (the review's use-after-free before x was taken by value); `ulng` keys at `ULLONG_MAX` and `double` keys |
| `<<`, `debugView` of `SortedVector`, `CoordinateCompression`, `OrderedMultiSet`, `OrderedMultiSetOffline`, `ConsecutivePairs` | `printing`, `offlinePrinting` | Literal text of a small value of each (duplicates in `SortedVector`, `OrderedMultiSet` and `OrderedMultiSetOffline`, string keys in `CoordinateCompression`, the two named lines of `ConsecutivePairs`) and of each empty value |
| OrderedMultiSetOffline `ctor (universe)`, `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size`, `empty` | offline group (`offlineTests`) | The live values in a plain vector, scanned linearly and stably sorted, checked after every step (size, every rank, select against the sorted values and membership in the universe, all three bounds with the unchanged `res` on a miss, the aliased `lowerBound(x, x)`): every universe of up to 3 keys over 0–3 (duplicates included) with ascending and descending comparators, and a width-2 comparator on all of them but four in five 3-key universes; every history of inserts, `eraseOne` of universe keys and of -1 and 4 (outside), and `clear`, through depth 3 (quick 2, stress 4); 20 random trials of 300 steps with random comparators and universes; copy independence, move, empty universe, string, `bool` and signed-extreme keys; 4 probes |
| OrderedMultiSetOfflineLite `ctor (universe)`, `insert`, `eraseOne`, `clear`, `count`, `rank`, `upperRank`, `findByOrder`, `lowerBound`, `upperBound`, `prev`, `size`, `empty`, `debugView` | `lite` | The offline group's template functions on the Lite form under the plain order alone: `offlineTests` (every universe of up to 3 keys over 0–3 with every history through depth 3, 20 random trials of 300 steps, copy, move, empty universe, string, `bool` and signed-extreme keys) and `offlinePrinting` (the `viewOf` literal text of duplicates, of an empty set and of string keys, which the full type's run checks with `printOf` too); 4 probes, one per kept assertion |

- There are 22 assertion probes: `id-exhaustion`, `rebuild-id-exhaustion`, `decode-end`, `decode-past-end` (index size + 1, where only the library's own assert prints glibc's form), `decode-negative`, `range-order`, `split-self`, `join-self`, `join-self-empty`, `join-overlap`, `join-equal-above`, `join-equal-below`, `offline-unknown-insert`, `offline-kth-end`, `offline-kth-negative`, `offline-size-limit` (live count set to `INT_MAX`), their Lite counterparts `lite-unknown-insert`, `lite-kth-end`, `lite-kth-negative` and `lite-size-limit`, and `sorted-max-size` and `multiset-rebuild-max-size`.
- The last two pass `INT_MAX + 1` packed bools (256 MiB) with a comparator that throws when called, so a build without the size assert fails at once instead of sorting or inserting them. Full and stress mode pass exactly `INT_MAX` packed bools to `SortedVector` and `OrderedMultiSet::rebuild` with that comparator and expect its exception, so the largest admitted size passes both asserts. "The last two" are `sorted-max-size` and `multiset-rebuild-max-size`.
- Erasure is checked by id plus comparator-equivalent key, since with a width comparator a token whose key is only equivalent erases the element.
- Checked builds of this suite use `_GLIBCXX_ASSERTIONS` instead of `_GLIBCXX_DEBUG`: GCC 16 PBDS `debug_map_base` default-constructs its diagnostic comparator, which can disagree with a valid supplied stateful comparator. A reproduced equivalence-width example aborts only in that debug layer; all comparator oracle cases remain in the checked suite. This is an instrumentation limit, not a skipped feature.

## Commands and Results

2026-12-20 to 2026-12-21 (SUP35), Linux x86-64, Intel Core i9-11900H, GNU++20, GCC 16.2.1 and GCC 14.4.1, `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6`. The counts of checks come from the runs of 2026-11-28 (DS02 `/finish`, follow-up 2).

| Run | Result |
|---|---|
| full, GCC 16.2.1 | PASS, 3 configurations; peak 1549 MB. On 2026-11-28 (seed 20261128): 39,052,153 checks per configuration, 18 probes |
| full, GCC 14.4.1 | PASS; peak 1579 MB |
| stress, one round | PASS; peak 1036 MB. On 2026-11-28 (seed 11): 182,708,765 checks; ASan-UBSan run 224 s of the 720 s limit |
| extraction `ops`, `testers` and `lite` | PASS. On 2026-11-28: 57 operations in 44 extractions on g++ and g++-14, 0 failures |
| `02-integration.py` | PASS, 840 s; peak 6836 MB |
| the quick runs of the 40 testers that include a converted header, the tool testers, the workspace check, the validator and the brace check | PASS |

```bash
python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 20261128      # CXX=g++-14 for the floor
python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode stress --seed 11
python3 '96-Local Testing/05-extraction.py' ops --mode full --filter '02-Data Structures/007-ordered_set.hpp'
python3 '96-Local Testing/05-extraction.py' testers --mode full --filter 007-ordered_set_tester
python3 '96-Local Testing/02-integration.py'
```

Coverage run (2026-12-21, header blob `05c0ab95a279`; `05-testing.md`, Coverage), the stage `007-ordered_set coverage`:

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 156 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 57 branches, 10 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 18, 67, 80, 120, 134, 144, 148, 198 and 211, which the checked build's `--invalid` probes reach in processes the coverage run does not count; line 64: the outcome `this->cmp(y, x)` of `same` in `CoordinateCompression::rebuild`: `unique` passes neighbours of the sorted vector, where y never precedes x, so the first test alone decides; the second keeps `same` an equivalence, as `unique` requires. (Line numbers of the header after the move of 2026-12-24, `Machine code` line.)

Coverage run (2026-12-21, lite blob `f945e1748809`; `05-testing.md`, Coverage), the stage `007-ordered_set coverage` (its Lite form, in the same builds):

```
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>      # 43 lines with a counter in 2 builds, 0 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/007-ordered_set_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 14 branches, 2 with an outcome never taken
```

Listed as never run or never taken: the failure paths of the assertions at lines 25 and 38, which the checked build's `--invalid` probes reach in processes the coverage run does not count.

The move of 2026-12-23 (SUP51), the stage `007-ordered_set moved`:

Machine code (2026-12-23, header blob `db2c43a0fe64`, base blob `05c0ab95a279`): identical against 1ceac4634c98, 3 builds, 2812 functions identical, 0 printing functions differ, g++-15 15.3.0

## Benchmarks

### The Cost of split and join

`96-Local Testing/02-Data Structures/007-ordered_set_benchmark.py` (2026-11-12, i9-11900H, Linux x86-64, `-O2 -DNDEBUG`, seed 20261112, run alone): `OrderedMultiSet<int>` of keys 0..n-1 inserted sorted or shuffled, a fresh tree per run, one `split(fraction * n)` then `join` back, results checked; median of 5 runs; raw log `007-ordered_set_benchmark.json` (git-ignored). n = 2^20:

| Insertion order, moved part | split, GCC 16.2.1 | split, GCC 14.4.1 |
|---|---|---|
| shuffled, 0.1% moved | 6.1 µs | 110 µs |
| shuffled, half moved | 14.7 µs | 54.3 ms |
| shuffled, all but 0.1% moved | 216 µs | 115 ms |
| sorted, 0.1% moved | 7.4 µs | 11.7 µs |
| sorted, half moved | 79.0 ms | 80.5 ms |
| sorted, all but 0.1% moved | 0.99 ms | 12.3 ms |

**Conclusion:** On shuffled trees GCC 16 is near polylogarithmic and GCC 14 linear in the moved part. After sorted insertion a midpoint split costs about 150 ns per moved element on both (medians 2.77, 14.7, 79.0 ms for n = 2^16, 2^18, 2^20 on GCC 16; 2.79, 15.7, 80.5 ms on GCC 14). `join` stayed at 0.5–2.6 µs on both.

The move of 2026-12-24 (SUP51), the stage `007-ordered_set moved`; the line numbers above are those after it:

Machine code (2026-12-24, header blob `35201f9ed83f`, base blob `db2c43a0fe64`): identical against 2b2b72bd86e9, 3 builds, 2812 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-24, lite blob `5b25487def56`, base blob `f945e1748809`): identical against 2b2b72bd86e9, 3 builds, 2812 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, header blob `b0b64a552ff7`, base blob `35201f9ed83f`): identical against ed5217f1f54a, 3 builds, 2812 functions identical, 0 printing functions differ, g++-15 15.3.0

Machine code (2026-12-25, lite blob `7e708f96c068`, base blob `5b25487def56`): identical against ed5217f1f54a, 3 builds, 2812 functions identical, 0 printing functions differ, g++-15 15.3.0

## Sources

References inspected on 2026-09-27; the DS02 rows on 2026-11-12 ([00-sources.md](00-sources.md#fetched-2026-11-12-ds02-sweep)).

| Source | Use |
|---|---|
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf), saved repository edition, chapter 4 | PBDS. |
| [KACTL](https://github.com/kth-competitive-programming/kactl), saved repository PDF | OrderStatisticTree reference. |
| Installed GCC16 PBDS `tree_policy.hpp` and `order_statistics_imp.hpp` | Strict comparator ordering, `order_of_key` and out-of-range `find_by_order` semantics. |
| [libstdc++ PBDS `split_join_fn_imps.hpp`](https://raw.githubusercontent.com/gcc-mirror/gcc/master/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp) and the installed GCC 16 `rb_tree_map_/split_join_fn_imps.hpp` | `split` clears `other` and moves the keys above the split key node by node; `join` needs separated ranges: `OrderedMultiSet::split`, `join` and the recorded split limit. |
| [GCC 15.2.0 `bin_search_tree_/split_join_fn_imps.hpp`](https://github.com/gcc-mirror/gcc/blob/releases/gcc-15.2.0/libstdc++-v3/include/ext/pb_ds/detail/bin_search_tree_/split_join_fn_imps.hpp), filed as `95-Resources/14-Web Pages/030-gcc_15_2_0-pbds_bst_split_join.hpp`, SHA-256 `0a26b881153733ecb3df9ec01eb1d9ea816c6d266762d1b5316e7a7565b5921f`, whole file (153 lines) | Identical to the installed GCC 15.3.0 file; line 136 counts the moved part with `std::distance`: the recorded split limit. |
| [maspypy ds/pbds.hpp](https://maspypy.github.io/library/ds/pbds.hpp) | Offline ordered multiset as a Fenwick over compressed ranks: `OrderedMultiSetOffline`. |
| [suisen coordinate_compressor](https://suisen-cp.github.io/cp-library-cpp/library/util/coordinate_compressor.hpp) | `min_geq`/`max_leq`: the neighbour queries `minGeq`, `minGt`, `maxLeq`, `maxLt` (fetch record in `06-Miscellaneous/Docs/00-sources.md`). |

## Limits and Handoffs

- `OrderedMultiSet::split` has no proven worst case; the header's O(n * log(n + 1)) is the observed bound, and row 19's treap is the guaranteed alternative (recorded limit, user decision 2026-11-12; see Contracts).

## Aliases

discretization (OI Wiki: 离散化), coordinate compression, order statistic tree, 坐标压缩, 平板电视, 名次树, 顺序统计树, 有序集合, 查询排名, min_geq, max_leq, successor, predecessor, 前驱, 后继; pbds split, pbds join, 分裂合并; offline ordered multiset, Fenwick order statistics, consecutive pairs, adjacent differences, minimum gap, 相邻差值, 最小间距, BIT kth element, 权值树状数组, 树状数组求第 k 小.

## History

- 2026-09-27: original DS02 verification; full suites, quick discovery run, integration and consistency passed.
- 2026-10-07: DS02 re-audit, 11 findings fixed; CoordinateCompression `decode`, OrderedMultiSet `prev` and the `OrderedMap` alias added; full and stress passed on g++. The independent review confirmed findings 2–24 fixed, accepted the contract-based resolution of finding 1 and raised five findings, all fixed.
- 2026-10-12: MI01/MI02 prune moved `ranks` and `pointRange` into CoordinateCompression with linear-count oracles, the moved `Compression` cases and the `range-order` probe; full passed on g++ and g++-14.
- 2026-10-13: DS02 prune rerun, header and tests unchanged; full (seed 20261013) passed on g++ and g++-14.
- 2026-11-07: SUP24 added the search aliases, including common Chinese names of the row's operations (Simplified, and Taiwan or Hong Kong terms where they differ); no code or test change.
- 2026-11-10: SUP25 test speed (SUP25): builds moved to the shared contest runner `_00_contest_runner.py` and its ccache `Builder`, warnings `-Wall -Wextra -Wconversion -Werror`, the 10 s quick bound; full and stress inputs and checks unchanged; the library-wide runs passed.
- 2026-11-12: DS02 added `OrderedMultiSet::split` and `join` (PBDS split cost measured on GCC 16 and 14); the independent review passed this header; full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-12: DS02 `/finish` added `OrderedMultiSetOffline` (row 07 owns it, user decision) and recorded the split cost as a limit with the committed benchmark driver and medians (user decision); full on g++ and g++-14, stress, extraction, integration and consistency passed.
- 2026-11-17: MI02 `/finish` added SortedVector `minGeq`, `minGt`, `maxLeq` and `maxLt` (inherited by CoordinateCompression) in this DS02 file, with the user's yes; the review's public-helper gap closed by renaming the helper `pick` and testing it out of range; full and stress passed on g++ and g++-14.
- 2026-11-27: DS02 limits recheck: the scope boundaries moved from Limits and Handoffs to Contracts (Scope); the split cost limit stays (user decision 2026-11-12), with the GCC 15.2.0 and 15.3.0 PBDS split sources checked (the 15.2.0 file filed); headers and tests unchanged.
- 2026-11-28: DS02 `/finish` follow-up 2 (omission sweep 2026-11-27): `ConsecutivePairs` added with its oracle group; the review found a use-after-free when the argument aliases a gap node (`const T &` read after the node's erasure), fixed by taking keys by value, with aliasing and width-bound tests.
- 2026-11-28: tests added: probes `decode-past-end`, `join-self-empty`, `offline-size-limit`, `sorted-max-size`, `multiset-rebuild-max-size`, the `pointRange` default check, the id-limit rebuilds, the largest-size checks, `pick` out of range.
- 2026-12-20: SUP35 conversion (2026-12-20 to 2026-12-21; `03-cpp.md`, Comments, Conversion), in its four steps. Comments and layout: on the header as that step left it, `python3 '96-Local Testing/06-compare.py' tokens` against commit e3d16c3, the last before the conversion, gave IDENTICAL. Access: the helpers stand under `protected:` (2 structs). Printing: `<<` and the `debugView` hook, with the printing test of the tester. Contracts: `## Contracts` above. Then `python3 '96-Local Testing/07-checks.py' --headers <the 17 converted headers of this folder> --jobs 6` passed every stage of this header: the tester in full mode on g++ 16.2.1 (peak 1549 MB) and g++-14 (peak 1579 MB), one stress round (peak 1036 MB), extraction `ops`, `testers` and `lite`, and the coverage run. The shared stages passed in the same run: `02-integration.py` (840 s, peak 6836 MB), the quick runs of the 40 testers that include a converted header, the testers of the plan, hook, grab and migration tools, the workspace check, the validator and the brace check; the consistency tool's tester, which had counted rows while the tree changed, passed on its rerun of 2026-12-21.
- 2026-12-21: `CoordinateCompression::rebuild` briefly dropped the second half of its neighbour test, `!cmp(y, x)`, which never fails after sorting; the review restored it, since `unique` takes an equivalence, so the header is again blob `05c0ab95a279`.
- 2026-12-21: SUP35 review: three `@reviewer` passes over the folder's conversion, each on a third of its headers, led to these changes here: `OrderedMultiSetOfflineLite::add` stops at the end of its counts when the key lies outside the universe (tagged, with its item under Internals, and tested under NDEBUG). `python3 '96-Local Testing/07-checks.py' --headers <the 14 headers the review changed> --jobs 6` (190 stages) then passed the full runs on g++ 16.2.1 and g++-14, the stress round, extraction `ops`, `testers` and `lite`, and the coverage run. Its stress round timed out there at 720 s in the ASan-UBSan build while six stages and another session's checks shared the machine, and passed when rerun alone the same day (ASan-UBSan 252 s).
- 2026-12-23: SUP51: the Overview, the group labels of `SortedVector` and `OrderedMultiSet` with their methods in the order of the groups (only blocks moved), and the rest of this document in the shape of `02-structure.md` (Header Documents). The run tables of 2026-11-10 (SUP25) and 2026-11-28 left Commands and Results, which keeps the latest run; git holds them. The Overview was rewritten on 2026-12-24 after the user's review. Its first reader read 182 items and failed 2, with all tasks right; the second read the 8 changed items and failed 1; the last read 4 later changes and failed none. After the final review of the same day, a new reader read the 11 changed items and failed 1; the last one read 4 of them again and failed none. Readers saw all of its text ([00-layout.md](<../../96-Local Testing/Docs/00-layout.md>), One-Pass Tests).
