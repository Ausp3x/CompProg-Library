#pragma once
#include "../01-Core/01-template.hpp"

namespace geometry_detail {
    template<typename T> using Wide = std::conditional_t<std::is_integral_v<T>, lll, long double>;
    template<typename T> constexpr int sign(T x) { return (x > 0) - (x < 0); }
    template<typename P> constexpr bool half(P p) { return p.y < 0 || (p.y == 0 && p.x < 0); }
} // namespace geometry_detail

// T: O(1); M: O(1)
// D: T signed integral or floating, vector arithmetic fits T
template<typename T = lng> struct Point2 {
    static_assert((std::is_integral_v<T> && std::is_signed_v<T>) || std::is_floating_point_v<T>);
    T x{}, y{};
    constexpr Point2() = default;
    constexpr Point2(T x, T y) : x(x), y(y) {}
    template<typename U> constexpr Point2<U> cast() const { return {U(x), U(y)}; }

    friend constexpr bool operator==(Point2, Point2) = default;
    friend constexpr bool operator<(Point2 a, Point2 b) { return a.x != b.x ? a.x < b.x : a.y < b.y; }
    constexpr Point2 operator-() const { return {T(-x), T(-y)}; }
    constexpr Point2 &operator+=(Point2 p) { x += p.x; y += p.y; return *this; }
    constexpr Point2 &operator-=(Point2 p) { x -= p.x; y -= p.y; return *this; }
    constexpr Point2 &operator*=(T k) { x *= k; y *= k; return *this; }
    constexpr Point2 &operator/=(T k) { assert(k != 0); x = T(x / k); y = T(y / k); return *this; }
    friend constexpr Point2 operator+(Point2 a, Point2 b) { return a += b; }
    friend constexpr Point2 operator-(Point2 a, Point2 b) { return a -= b; }
    friend constexpr Point2 operator*(Point2 a, T k) { return a *= k; }
    friend constexpr Point2 operator*(T k, Point2 a) { return a *= k; }
    friend constexpr Point2 operator/(Point2 a, T k) { return a /= k; }
    friend ostream &operator<<(ostream &os, const Point2 &p) requires requires(T v) { os << +v; } {
        return os << +p.x << ' ' << +p.y;}
    friend istream &operator>>(istream &is, Point2 &p) requires requires(T &v) { is >> v; } {
        std::conditional_t<sizeof(T) == 1, int, T> x, y;
        if (is >> x >> y) {
            if (T(x) == x && T(y) == y) { p = {T(x), T(y)}; }
            else { is.setstate(std::ios::failbit); }}
        return is;}
    template<typename O> friend void debugView(const Point2 &p, O &out) { out("x", p.x); out("y", p.y); }
};

// T: O(1); M: O(1)
// D: T signed integral or floating, vector arithmetic fits T
template<typename T = lng> struct Point3 {
    static_assert((std::is_integral_v<T> && std::is_signed_v<T>) || std::is_floating_point_v<T>);
    T x{}, y{}, z{};
    constexpr Point3() = default;
    constexpr Point3(T x, T y, T z) : x(x), y(y), z(z) {}
    template<typename U> constexpr Point3<U> cast() const { return {U(x), U(y), U(z)}; }

    friend constexpr bool operator==(Point3, Point3) = default;
    friend constexpr bool operator<(Point3 a, Point3 b) {
        return a.x != b.x ? a.x < b.x : a.y != b.y ? a.y < b.y : a.z < b.z;}
    constexpr Point3 operator-() const { return {T(-x), T(-y), T(-z)}; }
    constexpr Point3 &operator+=(Point3 p) { x += p.x; y += p.y; z += p.z; return *this; }
    constexpr Point3 &operator-=(Point3 p) { x -= p.x; y -= p.y; z -= p.z; return *this; }
    constexpr Point3 &operator*=(T k) { x *= k; y *= k; z *= k; return *this; }
    constexpr Point3 &operator/=(T k) { assert(k != 0); x = T(x / k); y = T(y / k); z = T(z / k); return *this; }
    friend constexpr Point3 operator+(Point3 a, Point3 b) { return a += b; }
    friend constexpr Point3 operator-(Point3 a, Point3 b) { return a -= b; }
    friend constexpr Point3 operator*(Point3 a, T k) { return a *= k; }
    friend constexpr Point3 operator*(T k, Point3 a) { return a *= k; }
    friend constexpr Point3 operator/(Point3 a, T k) { return a /= k; }
    friend ostream &operator<<(ostream &os, const Point3 &p) requires requires(T v) { os << +v; } {
        return os << +p.x << ' ' << +p.y << ' ' << +p.z;}
    friend istream &operator>>(istream &is, Point3 &p) requires requires(T &v) { is >> v; } {
        std::conditional_t<sizeof(T) == 1, int, T> x, y, z;
        if (is >> x >> y >> z) {
            if (T(x) == x && T(y) == y && T(z) == z) { p = {T(x), T(y), T(z)}; }
            else { is.setstate(std::ios::failbit); }}
        return is;}
    template<typename O> friend void debugView(const Point3 &p, O &out) { out("x", p.x); out("y", p.y); out("z", p.z); }
};
using point = Point2<lng>;
using dpoint = Point2<long double>;

