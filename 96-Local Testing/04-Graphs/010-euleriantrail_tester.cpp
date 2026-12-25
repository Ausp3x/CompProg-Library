#include "../../04-Graphs/010-euleriantrail.hpp"
#include "../../04-Graphs/010-euleriantrail_lite.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20260927;
    string mode = "full", context;
    lng checks = 0, cases = 0;
    void check(bool ok, const string &operation) {
        ++checks;
        if (!ok) { throw std::runtime_error(context + " operation=" + operation + " expected=true actual=false"); }}
    string show(const Graph &g) {
        std::ostringstream out; out << "n=" << g.n << " directed=" << g.directed << " edges=";
        for (auto e : g.edges) { out << '(' << e.u << ',' << e.v << ',' << e.w << ')'; }
        return out.str();}
    // dp[mask][v] is the set of possible starting vertices of trails
    // ending at v and using exactly mask. No degree/connectivity theorem.
    vector<vector<uint>> trails(const Graph &g) {
        int m = int(g.edges.size());
        vector<vector<uint>> dp(1 << m, vector<uint>(g.n));
        for (int u = 0; u < g.n; ++u) { dp[0][u] = 1U << u; }
        for (int mask = 0; mask < (1 << m); ++mask) {
            for (int id = 0; id < m; ++id) {
                if ((mask >> id) & 1) { continue; }
                auto e = g.edges[id]; int next = mask | (1 << id);
                dp[next][e.v] |= dp[mask][e.u];
                if (!g.directed) { dp[next][e.u] |= dp[mask][e.v]; }}}
        return dp;}
    uint oracle(const Graph &g) {
        auto dp = trails(g); uint starts = 0;
        for (uint bits : dp.back()) { starts |= bits; }
        return starts;}
    template<typename G>
    void result(const G &g, const EulerTrailResult &r, int start, bool exists) {
        check(r.exists == exists, "edge-subset path existence start=" + std::to_string(start));
        if (!exists) {
            check(r.vertices.empty() && r.edges.empty() && r.arcs.empty(), "failure empty witnesses"); return;}
        check(r.edges.size() == g.edges.size() && r.arcs.size() == g.edges.size(), "edge witness lengths");
        check(r.vertices.size() == g.edges.size() + (g.n != 0), "vertex witness length");
        if (!g.n) { return; }
        if (start != -1) { check(r.vertices.front() == start, "requested start"); }
        if (g.edges.empty() && start == -1) { check(r.vertices == vector<int>{0}, "edgeless automatic start"); }
        vector<uint8_t> used(g.edges.size());
        for (int i = 0; i < int(r.edges.size()); ++i) {
            int id = r.edges[i], a = r.arcs[i];
            check(0 <= id && id < int(g.edges.size()) && !used[id], "each logical edge once"); used[id] = true;
            check(0 <= a && a < int(g.arcs.size()), "arc ID domain");
            auto e = g.arcs[a];
            check(e.id == id && e.from == r.vertices[i] && e.to == r.vertices[i + 1], "oriented arc/vertex certificate");}}
    // Smallest vertex sequence of a trail from each start (empty if none), by exhaustive memoized search.
    vector<vector<int>> smallest(const Graph &g) {
        int m = int(g.edges.size()), full = (1 << m) - 1;
        vector<vector<int>> state(1 << m, vector<int>(g.n, -1)), res(g.n);
        vector<vector<vector<int>>> best(1 << m, vector<vector<int>>(g.n));
        auto solve = [&](auto &&self, int mask, int v) -> bool {
            if (mask == full) { return true; }
            if (state[mask][v] != -1) { return state[mask][v]; }
            bool found = false; vector<int> cand;
            for (int id = 0; id < m; ++id) {
                if ((mask >> id) & 1) { continue; }
                auto e = g.edges[id];
                for (int dir = 0; dir < (g.directed ? 1 : 2); ++dir) {
                    int from = dir ? e.v : e.u, to = dir ? e.u : e.v, next = mask | (1 << id);
                    if (from != v || !self(self, next, to)) { continue; }
                    vector<int> seq{to}; seq.insert(seq.end(), best[next][to].begin(), best[next][to].end());
                    if (!found || seq < cand) { cand = seq; found = true; }}}
            state[mask][v] = found; best[mask][v] = cand; return found;};
        for (int u = 0; u < g.n; ++u) {
            if (solve(solve, 0, u)) { res[u] = {u}; res[u].insert(res[u].end(), best[0][u].begin(), best[0][u].end()); }}
        return res;}
    template<typename G>
    void graphCase(const G &g, uint starts, const vector<vector<int>> &lex) {
        result(g, eulerianTrail(g), -1, !g.n || starts);
        for (int start = 0; start < g.n; ++start) {
            result(g, eulerianTrail(g, start), start, (starts >> start) & 1);}
        if (lex.empty()) { return; }
        auto first = std::find_if(lex.begin(), lex.end(), [](const vector<int> &x) { return !x.empty(); });
        auto r = eulerianTrail(g, -1, true); result(g, r, -1, starts);
        check(r.vertices == (first == lex.end() ? vector<int>{} : *first), "lexicographic automatic start");
        for (int start = 0; start < g.n; ++start) {
            check(lex[start].empty() == !((starts >> start) & 1), "lexicographic search agrees with subset DP");
            r = eulerianTrail(g, start, true); result(g, r, start, (starts >> start) & 1);
            check(r.vertices == lex[start], "lexicographically smallest trail start=" + std::to_string(start));}}
    // The Lite forms on the lists of g's arcs.
    vector<vector<int>> heads(const Graph &g) {
        vector<vector<int>> adj(g.n);
        for (const auto &a : g.arcs) { adj[a.from].push_back(a.to); }
        return adj;}
    // The trail as edges of g not in used, each step any free copy.
    bool walks(const Graph &g, const vector<int> &vertices, map<pair<int, int>, int> &copies) {
        bool ok = !vertices.empty();
        for (int i = 1; i < int(vertices.size()); ++i) {
            pair<int, int> x(vertices[i - 1], vertices[i]);
            if (!g.directed && x.first > x.second) { swap(x.first, x.second); }
            ok = ok && copies[x]-- > 0;}
        return ok;}
    map<pair<int, int>, int> copiesOf(const Graph &g) {
        map<pair<int, int>, int> res;
        for (const auto &e : g.edges) { ++res[g.directed ? pair(e.u, e.v) : pair(min(e.u, e.v), max(e.u, e.v))]; }
        return res;}
    vector<int> labels(const Graph &g) {
        vector<int> id(g.n); iota(id.begin(), id.end(), 0);
        for (bool changed = true; changed;) {
            changed = false;
            for (const auto &e : g.edges) {
                int x = min(id[e.u], id[e.v]);
                if (id[e.u] != x || id[e.v] != x) { id[e.u] = id[e.v] = x; changed = true; }}}
        return id;}
    template<typename G>
    void orientationCase(const G &g) {
        auto arcs = eulerianOrientation(g); bool ok = arcs.size() == g.edges.size(); vector<int> out(g.n), degree(g.n);
        for (int e = 0; e < int(arcs.size()) && ok; ++e) {
            int a = arcs[e]; ok = 0 <= a && a < int(g.arcs.size()) && g.arcs[a].id == e;
            if (ok) { ++out[g.arcs[a].from]; --out[g.arcs[a].to]; ++degree[g.arcs[a].from]; ++degree[g.arcs[a].to]; }}
        check(ok, "orientation one arc per edge");
        for (int u = 0; u < g.n; ++u) { ok = ok && abs(out[u]) == degree[u] % 2; }
        check(ok, "orientation in and out differ by the degree's parity");}
    // Each trail of parts walks edges of g, every edge once in all; returns the trails that exist.
    int cover(const Graph &g, const vector<EulerTrailResult> &parts, const string &name) {
        vector<uint8_t> used(g.edges.size()); int res = 0; bool ok = true;
        for (const auto &t : parts) {
            if (!t.exists) { ok = ok && t.vertices.empty() && t.edges.empty() && t.arcs.empty(); continue; }
            ++res; ok = ok && !t.edges.empty() && t.arcs.size() == t.edges.size() && t.vertices.size() == t.edges.size() + 1;
            for (int i = 0; i < int(t.edges.size()) && ok; ++i) {
                int e = t.edges[i], a = t.arcs[i];
                ok = 0 <= e && e < int(used.size()) && !used[e] && 0 <= a && a < int(g.arcs.size()) && g.arcs[a].id == e
                     && g.arcs[a].from == t.vertices[i] && g.arcs[a].to == t.vertices[i + 1];
                if (ok) { used[e] = 1; }}}
        check(ok, name + " trail certificates"); return res;}
    void componentTrails(const Graph &g) {
        auto id = labels(g); vector<Graph> parts;
        for (int u = 0; u < g.n; ++u) {
            Graph part(g.n, g.directed);
            for (const auto &e : g.edges) { if (id[e.u] == u) { part.addEdge(e.u, e.v); }}
            if (id[u] == u && !part.edges.empty()) { parts.push_back(part); }}
        for (bool lexicographic : {false, true}) {
            auto r = eulerianTrails(g, lexicographic), c = eulerianTrails(CsrGraph(g), lexicographic);
            auto lite = eulerianTrailsLite(heads(g), lexicographic, g.directed);
            check(r.size() == parts.size() && c.size() == parts.size() && lite.size() == parts.size(), "one trail per component with edges");
            cover(g, r, "component"); cover(g, c, "CSR component"); auto copies = copiesOf(g);
            for (int i = 0; i < int(parts.size()); ++i) {
                bool exists = oracle(parts[i]); auto one = eulerianTrail(parts[i], -1, lexicographic);
                check(r[i].exists == exists && c[i].exists == exists && lite[i].exists == exists, "component trail existence by subset paths");
                check(r[i].vertices == one.vertices && c[i].vertices == one.vertices, "component trail equals its own eulerianTrail");
                if (!exists) { check(lite[i].vertices.empty(), "Lite component failure is empty"); continue; }
                check(lite[i].vertices.size() == parts[i].edges.size() + 1 && walks(g, lite[i].vertices, copies), "Lite component trail");
                if (lexicographic) { check(lite[i].vertices == one.vertices, "Lite component least trail"); }}}}
    void liteTrail(const Graph &g, uint starts, const vector<vector<int>> &lex) {
        for (int s = -1; s < g.n; ++s) {
            bool exists = s == -1 ? !g.n || starts : starts >> s & 1;
            for (bool lexicographic : {false, true}) {
                auto r = eulerianTrailLite(heads(g), s, lexicographic, g.directed); check(r.exists == exists, "Lite trail existence");
                if (!exists || !g.n) { check(r.vertices.empty(), "Lite trail without vertices"); continue; }
                auto copies = copiesOf(g);
                check(r.vertices.size() == g.edges.size() + 1 && walks(g, r.vertices, copies) && (s == -1 || r.vertices[0] == s), "Lite trail");
                if (lexicographic) { check(r.vertices == eulerianTrail(g, s, true).vertices, "Lite least trail"); }
                if (lexicographic && s != -1 && !lex.empty()) { check(r.vertices == lex[s], "Lite least trail by search"); }}}}
    // Fewest trails by the subset DP: least[mask] over the trails holding mask's lowest edge.
    void decompositionCase(const Graph &g) {
        int m = int(g.edges.size()); auto r = minimumTrailDecomposition(g); int k = cover(g, r, "decomposition"), covered = 0;
        for (const auto &t : r) { covered += int(t.edges.size()); }
        check(k == int(r.size()) && covered == m, "decomposition covers every edge");
        auto c = minimumTrailDecomposition(CsrGraph(g)); check(cover(g, c, "CSR decomposition") == k, "CSR decomposition size");
        auto id = labels(g); vector<int> odd(g.n, -1); int want = 0;
        for (const auto &e : g.edges) { odd[id[e.u]] = max(odd[id[e.u]], 0); }
        for (int u = 0; u < g.n; ++u) { if (g[u].size() % 2) { ++odd[id[u]]; }}
        for (int x : odd) { want += x == -1 ? 0 : max(1, x / 2); }
        check(k == want, "decomposition size by odd degrees");
        auto lite = minimumTrailDecompositionLite(heads(g)); auto copies = copiesOf(g); bool ok = int(lite.size()) == k; covered = 0;
        for (const auto &t : lite) { ok = ok && t.exists && t.vertices.size() > 1 && walks(g, t.vertices, copies); covered += int(t.vertices.size()) - 1; }
        check(ok && covered == m, "Lite decomposition");
        if (m > 8) { return; }
        auto dp = trails(g); vector<int> least(1 << m, m + 1); least[0] = 0;
        for (int mask = 1; mask < (1 << m); ++mask) {
            for (int s = mask; s; s = (s - 1) & mask) {
                if ((s & mask & -mask) && std::any_of(dp[s].begin(), dp[s].end(), [](uint x) { return x != 0; })) {
                    least[mask] = min(least[mask], least[mask ^ s] + 1);}}}
        check(k == least.back(), "decomposition size by subset paths");}
    // A circuit from s through every edge exists: the subset DP on up to 10 edges, else degrees and labels.
    bool circuit(const Graph &g, int s) {
        if (g.edges.empty()) { return true; }
        if (g.edges.size() <= 10) {
            auto last = trails(g).back();
            for (int u = 0; u < g.n; ++u) { if ((s == -1 || s == u) && (last[u] >> u & 1)) { return true; }}
            return false;}
        auto id = labels(g); int root = s == -1 ? id[g.edges[0].u] : id[s]; bool ok = true;
        for (int u = 0; u < g.n; ++u) { ok = ok && g[u].size() % 2 == 0 && (g[u].empty() || id[u] == root); }
        return ok && (s == -1 || !g[s].empty());}
    void augmentationCase(const Graph &g) {
        int n = g.n, m = int(g.edges.size());
        for (int s = -1; s < n; ++s) {
            auto r = s == -1 ? eulerianAugmentation(g) : eulerianAugmentation(g, s); Graph h = g; int k = int(r.size());
            check(r == eulerianAugmentation(CsrGraph(g), s), "CSR augmentation");
            for (auto [u, v] : r) { check(0 <= u && u < n && 0 <= v && v < n && u != v, "augmentation edge"); h.addEdge(u, v); }
            check(circuit(h, s), "augmented circuit from the start");
            if (n > 4 || m + k > 7 || !k) { continue; }
            // No k - 1 edges do: every multiset of vertex pairs.
            vector<pair<int, int>> possible;
            for (int u = 0; u < n; ++u) { for (int v = u + 1; v < n; ++v) { possible.push_back({u, v}); }}
            bool fewer = false; Graph x = g;
            auto add = [&](auto &&self, int i, int left, const Graph &y) -> void {
                if (!left) { fewer = fewer || circuit(y, s); return; }
                for (int j = i; j < int(possible.size()) && !fewer; ++j) {
                    Graph z = y; z.addEdge(possible[j].first, possible[j].second); self(self, j, left - 1, z);}};
            add(add, 0, k - 1, x); check(!fewer, "augmentation with fewer edges");}}
    void runCase(const Graph &g) {
        ++cases; context = show(g); uint starts = oracle(g);
        componentTrails(g);
        if (!g.directed) { orientationCase(g); orientationCase(CsrGraph(g)); decompositionCase(g); augmentationCase(g); }
        auto lex = g.n && g.edges.size() <= 8 ? smallest(g) : vector<vector<int>>{};
        graphCase(g, starts, lex); graphCase(CsrGraph(g), starts, lex); liteTrail(g, starts, lex);
        check(show(g) == context, "graph unchanged");}
    void exhaustive() {
        for (bool directed : {false, true}) {
            int bound = directed ? (mode == "quick" ? 2 : 3) : (mode == "quick" ? 3 : 4);
            for (int n = 0; n <= bound; ++n) {
                vector<pair<int, int>> possible;
                for (int u = 0; u < n; ++u) { for (int v = directed ? 0 : u; v < n; ++v) {
                    possible.emplace_back(u, v);}}
                for (int mask = 0; mask < (1 << int(possible.size())); ++mask) {
                    Graph g(n, directed);
                    for (int i = 0; i < int(possible.size()); ++i) {
                        if ((mask >> i) & 1) { g.addEdge(possible[i].first, possible[i].second); }}
                    runCase(g);}}
            for (int mask = 0; mask < (directed ? 81 : 27); ++mask) {
                Graph g(2, directed); int value = mask;
                for (int u = 0; u < 2; ++u) { for (int v = directed ? 0 : u; v < 2; ++v) {
                    for (int i = 0; i < value % 3; ++i) { g.addEdge(u, v); } value /= 3;}}
                runCase(g);}}
        cout << "PASS exhaustive looped directed/undirected graphs and multiplicity-2 graphs cases=" << cases << '\n';}
    void randomCases() {
        std::mt19937_64 rng(seed);
        int rounds = mode == "quick" ? 120 : mode == "full" ? 1500 : 10000;
        for (int trial = 0; trial < rounds; ++trial) {
            int n = 1 + int(rng() % 8), m = int(rng() % 11); Graph g(n, rng() & 1);
            int last = int(rng() % n);
            for (int i = 0; i < m; ++i) {
                int u = trial % 3 == 0 ? last : int(rng() % n), v = int(rng() % n);
                g.addEdge(u, v, i % 2 ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max()); last = v;}
            runCase(g);
            if (trial % 10 == 0) { runCase(g.reverse()); }}
        cout << "PASS random multigraphs/generated trails, reversal and extreme ignored weights rounds=" << rounds << '\n';}
    template<typename G>
    void largeCase(const G &g, bool cycle) {
        result(g, eulerianTrail(g), -1, true);
        result(g, eulerianTrail(g, 0), 0, true);
        result(g, eulerianTrail(g, g.n - 1), g.n - 1, cycle || !g.directed);}
    void boundaries() {
        int n = mode == "quick" ? 20000 : mode == "full" ? 200000 : 500000;
        for (bool directed : {false, true}) {
            Graph g(n, directed);
            for (int u = 1; u < n; ++u) { g.addEdge(u - 1, u); }
            context = "chain n=" + std::to_string(n) + " directed=" + std::to_string(directed);
            largeCase(g, false); largeCase(CsrGraph(g), false);
            g.addEdge(n - 1, 0); context = "cycle n=" + std::to_string(n) + " directed=" + std::to_string(directed);
            largeCase(g, true); largeCase(CsrGraph(g), true);
            g.addEdge(0, 0); result(g, eulerianTrail(g), -1, true);
            Graph disconnected(n + 2, directed);
            for (auto e : g.edges) { disconnected.addEdge(e.u, e.v, e.w); }
            disconnected.addEdge(n, n + 1); disconnected.addEdge(n + 1, n);
            context = "two edge-bearing components with valid degrees";
            result(disconnected, eulerianTrail(disconnected), -1, false);
            Graph reversed(n, directed);
            for (int u = n - 1; u >= 0; --u) { reversed.addEdge(u, (u + 1) % n); }
            if (!directed) { reversed.addEdge(0, n / 2); reversed.addEdge(n / 2, 0); }
            context = "lexicographic reversed-insertion cycle n=" + std::to_string(n) + " directed=" + std::to_string(directed);
            auto lex = eulerianTrail(CsrGraph(reversed), -1, true); result(reversed, lex, -1, true);
            vector<int> want;
            if (!directed) { want = {0, 1}; for (int u = 2; u <= n / 2; ++u) { want.push_back(u); } want.push_back(0); want.push_back(n / 2); }
            else { want = {0}; }
            for (int u = int(want.size()) == 1 ? 1 : n / 2 + 1; u < n; ++u) { want.push_back(u); }
            want.push_back(0);
            check(lex.vertices == want, "large lexicographic trail");}
        Graph fixture(6); fixture.addEdge(4, 4); fixture.addEdge(4, 5); fixture.addEdge(5, 4);
        runCase(fixture); auto copy = eulerianTrail(fixture); auto moved = std::move(copy);
        result(fixture, moved, -1, true); CsrGraph snapshot(fixture);
        fixture.addEdge(1, 2); runCase(fixture);
        result(snapshot, eulerianTrail(snapshot), -1, true);
        cout << "PASS stack-safe chains/cycles n=" << n << ", loop/isolates, disconnected balanced graphs and snapshot ownership\n";}
    // Many components on one long graph: closed cycles, chains and stars, in blocks of ten vertices.
    void largeOperations() {
        int blocks = mode == "quick" ? 2000 : mode == "full" ? 20000 : 50000, n = 10 * blocks; Graph g(n + 1); int trailsWant = 0, oddWant = 0;
        for (int b = 0; b < blocks; ++b) {
            int s = 10 * b;
            if (b % 3 == 0) { for (int i = 0; i < 10; ++i) { g.addEdge(s + i, s + (i + 1) % 10); } trailsWant += 1; oddWant += 2; }
            else if (b % 3 == 1) { for (int i = 1; i < 10; ++i) { g.addEdge(s + i - 1, s + i); } trailsWant += 1; oddWant += 2; }
            else { for (int i = 1; i < 10; ++i) { g.addEdge(s, s + i); } trailsWant += 5; oddWant += 10; }}
        context = "blocks n=" + std::to_string(n);
        auto r = eulerianTrails(g); check(int(r.size()) == blocks && cover(g, r, "blocks") == blocks - blocks / 3, "one trail per block, none for a star");
        auto d = minimumTrailDecomposition(g); check(int(d.size()) == trailsWant && cover(g, d, "block decomposition") == trailsWant, "block decomposition size");
        check(int(minimumTrailDecompositionLite(heads(g)).size()) == trailsWant && int(eulerianTrailsLite(heads(g)).size()) == blocks, "Lite block sizes");
        orientationCase(g); orientationCase(CsrGraph(g));
        for (int s : {-1, n}) {
            auto a = eulerianAugmentation(g, s); check(2 * int(a.size()) == oddWant + (s == n ? 2 : 0), "block augmentation size"); Graph h = g;
            for (auto [u, v] : a) { h.addEdge(u, v); }
            auto t = eulerianTrail(h, s); check(t.exists && t.vertices[0] == t.vertices.back() && (s == -1 || t.vertices[0] == s), "block augmentation circuit");}
        cout << "PASS large component trails, decompositions, augmentations and orientations n=" << n << '\n';}
    // Inputs outside the domain without assertions: every call ends in bounds, whatever it returns.
