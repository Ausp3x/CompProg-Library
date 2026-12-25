#include "../../02-Data Structures/005-prefix_sum.hpp"
#include "../../02-Data Structures/005-prefix_sum_lite.hpp"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../00-print.hpp"

ulng seed = 20260927;
string mode = "full", context, history;
lng checks = 0;

// An lng that counts its subtractions, to observe how many corners PrefixSumND::sum reads.
struct Counted {
    lng v = 0;
    static inline lng subs = 0;
    Counted(lng x = 0) : v(x) {}
    Counted &operator+=(const Counted &o) { v += o.v; return *this; }
    friend Counted operator-(Counted a, const Counted &b) { ++subs; a.v -= b.v; return a; }
};

string show(lll x) {
    bool negative = x < 0; ulll u = negative ? ulll(-(x + 1)) + 1 : ulll(x);
    string s;
    do { s.push_back(char('0' + u % 10)); u /= 10; } while (u);
    if (negative) { s.push_back('-'); } reverse(s.begin(), s.end()); return s;}
template<typename T> string show(const T &x) { std::ostringstream s; s << x; return s.str(); }
template<typename T, size_t N> string show(const array<T, N> &v) {
    string s = "<";
    for (const auto &x : v) { s += show(x) + ','; } return s + '>';}
template<typename T> string show(const vector<T> &v) {
    string s = "[";
    for (const auto &x : v) { s += show(x) + ','; } return s + ']';}
template<typename T, typename U> void checkEqual(const T &got, const U &want, const string &op) {
    ++checks;
    if (got != want) {
        throw std::runtime_error("case=" + context + " history=" + history + " operation=" + op
                                 + " expected=" + show(want) + " actual=" + show(got));}}
// checkEqual with the operation's name built only on failure, for hot loops.
template<typename T, typename U, typename F> void checkLazy(const T &got, const U &want, F op) {
    if (got != want) { checkEqual(got, want, op()); }
    ++checks;}
template<typename T> T sum(const vector<T> &a, int l, int r) {
    T ans = T(0); for (int i = l; i < r; ++i) { ans += a[i]; } return ans;}
template<typename T> T sum(const vector<vector<T>> &a, int x1, int y1, int x2, int y2) {
    T ans = T(0);
    for (int i = x1; i < x2; ++i) { for (int j = y1; j < y2; ++j) { ans += a[i][j]; }}
    return ans;}
using V3 = vector<vector<vector<lng>>>;
template<typename T> T sum3(const vector<vector<vector<T>>> &a, int x1, int y1, int z1, int x2, int y2, int z2) {
    T ans = T(0);
    for (int x = x1; x < x2; ++x) { for (int y = y1; y < y2; ++y) { for (int z = z1; z < z2; ++z) { ans += a[x][y][z]; }}}
    return ans;}
template<typename T> void add3(vector<vector<vector<T>>> &a, int x1, int y1, int z1, int x2, int y2, int z2, T w) {
    for (int x = x1; x < x2; ++x) { for (int y = y1; y < y2; ++y) { for (int z = z1; z < z2; ++z) { a[x][y][z] += w; }}}}
template<typename T> void addArithmetic(vector<T> &a, int l, int r, T x, T step) {
    for (int i = l; i < r; ++i) { a[i] += x + T(i - l) * step; }}
V3 zeros3(int n, int m, int k) { return V3(n, vector<vector<lng>>(m, vector<lng>(k))); }
// A nested vector cannot carry k without rows or m without planes.
bool expressible(int n, int m, int k) { return (n || (!m && !k)) && (m || !k); }
void check1D(const vector<lng> &a) {
    context = "array=" + show(a); int n = int(a.size()); PrefixSum<lng> p(a); DifferenceArray<lng> d(a);
    checkEqual(p.n, n, "size"); checkEqual(d.n, n, "difference size");
    checkEqual(d.values(), a, "difference inverse"); checkEqual(d.values(), a, "repeat values");
    for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
        checkEqual(p.sum(l, r), sum(a, l, r), "sum(" + show(l) + ',' + show(r) + ')');
        if (!l) { checkEqual(p.prefixSum(r), sum(a, 0, r), "prefix"); }
        for (lng x : {-2, 0, 2}) {
            auto b = a; auto copy = d; copy.add(l, r, x);
            for (int i = l; i < r; ++i) { b[i] += x; }
            checkEqual(copy.values(), b, "range add(" + show(l) + ',' + show(r) + ',' + show(x) + ')');}}}
    auto copy = p; auto moved = std::move(copy);
    checkEqual(moved.sum(0, n), sum(a, 0, n), "prefix copy/move");
    p = PrefixSum<lng>({4, -3}); checkEqual(p.sum(0, 2), lng(1), "prefix reconstruction");
    checkEqual(moved.sum(0, n), sum(a, 0, n), "copy independence");
    auto dm = std::move(d); checkEqual(dm.values(), a, "difference move");
    d = DifferenceArray<lng>({1, -2}); d.clear(); checkEqual(d.values(), vector<lng>({0, 0}), "difference clear/reconstruction");}
void arrays() {
    int limit = mode == "quick" ? 4 : mode == "full" ? 7 : 8;
    for (int n = 0, count = 1; n <= limit; ++n, count *= 3) {
        for (int code = 0; code < count; ++code) {
            vector<lng> a(n); int x = code;
            for (lng &v : a) { v = x % 3 - 1; x /= 3; }
            history.clear(); check1D(a);}}
    int depth = mode == "quick" ? 2 : mode == "full" ? 3 : 4;
    auto dfs = [&] (auto &&self, DifferenceArray<lng> d, vector<lng> a, int left) -> void {
        context = "exhaustive n=3 zero initial"; checkEqual(d.values(), a, "history values");
        if (!left) { return; }
        for (int l = 0; l <= 3; ++l) { for (int r = l; r <= 3; ++r) { for (lng x : {-1, 1}) {
            auto b = a; auto copy = d; copy.add(l, r, x);
            for (int i = l; i < r; ++i) { b[i] += x; }
            string old = history; history += '(' + show(l) + ',' + show(r) + ',' + show(x) + ')';
            self(self, std::move(copy), std::move(b), left - 1); history = old;}}}};
    dfs(dfs, DifferenceArray<lng>(3), vector<lng>(3), depth);
    cout << "PASS 1D ternary arrays n<=" << limit << ", update histories depth=" << depth << '\n';}
void check2D(const vector<vector<lng>> &a, bool updates) {
    context = "matrix=" + show(a); int n = int(a.size()), m = n ? int(a[0].size()) : 0;
    PrefixSum2D<lng> p(a); DifferenceArray2D<lng> d(a);
    checkEqual(p.n, n, "rows"); checkEqual(p.m, m, "columns"); checkEqual(d.values(), a, "2D inverse");
    for (int x1 = 0; x1 <= n; ++x1) { for (int x2 = x1; x2 <= n; ++x2) {
        for (int y1 = 0; y1 <= m; ++y1) { for (int y2 = y1; y2 <= m; ++y2) {
            string rect = '(' + show(x1) + ',' + show(y1) + ',' + show(x2) + ',' + show(y2) + ')';
            checkEqual(p.sum(x1, y1, x2, y2), sum(a, x1, y1, x2, y2), "rectangle sum" + rect);
            if (!x1 && !y1) { checkEqual(p.prefixSum(x2, y2), sum(a, 0, 0, x2, y2), "2D prefix"); }
            if (updates) {
                for (lng value : {-1, 1}) {
                    auto b = a; auto copy = d; copy.add(x1, y1, x2, y2, value);
                    for (int i = x1; i < x2; ++i) { for (int j = y1; j < y2; ++j) { b[i][j] += value; }}
                    checkEqual(copy.values(), b, "rectangle add" + rect + " delta=" + show(value));}}}}}}
    auto copy = p; auto moved = std::move(copy);
    p = PrefixSum2D<lng>(vector<vector<lng>>{{1, 2}, {-4, 5}}); checkEqual(p.sum(0, 0, 2, 2), lng(4), "2D reconstruction");
    checkEqual(moved.sum(0, 0, n, m), sum(a, 0, 0, n, m), "2D copy independence/move");
    auto dm = std::move(d); checkEqual(dm.values(), a, "2D move");
    d = DifferenceArray2D<lng>(vector<vector<lng>>{{3}, {-2}}); d.clear(); checkEqual(d.values(), vector<vector<lng>>({{0}, {0}}), "2D clear/reconstruction");}
void matrices() {
    for (int n = 0; n <= 2; ++n) { for (int m = 0; m <= (mode == "quick" ? 2 : 3); ++m) {
        int count = 1; for (int i = 0; i < n * m; ++i) { count *= 3; }
        for (int code = 0; code < count; ++code) {
            vector<vector<lng>> a(n, vector<lng>(m)); int x = code;
            for (auto &row : a) { for (lng &v : row) { v = x % 3 - 1; x /= 3; }}
            check2D(a, true);}}}
    cout << "PASS exhaustive rectangular matrices, all empty/border/interior sums and updates\n";}
void randomized() {
    std::mt19937_64 rng(seed); int trials = mode == "quick" ? 15 : mode == "full" ? 100 : 400;
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 14), m = int(rng() % 13); vector<vector<lng>> a(n, vector<lng>(m));
        for (auto &row : a) { for (lng &x : row) { x = lng(rng() % 101) - 50; }}
        DifferenceArray2D<lng> d(a); history.clear(); context = "random initial=" + show(a);
        for (int op = 0; op < 120; ++op) {
            int x1 = int(rng() % (n + 1)), x2 = int(rng() % (n + 1));
            int y1 = int(rng() % (m + 1)), y2 = int(rng() % (m + 1));
            if (x1 > x2) { swap(x1, x2); } if (y1 > y2) { swap(y1, y2); }
            // A vector with no rows carries no column width; preserve it explicitly.
            if (!n && d.m != m) { d = DifferenceArray2D<lng>(n, m); }
            lng x = lng(rng() % 101) - 50;
            history += '(' + show(x1) + ',' + show(y1) + ',' + show(x2) + ',' + show(y2) + ',' + show(x) + ')';
            d.add(x1, y1, x2, y2, x);
            for (int i = x1; i < x2; ++i) { for (int j = y1; j < y2; ++j) { a[i][j] += x; }}
            checkEqual(d.values(), a, "random imos"); checkEqual(d.values(), a, "repeated materialization");
            PrefixSum2D<lng> p(a);
            if (!n) { p = PrefixSum2D<lng>(n, m); }
            checkEqual(p.sum(x1, y1, x2, y2), sum(a, x1, y1, x2, y2), "random rectangle");
            if (op % 17 == 0 && n) { d = DifferenceArray2D<lng>(a); }
            if (op % 31 == 0) { auto copy = d; copy.clear(); checkEqual(d.values(), a, "copy independence"); }}}
    cout << "PASS seeded rectangle histories/reconstruction/materialization trials=" << trials << '\n';}
void boundaries() {
    context = "types/empty dimensions/aliasing"; history.clear();
    PrefixSum<lng> p(vector<lng>{LLONG_MIN, 0, LLONG_MAX});
    checkEqual(p.sum(0, 3), lng(-1), "int64 cancellation"); checkEqual(p.sum(1, 3), lng(LLONG_MAX), "int64 max");
    DifferenceArray<lng> d(1); d.add(0, 1, LLONG_MIN); checkEqual(d.values()[0], lng(LLONG_MIN), "no unused negative border");
    DifferenceArray2D<lng> dm(1, 1); dm.add(0, 0, 1, 1, LLONG_MIN);
    checkEqual(dm.values()[0][0], lng(LLONG_MIN), "2D no unused negative border");
    lll big = lll(1) << 100;
    PrefixSum<lll> huge(vector<lll>{big, big, -big}); checkEqual(huge.sum(0, 3), big, "128-bit prefix");
    DifferenceArray2D<lll> hd(2, 2); hd.add(0, 0, 2, 2, big); PrefixSum2D<lll> hp(hd.values());
    checkEqual(hp.sum(0, 0, 2, 2), 4 * big, "128-bit matrix");
    DifferenceArray<uint> ud(vector<uint>{UINT_MAX, 0, 2}); ud.add(0, 2, 1);
    checkEqual(ud.values(), vector<uint>({0, 1, 2}), "modular differences");
    PrefixSum<uint> up(ud.values()); checkEqual(up.sum(0, 3), uint(3), "modular prefix");
    DifferenceArray2D<uint> um(vector<vector<uint>>{{UINT_MAX, 0}, {1, UINT_MAX}});
    um.add(0, 0, 2, 2, 1); PrefixSum2D<uint> ump(um.values());
    checkEqual(ump.sum(0, 0, 2, 2), uint(3), "modular 2D");
    PrefixSum<double> fp(vector<double>{0.5, 1.25, -0.25}); checkEqual(fp.sum(0, 3), 1.5, "exact dyadic prefix");
    for (auto [n, m] : vector<pair<int,int>>{{0, 0}, {0, 7}, {7, 0}}) {
        PrefixSum2D<lng> z(n, m); DifferenceArray2D<lng> zd(n, m);
        zd.add(0, 0, n, m, 7); checkEqual(z.sum(0, 0, n, m), lng(0), "empty 2D query");
        checkEqual(zd.values(), vector<vector<lng>>(n, vector<lng>(m)), "empty 2D output");}
    DifferenceArray<lng> alias(vector<lng>{2, 3, 4}); alias.add(0, 2, alias.d[0]);
    checkEqual(alias.values(), vector<lng>({4, 5, 4}), "delta alias");
    alias = DifferenceArray<lng>(alias.d); checkEqual(alias.values(), vector<lng>({4, 1, -1}), "reconstruction from own storage");
    DifferenceArray2D<lng> ad(vector<vector<lng>>{{2, 3}, {4, 6}});
    ad.add(0, 0, 2, 2, ad.d[0][0]); checkEqual(ad.values(), vector<vector<lng>>({{4, 5}, {6, 8}}), "2D delta alias");
    auto before = ad.d; ad = DifferenceArray2D<lng>(ad.d); checkEqual(ad.values(), before, "2D reconstruction from own storage");
    PrefixSum<lng> ap(vector<lng>{1, 2}); auto old = ap.p; ap = PrefixSum<lng>(ap.p);
    checkEqual(ap.sum(0, 3), sum(old, 0, 3), "prefix reconstruction from own storage");
    PrefixSum<lng> single({7}), pair{7, 8}; DifferenceArray<lng> dsingle({7}), dpair{7, 8};
    checkEqual(single.n, 1, "braced singleton prefix size"); checkEqual(single.sum(0, 1), lng(7), "braced singleton prefix");
    checkEqual(pair.sum(0, 2), lng(15), "braced prefix list");
    checkEqual(dsingle.values(), vector<lng>({7}), "braced singleton difference"); checkEqual(dpair.values(), vector<lng>({7, 8}), "braced difference list");
    static_assert(!std::is_convertible_v<int, PrefixSum<lng>> && !std::is_convertible_v<int, DifferenceArray<lng>>);
    cout << "PASS wide/modular/exact dyadic types, empty dimensions, endpoint and alias regressions\n";}
void arithmeticHistories() {
    int limit = mode == "quick" ? 4 : 6, depth = mode == "quick" ? 2 : 3; lng nodes = 0;
    const vector<pair<lng, lng>> deltas = {{1, -1}, {-2, 1}, {0, 2}};
    auto dfs = [&](auto &&self, const DifferenceArray<lng> &d, const vector<lng> &a, int left) -> void {
        ++nodes; checkEqual(d.values(), a, "arithmetic history values");
        if (!left) { return; }
        int n = d.n; string old = history;
        auto go = [&](const DifferenceArray<lng> &next, const vector<lng> &b, const string &op) {
            history = old + op; self(self, next, b, left - 1); history = old;};
        auto copy = d; copy.clear(); checkEqual(copy.s.empty(), true, "clear resets slopes");
        go(copy, vector<lng>(n), "C");
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
            string range = show(l) + ',' + show(r);
            copy = d; copy.add(l, r, -1); auto b = a;
            for (int i = l; i < r; ++i) { b[i] -= 1; }
            go(copy, b, "A(" + range + ",-1)");
            for (auto [x, step] : deltas) {
                copy = d; copy.addArithmetic(l, r, x, step); b = a; addArithmetic(b, l, r, x, step);
                if (l < r) { checkEqual(copy.s.size(), size_t(n), "slope allocation"); }
                go(copy, b, "S(" + range + ',' + show(x) + ',' + show(step) + ')');}}}};
    for (int n = 0; n <= limit; ++n) {
        vector<lng> a(n);
        for (int i = 0; i < n; ++i) { a[i] = i % 3 - 1; }
        context = "arithmetic exhaustive n=" + show(n) + " initial=" + show(a); history.clear();
        DifferenceArray<lng> d(a); checkEqual(d.s.empty(), true, "no slopes after construction");
        dfs(dfs, d, a, depth);}
    cout << "PASS arithmetic add/addArithmetic/clear/values histories n<=" << limit << " depth=" << depth << " nodes=" << nodes << '\n';}
