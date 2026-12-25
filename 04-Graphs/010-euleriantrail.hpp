#pragma once
#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"
#include "004-dsu.hpp"

// T: O(1); M: O(m)
struct EulerTrailResult {
    bool exists = true;
    // vertices[i] = the tail of arcs[i], an arc of edges[i] to vertices[i + 1]
    vector<int> vertices, edges, arcs;

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const EulerTrailResult &r) {
        return graph_detail::writeLines(os, r.exists, r.vertices, r.edges, r.arcs);}
    template<typename Out> friend void debugView(const EulerTrailResult &r, Out &out) {
        out("exists", r.exists); out("vertices", r.vertices); out("edges", r.edges); out("arcs", r.arcs);}
};

namespace eulerian_detail {
    // R: the arcs out of each vertex by increasing head, {} unless lexicographic
    template<typename G>
    vector<vector<int>> sortedArcs(const G &g, bool lexicographic) {
        vector<vector<int>> res(lexicographic ? g.n : 0);
        for (int u = 0; u < int(res.size()); ++u) {
            res[u].assign(g[u].begin(), g[u].end());
            std::stable_sort(res[u].begin(), res[u].end(), [&](int a, int b) { return g.arcs[a].to < g.arcs[b].to; });}
        return res;}

    // D: a trail of all edges s reaches starts at s; R: that trail; E: next and used pass its arcs and edges
    template<typename G>
    EulerTrailResult hierholzer(const G &g, int s, const vector<vector<int>> &sorted, vector<int> &next, vector<uint8_t> &used) {
        auto arc = [&](int u, int i) { return sorted.empty() ? g[u][i] : sorted[u][i]; };
        vector<pair<int, int>> path{{s, -1}}; EulerTrailResult out;
        while (!path.empty()) {
            auto [u, incoming] = path.back(); int &i = next[u];
            while (i < int(g[u].size()) && used[g.arcs[arc(u, i)].id]) { ++i; }
            if (i == int(g[u].size())) {
                out.vertices.push_back(u);
                if (incoming != -1) { out.arcs.push_back(incoming); }
                path.pop_back();}
            else {
                int a = arc(u, i++); used[g.arcs[a].id] = true; path.emplace_back(g.arcs[a].to, a);}}
        reverse(out.vertices.begin(), out.vertices.end()); reverse(out.arcs.begin(), out.arcs.end());
        out.edges.reserve(out.arcs.size());
        for (int a : out.arcs) { out.edges.push_back(g.arcs[a].id); }
        return out;}
} // namespace eulerian_detail

// T: O(n + m), O(n + m * log(m + 1)) for lexicographic; M: O(n + m)
// D: start = -1 for the least valid; R: a trail of all edges, the least vertices if lexicographic; N: exists = false
template<typename G = Graph>
EulerTrailResult eulerianTrail(const G &g, int start = -1, bool lexicographic = false) {
    assert(-1 <= start && start < g.n);
    if (!g.n) { return {}; }
    if (g.edges.empty()) { return {true, {start == -1 ? 0 : start}, {}, {}}; }
    vector<int> degree(g.n); int first = -1, count = 0;
    if (g.directed) {
        for (const auto &e : g.edges) { ++degree[e.u]; --degree[e.v]; }
        int last = -1;
        for (int u = 0; u < g.n; ++u) {
            if (degree[u] == 1 && first == -1) { first = u; }
            else if (degree[u] == -1 && last == -1) { last = u; }
            else if (degree[u]) { return {false, {}, {}, {}}; }}
        if (start != -1 && first != -1 && start != first) { return {false, {}, {}, {}}; }}
    else {
        for (int u = 0; u < g.n; ++u) {
            degree[u] = int(g[u].size());
            if (degree[u] & 1) { if (first == -1) { first = u; } ++count; }}
        if (count != 0 && count != 2) { return {false, {}, {}, {}}; }
        if (start != -1 && count && !(degree[start] & 1)) { return {false, {}, {}, {}}; }}
    if (start == -1) {
        start = first;
        if (start == -1) { start = 0; while (g[start].empty()) { ++start; }}}
    if (g[start].empty()) { return {false, {}, {}, {}}; }
    vector<int> next(g.n); vector<uint8_t> used(g.edges.size());
    auto out = eulerian_detail::hierholzer(g, start, eulerian_detail::sortedArcs(g, lexicographic), next, used);
    if (out.arcs.size() != g.edges.size()) { return {false, {}, {}, {}}; }
    return out;}

