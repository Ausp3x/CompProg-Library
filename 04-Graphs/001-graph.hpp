#pragma once

#include "../01-Core/01-template.hpp"

// T: O(1); M: O(1)
struct GraphEdge {
    int u, v; lng w;
    friend ostream &operator<<(ostream &os, const GraphEdge &e) { return os << e.u << ' ' << e.v << ' ' << e.w; }
    template<typename Out> friend void debugView(const GraphEdge &e, Out &out) { out("u", e.u); out("v", e.v); out("w", e.w); }
};

// T: O(1); M: O(1)
struct GraphArc {
    // id = the edge; rev = the reciprocal arc, -1 when directed
    int from, to, id, rev; lng w;
    friend ostream &operator<<(ostream &os, const GraphArc &a) {
        return os << a.from << ' ' << a.to << ' ' << a.id << ' ' << a.rev << ' ' << a.w;}
    template<typename Out> friend void debugView(const GraphArc &a, Out &out) {
        out("from", a.from); out("to", a.to); out("id", a.id); out("rev", a.rev); out("w", a.w);}
};

namespace graph_detail {
    // D: key(e) in [0, k); E: es stably sorted by key
    template<typename F>
    void countingSort(vector<GraphEdge> &es, int k, F key) {
        vector<int> start(size_t(k) + 1);
        for (const auto &e : es) { ++start[key(e) + 1]; }
        if (es.empty() || start[key(es[0]) + 1] == int(es.size())) { return; } // guard
        for (int i = 0; i < k; ++i) { start[i + 1] += start[i]; }
        vector<GraphEdge> res(es.size());
        for (const auto &e : es) { res[start[key(e)]++] = e; }
        es = std::move(res);}

    // R: 0, 1, ..., n - 1
    inline vector<int> identity(int n) {
        vector<int> res(n); iota(res.begin(), res.end(), 0);
        return res;}

    // E: os gets each value or list on a line of its own, a list of lists or of edges on one line per item
    template<typename... A>
    ostream &writeLines(ostream &os, const A &...a) {
        int k = 0;
        auto line = [&](const auto &x) {
            os << (k++ ? "\n" : "");
            if constexpr (requires { x.size(); }) { for (int i = 0; i < int(x.size()); ++i) { os << (i ? " " : "") << x[i]; }}
            else { os << x; }};
        auto lines = [&](const auto &x) {
            if constexpr (requires { x[0].size(); } || requires { x[0].w; }) { for (const auto &y : x) { line(y); }}
            else { line(x); }};
        (lines(a), ...);
        return os;}

    // E: out gets per vertex the heads of its arcs, or (head, weight) when some weight is not 1
    template<typename G, typename Out>
    void viewAdjacency(const G &g, Out &out) {
        bool unit = std::ranges::all_of(g.edges, [](const GraphEdge &e) { return e.w == 1; });
        for (int u = 0; u < g.n; ++u) {
            string name = std::to_string(u);
            vector<int> to;
            vector<pair<int, lng>> res;
            for (int a : g[u]) { to.push_back(g.arcs[a].to); res.emplace_back(g.arcs[a].to, g.arcs[a].w); }
            if (unit) { out(name.c_str(), to); }
            else { out(name.c_str(), res); }}}
} // namespace graph_detail

// S: O(n); U: O(1) amortized; Q: O(1); M: O(n + m)
// D: N >= 0, arcs.size() <= INT_MAX
struct Graph {
    int n;
    bool directed;
    vector<GraphEdge> edges;
    // arcs[2 * i], arcs[2 * i + 1] = undirected edge i; arcs[i] = directed edge i; adj[u] = the arcs out of u as added
    vector<GraphArc> arcs;
    vector<vector<int>> adj;

