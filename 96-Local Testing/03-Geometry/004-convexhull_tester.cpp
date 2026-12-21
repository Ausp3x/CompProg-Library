#include "../../03-Geometry/004-convexhull.hpp"
#include "../../03-Geometry/004-convexhull_lite.hpp"

static ulng seed = 20260927;
static std::mt19937_64 rng;
static vector<point> input, expected, actual;
static string phase;
static const char *impl = "header";
static int checks = 0;
void dump(const char *name, const vector<point> &p) {
    std::cerr << name << '='; for (auto q : p) { std::cerr << '(' << q.x << ',' << q.y << ')'; } std::cerr << ' ';}
void require(bool ok, const char *what) {
    ++checks; if (ok) { return; }
    std::cerr << "FAIL seed=" << seed << " impl=" << impl << " phase=" << phase << " operation=" << what << ' ';
    dump("input", input); dump("expected", expected); dump("actual", actual); std::cerr << '\n'; std::exit(1);}
lll det(point a, point b, point c) { return (lll(b.x) - a.x) * (lll(c.y) - a.y) - (lll(b.y) - a.y) * (lll(c.x) - a.x); }
lll square(point a, point b) { lll x = lll(a.x) - b.x, y = lll(a.y) - b.y; return x * x + y * y; }
// Independent Jarvis march chooses a supporting edge among ALL remaining points
// at each step, then inserts points on that edge for the retained policy.
vector<point> oracle(vector<point> p, bool retain) {
    sort(p.begin(), p.end()); p.erase(unique(p.begin(), p.end()), p.end());
    int n = int(p.size()); if (n <= 2) { return p; }
    bool line = true; for (point q : p) { line &= det(p[0], p[1], q) == 0; }
    if (line) { return retain ? p : vector<point>{p.front(), p.back()}; }
    vector<point> hull; point a = p[0];
    do {
        point b = p[0] == a ? p[1] : p[0];
        for (point c : p) {
            lll d = det(a, b, c);
            if (d < 0 || (d == 0 && square(a, b) < square(a, c))) { b = c; }}
        if (retain) {
            vector<point> edge;
            for (point c : p) {
                if (!det(a, b, c) && min(a.x, b.x) <= c.x && c.x <= max(a.x, b.x) && min(a.y, b.y) <= c.y && c.y <= max(a.y, b.y) && c != b) {
                    edge.push_back(c);}}
            sort(edge.begin(), edge.end(), [a](point b, point c) { return square(a, b) < square(a, c); });
            hull.insert(hull.end(), edge.begin(), edge.end());}
        else { hull.push_back(a); }
        a = b;} while (a != p[0]);
    return hull;}
// The oracle's CCW cycle from the lexicographic minimum is the lower chain up to the maximum (a vertical right edge
// included), the rest closed and reversed the upper chain (a vertical left edge included); collinear input: both whole.
pair<vector<point>, vector<point>> chains(const vector<point> &p, bool retain) {
    vector<point> c = oracle(p, retain);
    bool line = true; for (point q : p) { line &= det(c.front(), c.back(), q) == 0; }
    if (line) { return {c, c}; }
    int m = int(std::max_element(c.begin(), c.end()) - c.begin());
    vector<point> lower(c.begin(), c.begin() + m + 1), upper(c.begin() + m, c.end());
    upper.push_back(c[0]); reverse(upper.begin(), upper.end());
    return {lower, upper};}
// The implementations under test, one interface: the header's operations, and their Lite forms on points widened to
// PLite<Wide<T>> as the header computes, each result converted back and required equal to the header's.
struct Full {
    static constexpr const char *NAME = "header";
    static auto convexHullOf(const auto &p, auto... keep) { return convexHull(p, keep...); }
    static auto convexHullApproxOf(const auto &p, auto... keep) { return convexHullApprox(p, keep...); }
    static auto convexHullSortedOf(const auto &p, auto... keep) { return convexHullSorted(p, keep...); }
    static auto convexHullIndicesOf(const auto &p, auto... keep) { return convexHullIndices(p, keep...); }
    static auto convexHullGrahamOf(const auto &p, auto... keep) { return convexHullGraham(p, keep...); }
    static auto convexHullMelkmanOf(const auto &p) { return convexHullMelkman(p); }
    static auto convexHullJarvisOf(const auto &p, auto... keep) { return convexHullJarvis(p, keep...); }
    static auto lowerHullOf(const auto &p, auto... keep) { return lowerHull(p, keep...); }
    static auto upperHullOf(const auto &p, auto... keep) { return upperHull(p, keep...); }
    static auto lowerHullSortedOf(const auto &p, auto... keep) { return lowerHullSorted(p, keep...); }
    static auto upperHullSortedOf(const auto &p, auto... keep) { return upperHullSorted(p, keep...); }
    static auto lowerHullIndicesOf(const auto &p, auto... keep) { return lowerHullIndices(p, keep...); }
    static auto upperHullIndicesOf(const auto &p, auto... keep) { return upperHullIndices(p, keep...); }
};
template<typename T> auto lite(const vector<Point2<T>> &p) {
    using W = geometry_detail::Wide<T>; vector<PLite<W>> res;
    for (auto q : p) { res.push_back({W(q.x), W(q.y)}); }
    return res;}
template<typename T, typename W> vector<Point2<T>> unlite(const vector<PLite<W>> &h) {
    vector<Point2<T>> res;
    for (auto q : h) { res.push_back({T(q.x), T(q.y)}); }
    return res;}
