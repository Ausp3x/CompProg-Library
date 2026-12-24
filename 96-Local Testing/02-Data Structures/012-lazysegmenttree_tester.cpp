#include "../../02-Data Structures/012-lazysegmenttree.hpp"
#include "../../02-Data Structures/012-lazysegmenttree_lite.hpp"
#include "../../01-Core/07-modint.hpp"
#include "../../01-Core/08-modintmini.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20261008;
    string mode = "full", context;
    lng checks = 0;
    constexpr lng P = 998244353;
    using Rng = std::mt19937_64;
    lng rnd(Rng &rng, lng lo, lng hi) { return lo + lng(rng() % ulng(hi - lo + 1)); }
    template<typename T> string show(const T &x) { std::ostringstream s; s << x; return s.str(); }
    template<typename T, typename U> string show(const pair<T, U> &p) { return "(" + show(p.first) + "," + show(p.second) + ")"; }
    template<typename... T> string show(const tuple<T...> &t) {
        string s = "(";
        std::apply([&](const auto &...x) { int k = 0; ((s += (k++ ? "," : "") + show(x)), ...); }, t);
        return s + ")";}
    // op is the operation's text, or a function that makes it on a failure.
    template<typename T, typename U, typename Op> void checkEqual(const T &got, const U &want, const Op &op) {
        ++checks;
        if (!(got == want)) {
            string text;
            if constexpr (requires { op(); }) { text = op(); }
            else { text = op; }
            throw std::runtime_error(context + " operation=" + text + " expected=" + show(want) + " actual=" + show(got));}}
    lng mulmod(lng a, lng b) { return lng(lll(a) * b % P); }

    // Each lazy-tree test function below takes Mk, which builds one of the four types from an acted monoid object:
    // full = with combine, fold, foldRight, minLeft and <<; undo = with snapshot and rollback; searches = with maxRight.
    template<bool UNDO> struct AsFull {
        static constexpr bool full = true, undo = UNDO, searches = true;
        static inline const string pre = UNDO ? "rollback " : "";
        template<typename A> using Tree = std::conditional_t<UNDO, RollbackLazySegmentTree<A>, LazySegmentTree<A>>;
        template<typename A> static auto make(const vector<typename A::S> &v, A m = {}) { return Tree<A>(v, std::move(m)); }
    };
    struct LazyLite {
        static constexpr bool undo = false, searches = true;
        static inline const string name = "lite ";
        template<typename... X> using Tree = LazySegmentTreeLite<X...>;
        static auto deduced(const auto &...x) { return LazySegmentTreeLite(x...); }
    };
    struct RollbackLite {
        static constexpr bool undo = true, searches = false;
        static inline const string name = "rollback-lite ";
        template<typename... X> using Tree = RollbackLazySegmentTreeLite<X...>;
        static auto deduced(const auto &...x) { return RollbackLazySegmentTreeLite(x...); }
    };
    // POINTERS: captureless lambdas passed to the default function-pointer template arguments, for stateless monoids;
    // otherwise every template argument is deduced from capturing lambdas.
    template<typename K, bool POINTERS = false> struct AsLite {
        static constexpr bool full = false, undo = K::undo, searches = K::searches;
        static inline const string pre = K::name + (POINTERS ? "(function pointers) " : "");
        template<typename A> static auto make(const vector<typename A::S> &v, A m = {}) {
            using S = typename A::S;
            using F = typename A::F;
            if constexpr (POINTERS) {
                return typename K::template Tree<S, F>(v, [](S x, S y) { return A::op(x, y); }, A::e(),
                    [](F f, S x) { return A::mapping(f, x); }, [](F f, F g) { return A::composition(f, g); }, A::id());}
            else {
                auto op = [m](const S &x, const S &y) { return m.op(x, y); };
                auto mapping = [m](const F &f, const S &x) { return m.mapping(f, x); };
                auto composition = [m](const F &f, const F &g) { return m.composition(f, g); };
                return K::deduced(v, op, m.e(), mapping, composition, F(m.id()));}}
    };
    // Runs g on a state equal to t that t does not keep: a copy, or t itself rolled back afterwards.
    template<typename Mk, typename T, typename G> void scratch(T &t, G g) {
        if constexpr (Mk::undo) {
            int s = t.snapshot();
            g(t);
            t.rollback(s);}
        else { T u = t; g(u); }}

    // Acted specs: draw(rng, a, l, r) applies the action's meaning to a[l, r) and returns the preset's encoding of it;
    // mix(rng, v) replaces v by v combined with a random element and returns that element, one that keeps the length 1.
    struct AddSum {
        using A = RangeAddRangeSum<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -5, 5); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { lng x = rnd(rng, -3, 3); for (int i = l; i < r; ++i) { a[i] += x; } return A::add(x); }
        static A::S leaf(int, V v) { return A::leaf(v); }
        static auto key(const A::S &s) { return tuple(s.sum, s.len); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s += a[i]; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
        using X = lng;
        static X seedX(Rng &rng) { return rnd(rng, -9, 9); }
        static X right(X x, const A::S &s) { return x + s.sum; }
        static X left(const A::S &s, X x) { return s.sum + x; }
        static X slow(const vector<V> &a, int l, int r, X x, bool) { for (int i = l; i < r; ++i) { x += a[i]; } return x; }
        static X keyX(X x) { return x; }
        static A::S mix(Rng &rng, V &v) { lng x = value(rng); v += x; return {x, 0}; }
    };
    struct AddMin {
        using A = RangeAddRangeMin<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return AddSum::draw(rng, a, l, r); }
        static A::S leaf(int, V v) { return v; }
        static lng key(lng s) { return s; }
        static lng expect(const vector<V> &a, int l, int r) { return slow(a, l, r, LLONG_MAX, true); }
        static bool ok(lng k, lng t) { return k >= t - 9; }
        using X = lng;
        static X seedX(Rng &rng) { return rnd(rng, -9, 9); }
        static X right(X x, lng s) { return min(x, s); }
        static X left(lng s, X x) { return min(s, x); }
        static X slow(const vector<V> &a, int l, int r, X x, bool) { for (int i = l; i < r; ++i) { x = min(x, a[i]); } return x; }
        static X keyX(X x) { return x; }
        static A::S mix(Rng &rng, V &v) { lng x = value(rng); v = min(v, x); return x; }
    };
    // Bits under range flips: F = bool, so the pending actions sit in a vector<bool>.
    struct FlipInversion {
        using A = RangeFlipRangeInversion; using V = lng;
        static V value(Rng &rng) { return rnd(rng, 0, 1); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            bool f = rng() % 4 != 0;
            for (int i = l; i < r; ++i) { a[i] ^= lng(f); }
            return f;}
        static A::S leaf(int, V v) { return A::leaf(v == 1); }
        static auto key(const A::S &s) { return tuple(s.zero, s.one, s.inv); }
        static auto expect(const vector<V> &a, int l, int r) {
            lng one = 0, inv = 0;
            for (int i = l; i < r; ++i) { if (a[i]) { ++one; } else { inv += one; }}
            return tuple(lng(r - l) - one, one, inv);}
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
        static A::S mix(Rng &, V &) { return A::e(); }
    };
    tuple<lng, lng, lng> composite(const vector<pair<lng, lng>> &a, int l, int r) {
        lng ca = 1, cb = 0;
        for (int k = 0; k < r - l; ++k) {
            auto [x, y] = a[l + k];
            ca = mulmod(x, ca); cb = (mulmod(x, cb) + y) % P;}
        return tuple(ca, cb, lng(r - l));}
    template<typename A, typename R>
    typename A::F drawComposite(Rng &rng, vector<pair<lng, lng>> &a, int l, int r) {
        if (rng() % 4 == 0) { return A::id(); }
        lng x = rnd(rng, 0, P - 1), y = rnd(rng, 0, P - 1);
        for (int i = l; i < r; ++i) { a[i] = {x, y}; }
        return A::assign(R(x), R(y));}
    template<typename R> struct AssignCompositeOf {
        using A = RangeAssignRangeComposite<R>; using V = pair<lng, lng>;
        static V value(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) { return drawComposite<A, R>(rng, a, l, r); }
        static A::S leaf(int, V v) { return A::leaf(R(v.first), R(v.second)); }
        static auto key(const A::S &s) { return tuple(lng(s.a.val()), lng(s.b.val()), s.len); }
        static auto expect(const vector<V> &a, int l, int r) { return composite(a, l, r); }
        static bool ok(const auto &k, lng t) { return std::get<2>(k) <= t; }
        using X = A::S;
        static X seedX(Rng &rng) { return leaf(0, value(rng)); }
        static X right(const X &x, const A::S &s) { return A::op(x, s); }
        static X left(const A::S &s, const X &x) { return A::op(s, x); }
        static auto slow(const vector<V> &a, int l, int r, const X &x, bool fromLeft) {
            vector<V> b(a.begin() + l, a.begin() + r);
            b.insert(fromLeft ? b.begin() : b.end(), V(x.a.val(), x.b.val()));
            return composite(b, 0, int(b.size()));}
        static auto keyX(const X &x) { return key(x); }
        static A::S mix(Rng &rng, V &v) {
            V x = value(rng);
            auto [ca, cb, len] = composite({v, x}, 0, 2);
            v = {ca, cb};
            return {R(x.first), R(x.second), 0};}
    };
    using AssignComposite = AssignCompositeOf<mint>;
    struct SumMinMaxIndex {
        using A = RangeAffineRangeSumMinMaxIndex<lng>; using V = lng;
        static V value(Rng &rng) { return rnd(rng, -4, 4); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, -1, 1), y = rnd(rng, -3, 3);
            for (int i = l; i < r; ++i) { a[i] = x * a[i] + y; }
            return A::affine(x, y);}
        static A::S leaf(int i, V v) { return A::leaf(i, v); }
        static auto key(const A::S &s) { return s.len ? tuple(s.sum, s.mx, s.mn, s.len, s.mxi, s.mni) : tuple(lng(0), lng(0), lng(0), lng(0), lng(-1), lng(-1)); }
        static auto expect(const vector<V> &a, int l, int r) {
            if (l == r) { return tuple(lng(0), lng(0), lng(0), lng(0), lng(-1), lng(-1)); }
            lng s = 0, mx = a[l], mn = a[l], mxi = l, mni = l;
            for (int i = l; i < r; ++i) {
                s += a[i];
                if (a[i] > mx) { mx = a[i]; mxi = i; }
                if (a[i] < mn) { mn = a[i]; mni = i; }}
            return tuple(s, mx, mn, lng(r - l), mxi, mni);}
        static bool ok(const auto &k, lng t) { return std::get<3>(k) == 0 || (std::get<2>(k) >= t && std::get<1>(k) <= t + 6); }
        static A::S mix(Rng &, V &) { return A::e(); }
    };
    // Runtime state in the tree: affine sums modulo a modulus chosen by the seed.
    lng runtimeMod = 1000000007;
    struct ModAffine {
        lng mod;
        struct S { lng sum, len; };
        struct F { lng a, b; };
        S op(const S &x, const S &y) const { return {(x.sum + y.sum) % mod, x.len + y.len}; }
        S e() const { return {0, 0}; }
        S mapping(const F &f, const S &x) const { return {lng((lll(f.a) * x.sum + lll(f.b) * x.len) % mod), x.len}; }
        F composition(const F &f, const F &g) const { return {lng(lll(f.a) * g.a % mod), lng((lll(f.a) * g.b + f.b) % mod)}; }
        F id() const { return {1, 0}; }
    };
    struct StatefulAffine {
        using A = ModAffine; using V = lng;
        static A make() { return {runtimeMod}; }
        static V value(Rng &rng) { return rnd(rng, 0, runtimeMod - 1); }
        static A::F draw(Rng &rng, vector<V> &a, int l, int r) {
            lng x = rnd(rng, 0, runtimeMod - 1), y = rnd(rng, 0, runtimeMod - 1);
            for (int i = l; i < r; ++i) { a[i] = lng((lll(x) * a[i] + y) % runtimeMod); }
            return {x, y};}
        static A::S leaf(int, V v) { return {v, 1}; }
        static auto key(const A::S &s) { return tuple(s.sum, s.len); }
        static auto expect(const vector<V> &a, int l, int r) { lng s = 0; for (int i = l; i < r; ++i) { s = (s + a[i]) % runtimeMod; } return tuple(s, lng(r - l)); }
        static bool ok(const auto &k, lng t) { return std::get<1>(k) <= t; }
        static A::S mix(Rng &rng, V &v) { lng x = value(rng); v = (v + x) % runtimeMod; return {x, 0}; }
    };
    // Specs with X check fold and foldRight, each on a scratch state so it relies on no earlier push; right and left act on X,
    // slow folds a[l, r) directly.
    template<typename C, typename Mk, typename T>
    void checkFolds(Rng &rng, T &t, const vector<typename C::V> &a, int l, int r, const string &when) {
        if constexpr (Mk::full && requires { typename C::X; }) {
            using S = typename C::A::S;
            using X = typename C::X;
            int calls = 0;
            auto right = [&](X u, const S &s) { ++calls; return C::right(u, s); };
            auto left = [&](const S &s, X u) { ++calls; return C::left(s, u); };
            X x = C::seedX(rng);
            auto at = [&](const string &op) { return [&, op] { return when + op + "(" + show(l) + "," + show(r) + ")"; }; };
            scratch<Mk>(t, [&](T &u) { checkEqual(C::keyX(u.fold(l, r, x, right)), C::slow(a, l, r, x, true), at(" fold")); });
            checkEqual(calls <= 2 * (t.lg + 1), true, at(" fold act calls"));
            calls = 0;
            scratch<Mk>(t, [&](T &u) { checkEqual(C::keyX(u.foldRight(l, r, x, left)), C::slow(a, l, r, x, false), at(" foldRight")); });
            checkEqual(calls <= 2 * (t.lg + 1), true, at(" foldRight act calls"));}}
    template<typename C>
    typename C::A makeMonoid() {
        if constexpr (requires { C::make(); }) { return C::make(); }
        else { return typename C::A{}; }}

    // What a hook draws, typed: a node's depth, label and value x, and the tag on the line below it. F: the tag's type.
    template<typename X, typename F = X> struct Drawn {
        struct Node { int dep; string label; X x; std::optional<F> tag; };
        vector<Node> nodes;
        void edge(int, int) {}
        template<typename T> void node(int dep, const string &label, const T &v) {
            if (label != "tag") {
                if constexpr (std::is_same_v<T, X>) { nodes.push_back({dep, label, v, {}}); return; }}
            else if constexpr (std::is_same_v<T, F>) {
                checkEqual(!nodes.empty() && !nodes.back().tag && dep == nodes.back().dep + 1, true, "a tag line below its node");
                nodes.back().tag = v; return;}
            throw std::runtime_error(context + " drawn value of another type at " + label);}
    };
    template<typename X, typename F = X> auto drawnNodes(const auto &t) { Drawn<X, F> out; debugView(t, out); return out.nodes; }
    // Checks the depths and labels of the nodes over [l, l + w) and below, by halving, padding past n left out and ends cut to n.
    // f(node, l, w, above) checks a node and returns what its children get as above. i = the next node; R: the one after them.
    size_t checkRanges(const auto &nodes, size_t i, int n, int dep, int l, int w, const auto &above, const auto &f) {
        if (l >= n) { return i; }
        checkEqual(i < nodes.size(), true, "nodes drawn");
        const auto &u = nodes[i];
        checkEqual(tuple(u.dep, u.label), tuple(dep, "[" + show(l) + ", " + show(min(l + w, n)) + ")"), "drawn node " + show(i));
        auto next = f(u, l, w, above);
        if (w == 1) { checkEqual(u.tag.has_value(), false, "a leaf has no tag"); return i + 1; }
        i = checkRanges(nodes, i + 1, n, dep + 1, l, w / 2, next, f);
        return checkRanges(nodes, i, n, dep + 1, l + w / 2, w / 2, next, f);}
    // Each node of a lazy tree holds the product of its range once the tags above it act, the nearest first.
    template<typename C> void checkNodes(const auto &t, const vector<typename C::V> &a, const string &at) {
        using S = typename C::A::S;
        using F = typename C::A::F;
        auto m = makeMonoid<C>();
        auto nodes = drawnNodes<S, F>(t);
        int n = int(a.size());
        size_t end = checkRanges(nodes, 0, n, 0, 0, int(std::bit_ceil(uint(n))), vector<F>{}, [&](const auto &u, int l, int w, vector<F> above) {
            S x = u.x;
            for (int i = int(above.size()) - 1; i >= 0; --i) { x = m.mapping(F(above[i]), x); }
            checkEqual(C::key(x), C::expect(a, l, min(l + w, n)), [&] { return at + " drawn node " + u.label; });
            if constexpr (std::equality_comparable<F>) { if (u.tag) { checkEqual(*u.tag == m.id(), false, at + " no identity tag at " + u.label); }}
            else { checkEqual(u.tag.has_value(), w > 1, at + " tag at " + u.label); }
            if (u.tag) { above.push_back(*u.tag); }
            return above;});
        checkEqual(end, nodes.size(), at + " drawn nodes");}

    // MORE adds combine and, with undo, snapshot and rollback to nested snapshots, and checks all ranges on a scratch state so
    // that t keeps its pending actions; without it the histories are those of the first four presets below.
    template<typename C, typename Mk, bool MORE>
    void history(Rng &rng, const string &name, int n, int steps) {
        using A = typename C::A;
        using S = typename A::S;
        using F = typename A::F;
        vector<typename C::V> a(n);
        vector<S> leaves;
        for (int i = 0; i < n; ++i) { a[i] = C::value(rng); leaves.push_back(C::leaf(i, a[i])); }
        auto t = Mk::template make<A>(leaves, makeMonoid<C>());
        context = Mk::pre + name + " n=" + show(n) + " seed=" + show(seed);
        bool all = n <= 17;
        const int growth = 1 + 4 * t.lg, kinds = !MORE ? 9 : Mk::undo ? 12 : 10;
        vector<pair<int, vector<typename C::V>>> live{{0, a}}; // snapshots still valid, with the arrays they saw
        auto ranges = [&](auto &u, const string &when) {
            for (int l = 0; l <= n; ++l) {
                for (int r = l; r <= n; ++r) {
                    checkEqual(C::key(u.prod(l, r)), C::expect(a, l, r), [&] { return when + " prod(" + show(l) + "," + show(r) + ")"; });}}};
        auto verify = [&](const string &when) {
            if (all) {
                for (int l = 0; l <= n; ++l) {
                    for (int r = l; r <= n; ++r) { checkFolds<C, Mk>(rng, t, a, l, r, when); }}
                if constexpr (MORE) { scratch<Mk>(t, [&](auto &u) { ranges(u, when); }); }
                else { ranges(t, when); }}
            checkEqual(C::key(t.allProd()), C::expect(a, 0, n), when + " allProd");};
        auto values = [&](const string &at) {
            auto d = t.d;
            auto lz = t.lz;
            auto v = std::as_const(t).values();
            checkEqual(int(v.size()), n, at + " values size");
            for (int i = 0; i < n; ++i) { checkEqual(C::key(v[i]), C::expect(a, i, i + 1), [&] { return at + " values[" + show(i) + "]"; }); }
            checkNodes<C>(t, a, at);
            if constexpr (std::equality_comparable<S> && std::equality_comparable<F>) {
                checkEqual(t.d == d && t.lz == lz, true, at + " values pushes nothing");}};
        verify("build");
        for (int step = 0; step < steps; ++step) {
            int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
            if (l > r) { swap(l, r); }
            int p = n ? int(rnd(rng, 0, n - 1)) : 0, calls = 0, before = 0;
            if constexpr (Mk::undo) { before = t.snapshot(); }
            string at = "step=" + show(step);
            switch (rng() % kinds) {
                case 0:
                    if (n) { a[p] = C::value(rng); t.set(p, C::leaf(p, a[p])); }
                    break;
                case 1:
                    if (n) { checkEqual(C::key(t.get(p)), C::expect(a, p, p + 1), at + " get(" + show(p) + ")"); }
                    break;
                case 2:
                    if (n) { t.apply(p, C::draw(rng, a, p, p + 1)); }
                    break;
                case 3: case 4:
                    t.apply(l, r, C::draw(rng, a, l, r));
                    break;
                case 5:
                    checkFolds<C, Mk>(rng, t, a, l, r, at);
                    checkEqual(C::key(t.prod(l, r)), C::expect(a, l, r), at + " prod(" + show(l) + "," + show(r) + ")");
                    break;
                case 6: {
                    lng th = rnd(rng, -6, n + 6);
                    if (!C::ok(C::expect(a, l, l), th)) { break; }
                    int want = l;
                    while (want < n && C::ok(C::expect(a, l, want + 1), th)) { ++want; }
                    if constexpr (Mk::searches) {
                        auto pred = [&](const S &s) { ++calls; return C::ok(C::key(s), th); };
                        checkEqual(t.maxRight(l, pred), want, at + " maxRight(" + show(l) + ",t=" + show(th) + ")");}
                    break;}
                case 7: {
                    lng th = rnd(rng, -6, n + 6);
                    if (!C::ok(C::expect(a, r, r), th)) { break; }
                    int want = r;
                    while (want > 0 && C::ok(C::expect(a, want - 1, r), th)) { --want; }
                    if constexpr (Mk::full) {
                        auto pred = [&](const S &s) { ++calls; return C::ok(C::key(s), th); };
                        checkEqual(t.minLeft(r, pred), want, at + " minLeft(" + show(r) + ",t=" + show(th) + ")");}
                    break;}
                case 8:
                    values(at);
                    break;
                case 9:
                    if constexpr (Mk::full) { if (n) { t.combine(p, C::mix(rng, a[p])); }}
                    break;
                case 10:
                    if constexpr (Mk::undo) { live.push_back({t.snapshot(), a}); }
                    break;
                default:
                    if constexpr (Mk::undo) {
                        live.resize(1 + rng() % live.size());
                        t.rollback(live.back().first);
                        before = live.back().first; a = live.back().second;
                        at += " rollback(" + show(before) + ")";
                        checkEqual(t.snapshot(), before, at + " snapshot");
                        values(at);}}
            checkEqual(calls <= 3 * t.lg + 4, true, at + " search predicate calls=" + show(calls));
            if constexpr (Mk::undo) { checkEqual(t.snapshot() - before <= growth, true, at + " log growth <= 1 + 4 * lg"); }
            if (all) { verify(at); }
            else { checkEqual(C::key(t.allProd()), C::expect(a, 0, n), at + " allProd"); }}
        if constexpr (Mk::undo) {
            t.rollback(0); a = live[0].second;
            verify("rollback(0)"); values("rollback(0)");
            auto built = Mk::template make<A>(leaves, makeMonoid<C>());
            for (int k = 0; k < 2 * t.base; ++k) { checkEqual(C::key(t.d[k]), C::key(built.d[k]), "rollback(0) node " + show(k)); }
            if constexpr (std::equality_comparable<F>) { checkEqual(t.lz == built.lz, true, "rollback(0) pending actions"); }}}

    vector<int> sizes() {
        if (mode == "quick") { return {0, 1, 2, 3, 5, 8, 9}; }
        vector<int> s{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33, 100};
        if (mode == "stress") { s.push_back(257); }
        return s;}
    template<typename C, typename Mk = AsFull<false>, bool MORE = false>
    void preset(Rng &rng, const string &name) {
        int steps = mode == "quick" ? 60 : mode == "full" ? 300 : 600;
        for (int n : sizes()) { history<C, Mk, MORE>(rng, name, n, n > 17 ? 4 * steps : steps); }
        std::cout << "PASS " << Mk::pre << "lazy " << name << (MORE ? (Mk::undo ? ", nested snapshots" : ", all operations") : "") << '\n';}
    template<typename Mk> void stateless(Rng &rng) {
        preset<AddSum, Mk, true>(rng, "RangeAddRangeSum");
        preset<AddMin, Mk, true>(rng, "RangeAddRangeMin (scalar)");
        preset<AssignComposite, Mk, true>(rng, "RangeAssignRangeComposite (noncommutative)");
        preset<SumMinMaxIndex, Mk, true>(rng, "RangeAffineRangeSumMinMaxIndex (index-aware leaves)");
        preset<FlipInversion, Mk, true>(rng, "RangeFlipRangeInversion (F = bool)");}
    template<typename Mk> void allPresets(Rng &rng) {
        stateless<Mk>(rng);
        preset<StatefulAffine, Mk, true>(rng, "stateful struct (affine mod " + show(runtimeMod) + ")");}

    // Counts op calls: a fold never forms a product, so besides act it only pushes (mapping, composition).
    struct CountingSum : RangeAddRangeSum<lng> {
        int *ops;
        S op(const S &x, const S &y) const { ++*ops; return RangeAddRangeSum<lng>::op(x, y); }
    };
    template<typename Mk> void foldOps(Rng &rng) {
        int ops = 0;
        for (int n : sizes()) {
            if (n > 33) { break; }
            context = Mk::pre + "fold op count n=" + show(n);
            vector<lng> a(n);
            vector<CountingSum::S> leaves;
            for (lng &v : a) { v = rnd(rng, -5, 5); leaves.push_back(CountingSum::leaf(v)); }
            auto t = Mk::make(leaves, CountingSum{{}, &ops});
            for (int step = 0; step < 4; ++step) {
                int p = int(rnd(rng, 0, n)), q = int(rnd(rng, 0, n));
                if (p > q) { swap(p, q); }
                lng f = rnd(rng, -3, 3);
                t.apply(p, q, f);
                for (int i = p; i < q; ++i) { a[i] += f; }
                for (int l = 0; l <= n; ++l) {
                    for (int r = l; r <= n; ++r) {
                        string at = "step=" + show(step) + " (" + show(l) + "," + show(r) + ")";
                        lng want = std::accumulate(a.begin() + l, a.begin() + r, lng(0));
                        auto u = t, w = t;
                        ops = 0;
                        checkEqual(u.fold(l, r, lng(0), [](lng x, const CountingSum::S &s) { return x + s.sum; }), want, at + " fold");
                        checkEqual(w.foldRight(l, r, lng(0), [](const CountingSum::S &s, lng x) { return s.sum + x; }), want, at + " foldRight");
                        checkEqual(ops, 0, at + " op calls in folds");}}}}
        std::cout << "PASS " << Mk::pre << "folds form no product (op never called) over pending range adds\n";}

    void dual(Rng &rng) {
        using A = RangeAffineRangeSum<mint>;
        int steps = mode == "quick" ? 100 : mode == "full" ? 1000 : 3000;
        for (int n : sizes()) {
            context = "DualSegmentTree affine n=" + show(n);
            vector<pair<lng, lng>> a(n);
            vector<A::F> init(n);
            for (int i = 0; i < n; ++i) { a[i] = {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; init[i] = {mint(a[i].first), mint(a[i].second)}; }
            DualSegmentTree<A> t(init);
            DualSegmentTree<A> z(n);
            for (int i = 0; i < n; ++i) { checkEqual(tuple(z.get(i).a.val(), z.get(i).b.val()), tuple(1u, 0u), "size ctor identity"); }
            for (int step = 0; step < steps; ++step) {
                int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
                if (l > r) { swap(l, r); }
                lng fa = rnd(rng, 0, P - 1), fb = rnd(rng, 0, P - 1);
                switch (rng() % 4) {
                    case 0: case 1:
                        t.apply(l, r, A::affine(mint(fa), mint(fb)));
                        for (int i = l; i < r; ++i) { a[i] = {mulmod(fa, a[i].first), (mulmod(fa, a[i].second) + fb) % P}; }
                        break;
                    case 2:
                        if (n) { int p = l % n; t.set(p, {mint(fa), mint(fb)}); a[p] = {fa, fb}; }
                        break;
                    default: {
                        auto v = t.values();
                        for (int i = 0; i < n; ++i) { checkEqual(pair<lng, lng>(v[i].a.val(), v[i].b.val()), a[i], "values[" + show(i) + "]"); }}}
                for (int i = 0; i < n; ++i) { checkEqual(pair<lng, lng>(t.get(i).a.val(), t.get(i).b.val()), a[i], "step=" + show(step) + " get(" + show(i) + ")"); }}
            context = "CommutativeDualSegmentTree add n=" + show(n);
            using B = RangeAddRangeSum<lng>;
            vector<lng> b(n);
            for (lng &x : b) { x = rnd(rng, -9, 9); }
            CommutativeDualSegmentTree<B> c(b), cz(n);
            for (int i = 0; i < n; ++i) { checkEqual(cz.get(i), lng(0), "size ctor identity"); }
            for (int step = 0; step < steps; ++step) {
                int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n));
                if (l > r) { swap(l, r); }
                lng f = rnd(rng, -5, 5);
                c.apply(l, r, f);
                for (int i = l; i < r; ++i) { b[i] += f; }
                if (step % 7 == 0) { checkEqual(c.values() == b, true, "values step=" + show(step)); }
                for (int i = 0; i < n; ++i) { checkEqual(c.get(i), b[i], "step=" + show(step) + " get(" + show(i) + ")"); }}}
        std::cout << "PASS dual and commutative dual trees\n";}

    // Dual specs: V models an action, after(f, g) = f after g; run(f, x) is what get(p, x) gives for the start value of x.
    template<typename R> struct DualAffineOf {
        using A = RangeAffineRangeSum<R>; using V = pair<lng, lng>;
        static V draw(Rng &rng) { return {rnd(rng, 0, P - 1), rnd(rng, 0, P - 1)}; }
        static A::F act(V f) { return A::affine(R(f.first), R(f.second)); }
        static V after(V f, V g) { return {mulmod(f.first, g.first), (mulmod(f.first, g.second) + f.second) % P}; }
        static V key(const A::F &f) { return {lng(f.a.val()), lng(f.b.val())}; }
        static V none() { return {1, 0}; }
        static lng run(V f, lng x) { return (mulmod(f.first, x) + f.second) % P; }
        template<typename T> static lng got(const T &t, int p, lng x) { return lng(t.get(p, A::leaf(R(x))).sum.val()); }
    };
    using DualAffine = DualAffineOf<mint>;
    struct DualAdd {
        using A = RangeAddRangeMin<lng>; using V = lng;
        static V draw(Rng &rng) { return rnd(rng, -9, 9); }
        static A::F act(V f) { return f; }
        static V after(V f, V g) { return f + g; }
        static V key(A::F f) { return f; }
        static V none() { return 0; }
        static lng run(V f, lng x) { return x + f; }
        template<typename T> static lng got(const T &t, int p, lng x) { return t.get(p, x); }
    };
    struct DualFlip {
        using A = RangeFlipRangeInversion; using V = bool;
        static V draw(Rng &rng) { return rng() % 2 == 0; }
        static A::F act(V f) { return f; }
        static V after(V f, V g) { return f != g; }
        static V key(A::F f) { return f; }
        static V none() { return false; }
        static lng run(V f, lng x) { return (x & 1) ^ lng(f); }
        template<typename T> static lng got(const T &t, int p, lng x) { return t.get(p, A::leaf(x & 1)).one; }
    };
    // The actions on the way to a leaf of a drawn dual tree compose to its element. The roots of the commutative tree are the
    // nodes an action on [0, n) touches.
    template<typename C, typename T> void checkDualNodes(const T &t, const vector<typename C::V> &a, const string &at) {
        int n = int(a.size());
        vector<pair<int, int>> roots; // l and w
        if constexpr (requires { t.base; }) { roots.push_back({0, t.base}); }
        else {
            T z(n);
            z.apply(0, n, C::act(typename C::V(1)));
            for (int k = 1; k < 2 * n; ++k) {
                if (C::key(z.lz[k]) == C::none()) { continue; }
                int w = 1;
                while (k * w < n) { w *= 2; }
                roots.push_back({k * w - n, w});}
            std::ranges::sort(roots);}
        auto nodes = drawnNodes<typename C::A::F>(t);
        size_t end = 0;
        for (auto [l, w] : roots) {
            end = checkRanges(nodes, end, n, 0, l, w, C::none(), [&](const auto &u, int p, int len, const auto &above) {
                auto f = C::after(above, C::key(u.x));
                if (len == 1) { checkEqual(f, a[p], [&] { return at + " drawn leaf " + u.label; }); }
                return f;});}
        checkEqual(end, nodes.size(), at + " drawn nodes");}
    // Range and point apply, set, get, get(p, x) and const values against one action per position, every n up to a bound.
    template<template<typename> typename Tree, typename C> void dualHistory(Rng &rng, const string &name) {
        int limit = mode == "quick" ? 9 : mode == "full" ? 40 : 70, steps = mode == "quick" ? 60 : mode == "full" ? 300 : 600;
        for (int n = 0; n <= limit; ++n) {
            context = name + " n=" + show(n);
            vector<typename C::V> a(n, C::none());
            Tree<typename C::A> t(n);
            if (n % 3) {
                vector<typename C::A::F> v(n);
                for (int i = 0; i < n; ++i) { a[i] = C::draw(rng); v[i] = C::act(a[i]); }
                t = Tree<typename C::A>(v);}
            for (int step = 0; step < steps; ++step) {
                int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n)), p = n ? int(rnd(rng, 0, n - 1)) : 0;
                if (l > r) { swap(l, r); }
                auto f = C::draw(rng);
                string at = "step=" + show(step);
                switch (rng() % 5) {
                    case 0: case 1:
                        t.apply(l, r, C::act(f));
                        for (int i = l; i < r; ++i) { a[i] = C::after(f, a[i]); }
                        break;
                    case 2:
                        if (n) { t.apply(p, C::act(f)); a[p] = C::after(f, a[p]); }
                        break;
                    case 3:
                        if (n) { t.set(p, C::act(f)); a[p] = f; }
                        break;
                    default: {
                        auto lz = t.lz;
                        auto v = std::as_const(t).values();
                        checkEqual(int(v.size()), n, at + " values size");
                        for (int i = 0; i < n; ++i) { checkEqual(C::key(v[i]), a[i], at + " values[" + show(i) + "]"); }
                        checkDualNodes<C>(t, a, at);
                        checkEqual(t.lz == lz, true, at + " values pushes nothing");}}
                lng x = rnd(rng, 0, 99);
                for (int i = 0; i < n; ++i) {
                    checkEqual(C::key(t.get(i)), a[i], [&] { return at + " get(" + show(i) + ")"; });
                    checkEqual(C::got(t, i, x), C::run(a[i], x), [&] { return at + " get(" + show(i) + ",x=" + show(x) + ")"; });}}}
        std::cout << "PASS " << name << " point apply, set, get(p, x) n<=" << limit << '\n';}

    // StarrySkyTree with the index beside the extreme, taken through the same steps as the plain tree and the array a.
    template<typename T, typename M> struct Indexed {
        using I = std::conditional_t<std::is_same_v<M, Min<T>>, MinIndex<T>, MaxIndex<T>>;
        using Tree = StarrySkyTree<T, I>;
        static pair<T, lng> key(const typename I::S &s) { return {s.i < 0 ? M::e() : s.x, s.i}; }
        static pair<T, lng> expect(const vector<T> &a, int l, int r) {
            pair<T, lng> res{M::e(), -1};
            for (int i = l; i < r; ++i) { if (res.second < 0 || (M::op(res.first, a[i]) == a[i] && a[i] != res.first)) { res = {a[i], i}; }}
            return res;}
        static void check(const Tree &u, const vector<T> &a, int l, T th, const string &when) {
            int n = int(a.size());
            for (int r = l; r <= n; ++r) { checkEqual(key(u.prod(l, r)), expect(a, l, r), [&] { return when + " indexed prod(" + show(l) + "," + show(r) + ")"; }); }
            checkEqual(key(u.allProd()), expect(a, 0, n), when + " indexed allProd");
            checkEqual(u.values() == a, true, when + " indexed values");
            if (l < n) { checkEqual(u.get(l), a[l], when + " indexed get"); }
            auto pass = [&](T x) { return M::op(x, th) == th; };
            auto pred = [&](const typename I::S &s) { return s.i < 0 || (s.x == a[s.i] && pass(s.x)); };
            int want = l;
            while (want < n && pass(a[want])) { ++want; }
            checkEqual(u.maxRight(l, pred), want, when + " indexed maxRight(" + show(l) + ")");
            want = l;
            while (want > 0 && pass(a[want - 1])) { --want; }
            checkEqual(u.minLeft(l, pred), want, when + " indexed minLeft(" + show(l) + ")");}
    };

    // A drawn node of a starry sky tree holds the extreme of its range; want(l, r) gives it.
    template<typename S> void checkStarryNodes(const auto &t, int n, const auto &key, const auto &want, const string &at) {
        auto nodes = drawnNodes<S>(t);
        size_t end = checkRanges(nodes, 0, n, 0, 0, int(std::bit_ceil(uint(n))), 0, [&](const auto &u, int l, int w, int) {
            checkEqual(key(u.x), want(l, min(l + w, n)), [&] { return at + " drawn node " + u.label; });
            return 0;});
        checkEqual(end, nodes.size(), at + " drawn nodes");}

    // Every range and every search start after each step for n <= 17, a random one of each beyond; values stay in [lo, hi], where
    // differences of values and of 0 fit T, and reach both ends.
    template<typename T, typename M, bool LITE> void starryHistory(Rng &rng, int n, T lo, T hi, int steps) {
        using Tree = std::conditional_t<LITE, StarrySkyTreeLite<T>, StarrySkyTree<T, M>>;
        context = string(LITE ? "lite " : "") + "StarrySkyTree " + (M::e() > 0 ? "Min" : "Max") + " n=" + show(n) + " values in ["
            + show(lo) + "," + show(hi) + "]";
        auto draw = [&] { int k = int(rng() % 8); return k == 0 ? lo : k == 1 ? hi : T(rnd(rng, lo, hi)); };
        vector<T> a(n, T(0));
        Tree t(a);
        if (LITE || n % 3) {
            for (T &x : a) { x = draw(); }
            t = Tree(a);}
        else if constexpr (!LITE) { t = Tree(n); }
        using X = Indexed<T, M>;
        typename X::Tree u(n);
        if (LITE || n % 3) { u = typename X::Tree(a); }
        auto searches = [&](int i, const string &when) {
            lng near = n ? lng(a[rng() % n]) + rnd(rng, -1, 1) : 0;
            T th = rng() % 8 ? T(std::clamp<lng>(near, lo, hi)) : M::e();
            int calls = 0, bound = 3 * std::bit_width(uint(t.base)) + 1, want = i;
            auto pred = [&](T x) { ++calls; return M::op(x, th) == th; };
            while (want < n && M::op(a[want], th) == th) { ++want; }
            auto at = [&](const string &op) { return [&, op] { return when + op + "(" + show(i) + ",t=" + show(th) + ")"; }; };
            checkEqual(t.maxRight(i, pred), want, at(" maxRight"));
            checkEqual(calls <= bound, true, at(" maxRight predicate calls"));
            if constexpr (!LITE) {
                calls = 0; want = i;
                while (want > 0 && M::op(a[want - 1], th) == th) { --want; }
                checkEqual(t.minLeft(i, pred), want, at(" minLeft"));
                checkEqual(calls <= bound, true, at(" minLeft predicate calls"));}
            // The nearest position holding the extreme of the whole array: not monotone in the value, and 0 is often passed over.
            const T top = std::accumulate(a.begin(), a.end(), M::e(), M::op);
            if (top != M::e()) {
                auto differs = [&](T x) { return x != top; };
                want = int(std::find(a.begin() + i, a.end(), top) - a.begin());
                checkEqual(t.maxRight(i, differs), want, at(" maxRight to the extreme"));
                if constexpr (!LITE) {
                    want = i;
                    while (want > 0 && a[want - 1] != top) { --want; }
                    checkEqual(t.minLeft(i, differs), want, at(" minLeft to the extreme"));}}};
        auto verify = [&](const string &when) {
            bool all = n <= 17;
            int from = all ? 0 : int(rnd(rng, 0, n)), to = all ? n : from;
            for (int l = from; l <= to; ++l) {
                T want = M::e();
                for (int r = l; r <= n; ++r) {
                    checkEqual(t.prod(l, r), want, [&] { return when + " prod(" + show(l) + "," + show(r) + ")"; });
                    if (r < n) { want = M::op(want, a[r]); }}
                searches(l, when);
                if constexpr (!LITE) { X::check(u, a, l, n && rng() % 8 ? a[rng() % n] : M::e(), when); }}
            for (int i = 0; i < n; ++i) { checkEqual(t.get(i), a[i], [&] { return when + " get(" + show(i) + ")"; }); }
            if constexpr (!LITE) { checkEqual(t.allProd(), std::accumulate(a.begin(), a.end(), M::e(), M::op), when + " allProd"); }
            if (when == "build" || rng() % 4 == 0) {
                checkEqual(t.values() == a, true, when + " values");
                auto best = [&](int l, int r) { return std::accumulate(a.begin() + l, a.begin() + r, M::e(), M::op); };
                checkStarryNodes<T>(t, n, std::identity{}, best, when);
                if constexpr (!LITE) {
                    checkStarryNodes<typename X::I::S>(u, n, X::key, [&](int l, int r) { return X::expect(a, l, r); }, when + " indexed");}}};
        verify("build");
        for (int step = 0; step < steps; ++step) {
            int l = int(rnd(rng, 0, n)), r = int(rnd(rng, 0, n)), p = n ? int(rnd(rng, 0, n - 1)) : 0;
            if (l > r) { swap(l, r); }
            string at = "step=" + show(step);
            switch (rng() % 5) {
                case 0:
                    if (n) { a[p] = draw(); t.set(p, a[p]); u.set(p, a[p]); at += " set(" + show(p) + "," + show(a[p]) + ")"; }
                    break;
                case 1:
                    if constexpr (!LITE) {
                        if (n) { T x = draw(); a[p] = M::op(a[p], x); t.combine(p, x); u.combine(p, x); at += " combine(" + show(p) + "," + show(x) + ")"; }}
                    break;
                default: {
                    lng low = 0, high = 0; // every x in [low, high] keeps a[l, r) in [lo, hi]
                    if (l < r) {
                        auto [mn, mx] = std::minmax_element(a.begin() + l, a.begin() + r);
                        low = lng(lo) - *mn; high = lng(hi) - *mx;}
                    int k = int(rng() % 8);
                    T x = T(k == 0 ? low : k == 1 ? high : rnd(rng, low, high));
                    for (int i = l; i < r; ++i) { a[i] += x; }
                    t.add(l, r, x); u.add(l, r, x); at += " add(" + show(l) + "," + show(r) + "," + show(x) + ")";}}
            verify(at);}}
    template<typename T, typename M, bool LITE = false> void starry(Rng &rng, const string &name) {
        constexpr T TOP = std::numeric_limits<T>::max(), HALF = TOP / 2;
        int steps = mode == "quick" ? 12 : mode == "full" ? 60 : 200;
        for (int n = 0; n <= 100; ++n) {
            if (mode == "quick" && n > 9 && n != 13 && n != 17 && n != 33 && n != 100) { continue; }
            for (auto [lo, hi] : {pair<T, T>{-5, 5}, {T(-HALF - 1), HALF}, {0, TOP}, {-TOP, 0}}) {
                starryHistory<T, M, LITE>(rng, n, lo, hi, steps);}}
        std::cout << "PASS " << name << " n<=100, small values and the ends of " << 8 * sizeof(T) << "-bit domains\n";}

    template<typename Mk> void edges() {
        context = Mk::pre + "edges";
        using A = RangeAddRangeSum<lng>;
        using T = typename Mk::template Tree<A>;
        static_assert(Mk::undo == requires(T x) { x.snapshot(); x.rollback(0); });
        T e;
        checkEqual(e.n, 0, "default size");
        checkEqual(tuple(e.prod(0, 0).sum, e.allProd().len), tuple(lng(0), lng(0)), "empty prod");
        checkEqual(e.maxRight(0, [](const A::S &) { return true; }), 0, "empty maxRight");
        checkEqual(e.minLeft(0, [](const A::S &) { return true; }), 0, "empty minLeft");
        checkEqual(int(e.values().size()), 0, "empty values");
        checkEqual(e.fold(0, 0, lng(7), [](lng u, const A::S &s) { return u + s.sum; }), lng(7), "empty fold");
        checkEqual(e.foldRight(0, 0, lng(7), [](const A::S &s, lng u) { return s.sum + u; }), lng(7), "empty foldRight");
        for (int side = 0; side < 2; ++side) {
            T z(vector<A::S>(4, A::leaf(0)));
            z.apply(2 * side, 2 * side + 2, A::add(5));
            auto y = z;
            checkEqual(z.fold(1, 3, lng(0), [](lng u, const A::S &s) { return u + s.sum; }), lng(5), "fold pushes the " + string(side ? "right" : "left") + " boundary");
            checkEqual(y.foldRight(1, 3, lng(0), [](const A::S &s, lng u) { return s.sum + u; }), lng(5), "foldRight pushes the " + string(side ? "right" : "left") + " boundary");}
        T t(vector<A::S>(5, A::leaf(1)));
        auto u = t;
        u.apply(0, 5, A::add(10));
        checkEqual(t.allProd().sum, lng(5), "copy independence");
        checkEqual(u.allProd().sum, lng(55), "copy apply");
        auto m = std::move(u);
        checkEqual(m.prod(1, 3).sum, lng(22), "moved prod");
        T sized(4);
        checkEqual(sized.allProd().len, lng(0), "size ctor holds e");
        std::cout << "PASS " << Mk::pre << "edges, copies and empty trees\n";}

    // Bits under range clears: S = F = bool keeps trees of 2^29 elements at 192 MB; clearing keeps e() = false.
    struct ClearOr {
        using S = bool;
        using F = bool;
        static S op(S x, S y) { return x || y; }
        static S e() { return false; }
        static S mapping(F f, S x) { return x && !f; }
        static F composition(F f, F g) { return f || g; }
        static F id() { return false; }
    };

    // Printing: values under pending actions, an empty tree and nonpowers of two; << on the full types alone (a Lite form keeps
    // only the hook). plain and view are the literal texts of one tree.
    template<bool FULL, typename T> void checkPrint(const T &t, const string &plain, const string &view, const string &what) {
        if constexpr (FULL) { checkEqual(printOf(t), plain, "<< " + what); }
        else { static_assert(!requires(ostream &os) { os << t; }); }
        checkEqual(viewOf(t), view + "\n", "debugView " + what);}
    void checkDrawn(const auto &t, const string &want) { checkEqual(viewOf<GraphRecorder>(t), want, "drawn nodes"); }
    template<typename Mk> void printing() {
        context = Mk::pre + "printing";
        using A = RangeAddRangeMin<lng>;
        auto t = Mk::template make<A>(vector<lng>{3, -1, 4});
        t.apply(0, 3, 5);
        checkEqual(t.lz[2], lng(5), "an action is pending");
        checkPrint<Mk::full>(t, "8 4 9", "{8, 4, 9}", "pending action");
        checkEqual(t.lz[2], lng(5), "the action is still pending");
        checkDrawn(t, "[0, 3): 4\n  [0, 2): 4\n    tag: 5\n    [0, 1): 3\n    [1, 2): -1\n  [2, 3): 9\n    [2, 3): 9\n");
        checkDrawn(Mk::template make<A>(vector<lng>{}), "");
        auto bits = Mk::template make<ClearOr>(vector<bool>{true, false, true});
        bits.apply(0, 2, true);
        checkDrawn(bits, "[0, 3): 1\n  [0, 2): 0\n    tag: 1\n    [0, 1): 1\n    [1, 2): 0\n  [2, 3): 1\n    [2, 3): 1\n");
        checkPrint<Mk::full>(Mk::template make<A>(vector<lng>{}), "", "{}", "empty");
        checkPrint<Mk::full>(Mk::template make<A>(vector<lng>{7}), "7", "{7}", "one element");
        checkPrint<Mk::full>(Mk::template make<A>(vector<lng>(2, A::e())), "9223372036854775807 9223372036854775807",
                             "{9223372036854775807, 9223372036854775807}", "identities");
        std::cout << "PASS " << Mk::pre << "printing\n";}
    template<template<typename> typename Tree> void dualPrinting(const string &name, const string &drawing) {
        context = name + " printing";
        using A = RangeAddRangeMin<lng>;
        Tree<A> t(vector<lng>{3, -1, 4, 0, 2});
        t.apply(0, 5, 5);
        checkDrawn(t, drawing);
        t.apply(1, 3, -2);
        checkPrint<true>(t, "8 2 7 5 7", "{8, 2, 7, 5, 7}", "pending action");
        checkPrint<true>(Tree<A>(), "", "{}", "empty");
        checkPrint<true>(Tree<A>(3), "0 0 0", "{0, 0, 0}", "no actions");
        std::cout << "PASS " << name << " printing\n";}
    template<typename Tree, bool FULL> void starryPrinting(const string &name) {
        context = name + " printing";
        Tree t(vector<lng>{3, -1, 4});
        t.add(0, 3, 5); t.add(1, 2, -7);
        checkPrint<FULL>(t, "8 -3 9", "{8, -3, 9}", "range adds");
        if constexpr (!std::is_same_v<Tree, StarrySkyTree<lng, MaxIndex<lng>>>) { // its nodes have no text; starryHistory checks them
            checkDrawn(t, "[0, 3): -3\n  [0, 2): -3\n    [0, 1): 8\n    [1, 2): -3\n  [2, 3): 9\n    [2, 3): 9\n");}
        checkPrint<FULL>(Tree(vector<lng>{}), "", "{}", "empty");
        checkPrint<FULL>(Tree(vector<lng>{7}), "7", "{7}", "one element");
        std::cout << "PASS " << name << " printing\n";}

    template<typename Tree> struct Open : Tree { using Tree::checkedSize; };

    // The probes of one lazy form, whose operations keep the assertions of LazySegmentTree; false for an unknown name.
    template<typename Mk> bool probeForm(const string &name) {
        using A = RangeAddRangeSum<lng>;
        auto t = Mk::template make<A>(vector<A::S>(3, A::leaf(1)));
        if (name == "oversize") { (void)Mk::template make<ClearOr>(vector<bool>((1 << 29) + 1)); }
        else if (name == "get-end") { (void)t.get(3); }
        else if (name == "set-negative") { t.set(-1, A::leaf(0)); }
        else if (name == "apply-point-end") { t.apply(3, lng(1)); }
        else if (name == "apply-reversed") { t.apply(2, 1, lng(1)); }
        else if (name == "prod-end") { (void)t.prod(0, 4); }
        else if (name == "max-right-index" || name == "max-right-identity") {
            bool index = name == "max-right-index";
            if constexpr (Mk::searches) { (void)t.maxRight(index ? 4 : 0, [&](const A::S &) { return index; }); }
            else { return false; }}
        else if (name == "below-zero" || name == "above-snapshot") {
            if constexpr (Mk::undo) { t.apply(0, 2, lng(1)); t.rollback(name == "below-zero" ? -1 : t.snapshot() + 1); }
            else { return false; }}
        else { return false; }
        return true;}
    bool probeStarry(const string &name) {
        using T = StarrySkyTree<lng>;
        T t(vector<lng>{1, 2, 3});
        auto yes = [](lng) { return true; };
        auto no = [](lng) { return false; };
        if (name == "negative-size") { T x(-1); }
        else if (name == "oversize") { T x(T::MAX_SIZE + 1); }
        else if (name == "get-end") { (void)t.get(3); }
        else if (name == "set-negative") { t.set(-1, 1); }
        else if (name == "combine-end") { t.combine(3, 1); }
        else if (name == "add-negative") { t.add(-1, 2, 1); }
        else if (name == "add-reversed") { t.add(2, 1, 1); }
        else if (name == "add-end") { t.add(0, 4, 1); }
        else if (name == "prod-negative") { (void)t.prod(-1, 2); }
        else if (name == "prod-reversed") { (void)t.prod(2, 1); }
        else if (name == "prod-end") { (void)t.prod(0, 4); }
        else if (name == "max-right-index") { (void)t.maxRight(4, yes); }
        else if (name == "max-right-identity") { (void)t.maxRight(0, no); }
        else if (name == "min-left-index") { (void)t.minLeft(-1, yes); }
        else if (name == "min-left-identity") { (void)t.minLeft(3, no); }
        else { return false; }
        return true;}
    // One byte per element keeps the oversized vector at 512 MB; trivial, so that filling it stays fast without optimization.
    struct Tiny {
        signed char x;
        Tiny() = default;
        Tiny(int v) : x(static_cast<signed char>(v)) {}
        Tiny &operator+=(Tiny o) { x = static_cast<signed char>(x + o.x); return *this; }
        Tiny &operator-=(Tiny o) { x = static_cast<signed char>(x - o.x); return *this; }
        friend bool operator<(Tiny a, Tiny b) { return a.x < b.x; }
    };
    bool probeStarryLite(const string &name) {
        StarrySkyTreeLite<lng> t(vector<lng>{1, 2, 3});
        if (name == "oversize") { StarrySkyTreeLite<Tiny> x(vector<Tiny>((1 << 29) + 1)); }
        else if (name == "get-end") { (void)t.get(3); }
        else if (name == "set-negative") { t.set(-1, 1); }
        else if (name == "add-reversed") { t.add(2, 1, 1); }
        else if (name == "prod-end") { (void)t.prod(0, 4); }
        else if (name == "max-right-index") { (void)t.maxRight(4, [](lng) { return true; }); }
        else { return false; }
        return true;}
    bool probeForms(const string &name) {
        auto rest = [&](const string &prefix) { return name.substr(min(prefix.size(), name.size())); };
        if (name.starts_with("rollback-lite-")) { return probeForm<AsLite<RollbackLite>>(rest("rollback-lite-")); }
        if (name.starts_with("rollback-")) { return probeForm<AsFull<true>>(rest("rollback-")); }
        if (name.starts_with("starry-lite-")) { return probeStarryLite(rest("starry-lite-")); }
        if (name.starts_with("starry-")) { return probeStarry(rest("starry-")); }
        return name.starts_with("lite-") && probeForm<AsLite<LazyLite>>(rest("lite-"));}

    void invalid(const string &name) {
        using A = RangeAddRangeSum<lng>;
        using T = LazySegmentTree<A>;
        T t(vector<A::S>(3, A::leaf(1)));
        DualSegmentTree<A> d(3);
        CommutativeDualSegmentTree<A> c(3);
        auto yes = [](const A::S &) { return true; };
        auto no = [](const A::S &) { return false; };
        auto act = [](lng u, const A::S &s) { return u + s.sum; };
        auto actLeft = [](const A::S &s, lng u) { return s.sum + u; };
        if (name == "negative-size") { T x(-1); }
        else if (name == "oversize") { T x(T::MAX_SIZE + 1); }
        else if (name == "vector-size") { (void)Open<T>::checkedSize(size_t(T::MAX_SIZE) + 1); }
        else if (name == "get-end") { (void)t.get(3); }
        else if (name == "set-negative") { t.set(-1, A::leaf(0)); }
        else if (name == "apply-point-end") { t.apply(3, lng(1)); }
        else if (name == "combine-negative") { t.combine(-1, A::leaf(0)); }
        else if (name == "combine-end") { t.combine(3, A::leaf(0)); }
        else if (name == "apply-reversed") { t.apply(2, 1, lng(1)); }
        else if (name == "apply-end") { t.apply(0, 4, lng(1)); }
        else if (name == "prod-negative") { (void)t.prod(-1, 2); }
        else if (name == "prod-end") { (void)t.prod(0, 4); }
        else if (name == "max-right-index") { (void)t.maxRight(4, yes); }
        else if (name == "max-right-identity") { (void)t.maxRight(0, no); }
        else if (name == "min-left-index") { (void)t.minLeft(-1, yes); }
        else if (name == "min-left-identity") { (void)t.minLeft(3, no); }
        else if (name == "fold-negative") { (void)t.fold(-1, 2, lng(0), act); }
        else if (name == "fold-reversed") { (void)t.fold(2, 1, lng(0), act); }
        else if (name == "fold-end") { (void)t.fold(0, 4, lng(0), act); }
        else if (name == "fold-right-negative") { (void)t.foldRight(-1, 2, lng(0), actLeft); }
        else if (name == "fold-right-reversed") { (void)t.foldRight(2, 1, lng(0), actLeft); }
        else if (name == "fold-right-end") { (void)t.foldRight(0, 4, lng(0), actLeft); }
        else if (name == "dual-negative-size") { DualSegmentTree<A> x(-1); }
        else if (name == "dual-oversize") { DualSegmentTree<A> x(T::MAX_SIZE + 1); }
        else if (name == "dual-vector-size") { (void)Open<DualSegmentTree<A>>::checkedSize(size_t(T::MAX_SIZE) + 1); }
        else if (name == "dual-get-end") { (void)d.get(3); }
        else if (name == "dual-get-value-negative") { (void)d.get(-1, A::leaf(0)); }
        else if (name == "dual-apply-point-end") { d.apply(3, 1); }
        else if (name == "dual-set-end") { d.set(3, 1); }
        else if (name == "dual-apply-reversed") { d.apply(2, 1, 1); }
        else if (name == "comm-negative-size") { CommutativeDualSegmentTree<A> x(-1); }
        else if (name == "comm-oversize") { CommutativeDualSegmentTree<A> x(T::MAX_SIZE + 1); }
        else if (name == "comm-vector-size") { (void)Open<CommutativeDualSegmentTree<A>>::checkedSize(size_t(T::MAX_SIZE) + 1); }
        else if (name == "comm-get-end") { (void)c.get(3); }
        else if (name == "comm-get-value-negative") { (void)c.get(-1, A::leaf(0)); }
        else if (name == "comm-set-end") { c.set(3, 1); }
        else if (name == "comm-apply-point-end") { c.apply(3, 1); }
        else if (name == "comm-apply-end") { c.apply(0, 4, 1); }
        else if (!probeForms(name)) { throw std::runtime_error("unknown invalid probe " + name); }
        throw std::runtime_error("invalid precondition survived " + name);}
} // namespace

