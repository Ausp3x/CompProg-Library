#pragma once
#include "../01-Core/01-template.hpp"

// T: O(log(n)); M: O(1)
// D: f(ok) true, f(ng) false, one change between, n = abs(ok - ng) + 1; R: the true x next to the change
template<typename F>
lng binSearch(lng ok, lng ng, F f) {
    for (;;) {
        lng md = std::midpoint(ok, ng);
        if (md == ok) { return ok; }
        if (f(md)) { ok = md; }
        else { ng = md; }}}

// T: O(log(1 + n)); M: O(1)
// D: l <= r, n = r - l, f false then true on [l, r); R: {true, the first true x}; N: {false, r}
template<typename F>
pair<bool, lng> firstTrue(lng l, lng r, F f) {
    assert(l <= r); lng end = r;
    while (l < r) {
        lng md = std::midpoint(l, r);
        if (f(md)) { r = md; }
        else { l = md + 1; }}
    return {l != end, l};}

// T: as firstTrue; M: O(1)
// D: l <= r, f true then false on [l, r); R: {true, the last true x}; N: {false, r}
template<typename F>
pair<bool, lng> lastTrue(lng l, lng r, F f) {
    lng p = firstTrue(l, r, [&](lng x) { return !f(x); }).second;
    return p == l ? pair<bool, lng>{false, r} : pair<bool, lng>{true, p - 1};}

// T: O(log(n)); M: O(1)
// D: n = r - l + 1 > 0, f = inf outside; R: x, f(x - 1) > f(x) <= f(x + 1), first min if f strictly falls, stays, rises
template<typename F>
lng ternSearch(lng l, lng r, F f) {
    assert(l <= r);
    while (l < r) {
        lng md = std::midpoint(l, r);
        if (f(md + 1) < f(md)) { l = md + 1; }
        else { r = md; }}
    return l;}

// T: as ternSearch; M: O(1)
// D: as ternSearch, f returning a value; R: as there, in at most log(n + 1) / log((1 + sqrt(5)) / 2) + 1 calls of f
template<typename F>
lng fibSearch(lng l, lng r, F f) {
    assert(l <= r);
    if (l == r) { return l; }
    lll a = lll(l) - 1, x = 2, y = 3;
    while (y <= lll(r) - a) { y += x; x = y - x; }
    auto g = [&](lll p) { return f(lng(min(p, lll(r)))); };
    lll c = a + y - x, d = a + x;
    auto fc = g(c), fd = g(d);
    while (y > 3) {
        lll z = y - x; y = x; x = z;
        if (fd < fc) { a = c; c = d; fc = fd; d = a + x; fd = g(d); }
        else { d = c; fd = fc; c = a + y - x; fc = g(c); }}
    return lng(fd < fc ? d : c);}

// T: O(log(2 + x - ok)); M: O(1)
// D: f(ok) true, f true then false on [ok, 2^63 - 1]; R: x = the last true value
template<typename F>
lng expSearch(lng ok, F f) {
    for (ulng d = 1; ok < std::numeric_limits<lng>::max(); d *= 2) {
        lng ng = ulng(std::numeric_limits<lng>::max()) - ulng(ok) > d ? lng(ulng(ok) + d) : std::numeric_limits<lng>::max();
        if (!f(ng)) { return binSearch(ok, ng, f); }
        ok = ng;}
    return ok;}

// T: O(log(1 + n)), O(log(log(n))) expected for uniform f; M: O(1)
// D: l <= r, n = r - l, f returning a number, ascending on [l, r); R: {true, the first i with f(i) >= x}; N: {false, r}
template<typename F, typename T>
pair<bool, lng> interpolationSearch(lng l, lng r, F f, T x) {
    assert(l <= r);
    if (l == r) { return {false, r}; }
    lng end = r--;
    auto a = f(l), b = f(r);
    if (!(a < x)) { return {true, l}; }
    if (b < x) { return {false, end}; }
    int k = std::bit_width(ulng(r) - ulng(l));
    for (ulng n; (n = ulng(r) - ulng(l)) > 1;) {
        ulng d = n / 2;
        if (k-- > 0) {
            long double u = static_cast<long double>(a), p = (static_cast<long double>(x) - u) / (static_cast<long double>(b) - u) * n;
            d = p < n ? max(ulng(p), ulng(1)) : n - 1;}
        lng md = lng(ulng(l) + d);
        auto v = f(md);
        if (v < x) { l = md; a = v; }
        else { r = md; b = v; }}
    return {true, r};}

