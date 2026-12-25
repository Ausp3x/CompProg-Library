#pragma once
#include "../01-Core/01-template.hpp"

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// T: O(n * m), O(n + m * (out + 1)) expected; M: O(out)
// D: n = text.size(), m = pattern.size(), integral symbols; R: the starts of pattern in text, ascending
template<typename S> vector<int> rabinKarpLite(const S &pattern, const S &text, ulng seed = rndLite) {
    constexpr ulng P61 = (1ULL << 61) - 1;
    int n = int(text.size()), m = int(pattern.size());
    ulng base = std::mt19937_64(seed)() % (P61 - 512) + 256, hp = 0, ht = 0, top = 1;
    auto add = [&](ulng h, ulng b, auto c) {
        ulll t = ulll(h) * b + ulng(c) % P61;
        ulng x = (ulng(t) & P61) + ulng(t >> 61);
        return x >= P61 ? x - P61 : x;};
    vector<int> res;
    if (m > n) { return res; }
    for (int i = 0; i < m; ++i) {
        hp = add(hp, base, pattern[i]); ht = add(ht, base, text[i]);
        top = add(top, base, 0);}
    for (int i = 0;; ++i) {
        if (hp == ht && std::equal(pattern.begin(), pattern.end(), text.begin() + i)) { res.push_back(i); }
        if (i == n - m) { return res; }
        ht = m ? add(ht, base, text[i + m]) + P61 - add(top, ulng(text[i]) % P61, 0) : 0;
        ht -= ht >= P61 ? P61 : 0;}}

// R: {the start of the greatest suffix minus 1, its period}, by the reversed order if tilde
template<typename S> pair<int, int> maxSuffixLite(const S &p, bool tilde) {
    int m = int(p.size()), ms = -1, j = 0, k = 1, per = 1;
    while (j + k < m) {
        auto a = p[j + k], b = p[ms + k];
        if (tilde ? b < a : a < b) { j += k; k = 1; per = j - ms; }
        else if (a != b) { ms = j++; k = per = 1; }
        else if (k != per) { ++k; }
        else { j += per; k = 1; }}
    return {ms, per};}
// E: f(i) for each start i of p in t, ascending, until it is false
template<typename S, typename F> void twoWayLite(const S &p, const S &t, F f) {
    int m = int(p.size()), n = int(t.size());
    auto [a, pa] = maxSuffixLite(p, false);
    auto [b, pb] = maxSuffixLite(p, true);
    int ell = max(a, b), per = a > b ? pa : pb, keep = max(m - per - 1, -1);
    if (m && !std::equal(p.begin(), p.begin() + (ell + 1), p.begin() + per)) { per = max(ell + 1, m - ell - 1) + 1; keep = -1; }
    lng j = 0; // guard
    for (int memory = -1; j <= n - m;) {
        int i = max(ell, memory) + 1;
        while (i < m && p[i] == t[i + j]) { ++i; }
        if (i < m) { j += i - ell; memory = -1; continue; }
        for (i = ell; i > memory && p[i] == t[i + j]; --i) {}
        if (i <= memory && !f(int(j))) { return; }
        j += per;
        memory = keep;}}
// T: O(n + m); M: O(1)
// D: n = text.size(), m = pattern.size(), symbols totally ordered; R: the first start of pattern in text; N: -1
template<typename S> int firstOccurrenceLite(const S &pattern, const S &text) {
    int res = -1;
    twoWayLite(pattern, text, [&](int i) { res = i; return false; });
    return res;}
// T: O(n + m); M: O(1)
// D: as firstOccurrenceLite
template<typename S> bool isSubstringLite(const S &pattern, const S &text) { return firstOccurrenceLite(pattern, text) >= 0; }
// T: O(n + m); M: O(1)
// D: as firstOccurrenceLite; R: the occurrences, the most disjoint ones unless overlapping, n + 1 for the empty pattern
template<typename S> lng countOccurrencesLite(const S &pattern, const S &text, bool overlapping = true) {
    lng res = 0, next = 0;
    twoWayLite(pattern, text, [&](int i) {
        if (overlapping || i >= next) { ++res; next = i + lng(pattern.size()); }
        return true;});
    return res;}