// T: O(1); M: O(1)
// R: exact lll for integral T, else long double
template<typename T> constexpr auto dot(Point2<T> a, Point2<T> b) {
    using W = geometry_detail::Wide<T>;
    return W(a.x) * b.x + W(a.y) * b.y;}
// T: O(1); M: O(1)
// R: exact lll for integral T, else long double
template<typename T> constexpr auto cross(Point2<T> a, Point2<T> b) {
    using W = geometry_detail::Wide<T>;
    return W(a.x) * b.y - W(a.y) * b.x;}
// T: O(1); M: O(1)
// R: a turned counterclockwise by pi / 2
template<typename T> constexpr Point2<T> perp(Point2<T> a) { return {T(-a.y), a.x}; }
// T: O(1); M: O(1)
template<typename T> constexpr Point2<T> rotateCW(Point2<T> a) { return -perp(a); }
// T: O(1); M: O(1)
template<typename T> constexpr Point2<T> conj(Point2<T> a) { return {a.x, T(-a.y)}; }
// T: O(1); M: O(1)
// R: the complex product a * b, exact lll for integral T
template<typename T> constexpr auto cmul(Point2<T> a, Point2<T> b) {
    using W = geometry_detail::Wide<T>;
    return Point2<W>{W(a.x) * b.x - W(a.y) * b.y, W(a.x) * b.y + W(a.y) * b.x};}
// T: O(1); M: O(1)
// R: exact lll for integral T, else long double
template<typename T> constexpr auto dot(Point3<T> a, Point3<T> b) {
    using W = geometry_detail::Wide<T>;
    return W(a.x) * b.x + W(a.y) * b.y + W(a.z) * b.z;}
// T: O(1); M: O(1)
// R: exact Point3<lll> for integral T, else Point3<long double>
template<typename T> constexpr auto cross(Point3<T> a, Point3<T> b) {
    using W = geometry_detail::Wide<T>;
    return Point3<W>{W(a.y) * b.z - W(a.z) * b.y, W(a.z) * b.x - W(a.x) * b.z, W(a.x) * b.y - W(a.y) * b.x};}
// T: O(1); M: O(1)
template<typename P = point> constexpr auto norm2(P a) { return dot(a, a); }
// T: O(1); M: O(1)
template<typename P = point> constexpr auto dist2(P a, P b) {
    using W = geometry_detail::Wide<decltype(a.x)>;
    return norm2(a.template cast<W>() - b.template cast<W>());}
// T: O(1); M: O(1)
// R: the sign of cross(b - a, c - a), 1 counterclockwise
template<typename T> constexpr int orient(Point2<T> a, Point2<T> b, Point2<T> c) {
    using W = geometry_detail::Wide<T>;
    return geometry_detail::sign(cross(b.template cast<W>() - a.template cast<W>(), c.template cast<W>() - a.template cast<W>()));}
