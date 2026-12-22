#include "../../01-Core/01-template.hpp"
// A stream << for lll, declared before the recorder of 00-print.hpp, writes the weights the hooks report.
ostream &operator<<(ostream &os, lll x);
#include "../00-print.hpp"
#include "../../04-Graphs/007-lca.hpp"
#include "../../04-Graphs/007-lca_lite.hpp"
#include "../../02-Data Structures/000-monoids.hpp"

static ulng seed = 20260927;
static lng checks = 0;
constexpr lng LNG_MAX = std::numeric_limits<lng>::max();
static string context;

string show(lll x) {
    if (!x) { return "0"; }
    bool neg = x < 0; ulll u = neg ? ulll(0) - ulll(x) : ulll(x); string s;
    while (u) { s += char('0' + u % 10); u /= 10; }
    if (neg) { s += '-'; } reverse(s.begin(), s.end()); return s;}
void require(bool ok, const string &op, const string &want = "true", const string &got = "false") {
    ++checks;
    if (!ok) { throw std::runtime_error(context + " operation=" + op + " expected=" + want + " actual=" + got); }}
void expect(int got, int want, const string &op) { require(got == want, op, std::to_string(want), std::to_string(got)); }
ostream &operator<<(ostream &os, lll x) { return os << show(x); }
// The message is built on failure only.
template<class T, class F>
void same(const T &got, const T &want, F op) {
    ++checks;
    if (!(got == want)) {
        std::ostringstream a, b;
        if constexpr (std::is_same_v<T, pair<int, int>>) { a << want.first << ',' << want.second; b << got.first << ',' << got.second; }
        else { a << want; b << got; }
        --checks; require(false, op(), a.str(), b.str());}}

struct OpenEuler : EulerLCA { using EulerLCA::EulerLCA; using EulerLCA::height; };

// The free functions of the header, or their Lite forms on a Lite structure: one test function serves both.
template<class L> constexpr bool LITE = std::is_base_of_v<ForestLite, L>;
template<class L> int meetOf(const L &t, int a, int b, int c) {
    if constexpr (LITE<L>) { return meetLite(t, a, b, c); } else { return meet(t, a, b, c); }}
template<class L> int setOf(const L &t, const vector<int> &vs) {
    if constexpr (LITE<L>) { return lcaSetLite(t, vs); } else { return lcaSet(t, vs); }}
template<class L> pair<int, int> sharedOf(const L &t, int a, int b, int c, int d) {
    if constexpr (LITE<L>) { return pathIntersectionLite(t, a, b, c, d); } else { return pathIntersection(t, a, b, c, d); }}
vector<vector<pair<int, lng>>> weighted(const Graph &g) {
    vector<vector<pair<int, lng>>> adj(g.n);
    for (int u = 0; u < g.n; ++u) { for (int a : g[u]) { adj[u].push_back({g.arcs[a].to, g.arcs[a].w}); }}
    return adj;}
vector<vector<int>> plain(const Graph &g) {
    vector<vector<int>> adj(g.n);
    for (int u = 0; u < g.n; ++u) { for (int a : g[u]) { adj[u].push_back(g.arcs[a].to); }}
    return adj;}

// BFS independently constructs rooted parent chains and unique undirected paths.
struct Oracle {
    vector<vector<pair<int, lng>>> adj;
    vector<int> parent, depth, component;
    explicit Oracle(const Graph &g, int root = -1) : adj(g.n), parent(g.n, -2), depth(g.n), component(g.n) {
        for (auto e : g.edges) { adj[e.u].push_back({e.v, e.w}); adj[e.v].push_back({e.u, e.w}); }
        auto bfs = [&](int r) {
            vector<int> q{r}; parent[r] = -1; component[r] = r;
            for (int i = 0; i < int(q.size()); ++i) {
                int u = q[i];
                for (auto [v, w] : adj[u]) {
                    (void)w;
                    if (parent[v] != -2) { continue; }
                    parent[v] = u; depth[v] = depth[u] + 1; component[v] = r; q.push_back(v);}}};
        if (root != -1) { bfs(root); }
        for (int u = 0; u < g.n; ++u) { if (parent[u] == -2) { bfs(u); }}}
    int ancestor(int u, lng k) const {
        while (k && u != -1) { --k; u = parent[u]; }
        return u;}
    int lca(int u, int v) const {
        set<int> seen;
        for (; u != -1; u = parent[u]) { seen.insert(u); }
        for (; v != -1 && !seen.count(v); v = parent[v]) {}
        return v;}
    pair<vector<int>, lll> path(int u, int v) const {
        vector<int> prev(adj.size(), -2), q{u}; vector<lll> weight(adj.size()); prev[u] = -1;
        for (int i = 0; i < int(q.size()); ++i) {
            int a = q[i];
            for (auto [b, w] : adj[a]) {
                if (prev[b] != -2) { continue; }
                prev[b] = a; weight[b] = weight[a] + lll(w); q.push_back(b);}}
        if (prev[v] == -2) { return {{}, 0}; }
        vector<int> result;
        for (int a = v; a != -1; a = prev[a]) { result.push_back(a); }
        reverse(result.begin(), result.end()); return {result, weight[v]};}
};

