#pragma once
#include "../01-Core/01-template.hpp"
#include "001-graph.hpp"

// T: O(1); M: O(1)
// R: entry = the first cycle vertex, or the last vertex and cycle_length = 0, tail = the steps from the start to entry
struct FunctionalOrbit {
    int entry, tail, cycle_length;

    // T: O(1); M: O(1)
    friend ostream &operator<<(ostream &os, const FunctionalOrbit &r) {
        return os << r.entry << ' ' << r.tail << ' ' << r.cycle_length;}
    template<class Out> friend void debugView(const FunctionalOrbit &r, Out &out) {
        out("entry", r.entry); out("tail", r.tail); out("cycle_length", r.cycle_length);}
};

// T: O(tail + cycle_length + 1); M: O(1)
// D: next[u] in [-1, n), -1 ends the walk
inline FunctionalOrbit functionalOrbit(const vector<int> &next, int start) {
    assert(next.size() <= size_t(INT_MAX)); [[maybe_unused]] int n = int(next.size());
    assert(0 <= start && start < n);
    auto step = [&](int u) { return u == -1 ? -1 : next[u]; };
    int a = step(start), b = step(step(start));
    while (a != -1 && b != -1 && a != b) { a = step(a); b = step(step(b)); }
    if (a == -1 || b == -1) {
        int u = start, d = 0;
        while (step(u) != -1) { u = step(u); ++d; }
        return {u, d, 0};}
    int tail = 0; a = start;
    while (a != b) { a = step(a); b = step(b); ++tail; }
    int length = 1; b = step(a);
    while (b != a) { b = step(b); ++length; }
    return {a, tail, length};}

// S: O(n); Q: O(log(n)); M: O(n)
// D: next[u] in [-1, n), -1 ends the walk
struct FunctionalGraph {
    int n;
    // component = the cycles by minimum vertex, then the terminals; cycle = -1 without a cycle, position = -1 off it
    vector<int> successor, component, cycle, entry, depth, position, tin, tout;
    // cycles[c] = cycle c from its minimum vertex
    vector<vector<int>> cycles;
    struct Node { int up, top, skip, len; };
    // node[tin[u]] = up: tin[successor[u]] or -1, top: [top, tin[u]] is a path of successors, skip: tin of len steps on
    vector<Node> node;
    // pre[tin[u]] = u, the deepest child of a vertex first; mate[u] = the cycle vertex in step with u, entry[u] without one
    vector<int> pre, mate;
    // cohort = the vertices by (tin[mate], depth, tin); cohort_at[u] = the index of u
    vector<int> cohort, cohort_at;