    explicit Graph(int N = 0, bool directed = false) : n(N), directed(directed) {
        assert(n >= 0); adj.resize(n);}
    // T: O(n + m); M: O(n + m)
    // D: m lines u v, or u v w if weighted, u and v in [base, n + base), base in {0, 1}
    static Graph read(istream &in, int n, int m, bool directed = false, bool weighted = false, int base = 1) {
        assert(m >= 0 && (base == 0 || base == 1));
        Graph res(n, directed);
        for (int i = 0; i < m; ++i) {
            lng u = 0, v = 0, w = 1;
            bool ok = bool(in >> u >> v);
            if (weighted) { ok = bool(in >> w) && ok; }
            assert(ok && base <= u && u < lng(n) + base && base <= v && v < lng(n) + base);
            (void)ok; res.addEdge(int(u - base), int(v - base), w);}
        return res;}
    // T: O(n + m); M: O(n + m)
    // D: heads (int) or (head, weight) pairs in [0, n), an undirected edge in both lists, a loop twice in its own
    template<typename E>
    static Graph fromAdjacency(const vector<vector<E>> &adj, bool directed = false) {
        assert(adj.size() <= size_t(INT_MAX));
        Graph res(int(adj.size()), directed); vector<GraphEdge> es;
        for (int u = 0; u < res.n; ++u) {
            for (const E &e : adj[u]) {
                int v; lng w = 1;
                if constexpr (std::is_same_v<E, int>) { v = e; } else { std::tie(v, w) = e; }
                assert(0 <= v && v < res.n);
                if (directed) { res.addEdge(u, v, w); } else { es.push_back({u, v, w}); }}}
        if (directed) { return res; } // guard
        if constexpr (!std::is_same_v<E, int>) { // guard
            for (int s = 0; s < 64; s += 8) {
                graph_detail::countingSort(es, 256, [s](const GraphEdge &e) { return int((ulng(e.w) ^ ulng(1) << 63) >> s & 255); });}}
        graph_detail::countingSort(es, res.n, [](const GraphEdge &e) { return max(e.u, e.v); });
        graph_detail::countingSort(es, res.n, [](const GraphEdge &e) { return min(e.u, e.v); });
        auto key = [](const GraphEdge &e) { return tuple(min(e.u, e.v), max(e.u, e.v), e.w); };
        for (int i = 0, j = 0; i < int(es.size()); i = j) {
            auto [u, v, w] = key(es[i]); int forward = 0;
            for (j = i; j < int(es.size()) && key(es[j]) == key(es[i]); ++j) { forward += es[j].u <= es[j].v; }
            assert(u == v ? forward % 2 == 0 : 2 * forward == j - i);
            for (int k = u == v ? forward / 2 : forward; k > 0; --k) { res.addEdge(u, v, w); }}
        return res;}
    // T: O(n^2); M: O(n + m)
    // D: w square, symmetric if undirected; R: per nonzero entry (u <= v if undirected), row by row, an edge of that weight
    static Graph fromMatrix(const vector<vector<lng>> &w, bool directed = true) {
        assert(w.size() <= size_t(INT_MAX));
        Graph res(int(w.size()), directed);
        for (int u = 0; u < res.n; ++u) {
            assert(w[u].size() == w.size());
            for (int v = 0; v < u && !directed; ++v) { assert(w[u][v] == w[v][u]); }}
        for (int u = 0; u < res.n; ++u) {
            for (int v = directed ? 0 : u; v < res.n; ++v) {
                if (w[u][v]) { res.addEdge(u, v, w[u][v]); }}}
        return res;}

    const vector<int> &operator[](int u) const { assert(0 <= u && u < n); return adj[u]; }

    // R: the ID of the new edge
    int addEdge(int u, int v, lng w = 1) {
        assert(0 <= u && u < n && 0 <= v && v < n);
        assert(arcs.size() <= size_t(INT_MAX - (directed ? 1 : 2)));
        int id = int(edges.size()), a = int(arcs.size());
        edges.push_back({u, v, w});
        arcs.push_back({u, v, id, directed ? -1 : a + 1, w}); adj[u].push_back(a);
        if (!directed) { arcs.push_back({v, u, id, a, w}); adj[v].push_back(a + 1); }
        return id;}
    // T: O(k) amortized; M: O(1)
    // D: k = vs.size(); R: the ID of the first new edge
    int addPath(const vector<int> &vs, lng w = 1) {
        int res = int(edges.size());
        for (int i = 0; i + 1 < int(vs.size()); ++i) { addEdge(vs[i], vs[i + 1], w); }
        return res;}
    // T: O(k) amortized; M: O(1)
    // D: k = vs.size() > 0; R: the ID of the first new edge, a loop for k = 1
    int addCycle(const vector<int> &vs, lng w = 1) {
        assert(!vs.empty());
        int res = addPath(vs, w);
        if (!vs.empty()) { addEdge(vs.back(), vs[0], w); } // guard
        return res;}
    // T: O(k) amortized; M: O(1)
    // D: k = vs.size(); R: the ID of the first new edge
    int addStar(int center, const vector<int> &vs, lng w = 1) {
        int res = int(edges.size());
        for (int v : vs) { addEdge(center, v, w); }
        return res;}

