#pragma once
#include "../01-Core/01-template.hpp"
#include "001-point.hpp"
#include "004-convexhull.hpp"

// T: O(1); M: O(1)
struct ConvexDiameter {
    int first = -1, second = -1;
    lll squared = 0;
    template<typename W = lll>
    friend ostream &operator<<(ostream &os, const ConvexDiameter &d) requires requires(W v) { os << v; } {
        return os << d.first << ' ' << d.second << ' ' << W(d.squared);}
    template<typename O> friend void debugView(const ConvexDiameter &d, O &out) {
        out("first", d.first); out("second", d.second); out("squared", d.squared);}
};
// T: O(1); M: O(1)
struct ConvexWidthApprox {
    long double width = 0;
    int edge = -1, opposite = -1;
    friend ostream &operator<<(ostream &os, const ConvexWidthApprox &w) { return os << w.width << ' ' << w.edge << ' ' << w.opposite; }
    template<typename O> friend void debugView(const ConvexWidthApprox &w, O &out) {
        out("width", w.width); out("edge", w.edge); out("opposite", w.opposite);}
};
// T: O(1); M: O(1)
struct CaliperBoxApprox {
    bool exists = false;
    array<dpoint, 4> vertices{};
    long double area = 0, perimeter = 0;
    array<int, 2> edges{-1, -1};
    friend ostream &operator<<(ostream &os, const CaliperBoxApprox &b) {
        os << b.exists;
        for (auto v : b.vertices) { os << ' ' << v; }
        return os << ' ' << b.area << ' ' << b.perimeter << ' ' << b.edges[0] << ' ' << b.edges[1];}
    template<typename O> friend void debugView(const CaliperBoxApprox &b, O &out) {
        out("exists", b.exists); out("vertices", b.vertices); out("area", b.area); out("perimeter", b.perimeter); out("edges", b.edges);}
};

namespace calipers_detail {
    // D: b, d > 0; R: a / b < c / d, exact
    inline bool ratioLess(ulll a, ulll b, ulll c, ulll d) {
        assert(b && d);
        bool flip = false;
        for (;;) {
            ulll q = a / b, r = c / d;
            if (q != r) { return flip ? q > r : q < r; }
            a %= b; c %= d;
            if (!a || !c) { return flip ? a > c : a < c; }
            swap(a, b); swap(c, d); flip = !flip;}}
    template<typename T> bool bounded(Point2<T> q) {
        return q.x >= -1000000000 && q.x <= 1000000000 && q.y >= -1000000000 && q.y <= 1000000000;}
    template<typename T> vector<point> hull(const vector<Point2<T>> &h) {
        static_assert(std::is_integral_v<T> && std::is_signed_v<T>);
        assert(h.size() <= INT_MAX / 2);
        vector<point> p;
        for (auto q : h) {
            assert(bounded(q));
            p.push_back(q.template cast<lng>());}
        int n = int(p.size());
        assert(n < 2 || p[0] != p[1]);
        for (int i = 0; n > 2 && i < n; ++i) { assert(orient(p[i], p[(i + 1) % n], p[(i + 2) % n]) > 0); }
        return p;}
    inline CaliperBoxApprox degenerate(const vector<point> &p) {
        CaliperBoxApprox ans;
        if (!p.empty()) {
            ans.exists = true; ans.vertices.fill(p[0].cast<long double>());
            if (p.size() == 2) { ans.vertices[1] = ans.vertices[2] = p[1].cast<long double>(); ans.perimeter = 2 * distanceApprox(p[0], p[1]); }}
        return ans;}
    // R: the box over x in [left, right] along e and y in [0, v] along perp(e) from o, in units of 1 / |e|^2
    inline CaliperBoxApprox rectangle(point o, point e, lll left, lll right, lll v, int edge) {
        CaliperBoxApprox ans; ans.exists = true; ans.edges[0] = edge;
        dpoint a = e.cast<long double>(), b = perp(a), s = o.cast<long double>();
        long double d = static_cast<long double>(norm2(e)), h = static_cast<long double>(v);
        for (int k = 0; k < 4; ++k) {
            long double x = static_cast<long double>(k == 1 || k == 2 ? right : left), y = k >= 2 ? h : 0;
            ans.vertices[k] = s + a * (x / d) + b * (y / d);}
        long double u = static_cast<long double>(right - left);
        ans.area = u * h / d; ans.perimeter = 2 * (u + h) / std::sqrt(d);
        return ans;}
    // R: the box ConvexCalipers(h).rectangleApprox(perimeter) returns
    template<typename T> CaliperBoxApprox quadratic(const vector<Point2<T>> &h, bool perimeter) {
        vector<point> p = hull(h);
        int n = int(p.size()), best = -1;
        if (n < 3) { return degenerate(p); }
        lll left = 0, right = 0, width = 0; ulll num = 0, den = 1;
        for (int i = 0; i < n; ++i) {
            point e = p[(i + 1) % n] - p[i];
            lll lo = 0, hi = 0, v = 0;
            for (auto q : p) { lo = min(lo, dot(e, q - p[i])); hi = max(hi, dot(e, q - p[i])); v = max(v, cross(e, q - p[i])); }
            ulll a = perimeter ? ulll(hi - lo + v) * (hi - lo + v) : ulll(hi - lo) * v, b = norm2(e);
            if (best == -1 || ratioLess(a, b, num, den)) { best = i; num = a; den = b; left = lo; right = hi; width = v; }}
        return rectangle(p[best], p[(best + 1) % n] - p[best], left, right, width, best);}
} // namespace calipers_detail

