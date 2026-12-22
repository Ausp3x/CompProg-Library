#pragma once

#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"
#include "../02-Data Structures/001-dsu.hpp"
#include "../06-Miscellaneous/002-customhash.hpp"

// T: O(1); M: O(n)
struct SpanningForest {
    lll weight = 0; int components = 0; vector<int> edges;

    // T: O(n); M: O(1)
    template<typename W = lll> friend ostream &operator<<(ostream &os, const SpanningForest &a) requires requires(W v) { os << v; } {
        os << W(a.weight) << ' ' << a.components;
        for (int id : a.edges) { os << ' ' << id; }
        return os;}
    template<class Out> friend void debugView(const SpanningForest &a, Out &out) {
        out("weight", a.weight); out("components", a.components); out("edges", a.edges);}
};

namespace mst_detail {
    // R: a before b by weight (descending when maximum), then by ID
    template<class G = Graph>
    bool edgeLess(const G &g, int a, int b, bool maximum) {
        lng flip = maximum ? -1 : 0;
        return pair(g.edges[a].w ^ flip, a) < pair(g.edges[b].w ^ flip, b);}

    // R: the edge IDs in edgeLess order
    template<class G = Graph>
    vector<int> edgeOrder(const G &g, bool maximum) {
        vector<int> order(g.edges.size()); iota(order.begin(), order.end(), 0);
        sort(order.begin(), order.end(), [&](int a, int b) { return edgeLess(g, a, b, maximum); });
        return order;}

    template<class G = Graph>
    SpanningForest kruskal(const G &g, bool maximum) {
        assert(!g.directed); DSU dsu(g.n); SpanningForest res; res.components = g.n;
        for (int id : edgeOrder(g, maximum)) {
            auto e = g.edges[id];
            if (dsu.uniteSets(e.u, e.v)) {
                res.weight += lll(e.w); res.edges.push_back(id); --res.components;}}
        return res;}

    template<class G = Graph>
    SpanningForest primSparse(const G &g, bool maximum) {
        assert(!g.directed); SpanningForest res;
        vector<bool> used(g.n); vector<int> best(g.n, -1);
        auto key = [&](int id, int v) { lng w = g.edges[id].w; return tuple<lng, int, int>(maximum ? ~w : w, id, v);};
        set<tuple<lng, int, int>> queue;
        for (int s = 0; s < g.n; ++s) {
            if (used[s]) { continue; }
            ++res.components; queue.emplace(0, -1, s);
            while (!queue.empty()) {
                auto [w, id, u] = *queue.begin(); queue.erase(queue.begin()); used[u] = true;
                if (id != -1) { res.weight += lll(g.edges[id].w); res.edges.push_back(id); }
                for (int a : g[u]) {
                    auto e = g.arcs[a]; int v = e.to;
                    if (used[v] || (best[v] != -1 && !edgeLess(g, e.id, best[v], maximum))) { continue; }
                    if (best[v] != -1) { queue.erase(key(best[v], v)); }
                    best[v] = e.id; queue.insert(key(e.id, v));}}}
        return res;}

    template<class G = Graph>
    SpanningForest boruvka(const G &g, bool maximum) {
        assert(!g.directed); DSU dsu(g.n); SpanningForest res; res.components = g.n;
        vector<int> component(g.n), best(g.n);
        while (true) {
            fill(best.begin(), best.end(), -1);
            for (int u = 0; u < g.n; ++u) { component[u] = dsu.findSet(u); }
            for (int id = 0; id < int(g.edges.size()); ++id) {
                auto e = g.edges[id]; int u = component[e.u], v = component[e.v];
                if (u == v) { continue; }
                if (best[u] == -1 || edgeLess(g, id, best[u], maximum)) { best[u] = id; }
                if (best[v] == -1 || edgeLess(g, id, best[v], maximum)) { best[v] = id; }}
            bool changed = false;
            for (int id : best) {
                if (id == -1) { continue; }
                auto e = g.edges[id];
                if (dsu.uniteSets(e.u, e.v)) {
                    changed = true; res.weight += lll(e.w); res.edges.push_back(id); --res.components;}}
            if (!changed) { return res; }}}

