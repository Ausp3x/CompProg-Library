#pragma once
#include "../01-Core/01-template.hpp"
#include "../01-Core/11-rational.hpp"
#include "../05-Mathematics/001-mod_arithmetic.hpp"
#include "001-point.hpp"

// T: O(log(C)), O(1) for approx and ==; M: O(1)
// D: C = max(abs(x), abs(y), abs(d)), d != 0, no component the lll minimum; R: exact (x / d, y / d), d > 0, gcd 1
struct RationalPoint2 {
    lll x = 0, y = 0, d = 1;
    RationalPoint2() = default;
    RationalPoint2(lll x, lll y, lll d = 1) {
        assert(d && x != std::numeric_limits<lll>::min() && y != std::numeric_limits<lll>::min() && d != std::numeric_limits<lll>::min());
        if (d < 0) { x = -x; y = -y; d = -d; }
        lll g = max(gcd(gcd(x, y), d), lll(1)); // guard
        this->x = x / g; this->y = y / g; this->d = d / g;}
    RationalPoint2(point p) : RationalPoint2(p.x, p.y) {}
    dpoint approx() const {
        return {static_cast<long double>(x) / static_cast<long double>(d), static_cast<long double>(y) / static_cast<long double>(d)};}
    friend bool operator==(const RationalPoint2 &, const RationalPoint2 &) = default;
    template<typename W = lll>
    friend ostream &operator<<(ostream &os, const RationalPoint2 &p) requires requires(W v) { os << v; } {
        return os << W(p.x) << ' ' << W(p.y) << ' ' << W(p.d);}
    template<typename O> friend void debugView(const RationalPoint2 &p, O &out) { out("x", p.x); out("y", p.y); out("d", p.d); }
};

enum class LinearKind { Segment, Ray, Line };

// T: O(1); M: O(1)
// D: abs(coordinate) <= 10^9; R: the closed segment ab, ray from a through b or line ab, a single point for a = b
struct Linear2 {
    point a{}, b{};
    LinearKind kind = LinearKind::Segment;
    static Linear2 segment(point a, point b) { return {a, b, LinearKind::Segment}; }
    static Linear2 ray(point a, point through) { return {a, through, LinearKind::Ray}; }
    static Linear2 line(point a, point through) { return {a, through, LinearKind::Line}; }
    friend ostream &operator<<(ostream &os, const Linear2 &s) { return os << s.a << ' ' << s.b << ' ' << int(s.kind); }
    template<typename O> friend void debugView(const Linear2 &s, O &out) { out("a", s.a); out("b", s.b); out("kind", int(s.kind)); }
};

enum class IntersectionKind { Empty, Point, Segment, Ray, Line };

// T: O(1); M: O(1)
struct LinearIntersection2 {
    IntersectionKind kind = IntersectionKind::Empty;
    // p = the crossing for kind Point; overlap = the common set for kinds Segment, Ray and Line
    RationalPoint2 p{};
    Linear2 overlap{};
    template<typename W = RationalPoint2>
    friend ostream &operator<<(ostream &os, const LinearIntersection2 &r) requires requires(const W &p) { os << p; } {
        return os << int(r.kind) << ' ' << W(r.p) << ' ' << r.overlap;}
    template<typename O> friend void debugView(const LinearIntersection2 &r, O &out) {
        out("kind", int(r.kind)); out("p", r.p); out("overlap", r.overlap);}
};

namespace linear_detail {
    inline void check([[maybe_unused]] point p) {
        assert(-1000000000 <= p.x && p.x <= 1000000000 && -1000000000 <= p.y && p.y <= 1000000000);}
    inline void check(Linear2 s) {
        check(s.a); check(s.b);
        assert(s.kind == LinearKind::Segment || s.kind == LinearKind::Ray || s.kind == LinearKind::Line);}
    // D: d > 0; R: whether n / d lies in the parameter range of kind
    inline bool parameter(LinearKind kind, lll n, lll d) {
        return kind == LinearKind::Line || (n >= 0 && (kind == LinearKind::Ray || n <= d));}
    template<typename T> dpoint approximate(Point2<T> p) {
        if constexpr (std::is_integral_v<T>) {
            assert(-1000000000 <= p.x && p.x <= 1000000000 && -1000000000 <= p.y && p.y <= 1000000000);}
        else {
            assert(std::isfinite(p.x) && std::isfinite(p.y));}
        return p.template cast<long double>();}
} // namespace linear_detail

