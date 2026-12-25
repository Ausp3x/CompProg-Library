#pragma once
#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"
#include "002-traversal.hpp"
#include "../02-Data Structures/001-dsu.hpp"

// T: O(1); M: O(n + m)
struct LowlinkResult {
    // tin[u] = the discovery time
    vector<int> tin;
    // low[u] = the least of tin[u] and each tin a back edge of u's subtree reaches; parent_arc[u] = -1 at roots
    vector<int> low, parent_arc, roots, bridges;
    // component[u] = the 2-edge-connected component; edge_block[e] = the block; orientation[e] = an arc of e
    vector<int> component, edge_block, orientation;
    // cut_components[u] = the number of components of g without u
    vector<int> cut_components;
    vector<bool> is_bridge, is_art;
    // components[c] = the vertices of component c; block_edges[b] = {} at an isolated vertex, one edge at a loop or bridge
    vector<vector<int>> components, block_edges, block_vertices;

    // T: O(n + m); M: O(1)
    friend ostream &operator<<(ostream &os, const LowlinkResult &r) {
        return graph_detail::writeLines(os, r.tin, r.low, r.parent_arc, r.roots, r.bridges, r.component, r.edge_block, r.orientation,
                                        r.cut_components, r.is_bridge, r.is_art, r.components, r.block_edges, r.block_vertices);}
    template<typename Out> friend void debugView(const LowlinkResult &r, Out &out) {
        out("tin", r.tin); out("low", r.low); out("parent_arc", r.parent_arc); out("roots", r.roots); out("bridges", r.bridges);
        out("component", r.component); out("edge_block", r.edge_block); out("orientation", r.orientation);
        out("cut_components", r.cut_components); out("is_bridge", r.is_bridge); out("is_art", r.is_art);
        out("components", r.components); out("block_edges", r.block_edges); out("block_vertices", r.block_vertices);}
};

// T: O(n + m); M: O(n + m)
// D: undirected g
template<typename G = Graph>
LowlinkResult lowlink(const G &g) {
    assert(!g.directed);
    LowlinkResult out; int n = g.n, m = int(g.edges.size()), timer = 0;
    out.tin.assign(n, -1); out.low.resize(n); out.parent_arc.assign(n, -1);
    out.is_art.assign(n, false); out.is_bridge.assign(m, false);
    out.edge_block.assign(m, -1); out.orientation.assign(m, -1);
    vector<int> pos(n), cuts(n), path, edges, marked(n, -1);
    auto block = [&](int last) {
        assert(out.block_edges.size() < size_t(INT_MAX));
        int b = int(out.block_edges.size()); out.block_edges.emplace_back(); out.block_vertices.emplace_back();
        for (int e = -1; e != last;) {
            e = edges.back(); edges.pop_back(); out.edge_block[e] = b; out.block_edges.back().push_back(e);
            for (int v : {g.edges[e].u, g.edges[e].v}) {
                if (marked[v] != b) { marked[v] = b; out.block_vertices.back().push_back(v); }}}};
    for (int s = 0; s < n; ++s) {
        if (out.tin[s] != -1) { continue; }
        out.roots.push_back(s); out.tin[s] = out.low[s] = timer++; path.push_back(s);
        if (g[s].empty()) {
            assert(out.block_edges.size() < size_t(INT_MAX));
            out.block_edges.emplace_back(); out.block_vertices.push_back({s});}
        while (!path.empty()) {
            int u = path.back(), p = out.parent_arc[u];
            if (pos[u] == int(g[u].size())) {
                path.pop_back();
                if (p == -1) { continue; }
                int v = g.arcs[p].from, e = g.arcs[p].id;
                out.low[v] = min(out.low[v], out.low[u]);
                if (out.low[u] > out.tin[v]) { out.is_bridge[e] = true; out.bridges.push_back(e); }
                if (out.low[u] >= out.tin[v]) { ++cuts[v]; block(e); }
                continue;}
            int a = g[u][pos[u]++], v = g.arcs[a].to, e = g.arcs[a].id;
            if (p != -1 && a == g.arcs[p].rev) { continue; }
            if (u == v) {
                if (out.orientation[e] == -1) { out.orientation[e] = a; edges.push_back(e); block(e); }
                continue;}
            if (out.tin[v] == -1) {
                out.orientation[e] = a; edges.push_back(e);
                out.parent_arc[v] = a; out.tin[v] = out.low[v] = timer++; path.push_back(v);}
            else if (out.tin[v] < out.tin[u]) {
                out.orientation[e] = a; edges.push_back(e); out.low[u] = min(out.low[u], out.tin[v]);}}}
    int c = int(out.roots.size()); out.cut_components.resize(n);
    for (int u = 0; u < n; ++u) {
        bool root = out.parent_arc[u] == -1;
        out.is_art[u] = cuts[u] > root; out.cut_components[u] = c - root + cuts[u];}
    out.component.assign(n, -1);
    for (int s = 0; s < n; ++s) {
        if (out.component[s] != -1) { continue; }
        out.component[s] = int(out.components.size()); out.components.push_back({s});
        auto &group = out.components.back();
        for (int i = 0; i < int(group.size()); ++i) {
            for (int a : g[group[i]]) {
                int v = g.arcs[a].to;
                if (!out.is_bridge[g.arcs[a].id] && out.component[v] == -1) {
                    out.component[v] = out.component[s]; group.push_back(v);}}}}
    return out;}