// Past a violated size (n < 0 or n > 2^29, assertions off) the size is clamped, so the doubling of base ends and every write
// stays in the tree; past a violated rollback target the log empties or stays as it is.
#ifdef NDEBUG
template<typename T> static void boundedTree(T t, int want, bool last, const string &name) {
    context = "NDEBUG " + name + " n=" + show(want);
    checkEqual(t.n, want, "n"); checkEqual(t.base, int(std::bit_ceil(uint(want))), "base"); checkEqual(bool(t.allProd()), last, "allProd");
    if (want) {
        t.set(want - 1, true); checkEqual(t.prod(want - 2, want), true, "set the last element");
        t.apply(0, want, true); checkEqual(t.get(want - 1), false, "clear all"); checkEqual(bool(t.allProd()), false, "clear all product");}}
template<typename T> static void boundedDual(T t, int want, const string &name) {
    context = "NDEBUG " + name + " n=" + show(want);
    checkEqual(t.n, want, "n");
    if (want) {
        t.apply(0, want, true); checkEqual(t.get(want - 1), true, "range apply");
        t.set(want - 1, false); checkEqual(t.get(want - 1), false, "set");}}
// Past a violated search start the start is clamped into [0, n], whatever the predicate says.
template<typename T> static void boundedSearch(T t, const string &name) {
    context = "NDEBUG " + name + " n=" + show(t.n);
    for (bool pass : {true, false}) {
        auto pred = [&](const auto &) { return pass; };
        for (int i : {-100, -1, t.n + 1, t.n + 100}) {
            int at = std::clamp(i, 0, t.n);
            if constexpr (requires { t.maxRight(0, pred); }) { checkEqual(t.maxRight(i, pred), pass ? t.n : at, "maxRight(" + show(i) + ")"); }
            if constexpr (requires { t.minLeft(0, pred); }) { checkEqual(t.minLeft(i, pred), pass ? 0 : at, "minLeft(" + show(i) + ")"); }}}}
