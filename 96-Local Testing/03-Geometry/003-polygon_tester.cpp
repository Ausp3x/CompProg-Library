#include "../../03-Geometry/003-polygon.hpp"
#include "../../03-Geometry/004-convexhull.hpp"
#include "../../03-Geometry/003-polygon_lite.hpp"

// Independent oracle: union of unit grid cells. Area and moments sum rectangles;
// membership reads incident occupied cells, perimeter counts exposed cell sides.
static ulng seed = 20260927;
static vector<point> input;
static std::string phase;
static const char *impl = "header";
static int checks = 0;
void require(bool ok, const char *what) {
    ++checks; if (ok) { return; }
    std::cerr << "FAIL seed=" << seed << " impl=" << impl << " phase=" << phase << " operation=" << what << " input=";
    for (auto p : input) { std::cerr << '(' << p.x << ',' << p.y << ')'; }
    std::cerr << " expected=true actual=false\n"; std::exit(1);}
bool near(long double a, long double b) { return std::abs(a - b) <= 1e-12L * max(1.L, std::abs(b)); }
using Cells = std::set<pair<int, int>>;
// The implementations under test, one interface: the header's operations, and their Lite forms on points widened to
// PLite<Wide<T>> as the header computes, each result converted back and required equal to the header's.
struct Full {
    static constexpr const char *NAME = "header";
    static auto polygonMomentsOf(const auto &p) { return polygonMoments(p); }
    static bool centroidExactOf(const auto &p, RationalPoint2 &out) { return centroidExact(p, out); }
    static bool centroidApproxOf(const auto &p, dpoint &out) { return centroidApprox(p, out); }
    static WindingResult polygonWindingOf(const auto &p, auto q) { return polygonWinding(p, q); }
    static PolygonLocation polygonContainsOf(const auto &p, auto q) { return polygonContains(p, q); }
    static long double polygonPerimeterOf(const auto &p) { return polygonPerimeter(p); }
    static bool polygonConvexOf(const auto &p, auto... strict) { return polygonConvex(p, strict...); }
    static lll latticeInteriorOf(const auto &p) { return latticeInterior(p); }
    static vector<dpoint> polygonCutApproxOf(const auto &p, auto a, auto b) { return polygonCutApprox(p, a, b); }
    static vector<array<lng, 3>> rasterizePolygonOf(const auto &p, auto... boundary) { return rasterizePolygon(p, boundary...); }
    static vector<array<lng, 3>> rasterizePolygonNaiveOf(const auto &p, auto... boundary) { return rasterizePolygonNaive(p, boundary...); }
};
template<typename T> auto lite(Point2<T> q) { using W = geometry_detail::Wide<T>; return PLite<W>{W(q.x), W(q.y)}; }
template<typename V> auto lite(const vector<V> &p) {
    vector<decltype(lite(std::declval<V>()))> res;
    for (const auto &q : p) { res.push_back(lite(q)); }
    return res;}
struct Lite {
    static constexpr const char *NAME = "Lite";
    template<typename X> static X same(X got, const X &want, const char *what) { require(got == want, what); return got; }
    static auto polygonMomentsOf(const auto &p) {
        auto [a, x, y] = polygonMomentsLite(lite(p)); auto want = polygonMoments(p), got = want;
        got.area2 = a; got.x6 = x; got.y6 = y;
        require(a == want.area2 && x == want.x6 && y == want.y6, "polygonMomentsLite equals polygonMoments");
        return got;}
    static bool centroidExactOf(const auto &p, RationalPoint2 &out) {
        auto [x, y, d] = centroidExactLite(lite(p)); RationalPoint2 want = out; bool ok = centroidExact(p, want);
        require(ok == (d != 0) && (!ok || (x == want.x && y == want.y && d == want.d)), "centroidExactLite equals centroidExact, reduced");
        if (d != 0) { out = RationalPoint2(x, y, d); }
        return d != 0;}
    static bool centroidApproxOf(const auto &p, dpoint &out) {
        PLite<long double> c{out.x, out.y}; dpoint want = out; bool ok = centroidApproxLite(lite(p), c);
        require(ok == centroidApprox(p, want) && want == dpoint(c.x, c.y), "centroidApproxLite equals centroidApprox");
        out = dpoint(c.x, c.y);
        return ok;}
    static WindingResult polygonWindingOf(const auto &p, auto q) {
        auto [w, on] = polygonWindingLite(lite(p), lite(q)); auto want = polygonWinding(p, q);
        require(on == want.boundary && (on || w == want.winding), "polygonWindingLite equals polygonWinding");
        return {w, on};}
    static PolygonLocation polygonContainsOf(const auto &p, auto q) {
        return same(PolygonLocation(polygonContainsLite(lite(p), lite(q))), polygonContains(p, q), "polygonContainsLite equals polygonContains");}
    static long double polygonPerimeterOf(const auto &p) {
        return same(polygonPerimeterLite(lite(p)), polygonPerimeter(p), "polygonPerimeterLite equals polygonPerimeter");}
    static bool polygonConvexOf(const auto &p, auto... strict) {
        return same(polygonConvexLite(lite(p), strict...), polygonConvex(p, strict...), "polygonConvexLite equals polygonConvex");}
    static lll latticeInteriorOf(const auto &p) {
        return same(latticeInteriorLite(lite(p)), latticeInterior(p), "latticeInteriorLite equals latticeInterior");}
    static vector<dpoint> polygonCutApproxOf(const auto &p, auto a, auto b) {
        vector<dpoint> res;
        for (auto q : polygonCutApproxLite(lite(p), lite(a), lite(b))) { res.push_back(dpoint(q.x, q.y)); }
        return same(res, polygonCutApprox(p, a, b), "polygonCutApproxLite equals polygonCutApprox");}
    static vector<array<lng, 3>> runs(const vector<array<lll, 3>> &r) {
        vector<array<lng, 3>> res;
        for (auto [y, l, h] : r) { res.push_back({lng(y), lng(l), lng(h)}); }
        return res;}
    static vector<array<lng, 3>> rasterizePolygonOf(const auto &p, auto... boundary) {
        return same(runs(rasterizePolygonLite(lite(p), boundary...)), rasterizePolygon(p, boundary...), "rasterizePolygonLite equals rasterizePolygon");}
    static vector<array<lng, 3>> rasterizePolygonNaiveOf(const auto &p, auto... boundary) {
        return same(runs(rasterizePolygonNaiveLite(lite(p), boundary...)), rasterizePolygonNaive(p, boundary...),
                    "rasterizePolygonNaiveLite equals rasterizePolygonNaive");}
};
PolygonLocation cellLocation(const Cells &c, int x2, int y2) {
    int count = 0;
    for (int dx : {-1, 1}) { for (int dy : {-1, 1}) {
        int x = int(std::floor((4.L * x2 + dx) / 8)), y = int(std::floor((4.L * y2 + dy) / 8));
        count += int(c.count({x, y}));}}
    return count == 4 ? PolygonLocation::Inside : count ? PolygonLocation::Boundary : PolygonLocation::Outside;}
