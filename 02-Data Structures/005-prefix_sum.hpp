#pragma once

#include "../01-Core/01-template.hpp"

namespace prefix_sum_detail {
    // T: O(1), M: O(1)
    inline int checkedSize(size_t n) { assert(n < size_t(INT_MAX)); return int(n); }

    // T: O(k), M: O(k); row-major strides over max(n_i + pad, 1) cells per axis, returning their product capped at INT_MAX + 1.
    inline lng strides(const vector<int> &n, int pad, vector<int> &stride) {
        lng total = 1;
        stride.assign(n.size(), 0);
        for (int i = int(n.size()); i-- > 0;) {
            stride[i] = int(total);
            total = min(total * max(lng(n[i]) + pad, lng(1)), lng(INT_MAX) + 1);}
        return total;}

    // T: O(k), M: O(1); asserts 0 <= lo_i <= hi_i <= n_i on every axis, then reports whether the box is empty on any.
    inline bool emptyBox(const vector<int> &lo, const vector<int> &hi, const vector<int> &n) {
        assert(lo.size() == n.size() && hi.size() == n.size());
        bool empty = false;
        for (int i = 0; i < int(n.size()); ++i) {
            assert(0 <= lo[i] && lo[i] <= hi[i] && hi[i] <= n[i]);
            if (lo[i] < 0 || lo[i] >= hi[i] || hi[i] > n[i]) { empty = true; }}
        return empty;}

    // T: O(N * log(N + 1) + k), M: O(1); prefix sums along every axis of a flat row-major array of N cells, in place.
    template<typename T>
    void integrateAxes(vector<T> &a, const vector<int> &stride) {
        int total = int(a.size());
        for (int i = 0; total && i < int(stride.size()); ++i) {
            int s = stride[i], block = i ? stride[i - 1] : total;
            for (int b = 0; s < block && b < total; b += block) {
                for (int j = b + s; j < b + block; ++j) { a[j] += a[j - s]; }}}}

    // T: O(N * log(N + 1) + k), M: O(1); the inverse of integrateAxes, in place.
    template<typename T>
    void differentiateAxes(vector<T> &a, const vector<int> &stride) {
        int total = int(a.size());
        for (int i = 0; total && i < int(stride.size()); ++i) {
            int s = stride[i], block = i ? stride[i - 1] : total;
            for (int b = 0; s < block && b < total; b += block) {
                for (int j = b + block - 1; j >= b + s; --j) { a[j] -= a[j - s]; }}}}

    // T: O(n * m), M: O(1); dimensions of a 3D vector, asserting equal plane and row lengths.
    template<typename T>
    array<int, 3> shape3D(const vector<vector<vector<T>>> &a) {
        int n = checkedSize(a.size()), m = n ? checkedSize(a[0].size()) : 0, k = m ? checkedSize(a[0][0].size()) : 0;
        assert(std::ranges::all_of(a, [&](const vector<vector<T>> &plane) {
            return plane.size() == size_t(m) && std::ranges::all_of(plane, [&](const vector<T> &row) { return row.size() == size_t(k); });}));
        return {n, m, k};}
} // namespace prefix_sum_detail

// 0 <= n < INT_MAX; T is an additive commutative group with zero T(0); ranges [l, r).
// S: O(n + 1), U: NA, Q: O(1), M: O(n + 1)
template<typename T>
struct PrefixSum {
    int n;
    vector<T> p;

    explicit PrefixSum(int n = 0) : n(n) {
        assert(0 <= n && n < INT_MAX); p.assign(n + 1, T(0));}
    explicit PrefixSum(const vector<T> &a) : PrefixSum(prefix_sum_detail::checkedSize(a.size())) {
        for (int i = 0; i < n; ++i) { p[i + 1] = p[i] + a[i]; }}
    PrefixSum(std::initializer_list<T> a) : PrefixSum(vector<T>(a)) {}

    T prefixSum(int r) const { assert(0 <= r && r <= n); return p[r]; }
    T sum(int l, int r) const { assert(0 <= l && l <= r && r <= n); return p[r] - p[l]; }
};

// n rows and m columns, each in [0, INT_MAX); rectangles [x1, x2) x [y1, y2); empty vector input is 0 x 0.
// S: O((n + 1) * (m + 1)), U: NA, Q: O(1), M: O((n + 1) * (m + 1))
template<typename T>
struct PrefixSum2D {
    int n, m;
    vector<vector<T>> p;

