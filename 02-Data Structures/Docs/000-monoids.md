# 000-monoids.hpp — Evidence

Package DS05. The header replaces the unchanged extractions `MonAlg`/`MonBin`/`MonGcd`/`MonSar`/`MonSet` (`OLD/algorithms.cpp:937–1316`) with presets, adapters and acted presets for the monoid rule of `03-cpp.md` (API Contracts).

## Contracts

### Monoid Contract

`op` is associative and `e()` a two-sided identity. An acted monoid satisfies `mapping(id(), x) == x`, `mapping(composition(f, g), x) == mapping(f, mapping(g, x))`, `mapping(f, op(x, y)) == op(mapping(f, x), mapping(f, y))` and `mapping(f, e()) == e()`; the last is a length or sentinel guard, which lets row 13's dynamic trees treat untouched ranges as identities. Dual consumers use only `F`, `composition` and `id`; `SparseTable` and a semigroup `DisjointSparseTable` use only `S` and `op`. Members are `static` (every preset, so `Type<T>::op` works) or `const` members reading runtime state (a modulus, a key array, a comparator flag). `M` must be move-constructible (a deleted move constructor is not supported), default-constructible only when `mon` is omitted, and add no size when empty (asserted for `LazySegmentTree`, `SegmentTree` and `DualSegmentTree<MonoidAction<...>>`). Consumers: rows 03, 04, 06, 09 (`RollbackDSUAggregate`), 11, 12, 13, 14, 15, 17, 18, 19, 28, 29 (groups), 30, 34 (`SqrtTree`) and 65 (`ComponentSumDSU`, `DualDSU`); Graphs `007-lca.hpp` (`LCAFold`), `011-functionalgraph.hpp` (`FunctionalGraphFold`, `cycleAggregate`, `cycleAggregates`) and `016-centroiddecomposition.hpp` (`ContourFold`, `ContourApply`).

### Group Contract

A group is a monoid with `inv(a)`, a two-sided inverse: `op(a, inv(a)) == op(inv(a), a) == e()`; `op` need not commute. The group presets are `Sum<T>` (`inv` is `T(-a)`: signed values other than the lowest, while unsigned and modular `T` wrap) and `Xor<T>` (`inv(a) = a`). A multiplicative group has no preset, because zero has no inverse; a caller's struct over units supplies one. Consumers: row 29 (`WeightedDSU`, `RollbackWeightedDSU`), which also needs `==` on `S`, and row 65 (`DualDSU`). `PermutationComposite<K>` is the noncommutative group preset.

### monoidPow

`monoidPow(x, k, m = {})` is `x` combined `k` times under `m.op`, `e()` for `k = 0`, in at most `2 * bit_width(abs(k))` calls of `op`; no intermediate holds more than `abs(k)` factors, so a value that fits for `abs(k)` never overflows on the way. A group (a monoid with `inv`) takes any `k`, `LLONG_MIN` included: the inverse is raised to `abs(k)`. Without `inv`, `k < 0` is asserted against, and with `NDEBUG` returns the power `abs(k)`. The type `M` comes from the argument `m` or is written out, `monoidPow<Mul<mint>>(x, k)`. It is a free function by user decision 2026-12-22 (`03-cpp.md`, API Contracts), defined in `monoid_detail`.

### Adapters