vector<point> histogram(const vector<int> &h) {
    int n = int(h.size()); vector<point> p{{0, 0}, {n, 0}, {n, h.back()}};
    for (int i = n - 1; i >= 0; --i) {
        p.push_back({i, h[i]});
        if (i && h[i - 1] != h[i]) { p.push_back({i, h[i - 1]}); }}
    return p;}
// Area of a unit cell left of a -> b by exact piecewise-linear integration of column heights.
long double cellCut(int x, int y, point a, point b) {
    long double ux = (long double)(b.x - a.x), uy = (long double)(b.y - a.y);
    long double f0 = ux * ((long double)y - a.y) - uy * ((long double)x - a.x), beta = -uy, gamma = ux;
    auto height = [&](long double s) {
        long double v = f0 + beta * s;
        if (gamma == 0) { return v >= 0 ? 1.L : 0.L; }
        return std::clamp(gamma > 0 ? 1 + v / gamma : -v / gamma, 0.L, 1.L);};
    vector<long double> cuts{0, 1};
    if (beta != 0) {
        for (long double t : {0.L, 1.L}) {
            long double s = gamma == 0 ? -f0 / beta : (-gamma * t - f0) / beta;
            if (0 < s && s < 1) { cuts.push_back(s); }}}
    sort(cuts.begin(), cuts.end());
    long double area = 0;
    for (int i = 0; i + 1 < int(cuts.size()); ++i) {
        long double l = cuts[i], r = cuts[i + 1], m = (l + r) / 2;
        area += gamma == 0 ? (r - l) * height(m) : (r - l) * (height(l) + height(r)) / 2;}
    return area;}
template<typename I> void verifyCut(const vector<point> &p, const Cells &cells, point a, point b) {
    auto q = I::polygonCutApproxOf(p, a, b);
    require(q.size() <= 2 * p.size(), "cut output size bound");
    long double want = 0, got = 0, scale = 1;
    for (auto [x, y] : cells) {
        want += cellCut(x, y, a, b);
        require(std::abs(cellCut(x, y, a, b) + cellCut(x, y, b, a) - 1) <= 1e-15L, "oracle complementary half-planes cover a cell");}
    for (int i = 0; i < int(q.size()); ++i) {
        got += cross(q[i], q[i + 1 == int(q.size()) ? 0 : i + 1]) / 2;
        scale = max({scale, std::abs(q[i].x), std::abs(q[i].y)});
        dpoint d = q[i] - a.cast<long double>(), u = (b - a).cast<long double>();
        require(cross(u, d) >= -1e-12L * normApprox(u) * scale, "cut vertex in closed left half-plane");}
    require(std::abs(got - want) <= 1e-12L * max(1.L, want), "cut area equals cell-integrated half-plane area");}
