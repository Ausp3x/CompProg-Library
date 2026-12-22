#pragma once

#include "../01-Core/01-template.hpp"

// S: O(1); Q: O(1) expected; M: O(1)
struct Random {
    using result_type = ulng;
    std::mt19937_64 rng;

    // E: seeds from the clock ticks
    Random() : Random(ulng(std::chrono::steady_clock::now().time_since_epoch().count())) {}
    explicit Random(ulng seed) : rng(seed) {}

    static constexpr ulng min() { return 0; }
    static constexpr ulng max() { return ~0ULL; }
    ulng operator()() { return rng(); }

    // D: l <= r; R: uniform in [l, r]
    ulng randUlng(ulng l, ulng r) {
        assert(l <= r);
        ulng n = r - l + 1;
        return l + (n ? randBelow(n) : rng());}
    // D: l <= r; R: uniform in [l, r]
    lng randLng(lng l, lng r) {
        assert(l <= r);
        ulng n = ulng(r) - ulng(l) + 1;
        return lng(lll(l) + (n ? randBelow(n) : rng()));}
    // R: uniform over the multiples of 2^(-53) in [0, 1)
    double randDouble() { return double(rng() >> 11) * 0x1p-53; }
    // D: l < r, r - l finite; R: l + (r - l) * randDouble() in [l, r)
    double randDouble(double l, double r) {
        bool ok = l < r && std::isfinite(r - l);
        assert(ok);
        double x;
        do { x = l + (r - l) * randDouble(); } while (ok && x >= r);
        return x;}

    // T: O(n) expected; M: O(1)
    // D: n = last - first >= 0; E: permutes [first, last) uniformly
    template<std::random_access_iterator It>
    void shuffle(It first, It last) {
        auto n = last - first;
        assert(n >= 0);
        while (n > 1) {
            auto j = std::iter_difference_t<It>(randBelow(ulng(n)));
            std::iter_swap(first + --n, first + j);}}
    // T: O(n) expected; M: O(n)
    // D: n >= 0; R: a uniform permutation of 0..n - 1
    vector<int> randomPermutation(int n) {
        assert(n >= 0);
        vector<int> p(n); iota(p.begin(), p.end(), 0);
        shuffle(p.begin(), p.end());
        return p;}

    friend ostream &operator<<(ostream &os, const Random &g) { return os << g.rng; }
    template<class O> friend void debugView(const Random &g, O &out) {
        std::stringstream s; s << g.rng;
        vector<ulng> state;
        for (ulng x; s >> x;) { state.push_back(x); }
        out("rng", state);}

protected:
    // D: n > 0; R: uniform in [0, n)
    ulng randBelow(ulng n) {
        assert(n > 0);
        ulll p = ulll(rng()) * n;
        if (ulng(p) < n) {
            ulng t = -n % n;
            while (ulng(p) < t) { p = ulll(rng()) * n; }}
        return ulng(p >> 64);}
};
inline Random rng;