template<typename T> void randomArithmetic(std::mt19937_64 &rng, int trials, auto value, const string &type) {
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 41); vector<T> a(n);
        for (T &x : a) { x = value(); }
        DifferenceArray<T> d(a); history.clear(); context = "random arithmetic " + type + " initial=" + show(a);
        for (int op = 0; op < 150; ++op) {
            int l = int(rng() % ulng(n + 1)), r = int(rng() % ulng(n + 1)), kind = int(rng() % 8);
            if (l > r) { swap(l, r); }
            T x = value(), step = value();
            if (kind == 0) { d.clear(); fill(a.begin(), a.end(), T(0)); history += 'C'; }
            else if (kind < 3) {
                d.add(l, r, x);
                for (int i = l; i < r; ++i) { a[i] += x; }
                history += "A(" + show(l) + ',' + show(r) + ',' + show(x) + ')';}
            else {
                d.addArithmetic(l, r, x, step); addArithmetic(a, l, r, x, step);
                history += "S(" + show(l) + ',' + show(r) + ',' + show(x) + ',' + show(step) + ')';}
            checkEqual(d.values(), a, "random arithmetic");
            if (op % 37 == 0) { auto copy = d; copy.addArithmetic(0, n, x, step); checkEqual(d.values(), a, "arithmetic copy independence"); }}}}
void arithmeticRandom() {
    std::mt19937_64 rng(seed + 1); int trials = mode == "quick" ? 15 : mode == "full" ? 100 : 400;
    randomArithmetic<lng>(rng, trials, [&] { return lng(rng() % 2000001) - 1000000; }, "int64");
    randomArithmetic<lll>(rng, trials, [&] { return lll(lng(rng())) * 65536; }, "int128");
    randomArithmetic<uint>(rng, trials, [&] { return uint(rng()); }, "uint32");
    cout << "PASS seeded arithmetic histories int64/int128/uint32 n<=40 ops=150 trials=" << trials << '\n';}
void arithmeticBoundaries() {
    context = "arithmetic types/extremes/aliasing"; history.clear();
    DifferenceArray<lng> d(3);
    d.addArithmetic(0, 3, LLONG_MIN, 1); checkEqual(d.values(), vector<lng>({LLONG_MIN, LLONG_MIN + 1, LLONG_MIN + 2}), "int64 min start");
    d.clear(); d.addArithmetic(0, 3, LLONG_MAX, -1); checkEqual(d.values(), vector<lng>({LLONG_MAX, LLONG_MAX - 1, LLONG_MAX - 2}), "int64 max start");
    d.clear(); d.addArithmetic(0, 2, LLONG_MAX - 5, 5); checkEqual(d.values(), vector<lng>({LLONG_MAX - 5, LLONG_MAX, 0}), "int64 max end before border");
    d = DifferenceArray<lng>(2); d.addArithmetic(0, 2, LLONG_MAX, LLONG_MIN); checkEqual(d.values(), vector<lng>({LLONG_MAX, -1}), "int64 min step");
    d = DifferenceArray<lng>(1); d.addArithmetic(0, 1, LLONG_MIN, LLONG_MIN); checkEqual(d.values(), vector<lng>({LLONG_MIN}), "singleton unused step");
    d = DifferenceArray<lng>(vector<lng>{1, 2});
    d.addArithmetic(0, 0, 5, 5); d.addArithmetic(1, 1, 5, 5); d.addArithmetic(2, 2, 5, 5);
    checkEqual(d.values(), vector<lng>({1, 2}), "empty arithmetic ranges");
    DifferenceArray<lng> none; none.addArithmetic(0, 0, 1, 1); checkEqual(none.values(), vector<lng>(), "empty array arithmetic");
    lll big = lll(1) << 100;
    DifferenceArray<lll> hd(3); hd.addArithmetic(0, 3, big, -big); checkEqual(hd.values(), vector<lll>({big, 0, -big}), "128-bit descending");
    DifferenceArray<lll> h4(4); h4.addArithmetic(1, 3, big, big); checkEqual(h4.values(), vector<lll>({0, big, 2 * big, 0}), "128-bit interior");
    DifferenceArray<uint> ud(vector<uint>{UINT_MAX, 0, 2}); ud.addArithmetic(0, 3, 1, UINT_MAX);
    checkEqual(ud.values(), vector<uint>({0, 0, 1}), "modular arithmetic");
    ud.addArithmetic(0, 2, 3, UINT_MAX); checkEqual(ud.values(), vector<uint>({3, 2, 1}), "modular arithmetic border");
    ud.add(1, 3, UINT_MAX); checkEqual(ud.values(), vector<uint>({3, 1, 0}), "modular mixed add");
    DifferenceArray<lng> alias({2, 3, 4}); alias.addArithmetic(0, 3, alias.d[0], alias.d[1]);
    checkEqual(alias.values(), vector<lng>({4, 6, 8}), "arithmetic delta alias");
    alias.addArithmetic(0, 2, alias.s[1], alias.d[0]); checkEqual(alias.values(), vector<lng>({5, 11, 8}), "arithmetic slope alias");
    alias.clear(); checkEqual(alias.s.empty(), true, "clear resets slopes"); checkEqual(alias.values(), vector<lng>({0, 0, 0}), "arithmetic clear");
    alias.addArithmetic(1, 3, 2, 3); checkEqual(alias.s.size(), size_t(3), "slopes after clear");
    checkEqual(alias.values(), vector<lng>({0, 2, 5}), "arithmetic after clear");
    auto copy = alias; copy.addArithmetic(0, 3, 1, 1); checkEqual(alias.values(), vector<lng>({0, 2, 5}), "arithmetic copy independence");
    auto moved = std::move(copy); checkEqual(moved.values(), vector<lng>({1, 4, 8}), "arithmetic move");
    DifferenceArray<lng> braced{1, 2}; braced.addArithmetic(0, 2, 1, 1); checkEqual(braced.values(), vector<lng>({2, 4}), "braced arithmetic");
    cout << "PASS arithmetic int64 extremes, 128-bit, modular, empty ranges, alias/clear/copy regressions\n";}
// Permutations of 4 points composed left to right: a noncommutative group.
struct Perm {
    using S = array<int, 4>;
    static S op(const S &a, const S &b) { S c{}; for (int i = 0; i < 4; ++i) { c[i] = b[a[i]]; } return c; }
    static S e() { return {0, 1, 2, 3}; }
    static S inv(const S &a) { S c{}; for (int i = 0; i < 4; ++i) { c[a[i]] = i; } return c; }
};
// Invertible 2x2 matrices modulo a runtime prime p: a stateful noncommutative group.
struct Matrix2 {
    using S = array<ulng, 4>;
    ulng p = 7;
    S op(const S &a, const S &b) const {
        return {(a[0] * b[0] + a[1] * b[2]) % p, (a[0] * b[1] + a[1] * b[3]) % p, (a[2] * b[0] + a[3] * b[2]) % p, (a[2] * b[1] + a[3] * b[3]) % p};}
    S e() const { return {1, 0, 0, 1}; }
    ulng det(const S &a) const { return (a[0] * a[3] % p + p - a[1] * a[2] % p) % p; }
    S inv(const S &a) const {
        ulng x = det(a), r = 1;
        for (ulng b = p - 2; b; b >>= 1, x = x * x % p) { if (b & 1) { r = r * x % p; }}
        return {a[3] * r % p, (p - a[1]) % p * r % p, (p - a[2]) % p * r % p, a[0] * r % p};}
};
template<typename G> void checkProduct(const vector<typename G::S> &a, const G &g) {
    PrefixProduct<G> p(a, g); int n = int(a.size()); checkEqual(p.n, n, "product size");
    for (const auto &x : a) { checkEqual(g.op(g.inv(x), x), g.e(), "oracle left inverse"); checkEqual(g.op(x, g.inv(x)), g.e(), "oracle right inverse"); }
    for (int l = 0; l <= n; ++l) {
        auto want = g.e();
        for (int r = l; r <= n; ++r) {
            if (r > l) { want = g.op(want, a[r - 1]); }
            checkEqual(p.prod(l, r), want, "prod(" + show(l) + ',' + show(r) + ')');}}}
void products() {
    history.clear(); context = "group oracles";
    vector<Perm::S> perms; Perm::S q = Perm::e();
    do { perms.push_back(q); } while (std::next_permutation(q.begin(), q.end()));
    checkEqual(perms.size(), size_t(24), "permutation count");
    checkEqual(Perm::op(perms[1], perms[2]) != Perm::op(perms[2], perms[1]), true, "permutations noncommutative");
    Matrix2 g7{7}; Matrix2::S u{1, 1, 0, 1}, v{1, 0, 1, 1};
    checkEqual(g7.op(u, v) != g7.op(v, u), true, "matrices noncommutative");
    int length = mode == "quick" ? 2 : mode == "full" ? 3 : 4; lng sequences = 0;
    for (int n = 0, count = 1; n <= length; ++n, count *= 24) {
        for (int code = 0; code < count; ++code) {
            vector<Perm::S> a(n); int x = code;
            for (auto &s : a) { s = perms[x % 24]; x /= 24; }
            context = "permutations=" + show(a); checkProduct(a, Perm{}); ++sequences;}}
    std::mt19937_64 rng(seed + 3); int trials = mode == "quick" ? 20 : mode == "full" ? 150 : 600;
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 41);
        vector<Perm::S> a(n);
        for (auto &s : a) { s = perms[rng() % 24]; }
        context = "random permutations=" + show(a); checkProduct(a, Perm{});
        for (ulng mod : {ulng(7), ulng(1000000007)}) {
            Matrix2 g{mod}; vector<Matrix2::S> b(n);
            for (auto &s : b) { do { s = {rng() % mod, rng() % mod, rng() % mod, rng() % mod}; } while (!g.det(s)); }
            context = "matrices mod " + show(mod) + '=' + show(b); checkProduct(b, g);
            PrefixProduct<Matrix2> stored(b, g); checkEqual(stored.m.p, mod, "stored group state");}
        vector<lng> c(n);
        for (lng &s : c) { s = lng(rng() % 2000000000001) - 1000000000000; }
        context = "Sum<lng>=" + show(c); checkProduct(c, Sum<lng>{});
        vector<ulng> w(n);
        for (ulng &s : w) { s = rng(); }
        context = "Xor<ulng>=" + show(w); checkProduct(w, Xor<ulng>{});
        vector<uint> z(n);
        for (uint &s : z) { s = uint(rng()); }
        context = "Sum<uint>=" + show(z); checkProduct(z, Sum<uint>{});}
    context = "product boundaries";
    vector<Matrix2::S> diag{{2, 0, 0, 1}, {4, 0, 0, 1}};
    checkEqual(PrefixProduct<Matrix2>(diag).prod(0, 2), Matrix2::S{1, 0, 0, 1}, "default group state");
    checkEqual(PrefixProduct<Matrix2>(diag, Matrix2{1000000007}).prod(0, 2), Matrix2::S{8, 0, 0, 1}, "passed group state");
    PrefixProduct<Sum<lng>> empty; checkEqual(empty.n, 0, "empty product size"); checkEqual(empty.prod(0, 0), lng(0), "empty Sum product");
    checkEqual(PrefixProduct<Perm>(vector<Perm::S>{}).prod(0, 0), Perm::e(), "empty permutation product");
    checkEqual(PrefixProduct<Matrix2>({}, Matrix2{11}).prod(0, 0), Matrix2::S{1, 0, 0, 1}, "empty matrix product");
    PrefixProduct<Sum<lng>> extreme(vector<lng>{LLONG_MAX, LLONG_MIN + 1});
    checkEqual(extreme.prod(1, 2), lng(LLONG_MIN + 1), "int64 extreme product"); checkEqual(extreme.prod(0, 2), lng(0), "int64 cancellation product");
    auto copy = extreme; auto moved = std::move(copy); extreme = PrefixProduct<Sum<lng>>(vector<lng>{5});
    checkEqual(moved.prod(0, 1), lng(LLONG_MAX), "product copy/move"); checkEqual(extreme.prod(0, 1), lng(5), "product reconstruction");
    cout << "PASS prefix products: S4 sequences n<=" << length << " (" << sequences << "), random S4/GL2(7)/GL2(1e9+7)/Sum/Xor/uint trials=" << trials << ", empty and state regressions\n";}
template<typename M> void checkExceptSelf(const vector<typename M::S> &a, const M &mon) {
    int n = int(a.size()); auto got = PrefixProductCompanion::productsExceptSelf(a, mon);
    checkEqual(got.size(), a.size(), "productsExceptSelf size");
    for (int i = 0; i < n; ++i) {
        typename M::S want = mon.e();
        for (int j = 0; j < n; ++j) { if (j != i) { want = mon.op(want, a[j]); }}
        checkEqual(typename M::S(got[i]), want, "productsExceptSelf[" + show(i) + ']');}}
void exceptSelf() {
    history.clear();
    vector<Perm::S> perms; Perm::S q = Perm::e();
    do { perms.push_back(q); } while (std::next_permutation(q.begin(), q.end()));
    int length = mode == "quick" ? 2 : mode == "full" ? 3 : 4, limit = mode == "quick" ? 5 : mode == "full" ? 7 : 8;
    for (int n = 0, count = 1; n <= length; ++n, count *= 24) {
        for (int code = 0; code < count; ++code) {
            vector<Perm::S> a(n); int x = code;
            for (auto &s : a) { s = perms[x % 24]; x /= 24; }
            context = "permutations=" + show(a); checkExceptSelf(a, Perm{});}}
    // Zeros have no inverse: every array over {-1, 0, 2}.
    for (int n = 0, count = 1; n <= limit; ++n, count *= 3) {
        for (int code = 0; code < count; ++code) {
            vector<lng> a(n); int x = code;
            for (lng &v : a) { v = array<lng, 3>{-1, 0, 2}[x % 3]; x /= 3; }
            context = "Mul<lng>=" + show(a); checkExceptSelf(a, Mul<lng>{});}}
    // Concatenation through a stateful lambda: the order of the factors, and at most 3 * n operations.
    lng ops = 0;
    auto concat = [&ops](const string &a, const string &b) { ++ops; return a + b; };
    Monoid<string, decltype(concat)> text{"", concat};
    for (int n = 0; n <= 26; ++n) {
        vector<string> a(n);
        for (int i = 0; i < n; ++i) { a[i] = string(1, char('a' + i)); }
        string all = "abcdefghijklmnopqrstuvwxyz"; all.resize(n);
        context = "letters n=" + show(n); ops = 0;
        auto got = PrefixProductCompanion::productsExceptSelf(a, text);
        checkEqual(ops <= 3 * n, true, "productsExceptSelf operation count");
        checkEqual(got.size(), a.size(), "productsExceptSelf letters size");
        for (int i = 0; i < n; ++i) { checkEqual(got[i], all.substr(0, i) + all.substr(i + 1), "productsExceptSelf letters"); }}
    std::mt19937_64 rng(seed + 11); int trials = mode == "quick" ? 20 : mode == "full" ? 150 : 600;
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 41);
        for (ulng mod : {ulng(2), ulng(7), ulng(1000000007)}) {
            vector<Matrix2::S> a(n);  // singular matrices included
            for (auto &s : a) { s = {rng() % mod, rng() % mod, rng() % mod, rng() % mod}; }
            context = "matrices mod " + show(mod) + '=' + show(a); checkExceptSelf(a, Matrix2{mod});}
        vector<lng> c(n);
        for (lng &s : c) { s = lng(rng()); }
        context = "Min<lng>=" + show(c); checkExceptSelf(c, Min<lng>{});
        vector<ulng> w(n);
        for (ulng &s : w) { s = rng(); }
        context = "Mul<ulng>=" + show(w); checkExceptSelf(w, Mul<ulng>{});
        vector<bool> f(n);
        for (int i = 0; i < n; ++i) { f[i] = rng() % 8 > 0; }
        context = "Mul<bool>, trial " + show(trial); checkExceptSelf(f, Mul<bool>{});}
    context = "productsExceptSelf boundaries";
    // The whole product is 2^63, which the signed type cannot hold; it is no factor of any result and must not be formed.
    lng big = lng(1) << 31;
    for (const vector<lng> &a : {vector<lng>{big, big, 2}, vector<lng>{2, big, big}}) {
        vector<lng> want(3, big * 2); want[a[0] == 2 ? 0 : 2] = big * big;
        checkEqual(PrefixProductCompanion::productsExceptSelf<Mul<lng>>(a), want, "whole product past int64 " + show(a));}
    checkEqual(PrefixProductCompanion::productsExceptSelf<Mul<lng>>({LLONG_MIN}), vector<lng>{1}, "singleton");
    checkEqual(PrefixProductCompanion::productsExceptSelf<Mul<lng>>({LLONG_MIN, LLONG_MAX}), vector<lng>{LLONG_MAX, LLONG_MIN}, "pair");
    checkEqual(PrefixProductCompanion::productsExceptSelf<Mul<lng>>({}), vector<lng>{}, "empty");
    vector<lng> own{2, 3, 4}; own = PrefixProductCompanion::productsExceptSelf<Mul<lng>>(own);
    checkEqual(own, vector<lng>{12, 8, 6}, "result assigned to the argument");
    cout << "PASS productsExceptSelf: S4 n<=" << length << ", {-1, 0, 2} n<=" << limit << ", letters n<=26, random trials=" << trials << ", boundaries\n";}
