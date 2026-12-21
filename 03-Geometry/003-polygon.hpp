#pragma once
#include "../01-Core/01-template.hpp"
#include "../05-Mathematics/001-mod_arithmetic.hpp"
#include "001-point.hpp"
#include "002-line_segment.hpp"

namespace polygon_detail {
    // R: whether both coordinates of q lie in [-10^9, 10^9], compared in T
    template<typename T> constexpr bool bounded(Point2<T> q) {
        return -1000000000 <= q.x && q.x <= 1000000000 && -1000000000 <= q.y && q.y <= 1000000000;}
} // namespace polygon_detail

// T: O(1); M: O(1)
template<typename T> struct PolygonMoments {
    using W = geometry_detail::Wide<T>;
    // area2 = 2 * signed area; x6, y6 = 6 * the signed first moments
    W area2{}, x6{}, y6{};
    PolygonMoments &operator+=(const PolygonMoments &m) {
        area2 += m.area2; x6 += m.x6; y6 += m.y6;
        return *this;}
    friend ostream &operator<<(ostream &os, const PolygonMoments &m) requires requires(W v) { os << v; } {
        return os << m.area2 << ' ' << m.x6 << ' ' << m.y6;}
    template<typename O> friend void debugView(const PolygonMoments &m, O &out) {
        out("area2", m.area2); out("x6", m.x6); out("y6", m.y6);}
};

// T: O(n); M: O(1)
template<typename T> PolygonMoments<T> polygonMoments(const vector<Point2<T>> &p) {
    assert(p.size() <= INT_MAX); int n = int(p.size());
    PolygonMoments<T> m; using W = typename PolygonMoments<T>::W;
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[i + 1 == n ? 0 : i + 1]; W c = cross(a, b);
        m.area2 += c; m.x6 += (W(a.x) + b.x) * c; m.y6 += (W(a.y) + b.y) * c;}
    return m;}
// T: O(n + r); M: O(1)
// D: outer counterclockwise, holes clockwise, n vertices, r rings
template<typename T> PolygonMoments<T> polygonMoments(const vector<vector<Point2<T>>> &rings) {
    PolygonMoments<T> m; lng n = 0;
    for (const auto &p : rings) { assert(lng(p.size()) <= INT_MAX - n); n += p.size(); m += polygonMoments(p); }
    return m;}

// T: O(n); M: O(1)
template<typename T> auto signedArea2(const vector<Point2<T>> &p) {
    assert(p.size() <= INT_MAX); int n = int(p.size()); geometry_detail::Wide<T> a = 0;
    for (int i = 0; i < n; ++i) { a += cross(p[i], p[i + 1 == n ? 0 : i + 1]); }
    return a;}
// T: O(n + r); M: O(1)
// D: outer counterclockwise, holes clockwise, n vertices, r rings
template<typename T> auto signedArea2(const vector<vector<Point2<T>>> &rings) {
    geometry_detail::Wide<T> a = 0; lng n = 0;
    for (const auto &p : rings) { assert(lng(p.size()) <= INT_MAX - n); n += p.size(); a += signedArea2(p); }
    return a;}
// T: O(n + r); M: O(1)
// D: outer counterclockwise, holes clockwise, n vertices, r rings
template<typename Polygon = vector<point>> long double signedAreaApprox(const Polygon &p) {
    return static_cast<long double>(signedArea2(p)) / 2;}
// T: O(n); M: O(1)
// R: the ring reversed when its signed area is negative, else unchanged
template<typename T> vector<Point2<T>> makeCCW(vector<Point2<T>> p) {
    if (signedArea2(p) < 0) { reverse(p.begin(), p.end()); }
    return p;}

// T: O(n + r + log(n * C^3)); M: O(1)
// D: n vertices, r rings, C = max(1, abs(coordinate)); E: out = the centroid; N: false for zero area, out unchanged
template<typename Polygon = vector<point>> bool centroidExact(const Polygon &p, RationalPoint2 &out) {
    auto m = polygonMoments(p); static_assert(std::is_integral_v<decltype(m.area2)>);
    if (m.area2 == 0) { return false; }
    out = RationalPoint2(m.x6, m.y6, 3 * m.area2);
    return true;}
