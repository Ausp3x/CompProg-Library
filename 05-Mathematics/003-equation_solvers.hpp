#pragma once
#include "../01-Core/01-template.hpp"
#include "001-mod_arithmetic.hpp"

// T: O(1); M: O(1)
// R: the solutions of a * x + b * y = c, g = gcd(abs(a), abs(b))
struct DioSolution {
    // dimension = -1 for no solution, 1 for the line (x, y) + t * (dx, dy), 2 for every integer point
    int dimension = -1;
    lll x = 0, y = 0, dx = 0, dy = 0, g = 0;
    template<typename W = lll> friend ostream &operator<<(ostream &os, const DioSolution &s) requires requires(W v) { os << v; } {
        return os << s.dimension << ' ' << W(s.x) << ' ' << W(s.y) << ' ' << W(s.dx) << ' ' << W(s.dy) << ' ' << W(s.g);}
    template<typename O> friend void debugView(const DioSolution &s, O &out) {
        out("dimension", s.dimension); out("x", s.x); out("y", s.y); out("dx", s.dx); out("dy", s.dy); out("g", s.g);}
};
// T: O(log(2 + max(abs(a), abs(b)))); M: O(1)
// R: 0 <= x < abs(b / g) for b != 0, y = 0 for b = 0
inline DioSolution solveDioEq(lng a, lng b, lng c) {
    if (a == 0 && b == 0) { return {c == 0 ? 2 : -1}; }
    auto [g, x, y] = extendedGcd(a, b);
    if (c % g != 0) { return {-1, 0, 0, 0, 0, g}; }
    x *= c / g;
    if (b != 0) {
        lll m = b / g; if (m < 0) { m = -m; }
        x %= m; if (x < 0) { x += m; }
        y = (c - lll(a) * x) / b;}
    return {1, x, y, b / g, -lll(a) / g, g};}

// T: O(1); M: O(1)
// R: count solutions lie in the box, those of a line at t in [l, r)
struct DioBox {
    DioSolution solution;
    lll l = 0, r = 0;
    ulll count = 0;
    template<typename S = DioSolution, typename W = lll, typename U = ulll>
    friend ostream &operator<<(ostream &os, const DioBox &b) requires requires(S s, W v, U c) { os << s << v << c; } {
        return os << S(b.solution) << ' ' << W(b.l) << ' ' << W(b.r) << ' ' << U(b.count);}
    template<typename O> friend void debugView(const DioBox &b, O &out) {
        out("solution", b.solution); out("l", b.l); out("r", b.r); out("count", b.count);}
};
// T: as solveDioEq; M: O(1)
// D: xl <= xr, yl <= yr; R: the solutions in [xl, xr) * [yl, yr)
inline DioBox solveDioBox(lng a, lng b, lng c, lng xl, lng xr, lng yl, lng yr) {
    assert(xl <= xr && yl <= yr);
    DioBox box{solveDioEq(a, b, c)};
    if (box.solution.dimension < 0) { return box; }
    if (box.solution.dimension == 2) {
        box.count = ulll(lll(xr) - xl) * ulll(lll(yr) - yl); return box;}
    box.l = std::numeric_limits<lll>::min(); box.r = std::numeric_limits<lll>::max();
    auto restrict = [&](lll p, lll d, lng lo, lng hi) {
        if (d == 0) { return lo <= p && p < hi; }
        lll u = lll(lo) - p, v = lll(hi) - 1 - p;
        if (d < 0) { swap(u, v); }
        box.l = max(box.l, ceilDiv(u, d)); box.r = min(box.r, floorDiv(v, d) + 1);
        return box.l < box.r;};
    auto &s = box.solution;
    if (!restrict(s.x, s.dx, xl, xr) || !restrict(s.y, s.dy, yl, yr)) {
        box.l = box.r = 0; return box;}
    box.count = ulll(box.r - box.l); return box;}

// T: O(log(1 + m0)); M: O(1)
// D: m0 > 0; R: {x, m}, a * v = b mod m0 exactly for v = x + k * m, 0 <= x < m; N: {-1, -1}
inline pair<lng, lng> solveModEq(lng a, lng b, lng m0) {
    assert(m0 > 0);
    auto [g, x, y] = extendedGcd(a, m0);
    if (b % g != 0) { return {-1, -1}; }
    lng m = lng(m0 / g);
    return {modNorm(x * (b / g), m), m};}

// T: as solveDioEq; M: O(1)
// D: xl <= xr, yl <= yr; R: {true, x, y} of least p * x + q * y among the solutions in the box; N: {false, 0, 0}
inline tuple<bool, lng, lng> solveDioMinLinear(lng a, lng b, lng c, lng p, lng q, lng xl, lng xr, lng yl, lng yr) {
    auto box = solveDioBox(a, b, c, xl, xr, yl, yr);
    if (!box.count) { return {false, 0, 0}; }
    auto &s = box.solution;
    if (s.dimension == 2) { return {true, p < 0 ? xr - 1 : xl, q < 0 ? yr - 1 : yl}; }
    lll t = lll(p) * s.dx + lll(q) * s.dy < 0 ? box.r - 1 : box.l;
    return {true, lng(s.x + t * s.dx), lng(s.y + t * s.dy)};}

