#pragma once
#include "../01-Core/01-template.hpp"


// --- POINT TYPE ---

// T: O(1); M: O(1)
// D: T int, lng, lll or floating, sums and products of two coordinates fit T
template<typename T> struct PLite {
    T x, y;
    PLite operator+(PLite p) const { return {x + p.x, y + p.y}; }
    PLite operator-(PLite p) const { return {x - p.x, y - p.y}; }
    PLite operator*(T k) const { return {x * k, y * k}; }
    PLite operator/(T k) const { return {x / k, y / k}; }
    bool operator==(const PLite &) const = default;
    bool operator<(PLite p) const { return x != p.x ? x < p.x : y < p.y; }
    T dot(PLite p) const { return x * p.x + y * p.y; }
    T cross(PLite p) const { return x * p.y - y * p.x; }
    template<typename O> friend void debugView(const PLite &p, O &out) { out("x", p.x); out("y", p.y); }
};


// --- POINTS WITHIN A RADIUS ---

// S: O(n) expected; Q: O(1 + c) expected; M: O(n)
// D: integral T holding r^2 and squared differences, |coordinate| <= 10^9, r >= 1, c = points in the 9 cells near p[i]
template<typename T> struct GridHashLite {
    T r;
    vector<PLite<T>> p;
    vector<int> order, start;
    struct HashLite {
        ulng operator()(ulng x) const {
            static const ulng seed = std::chrono::steady_clock::now().time_since_epoch().count();
            x += seed + 0x9e3779b97f4a7c15; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9; x = (x ^ (x >> 27)) * 0x94d049bb133111eb;
            return x ^ (x >> 31);}
    };
    unordered_map<ulng, int, HashLite> cells;

    GridHashLite(const vector<PLite<T>> &pts, T r) : r(r), p(pts) {
        int n = int(p.size()); vector<int> id(n);
        for (int i = 0; i < n; ++i) { id[i] = cells.emplace(key(p[i], 0, 0), int(cells.size())).first->second; }
        start.assign(cells.size() + 1, 0); order.resize(n);
        for (int i = 0; i < n; ++i) { ++start[id[i] + 1]; }
        for (int c = 0; c < int(cells.size()); ++c) { start[c + 1] += start[c]; }
        vector<int> fill(start.begin(), start.end() - 1);
        for (int i = 0; i < n; ++i) { order[fill[id[i]]++] = i; }}

    ulng key(PLite<T> q, T dx, T dy) const {
        auto f = [&](T x) { return x >= 0 ? x / r : -((r - 1 - x) / r); };
        return ulng(uint32_t(f(q.x) + dx)) << 32 | uint32_t(f(q.y) + dy);}
    // E: f(j) for every j within distance r of p[i], i included, in cell order
    template<typename F> void forEachNear(int i, F f) const {
        assert(0 <= i && i < int(p.size()));
        for (T dx = -1; dx <= 1; ++dx) {
            for (T dy = -1; dy <= 1; ++dy) {
                auto c = cells.find(key(p[i], dx, dy));
                if (c == cells.end()) { continue; }
                for (int t = start[c->second]; t < start[c->second + 1]; ++t) {
                    if ((p[i] - p[order[t]]).dot(p[i] - p[order[t]]) <= r * r) { f(order[t]); }}}}}
    // R: every j != i within distance r of p[i]
    vector<int> neighbours(int i) const {
        vector<int> res;
        forEachNear(i, [&](int j) { if (j != i) { res.push_back(j); } });
        return res;}
    // T: O(n + out) expected; M: O(out)
    // R: every pair i < j within distance r
    vector<pair<int, int>> pairsWithin() const {
        vector<pair<int, int>> res;
        for (int i = 0; i < int(p.size()); ++i) { forEachNear(i, [&](int j) { if (i < j) { res.push_back({i, j}); } }); }
        return res;}
    // T: O(n + P) expected; M: O(n)
    // D: P = the pairs within distance r; R: res[i] = the points within r of p[i], itself included
    vector<int> diskCoverCounts() const {
        vector<int> res(p.size());
        for (int i = 0; i < int(p.size()); ++i) { forEachNear(i, [&](int) { ++res[i]; }); }
        return res;}

    template<typename O> friend void debugView(const GridHashLite &g, O &out) {
        out("r", g.r); out("p", g.p); out("order", g.order); out("start", g.start);}
};

