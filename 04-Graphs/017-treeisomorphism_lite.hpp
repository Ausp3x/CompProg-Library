#pragma once

#include "../01-Core/01-template.hpp"

// D: r in [0, n); R: the parents, -1 at r, and a top-down order of g rooted at r
inline pair<vector<int>, vector<int>> rootedLite(const vector<vector<int>> &g, int r) {
    int n = int(g.size());
    assert(0 <= r && r < n);
    vector<int> par(n, -1), order{r};
    for (int i = 0; i < int(order.size()); ++i) {
        for (int v : g[order[i]]) {
            assert(0 <= v && v < n);
            if (v != r && par[v] == -1) { par[v] = order[i]; order.push_back(v); }}}
    assert(int(order.size()) == n);
    return {par, order};}
// D: n >= 1; R: as rootedLite at the center of g, or at a virtual vertex n joined to both centers
inline pair<vector<int>, vector<int>> centeredLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    auto [par, order] = rootedLite(g, rootedLite(g, 0).second.back());
    vector<int> path;
    for (int v = order.back(); v != -1; v = par[v]) { path.push_back(v); }
    int k = int(path.size()), c = path[(k - 1) / 2];
    std::tie(par, order) = rootedLite(g, c);
    if (k % 2 == 0) { par.push_back(-1); par[c] = par[path[k / 2]] = n; order.insert(order.begin(), n); }
    return {par, order};}
struct ClassesLite {
    // id[v] = the class rank by height, then by sorted child ids; kids = the children of v by id from start[v] on
    vector<int> id, start, kids;

    // D: par[v] = -1 at a root, order holds each vertex before its children
    ClassesLite(const vector<int> &par, const vector<int> &order) : id(par.size(), -1), start(par.size() + 1) {
        int n = int(par.size()), h = 0, k = 0;
        vector<int> at(n), pos(n), link(n), st;
        for (int i = int(order.size()) - 1; i >= 0; --i) {
            int v = order[i], p = par[v];
            if (p != -1) { at[p] = max(at[p], at[v] + 1); ++start[p + 1]; }
            h = max(h, at[v] + 1);}
        for (int v = 0; v < n; ++v) { pos[v] = start[v]; start[v + 1] += start[v]; }
        kids.resize(start[n]);
        vector<int> mark(h, -1), step(h), head(h, -1), sib(h), ends(h, -1);
        for (int v = 0; v < n; ++v) { if (start[v] == start[v + 1]) { link[v] = ends[0]; ends[0] = v; }}
        for (int x = 0; x < h; ++x) {
            for (st.assign(1, x); !st.empty();) {
                int t = st.back(); st.pop_back();
                for (int v = ends[t]; v != -1; v = link[v]) {
                    int p = par[v];
                    id[v] = k;
                    if (p == -1) { continue; }
                    int &a = at[p];
                    kids[pos[p]++] = v;
                    if (mark[a] != k) {
                        mark[a] = k; step[a] = int(head.size()); sib.push_back(head[a]); head[a] = step[a];
                        mark.push_back(-1); step.push_back(0); head.push_back(-1); ends.push_back(-1);}
                    a = step[a];
                    if (pos[p] == start[p + 1]) { link[p] = ends[a]; ends[a] = p; }}
                k += ends[t] != -1;
                for (int u = head[t]; u != -1; u = sib[u]) { st.push_back(u); }}}}
};
// D: a, b as rootedLite or centeredLite, n = the vertices of a, not counting a virtual one; N: {} when a and b differ
inline vector<int> matchLite(pair<vector<int>, vector<int>> a, const pair<vector<int>, vector<int>> &b, int n) {
    auto &[par, order] = a;
    int m = int(par.size()), k = int(order.size()), r = order[0], s = b.second[0] + m;
    for (int p : b.first) { par.push_back(p == -1 ? -1 : p + m); }
    for (int v : b.second) { order.push_back(v + m); }
    ClassesLite cl(par, order);
    if (cl.id[r] != cl.id[s]) { return {}; }
    vector<int> res(m, s);
    for (int i = 0; i < k; ++i) {
        int u = order[i], v = res[u];
        for (int j = cl.start[u], l = cl.start[v]; j < cl.start[u + 1]; ++j, ++l) { res[cl.kids[j]] = cl.kids[l]; }}
    res.resize(n);
    for (int &x : res) { x -= m; }
    return res;}