// T: O(1); M: O(n + m)
struct StrongOrientationResult {
    // ok = whether the orientation is strongly connected
    bool ok = true;
    // count = the number of SCCs; bridge = a bridge, -1 if none
    int count = 0, bridge = -1;
    // disconnected = two vertices of different components, {-1, -1} if none
    pair<int, int> disconnected = {-1, -1};
    // arcs[e] = the arc that orients edge e; component[u] = the SCC of u
    vector<int> arcs, component;
    vector<vector<int>> groups;

    // T: O(n + m); M: O(1)
    friend ostream &operator<<(ostream &os, const StrongOrientationResult &r) {
        return graph_detail::writeLines(os, r.ok, r.count, r.bridge, array{r.disconnected.first, r.disconnected.second},
                                        r.arcs, r.component, r.groups);}
    template<typename Out> friend void debugView(const StrongOrientationResult &r, Out &out) {
        out("ok", r.ok); out("count", r.count); out("bridge", r.bridge); out("disconnected", r.disconnected);
        out("arcs", r.arcs); out("component", r.component); out("groups", r.groups);}
};

// T: O(n + m); M: O(n + m)
// D: undirected g; R: an orientation with the fewest SCCs
template<typename G = Graph>
StrongOrientationResult strongOrientation(const G &g) {
    auto low = lowlink(g); StrongOrientationResult out;
    if (!low.bridges.empty()) { out.ok = false; out.bridge = low.bridges[0]; }
    if (low.roots.size() > 1) { out.ok = false; out.disconnected = {low.roots[0], low.roots[1]}; }
    out.count = int(low.components.size()); out.arcs = std::move(low.orientation);
    out.component = std::move(low.component); out.groups = std::move(low.components);
    return out;}

// S: O(n); U: O(alpha(n)) amortized; Q: O(n); M: O(n)
// D: alpha = the inverse Ackermann function; R: bridges() = the indices, from 0, of the bridges so far, increasing
struct BridgesStreaming {
    int n, count = 0;
    // first = a spanning forest of the stream; second = one of the edges first rejects
    DSU first, second;
    // kept[i] = {u, v, index} of an edge in one of the forests
    vector<array<int, 3>> kept;

    explicit BridgesStreaming(int N) : n(N), first(N), second(N) {}

