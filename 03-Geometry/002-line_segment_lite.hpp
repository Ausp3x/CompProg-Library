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

// R: whether n / d lies in the parameter range of kind k, d > 0
template<typename T> bool paramLite(int k, T n, T d) { return k == 2 || (n >= 0 && (k == 1 || n <= d)); }
// T: O(1); M: O(1)
// D: k = 0 segment ab, 1 ray from a through b, 2 line ab, a single point for a = b; R: exact
template<typename T> bool containsLite(PLite<T> a, PLite<T> b, int k, PLite<T> p) {
    if (a == b) { return p == a; }
    PLite<T> u = b - a, v = p - a;
    return u.cross(v) == 0 && paramLite(k, v.dot(u), u.dot(u));}
// T: O(1); M: O(1)
// R: exact, true when either direction is 0
template<typename T> bool parallelLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) { return (b - a).cross(d - c) == 0; }
// T: O(1); M: O(1)
// R: exact, true when either direction is 0
template<typename T> bool orthogonalLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) { return (b - a).dot(d - c) == 0; }
// T: O(1); M: O(1)
// R: whether a, b, c and d lie on one line
template<typename T> bool collinearLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) {
    if (a == b) { return (d - c).cross(a - c) == 0; }
    return (b - a).cross(c - a) == 0 && (b - a).cross(d - a) == 0;}
// R: the sign of cross(b - a, c - a)
template<typename T> int orientLite(PLite<T> a, PLite<T> b, PLite<T> c) {
    T x = (b - a).cross(c - a);
    return (x > 0) - (x < 0);}
// T: O(1); M: O(1)
// D: a != b; R: +1 counterclockwise, -1 clockwise, +2 behind a, -2 beyond b, 0 on the closed segment ab
template<typename T> int ccwLite(PLite<T> a, PLite<T> b, PLite<T> c) {
    if (int s = orientLite(a, b, c)) { return s; }
    T t = (c - a).dot(b - a);
    return t < 0 ? 2 : t > (b - a).dot(b - a) ? -2 : 0;}

// T: O(1); M: O(1)
template<typename T> struct LinearIntersectionLite {
    // kind = 0 empty, 1 the point p / d, 2 the segment pq, 3 the ray from p through q, 4 the line pq
    int kind = 0;
    PLite<T> p{}, q{};
    T d = 1;
    template<typename O> friend void debugView(const LinearIntersectionLite &r, O &out) {
        out("kind", r.kind); out("p", r.p); out("q", r.q); out("d", r.d);}
};
// T: O(1); M: O(1)
// D: k, l as containsLite, 24 * C^3 fits T, C = max(abs(coordinate)); R: exact, d > 0, a segment overlap sorted
template<typename T> LinearIntersectionLite<T> intersectLite(PLite<T> a, PLite<T> b, int k, PLite<T> c, PLite<T> d, int l) {
    if (a == b) { return containsLite(c, d, l, a) ? LinearIntersectionLite<T>{1, a} : LinearIntersectionLite<T>{}; }
    if (c == d) { return intersectLite(c, d, l, a, b, k); }
    PLite<T> u = b - a, v = d - c, q = c - a;
    T w = u.cross(v), n = q.cross(v), m = q.cross(u);
    if (w) {
        if (w < 0) { w = -w; n = -n; m = -m; }
        if (!paramLite(k, n, w) || !paramLite(l, m, w)) { return {}; }
        return {1, a * w + u * n, {}, w};}
    if (m) { return {}; }
    PLite<T> lo{}, hi{}; bool has_lo = false, has_hi = false;
    for (auto [x, y, z] : {tuple{a, b, k}, tuple{c, d, l}}) {
        if (z == 2) { continue; }
        if (!z || x < y) {
            PLite<T> p = z ? x : min(x, y);
            if (!has_lo || lo < p) { lo = p; has_lo = true; }}
        if (!z || y < x) {
            PLite<T> p = z ? x : max(x, y);
            if (!has_hi || p < hi) { hi = p; has_hi = true; }}}
    if (has_lo && has_hi) {
        if (hi < lo) { return {}; }
        if (lo == hi) { return {1, lo}; }
        return {2, lo, hi};}
    if (!has_lo && !has_hi) { return {4, a, b}; }
    if (k == 1 && a == (has_lo ? lo : hi)) { return {3, a, b}; }
    return {3, c, d};}

