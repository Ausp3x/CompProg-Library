#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n + m); Q: O(1); M: O(n + m)
// D: g simple, undirected, g[v] = the neighbors of v counterclockwise, each with the capacity of its arc, 1 if absent
struct PlanarEmbeddingLite {
    int n, components = 0;
    // offset[v] = the arc to g[v][0], the others follow; rev = the arc back; next, prev = along face[a], left of arc a
    vector<int> offset, from, to, rev, next, prev, face, component, outer, genus;
    vector<lng> w;
    vector<vector<int>> faces;

    template<typename E>
    explicit PlanarEmbeddingLite(const vector<vector<E>> &g) : n(int(g.size())), offset(n + 1), component(n, -1) {
        vector<vector<int>> in(n), out(n);
        for (int u = 0; u < n; ++u) {
            for (const E &e : g[u]) {
                int v; lng c = 1;
                if constexpr (std::is_same_v<E, int>) { v = e; } else { std::tie(v, c) = e; }
                assert(0 <= v && v < n);
                in[v].push_back(int(to.size())); from.push_back(u); to.push_back(v); w.push_back(c);}
            offset[u + 1] = int(to.size());}
        rev = next = prev = vector<int>(to.size()); face.assign(to.size(), -1);
        for (int v = 0; v < n; ++v) { for (int a : in[v]) { out[from[a]].push_back(a); }}
        for (int v = 0; v < n; ++v) {
            assert(in[v].size() == out[v].size());
            for (int i = 0; i < int(in[v].size()); ++i) { rev[out[v][i]] = in[v][i]; }}
        for (int a = 0; a < int(to.size()); ++a) {
            int v = from[a], b = (a == offset[v] ? offset[v + 1] : a) - 1;
            next[rev[a]] = b; prev[b] = rev[a];}
        for (int s = 0; s < n; ++s) {
            if (component[s] != -1) { continue; }
            vector<int> order{s}; component[s] = components++;
            for (int i = 0; i < int(order.size()); ++i) {
                for (int a = offset[order[i]]; a < offset[order[i] + 1]; ++a) {
                    if (component[to[a]] == -1) { component[to[a]] = component[s]; order.push_back(to[a]); }}}}
        outer.assign(components, -1); genus.assign(components, 4);
        for (int v = 0; v < n; ++v) {
            int c = component[v]; genus[c] += int(g[v].size()) - 2;
            if (g[v].empty()) { outer[c] = int(faces.size()); faces.emplace_back(); genus[c] -= 2; }
            for (int a = offset[v]; a < offset[v + 1]; ++a) {
                if (face[a] != -1) { continue; }
                faces.emplace_back(); genus[c] -= 2;
                for (int b = a; face[b] == -1; b = next[b]) { face[b] = int(faces.size()) - 1; faces.back().push_back(b); }}}
        for (int &x : genus) { x /= 4; }}

    int eulerCharacteristic() const { return n - int(to.size() / 2) + int(faces.size()); }
    // T: O((deg(u) + deg(v)) * log(deg(u) + 2)); M: O(deg(u))
    // D: u != v; R: the smallest face with both on its boundary; N: -1
    int commonFace(int u, int v) const {
        assert(0 <= u && u < n && 0 <= v && v < n);
        int res = -1; vector<int> fs(face.begin() + offset[u], face.begin() + offset[u + 1]);
        sort(fs.begin(), fs.end());
        for (int a = offset[v]; a < offset[v + 1]; ++a) {
            if (binary_search(fs.begin(), fs.end(), face[a]) && (res == -1 || face[a] < res)) { res = face[a]; }}
        return res;}

    template<typename Out> friend void debugView(const PlanarEmbeddingLite &e, Out &out) {
        out("offset", e.offset); out("to", e.to); out("w", e.w); out("next", e.next); out("prev", e.prev);
        out("face", e.face); out("faces", e.faces); out("component", e.component); out("outer", e.outer);
        out("genus", e.genus);}
};

// T: O(n + m * log(m)); M: O(n + m)
// D: g simple, undirected, xy = distinct points, abs(x), abs(y) <= 2^61, no two edges cross; E: outer is set
template<typename E>
PlanarEmbeddingLite fromDrawingLite(vector<vector<E>> g, const vector<pair<lng, lng>> &xy) {
    assert(xy.size() == g.size());
    for (int v = 0; v < int(g.size()); ++v) {
        auto dir = [&](const E &e) {
            int u;
            if constexpr (std::is_same_v<E, int>) { u = e; } else { u = e.first; }
            assert(0 <= u && u < int(g.size()));
            return pair(xy[u].first - xy[v].first, xy[u].second - xy[v].second);};
        sort(g[v].begin(), g[v].end(), [&](const E &a, const E &b) {
            auto p = dir(a), q = dir(b);
            bool hp = pair(p.second, p.first) < pair(lng(0), lng(0)), hq = pair(q.second, q.first) < pair(lng(0), lng(0));
            return hp != hq ? hq : lll(p.first) * q.second > lll(p.second) * q.first;});}
    PlanarEmbeddingLite res(g);
    for (int f = 0; f < int(res.faces.size()); ++f) {
        ulll area = 0;
        for (int a : res.faces[f]) {
            auto [x1, y1] = xy[res.from[a]]; auto [x2, y2] = xy[res.to[a]];
            area += ulll(lll(x1) * y2 - lll(y1) * x2);}
        if (!res.faces[f].empty() && lll(area) <= 0) { res.outer[res.component[res.from[res.faces[f][0]]]] = f; }}
    return res;}