    int add(int u, int v) {
        assert(0 <= u && u < n && 0 <= v && v < n && count < INT_MAX);
        if (first.uniteSets(u, v) || second.uniteSets(u, v)) { kept.push_back({u, v, count}); }
        return count++;}
    vector<int> bridges() const {
        int k = int(kept.size()), timer = 0;
        vector<int> start(n + 1), adj(2 * k), tin(n, -1), low(n), up(n), res;
        vector<uint8_t> bridge(k);
        for (auto [u, v, i] : kept) { ++start[u]; ++start[v]; }
        for (int u = 0; u < n; ++u) { start[u + 1] += start[u]; }
        for (int e = k; e--;) { adj[--start[kept[e][0]]] = e; adj[--start[kept[e][1]]] = e; }
        vector<int> pos(start.begin(), start.end() - 1);
        for (int r = 0; r < n; ++r) {
            if (tin[r] != -1) { continue; }
            tin[r] = low[r] = timer++; up[r] = -1;
            for (int u = r; u != -1;) {
                if (pos[u] < start[u + 1]) {
                    int e = adj[pos[u]++], v = kept[e][0] ^ kept[e][1] ^ u;
                    if (e == up[u]) { continue; }
                    if (tin[v] == -1) { tin[v] = low[v] = timer++; up[v] = e; u = v; }
                    else { low[u] = min(low[u], tin[v]); }}
                else if (int e = up[u]; e == -1) { u = -1; }
                else {
                    int p = kept[e][0] ^ kept[e][1] ^ u;
                    low[p] = min(low[p], low[u]); bridge[e] = low[u] > tin[p]; u = p;}}}
        for (int e = 0; e < k; ++e) { if (bridge[e]) { res.push_back(kept[e][2]); }}
        return res;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const BridgesStreaming &b) { return graph_detail::writeLines(os, b.kept); }
    template<typename Out> friend void debugView(const BridgesStreaming &b, Out &out) { out("count", b.count); out("kept", b.kept); }
};

// T: O(n + m); M: O(n + m)
// D: undirected g; R: whether all out-degrees are even, else one per component of odd m is odd; E: arcs[e] orients e
template<typename G = Graph>
bool evenOutdegreeOrientation(const G &g, vector<int> &arcs) {
    assert(!g.directed);
    int m = int(g.edges.size()); auto forest = dfsForest(g);
    vector<uint8_t> odd(g.n), tree(m);
    for (int a : forest.parent_arc) { if (a != -1) { tree[g.arcs[a].id] = 1; }}
    arcs.assign(m, -1);
    for (int a = 0; a < int(g.arcs.size()); ++a) {
        int e = g.arcs[a].id;
        if (!tree[e] && arcs[e] == -1) { arcs[e] = a; odd[g.arcs[a].from] ^= 1; }}
    for (int i = g.n - 1; i >= 0; --i) {
        int v = forest.order[i], a = forest.parent_arc[v];
        if (a == -1) { continue; }
        if (odd[v] && g.arcs[a].rev != -1) { a = g.arcs[a].rev; }
        arcs[g.arcs[a].id] = a; odd[g.arcs[a].from] ^= 1;}
    return std::find(odd.begin(), odd.end(), 1) == odd.end();}

// T: O(n + m * sqrt(m) + b * (n + m) * log(n + m)), O(n + m * sqrt(m) + b * (n + m)) for unit weights; M: O(n + m)
// D: undirected g, w >= 0 if weighted, b searched pairs; R: {e, span} per e = {u, v} in no triangle; N: span = -1
template<typename G = Graph>
vector<pair<int, lll>> localBridges(const G &g, bool weighted = false) {
    assert(!g.directed);
    int n = g.n, m = int(g.edges.size()); auto low = lowlink(g);
    for (int e = 0; weighted && e < m; ++e) { assert(g.edges[e].w >= 0); }
    vector<int> mark(n, -1), scanned(n, -1); vector<uint8_t> tri(m), hit(n);
    auto rank = [&](int u) { return pair(g[u].size(), u); };
    for (int x = 0; x < n; ++x) {
        for (int a : g[x]) { mark[g.arcs[a].to] = x; }
        for (int a : g[x]) {
            int y = g.arcs[a].to;
            if (rank(y) >= rank(x)) { continue; }
            if (scanned[y] != x) {
                scanned[y] = x; hit[y] = 0;
                for (int b : g[y]) {
                    int z = g.arcs[b].to;
                    if (z != x && z != y && mark[z] == x) { hit[y] = 1; break; }}}
            tri[g.arcs[a].id] = hit[y];}}
    vector<lll> dist(n, -1), span(m, -2); vector<int> seen, copies; vector<uint8_t> done(n);
    auto reach = [&](int v, lll d) {
        if (dist[v] != -1 && dist[v] <= d) { return false; }
        if (dist[v] == -1) { seen.push_back(v); }
        dist[v] = d; return true;};
    vector<pair<int, lll>> res;
    for (int e = 0; e < m; ++e) {
        int s = g.edges[e].u, t = g.edges[e].v;
        if (s == t || tri[e]) { continue; }
        if (low.is_bridge[e]) { span[e] = -1; }
        if (span[e] == -2) {
            int x = g[s].size() <= g[t].size() ? s : t; copies.clear();
            for (int a : g[x]) { if (g.arcs[a].to == s + t - x) { copies.push_back(g.arcs[a].id); }}
            reach(s, 0);
            if (weighted) {
                priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<>> pq; pq.push({0, s});
                while (!pq.empty()) {
                    auto [d, u] = pq.top(); pq.pop();
                    if (u == t) { break; }
                    if (done[u]) { continue; }
                    done[u] = 1;
                    for (int a : g[u]) {
                        const auto &arc = g.arcs[a];
                        if ((u != s || arc.to != t) && !done[arc.to] && reach(arc.to, d + arc.w)) { pq.push({dist[arc.to], arc.to}); }}}}
            else if (copies.size() == 1) {
                for (int i = 0; i < int(seen.size()) && dist[t] == -1; ++i) {
                    int u = seen[i];
                    for (int a : g[u]) { if (u != s || g.arcs[a].to != t) { reach(g.arcs[a].to, dist[u] + 1); }}}}
            lll lo = -1, hi = -1, d = dist[t];
            for (int c : copies) {
                lll w = weighted ? g.edges[c].w : 1;
                if (lo == -1 || w < lo) { hi = lo; lo = w; }
                else if (hi == -1 || w < hi) { hi = w; }}
            for (int c : copies) {
                lll other = (weighted ? g.edges[c].w : 1) == lo ? hi : lo;
                span[c] = d == -1 ? other : other == -1 ? d : min(d, other);}
            for (int v : seen) { dist[v] = -1; done[v] = 0; }
            seen.clear();}
        res.push_back({e, span[e]});}
    return res;}

