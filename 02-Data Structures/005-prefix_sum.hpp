#pragma once

#include "../01-Core/01-template.hpp"

namespace prefix_sum_detail {
    inline int checkedSize(size_t n) { assert(n < size_t(INT_MAX)); return int(n); }

    // R: the product of max(n_i + pad, 1), capped at INT_MAX + 1; E: stride = the row-major strides of those lengths
    inline lng strides(const vector<int> &n, int pad, vector<int> &stride) {
        lng total = 1;
        stride.assign(n.size(), 0);
        for (int i = int(n.size()); i-- > 0;) {
            stride[i] = int(total);
            total = min(total * max(lng(n[i]) + pad, lng(1)), lng(INT_MAX) + 1);}
        return total;}

    // D: 0 <= lo_i <= hi_i <= n_i on every axis; R: whether the box is empty on some axis
    inline bool emptyBox(const vector<int> &lo, const vector<int> &hi, const vector<int> &n) {
        assert(lo.size() == n.size() && hi.size() == n.size());
        bool empty = false;
        for (int i = 0; i < int(n.size()); ++i) {
            assert(0 <= lo[i] && lo[i] <= hi[i] && hi[i] <= n[i]);
            if (lo[i] < 0 || lo[i] >= hi[i] || hi[i] > n[i]) { empty = true; }} // guard
        return empty;}

    // E: a = its prefix sums along every axis of the flat row-major array with strides stride
    template<typename T>
    void integrateAxes(vector<T> &a, const vector<int> &stride) {
        int total = int(a.size());
        for (int i = 0; total && i < int(stride.size()); ++i) {
            int s = stride[i], block = i ? stride[i - 1] : total;
            for (int b = 0; s < block && b < total; b += block) {
                for (int j = b + s; j < b + block; ++j) { a[j] += a[j - s]; }}}}

    // E: a = its value before integrateAxes(a, stride)
    template<typename T>
    void differentiateAxes(vector<T> &a, const vector<int> &stride) {
        int total = int(a.size());
        for (int i = 0; total && i < int(stride.size()); ++i) {
            int s = stride[i], block = i ? stride[i - 1] : total;
            for (int b = 0; s < block && b < total; b += block) {
                for (int j = b + block - 1; j >= b + s; --j) { a[j] -= a[j - s]; }}}}

    // D: equal plane and row lengths; R: {n, m, k}, the dimensions of a
    template<typename T>
    array<int, 3> shape3D(const vector<vector<vector<T>>> &a) {
        int n = checkedSize(a.size()), m = n ? checkedSize(a[0].size()) : 0, k = m ? checkedSize(a[0][0].size()) : 0;
        assert(std::ranges::all_of(a, [&](const vector<vector<T>> &plane) {
            return plane.size() == size_t(m) && std::ranges::all_of(plane, [&](const vector<T> &row) { return row.size() == size_t(k); });}));
        return {n, m, k};}

    // R: {f(0), ..., f(n - 1)}
    template<typename F>
    auto table(int n, F f) {
        vector<decltype(f(0))> res;
        res.reserve(n);
        for (int i = 0; i < n; ++i) { res.push_back(f(i)); }
        return res;}
    // R: the n x m grid of f(i, j)
    template<typename F>
    auto table(int n, int m, F f) { return table(n, [&](int i) { return table(m, [&](int j) { return f(i, j); }); }); }

    // DEPTH<T> = the count of vectors nested in T
    template<typename T> constexpr int DEPTH = 0;
    template<typename T> constexpr int DEPTH<vector<T>> = DEPTH<T> + 1;

    // E: writes a to os, entries apart by a space, rows by a line break and planes by an empty line
    template<typename T>
    ostream &print(ostream &os, const T &a) {
        if constexpr (!DEPTH<T>) { return os << a; }
        else {
            for (int i = 0; i < int(a.size()); ++i) { print(os << (!i ? "" : DEPTH<T> == 1 ? " " : DEPTH<T> == 2 ? "\n" : "\n\n"), a[i]); }
            return os;}}
} // namespace prefix_sum_detail


// --- PREFIX SUMS ---

// S: O(n + 1); U: O(1) amortized; Q: O(1); M: O(n + 1)
// D: n < INT_MAX, T an additive commutative group with zero T(0)
template<typename T>
struct PrefixSum {
    int n;
    vector<T> p;

    explicit PrefixSum(int n = 0) : n(n) {
        assert(0 <= n && n < INT_MAX); p.assign(n + 1, T(0));}
    explicit PrefixSum(const vector<T> &a) : PrefixSum(prefix_sum_detail::checkedSize(a.size())) {
        for (int i = 0; i < n; ++i) { p[i + 1] = p[i] + a[i]; }}
    PrefixSum(std::initializer_list<T> a) : PrefixSum(vector<T>(a)) {}

    // E: appends a[n] = x
    void push(const T &x) { assert(n < INT_MAX - 1); p.push_back(p[n] + x); ++n; }

