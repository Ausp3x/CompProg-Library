#pragma once

#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"
#include "002-traversal.hpp"
#include "../06-Miscellaneous/002-customhash.hpp"
#include "../02-Data Structures/062-xorbasis.hpp"

namespace cycle_basis_detail {
    // R: the BFS order from each unreached vertex in increasing order; E: parent_edge = -1 at a root, depth = its distance
    template<typename G = Graph>
    vector<int> bfsForest(const G &g, vector<int> &parent_edge, vector<int> &depth) {
        assert(!g.directed);
        parent_edge.assign(g.n, -1); depth.assign(g.n, -1);
        vector<int> order;
        for (int s = 0; s < g.n; ++s) {
            if (depth[s] != -1) { continue; }
            depth[s] = 0; order.push_back(s);
            for (int i = int(order.size()) - 1; i < int(order.size()); ++i) {
                for (int a : g[order[i]]) {
                    int v = g.arcs[a].to;
                    if (depth[v] == -1) { depth[v] = depth[order[i]] + 1; parent_edge[v] = g.arcs[a].id; order.push_back(v); }}}}
        return order;}

    // D: u and v connected; E: f(e, side) per forest edge of the path u to v, side = 0 climbing from u, 1 from v
    template<typename G = Graph, typename F>
    void forestPath(const G &g, const vector<int> &parent_edge, const vector<int> &depth, int u, int v, F f) {
        while (u != v) {
            bool side = depth[v] > depth[u];
            int &x = side ? v : u;
            int e = parent_edge[x];
            f(e, side); x ^= g.edges[e].u ^ g.edges[e].v;}}
} // namespace cycle_basis_detail

// T: O(1); M: O(n + out)
struct CycleBasis {
    // parent_edge = the BFS forest edge to the parent, -1 at a root; depth = the distance from it; chords = the other edges
    vector<int> parent_edge, depth, chords;
    // cycles[i] = the edge walk along chords[i] from its u to its v, then back through the forest
    vector<vector<int>> cycles;

    // T: O(n + out); M: O(1)
    friend ostream &operator<<(ostream &os, const CycleBasis &a) {
        return graph_detail::writeLines(os, a.parent_edge, a.depth, a.chords, a.cycles);}
    template<typename Out> friend void debugView(const CycleBasis &a, Out &out) {
        out("parent_edge", a.parent_edge); out("depth", a.depth); out("chords", a.chords); out("cycles", a.cycles);}
};

// T: O(n + m + out); M: O(n + out)
// D: g undirected, out = the total cycle length
template<typename G = Graph>
CycleBasis fundamentalCycleBasis(const G &g) {
    CycleBasis res;
    cycle_basis_detail::bfsForest(g, res.parent_edge, res.depth);
    if (g.directed) { return res; } // guard
    vector<char> tree(g.edges.size());
    for (int e : res.parent_edge) {
        if (e != -1) { tree[e] = 1; }}
    vector<int> down;
    for (int e = 0; e < int(g.edges.size()); ++e) {
        if (tree[e]) { continue; }
        int u = g.edges[e].u, v = g.edges[e].v;
        res.chords.push_back(e); down.clear();
        auto &cycle = res.cycles.emplace_back(1, e);
        cycle_basis_detail::forestPath(g, res.parent_edge, res.depth, v, u, [&](int f, bool side) { (side ? down : cycle).push_back(f); });
        cycle.insert(cycle.end(), down.rbegin(), down.rend());}
    return res;}

// T: O(1); M: O(n + out)
struct CutBasis {
    // parent_edge = the BFS forest edge to the parent, -1 at a root; depth = the distance from it; tree = the forest edges
    vector<int> parent_edge, depth, tree;
    // cuts[i] = the edges, ascending, between the two sides of the forest without tree[i]
    vector<vector<int>> cuts;

    // T: O(n + out); M: O(1)
    friend ostream &operator<<(ostream &os, const CutBasis &a) {
        return graph_detail::writeLines(os, a.parent_edge, a.depth, a.tree, a.cuts);}
    template<typename Out> friend void debugView(const CutBasis &a, Out &out) {
        out("parent_edge", a.parent_edge); out("depth", a.depth); out("tree", a.tree); out("cuts", a.cuts);}
};

// T: O(n + m + out); M: O(n + m + out)
// D: g undirected, out = the total cut size
template<typename G = Graph>
CutBasis fundamentalCuts(const G &g) {
    CutBasis res;
    cycle_basis_detail::bfsForest(g, res.parent_edge, res.depth);
    if (g.directed) { return res; } // guard
    vector<int> index(g.edges.size(), -1);
    for (int e : res.parent_edge) {
        if (e != -1) { index[e] = 0; }}
    for (int e = 0; e < int(g.edges.size()); ++e) {
        if (index[e] == 0) { index[e] = int(res.tree.size()); res.tree.push_back(e); }}
    res.cuts.resize(res.tree.size());
    for (int e = 0; e < int(g.edges.size()); ++e) {
        if (index[e] != -1) { res.cuts[index[e]].push_back(e); continue; }
        cycle_basis_detail::forestPath(g, res.parent_edge, res.depth, g.edges[e].u, g.edges[e].v,
                                       [&](int f, bool) { res.cuts[index[f]].push_back(e); });}
    return res;}

// T: O(n + m); M: O(n)
// D: g undirected; R: m - n + the number of components
template<typename G = Graph>
int cycleSpaceDimension(const G &g) {
    return int(g.edges.size()) - g.n + connectedComponents(g).count;}

