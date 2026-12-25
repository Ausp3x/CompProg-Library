#include "../../03-Geometry/008-coordinate_transform.hpp"
#include "../../03-Geometry/008-coordinate_transform_lite.hpp"
#include "../../01-Core/09-infint.hpp"
#include "../00-print.hpp"

static_assert(std::same_as<Affine2<>, Affine2<Rational<lll>>>, "Affine2 defaults to Rational<lll>");

namespace test {
    ulng seed = 20260927, checks = 0;
    long double point_scale = 1;
    string mode = "full", context;
    void require(bool ok, const string &op) {
        ++checks;
        if (!ok) { cerr << "FAIL seed=" << seed << " mode=" << mode << " op=" << op
                       << " input=" << context << '\n'; std::exit(1);}}
    void close(long double got, long double want, const string &op, long double tol = 2e-15L, long double scale = 1) {
        std::ostringstream s; s << std::setprecision(22) << op << " expected=" << want << " actual=" << got;
        require(std::isfinite(got) && abs(got - want) <= tol * max({scale, abs(got), abs(want)}), s.str());}
    void close(dpoint got, dpoint want, const string &op, long double tol = 2e-15L) {
        close(got.x, want.x, op + " x", tol, point_scale); close(got.y, want.y, op + " y", tol, point_scale);}
    template<typename A> void readMap(std::istream &in, A &f) { in >> f.a >> f.b >> f.c >> f.d >> f.t.x >> f.t.y; }
    dpoint readPoint(std::istream &in) { dpoint p; in >> p.x >> p.y; return p; }
    bool bitwise(long double x, long double y) { return x == y && std::signbit(x) == std::signbit(y); }
    bool bitwise(dpoint x, dpoint y) { return bitwise(x.x, y.x) && bitwise(x.y, y.y); }

    // The maps the shared tests run on: the header's, and its Lite forms behind the header's interface. Each Lite call
    // converts its arguments, runs the form, requires its result equal to the header's (bitwise when rounded) and
    // returns it in the header's types; an aliased call runs the form aliased.
    template<typename A> const char *implName() { return std::same_as<A, Affine2Approx> ? "header" : "Lite"; }
    using LP = PLite<long double>;
    LP lite(dpoint p) { return {p.x, p.y}; }
    dpoint back(LP p) { return {p.x, p.y}; }
    struct LiteMap {
        using F = Affine2ApproxLite<long double>;
        long double a = 1, b = 0, c = 0, d = 1;
        dpoint t{};
        F form() const { return {a, b, c, d, lite(t)}; }
        Affine2Approx full() const { return {a, b, c, d, t}; }
        static LiteMap of(const F &f, const Affine2Approx &g, const string &op) {
            require(bitwise(f.a, g.a) && bitwise(f.b, g.b) && bitwise(f.c, g.c) && bitwise(f.d, g.d) && bitwise(back(f.t), g.t),
                    "Affine2ApproxLite::" + op + " equals the header bitwise");
            return {f.a, f.b, f.c, f.d, back(f.t)};}
        static dpoint same(LP got, dpoint want, const string &op) {
            require(bitwise(back(got), want), "Affine2ApproxLite::" + op + " equals the header bitwise"); return want;}
        static long double same(long double got, long double want, const string &op) {
            require(bitwise(got, want), "Affine2ApproxLite::" + op + " equals the header bitwise"); return want;}
        dpoint applyPoint(dpoint p) const { return same(form().applyPoint(lite(p)), full().applyPoint(p), "applyPoint"); }
        dpoint applyVector(dpoint v) const { return same(form().applyVector(lite(v)), full().applyVector(v), "applyVector"); }
        dpoint applyDirection(dpoint v) const { return same(form().applyDirection(lite(v)), full().applyDirection(v), "applyDirection"); }
        array<dpoint, 2> applyLinear(const array<dpoint, 2> &s) const {
            auto got = form().applyLinear({lite(s[0]), lite(s[1])}); auto want = full().applyLinear(s);
            return {same(got[0], want[0], "applyLinear"), same(got[1], want[1], "applyLinear")};}
        bool applyLine(const array<long double, 3> &l, array<long double, 3> &out) const {
            auto want = out; bool ok = full().applyLine(l, want);
            bool got = &l == &out ? form().applyLine(out, out) : form().applyLine(l, out);
            require(got == ok && bitwise(out[0], want[0]) && bitwise(out[1], want[1]) && bitwise(out[2], want[2]),
                    "Affine2ApproxLite::applyLine equals the header bitwise");
            return ok;}
        Point3<long double> applyHomogeneous(Point3<long double> p) const {
            auto got = form().applyHomogeneous({p.x, p.y, p.z}); auto want = full().applyHomogeneous(p);
            same(got[0], want.x, "applyHomogeneous"); same(got[1], want.y, "applyHomogeneous"); same(got[2], want.z, "applyHomogeneous");
            return want;}
        long double determinant() const { return same(form().determinant(), full().determinant(), "determinant"); }
        int orientation() const {
            int got = form().orientation(); require(got == full().orientation(), "Affine2ApproxLite::orientation equals the header");
            return got;}
        bool inverse(LiteMap &out) const {
            auto want = out.full(); bool ok = full().inverse(want);
            F res = out.form(); bool got = &out == this ? (res = form()).inverse(res) : form().inverse(res);
            require(got == ok, "Affine2ApproxLite::inverse status equals the header");
            out = of(res, want, "inverse"); return ok;}
        friend bool operator==(const LiteMap &f, const LiteMap &g) {
            bool got = f.form() == g.form(); require(got == (f.full() == g.full()), "Affine2ApproxLite::operator== equals the header");
            return got;}
        friend LiteMap operator*(const LiteMap &f, const LiteMap &g) { return of(f.form() * g.form(), f.full() * g.full(), "operator*"); }
        static LiteMap translation(dpoint v) { return of(F::translation(lite(v)), Affine2Approx::translation(v), "translation"); }
        static LiteMap scaling(long double x, long double y, dpoint c = {}) {
            return of(F::scaling(x, y, lite(c)), Affine2Approx::scaling(x, y, c), "scaling");}
        static LiteMap rotation(long double angle, dpoint c = {}) {
            return of(F::rotation(angle, lite(c)), Affine2Approx::rotation(angle, c), "rotation");}
        static LiteMap projection(dpoint p, dpoint q) { return of(F::projection(lite(p), lite(q)), Affine2Approx::projection(p, q), "projection"); }
        static LiteMap reflection(dpoint p, dpoint q) { return of(F::reflection(lite(p), lite(q)), Affine2Approx::reflection(p, q), "reflection"); }
        static LiteMap similarity(dpoint p, dpoint q, dpoint u, dpoint v) {
            return of(F::similarity(lite(p), lite(q), lite(u), lite(v)), Affine2Approx::similarity(p, q, u, v), "similarity");}
    };

