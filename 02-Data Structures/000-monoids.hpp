#pragma once

#include "../01-Core/01-template.hpp"


// --- SINGLE VALUES ---

// T: O(1) per call; M: O(1)
// D: T an additive group with identity T(0)
template<typename T>
struct Sum {
    using S = T;
    static S op(const S &a, const S &b) { return T(a + b); }
    static S e() { return T(0); }
    static S inv(const S &a) { return T(-a); }
};

// T: O(1) per call; M: O(1)
// D: T(1) the identity of *
template<typename T>
struct Mul {
    using S = T;
    static S op(const S &a, const S &b) { return T(a * b); }
    static S e() { return T(1); }
};

namespace monoid_detail {
    // R: the least x with x >= y for every y of T, an infinity where T has one
    template<typename T>
    constexpr T highest() {
        using L = std::numeric_limits<T>;
        return L::has_infinity ? L::infinity() : L::max();}

    // R: the greatest x with x <= y for every y of T, an infinity where T has one
    template<typename T>
    constexpr T lowest() {
        using L = std::numeric_limits<T>;
        return L::has_infinity ? T(-L::infinity()) : L::lowest();}
} // namespace monoid_detail

// T: O(1) per call; M: O(1)
// D: T with numeric limits
template<typename T>
struct Min {
    using S = T;
    static S op(const S &a, const S &b) { return min(a, b); }
    static S e() { return monoid_detail::highest<T>(); }
};

// T: O(1) per call; M: O(1)
// D: T with numeric limits
template<typename T>
struct Max {
    using S = T;
    static S op(const S &a, const S &b) { return max(a, b); }
    static S e() { return monoid_detail::lowest<T>(); }
};

// T: O(1) per call; M: O(1)
// D: T with numeric limits; R: mn > mx only in e()
template<typename T>
struct MinMax {
    struct S { T mn, mx; };
    static S op(const S &a, const S &b) { return {min(a.mn, b.mn), max(a.mx, b.mx)}; }
    static S e() { return {monoid_detail::highest<T>(), monoid_detail::lowest<T>()}; }
    static S leaf(T x) { return {x, x}; }
};

// T: O(log(x)) per call; M: O(1)
// D: T integral, x = the largest value, values >= 0
template<typename T>
struct Gcd {
    using S = T;
    static S op(const S &a, const S &b) { return T(gcd(a, b)); }
    static S e() { return T(0); }
};

// T: O(log(x)) per call; M: O(1)
// D: T integral, x = the largest value, values >= 1, every lcm fits T
template<typename T>
struct Lcm {
    using S = T;
    static S op(const S &a, const S &b) { return T(lcm(a, b)); }
    static S e() { return T(1); }
};

// T: O(1) per call; M: O(1)
// D: T integral
template<typename T>
struct Xor {
    using S = T;
    static S op(const S &a, const S &b) { return T(a ^ b); }
    static S e() { return T(0); }
    static S inv(const S &a) { return a; }
};

// T: O(1) per call; M: O(1)
// D: T integral
template<typename T>
struct And {
    using S = T;
    static S op(const S &a, const S &b) { return T(a & b); }
    static S e() { return T(~T(0)); }
};

// T: O(1) per call; M: O(1)
// D: T integral
template<typename T>
struct Or {
    using S = T;
    static S op(const S &a, const S &b) { return T(a | b); }
    static S e() { return T(0); }
};


// --- EXTREMES WITH DETAIL ---

// T: O(1) per call; M: O(1)
// D: Less a strict weak order; R: the leftmost minimum under Less
template<typename T, typename Less = std::less<T>>
struct MinIndex {
    // i = the index of x, -1 in e()
    struct S { T x; lng i; };
    static S op(const S &a, const S &b) { return b.i < 0 || (a.i >= 0 && !Less()(b.x, a.x)) ? a : b; }
    static S e() { return {T(), -1}; }
    static S leaf(lng i, T x) { return {x, i}; }
};
template<typename T> using MaxIndex = MinIndex<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: Less a strict weak order
template<typename T, typename Less = std::less<T>>
struct MinCount {
    // cnt = how often the minimum x under Less occurs, 0 in e()
    struct S { T x; lng cnt; };
    static S op(const S &a, const S &b) {
        if (!a.cnt || (b.cnt && Less()(b.x, a.x))) { return b; }
        if (!b.cnt || Less()(a.x, b.x)) { return a; }
        return {a.x, a.cnt + b.cnt};}
    static S e() { return {T(), 0}; }
    static S leaf(T x) { return {x, 1}; }
};
template<typename T> using MaxCount = MinCount<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: Less a strict weak order
template<typename T, typename Less = std::less<T>>
struct Max2 {
    // x1 = the largest value under Less, c1 times; x2 = the largest below x1, c2 times; c = 0 when absent
    struct S { T x1; lng c1; T x2; lng c2; };
    static S op(S a, const S &b) {
        for (auto [x, c] : {pair(b.x1, b.c1), pair(b.x2, b.c2)}) {
            if (!c) { continue; }
            if (a.c1 && x == a.x1) { a.c1 += c; }
            else if (!a.c1 || Less()(a.x1, x)) { a.x2 = a.x1; a.c2 = a.c1; a.x1 = x; a.c1 = c; }
            else if (a.c2 && x == a.x2) { a.c2 += c; }
            else if (!a.c2 || Less()(a.x2, x)) { a.x2 = x; a.c2 = c; }}
        return a;}
    static S e() { return {T(), 0, T(), 0}; }
    static S leaf(T x) { return {x, 1, T(), 0}; }
};
template<typename T> using Min2 = Max2<T, std::greater<T>>;

// T: O(K) per call; M: O(K)
// D: K >= 1, Less a strict weak order; R: the K largest under Less, duplicates kept, equal ones left to right
template<typename T, int K, typename Less = std::less<T>>
struct TopK {
    static_assert(K >= 1);
    // x = the values in descending order, the first cnt of them present
    struct S { array<T, K> x; int cnt; };
    static S op(const S &a, const S &b) {
        S res = e();
        for (int i = 0, j = 0; res.cnt < K && (i < a.cnt || j < b.cnt);) {
            bool left = j == b.cnt || (i < a.cnt && !Less()(a.x[i], b.x[j]));
            res.x[res.cnt++] = left ? a.x[i++] : b.x[j++];}
        return res;}
    static S e() { return {{}, 0}; }
    static S leaf(T x) { S res = e(); res.x[res.cnt++] = x; return res; }
};

