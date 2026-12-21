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

// R: whether p has at most two points or is collinear; E: p = its two ends then, unless keep_collinear
template<typename T> bool hullFlatLite(vector<PLite<T>> &p, bool keep_collinear) {
    for (auto x : p) {
        if ((p.back() - p[0]).cross(x - p[0]) != 0) { return false; }}
    if (!keep_collinear && p.size() > 2) { p = {p[0], p.back()}; }
    return true;}
// R: the stack of counterclockwise turns over p, scanned backwards when upper
template<typename T> vector<PLite<T>> hullChainLite(const vector<PLite<T>> &p, bool keep_collinear, bool upper) {
    int n = int(p.size()); vector<PLite<T>> h;
    for (int i = 0; i < n; ++i) {
        auto x = p[upper ? n - 1 - i : i];
        while (h.size() >= 2) {
            T s = (h.back() - h[h.size() - 2]).cross(x - h[h.size() - 2]);
            if (s > 0 || (keep_collinear && s == 0)) { break; }
            h.pop_back();}
        h.push_back(x);}
    return h;}
// R: the first index in p of each point of h
template<typename T> vector<int> hullIdsLite(const vector<PLite<T>> &p, const vector<PLite<T>> &h) {
    map<PLite<T>, int> id;
    for (int i = int(p.size()) - 1; i >= 0; --i) { id[p[i]] = i; }
    vector<int> res;
    for (auto q : h) { res.push_back(id[q]); }
    return res;}

// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: as convexHullLite
template<typename T> vector<PLite<T>> convexHullSortedLite(vector<PLite<T>> p, bool keep_collinear = false) {
    p.erase(unique(p.begin(), p.end()), p.end());
    if (hullFlatLite(p, keep_collinear)) { return p; }
    auto h = hullChainLite(p, keep_collinear, false), u = hullChainLite(p, keep_collinear, true);
    h.pop_back(); h.insert(h.end(), u.begin(), u.end() - 1);
    return h;}