    // T: O(n + m); M: O(n + m)
    // R: directed edges turned round, IDs kept
    Graph reverse() const {
        Graph res(n, directed);
        for (auto e : edges) { res.addEdge(directed ? e.v : e.u, directed ? e.u : e.v, e.w); }
        return res;}

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const Graph &g) { return graph_detail::writeLines(os, g.edges); }
    template<typename Out> friend void debugView(const Graph &g, Out &out) { graph_detail::viewAdjacency(g, out); }
};

// S: O(n + m); Q: O(1); M: O(n + m)
// R: a snapshot of g, independent of its later edges
struct CsrGraph {
    int n;
    bool directed;
    vector<GraphEdge> edges;
    vector<GraphArc> arcs;
    // offset[u] = where the arcs out of u start in adj, as added
    vector<int> offset, adj;

    explicit CsrGraph(const Graph &g) : n(g.n), directed(g.directed), edges(g.edges), arcs(g.arcs) {
        offset.resize(size_t(n) + 1);
        for (int u = 0; u < n; ++u) { offset[u + 1] = offset[u] + int(g[u].size()); }
        adj.reserve(arcs.size());
        for (int u = 0; u < n; ++u) { adj.insert(adj.end(), g[u].begin(), g[u].end()); }}

    // R: the arcs out of u as added, valid until this graph is assigned or destroyed
    std::span<const int> operator[](int u) const {
        assert(0 <= u && u < n);
        return std::span<const int>(adj).subspan(offset[u], offset[u + 1] - offset[u]);}

    // T: O(n + m); M: O(n + m)
    // R: as Graph::reverse
    CsrGraph reverse() const {
        Graph res(n, directed);
        for (auto e : edges) { res.addEdge(directed ? e.v : e.u, directed ? e.u : e.v, e.w); }
        return CsrGraph(res);}

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const CsrGraph &g) { return graph_detail::writeLines(os, g.edges); }
    template<typename Out> friend void debugView(const CsrGraph &g, Out &out) { graph_detail::viewAdjacency(g, out); }
};

// S: O(n^2 + m); Q: O(1); M: O(n^2 + m)
struct DenseGraph {
    Graph graph;
    bool maximum;
    // best[u][v] = the lightest arc u -> v, the heaviest if maximum, the earliest of equals, -1 if none
    vector<vector<int>> best;

    explicit DenseGraph(const Graph &g, bool maximum = false) : graph(g), maximum(maximum), best(g.n, vector<int>(g.n, -1)) {
        for (int a = 0; a < int(g.arcs.size()); ++a) {
            auto e = g.arcs[a]; int &b = best[e.from][e.to];
            if (b == -1 || (maximum ? e.w > g.arcs[b].w : e.w < g.arcs[b].w)) { b = a; }}}

    // T: O(n^2); M: O(1)
    friend ostream &operator<<(ostream &os, const DenseGraph &g) { return graph_detail::writeLines(os, g.best); }
    template<typename Out> friend void debugView(const DenseGraph &g, Out &out) {
        out("graph", g.graph); out("maximum", g.maximum); out("best", g.best);}
};

// T: O(1); M: O(n + m)
struct Subgraph {
    Graph graph;
    // vertex[i], edge[i] = the source of vertex i and of edge i
    vector<int> vertex, edge;