// T: O(K^2) per call; M: O(K)
// D: K >= 1, Less a strict weak order; R: the largest value under Less of each of the K best keys, as TopK
template<typename T, typename U, int K, typename Less = std::less<T>>
struct TopKDistinctKeys {
    static_assert(K >= 1);
    // x = the pairs (value, key) by descending value, the first cnt of them present
    struct S { array<pair<T, U>, K> x; int cnt; };
    static S op(const S &a, const S &b) {
        S res = e();
        for (int i = 0, j = 0; res.cnt < K && (i < a.cnt || j < b.cnt);) {
            bool left = j == b.cnt || (i < a.cnt && !Less()(a.x[i].first, b.x[j].first)), fresh = true;
            const pair<T, U> &p = left ? a.x[i++] : b.x[j++];
            for (int k = 0; k < res.cnt; ++k) { fresh &= res.x[k].second != p.second; }
            if (fresh) { res.x[res.cnt++] = p; }}
        return res;}
    static S e() { return {{}, 0}; }
    static S leaf(T x, U key) { S res = e(); res.x[res.cnt++] = {x, key}; return res; }
};


// --- SEQUENCES ---

// T: O(1) per call; M: O(1)
// D: every sum fits T, Less std::less or std::greater; R: pre, suf, best the largest under Less over nonempty parts
template<typename T, typename Less = std::less<T>>
struct MaxSubarray {
    // len = the number of elements, 0 in e()
    struct S { T sum, pre, suf, best; lng len; };
    static S op(const S &a, const S &b) {
        if (!a.len) { return b; }
        if (!b.len) { return a; }
        return {T(a.sum + b.sum), max(a.pre, T(a.sum + b.pre), Less()), max(b.suf, T(b.sum + a.suf), Less()),
                max({a.best, b.best, T(a.suf + b.pre)}, Less()), a.len + b.len};}
    static S e() { return {T(0), T(0), T(0), T(0), 0}; }
    static S leaf(T x) { return {x, x, x, x, 1}; }
};
template<typename T> using MinSubarray = MaxSubarray<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: differences fit T, Less std::less or std::greater; R: mn > mx only in e(), best the largest under Less
template<typename T, typename Less = std::less<T>>
struct MaxGain {
    // best = the largest a[j] - a[i] under Less over i <= j
    struct S { T mn, mx, best; };
    static S op(const S &a, const S &b) {
        if (a.mx < a.mn) { return b; }
        if (b.mx < b.mn) { return a; }
        T gain = Less()(T(0), T(1)) ? T(b.mx - a.mn) : T(b.mn - a.mx);
        return {min(a.mn, b.mn), max(a.mx, b.mx), max({a.best, b.best, gain}, Less())};}
    static S e() { return {std::numeric_limits<T>::max(), std::numeric_limits<T>::lowest(), T(0)}; }
    static S leaf(T x) { return {x, x, T(0)}; }
};
template<typename T> using MinGain = MaxGain<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
template<typename T>
struct RunCount {
    // runs = the number of maximal blocks of equal values, 0 in e()
    struct S { T first, last; lng runs; };
    static S op(const S &a, const S &b) {
        if (!a.runs) { return b; }
        if (!b.runs) { return a; }
        return {a.first, b.last, a.runs + b.runs - (a.last == b.first)};}
    static S e() { return {T(), T(), 0}; }
    static S leaf(T x) { return {x, x, 1}; }
};

// T: O(1) per call; M: O(1)
struct LongestRun {
    // pre = the longest prefix of ones; suf = the longest suffix; best = the longest run
    struct S { lng len, ones, pre, suf, best; };
    static S op(const S &a, const S &b) {
        return {a.len + b.len, a.ones + b.ones, a.pre == a.len ? a.len + b.pre : a.pre, b.suf == b.len ? b.len + a.suf : b.suf,
                max({a.best, b.best, a.suf + b.pre})};}
    static S e() { return {0, 0, 0, 0, 0}; }
    static S leaf(bool bit) { return {1, bit, bit, bit, bit}; }
};

// T: O(1) per call; M: O(1)
struct BracketBalance {
    // open = the unmatched '('; close = the unmatched ')'
    struct S { lng open, close; };
    static S op(const S &a, const S &b) {
        lng k = min(a.open, b.close);
        return {a.open + b.open - k, a.close + b.close - k};}
    static S e() { return {0, 0}; }
    static S leaf(bool opening) { return opening ? S{1, 0} : S{0, 1}; }
};

// T: O(1) per call; M: O(1)
// R: x = the strict majority value under every bracketing; N: any x when there is none
template<typename T>
struct MajorityVote {
    struct S { T x; lng cnt; };
    static S op(const S &a, const S &b) {
        if (a.x == b.x) { return {a.x, a.cnt + b.cnt}; }
        return a.cnt >= b.cnt ? S{a.x, a.cnt - b.cnt} : S{b.x, b.cnt - a.cnt};}
    static S e() { return {T(), 0}; }
    static S leaf(T x) { return {x, 1}; }
};


// --- FUNCTIONS UNDER COMPOSITION ---

// T: O(1) per call; M: O(1)
// R: op(f, g) = g if g assigns, else f
template<typename T>
struct Assign {
    // x = the assigned value when assign
    struct S { bool assign; T x; };
    static S op(const S &f, const S &g) { return g.assign ? g : f; }
    static S e() { return {false, T()}; }
    static T eval(const S &f, const T &x) { return f.assign ? f.x : x; }
    static S assign(T x) { return {true, x}; }
};

