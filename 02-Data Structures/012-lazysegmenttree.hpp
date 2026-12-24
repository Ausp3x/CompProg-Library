#pragma once

#include "../01-Core/01-template.hpp"
#include "000-monoids.hpp"

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: N <= 2^29, A an acted monoid, composition(f, g) = f after g
template<typename A, bool ROLLBACK = false>
struct LazySegmentTree {
    using S = typename A::S;
    using F = typename A::F;
    static constexpr int MAX_SIZE = 1 << 29;
    [[no_unique_address]] A m;
    int n, lg, base;
    vector<S> d;
    vector<F> lz;
    struct Record { int k; S x; F f; };
    // his = the overwritten nodes in order: node, value, pending action
    [[no_unique_address]] std::conditional_t<ROLLBACK, vector<Record>, tuple<>> his;

    // --- CONSTRUCTION ---

    explicit LazySegmentTree(int N = 0, A mon = {}) : m(std::move(mon)), n(N), lg(0) {
        assert(0 <= n && n <= MAX_SIZE);
        n = std::clamp(n, 0, MAX_SIZE); // guard
        while ((1 << lg) < n) { ++lg; }
        base = 1 << lg;
        d.assign(2 * base, m.e());
        lz.assign(base, m.id());}
    explicit LazySegmentTree(const vector<S> &v, A mon = {}) : LazySegmentTree(checkedSize(v.size()), std::move(mon)) {
        std::copy_n(v.begin(), n, d.begin() + base); // guard
        for (int k = base - 1; k; --k) { pull(k); }}

    // --- ACCESS ---

    S get(int p) { assert(0 <= p && p < n); p += base; pushPath(p); return d[p]; }
    // T: O(1); M: O(1)
    typename vector<S>::const_reference allProd() const { return d[1]; }
    // T: O(n); M: O(n)
    vector<S> values() const {
        vector<F> g = lz;
        vector<S> res(d.begin() + base, d.begin() + base + n);
        for (int c = 2; c < base + n; ++c) {
            if (c < base) { g[c] = m.composition(g[c / 2], g[c]); }
            else { res[c - base] = m.mapping(g[c / 2], res[c - base]); }}
        return res;}
    // T: O(1); M: O(1)
    int snapshot() const requires ROLLBACK { return int(his.size()); }

    // --- MUTATION ---