    // Exact affine images keep line values: l(z) == out(f(z)). Bounds use the inverse's pre-cancellation term sizes.
    template<typename A> void lines(const A &f, const array<long double, 3> &l, const dpoint (&images)[3], dpoint p, dpoint image,
               int flag, const array<long double, 3> &want) {
        const array<long double, 3> sentinel{2, 3, 5};
        auto out = sentinel, alias = l;
        require(f.applyLine(l, out) == (flag == 1) && f.applyLine(alias, alias) == (flag == 1), "applyLine existence");
        if (!flag) {
            require(out == sentinel && alias == l, "singular applyLine leaves out unchanged"); return;}
        require(bitwise(out[0], alias[0]) && bitwise(out[1], alias[1]) && bitwise(out[2], alias[2]), "applyLine self alias bitwise");
        long double det = abs(f.determinant());
        long double sx = (abs(f.d * l[0]) + abs(f.c * l[1])) / det, sy = (abs(f.b * l[0]) + abs(f.a * l[1])) / det;
        long double sk = abs(l[2]) + sx * abs(f.t.x) + sy * abs(f.t.y);
        close(out[0], want[0], "applyLine x vs Fraction", 2e-14L, sx); close(out[1], want[1], "applyLine y vs Fraction", 2e-14L, sy);
        close(out[2], want[2], "applyLine K vs Fraction", 2e-14L, sk);
        auto value = [&](dpoint w, long double expect, const string &op) {
            close(out[0] * w.x + out[1] * w.y - out[2], expect, op, 2e-14L, sx * abs(w.x) + sy * abs(w.y) + sk);};
        value(images[0], 0, "first line point maps onto image line"); value(images[1], 0, "second line point maps onto image line");
        value(images[2], l[0] * l[0] + l[1] * l[1], "positive side value kept");
        require(out[0] * images[2].x + out[1] * images[2].y - out[2] > 0, "positive side kept");
        value(image, l[0] * p.x + l[1] * p.y - l[2], "line value preserved at p");}

    template<typename A> void equality(const A &f, const A &g, int flag) {
        require((f == g) == (flag == 1) && (g == f) == (flag == 1), "operator== vs Fraction");
        auto e = f; require(e == f, "operator== copy");
        for (long double *x : {&e.a, &e.b, &e.c, &e.d, &e.t.x, &e.t.y}) {
            long double old = *x;
            *x = std::nextafter(old, std::numeric_limits<long double>::infinity()); require(!(e == f) && !(f == e), "operator== one ulp apart");
            if (old == 0) { *x = -0.L; require(e == f, "operator== negative zero"); }
            *x = old;}}