// T: O(n * log(n)); M: O(n)
// D: integral or floating T; R: the distinct counterclockwise hull from the lexicographic minimum
template<typename T> vector<PLite<T>> convexHullLite(vector<PLite<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return convexHullSortedLite(p, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// D: floating T, finite; R: as convexHullLite with orientation signs rounded in T
template<typename T> vector<PLite<T>> convexHullApproxLite(vector<PLite<T>> p, bool keep_collinear = false) {
    return convexHullLite(std::move(p), keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of convexHullLite(p, keep_collinear)
template<typename T> vector<int> convexHullIndicesLite(const vector<PLite<T>> &p, bool keep_collinear = false) {
    return hullIdsLite(p, convexHullLite(p, keep_collinear));}
// T: O(n * log(n)); M: O(n)
// R: as convexHullLite, by the angular scan
template<typename T> vector<PLite<T>> convexHullGrahamLite(vector<PLite<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end()); p.erase(unique(p.begin(), p.end()), p.end());
    if (hullFlatLite(p, keep_collinear)) { return p; }
    auto o = p[0];
    sort(p.begin() + 1, p.end(), [o](auto a, auto b) {
        T s = (a - o).cross(b - o);
        return s != 0 ? s > 0 : (a - o).dot(a - o) < (b - o).dot(b - o);});
    if (keep_collinear) {
        int i = int(p.size()) - 1;
        while (i > 1 && (p[i - 1] - o).cross(p.back() - o) == 0) { --i; }
        reverse(p.begin() + i, p.end());}
    return hullChainLite(p, keep_collinear, false);}

// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: the distinct lower chain left to right, both ends included
template<typename T> vector<PLite<T>> lowerHullSortedLite(vector<PLite<T>> p, bool keep_collinear = false) {
    p.erase(unique(p.begin(), p.end()), p.end());
    return hullChainLite(p, keep_collinear, false);}
// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: the distinct upper chain left to right, both ends included
template<typename T> vector<PLite<T>> upperHullSortedLite(vector<PLite<T>> p, bool keep_collinear = false) {
    p.erase(unique(p.begin(), p.end()), p.end());
    auto h = hullChainLite(p, keep_collinear, true);
    reverse(h.begin(), h.end());
    return h;}
// T: O(n * log(n)); M: O(n)
// R: as lowerHullSortedLite of p sorted
template<typename T> vector<PLite<T>> lowerHullLite(vector<PLite<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return lowerHullSortedLite(p, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: as upperHullSortedLite of p sorted
template<typename T> vector<PLite<T>> upperHullLite(vector<PLite<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return upperHullSortedLite(p, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of lowerHullLite(p, keep_collinear)
template<typename T> vector<int> lowerHullIndicesLite(const vector<PLite<T>> &p, bool keep_collinear = false) {
    return hullIdsLite(p, lowerHullLite(p, keep_collinear));}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of upperHullLite(p, keep_collinear)
template<typename T> vector<int> upperHullIndicesLite(const vector<PLite<T>> &p, bool keep_collinear = false) {
    return hullIdsLite(p, upperHullLite(p, keep_collinear));}

// T: O(n); M: O(n)
// D: integral T, a simple polyline or ring in order, no closing repeat; R: as convexHullLite(p)
template<typename T> vector<PLite<T>> convexHullMelkmanLite(const vector<PLite<T>> &p) {
    assert(p.size() <= INT_MAX / 2);
    using P = PLite<T>;
    auto o = [](P a, P b, P c) { return (b - a).cross(c - a); };
    int n = int(p.size()), i = 1;
    if (n == 0) { return {}; }
    P a = p[0], b = p[0];
    for (; i < n && o(a, b, p[i]) == 0; ++i) { b = p[i]; }
    if (i == n) { return a == b ? vector{a} : vector{min(a, b), max(a, b)}; }
    if (o(a, b, p[i]) < 0) { swap(a, b); }
    vector<P> d(2 * n + 1);
    int bot = n, top = n + 3;
    d[bot] = d[top] = p[i]; d[bot + 1] = a; d[bot + 2] = b;
    for (++i; i < n; ++i) {
        P x = p[i];
        if (o(d[bot], d[bot + 1], x) > 0 && o(d[top - 1], d[top], x) > 0) { continue; }
        while (bot + 1 < top && o(d[bot], d[bot + 1], x) <= 0) { ++bot; }
        d[--bot] = x;
        while (top - 1 > bot && o(d[top - 1], d[top], x) <= 0) { --top; }
        d[++top] = x;}
    vector<P> c(d.begin() + bot, d.begin() + top);
    std::rotate(c.begin(), std::min_element(c.begin(), c.end()), c.end());
    auto h = hullChainLite(c, false, false);
    while (h.size() >= 3 && o(h[h.size() - 2], h.back(), h[0]) <= 0) { h.pop_back(); }
    return h;}

// T: O(n * out); M: O(out)
// D: integral T; R: as convexHullLite(p, keep_collinear)
template<typename T> vector<PLite<T>> convexHullJarvisLite(const vector<PLite<T>> &p, bool keep_collinear = false) {
    if (p.empty()) { return {}; }
    using P = PLite<T>;
    P s = *std::min_element(p.begin(), p.end()), a = s, prev = s;
    vector<P> h;
    do {
        h.push_back(a);
        P b = a;
        for (auto c : p) {
            if (c == a || ((a - prev).cross(c - prev) == 0 && (a - prev).dot(c - a) < 0)) { continue; }
            T o = b == a ? T(-1) : (b - a).cross(c - a), x = (b - a).dot(b - a), y = (c - a).dot(c - a);
            if (o < 0 || (o == 0 && (keep_collinear ? y < x : x < y))) { b = c; }}
        prev = a; a = b;} while (a != prev && a != s && h.size() < p.size());
    return h;}
