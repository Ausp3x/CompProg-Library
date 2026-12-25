#pragma once
#include "../01-Core/01-template.hpp"

// D: n = a.size() a power of two <= 2^23, a[i] < 998244353; E: a = its transform, or back if inverse
inline void nttLite(vector<ulng> &a, bool inverse) {
    constexpr ulng P = 998244353;
    int n = int(a.size());
    static constexpr auto roots = [](ulng g) {
        array<ulng, 24> res{};
        for (int k = 23; k >= 0; --k, g = g * g % P) { res[k] = g; }
        return res;};
    static constexpr array<ulng, 24> ROOT[2] = {roots(15311432), roots(469870224)};
    vector<ulng> w(n);
    for (int h = inverse ? 1 : n / 2; 0 < h && h < n; h = inverse ? 2 * h : h / 2) {
        ulng g = ROOT[inverse][std::bit_width(uint(h))];
        for (int j = 0; j < h; ++j) { w[j] = j ? w[j - 1] * g % P : 1; }
        for (int i = 0; i < n; ++i) {
            if (i & h) { continue; }
            ulng x = a[i], y = inverse ? a[i + h] * w[i & (h - 1)] % P : a[i + h], z = x + P - y;
            a[i] = (x + y) % P;
            a[i + h] = inverse ? z % P : z * w[i & (h - 1)] % P;}}
    ulng k = inverse ? P - (P - 1) / n : 1;
    for (ulng &x : a) { x = x * k % P; }}
// D: m = rows[0].size() in [1, 2^22]; E: hit(i) for sum(rows[r][j] * value(r, i + j)) = 0, until it is true
template<typename G, typename H> void correlateLite(vector<vector<ulng>> rows, int from, int to, G value, H hit) {
    int m = int(rows[0].size());
    assert(m <= 1 << 22);
    if (to - from < m || m > 1 << 22) { return; } // guard
    int len = min(int(std::bit_ceil(uint(min(lng(to - from), lng(8) * m)))), 1 << 23);
    for (auto &a : rows) { reverse(a.begin(), a.end()); a.resize(len); nttLite(a, false); }
    for (lng at = from; at <= to - m; at += len - m + 1) {
        int l = int(at), cnt = min(len, to - l);
        vector<ulng> sum(len), b(len);
        for (int r = 0; r < int(rows.size()); ++r) {
            for (int i = 0; i < len; ++i) { b[i] = i < cnt ? value(r, l + i) : 0; }
            nttLite(b, false);
            for (int i = 0; i < len; ++i) { sum[i] = (sum[i] + rows[r][i] * b[i]) % 998244353; }}
        nttLite(sum, true);
        for (int i = m - 1; i < cnt; ++i) {
            if (!sum[i] && hit(l + i - m + 1)) { return; }}}}
// D: codes in [0, S], -1 for any, m = p.size() in [1, 2^22]; E: hit(i) for p fitting t[i, i + m), until it is true
template<typename H> void exactLite(const vector<int> &t, const vector<int> &p, int S, int from, int to, H hit) {
    int bits = std::bit_width(uint(S));
    vector<vector<ulng>> rows(bits + 2, vector<ulng>(p.size()));
    for (int j = 0; j < int(p.size()); ++j) {
        if (p[j] < 0) { continue; }
        rows[bits][j] = std::popcount(uint(p[j])); rows[bits + 1][j] = 1;
        for (int b = 0; b < bits; ++b) { rows[b][j] = p[j] >> b & 1 ? 998244351 : 0; }}
    auto value = [&](int r, int i) -> ulng {
        return t[i] < 0 ? 0 : r == bits ? 1 : r > bits ? std::popcount(uint(t[i])) : t[i] >> r & 1;};
    correlateLite(std::move(rows), from, to, value, hit);}

