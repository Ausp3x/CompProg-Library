#pragma once
#include "../01-Core/01-template.hpp"

// D: char as unsigned; R: {codes in [0, k), ordered as the symbols of s, k}
template<typename S> pair<vector<int>, int> codesLite(const S &s) {
    using C = typename S::value_type;
    if constexpr (std::is_same_v<C, char>) { return {vector<int>((const uint8_t *)s.data(), (const uint8_t *)s.data() + s.size()), 256}; }
    vector<C> a(s.begin(), s.end());
    sort(a.begin(), a.end()); a.erase(unique(a.begin(), a.end()), a.end());
    vector<int> res;
    for (C c : s) { res.push_back(int(lower_bound(a.begin(), a.end(), c) - a.begin())); }
    return {res, int(a.size())};}
// D: n = s.size() < INT_MAX, upper < INT_MAX - 1, s[i] in [0, upper]; R: the suffix array of s
inline vector<int> saisLite(const vector<int> &s, int upper) {
    assert(s.size() < INT_MAX && upper < INT_MAX - 1 && std::ranges::all_of(s, [&](int c) { return 0 <= c && c <= upper; }));
    int n = int(s.size()), names = 0;
    if (!n) { return {}; }
    vector<int> sa(n), head(upper + 2), at, pos, id(n, -1), sorted;
    vector<char> stype(n);
    for (int c : s) { ++head[c + 1]; }
    for (int c = 0; c <= upper; ++c) { head[c + 1] += head[c]; }
    for (int i = n - 2; i >= 0; --i) { stype[i] = s[i] < s[i + 1] || (s[i] == s[i + 1] && stype[i + 1]); }
    for (int i = 1; i < n; ++i) {
        if (stype[i] && !stype[i - 1]) { id[i] = int(pos.size()); pos.push_back(i); }}
    auto induce = [&](const vector<int> &seeds) {
        fill(sa.begin(), sa.end(), -1);
        at.assign(head.begin() + 1, head.end());
        for (int k = int(seeds.size()) - 1; k >= 0; --k) { sa[--at[s[seeds[k]]]] = seeds[k]; }
        at = head; sa[at[s[n - 1]]++] = n - 1;
        for (int i = 0; i < n; ++i) {
            if (int p = sa[i] - 1; p >= 0 && !stype[p]) { sa[at[s[p]]++] = p; }}
        at.assign(head.begin() + 1, head.end());
        for (int i = n - 1; i >= 0; --i) {
            if (int p = sa[i] - 1; p >= 0 && stype[p]) { sa[--at[s[p]]] = p; }}};
    induce(pos);
    std::copy_if(sa.begin(), sa.end(), std::back_inserter(sorted), [&](int i) { return id[i] >= 0; });
    int m = int(pos.size());
    vector<int> name(m);
    auto end = [&](int i) { return id[i] + 1 < m ? pos[id[i] + 1] : n; };
    for (int k = 1; k < m; ++k) {
        int a = sorted[k - 1], b = sorted[k], ea = end(a), eb = end(b);
        bool same = ea - a == eb - b && ea < n && eb < n && std::equal(s.begin() + a, s.begin() + ea + 1, s.begin() + b);
        name[id[b]] = names += !same;}
    sorted = saisLite(name, names);
    for (int &i : sorted) { i = pos[i]; }
    induce(sorted);
    return sa;}
// D: sa = the suffix array of s; R: lcp[i] = the common prefix length of the suffixes sa[i], sa[i + 1]
inline vector<int> lcpArrayLite(const vector<int> &s, const vector<int> &sa) {
    int n = int(s.size());
    vector<int> rank(n), lcp(max(n - 1, 0));
    for (int i = 0; i < n; ++i) { rank[sa[i]] = i; }
    for (int i = 0, k = 0; i < n; ++i, k -= k > 0) {
        if (rank[i] == n - 1) { k = 0; continue; }
        int j = sa[rank[i] + 1];
        while (max(i, j) + k < n && s[i + k] == s[j + k]) { ++k; }
        lcp[rank[i]] = k;}
    return lcp;}

