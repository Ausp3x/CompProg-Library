#pragma once
#include "../01-Core/01-template.hpp"


// --- POINT TYPE ---

// T: O(1); M: O(1)
// D: T int, lng, lll or floating, sums and products of two coordinates fit T
template<typename T> struct PLite {
    T x, y;
    PLite operator+(PLite p) const { return {x + p.x, y + p.y}; }
    PLite operator-(PLite p) const { return {x - p.x, y - p.y}; }
    PLite operator*(T k) const { return {x * k, y * k}; }
    PLite operator/(T k) const { return {x / k, y / k}; }
    bool operator==(const PLite &) const = default;
    bool operator<(PLite p) const { return x != p.x ? x < p.x : y < p.y; }
    T dot(PLite p) const { return x * p.x + y * p.y; }
    T cross(PLite p) const { return x * p.y - y * p.x; }
    template<typename O> friend void debugView(const PLite &p, O &out) { out("x", p.x); out("y", p.y); }
};


// --- CONVEX POLYGONS ---

// D: b, d > 0; R: a / b < c / d, exact
template<typename U> bool ratioLessLite(U a, U b, U c, U d) {
    for (bool flip = false;; flip = !flip) {
        U q = a / b, r = c / d;
        if (q != r) { return flip ? q > r : q < r; }
        a %= b; c %= d;
        if (!a || !c) { return flip ? a > c : a < c; }
        swap(a, b); swap(c, d);}}

// R: {area, perimeter, counterclockwise corners} of the box over [l, r] along e and [0, v] along perp(e) from o
template<typename T>
tuple<long double, long double, array<PLite<long double>, 4>> caliperBoxLite(PLite<T> o, PLite<T> e, T l, T r, T v) {
    using F = long double;
    PLite<F> a{F(e.x), F(e.y)}, b{-a.y, a.x}, s{F(o.x), F(o.y)};
    F d = F(e.dot(e)), h = F(v), u = F(r - l);
    array<PLite<F>, 4> c;
    for (int k = 0; k < 4; ++k) { c[k] = s + a * (F(k == 1 || k == 2 ? r : l) / d) + b * ((k >= 2 ? h : 0) / d); }
    return {u * h / d, 2 * (u + h) / std::sqrt(d), c};}

// S: O(n); Q: O(n); M: O(n)
// D: integral T, its unsigned type holding products of four coordinates, h strictly convex counterclockwise, any start
template<typename T> struct ConvexCalipersLite {
    using P = PLite<T>; using U = std::make_unsigned_t<T>;
    vector<P> p, e;
    vector<int> opposite;
    vector<T> width;
    int n;

    explicit ConvexCalipersLite(const vector<P> &h) : p(h), n(int(h.size())) {
        if (n < 3) { return; }
        for (int i = 0; i < n; ++i) { e.push_back(p[(i + 1) % n] - p[i]); }
        int j = 0;
        for (int k = 1; k < n; ++k) { if (e[0].cross(p[k] - p[0]) > e[0].cross(p[j] - p[0])) { j = k; } }
        for (int i = 0; i < n; ++i) {
            while (e[i].cross(p[(j + 1) % n] - p[i]) > e[i].cross(p[j] - p[i])) { j = (j + 1) % n; }
            opposite.push_back(j); width.push_back(e[i].cross(p[j] - p[i]));}}

    vector<pair<int, int>> antipodalPairs() const {
        if (n < 3) { return n == 2 ? vector<pair<int, int>>{{0, 1}} : vector<pair<int, int>>{}; }
        vector<pair<int, int>> res;
        for (int i = 0; i < n; ++i) {
            int j = opposite[(i + n - 1) % n], last = opposite[i];
            for (;; j = (j + 1) % n) { if (i < j) { res.emplace_back(i, j); } if (j == last) { break; } }
            j = (last + 1) % n;
            if (e[i].cross(p[j] - p[i]) == width[i] && i < j) { res.emplace_back(i, j); }}
        return res;}
    // R: {i, j, squared distance} of the farthest pair, lexicographically smallest, {-1, -1, 0} when empty
    tuple<int, int, T> diameter() const {
        tuple<int, int, T> res{n ? 0 : -1, n ? 0 : -1, 0};
        for (auto [i, j] : antipodalPairs()) {
            T d = (p[i] - p[j]).dot(p[i] - p[j]);
            if (d > std::get<2>(res) || (d == std::get<2>(res) && pair{i, j} < pair{std::get<0>(res), std::get<1>(res)})) { res = {i, j, d}; }}
        return res;}
    // R: {width, its edge, the opposite vertex}, {0, 0, 1} for two points, {0, 0, 0} for one, {0, -1, -1} for none
    tuple<long double, int, int> minimumWidthApprox() const {
        if (n < 3) { return {0, n ? 0 : -1, n > 1 ? 1 : n - 1}; }
        int b = 0;
        for (int i = 1; i < n; ++i) {
            if (ratioLessLite(U(width[i]) * U(width[i]), U(e[i].dot(e[i])), U(width[b]) * U(width[b]), U(e[b].dot(e[b])))) { b = i; }}
        return {static_cast<long double>(width[b]) / std::sqrt(static_cast<long double>(e[b].dot(e[b]))), b, opposite[b]};}
    // D: n >= 3; R: the box of caliperBoxLite with a side on a hull edge, least in perimeter or else in area
    auto minimumRectangleApprox(bool perimeter) const {
        assert(n >= 3);
        int lo = 0, hi = 0, b = -1; T l = 0, r = 0; U num = 0, den = 1;
        for (int j = 1; j < n; ++j) { if (e[0].dot(p[j]) < e[0].dot(p[lo])) { lo = j; } }
        for (int i = 0; i < n; ++i) {
            while (e[i].dot(p[(lo + 1) % n]) < e[i].dot(p[lo])) { lo = (lo + 1) % n; }
            while (e[i].dot(p[(hi + 1) % n]) > e[i].dot(p[hi])) { hi = (hi + 1) % n; }
            T u = e[i].dot(p[hi] - p[lo]), v = width[i];
            U a = perimeter ? U(u + v) * U(u + v) : U(u) * U(v), d = U(e[i].dot(e[i]));
            if (b == -1 || ratioLessLite(a, d, num, den)) {
                b = i; num = a; den = d; l = e[i].dot(p[lo] - p[i]); r = e[i].dot(p[hi] - p[i]);}}
        return caliperBoxLite(p[b], e[b], l, r, width[b]);}

    template<typename O> friend void debugView(const ConvexCalipersLite &c, O &out) {
        out("p", c.p); out("opposite", c.opposite); out("width", c.width);}
};

