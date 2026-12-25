#pragma once

#include "../01-Core/01-template.hpp"

namespace cht_detail {
    // R: abs(v) < 2^62 for integral T, else v = 0 or abs(v) in [2^(-E), 2^E] for E = max_exponent / 4
    template<typename T>
    bool inDomain(T v) {
        if constexpr (std::is_integral_v<T>) { return -(1LL << 62) < v && v < (1LL << 62); }
        else {
            T a = std::abs(v), e = std::ldexp(T(1), std::numeric_limits<T>::max_exponent / 4);
            return a == 0 || (1 / e <= a && a <= e);}}

    template<typename T>
    using Wide = std::conditional_t<std::is_integral_v<T>, lll, T>;

    // R: g is nowhere strictly below both f and h, by its crossings with them, for slopes f.m >= g.m >= h.m and f.m > h.m
    template<typename L>
    bool bad(const L &f, const L &g, const L &h) {
        using W = Wide<decltype(f.m)>;
        return W(h.b - g.b) * W(f.m - g.m) <= W(g.b - f.b) * W(g.m - h.m);}

    // R: f(x) <= g(x), by differences
    template<typename L, typename T>
    bool notWorse(const L &f, const L &g, T x) { return Wide<T>(f.m - g.m) * Wide<T>(x) <= Wide<T>(g.b - f.b); }

    // R: y + a * x^2, the products in Wide<T>
    template<typename T>
    T plusSquare(T y, T a, T x) { return T(Wide<T>(y) + Wide<T>(a) * x * x); }
} // namespace cht_detail

// S: O(1); U: O(1) amortized; Q: O(log(n)); M: O(n)
// D: m, b as inDomain, abs(m * x), abs(m * x + b) < 2^63 - 1 for lng; R: queries give {value, line id}; N: {NONE, -1}
template<bool MAX = false, typename T = lng>
struct MonotoneCHT {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    struct Line {
        T m, b;
        int id;

        T eval(T x) const { return m * x + b; }
    };
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    // d = the lower hull of the lines, negated for MAX, slopes strictly decreasing from front to back
    deque<Line> d;
    // cnt = the lines added; ptr = the hull position queryMonotone starts from
    int cnt = 0, ptr = 0;

    // D: m at least or at most every stored slope
    void addLine(T m, T b) {
        assert(cht_detail::inDomain(m) && cht_detail::inDomain(b));
        Line f{MAX ? -m : m, MAX ? -b : b, cnt++};
        if (d.empty() || f.m <= d.back().m) {
            pushBack(f);
            ptr = min(ptr, int(d.size()) - 1);
            return;}
        assert(f.m >= d.front().m);
        int k = 0;
        if (f.m == d.front().m) {
            if (d.front().b <= f.b) { return; }
            d.pop_front(); ++k;}
        while (d.size() >= 2 && cht_detail::bad(f, d[0], d[1])) { d.pop_front(); ++k; }
        d.push_front(f);
        ptr = min(max(ptr - k, 0) + 1, int(d.size()) - 1);}

    // D: one a for every parabola, the line valid; E: adds a * (x - p)^2 + c as the line (-2 * a * p, a * p^2 + c)
    void addParabola(T a, T p, T c) { addLine(-2 * (a * p), cht_detail::plusSquare(c, a, p)); }

    // U: O(n + k)
    // D: o != *this, k = the hull lines of o; E: adds them with ids offset by the lines added here, queryMonotone restarts
    void merge(const MonotoneCHT &o) {
        assert(this != &o);
        deque<Line> a;
        std::swap(a, d);
        for (size_t i = 0, j = 0; i < a.size() || j < o.d.size();) {
            pushBack(j == o.d.size() || (i < a.size() && a[i].m >= o.d[j].m) ? a[i++] : Line{o.d[j].m, o.d[j].b, cnt + o.d[j++].id});}
        cnt += o.cnt;
        ptr = 0;}