// T: O(n), O(log(n)) for distinct f(i); M: O(1)
// D: n = r - l > 0, f returning a value, rotated ascending; R: the i its ascending order starts at, l if unrotated
template<typename F>
lng rotatedMinimum(lng l, lng r, F f) {
    assert(l < r);
    if (l >= r) { return l; } // guard
    auto b = f(--r);
    while (l < r) {
        lng md = std::midpoint(l, r);
        auto v = f(md);
        if (b < v) { l = md + 1; }
        else if (v < b) { r = md; b = v; }
        else {
            v = f(r - 1);
            if (b < v) { return r; }
            --r; b = v;}}
    return l;}

// T: as rotatedMinimum; M: O(1)
// D: l <= r, f as for rotatedMinimum; R: {true, the first i with f(i) = x}; N: {false, r}
template<typename F, typename T>
pair<bool, lng> searchRotatedSorted(lng l, lng r, F f, T x) {
    assert(l <= r);
    if (l == r) { return {false, r}; }
    lng k = rotatedMinimum(l, r, f);
    bool left = k > l && !(x < f(l));
    auto [ok, p] = firstTrue(left ? l : k, left ? k : r, [&](lng i) { return !(f(i) < x); });
    return ok && !(x < f(p)) ? pair<bool, lng>{true, p} : pair<bool, lng>{false, r};}

// T: as ternSearch; M: O(1)
// D: l < r, n = r - l, any f returning a value; R: x with f(x - 1) < f(x) >= f(x + 1), f = -inf outside [l, r)
template<typename F>
lng findPeak(lng l, lng r, F f) {
    assert(l < r);
    using T = std::decay_t<decltype(f(l))>;
    struct Reversed {
        T v;
        bool operator<(const Reversed &o) const { return o.v < v; }
    };
    return fibSearch(l, r - 1, [&](lng x) { return Reversed{f(x)}; });}

// T: as ternSearch; M: O(1)
// D: as findPeak; R: as findPeak, two calls of f a step
template<typename F>
lng findPeakSimple(lng l, lng r, F f) {
    assert(l < r);
    return firstTrue(l, r - 1, [&](lng x) { return !(f(x) < f(x + 1)); }).second;}

// T: O(log(1 + n)); M: O(1)
// D: l <= r, n = r - l, f strictly rises, stays at its maximum, strictly falls on [l, r); R: as searchRotatedSorted
template<typename F, typename T>
pair<bool, lng> searchMountain(lng l, lng r, F f, T x) {
    assert(l <= r);
    if (l == r) { return {false, r}; }
    lng p = findPeak(l, r, f);
    auto up = firstTrue(l, p + 1, [&](lng i) { return !(f(i) < x); });
    if (up.first && !(x < f(up.second))) { return up; }
    auto down = firstTrue(p + 1, r, [&](lng i) { return !(x < f(i)); });
    return down.first && !(f(down.second) < x) ? down : pair<bool, lng>{false, r};}

