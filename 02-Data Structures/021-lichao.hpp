#pragma once

#include "../01-Core/01-template.hpp"

namespace lichao_detail {
    // T: O(1); M: O(1)
    template<typename T = lng>
    struct Line {
        T m, b;

        T eval(lng x) const { return m * T(x) + b; }

        friend ostream &operator<<(ostream &os, const Line &f) { return os << f.m << ' ' << f.b; }
        friend istream &operator>>(istream &is, Line &f) { return is >> f.m >> f.b; }
        template<typename Out> friend void debugView(const Line &f, Out &out) { out("m", f.m); out("b", f.b); }
    };

    template<bool MAX, typename T>
    inline constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();

    template<bool MAX, typename T>
    bool better(const T &a, const T &b) { return MAX ? b < a : a < b; }

    // R: y + a * x^2, the products in lll for integral T
    template<typename T>
    T plusSquare(T y, T a, T x) {
        using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
        return T(W(y) + W(a) * x * x);}

    // R: the best value at x on the path down from node v over [l, r); N: NONE<MAX, T> when no function covers x
    template<bool MAX, typename F, typename T>
    T query(const vector<int> &t, const vector<F> &fs, int v, lng l, lng r, lng x) {
        T res = NONE<MAX, T>;
        while (v >= 0) {
            if (t[v] >= 0) {
                T y = fs[t[v]].eval(x);
                if (better<MAX>(y, res)) { res = y; }}
            lng md = std::midpoint(l, r);
            int c = x < md ? 1 : 2;
            (x < md ? r : l) = md;
            v = t[v + c];}
        return res;}

    // R: os after fs, separated by single spaces
    template<typename F>
    ostream &print(ostream &os, const vector<F> &fs) {
        for (int i = 0; i < int(fs.size()); ++i) { os << (i ? " " : "") << fs[i]; }
        return os;}

    // E: records node v over [l, r) and its subtree below depth d, each node as its function id
    template<typename Out>
    void view(const vector<int> &t, Out &out, int v, int d, lng l, lng r) {
        if (v < 0) { return; }
        out.node(d, "[" + std::to_string(l) + ", " + std::to_string(r) + ")", t[v]);
        lng md = std::midpoint(l, r);
        view(t, out, t[v + 1], d + 1, l, md);
        view(t, out, t[v + 2], d + 1, md, r);}
} // namespace lichao_detail

// S: O(1); U: O(log(C)); Q: O(log(C)); M: O(n + s * log(C)), O(n * log(C) + s * log(C)^2) for UNDO
// D: x in [lo, hi), C = hi - lo, s = the segments, two functions cross at most once; N: NONE when none covers x
template<bool MAX = false, bool UNDO = false, typename F = lichao_detail::Line<>>
struct LiChaoTree {
    using T = decltype(std::declval<const F &>().eval(lng()));
    using Line = lichao_detail::Line<T>;
    static constexpr T NONE = lichao_detail::NONE<MAX, T>;
    lng lo, hi;
    vector<F> fs;
    // t = {function id, left child, right child} per node, a child as its offset in t, -1 for none
    vector<int> t;
    // his = (offset, old value) of each node write under UNDO
    vector<pair<int, int>> his;
    // saves = {his size, t size, fs size} before each update under UNDO
    vector<array<int, 3>> saves;

    LiChaoTree(lng lo, lng hi) : lo(lo), hi(hi), t{-1, -1, -1} { assert(lo < hi); }

    void addLine(const F &f) {
        save();
        fs.push_back(f);
        descend(0, lo, hi, int(fs.size()) - 1);}

    // D: F = Line, one a for every parabola; E: adds a * (x - p)^2 + c as the line (-2 * a * p, a * p^2 + c)
    void addParabola(T a, T p, T c) requires std::is_same_v<F, Line> { addLine(Line{-2 * (a * p), lichao_detail::plusSquare(c, a, p)}); }

    // U: O(log(C)^2)
    // E: f covers [l, r) intersected with [lo, hi)
    void addSegment(lng l, lng r, const F &f) {
        save();
        fs.push_back(f);
        l = max(l, lo); r = min(r, hi);
        if (l < r) { segment(0, lo, hi, l, r, int(fs.size()) - 1); }}

