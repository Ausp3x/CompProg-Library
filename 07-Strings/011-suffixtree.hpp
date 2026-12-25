#pragma once
#include "../01-Core/01-template.hpp"
#include "../02-Data Structures/000-monoids.hpp"
#include "../02-Data Structures/001-dsu.hpp"
#include "../02-Data Structures/004-sparsetable.hpp"
#include "007-suffixarray.hpp"

// S: O(n * log(n + 1)), O(n) for bytes or a moved SuffixArray; U: NA; Q: O(1); M: O(n), O(n * log(n + 1)) for its rmq
// D: n < 2^30, a string is T = int with its bytes unsigned
template<typename T = int> requires std::is_integral_v<T>
struct SuffixTree {
    struct Node {
        // l = the first rank in index.sa of the suffixes below; r = past the last; depth = the length of the string
        int l, r, depth;
        // parent = -1 at the root; end = past the last node of the subtree, ids in lexicographic pre-order
        int parent, end;

        friend ostream &operator<<(ostream &os, const Node &u) {
            return os << u.l << ' ' << u.r << ' ' << u.depth << ' ' << u.parent << ' ' << u.end;}
        template<typename Out> friend void debugView(const Node &u, Out &out) {
            out("l", u.l); out("r", u.r); out("depth", u.depth); out("parent", u.parent); out("end", u.end);}
    };
    SuffixArray<T> index;
    vector<Node> nodes;
    // start[v] = where the children of v start in kids, by first symbol, up to start[v + 1]; leaf[i] = the node of suffix i
    vector<int> start, kids, leaf;
    // jump[v] = a skew-binary jump pointer; link[v] = the suffix link, -1 at the root
    vector<int> jump, link;
    // split[k] = the deepest node with ranks k, k + 1; window[k] = bit t for a strict suffix minimum of split at k - t
    vector<int> split;
    vector<uint> window;
    // blocks = the range minima over the least split of each 32
    SparseTable<Min<int>> blocks;

    SuffixTree() : SuffixTree(SuffixArray<T>()) {}
    explicit SuffixTree(SuffixArray<T> sa) { build(std::move(sa)); }
    explicit SuffixTree(vector<T> s) : SuffixTree(SuffixArray<T>(std::move(s), false)) {}
    explicit SuffixTree(string_view s) requires std::is_same_v<T, int> : SuffixTree(SuffixArray<int>(s, false)) {}

    // T: O(n); M: O(n)
    // D: from.size() < 2^30; E: the tree of from
    void build(SuffixArray<T> from) {
        index = std::move(from);
        int n = index.size();
        assert(n < (1 << 30));
        const vector<int> &sa = index.sa, &lcp = index.lcp;
        vector<Node> raw{{0, n, 0, -1, 0}};
        vector<int> st{0};
        leaf.assign(n, 0);
        split.assign(max(n - 1, 0), 0);
        for (int k = 0; k < n; ++k) {
            int d = n - sa[k], h = k + 1 < n ? lcp[k] : 0, last = -1;
            if (d > h) {
                last = int(raw.size());
                leaf[sa[k]] = last;
                raw.push_back({k, k + 1, d, -1, 0});}
            while (raw[st.back()].depth > h) {
                int v = st.back();
                st.pop_back();
                raw[v].r = k + 1;
                raw[last].parent = v;
                last = v;}
            if (raw[st.back()].depth < h) {
                int v = int(raw.size());
                raw.push_back({last < 0 ? k : raw[last].l, 0, h, -1, 0});
                if (last < 0) { leaf[sa[k]] = v; }
                else { raw[last].parent = v; }
                st.push_back(v);}
            else { raw[last].parent = st.back(); }
            if (k + 1 < n) { split[k] = st.back(); }}
        int cnt = int(raw.size());
        vector<int> id(cnt), pos(n + 1);
        pos[0] = 1;
        for (int v = 1; v < cnt; ++v) { ++pos[raw[v].l + 1]; }
        for (int l = 1; l <= n; ++l) { pos[l] += pos[l - 1]; }
        for (int v = cnt - 1; v > 0; --v) { id[v] = pos[raw[v].l]++; }
        nodes.resize(cnt);
        for (int v = 0; v < cnt; ++v) {
            nodes[id[v]] = raw[v];
            if (v) { nodes[id[v]].parent = id[raw[v].parent]; }}
        for (int &u : leaf) { u = id[u]; }
        for (int &u : split) { u = id[u]; }
        start.assign(cnt + 1, 0);
        kids.resize(cnt - 1);
        for (int v = 1; v < cnt; ++v) { ++start[nodes[v].parent]; }
        for (int v = 1; v <= cnt; ++v) { start[v] += start[v - 1]; }
        for (int v = cnt - 1; v > 0; --v) { kids[--start[nodes[v].parent]] = v; }
        for (int v = cnt - 1; v >= 0; --v) { nodes[v].end = start[v] == start[v + 1] ? v + 1 : nodes[kids[start[v + 1] - 1]].end; }
        jump.assign(cnt, 0);
        vector<int> level(cnt);
        for (int v = 1; v < cnt; ++v) {
            int p = nodes[v].parent, j = jump[p];
            level[v] = level[p] + 1;
            jump[v] = level[p] - level[j] == level[j] - level[jump[j]] ? jump[j] : p;}
        int m = int(split.size());
        window.assign(m, 0);
        vector<int> mins((m + 31) / 32, INT_MAX);
        for (int k = 0; k < m; ++k) {
            uint mask = k ? window[k - 1] << 1 : 0;
            while (mask && split[k - std::countr_zero(mask)] >= split[k]) { mask &= mask - 1; }
            window[k] = mask | 1;
            mins[k / 32] = min(mins[k / 32], split[k]);}
        blocks = SparseTable<Min<int>>(std::move(mins));
        link.assign(cnt, -1);
        for (int v = 1; v < cnt; ++v) {
            const Node &x = nodes[v];
            link[v] = x.depth == 1 ? 0 : lca(leaf[sa[x.l] + 1], leaf[sa[x.r - 1] + 1]);}}

