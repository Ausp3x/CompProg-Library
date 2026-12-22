#include <ostream>
inline std::ostream &operator<<(std::ostream &os, __int128_t x) {
    if (x < 0) { os << '-'; }
    if (x / 10 != 0) { os << (x < 0 ? -(x / 10) : x / 10); }
    return os << char('0' + int(x < 0 ? -(x % 10) : x % 10));}
#include "../../04-Graphs/006-mst.hpp"
#include "../../04-Graphs/006-mst_lite.hpp"
#include "../00-print.hpp"
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static ulng seed = 20260927;
static lng checks = 0;
static string context;
using Reach = vector<vector<bool>>;

string show(lll x) {
    if (!x) { return "0"; }
    bool negative = x < 0; ulll u = negative ? ulll(0) - ulll(x) : ulll(x); string s;
    while (u) { s += char('0' + u % 10); u /= 10; }
    if (negative) { s += '-'; } reverse(s.begin(), s.end()); return s;}
void require(bool ok, const string &operation, const string &want = "true", const string &got = "false") {
    ++checks; if (ok) { return; }
    throw std::runtime_error(context + " operation=" + operation + " expected=" + want + " actual=" + got);}
Reach reachability(const Graph &g, const vector<int> &ids, bool filtered = false, lng threshold = 0, bool maximum = false) {
    Reach r(g.n, vector<bool>(g.n));
    for (int i = 0; i < g.n; ++i) { r[i][i] = true; }
    for (int id : ids) {
        auto e = g.edges[id];
        if (!filtered || (maximum ? e.w >= threshold : e.w <= threshold)) { r[e.u][e.v] = r[e.v][e.u] = true; }}
    for (int k = 0; k < g.n; ++k) { for (int i = 0; i < g.n; ++i) { for (int j = 0; j < g.n; ++j) {
        r[i][j] = r[i][j] || (r[i][k] && r[k][j]);}}}
    return r;}
int components(const Reach &r) {
    int count = 0;
    for (int i = 0; i < int(r.size()); ++i) {
        bool first = true;
        for (int j = 0; j < i; ++j) { first = first && !r[i][j]; }
        count += first;}
    return count;}
struct Oracle { Reach reachable; int components; lll minimum, maximum; };
Oracle brute(const Graph &g) {
    int m = int(g.edges.size()); vector<int> ids(m); iota(ids.begin(), ids.end(), 0);
    Reach reachable = reachability(g, ids); int count = components(reachable), need = g.n - count;
    Oracle res{reachable, count, 0, 0}; bool found = false;
    require(m < 25, "bounded brute-force fixture");
    for (uint mask = 0; mask < (1U << m); ++mask) {
        if (std::popcount(mask) != need) { continue; }
        vector<int> subset; lll sum = 0;
        for (int i = 0; i < m; ++i) { if (mask >> i & 1U) { subset.push_back(i); sum += lll(g.edges[i].w); } }
        if (reachability(g, subset) != reachable) { continue; }
        if (!found) { res.minimum = res.maximum = sum; found = true; }
        else { res.minimum = min(res.minimum, sum); res.maximum = max(res.maximum, sum); }}
    require(found, "finite graph has spanning forest subset"); return res;}
void forest(const Graph &g, const SpanningForest &result, const Oracle &oracle, bool maximum = false) {
    require(result.components == oracle.components, "forest component count", std::to_string(oracle.components), std::to_string(result.components));
    require(int(result.edges.size()) == g.n - oracle.components, "forest edge count n-components");
    vector<bool> seen(g.edges.size()); lll sum = 0;
    for (int id : result.edges) {
        require(0 <= id && id < int(g.edges.size()), "forest logical ID in range");
        require(!seen[id], "forest no duplicate logical edge"); seen[id] = true;
        auto e = g.edges[id]; require(e.u != e.v, "forest excludes loops"); sum += lll(e.w);}
    require(reachability(g, result.edges) == oracle.reachable, "forest spans every original component");
    require(result.weight == sum, "reported exact total equals selected weights", show(sum), show(result.weight));
    lll want = maximum ? oracle.maximum : oracle.minimum;
    require(result.weight == want, "optimal total against exhaustive subsets", show(want), show(result.weight));}
vector<vector<lng>> bottlenecks(const Graph &g, bool maximum, Reach &has) {
    has.assign(g.n, vector<bool>(g.n)); vector<vector<lng>> d(g.n, vector<lng>(g.n));
    for (int u = 0; u < g.n; ++u) {
        has[u][u] = true; d[u][u] = maximum ? std::numeric_limits<lng>::max() : std::numeric_limits<lng>::min();}
    for (auto e : g.edges) {
        if (e.u == e.v) { continue; }
        if (!has[e.u][e.v] || (maximum ? e.w > d[e.u][e.v] : e.w < d[e.u][e.v])) {
            has[e.u][e.v] = has[e.v][e.u] = true; d[e.u][e.v] = d[e.v][e.u] = e.w;}}
    for (int k = 0; k < g.n; ++k) { for (int u = 0; u < g.n; ++u) { for (int v = 0; v < g.n; ++v) {
        if (!has[u][k] || !has[k][v]) { continue; }
        lng candidate = maximum ? min(d[u][k], d[k][v]) : max(d[u][k], d[k][v]);
        if (!has[u][v] || (maximum ? candidate > d[u][v] : candidate < d[u][v])) {
            d[u][v] = candidate; has[u][v] = true;}}}}
    return d;}
using Lists = vector<vector<pair<int, lng>>>;
using Lists2 = vector<vector<int>>;
Lists lists(const Graph &g) {
    Lists res(g.n);
    for (auto e : g.edges) { res[e.u].push_back({e.v, e.w}); res[e.v].push_back({e.u, e.w}); }
    return res;}
template<class Tree>
Tree build(const Graph &g, bool maximum) {
    if constexpr (std::is_same_v<Tree, KruskalReconstruction>) { return Tree(g, maximum); }
    else { return Tree(lists(g), maximum); }}