using Paths = vector<vector<pair<vector<int>, lll>>>;
string pairOf(int u, int v) { return " u=" + std::to_string(u) + " v=" + std::to_string(v); }

// Every query of one structure on every vertex pair, against the BFS parent walks, paths and rerooted oracles.
template<class L>
void structure(const string &name, const L &t, const Oracle &oracle, const vector<Oracle> &reroots, const Paths &path) {
    int n = int(oracle.parent.size());
    expect(t.n, n, name + " n");
    require(t.parent == oracle.parent && t.dep == oracle.depth && t.component == oracle.component, name + " rooted metadata against BFS");
    for (int u = 0; u < n; ++u) {
        if constexpr (requires { t.kthAncestor(u, 0); }) {
            for (int k = 0; k <= oracle.depth[u] + 1; ++k) {
                same(t.kthAncestor(u, k), oracle.ancestor(u, k), [&] { return name + " kthAncestor u=" + std::to_string(u) + " k=" + std::to_string(k); });}
            expect(t.kthAncestor(u, LNG_MAX), -1, name + " huge missing ancestor");}
        for (int v = 0; v < n; ++v) {
            int want = oracle.lca(u, v); const auto &[p, weight] = path[u][v]; int length = int(p.size()) - 1;
            auto at = [&](const char *op) { return [&, op] { return name + ' ' + op + pairOf(u, v); }; };
            same(t.lca(u, v), want, at("lca"));
            same(t.isAncestor(u, v), want == u, at("isAncestor"));
            same(t.component[u] == t.component[v] && t.t_in[u] <= t.t_in[v] && t.t_in[v] <= t.t_out[u], want == u, at("inclusive subtree interval"));
            same(t.distance(u, v), length, at("distance"));
            lll out = 123456789;
            same(t.distanceWeighted(u, v, out), length != -1, at("weighted connection status"));
            same(out, length == -1 ? lll(123456789) : weight, at("exact weight, unchanged when missing"));
            if constexpr (requires { t.jump(u, v, 0); }) {
                for (int k = 0; k <= length + 1; ++k) { same(t.jump(u, v, k), k <= length ? p[k] : -1, at("jump")); }
                same(t.jump(u, v, LNG_MAX), -1, at("huge missing jump"));}
            for (int r = 0; r < int(reroots.size()); ++r) {
                int expected = oracle.component[u] == oracle.component[r] ? reroots[r].lca(u, v) : -1;
                same(t.rerootedLCA(u, v, r), expected, [&] { return name + " rerootedLCA" + pairOf(u, v) + " r=" + std::to_string(r); });}}}}

// Noncommutative string folds of a fold over vertex labels and one over edge labels, against explicit BFS paths.
template<class L>
void folds(const string &name, const L &vertex, const L &edges, const Paths &path, const vector<string> &label, const vector<string> &edge,
           const Oracle &oracle) {
    int n = int(label.size());
    for (int u = 0; u < n; ++u) {
        for (int v = 0; v < n; ++v) {
            const auto &p = path[u][v].first; string want = p.empty() ? "" : label[p[0]], ewant;
            for (int i = 1; i < int(p.size()); ++i) {
                want += label[p[i]]; ewant += edge[oracle.parent[p[i]] == p[i - 1] ? p[i] : p[i - 1]];}
            auto [ok, got] = vertex.pathFold(u, v);
            require(ok == !p.empty() && got == want, name + " vertex pathFold" + pairOf(u, v), want, got);
            auto [eok, egot] = edges.pathFold(u, v, true);
            require(eok == !p.empty() && egot == ewant, name + " edge pathFold" + pairOf(u, v), ewant, egot);}}}