// T: O(1) per call; M: O(1)
// D: T a ring; R: op(f, g) = g after f
template<typename T>
struct AffineComposite {
    // S = the map x -> a * x + b
    struct S { T a, b; friend bool operator==(const S &, const S &) = default; };
    static S op(const S &f, const S &g) { return {T(g.a * f.a), T(g.a * f.b + g.b)}; }
    static S e() { return {T(1), T(0)}; }
    static T eval(const S &f, const T &x) { return T(f.a * x + f.b); }
};

// T: O(1) per call; M: O(1)
// D: values and shifted bounds in (LOW, HIGH), sums of adds fit W alone and beside them; R: op(f, g) = g after f
template<typename T>
struct AddChminChmax {
    using W = std::common_type_t<T, lng>;
    // S = the map x -> max(min(x + a, hi), lo)
    struct S { W a; T lo, hi; };
    static constexpr T LOW = std::numeric_limits<T>::lowest(), HIGH = std::numeric_limits<T>::max();
    static S op(const S &f, const S &g) {
        return {W(f.a + g.a), f.lo == LOW ? g.lo : eval(g, f.lo), f.hi == HIGH ? g.hi : eval(g, f.hi)};}
    static S e() { return {W(0), LOW, HIGH}; }
    static T eval(const S &f, const T &x) { return T(max(min(W(x + f.a), W(f.hi)), W(f.lo))); }
    static S add(W x) { return {x, LOW, HIGH}; }
    static S chmin(T x) { return {W(0), LOW, x}; }
    static S chmax(T x) { return {W(0), x, HIGH}; }
    static S assign(T x) { return {W(0), x, x}; }
};

// T: O(1) per call; M: O(1)
// D: T integral; R: op(f, g) = g after f
template<typename T = ulng>
struct BitwiseComposite {
    // S = the map x -> (x & a) ^ b
    struct S { T a, b; };
    static S op(const S &f, const S &g) { return {T(f.a & g.a), T((f.b & g.a) ^ g.b)}; }
    static S e() { return {T(~T(0)), T(0)}; }
    static T eval(const S &f, const T &x) { return T((x & f.a) ^ f.b); }
    static S andWith(T x) { return {x, T(0)}; }
    static S orWith(T x) { return {T(~x), x}; }
    static S xorWith(T x) { return {T(~T(0)), x}; }
    static S assign(T x) { return {T(0), x}; }
};

// T: O(1) per call; M: O(1)
// D: divisors in [1, LIM], x, f(0) and every step in (-LIM / 2, LIM / 2); R: op(f, g) = g after f
struct AddFloorDivComposite {
    static constexpr lng LIM = 1LL << 62;
    // S = the map x -> floor((x + a) / b) + c with 0 <= a < b <= LIM
    struct S { lng a, b, c; };
    static S op(const S &f, const S &g) {
        lng y = f.c + g.a, q = y / g.b - (y % g.b < 0);
        lll b = lll(f.b) * g.b, a = f.a + lll(f.b) * (y - q * g.b);
        if (b > LIM) { a = a <= LIM / 2 ? a : max(LIM - (b - a), lll(LIM / 2)); b = LIM; }
        return {lng(a), lng(b), q + g.c};}
    static S e() { return {0, 1, 0}; }
    static lng eval(const S &f, lng x) { x += f.a; return x / f.b - (x % f.b < 0) + f.c; }
    static S add(lng x) { return {0, 1, x}; }
    static S floorDiv(lng d) { assert(1 <= d && d <= LIM); return {0, std::clamp<lng>(d, 1, LIM), 0}; } // guard
};

// T: O(K) per call; M: O(K)
// R: op(f, g) = g after f, inv(f) = f^(-1)
template<int K>
struct PermutationComposite {
    // S = the map i -> S[i] on [0, K)
    using S = array<int, K>;
    static S op(const S &f, const S &g) {
        S res;
        for (int i = 0; i < K; ++i) { res[i] = g[f[i]]; }
        return res;}
    static S e() { S res; iota(res.begin(), res.end(), 0); return res; }
    static S inv(const S &f) {
        S res;
        for (int i = 0; i < K; ++i) { res[f[i]] = i; }
        return res;}
    static int eval(const S &f, int i) { return f[i]; }
};


// --- MATRICES AND TABLES ---

// T: O(K^3) per op; M: O(K^2)
// D: T a ring; R: op(a, b) = a * b
template<typename T, int K>
struct MatrixProduct {
    using S = array<array<T, K>, K>;
    static S op(const S &a, const S &b) {
        S res{};
        for (int i = 0; i < K; ++i) {
            for (int k = 0; k < K; ++k) {
                for (int j = 0; j < K; ++j) { res[i][j] += T(a[i][k] * b[k][j]); }}}
        return res;}
    static S e() {
        S res{};
        for (int i = 0; i < K; ++i) { res[i][i] = T(1); }
        return res;}
};

// T: O(K^3) per op; M: O(K^2)
// D: Less std::less or std::greater, finite sums fit T, not NONE; R: op(a, b)[i][j] = max of a[i][k] + b[k][j]
template<typename T, int K, typename Less = std::less<T>>
struct MaxPlusMatrix {
    using S = array<array<T, K>, K>;
    // NONE = no entry
    static constexpr T NONE = Less()(T(0), T(1)) ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    static S op(const S &a, const S &b) {
        S res;
        for (auto &row : res) { row.fill(NONE); }
        for (int i = 0; i < K; ++i) {
            for (int k = 0; k < K; ++k) {
                if (a[i][k] == NONE) { continue; }
                for (int j = 0; j < K; ++j) {
                    if (b[k][j] != NONE) { res[i][j] = max(res[i][j], T(a[i][k] + b[k][j]), Less()); }}}}
        return res;}
    static S e() {
        S res;
        for (auto &row : res) { row.fill(NONE); }
        for (int i = 0; i < K; ++i) { res[i][i] = T(0); }
        return res;}
};
template<typename T, int K> using MinPlusMatrix = MaxPlusMatrix<T, K, std::greater<T>>;

// T: O(1) per call; M: O(m^2)
// D: table[a][b] the product of the elements a and b of [0, m), m = table.size(), associative with identity unit
struct TableMonoid {
    using S = int;
    vector<vector<int>> table;
    int unit;
    S op(const S &a, const S &b) const { return table[a][b]; }
    S e() const { return unit; }
};

