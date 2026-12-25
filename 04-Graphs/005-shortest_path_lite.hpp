#pragma once
#include "../01-Core/01-template.hpp"

// S: O(n + k); U: O(1); Q: O(1), O(p) for path; M: O(n)
// D: n >= 0, k sources in [0, n), p = vertices of the path; R: dist[v] = the exact distance where finite(v)
struct ShortestPathResultLite {
    vector<lll> dist;
    // reachable[v] = whether a path reaches v; negative[v] = whether v is reachable without a least distance
    vector<char> reachable, negative;
    // parent[v] = the vertex before v, -1 without one; negative_cycle = v, ..., v of negative weight, else empty
    vector<int> parent, negative_cycle;

    explicit ShortestPathResultLite(int n = 0, const vector<int> &sources = {}) {
        dist.resize(n); reachable.resize(n); negative.resize(n); parent.assign(n, -1);
        for (int s : sources) { assert(0 <= s && s < n); reachable[s] = true; }}

    bool finite(int v) const { assert(0 <= v && v < int(dist.size())); return reachable[v] && !negative[v]; }
    // D: u reachable; R: whether an arc u -> v of weight w gave v a smaller distance, larger when longest
    bool relax(int u, int v, lng w, bool longest = false) {
        assert(0 <= min(u, v) && max(u, v) < int(dist.size()));
        lll d = dist[u] + w;
        if (reachable[v] && (longest ? d <= dist[v] : d >= dist[v])) { return false; }
        reachable[v] = true; dist[v] = d; parent[v] = u; return true;}
    // R: the vertices of the path from a source to v; N: empty when v is not finite
    vector<int> path(int v) const {
        vector<int> res;
        for (int u = finite(v) ? v : -1; u != -1; u = parent[u]) { res.push_back(u); }
        reverse(res.begin(), res.end());
        return res;}

    template<typename Out> friend void debugView(const ShortestPathResultLite &r, Out &out) {
        out("dist", r.dist); out("reachable", vector<int>(r.reachable.begin(), r.reachable.end()));
        out("negative", vector<int>(r.negative.begin(), r.negative.end()));
        out("parent", r.parent); out("negative_cycle", r.negative_cycle);}
};

// T: O(n + m + k); M: O(n + m)
// D: heads and k sources in [0, n), every weight 0 or one common c > 0
inline ShortestPathResultLite zeroOneBfsLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    int n = int(g.size());
    ShortestPathResultLite out(n, sources); deque<int> ready; vector<char> done(n);
    for (int u = 0; u < n; ++u) { if (out.reachable[u]) { ready.push_back(u); }}
    while (!ready.empty()) {
        int u = ready.front(); ready.pop_front();
        if (done[u]) { continue; } // guard
        done[u] = true;
        for (auto [v, w] : g[u]) {
            assert(0 <= v && v < n);
            if (done[v] || !out.relax(u, v, w)) { continue; }
            if (w) { ready.push_back(v); }
            else { ready.push_front(v); }}}
    return out;}

// T: O(k + (n + m) * log(n + m + 1)); M: O(n + m)
// D: heads and k sources in [0, n), every weight >= 0
inline ShortestPathResultLite dijkstraLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    int n = int(g.size());
    ShortestPathResultLite out(n, sources); vector<char> done(n);
    priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<>> ready;
    for (int u = 0; u < n; ++u) { if (out.reachable[u]) { ready.push({0, u}); }}
    while (!ready.empty()) {
        int u = ready.top().second; ready.pop();
        if (done[u]) { continue; }
        done[u] = true;
        for (auto [v, w] : g[u]) {
            assert(0 <= v && v < n);
            if (!done[v] && out.relax(u, v, w)) { ready.push({out.dist[v], v}); }}}
    return out;}