// S: O(n); Q: O(n); M: O(n)
// D: h strictly convex and counterclockwise from any start, |x|, |y| <= 10^9, n <= INT_MAX / 2
struct ConvexCalipers {
    vector<point> p, e;
    vector<int> opposite;
    vector<lll> width;
    int n;

    template<typename T> explicit ConvexCalipers(const vector<Point2<T>> &h) : p(calipers_detail::hull(h)), n(int(p.size())) {
        if (n < 3) { return; }
        for (int i = 0; i < n; ++i) { e.push_back(p[(i + 1) % n] - p[i]); }
        int j = 0;
        for (int k = 1; k < n; ++k) { if (cross(e[0], p[k] - p[0]) > cross(e[0], p[j] - p[0])) { j = k; } }
        for (int i = 0; i < n; ++i) {
            while (cross(e[i], p[(j + 1) % n] - p[i]) > cross(e[i], p[j] - p[i])) { j = (j + 1) % n; }
            opposite.push_back(j); width.push_back(cross(e[i], p[j] - p[i]));}}

    // T: O(1); M: O(1)
    static bool ratioLess(ulll a, ulll b, ulll c, ulll d) { return calipers_detail::ratioLess(a, b, c, d); }

    vector<pair<int, int>> antipodalPairs() const {
        if (n < 2) { return {}; }
        if (n == 2) { return {{0, 1}}; }
        vector<pair<int, int>> pairs;
        for (int i = 0; i < n; ++i) {
            int j = opposite[(i + n - 1) % n], last = opposite[i];
            for (;;) {
                if (i < j) { pairs.emplace_back(i, j); }
                if (j == last) { break; } j = (j + 1) % n;}
            j = (last + 1) % n;
            if (cross(e[i], p[j] - p[i]) == width[i] && i < j) { pairs.emplace_back(i, j); }}
        return pairs;}

    ConvexDiameter diameter() const {
        ConvexDiameter ans;
        if (!n) { return ans; }
        ans.first = ans.second = 0;
        for (auto [i, j] : antipodalPairs()) {
            lll d = dist2(p[i], p[j]);
            if (d > ans.squared || (d == ans.squared && pair{i, j} < pair{ans.first, ans.second})) { ans = {i, j, d}; }}
        return ans;}

    ConvexWidthApprox minimumWidthApprox() const {
        if (n < 3) { return {0, n ? 0 : -1, n > 1 ? 1 : n ? 0 : -1}; }
        int best = 0;
        for (int i = 1; i < n; ++i) {
            if (ratioLess(ulll(width[i]) * width[i], norm2(e[i]), ulll(width[best]) * width[best], norm2(e[best]))) { best = i; }}
        return {static_cast<long double>(width[best]) / normApprox(e[best]), best, opposite[best]};}

    // T: O(1); M: O(1)
    CaliperBoxApprox degenerateBox() const { return calipers_detail::degenerate(p); }

    CaliperBoxApprox minimumAreaRectangleApprox() const { return rectangleApprox(false); }
    CaliperBoxApprox minimumPerimeterRectangleApprox() const { return rectangleApprox(true); }

