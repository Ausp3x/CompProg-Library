#pragma once

#include "../01-Core/01-template.hpp"

// R: {w ^ flip, u, v} of each edge with u < v, once, as listed
inline vector<tuple<lng, int, int>> edgeListLite(const vector<vector<pair<int, lng>>> &g, lng flip) {
    int n = int(g.size()); vector<tuple<lng, int, int>> res;
    for (int u = 0; u < n; ++u) { for (auto [v, w] : g[u]) {
        assert(0 <= v && v < n); if (u < v && v < n) { res.push_back({w ^ flip, u, v}); }}} // guard
    return res;}

// R: kruskalLite, by descending weight when maximum
inline vector<tuple<int, int, lng>> kruskalForestLite(const vector<vector<pair<int, lng>>> &g, bool maximum) {
    lng flip = maximum ? -1 : 0; auto es = edgeListLite(g, flip); vector<tuple<int, int, lng>> res;
    sort(es.begin(), es.end());
    vector<int> top(g.size()); iota(top.begin(), top.end(), 0);
    auto find = [&](int u) { while (top[u] != u) { u = top[u] = top[top[u]]; } return u; };
    for (auto [w, u, v] : es) {
        int a = find(u), b = find(v);
        if (a != b) { top[a] = b; res.push_back({u, v, w ^ flip}); }}
    return res;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a minimum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> kruskalLite(const vector<vector<pair<int, lng>>> &g) { return kruskalForestLite(g, false); }

// R: boruvkaLite, of a maximum-weight spanning forest when maximum
inline vector<tuple<int, int, lng>> boruvkaForestLite(const vector<vector<pair<int, lng>>> &g, bool maximum) {
    int n = int(g.size()); lng flip = maximum ? -1 : 0; auto es = edgeListLite(g, flip); vector<tuple<int, int, lng>> res;
    vector<int> top(n); iota(top.begin(), top.end(), 0);
    auto find = [&](int u) { while (top[u] != u) { u = top[u] = top[top[u]]; } return u; };
    while (true) {
        vector<int> best(n, -1); size_t before = res.size();
        for (int u = n - 1; u >= 0; --u) { top[u] = top[top[u]]; }
        for (int i = 0; i < int(es.size()); ++i) {
            auto [w, u, v] = es[i]; int a = top[u], b = top[v];
            if (a == b) { continue; }
            for (int c : {a, b}) { if (best[c] == -1 || es[i] < es[best[c]]) { best[c] = i; }}}
        for (int i : best) {
            if (i == -1) { continue; }
            auto [w, u, v] = es[i]; int a = find(u), b = find(v);
            if (a != b) { top[min(a, b)] = max(a, b); res.push_back({u, v, w ^ flip}); }}
        if (res.size() == before) { return res; }}}

// T: O((n + m) * log(n + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a minimum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> boruvkaLite(const vector<vector<pair<int, lng>>> &g) { return boruvkaForestLite(g, false); }

// S: O(m * log(m + 1) + n * log(n + 1)); Q: O(log(n + 1)), O(1) for lca and bottleneck; M: O(n * log(n + 1))
// D: g undirected, each edge in both lists, n <= (INT_MAX + 1) / 2; R: node i < n is vertex i, i >= n merges child[i]
struct KruskalReconstructionLite {
    int n;
    // maximum = the edges enter by descending weight, so the queries answer maximin
    bool maximum;
    vector<array<int, 2>> child;
    // jump[u] = an ancestor of u, u at roots, by which every ancestor is O(log(n + 1)) steps away
    vector<int> parent, leaf_count, depth, root, start, leaves, jump;
    vector<lng> value;
    // joint[j][i] = the greatest node merging two neighbours of leaves[i..i + 2^j]
    vector<vector<int>> joint;
    // pairs[i] = the vertex pairs the first i merges join
    vector<lng> pairs;

    explicit KruskalReconstructionLite(const vector<vector<pair<int, lng>>> &g, bool maximum = false)
        : n(int(g.size())), maximum(maximum), child(n, {-1, -1}), parent(n, -1), leaf_count(n, 1), leaves(n), value(n), pairs(1) {
        assert(2 * lng(n) <= lng(INT_MAX) + 1);
        lng flip = maximum ? -1 : 0; auto es = edgeListLite(g, flip); sort(es.begin(), es.end());
        vector<int> top(2 * size_t(n)); iota(top.begin(), top.end(), 0);
        auto find = [&](int u) { while (top[u] != u) { u = top[u] = top[top[u]]; } return u; };
        for (auto [w, u, v] : es) {
            int a = find(u), b = find(v), node = int(child.size());
            if (a == b) { continue; }
            child.push_back({a, b}); parent.push_back(-1); value.push_back(w ^ flip);
            leaf_count.push_back(leaf_count[a] + leaf_count[b]); parent[a] = parent[b] = top[a] = top[b] = node;
            pairs.push_back(pairs.back() + lng(leaf_count[a]) * leaf_count[b]);}
        int count = int(child.size());
        depth.resize(count); root.resize(count); start.resize(count); jump.resize(count); joint.emplace_back(max(n - 1, 0));
        for (int u = count - 1, next = 0; u >= 0; --u) {
            int p = parent[u]; root[u] = p == -1 ? u : root[p]; depth[u] = p == -1 ? 0 : depth[p] + 1;
            if (p == -1) { jump[u] = u; start[u] = next; next += leaf_count[u]; }
            else {
                int a = jump[p], b = jump[a];
                jump[u] = depth[p] - depth[a] == depth[a] - depth[b] ? b : p;
                start[u] = start[p] + (child[p][0] == u ? 0 : leaf_count[child[p][0]]);}
            if (u < n) { leaves[start[u]] = u; }
            else { joint[0][start[u] + leaf_count[child[u][0]] - 1] = u; }}
        for (int j = 1; 1 << j < n; ++j) {
            joint.emplace_back(n - (1 << j));
            for (int i = 0; i < n - (1 << j); ++i) { joint[j][i] = max(joint[j - 1][i], joint[j - 1][i + (1 << (j - 1))]); }}}

    // D: u and v nodes; N: -1 when their trees differ
    int lca(int u, int v) const {
        assert(0 <= u && u < int(child.size()) && 0 <= v && v < int(child.size()));
        if (root[u] != root[v]) { return -1; }
        int l = min(start[u], start[v]), r = max(start[u] + leaf_count[u], start[v] + leaf_count[v]) - 1;
        if (l == r) { return u; }
        int j = int(std::bit_width(uint(r - l))) - 1;
        return max(joint[j][l], joint[j][r - (1 << j)]);}
    // D: u, v vertices; R: {true, least path maximum, greatest path minimum when maximum, 0 for u = v}; N: {false, 0}
    pair<bool, lng> bottleneck(int u, int v) const {
        assert(0 <= u && u < n && 0 <= v && v < n);
        int node = lca(u, v);
        return node == -1 ? pair(false, lng(0)) : pair(true, value[node]);}
    // D: u a vertex; R: the node whose leaves u reaches by edges <= threshold, >= threshold when maximum
    int componentAt(int u, lng threshold) const {
        assert(0 <= u && u < n);
        auto in = [&](int a) { return maximum ? value[a] >= threshold : value[a] <= threshold; };
        while (parent[u] != -1 && in(parent[u])) { u = in(jump[u]) ? jump[u] : parent[u]; }
        return u;}
    // T: O(1); M: O(1)
    // R: [l, r), the vertices below node are leaves[l..r)
    pair<int, int> leafRange(int node) const {
        assert(0 <= node && node < int(child.size())); return {start[node], start[node] + leaf_count[node]};}
    // R: the pairs u < v whose bottleneck value is <= threshold, >= threshold when maximum
    lng pairCount(lng threshold) const {
        auto it = std::partition_point(value.begin() + n, value.end(), [&](lng w) { return maximum ? w >= threshold : w <= threshold; });
        return pairs[it - value.begin() - n];}
    // T: O(n); M: O(n)
    // R: for each vertex u the sum of bottleneck(u, v).second over the vertices v
    vector<lll> bottleneckSums() const {
        vector<lll> res(child.size());
        for (int u = int(child.size()) - 1; u >= n; --u) {
            for (int i : {0, 1}) { res[child[u][i]] = res[u] + lll(value[u]) * leaf_count[child[u][!i]]; }}
        res.resize(n);
        return res;}

    template<typename Out> friend void debugView(const KruskalReconstructionLite &a, Out &out) {
        vector<int> st;
        for (int u = int(a.parent.size()) - 1; u >= 0; --u) { if (a.parent[u] == -1) { st.push_back(u); }}
        while (!st.empty()) {
            int u = st.back(); st.pop_back();
            if (u < a.n) { out.node(a.depth[u], "vertex", u); continue; }
            out.node(a.depth[u], std::to_string(u), a.value[u]);
            st.push_back(a.child[u][1]); st.push_back(a.child[u][0]);}}
};

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a maximum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> kruskalMaximumLite(const vector<vector<pair<int, lng>>> &g) { return kruskalForestLite(g, true); }

// T: O((n + m) * log(n + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a maximum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> boruvkaMaximumLite(const vector<vector<pair<int, lng>>> &g) { return boruvkaForestLite(g, true); }

// T: O(n^2); M: O(n * log(n + 1))
// D: d is n x n; R: value[lca(u, v)] = d[u][v] for u != v; N: nullopt when d is not ultrametric
inline std::optional<KruskalReconstructionLite> ultrametricTreeLite(const vector<vector<lng>> &d) {
    int n = int(d.size());
    for (int u = 0; u < n; ++u) {
        assert(int(d[u].size()) == n);
        for (int v = 0; v <= u; ++v) { if (d[u][v] < 0 || d[u][v] != d[v][u] || d[u][u]) { return std::nullopt; }}}
    vector<vector<pair<int, lng>>> g(n); vector<int> from(n); vector<char> used(n);
    for (int step = 1, u = 0; step < n; ++step) {
        int next = -1; used[u] = true;
        for (int v = 0; v < n; ++v) {
            if (used[v]) { continue; }
            if (d[u][v] < d[from[v]][v]) { from[v] = u; }
            if (next == -1 || d[from[v]][v] < d[from[next]][next]) { next = v; }}
        u = next; g[u].push_back({from[u], d[from[u]][u]}); g[from[u]].push_back({u, d[from[u]][u]});}
    KruskalReconstructionLite res(g);
    for (int u = n; u < int(res.child.size()); ++u) {
        auto [a, b] = res.leafRange(res.child[u][0]); auto [l, r] = res.leafRange(res.child[u][1]);
        for (int i = a; i < b; ++i) {
            for (int j = l; j < r; ++j) { if (d[res.leaves[i]][res.leaves[j]] != res.value[u]) { return std::nullopt; }}}}
    return res;}

struct KeyEdgeLite { int u, v; pair<lng, int> key; };
struct MstNodeLite {
    // key = {w, ID} of the least edge at the node; up = the node it contracts into, -1 for none
    pair<lng, int> key{std::numeric_limits<lng>::max(), INT_MAX};
    int up = -1, size = 1, next = 1, depth = -1, query = -1;
    uint label = 0, path = 0, need = 0;
};

// D: es without loops; R: key and up of the n vertices; E: n and es after contracting every least edge
inline vector<MstNodeLite> contractLeastLite(int &n, vector<KeyEdgeLite> &es) {
    vector<MstNodeLite> res(n); vector<int> best(n, -1), path; int k = 0;
    for (int i = 0; i < int(es.size()); ++i) {
        for (int u : {es[i].u, es[i].v}) { if (es[i].key < res[u].key) { res[u].key = es[i].key; best[u] = i; }}}
    for (int s = 0; s < n; ++s) {
        if (best[s] == -1) { continue; }
        int u = s; path.clear();
        while (res[u].up == -1) { res[u].up = k; path.push_back(u); u ^= es[best[u]].u ^ es[best[u]].v; }
        if (res[u].up == k) { ++k; }
        for (int v : path) { res[v].up = res[u].up; }}
    for (auto &e : es) { e.u = res[e.u].up; e.v = res[e.v].up; }
    std::erase_if(es, [](const auto &e) { return e.u == e.v; }); n = k;
    return res;}
// D: forest acyclic, es without loops; R: the edges of es not above every edge of their ends' path in forest
inline vector<KeyEdgeLite> dropHeavyLite(int n, vector<KeyEdgeLite> forest, const vector<KeyEdgeLite> &es, vector<char> &median) {
    vector<MstNodeLite> t; vector<KeyEdgeLite> res; int height = 0, q = int(es.size());
    for (int k = n; k > 0; ++height) {
        int base = int(t.size()) + k;
        for (auto a : contractLeastLite(k, forest)) { if (a.up != -1) { a.up += base; } t.push_back(a); }}
    int root = int(t.size()); t.emplace_back().up = root;
    vector<int> order(root + 1), above(root + 2), link(2 * q), meet(q, INT_MAX);
    for (int v = 0; v < root; ++v) { if (t[v].up == -1) { t[v].up = root; } t[t[v].up].size += t[v].size; }
    for (int v = root; v >= 0; --v) {
        MstNodeLite &a = t[v], &p = t[a.up];
        int l = p.next, r = l + a.size - 1, k = int(std::bit_width(uint(l - 1) ^ uint(r))) - 1;
        p.next += a.size; a.next = l + 1; order[l - 1] = v; a.depth = p.depth + 1;
        a.label = uint(r) >> k << k; a.path = p.path | 1U << k;
        if (a.label != p.label) { above[a.label] = p.depth; }}
    for (int i = 0; i < q; ++i) {
        MstNodeLite *x[2] = {&t[es[i].u], &t[es[i].v]};
        uint b = x[0]->path & x[1]->path & -std::bit_floor(x[0]->label ^ x[1]->label), c = (b & -b) - 1;
        for (auto y : x) { uint h = std::bit_floor(y->path & c); meet[i] = min(meet[i], h ? above[(y->label & -h) | h] : y->depth); }
        for (int j : {0, 1}) { x[j]->need |= 1U << meet[i]; link[2 * i + j] = x[j]->query; x[j]->query = 2 * i + j; }}
    for (int v = 0; v < root; ++v) { auto &p = t[t[v].up]; p.need |= t[v].need & ((1U << p.depth) - 1); }
    for (uint s = uint(median.size()); s < 2U << height; ++s) {
        uint x = s & (s - 1); x ^= std::bit_floor(x); median.push_back(char(x ? median[x] : std::bit_width(s) - 1));}
    auto down = [](uint a, uint b) { return b & (~(a | b) ^ (a + (a | ~b))); };
    vector<uint> stack(height + 1); vector<pair<lng, int>> key(height + 1); vector<char> light(q);
    for (int i = 1; i <= root; ++i) {
        const auto &a = t[order[i]]; int d = a.depth; uint s = stack[d - 1], x = down(a.need, s);
        while (x & (x - 1)) { int j = median[x]; x &= key[j] > a.key ? -(1U << j) : (1U << j) - 1; }
        if (x && key[std::countr_zero(x)] < a.key) { x = 0; }
        key[d] = a.key; stack[d] = down(a.need, (s & (x ? 2 * x - 1 : 0)) | 1U << d);
        for (int e = a.query; e != -1; e = link[e]) {
            if (es[e >> 1].key <= key[std::countr_zero(down(1U << meet[e >> 1], stack[d]))]) { light[e >> 1] = true; }}}
    for (int i = 0; i < q; ++i) { if (light[i]) { res.push_back(es[i]); }}
    return res;}

// R: {u, v, w}, u < v, of a minimum-weight spanning forest's edges, maximum-weight when maximum
inline vector<tuple<int, int, lng>> linearForestLite(const vector<vector<pair<int, lng>>> &g, bool maximum, ulng seed) {
    lng flip = maximum ? -1 : 0; vector<KeyEdgeLite> all; vector<tuple<int, int, lng>> res; std::mt19937_64 rng(seed);
    for (auto [w, u, v] : edgeListLite(g, flip)) { all.push_back({u, v, {w, int(all.size())}}); }
    vector<char> chosen(all.size()), median;
    auto run = [&](auto &&run, int n, vector<KeyEdgeLite> es) -> void {
        for (int step = 0; step < 2; ++step) {
            for (const auto &a : contractLeastLite(n, es)) { if (a.up != -1) { chosen[a.key.second] = true; }}}
        if (es.empty()) { return; }
        vector<KeyEdgeLite> half, forest;
        for (const auto &e : es) { if (rng() & 1) { half.push_back(e); }}
        run(run, n, half);
        for (const auto &e : half) { if (std::exchange(chosen[e.key.second], false)) { forest.push_back(e); }}
        run(run, n, dropHeavyLite(n, forest, es, median));};
    run(run, int(g.size()), all);
    for (const auto &e : all) { if (chosen[e.key.second]) { res.push_back({e.u, e.v, e.key.first ^ flip}); }}
    return res;}

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// T: O(n + m) expected; M: O(n + m) expected
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a minimum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> kargerKleinTarjanLite(const vector<vector<pair<int, lng>>> &g, ulng seed = rndLite) {
    return linearForestLite(g, false, seed);}

// T: O(n + m) expected; M: O(n + m) expected
// D: g undirected, each edge in both lists; R: {u, v, w}, u < v, of a maximum-weight spanning forest's edges
inline vector<tuple<int, int, lng>> kargerKleinTarjanMaximumLite(const vector<vector<pair<int, lng>>> &g, ulng seed = rndLite) {
    return linearForestLite(g, true, seed);}

// R: pathMaximumSumAllPairsLite when maximum, else pathMinimumSumAllPairsLite
inline lll pathSumAllPairsLite(const vector<vector<pair<int, lng>>> &g, bool maximum) {
    vector<int> top(g.size()), siz(g.size(), 1); iota(top.begin(), top.end(), 0); lll res = 0;
    auto find = [&](int u) { while (top[u] != u) { u = top[u] = top[top[u]]; } return u; };
    for (auto [u, v, w] : kruskalForestLite(g, !maximum)) {
        int a = find(u), b = find(v);
        if (siz[a] > siz[b]) { swap(a, b); }
        res += lll(siz[a]) * siz[b] * w; top[a] = b; siz[b] += siz[a];}
    return res;}

// R: g with edge weights min(a[u], a[v]), max(a[u], a[v]) when maximum
inline vector<vector<pair<int, lng>>> vertexWeightedLite(const vector<vector<int>> &g, const vector<lng> &a, bool maximum) {
    int n = int(g.size()); assert(int(a.size()) == n); vector<vector<pair<int, lng>>> res(n);
    for (int u = 0; u < n; ++u) {
        for (int v : g[u]) { assert(0 <= v && v < n); res[u].push_back({v, maximum ? max(a[u], a[v]) : min(a[u], a[v])}); }}
    return res;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: sum over connected u < v of the greatest minimum edge of a u-v path
inline lll pathMinimumSumAllPairsLite(const vector<vector<pair<int, lng>>> &g) { return pathSumAllPairsLite(g, false); }
// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists, a[v] the weight of vertex v; R: as above with the least vertex of a path
inline lll pathMinimumSumAllPairsLite(const vector<vector<int>> &g, const vector<lng> &a) {
    return pathSumAllPairsLite(vertexWeightedLite(g, a, false), false);}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: sum over connected u < v of the least maximum edge of a u-v path
inline lll pathMaximumSumAllPairsLite(const vector<vector<pair<int, lng>>> &g) { return pathSumAllPairsLite(g, true); }
// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists, a[v] the weight of vertex v; R: as above with the greatest vertex of a path
inline lll pathMaximumSumAllPairsLite(const vector<vector<int>> &g, const vector<lng> &a) {
    return pathSumAllPairsLite(vertexWeightedLite(g, a, true), true);}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g a forest, each edge in both lists; R: sum over connected u < v of the u-v path's greatest a minus its least
inline lll pathRangeSumAllPairsLite(const vector<vector<int>> &g, const vector<lng> &a) {
    return pathMaximumSumAllPairsLite(g, a) - pathMinimumSumAllPairsLite(g, a);}

// T: O(m * log(m + 1) + n * log(n + 1)); M: O(m + n * log(n + 1))
// D: as KruskalReconstructionLite; R: res[u] = the sum over v u reaches, u included, of the least maximum a of a path
inline vector<lll> pathMaximumSumsLite(const vector<vector<int>> &g, const vector<lng> &a) {
    auto res = KruskalReconstructionLite(vertexWeightedLite(g, a, true)).bottleneckSums();
    for (int u = 0; u < int(g.size()); ++u) { res[u] += a[u]; }
    return res;}

// R: kruskalComponentsLite, of the greatest weight when maximum
inline std::optional<vector<tuple<int, int, lng>>> componentForestLite(const vector<vector<pair<int, lng>>> &g, bool maximum, int k) {
    auto res = kruskalForestLite(g, maximum); int n = int(g.size());
    if (k > n || k < n - int(res.size())) { return std::nullopt; }
    res.resize(n - k);
    return res;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: a least forest with exactly k components; N: nullopt when g has none
inline std::optional<vector<tuple<int, int, lng>>> kruskalComponentsLite(const vector<vector<pair<int, lng>>> &g, int k) {
    return componentForestLite(g, false, k);}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: a greatest forest with exactly k components; N: nullopt when g has none
inline std::optional<vector<tuple<int, int, lng>>> kruskalComponentsMaximumLite(const vector<vector<pair<int, lng>>> &g, int k) {
    return componentForestLite(g, true, k);}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected, each edge in both lists; R: as kruskalVertexCosts, {v, n, cost[v]} = v opened
inline vector<tuple<int, int, lng>> kruskalVertexCostsLite(vector<vector<pair<int, lng>>> g, const vector<lng> &cost) {
    int n = int(g.size()); assert(int(cost.size()) == n);
    for (int u = 0; u < n; ++u) {
        assert(std::all_of(g[u].begin(), g[u].end(), [&](auto e) { return 0 <= e.first && e.first < n; }));
        g[u].push_back({n, cost[u]});}
    g.emplace_back();
    return kruskalForestLite(g, false);}

// T: O(n + k + m * log(m + 1)); M: O(n + m)
// D: a, b of size k, disjoint or weights >= 0; R: least sum of minimax paths a[i]-b[p[i]] over p; N: nullopt for none
inline std::optional<lll> bottleneckMatchingSumLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &a,
                                                    const vector<int> &b) {
    int n = int(g.size()), left = 0; vector<int> top(n), extra(n); iota(top.begin(), top.end(), 0); lll res = 0;
    assert(a.size() == b.size());
    for (int u : a) { assert(0 <= u && u < n); ++extra[u]; }
    for (int u : b) { assert(0 <= u && u < n); --extra[u]; }
    for (int x : extra) { left += max(x, 0); }
    auto find = [&](int u) { while (top[u] != u) { u = top[u] = top[top[u]]; } return u; };
    auto es = kruskalForestLite(g, false);
    assert(left == int(a.size()) || es.empty() || get<2>(es[0]) >= 0);
    for (auto [u, v, w] : es) {
        int s = find(u), t = find(v), k = max(0, max(min(extra[s], -extra[t]), min(-extra[s], extra[t])));
        res += lll(w) * k; left -= k; top[s] = t; extra[t] += extra[s];}
    if (left) { return std::nullopt; }
    return res;}

// T: O(n * log(n + 1)); M: O(n)
// D: g a tree, each edge in both lists; R: the least weight of a complete graph on g's vertices whose only MST is g
inline lll minimumCompleteGraphWeightLite(const vector<vector<pair<int, lng>>> &g) {
    lll n = lll(g.size());
    return n ? pathSumAllPairsLite(g, true) + n * (n - 1) / 2 - (n - 1) : 0;}
