#pragma once
#include "../01-Core/01-template.hpp"

// S: O(n); U: NA; Q: O(1); M: O(n)
// D: n < INT_MAX, match(i, j) for i < j is key(i) == key(j)
struct Manacher {
    // odd[i] = the palindromes centred on s[i]; even[i] = the nonempty ones centred before s[i], i in [0, n]
    vector<int> odd, even;

    Manacher() : even(1) {}
    template<typename F> Manacher(int n, F match) {
        assert(0 <= n && n < INT_MAX);
        odd.resize(n); even.resize(n + 1);
        for (int i = 0, l = 0, r = -1; i < n; ++i) {
            int k = i > r ? 1 : min(odd[l + (r - i)], r - i + 1);
            while (k <= i && k < n - i && match(i - k, i + k)) { ++k; }
            odd[i] = k;
            if (k - 1 > r - i) { l = i - k + 1; r = i + k - 1; }}
        for (int i = 0, l = 0, r = -1; i < n; ++i) {
            int k = i > r ? 0 : min(even[l + (r - i) + 1], r - i + 1);
            while (k < i && k < n - i && match(i - k - 1, i + k)) { ++k; }
            even[i] = k;
            if (k - 1 > r - i) { l = i - k; r = i + k - 1; }}}
    template<typename S> explicit Manacher(const S &s) : Manacher(int(s.size()), [&](int i, int j) { return s[i] == s[j]; }) {
        assert(s.size() < INT_MAX);}
    int size() const { return int(odd.size()); }

    // D: k in [1, odd[i]], -1 for odd[i]; R: {l, r}, s[l, r) = the palindrome of length 2 * k - 1 centred on s[i]
    pair<int, int> oddInterval(int i, int k = -1) const {
        assert(0 <= i && i < size());
        if (k == -1) { k = odd[i]; }
        assert(1 <= k && k <= odd[i]);
        return {i - k + 1, i + k};}
    // D: k in [0, even[i]], -1 for even[i]; R: {l, r}, s[l, r) = the palindrome of length 2 * k centred before s[i]
    pair<int, int> evenInterval(int i, int k = -1) const {
        assert(0 <= i && i <= size());
        if (k == -1) { k = even[i]; }
        assert(0 <= k && k <= even[i]);
        return {i - k, i + k};}

    // D: n < 2^30, c in [0, 2 * n - 2]; R: the last index of the longest palindrome centred at c / 2
    int centerEnd(int c) const {
        assert(size() < 1 << 30 && 0 <= c && c <= 2 * size() - 2);
        return c % 2 ? (c + 1) / 2 + even[(c + 1) / 2] - 1 : c / 2 + odd[c / 2] - 1;}
    // T: O(n); M: O(n)
    // D: n < 2^30; R: res[r] = the length of the longest palindrome that ends at r
    vector<int> longestEnding() const {
        int n = size();
        assert(n < 1 << 30);
        vector<int> res(n);
        for (int c = 0, r = 0; c <= 2 * n - 2; ++c) {
            for (int e = centerEnd(c); r <= e; ++r) { res[r] = 2 * r - c + 1; }}
        return res;}
    // T: O(n); M: O(n)
    // D: n < 2^30; R: res[l] = the length of the longest palindrome that starts at l
    vector<int> longestStarting() const {
        int n = size();
        assert(n < 1 << 30);
        vector<int> res(n);
        for (int c = 2 * n - 2, l = n - 1; c >= 0; --c) {
            for (int b = c - centerEnd(c); l >= b; --l) { res[l] = c - 2 * l + 1; }}
        return res;}

    friend ostream &operator<<(ostream &os, const Manacher &a) {
        for (int i = 0; i < a.size(); ++i) { os << (i ? " " : "") << a.odd[i]; }
        os << '\n';
        for (int i = 0; i <= a.size(); ++i) { os << (i ? " " : "") << a.even[i]; }
        return os;}
    template<typename Out> friend void debugView(const Manacher &a, Out &out) { out("odd", a.odd); out("even", a.even); }
};