    template<typename A> void fractions() {
        const char *path = std::getenv("CP_TRANSFORM_ORACLE"); require(path, "fixture environment");
        std::ifstream in(path); require(bool(in), "fixture opened");
        string line; int count = 0;
        while (std::getline(in, line)) {
            context = "Fraction fixture " + std::to_string(count++) + " " + line;
            std::istringstream row(line); A f, g; readMap(row, f); readMap(row, g);
            auto p = readPoint(row); Point3<long double> h; row >> h.x >> h.y >> h.z;
            auto point_want = readPoint(row), vector_want = readPoint(row);
            Point3<long double> homogeneous; row >> homogeneous.x >> homogeneous.y >> homogeneous.z;
            auto composed = readPoint(row); long double det; row >> det;
            auto inverse_want = readPoint(row), cartesian = readPoint(row);
            int direction_flag; row >> direction_flag; auto direction_want = readPoint(row);
            auto segment_want = readPoint(row); array<long double, 3> l; row >> l[0] >> l[1] >> l[2];
            dpoint images[3]; for (auto &w : images) { w = readPoint(row); }
            int line_flag; array<long double, 3> line_want; row >> line_flag >> line_want[0] >> line_want[1] >> line_want[2];
            int equal_flag; row >> equal_flag; string rest; require(bool(row) && !(row >> rest), "valid fixture");
            close(f.applyPoint(p), point_want, "point vs Fraction");
            close(f.applyVector(p), vector_want, "vector vs Fraction");
            auto got = f.applyHomogeneous(h);
            close(got.x, homogeneous.x, "homogeneous x"); close(got.y, homogeneous.y, "homogeneous y");
            close(got.z, homogeneous.z, "homogeneous w");
            close((f * g).applyPoint(p), composed, "composition vs Fraction");
            close(f.determinant(), det, "determinant vs Fraction");
            require(f.orientation() == (det > 0) - (det < 0), "orientation vs exact sign");
            A inv{2, 3, 4, 5, {6, 7}}, saved = inv;
            require(f.inverse(inv) == (det != 0), "inverse existence");
            if (det) {
                // Inverse application can subtract huge terms to give a small
                // coordinate. Bound roundoff by pre-cancellation term sizes.
                long double x = abs(p.x) + abs(f.t.x), y = abs(p.y) + abs(f.t.y);
                long double sx = max(1.L, (abs(f.d) * x + abs(f.b) * y) / abs(det));
                long double sy = max(1.L, (abs(f.c) * x + abs(f.a) * y) / abs(det));
                auto got_inverse = inv.applyPoint(p);
                close(got_inverse.x, inverse_want.x, "inverse vs Fraction x", 2e-14L, sx);
                close(got_inverse.y, inverse_want.y, "inverse vs Fraction y", 2e-14L, sy);
                auto alias = f; require(alias.inverse(alias), "inverse alias exists");
                got_inverse = alias.applyPoint(p);
                close(got_inverse.x, inverse_want.x, "inverse alias x", 2e-14L, sx);
                close(got_inverse.y, inverse_want.y, "inverse alias y", 2e-14L, sy);}
            else {
                require(inv.a == saved.a && inv.b == saved.b && inv.c == saved.c && inv.d == saved.d && inv.t == saved.t,
                        "singular output unchanged");}
            dpoint result{123, 456}; require(cartesianApprox(h, result) == (h.z != 0), "Cartesian existence");
            close(result, h.z ? cartesian : dpoint{123, 456}, "Cartesian Fraction or unchanged output");
            require(direction_flag == (f.applyVector(p) != dpoint{}), "direction fixture flag");
            if (direction_flag) {
                auto direction = f.applyDirection(p);
                require(bitwise(direction, unitApprox(f.applyVector(p))), "applyDirection equals unitApprox(applyVector) bitwise");
                close(direction.x, direction_want.x, "applyDirection vs Fraction x"); close(direction.y, direction_want.y, "applyDirection vs Fraction y");}
            dpoint q{h.x, h.y}; auto segment = f.applyLinear({p, q});
            require(bitwise(segment[0], f.applyPoint(p)) && bitwise(segment[1], f.applyPoint(q)), "applyLinear equals applyPoint bitwise");
            close(segment[0], point_want, "applyLinear first vs Fraction"); close(segment[1], segment_want, "applyLinear second vs Fraction");
            lines(f, l, images, p, point_want, line_flag, line_want);
            equality(f, g, equal_flag);}
        require(count > 0, "nonempty fixtures"); cout << "PASS " << implName<A>() << " Fraction records=" << count << '\n';}

    // Under an invertible map the image line takes at f(z) the value the line takes at z.
    template<typename A> void lineValues(const A &f, const array<long double, 3> &l, std::initializer_list<dpoint> points) {
        array<long double, 3> out{}; require(f.applyLine(l, out), "invertible applyLine");
        for (auto z : points) {
            auto w = f.applyPoint(z);
            long double scale = abs(l[0] * z.x) + abs(l[1] * z.y) + abs(l[2]) + abs(out[0] * w.x) + abs(out[1] * w.y) + abs(out[2])
                                + (abs(out[0]) + abs(out[1])) * point_scale;
            close(out[0] * w.x + out[1] * w.y - out[2], l[0] * z.x + l[1] * z.y - l[2], "applyLine value invariance", 2e-12L, scale);}}