    struct KeyEdge {
        int u, v;
        // key = {w, ID}, {~w, ID} for a maximum forest
        pair<lng, int> key;
    };
    struct Least {
        // key = the least edge at the node, above every edge when it has none; up = the node it contracts into, -1 for none
        pair<lng, int> key{std::numeric_limits<lng>::max(), INT_MAX};
        int up = -1;
    };
    struct Node : Least {
        int size = 1, next = 1, depth = -1, query = -1;
        // label = the Schieber-Vishkin inlabel; path = the low bits of the labels up to the root; need = query end depths
        uint label = 0, path = 0, need = 0;
    };

    // D: es without loops, distinct keys; R: key and up of the n vertices; E: n and es after contracting every least edge
    inline vector<Least> contractLeast(int &n, vector<KeyEdge> &es) {
        vector<Least> res(n); vector<int> best(n, -1), path; int k = 0;
        for (int i = 0; i < int(es.size()); ++i) {
            for (int u : {es[i].u, es[i].v}) { if (es[i].key < res[u].key) { res[u].key = es[i].key; best[u] = i; }}}
        for (int s = 0; s < n; ++s) {
            if (best[s] == -1) { continue; }
            int u = s; path.clear();
            while (res[u].up == -1) { res[u].up = k; path.push_back(u); u ^= es[best[u]].u ^ es[best[u]].v; }
            if (res[u].up == k) { ++k; }
            for (int v : path) { res[v].up = res[u].up; }}
        for (auto &e : es) { e.u = res[e.u].up; e.v = res[e.v].up; }
        std::erase_if(es, [](const KeyEdge &e) { return e.u == e.v; }); n = k;
        return res;}

    struct LinearForest {
        ulng seed;
        // chosen[ID] = 1 on the forest's edges; median[s] = a middle set bit of s, the higher of two
        vector<char> chosen, median;

        // D: es without loops, chosen = 0 on it; E: chosen = 1 on its minimum spanning forest
        void run(int n, vector<KeyEdge> es) {
            for (int step = 0; step < 2; ++step) {
                for (const auto &a : contractLeast(n, es)) { if (a.up != -1) { chosen[a.key.second] = true; }}}
            if (es.empty()) { return; }
            vector<KeyEdge> half, forest;
            for (const auto &e : es) { if (CustomHash::splitMix64(seed++) & 1) { half.push_back(e); }}
            run(n, half);
            for (const auto &e : half) {
                char &in = chosen[e.key.second];
                if (in) { forest.push_back(e); in = false; }}
            dropHeavy(n, std::move(forest), es);
            run(n, std::move(es));}

        // R: for each bit i of a, the least bit above i of b, where there is one
        static uint down(uint a, uint b) { return b & (~(a | b) ^ (a + (a | ~b))); }