// Path intersections, medians and set LCAs of every structure against explicit BFS paths and parent walks.
template<class... Ls>
void sets(const Graph &g, int root, const Oracle &oracle, const Paths &path, const Ls &...ts) {
    std::mt19937_64 rng(seed ^ ulng(g.n * 1000003 + root));
    int total = g.n * g.n * g.n * g.n, quads = g.n <= 5 && root == -1 ? total : !g.n ? 0 : root == -1 ? 100 : 10;
    for (int i = 0; i < quads; ++i) {
        int code = quads == total ? i : int(rng() % ulng(total)), a = code % g.n, b = code / g.n % g.n;
        int c = code / g.n / g.n % g.n, d = code / g.n / g.n / g.n;
        const auto &p = path[a][b].first, &q = path[c][d].first; pair<int, int> want{-1, -1};
        vector<int> common;
        for (int x : q) { if (std::find(p.begin(), p.end(), x) != p.end()) { common.push_back(x); }}
        if (!common.empty()) { want = {common.front(), common.back()}; }
        auto quad = [&] { return "pathIntersection" + pairOf(a, b) + pairOf(c, d); };
        (same(sharedOf(ts, a, b, c, d), want, quad), ...);}
    // Vertex bitmasks (n <= 18 here) of every explicit path and of every parent-walk ancestor chain.
    vector<vector<ulng>> on(g.n, vector<ulng>(g.n)); vector<ulng> above(g.n);
    for (int u = 0; u < g.n; ++u) {
        for (int x = u; x != -1; x = oracle.parent[x]) { above[u] |= 1ULL << x; }
        for (int v = 0; v < g.n; ++v) { for (int x : path[u][v].first) { on[u][v] |= 1ULL << x; }}}
    for (int a = 0; a < g.n; ++a) { for (int b = 0; b < g.n; ++b) { for (int c = 0; c < g.n; ++c) {
        auto triple = [&] { return "meet" + pairOf(a, b) + " c=" + std::to_string(c); };
        ulng common = on[a][b] & on[b][c] & on[a][c]; int want = -1;
        if (!path[a][b].first.empty() && !path[b][c].first.empty()) {
            same(std::popcount(common), 1, [&] { return "median oracle unique common vertex, " + triple(); }); want = std::countr_zero(common);}
        (same(meetOf(ts, a, b, c), want, triple), ...);}}}
    int count = g.n <= 6 ? 1 << g.n : 200;
    for (int i = 0; i < count; ++i) {
        vector<int> vs;
        if (g.n <= 6) { for (int u = 0; u < g.n; ++u) { if (i >> u & 1) { vs.push_back(u); }}}
        else { for (int k = int(rng() % 6); k--;) { vs.push_back(int(rng() % ulng(g.n))); }}
        ulng common = ~0ULL; int want = -1;
        for (int u : vs) { common &= above[u]; }
        for (int x = 0; x < g.n && !vs.empty(); ++x) {
            if (common >> x & 1 && (want == -1 || oracle.depth[x] > oracle.depth[want])) { want = x; }}
        vector<int> twisted(vs.rbegin(), vs.rend());
        if (!vs.empty()) { twisted.push_back(vs.back()); }
        auto set = [&] { string s = "lcaSet vs="; for (int u : vs) { s += std::to_string(u) + ","; } return s; };
        for (const auto &w : {vs, twisted}) { (same(setOf(ts, w), want, set), ...); }}}

template<class F>
void offline(const string &name, F solve, vector<pair<int, int>> queries, vector<int> answers) {
    require(solve(queries) == answers, name + " all pairs vs independent ancestor intersections");
    reverse(queries.begin(), queries.end()); reverse(answers.begin(), answers.end());
    if (!queries.empty()) { queries.push_back(queries[0]); answers.push_back(answers[0]); }
    require(solve(queries) == answers, name + " reordered and duplicated queries");
    require(solve({}).empty(), name + " empty query batch");}

template<class L>
void values(const string &name, const L &t, const Oracle &oracle) {
    L copied = t, moved = std::move(copied); copied = moved;
    if (t.n) { expect(copied.lca(0, t.n - 1), oracle.lca(0, t.n - 1), name + " copy/move assignment"); }}

template<class A, class B>
bool sameForest(const A &a, const B &b) {
    return a.parent == b.parent && a.component == b.component && a.dep == b.dep && a.t_in == b.t_in && a.t_out == b.t_out && a.order == b.order;}