    explicit PrefixSum2D(int n = 0, int m = 0) : n(n), m(m) {
        assert(0 <= n && n < INT_MAX && 0 <= m && m < INT_MAX);
        p.assign(n + 1, vector<T>(m + 1, T(0)));}
    explicit PrefixSum2D(const vector<vector<T>> &a) :
        PrefixSum2D(prefix_sum_detail::checkedSize(a.size()), a.empty() ? 0 : prefix_sum_detail::checkedSize(a[0].size())) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        for (int i = 0; i < n; ++i) {
            T row = T(0);
            for (int j = 0; j < m; ++j) { row += a[i][j]; p[i + 1][j + 1] = p[i][j + 1] + row; }}}

    T prefixSum(int x, int y) const { assert(0 <= x && x <= n && 0 <= y && y <= m); return p[x][y]; }
    T sum(int x1, int y1, int x2, int y2) const {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m);
        return (p[x2][y2] - p[x1][y2]) - (p[x2][y1] - p[x1][y1]);}
};

// addArithmetic(l, r, x, step) adds x + (i - l) * step at each i in [l, r), needs T(int) and *, and (r - 1 - l) * step must fit T.
// S: O(n), U: O(1) (O(n) for the first addArithmetic after construction or clear), Q: O(n), M: O(n)
template<typename T>
struct DifferenceArray {
    int n;
    vector<T> d, s;

    explicit DifferenceArray(int n = 0) : n(n) {
        assert(0 <= n && n < INT_MAX); d.assign(n, T(0));}
    explicit DifferenceArray(const vector<T> &a) : DifferenceArray(prefix_sum_detail::checkedSize(a.size())) {
        if (n) { d[0] = a[0]; }
        for (int i = 1; i < n; ++i) { d[i] = a[i] - a[i - 1]; }}
    DifferenceArray(std::initializer_list<T> a) : DifferenceArray(vector<T>(a)) {}

    void clear() { fill(d.begin(), d.end(), T(0)); s.clear(); }
    void add(int l, int r, T x) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        d[l] += x;
        if (r < n) { d[r] -= x; }}
    void addArithmetic(int l, int r, T x, T step) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        if (s.empty()) { s.assign(n, T(0)); }
        d[l] += x;
        if (r - l > 1) {
            s[l + 1] += step;
            if (r < n) { s[r] -= step; }}
        if (r < n) { d[r] -= x + T(r - 1 - l) * step; }}

    vector<T> values() const {
        vector<T> a = d;
        if (!s.empty()) {
            T slope = T(0);
            for (int i = 0; i < n; ++i) { slope += s[i]; a[i] += slope; }}
        for (int i = 1; i < n; ++i) { a[i] += a[i - 1]; }
        return a;}
};

// S: O((n + 1) * (m + 1)), U: O(1), Q: O((n + 1) * (m + 1)), M: O((n + 1) * (m + 1))
template<typename T>
struct DifferenceArray2D {
    int n, m;
    vector<vector<T>> d;

    explicit DifferenceArray2D(int n = 0, int m = 0) : n(n), m(m) {
        assert(0 <= n && n < INT_MAX && 0 <= m && m < INT_MAX);
        d.assign(n, vector<T>(m, T(0)));}
    explicit DifferenceArray2D(const vector<vector<T>> &a) :
        DifferenceArray2D(prefix_sum_detail::checkedSize(a.size()), a.empty() ? 0 : prefix_sum_detail::checkedSize(a[0].size())) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) {
                d[i][j] = a[i][j];
                if (i) { d[i][j] -= a[i - 1][j]; }
                if (j) { d[i][j] -= a[i][j - 1]; }
                if (i && j) { d[i][j] += a[i - 1][j - 1]; }}}}

    void clear() { for (auto &row : d) { fill(row.begin(), row.end(), T(0)); }}
    void add(int x1, int y1, int x2, int y2, T w) {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m);
        if (x1 == x2 || y1 == y2) { return; }
        d[x1][y1] += w;
        if (x2 < n) { d[x2][y1] -= w; }
        if (y2 < m) { d[x1][y2] -= w; }
        if (x2 < n && y2 < m) { d[x2][y2] += w; }}

    vector<vector<T>> values() const {
        auto a = d;
        for (int i = 0; i < n; ++i) {
            for (int j = 1; j < m; ++j) { a[i][j] += a[i][j - 1]; }}
        for (int i = 1; i < n; ++i) {
            for (int j = 0; j < m; ++j) { a[i][j] += a[i - 1][j]; }}
        return a;}
};