// T: O(n + m); M: O(n + m)
// R: per face the (right face, w) of the arcs it lies left of, a bridge twice
inline vector<vector<pair<int, lng>>> dualGraphLite(const PlanarEmbeddingLite &e) {
    vector<vector<pair<int, lng>>> res(e.faces.size());
    for (int a = 0; a < int(e.to.size()); ++a) { res[e.face[a]].push_back({e.face[e.rev[a]], e.w[a]}); }
    return res;}

// T: O(1); M: O(m)
struct TreeCotreeLite {
    // tree = the edges (u, v), u < v, of a spanning forest; cotree = those of a dual one in the others; leftover = the rest
    vector<pair<int, int>> tree, cotree, leftover;

    template<typename Out> friend void debugView(const TreeCotreeLite &t, Out &out) {
        out("tree", t.tree); out("cotree", t.cotree); out("leftover", t.leftover);}
};

// T: O((n + m) * alpha(n + m)); M: O(n + m)
// D: alpha = the inverse Ackermann function; R: both forests greedy in arc order
inline TreeCotreeLite treeCotreeLite(const PlanarEmbeddingLite &e) {
    vector<int> p(e.n + e.faces.size()), size(p.size(), 1), rest;
    iota(p.begin(), p.end(), 0);
    auto unite = [&](int a, int b) {
        while (p[a] != a) { a = p[a] = p[p[a]]; }
        while (p[b] != b) { b = p[b] = p[p[b]]; }
        if (a == b) { return false; }
        if (size[a] > size[b]) { swap(a, b); }
        p[a] = b; size[b] += size[a]; return true;};
    TreeCotreeLite res;
    for (int a = 0; a < int(e.to.size()); ++a) {
        if (e.from[a] > e.to[a]) { continue; }
        if (unite(e.from[a], e.to[a])) { res.tree.push_back({e.from[a], e.to[a]}); } else { rest.push_back(a); }}
    for (int a : rest) {
        (unite(e.n + e.face[a], e.n + e.face[e.rev[a]]) ? res.cotree : res.leftover).push_back({e.from[a], e.to[a]});}
    return res;}

// T: O(1); M: O(m)
struct PlanarCutLite {
    lll value = 0;
    // arcs = the cut arcs (u, v) from the s side to the t side; flow[a] = the net flow of a maximum flow along arc a
    vector<pair<int, int>> arcs;
    vector<lng> flow;

    template<typename Out> friend void debugView(const PlanarCutLite &c, Out &out) {
        out("value", c.value); out("arcs", c.arcs); out("flow", c.flow);}
};

// T: O((n + m) * log(n + m)); M: O(n + m)
// D: s != t disconnected, or on a common face of a component of genus 0, every w >= 0
inline PlanarCutLite planarMinCutDualLite(const PlanarEmbeddingLite &e, int s, int t) {
    assert(0 <= s && s < e.n && 0 <= t && t < e.n && s != t);
    PlanarCutLite res; res.flow.resize(e.to.size());
    if (e.component[s] != e.component[t]) { return res; }
    int f = e.commonFace(s, t), k = int(e.faces.size());
    assert(f != -1);
    vector<int> side(e.face), via(k + 1);
    for (int a = *std::ranges::find_if(e.faces[f], [&](int b) { return e.from[b] == t; }); e.from[a] != s; a = e.next[a]) { side[a] = k; }
    vector<vector<int>> cross(k + 1);
    for (int b = 0; b < int(side.size()); ++b) { cross[side[b]].push_back(b); }
    vector<lll> dist(k + 1, -1);
    priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<>> ready;
    dist[f] = 0; ready.push({0, f});
    while (!ready.empty()) {
        auto [d, u] = ready.top(); ready.pop();
        if (d != dist[u]) { continue; }
        for (int b : cross[u]) {
            int v = side[e.rev[b]]; lll x = d + max<lng>(e.w[b], 0);
            if (dist[v] == -1 || x < dist[v]) { dist[v] = x; via[v] = b; ready.push({x, v}); }}}
    res.value = dist[k];
    for (int u = k; u != f; u = side[via[u]]) { res.arcs.push_back({e.from[via[u]], e.to[via[u]]}); }
    for (int b = 0; b < int(side.size()); ++b) { res.flow[b] = lng(dist[side[e.rev[b]]] - dist[side[b]]); }
    return res;}
