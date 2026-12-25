#pragma once

#include "../01-Core/01-template.hpp"

namespace persistentsegmenttree_detail {
    struct NoAction {};

    template<typename A> struct Action { using type = NoAction; };

    template<typename A> requires requires { typename A::F; } struct Action<A> { using type = typename A::F; };
} // namespace persistentsegmenttree_detail

// S: O(a + log(n)^2); U: O(log(n)), O(k) for merge; Q: O(log(n)); M: O(a + q * log(n) + K)
// D: COMMUTATIVE actions commute, a = vector size, k = positions both merged versions hold, K = sum of k, q = updates
template<typename A, bool COMMUTATIVE = false>
struct PersistentSegmentTree {
    using S = typename A::S;
    using F = typename persistentsegmenttree_detail::Action<A>::type;
    static constexpr bool LAZY = !std::is_empty_v<F>;
    struct Node { S x; [[no_unique_address]] F f; int l, r; };
    [[no_unique_address]] A m;
    lng n;
    vector<Node> t;
    vector<int> roots;

    // --- CONSTRUCTION ---

    explicit PersistentSegmentTree(lng N = 0, A mon = {})
        : m(std::move(mon)), n(max(N, lng(0))), t{{m.e(), id(), 0, 0}}, roots{0} { // guard
        assert(N >= 0);}
    PersistentSegmentTree(lng N, const S &x, A mon = {}) : PersistentSegmentTree(N, std::move(mon)) {
        vector<pair<lng, int>> memo;
        auto build = [&](auto &&build, lng len) -> int {
            for (auto [sz, k] : memo) { if (sz == len) { return k; }}
            int k = len == 1 ? make(x, id(), 0, 0) : node(id(), build(build, len / 2), build(build, len - len / 2));
            memo.push_back({len, k});
            return k;};
        if (n) { roots[0] = build(build, n); }}
    explicit PersistentSegmentTree(const vector<S> &v, A mon = {}) : PersistentSegmentTree(lng(v.size()), std::move(mon)) {
        t.reserve(2 * v.size());
        auto build = [&](auto &&build, lng a, lng b) -> int {
            if (b - a == 1) { return make(v[a], id(), 0, 0); }
            lng mid = std::midpoint(a, b);
            int lc = build(build, a, mid);
            return node(id(), lc, build(build, mid, b));};
        if (n) { roots[0] = build(build, 0, n); }}
    void reserve(int nodes) { t.reserve(size_t(nodes) + 1); }
    void reset() { t.erase(t.begin() + 1, t.end()); roots.assign(1, 0); }

    // --- ACCESS ---

    S get(int v, lng i) const {
        assert(0 <= v && v < versionCount() && 0 <= i && i < n);
        F g = id();
        int k = roots[v];
        for (lng a = 0, b = n; k && b - a > 1;) {
            g = comp(g, t[k].f);
            lng mid = std::midpoint(a, b);
            if (i < mid) { k = t[k].l; b = mid; }
            else { k = t[k].r; a = mid; }}
        return map(g, t[k].x);}
    S allProd(int v) const { assert(0 <= v && v < versionCount()); return t[roots[v]].x; }
    // T: O(n); M: O(n)
    vector<S> toVector(int v) const {
        assert(0 <= v && v < versionCount());
        vector<S> res(n, m.e());
        auto dfs = [&](auto &&dfs, int k, const F &g, lng a, lng b) -> void {
            if (!k) { return; }
            if (b - a == 1) { res[a] = map(g, t[k].x); return; }
            F h = comp(g, t[k].f);
            lng mid = std::midpoint(a, b);
            dfs(dfs, t[k].l, h, a, mid); dfs(dfs, t[k].r, h, mid, b);};
        dfs(dfs, roots[v], id(), 0, n);
        return res;}
    int versionCount() const { return int(roots.size()); }
    int nodeCount() const { return int(t.size()) - 1; }

    // --- MUTATION ---

