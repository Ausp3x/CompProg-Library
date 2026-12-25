#pragma once
#include "../01-Core/01-template.hpp"
#include "../02-Data Structures/007-ordered_set.hpp"
#include "002-customhash.hpp"

// T: O(m * log(m + 1)); M: O(m)
// D: m <= INT_MAX / 2 intervals (l, r) with l <= r under comp; R: the compression of every l and r
template<typename T, typename Compare = std::less<T>>
CoordinateCompression<T, Compare> compressEndpoints(const vector<pair<T, T>> &intervals, Compare comp = {}) {
    assert(intervals.size() <= INT_MAX / 2);
    vector<T> values; values.reserve(2 * intervals.size());
    for (const auto &[l, r] : intervals) {
        assert(!comp(r, l));
        values.push_back(l); values.push_back(r);}
    return CoordinateCompression<T, Compare>(std::move(values), comp);}

// T: O(n * log(n + 1)); M: O(n)
// D: n <= INT_MAX; R: the indices of a in sorted order, equivalent values by index
template<typename T, typename Compare = std::less<T>>
vector<int> argsort(const vector<T> &a, Compare cmp = {}) {
    assert(a.size() <= size_t(INT_MAX));
    vector<int> ord(a.size());
    iota(ord.begin(), ord.end(), 0);
    std::stable_sort(ord.begin(), ord.end(), [&](int i, int j) { return cmp(a[i], a[j]); });
    return ord;}
// T: as argsort; M: O(n)
// D: n <= INT_MAX; R: res[i] = the position of i in argsort(a, cmp)
template<typename T, typename Compare = std::less<T>>
vector<int> stableRanks(const vector<T> &a, Compare cmp = {}) {
    vector<int> ord = argsort(a, cmp), res(ord.size());
    for (int i = 0; i < int(ord.size()); ++i) { res[ord[i]] = i; }
    return res;}

namespace compression_detail {
    // D: a nonempty; R: {min(a), max(a) - min(a)}
    inline pair<lng, ulng> valueSpan(const vector<lng> &a) {
        auto [lo, hi] = std::minmax_element(a.begin(), a.end());
        return {*lo, ulng(*hi) - ulng(*lo)};}

    template<typename T>
    ostream &print(ostream &os, const vector<T> &a) {
        for (int i = 0; i < int(a.size()); ++i) { os << (i ? " " : "") << a[i]; }
        return os;}
} // namespace compression_detail

// T: O(n + V); M: O(n + V)
// D: n <= INT_MAX, V = max(a) - min(a) + 1 <= INT_MAX; R: {the id of each a[i], the sorted distinct values}
inline pair<vector<int>, vector<lng>> compressCounting(const vector<lng> &a) {
    assert(a.size() <= size_t(INT_MAX));
    if (a.empty()) { return {}; }
    auto [mn, span] = compression_detail::valueSpan(a);
    if (span >= ulng(INT_MAX)) { assert(span < ulng(INT_MAX)); return {}; } // guard
    vector<int> id(span + 1, -1), res; vector<lng> values;
    for (lng x : a) { id[ulng(x) - ulng(mn)] = 0; }
    for (ulng v = 0; v <= span; ++v) {
        if (!id[v]) { id[v] = int(values.size()); values.push_back(lng(ulng(mn) + v)); }}
    res.reserve(a.size());
    for (lng x : a) { res.push_back(id[ulng(x) - ulng(mn)]); }
    return {std::move(res), std::move(values)};}
// T: as compressCounting; M: O(n + V)
// D: n <= INT_MAX, V = max(a) - min(a) + 1 <= INT_MAX; R: stableRanks(a)
inline vector<int> stableRanksCounting(const vector<lng> &a) {
    assert(a.size() <= size_t(INT_MAX));
    if (a.empty()) { return {}; }
    auto [mn, span] = compression_detail::valueSpan(a);
    if (span >= ulng(INT_MAX)) { assert(span < ulng(INT_MAX)); return {}; } // guard
    vector<int> start(span + 2), res; res.reserve(a.size());
    for (lng x : a) { ++start[ulng(x) - ulng(mn) + 1]; }
    for (ulng v = 0; v <= span; ++v) { start[v + 1] += start[v]; }
    for (lng x : a) { res.push_back(start[ulng(x) - ulng(mn)]++); }
    return res;}