// T: O(1); M: O(1)
// D: abs(coordinate) <= 10^9
inline bool contains(Linear2 s, point p) {
    linear_detail::check(s); linear_detail::check(p);
    if (s.a == s.b) { return p == s.a; }
    if (orient(s.a, s.b, p)) { return false; }
    return linear_detail::parameter(s.kind, dot(p - s.a, s.b - s.a), norm2(s.b - s.a));}
// T: O(1); M: O(1)
// R: exact, true when either direction is 0
inline bool parallel(Linear2 s, Linear2 t) {
    linear_detail::check(s); linear_detail::check(t);
    return parallel(s.b - s.a, t.b - t.a);}
// T: O(1); M: O(1)
// R: exact, true when either direction is 0
inline bool orthogonal(Linear2 s, Linear2 t) {
    linear_detail::check(s); linear_detail::check(t);
    return dot(s.b - s.a, t.b - t.a) == 0;}
// T: O(1); M: O(1)
// R: whether all four endpoints lie on one line
inline bool collinear(Linear2 s, Linear2 t) {
    linear_detail::check(s); linear_detail::check(t);
    if (s.a != s.b) { return !orient(s.a, s.b, t.a) && !orient(s.a, s.b, t.b); }
    return !orient(t.a, t.b, s.a);}
// T: O(1); M: O(1)
// D: abs(coordinate) <= 10^9, a != b; R: +1 counterclockwise, -1 clockwise, +2 behind a, -2 beyond b, 0 on segment ab
inline int ccw(point a, point b, point c) {
    linear_detail::check(a); linear_detail::check(b); linear_detail::check(c); assert(a != b);
    if (int s = orient(a, b, c)) { return s; }
    if (contains(Linear2::segment(a, b), c)) { return 0; }
    return dot(c - a, b - a) < 0 ? 2 : -2;}

// T: O(log(C)); M: O(1)
// D: C = 24 * 10^27; R: exact, a crossing as a rational point, an overlap on input endpoints, a segment overlap sorted
inline LinearIntersection2 intersect(Linear2 s, Linear2 t) {
    linear_detail::check(s); linear_detail::check(t);
    if (s.a == s.b) { return contains(t, s.a) ? LinearIntersection2{IntersectionKind::Point, s.a, {}} : LinearIntersection2{}; }
    if (t.a == t.b) { return intersect(t, s); }
    point u = s.b - s.a, v = t.b - t.a, q = t.a - s.a;
    lll d = cross(u, v), n = cross(q, v), m = cross(q, u);
    if (d) {
        if (d < 0) { d = -d; n = -n; m = -m; }
        if (!linear_detail::parameter(s.kind, n, d) || !linear_detail::parameter(t.kind, m, d)) { return {}; }
        return {IntersectionKind::Point, {lll(s.a.x) * d + lll(u.x) * n, lll(s.a.y) * d + lll(u.y) * n, d}, {}};}
    if (m) { return {}; }
    point lo{}, hi{}; bool has_lo = false, has_hi = false;
    for (Linear2 z : {s, t}) {
        if (z.kind == LinearKind::Line) { continue; }
        if (z.kind == LinearKind::Segment || z.a < z.b) {
            point p = z.kind == LinearKind::Segment ? min(z.a, z.b) : z.a;
            if (!has_lo || lo < p) { lo = p; has_lo = true; }}
        if (z.kind == LinearKind::Segment || z.b < z.a) {
            point p = z.kind == LinearKind::Segment ? max(z.a, z.b) : z.a;
            if (!has_hi || p < hi) { hi = p; has_hi = true; }}}
    if (has_lo && has_hi) {
        if (hi < lo) { return {}; }
        if (lo == hi) { return {IntersectionKind::Point, lo, {}}; }
        return {IntersectionKind::Segment, {}, Linear2::segment(lo, hi)};}
    if (!has_lo && !has_hi) { return {IntersectionKind::Line, {}, s}; }
    point origin = has_lo ? lo : hi;
    Linear2 ray = s.kind == LinearKind::Ray && s.a == origin ? s : t;
    return {IntersectionKind::Ray, {}, ray};}

// T: O(log(C)); M: O(1)
// D: C = 24 * 10^27; R: the exact squared distance, 0 on contact
template<typename Q = Rational<lll>> Q linearDistance2(Linear2 s, Linear2 t) {
    if (intersect(s, t).kind != IntersectionKind::Empty) { return Q(0); }
    auto to = [](point p, Linear2 z) {
        point u = z.b - z.a, v = p - z.a;
        lll n = dot(v, u), d = norm2(u);
        if (d == 0 || (n < 0 && z.kind != LinearKind::Line)) { return Q(norm2(v)); }
        if (n > d && z.kind == LinearKind::Segment) { return Q(dist2(p, z.b)); }
        lll c = cross(u, v);
        return Q(c * c, d);};
    Q res = to(s.a, t);
    for (auto [z, other] : {pair{s, t}, pair{t, s}}) {
        if (z.kind != LinearKind::Line || z.a == z.b) { res = min(res, to(z.a, other)); }
        if (z.kind == LinearKind::Segment) { res = min(res, to(z.b, other)); }}
    return res;}