// Residues mod 998244353 with division, a field for addBinomial.
struct Field {
    static constexpr ulng P = 998244353;
    ulng v = 0;
    Field(lng x = 0) : v(ulng((x % lng(P) + lng(P)) % lng(P))) {}
    Field &operator+=(const Field &o) { v = (v + o.v) % P; return *this; }
    Field &operator-=(const Field &o) { v = (v + P - o.v) % P; return *this; }
    friend Field operator+(Field a, const Field &b) { return a += b; }
    friend Field operator-(Field a, const Field &b) { return a -= b; }
    friend Field operator*(const Field &a, const Field &b) { return Field(lng(a.v * b.v % P)); }
    friend Field operator/(const Field &a, const Field &b) {
        Field r = a, x = b;
        for (ulng e = P - 2; e; e >>= 1, x = x * x) { if (e & 1) { r = r * x; }}
        return r;}
    friend bool operator==(const Field &a, const Field &b) = default;
    friend ostream &operator<<(ostream &os, const Field &a) { return os << a.v; }
};
void pushes() {
    history.clear(); std::mt19937_64 rng(seed + 12); int trials = mode == "quick" ? 10 : mode == "full" ? 60 : 200;
    for (int trial = 0; trial < trials; ++trial) {
        int n0 = int(rng() % 4), total = n0 + int(rng() % 20);
        vector<lng> a(n0); vector<Perm::S> b(n0, Perm::S{1, 2, 3, 0}); vector<string> c(n0, "x");
        for (lng &x : a) { x = lng(rng() % 21) - 10; }
        PrefixSum<lng> p(a); PrefixProduct<Perm> g(b);
        auto concat = [](const string &x, const string &y) { return x + y; };
        Monoid<string, decltype(concat)> text{"", concat};
        PrefixProduct<decltype(text)> t(c, text);  // no inv: push and prefixProd alone
        for (int n = n0;; ++n) {
            context = "push trial " + show(trial) + " n=" + show(n);
            checkEqual(p.n, n, "pushed size"); checkEqual(g.n, n, "pushed product size");
            string all; Perm::S pre = Perm::e();
            for (int r = 0; r <= n; ++r) {
                if (r) { all += c[r - 1]; pre = Perm::op(pre, b[r - 1]); }
                checkEqual(t.prefixProd(r), all, "monoid prefixProd"); checkEqual(g.prefixProd(r), pre, "group prefixProd");
                Perm::S want = Perm::e();
                for (int l = r; l >= 0; --l) {
                    if (l < r) { want = Perm::op(b[l], want); }
                    checkEqual(p.sum(l, r), sum(a, l, r), "sum after push"); checkEqual(g.prod(l, r), want, "prod after push");}}
            if (n == total) { break; }
            // The next value may depend on earlier sums, as in a DP; the argument may alias the structure's own storage.
            lng x = n ? p.sum(n / 2, n) % 1000 + 1 : 1; a.push_back(x); p.push(x);
            Perm::S q = Perm::e(); std::shuffle(q.begin(), q.end(), rng); b.push_back(q); g.push(q);
            c.push_back(string(1, char('a' + rng() % 26))); t.push(c.back());}}
    PrefixSum<lng> own; own.push(3); for (int i = 0; i < 20; ++i) { own.push(own.p[own.n]); }
    checkEqual(own.prefixSum(21), lng(3) << 20, "push of its own last prefix");
    cout << "PASS push, prefixProd: trials=" << trials << "\n";}
void exceptRange() {
    history.clear(); std::mt19937_64 rng(seed + 13); int limit = mode == "quick" ? 6 : mode == "full" ? 12 : 20;
    auto check = [&](const auto &a, const auto &mon) {
        using M = std::remove_cvref_t<decltype(mon)>; PrefixSuffixProduct<M> p(a, mon); int n = int(a.size());
        checkEqual(p.n, n, "PrefixSuffixProduct size");
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
            typename M::S want = mon.e();
            for (int i = 0; i < n; ++i) { if (i < l || i >= r) { want = mon.op(want, a[i]); }}
            checkEqual(p.prodExcept(l, r), want, "prodExcept(" + show(l) + ',' + show(r) + ')');}}};
    auto concat = [](const string &x, const string &y) { return x + y; };
    Monoid<string, decltype(concat)> text{"", concat};
    for (int n = 0; n <= limit; ++n) {
        vector<string> a(n); vector<lng> g(n); vector<Matrix2::S> b(n);
        for (int i = 0; i < n; ++i) {
            a[i] = string(1, char('a' + i)); g[i] = lng(rng() % 60) * 12;
            b[i] = {rng() % 7, rng() % 7, rng() % 7, rng() % 7};}
        context = "prodExcept n=" + show(n); check(a, text); check(g, Gcd<lng>{}); check(b, Matrix2{7});}
    checkEqual(PrefixSuffixProduct<Min<lng>>().prodExcept(0, 0), Min<lng>::e(), "default PrefixSuffixProduct");
    cout << "PASS prodExcept: concatenation, Gcd, 2x2 matrices, every range of n<=" << limit << "\n";}
void online() {
    std::mt19937_64 rng(seed + 14); int trials = mode == "quick" ? 60 : mode == "full" ? 600 : 3000;
    for (int trial = 0; trial < trials; ++trial) {
        int n = 1 + int(rng() % 12), read = 0; vector<lng> a(n);
        for (lng &x : a) { x = lng(rng() % 21) - 10; }
        bool plain = rng() % 2; if (plain) { fill(a.begin(), a.end(), 0); }
        auto d = plain ? OnlineDifferenceArray<lng>(n) : OnlineDifferenceArray<lng>(a);
        context = "online start=" + show(a); history.clear();
        for (int step = 0; step < 30; ++step) {
            int op = int(rng() % 9), l = read + int(rng() % (n - read + 1)), r = l + int(rng() % (n - l + 1));
            lng x = lng(rng() % 21) - 10, y = lng(rng() % 21) - 10;
            if (op < 3) { d.add(l, r, x); addArithmetic(a, l, r, x, lng(0)); history += "add(" + show(l) + ',' + show(r) + ',' + show(x) + ") "; }
            else if (op < 5) {
                d.addArithmetic(l, r, x, y); addArithmetic(a, l, r, x, y);
                history += "arith(" + show(l) + ',' + show(r) + ',' + show(x) + ',' + show(y) + ") ";}
            else if (op < 8) {
                int i = min(n - 1, int(rng() % (read + 2))); history += "get(" + show(i) + ") ";
                checkEqual(d.get(i), a[i], "online get"); read = max(read, i + 1);}
            else if (rng() % 8 == 0) { d.clear(); fill(a.begin(), a.end(), 0); read = 0; history += "clear "; }
            checkEqual(d.values(), a, "online values");}
        for (int i = 0; i < n; ++i) { checkEqual(d.get(i), a[i], "online last read"); }}
    history.clear(); context = "online DP";
    // ways[i] = the count of compositions of i into parts 1..3, each value pushed forward once it is final.
    OnlineDifferenceArray<lng> ways(20); ways.add(0, 1, 1); vector<lng> want(20, 0); want[0] = 1;
    for (int i = 0; i < 20; ++i) {
        for (int k = 1; k <= 3 && k <= i; ++k) { want[i] += want[i - k]; }
        lng v = ways.get(i); checkEqual(v, want[i], "online composition count"); ways.add(i + 1, min(i + 4, 20) < i + 1 ? i + 1 : min(i + 4, 20), v);}
    context = "online braced list"; OnlineDifferenceArray<lng> braced{4, 6}; checkEqual(braced.get(1), lng(6), "online braced values");
#ifdef NDEBUG
    checkEqual(braced.get(2000000000), lng(6), "NDEBUG get past the end"); checkEqual(braced.a.size(), size_t(2), "NDEBUG get past the end stores n values");
#endif
    cout << "PASS OnlineDifferenceArray: histories=" << trials << " of 30 operations, a forward DP\n";}
// binomial(n, k) by Pascal's rule, the oracle of addBinomial.
const vector<vector<Field>> &pascal() {
    static const vector<vector<Field>> c = [] {
        vector<vector<Field>> t(260, vector<Field>(260));
        for (int i = 0; i < 260; ++i) { t[i][0] = 1; for (int j = 1; j <= i; ++j) { t[i][j] = t[i - 1][j - 1] + t[i - 1][j]; }}
        return t;}();
    return c;}
void polynomials() {
    history.clear(); std::mt19937_64 rng(seed + 15); int limit = mode == "quick" ? 5 : 8, trials = mode == "quick" ? 20 : mode == "full" ? 150 : 600;
    auto eval = [](const auto &c, auto x) { auto y = c[0] * 0; for (int i = int(c.size()); i-- > 0;) { y = y * x + c[i]; } return y; };
    // One update on every range, every degree up to 4 in every K up to 4, integers: no division.
    for (int n = 0; n <= limit; ++n) { for (int K = 0; K <= 4; ++K) { for (int k = 0; k <= K; ++k) {
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
            vector<lng> c(k + 1), a(n);
            for (lng &x : c) { x = lng(rng() % 7) - 3; }
            for (lng &x : a) { x = lng(rng() % 7) - 3; }
            context = "polynomial n=" + show(n) + " K=" + show(K) + " c=" + show(c) + " l=" + show(l) + " r=" + show(r);
            PolynomialDifferenceArray<lng> d(a, K); checkEqual(d.values(), a, "polynomial start");
            d.addPolynomial(l, r, k, [&](lng x) { return eval(c, x); });
            for (int i = l; i < r; ++i) { a[i] += eval(c, lng(i - l)); }
            checkEqual(d.values(), a, "addPolynomial");
            PolynomialDifferenceArray<Field> b(n, K); vector<Field> want(n);
            b.addBinomial(l, r, k);
            for (int i = l; i < r; ++i) { want[i] = pascal()[k + i - l][k]; }
            checkEqual(b.values(), want, "addBinomial");}}}}}
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 120), K = int(rng() % 101); vector<Field> a(n);
        for (Field &x : a) { x = lng(rng() % Field::P); }
        PolynomialDifferenceArray<Field> d(a, K); context = "polynomial history n=" + show(n) + " K=" + show(K); history.clear();
        for (int step = 0; step < 12; ++step) {
            int l = int(rng() % (n + 1)), r = l + int(rng() % (n - l + 1)), k = int(rng() % (min(K, step % 2 ? 100 : 6) + 1));
            history += (step % 2 ? "binomial(" : "polynomial(") + show(l) + ',' + show(r) + ',' + show(k) + ") ";
            if (step == 7 && trial % 8 == 0) { d.clear(); fill(a.begin(), a.end(), Field()); }
            if (step % 2) { d.addBinomial(l, r, k); for (int i = l; i < r; ++i) { a[i] += pascal()[k + i - l][k]; }}
            else {
                vector<Field> c(k + 1);
                for (Field &x : c) { x = lng(rng() % Field::P); }
                d.addPolynomial(l, r, k, [&](lng x) { return eval(c, Field(x)); });
                for (int i = l; i < r; ++i) { a[i] += eval(c, Field(i - l)); }}
            checkEqual(d.values(), a, "polynomial history values");}}
    history.clear();
    context = "polynomial braced lists";
    checkEqual(PolynomialDifferenceArray<lng>({7}).values(), vector<lng>{7}, "one braced value"); PolynomialDifferenceArray<lng> braced{3, 5};
    checkEqual(braced.values(), vector<lng>{3, 5}, "braced values"); PolynomialDifferenceArray<lng> sized({1, 1, 1}, 2);
    sized.addPolynomial(0, 3, 2, [](lng x) { return x * x; }); checkEqual(sized.values(), vector<lng>{1, 2, 5}, "braced values with a degree");
    PolynomialDifferenceArray<lng> linear(4, 1); linear.addBinomial(0, 3, 1); checkEqual(linear.values(), vector<lng>{1, 2, 3, 0}, "integer addBinomial at k = 1");
#ifdef NDEBUG
    context = "NDEBUG degree past K"; PolynomialDifferenceArray<Field> past({1, 2}, 1);
    past.addPolynomial(0, 2, 2000000000, [](lng x) { return Field(x); }); past.addBinomial(0, 1, 2000000000);
    checkEqual(past.values(), vector<Field>{1, 2}, "NDEBUG update of a degree past K");
#endif
    cout << "PASS PolynomialDifferenceArray: every range of n<=" << limit << " at k <= K <= 4, histories=" << trials << " with K<=100\n";}
void triangles() {
    history.clear(); int limit = mode == "quick" ? 4 : 6, trials = mode == "quick" ? 20 : mode == "full" ? 150 : 600; std::mt19937_64 rng(seed + 16);
    using G = vector<vector<lng>>;
    auto paint = [](G &a, int x, int y, int r, lng w) {
        for (int i = 0; i < int(a.size()); ++i) { for (int j = 0; j < int(a[0].size()); ++j) {
            if (x <= i && i <= x + r && y <= j && j - y <= i - x) { a[i][j] += w; }}}};
    for (int n = 0; n <= limit; ++n) { for (int m = 0; m <= limit; ++m) {
        context = "triangle grid " + show(n) + 'x' + show(m); TriangleDifferenceArray<lng> all(n, m); G sum(n, vector<lng>(m));
        checkEqual(all.values(), sum, "triangle start"); lng w = 1;
        for (int x = 0; x < n; ++x) { for (int y = 0; y < m; ++y) { for (int r = 0; r < min(n - x, m - y); ++r) {
            TriangleDifferenceArray<lng> d(n, m); G a(n, vector<lng>(m)); w = w * 3 % 1000003;
            d.add(x, y, r, w); paint(a, x, y, r, w); checkEqual(d.values(), a, "one triangle");
            all.add(x, y, r, -w); paint(sum, x, y, r, -w); checkEqual(all.values(), sum, "all triangles");}}}
        all.clear(); checkEqual(all.values(), G(n, vector<lng>(m)), "triangle clear");}}
    for (int trial = 0; trial < trials; ++trial) {
        int n = 1 + int(rng() % 25), m = 1 + int(rng() % 25); TriangleDifferenceArray<uint> d(n, m); G a(n, vector<lng>(m));
        for (int step = 0; step < 20; ++step) {
            int x = int(rng() % n), y = int(rng() % m), r = int(rng() % min(n - x, m - y)); lng w = lng(rng() % 1000);
            d.add(x, y, r, uint(w)); paint(a, x, y, r, w);}
        context = "random triangles " + show(trial); auto got = d.values();
        for (int i = 0; i < n; ++i) { for (int j = 0; j < m; ++j) { checkEqual(lng(got[i][j]), a[i][j], "random triangle cell"); }}}
    cout << "PASS TriangleDifferenceArray: every triangle of grids <= " << limit << "x" << limit << ", random grids=" << trials << "\n";}
void periodics() {
    history.clear(); std::mt19937_64 rng(seed + 17); int limit = mode == "quick" ? 3 : 4, trials = mode == "quick" ? 200 : mode == "full" ? 2000 : 10000;
    for (int n = 1; n <= limit; ++n) {
        vector<lng> a(n);
        for (int i = 0; i < n; ++i) { a[i] = lng(1) << (5 * i); }  // at most 3 periods: digits do not carry
        PeriodicPrefixSum<lng> p(a); context = "periodic " + show(a);
        for (int l = 0; l <= 3 * n; ++l) { lng want = 0; for (int r = l; r <= 3 * n; ++r) {
            if (r > l) { want += a[(r - 1) % n]; }
            checkEqual(p.sum(l, r), want, "periodic sum(" + show(l) + ',' + show(r) + ')');}}
        for (int m = 1; m <= limit; ++m) {
            vector<vector<lng>> g(n, vector<lng>(m));
            for (auto &row : g) { for (lng &x : row) { x = lng(rng() % 2001) - 1000; }}
            PeriodicPrefixSum2D<lng> q(g); context = "periodic grid " + show(g);
            for (int x1 = 0; x1 <= 2 * n + 1; ++x1) { for (int x2 = x1; x2 <= 2 * n + 1; ++x2) {
                for (int y1 = 0; y1 <= 2 * m + 1; ++y1) { for (int y2 = y1; y2 <= 2 * m + 1; ++y2) {
                    lng want = 0;
                    for (int i = x1; i < x2; ++i) { for (int j = y1; j < y2; ++j) { want += g[i % n][j % m]; }}
                    checkEqual(q.sum(x1, y1, x2, y2), want, "periodic rectangle");}}}}}}
    // Far ranges: count each residue class in closed form.
    auto hits = [](lng l, lng r, int n, int k) { return (r + n - 1 - k) / n - (l + n - 1 - k) / n; };
    for (int trial = 0; trial < trials; ++trial) {
        int n = 1 + int(rng() % 9), m = 1 + int(rng() % 9); vector<vector<lng>> g(n, vector<lng>(m));
        for (auto &row : g) { for (lng &x : row) { x = lng(rng() % 2); }}
        auto range = [&](lng top) { lng a = lng(rng() % ulng(top + 1)), b = lng(rng() % ulng(top + 1)); return pair<lng, lng>{min(a, b), max(a, b)}; };
        auto [x1, x2] = range(1000000000); auto [y1, y2] = range(1000000000); auto [l, r] = range(1000000000000000000);
        lng want = 0, line = 0;
        for (int i = 0; i < n; ++i) { for (int j = 0; j < m; ++j) { want += g[i][j] * hits(x1, x2, n, i) * hits(y1, y2, m, j); }}
        for (int j = 0; j < m; ++j) { line += g[0][j] * hits(l, r, m, j); }
        context = "far periodic " + show(g) + " x=" + show(x1) + ',' + show(x2) + " y=" + show(y1) + ',' + show(y2) + " l=" + show(l) + " r=" + show(r);
        checkEqual(PeriodicPrefixSum2D<lng>(g).sum(x1, y1, x2, y2), want, "far periodic rectangle");
        checkEqual(PeriodicPrefixSum<lng>(g[0]).sum(l, r), line, "far periodic sum");}
    cout << "PASS periodic sums: 1D and 2D periods <= " << limit << ", far ranges=" << trials << " to 1e9 squared and 1e18\n";}
