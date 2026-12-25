#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + m * 64); Q: O(64); M: O(n + m)
// D: g undirected; R: a walk value is the XOR of the bit patterns ulng(w) along a walk, repeated edges included
struct XorWalkLite {
    vector<int> component;
    // dist = the forest path value from the minimum vertex of the component
    vector<ulng> dist;
    // basis[c] = the span of the cycle values of component c, decreasing, each leading bit in one element
    vector<vector<ulng>> basis;

    explicit XorWalkLite(const vector<vector<pair<int, lng>>> &g) : component(g.size(), -1), dist(g.size()) {
        int n = int(g.size());
        for (int s = 0; s < n; ++s) {
            if (component[s] != -1) { continue; }
            vector<int> order{s};
            vector<ulng> b;
            component[s] = int(basis.size());
            for (int i = 0; i < int(order.size()); ++i) {
                int u = order[i];
                for (auto [v, w] : g[u]) {
                    assert(0 <= v && v < n);
                    if (component[v] == -1) { component[v] = component[s]; dist[v] = dist[u] ^ ulng(w); order.push_back(v); }
                    ulng x = reduce(b, dist[u] ^ dist[v] ^ ulng(w));
                    if (!x) { continue; }
                    for (ulng &y : b) { y = min(y, y ^ x); }
                    b.insert(upper_bound(b.begin(), b.end(), x, std::greater<>()), x);}}
            basis.push_back(b);}}

    // R: the number of distinct u to v walk values
    ulll count(int u, int v) const {
        assert(0 <= u && u < int(dist.size()) && 0 <= v && v < int(dist.size()));
        return component[u] != component[v] ? 0 : ulll(1) << basis[component[u]].size();}
    bool contains(int u, int v, ulng x) const {
        return count(u, v) && !reduce(basis[component[u]], x ^ dist[u] ^ dist[v]);}
    // D: u and v connected
    ulng minXorWalk(int u, int v) const {
        assert(count(u, v));
        return reduce(basis[component[u]], dist[u] ^ dist[v]);}
    // D: u and v connected
    ulng maxXorWalk(int u, int v) const {
        assert(count(u, v));
        ulng x = dist[u] ^ dist[v];
        for (ulng y : basis[component[u]]) { x = max(x, x ^ y); }
        return x;}
    // D: k < count(u, v); R: the k-th smallest walk value, 0-based
    ulng kth(int u, int v, ulng k) const {
        assert(k < count(u, v));
        const auto &b = basis[component[u]];
        ulng x = reduce(b, dist[u] ^ dist[v]);
        for (int i = int(b.size()) - 1; i >= 0; --i, k >>= 1) { if (k & 1) { x ^= b[i]; }}
        return x;}

    template<typename Out> friend void debugView(const XorWalkLite &a, Out &out) {
        out("component", a.component); out("dist", a.dist); out("basis", a.basis);}

protected:
    static ulng reduce(const vector<ulng> &b, ulng x) {
        for (ulng y : b) { x = min(x, x ^ y); }
        return x;}
};

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// S: O(n + m * log(m)); Q: O(k * (log(m) + min(k, 64))); M: O(n + m)
// D: g undirected, k = edges.size()
struct CutSpaceHashLite {
    // label[{u, v}] = {the XOR of the labels of the u-v edges, their number (doubled for u = v)}, u <= v
    map<pair<int, int>, pair<ulng, int>> label;

    explicit CutSpaceHashLite(const vector<vector<int>> &g, ulng seed = rndLite) {
        int n = int(g.size());
        std::mt19937_64 rng(seed);
        vector<int> parent(n, -2), order;
        vector<ulng> acc(n);
        for (int s = 0; s < n; ++s) {
            if (parent[s] != -2) { continue; }
            parent[s] = -1; order.push_back(s);
            for (int i = int(order.size()) - 1; i < int(order.size()); ++i) {
                int u = order[i];
                for (int v : g[u]) {
                    assert(0 <= v && v < n);
                    if (parent[v] == -2) { parent[v] = u; order.push_back(v); }
                    if (u <= v) { ++label[{u, v}].second; }}}}
        for (auto &[e, x] : label) {
            auto [u, v] = e;
            if (parent[u] != v && parent[v] != u) { x.first = rng(); acc[u] ^= x.first; acc[v] ^= x.first; }}
        for (int i = n - 1; i >= 0; --i) {
            int v = order[i], p = parent[v];
            if (p != -1) { label[std::minmax(v, p)].first = acc[v]; acc[p] ^= acc[v]; }}}

    // D: vertex pairs, one per copy; R: removing them splits a component, a wrong true with probability below 2^(k - 64)
    bool disconnects(const vector<pair<int, int>> &edges) const {
        if (edges.size() > 64) { return true; }
        map<pair<int, int>, int> gone;
        for (auto [u, v] : edges) { ++gone[std::minmax(u, v)]; }
        vector<ulng> b;
        for (auto [e, k] : gone) {
            auto it = label.find(e);
            assert(it != label.end());
            auto [x, copies] = it->second;
            if (k < copies) { continue; }
            for (ulng y : b) { x = min(x, x ^ y); }
            if (!x) { return true; }
            b.push_back(x);}
        return false;}

    template<typename Out> friend void debugView(const CutSpaceHashLite &a, Out &out) { out("label", a.label); }
};
