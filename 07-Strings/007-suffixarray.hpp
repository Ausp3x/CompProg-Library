#pragma once
#include "../01-Core/01-template.hpp"
#include "../02-Data Structures/000-monoids.hpp"
#include "../02-Data Structures/004-sparsetable.hpp"
#include "012-sais.hpp"

namespace suffixarray_detail {
    // D: n < INT_MAX; R: {codes in [0, upper], ordered as the symbols, upper}
    template<typename T> pair<vector<int>, int> alphabetCodes(const vector<T> &s) {
        assert(s.size() < INT_MAX);
        int n = int(s.size());
        if (!n) { return {{}, 0}; }
        auto [lo, hi] = std::minmax_element(s.begin(), s.end());
        ulll base = ulll(*lo), range = ulll(*hi) - base;
        if (range >= std::clamp(4 * ulll(n), ulll(256), ulll(INT_MAX - 1))) {
            auto res = compressAlphabet(s);
            --res.second;
            return res;}
        vector<int> res(n);
        for (int i = 0; i < n; ++i) { res[i] = int(ulll(s[i]) - base); }
        return {std::move(res), int(range)};}
} // namespace suffixarray_detail

// S: O(n * log(n + 1)), O(n) for bytes without rmq; U: NA; Q: O(1); M: O(n * log(n + 1)), O(n) for no rmq
// D: n < INT_MAX, a string is T = int with its bytes unsigned
template<typename T = int> requires std::is_integral_v<T>
struct SuffixArray {
    vector<T> text;
    // sa[i] = the start of the i-th least nonempty suffix; rank[sa[i]] = i; lcp[i] = lce(sa[i], sa[i + 1])
    vector<int> sa, rank, lcp;
    // rmq = the range minima of lcp; indexed = whether rmq is built
    SparseTable<Min<int>> rmq;
    bool indexed = true;

    SuffixArray() = default;
    explicit SuffixArray(vector<T> s, bool with_rmq = true) : text(std::move(s)) { build(with_rmq); }
    explicit SuffixArray(std::initializer_list<T> s, bool with_rmq = true) : SuffixArray(vector<T>(s), with_rmq) {}
    explicit SuffixArray(string_view s, bool with_rmq = true) requires std::is_same_v<T, int> {
        assert(s.size() < INT_MAX);
        text.assign(s.begin(), s.end());
        for (int &c : text) { c = uint8_t(c); }
        build(with_rmq);}
    // T: O(n * log(n + 1)); M: O(n * log(n + 1)), O(n) for no rmq
    // D: n < INT_MAX; R: SuffixArray(s, with_rmq)
    static SuffixArray doubling(vector<T> s, bool with_rmq = true) {
        assert(s.size() < INT_MAX);
        int n = int(s.size()), classes = 0;
        vector<int> sa(n), rank(n), second(n), next_rank(n), count(n);
        iota(sa.begin(), sa.end(), 0);
        sort(sa.begin(), sa.end(), [&](int i, int j) { return s[i] < s[j]; });
        for (int i = 0; i < n; ++i) {
            if (!i || s[sa[i - 1]] != s[sa[i]]) { ++classes; }
            rank[sa[i]] = classes - 1;}
        for (int k = 1; k < n && classes < n; k = k >= n - k ? n : 2 * k) {
            int at = 0;
            for (int i = n - k; i < n; ++i) { second[at++] = i; }
            for (int i : sa) {
                if (i >= k) { second[at++] = i - k; }}
            fill(count.begin(), count.begin() + classes, 0);
            for (int r : rank) { ++count[r]; }
            for (int i = 1; i < classes; ++i) { count[i] += count[i - 1]; }
            for (int i = n - 1; i >= 0; --i) { sa[--count[rank[second[i]]]] = second[i]; }
            classes = 1;
            next_rank[sa[0]] = 0;
            for (int i = 1; i < n; ++i) {
                int a = sa[i - 1], b = sa[i];
                int ra = k < n - a ? rank[a + k] : -1, rb = k < n - b ? rank[b + k] : -1;
                if (rank[a] != rank[b] || ra != rb) { ++classes; }
                next_rank[b] = classes - 1;}
            rank.swap(next_rank);}
        SuffixArray res;
        res.text = std::move(s);
        res.sa = std::move(sa);
        res.buildIndex(with_rmq);
        return res;}
    int size() const { return int(text.size()); }