BottleneckResult unlite(const BottleneckResult &r, int, int) { return r; }
BottleneckResult unlite(pair<bool, lng> r, int u, int v) { return {r.first, u == v, r.second, -1}; }
// Tree = KruskalReconstruction or its Lite form, which numbers no edges and breaks ties by (w, u, v)
template<class Tree>
void reconstruction(const Graph &g, const Oracle &oracle, bool maximum) {
    constexpr bool FULL = std::is_same_v<Tree, KruskalReconstruction>;
    Tree tree = build<Tree>(g, maximum);
    require(tree.n == g.n && tree.maximum == maximum, "reconstruction input metadata");
    int count = int(tree.child.size());
    require(count == 2 * g.n - oracle.components, "one merge node per selected forest edge");
    if constexpr (FULL) {
        KruskalReconstruction csr_tree(CsrGraph(g), maximum);
        require(tree.child == csr_tree.child && tree.parent == csr_tree.parent && tree.edge == csr_tree.edge &&
                tree.value == csr_tree.value, "CSR identical reconstruction");}
    vector<vector<int>> leaves(count); int roots = 0; SpanningForest chosen; chosen.components = oracle.components;
    for (int u = 0; u < count; ++u) {
        if (u < g.n) {
            require(tree.child[u] == array<int, 2>{-1, -1} && tree.leaf_count[u] == 1 && tree.value[u] == 0,
                "original vertices are leaves"); leaves[u] = {u};
            if constexpr (FULL) { require(tree.edge[u] == -1, "leaves have no merge edge"); }}
        else {
            auto [a, b] = tree.child[u];
            require(0 <= a && a < u && 0 <= b && b < u && a != b, "merge children precede parent");
            require(tree.parent[a] == u && tree.parent[b] == u, "child-parent reciprocity");
            leaves[u] = leaves[a]; leaves[u].insert(leaves[u].end(), leaves[b].begin(), leaves[b].end());
            sort(leaves[u].begin(), leaves[u].end());
            require(std::adjacent_find(leaves[u].begin(), leaves[u].end()) == leaves[u].end(), "disjoint merge subtrees");
            require(tree.leaf_count[u] == int(leaves[u].size()), "stored subtree leaf count");
            auto joins = [&](const GraphEdge &e) {
                return (binary_search(leaves[a].begin(), leaves[a].end(), e.u) && binary_search(leaves[b].begin(), leaves[b].end(), e.v)) ||
                (binary_search(leaves[a].begin(), leaves[a].end(), e.v) && binary_search(leaves[b].begin(), leaves[b].end(), e.u));};
            int id = -1;
            if constexpr (FULL) { id = tree.edge[u]; }
            else { for (int i = 0; i < int(g.edges.size()); ++i) { if (g.edges[i].w == tree.value[u] && joins(g.edges[i])) { id = i; }}}
            require(0 <= id && id < int(g.edges.size()), "merge edge in graph");
            require(tree.value[u] == g.edges[id].w, "merge weight matches logical edge");
            require(joins(g.edges[id]), "merge edge joins the two child components");
            chosen.edges.push_back(id); chosen.weight += lll(tree.value[u]);}
        int p = tree.parent[u];
        require(p == -1 || (u < p && p < count), "parent ID increases or root");
        if (p == -1) { ++roots; require(tree.root[u] == u && tree.depth[u] == 0, "root identity/depth"); }
        else { require(tree.root[u] == tree.root[p] && tree.depth[u] == tree.depth[p] + 1, "root propagation/depth"); }
        int a = p == -1 ? u : p;
        while (a != tree.jump[u] && tree.parent[a] != -1) { a = tree.parent[a]; }
        require(a == tree.jump[u], "jump pointer is a proper ancestor, the root itself at a root");}
    require(roots == oracle.components, "one reconstruction root per component"); forest(g, chosen, oracle, maximum);
    vector<int> order = tree.leaves; sort(order.begin(), order.end());
    vector<int> identity(g.n); iota(identity.begin(), identity.end(), 0);
    require(order == identity, "leaf order is a permutation of the vertices");
    for (int u = 0; u < count; ++u) {
        auto [l, r] = tree.leafRange(u);
        require(0 <= l && l <= r && r <= g.n, "leaf range bounds");
        vector<int> got(tree.leaves.begin() + l, tree.leaves.begin() + r); sort(got.begin(), got.end());
        require(got == leaves[u], "leaf range holds exactly the subtree leaves");}
    for (int u = 0; u < count; ++u) { for (int v = 0; v < count; ++v) {
        set<int> ancestors;
        for (int a = u; a != -1; a = tree.parent[a]) { ancestors.insert(a); }
        int want = v;
        while (want != -1 && !ancestors.count(want)) { want = tree.parent[want]; }
        require(tree.lca(u, v) == want, "all-node LCA against ancestor-chain intersection");}}
    Reach has; auto value = bottlenecks(g, maximum, has);
    for (int u = 0; u < g.n; ++u) { for (int v = 0; v < g.n; ++v) {
        auto result = unlite(tree.bottleneck(u, v), u, v);
        require(result.connected == has[u][v] && result.empty == (u == v), "bottleneck disconnected/empty status");
        if (!result.connected || result.empty) {
            require(result.edge == -1 && result.value == 0, "no witness for disconnected/empty"); continue;}
        require(result.value == value[u][v], "bottleneck vs independent Floyd", std::to_string(value[u][v]), std::to_string(result.value));
        require(!FULL || (0 <= result.edge && result.edge < int(g.edges.size()) && g.edges[result.edge].w == result.value),
            "bottleneck original-edge weight witness");
        int node = tree.lca(u, v); auto [a, b] = tree.child[node];
        require(binary_search(leaves[a].begin(), leaves[a].end(), u) != binary_search(leaves[a].begin(), leaves[a].end(), v),
            "bottleneck merge separates queried vertices");}}
    if constexpr (FULL) {
        auto table = tree.bottleneckTable(); bool same = int(table.size()) == g.n;
        for (int u = 0; u < g.n; ++u) { for (int v = 0; v < g.n; ++v) { // the first node over both, by the leaf sets
            int want = 0;
            while (want < count && !(binary_search(leaves[want].begin(), leaves[want].end(), u) && binary_search(leaves[want].begin(), leaves[want].end(), v))) { ++want; }
            same = same && table[u][v] == (want < count ? want : -1);}}
        require(same, "bottleneck table");
        for (int u = 0; u < g.n; ++u) { // the ancestor sizes strictly increase, so the first large enough is the smallest
            for (int size = 0; size <= g.n + 1; ++size) {
                int want = u;
                while (want != -1 && int(leaves[want].size()) < size) { want = tree.parent[want]; }
                require(tree.componentOfSize(u, size) == want, "smallest component of a size", std::to_string(want), std::to_string(tree.componentOfSize(u, size)));}}}
    vector<lng> thresholds{std::numeric_limits<lng>::min(), -1, 0, 1, std::numeric_limits<lng>::max()};
    vector<int> ids(g.edges.size()); iota(ids.begin(), ids.end(), 0);
    for (auto e : g.edges) {
        thresholds.push_back(e.w);
        if (e.w != std::numeric_limits<lng>::min()) { thresholds.push_back(e.w - 1); }
        if (e.w != std::numeric_limits<lng>::max()) { thresholds.push_back(e.w + 1); }}
    sort(thresholds.begin(), thresholds.end()); thresholds.erase(unique(thresholds.begin(), thresholds.end()), thresholds.end());
    for (lng threshold : thresholds) {
        Reach r = reachability(g, ids, true, threshold, maximum); lng joined = 0;
        for (int u = 0; u < g.n; ++u) { joined += std::count(r[u].begin(), r[u].begin() + u, true); }
        require(tree.pairCount(threshold) == joined, "pairs within the threshold", std::to_string(joined), std::to_string(tree.pairCount(threshold)));
        for (int u = 0; u < g.n; ++u) {
            vector<int> want;
            for (int v = 0; v < g.n; ++v) { if (r[u][v]) { want.push_back(v); } }
            int node = tree.componentAt(u, threshold);
            require(0 <= node && node < count && leaves[node] == want, "inclusive threshold component against transitive closure");}}}
// The Lite forest as a SpanningForest, each edge matched to an unused source edge with its ends and weight.
SpanningForest unlite(const Graph &g, vector<tuple<int, int, lng>> es) {
    SpanningForest res; res.components = g.n; vector<tuple<int, int, lng, int>> all; int m = int(g.edges.size()), i = 0;
    for (int id = 0; id < m; ++id) { auto e = g.edges[id]; all.push_back({min(e.u, e.v), max(e.u, e.v), e.w, id}); }
    sort(all.begin(), all.end()); sort(es.begin(), es.end());
    for (auto [u, v, w] : es) {
        while (i < m && all[i] < tuple(u, v, w, 0)) { ++i; }
        bool found = false; int id = -1;
        if (i < m) { auto [a, b, c, k] = all[i++]; id = k; found = tuple(a, b, c) == tuple(u, v, w); }
        require(found, "Lite forest edge is an unused source edge");
        res.edges.push_back(id); res.weight += lll(w); --res.components;}
    return res;}
template<class G>
SpanningForest linear(const G &g, bool maximum, ulng s) { return maximum ? kargerKleinTarjanMaximum(g, s) : kargerKleinTarjan(g, s); }
vector<SpanningForest> liteForests(const Graph &g, const Lists &adj, bool maximum, ulng s) {
    if (maximum) { return {unlite(g, kargerKleinTarjanMaximumLite(adj, s)), unlite(g, kruskalMaximumLite(adj)), unlite(g, boruvkaMaximumLite(adj))}; }
    return {unlite(g, kargerKleinTarjanLite(adj, s)), unlite(g, kruskalLite(adj)), unlite(g, boruvkaLite(adj))};}
// The two contraction steps alone, since n <= 7 leaves no edge to sample; sampledForests reaches the rest.
void linearForest(const Graph &g, const Oracle &oracle) {
    CsrGraph csr(g); Lists adj = lists(g);
    for (bool maximum : {false, true}) {
        auto want = (maximum ? kruskalMaximum(g) : kruskal(g)).edges; sort(want.begin(), want.end());
        for (const auto &result : {linear(g, maximum, seed), linear(csr, maximum, seed)}) {
            forest(g, result, oracle, maximum); require(result.edges == want, "canonical linear forest, ascending IDs");}
        for (const auto &lite : liteForests(g, adj, maximum, seed)) { forest(g, lite, oracle, maximum); }}
    forest(g, kargerKleinTarjan(g), oracle); forest(g, kargerKleinTarjanMaximum(g), oracle, true);}
