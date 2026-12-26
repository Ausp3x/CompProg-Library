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

// T: O(1); M: O(1)
// D: floating T, finite vertices, signs as computed, no epsilon
template<typename T> struct TriangleApproxLite {
    PLite<T> a{}, b{}, c{};

    // --- SIZE AND SHAPE ---

    // R: twice the signed area, positive counterclockwise
    T area2() const { return (b - a).cross(c - a); }
    T area() const { return std::abs(area2()) / 2; }
    static T len(PLite<T> p) { return std::hypot(p.x, p.y); }
    // R: the lengths of the sides opposite a, b, c
    array<T, 3> sides() const { return {len(c - b), len(a - c), len(b - a)}; }
    T perimeter() const { auto s = sides(); return s[0] + s[1] + s[2]; }
    // D: distinct vertices; R: the angles at a, b, c in radians
    array<T, 3> angles() const {
        auto g = [](PLite<T> u, PLite<T> v) { return std::atan2(std::abs(u.cross(v)), u.dot(v)); };
        return {g(b - a, c - a), g(c - b, a - b), g(a - c, b - c)};}

    // --- ALTITUDES AND MEDIANS ---

    // D: distinct vertices; R: the distances from a, b, c to the lines of the opposite sides
    array<T, 3> altitudes() const {
        auto h = [](PLite<T> p, PLite<T> u, PLite<T> v) { auto e = v - u; return std::abs(e.cross(p - u)) / len(e); };
        return {h(a, b, c), h(b, c, a), h(c, a, b)};}
    // D: distinct vertices; R: the feet of the altitudes from a, b, c
    array<PLite<T>, 3> altitudeFeet() const {
        auto f = [](PLite<T> p, PLite<T> u, PLite<T> v) { auto d = (v - u) / len(v - u); return u + d * (p - u).dot(d); };
        return {f(a, b, c), f(b, c, a), f(c, a, b)};}
    // R: the lengths of the medians from a, b, c
    array<T, 3> medians() const { return {len((b - a) + (c - a)) / 2, len((c - b) + (a - b)) / 2, len((a - c) + (b - c)) / 2}; }
    // R: the midpoints of the sides opposite a, b, c
    array<PLite<T>, 3> medianFeet() const { return {(b + c) / 2, (c + a) / 2, (a + b) / 2}; }

    // --- CENTRES AND CIRCLES ---

    PLite<T> centroid() const { return a + ((b - a) + (c - a)) / 3; }
    // E: o, r = the circumcircle; N: false for a computed zero area, o and r unchanged
    bool circumcircleApprox(PLite<T> &o, T &r) const {
        auto u = b - a, v = c - a; T z = 2 * u.cross(v);
        if (z == 0) { return false; }
        auto w = (PLite<T>{-v.y, v.x} * -u.dot(u) + PLite<T>{-u.y, u.x} * v.dot(v)) / z;
        o = a + w; r = len(w); return true;}
    // N: false for a computed zero area, out unchanged
    bool orthocenter(PLite<T> &out) const {
        PLite<T> o{}; T r = 0;
        if (!circumcircleApprox(o, r)) { return false; }
        out = a + ((b - a) + (c - a) - (o - a) * 2); return true;}
    // E: o, r = the incircle; N: false for a computed zero area, o and r unchanged
    bool incircleApprox(PLite<T> &o, T &r) const {
        auto u = b - a, v = c - a; T z = std::abs(u.cross(v));
        if (z == 0) { return false; }
        T x = len(v), y = len(u), p = len(c - b) + x + y;
        o = a + (u * x + v * y) / p; r = z / p; return true;}
    // D: opposite in [0, 3); E: o, r = the excircle opposite that vertex; N: false for a computed zero area
    bool excircle(int opposite, PLite<T> &o, T &r) const {
        assert(0 <= opposite && opposite < 3);
        array<PLite<T>, 3> p{a, b, c}; auto q = p[opposite], u = p[(opposite + 1) % 3] - q, v = p[(opposite + 2) % 3] - q;
        T s = u.cross(v), w = u.dot(v);
        if (s == 0) { return false; }
        T x = len(v), y = len(u), z = len(v - u), g = w >= 0 ? x * y + w : s / (x * y - w) * s, k = (x + y + z) / (2 * g);
        o = q + (u * x + v * y) * k; r = std::abs(s) * k; return true;}
    // N: false for a computed zero area, o and r unchanged
    bool ninePointCircle(PLite<T> &o, T &r) const {
        PLite<T> q{}; T s = 0;
        if (!circumcircleApprox(q, s)) { return false; }
        o = a + ((b - a) + (c - a) - (q - a)) / 2; r = s / 2; return true;}

    // --- POINTS AND COORDINATES ---

    // E: out = the weights of p over a, b, c, summing to 1; N: false for a computed zero area, out unchanged
    bool barycentric(PLite<T> p, array<T, 3> &out) const {
        T d = area2();
        if (d == 0) { return false; }
        out = {(b - p).cross(c - p) / d, (c - p).cross(a - p) / d, (a - p).cross(b - p) / d}; return true;}
    // E: out = the point of weights w; N: false for a computed zero weight sum, out unchanged
    bool fromBarycentric(array<T, 3> w, PLite<T> &out) const {
        T d = w[0] + w[1] + w[2];
        if (d == 0) { return false; }
        out = a + (b - a) * (w[1] / d) + (c - a) * (w[2] / d); return true;}

    // --- OPERATORS ---

    template<typename O> friend void debugView(const TriangleApproxLite &t, O &out) { out("a", t.a); out("b", t.b); out("c", t.c); }
};