    // E: sa, rank and lcp of text, rmq too if with_rmq
    void build(bool with_rmq) {
        auto [codes, upper] = suffixarray_detail::alphabetCodes(text);
        sa = sais(codes, upper);
        buildIndex(with_rmq);}
    void buildRmq() { rmq = SparseTable<Min<int>>(lcp); indexed = true; }

    // D: rmq built, i, j in [0, n]; R: the length of the longest common prefix of the suffixes at i and j
    int lce(int i, int j) const {
        int n = size();
        assert(indexed && 0 <= i && i <= n && 0 <= j && j <= n);
        if (i == j) { return n - i; }
        if (i == n || j == n) { return 0; }
        auto [a, b] = std::minmax(rank[i], rank[j]);
        return rmq.prod(a, b);}
    // D: rmq built; R: the length of the longest common prefix of text[l, r) and text[a, b)
    int substringLce(int l, int r, int a, int b) const {
        assert(0 <= l && l <= r && r <= size() && 0 <= a && a <= b && b <= size());
        return min({r - l, b - a, lce(l, a)});}
    // T: O(m * log(n + 1)), O(m + log(n + 1)) for rmq built; M: O(1)
    // D: m = pattern.size() < INT_MAX; R: {l, r}, sa[l, r) = the occurrences of pattern, l = r at its place if none
    pair<int, int> patternRange(const vector<T> &pattern) const {
        assert(pattern.size() < INT_MAX);
        int n = size(), m = int(pattern.size());
        auto bound = [&](bool upper) {
            int l = 0, r = n, anchor = -1, matched = 0;
            while (l < r) {
                int mid = std::midpoint(l, r), k = 0, cmp = 0;
                if (indexed && anchor != -1) {
                    k = min(matched, lce(sa[anchor], sa[mid]));
                    if (k < matched) { cmp = mid < anchor ? -1 : 1; }}
                if (!cmp) {
                    while (k < m && k < n - sa[mid] && text[sa[mid] + k] == pattern[k]) { ++k; }
                    if (k < m) { cmp = k == n - sa[mid] || text[sa[mid] + k] < pattern[k] ? -1 : 1; }
                    if (k >= matched) { matched = k; anchor = mid; }}
                if (cmp < 0 || (upper && !cmp)) { l = mid + 1; }
                else { r = mid; }}
            return l;};
        return {bound(false), bound(true)};}
    // T: as patternRange; M: O(m)
    pair<int, int> patternRange(std::initializer_list<T> pattern) const { return patternRange(vector<T>(pattern)); }
    // T: as patternRange; M: O(m)
    pair<int, int> patternRange(string_view pattern) const requires std::is_same_v<T, int> {
        assert(pattern.size() < INT_MAX);
        vector<int> p(pattern.begin(), pattern.end());
        for (int &c : p) { c = uint8_t(c); }
        return patternRange(p);}

    // T: O(n); M: O(min(k, n))
    // D: k >= 1; R: {start, length} of the longest substring with k occurrences, the least, then leftmost; N: {0, 0}
    pair<int, int> longestRepeated(int k = 2) const {
        assert(k >= 1);
        int n = size(), start = 0, length = 0;
        if (k == 1 || k > n) { return {0, k == 1 ? n : 0}; }
        deque<int> window;
        for (int i = 0; i < n - 1; ++i) {
            while (!window.empty() && lcp[window.back()] >= lcp[i]) { window.pop_back(); }
            window.push_back(i);
            if (window.front() <= i - (k - 1)) { window.pop_front(); }
            if (i >= k - 2 && lcp[window.front()] > length) { length = lcp[window.front()]; start = sa[i]; }}
        if (length) {
            int at = rank[start];
            while (at && lcp[at - 1] >= length) { start = min(start, sa[--at]); }
            while (at < n - 1 && lcp[at] >= length) { start = min(start, sa[++at]); }}
        return {start, length};}
    // T: O(n * log(n + 1)); M: O(1)
    // R: {first start, last start, length} of the longest substring with two disjoint occurrences, the least; N: {0, 0, 0}
    tuple<int, int, int> longestRepeatedDisjoint() const {
        int n = size(), x = 0, y = 0;
        auto find = [&](int len) {
            for (int i = 0, j = 0; i < n; i = ++j) {
                x = y = sa[i];
                for (; j < n - 1 && lcp[j] >= len; ++j) { x = min(x, sa[j + 1]); y = max(y, sa[j + 1]); }
                if (y - x >= len) { return true; }}
            return false;};
        int lo = 0, hi = n / 2 + 1;
        while (hi - lo > 1) {
            int mid = std::midpoint(lo, hi);
            (find(mid) ? lo : hi) = mid;}
        if (!lo) { return {0, 0, 0}; }
        find(lo);
        return {x, y, lo};}

