#pragma once
#include "../01-Core/01-template.hpp"
#include "../01-Core/10-infintmini.hpp"
#include "../01-Core/11-rational.hpp"
#include "001-point.hpp"
#include "002-line_segment.hpp"
#include "006-circle.hpp"
#include "008-coordinate_transform.hpp"


// --- APPROXIMATE TRIANGLES ---

// T: O(1); M: O(1)
// D: finite vertices, signs as computed, no epsilon
struct TriangleApprox {
    dpoint a{}, b{}, c{};

    // --- CONSTRUCTION ---

    TriangleApprox(dpoint a = {}, dpoint b = {}, dpoint c = {}) : a(a), b(b), c(c) {
        circle_detail::valid(a); circle_detail::valid(b); circle_detail::valid(c);}

    // --- SIZE AND SHAPE ---

    // R: twice the signed area, positive counterclockwise
    long double area2() const { return cross(b - a, c - a); }
    long double area() const { return std::abs(area2()) / 2; }
    // R: the lengths of the sides opposite a, b, c
    array<long double, 3> sides() const {
        return {circle_detail::length(c - b), circle_detail::length(a - c), circle_detail::length(b - a)};}
    long double perimeter() const { auto s = sides(); return s[0] + s[1] + s[2]; }
    // D: distinct vertices; R: the angles at a, b, c in radians
    array<long double, 3> angles() const {
        return {angleApprox(b - a, c - a), angleApprox(c - b, a - b), angleApprox(a - c, b - c)};}

    // --- ALTITUDES AND MEDIANS ---

    // D: distinct vertices; R: the distances from a, b, c to the lines of the opposite sides
    array<long double, 3> altitudes() const {
        auto h = [](dpoint p, dpoint u, dpoint v) {
            dpoint e = v - u; long double s = cross(e, p - u), l = circle_detail::length(e);
            assert(l > 0 && std::isfinite(l) && std::isfinite(s)); return abs(s) / l;};
        return {h(a, b, c), h(b, c, a), h(c, a, b)};}
    // D: distinct vertices; R: the feet of the altitudes from a, b, c
    array<dpoint, 3> altitudeFeet() const {
        auto f = [](dpoint p, dpoint u, dpoint v) {
            dpoint e = v - u; long double l = circle_detail::length(e);
            assert(l > 0 && std::isfinite(l)); dpoint d = e / l; long double t = dot(p - u, d);
            assert(std::isfinite(t)); return u + d * t;};
        return {f(a, b, c), f(b, c, a), f(c, a, b)};}
    // R: the lengths of the medians from a, b, c
    array<long double, 3> medians() const {
        return {circle_detail::length((b - a) + (c - a)) / 2, circle_detail::length((c - b) + (a - b)) / 2,
                circle_detail::length((a - c) + (b - c)) / 2};}
    // R: the midpoints of the sides opposite a, b, c
    array<dpoint, 3> medianFeet() const { return {(b + c) / 2.L, (c + a) / 2.L, (a + b) / 2.L}; }

    // --- CENTRES AND CIRCLES ---

    dpoint centroid() const { return a + ((b - a) + (c - a)) / 3.L; }
    // N: false for a computed zero area, out unchanged
    bool circumcircleApprox(CircleApprox &out) const { return ::circumcircleApprox(a, b, c, out); }
    // N: false for a computed zero area, out unchanged
    bool orthocenter(dpoint &out) const {
        CircleApprox q; if (!circumcircleApprox(q)) { return false; }
        out = a + ((b - a) + (c - a) - (q.c - a) * 2.L); return true;}
    // N: false for a computed zero area, out unchanged
    bool incircleApprox(CircleApprox &out) const { return ::incircleApprox(a, b, c, out); }
    // D: opposite in [0, 3); E: out = the excircle opposite that vertex; N: false for a computed zero area, out unchanged
    bool excircle(int opposite, CircleApprox &out) const {
        assert(0 <= opposite && opposite < 3);
        array<dpoint, 3> p{a, b, c}; dpoint o = p[opposite];
        dpoint u = p[(opposite + 1) % 3] - o, v = p[(opposite + 2) % 3] - o;
        long double s = cross(u, v), w = dot(u, v);
        if (s == 0) { return false; }
        long double x = circle_detail::length(v), y = circle_detail::length(u), z = circle_detail::length(v - u);
        long double g = w >= 0 ? x * y + w : s / (x * y - w) * s;
        assert(std::isnormal(g)); long double k = (x + y + z) / (2 * g);
        out = CircleApprox(o + (u * x + v * y) * k, std::abs(s) * k); return true;}
    // N: false for a computed zero area, out unchanged
    bool ninePointCircle(CircleApprox &out) const {
        CircleApprox q; if (!circumcircleApprox(q)) { return false; }
        dpoint v = q.c - a;
        out = CircleApprox(a + ((b - a) + (c - a) - v) / 2.L, q.r / 2); return true;}

