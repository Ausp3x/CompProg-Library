#pragma once

#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"

// T: O(1); M: O(n)
// R: arcs[i] = an arc vertices[i] -> vertices[i + 1], back to vertices[0], no vertex twice before; N: both empty
struct CycleWitness {
    vector<int> vertices, arcs;

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const CycleWitness &c) { return graph_detail::writeLines(os, c.vertices, c.arcs); }
    template<typename Out> friend void debugView(const CycleWitness &c, Out &out) { out("vertices", c.vertices); out("arcs", c.arcs); }
};

// T: O(n); M: O(n)
// D: n >= 0
struct TraversalResult {
    // parent[v], parent_arc[v] = the tree edge into v, -1 without one; depth[v], root[v] = -1 where v is unreached
    vector<int> order, parent, parent_arc, depth, root, postorder;
    CycleWitness cycle;

    explicit TraversalResult(int n) {
        assert(n >= 0);
        parent.assign(n, -1); parent_arc.assign(n, -1);
        depth.assign(n, -1); root.assign(n, -1);}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const TraversalResult &t) {
        return graph_detail::writeLines(os, t.order, t.parent, t.parent_arc, t.depth, t.root, t.postorder, t.cycle);}
    template<typename Out> friend void debugView(const TraversalResult &t, Out &out) {
        out("order", t.order); out("parent", t.parent); out("parent_arc", t.parent_arc); out("depth", t.depth);
        out("root", t.root); out("postorder", t.postorder); out("cycle", t.cycle);}
};

namespace traversal_detail {
    // D: a closes a cycle with tree arcs; R: the tree path from the common ancestor to a.from, a, the path back
    template<typename G = Graph>
    CycleWitness treeCycle(const G &g, const vector<int> &parent_arc, const vector<int> &depth, int a) {
        int u = g.arcs[a].from, v = g.arcs[a].to;
        vector<int> left, right;
        while (u != v) {
            if (depth[u] >= depth[v]) {
                int b = parent_arc[u]; left.push_back(b); u = g.arcs[b].from;}
            else {
                int b = parent_arc[v]; right.push_back(g.arcs[b].rev); v = g.arcs[b].from;}}
        reverse(left.begin(), left.end()); left.push_back(a);
        left.insert(left.end(), right.begin(), right.end());
        CycleWitness out; out.arcs = std::move(left);
        out.vertices.push_back(g.arcs[out.arcs[0]].from);
        for (int b : out.arcs) { out.vertices.push_back(g.arcs[b].to); }
        return out;}
} // namespace traversal_detail

// T: O(n + m + k); M: O(n)
// D: sources in [0, n), k = sources.size(); R: the order of a FIFO queue, postorder and cycle empty
template<typename G = Graph>
TraversalResult bfs(const G &g, const vector<int> &sources) {
    TraversalResult out(g.n);
    for (int s : sources) {
        assert(0 <= s && s < g.n);
        if (out.depth[s] != -1) { continue; }
        out.depth[s] = 0; out.root[s] = s; out.order.push_back(s);}
    for (int i = 0; i < int(out.order.size()); ++i) {
        int u = out.order[i];
        for (int a : g[u]) {
            int v = g.arcs[a].to;
            if (out.depth[v] != -1) { continue; }
            out.parent[v] = u; out.parent_arc[v] = a;
            out.depth[v] = out.depth[u] + 1; out.root[v] = out.root[u];
            out.order.push_back(v);}}
    return out;}

// T: O(n + m + k); M: O(n)
// D: sources in [0, n), k = sources.size(); R: the recursive orders, cycle = the first one closed, if any
template<typename G = Graph>
TraversalResult dfs(const G &g, const vector<int> &sources) {
    TraversalResult out(g.n);
    vector<int> pos(g.n), path; vector<uint8_t> state(g.n);
    for (int s : sources) {
        assert(0 <= s && s < g.n);
        if (state[s]) { continue; }
        out.depth[s] = 0; out.root[s] = s;
        state[s] = 1; path.push_back(s); out.order.push_back(s);
        while (!path.empty()) {
            int u = path.back(), next = -1;
            int skip = out.parent_arc[u] == -1 ? -1 : g.arcs[out.parent_arc[u]].rev;
            const auto &adj = g[u];
            while (next == -1 && pos[u] < int(adj.size())) {
                int a = adj[pos[u]++], v = g.arcs[a].to;
                if (a == skip) { continue; }
                if (!state[v]) {
                    out.parent[v] = u; out.parent_arc[v] = a;
                    out.depth[v] = out.depth[u] + 1; out.root[v] = out.root[u];
                    state[v] = 1; path.push_back(v); out.order.push_back(v); next = v;}
                else if (state[v] == 1 && out.cycle.arcs.empty()) {
                    out.cycle = traversal_detail::treeCycle(g, out.parent_arc, out.depth, a);}}
            if (next == -1) {
                state[u] = 2; out.postorder.push_back(u); path.pop_back();}}}
    return out;}

// T: O(n + m); M: O(n)
// R: dfs from every vertex in order, cycle = a cycle of g, if any
template<typename G = Graph>
TraversalResult dfsForest(const G &g) {
    vector<int> sources(g.n); iota(sources.begin(), sources.end(), 0);
    return dfs(g, sources);}

// T: O(1); M: O(n)
struct ComponentsResult {
    int count = 0;
    // id[v] = the component of v, by increasing least vertex; groups[i] = the vertices of component i
    vector<int> id;
    vector<vector<int>> groups;

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const ComponentsResult &c) { return graph_detail::writeLines(os, c.count, c.id, c.groups); }
    template<typename Out> friend void debugView(const ComponentsResult &c, Out &out) {
        out("count", c.count); out("id", c.id); out("groups", c.groups);}
};