    CaliperBoxApprox minimumAreaParallelogramApprox() const {
        if (n < 3) { return degenerateBox(); }
        struct Support { point dir; lll width; int edge; };
        int first = 0, neg = 0;
        for (int i = 1; i < n; ++i) {
            if (polarLess(e[i], e[first])) { first = i; }
            if (polarLess(-e[i], -e[neg])) { neg = i; }}
        vector<Support> q;
        for (int i = 0, j = 0; i < n || j < n;) {
            int a = (first + i) % n, b = (neg + j) % n;
            Support s;
            if (j == n || (i < n && polarLess(e[a], -e[b]))) { s = {e[a], width[a], a}; ++i; }
            else { s = {-e[b], width[b], b}; ++j; }
            if (q.empty() || cross(q.back().dir, s.dir)) { q.push_back(s); }}
        int m = int(q.size()), j = 0, a = -1, b = -1; ulll num = 0, den = 1;
        auto better = [&](int i, int x, int y) {
            lll u = cross(q[i].dir, q[x].dir), v = cross(q[i].dir, q[y].dir);
            if ((u < 0) != (v < 0)) { return v >= 0; }
            if (u < 0) { return ratioLess(-v, q[y].width, -u, q[x].width); }
            return ratioLess(u, q[x].width, v, q[y].width);};
        for (int k = 1; k < m; ++k) { if (better(0, j, k)) { j = k; } }
        for (int i = 0; i < m; ++i) {
            while (better(i, j, (j + 1) % m)) { j = (j + 1) % m; }
            lll d = cross(q[i].dir, q[j].dir); assert(d > 0);
            ulll u = ulll(q[i].width) * q[j].width;
            if (a == -1 || ratioLess(u, d, num, den)) { a = q[i].edge; b = q[j].edge; num = u; den = d; }}
        CaliperBoxApprox ans; ans.exists = true; ans.edges = {a, b};
        long double d = static_cast<long double>(cross(e[a], e[b]));
        lll low = cross(e[b], p[b] - p[a]);
        dpoint x = e[a].cast<long double>(), y = e[b].cast<long double>(), o = p[a].cast<long double>();
        for (int k = 0; k < 4; ++k) {
            long double s = k == 1 || k == 2 ? static_cast<long double>(width[a]) : 0;
            long double t = static_cast<long double>(low + (k >= 2 ? width[b] : 0));
            ans.vertices[k] = o + (y * s - x * t) / d;}
        if (d < 0) { swap(ans.vertices[1], ans.vertices[3]); }
        ans.area = static_cast<long double>(num) / static_cast<long double>(den);
        ans.perimeter = 2 * (distanceApprox(ans.vertices[0], ans.vertices[1]) + distanceApprox(ans.vertices[1], ans.vertices[2]));
        return ans;}

    // R: the expected area of the axis-parallel bounding box of the hull turned by a uniform angle, rounded
    long double expectedBoxAreaApprox() const {
        if (n < 2) { return 0; }
        const long double PI = std::numbers::pi_v<long double>;
        vector<dpoint> q(n);
        array<vector<pair<long double, int>>, 2> ev;
        array<point, 2> low; array<int, 2> first{};
        for (int k = 0; k < n; ++k) {
            q[k] = (p[k] - p[0]).cast<long double>();
            point d = p[(k + 1) % n] - p[k];
            for (int s = 0; s < 2; ++s) {
                point r = s ? point{d.y, -d.x} : d;
                long double x = std::atan2(static_cast<long double>(r.y), static_cast<long double>(r.x));
                ev[s].emplace_back(x < 0 ? x + 2 * PI : x, (k + 1) % n);
                if (!k || polarLess(r, low[s])) { low[s] = r; first[s] = k; }}}
        for (int s = 0; s < 2; ++s) { std::rotate(ev[s].begin(), ev[s].begin() + first[s], ev[s].end()); }
        array<int, 2> at{ev[0].back().second, ev[1].back().second};
        auto integral = [&](long double a, long double b) {
            dpoint u = q[at[0]], v = q[at[1]];
            long double sa = std::sin(a), ca = std::cos(a), sb = std::sin(b), cb = std::cos(b);
            long double s2 = (sb * sb - sa * sa) / 2, sc = (sb * cb - sa * ca) / 2, h = (b - a) / 2;
            return (u.x * v.x - u.y * v.y) * s2 + u.x * v.y * (h - sc) - u.y * v.x * (h + sc);};
        long double res = 0, last = 0;
        for (int i = 0, j = 0; i < n || j < n;) {
            int s = j == n || (i < n && ev[0][i].first < ev[1][j].first) ? 0 : 1;
            auto [x, k] = ev[s][s ? j++ : i++];
            res += integral(last, x); last = x; at[s] = k;}
        return 2 / PI * (res + integral(last, 2 * PI));}

