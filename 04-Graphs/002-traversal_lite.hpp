#pragma once

#include "../01-Core/01-template.hpp"

// T: O(1); M: O(n)
struct TraversalResultLite {
    // parent[v] = the tree parent, -1 without one; depth[v], root[v] = -1 where v is unreached; cycle = v, ..., v or empty
    vector<int> order, parent, depth, root, postorder, cycle;

    template<typename Out> friend void debugView(const TraversalResultLite &t, Out &out) {
        out("order", t.order); out("parent", t.parent); out("depth", t.depth);
        out("root", t.root); out("postorder", t.postorder); out("cycle", t.cycle);}
};

// T: O(n + m + k); M: O(n)
// D: heads and k sources in [0, n), an undirected edge in both lists; R: the recursive orders, cycle = the first closed
inline TraversalResultLite dfsLite(const vector<vector<int>> &g, const vector<int> &sources, bool directed = false) {
    int n = int(g.size());
    TraversalResultLite out;
    out.parent = out.depth = out.root = vector<int>(n, -1);
    vector<int> pos(n), path;
    vector<char> state(n), skipped(n);
    for (int s : sources) {
        assert(0 <= s && s < n);
        if (state[s]) { continue; }
        out.depth[s] = 0; out.root[s] = s;
        state[s] = 1; path.push_back(s); out.order.push_back(s);
        while (!path.empty()) {
            int u = path.back();
            if (pos[u] == int(g[u].size())) { state[u] = 2; out.postorder.push_back(u); path.pop_back(); continue; }
            int v = g[u][pos[u]++];
            assert(0 <= v && v < n);
            if (!directed && v == out.parent[u] && !skipped[u]) { skipped[u] = true; continue; }
            if (!state[v]) {
                out.parent[v] = u; out.depth[v] = out.depth[u] + 1; out.root[v] = s;
                state[v] = 1; path.push_back(v); out.order.push_back(v);}
            else if (state[v] == 1 && out.cycle.empty()) {
                out.cycle.assign(path.begin() + out.depth[v], path.end()); out.cycle.push_back(v);}}}
    return out;}

// T: O(n + m); M: O(n)
// D: heads in [0, n), an undirected edge in both lists; R: dfsLite from every vertex in order, cycle = one of g, if any
inline TraversalResultLite dfsForestLite(const vector<vector<int>> &g, bool directed = false) {
    vector<int> sources(g.size()); iota(sources.begin(), sources.end(), 0);
    return dfsLite(g, sources, directed);}