// T: O(log(C)), O(1) for integral results; M: O(1)
// D: integral T holding products of three coordinates, C = abs(coordinate)^3
template<typename T> struct Triangle2Lite {
    PLite<T> a{}, b{}, c{};

    // R: twice the signed area, positive counterclockwise
    T area2() const { return (b - a).cross(c - a); }
    int orient() const { return (area2() > 0) - (area2() < 0); }
    long double areaApprox() const { return std::abs(static_cast<long double>(area2())) / 2; }
    // D: nonzero area; R: 1 acute, 0 right, -1 obtuse
    int angleKind() const {
        T m = min({(b - a).dot(c - a), (c - b).dot(a - b), (a - c).dot(b - c)});
        return (m > 0) - (m < 0);}
    // D: distinct vertices, area2()^2 fits T; R: {num, den} of the squared distances from a, b, c to the opposite sides
    array<pair<T, T>, 3> altitudes2() const {
        T z = area2();
        auto h = [&](PLite<T> u, PLite<T> v) { return pair{z * z, (v - u).dot(v - u)}; };
        return {h(b, c), h(c, a), h(a, b)};}
    // R: {x, y, d} reduced, d > 0
    static array<T, 3> frac(T x, T y, T d) {
        if (d < 0) { x = -x; y = -y; d = -d; }
        T g = max(gcd(gcd(x, y), d), T(1));
        return {x / g, y / g, d / g};}
    // D: distinct vertices; R: the feet of the altitudes from a, b, c
    array<array<T, 3>, 3> altitudeFeet() const {
        auto f = [](PLite<T> p, PLite<T> u, PLite<T> v) {
            auto e = v - u; T t = (p - u).dot(e), d = e.dot(e);
            return frac(u.x * d + e.x * t, u.y * d + e.y * t, d);};
        return {f(a, b, c), f(b, c, a), f(c, a, b)};}
    // R: {numerator, denominator} of the squared lengths of the medians from a, b, c
    array<pair<T, T>, 3> medians2() const {
        auto m = [](PLite<T> p, PLite<T> u, PLite<T> v) { auto w = (u - p) + (v - p); return pair{w.dot(w), T(4)}; };
        return {m(a, b, c), m(b, c, a), m(c, a, b)};}
    // R: the midpoints of the sides opposite a, b, c
    array<array<T, 3>, 3> medianFeet() const {
        auto m = [](PLite<T> u, PLite<T> v) { return frac(u.x + v.x, u.y + v.y, 2); };
        return {m(b, c), m(c, a), m(a, b)};}
    array<T, 3> centroid() const { return frac(a.x + b.x + c.x, a.y + b.y + c.y, 3); }
    // D: nonzero area
    array<T, 3> circumcenter() const {
        auto u = b - a, v = c - a; T z = 2 * u.cross(v), s = u.dot(u), t = v.dot(v);
        return frac(a.x * z + v.y * s - u.y * t, a.y * z - v.x * s + u.x * t, z);}
    // D: nonzero area
    array<T, 3> orthocenter() const {
        auto o = circumcenter();
        return frac((a.x + b.x + c.x) * o[2] - 2 * o[0], (a.y + b.y + c.y) * o[2] - 2 * o[1], o[2]);}
    // R: -1 inside, 0 on the boundary, 1 outside the closed triangle
    int locate(PLite<T> p) const {
        auto side = [&](PLite<T> u, PLite<T> v) { T s = (v - u).cross(p - u); return (s > 0) - (s < 0); };
        auto on = [&](PLite<T> u, PLite<T> v) { return side(u, v) == 0 && (u - p).dot(v - p) <= 0; };
        int o = orient();
        if (!o) { return !on(a, b) && !on(b, c); }
        int ab = side(a, b) * o, bc = side(b, c) * o, ca = side(c, a) * o;
        return min({ab, bc, ca}) < 0 ? 1 : ab && bc && ca ? -1 : 0;}
    // E: w, d = the weights of p over a, b, c scaled by d > 0; N: false for zero area, w and d unchanged
    bool barycentric(PLite<T> p, array<T, 3> &w, T &d) const {
        T z = area2();
        if (z == 0) { return false; }
        w = {(b - p).cross(c - p), (c - p).cross(a - p), (a - p).cross(b - p)}; d = z;
        if (d < 0) { d = -d; for (T &x : w) { x = -x; } }
        return true;}

    template<typename O> friend void debugView(const Triangle2Lite &t, O &out) { out("a", t.a); out("b", t.b); out("c", t.c); }
};