namespace monoid_detail {
    // T: O(log(abs(k) + 1)) per call in calls of M; M: O(1)
    // D: k >= 0 unless M is a group; R: x^k under m.op
    template<typename M>
    typename M::S monoidPow(typename M::S x, lng k, const M &m = {}) {
        constexpr bool GROUP = requires { m.inv(x); };
        assert(GROUP || k >= 0);
        if constexpr (GROUP) { if (k < 0) { x = m.inv(x); }}
        typename M::S res = m.e();
        for (ulng t = k < 0 ? -ulng(k) : ulng(k); t; t >>= 1) {
            if (t & 1) { res = m.op(res, x); }
            if (t > 1) { x = m.op(x, x); }}
        return res;}
} // namespace monoid_detail


// --- POWERS ---

using monoid_detail::monoidPow;

namespace monoid_detail {
    template<typename T>
    struct SumLen {
        struct S { T sum, len; };
        static S op(const S &a, const S &b) { return {T(a.sum + b.sum), T(a.len + b.len)}; }
        static S e() { return {T(0), T(0)}; }
        static S leaf(T x) { return {x, T(1)}; }
    };
} // namespace monoid_detail


// --- RANGE ADD ---

// T: O(1) per call; M: O(1)
// D: T a commutative ring
template<typename T>
struct RangeAddRangeSum : monoid_detail::SumLen<T> {
    using S = typename monoid_detail::SumLen<T>::S;
    using F = T;
    static S mapping(const F &f, const S &x) { return {T(x.sum + f * x.len), x.len}; }
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static F add(T x) { return x; }
};

// T: O(1) per call; M: O(1)
// D: T a commutative ring; R: progression(l, a, d) adds a + d * (i - l) at i
template<typename T>
struct RangeArithmeticAddRangeSum {
    // idx = the sum of the indices
    struct S { T sum, len, idx; };
    // F = the action adding b + d * i at index i
    struct F { T b, d; };
    static S op(const S &a, const S &b) { return {T(a.sum + b.sum), T(a.len + b.len), T(a.idx + b.idx)}; }
    static S e() { return {T(0), T(0), T(0)}; }
    static S mapping(const F &f, const S &x) { return {T(x.sum + f.b * x.len + f.d * x.idx), x.len, x.idx}; }
    static F composition(const F &f, const F &g) { return {T(f.b + g.b), T(f.d + g.d)}; }
    static F id() { return {T(0), T(0)}; }
    static S leaf(lng i, T x) { return {x, T(1), T(i)}; }
    static F progression(lng l, T a, T d) { return {T(a - d * T(l)), d}; }
};

// T: O(1) per call; M: O(1)
// D: values below e()
template<typename T>
struct RangeAddRangeMin : Min<T> {
    using S = T;
    using F = T;
    static S mapping(const F &f, const S &x) { return x == Min<T>::e() ? x : T(x + f); }
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static F add(T x) { return x; }
};

// T: O(1) per call; M: O(1)
// D: values above e()
template<typename T>
struct RangeAddRangeMax : Max<T> {
    using S = T;
    using F = T;
    static S mapping(const F &f, const S &x) { return x == Max<T>::e() ? x : T(x + f); }
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static F add(T x) { return x; }
};

// T: O(1) per call; M: O(1)
// D: Less a strict weak order kept by adding
template<typename T, typename Less = std::less<T>>
struct RangeAddRangeMinIndex : MinIndex<T, Less> {
    using S = typename MinIndex<T, Less>::S;
    using F = T;
    static S mapping(const F &f, const S &a) { return a.i < 0 ? a : S{T(a.x + f), a.i}; }
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static F add(T x) { return x; }
};
template<typename T> using RangeAddRangeMaxIndex = RangeAddRangeMinIndex<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: Less a strict weak order kept by adding
template<typename T, typename Less = std::less<T>>
struct RangeAddRangeMinCount : MinCount<T, Less> {
    using S = typename MinCount<T, Less>::S;
    using F = T;
    static S mapping(const F &f, const S &a) { return a.cnt ? S{T(a.x + f), a.cnt} : a; }
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static F add(T x) { return x; }
};
template<typename T> using RangeAddRangeMaxCount = RangeAddRangeMinCount<T, std::greater<T>>;

// T: O(K) per call; M: O(K)
// D: K >= 1, Less a strict weak order kept by adding
template<typename T, int K, typename Less = std::less<T>>
struct RangeAddRangeTopKCount {
    static_assert(K >= 1);
    // x = the largest distinct values under Less, descending; cnt = their total weights; size = how many are present
    struct S { array<T, K> x; array<lng, K> cnt; int size; };
    using F = T;
    static S op(const S &a, const S &b) {
        S res = e();
        for (int i = 0, j = 0; res.size < K && (i < a.size || j < b.size); ++res.size) {
            bool u = j == b.size || (i < a.size && !Less()(a.x[i], b.x[j])), v = i == a.size || (j < b.size && !Less()(b.x[j], a.x[i]));
            res.x[res.size] = u ? a.x[i] : b.x[j];
            if (u) { res.cnt[res.size] += a.cnt[i++]; }
            if (v) { res.cnt[res.size] += b.cnt[j++]; }}
        return res;}
    static S e() { return {{}, {}, 0}; }
    static S mapping(const F &f, S a) {
        for (int i = 0; i < a.size; ++i) { a.x[i] += f; }
        return a;}
    static F composition(const F &f, const F &g) { return T(f + g); }
    static F id() { return T(0); }
    static S leaf(T x, lng w = 1) { S res = e(); res.x[0] = x; res.cnt[0] = w; res.size = 1; return res; }
    static F add(T x) { return x; }
};