// T: O(1); M: O(m)
struct ReachabilityOrientationResult {
    // ok = whether an orientation exists; arcs[e] = the arc that orients edge e
    bool ok = true;
    vector<int> arcs;
    // forced[e] = whether every orientation that serves the pairs has arcs[e]
    vector<bool> forced;

    // T: O(m); M: O(1)
    friend ostream &operator<<(ostream &os, const ReachabilityOrientationResult &r) {
        return graph_detail::writeLines(os, r.ok, r.arcs, r.forced);}
    template<typename Out> friend void debugView(const ReachabilityOrientationResult &r, Out &out) {
        out("ok", r.ok); out("arcs", r.arcs); out("forced", r.forced);}
};

// T: O(n + m + q); M: O(n + m)
// D: undirected g, q pairs in [0, n); R: an orientation with a path x -> y per pair (x, y); N: ok = false, the rest {}
template<typename G = Graph>
ReachabilityOrientationResult reachabilityOrientation(const G &g, const vector<pair<int, int>> &pairs) {
    auto low = lowlink(g); int n = g.n;
    ReachabilityOrientationResult out{true, std::move(low.orientation), vector<bool>(g.edges.size())};
    vector<int> order(n), size(n, 1), least[2], most[2];
    for (int u = 0; u < n; ++u) { order[low.tin[u]] = u; }
    for (int d : {0, 1}) { least[d].assign(n, n); most[d].assign(n, -1); }
    for (auto [x, y] : pairs) {
        assert(0 <= x && x < n && 0 <= y && y < n);
        int t[2] = {low.tin[x], low.tin[y]};
        for (int d : {0, 1}) {
            least[d][t[d]] = min(least[d][t[d]], t[!d]); most[d][t[d]] = max(most[d][t[d]], t[!d]);}}
    for (int i = n - 1; i >= 0; --i) {
        int a = low.parent_arc[order[i]];
        bool up = least[0][i] < i || most[0][i] >= i + size[i], down = least[1][i] < i || most[1][i] >= i + size[i];
        if (a == -1 ? up || down : up && down && low.is_bridge[g.arcs[a].id]) { return {false, {}, {}}; }
        if (a == -1) { continue; }
        int e = g.arcs[a].id, p = low.tin[g.arcs[a].from];
        if (low.is_bridge[e]) {
            out.forced[e] = up || down;
            if (up) { out.arcs[e] = g.arcs[a].rev; }}
        size[p] += size[i];
        for (int d : {0, 1}) { least[d][p] = min(least[d][p], least[d][i]); most[d][p] = max(most[d][p], most[d][i]); }}
    return out;}

