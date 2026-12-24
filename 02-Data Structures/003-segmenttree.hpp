#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: N <= 2^29, M a monoid
template<typename M>
struct SegmentTree {
    using S = typename M::S;
    static constexpr int MAX_SIZE = 1 << 29;
    [[no_unique_address]] M m;
    int n, base;
    vector<S> tree;

    explicit SegmentTree(int N = 0, M mon = {}) : m(std::move(mon)), n(N), base(1) {
        assert(0 <= n && n <= MAX_SIZE);
        n = std::clamp(n, 0, MAX_SIZE); // guard
        while (base < n) { base *= 2; }
        tree.assign(2 * base, m.e());}
    explicit SegmentTree(const vector<S> &a, M mon = {}) : SegmentTree(checkedSize(a.size()), std::move(mon)) {
        std::copy_n(a.begin(), n, tree.begin() + base); // guard
        for (int i = base - 1; i; --i) { tree[i] = m.op(tree[2 * i], tree[2 * i + 1]); }}
    SegmentTree(std::initializer_list<S> a, M mon = {}) : SegmentTree(vector<S>(a), std::move(mon)) {}

    // T: O(1); M: O(1)
    typename vector<S>::const_reference get(int p) const { assert(0 <= p && p < n); return tree[base + p]; }
    // T: O(1); M: O(1)
    typename vector<S>::const_reference allProd() const { return tree[1]; }
    // T: O(n); M: O(n)
    vector<S> values() const { return vector<S>(tree.begin() + base, tree.begin() + base + n); }

    void set(int p, const S &x) {
        assert(0 <= p && p < n);
        p += base; tree[p] = x;
        while ((p >>= 1) > 0) { tree[p] = m.op(tree[2 * p], tree[2 * p + 1]); }}
    void apply(int p, const S &x) { assert(0 <= p && p < n); set(p, m.op(tree[base + p], x)); }
    // T: O(k + d * log(2 * n / d)); M: O(k)
    // D: k = a.size(), p nondecreasing over d distinct positions; E: a repeated p keeps its last x
    void setManySorted(const vector<pair<int, S>> &a) {
        assert(a.empty() || (0 <= a[0].first && a.back().first < n));
        assert(std::ranges::adjacent_find(a, [](const auto &x, const auto &y) { return x.first > y.first; }) == a.end());
        vector<int> q; q.reserve(a.size());
        for (const auto &[p, x] : a) { tree[base + p] = x; q.push_back(base + p); }
        while (!q.empty() && q[0] > 1) {
            int k = 0;
            for (int u : q) {
                if (!k || q[k - 1] != u >> 1) { q[k++] = u >> 1; }}
            q.resize(k);
            for (int u : q) { tree[u] = m.op(tree[2 * u], tree[2 * u + 1]); }}}

    S prod(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        S left = m.e(), right = m.e();
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { left = m.op(left, tree[l++]); }
            if (r & 1) { right = m.op(tree[--r], right); }}
        return m.op(left, right);}
    vector<int> prodIds(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        vector<int> res, right;
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { res.push_back(l++); }
            if (r & 1) { right.push_back(--r); }}
        res.insert(res.end(), right.rbegin(), right.rend());
        return res;}
    // D: act(x, s) a right action of M
    template<typename X, typename G>
    X fold(int l, int r, X x, G act) const {
        assert(0 <= l && l <= r && r <= n);
        int nodes[30], k = 0;
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { x = act(std::move(x), tree[l++]); }
            if (r & 1) { nodes[k++] = --r; }}
        while (k) { x = act(std::move(x), tree[nodes[--k]]); }
        return x;}
    // D: act(s, x) a left action of M
    template<typename X, typename G>
    X foldRight(int l, int r, X x, G act) const {
        assert(0 <= l && l <= r && r <= n);
        int nodes[30], k = 0;
        for (l += base, r += base; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { nodes[k++] = l++; }
            if (r & 1) { x = act(tree[--r], std::move(x)); }}
        while (k) { x = act(tree[nodes[--k]], std::move(x)); }
        return x;}

    // D: pred(m.e()), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n && pred(m.e()));
        if (l == n) { return n; }
        S acc = m.e(); l += base;
        do {
            while (!(l & 1)) { l >>= 1; }
            S next = m.op(acc, tree[l]);
            if (!pred(next)) {
                while (l < base) {
                    l *= 2; next = m.op(acc, tree[l]);
                    if (pred(next)) { acc = std::move(next); ++l; }}
                return l - base;}
            acc = std::move(next); ++l;} while ((l & -l) != l);
        return n;}
    // D: as maxRight
    template<typename G>
    int minLeft(int r, G pred) const {
        assert(0 <= r && r <= n && pred(m.e()));
        if (r == 0) { return 0; }
        S acc = m.e(); r += base;
        do {
            --r;
            while (r > 1 && (r & 1)) { r >>= 1; }
            S next = m.op(tree[r], acc);
            if (!pred(next)) {
                while (r < base) {
                    r = 2 * r + 1; next = m.op(tree[r], acc);
                    if (pred(next)) { acc = std::move(next); --r; }}
                return r + 1 - base;}
            acc = std::move(next);} while ((r & -r) != r);
        return 0;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const SegmentTree &a) {
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << a.tree[a.base + i]; }
        return os;}
    template<typename Out> friend void debugView(const SegmentTree &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    out.node(std::countr_zero(uint(a.base / w)), "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")",
                             a.tree[(a.base + l) / w]);}}}
        else { out(a.values()); }}

protected:
    static int checkedSize(size_t n) { assert(n <= MAX_SIZE); return int(n); }
};