    explicit FunctionalGraph(vector<int> next = {}) : n(0), successor(std::move(next)) {
        assert(successor.size() <= size_t(INT_MAX)); n = int(successor.size());
        component.assign(n, -1); cycle.assign(n, -1); entry.resize(n); depth.resize(n);
        position.assign(n, -1); tin.resize(n); tout.resize(n); pre.resize(n); mate.resize(n); node.reserve(n);
        vector<int> degree(n), size(n, 1), height(n), deep(n, -1), order;
        for (int &v : successor) { assert(-1 <= v && v < n); if (0 <= v && v < n) { ++degree[v]; } else { v = -1; }} // guard
        for (int u = 0; u < n; ++u) { if (!degree[u]) { order.push_back(u); }}
        for (int i = 0; i < int(order.size()); ++i) {
            int u = order[i], v = successor[u];
            if (v == -1) { continue; }
            size[v] += size[u];
            if (height[v] <= height[u]) { height[v] = height[u] + 1; deep[v] = u; }
            if (!--degree[v]) { order.push_back(v); }}
        int timer = 0;
        auto place = [&](int u) { tin[u] = timer; timer += size[u]; tout[u] = timer; };
        for (int u = 0; u < n; ++u) {
            if (!degree[u] || cycle[u] != -1) { continue; }
            int c = int(cycles.size()), v = u; cycles.emplace_back();
            do {
                component[v] = cycle[v] = c; entry[v] = v;
                position[v] = int(cycles.back().size()); cycles.back().push_back(v); v = successor[v];} while (v != u);
            for (int i = int(cycles[c].size()) - 1; i >= 0; --i) { place(cycles[c][i]); }}
        int components = int(cycles.size());
        for (int u = 0; u < n; ++u) { if (successor[u] == -1) { component[u] = components++; entry[u] = u; place(u); }}
        vector<int> last = tout;
        for (int i = int(order.size()) - 1; i >= 0; --i) {
            int u = order[i], v = successor[u];
            if (v == -1) { continue; }
            component[u] = component[v]; cycle[u] = cycle[v]; entry[u] = entry[v]; depth[u] = depth[v] + 1;
            tin[u] = u == deep[v] ? tin[v] + 1 : (last[v] -= size[u]); tout[u] = last[u] = tin[u] + size[u];}
        for (int u = 0; u < n; ++u) {
            pre[tin[u]] = u; mate[u] = entry[u];
            if (cycle[u] != -1) {
                const auto &c = cycles[cycle[u]]; int len = int(c.size());
                mate[u] = c[((position[entry[u]] - depth[u]) % len + len) % len];}}
        for (int i = 0; i < n; ++i) {
            int u = pre[i], p = successor[u] == -1 ? -1 : tin[successor[u]];
            if (p == -1 || p >= i) { node.push_back({p, i, i, 0}); continue; }
            int top = node[p].top, skip = node[p].skip, len = node[p].len; bool far = len == node[skip].len;
            node.push_back({p, depth[u] && p == i - 1 ? top : i, far ? node[skip].skip : p, far ? 2 * len + 1 : 1});}
        cohort = pre; cohort_at.resize(n);
        auto arrange = [&](auto key) {
            vector<int> start(size_t(n) + 1), from = cohort;
            for (int u : from) { ++start[key(u) + 1]; }
            for (int i = 0; i < n; ++i) { start[i + 1] += start[i]; }
            for (int u : from) { cohort_at[u] = start[key(u)]++; cohort[cohort_at[u]] = u; }};
        arrange([&](int u) { return depth[u]; }); arrange([&](int u) { return tin[mate[u]]; });}

    // T: O(n); M: O(n)
    // D: directed g, at most one arc out of a vertex
    template<class G = Graph>
    static vector<int> successors(const G &g) {
        assert(g.directed); vector<int> next(g.n, -1);
        for (int u = 0; u < g.n; ++u) {
            assert(g[u].size() <= 1); if (!g[u].empty()) { next[u] = g.arcs[g[u][0]].to; }}
        return next;}
    template<class G = Graph>
    explicit FunctionalGraph(const G &g) : FunctionalGraph(successors(g)) {}

    // N: -1 past the end
    int jump(int u, ulng k) const {
        if (!check(u)) { return -1; }
        if (k <= ulng(depth[u])) {
            int i = tin[u], left = int(k);
            while (left > i - node[i].top) {
                bool far = node[i].len <= left; left -= far ? node[i].len : 1; i = far ? node[i].skip : node[i].up;}
            return pre[i - left];}
        int c = cycle[u]; if (c == -1) { return -1; }
        int len = int(cycles[c].size());
        return cycles[c][(ulng(position[mate[u]]) + k % len) % len];}
    // T: O(1); M: O(1)
    // N: -1 when no walk from u reaches v
    int distance(int u, int v) const {
        check(u); check(v);
        if (component[u] != component[v]) { return -1; }
        if (depth[v] || cycle[v] == -1) {
            return tin[v] <= tin[u] && tin[u] < tout[v] ? depth[u] - depth[v] : -1;}
        int len = int(cycles[cycle[v]].size());
        int d = int((lng(position[v]) - position[entry[u]] + len) % len);
        return depth[u] + d;}
    // T: O(1); M: O(1)
    bool reachable(int u, int v) const { return distance(u, v) != -1; }
    // T: O(n); M: O(n)
    // R: res[u] = jump(u, k)
    vector<int> jumpAll(ulng k) const {
        vector<int> path(n), res(n);
        for (int u : pre) {
            path[depth[u]] = u; res[u] = k <= ulng(depth[u]) ? path[depth[u] - k] : jump(u, k);}
        return res;}

