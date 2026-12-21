#pragma once
#include "../01-Core/01-template.hpp"
#include "001-point.hpp"

namespace hull_detail {
    // R: whether q has at most two items or is collinear; E: q = its two ends then, unless keep_collinear
    template<typename I, typename F> bool degenerate(vector<I> &q, F at, bool keep_collinear) {
        if (q.size() <= 2) { return true; }
        for (const I &x : q) {
            if (orient(at(q.front()), at(q.back()), at(x))) { return false; }}
        if (!keep_collinear) { q = {q.front(), q.back()}; }
        return true;}
    // D: p sorted; E: p keeps one copy of each point
    template<typename T> void dedupe(vector<Point2<T>> &p) {
        static_assert(std::is_integral_v<T>); assert(p.size() <= INT_MAX && std::is_sorted(p.begin(), p.end()));
        p.erase(unique(p.begin(), p.end()), p.end());}
    // R: the indices of the distinct points in point order, each its first occurrence
    template<typename T> vector<int> order(const vector<Point2<T>> &p) {
        static_assert(std::is_integral_v<T>); assert(p.size() <= INT_MAX);
        vector<int> q(p.size()); iota(q.begin(), q.end(), 0);
        sort(q.begin(), q.end(), [&](int i, int j) { return p[i] != p[j] ? p[i] < p[j] : i < j; });
        q.erase(unique(q.begin(), q.end(), [&](int i, int j) { return p[i] == p[j]; }), q.end());
        return q;}
    // D: q sorted and distinct; E: h += the lower chain of q left to right, the upper one right to left when upper
    template<typename I, typename F> void chain(const vector<I> &q, F at, bool keep_collinear, bool upper, vector<I> &h) {
        int n = int(q.size()), base = int(h.size());
        for (int i = 0; i < n; ++i) {
            const I &x = q[upper ? n - 1 - i : i];
            while (int(h.size()) - base >= 2) {
                int s = orient(at(h[h.size() - 2]), at(h.back()), at(x));
                if (s > 0 || (keep_collinear && s == 0)) { break; }
                h.pop_back();}
            h.push_back(x);}}
    // D: q sorted and distinct; R: its counterclockwise hull from the first item
    template<typename I, typename F> vector<I> cycle(vector<I> q, F at, bool keep_collinear) {
        if (degenerate(q, at, keep_collinear)) { return q; }
        vector<I> h; h.reserve(q.size() + 1);
        chain(q, at, keep_collinear, false, h); h.pop_back();
        chain(q, at, keep_collinear, true, h); h.pop_back();
        return h;}
    // D: q sorted and distinct; R: its lower or upper chain left to right
    template<typename I, typename F> vector<I> side(const vector<I> &q, F at, bool keep_collinear, bool upper) {
        vector<I> h; h.reserve(q.size());
        chain(q, at, keep_collinear, upper, h);
        if (upper) { reverse(h.begin(), h.end()); }
        return h;}
} // namespace hull_detail

// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: as convexHull
template<typename T> vector<Point2<T>> convexHullSorted(vector<Point2<T>> p, bool keep_collinear = false) {
    hull_detail::dedupe(p);
    return hull_detail::cycle(std::move(p), std::identity{}, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// D: integral, n <= INT_MAX; R: the distinct counterclockwise hull from the lexicographic minimum
template<typename T> vector<Point2<T>> convexHull(vector<Point2<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return convexHullSorted(std::move(p), keep_collinear);}
// T: O(n * log(n)); M: O(n)
// D: floating, finite, n <= INT_MAX; R: as convexHull with orientation signs rounded in long double
template<typename T> vector<Point2<T>> convexHullApprox(vector<Point2<T>> p, bool keep_collinear = false) {
    static_assert(std::is_floating_point_v<T>); assert(p.size() <= INT_MAX);
    for ([[maybe_unused]] auto q : p) { assert(std::isfinite(q.x) && std::isfinite(q.y)); }
    sort(p.begin(), p.end()); p.erase(unique(p.begin(), p.end()), p.end());
    return hull_detail::cycle(std::move(p), std::identity{}, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of convexHull(p, keep_collinear)
template<typename T> vector<int> convexHullIndices(const vector<Point2<T>> &p, bool keep_collinear = false) {
    return hull_detail::cycle(hull_detail::order(p), [&](int i) { return p[i]; }, keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: as convexHull, by the angular scan
template<typename T> vector<Point2<T>> convexHullGraham(vector<Point2<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end()); hull_detail::dedupe(p);
    if (hull_detail::degenerate(p, std::identity{}, keep_collinear)) { return p; }
    auto o = p.front();
    sort(p.begin() + 1, p.end(), [o](auto a, auto b) {
        int s = orient(o, a, b);
        return s ? s > 0 : dist2(o, a) < dist2(o, b);});
    if (keep_collinear) {
        int i = int(p.size()) - 1;
        while (i > 1 && orient(o, p[i - 1], p.back()) == 0) { --i; }
        reverse(p.begin() + i, p.end());}
    vector<Point2<T>> h; h.reserve(p.size());
    for (const auto &q : p) {
        while (h.size() >= 2) {
            int s = orient(h[h.size() - 2], h.back(), q);
            if (s > 0 || (keep_collinear && s == 0)) { break; }
            h.pop_back();}
        h.push_back(q);}
    return h;}

// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: the distinct lower chain left to right, both ends included
template<typename T> vector<Point2<T>> lowerHullSorted(vector<Point2<T>> p, bool keep_collinear = false) {
    hull_detail::dedupe(p);
    return hull_detail::side(p, std::identity{}, keep_collinear, false);}
// T: O(n); M: O(n)
// D: p lexicographically nondecreasing; R: the distinct upper chain left to right, both ends included
template<typename T> vector<Point2<T>> upperHullSorted(vector<Point2<T>> p, bool keep_collinear = false) {
    hull_detail::dedupe(p);
    return hull_detail::side(p, std::identity{}, keep_collinear, true);}
// T: O(n * log(n)); M: O(n)
// R: as lowerHullSorted of p sorted
template<typename T> vector<Point2<T>> lowerHull(vector<Point2<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return lowerHullSorted(std::move(p), keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: as upperHullSorted of p sorted
template<typename T> vector<Point2<T>> upperHull(vector<Point2<T>> p, bool keep_collinear = false) {
    sort(p.begin(), p.end());
    return upperHullSorted(std::move(p), keep_collinear);}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of lowerHull(p, keep_collinear)
template<typename T> vector<int> lowerHullIndices(const vector<Point2<T>> &p, bool keep_collinear = false) {
    return hull_detail::side(hull_detail::order(p), [&](int i) { return p[i]; }, keep_collinear, false);}
// T: O(n * log(n)); M: O(n)
// R: the first-occurrence indices of upperHull(p, keep_collinear)
template<typename T> vector<int> upperHullIndices(const vector<Point2<T>> &p, bool keep_collinear = false) {
    return hull_detail::side(hull_detail::order(p), [&](int i) { return p[i]; }, keep_collinear, true);}

// T: O(n); M: O(n)
// D: integral, n <= INT_MAX / 2, a simple polyline or ring in order, no closing repeat; R: as convexHull(p)
template<typename T> vector<Point2<T>> convexHullMelkman(const vector<Point2<T>> &p) {
    static_assert(std::is_integral_v<T>); assert(p.size() <= INT_MAX / 2);
    int n = int(p.size()), i = 1;
    if (n == 0) { return {}; }
    Point2<T> a = p[0], b = p[0];
    for (; i < n; ++i) {
        if (orient(a, b, p[i])) { break; }
        b = p[i];}
    if (i == n) { return a == b ? vector{a} : vector{min(a, b), max(a, b)}; }
    if (orient(a, b, p[i]) < 0) { swap(a, b); }
    vector<Point2<T>> d(2 * n + 1);
    int bot = n, top = n + 3;
    d[bot] = d[top] = p[i]; d[bot + 1] = a; d[bot + 2] = b;
    for (++i; i < n; ++i) {
        Point2<T> x = p[i];
        if (orient(d[bot], d[bot + 1], x) > 0 && orient(d[top - 1], d[top], x) > 0) { continue; }
        while (bot + 1 < top && orient(d[bot], d[bot + 1], x) <= 0) { ++bot; }
        d[--bot] = x;
        while (top - 1 > bot && orient(d[top - 1], d[top], x) <= 0) { --top; }
        d[++top] = x;}
    vector<Point2<T>> c(d.begin() + bot, d.begin() + top), h;
    std::rotate(c.begin(), std::min_element(c.begin(), c.end()), c.end());
    hull_detail::chain(c, std::identity{}, false, false, h);
    while (h.size() >= 3 && orient(h[h.size() - 2], h.back(), h[0]) <= 0) { h.pop_back(); }
    return h;}

// T: O(n * out); M: O(out)
// D: integral, n <= INT_MAX; R: as convexHull(p, keep_collinear)
template<typename T> vector<Point2<T>> convexHullJarvis(const vector<Point2<T>> &p, bool keep_collinear = false) {
    static_assert(std::is_integral_v<T>); assert(p.size() <= INT_MAX);
    if (p.empty()) { return {}; }
    using W = geometry_detail::Wide<T>;
    Point2<T> s = *std::min_element(p.begin(), p.end()), a = s, prev = s;
    vector<Point2<T>> h;
    do {
        h.push_back(a);
        Point2<T> b = a;
        for (const auto &c : p) {
            if (c == a || (!orient(prev, a, c)
                           && dot(a.template cast<W>() - prev.template cast<W>(), c.template cast<W>() - a.template cast<W>()) < 0)) { continue; }
            int o = b == a ? -1 : orient(a, b, c);
            if (o < 0 || (o == 0 && (keep_collinear ? dist2(a, c) < dist2(a, b) : dist2(a, b) < dist2(a, c)))) { b = c; }}
        prev = a; a = b;} while (a != prev && a != s && h.size() < p.size()); // guard
    return h;}