// T: O(1) per call; M: O(1)
// D: as AddChminChmax
template<typename T>
struct RangeAddChminChmaxRangeMinMax : MinMax<T> {
    using S = typename MinMax<T>::S;
    using F = typename AddChminChmax<T>::S;
    static S mapping(const F &f, const S &x) {
        return x.mx < x.mn ? x : S{AddChminChmax<T>::eval(f, x.mn), AddChminChmax<T>::eval(f, x.mx)};}
    static F composition(const F &f, const F &g) { return AddChminChmax<T>::op(g, f); }
    static F id() { return AddChminChmax<T>::e(); }
    static F add(typename AddChminChmax<T>::W x) { return AddChminChmax<T>::add(x); }
    static F chmin(T x) { return AddChminChmax<T>::chmin(x); }
    static F chmax(T x) { return AddChminChmax<T>::chmax(x); }
    static F assign(T x) { return AddChminChmax<T>::assign(x); }
};


// --- RANGE ADD WITH HISTORY ---

// T: O(1) per call; M: O(1)
// D: Less std::less or std::greater, values differ from NONE; R: x, h the largest under Less
template<typename T, typename Less = std::less<T>>
struct RangeAddRangeHistoricMax {
    static constexpr T NONE = Less()(T(0), T(1)) ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // x = the maximum, NONE in e(); h = the maximum any value has reached
    struct S { T x, h; };
    // F = the adds since the last push: a = their sum, up = their largest prefix sum
    struct F { T a, up; };
    static S op(const S &a, const S &b) { return {max(a.x, b.x, Less()), max(a.h, b.h, Less())}; }
    static S e() { return {NONE, NONE}; }
    static S mapping(const F &f, const S &s) { return s.x == NONE ? s : S{T(s.x + f.a), max(s.h, T(s.x + f.up), Less())}; }
    static F composition(const F &f, const F &g) { return {T(g.a + f.a), max(g.up, T(g.a + f.up), Less())}; }
    static F id() { return {T(0), T(0)}; }
    static S leaf(T x) { return {x, x}; }
    static F add(T x) { return {x, max(x, T(0), Less())}; }
};
template<typename T> using RangeAddRangeHistoricMin = RangeAddRangeHistoricMax<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: Less std::less or std::greater, values differ from NONE; R: x, h the largest under Less
template<typename T, typename Less = std::less<T>>
struct RangeAddAssignRangeMaxHistoricMax : RangeAddRangeHistoricMax<T, Less> {
    using RangeAddRangeHistoricMax<T, Less>::NONE;
    using S = typename RangeAddRangeHistoricMax<T, Less>::S;
    // F = the map (x, h) -> ((assign ? 0 : x) + a, max(h, x + up, top))
    struct F { bool assign; T a, up, top; };
    static S mapping(const F &f, const S &s) {
        return s.x == NONE ? s : S{f.assign ? f.a : T(s.x + f.a), max({s.h, T(s.x + f.up), f.top}, Less())};}
    static F composition(const F &f, const F &g) {
        if (g.assign) { return {true, f.assign ? f.a : T(g.a + f.a), g.up, max({g.top, T(g.a + f.up), f.top}, Less())}; }
        return {f.assign, f.assign ? f.a : T(g.a + f.a), max(g.up, T(g.a + f.up), Less()), max(g.top, f.top, Less())};}
    static F id() { return {false, T(0), T(0), NONE}; }
    static F add(T x) { return {false, x, max(x, T(0), Less()), NONE}; }
    static F assign(T x) { return {true, x, T(0), x}; }
};
template<typename T> using RangeAddAssignRangeMinHistoricMin = RangeAddAssignRangeMaxHistoricMax<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
// D: T a commutative ring; R: tick() adds every value it covers to its history, 0 at first
template<typename T>
struct RangeAddRangeHistoricSum {
    // h = the sum of the histories
    struct S { T sum, h, len; };
    // F = the map (x, h) -> (x + b, h + t * x + c)
    struct F { T t, b, c; };
    static S op(const S &x, const S &y) { return {T(x.sum + y.sum), T(x.h + y.h), T(x.len + y.len)}; }
    static S e() { return {T(0), T(0), T(0)}; }
    static S mapping(const F &f, const S &x) { return {T(x.sum + f.b * x.len), T(x.h + f.t * x.sum + f.c * x.len), x.len}; }
    static F composition(const F &f, const F &g) { return {T(g.t + f.t), T(g.b + f.b), T(g.c + f.c + f.t * g.b)}; }
    static F id() { return {T(0), T(0), T(0)}; }
    static S leaf(T x) { return {x, T(0), T(1)}; }
    static F add(T x) { return {T(0), x, T(0)}; }
    static F tick() { return {T(1), T(0), T(0)}; }
};


// --- RANGE AFFINE MAPS ---

// T: O(1) per call; M: O(1)
// D: T a commutative ring
template<typename T>
struct RangeAffineRangeSum : monoid_detail::SumLen<T> {
    using S = typename monoid_detail::SumLen<T>::S;
    using F = typename AffineComposite<T>::S;
    static S mapping(const F &f, const S &x) { return {T(f.a * x.sum + f.b * x.len), x.len}; }
    static F composition(const F &f, const F &g) { return AffineComposite<T>::op(g, f); }
    static F id() { return AffineComposite<T>::e(); }
    static F affine(T a, T b) { return {a, b}; }
};

// T: O(1) per call; M: O(1)
// D: T a commutative ring
template<typename T>
struct RangeAffineRangeSumSquares {
    // sq = the sum of squares
    struct S { T sum, sq, len; };
    using F = typename AffineComposite<T>::S;
    static S op(const S &x, const S &y) { return {T(x.sum + y.sum), T(x.sq + y.sq), T(x.len + y.len)}; }
    static S e() { return {T(0), T(0), T(0)}; }
    static S mapping(const F &f, const S &x) {
        return {T(f.a * x.sum + f.b * x.len), T(f.a * f.a * x.sq + T(2) * f.a * f.b * x.sum + f.b * f.b * x.len), x.len};}
    static F composition(const F &f, const F &g) { return AffineComposite<T>::op(g, f); }
    static F id() { return AffineComposite<T>::e(); }
    static S leaf(T x) { return {x, T(x * x), T(1)}; }
    static F affine(T a, T b) { return {a, b}; }
};

