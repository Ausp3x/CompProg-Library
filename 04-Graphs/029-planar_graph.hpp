#pragma once

#include "../01-Core/01-template.hpp"
#include "../02-Data Structures/001-dsu.hpp"
#include "001-graph.hpp"
#include "002-traversal.hpp"
#include "005-shortest_path.hpp"

// T: O(1); M: O(m)
struct PlanarCut {
    // value = the capacity of the cut
    lll value = 0;
    // arcs = the cut arcs from the s side to the t side, ascending
    vector<int> arcs;
    // flow[e] = the net flow of a maximum flow along edge e from its u to its v
    vector<lng> flow;

    // T: O(m); M: O(1)
    template<typename W = lll>
    friend ostream &operator<<(ostream &os, const PlanarCut &c) requires requires(W v) { os << v; } {
        return graph_detail::writeLines(os, W(c.value), c.arcs, c.flow);}
    template<class Out> friend void debugView(const PlanarCut &c, Out &out) {
        out("value", c.value); out("arcs", c.arcs); out("flow", c.flow);}
};

// T: O(1); M: O(m)
struct TreeCotree {
    // tree = the edge IDs of a spanning forest; cotree = those of a dual one in the other edges; leftover = the rest
    vector<int> tree, cotree, leftover;

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const TreeCotree &t) {
        return graph_detail::writeLines(os, t.tree, t.cotree, t.leftover);}
    template<class Out> friend void debugView(const TreeCotree &t, Out &out) {
        out("tree", t.tree); out("cotree", t.cotree); out("leftover", t.leftover);}
};

// S: O(n + m); Q: O(1); M: O(n + m)
// D: g undirected, g[v] = the arcs of v counterclockwise
struct PlanarEmbedding {
    int n, m, components = 0;
    vector<GraphArc> arcs;
    // first[v] = an arc of v, -1 if none; next, prev = along face[a], the face left of arc a; outer[c] = -1 if unknown
    vector<int> first, next, prev, face, component, outer, genus;
    // faces[f] = the arcs of face f in boundary order, none for an isolated vertex
    vector<vector<int>> faces;

    template<class G = Graph>
    explicit PlanarEmbedding(const G &g) : n(g.n), m(int(g.edges.size())), arcs(g.arcs), first(g.n, -1), next(g.arcs.size()),
        prev(g.arcs.size()), face(g.arcs.size(), -1) {
        assert(!g.directed);
        auto comps = connectedComponents(g);
        components = comps.count; component = std::move(comps.id); outer.assign(components, -1); genus.assign(components, 0);
        if (g.directed) { return; } // guard
        for (int v = 0; v < n; ++v) {
            int d = int(g[v].size());
            if (d) { first[v] = g[v][0]; }
            for (int i = 0; i < d; ++i) {
                int a = g[v][i], b = g[v][(i + d - 1) % d];
                next[arcs[a].rev] = b; prev[b] = arcs[a].rev;}}
        vector<int> chi(components);
        for (const auto &e : g.edges) { --chi[component[e.u]]; }
        for (int v = 0; v < n; ++v) {
            ++chi[component[v]];
            if (g[v].size() == 0) { outer[component[v]] = int(faces.size()); faces.emplace_back(); ++chi[component[v]]; }
            for (int a : g[v]) {
                if (face[a] != -1) { continue; }
                auto &f = faces.emplace_back(); ++chi[component[v]];
                for (int b = a; face[b] == -1; b = next[b]) { face[b] = int(faces.size()) - 1; f.push_back(b); }}}
        for (int c = 0; c < components; ++c) { genus[c] = (2 - chi[c]) / 2; }}
    // T: O(n + m * log(m)); M: O(n + m)
    // D: xy = distinct points of a simple graph, abs(x), abs(y) <= 2^61, no two edges cross; E: outer is set
    static PlanarEmbedding fromDrawing(Graph g, const vector<pair<lng, lng>> &xy) {
        assert(int(xy.size()) == g.n);
        assert(std::ranges::all_of(xy, [](pair<lng, lng> p) {
            lng l = lng(1) << 61;
            return -l <= p.first && p.first <= l && -l <= p.second && p.second <= l;}));
        auto half = [](pair<lng, lng> d) { return d.second < 0 || (d.second == 0 && d.first < 0) ? 1 : d.first || d.second ? 0 : 2; };
        auto cross = [](pair<lng, lng> p, pair<lng, lng> q) { return lll(p.first) * q.second - lll(p.second) * q.first; };
        for (int v = 0; v < g.n; ++v) {
            auto dir = [&](int a) { return pair(xy[g.arcs[a].to].first - xy[v].first, xy[g.arcs[a].to].second - xy[v].second); };
            sort(g.adj[v].begin(), g.adj[v].end(), [&](int a, int b) {
                auto p = dir(a), q = dir(b);
                return half(p) != half(q) ? half(p) < half(q) : cross(p, q) > 0;});
            assert(std::ranges::all_of(std::views::iota(0, int(g[v].size())), [&](int i) {
                auto p = dir(g[v][i]), q = dir(g[v][(i + 1) % g[v].size()]);
                return half(p) < 2 && (g[v].size() == 1 || half(p) != half(q) || cross(p, q) != 0);}));}
        PlanarEmbedding res(g);
        for (int f = 0; f < int(res.faces.size()); ++f) {
            ulll area = 0;
            for (int a : res.faces[f]) {
                auto [x1, y1] = xy[res.arcs[a].from]; auto [x2, y2] = xy[res.arcs[a].to];
                area += ulll(lll(x1) * y2 - lll(y1) * x2);}
            if (!res.faces[f].empty() && lll(area) <= 0) { res.outer[res.component[res.arcs[res.faces[f][0]].from]] = f; }}
        return res;}