// Optimality by the cycle property: the edges ids are acyclic, join both ends of every edge of g, and no edge of g comes
// before one on its ends' path, by weight and then, when ties, by ID, which makes ids the one canonical forest.
void certify(const Graph &g, const vector<int> &ids, bool maximum, bool ties) {
    vector<vector<pair<int, int>>> adj(g.n); vector<int> parent(g.n, -1), up(g.n, -1), depth(g.n, -1), order; int roots = 0;
    for (int id : ids) { auto e = g.edges[id]; adj[e.u].push_back({e.v, id}); adj[e.v].push_back({e.u, id}); }
    for (int s = 0; s < g.n; ++s) {
        if (depth[s] != -1) { continue; }
        ++roots; depth[s] = 0; order = {s};
        for (int i = 0; i < int(order.size()); ++i) {
            int u = order[i];
            for (auto [v, id] : adj[u]) { if (depth[v] == -1) { depth[v] = depth[u] + 1; parent[v] = u; up[v] = id; order.push_back(v); }}}}
    require(roots + int(ids.size()) == g.n, "certified forest is acyclic");
    bool joined = true, least = true;
    for (int id = 0; id < int(g.edges.size()); ++id) {
        auto e = g.edges[id]; int u = e.u, v = e.v;
        while (u != v && joined) {
            if (depth[u] < depth[v]) { swap(u, v); }
            if (!depth[u]) { joined = false; break; }
            lng x = e.w, y = g.edges[up[u]].w;
            least = least && !(x == y ? ties && id < up[u] : maximum ? x > y : x < y); u = parent[u];}}
    require(joined, "certified forest joins the ends of every edge"); require(least, "no edge precedes one on its forest path");}
// Graphs large enough that edges are left to sample after the two contraction steps.
void sampledForests(const string &mode) {
    int count = mode == "quick" ? 20 : mode == "full" ? 500 : 2500, sampled = 0; std::mt19937_64 rng(seed ^ 55);
    lng low = std::numeric_limits<lng>::min(), high = std::numeric_limits<lng>::max();
    for (int test = 0; test < count; ++test) {
        int n = 8 + int(rng() % (test % 9 ? 120 : 293)), parts = 1 + int(rng() % 4), kind = test % 4; Graph g(n);
        auto weight = [&](int i) {
            return kind == 0 ? lng(rng() % 3) - 1 : kind == 1 ? (rng() % 2 ? low : high) : kind == 2 ? lng(std::countr_zero(uint(i + 1))) : lng(rng());};
        if (rng() % 2) { for (int v = parts; v < n; ++v) { g.addEdge(v - parts, v, weight(v)); }}
        for (int i = int(rng() % (4 * n)); i > 0; --i) { // the ends agree modulo parts: several components, loops, parallel edges
            int u = int(rng() % n), v = u % parts + parts * int(rng() % ((n - 1 - u % parts) / parts + 1)); g.addEdge(u, v, weight(i));}
        context = "sampled forest test=" + std::to_string(test) + " n=" + std::to_string(n) + " m=" + std::to_string(g.edges.size());
        int left = n; vector<mst_detail::KeyEdge> es;
        for (int id = 0; id < int(g.edges.size()); ++id) { auto e = g.edges[id]; if (e.u != e.v) { es.push_back({e.u, e.v, {e.w, id}}); }}
        for (int step = 0; step < 2; ++step) { mst_detail::contractLeast(left, es); }
        sampled += !es.empty(); CsrGraph csr(g); Lists adj = lists(g);
        for (bool maximum : {false, true}) {
            auto want = linear(g, maximum, 0); certify(g, want.edges, maximum, true); lll sum = 0;
            for (int id : want.edges) { sum += lll(g.edges[id].w); }
            require(is_sorted(want.edges.begin(), want.edges.end()) && want.weight == sum &&
                    want.components == n - int(want.edges.size()), "linear forest fields");
            auto lites = liteForests(g, adj, maximum, 0);
            for (const auto &lite : lites) {
                certify(g, lite.edges, maximum, false);
                require(lite.weight == sum && lite.components == want.components, "Lite forest totals");}
            for (ulng s : {seed, rng(), ~ulng(0)}) {
                require(linear(g, maximum, s).edges == want.edges && linear(csr, maximum, s).edges == want.edges, "same forest for every seed");
                auto lite = maximum ? kargerKleinTarjanMaximumLite(adj, s) : kargerKleinTarjanLite(adj, s);
                require(unlite(g, lite).edges == lites[0].edges, "same Lite forest for every seed");}}}
    require(sampled > count / 4, "edges are left to sample");
    std::cout << "PASS sampled linear forests against the cycle property cases=" << count << " sampled=" << sampled << '\n';}
Lists2 plain(const Graph &g) {
    Lists2 res(g.n);
    for (auto e : g.edges) { res[e.u].push_back(e.v); res[e.v].push_back(e.u); }
    return res;}
void same(lll got, lll want, const string &operation) { require(got == want, operation, show(want), show(got)); }
// The pair sums of path minima and maxima of g by its edges, or by a when it is given, in every form.
void pairSums(const Graph &g, const std::optional<vector<lng>> &weights, lll least, lll most) {
    CsrGraph csr(g);
    if (!weights) {
        for (lll got : {pathMinimumSumAllPairs(g), pathMinimumSumAllPairs(csr), pathMinimumSumAllPairsLite(lists(g))}) { same(got, least, "path minimum sum"); }
        for (lll got : {pathMaximumSumAllPairs(g), pathMaximumSumAllPairs(csr), pathMaximumSumAllPairsLite(lists(g))}) { same(got, most, "path maximum sum"); }
        return;}
    const vector<lng> &a = *weights;
    for (lll got : {pathMinimumSumAllPairs(g, a), pathMinimumSumAllPairs(csr, a), pathMinimumSumAllPairsLite(plain(g), a)}) { same(got, least, "vertex path minimum sum"); }
    for (lll got : {pathMaximumSumAllPairs(g, a), pathMaximumSumAllPairs(csr, a), pathMaximumSumAllPairsLite(plain(g), a)}) { same(got, most, "vertex path maximum sum"); }}
// The bottleneck sums on any small graph: by edges against the Floyd closure, by vertices against reachability inside each threshold set.
void closureSums(const Graph &g) {
    int n = g.n; vector<lll> sum(2); vector<vector<lll>> rows(2, vector<lll>(n));
    for (int maximum = 0; maximum < 2; ++maximum) {
        Reach has; auto d = bottlenecks(g, !maximum, has);
        for (int u = 0; u < n; ++u) { for (int v = 0; v < n; ++v) { if (u != v && has[u][v]) { rows[maximum][u] += d[u][v]; sum[maximum] += u < v ? d[u][v] : 0; }}}
        require(KruskalReconstruction(g, !maximum).bottleneckSums() == rows[maximum], "bottleneck sums");
        require(KruskalReconstructionLite(lists(g), !maximum).bottleneckSums() == rows[maximum], "Lite bottleneck sums");}
    pairSums(g, std::nullopt, sum[0], sum[1]);
    std::mt19937_64 rng(seed ^ g.edges.size()); lng low = std::numeric_limits<lng>::min(), high = std::numeric_limits<lng>::max();
    for (int kind = 0; kind < 2; ++kind) {
        vector<lng> a(n);
        for (auto &x : a) { x = kind == 0 ? lng(rng() % 4) - 2 : rng() % 3 ? lng(rng()) : rng() % 2 ? low : high; }
        vector<lll> most(n); vector<lll> total(2);
        for (int maximum = 0; maximum < 2; ++maximum) {
            vector<lng> order = a; sort(order.begin(), order.end());
            if (!maximum) { reverse(order.begin(), order.end()); }
            Reach done(n, vector<bool>(n));
            for (lng t : order) { // the vertices on t's side join the pairs whose bottleneck is t
                vector<int> ids;
                auto in = [&](int v) { return maximum ? a[v] <= t : a[v] >= t; };
                for (int id = 0; id < int(g.edges.size()); ++id) { if (in(g.edges[id].u) && in(g.edges[id].v)) { ids.push_back(id); }}
                Reach r = reachability(g, ids);
                for (int u = 0; u < n; ++u) { for (int v = 0; v < n; ++v) {
                    if (!in(u) || !in(v) || !r[u][v] || done[u][v]) { continue; }
                    done[u][v] = true; most[u] += maximum ? lll(t) : 0; total[maximum] += u < v ? lll(t) : 0;}}}}
        pairSums(g, a, total[0], total[1]);
        require(pathMaximumSums(g, a) == most && pathMaximumSums(CsrGraph(g), a) == most && pathMaximumSumsLite(plain(g), a) == most, "path maximum sums");}}
