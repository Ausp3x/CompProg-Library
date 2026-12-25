#pragma once

#include "../01-Core/01-template.hpp"

// T: O(1); M: O(1)
struct GraphEdgeLite {
    int u, v; lng w;
    template<typename Out> friend void debugView(const GraphEdgeLite &e, Out &out) { out("u", e.u); out("v", e.v); out("w", e.w); }
};

// S: O(n); U: O(1) amortized; Q: O(1); M: O(n + m)
// D: N >= 0, m <= INT_MAX
struct GraphLite {
    int n;
    bool directed;
    vector<GraphEdgeLite> edges;
    // adj[u] = (to, edge ID) per edge out of u, as added, an undirected loop twice
    vector<vector<pair<int, int>>> adj;

    explicit GraphLite(int N = 0, bool directed = false) : n(N), directed(directed) {
        assert(n >= 0); adj.resize(n);}
    // T: O(n + m); M: O(n + m)
    // D: m lines u v, or u v w if weighted, u and v in [base, n + base), base in {0, 1}
    static GraphLite read(istream &in, int n, int m, bool directed = false, bool weighted = false, int base = 1) {
        GraphLite res(n, directed);
        for (int i = 0; i < m; ++i) {
            int u = 0, v = 0;
            lng w = 1;
            in >> u >> v;
            if (weighted) { in >> w; }
            assert(in && u >= base && v >= base);
            res.addEdge(u - base, v - base, w);}
        return res;}

    // R: the ID of the new edge
    int addEdge(int u, int v, lng w = 1) {
        assert(0 <= u && u < n && 0 <= v && v < n);
        int id = int(edges.size());
        edges.push_back({u, v, w});
        adj[u].push_back({v, id});
        if (!directed) { adj[v].push_back({u, id}); }
        return id;}

    template<typename Out> friend void debugView(const GraphLite &g, Out &out) {
        bool unit = std::ranges::all_of(g.edges, [](const GraphEdgeLite &e) { return e.w == 1; });
        for (int u = 0; u < g.n; ++u) {
            string name = std::to_string(u);
            vector<int> to;
            vector<pair<int, lng>> res;
            for (auto [v, id] : g.adj[u]) { to.push_back(v); res.push_back({v, g.edges[id].w}); }
            if (unit) { out(name.c_str(), to); }
            else { out(name.c_str(), res); }}}
};