    T prefixSum(int r) const { assert(0 <= r && r <= n); return p[r]; }
    T sum(int l, int r) const { assert(0 <= l && l <= r && r <= n); return p[r] - p[l]; }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PrefixSum &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const PrefixSum &a, Out &out) { out(a.cells()); }

protected:
    vector<T> cells() const { return prefix_sum_detail::table(n, [&](int i) { return sum(i, i + 1); }); }
};

// S: O((n + 1) * (m + 1)); U: NA; Q: O(1); M: O((n + 1) * (m + 1))
// D: n, m < INT_MAX, rectangles [x1, x2) x [y1, y2), T as in PrefixSum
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

    // T: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
    friend ostream &operator<<(ostream &os, const PrefixSum2D &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const PrefixSum2D &a, Out &out) { out(a.cells()); }

protected:
    vector<vector<T>> cells() const { return prefix_sum_detail::table(n, m, [&](int i, int j) { return sum(i, j, i + 1, j + 1); }); }
};

// S: O((n + 1) * (m + 1) * (k + 1)); U: NA; Q: O(1); M: O((n + 1) * (m + 1) * (k + 1))
// D: (n + 1) * (m + 1) * (k + 1) <= INT_MAX, boxes [x1, x2) x [y1, y2) x [z1, z2), T as in PrefixSum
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

    T prefixSum(int x, int y, int z) const { assert(0 <= x && x <= n && 0 <= y && y <= m && 0 <= z && z <= k); return p[id(x, y, z)]; }
    T sum(int x1, int y1, int z1, int x2, int y2, int z2) const {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m && 0 <= z1 && z1 <= z2 && z2 <= k);
        auto column = [&](int x, int y) { return p[id(x, y, z2)] - p[id(x, y, z1)]; };
        return (column(x2, y2) - column(x2, y1)) - (column(x1, y2) - column(x1, y1));}

    // T: O((n + 1) * (m + 1) * (k + 1)); M: O((n + 1) * (m + 1) * (k + 1))
    friend ostream &operator<<(ostream &os, const PrefixSum3D &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const PrefixSum3D &a, Out &out) { out(a.cells()); }

protected:
    int id(int x, int y, int z) const { return (x * (m + 1) + y) * (k + 1) + z; }
    vector<vector<vector<T>>> cells() const {
        return prefix_sum_detail::table(n, [&](int x) {
            return prefix_sum_detail::table(m, k, [&](int y, int z) { return sum(x, y, z, x + 1, y + 1, z + 1); });});}
};

// S: O(N * log(N + 1) + k); U: NA; Q: O(k + 2^f); M: O(N + k)
// D: N = prod(n_i + 1) <= INT_MAX, f = the count of axes with lo_i > 0, row-major cells, boxes [lo_i, hi_i)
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
        if (std::ranges::any_of(n, [](int x) { return x <= 0; })) { return; } // guard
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
        auto rec = [&](auto &&self, int j, int o) -> T {
            if (j == int(delta.size())) { return p[o]; }
            return self(self, j + 1, o) - self(self, j + 1, o - delta[j]);};
        return rec(rec, 0, off);}

    // T: O(N * (k + 1)); M: O(N)
    friend ostream &operator<<(ostream &os, const PrefixSumND &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const PrefixSumND &a, Out &out) { out("shape", a.n); out("cells", a.cells()); }

protected:
    vector<T> cells() const {
        vector<T> q = p, res;
        prefix_sum_detail::differentiateAxes(q, stride);
        for (int o = 0; o < int(q.size()); ++o) {
            if (std::ranges::all_of(std::views::iota(0, k), [&](int i) { return o / stride[i] % (n[i] + 1) > 0; })) { res.push_back(q[o]); }}
        return res;}
};

// S: O(n + 1); U: NA; Q: O(1); M: O(n + 1)
// D: T a commutative ring
template<typename T>
struct SubarraySums {
    int n;
    // p[i] = P[0] + ... + P[i - 1], P the prefix sums of a; q[i] = 0 * P[0] + ... + (i - 1) * P[i - 1]
    vector<T> p, q;

    explicit SubarraySums(const vector<T> &a = {}) : n(prefix_sum_detail::checkedSize(a.size())), p(size_t(n) + 2, T(0)), q(p) {
        T s = T(0);
        for (int i = 0; i <= n; ++i) {
            p[i + 1] = p[i] + s; q[i + 1] = q[i] + T(i) * s;
            if (i < n) { s += a[i]; }}}

    // R: the sum of a[i] + ... + a[j - 1] over l <= i < j <= r
    T sum(int l, int r) const {
        assert(0 <= l && l <= r && r <= n);
        return T(2) * (q[r + 1] - q[l]) - T(lng(l) + r) * (p[r + 1] - p[l]);}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const SubarraySums &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const SubarraySums &a, Out &out) { out(a.cells()); }

protected:
    vector<T> cells() const { return prefix_sum_detail::table(n, [&](int i) { return sum(i, i + 1); }); }
};


// --- DIFFERENCE ARRAYS ---

