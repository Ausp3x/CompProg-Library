#pragma once

#include "../01-Core/01-template.hpp"

// S: O(1); U: O(log(C)); Q: O(log(C)); M: O(n + s * log(C)), O(n * log(C) + s * log(C)^2) for UNDO
// D: x in [lo, hi), C = hi - lo, s = the segments, each m * x + b exact in T; N: NONE when no line covers x
template<typename T, bool MAX = false, bool UNDO = false>
struct LiChaoTreeLite {
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    T lo, hi;
    // fs = the lines {m, b} in id order
    vector<pair<T, T>> fs;
    // t = {line id, left child, right child} per node, a child as its offset in t, -1 for none
    vector<int> t;
    // his = (offset, old value) of each node write under UNDO
    vector<pair<int, int>> his;
    // saves = {his size, t size, fs size} before each update under UNDO
    vector<array<int, 3>> saves;

    LiChaoTreeLite(T lo, T hi) : lo(lo), hi(hi), t{-1, -1, -1} { assert(lo < hi); }

    void addLine(T m, T b) { save(); fs.emplace_back(m, b); descend(0, lo, hi, int(fs.size()) - 1); }
    // U: O(log(C)^2)
    // E: the line covers [l, r) intersected with [lo, hi)
    void addSegment(T l, T r, T m, T b) {
        save(); fs.emplace_back(m, b);
        l = max(l, lo); r = min(r, hi);
        if (l < r) { segment(0, lo, hi, l, r, int(fs.size()) - 1); }}
    // U: O(k + d)
    // D: o over the same [lo, hi), k = the nodes of o, d = the levels its lines move down; E: adds the lines of o
    void merge(const LiChaoTreeLite &o) {
        assert(this != &o && lo == o.lo && hi == o.hi);
        save(); absorb(0, o, 0, lo, hi);}
    // U: O(k)
    // D: UNDO, k = the node writes of the reverted call; E: reverts the latest addLine, addSegment or merge
    void undo() {
        assert(!saves.empty());
        if (saves.empty()) { return; } // guard
        auto [h, n, k] = saves.back();
        saves.pop_back();
        for (; int(his.size()) > h; his.pop_back()) { t[his.back().first] = his.back().second; }
        t.resize(n);
        fs.resize(k);}

    T query(T x) const {
        assert(lo <= x && x < hi);
        T res = NONE, l = lo, r = hi;
        for (int v = 0; v >= 0;) {
            T y = t[v] < 0 ? NONE : eval(t[v], x), md = std::midpoint(l, r);
            res = MAX ? max(res, y) : min(res, y);
            (x < md ? r : l) = md;
            v = t[v + (x < md ? 1 : 2)];}
        return res;}

    template<class Out> friend void debugView(const LiChaoTreeLite &a, Out &out) {
        vector<string> fs;
        for (auto [m, b] : a.fs) { fs.push_back(std::to_string(m) + ' ' + std::to_string(b)); }
        out("functions", fs);
        auto view = [&](auto &&f, int v, int d, T l, T r) -> void {
            if (v < 0) { return; }
            out.node(d, "[" + std::to_string(l) + ", " + std::to_string(r) + ")", a.t[v]);
            f(f, a.t[v + 1], d + 1, l, std::midpoint(l, r));
            f(f, a.t[v + 2], d + 1, std::midpoint(l, r), r);};
        view(view, 0, 0, a.lo, a.hi);}

protected:
    T eval(int f, T x) const { return fs[f].first * x + fs[f].second; }
    bool better(int f, int g, T x) const { return MAX ? eval(g, x) < eval(f, x) : eval(f, x) < eval(g, x); }
    int leaf(int f) { t.insert(t.end(), {f, -1, -1}); return int(t.size()) - 3; }
    void set(int p, int x) {
        if constexpr (UNDO) { his.emplace_back(p, t[p]); }
        t[p] = x;}
    void save() { if constexpr (UNDO) { saves.push_back({int(his.size()), int(t.size()), int(fs.size())}); }}
    void descend(int v, T l, T r, int f) {
        while (true) {
            int g = t[v];
            if (g < 0) { set(v, f); return; }
            T md = std::midpoint(l, r);
            bool lef = better(f, g, l), mid = better(f, g, md);
            if (mid) { set(v, f); f = g; }
            if (md == l) { return; }
            int c = lef != mid ? 1 : 2;
            (lef != mid ? r : l) = md;
            if (t[v + c] < 0) { set(v + c, leaf(f)); return; }
            v = t[v + c];}}
    void segment(int v, T l, T r, T a, T b, int f) {
        if (a <= l && r <= b) { descend(v, l, r, f); return; }
        T md = std::midpoint(l, r);
        for (int c : {1, 2}) {
            if (c == 1 ? a >= md : b <= md) { continue; }
            if (t[v + c] < 0) { set(v + c, leaf(-1)); }
            segment(t[v + c], c == 1 ? l : md, c == 1 ? md : r, a, b, f);}}
    void absorb(int v, const LiChaoTreeLite &o, int u, T l, T r) {
        if (o.t[u] >= 0) {
            fs.push_back(o.fs[o.t[u]]);
            descend(v, l, r, int(fs.size()) - 1);}
        T md = std::midpoint(l, r);
        for (int c : {1, 2}) {
            if (o.t[u + c] < 0) { continue; }
            if (t[v + c] < 0) { set(v + c, leaf(-1)); }
            absorb(t[v + c], o, o.t[u + c], c == 1 ? l : md, c == 1 ? md : r);}}
};