    // U: O(k + d)
    // D: o over the same [lo, hi), k = the nodes of o, d = the levels its functions move down; E: adds the functions of o
    void merge(const LiChaoTree &o) {
        assert(this != &o && lo == o.lo && hi == o.hi);
        save();
        absorb(0, o, 0, lo, hi);}

    // U: O(k)
    // D: k = the node writes of the reverted call; E: reverts the latest addLine, addSegment or merge
    void undo() {
        static_assert(UNDO, "LiChaoTree::undo needs UNDO = true");
        assert(!saves.empty());
        if (saves.empty()) { return; } // guard
        auto [h, n, k] = saves.back();
        saves.pop_back();
        for (; int(his.size()) > h; his.pop_back()) { t[his.back().first] = his.back().second; }
        t.resize(n);
        fs.erase(fs.begin() + k, fs.end());}

    T query(lng x) const {
        assert(lo <= x && x < hi);
        return lichao_detail::query<MAX, F, T>(t, fs, 0, lo, hi, x);}

    // R: the best a * (x - p)^2 + c at x, a as in addParabola; N: NONE when none covers x
    T queryParabola(T a, lng x) const requires std::is_same_v<F, Line> {
        T y = query(x);
        return y == NONE ? NONE : lichao_detail::plusSquare(y, a, T(x));}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const LiChaoTree &a) { return lichao_detail::print(os, a.fs); }
    template<typename Out> friend void debugView(const LiChaoTree &a, Out &out) {
        out("functions", a.fs);
        lichao_detail::view(a.t, out, 0, 0, a.lo, a.hi);}

protected:
    int newNode(int f) {
        t.insert(t.end(), {f, -1, -1});
        return int(t.size()) - 3;}

    void set(int p, int x) {
        if constexpr (UNDO) { his.emplace_back(p, t[p]); }
        t[p] = x;}

    void save() {
        if constexpr (UNDO) { saves.push_back({int(his.size()), int(t.size()), int(fs.size())}); }}

    bool better(int f, int g, lng x) const { return lichao_detail::better<MAX>(fs[f].eval(x), fs[g].eval(x)); }

    void descend(int v, lng l, lng r, int f) {
        while (true) {
            int g = t[v];
            if (g < 0) { set(v, f); return; }
            lng md = std::midpoint(l, r);
            bool lef = better(f, g, l), mid = better(f, g, md);
            if (mid) { set(v, f); f = g; }
            if (md == l) { return; }
            int c = lef != mid ? 1 : 2;
            (lef != mid ? r : l) = md;
            if (t[v + c] < 0) { set(v + c, newNode(f)); return; }
            v = t[v + c];}}

    void segment(int v, lng l, lng r, lng a, lng b, int f) {
        if (a <= l && r <= b) { descend(v, l, r, f); return; }
        lng md = std::midpoint(l, r);
        for (int c : {1, 2}) {
            if (c == 1 ? a >= md : b <= md) { continue; }
            if (t[v + c] < 0) { set(v + c, newNode(-1)); }
            segment(t[v + c], c == 1 ? l : md, c == 1 ? md : r, a, b, f);}}

    void absorb(int v, const LiChaoTree &o, int u, lng l, lng r) {
        if (o.t[u] >= 0) {
            fs.push_back(o.fs[o.t[u]]);
            descend(v, l, r, int(fs.size()) - 1);}
        lng md = std::midpoint(l, r);
        for (int c : {1, 2}) {
            if (o.t[u + c] < 0) { continue; }
            if (t[v + c] < 0) { set(v + c, newNode(-1)); }
            absorb(t[v + c], o, o.t[u + c], c == 1 ? l : md, c == 1 ? md : r);}}
};

// S: O(1); U: O(log(C)); Q: O(log(C)); M: O(n * log(C) + s * log(C)^2)
// D: as LiChaoTree; E: each update adds a version and returns its id, version 0 empty
template<bool MAX = false, typename F = lichao_detail::Line<>>
struct PerLiChaoTree {
    using T = decltype(std::declval<const F &>().eval(lng()));
    using Line = lichao_detail::Line<T>;
    static constexpr T NONE = lichao_detail::NONE<MAX, T>;
    lng lo, hi;
    vector<F> fs;
    // t = as LiChaoTree's; roots = the root offset of each version, -1 for none
    vector<int> t, roots;

    PerLiChaoTree(lng lo, lng hi) : lo(lo), hi(hi), roots{-1} { assert(lo < hi); }

