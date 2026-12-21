#include "../../01-Core/01-template.hpp"
// A stream << for lll, declared before the geometry header, makes RationalPoint2 and LinearIntersection2 writable; the polygon
// tester checks the other branch, where neither is.
ostream &operator<<(ostream &os, lll n);
#include "../../03-Geometry/002-line_segment.hpp"
#include "../../03-Geometry/002-line_segment_lite.hpp"

namespace {
    using Kind = IntersectionKind;
    ulng seed = 20260927;
    string mode = "full", context;
    lng checks = 0;
    string show(lll n) {
        if (!n) { return "0"; }
        bool neg = n < 0; ulll u = neg ? ulll(0) - ulll(n) : ulll(n); string s;
        while (u) { s += char('0' + u % 10); u /= 10; }
        if (neg) { s += '-'; } reverse(s.begin(),s.end()); return s;}
    string show(point p) { return "(" + show(p.x) + "," + show(p.y) + ")"; }
    string show(Linear2 s) { return std::to_string(int(s.kind)) + ":" + show(s.a) + "->" + show(s.b); }
    string show(RationalPoint2 p) { return "(" + show(p.x) + "," + show(p.y) + ")/" + show(p.d); }
    void require(bool ok, const string &operation, const string &want = "true", const string &got = "false") {
        ++checks;
        if (!ok) { throw std::runtime_error(context + " operation=" + operation + " expected=" + want + " actual=" + got); }}
    void close(long double got, long double want, const string &operation, long double scale = 1) {
        // 2e-15 absolute/relative allowance includes projection cancellation at
        // the original coordinate scale; fixtures use 80-decimal-digit roots.
        long double error = 2e-15L * max({1.L, std::abs(want), scale});
        std::ostringstream a, b; a << std::setprecision(22) << got; b << std::setprecision(22) << want;
        require(std::isfinite(got) && std::abs(got - want) <= error, operation, b.str(), a.str());}
    void relative(long double got, long double want, const string &operation) {
        // Correctly rounded toLongDouble, then sqrt: about one ulp in all.
        long double error = 4 * std::numeric_limits<long double>::epsilon() * want;
        std::ostringstream a, b; a << std::setprecision(22) << got; b << std::setprecision(22) << want;
        require(std::isfinite(got) && std::abs(got - want) <= error, operation, b.str(), a.str());}
    Linear2 make(point a, point b, int kind) { return kind == 0 ? Linear2::segment(a,b) : kind == 1 ? Linear2::ray(a,b) : Linear2::line(a,b); }
    lll readWide(istream &in) {
        string s; in >> s; bool neg = !s.empty() && s[0] == '-'; lll x = 0;
        for (int i = neg; i < int(s.size()); ++i) { x = 10 * x + s[i] - '0'; }
        return neg ? -x : x;}
    struct Reference { Kind kind; RationalPoint2 p; point a,b; };
    // Implementations the shared tests run on. Full calls the header. Lite passes each point as PLite<lll> to the exact forms and
    // as PLite<long double> to the floating ones, a Linear2 as its two points and, where the form takes it, its kind code; it
    // requires the form's result to equal the full operation's (linearDistanceApprox within relative) and returns it.
    template<typename W, bool K, typename T> tuple<PLite<W>> lite(Point2<T> p) { return {PLite<W>{W(p.x), W(p.y)}}; }
    template<typename W, bool K> auto lite(Linear2 s) {
        if constexpr (K) { return std::tuple_cat(lite<W, K>(s.a), lite<W, K>(s.b), tuple<int>{int(s.kind)}); }
        else { return std::tuple_cat(lite<W, K>(s.a), lite<W, K>(s.b)); }}
    template<typename W, bool K, typename X> requires std::is_arithmetic_v<X> tuple<W> lite(X x) { return {W(x)}; }
    template<typename X> requires std::is_arithmetic_v<X> bool agree(X want, X got) { return want == got; }
    template<typename T, typename U> bool agree(Point2<T> want, PLite<U> got) { return want.x == got.x && want.y == got.y; }
    template<typename X, typename Y, size_t N> bool agree(const array<X, N> &want, const array<Y, N> &got) {
        for (size_t i = 0; i < N; ++i) {
            if (!agree(want[i], got[i])) { return false; }}
        return true;}
    bool agree(pair<Kind, dpoint> want, pair<int, PLite<long double>> got) {
        return int(want.first) == got.first && agree(want.second, got.second);}
    bool agree(const Rational<lll> &want, pair<lll, lll> got) { return want.num == got.first && want.den == got.second; }
    bool agree(const LinearIntersection2 &want, const LinearIntersectionLite<lll> &got) {
        if (int(want.kind) != got.kind) { return false; }
        if (got.kind == 0) { return true; }
        if (got.kind == 1) { return got.d > 0 && want.p == RationalPoint2(got.p.x, got.p.y, got.d); }
        return agree(want.overlap.a, got.p) && agree(want.overlap.b, got.q) && int(want.overlap.kind) == got.kind - 2;}
    template<typename X, typename Y> X matchFull(const X &want, const Y &got, const string &operation) {
        if constexpr (std::is_same_v<X, long double>) {
            if (operation == "linearDistanceApprox") { relative(got, want, operation + "Lite against " + operation); return got; }}
        require(agree(want, got), operation + "Lite equals " + operation, "the full result", "a different Lite result");
        return want;}
#define FULL(op, form, W, K) template<typename... A> static auto op(A... a) { return ::op(a...); }
#define LITE(op, form, W, K) template<typename... A> static auto op(A... a) { \
        return matchFull(::op(a...), std::apply([](auto... x) { return form(x...); }, std::tuple_cat(lite<W, K>(a)...)), #op); }
#define FORMS(F) F(contains, containsLite, lll, true) F(parallel, parallelLite, lll, false) \
    F(orthogonal, orthogonalLite, lll, false) F(collinear, collinearLite, lll, false) F(ccw, ccwLite, lll, true) \
    F(intersect, intersectLite, lll, true) F(linearDistance2, linearDistance2Lite, lll, true) \
    F(projectLineApprox, projectLineApproxLite, long double, true) \
    F(reflectLineApprox, reflectLineApproxLite, long double, true) \
    F(reflectDirectionApprox, reflectDirectionApproxLite, long double, true) \
    F(signedLineDistanceApprox, signedLineDistanceApproxLite, long double, true) \
    F(lineDistanceApprox, lineDistanceApproxLite, long double, true) F(shiftLineApprox, shiftLineApproxLite, long double, true) \
    F(lineFromEquationApprox, lineFromEquationApproxLite, long double, true) \
    F(lineEquationApprox, lineEquationApproxLite, long double, true) \
    F(pointAlongApprox, pointAlongApproxLite, long double, true) \
    F(angleBisectorApprox, angleBisectorApproxLite, long double, true) \
    F(lineIntersectionApprox, lineIntersectionApproxLite, long double, true) \
    F(pointSegmentDistanceApprox, pointSegmentDistanceApproxLite, long double, true) \
    F(closestPointOnSegmentApprox, closestPointOnSegmentApproxLite, long double, true) \
    F(segmentsCross, segmentsCrossLite, lll, true) F(segmentDistanceApprox, segmentDistanceApproxLite, long double, true) \
    F(linearDistanceApprox, linearDistanceApproxLite, lll, true)
    struct Full {
        static constexpr const char *PASS = "PASS ";
        FORMS(FULL)
    };
    struct Lite {
        static constexpr const char *PASS = "PASS Lite ";
        FORMS(LITE)
    };
#undef FORMS
#undef LITE
#undef FULL
    template<typename I> void compare(LinearIntersection2 got, const Reference &want) {
        require(got.kind == want.kind, "intersection kind", std::to_string(int(want.kind)), std::to_string(int(got.kind)));
        if (want.kind == Kind::Empty) { return; }
        if (want.kind == Kind::Point) {
            require(got.p == want.p, "exact rational crossing", show(want.p), show(got.p));
            require(got.p.d > 0 && std::gcd(std::gcd(got.p.x < 0 ? -got.p.x : got.p.x, got.p.y < 0 ? -got.p.y : got.p.y), got.p.d) == 1,
                    "canonical rational normalization");
            close(got.p.approx().x, static_cast<long double>(want.p.x) / static_cast<long double>(want.p.d), "rational approximate x");
            close(got.p.approx().y, static_cast<long double>(want.p.y) / static_cast<long double>(want.p.d), "rational approximate y"); return;}
        LinearKind kind = want.kind == Kind::Line ? LinearKind::Line : want.kind == Kind::Ray ? LinearKind::Ray : LinearKind::Segment;
        require(got.overlap.kind == kind, "overlap kind");
        if (want.kind != Kind::Line) { require(got.overlap.a == want.a, "overlap origin",show(want.a),show(got.overlap.a)); }
        if (want.kind == Kind::Segment) { require(got.overlap.b == want.b, "overlap endpoint",show(want.b),show(got.overlap.b)); }
        else {
            point u = want.b - want.a, v = got.overlap.b - got.overlap.a;
            require(cross(u,v) == 0 && v != point{}, "overlap direction parallel");
            if (want.kind == Kind::Ray) { require(dot(u,v) > 0, "ray forward direction"); }
            else { require(!orient(want.a,want.b,got.overlap.a), "coincident output line"); }}
        require(I::intersect(got.overlap,got.overlap).kind == got.kind, "overlap remains a valid input");}
    template<typename I> void intersectionFixture(istream &in) {
        Linear2 s,t; int sk,tk,k,bits; Reference want{};
        in >> s.a.x >> s.a.y >> s.b.x >> s.b.y >> sk >> t.a.x >> t.a.y >> t.b.x >> t.b.y >> tk >> k;
        s = make(s.a,s.b,sk); t = make(t.a,t.b,tk); want.kind = Kind(k);
        want.p.x = readWide(in); want.p.y = readWide(in); want.p.d = readWide(in);
        in >> want.a.x >> want.a.y >> want.b.x >> want.b.y >> bits;
        context = "s=" + show(s) + " t=" + show(t);
        compare<I>(I::intersect(s,t),want); compare<I>(I::intersect(t,s),want);
        require(I::parallel(s,t) == bool(bits & 1), "parallel including zero direction"); bits >>= 1;
        require(I::collinear(s,t) == bool(bits & 1) && I::collinear(t,s) == bool(bits & 1), "collinearity symmetric degeneracies"); bits >>= 1;
        int seg = bits;
        for (point p : {s.a,s.b,t.a,t.b,point{}}) {
            require(I::contains(s,p) == bool(bits & 1), "contains " + show(p)); bits >>= 1;
            require(I::contains(Linear2::segment(s.a,s.b),p) == bool(bits & 1), "segment builder contains " + show(p)); bits >>= 1;}
        require(I::orthogonal(s,t) == bool(bits & 1) && I::orthogonal(t,s) == bool(bits & 1), "orthogonal including zero direction");
        // Integral contact gives exactly 0: the oracle's segment bits, its segment-pair kind and an lll collinearity test.
        bits = seg;
        for (point p : {s.a,s.b,t.a,t.b,point{}}) {
            bits >>= 1;
            require((I::pointSegmentDistanceApprox(p,s.a,s.b) == 0) == bool(bits & 1), "point segment distance exactly 0 on contact " + show(p));
            bits >>= 1;
            if (s.a != s.b) {
                lll c = lll(s.b.x - s.a.x) * (p.y - s.a.y) - lll(s.b.y - s.a.y) * (p.x - s.a.x);
                require((I::signedLineDistanceApprox(p,s.a,s.b) == 0) == !c, "signed line distance exactly 0 on the line " + show(p));}}
        if (sk == 0 && tk == 0) {
            require((I::segmentDistanceApprox(s.a,s.b,t.a,t.b) == 0) == (want.kind != Kind::Empty), "segment distance exactly 0 on contact");}
        if (s.a != s.b && t.a != t.b) {
            auto k = canonicalLine(s), l = canonicalLine(t);
            require((k == l) == I::collinear(s,t), "canonical line keys equal iff same supporting line");
            require(std::gcd(k[0],k[1]) == 1 && (k[1] > 0 || (k[1] == 0 && k[0] > 0)), "canonical line normalization");
            for (point p : {s.a,s.b}) { require(lll(k[0]) * p.x + lll(k[1]) * p.y == k[2], "canonical line passes through endpoints"); }}}
    template<typename I> void ccwFixture(istream &in) {
        point a,b,c; int code;
        in >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> code;
        context = "a=" + show(a) + " b=" + show(b) + " c=" + show(c);
        require(I::ccw(a,b,c) == code,"five-way ccw",std::to_string(code),std::to_string(I::ccw(a,b,c)));
        require(I::ccw(b,a,c) == -code,"ccw reversal negates every code",std::to_string(-code),std::to_string(I::ccw(b,a,c)));}
    template<typename I, typename T> void lineCase(Point2<T> a, Point2<T> b, Point2<T> c, Point2<T> d, int kind, long double x, long double y, const string &type) {
        long double scale = max(std::abs(x),std::abs(y));
        for (Point2<T> p : {a,b,c,d}) { scale = max({scale,std::abs(static_cast<long double>(p.x)),std::abs(static_cast<long double>(p.y))}); }
        for (auto [p,q,r,s] : {array{a,b,c,d},array{c,d,a,b},array{b,a,d,c}}) {
            auto [k,z] = I::lineIntersectionApprox(p,q,r,s);
            require(int(k) == kind,type + " line intersection kind",std::to_string(kind),std::to_string(int(k)));
            if (k == Kind::Point) { close(z.x,x,type + " line crossing x",scale); close(z.y,y,type + " line crossing y",scale); }
            else { require(z == dpoint{},type + " parallel result carries the zero point"); }}}
    template<typename I> void lineFixture(istream &in) {
        point a,b,c,d; int kind; long double x,y;
        in >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> d.x >> d.y >> kind >> x >> y;
        context = "a=" + show(a) + " b=" + show(b) + " c=" + show(c) + " d=" + show(d);
        lineCase<I>(a,b,c,d,kind,x,y,"lng");
        lineCase<I>(a.cast<int>(),b.cast<int>(),c.cast<int>(),d.cast<int>(),kind,x,y,"int");
        lineCase<I>(a.cast<double>(),b.cast<double>(),c.cast<double>(),d.cast<double>(),kind,x,y,"double");
        lineCase<I>(a.cast<long double>(),b.cast<long double>(),c.cast<long double>(),d.cast<long double>(),kind,x,y,"long double");}
    template<typename I> void realLineFixture(istream &in) {
        Point2<double> a,b,c,d; int kind; long double x,y;
        in >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> d.x >> d.y >> kind >> x >> y;
        std::ostringstream os; os << std::setprecision(17);
        for (Point2<double> p : {a,b,c,d}) { os << "(" << p.x << "," << p.y << ")"; }
        context = "real " + os.str();
        lineCase<I>(a,b,c,d,kind,x,y,"double");
        lineCase<I>(a.cast<long double>(),b.cast<long double>(),c.cast<long double>(),d.cast<long double>(),kind,x,y,"long double");}
    template<typename I> void distanceFixture(istream &in) {
        Linear2 s,t; int sk,tk; long double root;
        in >> s.a.x >> s.a.y >> s.b.x >> s.b.y >> sk >> t.a.x >> t.a.y >> t.b.x >> t.b.y >> tk;
        lll num = readWide(in), den = readWide(in); in >> root;
        s = make(s.a,s.b,sk); t = make(t.a,t.b,tk);
        context = "s=" + show(s) + " t=" + show(t);
        Rational<lll> q = I::linearDistance2(s,t);
        require(q.num == num && q.den == den,"exact squared linear distance",show(num) + "/" + show(den),show(q.num) + "/" + show(q.den));
        require(q.den > 0 && std::gcd(q.num < 0 ? -q.num : q.num,q.den) == 1,"reduced squared distance");
        require((q.num == 0) == (I::intersect(s,t).kind != Kind::Empty),"zero distance exactly on contact");
        require(I::linearDistance2(t,s) == q,"squared distance symmetry");
        if (s.kind != LinearKind::Ray) { require(I::linearDistance2(make(s.b,s.a,sk),t) == q,"squared distance endpoint reversal"); }
        relative(I::linearDistanceApprox(s,t),root,"rounded linear distance");}
    template<typename I> void metricFixture(istream &in) {
        point p,a,b,c; long double pd,sd,px,py,rx,ry,ld,cx,cy;
        in >> p.x >> p.y >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> pd >> sd >> px >> py >> rx >> ry >> ld >> cx >> cy;
        context = "p=" + show(p) + " a=" + show(a) + " b=" + show(b) + " c=" + show(c);
        close(I::pointSegmentDistanceApprox(p,a,b),pd,"point segment distance");
        close(I::pointSegmentDistanceApprox(p.cast<double>(),a.cast<double>(),b.cast<double>()),pd,"double point segment distance");
        close(I::segmentDistanceApprox(p,a,b,c),sd,"segment segment distance");
        close(I::segmentDistanceApprox(c,b,a,p),sd,"segment distance reversal and symmetry");
        long double cs = max({1.L,std::abs(static_cast<long double>(p.x)),std::abs(static_cast<long double>(p.y)),
                             std::abs(static_cast<long double>(a.x)),std::abs(static_cast<long double>(a.y))});
        for (dpoint z : {I::closestPointOnSegmentApprox(p,a,b),I::closestPointOnSegmentApprox(p.cast<long double>(),a.cast<long double>(),b.cast<long double>()),
                         I::closestPointOnSegmentApprox(p.cast<double>(),a.cast<double>(),b.cast<double>())}) {
            close(z.x,cx,"closest segment point x",cs); close(z.y,cy,"closest segment point y",cs);}
        if (a == b) { require(I::closestPointOnSegmentApprox(p,a,b) == a.cast<long double>(),"closest point of a singleton segment"); return; }
        dpoint q = I::projectLineApprox(p,a,b), r = I::reflectLineApprox(p,a,b);
        long double scale = max({1.L,std::abs(static_cast<long double>(p.x)),std::abs(static_cast<long double>(p.y)),
                                std::abs(static_cast<long double>(a.x)),std::abs(static_cast<long double>(a.y))});
        close(q.x,px,"projection x",scale); close(q.y,py,"projection y",scale);
        close(r.x,rx,"reflection x",scale); close(r.y,ry,"reflection y",scale);
        close(I::signedLineDistanceApprox(p,a,b),ld,"signed left-positive line distance");
        close(I::signedLineDistanceApprox(p,b,a),-ld,"line orientation reversal");
        dpoint pp = p.cast<long double>(), aa = a.cast<long double>(), bb = b.cast<long double>();
        dpoint qq = I::projectLineApprox(pp,aa,bb), rr = I::reflectLineApprox(pp,aa,bb);
        close(qq.x,px,"floating projection x",scale); close(qq.y,py,"floating projection y",scale);
        close(rr.x,rx,"floating reflection x",scale); close(rr.y,ry,"floating reflection y",scale);
        close(I::signedLineDistanceApprox(pp,aa,bb),ld,"floating signed line distance");
        auto [A,B,K] = I::lineEquationApprox(a,b);
        close(A * pp.x + B * pp.y - K,ld,"line equation residual is the signed distance",scale);}
    template<typename I> void crossFixture(istream &in) {
        point a,b,c,d; int ok;
        in >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> d.x >> d.y >> ok;
        context = "a=" + show(a) + " b=" + show(b) + " c=" + show(c) + " d=" + show(d);
        for (auto [p,q,r,s] : {array{a,b,c,d},array{c,d,a,b},array{b,a,d,c}}) {
            require(I::segmentsCross(p,q,r,s) == bool(ok),"proper crossing",std::to_string(ok),std::to_string(!ok));}
        if (ok) { require(I::segmentDistanceApprox(a,b,c,d) == 0,"crossing segments at distance 0"); }}
    void bresenhamFixture(istream &in) {
        point a,b; lng n; int tie;
        in >> a.x >> a.y >> b.x >> b.y >> n >> tie;
        vector<point> want(n + 1);
        for (point &p : want) { in >> p.x >> p.y; }
        context = "a=" + show(a) + " b=" + show(b);
        auto got = bresenhamLine(a,b);
        require(got == want,"Bresenham points",std::to_string(n + 1) + " formula points",std::to_string(got.size()) + " points");
        for (int i = 1; i < int(got.size()); ++i) {
            require(max(abs(got[i].x - got[i - 1].x),abs(got[i].y - got[i - 1].y)) == 1,"Bresenham 8-connected unit steps");}
        if (!tie) {
            auto back = bresenhamLine(b,a); reverse(back.begin(),back.end());
            require(back == want,"Bresenham reversal without ties");}}
    template<typename T> void ddaCase(Point2<T> a, Point2<T> b, const vector<point> &want, const string &type) {
        require(ddaLineApprox(a,b) == want,type + " DDA points");}
    void ddaFixture(istream &in) {
        int integral; double ax,ay,bx,by; lng n;
        in >> integral >> ax >> ay >> bx >> by >> n;
        vector<point> want(n + 1);
        for (point &p : want) { in >> p.x >> p.y; }
        std::ostringstream os; os << std::setprecision(17) << "(" << ax << "," << ay << ")->(" << bx << "," << by << ")";
        context = "dda " + os.str();
        Point2<double> a{ax,ay}, b{bx,by};
        ddaCase(a,b,want,"double"); ddaCase(a.cast<long double>(),b.cast<long double>(),want,"long double");
        if (double(float(ax)) == ax && double(float(ay)) == ay && double(float(bx)) == bx && double(float(by)) == by) {
            ddaCase(a.cast<float>(),b.cast<float>(),want,"float");}
        if (integral) {
            ddaCase(a.cast<lng>(),b.cast<lng>(),want,"lng"); ddaCase(a.cast<int>(),b.cast<int>(),want,"int");}}
    // Relative check at the scale the operation's rounding allows; exponents reach the long double extremes.
    void wide(long double got, long double want, long double scale, const string &operation) {
        long double error = 64 * std::numeric_limits<long double>::epsilon() * max(std::abs(want),scale);
        std::ostringstream a, b; a << std::setprecision(22) << got; b << std::setprecision(22) << want;
        require(std::isfinite(got) && std::abs(got - want) <= error, operation, b.str(), a.str());}
    template<typename I> void extremeFixture(istream &in) {
        array<dpoint,3> q; array<lng,9> raw{};
        for (int i = 0; i < 3; ++i) {
            in >> raw[3 * i] >> raw[3 * i + 1] >> raw[3 * i + 2];
            int e = int(raw[3 * i + 2]);
            q[i] = {std::ldexp(static_cast<long double>(raw[3 * i]),e),std::ldexp(static_cast<long double>(raw[3 * i + 1]),e)};}
        long double px,py,rx,ry,ld,sd,cx,cy,dx,dy; int rd;
        in >> px >> py >> rx >> ry >> ld >> sd >> cx >> cy >> rd >> dx >> dy;
        context = "scaled";
        for (lng z : raw) { context += " " + show(z); }
        auto [p,a,b] = q;
        long double v = normApprox(p - a), s = max({std::abs(a.x),std::abs(a.y),v});
        dpoint z = I::projectLineApprox(p,a,b);
        wide(z.x,px,s,"extreme projection x"); wide(z.y,py,s,"extreme projection y");
        z = I::reflectLineApprox(p,a,b); s = max({s,std::abs(p.x),std::abs(p.y)});
        wide(z.x,rx,s,"extreme reflection x"); wide(z.y,ry,s,"extreme reflection y");
        wide(I::signedLineDistanceApprox(p,a,b),ld,v,"extreme signed line distance");
        wide(I::pointSegmentDistanceApprox(p,a,b),sd,v,"extreme point segment distance");
        z = I::closestPointOnSegmentApprox(p,a,b);
        wide(z.x,cx,s,"extreme closest point x"); wide(z.y,cy,s,"extreme closest point y");
        if (rd) {
            z = I::reflectDirectionApprox(p,a,b); long double t = max(std::abs(p.x),std::abs(p.y));
            wide(z.x,dx,t,"extreme reflected direction x"); wide(z.y,dy,t,"extreme reflected direction y");}}
    template<typename I, typename T> void unitCase(Point2<T> p, Point2<T> a, Point2<T> b, long double d, const array<long double,11> &w, long double scale) {
        auto [nx,ny,ax,ay,s0x,s0y,s1x,s1y,k,ld,unused] = w; (void)unused;
        dpoint pp = p.template cast<long double>(), u = (b - a).template cast<long double>();
        auto perpendicular = perpendicularLineApprox(p,a,b);
        require(perpendicular[0] == pp && perpendicular[1] == pp + dpoint{-u.y,u.x},"perpendicular line through p along perp(b - a)");
        auto e = I::lineEquationApprox(a,b);
        close(e[0],nx,"line equation A"); close(e[1],ny,"line equation B"); close(e[2],k,"line equation K",scale);
        close(e[0] * pp.x + e[1] * pp.y - e[2],ld,"line equation residual",scale);
        dpoint z = I::pointAlongApprox(a,b,d);
        long double sd = scale + std::abs(d);
        close(z.x,ax,"point along x",sd); close(z.y,ay,"point along y",sd);
        auto sh = I::shiftLineApprox(a,b,d);
        close(sh[0].x,s0x,"shifted line first x",sd); close(sh[0].y,s0y,"shifted line first y",sd);
        close(sh[1].x,s1x,"shifted line second x",sd); close(sh[1].y,s1y,"shifted line second y",sd);
        auto sl = lineFromSlopeApprox(p,d);
        require(sl[0] == pp && sl[1] == pp + dpoint{1,d} && (sl[1].y - sl[0].y) / (sl[1].x - sl[0].x) == d,"slope line through p with direction (1, m)");}
    template<typename I> void unitFixture(istream &in) {
        point p,a,b; long double d; array<long double,11> w{};
        in >> p.x >> p.y >> a.x >> a.y >> b.x >> b.y >> d;
        for (int i = 0; i < 10; ++i) { in >> w[i]; }
        context = "p=" + show(p) + " a=" + show(a) + " b=" + show(b);
        long double scale = 1;
        for (point q : {p,a,b}) { scale = max({scale,std::abs(static_cast<long double>(q.x)),std::abs(static_cast<long double>(q.y))}); }
        unitCase<I>(p,a,b,d,w,scale);
        unitCase<I>(p.cast<long double>(),a.cast<long double>(),b.cast<long double>(),d,w,scale);
        unitCase<I>(p.cast<double>(),a.cast<double>(),b.cast<double>(),d,w,scale);
        // A x + B y = C through a with (A, B) = perp(b - a): both returned points satisfy it and the line runs along b - a.
        long double A = static_cast<long double>(a.y - b.y), B = static_cast<long double>(b.x - a.x), C = A * static_cast<long double>(a.x) + B * static_cast<long double>(a.y);
        auto l = I::lineFromEquationApprox(A,B,C);
        dpoint t = l[1] - l[0];
        close(t.x,w[1],"equation line unit direction x",scale); close(t.y,-w[0],"equation line unit direction y",scale);
        for (dpoint q : l) { close((A * q.x + B * q.y - C) / std::hypot(A,B),0,"equation line point satisfies the equation",scale); }}
    void gridFixture(istream &in) {
        point a,b; lng lattice,cells;
        in >> a.x >> a.y >> b.x >> b.y >> lattice >> cells;
        context = "a=" + show(a) + " b=" + show(b);
        require(latticeOnSegment(a,b) == lattice && latticeOnSegment(b,a) == lattice, "lattice points on segment", std::to_string(lattice), std::to_string(latticeOnSegment(a,b)));
        require(gridCellsCrossed(a,b) == cells && gridCellsCrossed(b,a) == cells, "grid cells crossed", std::to_string(cells), std::to_string(gridCellsCrossed(a,b)));}
    template<typename I> void constructionFixture(istream &in) {
        point p,a,b,c; long double ld,mx,my,nx,ny,wx,wy,rx,ry;
        in >> p.x >> p.y >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y >> ld >> mx >> my >> nx >> ny >> wx >> wy >> rx >> ry;
        context = "p=" + show(p) + " a=" + show(a) + " b=" + show(b) + " c=" + show(c);
        long double scale = 0;
        for (point q : {p,a,b,c}) { scale = max({scale,std::abs(static_cast<long double>(q.x)),std::abs(static_cast<long double>(q.y))}); }
        close(I::lineDistanceApprox(a,b,p,c),ld,"distance between lines",scale);
        close(I::lineDistanceApprox(b,a,c,p),ld,"line distance endpoint reversal",scale);
        auto m = perpendicularBisectorApprox(a,b);
        close(m[0].x,mx,"perpendicular bisector midpoint x",scale); close(m[0].y,my,"perpendicular bisector midpoint y",scale);
        close(m[1].x,nx,"perpendicular bisector through x",scale); close(m[1].y,ny,"perpendicular bisector through y",scale);
        require(I::signedLineDistanceApprox(a.cast<long double>(),m[0],m[1]) > 0 && I::signedLineDistanceApprox(b.cast<long double>(),m[0],m[1]) < 0, "bisector keeps a on the left");
        auto w = I::angleBisectorApprox(a,p,b);
        close(w[0].x,static_cast<long double>(p.x),"angle bisector vertex x"); close(w[0].y,static_cast<long double>(p.y),"angle bisector vertex y");
        // Two returned points carry direction error ~ulp(coordinate) / arm length.
        long double arm = max(distanceApprox(a,p),distanceApprox(b,p)), conditioning = max(1.L,scale / arm);
        require(distanceApprox(w[0],w[1]) >= std::sqrt(2.L) * arm * (1 - 1e-15L),"angle bisector second point at least the longer arm away");
        dpoint e = unitApprox(w[1] - w[0]);
        close(e.x,wx,"angle bisector unit direction x",conditioning); close(e.y,wy,"angle bisector unit direction y",conditioning);
        dpoint r = I::reflectDirectionApprox(p,a,b);
        close(r.x,rx,"reflected direction x",scale); close(r.y,ry,"reflected direction y",scale);
        dpoint pp = p.cast<long double>(), aa = a.cast<long double>(), bb = b.cast<long double>(), cc = c.cast<long double>();
        close(I::lineDistanceApprox(aa,bb,pp,cc),ld,"floating distance between lines",scale);
        e = unitApprox(I::angleBisectorApprox(aa,pp,bb)[1] - pp);
        close(e.x,wx,"floating angle bisector x",conditioning); close(e.y,wy,"floating angle bisector y",conditioning);
        r = I::reflectDirectionApprox(pp,aa,bb); close(r.x,rx,"floating reflected direction x",scale); close(r.y,ry,"floating reflected direction y",scale);}
    template<typename I> bool equationFixture(istream &in) {
        lng a,b,c; int ok; point p,q; Linear2 res;
        in >> a >> b >> c >> ok >> p.x >> p.y >> q.x >> q.y;
        context = "a=" + show(lll(a)) + " b=" + show(lll(b)) + " c=" + show(lll(c));
        bool got = lineFromEquation(a,b,c,res);
        require(got == bool(ok),"line from equation has two box lattice points",std::to_string(ok),std::to_string(got));
        if (!ok) { return false; }
        require(res.kind == LinearKind::Line && res.a == p && res.b == q,"two lexicographically smallest box lattice points",show(Linear2::line(p,q)),show(res));
        lll g = gcd64(a,b), x = a / g, y = b / g, k = c / g;
        if (y < 0 || (y == 0 && x < 0)) { x = -x; y = -y; k = -k; }
        auto key = canonicalLine(res);
        require(key[0] == x && key[1] == y && key[2] == k,"canonical line round trip",show(x) + "," + show(y) + "," + show(k),
                show(key[0]) + "," + show(key[1]) + "," + show(key[2]));
        require(I::contains(res,p) && I::contains(res,q),"equation line contains its points");
        return true;}
    template<typename I> void fixtures() {
        const char *path = std::getenv("CP_LINE_ORACLE");
        require(path,"Python oracle fixture supplied"); std::ifstream in(path); require(bool(in),"open Python oracle");
        string tag; lng intersections = 0, metrics = 0, grids = 0, constructions = 0, ccws = 0, lines = 0, reals = 0, distances = 0, equations = 0, solvable = 0;
        lng crosses = 0, digital = 0, ddas = 0, extremes = 0, units = 0;
        while (in >> tag) {
            if (tag == "I") { intersectionFixture<I>(in); ++intersections; }
            else if (tag == "C") { ccwFixture<I>(in); ++ccws; }
            else if (tag == "L") { lineFixture<I>(in); ++lines; }
            else if (tag == "R") { realLineFixture<I>(in); ++reals; }
            else if (tag == "D") { distanceFixture<I>(in); ++distances; }
            else if (tag == "M") { metricFixture<I>(in); ++metrics; }
            else if (tag == "G") { gridFixture(in); ++grids; }
            else if (tag == "X") { constructionFixture<I>(in); ++constructions; }
            else if (tag == "E") { solvable += equationFixture<I>(in); ++equations; }
            else if (tag == "S") { crossFixture<I>(in); ++crosses; }
            else if (tag == "B") { bresenhamFixture(in); ++digital; }
            else if (tag == "A") { ddaFixture(in); ++ddas; }
            else if (tag == "U") { extremeFixture<I>(in); ++extremes; }
            else if (tag == "K") { unitFixture<I>(in); ++units; }
            else { throw std::runtime_error("unknown fixture tag " + tag); }
            require(bool(in),"complete Python fixture");}
        require(in.eof() && intersections && metrics && grids && constructions && ccws && lines && reals && distances && solvable && solvable < equations
                && crosses && digital && ddas && extremes && units,"nonempty complete oracle corpus");
        std::cout << I::PASS << "Python Fraction exact topology fixtures=" << intersections << ", 80-digit Decimal metric fixtures=" << metrics
                  << ", enumerated lattice/cell fixtures=" << grids << ", Decimal construction fixtures=" << constructions << '\n';
        std::cout << I::PASS << "implicit-equation ccw fixtures=" << ccws << ", Cramer line fixtures=" << lines << " integral and " << reals
                  << " floating, KKT Fraction distance fixtures=" << distances << '\n';
        std::cout << I::PASS << "modular-inverse equation fixtures=" << equations << " (" << solvable << " with two box lattice points, canonical round trip)\n";
        std::cout << I::PASS << "Fraction crossing fixtures=" << crosses << ", Bresenham formula fixtures=" << digital << ", DDA Fraction fixtures=" << ddas
                  << ", extreme-exponent Fraction fixtures=" << extremes << ", Decimal unit-normal fixtures=" << units << '\n';}
    template<typename I> void values() {
        context = "rational normalization";
        require(RationalPoint2{} == RationalPoint2(0,0,-5),"zero rational");
        require(RationalPoint2(6,-9,-3) == RationalPoint2(-2,3),"negative denominator");
        require(RationalPoint2(point{-2,3}) == RationalPoint2(-2,3),"integral conversion");
        require(RationalPoint2(1,2,3) != RationalPoint2(1,2,4),"rational inequality");
        lll large = std::numeric_limits<lll>::max();
        require(RationalPoint2(large,-large,-large) == RationalPoint2(-1,1),"full lll rational magnitude");
        RationalPoint2 a(large-1,-large+2,large-3), b = a, c = std::move(b);
        require(a == c,"rational copy move");
        close(a.approx().x,1,"full lll approximate x"); close(a.approx().y,-1,"full lll approximate y");
        Linear2 s; require(s.a == point{} && s.b == point{} && s.kind == LinearKind::Segment,"default singleton segment");
        compare<I>(I::intersect(s,s),{Kind::Point,RationalPoint2{}, {}, {}});
        for (point b : {point{},point{2,3}}) {
            array<Linear2,3> made{Linear2::segment({},b),Linear2::ray({},b),Linear2::line({},b)};
            for (int i = 0; i < 3; ++i) {
                require(made[i].kind == LinearKind(i) && made[i].a == point{} && made[i].b == b,"named object factory fields");}}
        dpoint p{.5L,1.25L}, x{-1.5L,.25L}, y{2.5L,.25L};
        close(I::projectLineApprox(p,x,y).x,.5L,"fractional projection"); close(I::reflectLineApprox(p,x,y).y,-.75L,"fractional reflection");
        close(I::signedLineDistanceApprox(p,x,y),1,"fractional signed distance"); close(I::pointSegmentDistanceApprox(p,x,y),1,"fractional segment distance");
        // Pinned rounding (Contracts): inputs where the other endpoint order or the height formula rounds differently.
        point rp{-71,790}, ra{-333,-150}, rb{697,-756};
        require(I::reflectLineApprox(rp,ra,rb) == I::projectLineApprox(rp,ra,rb) * 2.L - rp.cast<long double>(),"reflection rounds through the projection from a");
        point ep{377001817,-651932428}, ea{-981287,-928068}, eb{379445,-141800};
        require(dot(ep - ea,eb - ea) == norm2(eb - ea),"pinned endpoint input projects onto b");
        require(I::pointSegmentDistanceApprox(ep,ea,eb) == normApprox((ep - eb).cast<long double>()),"distance at the far endpoint is the endpoint distance");
        auto metricType = []<typename T>(T) {
            Point2<T> p{3,7}, a{-5,-2}, b{10,4};
            dpoint q = I::projectLineApprox(p,a,b), r = I::reflectLineApprox(p,a,b);
            close(q.x,5,"alternate coordinate type projection x"); close(q.y,2,"alternate coordinate type projection y");
            close(r.x,7,"alternate coordinate type reflection x"); close(r.y,-3,"alternate coordinate type reflection y");
            close(I::signedLineDistanceApprox(p,a,b),std::sqrt(29.L),"alternate coordinate type line distance");
            close(I::pointSegmentDistanceApprox(p,a,b),std::sqrt(29.L),"alternate coordinate type segment distance");};
        metricType(int(0)); metricType(float(0));
        context = "squared length underflow and overflow";
        for (long double e : {3e-2474L,3e2466L}) {
            // |b - a|^2 leaves the long double range while |b - a| = 5e / 3 does not; the answers do not depend on e.
            dpoint o{}, q{0,1}, s{e,e / 3 * 4};
            long double tight = 8 * std::numeric_limits<long double>::epsilon();
            dpoint z = I::projectLineApprox(q,o,s);
            require(std::abs(I::signedLineDistanceApprox(q,o,s) - .6L) <= tight && std::abs(z.x - .48L) <= tight && std::abs(z.y - .64L) <= tight,"projection and distance at |b - a|^2 out of range");
            z = I::reflectLineApprox(q,o,s);
            require(std::abs(z.x - .96L) <= tight && std::abs(z.y - .28L) <= tight,"reflection at |b - a|^2 out of range");
            z = I::reflectDirectionApprox(q,o,s);
            require(std::abs(z.x - .96L) <= tight && std::abs(z.y - .28L) <= tight,"reflected direction at |b - a|^2 out of range");
            if (e > 1) {
                z = I::closestPointOnSegmentApprox(q,o,s);
                require(std::abs(I::pointSegmentDistanceApprox(q,o,s) - .6L) <= tight && std::abs(z.x - .48L) <= tight && std::abs(z.y - .64L) <= tight,"long segment height");}
            else {
                require(I::closestPointOnSegmentApprox(q,o,s) == s && I::pointSegmentDistanceApprox(q,o,s) == normApprox(q - s),"tiny segment far end");}}
        long double big = std::numeric_limits<long double>::max(), tiny = std::numeric_limits<long double>::min();
        require(I::pointSegmentDistanceApprox(dpoint{},dpoint{},dpoint{big,0}) == 0 && I::pointSegmentDistanceApprox(dpoint{},dpoint{},dpoint{tiny,0}) == 0,"distance from a segment's own end");
        require(I::pointSegmentDistanceApprox(dpoint{1,1},dpoint{},dpoint{big,0}) == 1 && I::signedLineDistanceApprox(dpoint{1,1},dpoint{},dpoint{big,0}) == 1,"height over a maximal segment");
        // dot / l / l is subnormal here: one rounding of 2^(-64) relative.
        dpoint m = I::closestPointOnSegmentApprox(dpoint{1,1},dpoint{},dpoint{big,0});
        require(std::abs(m.x - 1) <= 2 * std::numeric_limits<long double>::epsilon() && m.y == 0,"closest point on a maximal segment");
        context = "unit constructions";
        require(I::lineFromEquationApprox(0,2,6) == array<dpoint,2>{dpoint{0,3},dpoint{1,3}},"equation line y = 3, positive side above, direction +x");
        require(I::lineFromEquationApprox(2,0,-4) == array<dpoint,2>{dpoint{-2,0},dpoint{-2,-1}},"equation line x = -2, positive side right, direction -y");
        require(lineFromSlopeApprox(point{2,-3},.5L) == array<dpoint,2>{dpoint{2,-3},dpoint{3,-2.5L}},"slope line literal");
        require(perpendicularLineApprox(point{1,1},point{0,0},point{3,1}) == array<dpoint,2>{dpoint{1,1},dpoint{0,4}},"perpendicular line literal");
        for (auto [d,x,y] : {array{10.L,7.L,9.L},array{-5.L,-2.L,-3.L}}) {
            dpoint z = I::pointAlongApprox(point{1,1},point{4,5},d);
            close(z.x,x,"point along a 3-4-5 direction x"); close(z.y,y,"point along a 3-4-5 direction y");}
        require(I::shiftLineApprox(point{0,0},point{0,7},2) == array<dpoint,2>{dpoint{-2,0},dpoint{-2,7}},"shift to the left of +y");
        require(I::lineEquationApprox(point{1,1},point{1,9}) == array<long double,3>{-1,0,-1},"unit equation of x = 1 directed +y");
        require(bresenhamLine({5,5},{5,5}) == vector<point>{{5,5}} && ddaLineApprox(point{5,5},point{5,5}) == vector<point>{{5,5}},"singleton digital lines");
        require(ddaLineApprox(dpoint{.25L,.25L},dpoint{.5L,.5L}) == vector<point>{{0,0},{1,1}},"DDA one step below a unit");
        require(ddaLineApprox(dpoint{-1e9L,-1e9L},dpoint{-1e9L + 2,-1e9L}) == vector<point>{{-1000000000,-1000000000},{-999999999,-1000000000},{-999999998,-1000000000}},"DDA at the coordinate bound");
        require(bresenhamLine({1000000000,-1000000000},{999999998,-999999999}) == vector<point>{{1000000000,-1000000000},{999999999,-999999999},{999999998,-999999999}},"Bresenham at the bound, tie away from a");
        context = "lattice extremes";
        require(latticeOnSegment({-1000000000,-1000000000},{1000000000,1000000000}) == 2000000001,"diagonal lattice count");
        require(gridCellsCrossed({-1000000000,-1000000000},{1000000000,1000000000}) == 2000000000,"diagonal cells");
        require(latticeOnSegment({-1000000000,-1000000000},{1000000000,999999999}) == 2,"coprime lattice count");
        require(gridCellsCrossed({-1000000000,-1000000000},{1000000000,999999999}) == 3999999998,"coprime cells");
        require(canonicalLine(Linear2::ray({1000000000,-1000000000},{-1000000000,1000000000})) == array<lng,3>{1,1,0},"extreme canonical line");
        require(canonicalLine(Linear2::segment({-1000000000,1000000000},{1000000000,999999999})) == array<lng,3>{1,2000000000,1999999999000000000},"extreme canonical constant");
        require(I::lineDistanceApprox(point{0,0},point{2,0},point{5,3},point{5,3}) == 3,"point-to-line through singleton second line");
        require(I::lineDistanceApprox(point{0,0},point{2,0},point{5,3},point{4,3}) == 3,"antiparallel lines");
        point lo{-1000000000,1000000000}, hi{1000000000,-1000000000}, top{1000000000,1000000000};
        require(I::linearDistance2(Linear2::segment(lo,hi),Linear2::segment(top,top)) == Rational<lll>(2000000000000000000),"extreme cross squared before reduction");
        require(I::linearDistance2(Linear2::ray(top,{999999999,1000000000}),Linear2::line(lo,{-999999999,1000000000})) == Rational<lll>(0),"rays meet lines on contact");
        require(I::linearDistanceApprox(Linear2::line(lo,hi),Linear2::line({-1000000000,-1000000000},top)) == 0,"crossing diagonals");
        require(I::ccw(lo,hi,lo) == 0 && I::ccw(lo,hi,hi) == 0 && I::ccw(lo,hi,top) == 1 && I::ccw(hi,lo,top) == -1,"ccw extreme endpoints and sides");
        std::cout << I::PASS << "rational normalization, value semantics and fractional floating inputs\n";}
    template<typename X> concept Writable = requires(ostream &os, const X &x) { os << x; };
    static_assert(Writable<RationalPoint2> && Writable<Linear2> && Writable<LinearIntersection2>);
    // The debugView protocol: out(name, value) appends name=value; a value without << through its own hook in braces.
    struct Out {
        std::ostringstream text;
        template<typename V> void operator()(const char *name, const V &v) {
            text << name << '=';
            if constexpr (requires { text << v; }) { text << v; }
            else { text << '{'; debugView(v,*this); text << '}'; }
            text << ';';}
    };
    template<typename X> string printed(const X &x) { std::ostringstream os; os << x; return os.str(); }
    template<typename X> string viewed(const X &x) { Out out; debugView(x,out); return out.text.str(); }
    void printing() {
        context = "printing";
        auto same = [](const string &got, const string &want, const string &what) { require(got == want,what,want,got); };
        RationalPoint2 r(6,-9,-3), wide(lll(1) << 100,1,3);
        same(printed(RationalPoint2{}),"0 0 1","default rational <<"); same(printed(r),"-2 3 1","normalized rational <<");
        same(printed(wide),"1267650600228229401496703205376 1 3","rational << beyond 64 bits");
        same(viewed(RationalPoint2{}),"x=0;y=0;d=1;","default rational hook"); same(viewed(r),"x=-2;y=3;d=1;","rational hook");
        same(printed(Linear2{}),"0 0 0 0 0","default linear <<"); same(printed(Linear2::ray({0,0},{1,1})),"0 0 1 1 1","ray <<");
        same(printed(Linear2::line({-1,2},{3,-4})),"-1 2 3 -4 2","line <<");
        same(viewed(Linear2{}),"a=0 0;b=0 0;kind=0;","default linear hook"); same(viewed(Linear2::ray({0,0},{1,1})),"a=0 0;b=1 1;kind=1;","ray hook");
        LinearIntersection2 cross = intersect(Linear2::segment({0,0},{2,2}),Linear2::segment({0,2},{2,0}));
        LinearIntersection2 overlap = intersect(Linear2::segment({0,0},{2,0}),Linear2::segment({1,0},{3,0}));
        same(printed(LinearIntersection2{}),"0 0 0 1 0 0 0 0 0","empty intersection <<");
        same(printed(cross),"1 1 1 1 0 0 0 0 0","point intersection <<"); same(printed(overlap),"2 0 0 1 1 0 2 0 0","segment intersection <<");
        same(viewed(LinearIntersection2{}),"kind=0;p=0 0 1;overlap=0 0 0 0 0;","empty intersection hook");
        same(viewed(overlap),"kind=2;p=0 0 1;overlap=1 0 2 0 0;","segment intersection hook");
        using P = PLite<lll>;
        same(viewed(LinearIntersectionLite<lll>{}),"kind=0;p={x=0;y=0;};q={x=0;y=0;};d=1;","empty Lite intersection hook");
        same(viewed(intersectLite(P{0,0},P{2,2},0,P{0,2},P{2,0},0)),"kind=1;p={x=8;y=8;};q={x=0;y=0;};d=8;","point Lite intersection hook");
        same(viewed(intersectLite(P{0,0},P{2,0},0,P{1,0},P{3,0},0)),"kind=2;p={x=1;y=0;};q={x=2;y=0;};d=1;","segment Lite intersection hook");
        std::cout << "PASS printing << and debugView literals, the Lite intersection hook alike\n";}
    // The Lite point type every form of the file opens with: each member on lng, the order on both coordinates.
    void liteHead() {
        using P = PLite<lng>; P a{3, -2}, b{-1, 5};
        require(a + b == P{2, 3} && a - b == P{4, -7} && a * 3 == P{9, -6} && a / 2 == P{1, -1} && !(a == b), "PLite arithmetic");
        require(b < a && !(a < b) && P{3, 1} < P{3, 2} && !(P{3, 2} < P{3, 1}) && !(P{4, 0} < P{3, 9}), "PLite order");
        require(a.dot(b) == -13 && a.cross(b) == 13, "PLite dot and cross");
        struct View { string t; void operator()(const char *n, lng x) { t += string(n) + "=" + std::to_string(x) + ";"; } } v;
        debugView(a, v); require(v.t == "x=3;y=-2;", "PLite hook");}
    void invalid(const string &name) {
        point a{}, b{1,1};
        if (name == "zero-denominator") { (void)RationalPoint2(1,2,0); }
        else if (name == "minimum-numerator") { (void)RationalPoint2(std::numeric_limits<lll>::min(),0); }
        else if (name == "minimum-y") { (void)RationalPoint2(0,std::numeric_limits<lll>::min()); }
        else if (name == "minimum-denominator") { (void)RationalPoint2(0,0,std::numeric_limits<lll>::min()); }
        else if (name == "large-coordinate") { (void)intersect(Linear2::line(a,{1000000001,0}),Linear2::line(a,b)); }
        else if (name == "small-coordinate") { (void)contains(Linear2::segment(a,b),{0,-1000000001}); }
        else if (name == "invalid-kind") { (void)contains({a,b,LinearKind(3)},a); }
        else if (name == "invalid-kind-negative") { (void)contains({a,b,LinearKind(-1)},a); }
        else if (name == "parallel-large") { (void)parallel(Linear2::segment(a,{1000000001,0}),Linear2::segment(a,b)); }
        else if (name == "orthogonal-large") { (void)orthogonal(Linear2::segment(a,{1000000001,0}),Linear2::segment(a,b)); }
        else if (name == "collinear-large") { (void)collinear(Linear2::segment(a,b),Linear2::segment(a,{0,1000000001})); }
        else if (name == "projection-singleton") { (void)projectLineApprox(a,a,a); }
        else if (name == "reflection-singleton") { (void)reflectLineApprox(a,a,a); }
        else if (name == "distance-singleton") { (void)signedLineDistanceApprox(a,a,a); }
        else if (name == "metric-large-coordinate") { (void)pointSegmentDistanceApprox(point{1000000001,0},a,b); }
        else if (name == "metric-infinity") { (void)projectLineApprox(dpoint{std::numeric_limits<long double>::infinity(),0},dpoint{},dpoint{1,1}); }
        else if (name == "metric-nan") { (void)pointSegmentDistanceApprox(dpoint{0,std::numeric_limits<long double>::quiet_NaN()},dpoint{},dpoint{1,1}); }
        else if (name == "metric-overflow") { (void)projectLineApprox(dpoint{},dpoint{-std::numeric_limits<long double>::max(),0},dpoint{std::numeric_limits<long double>::max(),0}); }
        else if (name == "signed-distance-overflow") { (void)signedLineDistanceApprox(dpoint{},dpoint{-std::numeric_limits<long double>::max(),0},dpoint{std::numeric_limits<long double>::max(),0}); }
        else if (name == "closest-overflow") { (void)closestPointOnSegmentApprox(dpoint{1,1},dpoint{-std::numeric_limits<long double>::max(),0},dpoint{std::numeric_limits<long double>::max(),0}); }
        else if (name == "closest-large") { (void)closestPointOnSegmentApprox(point{1000000001,0},a,b); }
        else if (name == "cross-large") { (void)segmentsCross(a,b,a,point{0,1000000001}); }
        else if (name == "bresenham-large") { (void)bresenhamLine(a,{-1000000001,0}); }
        else if (name == "bresenham-large-start") { (void)bresenhamLine({1000000001,0},{1000000000,0}); }
        else if (name == "slope-large") { (void)lineFromSlopeApprox(point{1000000001,0}, 1.L); }
        else if (name == "dda-large") { (void)ddaLineApprox(dpoint{1e9L + 1,0},dpoint{}); }
        else if (name == "dda-large-integral") { (void)ddaLineApprox(a,point{0,1000000001}); }
        else if (name == "dda-nan") { (void)ddaLineApprox(dpoint{},dpoint{std::numeric_limits<long double>::quiet_NaN(),0}); }
        else if (name == "perpendicular-singleton") { (void)perpendicularLineApprox(b,a,a); }
        else if (name == "shift-singleton") { (void)shiftLineApprox(b,b,1.L); }
        else if (name == "equation-approx-zero") { (void)lineFromEquationApprox(0,0,1); }
        else if (name == "line-equation-approx-singleton") { (void)lineEquationApprox(a,a); }
        else if (name == "along-singleton") { (void)pointAlongApprox(b,b,1.L); }
        else if (name == "canonical-singleton") { (void)canonicalLine(Linear2::line(a,a)); }
        else if (name == "lattice-large") { (void)latticeOnSegment(a,{0,1000000001}); }
        else if (name == "cells-large") { (void)gridCellsCrossed({-1000000001,0},a); }
        else if (name == "line-distance-singleton") { (void)lineDistanceApprox(a,a,a,b); }
        else if (name == "line-distance-large") { (void)lineDistanceApprox(a,b,a,point{0,1000000001}); }
        else if (name == "bisector-singleton") { (void)perpendicularBisectorApprox(b,b); }
        else if (name == "angle-bisector-singleton") { (void)angleBisectorApprox(a,a,b); }
        else if (name == "reflect-direction-singleton") { (void)reflectDirectionApprox(b,a,a); }
        else if (name == "ccw-singleton") { (void)ccw(b,b,a); }
        else if (name == "ccw-large-coordinate") { (void)ccw(a,{1000000001,0},{2,0}); }
        else if (name == "ccw-large-turn") { (void)ccw(a,{1000000001,0},{0,5}); }
        else if (name == "line-intersection-singleton") { (void)lineIntersectionApprox(a,a,a,b); }
        else if (name == "line-intersection-second-singleton") { (void)lineIntersectionApprox(a,b,b,b); }
        else if (name == "line-intersection-large") { (void)lineIntersectionApprox(a,b,a,point{0,-1000000001}); }
        else if (name == "line-intersection-nan") { (void)lineIntersectionApprox(dpoint{},dpoint{1,1},dpoint{std::numeric_limits<long double>::quiet_NaN(),0},dpoint{0,1}); }
        else if (name == "line-intersection-underflow") { (void)lineIntersectionApprox(dpoint{},dpoint{1e-2500L,0},dpoint{},dpoint{0,1e-2500L}); }
        else if (name == "line-intersection-overflow") { (void)lineIntersectionApprox(dpoint{},dpoint{1e3000L,1},dpoint{0,1e3000L},dpoint{1,0}); }
        else if (name == "line-intersection-far") { (void)lineIntersectionApprox(dpoint{},dpoint{1,0},dpoint{1e3000L,1e3000L},dpoint{1e3000L,1e3000L+1}); }
        else if (name == "linear-distance-large") { (void)linearDistance2(Linear2::segment(a,b),Linear2::ray({1000000001,0},a)); }
        else if (name == "line-equation-zero") { Linear2 res; (void)lineFromEquation(0,0,1,res); }
        else { throw std::runtime_error("unknown probe " + name); }
        throw std::runtime_error("precondition survived " + name);}
} // namespace

int main(int argc, char **argv) {
    try {
        string probe;
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--seed" && i+1 < argc) { seed = std::stoull(argv[++i]); }
            else if (arg == "--mode" && i+1 < argc) { mode = argv[++i]; }
            else if (arg == "--invalid" && i+1 < argc) { probe = argv[++i]; }
            else { throw std::runtime_error("unknown/incomplete argument " + arg); }}
        if (mode != "quick" && mode != "full" && mode != "stress") { throw std::runtime_error("unknown mode " + mode); }
        std::cout << "line_segment seed=" << seed << " mode=" << mode << '\n';
        if (!probe.empty()) { invalid(probe); }
        values<Full>(); values<Lite>(); printing(); liteHead(); fixtures<Full>(); fixtures<Lite>(); std::cout << "PASS line_segment checks=" << checks << '\n'; return 0;}
    catch (const std::exception &e) {
        std::cerr << "FAIL line_segment seed=" << seed << " mode=" << mode << " " << e.what() << '\n';
        return 1;}}
ostream &operator<<(ostream &os, lll n) { return os << show(n); }