    // T: O(1 + out); M: O(1)
    // R: every v with jump(v, k) = u, in no given order
    vector<int> jumpInverse(int u, ulng k) const {
        return preimages<vector<int>>(u, k, [](auto l, auto r, auto in) { return vector<int>(l, std::find_if_not(l, r, in)); });}
    // R: the number of v with jump(v, k) = u
    int jumpInverseCount(int u, ulng k) const {
        return preimages<int>(u, k, [](auto l, auto r, auto in) { return int(std::partition_point(l, r, in) - l); });}

    // R: the least k with jump(u, k) = jump(v, k) a vertex; N: -1
    int firstMeeting(int u, int v) const {
        if (!check(u) || !check(v)) { return -1; }
        if (u == v) { return 0; }
        if (component[u] != component[v]) { return -1; }
        if (depth[u] != depth[v]) { return cycle[u] != -1 && mate[u] == mate[v] ? max(depth[u], depth[v]) : -1; }
        if (entry[u] != entry[v]) { return -1; }
        int time = 0, i = tin[u], j = tin[v];
        while (i != j) {
            const Node &a = node[i], &b = node[j]; bool far = a.skip != b.skip;
            time += far ? a.len : 1; i = far ? a.skip : a.up; j = far ? b.skip : b.up;}
        return time;}
    // R: {x, y}, jump(u, x) = jump(v, y) a vertex, of least max(x, y), then min(x, y), then x >= y; N: {-1, -1}
    pair<int, int> rendezvous(int u, int v) const {
        check(u); check(v);
        if (component[u] != component[v]) { return {-1, -1}; }
        if (entry[u] == entry[v]) {
            int k = min(depth[u], depth[v]), x = depth[u] - k, y = depth[v] - k;
            int time = firstMeeting(jump(u, x), jump(v, y)); return {x + time, y + time};}
        pair<int, int> a{distance(u, entry[v]), depth[v]}, b{depth[u], distance(v, entry[u])};
        auto cost = [](pair<int, int> p) { return tuple(max(p.first, p.second), min(p.first, p.second), p.first < p.second); };
        return cost(b) < cost(a) ? b : a;}
    // T: O(1); M: O(1)
    // R: the number of vertices the walk from u visits
    int orbitLength(int u) const {
        check(u); return depth[u] + (cycle[u] == -1 ? 1 : int(cycles[cycle[u]].size()));}

    // T: O(n); M: O(n)
    // R: res[v] = the number of u with distance(u, v) in [0, k]
    vector<int> predecessorCountAll(ulng k) const { return spread(vector<int>(n, 1), k, true); }
    // T: O(n); M: O(n)
    // D: T a ring, k * the sum of |values| in a signed T; R: res[v] = the sum of values[u], jump(u, x) = v, x in [1, k]
    template<class T>
    vector<T> pushSumAll(const vector<T> &values, ulng k) const {
        assert(values.size() == size_t(n)); vector<T> res(n, T(0));
        if (!k) { return res; }
        for (int u = 0; u < n; ++u) { if (successor[u] != -1) { res[successor[u]] += values[u]; }}
        return spread(res, k - 1, false);}

    // T: O(n); M: O(cycles.size())
    // D: values[u] labels u; R: out[c] = the fold of cycles[c] in order
    template<class M>
    vector<typename M::S> cycleAggregates(const vector<typename M::S> &values, M mon = {}) const {
        assert(values.size() == size_t(n)); vector<typename M::S> out(cycles.size(), mon.e());
        for (int c = 0; c < int(cycles.size()); ++c) {
            for (int u : cycles[c]) { out[c] = mon.op(out[c], values[u]); }}
        return out;}
    // T: O(n); M: O(1)
    // R: {true, the fold of the cycle from entry[u]}; N: {false, mon.e()}
    template<class M>
    pair<bool, typename M::S> cycleAggregate(int u, const vector<typename M::S> &values, M mon = {}) const {
        assert(values.size() == size_t(n));
        if (!check(u) || cycle[u] == -1) { return {false, mon.e()}; }
        int start = entry[u], v = start; typename M::S out = mon.e();
        do { out = mon.op(out, values[v]); v = successor[v]; } while (v != start);
        return {true, std::move(out)};}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const FunctionalGraph &g) { return graph_detail::writeLines(os, g.successor); }
    template<class Out> friend void debugView(const FunctionalGraph &g, Out &out) {
        out("successor", g.successor); out("component", g.component); out("cycle", g.cycle); out("entry", g.entry);
        out("depth", g.depth); out("position", g.position); out("tin", g.tin); out("tout", g.tout); out("cycles", g.cycles);}