| Adapter | Construction | Meaning and domain |
|---|---|---|
| `Monoid<T, Op>` | `Monoid{unit, f}` (CTAD; write `lng(0)`, not `0`, so `T` matches the tree's values) | `op = f`, `e = unit`; `f` associative with identity `unit`; capturing lambdas carry runtime state |
| `ActedMonoid<M, U, Map, Comp>` | `ActedMonoid{m, noop, act, compose}` | extends monoid `m` with `mapping = act(f, x)`, `composition = compose(f, g)` (`f` after `g`), `id = noop` |
| `OptionalMonoid<M>` | `OptionalMonoid<M>{}` or `OptionalMonoid{m}` | adds an identity to a semigroup: `S = optional<M::S>`, the empty optional is `e()`; `M` needs only `S` and `op` |
| `PairMonoid<A, B>` | `PairMonoid<A, B>{}` or `PairMonoid{a, b}` | `S = pair<A::S, B::S>`, componentwise |
| `ArrayMonoid<M, K>` | `ArrayMonoid<M, K>{}` | `S = array<M::S, K>`, componentwise; `M::S` default-constructible |
| `PrefixFold<M, N>` | `PrefixFold<M, N>{}` or `PrefixFold{m, k}`, `leaf(x)` | `S {total, best}`: the `M`-product and the `N`-fold of the products of all prefixes, the empty one included (`PrefixFold<Sum<T>, Max<T>>`: the best prefix sum, at least 0). `N` works on `M`'s values, is idempotent, and `M` distributes over it from the left; `N`'s own identity is never used |
| `Opposite<M>` | `Opposite<M>{}` or `Opposite{m}` | `op(a, b) = M::op(b, a)`: products read right to left; keeps an acted `M`'s action; `Opposite<MinIndex<T>>` gives the rightmost minimum |
| `Reversible<M>` | `Reversible<M>{}` | `S {x, y}` holds the product and the reversed product, `reverse(s)` swaps them (the `ImplicitTreap` reverse hook), `leaf(v) = {v, v}`; an acted `M` acts on both halves |
| `MonoidAction<M>` | `MonoidAction<M>{}` or `MonoidAction{m}` | `M`'s values as dual-tree actions: `F = S`, `composition(f, g) = op(g, f)` (older first), `id = e`; covers range add, chmax, affine, clamp and bitwise point-get trees, and lambdas through `MonoidAction{Monoid{...}}`; where `M` has `eval`, `mapping` is `eval`, which `get(p, x)` of the dual trees uses |
| `RangeAssignFlip<M>` | `RangeAssignFlip<M>{}`, `leaf(bit)`, `assign(bit)`, `flip()` | acted monoid over 0/1 sequences: `S {x, y, len}` keeps `M`'s fold of the bits and of their complement; `F {assign, flip}` sets every bit to `assign` (unless `-1`), then flips; `M` needs a static `leaf(bit)`; an assigning mapping costs `O(log(len))` calls of `M` (power by squaring), so a range assignment is `O(log(n)^2)` |

### Order in the Header

The presets stand in groups, from single values to actions (user decision 2026-12-23), and the inventory row and the tables below keep the same order. The header holds no headings, since `03-cpp.md` (Comments) allows none, and the group names stand here instead (user decision 2026-12-23); a new preset joins its group.

1. **Single Values.** `Sum`, `Mul`, `Min`, `Max`, `MinMax`, `Gcd`, `Lcm`, `Xor`, `And`, `Or`.
2. **Extremes with Detail.** `MinIndex`, `MaxIndex`, `MinCount`, `MaxCount`, `Max2`, `TopK`, `TopKDistinct`.
3. **Sequences.** `MaxSubarray`, `MaxGain`, `RunCount`, `LongestRun`, `BracketBalance`, `MajorityVote`.
4. **Functions under Composition.** `Assign`, `AffineComposite`, `AddChminChmax`, `BitwiseComposite`, `AddFloorDivComposite`, `PermutationComposite`.
5. **Matrices and Tables.** `MatrixProduct`, `MaxPlusMatrix`, `TableMonoid`.
6. **Adapters.** `Monoid` to `MonoidAction`.
7. **Acted Presets by Action.** Add, with progressions and history; affine and linear maps; assign and flip; bitwise; gcd and lcm; clamp.

### Internals

Notes on the internals the header's comments no longer hold, by declaration (`03-cpp.md`, Comments).

- `AddFloorDivComposite::floorDiv`
  - Guard, `return {0, std::clamp<lng>(d, 1, LIM), 0}`: with `NDEBUG` a divisor outside `[1, LIM]` is moved to its nearer end, so that a later `op` or `eval` never divides by 0.

### Plain Presets

`T` may be narrower than `int`: every result is converted back to `T`, while a product or a sum of products is computed on `int` and must fit it.

`leaf` builders exist where a leaf needs derived fields (lengths, indices, counts); function composites take their builders or `{a, b}` directly. Every value bound is part of the domain.

| Preset | `S` | Identity | Domain and notes |
|---|---|---|---|
| `Sum<T>`, `Mul<T>` | `T` | `T(0)`, `T(1)` | ring or modular `T`; `Sum::inv` is negation |
| `Min<T>`, `Max<T>` | `T` | numeric max, lowest; `inf`, `-inf` where `T` has infinities | `T` with numeric limits; infinite values allowed |
| `MinMax<T>` | `{mn, mx}` | `mn > mx` | as `Min`/`Max` |
| `Gcd<T>`, `Lcm<T>` | `T` | `0`, `1` | values `>= 0` (gcd) and `>= 1` with every lcm fitting `T` (lcm); `gcd(0, x) = abs(x)` breaks the identity on negative values |
| `Xor<T>`, `And<T>`, `Or<T>` | `T` | `0`, all ones, `0` | integral `T`; `Xor::inv` is the identity map |
| `MinIndex<T, Less>`, `MaxIndex<T>` | `{x, i}` | `i = -1` | leftmost extreme under `Less`; `leaf(i, x)` |
| `MinCount<T, Less>`, `MaxCount<T>` | `{x, cnt}` | `cnt = 0` | extreme and its multiplicity |
| `Max2<T>` | `{x1, c1, x2, c2}` | counts `0` | two largest distinct values with multiplicities (count 0 marks absence); the smallest two are `Max2` on negated values |
| `TopK<T, K, Less>` | `{x[K], cnt}` | `cnt = 0` | the `K` largest values under `Less` in descending order, duplicates kept, the first `cnt` present; `std::greater<T>` gives the `K` smallest, `T = pair<value, index>` the positions; `leaf(x)`; `O(K)` per `op` (user decision of the 2026-12-11 restructure discussion) |
| `TopKDistinct<T, U, K, Less>` | `{(x, key)[K], cnt}` | `cnt = 0` | the best value of each of the `K` best keys, as pairs in descending order of value; equal values stand left to right, so `op` commutes only up to ties; `leaf(x, key)`; `O(K^2)` per `op` |
| `MaxSubarray<T>` | `{sum, pre, suf, best, len}` | `len = 0` | best nonempty subarray, prefix and suffix; minimum subarray on negated values |
| `MaxGain<T>` | `{mn, mx, best}` | `mn > mx` | `best = max a[j] - a[i]` over `i <= j` (0 for one element); differences fit `T` |
| `RunCount<T>` | `{first, last, runs}` | `runs = 0` | maximal blocks of equal values, with the end values (blocks of ones in a 0/1 sequence are `(runs + first + last) / 2`) |
| `LongestRun` | `{len, ones, pre, suf, best}` | all `0` | 0/1 sequences: ones and the longest prefix, suffix and overall runs of ones |
| `BracketBalance` | `{open, close}` | `{0, 0}` | unmatched `(` and `)`; balanced iff both are 0, and `len - open - close` characters match |
| `MajorityVote<T>` | `{x, cnt}` | `cnt = 0` | Boyer–Moore candidate. `op` is not associative: every bracketing returns the strict majority of the range when one exists and an arbitrary value otherwise, so the caller verifies the candidate's count (for example with per-value position lists). The only preset outside the associativity contract, adopted by user decision. |
| `Assign<T>` | `{assign, x}` | `assign = false` | the last assignment wins; every value of `T` can be assigned; `eval(f, x)`, `assign(x)`; needs `T()` |
| `AffineComposite<T>` | `{a, b}` (`x -> a x + b`) | `{1, 0}` | `op(f, g)` applies `f` first (Library Checker order); `eval(f, x)`; defaulted `operator==` when `T` has one, so row 18 skips copies under the identity action of the affine presets (user decision 2026-10-27, DS23) |
| `AddChminChmax<T>` | `{a, lo, hi}` (`x -> max(min(x + a, hi), lo)`) | `{0, lowest, max}` | composite of add, chmin, chmax and assign (`add`, `chmin`, `chmax`, `assign`, `eval`); values and shifted bounds stay strictly inside (lowest, max), the sentinels, and every sum of consecutive adds fits `W = common_type_t<T, lng>`, alone and plus each of them, which on `lng` always holds while values and sums stay below `2^62` in absolute value (user decision 2026-12-23: a check for the overflow beyond took 2,950 million cycles in place of 2,020, `perf stat` user cycles on GCC 16.2.1 `-O2`, 7 trees of 20,000 elements with 200,000 random range updates and queries each). `add` takes a `W`, so `add(-3)` subtracts on `uint`; on `ulng` it wraps |
| `BitwiseComposite<T = ulng>` | `{a, b}` (`x -> (x & a) ^ b`) | `{~0, 0}` | composite of and, or, xor and assign (`andWith`, `orWith`, `xorWith`, `assign`, `eval`) |
| `AddFloorDivComposite` | `{a, b, c}` (`x -> floor((x + a) / b) + c`, `0 <= a < b`) | `{0, 1, 0}` | composite of additions and floor divisions (`add`, `floorDiv` with a divisor in `[1, 2^62]`, `eval`) on `lng`. The start value, the value every composite gives at 0 and every intermediate value stay strictly inside `(-2^61, 2^61)`; `op` works in 128 bits, and a divisor past `LIM = 2^62` is replaced by `LIM` |
| `PermutationComposite<K>` | `array<int, K>` | `i -> i` | `op(f, g)` applies `f` first; `inv`, `eval(f, i)`; the values are a permutation of `[0, K)` |
| `MatrixProduct<T, K>` | `array<array<T, K>, K>` | identity matrix | ring `T`; `op(a, b) = a * b` in `O(K^3)` |
| `MaxPlusMatrix<T, K>` | `array<array<T, K>, K>` | `0` diagonal, lowest elsewhere | `(max, +)` product for segment-tree DP; numeric lowest means no entry; finite sums fit `T` and stay above it; min-plus on negated entries |
| `TableMonoid` | `int` | `unit` | elements of a finite monoid by index, `op(a, b) = table[a][b]`; built as `TableMonoid{table, unit}`; the table is associative and `unit` its identity |

### Acted Presets

Actions are composed before they meet a value, so every composition must fit `T` beside the values: the sum of adds a node can collect, the product and the offset of affine maps. `AddChminChmax` keeps its sum in `common_type_t<T, lng>`, so on `int` it is bounded by `lng` alone.

Costs beside `O(log(n))` calls: an assignment of `RangeAssignRangeComposite`, `RangeAssignRangeProduct` or an assigning `RangeAssignFlip` costs `O(log(n)^2)`; `RangeAndOrXorRangeSum` costs `O(B)` a node, and `RangeLinearRangeSum` `O(K^3)` a composition.

Every preset but `RangeLinearRangeSum` has action builders; `F` is listed by meaning. The sum family shares `monoid_detail::SumLen<T>` (`{sum, len}`). A preset marked "on `X`" reuses plain preset `X`'s `S`, `op`, `e` and `leaf`, and composition reuses `AffineComposite`, `AddChminChmax`, `BitwiseComposite` or `MatrixProduct` where `F` is theirs.

| Preset | `S` | `F` and builders | Domain and notes |
|---|---|---|---|
| `RangeAddRangeSum<T>` | `SumLen` | add (`add`) | commutative ring `T`; `len` is a `T` so the dynamic tree can hold 2^62 points; a leaf may carry a weight as `len` (weighted range add) |
| `RangeAddRangeMin<T>`, `RangeAddRangeMax<T>` | on `Min`, `Max` | add (`add`) | values stay strictly inside the identity sentinel |
| `RangeAddRangeMinIndex<T, Less>`, `RangeAddRangeMaxIndex<T>` | on `MinIndex`, `MaxIndex` | add (`add`) | leftmost extreme |
| `RangeAddRangeMinCount<T, Less>`, `RangeAddRangeMaxCount<T>` | on `MinCount`, `MaxCount` | add (`add`) | extreme and multiplicity (rectangle-union sweeps, count of zeros) |
| `RangeAddRangeTopKCount<T, K>` | `{x[K], cnt[K], size}` | add (`add`) | the `K` largest distinct values with their total weights, descending, the first `size` present; `leaf(x, w = 1)`; `O(K)` per call; `K = 1` is `RangeAddRangeMaxCount` |
| `RangeArithmeticAddRangeSum<T>` | `{sum, len, idx}` | `{b, d}` adds `b + d i` (`progression(l, a, d)` adds `a + d (i - l)`) | `leaf(i, x)` |
| `RangeAddRangeHistoricMax<T>` | `{x, h}` | add (`add`) | `x` the maximum, `h` the largest value any element of the range has held since its `leaf`, its first value included; a point `set` starts a new history |
| `RangeAddRangeHistoricSum<T>` | `{sum, h, len}` | add (`add`), record (`tick`) | `tick()` adds each covered value to its history, on any range; histories start at 0, so LOJ 193, whose history starts at the array, ticks once after the build |
| `RangeAddAssignRangeMaxHistoricMax<T>` | on `RangeAddRangeHistoricMax` | add, assign (`add`, `assign`) | Luogu P4314; the maximum of values held after each action |
| `RangeAffineRangeSum<T>` | `SumLen` | `x -> a x + b` (`affine`) | add, multiply and assign are affine maps |
| `RangeAffineRangeSumSquares<T>` | `{sum, sq, len}` | `x -> a x + b` (`affine`) | `sq' = a^2 sq + 2ab sum + b^2 len`; variance is `sq / len - (sum / len)^2` |
| `RangeAffineRangePowerSums<T, K>` | `array<T, K>` | `x -> a x + b` (`affine`) | `S[i]` is the sum of the `i`-th powers for `i < K`, so `S[0]` counts the elements; mapping `O(K^2)`, composition `O(1)` (`RangeLinearRangeSum` composes in `O(K^3)`); add and assignment are affine maps |
| `RangeAffineRangeSumMinMaxIndex<T>` | `{sum, mx, mn, len, lo, mxi, mni}` | `x -> a x + b` (`affine`) | any sign of `a`: negative swaps min/max and their indices, zero assigns and points both indices at `lo`; ties leftmost; `len = 0` marks the identity |
| `RangeLinearRangeSum<T, K>` | `array<T, K>` (sums of K-vectors) | `K x K` matrix acting as `F * x`, composition `F * G`; the matrix is the action, so there is no builder | commutative ring `T`; covers sums of products under two adds (`K = 4` over `(1, a, b, ab)`), Fibonacci values under exponent add, power sums under add or assignment and weighted sums; mapping `O(K^2)`, composition `O(K^3)` |
| `RangeAssignRangeSum<T>` | `SumLen` | `{assign, x}` (`assign`) | newer assignment wins |
| `RangeAssignRangeComposite<T>` | `{a, b, len}` | `{assign, a, b}` (`assign`) | `op(p, q)` applies `p` first; `mapping` powers the assigned map by squaring only while bits of `len` remain, so a range assignment costs `O(log(n)^2)`; `leaf(a, b)` |
| `RangeAssignRangeProduct<M>` | `{x, len}` | `Assign<M::S>` (`assign`) | range assignment under any monoid `M`, stored as `m`; `mapping` calls `monoidPow`, so a range assignment costs `O(log(n)^2)` calls of `M` |
| `RangeAssignRangeMaxSubarray<T>` | on `MaxSubarray` | `{assign, x}` (`assign`) | |
| `RangeAssignRangeRunCount<T>` | on `RunCount` | `{assign, x}` (`assign`) | range painting with block counts (SDOI2011 coloring) |
| `RangeFlipRangeInversion` | `{zero, one, inv}` (`lng`) | flip (`flip`) | 0/1 sequences; inversions count a one before a zero; `leaf(bit)` (AtCoder practice2 L) |
| `RangeAndOrXorRangeAndOrXor<T = ulng>` | `{band, bor, bxor, len}` | `BitwiseComposite` (`andWith`, `orWith`, `xorWith`, `assign`) | exact per-bit case split; `len` parity handles xor |
| `RangeAndOrXorRangeSum<T = ulng, B>` | `{cnt[B], len}` | `BitwiseComposite` (same builders) | values in `[0, 2^B)`; per-bit counts make and/or/xor/assign exact on the sum, `O(B)` per call; `sum(s)` is the range sum modulo `2^w` for unsigned `T`; a node holds `B + 1` counters (520 bytes at the default `B = 64`, so a lazy tree over 2^18 points needs about 270 MB: pick `B` from the value range) |
| `RangeGcdLcmRangeGcdLcm<T, LCM = false>` | `{g, l, len}` | `x -> lcm(gcd(x, a), b)` (`gcdWith`, `lcmWith`, `assign`) | values `>= 0`; `l` is kept only when `LCM`, and every lcm of applied operands must fit `T` |
| `RangeAddChminChmaxRangeMinMax<T>` | on `MinMax` | `AddChminChmax` (`add`, `chmin`, `chmax`, `assign`) | the clamp map is monotone, so it maps min to min and max to max exactly (range sum under chmin needs beats, row 14) |

### Legacy Mapping

| Old | New |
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

### Aliases

Catalog names covered by the presets above (sweeps of 2026-10-17): maspypy `minidx`/`maxidx`/`minmincnt`/`minmax`/`affine`/`monoid_reverse`/`add_pair`/`summax`/`summin` (`MinIndex`, `MaxIndex`, `MinCount`, `MinMax`, `AffineComposite`, `Opposite`, `PairMonoid`), `sum_mul`, `min_assign`, `max_assign`, `minmax_add`, `summax_assign`, `summin_add`, `cntsum_add`, `cntsum_affine` (the affine presets), `max_max`/`min_min` (`MonoidAction<Max>`/`<Min>` on a dual tree, `RangeAddChminChmaxRangeMinMax` on a lazy tree), `add_array` (`ArrayMonoid<Sum>`), `from_monoid` (`MonoidAction`); ei1333 `LambdaMonoid`, `LambdaActedMonoid`, `Act` (`Monoid`, `ActedMonoid`, `MonoidAction{Monoid{...}}`); suisen `AffineClamp` (`AffineComposite` then `AddChminChmax`); Nyaan `Update*` presets and KACTL's add/set/max node (assign through the affine presets), `Range_Weighted_Add_Range_Sum` (`RangeAddRangeSum` with weighted `len`); Library Checker `range_set` (assign); maspypy `max2`/`min2` (`TopKDistinct` with `K = 2`), `assign`, `add_divide` (`Assign`, `AddFloorDivComposite`), `monoid_pow` and hitonanode `pow_op` (`monoidPow`); to-omer `TopkOperation`/`BottomkOperation` (`TopK`), `DedupedTopkOperation` (`TopKDistinct`), `PrefixFoldOperation`, `FixedPermutationOperation`, `TableOperation`, `LastOperation` (`Assign`), `FirstOperation` (`Opposite<Assign>`), `CountingOperation` (`MinCount`, `MaxCount`), `BidirectionalMap` (`Reversible`), `RangePowerSumRangeLinear`, `RangeProductRangeUpdate`, `signed_pow` (`monoidPow` on a group); noshi91 `semigroup_to_monoid` (`OptionalMonoid`); Nachia `RangeAddCountTopK` (`RangeAddRangeTopKCount`); ABC357F's sum of products (`RangeLinearRangeSum<T, 4>`).

Search aliases (SUP24, grab --find): 幺半群, 半群, 幺半群作用, 区间信息合并, 区间最大子段和, 区间仿射变换, 历史最大值, 历史和, 历史版本和, 前 K 大, 快速幂.

### Correctness

- Sums under affine maps use `len`; sums of squares expand `(a x + b)^2`; min/max under affine maps swap on a negative scale; `RangeLinearRangeSum` is exact because a matrix action is linear and commutes with summation.
- `AddChminChmax`: `f` then `g` maps `x` to `max(min(x + f.a + g.a, min(f.hi + g.a, g.hi)), max(min(f.lo + g.a, g.hi), g.lo))` by distributing `min` over `max`; sentinels stay sentinels. The map is nondecreasing, so it commutes with `min` and `max` (`RangeAddChminChmaxRangeMinMax`).
- Bitwise: `x -> (x & a) ^ b` composes to `{f.a & g.a, (f.b & g.a) ^ g.b}`; the and/or folds follow the per-bit case split (`a` bit 0 forces `b`, `a` bit 1 keeps or complements) and xor uses the parity of `len`; per-bit counts become `len`, `0` or `len - cnt`.
- gcd/lcm commute with `x -> lcm(gcd(x, a), b)` because gcd and lcm distribute over each other on the divisibility lattice.
- Flip swaps zeros and ones and replaces inversions by `zero * one - inv`; `RangeAssignFlip` keeps both folds, so flip swaps them and an assignment builds `leaf(bit)^len` by squaring.
- `Max2` keeps the top two distinct values of the multiset union; `RunCount` subtracts one block when the boundary values match; `BracketBalance` matches `min(a.open, b.close)` pairs across the boundary; `MaxGain` adds the cross term `b.mx - a.mn`.
- `MajorityVote`: let `s_y = cnt` if the candidate is `y` and `-cnt` otherwise. Every merge keeps `s_y >= count_y - (len - count_y)` for every value `y` (by cases on equal candidates and on the larger count), so a strict majority `y` ends with `s_y >= 1`, which forces it to be the candidate whatever the bracketing.
- `AddFloorDivComposite`: with `y = c1 + a2 = q * b2 + r`, `floor((floor((x + a1) / b1) + y) / b2) = floor((x + a1 + b1 * r) / (b1 * b2)) + q`, and `0 <= a1 + b1 * r < b1 * b2`. The value at 0 is `c`, so the domain bounds `c`, and `y` fits. For `b > LIM` the map takes at most the values `c - 1`, `c`, `c + 1`, stepping at `x = -a` and `x = b - a`; replacing `b` by `LIM` keeps the step that lies within `LIM / 2` of 0, if any, and leaves the others outside the domain.
- `TopK` merges two sorted lists stably; `TopKDistinct` drops a pair whose key is already there, whose value is then no smaller. Truncation loses nothing: an element outside the best `K` of a part is outside those of the whole.
- `PrefixFold`: a prefix of `ab` is a prefix of `a` or `a` followed by a prefix of `b`, and `M` distributes over `N` from the left; idempotence lets the empty prefix count twice.
- Historic maximum: `up` is the largest prefix sum of the pending adds, the empty one included, so the history of a value `x` gains `x + up`. With assignments, `up` covers the adds before the first assignment and `top` every value held from it on. `h >= x` always holds, so the identity action changes nothing.
- Historic sum: one add or tick maps `(x, h)` linearly, and `(t, b, c)` composes to `(t1 + t2, b1 + b2, c1 + c2 + t2 * b1)`.
- Power sums expand `(a x + b)^i` with the coefficients of the previous power, updated in place.
- `Opposite` and `Reversible` reverse operand order, so `op` stays associative; `Reversible`'s mapping acts on both halves, which is valid because the action distributes over either operand order.

## Feature-to-Test Map

Tester `96-Local Testing/02-Data Structures/000-monoids_tester.cpp`, entry `000-monoids_tester.py` (driver `_00_contest_runner.py`, three builds). Its assertion probes are `power-negative`, a negative exponent on a monoid without `inv`, and `floor-div-zero` and `floor-div-past-lim`, divisors outside `[1, LIM]`. The consumers are the harness: `LazySegmentTree`, `SegmentTree` and the dual trees. The seed picks the runtime modulus of the stateful groups from `{1000000007, 998244353, 10007, 97}`.

| Operation | Group | Oracle |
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

Machine: Linux x86-64, Intel Core i9-11900H, GNU++20, CPython 3.14.7; the runner's optimized, checked and ASan/UBSan builds. Final checks of 2026-12-23, `python3 '96-Local Testing/07-checks.py' DS05`: all 55 stages passed, on the headers of this document.

| Command or stage | Result |
|---|---|
| `python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1` (GCC 16.2.1) | PASS, 3 configurations, 21,736,050 checks in the optimized build and 21,736,045 in the others, 3 assertion probes, MEMORY peak 2294 MB |
| `CXX=g++-14 python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1` (GCC 14.4.1, floor) | PASS, the same counts, MEMORY peak 2550 MB |
| `python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode stress --seed 1` | PASS, 53,820,757 checks in the optimized build and 53,820,752 in the others, MEMORY peak 1087 MB |
| `python3 '96-Local Testing/02-integration.py'` | PASS, 224 standalone and aggregate headers, scalar and AVX2 multi-TU, workspace; MEMORY peak 5529 MB |
| Quick mode of the 31 other testers that include a target | all passed |
| Extraction of every operation and of the tester, Lite forms, migration, validator, braces, workspace | all passed |

Coverage run (2026-12-23, header blob `a57e8c12ee8a`; `05-testing.md`, Coverage), the stage `000-monoids coverage` of that run:

```bash
# lines: g++ 16.2.1 --coverage -fkeep-inline-functions, read by gcov 16.2.1
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covg++> GCOV_PREFIX=<counts> python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1
gcov -b -c --json-format --stdout <counts of each build>   # 447 lines with a counter in 2 builds, 15 never executed; no function body without a counter
# branches: clang++ 23.1.5 -O1 -fprofile-instr-generate -fcoverage-mapping, read by llvm-cov 23.1.5
CCACHE_DISABLE=1 CP_TEST_CACHE=0 CP_TEST_COVERAGE=1 CP_TEST_PREFLIGHT=0 CXX=<covclang++> LLVM_PROFILE_FILE=<profiles> python3 '96-Local Testing/02-Data Structures/000-monoids_tester.py' --mode full --seed 1
llvm-profdata merge -sparse -f <profiles> -o <merged>; llvm-cov export <each of the 2 binaries> -instr-profile=<merged>   # 154 branches, 1 with an outcome never taken
```

- Lines never executed: 8, 10, 13 and 15 (`monoid_detail::highest` and `lowest`), 112 (`Xor::inv`), 542, 554, 566, 578, 591 and 618 (`add`), 701, 718 and 749 (`affine`) and 905 (`RangeFlipRangeInversion::flip`). Each runs, since the tests call it, but g++ folds its one return into the caller, so gcov records no count there (a code placement the compiler decides). Clang, which counts before inlining, records 94 to 183,000 calls of each in quick mode (seed 1).
- Branch outcomes never taken: the failure path of the assertion on line 359.

## Sources

| Source | Actual reading and use |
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