// Every acyclic edge subset, for the forests of k components and those with an open vertex per component.
void forestChoices(const Graph &g) {
    int n = g.n, m = int(g.edges.size()); std::mt19937_64 rng(seed + m); vector<lng> cost(n);
    for (auto &x : cost) { x = lng(rng() % 12) - 3; }
    vector<std::optional<lll>> best(n + 2), heaviest(n + 2); std::optional<lll> open;
    for (uint mask = 0; mask < (1U << m); ++mask) {
        vector<int> label(n); iota(label.begin(), label.end(), 0); lll sum = 0; bool acyclic = true;
        for (int i = 0; i < m && acyclic; ++i) {
            if (!(mask >> i & 1U)) { continue; }
            auto e = g.edges[i]; int x = label[e.u], y = label[e.v]; acyclic = x != y; sum += e.w;
            for (int &l : label) { if (l == x) { l = y; }}}
        if (!acyclic) { continue; }
        int k = 0; lll opened = sum;
        for (int l = 0; l < n; ++l) {
            lng least = std::numeric_limits<lng>::max(); bool any = false;
            for (int v = 0; v < n; ++v) { if (label[v] == l) { any = true; least = min(least, cost[v]); }}
            if (any) { ++k; opened += least; }}
        if (!best[k] || sum < *best[k]) { best[k] = sum; }
        if (!heaviest[k] || sum > *heaviest[k]) { heaviest[k] = sum; }
        if (!open || opened < *open) { open = opened; }}
    auto forests = [&](const auto &h, bool maximum, int k) { return maximum ? kruskalComponentsMaximum(h, k) : kruskalComponents(h, k); };
    for (int i = -2; i < 2 * n + 4; ++i) {
        bool maximum = i & 1; int k = i >> 1; const auto &opt = maximum ? heaviest : best;
        bool exists = k >= 0 && opt[k].has_value(); lll want = exists ? *opt[k] : 0;
        auto lite = maximum ? kruskalComponentsMaximumLite(lists(g), k) : kruskalComponentsLite(lists(g), k);
        for (const auto &got : {forests(g, maximum, k), forests(CsrGraph(g), maximum, k)}) {
            require(got.has_value() == exists, "k-component forest exists");
            if (!got) { continue; }
            lll sum = 0;
            for (int id : got->edges) { sum += g.edges[id].w; }
            require(components(reachability(g, got->edges)) == k && got->components == k && int(got->edges.size()) == n - k && sum == got->weight, "k-component forest");
            same(got->weight, want, "k-component forest weight");}
        require(lite.has_value() == exists, "Lite k-component forest exists");
        if (lite) { auto got = unlite(g, *lite); require(got.components == k, "Lite k-component forest"); same(got.weight, want, "Lite k-component forest weight"); }}
    for (const auto &got : {kruskalVertexCosts(g, cost), kruskalVertexCosts(CsrGraph(g), cost)}) {
        vector<int> ids, opened; lll sum = 0;
        for (int id : got.edges) { (id < m ? ids : opened).push_back(id < m ? id : id - m); sum += id < m ? g.edges[id].w : cost[id - m]; }
        Reach r = reachability(g, ids); vector<int> held(n);
        for (int u : opened) { for (int v = 0; v < n; ++v) { held[v] += r[u][v]; }}
        require(held == vector<int>(n, 1) && got.components == int(opened.size()) && int(ids.size()) == n - got.components, "one open vertex per component");
        same(sum, *open, "vertex cost forest"); same(got.weight, *open, "vertex cost forest weight");}
    auto lite = kruskalVertexCostsLite(lists(g), cost); lll sum = 0; vector<tuple<int, int, lng>> kept;
    for (auto [u, v, w] : lite) {
        sum += w;
        if (v == n) { require(w == cost[u], "Lite opening cost"); }
        else { kept.push_back({u, v, w}); }}
    require(int(lite.size()) == n && unlite(g, kept).components == n - int(kept.size()), "Lite vertex cost forest"); same(sum, *open, "Lite vertex cost forest weight");}
// Every pairing of up to five entries, the lists disjoint unless no weight is negative.
void matchings(const Graph &g) {
    std::mt19937_64 rng(seed + 3 * g.edges.size()); Reach has; auto d = bottlenecks(g, false, has);
    bool nonnegative = std::all_of(g.edges.begin(), g.edges.end(), [](const GraphEdge &e) { return e.w >= 0; });
    for (int test = 0; test < 3; ++test) {
        bool any = nonnegative && test && g.n; int k = any || g.n > 1 ? int(rng() % 6) : 0, cut = g.n > 1 ? 1 + int(rng() % (g.n - 1)) : 1;
        vector<int> a(k), b(k), p(k), name(g.n);
        iota(name.begin(), name.end(), 0); std::shuffle(name.begin(), name.end(), rng); iota(p.begin(), p.end(), 0);
        for (int i = 0; i < k; ++i) { a[i] = name[any ? rng() % g.n : rng() % cut]; b[i] = name[any ? rng() % g.n : cut + rng() % (g.n - cut)]; }
        bool exists = false; lll want = 0;
        do {
            lll sum = 0; bool ok = true;
            for (int i = 0; i < k; ++i) { int u = a[i], v = b[p[i]]; ok = ok && has[u][v]; sum += u == v ? 0 : d[u][v]; }
            if (ok && (!exists || sum < want)) { exists = true; want = sum; }} while (std::next_permutation(p.begin(), p.end()));
        for (const auto &got : {bottleneckMatchingSum(g, a, b), bottleneckMatchingSum(CsrGraph(g), a, b), bottleneckMatchingSumLite(lists(g), a, b)}) {
            require(got.has_value() == exists, "bottleneck matching exists");
            if (got) { same(*got, want, "bottleneck matching sum"); }}}}
Graph make(int n, const vector<array<int, 3>> &es) {
    Graph g(n);
    for (auto [u, v, w] : es) { g.addEdge(u, v, w); }
    return g;}
// The judges' samples.
void samples() {
#ifdef NDEBUG // a neighbour past the end stays bounded: no allocation, no access out of range, the edge is dropped
    for (const Lists &bad : {Lists{{}, {{2, 7}}}, Lists{{{1, 3}}, {{0, 3}, {4, 5}}, {}}, Lists{{{4, 1}}, {}, {{3, 9}}, {{2, 9}}}}) {
        context = "neighbour past the end"; KruskalReconstructionLite tree(bad);
        for (int u = 0; u < tree.n; ++u) { int node = tree.componentAt(u, 100); require(0 <= node && node < int(tree.child.size()), "bounded climb"); }}
#endif
    context = "samples"; pairSums(make(4, {{0, 1, 5}, {1, 2, 1}, {1, 3, 2}}), std::nullopt, 12, 20); // CSES 3111
    same(pathMaximumSumAllPairs(make(3, {{0, 1, 10}, {1, 2, 20}})), 50, "ABC214 D"); same(pathMaximumSumAllPairs(make(5, {{0, 1, 1}, {1, 2, 2}, {3, 1, 5}, {2, 4, 14}})), 76, "ABC214 D");
    same(pathRangeSumAllPairs(make(4, {{0, 1, 0}, {0, 2, 0}, {0, 3, 0}}), {2, 2, 3, 1}), 6, "CF 915F");
    same(2 * pathMinimumSumAllPairs(make(4, {{0, 2, 0}, {1, 2, 0}, {3, 2, 0}}), {10, 20, 30, 40}), 200, "CF 437D"); // 16.666667 * 12
    same(*bottleneckMatchingSum(make(4, {{0, 2, 2}, {2, 3, 1}, {1, 3, 5}, {0, 3, 4}}), {0, 0, 2}, {3, 3, 1}), 8, "ABC383 E");
    same(minimumCompleteGraphWeight(make(3, {{0, 1, 4}, {1, 2, 7}})), 19, "Kattis inventing"); same(minimumCompleteGraphWeight(make(4, {{0, 1, 1}, {0, 2, 1}, {0, 3, 2}})), 12, "Kattis inventing");
    same(kruskalVertexCosts(make(3, {{0, 1, 1}, {1, 2, 1}}), {1, 2, 2}).weight, 3, "LeetCode 1168");
    same(pathRangeSumAllPairs(Graph(0), {}), 0, "empty path range sum"); same(pathRangeSumAllPairsLite(Lists2(), {}), 0, "Lite empty path range sum");
    same(kruskalComponentsMaximum(make(5, {{0, 1, 10}, {0, 2, 9}, {1, 2, 7}, {3, 4, 3}}), 5 - 3)->weight, 22, "three heaviest edges without a cycle");
    for (int n : {0, 1}) { same(minimumCompleteGraphWeight(Graph(n)), 0, "trivial complete graph"); same(minimumCompleteGraphWeightLite(Lists(n)), 0, "Lite trivial complete graph"); }}
