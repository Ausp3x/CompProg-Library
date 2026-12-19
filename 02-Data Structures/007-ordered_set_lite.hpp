#pragma once

#include "../01-Core/01-template.hpp"

// S: O(u * log(u + 1)); U: O(log(m + 1)); Q: O(log(m + 1)); M: O(u)
// D: u = universe.size(), m = the number of distinct keys in it, T totally ordered by <
template<typename T>
struct OrderedMultiSetOfflineLite {
    vector<T> keys;
    // cnt[i] = the number of elements whose key index is in [i & (i + 1), i]
    vector<int> cnt;
    int n = 0;

    explicit OrderedMultiSetOfflineLite(vector<T> universe = {}) : keys(std::move(universe)) {
        sort(keys.begin(), keys.end());
        keys.erase(unique(keys.begin(), keys.end()), keys.end());
        cnt.assign(keys.size(), 0);}

    int size() const { return n; }
    bool empty() const { return n == 0; }

    // D: x equal to a key of the universe
    void insert(const T &x) {
        int i = index(x);
        assert(i >= 0 && n < INT_MAX);
        add(i, 1); ++n;}
    bool eraseOne(const T &x) {
        if (count(x) == 0) { return false; }
        add(index(x), -1); --n; return true;}
    // T: O(m); M: O(1)
    void clear() { cnt.assign(cnt.size(), 0); n = 0; }

    int count(const T &x) const { int i = index(x); return i < 0 ? 0 : sum(i + 1) - sum(i); }
    int rank(const T &x) const { return sum(int(lower_bound(keys.begin(), keys.end(), x) - keys.begin())); }
    int upperRank(const T &x) const { return sum(int(upper_bound(keys.begin(), keys.end(), x) - keys.begin())); }
    // D: 0 <= k < size()
    T findByOrder(int k) const {
        assert(0 <= k && k < n);
        int i = 0, m = int(cnt.size());
        for (int d = int(std::bit_floor(uint(m))); d > 0; d >>= 1) {
            if (d <= m - i && cnt[i + d - 1] <= k) { k -= cnt[i + d - 1]; i += d; }}
        return keys[i];}
    // R: res = the least element >= x; N: false when there is none, res unchanged
    bool lowerBound(const T &x, T &res) const { return pick(rank(x), res); }
    // R: res = the least element > x; N: false when there is none, res unchanged
    bool upperBound(const T &x, T &res) const { return pick(upperRank(x), res); }
    // R: res = the greatest element <= x; N: false when there is none, res unchanged
    bool prev(const T &x, T &res) const { return pick(upperRank(x) - 1, res); }

    // T: O(n * log(m + 1)); M: O(1)
    friend ostream &operator<<(ostream &os, const OrderedMultiSetOfflineLite &a) {
        for (int k = 0; k < a.n; ++k) { os << (k ? " " : "") << a.findByOrder(k); }
        return os;}
    template<class Out> friend void debugView(const OrderedMultiSetOfflineLite &a, Out &out) {
        vector<T> res;
        for (int k = 0; k < a.n; ++k) { res.push_back(a.findByOrder(k)); }
        out(res);}

protected:
    int index(const T &x) const {
        int i = int(lower_bound(keys.begin(), keys.end(), x) - keys.begin());
        return i < int(keys.size()) && !(x < keys[i]) ? i : -1;}
    void add(int i, int x) {
        for (; i < int(cnt.size()); i |= i + 1) { cnt[i] += x; }}
    int sum(int r) const {
        int res = 0;
        for (; r > 0; r &= r - 1) { res += cnt[r - 1]; }
        return res;}
    bool pick(int k, T &res) const {
        if (k < 0 || k >= n) { return false; }
        res = findByOrder(k); return true;}
};
