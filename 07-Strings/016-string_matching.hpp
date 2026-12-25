#pragma once
#include "../01-Core/01-template.hpp"
#include "../06-Miscellaneous/002-customhash.hpp"
#include "002-z.hpp"
#include "003-stringhash.hpp"

namespace matching_detail {
    template<typename C> decltype(auto) key(const C &c) {
        if constexpr (std::is_same_v<C, char>) { return uint8_t(c); }
        else { return (c); }}
    template<typename A, typename B> bool equal(const A &a, const B &b) { return key(a) == key(b); }
    template<typename C> int code(C c) { return int(key(c)); }
    template<typename S> bool coded(const S &s, int sigma) {
        return std::ranges::all_of(s, [&](auto c) { return std::cmp_greater_equal(key(c), 0) && std::cmp_less(key(c), sigma); });}
    // R: whether p[l, r) = t[i + l, i + r)
    template<typename P, typename S> bool same(const P &p, const S &t, int i, int l, int r) {
        while (l < r && equal(p[l], t[i + l])) { ++l; }
        return l == r;}
    template<typename P, typename S, typename F, typename G> void run(const P &p, const S &t, F &f, G scan) {
        assert(p.size() < INT_MAX && t.size() < INT_MAX);
        int m = int(p.size()), n = int(t.size());
        if (!m) {
            for (lng i = 0; i <= n && f(int(i)); ++i) {} // guard
            return;}
        if (m <= n) { scan(m, n); }}
    template<typename P> vector<int> last(const P &p, int sigma, int len) {
        vector<int> res(sigma, -1);
        for (int i = 0; i < len; ++i) {
            if (int c = code(p[i]); 0 <= c && c < sigma) { res[c] = i; }} // guard
        return res;}
    // R: res[c] = the shift minus 1 that moves the last c of p[0, len) to index len, len without one
    template<typename P> vector<uint> skips(const P &p, int sigma, int len) {
        vector<uint> res;
        for (int i : last(p, sigma, len)) { res.push_back(uint(len - 1 - i)); }
        return res;}
    template<typename P> vector<int> goodSuffix(const P &p) {
        int m = int(p.size());
        vector<std::decay_t<decltype(p[0])>> rev(p.rbegin(), p.rend());
        auto z = zFunction(rev);
        vector<int> gs(m, m);
        for (int i = m - 1, j = 0; i >= 0; --i) {
            if (z[m - 1 - i] != i + 1) { continue; }
            for (; j < m - 1 - i; ++j) { gs[j] = m - 1 - i; }}
        for (int i = 0; i + 1 < m; ++i) { gs[m - 1 - z[m - 1 - i]] = m - 1 - i; }
        return gs;}
    template<typename P, typename S, typename F> void naive(const P &p, const S &t, F f) {
        run(p, t, f, [&](int m, int n) {
            for (int i = 0; i <= n - m; ++i) {
                if (same(p, t, i, 0, m) && !f(i)) { return; }}});}
    template<typename P, typename S, typename F> void rabinKarp(const P &p, const S &t, ulng seed, F f) {
        using H = StringHash61;
        using C = std::common_type_t<decltype(key(p[0])), decltype(key(t[0]))>;
        auto enc = [](auto c) { return H::encode(ulng(C(key(c)))); };
        ulng base = std::mt19937_64(seed)() % (H::P61 - 512) + 256;
        run(p, t, f, [&](int m, int n) {
            ulng hp = 0, ht = 0, top = 1;
            for (int i = 0; i < m; ++i) {
                hp = H::add(H::multiply(hp, base), enc(p[i]));
                ht = H::add(H::multiply(ht, base), enc(t[i]));
                if (i) { top = H::multiply(top, base); }}
            for (int i = 0;; ++i) {
                if (hp == ht && same(p, t, i, 0, m) && !f(i)) { return; }
                if (i == n - m) { return; }
                ht = H::add(H::multiply(H::subtract(ht, H::multiply(enc(t[i]), top)), base), enc(t[i + m]));}});}
    template<typename P, typename S, typename F> void boyerMoore(const P &p, const S &t, int sigma, F f) {
        run(p, t, f, [&](int m, int n) {
            auto bad = last(p, sigma, m);
            auto gs = goodSuffix(p);
            for (int i = 0, bound = 0; i <= n - m;) {
                int j = m - 1;
                while (j >= bound && equal(p[j], t[i + j])) { --j; }
                if (j < bound) {
                    if (!f(i)) { return; }
                    i += gs[0];
                    bound = m - gs[0];}
                else {
                    i += max(gs[j], j - bad[code(t[i + j])]);
                    bound = 0;}}});}
    template<typename P, typename S, typename F> void horspool(const P &p, const S &t, int sigma, F f) {
        run(p, t, f, [&](int m, int n) {
            auto skip = skips(p, sigma, m - 1);
            for (lng i = 0; i <= n - m; i += lng(1) + skip[code(t[i + m - 1])]) { // guard
                if (equal(p[m - 1], t[i + m - 1]) && same(p, t, int(i), 0, m - 1) && !f(int(i))) { return; }}});}
    template<typename P, typename S, typename F> void sunday(const P &p, const S &t, int sigma, F f) {
        run(p, t, f, [&](int m, int n) {
            auto skip = skips(p, sigma, m);
            for (lng i = 0; i <= n - m; i += lng(1) + skip[code(t[i + m])]) { // guard
                if (same(p, t, int(i), 0, m) && !f(int(i))) { return; }
                if (i == n - m) { return; }}});}
    // R: {the start of the greatest suffix minus 1, its period}, by the reversed order if tilde
    template<typename P> pair<int, int> maxSuffix(const P &p, bool tilde) {
        int m = int(p.size()), ms = -1, j = 0, k = 1, per = 1;
        while (j + k < m) {
            auto a = key(p[j + k]), b = key(p[ms + k]);
            if (tilde ? b < a : a < b) { j += k; k = 1; per = j - ms; }
            else if (a == b) {
                if (k != per) { ++k; }
                else { j += per; k = 1; }}
            else { ms = j++; k = per = 1; }}
        return {ms, per};}
    template<typename P, typename S, typename F> void twoWay(const P &p, const S &t, F f) {
        run(p, t, f, [&](int m, int n) {
            auto [a, pa] = maxSuffix(p, false);
            auto [b, pb] = maxSuffix(p, true);
            int ell = max(a, b), per = a > b ? pa : pb;
            if (same(p, p, per, 0, ell + 1)) {
                for (int j = 0, memory = -1; j <= n - m;) {
                    int i = max(ell, memory) + 1;
                    while (i < m && equal(p[i], t[i + j])) { ++i; }
                    if (i < m) { j += i - ell; memory = -1; continue; }
                    for (i = ell; i > memory && equal(p[i], t[i + j]); --i) {}
                    if (i <= memory && !f(j)) { return; }
                    j += per;
                    memory = m - per - 1;}
                return;}
            per = max(ell + 1, m - ell - 1) + 1;
            for (int j = 0; j <= n - m;) {
                int i = ell + 1;
                while (i < m && equal(p[i], t[i + j])) { ++i; }
                if (i < m) { j += i - ell; continue; }
                for (i = ell; i >= 0 && equal(p[i], t[i + j]); --i) {}
                if (i < 0 && !f(j)) { return; }
                j += per;}});}
    template<typename S, typename F> void dfa(const vector<vector<int>> &aut, const S &t, F f) {
        assert(!aut.empty() && t.size() < INT_MAX && coded(t, int(aut[0].size())));
        int m = int(aut.size()) - 1, n = int(t.size()), q = 0;
        if (!m && !f(0)) { return; }
        for (int i = 0; i < n; ++i) {
            q = aut[q][code(t[i])];
            if (q == m && !f(i + 1 - m)) { return; }}}
    template<typename P, typename S, typename F> void best(const P &p, const S &t, F f) {
        if constexpr (std::is_same_v<std::decay_t<decltype(p[0])>, char> && std::is_same_v<std::decay_t<decltype(t[0])>, char>) {
            boyerMoore(p, t, 256, f);}
        else { twoWay(p, t, f); }}
    template<typename G> vector<int> collect(G scan) {
        vector<int> res;
        scan([&](int i) { res.push_back(i); return true; });
        return res;}
} // namespace matching_detail