void subarraySums() {
    history.clear(); std::mt19937_64 rng(seed + 18); int trials = mode == "quick" ? 30 : mode == "full" ? 200 : 800;
    auto check = [&]<typename T>(const vector<T> &a) {
        int n = int(a.size()); SubarraySums<T> s(a); checkEqual(s.n, n, "SubarraySums size");
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
            T want = T(0);
            for (int i = l; i < r; ++i) { T run = T(0); for (int j = i; j < r; ++j) { run += a[j]; want += run; }}
            checkEqual(s.sum(l, r), want, "subarray sums(" + show(l) + ',' + show(r) + ')');}}};
    for (int trial = 0; trial < trials; ++trial) {
        int n = trial < 6 ? trial : int(rng() % 25); vector<lng> a(n); vector<uint> b(n); vector<Field> c(n);
        for (int i = 0; i < n; ++i) { a[i] = lng(rng() % 2001) - 1000; b[i] = uint(rng()); c[i] = lng(rng() % Field::P); }
        context = "subarray sums of " + show(a); check(a); context = "subarray sums mod 2^32 of " + show(b); check(b);
        context = "subarray sums mod p of " + show(c); check(c);}
    // ABC423 E at its bounds: every a[i] = 100, n = 3e5; the answer is 100 * sum of k * (n + 1 - k) = 100 * n (n + 1) (n + 2) / 6.
    lng n = 300000; context = "subarray sums at the largest input";
    checkEqual(SubarraySums<lng>(vector<lng>(size_t(n), 100)).sum(0, int(n)), lng(lll(100) * n * (n + 1) * (n + 2) / 6), "largest subarray sums");
    cout << "PASS SubarraySums: every range of random arrays=" << trials << " in lng, uint and a field, n=300000\n";}
void check3D(const V3 &a, int n, int m, int k, bool updates) {
    context = "box shape=" + show(n) + 'x' + show(m) + 'x' + show(k) + " values=" + show(a);
    bool vec = expressible(n, m, k);
    PrefixSum3D<lng> p = vec ? PrefixSum3D<lng>(a) : PrefixSum3D<lng>(n, m, k);
    DifferenceArray3D<lng> d = vec ? DifferenceArray3D<lng>(a) : DifferenceArray3D<lng>(n, m, k);
    checkEqual(array<int, 3>{p.n, p.m, p.k}, array<int, 3>{n, m, k}, "3D prefix shape");
    checkEqual(array<int, 3>{d.n, d.m, d.k}, array<int, 3>{n, m, k}, "3D difference shape");
    checkEqual(d.values(), a, "3D inverse"); checkEqual(d.values(), a, "3D repeat values");
    for (int x1 = 0; x1 <= n; ++x1) { for (int x2 = x1; x2 <= n; ++x2) {
        for (int y1 = 0; y1 <= m; ++y1) { for (int y2 = y1; y2 <= m; ++y2) {
            for (int z1 = 0; z1 <= k; ++z1) { for (int z2 = z1; z2 <= k; ++z2) {
                string box = '(' + show(x1) + ',' + show(y1) + ',' + show(z1) + ',' + show(x2) + ',' + show(y2) + ',' + show(z2) + ')';
                checkEqual(p.sum(x1, y1, z1, x2, y2, z2), sum3(a, x1, y1, z1, x2, y2, z2), "box sum" + box);
                if (!x1 && !y1 && !z1) { checkEqual(p.prefixSum(x2, y2, z2), sum3(a, 0, 0, 0, x2, y2, z2), "3D prefix"); }
                if (updates) {
                    for (lng w : {-1, 1}) {
                        auto b = a; auto copy = d; copy.add(x1, y1, z1, x2, y2, z2, w); add3(b, x1, y1, z1, x2, y2, z2, w);
                        checkEqual(copy.values(), b, "box add" + box + " delta=" + show(w));}}}}}}}}}
void boxes() {
    int dim = mode == "quick" ? 2 : 3, cells = mode == "quick" ? 4 : mode == "full" ? 6 : 8, fills = mode == "quick" ? 2 : mode == "full" ? 10 : 40;
    std::mt19937_64 rng(seed + 5); lng arrays = 0;
    for (int n = 0; n <= dim; ++n) { for (int m = 0; m <= dim; ++m) { for (int k = 0; k <= dim; ++k) {
        int c = n * m * k, count = 1; bool all = c <= cells;
        if (all) { for (int i = 0; i < c; ++i) { count *= 3; }}
        else { count = fills; }
        for (int code = 0; code < count; ++code) {
            V3 a = zeros3(n, m, k); int x = code;
            for (auto &plane : a) { for (auto &row : plane) { for (lng &v : row) {
                if (all) { v = x % 3 - 1; x /= 3; }
                else { v = lng(rng() % 3) - 1; }}}}
            history.clear(); check3D(a, n, m, k, true); ++arrays;}}}}
    int depth = mode == "quick" ? 2 : mode == "full" ? 3 : 4; lng nodes = 0;
    for (auto s : vector<array<int, 3>>{{2, 2, 2}, {1, 3, 2}, {3, 1, 1}}) {
        int n = s[0], m = s[1], k = s[2], t = 0;
        V3 a = zeros3(n, m, k);
        for (auto &plane : a) { for (auto &row : plane) { for (lng &v : row) { v = t++ % 3 - 1; }}}
        auto dfs = [&](auto &&self, const DifferenceArray3D<lng> &d, const V3 &b, int left) -> void {
            ++nodes; checkEqual(d.values(), b, "3D history values");
            if (!left) { return; }
            string old = history; auto copy = d; copy.clear(); history = old + 'C';
            self(self, copy, zeros3(n, m, k), left - 1);
            // Empty boxes are no-ops, checked exhaustively in check3D; histories branch on nonempty boxes only.
            for (int x1 = 0; x1 < n; ++x1) { for (int x2 = x1 + 1; x2 <= n; ++x2) {
                for (int y1 = 0; y1 < m; ++y1) { for (int y2 = y1 + 1; y2 <= m; ++y2) {
                    for (int z1 = 0; z1 < k; ++z1) { for (int z2 = z1 + 1; z2 <= k; ++z2) {
                        for (lng w : {-1, 2}) {
                            copy = d; copy.add(x1, y1, z1, x2, y2, z2, w); auto c = b; add3(c, x1, y1, z1, x2, y2, z2, w);
                            history = old + '(' + show(x1) + ',' + show(y1) + ',' + show(z1) + ',' + show(x2) + ',' + show(y2) + ',' + show(z2) + ',' + show(w) + ')';
                            self(self, copy, c, left - 1);}}}}}}}
            history = old;};
        context = "3D exhaustive histories initial=" + show(a); history.clear();
        dfs(dfs, DifferenceArray3D<lng>(a), a, n * m * k == 8 ? min(depth, 3) : depth);}
    cout << "PASS exhaustive boxes dims<=" << dim << " (" << arrays << " arrays, all boxes and updates), 3D nonempty-box/clear histories depth=" << depth << " (2x2x2 at most 3) nodes=" << nodes << '\n';}
void randomBoxes() {
    std::mt19937_64 rng(seed + 7); int trials = mode == "quick" ? 10 : mode == "full" ? 60 : 250;
    auto coordinate = [&](int n) { return int(rng() % ulng(n + 1)); };
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 8), m = int(rng() % 8), k = int(rng() % 8); bool vec = expressible(n, m, k);
        V3 a = zeros3(n, m, k);
        for (auto &plane : a) { for (auto &row : plane) { for (lng &v : row) { v = lng(rng() % 101) - 50; }}}
        DifferenceArray3D<lng> d = vec ? DifferenceArray3D<lng>(a) : DifferenceArray3D<lng>(n, m, k);
        history.clear(); context = "random 3D shape=" + show(n) + 'x' + show(m) + 'x' + show(k) + " initial=" + show(a);
        for (int op = 0; op < 80; ++op) {
            int x1 = coordinate(n), x2 = coordinate(n), y1 = coordinate(m), y2 = coordinate(m), z1 = coordinate(k), z2 = coordinate(k);
            if (x1 > x2) { swap(x1, x2); }
            if (y1 > y2) { swap(y1, y2); }
            if (z1 > z2) { swap(z1, z2); }
            lng w = lng(rng() % 101) - 50;
            history += '(' + show(x1) + ',' + show(y1) + ',' + show(z1) + ',' + show(x2) + ',' + show(y2) + ',' + show(z2) + ',' + show(w) + ')';
            d.add(x1, y1, z1, x2, y2, z2, w); add3(a, x1, y1, z1, x2, y2, z2, w);
            checkEqual(d.values(), a, "random 3D imos");
            PrefixSum3D<lng> p = vec ? PrefixSum3D<lng>(a) : PrefixSum3D<lng>(n, m, k);
            checkEqual(p.sum(x1, y1, z1, x2, y2, z2), sum3(a, x1, y1, z1, x2, y2, z2), "random box");
            checkEqual(p.prefixSum(x2, y2, z2), sum3(a, 0, 0, 0, x2, y2, z2), "random 3D prefix");
            if (op % 17 == 0 && vec) { d = DifferenceArray3D<lng>(d.values()); }
            if (op % 23 == 0) { auto copy = d; copy.clear(); checkEqual(d.values(), a, "3D copy independence"); }
            if (op % 41 == 40) { d.clear(); a = zeros3(n, m, k); history += 'C'; checkEqual(d.values(), a, "3D clear"); }}}
    cout << "PASS seeded box histories dims<=7 ops=80 trials=" << trials << '\n';}
void boxBoundaries() {
    context = "3D types/empty dimensions/aliasing"; history.clear();
    PrefixSum3D<lng> p(V3{{{LLONG_MIN, 0, LLONG_MAX}}});
    checkEqual(p.sum(0, 0, 0, 1, 1, 3), lng(-1), "3D int64 cancellation"); checkEqual(p.sum(0, 0, 1, 1, 1, 3), lng(LLONG_MAX), "3D int64 max");
    DifferenceArray3D<lng> d(2, 2, 2); d.add(0, 0, 0, 2, 2, 2, LLONG_MIN);
    checkEqual(d.values(), V3(2, vector<vector<lng>>(2, vector<lng>(2, LLONG_MIN))), "3D no unused negative border");
    lll big = lll(1) << 100;
    DifferenceArray3D<lll> hd(2, 2, 2); hd.add(0, 0, 0, 2, 2, 2, big); PrefixSum3D<lll> hp(hd.values());
    checkEqual(hp.sum(0, 0, 0, 2, 2, 2), 8 * big, "128-bit box");
    DifferenceArray3D<uint> ud(vector<vector<vector<uint>>>{{{UINT_MAX, 0}}, {{1, UINT_MAX}}}); ud.add(0, 0, 0, 2, 1, 2, 1);
    checkEqual(ud.values(), vector<vector<vector<uint>>>{{{0, 1}}, {{2, 0}}}, "modular 3D differences");
    PrefixSum3D<uint> up(ud.values()); checkEqual(up.sum(0, 0, 0, 2, 1, 2), uint(3), "modular 3D prefix");
    for (auto s : vector<array<int, 3>>{{0, 0, 0}, {0, 5, 3}, {4, 0, 3}, {4, 5, 0}, {2, 0, 0}, {3, 4, 0}, {5, 0, 7}}) {
        int n = s[0], m = s[1], k = s[2];
        PrefixSum3D<lng> z(n, m, k); DifferenceArray3D<lng> zd(n, m, k); zd.add(0, 0, 0, n, m, k, 7);
        checkEqual(z.sum(0, 0, 0, n, m, k), lng(0), "empty 3D query"); checkEqual(z.prefixSum(n, m, k), lng(0), "empty 3D prefix");
        checkEqual(array<int, 3>{zd.n, zd.m, zd.k}, s, "empty 3D difference shape");
        checkEqual(zd.values(), zeros3(n, m, k), "empty 3D output");
        zd.add(n / 2, m / 2, k / 2, n, m, k, -3); zd.clear(); checkEqual(zd.values(), zeros3(n, m, k), "empty 3D clear");}
    PrefixSum3D<lng> planes(V3(2)); checkEqual(array<int, 3>{planes.n, planes.m, planes.k}, array<int, 3>{2, 0, 0}, "planes without rows");
    DifferenceArray3D<lng> rows(V3(1, vector<vector<lng>>(2))); checkEqual(array<int, 3>{rows.n, rows.m, rows.k}, array<int, 3>{1, 2, 0}, "rows without cells");
    checkEqual(rows.values(), V3(1, vector<vector<lng>>(2)), "rows without cells output");
    PrefixSum3D<lng> none(V3{}); checkEqual(array<int, 3>{none.n, none.m, none.k}, array<int, 3>{0, 0, 0}, "empty 3D vector");
    DifferenceArray3D<lng> ad(V3{{{2, 3}}, {{4, 6}}}); ad.add(0, 0, 0, 2, 1, 2, ad.d[0]);
    checkEqual(ad.values(), V3{{{4, 5}}, {{6, 8}}}, "3D delta alias");
    ad = DifferenceArray3D<lng>(ad.values()); checkEqual(ad.values(), V3{{{4, 5}}, {{6, 8}}}, "3D reconstruction from own values");
    auto dcopy = ad; dcopy.clear(); auto dm = std::move(dcopy);
    checkEqual(ad.values(), V3{{{4, 5}}, {{6, 8}}}, "3D difference copy independence"); checkEqual(dm.values(), zeros3(2, 1, 2), "3D difference move");
    auto copy = p; auto moved = std::move(copy); p = PrefixSum3D<lng>(V3{{{1, 2}}, {{-4, 5}}});
    checkEqual(p.sum(0, 0, 0, 2, 1, 2), lng(4), "3D reconstruction"); checkEqual(moved.sum(0, 0, 1, 1, 1, 3), lng(LLONG_MAX), "3D copy/move");
    DifferenceArray3D<lng> full(V3{{{LLONG_MAX}}});
    full.add(0, 0, 0, 0, 1, 1, 1); full.add(0, 0, 0, 1, 0, 1, 1); full.add(0, 0, 0, 1, 1, 0, 1);
    checkEqual(full.values(), V3{{{LLONG_MAX}}}, "3D empty boxes leave a full cell untouched");
    // No planes but m * k > INT_MAX cells per plane: the per-axis passes must not form m * k.
    DifferenceArray3D<lng> wide(0, 50000, 50000); wide.add(0, 0, 0, 0, 50000, 50000, 1);
    checkEqual(wide.values().size(), size_t(0), "3D difference with no planes and wide planes"); wide.clear();
    // values() must not build an m-row plane when there are no planes: m = INT_MAX empty rows would be 48 GiB.
    DifferenceArray3D<lng> tall(0, INT_MAX, 0); checkEqual(tall.values().size(), size_t(0), "3D difference with no planes and INT_MAX rows");
    if (mode != "quick") {
        // INT_MAX is prime, so (n + 1) * 1 * 1 = INT_MAX cells is the largest admitted shape; 256 MiB as bool.
        PrefixSum3D<bool> edge(INT_MAX - 1, 0, 0);
        checkEqual(array<lng, 4>{edge.n, edge.m, edge.k, lng(edge.p.size())}, array<lng, 4>{INT_MAX - 1, 0, 0, INT_MAX}, "3D largest admitted cell count");}
    static_assert(!std::is_convertible_v<int, PrefixSum3D<lng>> && !std::is_convertible_v<int, DifferenceArray3D<lng>>);
    static_assert(!std::is_convertible_v<vector<lng>, PrefixProduct<Sum<lng>>>);
    cout << "PASS 3D int64 extremes, 128-bit, modular, empty dimensions, nested-vector shapes, alias/copy regressions\n";}
// ND oracles work on explicit coordinates and a row-major index by Horner's rule, never on the header's strides.
int flatND(const vector<int> &n, const vector<int> &c) {
    lng id = 0;
    for (int i = 0; i < int(n.size()); ++i) { id = id * n[i] + c[i]; }
    return int(id);}
bool emptyND(const vector<int> &lo, const vector<int> &hi) {
    for (int i = 0; i < int(lo.size()); ++i) {
        if (lo[i] == hi[i]) { return true; }}
    return false;}
// Calls f(c) for every c with lo_i <= c_i < hi_i, last axis fastest: once for k = 0, never for an empty box.
template<typename F> void forBox(const vector<int> &lo, const vector<int> &hi, F f) {
    if (emptyND(lo, hi)) { return; }
    vector<int> c = lo;
    while (true) {
        f(c);
        int i = int(c.size());
        while (i-- > 0 && ++c[i] == hi[i]) { c[i] = lo[i]; }
        if (i < 0) { return; }}}
vector<int> plusOne(vector<int> n) { for (int &x : n) { ++x; } return n; }
lng cellsND(const vector<int> &n) { lng c = 1; for (int x : n) { c *= x; } return c; }
lng paddedND(const vector<int> &n) { lng c = 1; for (int x : n) { c *= x + 1; } return c; }
// Calls f(lo, hi) for every box of shape n, empty boxes included.
template<typename F> void forBoxesND(const vector<int> &n, F f) {
    vector<int> zero(n.size()), end = plusOne(n);
    forBox(zero, end, [&](const vector<int> &lo) { forBox(lo, end, [&](const vector<int> &hi) { f(lo, hi); }); });}
template<typename T, typename A = T> A sumND(const vector<T> &a, const vector<int> &n, const vector<int> &lo, const vector<int> &hi) {
    A ans = A(0);
    forBox(lo, hi, [&](const vector<int> &c) { ans += A(a[flatND(n, c)]); });
    return ans;}
