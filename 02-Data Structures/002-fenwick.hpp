#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: N <= INT_MAX, T an additive commutative group
template<typename T>
struct Fenwick {
    int n;
    vector<T> v;

    explicit Fenwick(int N = 0) : n(N) { assert(n >= 0); v.assign(n, T(0)); }
    explicit Fenwick(vector<T> a) : n(0), v(std::move(a)) {
        assert(v.size() <= size_t(INT_MAX)); n = int(v.size());
        for (int i = 0; i < n; ++i) {
            int p = i | (i + 1);
            if (p < n) { v[p] += v[i]; }}}
    Fenwick(std::initializer_list<T> a) : Fenwick(vector<T>(a)) {}

    T get(int i) const { assert(0 <= i && i < n); return sum(i, i + 1); }
    // T: O(n); M: O(n)
    vector<T> values() const {
        vector<T> a = v;
        for (int i = n - 1; i >= 0; --i) {
            int p = i | (i + 1);
            if (p < n) { a[p] -= a[i]; }}
        return a;}

    void set(int i, T x) { add(i, x - get(i)); }
    void add(int i, T x) {
        assert(0 <= i && i < n);
        for (; uint(i) < uint(n); i |= i + 1) { v[i] += x; }}

    T prefixSum(int r) const {
        assert(0 <= r && r <= n);
        T res = T(0);
        for (; r > 0; r &= r - 1) { res += v[r - 1]; }
        return res;}
    T sum(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        return prefixSum(r) - prefixSum(l);}
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n && pred(T(0)));
        T pl = prefixSum(l), acc = T(0);
        int i = 0;
        for (int d = int(std::bit_floor(uint(n))); d > 0; d >>= 1) {
            if (d <= n - i) {
                T next = acc + v[i + d - 1];
                if (i + d <= l || pred(next - pl)) { acc = next; i += d; }}}
        return i;}
    template<typename G>
    int minLeft(int r, G pred) const {
        assert(0 <= r && r <= n && pred(T(0)));
        T pr = prefixSum(r), acc = T(0);
        if (pred(pr)) { return 0; }
        int i = 0;
        for (int d = int(std::bit_floor(uint(n))); d > 0; d >>= 1) {
            if (d < r - i) {
                T next = acc + v[i + d - 1];
                if (!pred(pr - next)) { acc = next; i += d; }}}
        return i + 1;}
    // D: every value >= 0; R: the least i with prefixSum(i + 1) >= x; N: n
    int lowerBound(T x) const { return x <= T(0) ? 0 : descend(std::move(x), std::less<T>{}); }
    // D: every value >= 0; R: the least i with prefixSum(i + 1) > x; N: n
    int upperBound(T x) const { return x < T(0) ? 0 : descend(std::move(x), std::less_equal<T>{}); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const Fenwick &a) {
        vector<T> b = a.values();
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << b[i]; }
        return os;}
    template<typename Out> friend void debugView(const Fenwick &a, Out &out) { out(a.values()); }

protected:
    template<typename C>
    int descend(T x, C below) const {
        int i = 0;
        for (int d = int(std::bit_floor(uint(n))); d > 0; d >>= 1) {
            if (d <= n - i && below(v[i + d - 1], x)) { x -= v[i + d - 1]; i += d; }}
        return i;}
};

// S: O(n); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: N <= INT_MAX, T an additive commutative group
template<typename T>
struct FenwickTimestamp {
    int n;
    uint cur = 0;
    vector<T> v;
    vector<uint> stamp;

    explicit FenwickTimestamp(int N = 0) : n(N) { assert(n >= 0); v.assign(n, T(0)); stamp.assign(n, 0); }

    void add(int i, T x) {
        assert(0 <= i && i < n);
        for (; uint(i) < uint(n); i |= i + 1) {
            if (stamp[i] != cur) { stamp[i] = cur; v[i] = T(0); }
            v[i] += x;}}
    // T: O(n), O(1) for all but one in 2^32 calls; M: O(1)
    void clear() {
        if (++cur == 0) { std::ranges::fill(v, T(0)); }}

    T prefixSum(int r) const {
        assert(0 <= r && r <= n);
        T res = T(0);
        for (; r > 0; r &= r - 1) {
            if (stamp[r - 1] == cur) { res += v[r - 1]; }}
        return res;}
    T sum(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        return prefixSum(r) - prefixSum(l);}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const FenwickTimestamp &a) {
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << a.sum(i, i + 1); }
        return os;}
    template<typename Out> friend void debugView(const FenwickTimestamp &a, Out &out) {
        vector<T> res(a.n);
        for (int i = 0; i < a.n; ++i) { res[i] = a.sum(i, i + 1); }
        out(res);}
};