// T: O(n + m); M: O(n)
// D: undirected g
template<typename G = Graph>
ComponentsResult connectedComponents(const G &g) {
    assert(!g.directed);
    ComponentsResult out; out.id.assign(g.n, -1);
    for (int s = 0; s < g.n; ++s) {
        if (out.id[s] != -1) { continue; }
        out.groups.push_back({s}); out.id[s] = out.count++;
        auto &group = out.groups.back();
        for (int i = 0; i < int(group.size()); ++i) {
            for (int a : g[group[i]]) {
                int v = g.arcs[a].to;
                if (out.id[v] == -1) { out.id[v] = out.id[s]; group.push_back(v); }}}}
    return out;}

// T: O(1); M: O(n)
// R: color = a coloring in {0, 1}; N: ok = false, color partial (-1 unvisited), cycle = an odd cycle
struct BipartiteResult {
    bool ok = true;
    vector<int> color;
    CycleWitness cycle;

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const BipartiteResult &b) { return graph_detail::writeLines(os, b.ok, b.color, b.cycle); }
    template<typename Out> friend void debugView(const BipartiteResult &b, Out &out) {
        out("ok", b.ok); out("color", b.color); out("cycle", b.cycle);}
};

// T: O(n + m); M: O(n)
// D: undirected g
template<typename G = Graph>
BipartiteResult bipartiteCheck(const G &g) {
    assert(!g.directed);
    BipartiteResult out; out.color.assign(g.n, -1);
    vector<int> parent_arc(g.n, -1), depth(g.n), queue;
    for (int s = 0; s < g.n; ++s) {
        if (out.color[s] != -1) { continue; }
        out.color[s] = 0; queue.clear(); queue.push_back(s);
        for (int i = 0; i < int(queue.size()); ++i) {
            int u = queue[i];
            for (int a : g[u]) {
                int v = g.arcs[a].to;
                if (out.color[v] == -1) {
                    out.color[v] = out.color[u] ^ 1; parent_arc[v] = a;
                    depth[v] = depth[u] + 1; queue.push_back(v);}
                else if (out.color[v] == out.color[u]) {
                    out.ok = false; out.cycle = traversal_detail::treeCycle(g, parent_arc, depth, a);
                    return out;}}}}
    return out;}

enum class ArcKind { None = -1, Tree, Back, Forward, Cross };

// T: O(n + m); M: O(n + m)
// D: t = dfs or dfsForest of g; R: a kind per arc, both arcs of an undirected tree edge Tree, a loop Back
template<typename G = Graph>
vector<ArcKind> classifyArcs(const G &g, const TraversalResult &t) {
    assert(int(t.parent_arc.size()) == g.n && t.order.size() == t.postorder.size());
    vector<int> pre(g.n, -1), post(g.n);
    for (int i = 0; i < int(t.order.size()); ++i) { pre[t.order[i]] = i; post[t.postorder[i]] = i; }
    auto ancestor = [&](int u, int v) { return pre[u] <= pre[v] && post[v] <= post[u]; };
    vector<ArcKind> res(g.arcs.size(), ArcKind::None);
    for (int a = 0; a < int(g.arcs.size()); ++a) {
        auto e = g.arcs[a];
        if (pre[e.from] == -1) { continue; }
        if (t.parent_arc[e.to] == a || (e.rev != -1 && t.parent_arc[e.from] == e.rev)) { res[a] = ArcKind::Tree; }
        else if (ancestor(e.to, e.from)) { res[a] = ArcKind::Back; }
        else if (ancestor(e.from, e.to)) { res[a] = ArcKind::Forward; }
        else { res[a] = ArcKind::Cross; }}
    return res;}

enum class BfsArcKind { None = -1, Tree, Level, Forward, Reverse };

// T: O(m); M: O(m)
// D: t = bfs of g; R: a kind per arc, both arcs of an undirected tree edge Tree, a loop Level
template<typename G = Graph>
vector<BfsArcKind> classifyBfsArcs(const G &g, const TraversalResult &t) {
    assert(int(t.depth.size()) == g.n && t.postorder.empty());
    vector<BfsArcKind> res(g.arcs.size(), BfsArcKind::None);
    for (int a = 0; a < int(g.arcs.size()); ++a) {
        auto e = g.arcs[a]; int du = t.depth[e.from], dv = t.depth[e.to];
        if (du == -1) { continue; }
        if (t.parent_arc[e.to] == a || (e.rev != -1 && t.parent_arc[e.from] == e.rev)) { res[a] = BfsArcKind::Tree; }
        else if (dv == du) { res[a] = BfsArcKind::Level; }
        else if (dv > du) { res[a] = BfsArcKind::Forward; }
        else { res[a] = BfsArcKind::Reverse; }}
    return res;}

// T: O(n + d); M: O(n + d)
// D: radius >= 0, d = the degree sum of the vertices kept; R: induced on the vertices within radius hops, in BFS order
template<typename G = Graph>
Subgraph egoGraph(const G &g, int center, int radius) {
    assert(0 <= center && center < g.n && radius >= 0);
    vector<int> depth(g.n, -1), vs{center};
    depth[center] = 0;
    for (int i = 0; i < int(vs.size()); ++i) {
        int u = vs[i];
        if (depth[u] == radius) { continue; }
        for (int a : g[u]) {
            int v = g.arcs[a].to;
            if (depth[v] == -1) { depth[v] = depth[u] + 1; vs.push_back(v); }}}
    return inducedSubgraph(g, vs);}