// S: O(n); U: O(n), O(1) for add and each addArithmetic but the first after construction or clear; Q: O(n); M: O(n)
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

    void add(int l, int r, T x) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        d[l] += x;
        if (r < n) { d[r] -= x; }}
    // D: T(int) and * exist, (r - 1 - l) * step fits T; E: adds x + (i - l) * step at each i in [l, r)
    void addArithmetic(int l, int r, T x, T step) {
        assert(0 <= l && l <= r && r <= n);
        if (l == r) { return; }
        if (s.empty()) { s.assign(n, T(0)); }
        d[l] += x;
        if (r - l > 1) {
            s[l + 1] += step;
            if (r < n) { s[r] -= step; }}
        if (r < n) { d[r] -= x + T(r - 1 - l) * step; }}
    void clear() { fill(d.begin(), d.end(), T(0)); s.clear(); }

    vector<T> values() const {
        vector<T> a = d;
        if (!s.empty()) {
            T slope = T(0);
            for (int i = 0; i < n; ++i) { slope += s[i]; a[i] += slope; }}
        for (int i = 1; i < n; ++i) { a[i] += a[i - 1]; }
        return a;}

    friend ostream &operator<<(ostream &os, const DifferenceArray &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const DifferenceArray &a, Out &out) { out(a.values()); }
};

// S: O((n + 1) * (m + 1)); U: O(1); Q: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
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

    void add(int x1, int y1, int x2, int y2, T w) {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m);
        if (x1 == x2 || y1 == y2) { return; }
        d[x1][y1] += w;
        if (x2 < n) { d[x2][y1] -= w; }
        if (y2 < m) { d[x1][y2] -= w; }
        if (x2 < n && y2 < m) { d[x2][y2] += w; }}
    // T: O((n + 1) * (m + 1)); M: O(1)
    void clear() { for (auto &row : d) { fill(row.begin(), row.end(), T(0)); }}

    vector<vector<T>> values() const {
        auto a = d;
        for (int i = 0; i < n; ++i) {
            for (int j = 1; j < m; ++j) { a[i][j] += a[i][j - 1]; }}
        for (int i = 1; i < n; ++i) {
            for (int j = 0; j < m; ++j) { a[i][j] += a[i - 1][j]; }}
        return a;}

    friend ostream &operator<<(ostream &os, const DifferenceArray2D &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const DifferenceArray2D &a, Out &out) { out(a.values()); }
};

// S: O(n * m * k + n * m + n); U: O(1); Q: O(n * m * k + n * m + n); M: O(n * m * k)
// D: n * max(m, 1) * max(k, 1) <= INT_MAX, boxes as in PrefixSum3D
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

    void add(int x1, int y1, int z1, int x2, int y2, int z2, T w) {
        assert(0 <= x1 && x1 <= x2 && x2 <= n && 0 <= y1 && y1 <= y2 && y2 <= m && 0 <= z1 && z1 <= z2 && z2 <= k);
        if (x1 == x2 || y1 == y2 || z1 == z2) { return; }
        for (int c = 0; c < 8; ++c) {
            int x = c & 1 ? x2 : x1, y = c & 2 ? y2 : y1, z = c & 4 ? z2 : z1;
            if (x == n || y == m || z == k) { continue; }
            if (std::popcount(uint(c)) & 1) { d[id(x, y, z)] -= w; }
            else { d[id(x, y, z)] += w; }}}
    // T: O(n * m * k); M: O(1)
    void clear() { fill(d.begin(), d.end(), T(0)); }

    vector<vector<vector<T>>> values() const {
        vector<T> a = d;
        if (!a.empty()) { prefix_sum_detail::integrateAxes(a, {m * k, k, 1}); }
        vector<vector<vector<T>>> res(n);
        for (int x = 0; x < n; ++x) {
            res[x].resize(m);
            for (int y = 0; y < m; ++y) { res[x][y].assign(a.begin() + id(x, y, 0), a.begin() + id(x, y, 0) + k); }}
        return res;}

    friend ostream &operator<<(ostream &os, const DifferenceArray3D &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const DifferenceArray3D &a, Out &out) { out(a.values()); }

protected:
    int id(int x, int y, int z) const { return (x * m + y) * k + z; }
};