template<typename T> void addND(vector<T> &a, const vector<int> &n, const vector<int> &lo, const vector<int> &hi, T w) {
    forBox(lo, hi, [&](const vector<int> &c) { a[flatND(n, c)] += w; });}
template<typename T> vector<vector<T>> nest2(const vector<T> &a, int n, int m) {
    vector<vector<T>> res(n, vector<T>(m));
    for (int x = 0; x < n; ++x) { for (int y = 0; y < m; ++y) { res[x][y] = a[x * m + y]; }}
    return res;}
template<typename T> vector<T> flat2(const vector<vector<T>> &a) {
    vector<T> res;
    for (const auto &row : a) { res.insert(res.end(), row.begin(), row.end()); }
    return res;}
V3 nest3(const vector<lng> &a, int n, int m, int k) {
    V3 res = zeros3(n, m, k);
    for (int x = 0; x < n; ++x) { for (int y = 0; y < m; ++y) { for (int z = 0; z < k; ++z) { res[x][y][z] = a[(x * m + y) * k + z]; }}}
    return res;}
vector<lng> flat3(const V3 &a) {
    vector<lng> res;
    for (const auto &plane : a) { for (const auto &row : plane) { res.insert(res.end(), row.begin(), row.end()); }}
    return res;}
// Every prefix point and every step-th box (counting from offset) against the brute force; with updates each such box is also added to a copy.
template<typename T> void checkND(const vector<T> &a, const vector<int> &n, lng step, lng offset, T w, bool updates) {
    int k = int(n.size()); vector<int> zero(k);
    PrefixSumND<T> p(a, n); DifferenceArrayND<T> d(a, n);
    checkEqual(array<int, 2>{p.k, d.k}, array<int, 2>{k, k}, "ND axes"); checkEqual(p.n, n, "ND prefix shape"); checkEqual(d.n, n, "ND difference shape");
    checkEqual(d.values(), a, "ND inverse"); checkEqual(d.values(), a, "ND repeat values");
    forBox(zero, plusOne(n), [&](const vector<int> &c) { checkLazy(p.prefixSum(c), sumND(a, n, zero, c), [&] { return "ND prefix" + show(c); }); });
    lng index = offset;
    forBoxesND(n, [&](const vector<int> &lo, const vector<int> &hi) {
        if (index++ % step) { return; }
        auto box = [&] { return show(lo) + show(hi); };
        checkLazy(p.sum(lo, hi), sumND(a, n, lo, hi), [&] { return "ND box sum" + box(); });
        if (updates) {
            w = -w; auto b = a; auto copy = d; copy.add(lo, hi, w); addND(b, n, lo, hi, w);
            checkLazy(copy.values(), b, [&] { return "ND box add" + box() + " delta=" + show(w); });}});}
// Agreement with PrefixSum/PrefixSum2D/PrefixSum3D and their difference arrays on k <= 3, beside the brute force.
void agreeND(const vector<lng> &a, const vector<int> &n) {
    int k = int(n.size());
    if (!k || k > 3) { return; }
    int x = n[0], y = k > 1 ? n[1] : 1, z = k > 2 ? n[2] : 1; bool vec = expressible(x, y, z);
    PrefixSumND<lng> p(a, n); DifferenceArrayND<lng> d(a, n);
    PrefixSum3D<lng> p3 = vec ? PrefixSum3D<lng>(nest3(a, x, y, z)) : PrefixSum3D<lng>(x, y, z);
    DifferenceArray3D<lng> d3 = vec ? DifferenceArray3D<lng>(nest3(a, x, y, z)) : DifferenceArray3D<lng>(x, y, z);
    bool rows = k == 2 && x;
    PrefixSum2D<lng> p2 = rows ? PrefixSum2D<lng>(nest2(a, x, y)) : PrefixSum2D<lng>(x, y);
    DifferenceArray2D<lng> d2 = rows ? DifferenceArray2D<lng>(nest2(a, x, y)) : DifferenceArray2D<lng>(x, y);
    PrefixSum<lng> p1(a); DifferenceArray<lng> d1(a);
    forBoxesND(n, [&](const vector<int> &lo, const vector<int> &hi) {
        vector<int> l = lo, r = hi; l.resize(3, 0); r.resize(3, 1);
        auto box = [&] { return show(lo) + show(hi); }; lng s = p.sum(lo, hi);
        auto copy = d; copy.add(lo, hi, 3); auto c3 = d3; c3.add(l[0], l[1], l[2], r[0], r[1], r[2], 3);
        checkLazy(s, p3.sum(l[0], l[1], l[2], r[0], r[1], r[2]), [&] { return "ND sum equals PrefixSum3D" + box(); });
        checkLazy(copy.values(), flat3(c3.values()), [&] { return "ND add equals DifferenceArray3D" + box(); });
        if (k == 2) {
            auto c2 = d2; c2.add(l[0], l[1], r[0], r[1], 3);
            checkLazy(s, p2.sum(l[0], l[1], r[0], r[1]), [&] { return "ND sum equals PrefixSum2D" + box(); });
            if (rows) { checkLazy(copy.values(), flat2(c2.values()), [&] { return "ND add equals DifferenceArray2D" + box(); }); }}
        if (k == 1) {
            auto c1 = d1; c1.add(l[0], r[0], 3);
            checkLazy(s, p1.sum(l[0], r[0]), [&] { return "ND sum equals PrefixSum" + box(); });
            checkLazy(copy.values(), c1.values(), [&] { return "ND add equals DifferenceArray" + box(); });}});}
void ndShapes() {
    std::mt19937_64 rng(seed + 11); lng shapes = 0;
    for (int k = 0; k <= 6; ++k) {
        // Quick samples the boxes of 4 to 6 axes; full and stress check them all.
        lng step = mode == "quick" && k >= 4 ? 53 : 1;
        forBox(vector<int>(k), vector<int>(k, k <= 3 ? 4 : 3), [&](const vector<int> &n) {
            int cells = int(cellsND(n)); vector<ulng> bits(cells); vector<lng> small(cells), order;
            for (int i = 0; i < cells; ++i) { bits[i] = ulng(1) << i; small[i] = lng(rng() % 101) - 50; }
            context = "ND oracle shape=" + show(n); history.clear();
            forBox(vector<int>(k), n, [&](const vector<int> &c) { order.push_back(flatND(n, c)); });
            vector<lng> want(cells); iota(want.begin(), want.end(), 0); checkEqual(order, want, "oracle visits each cell once in row-major order");
            // Distinct bits name the summed subset of at most 64 cells exactly.
            context = "ND shape=" + show(n) + " powers of two"; checkND(bits, n, step, shapes, ulng(1), false);
            context = "ND shape=" + show(n) + " values=" + show(small); checkND(small, n, step, shapes, lng(3), true);
            agreeND(small, n); ++shapes;});}
    cout << "PASS ND exhaustive shapes k<=3 sizes<=3 and k=4..6 sizes<=2 (" << shapes << " shapes, every prefix, "
         << (mode == "quick" ? "every 53rd box at k>=4" : "every box") << ", sums and updates, agreement with 1D/2D/3D on k<=3)\n";}
void ndHistories() {
    int depth = mode == "quick" ? 2 : mode == "full" ? 3 : 4; lng nodes = 0;
    for (const vector<int> &n : vector<vector<int>>{{}, {3, 2}, {1, 2, 1, 2}}) {
        int cells = int(cellsND(n)); vector<lng> a(cells);
        for (int i = 0; i < cells; ++i) { a[i] = i % 3 - 1; }
        auto dfs = [&](auto &&self, const DifferenceArrayND<lng> &d, const vector<lng> &b, int left) -> void {
            ++nodes; checkEqual(d.values(), b, "ND history values");
            if (!left) { return; }
            string old = history; auto copy = d; copy.clear(); history = old + 'C';
            self(self, copy, vector<lng>(cells), left - 1);
            history = old + 'R'; self(self, DifferenceArrayND<lng>(d.values(), n), b, left - 1);
            // Empty boxes are no-ops, checked exhaustively in checkND; histories branch on nonempty boxes only.
            forBoxesND(n, [&](const vector<int> &lo, const vector<int> &hi) {
                if (emptyND(lo, hi)) { return; }
                for (lng w : {-1, 2}) {
                    copy = d; copy.add(lo, hi, w); auto c = b; addND(c, n, lo, hi, w);
                    history = old + show(lo) + show(hi) + show(w); self(self, copy, c, left - 1);}});
            history = old;};
        context = "ND exhaustive histories shape=" + show(n) + " initial=" + show(a); history.clear();
        dfs(dfs, DifferenceArrayND<lng>(a, n), a, n.size() == 2 ? min(depth, 3) : depth);}
    cout << "PASS ND add/clear/reconstruction histories on shapes {}, 3x2, 1x2x1x2 depth=" << depth << " (3x2 at most 3) nodes=" << nodes << '\n';}
template<typename T> void randomND(std::mt19937_64 &rng, int trials, auto value, const string &type) {
    for (int trial = 0; trial < trials; ++trial) {
        vector<int> n;
        do {
            n.assign(rng() % 6, 0);
            for (int &x : n) { x = int(rng() % 5); }
            if (!n.empty() && trial % 3 == 0) { n[rng() % n.size()] = int(rng() % 30); }} while (paddedND(n) > 6000);
        int k = int(n.size()), cells = int(cellsND(n)); vector<T> a(cells, T(0));
        if (trial % 2) { for (T &x : a) { x = value(); }}
        DifferenceArrayND<T> d = trial % 2 ? DifferenceArrayND<T>(a, n) : DifferenceArrayND<T>(n);
        history.clear(); context = "random ND " + type + " shape=" + show(n) + " initial=" + show(a);
        for (int op = 0; op < 60; ++op) {
            int kind = int(rng() % 10);
            if (kind == 0) { d.clear(); fill(a.begin(), a.end(), T(0)); history += 'C'; }
            else if (kind == 1) { d = DifferenceArrayND<T>(d.values(), n); history += 'R'; }
            else if (kind == 2) { auto copy = d; copy.add(vector<int>(k), n, value()); checkEqual(d.values(), a, "ND copy independence"); history += 'I'; }
            else {
                vector<int> lo(k), hi(k); bool inside = rng() % 2 == 1;
                for (int i = 0; i < k; ++i) {
                    lo[i] = int(rng() % ulng(n[i] + 1)); hi[i] = int(rng() % ulng(n[i] + 1));
                    if (lo[i] > hi[i]) { swap(lo[i], hi[i]); }
                    if (inside && n[i] && lo[i] == hi[i]) { lo[i] = int(rng() % ulng(n[i])); hi[i] = lo[i] + 1 + int(rng() % ulng(n[i] - lo[i])); }}
                T w = value(); d.add(lo, hi, w); addND(a, n, lo, hi, w);
                history += 'A' + show(lo) + show(hi) + show(w);
                PrefixSumND<T> p(a, n);
                checkEqual(p.sum(lo, hi), sumND(a, n, lo, hi), "random ND box"); checkEqual(p.prefixSum(hi), sumND(a, n, vector<int>(k), hi), "random ND prefix");}
            checkEqual(d.values(), a, "random ND values");}}}
void ndRandom() {
    std::mt19937_64 rng(seed + 13); int trials = mode == "quick" ? 15 : mode == "full" ? 120 : 500;
    randomND<lng>(rng, trials, [&] { return lng(rng() % 2000001) - 1000000; }, "int64");
    randomND<lll>(rng, trials, [&] { return lll(lng(rng())) * 65536; }, "int128");
    randomND<uint>(rng, trials, [&] { return uint(rng()); }, "uint32");
    // Many axes: up to 2^f corners per add and 2^f terms per box sum.
    int axes = mode == "quick" ? 9 : 12, ops = mode == "quick" ? 30 : 150;
    vector<int> n(axes, 2), zero(axes); int cells = 1 << axes; vector<lng> a(cells);
    for (lng &x : a) { x = lng(rng() % 2001) - 1000; }
    PrefixSumND<lng> p(a, n); DifferenceArrayND<lng> d(a, n); history.clear(); context = "ND many axes shape=" + show(n);
    for (int op = 0; op < ops; ++op) {
        vector<int> lo(axes), hi(axes);
        for (int i = 0; i < axes; ++i) {
            int kind = op % 3 == 0 ? 1 : int(rng() % 3);
            lo[i] = kind == 2 ? 1 : 0; hi[i] = kind == 1 ? 1 : 2;}
        checkEqual(p.sum(lo, hi), sumND(a, n, lo, hi), "many-axes box sum" + show(lo) + show(hi));
        checkEqual(p.prefixSum(hi), sumND(a, n, zero, hi), "many-axes prefix" + show(hi));
        auto b = a; lng w = lng(rng() % 21) - 10; d.add(lo, hi, w); addND(b, n, lo, hi, w);
        checkEqual(d.values(), b, "many-axes add" + show(lo) + show(hi)); d = DifferenceArrayND<lng>(a, n);}
    // Long and wide shapes against the brute force and the fixed-dimension types.
    int len = mode == "quick" ? 2000 : 100000; vector<lng> line(len);
    for (lng &x : line) { x = lng(rng() % 2000000001) - 1000000000; }
    PrefixSumND<lng> lp(line, {len}); PrefixSum<lng> ref(line); context = "ND long line n=" + show(len);
    for (int q = 0; q < 100; ++q) {
        int l = int(rng() % ulng(len + 1)), r = int(rng() % ulng(len + 1));
        if (l > r) { swap(l, r); }
        checkEqual(lp.sum({l}, {r}), sum(line, l, r), "long line sum"); checkEqual(lp.sum({l}, {r}), ref.sum(l, r), "long line equals PrefixSum");}
    vector<int> wide{70, 1, 90}; vector<lng> plane(70 * 90, 0); DifferenceArrayND<lng> wd(wide); DifferenceArray3D<lng> w3(70, 1, 90);
    context = "ND wide shape=" + show(wide);
    for (int q = 0; q < 30; ++q) {
        vector<int> lo(3), hi(3, 1);
        for (int i : {0, 2}) { lo[i] = int(rng() % ulng(wide[i] + 1)); hi[i] = int(rng() % ulng(wide[i] + 1)); if (lo[i] > hi[i]) { swap(lo[i], hi[i]); }}
        lng w = lng(rng() % 101) - 50; wd.add(lo, hi, w); w3.add(lo[0], 0, lo[2], hi[0], 1, hi[2], w); addND(plane, wide, lo, hi, w);
        checkEqual(wd.values(), plane, "wide ND add"); checkEqual(wd.values(), flat3(w3.values()), "wide ND equals DifferenceArray3D");}
    cout << "PASS ND seeded histories int64/int128/uint32 k<=5 padded<=6000 ops=60 trials=" << trials << ", " << axes << " axes of 2 ops=" << ops
         << ", line n=" << len << ", 70x1x90 adds\n";}
// True when every box sum of a fits int64; then every box and prefix sum must match the 128-bit brute force.
bool checkExtremes(const vector<lng> &a, const vector<int> &n) {
    bool fits = true;
    forBoxesND(n, [&](const vector<int> &lo, const vector<int> &hi) {
        lll s = sumND<lng, lll>(a, n, lo, hi); fits = fits && LLONG_MIN <= s && s <= LLONG_MAX;});
    if (!fits) { return false; }
    PrefixSumND<lng> p(a, n); vector<int> zero(n.size());
    forBoxesND(n, [&](const vector<int> &lo, const vector<int> &hi) {
        lll want = sumND<lng, lll>(a, n, lo, hi);
        checkLazy(lll(p.sum(lo, hi)), want, [&] { return "ND extreme box" + show(lo) + show(hi); });
        if (lo == zero) { checkLazy(lll(p.prefixSum(hi)), want, [&] { return "ND extreme prefix" + show(hi); }); }});
    return true;}