// T: as linearDistance2; M: O(1)
// R: sqrt(linearDistance2(s, t)) rounded
template<typename Q = Rational<lll>> long double linearDistanceApprox(Linear2 s, Linear2 t) {
    return std::sqrt(linearDistance2<Q>(s, t).toLongDouble());}

// T: O(log(C)); M: O(1)
// D: s.a != s.b, C = norm2(s.b - s.a); R: the supporting line A x + B y = K, gcd(A, B) = 1, B > 0 or (B = 0, A > 0)
inline array<lng, 3> canonicalLine(Linear2 s) {
    linear_detail::check(s); assert(s.a != s.b);
    point n = canonicalDirection(perp(s.b - s.a));
    return {n.x, n.y, n.x * s.a.x + n.y * s.a.y};}
// T: O(log(max(abs(a), abs(b)))); M: O(1)
// D: (a, b) != (0, 0); E: res = the line through its two least lattice points in [-10^9, 10^9]^2; N: false for fewer
inline bool lineFromEquation(lng a, lng b, lng c, Linear2 &res) {
    assert(a || b);
    auto [g, x, y] = extendedGcd(a, b);
    if (!g || c % g) { return false; } // guard
    lll p = a / g, q = b / g, k = c / g, lo = std::numeric_limits<lll>::min(), hi = std::numeric_limits<lll>::max();
    if (q < 0 || (q == 0 && p > 0)) { p = -p; q = -q; }
    auto fit = [&](lll z, lll s) {
        if (s < 0) { z = -z; s = -s; }
        if (s) { lo = max(lo, ceilDiv(-1000000000 - z, s)); hi = min(hi, floorDiv(1000000000 - z, s)); }
        else if (z < -1000000000 || z > 1000000000) { hi = lo; }};
    fit(k * x, q); fit(k * y, -p);
    if (hi <= lo) { return false; }
    auto at = [&](lll t) { return point{lng(k * x + t * q), lng(k * y - t * p)}; };
    res = Linear2::line(at(lo), at(lo + 1));
    return true;}

// T: O(log(C)); M: O(1)
// D: abs(coordinate) <= 10^9, C = max(abs(b.x - a.x), abs(b.y - a.y)); R: the lattice points on the closed segment ab
inline lng latticeOnSegment(point a, point b) {
    linear_detail::check(a); linear_detail::check(b);
    return gcd(b.x - a.x, b.y - a.y) + 1;}
// T: O(log(C)); M: O(1)
// D: abs(coordinate) <= 10^9, C = max(abs(b.x - a.x), abs(b.y - a.y)); R: the cells whose interior meets segment ab
inline lng gridCellsCrossed(point a, point b) {
    linear_detail::check(a); linear_detail::check(b);
    lng x = abs(b.x - a.x), y = abs(b.y - a.y);
    return x + y - gcd(x, y);}
// T: O(n); M: O(n)
// D: abs(coordinate) <= 10^9, n = max(abs(b.x - a.x), abs(b.y - a.y)); R: the 8-connected digital segment ab
inline vector<point> bresenhamLine(point a, point b) {
    linear_detail::check(a); linear_detail::check(b);
    lng dx = abs(b.x - a.x), dy = abs(b.y - a.y), sx = a.x < b.x ? 1 : -1, sy = a.y < b.y ? 1 : -1, e = dx - dy;
    point p = a; vector<point> res{a}; res.reserve(max(dx, dy) + 1);
    for (lng i = max(dx, dy); i > 0; --i) { // guard
        lng f = 2 * e;
        if (f >= -dy) { e -= dy; p.x += sx; }
        if (f <= dx) { e += dx; p.y += sy; }
        res.push_back(p);}
    return res;}
