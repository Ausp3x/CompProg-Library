#pragma once
#include "../01-Core/01-template.hpp"

// S: O(n * log(A)); U: NA; Q: O(log(A)); M: O(n)
// D: S = string or a vector of integers, n = its size < 2^30, char as unsigned, A = the number of distinct symbols
template<typename S> struct SuffixTreeLite {
    using V = typename S::value_type;
    using C = std::conditional_t<std::is_same_v<V, char>, unsigned char, V>;
    struct Node {
        // l = the first rank in sa of the suffixes below; r = past the last; depth = the length of the string
        int l, r, depth;
        // parent = -1 at the root; end = past the last node of the subtree, ids in lexicographic pre-order
        int parent, end;

        template<typename Out> friend void debugView(const Node &u, Out &out) {
            out("l", u.l); out("r", u.r); out("depth", u.depth); out("parent", u.parent); out("end", u.end);}
    };
    S text;
    vector<Node> nodes;
    // kids[v][c] = the child of v whose edge starts with c
    vector<map<C, int>> kids{1};
    // sa = the starts of the nonempty suffixes, sorted; leaf[i] = the node of suffix i
    vector<int> sa, leaf;

    explicit SuffixTreeLite(const S &s) : leaf(s.size()) {
        text = s;
        int n = int(text.size()), last = 0, cnt = 1;
        vector<int> len{0}, link{-1}, at{0}, st{0}, up{-1};
        for (int i = n - 1; i >= 0; --i) {
            C c = C(text[i]);
            int cur = cnt++, p = last;
            kids.emplace_back(); len.push_back(n - i); link.push_back(0); at.push_back(i);
            for (; p >= 0 && !kids[p].contains(c); p = link[p]) { kids[p][c] = cur; }
            if (p >= 0) {
                int q = link[cur] = kids[p][c];
                if (len[p] + 1 < len[q]) {
                    int x = link[cur] = cnt++;
                    kids.push_back(kids[q]); len.push_back(len[p] + 1); link.push_back(link[q]); at.push_back(at[q]);
                    for (; p >= 0 && kids[p][c] == q; p = link[p]) { kids[p][c] = x; }
                    link[q] = x;}}
            last = cur;}
        vector<map<C, int>> next(cnt);
        for (int v = 1; v < cnt; ++v) { next[link[v]][C(text[at[v] + len[link[v]]])] = v; }
        kids.assign(cnt, {});
        while (!st.empty()) {
            int v = st.back(), u = int(nodes.size()), p = up.back();
            st.pop_back(); up.pop_back();
            nodes.push_back({int(sa.size()), 0, len[v], p, u + 1});
            if (p >= 0) { kids[p][C(text[at[v] + len[link[v]]])] = u; }
            if (v && len[v] == n - at[v]) { leaf[at[v]] = u; sa.push_back(at[v]); }
            for (auto it = next[v].rbegin(); it != next[v].rend(); ++it) { st.push_back(it->second); up.push_back(u); }}
        for (int v = cnt - 1; v >= 0; --v) {
            nodes[v].r = nodes[v].end < cnt ? nodes[nodes[v].end].l : n;
            if (v) { nodes[nodes[v].parent].end = max(nodes[nodes[v].parent].end, nodes[v].end); }}}

    // R: the child whose edge starts with c; N: -1
    int child(int v, V c) const {
        assert(0 <= v && v < int(nodes.size()));
        auto it = kids[v].find(C(c));
        return it == kids[v].end() ? -1 : it->second;}
    // D: v no root; R: {l, r}, text[l, r) = the label of the edge into v
    pair<int, int> edgeLabel(int v) const {
        assert(0 < v && v < int(nodes.size()));
        int i = sa[nodes[v].l];
        return {i + nodes[nodes[v].parent].depth, i + nodes[v].depth};}
    // T: O(m * log(A)); M: O(1)
    // D: m = p.size(); R: {v, k}, k = the length of the longest prefix of p in the tree, v = the topmost node of depth >= k
    pair<int, int> locate(const S &p) const {
        int v = 0, k = 0;
        for (V c : p) {
            int u = k < nodes[v].depth ? (text[sa[nodes[v].l] + k] == c ? v : -1) : child(v, c);
            if (u < 0) { break; }
            v = u; ++k;}
        return {v, k};}
    // T: O(m * log(A)); M: O(1)
    bool isSubstring(const S &p) const { return locate(p).second == int(p.size()); }
    // T: O(out * log(out + 1)); M: O(out)
    // R: the starts of the string of v, ascending
    vector<int> occurrences(int v) const {
        assert(0 <= v && v < int(nodes.size()));
        vector<int> res(sa.begin() + nodes[v].l, sa.begin() + nodes[v].r);
        sort(res.begin(), res.end());
        return res;}
    // T: O(n); M: O(1)
    // R: the number of distinct nonempty substrings
    lng distinctSubstrings() const {
        lng res = 0;
        for (int v = 1; v < int(nodes.size()); ++v) { res += nodes[v].depth - nodes[nodes[v].parent].depth; }
        return res;}

    template<typename Out> friend void debugView(const SuffixTreeLite &t, Out &out) {
        vector<int> level(t.nodes.size());
        for (int v = 0; v < int(t.nodes.size()); ++v) {
            if (v) { level[v] = level[t.nodes[v].parent] + 1; }
            out.node(level[v], std::to_string(v), t.nodes[v]);}}
};
