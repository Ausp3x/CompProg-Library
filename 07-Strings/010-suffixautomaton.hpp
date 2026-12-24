#pragma once
#include "../01-Core/01-template.hpp"

// S: O(n * A); U: O(A) amortized; Q: O(m * log(A)), O(m) for S > 0; M: O(n * A), O(n) for S = 0
// D: n < 2^30 bytes, S = 0 any byte, S > 0 bytes in [BASE, BASE + S), m = the bytes of a pattern
template<int S = 0, unsigned char BASE = 0> struct BasicSuffixAutomaton {
    static_assert(S >= 0 && BASE + S <= 256 && (S || !BASE));
    // A = the alphabet size
    static constexpr int A = S ? S : 256;
    using Next = std::conditional_t<S == 0, map<unsigned char, int>, array<int, S>>;
    struct Node {
        // len = the longest string of the state; link = the suffix link, -1 at the root; end = the end of its first occurrence
        int len = 0, link = -1, end = -1;
        // next[c - BASE] = the state by byte c, 0 or no entry without one
        Next next{};

        friend ostream &operator<<(ostream &os, const Node &u) {
            os << u.len << ' ' << u.link << ' ' << u.end;
            if constexpr (S == 0) {
                for (auto [c, v] : u.next) { os << ' ' << char(c) << ' ' << v; }}
            else {
                for (int x = 0; x < S; ++x) {
                    if (u.next[x]) { os << ' ' << char(x + BASE) << ' ' << u.next[x]; }}}
            return os;}
        template<typename Out> friend void debugView(const Node &u, Out &out) {
            Next a = u.next;
            map<char, int> next;
            for (int x = 0; x < A; ++x) { if (a[uint8_t(x)]) { next[char(x + BASE)] = a[uint8_t(x)]; } }
            out("len", u.len); out("link", u.link); out("end", u.end); out("next", next);}
    };
    vector<Node> nodes{Node{}};
    int last = 0;
    // distinct = the number of distinct nonempty substrings; total = the sum of their lengths
    lng distinct = 0;
    lll total = 0;
    // order = the states by len; cnt[v] = the occurrences of v's strings; last_end[v] = the end of their last one
    vector<int> order, cnt, last_end;
    // child_start[v] = where the states with link v start in child, up to child_start[v + 1]
    vector<int> child_start, child;
    // paths[v] = the strings read from v, the empty one included; weighted[v] = the occurrences of all of them behind v
    vector<lng> paths, weighted;
    // built = whether build() ran after the last extend
    bool built = false;

    BasicSuffixAutomaton() = default;
    explicit BasicSuffixAutomaton(string_view s) { build(s); }
    int size() const { return nodes[last].len; }
    // R: the state after u by the symbol BASE + x; N: -1
    int step(int u, int x) const {
        if constexpr (S == 0) {
            auto it = 0 <= x && x < A ? nodes[u].next.find(uint8_t(x)) : nodes[u].next.end();
            return it == nodes[u].next.end() ? -1 : it->second;}
        else { return 0 <= x && x < S && nodes[u].next[x] ? nodes[u].next[x] : -1; }}
    // R: the state after u by byte c; N: -1
    int step(int u, char c) const { return step(u, uint8_t(c) - BASE); }

    // D: n < 2^30 - 1, c in the alphabet; E: c at the end of the text, built = false
    void extend(char c) {
        int x = uint8_t(c) - BASE, cur = int(nodes.size()), p = last;
        assert(0 <= x && x < A && size() < (1 << 30) - 1);
        if (x < 0 || x >= A) { return; } // guard
        nodes.push_back({nodes[last].len + 1, 0, nodes[last].len, {}});
        for (; p != -1 && step(p, x) < 0; p = nodes[p].link) { nodes[p].next[uint8_t(x)] = cur; }
        if (p != -1) {
            int q = step(p, x);
            if (nodes[p].len + 1 == nodes[q].len) { nodes[cur].link = q; }
            else {
                int clone = int(nodes.size());
                nodes.push_back(nodes[q]);
                nodes[clone].len = nodes[p].len + 1;
                for (; p != -1 && step(p, x) == q; p = nodes[p].link) { nodes[p].next[uint8_t(x)] = clone; }
                nodes[q].link = nodes[cur].link = clone;}}
        last = cur;
        lll lo = nodes[nodes[cur].link].len, hi = nodes[cur].len;
        distinct += lng(hi - lo);
        total += (lo + 1 + hi) * (hi - lo) / 2;
        built = false;}
    // T: O(n * A), O(n) for S = 0; M: O(n)
    // E: order, cnt, last_end, child, paths and weighted of the text, built = true
    void build() {
        int states = int(nodes.size()), n = size();
        vector<int> bucket(n + 2);
        for (auto &v : nodes) { ++bucket[v.len + 1]; }
        for (int i = 0; i <= n; ++i) { bucket[i + 1] += bucket[i]; }
        order.assign(states, 0);
        for (int v = 0; v < states; ++v) { order[bucket[nodes[v].len]++] = v; }
        cnt.assign(states, 0);
        last_end.assign(states, -1);
        child_start.assign(states + 1, 0);
        for (int v = 1; v < states; ++v) {
            cnt[v] = nodes[v].end + 1 == nodes[v].len;
            last_end[v] = nodes[v].end;
            ++child_start[nodes[v].link + 1];}
        for (int v = 0; v < states; ++v) { child_start[v + 1] += child_start[v]; }
        child.assign(max(states - 1, 0), 0);
        vector<int> at(child_start.begin(), child_start.end() - 1);
        for (int v = 1; v < states; ++v) { child[at[nodes[v].link]++] = v; }
        paths.assign(states, 1);
        weighted.assign(states, 0);
        for (int k = states - 1; k >= 0; --k) {
            int v = order[k];
            if (v) {
                cnt[nodes[v].link] += cnt[v];
                last_end[nodes[v].link] = max(last_end[nodes[v].link], last_end[v]);
                weighted[v] = cnt[v];}
            for (auto &e : nodes[v].next) {
                if (int u = target(e); u > 0) { paths[v] += paths[u]; weighted[v] += weighted[u]; }}}
        cnt[0] = n + 1;
        built = true;}
    // T: O(n * A); M: O(n)
    // D: n = s.size() < 2^30; E: the automaton of s, built
    void build(string_view s) {
        assert(s.size() < (1 << 30));
        *this = BasicSuffixAutomaton();
        nodes.reserve(2 * s.size() + 1);
        for (char c : s) { extend(c); }
        build();}

    // R: the state of p, 0 for the empty string; N: -1
    int findNode(string_view p) const {
        int u = 0;
        for (char c : p) {
            if ((u = step(u, c)) < 0) { return -1; }}
        return u;}
    bool isSubstring(string_view p) const { return findNode(p) >= 0; }
    // D: built; R: the occurrences of p, n + 1 for the empty string
    int occurrenceCount(string_view p) const { assert(built); int u = findNode(p); return u < 0 ? 0 : cnt[u]; }
    // R: the first start of p; N: -1
    int firstOccurrence(string_view p) const { int u = findNode(p); return u < 0 ? -1 : nodes[u].end - int(p.size()) + 1; }
    // D: built; R: the last start of p; N: -1
    int lastOccurrence(string_view p) const { assert(built); int u = findNode(p); return u < 0 ? -1 : last_end[u] - int(p.size()) + 1; }
    // T: O(m * log(A) + out * log(out + 1)); M: O(out)
    // D: built; R: the starts of p, ascending, 0, ..., n for the empty string
    vector<int> occurrences(string_view p) const {
        assert(built);
        if (!built) { return {}; } // guard
        int u = findNode(p), m = int(p.size());
        vector<int> res, stack;
        if (u >= 0) { stack.push_back(u); }
        while (!stack.empty()) {
            int v = stack.back();
            stack.pop_back();
            if (v && nodes[v].end + 1 == nodes[v].len) { res.push_back(nodes[v].end - m + 1); }
            for (int k = child_start[v]; k < child_start[v + 1]; ++k) { stack.push_back(child[k]); }}
        if (u == 0) { res.push_back(0); }
        sort(res.begin(), res.end());
        return res;}
    // D: built; R: the occurrences of the strings of state v
    int endposSize(int v) const { assert(built); return cnt[v]; }
    // R: the length of the shortest string of state v
    int minimalLength(int v) const { return v ? nodes[nodes[v].link].len + 1 : 0; }
    lng distinctSubstrings() const { return distinct; }
    // R: the sum of the lengths of the distinct nonempty substrings
    lll totalSubstringLength() const { return total; }

    // T: O(L * A); M: O(1)
    // D: built, L = the length of the answer; R: {start, length} of the k-th least distinct substring from 0; N: {-1, 0}
    pair<int, int> kthSubstringDistinct(lng k) const { return kth(k, false); }
    // T: O(L * A); M: O(1)
    // D: built, L = the length of the answer; R: as kthSubstringDistinct, each occurrence counted; N: {-1, 0}
    pair<int, int> kthSubstring(lng k) const { return kth(k, true); }
    // T: O(out * A); M: O(n)
    // D: out = the calls; R: false if visit stopped it; E: visit(word, state) by distinct substring, until it is false
    template<typename F> bool lexicographicWalk(F &&visit) const {
        string word;
        vector<pair<int, int>> stack{{0, 0}};
        while (!stack.empty()) {
            auto &[u, x] = stack.back();
            auto [y, v] = firstFrom(u, x);
            x = y + 1;
            if (v < 0) {
                stack.pop_back();
                if (!word.empty()) { word.pop_back(); }
                continue;}
            word.push_back(char(y + BASE));
            if (!visit(string_view(word), v)) { return false; }
            stack.push_back({v, 0});}
        return true;}
    // T: O(m * log(A)); M: O(m)
    // D: m = t.size(); R: res[j] = the length of the longest substring of the text that ends t[0, j + 1)
    vector<int> matchingStatistics(string_view t) const {
        vector<int> res(t.size());
        int u = 0, len = 0;
        for (int j = 0; j < int(t.size()); ++j) {
            while (u && step(u, t[j]) < 0) { u = nodes[u].link; len = nodes[u].len; }
            if (int v = step(u, t[j]); v >= 0) { u = v; ++len; }
            res[j] = len;}
        return res;}
    // T: O(m * log(A)); M: O(1)
    // D: m = t.size(); R: {first start in the text, start in t, length} of the longest, leftmost in t; N: {0, 0, 0}
    tuple<int, int, int> longestCommonSubstring(string_view t) const {
        int u = 0, len = 0, best = 0, at = 0, state = 0;
        for (int j = 0; j < int(t.size()); ++j) {
            while (u && step(u, t[j]) < 0) { u = nodes[u].link; len = nodes[u].len; }
            if (int v = step(u, t[j]); v >= 0) { u = v; ++len; }
            if (len > best) { best = len; at = j - len + 1; state = u; }}
        if (!best) { return {0, 0, 0}; }
        return {nodes[state].end - best + 1, at, best};}
    // T: O(m * log(m + A)); M: O(m)
    // D: built, m = t.size() < 2^30; R: the occurrences of the distinct rotations of t, n + 1 for the empty string
    lng cyclicShiftOccurrences(string_view t) const {
        assert(built && t.size() < (1u << 30));
        int m = int(t.size()), u = 0, len = 0;
        if (!m) { return cnt[0]; }
        vector<int> hit;
        for (int j = 0; j < 2 * m - 1; ++j) {
            char c = t[j % m];
            while (u && step(u, c) < 0) { u = nodes[u].link; len = nodes[u].len; }
            if (int v = step(u, c); v >= 0) { u = v; ++len; }
            if (len >= m) {
                while (nodes[nodes[u].link].len >= m) { u = nodes[u].link; }
                len = m;
                hit.push_back(u);}}
        sort(hit.begin(), hit.end());
        hit.erase(unique(hit.begin(), hit.end()), hit.end());
        lng res = 0;
        for (int v : hit) { res += cnt[v]; }
        return res;}
    // T: O(n * A); M: O(n)
    // D: built; R: the shortest string over the alphabet that is no substring, the least of them
    string shortestAbsentString() const {
        assert(built);
        int states = int(nodes.size());
        vector<int> d(states);
        auto best = [&](int u) {
            pair<int, int> res{INT_MAX, 0};
            for (int y = 0; y < A; ++y) {
                auto [x, v] = firstFrom(u, y);
                if (x != y) { return pair<int, int>{1, y}; }
                res = min(res, {d[v] + 1, y});}
            return res;};
        for (int k = states - 1; k >= 0; --k) { d[order[k]] = best(order[k]).first; }
        string res;
        for (int u = 0;;) {
            auto [len, x] = best(u);
            res.push_back(char(x + BASE));
            if (len == 1) { return res; }
            u = step(u, x);}}
    // T: O(n); M: O(n)
    // R: res[v] = the states with link v, ascending
    vector<vector<int>> suffixLinkTree() const {
        vector<vector<int>> res(nodes.size());
        for (int v = 1; v < int(nodes.size()); ++v) { res[nodes[v].link].push_back(v); }
        return res;}

    friend ostream &operator<<(ostream &os, const BasicSuffixAutomaton &a) {
        for (int v = 0; v < int(a.nodes.size()); ++v) { os << (v ? "\n" : "") << a.nodes[v]; }
        return os;}
    template<typename Out> friend void debugView(const BasicSuffixAutomaton &a, Out &out) {
        int n = int(a.nodes.size());
        if constexpr (requires { out.edge(0, 0); }) {
            for (int v = 0; v < n; ++v) { out.node(0, std::to_string(v) + " len", a.nodes[v].len); }
            for (int v = 0; v < n; ++v) {
                if (v) { out.edge(v, a.nodes[v].link); }
                for (int x = 0; x < A; ++x) {
                    if (int u = a.step(v, x); u >= 0) { out.edge(v, u, char(x + BASE)); }}}}
        else {
            out("nodes", a.nodes); out("last", a.last); out("built", a.built);
            if (a.built) { out("cnt", a.cnt); out("last_end", a.last_end); }}}

protected:
    static int target(const auto &e) {
        if constexpr (S == 0) { return e.second; }
        else { return e; }}
    // R: {y, state} of the least transition y >= x of u; N: {A, -1}
    pair<int, int> firstFrom(int u, int x) const {
        if constexpr (S == 0) {
            auto it = x < A ? nodes[u].next.lower_bound(uint8_t(x)) : nodes[u].next.end();
            return it == nodes[u].next.end() ? pair<int, int>{A, -1} : pair<int, int>{it->first, it->second};}
        else {
            for (; x < A && !nodes[u].next[x]; ++x) {}
            return {x, x < A ? nodes[u].next[x] : -1};}}
    pair<int, int> kth(lng k, bool multi) const {
        assert(built);
        const vector<lng> &w = multi ? weighted : paths;
        if (!built || k < 0 || k >= w[0] - !multi) { return {-1, 0}; } // guard
        for (int u = 0, len = 1;; ++len) {
            for (auto e = firstFrom(u, 0); e.second >= 0; e = firstFrom(u, e.first + 1)) {
                int v = e.second;
                if (k >= w[v]) { k -= w[v]; continue; }
                lng own = multi ? cnt[v] : 1;
                if (k < own) { return {nodes[v].end - len + 1, len}; }
                k -= own;
                u = v;
                break;}}}
};
using SuffixAutomaton = BasicSuffixAutomaton<>;
template<int S = 26, unsigned char BASE = 'a'> using SuffixAutomatonDense = BasicSuffixAutomaton<S, BASE>;

// T: O(n * log(A)); M: O(n)
// D: n = s.size() < 2^30, A = 256; R: res[i] = the number of distinct nonempty substrings of s[0, i), i in [0, n]
inline vector<lng> distinctSubstringsOnline(string_view s) {
    SuffixAutomaton sam;
    vector<lng> res{0};
    for (char c : s) { sam.extend(c); res.push_back(sam.distinctSubstrings()); }
    return res;}
