#pragma once

#include "../01-Core/01-template.hpp"

// S: O(n * log(n + 1)); U: O(k + n / k); Q: O(k + (n / k) * log(k + 1)); M: O(n + 1)
// D: n <= INT_MAX, < a total order that + preserves, k = width = B, or max(1, floor(sqrt(n * log2(n + 1)))) for B = 0
template<typename T>
struct SortedBlocksLite {
    int n = 0, width = 1;
    vector<T> v, s, add_tag, set_val;
    vector<int> ord;
    vector<bool> assigned;

    explicit SortedBlocksLite(vector<T> a, int B = 0) : n(int(a.size())), v(std::move(a)) {
        assert(v.size() <= size_t(INT_MAX) && B >= 0); width = B ? B : max(1, int(std::sqrt(n * std::log2(n + 1.0))));
        int count = n / width + (n % width != 0);
        add_tag.assign(count, T(0)); set_val.assign(count, T(0)); assigned.assign(count, false);
        ord.resize(n); s.assign(n, T(0));
        for (int bi = 0; bi < count; ++bi) {
            auto b = ord.begin() + bi * width, e = b + min(width, n - bi * width);
            std::iota(b, e, bi * width);
            sort(b, e, [&](int i, int j) { return v[i] < v[j]; });
            for (auto it = b; it != e; ++it) { s[it - ord.begin()] = v[*it]; }}}

    void add(int l, int r, T x) {
        blocks(l, r, [&](int bi) { T &tag = assigned[bi] ? set_val[bi] : add_tag[bi]; tag = tag + x; },
            [&](int bi, int lo, int hi) { reorder(bi, lo, hi, [&](T &y) { y = y + x; }); });}
    void assign(int l, int r, T x) {
        blocks(l, r, [&](int bi) { assigned[bi] = true; set_val[bi] = x; },
            [&](int bi, int lo, int hi) { reorder(bi, lo, hi, [&](T &y) { y = x; }); });}
    int countLess(int l, int r, const T &x) const { return countBelow(l, r, [&](const T &y) { return y < x; }); }
    int countLeq(int l, int r, const T &x) const { return countBelow(l, r, [&](const T &y) { return !(x < y); }); }
    // R: res = the largest value < x in [l, r); N: false when there is none, res unchanged
    bool maxLess(int l, int r, T x, T &res) const {
        bool found = false;
        auto relax = [&](const T &y) { if (y < x && (!found || res < y)) { res = y; found = true; }};
        blocks(l, r, [&](int bi) {
            if (assigned[bi]) { relax(set_val[bi]); return; }
            int j = first(bi, [&](const T &y) { return y < x; });
            if (j > bi * width) { relax(s[j - 1] + add_tag[bi]); }},
            [&](int, int lo, int hi) { for (int i = lo; i < hi; ++i) { relax(get(i)); }});
        return found;}

    // T: O(1); M: O(1)
    T get(int i) const { assert(0 <= i && i < n); int bi = i / width; return assigned[bi] ? set_val[bi] : v[i] + add_tag[bi]; }
    // T: O(n); M: O(n)
    vector<T> values() const {
        vector<T> res; res.reserve(n);
        for (int i = 0; i < n; ++i) { res.push_back(get(i)); }
        return res;}
    int countGeq(int l, int r, const T &x) const { return r - l - countLess(l, r, x); }
    int countGreater(int l, int r, const T &x) const { return r - l - countLeq(l, r, x); }
    int countEqual(int l, int r, const T &x) const { return countLeq(l, r, x) - countLess(l, r, x); }

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const SortedBlocksLite &a) {
        for (int i = 0; i < a.n; ++i) { os << (i ? " " : "") << a.get(i); }
        return os;}
    template<class Out> friend void debugView(const SortedBlocksLite &a, Out &out) { out(a.values()); }

protected:
    template<typename Full, typename Part>
    void blocks(int l, int r, Full full, Part part) const {
        assert(0 <= l && l <= r && r <= n);
        while (l < min(r, n)) {
            int bi = l / width, start = bi * width, end = start + min(width, n - start), stop = min(r, end);
            if (l == start && stop == end) { full(bi); }
            else { part(bi, l, stop); }
            l = stop;}}
    template<typename P>
    int first(int bi, P below) const {
        int start = bi * width, end = start + min(width, n - start);
        return int(std::partition_point(s.begin() + start, s.begin() + end, [&](const T &y) { return below(y + add_tag[bi]); }) - s.begin());}
    template<typename P>
    int countBelow(int l, int r, P below) const {
        int res = 0;
        blocks(l, r, [&](int bi) {
            res += assigned[bi] ? (below(set_val[bi]) ? min(width, n - bi * width) : 0) : first(bi, below) - bi * width;},
            [&](int, int lo, int hi) { for (int i = lo; i < hi; ++i) { res += below(get(i)); }});
        return res;}
    // D: [lo, hi) within block bi; E: v[lo, hi) = f of their values, the block's tags cleared, ord and s sorted again
    template<typename F>
    void reorder(int bi, int lo, int hi, F f) {
        int start = bi * width, end = start + min(width, n - start);
        for (int i = start; i < end; ++i) { v[i] = get(i); }
        add_tag[bi] = T(0); assigned[bi] = false;
        for (int i = lo; i < hi; ++i) { f(v[i]); }
        auto b = ord.begin() + start, e = ord.begin() + end;
        auto mid = std::stable_partition(b, e, [&](int i) { return i < lo || i >= hi; });
        std::inplace_merge(b, mid, e, [&](int i, int j) { return v[i] < v[j]; });
        for (int j = start; j < end; ++j) { s[j] = v[ord[j]]; }}
};