        // D: forest acyclic, es without loops; E: es loses each edge above every edge of its ends' path in forest
        void dropHeavy(int n, vector<KeyEdge> forest, vector<KeyEdge> &es) {
            vector<Node> t; int height = 0, q = int(es.size());
            for (int k = n; k > 0; ++height) {
                int base = int(t.size()) + k;
                for (auto a : contractLeast(k, forest)) { if (a.up != -1) { a.up += base; } t.push_back({a}); }}
            int root = int(t.size());
            t.emplace_back().up = root;
            vector<int> order(root + 1), above(root + 2), link(2 * q), meet(q, INT_MAX);
            for (int v = 0; v < root; ++v) {
                if (t[v].up == -1) { t[v].up = root; }
                t[t[v].up].size += t[v].size;}
            for (int v = root; v >= 0; --v) {
                Node &a = t[v], &p = t[a.up];
                int l = p.next, r = l + a.size - 1, k = int(std::bit_width(uint(l - 1) ^ uint(r))) - 1;
                p.next += a.size; a.next = l + 1; order[l - 1] = v; a.depth = p.depth + 1;
                a.label = uint(r) >> k << k; a.path = p.path | 1U << k;
                if (a.label != p.label) { above[a.label] = p.depth; }}
            for (int i = 0; i < q; ++i) {
                Node &u = t[es[i].u], &v = t[es[i].v];
                uint b = u.path & v.path & -std::bit_floor(u.label ^ v.label); b &= -b;
                for (Node *x : {&u, &v}) {
                    uint h = std::bit_floor(x->path & (b - 1));
                    meet[i] = min(meet[i], h ? above[(x->label & -h) | h] : x->depth);}
                u.need |= 1U << meet[i]; link[2 * i] = u.query; u.query = 2 * i;
                v.need |= 1U << meet[i]; link[2 * i + 1] = v.query; v.query = 2 * i + 1;}
            for (int v = 0; v < root; ++v) { Node &p = t[t[v].up]; p.need |= t[v].need & ((1U << p.depth) - 1); }
            for (uint s = uint(median.size()); s < 2U << height; ++s) {
                uint x = s & (s - 1); x ^= std::bit_floor(x);
                median.push_back(char(x ? median[x] : std::bit_width(s) - 1));}
            vector<uint> stack(height + 1); vector<pair<lng, int>> key(height + 1); vector<char> light(q);
            for (int i = 1; i <= root; ++i) {
                const Node &a = t[order[i]]; int d = a.depth;
                uint s = stack[d - 1], x = down(a.need, s);
                while (x & (x - 1)) { int j = median[x]; x &= key[j] > a.key ? -(1U << j) : (1U << j) - 1; }
                if (x && key[std::countr_zero(x)] < a.key) { x = 0; }
                key[d] = a.key; stack[d] = down(a.need, (s & (x ? 2 * x - 1 : 0)) | 1U << d);
                for (int e = a.query; e != -1; e = link[e]) {
                    int k = std::countr_zero(down(1U << meet[e >> 1], stack[d]));
                    if (es[e >> 1].key <= key[k]) { light[e >> 1] = true; }}}
            int count = 0;
            for (int i = 0; i < q; ++i) { if (light[i]) { es[count++] = es[i]; }}
            es.erase(es.begin() + count, es.end());}
    };

    template<class G = Graph>
    SpanningForest kargerKleinTarjan(const G &g, bool maximum, ulng seed) {
        assert(!g.directed);
        int m = int(g.edges.size()); lng flip = maximum ? -1 : 0;
        vector<KeyEdge> es; es.reserve(m);
        for (int id = 0; id < m; ++id) {
            auto e = g.edges[id];
            if (e.u != e.v) { es.push_back({e.u, e.v, {e.w ^ flip, id}}); }}
        LinearForest forest{seed, vector<char>(m), {}};
        forest.run(g.n, std::move(es));
        SpanningForest res; res.components = g.n;
        for (int id = 0; id < m; ++id) {
            if (forest.chosen[id]) { res.weight += lll(g.edges[id].w); res.edges.push_back(id); --res.components; }}
        return res;}
} // namespace mst_detail

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected; R: a minimum-weight spanning forest, edges = its edge IDs in g
template<class G = Graph>
SpanningForest kruskal(const G &g) { return mst_detail::kruskal(g, false); }

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected; R: a maximum-weight spanning forest
template<class G = Graph>
SpanningForest kruskalMaximum(const G &g) { return mst_detail::kruskal(g, true); }

// T: O((n + m) * log(n + 1)); M: O(n)
// D: g undirected; R: a minimum-weight spanning forest
template<class G = Graph>
SpanningForest primSparse(const G &g) { return mst_detail::primSparse(g, false); }

// T: O((n + m) * log(n + 1)); M: O(n)
// D: g undirected; R: a maximum-weight spanning forest
template<class G = Graph>
SpanningForest primSparseMaximum(const G &g) { return mst_detail::primSparse(g, true); }

// T: O(n^2); M: O(n)
// D: dense.graph undirected; R: a minimum-weight spanning forest, maximum-weight when dense.maximum
inline SpanningForest primDense(const DenseGraph &dense) {
    const auto &g = dense.graph; bool maximum = dense.maximum; assert(!g.directed); SpanningForest res;
    vector<bool> used(g.n); vector<int> best(g.n, -1);
    for (int step = 0; step < g.n; ++step) {
        int u = -1;
        for (int v = 0; v < g.n; ++v) {
            if (!used[v] && (u == -1 || (best[v] != -1 &&
                (best[u] == -1 || mst_detail::edgeLess(g, best[v], best[u], maximum))))) { u = v; }}
        used[u] = true;
        if (best[u] == -1) { ++res.components; }
        else { res.weight += lll(g.edges[best[u]].w); res.edges.push_back(best[u]); }
        for (int v = 0; v < g.n; ++v) {
            int a = dense.best[u][v];
            if (used[v] || a == -1) { continue; }
            int id = g.arcs[a].id;
            if (best[v] == -1 || mst_detail::edgeLess(g, id, best[v], maximum)) { best[v] = id; }}}
    return res;}

