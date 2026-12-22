#pragma once
#include "../01-Core/01-template.hpp"

// D: successor[u] in [-1, n), -1 ends the walk
struct SuccessorsLite {
    int n;
    // cycle = -1 without a cycle, position = -1 off it; skip[u] = the vertex len[u] steps after u, u and 0 at a root
    vector<int> successor, cycle, entry, depth, position, skip, len;
    // order = the vertices, each after its successor, a cycle from its last; cycles[c] = cycle c from its minimum vertex
    vector<int> order;
    vector<vector<int>> cycles;

    explicit SuccessorsLite(const vector<int> &successor) : n(int(successor.size())), successor(successor), cycle(n, -1),
        entry(n), depth(n), position(n, -1), skip(n, -1), len(n) {
        vector<int> degree(n); auto &next = this->successor;
        for (int &v : next) { assert(-1 <= v && v < n); if (0 <= v && v < n) { ++degree[v]; } else { v = -1; }} // guard
        for (int u = 0; u < n; ++u) { if (!degree[u]) { order.push_back(u); }}
        for (int i = 0; i < int(order.size()); ++i) {
            if (int v = next[order[i]]; v != -1 && !--degree[v]) { order.push_back(v); }}
        for (int u = 0; u < n; ++u) {
            if (!degree[u] || cycle[u] != -1) { continue; }
            cycles.emplace_back();
            for (int v = u; cycle[v] == -1; v = next[v]) {
                cycle[v] = int(cycles.size()) - 1; entry[v] = v; position[v] = int(cycles.back().size());
                cycles.back().push_back(v); order.push_back(v);}}
        reverse(order.begin(), order.end());
        for (int u : order) {
            int v = next[u];
            if (v == -1) { entry[u] = u; }
            if (v == -1 || skip[v] == -1) { skip[u] = u; continue; }
            bool far = len[v] == len[skip[v]];
            skip[u] = far ? skip[skip[v]] : v; len[u] = far ? 2 * len[v] + 1 : 1;
            if (position[u] == -1) { cycle[u] = cycle[v]; entry[u] = entry[v]; depth[u] = depth[v] + 1; }}}

protected:
    bool check(int u) const { assert(0 <= u && u < n); return 0 <= u && u < n; }
};

// R: [tin[u], tout[u]) = the preorder range of the vertices above u off the cycles
struct SuccessorIntervalsLite : SuccessorsLite {
    vector<int> tin, tout;

    explicit SuccessorIntervalsLite(const vector<int> &successor) : SuccessorsLite(successor), tin(n), tout(n, 1) {
        for (int i = n - 1; i >= 0; --i) { if (int u = order[i]; depth[u]) { tout[successor[u]] += tout[u]; }}
        int timer = 0; vector<int> last(n);
        for (int u : order) {
            tin[u] = depth[u] ? last[successor[u]] -= tout[u] : std::exchange(timer, timer + tout[u]);
            last[u] = tout[u] += tin[u];}}
};

// S: O(n); Q: O(log(n)); M: O(n)
// D: next[u] in [-1, n), -1 ends the walk
struct FunctionalGraphLite : SuccessorIntervalsLite {
    explicit FunctionalGraphLite(const vector<int> &next = {}) : SuccessorIntervalsLite(next) {}

    // N: -1 past the end
    int jump(int u, ulng k) const {
        if (!check(u)) { return -1; }
        if (k > ulng(depth[u])) {
            if (cycle[u] == -1) { return -1; }
            const auto &c = cycles[cycle[u]]; return c[(ulng(position[entry[u]]) + (k - depth[u]) % c.size()) % c.size()];}
        while (k) { bool far = ulng(len[u]) <= k; k -= far ? len[u] : 1; u = far ? skip[u] : successor[u]; }
        return u;}
    // T: O(1); M: O(1)
    // N: -1 when no walk from u reaches v
    int distance(int u, int v) const {
        check(u); check(v);
        if (position[v] == -1) { return tin[v] <= tin[u] && tin[u] < tout[v] ? depth[u] - depth[v] : -1; }
        if (cycle[u] != cycle[v]) { return -1; }
        int d = position[v] - position[entry[u]];
        return depth[u] + (d < 0 ? d + int(cycles[cycle[v]].size()) : d);}
    // T: O(1); M: O(1)
    bool reachable(int u, int v) const { return distance(u, v) != -1; }
    // R: the least k with jump(u, k) = jump(v, k) a vertex; N: -1
    int firstMeeting(int u, int v) const {
        if (!check(u) || !check(v)) { return -1; }
        int k = max(depth[u], depth[v]);
        if (depth[u] != depth[v] || entry[u] != entry[v]) { return jump(u, k) == jump(v, k) ? k : -1; }
        for (k = 0; u != v;) {
            bool far = skip[u] != skip[v]; k += far ? len[u] : 1;
            u = far ? skip[u] : successor[u]; v = far ? skip[v] : successor[v];}
        return k;}
    // T: O(1); M: O(1)
    // R: the number of vertices the walk from u visits
    int orbitLength(int u) const { check(u); return depth[u] + (cycle[u] == -1 ? 1 : int(cycles[cycle[u]].size())); }

    template<class Out> friend void debugView(const FunctionalGraphLite &g, Out &out) {
        out("successor", g.successor); out("cycle", g.cycle); out("entry", g.entry); out("depth", g.depth);
        out("position", g.position); out("tin", g.tin); out("tout", g.tout); out("cycles", g.cycles);}
};

