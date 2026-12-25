#pragma once
#include "../01-Core/01-template.hpp"

// D: an edge in both lists, a loop twice; R: {the edges {u, v}, u <= v, sorted, the edge of each g[u][i]}
inline pair<vector<pair<int, int>>, vector<vector<int>>> edgeIdsLite(const vector<vector<int>> &g) {
    int n = int(g.size());
    vector<array<int, 4>> es; vector<pair<int, int>> ends; vector<vector<int>> id(n);
    for (int u = 0; u < n; ++u) {
        id[u].resize(g[u].size());
        for (int i = 0; i < int(g[u].size()); ++i) {
            int v = g[u][i];
            assert(0 <= v && v < n);
            es.push_back({min(u, v), max(u, v), u, i});}}
    sort(es.begin(), es.end());
    for (int i = 0, j = 0; i < int(es.size()); i = j) {
        auto [u, v, x, y] = es[i];
        while (j < int(es.size()) && es[j][0] == u && es[j][1] == v) { ++j; }
        int h = (j - i + 1) / 2;
        assert(j - i == 2 * h && (u == v || (x == u && es[i + h][2] == v && es[i + h - 1][2] == u)));
        for (int k = i; k < i + h; ++k) {
            const auto &e = es[min(k + h, j - 1)]; id[es[k][2]][es[k][3]] = id[e[2]][e[3]] = int(ends.size()); ends.push_back({u, v});}}
    return {ends, id};}

// T: O(1); M: O(n + m)
struct LowlinkResultLite {
    // parent_arc[u] = the DFS parent of u, -1 at roots
    vector<int> tin, low, parent_arc, roots, component;
    // bridges[i] = {parent, child}; orientation[e] = {tail, head} of edge e, the edges {u, v}, u <= v, sorted
    vector<pair<int, int>> bridges, orientation;
    vector<bool> is_art;
    vector<vector<int>> components, block_vertices;

    template<typename Out> friend void debugView(const LowlinkResultLite &r, Out &out) {
        out("tin", r.tin); out("low", r.low); out("parent_arc", r.parent_arc); out("roots", r.roots);
        out("component", r.component); out("bridges", r.bridges); out("orientation", r.orientation);
        out("is_art", r.is_art); out("components", r.components); out("block_vertices", r.block_vertices);}
};

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected g, heads in [0, n), a loop twice in its list
inline LowlinkResultLite lowlinkLite(const vector<vector<int>> &g) {
    int n = int(g.size()), timer = 0;
    auto [ends, id] = edgeIdsLite(g);
    LowlinkResultLite out;
    out.tin = out.parent_arc = out.component = vector<int>(n, -1);
    out.low.resize(n); out.is_art.assign(n, false); out.orientation = ends;
    vector<int> pos(n), path, open, group; vector<char> used(ends.size());
    auto enter = [&](int u) { out.tin[u] = out.low[u] = timer++; path.push_back(u); open.push_back(u); group.push_back(u); };
    for (int s = 0; s < n; ++s) {
        if (out.tin[s] != -1) { continue; }
        out.roots.push_back(s); enter(s);
        if (g[s].empty()) { out.block_vertices.push_back({s}); }
        for (int children = 0; !path.empty();) {
            int u = path.back(), p = out.parent_arc[u];
            if (pos[u] < int(g[u].size())) {
                int v = g[u][pos[u]], e = id[u][pos[u]++];
                if (used[e]) { continue; }
                used[e] = 1; out.orientation[e] = {u, v};
                if (u == v) { out.block_vertices.push_back({u}); }
                else if (out.tin[v] == -1) { out.parent_arc[v] = u; enter(v); }
                else { out.low[u] = min(out.low[u], out.tin[v]); }
                continue;}
            path.pop_back();
            if (p == -1 || out.low[u] == out.tin[u]) {
                if (p != -1) { out.bridges.push_back({p, u}); }
                out.components.emplace_back();
                for (int v = -1; v != u;) {
                    v = group.back(); group.pop_back();
                    out.component[v] = int(out.components.size()) - 1; out.components.back().push_back(v);}}
            if (p == -1) { open.pop_back(); continue; }
            out.low[p] = min(out.low[p], out.low[u]);
            if (out.low[u] >= out.tin[p]) {
                if (p != s || children++) { out.is_art[p] = true; }
                out.block_vertices.push_back({p});
                for (int v = -1; v != u;) { v = open.back(); open.pop_back(); out.block_vertices.back().push_back(v); }}}}
    return out;}

// T: O(1); M: O(n + m)
struct StrongOrientationResultLite {
    // ok = whether the orientation is strongly connected
    bool ok = true;
    // bridge = {parent, child}, {-1, -1} if none; disconnected = two vertices of different components, {-1, -1} if none
    pair<int, int> bridge = {-1, -1}, disconnected = {-1, -1};
    // arcs[e] = {tail, head} of edge e, the edges {u, v}, u <= v, sorted
    vector<pair<int, int>> arcs;

