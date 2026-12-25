#pragma once

#include "../01-Core/01-template.hpp"

// S: O((n + 1) * (m + 1)); U: NA; Q: O(1); M: O((n + 1) * (m + 1))
// D: every sum of a subset of the cells fits T, r >= 0, dx and dy in {-1, 1}, any apex, cells outside the grid count 0
template<typename T>
struct TrianglePrefixSumLite {
    int n, m;
    // su[i * m + j] = sum of cells with i' <= i, i' + j' <= i + j; sv[i * m + j] = that with i' <= i, i' - j' <= i - j
    vector<T> su, sv;
    // box[i * (m + 1) + j] = the sum of the cells with i' < i, j' < j
    vector<T> box;

    explicit TrianglePrefixSumLite(const vector<vector<T>> &a) : n(int(a.size())), m(n ? int(a[0].size()) : 0) {
        assert(std::ranges::all_of(a, [&](const vector<T> &row) { return row.size() == size_t(m); }));
        su.resize(size_t(n) * m); sv.resize(size_t(n) * m); box.assign((size_t(n) + 1) * (size_t(m) + 1), T(0));
        for (int i = 0; i < n; ++i) {
            size_t o = size_t(i) * m, b = size_t(i) * (size_t(m) + 1);
            T row = T(0);
            for (int j = 0; j < m; ++j) {
                row += a[i][j]; su[o + j] = row; box[b + m + j + 2] = box[b + j + 1] + row;
                if (i) { su[o + j] += su[o - m + min(j + 1, m - 1)]; }}
            row = T(0);
            for (int j = m; j-- > 0;) {
                row += a[i][j]; sv[o + j] = row;
                if (i) { sv[o + j] += sv[o - m + max(j - 1, 0)]; }}}}

    // R: the sum of the cells (x + dx * s, y + dy * t) with s, t >= 0 and s + t <= r
    T triangleSum(int x, int y, int r, int dx, int dy) const {
        lng top = dx > 0 ? lng(x) - 1 : lng(x) - r - 1, bottom = dx > 0 ? lng(x) + r : x, s = lng(x) + y, d = lng(x) - y;
        auto u = [&](lng t) { return belowU(bottom, t) - belowU(top, t); };
        auto v = [&](lng t) { return belowV(bottom, t) - belowV(top, t); };
        auto c = [&](lng q) { return corner(bottom, q) - corner(top, q); };
        if (dx == dy) { return dx > 0 ? u(s + r) - c(lng(y) - 1) : c(y) - u(s - r - 1); }
        T rest = (rows(bottom) - rows(top)) - c(dx > 0 ? y : lng(y) - 1);
        return dx > 0 ? v(d + r) - rest : rest - v(d - r - 1);}
    // R: the sum of the cells with |j - y| <= i - x <= r
    T pyramidSum(int x, int y, int r) const {
        lng s = lng(x) + y, d = lng(x) - y, bottom = lng(x) + r;
        return (rows(bottom) - belowU(bottom, s - 1)) - (belowV(bottom, d - 1) - cone(lng(x) - 1, s - 1, d - 1));}
    // R: the sum of the cells with |j - y| <= x - i <= r
    T invertedPyramidSum(int x, int y, int r) const {
        lng s = lng(x) + y, d = lng(x) - y;
        return cone(x, s, d) - cone(lng(x) - r - 1, s, d);}
    // R: the sum of the cells with |i - x| + |j - y| <= r
    T rhombusSum(int x, int y, int r) const {
        lng s = lng(x) + y, d = lng(x) - y;
        auto quadrant = [&](lng u, lng v) { return cone((u + v) >> 1, u, v); };
        return (quadrant(s + r, d + r) - quadrant(s - r - 1, d + r)) - (quadrant(s + r, d - r - 1) - quadrant(s - r - 1, d - r - 1));}

    template<typename Out> friend void debugView(const TrianglePrefixSumLite &a, Out &out) { out(a.cells()); }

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
        return p <= 0 || q <= 0 ? T(0) : box[size_t(p) * (size_t(m) + 1) + size_t(q)];}
    vector<vector<T>> cells() const {
        vector<vector<T>> res(n, vector<T>(m));
        for (int i = 0; i < n; ++i) { for (int j = 0; j < m; ++j) { res[i][j] = pyramidSum(i, j, 0); }}
        return res;}
};