// T: O(k * r * m / 64 + s); M: O(r * m / 64)
// D: k edge ID sets of total size s, a repeated ID cancels, r = min(k, m); R: no nonempty subfamily has XOR 0
template<typename G = Graph>
bool isIndependentF2(const G &g, const vector<vector<int>> &sets) {
    int m = int(g.edges.size()), words = (m + 63) / 64;
    if (sets.size() > size_t(m)) { return false; } // guard
    vector<vector<ulng>> rows; vector<int> pivot;
    for (const auto &set : sets) {
        vector<ulng> x(words);
        for (int e : set) {
            assert(0 <= e && e < m); x[e >> 6] ^= ulng(1) << (e & 63);}
        for (int i = 0; i < int(rows.size()); ++i) {
            if (x[pivot[i] >> 6] >> (pivot[i] & 63) & 1) {
                for (int j = 0; j < words; ++j) { x[j] ^= rows[i][j]; }}}
        int j = 0;
        while (j < words && !x[j]) { ++j; }
        if (j == words) { return false; }
        pivot.push_back(64 * j + std::countr_zero(x[j])); rows.push_back(std::move(x));}
    return true;}

// S: O(n + m * 64); Q: O(64); M: O(n + m)
// D: g undirected; R: a walk value is the XOR of the bit patterns ulng(w) along a walk, repeated edges included
struct XorWalk {
    vector<int> component;
    // dist = the forest path value from the minimum vertex of the component
    vector<ulng> dist;
    // basis[c] = the span of the cycle values of component c
    vector<XorBasis<false>> basis;

    template<typename G = Graph>
    explicit XorWalk(const G &g) : component(g.n), dist(g.n) {
        vector<int> parent_edge, depth;
        for (int v : cycle_basis_detail::bfsForest(g, parent_edge, depth)) {
            if (parent_edge[v] == -1) { component[v] = int(basis.size()); basis.emplace_back(); continue; }
            auto e = g.edges[parent_edge[v]];
            int p = e.u ^ e.v ^ v;
            component[v] = component[p]; dist[v] = dist[p] ^ ulng(e.w);}
        for (int e = 0; e < int(g.edges.size()); ++e) {
            auto [u, v, w] = g.edges[e];
            if (parent_edge[u] != e && parent_edge[v] != e) { basis[component[u]].insert(dist[u] ^ dist[v] ^ ulng(w)); }}} // guard

    // R: the number of distinct u to v walk values
    ulll count(int u, int v) const {
        assert(0 <= u && u < int(dist.size()) && 0 <= v && v < int(dist.size()));
        return component[u] != component[v] ? 0 : ulll(1) << basis[component[u]].size();}
    bool contains(int u, int v, ulng x) const {
        return count(u, v) && basis[component[u]].contains(x ^ dist[u] ^ dist[v]);}
    // D: u and v connected
    ulng minXorWalk(int u, int v) const {
        assert(count(u, v)); return basis[component[u]].reduce(dist[u] ^ dist[v]);}
    // D: u and v connected
    ulng maxXorWalk(int u, int v) const {
        assert(count(u, v)); return basis[component[u]].max(dist[u] ^ dist[v]);}
    // D: k < count(u, v); R: the k-th smallest walk value, 0-based
    ulng kth(int u, int v, ulng k) const {
        assert(k < count(u, v));
        const auto &b = basis[component[u]];
        return b.reduce(dist[u] ^ dist[v]) ^ b.kth(k);}

    // T: O(n + m); M: O(n + m)
    friend ostream &operator<<(ostream &os, const XorWalk &a) {
        return graph_detail::writeLines(os, a.component, a.dist, a.rows());}
    template<typename Out> friend void debugView(const XorWalk &a, Out &out) {
        out("component", a.component); out("dist", a.dist); out("basis", a.rows());}

protected:
    vector<vector<ulng>> rows() const {
        vector<vector<ulng>> res;
        for (const auto &x : basis) { res.push_back(x.b); }
        return res;}
};

// S: O(n + m); Q: O(min(k, 64)^2); M: O(n + m)
// D: g undirected, k = edges.size()
struct CutSpaceHash {
    // label[e] = random at a chord, the XOR of the chords leaving its subtree at a forest edge
    vector<ulng> label;

    template<typename G = Graph>
    explicit CutSpaceHash(const G &g, ulng seed = CustomHash::rnd) : label(g.edges.size()) {
        vector<int> parent_edge, depth;
        auto order = cycle_basis_detail::bfsForest(g, parent_edge, depth);
        vector<ulng> acc(g.n);
        for (int e = 0; e < int(g.edges.size()); ++e) {
            int u = g.edges[e].u, v = g.edges[e].v;
            if (parent_edge[u] != e && parent_edge[v] != e) {
                label[e] = CustomHash::splitMix64(CustomHash::splitMix64(seed) + ulng(e));
                acc[u] ^= label[e]; acc[v] ^= label[e];}}
        for (int i = g.n - 1; i >= 0; --i) {
            int v = order[i], e = parent_edge[v];
            if (e != -1) { label[e] = acc[v]; acc[g.edges[e].u ^ g.edges[e].v ^ v] ^= acc[v]; }}}

    // D: distinct edge IDs; R: removing them splits a component, a wrong true with probability below 2^(k - 64)
    bool disconnects(const vector<int> &edges) const {
        if (edges.size() > 64) { return true; } // guard
        assert([&] { auto sorted = edges; sort(sorted.begin(), sorted.end()); return std::ranges::adjacent_find(sorted) == sorted.end(); }());
        XorBasis<false> b;
        for (int e : edges) {
            assert(0 <= e && e < int(label.size()));
            if (!b.insert(label[e])) { return true; }}
        return false;}

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const CutSpaceHash &a) {
        return graph_detail::writeLines(os, a.label);}
    template<typename Out> friend void debugView(const CutSpaceHash &a, Out &out) { out("label", a.label); }
};
