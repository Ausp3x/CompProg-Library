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
} // namespace cht_detail

// S: O(1); U: O(1) amortized; Q: O(log(n)); M: O(n)
// D: m, b as inDomain, abs(m * x), abs(m * x + b) < 2^63 - 1 for lng; R: queries give {value, line id}; N: {NONE, -1}
template<bool MAX = false, typename T = lng>
struct MonotoneCHT {
    static_assert(std::is_same_v<T, lng> || std::is_floating_point_v<T>);
    using W = std::conditional_t<std::is_integral_v<T>, lll, T>;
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
            if (!d.empty() && f.m == d.back().m) {
                if (d.back().b <= f.b) { return; }
                d.pop_back();}
            while (d.size() >= 2 && bad(d[d.size() - 2], d.back(), f)) { d.pop_back(); }
            d.push_back(f);
            ptr = min(ptr, int(d.size()) - 1);
            return;}
        assert(f.m >= d.front().m);
        int k = 0;
        if (f.m == d.front().m) {
            if (d.front().b <= f.b) { return; }
            d.pop_front(); ++k;}
        while (d.size() >= 2 && bad(f, d[0], d[1])) { d.pop_front(); ++k; }
        d.push_front(f);
        ptr = min(max(ptr - k, 0) + 1, int(d.size()) - 1);}

    pair<T, int> query(T x) const {
        if (d.empty()) { return {NONE, -1}; }
        int l = 0, r = int(d.size()) - 1;
        while (l < r) {
            int md = (l + r) / 2;
            if (notWorse(d[md], d[md + 1], x)) { r = md; }
            else { l = md + 1; }}
        return result(d[l], x);}

    // Q: O(n), O(1) amortized for T = lng and monotone x
    pair<T, int> queryMonotone(T x) {
        if (d.empty()) { return {NONE, -1}; }
        while (ptr + 1 < int(d.size()) && !notWorse(d[ptr], d[ptr + 1], x)) { ++ptr; }
        while (ptr > 0 && notWorse(d[ptr - 1], d[ptr], x)) { --ptr; }
        return result(d[ptr], x);}

    // T: O(n * log(n)); M: O(n)
    friend ostream &operator<<(ostream &os, const MonotoneCHT &a) {
        vector<Line> v(a.d.begin(), a.d.end());
        std::ranges::sort(v, {}, &Line::id);
        int i = 0;
        for (const Line &f : v) { os << (i++ ? " " : "") << (MAX ? -f.m : f.m) << ' ' << (MAX ? -f.b : f.b); }
        return os;}
    template<class Out> friend void debugView(const MonotoneCHT &a, Out &out) {
        vector<tuple<T, T, int>> res;
        for (const Line &f : a.d) { res.emplace_back(MAX ? -f.m : f.m, MAX ? -f.b : f.b, f.id); }
        out("lines", res); out("ptr", a.ptr);}

protected:
    // R: g is nowhere strictly below both f and h
    static bool bad(const Line &f, const Line &g, const Line &h) { return W(h.b - f.b) * W(f.m - g.m) <= W(g.b - f.b) * W(f.m - h.m); }

    // R: f(x) <= g(x), by differences
    static bool notWorse(const Line &f, const Line &g, T x) { return W(f.m - g.m) * W(x) <= W(g.b - f.b); }

    pair<T, int> result(const Line &f, T x) const { return {MAX ? -f.eval(x) : f.eval(x), f.id}; }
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

    T query(T x) const {
        if (s.empty()) { return NONE; }
        auto it = s.lower_bound(max(x, -INF + 1));
        T y = it->m * x + it->b;
        return MAX ? y : -y;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const LineContainer &a) {
        int i = 0;
        for (const Line &f : a.s) { os << (i++ ? " " : "") << (MAX ? f.m : -f.m) << ' ' << (MAX ? f.b : -f.b); }
        return os;}
    template<class Out> friend void debugView(const LineContainer &a, Out &out) {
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
