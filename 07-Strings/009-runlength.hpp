#pragma once
#include "../01-Core/01-template.hpp"

// T: O(n); M: O(r)
// D: n <= INT_MAX, max_count >= 0; E: runs = the r maximal runs {symbol, count}; N: false if a count > max_count
template<typename S> requires std::equality_comparable<typename S::value_type> && std::copy_constructible<typename S::value_type>
bool runLengthEncode(const S &s, vector<pair<typename S::value_type, lng>> &runs,
                     lng max_count = std::numeric_limits<lng>::max()) {
    assert(s.size() <= INT_MAX && max_count >= 0);
    runs.clear();
    for (const auto &x : s) {
        if (runs.empty() || runs.back().first != x) {
            if (!max_count) { runs.clear(); return false; }
            runs.emplace_back(x, 1);}
        else {
            if (runs.back().second == max_count) { runs.clear(); return false; }
            ++runs.back().second;}}
    return true;}

// T: O(r); M: O(1)
// D: r = runs.size() <= INT_MAX, max_size >= 0; E: size = n = the total count; N: false if a count <= 0 or n > max_size
template<typename T>
bool runLengthSize(const vector<pair<T, lng>> &runs, lng &size, lng max_size = std::numeric_limits<lng>::max()) {
    assert(runs.size() <= INT_MAX && max_size >= 0);
    lng n = 0;
    for (const auto &[x, count] : runs) {
        if (count <= 0 || count > max_size - n) { size = 0; return false; }
        n += count;}
    size = n;
    return true;}
// T: O(r); M: O(r)
// D: as runLengthSize; E: spans[i] = the decoded positions [l, r) of runs[i]; N: false as runLengthSize, no spans
template<typename T>
bool runLengthSpans(const vector<pair<T, lng>> &runs, vector<pair<lng, lng>> &spans,
                    lng max_size = std::numeric_limits<lng>::max()) {
    lng n;
    if (!runLengthSize(runs, n, max_size)) { spans.clear(); return false; }
    vector<pair<lng, lng>> res;
    res.reserve(runs.size());
    n = 0;
    for (const auto &[x, count] : runs) {
        res.emplace_back(n, n + count);
        n += count;}
    spans = std::move(res);
    return true;}

// T: O(r + n); M: O(n)
// D: as runLengthSize; E: s = the n decoded symbols; N: false as runLengthSize or n > s.max_size(), s empty
template<typename S>
bool runLengthDecode(const vector<pair<typename S::value_type, lng>> &runs, S &s, int max_size = INT_MAX) {
    s.clear();
    lng n;
    if (!runLengthSize(runs, n, max_size) || ulng(n) > s.max_size()) { return false; }
    s.reserve(int(n));
    for (const auto &[x, count] : runs) { s.insert(s.end(), int(count), x); }
    return true;}

// S: O(1), O(n) for a sequence; U: O(1) amortized; Q: O(1); M: O(r)
// D: a sequence of n <= INT_MAX symbols, r = the most runs held so far
template<typename T> requires std::equality_comparable<T> && std::copy_constructible<T> struct RunLengthEncoder {
    vector<pair<T, lng>> runs;
    // n = the sum of the counts
    lng n = 0;

    RunLengthEncoder() = default;
    template<typename S> requires std::same_as<typename S::value_type, T>
    explicit RunLengthEncoder(const S &s) : n(lng(s.size())) { runLengthEncode(s, runs); }

    lng length() const { return n; }

    // D: count in [0, 2^63 - 1 - length()]; E: count copies of x at the back
    void pushBack(const T &x, lng count = 1) {
        assert(0 <= count && count <= std::numeric_limits<lng>::max() - n);
        if (count <= 0 || count > std::numeric_limits<lng>::max() - n) { return; } // guard
        if (runs.empty() || runs.back().first != x) { runs.emplace_back(x, count); }
        else { runs.back().second += count; }
        n += count;}
    // D: count in [0, length()]; E: count symbols fewer at the back
    void popBack(lng count = 1) {
        assert(0 <= count && count <= n);
        count = std::clamp(count, lng(0), n); // guard
        n -= count;
        while (count > 0) {
            lng k = min(count, runs.back().second);
            count -= k;
            if (!(runs.back().second -= k)) { runs.pop_back(); }}}

    friend ostream &operator<<(ostream &os, const RunLengthEncoder &a) {
        for (int i = 0; i < int(a.runs.size()); ++i) { os << (i ? " " : "") << a.runs[i].first << ' ' << a.runs[i].second; }
        return os;}
    template<typename Out> friend void debugView(const RunLengthEncoder &a, Out &out) { out("runs", a.runs); out("n", a.n); }
};
template<typename S> RunLengthEncoder(const S &) -> RunLengthEncoder<typename S::value_type>;