    // T: O(n + m); M: O(1)
    friend ostream &operator<<(ostream &os, const Subgraph &s) { return graph_detail::writeLines(os, s.graph.edges, s.vertex, s.edge); }
    template<typename Out> friend void debugView(const Subgraph &s, Out &out) {
        out("graph", s.graph); out("vertex", s.vertex); out("edge", s.edge);}
};

// T: O(n + m + out); M: O(m + out)
// R: vertex i is edge i, i -> j when i ends where j starts, undirected one edge per pair and shared end
template<typename G = Graph>
Graph lineGraph(const G &g) {
    Graph res(int(g.edges.size()), g.directed);
    if (g.directed) {
        for (int id = 0; id < res.n; ++id) {
            for (int a : g[g.edges[id].v]) { res.addEdge(id, g.arcs[a].id); }}
        return res;}
    vector<int> ids;
    for (int u = 0; u < g.n; ++u) {
        ids.clear();
        for (int a : g[u]) {
            if (g.arcs[a].to != u || a < g.arcs[a].rev) { ids.push_back(g.arcs[a].id); }}
        for (int i = 0; i < int(ids.size()); ++i) {
            for (int j = 0; j < i; ++j) { res.addEdge(ids[j], ids[i]); }}}
    return res;}

// T: O(n + k + d); M: O(n + k + d)
// D: vs distinct in [0, n), k = vs.size(), d = the sum of their degrees; R: vertex i is vs[i]
template<typename G = Graph>
Subgraph inducedSubgraph(const G &g, const vector<int> &vs) {
    vector<int> id(g.n, -1);
    for (int i = 0; i < int(vs.size()); ++i) {
        assert(0 <= vs[i] && vs[i] < g.n && id[vs[i]] == -1); id[vs[i]] = i;}
    Subgraph res{Graph(int(vs.size()), g.directed), vs, {}};
    for (int u : vs) {
        for (int a : g[u]) {
            auto e = g.arcs[a];
            if (id[e.to] != -1 && (g.directed || a < e.rev)) {
                res.graph.addEdge(id[u], id[e.to], e.w); res.edge.push_back(e.id);}}}
    return res;}

// T: O(n + k + m); M: O(k + m)
// D: n labels in [0, k); R: edge i joins the labels of the ends of edge i, loops kept
template<typename G = Graph>
Graph contract(const G &g, const vector<int> &label, int k) {
    assert(int(label.size()) == g.n && k >= 0);
    assert(std::ranges::all_of(label, [&](int x) { return 0 <= x && x < k; }));
    Graph res(k, g.directed);
    for (auto e : g.edges) { res.addEdge(label[e.u], label[e.v], e.w); }
    return res;}

// T: O(n + m); M: O(n + m)
// R: no loops, per pair of ends the edge of least (w, id), in ID order
template<typename G = Graph>
Subgraph simplify(const G &g) {
    vector<int> seen(g.n, -1), best(g.n);
    vector<char> keep(g.edges.size());
    for (int u = 0; u < g.n; ++u) {
        for (int a : g[u]) {
            auto e = g.arcs[a]; int v = e.to;
            if (v == u || (!g.directed && v < u)) { continue; } // guard
            if (seen[v] != u) { seen[v] = u; best[v] = e.id; }
            else if (pair(e.w, e.id) < pair(g.edges[best[v]].w, best[v])) { best[v] = e.id; }}
        for (int a : g[u]) {
            if (seen[g.arcs[a].to] == u) { keep[best[g.arcs[a].to]] = true; }}}
    Subgraph res{Graph(g.n, g.directed), graph_detail::identity(g.n), {}};
    for (int id = 0; id < int(g.edges.size()); ++id) {
        if (keep[id]) { res.graph.addEdge(g.edges[id].u, g.edges[id].v, g.edges[id].w); res.edge.push_back(id); }}
    return res;}

// T: O(n + m + k); M: O(n + m + k)
// D: ids distinct in [0, m), k = ids.size(); R: all n vertices, edge i is edge ids[i]
template<typename G = Graph>
Subgraph edgeSubgraph(const G &g, const vector<int> &ids) {
    vector<char> seen(g.edges.size());
    Subgraph res{Graph(g.n, g.directed), graph_detail::identity(g.n), ids};
    for (int id : ids) {
        assert(0 <= id && id < int(g.edges.size()) && !seen[id]); seen[id] = true;
        res.graph.addEdge(g.edges[id].u, g.edges[id].v, g.edges[id].w);}
    return res;}

