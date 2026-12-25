#pragma once

#include "../01-Core/01-template.hpp"

// D: g an undirected forest, root in [-1, n); E: root roots its component, the minimum vertex every other one
struct ForestLite {
    int n;
    // parent = -1 at a root; component = its root; t_in = its preorder time; t_out = the last t_in of its subtree
    vector<int> parent, component, dep, t_in, t_out, order;
    // weight = the sum of w from its root
    vector<lll> weight;

    template<typename E>
    ForestLite(const vector<vector<E>> &g, int root) : n(int(g.size())), parent(n, -1), component(n, -1), dep(n), t_in(n),
        t_out(n), weight(n) {
        assert(-1 <= root && root < n);
        vector<int> stack;
        for (int i = -1; i < n; ++i) {
            int s = i == -1 ? root : i;
            if (s == -1 || component[s] != -1) { continue; }
            component[s] = s; stack.push_back(s);
            while (!stack.empty()) {
                int u = stack.back(); stack.pop_back();
                t_in[u] = t_out[u] = int(order.size()); order.push_back(u);
                for (int j = int(g[u].size()) - 1; j >= 0; --j) {
                    int v; lng w = 1;
                    if constexpr (std::is_same_v<E, int>) { v = g[u][j]; } else { std::tie(v, w) = g[u][j]; }
                    assert(0 <= v && v < n);
                    if (component[v] != -1) { continue; }
                    parent[v] = u; component[v] = s; dep[v] = dep[u] + 1; weight[v] = weight[u] + w; stack.push_back(v);}}}
        for (int i = n - 1; i >= 0; --i) {
            if (int u = order[i], p = parent[u]; p != -1) { t_out[p] = max(t_out[p], t_out[u]); }}}

    // T: O(1); M: O(1)
    bool isAncestor(int u, int v) const { check(u); check(v); return covers(u, v); }

    template<typename Out> friend void debugView(const ForestLite &f, Out &out) {
        out("parent", f.parent); out("component", f.component); out("dep", f.dep); out("t_in", f.t_in); out("t_out", f.t_out);
        out("weight", f.weight);}

protected:
    void check(int u) const { assert(0 <= u && u < n); (void)u; }
    bool covers(int u, int v) const { return t_in[u] <= t_in[v] && t_out[v] <= t_out[u]; }
};
// D: the struct D derives from PathsLite<D> and has lca(u, v), -1 across components
template<typename D>
struct PathsLite : ForestLite {
    using ForestLite::ForestLite;

    int distance(int u, int v) const {
        int a = static_cast<const D &>(*this).lca(u, v);
        return a == -1 ? -1 : (dep[u] - dep[a]) + (dep[v] - dep[a]);}
    // N: false across components, out unchanged
    bool distanceWeighted(int u, int v, lll &out) const {
        int a = static_cast<const D &>(*this).lca(u, v);
        if (a != -1) { out = weight[u] + weight[v] - 2 * weight[a]; }
        return a != -1;}
    // R: the LCA under root r; N: -1 unless u, v, r are connected
    int rerootedLCA(int u, int v, int r) const {
        const D &t = static_cast<const D &>(*this);
        int a = t.lca(u, v), b = t.lca(u, r), c = t.lca(v, r);
        return a == -1 || b == -1 ? -1 : a ^ b ^ c;}
};

// S: O(n * log(n)); Q: O(log(n)); M: O(n * log(n))
// D: g and root as ForestLite; N: -1
struct LCALite : PathsLite<LCALite> {
    int l;
    // up[u][j] = the 2^j-th ancestor of u, its root past that
    vector<vector<int>> up;

    template<typename E>
    explicit LCALite(const vector<vector<E>> &g, int root = -1) : PathsLite(g, root), l(int(std::bit_width(uint(n))) - 1), up(n) {
        for (int u : order) {
            up[u].assign(l + 1, parent[u] == -1 ? u : parent[u]);
            for (int j = 1; j <= l; ++j) { up[u][j] = up[up[u][j - 1]][j - 1]; }}}