    // --- POINTS AND COORDINATES ---

    // E: out = the weights of p over a, b, c, summing to 1; N: false for a computed zero area, out unchanged
    bool barycentric(dpoint p, array<long double, 3> &out) const {
        circle_detail::valid(p); long double d = area2();
        if (d == 0) { return false; }
        out = {cross(b - p, c - p) / d, cross(c - p, a - p) / d, cross(a - p, b - p) / d};
        return true;}
    // D: finite weights; E: out = the point of weights w; N: false for a computed zero weight sum, out unchanged
    bool fromBarycentric(array<long double, 3> w, dpoint &out) const {
        for ([[maybe_unused]] long double x : w) { assert(std::isfinite(x)); }
        long double d = w[0] + w[1] + w[2];
        if (d == 0) { return false; }
        out = a + (b - a) * (w[1] / d) + (c - a) * (w[2] / d); return true;}
    TriangleApprox transform(const Affine2Approx &f) const { return {f.applyPoint(a), f.applyPoint(b), f.applyPoint(c)}; }

    // --- OPERATORS ---

    friend ostream &operator<<(ostream &os, const TriangleApprox &t) { return os << t.a << ' ' << t.b << ' ' << t.c; }
    template<typename O> friend void debugView(const TriangleApprox &t, O &out) { out("a", t.a); out("b", t.b); out("c", t.c); }
};

// T: O(1); M: O(1)
// D: finite sides >= 0 in any order; E: out = the area, 0 on equality; N: false for no such triangle, out unchanged
inline bool heronAreaApprox(long double a, long double b, long double c, long double &out) {
    assert(std::isfinite(a) && std::isfinite(b) && std::isfinite(c) && a >= 0 && b >= 0 && c >= 0);
    if (a < b) { swap(a, b); } if (b < c) { swap(b, c); } if (a < b) { swap(a, b); }
    long double gap = c - (a - b);
    if (gap < 0) { return false; }
    if (gap == 0) { out = 0; return true; }
    array<long double, 4> f{a + (b + c), gap, c + (a - b), a + (b - c)};
    long double m = 1; int e = 0;
    for (long double x : f) {
        assert(std::isfinite(x) && x > 0); int k;
        m *= std::frexp(x, &k); e += k;}
    if (e % 2) { m *= 2; --e; }
    long double area = std::scalbn(std::sqrt(m), e / 2 - 2);
    assert(std::isfinite(area) && area > 0); out = area; return true;}


// --- EXACT TRIANGLES ---

// T: O(1); M: O(1)
struct Barycentric2 {
    // w = the weights of the vertices a, b, c scaled by d, w[0] + w[1] + w[2] = d > 0, not reduced
    array<lll, 3> w{1, 0, 0};
    lll d = 1;
    // R: the weights w[i] / d
    array<long double, 3> approx() const {
        long double q = static_cast<long double>(d);
        return {static_cast<long double>(w[0]) / q, static_cast<long double>(w[1]) / q, static_cast<long double>(w[2]) / q};}
    friend ostream &operator<<(ostream &os, const Barycentric2 &x) {
        return os << x.w[0] << ' ' << x.w[1] << ' ' << x.w[2] << ' ' << x.d;}
    template<typename O> friend void debugView(const Barycentric2 &x, O &out) { out("w", x.w); out("d", x.d); }
};

// T: O(log(C)), O(1) for integral results; M: O(1)
// D: abs(coordinate) <= 10^9, C = 6.4 * 10^37 the bound of a rational part
struct Triangle2 {
    point a{}, b{}, c{};

    // --- CONSTRUCTION ---

    Triangle2(point a = {}, point b = {}, point c = {}) : a(a), b(b), c(c) {
        linear_detail::check(a); linear_detail::check(b); linear_detail::check(c);}

    // --- SIZE AND SHAPE ---

    // R: twice the signed area, positive counterclockwise
    lll area2() const { return cross(b - a, c - a); }
    int orient() const { return ::orient(a, b, c); }
    long double areaApprox() const { return std::abs(static_cast<long double>(area2())) / 2; }
    // D: nonzero area; R: 1 acute, 0 right, -1 obtuse
    int angleKind() const {
        assert(area2() != 0);
        lll m = min({dot(b - a, c - a), dot(c - b, a - b), dot(a - c, b - c)});
        return (m > 0) - (m < 0);}