    int root() const { return 0; }
    int depth(int v) const {
        assert(0 <= v && v < int(nodes.size()));
        return nodes[v].depth;}
    // R: the children of v by first symbol, valid while the tree is
    std::span<const int> children(int v) const {
        assert(0 <= v && v < int(nodes.size()));
        return {kids.data() + start[v], kids.data() + start[v + 1]};}
    // T: O(log(S + 1)); M: O(1)
    // D: S = the children of v; R: the child whose edge starts with c; N: -1
    int child(int v, T c) const {
        assert(0 <= v && v < int(nodes.size()));
        int d = nodes[v].depth;
        auto at = [&](int u) { return index.text[index.sa[nodes[u].l] + d]; };
        auto it = lower_bound(kids.begin() + start[v], kids.begin() + start[v + 1], c, [&](int u, T x) { return at(u) < x; });
        return it != kids.begin() + start[v + 1] && at(*it) == c ? *it : -1;}
    // D: v no root; R: {l, r}, index.text[l, r) = the label of the edge into v
    pair<int, int> edgeLabel(int v) const {
        assert(0 < v && v < int(nodes.size()));
        int i = index.sa[nodes[v].l];
        return {i + nodes[nodes[v].parent].depth, i + nodes[v].depth};}
    // R: the i with leaf[i] = v; N: -1
    int leafSuffix(int v) const {
        assert(0 <= v && v < int(nodes.size()));
        if (!v) { return -1; }
        int i = index.sa[nodes[v].l];
        return leaf[i] == v ? i : -1;}

    // T: as child; M: O(1)
    // D: at = {v, k} the string of length k down to v, {0, 0} the root; R: at after c; N: {-1, 0}
    pair<int, int> step(pair<int, int> at, T c) const {
        auto [v, k] = at;
        assert(0 <= v && v < int(nodes.size()) && k <= nodes[v].depth && (v ? k > nodes[nodes[v].parent].depth : !k));
        if (k < nodes[v].depth) { return index.text[index.sa[nodes[v].l] + k] == c ? pair{v, k + 1} : pair{-1, 0}; }
        int u = child(v, c);
        return u < 0 ? pair{-1, 0} : pair{u, k + 1};}
    // T: O(m * log(S + 1)); M: O(1)
    // D: m = p.size() < INT_MAX, S = the most children of a node; R: {v, k} of the longest prefix of p in the tree
    pair<int, int> locate(const vector<T> &p) const {
        assert(p.size() < INT_MAX);
        pair<int, int> at{0, 0};
        for (T c : p) {
            auto nx = step(at, c);
            if (nx.first < 0) { break; }
            at = nx;}
        return at;}
    // T: as locate; M: O(m)
    pair<int, int> locate(string_view p) const requires std::is_same_v<T, int> {
        vector<int> q(p.begin(), p.end());
        for (int &c : q) { c = uint8_t(c); }
        return locate(q);}
    // T: as locate; M: O(1)
    bool isSubstring(const vector<T> &p) const { return locate(p).second == int(p.size()); }
    // T: as locate; M: O(m)
    bool isSubstring(string_view p) const requires std::is_same_v<T, int> { return locate(p).second == int(p.size()); }
    // T: O(out * log(out + 1)); M: O(out)
    // R: the starts of the string of v, ascending
    vector<int> occurrences(int v) const {
        assert(0 <= v && v < int(nodes.size()));
        vector<int> res(index.sa.begin() + nodes[v].l, index.sa.begin() + nodes[v].r);
        sort(res.begin(), res.end());
        return res;}
    int lca(int u, int v) const {
        assert(0 <= u && u < int(nodes.size()) && 0 <= v && v < int(nodes.size()));
        if (u > v) { swap(u, v); }
        if (v < nodes[u].end) { return u; }
        int l = nodes[u].l, r = nodes[v].l;
        auto near = [&](int e, int len) { return split[e + 1 - std::bit_width(window[e] & (~0u >> (32 - len)))]; };
        if (r - l <= 32) { return near(r - 1, r - l); }
        int bl = l / 32 + 1, br = (r - 1) / 32, res = min(near(l + 31, 32), near(r - 1, 32));
        return bl < br ? min(res, blocks.prod(bl, br)) : res;}
    // T: O(log(n + 1)); M: O(1)
    // D: len in [0, depth(v)]; R: the topmost node on the path to v with depth >= len
    int weightedAncestor(int v, int len) const {
        assert(0 <= v && v < int(nodes.size()) && 0 <= len && len <= nodes[v].depth);
        while (v && nodes[nodes[v].parent].depth >= len) { v = nodes[jump[v]].depth >= len ? jump[v] : nodes[v].parent; }
        return v;}
    // T: O((n + q) * alpha(n)); M: O(n + q)
    // D: alpha = the inverse Ackermann function, q queries {v, len}; R: res[i] = weightedAncestor(v, len) of queries[i]
    vector<int> weightedAncestors(const vector<pair<int, int>> &queries) const {
        assert(queries.size() <= size_t(INT_MAX) - nodes.size());
        int cnt = int(nodes.size()), q = int(queries.size()), n = index.size();
        vector<int> head(n + 1, -1), chain(cnt + q), top(cnt), res(q);
        for (int i = 0; i < q; ++i) {
            auto [v, len] = queries[i];
            assert(0 <= v && v < cnt && 0 <= len && len <= nodes[v].depth);
            int d = std::clamp(len, 0, n); // guard
            chain[cnt + i] = head[d];
            head[d] = cnt + i;}
        for (int v = 1; v < cnt; ++v) {
            int d = nodes[nodes[v].parent].depth;
            chain[v] = head[d];
            head[d] = v;}
        iota(top.begin(), top.end(), 0);
        DSU dsu(cnt);
        for (int d = n; d >= 0; --d) {
            for (int e = head[d]; e >= 0; e = chain[e]) {
                if (e < cnt) {
                    int p = nodes[e].parent;
                    dsu.uniteSets(e, p);
                    top[dsu.findSet(p)] = p;}
                else { res[e - cnt] = top[dsu.findSet(queries[e - cnt].first)]; }}}
        return res;}
    // D: v no root; R: the node of the string of v without its first symbol
    int suffixLink(int v) const {
        assert(0 < v && v < int(nodes.size()));
        return link[v];}

