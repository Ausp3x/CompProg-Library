#pragma once
#include "../01-Core/01-template.hpp"

// S: O(1); U: O(log(n + 1)) amortized, O(S) amortized for S > 0; Q: O(log(n + 1)), O(1) for S > 0; M: O(n * max(S, 1))
// D: S = 0 any int symbol, S > 0 symbols in [BASE, BASE + S), n = s.size() < INT_MAX - 2
template<int S = 0, int BASE = 0> struct BasicPalindromicTreeLite {
    static_assert(S >= 0);
    struct Node {
        // len = the palindrome length; link = its longest proper palindromic suffix; diff = len - nodes[link].len
        int len, link, diff;
        // series = the first link with another diff; pos = its first end
        int series, pos;
        // next[c - BASE] = the palindrome with c at both ends, 0 or no entry without one
        std::conditional_t<S == 0, map<int, int>, array<int, S>> next{};

        template<typename Out> friend void debugView(const Node &u, Out &out) {
            map<int, int> next;
            if constexpr (S == 0) { next = u.next; }
            else { for (int x = 0; x < S; ++x) { if (u.next[x]) { next[x + BASE] = u.next[x]; } } }
            out("len", u.len); out("link", u.link); out("diff", u.diff); out("series", u.series); out("pos", u.pos); out("next", next);}
    };
    // nodes[0] = the root of length -1; nodes[1] = the empty palindrome
    vector<Node> nodes{{-1, 0, 0, 0, -1}, {0, 0, 0, 0, -1}};
    // s = the symbols; suffix[i] = the longest palindrome that ends at s[i]
    vector<int> s, suffix;

    BasicPalindromicTreeLite() = default;
    explicit BasicPalindromicTreeLite(string_view t) { for (char c : t) { append(uint8_t(c)); } }
    explicit BasicPalindromicTreeLite(const vector<int> &t) { for (int c : t) { append(c); } }
    int size() const { return int(nodes.size()); }
    int distinctPalindromes() const { return size() - 2; }
    // R: the palindrome c v c; N: -1
    int step(int v, int c) const {
        if constexpr (S == 0) {
            auto it = nodes[v].next.find(c);
            return it == nodes[v].next.end() ? -1 : it->second;}
        else { return BASE <= c && lng(c) - BASE < S && nodes[v].next[c - BASE] ? nodes[v].next[c - BASE] : -1; }}
    // D: v >= 2; R: {l, r}, s[l, r) = the first occurrence of v
    pair<int, int> palindrome(int v) const { assert(2 <= v && v < size()); return {nodes[v].pos - nodes[v].len + 1, nodes[v].pos + 1}; }

    // D: c in the alphabet; R: the node of the longest palindrome at the end
    int append(int c) {
        assert(S == 0 || (BASE <= c && lng(c) - BASE < S));
        int i = int(s.size()), v = i ? suffix[i - 1] : 1;
        s.push_back(c);
        auto fit = [&](int w) {
            while (i - nodes[w].len - 1 < 0 || s[i - nodes[w].len - 1] != c) { w = nodes[w].link; }
            return w;};
        v = fit(v);
        int u = step(v, c);
        if (u < 0) {
            int len = nodes[v].len + 2, link = len > 1 ? max(1, step(fit(nodes[v].link), c)) : 1, diff = len - nodes[link].len;
            u = size();
            nodes.push_back({len, link, diff, diff == nodes[link].diff ? nodes[link].series : link, i});
            if (S == 0 || (BASE <= c && lng(c) - BASE < S)) { nodes[v].next[c - (S ? BASE : 0)] = u; }} // guard
        suffix.push_back(u);
        return u;}
    // T: O(n); M: O(n)
    // R: res[v] = the occurrences of v in s
    vector<int> occurrenceCounts() const {
        vector<int> res(size());
        for (int v : suffix) { ++res[v]; }
        for (int v = size() - 1; v >= 2; --v) { res[nodes[v].link] += res[v]; }
        return res;}

    // T: O(n * log(n + 1)); M: O(n)
    // D: piece distributes over plus; R: res[i] = the plus of piece(res[l]) over the palindromes s[l, i)
    template<typename T, typename Plus, typename Piece>
    vector<T> palindromicFactorization(T zero, T one, Plus plus, Piece piece, bool even = false) const {
        int n = int(s.size());
        vector<T> res(n + 1, zero), series(size(), zero);
        res[0] = one;
        for (int i = 1; i <= n; ++i) {
            for (int v = suffix[i - 1]; nodes[v].len > 0; v = nodes[v].series) {
                const Node &u = nodes[v];
                series[v] = res[i - nodes[u.series].len - u.diff];
                if (u.diff == nodes[u.link].diff) { series[v] = plus(series[v], series[u.link]); }
                res[i] = plus(res[i], piece(series[v]));}
            if (even && i % 2) { res[i] = zero; }}
        return res;}
    // T: O(n * log(n + 1)); M: O(n)
    // R: res[i] = the least palindromes whose concatenation is s[0, i)
    vector<int> palindromicLength() const {
        return palindromicFactorization(INT_MAX, 0, [](int a, int b) { return min(a, b); }, [](int a) { return a + 1; });}
    // T: O(n * log(n + 1)); M: O(n)
    // R: res[i] = the partitions of s[0, i) into palindromes of even length
    template<typename T> vector<T> evenPalindromePartition() const {
        return palindromicFactorization(T(0), T(1), [](const T &a, const T &b) { return a + b; }, [](const T &a) { return a; }, true);}

    template<typename Out> friend void debugView(const BasicPalindromicTreeLite &t, Out &out) {
        int n = int(t.nodes.size());
        if constexpr (requires { out.edge(0, 0); }) {
            for (int v = 0; v < n; ++v) { out.node(0, std::to_string(v) + " len", t.nodes[v].len); }
            for (int v = 0; v < n; ++v) {
                if (v) { out.edge(v, t.nodes[v].link); }
                if constexpr (S == 0) {
                    for (auto [c, u] : t.nodes[v].next) { out.edge(v, u, c); }}
                else {
                    for (int x = 0; x < S; ++x) {
                        if (int u = t.nodes[v].next[x]) { out.edge(v, u, x + BASE); }}}}}
        else { out("nodes", t.nodes); out("s", t.s); out("suffix", t.suffix); }}
};
using PalindromicTreeLite = BasicPalindromicTreeLite<>;
template<int S = 26, int BASE = 'a'> using PalindromicTreeDenseLite = BasicPalindromicTreeLite<S, BASE>;
