#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + k); U: O(1); Q: O(1), O(p) for path; M: O(n)
// D: k = sources.size(), p = the path's vertices
struct ShortestPathResultLite {
    // dist[v] = the weight of the path to v where finite(v); negative[v] = 1 when a negative cycle reaches v
    vector<lll> dist;
    vector<char> reachable, negative;
    // parent[v] = the vertex before v on its path, -1 for a path's first vertex and where unreachable
    vector<int> parent;

    explicit ShortestPathResultLite(int n = 0, const vector<int> &sources = {}) {
        assert(n >= 0); dist.resize(n); reachable.resize(n); negative.resize(n); parent.assign(n, -1);
        for (int s : sources) { assert(0 <= s && s < n); reachable[s] = true; }}

    bool finite(int v) const { assert(0 <= v && v < int(dist.size())); return reachable[v] && !negative[v]; }
    // D: u reachable; R: whether the arc u -> v of weight w improved v
    bool relax(int u, int v, lng w, bool longest = false) {
        assert(0 <= u && u < int(dist.size()) && 0 <= v && v < int(dist.size()));
        lll d = dist[u] + w;
        if (reachable[v] && (longest ? d <= dist[v] : d >= dist[v])) { return false; }
        reachable[v] = true; dist[v] = d; parent[v] = u; return true;}
    // R: the vertices from a source to v; N: empty when !finite(v)
    vector<int> path(int v) const {
        vector<int> res;
        for (int u = finite(v) ? v : -1; u != -1; u = parent[u]) { res.push_back(u); }
        reverse(res.begin(), res.end()); return res;}
};

// R: a topological order, shorter than n when g has a cycle
inline vector<int> topologicalOrderLite(const vector<vector<pair<int, lng>>> &g) {
    int n = int(g.size()); vector<int> degree(n), order;
    for (const auto &arcs : g) { for (auto [v, w] : arcs) { ++degree[v]; }}
    for (int u = 0; u < n; ++u) { if (!degree[u]) { order.push_back(u); }}
    for (int i = 0; i < int(order.size()); ++i) {
        for (auto [v, w] : g[order[i]]) { if (--degree[v] == 0) { order.push_back(v); }}}
    return order;}
// R: the lightest paths, the heaviest when longest; N: nullopt when g has a cycle
inline std::optional<ShortestPathResultLite> dagPathsLite(const vector<vector<pair<int, lng>>> &g,
                                                          const vector<int> &sources, bool longest) {
    ShortestPathResultLite out(int(g.size()), sources); auto order = topologicalOrderLite(g);
    if (order.size() < g.size()) { return std::nullopt; }
    for (int u : order) { if (out.reachable[u]) { for (auto [v, w] : g[u]) { out.relax(u, v, w, longest); }}}
    return out;}

// T: O(n + m + k); M: O(n)
// D: g directed, k = sources.size(); R: minimum-weight paths; N: nullopt when g has a cycle
inline std::optional<ShortestPathResultLite> dagShortestPathsLite(const vector<vector<pair<int, lng>>> &g,
                                                                  const vector<int> &sources) {
    return dagPathsLite(g, sources, false);}

// T: O(n + m + k); M: O(n)
// D: g directed, k = sources.size(); R: maximum-weight paths; N: nullopt when g has a cycle
inline std::optional<ShortestPathResultLite> dagLongestPathsFromLite(const vector<vector<pair<int, lng>>> &g,
                                                                     const vector<int> &sources) {
    return dagPathsLite(g, sources, true);}

// T: O(n + m); M: O(n)
// D: g directed; R: {weight, vertices} of a heaviest path, ties to the smallest end; N: nullopt when g has a cycle
inline std::optional<pair<lll, vector<int>>> dagLongestPathLite(const vector<vector<pair<int, lng>>> &g) {
    vector<int> all(g.size()); iota(all.begin(), all.end(), 0);
    auto res = dagPathsLite(g, all, true);
    if (!res) { return std::nullopt; }
    if (g.empty()) { return pair(lll(0), vector<int>()); }
    int v = int(std::max_element(res->dist.begin(), res->dist.end()) - res->dist.begin());
    return pair(res->dist[v], res->path(v));}