struct Lite {
    static constexpr const char *NAME = "Lite";
    template<typename X> static X same(X got, const X &want, const char *what) {
        if constexpr (std::is_same_v<X, vector<point>>) { if (got != want) { expected = want; actual = got; } }
        require(got == want, what);
        return got;}
    template<typename T> static vector<Point2<T>> convexHullOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(convexHullLite(lite(p), keep...)), convexHull(p, keep...), "convexHullLite equals convexHull");}
    template<typename T> static vector<Point2<T>> convexHullApproxOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(convexHullApproxLite(lite(p), keep...)), convexHullApprox(p, keep...), "convexHullApproxLite equals convexHullApprox");}
    template<typename T> static vector<Point2<T>> convexHullSortedOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(convexHullSortedLite(lite(p), keep...)), convexHullSorted(p, keep...), "convexHullSortedLite equals convexHullSorted");}
    template<typename T> static vector<int> convexHullIndicesOf(const vector<Point2<T>> &p, auto... keep) {
        return same(convexHullIndicesLite(lite(p), keep...), convexHullIndices(p, keep...), "convexHullIndicesLite equals convexHullIndices");}
    template<typename T> static vector<Point2<T>> convexHullGrahamOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(convexHullGrahamLite(lite(p), keep...)), convexHullGraham(p, keep...), "convexHullGrahamLite equals convexHullGraham");}
    template<typename T> static vector<Point2<T>> convexHullMelkmanOf(const vector<Point2<T>> &p) {
        return same(unlite<T>(convexHullMelkmanLite(lite(p))), convexHullMelkman(p), "convexHullMelkmanLite equals convexHullMelkman");}
    template<typename T> static vector<Point2<T>> convexHullJarvisOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(convexHullJarvisLite(lite(p), keep...)), convexHullJarvis(p, keep...), "convexHullJarvisLite equals convexHullJarvis");}
    template<typename T> static vector<Point2<T>> lowerHullOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(lowerHullLite(lite(p), keep...)), lowerHull(p, keep...), "lowerHullLite equals lowerHull");}
    template<typename T> static vector<Point2<T>> upperHullOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(upperHullLite(lite(p), keep...)), upperHull(p, keep...), "upperHullLite equals upperHull");}
    template<typename T> static vector<Point2<T>> lowerHullSortedOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(lowerHullSortedLite(lite(p), keep...)), lowerHullSorted(p, keep...), "lowerHullSortedLite equals lowerHullSorted");}
    template<typename T> static vector<Point2<T>> upperHullSortedOf(const vector<Point2<T>> &p, auto... keep) {
        return same(unlite<T>(upperHullSortedLite(lite(p), keep...)), upperHullSorted(p, keep...), "upperHullSortedLite equals upperHullSorted");}
    template<typename T> static vector<int> lowerHullIndicesOf(const vector<Point2<T>> &p, auto... keep) {
        return same(lowerHullIndicesLite(lite(p), keep...), lowerHullIndices(p, keep...), "lowerHullIndicesLite equals lowerHullIndices");}
    template<typename T> static vector<int> upperHullIndicesOf(const vector<Point2<T>> &p, auto... keep) {
        return same(upperHullIndicesLite(lite(p), keep...), upperHullIndices(p, keep...), "upperHullIndicesLite equals upperHullIndices");}
};
template<typename I> void checkMelkman(const vector<point> &q, const vector<point> &want) {
    input = q; expected = want; actual = I::convexHullMelkmanOf(q);
    require(actual == expected, "Melkman"); require(q == input, "Melkman input unchanged");}
// Strict and retained oracle hulls; the strict one drops the retained cycle's vertices interior to an edge, or keeps
// the ends of a collinear one.
pair<vector<point>, vector<point>> hulls(const vector<point> &q) {
    vector<point> c = oracle(q, true), s; int n = int(c.size());
    bool line = true; for (point x : c) { line &= det(c.front(), c.back(), x) == 0; }
    for (int i = 0; i < n; ++i) {
        if (line ? i == 0 || i == n - 1 : det(c[(i + n - 1) % n], c[i], c[(i + 1) % n]) != 0) { s.push_back(c[i]); }}
    return {s, c};}
template<typename I> void checkMelkman(const vector<point> &q) { checkMelkman<I>(q, hulls(q).first); }
// A simple polyline or ring (then also rotated), its reversal, a contiguous piece and a copy with repeated neighbours;
// all but the piece share the point set and so its hulls.
template<typename I> void melkman(vector<point> p, bool ring) {
    auto h = hulls(p).first;
    for (int turn = 0; turn < 2; ++turn) {
        checkMelkman<I>(p, h);
        int n = int(p.size());
        if (n) {
            if (ring) { std::rotate(p.begin(), p.begin() + int(rng() % ulng(n)), p.end()); checkMelkman<I>(p, h); }
            int l = int(rng() % ulng(n)), r = l + 1 + int(rng() % ulng(n - l));
            checkMelkman<I>(vector<point>(p.begin() + l, p.begin() + r));
            vector<point> s; for (point q : p) { s.push_back(q); if (rng() % 4 == 0) { s.push_back(q); }}
            checkMelkman<I>(s, h);}
        reverse(p.begin(), p.end());}}
// Indices must name the expected points in order, each the first occurrence of its point.
void verifyIndices(const vector<point> &p, const vector<int> &id, const char *what) {
    actual.clear();
    for (int i : id) {
        require(0 <= i && i < int(p.size()), "hull index in range");
        actual.push_back(p[i]);
        require(std::find(p.begin(), p.end(), p[i]) - p.begin() == i, "hull index is first duplicate");}
    require(actual == expected, what);}