// T: O((n + m) * log(n + 1)); M: O(n)
// D: g undirected; R: a minimum-weight spanning forest
template<class G = Graph>
SpanningForest boruvka(const G &g) { return mst_detail::boruvka(g, false); }

// T: O((n + m) * log(n + 1)); M: O(n)
// D: g undirected; R: a maximum-weight spanning forest
template<class G = Graph>
SpanningForest boruvkaMaximum(const G &g) { return mst_detail::boruvka(g, true); }

// T: O(n + m) expected; M: O(n + m) expected
// D: g undirected; R: the minimum-weight spanning forest, ties by ID, edges ascending, the same for every seed
template<class G = Graph>
SpanningForest kargerKleinTarjan(const G &g, ulng seed = CustomHash::rnd) { return mst_detail::kargerKleinTarjan(g, false, seed); }

// T: O(n + m) expected; M: O(n + m) expected
// D: g undirected; R: the maximum-weight spanning forest, ties by ID, edges ascending, the same for every seed
template<class G = Graph>
SpanningForest kargerKleinTarjanMaximum(const G &g, ulng seed = CustomHash::rnd) {
    return mst_detail::kargerKleinTarjan(g, true, seed);}

// T: O(1); M: O(1)
struct BottleneckResult {
    // empty = the two vertices coincide; value = 0 and edge = -1 when empty or not connected
    bool connected = false, empty = false;
    lng value = 0;
    int edge = -1;

    friend ostream &operator<<(ostream &os, const BottleneckResult &a) {
        return os << a.connected << ' ' << a.empty << ' ' << a.value << ' ' << a.edge;}
    template<class Out> friend void debugView(const BottleneckResult &a, Out &out) {
        out("connected", a.connected); out("empty", a.empty); out("value", a.value); out("edge", a.edge);}
};

// S: O(m * log(m + 1) + n * log(n + 1)); Q: O(log(n + 1)); M: O(n * log(n + 1))
// D: g undirected, n <= (INT_MAX + 1) / 2; R: node i < n is vertex i, i >= n merges child[i] by edge[i]
struct KruskalReconstruction {
    int n;
    bool maximum;
    vector<array<int, 2>> child;
    vector<int> parent, edge, leaf_count, depth, root, start, leaves;
    vector<lng> value;
    vector<vector<int>> up;

    template<class G = Graph>
    explicit KruskalReconstruction(const G &g, bool maximum = false) : n(g.n), maximum(maximum) {
        assert(!g.directed && 0 <= n && 2 * lng(n) <= lng(INT_MAX) + 1);
        child.assign(n, {-1, -1}); parent.assign(n, -1); edge.assign(n, -1);
        value.assign(n, 0); leaf_count.assign(n, 1);
        DSU dsu(n); vector<int> top(n); iota(top.begin(), top.end(), 0);
        for (int id : mst_detail::edgeOrder(g, maximum)) {
            auto e = g.edges[id]; int u = dsu.findSet(e.u), v = dsu.findSet(e.v);
            if (u == v) { continue; }
            int a = top[u], b = top[v], node = int(child.size());
            child.push_back({a, b}); parent.push_back(-1); edge.push_back(id); value.push_back(e.w);
            leaf_count.push_back(leaf_count[a] + leaf_count[b]); parent[a] = parent[b] = node;
            dsu.uniteSets(u, v); top[dsu.findSet(u)] = node;}
        int count = int(child.size()), levels = max(1, int(std::bit_width(uint(count))));
        depth.resize(count); root.resize(count); start.resize(count); leaves.resize(n);
        up.assign(levels, vector<int>(count));
        for (int u = count - 1, next = 0; u >= 0; --u) {
            int p = parent[u]; root[u] = p == -1 ? u : root[p]; depth[u] = p == -1 ? 0 : depth[p] + 1;
            up[0][u] = p == -1 ? u : p;
            if (p == -1) { start[u] = next; next += leaf_count[u]; }
            else { start[u] = start[p] + (child[p][0] == u ? 0 : leaf_count[child[p][0]]); }
            if (u < n) { leaves[start[u]] = u; }
            for (int j = 1; j < levels; ++j) { up[j][u] = up[j - 1][up[j - 1][u]]; }}}