// D: a, c >= 0, b, d > 0; R: whether a / b < c / d
template<typename T> bool lessLite(T a, T b, T c, T d) {
    if (a / b != c / d) { return a / b < c / d; }
    a %= b; c %= d;
    return c && (!a || lessLite(d, c, b, a));}
// R: the squared distance from p to the object ab of kind k as a numerator and a denominator
template<typename T> pair<T, T> pointLinear2Lite(PLite<T> p, PLite<T> a, PLite<T> b, int k) {
    PLite<T> u = b - a, v = p - a;
    T n = v.dot(u), d = u.dot(u), c = u.cross(v);
    if (d == 0 || (n < 0 && k != 2)) { return {v.dot(v), 1}; }
    if (n > d && k == 0) { return {(p - b).dot(p - b), 1}; }
    return {c * c, d};}
// T: O(log(C)); M: O(1)
// D: k, l as containsLite, 64 * C^4 fits T, C = max(abs(coordinate)); R: the exact squared distance n / d, reduced
template<typename T> pair<T, T> linearDistance2Lite(PLite<T> a, PLite<T> b, int k, PLite<T> c, PLite<T> d, int l) {
    PLite<T> u = b - a, v = d - c, q = c - a;
    T w = u.cross(v), n = q.cross(v), m = q.cross(u);
    if (w < 0) { w = -w; n = -n; m = -m; }
    if (w && paramLite(k, n, w) && paramLite(l, m, w)) { return {0, 1}; }
    pair<T, T> res = pointLinear2Lite(a, c, d, l);
    auto relax = [&](PLite<T> p, PLite<T> x, PLite<T> y, int z) {
        pair<T, T> e = pointLinear2Lite(p, x, y, z);
        if (lessLite(e.first, e.second, res.first, res.second)) { res = e; }};
    if (k == 0) { relax(b, c, d, l); }
    if (l != 2 || c == d) { relax(c, a, b, k); }
    if (l == 0) { relax(d, a, b, k); }
    T g = gcd(res.first, res.second);
    return {res.first / g, res.second / g};}
// T: O(log(C)); M: O(1)
// D: as linearDistance2Lite; R: sqrt(n / d) rounded
template<typename T> long double linearDistanceApproxLite(PLite<T> a, PLite<T> b, int k, PLite<T> c, PLite<T> d, int l) {
    auto [n, e] = linearDistance2Lite(a, b, k, c, d, l);
    return std::sqrt(static_cast<long double>(n) / static_cast<long double>(e));}

// T: O(1); M: O(1)
// D: T floating, a != b; R: a + u * (dot(p - a, u) / l / l), u = b - a, l = hypot(u)
template<typename T> PLite<T> projectLineApproxLite(PLite<T> p, PLite<T> a, PLite<T> b) {
    PLite<T> u = b - a;
    T l = std::hypot(u.x, u.y);
    return a + u * ((p - a).dot(u) / l / l);}
// T: O(1); M: O(1)
// D: T floating, a != b
template<typename T> PLite<T> reflectLineApproxLite(PLite<T> p, PLite<T> a, PLite<T> b) {
    return projectLineApproxLite(p, a, b) * T(2) - p;}
// T: O(1); M: O(1)
// D: T floating, a != b; R: u * (2 * dot(v, u) / l / l) - v, u = b - a, l = hypot(u)
template<typename T> PLite<T> reflectDirectionApproxLite(PLite<T> v, PLite<T> a, PLite<T> b) {
    PLite<T> u = b - a;
    T l = std::hypot(u.x, u.y);
    return u * (2 * v.dot(u) / l / l) - v;}
// T: O(1); M: O(1)
// D: T floating, a != b; R: positive on the left of ab
template<typename T> T signedLineDistanceApproxLite(PLite<T> p, PLite<T> a, PLite<T> b) {
    PLite<T> u = b - a;
    return u.cross(p - a) / std::hypot(u.x, u.y);}
// T: O(1); M: O(1)
// D: T floating, a != b; R: the distance of line cd from line ab, 0 when they meet, the point c for c = d
template<typename T> T lineDistanceApproxLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) {
    return (b - a).cross(d - c) != 0 ? 0 : abs(signedLineDistanceApproxLite(c, a, b));}
// T: O(1); M: O(1)
// D: T floating, a != b; R: line ab moved by d to its left
template<typename T> array<PLite<T>, 2> shiftLineApproxLite(PLite<T> a, PLite<T> b, T d) {
    PLite<T> n{a.y - b.y, b.x - a.x};
    n = n / std::hypot(n.x, n.y) * d;
    return {a + n, b + n};}