// T: O(n + r); M: O(1)
// D: n vertices, r rings; E: out = the centroid; N: false for zero area, out unchanged
template<typename Polygon = vector<point>> bool centroidApprox(const Polygon &p, dpoint &out) {
    auto m = polygonMoments(p);
    if (m.area2 == 0) { return false; }
    long double d = 3 * static_cast<long double>(m.area2);
    out = {static_cast<long double>(m.x6) / d, static_cast<long double>(m.y6) / d};
    return true;}

enum class PolygonLocation { Outside, Boundary, Inside };

// T: O(1); M: O(1)
struct WindingResult {
    // winding = the winding number, unspecified when boundary
    int winding = 0;
    bool boundary = false;
    friend ostream &operator<<(ostream &os, const WindingResult &r) { return os << r.winding << ' ' << r.boundary; }
    template<typename O> friend void debugView(const WindingResult &r, O &out) { out("winding", r.winding); out("boundary", r.boundary); }
};

// T: O(n); M: O(1)
// R: the nonzero winding of q, or boundary when q is on the ring
template<typename T> WindingResult polygonWinding(const vector<Point2<T>> &p, Point2<T> q) {
    assert(p.size() <= INT_MAX); int n = int(p.size()); WindingResult r;
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[i + 1 == n ? 0 : i + 1]; int s = orient(a, b, q);
        if (!s && min(a.x, b.x) <= q.x && q.x <= max(a.x, b.x) && min(a.y, b.y) <= q.y && q.y <= max(a.y, b.y)) {
            r.boundary = true;
            return r;}
        if (a.y <= q.y && q.y < b.y && s > 0) { ++r.winding; }
        if (b.y <= q.y && q.y < a.y && s < 0) { --r.winding; }}
    return r;}
// T: O(n + r); M: O(1)
// D: n vertices, r rings; R: the nonzero winding of q, or boundary when q is on any ring
template<typename T> WindingResult polygonWinding(const vector<vector<Point2<T>>> &rings, Point2<T> q) {
    WindingResult r; lng n = 0;
    for (const auto &p : rings) {
        assert(lng(p.size()) <= INT_MAX - n); n += p.size();
        auto s = polygonWinding(p, q);
        if (s.boundary) { return s; }
        r.winding += s.winding;}
    return r;}
// T: O(n + r); M: O(1)
// D: n vertices, r rings, r = 1 for a ring
template<typename Polygon = vector<point>, typename T> PolygonLocation polygonContains(const Polygon &p, Point2<T> q) {
    auto r = polygonWinding(p, q);
    return r.boundary ? PolygonLocation::Boundary : r.winding ? PolygonLocation::Inside : PolygonLocation::Outside;}

// T: O(n); M: O(1)
// R: the closed-walk length, twice the distance for two points
template<typename T> long double polygonPerimeter(const vector<Point2<T>> &p) {
    assert(p.size() <= INT_MAX); int n = int(p.size()); long double s = 0;
    for (int i = 0; i < n; ++i) { s += distanceApprox(p[i], p[i + 1 == n ? 0 : i + 1]); }
    return s;}
// T: O(n + r); M: O(1)
// D: n vertices, r rings; R: the sum of the closed-walk lengths, holes included
template<typename T> long double polygonPerimeter(const vector<vector<Point2<T>>> &rings) {
    long double s = 0; lng n = 0;
    for (const auto &p : rings) { assert(lng(p.size()) <= INT_MAX - n); n += p.size(); s += polygonPerimeter(p); }
    return s;}

// T: O(n); M: O(1)
// D: a simple ring, either orientation; R: whether convex, forward collinear vertices allowed when not strict
template<typename T> bool polygonConvex(const vector<Point2<T>> &p, bool strict = true) {
    assert(p.size() <= INT_MAX); int n = int(p.size()), sign = 0;
    if (n < 3) { return false; }
    for (int i = 0; i < n; ++i) {
        int j = i + 1 == n ? 0 : i + 1, k = j + 1 == n ? 0 : j + 1;
        auto a = p[i], b = p[j], c = p[k];
        if (a == b) { return false; }
        int s = orient(a, b, c);
        if (!s) {
            using W = geometry_detail::Wide<T>;
            if (strict || dot(b.template cast<W>() - a.template cast<W>(), c.template cast<W>() - b.template cast<W>()) <= 0) {
                return false;}}
        else if (sign && sign != s) { return false; }
        else { sign = s; }}
    return sign != 0;}