// T: O(n^2 + m); M: O(n + out)
// R: an edge of weight 1 per pair of distinct vertices that g does not join, ordered by (u, v)
template<typename G = Graph>
Graph complementGraph(const G &g) {
    Graph res(g.n, g.directed);
    vector<int> seen(g.n, -1);
    for (int u = 0; u < g.n; ++u) {
        for (int a : g[u]) { seen[g.arcs[a].to] = u; }
        for (int v = g.directed ? 0 : u + 1; v < g.n; ++v) {
            if (v != u && seen[v] != u) { res.addEdge(u, v); }}}
    return res;}

// T: O(n + m); M: O(n + m)
// D: g.directed == h.directed, g.n + h.n <= INT_MAX; R: g, then h with its vertices shifted by g.n
template<typename G = Graph, typename H = Graph>
Graph disjointUnion(const G &g, const H &h) {
    assert(g.directed == h.directed && lng(g.n) + h.n <= INT_MAX);
    Graph res(g.n + h.n, g.directed);
    for (auto e : g.edges) { res.addEdge(e.u, e.v, e.w); }
    for (auto e : h.edges) { res.addEdge(g.n + e.u, g.n + e.v, e.w); }
    return res;}

namespace graph_detail {
    // D: g.directed == h.directed, g.n * h.n <= INT_MAX; R: no edges, vertex (u, x) is u * h.n + x
    template<typename G, typename H>
    Graph productBase(const G &g, const H &h) {
        assert(g.directed == h.directed && lng(g.n) * h.n <= INT_MAX);
        return Graph(g.n * h.n, g.directed);}

    // E: res gets the edges of h in each layer u
    template<typename G, typename H>
    void addLayers(Graph &res, const G &g, const H &h) {
        for (int u = 0; u < g.n; ++u) {
            for (auto f : h.edges) { res.addEdge(u * h.n + f.u, u * h.n + f.v, f.w); }}}

    // E: res gets each edge of g in every layer x, then the edges of addLayers
    template<typename G, typename H>
    void addCartesian(Graph &res, const G &g, const H &h) {
        for (auto e : g.edges) {
            for (int x = 0; x < h.n; ++x) { res.addEdge(e.u * h.n + x, e.v * h.n + x, e.w); }}
        addLayers(res, g, h);}

    // E: res gets (u, x) - (v, y) per edge pair, and (u, y) - (v, x) when undirected and neither is a loop
    template<typename G, typename H>
    void addTensor(Graph &res, const G &g, const H &h) {
        for (auto e : g.edges) {
            for (auto f : h.edges) {
                res.addEdge(e.u * h.n + f.u, e.v * h.n + f.v, e.w);
                if (!g.directed && e.u != e.v && f.u != f.v) { res.addEdge(e.u * h.n + f.v, e.v * h.n + f.u, e.w); }}}}
} // namespace graph_detail

// T: O(n + m + out); M: O(out)
// D: g.directed == h.directed, g.n * h.n <= INT_MAX; R: vertex (u, x) is u * h.n + x
template<typename G = Graph, typename H = Graph>
Graph cartesianProduct(const G &g, const H &h) {
    Graph res = graph_detail::productBase(g, h);
    graph_detail::addCartesian(res, g, h);
    return res;}

// T: O(m + out); M: O(out)
// D: g.directed == h.directed, g.n * h.n <= INT_MAX; R: vertex (u, x) is u * h.n + x, weights from g
template<typename G = Graph, typename H = Graph>
Graph tensorProduct(const G &g, const H &h) {
    Graph res = graph_detail::productBase(g, h);
    graph_detail::addTensor(res, g, h);
    return res;}

// T: O(n + m + out); M: O(out)
// D: g.directed == h.directed, g.n * h.n <= INT_MAX; R: cartesianProduct, then the edges of tensorProduct
template<typename G = Graph, typename H = Graph>
Graph strongProduct(const G &g, const H &h) {
    Graph res = graph_detail::productBase(g, h);
    graph_detail::addCartesian(res, g, h);
    graph_detail::addTensor(res, g, h);
    return res;}

