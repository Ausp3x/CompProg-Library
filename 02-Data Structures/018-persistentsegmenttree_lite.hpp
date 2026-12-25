#pragma once

#include "../01-Core/01-template.hpp"

// S: O(a + 1); U: O(log(n)), O(k) for merge; Q: O(log(n)); M: O(a + q * log(n) + K)
// D: op associative, identity e, a = vector size, k = positions both merged versions hold, K = sum of k, q = updates
template<typename T, typename F = T (*)(T, T)>
struct PersistentSegmentTreeLite {
    struct Node { T x; int l, r; };
    F op;
    T e;
    lng n;
    vector<Node> t;
    vector<int> roots;

    PersistentSegmentTreeLite(lng N, F op, T e) : op(op), e(e), n(max(N, lng(0))), t{{e, 0, 0}}, roots{0} { assert(N >= 0); } // guard
    PersistentSegmentTreeLite(const vector<T> &v, F op, std::type_identity_t<T> e) : PersistentSegmentTreeLite(lng(v.size()), op, e) {
        auto build = [&](auto &&build, lng a, lng b) -> int {
            lng mid = std::midpoint(a, b);
            return b - a == 1 ? make(v[a], 0, 0) : node(build(build, a, mid), build(build, mid, b));};
        if (n) { roots[0] = build(build, 0, n); }}
    void reserve(int nodes) { t.reserve(size_t(nodes) + 1); }
    void reset() { t.erase(t.begin() + 1, t.end()); roots.assign(1, 0); }

    T get(int v, lng i) const { assert(0 <= i && i < n); return prod(v, i, min(i, n - 1) + 1); }
    T allProd(int v) const { assert(0 <= v && v < versionCount()); return t[roots[v]].x; }
    int versionCount() const { return int(roots.size()); }
    int nodeCount() const { return int(t.size()) - 1; }

    int set(int v, lng i, const T &x) {
        assert(0 <= v && v < versionCount() && 0 <= i && i < n);
        return commit(point(roots[v], 0, n, i, x));}
    int copyRange(int v, int w, lng l, lng r) {
        assert(0 <= v && v < versionCount() && 0 <= w && w < versionCount() && 0 <= l && l <= r && r <= n);
        return commit(l < r ? copy(roots[v], roots[w], 0, n, l, r) : roots[v]);}
    pair<int, int> split(int v, lng i) {
        assert(0 <= v && v < versionCount() && 0 <= i && i <= n);
        int lo = copy(roots[v], 0, 0, n, i, n), hi = copy(roots[v], 0, 0, n, 0, i);
        return {commit(lo), commit(hi)};}
    int merge(int v, int w) {
        assert(0 <= v && v < versionCount() && 0 <= w && w < versionCount());
        return commit(meld(roots[v], roots[w], n));}

    T prod(int v, lng l, lng r) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        return fold(roots[v], 0, n, l, r);}
    template<typename G> lng maxRight(int v, lng l, G pred) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= n && pred(e));
        T acc = e;
        lng res = descend(roots[v], 0, n, l, n, pred, acc, false);
        return res < 0 ? n : res;}
    template<typename G> lng minLeft(int v, lng r, G pred) const {
        assert(0 <= v && v < versionCount() && 0 <= r && r <= n && pred(e));
        T acc = e;
        return max(descend(roots[v], 0, n, 0, r, pred, acc, true), lng(0));}

    template<typename Out> friend void debugView(const PersistentSegmentTreeLite &a, Out &out) {
        for (int v = 0; v < a.versionCount(); ++v) {
            vector<T> row;
            for (lng i = 0; i < a.n; ++i) { row.push_back(a.get(v, i)); }
            out.node(0, std::to_string(v), row);}}

