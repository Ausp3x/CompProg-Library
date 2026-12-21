#include "../../02-Data Structures/018-persistentsegmenttree.hpp"
#include "../../02-Data Structures/018-persistentsegmenttree_lite.hpp"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../../01-Core/07-modint.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20261027;
    string mode = "full", context;
    lng checks = 0;
    constexpr lng P = 998244353, INF = std::numeric_limits<lng>::max(), NEG = std::numeric_limits<lng>::min();
    using Rng = std::mt19937_64;
    lng rnd(Rng &rng, lng lo, lng hi) {
        ulng span = ulng(hi) - ulng(lo) + 1;
        return lng(ulng(lo) + (span ? rng() % span : rng()));}
    int pick(Rng &rng, int lo, int hi) { return int(rnd(rng, lo, hi)); }
    int scale(int quick, int full, int stress) { return mode == "quick" ? quick : mode == "full" ? full : stress; }
    template<typename T> string show(const T &x) {
        if constexpr (std::is_integral_v<T>) { return std::to_string(x); }
        std::ostringstream s;
        s << x;
        return s.str();}
    template<typename T, typename U> string show(const pair<T, U> &p) { return "(" + show(p.first) + "," + show(p.second) + ")"; }
    template<typename... T> string show(const tuple<T...> &t) {
        string s = "(";
        std::apply([&](const auto &...x) { int k = 0; ((s += (k++ ? "," : "") + show(x)), ...); }, t);
        return s + ")";}
    template<typename T> string show(const vector<T> &v) {
        string s = "[";
        for (int i = 0; i < int(v.size()); ++i) { s += (i ? "," : "") + show(v[i]); }
        return s + "]";}
    // op is the operation text or, in hot loops, a lambda building it only on failure.
    template<typename T, typename U, typename M> void checkEqual(const T &got, const U &want, const M &op) {
        ++checks;
        if (!(got == want)) {
            string s;
            if constexpr (std::is_invocable_v<M>) { s = op(); }
            else { s = op; }
            throw std::runtime_error(context + " operation=" + s + " expected=" + show(want) + " actual=" + show(got));}}

    // Order on key only, so equivalent elements differ by tag (their index).
    struct Loose {
        int key, tag;
        bool operator<(const Loose &o) const { return key < o.key; }
        bool operator==(const Loose &o) const { return key == o.key && tag == o.tag; }
        friend std::ostream &operator<<(std::ostream &s, const Loose &x) { return s << "{" << x.key << "," << x.tag << "}"; }
    };

    // Stateful acted monoid: polynomial hash of a sequence under elementwise affine maps; noncommutative op and composition, F with operator==.
    struct HashAffine {
        lng mod, base;
        struct S { lng h, g, pw, len; };
        struct F { lng a, b; bool operator==(const F &) const = default; };
        S op(const S &x, const S &y) const { return {(x.h * y.pw + y.h) % mod, (x.g * y.pw + y.g) % mod, x.pw * y.pw % mod, x.len + y.len}; }
        S e() const { return {0, 0, 1, 0}; }
        S mapping(const F &f, const S &x) const { return {(f.a * x.h + f.b * x.g) % mod, x.g, x.pw, x.len}; }
        F composition(const F &f, const F &g) const { return {f.a * g.a % mod, (f.a * g.b + f.b) % mod}; }
        F id() const { return {1, 0}; }
    };

    // Specs: the oracle value K, its digest D compared with key(S), and the oracle's own arithmetic.
    struct SumSpec {
        using A = Sum<lng>;
        using K = lng;
        A mon() const { return {}; }
        K e() const { return 0; }
        K op(K a, K b) const { return a + b; }
        K leaf(Rng &rng) const { return rnd(rng, 0, 9); }
        lng val(K k) const { return k; }
        K key(lng s) const { return s; }
        K digest(K k) const { return k; }
        bool ok(K k, lng th) const { return k <= th; }
        lng threshold(Rng &rng) const { return rng() % 3 ? rnd(rng, 0, 60) : rnd(rng, 0, lng(1) << 36); }
        bool bounded(K k) const { return k <= 1000000; }
    };
    struct AffSpec {
        using A = PairMonoid<AffineComposite<mint>, Sum<lng>>;
        using K = tuple<lng, lng, lng>;
        A mon() const { return {}; }
        K e() const { return {1, 0, 0}; }
        K op(const K &p, const K &q) const {
            auto [a, b, c] = p;
            auto [x, y, z] = q;
            return {x * a % P, (x * b + y) % P, c + z};}
        K leaf(Rng &rng) const { return {rng() % 4 ? rnd(rng, 0, P - 1) : rnd(rng, 0, 2), rnd(rng, 0, P - 1), 1}; }
        A::S val(const K &k) const { return {{mint(std::get<0>(k)), mint(std::get<1>(k))}, std::get<2>(k)}; }
        K key(const A::S &s) const { return {lng(s.first.a.val()), lng(s.first.b.val()), s.second}; }
        K digest(const K &k) const { return k; }
        bool ok(const K &k, lng th) const { return std::get<2>(k) <= th; }
        lng threshold(Rng &rng) const { return rng() % 3 ? rnd(rng, 0, 12) : rng() % 2 ? rnd(rng, 0, lng(1) << 32) : rnd(rng, 0, INF); }
        bool bounded(const K &k) const { return std::get<2>(k) <= 1000; }
    };
    struct AffineSumSpec {
        using A = RangeAffineRangeSum<mint>;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {0, 0}; }
        K op(const K &x, const K &y) const { return {(x.first + y.first) % P, x.second + y.second}; }
        K leaf(Rng &rng) const { return {rnd(rng, 0, P - 1), 1}; }
        A::S val(const K &k) const { return {mint(k.first), mint(k.second % P)}; }
        K key(const A::S &s) const { return {lng(s.sum.val()), lng(s.len.val())}; }
        K digest(const K &k) const { return {k.first, k.second % P}; }
        A::F action(Rng &rng) const {
            int c = int(rng() % 4);
            return c == 0 ? A::F{mint(1), mint(0)} : c == 1 ? A::F{mint(0), mint(rnd(rng, 0, P - 1))} : A::F{mint(rnd(rng, 0, P - 1)), mint(rnd(rng, 0, P - 1))};}
        K map(const A::F &f, const K &k) const { return {lng((lll(f.a.val()) * k.first + lll(f.b.val()) * (k.second % P)) % P), k.second}; }
        bool ok(const K &k, lng th) const { return k.second <= th; }
        lng threshold(Rng &rng) const { return rnd(rng, 0, 12); }
        bool bounded(const K &k) const { return k.second <= 1000; }
    };
    struct HashSpec {
        using A = HashAffine;
        using K = vector<lng>;
        using D = tuple<lng, lng, lng, lng>;
        lng mod, base;
        A mon() const { return {mod, base}; }
        K e() const { return {}; }
        K op(K a, const K &b) const { a.insert(a.end(), b.begin(), b.end()); return a; }
        K leaf(Rng &rng) const { return {rnd(rng, 0, mod - 1)}; }
        D digest(const K &k) const {
            lng h = 0, g = 0, pw = 1;
            for (lng x : k) { h = (h * base + x) % mod; g = (g * base + 1) % mod; pw = pw * base % mod; }
            return {h, g, pw, lng(k.size())};}
        A::S val(const K &k) const { auto [h, g, pw, len] = digest(k); return {h, g, pw, len}; }
        D key(const A::S &s) const { return {s.h, s.g, s.pw, s.len}; }
        A::F action(Rng &rng) const { return rng() % 4 ? A::F{rnd(rng, 0, mod - 1), rnd(rng, 0, mod - 1)} : A::F{1, 0}; }
        K map(const A::F &f, K k) const {
            for (lng &x : k) { x = (f.a * x + f.b) % mod; }
            return k;}
        bool ok(const D &d, lng th) const { return std::get<3>(d) <= th; }
        lng threshold(Rng &rng) const { return rnd(rng, 0, 12); }
        bool bounded(const K &k) const { return k.size() <= 48; }
    };
    struct AddSumSpec {
        using A = RangeAddRangeSum<lng>;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {0, 0}; }
        K op(const K &x, const K &y) const { return {x.first + y.first, x.second + y.second}; }
        K leaf(Rng &rng) const { return {rnd(rng, 0, 9), 1}; }
        A::S val(const K &k) const { return {k.first, k.second}; }
        K key(const A::S &s) const { return {s.sum, s.len}; }
        K digest(const K &k) const { return k; }
        lng action(Rng &rng) const { return rnd(rng, 0, 4); }
        K map(lng f, const K &k) const { return {k.first + f * k.second, k.second}; }
        bool ok(const K &k, lng th) const { return k.first <= th; }
        lng threshold(Rng &rng) const { return rng() % 3 ? rnd(rng, 0, 80) : rnd(rng, 0, lng(1) << 40); }
        bool bounded(const K &k) const { return k.first <= 1000000 && k.second <= 1000; }
    };
    struct AddMinSpec {
        using A = RangeAddRangeMin<lng>;
        using K = lng;
        A mon() const { return {}; }
        K e() const { return INF; }
        K op(K a, K b) const { return min(a, b); }
        K leaf(Rng &rng) const { return rnd(rng, -50, 50); }
        lng val(K k) const { return k; }
        K key(lng s) const { return s; }
        K digest(K k) const { return k; }
        lng action(Rng &rng) const { return rnd(rng, -5, 5); }
        K map(lng f, K k) const { return k == INF ? INF : k + f; }
        bool ok(K k, lng th) const { return k >= th; }
        lng threshold(Rng &rng) const { return rnd(rng, -120, 60); }
        bool bounded(K) const { return true; }
    };

    // Range assignment on (sum, len): a noncommutative action whose monotone predicate reads the values, so the searches see tag order.
    struct AssignSumSpec {
        using A = RangeAssignRangeSum<lng>;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {0, 0}; }
        K op(const K &x, const K &y) const { return {x.first + y.first, x.second + y.second}; }
        K leaf(Rng &rng) const { return {rnd(rng, 0, 9), 1}; }
        A::S val(const K &k) const { return {k.first, k.second}; }
        K key(const A::S &s) const { return {s.sum, s.len}; }
        K digest(const K &k) const { return k; }
        A::F action(Rng &rng) const { return rng() % 4 ? A::assign(rnd(rng, 0, 9)) : A::id(); }
        K map(const A::F &f, const K &k) const { return f.assign ? K{f.x * k.second, k.second} : k; }
        bool ok(const K &k, lng th) const { return k.first <= th; }
        lng threshold(Rng &rng) const { return rnd(rng, 0, 80); }
        bool bounded(const K &k) const { return k.first <= 1000000 && k.second <= 1000; }
    };

    // Affine maps mod P on (sum, len) whose F has no operator==, so tagged always copies.
    struct AffineNoEq {
        struct S { lng sum, len; };
        struct F { lng a, b; };
        static S op(const S &x, const S &y) { return {(x.sum + y.sum) % P, x.len + y.len}; }
        static S e() { return {0, 0}; }
        static S mapping(const F &f, const S &x) { return {lng((lll(f.a) * x.sum + lll(f.b) * x.len) % P), x.len}; }
        static F composition(const F &f, const F &g) { return {f.a * g.a % P, (f.a * g.b + f.b) % P}; }
        static F id() { return {1, 0}; }
    };
    static_assert(!std::equality_comparable<AffineNoEq::F> && std::equality_comparable<AffineSumSpec::A::F>);
    struct NoEqSpec {
        using A = AffineNoEq;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {0, 0}; }
        K op(const K &x, const K &y) const { return {(x.first + y.first) % P, x.second + y.second}; }
        K leaf(Rng &rng) const { return {rnd(rng, 0, P - 1), 1}; }
        A::S val(const K &k) const { return {k.first, k.second}; }
        K key(const A::S &s) const { return {s.sum, s.len}; }
        K digest(const K &k) const { return k; }
        A::F action(Rng &rng) const { return rng() % 4 ? A::F{rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)} : A::F{1, 0}; }
        K map(const A::F &f, const K &k) const { return {lng((lll(f.a) * k.first + lll(f.b) * (k.second % P)) % P), k.second}; }
        bool ok(const K &k, lng th) const { return k.second <= th; }
        lng threshold(Rng &rng) const { return rng() % 3 ? rnd(rng, 0, 12) : rnd(rng, 0, INF); }
        bool bounded(const K &k) const { return k.second <= 1000; }
    };

    // Brute force: a full copy of the array per version.
    template<typename Spec>
    struct VecOracle {
        using K = typename Spec::K;
        static constexpr bool DENSE = true;
        const Spec &sp;
        lng n;
        vector<vector<K>> ver;
        VecOracle(const Spec &s, lng N, const K &fill) : sp(s), n(N), ver{vector<K>(size_t(N), fill)} {}
        int count() const { return int(ver.size()); }
        K get(int v, lng i) const { return ver[v][i]; }
        K prod(int v, lng l, lng r) const {
            K res = sp.e();
            for (lng i = l; i < r; ++i) { res = sp.op(res, ver[v][i]); }
            return res;}
        bool bounded(int v) const { return std::all_of(ver[v].begin(), ver[v].end(), [&](const K &k) { return sp.bounded(k); }); }
        void set(int v, lng i, const K &x) {
            auto a = ver[v];
            a[i] = x;
            ver.push_back(std::move(a));}
        template<typename F> void apply(int v, lng l, lng r, const F &f) {
            auto a = ver[v];
            for (lng i = l; i < r; ++i) { a[i] = sp.map(f, a[i]); }
            ver.push_back(std::move(a));}
        void copy(int v, int w, lng l, lng r) {
            auto a = ver[v];
            for (lng i = l; i < r; ++i) { a[i] = ver[w][i]; }
            ver.push_back(std::move(a));}
        template<typename F> void copy(int v, int w, lng l, lng r, const F &f) {
            auto a = ver[v];
            for (lng i = l; i < r; ++i) { a[i] = sp.map(f, ver[w][i]); }
            ver.push_back(std::move(a));}
        void reset() { ver.assign(1, vector<K>(size_t(n), sp.e())); }
        void split(int v, lng i) {
            vector<K> x(size_t(n), sp.e()), y(size_t(n), sp.e());
            for (lng j = 0; j < n; ++j) { (j < i ? x : y)[j] = ver[v][j]; }
            ver.push_back(std::move(x)); ver.push_back(std::move(y));}
        void merge(int v, int w) {
            vector<K> a(size_t(n), sp.e());
            for (lng i = 0; i < n; ++i) { a[i] = sp.op(ver[v][i], ver[w][i]); }
            ver.push_back(std::move(a));}
        template<typename G> lng maxRight(int v, lng l, G ok) const {
            K acc = sp.e();
            for (lng r = l; r < n; ++r) {
                K next = sp.op(acc, ver[v][r]);
                if (!ok(next)) { return r; }
                acc = std::move(next);}
            return n;}
        template<typename G> lng minLeft(int v, lng r, G ok) const {
            K acc = sp.e();
            for (lng l = r; l > 0; --l) {
                K next = sp.op(ver[v][l - 1], acc);
                if (!ok(next)) { return l; }
                acc = std::move(next);}
            return 0;}
    };

    // Map-based oracle for huge n: per version, a map from piece start to the value of every position in the piece.
    template<typename Spec>
    struct PieceOracle {
        using K = typename Spec::K;
        using Map = map<lng, K>;
        static constexpr bool DENSE = false;
        const Spec &sp;
        lng n;
        vector<Map> ver;
        PieceOracle(const Spec &s, lng N, const K &fill) : sp(s), n(N), ver(1) { if (n) { ver[0][0] = fill; }}
        int count() const { return int(ver.size()); }
        K power(K x, lng k) const {
            K res = sp.e();
            for (; k; k >>= 1) {
                if (k & 1) { res = sp.op(res, x); }
                if (k > 1) { x = sp.op(x, x); }}
            return res;}
        lng end(const Map &m, typename Map::const_iterator it) const { return std::next(it) == m.end() ? n : std::next(it)->first; }
        void cut(Map &m, lng x) const {
            if (x <= 0 || x >= n) { return; }
            auto it = std::prev(m.upper_bound(x));
            if (it->first != x) { m.emplace(x, it->second); }}
        K get(int v, lng i) const { return std::prev(ver[v].upper_bound(i))->second; }
        K prod(int v, lng l, lng r) const {
            K res = sp.e();
            if (l >= r) { return res; }
            const Map &m = ver[v];
            for (auto it = std::prev(m.upper_bound(l)); it != m.end() && it->first < r; ++it) { res = sp.op(res, power(it->second, min(r, end(m, it)) - max(l, it->first))); }
            return res;}
        bool bounded(int v) const { return std::all_of(ver[v].begin(), ver[v].end(), [&](const auto &p) { return sp.bounded(p.second); }); }
        void set(int v, lng i, const K &x) {
            Map m = ver[v];
            cut(m, i); cut(m, i + 1);
            m[i] = x;
            ver.push_back(std::move(m));}
        template<typename F> void apply(int v, lng l, lng r, const F &f) {
            Map m = ver[v];
            cut(m, l); cut(m, r);
            for (auto it = m.lower_bound(l); it != m.end() && it->first < r; ++it) { it->second = sp.map(f, it->second); }
            ver.push_back(std::move(m));}
        // a outside [l, r), b inside.
        Map splice(const Map &a, const Map &b, lng l, lng r) const {
            Map x = a, y = b;
            cut(x, l); cut(x, r); cut(y, l); cut(y, r);
            x.erase(x.lower_bound(l), x.lower_bound(r));
            for (auto it = y.lower_bound(l); it != y.end() && it->first < r; ++it) { x.insert(*it); }
            return x;}
        void copy(int v, int w, lng l, lng r) { ver.push_back(splice(ver[v], ver[w], l, r)); }
        template<typename F> void copy(int v, int w, lng l, lng r, const F &f) {
            Map m = ver[w];
            cut(m, l); cut(m, r);
            for (auto it = m.lower_bound(l); it != m.end() && it->first < r; ++it) { it->second = sp.map(f, it->second); }
            ver.push_back(splice(ver[v], m, l, r));}
        void reset() {
            ver.assign(1, Map());
            if (n) { ver[0][0] = sp.e(); }}
        void split(int v, lng i) {
            Map z;
            if (n) { z[0] = sp.e(); }
            Map x = splice(z, ver[v], 0, i), y = splice(z, ver[v], i, n);
            ver.push_back(std::move(x)); ver.push_back(std::move(y));}
        void merge(int v, int w) {
            Map m;
            for (const Map *s : {&ver[v], &ver[w]}) {
                for (auto &[i, k] : *s) { m[i] = sp.e(); }}
            for (auto &[i, k] : m) { k = sp.op(get(v, i), get(w, i)); }
            ver.push_back(std::move(m));}
        template<typename G> lng maxRight(int v, lng l, G ok) const {
            if (l == n) { return n; }
            const Map &m = ver[v];
            K acc = sp.e();
            for (auto it = std::prev(m.upper_bound(l)); it != m.end(); ++it) {
                lng a = max(l, it->first), b = end(m, it);
                K all = sp.op(acc, power(it->second, b - a));
                if (ok(all)) { acc = std::move(all); continue; }
                lng lo = 0, hi = b - a;
                while (hi - lo > 1) {
                    lng mid = std::midpoint(lo, hi);
                    if (ok(sp.op(acc, power(it->second, mid)))) { lo = mid; }
                    else { hi = mid; }}
                return a + lo;}
            return n;}
        template<typename G> lng minLeft(int v, lng r, G ok) const {
            if (r == 0) { return 0; }
            const Map &m = ver[v];
            K acc = sp.e();
            for (auto it = std::prev(m.upper_bound(r - 1));; --it) {
                lng a = it->first, b = min(r, end(m, it));
                K all = sp.op(power(it->second, b - a), acc);
                if (!ok(all)) {
                    lng lo = 0, hi = b - a;
                    while (hi - lo > 1) {
                        lng mid = std::midpoint(lo, hi);
                        if (ok(sp.op(power(it->second, mid), acc))) { lo = mid; }
                        else { hi = mid; }}
                    return b - lo;}
                acc = std::move(all);
                if (it == m.begin()) { return 0; }}}
    };

    // Random positions in [0, hi], biased to both ends and to recently used points.
    struct Points {
        Rng &rng;
        lng n;
        vector<lng> recent{0};
        lng operator()(lng hi) {
            lng c = rnd(rng, 0, 7);
            lll x = c < 2 ? rnd(rng, 0, 3) : c < 4 ? hi - rnd(rng, 0, 3) : c < 6 ? lll(recent[rng() % recent.size()]) + rnd(rng, -1, 1) : rnd(rng, 0, hi);
            lng y = lng(std::clamp(x, lll(0), lll(hi)));
            if (recent.size() < 32) { recent.push_back(y); }
            else { recent[rng() % 32] = y; }
            return y;}
        pair<lng, lng> range() {
            lng l = (*this)(n), r = (*this)(n);
            if (l > r) { swap(l, r); }
            return {l, r};}
    };

    void selfCheck() {
        context = "oracle self-check";
        HashSpec hs{97, 10};
        checkEqual(hs.digest({1, 2}), HashSpec::D(12, 11, 3, 2), "hash digest of [1,2], base 10, mod 97");
        checkEqual(hs.map({2, 1}, {1, 2}), vector<lng>{3, 5}, "hash elementwise affine");
        checkEqual(AffSpec().op({2, 3, 1}, {5, 7, 1}), AffSpec::K(10, 22, 2), "affine op applies the left map first");
        checkEqual(AffineSumSpec().map({mint(2), mint(3)}, {5, 2}), AffineSumSpec::K(16, 2), "affine sum mapping");
        checkEqual(AddMinSpec().map(3, INF), INF, "min identity stays under add");
        SumSpec s;
        VecOracle<SumSpec> o(s, 4, 1);
        o.set(0, 2, 5);
        checkEqual(o.prod(1, 0, 4), lng(8), "dense prod");
        checkEqual(o.maxRight(1, 0, [](lng k) { return k <= 6; }), 2, "dense maxRight");
        checkEqual(o.minLeft(1, 4, [](lng k) { return k <= 6; }), 2, "dense minLeft");}

    // The map oracle against the dense one on small n, including merges, splits and actions.
    template<typename Spec>
    void oracleCrossCheck(Rng &rng, const Spec &sp, const string &name) {
        for (int n : {1, 2, 3, 7, 20}) {
            context = "piece oracle vs dense oracle " + name + " n=" + show(n) + " seed=" + show(seed);
            auto fill = sp.leaf(rng);
            VecOracle<Spec> a(sp, n, fill);
            PieceOracle<Spec> b(sp, n, fill);
            Points pts{rng, n};
            for (int step = 0; step < scale(20, 80, 200); ++step) {
                int vc = a.count(), v = pick(rng, 0, vc - 1), w = pick(rng, 0, vc - 1), c = int(rng() % 5);
                lng i = pts(n - 1), j = pts(n);
                auto [l, r] = pts.range();
                if (c == 0) { auto x = sp.leaf(rng); a.set(v, i, x); b.set(v, i, x); }
                else if (c == 1) { auto f = sp.action(rng); a.apply(v, l, r, f); b.apply(v, l, r, f); }
                else if (c == 2 && rng() % 2) { auto f = sp.action(rng); a.copy(v, w, l, r, f); b.copy(v, w, l, r, f); }
                else if (c == 2) { a.copy(v, w, l, r); b.copy(v, w, l, r); }
                else if (c == 3) { a.split(v, j); b.split(v, j); }
                else if (a.bounded(v) && a.bounded(w)) { a.merge(v, w); b.merge(v, w); }
                checkEqual(b.count(), a.count(), "versions");
                for (int k = vc; k < a.count(); ++k) {
                    string at = "step=" + show(step) + " version=" + show(k);
                    for (lng x = 0; x <= n; ++x) {
                        for (lng y = x; y <= n; ++y) { checkEqual(sp.digest(b.prod(k, x, y)), sp.digest(a.prod(k, x, y)), [&] { return at + " prod(" + show(x) + "," + show(y) + ")"; }); }
                        lng th = sp.threshold(rng);
                        auto ok = [&](const auto &q) { return sp.ok(sp.digest(q), th); };
                        checkEqual(b.maxRight(k, x, ok), a.maxRight(k, x, ok), [&] { return at + " maxRight(" + show(x) + ",th=" + show(th) + ")"; });
                        checkEqual(b.minLeft(k, x, ok), a.minLeft(k, x, ok), [&] { return at + " minLeft(" + show(x) + ",th=" + show(th) + ")"; });}}}}
        std::cout << "PASS map oracle agrees with the dense oracle (" << name << ")\n";}

    // The monoid's op as the callable PersistentSegmentTreeLite takes.
    template<typename A> struct OpOf {
        A m;
        typename A::S operator()(const typename A::S &x, const typename A::S &y) const { return m.op(x, y); }
    };
    // The acted monoid's mapping and composition as the callables PersistentLazySegmentTreeLite takes.
    template<typename A> struct MapOf {
        A m;
        typename A::S operator()(const typename A::F &f, const typename A::S &x) const { return m.mapping(f, x); }
    };
    template<typename A> struct CompOf {
        A m;
        typename A::F operator()(const typename A::F &f, const typename A::F &g) const { return m.composition(f, g); }
    };
    template<typename A, int LITE> struct LiteOf { using type = PersistentSegmentTreeLite<typename A::S, OpOf<A>>; };
    template<typename A> struct LiteOf<A, 2> {
        using type = PersistentLazySegmentTreeLite<typename A::S, typename A::F, OpOf<A>, MapOf<A>, CompOf<A>>;
    };

    // One random persistent history checked against the oracle; every new version fully, a random older one each step, all at the end.
    // LITE = 1 runs PersistentSegmentTreeLite on the monoid's op alone (no actions, no fill build); LITE = 2 runs
    // PersistentLazySegmentTreeLite on the acted monoid (no fill build, copyRange without an action, split, merge or minLeft).
    template<bool COMM, template<typename> typename Oracle, int LITE = 0, typename Spec>
    void history(Rng &rng, const Spec &sp, lng n, int init, int steps, bool merges, const string &name) {
        using A = typename Spec::A;
        using S = typename A::S;
        using K = typename Spec::K;
        struct Full : PersistentSegmentTree<A, COMM> { using PersistentSegmentTree<A, COMM>::PersistentSegmentTree, PersistentSegmentTree<A, COMM>::id; };
        using Tree = std::conditional_t<LITE == 0, Full, typename LiteOf<A, LITE>::type>;
        constexpr bool LAZY = LITE != 1 && requires { typename A::F; };
        constexpr bool DENSE = Oracle<Spec>::DENSE;
        if (LITE && init == 1) { throw std::runtime_error("the Lite forms have no fill build"); }
        string base = array<string, 3>{"", "lite ", "lazy lite "}[LITE] + name + " COMMUTATIVE=" + show(COMM) + " n=" + show(n) + " init="
                      + array<string, 3>{"empty", "fill", "vector"}[init] + " seed=" + show(seed);
        context = base;
        K fill = init == 1 ? sp.leaf(rng) : sp.e();
        Oracle<Spec> o(sp, n, fill);
        vector<S> start;
        if constexpr (DENSE) {
            if (init == 2) {
                for (lng i = 0; i < n; ++i) { o.ver[0][i] = sp.leaf(rng); start.push_back(sp.val(o.ver[0][i])); }}}
        auto build = [&]() {
            if constexpr (LITE == 1) { return init == 0 ? Tree(n, {sp.mon()}, sp.mon().e()) : Tree(start, {sp.mon()}, sp.mon().e()); }
            else if constexpr (LITE == 2) {
                A m = sp.mon();
                return init == 0 ? Tree(n, {m}, m.e(), {m}, {m}, m.id()) : Tree(start, {m}, m.e(), {m}, {m}, m.id());}
            else { return init == 0 ? Tree(n, sp.mon()) : init == 1 ? Tree(n, sp.val(fill), sp.mon()) : Tree(start, sp.mon()); }};
        Tree t = build();
        int h = int(std::bit_width(ulng(n))) + 1;
        checkEqual(t.versionCount(), 1, "initial versionCount");
        if (init == 0 || n == 0) { checkEqual(t.nodeCount(), 0, "initial nodeCount"); }
        else if (init == 1) { checkEqual(t.nodeCount() <= 2 * h, true, [&] { return "fill nodeCount " + show(t.nodeCount()) + " <= 2 * bit_width(n) + 2"; }); }
        else { checkEqual(t.nodeCount(), 2 * n - 1, "vector nodeCount"); }
        if (rng() % 2) {
            int c = t.nodeCount();
            t.reserve(pick(rng, 0, 4 * steps * h));
            checkEqual(t.nodeCount(), c, "reserve keeps nodeCount");}
        Points pts{rng, n};
        auto treeOk = [&sp](lng th) { return [&sp, th](const S &s) { return sp.ok(sp.key(s), th); }; };
        auto refOk = [&sp](lng th) { return [&sp, th](const K &k) { return sp.ok(sp.digest(k), th); }; };
        auto searches = [&](int v, lng l, lng r, const string &at) {
            lng th = sp.threshold(rng);
            checkEqual(t.maxRight(v, l, treeOk(th)), o.maxRight(v, l, refOk(th)), [&] { return at + " maxRight(" + show(v) + "," + show(l) + ",th=" + show(th) + ")"; });
            if constexpr (LITE != 2) {
                checkEqual(t.minLeft(v, r, treeOk(th)), o.minLeft(v, r, refOk(th)), [&] { return at + " minLeft(" + show(v) + "," + show(r) + ",th=" + show(th) + ")"; });}};
        auto verify = [&](int v, bool heavy, const string &at) {
            checkEqual(sp.key(t.allProd(v)), sp.digest(o.prod(v, 0, n)), [&] { return at + " allProd(" + show(v) + ")"; });
            if constexpr (DENSE && LITE != 0) {
                if (heavy) {
                    for (lng i = 0; i < n; ++i) { checkEqual(sp.key(t.get(v, i)), sp.digest(o.get(v, i)), [&] { return at + " get(" + show(v) + "," + show(i) + ")"; }); }}}
            else if constexpr (DENSE) {
                if (heavy) {
                    vector<S> got = t.toVector(v);
                    checkEqual(lng(got.size()), n, [&] { return at + " toVector size"; });
                    for (lng i = 0; i < n; ++i) { checkEqual(sp.key(got[i]), sp.digest(o.get(v, i)), [&] { return at + " toVector(" + show(v) + ")[" + show(i) + "]"; }); }}}
            if (heavy && n <= 12) {
                for (lng l = 0; l <= n; ++l) {
                    for (lng r = l; r <= n; ++r) { checkEqual(sp.key(t.prod(v, l, r)), sp.digest(o.prod(v, l, r)), [&] { return at + " prod(" + show(v) + "," + show(l) + "," + show(r) + ")"; }); }
                    if (l < n) { checkEqual(sp.key(t.get(v, l)), sp.digest(o.get(v, l)), [&] { return at + " get(" + show(v) + "," + show(l) + ")"; }); }
                    searches(v, l, l, at);}
                return;}
            for (int q = 0; q < (heavy ? 6 : 2); ++q) {
                auto [l, r] = pts.range();
                checkEqual(sp.key(t.prod(v, l, r)), sp.digest(o.prod(v, l, r)), [&] { return at + " prod(" + show(v) + "," + show(l) + "," + show(r) + ")"; });
                if (n) {
                    lng i = pts(n - 1);
                    checkEqual(sp.key(t.get(v, i)), sp.digest(o.get(v, i)), [&] { return at + " get(" + show(v) + "," + show(i) + ")"; });}
                searches(v, l, r, at);}};
        // Tree positions holding a node in version v; meld makes at most one node per position present in both, plus one tagged copy per child of those.
        auto present = [&](int v) {
            lng res = 0;
            auto dfs = [&](auto &&dfs, int k) -> void {
                if (!k) { return; }
                ++res;
                dfs(dfs, t.t[k].l); dfs(dfs, t.t[k].r);};
            dfs(dfs, t.roots[v]);
            return res;};
        auto run = [&](int q, const string &phase) {
            verify(0, true, phase + " initial");
            for (int step = 0; step < q; ++step) {
                int vc = t.versionCount(), v = rng() % 2 ? vc - 1 : pick(rng, 0, vc - 1), w = rng() % 6 ? pick(rng, 0, vc - 1) : v, before = t.nodeCount(), made = 1, c = int(rng() % 10);
                auto [l, r] = pts.range();
                lng i = n ? pts(n - 1) : 0, bound = 4 * h;
                string at = phase + " step=" + show(step), what;
                if (c >= 7) { verify(v, false, at + " query"); continue; }
                if ((c == 6 && !(merges && o.bounded(v) && o.bounded(w))) || (LITE == 2 && c >= 5)) { c = 4; }
                if (n == 0 && c <= 3) { c = rng() % 2 && LAZY ? 2 : 4; }
                if (c <= 1 || (c <= 3 && !LAZY)) {
                    K x = sp.leaf(rng);
                    if (rng() % 4 == 0 && n <= INT_MAX && sp.bounded(o.prod(w, l, r))) { x = o.prod(w, l, r); }
                    what = "set(" + show(v) + "," + show(i) + ")";
                    checkEqual(t.set(v, i, sp.val(x)), vc, [&] { return at + " " + what + " id"; });
                    o.set(v, i, x);
                    bound = 2 * h;}
                else if (c <= 3) {
                    if constexpr (LAZY) {
                        auto f = sp.action(rng);
                        what = "apply(" + show(v) + "," + show(l) + "," + show(r) + ")";
                        checkEqual(t.apply(v, l, r, f), vc, [&] { return at + " " + what + " id"; });
                        o.apply(v, l, r, f);}}
                else if (c == 4) {
                    int form = LAZY && LITE == 0 ? int(rng() % 3) : 0;
                    what = "copyRange(" + show(v) + "," + show(w) + "," + show(l) + "," + show(r) + array<string, 3>{"", ",id()", ",f"}[form] + ")";
                    if (form == 0) {
                        checkEqual(t.copyRange(v, w, l, r), vc, [&] { return at + " " + what + " id"; });
                        o.copy(v, w, l, r);}
                    else if constexpr (LAZY && LITE == 0) {
                        auto f = form == 1 ? t.id() : sp.action(rng);
                        checkEqual(t.copyRange(v, w, l, r, f), vc, [&] { return at + " " + what + " id"; });
                        o.copy(v, w, l, r, f);}}
                else if constexpr (LITE == 2) { throw std::runtime_error("PersistentLazySegmentTreeLite has no split or merge"); }
                else if (c == 5) {
                    lng j = pts(n);
                    what = "split(" + show(v) + "," + show(j) + ")";
                    checkEqual(t.split(v, j), pair(vc, vc + 1), [&] { return at + " " + what + " ids"; });
                    o.split(v, j);
                    made = 2;
                    bound = 8 * h;}
                else {
                    what = "merge(" + show(v) + "," + show(w) + ")";
                    bound = 3 * min(present(v), present(w)) + 1;
                    checkEqual(t.merge(v, w), vc, [&] { return at + " " + what + " id"; });
                    o.merge(v, w);}
                context = base + " last=" + what;
                checkEqual(t.versionCount(), vc + made, [&] { return at + " " + what + " versionCount"; });
                checkEqual(o.count(), vc + made, [&] { return at + " oracle versions"; });
                checkEqual(t.nodeCount() - before <= bound, true, [&] { return at + " " + what + " new nodes " + show(t.nodeCount() - before) + " <= " + show(bound); });
                for (int k = vc; k < vc + made; ++k) { verify(k, true, at + " " + what); }
                verify(pick(rng, 0, vc - 1), false, at + " older");}
            context = base;
            for (int k = 0; k < t.versionCount(); ++k) { verify(k, true, phase + " final"); }};
        run(steps, "first");
        size_t cap = t.t.capacity();
        t.reset();
        o.reset();
        context = base + " after reset";
        checkEqual(t.nodeCount(), 0, "reset nodeCount");
        checkEqual(t.versionCount(), 1, "reset versionCount");
        checkEqual(t.t.capacity() >= cap, true, "reset keeps the pool capacity");
        run(steps / 2, "after reset");}

    // apply over never-set positions of an empty tree keeps them e() and allocates nothing; LITE = 2 runs PersistentLazySegmentTreeLite.
    template<bool COMM, int LITE = 0, typename Spec>
    void nullNodes(Rng &rng, const Spec &sp, lng n, const string &name) {
        using A = typename Spec::A;
        context = string(LITE ? "lazy lite " : "") + name + " null nodes COMMUTATIVE=" + show(COMM) + " n=" + show(n) + " seed=" + show(seed);
        A m = sp.mon();
        auto t = [&] {
            if constexpr (LITE == 2) { return typename LiteOf<A, 2>::type(n, {m}, m.e(), {m}, {m}, m.id()); }
            else { return PersistentSegmentTree<A, COMM>(n, m); }}();
        Points pts{rng, n};
        auto e = sp.digest(sp.e());
        for (int step = 1; step <= 20; ++step) {
            auto [l, r] = pts.range();
            lng i = pts(n - 1);
            checkEqual(t.apply(pick(rng, 0, step - 1), l, r, sp.action(rng)), step, "apply id");
            checkEqual(t.nodeCount(), 0, [&] { return "apply(" + show(l) + "," + show(r) + ") on never-set positions allocates nothing"; });
            checkEqual(sp.key(t.get(step, i)), e, [&] { return "get never-set " + show(i); });
            checkEqual(sp.key(t.allProd(step)), e, "allProd");
            checkEqual(sp.key(t.prod(step, l, r)), e, "prod");}
        lng i = pts(n - 1), j = (i + 1) % n;
        auto x = sp.leaf(rng);
        auto f = sp.action(rng);
        int v = t.apply(t.set(20, i, sp.val(x)), 0, n, f);
        checkEqual(sp.key(t.get(v, i)), sp.digest(sp.map(f, x)), "set position after apply");
        checkEqual(sp.key(t.allProd(v)), sp.digest(sp.map(f, x)), "allProd after apply");
        if (j != i) { checkEqual(sp.key(t.get(v, j)), e, "never-set neighbour stays e()"); }}

    // operator== on AffineComposite lets apply(id) reuse every untouched subtree: at most 2 new nodes per level; LITE = 2 runs the lazy Lite form.
    template<int LITE> void identityApply(Rng &rng) {
        using A = RangeAffineRangeSum<mint>;
        context = string(LITE ? "lazy lite " : "") + "identity apply";
        for (int n : {1, 2, 7, 64, 1000}) {
            vector<A::S> start(n, A::S{mint(1), mint(1)});
            auto t = [&] {
                if constexpr (LITE == 2) { return typename LiteOf<A, 2>::type(start, {}, A::e(), {}, {}, A::id()); }
                else { return PersistentSegmentTree<A>(start); }}();
            int h = std::bit_width(unsigned(n)) + 1;
            for (int step = 0; step < 20; ++step) {
                lng l = rnd(rng, 0, n), r = rnd(rng, 0, n);
                if (l > r) { swap(l, r); }
                int before = t.nodeCount(), v = t.apply(int(rng() % unsigned(t.versionCount())), l, r, A::id());
                checkEqual(t.nodeCount() - before <= 2 * h, true, [&] { return "identity apply n=" + show(n) + " new nodes " + show(t.nodeCount() - before); });
                checkEqual(lng(t.allProd(v).sum.val()), lng(n), "identity apply keeps values");}}}

    void segmentTests(Rng &rng) {
        vector<int> ns{0, 1, 2, 3, 5, 8, 13};
        if (mode != "quick") { ns = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 31, 32, 33, 64, 100}; }
        if (mode == "stress") {
            for (int k = 0; k < 6; ++k) { ns.push_back(pick(rng, 1, 200)); }}
        int steps = scale(30, 100, 200), round = 0;
        auto hash = [&]() {
            lng mod = array<lng, 4>{2, 97, 998244353, 1000000007}[round++ % 4];
            return HashSpec{mod, rnd(rng, 1, mod - 1)};};
        auto all = [&](int n, int init, int q, bool merges, const string &tag) {
            history<false, VecOracle>(rng, SumSpec{}, n, init, q, merges, tag + "Sum<lng>");
            history<true, VecOracle>(rng, SumSpec{}, n, init, q, merges, tag + "Sum<lng>");
            history<false, VecOracle>(rng, AffSpec{}, n, init, q, merges, tag + "PairMonoid<AffineComposite<mint>,Sum<lng>>");
            history<false, VecOracle>(rng, AffineSumSpec{}, n, init, q, merges, tag + "RangeAffineRangeSum<mint>");
            history<false, VecOracle>(rng, NoEqSpec{}, n, init, q, merges, tag + "AffineNoEq (F without ==)");
            history<false, VecOracle>(rng, hash(), n, init, q, merges, tag + "stateful HashAffine");
            history<false, VecOracle>(rng, AddSumSpec{}, n, init, q, merges, tag + "RangeAddRangeSum<lng>");
            history<true, VecOracle>(rng, AddSumSpec{}, n, init, q, merges, tag + "RangeAddRangeSum<lng>");
            history<false, VecOracle>(rng, AddMinSpec{}, n, init, q, merges, tag + "RangeAddRangeMin<lng>");
            history<true, VecOracle>(rng, AddMinSpec{}, n, init, q, merges, tag + "RangeAddRangeMin<lng>");
            history<false, VecOracle>(rng, AssignSumSpec{}, n, init, q, merges, tag + "RangeAssignRangeSum<lng>");};
        for (int n : ns) {
            for (int init = 0; init < 3; ++init) { all(n, init, steps, true, ""); }}
        std::cout << "PASS PersistentSegmentTree small n (" << ns.size() << " sizes x 3 builds x 11 configurations, " << steps << " steps each)\n";
        int medium = scale(200, 1000, 1500);
        for (int init = 0; init < 3; ++init) { all(medium, init, scale(15, 60, 100), true, "medium "); }
        std::cout << "PASS PersistentSegmentTree n=" << medium << "\n";
        for (lng n : {lng(1), lng(5), lng(64), lng(INT_MAX), INF}) {
            nullNodes<false>(rng, AffineSumSpec{}, n, "RangeAffineRangeSum<mint>");
            nullNodes<false>(rng, NoEqSpec{}, n, "AffineNoEq");
            nullNodes<false>(rng, hash(), n, "stateful HashAffine");
            nullNodes<false>(rng, AddSumSpec{}, n, "RangeAddRangeSum<lng>");
            nullNodes<true>(rng, AddSumSpec{}, n, "RangeAddRangeSum<lng>");
            nullNodes<true>(rng, AddMinSpec{}, n, "RangeAddRangeMin<lng>");}
        std::cout << "PASS PersistentSegmentTree null nodes stay e() under apply\n";
        identityApply<0>(rng);
        std::cout << "PASS PersistentSegmentTree identity apply reuses subtrees (AffineComposite operator==)\n";
        oracleCrossCheck(rng, AddSumSpec{}, "RangeAddRangeSum<lng>");
        oracleCrossCheck(rng, AffineSumSpec{}, "RangeAffineRangeSum<mint>");
        oracleCrossCheck(rng, NoEqSpec{}, "AffineNoEq");
        oracleCrossCheck(rng, AddMinSpec{}, "RangeAddRangeMin<lng>");
        int large = scale(25, 120, 600);
        vector<lng> huge{INT_MAX, INF};
        if (mode != "quick") { huge.push_back((1 << 30) + 1); huge.push_back((lng(1) << 62) + 3); }
        for (lng n : huge) {
            // Merging two filled trees costs O(n), so merges run only on sparse (empty-built) histories; filled sums over n > 2^31 would overflow lng.
            bool sums = n <= INT_MAX;
            history<false, PieceOracle>(rng, SumSpec{}, n, 0, large, true, "large Sum<lng>");
            if (sums) { history<false, PieceOracle>(rng, SumSpec{}, n, 1, large, false, "large Sum<lng>"); }
            history<false, PieceOracle>(rng, AffSpec{}, n, 0, large, true, "large PairMonoid<AffineComposite<mint>,Sum<lng>>");
            history<false, PieceOracle>(rng, AffSpec{}, n, 1, large, false, "large PairMonoid<AffineComposite<mint>,Sum<lng>>");
            history<false, PieceOracle>(rng, AffineSumSpec{}, n, 0, large, true, "large RangeAffineRangeSum<mint>");
            history<false, PieceOracle>(rng, NoEqSpec{}, n, 0, large, true, "large AffineNoEq");
            history<false, PieceOracle>(rng, NoEqSpec{}, n, 1, large, false, "large AffineNoEq");
            history<false, PieceOracle>(rng, AddSumSpec{}, n, 0, large, true, "large RangeAddRangeSum<lng>");
            history<true, PieceOracle>(rng, AddSumSpec{}, n, 0, large, true, "large RangeAddRangeSum<lng>");
            if (sums) { history<false, PieceOracle>(rng, AddSumSpec{}, n, 1, large, false, "large RangeAddRangeSum<lng>"); }
            if (sums) { history<true, PieceOracle>(rng, AddSumSpec{}, n, 1, large, false, "large RangeAddRangeSum<lng>"); }
            history<true, PieceOracle>(rng, AddMinSpec{}, n, 0, large, true, "large RangeAddRangeMin<lng>");
            history<true, PieceOracle>(rng, AddMinSpec{}, n, 1, large, false, "large RangeAddRangeMin<lng>");
            history<false, PieceOracle>(rng, AddMinSpec{}, n, 1, large, false, "large RangeAddRangeMin<lng>");}
        std::cout << "PASS PersistentSegmentTree n up to 2^63 - 1 against the map oracle (" << large << " steps)\n";}

    // Dual specs: K is the composed action at a position, map(f, g) composes f after g.
    struct DualAffineSpec {
        using A = RangeAffineRangeSum<mint>;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {1, 0}; }
        A::F action(Rng &rng) const { return rng() % 5 ? A::F{mint(rnd(rng, 0, P - 1)), mint(rnd(rng, 0, P - 1))} : A::F{mint(1), mint(0)}; }
        K key(const A::F &f) const { return {lng(f.a.val()), lng(f.b.val())}; }
        K map(const A::F &f, const K &g) const { auto [a, b] = key(f); return {a * g.first % P, (a * g.second + b) % P}; }
    };
    struct DualNoEqSpec {
        using A = AffineNoEq;
        using K = pair<lng, lng>;
        A mon() const { return {}; }
        K e() const { return {1, 0}; }
        A::F action(Rng &rng) const { return rng() % 5 ? A::F{rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)} : A::F{1, 0}; }
        K key(const A::F &f) const { return {f.a, f.b}; }
        K map(const A::F &f, const K &g) const { return {f.a * g.first % P, (f.a * g.second + f.b) % P}; }
    };
    struct DualHashSpec {
        using A = HashAffine;
        using K = pair<lng, lng>;
        lng mod;
        A mon() const { return {mod, 1}; }
        K e() const { return {1, 0}; }
        A::F action(Rng &rng) const { return rng() % 4 ? A::F{rnd(rng, 0, mod - 1), rnd(rng, 0, mod - 1)} : A::F{1, 0}; }
        K key(const A::F &f) const { return {f.a, f.b}; }
        K map(const A::F &f, const K &g) const { return {f.a * g.first % mod, (f.a * g.second + f.b) % mod}; }
    };
    struct DualAddSpec {
        using A = RangeAddRangeSum<lng>;
        using K = lng;
        A mon() const { return {}; }
        K e() const { return 0; }
        lng action(Rng &rng) const { return rng() % 5 ? rnd(rng, -1000000000, 1000000000) : 0; }
        K key(lng f) const { return f; }
        K map(lng f, K g) const { return f + g; }
    };
    template<typename Act>
    struct DualModSpec {
        using A = Act;
        using K = lng;
        A act;
        lng mod;
        A mon() const { return act; }
        K e() const { return 0; }
        lng action(Rng &rng) const { return rnd(rng, 0, mod - 1); }
        K key(lng f) const { return f; }
        K map(lng f, K g) const { return (f + g) % mod; }
    };

    template<bool COMM, template<typename> typename Oracle, typename Spec>
    void dualHistory(Rng &rng, const Spec &sp, lng n, int steps, const string &name) {
        using Tree = PersistentDualSegmentTree<typename Spec::A, COMM>;
        string base = name + " dual COMMUTATIVE=" + show(COMM) + " n=" + show(n) + " seed=" + show(seed);
        context = base;
        Tree t(n, sp.mon());
        Oracle<Spec> o(sp, n, sp.e());
        int h = int(std::bit_width(ulng(n))) + 1;
        checkEqual(t.nodeCount(), 0, "initial nodeCount");
        checkEqual(t.versionCount(), 1, "initial versionCount");
        if (rng() % 2) {
            t.reserve(pick(rng, 0, 4 * steps * h));
            checkEqual(t.nodeCount(), 0, "reserve keeps nodeCount");}
        Points pts{rng, n};
        auto verify = [&](int v, bool heavy, const string &at) {
            if (n && heavy && n <= 64) {
                auto all = t.toVector(v);
                checkEqual(lng(all.size()), n, [&] { return at + " toVector size"; });
                for (lng i = 0; i < n; ++i) {
                    checkEqual(sp.key(t.get(v, i)), o.get(v, i), [&] { return at + " get(" + show(v) + "," + show(i) + ")"; });
                    checkEqual(sp.key(all[i]), o.get(v, i), [&] { return at + " toVector(" + show(v) + ")[" + show(i) + "]"; });}
                return;}
            for (int q = 0; n && q < (heavy ? 8 : 3); ++q) {
                lng i = pts(n - 1);
                checkEqual(sp.key(t.get(v, i)), o.get(v, i), [&] { return at + " get(" + show(v) + "," + show(i) + ")"; });}};
        auto run = [&](int q, const string &phase) {
            for (int step = 0; step < q; ++step) {
                int vc = t.versionCount(), v = rng() % 2 ? vc - 1 : pick(rng, 0, vc - 1), before = t.nodeCount();
                string at = phase + " step=" + show(step);
                if (rng() % 4 == 0) { verify(v, false, at + " query"); continue; }
                auto [l, r] = pts.range();
                auto f = sp.action(rng);
                string what = "apply(" + show(v) + "," + show(l) + "," + show(r) + ")";
                context = base + " last=" + what;
                checkEqual(t.apply(v, l, r, f), vc, [&] { return at + " " + what + " id"; });
                o.apply(v, l, r, f);
                checkEqual(t.versionCount(), vc + 1, [&] { return at + " versionCount"; });
                checkEqual(t.nodeCount() - before <= 4 * h, true, [&] { return at + " " + what + " new nodes " + show(t.nodeCount() - before); });
                verify(vc, true, at + " " + what);
                verify(pick(rng, 0, vc - 1), false, at + " older");}
            context = base;
            for (int k = 0; k < t.versionCount(); ++k) { verify(k, true, phase + " final"); }};
        run(steps, "first");
        size_t cap = t.t.capacity();
        t.reset();
        o.reset();
        context = base + " after reset";
        checkEqual(t.nodeCount(), 0, "reset nodeCount");
        checkEqual(t.versionCount(), 1, "reset versionCount");
        checkEqual(t.t.capacity() >= cap, true, "reset keeps the pool capacity");
        verify(0, true, "after reset identity");
        run(steps / 2, "after reset");}

    void dualTests(Rng &rng) {
        vector<int> ns{0, 1, 2, 3, 5, 8, 13};
        if (mode != "quick") { ns = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 31, 33, 64, 100, 1000}; }
        if (mode == "stress") {
            for (int k = 0; k < 8; ++k) { ns.push_back(pick(rng, 1, 2000)); }}
        int steps = scale(40, 200, 500);
        for (int n : ns) {
            lng mod = array<lng, 3>{2, 97, 1000000007}[rng() % 3];
            auto add = [mod](lng x, lng y) { return (x + y) % mod; };
            MonoidAction act{Monoid{lng(0), add}};
            dualHistory<false, VecOracle>(rng, DualAffineSpec{}, n, steps, "RangeAffineRangeSum<mint>");
            dualHistory<false, VecOracle>(rng, DualNoEqSpec{}, n, steps, "AffineNoEq (F without ==)");
            dualHistory<false, VecOracle>(rng, DualHashSpec{mod}, n, steps, "stateful HashAffine");
            dualHistory<true, VecOracle>(rng, DualAddSpec{}, n, steps, "RangeAddRangeSum<lng>");
            dualHistory<false, VecOracle>(rng, DualAddSpec{}, n, steps, "RangeAddRangeSum<lng>");
            dualHistory<true, VecOracle>(rng, DualModSpec<decltype(act)>{act, mod}, n, steps, "MonoidAction<Monoid<lambda>>");}
        for (lng n : {lng(INT_MAX), (lng(1) << 30) + 1, INF, (lng(1) << 62) + 3}) {
            dualHistory<false, PieceOracle>(rng, DualAffineSpec{}, n, steps, "large RangeAffineRangeSum<mint>");
            dualHistory<false, PieceOracle>(rng, DualNoEqSpec{}, n, steps, "large AffineNoEq");
            dualHistory<true, PieceOracle>(rng, DualAddSpec{}, n, steps, "large RangeAddRangeSum<lng>");
            dualHistory<false, PieceOracle>(rng, DualHashSpec{1000000007}, n, steps, "large stateful HashAffine");}
        // operator== on lng lets apply(id()) reuse a subtree: [0, 1) of 4 tags the root's left path only (3 nodes, 5 without
        // the shortcut), and the identity over the whole range shares the root.
        using AM = RangeAddRangeMin<lng>;
        PersistentDualSegmentTree<AM> d(4);
        int v = d.apply(0, 0, 1, 7); checkEqual(d.nodeCount(), 3, "dual apply [0, 1) of 4 nodes");
        int w = d.apply(v, 0, 4, AM::id()); checkEqual(d.nodeCount(), 3, "dual identity apply on the whole range allocates nothing");
        checkEqual(d.toVector(w), vector<lng>({7, 0, 0, 0}), "dual identity apply keeps values");
        std::cout << "PASS PersistentDualSegmentTree (" << ns.size() << " sizes + n up to 2^63 - 1, " << steps << " steps)\n";}

    template<typename T, typename W>
    void valueTree(Rng &rng, const vector<T> &a, const vector<W> &w, const vector<T> &extra, int queries, const string &name) {
        int n = int(a.size());
        context = name + " n=" + show(n) + " weighted=" + show(!w.empty()) + " seed=" + show(seed);
        PersistentValueTree<T, W> t(a, w);
        vector<T> probes = extra;
        for (const T &x : a) { probes.push_back(x); }
        auto query = [&](int l, int r, bool all) {
            string at = "l=" + show(l) + " r=" + show(r);
            int len = r - l;
            vector<int> ord(len);
            iota(ord.begin(), ord.end(), l);
            sort(ord.begin(), ord.end(), [&](int i, int j) { return a[i] < a[j] || (!(a[j] < a[i]) && i < j); });
            for (int k = 0; k < len; ++k) {
                if (all || rng() % ulng(len) < 2) { checkEqual(t.rangeKth(l, r, k), a[ord[k]], [&] { return at + " rangeKth(" + show(k) + ")"; }); }
                if (all || rng() % ulng(len) < 2) { checkEqual(t.kthMax(l, r, k), a[ord[len - 1 - k]], [&] { return at + " kthMax(" + show(k) + ")"; }); }}
            if (!w.empty()) {
                W sum = W();
                for (int k = 0; k <= len; ++k) {
                    if (all || k == len || rng() % ulng(len) < 2) { checkEqual(t.kthSum(l, r, k), sum, [&] { return at + " kthSum(" + show(k) + ")"; }); }
                    if (k < len) { sum += w[ord[k]]; }}}
            for (int q = 0; q < (all ? 8 : 3); ++q) {
                const T &x = probes[rng() % probes.size()], &y = probes[rng() % probes.size()], &sentinel = probes[rng() % probes.size()];
                int eq = 0, in = 0, less = 0, le = -1, ge = -1;
                W below = W();
                for (int i = l; i < r; ++i) {
                    eq += !(a[i] < x) && !(x < a[i]);
                    less += a[i] < x;
                    if (a[i] < x && !w.empty()) { below += w[i]; }
                    in += !(a[i] < x) && a[i] < y;
                    if (!(x < a[i]) && (le < 0 || !(a[i] < a[le]))) { le = i; }
                    if (!(a[i] < x) && (ge < 0 || a[i] < a[ge])) { ge = i; }}
                string q2 = at + " x=" + show(x);
                checkEqual(t.countEqual(l, r, x), eq, [&] { return q2 + " countEqual"; });
                checkEqual(t.countLess(l, r, x), less, [&] { return q2 + " countLess"; });
                if (!w.empty() || n == 0) { checkEqual(t.sumLess(l, r, x), below, [&] { return q2 + " sumLess"; }); }
                checkEqual(t.countRange(l, r, x, y), x < y ? in : 0, [&] { return q2 + " countRange to " + show(y); });
                T res = sentinel;
                checkEqual(t.maxLeq(l, r, x, res), le >= 0, [&] { return q2 + " maxLeq found"; });
                checkEqual(res, le >= 0 ? a[le] : sentinel, [&] { return q2 + " maxLeq value (untouched when absent)"; });
                res = sentinel;
                checkEqual(t.minGeq(l, r, x, res), ge >= 0, [&] { return q2 + " minGeq found"; });
                checkEqual(res, ge >= 0 ? a[ge] : sentinel, [&] { return q2 + " minGeq value (untouched when absent)"; });}};
        if (n <= 24) {
            for (int l = 0; l <= n; ++l) {
                for (int r = l; r <= n; ++r) { query(l, r, true); }}
            return;}
        query(0, n, false);
        for (int q = 0; q < queries; ++q) {
            int l = pick(rng, 0, n), r = pick(rng, 0, n);
            if (l > r) { swap(l, r); }
            query(l, r, false);}}

    void valueTests(Rng &rng) {
        vector<lng> extremes{NEG, NEG + 1, -1, 0, 1, INF - 1, INF};
        vector<int> ns{0, 1, 2, 5, 13};
        if (mode != "quick") { ns = {0, 1, 2, 3, 4, 5, 7, 8, 13, 16, 24}; }
        int medium = scale(300, 4000, 20000), queries = scale(30, 200, 300);
        auto lngs = [&](int n, int kind) {
            vector<lng> a(n);
            for (lng &x : a) { x = kind == 0 ? rnd(rng, -3, 3) : kind == 1 ? lng(rng()) : extremes[rng() % extremes.size()]; }
            return a;};
        auto weights = [&](int n) {
            vector<lng> w(n);
            for (lng &x : w) { x = rnd(rng, -1000000000000, 1000000000000); }
            return w;};
        for (int n : ns) {
            for (int kind = 0; kind < 3; ++kind) {
                auto a = lngs(n, kind);
                valueTree(rng, a, weights(n), extremes, 0, "PersistentValueTree<lng> kind=" + show(kind));
                valueTree(rng, a, vector<lng>{}, extremes, 0, "PersistentValueTree<lng> unweighted kind=" + show(kind));}
            vector<string> s(n);
            for (string &x : s) { x = string(size_t(rnd(rng, 0, 3)), 'a'); for (char &ch : x) { ch = char('a' + rng() % 2); }}
            valueTree(rng, s, weights(n), vector<string>{"", "a", "ab", "b", "zz"}, 0, "PersistentValueTree<string>");
            vector<pair<int, int>> p(n);
            vector<int> pw(n);
            for (int i = 0; i < n; ++i) { p[i] = {pick(rng, -2, 2), pick(rng, -2, 2)}; pw[i] = pick(rng, -1000, 1000); }
            valueTree(rng, p, pw, vector<pair<int, int>>{{INT_MIN, INT_MIN}, {0, 0}, {INT_MAX, INT_MAX}}, 0, "PersistentValueTree<pair<int,int>,int>");
            valueTree(rng, p, vector<int>{}, vector<pair<int, int>>{{0, 0}}, 0, "PersistentValueTree<pair<int,int>,int> unweighted");
            vector<Loose> o(n);
            for (int i = 0; i < n; ++i) { o[i] = {pick(rng, -2, 2), i}; }
            valueTree(rng, o, weights(n), vector<Loose>{{-3, -1}, {0, -1}, {3, -1}}, 0, "PersistentValueTree<key-only order>");}
        context = "PersistentValueTree n=0";
        PersistentValueTree<lng> z;
        lng res = 7;
        checkEqual(z.kthSum(0, 0, 0), lng(0), "unweighted n=0 kthSum");
        checkEqual(z.sumLess(0, 0, INF), lng(0), "unweighted n=0 sumLess");
        checkEqual(z.countLess(0, 0, INF), 0, "n=0 countLess");
        checkEqual(z.maxLeq(0, 0, 0, res) || z.minGeq(0, 0, 0, res) || res != 7, false, "n=0 searches report absence");
        for (int kind = 0; kind < 3; ++kind) { valueTree(rng, lngs(medium, kind), weights(medium), extremes, queries, "PersistentValueTree<lng> medium kind=" + show(kind)); }
        std::cout << "PASS PersistentValueTree (" << ns.size() << " exhaustive sizes, n=" << medium << " with " << queries << " ranges)\n";}

    template<typename T>
    void distinctCount(Rng &rng, const vector<T> &a, int queries, const string &name) {
        int n = int(a.size());
        context = name + " n=" + show(n) + " seed=" + show(seed);
        PersistentDistinctCount<T> t(a);
        if (n <= 48) {
            for (int l = 0; l <= n; ++l) {
                set<T> s;
                for (int r = l; r <= n; ++r) {
                    checkEqual(t.countDistinct(l, r), int(s.size()), [&] { return "countDistinct(" + show(l) + "," + show(r) + ")"; });
                    if (r < n) { s.insert(a[r]); }}}
            return;}
        for (int q = 0; q < queries; ++q) {
            int l = pick(rng, 0, n), r = pick(rng, 0, n);
            if (l > r) { swap(l, r); }
            checkEqual(t.countDistinct(l, r), int(set<T>(a.begin() + l, a.begin() + r).size()), [&] { return "countDistinct(" + show(l) + "," + show(r) + ")"; });}}

    void distinctTests(Rng &rng) {
        vector<int> ns{0, 1, 2, 3, 5, 8, 16, 48};
        int medium = scale(500, 5000, 10000), queries = scale(30, 200, 300);
        ns.push_back(medium);
        for (int n : ns) {
            for (int kind = 0; kind < 5; ++kind) {
                vector<lng> a(n);
                lng c = rnd(rng, -9, 9);
                for (int i = 0; i < n; ++i) { a[i] = kind == 0 ? rnd(rng, 0, 3) : kind == 1 ? c : kind == 2 ? lng(i) : kind == 3 ? array<lng, 3>{NEG, 0, INF}[rng() % 3] : rnd(rng, 0, n); }
                if (kind == 2) { std::shuffle(a.begin(), a.end(), rng); }
                distinctCount(rng, a, queries, "PersistentDistinctCount<lng> kind=" + show(kind));}
            vector<string> s(n);
            for (string &x : s) { x = string(size_t(rnd(rng, 0, 2)), 'a'); for (char &ch : x) { ch = char('a' + rng() % 2); }}
            distinctCount(rng, s, queries, "PersistentDistinctCount<string>");}
        std::cout << "PASS PersistentDistinctCount (all-equal, all-distinct, extremes, strings; n up to " << medium << ")\n";}

    void invalid(const string &name) {
        using A = RangeAddRangeSum<lng>;
        PersistentSegmentTree<A> t(5);
        PersistentDualSegmentTree<A> d(5);
        PersistentValueTree<lng> u({3, 1, 2});
        PersistentValueTree<lng> wv({3, 1, 2}, {1, 1, 1});
        PersistentDistinctCount<lng> c({1, 1, 2});
        auto yes = [](const A::S &) { return true; };
        auto no = [](const A::S &) { return false; };
        A::S x{1, 1};
        lng res = 0;
        if (name == "seg-negative-size") { PersistentSegmentTree<A> z(-1); }
        else if (name == "seg-fill-negative-size") { PersistentSegmentTree<A> z(-1, x); }
        else if (name == "seg-version-high") { (void)t.get(1, 0); }
        else if (name == "seg-version-negative") { (void)t.allProd(-1); }
        else if (name == "seg-get-high") { (void)t.get(0, 5); }
        else if (name == "seg-get-empty") { PersistentSegmentTree<A> z(0); (void)z.get(0, 0); }
        else if (name == "seg-tovector-version") { (void)t.toVector(1); }
        else if (name == "seg-set-negative") { (void)t.set(0, -1, x); }
        else if (name == "seg-set-version") { (void)t.set(2, 0, x); }
        else if (name == "seg-set-high") { (void)t.set(0, 5, x); }
        else if (name == "seg-copy-high") { (void)t.copyRange(0, 0, 0, 6); }
        else if (name == "seg-copy-action-high") { (void)t.copyRange(0, 0, 0, 6, 1); }
        else if (name == "seg-copy-action-version") { (void)t.copyRange(0, 1, 0, 1, 1); }
        else if (name == "seg-split-negative") { (void)t.split(0, -1); }
        else if (name == "seg-apply-reversed") { (void)t.apply(0, 3, 2, 1); }
        else if (name == "seg-apply-high") { (void)t.apply(0, 0, 6, 1); }
        else if (name == "seg-apply-version") { (void)t.apply(1, 0, 1, 1); }
        else if (name == "seg-copy-version") { (void)t.copyRange(0, 1, 0, 1); }
        else if (name == "seg-copy-reversed") { (void)t.copyRange(0, 0, 4, 3); }
        else if (name == "seg-copy-negative") { (void)t.copyRange(0, 0, -1, 3); }
        else if (name == "seg-split-high") { (void)t.split(0, 6); }
        else if (name == "seg-split-version") { (void)t.split(-1, 0); }
        else if (name == "seg-merge-version") { (void)t.merge(0, 1); }
        else if (name == "seg-prod-reversed") { (void)t.prod(0, 3, 2); }
        else if (name == "seg-prod-high") { (void)t.prod(0, 0, 6); }
        else if (name == "seg-max-right-identity") { (void)t.maxRight(0, 0, no); }
        else if (name == "seg-max-right-high") { (void)t.maxRight(0, 6, yes); }
        else if (name == "seg-max-right-version") { (void)t.maxRight(1, 0, yes); }
        else if (name == "seg-min-left-identity") { (void)t.minLeft(0, 5, no); }
        else if (name == "seg-min-left-negative") { (void)t.minLeft(0, -1, yes); }
        else if (name == "seg-min-left-version") { (void)t.minLeft(1, 5, yes); }
        else if (name == "seg-min-left-high") { (void)t.minLeft(0, 6, yes); }
        else if (name == "seg-huge-get-high") { PersistentSegmentTree<A> z(INF); (void)z.get(0, INF); }
        else if (name == "seg-huge-prod-high") { PersistentSegmentTree<A> z(INF - 1, x); (void)z.prod(0, 0, INF); }
        else if (name == "dual-negative-size") { PersistentDualSegmentTree<A> z(-1); }
        else if (name == "dual-get-high") { (void)d.get(0, 5); }
        else if (name == "dual-get-version") { (void)d.get(1, 0); }
        else if (name == "dual-apply-reversed") { (void)d.apply(0, 3, 2, 1); }
        else if (name == "dual-apply-high") { (void)d.apply(0, 0, 6, 1); }
        else if (name == "dual-apply-version") { (void)d.apply(1, 0, 1, 1); }
        else if (name == "dual-tovector-version") { (void)d.toVector(1); }
        else if (name == "dual-huge-get-high") { PersistentDualSegmentTree<A> z(INF); (void)z.get(0, INF); }
        else if (name == "value-weight-size") { PersistentValueTree<lng> z({1, 2, 3}, {1, 2}); }
        else if (name == "value-count-reversed") { (void)u.countEqual(2, 1, 1); }
        else if (name == "value-range-high") { (void)u.countRange(0, 4, 0, 5); }
        else if (name == "value-kth-high") { (void)u.rangeKth(0, 2, 2); }
        else if (name == "value-kth-negative") { (void)u.rangeKth(0, 2, -1); }
        else if (name == "value-kth-empty") { (void)u.rangeKth(1, 1, 0); }
        else if (name == "value-kthsum-unweighted") { (void)u.kthSum(0, 2, 1); }
        else if (name == "value-kthsum-high") { (void)wv.kthSum(0, 2, 3); }
        else if (name == "value-kthsum-negative") { (void)wv.kthSum(0, 2, -1); }
        else if (name == "value-count-negative") { (void)u.countLess(-1, 2, 1); }
        else if (name == "value-kthmax-high") { (void)u.kthMax(0, 2, 2); }
        else if (name == "value-kthmax-negative") { (void)u.kthMax(0, 2, -1); }
        else if (name == "value-sumless-unweighted") { (void)u.sumLess(0, 2, 5); }
        else if (name == "value-sumless-reversed") { (void)wv.sumLess(2, 1, 5); }
        else if (name == "value-maxleq-reversed") { (void)u.maxLeq(2, 1, 1, res); }
        else if (name == "value-mingeq-high") { (void)u.minGeq(0, 4, 1, res); }
        else if (name == "distinct-reversed") { (void)c.countDistinct(2, 1); }
        else if (name == "distinct-high") { (void)c.countDistinct(0, 4); }
        else if (name.starts_with("lite-")) {
            PersistentSegmentTreeLite<lng, std::plus<lng>> z(5, {}, 0);
            auto ok = [](lng) { return true; };
            auto fail = [](lng) { return false; };
            if (name == "lite-negative-size") { PersistentSegmentTreeLite<lng, std::plus<lng>> w(-1, {}, 0); }
            else if (name == "lite-version-high") { (void)z.get(1, 0); }
            else if (name == "lite-version-negative") { (void)z.allProd(-1); }
            else if (name == "lite-get-high") { (void)z.get(0, 5); }
            else if (name == "lite-get-negative") { (void)z.get(0, -1); }
            else if (name == "lite-get-empty") { PersistentSegmentTreeLite<lng, std::plus<lng>> w(vector<lng>{}, {}, 0); (void)w.get(0, 0); }
            else if (name == "lite-set-negative") { (void)z.set(0, -1, 1); }
            else if (name == "lite-set-version") { (void)z.set(2, 0, 1); }
            else if (name == "lite-set-high") { (void)z.set(0, 5, 1); }
            else if (name == "lite-copy-high") { (void)z.copyRange(0, 0, 0, 6); }
            else if (name == "lite-copy-version") { (void)z.copyRange(0, 1, 0, 1); }
            else if (name == "lite-copy-reversed") { (void)z.copyRange(0, 0, 4, 3); }
            else if (name == "lite-copy-negative") { (void)z.copyRange(0, 0, -1, 3); }
            else if (name == "lite-split-negative") { (void)z.split(0, -1); }
            else if (name == "lite-split-high") { (void)z.split(0, 6); }
            else if (name == "lite-split-version") { (void)z.split(-1, 0); }
            else if (name == "lite-merge-version") { (void)z.merge(0, 1); }
            else if (name == "lite-prod-reversed") { (void)z.prod(0, 3, 2); }
            else if (name == "lite-prod-high") { (void)z.prod(0, 0, 6); }
            else if (name == "lite-prod-version") { (void)z.prod(1, 0, 1); }
            else if (name == "lite-prod-negative") { (void)z.prod(0, -1, 2); }
            else if (name == "lite-max-right-identity") { (void)z.maxRight(0, 0, fail); }
            else if (name == "lite-max-right-high") { (void)z.maxRight(0, 6, ok); }
            else if (name == "lite-max-right-version") { (void)z.maxRight(1, 0, ok); }
            else if (name == "lite-max-right-negative") { (void)z.maxRight(0, -1, ok); }
            else if (name == "lite-min-left-identity") { (void)z.minLeft(0, 5, fail); }
            else if (name == "lite-min-left-negative") { (void)z.minLeft(0, -1, ok); }
            else if (name == "lite-min-left-high") { (void)z.minLeft(0, 6, ok); }
            else if (name == "lite-min-left-version") { (void)z.minLeft(1, 5, ok); }
            else if (name == "lite-huge-get-high") { PersistentSegmentTreeLite<lng, std::plus<lng>> w(INF, {}, 0); (void)w.get(0, INF); }
            else { throw std::runtime_error("unknown invalid probe " + name); }}
        else if (name.starts_with("lazy-")) {
            auto add = [](lng f, lng x) { return f + x; };
            PersistentLazySegmentTreeLite<lng, lng> z(5, add, 0, add, add, 0);
            auto ok = [](lng) { return true; };
            auto fail = [](lng) { return false; };
            if (name == "lazy-negative-size") { PersistentLazySegmentTreeLite<lng, lng> w(-1, add, 0, add, add, 0); }
            else if (name == "lazy-version-high") { (void)z.get(1, 0); }
            else if (name == "lazy-version-negative") { (void)z.allProd(-1); }
            else if (name == "lazy-get-high") { (void)z.get(0, 5); }
            else if (name == "lazy-get-negative") { (void)z.get(0, -1); }
            else if (name == "lazy-get-empty") { PersistentLazySegmentTreeLite<lng, lng> w(vector<lng>{}, add, 0, add, add, 0); (void)w.get(0, 0); }
            else if (name == "lazy-set-negative") { (void)z.set(0, -1, 1); }
            else if (name == "lazy-set-version") { (void)z.set(2, 0, 1); }
            else if (name == "lazy-set-high") { (void)z.set(0, 5, 1); }
            else if (name == "lazy-apply-reversed") { (void)z.apply(0, 4, 3, 1); }
            else if (name == "lazy-apply-high") { (void)z.apply(0, 0, 6, 1); }
            else if (name == "lazy-apply-negative") { (void)z.apply(0, -1, 3, 1); }
            else if (name == "lazy-apply-version") { (void)z.apply(1, 0, 1, 1); }
            else if (name == "lazy-copy-high") { (void)z.copyRange(0, 0, 0, 6); }
            else if (name == "lazy-copy-version") { (void)z.copyRange(0, 1, 0, 1); }
            else if (name == "lazy-copy-reversed") { (void)z.copyRange(0, 0, 4, 3); }
            else if (name == "lazy-copy-negative") { (void)z.copyRange(0, 0, -1, 3); }
            else if (name == "lazy-copy-version-v") { (void)z.copyRange(1, 0, 0, 1); }
            else if (name == "lazy-prod-reversed") { (void)z.prod(0, 3, 2); }
            else if (name == "lazy-prod-high") { (void)z.prod(0, 0, 6); }
            else if (name == "lazy-prod-version") { (void)z.prod(1, 0, 1); }
            else if (name == "lazy-prod-negative") { (void)z.prod(0, -1, 2); }
            else if (name == "lazy-max-right-identity") { (void)z.maxRight(0, 0, fail); }
            else if (name == "lazy-max-right-high") { (void)z.maxRight(0, 6, ok); }
            else if (name == "lazy-max-right-version") { (void)z.maxRight(1, 0, ok); }
            else if (name == "lazy-max-right-negative") { (void)z.maxRight(0, -1, ok); }
            else if (name == "lazy-huge-get-high") { PersistentLazySegmentTreeLite<lng, lng> w(INF, add, 0, add, add, 0); (void)w.get(w.apply(0, 1, INF, 1), INF); }
            else { throw std::runtime_error("unknown invalid probe " + name); }}
        else { throw std::runtime_error("unknown invalid probe " + name); }
        throw std::runtime_error("invalid precondition survived " + name);}

    // PersistentSegmentTreeLite through history on the monoids' ops (commutative, noncommutative, stateful, Min with its INF identity),
    // PersistentLazySegmentTreeLite on acted monoids (noncommutative, F without ==, stateful, add), dense and up to n = 2^63 - 1,
    // then the printing of both against the full type's text.
    void lite(Rng &rng) {
        vector<int> ns{0, 1, 2, 3, 5, 8, 13};
        if (mode != "quick") { ns = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 31, 32, 33, 64, 100}; }
        int steps = scale(30, 100, 200), round = 0;
        auto hash = [&]() {
            lng mod = array<lng, 4>{2, 97, 998244353, 1000000007}[round++ % 4];
            return HashSpec{mod, rnd(rng, 1, mod - 1)};};
        auto all = [&](int n, int q, const string &tag) {
            for (int init : {0, 2}) {
                history<false, VecOracle, 1>(rng, SumSpec{}, n, init, q, true, tag + "Sum<lng>");
                history<false, VecOracle, 1>(rng, AffSpec{}, n, init, q, true, tag + "PairMonoid<AffineComposite<mint>,Sum<lng>>");
                history<false, VecOracle, 1>(rng, hash(), n, init, q, true, tag + "stateful HashAffine");
                history<false, VecOracle, 1>(rng, AddMinSpec{}, n, init, q, true, tag + "RangeAddRangeMin<lng>");}};
        for (int n : ns) { all(n, steps, ""); }
        int medium = scale(200, 1000, 1500);
        all(medium, scale(15, 60, 100), "medium ");
        int large = scale(25, 120, 600);
        for (lng n : {lng(INT_MAX), INF}) {
            history<false, PieceOracle, 1>(rng, SumSpec{}, n, 0, large, true, "large Sum<lng>");
            history<false, PieceOracle, 1>(rng, AffSpec{}, n, 0, large, true, "large PairMonoid<AffineComposite<mint>,Sum<lng>>");
            history<false, PieceOracle, 1>(rng, AddMinSpec{}, n, 0, large, true, "large RangeAddRangeMin<lng>");}
        auto lazy = [&](int n, int q, const string &tag) {
            for (int init : {0, 2}) {
                history<false, VecOracle, 2>(rng, AffineSumSpec{}, n, init, q, false, tag + "RangeAffineRangeSum<mint>");
                history<false, VecOracle, 2>(rng, NoEqSpec{}, n, init, q, false, tag + "AffineNoEq (F without ==)");
                history<false, VecOracle, 2>(rng, hash(), n, init, q, false, tag + "stateful HashAffine");
                history<false, VecOracle, 2>(rng, AddSumSpec{}, n, init, q, false, tag + "RangeAddRangeSum<lng>");
                history<false, VecOracle, 2>(rng, AddMinSpec{}, n, init, q, false, tag + "RangeAddRangeMin<lng>");
                history<false, VecOracle, 2>(rng, AssignSumSpec{}, n, init, q, false, tag + "RangeAssignRangeSum<lng>");}};
        for (int n : ns) { lazy(n, steps, ""); }
        lazy(medium, scale(15, 60, 100), "medium ");
        for (lng n : {lng(INT_MAX), INF}) {
            history<false, PieceOracle, 2>(rng, AffineSumSpec{}, n, 0, large, false, "large RangeAffineRangeSum<mint>");
            history<false, PieceOracle, 2>(rng, NoEqSpec{}, n, 0, large, false, "large AffineNoEq");
            history<false, PieceOracle, 2>(rng, AddSumSpec{}, n, 0, large, false, "large RangeAddRangeSum<lng>");
            history<false, PieceOracle, 2>(rng, AddMinSpec{}, n, 0, large, false, "large RangeAddRangeMin<lng>");}
        identityApply<2>(rng);
        for (lng n : {lng(1), lng(5), lng(64), lng(INT_MAX), INF}) {
            nullNodes<false, 2>(rng, AffineSumSpec{}, n, "RangeAffineRangeSum<mint>");
            nullNodes<false, 2>(rng, NoEqSpec{}, n, "AffineNoEq");
            nullNodes<false, 2>(rng, hash(), n, "stateful HashAffine");
            nullNodes<false, 2>(rng, AddSumSpec{}, n, "RangeAddRangeSum<lng>");
            nullNodes<false, 2>(rng, AddMinSpec{}, n, "RangeAddRangeMin<lng>");}
        // Arguments read from the node pool itself: a mutator copies the value or action before a node it makes can move the pool.
        context = "arguments inside the pool";
        auto inPool = [&](auto &z, auto &y, auto mutate) {
            for (lng i = 0; i < 4; ++i) {
                z.t.shrink_to_fit();
                int v = mutate(z, i, true), w = mutate(y, i, false);
                for (lng j = 0; j < 4; ++j) { checkEqual(z.get(v, j).sum, y.get(w, j).sum, [&] { return "pool argument i=" + show(i) + " j=" + show(j); }); }}};
        {
            using A = AffineNoEq;
            vector<A::S> start{{1, 1}, {2, 1}, {3, 1}, {4, 1}};
            auto lazyTree = [&] {
                typename LiteOf<A, 2>::type z(start, {}, A::e(), {}, {}, A::id());
                z.apply(0, 0, 4, A::F{2, 1});
                return z;};
            auto fullTree = [&] {
                PersistentSegmentTree<A> z(start);
                z.apply(0, 0, 4, A::F{2, 1});
                return z;};
            auto set = [](auto &z, lng i, bool pool) { A::S x = z.t[1].x; return pool ? z.set(1, i, z.t[1].x) : z.set(1, i, x); };
            auto apply = [](auto &z, lng i, bool pool) {
                A::F f = z.t[z.roots[1]].f;
                return pool ? z.apply(1, i, i + 1, z.t[z.roots[1]].f) : z.apply(1, i, i + 1, f);};
            auto copy = [](auto &z, lng i, bool pool) {
                A::F f = z.t[z.roots[1]].f;
                return pool ? z.copyRange(0, 1, i, i + 1, z.t[z.roots[1]].f) : z.copyRange(0, 1, i, i + 1, f);};
            auto z1 = lazyTree(), y1 = lazyTree(), z2 = lazyTree(), y2 = lazyTree();
            inPool(z1, y1, set); inPool(z2, y2, apply);
            auto z3 = fullTree(), y3 = fullTree(), z4 = fullTree(), y4 = fullTree(), z5 = fullTree(), y5 = fullTree();
            inPool(z3, y3, set); inPool(z4, y4, apply); inPool(z5, y5, copy);}
        context = "lite printing";
        auto mn = [](lng x, lng y) { return min(x, y); };
        PersistentSegmentTreeLite e(lng(0), mn, INF), t(vector<lng>{5, 5, 5}, mn, INF);
        PersistentSegmentTree<Min<lng>> f(vector<lng>{5, 5, 5});
        t.set(t.set(0, 1, 3), 0, INF);
        f.set(f.set(0, 1, 3), 0, INF);
        checkEqual(viewOf(e), string("0: {}\n"), "lite debugView empty");
        checkEqual(viewOf(e), viewOf(PersistentSegmentTree<Min<lng>>()), "lite debugView empty as the full type");
        checkEqual(viewOf(t), string("0: {5, 5, 5}\n1: {5, 3, 5}\n2: {9223372036854775807, 3, 5}\n"), "lite debugView every version");
        checkEqual(viewOf(t), viewOf(f), "lite debugView as the full type");
        PersistentSegmentTreeLite s(3, std::plus<lng>(), lng(0));
        s.set(0, 2, 7);
        checkEqual(viewOf(s), string("0: {0, 0, 0}\n1: {0, 0, 7}\n"), "lite debugView never-set positions");
        context = "lite empty copyRange";
        lng nodes = lng(s.t.size()); int w = s.copyRange(1, 0, 2, 2);
        checkEqual(lng(s.t.size()), nodes, "lite empty copyRange adds no node"); checkEqual(s.prod(w, 0, 3), lng(7), "lite empty copyRange keeps the version");
