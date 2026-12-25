#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n * log(n + 1)); U: NA; Q: O(1); M: O(n * log(n + 1))
// D: M with S and an associative op, no e, l < r in products, prod also needs op idempotent
template<typename M>
struct SparseTable {
    using S = typename M::S;
    [[no_unique_address]] M m;
    int n, h;
    vector<vector<S>> v;

    explicit SparseTable(vector<S> a = {}, M mon = {}) : m(std::move(mon)), n(0), h(0) {
        assert(a.size() <= INT_MAX);
        n = int(a.size()); h = std::bit_width(uint(n));
        if (!n) { return; }
        v.reserve(h); v.push_back(std::move(a));
        for (int i = 1; i < h; ++i) {
            int len = 1 << i;
            vector<S> level; level.reserve(n - len + 1);
            for (int j = 0; j <= n - len; ++j) {
                level.push_back(m.op(v[i - 1][j], v[i - 1][j + len / 2]));}
            v.push_back(std::move(level));}}

    S prod(int l, int r) const {
        assert(0 <= l && l < r && r <= n);
        int i = std::bit_width(uint(r - l)) - 1;
        return m.op(v[i][l], v[i][r - (1 << i)]);}
    // T: O(log(n + 1)); M: O(1)
    S associativeProd(int l, int r) const {
        assert(0 <= l && l < r && r <= n);
        int i = std::bit_width(uint(r - l)) - 1;
        S acc = v[i][l]; l += 1 << i;
        while (l < r) {
            i = std::bit_width(uint(r - l)) - 1;
            acc = m.op(acc, v[i][l]); l += 1 << i;}
        return acc;}
    // T: O(log(n + 1)); M: O(1)
    // D: pred false on every range holding a failing one; R: the largest r with r == l or pred(associativeProd(l, r))
    template<typename G>
    int maxRight(int l, G pred) const {
        assert(0 <= l && l <= n);
        int r = l;
        std::optional<S> acc;
        for (int i = h; i-- > 0;) {
            if ((1 << i) <= n - r) {
                S next = acc ? m.op(*acc, v[i][r]) : v[i][r];
                if (pred(next)) { acc = std::move(next); r += 1 << i; }}}
        return r;}
    // T: O(log(n + 1)); M: O(1)
    // D: as maxRight; R: the smallest l with l == r or pred(associativeProd(l, r))
    template<typename G>
    int minLeft(int r, G pred) const {
        assert(0 <= r && r <= n);
        int l = r;
        std::optional<S> acc;
        for (int i = h; i-- > 0;) {
            if ((1 << i) <= l) {
                S next = acc ? m.op(v[i][l - (1 << i)], *acc) : v[i][l - (1 << i)];
                if (pred(next)) { acc = std::move(next); l -= 1 << i; }}}
        return l;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const SparseTable &a) {
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << a.v[0][i]; }
        return os;}
    template<typename Out> friend void debugView(const SparseTable &a, Out &out) { out(a.v); }
};

// S: O(rows * cols * log(rows + 1) * log(cols + 1)); U: NA; Q: O(1); M: O(rows * cols * log(rows + 1) * log(cols + 1))
// D: rows * cols <= INT_MAX, op associative, commutative and idempotent, no e, x1 < x2 and y1 < y2 in prod
template<typename M>
struct SparseTable2D {
    using S = typename M::S;
    [[no_unique_address]] M m;
    int rows, cols, hr, hc;
    vector<vector<S>> v;

    explicit SparseTable2D(const vector<vector<S>> &a = {}, M mon = {}) : m(std::move(mon)), rows(0), cols(0), hr(0), hc(0) {
        assert(a.size() <= INT_MAX && (a.empty() || a[0].size() <= INT_MAX / a.size()));
        rows = int(a.size()); cols = rows ? int(a[0].size()) : 0;
        assert(std::ranges::all_of(a, [this](const vector<S> &row) { return row.size() == size_t(cols); }));
        hr = std::bit_width(uint(rows)); hc = std::bit_width(uint(cols));
        if (!rows || !cols) { return; }
        v.resize(hr * hc);
        v[0].reserve(rows * cols);
        for (const auto &row : a) { v[0].insert(v[0].end(), row.begin(), row.end()); }
        for (int i = 0; i < hr; ++i) {
            for (int j = !i; j < hc; ++j) {
                int w = cols - (1 << j) + 1, h = rows - (1 << i) + 1;
                const vector<S> &src = j ? v[i * hc + j - 1] : v[(i - 1) * hc];
                int sw = j ? cols - (1 << (j - 1)) + 1 : w, di = j ? 0 : 1 << (i - 1), dj = j ? 1 << (j - 1) : 0;
                vector<S> &dst = v[i * hc + j]; dst.reserve(h * w);
                for (int x = 0; x < h; ++x) {
                    for (int y = 0; y < w; ++y) { dst.push_back(m.op(src[x * sw + y], src[(x + di) * sw + y + dj])); }}}}}

    S prod(int x1, int y1, int x2, int y2) const {
        assert(0 <= x1 && x1 < x2 && x2 <= rows && 0 <= y1 && y1 < y2 && y2 <= cols);
        int i = std::bit_width(uint(x2 - x1)) - 1, j = std::bit_width(uint(y2 - y1)) - 1, w = cols - (1 << j) + 1;
        const vector<S> &t = v[i * hc + j];
        x2 -= 1 << i; y2 -= 1 << j;
        return m.op(m.op(t[x1 * w + y1], t[x1 * w + y2]), m.op(t[x2 * w + y1], t[x2 * w + y2]));}

    // T: O(rows * cols); M: O(1)
    friend ostream &operator<<(ostream &os, const SparseTable2D &a) {
        for (int x = 0; x < a.rows; ++x) {
            os << (x ? "\n" : "");
            for (int y = 0; y < a.cols; ++y) { os << (y ? " " : "") << a.v[0][x * a.cols + y]; }}
        return os;}
    template<typename Out> friend void debugView(const SparseTable2D &a, Out &out) {
        vector<vector<S>> g(a.rows);
        for (int x = 0; x < a.rows && a.cols; ++x) { g[x].assign(a.v[0].begin() + x * a.cols, a.v[0].begin() + (x + 1) * a.cols); }
        out(g);}
};