// S: O(N * log(N + 1) + k); U: O(k + 2^f); Q: O(N * log(N + 1) + k); M: O(N + k)
// D: N = prod(n_i) <= INT_MAX unless some n_i = 0, f = the count of axes with hi_i < n_i, boxes as in PrefixSumND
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
        std::ranges::copy(a.begin(), a.begin() + min(a.size(), d.size()), d.begin());  // guard
        prefix_sum_detail::differentiateAxes(d, stride);}

    void add(const vector<int> &lo, const vector<int> &hi, T w) {
        if (prefix_sum_detail::emptyBox(lo, hi, n)) { return; }
        int off = 0;
        vector<int> delta;
        for (int i = 0; i < k; ++i) {
            off += lo[i] * stride[i];
            if (hi[i] < n[i]) { delta.push_back((hi[i] - lo[i]) * stride[i]); }}
        d[off] += w;
        for (uint t = 1; t < 1u << delta.size(); ++t) {
            int b = std::countr_zero(t);
            off += ((t ^ t >> 1) >> b & 1) ? delta[b] : -delta[b];
            if (t & 1) { d[off] -= w; }
            else { d[off] += w; }}}
    // T: O(N); M: O(1)
    void clear() { fill(d.begin(), d.end(), T(0)); }

    vector<T> values() const {
        vector<T> a = d;
        prefix_sum_detail::integrateAxes(a, stride);
        return a;}

    friend ostream &operator<<(ostream &os, const DifferenceArrayND &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const DifferenceArrayND &a, Out &out) { out("shape", a.n); out("cells", a.values()); }
};

// S: O(n); U: as DifferenceArray; Q: O(1) amortized; M: O(n)
template<typename T>
struct OnlineDifferenceArray : DifferenceArray<T> {
    // a = the values read so far, a prefix of values()
    vector<T> a;
    T slope = T(0);

    using DifferenceArray<T>::DifferenceArray;

    // D: every index read by get is below l
    void add(int l, int r, T x) { assert(l >= int(a.size())); DifferenceArray<T>::add(l, r, x); }
    // D: as add, and as DifferenceArray::addArithmetic
    void addArithmetic(int l, int r, T x, T step) { assert(l >= int(a.size())); DifferenceArray<T>::addArithmetic(l, r, x, step); }
    void clear() { DifferenceArray<T>::clear(); a.clear(); slope = T(0); }

    // R: the value at i; E: closes [0, i] to later updates
    T get(int i) {
        assert(0 <= i && i < this->n);
        i = min(i, this->n - 1); // guard
        for (int j = int(a.size()); j <= i; ++j) {
            if (!this->s.empty()) { slope += this->s[j]; }
            a.push_back((j ? a[j - 1] : T(0)) + this->d[j] + slope);}
        return a[i];}
};

// S: O((n + 1) * (K + 1)); U: O(k^2 + 1); Q: O((n + 1) * (K + 1)); M: O((n + 1) * (K + 1))
// D: T a commutative ring, k <= K in every update
template<typename T>
struct PolynomialDifferenceArray {
    int n, K;
    // d[k] = the part of the values still to be summed k + 1 times; inv[t] = t^(-1)
    vector<vector<T>> d;
    vector<T> inv;

    explicit PolynomialDifferenceArray(int n = 0, int K = 0) : n(n), K(K) {
        assert(0 <= n && n < INT_MAX && 0 <= K && K < INT_MAX);
        d.assign(K + 1, vector<T>(n, T(0)));}
    explicit PolynomialDifferenceArray(const vector<T> &a, int K = 0) :
        PolynomialDifferenceArray(prefix_sum_detail::checkedSize(a.size()), K) {
        for (int i = 0; i < n; ++i) { d[0][i] = i ? a[i] - a[i - 1] : a[i]; }}
    PolynomialDifferenceArray(std::initializer_list<T> a, int K = 0) : PolynomialDifferenceArray(vector<T>(a), K) {}

    // D: f(lng) a polynomial of degree at most k, called past r - l too; E: adds f(i - l) at each i in [l, r)
    template<typename F>
    void addPolynomial(int l, int r, int k, F f) {
        assert(0 <= l && l <= r && r <= n && 0 <= k && k <= K);
        if (k > K) { return; } // guard
        if (l == r) { return; }
        for (int at : {l, r}) {
            vector<T> v(min(k + 1, n - at));
            for (int i = 0; i < int(v.size()); ++i) { v[i] = f(lng(at - l) + i); }
            for (int t = 0; t <= k; ++t) {
                for (int i = int(v.size()) - 1; i > 0; --i) { v[i] -= v[i - 1]; }}
            for (int i = 0; i < int(v.size()); ++i) {
                if (at == l) { d[k][at + i] += v[i]; }
                else { d[k][at + i] -= v[i]; }}}}
    // T: O(k + 1) amortized; M: O(K)
    // D: 1, ..., k invertible in T; E: adds binomial(k + i - l, k) at each i in [l, r)
    void addBinomial(int l, int r, int k) {
        assert(0 <= l && l <= r && r <= n && 0 <= k && k <= K);
        assert(k < 2 || !std::is_integral_v<T>);
        if (k > K) { return; } // guard
        if (l == r) { return; }
        d[k][l] += T(1);
        if (r == n) { return; }
        while (int(inv.size()) <= k) { inv.push_back(inv.empty() ? T(0) : T(1) / T(int(inv.size()))); }
        T c = T(1);
        for (int t = 0; t <= k; ++t) {
            if (t) { c = c * T(r - l - 1 + t) * inv[t]; }
            d[k - t][r] -= c;}}
    // T: O((n + 1) * (K + 1)); M: O(1)
    void clear() { for (auto &row : d) { fill(row.begin(), row.end(), T(0)); }}