    friend ostream &operator<<(ostream &os, const SuffixArray &a) {
        for (int i = 0; i < a.size(); ++i) { os << (i ? " " : "") << a.sa[i]; }
        return os;}
    template<typename Out> friend void debugView(const SuffixArray &a, Out &out) {
        out("text", a.text); out("sa", a.sa); out("rank", a.rank); out("lcp", a.lcp);}

protected:
    // D: sa of text; E: rank and lcp, rmq too if with_rmq
    void buildIndex(bool with_rmq) {
        rank.resize(sa.size());
        for (int i = 0; i < size(); ++i) { rank[sa[i]] = i; }
        lcp = lcpArray(text, sa);
        indexed = false;
        rmq = SparseTable<Min<int>>();
        if (with_rmq) { buildRmq(); }}
};
SuffixArray(string_view, bool = true) -> SuffixArray<int>;
SuffixArray(const string &, bool = true) -> SuffixArray<int>;
SuffixArray(const char *, bool = true) -> SuffixArray<int>;

// T: O((n + m) * log(n + m + 1)), O(n + m) for bytes; M: O(n + m)
// D: n + m < INT_MAX - 1; R: {start in a, start in b, length} of the longest, the least, then leftmost; N: {0, 0, 0}
template<typename T> requires std::is_integral_v<T>
tuple<int, int, int> longestCommonSubstring(const vector<T> &a, const vector<T> &b) {
    assert(a.size() < INT_MAX && b.size() < INT_MAX && a.size() + b.size() < INT_MAX - 1);
    if (a.empty() || b.empty()) { return {0, 0, 0}; }
    int n = int(a.size()), m = int(b.size());
    vector<T> ab = a;
    ab.insert(ab.end(), b.begin(), b.end());
    auto [joined, upper] = suffixarray_detail::alphabetCodes(ab);
    for (int &c : joined) { ++c; }
    joined.insert(joined.begin() + n, 0);
    SuffixArray index(std::move(joined), false);
    int best = 0, first = 0;
    for (int i = 0; i < n + m; ++i) {
        int x = index.sa[i], y = index.sa[i + 1];
        if (x != n && y != n && (x < n) != (y < n) && index.lcp[i] > best) { best = index.lcp[i]; first = i; }}
    if (!best) { return {0, 0, 0}; }
    int x = n, y = m, last = first;
    while (first && index.lcp[first - 1] >= best) { --first; }
    while (last < n + m && index.lcp[last] >= best) { ++last; }
    for (int i = first; i <= last; ++i) {
        int p = index.sa[i];
        if (p < n) { x = min(x, p); }
        else if (p > n) { y = min(y, p - n - 1); }}
    return {x, y, best};}
// T: O(n + m); M: O(n + m)
// D: n + m < INT_MAX - 1, bytes unsigned; R: longestCommonSubstring of the vectors
inline tuple<int, int, int> longestCommonSubstring(string_view a, string_view b) {
    vector<int> x(a.begin(), a.end()), y(b.begin(), b.end());
    for (int &c : x) { c = uint8_t(c); }
    for (int &c : y) { c = uint8_t(c); }
    return longestCommonSubstring(x, y);}