    template<typename A> void geometry() {
        std::mt19937_64 rng(seed); int rounds = mode == "quick" ? 100 : mode == "full" ? 5000 : 40000;
        long double pi = std::acos(-1.L);
        auto value = [&]() { return static_cast<long double>(int(rng() % 201) - 100); };
        for (int i = 0; i < rounds; ++i) {
            long double scale = i % 3 == 0 ? 1e-8L : i % 3 == 1 ? 1 : 1e8L;
            // Cancellation can make an output zero: absolute error scales with
            // the input coordinates (bounded by 100 * scale), not that output.
            point_scale = max(1.L, 100 * scale);
            dpoint p{value() * scale, value() * scale}, center{value() * scale, value() * scale};
            dpoint v{value() * scale, value() * scale}; if (v == dpoint{}) { v.x = scale; }
            long double angle = value() / 100 * pi;
            std::ostringstream desc; desc << std::setprecision(20) << "i=" << i << " p=" << p.x << ',' << p.y
                << " center=" << center.x << ',' << center.y << " v=" << v.x << ',' << v.y << " angle=" << angle;
            context = desc.str();
            close(A{}.applyPoint(p), p, "identity");
            close(A::translation(v).applyPoint(p), p + v, "translation");
            close(A::translation(v).applyVector(p), p, "translation preserves vector");
            auto rotation = A::rotation(angle, center);
            auto z = p - center; long double radius = std::hypot(z.x, z.y), phase = std::atan2(z.y, z.x) + angle;
            close(rotation.applyPoint(p), center + dpoint{radius * std::cos(phase), radius * std::sin(phase)},
                  "polar rotation oracle", 2e-12L);
            close(rotation.applyPoint(center), center, "rotation fixes center", 2e-12L);
            close(rotation.determinant(), 1, "rotation determinant");
            close((A::rotation(-angle, center) * rotation).applyPoint(p), p, "inverse rotation", 2e-12L);
            auto turned = rotateApprox(p, angle, center), around = rotateApprox(p, angle);
            require(bitwise(turned, rotation.applyPoint(p)), "rotateApprox equals rotation bitwise");
            close(turned, center + dpoint{radius * std::cos(phase), radius * std::sin(phase)}, "rotateApprox polar oracle", 2e-12L);
            require(bitwise(around, A::rotation(angle).applyPoint(p)), "rotateApprox default center bitwise");
            long double r0 = std::hypot(p.x, p.y), phase0 = std::atan2(p.y, p.x) + angle;
            close(around, {r0 * std::cos(phase0), r0 * std::sin(phase0)}, "rotateApprox origin polar oracle", 2e-12L);
            auto reflection = A::reflection(center, center + v);
            auto projection = A::projection(center, center + v);
            // Implicit normal equation gives an independent point-projection oracle.
            auto n = perp(v); long double distance = (dot(n, p) - dot(n, center)) / dot(n, n);
            auto foot = p - distance * n;
            close(projection.applyPoint(p), foot, "implicit projection", 2e-12L);
            close(reflection.applyPoint(p), 2.L * foot - p, "implicit reflection", 2e-12L);
            close((projection * projection).applyPoint(p), foot, "projection idempotence", 2e-12L);
            close((reflection * reflection).applyPoint(p), p, "reflection involution", 2e-12L);
            close(reflection.determinant(), -1, "reflection reverses orientation");
            close(reflection.applyPoint(center + 2.L * v), center + 2.L * v, "reflection fixes line", 2e-12L);
            auto scaling = A::scaling(-2, 3, center);
            close(scaling.applyPoint(p), center + dpoint{-2 * z.x, 3 * z.y}, "anisotropic scaling", 2e-12L);
            require(scaling.orientation() == -1, "negative scaling orientation");
            auto constant = A::scaling(0, 0, center);
            close(constant.applyPoint(p), center, "rank zero map"); require(!constant.inverse(constant), "rank zero inverse");
            auto similarity = A::similarity(center, center + v, p, p + perp(v) * 2.L);
            close(similarity.applyPoint(center), p, "similarity first endpoint", 2e-12L);
            close(similarity.applyPoint(center + v), p + perp(v) * 2.L, "similarity second endpoint", 2e-12L);
            close(similarity.applyVector(v), perp(v) * 2.L, "similarity vector", 2e-12L);
            close(A::similarity(center, center + v, p, p).applyPoint(v), p, "constant similarity");
            long double phase_v = std::atan2(v.y, v.x) + angle;
            auto direction = rotation.applyDirection(v);
            require(bitwise(direction, unitApprox(rotation.applyVector(v))), "applyDirection rotation bitwise");
            close(direction.x, std::cos(phase_v), "applyDirection polar x", 2e-12L); close(direction.y, std::sin(phase_v), "applyDirection polar y", 2e-12L);
            auto turn = similarity.applyDirection(v), want = unitApprox(perp(v));
            close(turn.x, want.x, "applyDirection similarity x", 2e-12L); close(turn.y, want.y, "applyDirection similarity y", 2e-12L);
            auto segment = projection.applyLinear({p, center + 2.L * v});
            close(segment[0], foot, "applyLinear projection foot", 2e-12L); close(segment[1], center + 2.L * v, "applyLinear projection fixes line", 2e-12L);
            array<long double, 3> l{v.x, v.y, dot(v, p)};
            for (const auto *m : {&rotation, &reflection, &scaling, &similarity}) { lineValues(*m, l, {p, center, p + perp(v), center + v}); }
            auto sentinel = l; sentinel[0] += 1;
            auto out = sentinel; require(projection.applyLine(l, out) == (projection.determinant() != 0), "projection applyLine flag");
            if (projection.determinant() == 0) { require(out == sentinel, "projection applyLine unchanged"); }
            out = sentinel; require(!constant.applyLine(l, out) && out == sentinel, "rank zero applyLine unchanged");
            dpoint finite; auto h = rotation.applyHomogeneous({p.x * -3, p.y * -3, -3});
            require(cartesianApprox(h, finite), "homogeneous finite conversion");
            close(finite, rotation.applyPoint(p), "homogeneous scale invariance", 2e-12L);}
        context = "axis projection singular and near-singular map";
        auto f = A::projection({1, 2}, {1, 9}); require(f.orientation() == 0 && !f.inverse(f), "rank one inverse");
        A tiny{1, 0, 0, 1e-30L}, inverse;
        require(tiny.inverse(inverse), "nonzero small determinant not suppressed"); close(inverse.d, 1e30L, "small inverse");
        context = "operator== fixtures";
        require(A{} == A::translation({}) && A{} == A::scaling(1, 1)
                && A{} == A::rotation(0, {3, -4}), "operator== identity forms");
        require(A{1, -0.L, 0, 1, {-0.L, 0}} == A{}, "operator== signed zeros");
        require(!(A::translation({0, 1e-4000L}) == A{}), "operator== tiny translation");
        cout << "PASS " << implName<A>() << " geometric cases=" << rounds << '\n';}

