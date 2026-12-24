#pragma once
#include "../01-Core/01-template.hpp"

// S: O(1); U: O(log(n + 1)) amortized, O(S) amortized for S > 0; Q: O(log(n + 1)); M: O(n * max(S, 1))
// D: S = 0 any int symbol, S > 0 symbols in [BASE, BASE + S), n = s.size() < INT_MAX - 2
template<int S = 0, int BASE = 0> struct BasicPalindromicTree {
    static_assert(S >= 0);
    using Next = std::conditional_t<S == 0, map<int, int>, array<int, S>>;
    struct Node {
        // len = the palindrome length; link = its longest proper palindromic suffix; diff = len - nodes[link].len
        int len, link, diff;
        // series = the first link with another diff; parent = the palindrome without its two ends; pos = its first end
        int series, parent, pos;
        // next[c - BASE] = the palindrome with c at both ends, 0 or no entry without one
        Next next{};

        friend ostream &operator<<(ostream &os, const Node &u) {
            os << u.len << ' ' << u.link << ' ' << u.diff << ' ' << u.series << ' ' << u.parent << ' ' << u.pos;
            if constexpr (S == 0) {
                for (auto [c, v] : u.next) { os << ' ' << c << ' ' << v; }}
            else {
                for (int x = 0; x < S; ++x) {
                    if (u.next[x]) { os << ' ' << x + BASE << ' ' << u.next[x]; }}}
            return os;}
        template<typename Out> friend void debugView(const Node &u, Out &out) {
            map<int, int> next;
            if constexpr (S == 0) { next = u.next; }
            else {
                for (int x = 0; x < S; ++x) {
                    if (u.next[x]) { next[x + BASE] = u.next[x]; }}}
            out("len", u.len); out("link", u.link); out("diff", u.diff); out("series", u.series);
            out("parent", u.parent); out("pos", u.pos); out("next", next);}
    };
    // nodes[0] = the root of length -1; nodes[1] = the empty palindrome
    vector<Node> nodes{{-1, 0, 0, 0, 0, -1}, {0, 0, 0, 0, 0, -1}};
    // s = all symbols; suffix[i] = the longest palindrome that ends at s[i]
    vector<int> s, suffix;
    // last = the longest palindrome at the end; start = where the current string starts in s
    int last = 1, start = 0;

    BasicPalindromicTree() = default;
    explicit BasicPalindromicTree(string_view t) { build(t); }
    explicit BasicPalindromicTree(const vector<int> &t) { build(t); }
    void clear() { nodes.resize(2); nodes[0].next = nodes[1].next = Next{}; s.clear(); suffix.clear(); last = 1; start = 0; }
    void build(string_view t) { clear(); for (char c : t) { append(uint8_t(c)); } }
    void build(vector<int> t) { clear(); for (int c : t) { append(c); } }
    // E: the next append starts a new string in the same tree
    void newString() { start = int(s.size()); last = 1; }

    int size() const { return int(nodes.size()); }
    int distinctPalindromes() const { return size() - 2; }
    // R: the palindrome c v c; N: -1
    int step(int v, int c) const {
        if constexpr (S == 0) {
            auto it = nodes[v].next.find(c);
            return it == nodes[v].next.end() ? -1 : it->second;}
        else { return BASE <= c && lng(c) - BASE < S && nodes[v].next[c - BASE] ? nodes[v].next[c - BASE] : -1; }}
    // D: r in [0, n]; R: the node of the longest palindrome that ends s[0, r), 1 for r = 0
    int longestSuffixPalindrome(int r) const { assert(0 <= r && r <= int(s.size())); return r ? suffix[r - 1] : 1; }
    // D: v >= 2; R: {l, r}, s[l, r) = the first occurrence of v
    pair<int, int> palindrome(int v) const { assert(2 <= v && v < size()); return {nodes[v].pos - nodes[v].len + 1, nodes[v].pos + 1}; }
    // D: s[l, r) within one string; R: the length of its longest palindromic suffix
    int substringSuffixPalindrome(int l, int r) const {
        assert(0 <= l && l <= r && r <= int(s.size()));
        for (int v = longestSuffixPalindrome(r); nodes[v].len > 0; v = nodes[v].series) {
            const Node &u = nodes[v];
            if (u.len <= r - l) { return u.len; }
            if (nodes[u.series].len + u.diff <= r - l) { return u.len - (u.len - (r - l) + u.diff - 1) / u.diff * u.diff; }}
        return 0;}

    // D: n < INT_MAX - 3, c in the alphabet; R: the node of the longest palindrome at the end
    int append(int c) {
        assert(s.size() < INT_MAX - 3 && (S == 0 || (BASE <= c && lng(c) - BASE < S)));
        int i = int(s.size());
        s.push_back(c);
        auto fits = [&](int v) { return i - nodes[v].len - 1 >= start && s[i - nodes[v].len - 1] == c; };
        int v = last;
        while (!fits(v)) { v = nodes[v].link; }
        int u = step(v, c);
        if (u < 0) {
            int len = nodes[v].len + 2, link = 1;
            if (len > 1) {
                int w = nodes[v].link;
                while (!fits(w)) { w = nodes[w].link; }
                link = max(1, step(w, c));}
            int diff = len - nodes[link].len;
            u = size();
            nodes.push_back({len, link, diff, diff == nodes[link].diff ? nodes[link].series : link, v, i});
            if constexpr (S == 0) { nodes[v].next.emplace(c, u); }
            else if (BASE <= c && lng(c) - BASE < S) { nodes[v].next[c - BASE] = u; }} // guard
        suffix.push_back(u);
        return last = u;}

    // T: O(V + r - l); M: O(V)
    // D: V = size(), r = -1 for n; R: res[v] = the occurrences of v that end in s[l, r)
    vector<int> occurrenceCounts(int l = 0, int r = -1) const {
        if (r == -1) { r = int(s.size()); }
        assert(0 <= l && l <= r && r <= int(s.size()));
        vector<int> res(size());
        for (int i = l; i < r; ++i) { ++res[suffix[i]]; }
        for (int v = size() - 1; v >= 2; --v) { res[nodes[v].link] += res[v]; }
        return res;}
    // T: O(n + V); M: O(n + V)
    // D: V = size(); R: res[i] = the palindromes that end at s[i]
    vector<int> occurrencesAt() const {
        vector<int> depth(size()), res(s.size());
        for (int v = 2; v < size(); ++v) { depth[v] = depth[nodes[v].link] + 1; }
        for (int i = 0; i < int(s.size()); ++i) { res[i] = depth[suffix[i]]; }
        return res;}

    // T: O(n * log(n + 1)); M: O(n + V)
    // D: V = size(), piece distributes over plus; R: res[i] = the plus of piece(res[l]) over the palindromes s[l, i)
    template<typename T, typename Plus, typename Piece>
    vector<T> palindromicFactorization(T zero, T one, Plus plus, Piece piece, bool even = false) const {
        int n = int(s.size()) - start;
        vector<T> res(n + 1, zero), series(size(), zero);
        res[0] = one;
        for (int i = 1; i <= n; ++i) {
            for (int v = suffix[start + i - 1]; nodes[v].len > 0; v = nodes[v].series) {
                const Node &u = nodes[v];
                series[v] = res[i - nodes[u.series].len - u.diff];
                if (u.diff == nodes[u.link].diff) { series[v] = plus(series[v], series[u.link]); }
                res[i] = plus(res[i], piece(series[v]));}
            if (even && i % 2) { res[i] = zero; }}
        return res;}
    // T: as palindromicFactorization; M: O(n + V)
    // D: V = size(); R: res[i] = the least palindromes whose concatenation is the prefix i of the current string
    vector<int> palindromicLength() const {
        return palindromicFactorization(INT_MAX, 0, [](int a, int b) { return min(a, b); }, [](int a) { return a + 1; });}
    // T: as palindromicFactorization; M: O(n + V)
    // D: V = size(); R: res[i] = the partitions of the prefix i of the current string into palindromes of even length
    template<typename T> vector<T> evenPalindromePartition() const {
        return palindromicFactorization(T(0), T(1), [](const T &a, const T &b) { return a + b; }, [](const T &a) { return a; }, true);}
    // T: as palindromicFactorization; M: O(n + V)
    // D: V = size(); R: the cuts 0 = c[0] < ... < c[k] = n of the current string into the least number k of palindromes
    vector<int> minPalindromePartition() const {
        int n = int(s.size()) - start;
        vector<pair<int, int>> best(n + 1, {INT_MAX, 0}), series(size());
        best[0] = {0, 0};
        for (int i = 1; i <= n; ++i) {
            for (int v = suffix[start + i - 1]; nodes[v].len > 0; v = nodes[v].series) {
                const Node &u = nodes[v];
                int j = i - nodes[u.series].len - u.diff;
                series[v] = {best[j].first, j};
                if (u.diff == nodes[u.link].diff) { series[v] = min(series[v], series[u.link]); }
                best[i] = min(best[i], {series[v].first + 1, series[v].second});}}
        vector<int> res{n};
        while (n) { res.push_back(n = best[n].second); }
        reverse(res.begin(), res.end());
        return res;}

    friend ostream &operator<<(ostream &os, const BasicPalindromicTree &t) {
        for (int v = 0; v < t.size(); ++v) { os << (v ? "\n" : "") << t.nodes[v]; }
        return os;}
    template<typename Out> friend void debugView(const BasicPalindromicTree &t, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int v = 0; v < t.size(); ++v) { out.node(0, std::to_string(v) + " len", t.nodes[v].len); }
            for (int v = 0; v < t.size(); ++v) {
                if (v) { out.edge(v, t.nodes[v].link); }
                if constexpr (S == 0) {
                    for (auto [c, u] : t.nodes[v].next) { out.edge(v, u, c); }}
                else {
                    for (int x = 0; x < S; ++x) {
                        if (int u = t.nodes[v].next[x]) { out.edge(v, u, x + BASE); }}}}}
        else { out("nodes", t.nodes); out("s", t.s); out("suffix", t.suffix); out("last", t.last); out("start", t.start); }}
};
using PalindromicTree = BasicPalindromicTree<>;
template<int S = 26, int BASE = 'a'> using PalindromicTreeDense = BasicPalindromicTree<S, BASE>;