    vector<T> values() const {
        vector<T> a(n, T(0));
        for (int k = K; k >= 0; --k) {
            for (int i = 0; i < n; ++i) {
                a[i] += d[k][i];
                if (i) { a[i] += a[i - 1]; }}}
        return a;}

    friend ostream &operator<<(ostream &os, const PolynomialDifferenceArray &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const PolynomialDifferenceArray &a, Out &out) { out(a.values()); }
};

// S: O((n + 1) * (m + 1)); U: O(1); Q: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
template<typename T>
struct TriangleDifferenceArray {
    int n, m;
    // dv = the row differences still to be summed down the columns; dg = those still to be summed down the diagonals
    vector<vector<T>> dv, dg;

    explicit TriangleDifferenceArray(int n = 0, int m = 0) : n(n), m(m) {
        assert(0 <= n && n < INT_MAX && 0 <= m && m < INT_MAX);
        dv.assign(n, vector<T>(m, T(0))); dg = dv;}

    // D: r >= 0, x + r < n, y + r < m; E: adds w at the cells (x + s, y + t), 0 <= t <= s <= r
    void add(int x, int y, int r, T w) {
        assert(0 <= x && 0 <= y && 0 <= r && r < n - x && r < m - y);
        dv[x][y] += w;
        if (y + 1 < m) { dg[x][y + 1] -= w; }
        if (x + r + 1 < n) {
            dv[x + r + 1][y] -= w;
            if (y + r + 2 < m) { dg[x + r + 1][y + r + 2] += w; }}}
    // T: O((n + 1) * (m + 1)); M: O(1)
    void clear() { for (auto *d : {&dv, &dg}) { for (auto &row : *d) { fill(row.begin(), row.end(), T(0)); }}}

    vector<vector<T>> values() const {
        auto v = dv, g = dg;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) {
                if (i) { v[i][j] += v[i - 1][j]; }
                if (i && j) { g[i][j] += g[i - 1][j - 1]; }}}
        for (int i = 0; i < n; ++i) {
            T row = T(0);
            for (int j = 0; j < m; ++j) { row += v[i][j]; row += g[i][j]; v[i][j] = row; }}
        return v;}

    friend ostream &operator<<(ostream &os, const TriangleDifferenceArray &a) { return prefix_sum_detail::print(os, a.values()); }
    template<typename Out> friend void debugView(const TriangleDifferenceArray &a, Out &out) { out(a.values()); }
};


// --- PREFIX PRODUCTS ---

// S: O(n + 1); U: O(1) amortized; Q: O(1); M: O(n + 1)
// D: G a group, a monoid with inv whose op need not commute, inv needed by prod and printing only
template<typename G>
struct PrefixProduct {
    using S = typename G::S;
    [[no_unique_address]] G m;
    int n;
    vector<S> p;

    explicit PrefixProduct(const vector<S> &a = {}, G mon = {}) : m(std::move(mon)), n(prefix_sum_detail::checkedSize(a.size())) {
        p.reserve(n + 1); p.push_back(m.e());
        for (const S &x : a) { p.push_back(m.op(p.back(), x)); }}

    // E: appends a[n] = x
    void push(const S &x) { assert(n < INT_MAX - 1); p.push_back(m.op(p[n], x)); ++n; }

    // R: a[0] * ... * a[r - 1], in order
    S prefixProd(int r) const { assert(0 <= r && r <= n); return p[r]; }
    // R: a[l] * ... * a[r - 1], in order
    S prod(int l, int r) const { assert(0 <= l && l <= r && r <= n); return m.op(m.inv(p[l]), p[r]); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PrefixProduct &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const PrefixProduct &a, Out &out) { out(a.cells()); }

protected:
    vector<S> cells() const { return prefix_sum_detail::table(n, [&](int i) { return prod(i, i + 1); }); }
};

struct PrefixProductCompanion {
    // T: O(n + 1); M: O(n)
    // D: M a monoid whose op need not commute; R: b[i] = a[0] * ... * a[i - 1] * a[i + 1] * ... * a[n - 1], in order
    template<typename M>
    static vector<typename M::S> productsExceptSelf(const vector<typename M::S> &a, M mon = {}) {
        int n = prefix_sum_detail::checkedSize(a.size());
        vector<typename M::S> b(n, mon.e());
        for (int i = 1; i < n; ++i) { b[i] = mon.op(b[i - 1], a[i - 1]); }
        typename M::S s = mon.e();
        for (int i = n - 1; i > 0; --i) { s = mon.op(a[i], s); b[i - 1] = mon.op(b[i - 1], s); }
        return b;}
};

// S: O(n + 1); U: NA; Q: O(1); M: O(n + 1)
// D: M a monoid whose op need not commute
template<typename M>
struct PrefixSuffixProduct {
    using S = typename M::S;
    [[no_unique_address]] M m;
    int n;
    // pre[i] = a[0] * ... * a[i - 1]; suf[i] = a[i] * ... * a[n - 1]
    vector<S> pre, suf;

