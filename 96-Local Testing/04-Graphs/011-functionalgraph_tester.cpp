#include "../../04-Graphs/011-functionalgraph.hpp"
#include "../../04-Graphs/011-functionalgraph_lite.hpp"
#include "../../01-Core/07-modint.hpp"
#include "../../01-Core/08-modintmini.hpp"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../00-print.hpp"

namespace {
    ulng seed = 20260927;
    string mode = "full", context;
    lng checks = 0, cases = 0;
    // The message, the parts in order, is built on a failure only.
    template<class... T>
    void check(bool ok, const T &...parts) {
        ++checks;
        if (!ok) {
            std::ostringstream out; (out << ... << parts);
            throw std::runtime_error(context + " operation=" + out.str() + " expected=true actual=false");}}
    string show(const vector<int> &next) {
        std::ostringstream out; out << "next=[";
        for (int v : next) { out << v << ','; } out << ']'; return out.str();}
    struct Orbit {
        vector<int> path;
        int tail, length, entry;
    };
    Orbit orbit(const vector<int> &next, int u) {
        vector<int> seen(next.size(), -1); vector<int> path;
        while (u != -1 && seen[u] == -1) { seen[u] = int(path.size()); path.push_back(u); u = next[u]; }
        int tail = u == -1 ? int(path.size()) - 1 : seen[u];
        return {path, tail, u == -1 ? 0 : int(path.size()) - tail, path[tail]};}
    int jump(const Orbit &r, ulng k) {
        if (k < r.path.size()) { return r.path[size_t(k)]; }
        return r.length ? r.path[r.tail + int((k - r.tail) % r.length)] : -1;}
    int distance(const Orbit &r, int v) {
        auto it = std::find(r.path.begin(), r.path.end(), v);
        return it == r.path.end() ? -1 : int(it - r.path.begin());}
    int meeting(const vector<int> &next, int u, int v) {
        int n = int(next.size()), t = 0; vector<uint8_t> seen(n * n);
        while (u != -1 && v != -1) {
            if (u == v) { return t; }
            if (seen[u * n + v]) { return -1; }
            seen[u * n + v] = true; u = next[u]; v = next[v]; ++t;}
        return -1;}
    struct Sum {
        lll operator()(lll a, lll b) const { return a + b; }
    };
    struct Concat {
        string operator()(const string &a, const string &b) const { return a + b; }
    };
    using Matrix = array<lng, 4>;
    struct Multiply {
        Matrix operator()(const Matrix &a, const Matrix &b) const {
            constexpr lng MOD = 1000000007;
            return {(a[0] * b[0] + a[1] * b[2]) % MOD,
                    (a[0] * b[1] + a[1] * b[3]) % MOD,
                    (a[2] * b[0] + a[3] * b[2]) % MOD,
                    (a[2] * b[1] + a[3] * b[3]) % MOD};}
    };
    const Matrix IDENTITY{1, 0, 0, 1};
    template<class T>
    struct RefResult { int next; ulng count; T value; };
    template<class T, class Op>
    RefResult<T> bruteFold(const vector<int> &next, const vector<T> &values, int u, ulng count, T id, Op op) {
        ulng used = 0;
        while (used < count && u != -1) { id = op(id, values[u]); u = next[u]; ++used; }
        return {u, used, id};}
    // Independent fixed 64-level reference, without graph decomposition or
    // cycle repetition. Each block carries its actual terminal-truncated size.
    template<class T, class Op>
    struct ReferenceFold {
        array<vector<int>, 64> next;
        array<vector<ulng>, 64> size;
        array<vector<T>, 64> value;
        T identity;
        Op op;
        ReferenceFold(const vector<int> &successor, const vector<T> &values, T identity, Op op)
            : identity(identity), op(op) {
            int n = int(successor.size()); next[0] = successor; value[0] = values; size[0].assign(n, 1);
            for (int j = 1; j < 64; ++j) {
                next[j].resize(n); size[j].resize(n); value[j].resize(n);
                for (int u = 0; u < n; ++u) {
                    int v = next[j - 1][u];
                    next[j][u] = v == -1 ? -1 : next[j - 1][v];
                    size[j][u] = size[j - 1][u] + (v == -1 ? 0 : size[j - 1][v]);
                    value[j][u] = v == -1 ? value[j - 1][u] : op(value[j - 1][u], value[j - 1][v]);}}}
        RefResult<T> fold(int u, ulng count) const {
            RefResult<T> out{u, 0, identity};
            for (int j = 0; j < 64 && out.next != -1; ++j) {
                if ((count >> j) & 1) {
                    int v = out.next; out.value = op(out.value, value[j][v]);
                    out.count += size[j][v]; out.next = next[j][v];}}
            return out;}
    };
    vector<vector<int>> cycles(const vector<Orbit> &orbits) {
        set<vector<int>> unique;
        for (const auto &r : orbits) {
            if (!r.length) { continue; }
            vector<int> cycle(r.path.begin() + r.tail, r.path.end());
            std::rotate(cycle.begin(), std::min_element(cycle.begin(), cycle.end()), cycle.end()); unique.insert(cycle);}
        return {unique.begin(), unique.end()};}
    vector<ulng> counts(int n) {
        return {0, 1, 2, ulng(n), ulng(n + 1), ulng(2 * n + 3),
                (1ULL << 63) - 1, 1ULL << 63, std::numeric_limits<ulng>::max() - 1,
                std::numeric_limits<ulng>::max()};}
    vector<ulng> everyCount(int n) {
        vector<ulng> ks = counts(n);
        for (int k = 3; k <= 2 * n + 3; ++k) { ks.push_back(ulng(k)); }
        return ks;}
    // The fields and walk queries the header and its Lite form share.
    template<class G>
    void walkResult(const G &g, const vector<int> &next, const vector<Orbit> &orbits) {
        int n = int(next.size()); auto expected_cycles = cycles(orbits);
        check(g.n == n && g.successor == next, "owning successor snapshot");
        check(g.cycles == expected_cycles, "all canonical cycles in minimum-vertex order");
        check(int(g.cycle.size()) == n && int(g.entry.size()) == n && int(g.depth.size()) == n && int(g.position.size()) == n,
              "decomposition field lengths");
        vector<int> tin = g.tin; sort(tin.begin(), tin.end());
        for (int u = 0; u < n; ++u) {
            const auto &r = orbits[u];
            check(g.entry[u] == r.entry && g.depth[u] == r.tail, "terminal/cycle entry and tail depth");
            check(tin[u] == u && g.tin[u] < g.tout[u] && g.tout[u] <= n, "reverse-forest Euler intervals");
            int cid = -1, position = -1;
            for (int c = 0; c < int(expected_cycles.size()); ++c) {
                if (std::find(expected_cycles[c].begin(), expected_cycles[c].end(), r.entry) != expected_cycles[c].end()) {
                    cid = c;
                    auto it = std::find(expected_cycles[c].begin(), expected_cycles[c].end(), u);
                    if (it != expected_cycles[c].end()) { position = int(it - expected_cycles[c].begin()); }}}
            check(g.cycle[u] == cid && g.position[u] == position, "cycle IDs and cycle-only positions");
            check(g.orbitLength(u) == int(r.path.size()), "orbitLength u=", u);
            for (ulng k : counts(n)) { check(g.jump(u, k) == jump(r, k), "jump u=", u, " k=", k); }
            for (int k = 0; k <= 2 * n + 3; ++k) { check(g.jump(u, ulng(k)) == jump(r, ulng(k)), "jump u=", u, " k=", k); }
            for (int v = 0; v < n; ++v) {
                int d = distance(r, v);
                check(g.distance(u, v) == d && g.reachable(u, v) == (d != -1), "distance/reachable u=", u, " v=", v);
                check(g.firstMeeting(u, v) == meeting(next, u, v), "synchronous pair-state meeting u=", u, " v=", v);
                bool ancestor = r.entry == orbits[v].entry && r.tail >= orbits[v].tail && jump(r, r.tail - orbits[v].tail) == v;
                check((g.tin[v] <= g.tin[u] && g.tin[u] < g.tout[v]) == ancestor, "Euler intervals encode reverse-tree ancestry");}}}
    // Every preimage of every vertex, and their number, by jumping from every vertex.
    template<class G>
    void inverseResult(const G &g, const vector<Orbit> &orbits) {
        int n = int(orbits.size());
        for (ulng k : everyCount(n)) {
            vector<vector<int>> expected(n);
            for (int u = 0; u < n; ++u) { if (int v = jump(orbits[u], k); v != -1) { expected[v].push_back(u); }}
            for (int v = 0; v < n; ++v) {
                auto actual = g.jumpInverse(v, k); sort(actual.begin(), actual.end());
                check(actual == expected[v] && g.jumpInverseCount(v, k) == int(expected[v].size()),
                      "jumpInverse and its count v=", v, " k=", k);}}}
    // The sum of values[u] over x in [1, k] and u with jump(u, x) = v, for every v: hop[b] = the vertex 2^b steps on and
    // block[b] = the sums of k = 2^b, for all 64 bits of k.
    template<class T>
    struct BrutePush {
        int n;
        vector<vector<int>> hop;
        vector<vector<T>> block;
        BrutePush(const vector<int> &next, const vector<T> &values) : n(int(next.size())), hop{next}, block{vector<T>(n, T(0))} {
            push(next, values, block[0]);
            for (int b = 1; b < 64; ++b) {
                hop.emplace_back(n, -1); block.push_back(block[b - 1]); push(hop[b - 1], block[b - 1], block[b]);
                for (int u = 0; u < n; ++u) { if (int v = hop[b - 1][u]; v != -1) { hop[b][u] = hop[b - 1][v]; }}}}
        void push(const vector<int> &to, const vector<T> &x, vector<T> &out) const { for (int u = 0; u < n; ++u) { if (to[u] != -1) { out[to[u]] += x[u]; }}}
        vector<T> operator()(ulng k) const {
            vector<T> res(n, T(0));
            for (int b = 0; b < 64; ++b) { if (k >> b & 1) { vector<T> out = block[b]; push(hop[b], res, out); res.swap(out); }}
            return res;}
    };
    // BrutePush in 128 bits, since its upper levels leave lng even when the answer for k does not.
    vector<lng> signedPush(const vector<int> &next, const vector<lng> &values, ulng k) {
        auto sums = BrutePush<lll>(next, vector<lll>(values.begin(), values.end()))(k); vector<lng> res;
        for (lll x : sums) { res.push_back(lng(x)); }
        return res;}
    template<class T>
    void pushResult(const FunctionalGraph &g, const vector<int> &next, const string &name) {
        vector<T> values(g.n);
        for (int u = 0; u < g.n; ++u) { values[u] = T(ulng(u * u + 3)); }
        BrutePush<T> brute(next, values);
        for (ulng k : everyCount(g.n)) {
            auto expected = brute(k);
            if (k <= ulng(2 * g.n + 3)) {
                vector<T> literal(g.n, T(0));
                for (int u = 0; u < g.n; ++u) {
                    int v = u; for (ulng x = 1; x <= k && v != -1; ++x) { v = next[v]; if (v != -1) { literal[v] += values[u]; }}}
                check(literal == expected, "push oracle against the literal walks");}
            check(g.pushSumAll(values, k) == expected, "pushSumAll ", name, " k=", k);}}
    // The least pair by the stated order, over the first visits of both walks.
    pair<int, int> bruteRendezvous(const Orbit &r, const Orbit &q) {
        tuple<int, int, bool, int, int> best{INT_MAX, INT_MAX, true, -1, -1};
        for (int x = 0; x < int(r.path.size()); ++x) { for (int y = 0; y < int(q.path.size()); ++y) {
            if (r.path[x] == q.path[y]) { best = min(best, tuple(max(x, y), min(x, y), x < y, x, y)); }}}
        return {std::get<3>(best), std::get<4>(best)};}
    void graphResult(const FunctionalGraph &g, const vector<int> &next, const vector<Orbit> &orbits) {
        walkResult(g, next, orbits); inverseResult(g, orbits);
        int n = int(next.size()); int cyclic = int(g.cycles.size());
        vector<int> terminals;
        for (int u = 0; u < n; ++u) { if (next[u] == -1) { terminals.push_back(u); }}
        for (int u = 0; u < n; ++u) {
            const auto &r = orbits[u]; int i = g.tin[u]; auto a = g.node[i];
            int component = g.cycle[u] == -1 ? cyclic + int(lower_bound(terminals.begin(), terminals.end(), r.entry) - terminals.begin()) : g.cycle[u];
            check(g.component[u] == component, "cycle-first and terminal-ordered component IDs");
            check(g.pre[i] == u && a.up == (next[u] == -1 ? -1 : g.tin[next[u]]) && g.pre[a.skip] == jump(r, ulng(a.len)), "jump pointers");
            check(a.top <= i && i - a.top <= r.tail && g.pre[a.top] == jump(r, ulng(i - a.top)), "successor path of the preorder");
            auto floyd = functionalOrbit(next, u);
            check(floyd.entry == r.entry && floyd.tail == r.tail && floyd.cycle_length == r.length, "constant-space orbit versus visited sequence");
            for (int v = 0; v < n; ++v) {
                const auto &q = orbits[v];
                bool same = r.length ? q.length && g.cycle[u] == g.cycle[v] : !q.length && r.entry == q.entry;
                check((g.component[u] == g.component[v]) == same, "weak-component partition");
                check(g.rendezvous(u, v) == bruteRendezvous(r, q), "rendezvous u=", u, " v=", v);
                // LeetCode 2359, the recipe of the evidence: least longer walk, then least index, over three candidates.
                pair<int, int> least{INT_MAX, -1}, scan = least;
                auto offer = [&](pair<int, int> &res, int w) {
                    int x = w == -1 ? -1 : g.distance(u, w), y = w == -1 ? -1 : g.distance(v, w);
                    if (x != -1 && y != -1) { res = min(res, pair(max(x, y), w)); }};
                auto [x, y] = g.rendezvous(u, v);
                for (int w : {x == -1 ? -1 : g.jump(u, x), g.entry[u], g.entry[v]}) { offer(least, w); }
                for (int w = 0; w < n; ++w) { offer(scan, w); }
                check(least == scan, "closest vertex by index u=", u, " v=", v);}}
        for (ulng k : everyCount(n)) {
            auto all = g.jumpAll(k); check(int(all.size()) == n, "jumpAll size");
            for (int u = 0; u < n; ++u) { check(all[u] == jump(orbits[u], k), "jumpAll u=", u, " k=", k); }
            vector<int> near(n);
            for (const auto &r : orbits) { for (int x = 0; x < int(r.path.size()) && ulng(x) <= k; ++x) { ++near[r.path[x]]; }}
            check(g.predecessorCountAll(k) == near, "predecessorCountAll k=", k);}}
    // Step-by-step walk; past cap steps with pred still true, every further cycle lap adds nothing.
    template<class T, class Op, class P>
    ulng bruteStep(const vector<int> &next, const vector<T> &values, int u, T acc, Op op, P pred, ulng limit, ulng cap) {
        ulng k = 0;
        while (k < limit && u != -1) {
            T value = op(acc, values[u]);
            if (!pred(value)) { break; }
            acc = value; ++k; u = next[u];
            if (k > cap) { return limit; }}
        return k;}
    void stepResult(const vector<int> &next, const vector<string> &words) {
        int n = int(next.size()); vector<lll> weights(n);
        for (int u = 0; u < n; ++u) { weights[u] = (7 * u + 3) % 3; }
        FunctionalGraph g(next); FunctionalGraphFold text(g, words, Monoid{string{}, Concat{}});
        FunctionalGraphFold sum(g, weights, Monoid{lll(0), Sum{}});
        vector<ulng> limits{0, 1, 2, ulng(n), ulng(2 * n + 3), std::numeric_limits<ulng>::max()};
        for (int u = 0; u < n; ++u) {
            for (ulng limit : limits) {
                for (int target : {0, 1, 2, 5, n, 3 * n}) {
                    auto pred = [&](lll x) { return x <= target; };
                    ulng cap = ulng(n) * ulng(target + 2) + ulng(n);
                    check(sum.maxStep(u, pred, limit) == bruteStep(next, weights, u, lll(0), Sum{}, pred, limit, cap),
                          "maxStep sum u=", u, " limit=", limit, " target=", target);}
                for (ulng count : {ulng(0), ulng(1), ulng(n), ulng(2 * n + 3)}) {
                    string goal = text.fold(u, count).value;
                    auto pred = [&](const string &x) { return goal.compare(0, x.size(), x) == 0 && x.size() <= goal.size(); };
                    ulng cap = ulng(n) * ulng(goal.size() + 2) + ulng(n);
                    check(text.maxStep(u, pred, limit) == bruteStep(next, words, u, string{}, Concat{}, pred, limit, cap),
                          "maxStep ordered prefix u=", u, " limit=", limit);}}}}
    // The folds the header and its Lite form share.
    template<class Fold, class T, class Op>
    void foldResult(const Fold &folded, const vector<int> &next, const vector<Orbit> &orbits, const vector<T> &values, T id, Op op) {
        int n = int(next.size());
        for (int u = 0; u < n; ++u) {
            const auto &r = orbits[u]; T value = id;
            if (r.length) { for (int i = r.tail; i < int(r.path.size()); ++i) { value = op(value, values[r.path[i]]); }}
            check(folded.cycleAggregate(u) == pair(bool(r.length), value), "preprocessed cycle rotation");
            for (ulng count = 0; count <= ulng(2 * n + 3); ++count) {
                auto ref = bruteFold(next, values, u, count, id, op); auto actual = folded.fold(u, count);
                check(actual.next == ref.next && actual.count == ref.count && actual.value == ref.value,
                      "ordered explicit-walk fold u=", u, " count=", count);}}}
    template<class T, class Op>
    void aggregateResult(const FunctionalGraph &g, const vector<int> &next, const vector<Orbit> &orbits,
                         const vector<T> &values, T id, Op op) {
        auto expected_cycles = cycles(orbits); vector<T> expected;
        for (const auto &cycle : expected_cycles) {
            T value = id; for (int u : cycle) { value = op(value, values[u]); } expected.push_back(value);}
        check(g.cycleAggregates(values, Monoid{id, op}) == expected, "cycle aggregates in canonical successor order");
        for (int u = 0; u < g.n; ++u) {
            const auto &r = orbits[u]; T value = id;
            if (r.length) { for (int i = r.tail; i < int(r.path.size()); ++i) { value = op(value, values[r.path[i]]); }}
            check(g.cycleAggregate(u, values, Monoid{id, op}) == pair(bool(r.length), value), "cycle rotation starts at orbit entry");}
        foldResult(FunctionalGraphFold(g, values, Monoid{id, op}), next, orbits, values, id, op);
        foldResult(FunctionalGraphFoldLite(next, values, op, id), next, orbits, values, id, op);}
    void runCase(const vector<int> &next, bool matrix_huge = false) {
        ++cases; context = show(next); int n = int(next.size());
        vector<Orbit> orbits; for (int u = 0; u < n; ++u) { orbits.push_back(orbit(next, u)); }
        FunctionalGraph g(next); graphResult(g, next, orbits);
        pushResult<ulng>(g, next, "modulo 2^64"); pushResult<ModIntMini<998244353>>(g, next, "mini"); pushResult<ModInt<998244353>>(g, next, "full");
        walkResult(FunctionalGraphLite(next), next, orbits); inverseResult(JumpInverseLite(next), orbits);
        Graph graph(n, true);
        for (int u = 0; u < n; ++u) { if (next[u] != -1) {
            graph.addEdge(u, next[u], u % 2 ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max());}}
        graphResult(FunctionalGraph(graph), next, orbits); graphResult(FunctionalGraph(CsrGraph(graph)), next, orbits);
        check(FunctionalGraph::successors(graph) == next && FunctionalGraph::successors(CsrGraph(graph)) == next, "explicit successor adapters");
        vector<string> words(n); vector<Matrix> matrices(n); vector<lll> weights(n);
        for (int u = 0; u < n; ++u) {
            words[u] = u % 3 ? "[" + std::to_string(u) + "]" : "";
            matrices[u] = {1 + u, 1, 1 + u % 2, 2 + u}; weights[u] = u % 2 ? -(u + 1) : u + 1;}
        aggregateResult(g, next, orbits, words, string{}, Concat{});
        aggregateResult(g, next, orbits, matrices, IDENTITY, Multiply{});
        if (matrix_huge || n <= 4) { stepResult(next, words); }
        FunctionalGraphFold sum(g, weights, Monoid{lll(0), Sum{}}); ReferenceFold<lll, Sum> ref(next, weights, 0, Sum{});
        FunctionalGraphFoldLite sum_lite(next, weights, Sum{}, lll(0));
        for (int u = 0; u < n; ++u) { for (ulng count : counts(n)) {
            auto a = sum.fold(u, count); auto b = ref.fold(u, count); auto c = sum_lite.fold(u, count);
            check(a.next == b.next && a.count == b.count && a.value == b.value && c.next == b.next && c.count == b.count && c.value == b.value,
                  "64-level exact sum fold u=", u, " count=", count);}}
        if (matrix_huge) {
            FunctionalGraphFold folded(g, matrices, Monoid{IDENTITY, Multiply{}});
            FunctionalGraphFoldLite lite(next, matrices, Multiply{}, IDENTITY);
            ReferenceFold<Matrix, Multiply> reference(next, matrices, IDENTITY, Multiply{});
            for (int u = 0; u < n; ++u) { for (ulng count : counts(n)) {
                auto a = folded.fold(u, count); auto b = reference.fold(u, count); auto c = lite.fold(u, count);
                check(a.next == b.next && a.count == b.count && a.value == b.value && c.next == b.next && c.count == b.count && c.value == b.value, "64-level noncommutative matrix fold");}}}
        for (lng mod : {lng(7), lng(1000000007)}) {
            if (n > 40) { break; }
            // Runtime state: a capturing lambda through the Monoid adapter, against the same walk fold by hand.
            auto plus = [mod](lll x, lll y) { return lll((x + y) % mod); };
            vector<lll> w(n); for (int u = 0; u < n; ++u) { w[u] = lll((u * 7919 + 13) % mod); }
            FunctionalGraphFold modFold(g, w, Monoid{lll(0), plus});
            for (int u = 0; u < n; ++u) { for (ulng count : counts(n)) {
                auto a = modFold.fold(u, count); auto b = bruteFold(next, w, u, min(count, ulng(4 * n + 4)), lll(0), plus);
                if (count <= ulng(4 * n + 4)) { check(a.next == b.next && a.value == b.value, "stateful fold u=", u); }}}
            vector<lll> want; for (const auto &cycle : cycles(orbits)) { lll v = 0; for (int u : cycle) { v = plus(v, w[u]); } want.push_back(v); }
            check(g.cycleAggregates(w, Monoid{lll(0), plus}) == want, "stateful cycleAggregates");}
        check(g.successor == next, "all operations preserve source graph");}
    void exhaustive() {
        int bound = mode == "quick" ? 3 : mode == "full" ? 5 : 6;
        for (int n = 0; n <= bound; ++n) {
            int total = 1; for (int u = 0; u < n; ++u) { total *= n + 1; }
            for (int code = 0; code < total; ++code) {
                vector<int> next(n); int value = code;
                for (int &v : next) { v = value % (n + 1) - 1; value /= n + 1; }
                runCase(next);}}
        cout << "PASS exhaustive partial successor maps n<=" << bound << " cases=" << cases << '\n';}
    void randomCases() {
        std::mt19937_64 rng(seed); int rounds = mode == "quick" ? 80 : mode == "full" ? 700 : 5000;
        for (int trial = 0; trial < rounds; ++trial) {
            int n = 1 + int(rng() % 13); vector<int> next(n);
            for (int &v : next) { v = int(rng() % (n + 1)) - 1; }
            if (trial % 3 == 0) {
                iota(next.begin(), next.end(), 0); std::shuffle(next.begin(), next.end(), rng);}
            runCase(next, true);}
        cout << "PASS random partial maps/permutations and huge noncommutative matrix folds rounds=" << rounds << '\n';}
    // Both headers' forms on one large map, against walks followed for all vertices at once by jumpAll.
    void large(const FunctionalGraph &g, const vector<int> &next) {
        FunctionalGraphLite walks(next); JumpInverseLite inverse(next); FunctionalGraphFoldLite folds(next, vector<lll>(g.n, 1), Sum{}, lll(0));
        std::mt19937_64 rng(seed); vector<lng> weights(g.n);
        for (lng &x : weights) { x = lng(rng() % 1000); }
        FunctionalGraphFold fold(g, weights, Monoid{lng(0), [](lng a, lng b) { return a + b; }});
        for (ulng k : {ulng(0), ulng(1), ulng(g.n / 3), ulng(g.n), std::numeric_limits<ulng>::max()}) {
            auto all = g.jumpAll(k); vector<int> count(g.n); bool ok = true;
            for (int v : all) { if (v != -1) { ++count[v]; }}
            for (int u = 0; u < g.n; ++u) {
                ok = ok && g.jump(u, k) == all[u] && walks.jump(u, k) == all[u] && g.jumpInverseCount(u, k) == count[u] && inverse.jumpInverseCount(u, k) == count[u];}
            check(ok, "large jump and jumpInverseCount k=", k);}
        for (int round = 0; round < 1000; ++round) {
            int u = int(rng() % g.n), v = int(rng() % g.n); auto [x, y] = g.rendezvous(u, v);
            check((x == -1) == (g.component[u] != g.component[v]) && (x == -1 || g.jump(u, x) == g.jump(v, y)), "large rendezvous meets");
            check(walks.distance(u, v) == g.distance(u, v) && walks.firstMeeting(u, v) == g.firstMeeting(u, v) && walks.orbitLength(u) == g.orbitLength(u), "large Lite walks");
            auto a = folds.fold(u, ulng(v)); check(a.next == g.jump(u, ulng(v)) && a.value == lll(a.count), "large Lite folds");}
        for (int round = 0; round < 5; ++round) {
            int u = int(rng() % g.n), v = u; ulng k = rng() % ulng(2 * g.n), used = 0; lng sum = 0;
            for (; used < k && v != -1; ++used) { sum += weights[v]; v = next[v]; }
            auto a = fold.fold(u, k); check(a.next == v && a.count == used && a.value == sum, "large fold against the literal walk");}}
    // Branching maps of a few hundred vertices, deep and shallow, past the sizes runCase enumerates.
    void branching() {
        std::mt19937_64 rng(seed + 1); int rounds = mode == "quick" ? 6 : mode == "full" ? 60 : 300;
        for (int trial = 0; trial < rounds; ++trial) {
            int n = 100 + int(rng() % 200), reach = 1 + int(rng() % (trial % 2 ? 4 : n)); vector<int> next(n), name(n);
            iota(name.begin(), name.end(), 0); std::shuffle(name.begin(), name.end(), rng);
            for (int u = 0; u < n; ++u) { next[name[u]] = u ? name[max(0, u - 1 - int(rng() % reach))] : trial % 3 ? name[rng() % n] : -1; }
            context = "branching trial=" + std::to_string(trial) + " " + show(next); ++cases;
            vector<Orbit> orbits; for (int u = 0; u < n; ++u) { orbits.push_back(orbit(next, u)); }
            FunctionalGraph g(next); FunctionalGraphLite lite(next); JumpInverseLite inverse(next); vector<lng> values(n);
            for (lng &x : values) { x = lng(rng() % 2001) - 1000; }
            auto plus = [](lng a, lng b) { return a + b; }; FunctionalGraphFold fold(g, values, Monoid{lng(0), plus});
            for (ulng k : {ulng(0), ulng(1), ulng(2), rng() % n, rng() % n, ulng(n), rng()}) {
                auto near = g.predecessorCountAll(k); vector<int> count(n), reached(n);
                for (int u = 0; u < n; ++u) {
                    int v = jump(orbits[u], k); if (v != -1) { ++count[v]; }
                    check(g.jump(u, k) == v && lite.jump(u, k) == v, "branching jump u=", u, " k=", k);
                    for (int x = 0; x < int(orbits[u].path.size()) && ulng(x) <= k; ++x) { ++reached[orbits[u].path[x]]; }}
                check(near == reached, "branching predecessorCountAll k=", k);
                for (int v = 0; v < n; ++v) {
                    auto a = g.jumpInverse(v, k), b = inverse.jumpInverse(v, k); sort(a.begin(), a.end()); sort(b.begin(), b.end());
                    check(a == b && int(a.size()) == count[v] && g.jumpInverseCount(v, k) == count[v], "branching jumpInverse v=", v, " k=", k);
                    for (int u : a) { check(jump(orbits[u], k) == v, "branching preimage u=", u, " k=", k); }}
                if (k <= ulng(n)) { check(g.pushSumAll(values, k) == signedPush(next, values, k), "branching pushSumAll k=", k); }}
            for (int round = 0; round < 300; ++round) {
                int u = int(rng() % n), v = int(rng() % n);
                check(g.rendezvous(u, v) == bruteRendezvous(orbits[u], orbits[v]), "branching rendezvous u=", u, " v=", v);
                int d = distance(orbits[u], v), m = meeting(next, u, v);
                check(g.distance(u, v) == d && lite.distance(u, v) == d && g.firstMeeting(u, v) == m && lite.firstMeeting(u, v) == m,
                      "branching distance and firstMeeting u=", u, " v=", v);
                ulng k = rng() % ulng(2 * n); auto a = fold.fold(u, k); auto b = bruteFold(next, values, u, k, lng(0), plus);
                check(a.next == b.next && a.count == b.count && a.value == b.value, "branching fold u=", u, " k=", k);}
            for (lng &x : values) { x = lng(rng() % 1000); }
            FunctionalGraphFold steps(g, values, Monoid{lng(0), plus});
            for (int round = 0; round < 300; ++round) {
                int u = int(rng() % n); ulng limit = round % 2 ? ULLONG_MAX : rng() % ulng(3 * n);
                lng goal = lng(rng() % (round % 3 ? 500 * ulng(orbits[u].path.size()) : 5000 * ulng(n)));
                auto pred = [&](lng x) { return x <= goal; };
                // On a cycle whose labels are all 0, the first n steps decide: the goal is passed there or never.
                bool still = orbits[u].length && std::all_of(orbits[u].path.begin() + orbits[u].tail, orbits[u].path.end(), [&](int v) { return !values[v]; });
                ulng want = bruteStep(next, values, u, lng(0), plus, pred, still ? min(limit, ulng(n)) : limit, ULLONG_MAX);
                if (still && want == ulng(n)) { want = limit; }
                check(steps.maxStep(u, pred, limit) == want, "branching maxStep u=", u, " goal=", goal, " limit=", limit);}}
        cout << "PASS branching maps of 100 to 299 vertices rounds=" << rounds << '\n';}
    // Every loop ends past a broken contract (03-cpp.md, Toolchain and Judges): maxStep with a predicate that is not
    // monotone, signed pushes at their bound, and in the build without assertions invalid vertices.
    void bounded() {
        context = "bounded"; auto plus = [](lng a, lng b) { return a + b; };
        FunctionalGraph g(vector<int>{1, 2, 3, 0}); FunctionalGraphFold ones(g, vector<lng>(4, 1), Monoid{lng(0), plus});
        check(ones.maxStep(1, [](lng x) { return x != 4; }) < 8, "maxStep past a rejected lap");
        FunctionalGraphFold real(FunctionalGraph(vector<int>{0}), vector<double>{1}, Monoid{0.0, [](double a, double b) { return a + b; }});
        check(real.maxStep(0, [](double x) { return x <= 9007199254740992.0; }) >= 9007199254740992ULL, "maxStep past rounding");
        // Rounded sums on a chain and a cycle: 2^53 absorbs one label 1, but no block of at least three, so each skip is rejected.
        for (int last : {-1, 0}) {
            int n = 4096; vector<int> path(n); iota(path.begin(), path.end(), 1); path.back() = last;
            vector<double> labels(n, 1); labels[0] = 9007199254740992.0; int calls = 0;
            FunctionalGraphFold rounded(FunctionalGraph(path), labels, Monoid{0.0, [](double a, double b) { return a + b; }});
            rounded.maxStep(0, [&](double x) { ++calls; return x <= 9007199254740992.0; });
            check(calls <= 200, "maxStep calls with rounded sums: ", calls);}
        // A fold or a limit short of a lap forms no whole lap, whose sum leaves lng (UBSan).
        vector<lng> halves{1LL << 62, 0, 0, 1LL << 62}; vector<int> ring{1, 2, 3, 0};
        check(FunctionalGraphFold(g, halves, Monoid{lng(0), plus}).fold(0, 2).value == 1LL << 62
              && FunctionalGraphFoldLite(ring, halves, plus, lng(0)).fold(0, 2).value == 1LL << 62, "fold short of a lap");
        FunctionalGraphFold tail(FunctionalGraph(vector<int>{1, 2, 3, 0, 0}), vector<lng>{1LL << 62, 0, 0, 1LL << 62, 1}, Monoid{lng(0), plus});
        for (ulng limit : {0, 1, 2}) { check(tail.maxStep(4, [](lng x) { return x >= 0; }, limit) == limit, "maxStep short of a lap limit=", limit); }
        lng big = std::numeric_limits<lng>::max() / 21; vector<int> next{-1, 0, 0, 0, 1, 2, 3, 8, 9, 7, 7}; vector<lng> values(next.size(), 0);
        for (int u : {4, 5, 7}) { values[u] = u == 5 ? -big : big; }
        for (ulng k = 0; k <= 7; ++k) { check(FunctionalGraph(next).pushSumAll(values, k) == signedPush(next, values, k), "signed pushSumAll at its bound k=", k); }
#ifdef NDEBUG
        FunctionalGraphLite lite(g.successor); JumpInverseLite inverse(g.successor);
        FunctionalGraphFoldLite sums(g.successor, vector<lng>(4, 1), plus, lng(0));
        for (int u : {-1, 4, INT_MIN, INT_MAX}) {
            check(g.jump(u, 9) == -1 && lite.jump(u, 9) == -1 && g.firstMeeting(u, 0) == -1 && g.firstMeeting(0, u) == -1, "invalid vertex walks");
            check(lite.firstMeeting(u, 0) == -1 && lite.firstMeeting(0, u) == -1, "invalid vertex Lite meeting");
            check(g.jumpInverse(u, 9).empty() && !g.jumpInverseCount(u, 9) && inverse.jumpInverse(u, 9).empty() && !inverse.jumpInverseCount(u, 9), "invalid vertex preimages");
            check(!ones.fold(u, 9).count && !sums.fold(u, 9).count && !ones.cycleAggregate(u).first && !sums.cycleAggregate(u).first, "invalid vertex folds");
            check(!g.cycleAggregate(u, vector<lng>(4, 1), Monoid{lng(0), plus}).first && !ones.maxStep(u, [](lng) { return true; }), "invalid vertex aggregates");}
#endif
        cout << "PASS bounded past broken contracts\n";}
    void boundaries() {
        FunctionalGraph empty; context = "default empty graph";
        check(empty.n == 0 && empty.successor.empty() && empty.cycles.empty(), "default constructor");
        int n = mode == "quick" ? 20000 : mode == "full" ? 200000 : 500000;
        vector<int> next(n); iota(next.begin(), next.end(), 1); next.back() = -1;
        {
            FunctionalGraph g(next); context = "terminating chain n=" + std::to_string(n);
            check(g.entry[0] == n - 1 && g.depth[0] == n - 1 && g.cycles.empty(), "large terminal decomposition");
            auto r = functionalOrbit(next, 0); check(r.entry == n - 1 && r.tail == n - 1 && !r.cycle_length, "large constant-space orbit");
            check(g.jump(0, n - 1) == n - 1 && g.jump(0, n) == -1 && g.jump(0, std::numeric_limits<ulng>::max()) == -1, "large terminal jumps");
            check(g.distance(0, n - 1) == n - 1 && g.distance(n - 1, 0) == -1, "large terminal distances");
            check(g.firstMeeting(0, 1) == -1 && g.firstMeeting(n - 1, n - 1) == 0, "termination is never a meeting");
            FunctionalGraphFold fold(g, vector<lll>(n, 1), Monoid{lll(0), Sum{}});
            auto a = fold.fold(0, std::numeric_limits<ulng>::max());
            check(a.next == -1 && a.count == ulng(n) && a.value == n, "large fold consumes terminal once");
            auto all = g.jumpAll(ulng(n / 2)); bool ok = true;
            for (int u = 0; u < n; ++u) { ok = ok && all[u] == (u + n / 2 < n ? u + n / 2 : -1); }
            check(ok, "large terminal jumpAll");
            check(fold.maxStep(0, [](lll) { return true; }) == ulng(n) && fold.maxStep(0, [&](lll x) { return x <= n / 3; }) == ulng(n / 3),
                  "large terminal maxStep");
            check(g.jumpInverse(n - 1, ulng(n - 1)) == vector<int>{0} && g.jumpInverseCount(n - 1, ulng(n)) == 0, "large terminal jumpInverse");
            auto near = g.predecessorCountAll(ulng(n / 2)); ok = true;
            for (int u = 0; u < n; ++u) { ok = ok && near[u] == min(u, n / 2) + 1; }
            check(ok, "large terminal predecessorCountAll");
            large(g, next); }
        next.back() = 0;
        {
            FunctionalGraph g(next); context = "cycle n=" + std::to_string(n);
            check(g.cycles.size() == 1 && int(g.cycles[0].size()) == n, "large cycle decomposition");
            ulng count = std::numeric_limits<ulng>::max();
            check(g.jump(0, count) == int(count % n) && g.distance(n - 1, 0) == 1 && g.firstMeeting(0, 1) == -1, "large cycle queries");
            auto r = functionalOrbit(next, 0); check(r.entry == 0 && r.tail == 0 && r.cycle_length == n, "large constant-space cycle orbit");
            FunctionalGraphFold fold(g, vector<lll>(n, 1), Monoid{lll(0), Sum{}}); auto a = fold.fold(0, count);
            check(a.next == int(count % n) && a.count == count && a.value == lll(count), "large full-range cycle fold");
            auto all = g.jumpAll(count); bool ok = true;
            for (int u = 0; u < n; ++u) { ok = ok && all[u] == int((u + count % n) % n); }
            check(ok, "large cycle full-range jumpAll");
            check(fold.maxStep(1, [](lll x) { return x <= lll(1) << 62; }) == 1ULL << 62 && fold.maxStep(1, [](lll) { return true; }) == count,
                  "large cycle full-range maxStep");
            auto pushed = g.pushSumAll(vector<ulng>(n, 1), count); ok = true;
            for (ulng x : pushed) { ok = ok && x == count; }
            check(ok, "large cycle full-range pushSumAll");
            large(g, next); }
        next.back() = n / 2;
        {
            FunctionalGraph g(next); context = "long tail into cycle n=" + std::to_string(n);
            check(g.firstMeeting(0, n / 2) == n / 2, "different depths with aligned cycle phase");
            check(g.distance(0, n - 1) == n - 1 && g.distance(n - 1, 0) == -1, "tail/cycle reachability");
            large(g, next); }
        std::fill(next.begin(), next.end(), 0);
        {
            FunctionalGraph g(next); context = "star onto a loop n=" + std::to_string(n);
            JumpInverseLite lite(next); lng total = 0;
            for (int i = 0; i < n; ++i) { total += g.jumpInverseCount(0, ulng(i) + 1) + lite.jumpInverseCount(0, ulng(i) + 1); }
            check(total == 2 * lng(n) * n && int(g.jumpInverse(0, 1).size()) == n, "counting without listing");
            large(g, next); }
        vector<int> fixture{2, 2, 3, 4, 3, -1, 5}; runCase(fixture, true);
        FunctionalGraph original(fixture), copy = original; auto moved = std::move(copy);
        fixture[2] = -1; original = FunctionalGraph(fixture);
        context = "copy/move/reassignment and external successor mutation";
        check(moved.jump(0, 3) == 4 && original.jump(0, 3) == -1, "graph snapshots and rebuild");
        vector<string> words(moved.n, "x"); FunctionalGraphFold folded(moved, words, Monoid{string(), Concat{}});
        words[0] = "bad"; auto fold_copy = folded; auto fold_moved = std::move(fold_copy);
        folded = FunctionalGraphFold(original, words, Monoid{string(), Concat{}});
        check(fold_moved.fold(0, 3).value == "xxx" && folded.fold(0, 3).value == "badx", "fold label/graph ownership and assignment");
        std::mt19937_64 rng(seed); vector<int> name(n); iota(name.begin(), name.end(), 0); std::shuffle(name.begin(), name.end(), rng);
        for (int shape = 0; shape < 3; ++shape) {
            for (int u = 0; u < n; ++u) {
                int v = shape == 0 ? int(rng() % n) : u ? max(0, u - 1 - int(rng() % (shape == 1 ? 8 : u))) : -1;
                next[name[u]] = v == -1 ? -1 : name[v];}
            context = "large branching shape=" + std::to_string(shape); large(FunctionalGraph(next), next);}
        cout << "PASS stack-safe terminal chains/cycles/tails n=" << n << ", copy/move/snapshot/rebuild\n";}
    // Printing (05-testing.md, Coverage).
    void printing() {
        context = "printing";
        vector<int> next{1, 2, 1, -1, 3}, none; FunctionalGraph g(next); auto plus = [](int a, int b) { return a + b; };
        string cyclic = "cycle: {0, 0, 0, -1, -1}\nentry: {1, 1, 2, 3, 3}\ndepth: {1, 0, 0, 0, 1}\nposition: {-1, 0, 1, -1, -1}\n";
        string empty = "cycle: {}\nentry: {}\ndepth: {}\nposition: {}\n", spans = "tin: {2, 1, 0, 3, 4}\ntout: {3, 3, 1, 5, 5}\n";
        check(printOf(g) == "1 2 1 -1 3" && printOf(FunctionalGraph()) == "", "FunctionalGraph <<");
        check(viewOf(g) == "successor: {1, 2, 1, -1, 3}\ncomponent: {0, 0, 0, 1, 1}\n" + cyclic + spans + "cycles: {{1, 2}}\n", "FunctionalGraph hook");
        check(viewOf(FunctionalGraph()) == "successor: {}\ncomponent: {}\n" + empty + "tin: {}\ntout: {}\ncycles: {}\n", "empty FunctionalGraph hook");
        string lite = "successor: {1, 2, 1, -1, 3}\n" + cyclic, bare = "successor: {}\n" + empty;
        check(viewOf(FunctionalGraphLite(next)) == lite + spans + "cycles: {{1, 2}}\n" && viewOf(JumpInverseLite(next)) == viewOf(FunctionalGraphLite(next)), "Lite hooks");
        check(viewOf(FunctionalGraphLite()) == bare + "tin: {}\ntout: {}\ncycles: {}\n" && viewOf(JumpInverseLite()) == viewOf(FunctionalGraphLite()), "empty Lite hooks");
        FunctionalGraphFold f(g, vector<int>{5, 6, 7, 8, 9}, Monoid{0, plus}), void_fold(FunctionalGraph(), vector<int>(), Monoid{0, plus});
        check(printOf(f) == "1 2 1 -1 3\n5 6 7 8 9" && printOf(void_fold) == "\n", "FunctionalGraphFold <<");
        check(viewOf(f) == viewOf(g) + "values: {5, 6, 7, 8, 9}\n" && viewOf(void_fold) == viewOf(FunctionalGraph()) + "values: {}\n", "FunctionalGraphFold hook");
        FunctionalGraphFoldLite fl(next, vector<int>{5, 6, 7, 8, 9}, plus, 0), el(none, vector<int>(), plus, 0);
        check(viewOf(fl) == lite + "cycles: {{1, 2}}\nvalues: {5, 6, 7, 8, 9}\n" && viewOf(el) == bare + "cycles: {}\nvalues: {}\n", "FunctionalGraphFoldLite hook");
        check(printOf(f.fold(4, 9)) == "-1 2 17" && viewOf(f.fold(4, 9)) == "next: -1\ncount: 2\nvalue: 17\n" && viewOf(fl.fold(4, 9)) == viewOf(f.fold(4, 9)), "FunctionalFoldResult");
        check(printOf(functionalOrbit(next, 0)) == "1 1 2" && viewOf(functionalOrbit(next, 4)) == "entry: 3\ntail: 1\ncycle_length: 0\n", "FunctionalOrbit");
        cout << "PASS printing: << and debugView of the header's and the Lite form's structs\n";}
    void invalid(const string &name) {
        FunctionalGraph g(vector<int>{1, -1}); vector<int> next{1, -1}; vector<string> words{"a", "b"};
        FunctionalGraphFold fold(g, words, Monoid{string(), Concat{}});
        FunctionalGraphLite lite(next); JumpInverseLite inverse(next); FunctionalGraphFoldLite lite_fold(next, words, Concat{}, string());
        if (name == "successor-negative") { FunctionalGraph bad(vector<int>{-2}); }
        else if (name == "successor-high") { FunctionalGraph bad(vector<int>{1}); }
        else if (name == "undirected") { FunctionalGraph bad(Graph(2)); }
        else if (name == "two-successors" || name == "parallel-successors" || name == "csr-parallel") {
            Graph graph(2, true); graph.addEdge(0, 1); graph.addEdge(0, name == "two-successors" ? 0 : 1);
            if (name == "csr-parallel") { FunctionalGraph bad{CsrGraph(graph)}; }
            else { FunctionalGraph bad(graph); }}
        else if (name == "csr-undirected") { FunctionalGraph bad{CsrGraph(Graph(2))}; }
        else if (name == "jump-negative") { g.jump(-1, 0); }
        else if (name == "jump-high") { g.jump(2, 0); }
        else if (name == "distance-negative") { g.distance(-1, 0); }
        else if (name == "distance-high") { g.distance(0, 2); }
        else if (name == "reachable-high") { g.reachable(2, 0); }
        else if (name == "meeting-negative") { g.firstMeeting(0, -1); }
        else if (name == "meeting-high") { g.firstMeeting(2, 0); }
        else if (name == "empty-jump") { FunctionalGraph(vector<int>{}).jump(0, 0); }
        else if (name == "orbit-negative") { functionalOrbit(next, -1); }
        else if (name == "orbit-high") { functionalOrbit(next, 2); }
        else if (name == "aggregate-size") { g.cycleAggregates(vector<string>{"a"}, Monoid{string{}, Concat{}}); }
        else if (name == "rotated-size") { g.cycleAggregate(0, vector<string>{"a"}, Monoid{string{}, Concat{}}); }
        else if (name == "rotated-high") { g.cycleAggregate(2, words, Monoid{string{}, Concat{}}); }
        else if (name == "fold-size") { FunctionalGraphFold bad(g, vector<string>{"a"}, Monoid{string(), Concat{}}); }
        else if (name == "fold-negative") { fold.fold(-1, 0); }
        else if (name == "fold-high") { fold.fold(2, 0); }
        else if (name == "fold-cycle-high") { fold.cycleAggregate(2); }
        else if (name == "inverse-negative") { g.jumpInverse(-1, 0); }
        else if (name == "inverse-high") { g.jumpInverse(2, 0); }
        else if (name == "inverse-count-high") { g.jumpInverseCount(2, 0); }
        else if (name == "rendezvous-negative") { g.rendezvous(-1, 0); }
        else if (name == "rendezvous-high") { g.rendezvous(0, 2); }
        else if (name == "orbit-length-high") { g.orbitLength(2); }
        else if (name == "push-size") { g.pushSumAll(vector<lng>{1}, 1); }
        else if (name == "lite-successor-negative") { FunctionalGraphLite bad(vector<int>{-2}); }
        else if (name == "lite-successor-high") { FunctionalGraphLite bad(vector<int>{1}); }
        else if (name == "lite-jump-high") { lite.jump(2, 0); }
        else if (name == "lite-distance-negative") { lite.distance(-1, 0); }
        else if (name == "lite-distance-high") { lite.distance(0, 2); }
        else if (name == "lite-meeting-negative") { lite.firstMeeting(-1, 0); }
        else if (name == "lite-meeting-high") { lite.firstMeeting(0, 2); }
        else if (name == "lite-orbit-length-high") { lite.orbitLength(2); }
        else if (name == "lite-inverse-high") { inverse.jumpInverse(2, 0); }
        else if (name == "lite-fold-size") { FunctionalGraphFoldLite bad(next, vector<string>{"a"}, Concat{}, string()); }
        else if (name == "lite-fold-high") { lite_fold.fold(2, 0); }
        else if (name == "lite-fold-cycle-high") { lite_fold.cycleAggregate(2); }
        else if (name == "step-high") { fold.maxStep(2, [](const string &) { return true; }); }
        else if (name == "step-identity") { fold.maxStep(0, [](const string &x) { return !x.empty(); }); }
        else { throw std::runtime_error("unknown invalid probe " + name); }}
} // namespace

int main(int argc, char **argv) {
    try {
        for (int i = 1; i < argc; ++i) {
            string arg = argv[i];
            if (arg == "--mode") { mode = argv[++i]; }
            else if (arg == "--seed") { seed = std::stoull(argv[++i]); }
            else if (arg == "--invalid") { invalid(argv[++i]); return 2; }}
        exhaustive(); randomCases(); branching(); bounded(); boundaries(); printing();
        cout << "PASS functional graph seed=" << seed << " mode=" << mode << " cases=" << cases << " checks=" << checks << '\n';} catch (const std::exception &e) {
        cerr << "FAIL functional graph seed=" << seed << " mode=" << mode << ' ' << e.what() << '\n'; return 1;}}
