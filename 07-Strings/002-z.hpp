#pragma once
#include "../01-Core/01-template.hpp"
#include "001-prefixfunction.hpp"

// T: O(n); M: O(n)
// D: n < INT_MAX; R: z[i] = LCP(s, s[i, n)), z[0] = n
template<typename S>
vector<int> zFunction(const S &s) {
    assert(s.size() < INT_MAX);
    int n = int(s.size());
    vector<int> z(n);
    if (n) { z[0] = n; }
    for (int i = 1, l = 0, r = 0; i < n; ++i) {
        if (i < r) { z[i] = min(r - i, z[i - l]); }
        while (z[i] < n - i && s[z[i]] == s[i + z[i]]) { ++z[i]; }
        if (i + z[i] > r) { l = i; r = i + z[i]; }}
    return z;}

// T: O(n + m); M: O(n + m)
// D: n = text.size() < INT_MAX, m = pattern.size() < INT_MAX; R: res[i] = LCP(pattern, text[i, n))
template<typename P, typename S>
vector<int> extendedZ(const P &pattern, const S &text) {
    assert(text.size() < INT_MAX);
    auto z = zFunction(pattern);
    int n = int(text.size()), m = int(pattern.size());
    vector<int> res(n);
    for (int i = 0, l = 0, r = 0; i < n; ++i) {
        if (i < r) { res[i] = min(r - i, z[i - l]); }
        while (res[i] < m && res[i] < n - i && KmpMatcher<>::same(pattern[res[i]], text[i + res[i]])) { ++res[i]; }
        if (i + res[i] > r) { l = i; r = i + res[i]; }}
    return res;}
// T: as extendedZ; M: O(n + m)
// D: n, m < INT_MAX; R: every i with text[i, i + m) = pattern, ascending, 0, ..., n for m = 0
template<typename P, typename S>
vector<int> zOccurrences(const P &pattern, const S &text) {
    auto lcp = extendedZ(pattern, text);
    int n = int(text.size()), m = int(pattern.size());
    vector<int> res;
    for (int i = 0; i < n; ++i) {
        if (lcp[i] == m) { res.push_back(i); }}
    if (!m) { res.push_back(n); }
    return res;}

// T: O(n); M: O(out)
// D: z = zFunction(s); R: the border lengths of s in [1, n), ascending, then n if include_full
inline vector<int> zBorders(const vector<int> &z, bool include_full = false) {
    assert(z.size() < INT_MAX);
    int n = int(z.size());
    vector<int> res;
    for (int k = 1; k < n; ++k) {
        if (z[n - k] == k) { res.push_back(k); }}
    if (n && include_full) { res.push_back(n); }
    return res;}
// T: O(n); M: O(out)
// D: z = zFunction(s); R: the periods of s in [1, n], ascending
inline vector<int> zPeriods(const vector<int> &z) {
    assert(z.size() < INT_MAX);
    int n = int(z.size());
    vector<int> res;
    for (int p = 1; p < n; ++p) {
        if (z[p] == n - p) { res.push_back(p); }}
    if (n) { res.push_back(n); }
    return res;}

// T: O(n); M: O(1)
// D: z = zFunction(s); R: the least period of s, the least that divides n if whole, 0 for n = 0
inline int zPeriod(const vector<int> &z, bool whole = false) {
    assert(z.size() < INT_MAX);
    int n = int(z.size());
    for (int p = 1; p < n; ++p) {
        if (z[p] == n - p && (!whole || n % p == 0)) { return p; }}
    return n;}

// T: O(n); M: O(n)
// D: z may alias pi; E: z = zFunction(s) for the s with prefix function pi; N: false when pi is none, z empty
inline bool prefixToZ(const vector<int> &pi, vector<int> &z) {
    vector<int> s;
    if (!validPrefixFunction(pi, s)) { z.clear(); return false; }
    z = zFunction(s);
    return true;}

// T: O(n); M: O(n)
// D: pi may alias z; E: pi = the prefix function of the s with zFunction(s) = z; N: false when z is none, pi empty
inline bool zToPrefix(const vector<int> &z, vector<int> &pi) {
    assert(z.size() < INT_MAX);
    int n = int(z.size());
    vector<int> p(n), s;
    if (n && z[0] != n) { pi.clear(); return false; }
    for (int i = 1; i < n; ++i) {
        if (z[i] < 0 || z[i] > n - i) { pi.clear(); return false; }
        for (int j = z[i] - 1; j >= 0 && !p[i + j]; --j) { p[i + j] = j + 1; }}
    if (!validPrefixFunction(p, s) || zFunction(s) != z) { pi.clear(); return false; }
    pi = std::move(p);
    return true;}

// S: O(1); U: O(n); Q: O(1); M: O(n)
// D: n = s.size() < INT_MAX
template<typename T = char>
struct DistinctSubstringsDeque {
    deque<T> s;
    // total = the number of distinct nonempty substrings of s
    lng total = 0;

    struct Reversed {
        const deque<T> &d;
        size_t size() const { return d.size(); }
        const T &operator[](int i) const { return d[d.size() - 1 - size_t(i)]; }
    };

    lng distinctSubstrings() const { return total; }

    void pushBack(const T &c) { s.push_back(c); total += fresh(Reversed{s}); }
    void pushFront(const T &c) { s.push_front(c); total += fresh(s); }
    void popBack() {
        assert(!s.empty());
        if (!s.empty()) { total -= fresh(Reversed{s}); s.pop_back(); }} // guard
    void popFront() {
        assert(!s.empty());
        if (!s.empty()) { total -= fresh(s); s.pop_front(); }} // guard

    friend ostream &operator<<(ostream &os, const DistinctSubstringsDeque &a) {
        for (int i = 0; i < int(a.s.size()); ++i) { os << (i ? " " : "") << a.s[i]; }
        return os;}
    template<typename Out> friend void debugView(const DistinctSubstringsDeque &a, Out &out) { out("s", a.s); out("total", a.total); }

protected:
    // R: the number of nonempty prefixes of v that occur once in v
    template<typename V> static lng fresh(const V &v) {
        auto z = zFunction(v);
        int n = int(z.size()), best = 0;
        for (int i = 1; i < n; ++i) { best = max(best, z[i]); }
        return n - best;}
};
