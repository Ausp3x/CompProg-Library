#pragma once
#include "../01-Core/01-template.hpp"
#include "007-suffixarray.hpp"

namespace rotation_detail {
    template<typename S> auto at(const S &s, int i) {
        if constexpr (std::is_same_v<std::decay_t<decltype(s[0])>, char>) { return uint8_t(s[i]); }
        else { return s[i]; }}
    // R: {the least start of the extreme rotation, the gap between its starts, n for one start}
    template<typename S> pair<int, int> extreme(const S &s, bool largest) {
        assert(s.size() <= INT_MAX / 2);
        int n = int(s.size()), i = 0, j = 1, k = 0;
        while (i < n && j < n && k < n) {
            auto a = at(s, i + k < n ? i + k : i + k - n), b = at(s, j + k < n ? j + k : j + k - n);
            if (!(a < b) && !(b < a)) { ++k; continue; }
            ((largest ? a < b : b < a) ? i : j) += k + 1;
            j += i == j;
            k = 0;}
        return {min(i, j), k == n && n ? abs(i - j) : n};}
} // namespace rotation_detail

// T: O(n); M: O(1)
// D: n = s.size() <= INT_MAX / 2, char as unsigned; R: {i, p}, the least rotation starts at i, i + p, ... < n
template<typename S> pair<int, int> minRotationIndices(const S &s) { return rotation_detail::extreme(s, false); }
// T: O(n); M: O(1)
// D: as minRotationIndices; R: the least start of the greatest rotation
template<typename S> int maxRotation(const S &s) { return rotation_detail::extreme(s, true).first; }
// T: O(n); M: O(n)
// D: as minRotationIndices; R: the least rotation of s
template<typename S> S canonicalRotation(S s) { std::rotate(s.begin(), s.begin() + minRotationIndices(s).first, s.end()); return s; }
// T: O(n); M: O(1)
// D: as minRotationIndices; R: the least k with a[k, n) + a[0, k) = b; N: -1
template<typename S> int rotationOffset(const S &a, const S &b) {
    int n = int(a.size());
    if (b.size() != a.size()) { return -1; }
    auto [x, p] = minRotationIndices(a);
    int y = minRotationIndices(b).first;
    for (int t = 0; t < n; ++t) {
        if (!(rotation_detail::at(a, (x + t) % n) == rotation_detail::at(b, (y + t) % n))) { return -1; }}
    return n ? ((x - y) % p + p) % p : 0;}
// T: O(n); M: O(1)
// D: as minRotationIndices; R: whether b is a rotation of a
template<typename S> bool rotationEquivalent(const S &a, const S &b) { return rotationOffset(a, b) >= 0; }

// T: O(n); M: O(1)
// D: doubled = the suffix array of s + s; R: the least start of the least rotation of s
template<typename T> int minRotation(const SuffixArray<T> &doubled) {
    int m = doubled.size(), n = m / 2, at = 0;
    assert(m % 2 == 0 && std::equal(doubled.text.begin(), doubled.text.begin() + n, doubled.text.begin() + n));
    if (!n) { return 0; }
    while (doubled.sa[at] >= n) { ++at; }
    int res = doubled.sa[at];
    while (at + 1 < m && doubled.lcp[at] >= n) { res = min(res, doubled.sa[++at]); }
    return res;}