// T: O(n + m); M: O(n + m)
// D: undirected g; R: {r, arcs}, r = the most vertices an orientation lets every vertex reach, itself included
template<typename G = Graph>
pair<int, vector<int>> maxMinReachOrientation(const G &g) {
    auto low = lowlink(g); int res = g.n;
    vector<int> arcs = std::move(low.orientation);
    for (int e : low.bridges) { arcs[e] = g.arcs[arcs[e]].rev; }
    auto size = [&](int u) { return int(low.components[low.component[u]].size()); };
    for (const auto &group : connectedComponents(g).groups) {
        int t = *std::max_element(group.begin(), group.end(), [&](int u, int v) { return size(u) < size(v); });
        res = min(res, size(t));
        for (int a = low.parent_arc[t]; a != -1; a = low.parent_arc[g.arcs[a].from]) { arcs[g.arcs[a].id] = a; }}
    return {res, arcs};}

// T: O(n + m); M: O(n + m)
// D: undirected g, e one-way u -> v if fixed[e]; R: whether g is strongly connected; E: arcs[e] = -1 on bridges alone
template<typename G = Graph>
bool mixedStrongOrientation(const G &g, const vector<bool> &fixed, vector<int> &arcs) {
    assert(!g.directed && fixed.size() == g.edges.size());
    int n = g.n, m = int(g.edges.size());
    vector<int> res(m, -1);
    for (int e = 0; e < m; ++e) { if (fixed[e]) { res[e] = 2 * e; }}
    for (bool flip : {false, true}) {
        vector<int> tin(n, -1), low(n), pos(n), via(n, -1), path;
        int timer = 0;
        if (n) { tin[0] = timer++; path.push_back(0); }
        while (!path.empty()) {
            int u = path.back(), p = via[u];
            if (pos[u] == int(g[u].size())) {
                path.pop_back();
                if (p == -1) { continue; }
                int e = g.arcs[p].id, v = g.arcs[p].from;
                if (low[u] < tin[u]) { res[e] = flip ? g.arcs[p].rev : p; }
                else if (res[e] != -1) { return false; }
                low[v] = min(low[v], low[u]);
                continue;}
            int a = g[u][pos[u]++], e = g.arcs[a].id, v = g.arcs[a].to, b = flip ? g.arcs[a].rev : a;
            if ((p != -1 && a == g.arcs[p].rev) || (res[e] != -1 && res[e] != b)) { continue; }
            if (tin[v] == -1) { via[v] = a; tin[v] = low[v] = timer++; path.push_back(v); }
            else { res[e] = b; low[u] = min(low[u], tin[v]); }}
        if (timer < n) { return false; }}
    arcs = std::move(res);
    return true;}

namespace lowlink_detail {
    using Ends = vector<pair<int, int>>;

    // D: s in [0, n), c > 0; R: {t, degree of t}, t last in a maximum adjacency order from s; E: index = edge ranks
    inline pair<int, int> adjacencyOrder(int n, const Ends &es, int s, int c, vector<int> &index) {
        int m = int(es.size()), last = s;
        vector<int> start(n + 1), adj(2 * size_t(m)), rank(n);
        for (auto [a, b] : es) { ++start[a]; ++start[b]; }
        for (int u = 0; u < n; ++u) { start[u + 1] += start[u]; }
        for (int i = 0; i < m; ++i) { adj[--start[es[i].first]] = i; adj[--start[es[i].second]] = i; }
        vector<vector<int>> bucket(c + 1); bucket[0] = graph_detail::identity(n); bucket[c].push_back(s);
        vector<uint8_t> done(n); index.assign(m, 0);
        for (int top = c; top >= 0;) {
            if (bucket[top].empty()) { --top; continue; }
            int u = bucket[top].back(); bucket[top].pop_back();
            if (done[u]) { continue; }
            done[u] = 1; last = u;
            for (int i = start[u]; i < start[u + 1]; ++i) {
                int e = adj[i], v = es[e].first ^ es[e].second ^ u;
                if (done[v]) { continue; }
                index[e] = ++rank[v];
                if (rank[v] <= c) { bucket[rank[v]].push_back(v); top = max(top, rank[v]); }}}
        return {last, rank[last]};}