    explicit PrefixSuffixProduct(const vector<S> &a = {}, M mon = {}) :
        m(std::move(mon)), n(prefix_sum_detail::checkedSize(a.size())), pre(n + 1, m.e()), suf(pre) {
        for (int i = 0; i < n; ++i) { pre[i + 1] = m.op(pre[i], a[i]); }
        for (int i = n; i-- > 0;) { suf[i] = m.op(a[i], suf[i + 1]); }}

    // R: a[0] * ... * a[l - 1] * a[r] * ... * a[n - 1], in order
    S prodExcept(int l, int r) const { assert(0 <= l && l <= r && r <= n); return m.op(pre[l], suf[r]); }

    // T: O(n + 1); M: O(n + 1)
    friend ostream &operator<<(ostream &os, const PrefixSuffixProduct &a) {
        return prefix_sum_detail::print(os, vector<vector<S>>{a.pre, a.suf});}
    template<typename Out> friend void debugView(const PrefixSuffixProduct &a, Out &out) { out("prefix", a.pre); out("suffix", a.suf); }
};


// --- PERIODIC SUMS ---

// S: O(n + 1); U: NA; Q: O(1); M: O(n + 1)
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

    // R: the sum of a[i] over i in [l, r) with i % step == k
    T sum(int k, int l, int r) const {
        assert(0 <= k && k < step && 0 <= l && l <= r && r <= n);
        if (k >= int(chains.size())) { return T(0); }
        auto before = [&](int x) { return x <= k ? 0 : (x - k - 1) / step + 1; };
        return chains[k].sum(before(l), before(r));}

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const StepSum &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const StepSum &a, Out &out) { out(a.cells()); }

protected:
    vector<T> cells() const { return prefix_sum_detail::table(n, [&](int i) { return sum(i % step, i, i + 1); }); }
};

// S: O(n); U: NA; Q: O(1); M: O(n)
// D: n >= 1, T as in PrefixSum with T(lng) and *
template<typename T>
struct PeriodicPrefixSum {
    PrefixSum<T> p;

    explicit PeriodicPrefixSum(const vector<T> &a) : p(a) { assert(p.n >= 1); }

    // R: the sum of a[i mod n] over i in [l, r)
    T sum(lng l, lng r) const { assert(0 <= l && l <= r); return before(r) - before(l); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const PeriodicPrefixSum &a) { return os << a.p; }
    template<typename Out> friend void debugView(const PeriodicPrefixSum &a, Out &out) { debugView(a.p, out); }

protected:
    T before(lng x) const { return T(x / p.n) * p.p[p.n] + p.p[size_t(x % p.n)]; }
};

// S: O(n * m); U: NA; Q: O(1); M: O(n * m)
// D: n, m >= 1, T as in PeriodicPrefixSum
template<typename T>
struct PeriodicPrefixSum2D {
    PrefixSum2D<T> p;

    explicit PeriodicPrefixSum2D(const vector<vector<T>> &a) : p(a) { assert(p.n >= 1 && p.m >= 1); }

    // R: the sum of a[i mod n][j mod m] over the cells of [x1, x2) x [y1, y2)
    T sum(lng x1, lng y1, lng x2, lng y2) const {
        assert(0 <= x1 && x1 <= x2 && 0 <= y1 && y1 <= y2);
        return (before(x2, y2) - before(x1, y2)) - (before(x2, y1) - before(x1, y1));}

    // T: O(n * m); M: O(n * m)
    friend ostream &operator<<(ostream &os, const PeriodicPrefixSum2D &a) { return os << a.p; }
    template<typename Out> friend void debugView(const PeriodicPrefixSum2D &a, Out &out) { debugView(a.p, out); }

protected:
    T before(lng x, lng y) const {
        auto row = [&](size_t i) { return T(y / p.m) * p.p[i][p.m] + p.p[i][size_t(y % p.m)]; };
        return T(x / p.n) * row(p.n) + row(size_t(x % p.n));}
};


// --- GRID SHAPES ---

// S: O((n + m) * (n + m)); U: NA; Q: O(1); M: O((n + m) * (n + m))
// D: every sum of a subset of the cells fits T
template<typename T>
struct RhombusSum {
    int n, m, k;
    // box = prefix sums of the grid turned 45 degrees, cell (i, j) at (i + j, i - j + m - 1); k = n + m - 1
    PrefixSum2D<T> box;

    explicit RhombusSum(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0),
        k(n && m ? prefix_sum_detail::checkedSize(size_t(n) + size_t(m) - 1) : 0), box(k, k) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        auto &p = box.p;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) { p[i + j + 1][i - j + m] = a[i][j]; }}
        for (int u = 0; u < k; ++u) {
            T row = T(0);
            for (int v = 0; v < k; ++v) { row += p[u + 1][v + 1]; p[u + 1][v + 1] = p[u][v + 1] + row; }}}

    // D: r >= 0, any center; R: the sum of the grid cells with |i - x| + |j - y| <= r
    T sum(int x, int y, int r) const {
        assert(r >= 0);
        lng u = lng(x) + y, v = lng(x) - y + m - 1;
        lng u1 = max(u - r, lng(0)), u2 = min(u + r + 1, lng(k)), v1 = max(v - r, lng(0)), v2 = min(v + r + 1, lng(k));
        return u1 < u2 && v1 < v2 ? box.sum(int(u1), int(v1), int(u2), int(v2)) : T(0);}

    // T: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
    friend ostream &operator<<(ostream &os, const RhombusSum &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const RhombusSum &a, Out &out) { out(a.cells()); }