// T: O(K^2) for mapping, O(K) for the rest; M: O(K)
// D: K >= 1, T a commutative ring
template<typename T, int K>
struct RangeAffineRangePowerSums {
    static_assert(K >= 1);
    // S[i] = the sum of the i-th powers, x^0 = 1
    using S = array<T, K>;
    using F = typename AffineComposite<T>::S;
    static S op(const S &x, const S &y) {
        S res = x;
        for (int i = 0; i < K; ++i) { res[i] += y[i]; }
        return res;}
    static S e() { S res; res.fill(T(0)); return res; }
    static S mapping(const F &f, const S &x) {
        S c = e(), res = e();
        c[0] = T(1);
        for (int i = 0; i < K; ++i) {
            for (int j = 0; j <= i; ++j) { res[i] += T(c[j] * x[j]); }
            for (int j = min(i + 1, K - 1); j; --j) { c[j] = T(f.b * c[j] + f.a * c[j - 1]); }
            c[0] = T(f.b * c[0]);}
        return res;}
    static F composition(const F &f, const F &g) { return AffineComposite<T>::op(g, f); }
    static F id() { return AffineComposite<T>::e(); }
    static S leaf(T x) {
        S res;
        res[0] = T(1);
        for (int i = 1; i < K; ++i) { res[i] = T(res[i - 1] * x); }
        return res;}
    static F affine(T a, T b) { return {a, b}; }
};

// T: O(1) per call; M: O(1)
// D: sums fit T
template<typename T>
struct RangeAffineRangeSumMinMaxIndex {
    // lo = the first index; mxi = the leftmost index of mx; mni = that of mn; len = 0 in e()
    struct S { T sum, mx, mn; lng len, lo, mxi, mni; };
    using F = typename AffineComposite<T>::S;
    static S op(const S &a, const S &b) {
        if (!a.len) { return b; }
        if (!b.len) { return a; }
        S res{T(a.sum + b.sum), a.mx, a.mn, a.len + b.len, a.lo, a.mxi, a.mni};
        if (a.mx < b.mx) { res.mx = b.mx; res.mxi = b.mxi; }
        if (b.mn < a.mn) { res.mn = b.mn; res.mni = b.mni; }
        return res;}
    static S e() { return {T(0), T(0), T(0), 0, -1, -1, -1}; }
    static S mapping(const F &f, const S &x) {
        if (!x.len || (f.a == T(1) && f.b == T(0))) { return x; }
        S res = x;
        res.sum = T(f.a * x.sum + f.b * T(x.len));
        if (f.a == T(0)) { res.mx = res.mn = f.b; res.mxi = res.mni = x.lo; }
        else if (f.a < T(0)) { res.mx = T(f.a * x.mn + f.b); res.mn = T(f.a * x.mx + f.b); res.mxi = x.mni; res.mni = x.mxi; }
        else { res.mx = T(f.a * x.mx + f.b); res.mn = T(f.a * x.mn + f.b); }
        return res;}
    static F composition(const F &f, const F &g) { return AffineComposite<T>::op(g, f); }
    static F id() { return AffineComposite<T>::e(); }
    static S leaf(lng i, T x) { return {x, x, x, 1, i, i, i}; }
    static F affine(T a, T b) { return {a, b}; }
};

// T: O(K^3) for composition, O(K^2) for mapping and id, O(K) for the rest; M: O(K^2)
// D: T a commutative ring; R: mapping(f, x) = f * x
template<typename T, int K>
struct RangeLinearRangeSum {
    using S = array<T, K>;
    using F = typename MatrixProduct<T, K>::S;
    static S op(const S &x, const S &y) {
        S res = x;
        for (int i = 0; i < K; ++i) { res[i] += y[i]; }
        return res;}
    static S e() { return S{}; }
    static S mapping(const F &f, const S &x) {
        S res{};
        for (int i = 0; i < K; ++i) {
            for (int j = 0; j < K; ++j) { res[i] += T(f[i][j] * x[j]); }}
        return res;}
    static F composition(const F &f, const F &g) { return MatrixProduct<T, K>::op(f, g); }
    static F id() { return MatrixProduct<T, K>::e(); }
};


// --- RANGE ASSIGNMENT AND FLIPS ---

// T: O(1) per call; M: O(1)
// D: T a commutative ring
template<typename T>
struct RangeAssignRangeSum : monoid_detail::SumLen<T> {
    using S = typename monoid_detail::SumLen<T>::S;
    struct F { bool assign; T x; };
    static S mapping(const F &f, const S &x) { return f.assign ? S{T(f.x * x.len), x.len} : x; }
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {false, T(0)}; }
    static F assign(T x) { return {true, x}; }
};

// T: O(log(len)) for mapping, O(1) for the rest; M: O(1)
// D: T a ring; R: op(p, q) = q after p
template<typename T>
struct RangeAssignRangeComposite {
    // S = the map x -> a * x + b of len elements
    struct S { T a, b; lng len; };
    struct F { bool assign; T a, b; };
    static S op(const S &p, const S &q) { return {T(q.a * p.a), T(q.a * p.b + q.b), p.len + q.len}; }
    static S e() { return {T(1), T(0), 0}; }
    static S mapping(const F &f, const S &x) {
        return f.assign ? monoidPow(S{f.a, f.b, 1}, x.len, RangeAssignRangeComposite()) : x;}
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {false, T(1), T(0)}; }
    static S leaf(T a, T b) { return {a, b, 1}; }
    static F assign(T a, T b) { return {true, a, b}; }
};

// T: O(log(len)) for mapping in calls of M, O(1) for the rest; M: O(1)
template<typename M>
struct RangeAssignRangeProduct {
    struct S { typename M::S x; lng len; };
    using F = typename Assign<typename M::S>::S;
    [[no_unique_address]] M m;
    S op(const S &a, const S &b) const { return {m.op(a.x, b.x), a.len + b.len}; }
    S e() const { return {m.e(), 0}; }
    S mapping(const F &f, const S &a) const { return f.assign ? S{monoidPow(f.x, a.len, m), a.len} : a; }
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return Assign<typename M::S>::e(); }
    static S leaf(const typename M::S &x) { return {x, 1}; }
    static F assign(const typename M::S &x) { return {true, x}; }
};