    void reserve(int nodes) { t.reserve(3 * size_t(nodes)); }

    int addLine(int ver, const F &f) {
        assert(0 <= ver && ver < int(roots.size()));
        fs.push_back(f);
        roots.push_back(descend(roots[ver], lo, hi, int(fs.size()) - 1));
        return int(roots.size()) - 1;}

    // D: as LiChaoTree::addParabola
    int addParabola(int ver, T a, T p, T c) requires std::is_same_v<F, Line> {
        return addLine(ver, Line{-2 * (a * p), lichao_detail::plusSquare(c, a, p)});}

    // U: O(log(C)^2)
    // E: f covers [l, r) intersected with [lo, hi)
    int addSegment(int ver, lng l, lng r, const F &f) {
        assert(0 <= ver && ver < int(roots.size()));
        fs.push_back(f);
        l = max(l, lo); r = min(r, hi);
        roots.push_back(l < r ? segment(roots[ver], lo, hi, l, r, int(fs.size()) - 1) : roots[ver]);
        return int(roots.size()) - 1;}

    T query(int ver, lng x) const {
        assert(0 <= ver && ver < int(roots.size()) && lo <= x && x < hi);
        return lichao_detail::query<MAX, F, T>(t, fs, roots[ver], lo, hi, x);}

    // R: the best a * (x - p)^2 + c at x in version ver, a as in addParabola; N: NONE when none covers x
    T queryParabola(int ver, T a, lng x) const requires std::is_same_v<F, Line> {
        T y = query(ver, x);
        return y == NONE ? NONE : lichao_detail::plusSquare(y, a, T(x));}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const PerLiChaoTree &a) { return lichao_detail::print(os, a.fs); }
    template<typename Out> friend void debugView(const PerLiChaoTree &a, Out &out) {
        out("functions", a.fs);
        for (int i = 0; i < int(a.roots.size()); ++i) {
            out.node(0, "version", i);
            lichao_detail::view(a.t, out, a.roots[i], 1, a.lo, a.hi);}}

protected:
    int copy(int v) {
        if (v < 0) { t.insert(t.end(), {-1, -1, -1}); }
        else { t.insert(t.end(), {t[v], t[v + 1], t[v + 2]}); }
        return int(t.size()) - 3;}

    bool better(int f, int g, lng x) const { return lichao_detail::better<MAX>(fs[f].eval(x), fs[g].eval(x)); }

    int descend(int v, lng l, lng r, int f) {
        int res = copy(v);
        for (int u = res;;) {
            int g = t[u];
            if (g < 0) { t[u] = f; return res; }
            lng md = std::midpoint(l, r);
            bool lef = better(f, g, l), mid = better(f, g, md);
            if (mid) { t[u] = f; f = g; }
            if (md == l) { return res; }
            int c = lef != mid ? 1 : 2;
            (lef != mid ? r : l) = md;
            int w = copy(t[u + c]);
            t[u + c] = w;
            u = w;}}

    int segment(int v, lng l, lng r, lng a, lng b, int f) {
        if (a <= l && r <= b) { return descend(v, l, r, f); }
        int res = copy(v);
        lng md = std::midpoint(l, r);
        if (a < md) { t[res + 1] = segment(t[res + 1], l, md, a, b, f); }
        if (md < b) { t[res + 2] = segment(t[res + 2], md, r, a, b, f); }
        return res;}
};

// S: O(m * log(m)); U: O(log(m)); Q: O(log(m)); M: O(m + k * log(m) + s * log(m)^2), O(k + m) for UNDO = false
// D: x one of the m points, k = the functions, s = the segments; R: query gives {value, least line id}; N: {NONE, -1}
template<bool MAX = false, bool UNDO = false, typename F = lichao_detail::Line<>>
struct LiChaoTreeCompressed {
    using T = decltype(std::declval<const F &>().eval(lng()));
    using Line = lichao_detail::Line<T>;
    static constexpr T NONE = lichao_detail::NONE<MAX, T>;
    // n = the distinct points; sz = the leaves, bit_ceil(max(n, 1))
    int n, sz;
    // xs = the sorted distinct points, padded to sz with the largest
    vector<lng> xs;
    vector<F> fs;
    // t[v] = the function id kept at heap node v, -1 for none
    vector<int> t;
    // his = (node, old value) of each write under UNDO; saves = {his size, fs size} before each update under UNDO
    vector<pair<int, int>> his, saves;