    int set(int v, lng i, S x) {
        assert(0 <= v && v < versionCount() && 0 <= i && i < n);
        return commit(point(roots[v], id(), 0, n, i, x));}
    int apply(int v, lng l, lng r, F f) {
        static_assert(LAZY);
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        return commit(l < r ? act(roots[v], id(), 0, n, l, r, f) : roots[v]);}
    int copyRange(int v, int w, lng l, lng r) { return copyRange(v, w, l, r, id()); }
    int copyRange(int v, int w, lng l, lng r, F f) {
        assert(0 <= v && v < versionCount() && 0 <= w && w < versionCount() && 0 <= l && l <= r && r <= n);
        return commit(l < r ? copy(roots[v], id(), roots[w], f, 0, n, l, r) : roots[v]);}
    pair<int, int> split(int v, lng i) {
        assert(0 <= v && v < versionCount() && 0 <= i && i <= n);
        int lo = copy(roots[v], id(), 0, id(), 0, n, i, n), hi = copy(roots[v], id(), 0, id(), 0, n, 0, i);
        return {commit(lo), commit(hi)};}
    int merge(int v, int w) {
        assert(0 <= v && v < versionCount() && 0 <= w && w < versionCount());
        return commit(meld(roots[v], id(), roots[w], id(), n));}

    // --- QUERIES ---

    S prod(int v, lng l, lng r) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        return fold(roots[v], 0, n, l, r);}
    template<typename G>
    lng maxRight(int v, lng l, G pred) const {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= n && pred(m.e()));
        S acc = m.e();
        lng res = n;
        descendRight(roots[v], id(), 0, n, l, pred, acc, res);
        return res;}
    template<typename G>
    lng minLeft(int v, lng r, G pred) const {
        assert(0 <= v && v < versionCount() && 0 <= r && r <= n && pred(m.e()));
        S acc = m.e();
        lng res = 0;
        descendLeft(roots[v], id(), 0, n, r, pred, acc, res);
        return res;}

    // --- OPERATORS ---

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PersistentSegmentTree &a) {
        vector<S> v = a.toVector(a.versionCount() - 1);
        for (lng i = 0; i < a.n; ++i) { os << (i ? " " : "") << v[i]; }
        return os;}
    template<typename Out> friend void debugView(const PersistentSegmentTree &a, Out &out) {
        for (int v = 0; v < a.versionCount(); ++v) { out.node(0, std::to_string(v), a.toVector(v)); }}

protected:
    S map(const F &f, const S &x) const { if constexpr (LAZY) { return m.mapping(f, x); } return x; }
    F comp(const F &f, const F &g) const { if constexpr (LAZY) { return m.composition(f, g); } return f; }
    F id() const { if constexpr (LAZY) { return m.id(); } return {}; }
    int make(const S &x, const F &f, int l, int r) { t.push_back({x, f, l, r}); return int(t.size()) - 1; }
    int node(const F &f, int l, int r) { return l || r ? make(map(f, m.op(t[l].x, t[r].x)), f, l, r) : 0; }
    // R: a copy of node k under f, k itself when k = 0 or f == id() for an F with ==
    int tagged(int k, const F &f) {
        if constexpr (LAZY) {
            if constexpr (std::equality_comparable<F>) { if (f == m.id()) { return k; }}
            if (k) { return make(m.mapping(f, t[k].x), m.composition(f, t[k].f), t[k].l, t[k].r); }}
        return k;}
    int commit(int root) { roots.push_back(root); return int(roots.size()) - 1; }
    int point(int k, const F &g, lng a, lng b, lng i, const S &x) {
        if (b - a <= 1) { return make(x, id(), 0, 0); }
        F h = comp(g, t[k].f);
        lng mid = std::midpoint(a, b);
        int lc = t[k].l, rc = t[k].r;
        if (i < mid) { lc = point(lc, h, a, mid, i, x); rc = tagged(rc, h); }
        else { lc = tagged(lc, h); rc = point(rc, h, mid, b, i, x); }
        return node(id(), lc, rc);}
    int act(int k, const F &g, lng a, lng b, lng l, lng r, const F &f) {
        if (r <= a || b <= l) { return COMMUTATIVE ? k : tagged(k, g); }
        if (l <= a && b <= r) { return tagged(k, comp(f, g)); }
        F h = COMMUTATIVE ? g : comp(g, t[k].f);
        lng mid = std::midpoint(a, b);
        int lc = act(t[k].l, h, a, mid, l, r, f), rc = act(t[k].r, h, mid, b, l, r, f);
        return node(COMMUTATIVE ? t[k].f : id(), lc, rc);}
    int copy(int k, const F &g, int j, const F &h, lng a, lng b, lng l, lng r) {
        if (r <= a || b <= l) { return tagged(k, g); }
        if (l <= a && b <= r) { return tagged(j, h); }
        F g2 = comp(g, t[k].f), h2 = comp(h, t[j].f);
        lng mid = std::midpoint(a, b);
        int lc = copy(t[k].l, g2, t[j].l, h2, a, mid, l, r), rc = copy(t[k].r, g2, t[j].r, h2, mid, b, l, r);
        return node(id(), lc, rc);}
    int meld(int k, const F &g, int j, const F &h, lng len) {
        if (!k || !j) { return k ? tagged(k, g) : tagged(j, h); }
        if (len <= 1) { return make(m.op(map(g, t[k].x), map(h, t[j].x)), id(), 0, 0); }
        F g2 = comp(g, t[k].f), h2 = comp(h, t[j].f);
        int lc = meld(t[k].l, g2, t[j].l, h2, len / 2), rc = meld(t[k].r, g2, t[j].r, h2, len - len / 2);
        return node(id(), lc, rc);}
    S fold(int k, lng a, lng b, lng l, lng r) const {
        if (!k || r <= a || b <= l) { return m.e(); }
        if (l <= a && b <= r) { return t[k].x; }
        lng mid = std::midpoint(a, b);
        return map(t[k].f, m.op(fold(t[k].l, a, mid, l, r), fold(t[k].r, mid, b, l, r)));}
    template<typename G>
    bool descendRight(int k, const F &g, lng a, lng b, lng l, G &pred, S &acc, lng &res) const {
        if (!k || b <= l) { return false; }
        if (l <= a) {
            S next = m.op(acc, map(g, t[k].x));
            if (pred(next)) { acc = std::move(next); return false; }
            if (b - a == 1) { res = a; return true; }}
        F h = comp(g, t[k].f);
        lng mid = std::midpoint(a, b);
        return descendRight(t[k].l, h, a, mid, l, pred, acc, res) || descendRight(t[k].r, h, mid, b, l, pred, acc, res);}
    template<typename G>
    bool descendLeft(int k, const F &g, lng a, lng b, lng r, G &pred, S &acc, lng &res) const {
        if (!k || r <= a) { return false; }
        if (b <= r) {
            S next = m.op(map(g, t[k].x), acc);
            if (pred(next)) { acc = std::move(next); return false; }
            if (b - a == 1) { res = b; return true; }}
        F h = comp(g, t[k].f);
        lng mid = std::midpoint(a, b);
        return descendLeft(t[k].r, h, mid, b, r, pred, acc, res) || descendLeft(t[k].l, h, a, mid, r, pred, acc, res);}
};

