#pragma once
#include "../01-Core/01-template.hpp"
#include "012-sais.hpp"

namespace lyndon_detail {
    template<typename S> auto at(const S &s, int i) {
        if constexpr (std::is_same_v<std::decay_t<decltype(s[0])>, char>) { return uint8_t(s[i]); }
        else { return s[i]; }}
    // R: the cuts of the Lyndon factorization of s[l, n), l and n included
    template<typename S> vector<int> cuts(const S &s, int l) {
        int n = int(s.size());
        vector<int> res{l};
        for (int i = l; i < n;) {
            int j = i + 1, k = i;
            while (j < n && !(at(s, j) < at(s, k))) {
                k = at(s, k) < at(s, j) ? i : k + 1;
                ++j;}
            while (i <= k) { i += j - k; res.push_back(i); }}
        return res;}
} // namespace lyndon_detail

// T: O(n); M: O(n)
// D: n = s.size() < INT_MAX, char as unsigned; R: the cuts 0 = c[0] < ... < c[k] = n of the Lyndon factorization
template<typename S> vector<int> duval(const S &s) { assert(s.size() < INT_MAX); return lyndon_detail::cuts(s, 0); }
// T: O(n); M: O(1)
// D: as duval; R: the length of the longest Lyndon prefix, 0 for the empty string
template<typename S> int longestLyndonPrefix(const S &s) {
    assert(s.size() < INT_MAX);
    int n = int(s.size()), j = 1, k = 0;
    while (j < n && !(lyndon_detail::at(s, j) < lyndon_detail::at(s, k))) {
        k = lyndon_detail::at(s, k) < lyndon_detail::at(s, j) ? 0 : k + 1;
        ++j;}
    return n ? j - k : 0;}
// T: O(n); M: O(1)
// D: as duval; R: whether s is nonempty and less than each of its proper suffixes
template<typename S> bool isLyndon(const S &s) { return !s.empty() && longestLyndonPrefix(s) == int(s.size()); }
// T: O(n); M: O(n)
// D: s Lyndon, n >= 2; R: the i for which s[i, n) is the longest proper Lyndon suffix
template<typename S> int standardFactorization(const S &s) {
    assert(s.size() >= 2 && isLyndon(s));
    auto c = lyndon_detail::cuts(s, 1);
    return c[c.size() - 2];}

// T: O(n * log(n + 1)), O(n) for bytes; M: O(n)
// D: as duval; R: res[i] = the length of the longest Lyndon prefix of s[i, n)
template<typename S> vector<int> lyndonArray(const S &s) {
    assert(s.size() < INT_MAX);
    using C = decltype(lyndon_detail::at(s, 0));
    int n = int(s.size()), upper = 255;
    vector<int> code(n), res(n), st;
    if constexpr (std::is_integral_v<C> && sizeof(C) == 1) {
        for (int i = 0; i < n; ++i) { code[i] = int(lyndon_detail::at(s, i)) - std::numeric_limits<C>::min(); }}
    else {
        vector<int> id(n);
        iota(id.begin(), id.end(), 0);
        sort(id.begin(), id.end(), [&](int i, int j) { return lyndon_detail::at(s, i) < lyndon_detail::at(s, j); });
        for (int t = 1; t < n; ++t) {
            code[id[t]] = code[id[t - 1]] + (lyndon_detail::at(s, id[t - 1]) < lyndon_detail::at(s, id[t]));}
        upper = n ? code[id[n - 1]] : 0;}
    for (int r = 0; int i : sais(code, upper)) { code[i] = r++; }
    for (int i = n - 1; i >= 0; --i) {
        while (!st.empty() && code[st.back()] > code[i]) { st.pop_back(); }
        res[i] = (st.empty() ? n : st.back()) - i;
        st.push_back(i);}
    return res;}

// S: NA; U: NA; Q: NA; M: O(n)
struct LyndonTree {
    // l[v] = the start of node v; r[v] = its end; left[v] = its left child, -1 at a leaf; right[v] = its right child
    vector<int> l, r, left, right;
    // roots = the nodes of the Lyndon factors, in order
    vector<int> roots;

