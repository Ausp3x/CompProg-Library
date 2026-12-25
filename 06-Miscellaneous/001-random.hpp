#pragma once
#include "../01-Core/01-template.hpp"

// S: O(1); U: O(1); Q: O(1) expected; M: O(1)
struct Random {
    using result_type = ulng;
    std::mt19937_64 rng;
    // R: a generator seeded by the clock
    Random() : Random(ulng(std::chrono::steady_clock::now().time_since_epoch().count())) {}
    explicit Random(ulng seed) : rng(seed) {}
    static constexpr ulng min() { return 0; }
    static constexpr ulng max() { return ~0ULL; }
    ulng operator()() { return rng(); }

    // D: l <= r; R: a uniform integer in [l, r]
    ulng randUlng(ulng l, ulng r) {
        assert(l <= r);
        ulng n = r - l + 1;
        return l + (n ? randBelow(n) : rng());}
    // D: l <= r; R: a uniform integer in [l, r]
    lng randLng(lng l, lng r) {
        assert(l <= r);
        ulng n = ulng(r) - ulng(l) + 1;
        return lng(lll(l) + (n ? randBelow(n) : rng()));}
    // R: a uniform multiple of 2^(-53) in [0, 1)
    double randDouble() { return double(rng() >> 11) * 0x1p-53; }
    // D: l < r, r - l finite; R: l + (r - l) * u rounded, u = randDouble(), in [l, r)
    double randDouble(double l, double r) {
        assert(l < r && std::isfinite(r - l));
        if (!(l < r && std::isfinite(r - l))) { return l; } // guard
        double x;
        do { x = l + (r - l) * randDouble(); } while (x >= r);
        return x;}

    // T: O(n) expected; M: O(1)
    // D: first <= last; E: [first, last) in a uniform random order
    template<std::random_access_iterator It>
    void shuffle(It first, It last) {
        auto n = last - first;
        assert(n >= 0);
        while (n > 1) {
            auto j = std::iter_difference_t<It>(randBelow(ulng(n)));
            std::iter_swap(first + --n, first + j);}}

    friend ostream &operator<<(ostream &os, const Random &g) { return os << g.rng; }
    template<typename Out> friend void debugView(const Random &g, Out &out) { out("rng", g.rng); }

protected:
    // D: n > 0; R: a uniform integer in [0, n)
    ulng randBelow(ulng n) {
        assert(n > 0);
        ulll p = ulll(rng()) * n;
        if (ulng(p) < n) { // guard
            ulng t = -n % n;
            while (ulng(p) < t) { p = ulll(rng()) * n; }}
        return ulng(p >> 64);}
};
inline Random rng;