// S: O(1); U: O(log(n)); Q: O(log(n)); M: O(q * log(n))
// D: actions commute for COMMUTATIVE, q = the applications
template<typename A, bool COMMUTATIVE = false>
struct PersistentDualSegmentTree {
    using F = typename A::F;
    struct Node { F f; int l, r; };
    [[no_unique_address]] A m;
    lng n;
    vector<Node> t;
    vector<int> roots;

    explicit PersistentDualSegmentTree(lng N = 0, A mon = {})
        : m(std::move(mon)), n(max(N, lng(0))), t{{m.id(), 0, 0}}, roots{0} { // guard
        assert(N >= 0);}
    void reserve(int nodes) { t.reserve(size_t(nodes) + 1); }
    void reset() { t.erase(t.begin() + 1, t.end()); roots.assign(1, 0); }

    // R: the composition of the actions applied at i, the newest outermost
    F get(int v, lng i) const {
        assert(0 <= v && v < versionCount() && 0 <= i && i < n);
        F res = m.id();
        int k = roots[v];
        for (lng a = 0, b = n; k;) {
            res = m.composition(res, t[k].f);
            lng mid = std::midpoint(a, b);
            if (i < mid) { k = t[k].l; b = mid; }
            else { k = t[k].r; a = mid; }}
        return res;}
    // T: O(n); M: O(n)
    vector<F> toVector(int v) const {
        assert(0 <= v && v < versionCount());
        vector<F> res(n, m.id());
        auto dfs = [&](auto &&dfs, int k, const F &g, lng a, lng b) -> void {
            F h = m.composition(g, t[k].f);
            if (!k || b - a == 1) { fill(res.begin() + a, res.begin() + b, h); return; }
            lng mid = std::midpoint(a, b);
            dfs(dfs, t[k].l, h, a, mid); dfs(dfs, t[k].r, h, mid, b);};
        if (n) { dfs(dfs, roots[v], m.id(), 0, n); }
        return res;}
    int versionCount() const { return int(roots.size()); }
    int nodeCount() const { return int(t.size()) - 1; }