    void set(int p, const S &x) { assert(0 <= p && p < n); p += base; pushPath(p); d[p] = x; pullPath(p); }
    // R: the element at p becomes op(itself, x)
    void combine(int p, const S &x) { assert(0 <= p && p < n); p += base; pushPath(p); d[p] = m.op(d[p], x); pullPath(p); }
    void apply(int p, const F &f) { assert(0 <= p && p < n); p += base; pushPath(p); d[p] = m.mapping(f, d[p]); pullPath(p); }
    void apply(int l, int r, const F &f) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        l += base; r += base; pushBounds(l, r);
        for (int a = l, b = r; a < b; a >>= 1, b >>= 1) {
            if (a & 1) { put(a++, f); }
            if (b & 1) { put(--b, f); }}
        for (int i = 1; i <= lg; ++i) {
            if (((l >> i) << i) != l) { pull(l >> i); }
            if (((r >> i) << i) != r) { pull((r - 1) >> i); }}}
    // T: O(snapshot() - t); M: O(1)
    // D: no rollback below t since snapshot() returned it; E: undoes every later update
    void rollback(int t) requires ROLLBACK {
        assert(0 <= t && t <= snapshot());
        while (snapshot() > max(t, 0)) { // guard
            auto &[k, x, f] = his.back();
            d[k] = x;
            if (k < base) { lz[k] = f; }
            his.pop_back();}}

    // --- QUERIES ---

    S prod(int l, int r) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return m.e(); }
        l += base; r += base; pushBounds(l, r);
        S left = m.e(), right = m.e();
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { left = m.op(left, d[l++]); }
            if (r & 1) { right = m.op(d[--r], right); }}
        return m.op(left, right);}
    // D: act(x, s) a right action of A
    template<typename X, typename G>
    X fold(int l, int r, X x, G act) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return x; }
        l += base; r += base; pushBounds(l, r);
        int nodes[30], k = 0;
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { x = act(std::move(x), d[l++]); }
            if (r & 1) { nodes[k++] = --r; }}
        while (k) { x = act(std::move(x), d[nodes[--k]]); }
        return x;}
    // D: act(s, x) a left action of A
    template<typename X, typename G>
    X foldRight(int l, int r, X x, G act) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return x; }
        l += base; r += base; pushBounds(l, r);
        int nodes[30], k = 0;
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { nodes[k++] = l++; }
            if (r & 1) { x = act(d[--r], std::move(x)); }}
        while (k) { x = act(d[nodes[--k]], std::move(x)); }
        return x;}

    // D: pred(m.e()), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) {
        assert(0 <= l && l <= n && pred(m.e()));
        l = std::clamp(l, 0, n); // guard
        if (l == n) { return n; }
        l += base; pushPath(l);
        S acc = m.e();
        do {
            while (!(l & 1)) { l >>= 1; }
            if (!pred(m.op(acc, d[l]))) {
                while (l < base) {
                    push(l); l *= 2;
                    if (S next = m.op(acc, d[l]); pred(next)) { acc = std::move(next); ++l; }}
                return l - base;}
            acc = m.op(acc, d[l++]);} while ((l & -l) != l);
        return n;}
    // D: as maxRight
    template<typename G>
    int minLeft(int r, G pred) {
        assert(0 <= r && r <= n && pred(m.e()));
        r = std::clamp(r, 0, n); // guard
        if (r == 0) { return 0; }
        r += base; pushPath(r - 1);
        S acc = m.e();
        do {
            --r;
            while (r > 1 && (r & 1)) { r >>= 1; }
            if (!pred(m.op(d[r], acc))) {
                while (r < base) {
                    push(r); r = 2 * r + 1;
                    if (S next = m.op(d[r], acc); pred(next)) { acc = std::move(next); --r; }}
                return r + 1 - base;}
            acc = m.op(d[r], acc);} while ((r & -r) != r);
        return 0;}

    // --- OPERATORS ---

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const LazySegmentTree &a) {
        int i = 0;
        for (const auto &x : a.values()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<typename Out> friend void debugView(const LazySegmentTree &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    int k = (a.base + l) / w, dep = std::countr_zero(uint(a.base / w));
                    out.node(dep, "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")", a.d[k]);
                    if (k >= a.base) { continue; }
                    if constexpr (std::equality_comparable<F>) {
                        if (a.lz[k] == a.m.id()) { continue; }}
                    out.node(dep + 1, "tag", a.lz[k]);}}}
        else { out(a.values()); }}

protected:
    static int checkedSize(size_t n) { assert(n <= MAX_SIZE); return int(n); }
    void pull(int k) { d[k] = m.op(d[2 * k], d[2 * k + 1]); }
    void put(int k, const F &f) {
        d[k] = m.mapping(f, d[k]);
        if (k < base) { lz[k] = m.composition(f, lz[k]); }}
    // D: k = 1 or push(k / 2) ran in the same operation; E: saves both children for rollback first
    void push(int k) {
        if constexpr (ROLLBACK) { save(2 * k); save(2 * k + 1); }
        put(2 * k, lz[k]); put(2 * k + 1, lz[k]); lz[k] = m.id();}
    void save(int k) requires ROLLBACK { his.push_back({k, d[k], k < base ? lz[k] : m.id()}); }
    void pushPath(int p) {
        if constexpr (ROLLBACK) { save(1); }
        for (int i = lg; i >= 1; --i) { push(p >> i); }}
    void pullPath(int p) { for (int i = 1; i <= lg; ++i) { pull(p >> i); }}
    void pushBounds(int l, int r) {
        if constexpr (ROLLBACK) { save(1); }
        for (int i = lg; i >= 1; --i) {
            if (((l >> i) << i) != l) { push(l >> i); }
            if (((r >> i) << i) != r) { push((r - 1) >> i); }}}
};

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + (q + 1) * log(n + 1))
// D: as LazySegmentTree, q = the operations since the snapshot rolled back to, queries included
template<typename A> using RollbackLazySegmentTree = LazySegmentTree<A, true>;

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: N <= 2^29, A with F, composition(f, g) = f after g and id
template<typename A>
struct DualSegmentTree {
    using F = typename A::F;
    static constexpr int MAX_SIZE = 1 << 29;
    [[no_unique_address]] A m;
    int n, lg, base;
    vector<F> lz;