// G is a group (monoid with inv; op need not commute); prod(l, r) is a[l] * ... * a[r - 1] in order.
// S: O(n + 1), U: NA, Q: O(1), M: O(n + 1)
template<typename G>
struct PrefixProduct {
    using S = typename G::S;
    [[no_unique_address]] G m;
    int n;
    vector<S> p;

    explicit PrefixProduct(const vector<S> &a = {}, G mon = {}) : m(std::move(mon)), n(prefix_sum_detail::checkedSize(a.size())) {
        p.reserve(n + 1); p.push_back(m.e());
        for (const S &x : a) { p.push_back(m.op(p.back(), x)); }}

    S prod(int l, int r) const { assert(0 <= l && l <= r && r <= n); return m.op(m.inv(p[l]), p[r]); }
};

// n x m x k cells with (n + 1) * (m + 1) * (k + 1) <= INT_MAX; boxes [x1, x2) x [y1, y2) x [z1, z2); T as in PrefixSum.
// S: O((n + 1) * (m + 1) * (k + 1)), U: NA, Q: O(1), M: O((n + 1) * (m + 1) * (k + 1))
template<typename T>
struct PrefixSum3D {
    int n, m, k;
    vector<T> p;

    explicit PrefixSum3D(int n = 0, int m = 0, int k = 0) : n(n), m(m), k(k) {
        assert(0 <= n && 0 <= m && 0 <= k && (lll(n) + 1) * (lll(m) + 1) * (lll(k) + 1) <= INT_MAX);
        p.assign(size_t(n + 1) * size_t(m + 1) * size_t(k + 1), T(0));}
    explicit PrefixSum3D(const vector<vector<vector<T>>> &a) : PrefixSum3D(0, 0, 0) {
        auto dims = prefix_sum_detail::shape3D(a);
        *this = PrefixSum3D(dims[0], dims[1], dims[2]);
        for (int x = 0; x < n; ++x) {
            for (int y = 0; y < m; ++y) {
                for (int z = 0; z < k; ++z) { p[id(x + 1, y + 1, z + 1)] = a[x][y][z]; }}}
        prefix_sum_detail::integrateAxes(p, {(m + 1) * (k + 1), k + 1, 1});}

    int id(int x, int y, int z) const { return (x * (m + 1) + y) * (k + 1) + z; }
    T prefixSum(int x, int y, int z) const { assert(0 <= x && x <= n && 0 <= y && y <= m && 0 <= z && z <= k); return p[id(x, y, z)]; }
    T sum(int x1, int y1, int z1, int x2, int y2, int z2) const {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m && 0 <= z1 && z1 <= z2 && z2 <= k);
        auto column = [&](int x, int y) { return p[id(x, y, z2)] - p[id(x, y, z1)]; };
        return (column(x2, y2) - column(x2, y1)) - (column(x1, y2) - column(x1, y1));}
};

// S: O(n * m * k + n * m + n), U: O(1), Q: O(n * m * k + n * m + n), M: O(n * m * k)
template<typename T>
struct DifferenceArray3D {
    int n, m, k;
    vector<T> d;

    explicit DifferenceArray3D(int n = 0, int m = 0, int k = 0) : n(n), m(m), k(k) {
        assert(0 <= n && 0 <= m && 0 <= k && lll(n) * max(m, 1) * max(k, 1) <= INT_MAX);
        d.assign(size_t(n) * size_t(m) * size_t(k), T(0));}
    explicit DifferenceArray3D(const vector<vector<vector<T>>> &a) : DifferenceArray3D(0, 0, 0) {
        auto dims = prefix_sum_detail::shape3D(a);
        *this = DifferenceArray3D(dims[0], dims[1], dims[2]);
        for (int x = 0; x < n; ++x) {
            for (int y = 0; y < m; ++y) { std::ranges::copy(a[x][y], d.begin() + id(x, y, 0)); }}
        prefix_sum_detail::differentiateAxes(d, {m * k, k, 1});}

