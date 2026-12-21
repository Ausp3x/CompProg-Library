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
// D: T int, lng, lll or floating, sums and products of two coordinates fit T
template<typename T> struct P3Lite {
    T x, y, z;
    P3Lite operator+(P3Lite p) const { return {x + p.x, y + p.y, z + p.z}; }
    P3Lite operator-(P3Lite p) const { return {x - p.x, y - p.y, z - p.z}; }
    P3Lite operator*(T k) const { return {x * k, y * k, z * k}; }
    P3Lite operator/(T k) const { return {x / k, y / k, z / k}; }
    bool operator==(const P3Lite &) const = default;
    bool operator<(P3Lite p) const { return x != p.x ? x < p.x : y != p.y ? y < p.y : z < p.z; }
    T dot(P3Lite p) const { return x * p.x + y * p.y + z * p.z; }
    P3Lite cross(P3Lite p) const { return {y * p.z - z * p.y, z * p.x - x * p.z, x * p.y - y * p.x}; }
    template<typename O> friend void debugView(const P3Lite &p, O &out) { out("x", p.x); out("y", p.y); out("z", p.z); }
};

// T: O(1); M: O(1)
// R: rounded long double, hypot for floating T
template<typename T> long double normApproxLite(PLite<T> a) {
    if constexpr (std::is_integral_v<T>) { return std::sqrt(static_cast<long double>(a.dot(a))); }
    else { return std::hypot(static_cast<long double>(a.x), static_cast<long double>(a.y)); }}
// T: O(1); M: O(1)
// D: a != 0
template<typename T> PLite<long double> unitApproxLite(PLite<T> a) {
    return PLite<long double>{static_cast<long double>(a.x), static_cast<long double>(a.y)} / normApproxLite(a);}
// T: O(1); M: O(1)
// D: a != 0; R: unitApprox(a) * r
template<typename T> PLite<long double> withLengthApproxLite(PLite<T> a, long double r) { return unitApproxLite(a) * r; }
// T: O(1); M: O(1)
// D: b != 0; R: the complex quotient a / b
template<typename T> PLite<long double> cdivApproxLite(PLite<T> a, PLite<T> b) {
    PLite<long double> p{static_cast<long double>(a.x), static_cast<long double>(a.y)}, u = unitApproxLite(b);
    return PLite<long double>{u.dot(p), u.cross(p)} / normApproxLite(b);}
// T: O(1); M: O(1)
// R: false for a zero vector
template<typename T> bool sameDirectionLite(PLite<T> a, PLite<T> b) { return a.cross(b) == 0 && a.dot(b) > 0; }
// T: O(1); M: O(1)
// R: six times the oriented volume of abcd
template<typename T> T tetraVolume6Lite(P3Lite<T> a, P3Lite<T> b, P3Lite<T> c, P3Lite<T> d) {
    return (b - a).dot((c - a).cross(d - a));}

template<typename T> bool halfLite(PLite<T> p) { return p.y < 0 || (p.y == 0 && p.x < 0); }
// T: O(1); M: O(1)
// D: T integral; R: by angle in [0, 2 * pi) from +x, zero vector first, then by norm2
template<typename T> bool polarLessLite(PLite<T> a, PLite<T> b) {
    T c = a.cross(b);
    return halfLite(a) != halfLite(b) ? halfLite(a) < halfLite(b) : c ? c > 0 : a.dot(a) < b.dot(b);}
// T: O(1); M: O(1)
// D: T integral, base != 0; R: as polarLess, by angle in [0, 2 * pi) from base
template<typename T> bool polarLessFromLite(PLite<T> base, PLite<T> a, PLite<T> b) {
    auto half = [base](PLite<T> v) { T c = base.cross(v); return c < 0 || (c == 0 && base.dot(v) < 0); };
    T c = a.cross(b);
    return half(a) != half(b) ? half(a) < half(b) : c ? c > 0 : a.dot(a) < b.dot(b);}
// T: O(1); M: O(1)
// D: as polarLessFrom, s, t, p != 0; R: 1, 0, -1 for p inside, on, outside the counterclockwise arc from s to t
template<typename T> int angleBetweenLite(PLite<T> s, PLite<T> t, PLite<T> p) {
    if (sameDirectionLite(p, s) || sameDirectionLite(p, t)) { return 0; }
    return polarLessFromLite(s, p, t) ? 1 : -1;}
// T: O(n * log(n)); M: O(n)
// D: T integral; R: by the argument of q - o in (-pi, pi], o at angle 0, ties by norm2
template<typename T> vector<PLite<T>> argumentSortAroundLite(vector<PLite<T>> p, PLite<T> o) {
    sort(p.begin(), p.end(), [o](PLite<T> a, PLite<T> b) { return polarLessLite(a - o, b - o); });
    std::rotate(p.begin(), std::find_if(p.begin(), p.end(), [o](PLite<T> q) { return q.y < o.y; }), p.end());
    return p;}
// T: O(n * log(n)); M: O(n)
// D: T integral; R: by argument in (-pi, pi], zero at angle 0 before every (x > 0, 0), ties by norm2
template<typename T> vector<PLite<T>> argumentSortLite(vector<PLite<T>> p) {
    return argumentSortAroundLite(std::move(p), PLite<T>{});}