protected:
    template<class M> friend struct FunctionalGraphFold;
    bool check(int u) const { assert(0 <= u && u < n); return 0 <= u && u < n; }
    // R: res[v] = the sum of w[u] over x in [0, k] and u with jump(u, x) = v, once per u if once = true
    template<class T>
    vector<T> spread(const vector<T> &w, ulng k, bool once) const {
        vector<T> res(n, T(0)), laps(cycles.size(), T(0)); vector<int> path(n);
        for (int u : pre) {
            path[depth[u]] = u;
            if (position[u] == -1) { res[u] += w[u]; }
            if (ulng(depth[u]) > k) {
                int v = path[depth[u] - int(k) - 1]; if (position[v] == -1) { res[v] -= w[u]; }
                continue;}
            if (cycle[u] == -1) { continue; }
            const auto &c = cycles[cycle[u]]; int len = int(c.size()), l = position[entry[u]]; ulng more = k - depth[u];
            if (once) { more = min(more, ulng(len) - 1); }
            laps[cycle[u]] += w[u] * T(more / len); res[c[l]] += w[u];
            int left = len - 1 - l, used = int(more % len);
            if (used < left) { res[c[l + used + 1]] -= w[u]; }
            if (used > left) { res[c[0]] += w[u]; res[c[used - left]] -= w[u]; }}
        for (int i = n - 1; i >= 0; --i) {
            int u = pre[i], v = successor[u]; if (depth[u] && position[v] == -1) { res[v] += res[u]; }}
        for (int c = 0; c < int(cycles.size()); ++c) {
            T sum = laps[c]; for (int u : cycles[c]) { sum += res[u]; res[u] = sum; }}
        return res;}
    // R: f(l, r, in), the v with jump(v, k) = u being the leading v of [l, r) with in(v), none behind them
    template<class T, class F>
    T preimages(int u, ulng k, F f) const {
        if (!check(u)) { return T(); }
        if (position[u] != -1) {
            const auto &c = cycles[cycle[u]]; int len = int(c.size()), w = c[(ulng(position[u]) + len - k % len) % len];
            return f(cohort.begin() + cohort_at[w], cohort.end(), [&](int v) { return mate[v] == w && ulng(depth[v]) <= k; });}
        int v = k < ulng(tout[u] - tin[u]) ? pre[tin[u] + int(k)] : -1;
        int first = v != -1 && ulng(depth[v] - depth[u]) == k ? cohort_at[v] : n;
        return f(cohort.begin() + first, cohort.end(),
                 [&](int x) { return mate[x] == mate[v] && depth[x] == depth[v] && tin[x] < tout[u]; });}
};

// T: O(1); M: O(1)
// R: value = the fold of count vertices, next = the vertex after them, -1 past the end
template<class T>
struct FunctionalFoldResult {
    int next;
    ulng count;
    T value;

    // T: O(1); M: O(1)
    friend ostream &operator<<(ostream &os, const FunctionalFoldResult &r) {
        return os << r.next << ' ' << r.count << ' ' << r.value;}
    template<class Out> friend void debugView(const FunctionalFoldResult &r, Out &out) {
        out("next", r.next); out("count", r.count); out("value", r.value);}
};

// S: O(n); Q: O(log(n) + log(k)); M: O(n)
// D: values[u] labels u, M a monoid
template<class M>
struct FunctionalGraphFold {
    using S = typename M::S;
    [[no_unique_address]] M m;
    FunctionalGraph graph;
    // values[tin[u]] = the label of u; leap[i] = the fold of node[i].len vertices from index i, of one at a root
    vector<S> values, leap;

    FunctionalGraphFold(FunctionalGraph g, vector<S> labels, M mon = {})
        : m(std::move(mon)), graph(std::move(g)) {
        assert(labels.size() == size_t(graph.n)); labels.resize(graph.n, m.e()); // guard
        values.reserve(graph.n); leap.reserve(graph.n);
        for (int i = 0; i < graph.n; ++i) {
            values.push_back(std::move(labels[graph.pre[i]])); const auto &a = graph.node[i];
            leap.push_back(a.len <= 1 ? values[i] : m.op(values[i], m.op(leap[a.up], leap[graph.node[a.up].skip])));}}