// S: O(n * log(n + 1)); U: NA; Q: O(1); M: O(n * log(n + 1))
// D: S = string or a vector of integers, n = its size < INT_MAX, char as unsigned
template<typename S> struct SuffixArrayLite {
    S text;
    // sa[i] = the start of the i-th least nonempty suffix; rank[sa[i]] = i; lcp[i] = lce(sa[i], sa[i + 1])
    vector<int> sa, rank, lcp;
    // rmq[h][i] = min(lcp[i, i + 2^h))
    vector<vector<int>> rmq;

    explicit SuffixArrayLite(const S &s) : text(s), rank(s.size()) {
        auto [codes, k] = codesLite(text);
        sa = saisLite(codes, k - 1);
        lcp = lcpArrayLite(codes, sa);
        for (int i = 0; i < int(sa.size()); ++i) { rank[sa[i]] = i; }
        rmq = {lcp};
        for (int h = 1; h <= int(lcp.size()) / 2; h *= 2) {
            rmq.push_back(rmq.back());
            for (int i = 0; i + 2 * h <= int(lcp.size()); ++i) { rmq.back()[i] = min(rmq.back()[i], rmq.back()[i + h]); }}}

    // D: i, j in [0, n]; R: the length of the longest common prefix of the suffixes at i and j
    int lce(int i, int j) const {
        int n = int(sa.size());
        assert(0 <= i && i <= n && 0 <= j && j <= n);
        if (i == j || max(i, j) == n) { return i == j ? n - i : 0; }
        auto [a, b] = std::minmax(rank[i], rank[j]);
        int h = std::bit_width(uint(b - a)) - 1;
        return min(rmq[h][a], rmq[h][b - (1 << h)]);}

    template<typename Out> friend void debugView(const SuffixArrayLite &a, Out &out) {
        out("text", a.text); out("sa", a.sa); out("rank", a.rank); out("lcp", a.lcp);}
};

// T: O(m * log(n + 1)); M: O(1)
// D: m = pattern.size(), sa = the suffix array of text; R: {l, r}, sa[l, r) = the occurrences, l = r if none
template<typename S> pair<int, int> patternRangeLite(const S &text, const vector<int> &sa, const S &pattern) {
    int n = int(text.size()), m = int(pattern.size());
    auto key = [](auto c) {
        if constexpr (std::is_same_v<decltype(c), char>) { return uint8_t(c); }
        else { return c; }};
    auto bound = [&](bool upper) {
        auto before = [&](int i) {
            int k = 0;
            while (k < min(m, n - i) && text[i + k] == pattern[k]) { ++k; }
            return k == m ? upper : i + k == n || key(text[i + k]) < key(pattern[k]);};
        return int(std::partition_point(sa.begin(), sa.end(), before) - sa.begin());};
    return {bound(false), bound(true)};}
// T: O((n + m) * log(n + m + 1)), O(n + m) for char; M: O(n + m)
// D: n + m < INT_MAX - 1, S as SuffixArrayLite; R: {start in a, start in b, length}, the least, leftmost; N: {0, 0, 0}
template<typename S> tuple<int, int, int> longestCommonSubstringLite(const S &a, const S &b) {
    S ab = a;
    ab.insert(ab.end(), b.begin(), b.end());
    auto [codes, k] = codesLite(ab);
    int n = int(a.size()), m = int(b.size()), best = 0, l = 0;
    for (int &c : codes) { ++c; }
    codes.insert(codes.begin() + n, 0);
    auto sa = saisLite(codes, k), lcp = lcpArrayLite(codes, sa);
    for (int i = 1; i < n + m; ++i) {
        if ((sa[i] < n) != (sa[i + 1] < n) && lcp[i] > best) { best = lcp[i]; l = i; }}
    if (!best) { return {0, 0, 0}; }
    int x = n, y = m, r = l;
    while (lcp[l - 1] >= best) { --l; }
    while (r < n + m && lcp[r] >= best) { ++r; }
    for (int i = l; i <= r; ++i) {
        if (sa[i] < n) { x = min(x, sa[i]); }
        else { y = min(y, sa[i] - n - 1); }}
    return {x, y, best};}