// T: O(n + m + out); M: O(out)
// D: g.directed == h.directed, g.n * h.n <= INT_MAX; R: h per u, an edge of g joining all of two copies
template<typename G = Graph, typename H = Graph>
Graph lexicographicProduct(const G &g, const H &h) {
    Graph res = graph_detail::productBase(g, h);
    for (auto e : g.edges) {
        for (int x = 0; x < h.n; ++x) {
            for (int y = g.directed || e.u != e.v ? 0 : x; y < h.n; ++y) { res.addEdge(e.u * h.n + x, e.v * h.n + y, e.w); }}}
    graph_detail::addLayers(res, g, h);
    return res;}

// T: O(n * (n + m)); M: O(n + out)
// D: k >= 0; R: an edge of weight 1 per pair with 0 < hops(u, v) <= k, ordered by (u, v)
template<typename G = Graph>
Graph graphPower(const G &g, int k) {
    assert(k >= 0);
    Graph res(g.n, g.directed);
    vector<int> seen(g.n, -1), depth(g.n), queue;
    for (int s = 0; s < g.n; ++s) {
        seen[s] = s; depth[s] = 0; queue.assign(1, s);
        for (int i = 0; i < int(queue.size()) && depth[queue[i]] < k; ++i) {
            int u = queue[i];
            for (int a : g[u]) {
                int v = g.arcs[a].to;
                if (seen[v] != s) { seen[v] = s; depth[v] = depth[u] + 1; queue.push_back(v); }}}
        for (int v = g.directed ? 0 : s + 1; v < g.n; ++v) {
            if (v != s && seen[v] == s) { res.addEdge(s, v); }}}
    return res;}

// T: O(n + m); M: O(n)
// R: the number of arcs into each vertex, an undirected loop counted twice
template<typename G = Graph>
vector<int> inDegrees(const G &g) {
    vector<int> res(g.n);
    for (const auto &a : g.arcs) { ++res[a.to]; }
    return res;}

// T: O(deg(u)); M: O(1)
// D: deg(u) = g[u].size(); R: the least ID of an edge u -> v, in either direction if undirected; N: -1
template<typename G = Graph>
int edgeId(const G &g, int u, int v) {
    assert(0 <= u && u < g.n && 0 <= v && v < g.n);
    for (int a : g[u]) {
        if (g.arcs[a].to == v) { return g.arcs[a].id; }}
    return -1;}

// T: O(n + m + k); M: O(n + m)
// D: k = vs.size() + ids.size(); R: all n vertices, without the edges ids and those that touch vs
template<typename G = Graph>
Subgraph restrictedView(const G &g, const vector<int> &vs, const vector<int> &ids) {
    vector<char> hidden(g.n), dropped(g.edges.size());
    for (int v : vs) { assert(0 <= v && v < g.n); hidden[v] = true; }
    for (int id : ids) { assert(0 <= id && id < int(g.edges.size())); dropped[id] = true; }
    vector<int> keep;
    for (int id = 0; id < int(g.edges.size()); ++id) {
        if (!dropped[id] && !hidden[g.edges[id].u] && !hidden[g.edges[id].v]) { keep.push_back(id); }}
    return edgeSubgraph(g, keep);}

// T: O(n + m); M: O(n + m)
// R: the edges and IDs of g
template<typename G = Graph>
Graph toUndirected(const G &g) {
    Graph res(g.n, false);
    for (auto e : g.edges) { res.addEdge(e.u, e.v, e.w); }
    return res;}

// T: O(n + m); M: O(n + m)
// R: a directed g itself, else edge i as arcs 2 * i (u -> v) and 2 * i + 1 (v -> u)
template<typename G = Graph>
Graph toDirected(const G &g) {
    Graph res(g.n, true);
    for (auto e : g.edges) {
        res.addEdge(e.u, e.v, e.w);
        if (!g.directed) { res.addEdge(e.v, e.u, e.w); }}
    return res;}