template<typename I> void verify(const vector<point> &p) {
    const vector<point> before = p;
    auto sorted = p; sort(sorted.begin(), sorted.end());
    for (bool retain : {false, true}) {
        input = p; expected = oracle(p, retain);
        actual = I::convexHullOf(p, retain); require(actual == expected, retain ? "Andrew retain" : "Andrew strict");
        actual = I::convexHullGrahamOf(p, retain); require(actual == expected, retain ? "Graham retain" : "Graham strict");
        actual = I::convexHullSortedOf(sorted, retain); require(actual == expected, retain ? "Sorted retain" : "Sorted strict");
        actual = I::convexHullJarvisOf(p, retain); require(actual == expected, retain ? "Jarvis retain" : "Jarvis strict");
        verifyIndices(p, I::convexHullIndicesOf(p, retain), retain ? "indices retain" : "indices strict");
        if (!actual.empty()) { require(actual.front() == *std::min_element(p.begin(), p.end()), "canonical minimum"); }
        auto copy = actual; sort(copy.begin(), copy.end()); require(std::adjacent_find(copy.begin(), copy.end()) == copy.end(), "duplicates removed");
        if (actual.size() >= 3 && det(actual[0], actual[1], actual.back()) != 0) {
            lll area = 0; for (int i = 0; i < int(actual.size()); ++i) {
                point a = actual[i], b = actual[(i + 1) % actual.size()]; area += lll(a.x) * b.y - lll(a.y) * b.x;
                for (point q : p) { require(det(a, b, q) >= 0, "supporting CCW edge"); }}
            require(area > 0, "positive orientation");}
        auto [lower, upper] = chains(p, retain);
        expected = lower; actual = I::lowerHullOf(p, retain); require(actual == expected, retain ? "lowerHull retain" : "lowerHull strict");
        expected = upper; actual = I::upperHullOf(p, retain); require(actual == expected, retain ? "upperHull retain" : "upperHull strict");
        actual = I::lowerHullSortedOf(sorted, retain); require(actual == lower, retain ? "lowerHullSorted retain" : "lowerHullSorted strict");
        if (!retain) { require(I::lowerHullSortedOf(sorted) == lower && I::upperHullSortedOf(sorted) == upper, "Sorted chains default policy"); }
        actual = I::upperHullSortedOf(sorted, retain); require(actual == upper, retain ? "upperHullSorted retain" : "upperHullSorted strict");
        expected = lower; verifyIndices(p, I::lowerHullIndicesOf(p, retain), retain ? "lowerHullIndices retain" : "lowerHullIndices strict");
        expected = upper; verifyIndices(p, I::upperHullIndicesOf(p, retain), retain ? "upperHullIndices retain" : "upperHullIndices strict");
        if (!retain) { require(I::lowerHullIndicesOf(p) == I::lowerHullIndicesOf(p, false) && I::upperHullIndicesOf(p) == I::upperHullIndicesOf(p, false), "chain indices default policy"); }}
    // A lexicographically sorted sequence is a simple polyline; the retained hull is a simple ring unless collinear.
    melkman<I>(sorted, false);
    auto ring = oracle(p, true);
    melkman<I>(ring, ring.size() >= 3 && det(ring[0], ring[1], ring.back()) != 0);
    input = p; require(p == before, "callers' inputs unchanged");}
// One of the eight lattice symmetries, which keep a polyline simple, then a translation within [-c, c].
vector<point> moved(vector<point> p, lng c) {
    int s = int(rng() % 8); lng dx = lng(rng() % ulng(2 * c + 1)) - c, dy = lng(rng() % ulng(2 * c + 1)) - c;
    for (auto &q : p) {
        point r = s & 1 ? point{q.y, q.x} : q;
        if (s & 2) { r.x = -r.x; }
        if (s & 4) { r.y = -r.y; }
        q = {r.x + dx, r.y + dy};}
    return p;}
// x never decreases and a vertical run never reverses, so the polyline is simple; steps repeat for straight runs,
// always over a random collinear prefix.
vector<point> monotone(int n) {
    vector<point> p{{0, 0}};
    lng dx = lng(rng() % 3), dy = dx ? lng(rng() % 5) - 2 : 1;
    int prefix = int(rng() % 6);
    while (int(p.size()) < n) {
        if (int(p.size()) > prefix && rng() % 3) {
            lng ex = lng(rng() % 3);
            dy = ex ? lng(rng() % 5) - 2 : (dx == 0 ? (dy > 0 ? 1 : -1) : (rng() % 2 ? 1 : -1)) * lng(1 + rng() % 2);
            dx = ex;}
        p.push_back({p.back().x + dx, p.back().y + dy});}
    return p;}
// Distinct lattice points sorted by exact angle about the origin, ties outward; the four axis points keep every
// angular gap below pi, so each edge stays in its open wedge and the ring is simple (star-shaped).
vector<point> star(lng r, int n) {
    lng a = 1 + lng(rng() % ulng(r));
    set<pair<lng, lng>> s{{a, 0}, {0, a}, {-a, 0}, {0, -a}};
    for (int k = 0; k < n; ++k) {
        lng x = lng(rng() % ulng(2 * r + 1)) - r, y = lng(rng() % ulng(2 * r + 1)) - r;
        if (x || y) { s.insert({x, y}); }}
    vector<point> p; for (auto [x, y] : s) { p.push_back({x, y}); }
    auto low = [](point q) { return q.y < 0 || (q.y == 0 && q.x < 0); };
    sort(p.begin(), p.end(), [&](point u, point v) {
        if (low(u) != low(v)) { return low(v); }
        lll c = det(point{}, u, v); return c ? c > 0 : square(point{}, u) < square(point{}, v);});
    return p;}
