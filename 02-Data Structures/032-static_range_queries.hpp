#pragma once

#include "../01-Core/01-template.hpp"
#include "000-monoids.hpp"
#include "002-fenwick.hpp"
#include "003-segmenttree.hpp"
#include "017-waveletmatrix.hpp"
#include "018-persistentsegmenttree.hpp"

namespace static_range_queries_detail {
    template<typename T>
    vector<pair<T, int>> occurrences(const vector<T> &a) {
        assert(a.size() < (1u << 31));
        vector<pair<T, int>> s;
        s.reserve(a.size());
        for (int i = 0; i < int(a.size()); ++i) { s.push_back({a[i], i}); }
        std::stable_sort(s.begin(), s.end(), [](const auto &x, const auto &y) { return x.first < y.first; });
        return s;}

    inline vector<int> byRight(const vector<pair<int, int>> &qs, int n) {
        int q = int(qs.size());
        vector<int> start(size_t(n) + 2), res(q);
        for (auto [l, r] : qs) { assert(0 <= l && l <= r && r <= n); ++start[r + 1]; }
        for (int i = 0; i <= n; ++i) { start[i + 1] += start[i]; }
        for (int j = 0; j < q; ++j) { res[start[qs[j].second]++] = j; }
        return res;}
} // namespace static_range_queries_detail


// --- COUNTING VALUES ---

// T: O((n + q) * log(n)); M: O(n + q)
template<typename T>
vector<int> staticRangeCountDistinct(const vector<T> &a, const vector<pair<int, int>> &qs) {
    int n = int(a.size());
    auto s = static_range_queries_detail::occurrences(a);
    vector<int> prv(n, -1), res(qs.size());
    for (int k = 1; k < n; ++k) {
        if (!(s[k - 1].first < s[k].first)) { prv[s[k].second] = s[k - 1].second; }}
    Fenwick<int> fw(n);
    int i = 0;
    for (int j : static_range_queries_detail::byRight(qs, n)) {
        auto [l, r] = qs[j];
        for (; i < r; ++i) {
            fw.add(i, 1);
            if (prv[i] >= 0) { fw.add(prv[i], -1); }}
        res[j] = fw.sum(l, r);}
    return res;}

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n)
template<typename T>
struct StaticRangeFrequency {
    int n;
    vector<pair<T, int>> s;

    explicit StaticRangeFrequency(const vector<T> &a = {}) : n(int(a.size())), s(static_range_queries_detail::occurrences(a)) {}

    int count(int l, int r, const T &x) const { assert(0 <= l && l <= r && r <= n); return lowerIndex(x, r) - lowerIndex(x, l); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const StaticRangeFrequency &a) {
        vector<T> v = a.values();
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << v[i]; }
        return os;}
    template<typename Out> friend void debugView(const StaticRangeFrequency &a, Out &out) { out(a.values()); }

protected:
    int lowerIndex(const T &x, int i) const {
        auto less = [](const pair<T, int> &p, const pair<T, int> &k) {
            return p.first < k.first || (!(k.first < p.first) && p.second < k.second);};
        return int(lower_bound(s.begin(), s.end(), pair<T, int>{x, i}, less) - s.begin());}
    vector<T> values() const {
        vector<const T *> at(n);
        for (const auto &[x, i] : s) { at[i] = &x; }
        vector<T> res;
        res.reserve(n);
        for (const T *x : at) { res.push_back(*x); }
        return res;}
};


// --- MEX ---

// T: O((n + q) * log(n)); M: O(n + q)
// D: T an integer type other than bool and the character types, n <= 2^29
template<typename T>
vector<int> rangeMex(const vector<T> &a, const vector<pair<int, int>> &qs) {
    assert(a.size() <= size_t(1 << 29));
    int n = int(a.size());
    vector<int> res(qs.size());
    SegmentTree<Min<int>> last(vector<int>(n, -1));
    int i = 0;
    for (int j : static_range_queries_detail::byRight(qs, n)) {
        auto [l, r] = qs[j];
        for (; i < r; ++i) {
            if (std::cmp_less_equal(0, a[i]) && std::cmp_less(a[i], n)) { last.set(int(a[i]), i); }}
        res[j] = last.maxRight(0, [&](int x) { return x >= l; });}
    return res;}

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n * log(n))
struct PersistentRangeMex {
    int n;
    PersistentSegmentTree<Min<int>> tree;
    vector<int> ver;