    // D: k >= 0; N: -1 above the root
    int kthAncestor(int u, lng k) const {
        check(u);
        if (k < 0 || k > dep[u]) { return -1; }
        for (int j = 0; k; ++j, k >>= 1) { if (k & 1) { u = up[u][j]; }}
        return u;}
    int lca(int u, int v) const {
        check(u); check(v);
        if (covers(u, v)) { return u; }
        for (int j = l; j >= 0; --j) { if (!covers(up[u][j], v)) { u = up[u][j]; }}
        return parent[u];}
    // D: k >= 0; R: the vertex k edges from u on the path to v; N: -1 past v or across components
    int jump(int u, int v, lng k) const {
        int a = lca(u, v);
        if (a == -1) { return -1; }
        int left = dep[u] - dep[a], length = left + dep[v] - dep[a];
        return k <= left ? kthAncestor(u, k) : kthAncestor(v, length - k);}
};

// S: O(n * log(n)); Q: O(log(n)); M: O(n * log(n))
// D: g and root as ForestLite, values[u] labels vertex u or the edge to its parent, op associative with identity e
template<typename T, typename F = T (*)(T, T)>
struct LCAFoldLite : LCALite {
    F op;
    T e;
    // rise[u][j] = the fold of 2^j labels from u upward; fall[u][j] = the same labels downward
    vector<vector<T>> rise, fall;

    template<typename E>
    LCAFoldLite(const vector<vector<E>> &g, const vector<T> &values, F op, std::type_identity_t<T> e, int root = -1)
        : LCALite(g, root), op(op), e(e), rise(n), fall(n) {
        assert(int(values.size()) == n);
        for (int u : order) {
            rise[u].assign(l + 1, values[u]); fall[u] = rise[u];
            for (int j = 1; j <= l; ++j) {
                int v = up[u][j - 1];
                rise[u][j] = op(rise[u][j - 1], rise[v][j - 1]); fall[u][j] = op(fall[v][j - 1], fall[u][j - 1]);}}}

    // R: {true, the fold from u to v}, edges = true without the label of the LCA; N: {false, e}
    pair<bool, T> pathFold(int u, int v, bool edges = false) const {
        int a = lca(u, v);
        if (a == -1) { return {false, e}; }
        T left = e, right = e;
        for (int k = dep[u] - dep[a], j = 0; k; ++j, k >>= 1) { if (k & 1) { left = op(left, rise[u][j]); u = up[u][j]; }}
        for (int k = dep[v] - dep[a], j = 0; k; ++j, k >>= 1) { if (k & 1) { right = op(fall[v][j], right); v = up[v][j]; }}
        return {true, op(edges ? left : op(left, rise[a][0]), right)};}

    template<typename Out> friend void debugView(const LCAFoldLite &f, Out &out) {
        debugView(static_cast<const ForestLite &>(f), out);
        vector<T> values(f.n);
        for (int u = 0; u < f.n; ++u) { values[u] = f.rise[u][0]; }
        out("values", values);}
};

// S: O(n); Q: O(1); M: O(n)
// D: g and root as ForestLite; N: -1
struct EulerLCALite : PathsLite<EulerLCALite> {
    // mask[i] = the bits p mod 32 of the positions p <= i in the block of i, each less deep than all in (p, i]
    vector<uint> mask;
    // table[j][b] = the position of least depth in blocks [b, b + 2^j)
    vector<vector<int>> table;

    template<typename E>
    explicit EulerLCALite(const vector<vector<E>> &g, int root = -1) : PathsLite(g, root), mask(n), table(1) {
        for (int i = 0; i < n; ++i) {
            uint s = i % 32 ? mask[i - 1] : 0;
            while (s && better(i, i / 32 * 32 + int(std::bit_width(s)) - 1) == i) { s ^= std::bit_floor(s); }
            mask[i] = s | 1U << i % 32;
            if (i % 32 == 31 || i == n - 1) { table[0].push_back(inside(i / 32 * 32, i)); }}
        for (int j = 1; 1 << j <= int(table[0].size()); ++j) {
            table.emplace_back();
            for (int b = 0; b + (1 << j) <= int(table[0].size()); ++b) {
                table[j].push_back(better(table[j - 1][b], table[j - 1][b + (1 << (j - 1))]));}}}

    int lca(int u, int v) const {
        check(u); check(v);
        if (u == v) { return u; }
        int l = min(t_in[u], t_in[v]) + 1, r = max(t_in[u], t_in[v]), a = l / 32, b = r / 32;
        if (a == b) { return parent[order[inside(l, r)]]; }
        int best = better(inside(l, 32 * a + 31), inside(32 * b, r));
        if (a + 1 < b) {
            int j = int(std::bit_width(uint(b - a - 1))) - 1;
            best = better(best, better(table[j][a + 1], table[j][b - (1 << j)]));}
        return parent[order[best]];}

protected:
    // R: the position i or j of the preorder of least depth
    int better(int i, int j) const { return dep[order[i]] <= dep[order[j]] ? i : j; }
    // D: l <= r in one block; R: the position of least depth in [l, r]
    int inside(int l, int r) const { return r / 32 * 32 + std::countr_zero(mask[r] >> l % 32 << l % 32); }
};