    explicit DualSegmentTree(int N = 0, A mon = {}) : m(std::move(mon)), n(N), lg(0) {
        assert(0 <= n && n <= MAX_SIZE);
        n = std::clamp(n, 0, MAX_SIZE); // guard
        while ((1 << lg) < n) { ++lg; }
        base = 1 << lg;
        lz.assign(2 * base, m.id());}
    explicit DualSegmentTree(const vector<F> &v, A mon = {}) : DualSegmentTree(checkedSize(v.size()), std::move(mon)) {
        std::copy_n(v.begin(), n, lz.begin() + base);} // guard

    // R: the composition of every action applied to p
    F get(int p) const {
        assert(0 <= p && p < n);
        F res = lz[p += base];
        while ((p >>= 1) > 0) { res = m.composition(lz[p], res); }
        return res;}
    // D: A with mapping; R: the value at p when it started as x
    template<typename X> auto get(int p, const X &x) const { return m.mapping(get(p), x); }
    // T: O(n); M: O(n)
    vector<F> values() const {
        vector<F> c = lz;
        for (int k = 2; k < base + n; ++k) { c[k] = m.composition(c[k / 2], c[k]); }
        return vector<F>(c.begin() + base, c.begin() + base + n);}

    void set(int p, const F &f) { assert(0 <= p && p < n); p += base; pushPath(p); lz[p] = f; }
    void apply(int p, const F &f) { assert(0 <= p && p < n); p += base; pushPath(p); lz[p] = m.composition(f, lz[p]); }
    void apply(int l, int r, const F &f) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        l += base; r += base;
        for (int i = lg; i >= 1; --i) {
            if (((l >> i) << i) != l) { push(l >> i); }
            if (((r >> i) << i) != r) { push((r - 1) >> i); }}
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { lz[l] = m.composition(f, lz[l]); ++l; }
            if (r & 1) { --r; lz[r] = m.composition(f, lz[r]); }}}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const DualSegmentTree &a) {
        int i = 0;
        for (const auto &x : a.values()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<typename Out> friend void debugView(const DualSegmentTree &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    out.node(std::countr_zero(uint(a.base / w)), "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")",
                             a.lz[(a.base + l) / w]);}}}
        else { out(a.values()); }}

protected:
    static int checkedSize(size_t n) { assert(n <= MAX_SIZE); return int(n); }
    void push(int k) {
        lz[2 * k] = m.composition(lz[k], lz[2 * k]);
        lz[2 * k + 1] = m.composition(lz[k], lz[2 * k + 1]);
        lz[k] = m.id();}
    void pushPath(int p) { for (int i = lg; i >= 1; --i) { push(p >> i); }}
};

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: N <= 2^29, A with F, a commutative composition and id
template<typename A>
struct CommutativeDualSegmentTree {
    using F = typename A::F;
    static constexpr int MAX_SIZE = 1 << 29;
    [[no_unique_address]] A m;
    int n;
    vector<F> lz;

    explicit CommutativeDualSegmentTree(int N = 0, A mon = {}) : m(std::move(mon)), n(N) {
        assert(0 <= n && n <= MAX_SIZE);
        n = std::clamp(n, 0, MAX_SIZE); // guard
        lz.assign(2 * n, m.id());}
    explicit CommutativeDualSegmentTree(const vector<F> &v, A mon = {})
        : CommutativeDualSegmentTree(checkedSize(v.size()), std::move(mon)) {
        std::copy_n(v.begin(), n, lz.begin() + n);} // guard