template<typename I, typename Polygon> void verifyCells(const Polygon &p, const Cells &cells, int bound) {
    lll sx = 0, sy = 0; lng perimeter = 0, boundary = 0, interior = 0;
    for (auto [x, y] : cells) {
        sx += 2 * x + 1; sy += 2 * y + 1;
        for (auto [dx, dy] : vector<pair<int, int>>{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            perimeter += !cells.count({x + dx, y + dy});}}
    auto m = I::polygonMomentsOf(p); lll area = cells.size();
    require(m.area2 == 2 * area && m.x6 == 3 * sx && m.y6 == 3 * sy, "cell moments expected sums of rectangle integrals");
    require(signedArea2(p) == 2 * area && near(signedAreaApprox(p), (long double)area), "signed area");
    RationalPoint2 exact; dpoint approximate;
    require(I::centroidExactOf(p, exact) && exact == RationalPoint2(sx, sy, 2 * area), "exact cell centroid");
    require(I::centroidApproxOf(p, approximate) && near(approximate.x, (long double)sx / (long double)(2 * area)) && near(approximate.y, (long double)sy / (long double)(2 * area)), "approx cell centroid");
    require(near(I::polygonPerimeterOf(p), perimeter), "exposed cell perimeter");
    auto scaled = p;
    if constexpr (std::is_same_v<Polygon, vector<point>>) { for (auto &q : scaled) { q *= lng(2); } }
    else { for (auto &ring : scaled) { for (auto &q : ring) { q *= lng(2); }} }
    for (int x = -2; x <= 2 * bound + 2; ++x) { for (int y = -2; y <= 2 * bound + 2; ++y) {
        auto expected = cellLocation(cells, x, y);
        require(I::polygonContainsOf(scaled, point{x, y}) == expected, "incident cell location");
        auto w = I::polygonWindingOf(scaled, point{x, y});
        require(w.boundary == (expected == PolygonLocation::Boundary), "winding boundary");
        if (!w.boundary) { require(w.winding == (expected == PolygonLocation::Inside), "winding number"); }
        if (x % 2 == 0 && y % 2 == 0) {
            boundary += expected == PolygonLocation::Boundary; interior += expected == PolygonLocation::Inside;}}}
    require(latticeBoundary(p) == boundary, "enumerated lattice boundary");
    require(I::latticeInteriorOf(p) == interior, "enumerated Pick interior");
    if constexpr (std::is_same_v<Polygon, vector<point>>) {
        std::mt19937_64 rng(seed ^ ulng(p.size()));
        for (int t = 0; t < 6; ++t) {
            point a{lng(rng() % (bound + 5)) - 2, lng(rng() % (bound + 5)) - 2}, b{lng(rng() % (bound + 5)) - 2, lng(rng() % (bound + 5)) - 2};
            if (a != b) { verifyCut<I>(p, cells, a, b); verifyCut<I>(p, cells, b, a); }}
        verifyCut<I>(p, cells, {0, 1}, {1, 1}); verifyCut<I>(p, cells, {1, 0}, {1, 1});}}
// Printing: with no stream << for lll, the lll-backed types are not writable.
template<typename X> concept Writable = requires(ostream &os, const X &x) { os << x; };
static_assert(Writable<WindingResult> && Writable<PolygonMoments<double>> && Writable<PolygonMoments<float>> && Writable<Linear2>);
static_assert(!Writable<PolygonMoments<int>> && !Writable<PolygonMoments<lng>> && !Writable<RationalPoint2> && !Writable<LinearIntersection2>);
string decimal(lll n) {
    if (!n) { return "0"; }
    bool neg = n < 0; ulll u = neg ? ulll(0) - ulll(n) : ulll(n); string s;
    for (; u; u /= 10) { s += char('0' + int(u % 10)); }
    if (neg) { s += '-'; }
    reverse(s.begin(), s.end()); return s;}
// The debugView protocol: out(name, value) appends name=value; lll through decimal.
struct Out {
    std::ostringstream text;
    template<typename V> void operator()(const char *name, const V &v) {
        text << name << '=';
        if constexpr (std::is_same_v<V, lll>) { text << decimal(v); } else { text << v; }
        text << ';';}
};
template<typename X> string printed(const X &x) { std::ostringstream os; os << x; return os.str(); }
template<typename X> string viewed(const X &x) { Out out; debugView(x, out); return out.text.str(); }
void printing() {
    phase = "printing"; input.clear();
    PolygonMoments<double> f; f.area2 = 1.5L; f.x6 = -2.25L;
    require(printed(PolygonMoments<double>{}) == "0 0 0" && printed(f) == "1.5 -2.25 0", "floating moments <<");
    require(viewed(PolygonMoments<double>{}) == "area2=0;x6=0;y6=0;" && viewed(f) == "area2=1.5;x6=-2.25;y6=0;", "floating moments hook");
    const lng c = 1000000000;
    auto m = polygonMoments(vector<point>{{0, 0}, {c, 0}, {0, c}});
    require(viewed(PolygonMoments<lng>{}) == "area2=0;x6=0;y6=0;", "default lll moments hook");
    require(viewed(m) == "area2=1000000000000000000;x6=1000000000000000000000000000;y6=1000000000000000000000000000;", "lll moments hook beyond 64 bits");
    WindingResult w = polygonWinding(vector<point>{{0, 0}, {0, 2}, {2, 2}, {2, 0}, {0, 0}, {0, 2}, {2, 2}, {2, 0}}, point{1, 1});
    WindingResult b = polygonWinding(vector<point>{{0, 0}, {2, 0}, {2, 2}}, point{1, 0});
    require(printed(WindingResult{}) == "0 0" && printed(w) == "-2 0" && printed(b.boundary) == "1" && printed(WindingResult{3, true}) == "3 1", "winding <<");
    require(viewed(WindingResult{}) == "winding=0;boundary=0;" && viewed(w) == "winding=-2;boundary=0;" && viewed(WindingResult{3, true}) == "winding=3;boundary=1;", "winding hook");
    require(viewed(PLite<lll>{-3, lll(c) * c}) == "x=-3;y=1000000000000000000;" && viewed(PLite<long double>{1.5L, 0}) == "x=1.5;y=0;", "PLite hook");}
// The Lite point type every form of the file opens with: each member on lng, the order on both coordinates.
void liteHead() {
    using P = PLite<lng>; P a{3, -2}, b{-1, 5};
    require(a + b == P{2, 3} && a - b == P{4, -7} && a * 3 == P{9, -6} && a / 2 == P{1, -1} && !(a == b), "PLite arithmetic");
    require(b < a && !(a < b) && P{3, 1} < P{3, 2} && !(P{3, 2} < P{3, 1}) && !(P{4, 0} < P{3, 9}), "PLite order");
    require(a.dot(b) == -13 && a.cross(b) == 13, "PLite dot and cross");
    struct View { string t; void operator()(const char *n, lng x) { t += string(n) + "=" + std::to_string(x) + ";"; } } v;
    debugView(a, v); require(v.t == "x=3;y=-2;", "PLite hook");}
template<typename X> concept Orientable = requires(X x) { makeCCW(x); };
static_assert(Orientable<vector<point>> && Orientable<vector<dpoint>> && !Orientable<vector<vector<point>>>);
template<typename I> void basic() {
    impl = I::NAME;
    phase = "degenerate"; vector<point> p;
    require(signedArea2(p) == 0 && I::polygonPerimeterOf(p) == 0 && latticeBoundary(p) == 0, "empty scalar outputs");
    require(!I::polygonConvexOf(p) && I::polygonContainsOf(p, point{}) == PolygonLocation::Outside, "empty topology");
    RationalPoint2 exact(7, 8); dpoint approximate{7, 8};
    require(!I::centroidExactOf(p, exact) && exact == RationalPoint2(7, 8), "empty centroid unchanged");
    require(!I::centroidApproxOf(p, approximate) && approximate == dpoint(7, 8), "empty approximate unchanged");
    p = {{2, 3}}; require(I::polygonContainsOf(p, point{2, 3}) == PolygonLocation::Boundary && I::polygonPerimeterOf(p) == 0, "singleton");
    p = {{0, 0}, {3, 4}}; require(near(I::polygonPerimeterOf(p), 10) && !I::centroidExactOf(p, exact), "segment");
    p = {{0, 0}, {1, 0}, {2, 0}}; require(!I::polygonConvexOf(p, false) && !I::centroidApproxOf(p, approximate), "collinear");
    vector<vector<point>> empty;
    require(signedArea2(empty) == 0 && I::polygonMomentsOf(empty).x6 == 0 && I::polygonPerimeterOf(empty) == 0 && latticeBoundary(empty) == 0, "empty rings");
    require(I::polygonContainsOf(empty, point{}) == PolygonLocation::Outside && !I::centroidExactOf(empty, exact) && !I::centroidApproxOf(empty, approximate), "empty rings topology");
    phase = "convexity";
    p = {{0, 0}, {2, 0}, {2, 2}, {0, 2}}; require(I::polygonConvexOf(p) && I::polygonConvexOf(p, false), "strict square");
    p.insert(p.begin() + 1, {1, 0}); require(!I::polygonConvexOf(p) && I::polygonConvexOf(p, false), "weak square");
    reverse(p.begin(), p.end()); require(!I::polygonConvexOf(p) && I::polygonConvexOf(p, false), "reversed weak square");
    p.insert(p.begin() + 1, p[0]); require(!I::polygonConvexOf(p, false), "zero edge");
    p = {{0, 0}, {2, 0}, {1, 0}, {2, 2}, {0, 2}}; require(!I::polygonConvexOf(p, false), "backtracking");
    p = {{3, 1}, {3, 0}, {4, 1}, {3, 3}}; require(I::polygonConvexOf(p, false), "weak, the last vertex collinear");
    p = {{0, 0}, {3, 0}, {3, 1}, {1, 1}, {1, 3}, {0, 3}}; require(!I::polygonConvexOf(p) && !I::polygonConvexOf(p, false), "concave");
    p = {{0, 0}, {-1, -1}, {0, -2}, {3, 1}, {0, 4}, {-1, 3}, {2, 0}, {3, 0}}; require(!I::polygonConvexOf(p, false), "collinear backtrack between consistent turns");
    p = {{0, 0}, {2, 0}, {0, 2}}; require(I::polygonConvexOf(p) && I::polygonConvexOf(p, false), "strict triangle");
    reverse(p.begin(), p.end()); require(I::polygonConvexOf(p) && I::polygonConvexOf(p, false), "clockwise triangle");
    phase = "signed winding"; p = {{0, 0}, {2, 0}, {2, 2}, {0, 2}};
    auto m = I::polygonMomentsOf(p); reverse(p.begin(), p.end()); auto r = I::polygonMomentsOf(p);
    require(m.area2 == -r.area2 && m.x6 == -r.x6 && m.y6 == -r.y6, "reversed signed moments");
    require(I::polygonWindingOf(p, point{1, 1}).winding == -1 && I::latticeInteriorOf(p) == 1, "reversed winding/Pick");
    require(I::centroidApproxOf(p, approximate) && approximate == dpoint(1, 1) && I::centroidExactOf(p, exact) && exact == RationalPoint2(1, 1), "clockwise centroid");
    vector<vector<point>> holed{{{0, 0}, {6, 0}, {6, 6}, {0, 6}}, {{1, 1}, {1, 4}, {4, 1}}};
    int open = 0;
    for (int x = 1; x <= 5; ++x) { for (int y = 1; y <= 5; ++y) { open += x + y > 5; }}
    require(I::latticeInteriorOf(holed) == open && latticeBoundary(holed) == 33, "triangle hole Pick against enumeration");
    auto twice = p; twice.insert(twice.end(), p.begin(), p.end());
    require(I::polygonWindingOf(twice, point{1, 1}).winding == -2 && I::polygonContainsOf(twice, point{1, 1}) == PolygonLocation::Inside, "nonzero winding fill");
    phase = "floating dyadic"; vector<dpoint> f{{0, 0}, {1.5L, 0}, {1.5L, .5L}, {0, .5L}};
    require(near(signedAreaApprox(f), .75L) && near(I::polygonPerimeterOf(f), 4) && I::polygonConvexOf(f), "floating metrics");
    require(I::centroidApproxOf(f, approximate) && approximate == dpoint(.75L, .25L), "floating centroid");
    require(I::polygonContainsOf(f, dpoint{.5L, .25L}) == PolygonLocation::Inside && I::polygonContainsOf(f, dpoint{0, .25L}) == PolygonLocation::Boundary, "floating location");
    vector<vector<dpoint>> fr{f}; require(near(I::polygonMomentsOf(fr).area2, 1.5L) && I::centroidApproxOf(fr, approximate), "floating rings");
    phase = "extreme"; lng c = 1000000000; p = {{-c, -c}, {c, -c}, {c, c}, {-c, c}}; input = p;
    require(signedArea2(p) == lll(8) * c * c && I::polygonMomentsOf(p).x6 == 0, "wide area/moments");
    require(I::centroidExactOf(p, exact) && exact == RationalPoint2(0, 0) && latticeBoundary(p) == lll(8) * c, "wide centroid/boundary");
    require(I::latticeInteriorOf(p) == lll(2 * c - 1) * (2 * c - 1), "wide Pick");
    vector<Point2<int>> pi{{0, 0}, {3, 0}, {0, 3}};
    require(I::centroidExactOf(pi, exact) && exact == RationalPoint2(1, 1) && I::latticeInteriorOf(pi) == 1, "int coordinates");
    phase = "cut regressions";
    require(I::polygonCutApproxOf(vector<point>{}, point{0, 0}, point{1, 0}).empty(), "empty cut");
    vector<point> square = p;
    auto half = I::polygonCutApproxOf(square, point{-c, -c}, point{c, c});
    require(std::abs(signedAreaApprox(half) - 2.L * c * c) <= 1e-15L * c * c && half.size() == 3, "wide diagonal cut keeps upper-left triangle");
    require(I::polygonCutApproxOf(square, point{-c, 0}, point{-c, 1}).size() == 2, "cut on an edge line keeps a zero-area edge");
    require(std::abs(signedAreaApprox(I::polygonCutApproxOf(square, point{c, 0}, point{c, 1}))) == 4.L * c * c, "whole polygon kept");
    vector<point> notch{{0, 0}, {4, 0}, {4, 4}, {3, 4}, {3, 1}, {1, 1}, {1, 4}, {0, 4}};
    auto u = I::polygonCutApproxOf(notch, point{0, 2}, point{4, 2});
    require(std::abs(signedAreaApprox(u) - 4) <= 1e-15L && u.size() == 8, "nonconvex cut keeps zero-width bridge and exact area");
    vector<Point2<double>> fp{{0, 0}, {2, 0}, {2, 2}, {0, 2}};
    require(std::abs(signedAreaApprox(I::polygonCutApproxOf(fp, Point2<double>{0, 0.5}, Point2<double>{1, 0.5})) - 3) <= 1e-15L, "floating cut");}
// Independent orientation oracle: exact trapezoid sum, -2 * area in quarter units for floating rings.
template<typename T> lll fixed(T v) {
    if constexpr (std::is_integral_v<T>) { return lll(v); }
    else { return lll(v * 4); }}
template<typename T> lll trapezoid(const vector<Point2<T>> &p) {
    lll s = 0; int n = int(p.size());
    for (int i = 0; i < n; ++i) {
        auto a = p[i], b = p[i + 1 == n ? 0 : i + 1];
        s += (fixed(b.x) - fixed(a.x)) * (fixed(b.y) + fixed(a.y));}
    return s;}
template<typename T> void verifyCCW(const vector<Point2<T>> &p) {
    input.clear();
    for (auto q : p) { input.push_back({lng(fixed(q.x)), lng(fixed(q.y))}); }
    auto want = p, got = makeCCW(p);
    if (trapezoid(p) > 0) { reverse(want.begin(), want.end()); }
    require(got == want, "makeCCW reverses exactly the negative trapezoid rings");
    require(makeCCW(got) == got, "makeCCW idempotent");
    require(trapezoid(got) <= 0 && signedArea2(got) >= 0, "makeCCW nonnegative area");}
template<typename T> vector<Point2<T>> randomRing(std::mt19937_64 &rng, lng bound, T unit) {
    vector<Point2<T>> p(rng() % 9);
    for (auto &q : p) { q = {T(lng(rng() % ulng(2 * bound + 1)) - bound) / unit, T(lng(rng() % ulng(2 * bound + 1)) - bound) / unit}; }
    return p;}
template<typename T> void orientationRounds(std::mt19937_64 &rng, int rounds, lng bound, T unit) {
    for (int t = 0; t < rounds; ++t) {
        for (lng b : {lng(2), bound}) {
            auto p = randomRing<T>(rng, b, unit); verifyCCW(p);
            auto back = p; back.insert(back.end(), p.rbegin(), p.rend()); verifyCCW(back);
            reverse(p.begin(), p.end()); verifyCCW(p);}}}
void orientation(int rounds) {
    phase = "orientation cases"; const lng c = 1000000000; std::mt19937_64 rng(~seed);
    input = {{0, 0}, {0, 1}, {1, 0}}; require(makeCCW(vector<point>{{0, 0}, {0, 1}, {1, 0}}) == vector<point>{{1, 0}, {0, 1}, {0, 0}}, "makeCCW point ring");
    vector<vector<point>> cases{{}, {{2, 3}}, {{0, 0}, {3, 4}}, {{3, 4}, {0, 0}}, {{0, 0}, {1, 0}, {2, 0}, {5, 0}}, {{0, 0}, {5, 0}, {1, 0}, {3, 0}},
        {{0, 0}, {0, 2}, {2, 2}, {2, 0}}, {{0, 0}, {2, 0}, {2, 2}, {0, 2}}, {{0, 0}, {2, 2}, {2, 0}, {0, 2}}, {{0, 0}, {4, 4}, {4, 0}, {0, 2}},
        {{0, 0}, {0, 1}, {1, 1}, {1, 0}, {0, 0}, {0, 1}, {1, 1}, {1, 0}}, {{1, 1}, {1, 1}, {1, 1}}, {{-c, -c}, {-c, c}, {c, c}, {c, -c}},
        {{-c, -c}, {c, c}, {c - 1, c - 1}}, {{-c, -c}, {c, c}, {c, c - 1}}, {{-c, -c}, {c, c - 1}, {c, c}}, {{c, -c}, {-c, c}, {c, c}, {-c, -c}}};
    for (auto &p : cases) { verifyCCW(p); }
    require(trapezoid(cases[9]) > 0 && trapezoid(cases[8]) == 0 && makeCCW(cases[8]) == cases[8] && makeCCW(cases[9]) != cases[9], "self-intersecting zero and negative rings");
    vector<Point2<int>> ci{{int(c), int(-c)}, {int(-c), int(-c)}, {int(-c), int(c)}}; verifyCCW(ci);
    vector<dpoint> cf{{0, 0}, {.25L, 1.5L}, {.5L, 0}}; verifyCCW(cf);
    require(makeCCW(cf) == vector<dpoint>{{.5L, 0}, {.25L, 1.5L}, {0, 0}}, "floating clockwise reversed");
    phase = "orientation random lng"; orientationRounds<lng>(rng, 8 * rounds, c, 1);
    phase = "orientation random int"; orientationRounds<int>(rng, 8 * rounds, c, 1);
    phase = "orientation random long double quarters"; orientationRounds<long double>(rng, 8 * rounds, lng(1) << 22, 4);}
// Independent raster oracle: 0 outside, 1 on an edge (exact collinearity and box), 2 inside by the even-odd count of
// edges crossing the ray to +x; the crossing x - q.x has the sign of s / (b.y - a.y).
int rasterLocation(const vector<vector<point>> &rings, point q) {
    bool odd = false;
    for (const auto &p : rings) {
        int n = int(p.size());
        for (int i = 0; i < n; ++i) {
            point a = p[i], b = p[(i + 1) % n];
            lll c = (lll(b.x) - a.x) * (lll(q.y) - a.y) - (lll(b.y) - a.y) * (lll(q.x) - a.x);
            if (!c && min(a.x, b.x) <= q.x && q.x <= max(a.x, b.x) && min(a.y, b.y) <= q.y && q.y <= max(a.y, b.y)) { return 1; }
            if ((a.y > q.y) != (b.y > q.y)) {
                lll t = (lll(a.x) - q.x) * (lll(b.y) - a.y) + (lll(q.y) - a.y) * (lll(b.x) - a.x);
                if (t && (t > 0) == (b.y > a.y)) { odd = !odd; }}}}
    return odd ? 2 : 0;}
vector<array<lng, 3>> rasterBrute(const vector<vector<point>> &rings, bool boundary) {
    lng x0 = LLONG_MAX, x1 = LLONG_MIN, y0 = LLONG_MAX, y1 = LLONG_MIN;
    for (const auto &p : rings) { for (point q : p) { x0 = min(x0, q.x); x1 = max(x1, q.x); y0 = min(y0, q.y); y1 = max(y1, q.y); }}
    vector<array<lng, 3>> res;
    for (lng y = y0; y <= y1; ++y) {
        bool open = false;
        for (lng x = x0; x <= x1; ++x) {
            int k = rasterLocation(rings, {x, y});
            bool in = k == 2 || (boundary && k == 1);
            if (in && open) { res.back()[2] = x; }
            else if (in) { res.push_back({y, x, x}); }
            open = in;}}
    return res;}
lll rasterCount(const vector<array<lng, 3>> &r) { lll c = 0; for (auto [y, l, h] : r) { c += h - l + 1; } return c; }
static lng rasterRows = 0;
template<typename I> void verifyRaster(const vector<vector<point>> &rings, bool naive = true) {
    input.clear(); for (const auto &p : rings) { input.insert(input.end(), p.begin(), p.end()); }
    auto oriented = rings;
    for (int i = 0; i < int(oriented.size()); ++i) {
        oriented[i] = makeCCW(oriented[i]);
        if (i) { reverse(oriented[i].begin(), oriented[i].end()); }}
    lll interior = I::latticeInteriorOf(oriented), border = latticeBoundary(rings);
    for (bool boundary : {true, false}) {
        auto want = rasterBrute(rings, boundary);
        rasterRows += lng(want.size());
        require(I::rasterizePolygonOf(rings, boundary) == want, boundary ? "rasterizePolygon closed" : "rasterizePolygon interior");
        if (naive) { require(I::rasterizePolygonNaiveOf(rings, boundary) == want, boundary ? "rasterizePolygonNaive closed" : "rasterizePolygonNaive interior"); }
        if (rings.size() == 1) {
            require(I::rasterizePolygonOf(rings[0], boundary) == want && I::rasterizePolygonNaiveOf(rings[0], boundary) == want, "raster ring overloads");}
        require(rasterCount(want) == (boundary ? interior + border : interior), "raster count equals Pick");}
    require(I::rasterizePolygonOf(rings) == I::rasterizePolygonOf(rings, true) && I::rasterizePolygonNaiveOf(rings) == I::rasterizePolygonNaiveOf(rings, true), "raster default closed");
    if (rings.size() == 1) { require(I::rasterizePolygonOf(rings[0]) == I::rasterizePolygonOf(rings[0], true), "raster ring default closed"); }}
bool properCross(point a, point b, point c, point d) {
    auto o = [](point p, point q, point r) { lll v = (lll(q.x) - p.x) * (lll(r.y) - p.y) - (lll(q.y) - p.y) * (lll(r.x) - p.x); return (v > 0) - (v < 0); };
    return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0;}
// Distinct points in general position (no three collinear), untangled by 2-opt: each step removes a proper crossing and
// shortens the ring, so it ends simple.
vector<point> untangled(std::mt19937_64 &rng, int n, lng r) {
    vector<point> p;
    while (int(p.size()) < n) {
        point q{lng(rng() % ulng(r + 1)), lng(rng() % ulng(r + 1))}; bool ok = true;
        for (int i = 0; i < int(p.size()) && ok; ++i) {
            ok = p[i] != q;
            for (int j = 0; j < i && ok; ++j) { ok = (lll(p[i].x) - p[j].x) * (q.y - p[j].y) != (lll(p[i].y) - p[j].y) * (q.x - p[j].x); }}
        if (ok) { p.push_back(q); }}
    for (bool again = true; again;) {
        again = false;
        for (int i = 0; i < n && !again; ++i) {
            for (int j = i + 2; j < n && !again; ++j) {
                if (i == 0 && j == n - 1) { continue; }
                if (properCross(p[i], p[i + 1], p[j], p[(j + 1) % n])) { reverse(p.begin() + i + 1, p.begin() + j + 1); again = true; }}}}
    return p;}
// One lattice point per primitive direction around the origin plus the four axis directions, by angle: a simple star.
vector<point> starRing(std::mt19937_64 &rng, lng r, int n) {
    lng a = 1 + lng(rng() % ulng(r));
    vector<point> p{{a, 0}, {0, a}, {-a, 0}, {0, -a}};
    for (int k = 0; k < n; ++k) { p.push_back({lng(rng() % ulng(2 * r + 1)) - r, lng(rng() % ulng(2 * r + 1)) - r}); }
    std::erase(p, point{});
    vector<point> res; set<pair<lng, lng>> seen;
    for (point q : p) { point d = primitiveDirection(q); if (seen.insert({d.x, d.y}).second) { res.push_back(q); }}
    sort(res.begin(), res.end(), [](point u, point v) { return polarLess(u, v); });
    return res;}
// x-monotone ring: the upper chain strictly above the lower one between the ends; flat chains give horizontal edges.
vector<point> monotoneRing(std::mt19937_64 &rng, int m, lng h) {
    vector<point> lo, hi; bool flat = rng() % 3 == 0; lng x = 0;
    for (int k = 0; k <= m; ++k, x += 1 + lng(rng() % 3)) {
        lng a = flat ? 0 : lng(rng() % ulng(h)), b = flat ? h : a + 1 + lng(rng() % ulng(h));
        if ((k == 0 || k == m) && m > 1 && rng() % 2) { b = a; }
        lo.push_back({x, a}); hi.push_back({x, b});}
    vector<point> p = lo;
    for (int k = m; k >= 0; --k) { if (hi[k] != lo[k]) { p.push_back(hi[k]); }}
    return p;}
// Inserts lattice points of random edges as collinear vertices; the region is unchanged.
vector<point> subdivided(std::mt19937_64 &rng, const vector<point> &p) {
    vector<point> res; int n = int(p.size());
    for (int i = 0; i < n; ++i) {
        point a = p[i], b = p[(i + 1) % n]; lng g = gcd(b.x - a.x, b.y - a.y);
        res.push_back(a);
        for (lng k = 1; k < g; ++k) { if (rng() % 2) { res.push_back({a.x + (b.x - a.x) / g * k, a.y + (b.y - a.y) / g * k}); }}}
    return res;}
vector<point> shifted(vector<point> p, point d) { for (auto &q : p) { q += d; } return p; }
vector<point> randomRaster(std::mt19937_64 &rng, int kind) {
    if (kind == 0) {
        vector<point> s; for (int k = 0; k < 3 + int(rng() % 20); ++k) { s.push_back({lng(rng() % 13), lng(rng() % 13)}); }
        auto h = convexHull(s); return h.size() >= 3 ? h : vector<point>{{0, 0}, {5, 1}, {2, 4}};}
    if (kind == 1) { return starRing(rng, 1 + lng(rng() % 7), int(rng() % 25)); }
    if (kind == 2) { int n = 3 + int(rng() % 9); return untangled(rng, n, 2 * n + lng(rng() % 10)); }
    if (kind == 3) { return monotoneRing(rng, 1 + int(rng() % 10), 1 + lng(rng() % 6)); }
    // Thin sliver of area |a - b| / 2 (a / 2 when a == b), usually without interior lattice points.
    lng a = 1 + lng(rng() % 15), b = lng(rng() % 15);
    return {{0, 0}, {a, b}, {a + 1, b + 1 + (a == b)}};}
template<typename I> void raster(std::mt19937_64 &rng, int rounds) {
    const lng C = 1000000000;
    phase = "raster hand cases";
    for (const vector<point> &p : vector<vector<point>>{
        {{0, 0}, {4, 0}, {2, 3}}, {{0, 0}, {2, 2}, {4, 0}, {4, 4}, {0, 4}}, {{0, 0}, {6, 0}, {6, 1}, {3, 4}, {0, 1}}, {{0, 0}, {1, 0}, {1, 1}, {0, 1}},
        {{0, 0}, {1, 0}, {0, 1}}, {{0, 0}, {3, 1}, {1, 1}}, {{0, 0}, {7, 3}, {5, 2}}, {{0, 0}, {2, 0}, {4, 0}, {4, 2}, {4, 4}, {2, 2}, {0, 4}},
        {{0, 0}, {5, 0}, {5, 3}, {4, 1}, {3, 3}, {2, 1}, {1, 3}, {0, 3}}, {{0, 2}, {2, 0}, {4, 2}, {2, 4}}, {{0, 0}, {10, 1}, {0, 2}, {1, 1}},
        {{-C, -C}, {-C + 2, -C}, {-C + 1, -C + 3}}, {{C, C}, {C - 3, C}, {C, C - 2}}, {{-C, C}, {-C + 1, C - 5}, {-C + 2, C}}}) {
        verifyRaster<I>({p}); auto q = p; reverse(q.begin(), q.end()); verifyRaster<I>({q});}
    vector<Point2<int>> pi{{0, 0}, {4, 0}, {2, 3}};
    require(I::rasterizePolygonOf(pi) == rasterBrute({{{0, 0}, {4, 0}, {2, 3}}}, true) && I::rasterizePolygonNaiveOf(pi, false) == rasterBrute({{{0, 0}, {4, 0}, {2, 3}}}, false), "raster int coordinates");
    require(I::rasterizePolygonOf(vector<point>{{0, 0}, {4, 0}, {2, 3}}, false) == vector<array<lng, 3>>{{1, 1, 3}, {2, 2, 2}}, "raster literal triangle interior");
    require(I::rasterizePolygonOf(vector<point>{{0, 0}, {4, 0}, {2, 3}}) == vector<array<lng, 3>>{{0, 0, 4}, {1, 1, 3}, {2, 2, 2}, {3, 2, 2}}, "raster literal triangle closed");
    require(I::rasterizePolygonOf(vector<vector<point>>{}).empty() && I::rasterizePolygonNaiveOf(vector<vector<point>>{}, false).empty(), "raster no rings");
    require(I::rasterizePolygonNaiveOf(vector<Point2<lll>>{}).empty() && I::rasterizePolygonNaiveOf(vector<vector<Point2<lll>>>{}).empty()
            && I::rasterizePolygonOf(vector<Point2<lll>>{}).empty() && I::rasterizePolygonNaiveOf(vector<Point2<int>>{}).empty(),
            "raster empty input at the widest and a narrow type (its box is [max, min] of T)");
    phase = "raster random rings";
    for (int t = 0; t < 10 * rounds; ++t) {
        auto p = randomRaster(rng, t % 5);
        if (rng() % 3 == 0) { p = subdivided(rng, p); }
        if (rng() % 2) { reverse(p.begin(), p.end()); }
        if (!p.empty()) { std::rotate(p.begin(), p.begin() + int(rng() % p.size()), p.end()); }
        if (t % 4 == 3) { p = shifted(p, {lng(rng() % (2 * C - 199)) - C + 100, lng(rng() % (2 * C - 199)) - C + 100}); }
        if (t % 16 == 7) {
            lng mx = LLONG_MIN, my = LLONG_MAX; for (point q : p) { mx = max(mx, q.x); my = min(my, q.y); }
            p = shifted(p, {C - mx, -C - my});}
        verifyRaster<I>({p});}
    phase = "raster holes";
    for (int t = 0; t < 2 * rounds; ++t) {
        int w = 1 + int(rng() % 3), h = 1 + int(rng() % 3);
        vector<vector<point>> rings{{{0, 0}, {10 * w, 0}, {10 * w, 10 * h}, {0, 10 * h}}};
        if (t % 3 == 0) { rings[0] = subdivided(rng, rings[0]); }
        if (t % 3 == 1) { rings[0] = {{0, 0}, {10 * w, 0}, {10 * w, 10 * h}, {5 * w, 10 * h + 4}, {0, 10 * h}}; }
        for (int i = 0; i < w; ++i) { for (int j = 0; j < h; ++j) {
            if (rng() % 4 == 0) { continue; }
            // Hole inside [10 i + 2, 10 i + 8] x [10 j + 2, 10 j + 8], so rings never touch.
            vector<point> q;
            int kind = int(rng() % 4);
            if (kind == 0) { q = starRing(rng, 1 + lng(rng() % 3), int(rng() % 12)); q = shifted(q, {5, 5}); }
            else if (kind == 1) { q = monotoneRing(rng, 1 + int(rng() % 3), 1 + lng(rng() % 3)); q = shifted(q, {2, 2}); }
            else if (kind == 2) { q = untangled(rng, 3 + int(rng() % 3), 6); q = shifted(q, {2, 2}); }
            else { q = {{2, 2}, {8, 2}, {8, 3}, {3, 3}, {3, 8}, {2, 8}}; }
            bool fits = true; for (point z : q) { fits &= 2 <= z.x && z.x <= 8 && 2 <= z.y && z.y <= 8; }
            if (!fits) { continue; }
            if (rng() % 2) { reverse(q.begin(), q.end()); }
            rings.push_back(shifted(q, {10 * i, 10 * j}));}}
        if (rng() % 2) { reverse(rings[0].begin(), rings[0].end()); }
        if (t % 5 == 4) { for (auto &r : rings) { r = shifted(r, {C - 10 * w, -C}); }}
        // Same-orientation holes reach the Naive form only in the final phase.
        bool opposite = true;
        for (int i = 1; i < int(rings.size()); ++i) { opposite &= (signedArea2(rings[i]) > 0) != (signedArea2(rings[0]) > 0); }
        verifyRaster<I>(rings, opposite);}
    phase = "raster tall thin";
    lng H = rounds >= 100 ? 1000000 : 20000;
    vector<array<lng, 3>> column;
    for (lng y = 0; y <= H; ++y) { column.push_back({y - C, C - 1, C}); }
    input = {{C - 1, -C}, {C, -C}, {C, H - C}, {C - 1, H - C}};
    require(I::rasterizePolygonOf(input) == column && I::rasterizePolygonOf(input, false).empty(), "tall unit-width column");
    lng R = rounds >= 100 ? 50000 : 5000;
    verifyRaster<I>({{{0, 0}, {3, 0}, {23, R}, {20, R}}});
    // Either orientation is in the domain: a hole wound like its outer ring stays a hole.
    phase = "raster same-orientation holes";
    verifyRaster<I>({{{0, 0}, {4, 0}, {4, 4}, {0, 4}}, {{1, 1}, {3, 1}, {3, 3}, {1, 3}}});
    verifyRaster<I>({{{0, 0}, {0, 8}, {8, 8}, {8, 0}}, {{2, 2}, {2, 5}, {5, 2}}, {{6, 6}, {7, 6}, {7, 7}}});
    std::cout << "PASS raster rows compared=" << rasterRows << '\n';}
void invalid(const string &name) {
    if (name == "pick-empty") { (void)latticeInterior(vector<point>{}); }
    if (name == "pick-collinear") { (void)latticeInterior(vector<point>{{0, 0}, {1, 0}, {2, 0}}); }
    if (name == "holes-empty") { (void)latticeInterior(vector<vector<point>>{}); }
    if (name == "holes-orientation") { (void)latticeInterior(vector<vector<point>>{{{0, 0}, {0, 4}, {4, 4}, {4, 0}}}); }
    if (name == "holes-flat") { (void)latticeInterior(vector<vector<point>>{{{0, 0}, {4, 0}, {4, 4}, {0, 4}}, {{1, 1}, {2, 2}, {3, 3}}}); }
    if (name == "holes-zero-total") { (void)latticeInterior(vector<vector<point>>{{{0, 0}, {2, 0}, {2, 2}, {0, 2}}, {{0, 2}, {2, 2}, {2, 0}, {0, 0}}}); }
    if (name == "holes-negative-total") { (void)latticeInterior(vector<vector<point>>{{{0, 0}, {2, 0}, {2, 2}, {0, 2}}, {{0, 4}, {4, 4}, {4, 0}, {0, 0}}}); }
    if (name == "cut-singleton") { (void)polygonCutApprox(vector<point>{{0, 0}, {1, 0}, {0, 1}}, point{}, point{}); }
    if (name == "lattice-bound") { (void)latticeBoundary(vector<point>{{1000000001, 0}}); }
    if (name == "raster-large") { (void)rasterizePolygon(vector<point>{{0, 0}, {1000000001, 0}, {0, 1}}); }
    if (name == "raster-naive-large") { (void)rasterizePolygonNaive(vector<point>{{0, 0}, {1, 0}, {0, 1000000001}}); }
    if (name == "raster-naive-large-x") { (void)rasterizePolygonNaive(vector<point>{{0, 0}, {1000000001, 0}, {0, 1}}); }
    if (name == "raster-naive-negative-x") { (void)rasterizePolygonNaive(vector<point>{{0, 0}, {0, 1}, {-1000000001, 0}}); }
    if (name == "raster-naive-negative-y") { (void)rasterizePolygonNaive(vector<point>{{0, 0}, {0, -1000000001}, {1, 0}}); }
    if (name == "raster-wide") { (void)rasterizePolygon(vector<Point2<lll>>{{0, lll(1) << 64}, {4, lll(1) << 64}, {2, (lll(1) << 64) + 3}}); }
    if (name == "raster-naive-min") { (void)rasterizePolygonNaive(vector<Point2<lll>>{{0, 0}, {std::numeric_limits<lll>::min(), 0}, {0, 1}}); }
    if (name == "lattice-min") { (void)latticeBoundary(vector<Point2<lll>>{{0, 0}, {std::numeric_limits<lll>::min(), 0}}); }
    if (name == "raster-small") { (void)rasterizePolygon(vector<vector<point>>{{{0, 0}, {1, 0}, {0, 1}}, {{5, 5}, {6, 5}, {5, -1000000001}}}, false); }
    std::exit(2);}
// Every phase below for one implementation, from the same seed.
template<typename I> void suite(const string &mode) {
    impl = I::NAME; std::mt19937_64 rng(seed);
    int rounds = mode == "quick" ? 15 : mode == "full" ? 180 : 1400;
    phase = "histogram cells";
    for (int t = 0; t < rounds; ++t) {
        int n = 1 + int(rng() % 8); vector<int> h(n); Cells cells;
        for (int x = 0; x < n; ++x) { h[x] = 1 + int(rng() % 8); for (int y = 0; y < h[x]; ++y) { cells.insert({x, y}); }}
        input = histogram(h); verifyCells<I>(input, cells, 8);
        RationalPoint2 a, b; (void)I::centroidExactOf(input, a); reverse(input.begin(), input.end()); (void)I::centroidExactOf(input, b);
        require(a == b && I::polygonWindingOf(input, point{1, -1}).winding == 0, "orientation invariant centroid");}
    phase = "exhaustive small histograms";
    int limit = mode == "quick" ? 2 : 4;
    for (int n = 1, count = 3; n <= limit; ++n, count *= 3) {
        for (int mask = 0; mask < count; ++mask) {
            vector<int> h(n); Cells small; int code = mask;
            for (int x = 0; x < n; ++x) {
                h[x] = code % 3 + 1; code /= 3;
                for (int y = 0; y < h[x]; ++y) { small.insert({x, y}); }}
            input = histogram(h); verifyCells<I>(input, small, 4);}}
    phase = "long wide walk";
    vector<point> walk; int copies = mode == "quick" ? 20 : mode == "full" ? 10000 : 100000;
    const lng c = 1000000000;
    for (int i = 0; i < copies; ++i) { walk.insert(walk.end(), {{c, c}, {c, -c}, {-c, c}}); }
    auto wide = I::polygonMomentsOf(walk); RationalPoint2 center;
    require(wide.area2 == -lll(4) * c * c * copies && wide.x6 == -lll(4) * c * c * c * copies && wide.y6 == wide.x6, "wide accumulated moments");
    require(I::centroidExactOf(walk, center) && center == RationalPoint2(c, c, 3), "wide accumulated centroid");
    require(I::polygonWindingOf(walk, point{1, 1}).winding == -copies, "large winding multiplicity");
    phase = "holes cells";
    vector<vector<point>> rings{{{0, 0}, {8, 0}, {8, 8}, {0, 8}}, {{1, 1}, {1, 3}, {3, 3}, {3, 1}}, {{5, 4}, {5, 7}, {7, 7}, {7, 4}}};
    Cells cells;
    for (int x = 0; x < 8; ++x) { for (int y = 0; y < 8; ++y) {
        if (!((1 <= x && x < 3 && 1 <= y && y < 3) || (5 <= x && x < 7 && 4 <= y && y < 7))) { cells.insert({x, y}); }}}
    input = rings[0]; verifyCells<I>(rings, cells, 8);
    verifyRaster<I>(rings);
    raster<I>(rng, rounds);
    phase = "triangle barycenter";
    for (int t = 0; t < rounds; ++t) {
        vector<point> tri;
        for (int k = 0; k < 3; ++k) { tri.push_back({lng(rng() % 2000000001) - 1000000000, lng(rng() % 2000000001) - 1000000000}); }
        input = tri; RationalPoint2 c;
        if (!I::centroidExactOf(tri, c)) { continue; }
        require(c == RationalPoint2(lll(tri[0].x) + tri[1].x + tri[2].x, lll(tri[0].y) + tri[1].y + tri[2].y, 3), "triangle vertex mean");}}
int main(int argc, char **argv) {
    string mode = "full";
    for (int i = 1; i < argc; ++i) {
        string a = argv[i]; if (a == "--mode") { mode = argv[++i]; }
        else if (a == "--seed") { seed = std::stoull(argv[++i]); }
        else if (a == "--invalid") { invalid(argv[++i]); }}
    printing(); liteHead(); orientation(mode == "quick" ? 15 : mode == "full" ? 180 : 1400);
    basic<Full>(); basic<Lite>();
    suite<Full>(mode); suite<Lite>(mode);
    std::cout << "PASS polygon seed=" << seed << " mode=" << mode << " checks=" << checks << '\n';}