void ndBoundaries() {
    context = "ND types/empty axes/bounds/aliasing"; history.clear();
    PrefixSumND<lng> none; checkEqual(array<lng, 2>{none.k, lng(none.p.size())}, array<lng, 2>{0, 1}, "ND default is one zero cell");
    checkEqual(none.sum({}, {}), lng(0), "ND default sum"); checkEqual(none.prefixSum({}), lng(0), "ND default prefix");
    PrefixSumND<lng> point(vector<lng>{7}, {}); checkEqual(point.sum({}, {}), lng(7), "k=0 box is the cell"); checkEqual(point.prefixSum({}), lng(7), "k=0 prefix");
    DifferenceArrayND<lng> dpoint; dpoint.add({}, {}, 5); checkEqual(dpoint.values(), vector<lng>({5}), "k=0 add");
    dpoint = DifferenceArrayND<lng>(vector<lng>{-3}, {}); dpoint.add({}, {}, LLONG_MIN + 3); checkEqual(dpoint.values(), vector<lng>({LLONG_MIN}), "k=0 reconstruction and int64 min");
    dpoint.clear(); checkEqual(dpoint.values(), vector<lng>({0}), "k=0 clear");
    // Every box sum fits int64 while naive inclusion-exclusion would overflow, so each intermediate must be a box sum.
    lng extremes = 0;
    for (const auto &[a, n] : vector<pair<vector<lng>, vector<int>>>{
             {{-1, 0, 0, LLONG_MAX}, {2, 2}}, {{1, 0, 0, LLONG_MIN}, {2, 2}}, {{LLONG_MAX, LLONG_MIN, LLONG_MIN, LLONG_MAX}, {2, 2}},
             {{-1, 0, 0, 0, 0, 0, 0, LLONG_MAX}, {2, 2, 2}}, {{1, 0, 0, 0, 0, 0, 0, LLONG_MIN}, {2, 2, 2}}, {{LLONG_MIN, 0, LLONG_MAX}, {3}},
             {{-1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, LLONG_MAX}, {2, 2, 2, 2}}}) {
        context = "ND extremes shape=" + show(n) + " values=" + show(a); checkEqual(checkExtremes(a, n), true, "hand-made extremes fit"); ++extremes;}
    std::mt19937_64 rng(seed + 15); int tries = mode == "quick" ? 150 : mode == "full" ? 1500 : 6000, accepted = 0;
    const vector<lng> pool = {LLONG_MAX, LLONG_MIN, LLONG_MAX - 1, LLONG_MIN + 1, -1, 1, -2, 2};
    for (int t = 0; t < tries; ++t) {
        vector<int> n(rng() % 4 + 1);
        for (int &x : n) { x = int(rng() % 3) + 1; }
        vector<lng> a(size_t(cellsND(n)));
        for (int j = 0; j < 3; ++j) { a[rng() % a.size()] = pool[rng() % pool.size()]; }
        context = "ND random extremes shape=" + show(n) + " values=" + show(a); accepted += checkExtremes(a, n);}
    checkEqual(accepted * 10 >= tries, true, "enough in-range extreme arrays"); context = "ND types/empty axes/bounds/aliasing";
    DifferenceArrayND<lng> dmin(vector<int>{2, 3}); dmin.add({0, 0}, {2, 3}, LLONG_MIN);
    checkEqual(dmin.values(), vector<lng>(6, LLONG_MIN), "ND no unused negative border");
    dmin.clear(); dmin.add({1, 1}, {2, 3}, LLONG_MAX); checkEqual(dmin.values(), vector<lng>({0, 0, 0, 0, LLONG_MAX, LLONG_MAX}), "ND suffix box touches one corner");
    DifferenceArrayND<lng> full(vector<lng>{LLONG_MAX}, {1, 1, 1});
    full.add({0, 0, 0}, {0, 1, 1}, 1); full.add({0, 1, 0}, {1, 1, 1}, 1); full.add({0, 0, 1}, {1, 1, 1}, 1);
    checkEqual(full.values(), vector<lng>({LLONG_MAX}), "ND empty boxes leave a full cell untouched");
    lll big = lll(1) << 100;
    DifferenceArrayND<lll> hd(vector<int>{2, 1, 2}); hd.add({0, 0, 0}, {2, 1, 2}, big); PrefixSumND<lll> hp(hd.values(), {2, 1, 2});
    checkEqual(hp.sum({0, 0, 0}, {2, 1, 2}), 4 * big, "ND 128-bit box"); checkEqual(hp.sum({1, 0, 1}, {2, 1, 2}), big, "ND 128-bit cell");
    DifferenceArrayND<uint> ud(vector<uint>{UINT_MAX, 0, 1, UINT_MAX}, {2, 2}); ud.add({0, 0}, {2, 2}, 1);
    checkEqual(ud.values(), vector<uint>({0, 1, 2, 0}), "ND modular differences"); ud.add({1, 0}, {2, 1}, UINT_MAX);
    checkEqual(ud.values(), vector<uint>({0, 1, 1, 0}), "ND modular add");
    PrefixSumND<uint> up(vector<uint>{UINT_MAX, 2, UINT_MAX, 5}, {2, 2});
    checkEqual(up.sum({0, 0}, {2, 2}), uint(5), "ND modular box"); checkEqual(up.sum({1, 1}, {2, 2}), uint(5), "ND modular cell");
    PrefixSumND<double> fp(vector<double>{0.5, 1.25, -0.25, 2}, {2, 2}); checkEqual(fp.sum({0, 0}, {2, 2}), 3.5, "ND exact dyadic"); checkEqual(fp.sum({1, 1}, {2, 2}), 2.0, "ND exact dyadic cell");
    // Zero-length axes, also beside axes whose product alone exceeds INT_MAX for DifferenceArrayND's padded-free bound.
    for (const vector<int> &n : vector<vector<int>>{{0}, {0, 0, 0}, {0, 5, 3}, {4, 0, 3}, {4, 5, 0}, {3, 0, 0, 2}, vector<int>(40, 0)}) {
        vector<int> zero(n.size()); PrefixSumND<lng> z(n), zv(vector<lng>{}, n); DifferenceArrayND<lng> zd(n);
        checkEqual(lng(z.p.size()), paddedND(n), "ND padded cells with a zero axis");
        checkEqual(z.sum(zero, n), lng(0), "empty ND query"); checkEqual(zv.prefixSum(n), lng(0), "empty ND prefix");
        zd.add(zero, n, 7); checkEqual(zd.values(), vector<lng>(), "empty ND output");
        zd = DifferenceArrayND<lng>(zd.values(), n); zd.clear(); checkEqual(zd.values(), vector<lng>(), "empty ND reconstruction/clear");}
    for (const vector<int> &n : vector<vector<int>>{{0, 2, 1073741823}, {0, INT_MAX}, {INT_MAX, 0}, {0, 46340, 46340}, {1, 0, INT_MAX}, {0, 50000, 50000}, {50000, 50000, 0}, {0, INT_MAX, INT_MAX}}) {
        DifferenceArrayND<lng> zd(n); zd.add(vector<int>(n.size()), n, 1); zd.clear();
        checkEqual(zd.values(), vector<lng>(), "ND difference zero axis at the bound " + show(n));
        zd = DifferenceArrayND<lng>(vector<lng>{}, n); checkEqual(lng(zd.d.size()), lng(0), "ND difference zero axis reconstruction " + show(n));}
    // Axes of length 1: one cell, any box with lo_i = 1 empty.
    vector<int> ones(40, 1), lo(40); lo[17] = 1;
    DifferenceArrayND<lng> od(ones); od.add(vector<int>(40), ones, 5); od.add(lo, ones, 9);
    checkEqual(od.values(), vector<lng>({5}), "40 unit axes"); od = DifferenceArrayND<lng>(od.values(), ones); checkEqual(od.values(), vector<lng>({5}), "40 unit axes reconstruction");
#ifdef NDEBUG
    // Past a violated precondition (lo > hi, or hi < 0) the box counts as empty, so 64 zero-length axes cannot make 2^64 corner terms.
    vector<int> zeros(64, 0), past(64, 1), below(64, -1); PrefixSumND<lng> zq(zeros); DifferenceArrayND<lng> zd(zeros);
    checkEqual(zq.sum(past, zeros), lng(0), "NDEBUG reversed box on 64 empty axes"); zd.add(past, zeros, 1); checkEqual(lng(zd.d.size()), lng(0), "NDEBUG reversed add on 64 empty axes");
    checkEqual(zq.sum(past, below), lng(0), "NDEBUG negative hi on 64 empty axes"); zd.add(zeros, below, 1); checkEqual(lng(zd.d.size()), lng(0), "NDEBUG negative-hi add on 64 empty axes");
    // A box past the end of an axis (hi > n) counts as empty: on a zero-length axis beside 40 others it would reach 2^40 corners of a cell-less array.
    vector<int> wide(41, 2), wideHi(41, 2); wide[0] = 0; wideHi[0] = 1;
    DifferenceArrayND<lng> wd(wide); wd.add(vector<int>(41), wideHi, 1); checkEqual(lng(wd.d.size()), lng(0), "NDEBUG add past a zero-length axis");
    DifferenceArrayND<lng> reused(vector<int>{4}); reused = DifferenceArrayND<lng>(wide); reused.add(vector<int>(41), wideHi, 1); checkEqual(lng(reused.d.size()), lng(0), "NDEBUG add past a zero-length axis into a kept buffer");
    PrefixSumND<lng> pq(vector<lng>{1, 2, 3}, {3}); checkEqual(pq.sum({1}, {5}), lng(0), "NDEBUG box past the end"); checkEqual(PrefixSumND<lng>(vector<int>{0, 2}).sum({0, 0}, {1, 2}), lng(0), "NDEBUG box past a zero-length axis");
    DifferenceArrayND<lng> pd(vector<int>{3}); pd.add({1}, {5}, 7); checkEqual(pd.values(), vector<lng>(3), "NDEBUG add past the end");
    // Values beside a zero-length or negative axis leave the table empty instead of stepping the odometer past it.
    checkEqual(PrefixSumND<lng>(vector<lng>{5}, {0}).p, vector<lng>(1), "NDEBUG values on a zero-length axis");
    checkEqual(PrefixSumND<lng>(vector<lng>{5, 6, 7}, {0, 2}).p, vector<lng>(3), "NDEBUG values beside a zero-length axis");
    checkEqual(PrefixSumND<lng>(vector<lng>{5}, {2, -1}).p, vector<lng>(3), "NDEBUG values beside a negative axis");
    // A negative lo counts as empty, so no write or read lands before the table.
    DifferenceArrayND<lng> nd(vector<int>{3}); nd.add({-1}, {1}, 7); checkEqual(nd.values(), vector<lng>(3), "NDEBUG add from a negative lo");
    checkEqual(pq.sum({-1}, {2}), lng(0), "NDEBUG box from a negative lo");
#endif
    int many = mode == "quick" ? 16 : 20; vector<int> unit(many, 1), c = unit; c[many / 2] = 0;
    PrefixSumND<lng> op(vector<lng>{5}, unit); checkEqual(lng(op.p.size()), lng(1) << many, "unit axes padded cells");
    checkEqual(op.prefixSum(unit), lng(5), "unit axes prefix"); checkEqual(op.prefixSum(c), lng(0), "unit axes prefix before the cell");
    checkEqual(op.sum(vector<int>(many), unit), lng(5), "unit axes box"); checkEqual(op.sum(c, unit), lng(0), "unit axes box empty where lo = 1");
    // sum takes corners only on the f axes with lo_i > 0: 2^f - 1 subtractions, none for a box at the origin.
    vector<Counted> cells(256); for (int i = 0; i < 256; ++i) { cells[i] = Counted(i + 1); }
    vector<int> cube(8, 2), corner(8, 0), top = cube; PrefixSumND<Counted> cq(cells, cube);
    for (int f = 0; f <= 3; ++f) {
        if (f) { corner[f - 1] = 1; }
        Counted::subs = 0; lng want = 0;
        forBox(corner, top, [&](const vector<int> &x) { want += flatND(cube, x) + 1; });
        checkEqual(cq.sum(corner, top).v, want, "ND sum value with " + show(lng(f)) + " positive lower corners");
        checkEqual(Counted::subs, (lng(1) << f) - 1, "ND sum subtractions with " + show(lng(f)) + " positive lower corners");}
    // Copies and moves are independent; shapes may alias the object's own members.
    PrefixSumND<lng> cp(vector<lng>{1, 2, 3, 4, 5, 6}, {2, 3}); auto pcopy = cp; auto pmoved = std::move(pcopy);
    cp = PrefixSumND<lng>(vector<lng>{-1}, {1});
    checkEqual(pmoved.sum({0, 0}, {2, 3}), lng(21), "ND prefix copy/move"); checkEqual(pmoved.sum({1, 1}, {2, 3}), lng(11), "ND prefix copy box");
    checkEqual(cp.sum({0}, {1}), lng(-1), "ND prefix reconstruction");
    DifferenceArrayND<lng> dc(vector<lng>{1, 2, 3, 4, 5, 6}, {2, 3}); auto dcopy = dc; dcopy.add({0, 0}, {1, 1}, 10);
    checkEqual(dc.values(), vector<lng>({1, 2, 3, 4, 5, 6}), "ND difference copy independence");
    auto dm = std::move(dcopy); checkEqual(dm.values(), vector<lng>({11, 2, 3, 4, 5, 6}), "ND difference move");
    dc.add(vector<int>(2), dc.n, dc.d[0]); dc = DifferenceArrayND<lng>(dc.values(), dc.n);
    checkEqual(dc.values(), vector<lng>({2, 3, 4, 5, 6, 7}), "ND add and reconstruction from own members");
    if (mode != "quick") {
        // INT_MAX is prime: one axis reaches N = INT_MAX; the others stop just below it. 256 MiB each as bool.
        for (const vector<int> &n : vector<vector<int>>{{INT_MAX - 1}, {1, 1073741822}, {0, 46339, 46339}}) {
            PrefixSumND<bool> edge(n); checkEqual(lng(edge.p.size()), paddedND(n), "ND largest admitted padded cells " + show(n));
            checkEqual(edge.prefixSum(n), false, "ND largest admitted prefix");}
        for (const vector<int> &n : vector<vector<int>>{{INT_MAX}, {2, 1073741823}}) {
            DifferenceArrayND<bool> edge(n); checkEqual(lng(edge.d.size()), cellsND(n), "ND difference largest admitted cells " + show(n));}
        // Value construction where the sum of strides, or the odometer's last carry, would pass INT_MAX in int arithmetic.
        vector<int> wide(1000, 0); wide.push_back(4194304);
        PrefixSumND<lng> zw(vector<lng>{}, wide); checkEqual(zw.sum(vector<int>(1001), wide), lng(0), "ND value constructor, 1000 empty axes before a long one");
        vector<int> tall(10, 1), from(11, 0); tall.push_back(1399012); from.back() = 1000;
        PrefixSumND<uint8_t> big(vector<uint8_t>(1399012, 1), tall);
        checkEqual(big.prefixSum(tall), uint8_t(1399012 % 256), "ND value constructor near INT_MAX padded cells");
        checkEqual(big.sum(from, tall), uint8_t((1399012 - 1000) % 256), "ND value constructor near INT_MAX box");}
    static_assert(!std::is_convertible_v<vector<int>, PrefixSumND<lng>> && !std::is_convertible_v<vector<int>, DifferenceArrayND<lng>>);
    cout << "PASS ND k=0, int64 extremes (" << extremes << " hand-made, " << accepted << '/' << tries << " random in range), 128-bit, modular, dyadic, zero axes, unit axes, "
         << (mode == "quick" ? "" : "largest admitted shapes, ") << "copy/move/alias regressions\n";}
template<typename T> T stepSum(const vector<T> &a, int step, int k, int l, int r) {
    T ans = T(0);
    for (int i = l; i < r; ++i) {
        if (i % step == k) { ans += a[i]; }}
    return ans;}
template<typename T> void checkStep(const vector<T> &a, int step) {
    StepSum<T> s(a, step); int n = int(a.size());
    checkEqual(array<int, 2>{s.n, s.step}, array<int, 2>{n, step}, "step shape");
    for (int k = 0; k < step; ++k) {
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) {
            checkEqual(s.sum(k, l, r), stepSum(a, step, k, l, r), "step sum(" + show(k) + ',' + show(l) + ',' + show(r) + ')');}}}}
void stepSums() {
    history.clear(); int limit = mode == "quick" ? 5 : 8; lng cases = 0;
    std::mt19937_64 rng(seed + 9);
    for (int n = 0; n <= limit; ++n) {
        // Distinct powers of two identify every summed subset; random ternary values add signs and duplicates.
        vector<lng> powers(n), ternary(n);
        for (int i = 0; i < n; ++i) { powers[i] = lng(1) << i; ternary[i] = lng(rng() % 3) - 1; }
        for (int step = 1; step <= n + 3; ++step) {
            context = "step exhaustive n=" + show(n) + " step=" + show(step) + " powers"; checkStep(powers, step);
            context = "step exhaustive ternary=" + show(ternary) + " step=" + show(step); checkStep(ternary, step); cases += 2;}
        PrefixSum<lng> p(powers); StepSum<lng> one(powers, 1);
        context = "step 1 against PrefixSum n=" + show(n);
        for (int l = 0; l <= n; ++l) { for (int r = l; r <= n; ++r) { checkEqual(one.sum(0, l, r), p.sum(l, r), "step 1 equals PrefixSum"); }}}
    int trials = mode == "quick" ? 10 : mode == "full" ? 100 : 400;
    for (int trial = 0; trial < trials; ++trial) {
        int n = int(rng() % 201), step = trial % 2 ? int(rng() % ulng(n + 6)) + 1 : int(rng() % 8) + 1;
        vector<lng> a(n);
        for (lng &x : a) { x = lng(rng() % 2000000001) - 1000000000; }
        StepSum<lng> s(a, step); context = "random step=" + show(step) + " array=" + show(a);
        for (int q = 0; q < 200; ++q) {
            int k = int(rng() % ulng(step)), l = int(rng() % ulng(n + 1)), r = int(rng() % ulng(n + 1));
            if (l > r) { swap(l, r); }
            checkEqual(s.sum(k, l, r), stepSum(a, step, k, l, r), "random step sum(" + show(k) + ',' + show(l) + ',' + show(r) + ')');}}
    context = "step types/boundaries";
    lll big = lll(1) << 100;
    vector<lll> wide{big, -big, big, 3 * big, -big};
    for (int step = 1; step <= 7; ++step) { checkStep(wide, step); }
    vector<uint> wrap{UINT_MAX, 2, UINT_MAX, 5, 1};
    for (int step = 1; step <= 7; ++step) { checkStep(wrap, step); }
    StepSum<uint> ws(wrap, 2); checkEqual(ws.sum(0, 0, 5), uint(UINT_MAX), "modular step wrap");
    StepSum<lng> empty(vector<lng>{}, 1), emptyWide(vector<lng>{}, 5);
    checkEqual(empty.sum(0, 0, 0), lng(0), "empty step 1"); checkEqual(emptyWide.sum(4, 0, 0), lng(0), "empty step 5");
    StepSum<lng> sparse(vector<lng>{4, -7, 9}, INT_MAX);
    checkEqual(sparse.sum(1, 0, 3), lng(-7), "step INT_MAX class 1"); checkEqual(sparse.sum(INT_MAX - 1, 0, 3), lng(0), "class beyond n");
    checkEqual(sparse.sum(2, 1, 2), lng(0), "range before class element"); checkEqual(sparse.sum(2, 2, 3), lng(9), "class element alone");
    StepSum<lng> e(vector<lng>{LLONG_MIN, 1, LLONG_MAX, 1}, 2);
    checkEqual(e.sum(0, 0, 4), lng(-1), "int64 step cancellation"); checkEqual(e.sum(0, 1, 4), lng(LLONG_MAX), "int64 step unaligned l");
    checkEqual(e.sum(1, 0, 3), lng(1), "unaligned r");
    auto copy = e; auto moved = std::move(copy); e = StepSum<lng>(vector<lng>{5}, 3);
    checkEqual(moved.sum(0, 0, 4), lng(-1), "step copy/move"); checkEqual(e.sum(0, 0, 1), lng(5), "step reconstruction"); checkEqual(e.sum(2, 0, 1), lng(0), "step class k >= n");
    cout << "PASS step sums: exhaustive n<=" << limit << " step<=n+3 every k/l/r (" << cases << " arrays), random n<=200 trials=" << trials << ", 128-bit/modular/empty/INT_MAX step\n";}