template<typename Mk> static void boundedRollback() {
    context = "NDEBUG " + Mk::pre + "rollback";
    using A = RangeAddRangeMin<lng>;
    vector<lng> a{3, 1, 4, 1, 5}, b{3, 3, 6, 3, 5};
    auto t = Mk::template make<A>(a);
    t.apply(1, 4, 2);
    int s = t.snapshot();
    t.rollback(INT_MAX); checkEqual(t.snapshot(), s, "above snapshot() keeps the log");
    checkEqual(t.values() == b, true, "above snapshot()");
    t.rollback(-1); checkEqual(t.snapshot(), 0, "rollback(-1) empties the log"); checkEqual(t.values() == a, true, "rollback(-1)");}
// A range with l > r is taken as empty.
template<typename T> static void boundedReversed(const string &name) {
    context = "NDEBUG " + name + " l > r";
    const vector<lng> a{10, 12, 14};
    T t(a);
    for (int l = 0; l <= 3; ++l) {
        for (int r = 0; r < l; ++r) {
            checkEqual(t.prod(l, r), LLONG_MAX, "prod(" + show(l) + "," + show(r) + ")");
            t.add(l, r, 5); checkEqual(t.values() == a, true, "add(" + show(l) + "," + show(r) + ")");}}}
static void bounded() {
    constexpr int MAX = 1 << 29;
    boundedReversed<StarrySkyTree<lng>>("StarrySkyTree"); boundedReversed<StarrySkyTreeLite<lng>>("StarrySkyTreeLite");
    for (int N : {-5, (1 << 30) + 1, INT_MAX}) {
        int want = std::clamp(N, 0, MAX);
        boundedTree(LazySegmentTree<ClearOr>(N), want, false, "lazy");
        boundedTree(RollbackLazySegmentTree<ClearOr>(N), want, false, "rollback");
        boundedDual(DualSegmentTree<ClearOr>(N), want, "dual");
        boundedDual(CommutativeDualSegmentTree<ClearOr>(N), want, "commutative dual");
        context = "NDEBUG StarrySkyTree size";
        checkEqual(Open<StarrySkyTree<int>>::checkedSize(N), want, "checkedSize(" + show(N) + ")");}
    context = "NDEBUG StarrySkyTree(-5)";
    checkEqual(StarrySkyTree<int>(-5).n, 0, "n"); checkEqual(StarrySkyTree<int>(-5).allProd(), INT_MAX, "allProd");
    boundedRollback<AsFull<true>>(); boundedRollback<AsLite<RollbackLite>>();
    for (int n : {0, 1, 2, 5}) {
        using A = RangeAddRangeMin<lng>;
        vector<lng> a(n, 1);
        boundedSearch(LazySegmentTree<A>(a), "lazy"); boundedSearch(RollbackLazySegmentTree<A>(a), "rollback");
        boundedSearch(AsLite<LazyLite>::make<A>(a), "lite");
        boundedSearch(StarrySkyTree<lng>(a), "StarrySkyTree"); boundedSearch(StarrySkyTree<lng, MinIndex<lng>>(a), "StarrySkyTree MinIndex"); boundedSearch(StarrySkyTreeLite<lng>(a), "StarrySkyTreeLite");}
    if (mode != "quick") {
        vector<bool> a(MAX + 3);
        a.back() = true; a[MAX - 1] = true;
        boundedTree(LazySegmentTree<ClearOr>(a), MAX, true, "lazy vector past 2^29");
        boundedTree(AsLite<LazyLite>::make<ClearOr>(a), MAX, true, "lite vector past 2^29");
        boundedTree(AsLite<RollbackLite>::make<ClearOr>(a), MAX, true, "rollback-lite vector past 2^29");
        boundedDual(DualSegmentTree<ClearOr>(a), MAX, "dual vector past 2^29");
        boundedDual(CommutativeDualSegmentTree<ClearOr>(a), MAX, "commutative dual vector past 2^29");}
    std::cout << "PASS sizes, reversed ranges, search starts and rollback targets bounded without assertions\n";}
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
        std::cout << "lazysegmenttree seed=" << seed << " mode=" << mode << '\n';
        if (!probe.empty()) { invalid(probe); }
        Rng rng(seed);
        runtimeMod = array<lng, 4>{1000000007, 998244353, 10007, 97}[seed % 4];
        edges<AsFull<false>>();
        preset<AddSum>(rng, "RangeAddRangeSum");
        preset<AssignComposite>(rng, "RangeAssignRangeComposite (noncommutative)");
        preset<SumMinMaxIndex>(rng, "RangeAffineRangeSumMinMaxIndex (index-aware leaves)");
        preset<StatefulAffine>(rng, "stateful struct (affine mod " + show(runtimeMod) + ")");
        foldOps<AsFull<false>>(rng);
        dual(rng);
        allPresets<AsFull<false>>(rng);
        edges<AsFull<true>>(); allPresets<AsFull<true>>(rng); foldOps<AsFull<true>>(rng);
        allPresets<AsLite<LazyLite>>(rng); stateless<AsLite<LazyLite, true>>(rng);
        allPresets<AsLite<RollbackLite>>(rng); stateless<AsLite<RollbackLite, true>>(rng);
        dualHistory<DualSegmentTree, DualAffine>(rng, "DualSegmentTree affine");
        dualHistory<DualSegmentTree, DualFlip>(rng, "DualSegmentTree flip (F = bool)");
        dualHistory<CommutativeDualSegmentTree, DualAdd>(rng, "CommutativeDualSegmentTree add");
        dualHistory<CommutativeDualSegmentTree, DualFlip>(rng, "CommutativeDualSegmentTree flip (F = bool)");
        preset<AssignCompositeOf<mintmini>, AsFull<false>, true>(rng, "RangeAssignRangeComposite<mintmini>");
        dualHistory<DualSegmentTree, DualAffineOf<mintmini>>(rng, "DualSegmentTree affine<mintmini>");
        starry<int, Min<int>>(rng, "StarrySkyTree Min");
        starry<int, Max<int>>(rng, "StarrySkyTree Max");
        starry<int, Min<int>, true>(rng, "StarrySkyTreeLite");
        printing<AsFull<false>>(); printing<AsFull<true>>(); printing<AsLite<LazyLite>>(); printing<AsLite<RollbackLite>>();
        dualPrinting<DualSegmentTree>("DualSegmentTree", "[0, 5): 0\n  [0, 4): 5\n    [0, 2): 0\n      [0, 1): 3\n      [1, 2): -1\n"
            "    [2, 4): 0\n      [2, 3): 4\n      [3, 4): 0\n  [4, 5): 0\n    [4, 5): 0\n      [4, 5): 7\n");
        dualPrinting<CommutativeDualSegmentTree>("CommutativeDualSegmentTree", "[0, 1): 8\n[1, 3): 5\n  [1, 2): -1\n  [2, 3): 4\n"
            "[3, 5): 5\n  [3, 4): 0\n  [4, 5): 2\n");
        starryPrinting<StarrySkyTree<lng>, true>("StarrySkyTree"); starryPrinting<StarrySkyTreeLite<lng>, false>("StarrySkyTreeLite");
        starryPrinting<StarrySkyTree<lng, MaxIndex<lng>>, true>("StarrySkyTree MaxIndex");
        bounded();
        std::cout << "PASS lazysegmenttree checks=" << checks << '\n'; return 0;} catch (const std::exception &e) {
        std::cerr << "FAIL lazysegmenttree seed=" << seed << " mode=" << mode << " " << e.what() << '\n'; return 1;}}