    friend ostream &operator<<(ostream &os, const ConvexCalipers &c) {
        for (int i = 0; i < c.n; ++i) { os << (i ? " " : "") << c.p[i]; }
        return os;}
    template<typename O> friend void debugView(const ConvexCalipers &c, O &out) {
        out("p", c.p); out("opposite", c.opposite); out("width", c.width);}

protected:
    CaliperBoxApprox rectangleApprox(bool perimeter) const {
        if (n < 3) { return degenerateBox(); }
        int lo = 0, hi = 0, best = -1; lll left = 0, right = 0; ulll num = 0, den = 1;
        for (int j = 1; j < n; ++j) { if (dot(e[0], p[j]) < dot(e[0], p[lo])) { lo = j; } }
        for (int i = 0; i < n; ++i) {
            while (dot(e[i], p[(lo + 1) % n]) < dot(e[i], p[lo])) { lo = (lo + 1) % n; }
            while (dot(e[i], p[(hi + 1) % n]) > dot(e[i], p[hi])) { hi = (hi + 1) % n; }
            lll u = dot(e[i], p[hi] - p[lo]), v = width[i];
            ulll a = perimeter ? ulll(u + v) * (u + v) : ulll(u) * v, b = norm2(e[i]);
            if (best == -1 || ratioLess(a, b, num, den)) {
                best = i; num = a; den = b; left = dot(e[i], p[lo] - p[i]); right = dot(e[i], p[hi] - p[i]);}}
        return calipers_detail::rectangle(p[best], e[best], left, right, width[best], best);}
};

// T: O(n^2); M: O(n)
// D: as ConvexCalipers; R: the box minimumAreaRectangleApprox returns
template<typename T> CaliperBoxApprox minimumAreaRectangleApproxQuadratic(const vector<Point2<T>> &h) {
    return calipers_detail::quadratic(h, false);}
// T: O(n^2); M: O(n)
// D: as ConvexCalipers; R: the box minimumPerimeterRectangleApprox returns
template<typename T> CaliperBoxApprox minimumPerimeterRectangleApproxQuadratic(const vector<Point2<T>> &h) {
    return calipers_detail::quadratic(h, true);}
// T: O(n * log(n)); M: O(n)
// D: integral |x|, |y| <= 10^9; R: the farthest pair of input indices, lexicographically smallest, distinct for n >= 2
template<typename T> ConvexDiameter farthestPair(const vector<Point2<T>> &p) {
    vector<int> id = convexHullIndices(p);
    if (int(p.size()) < 2) { return id.empty() ? ConvexDiameter{} : ConvexDiameter{0, 0, 0}; }
    vector<Point2<T>> h;
    for (int i : id) { h.push_back(p[i]); }
    ConvexDiameter ans{0, 1, dist2(p[0], p[1])};
    for (auto [i, j] : ConvexCalipers(h).antipodalPairs()) {
        auto [x, y] = std::minmax(id[i], id[j]); lll d = dist2(h[i], h[j]);
        if (d > ans.squared || (d == ans.squared && pair{x, y} < pair{ans.first, ans.second})) { ans = {x, y, d}; }}
    return ans;}

// T: O(n^2); M: O(1)
// D: as farthestPair; R: as farthestPair
template<typename T> ConvexDiameter farthestPairNaive(const vector<Point2<T>> &p) {
    static_assert(std::is_integral_v<T> && std::is_signed_v<T>);
    assert(p.size() <= INT_MAX && std::all_of(p.begin(), p.end(), [](auto q) { return calipers_detail::bounded(q); }));
    int n = int(p.size());
    if (n < 2) { return n ? ConvexDiameter{0, 0, 0} : ConvexDiameter{}; }
    ConvexDiameter ans{0, 1, dist2(p[0], p[1])};
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            lll d = dist2(p[i], p[j]);
            if (d > ans.squared) { ans = {i, j, d}; }}}
    return ans;}