// The queries of one tree against walks up its parents, on random nodes, thresholds at, below and above its weights, and sizes.
template<class Tree>
void climbs(const Graph &g, bool maximum, std::mt19937_64 &rng) {
    Tree tree = build<Tree>(g, maximum); int count = int(tree.child.size());
    for (int i = 0; i < 60; ++i) {
        int x = int(rng() % count), y = int(rng() % count), u = int(rng() % g.n), want = -1; vector<bool> above(count);
        for (int a = x; a != -1; a = tree.parent[a]) { above[a] = true; }
        for (int a = y; a != -1 && want == -1; a = tree.parent[a]) { if (above[a]) { want = a; }}
        require(tree.lca(x, y) == want, "lca against parent walks", std::to_string(want), std::to_string(tree.lca(x, y)));
        lng t = tree.value[int(rng() % count)];
        if (i % 3 == 1 && t != std::numeric_limits<lng>::min()) { --t; }
        if (i % 3 == 2 && t != std::numeric_limits<lng>::max()) { ++t; }
        want = u;
        while (tree.parent[want] != -1 && (maximum ? tree.value[tree.parent[want]] >= t : tree.value[tree.parent[want]] <= t)) { want = tree.parent[want]; }
        require(tree.componentAt(u, t) == want, "componentAt against a parent walk", std::to_string(want), std::to_string(tree.componentAt(u, t)));
        if constexpr (std::is_same_v<Tree, KruskalReconstruction>) {
            int size = int(rng() % (g.n + 2)); want = u;
            while (want != -1 && tree.leaf_count[want] < size) { want = tree.parent[want]; }
            require(tree.componentOfSize(u, size) == want, "componentOfSize against a parent walk", std::to_string(want), std::to_string(tree.componentOfSize(u, size)));}}}
// The sums on forests against a walk from every vertex.
void pathSums(const string &mode) {
    samples(); int count = mode == "quick" ? 30 : mode == "full" ? 400 : 2000; std::mt19937_64 rng(seed ^ 77);
    lng low = std::numeric_limits<lng>::min(), high = std::numeric_limits<lng>::max();
    for (int test = 0; test < count; ++test) {
        int n = 1 + int(rng() % 150), shape = test % 4, kind = int(rng() % 3); Graph g(n); vector<int> name(n); vector<lng> a(n);
        auto weight = [&] { return kind == 0 ? lng(rng() % 5) - 2 : kind == 1 ? (rng() % 2 ? low : high) : lng(rng()); };
        iota(name.begin(), name.end(), 0); std::shuffle(name.begin(), name.end(), rng);
        for (auto &x : a) { x = weight(); }
        for (int v = 1; v < n; ++v) { // a path, a star, a random tree, a random forest
            int p = shape == 0 ? v - 1 : shape == 1 ? 0 : int(rng() % v); lng w = weight();
            if (shape == 3 && rng() % 8 == 0) { continue; }
            g.addEdge(name[p], name[v], w);}
        context = "path sums test=" + std::to_string(test) + " n=" + std::to_string(n); Lists adj = lists(g);
        lll least = 0, most = 0, low_a = 0, high_a = 0, complete = 0; vector<lll> rows(n);
        for (int s = 0; s < n; ++s) {
            vector<array<lng, 6>> st = {{s, -1, high, low, a[s], a[s]}};
            while (!st.empty()) {
                auto [u, p, x, y, c, d] = st.back(); st.pop_back(); rows[s] += lll(d);
                if (u > s) { least += lll(x); most += lll(y); low_a += lll(c); high_a += lll(d); complete += p == s ? lll(y) : lll(y) + 1; }
                for (auto [v, w] : adj[u]) { if (v != p) { st.push_back({v, u, min(x, w), max(y, w), min(c, a[v]), max(d, a[v])}); }}}}
        pairSums(g, std::nullopt, least, most); pairSums(g, a, low_a, high_a);
        for (bool maximum : {false, true}) { climbs<KruskalReconstruction>(g, maximum, rng); climbs<KruskalReconstructionLite>(g, maximum, rng); }
        same(pathRangeSumAllPairs(g, a), high_a - low_a, "path range sum"); same(pathRangeSumAllPairs(CsrGraph(g), a), high_a - low_a, "CSR path range sum");
        same(pathRangeSumAllPairsLite(plain(g), a), high_a - low_a, "Lite path range sum");
        require(pathMaximumSums(g, a) == rows && pathMaximumSumsLite(plain(g), a) == rows, "path maximum sums on a forest");
        if (int(g.edges.size()) == n - 1) {
            same(minimumCompleteGraphWeight(g), complete, "complete graph weight"); same(minimumCompleteGraphWeight(CsrGraph(g)), complete, "CSR complete graph weight");
            same(minimumCompleteGraphWeightLite(adj), complete, "Lite complete graph weight");}}
    std::cout << "PASS path sums and complete graphs on forests cases=" << count << '\n';}
void verify(const Graph &g) {
    context = "n=" + std::to_string(g.n) + " edges=";
    for (auto e : g.edges) {
        context += "(" + std::to_string(e.u) + "," + std::to_string(e.v) + "," + std::to_string(e.w) + ")";}
    Oracle oracle = brute(g); CsrGraph csr(g); DenseGraph dense(g), heavy(g, true);
    for (auto result : {kruskal(g), primSparse(g), primDense(dense), boruvka(g), kruskal(csr), primSparse(csr), boruvka(csr)}) {
        forest(g, result, oracle);}
    for (auto result : {kruskalMaximum(g), primSparseMaximum(g), primDense(heavy), boruvkaMaximum(g), kruskalMaximum(csr),
                        primSparseMaximum(csr), boruvkaMaximum(csr)}) {
        forest(g, result, oracle, true);}
    linearForest(g, oracle); closureSums(g); forestChoices(g); matchings(g);
    for (bool maximum : {false, true}) {
        reconstruction<KruskalReconstruction>(g, oracle, maximum); reconstruction<KruskalReconstructionLite>(g, oracle, maximum);}}