// T: O(k * log(1 + K / k)); M: O(1)
// D: k = min(n, m) > 0, K = max(n, m), any f on [0, n) * [0, m) returning a value; R: {i, j}, f(i, j) >= 4 neighbours
template<typename F>
pair<int, int> findPeak2D(int n, int m, F f) {
    assert(n >= 1 && m >= 1);
    int u = 0, d = max(n, 1), l = 0, r = max(m, 1), x = 0, y = 0; // guard
    auto best = f(0, 0);
    auto probe = [&](int i, int j) {
        auto v = f(i, j);
        if (!(best < v)) { return false; }
        best = v; x = i; y = j; return true;};
    for (;;) {
        if (d - u >= r - l) {
            int md = std::midpoint(u, d);
            for (int j = l; j < r; ++j) { probe(md, j); }
            if (x == md && !(md > u && probe(md - 1, y)) && !(md + 1 < d && probe(md + 1, y))) { return {x, y}; }
            if (x < md) { d = md; }
            else { u = md + 1; }}
        else {
            int md = std::midpoint(l, r);
            for (int i = u; i < d; ++i) { probe(i, md); }
            if (y == md && !probe(x, md - 1) && !(md + 1 < r && probe(x, md + 1))) { return {x, y}; }
            if (y < md) { r = md; }
            else { l = md + 1; }}}}

// T: O(m * log(1 + n)); M: O(1)
// D: as findPeak2D; R: as findPeak2D
template<typename F>
pair<int, int> findPeak2DSimple(int n, int m, F f) {
    assert(n >= 1 && m >= 1);
    for (int l = 0, r = n - 1;;) {
        int x = std::midpoint(l, r), y = 0;
        auto best = f(x, 0);
        for (int j = 1; j < m; ++j) {
            auto v = f(x, j);
            if (best < v) { best = v; y = j; }}
        if (x >= r) { return {x, y}; }
        if (best < f(x + 1, y)) { l = x + 1; }
        else { r = x; }}}

// T: O(log(1 + n)); M: O(1)
// D: n >= 1, any f on [0, n) returning a value; R: x with f(x - 1) <= f(x) >= f(x + 1), indices mod n
template<typename F>
lng findPeakCyclic(lng n, F f) {
    assert(n >= 1);
    lll a = 1, b = 1;
    while (a < n) { b += a; a = b - a; }
    lll l = n - a, m = n, r = n + b;
    auto best = f(lng(0));
    while (r - l > 2) {
        lll x = l + r - m;
        if (0 < x && x < 2 * lll(n)) {
            auto v = f(lng(x < n ? x : x - n));
            if (best < v) { best = v; swap(m, x); }}
        (x < m ? l : r) = x;}
    return lng(m < n ? m : m - n);}

// T: O(log(1 + n)); M: O(1)
// D: n >= 1, less(i, j) = f(i) < f(j) on [0, n); R: {i, j}, f(i) a minimum of its neighbours mod n, f(j) a maximum
template<typename F>
pair<lng, lng> findExtremaCyclic(lng n, F less) {
    assert(n >= 1);
    if (n < 2) { return {0, 0}; }
    bool rev = less(lng(1), lng(0));
    auto lt = [&](lng i, lng j) {
        if (i == n) { i = 0; }
        if (j == n) { j = 0; }
        return rev ? less(j, i) : less(i, j);};
    lng l = 0, r = n, m = n / 2;
    for (; lt(m, m + 1); m = std::midpoint(l, r)) { (lt(m, l + 1) ? r : l) = m; }
    lng hi = binSearch(m, l, [&](lng i) { return !lt(i, i + 1); });
    lng lo = binSearch(r, m, [&](lng i) { return !lt(i + 1, i); });
    if (lo == n) { lo = 0; }
    return rev ? pair<lng, lng>{hi, lo} : pair<lng, lng>{lo, hi};}

// T: O(1); M: O(1)
// R: the bracket [l, r] left after iterations reductions and the point x in it
struct RealSearchResult {
    double l, r, x;
    int iterations;
    // converged = r - l within the tolerance, or no double strictly inside [l, r]
    bool converged;
    friend ostream &operator<<(ostream &os, const RealSearchResult &s) {
        return os << s.l << ' ' << s.r << ' ' << s.x << ' ' << s.iterations << ' ' << s.converged;}
    template<typename O> friend void debugView(const RealSearchResult &s, O &out) {
        out("l", s.l); out("r", s.r); out("x", s.x); out("iterations", s.iterations); out("converged", s.converged);}
};

