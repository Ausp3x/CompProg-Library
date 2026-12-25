#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n); U: O(alpha(n)) amortized; Q: O(alpha(n)) amortized; M: O(n)
// D: N <= INT_MAX, alpha = the inverse Ackermann function
struct DSU {
    int n, ncon;
    vector<int> par, siz;

    explicit DSU(int N = 0) : n(N), ncon(N) {
        assert(n >= 0);
        par.resize(n); iota(par.begin(), par.end(), 0);
        siz.assign(n, 1);}

    bool uniteSets(int u, int v) {
        u = findSet(u); v = findSet(v);
        if (u == v) { return false; }
        if (siz[u] < siz[v]) { swap(u, v); }
        par[v] = u; siz[u] += siz[v]; --ncon;
        return true;}
    int makeSet() {
        assert(n < INT_MAX);
        par.push_back(n); siz.push_back(1); ++ncon;
        return n++;}

    int findSet(int u) {
        assert(0 <= u && u < n);
        int r = root(u);
        while (u != r) { int p = par[u]; par[u] = r; u = p; }
        return r;}
    bool isSameSet(int u, int v) { return findSet(u) == findSet(v); }
    int size(int u) { return siz[findSet(u)]; }
    int count() const { return ncon; }
    // T: O(n); M: O(n)
    vector<int> leaders() {
        vector<int> res(n);
        for (int u = 0; u < n; ++u) { res[u] = findSet(u); }
        return res;}
    // T: O(n); M: O(n)
    vector<vector<int>> groups() {
        vector<int> id(n, -1);
        vector<vector<int>> res;
        res.reserve(ncon);
        for (int u = 0; u < n; ++u) {
            int r = findSet(u);
            if (id[r] == -1) {
                id[r] = int(res.size()); res.emplace_back(); res.back().reserve(siz[r]);}
            res[id[r]].push_back(u);}
        return res;}

    // T: O(n * log(n)); M: O(1)
    friend ostream &operator<<(ostream &os, const DSU &a) {
        for (int u = 0; u < a.n; ++u) { os << (u ? " " : "") << a.root(u); }
        return os;}
    template<typename Out> friend void debugView(const DSU &a, Out &out) {
        vector<int> res(a.n);
        for (int u = 0; u < a.n; ++u) { res[u] = a.root(u); }
        out(res);}

protected:
    int root(int u) const {
        while (u != par[u]) { u = par[u]; }
        return u;}
};