// The 2D shape queries of RhombusSum, TS (TrianglePrefixSum or its Lite form) and DiagonalPrefixSum at one center against a cell-by-cell scan.
template<typename T, template<typename> typename TS = TrianglePrefixSum> struct Shapes {
    vector<vector<T>> a;
    RhombusSum<T> rs; TS<T> ts; DiagonalPrefixSum<T> ds; TrianglePrefixSumSimple<T> tss;
    explicit Shapes(const vector<vector<T>> &g) : a(g), rs(g), ts(g), ds(g), tss(g) {}
    // [0] rhombus, [1] border, [2] pyramid, [3] inverted, [4..7] triangles (dx, dy) = (+,+), (+,-), (-,+), (-,-), [8] diagonal, [9] anti-diagonal.
    array<T, 10> brute(int x, int y, int r) const {
        array<T, 10> want; want.fill(T(0));
        for (int i = 0; i < int(a.size()); ++i) { for (int j = 0; j < int(a[i].size()); ++j) {
            lng di = i - lng(x), dj = j - lng(y), dist = abs(di) + abs(dj); const T &w = a[i][j];
            if (dist <= r) { want[0] += w; }
            if (dist == r) { want[1] += w; }
            if (abs(dj) <= di && di <= r) { want[2] += w; }
            if (abs(dj) <= -di && -di <= r) { want[3] += w; }
            for (int c = 0; c < 4; ++c) {
                lng s = c < 2 ? di : -di, t = c % 2 ? -dj : dj;
                if (s >= 0 && t >= 0 && s + t <= r) { want[4 + c] += w; }}
            if (di == dj && 0 <= di && di < r) { want[8] += w; }
            if (di == -dj && 0 <= di && di < r) { want[9] += w; }}}
        return want;}
    void check(int x, int y, int r) const {
        array<T, 10> want = brute(x, y, r);
        auto at = [&]() { return "(" + show(x) + "," + show(y) + "," + show(r) + ")"; };
        checkLazy(rs.sum(x, y, r), want[0], [&] { return "rhombus" + at(); });
        checkLazy(ts.rhombusSum(x, y, r), want[0], [&] { return "triangle rhombus" + at(); });
        checkLazy(tss.rhombusSum(x, y, r), want[0], [&] { return "simple rhombus" + at(); });
        checkLazy(tss.pyramidSum(x, y, r), want[2], [&] { return "simple pyramid" + at(); });
        checkLazy(tss.invertedPyramidSum(x, y, r), want[3], [&] { return "simple inverted pyramid" + at(); });
        checkLazy(ds.rhombusBorderSum(x, y, r), want[1], [&] { return "border" + at(); });
        checkLazy(ts.pyramidSum(x, y, r), want[2], [&] { return "pyramid" + at(); });
        checkLazy(ts.invertedPyramidSum(x, y, r), want[3], [&] { return "inverted pyramid" + at(); });
        for (int c = 0; c < 4; ++c) {
            int dx = c < 2 ? 1 : -1, dy = c % 2 ? -1 : 1;
            checkLazy(ts.triangleSum(x, y, r, dx, dy), want[4 + c], [&] { return "triangle" + show(dx) + show(dy) + at(); });
            checkLazy(tss.triangleSum(x, y, r, dx, dy), want[4 + c], [&] { return "simple triangle" + show(dx) + show(dy) + at(); });}
        checkLazy(ds.diagonalSum(x, y, r), want[8], [&] { return "diagonal" + at(); });
        checkLazy(ds.antiDiagonalSum(x, y, r), want[9], [&] { return "anti-diagonal" + at(); });}
};
template<typename T> vector<vector<T>> randomGrid(std::mt19937_64 &rng, int n, int m, auto value) {
    vector<vector<T>> a(n, vector<T>(m));
    for (auto &row : a) { for (auto &x : row) { x = value(rng); }}
    return a;}
template<template<typename> typename TS = TrianglePrefixSum> void shapeGrids() {
    history.clear(); std::mt19937_64 rng(seed + 17); int limit = mode == "quick" ? 4 : mode == "full" ? 6 : 7; lng queries = 0;
    for (int n = 0; n <= limit; ++n) { for (int m = 0; m <= limit; ++m) {
        auto g = randomGrid<lng>(rng, n, m, [](std::mt19937_64 &r) { return lng(r() % 2001) - 1000; });
        if (!m) { g.assign(n, {}); }
        context = "grid " + show(n) + "x" + show(m); Shapes<lng, TS> s(g); int pad = n + m + 2;
        // Every center from which a shape reaches the grid, and every radius up to past the grid's diameter.
        for (int x = -pad; x < n + pad; ++x) { for (int y = -pad; y < m + pad; ++y) { for (int r = 0; r <= n + m + 1; ++r) { s.check(x, y, r); ++queries; }}}}}
    cout << "PASS shape grids: " << queries << " centers and radii on every grid up to " << limit << "x" << limit << ", centers outside included\n";}
template<template<typename> typename TS = TrianglePrefixSum> void shapeExtremes() {
    history.clear(); std::mt19937_64 rng(seed + 19);
    vector<int> coords = {INT_MIN, INT_MIN + 1, -(1 << 30), -3, -1, 0, 1, 2, 4, 1 << 30, INT_MAX - 1, INT_MAX}, radii = {0, 1, 3, 1 << 30, INT_MAX - 1, INT_MAX};
    for (auto [n, m] : vector<pair<int, int>>{{0, 0}, {3, 0}, {1, 1}, {3, 5}, {5, 3}, {1, 7}}) {
        context = "extreme grid " + show(n) + "x" + show(m);
        Shapes<lng, TS> s(randomGrid<lng>(rng, n, m, [](std::mt19937_64 &r) { return lng(r() % 2001) - 1000; }));
        for (int x : coords) { for (int y : coords) { for (int r : radii) { s.check(x, y, r); }}}}
    // The scan itself: cell counts of each shape inside an all-ones grid.
    context = "ones"; Shapes<lng, TS> ones(vector<vector<lng>>(41, vector<lng>(41, 1)));
    for (lng r = 0; r <= 20; ++r) {
        lng tri = (r + 1) * (r + 2) / 2;
        checkEqual(ones.brute(20, 20, int(r)), array<lng, 10>{2 * r * r + 2 * r + 1, r ? 4 * r : 1, (r + 1) * (r + 1), (r + 1) * (r + 1), tri, tri, tri, tri, r, r}, "scan counts r=" + show(r));}
    // Every subset sum fits lng with cells of one sign at the per-cell bound, and with mixed signs; UBSan sees any intermediate overflow.
    for (int sign : {1, -1, 0}) {
        int n = 9, m = 11; lng big = LLONG_MAX / (n * m); vector<vector<lng>> g(n, vector<lng>(m));
        for (int i = 0; i < n; ++i) { for (int j = 0; j < m; ++j) { g[i][j] = sign ? sign * big : (i + j) % 2 ? big : -big; }}
        context = "overflow sign=" + show(sign); Shapes<lng, TS> s(g);
        for (int x = -3; x < n + 3; ++x) { for (int y = -3; y < m + 3; ++y) { for (int r = 0; r <= n + m; r += 2) { s.check(x, y, r); }}}}
    // Wrapping unsigned values: a group in which nothing cancels by accident.
    context = "ulng grid"; Shapes<ulng, TS> u(randomGrid<ulng>(rng, 6, 8, [](std::mt19937_64 &r) { return ulng(r()); }));
    for (int x = -15; x < 21; ++x) { for (int y = -15; y < 23; ++y) { for (int r = 0; r <= 15; ++r) { u.check(x, y, r); }}}
    cout << "PASS shape extremes: coordinates and radii up to INT_MIN and INT_MAX, subset sums at the lng bound, ulng wrap\n";}
template<template<typename> typename TS = TrianglePrefixSum> void shapeRandom() {
    history.clear(); std::mt19937_64 rng(seed + 23); int trials = mode == "quick" ? 6 : mode == "full" ? 40 : 160, queries = mode == "quick" ? 200 : 1000;
    for (int t = 0; t < trials; ++t) {
        int shape = t % 4, n = shape == 1 ? 1 : int(rng() % 40) + 1, m = shape == 2 ? 1 : int(rng() % 40) + 1;
        if (shape == 3) { n = int(rng() % 300) + 1; m = int(rng() % 3) + 1; }
        context = "random grid " + show(n) + "x" + show(m) + " trial=" + show(t);
        Shapes<lng, TS> s(randomGrid<lng>(rng, n, m, [](std::mt19937_64 &r) { return lng(r() % 2000000001) - 1000000000; }));
        for (int q = 0; q < queries; ++q) {
            int x = int(rng() % (2 * n + 20)) - n - 10, y = int(rng() % (2 * m + 20)) - m - 10, r = int(rng() % (n + m + 10));
            s.check(x, y, r);}}
    cout << "PASS shape random: " << trials << " grids up to 40x40, 1xm, nx1 and 300x3, " << queries << " queries each\n";}