namespace search_detail {
    // D: l, r finite, itr >= 0, abs_tol, rel_tol finite and >= 0
    inline void validate([[maybe_unused]] double l, [[maybe_unused]] double r, [[maybe_unused]] int itr,
                         [[maybe_unused]] double abs_tol, [[maybe_unused]] double rel_tol) {
        assert(std::isfinite(l) && std::isfinite(r) && itr >= 0);
        assert(std::isfinite(abs_tol) && abs_tol >= 0 && std::isfinite(rel_tol) && rel_tol >= 0);}
    // R: r - l <= abs_tol + rel_tol * max(abs(l), abs(r)), or no double strictly inside [l, r]
    inline bool done(double l, double r, double abs_tol, double rel_tol) {
        return static_cast<long double>(r) - l <= static_cast<long double>(abs_tol) + static_cast<long double>(rel_tol) * max(abs(l), abs(r))
            || std::nextafter(l, r) == r;}
    // D: mid(ok, ng) strictly inside a bracket that is not done; R: x = the true end
    template<typename F, typename M>
    RealSearchResult bisect(double ok, double ng, F f, M mid, int itr, double abs_tol, double rel_tol) {
        validate(ok, ng, itr, abs_tol, rel_tol); int used = 0;
        while (used < itr && !done(min(ok, ng), max(ok, ng), abs_tol, rel_tol)) {
            double md = mid(ok, ng);
            if (f(md)) { ok = md; }
            else { ng = md; }
            ++used;}
        double l = min(ok, ng), r = max(ok, ng);
        return {l, r, ok, used, done(l, r, abs_tol, rel_tol)};}
    // CGOLD = (3 - sqrt(5)) / 2
    inline constexpr long double CGOLD = 0.38196601125010515180L;
    // R: the least distance of a Brent probe from x
    inline long double step(long double x, double abs_tol, double rel_tol) {
        return max(0.25L * abs_tol + 0.25L * rel_tol * abs(x), 2 * DBL_EPSILON * abs(x) + std::numeric_limits<double>::denorm_min());}
} // namespace search_detail

// T: O(itr); M: O(1)
// D: ok, ng finite, f(ok) true, f(ng) false, one change between; R: x = the true end of the final bracket
template<typename F>
RealSearchResult binSearchRealBracket(double ok, double ng, F f, int itr = 100,
                                     double abs_tol = 0, double rel_tol = 0) {
    return search_detail::bisect(ok, ng, f, [](double a, double b) { return std::midpoint(a, b); }, itr, abs_tol, rel_tol);}

// T: O(itr); M: O(1)
// D: as binSearchRealBracket, ok and ng nonzero of one sign; R: as there, split at the geometric mean
template<typename F>
RealSearchResult binSearchRealGeometric(double ok, double ng, F f, int itr = 100,
                                       double abs_tol = 0, double rel_tol = 0) {
    assert((ok > 0 && ng > 0) || (ok < 0 && ng < 0));
    auto mid = [](double a, double b) {
        double g = std::copysign(std::sqrt(abs(a)) * std::sqrt(abs(b)), a);
        return min(a, b) < g && g < max(a, b) ? g : std::midpoint(a, b);};
    return search_detail::bisect(ok, ng, f, mid, itr, abs_tol, rel_tol);}

// T: O(itr); M: O(1)
// D: as binSearchRealBracket; R: as there, split at the median double, at most 64 reductions
template<typename F>
RealSearchResult binSearchRealBits(double ok, double ng, F f, int itr = 100,
                                  double abs_tol = 0, double rel_tol = 0) {
    auto flip = [](lng i) { return i < 0 ? std::numeric_limits<lng>::min() - i : i; };
    auto mid = [&](double a, double b) {
        return std::bit_cast<double>(flip(std::midpoint(flip(std::bit_cast<lng>(a)), flip(std::bit_cast<lng>(b)))));};
    return search_detail::bisect(ok, ng, f, mid, itr, abs_tol, rel_tol);}