    // --- ALTITUDES AND MEDIANS ---

    // D: distinct vertices, Q not Rational<lng>; R: the squared distances from a, b, c to the opposite side lines
    template<typename Q = Rational<lll>> array<Q, 3> altitudes2() const {
        static_assert(!std::same_as<Q, Rational<lng>>, "altitudes2 needs Rational<lll> or a big-integer Rational");
        assert(a != b && b != c && c != a);
        auto h = [](point p, point u, point v) { return linearDistance2<Q>(Linear2::segment(p, p), Linear2::line(u, v)); };
        return {h(a, b, c), h(b, c, a), h(c, a, b)};}
    // D: distinct vertices; R: the feet of the altitudes from a, b, c
    array<RationalPoint2, 3> altitudeFeet() const {
        assert(a != b && b != c && c != a);
        auto f = [](point p, point u, point v) {
            point e = v - u; lll t = dot(p - u, e), d = norm2(e);
            return RationalPoint2(u.x * d + e.x * t, u.y * d + e.y * t, d);};
        return {f(a, b, c), f(b, c, a), f(c, a, b)};}
    // D: Q not Rational<lng>; R: the squared lengths of the medians from a, b, c
    template<typename Q = Rational<lll>> array<Q, 3> medians2() const {
        static_assert(!std::same_as<Q, Rational<lng>>, "medians2 needs Rational<lll> or a big-integer Rational");
        auto m = [](point p, point u, point v) { return Q(norm2((u - p) + (v - p)), 4); };
        return {m(a, b, c), m(b, c, a), m(c, a, b)};}
    // R: the midpoints of the sides opposite a, b, c
    array<RationalPoint2, 3> medianFeet() const {
        auto m = [](point u, point v) { return RationalPoint2(lll(u.x) + v.x, lll(u.y) + v.y, 2); };
        return {m(b, c), m(c, a), m(a, b)};}

    // --- CENTRES AND CIRCLES ---

    RationalPoint2 centroid() const { return {lll(a.x) + b.x + c.x, lll(a.y) + b.y + c.y, 3}; }
    // D: nonzero area
    RationalPoint2 circumcenter() const {
        point u = b - a, v = c - a; lll z = 2 * cross(u, v), s = norm2(u), t = norm2(v);
        assert(z != 0);
        return {a.x * z + v.y * s - u.y * t, a.y * z - v.x * s + u.x * t, z};}
    // D: nonzero area, I a big integer; R: the squared circumradius
    template<typename I = InfIntMini> Rational<I> circumradius2() const {
        static_assert(!std::is_integral_v<I>, "circumradius2 needs a big integer type");
        lll z = area2(); assert(z != 0);
        return Rational<I>(I(norm2(b - a)) * I(norm2(c - a)) * I(norm2(c - b)), I(4) * I(z * z));}
    // D: nonzero area
    RationalPoint2 orthocenter() const {
        RationalPoint2 o = circumcenter();
        return {(lll(a.x) + b.x + c.x) * o.d - 2 * o.x, (lll(a.y) + b.y + c.y) * o.d - 2 * o.y, o.d};}

    // --- POINTS AND COORDINATES ---

    // R: -1 inside, 0 on the boundary, 1 outside the closed triangle
    int locate(point p) const {
        linear_detail::check(p); int o = orient();
        if (!o) { return !contains(Linear2::segment(a, b), p) && !contains(Linear2::segment(b, c), p); }
        int ab = ::orient(a, b, p) * o, bc = ::orient(b, c, p) * o, ca = ::orient(c, a, p) * o;
        return min({ab, bc, ca}) < 0 ? 1 : ab && bc && ca ? -1 : 0;}
    // E: out = the weights of p over a, b, c; N: false for zero area, out unchanged
    bool barycentric(point p, Barycentric2 &out) const {
        linear_detail::check(p); lll d = area2();
        if (d == 0) { return false; }
        array<lll, 3> w{cross(b - p, c - p), cross(c - p, a - p), cross(a - p, b - p)};
        if (d < 0) { d = -d; for (lll &x : w) { x = -x; } }
        out = {w, d}; return true;}
    TriangleApprox approx() const { return {a.cast<long double>(), b.cast<long double>(), c.cast<long double>()}; }

    // --- OPERATORS ---

    friend ostream &operator<<(ostream &os, const Triangle2 &t) { return os << t.a << ' ' << t.b << ' ' << t.c; }
    template<typename O> friend void debugView(const Triangle2 &t, O &out) { out("a", t.a); out("b", t.b); out("c", t.c); }
};