    // R: the fold of the first k vertices from u, of fewer past the end
    FunctionalFoldResult<S> fold(int u, ulng k) const {
        if (!graph.check(u)) { return {-1, 0, m.e()}; }
        int c = graph.cycle[u];
        if (c == -1) { k = min(k, ulng(graph.depth[u]) + 1); }
        FunctionalFoldResult<S> res{u, k, m.e()};
        int tail = int(min(k, ulng(graph.depth[u]) + (c == -1))), i = walk(graph.tin[u], res.value, tail);
        if (k -= tail) {
            int len = int(graph.cycles[c].size());
            if (ulng laps = k / len; laps) {
                S power = cycleAggregate(u).second;
                while (true) {
                    if (laps & 1) { res.value = m.op(res.value, power); }
                    laps >>= 1; if (!laps) { break; }
                    power = m.op(power, power);}}
            i = walk(i, res.value, int(k % len));}
        res.next = i == -1 ? -1 : graph.pre[i]; return res;}
    // R: {true, the fold of the cycle from entry[u]}; N: {false, m.e()}
    pair<bool, S> cycleAggregate(int u) const {
        int c = graph.check(u) ? graph.cycle[u] : -1; S res = m.e();
        if (c != -1) { walk(graph.tin[graph.entry[u]], res, int(graph.cycles[c].size())); }
        return {c != -1, std::move(res)};}
    // D: pred monotone, pred(m.e()); R: the largest k <= limit within the walk with pred(fold(u, k).value)
    template<class Pred>
    ulng maxStep(int u, Pred pred, ulng limit = ULLONG_MAX) const {
        assert(pred(m.e())); if (!graph.check(u)) { return 0; }
        S acc = m.e(); ulng k = 0; int c = graph.cycle[u], i = graph.tin[u];
        auto take = [&](const S &x, int j, ulng d) {
            S next = m.op(acc, x); if (!pred(next)) { return false; }
            acc = std::move(next); i = j; k += d; return true;};
        auto climb = [&](ulng bound) {
            ulng end = bound;
            while (k < end && i != -1) {
                const auto &a = graph.node[i];
                if (a.len > 1 && ulng(a.len) <= end - k) {
                    if (take(leap[i], a.skip, a.len)) { continue; }
                    end = k + a.len - 1;}
                if (!take(values[i], a.up, 1)) { return false; }}
            return end == bound;};
        if (!climb(c == -1 ? limit : min(limit, ulng(graph.depth[u]))) || c == -1) { return k; }
        int len = int(graph.cycles[c].size());
        ulng laps = (limit - k) / len, taken = 0;
        vector<S> power{laps ? cycleAggregate(u).second : m.e()};
        while (power.size() < 64 && (2ULL << (power.size() - 1)) <= laps && pred(m.op(acc, power.back()))) {
            power.push_back(m.op(power.back(), power.back()));}
        for (int i = int(power.size()) - 1; i >= 0; --i) {
            if (laps - taken < (1ULL << i)) { continue; }
            S next = m.op(acc, power[i]);
            if (pred(next)) { acc = std::move(next); taken += 1ULL << i; }}
        k += taken * len; climb(k + min(limit - k, ulng(len))); return k;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const FunctionalGraphFold &f) {
        os << f.graph << '\n';
        for (int u = 0; u < f.graph.n; ++u) { os << (u ? " " : "") << f.values[f.graph.tin[u]]; }
        return os;}
    template<class Out> friend void debugView(const FunctionalGraphFold &f, Out &out) {
        vector<S> labels(f.values);
        for (int u = 0; u < f.graph.n; ++u) { labels[u] = f.values[f.graph.tin[u]]; }
        debugView(f.graph, out); out("values", labels);}

protected:
    // D: at least k vertices from index i on; R: the index after them, -1 past the end; E: value takes their labels
    int walk(int i, S &value, int k) const {
        while (k) {
            const auto &a = graph.node[i]; bool far = a.len && a.len <= k;
            value = m.op(value, far ? leap[i] : values[i]); k -= far ? a.len : 1; i = far ? a.skip : a.up;}
        return i;}
};
