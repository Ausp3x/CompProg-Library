#pragma once

#include "../01-Core/01-template.hpp"

// S: O(1); U: O(1) amortized; Q: O(log(n)); M: O(n)
// D: abs(m), abs(b) < 2^62, abs(m * x), abs(m * x + b) < 2^63 - 1 for lng T, else as MonotoneCHT; N: {NONE, -1}
template<typename T, bool MAX = false>
struct MonotoneCHTLite {
    struct Line {
        T m, b;
        int id;

        T eval(T x) const { return m * x + b; }
    };
    using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // d = the lower hull of the lines, negated for MAX, slopes strictly decreasing from front to back
    deque<Line> d;
    // cnt = the lines added; ptr = the hull position queryMonotone starts from
    int cnt = 0, ptr = 0;

    // D: m at least or at most every stored slope
    void addLine(T m, T b) {
        Line f{MAX ? -m : m, MAX ? -b : b, cnt++};
        if (d.empty() || f.m <= d.back().m) {
            if (!d.empty() && f.m == d.back().m) {
                if (d.back().b <= f.b) { return; }
                d.pop_back();}
            while (d.size() >= 2 && bad(d[d.size() - 2], d.back(), f)) { d.pop_back(); }
            d.push_back(f);
            ptr = min(ptr, int(d.size()) - 1);
            return;}
        int k = 0;
        if (f.m == d.front().m) {
            if (d.front().b <= f.b) { return; }
            d.pop_front(); ++k;}
        while (d.size() >= 2 && bad(f, d[0], d[1])) { d.pop_front(); ++k; }
        d.push_front(f);
        ptr = min(max(ptr - k, 0) + 1, int(d.size()) - 1);}
    void addParabola(T a, T p, T c) { addLine(-2 * (a * p), T(W(c) + W(a) * p * p)); }
    // U: O(n + k)
    // D: o != *this, k = the hull lines of o; E: adds them with ids offset by the lines added here, queryMonotone restarts
    void merge(const MonotoneCHTLite &o) {
        assert(this != &o);
        deque<Line> a;
        std::swap(a, d);
        for (size_t i = 0, j = 0; i < a.size() || j < o.d.size();) {
            Line f = j == o.d.size() || (i < a.size() && a[i].m >= o.d[j].m) ? a[i++] : Line{o.d[j].m, o.d[j].b, cnt + o.d[j++].id};
            if (!d.empty() && f.m == d.back().m) {
                if (d.back().b <= f.b) { continue; }
                d.pop_back();}
            while (d.size() >= 2 && bad(d[d.size() - 2], d.back(), f)) { d.pop_back(); }
            d.push_back(f);}
        cnt += o.cnt;
        ptr = 0;}

    // R: {the best value at x, its line id}, as queryMonotone
    pair<T, int> query(T x) const {
        if (d.empty()) { return {NONE, -1}; }
        int l = 0, r = int(d.size()) - 1;
        while (l < r) {
            int md = (l + r) / 2;
            if (notWorse(d[md], d[md + 1], x)) { r = md; }
            else { l = md + 1; }}
        return result(d[l], x);}
    pair<T, int> queryParabola(T a, T x) const {
        auto [v, id] = query(x);
        return {id < 0 ? v : T(W(v) + W(a) * x * x), id};}
    // Q: O(n), O(1) amortized for lng T and monotone x
    pair<T, int> queryMonotone(T x) {
        if (d.empty()) { return {NONE, -1}; }
        while (ptr + 1 < int(d.size()) && !notWorse(d[ptr], d[ptr + 1], x)) { ++ptr; }
        while (ptr > 0 && notWorse(d[ptr - 1], d[ptr], x)) { --ptr; }
        return result(d[ptr], x);}

    template<typename Out> friend void debugView(const MonotoneCHTLite &a, Out &out) {
        vector<tuple<T, T, int>> res;
        for (const Line &f : a.d) { res.emplace_back(MAX ? -f.m : f.m, MAX ? -f.b : f.b, f.id); }
        out("lines", res); out("ptr", a.ptr);}

protected:
    static bool bad(const Line &f, const Line &g, const Line &h) { return W(h.b - g.b) * W(f.m - g.m) <= W(g.b - f.b) * W(g.m - h.m); }
    static bool notWorse(const Line &f, const Line &g, T x) { return W(f.m - g.m) * W(x) <= W(g.b - f.b); }
    pair<T, int> result(const Line &f, T x) const { return {MAX ? -f.eval(x) : f.eval(x), f.id}; }
};

// S: O(1); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: m, b as MonotoneCHTLite, n = the most addLine calls not undone at once; R: {value, line id}; N: {NONE, -1}
template<typename T, bool MAX = false>
struct RollbackCHTLite {
    struct Line {
        T m, b;
        int id;

        T eval(T x) const { return m * x + b; }
    };
    using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // h = the lower hull of the lines in its first sz slots, negated for MAX, slopes strictly decreasing, then stale slots
    vector<Line> h;
    int sz = 0;
    // his = {position, old sz, old line} of each addLine not undone
    vector<tuple<int, int, Line>> his;