// T: NA; M: O(n)
template<typename T, typename Compare = std::less<T>>
struct PointCompression {
    CoordinateCompression<T, Compare> xs, ys;
    // ids[i] = the pair (x id, y id) of point i
    vector<pair<int, int>> ids;

    friend ostream &operator<<(ostream &os, const PointCompression &p) {
        os << p.xs << '\n' << p.ys << '\n';
        for (int i = 0; i < int(p.ids.size()); ++i) { os << (i ? " " : "") << p.ids[i].first << ' ' << p.ids[i].second; }
        return os;}
    template<typename Out> friend void debugView(const PointCompression &p, Out &out) {
        out("xs", p.xs); out("ys", p.ys); out("ids", p.ids);}
};
// T: O(n * log(n + 1)); M: O(n)
// D: n <= INT_MAX
template<typename T, typename Compare = std::less<T>>
PointCompression<T, Compare> compressPoints(const vector<pair<T, T>> &points, Compare cmp = {}) {
    assert(points.size() <= size_t(INT_MAX));
    vector<T> x, y; x.reserve(points.size()); y.reserve(points.size());
    for (const auto &[a, b] : points) { x.push_back(a); y.push_back(b); }
    PointCompression<T, Compare> res{CoordinateCompression<T, Compare>(std::move(x), cmp),
                                     CoordinateCompression<T, Compare>(std::move(y), cmp), {}};
    res.ids.reserve(points.size());
    for (const auto &[a, b] : points) { res.ids.emplace_back(res.xs.index(a), res.ys.index(b)); }
    return res;}

// S: O(1); U: O(log(n + 1)) amortized; Q: O(log(n + 1)); M: O(n)
// D: at most INT_MAX classes, n = the most held so far; R: ids 0, 1, ... in the order of first appearance
template<typename T, typename Compare = std::less<T>>
struct EncounterCompression {
    map<T, int, Compare> ids;
    vector<T> values;
    explicit EncounterCompression(Compare comp = {}) : ids(comp) {}

    int size() const { return int(values.size()); }
    // R: the id of x, a new one at its first appearance
    int add(const T &x) {
        auto it = ids.lower_bound(x);
        if (it != ids.end() && !ids.key_comp()(x, it->first)) { return it->second; }
        assert(values.size() < INT_MAX);
        int i = size(); values.push_back(x); ids.emplace_hint(it, x, i);
        return i;}
    // N: -1 when x is absent
    int id(const T &x) const { auto it = ids.find(x); return it == ids.end() ? -1 : it->second; }
    // D: i in [0, size()); R: the first x added with id i
    typename vector<T>::const_reference value(int i) const { assert(0 <= i && i < size()); return values[i]; }
    void clear() { ids.clear(); values.clear(); }

    friend ostream &operator<<(ostream &os, const EncounterCompression &e) { return compression_detail::print(os, e.values); }
    template<typename Out> friend void debugView(const EncounterCompression &e, Out &out) { out(e.values); }
};

// S: O(1); U: O(1) expected amortized; Q: O(1) expected; M: O(n)
// D: Map(0, hash) empty, operator[] inserts 0, at most INT_MAX keys, n = the most held; R: ids by first appearance
template<typename T, typename Hash = CustomHash, typename Map = unordered_map<T, int, Hash>>
struct HashedEncounterCompression {
    // ids[x] = the id of x, plus 1
    Map ids;
    vector<T> values;
    explicit HashedEncounterCompression(Hash hash = {}) : ids(0, hash) {}

    int size() const { return int(values.size()); }
    // R: the id of x, a new one at its first appearance
    int add(const T &x) {
        int &i = ids[x];
        if (!i) { assert(values.size() < INT_MAX); values.push_back(x); i = size(); }
        return i - 1;}
    // N: -1 when x is absent
    int id(const T &x) const { auto it = ids.find(x); return it == ids.end() ? -1 : it->second - 1; }
    // D: i in [0, size()); R: the first x added with id i
    typename vector<T>::const_reference value(int i) const { assert(0 <= i && i < size()); return values[i]; }
    void clear() { ids.clear(); values.clear(); }

    friend ostream &operator<<(ostream &os, const HashedEncounterCompression &e) { return compression_detail::print(os, e.values); }
    template<typename Out> friend void debugView(const HashedEncounterCompression &e, Out &out) { out(e.values); }
};