    int id(int x, int y, int z) const { return (x * m + y) * k + z; }
    void clear() { fill(d.begin(), d.end(), T(0)); }
    void add(int x1, int y1, int z1, int x2, int y2, int z2, T w) {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m && 0 <= z1 && z1 <= z2 && z2 <= k);
        if (x1 == x2 || y1 == y2 || z1 == z2) { return; }
        for (int c = 0; c < 8; ++c) {
            int x = c & 1 ? x2 : x1, y = c & 2 ? y2 : y1, z = c & 4 ? z2 : z1;
            if (x == n || y == m || z == k) { continue; }
            if (std::popcount(uint(c)) & 1) { d[id(x, y, z)] -= w; }
            else { d[id(x, y, z)] += w; }}}

    vector<vector<vector<T>>> values() const {
        vector<T> a = d;
        if (!a.empty()) { prefix_sum_detail::integrateAxes(a, {m * k, k, 1}); }
        vector<vector<vector<T>>> res(n);
        for (int x = 0; x < n; ++x) {
            res[x].resize(m);
            for (int y = 0; y < m; ++y) { res[x][y].assign(a.begin() + id(x, y, 0), a.begin() + id(x, y, 0) + k); }}
        return res;}
};

// k >= 0 axes of n_i >= 0 cells with N = prod(n_i + 1) <= INT_MAX; flat row-major input; boxes [lo_i, hi_i) per axis; T as in PrefixSum.
// S: O(N * log(N + 1) + k), U: NA, Q: O(k + 2^f) for the f axes with lo_i > 0, M: O(N + k)
template<typename T>
struct PrefixSumND {
    int k;
    vector<int> n, stride;
    vector<T> p;

    explicit PrefixSumND(const vector<int> &shape = {}) : k(prefix_sum_detail::checkedSize(shape.size())), n(shape) {
        lng total = prefix_sum_detail::strides(n, 1, stride);
        assert(std::ranges::all_of(n, [](int x) { return x >= 0; }) && total <= INT_MAX);
        p.assign(size_t(total), T(0));}
    PrefixSumND(const vector<T> &a, const vector<int> &shape) : PrefixSumND(shape) {
        assert(lng(a.size()) == accumulate(n.begin(), n.end(), lng(1), std::multiplies<lng>()));
        if (a.empty()) { return; }
        vector<int> c(k, 0);
        int off = accumulate(stride.begin(), stride.end(), 0);
        for (const T &x : a) {
            p[off] = x;
            for (int j = k; j-- > 0;) {
                if (++c[j] < n[j]) { off += stride[j]; break; }
                off -= (n[j] - 1) * stride[j]; c[j] = 0;}}
        prefix_sum_detail::integrateAxes(p, stride);}

    T prefixSum(const vector<int> &c) const {
        assert(int(c.size()) == k);
        int off = 0;
        for (int i = 0; i < k; ++i) { assert(0 <= c[i] && c[i] <= n[i]); off += c[i] * stride[i]; }
        return p[off];}
    T sum(const vector<int> &lo, const vector<int> &hi) const {
        if (prefix_sum_detail::emptyBox(lo, hi, n)) { return T(0); }
        int off = 0;
        vector<int> delta;
        for (int i = 0; i < k; ++i) {
            off += hi[i] * stride[i];
            if (lo[i] > 0) { delta.push_back((hi[i] - lo[i]) * stride[i]); }}
        // Each partial difference is a box sum, so no intermediate exceeds what the result type must hold.
        auto rec = [&](auto &&self, int j, int o) -> T {
            if (j == int(delta.size())) { return p[o]; }
            return self(self, j + 1, o) - self(self, j + 1, o - delta[j]);};
        return rec(rec, 0, off);}
};

// k >= 0 axes of n_i >= 0 cells with N = prod(n_i) <= INT_MAX (any lengths beside a zero axis); row-major; boxes as in PrefixSumND; T as in PrefixSum.
// S: O(N * log(N + 1) + k), U: O(k + 2^f) for the f axes with hi_i < n_i, Q: O(N * log(N + 1) + k), M: O(N + k)
template<typename T>
struct DifferenceArrayND {
    int k;
    vector<int> n, stride;
    vector<T> d;