void verify(const Graph &g, int root) {
    context = "n=" + std::to_string(g.n) + " root=" + std::to_string(root) + " edges=";
    for (auto e : g.edges) { context += "(" + std::to_string(e.u) + "," + std::to_string(e.v) + "," + show(e.w) + ")"; }
    LCA binary(g, root), csr_binary(CsrGraph(g), root); OpenEuler euler(g, root), csr_euler(CsrGraph(g), root);
    SparseTableLCA sparse(g, root), csr_sparse(CsrGraph(g), root);
    Oracle oracle(g, root); vector<pair<int, int>> queries; vector<int> answers;
    require(sameForest(csr_binary, binary) && sameForest(euler, binary) && sameForest(sparse, binary) && sameForest(csr_sparse, binary)
        && csr_binary.parent_edge == binary.parent_edge && euler.tour == csr_euler.tour && sparse.root == binary.root, "structure and CSR metadata parity");
    expect(binary.timer, g.n, "timer covers forest"); expect(binary.l, std::bit_width(uint(max(1, g.n))) - 1, "lifting levels");
    expect(binary.root, root == -1 && g.n ? 0 : root, "preferred root metadata");
    expect(int(euler.tour.size()), 2 * g.n + 1, "Euler virtual-root tour length");
    for (int i = 1; i < int(euler.tour.size()); ++i) {
        expect(abs(euler.height(i) - euler.height(i - 1)), 1, "FCB plus/minus-one invariant");}
    vector<Oracle> reroots;
    for (int r = 0; r < g.n; ++r) { reroots.emplace_back(g, r); }
    Paths path(g.n);
    for (int u = 0; u < g.n; ++u) {
        for (int v = 0; v < g.n; ++v) {
            path[u].push_back(oracle.path(u, v)); queries.push_back({u, v}); answers.push_back(oracle.lca(u, v));
            same(csr_binary.lca(u, v), answers.back(), [&] { return "CSR binary lca" + pairOf(u, v); });
            same(csr_euler.lca(u, v), answers.back(), [&] { return "CSR Euler lca" + pairOf(u, v); });
            same(csr_sparse.lca(u, v), answers.back(), [&] { return "CSR sparse-table lca" + pairOf(u, v); });}}
    structure("LCA", binary, oracle, reroots, path); structure("EulerLCA", euler, oracle, reroots, path);
    structure("SparseTableLCA", sparse, oracle, reroots, path);
    auto key = [](int u, int v) { return std::to_string(min(u, v)) + "-" + std::to_string(max(u, v)) + ","; };
    vector<string> label(g.n), edge(g.n);
    for (int u = 0; u < g.n; ++u) {
        label[u] = std::to_string(u) + ","; edge[u] = oracle.parent[u] < 0 ? "R" : key(u, oracle.parent[u]);}
    auto cat = [](const string &x, const string &y) { return x + y; };
    LCAFold vertex(g, label, Monoid{string(), cat}, root), edges(CsrGraph(g), edge, Monoid{string(), cat}, root);
    bool folded = g.n <= 4 || g.n > 6 || root <= 0 || root == g.n - 1;
    if (folded) { folds("LCAFold", vertex, edges, path, label, edge, oracle); }
    offline("lcaOffline", [&](const vector<pair<int, int>> &q) { return lcaOffline(g, q, root); }, queries, answers);
    offline("CSR lcaOffline", [&](const vector<pair<int, int>> &q) { return lcaOffline(CsrGraph(g), q, root); }, queries, answers);
    values("LCA", binary, oracle); values("EulerLCA", euler, oracle); values("SparseTableLCA", sparse, oracle);
    // The Lite forms: the same test functions, and fields identical to the header's.
    auto adj = weighted(g); auto lists = plain(g);
    LCALite lbinary(adj, root); EulerLCALite leuler(adj, root); SparseTableLCALite lsparse(adj, root);
    LCAFoldLite lvertex(adj, label, cat, string(), root), ledges(lists, edge, cat, string(), root);
    require(sameForest(lbinary, binary) && sameForest(leuler, binary) && sameForest(lsparse, binary) && sameForest(LCALite(lists, root), binary)
        && sameForest(lvertex, binary) && sameForest(ledges, binary) && lbinary.weight == binary.weight && (g.n == 0 || lbinary.up == binary.up), "Lite fields equal the header's");
    structure("LCALite", lbinary, oracle, reroots, path); structure("EulerLCALite", leuler, oracle, reroots, path);
    structure("SparseTableLCALite", lsparse, oracle, reroots, path);
    if (folded) { folds("LCAFoldLite", lvertex, ledges, path, label, edge, oracle); }
    offline("lcaOfflineLite", [&](const vector<pair<int, int>> &q) { return lcaOfflineLite(lists, q, root); }, queries, answers);
    values("LCALite", lbinary, oracle); values("EulerLCALite", leuler, oracle); values("SparseTableLCALite", lsparse, oracle);
    sets(g, root, oracle, path, binary, vertex, static_cast<const EulerLCA &>(euler), sparse, lbinary, lvertex, leuler, lsparse);}