// Unit lattice steps that never revisit a point (a self-avoiding walk, hence simple), straight with probability 3/4.
vector<point> walk(int n) {
    const int ex[4] = {1, 0, -1, 0}, ey[4] = {0, 1, 0, -1}, order[4] = {0, 1, 3, 2};
    vector<point> p{{0, 0}}; set<pair<lng, lng>> seen{{0, 0}}; int d = int(rng() % 4);
    while (int(p.size()) < n) {
        if (rng() % 4 == 0) { d = (d + (rng() % 2 ? 1 : 3)) % 4; }
        int k = 0;
        for (; k < 4; ++k) {
            int e = (d + order[k]) % 4; point q{p.back().x + ex[e], p.back().y + ey[e]};
            if (seen.insert({q.x, q.y}).second) { p.push_back(q); d = e; break; }}
        if (k == 4) { break; }}
    return p;}
// Drops random vertices interior to straight runs of a polyline without reversals; its point set is unchanged.
vector<point> thin(const vector<point> &p) {
    vector<point> q;
    for (int i = 0; i < int(p.size()); ++i) {
        if (i == 0 || i + 1 == int(p.size()) || det(p[i - 1], p[i], p[i + 1]) || rng() % 2) { q.push_back(p[i]); }}
    return q;}
// x-monotone ring: lower chain left to right, then the upper chain back, strictly above it between the ends; an end
// whose chains differ is a vertical edge; flat chains trace a rectangle through every lattice point of its boundary.
vector<point> mountain(int m, lng h) {
    vector<point> lo, hi; bool flat = rng() % 4 == 0; lng x = 0;
    lng a0 = lng(rng() % ulng(h)), b0 = a0 + 1 + lng(rng() % ulng(h));
    for (int k = 0; k <= m; ++k, x += flat ? 1 : 1 + lng(rng() % 2)) {
        lng a = flat ? a0 : lng(rng() % ulng(h)), b = flat ? b0 : a + 1 + lng(rng() % ulng(h));
        if ((k == 0 || k == m) && rng() % 2) { b = a; }
        lo.push_back({x, a}); hi.push_back({x, b});}
    vector<point> p = lo;
    for (int k = m; k >= 0; --k) { if (hi[k] != lo[k]) { p.push_back(hi[k]); }}
    return p;}
// Square spiral of unit steps with run lengths 1, 1, 2, 2, ...: self-avoiding.
vector<point> spiral(int n) {
    const int ex[4] = {1, 0, -1, 0}, ey[4] = {0, 1, 0, -1};
    vector<point> p{{0, 0}};
    for (int run = 1, d = 0; int(p.size()) < n; ++d) {
        for (int k = 0; k < run && int(p.size()) < n; ++k) { p.push_back({p.back().x + ex[d % 4], p.back().y + ey[d % 4]}); }
        if (d % 2) { ++run; }}
    return p;}
// Every lattice point of the boundary of [0, w] x [0, h], CCW from the origin.
vector<point> rectangle(lng w, lng h) {
    vector<point> p;
    for (lng x = 0; x < w; ++x) { p.push_back({x, 0}); }
    for (lng y = 0; y < h; ++y) { p.push_back({w, y}); }
    for (lng x = w; x > 0; --x) { p.push_back({x, h}); }
    for (lng y = h; y > 0; --y) { p.push_back({0, y}); }
    return p;}
// Scaled strictly convex lattice polygon v, CCW from its lexicographic minimum v0; after v_j the ring takes lattice points
// of edge j, or (2 <= j < m - 1) dents along diagonal v_j v0 and leaves inside triangle v0 v_j v_{j+1}: simple.
vector<point> fan(int n, lng r) {
    vector<point> s;
    for (int k = 0; k < n; ++k) { s.push_back({lng(rng() % ulng(2 * r + 1)) - r, lng(rng() % ulng(2 * r + 1)) - r}); }
    vector<point> v = oracle(s, false), p;
    if (v.size() < 3) { return v; }
    lng f = 2 + lng(rng() % 3); int m = int(v.size());
    for (auto &q : v) { q = {q.x * f, q.y * f}; }
    for (int j = 0; j < m; ++j) {
        point a = v[j], c = 2 <= j && j < m - 1 && rng() % 2 ? v[0] : v[(j + 1) % m];
        lng g = gcd(abs(c.x - a.x), abs(c.y - a.y));
        p.push_back(a);
        for (lng k = 1; k < g; ++k) {
            if (rng() % 2) { p.push_back({a.x + (c.x - a.x) / g * k, a.y + (c.y - a.y) / g * k}); }}}
    return p;}
// convexHullApprox on q scaled by 2^e into T (every coordinate, difference and orientation exact in long double), zeros
// randomly negated, against the Jarvis oracle on q scaled the same way; the result maps back to lattice points exactly.
template<typename I, typename T> void approxCase(const vector<point> &q, int e) {
    vector<Point2<T>> f;
    auto to = [e](lng v) { T x = std::ldexp(T(v), e); return x == 0 && rng() % 2 ? -x : x; };
    for (point a : q) { f.push_back({to(a.x), to(a.y)}); }
    const auto before = f;
    for (bool retain : {false, true}) {
        input = q; expected = oracle(q, retain); actual.clear();
        auto h = I::convexHullApproxOf(f, retain);
        for (auto a : h) { actual.push_back({std::llround(std::ldexp(a.x, -e)), std::llround(std::ldexp(a.y, -e))}); }
        require(actual == expected, retain ? "convexHullApprox retain" : "convexHullApprox strict");
        vector<Point2<T>> want;
        for (point a : expected) { want.push_back({std::ldexp(T(a.x), e), std::ldexp(T(a.y), e)}); }
        require(h == want, "convexHullApprox floating values");
        if (!retain) { require(I::convexHullApproxOf(f) == h, "convexHullApprox default policy"); }}
    require(f == before, "convexHullApprox input unchanged");}