// T: O((n + m) * log(m + 1)); M: O(n + m)
// D: n = text.size(), m = pattern.size() <= 2^22; R: the i, ascending, where pattern fits text[i, i + m), wrong rarely
template<typename S>
vector<int> wildcardMatchLite(const S &text, const S &pattern, typename S::value_type wildcard, ulng seed) {
    constexpr ulng P = 998244353;
    int n = int(text.size()), m = int(pattern.size());
    auto code = [&](auto c) {
        ulng z = (seed ^ ulng(c)) + 0x9e3779b97f4a7c15;
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9;
        z = (z ^ (z >> 27)) * 0x94d049bb133111eb;
        return c == wildcard ? 0 : (z ^ (z >> 31)) % (P - 1) + 1;};
    vector<int> res(m ? 0 : n + 1);
    iota(res.begin(), res.end(), 0);
    if (!m) { return res; }
    vector<ulng> t;
    for (auto c : text) { t.push_back(code(c)); }
    vector<vector<ulng>> rows(3, vector<ulng>(m));
    for (int j = 0; j < m; ++j) {
        ulng p = code(pattern[j]);
        rows[0][j] = p * p % P * p % P; rows[1][j] = p * p % P * (P - 2) % P; rows[2][j] = p;}
    auto value = [&](int r, int i) { return r == 0 ? t[i] : r == 1 ? t[i] * t[i] % P : t[i] * t[i] % P * t[i] % P; };
    correlateLite(std::move(rows), 0, n, value, [&](int i) { res.push_back(i); return false; });
    return res;}
// T: O((n + m) * log(m + 1) * log(K + 1)); M: O(n + m * log(K + 1))
// D: as wildcardMatchLite, K = the number of distinct symbols of pattern; R: as wildcardMatchLite, never a wrong i
template<typename S> vector<int> wildcardMatchDeterministicLite(const S &text, const S &pattern, typename S::value_type wildcard) {
    vector<typename S::value_type> a(pattern.begin(), pattern.end());
    sort(a.begin(), a.end());
    a.erase(unique(a.begin(), a.end()), a.end());
    auto codes = [&](const S &s) {
        vector<int> res;
        for (auto c : s) {
            int k = int(lower_bound(a.begin(), a.end(), c) - a.begin());
            res.push_back(c == wildcard ? -1 : k < int(a.size()) && a[k] == c ? k : int(a.size()));}
        return res;};
    vector<int> res(pattern.empty() ? text.size() + 1 : 0);
    iota(res.begin(), res.end(), 0);
    if (res.empty()) {
        exactLite(codes(text), codes(pattern), int(a.size()), 0, int(text.size()), [&](int i) { res.push_back(i); return false; });}
    return res;}

// T: O((n + m) * log(m + 1)); M: O(n + m)
// D: n = text.size(), m = pattern.size(), segments between stars <= 2^22; R: whether pattern matches the whole text
inline bool globMatchLite(string_view text, string_view pattern, char any = '?', char star = '*') {
    vector<int> t, p;
    for (char c : text) { t.push_back(uint8_t(c)); }
    auto fits = [&](int at) {
        for (int j = 0; j < int(p.size()); ++j) {
            if (p[j] >= 0 && p[j] != t[at + j]) { return false; }}
        return true;};
    int lo = 0, n = int(text.size()), m = int(pattern.size()), stars = 0;
    for (int i = 0; i <= m; ++i) {
        if (i < m && pattern[i] != star) { p.push_back(pattern[i] == any ? -1 : uint8_t(pattern[i])); continue; }
        int k = int(p.size()), at = -1;
        if (k > n - lo) { return false; }
        if (i == m) { return (stars || k == n) && fits(n - k); }
        if (!stars++) { at = fits(0) ? 0 : -1; }
        else if (!k) { at = lo; }
        else { exactLite(t, p, 255, lo, n, [&](int x) { at = x; return true; }); }
        if (at < 0) { return false; }
        lo = at + k;
        p.clear();}
    return false;}