// T: O(n + m + g.n * h.n); M: O(n + m + g.n * h.n)
// D: as disjointUnion; R: disjointUnion and an edge of weight 1 per u of g and x of h, both arcs if directed
template<typename G = Graph, typename H = Graph>
Graph graphJoin(const G &g, const H &h) {
    Graph res = disjointUnion(g, h);
    for (int u = 0; u < g.n; ++u) {
        for (int x = g.n; x < res.n; ++x) {
            res.addEdge(u, x);
            if (g.directed) { res.addEdge(x, u); }}}
    return res;}

namespace graph_detail {
    // D: g.n == h.n, g.directed == h.directed; R: which edges of g and of h match, the i-th of a pair of ends the i-th
    template<typename G, typename H>
    array<vector<char>, 2> matchEdges(const G &g, const H &h) {
        assert(g.n == h.n && g.directed == h.directed);
        vector<GraphEdge> es;
        auto add = [&](const auto &x, int side) {
            for (int id = 0; id < int(x.edges.size()); ++id) {
                auto [u, v, w] = x.edges[id];
                es.push_back({x.directed ? u : min(u, v), x.directed ? v : max(u, v), 2 * lng(id) + side});}};
        add(g, 0); add(h, 1);
        countingSort(es, g.n, [](const GraphEdge &e) { return e.v; });
        countingSort(es, g.n, [](const GraphEdge &e) { return e.u; });
        array<vector<char>, 2> res{vector<char>(g.edges.size()), vector<char>(h.edges.size())};
        for (int i = 0, j = 0; i < int(es.size()); i = j) {
            array<int, 2> count{}, rank{};
            for (j = i; j < int(es.size()) && es[j].u == es[i].u && es[j].v == es[i].v; ++j) { ++count[es[j].w & 1]; }
            for (int k = i; k < j; ++k) {
                int side = int(es[k].w & 1);
                res[side][es[k].w >> 1] = rank[side]++ < count[side ^ 1];}}
        return res;}

    // E: res gets the edges of g whose ID satisfies keep, in ID order
    template<typename G, typename P>
    void addEdgesIf(Graph &res, const G &g, P keep) {
        for (int id = 0; id < int(g.edges.size()); ++id) {
            if (keep(id)) { res.addEdge(g.edges[id].u, g.edges[id].v, g.edges[id].w); }}}
} // namespace graph_detail

// T: O(n + m); M: O(n + m)
// D: g.n == h.n, g.directed == h.directed; R: per pair of ends the larger multiplicity, g before the rest of h
template<typename G = Graph, typename H = Graph>
Graph graphUnion(const G &g, const H &h) {
    auto [mg, mh] = graph_detail::matchEdges(g, h);
    Graph res(g.n, g.directed);
    graph_detail::addEdgesIf(res, g, [](int) { return true; });
    graph_detail::addEdgesIf(res, h, [&](int id) { return !mh[id]; });
    return res;}

// T: O(n + m); M: O(n + m)
// D: g.n == h.n, g.directed == h.directed; R: per pair of ends the smaller multiplicity, the first edges of g
template<typename G = Graph, typename H = Graph>
Graph graphIntersection(const G &g, const H &h) {
    auto [mg, mh] = graph_detail::matchEdges(g, h);
    Graph res(g.n, g.directed);
    graph_detail::addEdgesIf(res, g, [&](int id) { return bool(mg[id]); });
    return res;}

// T: O(n + m); M: O(n + m)
// D: g.n == h.n, g.directed == h.directed; R: per pair of ends the last edges of g beyond those of h
template<typename G = Graph, typename H = Graph>
Graph graphDifference(const G &g, const H &h) {
    auto [mg, mh] = graph_detail::matchEdges(g, h);
    Graph res(g.n, g.directed);
    graph_detail::addEdgesIf(res, g, [&](int id) { return !mg[id]; });
    return res;}

// T: O(n + m); M: O(n + m)
// D: g.n == h.n, g.directed == h.directed; R: the edges of graphDifference(g, h), then of graphDifference(h, g)
template<typename G = Graph, typename H = Graph>
Graph graphSymmetricDifference(const G &g, const H &h) {
    auto [mg, mh] = graph_detail::matchEdges(g, h);
    Graph res(g.n, g.directed);
    graph_detail::addEdgesIf(res, g, [&](int id) { return !mg[id]; });
    graph_detail::addEdgesIf(res, h, [&](int id) { return !mh[id]; });
    return res;}