// S: O(n); Q: O(1 + c); M: O(n)
// D: as GridHashLite; R: GridHashLite's results in its order, deterministically
template<typename T> struct SortedGridLite {
    T r;
    vector<PLite<T>> p;
    vector<int> order, start, cell;
    vector<array<int, 9>> near;

    SortedGridLite(const vector<PLite<T>> &pts, T r) : r(r), p(pts) {
        int n = int(p.size()); vector<ulng> k(n), keys; vector<int> tmp(n);
        auto f = [&](T x) { return ulng((x >= 0 ? x / r : -((r - 1 - x) / r)) + (lng(1) << 31)); };
        for (int i = 0; i < n; ++i) { k[i] = f(p[i].x) << 32 | f(p[i].y); }
        order.resize(n); cell.resize(n); iota(order.begin(), order.end(), 0);
        for (int b = 0; b < 64; b += 8) {
            array<int, 257> cnt{};
            for (int i : order) { ++cnt[(k[i] >> b & 255) + 1]; }
            for (int d = 0; d < 256; ++d) { cnt[d + 1] += cnt[d]; }
            for (int i : order) { tmp[cnt[k[i] >> b & 255]++] = i; }
            swap(order, tmp);}
        for (int t = 0; t < n; ++t) {
            if (!t || k[order[t]] != keys.back()) { keys.push_back(k[order[t]]); start.push_back(t); }
            cell[order[t]] = int(keys.size()) - 1;}
        start.push_back(n); near.resize(keys.size());
        for (int d = 0; d < 9; ++d) {
            ulng shift = (ulng(lng(d / 3 - 1)) << 32) + ulng(lng(d % 3 - 1)), j = 0;
            for (int c = 0; c < int(keys.size()); ++c) {
                while (j < keys.size() && keys[j] < keys[c] + shift) { ++j; }
                near[c][d] = j < keys.size() && keys[j] == keys[c] + shift ? int(j) : -1;}}}

    // E: f(j) for every j within distance r of p[i], i included, in cell order
    template<typename F> void forEachNear(int i, F f) const {
        assert(0 <= i && i < int(p.size()));
        for (int c : near[cell[i]]) {
            for (int t = c < 0 ? 0 : start[c]; c >= 0 && t < start[c + 1]; ++t) {
                if ((p[i] - p[order[t]]).dot(p[i] - p[order[t]]) <= r * r) { f(order[t]); }}}}
    // R: every j != i within distance r of p[i]
    vector<int> neighbours(int i) const {
        vector<int> res;
        forEachNear(i, [&](int j) { if (j != i) { res.push_back(j); } });
        return res;}
    // T: O(n + out); M: O(out)
    // R: every pair i < j within distance r
    vector<pair<int, int>> pairsWithin() const {
        vector<pair<int, int>> res;
        for (int i = 0; i < int(p.size()); ++i) { forEachNear(i, [&](int j) { if (i < j) { res.push_back({i, j}); } }); }
        return res;}
    // T: O(n + P); M: O(n)
    // D: P = the pairs within distance r; R: res[i] = the points within r of p[i], itself included
    vector<int> diskCoverCounts() const {
        vector<int> res(p.size());
        for (int i = 0; i < int(p.size()); ++i) { forEachNear(i, [&](int) { ++res[i]; }); }
        return res;}

    template<typename O> friend void debugView(const SortedGridLite &g, O &out) {
        out("r", g.r); out("p", g.p); out("order", g.order); out("start", g.start); out("cell", g.cell);}
};


// --- MOST POINTS IN DISK ---

template<typename T> struct DiskEventLite {
    // d = the neighbour minus the pivot; D = d.dot(d); X = 4 * r2 - D; e = -1 at the arc's entry, 1 at its exit
    PLite<T> d;
    T D, X;
    int e;
};

// D: x, y >= 0; R: the sign of a * sqrt(x) + b * sqrt(y)
template<typename T> int signSumLite(T a, T x, T b, T y) {
    int s = ((a > 0) - (a < 0)) * (x > 0), t = ((b > 0) - (b < 0)) * (y > 0);
    if (!s || !t || s == t) { return s ? s : t; }
    T l = a * a * x, r = b * b * y;
    return r < l ? s : l < r ? t : 0;}

