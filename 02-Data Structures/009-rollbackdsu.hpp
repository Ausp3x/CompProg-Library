#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n); U: O(log(n)); Q: O(log(n)); M: O(n + q)
// D: q = the number of live records
struct RollbackDSU {
    int n, ncon;
    vector<int> par, siz, his;

    explicit RollbackDSU(int N = 0) : n(N), ncon(N) {
        assert(n >= 0);
        par.resize(n); iota(par.begin(), par.end(), 0);
        siz.assign(n, 1);}

    // R: the number of live records
    int snapshot() const { return int(his.size()); }

    // E: appends one record, for a redundant call too
    bool uniteSets(int u, int v) {
        u = findSet(u); v = findSet(v);
        if (u == v) { his.push_back(~u); return false; }
        if (siz[u] < siz[v]) { swap(u, v); }
        par[v] = u; siz[u] += siz[v]; --ncon;
        his.push_back(v);
        return true;}
    // T: O(1); M: O(1)
    void undo() {
        assert(!his.empty());
        if (his.empty()) { return; } // guard
        int v = his.back(); his.pop_back();
        if (v >= 0) { siz[par[v]] -= siz[v]; par[v] = v; ++ncon; }}
    // T: O(snapshot() - t); M: O(1)
    void rollback(int t) {
        assert(0 <= t && t <= snapshot());
        while (snapshot() > max(t, 0)) { undo(); }} // guard

    int findSet(int u) const {
        assert(0 <= u && u < n);
        while (par[u] != u) { u = par[u]; }
        return u;}
    bool isSameSet(int u, int v) const { return findSet(u) == findSet(v); }
    int size(int u) const { return siz[findSet(u)]; }
    int count() const { return ncon; }
    // T: O(n); M: O(n)
    vector<vector<int>> groups() const {
        vector<int> id(n, -1);
        vector<vector<int>> res;
        res.reserve(ncon);
        for (int u = 0; u < n; ++u) {
            int r = u;
            while (id[r] < 0 && par[r] != r) { r = par[r]; }
            if (id[r] < 0) { id[r] = int(res.size()); res.emplace_back(); res.back().reserve(siz[r]); }
            for (int x = u; id[x] < 0; x = par[x]) { id[x] = id[r]; }
            res[id[u]].push_back(u);}
        return res;}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const RollbackDSU &a) {
        for (int u = 0; u < a.n; ++u) { os << (u ? " " : "") << a.findSet(u); }
        return os;}
    template<typename Out> friend void debugView(const RollbackDSU &a, Out &out) {
        vector<int> res(a.n);
        for (int u = 0; u < a.n; ++u) { res[u] = a.findSet(u); }
        out(res);}
};

// S: O(n); U: O(log(n)); Q: O(log(n)); M: O(n + q)
// D: q = the number of live records, op commutative and associative
template<typename M>
struct RollbackDSUAggregate : RollbackDSU {
    using S = typename M::S;
    [[no_unique_address]] M m;
    vector<S> val;
    vector<int> edg;
    vector<pair<S, int>> old;

    explicit RollbackDSUAggregate(const vector<S> &a, M mon = {}) : RollbackDSU(int(a.size())), m(std::move(mon)), val(a), edg(n, 0) {
        assert(a.size() <= size_t(INT_MAX));}

    bool uniteSets(int u, int v) {
        bool res = RollbackDSU::uniteSets(u, v);
        int x = his.back(), r = res ? par[x] : ~x;
        old.emplace_back(val[r], edg[r]);
        if (res) { val[r] = m.op(val[r], val[x]); edg[r] += edg[x] + 1; }
        else { ++edg[r]; }
        return res;}
    // E: folds x into u's component as one record
    void addValue(int u, const S &x) {
        int r = findSet(u);
        old.emplace_back(val[r], edg[r]); his.push_back(~r);
        val[r] = m.op(val[r], x);}
    // T: O(1); M: O(1)
    void undo() {
        assert(!his.empty());
        if (his.empty()) { return; } // guard
        int x = his.back(), r = x >= 0 ? par[x] : ~x;
        val[r] = std::move(old.back().first); edg[r] = old.back().second;
        old.pop_back();
        RollbackDSU::undo();}
    // T: O(snapshot() - t); M: O(1)
    void rollback(int t) {
        assert(0 <= t && t <= snapshot());
        while (snapshot() > max(t, 0)) { undo(); }} // guard

    typename vector<S>::const_reference componentValue(int u) const { return val[findSet(u)]; }
    // R: the number of live uniteSets records inside u's component
    int edgeCount(int u) const { return edg[findSet(u)]; }

    template<typename Out> friend void debugView(const RollbackDSUAggregate &a, Out &out) {
        vector<int> res(a.n), edg(a.n);
        vector<S> val;
        for (int u = 0; u < a.n; ++u) { res[u] = a.findSet(u); edg[u] = a.edg[res[u]]; val.push_back(a.val[res[u]]); }
        out("leaders", res); out("values", val); out("edges", edg);}
};