// T: O(n * m + n + k); M: O(n)
// D: heads and k sources in [0, n), any lng weights; R: negative_cycle = one reachable negative cycle, empty if none
inline ShortestPathResultLite bellmanFordLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    int n = int(g.size()), last = -1;
    ShortestPathResultLite out(n, sources); vector<int> ready, tails;
    for (int u = 0; u < n; ++u) { if (!g[u].empty()) { tails.push_back(u); }}
    for (int i = 0; i < n; ++i) {
        last = -1;
        for (int u : tails) {
            if (!out.reachable[u]) { continue; }
            for (auto [v, w] : g[u]) {
                if (!out.relax(u, v, w)) { continue; }
                last = v;
                if (i == n - 1 && !out.negative[v]) { // guard
                    out.negative[v] = true; ready.push_back(v);}}}
        if (last == -1) { return out; }}
    for (int i = 0; i < int(ready.size()); ++i) {
        for (auto [v, w] : g[ready[i]]) { if (!out.negative[v]) { out.negative[v] = true; ready.push_back(v); }}}
    if (last == -1) { return out; }
    for (int i = 0; i < n; ++i) { last = out.parent[last]; }
    auto &c = out.negative_cycle; c = {last};
    for (int v = out.parent[last]; v != last; v = out.parent[v]) { c.push_back(v); }
    c.push_back(last); reverse(c.begin(), c.end());
    return out;}

// T: O(n * m + n); M: O(n)
// D: heads in [0, n), any lng weights; R: a negative cycle v, ..., v anywhere in g; N: empty
inline vector<int> findNegativeCycleLite(const vector<vector<pair<int, lng>>> &g) {
    vector<int> sources(g.size()); iota(sources.begin(), sources.end(), 0);
    return bellmanFordLite(g, sources).negative_cycle;}

// T: O(n * m + n + k), O(k + (n + m) * log(n + m + 1)) for weights >= 0, O(n + m + k) for {0, c}; M: O(n + m)
// D: heads and k sources in [0, n), c > 0, any lng weights
inline ShortestPathResultLite shortestPathsLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    lng c = 0; bool negative = false, uniform = true;
    for (const auto &a : g) {
        for (auto [v, w] : a) {
            negative |= w < 0;
            if (w) { c = c ? c : w; uniform &= w == c; }}}
    return negative ? bellmanFordLite(g, sources) : uniform ? zeroOneBfsLite(g, sources) : dijkstraLite(g, sources);}

// D: heads in [0, n); R: a topological order, or fewer than n vertices when g has a cycle
inline vector<int> dagOrderLite(const vector<vector<pair<int, lng>>> &g) {
    int n = int(g.size());
    vector<int> degree(n), order;
    for (const auto &a : g) { for (auto [v, w] : a) { assert(0 <= v && v < n); ++degree[v]; }}
    for (int u = 0; u < n; ++u) { if (!degree[u]) { order.push_back(u); }}
    for (int i = 0; i < int(order.size()); ++i) {
        for (auto [v, w] : g[order[i]]) { if (--degree[v] == 0) { order.push_back(v); }}}
    return order;}

// T: O(1); M: O(n)
// N: acyclic = false, paths reaches nothing
struct DagPathResultLite {
    bool acyclic = false;
    ShortestPathResultLite paths;

    template<typename Out> friend void debugView(const DagPathResultLite &r, Out &out) {
        out("acyclic", r.acyclic); out("paths", r.paths);}
};

// D: heads and sources in [0, n), any lng weights; R: minimum weight paths, maximum weight paths when longest
inline DagPathResultLite dagPathsLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources, bool longest) {
    ShortestPathResultLite out(int(g.size()), sources); auto order = dagOrderLite(g);
    if (order.size() != g.size()) { return {false, ShortestPathResultLite(int(g.size()))}; }
    for (int u : order) { if (out.reachable[u]) { for (auto [v, w] : g[u]) { out.relax(u, v, w, longest); }}}
    return {true, out};}

// T: O(n + m + k); M: O(n)
// D: heads and k sources in [0, n), any lng weights
inline DagPathResultLite dagShortestPathsLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    return dagPathsLite(g, sources, false);}

// T: O(n + m + k); M: O(n)
// D: heads and k sources in [0, n), any lng weights
inline DagPathResultLite dagLongestPathsFromLite(const vector<vector<pair<int, lng>>> &g, const vector<int> &sources) {
    return dagPathsLite(g, sources, true);}

// T: O(1); M: O(n)
// R: length = the weight of path, empty for n = 0; N: acyclic = false, length 0, path empty
struct DagLongestPathResultLite {
    bool acyclic = false;
    lll length = 0;
    vector<int> path;