void exhaustive(const string &mode) {
    int bound = mode == "quick" ? 4 : 6, cases = 0;
    for (int n = 0; n <= bound; ++n) {
        vector<pair<int, int>> slots;
        for (int u = 0; u < n; ++u) { for (int v = u + 1; v < n; ++v) { slots.push_back({u, v}); }}
        for (uint mask = 0; mask < (1U << slots.size()); ++mask) {
            vector<vector<bool>> reach(n, vector<bool>(n)); Graph g(n); bool forest = true;
            for (int i = 0; i < int(slots.size()); ++i) { if (mask >> i & 1U) {
                auto [u, v] = slots[i]; reach[u][v] = reach[v][u] = true; g.addEdge(u, v);}}
            // A simple component is acyclic iff edges = vertices-1.
            for (int k = 0; k < n; ++k) { for (int u = 0; u < n; ++u) { for (int v = 0; v < n; ++v) {
                reach[u][v] = reach[u][v] || (reach[u][k] && reach[k][v]);}}}
            int components = 0;
            for (int u = 0; u < n; ++u) {
                bool first = true; for (int v = 0; v < u; ++v) { first = first && !reach[u][v]; }
                components += first;}
            forest = int(g.edges.size()) == n - components;
            if (!forest) { continue; }
            for (int root = -1; root < n; ++root) { verify(g, root); ++cases; }}}
    std::cout << "PASS exhaustive labeled forests through n=" << bound << " root-cases=" << cases << '\n';}
void adjacency() {
    context = "unsorted adjacency lists through Graph::fromAdjacency";
    vector<vector<int>> zero{{1}, {2, 0}, {1}}, one{{}, {2}, {3, 1}, {2}};
    LCA a(Graph::fromAdjacency(zero), 0), b(Graph::fromAdjacency(one), 1), empty(Graph::fromAdjacency(vector<vector<int>>{}));
    expect(a.lca(0, 2), 0, "zero-based lists"); expect(a.kthAncestor(2, 2), 0, "zero-based kth ancestor");
    expect(b.lca(2, 3), 2, "one-based lists"); expect(b.kthAncestor(3, 2), 1, "one-based kth ancestor");
    expect(b.lca(0, 3), -1, "one-based unused vertex 0 isolated"); expect(b.n, 4, "vertex count is the list count");
    expect(empty.n, 0, "empty lists");
    Graph g(3); g.addEdge(0, 1); LCA snapshot(g); EulerLCA esnapshot(g); SparseTableLCA ssnapshot(g); g.addEdge(1, 2);
    expect(snapshot.lca(0, 2), -1, "binary owning snapshot after input mutation");
    expect(esnapshot.lca(0, 2), -1, "Euler owning snapshot after input mutation");
    expect(ssnapshot.lca(0, 2), -1, "sparse-table owning snapshot after input mutation");
    snapshot = LCA(g); esnapshot = EulerLCA(g); ssnapshot = SparseTableLCA(g);
    expect(snapshot.lca(0, 2), 0, "binary rebuild by assignment"); expect(esnapshot.lca(0, 2), 0, "Euler rebuild by assignment");
    expect(ssnapshot.lca(0, 2), 0, "sparse-table rebuild by assignment");
    context = "named lcaSet/meet cases on edges (0,1),(1,2),(3,4) rooted at 2";
    Graph h(6); h.addEdge(0, 1); h.addEdge(1, 2); h.addEdge(3, 4); SparseTableLCA t(h, 2), none{Graph(0)}, single{Graph(1)};
    expect(lcaSet(t, {}), -1, "empty set"); expect(lcaSet(none, {}), -1, "empty set on empty forest");
    expect(lcaSet(t, {0}), 0, "singleton set"); expect(lcaSet(single, {0, 0}), 0, "singleton forest duplicates");
    expect(lcaSet(t, {0, 0, 1, 0}), 1, "duplicates"); expect(lcaSet(t, {0, 4}), -1, "cross-component pair");
    expect(lcaSet(t, {5, 5}), 5, "isolated vertex duplicates"); expect(lcaSet(t, {0, 1, 3}), -1, "cross-component tail");
    expect(meet(t, 0, 2, 1), 1, "median on a path"); expect(meet(t, 0, 0, 2), 0, "repeated median vertex");
    expect(meet(t, 0, 1, 3), -1, "cross-component median"); expect(meet(single, 0, 0, 0), 0, "singleton median");
    std::cout << "PASS adjacency lists, snapshot lifetime, rebuild and named set/median cases\n";}
void randomized(const string &mode) {
    std::mt19937_64 rng(seed); int count = mode == "quick" ? 40 : mode == "full" ? 350 : 2500;
    array<lng, 7> weights{std::numeric_limits<lng>::min(), std::numeric_limits<lng>::max(), -100, -1, 0, 1, 100};
    for (int i = 0; i < count; ++i) {
        int n = 1 + int(rng() % 18); Graph g(n); vector<int> perm(n); iota(perm.begin(), perm.end(), 0);
        std::shuffle(perm.begin(), perm.end(), rng);
        for (int u = 1; u < n; ++u) { if (rng() % 5) { g.addEdge(perm[u], perm[rng() % u], weights[rng() % weights.size()]); }}
        verify(g, int(rng() % (n + 1)) - 1);}
    std::cout << "PASS seeded weighted forests count=" << count << '\n';}