// S: O(1); U: O(log(C)); Q: O(log(C)); M: O(n * log(C) + s * log(C)^2)
// D: x in [lo, hi), C = hi - lo, s = the segments, each m * x + b exact in T; N: NONE when no line covers x
template<typename T, bool MAX = false>
struct PerLiChaoTreeLite {
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    T lo, hi;
    // fs = the lines {m, b} in id order
    vector<pair<T, T>> fs;
    // t = {line id, left child, right child} per node, a child as its offset in t, -1 for none
    vector<int> t;
    // roots = the root offset of each version, -1 for none
    vector<int> roots;

    PerLiChaoTreeLite(T lo, T hi) : lo(lo), hi(hi), roots{-1} { assert(lo < hi); }

    void reserve(int nodes) { t.reserve(3 * size_t(nodes)); }
    // E: adds a version and returns its id
    int addLine(int ver, T m, T b) {
        assert(0 <= ver && ver < int(roots.size()));
        fs.emplace_back(m, b);
        roots.push_back(descend(roots[ver], lo, hi, int(fs.size()) - 1));
        return int(roots.size()) - 1;}
    // U: O(log(C)^2)
    // E: adds a version where the line covers [l, r) intersected with [lo, hi) and returns its id
    int addSegment(int ver, T l, T r, T m, T b) {
        assert(0 <= ver && ver < int(roots.size()));
        fs.emplace_back(m, b);
        l = max(l, lo); r = min(r, hi);
        roots.push_back(l < r ? segment(roots[ver], lo, hi, l, r, int(fs.size()) - 1) : roots[ver]);
        return int(roots.size()) - 1;}

    T query(int ver, T x) const {
        assert(0 <= ver && ver < int(roots.size()) && lo <= x && x < hi);
        T res = NONE, l = lo, r = hi;
        for (int v = roots[ver]; v >= 0;) {
            T y = t[v] < 0 ? NONE : eval(t[v], x), md = std::midpoint(l, r);
            res = MAX ? max(res, y) : min(res, y);
            (x < md ? r : l) = md;
            v = t[v + (x < md ? 1 : 2)];}
        return res;}

    template<class Out> friend void debugView(const PerLiChaoTreeLite &a, Out &out) {
        vector<string> fs;
        for (auto [m, b] : a.fs) { fs.push_back(std::to_string(m) + ' ' + std::to_string(b)); }
        out("functions", fs);
        auto view = [&](auto &&f, int v, int d, T l, T r) -> void {
            if (v < 0) { return; }
            out.node(d, "[" + std::to_string(l) + ", " + std::to_string(r) + ")", a.t[v]);
            f(f, a.t[v + 1], d + 1, l, std::midpoint(l, r));
            f(f, a.t[v + 2], d + 1, std::midpoint(l, r), r);};
        for (int i = 0; i < int(a.roots.size()); ++i) {
            out.node(0, "version", i);
            view(view, a.roots[i], 1, a.lo, a.hi);}}

protected:
    T eval(int f, T x) const { return fs[f].first * x + fs[f].second; }
    bool better(int f, int g, T x) const { return MAX ? eval(g, x) < eval(f, x) : eval(f, x) < eval(g, x); }
    int copy(int v) {
        if (v < 0) { t.insert(t.end(), {-1, -1, -1}); }
        else { t.insert(t.end(), {t[v], t[v + 1], t[v + 2]}); }
        return int(t.size()) - 3;}
    int descend(int v, T l, T r, int f) {
        int res = copy(v);
        for (int u = res;;) {
            int g = t[u];
            if (g < 0) { t[u] = f; return res; }
            T md = std::midpoint(l, r);
            bool lef = better(f, g, l), mid = better(f, g, md);
            if (mid) { t[u] = f; f = g; }
            if (md == l) { return res; }
            int c = lef != mid ? 1 : 2;
            (lef != mid ? r : l) = md;
            u = t[u + c] = copy(t[u + c]);}}
    int segment(int v, T l, T r, T a, T b, int f) {
        if (a <= l && r <= b) { return descend(v, l, r, f); }
        int res = copy(v);
        T md = std::midpoint(l, r);
        if (a < md) { t[res + 1] = segment(t[res + 1], l, md, a, b, f); }
        if (md < b) { t[res + 2] = segment(t[res + 2], md, r, a, b, f); }
        return res;}
};