#ifdef NDEBUG
        s.copyRange(1, 0, 2, 1); checkEqual(lng(s.t.size()), nodes, "NDEBUG lite reversed copyRange adds no node");
#endif
        context = "lazy lite printing";
        auto addMin = [](lng f, lng x) { return x == INF ? INF : x + f; };
        auto add = [](lng f, lng g) { return f + g; };
        PersistentLazySegmentTreeLite<lng, lng> le(0, mn, INF, addMin, add, 0), lt(vector<lng>{5, 5, 5}, mn, INF, addMin, add, 0);
        PersistentSegmentTree<RangeAddRangeMin<lng>> lf(vector<lng>{5, 5, 5});
        lt.set(lt.apply(0, 0, 2, -2), 2, INF);
        lf.set(lf.apply(0, 0, 2, -2), 2, INF);
        checkEqual(viewOf(le), string("0: {}\n"), "lazy lite debugView empty");
        checkEqual(viewOf(lt), string("0: {5, 5, 5}\n1: {3, 3, 5}\n2: {3, 3, 9223372036854775807}\n"), "lazy lite debugView every version");
        checkEqual(viewOf(lt), viewOf(lf), "lazy lite debugView as the full type");
        context = "lazy lite empty updates";
        nodes = lng(lt.t.size());
        int u = lt.apply(1, 1, 1, 4), x = lt.copyRange(2, 0, 3, 3);
        checkEqual(lng(lt.t.size()), nodes, "lazy lite empty apply and copyRange add no node");
        checkEqual(lt.prod(u, 0, 3), lng(3), "lazy lite empty apply keeps the version");
        checkEqual(lt.prod(x, 2, 3), INF, "lazy lite empty copyRange keeps the version");
