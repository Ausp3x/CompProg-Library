#pragma once
#include "../01-Core/01-template.hpp"

// T: O(1); M: O(n)
// R: unique = whether order is the only one; N: acyclic = false, order empty, unique = false, cycle = v, ..., v
struct TopologicalResultLite {
    bool acyclic = true;
    vector<int> order, cycle;
    bool unique = false;

    template<typename Out> friend void debugView(const TopologicalResultLite &r, Out &out) {
        out("acyclic", r.acyclic); out("order", r.order); out("cycle", r.cycle); out("unique", r.unique);}
};

// D: heads in [0, n); R: {reverse DFS finishing order, {}}; N: {{}, the first directed cycle v, ..., v}
inline pair<vector<int>, vector<int>> dfsOrderLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    vector<int> state(n), pos(n), path, order;
    for (int s = 0; s < n; ++s) {
        if (!state[s]) { state[s] = 1; path.push_back(s); }
        while (!path.empty()) {
            int u = path.back();
            if (pos[u] == int(g[u].size())) { state[u] = 2; order.push_back(u); path.pop_back(); continue; }
            int v = g[u][pos[u]++];
            assert(0 <= v && v < n);
            if (state[v] == 1) {
                path.erase(path.begin(), std::find(path.begin(), path.end(), v)); path.push_back(v);
                return {{}, path};}
            if (!state[v]) { state[v] = 1; path.push_back(v); }}}
    reverse(order.begin(), order.end());
    return {order, {}};}

// D: order = a topological order of g, or fewer than n vertices when g has a cycle; R: its result
inline TopologicalResultLite orderedLite(const vector<vector<int>> &g, const vector<int> &order) {
    int n = int(g.size()), linked = 0;
    if (int(order.size()) != n) { return {false, {}, dfsOrderLite(g).second, false}; }
    for (int i = 1; i < n; ++i) {
        const auto &a = g[order[i - 1]];
        linked += std::find(a.begin(), a.end(), order[i]) != a.end();}
    return {true, order, {}, linked + 1 >= n};}

// D: heads in [0, n)
inline vector<int> inDegreesLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    vector<int> res(n);
    for (const auto &a : g) { for (int v : a) { assert(0 <= v && v < n); ++res[v]; }}
    return res;}

// D: heads in [0, n); R: the Kahn order that takes the maximum ready vertex under cmp first, cut short by a cycle
template<typename C>
vector<int> kahnHeapLite(const vector<vector<int>> &g, C cmp) {
    vector<int> degree = inDegreesLite(g), order;
    priority_queue<int, vector<int>, C> ready(cmp);
    for (int u = 0; u < int(g.size()); ++u) { if (!degree[u]) { ready.push(u); }}
    while (!ready.empty()) {
        int u = ready.top(); ready.pop(); order.push_back(u);
        for (int v : g[u]) { if (--degree[v] == 0) { ready.push(v); }}}
    return order;}

// T: O(n + m); M: O(n)
// D: heads in [0, n)
inline TopologicalResultLite topologicalSortLite(const vector<vector<int>> &g) {
    vector<int> degree = inDegreesLite(g), order;
    for (int u = 0; u < int(g.size()); ++u) { if (!degree[u]) { order.push_back(u); }}
    for (int i = 0; i < int(order.size()); ++i) { for (int v : g[order[i]]) { if (--degree[v] == 0) { order.push_back(v); }}}
    return orderedLite(g, order);}

// T: O(m + n * log(n + 1)); M: O(n)
// D: heads in [0, n); R: the lexicographically smallest order
inline TopologicalResultLite topologicalSortSmallestLite(const vector<vector<int>> &g) {
    return orderedLite(g, kahnHeapLite(g, std::greater<int>{}));}

// T: O(m + n * log(n + 1)); M: O(n)
// D: heads in [0, n); R: the lexicographically largest order
inline TopologicalResultLite topologicalSortLargestLite(const vector<vector<int>> &g) {
    return orderedLite(g, kahnHeapLite(g, std::less<int>{}));}