// T: O(itr); M: O(1)
// D: l <= r finite, f shaped as for ternSearch; R: a bracket meeting the minimizers, x its middle
template<typename F>
RealSearchResult ternSearchRealBracket(double l, double r, F f, int itr = 200,
                                      double abs_tol = 0, double rel_tol = 0) {
    search_detail::validate(l, r, itr, abs_tol, rel_tol); assert(l <= r); int used = 0;
    while (used < itr && !search_detail::done(l, r, abs_tol, rel_tol)) {
        double m1 = std::lerp(l, r, 1.0 / 3), m2 = std::lerp(l, r, 2.0 / 3);
        if (!(l < m1 && m1 < m2 && m2 < r)) { break; }
        if (f(m2) < f(m1)) { l = m1; }
        else { r = m2; }
        ++used;}
    return {l, r, std::midpoint(l, r), used, search_detail::done(l, r, abs_tol, rel_tol)};}

// T: O(itr); M: O(1)
// D: as ternSearchRealBracket; R: as there, at most itr + 1 calls of f
template<typename F>
RealSearchResult goldenSearchRealBracket(double l, double r, F f, int itr = 100,
                                        double abs_tol = 0, double rel_tol = 0) {
    search_detail::validate(l, r, itr, abs_tol, rel_tol); assert(l <= r); int used = 0;
    constexpr double RATIO = 0.6180339887498948482;
    double m1 = std::lerp(l, r, 1 - RATIO), m2 = std::lerp(l, r, RATIO);
    if (itr && !search_detail::done(l, r, abs_tol, rel_tol) && l < m1 && m1 < m2 && m2 < r) {
        auto f1 = f(m1), f2 = f(m2);
        while (used < itr) {
            bool right = f2 < f1;
            if (right) { l = m1; m1 = m2; f1 = f2; m2 = std::lerp(m1, r, 1 - RATIO); }
            else { r = m2; m2 = m1; f2 = f1; m1 = std::lerp(m2, l, 1 - RATIO); }
            ++used;
            if (used == itr || search_detail::done(l, r, abs_tol, rel_tol)
                || !(l < m1 && m1 < m2 && m2 < r)) { break; }
            if (right) { f2 = f(m2); }
            else { f1 = f(m1); }}}
    return {l, r, std::midpoint(l, r), used, search_detail::done(l, r, abs_tol, rel_tol)};}

// T: O(itr); M: O(1)
// D: as ternSearchRealBracket, f real-valued; R: a bracket meeting the minimizers, x the best of at most itr + 1 probes
template<typename F>
RealSearchResult brentSearchRealBracket(double l, double r, F f, int itr = 100,
                                       double abs_tol = 0, double rel_tol = 0) {
    search_detail::validate(l, r, itr, abs_tol, rel_tol); assert(l <= r); int used = 0;
    double x = std::lerp(l, r, double(search_detail::CGOLD)), w = x, v = x;
    if (!itr || search_detail::done(l, r, abs_tol, rel_tol) || !(l < x && x < r)) {
        return {l, r, std::midpoint(l, r), 0, search_detail::done(l, r, abs_tol, rel_tol)};}
    auto fx = f(x), fw = fx, fv = fx;
    long double d = 0, e = 0;
    while (used < itr && !search_detail::done(l, r, abs_tol, rel_tol)) {
        long double xx = x, xm = 0.5L * l + 0.5L * r;
        long double tol1 = search_detail::step(xx, abs_tol, rel_tol);
        bool golden = true;
        if (abs(e) > tol1) {
            long double t = (xx - w) * (fx - fv), q = (xx - v) * (fx - fw), p = (xx - v) * q - (xx - w) * t;
            q = 2 * (q - t);
            if (q > 0) { p = -p; }
            else { q = -q; }
            long double last = std::exchange(e, d);
            if (abs(p) < abs(0.5L * q * last) && p > q * (l - xx) && p < q * (r - xx)) {
                d = p / q; golden = false;
                if (xx + d - l < 2 * tol1 || r - xx - d < 2 * tol1) { d = xm >= xx ? tol1 : -tol1; }}}
        if (golden) { e = xx >= xm ? l - xx : r - xx; d = search_detail::CGOLD * e; }
        double u = double(abs(d) >= tol1 ? xx + d : d >= 0 ? xx + tol1 : xx - tol1);
        if (!(l < u && u < r) || u == x) { break; }
        auto fu = f(u); ++used;
        if (fu <= fx) {
            if (u >= x) { l = x; }
            else { r = x; }
            v = w; fv = fw; w = x; fw = fx; x = u; fx = fu;}
        else {
            if (u < x) { l = u; }
            else { r = u; }
            if (fu <= fw || w == x) { v = w; fv = fw; w = u; fw = fu; }
            else if (fu <= fv || v == x || v == w) { v = u; fv = fu; }}}
    return {l, r, x, used, search_detail::done(l, r, abs_tol, rel_tol)};}

