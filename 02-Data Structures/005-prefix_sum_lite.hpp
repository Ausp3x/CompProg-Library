#pragma once

#include "../01-Core/01-template.hpp"

// E: a = its prefix sums along every axis of the row-major array with strides stride, or their inverse when inverse
template<typename T>
void sweepLite(vector<T> &a, const vector<int> &stride, bool inverse) {
    int N = int(a.size());
    for (int i = 0; i < int(stride.size()); ++i) {
        int s = stride[i], block = i ? stride[i - 1] : N;
        for (int t = 0; s < block && t < N; ++t) {
            int o = inverse ? N - 1 - t : t;
            if (o % block < s) { continue; }
            if (inverse) { a[o] = a[o] - a[o - s]; }
            else { a[o] += a[o - s]; }}}}

// S: O(N * log(N + 1) + k); U: NA; Q: O(k + 2^f); M: O(N + k)
// D: N = prod(n_i + 1) <= INT_MAX, f = the count of axes with lo_i > 0, row-major cells, boxes [lo_i, hi_i)
template<typename T>
struct PrefixSumNDLite {
    int k;
    vector<int> n, stride;
    vector<T> p;

    PrefixSumNDLite(const vector<T> &a, const vector<int> &shape) : k(int(shape.size())), n(shape), stride(k) {
        int total = 1;
        for (int i = k; i-- > 0; total *= n[i] + 1) { stride[i] = total; }
        p.assign(total, T(0));
        for (int o = 0, j = 0; j < int(a.size()); ++o) {
            if (inside(o)) { p[o] = a[j++]; }}
        sweepLite(p, stride, false);}

    T prefixSum(const vector<int> &c) const { return p[std::inner_product(c.begin(), c.end(), stride.begin(), 0)]; }
    T sum(const vector<int> &lo, const vector<int> &hi) const {
        int off = 0; vector<int> delta;
        for (int i = 0; i < k; ++i) {
            if (lo[i] >= hi[i]) { return T(0); }
            off += hi[i] * stride[i];
            if (lo[i] > 0) { delta.push_back((hi[i] - lo[i]) * stride[i]); }}
        auto rec = [&](auto &&self, int j, int o) -> T {
            return j == int(delta.size()) ? p[o] : self(self, j + 1, o) - self(self, j + 1, o - delta[j]);};
        return rec(rec, 0, off);}

    // T: O(N * (k + 1)); M: O(N)
    friend ostream &operator<<(ostream &os, const PrefixSumNDLite &a) {
        for (int i = 0; const T &x : a.cells()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<class Out> friend void debugView(const PrefixSumNDLite &a, Out &out) { out("shape", a.n); out("cells", a.cells()); }

protected:
    bool inside(int o) const { return std::ranges::all_of(std::views::iota(0, k), [&](int i) { return o / stride[i] % (n[i] + 1) > 0; }); }
    vector<T> cells() const {
        vector<T> q = p, res;
        sweepLite(q, stride, true);
        for (int o = 0; o < int(q.size()); ++o) {
            if (inside(o)) { res.push_back(q[o]); }}
        return res;}
};

// S: O(N * log(N + 1) + k); U: O(k + 2^f); Q: O(N * log(N + 1) + k); M: O(N + k)
// D: N = prod(n_i), the nonzero n_i of product <= INT_MAX, f = the count of axes with hi_i < n_i, boxes [lo_i, hi_i)
template<typename T>
struct DifferenceArrayNDLite {
    int k;
    vector<int> n, stride;
    vector<T> d;

    DifferenceArrayNDLite(const vector<T> &a, const vector<int> &shape) : k(int(shape.size())), n(shape), stride(k), d(a) {
        for (int i = k, s = 1; i-- > 0; s *= n[i]) { stride[i] = s; }
        sweepLite(d, stride, true);}

    void clear() { fill(d.begin(), d.end(), T(0)); }
    void add(const vector<int> &lo, const vector<int> &hi, T w) {
        int off = 0; vector<int> delta;
        for (int i = 0; i < k; ++i) {
            if (lo[i] >= hi[i]) { return; }
            off += lo[i] * stride[i];
            if (hi[i] < n[i]) { delta.push_back((hi[i] - lo[i]) * stride[i]); }}
        auto rec = [&](auto &&self, int j, int o, bool neg) -> void {
            if (j < int(delta.size())) { self(self, j + 1, o, neg); self(self, j + 1, o + delta[j], !neg); }
            else if (neg) { d[o] -= w; }
            else { d[o] += w; }};
        rec(rec, 0, off, false);}

    vector<T> values() const {
        vector<T> a = d;
        sweepLite(a, stride, false);
        return a;}

    friend ostream &operator<<(ostream &os, const DifferenceArrayNDLite &a) {
        for (int i = 0; const T &x : a.values()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<class Out> friend void debugView(const DifferenceArrayNDLite &a, Out &out) { out("shape", a.n); out("cells", a.values()); }
};
