#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: n <= 2^29, op associative with identity e
template<typename T, typename F = T (*)(T, T)>
struct SegmentTreeLite {
    F op;
    T e;
    int n, base = 1;
    vector<T> tree;

    SegmentTreeLite(int N, F op, std::type_identity_t<T> e) : op(op), e(e), n(N) {
        assert(0 <= n && n <= 1 << 29);
        n = std::clamp(n, 0, 1 << 29); // guard
        while (base < n) { base *= 2; }
        tree.assign(2 * base, e);}
    SegmentTreeLite(const vector<T> &a, F op, std::type_identity_t<T> e) : SegmentTreeLite(int(a.size()), op, e) {
        std::copy_n(a.begin(), n, tree.begin() + base); // guard
        for (int i = base - 1; i; --i) { tree[i] = this->op(tree[2 * i], tree[2 * i + 1]); }}
    SegmentTreeLite(std::initializer_list<T> a, F op, std::type_identity_t<T> e) : SegmentTreeLite(vector<T>(a), op, e) {}

    // T: O(1); M: O(1)
    T get(int p) const { assert(0 <= p && p < n); return tree[base + p]; }
    // T: O(1); M: O(1)
    T allProd() const { return tree[1]; }
    // T: O(n); M: O(n)
    vector<T> values() const { return vector<T>(tree.begin() + base, tree.begin() + base + n); }

    void set(int p, const T &x) {
        assert(0 <= p && p < n);
        p += base; tree[p] = x;
        while ((p >>= 1) > 0) { tree[p] = op(tree[2 * p], tree[2 * p + 1]); }}
    void apply(int p, const T &x) { assert(0 <= p && p < n); set(p, op(tree[base + p], x)); }

    T prod(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        T left = e, right = e;
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { left = op(left, tree[l++]); }
            if (r & 1) { right = op(tree[--r], right); }}
        return op(left, right);}
    // D: act(x, s) a right action of op
    template<typename X, typename G>
    X fold(int l, int r, X x, G act) const {
        assert(0 <= l && l <= r && r <= n);
        int nodes[30], k = 0;
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { x = act(std::move(x), tree[l++]); }
            if (r & 1) { nodes[k++] = --r; }}
        while (k) { x = act(std::move(x), tree[nodes[--k]]); }
        return x;}

    // D: pred(e), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n && pred(e));
        if (l == n) { return n; }
        T acc = e; l += base;
        do {
            while (!(l & 1)) { l >>= 1; }
            T next = op(acc, tree[l]);
            if (!pred(next)) {
                while (l < base) {
                    l *= 2; next = op(acc, tree[l]);
                    if (pred(next)) { acc = std::move(next); ++l; }}
                return l - base;}
            acc = std::move(next); ++l;} while ((l & -l) != l);
        return n;}
    // D: as maxRight
    template<typename G>
    int minLeft(int r, G pred) const {
        assert(0 <= r && r <= n && pred(e));
        if (r == 0) { return 0; }
        T acc = e; r += base;
        do {
            --r;
            while (r > 1 && (r & 1)) { r >>= 1; }
            T next = op(tree[r], acc);
            if (!pred(next)) {
                while (r < base) {
                    r = 2 * r + 1; next = op(tree[r], acc);
                    if (pred(next)) { acc = std::move(next); --r; }}
                return r + 1 - base;}
            acc = std::move(next);} while ((r & -r) != r);
        return 0;}

    template<typename Out> friend void debugView(const SegmentTreeLite &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    out.node(std::countr_zero(uint(a.base / w)), "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")",
                             a.tree[(a.base + l) / w]);}}}
        else { out(a.values()); }}
};