// T: O(out); M: O(out)
// D: g.directed == h.directed, g.n * h.n <= INT_MAX, root in [0, h.n); R: h per u, g on their roots
template<typename G = Graph, typename H = Graph>
Graph rootedProduct(const G &g, const H &h, int root) {
    assert(0 <= root && root < h.n);
    Graph res = graph_detail::productBase(g, h);
    for (auto e : g.edges) { res.addEdge(e.u * h.n + root, e.v * h.n + root, e.w); }
    graph_detail::addLayers(res, g, h);
    return res;}

// T: O(out); M: O(out)
// D: g.directed == h.directed, g.n * (h.n + 1) <= INT_MAX; R: g, then per u a copy of h joined to u by weight 1
template<typename G = Graph, typename H = Graph>
Graph coronaProduct(const G &g, const H &h) {
    assert(g.directed == h.directed && lng(g.n) * (h.n + 1) <= INT_MAX);
    Graph res(g.n * (h.n + 1), g.directed);
    for (auto e : g.edges) { res.addEdge(e.u, e.v, e.w); }
    for (int u = 0; u < g.n; ++u) {
        int base = g.n + u * h.n;
        for (auto f : h.edges) { res.addEdge(base + f.u, base + f.v, f.w); }
        for (int x = base; x < base + h.n; ++x) {
            res.addEdge(u, x);
            if (g.directed) { res.addEdge(x, u); }}}
    return res;}

// T: O(g.n^2 * h.n^2 + g.n^2 + h.n^2 + m); M: O(g.n^2 + h.n^2 + out)
// D: undirected, g.n * h.n <= INT_MAX; R: (u, x) - (v, y) iff u != v, x != y and both or neither of uv, xy joined
template<typename G = Graph, typename H = Graph>
Graph modularProduct(const G &g, const H &h) {
    assert(!g.directed);
    Graph res = graph_detail::productBase(g, h);
    auto matrix = [](const auto &x) {
        vector<vector<char>> res(x.n, vector<char>(x.n));
        for (auto e : x.edges) { res[e.u][e.v] = res[e.v][e.u] = true; }
        return res;};
    auto a = matrix(g), b = matrix(h);
    for (int p = 0; p < res.n; ++p) {
        for (int q = p + 1; q < res.n; ++q) {
            int u = p / h.n, x = p % h.n, v = q / h.n, y = q % h.n;
            if (u != v && x != y && a[u][v] == b[x][y]) { res.addEdge(p, q); }}}
    return res;}

// T: O(n + m); M: O(n + m)
// D: undirected, 2 * n + 1 <= INT_MAX; R: g, a copy n + v of each vertex v and the apex 2 * n
template<typename G = Graph>
Graph mycielskian(const G &g) {
    assert(!g.directed && 2 * lng(g.n) + 1 <= INT_MAX);
    Graph res(2 * g.n + 1, false);
    for (auto e : g.edges) { res.addEdge(e.u, e.v, e.w); }
    for (auto e : g.edges) { res.addEdge(g.n + e.u, e.v, e.w); res.addEdge(e.u, g.n + e.v, e.w); }
    for (int v = 0; v < g.n; ++v) { res.addEdge(g.n + v, 2 * g.n); }
    return res;}

// T: O(n + m); M: O(n + m)
// D: n + m <= INT_MAX; R: edge i as edges 2 * i to vertex n + i (weight w) and 2 * i + 1 from it (weight 0)
template<typename G = Graph>
Graph subdivideEdges(const G &g) {
    assert(lng(g.n) + lng(g.edges.size()) <= INT_MAX);
    Graph res(g.n + int(g.edges.size()), g.directed);
    for (int id = 0; id < int(g.edges.size()); ++id) {
        res.addEdge(g.edges[id].u, g.n + id, g.edges[id].w); res.addEdge(g.n + id, g.edges[id].v, 0);}
    return res;}