    pair<T, int> query(T x) const {
        if (d.empty()) { return {NONE, -1}; }
        int l = 0, r = int(d.size()) - 1;
        while (l < r) {
            int md = (l + r) / 2;
            if (cht_detail::notWorse(d[md], d[md + 1], x)) { r = md; }
            else { l = md + 1; }}
        return result(d[l], x);}

    // R: {the best a * (x - p)^2 + c at x, its id}, a as in addParabola
    pair<T, int> queryParabola(T a, T x) const {
        auto [v, id] = query(x);
        return {id < 0 ? v : cht_detail::plusSquare(v, a, x), id};}

    // Q: O(n), O(1) amortized for T = lng and monotone x
    pair<T, int> queryMonotone(T x) {
        if (d.empty()) { return {NONE, -1}; }
        while (ptr + 1 < int(d.size()) && !cht_detail::notWorse(d[ptr], d[ptr + 1], x)) { ++ptr; }
        while (ptr > 0 && cht_detail::notWorse(d[ptr - 1], d[ptr], x)) { --ptr; }
        return result(d[ptr], x);}

    // T: O(n * log(n)); M: O(n)
    friend ostream &operator<<(ostream &os, const MonotoneCHT &a) {
        vector<Line> v(a.d.begin(), a.d.end());
        std::ranges::sort(v, {}, &Line::id);
        int i = 0;
        for (const Line &f : v) { os << (i++ ? " " : "") << (MAX ? -f.m : f.m) << ' ' << (MAX ? -f.b : f.b); }
        return os;}
    template<typename Out> friend void debugView(const MonotoneCHT &a, Out &out) {
        vector<tuple<T, T, int>> res;
        for (const Line &f : a.d) { res.emplace_back(MAX ? -f.m : f.m, MAX ? -f.b : f.b, f.id); }
        out("lines", res); out("ptr", a.ptr);}

protected:
    template<bool, typename> friend struct StaticSegmentCHT;

    pair<T, int> result(const Line &f, T x) const { return {MAX ? -f.eval(x) : f.eval(x), f.id}; }

    // D: f.m <= every slope of d; E: appends f to the hull
    void pushBack(const Line &f) {
        if (!d.empty() && f.m == d.back().m) {
            if (d.back().b <= f.b) { return; }
            d.pop_back();}
        while (d.size() >= 2 && cht_detail::bad(d[d.size() - 2], d.back(), f)) { d.pop_back(); }
        d.push_back(f);}
};

// S: O(1); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: m, b as MonotoneCHT, n = the most addLine calls not undone at once; R: query gives {value, line id}; N: {NONE, -1}
template<bool MAX = false, typename T = lng>
struct RollbackCHT {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    using Line = MonotoneCHT<MAX, T>::Line;
    static constexpr T NONE = MonotoneCHT<MAX, T>::NONE;
    // h = the lower hull of the lines in its first sz slots, negated for MAX, slopes strictly decreasing, then stale slots
    vector<Line> h;
    int sz = 0;
    // his = {position, old sz, old line} of each addLine not undone
    vector<tuple<int, int, Line>> his;

    // D: m at most every stored slope (at least for MAX); E: line id = the addLine calls not undone before it
    void addLine(T m, T b) {
        assert(cht_detail::inDomain(m) && cht_detail::inDomain(b));
        Line f{MAX ? -m : m, MAX ? -b : b, int(his.size())};
        assert(sz == 0 || f.m <= h[sz - 1].m);
        if (sz > 0 && f.m == h[sz - 1].m && h[sz - 1].b <= f.b) {
            his.emplace_back(sz - 1, sz, h[sz - 1]);
            return;}
        int r = sz - (sz > 0 && f.m == h[sz - 1].m), l = min(r, 1);
        while (l < r) {
            int md = (l + r) / 2;
            if (cht_detail::bad(h[md - 1], h[md], f)) { r = md; }
            else { l = md + 1; }}
        if (l == int(h.size())) { h.push_back(f); }
        his.emplace_back(l, sz, std::exchange(h[l], f));
        sz = l + 1;}