// T: O(n); M: O(n)
// D: abs(coordinate) <= 10^9, n = ceil(max(abs(b.x - a.x), abs(b.y - a.y))); R: llround(a + (b - a) * i / n), i <= n
template<typename T> vector<point> ddaLineApprox(Point2<T> a, Point2<T> b) {
    dpoint p = linear_detail::approximate(a), q = linear_detail::approximate(b), d = q - p;
    for ([[maybe_unused]] dpoint z : {p, q}) { assert(abs(z.x) <= 1e9L && abs(z.y) <= 1e9L); }
    long double m = std::ceil(max(abs(d.x), abs(d.y)));
    lng n = m <= 4e9L ? lng(m) : 0; // guard
    vector<point> res; res.reserve(n + 1);
    for (lng i = 0; i <= n; ++i) {
        dpoint z = n ? p + d * (static_cast<long double>(i) / static_cast<long double>(n)) : p;
        res.push_back({std::llround(z.x), std::llround(z.y)});}
    return res;}

namespace linear_detail {
    // R: normApprox(u), asserted finite and positive
    inline long double length(dpoint u) {
        long double l = normApprox(u); assert(l > 0 && std::isfinite(l));
        return l;}
} // namespace linear_detail
// T: O(1); M: O(1)
// D: a != b, u = b - a, l = normApprox(u); R: a + u * (dot(p - a, u) / l / l)
template<typename T> dpoint projectLineApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    dpoint origin = linear_detail::approximate(a), u = linear_detail::approximate(b) - origin;
    long double l = linear_detail::length(u);
    return origin + u * (dot(linear_detail::approximate(p) - origin, u) / l / l);}
// T: O(1); M: O(1)
// D: a != b; R: projectLineApprox(p, a, b) * 2 - p
template<typename T> dpoint reflectLineApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    return projectLineApprox(p, a, b) * 2.L - p.template cast<long double>();}
// T: O(1); M: O(1)
// D: a != b, u = b - a, l = normApprox(u); R: u * (2 * dot(v, u) / l / l) - v
template<typename T> dpoint reflectDirectionApprox(Point2<T> v, Point2<T> a, Point2<T> b) {
    dpoint u = linear_detail::approximate(b) - linear_detail::approximate(a), w = linear_detail::approximate(v);
    long double l = linear_detail::length(u);
    return u * (2 * dot(w, u) / l / l) - w;}
// T: O(1); M: O(1)
// D: a != b; R: cross(b - a, p - a) / normApprox(b - a), positive on the left of ab
template<typename T> long double signedLineDistanceApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    dpoint origin = linear_detail::approximate(a), u = linear_detail::approximate(b) - origin;
    return cross(u, linear_detail::approximate(p) - origin) / linear_detail::length(u);}
// T: O(1); M: O(1)
// D: a != b; R: the distance of line cd from line ab, 0 when they meet, the point c for c = d
template<typename T> long double lineDistanceApprox(Point2<T> a, Point2<T> b, Point2<T> c, Point2<T> d) {
    long double h = abs(signedLineDistanceApprox(c, a, b));
    dpoint u = linear_detail::approximate(b) - linear_detail::approximate(a),
           v = linear_detail::approximate(d) - linear_detail::approximate(c);
    return cross(u, v) != 0 ? 0 : h;}
// T: O(1); M: O(1)
// D: a != b; R: the line through p perpendicular to ab
template<typename T> array<dpoint, 2> perpendicularLineApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    dpoint q = linear_detail::approximate(p), u = linear_detail::approximate(b) - linear_detail::approximate(a);
    assert(u != dpoint{});
    return {q, q + perp(u)};}
// T: O(1); M: O(1)
// D: a != b; R: line ab moved by d to its left
template<typename T> array<dpoint, 2> shiftLineApprox(Point2<T> a, Point2<T> b, long double d) {
    dpoint p = linear_detail::approximate(a), q = linear_detail::approximate(b), z = normalApprox(q - p) * d;
    return {p + z, q + z};}
// T: O(1); M: O(1)
// R: the line through p with slope m, directed toward +x
template<typename T> array<dpoint, 2> lineFromSlopeApprox(Point2<T> p, long double m) {
    dpoint q = linear_detail::approximate(p);
    return {q, q + dpoint{1, m}};}
// T: O(1); M: O(1)
// D: (a, b) != (0, 0); R: the line a * x + b * y = c, a * x + b * y > c on its left
inline array<dpoint, 2> lineFromEquationApprox(long double a, long double b, long double c) {
    dpoint n = unitApprox(dpoint{a, b}), p = n * (c / normApprox(dpoint{a, b}));
    return {p, p + rotateCW(n)};}
// T: O(1); M: O(1)
// D: a != b; R: {A, B, K}, (A, B) the unit left normal of ab, A * x + B * y - K the signed distance
template<typename T> array<long double, 3> lineEquationApprox(Point2<T> a, Point2<T> b) {
    dpoint p = linear_detail::approximate(a), n = normalApprox(linear_detail::approximate(b) - p);
    return {n.x, n.y, dot(n, p)};}