// D: p as ConvexCalipersLite, n >= 3; R: ConvexCalipersLite(p).minimumRectangleApprox(perimeter)
template<typename T> auto rectangleQuadraticLite(const vector<PLite<T>> &p, bool perimeter) {
    using U = std::make_unsigned_t<T>;
    int n = int(p.size()), b = -1; T l = 0, r = 0, w = 0; U num = 0, den = 1;
    assert(n >= 3);
    for (int i = 0; i < n; ++i) {
        PLite<T> e = p[(i + 1) % n] - p[i]; T lo = 0, hi = 0, v = 0;
        for (auto q : p) { lo = min(lo, e.dot(q - p[i])); hi = max(hi, e.dot(q - p[i])); v = max(v, e.cross(q - p[i])); }
        U a = perimeter ? U(hi - lo + v) * U(hi - lo + v) : U(hi - lo) * U(v), d = U(e.dot(e));
        if (b == -1 || ratioLessLite(a, d, num, den)) { b = i; num = a; den = d; l = lo; r = hi; w = v; }}
    return caliperBoxLite(p[b], p[(b + 1) % n] - p[b], l, r, w);}

// T: O(n^2); M: O(1)
// D: as rectangleQuadraticLite; R: ConvexCalipersLite(h).minimumRectangleApprox(false)
template<typename T> auto minimumAreaRectangleApproxQuadraticLite(const vector<PLite<T>> &h) {
    return rectangleQuadraticLite(h, false);}

// T: O(n^2); M: O(1)
// D: as rectangleQuadraticLite; R: ConvexCalipersLite(h).minimumRectangleApprox(true)
template<typename T> auto minimumPerimeterRectangleApproxQuadraticLite(const vector<PLite<T>> &h) {
    return rectangleQuadraticLite(h, true);}


// --- FARTHEST PAIRS ---

// T: O(n * log(n)); M: O(n)
// D: integral T; R: {i, j, squared distance} of the farthest pair, lexicographically smallest, i < j for n >= 2
template<typename T> tuple<int, int, T> farthestPairLite(const vector<PLite<T>> &p) {
    int n = int(p.size()), m = 0;
    if (n < 2) { return {n - 1, n - 1, 0}; }
    vector<int> id(n), h(n + 1);
    iota(id.begin(), id.end(), 0);
    sort(id.begin(), id.end(), [&](int a, int b) { return p[a] < p[b] || (p[a] == p[b] && a < b); });
    id.erase(unique(id.begin(), id.end(), [&](int a, int b) { return p[a] == p[b]; }), id.end());
    for (int s = 0, it = 0; it < 2; ++it, s = --m, reverse(id.begin(), id.end())) {
        for (int i : id) {
            while (m >= s + 2 && (p[h[m - 1]] - p[h[m - 2]]).cross(p[i] - p[h[m - 2]]) <= 0) { --m; }
            h[m++] = i;}}
    tuple<int, int, T> res{0, 1, (p[1] - p[0]).dot(p[1] - p[0])};
    auto see = [&](int a, int b) {
        auto [x, y] = std::minmax(h[a % m], h[b % m]);
        T d = (p[x] - p[y]).dot(p[x] - p[y]);
        if (d > std::get<2>(res) || (d == std::get<2>(res) && pair{x, y} < pair{std::get<0>(res), std::get<1>(res)})) { res = {x, y, d}; }};
    auto edge = [&](int i) { return p[h[(i + 1) % m]] - p[h[i % m]]; };
    for (int i = 0, j = 1; m > 1 && i < m; ++i) {
        while (edge(i).cross(edge(j)) > 0) { ++j; }
        see(i, j); see(i + 1, j);
        if (edge(i).cross(edge(j)) == 0) { see(i, j + 1); see(i + 1, j + 1); }}
    return res;}

// T: O(n^2); M: O(1)
// D: integral T; R: as farthestPairLite
template<typename T> tuple<int, int, T> farthestPairNaiveLite(const vector<PLite<T>> &p) {
    int n = int(p.size());
    if (n < 2) { return {n - 1, n - 1, 0}; }
    tuple<int, int, T> res{0, 1, (p[1] - p[0]).dot(p[1] - p[0])};
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            T d = (p[i] - p[j]).dot(p[i] - p[j]);
            if (d > std::get<2>(res)) { res = {i, j, d}; }}}
    return res;}