    template<typename Out> friend void debugView(const StrongOrientationResultLite &r, Out &out) {
        out("ok", r.ok); out("bridge", r.bridge); out("disconnected", r.disconnected); out("arcs", r.arcs);}
};

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected g, heads in [0, n), a loop twice in its list; R: an orientation with the fewest SCCs
inline StrongOrientationResultLite strongOrientationLite(const vector<vector<int>> &g) {
    auto low = lowlinkLite(g);
    StrongOrientationResultLite out;
    if (!low.bridges.empty()) { out.ok = false; out.bridge = low.bridges[0]; }
    if (low.roots.size() > 1) { out.ok = false; out.disconnected = {low.roots[0], low.roots[1]}; }
    out.arcs = low.orientation;
    return out;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected g, a loop twice; R: whether all out-degrees are even, else one per component of odd m is odd
inline bool evenOutdegreeOrientationLite(const vector<vector<int>> &g, vector<pair<int, int>> &arcs) {
    int n = int(g.size());
    auto [ends, id] = edgeIdsLite(g);
    arcs = ends;
    vector<char> odd(n), seen(n), used(ends.size());
    bool even = true;
    for (int s = 0; s < n; ++s) {
        if (seen[s]) { continue; }
        seen[s] = 1;
        vector<pair<int, int>> order{{s, -1}};
        for (int i = 0; i < int(order.size()); ++i) {
            int u = order[i].first;
            for (int j = 0; j < int(g[u].size()); ++j) {
                int v = g[u][j], e = id[u][j];
                if (used[e]) { continue; }
                used[e] = 1;
                if (!seen[v]) { seen[v] = 1; order.push_back({v, e}); }
                else { arcs[e] = {u, v}; odd[u] ^= 1; }}}
        for (int i = int(order.size()) - 1; i > 0; --i) {
            auto [v, e] = order[i];
            int p = ends[e].first ^ ends[e].second ^ v;
            arcs[e] = odd[v] ? pair(v, p) : pair(p, v);
            if (!odd[v]) { odd[p] ^= 1; }}
        even = even && !odd[s];}
    return even;}

// T: O(n + m * sqrt(m) * log(m + 1) + b * (n + m) * log(n + m)); M: O(n + m)
// D: undirected g, w >= 0, a loop twice, b pairs in no triangle; R: {u, v, span} per edge, u < v, in none; N: span = -1
inline vector<tuple<int, int, lll>> localBridgesLite(const vector<vector<pair<int, lng>>> &g, bool weighted = false) {
    int n = int(g.size());
    auto h = g;
    for (auto &list : h) {
        for (auto &[v, w] : list) {
            w = weighted ? w : 1;
            assert(0 <= v && v < n && w >= 0);}
        sort(list.begin(), list.end());}
    vector<int> mark(n, -1); vector<char> done(n);
    vector<lll> dist(n, -1);
    vector<tuple<int, int, lll>> res;
    auto span = [&](int s, int t) {
        vector<int> seen{s};
        priority_queue<pair<lll, int>, vector<pair<lll, int>>, std::greater<>> pq;
        dist[s] = 0; pq.push({0, s});
        while (!pq.empty() && pq.top().second != t) {
            auto [d, u] = pq.top(); pq.pop();
            if (done[u]) { continue; }
            done[u] = 1;
            for (auto [v, w] : h[u]) {
                if ((u == s && v == t) || done[v] || (dist[v] != -1 && dist[v] <= d + w)) { continue; }
                if (dist[v] == -1) { seen.push_back(v); }
                dist[v] = d + w; pq.push({dist[v], v});}}
        lll d = dist[t];
        for (int v : seen) { dist[v] = -1; done[v] = 0; }
        return d;};
    for (int u = 0; u < n; ++u) {
        for (auto [v, w] : h[u]) { mark[v] = u; }
        for (int i = 0, j = 0; i < int(h[u].size()); i = j) {
            int v = h[u][i].first;
            while (j < int(h[u].size()) && h[u][j].first == v) { ++j; }
            if (v <= u) { continue; }
            bool triangle = false;
            if (h[v].size() <= h[u].size()) {
                for (auto [x, w] : h[v]) { triangle = triangle || (x != u && x != v && mark[x] == u); }}
            else {
                for (auto [x, w] : h[u]) {
                    triangle = triangle || (x != u && x != v && std::ranges::binary_search(h[v], x, {}, &pair<int, lng>::first));}}
            if (triangle) { continue; }
            lll d = span(u, v);
            for (int k = i; k < j; ++k) {
                lll other = j - i == 1 ? -1 : h[u][k == i ? i + 1 : i].second;
                res.push_back({u, v, d == -1 ? other : other == -1 ? d : min(d, other)});}}}
    return res;}

// T: O(1); M: O(m)
struct ReachabilityOrientationResultLite {
    // ok = whether an orientation exists; arcs[e] = {tail, head} of edge e, the edges {u, v}, u <= v, sorted
    bool ok = true;
    vector<pair<int, int>> arcs;
    // forced[e] = whether every orientation that serves the pairs has arcs[e]
    vector<bool> forced;

    template<typename Out> friend void debugView(const ReachabilityOrientationResultLite &r, Out &out) {
        out("ok", r.ok); out("arcs", r.arcs); out("forced", r.forced);}
};

// T: O(n + m * log(m + 1) + q); M: O(n + m)
// D: undirected g, a loop twice, q pairs in [0, n); R: an orientation with a path x -> y per pair (x, y); N: ok = false
inline ReachabilityOrientationResultLite reachabilityOrientationLite(const vector<vector<int>> &g,
                                                                     const vector<pair<int, int>> &pairs) {
    int n = int(g.size());
    auto [ends, id] = edgeIdsLite(g);
    ReachabilityOrientationResultLite out{true, ends, vector<bool>(ends.size())};
    vector<int> tin(n, -1), low(n), size(n, 1), via(n, -1), pos(n), order, path, least[2], most[2];
    vector<char> used(ends.size());
    for (int s = 0; s < n; ++s) {
        for (int u = s; tin[s] == -1 || !path.empty();) {
            if (tin[u] == -1) { tin[u] = low[order.size()] = int(order.size()); order.push_back(u); path.push_back(u); }
            u = path.back();
            if (pos[u] == int(g[u].size())) { path.pop_back(); continue; }
            int v = g[u][pos[u]], e = id[u][pos[u]++];
            if (used[e]) { continue; }
            used[e] = 1; out.arcs[e] = {u, v};
            if (tin[v] == -1) { via[v] = e; u = v; }
            else { low[tin[u]] = min(low[tin[u]], tin[v]); }}}
    for (int d : {0, 1}) { least[d].assign(n, n); most[d].assign(n, -1); }
    for (auto [x, y] : pairs) {
        assert(0 <= x && x < n && 0 <= y && y < n);
        int t[2] = {tin[x], tin[y]};
        for (int d : {0, 1}) {
            least[d][t[d]] = min(least[d][t[d]], t[!d]); most[d][t[d]] = max(most[d][t[d]], t[!d]);}}
    for (int i = n - 1; i >= 0; --i) {
        int u = order[i], e = via[u];
        bool up = least[0][i] < i || most[0][i] >= i + size[i], down = least[1][i] < i || most[1][i] >= i + size[i];
        if (e == -1 ? up || down : up && down && low[i] == i) { return {false, {}, {}}; }
        if (e == -1) { continue; }
        int p = tin[ends[e].first ^ ends[e].second ^ u];
        if (low[i] == i) {
            out.forced[e] = up || down;
            if (up) { swap(out.arcs[e].first, out.arcs[e].second); }}
        low[p] = min(low[p], low[i]); size[p] += size[i];
        for (int d : {0, 1}) { least[d][p] = min(least[d][p], least[d][i]); most[d][p] = max(most[d][p], most[d][i]); }}
    return out;}

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: undirected g, a loop twice; R: {r, arcs}, r = the most vertices an orientation lets every vertex reach
inline pair<int, vector<pair<int, int>>> maxMinReachOrientationLite(const vector<vector<int>> &g) {
    int n = int(g.size()), res = n;
    auto low = lowlinkLite(g);
    auto size = [&](int u) { return int(low.components[low.component[u]].size()); };
    vector<int> best = low.tin;
    vector<char> keep(n);
    for (int u = 0; u < n; ++u) { best[low.tin[u]] = u; }
    for (int i = 0, t = 0; i < n; ++i) {
        int u = best[i];
        if (low.parent_arc[u] == -1 || size(u) > size(t)) { t = u; }
        if (i + 1 < n && low.parent_arc[best[i + 1]] != -1) { continue; }
        res = min(res, size(t));
        for (int v = t; v != -1; v = low.parent_arc[v]) { keep[v] = 1; }}
    for (auto &[u, v] : low.orientation) { if (low.component[u] != low.component[v] && !keep[v]) { swap(u, v); }}
    return {res, low.orientation};}

// D: s in [0, n); R: {t, degree of t}, t last in a maximum adjacency order from s; E: index = edge ranks
inline pair<int, int> adjacencyOrderLite(int n, const vector<pair<int, int>> &es, int s, vector<int> &index) {
    vector<vector<int>> at(n);
    for (int i = 0; i < int(es.size()); ++i) { at[es[i].first].push_back(i); at[es[i].second].push_back(i); }
    vector<int> rank(n), done(n); index.assign(es.size(), 0);
    for (int k = 1, u = s;; ++k) {
        done[u] = 1;
        if (k == n) { return {u, rank[u]}; }
        for (int i : at[u]) {
            int v = es[i].first ^ es[i].second ^ u;
            if (!done[v]) { index[i] = ++rank[v]; }}
        u = -1;
        for (int v = 0; v < n; ++v) { if (!done[v] && (u == -1 || rank[v] > rank[u])) { u = v; }}}}

// D: n > 1, c > 0, z = -1 or of degree below c; R: a side without z of a cut below c edges but the one around z; N: {}
inline vector<int> smallCutLite(int n, vector<pair<int, int>> es, int z, int c) {
    vector<int> label(n), index; iota(label.begin(), label.end(), 0);
    for (int k = n; k > 1; --k) {
        auto [t, degree] = adjacencyOrderLite(k, es, label[max(z, 0)], index);
        int to = -1;
        for (int i = 0; i < int(es.size()); ++i) {
            if (index[i] >= c && (es[i].first == t || es[i].second == t)) { to = es[i].first ^ es[i].second ^ t; }}
        if (degree < c) {
            vector<int> side;
            for (int u = 0; u < n; ++u) { if (label[u] == t) { side.push_back(u); }}
            return k == 2 && z != -1 ? vector<int>{} : side;}
        auto merge = [&](int x) { x = x == t ? to : x; return x == k - 1 ? t : x; };
        for (int &x : label) { x = merge(x); }
        vector<pair<int, int>> next;
        for (auto [a, b] : es) { if (merge(a) != merge(b)) { next.push_back({merge(a), merge(b)}); }}
        es = next;}
    return {};}

// T: O(n^4 * k^2 + n^3 * k^3 + n * (n^2 + m)); M: O(n * k + m)
// D: undirected g, heads in [0, n), a loop twice; R: whether g is 2k-edge-connected; E: arcs = the edges, oriented
inline bool kArcConnectedOrientationLite(const vector<vector<int>> &g, int k, vector<pair<int, int>> &arcs) {
    int n = int(g.size()), c = 0;
    vector<pair<int, int>> ends, es;
    vector<int> live, index;
    vector<array<int, 4>> parts;
    for (int u = 0; u < n; ++u) {
        int loops = 0;
        for (int v : g[u]) {
            assert(0 <= v && v < n);
            if (v > u || (v == u && loops++ % 2)) { ends.push_back({u, v}); }}}
    int m = int(ends.size());
    sort(ends.begin(), ends.end());
    for (int e = 0; e < m; ++e) { if (ends[e].first != ends[e].second) { live.push_back(e); es.push_back(ends[e]); }}
    if (n > 1 && k > 0) { if (k > m) { return false; } c = 2 * k; }
    if (c && !smallCutLite(n, es, -1, c).empty()) { return false; }
    arcs = ends;
    for (int z = n - 1; c && z > 0; --z) {
        vector<int> rest, at;
        es.clear();
        for (int e : live) { es.push_back(ends[e]); }
        int t = adjacencyOrderLite(z + 1, es, 0, index).first;
        for (int i = 0; i < int(live.size()); ++i) {
            if (index[i] > c) { continue; }
            auto &[a, b] = ends[live[i]];
            for (int *x : {&a, &b}) { *x = *x == t ? z : *x == z ? t : *x; }
            (a == z || b == z ? at : rest).push_back(live[i]);}
        auto other = [&](int e) { return ends[e].first ^ ends[e].second ^ z; };
        while (!at.empty()) {
            int e = at.back(), u = other(e); at.pop_back();
            vector<char> bad(z + 1);
            for (int i = int(at.size()); i--;) {
                int f = at[i], v = other(f);
                if (bad[v]) { continue; }
                es = {{u, v}};
                for (int x : rest) { es.push_back(ends[x]); }
                for (int x : at) { if (x != f) { es.push_back(ends[x]); }}
                auto cut = smallCutLite(z + 1, es, z, c);
                for (int x : cut) { bad[x] = 1; }
                if (!cut.empty()) { continue; }
                parts.push_back({e, ends[e].first == z, f, ends[f].second == z});
                if (u != v) { rest.push_back(int(ends.size())); }
                ends.push_back({u, v}); at.erase(at.begin() + i);
                break;}}
        live = rest;}
    vector<int> back(ends.size());
    for (int i = int(parts.size()); i--;) {
        auto [e, x, f, y] = parts[i];
        back[e] = back[m + i] ^ x; back[f] = back[m + i] ^ y;}
    for (int e = 0; e < m; ++e) { if (back[e]) { swap(arcs[e].first, arcs[e].second); }}
    return true;}