    // D: one a for every parabola, the line valid; E: adds a * (x - p)^2 + c as the line (-2 * a * p, a * p^2 + c)
    void addParabola(T a, T p, T c) { addLine(-2 * (a * p), cht_detail::plusSquare(c, a, p)); }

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
            if (cht_detail::notWorse(h[md], h[md + 1], x)) { r = md; }
            else { l = md + 1; }}
        return {MAX ? -h[l].eval(x) : h[l].eval(x), h[l].id};}

    // R: {the best a * (x - p)^2 + c at x, its id}, a as in addParabola
    pair<T, int> queryParabola(T a, T x) const {
        auto [v, id] = query(x);
        return {id < 0 ? v : cht_detail::plusSquare(v, a, x), id};}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const RollbackCHT &a) {
        for (int i = 0; i < a.sz; ++i) { os << (i ? " " : "") << (MAX ? -a.h[i].m : a.h[i].m) << ' ' << (MAX ? -a.h[i].b : a.h[i].b); }
        return os;}
    template<typename Out> friend void debugView(const RollbackCHT &a, Out &out) {
        vector<tuple<T, T, int>> res;
        for (int i = 0; i < a.sz; ++i) { res.emplace_back(MAX ? -a.h[i].m : a.h[i].m, MAX ? -a.h[i].b : a.h[i].b, a.h[i].id); }
        out("lines", res); out("calls", int(a.his.size()));}
};

// S: O(1); U: O(log(n)); Q: O(log(n)); M: O(n)
// D: m, b as MonotoneCHT, n = the addLine calls; E: each addLine adds a version and returns its id, version 0 empty
template<bool MAX = false, typename T = lng>
struct PerMonotoneCHT {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    using Line = MonotoneCHT<MAX, T>::Line;
    static constexpr T NONE = MonotoneCHT<MAX, T>::NONE;
    struct Node {
        Line f;
        // par = the next hull node, -1 for none; jmp = a skew-binary jump ancestor; dep = the nodes past it on its chain
        int par, jmp, dep;
    };
    // ns = the hull nodes, a version's hull being the chain from its root node through par, slopes increasing along it
    vector<Node> ns;
    // roots = the top node of each version, -1 for the empty one
    vector<int> roots{-1};

    // D: m at most every slope of version ver (at least for MAX); E: line id = the returned version
    int addLine(int ver, T m, T b) {
        assert(0 <= ver && ver < int(roots.size()) && cht_detail::inDomain(m) && cht_detail::inDomain(b));
        Line f{MAX ? -m : m, MAX ? -b : b, int(roots.size())};
        int v = root(ver);
        assert(v < 0 || f.m <= ns[v].f.m);
        if (v >= 0 && f.m == ns[v].f.m) {
            if (ns[v].f.b <= f.b) { roots.push_back(v); return f.id; }
            v = ns[v].par;}
        auto removable = [&](int u) { return ns[u].par >= 0 && cht_detail::bad(ns[ns[u].par].f, ns[u].f, f); };
        if (v >= 0 && removable(v)) { v = ns[climb(v, removable)].par; }
        int q = v < 0 ? -1 : ns[v].jmp;
        bool skew = q >= 0 && ns[v].dep - ns[q].dep == ns[q].dep - ns[ns[q].jmp].dep;
        ns.push_back({f, v, v < 0 ? int(ns.size()) : skew ? ns[q].jmp : v, v < 0 ? 0 : ns[v].dep + 1});
        roots.push_back(int(ns.size()) - 1);
        return f.id;}

    // D: as addLine
    int addParabola(int ver, T a, T p, T c) { return addLine(ver, -2 * (a * p), cht_detail::plusSquare(c, a, p)); }

    // R: {the best value at x in version ver, its line id}; N: {NONE, -1} when ver is empty
    pair<T, int> query(int ver, T x) const {
        assert(0 <= ver && ver < int(roots.size()));
        int v = root(ver);
        if (v < 0) { return {NONE, -1}; }
        auto below = [&](int u) { return ns[u].par >= 0 && cht_detail::notWorse(ns[ns[u].par].f, ns[u].f, x); };
        if (below(v)) { v = ns[climb(v, below)].par; }
        return {MAX ? -ns[v].f.eval(x) : ns[v].f.eval(x), ns[v].f.id};}