protected:
    int make(const T &x, int l, int r) { t.push_back({x, l, r}); return int(t.size()) - 1; }
    int node(int l, int r) { return l || r ? make(op(t[l].x, t[r].x), l, r) : 0; }
    int commit(int root) { roots.push_back(root); return int(roots.size()) - 1; }
    int point(int k, lng a, lng b, lng i, const T &x) {
        if (b - a <= 1) { return make(x, 0, 0); }
        lng mid = std::midpoint(a, b);
        return i < mid ? node(point(t[k].l, a, mid, i, x), t[k].r) : node(t[k].l, point(t[k].r, mid, b, i, x));}
    int copy(int k, int j, lng a, lng b, lng l, lng r) {
        if (r <= a || b <= l) { return k; }
        if (l <= a && b <= r) { return j; }
        lng mid = std::midpoint(a, b);
        return node(copy(t[k].l, t[j].l, a, mid, l, r), copy(t[k].r, t[j].r, mid, b, l, r));}
    int meld(int k, int j, lng len) {
        if (!k || !j) { return k | j; }
        if (len <= 1) { return make(op(t[k].x, t[j].x), 0, 0); }
        return node(meld(t[k].l, t[j].l, len / 2), meld(t[k].r, t[j].r, len - len / 2));}
    T fold(int k, lng a, lng b, lng l, lng r) const {
        if (!k || r <= a || b <= l) { return e; }
        if (l <= a && b <= r) { return t[k].x; }
        lng mid = std::midpoint(a, b);
        return op(fold(t[k].l, a, mid, l, r), fold(t[k].r, mid, b, l, r));}
    // R: maxRight's answer on [l, r) after acc, minLeft's when back; N: -1 when pred holds on the whole range
    template<typename G> lng descend(int k, lng a, lng b, lng l, lng r, G &pred, T &acc, bool back) const {
        if (!k || b <= l || r <= a) { return -1; }
        if (l <= a && b <= r) {
            T next = back ? op(t[k].x, acc) : op(acc, t[k].x);
            if (pred(next)) { acc = std::move(next); return -1; }
            if (b - a == 1) { return back ? b : a; }}
        lng mid = std::midpoint(a, b), res = -1;
        for (bool right : {back, !back}) {
            if (res < 0) { res = right ? descend(t[k].r, mid, b, l, r, pred, acc, back) : descend(t[k].l, a, mid, l, r, pred, acc, back); }}
        return res;}
};

// S: O(a + 1); U: O(log(n)); Q: O(log(n)); M: O(a + q * log(n))
// D: mapping(f, e) == e, composition(f, g) = f after g, a = vector size, q = updates
template<typename T, typename U, typename F = T (*)(T, T), typename Map = T (*)(U, T), typename Comp = U (*)(U, U)>
struct PersistentLazySegmentTreeLite {
    struct Node { T x; U f; int l, r; };
    F op;
    T e;
    Map mapping;
    Comp composition;
    U id;
    lng n;
    vector<Node> t;
    vector<int> roots;

    PersistentLazySegmentTreeLite(lng N, F op, T e, Map mapping, Comp composition, U id)
        : op(op), e(e), mapping(mapping), composition(composition), id(id), n(max(N, lng(0))), t{{e, id, 0, 0}}, roots{0} { // guard
        assert(N >= 0);}
    PersistentLazySegmentTreeLite(const vector<T> &v, F op, std::type_identity_t<T> e, Map mapping, Comp composition, U id)
        : PersistentLazySegmentTreeLite(lng(v.size()), op, e, mapping, composition, id) {
        auto build = [&](auto &&build, lng a, lng b) -> int {
            lng mid = std::midpoint(a, b);
            return b - a == 1 ? make(v[a], id, 0, 0) : node(build(build, a, mid), build(build, mid, b));};
        if (n) { roots[0] = build(build, 0, n); }}
    void reserve(int nodes) { t.reserve(size_t(nodes) + 1); }
    void reset() { t.erase(t.begin() + 1, t.end()); roots.assign(1, 0); }

    T get(int v, lng i) const { assert(0 <= i && i < n); return prod(v, i, min(i, n - 1) + 1); }
    T allProd(int v) const { assert(0 <= v && v < versionCount()); return t[roots[v]].x; }
    int versionCount() const { return int(roots.size()); }
    int nodeCount() const { return int(t.size()) - 1; }