    // Exact Affine2 over Rational<lng>, Rational<lll> (the default R) and Rational<InfInt> against Python Fraction 3x3
    // matrices built pointwise from the definitions; every coefficient and image is compared exactly.
    template<typename A> struct Open : A { using A::fixing; };
    template<typename R> using Exact = std::conditional_t<std::same_as<R, Rational<lll>>, Affine2<>, Affine2<R>>;
    template<typename R> R token(std::istream &in) {
        string s; in >> s; R x; require(bool(in) && x.read(s), "exact token " + s); return x;}
    template<typename A> auto coefficients(const A &f) { return array{f.a, f.b, f.c, f.d, f.tx, f.ty}; }
    template<typename R> PLite<R> lite(const array<R, 2> &p) { return {p[0], p[1]}; }
    template<typename R> array<R, 2> back(PLite<R> p) { return {p.x, p.y}; }
    // The exact Lite form behind the header's interface, as LiteMap.
    template<typename R> struct LiteExact {
        using F = Affine2Lite<R>; using G = Affine2<R>; using P = array<R, 2>;
        R a{1}, b{}, c{}, d{1}, tx{}, ty{};
        F form() const { return {a, b, c, d, tx, ty}; }
        G full() const { return {a, b, c, d, tx, ty}; }
        static LiteExact of(const F &f, const G &g, const string &op) {
            require(coefficients(f) == coefficients(g), "Affine2Lite::" + op + " equals the header");
            return {f.a, f.b, f.c, f.d, f.tx, f.ty};}
        template<typename X> static X same(const X &got, const X &want, const string &op) {
            require(got == want, "Affine2Lite::" + op + " equals the header"); return want;}
        static LiteExact translation(const P &v) { return of(F::translation(lite(v)), G::translation(v), "translation"); }
        static LiteExact scaling(const R &x, const R &y, const P &c = {}) { return of(F::scaling(x, y, lite(c)), G::scaling(x, y, c), "scaling"); }
        static LiteExact rotation(const R &co, const R &si, const P &c = {}) {
            return of(F::rotation(co, si, lite(c)), G::rotation(co, si, c), "rotation");}
        static LiteExact projection(const P &p, const P &q) { return of(F::projection(lite(p), lite(q)), G::projection(p, q), "projection"); }
        static LiteExact reflection(const P &p, const P &q) { return of(F::reflection(lite(p), lite(q)), G::reflection(p, q), "reflection"); }
        static LiteExact similarity(const P &p, const P &q, const P &u, const P &v) {
            return of(F::similarity(lite(p), lite(q), lite(u), lite(v)), G::similarity(p, q, u, v), "similarity");}
        P applyVector(const P &v) const { return same(back(form().applyVector(lite(v))), full().applyVector(v), "applyVector"); }
        P applyPoint(const P &p) const { return same(back(form().applyPoint(lite(p))), full().applyPoint(p), "applyPoint"); }
        array<P, 2> applyLinear(const array<P, 2> &s) const {
            auto got = form().applyLinear({lite(s[0]), lite(s[1])});
            return same(array<P, 2>{back(got[0]), back(got[1])}, full().applyLinear(s), "applyLinear");}
        bool applyLine(const array<R, 3> &l, array<R, 3> &out) const {
            auto want = out; bool ok = full().applyLine(l, want);
            bool got = &l == &out ? form().applyLine(out, out) : form().applyLine(l, out);
            require(got == ok && out == want, "Affine2Lite::applyLine equals the header");
            return ok;}
        R determinant() const { return same(form().determinant(), full().determinant(), "determinant"); }
        LiteExact fixing(const P &p, const P &u) const { return of(form().fixing(lite(p), lite(u)), Open<G>{full()}.fixing(p, u), "fixing"); }
        bool inverse(LiteExact &out) const {
            auto want = out.full(); bool ok = full().inverse(want);
            F res = out.form(); bool got = &out == this ? (res = form()).inverse(res) : form().inverse(res);
            require(got == ok, "Affine2Lite::inverse status equals the header");
            out = of(res, want, "inverse"); return ok;}
        bool isTranslation() const { return same(form().isTranslation(), full().isTranslation(), "isTranslation"); }
        bool isScaling() const { return same(form().isScaling(), full().isScaling(), "isScaling"); }
        bool isRotation() const { return same(form().isRotation(), full().isRotation(), "isRotation"); }
        bool isProjection() const { return same(form().isProjection(), full().isProjection(), "isProjection"); }
        bool isReflection() const { return same(form().isReflection(), full().isReflection(), "isReflection"); }
        bool isSimilarity() const { return same(form().isSimilarity(), full().isSimilarity(), "isSimilarity"); }
        friend bool operator==(const LiteExact &f, const LiteExact &g) { return same(f.form() == g.form(), f.full() == g.full(), "operator=="); }
        friend LiteExact operator*(const LiteExact &f, const LiteExact &g) { return of(f.form() * g.form(), f.full() * g.full(), "operator*"); }
    };
    template<typename R, size_t N> void same(const array<R, N> &got, const array<R, N> &want, const char *op) {
        for (size_t i = 0; i < N; ++i) {
            if (!(got[i] == want[i])) {
                std::ostringstream s; s << op << " index=" << i << " expected=" << want[i] << " actual=" << got[i];
                require(false, s.str());}}
        require(true, op);}