// T: O(n); M: O(n)
// D: g an undirected tree, root in [0, n); R: ids 0, 1, ..., equal iff the subtrees are isomorphic, by height first
inline vector<int> rootedTreeClassificationLite(const vector<vector<int>> &g, int root) {
    auto [par, order] = rootedLite(g, root);
    return ClassesLite(par, order).id;}

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// T: O(n); M: O(n)
// D: as rootedTreeClassificationLite; R: a hash per subtree, equal if isomorphic, else with probability < n / 2^60
inline vector<ulng> rootedTreeHashLite(const vector<vector<int>> &g, int root, ulng seed = rndLite) {
    constexpr ulng P = (ulng(1) << 61) - 1;
    auto [par, order] = rootedLite(g, root);
    vector<int> height(g.size());
    vector<ulng> res(g.size(), 1);
    auto mix = [&](ulng x) {
        x += seed + 0x9e3779b97f4a7c15ULL;
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return (x ^ (x >> 31)) % P;};
    for (int i = int(order.size()) - 1; i > 0; --i) {
        int v = order[i], p = par[v];
        height[p] = max(height[p], height[v] + 1);}
    for (int i = int(order.size()) - 1; i > 0; --i) {
        int v = order[i], p = par[v];
        ulll y = ulll(res[p]) * ((mix(ulng(height[p])) + res[v]) % P);
        ulng z = ulng(y & P) + ulng(y >> 61);
        res[p] = z >= P ? z - P : z;}
    return res;}

// T: O(n); M: O(n)
// D: g an undirected tree, n >= 1; R: ids 0, 1, ..., equal for u and v iff g rooted at u and at v are isomorphic
inline vector<int> allRootsClassificationLite(const vector<vector<int>> &g) {
    auto [par, order] = centeredLite(g);
    ClassesLite cl(par, order);
    int n = int(g.size()), m = int(par.size()), k = 1;
    vector<int> orbit(m), rep(m, -1);
    for (int v : order) {
        int r = rep[orbit[v]] == -1 ? (rep[orbit[v]] = v) : rep[orbit[v]];
        for (int i = cl.start[v], j = cl.start[r]; i < cl.start[v + 1]; ++i, ++j) {
            int u = cl.kids[i];
            bool same = i > cl.start[v] && cl.id[u] == cl.id[cl.kids[i - 1]];
            orbit[u] = r != v ? orbit[cl.kids[j]] : same ? orbit[cl.kids[i - 1]] : k++;}}
    orbit.resize(n);
    for (int &x : orbit) { x -= m - n; }
    return orbit;}

// T: O(n); M: O(n)
// D: g, h undirected trees with roots r and s, n = the vertices of both; R: the vertex of h for each vertex of g; N: {}
inline vector<int> rootedTreeIsomorphismLite(const vector<vector<int>> &g, int r, const vector<vector<int>> &h, int s) {
    return matchLite(rootedLite(g, r), rootedLite(h, s), int(g.size()));}

// T: O(n); M: O(n)
// D: g and h undirected trees, n >= 1; R: the vertex of h for each vertex of g; N: {}
inline vector<int> unrootedTreeIsomorphismLite(const vector<vector<int>> &g, const vector<vector<int>> &h) {
    return g.size() == h.size() ? matchLite(centeredLite(g), centeredLite(h), int(g.size())) : vector<int>();}

// T: O(n); M: O(n)
// D: g an undirected tree, n >= 1, root in [-1, n); R: equal iff the trees are isomorphic, for root = -1 without a root
inline string treeCanonicalStringLite(const vector<vector<int>> &g, int root = -1) {
    auto [par, order] = root == -1 ? centeredLite(g) : rootedLite(g, root);
    ClassesLite cl(par, order);
    string res;
    for (vector<int> st{order[0]}; !st.empty();) {
        int v = st.back(); st.pop_back();
        if (v < 0) { res += ')'; continue; }
        if (v < int(g.size())) { res += '('; st.push_back(~v); }
        for (int i = cl.start[v + 1] - 1; i >= cl.start[v]; --i) { st.push_back(cl.kids[i]); }}
    return res;}

// T: O(n); M: O(n)
// D: g an undirected tree, n >= 1, root in [-1, n), M has M(int) and *=; R: those that fix root, all for root = -1
template<typename M>
M automorphismCountLite(const vector<vector<int>> &g, int root = -1) {
    auto [par, order] = root == -1 ? centeredLite(g) : rootedLite(g, root);
    ClassesLite cl(par, order);
    M res = M(1);
    for (int i = 1, run = 1; i < int(cl.kids.size()); ++i) {
        int u = cl.kids[i - 1], v = cl.kids[i];
        run = par[u] == par[v] && cl.id[u] == cl.id[v] ? run + 1 : 1;
        if (run > 1) { res *= M(run); }}
    return res;}
