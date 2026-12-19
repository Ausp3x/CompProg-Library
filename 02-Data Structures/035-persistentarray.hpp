#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n), O(k + log_k(n)) for a fill value; U: O(k * log_k(n)); Q: O(log_k(n)); M: O(n + k * s * log_k(n))
// D: k = 2^B, s = the number of sets
template<typename T, int B = 3>
struct PersistentArray {
    static_assert(1 <= B && B <= 8);
    static constexpr int K = 1 << B;
    int n, h = 0;
    vector<int> ch, roots;
    vector<T> val;

    explicit PersistentArray(const vector<T> &a) : n(int(a.size())), val(a) {
        assert(a.size() <= size_t(INT_MAX));
        while ((lng(K) << (B * h)) < n) { ++h; }
        val.resize(max<size_t>((val.size() + K - 1) / K, 1) * K);
        int b = 0, m = int(val.size() / K);
        for (int i = 0; i < h; ++i) {
            int nb = int(ch.size() / K), nm = (m + K - 1) / K;
            for (int j = 0; j < nm * K; ++j) { ch.push_back(b + min(j, m - 1)); }
            b = nb; m = nm;}
        roots.push_back(b);}
    PersistentArray(int N, const T &x) : n(N), ch(K, 0), roots{0}, val(K, x) {
        assert(n >= 0);
        while ((lng(K) << (B * h)) < n) { ++h; }}

    // R: a reference valid until the next set
    typename vector<T>::const_reference get(int v, int p) const {
        assert(0 <= v && v < versionCount() && 0 <= p && p < n);
        int t = roots[v];
        for (int s = B * h; s > 0; s -= B) { t = ch[t * K + ((p >> s) & (K - 1))]; }
        return val[t * K + (p & (K - 1))];}
    int versionCount() const { return int(roots.size()); }

    // R: the id of a new version, versionCount() - 1; E: adds it, v unchanged
    int set(int v, int p, T x) {
        assert(0 <= v && v < versionCount() && 0 <= p && p < n);
        int res = clone(roots[v], h == 0), t = res;
        for (int s = B * h; s > 0; s -= B) {
            int c = t * K + ((p >> s) & (K - 1));
            t = ch[c] = clone(ch[c], s == B);}
        val[t * K + (p & (K - 1))] = std::move(x);
        roots.push_back(res);
        return versionCount() - 1;}

    // T: O(n); M: O(n)
    vector<T> toVector(int v) const {
        assert(0 <= v && v < versionCount());
        vector<T> res;
        res.reserve(n);
        auto dfs = [&](auto &&dfs, int t, int s) -> void {
            for (int c = 0; c < K && int(res.size()) < n; ++c) {
                if (s) { dfs(dfs, ch[t * K + c], s - B); }
                else { res.push_back(val[t * K + c]); }}};
        if (n) { dfs(dfs, roots[v], B * h); }
        return res;}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PersistentArray &a) {
        vector<T> b = a.toVector(a.versionCount() - 1);
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << b[i]; }
        return os;}
    template<class Out> friend void debugView(const PersistentArray &a, Out &out) {
        for (int v = 0; v < a.versionCount(); ++v) { out.node(0, std::to_string(v), a.toVector(v)); }}

protected:
    // R: the id of a copy of node t, of a leaf chunk when leaf
    int clone(int t, bool leaf) {
        if (leaf) {
            val.resize(val.size() + K); std::copy_n(val.begin() + t * K, K, val.end() - K);
            return int(val.size() / K) - 1;}
        ch.resize(ch.size() + K); std::copy_n(ch.begin() + t * K, K, ch.end() - K);
        return int(ch.size() / K) - 1;}
};