    // D: m at most every stored slope (at least for MAX); E: line id = the addLine calls not undone before it
    void addLine(T m, T b) {
        Line f{MAX ? -m : m, MAX ? -b : b, int(his.size())};
        if (sz > 0 && f.m == h[sz - 1].m && h[sz - 1].b <= f.b) {
            his.emplace_back(sz - 1, sz, h[sz - 1]);
            return;}
        int r = sz - (sz > 0 && f.m == h[sz - 1].m), l = min(r, 1);
        while (l < r) {
            int md = (l + r) / 2;
            if (bad(h[md - 1], h[md], f)) { r = md; }
            else { l = md + 1; }}
        if (l == int(h.size())) { h.push_back(f); }
        his.emplace_back(l, sz, std::exchange(h[l], f));
        sz = l + 1;}
    void addParabola(T a, T p, T c) { addLine(-2 * (a * p), T(W(c) + W(a) * p * p)); }
    // U: O(1)
    // E: reverts the latest addLine not yet undone
    void undo() {
        assert(!his.empty());
        if (his.empty()) { return; } // guard
        auto [p, s, f] = his.back();
        his.pop_back();
        h[p] = f;
        sz = s;}

    pair<T, int> query(T x) const {
        if (sz == 0) { return {NONE, -1}; }
        int l = 0, r = sz - 1;
        while (l < r) {
            int md = (l + r) / 2;
            if (W(h[md].m - h[md + 1].m) * W(x) <= W(h[md + 1].b - h[md].b)) { r = md; }
            else { l = md + 1; }}
        return {MAX ? -h[l].eval(x) : h[l].eval(x), h[l].id};}
    pair<T, int> queryParabola(T a, T x) const {
        auto [v, id] = query(x);
        return {id < 0 ? v : T(W(v) + W(a) * x * x), id};}

    template<typename Out> friend void debugView(const RollbackCHTLite &a, Out &out) {
        vector<tuple<T, T, int>> res;
        for (int i = 0; i < a.sz; ++i) { res.emplace_back(MAX ? -a.h[i].m : a.h[i].m, MAX ? -a.h[i].b : a.h[i].b, a.h[i].id); }
        out("lines", res); out("calls", int(a.his.size()));}

protected:
    static bool bad(const Line &f, const Line &g, const Line &h) { return W(h.b - g.b) * W(f.m - g.m) <= W(g.b - f.b) * W(g.m - h.m); }
};

// S: O(1); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: m, b as MonotoneCHTLite, n = the addLine calls; E: each addLine adds a version and returns its id, version 0 empty
template<typename T, bool MAX = false>
struct PerMonotoneCHTLite {
    struct Line {
        T m, b;
        int id;

        T eval(T x) const { return m * x + b; }
    };
    struct Node {
        Line f;
        // par = the next hull node, -1 for none; jmp = a skew-binary jump ancestor; dep = the nodes past it on its chain
        int par, jmp, dep;
    };
    using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // ns = the hull nodes, a version's hull being the chain from its root node through par, slopes increasing along it
    vector<Node> ns;
    // roots = the top node of each version, -1 for the empty one
    vector<int> roots{-1};

    // D: m at most every slope of version ver (at least for MAX); E: line id = the returned version
    int addLine(int ver, T m, T b) {
        assert(0 <= ver && ver < int(roots.size()));
        Line f{MAX ? -m : m, MAX ? -b : b, int(roots.size())};
        int v = root(ver);
        if (v >= 0 && f.m == ns[v].f.m) {
            if (ns[v].f.b <= f.b) { roots.push_back(v); return f.id; }
            v = ns[v].par;}
        auto removable = [&](int u) {
            int p = ns[u].par;
            return p >= 0 && W(f.b - ns[u].f.b) * W(ns[p].f.m - ns[u].f.m) <= W(ns[u].f.b - ns[p].f.b) * W(ns[u].f.m - f.m);};
        if (v >= 0 && removable(v)) { v = ns[climb(v, removable)].par; }
        int q = v < 0 ? -1 : ns[v].jmp;
        bool skew = q >= 0 && ns[v].dep - ns[q].dep == ns[q].dep - ns[ns[q].jmp].dep;
        ns.push_back({f, v, v < 0 ? int(ns.size()) : skew ? ns[q].jmp : v, v < 0 ? 0 : ns[v].dep + 1});
        roots.push_back(int(ns.size()) - 1);
        return f.id;}
    int addParabola(int ver, T a, T p, T c) { return addLine(ver, -2 * (a * p), T(W(c) + W(a) * p * p)); }