// T: O(1); M: O(1)
// D: T floating, (a, b) != (0, 0); R: the line a * x + b * y = c, a * x + b * y > c on its left
template<typename T> array<PLite<T>, 2> lineFromEquationApproxLite(T a, T b, T c) {
    T l = std::hypot(a, b);
    PLite<T> n = PLite<T>{a, b} / l, p = n * (c / l);
    return {p, p + PLite<T>{n.y, -n.x}};}
// T: O(1); M: O(1)
// D: T floating, a != b; R: {A, B, K}, (A, B) the unit left normal of ab, A * x + B * y - K the signed distance
template<typename T> array<T, 3> lineEquationApproxLite(PLite<T> a, PLite<T> b) {
    PLite<T> n{a.y - b.y, b.x - a.x};
    n = n / std::hypot(n.x, n.y);
    return {n.x, n.y, n.dot(a)};}
// T: O(1); M: O(1)
// D: T floating, a != b; R: the point at signed distance d from a toward b
template<typename T> PLite<T> pointAlongApproxLite(PLite<T> a, PLite<T> b, T d) {
    PLite<T> u = b - a;
    return a + u / std::hypot(u.x, u.y) * d;}
// T: O(1); M: O(1)
// D: T floating, a != o, b != o; R: the internal bisector of angle aob from o, second point the longer arm or more away
template<typename T> array<PLite<T>, 2> angleBisectorApproxLite(PLite<T> a, PLite<T> o, PLite<T> b) {
    PLite<T> x = a - o, y = b - o;
    T s = std::hypot(x.x, x.y), t = std::hypot(y.x, y.y);
    PLite<T> u = x / s, v = y / t, z = x.cross(y) >= 0 ? u - v : v - u;
    PLite<T> w = x.dot(y) >= 0 ? u + v : PLite<T>{-z.y, z.x};
    return {o, o + w * max(s, t)};}
// T: O(1); M: O(1)
// D: T floating, a != b, c != d; R: {1, crossing}, {0, {}} parallel, {4, {}} coincident
template<typename T> pair<int, PLite<T>> lineIntersectionApproxLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) {
    PLite<T> u = b - a, v = d - c, q = c - a;
    T w = u.cross(v);
    if (w == 0) { return {u.cross(q) == 0 ? 4 : 0, {}}; }
    return {1, a + u * (q.cross(v) / w)};}

// T: O(1); M: O(1)
// D: T floating; R: the distance from p to the closed segment ab, a = b allowed
template<typename T> T pointSegmentDistanceApproxLite(PLite<T> p, PLite<T> a, PLite<T> b) {
    PLite<T> u = b - a, v = p - a, w = v - u;
    if (a == b || v.dot(u) <= 0) { return std::hypot(v.x, v.y); }
    if (w.dot(u) >= 0) { return std::hypot(w.x, w.y); }
    return abs(u.cross(v)) / std::hypot(u.x, u.y);}
// T: O(1); M: O(1)
// D: T floating; R: the point of the closed segment ab nearest p, a = b allowed
template<typename T> PLite<T> closestPointOnSegmentApproxLite(PLite<T> p, PLite<T> a, PLite<T> b) {
    PLite<T> u = b - a, v = p - a;
    if (a == b || v.dot(u) <= 0) { return a; }
    if ((v - u).dot(u) >= 0) { return b; }
    T l = std::hypot(u.x, u.y);
    return a + u * (v.dot(u) / l / l);}
// T: O(1); M: O(1)
// R: exact, whether ab and cd meet in one point interior to both
template<typename T> bool segmentsCrossLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) {
    return orientLite(a, b, c) * orientLite(a, b, d) < 0 && orientLite(c, d, a) * orientLite(c, d, b) < 0;}
// T: O(1); M: O(1)
// D: T floating, exact cross products of coordinate differences; R: the distance between the closed segments ab and cd
template<typename T> T segmentDistanceApproxLite(PLite<T> a, PLite<T> b, PLite<T> c, PLite<T> d) {
    if (segmentsCrossLite(a, b, c, d)) { return 0; }
    return min({pointSegmentDistanceApproxLite(a, c, d), pointSegmentDistanceApproxLite(b, c, d),
                pointSegmentDistanceApproxLite(c, a, b), pointSegmentDistanceApproxLite(d, a, b)});}