// The filter alone, since a heavy edge it kept would cost only time: against the path maxima of a walk through the forest.
void heavyFilter(const string &mode) {
    int count = mode == "quick" ? 400 : mode == "full" ? 6000 : 30000, kept = 0, dropped = 0; std::mt19937_64 rng(seed ^ 77);
    vector<char> median; mst_detail::LinearForest full{0, {}, {}};
    for (int test = 0; test < count; ++test) {
        int n = 1 + int(rng() % (test % 8 ? 9 : 60)), range = 1 + int(rng() % 9), shape = int(rng() % 4);
        context = "heavy filter test=" + std::to_string(test);
        vector<mst_detail::KeyEdge> tree, es; vector<vector<pair<int, pair<lng, int>>>> adj(n);
        for (int v = 1; v < n; ++v) {
            if (rng() % 6 == 0) { continue; }
            int u = shape == 0 ? v - 1 : shape == 1 ? 0 : int(rng() % v); pair<lng, int> key(lng(rng() % range), int(2 * tree.size()));
            if (rng() % 40 == 0) { key.first = std::numeric_limits<lng>::max(); }
            tree.push_back({u, v, key}); adj[u].push_back({v, key}); adj[v].push_back({u, key});}
        shuffle(tree.begin(), tree.end(), rng);
        for (int i = 0; i < 3 * n; ++i) {
            int u = int(rng() % n), v = int(rng() % n);
            if (u != v) { es.push_back({u, v, {rng() % 40 ? lng(rng() % range) : std::numeric_limits<lng>::max(), 2 * int(rng() % (2 * n)) + 1}}); }}
        for (auto e : tree) { es.push_back(e); }
        vector<tuple<int, int, pair<lng, int>>> want;
        for (auto e : es) {
            vector<char> seen(n); pair<lng, int> top(std::numeric_limits<lng>::min(), -1);
            auto walk = [&](auto &&walk, int u) -> bool {
                seen[u] = true;
                if (u == e.v) { return true; }
                for (auto [v, key] : adj[u]) { if (!seen[v] && walk(walk, v)) { top = max(top, key); return true; }}
                return false;};
            if (!walk(walk, e.u) || e.key <= top) { want.push_back({e.u, e.v, e.key}); }}
        vector<KeyEdgeLite> lite_tree, lite_es;
        for (auto e : tree) { lite_tree.push_back({e.u, e.v, e.key}); }
        for (auto e : es) { lite_es.push_back({e.u, e.v, e.key}); }
        auto same = [&](const auto &got) {
            bool ok = got.size() == want.size();
            for (int i = 0; ok && i < int(got.size()); ++i) { ok = tuple(got[i].u, got[i].v, got[i].key) == want[i]; }
            return ok;};
        kept += int(want.size()); dropped += int(es.size() - want.size());
        require(same(dropHeavyLite(n, lite_tree, lite_es, median)), "Lite filter keeps exactly the F-light edges");
        full.dropHeavy(n, tree, es); require(same(es), "filter keeps exactly the F-light edges");}
    require(kept > count && dropped > count, "both filter outcomes occur");
    std::cout << "PASS F-heavy filter against forest walks cases=" << count << " kept=" << kept << " dropped=" << dropped << '\n';}
using Matrix = vector<vector<lng>>;
template<class Solve>
void ultrametric(const Matrix &d, bool want, Solve solve) {
    int n = int(d.size()); auto tree = solve(d);
    require(tree.has_value() == want, "ultrametric or none", std::to_string(want), std::to_string(tree.has_value()));
    if (!want) { return; }
    require(tree->n == n && int(tree->child.size()) == max(0, 2 * n - 1), "ultrametric tree is one binary tree");
    for (int u = 0; u < n; ++u) { for (int v = 0; v < u; ++v) {
        int a = tree->lca(u, v); require(a >= n && tree->value[a] == d[u][v], "ancestor value is the distance");}}}
void ultrametricBoth(const Matrix &d, bool want) {
    ultrametric(d, want, [](const Matrix &x) { return ultrametricTree(x); });
    ultrametric(d, want, [](const Matrix &x) { return ultrametricTreeLite(x); });}
void ultrametricAll(const Matrix &d) {
    int n = int(d.size()); bool want = true; context = "ultrametric matrix";
    for (const auto &row : d) { context += " ["; for (lng x : row) { context += std::to_string(x) + " "; } context += "]"; }
    for (int i = 0; i < n; ++i) { for (int j = 0; j < n; ++j) {
        want = want && d[i][i] == 0 && d[i][j] == d[j][i];
        for (int k = 0; k < n; ++k) { want = want && d[i][j] <= max(d[i][k], d[k][j]); }}}
    ultrametricBoth(d, want);}
void ultrametricCases(const string &mode) {
    lng high = std::numeric_limits<lng>::max(); std::mt19937_64 rng(seed ^ 99); int cases = 0;
    ultrametricAll({}); ultrametricAll({{0}}); ultrametricAll({{1}}); ultrametricAll({{-1}});
    ultrametricAll({{0, high}, {high, 0}}); ultrametricAll({{0, -1}, {-1, 0}}); ultrametricAll({{0, 1}, {2, 0}}); ultrametricAll({{0, 0}, {0, 0}});
    for (int code = 0; code < 19683; ++code) {
        Matrix d(3, vector<lng>(3)); int c = code;
        for (auto &row : d) { for (lng &x : row) { x = c % 3; c /= 3; }}
        if (mode == "quick" && code % 7 && (d[0][0] || d[1][1] || d[2][2])) { continue; }
        ultrametricAll(d); ++cases;}
    for (int code = 0; code < (mode == "quick" ? 729 : 4096); ++code) {
        Matrix d(4, vector<lng>(4)); int c = code, base = mode == "quick" ? 3 : 4;
        for (int i = 0; i < 4; ++i) { for (int j = 0; j < i; ++j) { d[i][j] = d[j][i] = c % base; c /= base; }}
        ultrametricAll(d); ++cases;}
    int big = mode == "quick" ? 60 : mode == "full" ? 700 : 1500;
    for (int test = 0; test < (mode == "quick" ? 60 : 400); ++test) {
        bool large = test < 3; int n = large ? big : 2 + int(rng() % 9); Matrix d(n, vector<lng>(n));
        vector<vector<int>> groups; lng height = 0;
        for (int u = 0; u < n; ++u) { groups.push_back({u}); }
        while (groups.size() > 1) {
            swap(groups[rng() % groups.size()], groups.back()); auto a = groups.back(); groups.pop_back();
            auto &b = groups[rng() % groups.size()]; height += lng(rng() % 3);
            for (int u : a) { for (int v : b) { d[u][v] = d[v][u] = height; }}
            b.insert(b.end(), a.begin(), a.end());}
        context = "random ultrametric n=" + std::to_string(n) + " test=" + std::to_string(test);
        ultrametricBoth(d, true);
        int u = int(rng() % n), v = int(rng() % (n - 1)); v += v >= u;
        d[u][v] += 1 + lng(rng() % 2); ultrametricBoth(d, false); d[v][u] = d[u][v];
        if (large) { d[u][v] = d[v][u] = height + 5; ultrametricBoth(d, n == 2); }
        else { ultrametricAll(d); }
        ++cases;}
    std::cout << "PASS ultrametric trees against the definition cases=" << cases << '\n';}
void printing() {
    context = "printing"; Graph g(4); g.addEdge(1, 2, 7); g.addEdge(0, 1, 5); g.addEdge(0, 2, 9);
    auto text = [](const string &got, const string &want) { require(got == want, "printed text", want, got); };
    text(printOf(kruskal(g)), "12 2 1 0"); text(viewOf(kruskal(g)), "weight: 12\ncomponents: 2\nedges: {1, 0}\n");
    text(printOf(SpanningForest()), "0 0"); text(viewOf(SpanningForest()), "weight: 0\ncomponents: 0\nedges: {}\n");
    KruskalReconstruction tree(g);
    text(printOf(tree.bottleneck(0, 2)), "1 0 7 0"); text(printOf(tree.bottleneck(0, 3)), "0 0 0 -1");
    text(viewOf(tree.bottleneck(1, 1)), "connected: 1\nempty: 1\nvalue: 0\nedge: -1\n");
    string shape = "vertex: 3\n5: 7\n  4: 5\n    vertex: 0\n    vertex: 1\n  vertex: 2\n";
    text(printOf(tree), "4 4 5 -1 5 -1"); text(viewOf(tree), shape);
    text(viewOf(KruskalReconstructionLite(lists(g))), shape);
    text(printOf(KruskalReconstruction(Graph(0))), ""); text(viewOf(KruskalReconstruction(Graph(0))), "");
    text(viewOf(KruskalReconstructionLite({})), "");
    std::cout << "PASS printing\n";}
