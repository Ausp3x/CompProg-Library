#pragma once
#include "../01-Core/01-template.hpp"

namespace trie_detail {
    // R: {c, child by byte c} for each child in next, ascending
    template<int BASE, typename Next> vector<pair<char, int>> children(const Next &next) {
        vector<pair<char, int>> res;
        if constexpr (requires { next.find(0); }) {
            for (auto [x, v] : next) { res.emplace_back(char(x), v); }}
        else {
            for (int x = 0; x < int(next.size()); ++x) {
                if (next[x]) { res.emplace_back(char(x + BASE), next[x]); }}}
        return res;}
} // namespace trie_detail

// S: O(1); U: O(L * log(A + 1)) amortized, O(L * S) for S > 0; Q: O(L * log(A + 1)), O(L) for S > 0; M: O(P * (S + 1))
// D: S = 0 any byte, S > 0 bytes in [BASE, BASE + S), P = the most nodes held, A <= 256 = the most children of a node
template<int S = 0, unsigned char BASE = 0> struct BasicTrie {
    static_assert(S >= 0 && BASE + S <= 256 && (S || !BASE));
    using Next = std::conditional_t<S == 0, map<unsigned char, int>, array<int, S>>;
    struct Node {
        // next[c - BASE] = the child by byte c, 0 or no entry without one
        Next next{};
        // terminal = the copies of the word that ends here; pass = the copies with it as a prefix
        lng terminal = 0, pass = 0;

        friend ostream &operator<<(ostream &os, const Node &u) {
            for (auto [c, v] : trie_detail::children<BASE>(u.next)) { os << c << ' ' << v << ' '; }
            return os << u.terminal << ' ' << u.pass;}
        template<typename Out> friend void debugView(const Node &u, Out &out) {
            out("next", trie_detail::children<BASE>(u.next)); out("terminal", u.terminal); out("pass", u.pass);}
    };
    vector<Node> nodes{Node{}};
    // free = the erased nodes, reused first
    vector<int> free;

    // T: O(P); M: O(1)
    // E: no words, capacity kept
    void clear() { nodes.clear(); nodes.emplace_back(); free.clear(); }
    lng size() const { return nodes[0].pass; }
    bool empty() const { return !size(); }

    // R: a node without words or children
    int newNode() {
        if (!free.empty()) {
            int u = free.back();
            free.pop_back();
            return u;}
        assert(nodes.size() < INT_MAX);
        nodes.emplace_back();
        return int(nodes.size()) - 1;}
    // R: the child of u by byte c; N: -1
    int step(int u, char c) const {
        int x = uint8_t(c) - BASE;
        if constexpr (S == 0) {
            auto it = nodes[u].next.find(uint8_t(x));
            return it == nodes[u].next.end() ? -1 : it->second;}
        else { return 0 <= x && x < S && nodes[u].next[x] ? nodes[u].next[x] : -1; }}
    // R: the node of s, 0 for the empty word; N: -1
    int findNode(string_view s) const {
        assert(s.size() < INT_MAX);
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
        bool ok = s.size() < INT_MAX && k > 0 && size() <= std::numeric_limits<lng>::max() - k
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
    // T: O(L * log(A + 1)), O(L) for S > 0; M: O(L)
    // D: k > 0; E: k copies fewer of s; N: false when s has fewer, nothing changed
    bool erase(string_view s, lng k = 1) {
        assert(k > 0);
        if (k <= 0) { return false; } // guard
        int u = findNode(s);
        if (u < 0 || nodes[u].terminal < k) { return false; }
        nodes[u].terminal -= k;
        vector<int> path{0};
        for (char c : s) { path.push_back(step(path.back(), c)); }
        for (int v : path) { nodes[v].pass -= k; }
        for (int i = int(s.size()); i && !nodes[path[i]].pass; --i) {
            if constexpr (S == 0) { nodes[path[i - 1]].next.erase(uint8_t(s[i - 1])); }
            else { nodes[path[i - 1]].next[uint8_t(s[i - 1]) - BASE] = 0; }
            free.push_back(path[i]);}
        return true;}

    // T: O(L * log(A + 1) + V), O(L + V * S) for S > 0; M: O(L + h)
    // D: V nodes of depth h visited; R: false if visit stopped it; E: visit(word, copies) in byte order until it is false
    template<typename F> bool forEach(string_view prefix, F &&visit) const {
        int u = findNode(prefix);
        if (u < 0) { return true; }
        string word(prefix);
        if (nodes[u].terminal && !visit(string_view(word), nodes[u].terminal)) { return false; }
        using Cursor = std::conditional_t<S == 0, typename Next::const_iterator, int>;
        auto first = [&](int v) -> Cursor {
            if constexpr (S == 0) { return nodes[v].next.begin(); }
            else { return 0; }};
        vector<pair<int, Cursor>> stack{{u, first(u)}};
        while (!stack.empty()) {
            auto &[w, it] = stack.back();
            int x = -1, v = -1;
            if constexpr (S == 0) {
                if (it != nodes[w].next.end()) { x = it->first; v = it->second; ++it; }}
            else {
                while (it < S && !nodes[w].next[it]) { ++it; }
                if (it < S) { x = it; v = nodes[w].next[it++]; }}
            if (v < 0) {
                stack.pop_back();
                if (!stack.empty()) { word.pop_back(); }
                continue;}
            word.push_back(char(x + BASE));
            if (nodes[v].terminal && !visit(string_view(word), nodes[v].terminal)) { return false; }
            stack.push_back({v, first(v)});}
        return true;}
    // T: O(P), O(P * S) for S > 0; M: O(h)
    // D: h = the length of the longest word; R: as forEach of the empty prefix
    template<typename F> bool forEach(F &&visit) const { return forEach({}, std::forward<F>(visit)); }
    // R: false if visit stopped it; E: visit(length, copies) for each word that is a prefix of q, until it is false
    template<typename F> bool forEachPrefixOf(string_view q, F &&visit) const {
        assert(q.size() < INT_MAX);
        for (int i = 0, u = 0;; ++i) {
            if (nodes[u].terminal && !visit(i, nodes[u].terminal)) { return false; }
            if (i == int(q.size()) || (u = step(u, q[i])) < 0) { return true; }}}
    // R: the length of the longest word that is a prefix of q; N: -1
    int longestPrefix(string_view q) const {
        int res = -1;
        forEachPrefixOf(q, [&](int len, lng) { res = len; return true; });
        return res;}

    friend ostream &operator<<(ostream &os, const BasicTrie &t) {
        const char *gap = "";
        t.forEach([&](string_view word, lng copies) { os << gap << word << ' ' << copies; gap = "\n"; return true; });
        return os;}
    template<typename Out> friend void debugView(const BasicTrie &t, Out &out) {
        vector<tuple<int, int, string>> stack{{0, 0, "root"}};
        while (!stack.empty()) {
            auto [u, depth, label] = stack.back();
            stack.pop_back();
            out.node(depth, label, pair{t.nodes[u].terminal, t.nodes[u].pass});
            auto next = trie_detail::children<BASE>(t.nodes[u].next);
            for (int i = int(next.size()) - 1; i >= 0; --i) { stack.emplace_back(next[i].second, depth + 1, string(1, next[i].first)); }}}
};
using Trie = BasicTrie<>;
template<int S = 26, unsigned char BASE = 'a'> using TrieDense = BasicTrie<S, BASE>;