    explicit LiChaoTreeCompressed(vector<lng> pts) : xs(std::move(pts)) {
        sort(xs.begin(), xs.end());
        xs.erase(unique(xs.begin(), xs.end()), xs.end());
        n = int(xs.size());
        sz = int(std::bit_ceil(unsigned(max(n, 1))));
        xs.resize(sz, n > 0 ? xs.back() : 0);
        t.assign(2 * sz, -1);}

    void addLine(const F &f) {
        if constexpr (UNDO) { saves.emplace_back(int(his.size()), int(fs.size())); }
        fs.push_back(f);
        if (n > 0) { descend(1, 0, sz, int(fs.size()) - 1); }}

    // D: F = Line, one a for every parabola; E: adds a * (x - p)^2 + c as the line (-2 * a * p, a * p^2 + c)
    void addParabola(T a, T p, T c) requires std::is_same_v<F, Line> { addLine(Line{-2 * (a * p), lichao_detail::plusSquare(c, a, p)}); }

    // U: O(log(m)^2)
    // E: f covers the points in [l, r)
    void addSegment(lng l, lng r, const F &f) {
        if constexpr (UNDO) { saves.emplace_back(int(his.size()), int(fs.size())); }
        fs.push_back(f);
        segment(1, 0, sz, index(l), index(r), int(fs.size()) - 1);}

    // U: O(k)
    // D: k = the node writes of the reverted call; E: reverts the latest addLine or addSegment
    void undo() {
        static_assert(UNDO, "LiChaoTreeCompressed::undo needs UNDO = true");
        assert(!saves.empty());
        if (saves.empty()) { return; } // guard
        auto [h, k] = saves.back();
        saves.pop_back();
        for (; int(his.size()) > h; his.pop_back()) { t[his.back().first] = his.back().second; }
        fs.erase(fs.begin() + k, fs.end());}

    pair<T, int> query(lng x) const {
        int p = index(x);
        assert(p < n && xs[p] == x);
        pair<T, int> res{NONE, -1};
        for (int v = p + sz; v > 0; v /= 2) {
            if (t[v] < 0) { continue; }
            T y = fs[t[v]].eval(x);
            if (lichao_detail::better<MAX>(y, res.first) || (y == res.first && t[v] < res.second)) { res = {y, t[v]}; }}
        return res;}

    // R: {the best a * (x - p)^2 + c at x, its id}, a as in addParabola
    pair<T, int> queryParabola(T a, lng x) const requires std::is_same_v<F, Line> {
        auto [y, id] = query(x);
        return {id < 0 ? y : lichao_detail::plusSquare(y, a, T(x)), id};}

    // T: O(k); M: O(1)
    friend ostream &operator<<(ostream &os, const LiChaoTreeCompressed &a) { return lichao_detail::print(os, a.fs); }
    template<typename Out> friend void debugView(const LiChaoTreeCompressed &a, Out &out) {
        out("points", vector<lng>(a.xs.begin(), a.xs.begin() + a.n));
        out("functions", a.fs);
        a.viewNodes(out, 1, 0, 0, a.sz);}

protected:
    void set(int p, int x) {
        if constexpr (UNDO) { his.emplace_back(p, t[p]); }
        t[p] = x;}

    bool better(int f, int g, int i) const {
        T y = fs[f].eval(xs[i]), z = fs[g].eval(xs[i]);
        return lichao_detail::better<MAX>(y, z) || (y == z && f < g);}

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
        int md = (l + r) / 2;
        segment(2 * v, l, md, a, b, f);
        segment(2 * v + 1, md, r, a, b, f);}

    int index(lng x) const { return int(lower_bound(xs.begin(), xs.begin() + n, x) - xs.begin()); }

    // E: records heap node v over the points [l, r) and its subtree below depth d, each node as its function id
    template<typename Out>
    void viewNodes(Out &out, int v, int d, int l, int r) const {
        if (l >= n) { return; }
        out.node(d, "[" + std::to_string(l) + ", " + std::to_string(min(r, n)) + ")", t[v]);
        if (r - l == 1) { return; }
        viewNodes(out, 2 * v, d + 1, l, (l + r) / 2);
        viewNodes(out, 2 * v + 1, d + 1, (l + r) / 2, r);}
};