    explicit DifferenceArrayND(const vector<int> &shape = {}) : k(prefix_sum_detail::checkedSize(shape.size())), n(shape) {
        lng total = prefix_sum_detail::strides(n, 0, stride);
        bool cells = std::ranges::all_of(n, [](int x) { return x > 0; });
        assert(std::ranges::all_of(n, [](int x) { return x >= 0; }) && (!cells || total <= INT_MAX));
        d.assign(cells ? size_t(total) : 0, T(0));}
    DifferenceArrayND(const vector<T> &a, const vector<int> &shape) : DifferenceArrayND(shape) {
        assert(a.size() == d.size());
        std::ranges::copy(a.begin(), a.begin() + min(a.size(), d.size()), d.begin());
        prefix_sum_detail::differentiateAxes(d, stride);}

    void clear() { fill(d.begin(), d.end(), T(0)); }
    void add(const vector<int> &lo, const vector<int> &hi, T w) {
        if (prefix_sum_detail::emptyBox(lo, hi, n)) { return; }
        int off = 0;
        vector<int> delta;
        for (int i = 0; i < k; ++i) {
            off += lo[i] * stride[i];
            if (hi[i] < n[i]) { delta.push_back((hi[i] - lo[i]) * stride[i]); }}
        d[off] += w;
        // Gray order: step t flips corner bit countr_zero(t), so the corner sign alternates with t.
        for (uint t = 1; t < 1u << delta.size(); ++t) {
            int b = std::countr_zero(t);
            off += ((t ^ t >> 1) >> b & 1) ? delta[b] : -delta[b];
            if (t & 1) { d[off] -= w; }
            else { d[off] += w; }}}

    vector<T> values() const {
        vector<T> a = d;
        prefix_sum_detail::integrateAxes(a, stride);
        return a;}
};

// S: O(n + 1), U: NA, Q: O(1), M: O(n + 1); sum(k, l, r) adds a[i] over i in [l, r) with i % step == k.
template<typename T>
struct StepSum {
    int n, step;
    vector<PrefixSum<T>> chains;

    explicit StepSum(const vector<T> &a, int step) : n(prefix_sum_detail::checkedSize(a.size())), step(step) {
        assert(step >= 1);
        vector<vector<T>> parts(min(step, n));
        for (int i = 0; i < n; ++i) { parts[i % step].push_back(a[i]); }
        chains.reserve(parts.size());
        for (const auto &part : parts) { chains.emplace_back(part); }}

    T sum(int k, int l, int r) const {
        assert(0 <= k && k < step && 0 <= l && l <= r && r <= n);
        if (k >= int(chains.size())) { return T(0); }
        auto before = [&](int x) { return x <= k ? 0 : (x - k - 1) / step + 1; };
        return chains[k].sum(before(l), before(r));}
};

// sum(x, y, r) adds the grid cells with |i - x| + |j - y| <= r for any center and r >= 0; every subset sum of cells fits T.
// S: O((n + m) * (n + m)), U: NA, Q: O(1), M: O((n + m) * (n + m))
template<typename T>
struct RhombusSum {
    int n, m, k;
    PrefixSum2D<T> box;  // cell (i, j) at rotated row i + j and column i - j + m - 1 of a k x k grid, k = n + m - 1

    explicit RhombusSum(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0), k(n && m ? prefix_sum_detail::checkedSize(size_t(n) + size_t(m) - 1) : 0), box(k, k) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        auto &p = box.p;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) { p[i + j + 1][i - j + m] = a[i][j]; }}
        for (int u = 0; u < k; ++u) {
            T row = T(0);
            for (int v = 0; v < k; ++v) { row += p[u + 1][v + 1]; p[u + 1][v + 1] = p[u][v + 1] + row; }}}

    T sum(int x, int y, int r) const {
        assert(r >= 0);
        lng u = lng(x) + y, v = lng(x) - y + m - 1;
        lng u1 = max(u - r, lng(0)), u2 = min(u + r + 1, lng(k)), v1 = max(v - r, lng(0)), v2 = min(v + r + 1, lng(k));
        return u1 < u2 && v1 < v2 ? box.sum(int(u1), int(v1), int(u2), int(v2)) : T(0);}
};

