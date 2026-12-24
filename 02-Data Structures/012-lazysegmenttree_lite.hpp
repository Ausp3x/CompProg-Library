#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: n <= 2^29, op associative, e its identity, mapping(f, e) == e, composition(f, g) = f after g, id the no-op
template<typename T, typename U, typename F = T (*)(T, T), typename Map = T (*)(U, T), typename Comp = U (*)(U, U)>
struct LazySegmentTreeLite {
    F op;
    T e;
    Map mapping;
    Comp composition;
    U id;
    int n, lg = 0, base;
    vector<T> d;
    vector<U> lz;

    LazySegmentTreeLite(const vector<T> &v, F op, std::type_identity_t<T> e, Map mapping, Comp composition, U id)
        : op(op), e(e), mapping(mapping), composition(composition), id(id), n(int(v.size())) {
        assert(v.size() <= 1 << 29);
        n = std::clamp(n, 0, 1 << 29); // guard
        while ((1 << lg) < n) { ++lg; }
        base = 1 << lg; d.assign(2 * base, e); lz.assign(base, id);
        std::copy_n(v.begin(), n, d.begin() + base); // guard
        for (int k = base - 1; k; --k) { pull(k); }}

    T get(int p) { assert(0 <= p && p < n); return prod(p, p + 1); }
    // T: O(1); M: O(1)
    T allProd() const { return d[1]; }
    // T: O(n); M: O(n)
    vector<T> values() const {
        LazySegmentTreeLite t = *this;
        for (int k = 1; k < base; ++k) { t.push(k); }
        return vector<T>(t.d.begin() + base, t.d.begin() + base + n);}

    void set(int p, const T &x) {
        assert(0 <= p && p < n);
        p += base; pushBounds(p, p + 1); d[p] = x;
        while ((p >>= 1) > 0) { pull(p); }}
    void apply(int p, const U &f) { apply(p, p + 1, f); }
    void apply(int l, int r, const U &f) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        l += base; r += base; pushBounds(l, r);
        for (int a = l, b = r; a < b; a >>= 1, b >>= 1) {
            if (a & 1) { put(a++, f); }
            if (b & 1) { put(--b, f); }}
        for (int i = 1; i <= lg; ++i) {
            if (((l >> i) << i) != l) { pull(l >> i); }
            if (((r >> i) << i) != r) { pull((r - 1) >> i); }}}

    T prod(int l, int r) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return e; }
        T left = e, right = e;
        l += base; r += base; pushBounds(l, r);
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { left = op(left, d[l++]); }
            if (r & 1) { right = op(d[--r], right); }}
        return op(left, right);}

    // D: pred(e), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) {
        assert(0 <= l && l <= n && pred(e));
        l = std::clamp(l, 0, n); // guard
        if (l == n) { return n; }
        l += base; pushBounds(l, l + 1);
        T acc = e;
        do {
            while (!(l & 1)) { l >>= 1; }
            if (!pred(op(acc, d[l]))) {
                while (l < base) {
                    push(l); l *= 2;
                    if (T next = op(acc, d[l]); pred(next)) { acc = next; ++l; }}
                return l - base;}
            acc = op(acc, d[l++]);} while ((l & -l) != l);
        return n;}

    template<typename Out> friend void debugView(const LazySegmentTreeLite &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    int k = (a.base + l) / w, dep = std::countr_zero(uint(a.base / w));
                    out.node(dep, "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")", a.d[k]);
                    if (k >= a.base) { continue; }
                    if constexpr (std::equality_comparable<U>) {
                        if (a.lz[k] == a.id) { continue; }}
                    out.node(dep + 1, "tag", a.lz[k]);}}}
        else { out(a.values()); }}