// S: O(n * log(n)); Q: O(1); M: O(n * log(n))
// D: g and root as ForestLite; N: -1
struct SparseTableLCALite : PathsLite<SparseTableLCALite> {
    // table[j][i] = the least t_in of the parents of order[i, i + 2^j), -1 at a root
    vector<vector<int>> table;

    template<typename E>
    explicit SparseTableLCALite(const vector<vector<E>> &g, int root = -1) : PathsLite(g, root), table(1, vector<int>(n)) {
        for (int i = 0; i < n; ++i) { int p = parent[order[i]]; table[0][i] = p == -1 ? -1 : t_in[p]; }
        for (int j = 1; 1 << j <= n; ++j) {
            table.emplace_back(n - (1 << j) + 1);
            for (int i = 0; i + (1 << j) <= n; ++i) { table[j][i] = min(table[j - 1][i], table[j - 1][i + (1 << (j - 1))]); }}}

    int lca(int u, int v) const {
        check(u); check(v);
        if (component[u] != component[v]) { return -1; }
        if (u == v) { return u; }
        int l = min(t_in[u], t_in[v]) + 1, r = max(t_in[u], t_in[v]) + 1, j = int(std::bit_width(uint(r - l))) - 1;
        return order[min(table[j][l], table[j][r - (1 << j)])];}
};

// T: O((n + q) * alpha(n)); M: O(n + q)
// D: g and root as ForestLite, q = queries.size(), alpha = the inverse Ackermann function; N: -1
template<typename E>
vector<int> lcaOfflineLite(const vector<vector<E>> &g, const vector<pair<int, int>> &queries, int root = -1) {
    ForestLite f(g, root);
    int n = f.n;
    vector<vector<pair<int, int>>> at(n);
    vector<int> res(queries.size(), -1), par(n), siz(n, 1), top(n);
    iota(par.begin(), par.end(), 0); iota(top.begin(), top.end(), 0);
    auto find = [&](int u) {
        while (u != par[u]) { u = par[u] = par[par[u]]; }
        return u;};
    for (int i = 0; i < int(queries.size()); ++i) {
        auto [u, v] = queries[i];
        assert(0 <= u && u < n && 0 <= v && v < n);
        at[u].push_back({v, i}); at[v].push_back({u, i});}
    for (int t = n - 1; t >= 0; --t) {
        int u = f.order[t], p = f.parent[u];
        for (auto [v, i] : at[u]) {
            if (f.t_in[v] >= t && f.component[u] == f.component[v]) { res[i] = top[find(v)]; }}
        if (p == -1) { continue; }
        int a = find(u), b = find(p);
        if (siz[a] > siz[b]) { swap(a, b); }
        par[a] = b; siz[b] += siz[a]; top[b] = p;}
    return res;}

// T: O(log(n)), O(1) for EulerLCALite and SparseTableLCALite; M: O(1)
// R: the vertex on all three pairwise paths; N: -1 unless a, b, c are connected
template<typename L = LCALite>
int meetLite(const L &t, int a, int b, int c) { return t.rerootedLCA(a, b, c); }

// T: O(k + log(n)), O(k) for EulerLCALite and SparseTableLCALite; M: O(1)
// D: k = vs.size(); N: -1 when vs is empty or not connected
template<typename L = LCALite>
int lcaSetLite(const L &t, const vector<int> &vs) {
    if (vs.empty()) { return -1; }
    auto [lo, hi] = std::ranges::minmax(vs, {}, [&](int u) { assert(0 <= u && u < t.n); return t.t_in[u]; });
    return t.lca(lo, hi);}

// T: O(log(n)), O(1) for EulerLCALite and SparseTableLCALite; M: O(1)
// R: the ends, nearest c first, of the vertices the paths a to b and c to d share; N: {-1, -1}
template<typename L = LCALite>
pair<int, int> pathIntersectionLite(const L &t, int a, int b, int c, int d) {
    int x = meetLite(t, a, b, c), y = meetLite(t, a, b, d);
    if (x == -1 || y == -1 || (x == y && meetLite(t, c, d, x) != x)) { return {-1, -1}; }
    return {x, y};}
