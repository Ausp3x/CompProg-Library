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


// --- MINKOWSKI SUMS ---

// R: p rotated to start at its lexicographic minimum
template<typename T> vector<PLite<T>> minkowskiStartLite(vector<PLite<T>> p) {
    std::rotate(p.begin(), std::min_element(p.begin(), p.end()), p.end());
    return p;}

// T: O(n + m); M: O(n + m)
// D: integral T, strictly convex CCW rings, sums, edges and their crosses fit T; R: from the lexicographic minimum
template<typename T> vector<PLite<T>> minkowskiSumLite(vector<PLite<T>> p, vector<PLite<T>> q) {
    if (p.empty() || q.empty()) { return {}; }
    p = minkowskiStartLite(p); q = minkowskiStartLite(q);
    auto half = [](PLite<T> u) { return u.x < 0 || (u.x == 0 && u.y < 0); };
    int n = int(p.size()), m = int(q.size()), en = n > 1 ? n : 0, em = m > 1 ? m : 0, i = 0, j = 0;
    vector<PLite<T>> res{p[0] + q[0]};
    while (i < en || j < em) {
        int s = i == en ? 1 : j == em ? -1 : 0;
        if (s == 0) {
            PLite<T> u = p[(i + 1) % n] - p[i], v = q[(j + 1) % m] - q[j]; T c = u.cross(v);
            s = half(u) != half(v) ? (half(u) ? 1 : -1) : c > 0 ? -1 : c < 0 ? 1 : 0;}
        i += s <= 0; j += s >= 0;
        if (i < en || j < em) { res.push_back(p[i % n] + q[j % m]); }}
    return res;}
// T: O(n * log(k)); M: O(n)
// D: as the pair form, n total vertices of k polygons; R: the origin for k = 0
template<typename T> vector<PLite<T>> minkowskiSumLite(const vector<vector<PLite<T>>> &ps) {
    if (ps.empty()) { return {{0, 0}}; }
    auto rec = [&](auto &&rec, int l, int r) -> vector<PLite<T>> {
        if (r - l == 1) { return minkowskiStartLite(ps[l]); }
        return minkowskiSumLite(rec(rec, l, (l + r) / 2), rec(rec, (l + r) / 2, r));};
    return rec(rec, 0, int(ps.size()));}

// T: O(n + m); M: O(n + m)
// D: as minkowskiSumLite, negated vertices of q fit T; R: minkowskiSumLite(p, -q)
template<typename T> vector<PLite<T>> minkowskiDifferenceLite(const vector<PLite<T>> &p, vector<PLite<T>> q) {
    for (auto &x : q) { x = x * T(-1); }
    return minkowskiSumLite(p, q);}

// R: the distinct strictly convex counterclockwise hull of p from its lexicographic minimum
template<typename T> vector<PLite<T>> minkowskiHullLite(vector<PLite<T>> p) {
    sort(p.begin(), p.end()); p.erase(unique(p.begin(), p.end()), p.end());
    int n = int(p.size()), k = 0;
    if (n < 2) { return p; }
    vector<PLite<T>> h(2 * n);
    for (int i = 0; i < n; ++i) {
        while (k >= 2 && (h[k - 1] - h[k - 2]).cross(p[i] - h[k - 2]) <= 0) { --k; }
        h[k++] = p[i];}
    for (int i = n - 2, t = k + 1; i >= 0; --i) {
        while (k >= t && (h[k - 1] - h[k - 2]).cross(p[i] - h[k - 2]) <= 0) { --k; }
        h[k++] = p[i];}
    h.resize(k - 1);
    return h;}

// T: O((n + m) * log(n + m)); M: O(n + m)
// D: any point sets, as minkowskiSumLite; R: the exact hull of the sum, as minkowskiSumLite
template<typename T> vector<PLite<T>> minkowskiSumHullLite(const vector<PLite<T>> &p, const vector<PLite<T>> &q) {
    return minkowskiSumLite(minkowskiHullLite(p), minkowskiHullLite(q));}