protected:
    vector<vector<T>> cells() const { return prefix_sum_detail::table(n, m, [&](int i, int j) { return sum(i, j, 0); }); }
};

// S: O((n + 1) * (m + 1)); U: NA; Q: O(1); M: O((n + 1) * (m + 1))
// D: any start or center, cells outside the grid count nothing
template<typename T>
struct DiagonalPrefixSum {
    int n, m;
    // dg[id(i + 1, j + 1)] = the sum of the grid cells a[i - t][j - t], t >= 0; ad[id(i + 1, j)] = that of a[i - t][j + t]
    vector<T> dg, ad;

    explicit DiagonalPrefixSum(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        dg.assign(size_t(n + 1) * size_t(m + 1), T(0)); ad = dg;
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) {
                dg[id(i + 1, j + 1)] = dg[id(i, j)] + a[i][j];
                ad[id(i + 1, j)] = ad[id(i, j + 1)] + a[i][j];}}}

    // D: len >= 0; R: the sum of the grid cells (x + t, y + t) over t in [0, len)
    T diagonalSum(int x, int y, int len) const { assert(len >= 0); return line(x, y, len, 1); }
    // D: len >= 0; R: the sum of the grid cells (x + t, y - t) over t in [0, len)
    T antiDiagonalSum(int x, int y, int len) const { assert(len >= 0); return line(x, y, len, -1); }
    // D: r >= 0; R: the sum of the grid cells with |i - x| + |j - y| == r
    T rhombusBorderSum(int x, int y, int r) const {
        assert(r >= 0);
        if (!r) { return line(x, y, 1, 1); }
        lng cx = x, cy = y;
        return (line(cx - r, cy, r, 1) + line(cx, cy + r, r, -1)) + (line(cx + 1, cy - r + 1, r, 1) + line(cx - r + 1, cy - 1, r, -1));}

    // T: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
    friend ostream &operator<<(ostream &os, const DiagonalPrefixSum &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const DiagonalPrefixSum &a, Out &out) { out(a.cells()); }

protected:
    size_t id(lng i, lng j) const { return size_t(i) * size_t(m + 1) + size_t(j); }
    // D: dir = 1 or -1; R: the sum of the grid cells (x + t, y + t * dir) over t in [0, len)
    T line(lng x, lng y, lng len, int dir) const {
        lng lo = max({lng(0), -x, dir > 0 ? -y : y - m + 1}), hi = min({len, n - x, dir > 0 ? m - y : y + 1});
        if (lo >= hi) { return T(0); }
        return dir > 0 ? dg[id(x + hi, y + hi)] - dg[id(x + lo, y + lo)] : ad[id(x + hi, y - hi + 1)] - ad[id(x + lo, y - lo + 1)];}
    vector<vector<T>> cells() const { return prefix_sum_detail::table(n, m, [&](int i, int j) { return diagonalSum(i, j, 1); }); }
};

// S: O((n + 1) * (m + 1)); U: NA; Q: O(1); M: O((n + 1) * (m + 1))
// D: T as in RhombusSum, r >= 0, dx and dy in {-1, 1}, any apex or center, cells outside the grid count nothing
template<typename T>
struct TrianglePrefixSum {
    int n, m;
    // su[i * m + j] = sum of cells with i' <= i, i' + j' <= i + j; sv[i * m + j] = that with i' <= i, i' - j' <= i - j
    vector<T> su, sv;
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