// T: O(1); M: O(1)
// D: a != b; R: the point at signed distance d from a toward b
template<typename T> dpoint pointAlongApprox(Point2<T> a, Point2<T> b, long double d) {
    dpoint p = linear_detail::approximate(a);
    return p + unitApprox(linear_detail::approximate(b) - p) * d;}
// T: O(1); M: O(1)
// D: a != b; R: {m, m + perp(b - a)}, m = (a + b) / 2, a on the left
template<typename T> array<dpoint, 2> perpendicularBisectorApprox(Point2<T> a, Point2<T> b) {
    dpoint p = linear_detail::approximate(a), q = linear_detail::approximate(b), m = (p + q) / 2.L;
    assert(p != q);
    return {m, m + perp(q - p)};}
// T: O(1); M: O(1)
// D: a != o, b != o; R: the internal bisector of angle aob from o, its second point at least the longer arm away
template<typename T> array<dpoint, 2> angleBisectorApprox(Point2<T> a, Point2<T> o, Point2<T> b) {
    dpoint p = linear_detail::approximate(o), x = linear_detail::approximate(a) - p, y = linear_detail::approximate(b) - p;
    long double s = normApprox(x), t = normApprox(y); assert(s > 0 && t > 0);
    dpoint u = x / s, v = y / t;
    dpoint w = dot(x, y) >= 0 ? u + v : perp(cross(x, y) >= 0 ? u - v : v - u);
    return {p, p + w * max(s, t)};}
// T: O(1); M: O(1)
// D: a != b, c != d, squared lengths finite; R: {Point, crossing}, {Empty, {}} parallel, {Line, {}} coincident
template<typename T> pair<IntersectionKind, dpoint> lineIntersectionApprox(Point2<T> a, Point2<T> b, Point2<T> c, Point2<T> d) {
    dpoint p = linear_detail::approximate(a), u = linear_detail::approximate(b) - p;
    dpoint q = linear_detail::approximate(c) - p, v = linear_detail::approximate(d) - linear_detail::approximate(c);
    [[maybe_unused]] long double du = norm2(u), dv = norm2(v);
    assert(du > 0 && dv > 0 && std::isfinite(du) && std::isfinite(dv) && std::isfinite(norm2(q)));
    long double den = cross(u, v);
    if (den == 0) { return {cross(u, q) == 0 ? IntersectionKind::Line : IntersectionKind::Empty, {}}; }
    return {IntersectionKind::Point, p + u * (cross(q, v) / den)};}

// T: O(1); M: O(1)
// R: the distance from p to the closed segment ab, a = b allowed
template<typename T> long double pointSegmentDistanceApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    dpoint origin = linear_detail::approximate(a), u = linear_detail::approximate(b) - origin;
    dpoint v = linear_detail::approximate(p) - origin;
    if (a == b || dot(v, u) <= 0) { return normApprox(v); }
    if (dot(v - u, u) >= 0) { return normApprox(v - u); }
    return abs(cross(u, v)) / linear_detail::length(u);}
// T: O(1); M: O(1)
// R: the point of the closed segment ab nearest p, a = b allowed
template<typename T> dpoint closestPointOnSegmentApprox(Point2<T> p, Point2<T> a, Point2<T> b) {
    dpoint origin = linear_detail::approximate(a), u = linear_detail::approximate(b) - origin, v = linear_detail::approximate(p) - origin;
    if (a == b || dot(v, u) <= 0) { return origin; }
    if (dot(v - u, u) >= 0) { return linear_detail::approximate(b); }
    long double l = linear_detail::length(u);
    return origin + u * (dot(v, u) / l / l);}
// T: O(1); M: O(1)
// D: abs(coordinate) <= 10^9; R: exact, whether ab and cd meet in one point interior to both
inline bool segmentsCross(point a, point b, point c, point d) {
    for (point p : {a, b, c, d}) { linear_detail::check(p); }
    return orient(a, b, c) * orient(a, b, d) < 0 && orient(c, d, a) * orient(c, d, b) < 0;}
// T: O(1); M: O(1)
// D: abs(coordinate) <= 10^9; R: the distance between the closed segments ab and cd
inline long double segmentDistanceApprox(point a, point b, point c, point d) {
    if (segmentsCross(a, b, c, d)) { return 0; }
    return min({pointSegmentDistanceApprox(a, c, d), pointSegmentDistanceApprox(b, c, d),
                pointSegmentDistanceApprox(c, a, b), pointSegmentDistanceApprox(d, a, b)});}