void exact(const vector<point> &got, const vector<point> &want, const char *what) { actual = got; expected = want; require(actual == expected, what); }
vector<point> pick(const vector<point> &p, const vector<int> &id) { vector<point> q; for (int i : id) { q.push_back(p.at(i)); } return q; }
// Every phase below for one implementation, from the same seed.
template<typename I> void suite(const string &mode) {
    impl = I::NAME;
    rng.seed(seed);
    phase = "regressions";
    for (const vector<point> &p : vector<vector<point>>{
        {}, {{0, 0}}, {{0, 0}, {0, 0}}, {{3, 4}, {0, 0}}, {{0, -3}, {0, 2}, {0, 1}, {0, -3}},
        {{-2, 2}, {0, 0}, {1, -1}, {-1, 1}}, {{0, 0}, {1, -2}, {1, 2}, {2, 0}, {1, 0}},
        {{0, 0}, {1, 0}, {2, 0}, {2, 1}, {2, 2}, {1, 2}, {0, 2}, {0, 1}, {1, 1}},
        {{-1000000000, -1000000000}, {1000000000, -1000000000}, {1000000000, 1000000000}, {-1000000000, 1000000000}, {0, 0}}}) { verify<I>(p); }
    phase = "chain conventions";
    input = {{2, 2}, {0, 0}, {0, 2}, {2, 0}, {1, 0}, {0, 1}, {2, 1}, {1, 2}, {1, 1}, {0, 0}};
    exact(I::lowerHullOf(input), {{0, 0}, {2, 0}, {2, 2}}, "lowerHull square, vertical right edge lower");
    exact(I::lowerHullOf(input, true), {{0, 0}, {1, 0}, {2, 0}, {2, 1}, {2, 2}}, "lowerHull square retain");
    exact(I::upperHullOf(input), {{0, 0}, {0, 2}, {2, 2}}, "upperHull square, vertical left edge upper");
    exact(I::upperHullOf(input, true), {{0, 0}, {0, 1}, {0, 2}, {1, 2}, {2, 2}}, "upperHull square retain");
    input = {{0, 5}, {0, -1}, {0, 2}, {0, -1}};
    for (bool retain : {false, true}) {
        vector<point> want = retain ? vector<point>{{0, -1}, {0, 2}, {0, 5}} : vector<point>{{0, -1}, {0, 5}};
        exact(I::lowerHullOf(input, retain), want, "lowerHull vertical segment"); exact(I::upperHullOf(input, retain), want, "upperHull vertical segment");}
    input = {{2, 0}, {0, 0}, {2, 3}, {2, 0}};
    exact(I::lowerHullOf(input), {{0, 0}, {2, 0}, {2, 3}}, "lowerHull vertical right edge"); exact(I::upperHullOf(input), {{0, 0}, {2, 3}}, "upperHull vertical right edge");
    input = {{2, 1}, {0, 3}, {0, 0}};
    exact(I::lowerHullOf(input), {{0, 0}, {2, 1}}, "lowerHull vertical left edge"); exact(I::upperHullOf(input), {{0, 0}, {0, 3}, {2, 1}}, "upperHull vertical left edge");
    input = {{3, 3}, {3, 3}};
    exact(I::lowerHullOf(input), {{3, 3}}, "lowerHull one distinct point"); exact(I::upperHullOf(input, true), {{3, 3}}, "upperHull one distinct point");
    input.clear(); exact(I::lowerHullOf(input), {}, "lowerHull empty"); exact(I::upperHullOf(input), {}, "upperHull empty");
    phase = "Melkman hand cases";
    exact(I::convexHullMelkmanOf(vector<point>{{1, 0}, {0, 0}}), {{0, 0}, {1, 0}}, "Melkman descending segment");
    exact(I::convexHullMelkmanOf(vector<point>{{2, 2}, {1, 1}, {1, 1}, {0, 0}}), {{0, 0}, {2, 2}}, "Melkman descending collinear");
    exact(I::convexHullMelkmanOf(vector<point>{{0, 3}, {0, 1}}), {{0, 1}, {0, 3}}, "Melkman descending vertical");
    for (auto [p, want] : vector<pair<vector<point>, vector<point>>>{
        {{}, {}}, {{{1, 1}}, {{1, 1}}}, {{{1, 1}, {1, 1}}, {{1, 1}}}, {{{3, 3}, {1, 1}, {1, 1}, {-2, -2}}, {{-2, -2}, {3, 3}}},
        {{{2, 0}, {1, 0}, {0, 0}, {0, 1}}, {{0, 0}, {2, 0}, {0, 1}}}, {{{0, 0}, {1, 0}, {1, 0}, {2, 0}, {2, -1}}, {{0, 0}, {2, -1}, {2, 0}}},
        {{{0, 0}, {0, 0}, {1, 0}, {2, 0}, {2, 1}, {1, 1}, {1, 2}, {0, 2}}, {{0, 0}, {2, 0}, {2, 1}, {1, 2}, {0, 2}}},
        {{{1, 0}, {0, 0}, {0, 1}, {0, 2}, {1, 2}, {2, 2}, {2, 1}, {2, 0}}, {{0, 0}, {2, 0}, {2, 2}, {0, 2}}},
        {{{2, 1}, {2, 2}, {1, 2}, {0, 2}, {0, 1}, {0, 0}, {1, 0}, {2, 0}}, {{0, 0}, {2, 0}, {2, 2}, {0, 2}}},
        {{{1, 1}, {3, 1}, {3, 3}, {2, 2}, {1, 3}}, {{1, 1}, {3, 1}, {3, 3}, {1, 3}}}}) {
        checkMelkman<I>(p, want); checkMelkman<I>(p);}
    for (auto [p, want] : vector<pair<vector<point>, vector<point>>>{
        {{{3, 3}, {1, 1}}, {{1, 1}, {3, 3}}}, {{{0, 4}, {0, 4}, {0, 2}, {0, 0}, {0, 0}}, {{0, 0}, {0, 4}}},
        {{{0, 0}, {3, 0}, {6, 0}, {6, 3}, {4, 2}, {2, 1}, {3, 6}, {2, 6}, {0, 6}, {0, 3}}, {{0, 0}, {6, 0}, {6, 3}, {3, 6}, {0, 6}}},
        {{{0, 0}, {4, 0}, {4, 2}, {2, 1}, {4, 4}, {2, 2}, {1, 1}, {0, 4}}, {{0, 0}, {4, 0}, {4, 4}, {0, 4}}}}) {
        checkMelkman<I>(p, want); checkMelkman<I>(p);}
    phase = "all 3x3 subsets";
    int masks = mode == "quick" ? 64 : 512;
    for (int mask = 0; mask < masks; ++mask) {
        vector<point> p;
        for (int k = 0; k < 9; ++k) { if (mask >> k & 1) { p.push_back({k % 3 - 1, k / 3 - 1}); }}
        if (!p.empty() && mask % 3 == 0) { p.push_back(p[0]); }
        std::shuffle(p.begin(), p.end(), rng); verify<I>(p);}
    phase = "random grid and extremes";
    int rounds = mode == "quick" ? 25 : mode == "full" ? 1000 : 8000;
    for (int t = 0; t < rounds; ++t) {
        vector<point> p; int n = int(rng() % 45); lng c = t % 3 ? 12 : 1000000000;
        for (int k = 0; k < n; ++k) { p.push_back({lng(rng() % (2 * c + 1)) - c, lng(rng() % (2 * c + 1)) - c}); }
        verify<I>(p); std::shuffle(p.begin(), p.end(), rng); verify<I>(p);
        for (auto &q : p) { q = {-q.y, q.x}; } verify<I>(p);}
    phase = "duplicate-heavy and collinear multisets";
    for (int t = 0; t < rounds / 2; ++t) {
        vector<point> p; int n = int(rng() % 60); lng c = 1 + t % 2, dx = lng(rng() % 5) - 2, dy = lng(rng() % 5) - 2;
        for (int k = 0; k < n; ++k) {
            lng s = lng(rng() % 7) - 3;
            p.push_back(t % 3 ? point{lng(rng() % (2 * c + 1)) - c, lng(rng() % (2 * c + 1)) - c} : point{s * dx, s * dy});}
        verify<I>(p);}
    phase = "simple polylines and rings";
    int shapes = mode == "quick" ? 25 : mode == "full" ? 1500 : 10000;
    for (int t = 0; t < shapes; ++t) {
        lng c = t % 5 ? 3 : 100000000;
        melkman<I>(moved(monotone(1 + int(rng() % 40)), c), false);
        melkman<I>(moved(star(1 + lng(rng() % 6), int(rng() % 30)), c), true);
        auto w = walk(1 + int(rng() % 60)); if (rng() % 2) { w = thin(w); }
        melkman<I>(moved(w, c), w.size() >= 4 && square(w.front(), w.back()) == 1);
        auto m = mountain(1 + int(rng() % 15), lng(1) << rng() % 4); melkman<I>(moved(m, c), m.size() >= 3);
        if (t % 2) { melkman<I>(moved(rectangle(1 + lng(rng() % 6), 1 + lng(rng() % 6)), c), true); continue; }
        // A translation keeps v0 the lexicographic minimum; the other symmetries generally do not.
        auto f = fan(3 + int(rng() % 20), 1 + lng(rng() % 5));
        for (auto &q : f) { q = {q.x + c, q.y - c}; }
        melkman<I>(t % 4 == 2 ? moved(f, c) : f, f.size() >= 3);}
    phase = "int coordinates";
    vector<Point2<int>> p{{0, 0}, {2, 0}, {0, 2}, {1, 1}, {0, 0}}, sorted = p;
    vector<Point2<int>> h{{0, 0}, {2, 0}, {0, 2}};
    sort(sorted.begin(), sorted.end());
    require(I::convexHullOf(p) == h && I::convexHullGrahamOf(p) == h && I::convexHullSortedOf(sorted) == h && I::convexHullJarvisOf(p) == h, "32-bit coordinates");
    require(I::convexHullMelkmanOf(vector<Point2<int>>{{0, 0}, {2, 0}, {1, 1}, {0, 2}}) == h, "32-bit Melkman");
    require(I::lowerHullIndicesOf(p) == vector<int>{0, 1} && I::lowerHullIndicesOf(p, true) == vector<int>{0, 1}, "32-bit lowerHullIndices");
    require(I::upperHullIndicesOf(p) == vector<int>{0, 2, 1} && I::upperHullIndicesOf(p, true) == vector<int>{0, 2, 3, 1}, "32-bit upperHullIndices");
    require(I::lowerHullIndicesOf(vector<point>{}).empty() && I::upperHullIndicesOf(vector<point>{}, true).empty(), "chain indices empty input");
    require(I::lowerHullIndicesOf(vector<point>{{5, 5}, {1, 1}, {5, 5}, {1, 1}}) == vector<int>{1, 0} && I::upperHullIndicesOf(vector<point>{{5, 5}, {1, 1}, {5, 5}}, true) == vector<int>{1, 0}, "duplicate segment chain indices");
    require(I::lowerHullOf(p) == vector<Point2<int>>{{0, 0}, {2, 0}} && I::upperHullOf(p) == vector<Point2<int>>{{0, 0}, {0, 2}, {2, 0}}, "32-bit chains");
    require(I::convexHullIndicesOf(p) == vector<int>{0, 1, 2} && I::convexHullIndicesOf(vector<point>{}).empty(), "32-bit indices and empty input");
    require(I::convexHullIndicesOf(vector<point>{{5, 5}, {1, 1}, {5, 5}, {1, 1}}) == vector<int>{1, 0}, "duplicate segment indices");
    phase = "floating convexHullApprox";
    for (const vector<point> &p : vector<vector<point>>{
        {}, {{0, 0}}, {{0, 0}, {0, 0}, {0, 0}}, {{3, 4}, {0, 0}, {3, 4}}, {{0, -3}, {0, 2}, {0, 1}, {0, -3}}, {{-2, 2}, {0, 0}, {1, -1}, {-1, 1}},
        {{0, 0}, {1, 0}, {2, 0}, {2, 1}, {2, 2}, {1, 2}, {0, 2}, {0, 1}, {1, 1}, {0, 0}}, {{0, 0}, {0, 1}, {1, 0}, {0, 0}, {1, 0}}}) {
        for (int e : {0, -3, -60, 40}) { approxCase<I, double>(p, e); approxCase<I, float>(p, e); approxCase<I, long double>(p, e); }}
    input.clear(); expected = {{0, 0}, {1, 0}, {0, 1}};
    for (auto h : {I::convexHullApproxOf(vector<dpoint>{{-0.L, 0}, {0, -0.L}, {1, 0}, {0, 1}, {-0.L, -0.L}}),
                   I::convexHullApproxOf(vector<dpoint>{{0, 1}, {-0.L, -0.L}, {1, -0.L}, {0, 0}}, true)}) {
        actual.clear(); for (auto a : h) { actual.push_back({lng(a.x), lng(a.y)}); }
        require(actual == expected, "negative zero equals zero");}
    for (int t = 0; t < rounds; ++t) {
        vector<point> p; int n = int(rng() % 40); lng c = t % 4 == 0 ? 1000000 : t % 4 == 1 ? 3 : 1 + t % 9;
        lng dx = lng(rng() % 5) - 2, dy = lng(rng() % 5) - 2;
        for (int k = 0; k < n; ++k) {
            lng s = lng(rng() % 9) - 4;
            p.push_back(t % 5 == 4 ? point{s * dx, s * dy} : point{lng(rng() % ulng(2 * c + 1)) - c, lng(rng() % ulng(2 * c + 1)) - c});}
        int e = int(rng() % 9) - 4;
        approxCase<I, double>(p, e); approxCase<I, long double>(p, e - 70);
        if (c <= (1 << 20)) { approxCase<I, float>(p, e); }
        // Integers up to 10^9 in double: differences below 2^31, products below 2^62, all exact in long double.
        for (auto &q : p) { q = {q.x * 997 % 1000000001, q.y * 1009 % 1000000001}; }
        approxCase<I, double>(p, 0);}
    phase = "large parabola";
    int n = mode == "quick" ? 100 : mode == "full" ? 10000 : 30000;
    input.clear(); expected.clear();
    for (int x = -n; x <= n; ++x) { expected.push_back({x, lng(x) * x}); }
    vector<point> curve = expected, ends{expected.front(), expected.back()};
    input = expected; std::shuffle(input.begin(), input.end(), rng);
    for (bool retain : {false, true}) {
        actual = I::convexHullOf(input, retain); require(actual == expected, "Andrew large all-extreme");
        actual = I::convexHullGrahamOf(input, retain); require(actual == expected, "Graham large all-extreme");
        actual = I::convexHullSortedOf(curve, retain); require(actual == expected, "Sorted large all-extreme");
        auto id = I::convexHullIndicesOf(input, retain); require(int(id.size()) == int(expected.size()), "indices large all-extreme size");
        for (int i = 0; i < int(id.size()); ++i) { require(input[id[i]] == expected[i], "indices large all-extreme"); }
        exact(pick(input, I::lowerHullIndicesOf(input, retain)), curve, "lowerHullIndices large all-extreme");
        exact(pick(input, I::upperHullIndicesOf(input, retain)), ends, "upperHullIndices large chord"); expected = curve;
        actual = I::lowerHullOf(input, retain); require(actual == expected, "lowerHull large all-extreme");
        actual = I::lowerHullSortedOf(curve, retain); require(actual == expected, "lowerHullSorted large all-extreme");
        expected = ends; actual = I::upperHullOf(input, retain); require(actual == expected, "upperHull large chord");
        actual = I::upperHullSortedOf(curve, retain); require(actual == expected, "upperHullSorted large chord");
        expected = curve;}
    auto back = curve; reverse(back.begin(), back.end());
    checkMelkman<I>(curve, curve); checkMelkman<I>(back, curve);
    std::rotate(back.begin(), back.begin() + n / 3, back.end());
    checkMelkman<I>(back, curve);
    phase = "large spiral and random";
    auto coil = spiral(2 * n + 1); melkman<I>(coil, false); melkman<I>(thin(coil), false);
    for (bool retain : {false, true}) {
        expected = I::convexHullOf(coil, retain); input = coil;
        actual = I::convexHullJarvisOf(coil, retain); require(actual == expected && coil == input, "Jarvis large spiral");}
    input.clear(); for (int k = 0; k <= 2 * n; ++k) { input.push_back({lng(rng() % 2000000001) - 1000000000, lng(rng() % 2000000001) - 1000000000}); }
    for (bool retain : {false, true}) {
        expected = I::convexHullOf(input, retain); actual = I::convexHullJarvisOf(input, retain); require(actual == expected, "Jarvis large random");}
    phase = "large collinear";
    input.clear(); for (int x = -n; x <= n; ++x) { input.push_back({x, 3 * x}); }
    expected = input; std::shuffle(input.begin(), input.end(), rng);
    vector<point> line = expected;
    actual = I::convexHullOf(input, true); require(actual == expected, "Andrew large line retained");
    actual = I::convexHullGrahamOf(input, true); require(actual == expected, "Graham large line retained");
    actual = I::convexHullSortedOf(line, true); require(actual == expected, "Sorted large line retained");
    actual = I::lowerHullOf(input, true); require(actual == expected, "lowerHull large line retained");
    actual = I::upperHullOf(input, true); require(actual == expected, "upperHull large line retained");
    actual = I::lowerHullSortedOf(line, true); require(actual == expected, "lowerHullSorted large line retained");
    actual = I::upperHullSortedOf(line, true); require(actual == expected, "upperHullSorted large line retained");
    vector<point> two{line.front(), line.back()};
    exact(pick(input, I::lowerHullIndicesOf(input, true)), line, "lowerHullIndices large line retained");
    exact(pick(input, I::upperHullIndicesOf(input, true)), line, "upperHullIndices large line retained");
    exact(pick(input, I::lowerHullIndicesOf(input)), two, "lowerHullIndices large line endpoints");
    exact(pick(input, I::upperHullIndicesOf(input)), two, "upperHullIndices large line endpoints");
    expected = two;
    actual = I::convexHullOf(input); require(actual == expected, "Andrew large line endpoints");
    actual = I::convexHullGrahamOf(input); require(actual == expected, "Graham large line endpoints");
    actual = I::convexHullSortedOf(line); require(actual == expected, "Sorted large line endpoints");
    actual = I::convexHullJarvisOf(input); require(actual == expected, "Jarvis large line endpoints");
    actual = I::lowerHullOf(input); require(actual == expected, "lowerHull large line endpoints");
    actual = I::upperHullOf(input); require(actual == expected, "upperHull large line endpoints");
    for (int turn = 0; turn < 2; ++turn) {
        checkMelkman<I>(line, two);
        reverse(line.begin(), line.end());}}