// T: O(n * m); M: O(out)
// D: n = text.size(), m = pattern.size() < INT_MAX; R: the starts of pattern in text, ascending, 0, ..., n for m = 0
template<typename P, typename S> vector<int> naiveSearch(const P &pattern, const S &text) {
    return matching_detail::collect([&](auto f) { matching_detail::naive(pattern, text, f); });}
// T: O(n * m), O(n + m * (out + 1)) expected; M: O(out)
// D: as naiveSearch, integral symbols; R: as naiveSearch
template<typename P, typename S> vector<int> rabinKarp(const P &pattern, const S &text, ulng seed = CustomHash::rnd) {
    return matching_detail::collect([&](auto f) { matching_detail::rabinKarp(pattern, text, seed, f); });}
// T: O(m + S); M: O(S)
// D: S = sigma, symbols in [0, S), len = -1 for m; R: res[c] = the last i < len with pattern[i] = c, or -1
template<typename P> vector<int> badCharacterTable(const P &pattern, int sigma = 256, int len = -1) {
    assert(pattern.size() < INT_MAX && sigma >= 1 && matching_detail::coded(pattern, sigma));
    if (len == -1) { len = int(pattern.size()); }
    assert(0 <= len && len <= int(pattern.size()));
    return matching_detail::last(pattern, sigma, len);}
