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


// --- DISK AREAS ---

// R: the signed area of the disk of radius r about the origin intersected with the triangle (0, a, b)
template<typename T> T diskFanLite(T r, PLite<T> a, PLite<T> b) {
    PLite<T> d = b - a; T dd = d.dot(d), r2 = r * r;
    auto sector = [&](PLite<T> u, PLite<T> v) { return r2 / 2 * std::atan2(u.cross(v), u.dot(v)); };
    if (dd == 0 || r == 0) { return 0; } // guard
    T h = a.cross(d), m = -a.dot(d) / dd, g = r2 * dd - h * h;
    if (g <= 0) { return sector(a, b); }
    T s = std::sqrt(g) / dd, lo = max(T(0), m - s), hi = min(T(1), m + s);
    if (lo >= hi) { return sector(a, b); }
    PLite<T> u = a + d * lo, v = a + d * hi;
    return sector(a, u) + u.cross(v) / 2 + sector(v, b);}

// T: O(1); M: O(1)
// D: floating T, r >= 0; R: the signed area of the disk (c, r) intersected with the triangle (c, a, b), positive CCW
template<typename T> T diskTriangleAreaApproxLite(PLite<T> c, T r, PLite<T> a, PLite<T> b) { return diskFanLite(r, a - c, b - c); }

// T: O(n); M: O(1)
// D: floating T, r >= 0; R: the signed area of the disk (c, r) intersected with the closed walk p
template<typename T> T diskPolygonAreaApproxLite(PLite<T> c, T r, const vector<PLite<T>> &p) {
    int n = int(p.size()); T s = 0;
    for (int i = 0; i < n; ++i) { s += diskFanLite(r, p[i] - c, p[i + 1 == n ? 0 : i + 1] - c); }
    return s;}

// T: O(n + k); M: O(1)
// D: floating T, r >= 0, n total vertices, k rings, outer counterclockwise, holes clockwise; R: the sum
template<typename T> T diskRingsAreaApproxLite(PLite<T> c, T r, const vector<vector<PLite<T>>> &rings) {
    T s = 0;
    for (const auto &p : rings) { s += diskPolygonAreaApproxLite(c, r, p); }
    return s;}


// --- CIRCLE ARCS ---

// R: the nonzero winding of q about the rings, q off them
template<typename T> int circleWindingLite(const vector<vector<PLite<T>>> &rings, PLite<T> q) {
    int w = 0;
    for (const auto &p : rings) {
        int n = int(p.size());
        for (int i = 0; i < n; ++i) {
            PLite<T> a = p[i], b = p[i + 1 == n ? 0 : i + 1]; T s = (b - a).cross(q - a);
            w += (a.y <= q.y && q.y < b.y && s > 0) - (b.y <= q.y && q.y < a.y && s < 0);}}
    return w;}

// T: O(n * log(n)); M: O(n)
// D: floating T, r > 0, n vertices, nonzero winding inside; R: sorted arcs (b, e), b in [-pi, pi), e <= b + 2 * pi
template<typename T> vector<pair<T, T>> circleArcsInPolygonApproxLite(PLite<T> c, T r, const vector<vector<PLite<T>>> &rings) {
    const T PI = std::numbers::pi_v<T>, r2 = r * r;
    vector<pair<T, int>> ev;
    auto angle = [](PLite<T> z) { return std::atan2(z.y, z.x); };
    for (const auto &p : rings) {
        int n = int(p.size());
        for (int i = 0; i < n; ++i) {
            PLite<T> A = p[i] - c, B = p[i + 1 == n ? 0 : i + 1] - c, D = B - A;
            T dd = D.dot(D), na = A.dot(A), nb = B.dot(B);
            if (dd == 0) { continue; }
            if (na == r2) { ev.push_back({angle(A), 0}); }
            T h = A.cross(D), m = -A.dot(D) / dd, g = r2 * dd - h * h, s = std::sqrt(max(T(0), g)) / dd;
            auto at = [&](T t) { return angle(A + D * std::clamp(t, T(0), T(1))); };
            if (na <= r2 && nb > r2) { ev.push_back({na == r2 && D.dot(A) >= 0 ? angle(A) : at(m + s), 1}); }
            if (na > r2 && nb <= r2) { ev.push_back({nb == r2 && D.dot(B) <= 0 ? angle(B) : at(m - s), -1}); }
            if (na > r2 && nb > r2 && m > 0 && m < 1 && g >= 0) {
                ev.push_back({at(m - s), g > 0 ? -1 : 0});
                if (g > 0) { ev.push_back({at(m + s), 1}); }}}}
    sort(ev.begin(), ev.end());
    int k = int(ev.size()); T ref = 0, gap = -1;
    for (int i = 0; i < k; ++i) {
        T l = ev[i].first, e = i + 1 < k ? ev[i + 1].first : ev[0].first + 2 * PI;
        if (e - l > gap) { gap = e - l; ref = (l + e) / 2; }}
    int w = circleWindingLite(rings, c + PLite<T>{std::cos(ref), std::sin(ref)} * r);
    auto rel = [&](T x) { return x > ref ? x - ref : x - ref + 2 * PI; };
    vector<tuple<T, T, int>> order;
    for (auto [x, d] : ev) { order.push_back({rel(x), x, d}); }
    sort(order.begin(), order.end());
    vector<pair<T, T>> res;
    bool open = w != 0; int slot = open ? -2 : -1; T from = 0;
    for (int i = 0; i < k; ++i) {
        auto [t, x, d] = order[i]; w += d;
        if (i + 1 < k && std::get<1>(order[i + 1]) == x) { continue; }
        if (w && !open) { open = true; from = x; }
        if (!w && open) {
            if (slot == -2) { slot = int(res.size()); }
            res.push_back({from, x}); open = false;}}
    if (slot == -2) { return {{-PI, PI}}; }
    if (slot >= 0) { res[slot].first = from; }
    for (auto &[l, e] : res) {
        if (e <= l) { e += 2 * PI; }
        if (l == PI) { l -= 2 * PI; e -= 2 * PI; }}
    sort(res.begin(), res.end());
    return res;}
// T: O(n * log(n)); M: O(n)
// D: as the rings form
template<typename T> vector<pair<T, T>> circleArcsInPolygonApproxLite(PLite<T> c, T r, const vector<PLite<T>> &p) {
    return circleArcsInPolygonApproxLite(c, r, vector<vector<PLite<T>>>{p});}