// T: O(1); M: O(1)
// R: cross(a, b) = 0, so a zero vector is parallel to every vector
template<typename T> constexpr bool parallel(Point2<T> a, Point2<T> b) { return cross(a, b) == 0; }
// T: O(1); M: O(1)
template<typename T> constexpr bool parallel(Point3<T> a, Point3<T> b) { return cross(a, b) == decltype(cross(a, b)){}; }
// T: O(1); M: O(1)
// R: parallel(a, b) and dot(a, b) > 0, so false for a zero vector
template<typename P = point> constexpr bool sameDirection(P a, P b) { return parallel(a, b) && dot(a, b) > 0; }
// T: O(1); M: O(1)
// R: the counterclockwise angle from a to b is in [pi, 2 * pi)
template<typename T> constexpr bool isReflex(Point2<T> a, Point2<T> b) {
    auto c = cross(a, b);
    return c ? c < 0 : dot(a, b) < 0;}
// T: O(1); M: O(1)
// R: dot(a, cross(b, c)), exact lll for integral T
template<typename T> constexpr auto triple(Point3<T> a, Point3<T> b, Point3<T> c) {
    using W = geometry_detail::Wide<T>;
    return dot(a.template cast<W>(), cross(b, c));}
// T: O(1); M: O(1)
// R: six times the oriented volume of abcd, exact lll for integral T
template<typename T> constexpr auto tetraVolume6(Point3<T> a, Point3<T> b, Point3<T> c, Point3<T> d) {
    using W = geometry_detail::Wide<T>;
    auto p = a.template cast<W>();
    return triple(b.template cast<W>() - p, c.template cast<W>() - p, d.template cast<W>() - p);}

// T: O(1); M: O(1)
// R: rounded long double, hypot for floating T
template<typename P = point> long double normApprox(P a) {
    if constexpr (std::is_integral_v<decltype(a.x)>) { return std::sqrt(static_cast<long double>(norm2(a))); }
    else {
        auto b = a.template cast<long double>();
        if constexpr (requires { b.z; }) { return std::hypot(b.x, b.y, b.z); } else { return std::hypot(b.x, b.y); }}}
// T: O(1); M: O(1)
template<typename P = point> long double distanceApprox(P a, P b) {
    using W = geometry_detail::Wide<decltype(a.x)>;
    return normApprox(a.template cast<W>() - b.template cast<W>());}
// T: O(1); M: O(1)
// D: 0 < normApprox(a) < inf
template<typename P = point> auto unitApprox(P a) {
    long double n = normApprox(a); assert(n > 0 && std::isfinite(n));
    return a.template cast<long double>() / n;}
// T: O(1); M: O(1)
// D: a != 0; R: atan2(y, x) in (-pi, pi]
template<typename T> long double argApprox(Point2<T> a) {
    assert(a != Point2<T>{});
    return std::atan2(static_cast<long double>(a.y) + 0.L, static_cast<long double>(a.x));}
// T: O(1); M: O(1)
// D: a, b != 0, dot and cross finite; R: atan2(abs(cross), dot) in [0, pi]
template<typename T> long double angleApprox(Point2<T> a, Point2<T> b) {
    assert(a != Point2<T>{} && b != Point2<T>{});
    long double s = abs(static_cast<long double>(cross(a, b))), c = static_cast<long double>(dot(a, b));
    assert(std::isfinite(s) && std::isfinite(c));
    return std::atan2(s, c);}
// T: O(1); M: O(1)
// D: a, b != 0, dot and cross norm finite; R: in [0, pi]
template<typename T> long double angleApprox(Point3<T> a, Point3<T> b) {
    assert(a != Point3<T>{} && b != Point3<T>{});
    long double s = normApprox(cross(a, b).template cast<long double>()), c = static_cast<long double>(dot(a, b));
    assert(std::isfinite(s) && std::isfinite(c));
    return std::atan2(s, c);}
// T: O(1); M: O(1)
// D: a, b != 0, dot and cross finite; R: atan2(cross, dot) in (-pi, pi], positive counterclockwise
template<typename T> long double signedAngleApprox(Point2<T> a, Point2<T> b) {
    assert(a != Point2<T>{} && b != Point2<T>{});
    long double s = static_cast<long double>(cross(a, b)) + 0.L, c = static_cast<long double>(dot(a, b));
    assert(std::isfinite(s) && std::isfinite(c));
    return std::atan2(s, c);}