    // T: O(n); M: O(n)
    // R: the nodes, ascending, of the repeats that every one-symbol extension makes rarer
    vector<int> maximalRepeats() const {
        int n = index.size();
        const vector<int> &sa = index.sa;
        const vector<T> &s = index.text;
        vector<int> diverse(n);
        for (int k = 0; k + 1 < n; ++k) {
            diverse[k + 1] = diverse[k] + (!sa[k] || !sa[k + 1] || s[sa[k] - 1] != s[sa[k + 1] - 1]);}
        vector<int> res;
        for (int v = 1; v < int(nodes.size()); ++v) {
            if (diverse[nodes[v].r - 1] > diverse[nodes[v].l]) { res.push_back(v); }}
        return res;}
    // T: O(n); M: O(n)
    // R: the nodes, ascending, of the repeats without a one-symbol extension that repeats
    vector<int> supermaximalRepeats() const {
        int n = index.size();
        const vector<int> &sa = index.sa, &rank = index.rank, &lcp = index.lcp;
        vector<int> res;
        for (int v = 1; v < int(nodes.size()); ++v) {
            bool ok = nodes[v].r - nodes[v].l >= 2;
            for (int u : children(v)) { ok = ok && nodes[u].r - nodes[u].l == 1; }
            for (int k = nodes[v].l; ok && k < nodes[v].r; ++k) {
                int x = sa[k] ? rank[sa[k] - 1] : -1;
                ok = x < 0 || max(x ? lcp[x - 1] : 0, x + 1 < n ? lcp[x] : 0) <= nodes[v].depth;}
            if (ok) { res.push_back(v); }}
        return res;}
    // T: O(n); M: O(1)
    // R: the number of distinct nonempty substrings
    lng distinctSubstrings() const {
        lng res = 0;
        for (int v = 1; v < int(nodes.size()); ++v) { res += nodes[v].depth - nodes[nodes[v].parent].depth; }
        return res;}

    friend ostream &operator<<(ostream &os, const SuffixTree &t) {
        for (int v = 0; v < int(t.nodes.size()); ++v) { os << (v ? "\n" : "") << t.nodes[v]; }
        return os;}
    template<typename Out> friend void debugView(const SuffixTree &t, Out &out) {
        vector<int> level(t.nodes.size());
        for (int v = 0; v < int(t.nodes.size()); ++v) {
            if (v) { level[v] = level[t.nodes[v].parent] + 1; }
            out.node(level[v], std::to_string(v), t.nodes[v]);}}
};
SuffixTree(string_view) -> SuffixTree<int>;
SuffixTree(const string &) -> SuffixTree<int>;
SuffixTree(const char *) -> SuffixTree<int>;