// T: O(1) per call; M: O(1)
// D: every sum fits T, Less std::less or std::greater
template<typename T, typename Less = std::less<T>>
struct RangeAssignRangeMaxSubarray : MaxSubarray<T, Less> {
    using S = typename MaxSubarray<T, Less>::S;
    struct F { bool assign; T x; };
    static S mapping(const F &f, const S &x) {
        if (!f.assign || !x.len) { return x; }
        T sum = T(f.x * T(x.len)), top = Less()(T(0), f.x) ? sum : f.x;
        return {sum, top, top, top, x.len};}
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {false, T(0)}; }
    static F assign(T x) { return {true, x}; }
};
template<typename T> using RangeAssignRangeMinSubarray = RangeAssignRangeMaxSubarray<T, std::greater<T>>;

// T: O(1) per call; M: O(1)
template<typename T>
struct RangeAssignRangeRunCount : RunCount<T> {
    using S = typename RunCount<T>::S;
    struct F { bool assign; T x; };
    static S mapping(const F &f, const S &x) { return f.assign && x.runs ? S{f.x, f.x, 1} : x; }
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {false, T()}; }
    static F assign(T x) { return {true, x}; }
};

// T: O(log(len)) for an assigning mapping in calls of M, O(1) for the rest; M: O(1)
// D: M with a static leaf(bit)
template<typename M>
struct RangeAssignFlipRangeProduct {
    // x = the fold of the bits; y = the fold of their complement
    struct S { typename M::S x, y; lng len; };
    // assign = the bit every element takes, -1 to keep them; flip = whether they flip afterwards
    struct F { int assign; bool flip; };
    [[no_unique_address]] M m;
    S op(const S &a, const S &b) const { return {m.op(a.x, b.x), m.op(a.y, b.y), a.len + b.len}; }
    S e() const { return {m.e(), m.e(), 0}; }
    S mapping(const F &f, const S &a) const {
        if (f.assign < 0) { return f.flip ? S{a.y, a.x, a.len} : a; }
        bool bit = bool(f.assign) != f.flip;
        return {monoidPow(M::leaf(bit), a.len, m), monoidPow(M::leaf(!bit), a.len, m), a.len};}
    static F composition(const F &f, const F &g) { return f.assign >= 0 ? f : F{g.assign, g.flip != f.flip}; }
    static F id() { return {-1, false}; }
    static S leaf(bool bit) { return {M::leaf(bit), M::leaf(!bit), 1}; }
    static F assign(bool bit) { return {int(bit), false}; }
    static F flip() { return {-1, true}; }
};

// T: O(1) per call; M: O(1)
struct RangeFlipRangeInversion {
    // inv = the pairs of a one before a zero
    struct S { lng zero, one, inv; };
    // F = whether every bit flips
    using F = bool;
    static S op(const S &a, const S &b) { return {a.zero + b.zero, a.one + b.one, a.inv + b.inv + a.one * b.zero}; }
    static S e() { return {0, 0, 0}; }
    static S mapping(const F &f, const S &x) { return f ? S{x.one, x.zero, x.zero * x.one - x.inv} : x; }
    static F composition(const F &f, const F &g) { return f != g; }
    static F id() { return false; }
    static S leaf(bool bit) { return bit ? S{0, 1, 0} : S{1, 0, 0}; }
    static F flip() { return true; }
};


// --- RANGE BITWISE AND GCD ---

// T: O(1) per call; M: O(1)
// D: T integral
template<typename T = ulng>
struct RangeAndOrXorRangeAndOrXor {
    // len = the number of elements, 0 in e()
    struct S { T band, bor, bxor; lng len; };
    using F = typename BitwiseComposite<T>::S;
    static S op(const S &a, const S &b) {
        if (!a.len) { return b; }
        if (!b.len) { return a; }
        return {T(a.band & b.band), T(a.bor | b.bor), T(a.bxor ^ b.bxor), a.len + b.len};}
    static S e() { return {T(~T(0)), T(0), T(0), 0}; }
    static S mapping(const F &f, const S &x) {
        if (!x.len) { return x; }
        T keep = f.a & ~f.b, flip = f.a & f.b;
        return {T((x.band & keep) | (~x.bor & flip) | (f.b & ~f.a)), T((x.bor & keep) | (~x.band & flip) | (f.b & ~f.a)),
                T((x.bxor & f.a) ^ (x.len & 1 ? f.b : T(0))), x.len};}
    static F composition(const F &f, const F &g) { return BitwiseComposite<T>::op(g, f); }
    static F id() { return BitwiseComposite<T>::e(); }
    static S leaf(T x) { return {x, x, x, 1}; }
    static F andWith(T x) { return BitwiseComposite<T>::andWith(x); }
    static F orWith(T x) { return BitwiseComposite<T>::orWith(x); }
    static F xorWith(T x) { return BitwiseComposite<T>::xorWith(x); }
    static F assign(T x) { return BitwiseComposite<T>::assign(x); }
};

// T: O(B) per call; M: O(B)
// D: values in [0, 2^B); R: sum(x) = the range sum, mod 2^w for unsigned T
template<typename T = ulng, int B = std::numeric_limits<std::make_unsigned_t<T>>::digits>
struct RangeAndOrXorRangeSum {
    // cnt[k] = the number of elements with bit k set
    struct S { array<lng, B> cnt; lng len; };
    using F = typename BitwiseComposite<T>::S;
    static S op(const S &x, const S &y) {
        S res{{}, x.len + y.len};
        for (int k = 0; k < B; ++k) { res.cnt[k] = x.cnt[k] + y.cnt[k]; }
        return res;}
    static S e() { return {{}, 0}; }
    static S mapping(const F &f, const S &x) {
        S res = x;
        for (int k = 0; k < B; ++k) {
            if (!(f.a >> k & 1)) { res.cnt[k] = f.b >> k & 1 ? x.len : 0; }
            else if (f.b >> k & 1) { res.cnt[k] = x.len - x.cnt[k]; }}
        return res;}
    static F composition(const F &f, const F &g) { return BitwiseComposite<T>::op(g, f); }
    static F id() { return BitwiseComposite<T>::e(); }
    static S leaf(T x) {
        S res{{}, 1};
        for (int k = 0; k < B; ++k) { res.cnt[k] = x >> k & 1; }
        return res;}
    static T sum(const S &x) {
        T res = T(0);
        for (int k = 0; k < B; ++k) { res = T(res + T(T(x.cnt[k]) << k)); }
        return res;}
    static F andWith(T x) { return BitwiseComposite<T>::andWith(x); }
    static F orWith(T x) { return BitwiseComposite<T>::orWith(x); }
    static F xorWith(T x) { return BitwiseComposite<T>::xorWith(x); }
    static F assign(T x) { return BitwiseComposite<T>::assign(x); }
};