    // R: {the best value at x in version ver, its line id}; N: {NONE, -1} when ver is empty
    pair<T, int> query(int ver, T x) const {
        assert(0 <= ver && ver < int(roots.size()));
        int v = root(ver);
        if (v < 0) { return {NONE, -1}; }
        auto below = [&](int u) {
            int p = ns[u].par;
            return p >= 0 && W(ns[p].f.m - ns[u].f.m) * W(x) <= W(ns[u].f.b - ns[p].f.b);};
        if (below(v)) { v = ns[climb(v, below)].par; }
        return {MAX ? -ns[v].f.eval(x) : ns[v].f.eval(x), ns[v].f.id};}
    pair<T, int> queryParabola(int ver, T a, T x) const {
        auto [v, id] = query(ver, x);
        return {id < 0 ? v : T(W(v) + W(a) * x * x), id};}

    template<typename Out> friend void debugView(const PerMonotoneCHTLite &a, Out &out) {
        vector<tuple<T, T, int, int>> res;
        for (const Node &u : a.ns) { res.emplace_back(MAX ? -u.f.m : u.f.m, MAX ? -u.f.b : u.f.b, u.f.id, u.par); }
        out("nodes", res); out("roots", a.roots);}

protected:
    // R: the root node of version ver, -1 for the empty one
    int root(int ver) const { return 0 <= ver && ver < int(roots.size()) ? roots[ver] : -1; } // guard

    // D: pred(u), pred true on a prefix of the chain from u through par and only where par >= 0; R: its last true node
    template<typename P>
    int climb(int u, P pred) const {
        while (true) {
            if (pred(ns[u].jmp)) { u = ns[u].jmp; }
            else if (pred(ns[u].par)) { u = ns[u].par; }
            else { return u; }}}
};

// S: O(1); U: O(1); Q: O((n + q) * log(q) + n * log(n)); M: O(n), O(n * log(q) + q) for the query workspace
// D: lines as MonotoneCHTLite at the query points, n = the segments, q = the query points; N: NONE where none covers x
template<typename T, bool MAX = false>
struct StaticSegmentCHTLite {
    using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // segs = {l, r, m, b} of each segment, covering every x with l <= x <= r
    vector<tuple<lng, lng, T, T>> segs;

    void addLine(T m, T b) { segs.emplace_back(std::numeric_limits<lng>::min(), std::numeric_limits<lng>::max(), m, b); }
    // E: the line covers [l, r)
    void addSegment(lng l, lng r, T m, T b) {
        if (l < r) { segs.emplace_back(l, r - 1, m, b); }}

    // R: the best value at each x of xs
    vector<T> query(const vector<lng> &xs) const {
        vector<lng> ps = xs;
        sort(ps.begin(), ps.end());
        ps.erase(unique(ps.begin(), ps.end()), ps.end());
        int n = int(ps.size()), sz = int(std::bit_ceil(unsigned(max(n, 1))));
        vector<int> ids(segs.size());
        std::iota(ids.begin(), ids.end(), 0);
        std::ranges::sort(ids, {}, [&](int i) { return MAX ? std::get<2>(segs[i]) : -std::get<2>(segs[i]); });
        vector<vector<pair<T, T>>> at(2 * size_t(sz));
        for (int i : ids) {
            auto [l, r, m, b] = segs[i];
            int u = int(lower_bound(ps.begin(), ps.end(), l) - ps.begin()) + sz, w = int(upper_bound(ps.begin(), ps.end(), r) - ps.begin()) + sz;
            for (; u < w; u /= 2, w /= 2) {
                if (u & 1) { at[u++].emplace_back(MAX ? -m : m, MAX ? -b : b); }
                if (w & 1) { at[--w].emplace_back(MAX ? -m : m, MAX ? -b : b); }}}
        vector<T> best(n, std::numeric_limits<T>::max());
        for (int v = 1; v < 2 * sz; ++v) {
            vector<pair<T, T>> h;
            for (auto f : at[v]) {
                if (!h.empty() && h.back().first == f.first) {
                    if (h.back().second <= f.second) { continue; }
                    h.pop_back();}
                while (h.size() >= 2 && bad(h[h.size() - 2], h.back(), f)) { h.pop_back(); }
                h.push_back(f);}
            int k = std::bit_width(unsigned(v)) - 1, l = (v - (1 << k)) * (sz >> k), r = min(l + (sz >> k), n);
            for (int i = l, j = 0; i < r && !h.empty(); ++i) {
                while (j + 1 < int(h.size()) && W(h[j].first - h[j + 1].first) * W(ps[i]) > W(h[j + 1].second - h[j].second)) { ++j; }
                best[i] = min(best[i], h[j].first * T(ps[i]) + h[j].second);}}
        vector<T> res;
        for (lng x : xs) {
            T y = best[lower_bound(ps.begin(), ps.end(), x) - ps.begin()];
            res.push_back(y == std::numeric_limits<T>::max() ? NONE : MAX ? -y : y);}
        return res;}

    template<typename Out> friend void debugView(const StaticSegmentCHTLite &a, Out &out) { out("segments", a.segs); }

protected:
    static bool bad(const pair<T, T> &f, const pair<T, T> &g, const pair<T, T> &h) {
        return W(h.second - g.second) * W(f.first - g.first) <= W(g.second - f.second) * W(g.first - h.first);}
};