// R: the sign of a * b - c * d, exact
template<typename U> int compareProductsLite(U a, U b, U c, U d) {
    auto mul = [](U x, U y) {
        U x0 = ulng(x), x1 = x >> 64, y0 = ulng(y), y1 = y >> 64;
        U p00 = x0 * y0, p01 = x0 * y1, p10 = x1 * y0, mid = (p00 >> 64) + ulng(p01) + ulng(p10);
        return pair<U, U>{x1 * y1 + (p01 >> 64) + (p10 >> 64) + (mid >> 64), (mid << 64) | ulng(p00)};};
    auto x = mul(a, b), y = mul(c, d);
    return x < y ? -1 : x > y ? 1 : 0;}

// R: whether a precedes b counterclockwise from +x, entries first at equal angles
template<typename T> bool beforeLite(const DiskEventLite<T> &a, const DiskEventLite<T> &b) {
    using U = std::make_unsigned_t<T>;
    auto low = [](const DiskEventLite<T> &v) {
        int y = signSumLite<T>(v.d.y, v.D, v.e * v.d.x, v.X);
        return y < 0 || (y == 0 && signSumLite<T>(v.d.x, v.D, -v.e * v.d.y, v.X) < 0);};
    if (low(a) != low(b)) { return low(b); }
    T c = a.d.cross(b.d), t = a.d.dot(b.d), l = 2 * b.e * c * t, m = b.D * b.X, k = c * c * b.D + t * t * b.X - a.D * b.D * a.X;
    int sp = signSumLite<T>(c, b.D, b.e * t, b.X), sq = a.X ? a.e * signSumLite<T>(b.e * c, b.X, -t, b.D) : 0, s = sp;
    if (sp && sq && sp != sq) {
        int sl = ((l > 0) - (l < 0)) * (m > 0), sk = (k > 0) - (k < 0), z = 0;
        if (sk && sl && sk != sl) { z = compareProductsLite<U>(U(abs(k)), U(abs(k)), U(abs(l)) * U(abs(l)), U(m)); }
        int g = !sk || !sl || sk == sl ? (sk ? sk : sl) : z > 0 ? sk : z < 0 ? sl : 0;
        s = g > 0 ? sp : g < 0 ? sq : 0;}
    else if (!sp) { s = sq; }
    return s ? s > 0 : a.e < b.e;}

// T: O(n^2 + n * K * log(K + 1)); M: O(n)
// D: T = lll, |x|, |y| <= 10^9, 0 <= r2 <= 2^30, K = most points in a closed disk of squared radius r2; R: {K, centre}
template<typename T> pair<int, PLite<long double>> maxPointsInDiskLite(const vector<PLite<T>> &pts, T r2) {
    using F = long double;
    int n = int(pts.size()); pair<int, PLite<F>> res{0, {}};
    assert(0 <= r2 && r2 <= (T(1) << 30));
    T q = 4 * r2; F radius = std::sqrt(F(r2));
    for (int i = 0; i < n; ++i) {
        int cur = 0; vector<DiskEventLite<T>> e;
        for (int j = 0; j < n; ++j) {
            PLite<T> d = pts[j] - pts[i]; T dd = d.dot(d);
            if (dd == 0) { ++cur; }
            else if (dd <= q) { e.push_back({d, dd, q - dd, -1}); e.push_back({d, dd, q - dd, 1}); }}
        for (int t = 0; t < int(e.size()); t += 2) { cur += beforeLite(e[t + 1], e[t]); }
        sort(e.begin(), e.end(), beforeLite<T>);
        PLite<F> o{F(pts[i].x), F(pts[i].y)};
        if (cur > res.first) { res = {cur, o + PLite<F>{radius, 0}}; }
        for (auto &x : e) {
            if (x.e < 0 && ++cur > res.first) {
                PLite<F> d{F(x.d.x), F(x.d.y)}; F t = std::sqrt(F(x.X) / F(x.D));
                res = {cur, o + (d + PLite<F>{-d.y, d.x} * (x.e * t)) / 2.L};}
            if (x.e > 0) { --cur; }}}
    return res;}