void exhaustive(const string &mode) {
    int bound = mode == "quick" ? 3 : 4, cases = 0;
    for (int n = 0; n <= bound; ++n) {
        vector<pair<int, int>> slots;
        for (int u = 0; u < n; ++u) { for (int v = u; v < n; ++v) { slots.push_back({u, v}); }}
        for (uint mask = 0; mask < (1U << slots.size()); ++mask) {
            Graph g(n);
            for (int i = 0; i < int(slots.size()); ++i) {
                if (mask >> i & 1U) { g.addEdge(slots[i].first, slots[i].second, (5 * i + int(mask % 11)) % 7 - 3); }}
            verify(g); ++cases;}}
    std::cout << "PASS exhaustive weighted looped graphs/forest subsets/union-tree oracles cases=" << cases << '\n';}
void fixtures() {
    lng low = std::numeric_limits<lng>::min(), high = std::numeric_limits<lng>::max();
    for (lng weight : {low, lng(-1), lng(0), lng(1), high}) {
        Graph g(5); g.addEdge(0, 1, weight); g.addEdge(1, 2, weight); g.addEdge(0, 2, weight);
        g.addEdge(0, 1, weight); g.addEdge(3, 3, low); g.addEdge(4, 4, high); verify(g);}
    Graph mixed(4); mixed.addEdge(0, 1, low); mixed.addEdge(1, 2, high); mixed.addEdge(2, 3, high);
    mixed.addEdge(0, 3, low); mixed.addEdge(1, 1, low); mixed.addEdge(0, 1, high); verify(mixed);
    KruskalReconstruction tree(mixed); auto copied = tree; auto moved = std::move(copied);
    context = "union-tree copy/move/owning snapshot";
    require(!tree.maximum && tree.value == KruskalReconstruction(mixed, false).value, "default union tree is minimum");
    require(moved.bottleneck(0, 2).value == tree.bottleneck(0, 2).value && moved.child == tree.child,
        "copy/move preserves queries and nodes");
    auto before = tree.bottleneck(1, 2); mixed.addEdge(1, 2, low);
    require(tree.bottleneck(1, 2).value == before.value, "reconstruction owns snapshot after graph insertion");
    Graph tied(4);
    for (auto [u, v] : vector<pair<int, int>>{{2, 3}, {0, 1}, {1, 2}, {0, 3}, {0, 1}, {2, 2}}) {
        tied.addEdge(u, v, 0);}
    context = "all-zero cycle/parallel/loop tie fixture edges=(2,3),(0,1),(1,2),(0,3),(0,1),(2,2)";
    for (auto result : {kruskal(tied), primSparse(tied), primDense(DenseGraph(tied)), boruvka(tied), kruskalMaximum(tied),
                        primSparseMaximum(tied), primDense(DenseGraph(tied, true)), boruvkaMaximum(tied)}) {
        sort(result.edges.begin(), result.edges.end());
        require(result.edges == vector<int>({0, 1, 2}), "canonical edge-ID tie breaking across all minimum/maximum engines");}
    for (bool maximum : {false, true}) {
        KruskalReconstruction tied_tree(tied, maximum);
        vector<int> selected(tied_tree.edge.begin() + tied.n, tied_tree.edge.end());
        require(selected == vector<int>({0, 1, 2}), "ascending/descending reconstruction canonical tie sequence");}
    std::cout << "PASS signed extrema/exact wide sums/equal-weight parallel edges/isolates/loops/copy/move\n";}
void randomCases(const string &mode) {
    int count = mode == "quick" ? 40 : mode == "full" ? 400 : 2500; std::mt19937_64 rng(seed);
    for (int test = 0; test < count; ++test) {
        int n = int(rng() % 8), m = n ? int(rng() % 12) : 0; Graph g(n);
        for (int i = 0; i < m; ++i) {
            lng w = lng(rng() % 13) - 6;
            if (test % 5 == 0 && i % 3 == 0) { w = (i & 1) ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max(); }
            g.addEdge(int(rng() % n), int(rng() % n), w);}
        verify(g);}
    std::cout << "PASS random multigraph brute forests/minimax/maximin/thresholds cases=" << count << '\n';}
void large(const string &mode) {
    int n = mode == "quick" ? 1000 : mode == "full" ? 100000 : 300000; Graph g(n);
    for (int i = 1; i < n; ++i) { g.addEdge(i - 1, i, i - n / 2); }
    context = "long increasing-weight chain n=" + std::to_string(n);
    lll expected = lll(n - 1) * n / 2 - lll(n - 1) * (n / 2);
    for (auto result : {kruskal(g), primSparse(g), boruvka(g), kruskalMaximum(g), primSparseMaximum(g), boruvkaMaximum(g)}) {
        require(result.components == 1 && int(result.edges.size()) == n - 1 && result.weight == expected,
            "large sparse forest exact total");}
    for (bool maximum : {false, true}) {
        KruskalReconstruction tree(g, maximum); auto result = tree.bottleneck(0, n - 1);
        require(result.connected && !result.empty && result.value == (maximum ? 1 - n / 2 : n - 1 - n / 2),
            "long union-tree bottleneck without recursion");
        int longest = 0;
        for (int u = 0; u < int(tree.child.size()); ++u) {
            int steps = 0;
            for (int a = u; tree.parent[a] != -1; a = tree.jump[a]) { ++steps; }
            longest = max(longest, steps);}
        require(longest <= 2 * int(std::bit_width(uint(n))), "jump pointers reach the root of a chain in O(log(n)) steps");
        int node = tree.componentAt(maximum ? n - 1 : 0, 0);
        require(tree.leaf_count[node] == (maximum ? n - n / 2 + 1 : n / 2 + 1), "long chain inclusive threshold");}
    lll least = 0, most = 0, pairs = lll(n) * (n - 1) / 2; Graph extreme(n);
    for (int i = 1; i < n; ++i) { // edge i is the maximum of i pairs and the minimum of n - i
        least += lll(i - n / 2) * (n - i); most += lll(i - n / 2) * i; extreme.addEdge(0, i, std::numeric_limits<lng>::min());}
    pairSums(g, std::nullopt, least, most); pairs *= std::numeric_limits<lng>::min(); pairSums(extreme, std::nullopt, pairs, pairs);
    for (int i = 2; i < n; i += 2) { g.addEdge(i - 2, i, 0); }
    lll lighter = expected, heavier = expected;
    for (int i = 2; i < n; i += 2) {
        lighter += min(lll(0), -lll(i - n / 2)); heavier += max(lll(0), -lll(i - 1 - n / 2));}
    for (auto [result, want] : vector<pair<SpanningForest, lll>>{{kruskal(g), lighter}, {primSparse(g), lighter}, {boruvka(g), lighter},
            {kruskalMaximum(g), heavier}, {primSparseMaximum(g), heavier}, {boruvkaMaximum(g), heavier}}) {
        require(result.components == 1 && result.weight == want, "large triangle-chain minimum/maximum totals", show(want), show(result.weight));}
    for (int part = 0; part < 3; ++part) {
        if (part) {
            std::mt19937_64 rng(seed + part); g = Graph(n / part);
            for (int i = 0; i < 2 * n; ++i) { g.addEdge(int(rng() % g.n), int(rng() % g.n), lng(rng() % (part == 1 ? 1000 : ~0ULL))); }}
        context = "large graph part=" + std::to_string(part) + " n=" + std::to_string(g.n);
        Lists adj = lists(g);
        for (bool maximum : {false, true}) {
            auto want = maximum ? kruskalMaximum(g) : kruskal(g), got = linear(g, maximum, seed); sort(want.edges.begin(), want.edges.end());
            require(got.edges == want.edges && got.weight == want.weight && got.components == want.components, "large linear forest");
            for (const auto &lite : liteForests(g, adj, maximum, seed)) {
                require(lite.weight == want.weight && lite.components == want.components, "large Lite forest");}}}
    std::cout << "PASS sparse minimum/maximum algorithms, triangle chain and deep reconstruction forest n=" << n << '\n';}
