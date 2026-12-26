#pragma once
#include "../01-Core/01-template.hpp"


// --- POINT TYPE ---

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


// --- ENCLOSING CIRCLES ---

// T: O(log(C)), O(1) for locate; M: O(1)
// D: integral T holding products of four coordinates, C = 1.5 * 10^29 the bound of a rational part
template<typename T> struct EnclosingCircleLite {
    using P = PLite<T>;
    // support = 1 to 3 distinct input indices; points = their coordinates; c, r = the rounded centre and radius
    vector<int> support;
    vector<P> points;
    PLite<long double> c{};
    long double r = 0;

    // R: {x, y, d}, the centre (x / d, y / d) with d > 0 and gcd(x, y, d) = 1
    array<T, 3> center() const {
        int k = int(points.size()); assert(k >= 1 && k <= 3);
        P a = points[0];
        array<T, 3> res{a.x, a.y, 1};
        if (k == 2) { res = {a.x + points[1].x, a.y + points[1].y, 2}; }
        if (k == 3) {
            P u = points[1] - a, v = points[2] - a; T z = 2 * u.cross(v), s = u.dot(u), t = v.dot(v);
            res = {a.x * z + v.y * s - u.y * t, a.y * z - v.x * s + u.x * t, z};}
        T g = gcd(gcd(res[0], res[1]), res[2]) * (res[2] < 0 ? -1 : 1);
        for (auto &x : res) { x /= g; }
        return res;}
    // R: -1 inside, 0 on, 1 outside, exact
    int locate(P q) const {
        int k = int(points.size()); assert(k >= 1 && k <= 3);
        if (k == 1) { return points[0] != q; }
        P a = points[0] - q, b = points[1] - q;
        if (k == 2) { return (a.dot(b) > 0) - (a.dot(b) < 0); }
        P e = points[2] - q;
        T x = a.dot(a) * b.cross(e), y = b.dot(b) * e.cross(a), z = e.dot(e) * a.cross(b);
        return ((points[1] - points[0]).cross(points[2] - points[0]) > 0 ? -1 : 1) * (x + y > -z ? 1 : x + y < -z ? -1 : 0);}
    bool contains(P q) const { return locate(q) <= 0; }

    template<typename O> friend void debugView(const EnclosingCircleLite &a, O &out) {
        out("support", a.support); out("points", a.points); out("c", a.c); out("r", a.r);}
};

// T: O(n) expected; M: O(n)
// D: as EnclosingCircleLite, n >= 1; R: the minimum enclosing circle by Welzl's incremental scans over a seeded shuffle
template<typename T> EnclosingCircleLite<T> minimumEnclosingCircleLite(const vector<PLite<T>> &p, ulng seed) {
    int n = int(p.size()); assert(n >= 1);
    vector<int> o(n);
    iota(o.begin(), o.end(), 0);
    std::shuffle(o.begin(), o.end(), std::mt19937_64(seed));
    EnclosingCircleLite<T> res;
    auto fit = [&](vector<int> s) {
        res.support = s; res.points.clear();
        for (int i : s) { res.points.push_back(p[i]); }};
    auto out = [&](int i) { return res.locate(p[o[i]]) > 0; };
    fit({o[0]});
    for (int i = 1; i < n; ++i) {
        if (!out(i)) { continue; }
        fit({o[i]});
        for (int j = 0; j < i; ++j) {
            if (!out(j)) { continue; }
            fit({o[i], o[j]});
            for (int k = 0; k < j; ++k) { if (out(k)) { fit({o[i], o[j], o[k]}); } }}}
    using F = long double;
    auto [x, y, d] = res.center();
    res.c = {F(x) / F(d), F(y) / F(d)};
    res.r = std::hypot(res.c.x - F(res.points[0].x), res.c.y - F(res.points[0].y));
    return res;}

// T: O(n) expected; M: O(n)
// D: floating T, finite, n >= 1; R: {centre, radius} of the minimum enclosing circle in rounded long double arithmetic
template<typename T> pair<PLite<long double>, long double> minimumEnclosingCircleApproxLite(const vector<PLite<T>> &p, ulng seed) {
    using F = long double; using Q = PLite<F>;
    int n = int(p.size()); assert(n >= 1);
    vector<Q> q;
    for (auto x : p) { q.push_back({F(x.x), F(x.y)}); }
    std::shuffle(q.begin(), q.end(), std::mt19937_64(seed));
    Q c = q[0]; F r2 = 0;
    auto fit = [&](vector<Q> s) {
        Q a = s[0], u = s.size() > 1 ? s[1] - a : Q{}, v = s.size() > 2 ? s[2] - a : Q{};
        c = s.size() == 1 ? a : s.size() == 2 ? (a + s[1]) / 2
            : a + Q{v.y * u.dot(u) - u.y * v.dot(v), u.x * v.dot(v) - v.x * u.dot(u)} / (2 * u.cross(v));
        r2 = 0;
        for (auto x : s) { r2 = max(r2, (x - c).dot(x - c)); }};
    auto out = [&](int i) { return (q[i] - c).dot(q[i] - c) > r2; };
    for (int i = 1; i < n; ++i) {
        if (!out(i)) { continue; }
        fit({q[i]});
        for (int j = 0; j < i; ++j) {
            if (!out(j)) { continue; }
            fit({q[i], q[j]});
            for (int k = 0; k < j; ++k) { if (out(k)) { fit({q[i], q[j], q[k]}); } }}}
    return {c, std::sqrt(r2)};}