    // R: {the best a * (x - p)^2 + c at x in version ver, its id}, a as in addParabola
    pair<T, int> queryParabola(int ver, T a, T x) const {
        auto [v, id] = query(ver, x);
        return {id < 0 ? v : cht_detail::plusSquare(v, a, x), id};}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PerMonotoneCHT &a) {
        vector<const Line *> fs;
        for (int v = a.roots.back(); v >= 0; v = a.ns[v].par) { fs.push_back(&a.ns[v].f); }
        for (int i = int(fs.size()) - 1; i >= 0; --i) {
            os << (i + 1 < int(fs.size()) ? " " : "") << (MAX ? -fs[i]->m : fs[i]->m) << ' ' << (MAX ? -fs[i]->b : fs[i]->b);}
        return os;}
    template<typename Out> friend void debugView(const PerMonotoneCHT &a, Out &out) {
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

// S: O(1); U: O(log(n)) amortized; Q: O(log(n)); M: O(n)
// D: as MonotoneCHT; N: NONE when empty
template<bool MAX = false, typename T = lng>
struct LineContainer {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    struct Line {
        // p = the last x where the line is optimal
        mutable T m, b, p;

        bool operator<(const Line &o) const { return m < o.m; }
        bool operator<(T x) const { return p < x; }
    };
    static constexpr T NONE = MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max();
    static constexpr T INF = std::numeric_limits<T>::has_infinity ? std::numeric_limits<T>::infinity() : std::numeric_limits<T>::max();
    // s = the upper envelope of the lines, negated unless MAX, by slope; p = -INF on a line never optimal
    multiset<Line, std::less<>> s;

    void addLine(T m, T b) {
        assert(cht_detail::inDomain(m) && cht_detail::inDomain(b));
        auto z = s.insert({MAX ? m : -m, MAX ? b : -b, 0}), y = z++, x = y;
        while (isect(y, z)) { z = s.erase(z); }
        if (x != s.begin() && isect(--x, y)) { isect(x, y = s.erase(y)); }
        while ((y = x) != s.begin() && (--x)->p >= y->p) { isect(x, s.erase(y)); }}

    // D: one a for every parabola, the line valid; E: adds a * (x - p)^2 + c as the line (-2 * a * p, a * p^2 + c)
    void addParabola(T a, T p, T c) { addLine(-2 * (a * p), cht_detail::plusSquare(c, a, p)); }

    T query(T x) const {
        if (s.empty()) { return NONE; }
        auto it = s.lower_bound(max(x, -INF + 1));
        T y = it->m * x + it->b;
        return MAX ? y : -y;}

    // R: the best a * (x - p)^2 + c at x, a as in addParabola
    T queryParabola(T a, T x) const { return s.empty() ? NONE : cht_detail::plusSquare(query(x), a, x); }

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const LineContainer &a) {
        int i = 0;
        for (const Line &f : a.s) { os << (i++ ? " " : "") << (MAX ? f.m : -f.m) << ' ' << (MAX ? f.b : -f.b); }
        return os;}
    template<typename Out> friend void debugView(const LineContainer &a, Out &out) {
        vector<tuple<T, T, T>> res;
        for (const Line &f : a.s) { res.emplace_back(MAX ? f.m : -f.m, MAX ? f.b : -f.b, f.p); }
        out("lines", res);}

protected:
    // R: floor(a / b) for integral T, a / b otherwise
    static T div(T a, T b) {
        if constexpr (std::is_integral_v<T>) { return a / b - ((a ^ b) < 0 && a % b != 0); }
        else { return a / b; }}

    // R: y is not needed after x; E: sets x->p, INF when y is the end
    bool isect(multiset<Line, std::less<>>::iterator x, multiset<Line, std::less<>>::iterator y) {
        if (y == s.end()) {
            x->p = INF;
            return false;}
        x->p = x->m == y->m ? (x->b > y->b ? INF : -INF) : div(y->b - x->b, x->m - y->m);
        return x->p >= y->p;}
};