// The Lite point type every form of the file opens with: each member on lng, the order on both coordinates.
void liteHead() {
    using P = PLite<lng>; P a{3, -2}, b{-1, 5};
    require(a + b == P{2, 3} && a - b == P{4, -7} && a * 3 == P{9, -6} && a / 2 == P{1, -1} && !(a == b), "PLite arithmetic");
    require(b < a && !(a < b) && P{3, 1} < P{3, 2} && !(P{3, 2} < P{3, 1}) && !(P{4, 0} < P{3, 9}), "PLite order");
    require(a.dot(b) == -13 && a.cross(b) == 13, "PLite dot and cross");
    struct View { string t; void operator()(const char *n, lng x) { t += string(n) + "=" + std::to_string(x) + ";"; } } v;
    debugView(a, v); require(v.t == "x=3;y=-2;", "PLite hook");}
int main(int argc, char **argv) {
    string mode = "full";
    for (int i = 1; i < argc; ++i) {
        string a = argv[i]; if (a == "--mode") { mode = argv[++i]; }
        else if (a == "--seed") { seed = std::stoull(argv[++i]); }
        else if (a == "--invalid") {
            string probe = argv[++i];
            if (probe == "sorted-unsorted") { (void)convexHullSorted(vector<point>{{1, 0}, {0, 0}}); }
            else if (probe == "lower-sorted-unsorted") { (void)lowerHullSorted(vector<point>{{0, 1}, {0, 0}}); }
            else if (probe == "upper-sorted-unsorted") { (void)upperHullSorted(vector<point>{{2, 0}, {1, 5}, {0, 0}}); }
            else if (probe == "sorted-unsorted-retain") { (void)convexHullSorted(vector<point>{{0, 0}, {1, 0}, {0, 0}}, true); }
            else if (probe == "lower-sorted-unsorted-retain") { (void)lowerHullSorted(vector<point>{{0, 0}, {2, 2}, {1, 1}, {2, 2}}, true); }
            else if (probe == "approx-nan") { (void)convexHullApprox(vector<dpoint>{{0, 0}, {std::numeric_limits<long double>::quiet_NaN(), 1}}); }
            else if (probe == "approx-nan-y") { (void)convexHullApprox(vector<dpoint>{{0, 0}, {1, std::numeric_limits<long double>::quiet_NaN()}}); }
            else if (probe == "approx-inf") { (void)convexHullApprox(vector<dpoint>{{0, 0}, {1, 1}, {-std::numeric_limits<long double>::infinity(), 2}}); }
            else if (probe == "upper-sorted-unsorted-retain") { (void)upperHullSorted(vector<point>{{1, 1}, {0, 3}, {1, 1}}, true); }
            else { throw std::runtime_error("unknown invalid probe=" + probe); }
            cerr << "FAIL probe returned without firing: " << probe << '\n'; return 1;}}
    liteHead(); suite<Full>(mode); suite<Lite>(mode);
    std::cout << "PASS convexhull seed=" << seed << " mode=" << mode << " checks=" << checks << '\n';}