// n = 2^30, the largest size the reconstruction accepts, in a child limited to 1 GiB: it must pass the assertion and fail only to allocate.
void sizeBound() {
    context = "size bound";
#ifdef __SANITIZE_ADDRESS__
    std::cout << "NOTE size bound not run under ASan, whose shadow memory needs more address space than the 1 GiB limit\n"; return;
#endif
    struct LargestGraph { int n = 1 << 30; bool directed = false; vector<GraphEdge> edges; } g;
    std::cout.flush(); std::cerr.flush();
    pid_t pid = fork();
    if (pid == 0) {
        rlimit cap{rlim_t(1) << 30, rlim_t(1) << 30}; setrlimit(RLIMIT_AS, &cap);
        try { KruskalReconstruction tree(g); } catch (const std::bad_alloc &) { _exit(0); }
        _exit(2);}
    int status = -1;
    require(pid > 0 && waitpid(pid, &status, 0) == pid && WIFEXITED(status) && WEXITSTATUS(status) == 0,
            "KruskalReconstruction accepts n = 2^30", "bad_alloc past the assertion", "wait status=" + std::to_string(status));
    std::cout << "PASS size bound: KruskalReconstruction at n = 2^30 passes its assertion\n";}
void invalid(const string &probe) {
    Graph directed(2, true); directed.addEdge(0, 1);
    if (probe == "directed-kruskal") { (void)kruskal(directed); }
    if (probe == "directed-prim-sparse") { (void)primSparse(directed); }
    if (probe == "directed-prim-dense") { (void)primDense(DenseGraph(directed)); }
    if (probe == "directed-boruvka") { (void)boruvka(directed); }
    if (probe == "directed-linear") { (void)kargerKleinTarjan(directed); }
    if (probe == "directed-path-sum") { (void)pathMinimumSumAllPairs(directed); }
    if (probe == "directed-matching") { (void)bottleneckMatchingSum(directed, {0}, {1}); }
    Graph edge(2); edge.addEdge(0, 1, 1); Lists2 near = plain(edge); Lists pair = lists(edge);
    if (probe == "vertex-weights") { (void)pathMinimumSumAllPairs(edge, {1}); }
    if (probe == "lite-vertex-weights") { (void)pathMinimumSumAllPairsLite(near, {1}); }
    if (probe == "lite-vertex-head") { (void)pathMinimumSumAllPairsLite({{2}, {}}, {1, 1}); }
    if (probe == "vertex-costs") { (void)kruskalVertexCosts(edge, {1}); }
    if (probe == "lite-vertex-costs") { (void)kruskalVertexCostsLite(pair, {1}); }
    if (probe == "lite-vertex-costs-head") { (void)kruskalVertexCostsLite({{{2, 1}}, {}}, {1, 1}); }
    if (probe == "matching-sizes") { (void)bottleneckMatchingSum(edge, {0}, {}); }
    if (probe == "matching-first") { (void)bottleneckMatchingSum(edge, {2}, {0}); }
    if (probe == "matching-second") { (void)bottleneckMatchingSum(edge, {0}, {-1}); }
    if (probe == "lite-matching-sizes") { (void)bottleneckMatchingSumLite(pair, {0}, {}); }
    if (probe == "lite-matching-first") { (void)bottleneckMatchingSumLite(pair, {2}, {0}); }
    if (probe == "lite-matching-second") { (void)bottleneckMatchingSumLite(pair, {0}, {-1}); }
    if (probe == "complete-forest") { (void)minimumCompleteGraphWeight(Graph(2)); }
    if (probe == "complete-cycle") { (void)minimumCompleteGraphWeight(make(2, {{0, 1, 1}, {0, 1, 2}})); }
    if (probe == "complete-triangle") { (void)minimumCompleteGraphWeight(make(4, {{0, 1, 1}, {1, 2, 2}, {2, 0, 3}})); }
    if (probe == "range-cycle") { (void)pathRangeSumAllPairs(make(3, {{0, 1, 0}, {1, 2, 0}, {2, 0, 0}}), {1, 2, 3}); }
    if (probe == "directed-vertex-sum") { (void)pathMinimumSumAllPairs(directed, {1, 1}); }
    if (probe == "directed-vertex-costs") { (void)kruskalVertexCosts(directed, {1, 1}); }
    if (probe == "directed-components") { (void)kruskalComponents(directed, 1); }
    if (probe == "matching-first-negative") { (void)bottleneckMatchingSum(edge, {-1}, {0}); }
    if (probe == "matching-second-end") { (void)bottleneckMatchingSum(edge, {0}, {2}); }
    if (probe == "lite-matching-first-negative") { (void)bottleneckMatchingSumLite(pair, {-1}, {0}); }
    if (probe == "lite-matching-second-end") { (void)bottleneckMatchingSumLite(pair, {0}, {2}); }
    Graph below(2); below.addEdge(0, 1, -5);
    if (probe == "matching-shared") { (void)bottleneckMatchingSum(below, {0, 1}, {0, 1}); }
    if (probe == "lite-matching-shared") { (void)bottleneckMatchingSumLite(lists(below), {0, 1}, {0, 1}); }
    if (probe.starts_with("lite-head")) { // a neighbour past the end or below 0
        Lists bad(3); bad[0].push_back({probe.ends_with("negative") ? -1 : 3, 1});
        if (probe.starts_with("lite-head-tree")) { KruskalReconstructionLite tree(bad); } else { (void)kargerKleinTarjanLite(bad); }}
    if (probe == "ragged") { (void)ultrametricTree({{0, 1}, {1}}); }
    if (probe == "lite-ragged") { (void)ultrametricTreeLite({{0, 1}, {1}}); }
    if (probe == "directed-reconstruction") { KruskalReconstruction bad(directed); }
    if (probe == "too-many-nodes") {
        struct OversizedGraph { int n = INT_MAX / 2 + 2; bool directed = false; vector<GraphEdge> edges; } g;
        KruskalReconstruction bad(g);}
    Graph path(3); path.addEdge(0, 1); path.addEdge(1, 2);
    auto indices = [&](const auto &tree, const string &probe) { // n = 3 leaves, 5 nodes: vertex and node bounds differ.
        if (probe == "bottleneck-negative") { (void)tree.bottleneck(-1, 0); }
        if (probe == "bottleneck-end") { (void)tree.bottleneck(0, 3); }
        if (probe == "bottleneck-first-end") { (void)tree.bottleneck(3, 0); }
        if (probe == "bottleneck-past") { (void)tree.bottleneck(0, 4); }
        if (probe == "bottleneck-first-past") { (void)tree.bottleneck(4, 0); }
        if (probe == "lca-negative") { (void)tree.lca(-1, 0); }
        if (probe == "lca-end") { (void)tree.lca(0, 5); }
        if (probe == "lca-first-end") { (void)tree.lca(5, 0); }
        if (probe == "lca-past") { (void)tree.lca(0, 6); }
        if (probe == "lca-first-past") { (void)tree.lca(6, 0); }
        if (probe == "threshold-negative") { (void)tree.componentAt(-1, 0); }
        if (probe == "threshold-end") { (void)tree.componentAt(3, 0); }
        if (probe == "leaf-range-negative") { (void)tree.leafRange(-1); }
        if (probe == "leaf-range-end") { (void)tree.leafRange(5); }
        if (probe == "leaf-range-past") { (void)tree.leafRange(6); }};
    if (probe == "size-negative") { (void)KruskalReconstruction(path).componentOfSize(-1, 1); }
    if (probe == "size-end") { (void)KruskalReconstruction(path).componentOfSize(3, 1); }
    if (probe.starts_with("lite-")) { indices(KruskalReconstructionLite(lists(path)), probe.substr(5)); }
    else { indices(KruskalReconstruction(path), probe); }
    throw std::runtime_error("unknown or unasserted precondition=" + probe);}
int main(int argc, char **argv) {
    string mode = "full";
    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--mode") { mode = argv[++i]; }
            else if (arg == "--seed") { seed = std::stoull(argv[++i]); }
            else if (arg == "--invalid") { invalid(argv[++i]); }}
        fixtures(); exhaustive(mode); randomCases(mode); heavyFilter(mode); sampledForests(mode); pathSums(mode);
        ultrametricCases(mode); printing(); large(mode); sizeBound();
        std::cout << "PASS MST checks=" << checks << " seed=" << seed << '\n'; return 0;} catch (const std::exception &error) {
        std::cerr << "FAIL MST seed=" << seed << " mode=" << mode << ' ' << error.what() << '\n'; return 1;}}