    template<typename Out> friend void debugView(const DagLongestPathResultLite &r, Out &out) {
        out("acyclic", r.acyclic); out("length", r.length); out("path", r.path);}
};

// T: O(n + m); M: O(n)
// D: heads in [0, n), any lng weights; R: a maximum weight path from any start, of those to the smallest end
inline DagLongestPathResultLite dagLongestPathLite(const vector<vector<pair<int, lng>>> &g) {
    vector<int> sources(g.size()); iota(sources.begin(), sources.end(), 0);
    auto [acyclic, paths] = dagPathsLite(g, sources, true);
    if (!acyclic || g.empty()) { return {acyclic, 0, {}}; }
    int v = int(std::max_element(paths.dist.begin(), paths.dist.end()) - paths.dist.begin());
    return {true, paths.dist[v], paths.path(v)};}

// T: O(n + d * log(d + 1)); M: O(n + d)
// D: center, heads in [0, n), radius, weights >= 0, d = arcs out of the ball; R: {ball by distance, its lists}
inline pair<vector<int>, vector<vector<pair<int, lng>>>> egoGraphWeightedLite(const vector<vector<pair<int, lng>>> &g, int center,
                                                                              lll radius) {
    int n = int(g.size());
    assert(0 <= center && center < n);
    vector<lll> dist(n, -1); vector<int> id(n, -1), vertex;
    priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<>> ready;
    dist[center] = 0; ready.push({0, center});
    while (!ready.empty() && ready.top().first <= radius) {
        auto [d, u] = ready.top(); ready.pop();
        if (id[u] != -1) { continue; }
        id[u] = int(vertex.size()); vertex.push_back(u);
        for (auto [v, w] : g[u]) {
            assert(0 <= v && v < n);
            if (dist[v] == -1 || d + w < dist[v]) { dist[v] = d + w; ready.push({d + w, v}); }}}
    vector<vector<pair<int, lng>>> graph(vertex.size());
    for (int i = 0; i < int(vertex.size()); ++i) {
        for (auto [v, w] : g[vertex[i]]) { if (id[v] != -1) { graph[i].push_back({id[v], w}); }}}
    return {vertex, graph};}

// T: O(1); M: O(n + m)
// R: critical = the arcs {u, v} without slack, by u, then as listed; N: acyclic = false, the rest empty
struct CriticalPathResultLite {
    bool acyclic = false;
    lll length = 0;
    vector<lll> earliest, latest;
    vector<pair<int, int>> critical;

    template<typename Out> friend void debugView(const CriticalPathResultLite &r, Out &out) {
        out("acyclic", r.acyclic); out("length", r.length); out("earliest", r.earliest); out("latest", r.latest);
        out("critical", r.critical);}
};

// T: O(n + m); M: O(n + m)
// D: g directed, heads in [0, n), an arc = an activity of any lng duration w
inline CriticalPathResultLite criticalPathLite(const vector<vector<pair<int, lng>>> &g) {
    int n = int(g.size()); auto order = dagOrderLite(g);
    if (int(order.size()) != n) { return {}; }
    CriticalPathResultLite res{true, 0, vector<lll>(n), vector<lll>(n), {}};
    vector<char> seen(n);
    for (int u : order) {
        for (auto [v, w] : g[u]) {
            lll x = res.earliest[u] + w;
            if (!seen[v] || x > res.earliest[v]) { res.earliest[v] = x; seen[v] = true; }}}
    bool sink = false;
    for (int v = 0; v < n; ++v) {
        if (g[v].empty() && (!sink || res.earliest[v] > res.length)) { res.length = res.earliest[v]; sink = true; }}
    reverse(order.begin(), order.end());
    for (int u : order) {
        res.latest[u] = g[u].empty() ? res.length : res.latest[g[u][0].first] - g[u][0].second;
        for (auto [v, w] : g[u]) { res.latest[u] = min(res.latest[u], res.latest[v] - w); }}
    for (int u = 0; u < n; ++u) {
        for (auto [v, w] : g[u]) { if (res.earliest[u] + w == res.latest[v]) { res.critical.push_back({u, v}); }}}
    return res;}