    // D: n > 1, c > 0, z = -1 or of degree below c; R: a side without z of a cut below c edges but the one around z; N: {}
    inline vector<int> smallCut(int n, Ends es, int z, int c) {
        vector<int> label = graph_detail::identity(n), index;
        for (int k = n, s = max(z, 0); k > 1;) {
            auto [t, degree] = adjacencyOrder(k, es, s, c, index);
            if (degree < c) {
                vector<int> side;
                for (int u = 0; u < n; ++u) { if (label[u] == t) { side.push_back(u); }}
                return k == 2 && z != -1 ? vector<int>{} : side;}
            DSU dsu(k); vector<int> id(k, -1);
            for (int i = 0; i < int(es.size()); ++i) { if (index[i] >= c) { dsu.uniteSets(es[i].first, es[i].second); }}
            k = 0;
            for (int &u : label) {
                int r = dsu.findSet(u);
                if (id[r] == -1) { id[r] = k++; }
                u = id[r];}
            s = label[max(z, 0)];
            Ends next;
            for (auto [a, b] : es) {
                a = id[dsu.findSet(a)]; b = id[dsu.findSet(b)];
                if (a != b) { next.push_back({a, b}); }}
            es = std::move(next);}
        return {};}
} // namespace lowlink_detail

// T: O(n^3 * k^3 + n * m); M: O(n * k + m)
// D: undirected g, k >= 0; R: whether g is 2k-edge-connected; E: arcs orients g, k disjoint paths u -> v for all u, v
template<typename G = Graph>
bool kArcConnectedOrientation(const G &g, int k, vector<int> &arcs) {
    assert(!g.directed && k >= 0);
    int n = g.n, m = int(g.edges.size());
    if (n > 1 && k > m) { return false; }
    int c = n > 1 && k > 0 ? 2 * k : 0;
    lowlink_detail::Ends ends, es;
    vector<int> live, index;
    vector<array<int, 4>> parts;
    for (const auto &e : g.edges) {
        if (e.u != e.v) { live.push_back(int(ends.size())); es.push_back({e.u, e.v}); }
        ends.push_back({e.u, e.v});}
    if (c && !lowlink_detail::smallCut(n, es, -1, c).empty()) { return false; }
    for (int z = n - 1; c && z > 0; --z) {
        es.clear();
        for (int e : live) { es.push_back(ends[e]); }
        int t = lowlink_detail::adjacencyOrder(z + 1, es, 0, c, index).first;
        vector<int> rest, at;
        for (int i = 0; i < int(live.size()); ++i) {
            if (index[i] > c) { continue; }
            auto &[a, b] = ends[live[i]];
            for (int *x : {&a, &b}) { *x = *x == t ? z : *x == z ? t : *x; }
            (a == z || b == z ? at : rest).push_back(live[i]);}
        auto other = [&](int e) { return ends[e].first ^ ends[e].second ^ z; };
        while (!at.empty()) {
            int e = at.back(), u = other(e); at.pop_back();
            vector<uint8_t> bad(z + 1);
            for (int i = int(at.size()); i--;) {
                int f = at[i], v = other(f);
                if (bad[v]) { continue; }
                es.clear();
                for (int x : rest) { es.push_back(ends[x]); }
                for (int x : at) { if (x != f) { es.push_back(ends[x]); }}
                if (u != v) { es.push_back({u, v}); }
                auto cut = lowlink_detail::smallCut(z + 1, es, z, c);
                for (int x : cut) { bad[x] = 1; }
                if (!cut.empty()) { continue; }
                parts.push_back({e, ends[e].first == z, f, ends[f].second == z});
                if (u != v) { rest.push_back(int(ends.size())); }
                ends.push_back({u, v}); at.erase(at.begin() + i);
                break;}}
        live = std::move(rest);}
    vector<int> back(ends.size());
    for (int i = int(parts.size()); i--;) {
        auto [e, x, f, y] = parts[i];
        back[e] = back[m + i] ^ x; back[f] = back[m + i] ^ y;}
    arcs.resize(m);
    for (int e = 0; e < m; ++e) { arcs[e] = 2 * e + back[e]; }
    return true;}