    int apply(int v, lng l, lng r, F f) {
        assert(0 <= v && v < versionCount() && 0 <= l && l <= r && r <= n);
        roots.push_back(l < r ? act(roots[v], m.id(), 0, n, l, r, f) : roots[v]);
        return versionCount() - 1;}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PersistentDualSegmentTree &a) {
        vector<F> v = a.toVector(a.versionCount() - 1);
        for (lng i = 0; i < a.n; ++i) { os << (i ? " " : "") << v[i]; }
        return os;}
    template<typename Out> friend void debugView(const PersistentDualSegmentTree &a, Out &out) {
        for (int v = 0; v < a.versionCount(); ++v) { out.node(0, std::to_string(v), a.toVector(v)); }}

protected:
    int make(const F &f, int l, int r) { t.push_back({f, l, r}); return int(t.size()) - 1; }
    int tagged(int k, const F &f) {
        if constexpr (std::equality_comparable<F>) { if (f == m.id()) { return k; }}
        return make(m.composition(f, t[k].f), t[k].l, t[k].r);}
    int act(int k, const F &g, lng a, lng b, lng l, lng r, const F &f) {
        if (r <= a || b <= l) { return COMMUTATIVE ? k : tagged(k, g); }
        if (l <= a && b <= r) { return tagged(k, m.composition(f, g)); }
        F h = COMMUTATIVE ? g : m.composition(g, t[k].f);
        lng mid = std::midpoint(a, b);
        int lc = act(t[k].l, h, a, mid, l, r, f), rc = act(t[k].r, h, mid, b, l, r, f);
        return make(COMMUTATIVE ? t[k].f : m.id(), lc, rc);}
};

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n * log(n))
// D: n * (ceil(log2(n)) + 1) < 2^31, < a strict weak order on T, W an additive group with zero W()
template<typename T, typename W = lng>
struct PersistentValueTree {
    struct Node { int c, l, r; };
    int n;
    // vals = the values in (value, index) order, vals[p] the value of leaf p
    vector<T> vals;
    vector<Node> t;
    vector<W> s;
    // roots[i] = the version holding the leaves of a[0, i)
    vector<int> roots;

    explicit PersistentValueTree(const vector<T> &a = {}, const vector<W> &w = {}) : n(int(a.size())), t{{0, 0, 0}}, s{W()}, roots{0} {
        assert(a.size() <= size_t(INT_MAX) && (w.empty() || w.size() == a.size()));
        vector<int> ord(n), pos(n);
        iota(ord.begin(), ord.end(), 0);
        std::stable_sort(ord.begin(), ord.end(), [&](int i, int j) { return a[i] < a[j]; });
        vals.reserve(n);
        for (int p = 0; p < n; ++p) { vals.push_back(a[ord[p]]); pos[ord[p]] = p; }
        for (int i = 0; i < n; ++i) { roots.push_back(insert(roots[i], 0, n, pos[i], w.empty() ? nullptr : &w[i])); }}

    int countLess(int l, int r, const T &x) const { assert(0 <= l && l <= r && r <= n); return below(l, r, lowerRank(x)); }
    int countEqual(int l, int r, const T &x) const {
        assert(0 <= l && l <= r && r <= n);
        return below(l, r, upperRank(x)) - below(l, r, lowerRank(x));}
    int countRange(int l, int r, const T &lo, const T &hi) const {
        assert(0 <= l && l <= r && r <= n);
        return lo < hi ? below(l, r, lowerRank(hi)) - below(l, r, lowerRank(lo)) : 0;}
    T rangeKth(int l, int r, int k) const { assert(0 <= l && l <= r && r <= n && 0 <= k && k < r - l); return vals[leaf(l, r, k)]; }
    T kthMax(int l, int r, int k) const {
        assert(0 <= l && l <= r && r <= n && 0 <= k && k < r - l);
        return vals[leaf(l, r, r - l - 1 - k)];}
    W sumLess(int l, int r, const T &x) const { return kthSum(l, r, countLess(l, r, x)); }
    // R: the weight sum of the k smallest of a[l, r) in (value, index) order
    W kthSum(int l, int r, int k) const {
        assert(0 <= l && l <= r && r <= n && 0 <= k && k <= r - l && s.size() == t.size());
        if (k == r - l) { return s[roots[r]] - s[roots[l]]; }
        W res = W();
        leaf(l, r, k, &res);
        return res;}
    // N: false when no value of a[l, r) is >= x, res unchanged
    bool minGeq(int l, int r, const T &x, T &res) const {
        assert(0 <= l && l <= r && r <= n);
        int c = below(l, r, lowerRank(x));
        if (c == r - l) { return false; }
        res = vals[leaf(l, r, c)];
        return true;}
    // N: false when no value of a[l, r) is <= x, res unchanged
    bool maxLeq(int l, int r, const T &x, T &res) const {
        assert(0 <= l && l <= r && r <= n);
        int c = below(l, r, upperRank(x));
        if (!c) { return false; }
        res = vals[leaf(l, r, c - 1)];
        return true;}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const PersistentValueTree &a) {
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << a.rangeKth(i, i + 1, 0); }
        return os;}
    template<typename Out> friend void debugView(const PersistentValueTree &a, Out &out) {
        vector<T> res;
        vector<W> w;
        for (int i = 0; i < a.n; ++i) { res.push_back(a.rangeKth(i, i + 1, 0)); }
        if (a.s.size() == 1) { out(res); return; }
        for (int i = 0; i < a.n; ++i) { w.push_back(a.kthSum(i, i + 1, 1)); }
        out("a", res); out("w", w);}