// T: O(n * log(C)); M: O(1)
// D: integral, abs(coordinate) <= 10^9, C = max coordinate difference; R: the sum of the edge gcds
template<typename T> lll latticeBoundary(const vector<Point2<T>> &p) {
    static_assert(std::is_integral_v<T>);
    assert(p.size() <= INT_MAX); int n = int(p.size()); lll b = 0;
    for (int i = 0; i < n; ++i) {
        auto a = p[i], c = p[i + 1 == n ? 0 : i + 1];
        assert(polygon_detail::bounded(a));
        b += gcd(abs(lng(c.x) - lng(a.x)), abs(lng(c.y) - lng(a.y)));}
    return b;}
// T: O(n * log(C) + r); M: O(1)
// D: as latticeBoundary of a ring, n vertices, r rings; R: the sum of the edge gcds
template<typename T> lll latticeBoundary(const vector<vector<Point2<T>>> &rings) {
    lll b = 0; lng n = 0;
    for (const auto &p : rings) { assert(lng(p.size()) <= INT_MAX - n); n += p.size(); b += latticeBoundary(p); }
    return b;}
// T: O(n * log(C)); M: O(1)
// D: as latticeBoundary, a simple ring of nonzero area; R: the interior lattice points by Pick
template<typename T> lll latticeInterior(const vector<Point2<T>> &p) {
    assert(p.size() >= 3); lll a = abs(signedArea2(p)); assert(a > 0);
    return (a - latticeBoundary(p)) / 2 + 1;}
// T: O(n * log(C) + r); M: O(1)
// D: as latticeBoundary, n vertices, r rings, outer counterclockwise, holes clockwise; R: the interior lattice points
template<typename T> lll latticeInterior(const vector<vector<Point2<T>>> &rings) {
    assert(!rings.empty() && rings.size() <= INT_MAX); lll a = 0;
    for (int i = 0; i < int(rings.size()); ++i) {
        assert(rings[i].size() >= 3); lll s = signedArea2(rings[i]);
        assert(i == 0 ? s > 0 : s < 0); a += s;}
    assert(a > 0);
    return (a - latticeBoundary(rings)) / 2 + 2 - lll(rings.size());}

// T: O(n); M: O(n)
// D: a != b; R: p cut to the closed left half-plane of a -> b, at most 2 * n vertices, with the clipped signed area
template<typename T> vector<dpoint> polygonCutApprox(const vector<Point2<T>> &p, Point2<T> a, Point2<T> b) {
    assert(p.size() <= INT_MAX && a != b); int n = int(p.size()); vector<dpoint> res;
    dpoint s = a.template cast<long double>(), u = b.template cast<long double>() - s;
    for (int i = 0; i < n; ++i) {
        auto c = p[i], d = p[i + 1 == n ? 0 : i + 1]; int x = orient(a, b, c), y = orient(a, b, d);
        dpoint q = c.template cast<long double>(), v = d.template cast<long double>() - q;
        if (x >= 0) { res.push_back(q); }
        if (x * y < 0) { res.push_back(q + v * (cross(u, s - q) / cross(u, v))); }}
    return res;}

