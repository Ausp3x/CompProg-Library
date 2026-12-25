#include "../../02-Data Structures/000-monoids.hpp"
#include "../../02-Data Structures/003-segmenttree.hpp"
#include "../../02-Data Structures/012-lazysegmenttree.hpp"
#include "../../01-Core/07-modint.hpp"
#include "../../01-Core/08-modintmini.hpp"

namespace {
    ulng seed = 20261017;
    string mode = "full", context;
    lng checks = 0;
    constexpr lng P = 998244353;
    using Rng = std::mt19937_64;
    using Mat = array<array<lng, 3>, 3>;
    lng rnd(Rng &rng, lng lo, lng hi) { return lo + lng(rng() % ulng(hi - lo + 1)); }
    string show(lll x) { return std::to_string(lng(x)); }
    template<typename T> string show(const T &x) { std::ostringstream s; s << x; return s.str(); }
    template<typename T, typename U> string show(const pair<T, U> &p) { return "(" + show(p.first) + "," + show(p.second) + ")"; }
    template<typename T, size_t K> string show(const array<T, K> &a) {
        string s = "[";
        for (size_t i = 0; i < K; ++i) { s += (i ? "," : "") + show(a[i]); }
        return s + "]";}
    template<typename T> string show(const vector<T> &a) {
        string s = "[";
        for (size_t i = 0; i < a.size(); ++i) { s += (i ? "," : "") + show(a[i]); }
        return s + "]";}
    template<typename... T> string show(const tuple<T...> &t) {
        string s = "(";
        std::apply([&](const auto &...x) { int k = 0; ((s += (k++ ? "," : "") + show(x)), ...); }, t);
        return s + ")";}
    template<typename T, typename U> void checkEqual(const T &got, const U &want, const string &op) {
        ++checks;
        if (!(got == want)) {
            throw std::runtime_error(context + " operation=" + op + " expected=" + show(want) + " actual=" + show(got));}}
    lng mulmod(lng a, lng b) { return lng(lll(a) * b % P); }

