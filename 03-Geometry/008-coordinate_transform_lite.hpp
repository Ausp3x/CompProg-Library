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
// D: floating T, finite values, angles in counterclockwise radians
template<typename T> struct Affine2ApproxLite {
    // a, b, c, d = the linear part of the rounded map p -> [[a, b], [c, d]] * p + t
    T a = 1, b = 0, c = 0, d = 1;
    PLite<T> t{};

    // --- CONSTRUCTION ---

    static Affine2ApproxLite translation(PLite<T> v) { return {1, 0, 0, 1, v}; }
    // R: the scaling of the axes by x and y about center
    static Affine2ApproxLite scaling(T x, T y, PLite<T> center = {}) { return {x, 0, 0, y, {center.x * (1 - x), center.y * (1 - y)}}; }
    // R: the counterclockwise rotation by angle radians about center
    static Affine2ApproxLite rotation(T angle, PLite<T> center = {}) {
        T co = std::cos(angle), si = std::sin(angle);
        Affine2ApproxLite r{co, -si, si, co}; r.t = center - r.applyVector(center); return r;}
    // D: p != q; R: the orthogonal projection onto the line through p and q
    static Affine2ApproxLite projection(PLite<T> p, PLite<T> q) {
        auto v = q - p; v = v / std::hypot(v.x, v.y);
        Affine2ApproxLite r{v.x * v.x, v.x * v.y, v.x * v.y, v.y * v.y};
        r.t = p - r.applyVector(p); return r;}
    // D: p != q; R: the reflection in the line through p and q
    static Affine2ApproxLite reflection(PLite<T> p, PLite<T> q) {
        auto r = projection(p, q);
        return {2 * r.a - 1, 2 * r.b, 2 * r.c, 2 * r.d - 1, r.t * 2};}
    // D: p != q; R: the direct similarity mapping p to u and q to v
    static Affine2ApproxLite similarity(PLite<T> p, PLite<T> q, PLite<T> u, PLite<T> v) {
        auto x = q - p, y = v - u; T len = std::hypot(x.x, x.y);
        x = x / len; y = y / len; T co = x.dot(y), si = x.cross(y);
        Affine2ApproxLite r{co, -si, si, co}; r.t = u - r.applyVector(p); return r;}

    // --- QUERIES ---

    PLite<T> applyPoint(PLite<T> p) const { return applyVector(p) + t; }
    PLite<T> applyVector(PLite<T> v) const { return {a * v.x + b * v.y, c * v.x + d * v.y}; }
    // D: a nonzero image; R: the unit image of the direction v
    PLite<T> applyDirection(PLite<T> v) const { auto w = applyVector(v); return w / std::hypot(w.x, w.y); }
    // R: the images of both ends of a segment, ray or line s
    array<PLite<T>, 2> applyLinear(const array<PLite<T>, 2> &s) const { return {applyPoint(s[0]), applyPoint(s[1])}; }
    // E: out = the image of the line l[0] * x + l[1] * y = l[2], its positive side kept; N: false as inverse, out unchanged
    bool applyLine(const array<T, 3> &l, array<T, 3> &out) const {
        Affine2ApproxLite g;
        if (!inverse(g)) { return false; }
        T x = g.a * l[0] + g.c * l[1], y = g.b * l[0] + g.d * l[1];
        out = {x, y, l[2] + x * t.x + y * t.y}; return true;}
    // R: the image of the homogeneous point p, p[2] kept
    array<T, 3> applyHomogeneous(const array<T, 3> &p) const {
        return {a * p[0] + b * p[1] + t.x * p[2], c * p[0] + d * p[1] + t.y * p[2], p[2]};}
    T determinant() const { return a * d - b * c; }
    // R: the computed sign of the determinant
    int orientation() const { return (determinant() > 0) - (determinant() < 0); }
    // E: out = the inverse map; N: false for a computed zero determinant, out unchanged
    bool inverse(Affine2ApproxLite &out) const {
        T det = determinant();
        if (det == 0) { return false; }
        Affine2ApproxLite r{d / det, -b / det, -c / det, a / det};
        r.t = r.applyVector(t) * -1; out = r; return true;}

    // --- OPERATORS ---

    bool operator==(const Affine2ApproxLite &) const = default;
    // R: the map applying g first, then f
    friend Affine2ApproxLite operator*(const Affine2ApproxLite &f, const Affine2ApproxLite &g) {
        return {f.a * g.a + f.b * g.c, f.a * g.b + f.b * g.d, f.c * g.a + f.d * g.c, f.c * g.b + f.d * g.d, f.applyPoint(g.t)};}
    template<typename O> friend void debugView(const Affine2ApproxLite &f, O &out) {
        out("a", f.a); out("b", f.b); out("c", f.c); out("d", f.d); out("t", f.t);}
};