// S: O(m * log(m)); U: O(log(m)); Q: O(log(m)); M: O(m + k * log(m) + s * log(m)^2), O(k + m) for UNDO = false
// D: x one of the m points, k = the lines, s = the segments; R: query gives {value, line id}; N: {NONE, -1}
template<typename T, bool MAX = false, bool UNDO = false>
struct LiChaoTreeCompressedLite {
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // n = the distinct points; sz = the leaves, bit_ceil(max(n, 1))
    int n, sz;
    // xs = the sorted distinct points, padded to sz with the largest
    vector<T> xs;
    // fs = the lines {m, b} in id order
    vector<pair<T, T>> fs;
    // t[v] = the line id kept at heap node v, -1 for none
    vector<int> t;
    // his = (node, old value) of each write under UNDO; saves = {his size, fs size} before each update under UNDO
    vector<pair<int, int>> his, saves;

    explicit LiChaoTreeCompressedLite(vector<T> pts) : xs(std::move(pts)) {
        sort(xs.begin(), xs.end());
        xs.erase(unique(xs.begin(), xs.end()), xs.end());
        n = int(xs.size());
        sz = int(std::bit_ceil(unsigned(max(n, 1))));
        xs.resize(sz, n > 0 ? xs.back() : T());
        t.assign(2 * sz, -1);}

    void addLine(T m, T b) {
        push(m, b);
        if (n > 0) { descend(1, 0, sz, int(fs.size()) - 1); }}
    // U: O(log(m)^2)
    // E: the line covers the points in [l, r)
    void addSegment(T l, T r, T m, T b) {
        push(m, b);
        segment(1, 0, sz, index(l), index(r), int(fs.size()) - 1);}
    // U: O(k)
    // D: UNDO, k = the node writes of the reverted call; E: reverts the latest addLine or addSegment
    void undo() {
        assert(!saves.empty());
        if (saves.empty()) { return; } // guard
        auto [h, k] = saves.back();
        saves.pop_back();
        for (; int(his.size()) > h; his.pop_back()) { t[his.back().first] = his.back().second; }
        fs.resize(k);}

    pair<T, int> query(T x) const {
        int p = index(x);
        assert(p < n && xs[p] == x);
        pair<T, int> res{NONE, -1};
        for (int v = p + sz; v > 0; v /= 2) {
            if (t[v] < 0) { continue; }
            T y = eval(t[v], p);
            if (MAX ? res.first < y : y < res.first) { res = {y, t[v]}; }}
        return res;}

    template<class Out> friend void debugView(const LiChaoTreeCompressedLite &a, Out &out) {
        vector<string> fs;
        for (auto [m, b] : a.fs) { fs.push_back(std::to_string(m) + ' ' + std::to_string(b)); }
        out("points", vector<T>(a.xs.begin(), a.xs.begin() + a.n));
        out("functions", fs);
        auto view = [&](auto &&f, int v, int d, int l, int r) -> void {
            if (l >= a.n) { return; }
            out.node(d, "[" + std::to_string(l) + ", " + std::to_string(min(r, a.n)) + ")", a.t[v]);
            if (r - l == 1) { return; }
            f(f, 2 * v, d + 1, l, (l + r) / 2);
            f(f, 2 * v + 1, d + 1, (l + r) / 2, r);};
        view(view, 1, 0, 0, a.sz);}

protected:
    T eval(int f, int i) const { return fs[f].first * xs[i] + fs[f].second; }
    bool better(int f, int g, int i) const { return MAX ? eval(g, i) < eval(f, i) : eval(f, i) < eval(g, i); }
    void push(T m, T b) {
        if constexpr (UNDO) { saves.emplace_back(int(his.size()), int(fs.size())); }
        fs.emplace_back(m, b);}
    void set(int p, int x) {
        if constexpr (UNDO) { his.emplace_back(p, t[p]); }
        t[p] = x;}
    void descend(int v, int l, int r, int f) {
        while (true) {
            int g = t[v];
            if (g < 0) { set(v, f); return; }
            int md = (l + r) / 2;
            bool lef = better(f, g, l), mid = better(f, g, md);
            if (mid) { set(v, f); f = g; }
            if (md == l) { return; }
            v = 2 * v + (lef != mid ? 0 : 1);
            (lef != mid ? r : l) = md;}}
    void segment(int v, int l, int r, int a, int b, int f) {
        if (b <= l || r <= a) { return; }
        if (a <= l && r <= b) { descend(v, l, r, f); return; }
        segment(2 * v, l, (l + r) / 2, a, b, f);
        segment(2 * v + 1, (l + r) / 2, r, a, b, f);}
    int index(T x) const { return int(lower_bound(xs.begin(), xs.begin() + n, x) - xs.begin()); }
};