// T: O(n + d * log(d + 1)); M: O(n + d)
// D: weights >= 0, radius >= 0, d = the arcs scanned; R: {induced graph, its vertices in g} within radius of center
inline pair<vector<vector<pair<int, lng>>>, vector<int>> egoGraphWeightedLite(const vector<vector<pair<int, lng>>> &g,
                                                                              int center, lll radius) {
    int n = int(g.size()); assert(0 <= center && center < n && radius >= 0);
    ShortestPathResultLite out(n, {center}); vector<int> vertex, id(n, -1);
    priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<pair<lll, int>>> ready; ready.push({0, center});
    while (!ready.empty() && ready.top().first <= radius) {
        int u = ready.top().second; ready.pop();
        if (id[u] != -1) { continue; }
        id[u] = int(vertex.size()); vertex.push_back(u);
        for (auto [v, w] : g[u]) { if (out.relax(u, v, w)) { ready.push({out.dist[v], v}); }}}
    vector<vector<pair<int, lng>>> res(vertex.size());
    for (int i = 0; i < int(vertex.size()); ++i) {
        for (auto [v, w] : g[vertex[i]]) { if (id[v] != -1) { res[i].push_back({id[v], w}); }}}
    return {res, vertex};}

// T: O(1); M: O(n + m)
struct CriticalPathResultLite {
    lll length = 0;
    vector<lll> earliest, latest;
    // critical = the arcs g[u][i] without slack as {u, i}, increasing
    vector<pair<int, int>> critical;
};

// T: O(n + m); M: O(n + m)
// D: g directed, arcs are activities, weights their durations; N: nullopt when g has a cycle
inline std::optional<CriticalPathResultLite> criticalPathLite(const vector<vector<pair<int, lng>>> &g) {
    int n = int(g.size()); auto order = topologicalOrderLite(g);
    if (int(order.size()) < n) { return std::nullopt; }
    CriticalPathResultLite res{0, vector<lll>(n), vector<lll>(n), {}}; vector<char> seen(n);
    for (int u : order) {
        for (auto [v, w] : g[u]) {
            lll x = res.earliest[u] + w;
            if (!seen[v] || x > res.earliest[v]) { res.earliest[v] = x; seen[v] = true; }}}
    bool sink = false;
    for (int v = 0; v < n; ++v) {
        if (g[v].empty() && (!sink || res.earliest[v] > res.length)) { res.length = res.earliest[v]; sink = true; }}
    for (int i = n - 1; i >= 0; --i) {
        int u = order[i]; bool first = true; res.latest[u] = res.length;
        for (auto [v, w] : g[u]) {
            lll x = res.latest[v] - w;
            if (first || x < res.latest[u]) { res.latest[u] = x; first = false; }}}
    for (int u = 0; u < n; ++u) {
        for (int i = 0; i < int(g[u].size()); ++i) {
            if (res.earliest[u] + g[u][i].second == res.latest[g[u][i].first]) { res.critical.push_back({u, i}); }}}
    return res;}

// T: O(n * m + n + k), O(n + m + k) for weights in {0, c}, O(k + (n + m) * log(n + m + 1)) for w >= 0; M: O(n + m)
// D: k = sources.size(); R: the least paths by Bellman-Ford, 0-1 BFS or Dijkstra, as the weights allow
inline ShortestPathResultLite shortestPathsLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    int n = int(g.size()); lng c = 0; bool negative = false, uniform = true;
    for (const auto &arcs : g) {
        for (auto [v, w] : arcs) {
            negative |= w < 0;
            if (w) { c = c ? c : w; uniform &= w == c; }}}
    ShortestPathResultLite out(n, sources);
    if (negative) {
        vector<int> ready; bool changed = true;
        for (int i = 0; i < n && changed; ++i) {
            changed = false;
            for (int u = 0; u < n; ++u) {
                if (!out.reachable[u]) { continue; }
                for (auto [v, w] : g[u]) {
                    if (!out.relax(u, v, w)) { continue; }
                    changed = true;
                    if (i == n - 1 && !out.negative[v]) { out.negative[v] = true; ready.push_back(v); }}}}
        for (int i = 0; i < int(ready.size()); ++i) {
            for (auto [v, w] : g[ready[i]]) { if (!out.negative[v]) { out.negative[v] = true; ready.push_back(v); }}}
        return out;}
    if (uniform) {
        deque<pair<lll, int>> ready;
        for (int u = 0; u < n; ++u) { if (out.reachable[u]) { ready.push_back({0, u}); }}
        while (!ready.empty()) {
            auto [d, u] = ready.front(); ready.pop_front();
            if (d != out.dist[u]) { continue; }
            for (auto [v, w] : g[u]) {
                if (!out.relax(u, v, w)) { continue; }
                if (w) { ready.push_back({out.dist[v], v}); }
                else { ready.push_front({out.dist[v], v}); }}}
        return out;}
    priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<pair<lll, int>>> ready;
    for (int u = 0; u < n; ++u) { if (out.reachable[u]) { ready.push({0, u}); }}
    while (!ready.empty()) {
        auto [d, u] = ready.top(); ready.pop();
        if (d != out.dist[u]) { continue; }
        for (auto [v, w] : g[u]) { if (out.relax(u, v, w)) { ready.push({out.dist[v], v}); }}}
    return out;}