protected:
    void pull(int k) { d[k] = op(d[2 * k], d[2 * k + 1]); }
    void put(int k, const U &f) {
        d[k] = mapping(f, d[k]);
        if (k < base) { lz[k] = composition(f, lz[k]); }}
    void push(int k) { put(2 * k, lz[k]); put(2 * k + 1, lz[k]); lz[k] = id; }
    void pushBounds(int l, int r) {
        for (int i = lg; i >= 1; --i) {
            if (((l >> i) << i) != l) { push(l >> i); }
            if (((r >> i) << i) != r) { push((r - 1) >> i); }}}
};

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + (q + 1) * log(n + 1))
// D: as LazySegmentTreeLite, q = the operations since the snapshot rolled back to, queries included
template<typename T, typename U, typename F = T (*)(T, T), typename Map = T (*)(U, T), typename Comp = U (*)(U, U)>
struct RollbackLazySegmentTreeLite {
    F op;
    T e;
    Map mapping;
    Comp composition;
    U id;
    int n, lg = 0, base;
    vector<T> d;
    vector<U> lz;
    struct Record { int k; T x; U f; };
    // his = the overwritten nodes in order: node, value, pending action
    vector<Record> his;

    RollbackLazySegmentTreeLite(const vector<T> &v, F op, std::type_identity_t<T> e, Map mapping, Comp composition, U id)
        : op(op), e(e), mapping(mapping), composition(composition), id(id), n(int(v.size())) {
        assert(v.size() <= 1 << 29);
        n = std::clamp(n, 0, 1 << 29); // guard
        while ((1 << lg) < n) { ++lg; }
        base = 1 << lg; d.assign(2 * base, e); lz.assign(base, id);
        std::copy_n(v.begin(), n, d.begin() + base); // guard
        for (int k = base - 1; k; --k) { pull(k); }}

    T get(int p) { assert(0 <= p && p < n); return prod(p, p + 1); }
    // T: O(1); M: O(1)
    T allProd() const { return d[1]; }
    // T: O(n); M: O(n)
    vector<T> values() const {
        vector<U> f = lz; vector<T> res(d.begin() + base, d.begin() + base + n);
        for (int k = 2; k < base; ++k) { f[k] = composition(f[k / 2], f[k]); }
        for (int i = 0; i < n; ++i) { res[i] = mapping(f[(base + i) / 2], res[i]); }
        return res;}
    // T: O(1); M: O(1)
    int snapshot() const { return int(his.size()); }

    void set(int p, const T &x) {
        assert(0 <= p && p < n);
        p += base; pushBounds(p, p + 1); d[p] = x;
        while ((p >>= 1) > 0) { pull(p); }}
    void apply(int p, const U &f) { apply(p, p + 1, f); }
    void apply(int l, int r, const U &f) {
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
    void rollback(int t) {
        assert(0 <= t && t <= snapshot());
        for (; snapshot() > max(t, 0); his.pop_back()) { // guard
            auto &[k, x, f] = his.back();
            d[k] = x;
            if (k < base) { lz[k] = f; }}}

    T prod(int l, int r) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return e; }
        T left = e, right = e;
        l += base; r += base; pushBounds(l, r);
        for (; l < r; l >>= 1, r >>= 1) {
            if (l & 1) { left = op(left, d[l++]); }
            if (r & 1) { right = op(d[--r], right); }}
        return op(left, right);}

    template<typename Out> friend void debugView(const RollbackLazySegmentTreeLite &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    int k = (a.base + l) / w, dep = std::countr_zero(uint(a.base / w));
                    out.node(dep, "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")", a.d[k]);
                    if (k >= a.base) { continue; }
                    if constexpr (std::equality_comparable<U>) {
                        if (a.lz[k] == a.id) { continue; }}
                    out.node(dep + 1, "tag", a.lz[k]);}}}
        else { out(a.values()); }}

protected:
    void pull(int k) { d[k] = op(d[2 * k], d[2 * k + 1]); }
    void put(int k, const U &f) {
        d[k] = mapping(f, d[k]);
        if (k < base) { lz[k] = composition(f, lz[k]); }}
    void save(int k) { his.push_back({k, d[k], k < base ? lz[k] : id}); }
    void push(int k) {
        save(2 * k); save(2 * k + 1);
        put(2 * k, lz[k]); put(2 * k + 1, lz[k]); lz[k] = id;}
    void pushBounds(int l, int r) {
        save(1);
        for (int i = lg; i >= 1; --i) {
            if (((l >> i) << i) != l) { push(l >> i); }
            if (((r >> i) << i) != r) { push((r - 1) >> i); }}}
};

