#pragma once
#include "../01-Core/01-template.hpp"

// T: O(1); M: O(n)
// R: component[u] = the index of the group of u, an arc between two groups goes to the larger index
struct SccResultLite {
    vector<int> component;
    vector<vector<int>> groups;

    template<typename Out> friend void debugView(const SccResultLite &r, Out &out) {
        out("component", r.component); out("groups", r.groups);}
};

// T: O(n + m); M: O(n)
// D: g directed, heads in [0, n)
inline SccResultLite tarjanSccLite(const vector<vector<int>> &g) {
    int n = int(g.size()), timer = 0;
    SccResultLite out{vector<int>(n, -1), {}};
    vector<int> ord(n, -1), low(n), next(n), path, active;
    for (int root = 0; root < n; ++root) {
        if (ord[root] == -1) { ord[root] = low[root] = timer++; path.push_back(root); active.push_back(root); }
        while (!path.empty()) {
            int u = path.back();
            if (next[u] < int(g[u].size())) {
                int v = g[u][next[u]++];
                assert(0 <= v && v < n);
                if (ord[v] == -1) { ord[v] = low[v] = timer++; path.push_back(v); active.push_back(v); }
                else if (out.component[v] == -1) { low[u] = min(low[u], ord[v]); }
                continue;}
            path.pop_back();
            if (!path.empty()) { low[path.back()] = min(low[path.back()], low[u]); }
            if (low[u] == ord[u]) {
                out.groups.emplace_back();
                for (int v = -1; v != u;) {
                    v = active.back(); active.pop_back();
                    out.component[v] = int(out.groups.size()) - 1; out.groups.back().push_back(v);}}}}
    for (int &c : out.component) { c = int(out.groups.size()) - 1 - c; }
    reverse(out.groups.begin(), out.groups.end());
    return out;}

// T: O((n + m) * alpha(n)); M: O(n)
// D: g directed, heads in [0, n), alpha = the inverse Ackermann function; R: fewest arcs with a path for every arc
inline vector<pair<int, int>> reachabilityRealizationLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    auto scc = tarjanSccLite(g);
    vector<int> parent(n, -1), first(n, -1), last(n, -1), cyclic(n);
    auto find = [&](int u) {
        while (parent[u] >= 0) { if (parent[parent[u]] >= 0) { parent[u] = parent[parent[u]]; } u = parent[u]; }
        return u;};
    for (int u = 0; u < n; ++u) {
        for (int v : g[u]) {
            int a = find(u), b = find(v);
            if (a == b) { continue; }
            if (parent[a] > parent[b]) { swap(a, b); }
            parent[a] += parent[b]; parent[b] = a;}}
    vector<pair<int, int>> res;
    for (const auto &group : scc.groups) {
        for (int u : group) {
            int r = find(u);
            if (last[r] == -1) { first[r] = u; }
            else { res.push_back({last[r], u}); }
            last[r] = u; cyclic[r] |= group.size() > 1;}}
    for (int u = 0; u < n; ++u) {
        int r = find(u);
        if (cyclic[r] && first[r] == u) { res.push_back({last[r], u}); }}
    return res;}
