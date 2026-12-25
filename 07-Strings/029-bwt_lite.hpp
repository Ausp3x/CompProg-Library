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

// T: O(n * log(n + 1)), O(n) for char; M: O(n)
// D: S = string or an integer vector, n = s.size() < 2^30; R: the starts of the rotations, sorted, equal ones ascending
template<typename S> vector<int> sortCyclicRotationsLite(const S &s) {
    assert(s.size() < 1 << 30);
    auto [codes, k] = codesLite(s);
    int n = int(codes.size());
    if (!n) { return {}; }
    vector<int> pi(n), res;
    for (int i = 1, j = 0; i < n; ++i) {
        while (j && codes[i] != codes[j]) { j = pi[j - 1]; }
        pi[i] = j += codes[i] == codes[j];}
    int p = n % (n - pi[n - 1]) ? n : n - pi[n - 1];
    codes.resize(p);
    for (int i = 0; i < p; ++i) { codes.push_back(codes[i]); }
    for (int i : saisLite(codes, k - 1)) {
        for (lng j = i; i < p && j < n; j += p) { res.push_back(int(j)); }} // guard
    return res;}
// T: O(n * log(n + 1)), O(n) for char; M: O(n)
// D: n = s.size() < INT_MAX, sentinel not in s; R: the last column of the sorted rotations of s + sentinel
template<typename S> S bwtLite(const S &s, typename S::value_type sentinel) {
    auto [codes, k] = codesLite(s);
    S res(s.size() + 1, sentinel);
    int r = 0;
    if (!s.empty()) { res[0] = s.back(); }
    for (int i : saisLite(codes, k - 1)) {
        ++r;
        if (i) { res[r] = s[i - 1]; }}
    return res;}
// T: O(n * log(n + 1)), O(n) for char; M: O(n)
// D: as sortCyclicRotationsLite; R: {the last column of the sorted rotations of s, the first row equal to s or 0}
template<typename S> pair<S, int> bwtPrimaryLite(const S &s) {
    auto order = sortCyclicRotationsLite(s);
    int n = int(order.size()), primary = 0;
    S res = s;
    for (int r = 0; r < n; ++r) {
        res[r] = s[order[r] ? order[r] - 1 : n - 1];
        if (!order[r]) { primary = r; }}
    return {res, primary};}