// S: O(n + 1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n + 1)
// D: n <= 2^29, differences of 0 and the values held at any times exact in T
template<typename T>
struct StarrySkyTreeLite {
    int n, base = 1;
    // t[k] = the minimum under k less the sum of t over the proper ancestors of k
    vector<T> t;

    StarrySkyTreeLite(const vector<T> &v) : n(int(v.size())) {
        assert(v.size() <= 1 << 29);
        n = std::clamp(n, 0, 1 << 29); // guard
        while (base < n) { base *= 2; }
        t.assign(2 * base, T(0));
        std::copy_n(v.begin(), n, t.begin() + base); // guard
        for (int k = base - 1; k; --k) { pull(k); }}

    T get(int p) const { return prod(p, p + 1); }
    // T: O(n); M: O(n)
    vector<T> values() const {
        vector<T> c = t;
        for (int k = 2; k < base + n; ++k) { c[k] += c[k / 2]; }
        return vector<T>(c.begin() + base, c.begin() + base + n);}

    void set(int p, T x) { add(p, p + 1, x - get(p)); }
    void add(int l, int r, T x) {
        assert(0 <= l && l <= r && r <= n);
        if (l >= r) { return; } // guard
        int a = l + base, b = r - 1 + base;
        t[a] += x;
        if (a != b) { t[b] += x; }
        while (a / 2 != b / 2) {
            if (!(a & 1)) { t[a + 1] += x; }
            if (b & 1) { t[b - 1] += x; }
            a /= 2; b /= 2; pull(a); pull(b);}
        while (a /= 2) { pull(a); }}

    // R: the minimum; N: the numeric maximum for l = r
    T prod(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        if (l >= r) { return std::numeric_limits<T>::max(); } // guard
        int a = l + base, b = r - 1 + base;
        T x = t[a], y = t[b];
        while (a / 2 != b / 2) {
            if (!(a & 1)) { x = min(x, t[a + 1]); }
            if (b & 1) { y = min(y, t[b - 1]); }
            a /= 2; b /= 2; x += t[a]; y += t[b];}
        return min(x, y) + above(a);}
    // D: pred(the numeric maximum), pred false on every range holding a failing one
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n);
        l = std::clamp(l, 0, n); // guard
        if (l == n) { return n; }
        int k = l + base;
        T up = above(k);
        while (!(k & 1)) { up -= t[k /= 2]; }
        while (!pads(k) && pred(t[k] + up)) {
            while (k > 1 && (k & 1)) { up -= t[k /= 2]; }
            if (k == 1) { return n; }
            ++k;}
        while (k < base) {
            up += t[k]; k *= 2;
            if (!pads(k) && pred(t[k] + up)) { ++k; }}
        return k - base;}

    template<typename Out> friend void debugView(const StarrySkyTreeLite &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int l = 0; l < a.n; ++l) {
                for (int w = l ? l & -l : a.base; w; w /= 2) {
                    out.node(std::countr_zero(uint(a.base / w)), "[" + std::to_string(l) + ", " + std::to_string(min(l + w, a.n)) + ")",
                             a.prod(l, min(l + w, a.n)));}}}
        else { out(a.values()); }}

protected:
    void pull(int k) { T x = min(t[2 * k], t[2 * k + 1]); t[2 * k] -= x; t[2 * k + 1] -= x; t[k] += x; }
    // R: whether the leaves under k reach past n, where the padding is
    bool pads(int k) const { return (k + 1) << (std::countl_zero(uint(k)) - std::countl_zero(uint(base))) > base + n; }
    T above(int k) const { T x = T(0); while (k /= 2) { x += t[k]; } return x; }
};
