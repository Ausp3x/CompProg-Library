#include "../../04-Graphs/009-bridges_articulation.hpp"
#include "../../04-Graphs/009-bridges_articulation_lite.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20260927;
    string mode = "full", context;
    lng checks = 0, cases = 0;
    void check(bool ok, const string &operation) {
        ++checks;
        if (!ok) { throw std::runtime_error(context + " operation=" + operation + " expected=true actual=false"); }}
    string show(const Graph &g) {
        std::ostringstream out; out << "n=" << g.n << " edges=";
        for (auto e : g.edges) { out << '(' << e.u << ',' << e.v << ',' << e.w << ')'; }
        return out.str();}
    vector<int> components(const Graph &g, int vertex = -1, int edge = -1, const vector<bool> &removed = {}) {
        vector<int> id(g.n, -1); int count = 0;
        for (int s = 0; s < g.n; ++s) {
            if (s == vertex || id[s] != -1) { continue; }
            vector<int> queue{s}; id[s] = count++;
            for (int i = 0; i < int(queue.size()); ++i) {
                int u = queue[i];
                for (int e = 0; e < int(g.edges.size()); ++e) {
                    if (e == edge || (!removed.empty() && removed[e])) { continue; }
                    auto [a, b, w] = g.edges[e];
                    if (b == u) { swap(a, b); }
                    if (a == u && b != vertex && id[b] == -1) { id[b] = id[s]; queue.push_back(b); }}}}
        return id;}
    int count(const vector<int> &id) { return id.empty() ? 0 : *std::max_element(id.begin(), id.end()) + 1; }
    using Block = pair<vector<int>, vector<int>>;
    vector<Block> blocks(const Graph &g) {
        vector<int> adj(g.n);
        for (auto e : g.edges) { if (e.u != e.v) { adj[e.u] |= 1 << e.v; adj[e.v] |= 1 << e.u; }}
        auto connected = [&](int mask) {
            if (!mask) { return true; }
            int reached = mask & -mask, old;
            do {
                old = reached;
                for (int u = 0; u < g.n; ++u) { if ((reached >> u) & 1) { reached |= adj[u] & mask; }}} while (old != reached);
            return reached == mask;};
        vector<int> valid;
        for (int mask = (1 << g.n) - 1; mask; --mask) {
            if (std::popcount(uint(mask)) < 2 || !connected(mask)) { continue; }
            bool ok = true;
            for (int u = 0; u < g.n; ++u) {
                if (((mask >> u) & 1) && !connected(mask ^ (1 << u))) { ok = false; }}
            if (ok) { valid.push_back(mask); }}
        vector<Block> out;
        for (int mask : valid) {
            bool maximal = true;
            for (int other : valid) { if (other != mask && (other & mask) == mask) { maximal = false; break; }}
            if (!maximal) { continue; }
            Block b;
            for (int u = 0; u < g.n; ++u) { if ((mask >> u) & 1) { b.second.push_back(u); }}
            for (int e = 0; e < int(g.edges.size()); ++e) {
                auto [u, v, w] = g.edges[e];
                if (u != v && ((mask >> u) & 1) && ((mask >> v) & 1)) { b.first.push_back(e); }}
            out.push_back(std::move(b));}
        for (int e = 0; e < int(g.edges.size()); ++e) {
            auto [u, v, w] = g.edges[e]; if (u == v) { out.push_back({{e}, {u}}); }}
        for (int u = 0; u < g.n; ++u) { if (g[u].empty()) { out.push_back({{}, {u}}); }}
        sort(out.begin(), out.end()); return out;}
    void partition(const vector<int> &id, const vector<vector<int>> &groups, const vector<int> &expected, const string &name) {
        check(id == expected, name + " ID minimum vertex contract"); vector<int> seen(id.size());
        check(int(groups.size()) == count(expected), name + " count");
        for (int c = 0; c < int(groups.size()); ++c) {
            check(!groups[c].empty(), name + " nonempty");
            for (int u : groups[c]) { check(0 <= u && u < int(id.size()) && id[u] == c && !seen[u]++, name + " membership"); }}
        for (int x : seen) { check(x == 1, name + " vertex coverage"); }}
    template<typename G>
    void result(const G &g, const LowlinkResult &out, const vector<int> &connected,
                const vector<bool> &bridge, const vector<bool> &art, const vector<int> &cut, const vector<int> &component,
                const vector<Block> &expected) {
        int n = g.n, m = int(g.edges.size());
        check(out.is_bridge == bridge, "edge deletion bridge oracle"); check(out.is_art == art, "vertex deletion articulation oracle");
        check(out.cut_components == cut, "vertex deletion component count oracle");
        check(int(out.tin.size()) == n && int(out.low.size()) == n && int(out.parent_arc.size()) == n, "DFS array sizes");
        vector<int> sorted = out.tin; sort(sorted.begin(), sorted.end());
        for (int u = 0; u < n; ++u) { check(sorted[u] == u, "discovery permutation"); }
        vector<int> roots, minimum(count(connected), n), present(m);
        for (int u = 0; u < n; ++u) { minimum[connected[u]] = min(minimum[connected[u]], u); }
        for (int e : out.bridges) { check(0 <= e && e < m && bridge[e] && !present[e]++, "bridge ID witness"); }
        for (int e = 0; e < m; ++e) { check(present[e] == int(bridge[e]), "bridge list coverage"); }
        vector<vector<bool>> descendant(n, vector<bool>(n));
        for (int u = 0; u < n; ++u) {
            int a = out.parent_arc[u];
            if (a == -1) { roots.push_back(u); }
            else { check(0 <= a && a < int(g.arcs.size()) && g.arcs[a].to == u && out.tin[g.arcs[a].from] < out.tin[u], "parent arc/root"); }
            int v = u;
            for (int length = 0; v != -1; ++length) {
                check(length < n, "acyclic parent forest"); descendant[v][u] = true;
                int p = out.parent_arc[v]; v = p == -1 ? -1 : g.arcs[p].from;}}
        check(roots == minimum && out.roots == minimum, "component roots minimum vertex order");
        for (int u = 0; u < n; ++u) {
            int low = out.tin[u];
            for (int a = 0; a < int(g.arcs.size()); ++a) {
                auto e = g.arcs[a];
                if (!descendant[u][e.from] || out.tin[e.to] >= out.tin[e.from]) { continue; }
                if (out.parent_arc[e.from] != -1 && g.arcs[out.parent_arc[e.from]].id == e.id) { continue; }
                low = min(low, out.tin[e.to]);}
            check(out.low[u] == low, "lowlink subtree/backedge definition");}
        partition(out.component, out.components, component, "edge components");
        check(out.edge_block.size() == size_t(m) && out.block_edges.size() == out.block_vertices.size(), "block array dimensions");
        vector<Block> actual; fill(present.begin(), present.end(), 0);
        for (int b = 0; b < int(out.block_edges.size()); ++b) {
            auto es = out.block_edges[b], vs = out.block_vertices[b];
            for (int e : es) { check(0 <= e && e < m && !present[e]++ && out.edge_block[e] == b, "block edge partition/index"); }
            sort(es.begin(), es.end()); sort(vs.begin(), vs.end());
            check(std::adjacent_find(vs.begin(), vs.end()) == vs.end(), "block unique vertices");
            actual.push_back({es, vs});}
        sort(actual.begin(), actual.end()); check(actual == expected, "maximal vertex-subset deletion oracle including loops/dyads/isolates");
        for (int seen : present) { check(seen == 1, "block edge coverage"); }
        auto orientation = strongOrientation(g);
        check(orientation.arcs == out.orientation, "orientation consistency");
        check(orientation.ok == (count(connected) <= 1 && out.bridges.empty()), "Robbins existence");
        check(orientation.count == count(connected) + int(out.bridges.size()), "minimum possible SCC count");
        partition(orientation.component, orientation.groups, component, "orientation SCCs");
        check((orientation.bridge == -1) == out.bridges.empty(), "bridge obstruction absence");
        if (orientation.bridge != -1) { check(bridge[orientation.bridge], "bridge obstruction witness"); }
        auto [u, v] = orientation.disconnected;
        if (count(connected) <= 1) { check(u == -1 && v == -1, "disconnected witness absent"); }
        else { check(0 <= u && u < n && 0 <= v && v < n && connected[u] != connected[v], "disconnected roots witness"); }
        vector<vector<bool>> reach(n, vector<bool>(n));
        for (int i = 0; i < n; ++i) { reach[i][i] = true; }
        check(int(orientation.arcs.size()) == m, "one orientation per edge");
        for (int e = 0; e < m; ++e) {
            int a = orientation.arcs[e];
            check(0 <= a && a < int(g.arcs.size()) && g.arcs[a].id == e, "orientation input arc ID");
            reach[g.arcs[a].from][g.arcs[a].to] = true;}
        for (int k = 0; k < n; ++k) { for (int i = 0; i < n; ++i) { for (int j = 0; j < n; ++j) {
            reach[i][j] = reach[i][j] || (reach[i][k] && reach[k][j]);}}}
        for (int i = 0; i < n; ++i) { for (int j = 0; j < n; ++j) {
            check((reach[i][j] && reach[j][i]) == (component[i] == component[j]), "orientation closure SCC oracle");}}}
    // Bridge edge IDs as sorted endpoint pairs.
    set<pair<int, int>> pairsOf(const Graph &g, const vector<int> &bridges) {
        set<pair<int, int>> res;
        for (int e : bridges) { res.insert(std::minmax(g.edges[e].u, g.edges[e].v)); }
        return res;}
    // A DFS order alone fixes the forest: a vertex's parent is its latest earlier-discovered neighbor.
    void reconstructedDfs(const Graph &g, const vector<int> &tin, const vector<int> &low, const string &name) {
        int n = g.n, m = int(g.edges.size());
        check(int(tin.size()) == n && int(low.size()) == n, name + " diagnostic sizes");
        vector<int> sorted = tin; sort(sorted.begin(), sorted.end());
        for (int u = 0; u < n; ++u) { check(sorted[u] == u, name + " tin permutation"); }
        vector<int> parent(n, -1), tree(n, -1);
        for (int e = 0; e < m; ++e) {
            auto [u, v, w] = g.edges[e];
            if (u == v) { continue; }
            if (tin[u] > tin[v]) { swap(u, v); }
            if (parent[v] == -1 || tin[u] > tin[parent[v]]) { parent[v] = u; tree[v] = e; }}
        auto ancestor = [&](int a, int b) {
            for (; b != -1; b = parent[b]) { if (b == a) { return true; }}
            return false;};
        for (int u = 0; u < n; ++u) {
            int want = tin[u];
            for (int e = 0; e < m; ++e) {
                auto [x, y, w] = g.edges[e];
                if (x == y) { continue; }
                if (tin[x] < tin[y]) { swap(x, y); }
                check(ancestor(y, x), name + " nontree edges join ancestor and descendant");
                if (e != tree[x] && ancestor(u, x)) { want = min(want, tin[y]); }}
            check(low[u] == want, name + " low against reconstructed DFS forest");}}
    // Deletion oracle on an edge list: f is a bridge iff its endpoints separate once f alone is removed.
    vector<bool> deletionBridges(int n, const vector<pair<int, int>> &es) {
        int m = int(es.size()); vector<bool> res(m); vector<int> root(n);
        auto find = [&](int u) {
            while (root[u] != u) { root[u] = root[root[u]]; u = root[u]; }
            return u;};
        for (int f = 0; f < m; ++f) {
            std::iota(root.begin(), root.end(), 0);
            for (int e = 0; e < m; ++e) { if (e != f) { root[find(es[e].first)] = find(es[e].second); }}
            res[f] = find(es[f].first) != find(es[f].second);}
        return res;}
    // Tester-side iterative Tarjan skipping only the entering edge ID; validated against deletionBridges in every small case.
    vector<bool> tarjanBridges(int n, const vector<pair<int, int>> &es) {
        int m = int(es.size()), timer = 0; vector<int> start(n + 2), adj(2 * size_t(m));
        for (auto [u, v] : es) { ++start[u + 2]; ++start[v + 2]; }
        for (int u = 0; u < n; ++u) { start[u + 2] += start[u + 1]; }
        for (int e = 0; e < m; ++e) { adj[start[es[e].first + 1]++] = e; adj[start[es[e].second + 1]++] = e; }
        vector<int> tin(n, -1), low(n), via(n, -1), stack, pos(start.begin(), start.begin() + n); vector<bool> bridge(m);
        for (int s = 0; s < n; ++s) {
            if (tin[s] != -1) { continue; }
            tin[s] = low[s] = timer++; stack.push_back(s);
            while (!stack.empty()) {
                int u = stack.back();
                if (pos[u] < start[u + 1]) {
                    int e = adj[pos[u]++];
                    if (e == via[u]) { continue; }
                    int v = es[e].first ^ es[e].second ^ u;
                    if (tin[v] == -1) { via[v] = e; tin[v] = low[v] = timer++; stack.push_back(v); }
                    else { low[u] = min(low[u], tin[v]); }
                    continue;}
                stack.pop_back();
                if (via[u] == -1) { continue; }
                int p = stack.back(); low[p] = min(low[p], low[u]);
                if (low[u] > tin[p]) { bridge[via[u]] = true; }}}
        return bridge;}
    vector<int> indices(const vector<bool> &flags) {
        vector<int> res;
        for (int i = 0; i < int(flags.size()); ++i) { if (flags[i]) { res.push_back(i); }}
        return res;}
    // Every prefix of the stream against the deletion oracle; the final answer against the graph's own deletion oracle.
    void streaming(const Graph &g, const vector<bool> &bridge) {
        int n = g.n; BridgesStreaming s(n); vector<pair<int, int>> es;
        for (int e = 0; e < int(g.edges.size()); ++e) {
            check(s.add(g.edges[e].u, g.edges[e].v) == e, "stream index");
            es.emplace_back(g.edges[e].u, g.edges[e].v);
            check(int(s.kept.size()) <= max(0, 2 * (n - 1)), "stream O(n) kept bound");
            check(s.bridges() == indices(deletionBridges(n, es)), "stream prefix deletion oracle");}
        auto want = indices(bridge);
        check(s.bridges() == want && s.bridges() == want, "stream repeated query against graph deletion oracle");
        check(tarjanBridges(n, es) == bridge, "tester Tarjan against deletion oracle");}
    bool liteEven(const Graph &g, vector<int> &arcs);
    bool liteEven(const CsrGraph &, vector<int> &) { return false; }
    // comp: any labels in [0, n) equal exactly within connected components.
    template<typename G>
    void evenCheck(const G &g, const vector<int> &comp, const string &name, bool lite = false) {
        int n = g.n, m = int(g.edges.size()); vector<int> arcs{7, 7, 7}, out(n), parity(n), smallest(n, n);
        bool ok = lite ? liteEven(g, arcs) : evenOutdegreeOrientation(g, arcs);
        check(int(arcs.size()) == m, name + " one arc per edge");
        for (int e = 0; e < m; ++e) {
            int a = arcs[e];
            check(0 <= a && a < int(g.arcs.size()) && g.arcs[a].id == e, name + " arc ID orients its edge");
            ++out[g.arcs[a].from]; parity[comp[g.edges[e].u]] ^= 1;}
        for (int u = 0; u < n; ++u) { smallest[comp[u]] = min(smallest[comp[u]], u); }
        check(ok == (std::find(parity.begin(), parity.end(), 1) == parity.end()), name + " even iff every component has even edge count");
        for (int u = 0; u < n; ++u) {
            check(out[u] % 2 == int(smallest[comp[u]] == u && parity[comp[u]]), name + " only odd components' smallest vertex odd");}}
    // Explicit neighbour sets for triangles, Bellman-Ford on the graph minus e for the span.
    vector<pair<int, lll>> localOracle(const Graph &g, bool weighted) {
        int n = g.n, m = int(g.edges.size()); vector<set<int>> nb(n); vector<pair<int, lll>> res;
        for (auto [u, v, w] : g.edges) { if (u != v) { nb[u].insert(v); nb[v].insert(u); }}
        for (int e = 0; e < m; ++e) {
            auto [s, t, w] = g.edges[e]; bool triangle = false;
            if (s == t) { continue; }
            for (int z : nb[s]) { triangle = triangle || (z != t && nb[t].count(z)); }
            if (triangle) { continue; }
            vector<lll> dist(n, -1); dist[s] = 0;
            for (int round = 0; round < n; ++round) {
                for (int f = 0; f < m; ++f) {
                    if (f == e) { continue; }
                    auto [a, b, c] = g.edges[f]; lll cost = weighted ? lll(c) : 1;
                    for (int k = 0; k < 2; ++k, swap(a, b)) {
                        if (dist[a] != -1 && (dist[b] == -1 || dist[a] + cost < dist[b])) { dist[b] = dist[a] + cost; }}}}
            res.push_back({e, dist[t]});}
        return res;}
    template<typename G>
    void localCheck(const G &g, bool weighted, const vector<pair<int, lll>> &expected, const string &name) {
        check(localBridges(g, weighted) == expected, name);}
    Graph reweight(const Graph &g, lng base) {
        static std::mt19937_64 rng(seed ^ 0x9e3779b97f4a7c15ULL); Graph h(g.n);
        for (auto e : g.edges) { h.addEdge(e.u, e.v, base + lng(rng() % 4)); }
        return h;}
    // The Lite forms behind the header's interface: adjacency lists in, their oriented edges mapped back to arcs of g.
    struct Lite {
        static vector<vector<int>> heads(const Graph &g) {
            vector<vector<int>> adj(g.n);
            for (const auto &a : g.arcs) { adj[a.from].push_back(a.to); }
            return adj;}
        static vector<vector<pair<int, lng>>> weighted(const Graph &g) {
            vector<vector<pair<int, lng>>> adj(g.n);
            for (const auto &a : g.arcs) { adj[a.from].push_back({a.to, a.w}); }
            return adj;}
        // The edges of g in the forms' order: by (min, max), parallel edges in any order.
        static vector<int> sorted(const Graph &g) {
            vector<int> es(g.edges.size()); iota(es.begin(), es.end(), 0);
            std::stable_sort(es.begin(), es.end(), [&](int a, int b) {
                return std::minmax({g.edges[a].u, g.edges[a].v}) < std::minmax({g.edges[b].u, g.edges[b].v});});
            return es;}
        static vector<int> arcs(const Graph &g, const vector<pair<int, int>> &ends) {
            auto es = sorted(g); vector<int> res(es.size(), -1);
            check(ends.size() == es.size(), "Lite one oriented edge per edge");
            for (int i = 0; i < int(es.size()); ++i) {
                auto [u, v] = ends[i]; const auto &e = g.edges[es[i]];
                check((e.u == u && e.v == v) || (e.u == v && e.v == u), "Lite edge order");
                res[es[i]] = 2 * es[i] + (e.u != u);}
            return res;}
        static bool even(const Graph &g, vector<int> &out) {
            vector<pair<int, int>> ends{{7, 7}}; bool ok = evenOutdegreeOrientationLite(heads(g), ends);
            out = arcs(g, ends); return ok;}
        static ReachabilityOrientationResult reach(const Graph &g, const vector<pair<int, int>> &pairs) {
            auto r = reachabilityOrientationLite(heads(g), pairs);
            if (!r.ok) { check(r.arcs.empty() && r.forced.empty(), "Lite infeasible is empty"); return {false, {}, {}}; }
            auto es = sorted(g); vector<bool> forced(es.size());
            for (int i = 0; i < int(es.size()); ++i) { forced[es[i]] = r.forced[i]; }
            return {true, arcs(g, r.arcs), forced};}
        static pair<int, vector<int>> maxMin(const Graph &g) {
            auto [r, ends] = maxMinReachOrientationLite(heads(g)); return {r, arcs(g, ends)};}
        static bool kArc(const Graph &g, int k, vector<int> &out) {
            vector<pair<int, int>> ends{{7, 7}}; bool ok = kArcConnectedOrientationLite(heads(g), k, ends);
            if (!ok) { check(ends == vector<pair<int, int>>{{7, 7}}, "Lite k-arc failure leaves arcs"); return false; }
            out = arcs(g, ends); return true;}
    };
    struct Full {
        template<typename G> static bool even(const G &g, vector<int> &arcs) { return evenOutdegreeOrientation(g, arcs); }
        template<typename G> static auto reach(const G &g, const vector<pair<int, int>> &pairs) { return reachabilityOrientation(g, pairs); }
        template<typename G> static auto maxMin(const G &g) { return maxMinReachOrientation(g); }
        template<typename G> static bool kArc(const G &g, int k, vector<int> &arcs) { return kArcConnectedOrientation(g, k, arcs); }
    };
    // Reachability masks of the arcs (from, to) on n <= 8 vertices, by closure.
    array<int, 8> closure(int n, const vector<pair<int, int>> &arcs) {
        array<int, 8> r{};
        for (int u = 0; u < n; ++u) { r[u] = 1 << u; }
        for (auto [u, v] : arcs) { r[u] |= 1 << v; }
        for (int k = 0; k < n; ++k) { for (int u = 0; u < n; ++u) { if (r[u] >> k & 1) { r[u] |= r[k]; }}}
        return r;}
    bool strong(int n, const array<int, 8> &r) {
        bool ok = true;
        for (int u = 0; u < n; ++u) { ok = ok && r[u] == (1 << n) - 1; }
        return ok;}
    int leastReach(int n, const array<int, 8> &r) {
        int res = n;
        for (int u = 0; u < n; ++u) { res = min(res, std::popcount(uint(r[u]))); }
        return res;}
    vector<pair<int, int>> oriented(const Graph &g, const vector<int> &arcs, const string &name) {
        bool ok = arcs.size() == g.edges.size(); vector<pair<int, int>> res;
        for (int e = 0; ok && e < int(arcs.size()); ++e) {
            ok = 0 <= arcs[e] && arcs[e] < int(g.arcs.size()) && g.arcs[arcs[e]].id == e;
            if (ok) { res.push_back({g.arcs[arcs[e]].from, g.arcs[arcs[e]].to}); }}
        check(ok, name + " one arc of each edge");
        return res;}
    // f(ends) for each of the 2^m orientations.
    template<typename F>
    void orientations(const Graph &g, F f) {
        int m = int(g.edges.size()); vector<pair<int, int>> ends(m);
        for (int mask = 0; mask < (1 << m); ++mask) {
            for (int e = 0; e < m; ++e) {
                ends[e] = {g.edges[e].u, g.edges[e].v};
                if (mask >> e & 1) { swap(ends[e].first, ends[e].second); }}
            f(ends);}}
    template<typename E, typename G>
    void reachCheck(const G &g, const Graph &base, const vector<pair<int, int>> &pairs, bool exists, const vector<bool> &forced, const string &name) {
        auto r = E::reach(g, pairs);
        check(r.ok == exists, name + " existence");
        if (!exists) { check(r.arcs.empty() && r.forced.empty(), name + " infeasible is empty"); return; }
        auto reach = closure(g.n, oriented(base, r.arcs, name)); bool served = true;
        for (auto [x, y] : pairs) { served = served && (reach[x] >> y & 1); }
        check(served, name + " serves every pair"); check(r.forced == forced, name + " forced edges");}
    void kArcCase(const Graph &g);
    // Orientations against bridge sides from the deletion oracle, and against all 2^m orientations for m <= 6.
    void orientationOperations(const Graph &g, const vector<int> &connected, const vector<bool> &bridge, const vector<int> &component) {
        static std::mt19937_64 rng(seed ^ 0x5bd1e995); int n = g.n, m = int(g.edges.size());
        CsrGraph csr(g);
        for (int round = 0; round < 3; ++round) {
            vector<pair<int, int>> pairs;
            for (int q = n ? int(rng() % uint(round + 3)) : 0; q > 0; --q) { pairs.push_back({int(rng() % uint(n)), int(rng() % uint(n))}); }
            bool exists = true; vector<bool> forced(m);
            for (auto [x, y] : pairs) { exists = exists && connected[x] == connected[y]; }
            for (int e = 0; e < m; ++e) {
                if (!bridge[e]) { continue; }
                auto side = components(g, -1, e); bool out = false, in = false; int s = side[g.edges[e].u], t = side[g.edges[e].v];
                for (auto [x, y] : pairs) { out = out || (side[x] == s && side[y] == t); in = in || (side[x] == t && side[y] == s); }
                forced[e] = out || in; exists = exists && !(out && in);}
            if (m <= 6) {
                bool any = false; vector<int> seen(m);
                orientations(g, [&](const vector<pair<int, int>> &ends) {
                    auto r = closure(n, ends); bool ok = true;
                    for (auto [x, y] : pairs) { ok = ok && (r[x] >> y & 1); }
                    if (!ok) { return; }
                    any = true;
                    for (int e = 0; e < m; ++e) { seen[e] |= ends[e] == pair(g.edges[e].u, g.edges[e].v) ? 1 : 2; }});
                bool same = any == exists;
                for (int e = 0; e < m && any; ++e) { same = same && (g.edges[e].u == g.edges[e].v || (seen[e] != 3) == forced[e]); }
                check(same, "bridge-side oracle against all orientations");}
            reachCheck<Full>(g, g, pairs, exists, forced, "reachability orientation");
            reachCheck<Full>(csr, g, pairs, exists, forced, "CSR reachability orientation");
            reachCheck<Lite>(g, g, pairs, exists, forced, "Lite reachability orientation");}
        // Every orientation of a component has a sink SCC inside one of its 2-edge-connected components.
        vector<int> size(count(component)), most(count(connected)); int want = n;
        for (int c : component) { ++size[c]; }
        for (int u = 0; u < n; ++u) { most[connected[u]] = max(most[connected[u]], size[component[u]]); }
        for (int x : most) { want = min(want, x); }
        if (m <= 6) {
            int best = 0;
            orientations(g, [&](const vector<pair<int, int>> &ends) { best = max(best, leastReach(n, closure(n, ends))); });
            check(best == want, "max-min reach oracle against all orientations");}
        for (auto [r, arcs] : {Full::maxMin(g), Full::maxMin(csr), Lite::maxMin(g)}) {
            check(r == want && leastReach(n, closure(n, oriented(g, arcs, "max-min reach"))) == want, "max-min reach value and witness");}
        for (int round = 0; round < 3; ++round) {
            vector<bool> fixed(m); vector<pair<int, int>> ends; int free = 0;
            for (int e = 0; e < m; ++e) {
                fixed[e] = rng() % 4 < uint(round); ends.push_back({g.edges[e].u, g.edges[e].v});
                if (!fixed[e]) { ends.push_back({g.edges[e].v, g.edges[e].u}); ++free; }}
            bool ok = strong(n, closure(n, ends));
            for (int kind : {0, 1}) {
                vector<int> arcs{7, 7}; bool got = kind ? mixedStrongOrientation(csr, fixed, arcs) : mixedStrongOrientation(g, fixed, arcs);
                check(got == ok, "mixed orientation existence");
                if (!ok) { check(arcs == vector<int>{7, 7}, "mixed orientation failure leaves arcs"); continue; }
                check(int(arcs.size()) == m, "mixed orientation size"); ends.clear(); bool valid = true;
                for (int e = 0; e < m; ++e) {
                    int a = arcs[e]; pair<int, int> x(g.edges[e].u, g.edges[e].v), y(x.second, x.first);
                    valid = valid && (a == -1) == bool(bridge[e]) && (a == -1 || g.arcs[a].id == e) && (!fixed[e] || a == 2 * e);
                    if (a == -1) { ends.push_back(x); ends.push_back(y); } else { ends.push_back({g.arcs[a].from, g.arcs[a].to}); }}
                check(valid, "mixed orientation keeps one-way edges and leaves the bridges two-way");
                check(strong(n, closure(n, ends)), "mixed orientation strongly connected");}
            if (!ok || free > 5) { continue; }
            // Fewest two-way edges over the 3^free choices.
            int total = 1, best = m;
            for (int i = 0; i < free; ++i) { total *= 3; }
            for (int code = 0; code < total; ++code) {
                ends.clear(); int value = code, both = 0;
                for (int e = 0; e < m; ++e) {
                    int c = fixed[e] ? 0 : value % 3; value = fixed[e] ? value : value / 3; both += c == 2;
                    if (c != 1) { ends.push_back({g.edges[e].u, g.edges[e].v}); }
                    if (c) { ends.push_back({g.edges[e].v, g.edges[e].u}); }}
                if (both < best && strong(n, closure(n, ends))) { best = both; }}
            check(best == int(std::count(bridge.begin(), bridge.end(), true)), "mixed orientation fewest two-way edges");}
        kArcCase(g);}
    // Every vertex set: least degree of a cut, and least out-degree of a cut of the orientation (Menger).
    template<typename E, typename G>
    void kArcCheck(const G &g, const Graph &base, int least, const string &name) {
        int n = g.n;
        for (int k = 0; k <= min(least / 2, 6) + 1; ++k) {
            vector<int> arcs{7, 7}; bool want = 2 * k <= least; context = show(base) + " k=" + std::to_string(k);
            check(E::kArc(g, k, arcs) == want, name + " existence by cuts");
            if (!want) { check(arcs == vector<int>{7, 7}, name + " failure leaves arcs"); continue; }
            auto ends = oriented(base, arcs, name); int low = INT_MAX;
            for (int s = 1; s + 1 < (1 << n); ++s) {
                int out = 0;
                for (auto [u, v] : ends) { out += (s >> u & 1) && !(s >> v & 1); }
                low = min(low, out);}
            check(low >= k, name + " every cut has k arcs out");}}
    void kArcCase(const Graph &g) {
        string saved = context; int least = INT_MAX;
        for (int s = 1; s + 1 < (1 << g.n); ++s) {
            int d = 0;
            for (const auto &e : g.edges) { d += (s >> e.u & 1) != (s >> e.v & 1); }
            least = min(least, d);}
        kArcCheck<Full>(g, g, least, "k-arc orientation"); kArcCheck<Full>(CsrGraph(g), g, least, "CSR k-arc orientation");
        kArcCheck<Lite>(g, g, least, "Lite k-arc orientation"); context = saved;}
    void liteForms(const Graph &g, const vector<int> &connected, const vector<bool> &bridge, const vector<bool> &art,
                   const vector<int> &component, const vector<Block> &expected) {
        auto r = lowlinkLite(Lite::heads(g)); int n = g.n;
        vector<int> up(n, -1), roots;
        for (int u = 0; u < n; ++u) { if (r.parent_arc[u] == -1) { roots.push_back(u); }}
        reconstructedDfs(g, r.tin, r.low, "Lite lowlink");
        for (int u = 0; u < n; ++u) { for (const auto &a : g.arcs) {
            if (a.to == u && r.tin[a.from] < r.tin[u] && (up[u] == -1 || r.tin[a.from] > r.tin[up[u]])) { up[u] = a.from; }}}
        check(r.parent_arc == up && r.roots == roots && int(roots.size()) == count(connected), "Lite parents and roots");
        set<pair<int, int>> pairs;
        for (auto [p, u] : r.bridges) { check(r.parent_arc[u] == p, "Lite bridge from the parent"); pairs.insert(std::minmax(p, u)); }
        check(pairs == pairsOf(g, indices(bridge)) && pairs.size() == r.bridges.size() && r.is_art == art, "Lite bridges and articulation");
        vector<int> id(n, -1); int next = 0;
        vector<int> first(r.components.size(), -1);
        for (int u = 0; u < n; ++u) { int &f = first[r.component[u]]; if (f == -1) { f = next++; } id[u] = f; }
        check(id == component, "Lite edge components");
        vector<vector<int>> groups(r.components.size());
        for (int u = 0; u < n; ++u) { groups[r.component[u]].push_back(u); }
        auto listed = r.components;
        for (auto &x : listed) { sort(x.begin(), x.end()); }
        check(listed == groups, "Lite component lists");
        vector<vector<int>> want, got = r.block_vertices;
        for (const auto &b : expected) { want.push_back(b.second); }
        for (auto &b : got) { sort(b.begin(), b.end()); }
        sort(want.begin(), want.end()); sort(got.begin(), got.end()); check(got == want, "Lite block vertices");
        auto s = strongOrientationLite(Lite::heads(g));
        check(s.arcs == r.orientation && s.ok == (roots.size() <= 1 && r.bridges.empty()), "Lite strong orientation");
        check(s.bridge == (r.bridges.empty() ? pair(-1, -1) : r.bridges[0]), "Lite bridge witness");
        check(s.disconnected == (roots.size() < 2 ? pair(-1, -1) : pair(roots[0], roots[1])), "Lite disconnected witness");
        auto reach = closure(n, oriented(g, Lite::arcs(g, s.arcs), "Lite strong orientation")); bool same = true;
        for (int u = 0; u < n; ++u) { for (int v = 0; v < n; ++v) {
            same = same && ((reach[u] >> v & 1) && (reach[v] >> u & 1)) == (component[u] == component[v]);}}
        check(same, "Lite orientation SCCs");}
    vector<tuple<int, int, lll, lll>> spans(const Graph &g, const vector<pair<int, lll>> &r, bool weighted) {
        vector<tuple<int, int, lll, lll>> res;
        for (auto [e, x] : r) { auto [u, v, w] = g.edges[e]; res.push_back({min(u, v), max(u, v), weighted ? w : 1, x}); }
        sort(res.begin(), res.end()); return res;}
    void localLite(const Graph &g, bool weighted, const vector<pair<int, lll>> &expected, const string &name) {
        vector<tuple<int, int, lll>> want;
        for (auto [u, v, w, x] : spans(g, expected, weighted)) { want.push_back({u, v, x}); }
        check(localBridgesLite(Lite::weighted(g), weighted) == want, name);}
    void newOperations(const Graph &g, const vector<int> &connected, const vector<bool> &bridge) {
        streaming(g, bridge);
        CsrGraph csr(g); evenCheck(g, connected, "even orientation"); evenCheck(csr, connected, "CSR even orientation");
        evenCheck(g, connected, "Lite even orientation", true);
        auto hops = localOracle(g, false);
        check(localBridges(g) == hops, "local bridges default unweighted oracle");
        localCheck(csr, false, hops, "CSR local bridges unweighted oracle");
        for (lng base : {lng(0), std::numeric_limits<lng>::max() - 3}) {
            auto h = reweight(g, base); auto expected = localOracle(h, true);
            localCheck(h, true, expected, "local bridges weighted Bellman-Ford oracle");
            localLite(h, true, expected, "Lite local bridges weighted oracle"); localLite(h, false, hops, "Lite local bridges ignore weights");
            localCheck(CsrGraph(h), true, expected, "CSR local bridges weighted Bellman-Ford oracle");
            localCheck(h, false, hops, "local bridges ignore weights unweighted");}}
    void runCase(const Graph &g) {
        ++cases; context = show(g);
        auto connected = components(g); int base = count(connected);
        vector<bool> bridge(g.edges.size()), art(g.n); vector<int> cut(g.n);
        for (int e = 0; e < int(g.edges.size()); ++e) { bridge[e] = count(components(g, -1, e)) > base; }
        for (int u = 0; u < g.n; ++u) { cut[u] = count(components(g, u)); art[u] = cut[u] > base; }
        auto component = components(g, -1, -1, bridge); auto expected = blocks(g);
        result(g, lowlink(g), connected, bridge, art, cut, component, expected); newOperations(g, connected, bridge);
        orientationOperations(g, connected, bridge, component); liteForms(g, connected, bridge, art, component, expected);
        CsrGraph csr(g); result(csr, lowlink(csr), connected, bridge, art, cut, component, expected);
        vector<vector<int>> adj(g.n); set<pair<int, int>> pairs;
        for (int e = 0; e < int(g.edges.size()); ++e) {
            auto [u, v, w] = g.edges[e]; adj[u].push_back(v); adj[v].push_back(u);
            if (bridge[e]) { pairs.emplace(min(u, v), max(u, v)); }}
        auto h = Graph::fromAdjacency(adj); auto low = lowlink(h);
        check(pairsOf(h, low.bridges) == pairs && low.is_art == art, "adjacency-list bridge pairs and articulation");
        reconstructedDfs(g, low.tin, low.low, "adjacency-list lowlink");}
    void exhaustive() {
        for (int n = 0; n <= (mode == "quick" ? 3 : 4); ++n) {
            vector<pair<int, int>> possible;
            for (int u = 0; u < n; ++u) { for (int v = u; v < n; ++v) { possible.emplace_back(u, v); }}
            for (int mask = 0; mask < (1 << int(possible.size())); ++mask) {
                Graph g(n);
                for (int e = 0; e < int(possible.size()); ++e) {
                    if ((mask >> e) & 1) { g.addEdge(possible[e].first, possible[e].second); }}
                runCase(g);}}
        for (int n = 0; n <= (mode == "quick" ? 2 : 3); ++n) {
            vector<pair<int, int>> possible;
            for (int u = 0; u < n; ++u) { for (int v = u; v < n; ++v) { possible.emplace_back(u, v); }}
            int limit = 1;
            for (int i = 0; i < int(possible.size()); ++i) { limit *= 3; }
            for (int code = 0; code < limit; ++code) {
                Graph g(n); int value = code;
                for (auto [u, v] : possible) {
                    int c = value % 3; value /= 3;
                    for (int i = 0; i < c; ++i) { g.addEdge(u, v); }}
                runCase(g);}}
        if (mode == "stress") {
            for (int n : {5, 6}) {
                vector<pair<int, int>> possible;
                for (int u = 0; u < n; ++u) { for (int v = u + 1; v < n; ++v) { possible.emplace_back(u, v); }}
                for (int mask = 0; mask < (1 << int(possible.size())); ++mask) {
                    Graph g(n);
                    for (int e = 0; e < int(possible.size()); ++e) {
                        if ((mask >> e) & 1) { g.addEdge(possible[e].first, possible[e].second); }}
                    runCase(g);}}}
        cout << "PASS exhaustive looped simple/multiplicity-two graphs cases=" << cases << '\n';}
    void randomCases() {
        std::mt19937_64 rng(seed); int rounds = mode == "quick" ? 100 : mode == "full" ? 1500 : 12000;
        for (int trial = 0; trial < rounds; ++trial) {
            int n = 1 + int(rng() % (mode == "quick" ? 7 : 8)), m = int(rng() % 25); Graph g(n);
            for (int i = 0; i < m; ++i) {
                g.addEdge(int(rng() % n), int(rng() % n), i % 2 ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max());}
            runCase(g);
            if (trial % 5 == 0 && !g.edges.empty()) {
                auto e = g.edges[rng() % g.edges.size()]; g.addEdge(e.u, e.v, 0); runCase(g);}}
        cout << "PASS random multigraph deletion/subset/closure oracles rounds=" << rounds << '\n';}
    void boundaries() {
        int n = mode == "quick" ? 20000 : mode == "full" ? 200000 : 500000; Graph g(n);
        for (int u = 1; u < n; ++u) { g.addEdge(u - 1, u); }
        context = "chain n=" + std::to_string(n);
        auto out = lowlink(g);
        check(int(out.bridges.size()) == n - 1 && int(out.components.size()) == n && int(out.block_edges.size()) == n - 1, "large chain counts");
        for (int u = 0; u < n; ++u) { check(out.is_art[u] == (0 < u && u + 1 < n) && out.low[u] == u && out.cut_components[u] == (0 < u && u + 1 < n ? 2 : 1), "large chain flags/low/cuts"); }
        auto orientation = strongOrientation(CsrGraph(g));
        check(!orientation.ok && orientation.count == n, "large chain orientation obstruction");
        g.addEdge(n - 1, 0); context = "cycle n=" + std::to_string(n); out = lowlink(CsrGraph(g));
        check(out.bridges.empty() && out.components.size() == 1 && out.block_edges.size() == 1, "large cycle block counts");
        for (int u = 0; u < n; ++u) { check(!out.is_art[u] && out.low[u] == 0 && out.cut_components[u] == 1, "large cycle flags/low/cuts"); }
        orientation = strongOrientation(g); check(orientation.ok && orientation.count == 1, "large cycle Robbins");
        Graph star(n);
        for (int u = 1; u < n; ++u) { star.addEdge(0, u); star.addEdge(0, u); }
        star.addEdge(0, 0); context = "parallel star n=" + std::to_string(n); out = lowlink(star);
        check(out.bridges.empty() && out.is_art[0] && out.components.size() == 1 && int(out.block_edges.size()) == n, "large root and parallel-edge/loop blocks");
        check(out.cut_components[0] == n - 1, "large star center cut count");
        for (int u = 1; u < n; ++u) { check(!out.is_art[u] && out.cut_components[u] == 1, "large star leaves not articulation"); }
        Graph fixture(6); fixture.addEdge(0, 1); fixture.addEdge(1, 2); fixture.addEdge(2, 0);
        fixture.addEdge(2, 3); fixture.addEdge(3, 4); fixture.addEdge(4, 2); fixture.addEdge(2, 2); runCase(fixture);
        auto before = lowlink(fixture), copied = before; auto moved = std::move(copied);
        fixture.addEdge(4, 5); runCase(fixture);
        check(before.block_edges == moved.block_edges && before.component == moved.component, "owning copy/move graph mutation snapshots");
        vector<vector<int>> adj{{1}, {0}, {}};
        auto fresh = [&] { auto h = Graph::fromAdjacency(adj); return pairsOf(h, lowlink(h).bridges); };
        check(fresh() == set<pair<int, int>>{{0, 1}}, "adjacency-list bridge");
        adj[0].push_back(1); adj[1].push_back(0);
        check(fresh().empty(), "repeated call after a parallel edge");
        adj[1].push_back(2); adj[2].push_back(1);
        check(fresh() == set<pair<int, int>>{{1, 2}}, "repeated call after a new edge");
        cout << "PASS stack-safe chain/cycle/parallel-star n=" << n << ", root articulation, snapshots and repeated adjacency-list calls\n";}
    bool liteEven(const Graph &g, vector<int> &arcs) { return Lite::even(g, arcs); }
    // Dense multigraphs on few vertices, where k > 1 has answers and splits meet tight cuts.
    void kArcCases() {
        std::mt19937_64 rng(seed + 2); int rounds = mode == "quick" ? 60 : mode == "full" ? 600 : 3000;
        for (int trial = 0; trial < rounds; ++trial) {
            int n = 2 + int(rng() % 6), k = 1 + int(rng() % 4); Graph g(n);
            if (trial % 3 == 0) {
                for (int i = 0; i < k; ++i) {
                    vector<int> p(n); iota(p.begin(), p.end(), 0); std::shuffle(p.begin(), p.end(), rng); g.addCycle(p);}}
            else if (trial % 3 == 1) {
                // Two dense halves joined by exactly 2k edges.
                int h = max(1, n / 2);
                for (int i = 0; i < 2 * k; ++i) { g.addEdge(int(rng() % uint(h)), h + int(rng() % uint(n - h))); }
                for (int i = 0; i < 2 * k; ++i) {
                    for (int u = 0; u < n; ++u) { int a = u < h ? 0 : h, b = u < h ? h : n; g.addEdge(u, a + int(rng() % uint(b - a))); }}}
            else { for (int i = int(rng() % uint(4 * k * n + 1)); i > 0; --i) { g.addEdge(int(rng() % uint(n)), int(rng() % uint(n))); }}
            ++cases; context = show(g); kArcCase(g);}
        cout << "PASS k-arc orientation on dense multigraphs, every cut, rounds=" << rounds << '\n';}
    // k arc-disjoint paths both ways between vertex 0 and every other vertex, by augmenting paths.
    void flowCheck(const Graph &g, const vector<int> &arcs, int k, const string &name) {
        auto ends = oriented(g, arcs, name); bool ok = true;
        for (bool turned : {false, true}) {
            for (int t = 1; t < g.n && ok; ++t) {
                vector<uint8_t> used(ends.size());
                for (int i = 0; i < k && ok; ++i) {
                    vector<int> via(g.n, -2), queue{0}; via[0] = -1;
                    for (int j = 0; j < int(queue.size()) && via[t] == -2; ++j) {
                        int u = queue[j];
                        for (int a : g[u]) {
                            int e = g.arcs[a].id, v = g.arcs[a].to; bool along = (ends[e].first == u) != turned;
                            if (via[v] == -2 && along != bool(used[e])) { via[v] = a; queue.push_back(v); }}}
                    ok = via[t] != -2;
                    for (int u = t; ok && u != 0; u = g.arcs[via[u]].from) { used[g.arcs[via[u]].id] ^= 1; }}}}
        check(ok, name + " k arc-disjoint paths from and to vertex 0");}
    // The linear orientations on long shapes, and k-arc orientation on circulant and random graphs, where cuts cannot be listed.
    void largeOrientations() {
        int n = mode == "quick" ? 20000 : mode == "full" ? 200000 : 500000; Graph g(n); vector<int> vs(n); iota(vs.begin(), vs.end(), 0);
        g.addPath(vs); context = "large orientation chain n=" + std::to_string(n);
        for (int kind : {0, 1, 2}) {
            auto reach = [&](const vector<pair<int, int>> &p) { return kind == 0 ? Full::reach(g, p) : kind == 1 ? Full::reach(CsrGraph(g), p) : Lite::reach(g, p); };
            auto r = reach({{0, n - 1}}); bool all = r.ok;
            for (int e = 0; e < n - 1 && all; ++e) { all = r.forced[e] && r.arcs[e] == 2 * e; }
            check(all, "chain forced one way"); r = reach({{n - 1, n / 2}, {n / 4, 0}}); all = r.ok;
            for (int e = 0; e < n - 1 && all; ++e) { bool f = e < n / 4 || e >= n / 2; all = r.forced[e] == f && (!f || r.arcs[e] == 2 * e + 1); }
            check(all, "chain forced in two parts"); check(!reach({{0, n - 1}, {n / 2, n / 2 - 1}}).ok, "chain conflict");
            check((kind == 0 ? Full::maxMin(g) : kind == 1 ? Full::maxMin(CsrGraph(g)) : Lite::maxMin(g)).first == 1, "chain max-min reach");}
        vector<int> arcs; check(!mixedStrongOrientation(g, [&] { vector<bool> f(n - 1); f[n / 2] = true; return f; }(), arcs), "chain with a one-way edge");
        check(mixedStrongOrientation(g, vector<bool>(n - 1), arcs) && arcs == vector<int>(n - 1, -1), "chain stays two-way");
        g.addEdge(n - 1, 0); context = "large orientation cycle n=" + std::to_string(n); vector<bool> fixed(n); fixed[n / 3] = true;
        check(mixedStrongOrientation(CsrGraph(g), fixed, arcs), "cycle with a one-way edge"); bool all = true;
        for (int e = 0; e < n; ++e) { all = all && arcs[e] == 2 * e; }
        check(all, "cycle follows its one-way edge");
        check(Full::maxMin(g).first == n && Lite::maxMin(g).first == n, "cycle max-min reach");
        check(Full::reach(g, {{0, 1}, {1, 0}}).ok && Lite::reach(g, {{0, 1}, {1, 0}}).ok, "cycle serves both ways");
        std::mt19937_64 rng(seed + 3); int size = mode == "quick" ? 24 : 60;
        for (int k : {1, 2, 3, 5}) {
            Graph ring(size), mix(size);
            for (int d = 1; d <= k; ++d) { for (int u = 0; u < size; ++u) { ring.addEdge(u, (u + d) % size); }}
            for (int i = 0; i < k; ++i) { vector<int> p(size); iota(p.begin(), p.end(), 0); std::shuffle(p.begin(), p.end(), rng); mix.addCycle(p); }
            for (int i = 0; i < size; ++i) { mix.addEdge(int(rng() % uint(size)), int(rng() % uint(size))); }
            for (const Graph *h : {&ring, &mix}) {
                context = "k-arc n=" + std::to_string(size) + " k=" + std::to_string(k) + (h == &ring ? " circulant" : " random");
                check(Full::kArc(*h, k, arcs), "union of k cycles is 2k-edge-connected"); flowCheck(*h, arcs, k, "large k-arc");
                check(Lite::kArc(*h, k, arcs), "Lite union of k cycles"); flowCheck(*h, arcs, k, "Lite large k-arc");}
            check(!Full::kArc(ring, k + 1, arcs) && !Lite::kArc(ring, k + 1, arcs), "circulant degree 2k rejects k + 1");}
        check(!Full::kArc(g, INT_MAX, arcs) && Full::kArc(Graph(1), INT_MAX, arcs) && arcs.empty(), "k beyond the edges");
        cout << "PASS large reachability/max-min/mixed orientations n=" << n << " and k-arc n=" << size << '\n';}
    // Inputs outside the domain without assertions: every call ends in bounds, whatever it returns.