// T: O(1); M: O(1)
// D: R a field, as a fraction type
template<typename R> struct Affine2Lite {
    // a, b, c, d = the linear part of the exact map p -> [[a, b], [c, d]] * p + (tx, ty)
    R a{1}, b{}, c{}, d{1}, tx{}, ty{};

    // --- CONSTRUCTION ---

    static Affine2Lite translation(PLite<R> v) { return {R(1), R(), R(), R(1), v.x, v.y}; }
    // R: the scaling of the axes by x and y about center
    static Affine2Lite scaling(R x, R y, PLite<R> center = {}) {
        return {x, R(), R(), y, center.x * (R(1) - x), center.y * (R(1) - y)};}
    // R: the same linear part with the translation that maps p to u
    Affine2Lite fixing(PLite<R> p, PLite<R> u) const { auto v = applyVector(p); return {a, b, c, d, u.x - v.x, u.y - v.y}; }
    // D: co^2 + si^2 = 1; R: the counterclockwise rotation with cosine co and sine si about center
    static Affine2Lite rotation(R co, R si, PLite<R> center = {}) { return Affine2Lite{co, -si, si, co}.fixing(center, center); }
    // D: p != q; R: the orthogonal projection onto the line through p and q
    static Affine2Lite projection(PLite<R> p, PLite<R> q) {
        auto v = q - p; R len2 = v.dot(v);
        return Affine2Lite{v.x * v.x / len2, v.x * v.y / len2, v.x * v.y / len2, v.y * v.y / len2}.fixing(p, p);}
    // D: p != q; R: the reflection in the line through p and q
    static Affine2Lite reflection(PLite<R> p, PLite<R> q) {
        auto f = projection(p, q);
        return {f.a + f.a - R(1), f.b + f.b, f.c + f.c, f.d + f.d - R(1), f.tx + f.tx, f.ty + f.ty};}
    // D: p != q; R: the direct similarity mapping p to u and q to v
    static Affine2Lite similarity(PLite<R> p, PLite<R> q, PLite<R> u, PLite<R> v) {
        auto x = q - p, y = v - u; R len2 = x.dot(x), co = x.dot(y) / len2, si = x.cross(y) / len2;
        return Affine2Lite{co, -si, si, co}.fixing(p, u);}

    // --- APPLYING THE MAP ---

    PLite<R> applyPoint(PLite<R> p) const { auto v = applyVector(p); return {v.x + tx, v.y + ty}; }
    PLite<R> applyVector(PLite<R> v) const { return {a * v.x + b * v.y, c * v.x + d * v.y}; }
    // R: the images of both ends of a segment, ray or line s
    array<PLite<R>, 2> applyLinear(const array<PLite<R>, 2> &s) const { return {applyPoint(s[0]), applyPoint(s[1])}; }
    // E: out = the image of the line l[0] * x + l[1] * y = l[2], its positive side kept; N: false as inverse, out unchanged
    bool applyLine(const array<R, 3> &l, array<R, 3> &out) const {
        Affine2Lite g;
        if (!inverse(g)) { return false; }
        R x = g.a * l[0] + g.c * l[1], y = g.b * l[0] + g.d * l[1];
        out = {x, y, l[2] + x * tx + y * ty}; return true;}

    // --- DETERMINANT AND INVERSE ---

    R determinant() const { return a * d - b * c; }
    // E: out = the inverse map; N: false for a zero determinant, out unchanged
    bool inverse(Affine2Lite &out) const {
        R det = determinant();
        if (det == R()) { return false; }
        out = Affine2Lite{d / det, -b / det, -c / det, a / det}.fixing({tx, ty}, {}); return true;}

    // --- KIND OF MAP ---

    bool isTranslation() const { return a == R(1) && b == R() && c == R() && d == R(1); }
    bool isScaling() const { return b == R() && c == R() && (a != R(1) || tx == R()) && (d != R(1) || ty == R()); }
    bool isRotation() const { return isSimilarity() && a * a + c * c == R(1) && (a != R(1) || (tx == R() && ty == R())); }
    bool isProjection() const {
        return b == c && a + d == R(1) && a * d == b * b && a * tx + b * ty == R() && c * tx + d * ty == R();}
    bool isReflection() const {
        return a == -d && b == c && a * a + b * b == R(1) && (a + R(1)) * tx + b * ty == R()
               && c * tx + (d + R(1)) * ty == R();}
    bool isSimilarity() const { return a == d && b == -c; }

    // --- OPERATORS ---

    bool operator==(const Affine2Lite &) const = default;
    // R: the map applying g first, then f
    friend Affine2Lite operator*(const Affine2Lite &f, const Affine2Lite &g) {
        auto t = f.applyPoint({g.tx, g.ty});
        return {f.a * g.a + f.b * g.c, f.a * g.b + f.b * g.d, f.c * g.a + f.d * g.c, f.c * g.b + f.d * g.d, t.x, t.y};}
    template<typename O> friend void debugView(const Affine2Lite &f, O &out) {
        out("a", f.a); out("b", f.b); out("c", f.c); out("d", f.d); out("tx", f.tx); out("ty", f.ty);}
};