// T: O(1); M: O(1)
// D: b != 0; R: dot(a, b) / abs(b)
template<typename P = point> long double scalarProjectionApprox(P a, P b) {
    long double n = normApprox(b); assert(n > 0);
    return static_cast<long double>(dot(a, b)) / n;}
// T: O(1); M: O(1)
// D: a != 0; R: the unit left normal
template<typename T> dpoint normalApprox(Point2<T> a) { return unitApprox(perp(a)); }
// T: O(1); M: O(1)
// D: a, b not parallel; R: the unit vector of a x b
template<typename T> Point3<long double> normalApprox(Point3<T> a, Point3<T> b) {
    return unitApprox(cross(a, b).template cast<long double>());}
// T: O(1); M: O(1)
// R: (r * cos(theta), r * sin(theta))
inline dpoint fromPolarApprox(long double r, long double theta) { return {r * std::cos(theta), r * std::sin(theta)}; }
// T: O(1); M: O(1)
// D: a != 0; R: unitApprox(a) * r
template<typename P = point> auto withLengthApprox(P a, long double r) { return unitApprox(a) * r; }
// T: O(1); M: O(1)
// D: b != 0; R: the complex quotient a / b
template<typename T> dpoint cdivApprox(Point2<T> a, Point2<T> b) {
    long double n = normApprox(b);
    return cmul(a.template cast<long double>(), conj(unitApprox(b))) / n;}
// T: O(1); M: O(1)
constexpr long double degToRad(long double d) { return d * std::numbers::pi_v<long double> / 180; }
// T: O(1); M: O(1)
constexpr long double radToDeg(long double r) { return r * 180 / std::numbers::pi_v<long double>; }

// T: O(1); M: O(1)
// D: T integral; R: by angle in [0, 2 * pi) from +x, zero vector first, then by norm2
template<typename T> constexpr bool polarLess(Point2<T> a, Point2<T> b) {
    static_assert(std::is_integral_v<T>);
    if (geometry_detail::half(a) != geometry_detail::half(b)) { return geometry_detail::half(a) < geometry_detail::half(b); }
    auto c = cross(a, b);
    return c ? c > 0 : norm2(a) < norm2(b);}
// T: O(1); M: O(1)
// D: T integral, base != 0; R: as polarLess, by angle in [0, 2 * pi) from base
template<typename T> constexpr bool polarLessFrom(Point2<T> base, Point2<T> a, Point2<T> b) {
    static_assert(std::is_integral_v<T>); assert(base != Point2<T>{});
    auto half = [base](Point2<T> v) { auto c = cross(base, v); return c < 0 || (c == 0 && dot(base, v) < 0); };
    if (half(a) != half(b)) { return half(a) < half(b); }
    auto c = cross(a, b);
    return c ? c > 0 : norm2(a) < norm2(b);}
// T: O(1); M: O(1)
// D: T integral, s, t, p != 0; R: 1, 0, -1 for p inside, on, outside the counterclockwise arc from s to t
template<typename T> constexpr int angleBetween(Point2<T> s, Point2<T> t, Point2<T> p) {
    assert(s != Point2<T>{} && t != Point2<T>{} && p != Point2<T>{});
    if (sameDirection(p, s) || sameDirection(p, t)) { return 0; }
    return polarLessFrom(s, p, t) ? 1 : -1;}
// T: O(1); M: O(1)
template<typename T> constexpr bool yxLess(Point2<T> a, Point2<T> b) { return a.y != b.y ? a.y < b.y : a.x < b.x; }
// T: O(n * log(n)); M: O(n)
// D: T integral, q - o fits T; R: by the argument of q - o in (-pi, pi], o at angle 0, ties by norm2
template<typename T> vector<Point2<T>> argumentSortAround(vector<Point2<T>> p, Point2<T> o) {
    sort(p.begin(), p.end(), [o](Point2<T> a, Point2<T> b) { return polarLess(a - o, b - o); });
    std::rotate(p.begin(), std::find_if(p.begin(), p.end(), [o](Point2<T> q) { return q.y < o.y; }), p.end());
    return p;}