// T: O(log(x)) per call; M: O(1)
// D: T integral, x = the largest value, values >= 0, every lcm of operands fits T
template<typename T, bool LCM = false>
struct RangeGcdLcmRangeGcdLcm {
    // g = the gcd; l = the lcm when LCM, else 0; len = 0 in e()
    struct S { T g, l; lng len; };
    // F = the map x -> lcm(gcd(x, a), b)
    struct F { T a, b; };
    static S op(const S &a, const S &b) {
        if (!a.len) { return b; }
        if (!b.len) { return a; }
        return {gcd(a.g, b.g), LCM ? lcm(a.l, b.l) : T(0), a.len + b.len};}
    static S e() { return {T(0), T(0), 0}; }
    static S mapping(const F &f, const S &x) {
        if (!x.len) { return x; }
        return {lcm(gcd(x.g, f.a), f.b), LCM ? lcm(gcd(x.l, f.a), f.b) : T(0), x.len};}
    static F composition(const F &f, const F &g) { return {gcd(g.a, f.a), lcm(gcd(g.b, f.a), f.b)}; }
    static F id() { return {T(0), T(1)}; }
    static S leaf(T x) { return {x, LCM ? x : T(0), 1}; }
    static F gcdWith(T x) { return {x, T(1)}; }
    static F lcmWith(T x) { return {T(0), x}; }
    static F assign(T x) { return {x, x}; }
};


// --- ADAPTERS ---

// T: O(1) per call beside f; M: O(1)
// D: f associative with identity unit
template<typename T, typename Op>
struct Monoid {
    using S = T;
    T unit;
    [[no_unique_address]] Op f;
    S op(const S &a, const S &b) const { return f(a, b); }
    S e() const { return unit; }
};

// T: O(1) per call beside act and compose; M: O(1)
// D: compose(f, g) = f after g, noop = the identity action
template<typename M, typename U, typename Map, typename Comp>
struct ActedMonoid : M {
    using S = typename M::S;
    using F = U;
    U noop;
    [[no_unique_address]] Map act;
    [[no_unique_address]] Comp compose;
    S mapping(const F &f, const S &x) const { return act(f, x); }
    F composition(const F &f, const F &g) const { return compose(f, g); }
    F id() const { return noop; }
};

// T: O(1) per call beside M; M: O(1)
// D: M a semigroup (S and op); R: an empty optional = the identity
template<typename M>
struct OptionalMonoid {
    using S = std::optional<typename M::S>;
    [[no_unique_address]] M m;
    S op(const S &a, const S &b) const { return a && b ? S(m.op(*a, *b)) : a ? a : b; }
    static S e() { return {}; }
};

// T: O(1) per call beside A and B; M: O(1)
template<typename A, typename B>
struct PairMonoid {
    using S = pair<typename A::S, typename B::S>;
    [[no_unique_address]] A a;
    [[no_unique_address]] B b;
    S op(const S &x, const S &y) const { return {a.op(x.first, y.first), b.op(x.second, y.second)}; }
    S e() const { return {a.e(), b.e()}; }
};

// T: O(K) per call in calls of M; M: O(K)
// D: M::S default-constructible
template<typename M, int K>
struct ArrayMonoid {
    using S = array<typename M::S, K>;
    [[no_unique_address]] M m;
    S op(const S &x, const S &y) const {
        S res = x;
        for (int i = 0; i < K; ++i) { res[i] = m.op(x[i], y[i]); }
        return res;}
    S e() const { S res; res.fill(m.e()); return res; }
};

// T: O(1) per call in calls of M and N; M: O(1)
// D: N on M's values, idempotent, M distributes over it from the left
template<typename M, typename N>
struct PrefixFold {
    // total = the product; best = the N-fold of the products of all prefixes, the empty one included
    struct S { typename M::S total, best; };
    [[no_unique_address]] M m;
    [[no_unique_address]] N k;
    S op(const S &a, const S &b) const { return {m.op(a.total, b.total), k.op(a.best, m.op(a.total, b.best))}; }
    S e() const { return {m.e(), m.e()}; }
    S leaf(const typename M::S &x) const { return {x, k.op(m.e(), x)}; }
};

// T: O(1) per call beside M; M: O(1)
// R: op(a, b) = M::op(b, a)
template<typename M>
struct Opposite : M {
    using S = typename M::S;
    S op(const S &a, const S &b) const { return M::op(b, a); }
};

// T: O(1) per call in calls of M; M: O(1)
template<typename M>
struct Reversible : M {
    // x = the product; y = the reversed product
    struct S { typename M::S x, y; };
    S op(const S &a, const S &b) const { return {M::op(a.x, b.x), M::op(b.y, a.y)}; }
    S e() const { return {M::e(), M::e()}; }
    static S reverse(const S &a) { return {a.y, a.x}; }
    static S leaf(const typename M::S &v) { return {v, v}; }
    template<typename G>
    S mapping(const G &f, const S &a) const { return {M::mapping(f, a.x), M::mapping(f, a.y)}; }
};

// T: O(1) per call beside M; M: O(1)
// R: composition(f, g) = m.op(g, f), mapping = eval where M has it
template<typename M>
struct MonoidAction {
    using F = typename M::S;
    [[no_unique_address]] M m;
    template<typename X> auto mapping(const F &f, const X &x) const requires requires { m.eval(f, x); } { return m.eval(f, x); }
    F composition(const F &f, const F &g) const { return m.op(g, f); }
    F id() const { return m.e(); }
};