// Cells (x + t, y +- t), t in [0, len), and the cells at distance exactly r, clipped to the grid: any start or center, len, r >= 0.
// S: O((n + 1) * (m + 1)), U: NA, Q: O(1), M: O((n + 1) * (m + 1))
template<typename T>
struct DiagonalPrefixSum {
    int n, m;
    vector<T> dg, ad;  // dg[id(i + 1, j + 1)] sums a[i - t][j - t], ad[id(i + 1, j)] sums a[i - t][j + t], over the t >= 0 inside the grid

    explicit DiagonalPrefixSum(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        dg.assign(size_t(n + 1) * size_t(m + 1), T(0)); ad = dg;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) {
                dg[id(i + 1, j + 1)] = dg[id(i, j)] + a[i][j];
                ad[id(i + 1, j)] = ad[id(i, j + 1)] + a[i][j];}}}

    size_t id(lng i, lng j) const { return size_t(i) * size_t(m + 1) + size_t(j); }
    // The grid cells (x + t, y + t * dir) for t in [0, len), dir = 1 or -1.
    T line(lng x, lng y, lng len, int dir) const {
        lng lo = max({lng(0), -x, dir > 0 ? -y : y - m + 1}), hi = min({len, n - x, dir > 0 ? m - y : y + 1});
        if (lo >= hi) { return T(0); }
        return dir > 0 ? dg[id(x + hi, y + hi)] - dg[id(x + lo, y + lo)] : ad[id(x + hi, y - hi + 1)] - ad[id(x + lo, y - lo + 1)];}

    T diagonalSum(int x, int y, int len) const { assert(len >= 0); return line(x, y, len, 1); }
    T antiDiagonalSum(int x, int y, int len) const { assert(len >= 0); return line(x, y, len, -1); }
    // Four sides of r cells clockwise from the top, each holding its first corner.
    T rhombusBorderSum(int x, int y, int r) const {
        assert(r >= 0);
        if (!r) { return line(x, y, 1, 1); }
        lng cx = x, cy = y;
        return (line(cx - r, cy, r, 1) + line(cx, cy + r, r, -1)) + (line(cx + 1, cy - r + 1, r, 1) + line(cx - r + 1, cy - 1, r, -1));}
};

// T as in RhombusSum; shapes clipped to the grid for any apex or center, r >= 0 and dx, dy in {-1, 1}.
// S: O((n + 1) * (m + 1)), U: NA, Q: O(1), M: O((n + 1) * (m + 1))
template<typename T>
struct TrianglePrefixSum {
    int n, m;
    vector<T> su, sv;  // su[i * m + j] sums the cells (i', j') with i' <= i, i' + j' <= i + j; sv those with i' <= i, i' - j' <= i - j
    PrefixSum2D<T> box;

    explicit TrianglePrefixSum(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0), box(a) {
        su.resize(size_t(n) * m); sv.resize(size_t(n) * m);
        for (int i = 0; i < n; ++i) {
            size_t o = size_t(i) * m;
            T row = T(0);
            for (int j = 0; j < m; ++j) {
                row += a[i][j]; su[o + j] = row;
                if (i) { su[o + j] += su[o - m + min(j + 1, m - 1)]; }}
            row = T(0);
            for (int j = m; j-- > 0;) {
                row += a[i][j]; sv[o + j] = row;
                if (i) { sv[o + j] += sv[o - m + max(j - 1, 0)]; }}}}

    // The cells with i' <= p and i' + j' <= s; no row past s holds one.
    T belowU(lng p, lng s) const {
        p = min({p, lng(n) - 1, s});
        return p < 0 || !m ? T(0) : su[size_t(p) * m + size_t(min(s - p, lng(m) - 1))];}
    // The cells with i' <= p and i' - j' <= d; no row past d + m - 1 holds one.
    T belowV(lng p, lng d) const {
        p = min({p, lng(n) - 1, d + m - 1});
        return p < 0 || !m ? T(0) : sv[size_t(p) * m + size_t(max(p - d, lng(0)))];}
    T rows(lng p) const { return belowU(p, p + m); }
    // The cells with i' <= p, i' + j' <= s and i' - j' <= d, for 2p <= s + d + 1: within rows <= p no cell exceeds both bounds.
    T cone(lng p, lng s, lng d) const { return belowV(p, d) - (rows(p) - belowU(p, s)); }
    // The cells with i' <= p and j' <= q.
    T corner(lng p, lng q) const {
        p = min(p + 1, lng(n)); q = min(q + 1, lng(m));
        return p <= 0 || q <= 0 ? T(0) : box.prefixSum(int(p), int(q));}