    // D: u and v nodes; N: -1 when their trees differ
    int lca(int u, int v) const {
        assert(0 <= u && u < int(child.size()) && 0 <= v && v < int(child.size()));
        if (root[u] != root[v]) { return -1; }
        if (depth[u] < depth[v]) { swap(u, v); }
        int delta = depth[u] - depth[v];
        for (int j = int(up.size()) - 1; j >= 0; --j) { if (delta >> j & 1) { u = up[j][u]; }}
        if (u == v) { return u; }
        for (int j = int(up.size()) - 1; j >= 0; --j) {
            if (up[j][u] != up[j][v]) { u = up[j][u]; v = up[j][v]; }}
        return up[0][u];}
    // D: u and v vertices; R: the least maximum edge over the u-v paths, the greatest minimum edge when maximum
    BottleneckResult bottleneck(int u, int v) const {
        assert(0 <= u && u < n && 0 <= v && v < n);
        if (u == v) { return {true, true, 0, -1}; }
        int node = lca(u, v);
        return node == -1 ? BottleneckResult{} : BottleneckResult{true, false, value[node], edge[node]};}
    // D: u a vertex; R: the node whose leaves u reaches by edges <= threshold, >= threshold when maximum
    int componentAt(int u, lng threshold) const {
        assert(0 <= u && u < n);
        for (int j = int(up.size()) - 1; j >= 0; --j) {
            int a = up[j][u];
            if (a >= n && (maximum ? value[a] >= threshold : value[a] <= threshold)) { u = a; }}
        return u;}
    // T: O(1); M: O(1)
    // R: [l, r), the vertices below node are leaves[l..r)
    pair<int, int> leafRange(int node) const {
        assert(0 <= node && node < int(child.size())); return {start[node], start[node] + leaf_count[node]};}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const KruskalReconstruction &a) {
        for (int u = 0; u < int(a.parent.size()); ++u) { os << (u ? " " : "") << a.parent[u]; }
        return os;}
    template<class Out> friend void debugView(const KruskalReconstruction &a, Out &out) {
        vector<int> st;
        for (int u = int(a.parent.size()) - 1; u >= 0; --u) { if (a.parent[u] == -1) { st.push_back(u); }}
        while (!st.empty()) {
            int u = st.back(); st.pop_back();
            if (u < a.n) { out.node(a.depth[u], "vertex", u); continue; }
            out.node(a.depth[u], std::to_string(u), a.value[u]);
            st.push_back(a.child[u][1]); st.push_back(a.child[u][0]);}}
};

// T: O(n^2); M: O(n * log(n + 1))
// D: d is n x n; R: value[lca(u, v)] = d[u][v] for u != v; N: nullopt when d is not ultrametric
inline std::optional<KruskalReconstruction> ultrametricTree(const vector<vector<lng>> &d) {
    int n = int(d.size());
    for (int u = 0; u < n; ++u) {
        assert(int(d[u].size()) == n);
        if (d[u][u] != 0) { return std::nullopt; }
        for (int v = 0; v < u; ++v) { if (d[u][v] < 0 || d[u][v] != d[v][u]) { return std::nullopt; }}}
    Graph tree(n); vector<int> from(n); vector<char> used(n);
    vector<lng> best = n ? d[0] : vector<lng>();
    for (int step = 1, u = 0; step < n; ++step) {
        int next = -1; used[u] = true;
        for (int v = 0; v < n; ++v) {
            if (used[v]) { continue; }
            if (d[u][v] < best[v]) { best[v] = d[u][v]; from[v] = u; }
            if (next == -1 || best[v] < best[next]) { next = v; }}
        tree.addEdge(from[next], next, best[next]); u = next;}
    KruskalReconstruction res(tree);
    for (int u = n; u < int(res.child.size()); ++u) {
        auto [a, b] = res.leafRange(res.child[u][0]); auto [l, r] = res.leafRange(res.child[u][1]);
        for (int i = a; i < b; ++i) {
            for (int j = l; j < r; ++j) { if (d[res.leaves[i]][res.leaves[j]] != res.value[u]) { return std::nullopt; }}}}
    return res;}