    // R: the composition of every action applied to p
    F get(int p) const {
        assert(0 <= p && p < n);
        F res = lz[p += n];
        while ((p >>= 1) > 0) { res = m.composition(lz[p], res); }
        return res;}
    // D: A with mapping; R: the value at p when it started as x
    template<typename X> auto get(int p, const X &x) const { return m.mapping(get(p), x); }
    // T: O(n); M: O(n)
    vector<F> values() const {
        vector<F> c = lz;
        for (int k = 2; k < 2 * n; ++k) { c[k] = m.composition(c[k / 2], c[k]); }
        return vector<F>(c.begin() + n, c.end());}

    void set(int p, const F &f) {
        assert(0 <= p && p < n);
        p += n;
        for (int i = int(std::bit_width(uint(p))) - 1; i >= 1; --i) {
            int k = p >> i;
            lz[2 * k] = m.composition(lz[k], lz[2 * k]);
            lz[2 * k + 1] = m.composition(lz[k], lz[2 * k + 1]);
            lz[k] = m.id();}
        lz[p] = f;}
    // T: O(1); M: O(1)
    void apply(int p, const F &f) { assert(0 <= p && p < n); lz[p + n] = m.composition(f, lz[p + n]); }
    void apply(int l, int r, const F &f) {
        assert(0 <= l && l <= r && r <= n);
        for (l += n, r += n; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { lz[l] = m.composition(f, lz[l]); ++l; }
            if (r & 1) { --r; lz[r] = m.composition(f, lz[r]); }}}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const CommutativeDualSegmentTree &a) {
        int i = 0;
        for (const auto &x : a.values()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<typename Out> friend void debugView(const CommutativeDualSegmentTree &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            vector<int> ends;
            for (int l = 0; l < a.n; ++l) {
                while (!ends.empty() && ends.back() == l) { ends.pop_back(); }
                int w = 1;
                while ((a.n + l) % (2 * w) == 0 && l + 2 * w <= a.n) { w *= 2; }
                for (; w; w /= 2) {
                    out.node(int(ends.size()), "[" + std::to_string(l) + ", " + std::to_string(l + w) + ")", a.lz[(a.n + l) / w]);
                    ends.push_back(l + w);}}}
        else { out(a.values()); }}

protected:
    static int checkedSize(size_t n) { assert(n <= MAX_SIZE); return int(n); }
};

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: N <= 2^29, M = Min, Max, MinIndex or MaxIndex of T, differences of 0 and the values held at any times exact in T
template<typename T, typename M = Min<T>>
struct StarrySkyTree {
    using S = typename M::S;
    static constexpr int MAX_SIZE = 1 << 29;
    int n, base;
    // t[k] = the product under k less the sum of t over the proper ancestors of k
    vector<S> t;

    explicit StarrySkyTree(int N = 0) : StarrySkyTree(vector<T>(checkedSize(N))) {}
    explicit StarrySkyTree(const vector<T> &v) : n(checkedSize(v.size())), base(1) {
        while (base < n) { base *= 2; }
        t.assign(2 * base, leaf(0, T(0)));
        for (int i = 0; i < n; ++i) { t[i + base] = leaf(i, v[i]); }
        for (int k = base - 1; k; --k) { pull(k); }}

    T get(int p) const { assert(0 <= p && p < n); return val(t[p + base]) + above(p + base); }
    S allProd() const { return prod(0, n); }
    // T: O(n); M: O(n)
    vector<T> values() const {
        vector<T> c(base + n);
        for (int k = 1; k < base + n; ++k) { c[k] = c[k / 2] + val(t[k]); }
        return vector<T>(c.begin() + base, c.begin() + base + n);}