    // Exact checks: applyLine singular, invertible and skipped; applyLinear; predicates skipped, true and false.
    std::array<int, 7> counts{};
    const char *PREDICATES[6] = {"isTranslation", "isScaling", "isRotation", "isProjection", "isReflection", "isSimilarity"};
    template<typename A> bool predicate(const A &f, int k) {
        switch (k) {
            case 0: return f.isTranslation();
            case 1: return f.isScaling();
            case 2: return f.isRotation();
            case 3: return f.isProjection();
            case 4: return f.isReflection();
            default: return f.isSimilarity();}}

    template<typename R, typename A> A exactMap(std::istream &in, string &op, vector<array<R, 2>> &marks) {
        using P = array<R, 2>;
        auto x = [&] { return token<R>(in); };
        auto pt = [&] { R u = x(); R v = x(); return P{u, v}; };
        in >> op; marks.clear();
        if (op == "id") { return A{}; }
        if (op == "raw") { array<R, 6> v; for (auto &y : v) { y = x(); } return A{v[0], v[1], v[2], v[3], v[4], v[5]}; }
        if (op == "tr") { return A::translation(pt()); }
        if (op == "sc") { R s = x(), t = x(); return A::scaling(s, t); }
        if (op == "scc") { R s = x(), t = x(); P c = pt(); return A::scaling(s, t, c); }
        if (op == "ro") { R co = x(), si = x(); marks = {P{}}; return A::rotation(co, si); }
        if (op == "roc") { R co = x(), si = x(); P c = pt(); marks = {c}; return A::rotation(co, si, c); }
        if (op == "pr" || op == "re") { P p = pt(), q = pt(); return op == "pr" ? A::projection(p, q) : A::reflection(p, q); }
        if (op == "si") { P p = pt(), q = pt(), u = pt(), v = pt(); marks = {p, q, u, v}; return A::similarity(p, q, u, v); }
        require(false, "exact map op " + op); return A{};}

    template<typename R, typename A> void exactRecord(std::istream &in) {
        using P = array<R, 2>; using C = array<R, 6>;
        string fop, gop; vector<P> marks, unused;
        A f = exactMap<R, A>(in, fop, marks), g = exactMap<R, A>(in, gop, unused);
        auto x = [&] { return token<R>(in); };
        auto pt = [&] { R u = x(); R v = x(); return P{u, v}; };
        auto map = [&] { C r; for (auto &y : r) { y = x(); } return r; };
        P p = pt(), u = pt(), v = pt();
        C fw = map(), gw = map(); P pw = pt(), vw = pt(); R dw = x();
        C fixw = map(), fgw = map(), gfw = map(); P fgpw = pt(); int flag = -1; in >> flag; C invw = map();
        using L = array<R, 3>;
        L l, lw; for (auto &y : l) { y = x(); }
        int line_flag = -1; in >> line_flag; for (auto &y : lw) { y = x(); }
        int linear_flag = -1, equal_flag = -1; in >> linear_flag; P uw = pt(); in >> equal_flag;
        array<int, 24> predicates; for (auto &y : predicates) { in >> y; }
        string rest; require(bool(in) && !(in >> rest), "exact record shape");
        const C identity{R(1), R(), R(), R(1), R(), R()};
        same(coefficients(f), fw, "factory f vs Fraction"); same(coefficients(g), gw, "factory g vs Fraction");
        same(A{}.applyPoint(p), p, "default identity");
        same(f.applyPoint(p), pw, "applyPoint vs Fraction"); same(f.applyVector(v), vw, "applyVector vs Fraction");
        same(array<R, 1>{f.determinant()}, array<R, 1>{dw}, "determinant vs Fraction");
        auto fixed = Open<A>{f}.fixing(p, u);
        same(coefficients(fixed), fixw, "fixing vs Fraction"); same(fixed.applyPoint(p), u, "fixing maps p to u");
        same(coefficients(f * g), fgw, "f * g vs Fraction (g first)"); same(coefficients(g * f), gfw, "g * f vs Fraction");
        same((f * g).applyPoint(p), fgpw, "composed point"); same(f.applyPoint(g.applyPoint(p)), fgpw, "g then f point");
        const A sentinel{R(2), R(3), R(5), R(7), R(11), R(13)};
        A out = sentinel, alias = f;
        require(f.inverse(out) == (flag == 1) && (flag == 0 || flag == 1), "inverse existence");
        if (flag == 1) {
            same(coefficients(out), invw, "inverse vs Fraction");
            same(coefficients(f * out), identity, "f * inverse is identity"); same(coefficients(out * f), identity, "inverse * f is identity");
            require(alias.inverse(alias), "self-aliased inverse exists"); same(coefficients(alias), invw, "self-aliased inverse");}
        else {
            same(coefficients(out), coefficients(sentinel), "singular inverse leaves out unchanged");
            require(!alias.inverse(alias), "self-aliased singular inverse"); same(coefficients(alias), fw, "singular self alias unchanged");}
        if (fop == "pr") { same(coefficients(f * f), fw, "projection idempotence"); }
        if (fop == "re") { same(coefficients(f * f), identity, "reflection involution"); same(array<R, 1>{dw}, array<R, 1>{R(-1)}, "reflection determinant"); }
        if (fop == "ro" || fop == "roc") { same(f.applyPoint(marks[0]), marks[0], "rotation fixes center"); same(array<R, 1>{dw}, array<R, 1>{R(1)}, "rotation determinant"); }
        if (fop == "si") { same(f.applyPoint(marks[0]), marks[2], "similarity maps p to u"); same(f.applyPoint(marks[1]), marks[3], "similarity maps q to v"); }
        // Flag 2 skips an operation whose R intermediates overflow the record's bounded type (outside its domain).
        if (line_flag != 2) {
            const L sentinel{R(17), R(19), R(23)};
            L got = sentinel, alias = l;
            require(f.applyLine(l, got) == (line_flag == 1) && f.applyLine(alias, alias) == (line_flag == 1), "exact applyLine existence");
            same(got, line_flag == 1 ? lw : sentinel, "exact applyLine vs Fraction or unchanged");
            same(alias, line_flag == 1 ? lw : l, "exact applyLine self alias");
            if (line_flag == 1) {
                auto w = f.applyPoint(p);
                same(array<R, 1>{got[0] * w[0] + got[1] * w[1] - got[2]}, array<R, 1>{l[0] * p[0] + l[1] * p[1] - l[2]}, "exact line value preserved");}
            ++counts[line_flag];}
        if (linear_flag != 2) {
            auto segment = f.applyLinear({p, u});
            same(segment[0], pw, "applyLinear first vs Fraction"); same(segment[1], uw, "applyLinear second vs Fraction");
            ++counts[3];}
        require((f == g) == (equal_flag == 1) && (g == f) == (equal_flag == 1), "exact operator== vs Fraction");
        A e = f; require(e == f, "exact operator== copy");
        for (R *y : {&e.a, &e.b, &e.c, &e.d, &e.tx, &e.ty}) {
            R old = *y; *y = old == R() ? R(1) : R(); require(!(e == f) && !(f == e), "exact operator== one coefficient differs");
            *y = old;}
        if (flag == 1) { require(f * out == A{} && out * f == A{}, "exact operator== inverse composes to identity"); }
        const A maps[4] = {f, g, f * g, g * f};
        for (int i = 0; i < 24; ++i) {
            int want = predicates[size_t(i)];
            if (want == 2) { ++counts[4]; continue; }
            const char *names[4] = {"f", "g", "f * g", "g * f"};
            require(predicate(maps[i / 6], i % 6) == (want == 1),
                    string("exact ") + PREDICATES[i % 6] + " of " + names[i / 6] + " vs Fraction expected=" + std::to_string(want));
            ++counts[want ? 5 : 6];}}