    int eulerCharacteristic() const { return n - m + int(faces.size()); }
    // T: O((deg(u) + deg(v)) * log(deg(u) + 2)); M: O(deg(u) + deg(v))
    // D: u != v; R: the smallest face with both on its boundary; N: -1
    int commonFace(int u, int v) const {
        assert(0 <= u && u < n && 0 <= v && v < n && u != v);
        auto around = [&](int x) {
            vector<int> fs;
            for (int a = first[x], b = a; b != -1; b = next[arcs[b].rev] == a ? -1 : next[arcs[b].rev]) { fs.push_back(face[b]); }
            return fs;};
        auto fu = around(u); sort(fu.begin(), fu.end());
        int res = -1;
        for (int f : around(v)) {
            if (binary_search(fu.begin(), fu.end(), f) && (res == -1 || f < res)) { res = f; }}
        return res;}

    // T: O(F + m); M: O(F + m)
    // D: F = faces.size(); R: vertex f for face f, edge e from the left to the right face of the first arc of edge e
    Graph dualGraph() const {
        Graph res(int(faces.size()));
        for (int a = 0; a < int(arcs.size()); ++a) {
            if (a < arcs[a].rev) { res.addEdge(face[a], face[arcs[a].rev], arcs[a].w); }}
        return res;}
    // T: O((n + m + F) * alpha(n + F)); M: O(n + m + F)
    // D: F = faces.size(), alpha = the inverse Ackermann function; R: both forests greedy in ID order
    TreeCotree treeCotree() const {
        TreeCotree res;
        DSU primal(n), dual(int(faces.size()));
        for (int a = 0; a < int(arcs.size()); ++a) {
            if (a > arcs[a].rev) { continue; }
            if (primal.uniteSets(arcs[a].from, arcs[a].to)) { res.tree.push_back(arcs[a].id); }}
        vector<char> in_tree(m);
        for (int e : res.tree) { in_tree[e] = 1; }
        for (int a = 0; a < int(arcs.size()); ++a) {
            if (a > arcs[a].rev || in_tree[arcs[a].id]) { continue; }
            (dual.uniteSets(face[a], face[arcs[a].rev]) ? res.cotree : res.leftover).push_back(arcs[a].id);}
        return res;}

    // T: O((n + m) * log(n + m)); M: O(n + m)
    // D: s != t disconnected, or on a common face of a component of genus 0, cap[a] >= 0 per arc, w for an empty cap
    PlanarCut planarMinCutDual(int s, int t, const vector<lng> &cap = {}) const {
        assert(0 <= s && s < n && 0 <= t && t < n && s != t);
        assert(cap.empty() || cap.size() == arcs.size());
        PlanarCut res; res.flow.assign(m, 0);
        if (component[s] != component[t]) { return res; }
        assert(genus[component[s]] == 0);
        int f = commonFace(s, t), k = int(faces.size()), start = -1;
        assert(f != -1);
        if (f == -1) { return res; } // guard
        for (int a : faces[f]) {
            if (arcs[a].from == t) { start = a; break; }}
        vector<int> side(face);
        for (int a = start; arcs[a].from != s; a = next[a]) { side[a] = k; }
        Graph dual(k + 1, true);
        for (int a = 0; a < int(arcs.size()); ++a) {
            lng c = cap.size() == arcs.size() ? cap[a] : arcs[a].w; // guard
            assert(c >= 0); dual.addEdge(side[a], side[arcs[a].rev], max<lng>(c, 0));} // guard
        auto sp = dijkstra(dual, {f});
        res.value = sp.dist[k]; res.arcs = sp.path(dual, k).arcs;
        sort(res.arcs.begin(), res.arcs.end());
        for (int a = 0; a < int(arcs.size()); ++a) {
            if (a < arcs[a].rev && sp.reachable[side[a]]) { res.flow[arcs[a].id] = lng(sp.dist[side[arcs[a].rev]] - sp.dist[side[a]]); }}
        return res;}

    // T: O(n + m); M: O(1)
    friend ostream &operator<<(ostream &os, const PlanarEmbedding &e) { return graph_detail::writeLines(os, e.faces); }
    template<class Out> friend void debugView(const PlanarEmbedding &e, Out &out) {
        out("first", e.first); out("next", e.next); out("prev", e.prev); out("face", e.face); out("faces", e.faces);
        out("component", e.component); out("outer", e.outer); out("genus", e.genus);}
};
