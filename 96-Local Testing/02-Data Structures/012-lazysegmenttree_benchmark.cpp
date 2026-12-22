#include "../../02-Data Structures/012-lazysegmenttree.hpp"

namespace {
    using Clock = std::chrono::steady_clock;
    constexpr int Q = 1000000;
    // The array as a point-update tree over its differences, a node holding (sum, least prefix sum); an add changes two points.
    struct Differences {
        using P = pair<lng, lng>;
        static constexpr lng TOP = 1LL << 60;
        int n, base = 1;
        vector<P> t;
        explicit Differences(const vector<lng> &v) : n(int(v.size())) {
            while (base < n) { base *= 2; }
            t.assign(2 * base, {0, TOP});
            for (int i = 0; i < n; ++i) { lng x = v[i] - (i ? v[i - 1] : 0); t[base + i] = {x, x}; }
            for (int k = base - 1; k; --k) { t[k] = op(t[2 * k], t[2 * k + 1]); }}
        static P op(const P &a, const P &b) { return {a.first + b.first, min(a.second, a.first + b.second)}; }
        void suffix(int i, lng x) {
            if (i == n) { return; }
            int k = i + base; t[k].first += x; t[k].second += x;
            while (k >>= 1) { t[k] = op(t[2 * k], t[2 * k + 1]); }}
        void add(int l, int r, lng x) { suffix(l, x); suffix(r, -x); }
        lng prod(int l, int r) const {
            P a{0, TOP}, b = a;
            int from = l + base;
            for (int i = from, j = r + base; i < j; i >>= 1, j >>= 1) {
                if (i & 1) { a = op(a, t[i++]); }
                if (j & 1) { b = op(t[--j], b); }}
            lng res = op(a, b).second;
            for (; from; from >>= 1) { if (from & 1) { res += t[--from].first; }}
            return res;}
    };
    struct Lazy : LazySegmentTree<RangeAddRangeMin<lng>> {
        using LazySegmentTree<RangeAddRangeMin<lng>>::LazySegmentTree;
        void add(int l, int r, lng x) { apply(l, r, x); }
    };
    // The minimum with its leftmost index: stored in the nodes, on the lazy tree, or searched for after the plain minimum.
    using Index = MinIndex<lng>;
    struct Stored : StarrySkyTree<lng, Index> { using StarrySkyTree<lng, Index>::StarrySkyTree; };
    struct LazyIndex : LazySegmentTree<RangeAddRangeMinIndex<lng>> {
        static vector<Index::S> leaves(const vector<lng> &v) { vector<Index::S> s; for (lng x : v) { s.push_back(Index::leaf(lng(s.size()), x)); } return s; }
        explicit LazyIndex(const vector<lng> &v) : LazySegmentTree<RangeAddRangeMinIndex<lng>>(leaves(v)) {}
        void add(int l, int r, lng x) { apply(l, r, x); }
    };
    struct Searched : StarrySkyTree<lng> {
        using StarrySkyTree<lng>::StarrySkyTree;
        Index::S prod(int l, int r) const { lng x = StarrySkyTree<lng>::prod(l, r); return {x, maxRight(l, [&](lng y) { return y > x; })}; }
    };
    ulng digest(lng x) { return ulng(x); }
    ulng digest(const Index::S &s) { return ulng(s.x) * 1000003 + ulng(s.i); }
    template<typename T> pair<double, ulng> run(int n) {
        std::mt19937_64 rng(20261222);
        vector<lng> v(n);
        for (lng &x : v) { x = lng(rng() % 1000000); }
        auto start = Clock::now();
        T t(v); ulng h = 0;
        for (int q = 0; q < Q; ++q) {
            int l = int(rng() % ulng(n)), r = int(rng() % ulng(n));
            if (l > r) { swap(l, r); }
            if (rng() & 1) { t.add(l, r + 1, lng(rng() % 2001) - 1000); }
            else { h = h * 31 + digest(t.prod(l, r + 1)); }}
        return {std::chrono::duration<double, std::milli>(Clock::now() - start).count(), h};}
} // namespace

using Work = vector<pair<string, pair<double, ulng> (*)(int)>>;
bool table(const Work &work) {
    for (int n : {1000, 200000, 1000000}) {
        vector<vector<double>> ms(work.size());
        ulng h0 = 0;
        for (int rep = 0; rep < 5; ++rep) {
            for (size_t k = 0; k < work.size(); ++k) {
                auto [time, h] = work[k].second(n);
                if ((rep || k) && h != h0) { std::cerr << "checksum mismatch " << work[k].first << " n=" << n << '\n'; return false; }
                h0 = h; ms[k].push_back(time);}}
        for (size_t k = 0; k < work.size(); ++k) {
            sort(ms[k].begin(), ms[k].end());
            std::cout << work[k].first << " n=" << n << " q=" << Q << " median_ms=" << std::fixed << std::setprecision(1) << ms[k][2] << " checksum=" << h0 << '\n';}}
    return true;}

int main() {
    return !(table({{"StarrySkyTree", run<StarrySkyTree<lng>>}, {"differences", run<Differences>}, {"LazySegmentTree", run<Lazy>}})
             && table({{"StarrySkyTree MinIndex", run<Stored>}, {"StarrySkyTree and maxRight", run<Searched>}, {"LazySegmentTree MinIndex", run<LazyIndex>}}));}
