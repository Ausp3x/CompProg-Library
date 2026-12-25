#pragma once
#include "../01-Core/01-template.hpp"

// S: O(1); U: O(L * log(A + 1)) amortized, O(L * S) for S > 0; Q: O(L * log(A + 1)), O(L) for S > 0; M: O(P * (S + 1))
// D: S = 0 any byte, S > 0 bytes in [BASE, BASE + S), P = the most nodes held, A <= 256 = the most children of a node
template<int S = 0, unsigned char BASE = 0> struct BasicTrieLite {
    static_assert(S >= 0 && BASE + S <= 256 && (S || !BASE));
    struct Node {
        // next[c - BASE] = the child by byte c, 0 or no entry without one
        std::conditional_t<S == 0, map<unsigned char, int>, array<int, S>> next{};
        // terminal = the copies of the word that ends here; pass = the copies with it as a prefix
        lng terminal = 0, pass = 0;

        template<typename Out> friend void debugView(const Node &u, Out &out) {
            out("next", u.next); out("terminal", u.terminal); out("pass", u.pass);}
    };
    vector<Node> nodes{Node{}};
    // free = the erased nodes, reused first
    vector<int> free;

    lng size() const { return nodes[0].pass; }
    int newNode() {
        if (free.empty()) { nodes.emplace_back(); return int(nodes.size()) - 1; }
        int u = free.back();
        free.pop_back();
        return u;}
    // R: the child of u by byte c; N: -1
    int step(int u, char c) const {
        int x = uint8_t(c) - BASE;
        if constexpr (S == 0) {
            auto it = nodes[u].next.find(uint8_t(x));
            return it == nodes[u].next.end() ? -1 : it->second;}
        else { return 0 <= x && x < S && nodes[u].next[x] ? nodes[u].next[x] : -1; }}
    // R: the node of s, 0 for the empty word; N: -1
    int findNode(string_view s) const {
        int u = 0;
        for (char c : s) {
            if ((u = step(u, c)) < 0) { return -1; }}
        return u;}
    // R: the copies of s
    lng count(string_view s) const { int u = findNode(s); return u < 0 ? 0 : nodes[u].terminal; }
    // R: the words that start with s, copies counted
    lng countPrefix(string_view s) const { int u = findNode(s); return u < 0 ? 0 : nodes[u].pass; }
    bool search(string_view s) const { return count(s) != 0; }

    // D: k > 0, size() + k < 2^63, the bytes of s in the alphabet; E: k copies more of s
    void insert(string_view s, lng k = 1) {
        bool ok = k > 0 && size() <= std::numeric_limits<lng>::max() - k
                  && std::ranges::all_of(s, [](uint8_t c) { return !S || (BASE <= c && c < BASE + S); });
        assert(ok);
        if (!ok) { return; } // guard
        int u = 0;
        nodes[u].pass += k;
        for (char c : s) {
            int v = step(u, c);
            if (v < 0) {
                v = newNode();
                nodes[u].next[uint8_t(c) - BASE] = v;}
            u = v;
            nodes[u].pass += k;}
        nodes[u].terminal += k;}
    // D: k > 0; E: k copies fewer of s; N: false when s has fewer, nothing changed
    bool erase(string_view s, lng k = 1) {
        assert(k > 0);
        if (k <= 0) { return false; } // guard
        if (int u = findNode(s); u < 0 || nodes[u].terminal < k) { return false; }
        vector<int> path{0};
        for (char c : s) { path.push_back(step(path.back(), c)); }
        nodes[path.back()].terminal -= k;
        for (int v : path) { nodes[v].pass -= k; }
        for (int i = int(s.size()); i && !nodes[path[i]].pass; --i) {
            if constexpr (S == 0) { nodes[path[i - 1]].next.erase(uint8_t(s[i - 1])); }
            else { nodes[path[i - 1]].next[uint8_t(s[i - 1]) - BASE] = 0; }
            free.push_back(path[i]);}
        return true;}
    // R: false if visit stopped it; E: visit(length, copies) for each word that is a prefix of q, until it is false
    template<typename F> bool forEachPrefixOf(string_view q, F &&visit) const {
        for (int i = 0, u = 0;; ++i) {
            if (nodes[u].terminal && !visit(i, nodes[u].terminal)) { return false; }
            if (i == int(q.size()) || (u = step(u, q[i])) < 0) { return true; }}}
    // R: the length of the longest word that is a prefix of q; N: -1
    int longestPrefix(string_view q) const {
        int res = -1;
        forEachPrefixOf(q, [&](int len, lng) { res = len; return true; });
        return res;}

    template<typename Out> friend void debugView(const BasicTrieLite &t, Out &out) {
        vector<tuple<int, int, string>> stack{{0, 0, "root"}};
        while (!stack.empty()) {
            auto [u, depth, label] = stack.back();
            stack.pop_back();
            out.node(depth, label, pair{t.nodes[u].terminal, t.nodes[u].pass});
            for (int x = 255; x >= 0; --x) {
                if (int v = t.step(u, char(x)); v > 0) { stack.emplace_back(v, depth + 1, string(1, char(x))); }}}}
};
using TrieLite = BasicTrieLite<>;
template<int S = 26, unsigned char BASE = 'a'> using TrieDenseLite = BasicTrieLite<S, BASE>;
