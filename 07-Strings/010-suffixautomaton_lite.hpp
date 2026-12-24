#pragma once
#include "../01-Core/01-template.hpp"

// S: O(n * A); U: O(A) amortized; Q: O(m * log(A)), O(m) for S > 0; M: O(n * A), O(n) for S = 0
// D: S = 0 any byte, A = 256, S > 0 bytes in [BASE, BASE + S), A = S, n < 2^30 bytes, m = the bytes of a pattern
template<int S = 0, unsigned char BASE = 0> struct BasicSuffixAutomatonLite {
    struct Node {
        // len = the longest string of the state; link = the suffix link, -1 at the root; end = the end of its first occurrence
        int len = 0, link = -1, end = -1;
        // next[c - BASE] = the state by byte c, 0 or no entry without one
        std::conditional_t<S == 0, map<int, int>, array<int, S>> next{};

        template<typename Out> friend void debugView(const Node &u, Out &out) {
            auto a = u.next;
            map<char, int> next;
            for (int x = 0; x < (S ? S : 256); ++x) { if (a[x]) { next[char(x + BASE)] = a[x]; } }
            out("len", u.len); out("link", u.link); out("end", u.end); out("next", next);}
    };
    vector<Node> nodes{Node{}};
    int last = 0;
    // cnt[v] = the occurrences of v's strings
    vector<int> cnt;
    // paths[v] = the strings read from v, the empty one included
    vector<lng> paths;

    explicit BasicSuffixAutomatonLite(string_view s = {}) { for (char c : s) { extend(c); } build(); }
    // R: the state after u by byte c; N: -1
    int step(int u, char c) const {
        int x = uint8_t(c) - BASE;
        if constexpr (S == 0) { auto it = nodes[u].next.find(x); return it == nodes[u].next.end() ? -1 : it->second; }
        else { return 0 <= x && x < S && nodes[u].next[x] ? nodes[u].next[x] : -1; }}
    // D: c in the alphabet; E: c at the end of the text, build() needed before the other queries
    void extend(char c) {
        int cur = int(nodes.size()), p = last, len = nodes[last].len, x = uint8_t(c) - BASE;
        assert(S == 0 || (0 <= x && x < S));
        if (S && (x < 0 || x >= S)) { return; } // guard
        nodes.push_back({len + 1, 0, len, {}});
        for (; p != -1 && step(p, c) < 0; p = nodes[p].link) { nodes[p].next[x] = cur; }
        if (p != -1) {
            int q = nodes[cur].link = step(p, c);
            if (nodes[p].len + 1 < nodes[q].len) {
                int clone = nodes[cur].link = int(nodes.size());
                nodes.push_back(nodes[q]);
                nodes[clone].len = nodes[p].len + 1;
                for (; p != -1 && step(p, c) == q; p = nodes[p].link) { nodes[p].next[x] = clone; }
                nodes[q].link = clone;}}
        last = cur;}
    // E: cnt and paths of the text
    void build() {
        vector<vector<int>> by(nodes[last].len + 1);
        for (int v = 0; v < int(nodes.size()); ++v) { by[nodes[v].len].push_back(v); }
        cnt.assign(nodes.size(), 0); paths.assign(nodes.size(), 1);
        for (int len = nodes[last].len; len >= 0; --len) {
            for (int v : by[len]) {
                if (v) { cnt[nodes[v].link] += cnt[v] += nodes[v].end + 1 == len; }
                for (auto [x, u] = firstFrom(v, 0); u >= 0; std::tie(x, u) = firstFrom(v, x + 1)) { paths[v] += paths[u]; }}}
        cnt[0] = nodes[last].len + 1;}

    // R: the state of p, 0 for the empty string; N: -1
    int findNode(string_view p) const {
        int u = 0;
        for (char c : p) {
            if ((u = step(u, c)) < 0) { return -1; }}
        return u;}
    bool isSubstring(string_view p) const { return findNode(p) >= 0; }
    // R: the first start of p; N: -1
    int firstOccurrence(string_view p) const { int u = findNode(p); return u < 0 ? -1 : nodes[u].end - int(p.size()) + 1; }
    // D: built; R: the occurrences of p, n + 1 for the empty string
    int occurrenceCount(string_view p) const { int u = findNode(p); assert(cnt.size() == nodes.size()); return u < 0 ? 0 : cnt[u]; }
    // D: built; R: the number of distinct nonempty substrings
    lng distinctSubstrings() const { return paths[0] - 1; }
    // T: O(L * A); M: O(1)
    // D: built, L = the length of the answer; R: {start, length} of the k-th least distinct substring from 0; N: {-1, 0}
    pair<int, int> kthSubstringDistinct(lng k) const {
        assert(paths.size() == nodes.size());
        if (paths.size() != nodes.size() || k < 0 || k >= paths[0] - 1) { return {-1, 0}; } // guard
        for (int u = 0, len = 1;; ++len) {
            auto [x, v] = firstFrom(u, 0);
            for (; k >= paths[v]; std::tie(x, v) = firstFrom(u, x + 1)) { k -= paths[v]; }
            if (!k--) { return {nodes[v].end - len + 1, len}; }
            u = v;}}

    template<typename Out> friend void debugView(const BasicSuffixAutomatonLite &a, Out &out) {
        int n = int(a.nodes.size());
        if constexpr (requires { out.edge(0, 0); }) {
            for (int v = 0; v < n; ++v) { out.node(0, std::to_string(v) + " len", a.nodes[v].len); }
            for (int v = 0; v < n; ++v) {
                if (v) { out.edge(v, a.nodes[v].link); }
                for (int x = 0; x < (S ? S : 256); ++x) {
                    if (int u = a.step(v, char(x + BASE)); u >= 0) { out.edge(v, u, char(x + BASE)); }}}}
        else { out("nodes", a.nodes); out("last", a.last); out("cnt", a.cnt); }}

protected:
    // R: {y, state} of the least transition y >= x of u; N: {S, -1}
    pair<int, int> firstFrom(int u, int x) const {
        const auto &next = nodes[u].next;
        if constexpr (S == 0) { auto it = next.lower_bound(x); return it == next.end() ? pair<int, int>{S, -1} : pair<int, int>{*it}; }
        else { for (; x < S && !next[x]; ++x) {} return {x, x < S ? next[x] : -1}; }}
};
using SuffixAutomatonLite = BasicSuffixAutomatonLite<>;
template<int S = 26, unsigned char BASE = 'a'> using SuffixAutomatonDenseLite = BasicSuffixAutomatonLite<S, BASE>;

// T: O(n * log(A)); M: O(n)
// D: n = s.size() < 2^30, A = 256; R: res[i] = the number of distinct nonempty substrings of s[0, i), i in [0, n]
inline vector<lng> distinctSubstringsOnlineLite(string_view s) {
    SuffixAutomatonLite sam;
    vector<lng> res{0};
    for (char c : s) {
        sam.extend(c);
        res.push_back(res.back() + sam.nodes[sam.last].len - sam.nodes[sam.nodes[sam.last].link].len);}
    return res;}