    // R: the sum of the cells (x + dx * s, y + dy * t) with s, t >= 0 and s + t <= r
    T triangleSum(int x, int y, int r, int dx, int dy) const {
        assert(r >= 0 && (dx == 1 || dx == -1) && (dy == 1 || dy == -1));
        lng top = dx > 0 ? lng(x) - 1 : lng(x) - r - 1, bottom = dx > 0 ? lng(x) + r : x, s = lng(x) + y, d = lng(x) - y;
        auto u = [&](lng t) { return belowU(bottom, t) - belowU(top, t); };
        auto v = [&](lng t) { return belowV(bottom, t) - belowV(top, t); };
        auto c = [&](lng q) { return corner(bottom, q) - corner(top, q); };
        if (dx == dy) { return dx > 0 ? u(s + r) - c(lng(y) - 1) : c(y) - u(s - r - 1); }
        T rest = (rows(bottom) - rows(top)) - c(dx > 0 ? y : lng(y) - 1);
        return dx > 0 ? v(d + r) - rest : rest - v(d - r - 1);}
    // R: the sum of the cells with |j - y| <= i - x <= r
    T pyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y, bottom = lng(x) + r;
        return (rows(bottom) - belowU(bottom, s - 1)) - (belowV(bottom, d - 1) - cone(lng(x) - 1, s - 1, d - 1));}
    // R: the sum of the cells with |j - y| <= x - i <= r
    T invertedPyramidSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y;
        return cone(x, s, d) - cone(lng(x) - r - 1, s, d);}
    // R: the sum of the cells with |i - x| + |j - y| <= r
    T rhombusSum(int x, int y, int r) const {
        assert(r >= 0);
        lng s = lng(x) + y, d = lng(x) - y;
        auto quadrant = [&](lng u, lng v) { return cone((u + v) >> 1, u, v); };
        return (quadrant(s + r, d + r) - quadrant(s - r - 1, d + r)) - (quadrant(s + r, d - r - 1) - quadrant(s - r - 1, d - r - 1));}

    // T: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
    friend ostream &operator<<(ostream &os, const TrianglePrefixSum &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const TrianglePrefixSum &a, Out &out) { out(a.cells()); }

protected:
    // R: the sum of the cells with i' <= p and i' + j' <= s
    T belowU(lng p, lng s) const {
        p = min({p, lng(n) - 1, s});
        return p < 0 || !m ? T(0) : su[size_t(p) * m + size_t(min(s - p, lng(m) - 1))];}
    // R: the sum of the cells with i' <= p and i' - j' <= d
    T belowV(lng p, lng d) const {
        p = min({p, lng(n) - 1, d + m - 1});
        return p < 0 || !m ? T(0) : sv[size_t(p) * m + size_t(max(p - d, lng(0)))];}
    T rows(lng p) const { return belowU(p, p + m); }
    // D: 2 * p <= s + d + 1; R: the sum of the cells with i' <= p, i' + j' <= s and i' - j' <= d
    T cone(lng p, lng s, lng d) const { return belowV(p, d) - (rows(p) - belowU(p, s)); }
    // R: the sum of the cells with i' <= p and j' <= q
    T corner(lng p, lng q) const {
        p = min(p + 1, lng(n)); q = min(q + 1, lng(m));
        return p <= 0 || q <= 0 ? T(0) : box.prefixSum(int(p), int(q));}
    vector<vector<T>> cells() const { return prefix_sum_detail::table(n, m, [&](int i, int j) { return pyramidSum(i, j, 0); }); }
};

// S: O(n * m + n); U: NA; Q: O(min(r, n) + 1); M: O(n * m + n)
// D: T and arguments as in TrianglePrefixSum; R: its sums, by one row-prefix difference per grid row a shape meets
template<typename T>
struct TrianglePrefixSumSimple {
    int n, m;
    // p[i][j] = a[i][0] + ... + a[i][j - 1]
    vector<vector<T>> p;

    explicit TrianglePrefixSumSimple(const vector<vector<T>> &a = {}) :
        n(prefix_sum_detail::checkedSize(a.size())), m(n ? prefix_sum_detail::checkedSize(a[0].size()) : 0), p(n, vector<T>(m + 1, T(0))) {
        assert(std::ranges::all_of(a, [this](const vector<T> &row) { return row.size() == size_t(m); }));
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < m; ++j) { p[i][j + 1] = p[i][j] + a[i][j]; }}}

    T triangleSum(int x, int y, int r, int dx, int dy) const {
        assert(r >= 0 && (dx == 1 || dx == -1) && (dy == 1 || dy == -1));
        return rowsSum(x, r, dx > 0 ? 1 : -1, [&](lng s) {
            return dy > 0 ? pair<lng, lng>{y, y + (r - s)} : pair<lng, lng>{y - (r - s), y};});}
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

    // T: O((n + 1) * (m + 1)); M: O((n + 1) * (m + 1))
    friend ostream &operator<<(ostream &os, const TrianglePrefixSumSimple &a) { return prefix_sum_detail::print(os, a.cells()); }
    template<typename Out> friend void debugView(const TrianglePrefixSumSimple &a, Out &out) { out(a.cells()); }

protected:
    // R: the sum over the grid rows x + dir * s, s in [0, r], of the columns [lo, hi] = cols(s) inside the grid
    template<typename F> T rowsSum(lng x, lng r, int dir, F cols) const {
        T res = T(0);
        lng first = max(lng(0), dir > 0 ? -x : x - (n - 1)), last = min(r, dir > 0 ? n - 1 - x : x);
        for (lng s = first; s <= last; ++s) {
            auto [lo, hi] = cols(s);
            lo = max(lo, lng(0)); hi = min(hi + 1, lng(m));
            if (lo < hi) { res += p[size_t(x + dir * s)][size_t(hi)] - p[size_t(x + dir * s)][size_t(lo)]; }}
        return res;}
    vector<vector<T>> cells() const { return prefix_sum_detail::table(n, m, [&](int i, int j) { return pyramidSum(i, j, 0); }); }
};