    int set(int v, lng i, T x) {
        assert(0 <= v && v < versionCount() && 0 <= i && i < n);
        return commit(walk(roots[v], id, 0, n, i, min(i, n - 1) + 1, [&](int, const U &) { return make(x, id, 0, 0); }));}
    int apply(int v, lng l, lng r, U f) {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        return commit(l < r ? walk(roots[v], id, 0, n, l, r, [&](int k, const U &g) { return tagged(k, composition(f, g)); }) : roots[v]);}
    int copyRange(int v, int w, lng l, lng r) {
        assert(0 <= v && v < versionCount() && 0 <= w && w < versionCount() && 0 <= l && l <= r && r <= n);
        return commit(l < r ? copy(roots[v], id, roots[w], id, 0, n, l, r) : roots[v]);}

    T prod(int v, lng l, lng r) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        return fold(roots[v], 0, n, l, r);}
    template<typename G> lng maxRight(int v, lng l, G pred) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= n && pred(e));
        T acc = e;
        lng res = descendRight(roots[v], id, 0, n, l, pred, acc);
        return res < 0 ? n : res;}

    template<typename Out> friend void debugView(const PersistentLazySegmentTreeLite &a, Out &out) {
        for (int v = 0; v < a.versionCount(); ++v) {
            vector<T> row;
            for (lng i = 0; i < a.n; ++i) { row.push_back(a.get(v, i)); }
            out.node(0, std::to_string(v), row);}}

protected:
    int make(const T &x, const U &f, int l, int r) { t.push_back({x, f, l, r}); return int(t.size()) - 1; }
    int node(int l, int r) { return l || r ? make(op(t[l].x, t[r].x), id, l, r) : 0; }
    // R: node k with f applied after its own tags, k itself when k = 0 or f == id for a U with ==
    int tagged(int k, const U &f) {
        if constexpr (std::equality_comparable<U>) { if (f == id) { return k; }}
        return k ? make(mapping(f, t[k].x), composition(f, t[k].f), t[k].l, t[k].r) : 0;}
    int commit(int root) { roots.push_back(root); return int(roots.size()) - 1; }
    // R: node k under the tags g of its ancestors, with cover(k, g) for each maximal node inside [l, r)
    template<typename C> int walk(int k, const U &g, lng a, lng b, lng l, lng r, const C &cover) {
        if (r <= a || b <= l) { return tagged(k, g); }
        if (l <= a && b <= r) { return cover(k, g); }
        U h = composition(g, t[k].f);
        lng mid = std::midpoint(a, b);
        return node(walk(t[k].l, h, a, mid, l, r, cover), walk(t[k].r, h, mid, b, l, r, cover));}
    int copy(int k, const U &g, int j, const U &h, lng a, lng b, lng l, lng r) {
        if (r <= a || b <= l) { return tagged(k, g); }
        if (l <= a && b <= r) { return tagged(j, h); }
        U g2 = composition(g, t[k].f), h2 = composition(h, t[j].f);
        lng mid = std::midpoint(a, b);
        return node(copy(t[k].l, g2, t[j].l, h2, a, mid, l, r), copy(t[k].r, g2, t[j].r, h2, mid, b, l, r));}
    T fold(int k, lng a, lng b, lng l, lng r) const {
        if (!k || r <= a || b <= l) { return e; }
        if (l <= a && b <= r) { return t[k].x; }
        lng mid = std::midpoint(a, b);
        return mapping(t[k].f, op(fold(t[k].l, a, mid, l, r), fold(t[k].r, mid, b, l, r)));}
    // R: maxRight's answer on [l, n) after acc under the tags g; N: -1 when pred holds on the whole range
    template<typename G> lng descendRight(int k, const U &g, lng a, lng b, lng l, G &pred, T &acc) const {
        if (!k || b <= l) { return -1; }
        if (l <= a) {
            T next = op(acc, mapping(g, t[k].x));
            if (pred(next)) { acc = std::move(next); return -1; }
            if (b - a == 1) { return a; }}
        U h = composition(g, t[k].f);
        lng mid = std::midpoint(a, b), res = descendRight(t[k].l, h, a, mid, l, pred, acc);
        return res < 0 ? descendRight(t[k].r, h, mid, b, l, pred, acc) : res;}
};