void invalid(const string &name) {
    PrefixSum<lng> p(3); PrefixSum2D<lng> q(2, 3); DifferenceArray<lng> d(3); DifferenceArray2D<lng> e(2, 3);
    PrefixProduct<Sum<lng>> pp(vector<lng>{1, 2, 3}); PrefixSum3D<lng> q3(2, 2, 2); DifferenceArray3D<lng> e3(2, 2, 2);
    StepSum<lng> ss(vector<lng>{1, 2, 3, 4}, 2); PrefixSumND<lng> qn(vector<int>{2, 2, 2}); DifferenceArrayND<lng> en(vector<int>{2, 2, 2});
    if (name == "negative-size") { PrefixSum<lng> bad(-1); }
    else if (name == "oversize") { prefix_sum_detail::checkedSize(size_t(INT_MAX)); }
    else if (name == "negative-dimension") { DifferenceArray2D<lng> bad(0, -1); }
    else if (name == "ragged-prefix") { PrefixSum2D<lng> bad(vector<vector<lng>>{{1}, {}}); }
    else if (name == "ragged-difference") { DifferenceArray2D<lng> bad(vector<vector<lng>>{{}, {1}}); }
    else if (name == "prefix-negative") { p.prefixSum(-1); }
    else if (name == "prefix-end") { p.prefixSum(4); }
    else if (name == "range-reversed") { p.sum(2, 1); }
    else if (name == "range-end") { p.sum(0, 4); }
    else if (name == "2d-prefix") { q.prefixSum(2, 4); }
    else if (name == "2d-range") { q.sum(0, 2, 2, 1); }
    else if (name == "difference-negative") { d.add(-1, 2, 1); }
    else if (name == "difference-end") { d.add(0, 4, 1); }
    else if (name == "difference-reversed") { d.add(2, 1, 1); }
    else if (name == "2d-add-end") { e.add(0, 0, 3, 3, 1); }
    else if (name == "2d-add-reversed") { e.add(1, 0, 0, 3, 1); }
    else if (name == "arith-negative") { d.addArithmetic(-1, 2, 1, 1); }
    else if (name == "arith-end") { d.addArithmetic(0, 4, 1, 1); }
    else if (name == "arith-reversed") { d.addArithmetic(2, 1, 1, 1); }
    else if (name == "product-negative") { pp.prod(-1, 1); }
    else if (name == "product-end") { pp.prod(0, 4); }
    else if (name == "product-reversed") { pp.prod(2, 1); }
    else if (name == "3d-negative-dimension") { PrefixSum3D<lng> bad(0, -1, 0); }
    else if (name == "3d-oversize") { PrefixSum3D<lng> bad(1290, 1290, 1290); }
    else if (name == "3d-difference-negative") { DifferenceArray3D<lng> bad(0, 0, -1); }
    else if (name == "3d-difference-oversize") { DifferenceArray3D<lng> bad(1291, 1291, 1291); }
    else if (name == "3d-difference-flat-oversize") { DifferenceArray3D<int> bad(50000, 50000, 0); }
    else if (name == "step-zero") { StepSum<lng> bad(vector<lng>{1, 2}, 0); }
    else if (name == "step-class-end") { ss.sum(2, 0, 4); }
    else if (name == "step-class-past-end") { ss.sum(3, 0, 4); }
    else if (name == "difference-negative-size") { DifferenceArray<lng> bad(-1); }
    else if (name == "step-class-negative") { ss.sum(-1, 0, 4); }
    else if (name == "step-range-reversed") { ss.sum(0, 3, 2); }
    else if (name == "step-range-end") { ss.sum(1, 0, 5); }
    else if (name == "3d-ragged-plane") { PrefixSum3D<lng> bad(V3{{{1}}, {}}); }
    else if (name == "3d-ragged-row") { V3 a(1, vector<vector<lng>>(2, vector<lng>(1))); a[0][1].push_back(2); DifferenceArray3D<lng> bad(a); }
    else if (name == "3d-prefix") { q3.prefixSum(0, 0, 3); }
    else if (name == "3d-range-reversed") { q3.sum(0, 0, 2, 1, 1, 1); }
    else if (name == "3d-range-end") { q3.sum(0, 0, 0, 3, 1, 1); }
    else if (name == "3d-add-reversed") { e3.add(0, 1, 0, 1, 0, 1, 1); }
    else if (name == "3d-add-end") { e3.add(0, 0, 0, 1, 1, 3, 1); }
    else if (name == "difference-max-size") { DifferenceArray<bool> bad(INT_MAX); }
    else if (name == "2d-difference-max-rows") { DifferenceArray2D<bool> bad(INT_MAX, 0); }
    else if (name == "2d-difference-max-columns") { DifferenceArray2D<bool> bad(0, INT_MAX); }
    else if (name == "nd-negative-dimension") { PrefixSumND<lng> bad(vector<int>{2, -1}); }
    else if (name == "nd-difference-negative-dimension") { DifferenceArrayND<lng> bad(vector<int>{-1, 2}); }
    else if (name == "nd-oversize") { PrefixSumND<lng> bad(vector<int>{1, 1073741823}); }
    else if (name == "nd-oversize-ones") { PrefixSumND<lng> bad(vector<int>(31, 1)); }
    else if (name == "nd-difference-oversize") { DifferenceArrayND<lng> bad(vector<int>{2, 1073741824}); }
    else if (name == "nd-size-mismatch") { PrefixSumND<lng> bad(vector<lng>(5), vector<int>{2, 3}); }
    else if (name == "nd-difference-size-mismatch") { DifferenceArrayND<lng> bad(vector<lng>{1}, vector<int>{0, 2}); }
    else if (name == "nd-prefix-arity") { qn.prefixSum({0, 0}); }
    else if (name == "nd-prefix-negative") { qn.prefixSum({0, -1, 0}); }
    else if (name == "nd-prefix-end") { qn.prefixSum({0, 0, 3}); }
    else if (name == "nd-range-arity") { qn.sum({0, 0, 0}, {1, 1}); }
    else if (name == "nd-range-negative") { qn.sum({-1, 0, 0}, {1, 1, 1}); }
    else if (name == "nd-range-reversed") { qn.sum({0, 1, 0}, {1, 0, 1}); }
    else if (name == "nd-range-end") { qn.sum({0, 0, 0}, {1, 1, 3}); }
    else if (name == "nd-range-after-empty") { qn.sum({0, 0, 0}, {0, 1, 3}); }
    else if (name == "nd-add-arity") { en.add({0, 0}, {1, 1, 1}, 1); }
    else if (name == "nd-add-negative") { en.add({0, -1, 0}, {1, 1, 1}, 1); }
    else if (name == "nd-add-reversed") { en.add({0, 1, 0}, {1, 0, 1}, 1); }
    else if (name == "nd-add-end") { en.add({0, 0, 0}, {3, 1, 1}, 1); }
    else if (name == "nd-add-after-empty") { en.add({0, 1, 0}, {0, 0, 1}, 1); }
    else if (name == "simple-ragged") { TrianglePrefixSumSimple<lng> bad(vector<vector<lng>>{{1}, {}}); }
    else if (name == "simple-rhombus-radius") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).rhombusSum(0, 0, -1); }
    else if (name == "simple-triangle-radius") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, -1, 1, 1); }
    else if (name == "simple-triangle-dx") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, 1, 2, 1); }
    else if (name == "simple-triangle-dy") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, 1, 1, 0); }
    else if (name == "simple-pyramid-radius") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).pyramidSum(0, 0, -1); }
    else if (name == "simple-inverted-radius") { TrianglePrefixSumSimple<lng>(vector<vector<lng>>{{1}}).invertedPyramidSum(0, 0, -1); }
    else if (name == "triangle-rhombus-radius") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).rhombusSum(0, 0, -1); }
    // One row of INT_MAX packed bools (256 MiB) reaches the column bound before any table is allocated.
    else if (name == "rhombus-max-columns") { RhombusSum<bool> bad(vector<vector<bool>>(1, vector<bool>(INT_MAX))); }
    else if (name == "rhombus-rotated-size") { RhombusSum<bool> bad(vector<vector<bool>>(2, vector<bool>(INT_MAX - 1))); }
    else if (name == "except-range-negative") { PrefixSuffixProduct<Sum<lng>>({1, 2}).prodExcept(-1, 1); }
    else if (name == "except-range-reversed") { PrefixSuffixProduct<Sum<lng>>({1, 2}).prodExcept(2, 1); }
    else if (name == "except-range-end") { PrefixSuffixProduct<Sum<lng>>({1, 2}).prodExcept(0, 3); }
    else if (name == "prefix-prod-negative") { PrefixProduct<Sum<lng>>({1}).prefixProd(-1); }
    else if (name == "prefix-prod-end") { PrefixProduct<Sum<lng>>({1}).prefixProd(2); }
    else if (name == "online-add-read") { OnlineDifferenceArray<lng> d(3); d.get(1); d.add(1, 2, 1); }
    else if (name == "online-arith-read") { OnlineDifferenceArray<lng> d(3); d.get(1); d.addArithmetic(1, 2, 1, 1); }
    else if (name == "online-get-negative") { OnlineDifferenceArray<lng>(3).get(-1); }
    else if (name == "online-get-end") { OnlineDifferenceArray<lng>(3).get(3); }
    else if (name == "poly-negative-size") { PolynomialDifferenceArray<lng> bad(-1, 1); }
    else if (name == "poly-negative-degree") { PolynomialDifferenceArray<lng> bad(1, -1); }
    else if (name == "poly-degree-past") { PolynomialDifferenceArray<lng>(3, 1).addPolynomial(0, 1, 2, [](lng x) { return x * x; }); }
    else if (name == "poly-range-end") { PolynomialDifferenceArray<lng>(3, 1).addPolynomial(0, 4, 1, [](lng x) { return x; }); }
    else if (name == "poly-range-reversed") { PolynomialDifferenceArray<lng>(3, 1).addPolynomial(2, 1, 1, [](lng x) { return x; }); }
    else if (name == "binomial-degree-past") { PolynomialDifferenceArray<Field>(3, 1).addBinomial(0, 1, 2); }
    else if (name == "binomial-range-end") { PolynomialDifferenceArray<Field>(3, 1).addBinomial(0, 4, 1); }
    else if (name == "triangle-add-negative-dimension") { TriangleDifferenceArray<lng> bad(-1, 1); }
    else if (name == "triangle-add-negative") { TriangleDifferenceArray<lng>(3, 3).add(-1, 0, 1, 1); }
    else if (name == "triangle-add-radius") { TriangleDifferenceArray<lng>(3, 3).add(0, 0, -1, 1); }
    else if (name == "triangle-add-bottom") { TriangleDifferenceArray<lng>(3, 5).add(1, 0, 2, 1); }
    else if (name == "triangle-add-right") { TriangleDifferenceArray<lng>(5, 3).add(0, 1, 2, 1); }
    else if (name == "periodic-empty") { PeriodicPrefixSum<lng> bad(vector<lng>{}); }
    else if (name == "periodic-negative") { PeriodicPrefixSum<lng>({1}).sum(-1, 0); }
    else if (name == "periodic-reversed") { PeriodicPrefixSum<lng>({1}).sum(2, 1); }
    else if (name == "periodic-2d-empty") { PeriodicPrefixSum2D<lng> bad(vector<vector<lng>>(1)); }
    else if (name == "periodic-2d-negative") { PeriodicPrefixSum2D<lng>({{1}}).sum(0, -1, 1, 1); }
    else if (name == "periodic-2d-reversed") { PeriodicPrefixSum2D<lng>({{1}}).sum(2, 0, 1, 1); }
    else if (name == "subarray-negative") { SubarraySums<lng>({1}).sum(-1, 1); }
    else if (name == "subarray-reversed") { SubarraySums<lng>({1}).sum(1, 0); }
    else if (name == "subarray-end") { SubarraySums<lng>({1}).sum(0, 2); }
    else if (name == "push-full") { PrefixSum<bool> p; p.n = INT_MAX - 1; p.push(true); }
    else if (name == "product-push-full") { PrefixProduct<Mul<bool>> p; p.n = INT_MAX - 1; p.push(true); }
    else if (name == "poly-range-negative") { PolynomialDifferenceArray<lng>(3, 1).addPolynomial(-1, 1, 1, [](lng x) { return x; }); }
    else if (name == "poly-update-degree-negative") { PolynomialDifferenceArray<lng>(3, 1).addPolynomial(0, 1, -1, [](lng x) { return x; }); }
    else if (name == "binomial-range-negative") { PolynomialDifferenceArray<Field>(3, 1).addBinomial(-1, 1, 1); }
    else if (name == "binomial-range-reversed") { PolynomialDifferenceArray<Field>(3, 1).addBinomial(2, 1, 1); }
    else if (name == "binomial-degree-negative") { PolynomialDifferenceArray<Field>(3, 1).addBinomial(0, 1, -1); }
    else if (name == "binomial-integer") { PolynomialDifferenceArray<lng>(5, 2).addBinomial(0, 3, 2); }
    else if (name == "triangle-add-column-negative") { TriangleDifferenceArray<lng>(3, 3).add(0, -1, 1, 1); }
    else if (name == "periodic-2d-no-rows") { PeriodicPrefixSum2D<lng> bad(vector<vector<lng>>{}); }
    else if (name == "periodic-2d-row-negative") { PeriodicPrefixSum2D<lng>({{1}}).sum(-1, 0, 1, 1); }
    else if (name == "periodic-2d-column-reversed") { PeriodicPrefixSum2D<lng>({{1}}).sum(0, 2, 1, 1); }
    else if (name == "except-self-max-size") { PrefixProductCompanion::productsExceptSelf<Mul<bool>>(vector<bool>(INT_MAX)); }
    else if (name == "diagonal-max-columns") { DiagonalPrefixSum<bool> bad(vector<vector<bool>>(1, vector<bool>(INT_MAX))); }
    else if (name == "simple-max-columns") { TrianglePrefixSumSimple<bool> bad(vector<vector<bool>>(1, vector<bool>(INT_MAX))); }
    else if (name == "rhombus-ragged") { RhombusSum<lng> bad(vector<vector<lng>>{{1, 2}, {3}}); }
    else if (name == "rhombus-radius") { RhombusSum<lng>(vector<vector<lng>>{{1}}).sum(0, 0, -1); }
    else if (name == "diagonal-ragged") { DiagonalPrefixSum<lng> bad(vector<vector<lng>>{{1}, {2, 3}}); }
    else if (name == "diagonal-length") { DiagonalPrefixSum<lng>(vector<vector<lng>>{{1}}).diagonalSum(0, 0, -1); }
    else if (name == "antidiagonal-length") { DiagonalPrefixSum<lng>(vector<vector<lng>>{{1}}).antiDiagonalSum(0, 0, -1); }
    else if (name == "border-radius") { DiagonalPrefixSum<lng>(vector<vector<lng>>{{1}}).rhombusBorderSum(0, 0, -1); }
    else if (name == "triangle-ragged") { TrianglePrefixSum<lng> bad(vector<vector<lng>>{{1, 2}, {}}); }
    else if (name == "triangle-radius") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, -1, 1, 1); }
    else if (name == "triangle-dx") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, 1, 0, 1); }
    else if (name == "triangle-dy") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).triangleSum(0, 0, 1, -1, 2); }
    else if (name == "pyramid-radius") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).pyramidSum(0, 0, -1); }
    else if (name == "inverted-radius") { TrianglePrefixSum<lng>(vector<vector<lng>>{{1}}).invertedPyramidSum(0, 0, -1); }
    else if (name == "lite-triangle-ragged") { TrianglePrefixSumLite<lng> bad(vector<vector<lng>>{{1, 2}, {}}); }
    else { throw std::runtime_error("unknown invalid probe " + name); }
    throw std::runtime_error("invalid precondition survived");}
// The Lite form through the shape groups, and its hook against the full type's.
void lite() {
    shapeGrids<TrianglePrefixSumLite>(); shapeExtremes<TrianglePrefixSumLite>(); shapeRandom<TrianglePrefixSumLite>();
    context = "Lite printing"; history.clear();
    using G = vector<vector<lng>>;
    for (const G &g : {G{{1, 2, 3}, {4, 5, 6}}, G(2), G()}) {
        checkEqual(viewOf(TrianglePrefixSumLite<lng>(g)), viewOf(TrianglePrefixSum<lng>(g)), "Lite debugView as TrianglePrefixSum " + show(g));}
    checkEqual(viewOf(TrianglePrefixSumLite<lng>(G{{1, 2, 3}, {4, 5, 6}})), string("{{1, 2, 3}, {4, 5, 6}}\n"), "Lite debugView");
    checkEqual(viewOf(TrianglePrefixSumLite<lng>(G())), string("{}\n"), "Lite empty debugView");
    cout << "PASS Lite TrianglePrefixSum: the shape groups above, debugView of a 2 x 3, a 2 x 0 and an empty grid\n";}
void printing() {
    context = "printing"; history.clear();
    auto both = [](const auto &x, const string &text, const string &view, const string &op) {
        checkEqual(printOf(x), text, op + " <<"); checkEqual(viewOf(x), view, op + " debugView");};
    using G = vector<vector<lng>>;
    G g = {{1, 2, 3}, {4, 5, 6}};
    string grid = "1 2 3\n4 5 6", gridView = "{{1, 2, 3}, {4, 5, 6}}\n";
    both(PrefixSum<lng>{3, -1, 4}, "3 -1 4", "{3, -1, 4}\n", "PrefixSum"); both(PrefixSum<lng>(), "", "{}\n", "PrefixSum empty");
    both(PrefixSum2D<lng>(g), grid, gridView, "PrefixSum2D"); both(PrefixSum2D<lng>(2, 0), "\n", "{{}, {}}\n", "PrefixSum2D 2x0");
    DifferenceArray<lng> d(3); d.add(0, 2, 5); d.addArithmetic(1, 3, 1, 2);
    both(d, "5 6 3", "{5, 6, 3}\n", "DifferenceArray");
    DifferenceArray2D<lng> d2(2, 2); d2.add(0, 0, 2, 1, 7);
    both(d2, "7 0\n7 0", "{{7, 0}, {7, 0}}\n", "DifferenceArray2D");
    both(PrefixProduct<Sum<lng>>({2, 5}), "2 5", "{2, 5}\n", "PrefixProduct"); both(PrefixProduct<Sum<lng>>(), "", "{}\n", "PrefixProduct empty");
    both(PrefixSum3D<lng>(vector<G>{{{1, 2}}, {{3, 4}}}), "1 2\n\n3 4", "{{{1, 2}}, {{3, 4}}}\n", "PrefixSum3D");
    DifferenceArray3D<lng> d3(2, 1, 1); d3.add(0, 0, 0, 2, 1, 1, 9);
    both(d3, "9\n\n9", "{{{9}}, {{9}}}\n", "DifferenceArray3D");
    both(PrefixSumND<lng>({1, 2, 3, 4, 5, 6}, {2, 3}), "1 2 3 4 5 6", "shape: {2, 3}\ncells: {1, 2, 3, 4, 5, 6}\n", "PrefixSumND");
    both(PrefixSumND<lng>(), "0", "shape: {}\ncells: {0}\n", "PrefixSumND k=0");
    both(PrefixSumND<lng>({0, 2}), "", "shape: {0, 2}\ncells: {}\n", "PrefixSumND empty axis");
    DifferenceArrayND<lng> dn({2, 2}); dn.add({0, 1}, {2, 2}, 4);
    both(dn, "0 4 0 4", "shape: {2, 2}\ncells: {0, 4, 0, 4}\n", "DifferenceArrayND");
    both(StepSum<lng>({1, 2, 3, 4, 5}, 2), "1 2 3 4 5", "{1, 2, 3, 4, 5}\n", "StepSum"); both(StepSum<lng>({}, 3), "", "{}\n", "StepSum empty");
    both(RhombusSum<lng>(g), grid, gridView, "RhombusSum"); both(RhombusSum<lng>(), "", "{}\n", "RhombusSum empty");
    both(DiagonalPrefixSum<lng>(g), grid, gridView, "DiagonalPrefixSum");
    both(TrianglePrefixSum<lng>(g), grid, gridView, "TrianglePrefixSum");
    both(TrianglePrefixSumSimple<lng>(g), grid, gridView, "TrianglePrefixSumSimple");
    // The empty value of every type the lines above print only nonempty.
    both(PrefixSum2D<lng>(), "", "{}\n", "PrefixSum2D empty"); both(DifferenceArray<lng>(), "", "{}\n", "DifferenceArray empty");
    both(DifferenceArray2D<lng>(), "", "{}\n", "DifferenceArray2D empty"); both(PrefixSum3D<lng>(), "", "{}\n", "PrefixSum3D empty");
    both(DifferenceArray3D<lng>(), "", "{}\n", "DifferenceArray3D empty");
    both(DifferenceArrayND<lng>(), "0", "shape: {}\ncells: {0}\n", "DifferenceArrayND k=0");
    both(DifferenceArrayND<lng>({0, 2}), "", "shape: {0, 2}\ncells: {}\n", "DifferenceArrayND empty axis");
    both(DiagonalPrefixSum<lng>(), "", "{}\n", "DiagonalPrefixSum empty"); both(TrianglePrefixSum<lng>(), "", "{}\n", "TrianglePrefixSum empty");
    both(TrianglePrefixSumSimple<lng>(), "", "{}\n", "TrianglePrefixSumSimple empty");
    PrefixSuffixProduct<Sum<lng>> ps({2, 3}); both(ps, "0 2 5\n5 3 0", "prefix: {0, 2, 5}\nsuffix: {5, 3, 0}\n", "PrefixSuffixProduct");
    both(PrefixSuffixProduct<Sum<lng>>(), "0\n0", "prefix: {0}\nsuffix: {0}\n", "PrefixSuffixProduct empty");
    OnlineDifferenceArray<lng> on(3); on.add(0, 2, 5); on.get(0); both(on, "5 5 0", "{5, 5, 0}\n", "OnlineDifferenceArray"); both(OnlineDifferenceArray<lng>(), "", "{}\n", "OnlineDifferenceArray empty");
    PolynomialDifferenceArray<lng> pd(3, 2); pd.addPolynomial(0, 3, 2, [](lng x) { return x * x; });
    both(pd, "0 1 4", "{0, 1, 4}\n", "PolynomialDifferenceArray"); both(PolynomialDifferenceArray<lng>(), "", "{}\n", "PolynomialDifferenceArray empty");
    TriangleDifferenceArray<lng> td(2, 3); td.add(0, 1, 1, 4);
    both(td, "0 4 0\n0 4 4", "{{0, 4, 0}, {0, 4, 4}}\n", "TriangleDifferenceArray"); both(TriangleDifferenceArray<lng>(), "", "{}\n", "TriangleDifferenceArray empty");
    both(PeriodicPrefixSum<lng>({1, 2}), "1 2", "{1, 2}\n", "PeriodicPrefixSum");
    both(PeriodicPrefixSum2D<lng>(g), grid, gridView, "PeriodicPrefixSum2D");
    both(SubarraySums<lng>({3, -1}), "3 -1", "{3, -1}\n", "SubarraySums"); both(SubarraySums<lng>(), "", "{}\n", "SubarraySums empty");
    cout << "PASS prefix_sum printing\n";}
int main(int argc, char **argv) {
    try {
        string probe;
        for (int i = 1; i < argc; ++i) {
            string a = argv[i]; if (i + 1 == argc) { return 2; }
            if (a == "--seed") { seed = std::stoull(argv[++i]); }
            else if (a == "--mode") { mode = argv[++i]; }
            else if (a == "--invalid") { probe = argv[++i]; }
            else { return 2; }}
        if (!probe.empty()) { invalid(probe); }
        if (mode != "quick" && mode != "full" && mode != "stress") { return 2; }
        cout << "prefix_sum seed=" << seed << " mode=" << mode << '\n';
        arrays(); matrices(); randomized(); boundaries();
        arithmeticHistories(); arithmeticRandom(); arithmeticBoundaries(); products(); exceptSelf(); pushes(); exceptRange(); online();
        polynomials(); triangles(); periodics(); subarraySums(); boxes(); randomBoxes(); boxBoundaries();
        ndShapes(); ndHistories(); ndRandom(); ndBoundaries(); stepSums(); shapeGrids(); shapeExtremes(); shapeRandom(); printing(); lite();
        cout << "PASS prefix_sum checks=" << checks << '\n';} catch (const std::exception &e) {
        cerr << "FAIL prefix_sum seed=" << seed << " mode=" << mode << ' ' << e.what() << '\n'; return 1;}}