    friend ostream &operator<<(ostream &os, const LyndonTree &t) {
        const char *line = "";
        for (const auto *a : {&t.l, &t.r, &t.left, &t.right, &t.roots}) {
            os << line;
            for (int i = 0; i < int(a->size()); ++i) { os << (i ? " " : "") << (*a)[i]; }
            line = "\n";}
        return os;}
    template<typename Out> friend void debugView(const LyndonTree &t, Out &out) {
        out("l", t.l); out("r", t.r); out("left", t.left); out("right", t.right); out("roots", t.roots);}
};
// T: O(n); M: O(n)
// D: lambda = lyndonArray(s); R: the tree of standard factorizations of each Lyndon factor of s, leaf i = [i, i + 1)
inline LyndonTree lyndonTree(const vector<int> &lambda) {
    int n = int(lambda.size());
    LyndonTree t{vector<int>(n), vector<int>(n), vector<int>(n, -1), vector<int>(n, -1), {}};
    for (int i = n - 1; i >= 0; --i) {
        assert(1 <= lambda[i] && lambda[i] <= n - i);
        int u = i;
        t.l[i] = i;
        t.r[i] = i + 1;
        while (!t.roots.empty() && t.r[t.roots.back()] <= i + lambda[i]) {
            t.l.push_back(i); t.r.push_back(t.r[t.roots.back()]);
            t.left.push_back(u); t.right.push_back(t.roots.back());
            t.roots.pop_back();
            u = int(t.l.size()) - 1;}
        t.roots.push_back(u);}
    reverse(t.roots.begin(), t.roots.end());
    return t;}
// T: O(out); M: O(out)
// D: lambda = lyndonArray(s), i in [0, n]; R: the cuts of the Lyndon factorization of s[i, n), i and n included
inline vector<int> suffixFactorization(const vector<int> &lambda, int i) {
    int n = int(lambda.size());
    assert(0 <= i && i <= n);
    i = std::clamp(i, 0, n); // guard
    vector<int> res{i};
    while (i < n) {
        assert(1 <= lambda[i] && lambda[i] <= n - i);
        res.push_back(i += std::clamp(lambda[i], 1, n - i));} // guard
    return res;}

// S: O(1); U: O(1) amortized; Q: O(out); M: O(n)
// D: T totally ordered, n = s.size() < INT_MAX
template<typename T = int> struct IncrementalLyndon {
    vector<T> s;
    // mn[m] = the length of the least nonempty suffix of s[0, m)
    vector<int> mn{0};
    // i = the start of the open Lyndon power; j = the next symbol to read; k = the symbol s[j] is compared with
    int i = 0, j = 0, k = 0;

    // D: n < INT_MAX - 1; E: c at the end of s
    void add(T c) {
        assert(s.size() < INT_MAX - 1);
        s.push_back(c);
        mn.push_back(0);
        for (int n = int(s.size()); j < n;) {
            if (j == i) { k = i; mn[++j] = 1; }
            else if (s[k] < s[j]) { k = i; ++j; mn[j] = j - i; }
            else if (s[j] < s[k]) { i += ((k - i) / (j - k) + 1) * (j - k); j = i; }
            else { ++k; ++j; mn[j] = (j - i) % (j - k) ? mn[k] : j - k; }}}

    int size() const { return int(s.size()); }
    // T: O(1); M: O(1)
    // D: m in [0, n]; R: the length of the least nonempty suffix of s[0, m), 0 for m = 0
    int minSuffix(int m) const { assert(0 <= m && m <= size()); return mn[m]; }
    // D: m in [0, n]; R: the cuts of the Lyndon factorization of s[0, m), 0 and m included
    vector<int> factorize(int m) const {
        assert(0 <= m && m <= size());
        m = std::clamp(m, 0, size()); // guard
        vector<int> res{m};
        while (m) { res.push_back(m -= mn[m]); }
        reverse(res.begin(), res.end());
        return res;}

    friend ostream &operator<<(ostream &os, const IncrementalLyndon &a) {
        for (int m = 0; m < a.size(); ++m) { os << (m ? " " : "") << a.s[m]; }
        return os;}
    template<typename Out> friend void debugView(const IncrementalLyndon &a, Out &out) { out("s", a.s); out("mn", a.mn); }
};

// T: O(n); M: O(1)
// D: w a Lyndon word over [0, k), 1 <= w.size() <= n; E: w = the next one of length <= n; N: false, w empty
inline bool nextLyndonWord(vector<int> &w, int n, int k) {
    int m = int(w.size());
    assert(1 <= m && m <= n && k >= 1);
    for (int i = m; m && i < n; ++i) { w.push_back(w[i - m]); } // guard
    while (!w.empty() && w.back() == k - 1) { w.pop_back(); }
    if (w.empty()) { return false; }
    ++w.back();
    return true;}
// T: O(n + out); M: O(n)
// D: out = the Lyndon words over [0, k) of length <= n; E: f(w) for each in order, those of length n alone if exact
template<typename F> void lyndonWords(int n, int k, F f, bool exact = false) {
    assert(n >= 0 && k >= 0);
    for (vector<int> w{0}; n > 0 && k > 0;) {
        if (!exact || int(w.size()) == n) { f(std::as_const(w)); }
        if (!nextLyndonWord(w, n, k)) { return; }}}