#ifdef NDEBUG
    void unchecked() {
        context = "unchecked"; Graph star(4, true);
        for (int v : {1, 2, 3}) { star.addEdge(0, v); }
        minimumTrailDecomposition(star); eulerianOrientation(star); eulerianAugmentation(star);
        for (const vector<vector<int>> &adj : {vector<vector<int>>{{1}, {}}, vector<vector<int>>{{0}}, vector<vector<int>>{{1, 1}, {}}, vector<vector<int>>{{1}, {2}, {0}}}) {
            eulerianTrailsLite(adj); minimumTrailDecompositionLite(adj);}
        check(minimumTrailDecompositionLite({{1}, {2}, {0}}).empty(), "no trail on a directed triangle");
        cout << "PASS calls outside the domain end without assertions\n";}
#else
    void unchecked() {}
#endif
    void printing() {
        context = "printing"; Graph g(3); g.addPath({2, 0, 1}); auto r = eulerianTrail(g);
        check(printOf(EulerTrailResult{}) == "1\n\n\n", "empty EulerTrailResult <<");
        check(printOf(r) == "1\n1 0 2\n1 0\n3 1", "EulerTrailResult <<");
        check(viewOf(r) == "exists: 1\nvertices: {1, 0, 2}\nedges: {1, 0}\narcs: {3, 1}\n", "EulerTrailResult hook");
        check(viewOf(eulerianTrailLite(heads(g))) == "exists: 1\nvertices: {1, 0, 2}\n", "EulerTrailResultLite hook");
        cout << "PASS printing: << and debugView of EulerTrailResult and its Lite form\n";}
    void invalid(const string &name) {
        if (name == "negative-start") { eulerianTrail(Graph(2), -2); }
        else if (name == "high-start") { eulerianTrail(Graph(2), 2); }
        else if (name == "empty-start") { eulerianTrail(Graph(0), 0); }
        else if (name == "orientation-directed") { eulerianOrientation(Graph(2, true)); }
        else if (name == "decomposition-directed") { minimumTrailDecomposition(Graph(2, true)); }
        else if (name == "augmentation-directed") { eulerianAugmentation(Graph(2, true)); }
        else if (name == "augmentation-start") { eulerianAugmentation(Graph(2), 2); }
        else if (name == "lite-start") { eulerianTrailLite({{}, {}}, 2); }
        else if (name == "lite-trails-start") { eulerianTrailsLite({{1}, {0}}, false, false, 2); }
        else if (name == "lite-decomposition-head") { minimumTrailDecompositionLite({{2}, {}}); }
        else if (name == "lite-head") { eulerianTrailsLite({{2}, {}}); }
        else if (name == "lite-one-list") { eulerianTrailsLite({{1, 1}, {}}); }
        else { throw std::runtime_error("unknown invalid probe " + name); }}
} // namespace

int main(int argc, char **argv) {
    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--mode") { mode = argv[++i]; }
            else if (arg == "--seed") { seed = std::stoull(argv[++i]); }
            else if (arg == "--invalid") { invalid(argv[++i]); return 2; }}
        exhaustive(); randomCases(); boundaries(); largeOperations(); unchecked(); printing();
        cout << "PASS Euler seed=" << seed << " mode=" << mode << " cases=" << cases << " checks=" << checks << '\n';} catch (const std::exception &e) {
        cerr << "FAIL Euler seed=" << seed << " mode=" << mode << ' ' << e.what() << '\n'; return 1;}}