void shapes(const string &mode) {
    std::mt19937_64 rng(seed + 1);
    for (int n : {7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 255, 256, 511, 512, 1023, 1024}) {
        for (int shape = 0; shape < 5; ++shape) {
            Graph g(n);
            for (int u = 1; u < n; ++u) {
                if (shape == 4 && u % 7 == 0) { continue; }
                int p = shape == 0 ? u - 1 : shape == 1 ? 0 : shape == 2 ? (u - 1) / 2 : int(rng() % u);
                g.addEdge(u, p, u % 2 ? std::numeric_limits<lng>::max() : std::numeric_limits<lng>::min());}
            Oracle oracle(g); auto adj = weighted(g);
            context = "FCB boundary n=" + std::to_string(n) + " shape=" + std::to_string(shape);
            vector<pair<int, int>> queries; vector<int> answers;
            for (int i = 0; i < 1000; ++i) {
                int u = int(rng() % n), v = int(rng() % n);
                queries.push_back({u, v}); answers.push_back(oracle.lca(u, v));}
            auto boundary = [&](const string &name, const auto &t) {
                for (int i = 0; i < 1000; ++i) {
                    same(t.lca(queries[i].first, queries[i].second), answers[i], [&] { return name + " boundary" + pairOf(queries[i].first, queries[i].second); });}};
            boundary("LCA", LCA(g)); boundary("EulerLCA", EulerLCA(g)); boundary("SparseTableLCA", SparseTableLCA(g));
            boundary("LCALite", LCALite(adj)); boundary("EulerLCALite", EulerLCALite(adj)); boundary("SparseTableLCALite", SparseTableLCALite(adj));
            require(lcaOffline(g, queries) == answers && lcaOfflineLite(adj, queries) == answers, "Tarjan boundary oracle");}}
    int n = mode == "quick" ? 2000 : mode == "full" ? 200000 : 500000;
    Graph g(n); for (int u = 1; u < n; ++u) { g.addEdge(u - 1, u, std::numeric_limits<lng>::max()); }
    context = "deep chain n=" + std::to_string(n); auto adj = weighted(g);
    auto deep = [&](const string &name, const auto &t) {
        for (int i = 0; i < 20000; ++i) {
            int u = int(rng() % n), v = int(rng() % n), r = int(rng() % n);
            auto at = [&](const char *op) { return [&, op] { return "deep " + name + ' ' + op + pairOf(u, v) + " r=" + std::to_string(r); }; };
            same(t.lca(u, v), min(u, v), at("lca")); same(t.distance(u, v), abs(u - v), at("distance"));
            array<int, 3> points{u, v, r}; sort(points.begin(), points.end());
            same(t.rerootedLCA(u, v, r), points[1], at("rerootedLCA")); same(meetOf(t, r, u, v), points[1], at("meet"));
            vector<int> vs{u, v, r, int(rng() % n)}; vs.resize(1 + rng() % 4);
            same(setOf(t, vs), *min_element(vs.begin(), vs.end()), at("lcaSet"));
            bool overlap = max(u, v) >= min(n - 1 - u, n - 1 - v) && min(u, v) <= max(n - 1 - u, n - 1 - v);
            same(sharedOf(t, u, v, n - 1 - u, n - 1 - v).first != -1, overlap, at("interval intersection"));}
        lll out = 0;
        require(t.distanceWeighted(0, n - 1, out) && out == lll(n - 1) * LNG_MAX, "deep exact wide sum, " + name);
        out = 0; require(t.distanceWeighted(n - 1, 0, out) && out == lll(n - 1) * LNG_MAX, "deep exact wide sum backwards, " + name);
        if constexpr (requires { t.jump(0, 0, 0); }) { expect(t.jump(n - 1, 0, n - 1), 0, "deep jump to endpoint, " + name); }};
    deep("LCA", LCA(g)); deep("EulerLCA", EulerLCA(g)); deep("SparseTableLCA", SparseTableLCA(g));
    deep("LCALite", LCALite(adj)); deep("EulerLCALite", EulerLCALite(adj)); deep("SparseTableLCALite", SparseTableLCALite(adj));
    auto counts = [&](const string &name, const auto &fold) {
        for (int i = 0; i < 2000; ++i) {
            int u = int(rng() % n), v = int(rng() % n);
            require(fold.pathFold(u, v) == pair<bool, lng>{true, abs(u - v) + 1}, "deep vertex pathFold, " + name);
            require(fold.pathFold(u, v, true) == pair<bool, lng>{true, abs(u - v)}, "deep edge pathFold, " + name);}};
    counts("LCAFold", LCAFold(g, vector<lng>(n, 1), Sum<lng>{}));
    counts("LCAFoldLite", LCAFoldLite<lng>(adj, vector<lng>(n, 1), [](lng x, lng y) { return x + y; }, 0));
    vector<pair<int, int>> ends{{0, n - 1}, {n - 1, n - 1}, {n / 2, n - 1}};
    require(lcaOffline(g, ends) == vector<int>({0, n - 1, n / 2}) && lcaOfflineLite(adj, ends) == vector<int>({0, n - 1, n / 2}), "deep Tarjan stack safety");
    // Runtime state: path counts modulo a captured modulus on the chain (vertex i holds i).
    for (lng mod : {lng(7), lng(1000000007)}) {
        vector<lng> w(n); std::iota(w.begin(), w.end(), lng(0));
        auto add = [mod](lng x, lng y) { return (x + y) % mod; };
        auto stateful = [&](const string &name, const auto &fold) {
            for (int i = 0; i < 500; ++i) {
                lng u = lng(rng() % ulng(n)), v = lng(rng() % ulng(n)), lo = min(u, v), hi = max(u, v);
                require(fold.pathFold(int(u), int(v)).second == lng(lll(lo + hi) * (hi - lo + 1) / 2 % mod), "stateful pathFold, " + name);}};
        stateful("LCAFold", LCAFold(g, w, Monoid{lng(0), add})); stateful("LCAFoldLite", LCAFoldLite(adj, w, add, 0));}
    std::cout << "PASS FCB block boundaries, adversarial shapes and iterative chain n=" << n << '\n';}