    PersistentRangeMex() : PersistentRangeMex(vector<int>{}) {}
    template<typename T>
    explicit PersistentRangeMex(const vector<T> &a) : n(int(a.size())), tree(lng(a.size()), -1), ver(a.size() + 1) {
        assert(a.size() < (1u << 26));
        auto in = [&](const T &x) { return std::cmp_less_equal(0, x) && std::cmp_less(x, n); };
        tree.reserve(int(std::count_if(a.begin(), a.end(), in) + 2) * (std::bit_width(uint(n)) + 1));
        for (int i = 0; i < n; ++i) { ver[i + 1] = in(a[i]) ? tree.set(ver[i], lng(a[i]), i) : ver[i]; }}

    int mex(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        return int(tree.maxRight(ver[r], 0, [&](int x) { return x >= l; }));}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const PersistentRangeMex &a) {
        for (int r = 1; r <= a.n; ++r) { os << (r > 1 ? " " : "") << a.mex(0, r); }
        return os;}
    template<typename Out> friend void debugView(const PersistentRangeMex &a, Out &out) {
        vector<int> res(a.n);
        for (int r = 1; r <= a.n; ++r) { res[r - 1] = a.mex(0, r); }
        out(res);}
};


// --- FREQUENT VALUES ---

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n)
// D: T default-constructible, totally ordered by < and comparable by ==, n <= 2^29
template<typename T>
struct RangeMajority {
    StaticRangeFrequency<T> freq;
    SegmentTree<MajorityVote<T>> votes;

    explicit RangeMajority(const vector<T> &a = {}) : freq(a), votes(leaves(a)) {}

    // R: res = the value filling more than half of [l, r); N: false when there is none, res unchanged
    bool majority(int l, int r, T &res) const {
        assert(0 <= l && l <= r && r <= freq.n);
        if (l == r) { return false; }
        T x = votes.prod(l, r).x;
        if (2 * freq.count(l, r, x) <= r - l) { return false; }
        res = std::move(x);
        return true;}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const RangeMajority &a) { return os << a.freq; }
    template<typename Out> friend void debugView(const RangeMajority &a, Out &out) { debugView(a.freq, out); }

protected:
    static vector<typename MajorityVote<T>::S> leaves(const vector<T> &a) {
        vector<typename MajorityVote<T>::S> res;
        res.reserve(a.size());
        for (const T &x : a) { res.push_back(MajorityVote<T>::leaf(x)); }
        return res;}
};

// S: O(n * log(n)); U: NA; Q: O((1 + len / t) * log(n)); M: O(n * log(n))
// D: T totally ordered by < and comparable by ==, n < 2^31, len = r - l
template<typename T>
struct RangeThresholdFrequency {
    WaveletMatrix<T> wm;

    explicit RangeThresholdFrequency(const vector<T> &a = {}) : wm(a) {}

    // D: t >= 1; R: each (value, count) of [l, r) with count >= t, by increasing value
    vector<pair<T, int>> frequent(int l, int r, int t) const {
        assert(0 <= l && l <= r && r <= wm.n && t >= 1);
        vector<pair<T, int>> res;
        for (lng k = lng(t) - 1; t > 0 && k < r - l;) { // guard
            const T &x = wm.kth(l, r, int(k));
            int a = l, b = r, less = wm.descend(a, b, wm.lowerRank(x));
            if (b - a >= t) { res.push_back({x, b - a}); }
            k = (lng(less) + (b - a) + t) / t * t - 1;}
        return res;}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const RangeThresholdFrequency &a) {
        for (int i = 0; i < a.wm.n; ++i) { os << (i ? " " : "") << a.wm.access(i); }
        return os;}
    template<typename Out> friend void debugView(const RangeThresholdFrequency &a, Out &out) {
        vector<T> res;
        for (int i = 0; i < a.wm.n; ++i) { res.push_back(a.wm.access(i)); }
        out(res);}
};
