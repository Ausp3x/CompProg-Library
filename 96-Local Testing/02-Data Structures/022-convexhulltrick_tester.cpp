#include "../../02-Data Structures/022-convexhulltrick.hpp"
#include "../../02-Data Structures/022-convexhulltrick_lite.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20261028;
    string mode = "full", context;
    lng checks = 0;
    using Rng = std::mt19937_64;
    constexpr lng LIM = (1LL << 62) - 1, LCM = 1000000000, LCB = 1000000000000000000;
    lng rnd(Rng &rng, lng lo, lng hi) { return lo + lng(rng() % ulng(hi - lo + 1)); }
    template<typename T> string show(const T &x) { std::ostringstream s; s << x; return s.str(); }
    template<std::floating_point T> string show(const T &x) { std::ostringstream s; s << std::setprecision(std::numeric_limits<T>::max_digits10) << x; return s.str(); }
    template<typename T, typename U> string show(const pair<T, U> &p) { return "(" + show(p.first) + "," + show(p.second) + ")"; }
    template<typename T> string show(const vector<T> &v) {
        string res = "[";
        for (size_t i = 0; i < v.size(); ++i) { res += (i ? "," : "") + show(v[i]); }
        return res + "]";}

    // The full structures, or their Lite forms (022-convexhulltrick_lite.hpp) when LT; every test below runs on both.
    template<bool MAX, bool LT, typename T = lng> using MCHT = std::conditional_t<LT, MonotoneCHTLite<T, MAX>, MonotoneCHT<MAX, T>>;
    template<bool MAX, bool LT, typename T = lng> using RCHT = std::conditional_t<LT, RollbackCHTLite<T, MAX>, RollbackCHT<MAX, T>>;
    template<bool MAX, bool LT, typename T = lng> using PCHT = std::conditional_t<LT, PerMonotoneCHTLite<T, MAX>, PerMonotoneCHT<MAX, T>>;
    template<bool MAX, bool LT, typename T = lng> using SCHT = std::conditional_t<LT, StaticSegmentCHTLite<T, MAX>, StaticSegmentCHT<MAX, T>>;
    struct L { lng m, b; };
    // Lines of the current history, printed (first 40) as the reproducer on failure.
    const vector<L> *hist = nullptr;
    string showLines() {
        if (!hist) { return ""; }
        string s = " lines(" + show(hist->size()) + ")=[";
        for (size_t i = 0; i < hist->size() && i < 40; ++i) { s += (i ? " " : "") + show((*hist)[i].m) + "x+" + show((*hist)[i].b); }
        return s + (hist->size() > 40 ? " ...]" : "]");}
    [[noreturn]] void fail(const string &msg) { throw std::runtime_error(context + " " + msg + showLines()); }
    template<typename T, typename U> void checkEqual(const T &got, const U &want, const string &op) {
        ++checks;
        if (!(got == want)) { fail("operation=" + op + " expected=" + show(want) + " actual=" + show(got)); }}
    // checkEqual that builds the operation text only on failure.
    template<typename T, typename U, typename F> void checkLazy(const T &got, const U &want, F op) {
        ++checks;
        if (!(got == want)) { fail("operation=" + op() + " expected=" + show(want) + " actual=" + show(got)); }}

    lll at(const L &f, lng x) { return lll(f.m) * x + f.b; }
    // Floating lines; Q<T> is the brute-force oracle type (long double for double, _Float128 for long double).
    template<typename T> struct FL { T m, b; };
    template<typename T> using Q = std::conditional_t<std::is_same_v<T, double>, long double, _Float128>;
    _Float128 at(const FL<double> &f, double x) { return _Float128(f.m) * _Float128(x) + _Float128(f.b); }
    _Float128 at(const FL<long double> &f, long double x) { return _Float128(f.m) * _Float128(x) + _Float128(f.b); }
    lng narrow(lll v) {
        if (v <= LLONG_MIN || v >= LLONG_MAX) { fail("test input outside the domain: oracle value does not fit"); }
        return lng(v);}
    // Brute force over every added line in __int128; ls is nonempty.
    template<bool MAX, bool LT = false> lll brute(const vector<L> &ls, lng x) {
        lll res = at(ls[0], x);
        for (auto &f : ls) { res = MAX ? max(res, at(f, x)) : min(res, at(f, x)); }
        return res;}

    // {value, id}: value equals want and line id attains it; without want, id is the front-most optimal hull line: no optimal line has a larger
    // slope (min) or smaller slope (max), and no earlier line is identical.
    template<bool MAX, bool LT = false> void checkMono(pair<lng, int> got, const vector<L> &ls, lng x, const char *op, const char *kind, const lll *want = nullptr) {
        auto where = [&] { return string(op) + " " + kind + " x=" + show(x); };
        if (ls.empty()) {
            checkLazy(got, pair<lng, int>(MCHT<MAX, LT>::NONE, -1), [&] { return where() + " empty"; });
            return;}
        checkLazy(got.first, narrow(want ? *want : brute<MAX, LT>(ls, x)), [&] { return where() + " value"; });
        auto [v, id] = got;
        ++checks;
        if (id < 0 || id >= int(ls.size()) || at(ls[size_t(id)], x) != v) { fail("operation=" + where() + " line id=" + show(id) + " does not attain value " + show(v)); }
        if (want) { return; }
        const L &g = ls[size_t(id)];
        for (int i = 0; i < int(ls.size()); ++i) {
            const L &f = ls[size_t(i)];
            if (at(f, x) == v && ((MAX ? f.m < g.m : f.m > g.m) || (f.m == g.m && f.b == g.b && i < id))) {
                fail("operation=" + where() + " line id=" + show(id) + " is not the front-most optimal line: line " + show(i) + " is optimal too");}}}

    template<bool MAX, bool LT = false> struct Mono {
        MCHT<MAX, LT> c;
        vector<L> ls;
        lng lo = 0, hi = 0;
        bool valid(lng m) const { return ls.empty() || m <= lo || m >= hi; }
        void add(lng m, lng b) {
            lo = ls.empty() ? m : min(lo, m); hi = ls.empty() ? m : max(hi, m);
            c.addLine(m, b);
            ls.push_back({m, b});}
        // query first, then queryMonotone must return the identical {value, id}.
        void query(lng x, const char *op) {
            hist = &ls;
            auto got = std::as_const(c).query(x);
            checkMono<MAX, LT>(got, ls, x, op, "query");
            checkLazy(c.queryMonotone(x), got, [&] { return string(op) + " queryMonotone equals query x=" + show(x); });}
    };
    template<bool MAX, bool LT = false> struct Cont {
        LineContainer<MAX> c;
        vector<L> ls;
        void add(lng m, lng b) {
            c.addLine(m, b);
            ls.push_back({m, b});}
        void query(lng x, const char *op) {
            hist = &ls;
            lng got = std::as_const(c).query(x);
            auto where = [&] { return string(op) + " LineContainer query x=" + show(x); };
            if (ls.empty()) { checkLazy(got, LineContainer<MAX>::NONE, where); }
            else { checkLazy(got, narrow(brute<MAX, LT>(ls, x)), where); }}
    };

    // RollbackCHT beside the stack of its live lines, which its ids index.
    template<bool MAX, bool LT = false> struct Roll {
        RCHT<MAX, LT> c;
        vector<L> ls;
        // A slope at most (min) or at least (max) the last live one, at most span from it and inside [-M, M].
        lng slope(Rng &rng, lng M, lng span) const {
            if (ls.empty()) { return rnd(rng, -M, M); }
            lng m = ls.back().m;
            return MAX ? rnd(rng, m, min(M, m + span)) : rnd(rng, max(-M, m - span), m);}
        void add(lng m, lng b) {
            c.addLine(m, b);
            ls.push_back({m, b});}
        void undo() {
            c.undo();
            ls.pop_back();}
        void query(lng x, const char *op) {
            hist = &ls;
            checkMono<MAX, LT>(std::as_const(c).query(x), ls, x, op, "RollbackCHT query");}
    };

    // PerMonotoneCHT beside each version's parent version and line; a version's lines are its chain of versions, oldest first.
    template<bool MAX, bool LT = false> struct Pers {
        PCHT<MAX, LT> c;
        vector<int> par{-1};
        vector<L> line{{0, 0}};
        vector<lng> lastM{0};
        vector<L> ls;
        vector<int> vs;
        void chain(int v) {
            ls.clear(); vs.clear();
            for (; v > 0; v = par[size_t(v)]) { ls.push_back(line[size_t(v)]); vs.push_back(v); }
            reverse(ls.begin(), ls.end()); reverse(vs.begin(), vs.end());}
        int add(int v, lng m, lng b) {
            int id = c.addLine(v, m, b);
            checkEqual(id, int(par.size()), "PerMonotoneCHT returned version");
            par.push_back(v); line.push_back({m, b}); lastM.push_back(m);
            return id;}
        // A slope at most (min) or at least (max) every slope of version v, at most span from them and inside [-M, M].
        lng slope(Rng &rng, int v, lng M, lng span) const {
            if (v == 0) { return rnd(rng, -M, M); }
            lng m = lastM[size_t(v)];
            return MAX ? rnd(rng, m, min(M, m + span)) : rnd(rng, max(-M, m - span), m);}
        // The id is a version on v's chain; checkMono takes its position there.
        pair<lng, int> query(int v, lng x, const char *op) {
            chain(v);
            hist = &ls;
            auto [val, id] = std::as_const(c).query(v, x);
            int pos = id < 0 ? -1 : int(std::find(vs.begin(), vs.end(), id) - vs.begin());
            checkMono<MAX, LT>({val, pos == int(vs.size()) ? -2 : pos}, ls, x, op, "PerMonotoneCHT query");
            return {val, id};}
    };

    // A slope at least or at most every slope of h, at most span beyond it and inside [-M, M].
    template<bool MAX, bool LT = false> lng monoSlope(Rng &rng, const Mono<MAX, LT> &h, lng M, lng span) {
        if (h.ls.empty()) { return rnd(rng, -M, M); }
        bool up = rng() & 1;
        if (up && h.hi == M) { up = false; }
        if (!up && h.lo == -M) { up = true; }
        return up ? rnd(rng, h.hi, min(M, h.hi + span)) : rnd(rng, max(-M, h.lo - span), h.lo);}
    // Query x patterns: 0 increasing, 1 decreasing, 2 constant, 3 random, 4 alternating extremes, 5 zigzag.
    lng nextX(Rng &rng, int pattern, lng &cur, int k, lng X) {
        lng d = rnd(rng, 0, X / 8 + 1);
        if (pattern == 0 || (pattern == 5 && k / 16 % 2 == 0)) { cur = min(X, cur + d); }
        else if (pattern == 1 || pattern == 5) { cur = max(-X, cur - d); }
        else if (pattern == 3) { cur = rnd(rng, -X, X); }
        else if (pattern == 4) { cur = k & 1 ? rnd(rng, -X, -X / 2) : rnd(rng, X / 2, X); }
        return cur;}
    vector<lng> sweep(int kind, lng W) {
        vector<lng> xs;
        for (lng x = -W; x <= W; ++x) { xs.push_back(x); }
        if (kind == 1) { reverse(xs.begin(), xs.end()); }
        if (kind == 2) {
            vector<lng> ys;
            for (lng i = 0; i <= W; ++i) { ys.push_back(-W + i); ys.push_back(W - i); }
            xs = ys;}
        return xs;}

    template<bool MAX, bool LT = false> void edges() {
        context = string("edges ") + (MAX ? "max" : "min");
        checkEqual(MCHT<MAX, LT>::NONE, MAX ? LLONG_MIN : LLONG_MAX, "MonotoneCHT NONE");
        checkEqual(LineContainer<MAX>::NONE, MAX ? LLONG_MIN : LLONG_MAX, "LineContainer NONE");
        Mono<MAX, LT> e; Cont<MAX, LT> f;
        for (lng x : vector<lng>{0, -LIM, LIM, LLONG_MIN, LLONG_MAX}) { e.query(x, "empty"); f.query(x, "empty"); }
        // Hand values validate the oracle: a single line 3x - 7, then 3x + 1 and -2x - 6 crossing at x = -7/5.
        Mono<MAX, LT> one; one.add(3, -7);
        hist = &one.ls;
        checkEqual(one.c.query(2), pair<lng, int>(-1, 0), "single line query"); checkEqual(one.c.query(-4), pair<lng, int>(-19, 0), "single line query x=-4");
        checkEqual(one.c.queryMonotone(-4), pair<lng, int>(-19, 0), "single line queryMonotone");
        Mono<MAX, LT> two; two.add(3, 1); two.add(-2, -6);
        Cont<MAX, LT> ctwo; ctwo.add(3, 1); ctwo.add(-2, -6);
        hist = &two.ls;
        checkEqual(two.c.query(-2), pair<lng, int>(MAX ? -2 : -5, MAX ? 1 : 0), "two lines x=-2");
        checkEqual(two.c.query(-1), pair<lng, int>(MAX ? -2 : -4, MAX ? 0 : 1), "two lines x=-1");
        checkEqual(two.c.queryMonotone(-1), pair<lng, int>(MAX ? -2 : -4, MAX ? 0 : 1), "two lines queryMonotone x=-1");
        checkEqual(ctwo.c.query(-2), lng(MAX ? -2 : -5), "LineContainer two lines x=-2"); checkEqual(ctwo.c.query(-1), lng(MAX ? -2 : -4), "LineContainer two lines x=-1");
        checkEqual(lng(brute<MAX, LT>(two.ls, -2)), lng(MAX ? -2 : -5), "brute two lines x=-2"); checkEqual(lng(brute<MAX, LT>(two.ls, -1)), lng(MAX ? -2 : -4), "brute two lines x=-1");
        for (lng x = -12; x <= 12; ++x) { one.query(x, "single"); two.query(x, "two"); ctwo.query(x, "two"); }
        // Identical and dominated lines still consume ids: the 3rd call duplicates line 0, the 4th has slope 3 and a worse intercept.
        Mono<MAX, LT> dup; dup.add(1, 0); dup.add(1, 0); dup.add(-1, 0); dup.add(-1, MAX ? -5 : 5); dup.add(-1, MAX ? 3 : -3);
        hist = &dup.ls;
        checkEqual(dup.c.query(-10), pair<lng, int>(MAX ? 13 : -10, MAX ? 4 : 0), "duplicates x=-10");
        checkEqual(dup.c.query(10), pair<lng, int>(MAX ? 10 : -13, MAX ? 0 : 4), "duplicates x=10");
        for (lng x = -6; x <= 6; ++x) { dup.query(x, "duplicates"); }
        // Slope-zero lines at the extreme x of lng, slopes +-1 near them.
        for (int r = 0; r < 2; ++r) {
            Mono<MAX, LT> h; Cont<MAX, LT> g;
            for (lng b : vector<lng>{5, -LIM, LIM, 0}) { h.add(0, b); g.add(0, b); }
            if (r) { h.add(1, -5); g.add(1, -5); h.add(-1, 3); g.add(-1, 3); h.add(1, 4); g.add(1, 4); g.add(0, -2); }
            vector<lng> xs = {0, 1, -1, LLONG_MAX - 10, LLONG_MIN + 10, LIM, -LIM, 1LL << 62, -(1LL << 62)};
            if (!r) { xs.insert(xs.end(), {LLONG_MAX, LLONG_MIN}); }
            for (lng x : xs) { h.query(x, "huge x"); g.query(x, "huge x"); }}}

    // Two lines crossing at integer and non-integer points of both signs; queries around the breakpoint, both insertion orders.
    template<bool MAX, bool LT = false> void crossings(Rng &rng, int randomPairs) {
        context = string("crossings ") + (MAX ? "max" : "min");
        for (lng m1 = -4; m1 <= 4; ++m1) {
            for (lng m2 = -4; m2 <= 4; ++m2) {
                for (lng b1 : {-9, -4, -1, 0, 2, 7}) {
                    for (lng b2 : {-8, -3, 0, 1, 6}) {
                        Mono<MAX, LT> h; Cont<MAX, LT> g;
                        h.add(m1, b1); h.add(m2, b2); g.add(m1, b1); g.add(m2, b2);
                        lng p = m1 == m2 ? 0 : (b2 - b1) / (m1 - m2);
                        for (lng x = p - 3; x <= p + 3; ++x) { h.query(x, "small pair"); g.query(x, "small pair"); }}}}}
        for (int r = 0; r < randomPairs; ++r) {
            lng m1 = rnd(rng, -LCM, LCM), m2 = rnd(rng, -LCM, LCM), b1 = rnd(rng, -LCB / 2, LCB / 2), p = rnd(rng, -LCM + 3, LCM - 3);
            if (r % 3 == 0) { m2 = m1 + (m1 < LCM ? 1 : -1); }
            lll b2 = b1 + lll(m1 - m2) * p + (m1 == m2 ? 0 : rnd(rng, -abs(m1 - m2) + 1, abs(m1 - m2) - 1));
            if (b2 < -LCB || b2 > LCB) { continue; }
            Mono<MAX, LT> h; Cont<MAX, LT> g;
            if (r & 1) { h.add(m1, b1); h.add(m2, lng(b2)); g.add(m1, b1); g.add(m2, lng(b2)); }
            else { h.add(m2, lng(b2)); h.add(m1, b1); g.add(m2, lng(b2)); g.add(m1, b1); }
            for (lng x = p - 2; x <= p + 2; ++x) { h.query(x, "random pair"); g.query(x, "random pair"); }}}

    // Concurrent and nearly concurrent triples and a quadruple in every insertion order (MonotoneCHT: every valid order).
    template<bool MAX, bool LT = false> void concurrent() {
        context = string("concurrent ") + (MAX ? "max" : "min");
        vector<vector<L>> sets = {{{-2, 2}, {0, 5}, {2, 8}}, {{-1, 14}, {0, 7}, {1, 0}}, {{-1, 0}, {0, 0}, {1, 0}}, {{-2, 2}, {0, 5}, {2, 9}}, {{-2, 2}, {0, 5}, {2, 7}}, {{-3, 0}, {0, 0}, {0, 0}, {3, 0}}, {{-2, 0}, {-1, 0}, {1, 0}, {2, 0}}, {{-3, -3}, {-1, -1}, {1, 1}, {3, 3}}};
        for (auto &set : sets) {
            vector<int> perm(set.size());
            iota(perm.begin(), perm.end(), 0);
            do {
                Mono<MAX, LT> h; Cont<MAX, LT> g;
                bool ok = true;
                for (int i : perm) {
                    auto f = set[size_t(i)];
                    g.add(f.m, f.b);
                    ok = ok && h.valid(f.m);
                    if (ok) { h.add(f.m, f.b); }
                    for (lng x = -12; x <= 12; ++x) {
                        g.query(x, "concurrent");
                        if (ok) { h.query(x, "concurrent"); }}}} while (std::next_permutation(perm.begin(), perm.end()));}}

    // Tie rule: the pointer reaches each tie point x0 from both sides, step by step and by jumps, on a fresh copy of h.
    template<bool MAX, bool LT = false> void approach(Mono<MAX, LT> h, lng x0, const char *op) {
        for (lng x : {x0 - 6, x0 - 1, x0, x0 + 6, x0 + 1, x0, x0 - 1, x0, x0 + 1, x0, x0}) { h.query(x, op); }
        for (lng x = x0 - 4; x <= x0 + 4; ++x) { h.query(x, op); }
        for (lng x = x0 + 4; x >= x0 - 4; --x) { h.query(x, op); }}
    // y = x and y = -x at 0 (hand ids), concurrent triples and a quadruple in every valid order, and lines with every breakpoint at an integer.
    template<bool MAX, bool LT = false> void ties() {
        context = string("ties ") + (MAX ? "max" : "min");
        for (int r = 0; r < 2; ++r) {
            Mono<MAX, LT> h;
            h.add(r ? -1 : 1, 0); h.add(r ? 1 : -1, 0);
            hist = &h.ls;
            // Front-most: the larger slope for min, the smaller for max.
            checkEqual(std::as_const(h.c).query(0), pair<lng, int>(0, MAX != bool(r) ? 1 : 0), "y=x, y=-x query x=0");
            approach(h, 0, "y=x, y=-x");
            for (lng x0 : {-3, 3}) {
                Mono<MAX, LT> g = h;
                g.query(x0, "y=x, y=-x from far");
                checkEqual(g.c.queryMonotone(0), pair<lng, int>(0, MAX != bool(r) ? 1 : 0), "y=x, y=-x queryMonotone x=0 from x=" + show(x0));}}
        for (lng x0 : {-3, 0, 4}) {
            for (vector<lng> ms : vector<vector<lng>>{{-1, 0, 1}, {-5, -2, 3}, {-3, -1, 0, 2}, {-2, 0, 0, 2}}) {
                do {
                    Mono<MAX, LT> h;
                    bool ok = true;
                    for (lng m : ms) {
                        ok = ok && h.valid(m);
                        if (!ok) { break; }
                        h.add(m, 7 - m * x0);
                        approach(h, x0, "concurrent");}} while (std::next_permutation(ms.begin(), ms.end()));}}
        // b = s m (m - 1) / 2: consecutive slopes cross at integer x, so ties at every breakpoint (s = 1 min hull, s = -1 max hull).
        for (lng s : {1, -1}) {
            for (int order = 0; order < 3; ++order) {
                Mono<MAX, LT> h;
                for (int i = 0; i <= 8; ++i) {
                    lng m = order == 0 ? i - 4 : order == 1 ? 4 - i : (i & 1 ? 1 : -1) * ((i + 1) / 2);
                    h.add(m, s * m * (m - 1) / 2);
                    for (lng x : sweep(int(i % 3), 6)) { h.query(x, "integer breakpoints"); }}
                for (lng x0 = -5; x0 <= 5; ++x0) { approach(h, x0, "integer breakpoints"); }}}}

    // Slopes and intercepts near +-(2^62 - 1) with x in {-1, 0, 1}: every ordered pair, then random histories.
    template<bool MAX, bool LT = false> void extremes(Rng &rng, int runs) {
        context = string("extremes ") + (MAX ? "max" : "min");
        vector<lng> E = {-LIM, -LIM + 1, -(1LL << 61), -1, 0, 1, 1LL << 61, LIM - 1, LIM};
        for (lng m1 : E) {
            for (lng b1 : E) {
                for (lng m2 : E) {
                    for (lng b2 : E) {
                        Mono<MAX, LT> h; Cont<MAX, LT> g;
                        h.add(m1, b1); h.add(m2, b2); g.add(m1, b1); g.add(m2, b2);
                        for (lng x = -1; x <= 1; ++x) { h.query(x, "extreme pair"); g.query(x, "extreme pair"); }}}}}
        for (int r = 0; r < runs; ++r) {
            Mono<MAX, LT> h; Cont<MAX, LT> g;
            int n = int(rnd(rng, 1, 16));
            for (int i = 0; i < n; ++i) {
                lng b = rng() & 1 ? E[size_t(rnd(rng, 0, 8))] : rnd(rng, -LIM, LIM), m;
                if (rng() & 1) {
                    vector<lng> ok;
                    for (lng e : E) {
                        if (h.valid(e)) { ok.push_back(e); }}
                    m = ok[size_t(rnd(rng, 0, lng(ok.size()) - 1))];}
                else { m = monoSlope(rng, h, LIM, LIM); }
                h.add(m, b); g.add(rng() & 1 ? m : rnd(rng, -LIM, LIM), b);
                for (lng x = -1; x <= 1; ++x) { h.query(x, "extreme random"); g.query(x, "extreme random"); }}}}

    // |m * x| or |m * x + b| reaching 2^63 - 2 at the queried x, which overflows a negated side that assumes a narrower domain.
    template<bool MAX, bool LT = false> void boundary() {
        context = string("boundary ") + (MAX ? "max" : "min");
        const lll K = (lll(1) << 63) - 2;
        vector<lng> S = {-3, -2, -1, 0, 1, 2, 3}, B = {-LIM, -(1LL << 61), -1, 0, 1, 1LL << 61, LIM}, X = {0};
        for (lng m = 1; m <= 3; ++m) {
            for (lll v : {K / m, (K - LIM) / m}) { X.push_back(lng(v)); X.push_back(lng(-v)); }}
        for (lng x : X) {
            for (int dir = 0; dir < 2; ++dir) {
                Mono<MAX, LT> h; Cont<MAX, LT> g;
                for (int i = 0; i < 7; ++i) {
                    lng m = S[size_t(dir ? 6 - i : i)];
                    for (lng b : B) {
                        lll v = lll(m) * x;
                        if (v < -K || v > K || v + b < -K || v + b > K) { continue; }
                        h.add(m, b); g.add(m, b);
                        h.query(x, "boundary"); g.query(x, "boundary");}}}}}

    // Random histories with interleaved queries in the given box; x follows one of the nextX patterns.
    template<bool MAX, bool LT = false> void monoRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            Mono<MAX, LT> h;
            int n = int(rnd(rng, 1, maxN)), pattern = int(rnd(rng, 0, 5)), qs = 0;
            lng cur = pattern == 0 ? -X : pattern == 1 ? X : rnd(rng, -X, X), span = max(M >> rnd(rng, 0, 4), lng(1));
            context = string("MonotoneCHT random ") + (MAX ? "max " : "min ") + name + " run=" + show(r) + " pattern=" + show(pattern);
            h.query(cur, "start");
            while (int(h.ls.size()) < n || qs < 2 * n) {
                if (int(h.ls.size()) < n && (qs >= 2 * n || rng() % 3 == 0)) {
                    L f = h.ls.empty() ? L{0, 0} : h.ls[size_t(rnd(rng, 0, lng(h.ls.size()) - 1))];
                    if (!h.ls.empty() && rng() % 8 == 0 && h.valid(f.m)) { h.add(f.m, rng() & 1 ? f.b : rnd(rng, -B, B)); }
                    else { h.add(monoSlope(rng, h, M, span), rnd(rng, -B, B)); }}
                else { h.query(nextX(rng, pattern, cur, qs++, X), "random"); }}}}
    // RollbackCHT: random walks of addLine (3/8; 1/8 of them repeat the last slope, half with its intercept), undo (2/8, 1/16 of
    // them back to empty) and queries following a nextX pattern.
    template<bool MAX, bool LT = false> void rollRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            Roll<MAX, LT> h;
            int steps = int(rnd(rng, 1, 6 * maxN)), pattern = int(rnd(rng, 0, 5)), qs = 0;
            lng cur = rnd(rng, -X, X), span = max(M >> rnd(rng, 0, 4), lng(1));
            context = string("RollbackCHT random ") + (MAX ? "max " : "min ") + name + " run=" + show(r) + " pattern=" + show(pattern);
            h.query(cur, "start");
            for (int st = 0; st < steps; ++st) {
                int k = int(rng() % 8);
                if (k < 3 && int(h.ls.size()) < maxN) {
                    if (!h.ls.empty() && rng() % 8 == 0) { h.add(h.ls.back().m, rng() & 1 ? h.ls.back().b : rnd(rng, -B, B)); }
                    else { h.add(h.slope(rng, M, span), rnd(rng, -B, B)); }}
                else if (k < 5 && !h.ls.empty()) {
                    h.undo();
                    while (rng() % 16 == 0 && !h.ls.empty()) { h.undo(); }}
                else { h.query(nextX(rng, pattern, cur, qs++, X), "random"); }}}}
    // Every valid sequence of up to depth lines from [-S, S]^2 through addLine and undo; all x in [-W, W] after each addLine and undo.
    template<bool MAX, bool LT = false> void rollDfs(Roll<MAX, LT> &h, int depth, lng S, lng W, lng &nodes) {
        for (lng x = -W; x <= W; ++x) { h.query(x, "exhaustive"); }
        if (depth == 0) { return; }
        for (lng m = -S; m <= S; ++m) {
            if (!h.ls.empty() && (MAX ? m < h.ls.back().m : m > h.ls.back().m)) { continue; }
            for (lng b = -S; b <= S; ++b) {
                h.add(m, b);
                ++nodes;
                rollDfs(h, depth - 1, S, W, nodes);
                h.undo();
                for (lng x = -W; x <= W; x += 2) { h.query(x, "exhaustive after undo"); }}}}
    // A deep walk of n steps (2/3 addLine, 1/3 undo) in the Library Checker box, then undo to empty; q queries against the brute force.
    template<bool MAX, bool LT = false> void rollScale(Rng &rng, int n, int q) {
        Roll<MAX, LT> h;
        context = string("RollbackCHT scale ") + (MAX ? "max" : "min") + " n=" + show(n);
        lng span = max(6 * LCM / n, lng(1));
        int every = max(2 * n / q, 1);
        for (int st = 0; st < n; ++st) {
            if (h.ls.empty() || rng() % 3) { h.add(h.slope(rng, LCM, span), rnd(rng, -LCB, LCB)); }
            else { h.undo(); }
            if (st % every == 0) { h.query(rnd(rng, -LCM, LCM), "walk"); }}
        for (int st = 0; !h.ls.empty(); ++st) {
            h.undo();
            if (st % every == 0) { h.query(rnd(rng, -LCM, LCM), "undo to empty"); }}
        h.query(0, "empty after the walk");}
    // Equal slopes at every hull position: a lower intercept replaces the last line (the only one, or after others), an equal or
    // higher one changes nothing; undo restores each; ties of y = x and y = -x.
    template<bool MAX, bool LT = false> void rollEdges() {
        context = string("RollbackCHT edges ") + (MAX ? "max" : "min");
        checkEqual(RCHT<MAX, LT>::NONE, MCHT<MAX, LT>::NONE, "RollbackCHT NONE");
        lng sg = MAX ? -1 : 1;
        vector<vector<L>> cases{{{0, 5}, {0, 3}}, {{0, 3}, {0, 3}}, {{0, 3}, {0, 5}}, {{2 * sg, 0}, {0, 5}, {0, 1}}, {{2 * sg, 0}, {0, 1}, {0, 5}},
                                {{sg, 0}, {-sg, 0}}, {{3 * sg, 0}, {sg, 2}, {-sg, 6}, {-sg, 6}, {-3 * sg, 12}}, {{sg, 0}, {0, 0}, {-sg, 0}}};
        for (auto &cs : cases) {
            Roll<MAX, LT> h;
            for (auto [m, b] : cs) {
                h.add(m, b);
                for (lng x = -6; x <= 6; ++x) { h.query(x, "edges add"); }}
            while (!h.ls.empty()) {
                h.undo();
                for (lng x = -6; x <= 6; ++x) { h.query(x, "edges undo"); }}}}

    // PerMonotoneCHT: versions branching from the latest (1/2) or a random one, 1/8 of the lines repeating the base's last slope;
    // queries on the new version and an older one; every answer recorded at creation is given again at the end.
    template<bool MAX, bool LT = false> void persRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            Pers<MAX, LT> h;
            int n = int(rnd(rng, 1, maxN));
            lng span = max(M >> rnd(rng, 0, 4), lng(1));
            context = string("PerMonotoneCHT random ") + (MAX ? "max " : "min ") + name + " run=" + show(r);
            vector<tuple<int, lng, pair<lng, int>>> rec;
            rec.emplace_back(0, 0, h.query(0, 0, "empty"));
            for (int i = 0; i < n; ++i) {
                int v = rng() % 2 ? int(h.par.size()) - 1 : int(rnd(rng, 0, lng(h.par.size()) - 1));
                lng m = v > 0 && rng() % 8 == 0 ? h.lastM[size_t(v)] : h.slope(rng, v, M, span);
                int w = h.add(v, m, rnd(rng, -B, B));
                for (int k = 0; k < 3; ++k) {
                    lng x = rnd(rng, -X, X);
                    rec.emplace_back(w, x, h.query(w, x, "new version"));}
                int o = int(rnd(rng, 0, w));
                h.query(o, rnd(rng, -X, X), "older version");}
            for (auto &[v, x, was] : rec) { checkEqual(std::as_const(h.c).query(v, x), was, "version " + show(v) + " unchanged at x=" + show(x)); }}}
    // Every valid sequence of up to depth lines from [-S, S]^2, each on a version of the previous one; all x in [-W, W] on each.
    template<bool MAX, bool LT = false> void persDfs(Pers<MAX, LT> &h, int v, int depth, lng S, lng W, lng &nodes) {
        for (lng x = -W; x <= W; ++x) { h.query(v, x, "exhaustive"); }
        if (depth == 0) { return; }
        for (lng m = -S; m <= S; ++m) {
            if (v > 0 && (MAX ? m < h.lastM[size_t(v)] : m > h.lastM[size_t(v)])) { continue; }
            for (lng b = -S; b <= S; ++b) {
                ++nodes;
                persDfs(h, h.add(v, m, b), depth - 1, S, W, nodes);}}}
    // merge of two random hulls: queries against the union of their lines (ids of the second offset by the first's count), then
    // further lines at either end of the merged slopes; merges with empty hulls.
    template<bool MAX, bool LT = false> void mergeRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            Mono<MAX, LT> a, b;
            lng span = max(M >> rnd(rng, 0, 4), lng(1));
            context = string("MonotoneCHT merge ") + (MAX ? "max " : "min ") + name + " run=" + show(r);
            for (Mono<MAX, LT> *h : {&a, &b}) {
                int n = rng() % 8 == 0 ? 0 : int(rnd(rng, 1, maxN));
                for (int i = 0; i < n; ++i) {
                    L f = h->ls.empty() ? L{0, 0} : h->ls[size_t(rnd(rng, 0, lng(h->ls.size()) - 1))];
                    if (!h->ls.empty() && rng() % 8 == 0 && h->valid(f.m)) { h->add(f.m, f.b); }
                    else { h->add(monoSlope(rng, *h, M, span), rnd(rng, -B, B)); }}}
            // A third of the runs merge a subsequence of a's own lines, so identical lines meet.
            if (rng() % 3 == 0) {
                b = Mono<MAX, LT>{};
                for (const L &f : a.ls) { if (rng() % 2) { b.add(f.m, f.b); } }}
            a.c.merge(b.c);
            checkEqual(a.c.cnt, int(a.ls.size() + b.ls.size()), "merge counts the lines of both");
            for (auto &f : b.ls) {
                a.lo = a.ls.empty() ? f.m : min(a.lo, f.m); a.hi = a.ls.empty() ? f.m : max(a.hi, f.m);
                a.ls.push_back(f);}
            lng cur = rnd(rng, -X, X);
            for (int k = 0; k < 8; ++k) { a.query(nextX(rng, 3, cur, k, X), "merged"); }
            for (int i = 0; i < 4; ++i) {
                a.add(monoSlope(rng, a, M, span), rnd(rng, -B, B));
                a.query(rnd(rng, -X, X), "after merge");}}}
    // Parabolas a * (x - p)^2 + c with one a: p sorted so that every monotone structure takes the slopes -2 * a * p; each
    // structure's queryParabola against the brute force over the parabolas, ids attaining it.
    // StaticSegmentCHT oracle: the best line among the calls covering x (l <= x <= r) in __int128, NONE where none covers it.
    template<bool MAX, bool LT = false> lng segBrute(const vector<tuple<lng, lng, L>> &all, lng x) {
        lll res = 0;
        bool any = false;
        for (auto &[l, r, f] : all) {
            if (l <= x && x <= r && (!any || (MAX ? at(f, x) > res : at(f, x) < res))) { res = at(f, x); any = true; }}
        return any ? narrow(res) : SCHT<MAX, LT>::NONE;}
    // Query points within [-X, X]: uniform, a call's end l, r or r + 1 (clipped), or a repeat of an earlier point; unsorted.
    lng segPoint(Rng &rng, const vector<tuple<lng, lng, L>> &all, const vector<lng> &xs, lng X) {
        if (!xs.empty() && rng() % 5 == 0) { return xs[size_t(rnd(rng, 0, lng(xs.size()) - 1))]; }
        if (all.empty() || rng() % 3) { return rnd(rng, -X, X); }
        auto [l, r, f] = all[size_t(rnd(rng, 0, lng(all.size()) - 1))];
        lng x = rng() % 3 == 0 ? l : rng() & 1 ? r : r + (r < X);
        return min(max(x, -X), X);}
    // StaticSegmentCHT at the ends of lng: a line covers LLONG_MIN and LLONG_MAX, a segment [l, r) neither r nor beyond.
    template<bool MAX, bool LT = false> void segEnds() {
        SCHT<MAX, LT> h, g;
        lng s1 = MAX ? 8 : 3, s2 = MAX ? 9 : 2;
        h.addLine(0, 5); h.addSegment(LLONG_MAX - 1, LLONG_MAX, 0, s1); h.addSegment(LLONG_MIN, LLONG_MIN + 1, 0, s2);
        checkEqual(h.query({LLONG_MAX, LLONG_MIN, LLONG_MAX - 1, 0}), vector<lng>{5, s2, s1, 5}, "StaticSegmentCHT ends of lng");
        g.addSegment(0, LLONG_MAX, 0, 1);
        checkEqual(g.query({LLONG_MAX, LLONG_MAX - 1}), vector<lng>{SCHT<MAX, LT>::NONE, 1}, "StaticSegmentCHT segment end");}
    // StaticSegmentCHT: n calls (1/4 addLine, 1/8 empty or reversed segments, 1/8 repeating an earlier slope, the rest segments
    // with ends in [-X - 2, X + 2]) and two queries of up to 3 * maxN points (1/10 empty), every answer against segBrute.
    template<bool MAX, bool LT = false> void segRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            SCHT<MAX, LT> h;
            vector<tuple<lng, lng, L>> all;
            int n = int(rnd(rng, 0, maxN));
            context = string("StaticSegmentCHT random ") + (MAX ? "max " : "min ") + name + " run=" + show(r) + " n=" + show(n);
            for (int i = 0; i < n; ++i) {
                L f{rnd(rng, -M, M), rnd(rng, -B, B)};
                if (!all.empty() && rng() % 8 == 0) { f.m = std::get<2>(all[size_t(rnd(rng, 0, lng(all.size()) - 1))]).m; }
                int k = int(rng() % 8);
                lng l = LLONG_MIN, e = LLONG_MAX;
                if (k < 2) { h.addLine(f.m, f.b); }
                else {
                    l = rnd(rng, -X - 2, X + 2);
                    e = k == 2 ? l - rnd(rng, 0, 2) : rnd(rng, -X - 2, X + 2);
                    h.addSegment(l, e, f.m, f.b);
                    --e;}
                all.emplace_back(l, e, f);}
            for (int pass = 0; pass < 2; ++pass) {
                vector<lng> xs;
                int q = rng() % 10 == 0 ? 0 : int(rnd(rng, 1, 3 * max(maxN, 1)));
                for (int i = 0; i < q; ++i) { xs.push_back(segPoint(rng, all, xs, X)); }
                vector<lng> got = h.query(xs);
                checkEqual(got.size(), xs.size(), "StaticSegmentCHT query size");
                for (size_t i = 0; i < xs.size(); ++i) {
                    checkLazy(got[i], segBrute<MAX, LT>(all, xs[i]), [&] { return "StaticSegmentCHT query x=" + show(xs[i]); });}}}}
    // StaticSegmentCHT at scale: n calls on the Library Checker magnitudes (half long segments, a quarter short, a quarter lines)
    // and n query points; every answer is computed, q of them checked against segBrute.
    template<bool MAX, bool LT = false> void segScale(Rng &rng, int n, int q) {
        context = string("StaticSegmentCHT scale ") + (MAX ? "max" : "min") + " n=" + show(n);
        SCHT<MAX, LT> h;
        vector<tuple<lng, lng, L>> all;
        for (int i = 0; i < n; ++i) {
            L f{rnd(rng, -LCM, LCM), rnd(rng, -LCB, LCB)};
            int k = int(rng() % 4);
            lng l = k == 0 ? LLONG_MIN : rnd(rng, -LCM, LCM), e = k == 0 ? LLONG_MAX : k == 1 ? l + rnd(rng, 1, 1000) : rnd(rng, -LCM, LCM);
            if (k == 0) { h.addLine(f.m, f.b); }
            else { h.addSegment(l, e--, f.m, f.b); }
            all.emplace_back(l, e, f);}
        vector<lng> xs;
        for (int i = 0; i < n; ++i) { xs.push_back(segPoint(rng, all, xs, LCM)); }
        vector<lng> got = h.query(xs);
        for (int k = 0; k < q; ++k) {
            size_t i = size_t(rnd(rng, 0, n - 1));
            checkLazy(got[i], segBrute<MAX, LT>(all, xs[i]), [&] { return "StaticSegmentCHT scale x=" + show(xs[i]); });}}

    template<bool MAX, bool LT = false> void parabolas(Rng &rng, int runs) {
        for (int r = 0; r < runs; ++r) {
            lng a = rnd(rng, -3, 3);
            int n = int(rnd(rng, 1, 30));
            context = string("parabolas ") + (MAX ? "max" : "min") + " a=" + show(a) + " run=" + show(r);
            vector<pair<lng, lng>> ps;
            ps.resize(size_t(n));
            for (auto &[p, c] : ps) { p = rnd(rng, -1000, 1000); c = rnd(rng, -1000000, 1000000); }
            sort(ps.begin(), ps.end());
            if ((a > 0) == MAX) { reverse(ps.begin(), ps.end()); }
            MCHT<MAX, LT> mono; LineContainer<MAX> cont; RCHT<MAX, LT> roll; PCHT<MAX, LT> pers;
            int ver = 0;
            for (int i = 0; i < n; ++i) {
                auto [p, c] = ps[size_t(i)];
                mono.addParabola(a, p, c); cont.addParabola(a, p, c); roll.addParabola(a, p, c);
                ver = pers.addParabola(ver, a, p, c);
                for (int k = 0; k < 4; ++k) {
                    lng x = rnd(rng, -1200, 1200);
                    auto val = [&](int j) { return a * (x - ps[size_t(j)].first) * (x - ps[size_t(j)].first) + ps[size_t(j)].second; };
                    lng want = val(0);
                    for (int j = 1; j <= i; ++j) { want = MAX ? max(want, val(j)) : min(want, val(j)); }
                    string op = "queryParabola x=" + show(x) + " after " + show(i + 1);
                    auto attains = [&](pair<lng, int> got, int id, const string &what) {
                        checkEqual(got.first, want, what + " " + op);
                        checkEqual(0 <= id && id <= i && val(id) == want, true, what + " id attains " + op);};
                    auto gm = mono.queryParabola(a, x), gr = roll.queryParabola(a, x), gp = pers.queryParabola(ver, a, x);
                    attains(gm, gm.second, "MonotoneCHT"); attains(gr, gr.second, "RollbackCHT"); attains(gp, gp.second - 1, "PerMonotoneCHT");
                    checkEqual(cont.queryParabola(a, x), want, "LineContainer " + op);}}
            checkEqual(MCHT<MAX, LT>().queryParabola(a, 5), pair<lng, int>{MCHT<MAX, LT>::NONE, -1}, "empty MonotoneCHT queryParabola");
            checkEqual(LineContainer<MAX>().queryParabola(a, 5), LineContainer<MAX>::NONE, "empty LineContainer queryParabola");
            checkEqual(RCHT<MAX, LT>().queryParabola(a, 5), pair<lng, int>{RCHT<MAX, LT>::NONE, -1}, "empty RollbackCHT queryParabola");
            checkEqual(pers.queryParabola(0, a, 5), pair<lng, int>{PCHT<MAX, LT>::NONE, -1}, "empty PerMonotoneCHT version queryParabola");}}

    // Parabolas past lng (a = +-1, intercepts within 1e17): a * p^2 alone overflows (|p| up to 3.053e9, x within 1.2e9), or
    // a * x^2 does (p of one sign within [0.9e9, 1.4e9], x up to 3.2e9, half beyond 3.04e9 on p's side), while every line, m * x
    // and m * x + b stay in the domain; p sorted as in parabolas; oracle in __int128 at the x where every prefix's answer fits.
    template<bool MAX, bool LT = false> void parabolaWide(Rng &rng, int runs) {
        for (int r = 0; r < runs; ++r) {
            bool bigP = r % 2;
            lng a = rng() & 1 ? 1 : -1, s = rng() & 1 ? 1 : -1, X = bigP ? 1'200'000'000 : 3'200'000'000, B = 100'000'000'000'000'000;
            context = string("wide parabolas ") + (MAX ? "max" : "min") + " a=" + show(a) + " bigP=" + show(bigP) + " run=" + show(r);
            vector<pair<lng, lng>> ps;
            while (ps.size() < 12) {
                lng p = !bigP ? s * rnd(rng, 900'000'000, 1'400'000'000)
                    : (rng() & 1 ? 1 : -1) * (rng() & 1 ? rnd(rng, 3'037'000'000, 3'053'000'000) : rnd(rng, 0, 3'053'000'000));
                lll c = lll(rnd(rng, -B, B)) - lll(a) * p * p;
                if (LLONG_MIN < c && c < LLONG_MAX) { ps.emplace_back(p, lng(c)); }}
            sort(ps.begin(), ps.end());
            if ((a > 0) == MAX) { reverse(ps.begin(), ps.end()); }
            auto val = [&](size_t j, lng x) { return lll(a) * (x - ps[j].first) * (x - ps[j].first) + ps[j].second; };
            auto best = [&](size_t i, lng x) {
                lll w = val(0, x);
                for (size_t j = 1; j <= i; ++j) { w = MAX ? max(w, val(j, x)) : min(w, val(j, x)); }
                return w;};
            vector<lng> xs;
            for (int t = 0; t < 400 && xs.size() < 24; ++t) {
                lng x = t == 0 ? -X : t == 1 ? X : !bigP && t % 2 ? s * rnd(rng, 3'040'000'000, X) : rnd(rng, -X, X);
                bool ok = true;
                for (size_t i = 0; i < ps.size() && ok; ++i) { lll w = best(i, x); ok = LLONG_MIN < w && w < LLONG_MAX; }
                if (ok) { xs.push_back(x); }}
            MCHT<MAX, LT> mono; LineContainer<MAX> cont; RCHT<MAX, LT> roll; PCHT<MAX, LT> pers;
            int ver = 0;
            for (size_t i = 0; i < ps.size(); ++i) {
                auto [p, c] = ps[i];
                mono.addParabola(a, p, c); cont.addParabola(a, p, c); roll.addParabola(a, p, c);
                ver = pers.addParabola(ver, a, p, c);
                for (lng x : xs) {
                    lng want = lng(best(i, x));
                    auto attains = [&](pair<lng, int> got, int id, const char *what) {
                        checkLazy(got.first, want, [&] { return string(what) + " wide queryParabola x=" + show(x); });
                        checkLazy(0 <= id && id <= int(i) && val(size_t(id), x) == want, true, [&] { return string(what) + " wide id x=" + show(x); });};
                    auto gm = mono.queryParabola(a, x), gr = roll.queryParabola(a, x), gp = pers.queryParabola(ver, a, x);
                    attains(gm, gm.second, "MonotoneCHT"); attains(gr, gr.second, "RollbackCHT"); attains(gp, gp.second - 1, "PerMonotoneCHT");
                    checkLazy(cont.queryParabola(a, x), want, [&] { return "LineContainer wide queryParabola x=" + show(x); });}}}}

    // Slope patterns: 0 random, 1 ascending, 2 descending, 3 few distinct, 4 alternating ends; 1/8 of lines repeat an earlier slope.
    template<bool MAX, bool LT = false> void contRandom(Rng &rng, int runs, int maxN, lng M, lng B, lng X, const string &name) {
        for (int r = 0; r < runs; ++r) {
            Cont<MAX, LT> g;
            int n = int(rnd(rng, 1, maxN)), pattern = int(rnd(rng, 0, 4)), qs = 0;
            vector<lng> slopes(size_t(n), 0);
            for (auto &m : slopes) { m = pattern == 3 ? rnd(rng, -2, 2) * (M / 2) : rnd(rng, -M, M); }
            sort(slopes.begin(), slopes.end());
            if (pattern == 2) { reverse(slopes.begin(), slopes.end()); }
            if (pattern == 0) { std::shuffle(slopes.begin(), slopes.end(), rng); }
            if (pattern == 4) {
                vector<lng> t;
                for (int i = 0, j = n - 1; i <= j; ++i, --j) { t.push_back(slopes[size_t(i)]); if (i < j) { t.push_back(slopes[size_t(j)]); }}
                slopes = t;}
            context = string("LineContainer random ") + (MAX ? "max " : "min ") + name + " run=" + show(r) + " pattern=" + show(pattern);
            g.query(rnd(rng, -X, X), "start");
            while (int(g.ls.size()) < n || qs < 2 * n) {
                if (int(g.ls.size()) < n && (qs >= 2 * n || rng() % 3 == 0)) {
                    L f = g.ls.empty() ? L{0, 0} : g.ls[size_t(rnd(rng, 0, lng(g.ls.size()) - 1))];
                    if (!g.ls.empty() && rng() % 8 == 0) { g.add(f.m, rng() & 1 ? f.b : rnd(rng, -B, B)); }
                    else { g.add(slopes[g.ls.size()], rnd(rng, -B, B)); }}
                else {
                    g.query(rnd(rng, -X, X), "random");
                    ++qs;}}}}

    // Every valid insertion sequence of up to depth lines from [-S, S]^2; all x in [-W, W] after each insertion, swept in varying orders.
    template<bool MAX, bool LT = false> void monoDfs(Mono<MAX, LT> &h, int depth, lng S, lng W, lng &nodes) {
        for (lng x : sweep(int(nodes++ % 3), W)) { h.query(x, "exhaustive"); }
        if (depth == 0) { return; }
        for (lng m = -S; m <= S; ++m) {
            for (lng b = -S; b <= S; ++b) {
                if (h.valid(m)) {
                    Mono<MAX, LT> g = h;
                    g.add(m, b);
                    monoDfs(g, depth - 1, S, W, nodes);}}}}
    template<bool MAX, bool LT = false> void contDfs(Cont<MAX, LT> &h, int depth, lng S, lng W, lng &nodes) {
        ++nodes;
        for (lng x = -W; x <= W; ++x) { h.query(x, "exhaustive"); }
        if (depth == 0) { return; }
        for (lng m = -S; m <= S; ++m) {
            for (lng b = -S; b <= S; ++b) {
                Cont<MAX, LT> g = h;
                g.add(m, b);
                contDfs(g, depth - 1, S, W, nodes);}}}
    template<bool MAX, bool LT = false> void exhaustive(lng S, int monoDepth, int contDepth) {
        lng nodes = 0;
        context = string("exhaustive MonotoneCHT ") + (MAX ? "max" : "min") + " box=" + show(S) + " depth=" + show(monoDepth);
        Mono<MAX, LT> h; monoDfs(h, monoDepth, S, 2 * S + 1, nodes);
        context = string("exhaustive LineContainer ") + (MAX ? "max" : "min") + " box=" + show(S) + " depth=" + show(contDepth);
        Cont<MAX, LT> g; contDfs(g, contDepth, S, 2 * S + 1, nodes);
        Cont<MAX, LT> g1; contDfs(g1, contDepth + 1, 1, 3, nodes);
        std::cout << "exhaustive " << (MAX ? "max" : "min") << " sequences=" << nodes << '\n';}

    // Independent oracle for large cases: minimum Li Chao tree over the sorted distinct query points, exact in __int128 (lng lines)
    // or in _Float128 (floating lines: a double product is exact, a long double one rounds at 2^-113).
    template<typename X, typename F> struct LiChao {
        using V = decltype(at(F{}, X{}));
        vector<X> xs;
        vector<F> t;
        vector<char> has;
        explicit LiChao(vector<X> p) : xs(std::move(p)) {
            sort(xs.begin(), xs.end());
            xs.erase(unique(xs.begin(), xs.end()), xs.end());
            t.resize(4 * xs.size() + 4); has.assign(4 * xs.size() + 4, 0);}
        void add(F f, size_t k, size_t l, size_t r) {
            if (!has[k]) { t[k] = f; has[k] = 1; return; }
            size_t md = (l + r) / 2;
            if (at(f, xs[md]) < at(t[k], xs[md])) { std::swap(f, t[k]); }
            if (l == r) { return; }
            if (at(f, xs[l]) < at(t[k], xs[l])) { add(f, 2 * k, l, md); }
            else if (at(f, xs[r]) < at(t[k], xs[r])) { add(f, 2 * k + 1, md + 1, r); }}
        void add(F f) { add(f, 1, 0, xs.size() - 1); }
        pair<bool, V> get(X x) const {
            size_t i = 0, k = 1, l = 0, r = xs.size() - 1;
            // Hand-written lower_bound: the debug-mode std::lower_bound checks partitioning in O(n) per call.
            for (size_t step = std::bit_floor(xs.size()); step; step /= 2) {
                if (i + step <= xs.size() && xs[i + step - 1] < x) { i += step; }}
            pair<bool, V> res{false, 0};
            while (has[k]) {
                V v = at(t[k], x);
                res = {true, res.first ? min(res.second, v) : v};
                if (l == r) { break; }
                size_t md = (l + r) / 2;
                if (i <= md) { k = 2 * k; r = md; }
                else { k = 2 * k + 1; l = md + 1; }}
            return res;}
    };
    vector<lng> queryXs(Rng &rng, int q, int pattern) {
        vector<lng> xs(size_t(q), 0);
        for (auto &x : xs) { x = rnd(rng, -LCM, LCM); }
        if (pattern == 0 || pattern == 1) { sort(xs.begin(), xs.end()); }
        if (pattern == 1) { reverse(xs.begin(), xs.end()); }
        if (pattern == 3) {
            for (size_t i = 0; i < xs.size(); ++i) { xs[i] = i & 1 ? -abs(xs[i]) : abs(xs[i]); }}
        return xs;}

    // n lines grown at both ends of a sorted slope list, q queries interleaved; every query against the Li Chao oracle, a sample against brute.
    template<bool MAX, bool LT = false> void monoScale(Rng &rng, int n, int q, lng M, int pattern) {
        context = string("MonotoneCHT scale ") + (MAX ? "max" : "min") + " n=" + show(n) + " q=" + show(q) + " M=" + show(M) + " pattern=" + show(pattern);
        vector<lng> slopes(size_t(n), 0), xs = queryXs(rng, q, pattern);
        for (auto &m : slopes) { m = rnd(rng, -M, M); }
        sort(slopes.begin(), slopes.end());
        LiChao<lng, L> oracle(xs);
        MCHT<MAX, LT> c;
        vector<L> ls;
        hist = &ls;
        int lft = int(rnd(rng, 0, n - 1)), rgt = lft - 1, qi = 0;
        lng moves = 0;
        while (int(ls.size()) < n || qi < q) {
            if (int(ls.size()) < n && (qi == q || rnd(rng, 0, n + q - 1) < n)) {
                bool left = lft > 0 && (rgt == n - 1 || (rng() & 1));
                lng m = left ? slopes[size_t(--lft)] : slopes[size_t(++rgt)], b = rnd(rng, -LCB, LCB);
                c.addLine(m, b); ls.push_back({m, b});
                oracle.add(MAX ? L{-m, -b} : L{m, b});
                continue;}
            lng x = xs[size_t(qi)];
            auto [any, w] = oracle.get(x);
            lll want = MAX ? -w : w;
            if (any && qi % max(q / 100, 1) == 0) { checkEqual(narrow(want), narrow(brute<MAX, LT>(ls, x)), "Li Chao oracle vs brute qi=" + show(qi) + " x=" + show(x)); }
            auto got = std::as_const(c).query(x);
            checkMono<MAX, LT>(got, ls, x, "scale", "query", any ? &want : nullptr);
            int before = c.ptr;
            checkLazy(c.queryMonotone(x), got, [&] { return "scale queryMonotone equals query qi=" + show(qi) + " x=" + show(x); });
            moves += abs(c.ptr - before);
            ++qi;}
        ++checks;
        if (pattern < 2 && moves > 3 * lng(n + q) + 3) { fail("queryMonotone pointer moved " + show(moves) + " times for monotone x"); }}
    // n lines in a slope pattern (0 random, 1 ascending, 2 descending, 3 few distinct), q random queries interleaved, Li Chao oracle.
    template<bool MAX, bool LT = false> void contScale(Rng &rng, int n, int q, int pattern) {
        context = string("LineContainer scale ") + (MAX ? "max" : "min") + " n=" + show(n) + " q=" + show(q) + " pattern=" + show(pattern);
        vector<lng> slopes(size_t(n), 0), xs = queryXs(rng, q, 2);
        for (auto &m : slopes) { m = pattern == 3 ? rnd(rng, -1000, 1000) : rnd(rng, -LCM, LCM); }
        if (pattern == 1 || pattern == 2) { sort(slopes.begin(), slopes.end()); }
        if (pattern == 2) { reverse(slopes.begin(), slopes.end()); }
        LiChao<lng, L> oracle(xs);
        LineContainer<MAX> c;
        vector<L> ls;
        hist = &ls;
        int qi = 0;
        while (int(ls.size()) < n || qi < q) {
            if (int(ls.size()) < n && (qi == q || rnd(rng, 0, n + q - 1) < n)) {
                lng m = slopes[ls.size()], b = rnd(rng, -LCB, LCB);
                c.addLine(m, b); ls.push_back({m, b});
                oracle.add(MAX ? L{-m, -b} : L{m, b});
                continue;}
            lng x = xs[size_t(qi)];
            auto [any, w] = oracle.get(x);
            lng got = std::as_const(c).query(x);
            auto where = [&] { return "query qi=" + show(qi) + " x=" + show(x); };
            if (!any) { checkLazy(got, LineContainer<MAX>::NONE, where); }
            else { checkLazy(got, narrow(MAX ? -w : w), where); }
            if (any && qi % max(q / 100, 1) == 0) { checkEqual(got, narrow(brute<MAX, LT>(ls, x)), "brute qi=" + show(qi) + " x=" + show(x)); }
            ++qi;}}

    // Floating T: slopes, intercepts and x within FM; a quarter of the random runs use integers, so evaluation is exact and only the hull tests round.
    constexpr lng FM = 1000000;
    template<typename Z> Z qabs(Z v) { return v < 0 ? -v : v; }
    template<typename T> string showF(const vector<FL<T>> &ls) {
        string s = " lines(" + show(ls.size()) + ")=[";
        for (size_t i = 0; i < ls.size() && i < 40; ++i) { s += (i ? " " : "") + show(ls[i].m) + "x+" + show(ls[i].b); }
        return s + (ls.size() > 40 ? " ...]" : "]");}
    // Brute force over every line in Q<T>: {optimum, largest |m x| + |b|}; ls is nonempty.
    template<bool MAX, typename T, bool LT = false> pair<Q<T>, Q<T>> fbrute(const vector<FL<T>> &ls, T x) {
        Q<T> res = 0, mag = 0;
        for (size_t i = 0; i < ls.size(); ++i) {
            Q<T> mx = Q<T>(ls[i].m) * Q<T>(x), v = mx + Q<T>(ls[i].b);
            if (i == 0 || (MAX ? v > res : v < res)) { res = v; }
            mag = max(mag, qabs(mx) + qabs(Q<T>(ls[i].b)));}
        return {res, mag};}
    // Tolerance 8 eps * (1 + mag): a rounded hull test drops only a line optimal on an interval of rounding width, so it and the rounded m x + b each err by about eps * mag (worst seen 0.98).
    template<typename T, typename F> void near(T got, pair<Q<T>, Q<T>> want, F where, const vector<FL<T>> &ls) {
        ++checks;
        Q<T> tol = Q<T>(8 * std::numeric_limits<T>::epsilon()) * (1 + want.second);
        if (!(qabs(Q<T>(got) - want.first) <= tol)) {
            fail("operation=" + where() + " expected~" + show((long double)want.first) + " actual=" + show(got) + " tol=" + show((long double)tol) + showF(ls));}}

    template<bool MAX, typename T, bool LT = false> struct FMono {
        MCHT<MAX, LT, T> c;
        vector<FL<T>> ls;
        T lo = 0, hi = 0;
        bool valid(T m) const { return ls.empty() || m <= lo || m >= hi; }
        void add(T m, T b) {
            lo = ls.empty() ? m : min(lo, m); hi = ls.empty() ? m : max(hi, m);
            c.addLine(m, b);
            ls.push_back({m, b});}
        // query, then queryMonotone: each value near the oracle (want, else brute) and its id's line evaluating in T to it exactly; rounding can
        // break unimodality, so the two may pick different near-optimal lines (the tie rule is exact for lng only).
        void query(T x, const char *op, const pair<Q<T>, Q<T>> *want = nullptr) {
            auto check = [&](pair<T, int> got, const char *kind) {
                auto where = [&] { return string(op) + " MonotoneCHT " + kind + " x=" + show(x); };
                if (ls.empty()) {
                    checkLazy(got, pair<T, int>(MCHT<MAX, LT, T>::NONE, -1), where);
                    return;}
                near(got.first, want ? *want : fbrute<MAX>(ls, x), where, ls);
                auto [v, id] = got;
                ++checks;
                if (id < 0 || id >= int(ls.size()) || ls[size_t(id)].m * x + ls[size_t(id)].b != v) { fail("operation=" + where() + " line id=" + show(id) + " does not evaluate to " + show(v) + showF(ls)); }};
            check(std::as_const(c).query(x), "query");
            check(c.queryMonotone(x), "queryMonotone");}
    };
    template<bool MAX, typename T, bool LT = false> struct FCont {
        LineContainer<MAX, T> c;
        vector<FL<T>> ls;
        void add(T m, T b) {
            c.addLine(m, b);
            ls.push_back({m, b});}
        void query(T x, const char *op, const pair<Q<T>, Q<T>> *want = nullptr) {
            T got = std::as_const(c).query(x);
            auto where = [&] { return string(op) + " LineContainer query x=" + show(x); };
            if (ls.empty()) { checkLazy(got, LineContainer<MAX, T>::NONE, where); }
            else { near(got, want ? *want : fbrute<MAX>(ls, x), where, ls); }}
    };

    template<bool MAX, typename T, bool LT = false> struct FRoll {
        RCHT<MAX, LT, T> c;
        vector<FL<T>> ls;
        void add(T m, T b) {
            c.addLine(m, b);
            ls.push_back({m, b});}
        void undo() {
            c.undo();
            ls.pop_back();}
        // The value near the brute force over the live lines and its id's line evaluating in T to it exactly.
        void query(T x, const char *op) {
            auto got = std::as_const(c).query(x);
            auto where = [&] { return string(op) + " RollbackCHT query x=" + show(x); };
            if (ls.empty()) {
                checkLazy(got, pair<T, int>(RCHT<MAX, LT, T>::NONE, -1), where);
                return;}
            near(got.first, fbrute<MAX>(ls, x), where, ls);
            auto [v, id] = got;
            ++checks;
            if (id < 0 || id >= int(ls.size()) || ls[size_t(id)].m * x + ls[size_t(id)].b != v) { fail("operation=" + where() + " line id=" + show(id) + " does not evaluate to " + show(v) + showF(ls)); }}
    };

    // Uniform in [-M, M], or an integer there.
    template<typename T> T freal(Rng &rng, T M, bool integral) {
        if (integral) { return T(rnd(rng, -lng(M), lng(M))); }
        return M * (T(rng()) / T(std::numeric_limits<ulng>::max()) * 2 - 1);}
    // Next to e toward dir: 1e-12 to 1e-9 relative, or a few ulps.
    template<typename T> T beside(Rng &rng, T e, int dir) {
        if (rng() % 2) { return e + T(dir) * max(qabs(e), T(1)) * T(1e-12L) * T(rnd(rng, 1, 1000)); }
        for (lng i = rnd(rng, 1, 4); i > 0; --i) { e = std::nextafter(e, T(dir) * std::numeric_limits<T>::infinity()); }
        return e;}
    // A valid slope: an end slope, beside it (non-integral runs) or up to M / 2^k beyond it, clamped to M unless an end already passed M.
    template<bool MAX, typename T, bool LT = false> T fmonoSlope(Rng &rng, const FMono<MAX, T, LT> &h, T M, bool integral) {
        if (h.ls.empty()) { return freal(rng, M, integral); }
        bool up = rng() & 1;
        if (up && h.hi >= M) { up = false; }
        if (!up && h.lo <= -M) { up = true; }
        T e = up ? h.hi : h.lo, d = qabs(freal(rng, M / T(1LL << rnd(rng, 0, 12)), integral));
        int k = int(rng() % 8);
        if (k == 0) { return e; }
        if (k == 1 && !integral) { return beside(rng, e, up ? 1 : -1); }
        return up ? max(e, min(M, e + d)) : min(e, max(-M, e - d));}
    // Query x patterns as nextX: 0 increasing, 1 decreasing, 2 constant, 3 random, 4 alternating signs, 5 zigzag.
    template<typename T> T fnextX(Rng &rng, int pattern, T &cur, int k, T X, bool integral) {
        T d = qabs(freal(rng, X / 8, integral));
        if (pattern == 0 || (pattern == 5 && k / 16 % 2 == 0)) { cur = min(X, cur + d); }
        else if (pattern == 1 || pattern == 5) { cur = max(-X, cur - d); }
        else if (pattern == 3) { cur = freal(rng, X, integral); }
        else if (pattern == 4) { cur = T(k & 1 ? -1 : 1) * qabs(freal(rng, X, integral)); }
        return cur;}
    // An earlier line (mono: one with an end slope) repeated (1/2), or its slope with an intercept beside or random.
    template<typename T> FL<T> repeat(Rng &rng, const vector<FL<T>> &ls, T lo, T hi, bool mono, bool integral) {
        vector<size_t> ids;
        for (size_t i = 0; i < ls.size(); ++i) {
            if (!mono || ls[i].m == lo || ls[i].m == hi) { ids.push_back(i); }}
        FL<T> f = ls[ids[size_t(rnd(rng, 0, lng(ids.size()) - 1))]];
        int k = int(rng() % 4);
        if (k == 2) { f.b = integral ? f.b + T(rng() & 1 ? 1 : -1) : beside(rng, f.b, rng() & 1 ? 1 : -1); }
        if (k == 3) { f.b = freal(rng, T(FM), integral); }
        return f;}

    // Where two random stored lines cross (rounded to T), half the time moved by |p| 2^-k (k in [8, 64]), if inside [-X, X], else x: hull breakpoints and their rounding windows.
    template<typename T> T crossing(Rng &rng, const vector<FL<T>> &ls, T x, T X) {
        if (ls.size() < 2) { return x; }
        const FL<T> &f = ls[size_t(rnd(rng, 0, lng(ls.size()) - 1))], &g = ls[size_t(rnd(rng, 0, lng(ls.size()) - 1))];
        if (f.m == g.m) { return x; }
        Q<T> p = (Q<T>(g.b) - Q<T>(f.b)) / (Q<T>(f.m) - Q<T>(g.m));
        if (rng() % 2) { p += (rng() & 1 ? 1 : -1) * qabs(p) / Q<T>(ulll(1) << rnd(rng, 8, 64)); }
        return qabs(p) <= Q<T>(X) ? T(p) : x;}

    // An intercept sending slope m through the crossing of two stored lines, half the time missing it by (|y| + 1) 2^-k (k in [8, 64]); b if none fits FM.
    template<typename T> T through(Rng &rng, const vector<FL<T>> &ls, T m, T b) {
        if (ls.size() < 2) { return b; }
        const FL<T> &f = ls[size_t(rnd(rng, 0, lng(ls.size()) - 1))], &g = ls[size_t(rnd(rng, 0, lng(ls.size()) - 1))];
        if (f.m == g.m) { return b; }
        Q<T> p = (Q<T>(g.b) - Q<T>(f.b)) / (Q<T>(f.m) - Q<T>(g.m)), y = Q<T>(f.m) * p + Q<T>(f.b), c = y - Q<T>(m) * p;
        if (rng() % 2) { c += (rng() & 1 ? 1 : -1) * (qabs(y) + 1) / Q<T>(ulll(1) << rnd(rng, 8, 64)); }
        return qabs(c) <= Q<T>(FM) ? T(c) : b;}

    template<bool MAX, typename T, bool LT = false> void fedges(const string &name) {
        context = "floating edges " + name;
        checkEqual(MCHT<MAX, LT, T>::NONE, MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max(), "MonotoneCHT NONE");
        checkEqual(LineContainer<MAX, T>::NONE, MAX ? std::numeric_limits<T>::lowest() : std::numeric_limits<T>::max(), "LineContainer NONE");
        FMono<MAX, T, LT> e; FCont<MAX, T, LT> f;
        for (T x : {T(0), T(-FM), T(FM), T(0.5L)}) { e.query(x, "empty"); f.query(x, "empty"); }
        // y = x and y = -x tie at 0; the front-most line is the larger slope for min, the smaller for max.
        for (int r = 0; r < 2; ++r) {
            FMono<MAX, T, LT> h; FCont<MAX, T, LT> g;
            h.add(r ? -1 : 1, 0); h.add(r ? 1 : -1, 0); g.add(1, 0); g.add(-1, 0);
            checkEqual(std::as_const(h.c).query(0), pair<T, int>(0, MAX != bool(r) ? 1 : 0), "y=x, y=-x query x=0");
            for (T x : {T(-3), T(0), T(3), T(0), T(-0.25L), T(0), T(0.25L), T(0)}) { h.query(x, "y=x, y=-x"); g.query(x, "y=x, y=-x"); }}}

    // Random histories with interleaved queries: MonotoneCHT slopes at either end, LineContainer slopes anywhere (1/7 beside an earlier one); 1/8 repeats.
    // x within X = FM, 1000 or 1 (small |m x| + |b| tightens the tolerance); 1/4 of the new lines through, and 1/4 of the queries at, a crossing of two stored lines.
    template<bool MAX, typename T, bool LT = false> void frandom(Rng &rng, int runs, int maxN, const string &name) {
        const T M = T(FM);
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            int n = int(rnd(rng, 1, maxN)), pattern = int(rnd(rng, 0, 5)), qs = 0;
            T X = r % 3 == 0 ? M : r % 3 == 1 ? T(1000) : T(1), cur = pattern == 0 ? -X : pattern == 1 ? X : freal(rng, X, integral);
            context = "floating random " + name + " run=" + show(r) + " pattern=" + show(pattern) + " integral=" + show(integral) + " X=" + show(X);
            FMono<MAX, T, LT> h; FCont<MAX, T, LT> g;
            h.query(cur, "start"); g.query(cur, "start");
            while (int(h.ls.size()) < n || qs < 2 * n) {
                if (int(h.ls.size()) < n && (qs >= 2 * n || rng() % 3 == 0)) {
                    if (!h.ls.empty() && rng() % 8 == 0) {
                        FL<T> f = repeat(rng, h.ls, h.lo, h.hi, true, integral);
                        h.add(f.m, f.b);}
                    else {
                        T m = fmonoSlope(rng, h, M, integral), b = freal(rng, M, integral);
                        h.add(m, rng() % 4 || integral ? b : through(rng, h.ls, m, b));}
                    if (!g.ls.empty() && rng() % 8 == 0) {
                        FL<T> f = repeat(rng, g.ls, T(0), T(0), false, integral);
                        g.add(f.m, f.b);}
                    else if (!g.ls.empty() && !integral && rng() % 7 == 0) { g.add(beside(rng, g.ls[size_t(rnd(rng, 0, lng(g.ls.size()) - 1))].m, rng() & 1 ? 1 : -1), freal(rng, M, integral)); }
                    else {
                        T m = freal(rng, M, integral), b = freal(rng, M, integral);
                        g.add(m, rng() % 4 || integral ? b : through(rng, g.ls, m, b));}}
                else {
                    T x = fnextX(rng, pattern, cur, qs++, X, integral);
                    if (rng() % 4 == 0) { x = crossing(rng, rng() & 1 ? h.ls : g.ls, x, X); }
                    h.query(x, "random"); g.query(x, "random");}}}}

    // RollbackCHT walks: addLine (3/8; slopes stepping from the last by 0 (1/8), a few ulps (1/8, non-integral runs) or up to
    // M / 2^k; 1/4 of the lines through a crossing), undo (2/8) and queries (1/4 at a crossing), x within X as frandom.
    template<bool MAX, typename T, bool LT = false> void frollRandom(Rng &rng, int runs, int maxN, const string &name) {
        const T M = T(FM);
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            int steps = int(rnd(rng, 1, 6 * maxN)), pattern = int(rnd(rng, 0, 5)), qs = 0;
            T X = r % 3 == 0 ? M : r % 3 == 1 ? T(1000) : T(1), cur = freal(rng, X, integral);
            context = "floating RollbackCHT random " + name + " run=" + show(r) + " pattern=" + show(pattern) + " integral=" + show(integral) + " X=" + show(X);
            FRoll<MAX, T, LT> h;
            h.query(cur, "start");
            for (int st = 0; st < steps; ++st) {
                int k = int(rng() % 8);
                if (k < 3 && int(h.ls.size()) < maxN) {
                    T m = freal(rng, M, integral), b = freal(rng, M, integral);
                    if (!h.ls.empty()) {
                        T last = h.ls.back().m, d = qabs(freal(rng, M / T(lng(1) << rnd(rng, 0, 20)), integral));
                        int c = int(rng() % 8);
                        m = c == 0 ? last : c == 1 && !integral ? beside(rng, last, MAX ? 1 : -1) : MAX ? min(M, last + d) : max(-M, last - d);
                        if (MAX ? m < last : m > last) { m = last; }}
                    h.add(m, rng() % 4 || integral ? b : through(rng, h.ls, m, b));}
                else if (k < 5 && !h.ls.empty()) { h.undo(); }
                else {
                    T x = fnextX(rng, pattern, cur, qs++, X, integral);
                    if (rng() % 4 == 0) { x = crossing(rng, h.ls, x, X); }
                    h.query(x, "random");}}}}

    // PerMonotoneCHT over floating lines: versions branching from the latest (1/2) or a random one, slopes stepping from the base's
    // last as in frollRandom; each query near the brute force over its version's chain, the id a version there evaluating to it.
    template<bool MAX, typename T, bool LT = false> void fpersRandom(Rng &rng, int runs, int maxN, const string &name) {
        const T M = T(FM);
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            T X = r % 3 == 0 ? M : r % 3 == 1 ? T(1000) : T(1);
            context = "floating PerMonotoneCHT random " + name + " run=" + show(r) + " integral=" + show(integral) + " X=" + show(X);
            PCHT<MAX, LT, T> c;
            vector<int> par{-1};
            vector<FL<T>> line{{0, 0}};
            int n = int(rnd(rng, 1, maxN));
            for (int i = 0; i < n; ++i) {
                int v = rng() % 2 ? int(par.size()) - 1 : int(rnd(rng, 0, lng(par.size()) - 1));
                T m = freal(rng, M, integral), b = freal(rng, M, integral);
                vector<FL<T>> ls;
                vector<int> vs;
                for (int u = v; u > 0; u = par[size_t(u)]) { ls.push_back(line[size_t(u)]); vs.push_back(u); }
                if (v > 0) {
                    T last = line[size_t(v)].m, d = qabs(freal(rng, M / T(lng(1) << rnd(rng, 0, 20)), integral));
                    int k = int(rng() % 8);
                    m = k == 0 ? last : k == 1 && !integral ? beside(rng, last, MAX ? 1 : -1) : MAX ? min(M, last + d) : max(-M, last - d);
                    if (MAX ? m < last : m > last) { m = last; }}
                b = rng() % 4 || integral ? b : through(rng, ls, m, b);
                int w = c.addLine(v, m, b);
                checkEqual(w, int(par.size()), "PerMonotoneCHT returned version");
                par.push_back(v); line.push_back({m, b});
                ls.insert(ls.begin(), FL<T>{m, b}); vs.insert(vs.begin(), w);
                for (int k = 0; k < 3; ++k) {
                    T x = freal(rng, X, integral);
                    if (rng() % 4 == 0) { x = crossing(rng, ls, x, X); }
                    auto [val, id] = std::as_const(c).query(w, x);
                    auto where = [&] { return "PerMonotoneCHT query version " + show(w) + " x=" + show(x); };
                    near(val, fbrute<MAX>(ls, x), where, ls);
                    size_t pos = size_t(std::find(vs.begin(), vs.end(), id) - vs.begin());
                    ++checks;
                    if (pos == vs.size() || ls[pos].m * x + ls[pos].b != val) { fail("operation=" + where() + " line id=" + show(id) + " is no version of the chain evaluating to " + show(val) + showF(ls)); }}}}}

    // n lines and q queries interleaved (x: 0 increasing, 1 decreasing, 2 random); _Float128 Li Chao oracle on every query, brute on a sample.
    // MonotoneCHT grows a sorted slope list (1/8 equal or beside the previous) at both ends; LineContainer takes random slopes.
    template<bool MAX, typename T, bool LT = false> void fscale(Rng &rng, bool mono, int n, int q, int pattern, const string &name) {
        context = string("floating scale ") + (mono ? "MonotoneCHT " : "LineContainer ") + name + " n=" + show(n) + " q=" + show(q) + " pattern=" + show(pattern);
        const T M = T(FM);
        vector<T> slopes(size_t(n), T(0)), xs(size_t(q), T(0));
        for (auto &m : slopes) { m = freal(rng, M, false); }
        if (mono) {
            sort(slopes.begin(), slopes.end());
            for (size_t i = 1; i < slopes.size(); ++i) {
                if (rng() % 8 == 0) { slopes[i] = rng() & 1 ? slopes[i - 1] : beside(rng, slopes[i - 1], 1); }}
            sort(slopes.begin(), slopes.end());}
        for (auto &x : xs) { x = freal(rng, M, false); }
        if (pattern < 2) { sort(xs.begin(), xs.end()); }
        if (pattern == 1) { reverse(xs.begin(), xs.end()); }
        LiChao<T, FL<T>> oracle(xs);
        FMono<MAX, T, LT> h; FCont<MAX, T, LT> g;
        vector<FL<T>> &ls = mono ? h.ls : g.ls;
        int lft = int(rnd(rng, 0, n - 1)), rgt = lft - 1, qi = 0;
        while (int(ls.size()) < n || qi < q) {
            if (int(ls.size()) < n && (qi == q || rnd(rng, 0, n + q - 1) < n)) {
                bool left = lft > 0 && (rgt == n - 1 || (rng() & 1));
                T m = !mono ? slopes[ls.size()] : left ? slopes[size_t(--lft)] : slopes[size_t(++rgt)], b = freal(rng, M, false);
                if (mono) { h.add(m, b); }
                else { g.add(m, b); }
                oracle.add(MAX ? FL<T>{-m, -b} : FL<T>{m, b});
                continue;}
            T x = xs[size_t(qi)];
            auto [any, w] = oracle.get(x);
            // mag bounds |m x| + |b| over every line in the box.
            pair<Q<T>, Q<T>> want{Q<T>(MAX ? -w : w), Q<T>(M) * qabs(Q<T>(x)) + Q<T>(M)};
            if (any && qi % max(q / 100, 1) == 0) {
                auto bf = fbrute<MAX>(ls, x);
                ++checks;
                if (qabs(want.first - bf.first) > Q<T>(1e-15L) * (1 + bf.second)) { fail("Li Chao oracle vs brute qi=" + show(qi) + " x=" + show(x) + " oracle=" + show((long double)want.first) + " brute=" + show((long double)bf.first)); }}
            if (mono) { h.query(x, "scale", any ? &want : nullptr); }
            else { g.query(x, "scale", any ? &want : nullptr); }
            ++qi;}}

    // Floating StaticSegmentCHT: as segRandom with slopes and intercepts within FM (a quarter of the runs integral) and integer x
    // within X = 1, 1000 or FM; each answer within near's tolerance of the brute force over the covering lines.
    template<bool MAX, typename T, bool LT = false> void fsegRandom(Rng &rng, int runs, int maxN, const string &name) {
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            lng X = r % 3 == 0 ? FM : r % 3 == 1 ? 1000 : 1;
            int n = int(rnd(rng, 0, maxN));
            context = "floating StaticSegmentCHT " + name + " run=" + show(r) + " integral=" + show(integral) + " X=" + show(X);
            SCHT<MAX, LT, T> h;
            vector<tuple<lng, lng, FL<T>>> all;
            for (int i = 0; i < n; ++i) {
                FL<T> f{freal(rng, T(FM), integral), freal(rng, T(FM), integral)};
                if (!all.empty() && rng() % 8 == 0) { f.m = std::get<2>(all[size_t(rnd(rng, 0, lng(all.size()) - 1))]).m; }
                int k = int(rng() % 8);
                lng l = k < 2 ? LLONG_MIN : rnd(rng, -X - 2, X + 2), e = k < 2 ? LLONG_MAX : rnd(rng, -X - 2, X + 2);
                if (k < 2) { h.addLine(f.m, f.b); }
                else { h.addSegment(l, e--, f.m, f.b); }
                all.emplace_back(l, e, f);}
            vector<lng> xs;
            int q = rng() % 10 == 0 ? 0 : int(rnd(rng, 1, 3 * max(maxN, 1)));
            for (int i = 0; i < q; ++i) { xs.push_back(i > 0 && rng() % 5 == 0 ? xs[size_t(rnd(rng, 0, i - 1))] : rnd(rng, -X, X)); }
            vector<T> got = h.query(xs);
            checkEqual(got.size(), xs.size(), "floating StaticSegmentCHT query size");
            for (size_t i = 0; i < xs.size(); ++i) {
                vector<FL<T>> cov;
                for (auto &[l, e, f] : all) {
                    if (l <= xs[i] && xs[i] <= e) { cov.push_back(f); }}
                if (cov.empty()) { checkEqual(got[i], SCHT<MAX, LT, T>::NONE, "floating StaticSegmentCHT uncovered x=" + show(xs[i])); }
                else { near(got[i], fbrute<MAX>(cov, T(xs[i])), [&] { return "floating StaticSegmentCHT x=" + show(xs[i]); }, cov); }}}}

    // Regression (2026-12-21, full seed 20261221): three long double lines through nearly one point, the last two nearly parallel.
    // The hull test once compared the crossings of the first line with the other two and kept the middle line, whose crossing with
    // the last lies 0.01 earlier, so the binary searches answered up to 2272 too low on x in [4.667, 4.676). Every structure is
    // queried across that range for both orientations (MIN on the negated lines).
    template<bool MAX, bool LT = false> void inverted() {
        using T = long double;
        vector<FL<T>> ls = {{252682.711194414632672L, 956673.468931504652005L}, {498287.56103018231434L, -191836.843346043047902L},
                            {498287.561030182314425L, -191836.8433460430483L}};
        if (!MAX) { for (auto &f : ls) { f = {-f.m, -f.b}; } }
        context = string("inverted crossings ") + (MAX ? "max" : "min");
        MCHT<MAX, LT, T> h, a, b;
        RCHT<MAX, LT, T> r;
        PCHT<MAX, LT, T> p;
        LineContainer<MAX, T> c;
        SCHT<MAX, LT, T> g;
        int ver = 0;
        for (size_t i = 0; i < ls.size(); ++i) {
            T m = ls[i].m, bb = ls[i].b;
            h.addLine(m, bb); r.addLine(m, bb); c.addLine(m, bb); g.addLine(m, bb);
            ver = p.addLine(ver, m, bb);
            (i < 2 ? a : b).addLine(m, bb);}
        a.merge(b);
        vector<lng> none;
        checkEqual(g.query(none).size(), size_t(0), "inverted static empty query");
        for (int k = 0; k <= 40; ++k) {
            T x = 4.6L + T(k) * 0.0025L;
            auto want = fbrute<MAX>(ls, x);
            auto where = [&](const char *op) { return [=] { return string(op) + " x=" + show(x); }; };
            near(h.query(x).first, want, where("MonotoneCHT query"), ls);
            near(h.queryMonotone(x).first, want, where("MonotoneCHT queryMonotone"), ls);
            near(a.query(x).first, want, where("MonotoneCHT merge query"), ls);
            near(r.query(x).first, want, where("RollbackCHT query"), ls);
            near(p.query(ver, x).first, want, where("PerMonotoneCHT query"), ls);
            near(c.query(x), want, where("LineContainer query"), ls);}
        for (lng x : {4, 5}) {
            near(g.query({x})[0], fbrute<MAX>(ls, T(x)), [=] { return "StaticSegmentCHT x=" + show(x); }, ls);}}

    // Floating parabolas a * (x - p)^2 + c with one a (a quarter of the runs integral), p sorted as in parabolas: each
    // queryParabola near the brute force over the lines {-2 * (a * p), c + a * p * p} the wrappers store, plus a x^2 (mag
    // counting |a x^2|); each id's line plus a * x * x evaluating in T to the value exactly; empty structures give NONE.
    template<bool MAX, typename T, bool LT = false> void fparabolas(Rng &rng, int runs, const string &name) {
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            T a = freal(rng, T(3), integral);
            int n = int(rnd(rng, 1, 30));
            context = "floating parabolas " + name + " a=" + show(a) + " run=" + show(r);
            vector<pair<T, T>> ps(static_cast<size_t>(n));
            for (auto &[p, c] : ps) { p = freal(rng, T(1000), integral); c = freal(rng, T(FM), integral); }
            sort(ps.begin(), ps.end());
            if ((a > 0) == MAX) { reverse(ps.begin(), ps.end()); }
            MCHT<MAX, LT, T> mono; LineContainer<MAX, T> cont; RCHT<MAX, LT, T> roll; PCHT<MAX, LT, T> pers;
            vector<FL<T>> ls;
            int ver = 0;
            for (auto [p, c] : ps) {
                mono.addParabola(a, p, c); cont.addParabola(a, p, c); roll.addParabola(a, p, c);
                ver = pers.addParabola(ver, a, p, c);
                ls.push_back({-2 * (a * p), c + a * p * p});
                for (int k = 0; k < 4; ++k) {
                    T x = freal(rng, T(1200), integral);
                    auto want = fbrute<MAX>(ls, x);
                    Q<T> sq = Q<T>(a) * Q<T>(x) * Q<T>(x);
                    want = {want.first + sq, want.second + qabs(sq)};
                    auto where = [&](const char *op) { return [=] { return string(op) + " queryParabola x=" + show(x); }; };
                    auto attains = [&](pair<T, int> got, int id, const char *op) {
                        near(got.first, want, where(op), ls);
                        ++checks;
                        if (id < 0 || id >= int(ls.size()) || ls[size_t(id)].m * x + ls[size_t(id)].b + a * x * x != got.first) {
                            fail("operation=" + where(op)() + " line id=" + show(id) + " does not evaluate to " + show(got.first) + showF(ls));}};
                    auto gm = mono.queryParabola(a, x), gr = roll.queryParabola(a, x), gp = pers.queryParabola(ver, a, x);
                    attains(gm, gm.second, "MonotoneCHT"); attains(gr, gr.second, "RollbackCHT"); attains(gp, gp.second - 1, "PerMonotoneCHT");
                    near(cont.queryParabola(a, x), want, where("LineContainer"), ls);}}
            checkEqual(MCHT<MAX, LT, T>().queryParabola(a, 5), pair<T, int>{MCHT<MAX, LT, T>::NONE, -1}, "empty MonotoneCHT queryParabola");
            checkEqual(LineContainer<MAX, T>().queryParabola(a, 5), LineContainer<MAX, T>::NONE, "empty LineContainer queryParabola");
            checkEqual(pers.queryParabola(0, a, 5), pair<T, int>{PCHT<MAX, LT, T>::NONE, -1}, "empty PerMonotoneCHT version queryParabola");}}

    // merge of two random floating hulls (slopes as frandom; a third of the runs merge a subsequence of a's own lines): queries
    // near the brute force over the union, ids of the second offset by the first's count, then further lines at either end.
    template<bool MAX, typename T, bool LT = false> void fmergeRandom(Rng &rng, int runs, int maxN, const string &name) {
        const T M = T(FM);
        for (int r = 0; r < runs; ++r) {
            bool integral = r % 4 == 0;
            T X = r % 3 == 0 ? M : r % 3 == 1 ? T(1000) : T(1);
            context = "floating MonotoneCHT merge " + name + " run=" + show(r) + " integral=" + show(integral) + " X=" + show(X);
            FMono<MAX, T, LT> a, b;
            for (FMono<MAX, T, LT> *h : {&a, &b}) {
                int n = rng() % 8 == 0 ? 0 : int(rnd(rng, 1, maxN));
                for (int i = 0; i < n; ++i) { h->add(fmonoSlope(rng, *h, M, integral), freal(rng, M, integral)); }}
            if (rng() % 3 == 0) {
                b = FMono<MAX, T, LT>{};
                for (const FL<T> &f : a.ls) { if (rng() % 2) { b.add(f.m, f.b); } }}
            a.c.merge(b.c);
            checkEqual(a.c.cnt, int(a.ls.size() + b.ls.size()), "merge counts the lines of both");
            for (const FL<T> &f : b.ls) {
                a.lo = a.ls.empty() ? f.m : min(a.lo, f.m); a.hi = a.ls.empty() ? f.m : max(a.hi, f.m);
                a.ls.push_back(f);}
            T cur = freal(rng, X, integral);
            for (int k = 0; k < 8; ++k) { a.query(fnextX(rng, 3, cur, k, X, integral), "merged"); }
            for (int i = 0; i < 4; ++i) {
                a.add(fmonoSlope(rng, a, M, integral), freal(rng, M, integral));
                a.query(freal(rng, X, integral), "after merge");}}}

    template<typename F> void timed(const string &name, F body) {
        lng before = checks;
        auto start = std::chrono::steady_clock::now();
        body();
        hist = nullptr;
        lng ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count();
        std::cout << "PASS " << name << " checks=" << checks - before << " ms=" << ms << '\n' << std::flush;}
    template<bool MAX, typename T, bool LT = false> void fsuite(Rng &rng, const string &type, int runs, int maxN, int scale) {
        string name = string(LT ? "Lite " : "") + (MAX ? "max " : "min ") + type;
        timed(name + " floating edges", [&] { fedges<MAX, T, LT>(name); });
        timed(name + " floating random", [&] { frandom<MAX, T, LT>(rng, runs, maxN, name); });
        timed(name + " floating RollbackCHT random", [&] { frollRandom<MAX, T, LT>(rng, runs, maxN, name); });
        timed(name + " floating PerMonotoneCHT random", [&] { fpersRandom<MAX, T, LT>(rng, runs, maxN, name); });
        timed(name + " floating StaticSegmentCHT random", [&] { fsegRandom<MAX, T, LT>(rng, runs, maxN, name); });
        timed(name + " floating parabolas", [&] { fparabolas<MAX, T, LT>(rng, max(runs / 4, 1), name); });
        timed(name + " floating MonotoneCHT merge", [&] { fmergeRandom<MAX, T, LT>(rng, runs, maxN, name); });
        timed(name + " floating scale", [&] {
            for (int pattern = 0; pattern < 3; ++pattern) { fscale<MAX, T, LT>(rng, true, scale, scale, pattern, name); }
            fscale<MAX, T, LT>(rng, false, scale, scale, 2, name);});}

    template<bool MAX, bool LT = false> void suite(Rng &rng, int scale, lng box, int monoDepth, int contDepth, int runs, int bigN) {
        auto step = [&](const string &name, auto body) { timed(string(LT ? "Lite " : "") + (MAX ? "max " : "min ") + name, body); };
        step("edges", [&] { edges<MAX, LT>(); });
        step("ties", [&] { ties<MAX, LT>(); });
        step("crossings", [&] { crossings<MAX, LT>(rng, runs); });
        step("concurrent", [&] { concurrent<MAX, LT>(); });
        step("extremes", [&] { extremes<MAX, LT>(rng, runs); });
        step("boundary", [&] { boundary<MAX, LT>(); });
        step("exhaustive", [&] { exhaustive<MAX, LT>(box, monoDepth, contDepth); });
        step("MonotoneCHT random", [&] {
            monoRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            monoRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");
            monoRandom<MAX, LT>(rng, runs / 4, bigN, LIM, LIM, 1, "extreme");});
        step("LineContainer random", [&] {
            contRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            contRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");
            contRandom<MAX, LT>(rng, runs / 4, bigN, LIM, LIM, 1, "extreme");});
        step("MonotoneCHT scale", [&] {
            for (int pattern = 0; pattern < 4; ++pattern) { monoScale<MAX, LT>(rng, scale, scale, pattern % 2 ? 1000 : LCM, pattern); }});
        step("LineContainer scale", [&] {
            for (int pattern = 0; pattern < 4; ++pattern) { contScale<MAX, LT>(rng, scale, scale, pattern); }});
        step("RollbackCHT edges", [&] { rollEdges<MAX, LT>(); });
        step("RollbackCHT exhaustive", [&] {
            lng nodes = 0;
            Roll<MAX, LT> h;
            rollDfs(h, monoDepth, box, 3 * box + 2, nodes);
            checkEqual(nodes > 0 && h.ls.empty(), true, "RollbackCHT exhaustive ends empty");});
        step("RollbackCHT random", [&] {
            rollRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            rollRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");
            rollRandom<MAX, LT>(rng, runs / 4, bigN, LIM, LIM, 1, "extreme");});
        step("RollbackCHT scale", [&] { rollScale<MAX, LT>(rng, scale, max(scale / 100, 50)); });
        step("PerMonotoneCHT exhaustive", [&] {
            lng nodes = 0;
            Pers<MAX, LT> h;
            persDfs(h, 0, monoDepth, box, 3 * box + 2, nodes);
            checkEqual(nodes + 1, lng(h.par.size()), "PerMonotoneCHT exhaustive versions");});
        step("PerMonotoneCHT random", [&] {
            persRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            persRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");
            persRandom<MAX, LT>(rng, runs / 4, bigN, LIM, LIM, 1, "extreme");});
        step("PerMonotoneCHT scale", [&] {
            Pers<MAX, LT> h;
            context = string("PerMonotoneCHT scale ") + (MAX ? "max" : "min");
            lng span = max(6 * LCM / scale, lng(1));
            for (int i = 0; i < scale; ++i) {
                int v = rng() % 3 ? int(h.par.size()) - 1 : int(rnd(rng, 0, lng(h.par.size()) - 1));
                h.add(v, h.slope(rng, v, LCM, span), rnd(rng, -LCB, LCB));
                if (i % max(scale / 200, 1) == 0) { h.query(int(rnd(rng, 0, lng(h.par.size()) - 1)), rnd(rng, -LCM, LCM), "scale"); }}});
        step("MonotoneCHT merge", [&] {
            mergeRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            mergeRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");});
        step("StaticSegmentCHT random", [&] {
            segRandom<MAX, LT>(rng, runs, 12, 6, 20, 20, "small");
            segRandom<MAX, LT>(rng, runs / 4, bigN, LCM, LCB, LCM, "library-checker");
            segRandom<MAX, LT>(rng, runs / 4, bigN, LIM, LIM, 1, "extreme");
            segEnds<MAX, LT>();});
#ifdef _GLIBCXX_DEBUG
        // Debug lower_bound checks partitioning in O(n) per call, so query's point lookups are quadratic in the checked build.
        int segN = min(scale, 3000);
#else
        int segN = scale;
#endif
        step("StaticSegmentCHT scale", [&] { segScale<MAX, LT>(rng, segN, max(segN / 1000, 50)); });
        step("parabolas", [&] {
            parabolas<MAX, LT>(rng, runs / 4);
            parabolaWide<MAX, LT>(rng, max(runs / 8, 2));});}

    void invalid(const string &name) {
        MonotoneCHT<false> c; MonotoneCHT<true> cm; LineContainer<false> l; LineContainer<true> lm;
        if (name == "monotone-slope-high") { c.addLine(1LL << 62, 0); }
        else if (name == "monotone-slope-low") { c.addLine(-(1LL << 62), 0); }
        else if (name == "monotone-intercept-high") { c.addLine(0, 1LL << 62); }
        else if (name == "monotone-intercept-low") { c.addLine(0, -(1LL << 62)); }
        else if (name == "monotone-inner-slope") { c.addLine(0, 0); c.addLine(2, 0); c.addLine(1, 0); }
        else if (name == "monotone-max-slope-high") { cm.addLine(1LL << 62, 0); }
        else if (name == "monotone-max-inner-slope") { cm.addLine(0, 0); cm.addLine(-2, 5); cm.addLine(-1, -100); }
        else if (name == "container-slope-high") { l.addLine(1LL << 62, 0); }
        else if (name == "container-slope-low") { l.addLine(-(1LL << 62), 0); }
        else if (name == "container-intercept-high") { l.addLine(0, 1LL << 62); }
        else if (name == "container-intercept-low") { l.addLine(0, -(1LL << 62)); }
        else if (name == "container-max-slope-low") { lm.addLine(-(1LL << 62), 0); }
        else if (name == "monotone-float-slope-huge") { MonotoneCHT<false, double> f; f.addLine(1e200, 0); }
        else if (name == "monotone-float-intercept-tiny") { MonotoneCHT<true, double> f; f.addLine(0, 1e-200); }
        else if (name == "container-float-slope-huge") { LineContainer<false, long double> f; f.addLine(1e1300L, 0); }
        else if (name == "rollback-slope-high") { RollbackCHT<> r; r.addLine(1LL << 62, 0); }
        else if (name == "rollback-intercept-low") { RollbackCHT<true> r; r.addLine(0, -(1LL << 62)); }
        else if (name == "rollback-inner-slope") { RollbackCHT<> r; r.addLine(0, 0); r.addLine(-2, 0); r.addLine(-1, 5); }
        else if (name == "rollback-max-inner-slope") { RollbackCHT<true> r; r.addLine(0, 0); r.addLine(-1, 5); }
        else if (name == "rollback-float-slope-huge") { RollbackCHT<false, double> r; r.addLine(1e200, 0); }
        else if (name == "rollback-undo-empty") { RollbackCHT<> r; r.undo(); }
        else if (name == "monotone-merge-self") { c.addLine(1, 2); c.merge(c); }
        else if (name == "per-version-high") { PerMonotoneCHT<> pc; (void)pc.addLine(1, 0, 0); }
        else if (name == "per-version-negative") { PerMonotoneCHT<> pc; (void)pc.addLine(-1, 0, 0); }
        else if (name == "per-query-version") { PerMonotoneCHT<> pc; (void)pc.addLine(0, 1, 2); (void)pc.query(2, 0); }
        else if (name == "per-query-version-negative") { PerMonotoneCHT<> pc; (void)pc.query(-1, 0); }
        else if (name == "per-inner-slope") { PerMonotoneCHT<> pc; int v = pc.addLine(0, 0, 0); (void)pc.addLine(v, 1, 0); }
        else if (name == "per-max-inner-slope") { PerMonotoneCHT<true> pc; int v = pc.addLine(0, 0, 0); (void)pc.addLine(v, -1, 0); }
        else if (name == "per-slope-high") { PerMonotoneCHT<> pc; (void)pc.addLine(0, 1LL << 62, 0); }
        else if (name == "static-slope-high") { StaticSegmentCHT<> g; g.addSegment(0, 1, 1LL << 62, 0); }
        else if (name == "static-intercept-low") { StaticSegmentCHT<true> g; g.addLine(0, -(1LL << 62)); }
        else if (name == "rollback-undo-exhausted") { RollbackCHT<true> r; r.addLine(1, 2); r.undo(); r.undo(); }
        else if (name == "lite-monotone-merge-self") { MonotoneCHTLite<lng> g; g.addLine(1, 2); g.merge(g); }
        else if (name == "lite-rollback-undo-empty") { RollbackCHTLite<lng> g; g.undo(); }
        else if (name == "lite-rollback-undo-exhausted") { RollbackCHTLite<lng, true> g; g.addLine(1, 2); g.undo(); g.undo(); }
        else if (name == "lite-per-version-high") { PerMonotoneCHTLite<lng> g; (void)g.addLine(1, 0, 0); }
        else if (name == "lite-per-version-negative") { PerMonotoneCHTLite<lng> g; (void)g.addLine(-1, 0, 0); }
        else if (name == "lite-per-query-version") { PerMonotoneCHTLite<lng> g; (void)g.addLine(0, 1, 2); (void)g.query(2, 0); }
        else if (name == "lite-per-query-version-negative") { PerMonotoneCHTLite<lng> g; (void)g.query(-1, 0); }
        else { throw std::runtime_error("unknown invalid probe " + name); }
        throw std::runtime_error("invalid precondition survived " + name);}

    // << writes the envelope's lines as given (m b each); the hooks record them with the line id and pointer, or the breakpoint p.
    void printing() {
        context = "printing";
        MonotoneCHT<> a;
        checkEqual(printOf(a), string(""), "monotone << empty"); checkEqual(viewOf(a), string("lines: {}\nptr: 0\n"), "monotone debugView empty");
        a.addLine(2, 0); a.addLine(0, 1); a.addLine(-2, 10);
        checkEqual(a.queryMonotone(5), pair<lng, int>{0, 2}, "monotone pointer");
        checkEqual(printOf(a), string("2 0 0 1 -2 10"), "monotone <<");
        MonotoneCHT<> f; f.addLine(0, 0); f.addLine(5, -100);
        checkEqual(printOf(f), string("0 0 5 -100"), "monotone << in id order after a front insertion");
        checkEqual(viewOf(f), string("lines: {(5, -100, 1), (0, 0, 0)}\nptr: 1\n"), "monotone debugView in hull order");
        checkEqual(viewOf(a), string("lines: {(2, 0, 0), (0, 1, 1), (-2, 10, 2)}\nptr: 2\n"), "monotone debugView");
        MonotoneCHT<true> b;
        b.addLine(1, 2);
        checkEqual(printOf(b), string("1 2"), "monotone max <<"); checkEqual(viewOf(b), string("lines: {(1, 2, 0)}\nptr: 0\n"), "monotone max debugView");
        LineContainer<> c;
        checkEqual(printOf(c), string(""), "container << empty"); checkEqual(viewOf(c), string("lines: {}\n"), "container debugView empty");
        c.addLine(1, 0); c.addLine(-1, 4);
        checkEqual(printOf(c), string("1 0 -1 4"), "container <<");
        checkEqual(viewOf(c), string("lines: {(1, 0, 2), (-1, 4, 9223372036854775807)}\n"), "container debugView INF");
        LineContainer<> g;
        g.addLine(1, 0); g.addLine(-1, -4);
        checkEqual(viewOf(g), string("lines: {(1, 0, -2), (-1, -4, 9223372036854775807)}\n"), "container debugView exact negative breakpoint");
        LineContainer<true, double> e;
        e.addLine(1, 0);
        checkEqual(printOf(e), string("1 0"), "container max double <<"); checkEqual(viewOf(e), string("lines: {(1, 0, inf)}\n"), "container debugView inf");
        RollbackCHT<> r;
        checkEqual(printOf(r), string(""), "rollback << empty"); checkEqual(viewOf(r), string("lines: {}\ncalls: 0\n"), "rollback debugView empty");
        r.addLine(2, 0); r.addLine(0, 1); r.addLine(-2, 10); r.addLine(-2, 20);
        checkEqual(printOf(r), string("2 0 0 1 -2 10"), "rollback <<");
        checkEqual(viewOf(r), string("lines: {(2, 0, 0), (0, 1, 1), (-2, 10, 2)}\ncalls: 4\n"), "rollback debugView");
        r.undo(); r.undo();
        checkEqual(printOf(r), string("2 0 0 1"), "rollback << after undo");
        RollbackCHT<true> rm;
        rm.addLine(1, 2);
        checkEqual(printOf(rm), string("1 2"), "rollback max <<"); checkEqual(viewOf(rm), string("lines: {(1, 2, 0)}\ncalls: 1\n"), "rollback max debugView");
        PerMonotoneCHT<> pc;
        checkEqual(printOf(pc), string(""), "persistent << empty"); checkEqual(viewOf(pc), string("nodes: {}\nroots: {-1}\n"), "persistent debugView empty");
        int v1 = pc.addLine(0, 2, 0);
        (void)pc.addLine(v1, 0, 1); (void)pc.addLine(v1, -2, 10);
        checkEqual(printOf(pc), string("2 0 -2 10"), "persistent << newest version");
        checkEqual(viewOf(pc), string("nodes: {(2, 0, 1, -1), (0, 1, 2, 0), (-2, 10, 3, 0)}\nroots: {-1, 0, 1, 2}\n"), "persistent debugView");
        PerMonotoneCHT<true> pm;
        (void)pm.addLine(0, 1, 2); (void)pm.addLine(1, 1, 1);
        checkEqual(printOf(pm), string("1 2"), "persistent max << dominated line"); checkEqual(viewOf(pm), string("nodes: {(1, 2, 1, -1)}\nroots: {-1, 0, 0}\n"), "persistent max debugView");
        StaticSegmentCHT<> sg;
        checkEqual(printOf(sg), string(""), "static << empty"); checkEqual(viewOf(sg), string("segments: {}\n"), "static debugView empty");
        checkEqual(sg.query({3, -1, 3}), vector<lng>(3, StaticSegmentCHT<>::NONE), "static query empty");
        sg.addLine(1, 2); sg.addSegment(0, 5, -1, 3); sg.addSegment(4, 4, 7, 7);
        checkEqual(printOf(sg), string("1 2 -1 3"), "static << skips an empty segment");
        checkEqual(viewOf(sg), string("segments: {(-9223372036854775808, 9223372036854775807, 1, 2), (0, 4, -1, 3)}\n"), "static debugView");
        checkEqual(sg.query({5, 0, 4, -3}), vector<lng>{7, 2, -1, -1}, "static query unsorted");
        std::cout << "ok printing checks=" << checks << '\n';}
    // The Lite forms' debugView hooks against the literals of the full types' (they keep no <<).
    void liteViews() {
        context = "Lite printing";
        MonotoneCHTLite<lng> a;
        checkEqual(viewOf(a), string("lines: {}\nptr: 0\n"), "Lite monotone debugView empty");
        a.addLine(2, 0); a.addLine(0, 1); a.addLine(-2, 10);
        checkEqual(a.queryMonotone(5), pair<lng, int>{0, 2}, "Lite monotone pointer");
        checkEqual(viewOf(a), string("lines: {(2, 0, 0), (0, 1, 1), (-2, 10, 2)}\nptr: 2\n"), "Lite monotone debugView");
        MonotoneCHTLite<lng, true> b;
        b.addLine(1, 2);
        checkEqual(viewOf(b), string("lines: {(1, 2, 0)}\nptr: 0\n"), "Lite monotone max debugView");
        RollbackCHTLite<lng> r;
        checkEqual(viewOf(r), string("lines: {}\ncalls: 0\n"), "Lite rollback debugView empty");
        r.addLine(2, 0); r.addLine(0, 1); r.addLine(-2, 10); r.addLine(-2, 20);
        checkEqual(viewOf(r), string("lines: {(2, 0, 0), (0, 1, 1), (-2, 10, 2)}\ncalls: 4\n"), "Lite rollback debugView");
        RollbackCHTLite<lng, true> rm;
        rm.addLine(1, 2);
        checkEqual(viewOf(rm), string("lines: {(1, 2, 0)}\ncalls: 1\n"), "Lite rollback max debugView");
        PerMonotoneCHTLite<lng> pc;
        checkEqual(viewOf(pc), string("nodes: {}\nroots: {-1}\n"), "Lite persistent debugView empty");
        int v1 = pc.addLine(0, 2, 0);
        (void)pc.addLine(v1, 0, 1); (void)pc.addLine(v1, -2, 10);
        checkEqual(viewOf(pc), string("nodes: {(2, 0, 1, -1), (0, 1, 2, 0), (-2, 10, 3, 0)}\nroots: {-1, 0, 1, 2}\n"), "Lite persistent debugView");
        PerMonotoneCHTLite<lng, true> pm;
        (void)pm.addLine(0, 1, 2); (void)pm.addLine(1, 1, 1);
        checkEqual(viewOf(pm), string("nodes: {(1, 2, 1, -1)}\nroots: {-1, 0, 0}\n"), "Lite persistent max debugView");
        StaticSegmentCHTLite<lng> sg;
        checkEqual(viewOf(sg), string("segments: {}\n"), "Lite static debugView empty");
        sg.addLine(1, 2); sg.addSegment(0, 5, -1, 3); sg.addSegment(4, 4, 7, 7);
        checkEqual(viewOf(sg), string("segments: {(-9223372036854775808, 9223372036854775807, 1, 2), (0, 4, -1, 3)}\n"), "Lite static debugView");
        checkEqual(sg.query({5, 0, 4, -3}), vector<lng>{7, 2, -1, -1}, "Lite static query unsorted");
        std::cout << "ok Lite printing checks=" << checks << '\n';}
} // namespace

// Past a violated precondition (assertions off) undo on an empty or exhausted history returns, and a bad version reads as the
// empty one (its garbage root could close a cycle in climb), so later valid calls still answer right.
#ifdef NDEBUG
static void bounded() {
    RollbackCHT<> c; c.undo(); c.addLine(1, 2); c.undo(); c.undo(); c.addLine(2, 0);
    checkEqual(c.query(5), pair<lng, int>{10, 0}, "NDEBUG RollbackCHT after empty undos");
    RollbackCHTLite<lng> g; g.undo(); g.addLine(1, 2); g.undo(); g.undo(); g.addLine(2, 0);
    checkEqual(g.query(5), pair<lng, int>{10, 0}, "NDEBUG RollbackCHTLite after empty undos");
    auto versions = [](auto p, const string &name) {
        using P = decltype(p);
        int v1 = p.addLine(0, 1, 2);
        for (int ver : {-1, 2, 1 << 30}) { checkEqual(p.query(ver, 3), pair<lng, int>{P::NONE, -1}, "NDEBUG " + name + " bad version query"); }
        int v2 = p.addLine(5, 2, 0), v3 = p.addLine(-7, 0, 1);
        checkEqual(vector<int>{v1, v2, v3}, vector<int>{1, 2, 3}, "NDEBUG " + name + " bad version addLine ids");
        checkEqual(p.query(v2, 5), pair<lng, int>{10, 2}, "NDEBUG " + name + " bad version adds to the empty one");
        checkEqual(p.query(v3, 5), pair<lng, int>{1, 3}, "NDEBUG " + name + " second bad version");
        checkEqual(p.query(v1, 5), pair<lng, int>{7, 1}, "NDEBUG " + name + " valid version after bad ones");};
    versions(PerMonotoneCHT<>{}, "PerMonotoneCHT"); versions(PerMonotoneCHTLite<lng>{}, "PerMonotoneCHTLite");}
#else
static void bounded() {}
#endif

int main(int argc, char **argv) {
    try {
        string probe;
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--seed" && i + 1 < argc) { seed = std::stoull(argv[++i]); }
            else if (arg == "--mode" && i + 1 < argc) { mode = argv[++i]; }
            else if (arg == "--invalid" && i + 1 < argc) { probe = argv[++i]; }
            else { throw std::runtime_error("unknown/incomplete argument " + arg); }}
        if (mode != "quick" && mode != "full" && mode != "stress") { throw std::runtime_error("unknown mode " + mode); }
        std::cout << "convexhulltrick seed=" << seed << " mode=" << mode << '\n';
        if (!probe.empty()) { invalid(probe); }
        Rng rng(seed);
        printing();
        bounded();
        bool quick = mode == "quick", full = mode == "full";
        // Stress keeps the checked debug build under the runner's former 180 s timeout; its exhaustive part uses a larger box at depth 3.
        int scale = quick ? 3000 : full ? 200000 : 300000, monoDepth = quick ? 3 : full ? 4 : 3, contDepth = quick ? 2 : 3;
        int runs = quick ? 300 : full ? 5000 : 6000, bigN = quick ? 40 : full ? 200 : 220;
        lng box = quick || full ? 2 : 3;
        suite<false>(rng, scale, box, monoDepth, contDepth, runs, bigN);
        suite<true>(rng, scale, box, monoDepth, contDepth, runs, bigN);
        // Floating T: quick 40 runs of up to 30 lines, scale 3000; full 400 runs of up to 80 lines, scale 1e5.
        int fruns = quick ? 40 : full ? 400 : 800, fmaxN = quick ? 30 : full ? 80 : 120, fscaleN = quick ? 3000 : full ? 100000 : 150000;
        timed("inverted crossings", [&] { inverted<false>(); inverted<true>(); });
        fsuite<false, double>(rng, "double", fruns, fmaxN, fscaleN); fsuite<true, double>(rng, "double", fruns, fmaxN, fscaleN);
        fsuite<false, long double>(rng, "long double", fruns, fmaxN, fscaleN); fsuite<true, long double>(rng, "long double", fruns, fmaxN, fscaleN);
        // The Lite forms through the same tests, at half the runs and scale.
        liteViews();
        suite<false, true>(rng, scale / 2, box, monoDepth, contDepth, runs / 2, bigN);
        suite<true, true>(rng, scale / 2, box, monoDepth, contDepth, runs / 2, bigN);
        timed("Lite inverted crossings", [&] { inverted<false, true>(); inverted<true, true>(); });
        fsuite<false, double, true>(rng, "double", fruns / 2, fmaxN, fscaleN / 2); fsuite<true, long double, true>(rng, "long double", fruns / 2, fmaxN, fscaleN / 2);
        std::cout << "PASS convexhulltrick checks=" << checks << '\n'; return 0;} catch (const std::exception &e) {
        std::cerr << "FAIL convexhulltrick seed=" << seed << " mode=" << mode << " " << e.what() << '\n'; return 1;}}