    template<template<typename> typename M> void exact() {
        counts = {};
        const char *path = std::getenv("CP_TRANSFORM_EXACT"); require(path, "exact fixture environment");
        std::ifstream in(path); require(bool(in), "exact fixture opened");
        string line; int count = 0, types[3] = {};
        while (std::getline(in, line)) {
            context = "exact fixture " + std::to_string(count++) + " " + line;
            std::istringstream row(line); string type; row >> type;
            if (type == "L") { exactRecord<Rational<lng>, M<Rational<lng>>>(row); ++types[0]; }
            else if (type == "X") { exactRecord<Rational<lll>, M<Rational<lll>>>(row); ++types[1]; }
            else if (type == "I") { exactRecord<Rational<InfInt>, M<Rational<InfInt>>>(row); ++types[2]; }
            else { require(false, "exact record type"); }}
        require(types[0] > 0 && types[1] > 0 && types[2] > 0, "every exact type has records");
        require(counts[0] > 0 && counts[1] > 0 && counts[3] > 0 && counts[5] > 0 && counts[6] > 0, "every new exact check ran");
        cout << "PASS " << (std::same_as<M<Rational<lng>>, Exact<Rational<lng>>> ? "header" : "Lite") << " exact Affine2 records=" << count << " lng=" << types[0] << " lll=" << types[1] << " InfInt=" << types[2] << '\n';
        cout << "PASS exact applyLine singular=" << counts[0] << " invertible=" << counts[1] << " overflow-skipped=" << count - counts[0] - counts[1]
             << " applyLinear=" << counts[3] << " predicates true=" << counts[5] << " false=" << counts[6] << " overflow-skipped=" << counts[4] << '\n';}