// S: O(n * log(n)); Q: O(log(n)); M: O(n)
// D: next[u] in [-1, n), -1 ends the walk
struct JumpInverseLite : SuccessorIntervalsLite {
    // mate[u] = the cycle vertex in step with u, entry[u] without a cycle; cohort = the vertices by (mate, depth, tin)
    vector<int> mate, cohort;

    explicit JumpInverseLite(const vector<int> &next = {}) : SuccessorIntervalsLite(next), mate(n), cohort(order) {
        for (int u = 0; u < n; ++u) { mate[u] = back(entry[u], depth[u]); }
        std::ranges::sort(cohort, {}, [&](int u) { return tuple(mate[u], depth[u], tin[u]); });}

    // T: O(log(n) + out); M: O(1)
    // R: every v that k steps take to u, in no given order
    vector<int> jumpInverse(int u, ulng k) const {
        auto [l, r] = preimages(u, k); return vector<int>(cohort.begin() + l, cohort.begin() + r);}
    // R: the number of v that k steps take to u
    int jumpInverseCount(int u, ulng k) const { auto [l, r] = preimages(u, k); return r - l; }

    template<class Out> friend void debugView(const JumpInverseLite &g, Out &out) {
        out("successor", g.successor); out("cycle", g.cycle); out("entry", g.entry); out("depth", g.depth);
        out("position", g.position); out("tin", g.tin); out("tout", g.tout); out("cycles", g.cycles);}

protected:
    // D: u on a cycle or without one; R: the vertex k steps before u, u without a cycle
    int back(int u, ulng k) const {
        if (cycle[u] == -1) { return u; }
        const auto &c = cycles[cycle[u]]; return c[(position[u] + c.size() - k % c.size()) % c.size()];}
    // R: the range of cohort that k steps take to u
    pair<int, int> preimages(int u, ulng k) const {
        if (!check(u)) { return {0, 0}; }
        int w = back(mate[u], k), d = depth[u] + int(min(k, ulng(n - depth[u])));
        auto find = [&](int x, int y) {
            auto key = [&](int v) { return tuple(mate[v], depth[v], tin[v]); };
            return int(std::ranges::lower_bound(cohort, tuple(w, x, y), {}, key) - cohort.begin());};
        return position[u] == -1 ? pair(find(d, tin[u]), find(d, tout[u])) : pair(find(0, 0), find(d + 1, 0));}
};

// T: O(1); M: O(1)
// R: value = the fold of count vertices, next = the vertex after them, -1 past the end
template<class T>
struct FunctionalFoldResultLite {
    int next;
    ulng count;
    T value;

    template<class Out> friend void debugView(const FunctionalFoldResultLite &r, Out &out) {
        out("next", r.next); out("count", r.count); out("value", r.value);}
};

// S: O(n); Q: O(log(n) + log(k)); M: O(n)
// D: next[u] in [-1, n), -1 ends the walk, values[u] labels u, op associative with identity e
template<class T, class F = T (*)(T, T)>
struct FunctionalGraphFoldLite : SuccessorsLite {
    F op;
    T e;
    // leap[u] = the fold of len[u] vertices from u, of one at a root
    vector<T> values, leap;

    FunctionalGraphFoldLite(const vector<int> &next, const vector<T> &values, F op, std::type_identity_t<T> e)
        : SuccessorsLite(next), op(op), e(e), values(values) {
        assert(int(values.size()) == n); this->values.resize(n, e); // guard
        leap = this->values;
        for (int u : order) {
            if (len[u] > 1) { int v = next[u]; leap[u] = op(leap[u], op(leap[v], leap[skip[v]])); }}}

    // R: the fold of the first k vertices from u, of fewer past the end
    FunctionalFoldResultLite<T> fold(int u, ulng k) const {
        if (!check(u)) { return {-1, 0, e}; }
        if (cycle[u] == -1) { k = min(k, ulng(depth[u]) + 1); }
        FunctionalFoldResultLite<T> res{u, k, e};
        int tail = int(min(k, ulng(depth[u]) + (cycle[u] == -1)));
        walk(res.next, res.value, tail); if (!(k -= tail)) { return res; }
        int m = int(cycles[cycle[u]].size()); ulng laps = k / m; T power = laps ? cycleAggregate(u).second : e;
        for (; laps; laps >>= 1) {
            if (laps & 1) { res.value = op(res.value, power); }
            if (laps > 1) { power = op(power, power); }}
        walk(res.next, res.value, int(k % m));
        return res;}
    // R: {true, the fold of the cycle from entry[u]}; N: {false, e}
    pair<bool, T> cycleAggregate(int u) const {
        if (!check(u)) { return {false, e}; }
        int c = cycle[u], v = entry[u]; T res = e;
        if (c != -1) { walk(v, res, int(cycles[c].size())); }
        return {c != -1, res};}

    template<class Out> friend void debugView(const FunctionalGraphFoldLite &f, Out &out) {
        out("successor", f.successor); out("cycle", f.cycle); out("entry", f.entry); out("depth", f.depth);
        out("position", f.position); out("cycles", f.cycles); out("values", f.values);}

protected:
    // D: at least k vertices from u on; E: value takes their labels, u moves past them
    void walk(int &u, T &value, int k) const {
        while (k) {
            bool far = len[u] && len[u] <= k;
            value = op(value, far ? leap[u] : values[u]); k -= far ? len[u] : 1; u = far ? skip[u] : successor[u];}}
};