#ifdef NDEBUG
        lt.apply(1, 2, 1, 4); lt.copyRange(1, 0, 2, 1);
        checkEqual(lng(lt.t.size()), nodes, "NDEBUG lazy lite reversed apply and copyRange add no node");
        context = "NDEBUG lite index outside [0, n)";
        for (lng i : {lng(-1), lng(3), INF, NEG}) {
            checkEqual(s.get(1, i), lng(0), [&] { return "lite get " + show(i) + " is e"; });
            checkEqual(lt.get(2, i), INF, [&] { return "lazy lite get " + show(i) + " is e"; });
            int y = lt.set(2, i, 0);
            checkEqual(lng(lt.t.size()), nodes, [&] { return "lazy lite set " + show(i) + " adds no node"; });
            for (lng j = 0; j < 3; ++j) {
                checkEqual(lt.get(y, j), lt.get(2, j), [&] { return "lazy lite set " + show(i) + " keeps the values"; });}}
#endif
        std::cout << "PASS lite PersistentSegmentTreeLite and PersistentLazySegmentTreeLite (" << ns.size() << " small sizes, n=" << medium
                  << ", n up to 2^63 - 1; " << steps << " steps), printing\n";}

    void printing() {
        context = "printing";
        PersistentSegmentTree<Sum<lng>> e;
        checkEqual(printOf(e), string(""), "<< empty");
        checkEqual(viewOf(e), string("0: {}\n"), "debugView empty");
        PersistentSegmentTree<RangeAddRangeMin<lng>> t(3, 5);
        int v = t.apply(0, 1, 3, -2);
        t.set(v, 0, INF);
        checkEqual(printOf(t), string("9223372036854775807 3 3"), "<< newest version");
        checkEqual(viewOf(t), string("0: {5, 5, 5}\n1: {5, 3, 3}\n2: {9223372036854775807, 3, 3}\n"), "debugView every version");
        PersistentDualSegmentTree<RangeAddRangeMin<lng>> d(4);
        d.apply(d.apply(0, 0, 2, 7), 1, 4, -1);
        checkEqual(printOf(d), string("7 6 -1 -1"), "dual <<");
        checkEqual(viewOf(d), string("0: {0, 0, 0, 0}\n1: {7, 7, 0, 0}\n2: {7, 6, -1, -1}\n"), "dual debugView");
        checkEqual(printOf(PersistentDualSegmentTree<RangeAddRangeMin<lng>>()), string(""), "dual << empty");
        checkEqual(viewOf(PersistentDualSegmentTree<RangeAddRangeMin<lng>>()), string("0: {}\n"), "dual debugView empty");
        PersistentValueTree<lng> u({3, 1, 3, 2}), uw({3, 1, 2}, {10, 20, 30});
        checkEqual(printOf(u), string("3 1 3 2"), "value tree <<");
        checkEqual(viewOf(u), string("{3, 1, 3, 2}\n"), "value tree debugView");
        checkEqual(viewOf(uw), string("a: {3, 1, 2}\nw: {10, 20, 30}\n"), "weighted value tree debugView");
        checkEqual(printOf(PersistentValueTree<string>()), string(""), "value tree << empty");
        checkEqual(viewOf(PersistentValueTree<string>()), string("{}\n"), "value tree debugView empty");
        checkEqual(viewOf(PersistentValueTree<string>({"b", "a"})), string("{b, a}\n"), "string value tree debugView");
        PersistentDistinctCount<lng> c({4, 2, 4, 4});
        checkEqual(printOf(c), string("-1 -1 0 2"), "distinct count <<");
        checkEqual(viewOf(c), string("{-1, -1, 0, 2}\n"), "distinct count debugView");
        checkEqual(printOf(PersistentDistinctCount<lng>()), string(""), "distinct count << empty");
        checkEqual(viewOf(PersistentDistinctCount<lng>()), string("{}\n"), "distinct count debugView empty");
        std::cout << "PASS persistentsegmenttree printing\n";}
} // namespace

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
        std::cout << "persistentsegmenttree seed=" << seed << " mode=" << mode << '\n';
        if (!probe.empty()) { invalid(probe); }
        Rng rng(seed);
        selfCheck();
        segmentTests(rng);
        dualTests(rng);
        valueTests(rng);
        distinctTests(rng);
        printing();
        lite(rng);
        std::cout << "PASS persistentsegmenttree checks=" << checks << '\n'; return 0;} catch (const std::exception &e) {
        std::cerr << "FAIL persistentsegmenttree seed=" << seed << " mode=" << mode << " " << e.what() << '\n'; return 1;}}