// T: O(n * log(n)); M: O(n)
// D: T integral; R: by argument in (-pi, pi], zero at angle 0 before every (x > 0, 0), ties by norm2
template<typename T> vector<Point2<T>> argumentSort(vector<Point2<T>> p) { return argumentSortAround(std::move(p), Point2<T>{}); }
// T: O(n * log(n)); M: O(n)
// D: coordinates finite; R: by (argApprox, norm2, index), zero at angle 0
template<typename T> vector<Point2<T>> argumentSortApprox(const vector<Point2<T>> &p) {
    vector<tuple<long double, long double, int>> key;
    for (int i = 0; i < int(p.size()); ++i) {
        assert(std::isfinite(static_cast<long double>(p[i].x)) && std::isfinite(static_cast<long double>(p[i].y)));
        key.emplace_back(p[i] == Point2<T>{} ? 0.L : argApprox(p[i]), norm2(p[i]), i);}
    sort(key.begin(), key.end());
    vector<Point2<T>> res;
    for (auto [a, d, i] : key) { res.push_back(p[i]); }
    return res;}

// T: O(1); M: O(1)
// D: T signed integral, v != 0; R: the angle of v in [0, 2 * pi) plus t full turns
template<typename T = lng> struct Angle {
    static_assert(std::is_integral_v<T> && std::is_signed_v<T>);
    Point2<T> v; lng t = 0;
    constexpr explicit Angle(Point2<T> v, lng t = 0) : v(v), t(t) { assert(v != Point2<T>{}); }

    constexpr bool half() const { return geometry_detail::half(v); }
    constexpr Angle t90() const { return Angle(perp(v), t + (half() && v.x >= 0)); }
    constexpr Angle t180() const { return Angle(-v, t + half()); }
    constexpr Angle t360() const { return Angle(v, t + 1); }

    friend constexpr bool operator<(Angle a, Angle b) {
        if (a.t != b.t) { return a.t < b.t; }
        return a.half() != b.half() ? a.half() < b.half() : cross(a.v, b.v) > 0;}
    // D: the segment from a.v to a.v + b avoids the origin
    friend constexpr Angle operator+(Angle a, Point2<T> b) {
        assert(cross(a.v, b) != 0 || dot(a.v, a.v + b) > 0);
        Angle r(a.v + b, a.t);
        if (a.t180() < r) { --r.t; }
        return r.t180() < a ? r.t360() : r;}
    friend constexpr Angle operator-(Angle a, Point2<T> b) { return a + -b; }
    friend ostream &operator<<(ostream &os, const Angle &a) requires requires(T v) { os << +v; } { return os << a.v << ' ' << a.t; }
    template<typename O> friend void debugView(const Angle &a, O &out) { out("v", a.v); out("t", a.t); }
};
// T: O(1); M: O(1)
// D: products fit lll; R: the angle b - a as Angle<lll>, possibly negative
template<typename T> constexpr Angle<geometry_detail::Wide<T>> angleDiff(Angle<T> a, Angle<T> b) {
    lng turns = b.t - a.t; a.t = b.t;
    return Angle<geometry_detail::Wide<T>>({dot(a.v, b.v), cross(a.v, b.v)}, turns - (b < a));}
// T: O(1); M: O(1)
// D: a.t = b.t; R: (lo, hi), lo <= hi <= lo + pi, the arc swept by the segment from a.v to b.v
template<typename T> constexpr pair<Angle<T>, Angle<T>> segmentAngles(Angle<T> a, Angle<T> b) {
    assert(a.t == b.t);
    if (b < a) { swap(a, b); }
    return b < a.t180() ? pair{a, b} : pair{b, a.t360()};}

// T: O(log(C)); M: O(1)
// D: T integral, C = max(abs(x), abs(y)), coordinates > the minimum of T; R: a / gcd(x, y) with its sign, 0 for 0
template<typename T> constexpr Point2<T> primitiveDirection(Point2<T> a) {
    static_assert(std::is_integral_v<T>);
    assert(a.x != std::numeric_limits<T>::min() && a.y != std::numeric_limits<T>::min());
    if (T g = T(gcd(a.x, a.y))) { a /= g; }
    return a;}