// Printing (05-testing.md, Coverage): the parents, then the labels of a fold, and every field of the hooks.
void printing() {
    context = "printing";
    Graph g(5); g.addEdge(1, 0, 7); g.addEdge(2, 1, -LNG_MAX); g.addEdge(3, 4, 2);
    const string fields = "component: {2, 2, 2, 3, 3}\ndep: {2, 1, 0, 0, 1}\nt_in: {2, 1, 0, 3, 4}\nt_out: {2, 2, 2, 4, 4}\n"
        "weight: {-9223372036854775800, -9223372036854775807, 0, 0, 2}\n";
    const string view = "parent: {1, 2, -1, -1, 3}\nparent_edge: {0, 1, -1, -1, 2}\n" + fields, lview = "parent: {1, 2, -1, -1, 3}\n" + fields;
    const string none = "component: {}\ndep: {}\nt_in: {}\nt_out: {}\nweight: {}\n";
    auto text = [&](const string &name, const auto &t, const auto &empty) {
        require(printOf(t) == "1 2 -1 -1 3" && printOf(empty) == "", name + " <<", "1 2 -1 -1 3", printOf(t));
        require(viewOf(t) == view && viewOf(empty) == "parent: {}\nparent_edge: {}\n" + none, name + " hook", view, viewOf(t));};
    text("LCA", LCA(g, 2), LCA(Graph(0))); text("EulerLCA", EulerLCA(g, 2), EulerLCA(Graph(0)));
    text("SparseTableLCA", SparseTableLCA(g, 2), SparseTableLCA(Graph(0)));
    LCAFold fold(g, vector<int>{10, 11, 12, 13, 14}, Sum<int>{}, 2), empty(Graph(0), vector<int>{}, Sum<int>{});
    require(printOf(fold) == "1 2 -1 -1 3\n10 11 12 13 14" && printOf(empty) == "\n", "LCAFold <<", "", printOf(fold));
    require(viewOf(fold) == view + "values: {10, 11, 12, 13, 14}\n"
        && viewOf(empty) == "parent: {}\nparent_edge: {}\n" + none + "values: {}\n", "LCAFold hook", view, viewOf(fold));
    auto adj = weighted(g); vector<vector<int>> zero;
    auto lite = [&](const string &name, const auto &t, const auto &nil, const string &more, const string &nilmore) {
        require(viewOf(t) == lview + more && viewOf(nil) == "parent: {}\n" + none + nilmore, name + " hook", lview + more, viewOf(t));};
    lite("LCALite", LCALite(adj, 2), LCALite(zero), "", ""); lite("EulerLCALite", EulerLCALite(adj, 2), EulerLCALite(zero), "", "");
    lite("SparseTableLCALite", SparseTableLCALite(adj, 2), SparseTableLCALite(zero), "", "");
    lite("LCAFoldLite", LCAFoldLite(adj, vector<int>{10, 11, 12, 13, 14}, std::plus<int>(), 0, 2),
        LCAFoldLite(zero, vector<int>{}, std::plus<int>(), 0), "values: {10, 11, 12, 13, 14}\n", "values: {}\n");
    std::cout << "PASS printing\n";}

