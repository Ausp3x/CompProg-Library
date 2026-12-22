#pragma once
#include "../01-Core/01-template.hpp"

// D: an edge in both lists, a loop twice; R: {the edges {u, v}, u <= v, sorted, the edge of each g[u][i]}
inline pair<vector<pair<int, int>>, vector<vector<int>>> edgeIdsLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    vector<array<int, 4>> es; vector<pair<int, int>> ends; vector<vector<int>> id(n);
    for (int u = 0; u < n; ++u) {
        id[u].resize(g[u].size());
        for (int i = 0; i < int(g[u].size()); ++i) {
            int v = g[u][i];
            assert(0 <= v && v < n);
            es.push_back({min(u, v), max(u, v), u, i});}}
    sort(es.begin(), es.end());
    for (int i = 0, j = 0; i < int(es.size()); i = j) {
        auto [u, v, x, y] = es[i];
        while (j < int(es.size()) && es[j][0] == u && es[j][1] == v) { ++j; }
        int h = (j - i + 1) / 2;
        assert(j - i == 2 * h && (u == v || (x == u && es[i + h][2] == v && es[i + h - 1][2] == u)));
        for (int k = i; k < i + h; ++k) {
            const auto &e = es[min(k + h, j - 1)]; id[es[k][2]][es[k][3]] = id[e[2]][e[3]] = int(ends.size()); ends.push_back({u, v});}}
    return {ends, id};}

// T: O(1); M: O(m)
struct EulerTrailResultLite {
    bool exists = true;
    // vertices[i], vertices[i + 1] = the ends of the i-th edge of the trail
    vector<int> vertices;

    template<class Out> friend void debugView(const EulerTrailResultLite &r, Out &out) {
        out("exists", r.exists); out("vertices", r.vertices);}
};

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected edges in both lists, a loop twice; R: eulerianTrailLite per component with edges, from start in its own
inline vector<EulerTrailResultLite> eulerianTrailsLite(vector<vector<int>> g, bool lexicographic = false, bool directed = false,
                                                       int start = -1) {
    int n = int(g.size()), m = 0;
    assert(-1 <= start && start < n);
    vector<int> degree(n), odd(n), first(n, -1), least, next(n), parent(n);
    vector<vector<int>> id(n);
    iota(parent.begin(), parent.end(), 0);
    auto find = [&](int u) { while (parent[u] != u) { u = parent[u] = parent[parent[u]]; } return u; };
    for (int u = 0; u < n; ++u) {
        if (lexicographic) { sort(g[u].begin(), g[u].end()); }
        if (!directed) { degree[u] += int(g[u].size() % 2); }
        for (int v : g[u]) {
            assert(0 <= v && v < n);
            parent[find(u)] = find(v); id[u].push_back(m++);
            if (directed) { ++degree[u]; --degree[v]; }}}
    if (!directed) { id = edgeIdsLite(g).second; }
    vector<char> used(m), seen(n);
    for (int u = 0; u < n; ++u) {
        if (g[u].empty() && !degree[u]) { continue; }
        int r = find(u);
        if (!seen[r]) { seen[r] = 1; least.push_back(u); }
        odd[r] += abs(degree[u]);
        if (degree[u] > 0 && first[r] == -1) { first[r] = u; }}
    vector<EulerTrailResultLite> res;
    for (int s : least) {
        int r = find(s);
        bool given = start != -1 && find(start) == r, ok = odd[r] <= 2 && (!given || !odd[r] || degree[start] > 0);
        vector<int> path(ok ? 1 : 0, given ? start : first[r] == -1 ? s : first[r]);
        res.push_back({ok, {}});
        while (!path.empty()) {
            int u = path.back(), &i = next[u];
            while (i < int(g[u].size()) && used[id[u][i]]) { ++i; }
            if (i == int(g[u].size())) { res.back().vertices.push_back(u); path.pop_back(); }
            else { used[id[u][i]] = 1; path.push_back(g[u][i++]); }}
        reverse(res.back().vertices.begin(), res.back().vertices.end());}
    return res;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: start = -1 for the least valid; R: a trail of all edges, the least vertices if lexicographic; N: exists = false
inline EulerTrailResultLite eulerianTrailLite(const vector<vector<int>> &g, int start = -1, bool lexicographic = false,
                                              bool directed = false) {
    auto res = eulerianTrailsLite(g, lexicographic, directed, start);
    if (res.empty()) { return {true, vector<int>(g.empty() ? 0 : 1, max(start, 0))}; }
    bool ok = res.size() == 1 && res[0].exists && (start == -1 || res[0].vertices[0] == start);
    return ok ? res[0] : EulerTrailResultLite{false, {}};}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected g, a loop twice; R: the fewest trails that use every edge once
inline vector<EulerTrailResultLite> minimumTrailDecompositionLite(vector<vector<int>> g) {
    int n = int(g.size());
    vector<int> seen(n), group, odd; set<pair<int, int>> added;
    for (int s = 0; s < n; ++s) {
        if (seen[s]) { continue; }
        seen[s] = 1; group = {s}; odd.clear();
        for (int i = 0; i < int(group.size()); ++i) {
            if (g[group[i]].size() % 2) { odd.push_back(group[i]); }
            for (int v : g[group[i]]) { assert(0 <= v && v < n); if (!seen[v]) { seen[v] = 1; group.push_back(v); }}}
        for (int i = 2; i < int(odd.size()); i += 2) {
            int u = odd[i], v = odd[i + 1];
            g[u].push_back(v); g[v].push_back(u); added.insert(std::minmax(u, v));}}
    vector<EulerTrailResultLite> res;
    for (const auto &t : eulerianTrailsLite(g)) {
        res.push_back({true, {t.vertices[0]}});
        for (int i = 1; i < int(t.vertices.size()); ++i) {
            if (added.erase(std::minmax(t.vertices[i - 1], t.vertices[i]))) { res.push_back({true, {}}); }
            res.back().vertices.push_back(t.vertices[i]);}}
    return res;}