// T: O(n + m); M: O(n + m)
// D: undirected g; R: an arc per edge, abs(in - out) = degree mod 2 at every vertex
template<typename G = Graph>
vector<int> eulerianOrientation(const G &g) {
    assert(!g.directed);
    vector<int> arcs(g.edges.size(), -1), next(g.n), degree(g.n);
    for (int u = 0; u < g.n; ++u) { degree[u] = int(g[u].size()); }
    for (bool odd : {true, false}) {
        for (int s = 0; s < g.n; ++s) {
            if (odd && degree[s] % 2 == 0) { continue; }
            for (int u = s; next[u] < int(g[u].size());) {
                int a = g[u][next[u]++], e = g.arcs[a].id;
                if (arcs[e] == -1) { arcs[e] = a; --degree[u]; u = g.arcs[a].to; --degree[u]; }}}}
    return arcs;}

// T: O(n + m * alpha(n)), O(n + m * (alpha(n) + log(m + 1))) for lexicographic; M: O(n + m)
// D: alpha = the inverse Ackermann function; R: eulerianTrail per component with edges, by increasing least vertex
template<typename G = Graph>
vector<EulerTrailResult> eulerianTrails(const G &g, bool lexicographic = false) {
    auto dsu = graphComponents(g);
    vector<int> degree(g.n), odd(g.n), start(g.n, -1), least, next(g.n);
    vector<uint8_t> used(g.edges.size()), seen(g.n);
    if (g.directed) { for (const auto &e : g.edges) { ++degree[e.u]; --degree[e.v]; }}
    else { for (int u = 0; u < g.n; ++u) { degree[u] = int(g[u].size() % 2); }}
    for (int u = 0; u < g.n; ++u) {
        if (g[u].empty() && !degree[u]) { continue; }
        int r = dsu.findSet(u);
        if (!seen[r]) { seen[r] = 1; least.push_back(u); }
        odd[r] += abs(degree[u]);
        if (degree[u] > 0 && start[r] == -1) { start[r] = u; }}
    auto sorted = eulerian_detail::sortedArcs(g, lexicographic);
    vector<EulerTrailResult> res;
    for (int u : least) {
        int r = dsu.findSet(u);
        if (odd[r] > 2) { res.push_back({false, {}, {}, {}}); }
        else { res.push_back(eulerian_detail::hierholzer(g, start[r] == -1 ? u : start[r], sorted, next, used)); }}
    return res;}

// T: O(n + m * alpha(n)); M: O(n + m)
// D: undirected g, alpha = the inverse Ackermann function; R: the fewest trails that use every edge once
template<typename G = Graph>
vector<EulerTrailResult> minimumTrailDecomposition(const G &g) {
    assert(!g.directed);
    int m = int(g.edges.size()); auto dsu = graphComponents(g); Graph h(g.n);
    vector<int> ends(g.n), open(g.n, -1);
    for (const auto &e : g.edges) { h.addEdge(e.u, e.v); }
    for (int u = 0; u < g.n; ++u) {
        if (h[u].size() % 2 == 0) { continue; }
        int r = dsu.findSet(u);
        if (ends[r] < 2) { ++ends[r]; }
        else if (open[r] == -1) { open[r] = u; }
        else { h.addEdge(open[r], u); open[r] = -1; }}
    vector<EulerTrailResult> res;
    for (const auto &t : eulerianTrails(h)) {
        res.push_back({true, {t.vertices[0]}, {}, {}});
        for (int i = 0; i < int(t.edges.size()); ++i) {
            if (t.edges[i] >= m) { res.push_back({true, {t.vertices[i + 1]}, {}, {}}); continue; }
            auto &x = res.back();
            x.vertices.push_back(t.vertices[i + 1]); x.edges.push_back(t.edges[i]); x.arcs.push_back(t.arcs[i]);}}
    return res;}

// T: O(n + m * alpha(n)); M: O(n + m)
// D: undirected g, start = -1 for any, alpha = the inverse Ackermann function; R: fewest new edges for an Euler circuit
template<typename G = Graph>
vector<pair<int, int>> eulerianAugmentation(const G &g, int start = -1) {
    assert(!g.directed && -1 <= start && start < g.n);
    auto dsu = graphComponents(g);
    vector<vector<int>> ends(g.n);
    vector<int> least(g.n, -1), roots, all;
    for (int u = 0; u < g.n && !g.edges.empty(); ++u) {
        if (g[u].empty() && u != start) { continue; }
        int r = dsu.findSet(u);
        if (least[r] == -1) { least[r] = u; roots.push_back(r); }
        if (g[u].size() % 2) { ends[r].push_back(u); }}
    for (int r : roots) {
        if (ends[r].empty() && roots.size() > 1) { ends[r] = {least[r], least[r]}; }
        all.insert(all.end(), ends[r].begin(), ends[r].end());}
    vector<pair<int, int>> res;
    for (int i = 1; i < int(all.size()); i += 2) { res.push_back({all[i], all[(i + 1) % all.size()]}); }
    return res;}