    T triangleSum(int x, int y, int r, int dx, int dy) const {
        assert(r >= 0 && (dx == 1 || dx == -1) && (dy == 1 || dy == -1));
        // Rows (top, bottom]; the hypotenuse bound implies the leg column bound except on the rectangle subtracted.
        lng top = dx > 0 ? lng(x) - 1 : lng(x) - r - 1, bottom = dx > 0 ? lng(x) + r : x, s = lng(x) + y, d = lng(x) - y;
        auto u = [&](lng t) { return belowU(bottom, t) - belowU(top, t); };
        auto v = [&](lng t) { return belowV(bottom, t) - belowV(top, t); };
        auto c = [&](lng q) { return corner(bottom, q) - corner(top, q); };
        if (dx == dy) { return dx > 0 ? u(s + r) - c(lng(y) - 1) : c(y) - u(s - r - 1); }
        T rest = (rows(bottom) - rows(top)) - c(dx > 0 ? y : lng(y) - 1);
        return dx > 0 ? v(d + r) - rest : rest - v(d - r - 1);}
    T pyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y, bottom = lng(x) + r;
        return (rows(bottom) - belowU(bottom, s - 1)) - (belowV(bottom, d - 1) - cone(lng(x) - 1, s - 1, d - 1));}
    T invertedPyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y;
        return cone(x, s, d) - cone(lng(x) - r - 1, s, d);}
    T rhombusSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y;
        auto quadrant = [&](lng u, lng v) { return cone((u + v) >> 1, u, v); };
        return (quadrant(s + r, d + r) - quadrant(s - r - 1, d + r)) - (quadrant(s + r, d - r - 1) - quadrant(s - r - 1, d - r - 1));}
};

// TrianglePrefixSum's operations by one row-prefix difference per grid row the shape meets; T as in RhombusSum.
// S: O(n * m + n), U: NA, Q: O(min(r, n) + 1), M: O(n * m + n)
template<typename T>
struct TrianglePrefixSumSimple {
    int n, m;
    vector<vector<T>> p;  // p[i][j] sums a[i][0..j)

    explicit TrianglePrefixSumSimple(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0), p(n, vector<T>(m + 1, T(0))) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) { p[i][j + 1] = p[i][j] + a[i][j]; }}}

    // Rows x + dir * s for s in [0, r] inside the grid, each over the columns [lo, hi] that cols(s) gives, clipped.
    template<typename F> T rowsSum(lng x, lng r, int dir, F cols) const {
        T res = T(0);
        lng first = max(lng(0), dir > 0 ? -x : x - (n - 1)), last = min(r, dir > 0 ? n - 1 - x : x);
        for (lng s = first; s <= last; ++s) {
            auto [lo, hi] = cols(s);
            lo = max(lo, lng(0)); hi = min(hi + 1, lng(m));
            if (lo < hi) { res += p[size_t(x + dir * s)][size_t(hi)] - p[size_t(x + dir * s)][size_t(lo)]; }}
        return res;}

    T triangleSum(int x, int y, int r, int dx, int dy) const {
        assert(r >= 0 && (dx == 1 || dx == -1) && (dy == 1 || dy == -1));
        return rowsSum(x, r, dx > 0 ? 1 : -1, [&](lng s) { return dy > 0 ? pair<lng, lng>{y, y + (r - s)} : pair<lng, lng>{y - (r - s), y}; });}
    T pyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        return rowsSum(x, r, 1, [&](lng s) { return pair<lng, lng>{y - s, y + s}; });}
    T invertedPyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        return rowsSum(x, r, -1, [&](lng s) { return pair<lng, lng>{y - s, y + s}; });}
    T rhombusSum(int x, int y, int r) const {
        assert(r >= 0);
        auto band = [&](lng s) { return pair<lng, lng>{lng(y) - (r - s), lng(y) + (r - s)}; };
        return rowsSum(x, r, 1, band) + rowsSum(lng(x) - 1, lng(r) - 1, -1, [&](lng s) { return band(s + 1); });}
};