// T: O(m); M: O(m)
// D: m < INT_MAX; R: res[j] = the shift after a mismatch at j with pattern[j + 1, m) matched, res[0] = the least period
template<typename P> vector<int> goodSuffixTable(const P &pattern) {
    assert(pattern.size() < INT_MAX);
    return matching_detail::goodSuffix(pattern);}
// T: O(n + m + S); M: O(m + S + out)
// D: as naiveSearch, S = sigma, symbols of both in [0, S), char as unsigned; R: as naiveSearch
template<typename P, typename S> vector<int> boyerMoore(const P &pattern, const S &text, int sigma = 256) {
    assert(sigma >= 1 && matching_detail::coded(pattern, sigma) && matching_detail::coded(text, sigma));
    return matching_detail::collect([&](auto f) { matching_detail::boyerMoore(pattern, text, sigma, f); });}
// T: O(n * m + S); M: O(S + out)
// D: as boyerMoore; R: as naiveSearch
template<typename P, typename S> vector<int> horspool(const P &pattern, const S &text, int sigma = 256) {
    assert(sigma >= 1 && matching_detail::coded(pattern, sigma) && matching_detail::coded(text, sigma));
    return matching_detail::collect([&](auto f) { matching_detail::horspool(pattern, text, sigma, f); });}
// T: O(n * m + S); M: O(S + out)
// D: as boyerMoore; R: as naiveSearch
template<typename P, typename S> vector<int> sunday(const P &pattern, const S &text, int sigma = 256) {
    assert(sigma >= 1 && matching_detail::coded(pattern, sigma) && matching_detail::coded(text, sigma));
    return matching_detail::collect([&](auto f) { matching_detail::sunday(pattern, text, sigma, f); });}
// T: O(n + m); M: O(out)
// D: as naiveSearch, symbols totally ordered; R: as naiveSearch
template<typename P, typename S> vector<int> twoWay(const P &pattern, const S &text) {
    return matching_detail::collect([&](auto f) { matching_detail::twoWay(pattern, text, f); });}
// T: O(n); M: O(out)
// D: aut = prefixAutomaton(pattern, S), n < INT_MAX, symbols of text in [0, S); R: as naiveSearch
template<typename S> vector<int> dfaSearch(const vector<vector<int>> &aut, const S &text) {
    return matching_detail::collect([&](auto f) { matching_detail::dfa(aut, text, f); });}
// T: O((m + 1) * S + n); M: O((m + 1) * S + out)
// D: as boyerMoore; R: as naiveSearch
template<typename P, typename S> vector<int> dfaSearch(const P &pattern, const S &text, int sigma = 256) {
    assert(pattern.size() < INT_MAX && sigma >= 1 && matching_detail::coded(pattern, sigma));
    vector<int> codes(pattern.size());
    for (int i = 0; i < int(codes.size()); ++i) { codes[i] = matching_detail::code(pattern[i]); }
    return dfaSearch(prefixAutomaton(codes, sigma), text);}

// T: O(n + m); M: O(m) for char, O(1) for other symbols
// D: as twoWay; R: the first start of pattern in text; N: -1
template<typename P, typename S> int firstOccurrence(const P &pattern, const S &text) {
    int res = -1;
    matching_detail::best(pattern, text, [&](int i) { res = i; return false; });
    return res;}
// T: as firstOccurrence; M: as firstOccurrence
// D: as twoWay
template<typename P, typename S> bool isSubstring(const P &pattern, const S &text) { return firstOccurrence(pattern, text) >= 0; }
// T: O(n + m); M: as firstOccurrence
// D: as twoWay; R: the occurrences, the most disjoint ones unless overlapping, n + 1 for the empty pattern
template<typename P, typename S> lng countOccurrences(const P &pattern, const S &text, bool overlapping = true) {
    lng res = 0;
    lng m = lng(pattern.size()), next = 0;
    matching_detail::best(pattern, text, [&](int i) {
        if (overlapping || i >= next) { ++res; next = i + m; }
        return true;});
    return res;}