// T: O(n * log(n)); M: O(n)
// D: coordinates finite; R: by (atan2(y, x), norm2, index), zero at angle 0
template<typename T> vector<PLite<T>> argumentSortApproxLite(const vector<PLite<T>> &p) {
    vector<tuple<long double, long double, int>> key;
    for (int i = 0; i < int(p.size()); ++i) {
        long double x = static_cast<long double>(p[i].x), y = static_cast<long double>(p[i].y);
        assert(std::isfinite(x) && std::isfinite(y));
        key.emplace_back(p[i] == PLite<T>{} ? 0.L : std::atan2(y + 0.L, x), p[i].dot(p[i]), i);}
    sort(key.begin(), key.end());
    vector<PLite<T>> res;
    for (auto [a, d, i] : key) { res.push_back(p[i]); }
    return res;}

// T: O(1); M: O(1)
// D: a, b != 0; R: atan2(abs(cross), dot) in [0, pi]
template<typename T> long double angleApproxLite(PLite<T> a, PLite<T> b) {
    return std::atan2(abs(static_cast<long double>(a.cross(b))), static_cast<long double>(a.dot(b)));}
// T: O(1); M: O(1)
// D: a, b != 0; R: atan2(cross, dot) in (-pi, pi], positive counterclockwise
template<typename T> long double signedAngleApproxLite(PLite<T> a, PLite<T> b) {
    return std::atan2(static_cast<long double>(a.cross(b)) + 0.L, static_cast<long double>(a.dot(b)));}
// T: O(1); M: O(1)
// D: b != 0; R: dot(a, b) / abs(b)
template<typename T> long double scalarProjectionApproxLite(PLite<T> a, PLite<T> b) {
    return static_cast<long double>(a.dot(b)) / normApproxLite(b);}
// T: O(1); M: O(1)
// D: a != 0; R: the unit left normal
template<typename T> PLite<long double> normalApproxLite(PLite<T> a) { return unitApproxLite(PLite<T>{-a.y, a.x}); }

// T: O(1); M: O(1)
// D: T signed integral, v != 0; R: the angle of v in [0, 2 * pi) plus t full turns
template<typename T> struct AngleLite {
    PLite<T> v; lng t = 0;
    bool half() const { return halfLite(v); }
    AngleLite t90() const { return {PLite<T>{-v.y, v.x}, t + (half() && v.x >= 0)}; }
    AngleLite t180() const { return {v * -1, t + half()}; }
    AngleLite t360() const { return {v, t + 1}; }
    friend bool operator<(AngleLite a, AngleLite b) {
        if (a.t != b.t) { return a.t < b.t; }
        return a.half() != b.half() ? a.half() < b.half() : a.v.cross(b.v) > 0;}
    // D: the segment from a.v to a.v + b avoids the origin
    friend AngleLite operator+(AngleLite a, PLite<T> b) {
        AngleLite r{a.v + b, a.t};
        if (a.t180() < r) { --r.t; }
        return r.t180() < a ? r.t360() : r;}
    friend AngleLite operator-(AngleLite a, PLite<T> b) { return a + b * -1; }
    template<typename O> friend void debugView(const AngleLite &a, O &out) { out("v", a.v); out("t", a.t); }
};
// T: O(1); M: O(1)
// R: the angle b - a, possibly negative
template<typename T> AngleLite<T> angleDiffLite(AngleLite<T> a, AngleLite<T> b) {
    lng turns = b.t - a.t; a.t = b.t;
    return {{a.v.dot(b.v), a.v.cross(b.v)}, turns - (b < a)};}
// T: O(1); M: O(1)
// D: a.t = b.t; R: (lo, hi), lo <= hi <= lo + pi, the arc swept by the segment from a.v to b.v
template<typename T> pair<AngleLite<T>, AngleLite<T>> segmentAnglesLite(AngleLite<T> a, AngleLite<T> b) {
    if (b < a) { swap(a, b); }
    return b < a.t180() ? pair{a, b} : pair{b, a.t360()};}

// T: O(1); M: O(1)
// D: cross(l, r) > 0 or l = r; R: the open counterclockwise arc from l to r, whole for l = r = 0, empty for l = r != 0
template<typename T> struct AngleRangeLite {
    PLite<T> l{}, r{};
    bool empty() const { return l == r && l != PLite<T>{}; }
    // D: q != 0
    bool contains(PLite<T> q) const { return l == r ? l == PLite<T>{} : l.cross(q) > 0 && q.cross(r) > 0; }
    friend AngleRangeLite operator&(AngleRangeLite p, AngleRangeLite q) {
        if (q.l == q.r) { swap(p, q); }
        if (p.l == p.r) { return p.l == PLite<T>{} ? q : p; }
        auto from = [](PLite<T> x, AngleRangeLite a) { return a.l.cross(x) >= 0 && x.cross(a.r) > 0; };
        if (!from(p.l, q)) {
            if (!from(q.l, p)) { p.r = p.l; return p; }
            p.l = q.l;}
        if (p.r.cross(q.r) < 0) { p.r = q.r; }
        return p;}
    template<typename O> friend void debugView(const AngleRangeLite &a, O &out) { out("l", a.l); out("r", a.r); }
};