void invalid(const string &probe) {
    Graph g(3); g.addEdge(0, 1); g.addEdge(1, 2);
    if (probe == "directed") { LCA x(Graph(1, true)); }
    else if (probe == "root-negative") { LCA x(g, -2); }
    else if (probe == "root-end") { EulerLCA x(g, 3); }
    else if (probe == "root-beyond") { SparseTableLCA x(g, 4); }
    else if (probe == "empty-root") { LCA x(Graph(0), 0); }
    else if (probe == "adjacency-label") { LCA x(Graph::fromAdjacency(vector<vector<int>>{{2}, {0}}), 0); }
    else if (probe == "cycle" || probe == "euler-cycle" || probe == "sparse-cycle" || probe == "offline-cycle") {
        g.addEdge(2, 0);
        if (probe == "cycle") { LCA x(g); }
        if (probe == "euler-cycle") { EulerLCA x(g); }
        if (probe == "sparse-cycle") { SparseTableLCA x(g); }
        if (probe == "offline-cycle") { (void)lcaOffline(g, {}); }}
    else if (probe == "loop") { g.addEdge(0, 0); LCA x(g); }
    else if (probe == "parallel") { g.addEdge(0, 1); LCA x(g); }
    else if (probe == "set-end") { Graph h(3); h.addEdge(0, 1); LCA x(h); (void)lcaSet(x, {0, 2, 3}); }
    else if (probe.starts_with("lite-")) {
        vector<vector<int>> adj{{1}, {0, 2}, {1}}, off{{3}, {}, {}}; LCALite x(adj); vector<int> two(2); auto add = std::plus<int>();
        if (probe == "lite-root-end") { LCALite z(adj, 3); }
        else if (probe == "lite-root-negative") { LCALite z(adj, -2); }
        else if (probe == "lite-neighbour") { LCALite z(off); }
        else if (probe == "lite-query") { (void)x.lca(0, 3); }
        else if (probe == "lite-kth") { (void)x.kthAncestor(3, 0); }
        else if (probe == "lite-ancestor") { (void)x.isAncestor(-1, 0); }
        else if (probe == "lite-euler-query") { (void)EulerLCALite(adj).lca(3, 0); }
        else if (probe == "lite-sparse-query") { (void)SparseTableLCALite(adj).lca(0, -1); }
        else if (probe == "lite-offline-query") { (void)lcaOfflineLite(adj, {{3, 0}}); }
        else if (probe == "lite-set") { (void)lcaSetLite(x, {0, 3}); }
        else if (probe == "lite-fold-size") { LCAFoldLite z(adj, two, add, 0); }
        else { throw std::runtime_error("unknown invalid probe " + probe); }}
    else {
        LCA x(g); EulerLCA y(g); SparseTableLCA s(g);
        if (probe == "query-negative") { (void)x.lca(-1, 0); }
        else if (probe == "query-end") { (void)x.distance(0, 3); }
        else if (probe == "ancestor-negative") { (void)x.kthAncestor(0, -1); }
        else if (probe == "jump-negative") { (void)x.jump(0, 1, -1); }
        else if (probe == "reroot-end") { (void)x.rerootedLCA(0, 1, 3); }
        else if (probe == "euler-query-end") { (void)y.lca(0, 3); }
        else if (probe == "euler-query-first") { (void)y.lca(3, 0); }
        else if (probe == "sparse-query-end") { (void)s.lca(3, 0); }
        else if (probe == "meet-end") { (void)meet(s, 0, 3, 1); }
        else if (probe == "offline-query-end") { (void)lcaOffline(g, {{0, 3}}); }
        else if (probe == "intersection-end") { (void)pathIntersection(y, 0, 1, 2, 3); }
        else if (probe == "intersection-first") { (void)pathIntersection(x, 3, 0, 1, 2); }
        else if (probe == "intersection-second") { (void)pathIntersection(s, 0, 3, 1, 2); }
        else if (probe == "fold-size") { LCAFold z(g, vector<int>(2), Sum<int>{}); }
        else if (probe == "fold-query-end") { LCAFold z(g, vector<int>(3), Sum<int>{}); (void)z.pathFold(0, 3); }
        else { throw std::runtime_error("unknown invalid probe " + probe); }}
    throw std::runtime_error("precondition accepted " + probe);}
int main(int argc, char **argv) {
    string mode = "full";
    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--mode") { mode = argv[++i]; }
            else if (arg == "--seed") { seed = std::stoull(argv[++i]); }
            else if (arg == "--invalid") { invalid(argv[++i]); return 1; }
            else { throw std::runtime_error("unknown argument " + arg); }}
        printing(); exhaustive(mode); adjacency(); randomized(mode); shapes(mode);
        std::cout << "PASS 007-lca mode=" << mode << " seed=" << seed << " checks=" << checks << '\n';} catch (const std::exception &e) {
        std::cerr << "FAIL 007-lca seed=" << seed << " " << e.what() << '\n'; return 1;}}
