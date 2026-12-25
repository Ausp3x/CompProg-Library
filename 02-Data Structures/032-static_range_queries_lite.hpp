#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n * log(n))
// D: T an integer type other than bool and the character types, n < 2^26
struct PersistentRangeMexLite {
    int n;
    vector<int> lc{0}, rc{0}, last{-1}, ver;

    template<typename T>
    explicit PersistentRangeMexLite(const vector<T> &a) : n(int(a.size())), ver(a.size() + 1) {
        assert(a.size() < (1u << 26));
        for (int i = 0; i < n; ++i) {
            ver[i + 1] = std::cmp_less_equal(0, a[i]) && std::cmp_less(a[i], n) ? set(ver[i], 0, n, int(a[i]), i) : ver[i];}}

    int mex(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        int t = ver[r], lo = 0, hi = n;
        while (hi - lo > 1) {
            int m = (lo + hi) / 2;
            if (last[lc[t]] < l) { t = lc[t]; hi = m; }
            else { t = rc[t]; lo = m; }}
        return last[t] < l ? lo : hi;}

    template<typename Out> friend void debugView(const PersistentRangeMexLite &a, Out &out) {
        vector<int> res(a.n);
        for (int r = 1; r <= a.n; ++r) { res[r - 1] = a.mex(0, r); }
        out(res);}

protected:
    int set(int t, int lo, int hi, int p, int i) {
        int u = int(last.size());
        lc.push_back(lc[t]); rc.push_back(rc[t]); last.push_back(i);
        if (hi - lo > 1) {
            int m = (lo + hi) / 2;
            if (p < m) { lc[u] = set(lc[t], lo, m, p, i); }
            else { rc[u] = set(rc[t], m, hi, p, i); }
            last[u] = min(last[lc[u]], last[rc[u]]);}
        return u;}
};

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n)
// D: T default-constructible, totally ordered by < and comparable by ==, n <= 2^29
template<typename T>
struct RangeMajorityLite {
    int n;
    vector<pair<T, int>> s, votes;

    explicit RangeMajorityLite(const vector<T> &a) : n(int(a.size())), votes(2 * a.size()) {
        assert(a.size() <= size_t(1 << 29));
        for (int i = 0; i < n; ++i) { s.push_back({a[i], i}); votes[n + i] = {a[i], 1}; }
        sort(s.begin(), s.end());
        for (int i = n - 1; i > 0; --i) { votes[i] = vote(votes[2 * i], votes[2 * i + 1]); }}

    // R: res = the value filling more than half of [l, r); N: false when there is none, res unchanged
    bool majority(int l, int r, T &res) const {
        assert(0 <= l && l <= r && r <= n);
        pair<T, int> c{T(), 0};
        for (int i = l + n, j = r + n; i < j; i >>= 1, j >>= 1) {
            if (i & 1) { c = vote(c, votes[i++]); }
            if (j & 1) { c = vote(c, votes[--j]); }}
        auto at = [&](int i) { return lower_bound(s.begin(), s.end(), pair<T, int>{c.first, i}) - s.begin(); };
        if (l == r || 2 * (at(r) - at(l)) <= r - l) { return false; }
        res = std::move(c.first);
        return true;}

    template<typename Out> friend void debugView(const RangeMajorityLite &a, Out &out) {
        vector<T> res;
        for (int i = 0; i < a.n; ++i) { res.push_back(a.votes[a.n + i].first); }
        out(res);}

protected:
    static pair<T, int> vote(const pair<T, int> &a, const pair<T, int> &b) {
        if (a.first == b.first) { return {a.first, a.second + b.second}; }
        return a.second >= b.second ? pair<T, int>{a.first, a.second - b.second} : pair<T, int>{b.first, b.second - a.second};}
};