// T: O(n * log(n) + H + sum(k * log(k))); M: O(n + out)
// D: H rows, k edges spanning a row, abs(coordinate) <= 10^9, simple disjoint rings; R: {y, x1, x2} lattice runs
template<typename T> vector<array<lng, 3>> rasterizePolygon(const vector<vector<Point2<T>>> &rings, bool boundary = true) {
    static_assert(std::is_integral_v<T>);
    vector<pair<point, point>> e, act; lng lo = LLONG_MAX, hi = LLONG_MIN;
    for (const auto &p : rings) {
        assert(p.size() <= INT_MAX);
        for (int i = 0, n = int(p.size()); i < n; ++i) {
            assert(polygon_detail::bounded(p[i]));
            if (!polygon_detail::bounded(p[i])) { return {}; } // guard
            point a = p[i].template cast<lng>(), b = p[i + 1 == n ? 0 : i + 1].template cast<lng>();
            lo = min(lo, a.y); hi = max(hi, a.y);
            if (a.y != b.y) { e.push_back(a.y < b.y ? pair{a, b} : pair{b, a}); }}}
    sort(e.begin(), e.end(), [](const auto &s, const auto &t) { return s.first.y < t.first.y; });
    auto spans = [&](lng y, bool up) {
        vector<pair<lng, lng>> c, r;
        for (auto [a, b] : act) {
            if (up ? y < b.y : a.y < y) { c.push_back({a.x * (b.y - a.y) + (y - a.y) * (b.x - a.x), b.y - a.y}); }}
        sort(c.begin(), c.end(), [](auto s, auto t) { return lll(s.first) * t.second < lll(t.first) * s.second; });
        for (int i = 0; i + 1 < int(c.size()); i += 2) {
            auto [p, q] = c[i]; auto [u, v] = c[i + 1];
            lng l = lng(boundary ? ceilDiv(p, q) : floorDiv(p, q) + 1),
                h = lng(boundary ? floorDiv(u, v) : ceilDiv(u, v) - 1);
            if (l <= h) { r.push_back({l, h}); }}
        return r;};
    vector<array<lng, 3>> res;
    for (lng y = lo, k = 0; y <= hi; ++y) {
        for (; k < lng(e.size()) && e[k].first.y <= y; ++k) { act.push_back(e[k]); }
        std::erase_if(act, [y](const auto &s) { return s.second.y < y; });
        auto u = spans(y, true), d = spans(y, false), m = u;
        if (boundary) { m.insert(m.end(), d.begin(), d.end()); sort(m.begin(), m.end()); }
        else {
            m.clear();
            for (int i = 0, j = 0; i < int(u.size()) && j < int(d.size()); (u[i].second < d[j].second ? i : j) += 1) {
                lng l = max(u[i].first, d[j].first), h = min(u[i].second, d[j].second);
                if (l <= h) { m.push_back({l, h}); }}}
        for (auto [l, h] : m) {
            if (!res.empty() && res.back()[0] == y && l <= res.back()[2] + 1) { res.back()[2] = max(res.back()[2], h); }
            else { res.push_back({y, l, h}); }}}
    return res;}
// T: as rasterizePolygon; M: O(n + out)
template<typename T> vector<array<lng, 3>> rasterizePolygon(const vector<Point2<T>> &p, bool boundary = true) {
    return rasterizePolygon(vector<vector<Point2<T>>>{p}, boundary);}
// T: O(X * Y * n); M: O(out)
// D: as rasterizePolygon, X * Y the bounding box; R: as rasterizePolygon
template<typename T> vector<array<lng, 3>> rasterizePolygonNaive(const vector<vector<Point2<T>>> &rings, bool boundary = true) {
    static_assert(std::is_integral_v<T>);
    T x0 = std::numeric_limits<T>::max(), x1 = std::numeric_limits<T>::min(), y0 = x0, y1 = x1;
    for (const auto &p : rings) {
        for (auto q : p) {
            assert(polygon_detail::bounded(q));
            if (!polygon_detail::bounded(q)) { return {}; } // guard
            x0 = min(x0, q.x); x1 = max(x1, q.x); y0 = min(y0, q.y); y1 = max(y1, q.y);}}
    vector<array<lng, 3>> res;
    for (lng y = lng(y0); y <= y1; ++y) {
        for (lng x = lng(x0); x <= x1; ++x) {
            auto w = polygonWinding(rings, Point2<T>{T(x), T(y)});
            if (w.boundary ? boundary : w.winding % 2 != 0) {
                if (!res.empty() && res.back()[0] == y && res.back()[2] == x - 1) { ++res.back()[2]; }
                else { res.push_back({y, x, x}); }}}}
    return res;}
// T: as rasterizePolygonNaive; M: O(out)
template<typename T> vector<array<lng, 3>> rasterizePolygonNaive(const vector<Point2<T>> &p, bool boundary = true) {
    return rasterizePolygonNaive(vector<vector<Point2<T>>>{p}, boundary);}