// S: O(1); U: O(1); Q: O((n + q) * log(q) + n * log(n)); M: O(n), O(n * log(q) + q) for the query workspace
// D: lines as MonotoneCHT, n = the segments, q = the query points; N: NONE where no segment covers x
template<bool MAX = false, typename T = lng>
struct StaticSegmentCHT {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    static constexpr T NONE = MonotoneCHT<MAX, T>::NONE;
    // segs = {l, r, m, b} of each segment, covering every x with l <= x <= r
    vector<tuple<lng, lng, T, T>> segs;

    void addLine(T m, T b) {
        assert(cht_detail::inDomain(m) && cht_detail::inDomain(b));
        segs.emplace_back(std::numeric_limits<lng>::min(), std::numeric_limits<lng>::max(), m, b);}

    // E: the line covers [l, r)
    void addSegment(lng l, lng r, T m, T b) {
        assert(cht_detail::inDomain(m) && cht_detail::inDomain(b));
        if (l < r) { segs.emplace_back(l, r - 1, m, b); }}

    // R: the best value at each x of xs
    vector<T> query(const vector<lng> &xs) const {
        vector<lng> ps = xs;
        sort(ps.begin(), ps.end());
        ps.erase(unique(ps.begin(), ps.end()), ps.end());
        int n = int(ps.size()), sz = int(std::bit_ceil(unsigned(max(n, 1))));
        vector<int> ids(segs.size()), start(2 * size_t(sz) + 1);
        std::iota(ids.begin(), ids.end(), 0);
        std::ranges::sort(ids, {}, [&](int i) { return MAX ? std::get<2>(segs[i]) : -std::get<2>(segs[i]); });
        vector<pair<int, int>> at;
        for (int i : ids) {
            auto [l, r, m, b] = segs[i];
            int u = int(lower_bound(ps.begin(), ps.end(), l) - ps.begin()) + sz, w = int(upper_bound(ps.begin(), ps.end(), r) - ps.begin()) + sz;
            for (; u < w; u /= 2, w /= 2) {
                if (u & 1) { at.emplace_back(u++, i); ++start[u]; }
                if (w & 1) { at.emplace_back(--w, i); ++start[w + 1]; }}}
        std::partial_sum(start.begin(), start.end(), start.begin());
        vector<int> by(at.size());
        for (auto [v, i] : at) { by[start[v]++] = i; }
        vector<T> best(n, NONE);
        MonotoneCHT<MAX, T> h;
        for (int v = 1, j = 0; v < 2 * sz; ++v) {
            if (j == start[v]) { continue; }
            h.d.clear();
            for (; j < start[v]; ++j) {
                auto [l, r, m, b] = segs[by[j]];
                h.pushBack({MAX ? -m : m, MAX ? -b : b, by[j]});}
            int k = std::bit_width(unsigned(v)) - 1, l = (v - (1 << k)) * (sz >> k), r = min(l + (sz >> k), n);
            for (int i = l, p = 0; i < r; ++i) {
                while (p + 1 < int(h.d.size()) && !cht_detail::notWorse(h.d[p], h.d[p + 1], T(ps[i]))) { ++p; }
                T y = h.result(h.d[p], T(ps[i])).first;
                if (MAX ? best[i] < y : y < best[i]) { best[i] = y; }}}
        vector<T> res;
        for (lng x : xs) { res.push_back(best[lower_bound(ps.begin(), ps.end(), x) - ps.begin()]); }
        return res;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const StaticSegmentCHT &a) {
        for (size_t i = 0; i < a.segs.size(); ++i) { os << (i ? " " : "") << std::get<2>(a.segs[i]) << ' ' << std::get<3>(a.segs[i]); }
        return os;}
    template<typename Out> friend void debugView(const StaticSegmentCHT &a, Out &out) { out("segments", a.segs); }
};
