#pragma once
#include "../01-Core/01-template.hpp"
#include "../01-Core/11-rational.hpp"
#include "001-point.hpp"


// --- APPROXIMATE MAPS ---

// T: O(1); M: O(1)
// D: finite values, angles in counterclockwise radians
struct Affine2Approx {
    // a, b, c, d = the linear part of the rounded map p -> [[a, b], [c, d]] * p + t
    long double a = 1, b = 0, c = 0, d = 1;
    dpoint t{};

    // --- CONSTRUCTION ---

    static Affine2Approx translation(dpoint v) { return {1, 0, 0, 1, v}; }
    // R: the scaling of the axes by x and y about center
    static Affine2Approx scaling(long double x, long double y, dpoint center = {}) {
        return {x, 0, 0, y, {center.x * (1 - x), center.y * (1 - y)}};}
    // D: finite angle; R: the counterclockwise rotation by angle radians about center
    static Affine2Approx rotation(long double angle, dpoint center = {}) {
        assert(std::isfinite(angle));
        long double co = std::cos(angle), si = std::sin(angle);
        Affine2Approx r{co, -si, si, co}; r.t = center - r.applyVector(center); return r;}
    // D: p != q; R: the orthogonal projection onto the line through p and q
    static Affine2Approx projection(dpoint p, dpoint q) {
        auto v = q - p; long double len = std::hypot(v.x, v.y);
        assert(len > 0 && std::isfinite(len)); v /= len;
        Affine2Approx r{v.x * v.x, v.x * v.y, v.x * v.y, v.y * v.y};
        r.t = p - r.applyVector(p); return r;}
    // D: p != q; R: the reflection in the line through p and q
    static Affine2Approx reflection(dpoint p, dpoint q) {
        auto r = projection(p, q);
        return {2 * r.a - 1, 2 * r.b, 2 * r.c, 2 * r.d - 1, 2.L * r.t};}
    // D: p != q; R: the direct similarity mapping p to u and q to v
    static Affine2Approx similarity(dpoint p, dpoint q, dpoint u, dpoint v) {
        auto x = q - p, y = v - u; long double len = std::hypot(x.x, x.y);
        assert(len > 0 && std::isfinite(len)); x /= len; y /= len;
        long double co = dot(x, y), si = cross(x, y);
        Affine2Approx r{co, -si, si, co}; r.t = u - r.applyVector(p); return r;}

    // --- QUERIES ---

    dpoint applyPoint(dpoint p) const { return applyVector(p) + t; }
    dpoint applyVector(dpoint v) const { return {a * v.x + b * v.y, c * v.x + d * v.y}; }
    // D: a nonzero image; R: the unit image of the direction v
    dpoint applyDirection(dpoint v) const { return unitApprox(applyVector(v)); }
    // R: the images of both ends of a segment, ray or line s
    array<dpoint, 2> applyLinear(const array<dpoint, 2> &s) const { return {applyPoint(s[0]), applyPoint(s[1])}; }
    // E: out = the image of the line l[0] * x + l[1] * y = l[2], its positive side kept; N: false as inverse, out unchanged
    bool applyLine(const array<long double, 3> &l, array<long double, 3> &out) const {
        Affine2Approx g;
        if (!inverse(g)) { return false; }
        long double x = g.a * l[0] + g.c * l[1], y = g.b * l[0] + g.d * l[1];
        out = {x, y, l[2] + x * t.x + y * t.y}; return true;}
    // R: the image of the homogeneous point p, p.z kept
    Point3<long double> applyHomogeneous(Point3<long double> p) const {
        return {a * p.x + b * p.y + t.x * p.z, c * p.x + d * p.y + t.y * p.z, p.z};}
    long double determinant() const { return a * d - b * c; }
    // R: the computed sign of the determinant
    int orientation() const { return geometry_detail::sign(determinant()); }
    // E: out = the inverse map; N: false for a computed zero determinant, out unchanged
    bool inverse(Affine2Approx &out) const {
        long double det = determinant();
        if (det == 0) { return false; }
        Affine2Approx r{d / det, -b / det, -c / det, a / det};
        r.t = -r.applyVector(t); out = r; return true;}

    // --- OPERATORS ---

    friend bool operator==(const Affine2Approx &, const Affine2Approx &) = default;
    // R: the map applying g first, then f
    friend Affine2Approx operator*(const Affine2Approx &f, const Affine2Approx &g) {
        return {f.a * g.a + f.b * g.c, f.a * g.b + f.b * g.d,
                f.c * g.a + f.d * g.c, f.c * g.b + f.d * g.d, f.applyPoint(g.t)};}
    friend ostream &operator<<(ostream &os, const Affine2Approx &f) {
        return os << f.a << ' ' << f.b << ' ' << f.c << ' ' << f.d << ' ' << f.t;}
    template<typename O> friend void debugView(const Affine2Approx &f, O &out) {
        out("a", f.a); out("b", f.b); out("c", f.c); out("d", f.d); out("t", f.t);}
};

// T: O(1); M: O(1)
// E: out = (p.x / p.z, p.y / p.z); N: false for p.z = 0, out unchanged
inline bool cartesianApprox(Point3<long double> p, dpoint &out) {
    if (p.z == 0) { return false; }
    out = {p.x / p.z, p.y / p.z}; return true;}

// T: O(1); M: O(1)
// D: finite angle; R: p rotated counterclockwise by angle radians about center
inline dpoint rotateApprox(dpoint p, long double angle, dpoint center = {}) {
    return Affine2Approx::rotation(angle, center).applyPoint(p);}


// --- EXACT MAPS ---