// T: O(m + n * log(n + 1)); M: O(n + m)
// D: heads in [0, n); R: the order of the lexicographically smallest position array (vertex 0 earliest, then 1, ...)
inline TopologicalResultLite topologicalSortEarliestLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    vector<vector<int>> rev(n);
    for (int u = 0; u < n; ++u) { for (int v : g[u]) { assert(0 <= v && v < n); rev[v].push_back(u); }}
    auto order = kahnHeapLite(rev, std::less<int>{});
    reverse(order.begin(), order.end());
    return orderedLite(g, order);}

// T: O(n + m); M: O(n)
// D: heads in [0, n); R: the reverse DFS finishing order
inline TopologicalResultLite topologicalSortDfsLite(const vector<vector<int>> &g) { return orderedLite(g, dfsOrderLite(g).first); }

// T: O(1); M: O(n)
// R: layers[i] = the vertices whose longest incoming path has i arcs, increasing; N: acyclic = false, layers empty
struct GenerationsResultLite {
    bool acyclic = true;
    vector<vector<int>> layers;
    vector<int> cycle;

    template<typename Out> friend void debugView(const GenerationsResultLite &r, Out &out) {
        out("acyclic", r.acyclic); out("layers", r.layers); out("cycle", r.cycle);}
};

// T: O(n + m); M: O(n)
// D: heads in [0, n)
inline GenerationsResultLite topologicalGenerationsLite(const vector<vector<int>> &g) {
    auto topo = topologicalSortLite(g);
    if (!topo.acyclic) { return {false, {}, topo.cycle}; }
    int n = int(g.size()), depth = 0;
    vector<int> level(n);
    for (int u : topo.order) {
        depth = max(depth, level[u] + 1);
        for (int v : g[u]) { level[v] = max(level[v], level[u] + 1); }}
    GenerationsResultLite res; res.layers.resize(depth);
    for (int u = 0; u < n; ++u) { res.layers[level[u]].push_back(u); }
    return res;}

// T: O(n + m + limit * n) expected; M: O(n + m + limit * n)
// D: heads in [0, n), limit >= 0; R: min(limit, their number) distinct topological orders, empty for a cyclic g
inline vector<vector<int>> allTopologicalSortsLite(const vector<vector<int>> &g, int limit) {
    struct HashLite {
        size_t operator()(ulng x) const {
            static const ulng seed = std::chrono::steady_clock::now().time_since_epoch().count();
            x += seed + 0x9e3779b97f4a7c15; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9; x = (x ^ (x >> 27)) * 0x94d049bb133111eb;
            return x ^ (x >> 31);}
    };
    vector<vector<int>> res;
    auto t = topologicalSortLite(g);
    if (!limit || !t.acyclic) { return res; }
    int n = int(g.size());
    vector<int> label(n), a(n), pos(n), order(n);
    for (int i = 0; i < n; ++i) { label[t.order[i]] = a[i] = pos[i] = i; }
    unordered_set<ulng, HashLite> arc;
    for (int u = 0; u < n; ++u) { for (int v : g[u]) { arc.insert(ulng(label[u]) * n + label[v]); }}
    while (true) {
        for (int i = 0; i < n; ++i) { order[i] = t.order[a[i]]; }
        res.push_back(order);
        if (int(res.size()) >= limit) { return res; }
        int k = n - 1;
        for (; k >= 0; --k) {
            int j = pos[k];
            if (j > 0 && !arc.contains(ulng(a[j - 1]) * n + k)) {
                int l = a[j - 1]; a[j - 1] = k; a[j] = l; pos[k] = j - 1; pos[l] = j;
                break;}
            for (; j < k; ++j) { a[j] = a[j + 1]; pos[a[j]] = j; }
            a[k] = k; pos[k] = k;}
        if (k < 0) { return res; }}}