protected:
    int insert(int k, int a, int b, int p, const W *w) {
        int l = t[k].l, r = t[k].r, mid = std::midpoint(a, b);
        if (b - a > 1 && p < mid) { l = insert(l, a, mid, p, w); }
        else if (b - a > 1) { r = insert(r, mid, b, p, w); }
        t.push_back({t[k].c + 1, l, r});
        if (w) { s.push_back(s[k] + *w); }
        return int(t.size()) - 1;}
    int lowerRank(const T &x) const { return int(lower_bound(vals.begin(), vals.end(), x) - vals.begin()); }
    int upperRank(const T &x) const { return int(upper_bound(vals.begin(), vals.end(), x) - vals.begin()); }
    // R: the count of elements of a[l, r) whose leaf is below p
    int below(int l, int r, int p) const {
        int res = 0;
        for (int kl = roots[l], kr = roots[r], a = 0, b = n; kr && a < p;) {
            if (b <= p) { return res + t[kr].c - t[kl].c; }
            int mid = std::midpoint(a, b);
            if (p <= mid) { kl = t[kl].l; kr = t[kr].l; b = mid; }
            else { res += t[t[kr].l].c - t[t[kl].l].c; kl = t[kl].r; kr = t[kr].r; a = mid; }}
        return res;}
    // R: the leaf of the k-th element of a[l, r); E: adds the weights before it to *sum
    int leaf(int l, int r, int k, W *sum = nullptr) const {
        int kl = roots[l], kr = roots[r], a = 0, b = n;
        while (b - a > 1) {
            int mid = std::midpoint(a, b), c = t[t[kr].l].c - t[t[kl].l].c;
            if (k < c) { kl = t[kl].l; kr = t[kr].l; b = mid; continue; }
            if (sum) { *sum += s[t[kr].l] - s[t[kl].l]; }
            k -= c; kl = t[kl].r; kr = t[kr].r; a = mid;}
        return a;}
};

// S: O(n * log(n)); U: NA; Q: O(log(n)); M: O(n * log(n))
// D: n * (ceil(log2(n)) + 1) < 2^31, < a strict weak order on T whose equivalence is equality
template<typename T>
struct PersistentDistinctCount {
    PersistentValueTree<int, int> tree;

    explicit PersistentDistinctCount(const vector<T> &a = {}) : tree(previous(a)) {}

    int countDistinct(int l, int r) const { assert(0 <= l && l <= r && r <= tree.n); return tree.countRange(l, r, -1, l); }

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const PersistentDistinctCount &a) { return os << a.tree; }
    template<typename Out> friend void debugView(const PersistentDistinctCount &a, Out &out) { debugView(a.tree, out); }

protected:
    static vector<int> previous(const vector<T> &a) {
        assert(a.size() <= size_t(INT_MAX));
        vector<int> ord(a.size()), res(a.size(), -1);
        iota(ord.begin(), ord.end(), 0);
        std::stable_sort(ord.begin(), ord.end(), [&](int i, int j) { return a[i] < a[j]; });
        for (int p = 1; p < int(ord.size()); ++p) {
            if (!(a[ord[p - 1]] < a[ord[p]])) { res[ord[p]] = ord[p - 1]; }}
        return res;}
};