// T: O(1); M: O(1)
// D: R a field, the bounds counting operations of R, Rational<lll> asserting on overflow, points {x, y}
template<typename R = Rational<lll>> struct Affine2 {
    // a, b, c, d = the linear part of the exact map p -> [[a, b], [c, d]] * p + (tx, ty)
    R a{1}, b{}, c{}, d{1}, tx{}, ty{};

    // --- CONSTRUCTION ---

    static Affine2 translation(const array<R, 2> &v) { return {R(1), R(), R(), R(1), v[0], v[1]}; }
    // R: the scaling of the axes by x and y about center
    static Affine2 scaling(const R &x, const R &y, const array<R, 2> &center = {}) {
        return {x, R(), R(), y, center[0] * (R(1) - x), center[1] * (R(1) - y)};}
    // D: co^2 + si^2 = 1; R: the counterclockwise rotation with cosine co and sine si about center
    static Affine2 rotation(const R &co, const R &si, const array<R, 2> &center = {}) {
        assert(co * co + si * si == R(1));
        return Affine2{co, -si, si, co}.fixing(center, center);}
    // D: p != q; R: the orthogonal projection onto the line through p and q
    static Affine2 projection(const array<R, 2> &p, const array<R, 2> &q) {
        R x = q[0] - p[0], y = q[1] - p[1], len2 = x * x + y * y;
        assert(len2 != R());
        return Affine2{x * x / len2, x * y / len2, x * y / len2, y * y / len2}.fixing(p, p);}
    // D: p != q; R: the reflection in the line through p and q
    static Affine2 reflection(const array<R, 2> &p, const array<R, 2> &q) {
        auto f = projection(p, q);
        return {f.a + f.a - R(1), f.b + f.b, f.c + f.c, f.d + f.d - R(1), f.tx + f.tx, f.ty + f.ty};}
    // D: p != q; R: the direct similarity mapping p to u and q to v
    static Affine2 similarity(const array<R, 2> &p, const array<R, 2> &q, const array<R, 2> &u, const array<R, 2> &v) {
        R x = q[0] - p[0], y = q[1] - p[1], z = v[0] - u[0], w = v[1] - u[1], len2 = x * x + y * y;
        assert(len2 != R());
        R co = (x * z + y * w) / len2, si = (x * w - y * z) / len2;
        return Affine2{co, -si, si, co}.fixing(p, u);}

    // --- APPLYING THE MAP ---

    array<R, 2> applyPoint(const array<R, 2> &p) const { auto v = applyVector(p); return {v[0] + tx, v[1] + ty}; }
    array<R, 2> applyVector(const array<R, 2> &v) const { return {a * v[0] + b * v[1], c * v[0] + d * v[1]}; }
    // R: the images of both ends of a segment, ray or line s
    array<array<R, 2>, 2> applyLinear(const array<array<R, 2>, 2> &s) const { return {applyPoint(s[0]), applyPoint(s[1])}; }
    // E: out = the image of the line l[0] * x + l[1] * y = l[2], its positive side kept; N: false as inverse, out unchanged
    bool applyLine(const array<R, 3> &l, array<R, 3> &out) const {
        Affine2 g;
        if (!inverse(g)) { return false; }
        R x = g.a * l[0] + g.c * l[1], y = g.b * l[0] + g.d * l[1];
        out = {x, y, l[2] + x * tx + y * ty}; return true;}

    // --- DETERMINANT AND INVERSE ---

    R determinant() const { return a * d - b * c; }
    // E: out = the inverse map; N: false for a zero determinant, out unchanged
    bool inverse(Affine2 &out) const {
        R det = determinant();
        if (det == R()) { return false; }
        out = Affine2{d / det, -b / det, -c / det, a / det}.fixing({tx, ty}, {}); return true;}

    // --- KIND OF MAP ---

    bool isTranslation() const { return a == R(1) && b == R() && c == R() && d == R(1); }
    bool isScaling() const { return b == R() && c == R() && (a != R(1) || tx == R()) && (d != R(1) || ty == R()); }
    bool isRotation() const { return isSimilarity() && a * a + c * c == R(1) && (a != R(1) || (tx == R() && ty == R())); }
    bool isProjection() const {
        return b == c && a + d == R(1) && a * d == b * b && a * tx + b * ty == R() && c * tx + d * ty == R();}
    bool isReflection() const {
        return a == -d && b == c && a * a + b * b == R(1) && (a + R(1)) * tx + b * ty == R() && c * tx + (d + R(1)) * ty == R();}
    bool isSimilarity() const { return a == d && b == -c; }

    // --- OPERATORS ---

    friend bool operator==(const Affine2 &, const Affine2 &) = default;
    // R: the map applying g first, then f
    friend Affine2 operator*(const Affine2 &f, const Affine2 &g) {
        auto t = f.applyPoint({g.tx, g.ty});
        return {f.a * g.a + f.b * g.c, f.a * g.b + f.b * g.d, f.c * g.a + f.d * g.c, f.c * g.b + f.d * g.d, t[0], t[1]};}
    friend ostream &operator<<(ostream &os, const Affine2 &f) requires requires(R v) { os << v; } {
        return os << f.a << ' ' << f.b << ' ' << f.c << ' ' << f.d << ' ' << f.tx << ' ' << f.ty;}
    template<typename O> friend void debugView(const Affine2 &f, O &out) {
        out("a", f.a); out("b", f.b); out("c", f.c); out("d", f.d); out("tx", f.tx); out("ty", f.ty);}

protected:
    // R: the same linear part with the translation that maps p to u
    Affine2 fixing(const array<R, 2> &p, const array<R, 2> &u) const {
        auto v = applyVector(p);
        return {a, b, c, d, u[0] - v[0], u[1] - v[1]};}
};
