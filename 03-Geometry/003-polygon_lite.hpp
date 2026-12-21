#pragma once
#include "../01-Core/01-template.hpp"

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

// T: O(n); M: O(1)
// D: products of three coordinates fit T; R: {2 * signed area, 6 * signed first moment in x, the same in y}
template<typename T> array<T, 3> polygonMomentsLite(const vector<PLite<T>> &p) {
    int n = int(p.size()); array<T, 3> m{};
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[i + 1 == n ? 0 : i + 1]; T c = a.cross(b);
        m[0] += c; m[1] += (a.x + b.x) * c; m[2] += (a.y + b.y) * c;}
    return m;}
// T: O(n + r); M: O(1)
// D: as the ring form, n vertices, r rings, outer counterclockwise, holes clockwise
template<typename T> array<T, 3> polygonMomentsLite(const vector<vector<PLite<T>>> &rings) {
    array<T, 3> m{};
    for (const auto &p : rings) {
        auto s = polygonMomentsLite(p);
        for (int k = 0; k < 3; ++k) { m[k] += s[k]; }}
    return m;}

// T: O(n + r + log(n * C^3)); M: O(1)
// D: as polygonMomentsLite, integral T, C = max(1, abs(coordinate)); R: {x, y, d}, d > 0, reduced; N: d = 0
template<typename Poly> auto centroidExactLite(const Poly &p) {
    auto [a, x, y] = polygonMomentsLite(p);
    decltype(a) d = 3 * a, g = gcd(gcd(x, y), d);
    if (d == 0) { return array{d, d, d}; }
    if (d < 0) { g = -g; }
    return array{x / g, y / g, d / g};}
// T: O(n + r); M: O(1)
// D: as polygonMomentsLite; E: out = the centroid; N: false for zero area, out unchanged
template<typename Poly> bool centroidApproxLite(const Poly &p, PLite<long double> &out) {
    auto [a, x, y] = polygonMomentsLite(p);
    if (a == 0) { return false; }
    long double d = 3 * static_cast<long double>(a);
    out = {static_cast<long double>(x) / d, static_cast<long double>(y) / d};
    return true;}

// T: O(n); M: O(1)
// R: {the nonzero winding of q, whether q is on the ring}, the winding 0 when on it
template<typename T> pair<int, bool> polygonWindingLite(const vector<PLite<T>> &p, PLite<T> q) {
    int n = int(p.size()), w = 0;
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[i + 1 == n ? 0 : i + 1]; T s = (b - a).cross(q - a);
        if (s == 0 && min(a.x, b.x) <= q.x && q.x <= max(a.x, b.x) && min(a.y, b.y) <= q.y && q.y <= max(a.y, b.y)) { return {0, true}; }
        w += (a.y <= q.y && q.y < b.y && s > 0) - (b.y <= q.y && q.y < a.y && s < 0);}
    return {w, false};}
// T: O(n + r); M: O(1)
// D: n vertices, r rings; R: as the ring form, the windings summed, on any ring
template<typename T> pair<int, bool> polygonWindingLite(const vector<vector<PLite<T>>> &rings, PLite<T> q) {
    int w = 0;
    for (const auto &p : rings) {
        auto [s, on] = polygonWindingLite(p, q);
        if (on) { return {0, true}; }
        w += s;}
    return {w, false};}
// T: O(n + r); M: O(1)
// D: n vertices, r rings, r = 1 for a ring; R: 0 outside, 1 on the boundary, 2 inside by nonzero winding
template<typename Poly, typename T> int polygonContainsLite(const Poly &p, PLite<T> q) {
    auto [w, on] = polygonWindingLite(p, q);
    return on ? 1 : w ? 2 : 0;}

// T: O(n); M: O(1)
// R: the closed-walk length, twice the distance for two points
template<typename T> long double polygonPerimeterLite(const vector<PLite<T>> &p) {
    int n = int(p.size()); long double s = 0;
    for (int i = 0; i < n; ++i) {
        auto d = p[i + 1 == n ? 0 : i + 1] - p[i];
        s += std::hypot(static_cast<long double>(d.x), static_cast<long double>(d.y));}
    return s;}
// T: O(n + r); M: O(1)
// D: n vertices, r rings; R: the sum of the closed-walk lengths, holes included
template<typename T> long double polygonPerimeterLite(const vector<vector<PLite<T>>> &rings) {
    long double s = 0;
    for (const auto &p : rings) { s += polygonPerimeterLite(p); }
    return s;}

// T: O(n); M: O(1)
// D: a simple ring, either orientation; R: whether convex, forward collinear vertices allowed when not strict
template<typename T> bool polygonConvexLite(const vector<PLite<T>> &p, bool strict = true) {
    int n = int(p.size()), sign = 0;
    if (n < 3) { return false; }
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[(i + 1) % n], c = p[(i + 2) % n];
        T x = (b - a).cross(c - a); int s = (x > 0) - (x < 0);
        if (a == b || (s ? sign && sign != s : strict || (b - a).dot(c - b) <= 0)) { return false; }
        if (s) { sign = s; }}
    return sign != 0;}

// T: O(n * log(C) + r); M: O(1)
// D: integral T, C = max coordinate difference, r rings, holes wound opposite; R: the interior lattice points
template<typename T> T latticeInteriorLite(const vector<vector<PLite<T>>> &rings) {
    T a = 0, b = 0;
    for (const auto &p : rings) {
        for (int i = 0, n = int(p.size()); i < n; ++i) {
            auto u = p[i], v = p[i + 1 == n ? 0 : i + 1];
            a += u.cross(v); b += gcd(v.x - u.x, v.y - u.y);}}
    return (abs(a) - b) / 2 + 2 - T(rings.size());}