    void set(int p, T x) { add(p, p + 1, x - get(p)); }
    // R: the element at p becomes op(itself, x)
    void combine(int p, T x) { set(p, val(M::op(leaf(p, get(p)), leaf(p, x)))); }
    void add(int l, int r, T x) {
        assert(0 <= l && l <= r && r <= n);
        if (l >= r) { return; } // guard
        int a = l + base, b = r - 1 + base;
        val(t[a]) += x;
        if (a != b) { val(t[b]) += x; }
        while (a / 2 != b / 2) {
            if (!(a & 1)) { val(t[a + 1]) += x; }
            if (b & 1) { val(t[b - 1]) += x; }
            a /= 2; b /= 2; pull(a); pull(b);}
        while (a /= 2) { pull(a); }}

    // R: with MinIndex or MaxIndex also the leftmost index of the extreme
    S prod(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        if (l >= r) { return M::e(); } // guard
        int a = l + base, b = r - 1 + base;
        S x = t[a], y = t[b];
        while (a / 2 != b / 2) {
            if (!(a & 1)) { x = M::op(x, t[a + 1]); }
            if (b & 1) { y = M::op(t[b - 1], y); }
            a /= 2; b /= 2; val(x) += val(t[a]); val(y) += val(t[b]);}
        return plus(M::op(x, y), above(a));}

    // D: pred(M::e()), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n && pred(M::e()));
        l = std::clamp(l, 0, n); // guard
        if (l == n) { return n; }
        int k = l + base;
        T up = above(k);
        while (!(k & 1)) { up -= val(t[k /= 2]); }
        while (!pads(k) && pred(plus(t[k], up))) {
            while (k > 1 && (k & 1)) { up -= val(t[k /= 2]); }
            if (k == 1) { return n; }
            ++k;}
        while (k < base) {
            up += val(t[k]); k *= 2;
            if (!pads(k) && pred(plus(t[k], up))) { ++k; }}
        return k - base;}
    // D: as maxRight
    template<typename G>
    int minLeft(int r, G pred) const {
        assert(0 <= r && r <= n && pred(M::e()));
        r = std::clamp(r, 0, n); // guard
        if (r == 0) { return 0; }
        int k = r - 1 + base;
        T up = above(k);
        while (k > 1 && (k & 1)) { up -= val(t[k /= 2]); }
        while (pred(plus(t[k], up))) {
            while (!(k & 1)) { up -= val(t[k /= 2]); }
            if (k == 1) { return 0; }
            --k;}
        while (k < base) {
            up += val(t[k]); k = 2 * k + 1;
            if (pred(plus(t[k], up))) { --k; }}
        return k + 1 - base;}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const StarrySkyTree &a) {
        int i = 0;
        for (const auto &x : a.values()) { os << (i++ ? " " : "") << x; }
        return os;}
    template<typename Out> friend void debugView(const StarrySkyTree &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    out.node(std::countr_zero(uint(a.base / w)), "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")",
                             a.prod(l, min(l + w, a.n)));}}}
        else { out(a.values()); }}

protected:
    static int checkedSize(lng n) { assert(0 <= n && n <= MAX_SIZE); return int(std::clamp<lng>(n, 0, MAX_SIZE)); } // guard
    // R: the value part of s
    static auto &val(auto &&s) { if constexpr (std::is_same_v<S, T>) { return s; } else { return s.x; }}
    static S plus(S s, T x) { val(s) += x; return s; }
    static S leaf(int i, T x) { if constexpr (std::is_same_v<S, T>) { return x; } else { return M::leaf(i, x); }}
    // E: moves the product of both children, relative to k, into t[k]
    void pull(int k) {
        S x = M::op(t[2 * k], t[2 * k + 1]);
        val(t[2 * k]) -= val(x); val(t[2 * k + 1]) -= val(x); t[k] = plus(x, val(t[k]));}
    // R: whether the leaves under k reach past n, where the padding is
    bool pads(int k) const { return (k + 1) << (std::countl_zero(uint(k)) - std::countl_zero(uint(base))) > base + n; }
    // R: the sum of t over the proper ancestors of k
    T above(int k) const { T x = T(0); while (k /= 2) { x += val(t[k]); } return x; }
};