#ifdef NDEBUG
    void unchecked() {
        context = "unchecked"; vector<int> arcs; vector<pair<int, int>> ends; Graph g(3); g.addCycle({0, 1, 2});
        localBridgesLite({{{1, 1}, {2, -1}}, {{0, 1}}, {{0, -1}}}, true);
        for (const vector<vector<int>> &adj : {vector<vector<int>>{{1}, {}}, vector<vector<int>>{{0}}, vector<vector<int>>{{1, 1}, {}}, vector<vector<int>>{{1, 1, 1}, {0}}, vector<vector<int>>{{}, {0}}}) {
            auto c = lowlinkLite(adj).component; check(std::count(c.begin(), c.end(), -1) == 0, "every vertex in a component");
            evenOutdegreeOrientationLite(adj, ends); reachabilityOrientationLite(adj, {}); maxMinReachOrientationLite(adj);}
        for (int k : {-1, INT_MIN}) { kArcConnectedOrientation(g, k, arcs); kArcConnectedOrientationLite(Lite::heads(g), k, ends); }
        cout << "PASS calls outside the domain end without assertions\n";}
#else
    void unchecked() {}
#endif
    void printing() {
        context = "printing"; Graph g(4); g.addCycle({0, 1, 2}); g.addEdge(2, 3);
        auto r = lowlink(g); auto s = strongOrientation(g); auto q = reachabilityOrientation(g, {{3, 0}});
        check(printOf(LowlinkResult{}) == string(10, '\n'), "empty LowlinkResult <<");
        check(printOf(r) == "0 1 2 3\n0 0 0 3\n-1 0 2 6\n0\n3\n0 0 0 1\n1 1 1 0\n0 2 4 6\n1 1 2 1\n0 0 0 1\n0 0 1 0\n0 1 2\n3\n3\n2 1 0\n2 3\n2 0 1", "LowlinkResult <<");
        check(viewOf(r) == "tin: {0, 1, 2, 3}\nlow: {0, 0, 0, 3}\nparent_arc: {-1, 0, 2, 6}\nroots: {0}\nbridges: {3}\ncomponent: {0, 0, 0, 1}\n"
              "edge_block: {1, 1, 1, 0}\norientation: {0, 2, 4, 6}\ncut_components: {1, 1, 2, 1}\nis_bridge: {0, 0, 0, 1}\nis_art: {0, 0, 1, 0}\n"
              "components: {{0, 1, 2}, {3}}\nblock_edges: {{3}, {2, 1, 0}}\nblock_vertices: {{2, 3}, {2, 0, 1}}\n", "LowlinkResult hook");
        check(printOf(StrongOrientationResult{}) == "1\n0\n-1\n-1 -1\n\n", "empty StrongOrientationResult <<");
        check(printOf(s) == "0\n2\n3\n-1 -1\n0 2 4 6\n0 0 0 1\n0 1 2\n3", "StrongOrientationResult <<");
        check(viewOf(s) == "ok: 0\ncount: 2\nbridge: 3\ndisconnected: (-1, -1)\narcs: {0, 2, 4, 6}\ncomponent: {0, 0, 0, 1}\ngroups: {{0, 1, 2}, {3}}\n", "StrongOrientationResult hook");
        check(printOf(ReachabilityOrientationResult{}) == "1\n\n", "empty ReachabilityOrientationResult <<");
        check(printOf(q) == "1\n0 2 4 7\n0 0 0 1" && viewOf(q) == "ok: 1\narcs: {0, 2, 4, 7}\nforced: {0, 0, 0, 1}\n", "ReachabilityOrientationResult << and hook");
        BridgesStreaming b(3); check(printOf(b) == "" && viewOf(b) == "count: 0\nkept: {}\n", "empty BridgesStreaming");
        b.add(0, 0); b.add(0, 1); b.add(2, 1);
        check(printOf(b) == "0 1 1\n2 1 2" && viewOf(b) == "count: 3\nkept: {{0, 1, 1}, {2, 1, 2}}\n", "BridgesStreaming << and hook");
        auto adj = Lite::heads(g);
        check(viewOf(lowlinkLite(adj)) == "tin: {0, 1, 2, 3}\nlow: {0, 0, 0, 3}\nparent_arc: {-1, 0, 1, 2}\nroots: {0}\ncomponent: {1, 1, 1, 0}\n"
              "bridges: {(2, 3)}\norientation: {(0, 1), (2, 0), (1, 2), (2, 3)}\nis_art: {0, 0, 1, 0}\ncomponents: {{3}, {2, 1, 0}}\n"
              "block_vertices: {{2, 3}, {0, 2, 1}}\n", "LowlinkResultLite hook");
        check(viewOf(strongOrientationLite(adj)) == "ok: 0\nbridge: (2, 3)\ndisconnected: (-1, -1)\narcs: {(0, 1), (2, 0), (1, 2), (2, 3)}\n", "StrongOrientationResultLite hook");
        check(viewOf(reachabilityOrientationLite(adj, {{3, 0}})) == "ok: 1\narcs: {(0, 1), (2, 0), (1, 2), (3, 2)}\nforced: {0, 0, 0, 1}\n", "ReachabilityOrientationResultLite hook");
        cout << "PASS printing: << and debugView of the result structs, the stream and the Lite forms\n";}
    void fixtures() {
        context = "local bridges/even orientation fixtures";
        Graph square(4); square.addPath({0, 1, 2, 3}, 0); square.addEdge(3, 0, 5);
        vector<pair<int, lll>> hops{{0, 3}, {1, 3}, {2, 3}, {3, 3}}, weights{{0, 5}, {1, 5}, {2, 5}, {3, 0}};
        check(localBridges(square) == hops && localOracle(square, false) == hops, "square spans 3");
        check(localBridges(square, true) == weights && localOracle(square, true) == weights, "zero-weight square spans");
        Graph triangle(3); triangle.addCycle({0, 1, 2});
        check(localBridges(triangle).empty() && localOracle(triangle, false).empty(), "triangle edges excluded");
        Graph pair2(3); pair2.addEdge(0, 1); pair2.addEdge(0, 1); pair2.addEdge(0, 0); pair2.addEdge(1, 2);
        vector<pair<int, lll>> want{{0, 1}, {1, 1}, {3, -1}};
        check(localBridges(pair2) == want && localOracle(pair2, false) == want, "parallel copies span 1, loop skipped, bridge -1");
        vector<int> arcs;
        check(evenOutdegreeOrientation(triangle, arcs) == false, "odd triangle");
        triangle.addEdge(0, 0); check(evenOutdegreeOrientation(triangle, arcs), "triangle plus loop even");
        evenCheck(triangle, {0, 0, 0}, "fixture even orientation");}
    // Large stream, CSR/Graph orientation and local bridges: stack safety, O(n) memory and the stated bounds.
    void largeOperations() {
        int n = mode == "quick" ? 20000 : mode == "full" ? 200000 : 500000;
        std::mt19937_64 rng(seed + 1); vector<pair<int, int>> es;
        for (int v = 1; v < n; ++v) {
            if (v < n / 2) { es.emplace_back(v - 1, v); }
            else if (rng() % 10) { es.emplace_back(int(rng() % uint(v)), v); }}
        for (int i = 0; i < n / 4; ++i) { int u = int(rng() % uint(n)); es.emplace_back(u, min(n - 1, u + 1 + int(rng() % 3))); }
        for (int i = 0; i < n / 20; ++i) { es.push_back(es[rng() % es.size()]); int u = int(rng() % uint(n)); es.emplace_back(u, u); }
        std::shuffle(es.begin(), es.end(), rng);
        int m = int(es.size()); context = "large stream n=" + std::to_string(n) + " m=" + std::to_string(m);
        BridgesStreaming s(n);
        for (int i = 0; i < m; ++i) {
            check(s.add(es[i].first, es[i].second) == i, "large stream index");
            if (i + 1 != m / 3 && i + 1 != m) { continue; }
            auto want = indices(tarjanBridges(n, vector<pair<int, int>>(es.begin(), es.begin() + i + 1)));
            check(!want.empty() && int(want.size()) <= i, "large stream nontrivial bridge set");
            check(s.bridges() == want && int(s.kept.size()) <= 2 * (n - 1), "large stream prefix Tarjan oracle and kept bound");}
        int small = 1000, dense = mode == "quick" ? 50000 : 300000; BridgesStreaming d(small); vector<pair<int, int>> ds;
        for (int i = 0; i < dense; ++i) { ds.emplace_back(int(rng() % uint(small - 1)), int(rng() % uint(small - 1))); d.add(ds[i].first, ds[i].second); }
        ds.emplace_back(0, small - 1); d.add(0, small - 1);
        check(d.bridges() == indices(tarjanBridges(small, ds)) && d.bridges() == vector<int>{dense}, "dense stream single pendant bridge");
        check(int(d.kept.size()) <= 2 * (small - 1), "dense stream O(n) kept bound");
        Graph g(n); vector<int> root(n), comp(n);
        for (auto [u, v] : es) { g.addEdge(u, v); }
        std::iota(root.begin(), root.end(), 0);
        auto find = [&](int u) {
            while (root[u] != u) { root[u] = root[root[u]]; u = root[u]; }
            return u;};
        for (auto [u, v] : es) { root[find(u)] = find(v); }
        for (int u = 0; u < n; ++u) { comp[u] = find(u); }
        evenCheck(g, comp, "large random even orientation"); evenCheck(CsrGraph(g), comp, "large random CSR even orientation");
        evenCheck(g, comp, "large random Lite even orientation", true);
        auto lite = lowlinkLite(Lite::heads(g)); auto full = lowlink(g);
        check(pairsOf(g, full.bridges).size() == lite.bridges.size() && lite.is_art == full.is_art && lite.block_vertices.size() == full.block_vertices.size()
              && lite.components.size() == full.components.size(), "large random Lite lowlink counts");
        Graph chain(n); chain.addPath([&] { vector<int> vs(n); std::iota(vs.begin(), vs.end(), 0); return vs; }());
        evenCheck(chain, vector<int>(n), "large chain even orientation");
        chain.addEdge(n - 1, 0); evenCheck(CsrGraph(chain), vector<int>(n), "large cycle CSR even orientation");
        int cols = 100, rows = mode == "quick" ? 10 : n / (2 * cols), grid = rows * cols; const lng W = 4'000'000'000'000'000'000;
        Graph local(n); vector<pair<int, lll>> hops, weights;
        auto add = [&](int u, int v, lll span) {
            int e = local.addEdge(u, v, W); hops.push_back({e, span}); weights.push_back({e, span == -1 ? -1 : span * W});};
        for (int r = 0; r < rows; ++r) { for (int c = 0; c < cols; ++c) {
            int u = r * cols + c;
            if (c + 1 < cols) { add(u, u + 1, u == 0 ? 1 : 3); }
            if (r + 1 < rows) { add(u, u + cols, 3); }
            if (u == 0) { add(0, 1, 1); local.addEdge(5, 5, W); }}}
        add(0, grid, -1);
        for (int v = grid + 1; v < n; ++v) { add(v - 1, v, -1); }
        context = "large grid " + std::to_string(rows) + "x" + std::to_string(cols) + " with chain tail n=" + std::to_string(n);
        check(localBridges(local) == hops && localBridges(CsrGraph(local)) == hops, "large grid unweighted spans");
        check(localBridges(local, true) == weights && localBridges(CsrGraph(local), true) == weights, "large grid weighted spans beyond 64 bits");
        // The form searches bridges too, so in every mode it gets the first ten rows and one pendant edge.
        Graph part(1001);
        for (const auto &e : local.edges) { if (max(e.u, e.v) < 1000) { part.addEdge(e.u, e.v, e.w); }}
        part.addEdge(0, 1000, W);
        localLite(part, true, localBridges(part, true), "Lite grid weighted spans"); localLite(part, false, localBridges(part), "Lite grid unweighted spans");
        Graph wheel(n);
        for (int v = 1; v + 1 < n; ++v) { wheel.addEdge(0, v); }
        for (int v = 1; v + 1 < n; ++v) { wheel.addEdge(v, v + 2 < n ? v + 1 : 1); }
        int pendant = wheel.addEdge(0, n - 1); vector<pair<int, lll>> only{{pendant, -1}};
        context = "large wheel n=" + std::to_string(n);
        check(localBridges(wheel) == only && localBridges(CsrGraph(wheel), true) == only, "large wheel triangles by degree ranking");
        // n parallel copies of 0-1 closing triangle 0-1-2: every edge lies in a triangle; one scan per distinct pair keeps it near-linear.
        Graph bundle(3);
        for (int i = 0; i < n; ++i) { bundle.addEdge(0, 1); }
        bundle.addEdge(1, 2); bundle.addEdge(0, 2);
        context = "parallel bundle m=" + std::to_string(n + 2);
        check(localBridges(bundle).empty() && localBridges(CsrGraph(bundle), true).empty(), "parallel bundle all in triangles");
        // n parallel copies of 0-1 beside the path 0-2-3-1 and no triangle: the copies share one search (weighted: least other copy or the path).
        Graph bare(4); vector<pair<int, lll>> unit, light;
        for (int i = 0; i < n; ++i) { int e = bare.addEdge(0, 1, 10 + i); unit.push_back({e, 1}); light.push_back({e, i ? 10 : 11}); }
        for (auto [u, v] : {pair(0, 2), pair(2, 3), pair(3, 1)}) { int e = bare.addEdge(u, v, 5); unit.push_back({e, 3}); light.push_back({e, 20}); }
        context = "bare parallel bundle m=" + std::to_string(n + 3);
        check(localBridges(bare) == unit && localBridges(CsrGraph(bare)) == unit, "bare bundle unweighted spans");
        check(localBridges(bare, true) == light && localBridges(CsrGraph(bare), true) == light, "bare bundle weighted spans");
        cout << "PASS large stream/orientation/local-bridge cases n=" << n << " stream m=" << m << " dense m=" << dense + 1 << '\n';}
    void invalid(const string &name) {
        Graph g(2, true);
        if (name == "lowlink-directed") { lowlink(g); }
        else if (name == "lowlink-csr-directed") { lowlink(CsrGraph(g)); }
        else if (name == "orientation-directed") { strongOrientation(g); }
        else if (name == "orientation-csr-directed") { strongOrientation(CsrGraph(g)); }
        else if (name == "stream-end") { BridgesStreaming(2).add(0, 2); }
        else if (name == "even-directed") { vector<int> arcs; evenOutdegreeOrientation(g, arcs); }
        else if (name == "local-directed") { localBridges(g); }
        else if (name == "local-negative") { Graph h(2); h.addEdge(0, 1, 0); h.addEdge(0, 1, -1); localBridges(h, true); }
        else if (name == "reach-directed") { reachabilityOrientation(g, {}); }
        else if (name == "reach-range") { reachabilityOrientation(Graph(2), {{0, 2}}); }
        else if (name == "maxmin-directed") { maxMinReachOrientation(g); }
        else if (name == "mixed-directed") { vector<int> arcs; mixedStrongOrientation(g, {}, arcs); }
        else if (name == "mixed-size") { vector<int> arcs; mixedStrongOrientation(Graph(2), {true}, arcs); }
        else if (name == "karc-directed") { vector<int> arcs; kArcConnectedOrientation(g, 1, arcs); }
        else if (name == "karc-negative") { vector<int> arcs; kArcConnectedOrientation(Graph(2), -1, arcs); }
        else if (name == "lite-head") { lowlinkLite({{2}, {}}); }
        else if (name == "lite-odd-loop") { lowlinkLite({{0}}); }
        else if (name == "lite-one-list") { lowlinkLite({{1, 1}, {}}); }
        else if (name == "lite-local-head") { localBridgesLite({{{2, 1}}, {}}); }
        else if (name == "lite-local-negative") { localBridgesLite({{{1, -1}}, {{0, -1}}}, true); }
        else if (name == "lite-reach-range") { reachabilityOrientationLite({{}, {}}, {{0, 2}}); }
        else if (name == "lite-karc-head") { vector<pair<int, int>> arcs; kArcConnectedOrientationLite({{2}, {}}, 1, arcs); }
        else if (name == "adjacency-endpoint") { lowlink(Graph::fromAdjacency(vector<vector<int>>{{2}, {}})); }
        else { throw std::runtime_error("unknown invalid probe " + name); }}
} // namespace

int main(int argc, char **argv) {
    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--mode") { mode = argv[++i]; }
            else if (arg == "--seed") { seed = std::stoull(argv[++i]); }
            else if (arg == "--invalid") { invalid(argv[++i]); return 2; }}
        exhaustive(); randomCases(); kArcCases(); boundaries(); fixtures(); largeOperations(); largeOrientations(); unchecked(); printing();
        cout << "PASS lowlink seed=" << seed << " mode=" << mode << " cases=" << cases << " checks=" << checks << '\n';} catch (const std::exception &e) {
        cerr << "FAIL lowlink seed=" << seed << " mode=" << mode << ' ' << e.what() << '\n'; return 1;}}