    // Acted specs: draw(rng, a, l, r) applies the action's meaning to a[l, r) and returns the preset's encoding of it.
    struct AddSum {
        using A = RangeAddRangeSum<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -5, 5); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -3, 3); for (int i = l; i < r; ++i) { a[i] += x; } return A::add(x); }
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return tuple(s.sum, s.len); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s += a[i]; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };
    template<bool MAX> struct AddMinMax {
        using A = std::conditional_t<MAX, RangeAddRangeMax<lng>, RangeAddRangeMin<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -4, 4); for (int i = l; i < r; ++i) { a[i] += x; } return A::add(x); }
        static A::S leaf(int, V v) { return v; }
        static auto key(const A::S &s) { return tuple(s); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng s = MAX ? std::numeric_limits<lng>::lowest() : std::numeric_limits<lng>::max();
            for (int i = l; i < r; ++i) { s = MAX ? max(s, a[i]) : min(s, a[i]); }
            return tuple(s);}
        static bool ok(const auto &k, lng t) { return MAX ? std::get<0>(k) <= t : std::get<0>(k) >= t; }
    };
    template<bool MAX> struct AddIndex {
        using A = std::conditional_t<MAX, RangeAddRangeMaxIndex<lng>, RangeAddRangeMinIndex<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -3, 3); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -2, 2); for (int i = l; i < r; ++i) { a[i] += x; } return A::add(x); }
        static A::S leaf(int i, V v) { return A::leaf(i, v); }
        static auto key(const A::S &s) { return s.i < 0 ? tuple(lng(0), lng(-1)) : tuple(s.x, s.i); }
        static auto expect(const vector<V> &a, int l, int r) {
            tuple res(lng(0), lng(-1));
            for (int i = l; i < r; ++i) {
                if (std::get<1>(res) < 0 || (MAX ? a[i] > std::get<0>(res) : a[i] < std::get<0>(res))) { res = tuple(a[i], lng(i)); }}
            return res;}
        static bool ok(const auto &k, lng t) { return std::get<1>(k) < 0 || (MAX ? std::get<0>(k) <= t : std::get<0>(k) >= t); }
    };
    template<bool MAX> struct AddCount {
        using A = std::conditional_t<MAX, RangeAddRangeMaxCount<lng>, RangeAddRangeMinCount<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -2, 2); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -2, 2); for (int i = l; i < r; ++i) { a[i] += x; } return A::add(x); }
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return tuple(s.cnt ? s.x : 0, s.cnt); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0)); }
            lng m = MAX ? *std::max_element(a.begin() + l, a.begin() + r) : *std::min_element(a.begin() + l, a.begin() + r);
            return tuple(m, lng(std::count(a.begin() + l, a.begin() + r, m)));}
        static bool ok(const auto &k, lng t) { return std::get<1>(k) == 0 || (MAX ? std::get<0>(k) <= t : std::get<0>(k) >= t); }
    };
    template<typename R> struct AffineSumOf {
        using A = RangeAffineRangeSum<R>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, P - 1); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, 0, P - 1), y = rnd(rng, 0, P - 1);
            for (int i = l; i < r; ++i) { a[i] = (mulmod(x, a[i]) + y) % P; }
            return A::affine(R(x), R(y));}
        static A::S leaf(int, V v) { return A::leaf(R(v)); }
        static auto key(const A::S &s) { return tuple(lng(s.sum.val()), lng(s.len.val())); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s = (s + a[i]) % P; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };
    using AffineSum = AffineSumOf<mint>;
    template<typename R> struct AffineSquaresOf {
        using A = RangeAffineRangeSumSquares<R>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, P - 1); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, 0, P - 1), y = rnd(rng, 0, P - 1);
            for (int i = l; i < r; ++i) { a[i] = (mulmod(x, a[i]) + y) % P; }
            return A::affine(R(x), R(y));}
        static A::S leaf(int, V v) { return A::leaf(R(v)); }
        static auto key(const A::S &s) { return tuple(lng(s.sum.val()), lng(s.sq.val()), lng(s.len.val())); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng s = 0, q = 0;
            for (int i = l; i < r; ++i) { s = (s + a[i]) % P; q = (q + mulmod(a[i], a[i])) % P; }
            return tuple(s, q, lng(r - l));}
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    using AffineSquares = AffineSquaresOf<mint>;
    struct AssignSum {
        using A = RangeAssignRangeSum<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, 6); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            if (rng() % 4 == 0) { return A::id(); }
            lng x = rnd(rng, 0, 6);
            for (int i = l; i < r; ++i) { a[i] = x; }
            return A::assign(x);}
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return tuple(s.sum, s.len); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s += a[i]; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<0>(k) <= 2 * t; }
    };
    tuple<lng, lng, lng> composite(const vector<pair<lng, lng>> &a, int l, int r, bool backwards) {
        lng ca = 1, cb = 0;
        for (int k = 0; k < r - l; ++k) {
            auto [x, y] = a[backwards ? r - 1 - k : l + k];
            ca = mulmod(x, ca); cb = (mulmod(x, cb) + y) % P;}
        return tuple(ca, cb, lng(r - l));}
    template<typename A>
    typename A::F drawComposite(Rng &rng, vector<pair<lng, lng>> &a, int l, int r) {
        if (rng() % 4 == 0) { return A::id(); }
        lng x = rnd(rng, 0, P - 1), y = rnd(rng, 0, P - 1);
        for (int i = l; i < r; ++i) { a[i] = {x, y}; }
        return A::assign(mint(x), mint(y));}
    struct AssignComposite {
        using A = RangeAssignRangeComposite<mint>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawComposite<A>(rng, a, l, r); }
        static A::S leaf(int, V v) { return A::leaf(mint(v.first), mint(v.second)); }
        static auto key(const A::S &s) { return tuple(lng(s.a.val()), lng(s.b.val()), s.len); }
        static auto expect(const vector<V> &a, int l, int r) { return composite(a, l, r, false); }
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    struct OppositeComposite {
        using A = Opposite<RangeAssignRangeComposite<mint>>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawComposite<A>(rng, a, l, r); }
        static A::S leaf(int, V v) { return A::leaf(mint(v.first), mint(v.second)); }
        static auto key(const A::S &s) { return tuple(lng(s.a.val()), lng(s.b.val()), s.len); }
        static auto expect(const vector<V> &a, int l, int r) { return composite(a, l, r, true); }
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    struct ReversibleComposite {
        using B = RangeAssignRangeComposite<mint>;
        using A = Reversible<B>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawComposite<A>(rng, a, l, r); }
        static A::S leaf(int, V v) { return A::leaf(B::leaf(mint(v.first), mint(v.second))); }
        static auto key(const A::S &s) {
            auto t = A::reverse(A::reverse(s));
            return tuple(lng(t.x.a.val()), lng(t.x.b.val()), t.x.len, lng(A::reverse(s).x.a.val()), lng(A::reverse(s).x.b.val()), s.y.len);}
        static auto expect(const vector<V> &a, int l, int r) { return std::tuple_cat(composite(a, l, r, false), tuple(std::get<0>(composite(a, l, r, true)), std::get<1>(composite(a, l, r, true)), lng(r - l))); }
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    struct Arithmetic {
        using A = RangeArithmeticAddRangeSum<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng first = rnd(rng, -5, 5), d = rnd(rng, -3, 3);
            for (int i = l; i < r; ++i) { a[i] += first + d * (i - l); }
            return A::progression(l, first, d);}
        static A::S leaf(int i, V v) { return A::leaf(i, v); }
        static auto key(const A::S &s) { return tuple(s.sum, s.len, s.idx); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0, x = 0; for (int i = l; i < r; ++i) { s += a[i]; x += i; } return tuple(s, lng(r - l), x); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };
    struct SumMinMaxIndex {
        using A = RangeAffineRangeSumMinMaxIndex<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -4, 4); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, -1, 1), y = rnd(rng, -3, 3);
            for (int i = l; i < r; ++i) { a[i] = x * a[i] + y; }
            return A::affine(x, y);}
        static A::S leaf(int i, V v) { return A::leaf(i, v); }
        static auto key(const A::S &s) { return s.len ? tuple(s.sum, s.mx, s.mn, s.len, s.mxi, s.mni) : tuple(lng(0), lng(0), lng(0), lng(0), lng(-1), lng(-1)); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0), lng(0), lng(0), lng(-1), lng(-1)); }
            lng s = 0, mx = a[l], mn = a[l], mxi = l, mni = l;
            for (int i = l; i < r; ++i) {
                s += a[i];
                if (a[i] > mx) { mx = a[i]; mxi = i; }
                if (a[i] < mn) { mn = a[i]; mni = i; }}
            return tuple(s, mx, mn, lng(r - l), mxi, mni);}
        static bool ok(const auto &k, lng t) { return std::get<3>(k) == 0 || (std::get<2>(k) >= t && std::get<1>(k) <= t + 6); }
    };
    // Bitwise action meaning on a value: kind 0 and, 1 or, 2 xor, 3 assign.
    ulng bitwiseMeaning(int kind, ulng v, ulng x) { return kind == 0 ? v & x : kind == 1 ? v | x : kind == 2 ? v ^ x : x; }
    template<typename A>
    typename A::F drawBitwise(Rng &rng, vector<ulng> &a, int l, int r, ulng mask) {
        ulng w = (rng() % 3 ? rng() % 16 : rng()) & mask;
        const auto x = decltype(A::F::a)(w);
        int kind = int(rng() % 4);
        for (int i = l; i < r; ++i) { a[i] = bitwiseMeaning(kind, a[i], w); }
        return kind == 0 ? A::andWith(x) : kind == 1 ? A::orWith(x) : kind == 2 ? A::xorWith(x) : A::assign(x);}
    template<typename T = ulng> struct AndOrXor {
        using A = RangeAndOrXorRangeAndOrXor<T>; using V = ulng;
        static constexpr ulng MASK = std::make_unsigned_t<T>(-1);
        static ulng bits(T x) { return std::make_unsigned_t<T>(x); }
        static V value(Rng &rng) { return (rng() % 3 ? rng() % 16 : rng()) & MASK; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawBitwise<A>(rng, a, l, r, MASK); }
        static A::S leaf(int, V v) { return A::leaf(T(v)); }
        static auto key(const A::S &s) { return s.len ? tuple(bits(s.band), bits(s.bor), bits(s.bxor), s.len) : tuple(MASK, ulng(0), ulng(0), lng(0)); }
        static auto expect(const vector<V> &a, int l, int r) {
            ulng x = MASK, y = 0, z = 0;
            for (int i = l; i < r; ++i) { x &= a[i]; y |= a[i]; z ^= a[i]; }
            return tuple(x, y, z, lng(r - l));}
        static bool ok(const auto &k, lng t) { return (std::get<0>(k) & ulng(t & 15)) == ulng(t & 15); }
    };
    template<int B, typename T = ulng> struct AndOrXorSum {
        using A = RangeAndOrXorRangeSum<T, B>; using V = ulng;
        static constexpr ulng MASK = B == 64 ? ~ulng(0) : (ulng(1) << B) - 1;
        static V value(Rng &rng) { return (rng() % 3 ? rng() % 16 : rng()) & MASK; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawBitwise<A>(rng, a, l, r, MASK); }
        static A::S leaf(int, V v) { return A::leaf(T(v)); }
        static auto key(const A::S &s) { return tuple(ulng(A::sum(s)), s.len); }
        static auto expect(const vector<V> &a, int l, int r) { ulng s = 0; for (int i = l; i < r; ++i) { s += a[i]; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };
    template<bool LCM, typename T = lng> struct GcdLcm {
        using A = RangeGcdLcmRangeGcdLcm<T, LCM>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, 12); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, 0, 12);
            int kind = int(rng() % 3);
            for (int i = l; i < r; ++i) { a[i] = kind == 0 ? gcd(a[i], x) : kind == 1 ? lcm(a[i], x) : x; }
            return kind == 0 ? A::gcdWith(T(x)) : kind == 1 ? A::lcmWith(T(x)) : A::assign(T(x));}
        static A::S leaf(int, V v) { return A::leaf(T(v)); }
        static auto key(const A::S &s) { return s.len ? tuple(lng(s.g), lng(s.l), s.len) : tuple(lng(0), lng(0), lng(0)); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0), lng(0)); }
            lng g = 0, m = 1;
            for (int i = l; i < r; ++i) { g = gcd(g, a[i]); m = lcm(m, a[i]); }
            return tuple(g, LCM ? m : 0, lng(r - l));}
        static bool ok(const auto &k, lng t) { return std::get<0>(k) % max<lng>(1, t % 7) == 0; }
    };
    // The larger of two values, or the smaller one for the Min forms.
    template<bool MIN> lng pick(lng x, lng y) { return MIN ? min(x, y) : max(x, y); }
    template<bool MIN>
    tuple<lng, lng, lng, lng, lng> kadane(const vector<lng> &a, int l, int r) {
        if (l == r) { return tuple(lng(0), lng(0), lng(0), lng(0), lng(0)); }
        lng sum = 0, pre = a[l], suf = a[r - 1], best = a[l];
        for (int i = l; i < r; ++i) {
            sum += a[i]; pre = pick<MIN>(pre, sum);
            lng s = 0;
            for (int j = i; j < r; ++j) { s += a[j]; best = pick<MIN>(best, s); }}
        for (lng i = r - 1, s = 0; i >= l; --i) { s += a[i]; suf = pick<MIN>(suf, s); }
        return tuple(sum, pre, suf, best, lng(r - l));}
    template<bool MIN> struct AssignMaxSubarray {
        using A = std::conditional_t<MIN, RangeAssignRangeMinSubarray<lng>, RangeAssignRangeMaxSubarray<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -6, 6); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            if (rng() % 4 == 0) { return A::id(); }
            lng x = rnd(rng, -6, 6);
            for (int i = l; i < r; ++i) { a[i] = x; }
            return A::assign(x);}
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return s.len ? tuple(s.sum, s.pre, s.suf, s.best, s.len) : tuple(lng(0), lng(0), lng(0), lng(0), lng(0)); }
        static auto expect(const vector<V> &a, int l, int r) { return kadane<MIN>(a, l, r); }
        static bool ok(const auto &k, lng t) { return std::get<4>(k) == 0 || (MIN ? std::get<3>(k) >= t : std::get<3>(k) <= t); }
    };
    tuple<int, int, lng> runs(const vector<int> &a, int l, int r) {
        if (l == r) { return tuple(0, 0, lng(0)); }
        lng c = 1;
        for (int i = l + 1; i < r; ++i) { c += a[i] != a[i - 1]; }
        return tuple(a[l], a[r - 1], c);}
    struct AssignRunCount {
        using A = RangeAssignRangeRunCount<int>; using V = int;
        static V value(Rng &rng) { return int(rnd(rng, 0, 2)); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            if (rng() % 4 == 0) { return A::id(); }
            int x = int(rnd(rng, 0, 2));
            for (int i = l; i < r; ++i) { a[i] = x; }
            return A::assign(x);}
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return s.runs ? tuple(s.first, s.last, s.runs) : tuple(0, 0, lng(0)); }
        static auto expect(const vector<V> &a, int l, int r) { return runs(a, l, r); }
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    struct Clamp {
        using A = RangeAddChminChmaxRangeMinMax<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, -9, 9);
            int kind = int(rng() % 5);
            for (int i = l; i < r; ++i) { a[i] = kind == 0 ? a[i] + x / 3 : kind == 1 ? min(a[i], x) : kind == 2 ? max(a[i], x) : kind == 3 ? x : a[i]; }
            return kind == 0 ? A::add(x / 3) : kind == 1 ? A::chmin(x) : kind == 2 ? A::chmax(x) : kind == 3 ? A::assign(x) : A::id();}
        static A::S leaf(int, V v) { return MinMax<lng>::leaf(v); }
        static auto key(const A::S &s) { return s.mx < s.mn ? tuple(lng(0), lng(0), false) : tuple(s.mn, s.mx, true); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0), false); }
            return tuple(*std::min_element(a.begin() + l, a.begin() + r), *std::max_element(a.begin() + l, a.begin() + r), true);}
        static bool ok(const auto &k, lng t) { return !std::get<2>(k) || std::get<1>(k) <= t; }
    };
    struct FlipInversion {
        using A = RangeFlipRangeInversion; using V = int;
        static V value(Rng &rng) { return int(rng() % 2); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            if (rng() % 3 == 0) { return A::id(); }
            for (int i = l; i < r; ++i) { a[i] ^= 1; }
            return A::flip();}
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return tuple(s.zero, s.one, s.inv); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng z = 0, o = 0, inv = 0;
            for (int i = l; i < r; ++i) {
                for (int j = i + 1; j < r; ++j) { inv += a[i] > a[j]; }
                (a[i] ? o : z) += 1;}
            return tuple(z, o, inv);}
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    tuple<lng, lng, lng, lng, lng> longest(const vector<int> &a, int l, int r, int one) {
        lng ones = 0, best = 0, cur = 0, pre = 0, suf = 0;
        for (int i = l; i < r; ++i) {
            bool b = a[i] == one; ones += b; cur = b ? cur + 1 : 0; best = max(best, cur);}
        while (l + pre < r && a[l + pre] == one) { ++pre; }
        while (suf < r - l && a[r - 1 - suf] == one) { ++suf; }
        return tuple(lng(r - l), ones, pre, suf, best);}
    struct AssignFlipRun {
        using A = RangeAssignFlipRangeProduct<LongestRun>; using V = int;
        static V value(Rng &rng) { return int(rng() % 2); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            int kind = int(rng() % 4);
            for (int i = l; i < r; ++i) { a[i] = kind == 0 ? 0 : kind == 1 ? 1 : kind == 2 ? a[i] ^ 1 : a[i]; }
            return kind < 2 ? A::assign(kind == 1) : kind == 2 ? A::flip() : A::id();}
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return std::tuple_cat(tuple(s.x.len, s.x.ones, s.x.pre, s.x.suf, s.x.best), tuple(s.y.len, s.y.ones, s.y.pre, s.y.suf, s.y.best), tuple(s.len)); }
        static auto expect(const vector<V> &a, int l, int r) { return std::tuple_cat(longest(a, l, r, 1), longest(a, l, r, 0), tuple(lng(r - l))); }
        static bool ok(const auto &k, lng t) { return std::get<4>(k) <= t; }
    };
    template<typename R> struct LinearOf {
        using A = RangeLinearRangeSum<R, 3>; using V = array<lng, 3>;
        static V value(Rng &rng) { return {1, rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            Mat m{};
            m[0][0] = 1;
            for (int i = 1; i < 3; ++i) {
                for (int j = 0; j < 3; ++j) { m[i][j] = rng() % 3 ? rnd(rng, 0, 3) : rnd(rng, 0, P - 1); }}
            for (int k = l; k < r; ++k) {
                V v{};
                for (int i = 0; i < 3; ++i) {
                    for (int j = 0; j < 3; ++j) { v[i] = (v[i] + mulmod(m[i][j], a[k][j])) % P; }}
                a[k] = v;}
            typename A::F f;
            for (int i = 0; i < 3; ++i) {
                for (int j = 0; j < 3; ++j) { f[i][j] = R(m[i][j]); }}
            return f;}
        static A::S leaf(int, V v) { return {R(v[0]), R(v[1]), R(v[2])}; }
        static auto key(const A::S &s) { return tuple(lng(s[0].val()), lng(s[1].val()), lng(s[2].val())); }
        static auto expect(const vector<V> &a, int l, int r) {
            V s{};
            for (int i = l; i < r; ++i) {
                for (int j = 0; j < 3; ++j) { s[j] = (s[j] + a[i][j]) % P; }}
            return tuple(s[0], s[1], s[2]);}
        static bool ok(const auto &k, lng t) { return std::get<0>(k) <= t; }
    };
    using Linear = LinearOf<mint>;
    // Function-adapter and stateful acted monoids: range add range min through lambdas, affine sums modulo a runtime runtimeMod.
    inline constexpr auto addMin = [](lng f, lng x) { return x == std::numeric_limits<lng>::max() ? x : x + f; };
    inline constexpr auto addAdd = [](lng f, lng g) { return f + g; };
    struct LambdaMin {
        using A = ActedMonoid<Min<lng>, lng, std::decay_t<decltype(addMin)>, std::decay_t<decltype(addAdd)>>; using V = lng;
        static A make() { return ActedMonoid{Min<lng>{}, lng(0), addMin, addAdd}; }
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -4, 4); for (int i = l; i < r; ++i) { a[i] += x; } return x; }
        static A::S leaf(int, V v) { return v; }
        static auto key(const A::S &s) { return tuple(s); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = std::numeric_limits<lng>::max(); for (int i = l; i < r; ++i) { s = min(s, a[i]); } return tuple(s); }
        static bool ok(const auto &k, lng t) { return std::get<0>(k) >= t; }
    };
    lng runtimeMod = 1000000007;
    struct ModAffine {
        lng mod;
        struct S { lng sum, len; };
        struct F { lng a, b; };
        S op(const S &x, const S &y) const { return {(x.sum + y.sum) % mod, x.len + y.len}; }
        S e() const { return {0, 0}; }
        S mapping(const F &f, const S &x) const { return {lng((lll(f.a) * x.sum + lll(f.b) * x.len) % mod), x.len}; }
        F composition(const F &f, const F &g) const { return {lng(lll(f.a) * g.a % mod), lng((lll(f.a) * g.b + f.b) % mod)}; }
        F id() const { return {1, 0}; }
    };
    template<typename A>
    struct ModSpec {
        using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, runtimeMod - 1); }
        static typename A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, 0, runtimeMod - 1), y = rnd(rng, 0, runtimeMod - 1);
            for (int i = l; i < r; ++i) { a[i] = lng((lll(x) * a[i] + y) % runtimeMod); }
            return {x, y};}
        static typename A::S leaf(int, V v) { return {v, 1}; }
        static auto key(const typename A::S &s) { return tuple(s.sum, s.len); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s = (s + a[i]) % runtimeMod; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };
    struct StatefulAffine : ModSpec<ModAffine> {
        using A = ModAffine;
        static A make() { return {runtimeMod}; }
    };
    auto lambdaAffine(lng mod) {
        auto op = [mod](const ModAffine::S &x, const ModAffine::S &y) { return ModAffine::S{(x.sum + y.sum) % mod, x.len + y.len}; };
        auto act = [mod](const ModAffine::F &f, const ModAffine::S &x) { return ModAffine::S{lng((lll(f.a) * x.sum + lll(f.b) * x.len) % mod), x.len}; };
        auto compose = [mod](const ModAffine::F &f, const ModAffine::F &g) { return ModAffine::F{lng(lll(f.a) * g.a % mod), lng((lll(f.a) * g.b + f.b) % mod)}; };
        return ActedMonoid{Monoid{ModAffine::S{0, 0}, op}, ModAffine::F{1, 0}, act, compose};}
    using LambdaAffine = decltype(lambdaAffine(0));
    struct CapturingAffine : ModSpec<LambdaAffine> {
        using A = LambdaAffine;
        static A make() { return lambdaAffine(runtimeMod); }
    };

    template<typename M, typename C>
    M makeMonoid() {
        if constexpr (requires { C::make(); }) { return C::make(); }
        else { return M{}; }}

    template<typename C>
    void history(Rng &rng, const string &name, int n, int steps) {
        using A = typename C::A;
        using S = typename A::S;
        vector<typename C::V> a(n);
        vector<S> leaves;
        for (int i = 0; i < n; ++i) { a[i] = C::value(rng); leaves.push_back(C::leaf(i, a[i])); }
        LazySegmentTree<A> t(leaves, makeMonoid<A, C>());
        context = name + " n=" + show(n) + " seed=" + show(seed);
        bool all = n <= 17;
        auto verify = [&](const string &when) {
            if (all) {
                for (int l = 0; l <= n; ++l) {
                    for (int r = l; r <= n; ++r) { checkEqual(C::key(t.prod(l, r)), C::expect(a, l, r), when + " prod(" + show(l) + "," + show(r) + ")"); }}}
            checkEqual(C::key(t.allProd()), C::expect(a, 0, n), when + " allProd");};
        verify("build");
        for (int step = 0; step < steps; ++step) {
            int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
            if (l > r) { swap(l, r); }
            int p = n ? int(rnd(rng, 0, n - 1)) : 0;
            string at = "step=" + show(step);
            switch (rng() % 9) {
                case 0:
                    if (n) { a[p] = C::value(rng); t.set(p, C::leaf(p, a[p])); }
                    break;
                case 1:
                    if (n) { checkEqual(C::key(t.get(p)), C::expect(a, p, p + 1), at + " get(" + show(p) + ")"); }
                    break;
                case 2:
                    if (n) { t.apply(p, C::draw(rng, a, p, p + 1)); }
                    break;
                case 3: case 4:
                    t.apply(l, r, C::draw(rng, a, l, r));
                    break;
                case 5:
                    checkEqual(C::key(t.prod(l, r)), C::expect(a, l, r), at + " prod(" + show(l) + "," + show(r) + ")");
                    break;
                case 6: {
                    lng th = rnd(rng, -6, n + 6);
                    if (!C::ok(C::expect(a, l, l), th)) { break; }
                    int want = l;
                    while (want < n && C::ok(C::expect(a, l, want + 1), th)) { ++want; }
                    checkEqual(t.maxRight(l, [&](const S &s) { return C::ok(C::key(s), th); }), want, at + " maxRight(" + show(l) + ",t=" + show(th) + ")");
                    break;}
                case 7: {
                    lng th = rnd(rng, -6, n + 6);
                    if (!C::ok(C::expect(a, r, r), th)) { break; }
                    int want = r;
                    while (want > 0 && C::ok(C::expect(a, want - 1, r), th)) { --want; }
                    checkEqual(t.minLeft(r, [&](const S &s) { return C::ok(C::key(s), th); }), want, at + " minLeft(" + show(r) + ",t=" + show(th) + ")");
                    break;}
                default: {
                    auto v = t.values();
                    checkEqual(int(v.size()), n, at + " values size");
                    for (int i = 0; i < n; ++i) { checkEqual(C::key(v[i]), C::expect(a, i, i + 1), at + " values[" + show(i) + "]"); }}}
            if (all) { verify(at); }
            else { checkEqual(C::key(t.allProd()), C::expect(a, 0, n), at + " allProd"); }}}

    vector<int> sizes() {
        if (mode == "quick") { return {0, 1, 2, 3, 5, 8, 9}; }
        vector<int> s{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33, 100};
        if (mode == "stress") { s.push_back(257); }
        return s;}
    template<typename C>
    void preset(Rng &rng, const string &name) {
        int steps = mode == "quick" ? 60 : mode == "full" ? 300 : 600;
        for (int n : sizes()) { history<C>(rng, name, n, n > 17 ? 4 * steps : steps); }
        std::cout << "PASS lazy " << name << '\n';}

    // Plain specs: SegmentTree<M> over leaf(i, v) against the brute meaning of the raw values.
    template<typename T, typename M, lng LO, lng HI> struct Numeric {
        using V = lng;
        static V value(Rng &rng) { return rnd(rng, LO, HI); }
        static typename M::S leaf(int, V v) { return T(v); }
    };
    struct SumP : Numeric<lng, Sum<lng>, -9, 9> {
        using M = Sum<lng>;
        static auto key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) { return std::accumulate(a.begin() + l, a.begin() + r, lng(0)); }
    };
    template<typename R> struct MulPOf {
        using M = Mul<R>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, P - 1); }
        static M::S leaf(int, V v) { return R(v); }
        static lng key(const R &s) { return s.val(); }
        static lng expect(const vector<V> &a, int l, int r) { lng s = 1; for (int i = l; i < r; ++i) { s = mulmod(s, a[i]); } return s; }
    };
    using MulP = MulPOf<mint>;
    template<bool MAX> struct ExtremeP : Numeric<lng, Min<lng>, -9, 9> {
        using M = std::conditional_t<MAX, Max<lng>, Min<lng>>;
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) {
            lng s = MAX ? std::numeric_limits<lng>::lowest() : std::numeric_limits<lng>::max();
            for (int i = l; i < r; ++i) { s = MAX ? max(s, a[i]) : min(s, a[i]); }
            return s;}
    };
    struct MinMaxP {
        using M = MinMax<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return s.mx < s.mn ? tuple(lng(0), lng(0), false) : tuple(s.mn, s.mx, true); }
        static auto expect(const vector<V> &a, int l, int r) { return Clamp::expect(a, l, r); }
    };
    template<int KIND> struct BitsP {
        using M = std::conditional_t<KIND == 0, And<ulng>, std::conditional_t<KIND == 1, Or<ulng>, Xor<ulng>>>; using V = ulng;
        static V value(Rng &rng) { return rng() % 2 ? rng() % 16 : rng(); }
        static M::S leaf(int, V v) { return v; }
        static ulng key(ulng s) { return s; }
        static ulng expect(const vector<V> &a, int l, int r) {
            ulng s = KIND == 0 ? ~ulng(0) : 0;
            for (int i = l; i < r; ++i) { s = KIND == 0 ? s & a[i] : KIND == 1 ? s | a[i] : s ^ a[i]; }
            return s;}
    };
    lng euclid(lng a, lng b) { a = a < 0 ? -a : a; b = b < 0 ? -b : b; while (b) { a %= b; swap(a, b); } return a; }
    struct GcdP : Numeric<lng, Gcd<lng>, 0, 30> {
        using M = Gcd<lng>;
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) { lng g = 0; for (int i = l; i < r; ++i) { g = euclid(g, a[i]); } return g; }
    };
    struct LcmP : Numeric<lng, Lcm<lng>, 1, 6> {
        using M = Lcm<lng>;
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) {
            lng m = 1;
            for (int i = l; i < r; ++i) { m = m / euclid(m, a[i]) * a[i]; }
            return m;}
    };
    template<typename R> struct AffinePOf {
        using M = AffineComposite<R>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static M::S leaf(int, V v) { return {R(v.first), R(v.second)}; }
        static auto key(const M::S &s) { return tuple(lng(s.a.val()), lng(s.b.val()), lng(M::eval(s, R(12345)).val())); }
        static auto expect(const vector<V> &a, int l, int r) {
            auto [ca, cb, len] = composite(a, l, r, false);
            lng x = 12345;
            for (int i = l; i < r; ++i) { x = (mulmod(a[i].first, x) + a[i].second) % P; }
            return tuple(ca, cb, x);}
    };
    using AffineP = AffinePOf<mint>;
    // A clamp chain value: kind 0 add, 1 chmin, 2 chmax, 3 assign; probes from -40 to 40 determine the slope-1 clamp map.
    struct ClampP {
        using M = AddChminChmax<lng>; using V = pair<int, lng>;
        static V value(Rng &rng) { return {int(rng() % 4), rnd(rng, -9, 9)}; }
        static M::S leaf(int, V v) { return v.first == 0 ? M::add(v.second) : v.first == 1 ? M::chmin(v.second) : v.first == 2 ? M::chmax(v.second) : M::assign(v.second); }
        static vector<lng> key(const M::S &s) { vector<lng> res; for (lng x = -40; x <= 40; ++x) { res.push_back(M::eval(s, x)); } return res; }
        static vector<lng> expect(const vector<V> &a, int l, int r) {
            vector<lng> res;
            for (lng x = -40; x <= 40; ++x) {
                lng y = x;
                for (int i = l; i < r; ++i) {
                    auto [k, c] = a[i];
                    y = k == 0 ? y + c : k == 1 ? min(y, c) : k == 2 ? max(y, c) : c;}
                res.push_back(y);}
            return res;}
    };
    struct BitwiseP {
        using M = BitwiseComposite<ulng>; using V = pair<int, ulng>;
        static V value(Rng &rng) { return {int(rng() % 4), rng() % 2 ? rng() % 16 : rng()}; }
        static M::S leaf(int, V v) { return v.first == 0 ? M::andWith(v.second) : v.first == 1 ? M::orWith(v.second) : v.first == 2 ? M::xorWith(v.second) : M::assign(v.second); }
        static auto key(const M::S &s) { return tuple(M::eval(s, 0), M::eval(s, ~ulng(0)), M::eval(s, 0x5a5a5a5a5a5a5a5aULL)); }
        static auto expect(const vector<V> &a, int l, int r) {
            array<ulng, 3> x{0, ~ulng(0), 0x5a5a5a5a5a5a5a5aULL};
            for (ulng &y : x) {
                for (int i = l; i < r; ++i) { y = bitwiseMeaning(a[i].first, y, a[i].second); }}
            return tuple(x[0], x[1], x[2]);}
    };
    template<bool MAX, bool RIGHT> struct IndexP {
        using M = std::conditional_t<RIGHT, Opposite<MinIndex<lng>>, std::conditional_t<MAX, MaxIndex<lng>, MinIndex<lng>>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -3, 3); }
        static M::S leaf(int i, V v) { return M::leaf(i, v); }
        static auto key(const M::S &s) { return s.i < 0 ? tuple(lng(0), lng(-1)) : tuple(s.x, s.i); }
        static auto expect(const vector<V> &a, int l, int r) {
            tuple res(lng(0), lng(-1));
            for (int i = l; i < r; ++i) {
                bool better = MAX ? a[i] > std::get<0>(res) : RIGHT ? a[i] <= std::get<0>(res) : a[i] < std::get<0>(res);
                if (std::get<1>(res) < 0 || better) { res = tuple(a[i], lng(i)); }}
            return res;}
    };
    template<bool MAX> struct CountP {
        using M = std::conditional_t<MAX, MaxCount<lng>, MinCount<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -2, 2); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return tuple(s.cnt ? s.x : 0, s.cnt); }
        static auto expect(const vector<V> &a, int l, int r) { return AddCount<MAX>::expect(a, l, r); }
    };
    template<bool MIN> struct Max2P {
        using M = std::conditional_t<MIN, Min2<lng>, Max2<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -3, 3); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return tuple(s.c1 ? s.x1 : 0, s.c1, s.c2 ? s.x2 : 0, s.c2); }
        static auto expect(const vector<V> &a, int l, int r) {
            map<lng, lng> cnt;
            for (int i = l; i < r; ++i) { ++cnt[a[i]]; }
            vector<pair<lng, lng>> best(cnt.begin(), cnt.end());
            if (!MIN) { reverse(best.begin(), best.end()); }
            best.resize(max<size_t>(best.size(), 2));
            return tuple(best[0].first, best[0].second, best[1].first, best[1].second);}
    };
    template<bool MIN> struct MaxSubarrayP {
        using M = std::conditional_t<MIN, MinSubarray<lng>, MaxSubarray<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -6, 6); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return AssignMaxSubarray<MIN>::key(s); }
        static auto expect(const vector<V> &a, int l, int r) { return kadane<MIN>(a, l, r); }
    };
    template<bool MIN> struct MaxGainP {
        using M = std::conditional_t<MIN, MinGain<lng>, MaxGain<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return s.mx < s.mn ? tuple(lng(0), lng(0), lng(0), false) : tuple(s.mn, s.mx, s.best, true); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0), lng(0), false); }
            lng best = 0;
            for (int i = l; i < r; ++i) {
                for (int j = i; j < r; ++j) { best = MIN ? min(best, a[j] - a[i]) : max(best, a[j] - a[i]); }}
            return tuple(*std::min_element(a.begin() + l, a.begin() + r), *std::max_element(a.begin() + l, a.begin() + r), best, true);}
    };
    struct RunCountP {
        using M = RunCount<int>; using V = int;
        static V value(Rng &rng) { return int(rnd(rng, 0, 2)); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return AssignRunCount::key(s); }
        static auto expect(const vector<V> &a, int l, int r) { return runs(a, l, r); }
    };
    struct LongestRunP {
        using M = LongestRun; using V = int;
        static V value(Rng &rng) { return int(rng() % 4 != 0); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return tuple(s.len, s.ones, s.pre, s.suf, s.best); }
        static auto expect(const vector<V> &a, int l, int r) { return longest(a, l, r, 1); }
    };
    struct BracketP {
        using M = BracketBalance; using V = int;
        static V value(Rng &rng) { return int(rng() % 2); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static auto key(const M::S &s) { return tuple(s.open, s.close); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng open = 0, close = 0;
            for (int i = l; i < r; ++i) {
                if (a[i]) { ++open; }
                else if (open) { --open; }
                else { ++close; }}
            return tuple(open, close);}
    };
    template<typename R> struct MatrixPOf {
        using M = MatrixProduct<R, 3>; using V = Mat;
        static V value(Rng &rng) { V m; for (auto &row : m) { for (lng &x : row) { x = rng() % 2 ? rnd(rng, 0, 3) : rnd(rng, 0, P - 1); }} return m; }
        static M::S leaf(int, const V &v) { typename M::S m; for (int i = 0; i < 3; ++i) { for (int j = 0; j < 3; ++j) { m[i][j] = R(v[i][j]); }} return m; }
        static Mat key(const M::S &s) { Mat m; for (int i = 0; i < 3; ++i) { for (int j = 0; j < 3; ++j) { m[i][j] = s[i][j].val(); }} return m; }
        static Mat expect(const vector<V> &a, int l, int r) {
            Mat c{};
            for (int i = 0; i < 3; ++i) { c[i][i] = 1; }
            for (int k = l; k < r; ++k) {
                Mat d{};
                for (int i = 0; i < 3; ++i) {
                    for (int j = 0; j < 3; ++j) {
                        for (int t = 0; t < 3; ++t) { d[i][j] = (d[i][j] + mulmod(c[i][t], a[k][t][j])) % P; }}}
                c = d;}
            return c;}
    };
    using MatrixP = MatrixPOf<mint>;
    template<bool MIN> struct MaxPlusP {
        using M = std::conditional_t<MIN, MinPlusMatrix<lng, 3>, MaxPlusMatrix<lng, 3>>; using V = Mat;
        static constexpr lng NO = MIN ? LLONG_MAX : LLONG_MIN;
        static V value(Rng &rng) { V m; for (auto &row : m) { for (lng &x : row) { x = rng() % 4 ? rnd(rng, -9, 9) : NO; }} return m; }
        static M::S leaf(int, const V &v) { return v; }
        static Mat key(const M::S &s) { return s; }
        static Mat expect(const vector<V> &a, int l, int r) {
            Mat c;
            for (int i = 0; i < 3; ++i) {
                for (int j = 0; j < 3; ++j) { c[i][j] = i == j ? 0 : NO; }}
            for (int k = l; k < r; ++k) {
                Mat d;
                for (int i = 0; i < 3; ++i) {
                    for (int j = 0; j < 3; ++j) {
                        d[i][j] = NO;
                        for (int t = 0; t < 3; ++t) {
                            if (c[i][t] != NO && a[k][t][j] != NO) { d[i][j] = pick<MIN>(d[i][j], c[i][t] + a[k][t][j]); }}}}
                c = d;}
            return c;}
    };
    struct MajorityP {
        using M = MajorityVote<int>; using V = int;
        static V value(Rng &rng) { return rng() % 3 ? 1 : int(rnd(rng, 0, 3)); }
        static M::S leaf(int, V v) { return M::leaf(v); }
        static int key(const M::S &s) { return s.x; }
        static int expect(const vector<V> &a, int l, int r) {
            for (int i = l; i < r; ++i) {
                if (2 * std::count(a.begin() + l, a.begin() + r, a[i]) > r - l) { return a[i]; }}
            return -1;}
        static bool skip(int want) { return want < 0; }
    };
    inline constexpr auto plusL = [](lng x, lng y) { return x + y; };
    struct LambdaP : Numeric<lng, Sum<lng>, -9, 9> {
        using M = Monoid<lng, std::decay_t<decltype(plusL)>>;
        static M make() { return Monoid{lng(0), plusL}; }
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) { return SumP::expect(a, l, r); }
    };
    auto modPlus(lng mod) { return Monoid{lng(0), [mod](lng x, lng y) { return (x + y) % mod; }}; }
    struct CapturingP {
        using M = decltype(modPlus(0)); using V = lng;
        static M make() { return modPlus(runtimeMod); }
        static V value(Rng &rng) { return rnd(rng, 0, runtimeMod - 1); }
        static M::S leaf(int, V v) { return v; }
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s = (s + a[i]) % runtimeMod; } return s; }
    };
    struct PairP {
        using M = PairMonoid<Sum<lng>, Max<lng>>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static M::S leaf(int, V v) { return {v, -v}; }
        static auto key(const M::S &s) { return s; }
        static auto expect(const vector<V> &a, int l, int r) {
            lng mx = std::numeric_limits<lng>::lowest();
            for (int i = l; i < r; ++i) { mx = max(mx, -a[i]); }
            return pair(SumP::expect(a, l, r), mx);}
    };
    struct ArrayP {
        using M = ArrayMonoid<Min<lng>, 3>; using V = array<lng, 3>;
        static V value(Rng &rng) { return {rnd(rng, -9, 9), rnd(rng, -9, 9), rnd(rng, -9, 9)}; }
        static M::S leaf(int, V v) { return v; }
        static auto key(const M::S &s) { return s; }
        static auto expect(const vector<V> &a, int l, int r) {
            V s; s.fill(std::numeric_limits<lng>::max());
            for (int i = l; i < r; ++i) { for (int j = 0; j < 3; ++j) { s[j] = min(s[j], a[i][j]); }}
            return s;}
    };
    inline constexpr auto concat = [](const string &x, const string &y) { return x + y; };
    using Concat = Monoid<string, std::decay_t<decltype(concat)>>;
    template<bool OPPOSITE> struct StringP {
        using M = std::conditional_t<OPPOSITE, Opposite<Concat>, Reversible<Concat>>; using V = string;
        static M make() { return M{Concat{string(), concat}}; }
        static V value(Rng &rng) { return string(1, char('a' + rng() % 3)); }
        static M::S leaf(int, V v) {
            if constexpr (OPPOSITE) { return v; }
            else { return M::leaf(v); }}
        static auto key(const M::S &s) {
            if constexpr (OPPOSITE) { return pair(s, s); }
            else { return pair(s.x, M::reverse(s).x); }}
        static auto expect(const vector<V> &a, int l, int r) {
            string f, b;
            for (int i = l; i < r; ++i) { f += a[i]; b = a[i] + b; }
            return OPPOSITE ? pair(b, b) : pair(f, b);}
    };

    // The raw values of a[l, r) best first under Less, equal ones by position.
    template<typename Less, typename V>
    vector<V> ranked(const vector<V> &a, int l, int r) {
        vector<V> b(a.begin() + l, a.begin() + r);
        std::stable_sort(b.begin(), b.end(), [](const V &x, const V &y) { return Less()(y, x); });
        return b;}
    template<typename Less> struct ByFirst {
        bool operator()(const auto &x, const auto &y) const { return Less()(x.first, y.first); }
    };
    // T = lng, or (value, tag) under ByFirst, whose tags show the order of equal values.
    template<typename T, int K, typename Less = std::less<T>> struct TopKP {
        using M = TopK<T, K, Less>; using V = T;
        static V value(Rng &rng) {
            if constexpr (std::is_same_v<T, lng>) { return rnd(rng, -3, 3); }
            else { lng x = rnd(rng, -2, 2); return {x, rnd(rng, 0, 99)}; }}
        static M::S leaf(int, const V &v) { return M::leaf(v); }
        static vector<V> key(const M::S &s) { return {s.x.begin(), s.x.begin() + s.cnt}; }
        static vector<V> expect(const vector<V> &a, int l, int r) {
            vector<V> b = ranked<Less>(a, l, r);
            b.resize(min<size_t>(b.size(), K));
            return b;}
    };
    template<int K, typename Less = std::less<lng>> struct TopKDistinctKeysP {
        using M = TopKDistinctKeys<lng, int, K, Less>; using V = pair<lng, int>;
        static V value(Rng &rng) { lng x = rnd(rng, -3, 3); return {x, int(rnd(rng, 0, 4))}; }
        static M::S leaf(int, const V &v) { return M::leaf(v.first, v.second); }
        static vector<V> key(const M::S &s) { return {s.x.begin(), s.x.begin() + s.cnt}; }
        static vector<V> expect(const vector<V> &a, int l, int r) {
            vector<V> res;
            set<int> keys;
            for (const V &v : ranked<ByFirst<Less>>(a, l, r)) {
                if (keys.insert(v.second).second && int(res.size()) < K) { res.push_back(v); }}
            return res;}
    };
    struct AssignP {
        using M = Assign<lng>; using V = pair<bool, lng>;
        static V value(Rng &rng) { bool on = rng() % 3 == 0; return {on, on ? rnd(rng, -9, 9) : 0}; }
        static M::S leaf(int, V v) { return v.first ? M::assign(v.second) : M::e(); }
        static auto key(const M::S &s) { return tuple(s.assign, M::eval(s, 77), M::eval(s, -77)); }
        static auto expect(const vector<V> &a, int l, int r) {
            tuple res(false, lng(77), lng(-77));
            for (int i = l; i < r; ++i) { if (a[i].first) { res = tuple(true, a[i].second, a[i].second); }}
            return res;}
    };
    // A step (true, d) is floor(y / d), a step (false, c) is y + c; HALF bounds x and every value on the way.
    using Step = pair<bool, lng>;
    constexpr lng HALF = 1LL << 61;
    // The value of x after the steps [l, r) one by one, and whether every value stayed in (-HALF, HALF).
    pair<lng, bool> floorDivChain(const vector<Step> &a, int l, int r, lng x) {
        lll y = x;
        bool inside = -HALF < x && x < HALF;
        for (int i = l; i < r; ++i) {
            auto [divide, c] = a[i];
            y = divide ? y / c - (y % c < 0) : y + c;
            inside = inside && -HALF < y && y < HALF;}
        return {lng(y), inside};}
    struct FloorDivP {
        using M = AddFloorDivComposite; using V = Step;
        static V value(Rng &rng) {
            bool divide = rng() % 2, small = rng() % 4;
            if (divide) { return {true, small ? rnd(rng, 1, 5) : rnd(rng, 1, 1LL << rnd(rng, 0, 62))}; }
            return {false, small ? rnd(rng, -9, 9) : rnd(rng, -(1LL << 51), 1LL << 51)};}
        static M::S leaf(int, V v) { return v.first ? M::floorDiv(v.second) : M::add(v.second); }
        static vector<lng> probes() {
            vector<lng> x{-(1LL << 60), -(1LL << 60) / 3, (1LL << 60) / 3, 1LL << 60};
            for (lng i = -12; i <= 12; ++i) { x.push_back(i); }
            return x;}
        static vector<lng> key(const M::S &s) { vector<lng> x = probes(); for (lng &y : x) { y = M::eval(s, y); } return x; }
        static vector<lng> expect(const vector<V> &a, int l, int r) {
            vector<lng> x = probes();
            for (lng &y : x) { y = floorDivChain(a, l, r, y).first; }
            return x;}
    };
    template<int K> struct PermutationP {
        using M = PermutationComposite<K>; using V = array<int, K>;
        static V value(Rng &rng) { V p; iota(p.begin(), p.end(), 0); std::shuffle(p.begin(), p.end(), rng); return p; }
        static M::S leaf(int, const V &v) { return v; }
        static V key(const M::S &s) { V p; for (int i = 0; i < K; ++i) { p[i] = M::eval(s, i); } return p; }
        static V expect(const vector<V> &a, int l, int r) {
            V p;
            for (int i = 0; i < K; ++i) { p[i] = i; for (int k = l; k < r; ++k) { p[i] = a[k][p[i]]; }}
            return p;}
    };
    // All 27 maps of {0, 1, 2} to itself, the map f numbered f(0) + 3 * f(1) + 9 * f(2), the left one applied first.
    struct TableP {
        using M = TableMonoid; using V = int;
        static array<int, 3> key(int s) { return {s % 3, s / 3 % 3, s / 9}; }
        static M make() {
            M m{vector(27, vector<int>(27)), 0 + 3 * 1 + 9 * 2};
            for (int f = 0; f < 27; ++f) {
                for (int g = 0; g < 27; ++g) { m.table[f][g] = key(g)[key(f)[0]] + 3 * key(g)[key(f)[1]] + 9 * key(g)[key(f)[2]]; }}
            return m;}
        static V value(Rng &rng) { return int(rng() % 27); }
        static M::S leaf(int, V v) { return v; }
        static array<int, 3> expect(const vector<V> &a, int l, int r) {
            array<int, 3> x{0, 1, 2};
            for (int &y : x) { for (int i = l; i < r; ++i) { y = key(a[i])[y]; }}
            return x;}
    };
    // A stateful noncommutative semigroup without identity: the first and last value and the sum modulo mod.
    struct Ends {
        struct S { lng first, last, sum; };
        lng mod;
        S op(const S &a, const S &b) const { return {a.first, b.last, (a.sum + b.sum) % mod}; }
    };
    struct OptionalP {
        using M = OptionalMonoid<Ends>; using V = pair<bool, lng>;
        static M make() { return {{runtimeMod}}; }
        static V value(Rng &rng) { bool present = rng() % 3; return {present, rnd(rng, 0, runtimeMod - 1)}; }
        static M::S leaf(int, V v) { return v.first ? M::S({v.second, v.second, v.second}) : M::S(); }
        static auto key(const M::S &s) { return s ? tuple(true, s->first, s->last, s->sum) : tuple(false, lng(0), lng(0), lng(0)); }
        static auto expect(const vector<V> &a, int l, int r) {
            vector<lng> b;
            for (int i = l; i < r; ++i) { if (a[i].first) { b.push_back(a[i].second); }}
            return b.empty() ? tuple(false, lng(0), lng(0), lng(0))
                   : tuple(true, b.front(), b.back(), lng(std::accumulate(b.begin(), b.end(), lll(0)) % runtimeMod));}
    };
    lng larger(lng x, lng y) { return max(x, y); }
    template<typename T, size_t K> array<T, K> larger(array<T, K> x, const array<T, K> &y) {
        for (size_t i = 0; i < K; ++i) { x[i] = larger(x[i], y[i]); }
        return x;}
    // PrefixFold over the monoid of the plain spec B with a maximum N, against the maximum of B's meaning over all prefixes.
    template<typename B, typename N> struct PrefixP {
        using M = PrefixFold<typename B::M, N>; using V = typename B::V;
        static V value(Rng &rng) { return B::value(rng); }
        static M::S leaf(int i, const V &v) { return M().leaf(B::leaf(i, v)); }
        static auto key(const M::S &s) { return tuple(B::key(s.total), B::key(s.best)); }
        static auto expect(const vector<V> &a, int l, int r) {
            auto best = B::expect(a, l, l);
            for (int k = l + 1; k <= r; ++k) { best = larger(best, B::expect(a, l, k)); }
            return tuple(B::expect(a, l, r), best);}
    };

    // Acted specs whose raw values carry more than the number: a weight, or the history a point set restarts.
    template<int K, typename Less = std::less<lng>> struct AddTopKCount {
        using A = RangeAddRangeTopKCount<lng, K, Less>; using V = pair<lng, lng>;
        static V value(Rng &rng) { lng x = rnd(rng, -3, 3); return {x, rng() % 2 ? 1 : rnd(rng, 0, 5)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, -2, 2);
            for (int i = l; i < r; ++i) { a[i].first += x; }
            return A::add(x);}
        static A::S leaf(int, V v) { return v.second == 1 ? A::leaf(v.first) : A::leaf(v.first, v.second); }
        static vector<V> key(const A::S &s) {
            vector<V> res;
            for (int i = 0; i < s.size; ++i) { res.push_back({s.x[i], s.cnt[i]}); }
            return res;}
        static vector<V> expect(const vector<V> &a, int l, int r) {
            map<lng, lng> weight;
            for (int i = l; i < r; ++i) { weight[a[i].first] += a[i].second; }
            vector<V> res(weight.begin(), weight.end());
            if (Less()(0, 1)) { reverse(res.begin(), res.end()); }
            res.resize(min<size_t>(res.size(), K));
            return res;}
        static bool ok(const vector<V> &k, lng t) { return k.empty() || !Less()(t, k[0].first); }
    };
    // V = (value, the largest value it has had, for MIN the smallest).
    template<bool ASSIGN, bool MIN> struct HistoricMax {
        using ForMax = std::conditional_t<ASSIGN, RangeAddAssignRangeMaxHistoricMax<lng>, RangeAddRangeHistoricMax<lng>>;
        using ForMin = std::conditional_t<ASSIGN, RangeAddAssignRangeMinHistoricMin<lng>, RangeAddRangeHistoricMin<lng>>;
        using A = std::conditional_t<MIN, ForMin, ForMax>;
        using V = pair<lng, lng>;
        static V value(Rng &rng) { lng x = rnd(rng, -9, 9); return {x, x}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            bool assign = ASSIGN && rng() % 3 == 0;
            lng x = rnd(rng, -6, 6);
            for (int i = l; i < r; ++i) { a[i].first = assign ? x : a[i].first + x; a[i].second = pick<MIN>(a[i].second, a[i].first); }
            if constexpr (ASSIGN) { if (assign) { return A::assign(x); }}
            return A::add(x);}
        static A::S leaf(int, V v) { return A::leaf(v.first); }
        static auto key(const A::S &s) { return tuple(s.x, s.h); }
        static auto expect(const vector<V> &a, int l, int r) {
            const lng NO = MIN ? LLONG_MAX : LLONG_MIN;
            tuple res(NO, NO);
            for (int i = l; i < r; ++i) { res = tuple(pick<MIN>(std::get<0>(res), a[i].first), pick<MIN>(std::get<1>(res), a[i].second)); }
            return res;}
        static bool ok(const auto &k, lng t) { return MIN ? std::get<0>(k) >= t : std::get<0>(k) <= t; }
    };
    // V = (value, the sum of its values at the ticks that covered it).
    struct HistoricSum {
        using A = RangeAddRangeHistoricSum<lng>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, -5, 5), 0}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            bool tick = rng() % 2;
            lng x = rnd(rng, -3, 3);
            for (int i = l; i < r; ++i) { (tick ? a[i].second : a[i].first) += tick ? a[i].first : x; }
            return tick ? A::tick() : A::add(x);}
        static A::S leaf(int, V v) { return A::leaf(v.first); }
        static auto key(const A::S &s) { return tuple(s.sum, s.h, s.len); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng s = 0, h = 0;
            for (int i = l; i < r; ++i) { s += a[i].first; h += a[i].second; }
            return tuple(s, h, lng(r - l));}
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
    };
    template<int K, typename R = mint> struct AffinePowers : AffineSquaresOf<R> {
        using A = RangeAffineRangePowerSums<R, K>; using V = lng;
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { auto f = AffineSquaresOf<R>::draw(rng, a, l, r); return A::affine(f.a, f.b); }
        static A::S leaf(int, V v) { return A::leaf(R(v)); }
        static auto key(const A::S &s) { array<lng, K> res; for (int i = 0; i < K; ++i) { res[i] = s[i].val(); } return res; }
        static auto expect(const vector<V> &a, int l, int r) {
            array<lng, K> res{};
            for (int i = l; i < r; ++i) {
                lng x = 1;
                for (int j = 0; j < K; ++j) { res[j] = (res[j] + x) % P; x = mulmod(x, a[i]); }}
            return res;}
        static bool ok(const auto &k, lng t) { return k[0] <= t; }
    };
    // Range assign over the monoid of the plain spec B.
    template<typename B> struct AssignProduct {
        using A = RangeAssignRangeProduct<typename B::M>; using V = typename B::V;
        static A make() { return {makeMonoid<typename B::M, B>()}; }
        static V value(Rng &rng) { return B::value(rng); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            if (rng() % 4 == 0) { return A::id(); }
            V v = B::value(rng);
            fill(a.begin() + l, a.begin() + r, v);
            return A::assign(B::leaf(0, v));}
        static A::S leaf(int i, const V &v) { return A::leaf(B::leaf(i, v)); }
        static auto key(const A::S &s) { return tuple(B::key(s.x), s.len); }
        static auto expect(const vector<V> &a, int l, int r) { return tuple(B::expect(a, l, r), lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
    };

    template<typename C>
    void plain(Rng &rng, const string &name) {
        using M = typename C::M;
        using S = typename M::S;
        int steps = mode == "quick" ? 40 : mode == "full" ? 200 : 400;
        for (int n : sizes()) {
            context = name + " n=" + show(n) + " seed=" + show(seed);
            vector<typename C::V> a(n);
            vector<S> leaves;
            for (int i = 0; i < n; ++i) { a[i] = C::value(rng); leaves.push_back(C::leaf(i, a[i])); }
            M m = makeMonoid<M, C>();
            SegmentTree<M> t(leaves, m);
            auto same = [&](int l, int r, const string &what) {
                auto want = C::expect(a, l, r);
                if constexpr (requires { C::skip(want); }) {
                    if (C::skip(want)) { return; }}
                checkEqual(C::key(t.prod(l, r)), want, what + " prod(" + show(l) + "," + show(r) + ")");};
            for (int step = 0; step <= steps; ++step) {
                if (n <= 17) {
                    for (int l = 0; l <= n; ++l) {
                        for (int r = l; r <= n; ++r) { same(l, r, "step=" + show(step)); }}}
                else {
                    int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
                    same(min(l, r), max(l, r), "step=" + show(step)); same(0, n, "step=" + show(step));}
                if (n) {
                    int p = int(rnd(rng, 0, n - 1));
                    S x = C::leaf(p, a[p]);
                    checkEqual(C::key(m.op(m.e(), x)), C::key(x), "left identity");
                    checkEqual(C::key(m.op(x, m.e())), C::key(x), "right identity");
                    if constexpr (requires { m.inv(x); }) {
                        checkEqual(C::key(m.op(x, m.inv(x))), C::key(m.e()), "right inverse");
                        checkEqual(C::key(m.op(m.inv(x), x)), C::key(m.e()), "left inverse");}
                    a[p] = C::value(rng); t.set(p, C::leaf(p, a[p]));}}}
        std::cout << "PASS plain " << name << '\n';}

    // MonoidAction: plain presets and a capturing Monoid as dual-tree actions, checked through eval on per-point start values.
    void monoidActions(Rng &rng) {
        int steps = mode == "quick" ? 100 : mode == "full" ? 800 : 2000;
        for (int n : sizes()) {
            context = "MonoidAction n=" + show(n);
            DualSegmentTree<MonoidAction<AddChminChmax<lng>>> clamp(n);
            DualSegmentTree<MonoidAction<BitwiseComposite<ulng>>> bits(n);
            DualSegmentTree<MonoidAction<AffineComposite<mint>>> affine(n);
            CommutativeDualSegmentTree<MonoidAction<Max<lng>>> chmax(n);
            DualSegmentTree modAdd(n, MonoidAction{modPlus(runtimeMod)});
            DualSegmentTree<MonoidAction<Assign<lng>>> assign(n);
            CommutativeDualSegmentTree<MonoidAction<BitwiseComposite<ulng>>> flips(n);
            vector<lng> x0(n), cl(n), mx(n, std::numeric_limits<lng>::lowest()), md(n, 0), af(n);
            vector<ulng> b0(n), bt(n);
            for (int i = 0; i < n; ++i) { x0[i] = cl[i] = rnd(rng, -9, 9); b0[i] = bt[i] = rng(); af[i] = rnd(rng, 0, P - 1); }
            vector<lng> afStart = af, as = x0;
            vector<ulng> fl = b0;
            for (int step = 0; step < steps; ++step) {
                int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
                if (l > r) { swap(l, r); }
                lng c = rnd(rng, -9, 9);
                int kind = int(rng() % 4);
                using C = AddChminChmax<lng>;
                clamp.apply(l, r, kind == 0 ? C::add(c / 3) : kind == 1 ? C::chmin(c) : kind == 2 ? C::chmax(c) : C::assign(c));
                for (int i = l; i < r; ++i) { cl[i] = kind == 0 ? cl[i] + c / 3 : kind == 1 ? min(cl[i], c) : kind == 2 ? max(cl[i], c) : c; }
                ulng y = rng() % 2 ? rng() : rng() % 16;
                using W = BitwiseComposite<ulng>;
                bits.apply(l, r, kind == 0 ? W::andWith(y) : kind == 1 ? W::orWith(y) : kind == 2 ? W::xorWith(y) : W::assign(y));
                for (int i = l; i < r; ++i) { bt[i] = bitwiseMeaning(kind, bt[i], y); }
                lng fa = rnd(rng, 0, P - 1), fb = rnd(rng, 0, P - 1);
                affine.apply(l, r, {mint(fa), mint(fb)});
                for (int i = l; i < r; ++i) { af[i] = (mulmod(fa, af[i]) + fb) % P; }
                chmax.apply(l, r, c);
                for (int i = l; i < r; ++i) { mx[i] = max(mx[i], c); }
                lng add = rnd(rng, 0, runtimeMod - 1);
                modAdd.apply(l, r, add);
                for (int i = l; i < r; ++i) { md[i] = (md[i] + add) % runtimeMod; }
                assign.apply(l, r, Assign<lng>::assign(c));
                for (int i = l; i < r; ++i) { as[i] = c; }
                flips.apply(l, r, W::xorWith(y));
                for (int i = l; i < r; ++i) { fl[i] ^= y; }
                for (int i = 0; i < n; ++i) {
                    string at = "step=" + show(step) + " i=" + show(i);
                    checkEqual(clamp.get(i, x0[i]), cl[i], at + " clamp get(p, x)");
                    checkEqual(bits.get(i, b0[i]), bt[i], at + " bitwise get(p, x)");
                    checkEqual(lng(affine.get(i, mint(afStart[i])).val()), af[i], at + " affine get(p, x)");
                    checkEqual(assign.get(i, x0[i]), as[i], at + " assign get(p, x)");
                    checkEqual(flips.get(i, b0[i]), fl[i], at + " commutative xor get(p, x)");
                    checkEqual(C::eval(clamp.get(i), x0[i]), cl[i], at + " clamp");
                    checkEqual(W::eval(bits.get(i), b0[i]), bt[i], at + " bitwise");
                    checkEqual(lng(AffineComposite<mint>::eval(affine.get(i), mint(afStart[i])).val()), af[i], at + " affine");
                    checkEqual(chmax.get(i), mx[i], at + " chmax");
                    checkEqual(modAdd.get(i), md[i], at + " capturing add");}}}
        std::cout << "PASS MonoidAction on dual trees\n";}

    // Powers inside assignments and the empty-monoid layout of consumers.
    void contract() {
        context = "contract";
        using C = RangeAssignRangeComposite<mint>;
        LazySegmentTree<C> big(vector<C::S>(1000, C::leaf(1, 0)));
        big.apply(0, 1000, C::assign(mint(3), mint(1)));
        lng a = 1, b = 0;
        for (int i = 0; i < 1000; ++i) { a = 3 * a % P; b = (3 * b + 1) % P; }
        checkEqual(tuple(lng(big.allProd().a.val()), lng(big.allProd().b.val())), tuple(a, b), "composite power 1000");
        LazySegmentTree<RangeAssignFlipRangeProduct<LongestRun>> runs(vector<RangeAssignFlipRangeProduct<LongestRun>::S>(777, RangeAssignFlipRangeProduct<LongestRun>::leaf(false)));
        runs.apply(5, 705, RangeAssignFlipRangeProduct<LongestRun>::assign(true));
        checkEqual(tuple(runs.allProd().x.best, runs.allProd().y.best, runs.allProd().x.ones), tuple(lng(700), lng(72), lng(700)), "assign power 700");
        using A = RangeAddRangeSum<lng>;
        struct Layout { int n, lg, base; vector<A::S> d; vector<A::F> lz; };
        struct SegLayout { int n, base; vector<lng> tree; };
        checkEqual(sizeof(LazySegmentTree<A>), sizeof(Layout), "empty acted monoid adds no size");
        checkEqual(sizeof(SegmentTree<Sum<lng>>), sizeof(SegLayout), "empty monoid adds no size");
        checkEqual(sizeof(DualSegmentTree<MonoidAction<Max<lng>>>), sizeof(DualSegmentTree<A>), "empty MonoidAction adds no size");
        Sum<ulng> su; Sum<uint8_t> s8; Sum<mint> sm; Sum<lng> sl; Xor<bool> xb;
        checkEqual(pair(su.inv(5), su.op(5, su.inv(5))), pair(ulng(0) - 5, ulng(0)), "Sum<ulng> inverse wraps");
        checkEqual(pair(int(s8.inv(3)), int(s8.op(3, s8.inv(3)))), pair(253, 0), "Sum<uint8_t> inverse wraps");
        checkEqual(pair(lng(sm.inv(mint(5)).val()), lng(sm.op(mint(5), sm.inv(mint(5))).val())), pair(lng(P - 5), lng(0)), "Sum<mint> inverse");
        checkEqual(sl.inv(LLONG_MAX), -LLONG_MAX, "Sum<lng> inverse at LLONG_MAX");
        checkEqual(pair(xb.inv(true), xb.op(true, xb.inv(true))), pair(true, false), "Xor<bool> inverse");
        std::cout << "PASS assignment powers, empty-monoid layout and group inverses\n";}

    // The acted-monoid laws on products p and q of leaves with a past, under composed actions, beside the brute meaning.
    template<typename C>
    void laws(Rng &rng, const string &name) {
        using S = typename C::A::S;
        using F = typename C::A::F;
        const auto m = makeMonoid<typename C::A, C>();
        int rounds = mode == "quick" ? 200 : mode == "full" ? 2000 : 10000;
        for (int round = 0; round < rounds; ++round) {
            context = name + " laws round=" + show(round) + " seed=" + show(seed);
            int n = int(rnd(rng, 0, 7)), mid = int(rnd(rng, 0, n));
            vector<typename C::V> a(n);
            for (auto &v : a) { v = C::value(rng); }
            S p = m.e(), q = m.e();
            auto action = [&] {
                F f = m.id();
                for (lng k = rnd(rng, 0, 3); k; --k) { f = m.composition(C::draw(rng, a, 0, n), f); }
                return f;};
            vector<S> leaves;
            for (int i = 0; i < n; ++i) { leaves.push_back(C::leaf(i, a[i])); }
            F past = action();
            for (int i = 0; i < n; ++i) { S &side = i < mid ? p : q; side = m.op(side, m.mapping(past, leaves[i])); }
            auto same = [&](const S &got, const S &want, const string &law) { checkEqual(C::key(got), C::key(want), law); };
            auto meaning = [&](const S &x, const S &y, const string &when) {
                checkEqual(C::key(x), C::expect(a, 0, mid), when + " left part");
                checkEqual(C::key(y), C::expect(a, mid, n), when + " right part");
                checkEqual(C::key(m.op(x, y)), C::expect(a, 0, n), when + " product");};
            meaning(p, q, "past");
            F f = action();
            S fp = m.mapping(f, p), fq = m.mapping(f, q);
            meaning(fp, fq, "f");
            F g = action();
            meaning(m.mapping(g, fp), m.mapping(g, fq), "g after f");
            F gf = m.composition(g, f);
            meaning(m.mapping(gf, p), m.mapping(gf, q), "composition(g, f)");
            F h = action();
            meaning(m.mapping(m.composition(h, gf), p), m.mapping(m.composition(m.composition(h, g), f), q), "h(gf) and (hg)f");
            same(m.op(m.e(), p), p, "left identity"); same(m.op(p, m.e()), p, "right identity");
            same(m.op(m.op(p, q), fp), m.op(p, m.op(q, fp)), "associativity");
            same(m.mapping(m.id(), p), p, "mapping(id, x)");
            same(m.mapping(m.composition(f, m.id()), p), fp, "composition(f, id)");
            same(m.mapping(m.composition(m.id(), f), p), fp, "composition(id, f)");
            same(m.mapping(f, m.op(p, q)), m.op(fp, fq), "mapping distributes over op");
            same(m.mapping(f, m.e()), m.e(), "mapping(f, e)");}
        std::cout << "PASS laws " << name << '\n';}

    template<typename C>
    void acted(Rng &rng, const string &name) { preset<C>(rng, name); laws<C>(rng, name); }

    // The product of v[l, r) under a random bracketing with random identities inside.
    template<typename M, typename S>
    S bracketed(Rng &rng, const M &m, const vector<S> &v, int l, int r) {
        if (r - l < 2) { return l == r ? m.e() : v[l]; }
        int k = int(rnd(rng, l, r));
        return m.op(bracketed(rng, m, v, l, k), bracketed(rng, m, v, k, r));}

    // The first x in (lo, hi] with above(x), or hi + 1; above is monotone and false at lo.
    template<typename G>
    lng firstAbove(lng lo, lng hi, G above) {
        for (++hi; hi - lo > 1;) { lng mid = lo + (hi - lo) / 2; (above(mid) ? hi : lo) = mid; }
        return hi;}

    // Checks a chain beside its jumps and at the ends of its domain; returns 3 when the divisors' product is at most 2^62,
    // else the case of the saturation: 0 when the only jump is at x <= 0, 1 when it is at x > 0, 2 when there is none.
    int floorDivCheck(Rng &rng, const vector<Step> &a) {
        using M = AddFloorDivComposite;
        int n = int(a.size());
        context = "AddFloorDivComposite steps=" + show(a) + " seed=" + show(seed);
        vector<M::S> leaves;
        M::S folded = M::e();
        lll product = 1;
        for (auto [divide, c] : a) {
            leaves.push_back(FloorDivP::leaf(0, {divide, c}));
            folded = M::op(folded, leaves.back());
            if (divide) { product = min(product * c, lll(1) << 63); }}
        M::S other = bracketed(rng, M(), leaves, 0, n);
        auto value = [&](lng x) { return floorDivChain(a, 0, n, x).first; };
        auto outside = [&](lng x) { return !floorDivChain(a, 0, n, x).second; };
        lng hi = firstAbove(0, HALF, outside) - 1, lo = 1 - firstAbove(0, HALF, [&](lng x) { return outside(-x); });
        auto check = [&](lng x) {
            checkEqual(M::eval(folded, x), value(x), "eval(" + show(x) + ")");
            checkEqual(M::eval(other, x), value(x), "bracketed eval(" + show(x) + ")");};
        check(0); check(hi);
        for (lng x : {lo, lng(0), rnd(rng, lo, hi), rnd(rng, max(lo, lng(-99)), min(hi, lng(99)))}) {
            lng jump = firstAbove(x, hi, [&](lng y) { return value(y) > value(x); });
            check(x); check(jump - 1);
            if (jump <= hi) { check(jump); }}
        return product <= lll(1) << 62 ? 3 : value(lo) < value(0) ? 0 : value(hi) > value(0) ? 1 : 2;}
    void floorDivs(Rng &rng) {
#ifdef NDEBUG
        context = "NDEBUG floorDiv";
        for (lng d : vector<lng>{0, -1, LLONG_MIN}) {
            using M = AddFloorDivComposite;
            checkEqual(M::eval(M::op(M::add(1), M::floorDiv(d)), 7), 8, "divisor " + show(d) + " taken as 1");}
        for (lng d : vector<lng>{AddFloorDivComposite::LIM + 1, LLONG_MAX}) { checkEqual(AddFloorDivComposite::floorDiv(d).b, AddFloorDivComposite::LIM, "divisor past LIM"); }
#endif
        const lng B = 1LL << 31, T = HALF - 1;
        checkEqual(floorDivCheck(rng, {{true, 2 * B}, {true, 2 * B}}), 0, "saturation class, jump at 0");
        checkEqual(floorDivCheck(rng, {{false, T - 1}, {true, 2 * HALF}, {true, 2}}), 0, "saturation class, lowest jump");
        checkEqual(floorDivCheck(rng, {{true, B + 1}, {false, B}, {true, B + 1}}), 1, "saturation class, jump above 0");
        checkEqual(floorDivCheck(rng, {{true, T}, {false, 3}, {true, 4}}), 1, "saturation class, highest jump");
        checkEqual(floorDivCheck(rng, {{true, 2 * B}, {false, B}, {true, 2 * B}}), 2, "saturation class, no jump");
        checkEqual(floorDivCheck(rng, {{true, 2 * HALF}, {false, T}, {true, 2 * HALF}, {false, -T}, {true, 2 * HALF}}), 2, "largest divisors");
        array<int, 4> seen{};
        int rounds = mode == "quick" ? 3000 : mode == "full" ? 30000 : 60000;
        for (int round = 0; round < rounds; ++round) {
            vector<Step> a(rnd(rng, 0, 8));
            for (auto &[divide, c] : a) {
                divide = rng() % 2;
                c = divide ? rnd(rng, 1, 1LL << rnd(rng, 0, 62)) : lng(rng() >> rnd(rng, 3, 63)) * (rng() % 2 ? 1 : -1);}
            bool inside = true;
            for (int i = 0; i < int(a.size()); ++i) { inside = inside && floorDivChain(a, i, int(a.size()), 0).second; }
            if (inside) { ++seen[floorDivCheck(rng, a)]; }}
        for (int k = 0; k < 4; ++k) { checkEqual(seen[k] > 0, true, "random chains reach class " + show(k)); }
        std::cout << "PASS AddFloorDivComposite chains, saturated " << show(seen) << '\n';}

    template<typename M> struct Counted : M {
        lng *calls;
        typename M::S op(const typename M::S &a, const typename M::S &b) const { ++*calls; return M::op(a, b); }
    };
    // C's key of x^k, computed with m and with a stateful copy that counts its calls of op.
    template<typename C, typename W>
    void power(const typename C::M &m, const typename C::M::S &x, lng k, const W &want) {
        lng calls = 0;
        checkEqual(C::key(monoidPow(x, k, m)), want, "monoidPow k=" + show(k));
        checkEqual(C::key(monoidPow(x, k, Counted<typename C::M>{m, &calls})), want, "counted monoidPow k=" + show(k));
        checkEqual(calls <= 2 * std::bit_width(k < 0 ? -ulng(k) : ulng(k)), true, "calls=" + show(calls) + " of op, k=" + show(k));}
    // x^k against the brute meaning of k equal values, and x^(-k) against that of k inverse values.
    template<typename C, typename G = std::nullptr_t>
    void powers(Rng &rng, const string &name, G inverse = {}) {
        using V = typename C::V;
        const auto m = makeMonoid<typename C::M, C>();
        int rounds = mode == "quick" ? 4 : mode == "full" ? 30 : 100;
        for (int round = 0; round < rounds; ++round) {
            context = "monoidPow " + name + " round=" + show(round) + " seed=" + show(seed);
            V v = C::value(rng);
            for (int k = 0; k <= 41; ++k) {
                int c = k == 41 ? int(rnd(rng, 42, 700)) : k;
                power<C>(m, C::leaf(0, v), c, C::expect(vector<V>(c, v), 0, c));
                if constexpr (!std::is_null_pointer_v<G>) {
                    power<C>(m, C::leaf(0, v), -c, C::expect(vector<V>(c, inverse(v)), 0, c));}}}}
    struct WrapSumP { using M = Sum<ulng>; static ulng key(ulng s) { return s; } };
    void monoidPowers(Rng &rng) {
        powers<SumP>(rng, "Sum", [](lng x) { return -x; });
        powers<BitsP<2>>(rng, "Xor", [](ulng x) { return x; });
        using Perm = PermutationP<5>;
        powers<Perm>(rng, "PermutationComposite<5>", [](const Perm::V &p) {
            Perm::V q;
            for (int i = 0; i < 5; ++i) { q[i] = int(std::find(p.begin(), p.end(), i) - p.begin()); }
            return q;});
        powers<MulP>(rng, "Mul"); powers<AffineP>(rng, "AffineComposite"); powers<StringP<true>>(rng, "Opposite<concat>");
        powers<TableP>(rng, "TableMonoid"); powers<CapturingP>(rng, "Monoid capturing lambda"); powers<OptionalP>(rng, "OptionalMonoid");
        for (int round = 0; round < (mode == "quick" ? 100 : 2000); ++round) {
            context = "monoidPow large exponents round=" + show(round) + " seed=" + show(seed);
            ulng x = rng();
            Perm::V p = Perm::value(rng);
            lng y = rnd(rng, 1, P - 1), r = rnd(rng, 0, 20);
            for (lng k : array<lng, 5>{LLONG_MIN, LLONG_MIN + 1, LLONG_MAX, lng(rng()), rnd(rng, -99, 99)}) {
                power<WrapSumP>({}, x, k, x * ulng(k));
                power<BitsP<2>>({}, x, k, k % 2 ? x : 0);
                int c = int((k % 60 + 60) % 60); // every order in S5 divides 60
                power<Perm>({}, p, k, Perm::expect(vector<Perm::V>(c, p), 0, c));}
            power<MulP>({}, mint(y), rnd(rng, 0, 1LL << 32) * (P - 1) + r, MulP::expect(vector<lng>(r, y), 0, int(r)));}
        context = "monoidPow";
        checkEqual(monoidPow<Mul<lng>>(3, 4), lng(81), "monoidPow<Mul<lng>>(3, 4)");
        checkEqual(monoidPow<Mul<lng>>(3, 39), lng(4052555153018976267), "3^39 without a square beyond lng");
        checkEqual(monoidPow<Sum<ulng>>(3, LLONG_MIN), ulng(1) << 63, "Sum<ulng> at LLONG_MIN");
        std::cout << "PASS monoidPow\n";}

    // Historic maxima whose sums reach both ends of lng, and which actions MonoidAction maps with.
    template<typename A> concept Maps = requires(const A &m, const typename A::F &f) { m.mapping(f, lng(0)); };
    void limits() {
        context = "limits";
        const lng TOP = LLONG_MAX;
        auto run = [&]<typename A>(A, const vector<typename A::F> &steps, const array<pair<lng, lng>, 3> &want) {
            LazySegmentTree<A> t(vector{A::leaf(-TOP), A::leaf(-1), A::leaf(0)});
            for (const auto &f : steps) { t.apply(0, 3, f); }
            for (int i = 0; i < 3; ++i) { checkEqual(pair(t.get(i).x, t.get(i).h), want[i], "get(" + show(i) + ")"); }};
        using A = RangeAddRangeHistoricMax<lng>;
        using B = RangeAddAssignRangeMaxHistoricMax<lng>;
        run(A(), {A::add(TOP), A::add(-TOP)}, {{{-TOP, 0}, {-1, TOP - 1}, {0, TOP}}});
        run(B(), {B::add(TOP), B::assign(-TOP), B::add(TOP)}, {{{0, 0}, {0, TOP - 1}, {0, TOP}}});
        auto low = [&]<typename L>(L, const vector<typename L::F> &steps, const array<pair<lng, lng>, 3> &want) {
            LazySegmentTree<L> t(vector{L::leaf(TOP - 1), L::leaf(1), L::leaf(0)});
            for (const auto &f : steps) { t.apply(0, 3, f); }
            for (int i = 0; i < 3; ++i) { checkEqual(pair(t.get(i).x, t.get(i).h), want[i], "Min get(" + show(i) + ")"); }};
        using C = RangeAddRangeHistoricMin<lng>;
        using D = RangeAddAssignRangeMinHistoricMin<lng>;
        low(C(), {C::add(-TOP), C::add(TOP)}, {{{TOP - 1, -1}, {1, 1 - TOP}, {0, -TOP}}});
        low(D(), {D::add(-TOP), D::assign(TOP - 1), D::add(-TOP)}, {{{-1, -1}, {-1, 1 - TOP}, {-1, -TOP}}});
        checkEqual(pair(Maps<MonoidAction<Max<lng>>>, Maps<MonoidAction<Assign<lng>>>), pair(false, true), "MonoidAction maps with eval only");
        // The action, not the type of the literal, decides the type of the value.
        DualSegmentTree<MonoidAction<AffineComposite<lng>>> affine(4);
        affine.apply(0, 4, {1, 5000000000});
        checkEqual(affine.get(1, 0), 5000000000, "DualSegmentTree get(p, int)");
        CommutativeDualSegmentTree<MonoidAction<BitwiseComposite<ulng>>> bits(4);
        bits.apply(0, 4, BitwiseComposite<ulng>::xorWith(1ULL << 40));
        checkEqual(bits.get(1, 1), (1ULL << 40) + 1, "CommutativeDualSegmentTree get(p, int)");
        std::cout << "PASS historic limits and MonoidAction::mapping's presence and type\n";}

    // Chains whose values and shifted bounds stay in [-top, top] while the sums of adds leave it. A clamp's bound moves with the
    // later steps as a value does, so the tracked values are x and every bound so far. The sums of the first k adds stay in a
    // window as wide as LLONG_MAX - top, so every sum of consecutive adds fits lng, alone and beside a tracked value.
    template<typename T>
    void clampSums(Rng &rng, const string &name) {
        context = "clampSums " + name;
        using M = AddChminChmax<T>;
        using A = RangeAddChminChmaxRangeMinMax<T>;
        constexpr lll TOP = lll(std::numeric_limits<T>::max()) - 1;
        auto draw = [&](lll lo, lll hi) { return lo + lll(ulll(rng()) % ulll(hi - lo + 1)); };
        lng wide = 0;
        for (int round = 0, rounds = mode == "quick" ? 20000 : 200000; round < rounds; ++round) {
            const lll top = rng() % 4 ? draw(1, TOP) : TOP, first = -draw(0, LLONG_MAX - top), last = first + LLONG_MAX - top;
            lll x = draw(-top, top), sum = 0;
            int m = int(rnd(rng, 1, 12));
            vector<lll> held{x};
            vector<typename M::S> f;
            string text = "x=" + show(x);
            bool past = false;
            for (int k = 0; k < m; ++k) {
                int kind = int(rng() % 5);
                if (kind < 2) {
                    auto [lo, hi] = std::minmax_element(held.begin(), held.end());
                    lll low = max({-top - *lo, -TOP, first - sum}), high = min({top - *hi, TOP, last - sum});
                    lll y = rng() % 2 ? draw(low, high) : rng() % 2 ? low : high;
                    for (lll &v : held) { v += y; }
                    sum += y; past |= x + sum < -top || x + sum > top;
                    f.push_back(M::add(T(y))); text += " add " + show(y);}
                else {
                    lll y = rng() % 2 ? draw(-top, top) : draw(-min(top, lll(9)), min(top, lll(9)));
                    for (lll &v : held) { v = kind == 2 ? min(v, y) : kind == 3 ? max(v, y) : y; }
                    held.push_back(y); text += (kind == 2 ? " chmin " : kind == 3 ? " chmax " : " assign ") + show(y);
                    f.push_back(kind == 2 ? M::chmin(T(y)) : kind == 3 ? M::chmax(T(y)) : M::assign(T(y)));}}
            wide += past;
            LazySegmentTree<A> t(vector{A::leaf(T(x)), A::leaf(T(x))});
            int cut = int(rnd(rng, 0, m));
            typename M::S left = M::e(), right = M::e();
            for (int k = 0; k < m; ++k) { (k < cut ? left : right) = M::op(k < cut ? left : right, f[k]); t.apply(0, 2, f[k]); }
            const lng want = lng(held[0]);
            checkEqual(lng(M::eval(M::op(left, right), T(x))), want, text + " cut=" + show(cut));
            checkEqual(pair(lng(t.get(1).mn), lng(t.get(1).mx)), pair(want, want), text + " lazy tree");}
        checkEqual(wide >= 1000, true, "chains whose sums leave the range of the values");
        std::cout << "PASS AddChminChmax<" << name << "> with sums past the values, " << wide << " chains\n";}

    // Identities on a type with infinities, whose values may be infinite.
    void infinities() {
        context = "infinities";
        const double INF = std::numeric_limits<double>::infinity();
        checkEqual(SegmentTree<Min<double>>(vector{INF, INF, 3.0}).prod(0, 2), INF, "Min of infinities");
        checkEqual(SegmentTree<Max<double>>(vector{-INF, -INF, 3.0}).prod(0, 2), -INF, "Max of infinities");
        for (double x : {-INF, -1.5, 0.0, INF}) {
            checkEqual(pair(Min<double>::op(x, Min<double>::e()), Max<double>::op(x, Max<double>::e())), pair(x, x), "identity beside " + show(x));
            auto s = MinMax<double>::op(MinMax<double>::e(), MinMax<double>::leaf(x));
            checkEqual(pair(s.mn, s.mx), pair(x, x), "MinMax identity beside " + show(x));}
        checkEqual(pair(Min<lng>::e(), Max<lng>::e()), pair(LLONG_MAX, LLONG_MIN), "identities on lng");
        checkEqual(pair(Min<uint8_t>::e(), Max<uint8_t>::e()), pair(uint8_t(255), uint8_t(0)), "identities on uint8_t");
        std::cout << "PASS identities beside infinities\n";}

    // A preset on short against itself on lng: products of leaves with a past under composed actions; view lists a node's fields.
    template<template<typename> typename A>
    void narrow(Rng &rng, const string &name, auto leaf, auto draw, auto view) {
        const A<short> p; const A<lng> q;
        for (int round = 0, rounds = mode == "quick" ? 200 : 4000; round < rounds; ++round) {
            context = name + " on short, round=" + show(round) + " seed=" + show(seed);
            auto s = p.e(); auto t = q.e();
            auto act = [&] {
                if constexpr (requires { q.id(); }) {
                    auto f = p.id(); auto g = q.id();
                    for (int k = 0; k < 3; ++k) {
                        int kind = int(rng() % 2);
                        lng x = rnd(rng, -1, 1), y = rnd(rng, -3, 3);
                        f = p.composition(draw(p, short(), kind, x, y), f); g = q.composition(draw(q, lng(), kind, x, y), g);}
                    s = p.mapping(f, s); t = q.mapping(g, t); checkEqual(view(s), view(t), "mapping");}};
            for (int i = 0, n = int(rnd(rng, 1, 7)); i < n; ++i) {
                lng x = rnd(rng, -9, 9);
                s = p.op(s, leaf(p, short(), i, x)); t = q.op(t, leaf(q, lng(), i, x)); checkEqual(view(s), view(t), "op");
                if (rng() % 3 == 0) { act(); }}
            act();}
        std::cout << "PASS narrow " << name << '\n';}
    template<typename T> using LinearOn = RangeLinearRangeSum<T, 2>;
    template<typename T> using TopKOn = RangeAddRangeTopKCount<T, 2>;
    template<typename T> using MatrixOn = MatrixProduct<T, 2>;
    template<typename T> using MaxPlusOn = MaxPlusMatrix<T, 2>;
    template<typename T> using MinPlusOn = MinPlusMatrix<T, 2>;
    template<typename T> using SquaresOn = RangeAffineRangeSumSquares<T>;
    template<typename T> using PowersOn = RangeAffineRangePowerSums<T, 3>;
    void narrows(Rng &rng) {
        auto plainLeaf = []<typename T>(auto a, T, int, lng x) { return a.leaf(T(x)); };
        auto indexLeaf = []<typename T>(auto a, T, int i, lng x) { return a.leaf(i, T(x)); };
        auto valueLeaf = []<typename T>(auto, T, int, lng x) { return T(x); };
        auto add = []<typename T>(auto a, T, int, lng, lng y) { return a.add(T(y)); };
        auto affine = []<typename T>(auto a, T, int, lng x, lng y) { return a.affine(T(x), T(y)); };
        auto assign = []<typename T>(auto a, T, int kind, lng, lng y) { return kind ? a.assign(T(y)) : a.id(); };
        auto value = [](const auto &s) { return lng(s); };
        auto sumLen = [](const auto &s) { return tuple(lng(s.sum), lng(s.len)); };
        auto history = [](const auto &s) { return tuple(lng(s.x), lng(s.h)); };
        narrow<RangeAddRangeSum>(rng, "RangeAddRangeSum", plainLeaf, add, sumLen);
        narrow<RangeAddRangeMin>(rng, "RangeAddRangeMin", valueLeaf, add, value);
        narrow<RangeAddRangeMax>(rng, "RangeAddRangeMax", valueLeaf, add, value);
        narrow<RangeAddRangeMaxIndex>(rng, "RangeAddRangeMaxIndex", indexLeaf, add, [](const auto &s) { return tuple(lng(s.x), s.i); });
        narrow<RangeAddRangeMaxCount>(rng, "RangeAddRangeMaxCount", plainLeaf, add, [](const auto &s) { return tuple(lng(s.x), s.cnt); });
        narrow<RangeArithmeticAddRangeSum>(rng, "RangeArithmeticAddRangeSum", indexLeaf,
            []<typename T>(auto a, T, int kind, lng x, lng y) { return a.progression(kind, T(y), T(x)); },
            [](const auto &s) { return tuple(lng(s.sum), lng(s.len), lng(s.idx)); });
        narrow<RangeAddRangeHistoricMin>(rng, "RangeAddRangeHistoricMin", plainLeaf, add, history);
        narrow<RangeAddRangeHistoricMax>(rng, "RangeAddRangeHistoricMax", plainLeaf, add, history);
        narrow<RangeAddAssignRangeMaxHistoricMax>(rng, "RangeAddAssignRangeMaxHistoricMax", plainLeaf,
            []<typename T>(auto a, T, int kind, lng, lng y) { return kind ? a.add(T(y)) : a.assign(T(y)); }, history);
        narrow<RangeAddAssignRangeMinHistoricMin>(rng, "RangeAddAssignRangeMinHistoricMin", plainLeaf,
            []<typename T>(auto a, T, int kind, lng, lng y) { return kind ? a.add(T(y)) : a.assign(T(y)); }, history);
        narrow<RangeAddRangeHistoricSum>(rng, "RangeAddRangeHistoricSum", plainLeaf,
            []<typename T>(auto a, T, int kind, lng, lng y) { return kind ? a.add(T(y)) : a.tick(); },
            [](const auto &s) { return tuple(lng(s.sum), lng(s.h), lng(s.len)); });
        narrow<RangeAffineRangeSum>(rng, "RangeAffineRangeSum", plainLeaf, affine, sumLen);
        narrow<SquaresOn>(rng, "RangeAffineRangeSumSquares", plainLeaf, affine, [](const auto &s) { return tuple(lng(s.sum), lng(s.sq), lng(s.len)); });
        narrow<PowersOn>(rng, "RangeAffineRangePowerSums<3>", plainLeaf, affine, [](const auto &s) { return tuple(lng(s[0]), lng(s[1]), lng(s[2])); });
        narrow<RangeAffineRangeSumMinMaxIndex>(rng, "RangeAffineRangeSumMinMaxIndex", indexLeaf, affine,
            [](const auto &s) { return tuple(lng(s.sum), lng(s.mx), lng(s.mn), s.len, s.mxi, s.mni); });
        narrow<RangeAssignRangeSum>(rng, "RangeAssignRangeSum", plainLeaf, assign, sumLen);
        narrow<RangeAssignRangeComposite>(rng, "RangeAssignRangeComposite",
            []<typename T>(auto a, T, int, lng x) { return a.leaf(T(x % 2), T(x)); },
            []<typename T>(auto a, T, int kind, lng x, lng y) { return kind ? a.assign(T(x), T(y)) : a.id(); },
            [](const auto &s) { return tuple(lng(s.a), lng(s.b), s.len); });
        auto subarray = [](const auto &s) { return tuple(lng(s.sum), lng(s.pre), lng(s.suf), lng(s.best), s.len); };
        narrow<RangeAssignRangeMaxSubarray>(rng, "RangeAssignRangeMaxSubarray", plainLeaf, assign, subarray);
        narrow<RangeAssignRangeMinSubarray>(rng, "RangeAssignRangeMinSubarray", plainLeaf, assign, subarray);
        auto pairOf = [](const auto &s) { return tuple(lng(s[0]), lng(s[1])); };
        narrow<LinearOn>(rng, "RangeLinearRangeSum<2>", []<typename T>(auto, T, int, lng x) { return array<T, 2>{T(1), T(x)}; },
            []<typename T>(auto, T, int, lng x, lng y) { return array<array<T, 2>, 2>{array<T, 2>{T(1), T(0)}, array<T, 2>{T(y), T(x)}}; }, pairOf);
        narrow<TopKOn>(rng, "RangeAddRangeTopKCount<2>", plainLeaf, add,
            [](const auto &s) { return tuple(s.size, s.size > 0 ? lng(s.x[0]) : 0, s.size > 1 ? lng(s.x[1]) : 0, s.cnt[0], s.cnt[1]); });
        auto matrixLeaf = []<typename T>(auto a, T, int i, lng x) {
            auto res = a.e();
            res[0][1] = T(x % 2); res[1][0] = T(x > 0); res[1][1] = T(i % 2);
            return res;};
        auto matrixView = [](const auto &s) {
            auto at = [](auto v) { return v == std::numeric_limits<decltype(v)>::lowest() ? -99999 : v == std::numeric_limits<decltype(v)>::max() ? 99999 : lng(v); };
            return tuple(at(s[0][0]), at(s[0][1]), at(s[1][0]), at(s[1][1]));};
        narrow<MatrixOn>(rng, "MatrixProduct<2>", matrixLeaf, nullptr, matrixView);
        narrow<MaxPlusOn>(rng, "MaxPlusMatrix<2>", matrixLeaf, nullptr, matrixView);
        narrow<MinPlusOn>(rng, "MinPlusMatrix<2>", matrixLeaf, nullptr, matrixView);
        context = "unsigned clamp";
        using M = AddChminChmax<uint>;
        using A = RangeAddChminChmaxRangeMinMax<uint>;
        checkEqual(M::eval(M::op(M::add(-3), M::chmax(1)), 5u), 2u, "subtract on uint");
        checkEqual(A::mapping(A::add(-3), A::leaf(5)).mx, 2u, "subtract on uint, range form");}

    void invalid(const string &name) {
        if (name == "power-negative") { (void)monoidPow<Mul<lng>>(3, -1); }
        else if (name == "floor-div-zero") { (void)AddFloorDivComposite::floorDiv(0); }
        else if (name == "floor-div-past-lim") { (void)AddFloorDivComposite::floorDiv(AddFloorDivComposite::LIM + 1); }
        else { throw std::runtime_error("unknown invalid probe " + name); }
        throw std::runtime_error("invalid precondition survived " + name);}

} // namespace

int main(int argc, char **argv) {
    try {
        string probe;
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--seed" && i + 1 < argc) { seed = std::stoull(argv[++i]); }
            else if (arg == "--mode" && i + 1 < argc) { mode = argv[++i]; }
            else if (arg == "--invalid" && i + 1 < argc) { probe = argv[++i]; }
            else { throw std::runtime_error("unknown/incomplete argument " + arg); }}
        if (mode != "quick" && mode != "full" && mode != "stress") { throw std::runtime_error("unknown mode " + mode); }
        std::cout << "monoids seed=" << seed << " mode=" << mode << '\n';
        if (!probe.empty()) { invalid(probe); }
        Rng rng(seed);
        runtimeMod = array<lng, 4>{1000000007, 998244353, 10007, 97}[seed % 4];
        contract();
        preset<AddSum>(rng, "RangeAddRangeSum");
        preset<AddMinMax<false>>(rng, "RangeAddRangeMin");
        preset<AddMinMax<true>>(rng, "RangeAddRangeMax");
        preset<AddIndex<false>>(rng, "RangeAddRangeMinIndex");
        preset<AddIndex<true>>(rng, "RangeAddRangeMaxIndex");
        preset<AddCount<false>>(rng, "RangeAddRangeMinCount");
        preset<AddCount<true>>(rng, "RangeAddRangeMaxCount");
        preset<AffineSum>(rng, "RangeAffineRangeSum");
        preset<AffineSquares>(rng, "RangeAffineRangeSumSquares");
        preset<SumMinMaxIndex>(rng, "RangeAffineRangeSumMinMaxIndex");
        preset<AssignSum>(rng, "RangeAssignRangeSum");
        preset<AssignComposite>(rng, "RangeAssignRangeComposite");
        acted<AssignMaxSubarray<false>>(rng, "RangeAssignRangeMaxSubarray");
        acted<AssignMaxSubarray<true>>(rng, "RangeAssignRangeMinSubarray");
        acted<AssignRunCount>(rng, "RangeAssignRangeRunCount");
        preset<Arithmetic>(rng, "RangeArithmeticAddRangeSum");
        preset<AndOrXor<>>(rng, "RangeAndOrXorRangeAndOrXor");
        preset<AndOrXorSum<6>>(rng, "RangeAndOrXorRangeSum<6 bits>");
        preset<AndOrXorSum<64>>(rng, "RangeAndOrXorRangeSum<64 bits>");
        preset<GcdLcm<false>>(rng, "RangeGcdLcmRangeGcdLcm<gcd>");
        preset<GcdLcm<true>>(rng, "RangeGcdLcmRangeGcdLcm<gcd,lcm>");
        preset<Clamp>(rng, "RangeAddChminChmaxRangeMinMax");
        preset<FlipInversion>(rng, "RangeFlipRangeInversion");
        preset<AssignFlipRun>(rng, "RangeAssignFlipRangeProduct<LongestRun>");
        preset<Linear>(rng, "RangeLinearRangeSum<3>");
        preset<OppositeComposite>(rng, "Opposite<RangeAssignRangeComposite>");
        preset<ReversibleComposite>(rng, "Reversible<RangeAssignRangeComposite>");
        preset<LambdaMin>(rng, "ActedMonoid lambdas (range add range min)");
        preset<StatefulAffine>(rng, "stateful struct (affine mod " + show(runtimeMod) + ")");
        preset<CapturingAffine>(rng, "ActedMonoid capturing lambdas (affine mod " + show(runtimeMod) + ")");
        plain<SumP>(rng, "Sum"); plain<MulP>(rng, "Mul"); plain<ExtremeP<false>>(rng, "Min"); plain<ExtremeP<true>>(rng, "Max");
        plain<MinMaxP>(rng, "MinMax"); plain<BitsP<0>>(rng, "And"); plain<BitsP<1>>(rng, "Or"); plain<BitsP<2>>(rng, "Xor");
        plain<GcdP>(rng, "Gcd"); plain<LcmP>(rng, "Lcm"); plain<AffineP>(rng, "AffineComposite"); plain<ClampP>(rng, "AddChminChmax");
        plain<BitwiseP>(rng, "BitwiseComposite"); plain<IndexP<false, false>>(rng, "MinIndex"); plain<IndexP<true, false>>(rng, "MaxIndex");
        plain<IndexP<false, true>>(rng, "Opposite<MinIndex> (rightmost)"); plain<CountP<false>>(rng, "MinCount"); plain<CountP<true>>(rng, "MaxCount");
        plain<Max2P<false>>(rng, "Max2"); plain<Max2P<true>>(rng, "Min2");
        plain<MaxSubarrayP<false>>(rng, "MaxSubarray"); plain<MaxSubarrayP<true>>(rng, "MinSubarray"); plain<MaxGainP<false>>(rng, "MaxGain"); plain<MaxGainP<true>>(rng, "MinGain"); plain<RunCountP>(rng, "RunCount");
        plain<LongestRunP>(rng, "LongestRun"); plain<BracketP>(rng, "BracketBalance"); plain<MatrixP>(rng, "MatrixProduct<3>");
        plain<MaxPlusP<false>>(rng, "MaxPlusMatrix<3>"); plain<MaxPlusP<true>>(rng, "MinPlusMatrix<3>"); plain<MajorityP>(rng, "MajorityVote"); plain<LambdaP>(rng, "Monoid lambda");
        plain<CapturingP>(rng, "Monoid capturing lambda (mod " + show(runtimeMod) + ")"); plain<PairP>(rng, "PairMonoid<Sum,Max>");
        plain<ArrayP>(rng, "ArrayMonoid<Min,3>"); plain<StringP<true>>(rng, "Opposite<concat>"); plain<StringP<false>>(rng, "Reversible<concat>");
        monoidActions(rng);
        plain<TopKP<lng, 1>>(rng, "TopK<1>"); plain<TopKP<lng, 3>>(rng, "TopK<3>");
        plain<TopKP<lng, 3, std::greater<lng>>>(rng, "TopK<3,greater>");
        plain<TopKP<pair<lng, lng>, 4, ByFirst<std::less<lng>>>>(rng, "TopK<4> (order of equal values)");
        plain<TopKDistinctKeysP<1>>(rng, "TopKDistinctKeys<1>"); plain<TopKDistinctKeysP<3>>(rng, "TopKDistinctKeys<3>");
        plain<TopKDistinctKeysP<3, std::greater<lng>>>(rng, "TopKDistinctKeys<3,greater>");
        plain<AssignP>(rng, "Assign"); plain<FloorDivP>(rng, "AddFloorDivComposite"); plain<PermutationP<5>>(rng, "PermutationComposite<5>");
        plain<TableP>(rng, "TableMonoid (maps of 3 points)"); plain<OptionalP>(rng, "OptionalMonoid (stateful semigroup)");
        plain<PrefixP<SumP, Max<lng>>>(rng, "PrefixFold<Sum,Max>");
        plain<PrefixP<MaxPlusP<false>, ArrayMonoid<ArrayMonoid<Max<lng>, 3>, 3>>>(rng, "PrefixFold<MaxPlusMatrix,Max>");
        floorDivs(rng);
        monoidPowers(rng);
        laws<AddTopKCount<1>>(rng, "RangeAddRangeTopKCount<1>");
        acted<AddTopKCount<3>>(rng, "RangeAddRangeTopKCount<3>");
        acted<AddTopKCount<3, std::greater<lng>>>(rng, "RangeAddRangeTopKCount<3,greater>");
        acted<HistoricMax<false, false>>(rng, "RangeAddRangeHistoricMax"); acted<HistoricMax<false, true>>(rng, "RangeAddRangeHistoricMin");
        acted<HistoricMax<true, false>>(rng, "RangeAddAssignRangeMaxHistoricMax");
        acted<HistoricMax<true, true>>(rng, "RangeAddAssignRangeMinHistoricMin");
        acted<HistoricSum>(rng, "RangeAddRangeHistoricSum");
        laws<AffinePowers<1>>(rng, "RangeAffineRangePowerSums<1>");
        acted<AffinePowers<5>>(rng, "RangeAffineRangePowerSums<5>");
        acted<AssignProduct<AffineP>>(rng, "RangeAssignRangeProduct<AffineComposite>");
        acted<AssignProduct<TableP>>(rng, "RangeAssignRangeProduct<TableMonoid>");
        limits();
        clampSums<int>(rng, "int"); clampSums<lng>(rng, "lng");
        infinities();
        narrows(rng);
        preset<AffineSumOf<mintmini>>(rng, "RangeAffineRangeSum<mintmini>");
        laws<AffineSquaresOf<mintmini>>(rng, "RangeAffineRangeSumSquares<mintmini>");
        laws<AffinePowers<5, mintmini>>(rng, "RangeAffineRangePowerSums<mintmini,5>");
        laws<LinearOf<mintmini>>(rng, "RangeLinearRangeSum<mintmini,3>");
        plain<MulPOf<mintmini>>(rng, "Mul<mintmini>"); plain<AffinePOf<mintmini>>(rng, "AffineComposite<mintmini>");
        plain<MatrixPOf<mintmini>>(rng, "MatrixProduct<mintmini,3>");
        laws<AndOrXor<int>>(rng, "RangeAndOrXorRangeAndOrXor<int>"); laws<AndOrXor<uint8_t>>(rng, "RangeAndOrXorRangeAndOrXor<uint8_t>");
        laws<AndOrXorSum<6, int>>(rng, "RangeAndOrXorRangeSum<int,6 bits>");
        laws<GcdLcm<false, int>>(rng, "RangeGcdLcmRangeGcdLcm<int,gcd>"); laws<GcdLcm<true, short>>(rng, "RangeGcdLcmRangeGcdLcm<short,gcd,lcm>");
        std::cout << "PASS monoids checks=" << checks << '\n'; return 0;} catch (const std::exception &e) {
        std::cerr << "FAIL monoids seed=" << seed << " mode=" << mode << " " << e.what() << '\n'; return 1;}}