// T: as latticeInteriorLite; M: O(1)
// D: integral T, a simple ring of nonzero area
template<typename T> T latticeInteriorLite(const vector<PLite<T>> &p) {
    return latticeInteriorLite(vector<vector<PLite<T>>>{p});}

// T: O(n); M: O(n)
// D: a != b; R: p cut to the closed left half-plane of a -> b, at most 2 * n vertices
template<typename T> vector<PLite<long double>> polygonCutApproxLite(const vector<PLite<T>> &p, PLite<T> a, PLite<T> b) {
    using D = PLite<long double>;
    auto f = [](PLite<T> q) { return D{static_cast<long double>(q.x), static_cast<long double>(q.y)}; };
    auto o = [&](PLite<T> c) { T v = (b - a).cross(c - a); return (v > 0) - (v < 0); };
    int n = int(p.size()); vector<D> res; D s = f(a), u = f(b) - s;
    for (int i = 0; i < n; ++i) {
        auto c = p[i], d = p[i + 1 == n ? 0 : i + 1]; int x = o(c), y = o(d);
        D q = f(c), v = f(d) - q;
        if (x >= 0) { res.push_back(q); }
        if (x * y < 0) { res.push_back(q + v * (u.cross(s - q) / u.cross(v))); }}
    return res;}

// T: O(n * log(n) + H + sum(k * log(k))); M: O(n + out)
// D: integral T, H rows, k edges per row, simple disjoint rings, products of 3 coordinates fit T; R: {y, x1, x2} runs
template<typename T> vector<array<T, 3>> rasterizePolygonLite(const vector<vector<PLite<T>>> &rings, bool boundary = true) {
    using P = PLite<T>;
    vector<pair<P, P>> e, act;
    for (const auto &p : rings) {
        for (int i = 0, n = int(p.size()); i < n; ++i) {
            P a = p[i], b = p[i + 1 == n ? 0 : i + 1];
            if (a.y != b.y) { e.push_back(a.y < b.y ? pair{a, b} : pair{b, a}); }}}
    sort(e.begin(), e.end(), [](const auto &s, const auto &t) { return s.first.y < t.first.y; });
    auto fdiv = [](T a, T b) { return a / b - (a % b < 0); };
    auto spans = [&](T y, bool up) {
        vector<pair<T, T>> c, r;
        for (auto [a, b] : act) {
            if (up ? y < b.y : a.y < y) { c.push_back({a.x * (b.y - a.y) + (y - a.y) * (b.x - a.x), b.y - a.y}); }}
        sort(c.begin(), c.end(), [](auto s, auto t) { return s.first * t.second < t.first * s.second; });
        for (int i = 0; i + 1 < int(c.size()); i += 2) {
            auto [p, q] = c[i]; auto [u, v] = c[i + 1];
            T l = boundary ? -fdiv(-p, q) : fdiv(p, q) + 1, h = boundary ? fdiv(u, v) : -fdiv(-u, v) - 1;
            if (l <= h) { r.push_back({l, h}); }}
        return r;};
    vector<array<T, 3>> res; int k = 0;
    for (T y = e.empty() ? 0 : e[0].first.y; k < int(e.size()) || !act.empty(); ++y) {
        for (; k < int(e.size()) && e[k].first.y <= y; ++k) { act.push_back(e[k]); }
        std::erase_if(act, [y](const auto &s) { return s.second.y < y; });
        auto u = spans(y, true), d = spans(y, false), m = u;
        if (boundary) { m.insert(m.end(), d.begin(), d.end()); sort(m.begin(), m.end()); }
        else {
            m.clear();
            for (int i = 0, j = 0; i < int(u.size()) && j < int(d.size()); (u[i].second < d[j].second ? i : j) += 1) {
                T l = max(u[i].first, d[j].first), h = min(u[i].second, d[j].second);
                if (l <= h) { m.push_back({l, h}); }}}
        for (auto [l, h] : m) {
            if (!res.empty() && res.back()[0] == y && l <= res.back()[2] + 1) { res.back()[2] = max(res.back()[2], h); }
            else { res.push_back({y, l, h}); }}}
    return res;}
// T: as rasterizePolygonLite; M: O(n + out)
template<typename T> vector<array<T, 3>> rasterizePolygonLite(const vector<PLite<T>> &p, bool boundary = true) {
    return rasterizePolygonLite(vector<vector<PLite<T>>>{p}, boundary);}
// T: O(X * Y * n); M: O(out)
// D: as rasterizePolygonLite, X * Y the bounding box; R: as rasterizePolygonLite
template<typename T> vector<array<T, 3>> rasterizePolygonNaiveLite(const vector<vector<PLite<T>>> &rings, bool boundary = true) {
    T x0 = std::numeric_limits<T>::max(), x1 = std::numeric_limits<T>::min(), y0 = x0, y1 = x1;
    for (const auto &p : rings) {
        for (auto q : p) { x0 = min(x0, q.x); x1 = max(x1, q.x); y0 = min(y0, q.y); y1 = max(y1, q.y); }}
    vector<array<T, 3>> res;
    for (T y = y0; y <= y1; ++y) {
        for (T x = x0; x <= x1; ++x) {
            auto [w, on] = polygonWindingLite(rings, PLite<T>{x, y});
            if (!(on ? boundary : w % 2 != 0)) { continue; }
            if (!res.empty() && res.back()[0] == y && res.back()[2] == x - 1) { ++res.back()[2]; }
            else { res.push_back({y, x, x}); }}}
    return res;}
// T: as rasterizePolygonNaiveLite; M: O(out)
template<typename T> vector<array<T, 3>> rasterizePolygonNaiveLite(const vector<PLite<T>> &p, bool boundary = true) {
    return rasterizePolygonNaiveLite(vector<vector<PLite<T>>>{p}, boundary);}