// T: O(k * m); M: O(m)
// D: k >= 1 coins a, m = min(a) >= 1, m * max(a) < 2^63; R: d[r] = the least sum of coins = r mod m; N: d[r] = -1
inline vector<lng> residueShortestPath(const vector<lng> &a) {
    assert(!a.empty());
    lng m = *std::min_element(a.begin(), a.end());
    assert(m >= 1 && lll(m) * *std::max_element(a.begin(), a.end()) <= std::numeric_limits<lng>::max());
    constexpr lng INF = std::numeric_limits<lng>::max();
    vector<lng> d(m, INF); d[0] = 0;
    for (lng b : a) {
        lng s = b % m, len = m / gcd(m, s);
        for (lng r = 0; s && r < m / len; ++r) { // guard
            lng u = r, best = r;
            for (lng i = 1; i < len; ++i) { u = u + s < m ? u + s : u + s - m; if (d[u] < d[best]) { best = u; } }
            if (d[best] == INF) { continue; }
            u = best;
            for (lng i = 1; i < len; ++i) {
                lng v = u + s < m ? u + s : u + s - m;
                d[v] = min(d[v], d[u] + b); u = v;}}}
    for (lng &x : d) { if (x == INF) { x = -1; } }
    return d;}

// T: O(k * m * log(1 + k * m)); M: O(k * m)
// D: k >= 1 coins a, m = min(a) >= 1, m * max(a) < 2^63; R: d[r] = the least sum of coins = r mod m; N: d[r] = -1
inline vector<lng> residueShortestPathDijkstra(const vector<lng> &a) {
    assert(!a.empty());
    lng m = *std::min_element(a.begin(), a.end());
    assert(m >= 1 && lll(m) * *std::max_element(a.begin(), a.end()) <= std::numeric_limits<lng>::max());
    vector<lng> d(m, -1); d[0] = 0;
    vector<char> done(m);
    priority_queue<pair<lng, lng>, vector<pair<lng, lng>>, std::greater<>> pq; pq.push({0, 0});
    while (!pq.empty()) {
        auto [du, u] = pq.top(); pq.pop();
        if (std::exchange(done[u], 1)) { continue; }
        for (lng b : a) {
            lng v = lng((ulng(u) + ulng(b)) % ulng(m)); // guard
            if (d[v] < 0 || du + b < d[v]) { d[v] = du + b; pq.push({d[v], v}); }}}
    return d;}

// T: O(m); M: O(1)
// D: d = residueShortestPath(a); R: the largest integer no coins sum to, -1 for m = 1; N: 2^63 - 1 when gcd(a) > 1
inline lng frobeniusNumber(const vector<lng> &d) {
    lng mx = 0;
    for (lng v : d) {
        if (v < 0) { return std::numeric_limits<lng>::max(); }
        mx = max(mx, v);}
    return mx - lng(d.size());}
// T: O(m); M: O(1)
// D: d = residueShortestPath(a); R: how many integers in [0, x] are sums of coins
inline ulng countRepresentable(const vector<lng> &d, lng x) {
    ulng res = 0; lng m = lng(d.size());
    for (lng v : d) { if (v >= 0 && v <= x) { res += ulng((x - v) / m) + 1; } }
    return res;}
// T: O(m); M: O(1)
// D: d = residueShortestPath(a); R: how many integers >= 0 are no sum of coins; N: 2^63 - 1 when gcd(a) > 1
inline lng countNonRepresentable(const vector<lng> &d) {
    lng res = 0, m = lng(d.size());
    for (lng v : d) {
        if (v < 0) { return std::numeric_limits<lng>::max(); }
        res += v / m;}
    return res;}

// T: O(log(1 + max(a, b))); M: O(1)
// D: a, b >= 1; R: the largest integer no coins a, b sum to, -1 for min(a, b) = 1; N: 2^127 - 1 when gcd(a, b) > 1
inline lll frobeniusNumberSylvester(lng a, lng b) {
    assert(a >= 1 && b >= 1);
    return gcd(a, b) > 1 ? std::numeric_limits<lll>::max() : lll(a) * b - a - b;}
// T: O(log(1 + max(a, b))); M: O(1)
// D: a, b >= 1; R: how many integers >= 0 are no sum of coins a, b; N: 2^127 - 1 when gcd(a, b) > 1
inline lll countNonRepresentableSylvester(lng a, lng b) {
    assert(a >= 1 && b >= 1);
    return gcd(a, b) > 1 ? std::numeric_limits<lll>::max() : lll(a - 1) * (b - 1) / 2;}