// T: O(log(C)); M: O(1)
// D: as primitiveDirection; R: primitiveDirection(a) with y > 0 or (y = 0, x > 0), one key for a and -a
template<typename T> constexpr Point2<T> canonicalDirection(Point2<T> a) {
    a = primitiveDirection(a);
    return geometry_detail::half(a) ? -a : a;}

// T: O(1); M: O(1)
// D: T signed integral; R: the open counterclockwise arc from l to r, whole for l = r = 0, empty for l = r != 0
template<typename T = lng> struct AngleRange {
    static_assert(std::is_integral_v<T> && std::is_signed_v<T>);
    Point2<T> l{}, r{};
    constexpr AngleRange() = default;
    constexpr AngleRange(Point2<T> l, Point2<T> r) : l(l), r(r) { assert(cross(l, r) > 0); }

    constexpr bool empty() const { return l == r && l != Point2<T>{}; }
    // D: q != 0
    constexpr bool contains(Point2<T> q) const {
        assert(q != Point2<T>{});
        return l == r ? l == Point2<T>{} : cross(l, q) > 0 && cross(q, r) > 0;}
    friend constexpr AngleRange operator&(AngleRange p, AngleRange q) {
        if (q.l == q.r) { swap(p, q); }
        if (p.l == p.r) { return p.l == Point2<T>{} ? q : p; }
        auto from = [](Point2<T> x, AngleRange a) { return cross(a.l, x) >= 0 && cross(x, a.r) > 0; };
        if (!from(p.l, q)) {
            if (!from(q.l, p)) { p.r = p.l; return p; }
            p.l = q.l;}
        if (cross(p.r, q.r) < 0) { p.r = q.r; }
        return p;}
    friend ostream &operator<<(ostream &os, const AngleRange &a) requires requires(T v) { os << +v; } { return os << a.l << ' ' << a.r; }
    template<typename O> friend void debugView(const AngleRange &a, O &out) { out("l", a.l); out("r", a.r); }
};

// T: O(1); M: O(1)
// D: l, r finite, the arc from l to r counterclockwise in (0, pi); R: the open arc between the angles, whole by default
struct AngleRangeApprox {
    // WHOLE = l = r of the whole circle; EMPTY = l = r of the empty arc
    static constexpr long double WHOLE = 8, EMPTY = -1;
    // l, r = the ends in [0, 2 * pi], or both WHOLE or both EMPTY
    long double l = WHOLE, r = WHOLE;
    AngleRangeApprox() = default;
    AngleRangeApprox(long double l, long double r) : l(reduce(l)), r(reduce(r)) {
        assert(0 < reduce(this->r - this->l) && reduce(this->r - this->l) < std::numbers::pi_v<long double>);}

    bool empty() const { return l == EMPTY; }
    // D: q finite
    bool contains(long double q) const {
        assert(std::isfinite(q));
        return l == WHOLE || (l != EMPTY && 0 < reduce(q - l) && reduce(q - l) < reduce(r - l));}
    friend AngleRangeApprox operator&(AngleRangeApprox p, AngleRangeApprox q) {
        if (q.l == q.r) { swap(p, q); }
        if (p.l == p.r) { return p.l == WHOLE ? q : p; }
        auto from = [](long double x, AngleRangeApprox a) { return reduce(x - a.l) < reduce(a.r - a.l); };
        if (!from(p.l, q)) {
            if (!from(q.l, p)) { p.l = p.r = EMPTY; return p; }
            p.l = q.l;}
        if (reduce(q.r - p.l) < reduce(p.r - p.l)) { p.r = q.r; }
        return p;}
    friend ostream &operator<<(ostream &os, const AngleRangeApprox &a) { return os << a.l << ' ' << a.r; }
    template<typename O> friend void debugView(const AngleRangeApprox &a, O &out) { out("l", a.l); out("r", a.r); }

protected:
    // R: t mod 2 * pi in [0, 2 * pi], 2 * pi only by rounding
    static long double reduce(long double t) {
        constexpr long double TAU = 2 * std::numbers::pi_v<long double>;
        t = std::fmod(t, TAU);
        return t < 0 ? t + TAU : t;}
};