    // A recorder that also writes a PLite field as its two coordinates, as the header's point writes itself: the Lite hook's
    // text equals the header's under it, the nested PLite's own text being the debug format's.
    struct LiteView : ViewRecorder {
        using ViewRecorder::operator();
        template<typename T> void operator()(const char *name, const PLite<T> &p) { text << name << ": " << p.x << ' ' << p.y << '\n'; }
    };
    // << writes the six coefficients (t as its two coordinates), the hook one line per field.
    void printing() {
        context = "printing";
        require(printOf(Affine2Approx{}) == "1 0 0 1 0 0" && printOf(Affine2Approx{0.5L, -2, 3, 1.25L, {-1.5L, 2}}) == "0.5 -2 3 1.25 -1.5 2",
                "Affine2Approx <<");
        require(viewOf(Affine2Approx{}) == "a: 1\nb: 0\nc: 0\nd: 1\nt: 0 0\n"
                && viewOf(Affine2Approx{0.5L, -2, 3, 1.25L, {-1.5L, 2}}) == "a: 0.5\nb: -2\nc: 3\nd: 1.25\nt: -1.5 2\n", "Affine2Approx hook");
        using Q = Rational<lll>; auto r = Affine2<>::rotation(Q(3, 5), Q(4, 5), {Q(1), Q(0)});
        require(printOf(Affine2<>{}) == "1 0 0 1 0 0" && printOf(r) == "3/5 -4/5 4/5 3/5 2/5 -4/5", "Affine2 <<");
        require(viewOf(Affine2<>{}) == "a: 1\nb: 0\nc: 0\nd: 1\ntx: 0\nty: 0\n"
                && viewOf(r) == "a: 3/5\nb: -4/5\nc: 4/5\nd: 3/5\ntx: 2/5\nty: -4/5\n", "Affine2 hook");
        auto big = Affine2<Rational<InfInt>>::translation({Rational<InfInt>(InfInt(1) << 130), Rational<InfInt>(-1, 3)});
        require(printOf(big) == "1 0 0 1 1361129467683753853853498429727072845824 -1/3", "Affine2<InfInt> <<");
        LiteView v; debugView(Affine2ApproxLite<long double>{}, v); LiteView w; debugView(Affine2ApproxLite<long double>{0.5L, -2, 3, 1.25L, {-1.5L, 2}}, w);
        require(v.text.str() == viewOf(Affine2Approx{}) && w.text.str() == viewOf(Affine2Approx{0.5L, -2, 3, 1.25L, {-1.5L, 2}}), "Affine2ApproxLite hook");
        Affine2Lite<Q> s{Q(3, 5), Q(-4, 5), Q(4, 5), Q(3, 5), Q(2, 5), Q(-4, 5)};
        require(viewOf(Affine2Lite<Q>{}) == viewOf(Affine2<>{}) && viewOf(s) == viewOf(r), "Affine2Lite hook");
        cout << "PASS printing\n";}
    // The Lite point type every form of the file opens with: each member on lng, the order on both coordinates.
    void liteHead() {
        context = "liteHead";
        using P = PLite<lng>; P a{3, -2}, b{-1, 5};
        require(a + b == P{2, 3} && a - b == P{4, -7} && a * 3 == P{9, -6} && a / 2 == P{1, -1} && !(a == b), "PLite arithmetic");
        require(b < a && !(a < b) && P{3, 1} < P{3, 2} && !(P{3, 2} < P{3, 1}) && !(P{4, 0} < P{3, 9}), "PLite order");
        require(a.dot(b) == -13 && a.cross(b) == 13, "PLite dot and cross");
        LiteView v; debugView(a, v); require(v.text.str() == "x: 3\ny: -2\n", "PLite hook");}
} // namespace test

int main(int argc, char **argv) {
    for (int i = 1; i < argc; ++i) {
        string arg = argv[i];
        if (arg == "--mode") { test::mode = argv[++i]; }
        else if (arg == "--seed") { test::seed = std::stoull(argv[++i]); }
        else if (arg == "--invalid") {
            string probe = argv[++i];
            if (probe == "rotation-nan") { Affine2Approx::rotation(std::numeric_limits<long double>::quiet_NaN()); }
            if (probe == "projection-point") { Affine2Approx::projection({1, 2}, {1, 2}); }
            if (probe == "reflection-point") { Affine2Approx::reflection({1, 2}, {1, 2}); }
            if (probe == "similarity-point") { Affine2Approx::similarity({1, 2}, {1, 2}, {}, {3, 4}); }
            using Q = Rational<lll>; using P = array<Q, 2>;
            if (probe == "direction-zero") { Affine2Approx::scaling(0, 1).applyDirection({1, 0}); }
            if (probe == "rotate-approx-nan") { rotateApprox({1, 2}, std::numeric_limits<long double>::quiet_NaN()); }
            if (probe == "exact-rotation-nonunit") { Affine2<>::rotation(Q(3, 5), Q(3, 5)); }
            if (probe == "exact-rotation-over") { Affine2<>::rotation(Q(4, 5), Q(4, 5)); }
            if (probe == "projection-infinite") { long double m = std::numeric_limits<long double>::max(); Affine2Approx::projection({-m, 0}, {m, 0}); }
            if (probe == "similarity-infinite") { long double m = std::numeric_limits<long double>::max(); Affine2Approx::similarity({-m, 0}, {m, 0}, {}, {1, 0}); }
            if (probe == "exact-projection-point") { Affine2<>::projection(P{Q(1), Q(2)}, P{Q(1), Q(2)}); }
            if (probe == "exact-reflection-point") { Affine2<>::reflection(P{Q(1), Q(2)}, P{Q(1), Q(2)}); }
            if (probe == "exact-similarity-point") { Affine2<>::similarity(P{Q(1), Q(2)}, P{Q(1), Q(2)}, P{}, P{Q(3), Q(4)}); }
            if (probe == "exact-overflow") { auto big = Affine2<>::scaling(Q(lll(1) << 100), Q(1)); auto square = big * big; cout << square.a << '\n'; }
            cerr << "FAIL assertion probe returned: " << probe << '\n'; return 1;}}
    test::printing(); test::liteHead();
    test::fractions<Affine2Approx>(); test::fractions<test::LiteMap>(); test::geometry<Affine2Approx>(); test::geometry<test::LiteMap>();
    test::exact<test::Exact>(); test::exact<test::LiteExact>(); cout << "PASS checks=" << test::checks << " seed=" << test::seed << '\n';}