// T: O(itr); M: O(1)
// D: as brentSearchRealBracket, df = the derivative of f; R: as there, df called at every probe
template<typename F, typename D>
RealSearchResult brentSearchRealBracketDerivative(double l, double r, F f, D df, int itr = 100,
                                                  double abs_tol = 0, double rel_tol = 0) {
    search_detail::validate(l, r, itr, abs_tol, rel_tol); assert(l <= r); int used = 0;
    double x = std::lerp(l, r, double(search_detail::CGOLD)), w = x, v = x;
    if (!itr || search_detail::done(l, r, abs_tol, rel_tol) || !(l < x && x < r)) {
        return {l, r, std::midpoint(l, r), 0, search_detail::done(l, r, abs_tol, rel_tol)};}
    auto fx = f(x), fw = fx, fv = fx;
    auto dx = df(x), dw = dx, dv = dx;
    long double d = 0, e = 0;
    while (used < itr && !search_detail::done(l, r, abs_tol, rel_tol)) {
        long double xx = x, xm = 0.5L * l + 0.5L * r;
        long double tol1 = search_detail::step(xx, abs_tol, rel_tol);
        bool halve = true;
        if (abs(e) > tol1) {
            long double d1 = std::numeric_limits<long double>::infinity(), d2 = d1;
            if (dw != dx) { d1 = (w - xx) * dx / (dx - dw); }
            if (dv != dx) { d2 = (v - xx) * dx / (dx - dv); }
            bool ok1 = l < xx + d1 && xx + d1 < r && dx * d1 <= 0, ok2 = l < xx + d2 && xx + d2 < r && dx * d2 <= 0;
            long double last = std::exchange(e, d);
            if (ok1 || ok2) {
                long double s = ok1 && ok2 ? (abs(d1) < abs(d2) ? d1 : d2) : ok1 ? d1 : d2;
                if (abs(s) <= abs(0.5L * last)) {
                    d = s; halve = false;
                    if (xx + d - l < 2 * tol1 || r - xx - d < 2 * tol1) { d = xm >= xx ? tol1 : -tol1; }}}}
        if (halve) { e = dx >= 0 ? l - xx : r - xx; d = 0.5L * e; }
        double u = double(abs(d) >= tol1 ? xx + d : d >= 0 ? xx + tol1 : xx - tol1);
        bool back = !(l < u && u < r);
        if (back) { u = double(d >= 0 ? xx - tol1 : xx + tol1); }
        if (!(l < u && u < r) || u == x) { break; }
        auto fu = f(u); auto du = df(u); ++used;
        if (back ? fu < fx : fu <= fx) {
            if (u >= x) { l = x; }
            else { r = x; }
            v = w; fv = fw; dv = dw; w = x; fw = fx; dw = dx; x = u; fx = fu; dx = du;}
        else {
            if (u < x) { l = u; }
            else { r = u; }
            if (fu <= fw || w == x) { v = w; fv = fw; dv = dw; w = u; fw = fu; dw = du; }
            else if (fu < fv || v == x || v == w) { v = u; fv = fu; dv = du; }}}
    return {l, r, x, used, search_detail::done(l, r, abs_tol, rel_tol)};}
